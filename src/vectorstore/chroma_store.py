"""
ChromaDB vector store implementation
"""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional, Tuple
import os
import logging

from src.vectorstore.embeddings import get_azure_embeddings

logger = logging.getLogger(__name__)


class ChromaVectorStore:
    """
    ChromaDB vector store wrapper with Azure OpenAI embeddings
    """
    
    def __init__(
        self,
        persist_directory: str = "./data/chroma_db",
        collection_name: str = "documents"
    ):
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        
        # Initialize ChromaDB client
        self.client = chromadb.Client(
            Settings(
                persist_directory=persist_directory,
                anonymized_telemetry=False
            )
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
        # Initialize embeddings
        self.embeddings = get_azure_embeddings()
        
        logger.info(f"ChromaDB initialized with collection: {collection_name}")
    
    def add_documents(
        self,
        texts: List[str],
        metadatas: List[Dict],
        ids: List[str]
    ) -> None:
        """
        Add documents to vector store
        
        Args:
            texts: List of document texts
            metadatas: List of metadata dicts
            ids: List of unique IDs
        """
        try:
            # Generate embeddings
            embeddings = self.embeddings.embed_documents(texts)
            
            # Add to collection
            self.collection.add(
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Added {len(texts)} documents to vector store")
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}")
            raise
    
    def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter_dict: Optional[Dict] = None
    ) -> List[Tuple[str, Dict, float]]:
        """
        Perform similarity search
        
        Args:
            query: Query text
            k: Number of results to return
            filter_dict: Optional metadata filter
        
        Returns:
            List of (text, metadata, score) tuples
        """
        try:
            # Generate query embedding
            query_embedding = self.embeddings.embed_query(query)
            
            # Search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=k,
                where=filter_dict
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                    distance = results['distances'][0][i] if results['distances'] else 0.0
                    # Convert distance to similarity score (1 - distance for cosine)
                    score = 1 - distance
                    formatted_results.append((doc, metadata, score))
            
            logger.info(f"Found {len(formatted_results)} results for query")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error performing similarity search: {e}")
            raise
    
    def delete_by_document_id(self, document_id: str) -> None:
        """
        Delete all chunks belonging to a document
        
        Args:
            document_id: Document ID to delete
        """
        try:
            # Get all IDs for this document
            results = self.collection.get(
                where={"document_id": document_id}
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} chunks for document {document_id}")
            
        except Exception as e:
            logger.error(f"Error deleting document chunks: {e}")
            raise
    
    def get_collection_stats(self) -> Dict:
        """
        Get collection statistics
        
        Returns:
            Dictionary with collection stats
        """
        count = self.collection.count()
        return {
            "collection_name": self.collection_name,
            "total_chunks": count,
            "persist_directory": self.persist_directory
        }
    
    def clear_collection(self) -> None:
        """
        Clear all documents from collection
        WARNING: This deletes all data!
        """
        try:
            # Delete the collection
            self.client.delete_collection(self.collection_name)
            
            # Recreate it
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            
            logger.warning(f"Cleared collection: {self.collection_name}")
            
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
            raise


# Singleton instance
_vector_store: Optional[ChromaVectorStore] = None


def get_vector_store() -> ChromaVectorStore:
    """
    Get or create vector store singleton
    
    Returns:
        ChromaVectorStore instance
    """
    global _vector_store
    
    if _vector_store is None:
        persist_dir = os.getenv("CHROMA_PERSIST_DIRECTORY", "./data/chroma_db")
        collection_name = os.getenv("COLLECTION_NAME", "documents")
        _vector_store = ChromaVectorStore(
            persist_directory=persist_dir,
            collection_name=collection_name
        )
    
    return _vector_store


def reset_vector_store() -> None:
    """
    Reset the vector store singleton
    Useful for testing
    """
    global _vector_store
    _vector_store = None
