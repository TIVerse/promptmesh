"""JSON loader for promptmesh graphs."""

import json
from pathlib import Path
from typing import Dict, Any, Union

from promptmesh.models.graph import PromptGraph


class JSONLoader:
    """Load and save graphs from/to JSON files.
    
    Example:
        >>> graph = JSONLoader.load("workflow.json")
        >>> result = await graph.run(inputs={"name": "World"})
    """
    
    @staticmethod
    def load(path: Union[str, Path]) -> PromptGraph:
        """Load graph from JSON file.
        
        Args:
            path: Path to JSON file
            
        Returns:
            PromptGraph instance
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If JSON is invalid
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return PromptGraph.model_validate(data)
    
    @staticmethod
    def loads(json_str: str) -> PromptGraph:
        """Load graph from JSON string.
        
        Args:
            json_str: JSON string
            
        Returns:
            PromptGraph instance
        """
        return PromptGraph.model_validate_json(json_str)
    
    @staticmethod
    def save(graph: PromptGraph, path: Union[str, Path]) -> None:
        """Save graph to JSON file.
        
        Args:
            graph: Graph to save
            path: Output file path
        """
        with open(path, 'w', encoding='utf-8') as f:
            f.write(graph.model_dump_json(indent=2))
    
    @staticmethod
    def dumps(graph: PromptGraph) -> str:
        """Convert graph to JSON string.
        
        Args:
            graph: Graph to serialize
            
        Returns:
            JSON string
        """
        return graph.model_dump_json(indent=2)
