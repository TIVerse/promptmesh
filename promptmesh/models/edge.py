"""Edge models for promptmesh graphs."""

from typing import Optional
from enum import Enum
from uuid import uuid4
from pydantic import BaseModel, Field


class ConditionType(str, Enum):
    """Types of edge conditions for routing.
    
    Attributes:
        ALWAYS: Always traverse this edge (unconditional)
        DSL: Evaluate a DSL expression
        PREDICATE: Execute a Python predicate function
        SEMANTIC: Compare semantic similarity with threshold
    """
    
    ALWAYS = "always"
    DSL = "dsl"
    PREDICATE = "predicate"
    SEMANTIC = "semantic"


class Edge(BaseModel):
    """An edge connecting two nodes in a prompt graph.
    
    Edges define the flow of execution between nodes and can include
    conditions that determine when the edge should be traversed.
    
    Attributes:
        id: Unique edge identifier (auto-generated UUID)
        source_id: ID of the source node
        target_id: ID of the target node
        condition_type: Type of condition for routing
        condition: Condition expression/code (depends on condition_type)
        semantic_threshold: Threshold for semantic routing (0.0-1.0)
        priority: Priority for edge evaluation (higher = first)
        is_fallback: Whether this is a fallback edge
    """
    
    id: str = Field(default_factory=lambda: str(uuid4()))
    source_id: str
    target_id: str
    
    # Condition configuration
    condition_type: ConditionType = ConditionType.ALWAYS
    condition: Optional[str] = None
    
    # Semantic routing
    semantic_threshold: float = Field(default=0.75, ge=0.0, le=1.0)
    
    # Priority and fallback
    priority: int = Field(default=0, ge=0)
    is_fallback: bool = False
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
