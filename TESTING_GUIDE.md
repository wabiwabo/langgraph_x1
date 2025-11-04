# Testing & Playground Guide - LangGraph Chatbot

Panduan lengkap untuk testing dan mencoba aplikasi chatbot.

## Table of Contents
1. [Interactive API Playground (Swagger UI)](#1-interactive-api-playground-swagger-ui)
2. [Testing via cURL](#2-testing-via-curl)
3. [Python Test Scripts](#3-python-test-scripts)
4. [WebSocket Testing](#4-websocket-testing)
5. [Postman Collection](#5-postman-collection)
6. [Load Testing](#6-load-testing)

---

## 1. Interactive API Playground (Swagger UI)

### Akses Swagger UI
Buka browser dan akses:
```
http://localhost:8000/docs
```

### Fitur yang Tersedia:
- **Interactive testing** - Coba semua endpoint langsung dari browser
- **Auto-generated documentation** - Lihat semua parameter dan response
- **Try it out** - Execute API calls langsung
- **Schema documentation** - Model definitions

### Cara Menggunakan:
1. Klik endpoint yang ingin dicoba (misalnya `POST /chat`)
2. Klik tombol **"Try it out"**
3. Edit request body sesuai kebutuhan
4. Klik **"Execute"**
5. Lihat response di bawah

### Alternative: ReDoc
Untuk dokumentasi yang lebih clean:
```
http://localhost:8000/redoc
```

---

## 2. Testing via cURL

### Basic Health Check
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-11-03T...",
  "version": "1.0.0"
}
```

### Simple Chat Request
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, what can you help me with?",
    "user_id": "test_user_123"
  }'
```

### Chat with Conversation History
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Tell me about LangGraph",
    "user_id": "test_user_123",
    "session_id": "session_001",
    "config": {
      "temperature": 0.7,
      "max_tokens": 500
    }
  }'
```

### Research Query (Will Route to Research Agent)
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Research the latest trends in AI and summarize them",
    "user_id": "researcher_001"
  }'
```

### Code Generation (Will Route to Code Agent)
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Write a Python function to calculate fibonacci numbers",
    "user_id": "developer_001"
  }'
```

### Streaming Chat (Server-Sent Events)
```bash
curl -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "message": "Explain quantum computing in simple terms",
    "user_id": "stream_user"
  }'
```

### Add Knowledge to RAG System
```bash
curl -X POST http://localhost:8000/knowledge/add \
  -H "Content-Type: application/json" \
  -d '{
    "documents": [
      {
        "content": "LangGraph is a library for building stateful, multi-actor applications with LLMs.",
        "metadata": {
          "source": "documentation",
          "category": "technical"
        }
      },
      {
        "content": "Our company policy requires all code to be reviewed before deployment.",
        "metadata": {
          "source": "company_policy",
          "category": "compliance"
        }
      }
    ]
  }'
```

### Search Knowledge Base
```bash
curl -X GET "http://localhost:8000/knowledge/search?query=LangGraph&k=5" \
  -H "Content-Type: application/json"
```

### Get Pending Approvals (HITL)
```bash
curl -X GET http://localhost:8000/approvals/pending \
  -H "Content-Type: application/json"
```

### Respond to Approval
```bash
curl -X POST http://localhost:8000/approvals/respond \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": "approval-uuid-here",
    "approved": true,
    "approved_by": "manager_001",
    "comments": "Looks good, approved"
  }'
```

### View Metrics
```bash
curl http://localhost:8000/metrics
```

### View Graph Visualization
```bash
curl http://localhost:8000/graph/visualization
```

---

## 3. Python Test Scripts

### Create Interactive Test Script

Save as `test_chatbot.py`:

```python
#!/usr/bin/env python3
"""
Interactive testing script for LangGraph Chatbot
"""
import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

