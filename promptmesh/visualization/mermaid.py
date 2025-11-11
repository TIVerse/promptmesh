"""Mermaid diagram generation for promptmesh graphs."""

from typing import Tuple
from promptmesh.models.graph import PromptGraph
from promptmesh.models.edge import ConditionType


def render_mermaid(graph: PromptGraph) -> str:
    """Generate Mermaid diagram code from graph.
    
    Args:
        graph: The graph to visualize
        
    Returns:
        Mermaid diagram code as string
        
    Example:
        >>> code = render_mermaid(graph)
        >>> print(code)
        graph TD
            node1[Node 1]
            node2[Node 2]
            node1 --> node2
    """
    lines = ["graph TD"]
    lines.append(f"    %%{{init: {{'theme':'base'}}}}%%")
    lines.append("")
    
    # Add nodes
    for node in graph.nodes:
        shape = _get_node_shape(node.type if isinstance(node.type, str) else node.type.value)
        label = f"{node.id}<br/><small>{node.type if isinstance(node.type, str) else node.type.value}</small>"
        if node.model:
            label += f"<br/><small>{node.model}</small>"
        lines.append(f"    {node.id}{shape[0]}{label}{shape[1]}")
    
    lines.append("")
    
    # Add edges
    for edge in graph.edges:
        arrow = _get_arrow_style(edge.condition_type if isinstance(edge.condition_type, str) else edge.condition_type.value)
        label = ""
        if edge.condition:
            # Truncate long conditions
            cond_text = edge.condition[:30] + "..." if len(edge.condition) > 30 else edge.condition
            label = f"|{cond_text}|"
        lines.append(f"    {edge.source_id} {arrow}{label} {edge.target_id}")
    
    lines.append("")
    
    # Styling for entry nodes (green)
    for entry_id in graph.entry_node_ids:
        lines.append(f"    style {entry_id} fill:#90EE90,stroke:#333,stroke-width:2px")
    
    # Styling for exit nodes (pink)
    for exit_id in graph.exit_node_ids:
        lines.append(f"    style {exit_id} fill:#FFB6C1,stroke:#333,stroke-width:2px")
    
    return "\n".join(lines)


def _get_node_shape(node_type: str) -> Tuple[str, str]:
    """Get Mermaid shape brackets for node type.
    
    Args:
        node_type: Node type string
        
    Returns:
        Tuple of (opening, closing) shape brackets
    """
    shapes = {
        "llm": ("[", "]"),              # Rectangle
        "embedding": ("([", "])"),       # Stadium/pill
        "retrieval": ("[(", ")]"),       # Cylinder
        "transform": ("[[", "]]")        # Subroutine
    }
    return shapes.get(node_type, ("[", "]"))


def _get_arrow_style(condition_type: str) -> str:
    """Get arrow style based on condition type.
    
    Args:
        condition_type: Condition type string
        
    Returns:
        Mermaid arrow syntax
    """
    if condition_type == "always":
        return "-->"
    elif condition_type == "dsl":
        return "-.->"
    elif condition_type == "semantic":
        return "==>"
    else:
        return "-.->"


def save_mermaid(graph: PromptGraph, path: str) -> None:
    """Save Mermaid diagram to file.
    
    Args:
        graph: Graph to visualize
        path: Output file path
    """
    code = render_mermaid(graph)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(code)
