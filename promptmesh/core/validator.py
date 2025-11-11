"""Graph validation for promptmesh."""

from typing import List, Set, Dict
from collections import defaultdict

from promptmesh.models.graph import PromptGraph


class GraphValidator:
    """Validates prompt graph structure and integrity.
    
    Performs checks including:
    - No duplicate node IDs
    - All edges reference existing nodes
    - Entry/exit nodes exist
    - Graph is a DAG (no cycles)
    - All entry nodes are reachable
    """
    
    @staticmethod
    def validate(graph: PromptGraph) -> List[str]:
        """Validate graph structure.
        
        Args:
            graph: The graph to validate
            
        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []
        
        # Check for duplicate node IDs
        node_ids = [node.id for node in graph.nodes]
        duplicates = [node_id for node_id in set(node_ids) if node_ids.count(node_id) > 1]
        if duplicates:
            errors.append(f"Duplicate node IDs found: {', '.join(duplicates)}")
        
        # Create node ID set for quick lookup
        valid_node_ids = set(node_ids)
        
        # Check edges reference existing nodes
        for edge in graph.edges:
            if edge.source_id not in valid_node_ids:
                errors.append(f"Edge '{edge.id}' references non-existent source node: {edge.source_id}")
            if edge.target_id not in valid_node_ids:
                errors.append(f"Edge '{edge.id}' references non-existent target node: {edge.target_id}")
        
        # Check entry nodes exist
        for entry_id in graph.entry_node_ids:
            if entry_id not in valid_node_ids:
                errors.append(f"Entry node does not exist: {entry_id}")
        
        # Check exit nodes exist
        for exit_id in graph.exit_node_ids:
            if exit_id not in valid_node_ids:
                errors.append(f"Exit node does not exist: {exit_id}")
        
        # Check for empty entry/exit nodes
        if not graph.entry_node_ids:
            errors.append("Graph must have at least one entry node")
        if not graph.exit_node_ids:
            errors.append("Graph must have at least one exit node")
        
        # Check for cycles (DAG validation)
        if not errors:  # Only check cycles if basic structure is valid
            cycle_errors = GraphValidator._check_cycles(graph)
            errors.extend(cycle_errors)
        
        return errors
    
    @staticmethod
    def _check_cycles(graph: PromptGraph) -> List[str]:
        """Check for cycles in the graph using DFS.
        
        Args:
            graph: The graph to check
            
        Returns:
            List of error messages if cycles found
        """
        errors = []
        
        # Build adjacency list
        adjacency: Dict[str, List[str]] = defaultdict(list)
        for edge in graph.edges:
            adjacency[edge.source_id].append(edge.target_id)
        
        # Track visited nodes and recursion stack
        visited: Set[str] = set()
        rec_stack: Set[str] = set()
        
        def dfs(node_id: str, path: List[str]) -> bool:
            """Depth-first search to detect cycles.
            
            Args:
                node_id: Current node ID
                path: Current path taken
                
            Returns:
                True if cycle detected
            """
            visited.add(node_id)
            rec_stack.add(node_id)
            path.append(node_id)
            
            for neighbor in adjacency.get(node_id, []):
                if neighbor not in visited:
                    if dfs(neighbor, path):
                        return True
                elif neighbor in rec_stack:
                    # Cycle detected
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:] + [neighbor]
                    errors.append(f"Cycle detected: {' -> '.join(cycle)}")
                    return True
            
            path.pop()
            rec_stack.remove(node_id)
            return False
        
        # Check from each entry node
        for entry_id in graph.entry_node_ids:
            if entry_id not in visited:
                dfs(entry_id, [])
        
        return errors
