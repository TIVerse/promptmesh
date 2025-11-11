"""Tests for high-level Graph API."""

import pytest
from promptmesh import Graph
from promptmesh.models.node import PromptNode, NodeType
from promptmesh.models.edge import Edge
from promptmesh.adapters.llm.mock import MockLLMAdapter


def test_graph_creation():
    """Test creating a new graph."""
    graph = Graph("test_id", "Test Graph")
    
    assert graph.id == "test_id"
    assert graph.name == "Test Graph"
    assert len(graph.nodes) == 0
    assert len(graph.edges) == 0


def test_graph_add_node():
    """Test adding nodes to graph."""
    graph = Graph("test", "Test")
    node = PromptNode(id="node1", type=NodeType.LLM)
    
    graph.add_node(node)
    
    assert "node1" in graph.nodes
    assert graph.nodes["node1"].id == "node1"


def test_graph_fluent_interface():
    """Test fluent interface chaining."""
    graph = (
        Graph("test", "Test")
        .add_node(PromptNode(id="n1", type=NodeType.LLM))
        .add_node(PromptNode(id="n2", type=NodeType.LLM))
        .add_edge(Edge(source_id="n1", target_id="n2"))
        .set_entry_nodes(["n1"])
        .set_exit_nodes(["n2"])
    )
    
    assert len(graph.nodes) == 2
    assert len(graph.edges) == 1
    assert graph.entry_node_ids == ["n1"]
    assert graph.exit_node_ids == ["n2"]


@pytest.mark.asyncio
async def test_graph_run():
    """Test running a graph."""
    graph = Graph("test", "Test")
    graph.add_node(PromptNode(
        id="greeter",
        type=NodeType.LLM,
        prompt_template="Say hello"
    ))
    graph.set_entry_nodes(["greeter"])
    graph.set_exit_nodes(["greeter"])
    
    adapter = MockLLMAdapter({"greeter": "Hello!"})
    
    result = await graph.run(
        inputs={},
        adapters={"llm": adapter}
    )
    
    assert "greeter" in result
    assert result["greeter"] == "Hello!"


@pytest.mark.asyncio
async def test_graph_run_with_context():
    """Test running graph and getting full context."""
    graph = Graph("test", "Test")
    graph.add_node(PromptNode(id="node1", type=NodeType.LLM))
    graph.set_entry_nodes(["node1"])
    graph.set_exit_nodes(["node1"])
    
    adapter = MockLLMAdapter({"node1": "Response"})
    
    context = await graph.run_with_context(
        inputs={"test": "value"},
        adapters={"llm": adapter}
    )
    
    assert context.graph_id == "test"
    assert "node1" in context.outputs
    assert context.vars["test"] == "value"
    assert len(context.trace) > 0


def test_graph_from_model(simple_graph):
    """Test creating Graph from PromptGraph model."""
    graph = Graph.from_model(simple_graph)
    
    assert graph.id == simple_graph.id
    assert graph.name == simple_graph.name
    assert len(graph.nodes) == len(simple_graph.nodes)


def test_graph_to_dict():
    """Test converting graph to dictionary."""
    graph = (
        Graph("test", "Test")
        .add_node(PromptNode(id="n1", type=NodeType.LLM))
        .set_entry_nodes(["n1"])
        .set_exit_nodes(["n1"])
    )
    
    graph_dict = graph.to_dict()
    
    assert isinstance(graph_dict, dict)
    assert graph_dict["id"] == "test"
    assert "nodes" in graph_dict


def test_graph_set_timeouts():
    """Test setting execution timeouts."""
    graph = Graph("test", "Test")
    graph.set_max_execution_time(600)
    graph.set_max_loop_iterations(20)
    
    assert graph.max_execution_time_seconds == 600
    assert graph.max_loop_iterations == 20


def test_graph_repr():
    """Test string representation."""
    graph = (
        Graph("test", "Test")
        .add_node(PromptNode(id="n1", type=NodeType.LLM))
        .add_node(PromptNode(id="n2", type=NodeType.LLM))
    )
    
    repr_str = repr(graph)
    
    assert "test" in repr_str
    assert "nodes=2" in repr_str
