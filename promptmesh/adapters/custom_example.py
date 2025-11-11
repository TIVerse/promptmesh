"""Example custom adapters demonstrating extensibility."""

import asyncio
import random
from typing import Any, AsyncIterator, Dict, List, Callable

from promptmesh.adapters.base import BaseAdapter
from promptmesh.models.node import PromptNode
from promptmesh.models.execution import ExecutionContext


class RuleBasedAdapter(BaseAdapter):
    """Custom adapter that uses rule-based logic instead of LLMs.
    
    Useful for deterministic responses, business logic, or routing decisions.
    
    Args:
        rules: Dictionary mapping patterns to responses or functions
        default_response: Response when no rule matches
        
    Example:
        >>> rules = {
        ...     "price": lambda ctx: f"Price is ${ctx.vars['price']}",
        ...     "status": "Order is processing",
        ... }
        >>> adapter = RuleBasedAdapter(rules=rules)
        >>> output = await adapter.execute(node, context)
    """
    
    def __init__(
        self,
        rules: Dict[str, Any],
        default_response: str = "No matching rule found"
    ):
        """Initialize rule-based adapter.
        
        Args:
            rules: Pattern to response/function mapping
            default_response: Default response
        """
        self.rules = rules
        self.default_response = default_response
    
    async def execute(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> str:
        """Execute using rule-based logic.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Returns:
            Response based on rules
        """
        # Extract key from prompt or node ID
        key = node.id
        if node.prompt_template:
            # Simple keyword extraction
            for rule_key in self.rules.keys():
                if rule_key in node.prompt_template.lower():
                    key = rule_key
                    break
        
        # Get response
        if key in self.rules:
            response = self.rules[key]
            
            # If callable, execute it
            if callable(response):
                return response(context)
            else:
                return str(response)
        
        return self.default_response


class DatabaseAdapter(BaseAdapter):
    """Custom adapter that queries a database.
    
    Useful for retrieving structured data, user information, or analytics.
    
    Args:
        query_func: Async function that executes queries
        
    Example:
        >>> async def query_db(query, params):
        ...     # Your database logic
        ...     return results
        >>> adapter = DatabaseAdapter(query_func=query_db)
        >>> output = await adapter.execute(node, context)
    """
    
    def __init__(self, query_func: Callable):
        """Initialize database adapter.
        
        Args:
            query_func: Async function for database queries
        """
        self.query_func = query_func
    
    async def execute(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> Any:
        """Execute database query.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Returns:
            Query results
        """
        # Extract query parameters from context
        query = node.prompt_template or ""
        params = context.vars
        
        # Execute query
        results = await self.query_func(query, params)
        
        return results


class TransformAdapter(BaseAdapter):
    """Custom adapter for data transformations.
    
    Useful for data processing, formatting, validation, etc.
    
    Args:
        transform_func: Function to transform data
        
    Example:
        >>> def uppercase_transform(data):
        ...     return data.upper()
        >>> adapter = TransformAdapter(transform_func=uppercase_transform)
        >>> output = await adapter.execute(node, context)
    """
    
    def __init__(self, transform_func: Callable):
        """Initialize transform adapter.
        
        Args:
            transform_func: Transformation function
        """
        self.transform_func = transform_func
    
    async def execute(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> Any:
        """Execute transformation.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Returns:
            Transformed data
        """
        # Get input data
        input_data = context.vars
        
        # Apply transformation
        if asyncio.iscoroutinefunction(self.transform_func):
            result = await self.transform_func(input_data)
        else:
            result = self.transform_func(input_data)
        
        return result


class ChainAdapter(BaseAdapter):
    """Custom adapter that chains multiple adapters.
    
    Useful for complex processing pipelines.
    
    Args:
        adapters: List of adapters to chain
        
    Example:
        >>> chain = ChainAdapter(adapters=[
        ...     validator_adapter,
        ...     processor_adapter,
        ...     formatter_adapter
        ... ])
        >>> output = await chain.execute(node, context)
    """
    
    def __init__(self, adapters: List[BaseAdapter]):
        """Initialize chain adapter.
        
        Args:
            adapters: List of adapters to execute in sequence
        """
        self.adapters = adapters
    
    async def execute(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> Any:
        """Execute adapter chain.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Returns:
            Final result after all adapters
        """
        result = None
        
        for adapter in self.adapters:
            # Store previous result in context
            if result is not None:
                context.outputs[f"{node.id}_step_{self.adapters.index(adapter)}"] = result
            
            # Execute adapter
            result = await adapter.execute(node, context)
        
        return result


class SimulatedDelayAdapter(BaseAdapter):
    """Custom adapter that simulates processing time.
    
    Useful for testing, demonstrations, or rate limiting.
    
    Args:
        min_delay: Minimum delay in seconds
        max_delay: Maximum delay in seconds
        response_template: Response template
        
    Example:
        >>> adapter = SimulatedDelayAdapter(
        ...     min_delay=0.5,
        ...     max_delay=2.0,
        ...     response_template="Processed after {delay:.2f}s"
        ... )
        >>> output = await adapter.execute(node, context)
    """
    
    def __init__(
        self,
        min_delay: float = 0.5,
        max_delay: float = 2.0,
        response_template: str = "Processing complete"
    ):
        """Initialize simulated delay adapter.
        
        Args:
            min_delay: Minimum delay
            max_delay: Maximum delay
            response_template: Response template
        """
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.response_template = response_template
    
    async def execute(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> str:
        """Execute with simulated delay.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Returns:
            Response after delay
        """
        # Random delay
        delay = random.uniform(self.min_delay, self.max_delay)
        await asyncio.sleep(delay)
        
        # Format response
        if "{delay" in self.response_template:
            return self.response_template.format(delay=delay)
        else:
            return self.response_template
