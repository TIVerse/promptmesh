"""OpenAI LLM adapter for promptmesh."""

import json
import asyncio
from typing import Any, AsyncIterator

import httpx
from jinja2 import Template

from promptmesh.adapters.base import BaseAdapter
from promptmesh.models.node import PromptNode
from promptmesh.models.execution import ExecutionContext


class OpenAIAdapter(BaseAdapter):
    """Adapter for OpenAI API (GPT-4, GPT-3.5, GPT-4-turbo).
    
    Supports both standard and streaming completion modes.
    
    Args:
        api_key: OpenAI API key
        base_url: Optional base URL (for proxies/custom endpoints)
        default_model: Default model if not specified in node
        timeout: Request timeout in seconds
        max_retries: Maximum retry attempts
        
    Example:
        >>> import os
        >>> adapter = OpenAIAdapter(api_key=os.getenv("OPENAI_API_KEY"))
        >>> output = await adapter.execute(node, context)
    """
    
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        default_model: str = "gpt-4",
        timeout: int = 60,
        max_retries: int = 3
    ):
        """Initialize OpenAI adapter.
        
        Args:
            api_key: OpenAI API key
            base_url: API base URL
            default_model: Default model name
            timeout: Request timeout
            max_retries: Max retry attempts
        """
        self.api_key = api_key
        self.base_url = base_url
        self.default_model = default_model
        self.timeout = timeout
        self.max_retries = max_retries
        self.client = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=timeout
        )
    
    async def execute(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> str:
        """Execute LLM node with OpenAI.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Returns:
            Generated text from OpenAI
            
        Raises:
            httpx.HTTPError: If API request fails
        """
        # Render prompt template
        prompt = self._render_template(node.prompt_template, context)
        
        # Build messages
        messages = []
        if node.system_prompt:
            messages.append({"role": "system", "content": node.system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Make API call with retries
        response = await self._call_api(
            model=node.model or self.default_model,
            messages=messages,
            temperature=node.temperature,
            max_tokens=node.max_tokens
        )
        
        return response["choices"][0]["message"]["content"]
    
    async def execute_stream(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> AsyncIterator[str]:
        """Stream tokens from OpenAI.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Yields:
            Tokens as they're generated
        """
        # Render prompt
        prompt = self._render_template(node.prompt_template, context)
        
        # Build messages
        messages = []
        if node.system_prompt:
            messages.append({"role": "system", "content": node.system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Stream response
        async with self.client.stream(
            "POST",
            f"{self.base_url}/chat/completions",
            json={
                "model": node.model or self.default_model,
                "messages": messages,
                "temperature": node.temperature,
                "max_tokens": node.max_tokens,
                "stream": True
            }
        ) as response:
            response.raise_for_status()
            
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    
                    try:
                        chunk = json.loads(data)
                        if "choices" in chunk and chunk["choices"]:
                            delta = chunk["choices"][0].get("delta", {})
                            if "content" in delta:
                                yield delta["content"]
                    except json.JSONDecodeError:
                        continue
    
    async def _call_api(self, **kwargs) -> dict:
        """Make API call with retries.
        
        Args:
            **kwargs: API parameters
            
        Returns:
            API response JSON
            
        Raises:
            httpx.HTTPError: If all retries fail
        """
        for attempt in range(self.max_retries):
            try:
                response = await self.client.post(
                    f"{self.base_url}/chat/completions",
                    json=kwargs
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
