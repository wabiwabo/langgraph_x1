# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Enterprise-grade chatbot system built with LangGraph featuring:
- **Multi-agent architecture** with specialized agents (research, analysis, code, RAG, compliance, synthesis)
- **RAG system** with vector store (ChromaDB) for knowledge retrieval
- **Human-in-the-loop** approval workflows with interruption points
- **Real-time streaming** via WebSocket and Server-Sent Events
- **State persistence** using PostgreSQL checkpointing
- **Comprehensive observability** with Prometheus metrics and structured logging
- **Enterprise security** with JWT auth, rate limiting, PII detection

## Development Commands

### Setup and Installation
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env to add OPENAI_API_KEY
```

### Running the Application

```bash
# With Docker (recommended - includes all services)
docker-compose up -d

# View logs
docker-compose logs -f chatbot

# Stop services
docker-compose down

# Local development (requires Redis and PostgreSQL)
docker-compose up -d postgres redis  # Start dependencies
python -m uvicorn api.server:app --reload --host 0.0.0.0 --port 8000

# Run individual components
python chatbot.py  # Original simple chatbot (deprecated)
python example.py  # Example usage patterns
```

### Testing and Validation

```bash
# Run tests
pytest

# Run specific test file
pytest tests/test_agents.py -v

# With coverage
pytest --cov=. --cov-report=html

# Test API endpoints
curl http://localhost:8000/health

# Test chat endpoint
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_id": "test"}'
```

### Monitoring and Debugging

```bash
# View Prometheus metrics
curl http://localhost:9090/metrics

# Access Grafana dashboards
open http://localhost:3000  # admin/admin

# View structured logs
docker-compose logs -f chatbot | jq .

# Visualize graph
curl http://localhost:8000/graph/visualization
```

## Architecture

### Multi-Agent System Flow

The system uses a **supervisor pattern** where a central supervisor agent routes tasks to specialized agents:

1. **Supervisor Agent** (`agents/supervisor.py`)
   - Entry point for all requests
   - Analyzes user intent and routes to appropriate specialist
   - Uses conditional edges to determine next agent
   - Prevents infinite loops (max 5 agents in path)

2. **Specialist Agents** (`agents/specialist_agents.py`)
   - **ResearchAgent**: Information gathering, fact-finding (temperature: 0.3)
   - **AnalysisAgent**: Data analysis, pattern identification (temperature: 0.2)
   - **CodeAgent**: Code generation and review (temperature: 0.1)
   - **ComplianceAgent**: Security and compliance checking (temperature: 0.0)
   - **SynthesisAgent**: Combines results from multiple agents (temperature: 0.5)

3. **RAG Agent** (`rag/rag_agent.py`)
   - Retrieves relevant documents from vector store
   - Uses semantic search with ChromaDB
   - Formats context for LLM with source citations

4. **Human Approval Agent** (`hitl/approval_system.py`)
   - Creates approval requests for sensitive operations
   - Interrupts graph execution at specified points
   - Manages approval timeouts and status

### State Management

**AgentState** (`agents/state.py`) is the core state object flowing through the graph:

Key fields:
- `messages`: Conversation history (uses `add_messages` reducer)
- `next_agent`: Which agent to route to next
- `agent_path`: List of agents that have processed this request
- `processing_time`: Per-agent execution times
- `research_results`, `analysis_results`, `code_results`: Agent-specific outputs
- `retrieved_documents`: RAG search results
- `requires_approval`, `approval_status`: HITL workflow state
- `pii_detected`, `compliance_flags`: Security metadata

### LangGraph Structure

The graph is defined in `enterprise_graph.py`:

```
START -> supervisor -> [conditional routing] -> specialist_agent -> supervisor -> ... -> synthesis -> END
                                            \-> human_approval -> supervisor
