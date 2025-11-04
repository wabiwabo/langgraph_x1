# Enterprise LangGraph Chatbot

An enterprise-grade multi-agent chatbot system built with LangGraph, designed for production use with comprehensive features including retrieval-augmented generation (RAG), human-in-the-loop workflows, real-time streaming, and full observability.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/LangGraph-latest-green.svg)](https://github.com/langchain-ai/langgraph)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Overview

This system implements a sophisticated multi-agent architecture using LangGraph's state machine capabilities. The design follows enterprise best practices for scalability, security, and maintainability.

## Key Features

### Multi-Agent Architecture
- **Supervisor Pattern**: Central routing agent that analyzes user intent and delegates to appropriate specialists
- **Specialized Agents**: Six domain-specific agents (Research, Analysis, Code, RAG, Compliance, Synthesis)
- **Dynamic Routing**: Conditional edge routing based on task requirements
- **Loop Prevention**: Built-in safeguards against infinite routing loops

### Human-in-the-Loop (HITL)
- **Approval Workflows**: Configurable interruption points for sensitive operations
- **Timeout Management**: Automatic approval timeout handling
- **Audit Trail**: Complete logging of approval decisions

### Retrieval-Augmented Generation
- **Vector Store**: ChromaDB integration for semantic search
- **Metadata Filtering**: Advanced query capabilities with metadata support
- **Source Attribution**: Automatic citation of retrieved documents
- **Embedding Model**: OpenAI text-embedding-3-small

### Real-time Communication
- **WebSocket Support**: Bidirectional real-time messaging
- **Server-Sent Events**: Streaming responses for improved UX
- **REST API**: Standard HTTP endpoints with OpenAPI documentation

### State Management
- **PostgreSQL Checkpointing**: Persistent state storage for conversation continuity
- **Redis Caching**: Response caching to reduce latency and costs
- **State Transitions**: Complete audit trail of state changes

### Observability
- **Prometheus Metrics**: Comprehensive system and business metrics
- **Grafana Dashboards**: Pre-configured visualization dashboards
- **Structured Logging**: JSON-formatted logs for easy parsing
- **LangSmith Integration**: Optional execution tracing and debugging

### Security
- **JWT Authentication**: Token-based user authentication
- **Rate Limiting**: Redis-based rate limiting (configurable per user)
- **PII Detection**: Automatic detection and handling of sensitive data
- **Input Validation**: Pydantic-based request validation
- **CORS Configuration**: Configurable cross-origin resource sharing

## Getting Started

### Prerequisites

- Docker 20.10+ and Docker Compose v2.0+
- OpenAI API key
- Python 3.11+ (for local development)
- 4GB RAM minimum, 8GB recommended

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/wabiwabo/langgraph_x1.git
   cd langgraph_x1
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set the following required variables:
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `JWT_SECRET_KEY`: Generate with `openssl rand -hex 32`

3. **Start the services**
   ```bash
   docker-compose up -d
   ```

4. **Verify deployment**
   ```bash
   curl http://localhost:8000/health
   ```

   Expected response:
   ```json
   {"status":"healthy","timestamp":"...","version":"1.0.0"}
   ```

### Service Endpoints

| Service | URL | Credentials |
|---------|-----|-------------|
| API Server | http://localhost:8000 | N/A |
| API Documentation | http://localhost:8000/docs | N/A |
| Grafana Dashboard | http://localhost:3006 | admin / admin |
| Prometheus | http://localhost:9091 | N/A |

## Documentation

Comprehensive documentation is available for all aspects of the system:

| Document | Purpose |
|----------|---------|
| [DEPLOYMENT.md](DEPLOYMENT.md) | Deployment options (Docker, Kubernetes, Cloud platforms) |
| [TESTING_GUIDE.md](TESTING_GUIDE.md) | Testing strategies and test execution |
| [STUDIO_QUICKSTART.md](STUDIO_QUICKSTART.md) | LangGraph Studio setup guide |
| [VISUALIZATION_QUICKSTART.md](VISUALIZATION_QUICKSTART.md) | Graph visualization options |
| [LANGSMITH_INTEGRATION.md](LANGSMITH_INTEGRATION.md) | LangSmith tracing and monitoring |
| [CLAUDE.md](CLAUDE.md) | Architecture and development guide |

## Testing

### Interactive Testing

Run the interactive test suite:
```bash
python3 test_chatbot.py
```

Available commands:
- `health` - Check API health status
- `search <query>` - Search knowledge base
- `test` - Run full test suite
- `quit` - Exit

### Demo Scenarios

Execute pre-configured demo scenarios:
```bash
python3 demo.py
```

### LangGraph Studio

For visual development and debugging:
```bash
langgraph studio
```

Access at http://localhost:8123

## Architecture

### System Overview

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
┌──────▼────────────────────────────────┐
│     FastAPI Server (Port 8000)        │
│  REST │ WebSocket │ Server-Sent Events│
└──────┬────────────────────────────────┘
       │
┌──────▼──────────┐
│ LangGraph Engine│
│   ┌──────────┐  │
│   │Supervisor│  │
│   └────┬─────┘  │
│        │        │
│   ┌────▼──────────────┐
│   │ Specialist Agents │
│   │ • Research        │
│   │ • Analysis        │
│   │ • Code            │
│   │ • RAG             │
│   │ • Compliance      │
│   │ • Synthesis       │
│   └───────────────────┘
└────────┬───────────────┘
         │
    ┌────┴────┬──────┬────────┐
    │         │      │        │
┌───▼──┐ ┌───▼──┐ ┌─▼──┐ ┌──▼────┐
│Postgres│ │Redis│ │Chroma│ │Prometheus│
└────────┘ └─────┘ └────┘ └─────────┘
```

### Execution Flow

1. **Request Reception**: Client sends request via REST/WebSocket/SSE
2. **Supervisor Analysis**: Central agent analyzes intent and determines routing
3. **Specialist Processing**: Task delegated to appropriate specialist agent(s)
4. **State Management**: State persisted to PostgreSQL, cached in Redis
5. **Response Synthesis**: Results combined and formatted for client
6. **Metrics Collection**: Performance and business metrics recorded

## Project Structure

```
langgraph_x1/
├── agents/                    # Multi-agent system implementation
│   ├── __init__.py
│   ├── specialist_agents.py  # Domain-specific agents
│   ├── state.py              # Shared state definitions
│   └── supervisor.py         # Central routing logic
├── rag/                      # Retrieval-augmented generation
│   ├── __init__.py
│   ├── rag_agent.py          # RAG integration
│   └── vector_store.py       # ChromaDB vector store
├── hitl/                     # Human-in-the-loop workflows
│   ├── __init__.py
│   └── approval_system.py    # Approval management
├── api/                      # API server
│   ├── __init__.py
│   └── server.py             # FastAPI endpoints
├── cache/                    # Caching layer
│   ├── __init__.py
│   └── redis_cache.py        # Redis integration
├── security/                 # Security components
│   ├── __init__.py
│   └── auth.py               # Authentication & authorization
├── observability/            # Monitoring and logging
│   ├── __init__.py
│   ├── logging.py            # Structured logging
│   └── metrics.py            # Prometheus metrics
├── monitoring/               # Monitoring configuration
│   └── prometheus.yml        # Prometheus config
├── enterprise_graph.py       # Main graph orchestrator
├── config.py                 # Configuration management
├── docker-compose.yml        # Docker services definition
├── Dockerfile                # Container image
├── requirements.txt          # Python dependencies
└── langgraph.json           # LangGraph Studio config
```

## Configuration

### Environment Variables

Required variables in `.env`:

| Variable | Description | Example |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | `sk-...` |
| `OPENAI_MODEL` | LLM model to use | `gpt-4o-mini` |
| `JWT_SECRET_KEY` | JWT signing key | Generated via `openssl rand -hex 32` |
| `POSTGRES_*` | PostgreSQL connection | See `.env.example` |
| `REDIS_*` | Redis connection | See `.env.example` |

Optional variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `HITL_ENABLED` | Enable human-in-the-loop | `true` |
| `ENABLE_METRICS` | Enable Prometheus metrics | `true` |
| `RATE_LIMIT_PER_MINUTE` | API rate limit | `60` |
| `LANGCHAIN_TRACING_V2` | Enable LangSmith tracing | `false` |

## Deployment

### Docker Deployment

Production deployment with Docker Compose:

```bash
docker-compose up -d
```

All services will start:
- Chatbot API (port 8000)
- PostgreSQL (port 5432)
- Redis (port 6379)
- Prometheus (port 9091)
- Grafana (port 3006)

### Kubernetes Deployment

For Kubernetes deployment, see [DEPLOYMENT.md](DEPLOYMENT.md) for complete manifests and instructions.

### Cloud Platforms

Deployment guides are available for:
- Amazon Web Services (ECS/Fargate)
- Google Cloud Platform (Cloud Run)
- Microsoft Azure (Container Instances)

See [DEPLOYMENT.md](DEPLOYMENT.md) for platform-specific instructions.

## Monitoring and Observability

### Metrics

Prometheus metrics are exposed at `/metrics` endpoint:

- Request count and latency
- Agent execution times
- LLM token usage
- Cache hit rates
- Error rates

### Dashboards

Grafana dashboards available at http://localhost:3006 (default credentials: admin/admin)

Pre-configured dashboards include:
- System overview
- Agent performance
- API metrics
- Database performance

### Logging

Structured JSON logging with configurable log levels. Logs include:
- Request/response details
- Agent execution traces
- Error stack traces
- Performance metrics

## API Usage

### REST Endpoint

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Explain quantum computing",
    "user_id": "user123"
  }'
```

### WebSocket

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/session123');
ws.send(JSON.stringify({
  message: "Hello",
  user_id: "user123"
}));
```

### Server-Sent Events

```bash
curl -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"message": "Stream response", "user_id": "user123"}'
```

## Development

### Local Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start dependencies
docker-compose up -d postgres redis

# Run locally
python -m uvicorn api.server:app --reload
```

