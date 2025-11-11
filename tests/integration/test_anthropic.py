"""Anthropic integration tests (require API key)."""

import os
import pytest
from promptmesh import GraphBuilder, Graph
from promptmesh.adapters.llm.anthropic import AnthropicAdapter


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("ANTHROPIC_API_KEY"),
    reason="ANTHROPIC_API_KEY not set"
)
@pytest.mark.asyncio
async def test_anthropic_simple_completion():
    """Test simple Anthropic completion."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    adapter = AnthropicAdapter(api_key=api_key)
    
    graph = (
        GraphBuilder("anthropic_test")
        .add_llm_node(
            "chat",
            prompt="Say 'test passed' in exactly two words",
            model="claude-3-haiku-20240307",
            temperature=0.1,
            max_tokens=10
        )
        .set_entry("chat")
        .set_exit("chat")
        .build()
    )
    
    result = await Graph.from_model(graph).run(
        inputs={},
        adapters={"llm": adapter}
    )
    
    assert "chat" in result
    assert len(result["chat"]) > 0
    assert isinstance(result["chat"], str)


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("ANTHROPIC_API_KEY"),
    reason="ANTHROPIC_API_KEY not set"
)
@pytest.mark.asyncio
async def test_anthropic_with_variables():
    """Test Anthropic with template variables."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    adapter = AnthropicAdapter(api_key=api_key)
    
    graph = (
        GraphBuilder("anthropic_vars")
        .add_llm_node(
            "greet",
            prompt="Greet {{name}} in a friendly way (max 10 words)",
            model="claude-3-haiku-20240307",
            temperature=0.5
        )
        .set_entry("greet")
        .set_exit("greet")
        .build()
    )
    
    result = await Graph.from_model(graph).run(
        inputs={"name": "Bob"},
        adapters={"llm": adapter}
    )
    
    assert "greet" in result
    # Response should mention Bob
    assert "Bob" in result["greet"] or "bob" in result["greet"].lower()


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("ANTHROPIC_API_KEY"),
    reason="ANTHROPIC_API_KEY not set"
)
@pytest.mark.asyncio
@pytest.mark.slow
async def test_anthropic_streaming():
    """Test Anthropic streaming responses."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    adapter = AnthropicAdapter(api_key=api_key)
    
    from promptmesh.models.node import PromptNode, NodeType
    from promptmesh.models.execution import ExecutionContext
    
    node = PromptNode(
        id="stream_test",
        type=NodeType.LLM,
        prompt_template="Count from 1 to 3",
        model="claude-3-haiku-20240307",
        max_tokens=20
    )
    
    context = ExecutionContext(graph_id="test")
    
    chunks = []
    async for chunk in adapter.execute_stream(node, context):
        chunks.append(chunk)
    
    assert len(chunks) > 0
    full_response = "".join(chunks)
    assert len(full_response) > 0


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("ANTHROPIC_API_KEY"),
    reason="ANTHROPIC_API_KEY not set"
)
@pytest.mark.asyncio
async def test_anthropic_system_prompt():
    """Test Anthropic with system prompt."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    adapter = AnthropicAdapter(api_key=api_key)
    
    graph = (
        GraphBuilder("system_prompt_test")
        .add_llm_node(
            "assistant",
            prompt="What is 2+2?",
            system_prompt="You are a helpful math tutor.",
            model="claude-3-haiku-20240307",
            max_tokens=50
        )
        .set_entry("assistant")
        .set_exit("assistant")
        .build()
    )
    
    result = await Graph.from_model(graph).run(
        inputs={},
        adapters={"llm": adapter}
    )
    
    assert "assistant" in result
    response = result["assistant"].lower()
    # Should contain the answer
    assert "4" in response or "four" in response


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("ANTHROPIC_API_KEY"),
    reason="ANTHROPIC_API_KEY not set"
)
@pytest.mark.asyncio
async def test_anthropic_multi_step():
    """Test multi-step workflow with Anthropic."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    adapter = AnthropicAdapter(api_key=api_key)
    
    graph = (
        GraphBuilder("multi_step")
        .add_llm_node(
            "step1",
            prompt="Say 'banana'",
            model="claude-3-haiku-20240307",
            max_tokens=5
        )
        .add_llm_node(
            "step2",
            prompt="The previous message was: {{step1}}. Confirm by saying 'confirmed'",
            model="claude-3-haiku-20240307",
            max_tokens=5
        )
        .connect("step1", "step2")
        .set_entry("step1")
        .set_exit("step2")
        .build()
    )
    
    result = await Graph.from_model(graph).run(
        inputs={},
        adapters={"llm": adapter}
    )
    
    assert "step1" in result
    assert "step2" in result
