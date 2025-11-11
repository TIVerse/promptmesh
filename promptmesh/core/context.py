"""Execution context management for promptmesh."""

from typing import Any, Dict
from datetime import datetime

from promptmesh.models.execution import ExecutionContext


class ContextManager:
    """Manages execution context state during graph execution.
    
    Handles:
    - Node output storage and retrieval
    - Loop iteration tracking
    - Execution trace events
    - Variable management
    
    Attributes:
        context: The execution context being managed
    """
    
    def __init__(self, context: ExecutionContext):
        """Initialize context manager.
        
        Args:
            context: The execution context to manage
        """
        self.context = context
        self._loop_counts: Dict[str, int] = {}
    
    def update_output(self, node_id: str, output: Any) -> None:
        """Store output from a node execution.
        
        Args:
            node_id: ID of the node
            output: Output value to store
        """
        self.context.outputs[node_id] = output
    
    def get_output(self, node_id: str) -> Any:
        """Retrieve output from a previously executed node.
        
        Args:
            node_id: ID of the node
            
        Returns:
            The node's output value
            
        Raises:
            KeyError: If node has not been executed yet
        """
        if node_id not in self.context.outputs:
            raise KeyError(f"Node '{node_id}' has not been executed yet")
        return self.context.outputs[node_id]
    
    def has_output(self, node_id: str) -> bool:
        """Check if a node has been executed.
        
        Args:
            node_id: ID of the node
            
        Returns:
            True if node has been executed
        """
        return node_id in self.context.outputs
    
    def track_loop(self, node_id: str) -> int:
        """Track loop iterations for a node.
        
        Increments and returns the iteration count for the specified node.
        
        Args:
            node_id: ID of the node in the loop
            
        Returns:
            Current iteration count (1-indexed)
        """
        self._loop_counts[node_id] = self._loop_counts.get(node_id, 0) + 1
        return self._loop_counts[node_id]
    
    def get_loop_count(self, node_id: str) -> int:
        """Get current loop iteration count for a node.
        
        Args:
            node_id: ID of the node
            
        Returns:
            Current iteration count (0 if not in a loop)
        """
        return self._loop_counts.get(node_id, 0)
    
    def reset_loop_count(self, node_id: str) -> None:
        """Reset loop counter for a node.
        
        Args:
            node_id: ID of the node
        """
        self._loop_counts.pop(node_id, None)
    
    def add_trace_event(
        self,
        event_type: str,
        node_id: str,
        status: str,
        **kwargs
    ) -> None:
        """Add an execution trace event.
        
        Args:
            event_type: Type of event (e.g., "node_start", "node_complete")
            node_id: ID of the node
            status: Status of the event
            **kwargs: Additional event data
        """
        event = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "node_id": node_id,
            "status": status,
            **kwargs
        }
        self.context.trace.append(event)
    
    def set_variable(self, key: str, value: Any) -> None:
        """Set a context variable.
        
        Args:
            key: Variable name
            value: Variable value
        """
        self.context.vars[key] = value
    
    def get_variable(self, key: str, default: Any = None) -> Any:
        """Get a context variable.
        
        Args:
            key: Variable name
            default: Default value if key not found
            
        Returns:
            Variable value or default
        """
        return self.context.vars.get(key, default)
    
    def increment_cache_hit(self) -> None:
        """Increment cache hit counter."""
        self.context.cache_hits += 1
    
    def increment_cache_miss(self) -> None:
        """Increment cache miss counter."""
        self.context.cache_misses += 1
    
    def finalize(self) -> None:
        """Finalize execution context.
        
        Sets end_time and performs any cleanup.
        """
        self.context.end_time = datetime.utcnow()
