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
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Error: {e}")
            return False

    def simple_chat(self, message):
        """Send a simple chat message"""
        print(f"\n💬 Sending message: {message}")

        payload = {
            "message": message,
            "user_id": self.user_id,
            "session_id": self.session_id
        }

        start_time = time.time()
        try:
            response = requests.post(
                f"{self.base_url}/chat",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=60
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
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

    def test_streaming(self, message):
        """Test streaming endpoint"""
        print(f"\n🌊 Testing streaming with message: {message}")

        payload = {
            "message": message,
            "user_id": self.user_id
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/stream",
                json=payload,
                headers={"Accept": "text/event-stream"},
                stream=True,
                timeout=60
            )

            print("\n📡 Streaming response:")
            for line in response.iter_lines():
                if line:
                    decoded = line.decode('utf-8')
                    if decoded.startswith('data: '):
                        data = decoded[6:]  # Remove 'data: ' prefix
                        print(f"  {data}")
        except Exception as e:
            print(f"❌ Error: {e}")

    def add_knowledge(self, documents):
        """Add documents to knowledge base"""
        print(f"\n📚 Adding {len(documents)} documents to knowledge base...")

        # API expects array directly, not {documents: [...]}
        try:
            response = requests.post(
                f"{self.base_url}/knowledge/add",
                json=documents,  # Send array directly
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                count = result.get('count', 0)
                doc_ids = result.get('document_ids', result.get('ids', []))
                print(f"✅ Added {count} documents")
                print(f"   IDs: {doc_ids[:3]}{'...' if len(doc_ids) > 3 else ''}")
            else:
                print(f"❌ Error: {response.text}")
        except Exception as e:
            print(f"❌ Error: {e}")

    def search_knowledge(self, query, k=3):
        """Search knowledge base"""
        print(f"\n🔍 Searching knowledge base: '{query}'")

        try:
            response = requests.get(
                f"{self.base_url}/knowledge/search",
                params={"query": query, "k": k},
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                # API returns {query, results, count} format
                results = data.get('results', []) if isinstance(data, dict) else data
                count = data.get('count', len(results)) if isinstance(data, dict) else len(results)

                print(f"✅ Found {count} results:")

                if not results:
                    print("  (No documents in knowledge base)")
                    return

                for i, doc in enumerate(results, 1):
                    # Handle both string and dict results
                    if isinstance(doc, str):
                        print(f"\n  {i}. {doc[:100]}...")
                    elif isinstance(doc, dict):
                        content = doc.get('content', str(doc))[:100]
                        print(f"\n  {i}. {content}...")
                        if 'metadata' in doc:
                            metadata = doc.get('metadata', {})
                            if isinstance(metadata, dict):
                                print(f"     Source: {metadata.get('source', 'N/A')}")
                        if 'score' in doc:
                            print(f"     Score: {doc.get('score', 'N/A')}")
            else:
                print(f"❌ Error: {response.text}")
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()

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
                "name": "General Query",
                "message": "What is LangGraph and how does it work?"
            }
        ]

        for test in test_cases:
            print(f"\n{'=' * 60}")
            print(f"Testing: {test['name']}")
            print('=' * 60)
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
        self.test_streaming("Explain the benefits of streaming responses in 2 sentences")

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
    print("  - 'agents' - Test agent routing")
    print("  - 'stream <message>' - Test streaming")
    print("  - 'quit' or 'exit' - Exit")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n💬 You: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['quit', 'exit']:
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

            elif user_input.lower() == 'agents':
                tester.test_agent_routing()

            elif user_input.lower().startswith('stream '):
                message = user_input[7:]
                tester.test_streaming(message)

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
        elif sys.argv[1] == "health":
            tester = ChatbotTester()
            tester.health_check()
    else:
        # Interactive mode
        interactive_mode()
