#!/bin/bash
# Start LangGraph Studio with LangSmith for local development

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "======================================================================"
echo "LangGraph Studio - Local Development Server"
echo "======================================================================"
echo ""

# Check if langgraph-cli is installed
if ! command -v langgraph &> /dev/null; then
    echo -e "${YELLOW}LangGraph CLI not found. Installing...${NC}"
    pip install -U "langgraph-cli[inmem]"
    echo -e "${GREEN}Installed successfully${NC}"
else
    VERSION=$(langgraph --version 2>&1 || echo "unknown")
    echo -e "${GREEN}LangGraph CLI installed: ${VERSION}${NC}"
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Warning: .env file not found${NC}"
    echo "Creating from .env.example..."
    cp .env.example .env
    echo -e "${RED}Please edit .env and set required variables${NC}"
    exit 1
fi

# Check LangSmith configuration
echo ""
echo "Checking LangSmith configuration..."

if grep -q "^LANGCHAIN_API_KEY=lsv2_pt_" .env 2>/dev/null; then
    echo -e "${GREEN}LangSmith API key configured${NC}"
    TRACING_ENABLED=true
elif grep -q "^LANGCHAIN_TRACING_V2=true" .env 2>/dev/null; then
    echo -e "${YELLOW}Tracing enabled but API key may not be set${NC}"
    echo "Get your API key from: https://smith.langchain.com/settings"
    TRACING_ENABLED=true
else
    echo -e "${YELLOW}LangSmith tracing not configured${NC}"
    echo "To enable:"
    echo "  1. Sign up at https://smith.langchain.com"
    echo "  2. Get API key from Settings"
    echo "  3. Add to .env:"
    echo "     LANGCHAIN_TRACING_V2=true"
    echo "     LANGCHAIN_API_KEY=lsv2_pt_your-key"
    TRACING_ENABLED=false
fi

# Check langgraph.json
echo ""
echo "Checking langgraph.json..."
if [ -f "langgraph.json" ]; then
    if cat langgraph.json | python3 -m json.tool > /dev/null 2>&1; then
        echo -e "${GREEN}langgraph.json is valid${NC}"
    else
        echo -e "${RED}langgraph.json is invalid JSON${NC}"
        exit 1
    fi
else
    echo -e "${RED}langgraph.json not found${NC}"
    exit 1
fi

# Test graph import
echo ""
echo "Testing graph import..."
if python3 -c "from enterprise_graph import create_enterprise_graph; print('OK')" 2>&1 | grep -q "OK"; then
    echo -e "${GREEN}Graph imports successfully${NC}"
else
    echo -e "${RED}Failed to import graph${NC}"
    echo "Check for import errors above"
    exit 1
fi

# Choose mode
echo ""
echo "======================================================================"
echo "Select Mode:"
echo "======================================================================"
echo ""
echo "1) Standard mode (http://localhost:2024)"
echo "2) Tunnel mode (for Safari or remote access)"
echo "3) Debug mode (with breakpoint support, port 5678)"
echo "4) Custom port"
echo ""
read -p "Enter choice [1-4]: " mode_choice

# Set command based on choice
case $mode_choice in
    1)
        CMD="langgraph dev"
        PORT=2024
        MODE="standard"
        ;;
    2)
        CMD="langgraph dev --tunnel"
        PORT="tunnel"
        MODE="tunnel"
        echo ""
        echo -e "${BLUE}Tunnel mode: You'll receive a public URL${NC}"
        ;;
    3)
        # Check if debugpy is installed
        if ! python3 -c "import debugpy" 2>/dev/null; then
            echo ""
            echo -e "${YELLOW}Installing debugpy for debugging support...${NC}"
            pip install debugpy
        fi
        CMD="langgraph dev --debug-port 5678"
        PORT=2024
        MODE="debug"
        echo ""
        echo -e "${BLUE}Debug mode: Attach debugger to port 5678${NC}"
        ;;
    4)
        read -p "Enter port number: " custom_port
        CMD="langgraph dev --port $custom_port"
        PORT=$custom_port
        MODE="custom"
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

# Display information
echo ""
echo "======================================================================"
echo "Configuration Summary"
echo "======================================================================"
echo ""
echo "Mode: $MODE"
if [ "$PORT" != "tunnel" ]; then
    echo "API Server: http://localhost:$PORT"
fi
echo "LangSmith Tracing: $TRACING_ENABLED"
echo "Hot Reload: Enabled"
echo ""

if [ "$TRACING_ENABLED" = true ]; then
    PROJECT=$(grep "^LANGCHAIN_PROJECT=" .env 2>/dev/null | cut -d= -f2 || echo "enterprise-chatbot")
    echo "LangSmith Project: $PROJECT"
    echo "View traces: https://smith.langchain.com/projects"
fi

echo ""
echo "======================================================================"
echo "How to Access Studio:"
echo "======================================================================"
echo ""

if [ "$PORT" = "tunnel" ]; then
    echo "Wait for tunnel URL to be displayed, then:"
    echo "  Open: https://smith.langchain.com/studio/?baseUrl=<tunnel-url>"
else
    echo "Option 1: Direct URL"
    echo "  Open: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:$PORT"
    echo ""
    echo "Option 2: LangSmith UI"
    echo "  1. Go to: https://smith.langchain.com"
    echo "  2. Navigate to Deployments"
    echo "  3. Click 'Connect to Local Server'"
    echo "  4. Enter: http://127.0.0.1:$PORT"
fi

if [ "$MODE" = "debug" ]; then
    echo ""
    echo "======================================================================"
    echo "Debugger Setup:"
    echo "======================================================================"
    echo ""
    echo "VS Code:"
    echo "  1. Set breakpoints in your code"
    echo "  2. F5 or Debug → Start Debugging"
    echo "  3. Select 'Attach to LangGraph' configuration"
    echo ""
    echo "PyCharm:"
    echo "  1. Run → Edit Configurations → Add Remote Debug"
    echo "  2. Host: localhost, Port: 5678"
    echo "  3. Start debug session"
fi

echo ""
echo "======================================================================"
echo "Commands:"
echo "======================================================================"
echo ""
echo "Stop server: Ctrl+C"
echo "View logs: Check terminal output"
echo "Reload graph: Save any .py file (auto-reload)"
echo ""
echo "======================================================================"
echo ""

# Ask to start
read -p "Start development server now? [Y/n]: " start_now
start_now=${start_now:-Y}

if [[ "$start_now" =~ ^[Yy]$ ]]; then
    echo ""
    echo "Starting development server..."
    echo "Command: $CMD"
    echo ""
    echo -e "${GREEN}Server is starting...${NC}"
    echo ""

    # Execute command
    $CMD
else
    echo ""
    echo "You can start manually with:"
    echo "  $CMD"
    echo ""
fi
