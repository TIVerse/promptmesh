"""Custom exceptions for promptmesh."""


class PromptMeshError(Exception):
    """Base exception for all promptmesh errors."""
    pass


class GraphValidationError(PromptMeshError):
    """Raised when graph validation fails.
    
    This includes issues like:
    - Duplicate node IDs
    - Missing nodes referenced in edges
    - Cycles in the graph (not a DAG)
    - Invalid entry/exit nodes
    """
    
    def __init__(self, errors: list):
        """Initialize with list of validation errors.
        
        Args:
            errors: List of validation error messages
        """
        self.errors = errors
        message = f"Graph validation failed with {len(errors)} error(s):\n" + "\n".join(f"  - {e}" for e in errors)
        super().__init__(message)


class NodeExecutionError(PromptMeshError):
    """Raised when a node fails to execute.
    
    Attributes:
        node_id: ID of the node that failed
        original_error: The underlying exception
    """
    
    def __init__(self, node_id: str, original_error: Exception):
        """Initialize with node ID and original error.
        
        Args:
            node_id: ID of the failed node
            original_error: The exception that caused the failure
        """
        self.node_id = node_id
        self.original_error = original_error
        message = f"Node '{node_id}' execution failed: {str(original_error)}"
        super().__init__(message)


class RoutingError(PromptMeshError):
    """Raised when routing logic fails.
    
    This includes:
    - Invalid condition expressions
    - Predicate evaluation errors
    - No valid outgoing edges
    """
    pass


class LoopLimitError(PromptMeshError):
    """Raised when maximum loop iterations are exceeded.
    
    Attributes:
        node_id: ID of the node in the loop
        max_iterations: Maximum allowed iterations
    """
    
    def __init__(self, node_id: str, max_iterations: int):
        """Initialize with node ID and iteration limit.
        
        Args:
            node_id: ID of the node in the loop
            max_iterations: Maximum allowed iterations
        """
        self.node_id = node_id
        self.max_iterations = max_iterations
        message = f"Node '{node_id}' exceeded maximum loop iterations ({max_iterations})"
        super().__init__(message)


class TimeoutError(PromptMeshError):
    """Raised when execution exceeds timeout.
    
    Attributes:
        node_id: ID of the node that timed out (if applicable)
        timeout_seconds: The timeout duration
    """
    
    def __init__(self, message: str, node_id: str = None, timeout_seconds: int = None):
        """Initialize with timeout details.
        
        Args:
            message: Error message
            node_id: Optional node ID
            timeout_seconds: Optional timeout duration
        """
        self.node_id = node_id
        self.timeout_seconds = timeout_seconds
        super().__init__(message)
