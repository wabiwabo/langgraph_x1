#!/usr/bin/env python3
"""
Simple demo script untuk mencoba chatbot
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_separator():
    print("\n" + "=" * 70)

def demo_health_check():
    """Demo 1: Health Check"""
    print_separator()
    print("DEMO 1: Health Check")
    print_separator()

    response = requests.get(f"{BASE_URL}/health", timeout=10)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def demo_simple_chat():
    """Demo 2: Simple Chat"""
    print_separator()
    print("DEMO 2: Simple Chat")
    print_separator()

    message = "Hello! Can you introduce yourself?"
    print(f"Sending: {message}")

    start = time.time()
    response = requests.post(
        f"{BASE_URL}/chat",
        json={"message": message, "user_id": "demo_user"},
        timeout=120
    )
    elapsed = time.time() - start

    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ Response ({elapsed:.1f}s):")
        print(f"   {result.get('response', 'N/A')}")
        print(f"\n📊 Agent Path: {result.get('agent_path', [])}")
    else:
        print(f"❌ Error: {response.text}")

def demo_add_knowledge():
    """Demo 3: Add Knowledge to RAG"""
    print_separator()
    print("DEMO 3: Add Knowledge to Vector Store")
    print_separator()

    documents = [
        {
            "content": "LangGraph is a library for building stateful, multi-actor applications with LLMs.",
            "metadata": {"source": "docs", "topic": "langgraph"}
        },
        {
            "content": "LangGraph uses a graph-based approach where nodes represent different agents or steps.",
            "metadata": {"source": "docs", "topic": "architecture"}
        }
    ]

    print(f"Adding {len(documents)} documents...")
    response = requests.post(
        f"{BASE_URL}/knowledge/add",
        json=documents,
        timeout=30
    )

    if response.status_code == 200:
        result = response.json()
        print(f"✅ Added {result.get('count', 0)} documents")
        print(f"   IDs: {result.get('document_ids', [])}")
    else:
        print(f"❌ Error: {response.text}")

def demo_search_knowledge():
    """Demo 4: Search Knowledge Base"""
    print_separator()
    print("DEMO 4: Search Knowledge Base")
    print_separator()

    query = "tesla"
    print(f"Searching for: '{query}'")

    response = requests.get(
        f"{BASE_URL}/knowledge/search",
        params={"query": query, "k": 5},
        timeout=30
    )

    if response.status_code == 200:
        data = response.json()
        results = data.get('results', [])
        print(f"\n✅ Found {len(results)} results:")

        for i, doc in enumerate(results, 1):
            content = doc.get('content', '')
            source = doc.get('metadata', {}).get('source', 'N/A')
            score = doc.get('score', 'N/A')

            print(f"\n  {i}. {content[:80]}...")
            print(f"     Source: {source} | Score: {score}")
    else:
        print(f"❌ Error: {response.text}")

def demo_rag_chat():
    """Demo 5: Chat with RAG (uses knowledge base)"""
    print_separator()
    print("DEMO 5: Chat with RAG")
    print_separator()

    message = "Based on our knowledge, what can you tell me about Tesla?"
    print(f"Asking: {message}")

    start = time.time()
    response = requests.post(
        f"{BASE_URL}/chat",
        json={"message": message, "user_id": "demo_user"},
        timeout=120
    )
    elapsed = time.time() - start

    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ Response ({elapsed:.1f}s):")
        print(f"   {result.get('response', 'N/A')}")
        print(f"\n📊 Agent Path: {result.get('agent_path', [])}")

        if result.get('retrieved_documents'):
            print(f"📚 Used {len(result['retrieved_documents'])} retrieved documents")
    else:
        print(f"❌ Error: {response.text}")

def demo_code_generation():
    """Demo 6: Code Generation (routes to Code Agent)"""
    print_separator()
    print("DEMO 6: Code Generation")
    print_separator()

    message = "Write a Python function to calculate fibonacci numbers"
    print(f"Requesting: {message}")

    start = time.time()
    response = requests.post(
        f"{BASE_URL}/chat",
        json={"message": message, "user_id": "demo_user"},
        timeout=120
    )
    elapsed = time.time() - start

    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ Response ({elapsed:.1f}s):")
        print(f"   {result.get('response', 'N/A')[:300]}...")
        print(f"\n📊 Agent Path: {result.get('agent_path', [])}")
    else:
        print(f"❌ Error: {response.text}")

def main():
    """Run all demos"""
    print("\n" + "=" * 70)
    print("🚀 LangGraph Chatbot - Demo Script")
    print("=" * 70)

    try:
        # Demo 1: Health Check
        demo_health_check()
        time.sleep(1)

        # Demo 2: Simple Chat
        demo_simple_chat()
        time.sleep(2)

        # Demo 3: Add Knowledge
        demo_add_knowledge()
        time.sleep(1)

        # Demo 4: Search Knowledge
        demo_search_knowledge()
        time.sleep(1)

        # Demo 5: Chat with RAG
        demo_rag_chat()
        time.sleep(2)

        # Demo 6: Code Generation
        demo_code_generation()

        print_separator()
        print("✅ All demos completed!")
        print_separator()

        print("\n📝 Next Steps:")
        print("   1. Try interactive mode: python3 test_chatbot.py")
        print("   2. Open Swagger UI: http://localhost:8000/docs")
        print("   3. View Grafana: http://localhost:3006 (admin/admin)")
        print("   4. Read TESTING_GUIDE.md for more examples")

    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
