#!/bin/bash
# Setup script for LangGraph Studio

set -e

echo "======================================================================"
echo "🚀 LangGraph Studio - Setup Script"
echo "======================================================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo "🔍 Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.11"

if python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"; then
    echo -e "${GREEN}✓ Python ${PYTHON_VERSION} (OK)${NC}"
else
    echo -e "${RED}✗ Python ${PYTHON_VERSION} - Need Python 3.11+${NC}"
    exit 1
fi

# Check if in project directory
echo ""
echo "🔍 Checking project directory..."
if [ -f "enterprise_graph.py" ] && [ -f "langgraph.json" ]; then
    echo -e "${GREEN}✓ Project directory OK${NC}"
else
    echo -e "${RED}✗ Not in project root or missing files${NC}"
    echo "Please run from /opt/langgraph_x1"
    exit 1
fi

# Check .env file
echo ""
echo "🔍 Checking environment configuration..."
if [ -f ".env" ]; then
    if grep -q "OPENAI_API_KEY=sk-" .env; then
        echo -e "${GREEN}✓ .env file configured${NC}"
    else
        echo -e "${YELLOW}⚠ .env exists but OPENAI_API_KEY may not be set${NC}"
        echo "Please ensure OPENAI_API_KEY is set in .env"
    fi
else
    echo -e "${YELLOW}⚠ .env file not found${NC}"
    echo "Copying .env.example to .env..."
    cp .env.example .env
    echo -e "${YELLOW}⚠ Please edit .env and set OPENAI_API_KEY${NC}"
fi

# Install dependencies
echo ""
echo "📦 Installing project dependencies..."
if pip install -q -r requirements.txt; then
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    exit 1
fi

# Install LangGraph CLI
echo ""
echo "📦 Installing LangGraph CLI..."
echo "Choose installation method:"
echo "  1) pip (recommended)"
echo "  2) npm"
echo "  3) Skip (already installed)"
read -p "Enter choice [1-3]: " install_choice

case $install_choice in
    1)
        echo "Installing via pip..."
        pip install -U langgraph-cli
        ;;
    2)
        if command -v npm &> /dev/null; then
            echo "Installing via npm..."
            npm install -g @langchain/langgraph-cli
        else
            echo -e "${RED}✗ npm not found. Please install Node.js first.${NC}"
            exit 1
        fi
        ;;
    3)
        echo "Skipping installation..."
        ;;
    *)
        echo -e "${RED}✗ Invalid choice${NC}"
        exit 1
        ;;
esac

# Verify installation
echo ""
echo "🔍 Verifying LangGraph CLI installation..."
if command -v langgraph &> /dev/null; then
    VERSION=$(langgraph --version 2>&1 || echo "unknown")
    echo -e "${GREEN}✓ LangGraph CLI installed: ${VERSION}${NC}"
else
    echo -e "${RED}✗ LangGraph CLI not found in PATH${NC}"
    echo "Try: export PATH=\"\$HOME/.local/bin:\$PATH\""
    exit 1
fi

# Validate langgraph.json
echo ""
echo "🔍 Validating langgraph.json..."
if cat langgraph.json | python3 -m json.tool > /dev/null 2>&1; then
    echo -e "${GREEN}✓ langgraph.json is valid${NC}"
    echo ""
    echo "Configuration:"
    cat langgraph.json | python3 -m json.tool
else
    echo -e "${RED}✗ langgraph.json is invalid${NC}"
    exit 1
fi

# Start services (optional)
echo ""
echo "🔍 Checking if PostgreSQL and Redis are needed..."
if docker-compose ps postgres 2>/dev/null | grep -q "Up"; then
    echo -e "${GREEN}✓ PostgreSQL is running${NC}"
else
    echo -e "${YELLOW}⚠ PostgreSQL not running${NC}"
    read -p "Start PostgreSQL and Redis with Docker? [Y/n]: " start_services
    start_services=${start_services:-Y}

    if [[ "$start_services" =~ ^[Yy]$ ]]; then
        echo "Starting services..."
        docker-compose up -d postgres redis
        echo "Waiting for services to be ready..."
        sleep 5
        echo -e "${GREEN}✓ Services started${NC}"
    fi
fi

# Test graph import
echo ""
echo "🔍 Testing graph import..."
if python3 -c "from enterprise_graph import create_enterprise_graph; print('OK')" 2>&1 | grep -q "OK"; then
    echo -e "${GREEN}✓ Graph imports successfully${NC}"
else
    echo -e "${RED}✗ Failed to import graph${NC}"
    echo "Check errors above"
    exit 1
fi

# Setup complete
echo ""
echo "======================================================================"
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo "======================================================================"
echo ""
echo "Next steps:"
echo ""
echo "1️⃣  Start LangGraph Studio:"
echo "   langgraph studio"
echo ""
echo "2️⃣  Open in browser:"
echo "   http://localhost:8123"
echo ""
echo "3️⃣  Alternative: Custom port"
echo "   langgraph studio --port 3000"
echo ""
echo "4️⃣  Read the guide:"
echo "   cat STUDIO_IMPLEMENTATION.md"
echo ""
echo "======================================================================"
echo ""

# Ask to start now
read -p "Start LangGraph Studio now? [Y/n]: " start_now
start_now=${start_now:-Y}

if [[ "$start_now" =~ ^[Yy]$ ]]; then
    echo ""
    echo "🚀 Starting LangGraph Studio..."
    echo "Press Ctrl+C to stop"
    echo ""
    echo "Opening in browser in 5 seconds..."
    echo ""

    # Start in background
    langgraph studio &
    STUDIO_PID=$!

    # Wait and open browser
    sleep 5

    if command -v xdg-open &> /dev/null; then
        xdg-open http://localhost:8123 &
    elif command -v open &> /dev/null; then
        open http://localhost:8123 &
    else
        echo "Please open http://localhost:8123 manually"
    fi

    echo ""
    echo "======================================================================"
    echo "✨ LangGraph Studio is running!"
    echo "======================================================================"
    echo ""
    echo "Access at: http://localhost:8123"
    echo "Press Ctrl+C to stop"
    echo ""

    # Wait for studio process
    wait $STUDIO_PID
else
    echo ""
    echo "You can start later with:"
    echo "  langgraph studio"
    echo ""
fi
