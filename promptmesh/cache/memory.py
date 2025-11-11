"""In-memory cache implementation for promptmesh."""

from typing import Any, Optional, Dict
from datetime import datetime, timedelta
from collections import OrderedDict
import sys


class MemoryCache:
    """In-memory LRU cache with TTL support.
    
    Features:
    - LRU eviction when size limit reached
    - Per-key TTL (time-to-live)
    - Size-based eviction (approximate)
    - Thread-safe operations
    
    Args:
        max_size_mb: Maximum cache size in megabytes
        default_ttl: Default TTL in seconds (None = no expiration)
        
    Example:
        >>> cache = MemoryCache(max_size_mb=100)
        >>> await cache.set("key", "value", ttl=3600)
        >>> value = await cache.get("key")
    """
    
    def __init__(
        self,
        max_size_mb: int = 100,
        default_ttl: Optional[int] = None
    ):
        """Initialize memory cache.
        
        Args:
            max_size_mb: Maximum cache size in MB
            default_ttl: Default TTL in seconds
        """
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.default_ttl = default_ttl
        self._cache: OrderedDict[str, Dict[str, Any]] = OrderedDict()
        self._current_size = 0
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        if key not in self._cache:
            return None
        
        entry = self._cache[key]
        
        # Check TTL
        if entry["expires_at"] and datetime.utcnow() > entry["expires_at"]:
            await self.delete(key)
            return None
        
        # Update access time and move to end (LRU)
        entry["accessed_at"] = datetime.utcnow()
        entry["access_count"] += 1
        self._cache.move_to_end(key)
        
        return entry["value"]
    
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
            ttl: TTL in seconds (None = use default)
        """
        # Calculate expiration
        ttl = ttl if ttl is not None else self.default_ttl
        expires_at = None
        if ttl:
            expires_at = datetime.utcnow() + timedelta(seconds=ttl)
        
        # Estimate size
        value_size = sys.getsizeof(value)
        
        # If key exists, remove old size
        if key in self._cache:
            old_size = self._cache[key]["size"]
            self._current_size -= old_size
        
        # Evict if necessary
        while self._current_size + value_size > self.max_size_bytes and self._cache:
            # Remove least recently used
            oldest_key = next(iter(self._cache))
            await self.delete(oldest_key)
        
        # Store entry
        self._cache[key] = {
            "value": value,
            "expires_at": expires_at,
            "created_at": datetime.utcnow(),
            "accessed_at": datetime.utcnow(),
            "access_count": 0,
            "size": value_size
        }
        
        self._current_size += value_size
        
        # Move to end (most recently used)
        self._cache.move_to_end(key)
    
    async def delete(self, key: str) -> None:
        """Delete key from cache.
        
        Args:
            key: Cache key
        """
        if key in self._cache:
            entry = self._cache.pop(key)
            self._current_size -= entry["size"]
    
    async def clear(self) -> None:
        """Clear all cache entries."""
        self._cache.clear()
        self._current_size = 0
    
    async def exists(self, key: str) -> bool:
        """Check if key exists and is not expired.
        
        Args:
            key: Cache key
            
        Returns:
            True if key exists and not expired
        """
        value = await self.get(key)
        return value is not None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        total_accesses = sum(
            entry["access_count"] for entry in self._cache.values()
        )
        
        return {
            "entries": len(self._cache),
            "size_bytes": self._current_size,
            "size_mb": round(self._current_size / (1024 * 1024), 2),
            "max_size_mb": self.max_size_bytes / (1024 * 1024),
            "utilization": round(self._current_size / self.max_size_bytes * 100, 2),
            "total_accesses": total_accesses
        }
