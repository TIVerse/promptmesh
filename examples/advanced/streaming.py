"""
Streaming Response Example

Demonstrates:
- Streaming LLM responses
- Token-by-token output
- Async iteration
- Real-time display
"""

import asyncio
from promptmesh import Graph
from promptmesh.models.node import PromptNode, NodeType
from promptmesh.adapters.llm.mock import MockLLMAdapter


class StreamingMockAdapter(MockLLMAdapter):
    """Mock adapter with streaming support."""
    
    async def execute_stream(self, node, context):
        """Stream tokens one at a time."""
        response = await self.execute(node, context)
        
        # Simulate streaming by yielding word by word
        words = str(response).split()
        for word in words:
            await asyncio.sleep(0.1)  # Simulate network delay
            yield word + " "


async def main():
    print("=" * 70)
    print("Streaming Response Example")
    print("=" * 70)
    
    # Create graph
    graph = Graph("streaming_demo", "Streaming Demo")
    graph.add_node(PromptNode(
        id="writer",
        type=NodeType.LLM,
        prompt_template="Write a short poem about {{topic}}",
        model="gpt-4"
    ))
    graph.set_entry_nodes(["writer"])
    graph.set_exit_nodes(["writer"])
    
    # Create streaming adapter
    adapter = StreamingMockAdapter({
        "writer": "Graphs connect the dots with grace, Through nodes and edges they find their place, Prompts flow like a gentle stream, Building workflows like a dream."
    })
    
    print("\n📝 Streaming output (word by word):\n")
    print("-" * 70)
    
    # Get the node
    node = list(graph.nodes.values())[0]
    
    # Stream the response
    from promptmesh.models.execution import ExecutionContext
    context = ExecutionContext(graph_id="test", vars={"topic": "prompt graphs"})
    
    full_response = ""
    async for token in adapter.execute_stream(node, context):
        print(token, end="", flush=True)
        full_response += token
    
    print("\n" + "-" * 70)
    
    print(f"\n✅ Complete response ({len(full_response)} characters)")
    
    print("\n" + "=" * 70)
    print("💡 Streaming Benefits:")
    print("   ✓ Lower perceived latency")
    print("   ✓ Progressive UI updates")
    print("   ✓ Better user experience")
    print("   ✓ Cancel mid-stream")
    print("\n🔧 For real streaming, use:")
    print("   - OpenAIAdapter with execute_stream()")
    print("   - AnthropicAdapter with execute_stream()")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
