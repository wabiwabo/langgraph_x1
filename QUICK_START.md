# Quick Start Guide

Fast track to getting the Enterprise LangGraph Chatbot running.

## Prerequisites

- Docker and Docker Compose
- OpenAI API key
- 10 minutes

## Steps

### 1. Clone Repository

```bash
git clone https://github.com/wabiwabo/langgraph_x1.git
cd langgraph_x1
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set:
- `OPENAI_API_KEY=sk-your-key-here`
- `JWT_SECRET_KEY` (generate with: `openssl rand -hex 32`)

### 3. Start Services

```bash
docker-compose up -d
```

### 4. Verify

```bash
curl http://localhost:8000/health
```

Expected: `{"status":"healthy",...}`

## Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| API | http://localhost:8000 | REST API |
| API Docs | http://localhost:8000/docs | Swagger UI |
| Grafana | http://localhost:3006 | Monitoring (admin/admin) |
| Prometheus | http://localhost:9091 | Metrics |

## Test the API

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!", "user_id": "test"}'
```

## Development Mode

### LangGraph Studio (Visual Development)

```bash
# Install CLI
pip install -U "langgraph-cli[inmem]"

# Start development server
langgraph dev

# Access Studio at:
# https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

Or use the automated script:

```bash
./start_studio_dev.sh
```

### Interactive Testing

```bash
python3 test_chatbot.py
```

## Enable LangSmith Tracing (Optional)

1. Sign up at https://smith.langchain.com
2. Get API key from Settings
3. Edit `.env`:
   ```bash
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_API_KEY=lsv2_pt_your-key-here
   ```
4. Restart services
5. View traces at https://smith.langchain.com

## Next Steps

- Read [README.md](README.md) for comprehensive documentation
- See [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment
- Check [LANGSMITH_STUDIO_SETUP.md](LANGSMITH_STUDIO_SETUP.md) for development setup
- Review [TESTING_GUIDE.md](TESTING_GUIDE.md) for testing strategies

## Common Issues

**Issue**: Service won't start
```bash
docker-compose logs chatbot
```

**Issue**: OpenAI API errors
```bash
grep OPENAI_API_KEY .env
```

**Issue**: Port already in use
```bash
# Change ports in docker-compose.yml
```

For detailed troubleshooting, see [DEPLOYMENT.md](DEPLOYMENT.md).

---

Need help? Open an issue: https://github.com/wabiwabo/langgraph_x1/issues
