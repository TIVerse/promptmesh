"""Pytest configuration and fixtures for promptmesh tests."""

import pytest
import asyncio
from typing import Dict, Any
from promptmesh.models.graph import PromptGraph, GraphMetadata
from promptmesh.models.node import PromptNode, NodeType
from promptmesh.models.edge import Edge, ConditionType
from promptmesh.adapters.llm.mock import MockLLMAdapter
from promptmesh.cache.memory import MemoryCache


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_llm_adapter():
    """Provide mock LLM adapter with common responses."""
    return MockLLMAdapter(responses={
        "node1": "Response from node1",
        "node2": "Response from node2",
        "greeter": "Hello, World!",
        "classifier": {"category": "technical", "confidence": 0.95},
        "handler": "Handled successfully",
    })


@pytest.fixture
def memory_cache():
    """Provide in-memory cache for testing."""
    return MemoryCache(max_size_mb=10)


@pytest.fixture
def simple_graph():
    """Simple two-node graph for testing."""
    return PromptGraph(
        id="test_graph",
        name="Test Graph",
        nodes=[
            PromptNode(
                id="node1",
                type=NodeType.LLM,
                prompt_template="Say hello to {{name}}"
            ),
            PromptNode(
                id="node2",
                type=NodeType.LLM,
                prompt_template="Respond to: {{node1}}"
            )
        ],
        edges=[
            Edge(source_id="node1", target_id="node2")
        ],
        entry_node_ids=["node1"],
        exit_node_ids=["node2"]
    )


@pytest.fixture
def conditional_graph():
    """Graph with conditional routing for testing."""
    return PromptGraph(
        id="conditional",
        name="Conditional Graph",
        nodes=[
            PromptNode(id="classifier", type=NodeType.LLM, prompt_template="Classify {{input}}"),
            PromptNode(id="path_a", type=NodeType.LLM, prompt_template="Handle A"),
            PromptNode(id="path_b", type=NodeType.LLM, prompt_template="Handle B")
        ],
        edges=[
            Edge(
                source_id="classifier",
                target_id="path_a",
                condition_type=ConditionType.DSL,
                condition="output.category == 'A'",
                priority=10
            ),
            Edge(
                source_id="classifier",
                target_id="path_b",
                condition_type=ConditionType.DSL,
                condition="output.category == 'B'",
                priority=5
            )
        ],
        entry_node_ids=["classifier"],
        exit_node_ids=["path_a", "path_b"]
    )


@pytest.fixture
def complex_graph():
    """Complex multi-path graph for testing."""
    return PromptGraph(
        id="complex",
        name="Complex Graph",
        metadata=GraphMetadata(
            author="Test Suite",
            version="1.0.0",
            description="Complex test graph"
        ),
        nodes=[
            PromptNode(id="entry", type=NodeType.LLM),
            PromptNode(id="parallel_a", type=NodeType.LLM),
            PromptNode(id="parallel_b", type=NodeType.LLM),
            PromptNode(id="transform", type=NodeType.TRANSFORM),
            PromptNode(id="final", type=NodeType.LLM),
        ],
        edges=[
            Edge(source_id="entry", target_id="parallel_a"),
            Edge(source_id="entry", target_id="parallel_b"),
            Edge(source_id="parallel_a", target_id="transform"),
            Edge(source_id="parallel_b", target_id="transform"),
            Edge(source_id="transform", target_id="final"),
        ],
        entry_node_ids=["entry"],
        exit_node_ids=["final"]
    )


@pytest.fixture
def sample_inputs():
    """Sample input data for tests."""
    return {
        "name": "Test User",
        "input": "Sample input",
        "query": "What is AI?",
        "value": 42
    }
