"""
RAG (Retrieval-Augmented Generation) Pipeline Example

Demonstrates:
- Embedding generation
- Vector retrieval
- Context-based LLM generation
- Complete RAG workflow
"""

import asyncio
from promptmesh import GraphBuilder, Graph
from promptmesh.adapters.llm.mock import MockLLMAdapter


async def main():
    print("=" * 70)
    print("RAG Pipeline Example")
    print("=" * 70)
    
    # Build RAG graph
    graph_model = (
        GraphBuilder("rag_pipeline")
        .set_metadata(
            description="Retrieval-Augmented Generation Pipeline",
            tags=["rag", "search", "generation"]
        )
        .add_transform_node(
            "preprocess_query",
            description="Clean and normalize user query"
        )
        .add_embedding_node(
            "embed_query",
            model="text-embedding-3-small",
            input_field="query"
        )
        .add_retrieval_node(
            "search_docs",
            collection="knowledge_base",
            top_k=5
        )
        .add_transform_node(
            "format_context",
            description="Format retrieved documents as context"
        )
        .add_llm_node(
            "generate_answer",
            prompt="""Answer the question based on the context below.

Context:
{{context}}

Question: {{query}}

Answer:""",
            model="gpt-4",
            temperature=0.7,
            system_prompt="You are a helpful assistant that answers questions based on provided context."
        )
        .add_transform_node(
            "add_citations",
            description="Add citations to the answer"
        )
        .connect(
            "preprocess_query",
            "embed_query",
            "search_docs",
            "format_context",
            "generate_answer",
            "add_citations"
        )
        .set_entry("preprocess_query")
        .set_exit("add_citations")
        .build()
    )
    
    print(f"\nGraph: {graph_model.name}")
    print(f"Nodes: {len(graph_model.nodes)}")
    print(f"Pipeline: {' → '.join([n.id for n in graph_model.nodes])}")
    
    # Mock adapters for demonstration
    adapters = {
        "llm": MockLLMAdapter(responses={
            "generate_answer": "Based on the context, RAG combines retrieval with generation for more accurate, grounded responses by first searching relevant documents then generating answers based on that context."
        }),
        "transform": MockLLMAdapter(responses={
            "preprocess_query": "what is rag",
            "format_context": """RAG (Retrieval-Augmented Generation) is a technique that enhances LLMs by:
1. Retrieving relevant documents from a knowledge base
2. Using retrieved context to ground the response
3. Reducing hallucinations through factual grounding""",
            "add_citations": "Answer with citations [1][2]: RAG enhances accuracy by grounding responses in retrieved documents."
        }),
        "embedding": MockLLMAdapter(responses={
            "embed_query": [0.1, 0.2, 0.3, 0.4, 0.5]  # Mock embedding vector
        }),
        "retrieval": MockLLMAdapter(responses={
            "search_docs": [
                {"id": "doc1", "content": "RAG combines retrieval...", "score": 0.95},
                {"id": "doc2", "content": "Vector search enables...", "score": 0.89}
            ]
        })
    }
    
    # Execute
    print("\n" + "-" * 70)
    print("Executing RAG Pipeline")
    print("-" * 70)
    
    result = await Graph.from_model(graph_model).run(
        inputs={"query": "What is RAG?"},
        adapters=adapters
    )
    
    print(f"\n📝 Original Query: What is RAG?")
    print(f"\n🔍 Preprocessed: {result.get('preprocess_query', 'N/A')}")
    print(f"\n🎯 Embeddings Generated: {len(result.get('embed_query', []))} dimensions")
    print(f"\n📚 Retrieved Docs: {len(result.get('search_docs', []))} documents")
    print(f"\n📄 Context:")
    print(f"   {result.get('format_context', 'N/A')[:100]}...")
    print(f"\n💬 Generated Answer:")
    print(f"   {result.get('generate_answer', 'N/A')}")
    print(f"\n✅ Final Answer with Citations:")
    print(f"   {result['add_citations']}")
    
    print("\n" + "=" * 70)
    print("💡 RAG Benefits:")
    print("   ✓ Reduced hallucinations")
    print("   ✓ Up-to-date information")
    print("   ✓ Source attribution")
    print("   ✓ Domain-specific knowledge")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
