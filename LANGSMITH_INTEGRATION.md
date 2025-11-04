# LangSmith Integration Guide

LangSmith adalah platform monitoring dan observability untuk aplikasi LangChain/LangGraph. Aplikasi ini sudah terintegrasi dengan LangSmith untuk tracking, debugging, dan monitoring.

## Apa itu LangSmith?

LangSmith menyediakan:
- **Tracing**: Melihat setiap langkah eksekusi graph secara detail
- **Debugging**: Identifikasi bottleneck dan error
- **Monitoring**: Track performance, cost, dan usage metrics
- **Dataset Management**: Test cases dan evaluations
- **Version Control**: Track changes ke prompts dan chains

Website: https://smith.langchain.com

---

## Setup LangSmith

### 1. Dapatkan API Key

1. Daftar di https://smith.langchain.com
2. Login dan buat account
3. Pergi ke **Settings** → **API Keys**
4. Generate new API key
5. Copy API key tersebut

### 2. Konfigurasi Environment Variables

Edit file `.env`:

```bash
# LangSmith Configuration
LANGCHAIN_TRACING_V2=true                          # Enable tracing
LANGCHAIN_API_KEY=lsv2_pt_xxxxxxxxxxxxxx           # Your LangSmith API key
LANGCHAIN_PROJECT=enterprise-chatbot               # Project name in LangSmith
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com # Optional, default endpoint
```

### 3. Restart Aplikasi

```bash
# Stop containers
docker-compose down

# Start with new configuration
docker-compose up -d

# Verify environment variables loaded
docker-compose exec chatbot env | grep LANGCHAIN
```

### 4. Verify Integration

Setelah restart, buka:
- LangSmith Dashboard: https://smith.langchain.com
- Pilih project: **enterprise-chatbot**
- Anda akan melihat traces muncul saat aplikasi digunakan

---

## Cara Menggunakan LangSmith

### Melihat Traces

1. **Kirim request ke chatbot**:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_id": "test"}'
```

2. **Buka LangSmith Dashboard**:
   - Go to https://smith.langchain.com/projects
   - Click pada project "enterprise-chatbot"
   - Anda akan melihat trace baru muncul

3. **Inspect Trace**:
   - Click pada trace untuk melihat detail
   - Lihat setiap step: Supervisor → Agent → LLM calls
   - Lihat input/output setiap node
   - Lihat latency dan token usage

### Fitur-Fitur LangSmith

#### 1. Detailed Tracing
Setiap eksekusi graph ditrace:
```
Run
├── Supervisor Agent
│   ├── LLM Call (gpt-4o-mini)
│   │   ├── Input: {...}
│   │   ├── Output: {...}
│   │   └── Tokens: 150 in, 200 out
│   └── Routing Decision: "research_agent"
├── Research Agent
│   ├── LLM Call
│   └── Research Results
└── Synthesis Agent
    └── Final Response
```

#### 2. Performance Monitoring
- Response time per agent
- Token usage dan cost
- Error rates
- Success rates

#### 3. Debugging
- Inspect intermediate outputs
- Identify slow steps
- Find error causes
- Compare runs

#### 4. Datasets & Testing
Create test datasets:
```python
# Example: Create dataset in LangSmith
from langsmith import Client

client = Client()

# Create dataset
dataset = client.create_dataset("chatbot-tests")

# Add examples
client.create_examples(
    dataset_id=dataset.id,
    inputs=[
        {"message": "Hello", "user_id": "test1"},
        {"message": "Write code", "user_id": "test2"},
    ],
    outputs=[
        {"expected_agent": "supervisor"},
        {"expected_agent": "code_agent"},
    ]
)
```

---

## Konfigurasi Lanjutan

### Custom Metadata untuk Traces

Aplikasi sudah mengtrack metadata berikut:
- `user_id`: User yang mengirim request
- `session_id`: Session identifier
- `agent_path`: Agents yang dilewati
- `processing_time`: Time per agent
- `requires_approval`: HITL workflow flag

### Filter Traces

Di LangSmith dashboard:
- **Filter by user**: `metadata.user_id = "user123"`
- **Filter by agent**: `metadata.agent_path contains "code_agent"`
- **Filter by error**: `error exists`
- **Filter by duration**: `latency > 5s`

### Custom Tags

Tambahkan custom tags di code (contoh):

```python
# In api/server.py or agents
from langsmith import traceable

@traceable(
    run_type="chain",
    name="Custom Operation",
    tags=["production", "high-priority"],
    metadata={"version": "1.0"}
)
def custom_function():
    # Your code here
    pass
```

---

## Environment-Specific Configuration

### Development
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=enterprise-chatbot-dev
```

### Staging
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=enterprise-chatbot-staging
```

### Production
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=enterprise-chatbot-prod
LANGCHAIN_SAMPLE_RATE=0.1  # Optional: Sample 10% of traces to reduce volume
```

---

## Cost Monitoring

LangSmith membantu track costs:

### Token Usage
```
Total Tokens: 1,234,567
├── Input Tokens: 654,321
└── Output Tokens: 580,246

Estimated Cost: $12.34
├── gpt-4o: $10.00
└── gpt-4o-mini: $2.34
```

