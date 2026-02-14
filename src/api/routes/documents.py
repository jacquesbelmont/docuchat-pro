"""
Document management endpoints
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import os
import uuid
from pathlib import Path
import logging

from src.api.schemas import (
    DocumentUploadResponse,
    DocumentMetadata,
    DocumentListResponse,
    DocumentDeleteResponse,
    DocumentStatus
)
from src.database.database import get_db
from src.database import crud
from src.database.models import DocumentStatusEnum
from src.chains.document_processor import DocumentProcessor
from src.vectorstore.chroma_store import get_vector_store

logger = logging.getLogger(__name__)

router = APIRouter()

# Configuration
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./data/uploads")
ALLOWED_EXTENSIONS = os.getenv("ALLOWED_EXTENSIONS", "pdf,docx,txt").split(",")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE_MB", "10")) * 1024 * 1024


def process_document_background(
    document_id: str,
    file_path: str,
    filename: str,
    file_type: str
):
    """
    Background task to process document
    """
    import asyncio
    from src.database.database import get_db_context
    
    async def process():
        try:
            logger.info(f"Starting background processing for document {document_id}")
            
            # Update status to processing
            async with get_db_context() as db:
                await crud.update_document_status(
                    db, document_id, DocumentStatusEnum.PROCESSING
                )
            
            # Process document
            processor = DocumentProcessor(chunk_size=1000, chunk_overlap=200)
            chunks = processor.process_file(file_path, file_type, document_id, filename)
            
            # Add to vector store
            vector_store = get_vector_store()
            
            texts = [chunk[0] for chunk in chunks]
            metadatas = [chunk[1] for chunk in chunks]
            ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]
            
            vector_store.add_documents(texts, metadatas, ids)
            
            # Store chunks in database
            async with get_db_context() as db:
                for i, (text, metadata) in enumerate(chunks):
                    await crud.create_chunk(
                        db=db,
                        document_id=document_id,
                        chunk_index=i,
                        content=text,
                        vector_id=ids[i],
                        page_number=metadata.get('page_number')
                    )
                
                # Update document status
                await crud.update_document_status(
                    db, document_id, DocumentStatusEnum.COMPLETED,
                    chunks_count=len(chunks)
                )
            
            logger.info(f"Successfully processed document {document_id} with {len(chunks)} chunks")
            
        except Exception as e:
            logger.error(f"Error processing document {document_id}: {e}")
            
            # Update status to failed
            async with get_db_context() as db:
                await crud.update_document_status(
                    db, document_id, DocumentStatusEnum.FAILED,
                    error_message=str(e)
                )
    
    # Run async function
    asyncio.run(process())


@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a document for processing
    """
    # Validate file extension
    file_ext = file.filename.split('.')[-1].lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Read file
    content = await file.read()
    
    # Validate file size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024 * 1024)}MB"
        )
    
    # Create upload directory if not exists
    Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    file_id = str(uuid.uuid4())
    safe_filename = f"{file_id}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    
    # Save file
    with open(file_path, 'wb') as f:
        f.write(content)
    
    # Create document record
    document = await crud.create_document(
        db=db,
        filename=file.filename,
        file_path=file_path,
        file_size=len(content),
        file_type=file_ext
    )
    
    # Schedule background processing
    background_tasks.add_task(
        process_document_background,
        document.id,
        file_path,
        file.filename,
        file_ext
    )
    
    return DocumentUploadResponse(
        id=document.id,
        filename=document.filename,
        file_size=document.file_size,
        status=DocumentStatus(document.status.value),
        created_at=document.created_at,
        message="Document uploaded and queued for processing"
    )


@router.get("/documents", response_model=DocumentListResponse)
async def list_documents(
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    List all documents
    """
    documents = await crud.get_documents(db, skip=skip, limit=limit)
    
    doc_list = [
        DocumentMetadata(
            id=doc.id,
            filename=doc.filename,
            file_size=doc.file_size,
            file_type=doc.file_type,
            status=DocumentStatus(doc.status.value),
            chunks_count=doc.chunks_count,
            created_at=doc.created_at,
            processed_at=doc.processed_at
        )
        for doc in documents
    ]
    
    return DocumentListResponse(
        documents=doc_list,
        total=len(doc_list),
        page=skip // limit + 1 if limit > 0 else 1,
        page_size=limit
    )


@router.get("/documents/{document_id}", response_model=DocumentMetadata)
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get document by ID
    """
    document = await crud.get_document(db, document_id)
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return DocumentMetadata(
        id=document.id,
        filename=document.filename,
        file_size=document.file_size,
        file_type=document.file_type,
        status=DocumentStatus(document.status.value),
        chunks_count=document.chunks_count,
        created_at=document.created_at,
        processed_at=document.processed_at
    )


@router.delete("/documents/{document_id}", response_model=DocumentDeleteResponse)
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a document
    """
    # Get document
    document = await crud.get_document(db, document_id)
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete from vector store
    try:
        vector_store = get_vector_store()
        vector_store.delete_by_document_id(document_id)
    except Exception as e:
        logger.error(f"Error deleting from vector store: {e}")
    
    # Delete file
    try:
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
    except Exception as e:
        logger.error(f"Error deleting file: {e}")
    
    # Delete from database
    await crud.delete_document(db, document_id)
    
    return DocumentDeleteResponse(
        id=document_id,
        message="Document deleted successfully"
    )
