# PromptMesh Examples

This directory contains example code demonstrating PromptMesh functionality.

## Phase 1 Examples (Available Now)

### 1. Basic Example
**File:** `phase1_basic_example.py`

Demonstrates:
- Creating a simple graph with 2 nodes
- Connecting nodes with edges
- Using mock adapters for testing
- Executing graphs asynchronously
- Accessing execution context and traces

**Run:**
```bash
python examples/phase1_basic_example.py
```

**Output:**
- Node outputs
- Execution ID and timing
- Cache statistics
- Trace events

---

### 2. Conditional Routing Example
**File:** `phase1_conditional_example.py`

Demonstrates:
- Conditional routing with DSL expressions
- Multiple exit paths
- Priority-based edge selection
- Classification-based routing

**Run:**
```bash
python examples/phase1_conditional_example.py
```

**Features:**
- Classifies queries as "technical" or "general"
- Routes to appropriate response handler
- Shows confidence scores

---

## Phase 2 Examples (Coming Soon)

### 3. OpenAI Integration
**File:** `phase2_openai_example.py`

Will demonstrate:
- Real LLM calls with OpenAI
- Streaming responses
- Temperature and token control
- Error handling

---

### 4. RAG Pipeline
**File:** `phase2_rag_example.py`

Will demonstrate:
- Embedding generation
- Vector search with Qdrant/FAISS
- Context retrieval
- Response generation with context

---

### 5. Caching Example
**File:** `phase2_caching_example.py`

Will demonstrate:
- L1 (memory) cache
- L2 (Redis) cache
- Cache key generation
- TTL configuration
- Cache statistics

---

## Phase 3 Examples (Coming Soon)

### 6. YAML Configuration
**File:** `phase3_yaml_example.py`

Will demonstrate:
- Loading graphs from YAML files
- Saving graphs to YAML
- Graph versioning
- Configuration management

---

### 7. Visualization
**File:** `phase3_visualization_example.py`

Will demonstrate:
- Mermaid diagram generation
- Graphviz rendering
- Execution trace visualization
- Graph structure inspection

---

## Running Examples

### Prerequisites

**Phase 1:**
```bash
pip install promptmesh
# or for development:
pip install -e .
```

**Phase 2 (when available):**
```bash
pip install promptmesh[openai]
# or all providers:
pip install promptmesh[all]
```

### Environment Variables

For Phase 2+ examples, set API keys:

```bash
# OpenAI
export OPENAI_API_KEY="sk-..."

# Anthropic
export ANTHROPIC_API_KEY="sk-ant-..."

# Redis (optional)
export REDIS_URL="redis://localhost:6379"
```

Windows:
```powershell
$env:OPENAI_API_KEY="sk-..."
$env:ANTHROPIC_API_KEY="sk-ant-..."
$env:REDIS_URL="redis://localhost:6379"
```

---

## Example Structure

Each example follows this pattern:

```python
import asyncio
from promptmesh import Graph, PromptNode, Edge

async def main():
    # 1. Create graph
    graph = Graph(id="...", name="...")
    
    # 2. Add nodes
    graph.add_node(...)
    
    # 3. Add edges
    graph.add_edge(...)
    
    # 4. Set entry/exit
    graph.set_entry_nodes([...])
    graph.set_exit_nodes([...])
    
    # 5. Execute
    result = await graph.run(
        inputs={...},
        adapters={...}
    )
    
    # 6. Display results
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Creating Custom Examples

To create your own example:

1. **Import required components:**
```python
from promptmesh import Graph, PromptNode, Edge, NodeType
```

2. **Create a mock adapter (Phase 1):**
```python
class MyMockAdapter:
    async def execute(self, node, context):
        return "Mock response"
```

3. **Build your graph:**
```python
graph = Graph(id="my_graph", name="My Graph")
graph.add_node(PromptNode(
    id="node1",
    type=NodeType.LLM,
    prompt_template="..."
))
```

4. **Run it:**
```python
result = await graph.run(
    inputs={"key": "value"},
    adapters={"llm": MyMockAdapter()}
)
```

---

## Tips

### Debugging
- Use `run_with_context()` to get full execution details
- Check `context.trace` for execution flow
- Monitor `cache_hits` and `cache_misses`

### Performance
- Enable caching for frequently used nodes
- Set appropriate timeouts
- Use streaming for long responses (Phase 2+)

### Error Handling
```python
from promptmesh import NodeExecutionError, GraphValidationError

try:
    result = await graph.run(...)
except GraphValidationError as e:
    print(f"Graph invalid: {e.errors}")
except NodeExecutionError as e:
    print(f"Node {e.node_id} failed: {e.original_error}")
```

---

## Contributing Examples

Have a useful example? Submit a PR!

**Requirements:**
- Clear comments
- Working code
- README entry
- Follows existing patterns

---

For more information, see the [main documentation](../docs/brief.md).
