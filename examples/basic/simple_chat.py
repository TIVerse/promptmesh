"""
Simple Chat Example

Demonstrates:
- Two-node conversation
- Context passing between nodes
- Template variable usage
"""

import asyncio
from promptmesh import GraphBuilder
from promptmesh.adapters.llm.mock import MockLLMAdapter


async def main():
    print("=" * 70)
    print("Simple Chat Example")
    print("=" * 70)
    
    # Build a simple conversation graph
    graph = (
        GraphBuilder("simple_chat")
        .add_llm_node(
            "question",
            prompt="Ask a thoughtful question about {{topic}}",
            model="gpt-4"
        )
        .add_llm_node(
            "answer",
            prompt="Answer this question: {{question}}",
            model="gpt-4"
        )
        .connect("question", "answer")
        .set_entry("question")
        .set_exit("answer")
        .build()
    )
    
    # Mock adapter with responses
    adapter = MockLLMAdapter({
        "question": "What are the key principles of {{topic}}?",
        "answer": "The key principles include: modularity, composability, and clarity."
    })
    
    # Execute
    print("\nRunning conversation about AI Safety...\n")
    
    from promptmesh import Graph
    result = await Graph.from_model(graph).run(
        inputs={"topic": "AI Safety"},
        adapters={"llm": adapter}
    )
    
    print(f"Question: {result['question']}")
    print(f"Answer: {result['answer']}")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
