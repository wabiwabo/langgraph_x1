# LangGraph Studio Integration Guide

Panduan lengkap untuk mengintegrasikan dan memvisualisasikan aplikasi chatbot ini di **LangGraph Studio**.

## Apa itu LangGraph Studio?

**LangGraph Studio** adalah IDE visual untuk:
- 🎨 **Visualize graph** - Lihat struktur graph secara visual
- 🔍 **Debug execution** - Step-by-step debugging
- 📊 **Monitor state** - Track state changes real-time
- 🧪 **Test interactively** - Test graph dengan UI interaktif
- 🎯 **Optimize workflows** - Analyze dan optimize performance

Website: https://studio.langchain.com

---

## Cara 1: Visualisasi Graph Lokal (Sudah Built-in!)

Aplikasi ini **sudah memiliki** endpoint visualisasi graph!

### Quick Visualization

```bash
# Generate Mermaid diagram
curl http://localhost:8000/graph/visualization

# Atau buka di browser
xdg-open http://localhost:8000/graph/visualization  # Linux
open http://localhost:8000/graph/visualization      # macOS
```

### Lihat Output
Output berupa **Mermaid diagram** yang bisa di-render:

```mermaid
graph TD
    START --> supervisor
    supervisor --> research_agent
    supervisor --> analysis_agent
    supervisor --> code_agent
    supervisor --> rag_agent
    supervisor --> compliance_agent
    supervisor --> synthesis
    supervisor --> human_approval
    research_agent --> supervisor
    analysis_agent --> supervisor
    code_agent --> supervisor
    rag_agent --> supervisor
    compliance_agent --> supervisor
    human_approval --> supervisor
    synthesis --> END
```

### Render Mermaid Diagram

1. **Online**: Copy output ke https://mermaid.live
2. **VSCode**: Install "Markdown Preview Mermaid Support" extension
3. **GitHub**: Langsung di-render di README.md

---

## Cara 2: Export Graph untuk LangGraph Studio

### Step 1: Install LangGraph CLI

```bash
# Install dengan pip
pip install langgraph-cli

# Atau dengan npm (jika prefer Node.js)
npm install -g @langchain/langgraph-cli
```

### Step 2: Buat File Konfigurasi

Buat file `langgraph.json` di root project:

```json
{
  "project": "enterprise-chatbot",
  "graphs": {
    "main": {
      "path": "./enterprise_graph.py",
      "graph": "create_enterprise_graph",
      "checkpointer": "postgres"
    }
  },
  "env": {
    "OPENAI_API_KEY": "${OPENAI_API_KEY}",
    "POSTGRES_HOST": "localhost",
    "POSTGRES_PORT": "5432",
    "POSTGRES_DB": "chatbot",
    "POSTGRES_USER": "postgres",
    "POSTGRES_PASSWORD": "postgres",
    "REDIS_HOST": "localhost",
    "REDIS_PORT": "6379"
  },
  "dependencies": ["requirements.txt"]
}
```

### Step 3: Start LangGraph Studio

```bash
# Start studio
langgraph studio

# Atau specify port
langgraph studio --port 8123

# Studio akan terbuka di browser
# Default: http://localhost:8123
```

---

## Cara 3: Deploy ke LangGraph Cloud (dengan Visualisasi)

LangGraph Cloud menyediakan hosted studio + deployment.

### Step 1: Install LangGraph CLI

```bash
pip install langgraph-cli
```

### Step 2: Login

```bash
langgraph login
# Akan membuka browser untuk authentication
```

### Step 3: Deploy

```bash
# Deploy aplikasi
langgraph deploy --name enterprise-chatbot

# Aplikasi akan di-deploy dan mendapat URL
# Contoh: https://enterprise-chatbot-abc123.langgraph.app
```

### Step 4: Akses Studio

Setelah deploy, Anda bisa akses studio di:
```
https://studio.langchain.com/projects/enterprise-chatbot
```

---

## Cara 4: Visualisasi dengan Python Script

### Generate Graph Image

Buat script `visualize_graph.py`:

```python
#!/usr/bin/env python3
"""
Generate visual representation of the graph
"""
from enterprise_graph import EnterpriseGraph
import json

def visualize_graph():
    """Generate graph visualization"""

    # Create graph
    graph_builder = EnterpriseGraph()
    compiled_graph = graph_builder.create_graph()

    # Method 1: Get Mermaid
    print("=== Mermaid Diagram ===")
    print(compiled_graph.get_graph().draw_mermaid())
    print()

    # Method 2: Get ASCII representation
    print("=== ASCII Diagram ===")
    print(compiled_graph.get_graph().draw_ascii())
    print()

    # Method 3: Export to dict
    print("=== Graph Structure (JSON) ===")
    graph_dict = compiled_graph.get_graph().to_dict()
    print(json.dumps(graph_dict, indent=2))

if __name__ == "__main__":
    visualize_graph()
```

