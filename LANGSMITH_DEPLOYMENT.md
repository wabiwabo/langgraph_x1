# LangSmith Deployment Guide

Complete guide for deploying the Enterprise LangGraph Chatbot with LangSmith integration for monitoring, tracing, and debugging.

## Table of Contents
1. [LangSmith Overview](#langsmith-overview)
2. [Setup LangSmith Account](#setup-langsmith-account)
3. [Configuration](#configuration)
4. [Deployment Options](#deployment-options)
5. [Monitoring & Tracing](#monitoring--tracing)
6. [Best Practices](#best-practices)
7. [Troubleshooting](#troubleshooting)

## LangSmith Overview

LangSmith provides:
- **Tracing**: Visualize agent execution flow
- **Monitoring**: Track performance metrics
- **Debugging**: Inspect LLM calls and responses
- **Evaluation**: Test and evaluate agent performance
- **Analytics**: Usage patterns and cost analysis

## Setup LangSmith Account

### 1. Create LangSmith Account

Visit [https://smith.langchain.com](https://smith.langchain.com) and sign up.

### 2. Get API Key

1. Go to Settings → API Keys
2. Create a new API key
3. Copy the key (it starts with `ls__`)

### 3. Create Project

1. Go to Projects
2. Click "New Project"
3. Name it (e.g., "enterprise-chatbot-prod")
4. Copy the project name

## Configuration

### Option 1: Environment Variables (Recommended for Production)

Update your `.env` file:

```bash
# LangSmith Configuration
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__your_api_key_here
LANGCHAIN_PROJECT=enterprise-chatbot-prod
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com

# Optional: Additional settings
LANGCHAIN_SESSION=production-session-1
```

### Option 2: Programmatic Configuration

Create `langsmith_config.py`:

```python
"""
LangSmith configuration for enterprise chatbot.
"""
import os
from langsmith import Client
from config import settings


def configure_langsmith():
    """Configure LangSmith for tracing and monitoring."""

    if not settings.langchain_api_key:
        print("Warning: LangSmith API key not configured")
        return None

    # Set environment variables
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_API_KEY"] = settings.langchain_api_key
    os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project

    # Initialize client
    client = Client(
        api_key=settings.langchain_api_key,
        api_url="https://api.smith.langchain.com"
    )

    return client


def create_langsmith_tags(
    user_id: str,
    session_id: str,
    environment: str = "production"
) -> dict:
    """
    Create tags for LangSmith traces.

    Args:
        user_id: User identifier
        session_id: Session identifier
        environment: Deployment environment

    Returns:
        Dictionary of tags
    """
    return {
        "user_id": user_id,
        "session_id": session_id,
        "environment": environment,
        "service": "enterprise-chatbot"
    }


# Initialize on import if configured
langsmith_client = configure_langsmith()
```

### Option 3: Docker Compose Configuration

Update `docker-compose.yml`:

```yaml
services:
  chatbot:
    environment:
      # ... existing vars ...
      - LANGCHAIN_TRACING_V2=true
      - LANGCHAIN_API_KEY=${LANGCHAIN_API_KEY}
      - LANGCHAIN_PROJECT=${LANGCHAIN_PROJECT:-enterprise-chatbot-prod}
      - LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
```

Then create `.env`:

```bash
LANGCHAIN_API_KEY=ls__your_api_key_here
LANGCHAIN_PROJECT=enterprise-chatbot-prod
```

## Deployment Options

### Option 1: Docker Deployment with LangSmith

```bash
# 1. Configure environment
cat >> .env << EOF
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__your_api_key_here
LANGCHAIN_PROJECT=enterprise-chatbot-prod
EOF

# 2. Start services
docker-compose up -d

# 3. Verify tracing
docker-compose logs chatbot | grep -i langsmith

# 4. Test
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Test LangSmith tracing", "user_id": "test"}'

# 5. Check LangSmith dashboard
# Visit https://smith.langchain.com and view your project
```

### Option 2: Local Development with LangSmith

```bash
# 1. Export environment variables
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY=ls__your_api_key_here
export LANGCHAIN_PROJECT=enterprise-chatbot-dev

# 2. Run locally
python -m uvicorn api.server:app --reload

# 3. Test
python -c "
from enterprise_graph import create_enterprise_graph
graph = create_enterprise_graph()
result = graph.invoke(message='Test trace', user_id='dev')
print(f'Check LangSmith for trace: {result.get(\"session_id\")}')
"
```

### Option 3: Kubernetes Deployment with LangSmith

Create `k8s/langsmith-secret.yaml`:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: langsmith-credentials
  namespace: chatbot
type: Opaque
stringData:
  LANGCHAIN_API_KEY: "ls__your_api_key_here"
  LANGCHAIN_PROJECT: "enterprise-chatbot-prod"
```

Update `k8s/deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: enterprise-chatbot
spec:
  template:
    spec:
      containers:
      - name: chatbot
        image: enterprise-chatbot:latest
        env:
        - name: LANGCHAIN_TRACING_V2
          value: "true"
        - name: LANGCHAIN_API_KEY
          valueFrom:
            secretKeyRef:
              name: langsmith-credentials
              key: LANGCHAIN_API_KEY
        - name: LANGCHAIN_PROJECT
          valueFrom:
            secretKeyRef:
              name: langsmith-credentials
              key: LANGCHAIN_PROJECT
        - name: LANGCHAIN_ENDPOINT
          value: "https://api.smith.langchain.com"
```

Deploy:

```bash
# Apply secret
kubectl apply -f k8s/langsmith-secret.yaml

# Deploy application
kubectl apply -f k8s/deployment.yaml

# Verify
kubectl logs -f deployment/enterprise-chatbot -n chatbot
```

## Monitoring & Tracing

### Viewing Traces in LangSmith

1. **Go to LangSmith Dashboard**: https://smith.langchain.com
2. **Select Your Project**: "enterprise-chatbot-prod"
3. **View Traces**:
   - Click "Traces" tab
   - See all LLM calls and agent executions
   - Filter by user_id, session_id, status
   - Inspect inputs, outputs, latency

### Understanding Trace Structure

Your enterprise chatbot creates hierarchical traces:

```
Root Trace: User Request
├── Supervisor Agent
│   └── LLM Call (routing decision)
├── RAG Agent
│   ├── Vector Search
│   └── LLM Call (with context)
├── Research Agent
│   └── LLM Call (research)
├── Analysis Agent
│   └── LLM Call (analysis)
└── Synthesis Agent
    └── LLM Call (final response)
```

### Key Metrics to Monitor

In LangSmith, track:
- **Latency**: Total request time, per-agent time
- **Token Usage**: Prompt tokens, completion tokens, cost
- **Error Rate**: Failed traces, error types
- **Agent Utilization**: Which agents are most used
- **User Patterns**: Common queries, usage patterns

### Custom Metadata in Traces

Enhance traces with custom metadata:

```python
from langsmith import traceable
from langsmith.run_helpers import get_current_run_tree

@traceable(
    run_type="chain",
    name="enterprise_chat",
    metadata={
        "environment": "production",
        "version": "1.0.0"
    }
)
def chat_with_metadata(message: str, user_id: str):
    """Chat with custom metadata for LangSmith."""

    # Get current run for adding metadata
    run_tree = get_current_run_tree()
    if run_tree:
        run_tree.metadata.update({
            "user_id": user_id,
            "message_length": len(message),
            "timestamp": datetime.now().isoformat()
        })

    graph = create_enterprise_graph()
    result = graph.invoke(message=message, user_id=user_id)

    return result
```

### Setting Up Alerts

In LangSmith dashboard:

1. Go to **Monitors** → **Create Monitor**
2. Configure alerts for:
   - High error rate (> 5%)
   - High latency (> 10s p95)
   - High token usage (> 10k tokens/hour)
   - Failed traces
3. Set notification channels (Email, Slack, Webhook)

## Advanced LangSmith Features

### 1. Tagging for Organization

Add tags to traces for better organization:

```python
from langsmith import Client

client = Client()

def chat_with_tags(message: str, user_id: str, environment: str):
    """Chat with custom tags."""

    tags = [
        f"env:{environment}",
        f"user:{user_id}",
        "feature:multi-agent",
        "version:1.0.0"
    ]

    result = graph.invoke(
        message=message,
        user_id=user_id,
        langsmith_extra={
            "tags": tags,
            "metadata": {
                "environment": environment,
                "feature_flags": ["rag", "hitl", "streaming"]
            }
        }
    )

    return result
```

### 2. Feedback Collection

Collect user feedback in LangSmith:

```python
from langsmith import Client

client = Client()

def submit_feedback(run_id: str, score: float, comment: str = None):
    """
    Submit feedback for a trace.

    Args:
        run_id: LangSmith run ID
        score: Feedback score (0-1)
        comment: Optional feedback comment
    """
    client.create_feedback(
        run_id=run_id,
        key="user_rating",
        score=score,
        comment=comment
    )
```

Add to your API:

```python
@app.post("/feedback")
async def submit_user_feedback(
    run_id: str,
    rating: float,
    comment: Optional[str] = None
):
    """Submit user feedback to LangSmith."""
    from langsmith import Client

    client = Client()
    client.create_feedback(
        run_id=run_id,
        key="user_rating",
        score=rating / 5.0,  # Normalize to 0-1
        comment=comment
    )

    return {"status": "success"}
```

### 3. Dataset Creation for Testing

Create test datasets in LangSmith:

```python
from langsmith import Client

client = Client()

# Create dataset
dataset = client.create_dataset(
    dataset_name="chatbot-test-cases",
    description="Test cases for enterprise chatbot"
)

# Add examples
test_cases = [
    {
        "inputs": {"message": "What is quantum computing?", "user_id": "test1"},
        "outputs": {"should_use_agent": "research"}
    },
    {
        "inputs": {"message": "Analyze our Q4 revenue", "user_id": "test2"},
        "outputs": {"should_use_agent": "analysis"}
    },
    {
        "inputs": {"message": "Generate a Python function", "user_id": "test3"},
        "outputs": {"should_use_agent": "code"}
    }
]

for case in test_cases:
    client.create_example(
        inputs=case["inputs"],
        outputs=case["outputs"],
        dataset_id=dataset.id
    )

print(f"Created dataset: {dataset.id}")
```

### 4. Automated Evaluation

Run automated evaluations:

```python
from langsmith.evaluation import evaluate

def test_chatbot():
    """Evaluate chatbot against test dataset."""

    def run_chatbot(inputs: dict) -> dict:
        """Run chatbot for evaluation."""
        graph = create_enterprise_graph()
        result = graph.invoke(**inputs)
        return {"response": result}

    # Run evaluation
    results = evaluate(
        run_chatbot,
        data="chatbot-test-cases",
        evaluators=[
            # Add custom evaluators
        ],
        experiment_prefix="chatbot-eval"
    )

    return results
```

## Best Practices

### 1. Project Organization

Use separate projects for environments:
- `enterprise-chatbot-dev`: Development
- `enterprise-chatbot-staging`: Staging
- `enterprise-chatbot-prod`: Production

### 2. Sampling in Production

For high-volume production, use sampling:

```python
import random

def should_trace() -> bool:
    """Sample 10% of requests for tracing."""
    return random.random() < 0.1

# In your graph invocation
if should_trace():
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
else:
    os.environ["LANGCHAIN_TRACING_V2"] = "false"

result = graph.invoke(...)
```

### 3. PII Handling

Redact PII before sending to LangSmith:

```python
import re

def redact_pii(text: str) -> str:
    """Redact PII from text."""
    # Redact emails
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', text)
    # Redact phone numbers
    text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE]', text)
    # Redact SSN
    text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[SSN]', text)
    return text

# Apply before tracing
message = redact_pii(user_message)
```

### 4. Cost Management

Monitor and control costs:

1. Set budget alerts in LangSmith
2. Use cheaper models for non-critical agents
3. Implement caching to reduce API calls
4. Sample traces in high-volume scenarios

### 5. Error Handling

Handle LangSmith failures gracefully:

```python
try:
    # Enable tracing
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    result = graph.invoke(...)
except Exception as e:
    # Log but don't fail if tracing fails
    logger.error(f"LangSmith tracing failed: {e}")
    # Disable tracing and retry
    os.environ["LANGCHAIN_TRACING_V2"] = "false"
    result = graph.invoke(...)
```

## Monitoring Dashboard Setup

Create a custom LangSmith monitoring dashboard:

### 1. Key Metrics to Display

- **Request Volume**: Requests per hour/day
- **Average Latency**: P50, P95, P99
- **Error Rate**: Failed traces percentage
- **Token Usage**: Total tokens, cost estimate
- **Agent Distribution**: Which agents are used most
- **User Activity**: Active users, popular queries

### 2. Setting Up Views

1. Go to LangSmith → Your Project
2. Click "Monitors" → "Create Monitor"
3. Configure:
   - **Name**: "Production Health"
   - **Filters**: environment=production
   - **Metrics**: latency, error_rate, token_count
   - **Alerts**: Set thresholds

### 3. Integrating with Grafana

Export LangSmith metrics to Grafana:

```python
from langsmith import Client
from observability.metrics import Gauge

client = Client()

# Sync LangSmith metrics to Prometheus
langsmith_latency = Gauge('langsmith_latency_seconds', 'LangSmith trace latency')
langsmith_tokens = Gauge('langsmith_tokens_total', 'LangSmith token usage')

def sync_langsmith_metrics():
    """Sync LangSmith metrics to Prometheus."""
    # Get recent runs
    runs = client.list_runs(
        project_name="enterprise-chatbot-prod",
        limit=100
    )

    for run in runs:
        if run.latency:
            langsmith_latency.set(run.latency)
        if run.total_tokens:
            langsmith_tokens.set(run.total_tokens)
```

## Troubleshooting

### Issue: Traces Not Appearing

**Check**:
```bash
# Verify environment variables
echo $LANGCHAIN_TRACING_V2
echo $LANGCHAIN_API_KEY
echo $LANGCHAIN_PROJECT

# Check API connectivity
curl -H "x-api-key: $LANGCHAIN_API_KEY" \
  https://api.smith.langchain.com/info

# Check application logs
docker-compose logs chatbot | grep -i langsmith
```

**Solution**:
- Ensure `LANGCHAIN_TRACING_V2=true` (not "True" or "TRUE")
- Verify API key is correct and active
- Check network connectivity to api.smith.langchain.com
- Ensure project name matches exactly

### Issue: High Latency

**Check LangSmith overhead**:
- Tracing adds ~50-100ms overhead
- Use sampling for high-volume production
- Check network latency to LangSmith API

**Solution**:
```python
# Implement sampling
TRACE_SAMPLE_RATE = 0.1  # 10% of requests

import random
if random.random() < TRACE_SAMPLE_RATE:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
```

### Issue: Missing Metadata

**Ensure metadata is passed**:

```python
result = graph.invoke(
    message=message,
    user_id=user_id,
    # Pass metadata through config
    config={
        "metadata": {
            "user_id": user_id,
            "session_id": session_id,
            "environment": "production"
        },
        "tags": ["production", "multi-agent"]
    }
)
```

### Issue: Cost Too High

**Reduce costs**:
1. Enable sampling (trace 10-20% of requests)
2. Set retention policies in LangSmith
3. Use cheaper models for tracing-enabled requests
4. Implement local logging for high-volume scenarios

## Complete Deployment Example

```bash
#!/bin/bash
# deploy_with_langsmith.sh

# 1. Configure LangSmith
cat > .env << EOF
# OpenAI
OPENAI_API_KEY=sk-your-openai-key

# LangSmith
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__your-langsmith-key
LANGCHAIN_PROJECT=enterprise-chatbot-prod
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com

# Other configs...
EOF

# 2. Build and deploy
docker-compose build
docker-compose up -d

# 3. Verify deployment
echo "Waiting for services to start..."
sleep 10

# 4. Test with tracing
echo "Testing chatbot with LangSmith tracing..."
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Test LangSmith integration",
    "user_id": "deploy_test"
  }'

# 5. Check LangSmith
echo "✓ Deployment complete!"
echo "→ Check traces at: https://smith.langchain.com"
echo "→ Project: enterprise-chatbot-prod"
echo "→ API Health: http://localhost:8000/health"
echo "→ Metrics: http://localhost:9090/metrics"
```

## Resources

- **LangSmith Docs**: https://docs.smith.langchain.com
- **LangChain Docs**: https://python.langchain.com/docs/langsmith
- **API Reference**: https://api.smith.langchain.com/redoc
- **Community**: https://github.com/langchain-ai/langsmith-sdk

## Support

For issues with LangSmith:
- LangSmith Support: support@langchain.dev
- Discord: https://discord.gg/langchain
- GitHub Issues: https://github.com/langchain-ai/langsmith-sdk/issues
