"""High-level Graph API for promptmesh."""

from typing import Dict, Any, List, Optional
from pathlib import Path

from promptmesh.models.node import PromptNode
from promptmesh.models.edge import Edge
from promptmesh.models.graph import PromptGraph, GraphMetadata
from promptmesh.core.executor import GraphExecutor


class Graph:
    """Main graph class for building prompt workflows.
    
    Provides a fluent API for building and executing prompt graphs.
    
    Example:
        >>> graph = Graph(id="my_graph", name="My Workflow")
        >>> graph.add_node(PromptNode(id="node1", type="llm"))
        >>> graph.add_edge(Edge(source_id="node1", target_id="node2"))
        >>> graph.set_entry_nodes(["node1"])
        >>> result = await graph.run({"input": "test"}, adapters={...})
    """
    
    def __init__(self, id: str, name: str, metadata: Optional[GraphMetadata] = None):
        """Initialize a new graph.
        
        Args:
            id: Unique graph identifier
            name: Human-readable name
            metadata: Optional graph metadata
        """
        self.id = id
        self.name = name
        self.metadata = metadata or GraphMetadata()
        self.nodes: Dict[str, PromptNode] = {}
        self.edges: List[Edge] = []
        self.entry_node_ids: List[str] = []
        self.exit_node_ids: List[str] = []
        self.max_execution_time_seconds: int = 300
        self.max_loop_iterations: int = 10
        self.enable_streaming: bool = True
    
    def add_node(self, node: PromptNode) -> "Graph":
        """Add a node to the graph.
        
        Args:
            node: The node to add
            
        Returns:
            Self for method chaining
        """
        self.nodes[node.id] = node
        return self
    
    def add_nodes(self, nodes: List[PromptNode]) -> "Graph":
        """Add multiple nodes to the graph.
        
        Args:
            nodes: List of nodes to add
            
        Returns:
            Self for method chaining
        """
        for node in nodes:
            self.nodes[node.id] = node
        return self
    
    def add_edge(self, edge: Edge) -> "Graph":
        """Add an edge to the graph.
        
        Args:
            edge: The edge to add
            
        Returns:
            Self for method chaining
        """
        self.edges.append(edge)
        return self
    
    def add_edges(self, edges: List[Edge]) -> "Graph":
        """Add multiple edges to the graph.
        
        Args:
            edges: List of edges to add
            
        Returns:
            Self for method chaining
        """
        self.edges.extend(edges)
        return self
    
    def set_entry_nodes(self, node_ids: List[str]) -> "Graph":
        """Set the entry nodes for the graph.
        
        Args:
            node_ids: List of entry node IDs
            
        Returns:
            Self for method chaining
        """
        self.entry_node_ids = node_ids
        return self
    
    def set_exit_nodes(self, node_ids: List[str]) -> "Graph":
        """Set the exit nodes for the graph.
        
        Args:
            node_ids: List of exit node IDs
            
        Returns:
            Self for method chaining
        """
        self.exit_node_ids = node_ids
        return self
    
    def set_max_execution_time(self, seconds: int) -> "Graph":
        """Set maximum execution time.
        
        Args:
            seconds: Maximum execution time in seconds
            
        Returns:
            Self for method chaining
        """
        self.max_execution_time_seconds = seconds
        return self
    
    def set_max_loop_iterations(self, iterations: int) -> "Graph":
        """Set maximum loop iterations.
        
        Args:
            iterations: Maximum loop iterations
            
        Returns:
            Self for method chaining
        """
        self.max_loop_iterations = iterations
        return self
    
    async def run(
        self,
        inputs: Dict[str, Any],
        adapters: Dict[str, Any],
        cache_manager: Optional[Any] = None
    ) -> Dict[str, Any]:
        """Execute the graph asynchronously.
        
        Args:
            inputs: Input variables for the graph
            adapters: Dictionary of adapters by node type
            cache_manager: Optional cache manager
            
        Returns:
            Dictionary of outputs by node ID
            
        Raises:
            GraphValidationError: If graph validation fails
            NodeExecutionError: If a node fails
        """
        executor = GraphExecutor(
            self._to_model(),
            adapters,
            cache_manager
        )
        context = await executor.execute(inputs)
        return context.outputs
    
    async def run_with_context(
        self,
        inputs: Dict[str, Any],
        adapters: Dict[str, Any],
        cache_manager: Optional[Any] = None
    ):
        """Execute the graph and return full execution context.
        
        Args:
            inputs: Input variables for the graph
            adapters: Dictionary of adapters by node type
            cache_manager: Optional cache manager
            
        Returns:
            ExecutionContext with outputs, trace, and metadata
        """
        executor = GraphExecutor(
            self._to_model(),
            adapters,
            cache_manager
        )
        return await executor.execute(inputs)
    
    def _to_model(self) -> PromptGraph:
        """Convert to Pydantic model.
        
        Returns:
            PromptGraph model
        """
        return PromptGraph(
            id=self.id,
            name=self.name,
            metadata=self.metadata,
            nodes=list(self.nodes.values()),
            edges=self.edges,
            entry_node_ids=self.entry_node_ids,
            exit_node_ids=self.exit_node_ids,
            max_execution_time_seconds=self.max_execution_time_seconds,
            max_loop_iterations=self.max_loop_iterations,
            enable_streaming=self.enable_streaming
        )
    
    @classmethod
    def from_model(cls, model: PromptGraph) -> "Graph":
        """Create Graph from PromptGraph model.
        
        Args:
            model: PromptGraph model
            
        Returns:
            Graph instance
        """
        graph = cls(
            id=model.id,
            name=model.name,
            metadata=model.metadata
        )
        
        for node in model.nodes:
            graph.add_node(node)
        
        graph.edges = model.edges
        graph.entry_node_ids = model.entry_node_ids
        graph.exit_node_ids = model.exit_node_ids
        graph.max_execution_time_seconds = model.max_execution_time_seconds
        graph.max_loop_iterations = model.max_loop_iterations
        graph.enable_streaming = model.enable_streaming
        
        return graph
    
    @classmethod
    def from_yaml(cls, path: str) -> "Graph":
        """Load graph from YAML file.
        
        Note: This is a placeholder for Phase 1.
        Full implementation in Phase 3.
        
        Args:
            path: Path to YAML file
            
        Returns:
            Graph instance
            
        Raises:
            NotImplementedError: YAML loading not yet implemented
        """
        raise NotImplementedError(
            "YAML loading will be implemented in Phase 3. "
            "Use programmatic graph building for now."
        )
    
    @classmethod
    def from_json(cls, path: str) -> "Graph":
        """Load graph from JSON file.
        
        Note: This is a placeholder for Phase 1.
        Full implementation in Phase 3.
        
        Args:
            path: Path to JSON file
            
        Returns:
            Graph instance
            
        Raises:
            NotImplementedError: JSON loading not yet implemented
        """
        raise NotImplementedError(
            "JSON loading will be implemented in Phase 3. "
            "Use programmatic graph building for now."
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert graph to dictionary.
        
        Returns:
            Dictionary representation
        """
        return self._to_model().model_dump()
    
    def __repr__(self) -> str:
        """String representation.
        
        Returns:
            String representation
        """
        return (
            f"Graph(id='{self.id}', name='{self.name}', "
            f"nodes={len(self.nodes)}, edges={len(self.edges)})"
        )