### Per-Agent Costs
Lihat agent mana yang paling mahal:
- Research Agent: 40% of cost
- Code Agent: 30% of cost
- Analysis Agent: 20% of cost
- Others: 10% of cost

---

## Troubleshooting

### Issue: Traces tidak muncul di LangSmith

**Solution 1**: Check environment variables
```bash
docker-compose exec chatbot env | grep LANGCHAIN

# Should show:
# LANGCHAIN_TRACING_V2=true
# LANGCHAIN_API_KEY=lsv2_pt_...
```

**Solution 2**: Verify API key valid
```bash
curl -H "x-api-key: $LANGCHAIN_API_KEY" \
  https://api.smith.langchain.com/info
```

**Solution 3**: Check logs for errors
```bash
docker-compose logs chatbot | grep -i langsmith
docker-compose logs chatbot | grep -i tracing
```

### Issue: Too many traces (expensive)

**Solution**: Enable sampling
```bash
# In .env
LANGCHAIN_SAMPLE_RATE=0.1  # Only trace 10%
```

### Issue: Slow performance with tracing

LangSmith tracing adds ~50-100ms overhead. To disable temporarily:
```bash
# In .env
LANGCHAIN_TRACING_V2=false
```

---

## Integration dengan Existing Code

Aplikasi ini sudah terintegrasi otomatis karena menggunakan LangGraph. Tidak perlu kode tambahan!

### Auto-traced Components:
✅ Supervisor Agent
✅ Specialist Agents (Research, Analysis, Code, etc.)
✅ RAG Agent
✅ Human Approval Agent
✅ LLM calls (OpenAI)
✅ Vector store searches
✅ Graph state transitions

### Manual Tracing (Optional)

Untuk function custom:

```python
from langsmith import traceable

@traceable(name="Custom Function")
def my_custom_function(input_data):
    # Your code
    return output
```

Untuk async functions:

```python
@traceable(name="Async Custom Function")
async def my_async_function(input_data):
    # Your async code
    return output
```

---

## Best Practices

### 1. Use Descriptive Project Names
```bash
# Good
LANGCHAIN_PROJECT=chatbot-prod-v2
LANGCHAIN_PROJECT=chatbot-experiment-new-prompt

# Bad
LANGCHAIN_PROJECT=test
LANGCHAIN_PROJECT=my-project
```

### 2. Tag Important Runs
```python
# Tag production runs
@traceable(tags=["production", "critical"])

# Tag experiments
@traceable(tags=["experiment", "prompt-v2"])
```

### 3. Add User Context
```python
# Already done in this app
metadata = {
    "user_id": user_id,
    "session_id": session_id,
    "environment": "production"
}
```

### 4. Monitor Regularly
- Check dashboard daily
- Set up alerts for errors
- Review slow traces
- Track cost trends

### 5. Create Datasets for Testing
```python
# Create test cases in LangSmith
# Run evaluations regularly
# Track improvements over time
```

---

## LangSmith Features dalam Aplikasi Ini

### ✅ Yang Sudah Terintegrasi:
- [x] Automatic tracing untuk semua agents
- [x] LLM call tracking
- [x] Performance monitoring
- [x] Error tracking
- [x] Metadata tracking (user_id, session_id, agent_path)

### 🔄 Opsional (Bisa Ditambahkan):
- [ ] Custom evaluators
- [ ] Dataset-based testing
- [ ] A/B testing framework
- [ ] Custom feedback collection
- [ ] Annotation workflows

---

## Quick Start Commands

```bash
# 1. Enable LangSmith
echo 'LANGCHAIN_TRACING_V2=true' >> .env
echo 'LANGCHAIN_API_KEY=your-key-here' >> .env

# 2. Restart
docker-compose restart chatbot

# 3. Test
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_id": "test"}'

# 4. View trace
# Open https://smith.langchain.com/projects
```

---

## Resources

- **LangSmith Docs**: https://docs.smith.langchain.com
- **API Reference**: https://api.smith.langchain.com/redoc
- **Python SDK**: https://github.com/langchain-ai/langsmith-sdk
- **Pricing**: https://www.langchain.com/pricing

---

## Example: Viewing a Trace

Setelah mengirim chat message, di LangSmith Anda akan melihat:

```
Trace: Chat Request
Duration: 2.3s
Status: Success
Cost: $0.0045

Steps:
1. supervisor (450ms)
   - LLM: gpt-4o-mini
   - Tokens: 120 in, 50 out
   - Decision: route to research_agent

2. research_agent (1.2s)
   - LLM: gpt-4o-mini
   - Tokens: 200 in, 300 out
   - Result: Research completed

3. supervisor (350ms)
   - Decision: route to synthesis

4. synthesis_agent (800ms)
   - LLM: gpt-4o-mini
   - Tokens: 250 in, 400 out
   - Final response generated

Total Tokens: 1,320
Total Cost: $0.0045
Success: ✓
```

---

## Conclusion

LangSmith integration memberikan visibility lengkap ke dalam aplikasi Anda:
- ✅ Debug issues lebih cepat
- ✅ Optimize performance
- ✅ Monitor costs
- ✅ Improve quality dengan datasets
- ✅ Track changes over time

**Aktifkan sekarang dengan 3 langkah sederhana di atas!** 🚀
