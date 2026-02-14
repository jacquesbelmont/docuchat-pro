"""
RAG Agent implementation using LangGraph
"""
from typing import TypedDict, Annotated, List, Dict
from langgraph.graph import StateGraph, END
from langchain_openai import AzureChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
import os
import logging

from src.vectorstore.chroma_store import get_vector_store

logger = logging.getLogger(__name__)


# Define the agent state
class AgentState(TypedDict):
    """State for the RAG agent"""
    question: str
    document_ids: List[str]
    context: str
    sources: List[Dict]
    answer: str
    messages: Annotated[List, "Messages"]
    step: str


class RAGAgent:
    """
    Multi-step RAG agent using LangGraph
    """
    
    def __init__(self, temperature: float = 0.7):
        self.temperature = temperature
        self.vector_store = get_vector_store()
        
        # Initialize LLM
        self.llm = AzureChatOpenAI(
            azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4"),
            openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            temperature=temperature,
        )
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph state graph
        
        Returns:
            Compiled state graph
        """
        # Create graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("retrieve", self._retrieve_context)
        workflow.add_node("analyze", self._analyze_question)
        workflow.add_node("generate", self._generate_answer)
        
        # Define edges
        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "analyze")
        workflow.add_edge("analyze", "generate")
        workflow.add_edge("generate", END)
        
        # Compile graph
        return workflow.compile()
    
    def _retrieve_context(self, state: AgentState) -> AgentState:
        """
        Node: Retrieve relevant context from vector store
        
        Args:
            state: Current agent state
        
        Returns:
            Updated state with context and sources
        """
        logger.info(f"Retrieving context for: {state['question'][:50]}...")
        
        # Prepare filter
        filter_dict = None
        if state.get('document_ids'):
            filter_dict = {"document_id": {"$in": state['document_ids']}}
        
        # Retrieve from vector store
        results = self.vector_store.similarity_search(
            query=state['question'],
            k=5,
            filter_dict=filter_dict
        )
        
        # Format context and extract sources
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
        
        state['context'] = "\n".join(context_parts)
        state['sources'] = sources
        state['step'] = "retrieve"
        
        logger.info(f"Retrieved {len(sources)} relevant chunks")
        
        return state
    
    def _analyze_question(self, state: AgentState) -> AgentState:
        """
        Node: Analyze the question to understand intent
        
        Args:
            state: Current agent state
        
        Returns:
            Updated state with analysis
        """
        logger.info("Analyzing question intent...")
        
        analysis_prompt = f"""Analyze this question and the retrieved context to determine:
1. Is this a factual question that can be answered from the context?
2. What is the main intent of the question?
3. What key information should be included in the answer?

Question: {state['question']}

Context available: {len(state.get('sources', []))} relevant sources

Provide a brief analysis (2-3 sentences)."""

        messages = [
            SystemMessage(content="You are an expert at analyzing questions and determining how to best answer them."),
            HumanMessage(content=analysis_prompt)
        ]
        
        analysis = self.llm.invoke(messages).content
        
        # Add analysis to messages
        if 'messages' not in state:
            state['messages'] = []
        
        state['messages'].append({
            'role': 'system',
            'content': f"Analysis: {analysis}"
        })
        state['step'] = "analyze"
        
        logger.info("Question analysis complete")
        
        return state
    
    def _generate_answer(self, state: AgentState) -> AgentState:
        """
        Node: Generate final answer based on context
        
        Args:
            state: Current agent state
        
        Returns:
            Updated state with answer
        """
        logger.info("Generating answer...")
        
        # Build the prompt
        system_prompt = """You are a helpful AI assistant that provides accurate answers based on the given context.

Guidelines:
- Base your answer ONLY on the provided context
- Be concise, clear, and accurate
- If the context doesn't contain enough information, say so clearly
- Cite specific sources when making claims
- Use a professional but friendly tone

Context:
{context}"""

        messages = [
            SystemMessage(content=system_prompt.format(context=state['context'])),
            HumanMessage(content=state['question'])
        ]
        
        # Generate answer
        answer = self.llm.invoke(messages).content
        
        state['answer'] = answer
        state['step'] = "generate"
        
        if 'messages' not in state:
            state['messages'] = []
        
        state['messages'].extend([
            {'role': 'user', 'content': state['question']},
            {'role': 'assistant', 'content': answer}
        ])
        
        logger.info("Answer generation complete")
        
        return state
    
    def run(
        self,
        question: str,
        document_ids: List[str] = None
    ) -> Dict:
        """
        Run the RAG agent
        
        Args:
            question: User question
            document_ids: Optional list of document IDs to filter
        
        Returns:
            Dictionary with answer and sources
        """
        try:
            # Initialize state
            initial_state = {
                'question': question,
                'document_ids': document_ids or [],
                'context': '',
                'sources': [],
                'answer': '',
                'messages': [],
                'step': 'start'
            }
            
            # Run the graph
            final_state = self.graph.invoke(initial_state)
            
            return {
                'answer': final_state['answer'],
                'sources': final_state['sources'],
                'messages': final_state['messages']
            }
            
        except Exception as e:
            logger.error(f"Error running RAG agent: {e}")
            raise


def create_rag_agent(temperature: float = 0.7) -> RAGAgent:
    """
    Factory function to create RAG agent
    
    Args:
        temperature: LLM temperature
    
    Returns:
        RAGAgent instance
    """
    return RAGAgent(temperature=temperature)
