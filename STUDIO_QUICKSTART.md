# LangGraph Studio - Quick Start (5 Minutes)

Mulai menggunakan LangGraph Studio dalam 5 menit!

---

## 🚀 Method 1: Automated Setup (EASIEST!)

```bash
# Run setup script
./setup_studio.sh

# Follow the prompts
# Script will:
# ✅ Check dependencies
# ✅ Install LangGraph CLI
# ✅ Validate configuration
# ✅ Start Studio
# ✅ Open in browser
```

**That's it!** Studio akan terbuka di browser Anda.

---

## ⚡ Method 2: Manual Setup (3 Commands)

```bash
# 1. Install CLI
pip install -U langgraph-cli

# 2. Start Studio
langgraph studio

# 3. Open browser
# http://localhost:8123
```

Done! 🎉

---

## 📖 Using Studio (First Time)

### Step 1: Open Playground

Klik "Playground" di sidebar kiri

### Step 2: Enter Input

```json
{
  "messages": [
    {
      "role": "user",
      "content": "Hello! Can you help me?"
    }
  ],
  "user_id": "studio_test"
}
```

### Step 3: Run

Klik tombol "Run" atau tekan `Ctrl+Enter`

### Step 4: Watch Execution

- 🟢 Node akan menyala saat di-execute
- 📊 Lihat state changes real-time
- ⏱️ Track timing per node
- 📝 Inspect outputs

### Step 5: Inspect Results

Klik node manapun untuk melihat:
- Input yang diterima
- Output yang dihasilkan
- State saat itu
- Processing time

---

## 🎯 Quick Test Scenarios

### Test 1: Simple Chat
```json
{
  "messages": [{"role": "user", "content": "Hello!"}],
  "user_id": "test1"
}
```

### Test 2: Research Query
```json
{
  "messages": [{"role": "user", "content": "Research AI trends"}],
  "user_id": "test2"
}
```

### Test 3: Code Generation
```json
{
  "messages": [{"role": "user", "content": "Write a Python fibonacci function"}],
  "user_id": "test3"
}
```

### Test 4: RAG Query
```json
{
  "messages": [{"role": "user", "content": "What is in our knowledge base about Tesla?"}],
  "user_id": "test4"
}
```

---

## 🐛 Debugging Features

### Set Breakpoints
1. Click node in graph
2. Click "Add Breakpoint"
3. Run graph
4. Execution pauses at breakpoint
5. Inspect state
6. Step forward

### View State History
1. Click "State" tab
2. See timeline of states
3. Click any state to inspect
4. Compare states side-by-side

### Export Trace
1. Complete a run
2. Click "Export" button
3. Choose JSON or CSV
4. Download or share

---

## ⚙️ Configuration

### langgraph.json (Already Created!)

```json
{
  "dependencies": ["."],
  "graphs": {
    "enterprise_chatbot": "./enterprise_graph.py:create_enterprise_graph"
  },
  "env": ".env"
}
```

### Custom Port

```bash
langgraph studio --port 3000
# Access at: http://localhost:3000
```

### Different Config File

```bash
langgraph studio --config /path/to/langgraph.json
```

---

## 🎨 Studio UI Overview

### Left Sidebar
- 📊 **Graph** - Visual representation
- 🧪 **Playground** - Testing interface
- 📝 **State** - State inspector
- 📈 **Traces** - Execution history
- ⚙️ **Settings** - Configuration

### Main Panel
- Interactive graph visualization
- Click nodes to inspect
- Zoom and pan
- Highlight execution path

### Right Panel
- Input/output details
- State timeline
- Performance metrics
- Error logs (if any)

---

## ⌨️ Keyboard Shortcuts

- `Ctrl+Enter` - Run graph
- `Ctrl+D` - Toggle debug mode
- `Ctrl+B` - Set breakpoint
- `Ctrl+S` - Save state
- `Ctrl+E` - Export trace
- `F5` - Reload graph
- `Esc` - Cancel execution

---

## 🔧 Troubleshooting

### Issue: `langgraph: command not found`

```bash
# Solution 1: Reinstall
pip install -U langgraph-cli

# Solution 2: Add to PATH
export PATH="$HOME/.local/bin:$PATH"

# Solution 3: Use full path
python3 -m langgraph_cli studio
```

### Issue: Port 8123 in use

```bash
# Use different port
langgraph studio --port 3000

# Or kill existing
lsof -ti:8123 | xargs kill -9
```

### Issue: Graph won't load

```bash
# Check syntax
cat langgraph.json | python3 -m json.tool

# Test import
python3 -c "from enterprise_graph import create_enterprise_graph"

# Check dependencies
pip install -r requirements.txt
```

### Issue: OpenAI errors

```bash
# Check .env
cat .env | grep OPENAI_API_KEY

# Set if missing
echo "OPENAI_API_KEY=sk-your-key" >> .env
```

---

## 📚 Learn More

### Guides
- `STUDIO_IMPLEMENTATION.md` - Complete implementation guide
- `LANGGRAPH_STUDIO_GUIDE.md` - Detailed features
- `TESTING_GUIDE.md` - Testing strategies

### Commands
```bash
# Help
langgraph studio --help

# Version
langgraph --version

# List graphs
langgraph list
```

---

## 🎯 Next Steps

After getting familiar with Studio:

1. ✅ **Test different scenarios** in Playground
2. ✅ **Debug with breakpoints** to understand flow
3. ✅ **Modify code** and see live reload
4. ✅ **Compare runs** to optimize performance
5. ✅ **Export traces** for documentation
6. ✅ **Enable LangSmith** for production monitoring

---

## 💡 Pro Tips

1. **Use Debug Mode** - Great for understanding execution flow
2. **Set Breakpoints** - Pause and inspect state
3. **Compare States** - See what changed between steps
4. **Export Successful Runs** - Document working scenarios
5. **Live Reload** - Edit code while Studio is running
6. **Keyboard Shortcuts** - Much faster than clicking
7. **Multiple Tabs** - Test different scenarios in parallel

---

## 🚀 Quick Reference

```bash
# Start Studio (automated)
./setup_studio.sh

# Start Studio (manual)
langgraph studio

# Custom port
langgraph studio --port 3000

# Stop Studio
Ctrl+C

# Access URL
http://localhost:8123
```

---

## ✨ Summary

**LangGraph Studio = Visual IDE for your graph**

**Features:**
- 🎨 Visual graph editor
- 🧪 Interactive playground
- 🐛 Advanced debugging
- 📊 State inspection
- ⚡ Live reload
- 📈 Performance metrics

**Perfect for:**
- Development
- Testing
- Debugging
- Learning
- Optimization

**Get Started Now:**
```bash
./setup_studio.sh
```

Happy Building! 🚀✨
