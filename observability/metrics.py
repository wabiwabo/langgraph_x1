"""
Prometheus metrics for monitoring.
"""
from prometheus_client import Counter, Histogram, Gauge, Info
from functools import wraps
import time
from typing import Callable


# Request metrics
request_count = Counter(
    'chatbot_requests_total',
    'Total number of requests',
    ['user_id', 'agent', 'status']
)

request_duration = Histogram(
    'chatbot_request_duration_seconds',
    'Request duration in seconds',
    ['agent'],
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0)
)

# Agent metrics
agent_invocations = Counter(
    'chatbot_agent_invocations_total',
    'Total agent invocations',
    ['agent_name', 'status']
)

agent_errors = Counter(
    'chatbot_agent_errors_total',
    'Total agent errors',
    ['agent_name', 'error_type']
)

# RAG metrics
rag_retrievals = Counter(
    'chatbot_rag_retrievals_total',
    'Total RAG retrievals',
    ['status']
)

rag_documents_retrieved = Histogram(
    'chatbot_rag_documents_count',
    'Number of documents retrieved per query',
    buckets=(1, 2, 5, 10, 20, 50)
)

# HITL metrics
hitl_requests = Counter(
    'chatbot_hitl_requests_total',
    'Total HITL approval requests',
    ['status']
)

hitl_approval_time = Histogram(
    'chatbot_hitl_approval_duration_seconds',
    'Time to approval/rejection',
    buckets=(1, 5, 10, 30, 60, 300, 600, 1800)
)

# System metrics
active_sessions = Gauge(
    'chatbot_active_sessions',
    'Number of active sessions'
)

token_usage = Counter(
    'chatbot_token_usage_total',
    'Total tokens used',
    ['model', 'type']  # type: prompt/completion
)

# Info metrics
system_info = Info(
    'chatbot_system',
    'System information'
)


def track_agent_execution(agent_name: str):
    """
    Decorator to track agent execution metrics.

    Args:
        agent_name: Name of the agent
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            status = "success"

            try:
                result = func(*args, **kwargs)
                agent_invocations.labels(agent_name=agent_name, status="success").inc()
                return result
            except Exception as e:
                status = "error"
                agent_invocations.labels(agent_name=agent_name, status="error").inc()
                agent_errors.labels(
                    agent_name=agent_name,
                    error_type=type(e).__name__
                ).inc()
                raise
            finally:
                duration = time.time() - start_time
                request_duration.labels(agent=agent_name).observe(duration)

        return wrapper
    return decorator


def track_rag_retrieval(num_documents: int, status: str = "success"):
    """
    Track RAG retrieval metrics.

    Args:
        num_documents: Number of documents retrieved
        status: Retrieval status
    """
    rag_retrievals.labels(status=status).inc()
    rag_documents_retrieved.observe(num_documents)


def track_hitl_request(status: str, duration: float = None):
    """
    Track HITL approval metrics.

    Args:
        status: Approval status (pending/approved/rejected)
        duration: Time to approval (seconds)
    """
    hitl_requests.labels(status=status).inc()
    if duration is not None:
        hitl_approval_time.observe(duration)


def track_token_usage(model: str, prompt_tokens: int, completion_tokens: int):
    """
    Track token usage.

    Args:
        model: Model name
        prompt_tokens: Number of prompt tokens
        completion_tokens: Number of completion tokens
    """
    token_usage.labels(model=model, type="prompt").inc(prompt_tokens)
    token_usage.labels(model=model, type="completion").inc(completion_tokens)
