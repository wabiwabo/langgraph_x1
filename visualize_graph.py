#!/usr/bin/env python3
"""
Generate visual representation of the graph
"""
from enterprise_graph import EnterpriseGraph
import json

def visualize_graph():
    """Generate graph visualization"""

    print("=" * 70)
    print("🎨 LangGraph Chatbot - Graph Visualization")
    print("=" * 70)

    # Create graph
    print("\n📊 Creating graph...")
    graph_builder = EnterpriseGraph()
    compiled_graph = graph_builder.create_graph()
    print("✅ Graph created successfully!")

    # Method 1: Get Mermaid
    print("\n" + "=" * 70)
    print("METHOD 1: Mermaid Diagram (Copy to https://mermaid.live)")
    print("=" * 70)
    try:
        mermaid = compiled_graph.get_graph().draw_mermaid()
        print(mermaid)

        # Save to file
        with open("graph_mermaid.mmd", "w") as f:
            f.write(mermaid)
        print("\n✅ Saved to: graph_mermaid.mmd")
    except Exception as e:
        print(f"❌ Error generating Mermaid: {e}")

    # Method 2: Get ASCII representation
    print("\n" + "=" * 70)
    print("METHOD 2: ASCII Diagram")
    print("=" * 70)
    try:
        ascii_diagram = compiled_graph.get_graph().draw_ascii()
        print(ascii_diagram)
    except Exception as e:
        print(f"❌ Error generating ASCII: {e}")

    # Method 3: Graph structure
    print("\n" + "=" * 70)
    print("METHOD 3: Graph Structure (nodes and edges)")
    print("=" * 70)
    try:
        # Get nodes
        nodes = list(compiled_graph.get_graph().nodes.keys())
        print(f"\n📍 Nodes ({len(nodes)}):")
        for i, node in enumerate(nodes, 1):
            print(f"  {i}. {node}")

        # Get edges
        print(f"\n🔗 Edges:")
        graph_dict = compiled_graph.get_graph().__dict__
        edge_count = 0
        for node, edges in compiled_graph.get_graph().nodes.items():
            if hasattr(edges, 'edges'):
                for edge in edges.edges:
                    edge_count += 1
                    print(f"  {node} → {edge}")

        # Save full structure
        print(f"\n📦 Total: {len(nodes)} nodes, ~{edge_count} edges")

    except Exception as e:
        print(f"❌ Error analyzing structure: {e}")

    # Instructions
    print("\n" + "=" * 70)
    print("📝 Next Steps:")
    print("=" * 70)
    print("1. Copy Mermaid diagram above to: https://mermaid.live")
    print("2. Or open graph_mermaid.mmd in VSCode with Mermaid extension")
    print("3. For live visualization: curl http://localhost:8000/graph/visualization")
    print("4. For LangSmith tracing: See LANGSMITH_INTEGRATION.md")
    print("=" * 70)

if __name__ == "__main__":
    visualize_graph()
