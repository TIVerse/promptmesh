"""promptmesh: Composable prompt graphs for Python.

A Python library for building composable prompt graphs with:
- Async-first execution engine
- Conditional routing (DSL, predicates, semantic similarity)
- Multi-layer caching (in-memory + Redis)
- Multiple LLM providers (OpenAI, Anthropic, local models)
- YAML/JSON graph loading
- Visualization tools
- Full type safety with Pydantic

Example:
    >>> from promptmesh import Graph, PromptNode, Edge, NodeType
    >>> 
    >>> graph = Graph(id="hello", name="Hello World")
    >>> graph.add_node(PromptNode(
    ...     id="greeter",
    ...     type=NodeType.LLM,
    ...     prompt_template="Say hello to {{name}}"
    ... ))
    >>> graph.set_entry_nodes(["greeter"])
    >>> graph.set_exit_nodes(["greeter"])
    >>> 
    >>> # Execute with adapters
    >>> result = await graph.run(
    ...     inputs={"name": "World"},
    ...     adapters={"llm": my_adapter}
    ... )
"""

from promptmesh.__version__ import __version__, __author__, __license__

# Core API
from promptmesh.core.graph import Graph
from promptmesh.core.executor import GraphExecutor

# Models
from promptmesh.models.node import PromptNode, NodeType, CachePolicy
from promptmesh.models.edge import Edge, ConditionType
from promptmesh.models.graph import PromptGraph, GraphMetadata
from promptmesh.models.execution import ExecutionContext

# Exceptions
from promptmesh.core.exceptions import (
    PromptMeshError,
    GraphValidationError,
    NodeExecutionError,
    RoutingError,
    LoopLimitError,
    TimeoutError,
)

# Adapters (Phase 2)
from promptmesh.adapters.base import BaseAdapter
from promptmesh.adapters.llm.mock import MockLLMAdapter
from promptmesh.adapters.llm.openai import OpenAIAdapter
from promptmesh.adapters.llm.anthropic import AnthropicAdapter

# Cache (Phase 2)
from promptmesh.cache.manager import CacheManager
from promptmesh.cache.memory import MemoryCache
from promptmesh.cache.keys import generate_cache_key

# Loaders (Phase 3)
from promptmesh.loaders.yaml_loader import YAMLLoader
from promptmesh.loaders.json_loader import JSONLoader
from promptmesh.loaders.builder import GraphBuilder

# Visualization (Phase 3)
from promptmesh.visualization.mermaid import render_mermaid
from promptmesh.visualization.trace_viewer import format_trace, export_trace_json

__all__ = [
    # Version
    "__version__",
    "__author__",
    "__license__",
    
    # Core API
    "Graph",
    "GraphExecutor",
    
    # Models
    "PromptNode",
    "NodeType",
    "CachePolicy",
    "Edge",
    "ConditionType",
    "PromptGraph",
    "GraphMetadata",
    "ExecutionContext",
    
    # Exceptions
    "PromptMeshError",
    "GraphValidationError",
    "NodeExecutionError",
    "RoutingError",
    "LoopLimitError",
    "TimeoutError",
    
    # Adapters
    "BaseAdapter",
    "MockLLMAdapter",
    "OpenAIAdapter",
    "AnthropicAdapter",
    
    # Cache
    "CacheManager",
    "MemoryCache",
    "generate_cache_key",
    
    # Loaders
    "YAMLLoader",
    "JSONLoader",
    "GraphBuilder",
    
    # Visualization
    "render_mermaid",
    "format_trace",
    "export_trace_json",
]
