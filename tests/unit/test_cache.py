"""Tests for cache system."""

import pytest
import asyncio
from promptmesh.cache.memory import MemoryCache
from promptmesh.cache.keys import generate_cache_key
from promptmesh.models.node import PromptNode, NodeType
from promptmesh.models.execution import ExecutionContext


@pytest.mark.asyncio
async def test_memory_cache_get_set():
    """Test basic cache get/set."""
    cache = MemoryCache()
    
    await cache.set("key1", "value1")
    value = await cache.get("key1")
    
    assert value == "value1"


@pytest.mark.asyncio
async def test_memory_cache_ttl():
    """Test TTL expiration."""
    cache = MemoryCache()
    
    await cache.set("key1", "value1", ttl=1)
    await asyncio.sleep(2)
    
    value = await cache.get("key1")
    assert value is None


@pytest.mark.asyncio
async def test_memory_cache_delete():
    """Test cache deletion."""
    cache = MemoryCache()
    
    await cache.set("key1", "value1")
    await cache.delete("key1")
    value = await cache.get("key1")
    
    assert value is None


@pytest.mark.asyncio
async def test_memory_cache_clear():
    """Test clearing entire cache."""
    cache = MemoryCache()
    
    await cache.set("key1", "value1")
    await cache.set("key2", "value2")
    await cache.clear()
    
    assert await cache.get("key1") is None
    assert await cache.get("key2") is None


@pytest.mark.asyncio
async def test_memory_cache_exists():
    """Test checking if key exists."""
    cache = MemoryCache()
    
    await cache.set("key1", "value1")
    
    assert await cache.exists("key1") is True
    assert await cache.exists("nonexistent") is False


def test_cache_key_generation():
    """Test deterministic cache key generation."""
    node = PromptNode(
        id="test",
        type=NodeType.LLM,
        version="1.0.0",
        prompt_template="Hello {{name}}"
    )
    
    context1 = ExecutionContext(
        graph_id="g1",
        vars={"name": "Alice"}
    )
    context2 = ExecutionContext(
        graph_id="g1",
        vars={"name": "Alice"}
    )
    
    key1 = generate_cache_key(node, context1)
    key2 = generate_cache_key(node, context2)
    
    assert key1 == key2  # Same inputs = same key
    assert len(key1) == 64  # SHA256 hex length


def test_cache_key_different_version():
    """Test that version changes key."""
    node1 = PromptNode(id="test", type=NodeType.LLM, version="1.0.0")
    node2 = PromptNode(id="test", type=NodeType.LLM, version="2.0.0")
    
    context = ExecutionContext(graph_id="g1")
    
    key1 = generate_cache_key(node1, context)
    key2 = generate_cache_key(node2, context)
    
    assert key1 != key2


def test_cache_key_different_inputs():
    """Test that different inputs produce different keys."""
    node = PromptNode(id="test", type=NodeType.LLM, prompt_template="Hello {{name}}")
    
    context1 = ExecutionContext(graph_id="g1", vars={"name": "Alice"})
    context2 = ExecutionContext(graph_id="g1", vars={"name": "Bob"})
    
    key1 = generate_cache_key(node, context1)
    key2 = generate_cache_key(node, context2)
    
    assert key1 != key2


@pytest.mark.asyncio
async def test_memory_cache_stats():
    """Test cache statistics."""
    cache = MemoryCache(max_size_mb=10)
    
    await cache.set("key1", "value1")
    await cache.set("key2", "value2")
    
    stats = cache.get_stats()
    
    assert stats["entries"] == 2
    assert "size_mb" in stats
    assert "max_size_mb" in stats