class ChatbotTester:
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.user_id = f"test_user_{int(time.time())}"
        self.session_id = f"session_{int(time.time())}"

    def health_check(self):
        """Check if API is healthy"""
        print("\n🔍 Health Check...")
        response = requests.get(f"{self.base_url}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200

    def simple_chat(self, message):
        """Send a simple chat message"""
        print(f"\n💬 Sending message: {message}")

        payload = {
            "message": message,
            "user_id": self.user_id,
            "session_id": self.session_id
        }

        start_time = time.time()
        response = requests.post(
            f"{self.base_url}/chat",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        elapsed = time.time() - start_time

        print(f"⏱️  Response time: {elapsed:.2f}s")
        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ Response: {result.get('response', 'N/A')}")
            print(f"\n📊 Metadata:")
            print(f"  - Agent Path: {result.get('agent_path', [])}")
            print(f"  - Processing Time: {result.get('processing_time', {})}")
            if result.get('retrieved_documents'):
                print(f"  - Retrieved Docs: {len(result.get('retrieved_documents', []))}")
        else:
            print(f"❌ Error: {response.text}")

        return response

    def test_streaming(self, message):
        """Test streaming endpoint"""
        print(f"\n🌊 Testing streaming with message: {message}")

        payload = {
            "message": message,
            "user_id": self.user_id
        }

        response = requests.post(
            f"{self.base_url}/chat/stream",
            json=payload,
            headers={"Accept": "text/event-stream"},
            stream=True
        )

        print("\n📡 Streaming response:")
        for line in response.iter_lines():
            if line:
                decoded = line.decode('utf-8')
                if decoded.startswith('data: '):
                    data = decoded[6:]  # Remove 'data: ' prefix
                    print(f"  {data}")

    def add_knowledge(self, documents):
        """Add documents to knowledge base"""
        print(f"\n📚 Adding {len(documents)} documents to knowledge base...")

        payload = {"documents": documents}
        response = requests.post(
            f"{self.base_url}/knowledge/add",
            json=payload
        )

        if response.status_code == 200:
            result = response.json()
            print(f"✅ Added {result.get('count', 0)} documents")
            print(f"   IDs: {result.get('ids', [])}")
        else:
            print(f"❌ Error: {response.text}")

    def search_knowledge(self, query, k=3):
        """Search knowledge base"""
        print(f"\n🔍 Searching knowledge base: '{query}'")

        response = requests.get(
            f"{self.base_url}/knowledge/search",
            params={"query": query, "k": k}
        )

        if response.status_code == 200:
            results = response.json()
            print(f"✅ Found {len(results)} results:")
            for i, doc in enumerate(results, 1):
                print(f"\n  {i}. {doc.get('content', '')[:100]}...")
                print(f"     Source: {doc.get('metadata', {}).get('source', 'N/A')}")
                print(f"     Score: {doc.get('score', 'N/A')}")
        else:
            print(f"❌ Error: {response.text}")

    def test_agent_routing(self):
        """Test different agent routing scenarios"""
        print("\n🧪 Testing Agent Routing...")

        test_cases = [
            {
                "name": "Research Query",
                "message": "Research the benefits of using LangGraph for multi-agent systems"
            },
            {
                "name": "Code Generation",
                "message": "Write a Python function to validate email addresses"
            },
            {
                "name": "Analysis Query",
                "message": "Analyze the performance implications of using RAG systems"
            },
            {
                "name": "Compliance Check",
                "message": "Check if storing user passwords in plain text is compliant"
            }
        ]

        for test in test_cases:
            print(f"\n--- Testing: {test['name']} ---")
            self.simple_chat(test['message'])
            time.sleep(2)  # Rate limiting

    def test_rag_workflow(self):
        """Test RAG (Retrieval-Augmented Generation) workflow"""
        print("\n📖 Testing RAG Workflow...")

        # 1. Add knowledge
        documents = [
            {
                "content": "LangGraph allows you to define workflows as graphs with nodes representing computation steps.",
                "metadata": {"source": "docs", "topic": "langgraph"}
            },
            {
                "content": "Multi-agent systems can collaborate by sharing state through LangGraph's checkpoint system.",
                "metadata": {"source": "docs", "topic": "multi-agent"}
            },
            {
                "content": "Human-in-the-loop workflows pause execution for approval before proceeding.",
                "metadata": {"source": "docs", "topic": "hitl"}
            }
        ]

        self.add_knowledge(documents)
        time.sleep(1)

        # 2. Search knowledge
        self.search_knowledge("How does LangGraph handle multi-agent workflows?")
        time.sleep(1)

        # 3. Chat with RAG
        print("\n💬 Asking question that should use RAG...")
        self.simple_chat("Based on our documentation, explain how LangGraph handles multi-agent collaboration")

    def run_full_test_suite(self):
        """Run complete test suite"""
        print("=" * 60)
        print("🚀 LangGraph Chatbot - Full Test Suite")
        print("=" * 60)

        # Health check
        if not self.health_check():
            print("❌ Health check failed. Aborting tests.")
            return

        # Basic chat
        print("\n" + "=" * 60)
        print("TEST 1: Basic Chat")
        print("=" * 60)
        self.simple_chat("Hello! Can you introduce yourself?")

        # Agent routing
        print("\n" + "=" * 60)
        print("TEST 2: Agent Routing")
        print("=" * 60)
        self.test_agent_routing()

        # RAG workflow
        print("\n" + "=" * 60)
        print("TEST 3: RAG Workflow")
        print("=" * 60)
        self.test_rag_workflow()

        # Streaming
        print("\n" + "=" * 60)
        print("TEST 4: Streaming")
        print("=" * 60)
        self.test_streaming("Explain the benefits of streaming responses")

        print("\n" + "=" * 60)
        print("✅ All tests completed!")
        print("=" * 60)

def interactive_mode():
    """Run in interactive mode"""
    tester = ChatbotTester()

    print("\n" + "=" * 60)
    print("🎮 Interactive Chatbot Testing")
    print("=" * 60)
    print("\nCommands:")
    print("  - Type your message to chat")
    print("  - 'health' - Check API health")
    print("  - 'search <query>' - Search knowledge base")
    print("  - 'add' - Add knowledge to RAG")
    print("  - 'test' - Run full test suite")
    print("  - 'quit' - Exit")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n💬 You: ").strip()

            if not user_input:
                continue

            if user_input.lower() == 'quit':
                print("👋 Goodbye!")
                break

            elif user_input.lower() == 'health':
                tester.health_check()

            elif user_input.lower().startswith('search '):
                query = user_input[7:]
                tester.search_knowledge(query)

            elif user_input.lower() == 'add':
                content = input("Document content: ")
                source = input("Source: ")
                tester.add_knowledge([{
                    "content": content,
                    "metadata": {"source": source}
                }])

            elif user_input.lower() == 'test':
                tester.run_full_test_suite()

            else:
                tester.simple_chat(user_input)

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        if sys.argv[1] == "test":
            # Run full test suite
            tester = ChatbotTester()
            tester.run_full_test_suite()
        elif sys.argv[1] == "chat":
            # Single chat message
            message = " ".join(sys.argv[2:])
            tester = ChatbotTester()
            tester.simple_chat(message)
    else:
        # Interactive mode
        interactive_mode()
```

### Usage:
```bash
# Make executable
chmod +x test_chatbot.py

# Interactive mode
python test_chatbot.py

# Run full test suite
python test_chatbot.py test

# Single message
python test_chatbot.py chat "Hello, how are you?"
```

---

## 4. WebSocket Testing

### Using wscat (Node.js)
```bash
# Install wscat
npm install -g wscat

# Connect to WebSocket
wscat -c ws://localhost:8000/ws/test-session-123

# Send message (after connected)
{"message": "Hello via WebSocket!", "user_id": "ws_user_001"}
```

### Using Python WebSocket Client

Save as `test_websocket.py`:

```python
#!/usr/bin/env python3
import asyncio
import websockets
import json

async def test_websocket():
    uri = "ws://localhost:8000/ws/test-session-456"

    print(f"🔌 Connecting to {uri}...")

    async with websockets.connect(uri) as websocket:
        print("✅ Connected!")

        # Send message
        message = {
            "message": "Hello via WebSocket!",
            "user_id": "ws_test_user"
        }

        print(f"\n📤 Sending: {message}")
        await websocket.send(json.dumps(message))

        # Receive responses
        print("\n📥 Receiving responses:")
        while True:
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=30.0)
                data = json.loads(response)
                print(f"  Type: {data.get('type')}")
                print(f"  Data: {json.dumps(data, indent=2)}\n")

                if data.get('type') == 'complete':
                    print("✅ Conversation completed!")
                    break
            except asyncio.TimeoutError:
                print("⏱️  Timeout waiting for response")
                break

if __name__ == "__main__":
    asyncio.run(test_websocket())
```

Run:
```bash
python test_websocket.py
```

---

## 5. Postman Collection

### Import to Postman:

Create `postman_collection.json`:

```json
{
  "info": {
    "name": "LangGraph Chatbot API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "http://localhost:8000/health",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["health"]
        }
      }
    },
    {
      "name": "Simple Chat",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"message\": \"Hello, how are you?\",\n  \"user_id\": \"postman_user\"\n}"
        },
        "url": {
          "raw": "http://localhost:8000/chat",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["chat"]
        }
      }
    },
    {
      "name": "Add Knowledge",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"documents\": [\n    {\n      \"content\": \"Test document content\",\n      \"metadata\": {\n        \"source\": \"test\"\n      }\n    }\n  ]\n}"
        },
        "url": {
          "raw": "http://localhost:8000/knowledge/add",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["knowledge", "add"]
        }
      }
    },
    {
      "name": "Search Knowledge",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "http://localhost:8000/knowledge/search?query=test&k=5",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["knowledge", "search"],
          "query": [
            {
              "key": "query",
              "value": "test"
            },
            {
              "key": "k",
              "value": "5"
            }
          ]
        }
      }
    }
  ]
}
```

**Import**: Postman → Import → Select file → `postman_collection.json`

---

## 6. Load Testing

### Using Apache Bench (ab)

```bash
# Simple load test - 100 requests, 10 concurrent
echo '{"message": "Hello", "user_id": "load_test"}' > payload.json

