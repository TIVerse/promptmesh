"""Redis cache implementation with L1/L2 support."""

import pickle
from typing import Any, Optional

from promptmesh.cache.memory import MemoryCache


class RedisCache:
    """Redis-backed cache with optional L1 (memory) layer.
    
    Two-tier caching strategy:
    - L1: In-memory cache (fast, local)
    - L2: Redis cache (slower, shared across processes)
    
    Args:
        redis_url: Redis connection URL
        l1_enabled: Enable L1 (memory) cache
        l1_max_size_mb: L1 cache size limit
        key_prefix: Prefix for all Redis keys
        
    Example:
        >>> cache = RedisCache(
        ...     redis_url="redis://localhost:6379",
        ...     l1_enabled=True,
        ...     l1_max_size_mb=50
        ... )
        >>> await cache.set("key", "value", ttl=3600)
        >>> value = await cache.get("key")
    """
    
    def __init__(
        self,
        redis_url: str,
        l1_enabled: bool = True,
        l1_max_size_mb: int = 50,
        key_prefix: str = "promptmesh:"
    ):
        """Initialize Redis cache.
        
        Args:
            redis_url: Redis connection URL
            l1_enabled: Enable L1 cache
            l1_max_size_mb: L1 size limit
            key_prefix: Redis key prefix
        """
        self.redis_url = redis_url
        self.key_prefix = key_prefix
        self.l1_enabled = l1_enabled
        
        # Initialize L1 cache
        if l1_enabled:
            self.l1 = MemoryCache(max_size_mb=l1_max_size_mb)
        
        # Initialize Redis client (lazy)
        self._redis = None
    
    async def _get_redis(self):
        """Get or create Redis client.
        
        Returns:
            Redis async client
        """
        if self._redis is None:
            try:
                import redis.asyncio as redis
                self._redis = redis.from_url(self.redis_url)
            except ImportError:
                raise ImportError(
                    "redis package not installed. "
                    "Install with: pip install redis"
                )
        return self._redis
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache (L1 then L2).
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        # Check L1 first
        if self.l1_enabled:
            value = await self.l1.get(key)
            if value is not None:
                return value
        
        # Check L2 (Redis)
        redis = await self._get_redis()
        redis_key = self.key_prefix + key
        data = await redis.get(redis_key)
        
        if data is None:
            return None
        
        # Deserialize
        value = pickle.loads(data)
        
        # Populate L1
        if self.l1_enabled:
            await self.l1.set(key, value)
        
        return value
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> None:
        """Set value in cache (both L1 and L2).
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: TTL in seconds
        """
        # Store in L1
        if self.l1_enabled:
            await self.l1.set(key, value, ttl)
        
        # Store in L2 (Redis)
        redis = await self._get_redis()
        redis_key = self.key_prefix + key
        data = pickle.dumps(value)
        
        if ttl:
            await redis.setex(redis_key, ttl, data)
        else:
            await redis.set(redis_key, data)
    
    async def delete(self, key: str) -> None:
        """Delete key from both L1 and L2.
        
        Args:
            key: Cache key
        """
        # Delete from L1
        if self.l1_enabled:
            await self.l1.delete(key)
        
        # Delete from L2
        redis = await self._get_redis()
        redis_key = self.key_prefix + key
        await redis.delete(redis_key)
    
    async def clear(self) -> None:
        """Clear all cache entries."""
        # Clear L1
        if self.l1_enabled:
            await self.l1.clear()
        
        # Clear L2 (keys with prefix)
        redis = await self._get_redis()
        pattern = self.key_prefix + "*"
        async for key in redis.scan_iter(match=pattern):
            await redis.delete(key)
    
    async def exists(self, key: str) -> bool:
        """Check if key exists.
        
        Args:
            key: Cache key
            
        Returns:
            True if exists
        """
        # Check L1
        if self.l1_enabled and await self.l1.exists(key):
            return True
        
        # Check L2
        redis = await self._get_redis()
        redis_key = self.key_prefix + key
        return await redis.exists(redis_key) > 0
    
    def get_stats(self) -> dict:
        """Get cache statistics.
        
        Returns:
            Dictionary with L1 and L2 stats
        """
        stats = {"l2_type": "redis", "l2_url": self.redis_url}
        
        if self.l1_enabled:
            stats["l1"] = self.l1.get_stats()
        
        return stats
    
    async def close(self) -> None:
        """Close Redis connection."""
        if self._redis:
            await self._redis.close()
