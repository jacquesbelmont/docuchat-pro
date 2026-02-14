"""
Document processing and chunking
"""
from typing import List, Dict, Tuple
import os
import logging
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader
)

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """
    Process and chunk documents for RAG
    """
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def load_document(self, file_path: str, file_type: str) -> List[Dict]:
        """
        Load document based on file type
        
        Args:
            file_path: Path to file
            file_type: File extension (pdf, docx, txt)
        
        Returns:
            List of document chunks with metadata
        """
        try:
            file_type = file_type.lower().replace('.', '')
            
            # Select appropriate loader
            if file_type == 'pdf':
                loader = PyPDFLoader(file_path)
            elif file_type in ['docx', 'doc']:
                loader = Docx2txtLoader(file_path)
            elif file_type == 'txt':
                loader = TextLoader(file_path, encoding='utf-8')
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            # Load document
            documents = loader.load()
            logger.info(f"Loaded {len(documents)} pages from {file_path}")
            
            return documents
            
        except Exception as e:
            logger.error(f"Error loading document {file_path}: {e}")
            raise
    
    def chunk_document(
        self,
        documents: List[Dict],
        document_id: str,
        document_name: str
    ) -> List[Tuple[str, Dict]]:
        """
        Split documents into chunks
        
        Args:
            documents: List of loaded documents
            document_id: Unique document ID
            document_name: Document filename
        
        Returns:
            List of (text, metadata) tuples
        """
        try:
            chunks = []
            
            for page_num, doc in enumerate(documents):
                # Split text into chunks
                text_chunks = self.text_splitter.split_text(doc.page_content)
                
                for chunk_idx, chunk_text in enumerate(text_chunks):
                    metadata = {
                        "document_id": document_id,
                        "document_name": document_name,
                        "page_number": page_num + 1,
                        "chunk_index": len(chunks),
                        "source": doc.metadata.get("source", document_name)
                    }
                    
                    chunks.append((chunk_text, metadata))
            
            logger.info(f"Created {len(chunks)} chunks from document {document_name}")
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking document: {e}")
            raise
    
    def process_file(
        self,
        file_path: str,
        file_type: str,
        document_id: str,
        document_name: str
    ) -> List[Tuple[str, Dict]]:
        """
        Complete processing pipeline: load and chunk
        
        Args:
            file_path: Path to file
            file_type: File extension
            document_id: Unique document ID
            document_name: Document filename
        
        Returns:
            List of (text, metadata) tuples
        """
        # Load document
        documents = self.load_document(file_path, file_type)
        
        # Chunk document
        chunks = self.chunk_document(documents, document_id, document_name)
        
        return chunks


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract all text from PDF
    
    Args:
        file_path: Path to PDF file
    
    Returns:
        Extracted text
    """
    try:
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        
        text = "\n\n".join([doc.page_content for doc in documents])
        return text
        
    except Exception as e:
        logger.error(f"Error extracting text from PDF: {e}")
        raise


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract all text from DOCX
    
    Args:
        file_path: Path to DOCX file
    
    Returns:
        Extracted text
    """
    try:
        loader = Docx2txtLoader(file_path)
        documents = loader.load()
        
        text = "\n\n".join([doc.page_content for doc in documents])
        return text
        
    except Exception as e:
        logger.error(f"Error extracting text from DOCX: {e}")
        raise


def get_document_stats(file_path: str, file_type: str) -> Dict:
    """
    Get document statistics
    
    Args:
        file_path: Path to file
        file_type: File extension
    
    Returns:
        Dictionary with document stats
    """
    try:
        processor = DocumentProcessor()
        documents = processor.load_document(file_path, file_type)
        
        total_chars = sum(len(doc.page_content) for doc in documents)
        total_words = sum(len(doc.page_content.split()) for doc in documents)
        
        return {
            "pages": len(documents),
            "total_characters": total_chars,
            "total_words": total_words,
            "avg_chars_per_page": total_chars / len(documents) if documents else 0,
            "avg_words_per_page": total_words / len(documents) if documents else 0
        }
        
    except Exception as e:
        logger.error(f"Error getting document stats: {e}")
        return {}
