"""Base adapter interface for promptmesh."""

from abc import ABC, abstractmethod
from typing import Any, AsyncIterator

from promptmesh.models.node import PromptNode
from promptmesh.models.execution import ExecutionContext


class BaseAdapter(ABC):
    """Base adapter interface for all external services.
    
    All adapters must implement this interface to be compatible
    with the promptmesh execution engine.
    """
    
    @abstractmethod
    async def execute(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> Any:
        """Execute the node and return output.
        
        Args:
            node: The node to execute
            context: Current execution context
            
        Returns:
            Node output (type depends on node type)
            
        Raises:
            Exception: If execution fails
        """
        pass
    
    async def execute_stream(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> AsyncIterator[str]:
        """Execute with streaming output.
        
        This is optional. If not implemented, will fall back to execute().
        
        Args:
            node: The node to execute
            context: Current execution context
            
        Yields:
            Tokens as they're generated
        """
        # Default implementation: yield full result at once
        result = await self.execute(node, context)
        yield str(result)
