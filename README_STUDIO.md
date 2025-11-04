# 🎨 LangGraph Studio - Complete Guide

## 📋 Overview

LangGraph Studio adalah **Visual IDE** untuk mengembangkan, test, dan debug aplikasi LangGraph.

```
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph Studio                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────┐  ┌──────────────┐  ┌─────────────────────┐  │
│  │          │  │              │  │                     │  │
│  │  Graph   │  │  Playground  │  │  State Inspector    │  │
│  │  Visual  │  │              │  │                     │  │
│  │          │  │  Test Here   │  │  View State         │  │
│  │          │  │              │  │                     │  │
│  └──────────┘  └──────────────┘  └─────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                                                        │  │
│  │   START → Supervisor → Research → Supervisor → END   │  │
│  │              ↓                                         │  │
│  │           Analysis                                     │  │
│  │              ↓                                         │  │
│  │            Code                                        │  │
│  │              ↓                                         │  │
│  │          Synthesis                                     │  │
│  │                                                        │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start (Choose One)

### Option A: Automated (Recommended)
```bash
./setup_studio.sh
```
✅ Auto-install, auto-configure, auto-start!

### Option B: Manual (3 Steps)
```bash
# 1. Install
pip install -U langgraph-cli

# 2. Start
langgraph studio

# 3. Open
# http://localhost:8123
```

### Option C: Docker
```bash
docker pull langchain/langgraph-studio
docker run -p 8123:8123 -v $(pwd):/app langchain/langgraph-studio
```

---

## 📁 Files Structure

```
/opt/langgraph_x1/
├── langgraph.json              ← Studio config (✓ created)
├── enterprise_graph.py         ← Your graph definition
├── setup_studio.sh             ← Automated setup script
├── STUDIO_QUICKSTART.md        ← 5-minute guide
├── STUDIO_IMPLEMENTATION.md    ← Complete guide
└── .env                        ← Environment variables
```

---

## 🎯 What Can You Do?

### 1. Visual Graph Exploration
```
┌─────────────────────────────────────┐
│  Interactive Graph                   │
│                                      │
│  [supervisor] ──→ [research]        │
│       ↓                              │
│  [analysis] ──→ [supervisor]        │
│       ↓                              │
│  [synthesis] ──→ [END]              │
│                                      │
│  Click any node to inspect!          │
└─────────────────────────────────────┘
```

### 2. Interactive Testing
```json
Input:
{
  "messages": [{"role": "user", "content": "Hello!"}],
  "user_id": "test"
}

↓ [Run] ↓

Watch execution in real-time:
🟢 supervisor (0.5s)
  ↓
🟢 research (2.3s)
  ↓
🟢 supervisor (0.3s)
  ↓
🟢 synthesis (1.2s)
  ↓
✅ Done!
```

### 3. Step-by-Step Debugging
```
Set breakpoint → Run → Pause → Inspect → Step
                                   ↓
                          View full state:
                          {
                            "messages": [...],
                            "agent_path": [...],
                            "next_agent": "research"
                          }
```

### 4. State Timeline
```
Time ────────────────────────────────►

Step 1: START
  State: {"messages": [...]}

Step 2: Supervisor
  State: {"messages": [...], "next_agent": "research"}

Step 3: Research
  State: {..., "research_results": "..."}

Step 4: Synthesis
  State: {..., "response": "final answer"}
```

### 5. Performance Profiling
```
Total: 4.5s

