"""
Structured logging for enterprise chatbot.
"""
import logging
import json
from datetime import datetime
from typing import Dict, Any, Optional
from config import settings


class StructuredLogger:
    """Structured JSON logger for better observability."""

    def __init__(self, name: str):
        """
        Initialize structured logger.

        Args:
            name: Logger name
        """
        self.logger = logging.getLogger(name)
        self._setup_logger()

    def _setup_logger(self):
        """Setup logger with JSON formatting."""
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(JsonFormatter())
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

    def log_event(
        self,
        event_type: str,
        message: str,
        level: str = "info",
        **kwargs
    ):
        """
        Log a structured event.

        Args:
            event_type: Type of event
            message: Log message
            level: Log level
            **kwargs: Additional context
        """
        log_data = {
            "event_type": event_type,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            **kwargs
        }

        log_method = getattr(self.logger, level.lower(), self.logger.info)
        log_method(json.dumps(log_data))

    def log_agent_execution(
        self,
        agent_name: str,
        state: Dict[str, Any],
        duration: float,
        status: str = "success",
        error: Optional[str] = None
    ):
        """
        Log agent execution.

        Args:
            agent_name: Name of agent
            state: Agent state
            duration: Execution duration
            status: Execution status
            error: Error message if failed
        """
        self.log_event(
            event_type="agent_execution",
            message=f"Agent {agent_name} executed",
            agent_name=agent_name,
            session_id=state.get("session_id"),
            user_id=state.get("user_id"),
            duration=duration,
            status=status,
            error=error
        )

    def log_request(
        self,
        user_id: str,
        session_id: str,
        message: str,
        response_time: float
    ):
        """
        Log incoming request.

        Args:
            user_id: User identifier
            session_id: Session identifier
            message: User message
            response_time: Total response time
        """
        self.log_event(
            event_type="request",
            message="User request processed",
            user_id=user_id,
            session_id=session_id,
            message_length=len(message),
            response_time=response_time
        )

    def log_error(
        self,
        error_type: str,
        error_message: str,
        context: Dict[str, Any] = None
    ):
        """
        Log error with context.

        Args:
            error_type: Type of error
            error_message: Error message
            context: Additional context
        """
        self.log_event(
            event_type="error",
            message=error_message,
            level="error",
            error_type=error_type,
            context=context or {}
        )


class JsonFormatter(logging.Formatter):
    """JSON formatter for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON.

        Args:
            record: Log record

        Returns:
            JSON string
        """
        log_data = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)


# Global logger instance
enterprise_logger = StructuredLogger("enterprise_chatbot")
