"""Node models for promptmesh graphs."""

from typing import Optional, Dict, Any, List
from enum import Enum
from pydantic import BaseModel, Field


class NodeType(str, Enum):
    """Types of nodes in a prompt graph."""
    
    LLM = "llm"
    EMBEDDING = "embedding"
    RETRIEVAL = "retrieval"
    TRANSFORM = "transform"


class CachePolicy(BaseModel):
    """Cache configuration for a node.
    
    Attributes:
        enabled: Whether caching is enabled for this node
        ttl_seconds: Time-to-live in seconds (None = no expiration)
        key_includes: Fields to include in cache key generation
    """
    
    enabled: bool = True
    ttl_seconds: Optional[int] = 3600
    key_includes: List[str] = Field(default_factory=lambda: ["inputs", "node_version"])


class PromptNode(BaseModel):
    """A node in a prompt graph.
    
    Represents a single operation (LLM call, embedding, retrieval, transform)
    in the prompt workflow.
    
    Attributes:
        id: Unique identifier (lowercase alphanumeric with underscores)
        type: Type of node operation
        version: Node version for cache invalidation
        prompt_template: Jinja2 template for LLM prompts
        system_prompt: System prompt for LLM
        model: Model identifier (e.g., "gpt-4", "claude-3")
        temperature: Sampling temperature (0.0-2.0)
        max_tokens: Maximum tokens to generate
        timeout_seconds: Execution timeout
        retry_policy: Retry configuration
        cache_policy: Caching configuration
        description: Human-readable description
        tags: Metadata tags
    """
    
    id: str = Field(..., pattern=r'^[a-z0-9_]+$')
    type: NodeType
    version: str = "1.0.0"
    
    # LLM-specific fields
    prompt_template: Optional[str] = None
    system_prompt: Optional[str] = None
    model: Optional[str] = None
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1000, gt=0)
    
    # Embedding-specific fields
    input_field: Optional[str] = None
    
    # Retrieval-specific fields
    collection: Optional[str] = None
    embedding_field: Optional[str] = None
    top_k: Optional[int] = Field(default=5, gt=0)
    
    # Transform-specific fields
    transform_code: Optional[str] = None
    
    # Execution configuration
    timeout_seconds: int = Field(default=30, gt=0)
    retry_policy: Dict[str, Any] = Field(
        default_factory=lambda: {
            "max_attempts": 3,
            "backoff_multiplier": 2
        }
    )
    
    # Caching
    cache_policy: CachePolicy = Field(default_factory=CachePolicy)
    
    # Metadata
    description: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
