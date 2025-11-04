# Enterprise LangGraph Chatbot

Enterprise-grade multi-agent chatbot system built with **LangGraph**, featuring RAG, human-in-the-loop workflows, real-time streaming, and comprehensive observability.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/LangGraph-latest-green.svg)](https://github.com/langchain-ai/langgraph)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

## ✨ Features

- 🤖 **Multi-Agent Architecture** - Supervisor + specialized agents (Research, Analysis, Code, RAG, Compliance, Synthesis)
- 🎯 **Human-in-the-Loop** - Approval workflows for sensitive operations
- 📚 **RAG System** - ChromaDB vector store with semantic search
- ⚡ **Real-time Streaming** - WebSocket and Server-Sent Events support
- 💾 **State Persistence** - PostgreSQL checkpointing
- 🔄 **Caching** - Redis response caching
- 📊 **Observability** - Prometheus + Grafana monitoring
- 🔒 **Security** - JWT auth, rate limiting, PII detection
- 🎨 **LangGraph Studio** - Visual development and debugging

## 🚀 Quick Start

### 1. Clone & Setup
\`\`\`bash
git clone https://github.com/wabiwabo/langgraph_x1.git
cd langgraph_x1
cp .env.example .env
# Edit .env: Set OPENAI_API_KEY and JWT_SECRET_KEY
\`\`\`

### 2. Start with Docker
\`\`\`bash
docker-compose up -d
\`\`\`

### 3. Verify
\`\`\`bash
curl http://localhost:8000/health
\`\`\`

### 4. Access Services
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Grafana**: http://localhost:3006 (admin/admin)
- **Prometheus**: http://localhost:9091

## 📖 Documentation

| Guide | Description |
|-------|-------------|
| [DEPLOYMENT.md](DEPLOYMENT.md) | Deployment options (Docker, K8s, Cloud) |
| [TESTING_GUIDE.md](TESTING_GUIDE.md) | Testing strategies |
| [STUDIO_QUICKSTART.md](STUDIO_QUICKSTART.md) | LangGraph Studio (5 min) |
| [VISUALIZATION_QUICKSTART.md](VISUALIZATION_QUICKSTART.md) | Graph visualization |
| [LANGSMITH_INTEGRATION.md](LANGSMITH_INTEGRATION.md) | LangSmith tracing |
| [CLAUDE.md](CLAUDE.md) | Architecture guide |

## 🧪 Testing

\`\`\`bash
# Interactive tester
python3 test_chatbot.py

# Demo scenarios
python3 demo.py

# Visual Studio
langgraph studio  # http://localhost:8123
\`\`\`

## 🏗️ Architecture

\`\`\`
START → Supervisor → [Research/Analysis/Code/RAG/Compliance] → Synthesis → END
\`\`\`

See [graph visualization](./graph_viewer.html) for interactive diagram.

## 📊 Project Structure

\`\`\`
langgraph_x1/
├── agents/              # Multi-agent system
├── rag/                 # RAG implementation
├── hitl/                # Human-in-the-loop
├── api/                 # FastAPI server
├── cache/               # Redis caching
├── security/            # Authentication
├── observability/       # Metrics & logging
├── enterprise_graph.py  # Main orchestrator
└── docker-compose.yml   # Docker services
\`\`\`

## 🔒 Security

- JWT Authentication
- Rate Limiting (60 req/min)
- PII Detection
- Input Validation
- CORS Configuration

## 📈 Monitoring

**Grafana** (localhost:3006): Dashboards for metrics
**Prometheus** (localhost:9091): Metrics collection

## 🚢 Deployment

- **Docker**: \`docker-compose up -d\`
- **Kubernetes**: See [k8s/](k8s/)
- **Cloud**: AWS/GCP/Azure guides in DEPLOYMENT.md

## 📝 License

MIT License - see [LICENSE](LICENSE)

## 🙏 Acknowledgments

- [LangGraph](https://github.com/langchain-ai/langgraph)
- [LangChain](https://github.com/langchain-ai/langchain)
- [FastAPI](https://fastapi.tiangolo.com/)
- [ChromaDB](https://www.trychroma.com/)

---

**Built with ❤️ using LangGraph**