```

- **Entry point**: Always starts at `supervisor`
- **Conditional edges**: `route_to_agent()` function determines next agent
- **Interruption**: Graph pauses at `human_approval` node when HITL is enabled
- **Checkpointing**: Uses `MemorySaver` or PostgreSQL for state persistence
- **Terminal nodes**: `synthesis` and `END`

### RAG System

**Components**:
1. **VectorStoreManager** (`rag/vector_store.py`)
   - Manages ChromaDB collection
   - Handles document ingestion and search
   - Uses OpenAI embeddings (text-embedding-3-small)

2. **RAGRetriever** (`rag/vector_store.py`)
   - Advanced retrieval with filtering and re-ranking
   - Supports metadata filtering
   - Returns formatted context with sources

3. **RAGAgent** (`rag/rag_agent.py`)
   - Integrates retrieval with generation
   - Injects retrieved context into system prompt
   - Tracks retrieval metrics

### API Architecture

**FastAPI Server** (`api/server.py`):

Endpoints:
- `POST /chat`: Synchronous chat
- `POST /chat/stream`: Server-Sent Events streaming
- `WS /ws/{session_id}`: WebSocket real-time bidirectional
- `GET /approvals/pending`: List pending approvals
- `POST /approvals/respond`: Approve/reject requests
- `POST /knowledge/add`: Add documents to vector store
- `GET /knowledge/search`: Search knowledge base
- `GET /health`: Health check
- `GET /metrics`: Prometheus metrics
- `GET /graph/visualization`: Mermaid diagram

**WebSocket Protocol**:
```json
// Client -> Server
{"message": "user message", "user_id": "user123"}

// Server -> Client
{"type": "ack", "message": "Processing..."}
{"type": "update", "data": {...}}
{"type": "complete", "message": "Done"}
{"type": "error", "error": "error message"}
```

## Key Implementation Patterns

### Adding a New Agent

1. Create agent class in `agents/specialist_agents.py`:
```python
class NewAgent:
    def __init__(self):
        self.llm = ChatOpenAI(...)
        self.system_prompt = "..."

    def __call__(self, state: AgentState) -> AgentState:
        # Process state
        response = self.llm.invoke(state["messages"])
        return {
            "messages": [response],
            "next_agent": "supervisor",
            "agent_path": state.get("agent_path", []) + ["new_agent"]
        }
```

2. Register in `enterprise_graph.py`:
```python
workflow.add_node("new_agent", self.new_agent)
workflow.add_edge("new_agent", "supervisor")
```

3. Update routing in `supervisor.py`:
```python
# Add to available agents list in system prompt
# Update route_to_agent() return type hint
```

### Implementing Custom Checkpointing

To use PostgreSQL instead of MemorySaver:

```python
from langgraph.checkpoint.postgres import PostgresSaver

checkpointer = PostgresSaver(connection_string=settings.postgres_url)
compiled_graph = workflow.compile(checkpointer=checkpointer)
```

### Adding Metrics

```python
from observability.metrics import Counter

my_metric = Counter('my_metric_name', 'Description', ['label1'])

# Track
my_metric.labels(label1="value").inc()
```

### Caching Responses

```python
from cache.redis_cache import response_cache

# Get or compute
response = response_cache.get_response(user_id, message)
if not response:
    response = compute_response()
    response_cache.cache_response(user_id, message, response, ttl=3600)
```

## Configuration

### Critical Environment Variables

**Required**:
- `OPENAI_API_KEY`: OpenAI API key for LLM and embeddings

**Database** (use Docker defaults for local dev):
- `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`
- `REDIS_HOST`, `REDIS_PORT`, `REDIS_DB`

**Features**:
- `HITL_ENABLED=true`: Enable human-in-the-loop
- `ENABLE_METRICS=true`: Enable Prometheus metrics
- `LANGCHAIN_TRACING_V2=true`: Enable LangSmith tracing (optional)

**Security**:
- `JWT_SECRET_KEY`: Generate with `openssl rand -hex 32`
- `RATE_LIMIT_PER_MINUTE=60`: API rate limit

## Common Development Tasks

### Modifying Agent Behavior

Agents use system prompts and temperature settings to control behavior:
- **Research/General**: temperature 0.3-0.5 (creative)
- **Analysis**: temperature 0.2 (focused)
- **Code**: temperature 0.1 (deterministic)
- **Compliance**: temperature 0.0 (strict)

System prompts in each agent class define:
- Role and responsibilities
- Output format (often JSON)
- Quality standards

### Debugging Graph Execution

1. Enable LangSmith tracing for visual execution trace
2. Check `agent_path` in final state to see routing
3. Inspect `processing_time` dict for performance bottlenecks
4. View structured logs for detailed events

### Managing Vector Store

```python
from rag.vector_store import VectorStoreManager

