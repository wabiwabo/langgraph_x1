#!/bin/bash
# Deploy Enterprise LangGraph Chatbot with LangSmith Integration

set -e

echo "=================================================="
echo "Enterprise LangGraph Chatbot - LangSmith Deployment"
echo "=================================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# Check if .env exists
if [ ! -f .env ]; then
    print_warning ".env file not found. Creating from template..."
    cp .env.example .env
    print_error "Please edit .env and add your API keys:"
    echo "  - OPENAI_API_KEY"
    echo "  - LANGCHAIN_API_KEY (from smith.langchain.com)"
    echo ""
    echo "Then run this script again."
    exit 1
fi

# Load environment variables
set -a
source .env
set +a

# Validate required environment variables
echo "Step 1: Validating configuration..."

if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" == "sk-your-openai-api-key-here" ]; then
    print_error "OPENAI_API_KEY not configured in .env"
    exit 1
fi
print_status "OpenAI API key configured"

if [ "$LANGCHAIN_TRACING_V2" == "true" ]; then
    if [ -z "$LANGCHAIN_API_KEY" ] || [ "$LANGCHAIN_API_KEY" == "ls__your-langsmith-api-key" ]; then
        print_warning "LangSmith enabled but API key not configured"
        print_warning "Tracing will be disabled. Add LANGCHAIN_API_KEY to .env to enable."
        export LANGCHAIN_TRACING_V2=false
    else
        print_status "LangSmith tracing enabled"
        echo "  Project: $LANGCHAIN_PROJECT"
    fi
else
    print_warning "LangSmith tracing disabled (set LANGCHAIN_TRACING_V2=true to enable)"
fi

# Choose deployment method
echo ""
echo "Step 2: Select deployment method"
echo "  1) Docker Compose (recommended)"
echo "  2) Local development"
echo "  3) Exit"
read -p "Enter choice [1-3]: " choice

