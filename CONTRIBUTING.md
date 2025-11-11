# Contributing to promptmesh

Thank you for considering contributing to **promptmesh**! This document provides guidelines and instructions for contributing to the project.

---

## Table of Contents

1. [Getting Started](#getting-started)
2. [Development Setup](#development-setup)
3. [Making Changes](#making-changes)
4. [Testing](#testing)
5. [Code Style](#code-style)
6. [Submitting Changes](#submitting-changes)
7. [Reporting Issues](#reporting-issues)
8. [Community Guidelines](#community-guidelines)

---

## Getting Started

### Prerequisites

- Python 3.11 or higher
- Poetry (recommended) or pip
- Git
- A GitHub account

### First-Time Contributors

If this is your first time contributing to open source:

1. Star the repository ⭐
2. Fork the repository
3. Read through the [README](README.md) and [documentation](docs/)
4. Look for issues tagged with `good-first-issue`

---

## Development Setup

### 1. Fork and Clone

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/promptmesh.git
cd promptmesh

# Add upstream remote
git remote add upstream https://github.com/abhineeshpriyam/promptmesh.git
```

### 2. Install Dependencies

#### Using Poetry (Recommended)

```bash
# Install Poetry if you haven't already
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Install with all extras for development
poetry install --extras "all"

# Activate virtual environment
poetry shell
```

#### Using pip

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with dev dependencies
pip install -e ".[dev,all]"
```

### 3. Verify Installation

```bash
# Run tests to verify setup
pytest

# Check code style
black --check promptmesh tests
ruff check promptmesh tests
mypy promptmesh
```

---

## Making Changes

### 1. Create a Branch

```bash
# Update your fork
git checkout main
git pull upstream main

# Create a feature branch
git checkout -b feature/your-feature-name

# Or for bug fixes
git checkout -b fix/issue-description
```

### 2. Branch Naming Convention

- **Features**: `feature/descriptive-name`
- **Bug fixes**: `fix/issue-description`
- **Documentation**: `docs/what-you-changed`
- **Refactoring**: `refactor/component-name`
- **Tests**: `test/what-you-test`

### 3. Make Your Changes

- Write clean, readable code
- Follow the existing code style
- Add docstrings to all public functions/classes
- Include type hints
- Update documentation if needed
- Add tests for new functionality

### 4. Example: Adding a New Adapter

```python
# promptmesh/adapters/llm/my_provider.py

from typing import Any, Dict, AsyncIterator
from promptmesh.adapters.base import BaseAdapter
from promptmesh.models.node import PromptNode

class MyProviderAdapter(BaseAdapter):
    """Adapter for MyProvider LLM service.
    
    Args:
        api_key: API key for authentication
        default_model: Default model to use
        timeout: Request timeout in seconds
    
    Example:
        >>> adapter = MyProviderAdapter(api_key="sk-...")
        >>> result = await adapter.execute(node, inputs)
    """
    
    def __init__(
        self,
        api_key: str,
        default_model: str = "my-model",
        timeout: int = 30
    ):
        self.api_key = api_key
        self.default_model = default_model
        self.timeout = timeout
    
    async def execute(
        self,
        node: PromptNode,
        inputs: Dict[str, Any]
    ) -> Any:
        """Execute the node with MyProvider API."""
        # Implementation here
        ...
    
    async def execute_stream(
        self,
        node: PromptNode,
        inputs: Dict[str, Any]
    ) -> AsyncIterator[str]:
        """Execute with streaming output."""
        # Implementation here
        ...
```

---

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=promptmesh --cov-report=html

# Run specific test file
pytest tests/unit/test_graph.py

# Run specific test
pytest tests/unit/test_graph.py::test_simple_execution

# Run integration tests
pytest tests/integration/

# Run with verbose output
pytest -v

# Run with print statements visible
pytest -s
```

### Writing Tests

#### Unit Test Example

```python
# tests/unit/test_my_feature.py

import pytest
from promptmesh import Graph, LLMNode
from promptmesh.adapters import MockAdapter

def test_my_feature():
    """Test description of what this tests."""
    # Arrange
    mock_adapter = MockAdapter(responses={"node1": "test response"})
    graph = Graph("test", "Test Graph")
    graph.add_node(LLMNode(id="node1", prompt_template="Test"))
    graph.set_entry_nodes(["node1"])
    graph.set_exit_nodes(["node1"])
    
    # Act
    result = graph.run(inputs={}, adapters={"llm": mock_adapter})
    
    # Assert
    assert result["node1"] == "test response"

@pytest.mark.asyncio
async def test_async_feature():
    """Test async functionality."""
    # Test implementation
    ...
```

#### Integration Test Example

```python
# tests/integration/test_openai.py

import pytest
import os

@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set"
)
def test_openai_integration():
    """Test actual OpenAI integration."""
    from promptmesh.adapters import OpenAIAdapter
    
    adapter = OpenAIAdapter(api_key=os.getenv("OPENAI_API_KEY"))
    # Test implementation
    ...
```

### Test Fixtures

```python
# tests/conftest.py

import pytest
from promptmesh import Graph
from promptmesh.adapters import MockAdapter

@pytest.fixture
def mock_adapter():
    """Provide a mock LLM adapter."""
    return MockAdapter(responses={"default": "mock response"})

@pytest.fixture
def simple_graph():
    """Provide a simple test graph."""
    graph = Graph("test", "Test")
    # Configure graph
    return graph
```

---

## Code Style

### Python Style Guide

We follow [PEP 8](https://pep8.org/) with some modifications:

- **Line length**: 88 characters (Black default)
- **Quotes**: Double quotes for strings
- **Imports**: Sorted with `isort`
- **Type hints**: Required for all public functions

### Formatting

```bash
# Format code with Black
black promptmesh tests

# Sort imports
isort promptmesh tests

# Lint with Ruff
ruff check promptmesh tests

# Type check with mypy
mypy promptmesh
```

### Docstrings

Use Google-style docstrings:

```python
def my_function(param1: str, param2: int) -> bool:
    """Short description of function.
    
    Longer description if needed, explaining behavior,
    edge cases, and usage examples.
    
    Args:
        param1: Description of param1
        param2: Description of param2
    
    Returns:
        Description of return value
    
    Raises:
        ValueError: When param2 is negative
        TypeError: When param1 is not a string
    
    Example:
        >>> result = my_function("test", 42)
        >>> print(result)
        True
    """
    if param2 < 0:
        raise ValueError("param2 must be non-negative")
    return True
```

### Type Hints

Always include type hints:

```python
from typing import Dict, List, Optional, Any, Union

def process_data(
    data: Dict[str, Any],
    options: Optional[List[str]] = None
) -> Union[str, None]:
    """Process data with optional configuration."""
    ...
```

---

## Submitting Changes

### 1. Commit Your Changes

```bash
# Stage your changes
git add .

# Commit with a descriptive message
git commit -m "feat: add support for MyProvider LLM"

# Or for bug fixes
git commit -m "fix: resolve caching issue in executor"
```

#### Commit Message Format

Follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `test:` Adding or updating tests
- `refactor:` Code refactoring
- `perf:` Performance improvements
- `chore:` Maintenance tasks

Examples:
```
feat: add streaming support for Claude API
fix: prevent cache key collisions
docs: update installation instructions
test: add integration tests for routing
refactor: simplify graph validation logic
perf: optimize cache lookup performance
chore: update dependencies
```

### 2. Push to Your Fork

```bash
git push origin feature/your-feature-name
```

### 3. Create a Pull Request

1. Go to your fork on GitHub
2. Click "Pull Request"
3. Select your feature branch
4. Fill out the PR template:
   - Describe the changes
   - Reference related issues
   - Add screenshots if applicable
   - Check the boxes in the checklist

### 4. Pull Request Checklist

- [ ] Tests pass locally
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] Type hints added
- [ ] Docstrings added/updated
- [ ] CHANGELOG.md updated (if applicable)
- [ ] No merge conflicts

### 5. Review Process

- Maintainers will review your PR
- Address feedback and requested changes
- Once approved, a maintainer will merge

---

## Reporting Issues

### Bug Reports

Use the bug report template and include:

- **Description**: Clear description of the bug
- **Steps to reproduce**: Minimal example to reproduce
- **Expected behavior**: What should happen
- **Actual behavior**: What actually happens
- **Environment**: Python version, OS, promptmesh version
- **Error messages**: Full traceback if applicable

Example:

```markdown
**Description**
Cache is not invalidated when node version changes.

**Steps to Reproduce**
1. Create a graph with a cached node
2. Run the graph once
3. Update the node version
4. Run the graph again
5. Observe that cached result is still used

**Expected Behavior**
Cache should be invalidated when node version changes.

**Actual Behavior**
Old cached result is returned despite version change.

**Environment**
- Python: 3.11.5
- promptmesh: 1.0.0
- OS: Ubuntu 22.04
```

### Feature Requests

Use the feature request template:

- **Problem**: What problem does this solve?
- **Proposed solution**: How should it work?
- **Alternatives**: Other approaches considered
- **Additional context**: Examples, screenshots, etc.

---

## Community Guidelines

### Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Give constructive feedback
- Focus on what is best for the community
- Show empathy towards others

### Communication

- **GitHub Issues**: Bug reports and feature requests
- **Pull Requests**: Code contributions
- **Discussions**: Questions and general discussion

### Getting Help

- Check existing issues and documentation first
- Ask questions in GitHub Discussions
- Be specific about your problem
- Provide minimal reproducible examples

---

## Development Workflow Summary

```bash
# 1. Update your fork
git checkout main
git pull upstream main

# 2. Create feature branch
git checkout -b feature/my-feature

# 3. Make changes and test
# ... edit code ...
pytest
black promptmesh tests
mypy promptmesh

# 4. Commit changes
git add .
git commit -m "feat: add my feature"

# 5. Push to fork
git push origin feature/my-feature

# 6. Create Pull Request on GitHub
```

---

## Additional Resources

- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [Pytest Documentation](https://docs.pytest.org/)
- [Black Code Style](https://black.readthedocs.io/)
- [Conventional Commits](https://www.conventionalcommits.org/)

---

Thank you for contributing to promptmesh! 🎉

Your contributions help make this project better for everyone.