supervisor:  0.5s (11%)  ▓▓
research:    2.3s (51%)  ▓▓▓▓▓▓▓▓▓▓
supervisor:  0.3s (7%)   ▓
synthesis:   1.4s (31%)  ▓▓▓▓▓▓
```

---

## 🎮 Studio UI Guide

### Layout
```
┌─────────────────────────────────────────────────────────┐
│  LangGraph Studio                          [Settings]   │
├──────┬─────────────────────────────────────┬────────────┤
│      │                                     │            │
│ 📊   │        GRAPH VISUALIZATION         │   State    │
│ Graph│                                     │  Inspector │
│      │   [supervisor] → [research]        │            │
│ 🧪   │         ↓                           │  Input:    │
│ Play │   [analysis] → [synthesis]         │  {...}     │
│      │                                     │            │
│ 📝   │   Click nodes to inspect            │  Output:   │
│ State│   Drag to pan, scroll to zoom      │  {...}     │
│      │                                     │            │
│ 📈   │                                     │  Timing:   │
│ Trace│                                     │  2.5s      │
│      │                                     │            │
│ ⚙️   │                                     │            │
│ Set  │                                     │            │
│      │                                     │            │
├──────┴─────────────────────────────────────┴────────────┤
│  Status: Ready | Last run: 2.5s | Nodes: 8 | Edges: 12 │
└─────────────────────────────────────────────────────────┘
```

---

## 🔥 Key Features

### ✅ What You Get

| Feature | Description | Benefit |
|---------|-------------|---------|
| **Visual Editor** | Interactive graph display | Understand structure |
| **Live Testing** | Test in playground | Rapid iteration |
| **Debugging** | Breakpoints & step-through | Find bugs fast |
| **State Inspector** | View state at any point | Deep insights |
| **Live Reload** | Auto-reload on code change | Fast development |
| **Performance** | Timing & profiling | Optimize speed |
| **Export** | Save traces & states | Documentation |
| **Compare** | Side-by-side runs | A/B testing |

---

## 📖 Usage Scenarios

### Scenario 1: Development
```bash
# Edit code → Save → Auto reload → Test → Repeat

1. Start Studio: langgraph studio
2. Open Playground
3. Test your graph
4. Edit enterprise_graph.py
5. Save (auto-reloads!)
6. Test again
7. Iterate until perfect
```

### Scenario 2: Debugging
```bash
# Bug found → Set breakpoint → Inspect → Fix

1. Reproduce bug in Playground
2. Set breakpoint on suspicious node
3. Run graph
4. Execution pauses at breakpoint
5. Inspect state
6. Identify root cause
7. Fix code
8. Verify fix
```

### Scenario 3: Testing
```bash
# Create test cases → Run → Verify → Export

1. Create test scenarios
2. Run each in Playground
3. Verify outputs
4. Check performance
5. Export successful runs
6. Use as regression tests
```

### Scenario 4: Optimization
```bash
# Profile → Identify bottleneck → Optimize → Measure

1. Run graph with realistic input
2. Check performance panel
3. Find slowest nodes
4. Optimize those nodes
5. Run again
6. Compare results
7. Repeat until satisfied
```

---

## 🛠️ Configuration

### langgraph.json
```json
{
  "dependencies": [
    "."  // Current directory
  ],
  "graphs": {
    "enterprise_chatbot": "./enterprise_graph.py:create_enterprise_graph"
  },
  "env": ".env"  // Environment variables
}
```

### Environment (.env)
```bash
# Required
OPENAI_API_KEY=sk-your-key-here

# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=chatbot
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Optional: LangSmith integration
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_your-key
```

---

## 🎯 Testing Checklist

### Basic Tests
- [ ] Simple chat message
- [ ] Research query
- [ ] Code generation
- [ ] Analysis request
- [ ] RAG query

### Agent Routing Tests
- [ ] Routes to research agent
- [ ] Routes to analysis agent
- [ ] Routes to code agent
- [ ] Routes to synthesis agent
- [ ] Returns to supervisor correctly

### Error Handling
- [ ] Invalid input handling
- [ ] LLM timeout handling
- [ ] Database error handling
- [ ] Missing data handling

### Performance Tests
- [ ] Response time < 5s
- [ ] No infinite loops
- [ ] Memory usage acceptable
- [ ] Token usage reasonable

---

## 🐛 Common Issues & Solutions

### Issue: Studio won't start
```bash
# Check installation
langgraph --version

