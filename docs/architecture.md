# promptmesh — Python Package Structure
## SDK Architecture & Organization

**Version:** 1.0.0  
**Date:** November 11, 2025  
**Author:** Abhineesh Priyam  

---

## Table of Contents

1. [Overview](#overview)
2. [Package Structure](#package-structure)
3. [Core Modules](#core-modules)
4. [Configuration Files](#configuration-files)
5. [Development Setup](#development-setup)

---

## 1. Overview

This document describes the Python package structure for **promptmesh**, a library for building composable prompt graphs. The architecture is designed for simplicity, maintainability, and ease of installation via pip.

### Design Principles

- **Minimal Dependencies**: Only essential packages required
- **Pure Python**: No external services required for basic usage
- **Modular**: Clear separation between core, adapters, and utilities
- **Type-Safe**: Full type hints with Pydantic models
- **Testable**: Easy to unit test with mock adapters

---

## 2. Package Structure

```
promptmesh/
├── promptmesh/                       # Main package
│   ├── __init__.py                  # Package exports
│   ├── __version__.py               # Version info
│   │
│   ├── core/                        # Core functionality
│   │   ├── __init__.py
│   │   ├── graph.py                 # Graph data structure
│   │   ├── node.py                  # Node implementations
│   │   ├── edge.py                  # Edge implementations
│   │   ├── context.py               # Execution context
│   │   ├── executor.py              # Graph executor
│   │   ├── router.py                # Routing logic
│   │   ├── validator.py             # Graph validation
│   │   └── exceptions.py            # Custom exceptions
│   │
│   ├── models/                      # Pydantic models
│   │   ├── __init__.py
│   │   ├── graph.py                 # PromptGraph model
│   │   ├── node.py                  # PromptNode models
│   │   ├── edge.py                  # Edge model
│   │   ├── execution.py             # ExecutionContext
│   │   └── schemas.py               # Common schemas
│   │
│   ├── adapters/                    # Provider adapters
│   │   ├── __init__.py
│   │   ├── base.py                  # Base adapter interface
│   │   │
│   │   ├── llm/                     # LLM adapters
│   │   │   ├── __init__.py
│   │   │   ├── openai.py           # OpenAI adapter
│   │   │   ├── anthropic.py        # Anthropic adapter
│   │   │   ├── local.py            # Local model adapter
│   │   │   └── mock.py             # Mock adapter (testing)
│   │   │
│   │   ├── embedding/               # Embedding adapters
│   │   │   ├── __init__.py
│   │   │   ├── openai.py
│   │   │   ├── sentence_transformers.py
│   │   │   └── mock.py
│   │   │
│   │   └── vector_store/            # Vector store adapters
│   │       ├── __init__.py
│   │       ├── qdrant.py
│   │       ├── faiss.py
│   │       └── mock.py
│   │
│   ├── cache/                       # Caching layer
│   │   ├── __init__.py
│   │   ├── manager.py               # Cache manager
│   │   ├── memory.py                # In-memory cache
│   │   ├── redis.py                 # Redis cache (optional)
│   │   ├── policies.py              # Cache policies
│   │   └── keys.py                  # Key generation
│   │
│   ├── loaders/                     # Graph loaders
│   │   ├── __init__.py
│   │   ├── yaml_loader.py           # Load from YAML
│   │   ├── json_loader.py           # Load from JSON
│   │   └── python_loader.py         # Programmatic builder
│   │
│   ├── visualization/               # Visualization tools
│   │   ├── __init__.py
│   │   ├── mermaid.py               # Mermaid generator
│   │   ├── graphviz.py              # Graphviz generator
│   │   └── trace_viewer.py          # Execution trace viewer
│   │
│   └── utils/                       # Utilities
│       ├── __init__.py
│       ├── templating.py            # Jinja2 templating
│       ├── validation.py            # Validation helpers
│       ├── serialization.py         # Serialization utils
│       └── helpers.py               # Helper functions
│
├── tests/                           # Test suite
│   ├── __init__.py
│   ├── conftest.py                  # Pytest configuration
│   │
│   ├── unit/                        # Unit tests
│   │   ├── test_graph.py
│   │   ├── test_node.py
│   │   ├── test_edge.py
│   │   ├── test_executor.py
│   │   ├── test_cache.py
│   │   └── test_loaders.py
│   │
│   ├── integration/                 # Integration tests
│   │   ├── test_openai.py
│   │   ├── test_anthropic.py
│   │   └── test_full_workflow.py
│   │
│   └── fixtures/                    # Test fixtures
│       ├── graphs/
│       │   ├── simple.yaml
│       │   ├── conditional.yaml
│       │   └── complex.yaml
│       └── data/
│           └── sample_inputs.json
│
├── examples/                        # Usage examples
│   ├── basic/
│   │   ├── hello_world.py
│   │   ├── simple_chat.py
│   │   └── yaml_example.py
│   │
│   ├── advanced/
│   │   ├── conditional_routing.py
│   │   ├── multi_agent.py
│   │   ├── rag_pipeline.py
│   │   └── streaming.py
│   │
│   └── graphs/
│       ├── customer_support.yaml
│       ├── content_generation.yaml
│       └── research_assistant.yaml
│
├── docs/                            # Documentation
│   ├── brief.md                     # Technical brief
│   ├── architecture.md              # This file
│   ├── mermaids.md                  # Architecture diagrams
│   ├── api_reference.md             # API documentation
│   └── user_guide.md                # User guide
│
├── .github/                         # GitHub configuration
│   └── workflows/
│       ├── test.yml                 # Test workflow
│       └── publish.yml              # PyPI publish workflow
│
├── pyproject.toml                   # Poetry configuration
├── setup.py                         # Setup script
├── setup.cfg                        # Setup configuration
├── README.md                        # Project README
├── CONTRIBUTING.md                  # Contribution guide
├── LICENSE                          # MIT License
├── .gitignore                       # Git ignore rules
└── MANIFEST.in                      # Package manifest
```

---

## 3. Core Modules

### 3.1 core/graph.py

The main `Graph` class for building and executing prompt graphs.

```python
class Graph:
    """Main graph class for building prompt workflows."""
    
    def __init__(self, id: str, name: str):
        self.id = id
        self.name = name
        self.nodes: Dict[str, PromptNode] = {}
        self.edges: List[Edge] = []
        self.entry_node_ids: List[str] = []
        self.exit_node_ids: List[str] = []
    
    def add_node(self, node: PromptNode) -> "Graph":
        """Add a node to the graph."""
        ...
    
    def add_edge(self, edge: Edge) -> "Graph":
        """Add an edge to the graph."""
        ...
    
    def run(self, inputs: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Execute the graph synchronously."""
        ...
    
    async def run_async(self, inputs: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Execute the graph asynchronously."""
        ...
    
    async def run_stream(self, inputs: Dict[str, Any], **kwargs) -> AsyncIterator:
        """Execute the graph with streaming output."""
        ...
    
    @classmethod
    def from_yaml(cls, path: str) -> "Graph":
        """Load graph from YAML file."""
        ...
```

### 3.2 core/executor.py

The execution engine that runs graphs.

```python
class GraphExecutor:
    """Executes prompt graphs with caching and routing."""
    
    def __init__(
        self,
        graph: PromptGraph,
        adapters: Dict[str, BaseAdapter],
        cache: Optional[CacheManager] = None
    ):
        self.graph = graph
        self.adapters = adapters
        self.cache = cache or MemoryCache()
    
    async def execute(self, inputs: Dict[str, Any]) -> ExecutionContext:
        """Execute the graph and return context with results."""
        ...
    
    async def execute_node(
        self,
        node: PromptNode,
        context: ExecutionContext
    ) -> Any:
        """Execute a single node."""
        ...
```

### 3.3 core/router.py

Handles conditional routing between nodes.

```python
class Router:
    """Routes execution between nodes based on conditions."""
    
    def evaluate_edges(
        self,
        node_id: str,
        context: ExecutionContext,
        edges: List[Edge]
    ) -> List[str]:
        """Evaluate outgoing edges and return next node IDs."""
        ...
    
    def evaluate_condition(
        self,
        edge: Edge,
        context: ExecutionContext
    ) -> bool:
        """Evaluate a single edge condition."""
        ...
```

### 3.4 models/node.py

Pydantic models for nodes.

```python
class NodeType(str, Enum):
    LLM = "llm"
    EMBEDDING = "embedding"
    RETRIEVAL = "retrieval"
    TRANSFORM = "transform"

class PromptNode(BaseModel):
    id: str
    name: str
    type: NodeType
    version: str = "1.0.0"
    
    # LLM-specific
    prompt_template: Optional[str] = None
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 1000
    
    # Configuration
    cache_policy: CachePolicy = CachePolicy()
    timeout_seconds: int = 30
```

### 3.5 adapters/base.py

Base adapter interface.

```python
class BaseAdapter(ABC):
    """Base adapter for external services."""
    
    @abstractmethod
    async def execute(self, node: PromptNode, inputs: Dict[str, Any]) -> Any:
        """Execute the node with the adapter."""
        ...
    
    @abstractmethod
    async def execute_stream(
        self,
        node: PromptNode,
        inputs: Dict[str, Any]
    ) -> AsyncIterator[str]:
        """Execute with streaming output."""
        ...
```

### 3.6 cache/manager.py

Cache management with L1/L2 support.

```python
class CacheManager:
    """Manages multi-layer caching."""
    
    def __init__(
        self,
        l1_cache: Optional[MemoryCache] = None,
        l2_cache: Optional[RedisCache] = None
    ):
        self.l1 = l1_cache or MemoryCache()
        self.l2 = l2_cache
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache (L1 -> L2)."""
        ...
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in cache (both layers)."""
        ...
```

### 3.7 loaders/yaml_loader.py

YAML graph loader.

```python
class YAMLLoader:
    """Load graphs from YAML files."""
    
    @staticmethod
    def load(path: str) -> Graph:
        """Load graph from YAML file."""
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
        return YAMLLoader._parse_graph(data)
    
    @staticmethod
    def _parse_graph(data: Dict[str, Any]) -> Graph:
        """Parse graph data into Graph object."""
        ...
```

### 3.8 visualization/mermaid.py

Mermaid diagram generator.

```python
def render_mermaid(graph: Graph) -> str:
    """Generate Mermaid diagram code from graph."""
    lines = ["graph TD"]
    
    # Add nodes
    for node in graph.nodes.values():
        lines.append(f"    {node.id}[{node.name}]")
    
    # Add edges
    for edge in graph.edges:
        arrow = "-->" if edge.condition_type == "always" else "-.->
        lines.append(f"    {edge.source_id} {arrow} {edge.target_id}")
    
    return "\n".join(lines)
```

---

## 4. Configuration Files

### 4.1 pyproject.toml

```toml
[tool.poetry]
name = "promptmesh"
version = "1.0.0"
description = "Composable prompt graphs for Python"
authors = ["Abhineesh Priyam <your@email.com>"]
license = "MIT"
readme = "README.md"
homepage = "https://github.com/abhineeshpriyam/promptmesh"
repository = "https://github.com/abhineeshpriyam/promptmesh"
keywords = ["llm", "prompt", "graph", "orchestration", "ai"]

[tool.poetry.dependencies]
python = "^3.11"
pydantic = "^2.5"
pyyaml = "^6.0"
jinja2 = "^3.1"
httpx = "^0.25"

# Optional dependencies
openai = {version = "^1.3", optional = true}
anthropic = {version = "^0.7", optional = true}
redis = {version = "^5.0", optional = true}
qdrant-client = {version = "^1.7", optional = true}
sentence-transformers = {version = "^2.2", optional = true}

[tool.poetry.group.dev.dependencies]
pytest = "^7.4"
pytest-asyncio = "^0.21"
pytest-cov = "^4.1"
black = "^23.11"
ruff = "^0.1"
mypy = "^1.7"

[tool.poetry.extras]
openai = ["openai"]
anthropic = ["anthropic"]
all = ["openai", "anthropic", "redis", "qdrant-client", "sentence-transformers"]

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

### 4.2 setup.py

```python
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

with open("promptmesh/__version__.py", "r") as f:
    exec(f.read())

setup(
    name="promptmesh",
    version=__version__,
    author="Abhineesh Priyam",
    description="Composable prompt graphs for Python",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/abhineeshpriyam/promptmesh",
    packages=find_packages(exclude=["tests", "tests.*", "examples"]),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.11",
    install_requires=[
        "pydantic>=2.5",
        "pyyaml>=6.0",
        "jinja2>=3.1",
        "httpx>=0.25",
    ],
    extras_require={
        "openai": ["openai>=1.3"],
        "anthropic": ["anthropic>=0.7"],
        "all": [
            "openai>=1.3",
            "anthropic>=0.7",
            "redis>=5.0",
            "qdrant-client>=1.7",
            "sentence-transformers>=2.2",
        ],
        "dev": [
            "pytest>=7.4",
            "pytest-asyncio>=0.21",
            "pytest-cov>=4.1",
            "black>=23.11",
            "ruff>=0.1",
            "mypy>=1.7",
        ],
    },
)
```

### 4.3 __version__.py

```python
__version__ = "1.0.0"
__author__ = "Abhineesh Priyam"
__license__ = "MIT"
```

### 4.4 __init__.py (Package Root)

```python
"""promptmesh: Composable prompt graphs for Python."""

from promptmesh.__version__ import __version__
from promptmesh.core.graph import Graph
from promptmesh.core.node import LLMNode, EmbeddingNode, TransformNode
from promptmesh.core.edge import Edge
from promptmesh.models.graph import PromptGraph
from promptmesh.models.node import PromptNode, NodeType
from promptmesh.loaders.yaml_loader import YAMLLoader
from promptmesh.loaders.python_loader import GraphBuilder

__all__ = [
    "__version__",
    "Graph",
    "LLMNode",
    "EmbeddingNode",
    "TransformNode",
    "Edge",
    "PromptGraph",
    "PromptNode",
    "NodeType",
    "YAMLLoader",
    "GraphBuilder",
]
```

---

## 5. Development Setup

### 5.1 Clone Repository

```bash
git clone https://github.com/abhineeshpriyam/promptmesh.git
cd promptmesh
```

### 5.2 Install with Poetry

```bash
# Install Poetry (if not already installed)
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Install with all extras
poetry install --extras "all"

# Activate virtual environment
poetry shell
```

### 5.3 Install with pip (Editable)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode
pip install -e .

# Install with dev dependencies
pip install -e ".[dev]"
```

### 5.4 Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=promptmesh --cov-report=html

# Run specific test
pytest tests/unit/test_graph.py

# Run integration tests
pytest tests/integration/
```

### 5.5 Code Quality

```bash
# Format code
black promptmesh tests

# Lint code
ruff check promptmesh tests

# Type checking
mypy promptmesh
```

### 5.6 Build Package

```bash
# Build with Poetry
poetry build

# Build with setuptools
python setup.py sdist bdist_wheel
```

### 5.7 Publish to PyPI

```bash
# Publish with Poetry
poetry publish --build

# Publish with twine
python -m twine upload dist/*
```

---

**End of Architecture Document**
