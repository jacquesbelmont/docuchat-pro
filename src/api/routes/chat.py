"""
Chat endpoints with RAG
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import time
import logging
from typing import List

from src.api.schemas import (
    ChatRequest,
    ChatResponse,
    ConversationHistory,
    ChatMessage,
    SourceChunk
)
from src.database.database import get_db
from src.database import crud
from src.agents.rag_agent import create_rag_agent

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Chat with RAG - answer questions based on uploaded documents
    """
    start_time = time.time()
    
    try:
        # Validate documents exist if specified
        if request.document_ids:
            for doc_id in request.document_ids:
                doc = await crud.get_document(db, doc_id)
                if not doc:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Document {doc_id} not found"
                    )
        
        # Get or create conversation
        conversation_id = request.conversation_id
        if not conversation_id:
            conversation = await crud.create_conversation(
                db,
                title=request.message[:50],
                document_ids=request.document_ids
            )
            conversation_id = conversation.id
        else:
            conversation = await crud.get_conversation(db, conversation_id)
            if not conversation:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found"
                )
        
        # Create RAG agent
        agent = create_rag_agent(temperature=request.temperature)
        
        # Get chat history
        messages = await crud.get_messages_by_conversation(db, conversation_id)
        
        # Run agent
        result = agent.run(
            question=request.message,
            document_ids=request.document_ids
        )
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Save user message
        await crud.create_message(
            db=db,
            conversation_id=conversation_id,
            role="user",
            content=request.message
        )
        
        # Save assistant message
        assistant_message = await crud.create_message(
            db=db,
            conversation_id=conversation_id,
            role="assistant",
            content=result['answer'],
            tokens_used=None,  # Could be calculated
            processing_time=processing_time
        )
        
        # Save sources
        for source in result['sources']:
            # Find chunk in database
            chunks = await crud.get_chunks_by_document(
                db,
                source['document_id']
            )
            
            # Find matching chunk by content
            matching_chunk = None
            for chunk in chunks:
                if chunk.content == source['content']:
                    matching_chunk = chunk
                    break
            
            if matching_chunk:
                await crud.create_message_source(
                    db=db,
                    message_id=assistant_message.id,
                    chunk_id=matching_chunk.id,
                    relevance_score=source['relevance_score']
                )
        
        # Format sources for response
        sources = [
            SourceChunk(
                content=s['content'],
                document_id=s['document_id'],
                document_name=s['document_name'],
                page_number=s.get('page_number'),
                relevance_score=s['relevance_score']
            )
            for s in result['sources']
        ]
        
        return ChatResponse(
            message=result['answer'],
            conversation_id=conversation_id,
            sources=sources,
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/chat/history/{conversation_id}", response_model=ConversationHistory)
async def get_chat_history(
    conversation_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get conversation history
    """
    # Get conversation
    conversation = await crud.get_conversation(db, conversation_id)
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get messages
    messages = await crud.get_messages_by_conversation(db, conversation_id)
    
    # Get associated document IDs
    document_ids = [doc.id for doc in conversation.documents]
    
    # Format messages
    formatted_messages = [
        ChatMessage(
            role=msg.role,
            content=msg.content,
            timestamp=msg.created_at
        )
        for msg in messages
    ]
    
    return ConversationHistory(
        conversation_id=conversation.id,
        messages=formatted_messages,
        document_ids=document_ids,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at
    )


@router.get("/chat/conversations", response_model=List[ConversationHistory])
async def list_conversations(
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    List all conversations
    """
    conversations = await crud.get_conversations(db, skip=skip, limit=limit)
    
    result = []
    for conv in conversations:
        messages = await crud.get_messages_by_conversation(db, conv.id)
        document_ids = [doc.id for doc in conv.documents]
        
        formatted_messages = [
            ChatMessage(
                role=msg.role,
                content=msg.content,
                timestamp=msg.created_at
            )
            for msg in messages
        ]
        
        result.append(
            ConversationHistory(
                conversation_id=conv.id,
                messages=formatted_messages,
                document_ids=document_ids,
                created_at=conv.created_at,
                updated_at=conv.updated_at
            )
        )
    
    return result
