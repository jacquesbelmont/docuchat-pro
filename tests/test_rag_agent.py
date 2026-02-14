"""
Tests for RAG Agent
"""
import pytest
from unittest.mock import Mock, patch
from src.agents.rag_agent import RAGAgent, create_rag_agent


@pytest.fixture
def mock_vector_store():
    """Mock vector store fixture"""
    with patch('src.agents.rag_agent.get_vector_store') as mock:
        store = Mock()
        store.similarity_search.return_value = [
            (
                "This is a test document chunk about AI.",
                {
                    "document_id": "doc1",
                    "document_name": "test.pdf",
                    "page_number": 1
                },
                0.95
            ),
            (
                "Another chunk about machine learning.",
                {
                    "document_id": "doc1",
                    "document_name": "test.pdf",
                    "page_number": 2
                },
                0.85
            )
        ]
        mock.return_value = store
        yield store


@pytest.fixture
def mock_llm():
    """Mock LLM fixture"""
    with patch('src.agents.rag_agent.AzureChatOpenAI') as mock:
        llm = Mock()
        
        # Mock for analysis
        analysis_response = Mock()
        analysis_response.content = "This is a factual question about AI."
        
        # Mock for answer
        answer_response = Mock()
        answer_response.content = "AI stands for Artificial Intelligence."
        
        llm.invoke.side_effect = [analysis_response, answer_response]
        mock.return_value = llm
        yield llm


def test_create_rag_agent():
    """Test creating RAG agent"""
    with patch('src.agents.rag_agent.get_vector_store'):
        with patch('src.agents.rag_agent.AzureChatOpenAI'):
            agent = create_rag_agent(temperature=0.5)
            assert isinstance(agent, RAGAgent)
            assert agent.temperature == 0.5


def test_rag_agent_run(mock_vector_store, mock_llm):
    """Test running RAG agent"""
    agent = RAGAgent(temperature=0.7)
    
    result = agent.run(
        question="What is AI?",
        document_ids=["doc1"]
    )
    
    # Check result structure
    assert "answer" in result
    assert "sources" in result
    assert "messages" in result
    
    # Check answer
    assert result["answer"] == "AI stands for Artificial Intelligence."
    
    # Check sources
    assert len(result["sources"]) == 2
    assert result["sources"][0]["document_id"] == "doc1"
    
    # Check messages
    assert len(result["messages"]) > 0


def test_rag_agent_retrieve_context(mock_vector_store, mock_llm):
    """Test context retrieval"""
    agent = RAGAgent(temperature=0.7)
    
    state = {
        'question': 'What is AI?',
        'document_ids': ['doc1'],
        'context': '',
        'sources': [],
        'answer': '',
        'messages': [],
        'step': 'start'
    }
    
    updated_state = agent._retrieve_context(state)
    
    # Check updated state
    assert updated_state['step'] == 'retrieve'
    assert len(updated_state['sources']) == 2
    assert len(updated_state['context']) > 0
    assert 'test.pdf' in updated_state['context']


def test_rag_agent_with_no_documents(mock_vector_store, mock_llm):
    """Test RAG agent with no document filter"""
    # Configure mock to return results without filter
    mock_vector_store.similarity_search.return_value = [
        (
            "General AI information.",
            {
                "document_id": "doc2",
                "document_name": "general.pdf",
                "page_number": 1
            },
            0.90
        )
    ]
    
    agent = RAGAgent(temperature=0.7)
    
    result = agent.run(
        question="Tell me about AI",
        document_ids=None  # No filter
    )
    
    assert "answer" in result
    assert len(result["sources"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
