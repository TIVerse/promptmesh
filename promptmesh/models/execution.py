"""Execution context models for promptmesh."""

from typing import Dict, Any, List, Optional
from datetime import datetime
from uuid import uuid4
from pydantic import BaseModel, Field


class ExecutionContext(BaseModel):
    """Runtime execution context for a graph.
    
    Maintains state, outputs, and trace information during graph execution.
    
    Attributes:
        execution_id: Unique execution identifier
        graph_id: ID of the graph being executed
        vars: User-provided input variables
        outputs: Node outputs by node ID
        trace: Execution trace events
        start_time: Execution start timestamp
        end_time: Execution end timestamp
        cache_hits: Number of cache hits
        cache_misses: Number of cache misses
    """
    
    execution_id: str = Field(default_factory=lambda: str(uuid4()))
    graph_id: str
    
    # State
    vars: Dict[str, Any] = Field(default_factory=dict)
    outputs: Dict[str, Any] = Field(default_factory=dict)
    
    # Trace
    trace: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Timing
    start_time: datetime = Field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    
    # Cache statistics
    cache_hits: int = 0
    cache_misses: int = 0
    
    class Config:
        """Pydantic configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        arbitrary_types_allowed = True
