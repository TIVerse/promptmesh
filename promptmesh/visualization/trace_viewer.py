"""Execution trace viewing and formatting."""

import json
from typing import Dict, Any
from promptmesh.models.execution import ExecutionContext


def format_trace(context: ExecutionContext, detailed: bool = False) -> str:
    """Format execution trace as readable string.
    
    Args:
        context: Execution context with trace
        detailed: Include detailed information
        
    Returns:
        Formatted trace string
        
    Example:
        >>> trace_str = format_trace(context)
        >>> print(trace_str)
    """
    lines = []
    
    # Header
    lines.append("=" * 70)
    lines.append(f"EXECUTION TRACE: {context.graph_id}")
    lines.append("=" * 70)
    lines.append(f"Execution ID: {context.execution_id}")
    
    # Timing
    if context.end_time:
        duration = (context.end_time - context.start_time).total_seconds()
        lines.append(f"Duration: {duration:.3f}s")
    lines.append(f"Start: {context.start_time.isoformat()}")
    if context.end_time:
        lines.append(f"End: {context.end_time.isoformat()}")
    
    # Cache stats
    total_ops = context.cache_hits + context.cache_misses
    hit_rate = (context.cache_hits / total_ops * 100) if total_ops > 0 else 0
    lines.append(f"Cache Hits: {context.cache_hits}")
    lines.append(f"Cache Misses: {context.cache_misses}")
    lines.append(f"Hit Rate: {hit_rate:.1f}%")
    
    # Trace events
    lines.append("\n" + "-" * 70)
    lines.append("TRACE EVENTS:")
    lines.append("-" * 70)
    
    for i, event in enumerate(context.trace, 1):
        lines.append(f"\n{i}. {event['event_type'].upper()}")
        lines.append(f"   Node: {event['node_id']}")
        lines.append(f"   Status: {event['status']}")
        lines.append(f"   Time: {event['timestamp']}")
        
        if detailed:
            # Add all other event fields
            for key, value in event.items():
                if key not in ['event_type', 'node_id', 'status', 'timestamp']:
                    lines.append(f"   {key}: {value}")
        
        if 'error' in event:
            lines.append(f"   ERROR: {event['error']}")
        if 'cache_hit' in event:
            lines.append(f"   Cache: {'HIT' if event['cache_hit'] else 'MISS'}")
        if 'next_nodes' in event:
            lines.append(f"   Next: {', '.join(event['next_nodes'])}")
    
    # Outputs summary
    if context.outputs:
        lines.append("\n" + "-" * 70)
        lines.append("OUTPUTS:")
        lines.append("-" * 70)
        for node_id, output in context.outputs.items():
            output_str = str(output)[:100] + "..." if len(str(output)) > 100 else str(output)
            lines.append(f"\n{node_id}:")
            lines.append(f"  {output_str}")
    
    lines.append("\n" + "=" * 70)
    
    return "\n".join(lines)


def export_trace_json(context: ExecutionContext, path: str) -> None:
    """Export trace to JSON file.
    
    Args:
        context: Execution context
        path: Output file path
    """
    data = {
        "execution_id": context.execution_id,
        "graph_id": context.graph_id,
        "start_time": context.start_time.isoformat(),
        "end_time": context.end_time.isoformat() if context.end_time else None,
        "duration_seconds": (context.end_time - context.start_time).total_seconds() if context.end_time else None,
        "cache_stats": {
            "hits": context.cache_hits,
            "misses": context.cache_misses,
            "hit_rate": (context.cache_hits / (context.cache_hits + context.cache_misses) * 100) 
                       if (context.cache_hits + context.cache_misses) > 0 else 0
        },
        "trace": context.trace,
        "outputs": _serialize_outputs(context.outputs),
        "vars": context.vars
    }
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, default=str)


def export_trace_html(context: ExecutionContext, path: str) -> None:
    """Export trace as interactive HTML.
    
    Args:
        context: Execution context
        path: Output HTML file path
    """
    html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Execution Trace - {context.execution_id}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 20px;
            background: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 10px;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }}
        .stat {{
            background: #f9f9f9;
            padding: 15px;
            border-radius: 5px;
            border-left: 4px solid #4CAF50;
        }}
        .stat-label {{
            font-size: 12px;
            color: #666;
            text-transform: uppercase;
        }}
        .stat-value {{
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }}
        .event {{
            margin: 10px 0;
            padding: 15px;
            background: #f9f9f9;
            border-left: 4px solid #2196F3;
            border-radius: 4px;
        }}
        .event-header {{
            font-weight: bold;
            color: #333;
            margin-bottom: 8px;
        }}
        .event-details {{
            font-size: 14px;
            color: #666;
        }}
        .event-error {{
            border-left-color: #f44336;
            background: #ffebee;
        }}
        .event-success {{
            border-left-color: #4CAF50;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Execution Trace</h1>
        
        <div class="stats">
            <div class="stat">
                <div class="stat-label">Execution ID</div>
                <div class="stat-value" style="font-size: 14px;">{context.execution_id}</div>
            </div>
            <div class="stat">
                <div class="stat-label">Duration</div>
                <div class="stat-value">{(context.end_time - context.start_time).total_seconds():.2f}s</div>
            </div>
            <div class="stat">
                <div class="stat-label">Cache Hits</div>
                <div class="stat-value">{context.cache_hits}</div>
            </div>
            <div class="stat">
                <div class="stat-label">Cache Misses</div>
                <div class="stat-value">{context.cache_misses}</div>
            </div>
        </div>
        
        <h2>Trace Events ({len(context.trace)})</h2>
        <div class="events">
"""
    
    for i, event in enumerate(context.trace, 1):
        event_class = "event"
        if event.get("status") == "failed":
            event_class += " event-error"
        elif event.get("status") == "completed":
            event_class += " event-success"
        
        html += f"""
            <div class="{event_class}">
                <div class="event-header">{i}. {event['event_type'].upper()} - {event['node_id']}</div>
                <div class="event-details">
                    <strong>Status:</strong> {event['status']}<br/>
                    <strong>Time:</strong> {event['timestamp']}
        """
        
        if 'error' in event:
            html += f"<br/><strong style='color: #f44336;'>Error:</strong> {event['error']}"
        if 'cache_hit' in event:
            html += f"<br/><strong>Cache:</strong> {'HIT' if event['cache_hit'] else 'MISS'}"
        
        html += """
                </div>
            </div>
        """
    
    html += """
        </div>
    </div>
</body>
</html>
"""
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)


def _serialize_outputs(outputs: Dict[str, Any]) -> Dict[str, Any]:
    """Serialize outputs for JSON export.
    
    Args:
        outputs: Outputs dictionary
        
    Returns:
        Serializable dictionary
    """
    result = {}
    for key, value in outputs.items():
        if isinstance(value, (str, int, float, bool, list, dict, type(None))):
            result[key] = value
        else:
            result[key] = str(value)
    return result
