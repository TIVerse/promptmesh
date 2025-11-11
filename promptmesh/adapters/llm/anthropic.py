"""Anthropic Claude adapter for promptmesh."""

import json
import asyncio
from typing import Any, AsyncIterator

import httpx
from jinja2 import Template

from promptmesh.adapters.base import BaseAdapter
from promptmesh.models.node import PromptNode
from promptmesh.models.execution import ExecutionContext


class AnthropicAdapter(BaseAdapter):
    """Adapter for Anthropic Claude API.
    
    Supports Claude 3 models (Opus, Sonnet, Haiku) with streaming.
    
    Args:
        api_key: Anthropic API key
        default_model: Default model if not specified in node
        timeout: Request timeout in seconds
        max_retries: Maximum retry attempts
        
    Example:
        >>> import os
        >>> adapter = AnthropicAdapter(api_key=os.getenv("ANTHROPIC_API_KEY"))
        >>> output = await adapter.execute(node, context)
    """
    
    def __init__(
        self,
        api_key: str,
        default_model: str = "claude-3-sonnet-20240229",
        timeout: int = 60,
        max_retries: int = 3
    ):
        """Initialize Anthropic adapter.
        
        Args:
            api_key: Anthropic API key
            default_model: Default model name
            timeout: Request timeout
            max_retries: Max retry attempts
        """
        self.api_key = api_key
        self.default_model = default_model
        self.timeout = timeout
        self.max_retries = max_retries
        self.client = httpx.AsyncClient(
            base_url="https://api.anthropic.com/v1",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            },
            timeout=timeout
        )
    
    async def execute(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> str:
        """Execute LLM node with Anthropic Claude.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Returns:
            Generated text from Claude
            
        Raises:
            httpx.HTTPError: If API request fails
        """
        # Render prompt
        prompt = self._render_template(node.prompt_template, context)
        
        # Build request
        request_data = {
            "model": node.model or self.default_model,
            "max_tokens": node.max_tokens,
            "temperature": node.temperature,
            "messages": [{"role": "user", "content": prompt}]
        }
        
        # Add system prompt if provided
        if node.system_prompt:
            request_data["system"] = node.system_prompt
        
        # Make API call with retries
        response = await self._call_api(request_data)
        
        return response["content"][0]["text"]
    
    async def execute_stream(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> AsyncIterator[str]:
        """Stream tokens from Claude.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Yields:
            Tokens as they're generated
        """
        # Render prompt
        prompt = self._render_template(node.prompt_template, context)
        
        # Build request
        request_data = {
            "model": node.model or self.default_model,
            "max_tokens": node.max_tokens,
            "temperature": node.temperature,
            "messages": [{"role": "user", "content": prompt}],
            "stream": True
        }
        
        if node.system_prompt:
            request_data["system"] = node.system_prompt
        
        # Stream response
        async with self.client.stream(
            "POST",
            "/messages",
            json=request_data
        ) as response:
            response.raise_for_status()
            
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    
                    try:
                        event = json.loads(data)
                        
                        # Handle different event types
                        if event.get("type") == "content_block_delta":
                            delta = event.get("delta", {})
                            if delta.get("type") == "text_delta":
                                yield delta.get("text", "")
                        elif event.get("type") == "message_stop":
                            break
                            
                    except json.JSONDecodeError:
                        continue
    
    async def _call_api(self, request_data: dict) -> dict:
        """Make API call with retries.
        
        Args:
            request_data: API request payload
            
        Returns:
            API response JSON
            
        Raises:
            httpx.HTTPError: If all retries fail
        """
        for attempt in range(self.max_retries):
            try:
                response = await self.client.post(
                    "/messages",
                    json=request_data
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                if attempt == self.max_retries - 1:
                    raise
                # Exponential backoff
                await asyncio.sleep(2 ** attempt)
    
    def _render_template(self, template: str, context: ExecutionContext) -> str:
        """Render Jinja2 template with context variables.
        
        Args:
            template: Jinja2 template string
            context: Execution context
            
        Returns:
            Rendered template
        """
        if not template:
            return ""
        
        tmpl = Template(template)
        return tmpl.render(**context.vars, **context.outputs)
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.client.aclose()
