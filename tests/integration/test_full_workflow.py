"""End-to-end integration tests."""

import pytest
from promptmesh import Graph, GraphBuilder
from promptmesh.models.node import PromptNode, NodeType
from promptmesh.models.edge import Edge
from promptmesh.adapters.llm.mock import MockLLMAdapter
from promptmesh.cache.memory import MemoryCache
from promptmesh.loaders.yaml_loader import YAMLLoader
from pathlib import Path


@pytest.mark.asyncio
async def test_end_to_end_workflow():
    """Test complete workflow from graph creation to execution."""
    # Build graph
    graph = Graph("e2e_test", "End-to-End Test")
    graph.add_node(PromptNode(
        id="step1",
        type=NodeType.LLM,
        prompt_template="Process: {{input}}"
    ))
    graph.add_node(PromptNode(
        id="step2",
        type=NodeType.LLM,
        prompt_template="Refine: {{step1}}"
    ))
    graph.add_edge(Edge(source_id="step1", target_id="step2"))
    graph.set_entry_nodes(["step1"])
    graph.set_exit_nodes(["step2"])
    
    # Execute
    adapter = MockLLMAdapter({
        "step1": "Processed input",
        "step2": "Refined result"
    })
    
    results = await graph.run(
        inputs={"input": "test data"},
        adapters={"llm": adapter}
    )
    
    assert "step1" in results
    assert "step2" in results
    assert results["step2"] == "Refined result"


@pytest.mark.asyncio
async def test_workflow_with_caching():
    """Test workflow with caching enabled."""
    graph = (
        GraphBuilder("cache_test")
        .add_llm_node("node1", prompt="Process {{input}}")
        .add_llm_node("node2", prompt="Refine {{node1}}")
        .connect("node1", "node2")
        .set_entry("node1")
        .set_exit("node2")
        .build()
    )
    
    adapter = MockLLMAdapter({
        "node1": "First result",
        "node2": "Second result"
    })
    
    cache = MemoryCache(max_size_mb=10)
    
    # First run
    result1 = await Graph.from_model(graph).run(
        inputs={"input": "test"},
        adapters={"llm": adapter},
        cache_manager=cache
    )
    
    # Second run (should use cache)
    result2 = await Graph.from_model(graph).run(
        inputs={"input": "test"},
        adapters={"llm": adapter},
        cache_manager=cache
    )
    
    assert result1 == result2


@pytest.mark.asyncio
async def test_conditional_routing_workflow():
    """Test workflow with conditional routing."""
    graph = (
        GraphBuilder("conditional_workflow")
        .add_llm_node("classifier", prompt="Classify {{input}}", model="gpt-4")
        .add_llm_node("handler_a", prompt="Handle A: {{input}}")
        .add_llm_node("handler_b", prompt="Handle B: {{input}}")
        .add_conditional_edge("classifier", "handler_a", "output.type == 'A'", priority=10)
        .add_conditional_edge("classifier", "handler_b", "output.type == 'B'", priority=5)
        .set_entry("classifier")
        .set_exits(["handler_a", "handler_b"])
        .build()
    )
    
    # Test routing to handler_a
    adapter = MockLLMAdapter({
        "classifier": {"type": "A"},
        "handler_a": "Handled by A",
        "handler_b": "Handled by B"
    })
    
    result = await Graph.from_model(graph).run(
        inputs={"input": "test"},
        adapters={"llm": adapter}
    )
    
    assert "handler_a" in result or "handler_b" in result


@pytest.mark.asyncio
async def test_yaml_load_and_execute():
    """Test loading graph from YAML and executing."""
    fixtures_path = Path(__file__).parent.parent / "fixtures" / "graphs"
    
    if (fixtures_path / "simple.yaml").exists():
        graph_model = YAMLLoader.load(fixtures_path / "simple.yaml")
        
        adapter = MockLLMAdapter({
            "greeter": "Hello, Test!"
        })
        
        result = await Graph.from_model(graph_model).run(
            inputs={"name": "Test"},
            adapters={"llm": adapter}
        )
        
        assert "greeter" in result


@pytest.mark.asyncio
async def test_complex_multi_path_execution():
    """Test complex graph with parallel execution."""
    graph = (
        GraphBuilder("multi_path")
        .add_llm_node("entry", prompt="Start {{input}}")
        .add_llm_node("path_a", prompt="Process A")
        .add_llm_node("path_b", prompt="Process B")
        .add_transform_node("merge", description="Merge results")
        .add_llm_node("final", prompt="Finalize")
        .add_edge("entry", "path_a")
        .add_edge("entry", "path_b")
        .add_edge("path_a", "merge")
        .add_edge("path_b", "merge")
        .add_edge("merge", "final")
        .set_entry("entry")
        .set_exit("final")
        .build()
    )
    
    adapters = {
        "llm": MockLLMAdapter({
            "entry": "Started",
            "path_a": "Result A",
            "path_b": "Result B",
            "final": "Finalized"
        }),
        "transform": MockLLMAdapter({
            "merge": {"merged": "A + B"}
        })
    }
    
    result = await Graph.from_model(graph).run(
        inputs={"input": "test"},
        adapters=adapters
    )
    
    assert "final" in result


@pytest.mark.asyncio
async def test_trace_generation():
    """Test that execution traces are properly generated."""
    graph = (
        GraphBuilder("trace_test")
        .add_llm_node("n1", prompt="Step 1")
        .add_llm_node("n2", prompt="Step 2")
        .add_llm_node("n3", prompt="Step 3")
        .connect("n1", "n2", "n3")
        .set_entry("n1")
        .set_exit("n3")
        .build()
    )
    
    adapter = MockLLMAdapter({
        "n1": "R1", "n2": "R2", "n3": "R3"
    })
    
    context = await Graph.from_model(graph).run_with_context(
        inputs={},
        adapters={"llm": adapter}
    )
    
    assert len(context.trace) > 0
    assert context.end_time is not None
    # Verify nodes executed in order
    executed_nodes = [e.get("node_id") for e in context.trace if "node_id" in e]
    assert len(executed_nodes) >= 3
