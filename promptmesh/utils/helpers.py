"""Helper utilities for promptmesh."""

import hashlib
from typing import Any, Dict
from datetime import datetime


def generate_id(prefix: str = "", length: int = 8) -> str:
    """Generate a unique ID.
    
    Args:
        prefix: Optional prefix for the ID
        length: Length of random portion
        
    Returns:
        Unique ID string
    """
    import uuid
    unique = str(uuid.uuid4())[:length]
    return f"{prefix}{unique}" if prefix else unique


def hash_dict(data: Dict[str, Any]) -> str:
    """Generate hash of dictionary (deterministic).
    
    Args:
        data: Dictionary to hash
        
    Returns:
        SHA256 hash as hex string
    """
    import json
    serialized = json.dumps(data, sort_keys=True, default=str)
    return hashlib.sha256(serialized.encode()).hexdigest()


def timestamp() -> str:
    """Get current timestamp as ISO string.
    
    Returns:
        ISO format timestamp
    """
    return datetime.utcnow().isoformat()


def merge_dicts(*dicts: Dict) -> Dict:
    """Merge multiple dictionaries (later ones override earlier).
    
    Args:
        *dicts: Dictionaries to merge
        
    Returns:
        Merged dictionary
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result
