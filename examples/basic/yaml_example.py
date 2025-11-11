"""
YAML Loading Example

Demonstrates:
- Loading graphs from YAML files
- Saving graphs to YAML
- Round-trip serialization
"""

import asyncio
from pathlib import Path
from promptmesh import Graph, GraphBuilder
from promptmesh.loaders.yaml_loader import YAMLLoader
from promptmesh.adapters.llm.mock import MockLLMAdapter


async def main():
    print("=" * 70)
    print("YAML Loading Example")
    print("=" * 70)
    
    # 1. Create a graph programmatically
    print("\n1. Creating graph with builder...")
    graph_model = (
        GraphBuilder("yaml_demo")
        .set_metadata(
            description="Demo graph for YAML serialization",
            author="PromptMesh Examples",
            version="1.0.0"
        )
        .add_llm_node(
            "greeter",
            prompt="Greet {{name}} warmly",
            model="gpt-4",
            temperature=0.7
        )
        .add_llm_node(
            "responder",
            prompt="Respond to: {{greeter}}",
            model="gpt-4"
        )
        .connect("greeter", "responder")
        .set_entry("greeter")
        .set_exit("responder")
        .build()
    )
    
    # 2. Save to YAML
    output_path = Path("example_graph.yaml")
    print(f"\n2. Saving to {output_path}...")
    YAMLLoader.save(graph_model, output_path)
    print("✅ Saved successfully")
    
    # 3. Load from YAML
    print(f"\n3. Loading from {output_path}...")
    loaded_graph = YAMLLoader.load(output_path)
    print(f"✅ Loaded graph: {loaded_graph.name}")
    print(f"   Nodes: {len(loaded_graph.nodes)}")
    print(f"   Edges: {len(loaded_graph.edges)}")
    
    # 4. Execute loaded graph
    print("\n4. Executing loaded graph...")
    adapter = MockLLMAdapter({
        "greeter": "Hello, Alice! Welcome!",
        "responder": "Thank you for the warm greeting!"
    })
    
    result = await Graph.from_model(loaded_graph).run(
        inputs={"name": "Alice"},
        adapters={"llm": adapter}
    )
    
    print(f"\n   Greeter: {result['greeter']}")
    print(f"   Responder: {result['responder']}")
    
    # 5. Display YAML content
    print("\n5. Generated YAML content:")
    print("-" * 70)
    print(output_path.read_text())
    print("-" * 70)
    
    # Cleanup
    output_path.unlink()
    print(f"\n✅ Cleaned up {output_path}")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
