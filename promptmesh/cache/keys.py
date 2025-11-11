"""Cache key generation for promptmesh."""

import hashlib
import json
from typing import Any, Dict

from promptmesh.models.node import PromptNode
from promptmesh.models.execution import ExecutionContext


def generate_cache_key(
    node: PromptNode,
    context: ExecutionContext
) -> str:
    """Generate deterministic cache key for a node execution.
    
    The cache key is a SHA256 hash of:
    - Node ID and version
    - Relevant input variables (if specified in cache policy)
    - Node configuration (if specified in cache policy)
    
    Args:
        node: The node being executed
        context: Current execution context
        
    Returns:
        SHA256 hash as hex string (64 characters)
        
    Example:
        >>> key = generate_cache_key(node, context)
        >>> len(key)
        64
    """
    components = {
        "node_id": node.id,
        "node_version": node.version,
    }
    
    # Include inputs if specified in cache policy
    if "inputs" in node.cache_policy.key_includes:
        # Only include variables referenced in the prompt template
        if node.prompt_template:
            # Extract variable names from template (simple approach)
            import re
            var_pattern = r'\{\{\s*(\w+)\s*\}\}'
            referenced_vars = set(re.findall(var_pattern, node.prompt_template))
            
            # Include only referenced variables
            components["inputs"] = {
                k: v for k, v in context.vars.items()
                if k in referenced_vars
            }
        else:
            # No template, include all vars
            components["inputs"] = context.vars
    
    # Include node configuration if specified
    if "config" in node.cache_policy.key_includes:
        components["config"] = {
            "model": node.model,
            "temperature": node.temperature,
            "max_tokens": node.max_tokens,
            "system_prompt": node.system_prompt,
        }
    
    # Include node outputs if specified (for downstream caching)
    if "node_outputs" in node.cache_policy.key_includes:
        # Only include outputs from nodes that this node depends on
        # For simplicity, include all outputs
        components["outputs"] = context.outputs
    
    # Serialize and hash
    serialized = json.dumps(components, sort_keys=True, default=str)
    return hashlib.sha256(serialized.encode()).hexdigest()


def generate_custom_key(prefix: str, **kwargs) -> str:
    """Generate a custom cache key with prefix.
    
    Args:
        prefix: Key prefix
        **kwargs: Additional key components
        
    Returns:
        SHA256 hash with prefix
        
    Example:
        >>> key = generate_custom_key("embedding", text="hello", model="ada-002")
    """
    components = {"prefix": prefix, **kwargs}
    serialized = json.dumps(components, sort_keys=True, default=str)
    hash_part = hashlib.sha256(serialized.encode()).hexdigest()
    return f"{prefix}:{hash_part}"
