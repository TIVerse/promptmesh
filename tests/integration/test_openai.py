"""OpenAI integration tests (require API key)."""

import os
import pytest
from promptmesh import GraphBuilder, Graph
from promptmesh.adapters.llm.openai import OpenAIAdapter


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set"
)
@pytest.mark.asyncio
async def test_openai_simple_completion():
    """Test simple OpenAI completion."""
    api_key = os.getenv("OPENAI_API_KEY")
    adapter = OpenAIAdapter(api_key=api_key)
    
    graph = (
        GraphBuilder("openai_test")
        .add_llm_node(
            "chat",
            prompt="Say 'test passed' in exactly two words",
            model="gpt-3.5-turbo",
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
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set"
)
@pytest.mark.asyncio
async def test_openai_with_variables():
    """Test OpenAI with template variables."""
    api_key = os.getenv("OPENAI_API_KEY")
    adapter = OpenAIAdapter(api_key=api_key)
    
    graph = (
        GraphBuilder("openai_vars")
        .add_llm_node(
            "greet",
            prompt="Greet {{name}} in a friendly way (max 10 words)",
            model="gpt-3.5-turbo",
            temperature=0.5
        )
        .set_entry("greet")
        .set_exit("greet")
        .build()
    )
    
    result = await Graph.from_model(graph).run(
        inputs={"name": "Alice"},
        adapters={"llm": adapter}
    )
    
    assert "greet" in result
    # Response should mention Alice
    assert "Alice" in result["greet"] or "alice" in result["greet"].lower()


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set"
)
@pytest.mark.asyncio
@pytest.mark.slow
async def test_openai_streaming():
    """Test OpenAI streaming responses."""
    api_key = os.getenv("OPENAI_API_KEY")
    adapter = OpenAIAdapter(api_key=api_key)
    
    from promptmesh.models.node import PromptNode, NodeType
    from promptmesh.models.execution import ExecutionContext
    
    node = PromptNode(
        id="stream_test",
        type=NodeType.LLM,
        prompt_template="Count from 1 to 3",
        model="gpt-3.5-turbo",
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
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set"
)
@pytest.mark.asyncio
async def test_openai_system_prompt():
    """Test OpenAI with system prompt."""
    api_key = os.getenv("OPENAI_API_KEY")
    adapter = OpenAIAdapter(api_key=api_key)
    
    graph = (
        GraphBuilder("system_prompt_test")
        .add_llm_node(
            "assistant",
            prompt="What is 2+2?",
            system_prompt="You are a helpful math tutor. Always explain your answers.",
            model="gpt-3.5-turbo",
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
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set"
)
@pytest.mark.asyncio
async def test_openai_multi_step():
    """Test multi-step workflow with OpenAI."""
    api_key = os.getenv("OPENAI_API_KEY")
    adapter = OpenAIAdapter(api_key=api_key)
    
    graph = (
        GraphBuilder("multi_step")
        .add_llm_node(
            "step1",
            prompt="Say 'apple'",
            model="gpt-3.5-turbo",
            max_tokens=5
        )
        .add_llm_node(
            "step2",
            prompt="The previous message was: {{step1}}. Confirm by saying 'confirmed'",
            model="gpt-3.5-turbo",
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
