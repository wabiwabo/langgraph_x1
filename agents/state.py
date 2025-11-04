"""
Shared state definitions for multi-agent system.
"""
from typing import TypedDict, Annotated, Sequence, Optional, List, Dict, Any
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from datetime import datetime


class AgentState(TypedDict):
    """Enhanced state for multi-agent enterprise system."""

    # Message history
    messages: Annotated[Sequence[BaseMessage], add_messages]

    # Routing and control
    next_agent: str
    task_type: str  # "research", "analysis", "code", "decision", etc.

    # Context and metadata
    user_id: str
    session_id: str
    conversation_id: str
    timestamp: str

    # RAG and knowledge
    retrieved_documents: List[Dict[str, Any]]
    knowledge_base_query: Optional[str]

    # Human-in-the-loop
    requires_approval: bool
    approval_status: Optional[str]  # "pending", "approved", "rejected"
    approval_feedback: Optional[str]

    # Multi-agent collaboration
    research_results: Optional[Dict[str, Any]]
    analysis_results: Optional[Dict[str, Any]]
    code_results: Optional[Dict[str, Any]]

    # Error handling and retry
    error_count: int
    last_error: Optional[str]
    retry_count: int

    # Metadata for observability
    agent_path: List[str]  # Track which agents have processed this
    processing_time: Dict[str, float]

    # Security and compliance
    pii_detected: bool
    sensitive_data_redacted: bool
    compliance_flags: List[str]


class RAGState(TypedDict):
    """State for RAG operations."""
    query: str
    documents: List[Dict[str, Any]]
    context: str
    sources: List[str]


class SupervisorState(TypedDict):
    """State for supervisor agent decision making."""
    task_description: str
    selected_agent: str
    confidence: float
    reasoning: str
