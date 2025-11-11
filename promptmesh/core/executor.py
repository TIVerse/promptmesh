"""Graph execution engine for promptmesh."""

import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime

from promptmesh.models.graph import PromptGraph
from promptmesh.models.node import PromptNode
from promptmesh.models.execution import ExecutionContext
from promptmesh.core.validator import GraphValidator
from promptmesh.core.router import Router
from promptmesh.core.context import ContextManager
from promptmesh.core.exceptions import (
    GraphValidationError,
    NodeExecutionError,
    LoopLimitError,
    TimeoutError,
)


class GraphExecutor:
    """Executes prompt graphs with caching, routing, and error handling.
    
    The executor handles:
    - Graph validation
    - Node execution with timeout
    - Conditional routing
    - Loop detection and limits
    - Cache management
    - Execution tracing
    
    Attributes:
        graph: The prompt graph to execute
        adapters: Dictionary of adapters by node type
        cache: Optional cache manager
        router: Router for conditional logic
        validator: Graph validator
    """
    
    def __init__(
        self,
        graph: PromptGraph,
        adapters: Dict[str, Any],
        cache_manager: Optional[Any] = None
    ):
        """Initialize graph executor.
        
        Args:
            graph: The prompt graph to execute
            adapters: Dictionary mapping node types to adapters
                     e.g., {"llm": OpenAIAdapter(), "embedding": EmbeddingAdapter()}
            cache_manager: Optional cache manager for caching node outputs
        """
        self.graph = graph
        self.adapters = adapters
        self.cache = cache_manager
        self.router = Router()
        self.validator = GraphValidator()
        
        # Build node lookup
        self._nodes: Dict[str, PromptNode] = {node.id: node for node in graph.nodes}
    
    async def execute(self, inputs: Dict[str, Any]) -> ExecutionContext:
        """Execute the graph and return context with results.
        
        Args:
            inputs: Input variables for the graph
            
        Returns:
            ExecutionContext with outputs and trace
            
        Raises:
            GraphValidationError: If graph validation fails
            TimeoutError: If execution exceeds max time
            NodeExecutionError: If a node fails to execute
        """
        # Validate graph
        errors = self.validator.validate(self.graph)
        if errors:
            raise GraphValidationError(errors)
        
        # Initialize context
        context = ExecutionContext(
            graph_id=self.graph.id,
            vars=inputs,
            start_time=datetime.utcnow()
        )
        
        context_mgr = ContextManager(context)
        
        # Add initial trace event
        context_mgr.add_trace_event(
            event_type="execution_start",
            node_id="__graph__",
            status="started",
            inputs=inputs
        )
        
        # Execute with timeout
        try:
            await asyncio.wait_for(
                self._execute_nodes(
                    self.graph.entry_node_ids,
                    context_mgr
                ),
                timeout=self.graph.max_execution_time_seconds
            )
        except asyncio.TimeoutError:
            raise TimeoutError(
                f"Graph execution exceeded timeout of {self.graph.max_execution_time_seconds}s"
            )
        
        # Finalize context
        context_mgr.finalize()
        context_mgr.add_trace_event(
            event_type="execution_complete",
            node_id="__graph__",
            status="completed"
        )
        
        return context
    
    async def _execute_nodes(
        self,
        node_ids: List[str],
        context_mgr: ContextManager
    ) -> None:
        """Execute a list of nodes and route to next nodes.
        
        Args:
            node_ids: List of node IDs to execute
            context_mgr: Context manager
            
        Raises:
            NodeExecutionError: If node execution fails
            LoopLimitError: If loop limit exceeded
        """
        for node_id in node_ids:
            await self._execute_single_node(node_id, context_mgr)
    
    async def _execute_single_node(
        self,
        node_id: str,
        context_mgr: ContextManager
    ) -> None:
        """Execute a single node and route to next nodes.
        
        Args:
            node_id: Node ID to execute
            context_mgr: Context manager
            
        Raises:
            NodeExecutionError: If node execution fails
            LoopLimitError: If loop limit exceeded
        """
        node = self._nodes.get(node_id)
        if not node:
            raise NodeExecutionError(node_id, Exception(f"Node not found: {node_id}"))
        
        # Check loop limit
        loop_count = context_mgr.track_loop(node_id)
        if loop_count > self.graph.max_loop_iterations:
            raise LoopLimitError(node_id, self.graph.max_loop_iterations)
        
        # Add trace event
        context_mgr.add_trace_event(
            event_type="node_start",
            node_id=node_id,
            status="started",
            loop_iteration=loop_count
        )
        
        # Check cache
        cache_key = None
        if self.cache and node.cache_policy.enabled:
            cache_key = self._generate_cache_key(node, context_mgr.context)
            cached_output = await self._get_from_cache(cache_key)
            
            if cached_output is not None:
                context_mgr.update_output(node_id, cached_output)
                context_mgr.increment_cache_hit()
                context_mgr.add_trace_event(
                    event_type="node_complete",
                    node_id=node_id,
                    status="completed",
                    cache_hit=True
                )
                
                # Route to next nodes
                await self._route_to_next(node_id, context_mgr)
                return
        
        # Execute node
        try:
            output = await self._execute_node(node, context_mgr.context)
            context_mgr.update_output(node_id, output)
            context_mgr.increment_cache_miss()
            
            # Store in cache
            if self.cache and node.cache_policy.enabled and cache_key:
                await self._store_in_cache(
                    cache_key,
                    output,
                    node.cache_policy.ttl_seconds
                )
            
            # Add trace event
            context_mgr.add_trace_event(
                event_type="node_complete",
                node_id=node_id,
                status="completed",
                cache_hit=False
            )
            
        except Exception as e:
            context_mgr.add_trace_event(
                event_type="node_error",
                node_id=node_id,
                status="failed",
                error=str(e)
            )
            raise NodeExecutionError(node_id, e)
        
        # Route to next nodes
        await self._route_to_next(node_id, context_mgr)
    
    async def _route_to_next(
        self,
        current_node_id: str,
        context_mgr: ContextManager
    ) -> None:
        """Route to next nodes based on edges.
        
        Args:
            current_node_id: Current node ID
            context_mgr: Context manager
        """
        next_node_ids = await self.router.get_next_nodes(
            current_node_id,
            self.graph.edges,
            context_mgr.context
        )
        
        if next_node_ids:
            context_mgr.add_trace_event(
                event_type="routing",
                node_id=current_node_id,
                status="routed",
                next_nodes=next_node_ids
            )
            await self._execute_nodes(next_node_ids, context_mgr)
    
    async def _execute_node(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> Any:
        """Execute a single node via its adapter.
        
        Args:
            node: The node to execute
            context: Execution context
            
        Returns:
            Node output
            
        Raises:
            Exception: If adapter execution fails
        """
        # Get adapter for node type
        # Note: node.type is already a string due to use_enum_values in Pydantic config
        node_type = node.type if isinstance(node.type, str) else node.type.value
        adapter = self.adapters.get(node_type)
        if not adapter:
            raise Exception(f"No adapter registered for node type: {node_type}")
        
        # Execute with timeout
        try:
            output = await asyncio.wait_for(
                adapter.execute(node, context),
                timeout=node.timeout_seconds
            )
            return output
        except asyncio.TimeoutError:
            raise TimeoutError(
                f"Node '{node.id}' execution exceeded timeout of {node.timeout_seconds}s",
                node_id=node.id,
                timeout_seconds=node.timeout_seconds
            )
    
    def _generate_cache_key(self, node: PromptNode, context: ExecutionContext) -> str:
        """Generate cache key for a node.
        
        Uses the Phase 2 cache key generation function.
        
        Args:
            node: The node
            context: Execution context
            
        Returns:
            Cache key string
        """
        # Import here to avoid circular dependency
        from promptmesh.cache.keys import generate_cache_key
        return generate_cache_key(node, context)
    
    async def _get_from_cache(self, key: str) -> Optional[Any]:
        """Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        if not self.cache:
            return None
        
        try:
            return await self.cache.get(key)
        except Exception:
            # Cache errors should not break execution
            return None
    
    async def _store_in_cache(
        self,
        key: str,
        value: Any,
        ttl: Optional[int]
    ) -> None:
        """Store value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds
        """
        if not self.cache:
            return
        
        try:
            await self.cache.set(key, value, ttl)
        except Exception:
            # Cache errors should not break execution
            pass