### Running Tests

```bash
# Unit tests
pytest tests/

# Integration tests
pytest tests/integration/

# With coverage
pytest --cov=. --cov-report=html
```

## Security Considerations

### Authentication

JWT-based authentication is implemented. To generate a token:

```python
from security.auth import create_access_token
token = create_access_token(data={"sub": "user123"})
```

### Rate Limiting

Default rate limit is 60 requests per minute per user. Configure via `RATE_LIMIT_PER_MINUTE` environment variable.

### Data Privacy

- PII detection is enabled by default
- All sensitive data is logged with redaction
- Compliance agent screens for security violations

## Performance Optimization

### Caching

Redis caching is enabled for:
- LLM responses (TTL: 1 hour)
- Vector store queries (TTL: 30 minutes)
- Authentication tokens

### Database Optimization

- Connection pooling enabled
- Read replicas supported for scaling
- Automatic checkpoint cleanup

## Troubleshooting

### Common Issues

**Service won't start**
```bash
docker-compose logs chatbot
```

**Database connection errors**
```bash
docker-compose ps postgres
docker-compose logs postgres
```

**OpenAI API errors**
```bash
# Verify API key
grep OPENAI_API_KEY .env
```

For detailed troubleshooting, see [DEPLOYMENT.md](DEPLOYMENT.md).

## Contributing

Contributions are welcome. Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Submit a pull request

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Acknowledgments

Built with the following open-source technologies:

- [LangGraph](https://github.com/langchain-ai/langgraph) - Graph-based LLM workflows
- [LangChain](https://github.com/langchain-ai/langchain) - LLM application framework
- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [PostgreSQL](https://www.postgresql.org/) - Relational database
- [Redis](https://redis.io/) - In-memory data store
- [Prometheus](https://prometheus.io/) - Monitoring system
- [Grafana](https://grafana.com/) - Analytics platform

## Support

For issues and questions:
- GitHub Issues: https://github.com/wabiwabo/langgraph_x1/issues
- Documentation: See `/docs` directory

---

Copyright (c) 2024. Licensed under the MIT License.
