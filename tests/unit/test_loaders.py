"""Tests for graph loaders."""

import pytest
from pathlib import Path
from promptmesh.loaders.yaml_loader import YAMLLoader
from promptmesh.loaders.json_loader import JSONLoader
from promptmesh.loaders.builder import GraphBuilder
from promptmesh.models.edge import ConditionType


def test_yaml_loader_simple(tmp_path):
    """Test loading simple YAML file."""
    yaml_content = """
id: test_graph
name: Test Graph

nodes:
  - id: node1
    type: llm
    prompt_template: "Hello {{name}}"
    model: gpt-4

entry_nodes:
  - node1

exit_nodes:
  - node1
"""
    yaml_file = tmp_path / "test.yaml"
    yaml_file.write_text(yaml_content)
    
    graph = YAMLLoader.load(yaml_file)
    
    assert graph.id == "test_graph"
    assert len(graph.nodes) == 1
    assert graph.nodes[0].id == "node1"


def test_yaml_loader_invalid_file():
    """Test loading non-existent file raises error."""
    with pytest.raises(FileNotFoundError):
        YAMLLoader.load("nonexistent.yaml")


def test_yaml_loader_from_fixtures():
    """Test loading fixtures YAML files."""
    fixtures_path = Path(__file__).parent.parent / "fixtures" / "graphs"
    
    if (fixtures_path / "simple.yaml").exists():
        graph = YAMLLoader.load(fixtures_path / "simple.yaml")
        assert graph.id == "simple_test"
        assert len(graph.nodes) >= 1


def test_graph_builder_fluent_api():
    """Test fluent builder API."""
    graph = (
        GraphBuilder("test")
        .add_llm_node("node1", prompt="Hello")
        .add_llm_node("node2", prompt="World")
        .add_edge("node1", "node2")
        .set_entry("node1")
        .set_exit("node2")
        .build()
    )
    
    assert graph.id == "test"
    assert len(graph.nodes) == 2
    assert len(graph.edges) == 1


def test_graph_builder_conditional_edge():
    """Test adding conditional edge."""
    graph = (
        GraphBuilder("test")
        .add_llm_node("a", prompt="Test")
        .add_llm_node("b", prompt="Test")
        .add_conditional_edge("a", "b", condition="output.value > 0")
        .set_entry("a")
        .set_exit("b")
        .build()
    )
    
    assert graph.edges[0].condition_type == ConditionType.DSL
    assert graph.edges[0].condition == "output.value > 0"


def test_graph_builder_metadata():
    """Test setting graph metadata."""
    graph = (
        GraphBuilder("test")
        .set_metadata(
            author="Test Author",
            version="1.0.0",
            description="Test graph",
            tags=["test"]
        )
        .add_llm_node("node1", prompt="Test")
        .set_entry("node1")
        .set_exit("node1")
        .build()
    )
    
    assert graph.metadata.author == "Test Author"
    assert graph.metadata.version == "1.0.0"
    assert "test" in graph.metadata.tags


def test_graph_builder_connect():
    """Test connect helper for sequential nodes."""
    graph = (
        GraphBuilder("test")
        .add_llm_node("a", prompt="A")
        .add_llm_node("b", prompt="B")
        .add_llm_node("c", prompt="C")
        .connect("a", "b", "c")
        .set_entry("a")
        .set_exit("c")
        .build()
    )
    
    assert len(graph.edges) == 2
    assert graph.edges[0].source_id == "a"
    assert graph.edges[0].target_id == "b"
    assert graph.edges[1].source_id == "b"
    assert graph.edges[1].target_id == "c"


def test_graph_builder_multiple_exits():
    """Test setting multiple exit nodes."""
    graph = (
        GraphBuilder("test")
        .add_llm_node("a", prompt="A")
        .add_llm_node("b", prompt="B")
        .add_llm_node("c", prompt="C")
        .set_entry("a")
        .set_exits(["b", "c"])
        .build()
    )
    
    assert len(graph.exit_node_ids) == 2
    assert "b" in graph.exit_node_ids
    assert "c" in graph.exit_node_ids


def test_yaml_loader_save(tmp_path):
    """Test saving graph to YAML."""
    graph = (
        GraphBuilder("test")
        .add_llm_node("node1", prompt="Test")
        .set_entry("node1")
        .set_exit("node1")
        .build()
    )
    
    output_path = tmp_path / "output.yaml"
    YAMLLoader.save(graph, output_path)
    
    assert output_path.exists()
    
    # Load it back
    loaded = YAMLLoader.load(output_path)
    assert loaded.id == graph.id
    assert len(loaded.nodes) == len(graph.nodes)
