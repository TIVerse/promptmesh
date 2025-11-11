"""Tests for routing logic."""

import pytest
from promptmesh.core.router import Router
from promptmesh.models.edge import Edge, ConditionType
from promptmesh.models.execution import ExecutionContext


@pytest.mark.asyncio
async def test_router_always_condition():
    """Test ALWAYS condition always evaluates to True."""
    router = Router()
    edge = Edge(
        source_id="a",
        target_id="b",
        condition_type=ConditionType.ALWAYS
    )
    context = ExecutionContext(graph_id="test")
    
    result = await router.evaluate_condition(edge, context)
    assert result is True


@pytest.mark.asyncio
async def test_router_dsl_string_comparison():
    """Test DSL string comparison."""
    router = Router()
    edge = Edge(
        source_id="a",
        target_id="b",
        condition_type=ConditionType.DSL,
        condition="output.category == 'technical'"
    )
    
    context = ExecutionContext(
        graph_id="test",
        outputs={"a": {"category": "technical"}}
    )
    
    result = await router.evaluate_condition(edge, context)
    assert result is True


@pytest.mark.asyncio
async def test_router_dsl_numeric_comparison():
    """Test DSL numeric comparison."""
    router = Router()
    edge = Edge(
        source_id="a",
        target_id="b",
        condition_type=ConditionType.DSL,
        condition="output.score > 0.8"
    )
    
    context = ExecutionContext(
        graph_id="test",
        outputs={"a": {"score": 0.95}}
    )
    
    result = await router.evaluate_condition(edge, context)
    assert result is True


@pytest.mark.asyncio
async def test_router_dsl_false_condition():
    """Test DSL condition that evaluates to False."""
    router = Router()
    edge = Edge(
        source_id="a",
        target_id="b",
        condition_type=ConditionType.DSL,
        condition="output.value < 10"
    )
    
    context = ExecutionContext(
        graph_id="test",
        outputs={"a": {"value": 50}}
    )
    
    result = await router.evaluate_condition(edge, context)
    assert result is False


@pytest.mark.asyncio
async def test_router_get_next_nodes():
    """Test getting next nodes from edges."""
    router = Router()
    
    edges = [
        Edge(
            source_id="classifier",
            target_id="path_a",
            condition_type=ConditionType.DSL,
            condition="output.type == 'A'",
            priority=10
        ),
        Edge(
            source_id="classifier",
            target_id="path_b",
            condition_type=ConditionType.DSL,
            condition="output.type == 'B'",
            priority=5
        ),
    ]
    
    context = ExecutionContext(
        graph_id="test",
        outputs={"classifier": {"type": "A"}}
    )
    
    next_nodes = await router.get_next_nodes("classifier", edges, context)
    
    assert "path_a" in next_nodes
    assert "path_b" not in next_nodes


@pytest.mark.asyncio
async def test_router_priority_ordering():
    """Test that edges are evaluated by priority."""
    router = Router()
    
    edges = [
        Edge(
            source_id="node",
            target_id="low_priority",
            condition_type=ConditionType.ALWAYS,
            priority=1
        ),
        Edge(
            source_id="node",
            target_id="high_priority",
            condition_type=ConditionType.ALWAYS,
            priority=10
        ),
    ]
    
    context = ExecutionContext(graph_id="test")
    
    next_nodes = await router.get_next_nodes("node", edges, context)
    
    # Both should be returned since both conditions are ALWAYS
    assert len(next_nodes) == 2
    assert "high_priority" in next_nodes
    assert "low_priority" in next_nodes
