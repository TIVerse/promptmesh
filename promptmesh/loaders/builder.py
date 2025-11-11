"""Fluent graph builder for promptmesh."""

from typing import Optional, Dict, Any, Callable, List

from promptmesh.models.graph import PromptGraph, GraphMetadata
from promptmesh.models.node import PromptNode, NodeType, CachePolicy
from promptmesh.models.edge import Edge, ConditionType


class GraphBuilder:
    """Fluent API for building graphs programmatically.
    
    Provides a chainable interface for constructing complex graphs
    without verbose Pydantic model instantiation.
    
    Example:
        >>> graph = (
        ...     GraphBuilder("support")
        ...     .add_llm_node("classifier", prompt="Classify: {{query}}")
        ...     .add_llm_node("responder", prompt="Answer: {{query}}")
        ...     .add_edge("classifier", "responder")
        ...     .set_entry("classifier")
        ...     .set_exit("responder")
        ...     .build()
        ... )
    """
    
    def __init__(self, graph_id: str, name: Optional[str] = None):
        """Initialize graph builder.
        
        Args:
            graph_id: Unique graph identifier
            name: Human-readable name (defaults to graph_id)
        """
        self.graph_id = graph_id
        self.graph_name = name or graph_id
        self.nodes: Dict[str, PromptNode] = {}
        self.edges: List[Edge] = []
        self.entry_ids: List[str] = []
        self.exit_ids: List[str] = []
        self.metadata = GraphMetadata()
        self.max_execution_time = 300
        self.max_loops = 10
    
    def set_metadata(
        self,
        author: Optional[str] = None,
        version: str = "1.0.0",
        description: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> "GraphBuilder":
        """Set graph metadata.
        
        Args:
            author: Author name
            version: Version string
            description: Description
            tags: Tags list
            
        Returns:
            Self for method chaining
        """
        self.metadata = GraphMetadata(
            author=author,
            version=version,
            description=description,
            tags=tags or []
        )
        return self
    
    def add_llm_node(
        self,
        node_id: str,
        prompt: str,
        model: str = "gpt-4",
        temperature: float = 0.7,
        max_tokens: int = 1000,
        system_prompt: Optional[str] = None,
        cache_enabled: bool = True,
        cache_ttl: int = 3600,
        **kwargs
    ) -> "GraphBuilder":
        """Add an LLM node.
        
        Args:
            node_id: Unique node identifier
            prompt: Prompt template (Jinja2 format)
            model: Model name
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            system_prompt: System prompt
            cache_enabled: Enable caching
            cache_ttl: Cache TTL in seconds
            **kwargs: Additional node parameters
            
        Returns:
            Self for method chaining
        """
        node = PromptNode(
            id=node_id,
            type=NodeType.LLM,
            prompt_template=prompt,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            system_prompt=system_prompt,
            cache_policy=CachePolicy(
                enabled=cache_enabled,
                ttl_seconds=cache_ttl
            ),
            **kwargs
        )
        self.nodes[node_id] = node
        return self
    
    def add_embedding_node(
        self,
        node_id: str,
        model: str = "text-embedding-3-small",
        input_field: str = "text",
        **kwargs
    ) -> "GraphBuilder":
        """Add an embedding node.
        
        Args:
            node_id: Unique node identifier
            model: Embedding model name
            input_field: Input field name
            **kwargs: Additional node parameters
            
        Returns:
            Self for method chaining
        """
        node = PromptNode(
            id=node_id,
            type=NodeType.EMBEDDING,
            model=model,
            input_field=input_field,
            **kwargs
        )
        self.nodes[node_id] = node
        return self
    
    def add_retrieval_node(
        self,
        node_id: str,
        collection: str,
        embedding_field: str = "embedding",
        top_k: int = 5,
        **kwargs
    ) -> "GraphBuilder":
        """Add a retrieval node.
        
        Args:
            node_id: Unique node identifier
            collection: Collection/index name
            embedding_field: Field containing embeddings
            top_k: Number of results to return
            **kwargs: Additional node parameters
            
        Returns:
            Self for method chaining
        """
        node = PromptNode(
            id=node_id,
            type=NodeType.RETRIEVAL,
            collection=collection,
            embedding_field=embedding_field,
            top_k=top_k,
            **kwargs
        )
        self.nodes[node_id] = node
        return self
    
    def add_transform_node(
        self,
        node_id: str,
        description: Optional[str] = None,
        **kwargs
    ) -> "GraphBuilder":
        """Add a transform node.
        
        Args:
            node_id: Unique node identifier
            description: Description of transformation
            **kwargs: Additional node parameters
            
        Returns:
            Self for method chaining
        """
        node = PromptNode(
            id=node_id,
            type=NodeType.TRANSFORM,
            description=description,
            **kwargs
        )
        self.nodes[node_id] = node
        return self
    
    def add_node(self, node: PromptNode) -> "GraphBuilder":
        """Add a pre-constructed node.
        
        Args:
            node: PromptNode instance
            
        Returns:
            Self for method chaining
        """
        self.nodes[node.id] = node
        return self
    
    def add_edge(
        self,
        source_id: str,
        target_id: str,
        condition: Optional[str] = None,
        condition_type: str = "always",
        priority: int = 0,
        is_fallback: bool = False,
        **kwargs
    ) -> "GraphBuilder":
        """Add an edge between nodes.
        
        Args:
            source_id: Source node ID
            target_id: Target node ID
            condition: Condition expression
            condition_type: Type of condition ("always", "dsl", "predicate", "semantic")
            priority: Edge priority (higher = evaluated first)
            is_fallback: Whether this is a fallback edge
            **kwargs: Additional edge parameters
            
        Returns:
            Self for method chaining
        """
        edge = Edge(
            source_id=source_id,
            target_id=target_id,
            condition_type=ConditionType(condition_type),
            condition=condition,
            priority=priority,
            is_fallback=is_fallback,
            **kwargs
        )
        self.edges.append(edge)
        return self
    
    def add_conditional_edge(
        self,
        source_id: str,
        target_id: str,
        condition: str,
        priority: int = 10,
        **kwargs
    ) -> "GraphBuilder":
        """Add a conditional edge with DSL expression.
        
        Args:
            source_id: Source node ID
            target_id: Target node ID
            condition: DSL condition expression
            priority: Edge priority
            **kwargs: Additional edge parameters
            
        Returns:
            Self for method chaining
        """
        return self.add_edge(
            source_id,
            target_id,
            condition=condition,
            condition_type="dsl",
            priority=priority,
            **kwargs
        )
    
    def connect(self, *node_ids: str) -> "GraphBuilder":
        """Connect multiple nodes in sequence.
        
        Args:
            *node_ids: Node IDs to connect in order
            
        Returns:
            Self for method chaining
            
        Example:
            >>> builder.connect("node1", "node2", "node3")
            # Creates: node1 -> node2 -> node3
        """
        for i in range(len(node_ids) - 1):
            self.add_edge(node_ids[i], node_ids[i + 1])
        return self
    
    def set_entry(self, node_id: str) -> "GraphBuilder":
        """Set single entry node.
        
        Args:
            node_id: Entry node ID
            
        Returns:
            Self for method chaining
        """
        self.entry_ids = [node_id]
        return self
    
    def set_entries(self, node_ids: List[str]) -> "GraphBuilder":
        """Set multiple entry nodes.
        
        Args:
            node_ids: List of entry node IDs
            
        Returns:
            Self for method chaining
        """
        self.entry_ids = node_ids
        return self
    
    def set_exit(self, node_id: str) -> "GraphBuilder":
        """Set single exit node.
        
        Args:
            node_id: Exit node ID
            
        Returns:
            Self for method chaining
        """
        self.exit_ids = [node_id]
        return self
    
    def set_exits(self, node_ids: List[str]) -> "GraphBuilder":
        """Set multiple exit nodes.
        
        Args:
            node_ids: List of exit node IDs
            
        Returns:
            Self for method chaining
        """
        self.exit_ids = node_ids
        return self
    
    def set_timeouts(
        self,
        execution_time: int = 300,
        max_loops: int = 10
    ) -> "GraphBuilder":
        """Set execution timeouts.
        
        Args:
            execution_time: Maximum execution time in seconds
            max_loops: Maximum loop iterations
            
        Returns:
            Self for method chaining
        """
        self.max_execution_time = execution_time
        self.max_loops = max_loops
        return self
    
    def build(self) -> PromptGraph:
        """Build and return the PromptGraph.
        
        Returns:
            Constructed PromptGraph instance
        """
        return PromptGraph(
            id=self.graph_id,
            name=self.graph_name,
            metadata=self.metadata,
            nodes=list(self.nodes.values()),
            edges=self.edges,
            entry_node_ids=self.entry_ids,
            exit_node_ids=self.exit_ids,
            max_execution_time_seconds=self.max_execution_time,
            max_loop_iterations=self.max_loops
        )
