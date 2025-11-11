"""YAML loader for promptmesh graphs."""

import yaml
from pathlib import Path
from typing import Dict, Any, Union

from promptmesh.models.graph import PromptGraph, GraphMetadata
from promptmesh.models.node import PromptNode, NodeType, CachePolicy
from promptmesh.models.edge import Edge, ConditionType


class YAMLLoader:
    """Load and save graphs from/to YAML files.
    
    Example YAML format:
        ```yaml
        id: my_graph
        name: My Graph
        
        nodes:
          - id: node1
            type: llm
            prompt_template: "Hello {{name}}"
            model: gpt-4
            temperature: 0.7
        
        edges:
          - source_id: node1
            target_id: node2
        
        entry_nodes:
          - node1
        
        exit_nodes:
          - node2
        ```
    
    Example:
        >>> graph = YAMLLoader.load("workflow.yaml")
        >>> result = await graph.run(inputs={"name": "World"})
    """
    
    @staticmethod
    def load(path: Union[str, Path]) -> PromptGraph:
        """Load graph from YAML file.
        
        Args:
            path: Path to YAML file
            
        Returns:
            PromptGraph instance
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If YAML is invalid
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        return YAMLLoader._parse_graph(data)
    
    @staticmethod
    def loads(yaml_str: str) -> PromptGraph:
        """Load graph from YAML string.
        
        Args:
            yaml_str: YAML string
            
        Returns:
            PromptGraph instance
        """
        data = yaml.safe_load(yaml_str)
        return YAMLLoader._parse_graph(data)
    
    @staticmethod
    def _parse_graph(data: Dict[str, Any]) -> PromptGraph:
        """Parse YAML data into PromptGraph.
        
        Args:
            data: Parsed YAML data
            
        Returns:
            PromptGraph instance
        """
        # Parse metadata
        metadata_data = data.get("metadata", {})
        metadata = GraphMetadata(
            author=metadata_data.get("author"),
            version=metadata_data.get("version", "1.0.0"),
            description=metadata_data.get("description"),
            tags=metadata_data.get("tags", [])
        )
        
        # Parse nodes
        nodes = [
            YAMLLoader._parse_node(node_data)
            for node_data in data.get("nodes", [])
        ]
        
        # Parse edges
        edges = [
            YAMLLoader._parse_edge(edge_data)
            for edge_data in data.get("edges", [])
        ]
        
        return PromptGraph(
            id=data["id"],
            name=data.get("name", data["id"]),
            metadata=metadata,
            nodes=nodes,
            edges=edges,
            entry_node_ids=data.get("entry_nodes", []),
            exit_node_ids=data.get("exit_nodes", []),
            max_execution_time_seconds=data.get("max_execution_time", 300),
            max_loop_iterations=data.get("max_loops", 10),
            enable_streaming=data.get("enable_streaming", True)
        )
    
    @staticmethod
    def _parse_node(data: Dict[str, Any]) -> PromptNode:
        """Parse node data.
        
        Args:
            data: Node data dictionary
            
        Returns:
            PromptNode instance
        """
        # Parse cache policy
        cache_data = data.get("cache_policy", {})
        cache_policy = CachePolicy(
            enabled=cache_data.get("enabled", True),
            ttl_seconds=cache_data.get("ttl_seconds", 3600),
            key_includes=cache_data.get("key_includes", ["inputs", "node_version"])
        )
        
        # Parse retry policy
        retry_policy = data.get("retry_policy", {
            "max_attempts": 3,
            "backoff_multiplier": 2
        })
        
        return PromptNode(
            id=data["id"],
            type=NodeType(data["type"]),
            version=data.get("version", "1.0.0"),
            prompt_template=data.get("prompt_template"),
            system_prompt=data.get("system_prompt"),
            model=data.get("model"),
            temperature=data.get("temperature", 0.7),
            max_tokens=data.get("max_tokens", 1000),
            input_field=data.get("input_field"),
            collection=data.get("collection"),
            embedding_field=data.get("embedding_field"),
            top_k=data.get("top_k", 5),
            timeout_seconds=data.get("timeout", 30),
            retry_policy=retry_policy,
            cache_policy=cache_policy,
            description=data.get("description"),
            tags=data.get("tags", [])
        )
    
    @staticmethod
    def _parse_edge(data: Dict[str, Any]) -> Edge:
        """Parse edge data.
        
        Args:
            data: Edge data dictionary
            
        Returns:
            Edge instance
        """
        return Edge(
            source_id=data["source_id"],
            target_id=data["target_id"],
            condition_type=ConditionType(data.get("condition_type", "always")),
            condition=data.get("condition"),
            semantic_threshold=data.get("semantic_threshold", 0.75),
            priority=data.get("priority", 0),
            is_fallback=data.get("is_fallback", False)
        )
    
    @staticmethod
    def save(graph: PromptGraph, path: Union[str, Path]) -> None:
        """Save graph to YAML file.
        
        Args:
            graph: Graph to save
            path: Output file path
        """
        data = {
            "id": graph.id,
            "name": graph.name,
            "metadata": {
                "author": graph.metadata.author,
                "version": graph.metadata.version,
                "description": graph.metadata.description,
                "tags": graph.metadata.tags
            },
            "nodes": [
                {
                    "id": node.id,
                    "type": node.type if isinstance(node.type, str) else node.type.value,
                    "version": node.version,
                    "prompt_template": node.prompt_template,
                    "system_prompt": node.system_prompt,
                    "model": node.model,
                    "temperature": node.temperature,
                    "max_tokens": node.max_tokens,
                    "timeout": node.timeout_seconds,
                    "cache_policy": {
                        "enabled": node.cache_policy.enabled,
                        "ttl_seconds": node.cache_policy.ttl_seconds,
                        "key_includes": node.cache_policy.key_includes
                    },
                    "description": node.description,
                    "tags": node.tags
                }
                for node in graph.nodes
            ],
            "edges": [
                {
                    "source_id": edge.source_id,
                    "target_id": edge.target_id,
                    "condition_type": edge.condition_type if isinstance(edge.condition_type, str) else edge.condition_type.value,
                    "condition": edge.condition,
                    "priority": edge.priority,
                    "is_fallback": edge.is_fallback
                }
                for edge in graph.edges
            ],
            "entry_nodes": graph.entry_node_ids,
            "exit_nodes": graph.exit_node_ids,
            "max_execution_time": graph.max_execution_time_seconds,
            "max_loops": graph.max_loop_iterations,
            "enable_streaming": graph.enable_streaming
        }
        
        # Remove None values for cleaner YAML
        data = YAMLLoader._remove_none_values(data)
        
        with open(path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
    
    @staticmethod
    def _remove_none_values(data: Any) -> Any:
        """Recursively remove None values from dictionaries.
        
        Args:
            data: Data to clean
            
        Returns:
            Cleaned data
        """
        if isinstance(data, dict):
            return {
                k: YAMLLoader._remove_none_values(v)
                for k, v in data.items()
                if v is not None
            }
        elif isinstance(data, list):
            return [YAMLLoader._remove_none_values(item) for item in data]
        return data
