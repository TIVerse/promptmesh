"""Mock LLM adapter for testing."""

import asyncio
from typing import Dict, AsyncIterator

from promptmesh.adapters.base import BaseAdapter
from promptmesh.models.node import PromptNode
from promptmesh.models.execution import ExecutionContext


class MockLLMAdapter(BaseAdapter):
    """Mock adapter for testing without real LLM calls.
    
    Returns predefined responses or generates simple mock responses.
    
    Args:
        responses: Dictionary mapping node IDs to responses
        delay_seconds: Simulated delay for each response
        
    Example:
        >>> adapter = MockLLMAdapter(responses={
        ...     "node1": "Mock response 1",
        ...     "node2": "Mock response 2"
        ... })
        >>> output = await adapter.execute(node, context)
    """
    
    def __init__(
        self,
        responses: Dict[str, str] = None,
        delay_seconds: float = 0.1
    ):
        """Initialize mock adapter.
        
        Args:
            responses: Predefined responses by node ID
            delay_seconds: Simulated API delay
        """
        self.responses = responses or {}
        self.delay_seconds = delay_seconds
    
    async def execute(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> str:
        """Execute node with mock response.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Returns:
            Mock response string
        """
        # Simulate API delay
        await asyncio.sleep(self.delay_seconds)
        
        # Return predefined response or generate one
        if node.id in self.responses:
            return self.responses[node.id]
        
        # Generate mock response from template
        if node.prompt_template:
            return f"Mock response for '{node.id}': Processed template '{node.prompt_template[:50]}...'"
        
        return f"Mock response from node '{node.id}'"
    
    async def execute_stream(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> AsyncIterator[str]:
        """Stream mock response token by token.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Yields:
            Individual tokens/words
        """
        response = await self.execute(node, context)
        
        # Stream word by word
        words = response.split()
        for i, word in enumerate(words):
            await asyncio.sleep(self.delay_seconds / len(words))
            if i < len(words) - 1:
                yield word + " "
            else:
                yield word
