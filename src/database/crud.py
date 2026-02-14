"""
CRUD operations for database models
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, and_, desc
from typing import List, Optional
from datetime import datetime

from src.database.models import (
    Document, DocumentChunk, Conversation, Message,
    MessageSource, ConversationDocument, DocumentStatusEnum
)


# ==================== Document CRUD ====================

async def create_document(
    db: AsyncSession,
    filename: str,
    file_path: str,
    file_size: int,
    file_type: str
) -> Document:
    """Create a new document"""
    document = Document(
        filename=filename,
        file_path=file_path,
        file_size=file_size,
        file_type=file_type,
        status=DocumentStatusEnum.PENDING
    )
    db.add(document)
    await db.commit()
    await db.refresh(document)
    return document


async def get_document(db: AsyncSession, document_id: str) -> Optional[Document]:
    """Get document by ID"""
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    return result.scalar_one_or_none()


async def get_documents(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 10,
    status: Optional[DocumentStatusEnum] = None
) -> List[Document]:
    """Get all documents with pagination"""
    query = select(Document).order_by(desc(Document.created_at))
    
    if status:
        query = query.where(Document.status == status)
    
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


async def update_document_status(
    db: AsyncSession,
    document_id: str,
    status: DocumentStatusEnum,
    chunks_count: Optional[int] = None,
    error_message: Optional[str] = None
) -> Optional[Document]:
    """Update document status"""
    update_data = {
        "status": status,
        "updated_at": datetime.utcnow()
    }
    
    if status == DocumentStatusEnum.COMPLETED:
        update_data["processed_at"] = datetime.utcnow()
    
    if chunks_count is not None:
        update_data["chunks_count"] = chunks_count
    
    if error_message:
        update_data["error_message"] = error_message
    
    await db.execute(
        update(Document)
        .where(Document.id == document_id)
        .values(**update_data)
    )
    await db.commit()
    
    return await get_document(db, document_id)


async def delete_document(db: AsyncSession, document_id: str) -> bool:
    """Delete document and all related data"""
    result = await db.execute(
        delete(Document).where(Document.id == document_id)
    )
    await db.commit()
    return result.rowcount > 0


# ==================== DocumentChunk CRUD ====================

async def create_chunk(
    db: AsyncSession,
    document_id: str,
    chunk_index: int,
    content: str,
    vector_id: str,
    page_number: Optional[int] = None
) -> DocumentChunk:
    """Create a new document chunk"""
    chunk = DocumentChunk(
        document_id=document_id,
        chunk_index=chunk_index,
        content=content,
        vector_id=vector_id,
        page_number=page_number
    )
    db.add(chunk)
    await db.commit()
    await db.refresh(chunk)
    return chunk


async def get_chunks_by_document(
    db: AsyncSession,
    document_id: str
) -> List[DocumentChunk]:
    """Get all chunks for a document"""
    result = await db.execute(
        select(DocumentChunk)
        .where(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.chunk_index)
    )
    return result.scalars().all()


# ==================== Conversation CRUD ====================

async def create_conversation(
    db: AsyncSession,
    title: Optional[str] = None,
    document_ids: Optional[List[str]] = None
) -> Conversation:
    """Create a new conversation"""
    conversation = Conversation(title=title)
    db.add(conversation)
    await db.flush()
    
    # Add associated documents
    if document_ids:
        for doc_id in document_ids:
            assoc = ConversationDocument(
                conversation_id=conversation.id,
                document_id=doc_id
            )
            db.add(assoc)
    
    await db.commit()
    await db.refresh(conversation)
    return conversation


async def get_conversation(
    db: AsyncSession,
    conversation_id: str
) -> Optional[Conversation]:
    """Get conversation by ID"""
    result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    return result.scalar_one_or_none()


async def get_conversations(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 10
) -> List[Conversation]:
    """Get all conversations"""
    result = await db.execute(
        select(Conversation)
        .order_by(desc(Conversation.updated_at))
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


# ==================== Message CRUD ====================

async def create_message(
    db: AsyncSession,
    conversation_id: str,
    role: str,
    content: str,
    tokens_used: Optional[int] = None,
    processing_time: Optional[float] = None
) -> Message:
    """Create a new message"""
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        tokens_used=tokens_used,
        processing_time=processing_time
    )
    db.add(message)
    
    # Update conversation timestamp
    await db.execute(
        update(Conversation)
        .where(Conversation.id == conversation_id)
        .values(updated_at=datetime.utcnow())
    )
    
    await db.commit()
    await db.refresh(message)
    return message


async def get_messages_by_conversation(
    db: AsyncSession,
    conversation_id: str
) -> List[Message]:
    """Get all messages for a conversation"""
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
    return result.scalars().all()


# ==================== MessageSource CRUD ====================

async def create_message_source(
    db: AsyncSession,
    message_id: str,
    chunk_id: str,
    relevance_score: float
) -> MessageSource:
    """Create a message source"""
    source = MessageSource(
        message_id=message_id,
        chunk_id=chunk_id,
        relevance_score=relevance_score
    )
    db.add(source)
    await db.commit()
    await db.refresh(source)
    return source


async def get_sources_by_message(
    db: AsyncSession,
    message_id: str
) -> List[MessageSource]:
    """Get all sources for a message"""
    result = await db.execute(
        select(MessageSource)
        .where(MessageSource.message_id == message_id)
        .order_by(desc(MessageSource.relevance_score))
    )
    return result.scalars().all()
