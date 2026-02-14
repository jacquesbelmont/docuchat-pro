"""
Azure OpenAI embeddings implementation
"""
from langchain_openai import AzureOpenAIEmbeddings
from typing import List
import os
import logging

logger = logging.getLogger(__name__)


def get_azure_embeddings() -> AzureOpenAIEmbeddings:
    """
    Get Azure OpenAI embeddings instance
    
    Returns:
        AzureOpenAIEmbeddings instance
    """
    try:
        embeddings = AzureOpenAIEmbeddings(
            azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002"),
            openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        )
        
        logger.info("Azure OpenAI embeddings initialized successfully")
        return embeddings
        
    except Exception as e:
        logger.error(f"Error initializing Azure OpenAI embeddings: {e}")
        raise


class EmbeddingCache:
    """
    Simple in-memory cache for embeddings to reduce API calls
    """
    
    def __init__(self, max_size: int = 1000):
        self.cache: dict[str, List[float]] = {}
        self.max_size = max_size
        self.embeddings = get_azure_embeddings()
    
    def get_embedding(self, text: str) -> List[float]:
        """
        Get embedding with caching
        
        Args:
            text: Text to embed
        
        Returns:
            Embedding vector
        """
        if text in self.cache:
            logger.debug(f"Cache hit for text: {text[:50]}...")
            return self.cache[text]
        
        # Generate embedding
        embedding = self.embeddings.embed_query(text)
        
        # Add to cache (with size limit)
        if len(self.cache) >= self.max_size:
            # Remove oldest entry (simple FIFO)
            self.cache.pop(next(iter(self.cache)))
        
        self.cache[text] = embedding
        logger.debug(f"Cache miss - generated embedding for: {text[:50]}...")
        
        return embedding
    
    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Get multiple embeddings with caching
        
        Args:
            texts: List of texts to embed
        
        Returns:
            List of embedding vectors
        """
        embeddings = []
        uncached_texts = []
        uncached_indices = []
        
        # Check cache
        for i, text in enumerate(texts):
            if text in self.cache:
                embeddings.append(self.cache[text])
            else:
                embeddings.append(None)  # Placeholder
                uncached_texts.append(text)
                uncached_indices.append(i)
        
        # Generate uncached embeddings in batch
        if uncached_texts:
            new_embeddings = self.embeddings.embed_documents(uncached_texts)
            
            # Update cache and results
            for idx, embedding in zip(uncached_indices, new_embeddings):
                text = texts[idx]
                
                # Add to cache
                if len(self.cache) >= self.max_size:
                    self.cache.pop(next(iter(self.cache)))
                self.cache[text] = embedding
                
                # Update results
                embeddings[idx] = embedding
            
            logger.info(f"Generated {len(new_embeddings)} new embeddings, {len(texts) - len(new_embeddings)} from cache")
        else:
            logger.info(f"All {len(texts)} embeddings from cache")
        
        return embeddings
    
    def clear_cache(self):
        """Clear the embedding cache"""
        self.cache.clear()
        logger.info("Embedding cache cleared")


# Global embedding cache instance
_embedding_cache: EmbeddingCache = None


def get_embedding_cache() -> EmbeddingCache:
    """
    Get or create embedding cache singleton
    
    Returns:
        EmbeddingCache instance
    """
    global _embedding_cache
    
    if _embedding_cache is None:
        _embedding_cache = EmbeddingCache()
    
    return _embedding_cache
