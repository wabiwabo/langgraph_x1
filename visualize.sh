#!/bin/bash
# Quick visualization script for LangGraph Chatbot

set -e

echo "======================================================================"
echo "🎨 LangGraph Chatbot - Graph Visualization"
echo "======================================================================"
echo ""

# Check if API is running
echo "🔍 Checking if API is running..."
if curl -sf http://localhost:8000/health > /dev/null; then
    echo "✅ API is running"
else
    echo "❌ API is not running. Please start with: docker-compose up -d"
    exit 1
fi

# Get graph visualization
echo ""
echo "📊 Fetching graph visualization..."
curl -s http://localhost:8000/graph/visualization | \
    python3 -c "import sys, json; data = json.load(sys.stdin); print(data['diagram'])" \
    > graph_diagram.mmd

echo "✅ Saved to: graph_diagram.mmd"

# Display options
echo ""
echo "======================================================================"
echo "📖 Visualization Options:"
echo "======================================================================"
echo ""
echo "OPTION 1: View in Browser (Recommended)"
echo "  Open file: graph_viewer.html"
echo "  Command: xdg-open graph_viewer.html (Linux)"
echo "  Command: open graph_viewer.html (macOS)"
echo ""
echo "OPTION 2: Mermaid Live Editor"
echo "  1. Open: https://mermaid.live"
echo "  2. Copy contents of graph_diagram.mmd"
echo "  3. Paste into editor"
echo ""
echo "OPTION 3: VSCode"
echo "  1. Install 'Markdown Preview Mermaid Support' extension"
echo "  2. Open graph_diagram.mmd in VSCode"
echo "  3. Preview with Ctrl+Shift+V"
echo ""
echo "OPTION 4: Generate PNG (requires mermaid-cli)"
echo "  npm install -g @mermaid-js/mermaid-cli"
echo "  mmdc -i graph_diagram.mmd -o graph.png"
echo ""
echo "======================================================================"
echo "📊 Graph Structure:"
echo "======================================================================"

# Count nodes and edges
echo ""
echo "Analyzing graph structure..."
nodes=$(grep -o 'supervisor\|research\|analysis\|code\|rag\|compliance\|synthesis\|human_approval' graph_diagram.mmd | sort -u | wc -l)
edges=$(grep -c '\-\->' graph_diagram.mmd || true)

echo "  • Nodes: $nodes agents"
echo "  • Edges: $edges connections"
echo ""
echo "Node List:"
echo "  1. supervisor - Central routing agent"
echo "  2. research - Research and information gathering"
echo "  3. analysis - Data analysis and patterns"
echo "  4. code - Code generation and review"
echo "  5. rag - Retrieval-Augmented Generation"
echo "  6. compliance - Security and compliance checks"
echo "  7. synthesis - Combines results from multiple agents"
echo "  8. human_approval - Human-in-the-loop interruption point"
echo ""
echo "======================================================================"
echo "🚀 Quick Actions:"
echo "======================================================================"
echo ""
echo "View in browser now:"
echo "  xdg-open graph_viewer.html"
echo ""
echo "Or copy diagram to clipboard (Linux with xclip):"
echo "  cat graph_diagram.mmd | xclip -selection clipboard"
echo ""
echo "Or view diagram directly:"
echo "  cat graph_diagram.mmd"
echo ""
echo "======================================================================"

# Ask if user wants to open in browser
read -p "Open visualization in browser now? [Y/n]: " response
response=${response:-Y}

if [[ "$response" =~ ^[Yy]$ ]]; then
    echo ""
    echo "Opening graph_viewer.html in browser..."

    # Detect OS and open
    if command -v xdg-open > /dev/null; then
        xdg-open graph_viewer.html &
    elif command -v open > /dev/null; then
        open graph_viewer.html &
    elif command -v start > /dev/null; then
        start graph_viewer.html &
    else
        echo "Could not detect browser opener. Please open graph_viewer.html manually."
    fi

    echo "✅ Browser opened!"
fi

echo ""
echo "======================================================================"
echo "✨ Done! For more visualization options, see:"
echo "   - LANGGRAPH_STUDIO_GUIDE.md"
echo "   - LANGSMITH_INTEGRATION.md"
echo "======================================================================"