Run:
```bash
python3 visualize_graph.py > graph_visualization.txt
```

### Generate PNG Image (Requires Graphviz)

```python
#!/usr/bin/env python3
"""
Generate PNG image of graph
"""
from enterprise_graph import EnterpriseGraph

def generate_png():
    """Generate PNG image"""

    # Create graph
    graph_builder = EnterpriseGraph()
    compiled_graph = graph_builder.create_graph()

    # Generate and save PNG
    png_data = compiled_graph.get_graph().draw_mermaid_png()

    with open("graph_visualization.png", "wb") as f:
        f.write(png_data)

    print("✅ Graph saved to: graph_visualization.png")

if __name__ == "__main__":
    generate_png()
```

Install dependencies:
```bash
pip install pygraphviz  # Or: apt install graphviz python3-pygraphviz
python3 generate_graph_png.py
```

---

## Cara 5: Integrasi dengan LangSmith untuk Tracing Visual

LangSmith menyediakan **visualisasi execution trace** yang mirip dengan LangGraph Studio.

### Enable LangSmith (Sudah Dijelaskan di LANGSMITH_INTEGRATION.md)

```bash
# Edit .env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_your-key-here

# Restart
docker-compose restart chatbot
```

### View Traces di LangSmith

1. Kirim request ke chatbot:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_id": "test"}'
```

2. Buka LangSmith: https://smith.langchain.com

3. Lihat trace dengan **visual graph**:
   - Setiap node ditampilkan sebagai box
   - Arrows menunjukkan alur eksekusi
   - Click node untuk lihat input/output
   - Lihat timing dan token usage

---

## Fitur Visualisasi yang Tersedia

### 1. Graph Structure Visualization
Melihat struktur complete graph:
- Nodes (agents)
- Edges (connections)
- Conditional routing
- Entry/exit points

### 2. Execution Flow Visualization
Melihat actual execution:
- Path yang diambil
- State changes per step
- Time per node
- Input/output per node

### 3. State Timeline
Melihat state changes over time:
- Messages history
- Agent path
- Processing time accumulation
- Retrieved documents

### 4. Interactive Testing
Test graph dengan UI:
- Input messages
- See real-time execution
- Inspect intermediate states
- Debug errors

---

## Custom Visualization Script

Buat script untuk visualisasi custom sesuai kebutuhan:

### `custom_visualize.py`

```python
#!/usr/bin/env python3
"""
Custom graph visualization with node details
"""
from enterprise_graph import EnterpriseGraph
import networkx as nx
import matplotlib.pyplot as plt

def visualize_with_matplotlib():
    """Create custom visualization with matplotlib"""

    # Create graph
    graph_builder = EnterpriseGraph()
    compiled_graph = graph_builder.create_graph()

    # Get graph representation
    graph_data = compiled_graph.get_graph().to_dict()

    # Create NetworkX graph
    G = nx.DiGraph()

    # Add nodes
    for node in graph_data.get('nodes', []):
        G.add_node(node['id'], label=node.get('label', node['id']))

    # Add edges
    for edge in graph_data.get('edges', []):
        G.add_edge(edge['source'], edge['target'])

    # Layout
    pos = nx.spring_layout(G, seed=42, k=2)

    # Draw
    plt.figure(figsize=(16, 12))

    # Draw nodes
    nx.draw_networkx_nodes(G, pos, node_size=3000, node_color='lightblue', alpha=0.9)

    # Draw edges
    nx.draw_networkx_edges(G, pos, width=2, alpha=0.6, arrows=True, arrowsize=20)

    # Draw labels
    labels = nx.get_node_attributes(G, 'label')
    nx.draw_networkx_labels(G, pos, labels, font_size=10, font_weight='bold')

    plt.title("Enterprise Chatbot Graph Structure", fontsize=16, fontweight='bold')
    plt.axis('off')
    plt.tight_layout()

    # Save
    plt.savefig('graph_custom.png', dpi=300, bbox_inches='tight')
    print("✅ Custom visualization saved to: graph_custom.png")

    # Show
    plt.show()

if __name__ == "__main__":
    visualize_with_matplotlib()
```

Install dependencies:
```bash
pip install matplotlib networkx
python3 custom_visualize.py
```

---

## Visualisasi Real-time dengan Web UI

### Option 1: Custom Streamlit App

Buat `streamlit_visualizer.py`:

```python
#!/usr/bin/env python3
"""
Streamlit app untuk visualisasi graph real-time
"""
import streamlit as st
import requests
import json

