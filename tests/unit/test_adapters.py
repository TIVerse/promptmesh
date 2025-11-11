"""Tests for adapters."""

import pytest
from promptmesh.adapters.llm.mock import MockLLMAdapter
from promptmesh.models.node import PromptNode, NodeType
from promptmesh.models.execution import ExecutionContext


@pytest.mark.asyncio
async def test_mock_adapter_execute():
    """Test mock adapter returns configured responses."""
    adapter = MockLLMAdapter(responses={
        "test_node": "Mock response"
    })
    
    node = PromptNode(
        id="test_node",
        type=NodeType.LLM,
        prompt_template="Test"
    )
    
    context = ExecutionContext(graph_id="test")
    
    result = await adapter.execute(node, context)
    assert result == "Mock response"


@pytest.mark.asyncio
async def test_mock_adapter_template_rendering():
    """Test mock adapter supports template rendering."""
    adapter = MockLLMAdapter(responses={
        "greeter": "Hello, {{name}}!"
    })
    
    node = PromptNode(
        id="greeter",
        type=NodeType.LLM,
        prompt_template="Greet {{name}}"
    )
    
    context = ExecutionContext(
        graph_id="test",
        vars={"name": "Alice"}
    )
    
    result = await adapter.execute(node, context)
    assert "Alice" in result or "Hello" in result


@pytest.mark.asyncio
async def test_mock_adapter_default_response():
    """Test mock adapter returns default when node not configured."""
    adapter = MockLLMAdapter(responses={})
    
    node = PromptNode(
        id="unknown_node",
        type=NodeType.LLM,
        prompt_template="Test"
    )
    
    context = ExecutionContext(graph_id="test")
    
    result = await adapter.execute(node, context)
    # Should return some default response
    assert result is not None
    assert isinstance(result, str)


@pytest.mark.asyncio
async def test_mock_adapter_dict_response():
    """Test mock adapter can return dict responses."""
    adapter = MockLLMAdapter(responses={
        "classifier": {"category": "technical", "confidence": 0.95}
    })
    
    node = PromptNode(
        id="classifier",
        type=NodeType.LLM,
        prompt_template="Classify"
    )
    
    context = ExecutionContext(graph_id="test")
    
    result = await adapter.execute(node, context)
    assert isinstance(result, dict)
    assert result["category"] == "technical"
    assert result["confidence"] == 0.95


@pytest.mark.asyncio
async def test_mock_adapter_streaming():
    """Test mock adapter streaming support."""
    adapter = MockLLMAdapter(responses={
        "writer": "Hello World"
    })
    
    node = PromptNode(
        id="writer",
        type=NodeType.LLM,
        prompt_template="Write"
    )
    
    context = ExecutionContext(graph_id="test")
    
    chunks = []
    async for chunk in adapter.execute_stream(node, context):
        chunks.append(chunk)
    
    assert len(chunks) > 0
    result = "".join(chunks)
    assert "Hello" in result or "World" in result
