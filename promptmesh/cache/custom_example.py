"""Example custom cache backends demonstrating extensibility."""

import asyncio
import sqlite3
import json
import pickle
from typing import Any, Optional, Dict
from datetime import datetime, timedelta
from pathlib import Path


class SQLiteCache:
    """Custom SQLite-based cache backend.
    
    Useful for persistent caching across process restarts.
    
    Args:
        db_path: Path to SQLite database file
        table_name: Name of cache table
        default_ttl: Default TTL in seconds
        
    Example:
        >>> cache = SQLiteCache(db_path="cache.db")
        >>> await cache.set("key", "value", ttl=3600)
        >>> value = await cache.get("key")
    """
    
    def __init__(
        self,
        db_path: str = "promptmesh_cache.db",
        table_name: str = "cache",
        default_ttl: Optional[int] = None
    ):
        """Initialize SQLite cache.
        
        Args:
            db_path: Database file path
            table_name: Cache table name
            default_ttl: Default TTL
        """
        self.db_path = db_path
        self.table_name = table_name
        self.default_ttl = default_ttl
        self._initialize_db()
    
    def _initialize_db(self):
        """Create cache table if not exists."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {self.table_name} (
                key TEXT PRIMARY KEY,
                value BLOB,
                created_at TEXT,
                expires_at TEXT,
                access_count INTEGER DEFAULT 0
            )
        """)
        conn.commit()
        conn.close()
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            f"SELECT value, expires_at FROM {self.table_name} WHERE key = ?",
            (key,)
        )
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return None
        
        value_blob, expires_at = row
        
        # Check expiration
        if expires_at:
            expires = datetime.fromisoformat(expires_at)
            if datetime.utcnow() > expires:
                cursor.execute(f"DELETE FROM {self.table_name} WHERE key = ?", (key,))
                conn.commit()
                conn.close()
                return None
        
        # Update access count
        cursor.execute(
            f"UPDATE {self.table_name} SET access_count = access_count + 1 WHERE key = ?",
            (key,)
        )
        conn.commit()
        conn.close()
        
        # Deserialize
        return pickle.loads(value_blob)
    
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
        ttl = ttl if ttl is not None else self.default_ttl
        expires_at = None
        if ttl:
            expires_at = (datetime.utcnow() + timedelta(seconds=ttl)).isoformat()
        
        value_blob = pickle.dumps(value)
        created_at = datetime.utcnow().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            f"""INSERT OR REPLACE INTO {self.table_name}
               (key, value, created_at, expires_at, access_count)
               VALUES (?, ?, ?, ?, 0)""",
            (key, value_blob, created_at, expires_at)
        )
        
        conn.commit()
        conn.close()
    
    async def delete(self, key: str) -> None:
        """Delete key from cache.
        
        Args:
            key: Cache key
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(f"DELETE FROM {self.table_name} WHERE key = ?", (key,))
        conn.commit()
        conn.close()
    
    async def clear(self) -> None:
        """Clear all cache entries."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(f"DELETE FROM {self.table_name}")
        conn.commit()
        conn.close()
    
    async def exists(self, key: str) -> bool:
        """Check if key exists.
        
        Args:
            key: Cache key
            
        Returns:
            True if exists
        """
        value = await self.get(key)
        return value is not None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics.
        
        Returns:
            Dictionary with stats
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(f"SELECT COUNT(*) FROM {self.table_name}")
        total_entries = cursor.fetchone()[0]
        
        cursor.execute(f"SELECT SUM(access_count) FROM {self.table_name}")
        total_accesses = cursor.fetchone()[0] or 0
        
        # Get database file size
        db_size = Path(self.db_path).stat().st_size if Path(self.db_path).exists() else 0
        
        conn.close()
        
        return {
            "type": "sqlite",
            "entries": total_entries,
            "size_bytes": db_size,
            "size_mb": round(db_size / (1024 * 1024), 2),
            "total_accesses": total_accesses,
            "db_path": self.db_path
        }