# Reinstall if needed
pip install -U langgraph-cli

# Check PATH
echo $PATH

# Add if needed
export PATH="$HOME/.local/bin:$PATH"
```

### Issue: Graph won't load
```bash
# Validate config
cat langgraph.json | python3 -m json.tool

# Test import
python3 -c "from enterprise_graph import create_enterprise_graph"

# Check dependencies
pip install -r requirements.txt
```

### Issue: Execution errors
```bash
# Check .env
cat .env | grep OPENAI_API_KEY

# Start services
docker-compose up -d postgres redis

# Check logs
docker-compose logs -f chatbot
```

---

## 📚 Learning Path

### Beginner
1. ✅ Start Studio: `./setup_studio.sh`
2. ✅ Run simple test in Playground
3. ✅ Explore graph visualization
4. ✅ Inspect node details

### Intermediate
1. ✅ Set breakpoints
2. ✅ Step through execution
3. ✅ Inspect state timeline
4. ✅ Compare different runs

### Advanced
1. ✅ Modify graph live
2. ✅ Profile performance
3. ✅ Export and analyze traces
4. ✅ Integrate with LangSmith

---

## 🔗 Related Guides

| File | Purpose | When to Read |
|------|---------|--------------|
| `STUDIO_QUICKSTART.md` | 5-min quick start | Start here! |
| `STUDIO_IMPLEMENTATION.md` | Complete guide | Deep dive |
| `LANGGRAPH_STUDIO_GUIDE.md` | Feature details | Learn all features |
| `TESTING_GUIDE.md` | Testing strategies | For QA |
| `LANGSMITH_INTEGRATION.md` | Production monitoring | For production |

---

## 💡 Pro Tips

1. **Use Keyboard Shortcuts** - `Ctrl+Enter` to run
2. **Set Breakpoints Early** - Understand flow from start
3. **Compare States** - See what each node changes
4. **Export Good Runs** - Save as test cases
5. **Live Reload** - Edit code while Studio runs
6. **Multiple Scenarios** - Test edge cases
7. **Profile Regularly** - Catch performance issues early
8. **LangSmith Integration** - Best of both worlds

---

## 🚀 Get Started Now!

### Fastest Way (1 Command)
```bash
./setup_studio.sh
```

### Manual Way (3 Commands)
```bash
pip install -U langgraph-cli
langgraph studio
# Open: http://localhost:8123
```

### Docker Way
```bash
docker run -p 8123:8123 -v $(pwd):/app langchain/langgraph-studio
```

---

## ✨ What's Next?

After mastering Studio:

1. ✅ **Production Deployment**
   - Deploy to LangGraph Cloud
   - Or use Docker/Kubernetes

2. ✅ **Monitoring**
   - Enable LangSmith tracing
   - Set up Grafana dashboards

3. ✅ **Optimization**
   - Use profiling data
   - Optimize slow nodes
   - Reduce token usage

4. ✅ **Custom UI**
   - Build production frontend
   - Integrate with your app

---

## 📞 Resources

- **Docs**: https://langchain-ai.github.io/langgraph/concepts/langgraph_studio
- **GitHub**: https://github.com/langchain-ai/langgraph
- **Discord**: https://discord.gg/langchain
- **LangSmith**: https://smith.langchain.com

---

## 🎉 Summary

**LangGraph Studio = Your Graph Development IDE**

**Setup:** `./setup_studio.sh`
**Access:** `http://localhost:8123`
**Use:** Visual testing, debugging, optimization

**Perfect for:**
- 🎨 Visual development
- 🧪 Interactive testing
- 🐛 Advanced debugging
- 📊 State inspection
- ⚡ Fast iteration
- 📈 Performance tuning

**Get Started:**
```bash
./setup_studio.sh
```

Happy Building with LangGraph Studio! 🚀✨
