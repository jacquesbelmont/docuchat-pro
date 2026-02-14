"""
Question-Answering chain with RAG
"""
from langchain.prompts import ChatPromptTemplate
from langchain_openai import AzureChatOpenAI
from langchain.schema.runnable import RunnablePassthrough
from langchain.schema.output_parser import StrOutputParser
from typing import List, Dict, Tuple
import os
import logging

from src.vectorstore.chroma_store import get_vector_store

logger = logging.getLogger(__name__)


class QAChain:
    """
    Question-Answering chain with RAG
    """
    
    def __init__(self, temperature: float = 0.7):
        self.temperature = temperature
        self.vector_store = get_vector_store()
        
        # Initialize Azure OpenAI
        self.llm = AzureChatOpenAI(
            azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4"),
            openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            temperature=temperature,
        )
        
        # Create prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a helpful AI assistant that answers questions based on the provided context.
            
Use the following context to answer the user's question. If you cannot answer the question based on the context, say so clearly.

Context:
{context}

Guidelines:
- Only use information from the provided context
- Be concise and accurate
- If the context doesn't contain relevant information, say "I don't have enough information to answer that question based on the provided documents."
- Cite the source document when relevant
"""),
            ("user", "{question}")
        ])
        
        # Build chain
        self.chain = (
            {"context": self._format_context, "question": RunnablePassthrough()}
            | self.prompt
            | self.llm
            | StrOutputParser()
        )
    
    def _format_context(self, question: str) -> str:
        """
        Retrieve and format context from vector store
        
        Args:
            question: User question
        
        Returns:
            Formatted context string
        """
        # Retrieve relevant chunks
        results = self.vector_store.similarity_search(
            query=question,
            k=5
        )
        
        # Format context
        context_parts = []
        for i, (text, metadata, score) in enumerate(results, 1):
            doc_name = metadata.get('document_name', 'Unknown')
            page_num = metadata.get('page_number', 'N/A')
            
            context_parts.append(
                f"[Source {i}: {doc_name}, Page {page_num}]\n{text}\n"
            )
        
        return "\n".join(context_parts)
    
    def ask(
        self,
        question: str,
        document_ids: List[str] = None
    ) -> Tuple[str, List[Dict]]:
        """
        Ask a question and get answer with sources
        
        Args:
            question: User question
            document_ids: Optional list of document IDs to filter by
        
        Returns:
            Tuple of (answer, sources)
        """
        try:
            # Retrieve relevant chunks with optional filtering
            filter_dict = None
            if document_ids:
                # ChromaDB uses $in operator for list filtering
                filter_dict = {"document_id": {"$in": document_ids}}
            
            results = self.vector_store.similarity_search(
                query=question,
                k=5,
                filter_dict=filter_dict
            )
            
            # Format context
            context_parts = []
            sources = []
            
            for i, (text, metadata, score) in enumerate(results, 1):
                doc_name = metadata.get('document_name', 'Unknown')
                doc_id = metadata.get('document_id', '')
                page_num = metadata.get('page_number', None)
                
                context_parts.append(
                    f"[Source {i}: {doc_name}, Page {page_num}]\n{text}\n"
                )
                
                sources.append({
                    "content": text,
                    "document_id": doc_id,
                    "document_name": doc_name,
                    "page_number": page_num,
                    "relevance_score": float(score)
                })
            
            context = "\n".join(context_parts)
            
            # Generate answer
            answer = self.llm.invoke([
                {"role": "system", "content": f"""You are a helpful AI assistant that answers questions based on the provided context.

Context:
{context}

Guidelines:
- Only use information from the provided context
- Be concise and accurate
- If the context doesn't contain relevant information, say "I don't have enough information to answer that question based on the provided documents."
- Cite the source when relevant
"""},
                {"role": "user", "content": question}
            ]).content
            
            logger.info(f"Generated answer for question: {question[:50]}...")
            
            return answer, sources
            
        except Exception as e:
            logger.error(f"Error in QA chain: {e}")
            raise
    
    def ask_with_history(
        self,
        question: str,
        chat_history: List[Dict],
        document_ids: List[str] = None
    ) -> Tuple[str, List[Dict]]:
        """
        Ask a question with chat history context
        
        Args:
            question: User question
            chat_history: Previous messages
            document_ids: Optional list of document IDs to filter by
        
        Returns:
            Tuple of (answer, sources)
        """
        try:
            # Build conversation context
            conversation_context = "\n".join([
                f"{msg['role'].capitalize()}: {msg['content']}"
                for msg in chat_history[-5:]  # Last 5 messages
            ])
            
            # Enhance question with conversation context
            enhanced_question = f"""Previous conversation:
{conversation_context}

Current question: {question}"""
            
            # Use regular ask method with enhanced question
            return self.ask(enhanced_question, document_ids)
            
        except Exception as e:
            logger.error(f"Error in QA chain with history: {e}")
            raise


def create_qa_chain(temperature: float = 0.7) -> QAChain:
    """
    Factory function to create QA chain
    
    Args:
        temperature: LLM temperature
    
    Returns:
        QAChain instance
    """
    return QAChain(temperature=temperature)
