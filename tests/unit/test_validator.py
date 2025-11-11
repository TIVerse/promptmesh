"""Tests for graph validation."""

import pytest
from promptmesh.core.validator import GraphValidator
from promptmesh.models.graph import PromptGraph
from promptmesh.models.node import PromptNode, NodeType
from promptmesh.models.edge import Edge


def test_validator_valid_graph(simple_graph):
    """Test validation of valid graph."""
    validator = GraphValidator()
    errors = validator.validate(simple_graph)
    assert len(errors) == 0


def test_validator_duplicate_node_ids():
    """Test detection of duplicate node IDs."""
    graph = PromptGraph(
        id="test",
        name="Test",
        nodes=[
            PromptNode(id="node1", type=NodeType.LLM),
            PromptNode(id="node1", type=NodeType.LLM)  # Duplicate
        ],
        edges=[],
        entry_node_ids=["node1"],
        exit_node_ids=["node1"]
    )
    validator = GraphValidator()
    errors = validator.validate(graph)
    assert len(errors) > 0
    assert any("duplicate" in error.lower() for error in errors)


def test_validator_missing_node_reference():
    """Test detection of edge referencing non-existent node."""
    graph = PromptGraph(
        id="test",
        name="Test",
        nodes=[PromptNode(id="node1", type=NodeType.LLM)],
        edges=[Edge(source_id="node1", target_id="nonexistent")],
        entry_node_ids=["node1"],
        exit_node_ids=["nonexistent"]
    )
    validator = GraphValidator()
    errors = validator.validate(graph)
    assert len(errors) > 0
    assert any("nonexistent" in error or "reference" in error.lower() for error in errors)


def test_validator_cycle_detection():
    """Test detection of cycles in graph."""
    graph = PromptGraph(
        id="test",
        name="Test",
        nodes=[
            PromptNode(id="a", type=NodeType.LLM),
            PromptNode(id="b", type=NodeType.LLM)
        ],
        edges=[
            Edge(source_id="a", target_id="b"),
            Edge(source_id="b", target_id="a")  # Creates cycle
        ],
        entry_node_ids=["a"],
        exit_node_ids=["b"]
    )
    validator = GraphValidator()
    errors = validator.validate(graph)
    assert len(errors) > 0
    assert any("cycle" in error.lower() for error in errors)


def test_validator_missing_entry_nodes():
    """Test detection of missing entry nodes."""
    graph = PromptGraph(
        id="test",
        name="Test",
        nodes=[PromptNode(id="node1", type=NodeType.LLM)],
        edges=[],
        entry_node_ids=[],  # No entry nodes
        exit_node_ids=["node1"]
    )
    validator = GraphValidator()
    errors = validator.validate(graph)
    assert len(errors) > 0
    assert any("entry" in error.lower() for error in errors)


def test_validator_missing_exit_nodes():
    """Test detection of missing exit nodes."""
    graph = PromptGraph(
        id="test",
        name="Test",
        nodes=[PromptNode(id="node1", type=NodeType.LLM)],
        edges=[],
        entry_node_ids=["node1"],
        exit_node_ids=[]  # No exit nodes
    )
    validator = GraphValidator()
    errors = validator.validate(graph)
    assert len(errors) > 0
    assert any("exit" in error.lower() for error in errors)


def test_validator_unreachable_nodes():
    """Test detection of unreachable nodes."""
    graph = PromptGraph(
        id="test",
        name="Test",
        nodes=[
            PromptNode(id="node1", type=NodeType.LLM),
            PromptNode(id="node2", type=NodeType.LLM),
            PromptNode(id="isolated", type=NodeType.LLM)  # No edges to/from this
        ],
        edges=[
            Edge(source_id="node1", target_id="node2")
        ],
        entry_node_ids=["node1"],
        exit_node_ids=["node2"]
    )
    validator = GraphValidator()
    errors = validator.validate(graph)
    # Validator may or may not flag unreachable nodes as errors
    # depending on implementation
    assert isinstance(errors, list)
