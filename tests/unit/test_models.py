"""Tests for Pydantic models."""

import pytest
from pydantic import ValidationError
from promptmesh.models.node import PromptNode, NodeType, CachePolicy
from promptmesh.models.edge import Edge, ConditionType
from promptmesh.models.graph import PromptGraph, GraphMetadata
from promptmesh.models.execution import ExecutionContext


def test_prompt_node_valid():
    """Test valid PromptNode creation."""
    node = PromptNode(
        id="test_node",
        type=NodeType.LLM,
        prompt_template="Hello {{name}}"
    )
    assert node.id == "test_node"
    assert node.type == NodeType.LLM
    assert node.temperature == 0.7  # default


def test_prompt_node_invalid_id():
    """Test invalid node ID raises error."""
    with pytest.raises(ValidationError):
        PromptNode(
            id="Invalid ID!",  # spaces not allowed
            type=NodeType.LLM
        )


def test_prompt_node_temperature_range():
    """Test temperature validation."""
    with pytest.raises(ValidationError):
        PromptNode(
            id="test",
            type=NodeType.LLM,
            temperature=3.0  # too high
        )


def test_cache_policy_defaults():
    """Test CachePolicy default values."""
    policy = CachePolicy()
    assert policy.enabled is True
    assert policy.ttl_seconds == 3600
    assert "inputs" in policy.key_includes


def test_edge_valid():
    """Test valid Edge creation."""
    edge = Edge(
        source_id="node1",
        target_id="node2",
        condition_type=ConditionType.DSL,
        condition="output.value > 0"
    )
    assert edge.source_id == "node1"
    assert edge.condition_type == ConditionType.DSL
    assert edge.priority == 0  # default


def test_edge_always_condition():
    """Test ALWAYS condition edge."""
    edge = Edge(source_id="a", target_id="b")
    assert edge.condition_type == ConditionType.ALWAYS
    assert edge.condition is None


def test_prompt_graph_valid(simple_graph):
    """Test valid PromptGraph creation."""
    assert simple_graph.id == "test_graph"
    assert len(simple_graph.nodes) == 2
    assert len(simple_graph.edges) == 1
    assert "node1" in simple_graph.entry_node_ids


def test_graph_metadata():
    """Test GraphMetadata."""
    metadata = GraphMetadata(
        author="Test Author",
        version="2.0.0",
        description="Test graph",
        tags=["test", "example"]
    )
    assert metadata.author == "Test Author"
    assert metadata.version == "2.0.0"
    assert "test" in metadata.tags


def test_execution_context():
    """Test ExecutionContext creation."""
    context = ExecutionContext(graph_id="test")
    assert context.graph_id == "test"
    assert isinstance(context.vars, dict)
    assert isinstance(context.outputs, dict)
    assert context.cache_hits == 0
    assert context.cache_misses == 0


def test_node_type_enum():
    """Test NodeType enum values."""
    assert NodeType.LLM.value == "llm"
    assert NodeType.EMBEDDING.value == "embedding"
    assert NodeType.RETRIEVAL.value == "retrieval"
    assert NodeType.TRANSFORM.value == "transform"


def test_condition_type_enum():
    """Test ConditionType enum values."""
    assert ConditionType.ALWAYS.value == "always"
    assert ConditionType.DSL.value == "dsl"
    assert ConditionType.PREDICATE.value == "predicate"
    assert ConditionType.SEMANTIC.value == "semantic"
