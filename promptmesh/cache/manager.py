"""Cache manager for promptmesh."""

from typing import Any, Optional, Union

from promptmesh.cache.memory import MemoryCache


class CacheManager:
    """Unified cache manager interface.
    
    Provides a single interface for different cache backends
    (memory, Redis, custom).
    
    Args:
        backend: Cache backend instance (MemoryCache or RedisCache)
        
    Example:
        >>> from promptmesh.cache import MemoryCache, CacheManager
        >>> cache = CacheManager(MemoryCache(max_size_mb=100))
        >>> await cache.set("key", "value")
        >>> value = await cache.get("key")
    """
    
    def __init__(self, backend: Any):
        """Initialize cache manager.
        
        Args:
            backend: Cache backend (MemoryCache, RedisCache, or custom)
        """
        self.backend = backend
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        return await self.backend.get(key)
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> None:
        """Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: TTL in seconds
        """
        await self.backend.set(key, value, ttl)
    
    async def delete(self, key: str) -> None:
        """Delete key from cache.
        
        Args:
            key: Cache key
        """
        await self.backend.delete(key)
    
    async def clear(self) -> None:
        """Clear all cache entries."""
        await self.backend.clear()
    
    async def exists(self, key: str) -> bool:
        """Check if key exists.
        
        Args:
            key: Cache key
            
        Returns:
            True if exists
        """
        return await self.backend.exists(key)
    
    def get_stats(self) -> dict:
        """Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        if hasattr(self.backend, "get_stats"):
            return self.backend.get_stats()
        return {}
