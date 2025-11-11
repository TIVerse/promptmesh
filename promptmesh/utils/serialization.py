"""Serialization utilities for promptmesh."""

import json
from typing import Any, Type, TypeVar
from datetime import datetime
from pydantic import BaseModel

T = TypeVar('T', bound=BaseModel)


def serialize(obj: Any, indent: int = 2) -> str:
    """Serialize object to JSON string.
    
    Handles Pydantic models, datetime objects, and standard types.
    
    Args:
        obj: Object to serialize
        indent: JSON indentation
        
    Returns:
        JSON string
        
    Example:
        >>> json_str = serialize(graph)
        >>> print(json_str)
    """
    if isinstance(obj, BaseModel):
        return obj.model_dump_json(indent=indent)
    return json.dumps(obj, indent=indent, default=_json_serializer)


def deserialize(json_str: str, model_class: Type[T]) -> T:
    """Deserialize JSON string to Pydantic model.
    
    Args:
        json_str: JSON string
        model_class: Pydantic model class
        
    Returns:
        Model instance
        
    Example:
        >>> graph = deserialize(json_str, PromptGraph)
    """
    return model_class.model_validate_json(json_str)


def to_dict(obj: Any) -> dict:
    """Convert object to dictionary.
    
    Args:
        obj: Object to convert
        
    Returns:
        Dictionary representation
    """
    if isinstance(obj, BaseModel):
        return obj.model_dump()
    elif isinstance(obj, dict):
        return obj
    elif hasattr(obj, '__dict__'):
        return obj.__dict__
    else:
        return {"value": obj}


def from_dict(data: dict, model_class: Type[T]) -> T:
    """Create model instance from dictionary.
    
    Args:
        data: Dictionary data
        model_class: Pydantic model class
        
    Returns:
        Model instance
    """
    return model_class.model_validate(data)


def _json_serializer(obj: Any) -> Any:
    """Custom JSON serializer for special types.
    
    Args:
        obj: Object to serialize
        
    Returns:
        Serializable representation
        
    Raises:
        TypeError: If type not serializable
    """
    if isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, BaseModel):
        return obj.model_dump()
    elif hasattr(obj, '__dict__'):
        return obj.__dict__
    raise TypeError(f"Type {type(obj).__name__} not serializable")
