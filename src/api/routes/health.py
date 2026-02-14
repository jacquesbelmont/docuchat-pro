"""
Health check endpoint
"""
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
import os

from src.api.schemas import HealthResponse
from src.database.database import get_db
from src.vectorstore.chroma_store import get_vector_store

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check(db: AsyncSession = Depends(get_db)):
    """
    Check health of all services
    """
    # Check database
    try:
        await db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        db_status = "unhealthy"
    
    # Check vector store
    try:
        vector_store = get_vector_store()
        stats = vector_store.get_collection_stats()
        vs_status = "healthy"
    except Exception:
        vs_status = "unhealthy"
    
    # Check Azure OpenAI
    azure_status = "configured" if os.getenv("AZURE_OPENAI_API_KEY") else "not_configured"
    
    return HealthResponse(
        status="healthy" if all([
            db_status == "healthy",
            vs_status == "healthy",
            azure_status == "configured"
        ]) else "degraded",
        version="1.0.0",
        database=db_status,
        vector_store=vs_status,
        azure_openai=azure_status,
        timestamp=datetime.utcnow()
    )
