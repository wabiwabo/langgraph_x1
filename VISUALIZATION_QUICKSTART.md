# Graph Visualization - Quick Start Guide

Panduan cepat untuk memvisualisasikan arsitektur LangGraph chatbot Anda.

## 🚀 Cara Termudah (3 Langkah)

### 1. Jalankan Script Visualisasi
```bash
./visualize.sh
```

Script akan:
- ✅ Check API status
- ✅ Download graph diagram
- ✅ Buka di browser otomatis

### 2. Buka HTML Viewer
```bash
# Otomatis di browser
xdg-open graph_viewer.html  # Linux
open graph_viewer.html       # macOS

# Atau double-click file: graph_viewer.html
```

### 3. Lihat Hasilnya! 🎨

Anda akan melihat:
- Interactive graph diagram
- Color-coded nodes
- Routing flows
- Legend dan dokumentasi

---

## 📊 Metode Visualisasi

### Metode 1: HTML Viewer (Recommended)

**Paling mudah dan interaktif!**

```bash
# Buka di browser
open graph_viewer.html
```

**Fitur:**
- ✨ Interactive visualization
- 🔄 Refresh button
- 💾 Export to SVG
- 📖 Built-in legend
- 🎨 Beautiful styling

### Metode 2: Mermaid Live Editor

```bash
# 1. Get diagram
curl -s http://localhost:8000/graph/visualization | \
  python3 -c "import sys, json; print(json.load(sys.stdin)['diagram'])" \
  > graph.mmd

# 2. Copy isi graph.mmd

# 3. Paste ke: https://mermaid.live
```

### Metode 3: Command Line (Quick Check)

```bash
# Get raw mermaid
curl http://localhost:8000/graph/visualization | python3 -m json.tool

# Or save to file
./visualize.sh
cat graph_diagram.mmd
```

### Metode 4: VSCode

```bash
# 1. Install extension
# "Markdown Preview Mermaid Support"

# 2. Open graph_diagram.mmd

# 3. Preview: Ctrl+Shift+V
```

### Metode 5: Generate PNG Image

```bash
# Install mermaid-cli
npm install -g @mermaid-js/mermaid-cli

# Generate PNG
mmdc -i graph_diagram.mmd -o graph.png

# Open
xdg-open graph.png
```

---

## 🎯 Apa yang Divisualisasikan?

### Graph Structure

```
START
  ↓
SUPERVISOR (routing hub)
  ├→ research_agent
  ├→ analysis_agent
  ├→ code_agent
  ├→ rag_agent
  ├→ compliance_agent
  ├→ human_approval (HITL)
  └→ synthesis_agent
       ↓
      END
```

### Node Types

1. **Supervisor** - Central routing logic
2. **Specialist Agents** - Domain-specific processing
3. **Synthesis** - Combines multi-agent results
4. **Human Approval** - HITL interruption point

### Edge Types

- **Solid arrows (→)** - Direct connections
- **Dashed arrows (⤏)** - Conditional routing
- **Bidirectional** - Agents return to supervisor

---

## 🛠️ LangGraph Studio Integration

Untuk pengalaman development yang lebih advanced:

### Install LangGraph CLI

```bash
pip install langgraph-cli
```

### Create langgraph.json

```json
{
  "project": "enterprise-chatbot",
  "graphs": {
    "main": "./enterprise_graph.py:create_enterprise_graph"
  }
}
```

### Start Studio

```bash
langgraph studio
# Opens at: http://localhost:8123
```

**Fitur Studio:**
- 🎮 Interactive testing
- 🐛 Step-by-step debugging
- 📊 State inspection
- ⚡ Live reload
- 📈 Performance profiling

---

## 📸 LangSmith Tracing (Execution Visualization)

Untuk melihat **actual execution** (bukan hanya structure):

### 1. Enable Tracing

Edit `.env`:
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_your-key-here
```

Get API key: https://smith.langchain.com

### 2. Restart
```bash
docker-compose restart chatbot
```

### 3. Send Request
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_id": "test"}'
```

### 4. View Trace

Open: https://smith.langchain.com

Anda akan melihat:
- 🔍 Detailed execution trace
- ⏱️ Timing per step
- 💰 Token usage & costs
- 📊 Visual graph dengan actual path
- 🐛 Error details (jika ada)

---

## 🎨 Visualization Comparison

| Method | Type | Best For | Setup |
|--------|------|----------|-------|
| **HTML Viewer** | Static Structure | Quick view | ✅ Ready |
| **Mermaid Live** | Static Structure | Sharing | ✅ No install |
| **LangGraph Studio** | Interactive | Development | ⚙️ CLI install |
| **LangSmith** | Execution Trace | Monitoring | ⚙️ API key |
| **VSCode** | Static Structure | Documentation | 🔌 Extension |

---

## 🔥 Quick Commands

```bash
# Visualize now (interactive HTML)
./visualize.sh

# Get diagram text
curl -s http://localhost:8000/graph/visualization | \
  python3 -c "import sys, json; print(json.load(sys.stdin)['diagram'])"

# Open HTML viewer
xdg-open graph_viewer.html

# Start LangGraph Studio
langgraph studio

# Check LangSmith traces
# → https://smith.langchain.com
```

---

## 📁 Files Created

- ✅ `graph_viewer.html` - Interactive HTML visualizer
- ✅ `graph_diagram.mmd` - Mermaid diagram file
- ✅ `visualize.sh` - Quick visualization script
- ✅ `LANGGRAPH_STUDIO_GUIDE.md` - Detailed guide

---

## 🐛 Troubleshooting

### Issue: HTML viewer tidak load

**Solution:**
```bash
# Check API running
curl http://localhost:8000/health

# Check CORS (if needed, update api/server.py)
# Allow localhost origins
```

### Issue: Mermaid tidak render

**Solution:**
- Use Mermaid Live: https://mermaid.live
- Or install VSCode extension
- Or generate PNG with mmdc

### Issue: LangGraph Studio tidak connect

**Solution:**
```bash
# Check langgraph.json exists
cat langgraph.json

# Reinstall CLI
pip install -U langgraph-cli

# Check port available
lsof -i :8123
```

---

## 🎯 Next Steps

1. ✅ **Quick visualization**: `./visualize.sh`
2. ✅ **Interactive viewer**: Open `graph_viewer.html`
3. ⚙️ **Enable LangSmith**: See LANGSMITH_INTEGRATION.md
4. 🚀 **Try LangGraph Studio**: `langgraph studio`
5. 📊 **Monitor production**: Set up Grafana dashboards

---

## 📚 Additional Resources

- **LangGraph Studio Docs**: https://langchain-ai.github.io/langgraph/concepts/langgraph_studio
- **Mermaid Docs**: https://mermaid.js.org/
- **LangSmith**: https://docs.smith.langchain.com/
- **Full Guide**: See LANGGRAPH_STUDIO_GUIDE.md

---

## 💡 Tips

1. **Development**: Use HTML viewer for quick checks
2. **Debugging**: Use LangGraph Studio for step-through
3. **Production**: Use LangSmith for execution traces
4. **Documentation**: Export to PNG/SVG for docs
5. **Sharing**: Use Mermaid Live for team collaboration

Happy Visualizing! 🎨✨
