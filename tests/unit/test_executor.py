"""Tests for graph executor."""

import pytest
from promptmesh.core.executor import GraphExecutor
from promptmesh.models.execution import ExecutionContext
from promptmesh.core.exceptions import TimeoutError as PromptMeshTimeoutError


@pytest.mark.asyncio
async def test_executor_simple_graph(simple_graph, mock_llm_adapter):
    """Test execution of simple graph."""
    executor = GraphExecutor(
        graph=simple_graph,
        adapters={"llm": mock_llm_adapter}
    )
    
    context = await executor.execute(inputs={"name": "World"})
    
    assert "node1" in context.outputs
    assert "node2" in context.outputs
    assert len(context.trace) > 0


@pytest.mark.asyncio
async def test_executor_with_cache(simple_graph, mock_llm_adapter, memory_cache):
    """Test that caching works."""
    executor = GraphExecutor(
        graph=simple_graph,
        adapters={"llm": mock_llm_adapter},
        cache_manager=memory_cache
    )
    
    # First execution
    context1 = await executor.execute(inputs={"name": "World"})
    initial_misses = context1.cache_misses
    
    # Second execution (should hit cache)
    context2 = await executor.execute(inputs={"name": "World"})
    
    assert context2.cache_hits > 0
    assert context1.execution_id != context2.execution_id


@pytest.mark.asyncio
async def test_executor_context_management(simple_graph, mock_llm_adapter):
    """Test that context is properly managed."""
    executor = GraphExecutor(
        graph=simple_graph,
        adapters={"llm": mock_llm_adapter}
    )
    
    inputs = {"name": "Alice", "age": 30}
    context = await executor.execute(inputs=inputs)
    
    assert context.vars["name"] == "Alice"
    assert context.vars["age"] == 30
    assert context.graph_id == simple_graph.id
    assert context.end_time is not None


@pytest.mark.asyncio
async def test_executor_trace_events(simple_graph, mock_llm_adapter):
    """Test that trace events are recorded."""
    executor = GraphExecutor(
        graph=simple_graph,
        adapters={"llm": mock_llm_adapter}
    )
    
    context = await executor.execute(inputs={"name": "Test"})
    
    assert len(context.trace) > 0
    # Should have execution_start and node events
    event_types = [e.get("event_type", e.get("status")) for e in context.trace]
    assert len(event_types) > 0


@pytest.mark.asyncio
async def test_executor_conditional_routing(conditional_graph, mock_llm_adapter):
    """Test conditional routing execution."""
    # Setup mock to return data that triggers path_a
    mock_llm_adapter.responses["classifier"] = {"category": "A"}
    mock_llm_adapter.responses["path_a"] = "Path A response"
    
    executor = GraphExecutor(
        graph=conditional_graph,
        adapters={"llm": mock_llm_adapter}
    )
    
    context = await executor.execute(inputs={"input": "test"})
    
    assert "classifier" in context.outputs
    assert "path_a" in context.outputs or "path_b" in context.outputs