class FileSystemCache:
    """Custom file system-based cache.
    
    Stores each cache entry as a separate file.
    
    Args:
        cache_dir: Directory to store cache files
        default_ttl: Default TTL in seconds
        
    Example:
        >>> cache = FileSystemCache(cache_dir="./cache")
        >>> await cache.set("key", "value")
        >>> value = await cache.get("key")
    """
    
    def __init__(
        self,
        cache_dir: str = ".promptmesh_cache",
        default_ttl: Optional[int] = None
    ):
        """Initialize file system cache.
        
        Args:
            cache_dir: Cache directory path
            default_ttl: Default TTL
        """
        self.cache_dir = Path(cache_dir)
        self.default_ttl = default_ttl
        self.cache_dir.mkdir(exist_ok=True)
    
    def _get_file_path(self, key: str) -> Path:
        """Get file path for key.
        
        Args:
            key: Cache key
            
        Returns:
            Path to cache file
        """
        return self.cache_dir / f"{key}.cache"
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        file_path = self._get_file_path(key)
        
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, "rb") as f:
                data = pickle.load(f)
            
            # Check expiration
            if data["expires_at"]:
                if datetime.utcnow() > data["expires_at"]:
                    file_path.unlink()
                    return None
            
            return data["value"]
            
        except Exception:
            # Corrupted cache file
            file_path.unlink(missing_ok=True)
            return None
    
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
        ttl = ttl if ttl is not None else self.default_ttl
        expires_at = None
        if ttl:
            expires_at = datetime.utcnow() + timedelta(seconds=ttl)
        
        data = {
            "value": value,
            "created_at": datetime.utcnow(),
            "expires_at": expires_at
        }
        
        file_path = self._get_file_path(key)
        with open(file_path, "wb") as f:
            pickle.dump(data, f)
    
    async def delete(self, key: str) -> None:
        """Delete key from cache.
        
        Args:
            key: Cache key
        """
        file_path = self._get_file_path(key)
        file_path.unlink(missing_ok=True)
    
    async def clear(self) -> None:
        """Clear all cache entries."""
        for file_path in self.cache_dir.glob("*.cache"):
            file_path.unlink()
    
    async def exists(self, key: str) -> bool:
        """Check if key exists.
        
        Args:
            key: Cache key
            
        Returns:
            True if exists
        """
        value = await self.get(key)
        return value is not None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics.
        
        Returns:
            Dictionary with stats
        """
        cache_files = list(self.cache_dir.glob("*.cache"))
        total_size = sum(f.stat().st_size for f in cache_files)
        
        return {
            "type": "filesystem",
            "entries": len(cache_files),
            "size_bytes": total_size,
            "size_mb": round(total_size / (1024 * 1024), 2),
            "cache_dir": str(self.cache_dir)
        }


class TieredCache:
    """Custom tiered cache with multiple fallback levels.
    
    Supports any number of cache layers with automatic fallback.
    
    Args:
        layers: List of cache backends (fastest to slowest)
        
    Example:
        >>> cache = TieredCache(layers=[
        ...     MemoryCache(max_size_mb=10),      # L1: Fast
        ...     SQLiteCache(db_path="cache.db"),  # L2: Medium
        ...     FileSystemCache(cache_dir="fs")   # L3: Slow
        ... ])
        >>> value = await cache.get("key")  # Checks all layers
    """
    
    def __init__(self, layers: list):
        """Initialize tiered cache.
        
        Args:
            layers: List of cache backends
        """
        self.layers = layers
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache (check all layers).
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        for i, layer in enumerate(self.layers):
            value = await layer.get(key)
            if value is not None:
                # Populate faster layers
                for j in range(i):
                    await self.layers[j].set(key, value)
                return value
        
        return None
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> None:
        """Set value in all cache layers.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: TTL in seconds
        """
        for layer in self.layers:
            await layer.set(key, value, ttl)
    
    async def delete(self, key: str) -> None:
        """Delete key from all layers.
        
        Args:
            key: Cache key
        """
        for layer in self.layers:
            await layer.delete(key)
    
    async def clear(self) -> None:
        """Clear all cache layers."""
        for layer in self.layers:
            await layer.clear()
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in any layer.
        
        Args:
            key: Cache key
            
        Returns:
            True if exists
        """
        for layer in self.layers:
            if await layer.exists(key):
                return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics for all layers.
        
        Returns:
            Dictionary with stats per layer
        """
        stats = {"layers": []}
        for i, layer in enumerate(self.layers):
            if hasattr(layer, "get_stats"):
                layer_stats = layer.get_stats()
                layer_stats["layer_index"] = i
                stats["layers"].append(layer_stats)
        return stats
