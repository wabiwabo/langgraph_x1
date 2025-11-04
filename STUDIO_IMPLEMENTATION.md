# LangGraph Studio - Complete Implementation Guide

Panduan lengkap step-by-step untuk mengimplementasikan dan menggunakan **LangGraph Studio** dengan aplikasi chatbot ini.

---

## 📋 Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Installation](#2-installation)
3. [Configuration](#3-configuration)
4. [Starting Studio](#4-starting-studio)
5. [Using Studio UI](#5-using-studio-ui)
6. [Debugging Features](#6-debugging-features)
7. [Advanced Usage](#7-advanced-usage)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Prerequisites

### System Requirements
- Python 3.11+
- Node.js 18+ (for LangGraph CLI)
- Docker (optional, for isolated environment)
- Modern browser (Chrome, Firefox, Edge)

### Check Prerequisites
```bash
# Check Python version
python3 --version  # Should be 3.11+

# Check Node.js (optional but recommended)
node --version     # Should be 18+
npm --version

# Check if in project directory
pwd  # Should be /opt/langgraph_x1
```

---

## 2. Installation

### Method 1: Using pip (Recommended)

```bash
# Install LangGraph CLI
pip install -U langgraph-cli

# Verify installation
langgraph --version
```

### Method 2: Using npm

```bash
# Install via npm
npm install -g @langchain/langgraph-cli

# Verify installation
langgraph --version
```

### Method 3: Using Docker

```bash
# Pull official image
docker pull langchain/langgraph-studio:latest

# Run container
docker run -p 8123:8123 \
  -v $(pwd):/app \
  langchain/langgraph-studio:latest
```

---

## 3. Configuration

### Step 3.1: Project Configuration File

File `langgraph.json` sudah dibuat di project root:

```json
{
  "dependencies": [
    "."
  ],
  "graphs": {
    "enterprise_chatbot": "./enterprise_graph.py:create_enterprise_graph"
  },
  "env": ".env"
}
```

**Penjelasan:**
- `dependencies`: List of dependencies to install
- `graphs`: Graph definitions (file:function format)
- `env`: Environment file path

### Step 3.2: Verify Configuration

```bash
# Check langgraph.json exists
cat langgraph.json

# Validate JSON format
cat langgraph.json | python3 -m json.tool
```

### Step 3.3: Environment Setup

Ensure `.env` file has required variables:

```bash
# Check .env
cat .env

# Required variables:
# - OPENAI_API_KEY
# - POSTGRES_HOST, POSTGRES_PORT, etc.
# - REDIS_HOST, REDIS_PORT
```

### Step 3.4: Install Project Dependencies

```bash
# Install all Python dependencies
pip install -r requirements.txt

# Or use virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
```

---

## 4. Starting Studio

### Method 1: Simple Start

```bash
# Start LangGraph Studio
langgraph studio

# Studio will start at: http://localhost:8123
```

### Method 2: Custom Port

```bash
# Specify custom port
langgraph studio --port 3000

# Access at: http://localhost:3000
```

### Method 3: Specify Config File

```bash
# If langgraph.json is in different location
langgraph studio --config /path/to/langgraph.json
```

### Method 4: With Docker Services

```bash
# Start PostgreSQL and Redis first
docker-compose up -d postgres redis

# Then start studio
langgraph studio
```

### Expected Output

```
🚀 Starting LangGraph Studio...
📦 Loading graph: enterprise_chatbot
✅ Graph loaded successfully
🌐 Studio running at: http://localhost:8123
📖 Open your browser to start developing!
```

---

## 5. Using Studio UI

### 5.1 Opening Studio

```bash
# Start studio
langgraph studio

# Open browser automatically
xdg-open http://localhost:8123  # Linux
open http://localhost:8123       # macOS

# Or manually open: http://localhost:8123
```

### 5.2 Studio Interface Overview

**Left Sidebar:**
- 📊 **Graph View** - Visual representation
- 🧪 **Playground** - Test interface
- 📝 **State Inspector** - View current state
- 📈 **Traces** - Execution history
- ⚙️ **Settings** - Configuration

**Main Panel:**
- Interactive graph visualization
- Node details on click
- Edge routing visualization
- Zoom and pan controls

**Right Panel:**
- Input/output inspector
- State timeline
- Performance metrics
- Error logs

### 5.3 Testing in Playground

#### Step 1: Open Playground Tab
Click "Playground" in left sidebar

#### Step 2: Create New Thread
Click "New Thread" button

#### Step 3: Configure Input
```json
{
  "messages": [
    {
      "role": "user",
      "content": "Hello! Can you help me with research?"
    }
  ],
  "user_id": "studio_user",
  "session_id": "studio_session_001"
}
```

#### Step 4: Run Graph
Click "Run" button or press Ctrl+Enter

#### Step 5: Observe Execution
- Watch nodes light up as they execute
- See state changes in real-time
- Inspect intermediate outputs
- Track timing per node

### 5.4 Inspecting State

**State Timeline:**
- Shows state at each step
- Click any step to see full state
- Compare states across steps
- Export state as JSON

**State Fields:**
```json
{
  "messages": [...],
  "next_agent": "research",
  "agent_path": ["supervisor", "research"],
  "processing_time": {
    "supervisor": 0.5,
    "research": 2.3
  },
  "research_results": "...",
  "retrieved_documents": [...]
}
```

### 5.5 Graph Visualization Features

**Interactive Graph:**
- **Zoom**: Mouse wheel or pinch
- **Pan**: Click and drag
- **Select Node**: Click to inspect
- **Highlight Path**: See execution flow
- **Conditional Edges**: Dashed lines
- **Interrupts**: Marked nodes (human_approval)

**Node Colors:**
- 🟢 Green: Currently executing
- 🔵 Blue: Completed successfully
- 🔴 Red: Error occurred
- ⚪ Gray: Not yet executed

---

## 6. Debugging Features

### 6.1 Step-by-Step Debugging

```bash
# In Studio UI:
1. Click "Debug Mode" toggle
2. Set breakpoints on nodes
3. Run graph
4. Execution pauses at breakpoint
5. Inspect state
6. Step forward or continue
```

**Breakpoint Options:**
- Break on entry
- Break on exit
- Break on condition
- Break on error

### 6.2 State Inspection

**View State at Any Point:**
```bash
# Click any node in timeline
# See full state snapshot:
{
  "messages": [...],
  "agent_path": [...],
  "next_agent": "...",
  "processing_time": {...}
}
```

**Compare States:**
- Select two states
- Click "Compare"
- See diff view
- Identify changes

### 6.3 Error Debugging

**When Error Occurs:**
1. Red node indicator appears
2. Click node to see error details
3. View stack trace
4. See input that caused error
5. Export error report

**Error Panel Shows:**
- Error message
- Stack trace
- Input data
- State at error
- Suggested fixes

### 6.4 Performance Profiling

**Timing Analysis:**
```bash
# Studio shows:
- Total execution time
- Per-node timing
- Slowest nodes
- Bottleneck identification
```

**Metrics Displayed:**
- Node execution time
- State size
- Token usage (if LLM)
- Memory usage
- API call count

---

## 7. Advanced Usage

### 7.1 Testing Different Scenarios

#### Research Query
```json
{
  "messages": [{
    "role": "user",
    "content": "Research the latest trends in AI"
  }],
  "user_id": "test_user"
}
```

#### Code Generation
```json
{
  "messages": [{
    "role": "user",
    "content": "Write a Python function to sort a list"
  }],
  "user_id": "dev_user"
}
```

#### RAG Query
```json
{
  "messages": [{
    "role": "user",
    "content": "Based on our knowledge, what is LangGraph?"
  }],
  "user_id": "rag_user"
}
```

#### HITL Workflow
```json
{
  "messages": [{
    "role": "user",
    "content": "Generate sensitive code that needs approval"
  }],
  "user_id": "hitl_user",
  "requires_approval": true
}
```

### 7.2 Modifying Graph in Real-Time

**Live Reload:**
1. Edit `enterprise_graph.py`
2. Save file
3. Studio auto-reloads
4. Test changes immediately

**No Restart Needed!**

### 7.3 Exporting Traces

**Export Options:**
- JSON format
- CSV format
- Share link
- Download report

```bash
# In Studio UI:
1. Complete a run
2. Click "Export" button
3. Choose format
4. Download or share
```

### 7.4 Comparing Runs

**A/B Testing:**
```bash
# Run 1: Current implementation
# Run 2: Modified implementation
# Click "Compare Runs"
# See side-by-side diff
```

### 7.5 Integration with LangSmith

**Enable LangSmith in Studio:**
```bash
# In .env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_your-key

# Studio will automatically send traces to LangSmith
# View detailed traces at: https://smith.langchain.com
```

---

## 8. Troubleshooting

### Issue 1: Studio Won't Start

**Error:** `langgraph: command not found`

**Solution:**
```bash
# Reinstall CLI
pip install -U langgraph-cli

# Or add to PATH
export PATH="$HOME/.local/bin:$PATH"

# Or use full path
python3 -m langgraph_cli studio
```

---

### Issue 2: Graph Not Loading

**Error:** `Failed to load graph: enterprise_chatbot`

**Solution:**
```bash
# Check langgraph.json syntax
cat langgraph.json | python3 -m json.tool

# Verify graph function exists
grep "def create_enterprise_graph" enterprise_graph.py

# Check dependencies installed
pip install -r requirements.txt
```

---

### Issue 3: Import Errors

**Error:** `ModuleNotFoundError: No module named 'langgraph'`

**Solution:**
```bash
# Ensure dependencies installed
pip install -r requirements.txt

# Or install specific package
pip install langgraph langchain langchain-openai

# Verify installation
python3 -c "import langgraph; print(langgraph.__version__)"
```

---

### Issue 4: Port Already in Use

**Error:** `Address already in use: 8123`

**Solution:**
```bash
# Use different port
langgraph studio --port 3000

# Or kill existing process
lsof -ti:8123 | xargs kill -9

# Then restart
langgraph studio
```

---

### Issue 5: OpenAI API Errors

**Error:** `OpenAI API key not found`

**Solution:**
```bash
# Check .env file
cat .env | grep OPENAI_API_KEY

# Set in environment
export OPENAI_API_KEY=sk-your-key-here

# Or add to .env
echo "OPENAI_API_KEY=sk-your-key-here" >> .env
```

---

### Issue 6: Database Connection Errors

**Error:** `Could not connect to PostgreSQL`

**Solution:**
```bash
# Start PostgreSQL
docker-compose up -d postgres

# Verify running
docker-compose ps postgres

# Check connection
docker-compose exec postgres psql -U postgres -c "SELECT 1"

# Update .env if needed
POSTGRES_HOST=localhost  # or postgres for Docker network
POSTGRES_PORT=5432
```

---

### Issue 7: Graph Execution Hangs

**Possible Causes:**
- Infinite loop in routing
- LLM timeout
- Database lock

**Solution:**
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Check agent_path for loops
# In Studio: Inspect state → agent_path

# Set timeout in graph
# Edit enterprise_graph.py, add timeout parameter

# Restart Studio
langgraph studio
```

---

## 9. Studio Workflow Best Practices

### Development Workflow

```bash
# 1. Start Studio
langgraph studio

# 2. Open in browser
# http://localhost:8123

# 3. Test in Playground
# - Create test cases
# - Run and observe
# - Identify issues

# 4. Edit code
# - Modify agents
# - Update routing logic
# - Fix bugs

# 5. Auto-reload
# - Studio detects changes
# - Graph reloads automatically
# - Test immediately

# 6. Iterate
# - Repeat until satisfied
# - Export successful runs
# - Document learnings
```

### Testing Strategy

```bash
# Test Pyramid:
1. Unit Tests (individual agents)
2. Integration Tests (graph flows)
3. E2E Tests (full scenarios)

# Use Studio for:
- Visual debugging (Integration)
- Flow validation (E2E)
- Performance tuning (All levels)
```

### Debugging Strategy

```bash
# When debugging:
1. Reproduce in Playground
2. Set breakpoints
3. Step through execution
4. Inspect state at each step
5. Identify root cause
6. Fix and verify
```

---

## 10. Quick Reference

### Common Commands

```bash
# Start Studio
langgraph studio

# Custom port
langgraph studio --port 3000

# Specify config
langgraph studio --config ./langgraph.json

# Check version
langgraph --version

# Help
langgraph studio --help
```

### Keyboard Shortcuts (in Studio)

- `Ctrl/Cmd + Enter` - Run graph
- `Ctrl/Cmd + D` - Toggle debug mode
- `Ctrl/Cmd + B` - Set breakpoint
- `Ctrl/Cmd + S` - Save state
- `Ctrl/Cmd + E` - Export trace
- `F5` - Reload graph
- `Esc` - Cancel execution

---

## 11. Next Steps

After mastering Studio:

1. ✅ **Integrate with CI/CD**
   - Run tests before deployment
   - Validate graph changes

2. ✅ **Enable LangSmith**
   - Production monitoring
   - Advanced analytics

3. ✅ **Deploy to LangGraph Cloud**
   - Hosted solution
   - Auto-scaling
   - Managed infrastructure

4. ✅ **Build Custom UI**
   - Use Studio for development
   - Build production UI separately

---

## 12. Resources

- **LangGraph Studio Docs**: https://langchain-ai.github.io/langgraph/concepts/langgraph_studio
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **GitHub**: https://github.com/langchain-ai/langgraph
- **Discord**: https://discord.gg/langchain

---

## 13. Summary

**LangGraph Studio provides:**
- 🎨 Visual graph editor
- 🧪 Interactive testing
- 🐛 Advanced debugging
- 📊 State inspection
- ⚡ Live reload
- 📈 Performance profiling

**Perfect for:**
- Development
- Debugging
- Testing
- Optimization
- Learning LangGraph

**Start now:**
```bash
langgraph studio
# Open: http://localhost:8123
```

Happy Developing! 🚀✨