ab -n 100 -c 10 -p payload.json -T application/json http://localhost:8000/chat
```

### Using wrk

```bash
# Install wrk
sudo apt install wrk  # Ubuntu/Debian

# Load test
wrk -t4 -c100 -d30s --latency http://localhost:8000/health
```

### Using Python locust

Create `locustfile.py`:

```python
from locust import HttpUser, task, between
import json

class ChatbotUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def chat(self):
        self.client.post("/chat", json={
            "message": "Hello",
            "user_id": f"user_{self.environment.runner.user_count}"
        })

    @task(1)
    def health_check(self):
        self.client.get("/health")
```

Run:
```bash
pip install locust
locust -f locustfile.py --host=http://localhost:8000
# Open http://localhost:8089 for UI
```

---

## Quick Test Commands Summary

```bash
# 1. Health check
curl http://localhost:8000/health

# 2. Simple chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_id": "test"}'

# 3. API docs (browser)
xdg-open http://localhost:8000/docs  # Linux
open http://localhost:8000/docs      # macOS

# 4. Python interactive tester
python test_chatbot.py

# 5. Full test suite
python test_chatbot.py test

# 6. WebSocket test
python test_websocket.py

# 7. View metrics
curl http://localhost:8000/metrics

# 8. View logs
docker-compose logs -f chatbot
```

---

## Monitoring Dashboards

### Grafana
```
http://localhost:3006
Username: admin
Password: admin
```

### Prometheus
```
http://localhost:9091
```

---

## Troubleshooting Tests

### Issue: Connection Refused
```bash
# Check if services are running
docker-compose ps

# Check logs
docker-compose logs -f chatbot
```

### Issue: Slow Responses
```bash
# Check resource usage
docker stats

# Check metrics endpoint
curl http://localhost:8000/metrics | grep duration
```

### Issue: OpenAI API Errors
```bash
# Verify API key
docker-compose exec chatbot env | grep OPENAI_API_KEY

# Check logs for errors
docker-compose logs chatbot | grep -i error
```

---

## Next Steps

1. ✅ Start with Swagger UI at http://localhost:8000/docs
2. ✅ Run `python test_chatbot.py` for interactive testing
3. ✅ Try different query types to test agent routing
4. ✅ Add documents to test RAG functionality
5. ✅ Monitor metrics in Grafana

Happy testing! 🚀
