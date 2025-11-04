"""
LangSmith configuration and utilities for enterprise chatbot.
"""
import os
from typing import Optional, Dict, Any
from datetime import datetime
from langsmith import Client
from langsmith.run_helpers import traceable, get_current_run_tree
from config import settings
import random


class LangSmithManager:
    """Manages LangSmith tracing and monitoring."""

    def __init__(self):
        """Initialize LangSmith manager."""
        self.enabled = settings.langchain_tracing_v2
        self.client: Optional[Client] = None
        self.sample_rate = float(os.getenv("LANGSMITH_SAMPLE_RATE", "1.0"))

        if self.enabled and settings.langchain_api_key:
            self._configure()

    def _configure(self):
        """Configure LangSmith client."""
        try:
            # Set environment variables
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            os.environ["LANGCHAIN_API_KEY"] = settings.langchain_api_key
            os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project
            os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"

            # Initialize client
            self.client = Client(
                api_key=settings.langchain_api_key,
                api_url="https://api.smith.langchain.com"
            )

            print(f"✓ LangSmith enabled for project: {settings.langchain_project}")

        except Exception as e:
            print(f"⚠ LangSmith configuration failed: {e}")
            self.enabled = False

    def should_trace(self) -> bool:
        """
        Determine if current request should be traced.

        Returns:
            True if should trace based on sampling rate
        """
        if not self.enabled:
            return False

        return random.random() < self.sample_rate

    def create_tags(
        self,
        user_id: str,
        session_id: str,
        environment: str = "production",
        **kwargs
    ) -> list[str]:
        """
        Create tags for LangSmith traces.

        Args:
            user_id: User identifier
            session_id: Session identifier
            environment: Deployment environment
            **kwargs: Additional tags

        Returns:
            List of tags
        """
        tags = [
            f"env:{environment}",
            f"user:{user_id}",
            f"session:{session_id}",
            "service:enterprise-chatbot",
            "version:1.0.0"
        ]

        # Add custom tags
        for key, value in kwargs.items():
            tags.append(f"{key}:{value}")

        return tags

    def create_metadata(
        self,
        user_id: str,
        session_id: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create metadata for LangSmith traces.

        Args:
            user_id: User identifier
            session_id: Session identifier
            **kwargs: Additional metadata

        Returns:
            Dictionary of metadata
        """
        metadata = {
            "user_id": user_id,
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "service": "enterprise-chatbot",
            "version": "1.0.0",
            **kwargs
        }

        return metadata

    def add_feedback(
        self,
        run_id: str,
        score: float,
        comment: Optional[str] = None,
        feedback_key: str = "user_rating"
    ) -> bool:
        """
        Add feedback to a LangSmith run.

        Args:
            run_id: LangSmith run ID
            score: Feedback score (0-1)
            comment: Optional comment
            feedback_key: Feedback key name

        Returns:
            True if successful
        """
        if not self.client:
            return False

        try:
            self.client.create_feedback(
                run_id=run_id,
                key=feedback_key,
                score=score,
                comment=comment
            )
            return True
        except Exception as e:
            print(f"Failed to add feedback: {e}")
            return False

    def create_dataset(
        self,
        name: str,
        description: str,
        examples: list[Dict[str, Any]]
    ) -> Optional[str]:
        """
        Create a dataset in LangSmith.

        Args:
            name: Dataset name
            description: Dataset description
            examples: List of examples with inputs/outputs

        Returns:
            Dataset ID if successful
        """
        if not self.client:
            return None

        try:
            # Create dataset
            dataset = self.client.create_dataset(
                dataset_name=name,
                description=description
            )

            # Add examples
            for example in examples:
                self.client.create_example(
                    inputs=example.get("inputs", {}),
                    outputs=example.get("outputs", {}),
                    dataset_id=dataset.id
                )

            return dataset.id

        except Exception as e:
            print(f"Failed to create dataset: {e}")
            return None

    def get_recent_runs(
        self,
        limit: int = 100,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> list:
        """
        Get recent runs from LangSmith.

        Args:
            limit: Maximum number of runs
            filter_dict: Filter criteria

        Returns:
            List of runs
        """
        if not self.client:
            return []

        try:
            runs = list(self.client.list_runs(
                project_name=settings.langchain_project,
                limit=limit,
                filter=filter_dict
            ))
            return runs
        except Exception as e:
            print(f"Failed to get runs: {e}")
            return []

    def get_run_stats(self) -> Dict[str, Any]:
        """
        Get statistics from recent runs.

        Returns:
            Dictionary with stats
        """
        runs = self.get_recent_runs(limit=1000)

        if not runs:
            return {}

        total_runs = len(runs)
        successful_runs = sum(1 for r in runs if not r.error)
        total_tokens = sum(r.total_tokens or 0 for r in runs)
        avg_latency = sum(r.latency or 0 for r in runs) / total_runs if total_runs > 0 else 0

        return {
            "total_runs": total_runs,
            "successful_runs": successful_runs,
            "error_rate": (total_runs - successful_runs) / total_runs if total_runs > 0 else 0,
            "total_tokens": total_tokens,
            "avg_latency_ms": avg_latency * 1000,
            "estimated_cost_usd": self._estimate_cost(total_tokens)
        }

    def _estimate_cost(self, total_tokens: int) -> float:
        """
        Estimate cost based on token usage.

        Args:
            total_tokens: Total token count

        Returns:
            Estimated cost in USD
        """
        # Rough estimate for gpt-4o-mini
        # Input: $0.15 / 1M tokens, Output: $0.60 / 1M tokens
        # Average: ~$0.40 / 1M tokens
        return (total_tokens / 1_000_000) * 0.40


# Global LangSmith manager
langsmith_manager = LangSmithManager()


def traceable_agent(name: str, run_type: str = "chain"):
    """
    Decorator for making agents traceable in LangSmith.

    Args:
        name: Agent name
        run_type: Run type (chain, llm, tool, etc.)

    Returns:
        Decorator function
    """
    def decorator(func):
        if not langsmith_manager.enabled:
            # If LangSmith disabled, return original function
            return func

        @traceable(run_type=run_type, name=name)
        def wrapper(*args, **kwargs):
            # Add metadata to current run
            run_tree = get_current_run_tree()
            if run_tree:
                run_tree.metadata.update({
                    "agent": name,
                    "timestamp": datetime.now().isoformat()
                })

            return func(*args, **kwargs)

        return wrapper

    return decorator


def add_run_metadata(metadata: Dict[str, Any]):
    """
    Add metadata to current LangSmith run.

    Args:
        metadata: Metadata to add
    """
    if not langsmith_manager.enabled:
        return

    try:
        run_tree = get_current_run_tree()
        if run_tree:
            run_tree.metadata.update(metadata)
    except Exception:
        pass  # Fail silently


def add_run_tags(tags: list[str]):
    """
    Add tags to current LangSmith run.

    Args:
        tags: Tags to add
    """
    if not langsmith_manager.enabled:
        return

    try:
        run_tree = get_current_run_tree()
        if run_tree:
            existing_tags = run_tree.tags or []
            run_tree.tags = list(set(existing_tags + tags))
    except Exception:
        pass  # Fail silently


# PII Redaction for LangSmith
import re

def redact_pii(text: str) -> str:
    """
    Redact PII from text before sending to LangSmith.

    Args:
        text: Text to redact

    Returns:
        Redacted text
    """
    # Redact emails
    text = re.sub(
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        '[EMAIL_REDACTED]',
        text
    )

    # Redact phone numbers
    text = re.sub(
        r'\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.]?([0-9]{3})[-.]?([0-9]{4})\b',
        '[PHONE_REDACTED]',
        text
    )

    # Redact SSN
    text = re.sub(
        r'\b\d{3}-\d{2}-\d{4}\b',
        '[SSN_REDACTED]',
        text
    )

    # Redact credit cards
    text = re.sub(
        r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
        '[CC_REDACTED]',
        text
    )

    return text