case $choice in
    1)
        echo ""
        echo "Step 3: Deploying with Docker Compose..."

        # Check if Docker is installed
        if ! command -v docker &> /dev/null; then
            print_error "Docker not found. Please install Docker first."
            exit 1
        fi

        if ! command -v docker-compose &> /dev/null; then
            print_error "Docker Compose not found. Please install Docker Compose first."
            exit 1
        fi

        print_status "Docker and Docker Compose found"

        # Build images
        echo ""
        echo "Building Docker images..."
        docker-compose build

        # Start services
        echo ""
        echo "Starting services..."
        docker-compose up -d

        # Wait for services to be ready
        echo ""
        echo "Waiting for services to start..."
        sleep 10

        # Check service health
        echo ""
        echo "Checking service health..."

        if curl -s http://localhost:8000/health > /dev/null; then
            print_status "Chatbot API is healthy"
        else
            print_error "Chatbot API is not responding"
            exit 1
        fi

        if docker-compose exec -T postgres pg_isready -U postgres > /dev/null 2>&1; then
            print_status "PostgreSQL is healthy"
        else
            print_warning "PostgreSQL may not be ready yet"
        fi

        if docker-compose exec -T redis redis-cli ping | grep -q PONG; then
            print_status "Redis is healthy"
        else
            print_warning "Redis may not be ready yet"
        fi

        # Test the chatbot
        echo ""
        echo "Testing chatbot..."
        response=$(curl -s -X POST http://localhost:8000/chat \
            -H "Content-Type: application/json" \
            -d '{"message": "Test deployment with LangSmith", "user_id": "deployment_test"}')

        if echo "$response" | grep -q "response"; then
            print_status "Chatbot test successful"
        else
            print_warning "Chatbot test returned unexpected response"
        fi

        # Show deployment summary
        echo ""
        echo "=================================================="
        echo "✓ Deployment Complete!"
        echo "=================================================="
        echo ""
        echo "Services:"
        echo "  • Chatbot API:  http://localhost:8000"
        echo "  • Health Check: http://localhost:8000/health"
        echo "  • API Docs:     http://localhost:8000/docs"
        echo "  • Metrics:      http://localhost:9090/metrics"
        echo "  • Prometheus:   http://localhost:9091"
        echo "  • Grafana:      http://localhost:3000 (admin/admin)"
        echo ""

        if [ "$LANGCHAIN_TRACING_V2" == "true" ]; then
            echo "LangSmith:"
            echo "  • Dashboard:    https://smith.langchain.com"
            echo "  • Project:      $LANGCHAIN_PROJECT"
            echo ""
            print_status "Traces will appear in LangSmith dashboard"
        fi

        echo "Useful commands:"
        echo "  • View logs:     docker-compose logs -f chatbot"
        echo "  • Stop services: docker-compose down"
        echo "  • Restart:       docker-compose restart"
        echo ""
        ;;

    2)
        echo ""
        echo "Step 3: Setting up local development..."

        # Check Python
        if ! command -v python3 &> /dev/null; then
            print_error "Python 3 not found. Please install Python 3.9+."
            exit 1
        fi

        print_status "Python 3 found"

        # Create virtual environment if it doesn't exist
        if [ ! -d "venv" ]; then
            echo ""
            echo "Creating virtual environment..."
            python3 -m venv venv
            print_status "Virtual environment created"
        fi

        # Activate virtual environment
        echo ""
        echo "Activating virtual environment..."
        source venv/bin/activate

        # Install dependencies
        echo ""
        echo "Installing dependencies..."
        pip install -q --upgrade pip
        pip install -q -r requirements.txt
        print_status "Dependencies installed"

        # Start dependencies with Docker
        echo ""
        echo "Starting PostgreSQL and Redis with Docker..."
        docker-compose up -d postgres redis

        sleep 5

        # Test database connections
        echo ""
        echo "Testing connections..."
        if docker-compose exec -T postgres pg_isready -U postgres > /dev/null 2>&1; then
            print_status "PostgreSQL is ready"
        else
            print_error "PostgreSQL is not ready"
            exit 1
        fi

        if docker-compose exec -T redis redis-cli ping | grep -q PONG; then
            print_status "Redis is ready"
        else
            print_error "Redis is not ready"
            exit 1
        fi

        # Show instructions
        echo ""
        echo "=================================================="
        echo "✓ Setup Complete!"
        echo "=================================================="
        echo ""
        echo "Run the development server:"
        echo "  python -m uvicorn api.server:app --reload --host 0.0.0.0 --port 8000"
        echo ""
        echo "Or test the chatbot directly:"
        echo "  python -c 'from enterprise_graph import create_enterprise_graph; graph = create_enterprise_graph(); print(graph.invoke(message=\"Hello\", user_id=\"dev\"))'"
        echo ""

        if [ "$LANGCHAIN_TRACING_V2" == "true" ]; then
            echo "LangSmith tracing enabled:"
            echo "  • Dashboard: https://smith.langchain.com"
            echo "  • Project:   $LANGCHAIN_PROJECT"
            echo ""
        fi
        ;;

    3)
        echo "Exiting..."
        exit 0
        ;;

    *)
        print_error "Invalid choice"
        exit 1
        ;;
esac

# Create quick test script
cat > test_chatbot.sh << 'EOF'
#!/bin/bash
# Quick test script for the chatbot

echo "Testing chatbot..."

# Test 1: Basic chat
echo ""
echo "Test 1: Basic chat"
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, how are you?", "user_id": "test_user"}' | jq .

# Test 2: Research task
echo ""
echo "Test 2: Research task"
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Research the latest trends in AI", "user_id": "test_user", "task_type": "research"}' | jq .

# Test 3: Add knowledge
echo ""
echo "Test 3: Add to knowledge base"
curl -X POST http://localhost:8000/knowledge/add \
  -H "Content-Type: application/json" \
  -d '{"documents": [{"content": "The company was founded in 2024", "metadata": {"type": "company_info"}}]}' | jq .

# Test 4: Search knowledge
echo ""
echo "Test 4: Search knowledge base"
curl "http://localhost:8000/knowledge/search?query=company&k=5" | jq .

echo ""
echo "Tests complete!"
EOF

chmod +x test_chatbot.sh

print_status "Created test_chatbot.sh for quick testing"

echo ""
echo "Run ./test_chatbot.sh to test all endpoints"
echo ""