store = VectorStoreManager(collection_name="my_knowledge")

# Add documents
store.add_documents([
    {"content": "text", "metadata": {"source": "doc1"}}
])

# Search
results = store.search("query", k=5, filter={"source": "doc1"})

# Clear collection
store.clear()
```

### Human-in-the-Loop Testing

```python
# Start graph with HITL
result = graph.invoke(
    message="Generate code",
    requires_approval=True
)

# Graph will pause - get pending approvals
from hitl.approval_system import approval_manager
pending = approval_manager.get_pending_requests()

# Approve
approval_manager.approve(request_id, approved_by="tester")

# Resume execution
final_result = graph.resume_after_approval(session_id, approved=True)
```

## File Organization

### Core Components
- `enterprise_graph.py`: Main graph builder and orchestrator
- `config.py`: Centralized configuration with Pydantic Settings
- `agents/state.py`: Shared TypedDict state definitions

### Feature Modules
- `agents/`: Multi-agent system (supervisor + specialists)
- `rag/`: RAG implementation (vector store + retriever)
- `hitl/`: Human-in-the-loop approval system
- `api/`: FastAPI server with REST and WebSocket
- `cache/`: Redis caching layer
- `security/`: Authentication and authorization
- `observability/`: Metrics and structured logging

### Infrastructure
- `Dockerfile`: Multi-stage build for production
- `docker-compose.yml`: Full stack with dependencies
- `monitoring/`: Prometheus and Grafana configs

### Legacy (for reference)
- `chatbot.py`: Original simple implementation
- `example.py`: Basic usage examples

## Testing Strategy

### Unit Tests
Test individual agents and components:
```python
def test_research_agent():
    agent = ResearchAgent()
    state = create_test_state()
    result = agent(state)
    assert "research_results" in result
```

### Integration Tests
Test graph execution:
```python
def test_full_workflow():
    graph = create_enterprise_graph()
    result = graph.invoke(message="test", user_id="test")
    assert result["agent_path"]
```

### API Tests
Test endpoints:
```python
def test_chat_endpoint(client):
    response = client.post("/chat", json={"message": "test"})
    assert response.status_code == 200
```

## Performance Considerations

### Bottlenecks
- **LLM calls**: Each agent calls OpenAI (0.5-3s per call)
- **Vector search**: ChromaDB similarity search (50-200ms)
- **State serialization**: Checkpointing overhead

### Optimization Strategies
- **Parallel execution**: Agents run sequentially - consider parallel for independent tasks
- **Caching**: Redis caches responses (check before invoking graph)
- **Streaming**: Use WebSocket/SSE to show progress
- **Batching**: Batch multiple user messages when possible

## Security & Compliance

### PII Detection
ComplianceAgent scans for:
- Email addresses, phone numbers
- Social security numbers, credit cards
- Custom patterns via regex

### Rate Limiting
Enforced at API level via Redis:
- Default: 60 requests/minute per user
- Returns 429 status when exceeded

### Authentication
JWT-based:
- Generate token with user claims
- Validate on protected endpoints
- Use `Depends(get_current_user)` in FastAPI

## Deployment Checklist

1. Set secure `JWT_SECRET_KEY` in production
2. Configure proper PostgreSQL (not Docker default)
3. Set up Redis persistence (AOF or RDB)
4. Enable LangSmith tracing for monitoring
5. Configure Prometheus alerting rules
6. Set up log aggregation (ELK, Datadog, etc.)
7. Use production OpenAI API keys with rate limits
8. Configure CORS properly in `api/server.py`
9. Set up health checks and readiness probes
10. Enable HTTPS/TLS termination at load balancer

## Troubleshooting

### Graph doesn't route correctly
- Check supervisor system prompt includes all agents
- Verify `route_to_agent()` return type includes new agents
- Inspect `agent_path` to see where routing went wrong

### State not persisting
- Ensure checkpointing is enabled
- Check PostgreSQL connection
- Verify `thread_id` is passed consistently

### RAG not finding documents
- Check documents were added: `vector_store.vectorstore.get()`
- Verify embedding model matches
- Try lower similarity thresholds

### HITL not interrupting
- Ensure `interrupt_before=["human_approval"]` in compile
- Check `enable_hitl=True` in graph creation
- Verify routing includes human_approval node
