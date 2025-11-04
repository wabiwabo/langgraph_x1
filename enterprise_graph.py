"""
Enterprise LangGraph implementation with multi-agent, RAG, HITL, and streaming.
"""
from typing import AsyncIterator, Dict, Any
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from agents.state import AgentState
from agents.specialist_agents import (
    ResearchAgent,
    AnalysisAgent,
    CodeAgent,
    ComplianceAgent,
    SynthesisAgent
)
from agents.supervisor import SupervisorAgent, route_to_agent
from rag.rag_agent import RAGAgent
from hitl.approval_system import HumanApprovalAgent, approval_manager
from config import settings
import uuid
from datetime import datetime


class EnterpriseGraph:
    """Enterprise-grade LangGraph with advanced features."""

    def __init__(self, enable_hitl: bool = True, enable_checkpointing: bool = True):
        """
        Initialize enterprise graph.

        Args:
            enable_hitl: Enable human-in-the-loop
            enable_checkpointing: Enable state persistence
        """
        self.enable_hitl = enable_hitl and settings.hitl_enabled
        self.enable_checkpointing = enable_checkpointing

        # Initialize agents
        self.research_agent = ResearchAgent()
        self.analysis_agent = AnalysisAgent()
        self.code_agent = CodeAgent()
        self.compliance_agent = ComplianceAgent()
        self.synthesis_agent = SynthesisAgent()
        self.rag_agent = RAGAgent()
        self.supervisor_agent = SupervisorAgent()
        self.approval_agent = HumanApprovalAgent()

        # Build graph
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the enterprise LangGraph."""
        # Create graph with checkpointing
        if self.enable_checkpointing:
            checkpointer = MemorySaver()
        else:
            checkpointer = None

        workflow = StateGraph(AgentState)

        # Add all agent nodes
        workflow.add_node("supervisor", self.supervisor_agent)
        workflow.add_node("research", self.research_agent)
        workflow.add_node("analysis", self.analysis_agent)
        workflow.add_node("code", self.code_agent)
        workflow.add_node("rag", self.rag_agent)
        workflow.add_node("compliance", self.compliance_agent)
        workflow.add_node("synthesis", self.synthesis_agent)

        if self.enable_hitl:
            workflow.add_node("human_approval", self.approval_agent)

        # Set entry point
        workflow.set_entry_point("supervisor")

        # Add conditional edges from supervisor to specialist agents
        workflow.add_conditional_edges(
            "supervisor",
            route_to_agent,
            {
                "research": "research",
                "analysis": "analysis",
                "code": "code",
                "rag": "rag",
                "compliance": "compliance",
                "synthesis": "synthesis",
                "human_approval": "human_approval" if self.enable_hitl else END,
                "END": END
            }
        )

        # Specialist agents route back to supervisor
        workflow.add_edge("research", "supervisor")
        workflow.add_edge("analysis", "supervisor")
        workflow.add_edge("code", "supervisor")
        workflow.add_edge("rag", "supervisor")
        workflow.add_edge("compliance", "supervisor")

        # Synthesis is terminal
        workflow.add_edge("synthesis", END)

        # Human approval goes to supervisor or END
        if self.enable_hitl:
            workflow.add_edge("human_approval", "supervisor")

        # Compile graph
        compiled_graph = workflow.compile(
            checkpointer=checkpointer,
            interrupt_before=["human_approval"] if self.enable_hitl else None
        )

        return compiled_graph

    def invoke(
        self,
        message: str,
        user_id: str = "default",
        session_id: str = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Invoke the graph synchronously.

        Args:
            message: User message
            user_id: User identifier
            session_id: Session identifier
            **kwargs: Additional state parameters

        Returns:
            Final state
        """
        session_id = session_id or str(uuid.uuid4())
        conversation_id = str(uuid.uuid4())

        # Initialize state
        initial_state = {
            "messages": [{"role": "human", "content": message}],
            "user_id": user_id,
            "session_id": session_id,
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat(),
            "next_agent": "supervisor",
            "task_type": kwargs.get("task_type", "general"),
            "requires_approval": kwargs.get("requires_approval", False),
            "approval_status": None,
            "retrieved_documents": [],
            "research_results": None,
            "analysis_results": None,
            "code_results": None,
            "error_count": 0,
            "last_error": None,
            "retry_count": 0,
            "agent_path": [],
            "processing_time": {},
            "pii_detected": False,
            "sensitive_data_redacted": False,
            "compliance_flags": [],
            **kwargs
        }

        # Invoke graph
        if self.enable_checkpointing:
            config = {"configurable": {"thread_id": session_id}}
            result = self.graph.invoke(initial_state, config=config)
        else:
            result = self.graph.invoke(initial_state)

        return result

    async def astream(
        self,
        message: str,
        user_id: str = "default",
        session_id: str = None,
        **kwargs
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        Stream graph execution asynchronously.

        Args:
            message: User message
            user_id: User identifier
            session_id: Session identifier
            **kwargs: Additional state parameters

        Yields:
            State updates as they occur
        """
        session_id = session_id or str(uuid.uuid4())
        conversation_id = str(uuid.uuid4())

        initial_state = {
            "messages": [{"role": "human", "content": message}],
            "user_id": user_id,
            "session_id": session_id,
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat(),
            "next_agent": "supervisor",
            "task_type": kwargs.get("task_type", "general"),
            "requires_approval": kwargs.get("requires_approval", False),
            "approval_status": None,
            "retrieved_documents": [],
            "research_results": None,
            "analysis_results": None,
            "code_results": None,
            "error_count": 0,
            "last_error": None,
            "retry_count": 0,
            "agent_path": [],
            "processing_time": {},
            "pii_detected": False,
            "sensitive_data_redacted": False,
            "compliance_flags": [],
            **kwargs
        }

        if self.enable_checkpointing:
            config = {"configurable": {"thread_id": session_id}}
            async for update in self.graph.astream(initial_state, config=config):
                yield update
        else:
            async for update in self.graph.astream(initial_state):
                yield update

    def get_graph_visualization(self) -> str:
        """
        Get Mermaid diagram of the graph.

        Returns:
            Mermaid diagram as string
        """
        try:
            from langchain_core.runnables.graph import MermaidDrawMethod
            return self.graph.get_graph().draw_mermaid()
        except ImportError:
            return "Graph visualization requires additional dependencies"

    def resume_after_approval(
        self,
        session_id: str,
        approved: bool,
        feedback: str = None
    ) -> Dict[str, Any]:
        """
        Resume execution after human approval.

        Args:
            session_id: Session identifier
            approved: Whether request was approved
            feedback: Optional feedback

        Returns:
            Final state after resumption
        """
        if not self.enable_checkpointing:
            raise ValueError("Checkpointing must be enabled to resume execution")

        config = {"configurable": {"thread_id": session_id}}

        # Update approval status
        approval_update = {
            "approval_status": "approved" if approved else "rejected",
            "approval_feedback": feedback,
            "next_agent": "supervisor" if approved else "END"
        }

        # Resume execution
        result = self.graph.invoke(approval_update, config=config)
        return result


def create_enterprise_graph(**kwargs) -> EnterpriseGraph:
    """
    Factory function to create enterprise graph.

    Args:
        **kwargs: Configuration options

    Returns:
        EnterpriseGraph instance
    """
    return EnterpriseGraph(**kwargs)
