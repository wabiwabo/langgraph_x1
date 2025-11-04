"""
RAG Agent that integrates retrieval with generation.
"""
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from agents.state import AgentState
from rag.vector_store import VectorStoreManager, RAGRetriever
from config import settings
from datetime import datetime


class RAGAgent:
    """Agent that uses RAG for enhanced responses."""

    def __init__(self):
        """Initialize RAG agent."""
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.3
        )

        # Initialize vector store
        self.vector_store = VectorStoreManager()
        self.retriever = RAGRetriever(self.vector_store)

        self.system_prompt = """You are a RAG-powered AI assistant with access to a knowledge base.

When answering questions:
1. Use the retrieved context to inform your response
2. Cite sources when making specific claims
3. Acknowledge if information is not in the knowledge base
4. Combine retrieved knowledge with your general knowledge appropriately
5. Be specific and accurate

Retrieved Context:
{context}

Sources: {sources}
"""

    def __call__(self, state: AgentState) -> AgentState:
        """Execute RAG-enhanced response generation."""
        start_time = datetime.now()

        # Get the last user message
        user_messages = [m for m in state["messages"] if hasattr(m, "type") and m.type == "human"]
        if not user_messages:
            return state

        query = user_messages[-1].content

        # Retrieve relevant documents
        rag_context = self.retriever.retrieve_with_context(
            query=query,
            k=5,
            metadata_filter=state.get("knowledge_base_filter")
        )

        # Format system prompt with context
        formatted_prompt = self.system_prompt.format(
            context=rag_context["context"],
            sources=rag_context["sources"]
        )

        messages = [
            SystemMessage(content=formatted_prompt),
            *state["messages"]
        ]

        response = self.llm.invoke(messages)

        processing_time = (datetime.now() - start_time).total_seconds()

        return {
            "messages": [response],
            "retrieved_documents": rag_context["sources"],
            "next_agent": "supervisor",
            "agent_path": state.get("agent_path", []) + ["rag"],
            "processing_time": {
                **state.get("processing_time", {}),
                "rag": processing_time
            }
        }

    def add_knowledge(self, documents: list[Dict[str, Any]]) -> list[str]:
        """
        Add documents to knowledge base.

        Args:
            documents: List of documents with 'content' and optional 'metadata'

        Returns:
            List of document IDs
        """
        return self.vector_store.add_documents(documents)

    def search_knowledge(self, query: str, k: int = 5) -> list[Dict[str, Any]]:
        """
        Search knowledge base.

        Args:
            query: Search query
            k: Number of results

        Returns:
            List of relevant documents
        """
        return self.retriever.retrieve(query, k=k)
