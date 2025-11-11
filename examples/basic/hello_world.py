"""
Hello World Example

Demonstrates:
- Creating a simple graph
- Using mock adapter
- Basic execution
"""

import asyncio
from promptmesh import Graph
from promptmesh.models.node import PromptNode, NodeType
from promptmesh.adapters.llm.mock import MockLLMAdapter


async def main():
    print("=" * 70)
    print("Hello World Example")
    print("=" * 70)
    
    # Create graph
    graph = Graph("hello_world", "Hello World")
    
    # Add node
    graph.add_node(PromptNode(
        id="greeter",
        type=NodeType.LLM,
        prompt_template="Say hello to {{name}} in a friendly way"
    ))
    
    graph.set_entry_nodes(["greeter"])
    graph.set_exit_nodes(["greeter"])
    
    # Create mock adapter
    adapter = MockLLMAdapter({
        "greeter": "Hello, {{name}}! It's wonderful to meet you!"
    })
    
    # Execute
    print("\nExecuting graph...")
    results = await graph.run(
        inputs={"name": "World"},
        adapters={"llm": adapter}
    )
    
    print(f"\nResult: {results['greeter']}")
    print("\n" + "=" * 70)
    print("[SUCCESS] Your first promptmesh graph is working!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
