"""
Pydantic schemas for API request/response validation
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class DocumentStatus(str, Enum):
    """Document processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentUploadResponse(BaseModel):
    """Response for document upload"""
    id: str
    filename: str
    file_size: int
    status: DocumentStatus
    created_at: datetime
    message: str = "Document uploaded successfully"


class DocumentMetadata(BaseModel):
    """Document metadata"""
    id: str
    filename: str
    file_size: int
    file_type: str
    status: DocumentStatus
    chunks_count: Optional[int] = None
    created_at: datetime
    processed_at: Optional[datetime] = None


class DocumentListResponse(BaseModel):
    """Response for listing documents"""
    documents: List[DocumentMetadata]
    total: int
    page: int = 1
    page_size: int = 10


class ChatMessage(BaseModel):
    """Single chat message"""
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    """Request for chat endpoint"""
    message: str = Field(..., min_length=1, max_length=2000)
    document_ids: Optional[List[str]] = Field(default=None)
    conversation_id: Optional[str] = None
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=500, ge=1, le=4000)
    
    @field_validator('message')
    @classmethod
    def validate_message(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Message cannot be empty')
        return v.strip()


class SourceChunk(BaseModel):
    """Source chunk from RAG retrieval"""
    content: str
    document_id: str
    document_name: str
    page_number: Optional[int] = None
    relevance_score: float


class ChatResponse(BaseModel):
    """Response for chat endpoint"""
    message: str
    conversation_id: str
    sources: List[SourceChunk] = []
    tokens_used: Optional[int] = None
    processing_time: float


class ConversationHistory(BaseModel):
    """Conversation history"""
    conversation_id: str
    messages: List[ChatMessage]
    document_ids: List[str] = []
    created_at: datetime
    updated_at: datetime


class AnalyzeRequest(BaseModel):
    """Request for document analysis"""
    document_id: str
    analysis_type: str = Field(
        default="summary",
        pattern="^(summary|key_points|entities|questions)$"
    )


class AnalysisResult(BaseModel):
    """Result of document analysis"""
    document_id: str
    analysis_type: str
    result: Dict[str, Any]
    created_at: datetime


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    database: str
    vector_store: str
    azure_openai: str
    timestamp: datetime


class ErrorResponse(BaseModel):
    """Error response"""
    detail: str
    error_code: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class DocumentDeleteResponse(BaseModel):
    """Response for document deletion"""
    id: str
    message: str = "Document deleted successfully"
    deleted_at: datetime = Field(default_factory=datetime.utcnow)


class ChunkingConfig(BaseModel):
    """Configuration for document chunking"""
    chunk_size: int = Field(default=1000, ge=100, le=4000)
    chunk_overlap: int = Field(default=200, ge=0, le=1000)
    
    @field_validator('chunk_overlap')
    @classmethod
    def validate_overlap(cls, v: int, info) -> int:
        chunk_size = info.data.get('chunk_size', 1000)
        if v >= chunk_size:
            raise ValueError('chunk_overlap must be less than chunk_size')
        return v


class SearchRequest(BaseModel):
    """Request for semantic search"""
    query: str = Field(..., min_length=1, max_length=500)
    document_ids: Optional[List[str]] = None
    top_k: int = Field(default=5, ge=1, le=20)
    score_threshold: float = Field(default=0.5, ge=0.0, le=1.0)


class SearchResult(BaseModel):
    """Result from semantic search"""
    chunks: List[SourceChunk]
    query: str
    total_results: int
