"""Graph models for promptmesh."""

from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

from promptmesh.models.node import PromptNode
from promptmesh.models.edge import Edge


class GraphMetadata(BaseModel):
    """Metadata for a prompt graph.
    
    Attributes:
        author: Graph creator
        created_at: Creation timestamp
        version: Graph version
        description: Human-readable description
        tags: Metadata tags
    """
    
    author: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    version: str = "1.0.0"
    description: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class PromptGraph(BaseModel):
    """A complete prompt graph definition.
    
    Represents a directed graph of prompt operations with nodes and edges.
    
    Attributes:
        id: Unique graph identifier
        name: Human-readable name
        metadata: Graph metadata
        nodes: List of nodes in the graph
        edges: List of edges connecting nodes
        entry_node_ids: Starting nodes for execution
        exit_node_ids: Terminal nodes that produce outputs
        max_execution_time_seconds: Global execution timeout
        max_loop_iterations: Maximum iterations for loops
        enable_streaming: Whether streaming is enabled
    """
    
    id: str
    name: str
    metadata: GraphMetadata = Field(default_factory=GraphMetadata)
    
    # Graph structure
    nodes: List[PromptNode]
    edges: List[Edge]
    
    # Entry/exit points
    entry_node_ids: List[str]
    exit_node_ids: List[str]
    
    # Global configuration
    max_execution_time_seconds: int = Field(default=300, gt=0)
    max_loop_iterations: int = Field(default=10, gt=0)
    enable_streaming: bool = True
    
    class Config:
        """Pydantic configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
