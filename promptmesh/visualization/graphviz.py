"""Graphviz rendering for promptmesh graphs."""

from promptmesh.models.graph import PromptGraph

try:
    import graphviz
    GRAPHVIZ_AVAILABLE = True
except ImportError:
    GRAPHVIZ_AVAILABLE = False


def render_graphviz(
    graph: PromptGraph,
    output: str = "graph",
    format: str = "png",
    view: bool = False
) -> None:
    """Render graph using Graphviz.
    
    Args:
        graph: The graph to visualize
        output: Output filename (without extension)
        format: Output format (png, pdf, svg, etc.)
        view: Whether to open the file after rendering
        
    Raises:
        ImportError: If graphviz package not installed
        
    Example:
        >>> render_graphviz(graph, output="workflow", format="png")
        # Creates workflow.png
    """
    if not GRAPHVIZ_AVAILABLE:
        raise ImportError(
            "graphviz package not installed. "
            "Install with: pip install graphviz"
        )
    
    dot = graphviz.Digraph(
        name=graph.id,
        comment=graph.name,
        format=format
    )
    
    # Graph attributes
    dot.attr(rankdir='TB', bgcolor='white')
    dot.attr('node', shape='box', style='rounded,filled', fontname='Arial')
    dot.attr('edge', fontname='Arial', fontsize='10')
    
    # Add nodes
    for node in graph.nodes:
        node_type = node.type if isinstance(node.type, str) else node.type.value
        color = _get_node_color(node_type)
        
        # Build label
        label_parts = [f"<b>{node.id}</b>"]
        label_parts.append(f"<i>{node_type}</i>")
        if node.model:
            label_parts.append(f"<font point-size='10'>{node.model}</font>")
        if node.description:
            desc = node.description[:40] + "..." if len(node.description) > 40 else node.description
            label_parts.append(f"<font point-size='9'>{desc}</font>")
        
        label = "<br/>".join(label_parts)
        
        # Special styling for entry/exit nodes
        if node.id in graph.entry_node_ids:
            dot.node(node.id, label=f"<<table border='0'><tr><td>{label}</td></tr></table>>",
                    fillcolor=color, penwidth='3', color='green')
        elif node.id in graph.exit_node_ids:
            dot.node(node.id, label=f"<<table border='0'><tr><td>{label}</td></tr></table>>",
                    fillcolor=color, penwidth='3', color='red')
        else:
            dot.node(node.id, label=f"<<table border='0'><tr><td>{label}</td></tr></table>>",
                    fillcolor=color)
    
    # Add edges
    for edge in graph.edges:
        edge_type = edge.condition_type if isinstance(edge.condition_type, str) else edge.condition_type.value
        
        # Edge label
        label_parts = []
        if edge.condition:
            cond_text = edge.condition[:40] + "..." if len(edge.condition) > 40 else edge.condition
            label_parts.append(cond_text)
        if edge.priority > 0:
            label_parts.append(f"(priority: {edge.priority})")
        
        label = "\\n".join(label_parts) if label_parts else ""
        
        # Edge style
        style = 'solid' if edge_type == "always" else 'dashed'
        color = 'black' if not edge.is_fallback else 'gray'
        
        dot.edge(
            edge.source_id,
            edge.target_id,
            label=label,
            style=style,
            color=color
        )
    
    # Render
    dot.render(output, cleanup=True, view=view)


def _get_node_color(node_type: str) -> str:
    """Get fill color for node type.
    
    Args:
        node_type: Node type string
        
    Returns:
        Color name or hex code
    """
    colors = {
        "llm": "#AED6F1",          # Light blue
        "embedding": "#A9DFBF",     # Light green
        "retrieval": "#FAD7A0",     # Light orange
        "transform": "#D5D8DC"      # Light gray
    }
    return colors.get(node_type, "white")


def export_dot(graph: PromptGraph) -> str:
    """Export graph as DOT format string.
    
    Args:
        graph: Graph to export
        
    Returns:
        DOT format string
    """
    if not GRAPHVIZ_AVAILABLE:
        raise ImportError("graphviz package not installed")
    
    dot = graphviz.Digraph(name=graph.id)
    
    for node in graph.nodes:
        dot.node(node.id, label=node.id)
    
    for edge in graph.edges:
        dot.edge(edge.source_id, edge.target_id)
    
    return dot.source
