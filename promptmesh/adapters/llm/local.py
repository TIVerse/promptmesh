"""Local LLM adapter for promptmesh (Ollama, llama.cpp, etc.)."""

import asyncio
from typing import Any, AsyncIterator, Optional
import httpx
from jinja2 import Template

from promptmesh.adapters.base import BaseAdapter
from promptmesh.models.node import PromptNode
from promptmesh.models.execution import ExecutionContext


class LocalLLMAdapter(BaseAdapter):
    """Adapter for local LLM servers (Ollama, llama.cpp, LM Studio).
    
    Supports local LLM inference via HTTP API.
    
    Args:
        base_url: Local server URL (e.g., "http://localhost:11434")
        default_model: Default model name
        api_type: API type ("ollama", "llama_cpp", "openai_compatible")
        timeout: Request timeout in seconds
        
    Example:
        >>> # Using Ollama
        >>> adapter = LocalLLMAdapter(
        ...     base_url="http://localhost:11434",
        ...     default_model="llama2",
        ...     api_type="ollama"
        ... )
        >>> output = await adapter.execute(node, context)
    """
    
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        default_model: str = "llama2",
        api_type: str = "ollama",
        timeout: int = 120
    ):
        """Initialize local LLM adapter.
        
        Args:
            base_url: Local server base URL
            default_model: Default model name
            api_type: API type ("ollama", "llama_cpp", "openai_compatible")
            timeout: Request timeout
        """
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model
        self.api_type = api_type
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
    
    async def execute(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> str:
        """Execute LLM node with local model.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Returns:
            Generated text
            
        Raises:
            httpx.HTTPError: If API request fails
        """
        prompt = self._render_template(node.prompt_template, context)
        
        if self.api_type == "ollama":
            return await self._execute_ollama(node, prompt)
        elif self.api_type == "llama_cpp":
            return await self._execute_llama_cpp(node, prompt)
        elif self.api_type == "openai_compatible":
            return await self._execute_openai_compatible(node, prompt)
        else:
            raise ValueError(f"Unknown api_type: {self.api_type}")
    
    async def execute_stream(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> AsyncIterator[str]:
        """Stream tokens from local model.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Yields:
            Tokens as they're generated
        """
        prompt = self._render_template(node.prompt_template, context)
        
        if self.api_type == "ollama":
            async for token in self._stream_ollama(node, prompt):
                yield token
        else:
            # Fallback to non-streaming
            result = await self.execute(node, context)
            yield result
    
    async def _execute_ollama(self, node: PromptNode, prompt: str) -> str:
        """Execute with Ollama API.
        
        Args:
            node: The node
            prompt: Rendered prompt
            
        Returns:
            Generated text
        """
        response = await self.client.post(
            f"{self.base_url}/api/generate",
            json={
                "model": node.model or self.default_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": node.temperature,
                    "num_predict": node.max_tokens,
                }
            }
        )
        response.raise_for_status()
        return response.json()["response"]
    
    async def _stream_ollama(
        self,
        node: PromptNode,
        prompt: str
    ) -> AsyncIterator[str]:
        """Stream from Ollama.
        
        Args:
            node: The node
            prompt: Rendered prompt
            
        Yields:
            Tokens
        """
        async with self.client.stream(
            "POST",
            f"{self.base_url}/api/generate",
            json={
                "model": node.model or self.default_model,
                "prompt": prompt,
                "stream": True,
                "options": {
                    "temperature": node.temperature,
                    "num_predict": node.max_tokens,
                }
            }
        ) as response:
            response.raise_for_status()
            
            async for line in response.aiter_lines():
                if line:
                    import json
                    try:
                        data = json.loads(line)
                        if "response" in data:
                            yield data["response"]
                        if data.get("done", False):
                            break
                    except json.JSONDecodeError:
                        continue
    
    async def _execute_llama_cpp(self, node: PromptNode, prompt: str) -> str:
        """Execute with llama.cpp server API.
        
        Args:
            node: The node
            prompt: Rendered prompt
            
        Returns:
            Generated text
        """
        response = await self.client.post(
            f"{self.base_url}/completion",
            json={
                "prompt": prompt,
                "temperature": node.temperature,
                "n_predict": node.max_tokens,
            }
        )
        response.raise_for_status()
        return response.json()["content"]
    
    async def _execute_openai_compatible(
        self,
        node: PromptNode,
        prompt: str
    ) -> str:
        """Execute with OpenAI-compatible API (LM Studio, etc.).
        
        Args:
            node: The node
            prompt: Rendered prompt
            
        Returns:
            Generated text
        """
        messages = [{"role": "user", "content": prompt}]
        if node.system_prompt:
            messages.insert(0, {"role": "system", "content": node.system_prompt})
        
        response = await self.client.post(
            f"{self.base_url}/v1/chat/completions",
            json={
                "model": node.model or self.default_model,
                "messages": messages,
                "temperature": node.temperature,
                "max_tokens": node.max_tokens,
            }
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    
    def _render_template(self, template: str, context: ExecutionContext) -> str:
        """Render Jinja2 template.
        
        Args:
            template: Template string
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