st.set_page_config(page_title="LangGraph Chatbot Visualizer", layout="wide")

st.title("🤖 Enterprise Chatbot - Graph Visualizer")

# Sidebar
st.sidebar.header("Configuration")
base_url = st.sidebar.text_input("API URL", "http://localhost:8000")

# Tabs
tab1, tab2, tab3 = st.tabs(["Graph Structure", "Live Test", "Traces"])

with tab1:
    st.header("Graph Structure")

    if st.button("Generate Mermaid"):
        response = requests.get(f"{base_url}/graph/visualization")
        if response.status_code == 200:
            st.code(response.text, language="mermaid")
            st.markdown("### Preview")
            st.markdown(f"```mermaid\n{response.text}\n```")

with tab2:
    st.header("Live Test")

    user_message = st.text_input("Enter message")
    user_id = st.text_input("User ID", "streamlit_user")

    if st.button("Send"):
        with st.spinner("Processing..."):
            response = requests.post(
                f"{base_url}/chat",
                json={"message": user_message, "user_id": user_id}
            )

            if response.status_code == 200:
                result = response.json()

                st.success("Response received!")
                st.write("**Response:**", result.get('response'))

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Agent Path", len(result.get('agent_path', [])))
                    st.json(result.get('agent_path', []))

                with col2:
                    st.metric("Processing Time", f"{sum(result.get('processing_time', {}).values()):.2f}s")
                    st.json(result.get('processing_time', {}))

with tab3:
    st.header("Execution Traces")
    st.info("Enable LangSmith tracing to see detailed traces")
    st.markdown("[Open LangSmith Dashboard](https://smith.langchain.com)")
```

Run:
```bash
pip install streamlit
streamlit run streamlit_visualizer.py
```

### Option 2: React Dashboard

Jika prefer React, template ada di `frontend/` (perlu dibuat).

---

## Comparison: Visualisasi Options

| Method | Pros | Cons | Best For |
|--------|------|------|----------|
| **Built-in API** | ✅ Sudah ada, no setup | ❌ Static only | Quick check |
| **LangGraph Studio** | ✅ Interactive, debugging | ❌ Need CLI install | Development |
| **LangGraph Cloud** | ✅ Hosted, no infra | ❌ Requires account | Production |
| **LangSmith** | ✅ Detailed traces | ❌ Need API key | Monitoring |
| **Streamlit** | ✅ Custom, flexible | ❌ Extra coding | Custom needs |
| **Matplotlib** | ✅ High quality images | ❌ Static only | Documentation |

---

## Quick Start: Simple Visualization

**Paling mudah untuk dicoba sekarang:**

```bash
# 1. Get Mermaid diagram
curl http://localhost:8000/graph/visualization > graph.mmd

# 2. Open in browser
# Copy isi graph.mmd ke: https://mermaid.live

# 3. Screenshot dan save!
```

**Hasilnya**: Diagram visual lengkap dari graph structure Anda! 🎨

---

## Production Recommendations

Untuk production, gunakan kombinasi:

1. **LangSmith** - Untuk detailed execution tracing
2. **Grafana** - Untuk metrics dan monitoring
3. **Custom Dashboard** - Untuk business-specific visualization
4. **LangGraph Studio** (development) - Untuk debugging dan development

---

## Troubleshooting

### Issue: Graph visualization endpoint error

```bash
# Check if endpoint exists
curl http://localhost:8000/docs | grep visualization

# Check logs
docker-compose logs chatbot | grep visualization
```

### Issue: LangGraph Studio tidak connect

```bash
# Check langgraph.json valid
cat langgraph.json | python3 -m json.tool

# Check dependencies
pip list | grep langgraph

# Restart studio
langgraph studio --port 8123
```

### Issue: PNG generation fails

```bash
# Install graphviz
sudo apt install graphviz python3-pygraphviz  # Ubuntu/Debian
brew install graphviz                          # macOS

# Or use mermaid-cli
npm install -g @mermaid-js/mermaid-cli
mmdc -i graph.mmd -o graph.png
```

---

## Resources

- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **LangGraph Studio**: https://studio.langchain.com
- **LangSmith**: https://smith.langchain.com
- **Mermaid Live**: https://mermaid.live
- **GitHub**: https://github.com/langchain-ai/langgraph

---

## Next Steps

1. ✅ Try built-in visualization: `curl http://localhost:8000/graph/visualization`
2. ✅ Copy to Mermaid Live for rendering
3. ✅ Enable LangSmith for execution tracing
4. ✅ Install LangGraph Studio for interactive development
5. ✅ Build custom dashboard for production monitoring

Happy Visualizing! 🎨🚀
