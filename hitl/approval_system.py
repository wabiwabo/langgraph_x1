"""
Human-in-the-loop approval system with interruption support.
"""
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from agents.state import AgentState
from config import settings
import asyncio
import threading
from enum import Enum


class ApprovalStatus(Enum):
    """Approval status enum."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    TIMEOUT = "timeout"


class ApprovalRequest:
    """Represents a pending approval request."""

    def __init__(
        self,
        request_id: str,
        state: AgentState,
        content: str,
        timeout: int = None
    ):
        """
        Initialize approval request.

        Args:
            request_id: Unique request identifier
            state: Current agent state
            content: Content requiring approval
            timeout: Timeout in seconds
        """
        self.request_id = request_id
        self.state = state
        self.content = content
        self.timeout = timeout or settings.hitl_approval_timeout
        self.created_at = datetime.now()
        self.status = ApprovalStatus.PENDING
        self.feedback: Optional[str] = None
        self.approved_by: Optional[str] = None

    def is_expired(self) -> bool:
        """Check if request has expired."""
        expiry_time = self.created_at + timedelta(seconds=self.timeout)
        return datetime.now() > expiry_time

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "request_id": self.request_id,
            "content": self.content,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "timeout": self.timeout,
            "feedback": self.feedback,
            "approved_by": self.approved_by,
            "expired": self.is_expired()
        }


class ApprovalManager:
    """Manages human approval requests."""

    def __init__(self):
        """Initialize approval manager."""
        self.pending_requests: Dict[str, ApprovalRequest] = {}
        self._lock = threading.Lock()

    def create_request(
        self,
        request_id: str,
        state: AgentState,
        content: str,
        timeout: int = None
    ) -> ApprovalRequest:
        """
        Create a new approval request.

        Args:
            request_id: Unique request identifier
            state: Current agent state
            content: Content requiring approval
            timeout: Timeout in seconds

        Returns:
            ApprovalRequest object
        """
        with self._lock:
            request = ApprovalRequest(request_id, state, content, timeout)
            self.pending_requests[request_id] = request
            return request

    def approve(
        self,
        request_id: str,
        approved_by: str,
        feedback: Optional[str] = None
    ) -> bool:
        """
        Approve a request.

        Args:
            request_id: Request identifier
            approved_by: User who approved
            feedback: Optional feedback

        Returns:
            True if approved successfully
        """
        with self._lock:
            request = self.pending_requests.get(request_id)
            if not request:
                return False

            if request.is_expired():
                request.status = ApprovalStatus.TIMEOUT
                return False

            request.status = ApprovalStatus.APPROVED
            request.approved_by = approved_by
            request.feedback = feedback
            return True

    def reject(
        self,
        request_id: str,
        rejected_by: str,
        feedback: Optional[str] = None
    ) -> bool:
        """
        Reject a request.

        Args:
            request_id: Request identifier
            rejected_by: User who rejected
            feedback: Optional feedback

        Returns:
            True if rejected successfully
        """
        with self._lock:
            request = self.pending_requests.get(request_id)
            if not request:
                return False

            request.status = ApprovalStatus.REJECTED
            request.approved_by = rejected_by
            request.feedback = feedback
            return True

    def get_request(self, request_id: str) -> Optional[ApprovalRequest]:
        """Get approval request by ID."""
        return self.pending_requests.get(request_id)

    def get_pending_requests(self) -> list[ApprovalRequest]:
        """Get all pending requests."""
        return [
            req for req in self.pending_requests.values()
            if req.status == ApprovalStatus.PENDING and not req.is_expired()
        ]

    def cleanup_expired(self) -> int:
        """
        Clean up expired requests.

        Returns:
            Number of requests cleaned up
        """
        with self._lock:
            expired = [
                req_id for req_id, req in self.pending_requests.items()
                if req.is_expired() and req.status == ApprovalStatus.PENDING
            ]

            for req_id in expired:
                self.pending_requests[req_id].status = ApprovalStatus.TIMEOUT

            return len(expired)


# Global approval manager instance
approval_manager = ApprovalManager()


class HumanApprovalAgent:
    """Agent that handles human-in-the-loop approvals."""

    def __init__(self, approval_mgr: ApprovalManager = None):
        """
        Initialize human approval agent.

        Args:
            approval_mgr: Approval manager instance
        """
        self.approval_manager = approval_mgr or approval_manager

    def __call__(self, state: AgentState) -> AgentState:
        """
        Create approval request and wait for response.

        This is where LangGraph interrupts execution.
        """
        # Create approval request
        request_id = f"{state.get('session_id', 'unknown')}_{datetime.now().timestamp()}"

        # Determine what needs approval
        content_parts = []
        if state.get("code_results"):
            content_parts.append(f"Code:\n{state['code_results'].get('code', 'N/A')}")
        if state.get("compliance_flags"):
            content_parts.append(f"Compliance Issues: {state['compliance_flags']}")
        if state.get("pii_detected"):
            content_parts.append("⚠️ PII Detected in content")

        content = "\n\n".join(content_parts) if content_parts else "General approval required"

        request = self.approval_manager.create_request(
            request_id=request_id,
            state=state,
            content=content
        )

        # This is where we interrupt - in real implementation,
        # LangGraph will pause here until approval is given
        return {
            "approval_status": "pending",
            "next_agent": "END",  # Will resume after approval
            "requires_approval": True
        }

    def check_approval_status(self, request_id: str) -> Optional[ApprovalStatus]:
        """
        Check status of approval request.

        Args:
            request_id: Request identifier

        Returns:
            ApprovalStatus or None if not found
        """
        request = self.approval_manager.get_request(request_id)
        return request.status if request else None
