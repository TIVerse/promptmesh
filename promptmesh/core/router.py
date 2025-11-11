"""Routing logic for promptmesh graphs."""

import re
from typing import List, Callable, Any
import operator

from promptmesh.models.edge import Edge, ConditionType
from promptmesh.models.execution import ExecutionContext
from promptmesh.core.exceptions import RoutingError


class Router:
    """Routes execution between nodes based on edge conditions.
    
    Supports multiple condition types:
    - ALWAYS: Unconditional routing
    - DSL: Simple expression language (e.g., "output.score > 0.8")
    - PREDICATE: Python callable
    - SEMANTIC: Semantic similarity comparison
    """
    
    def __init__(self):
        """Initialize router."""
        self._operators = {
            ">": operator.gt,
            ">=": operator.ge,
            "<": operator.lt,
            "<=": operator.le,
            "==": operator.eq,
            "!=": operator.ne,
        }
    
    async def get_next_nodes(
        self,
        current_node_id: str,
        edges: List[Edge],
        context: ExecutionContext
    ) -> List[str]:
        """Evaluate edges and return next node IDs to execute.
        
        Edges are evaluated in priority order (highest first).
        Returns all edges that evaluate to True.
        
        Args:
            current_node_id: ID of the current node
            edges: Outgoing edges from current node
            context: Current execution context
            
        Returns:
            List of target node IDs to execute next
            
        Raises:
            RoutingError: If routing logic fails
        """
        # Filter edges from current node
        outgoing_edges = [e for e in edges if e.source_id == current_node_id]
        
        if not outgoing_edges:
            return []
        
        # Sort by priority (highest first)
        outgoing_edges.sort(key=lambda e: e.priority, reverse=True)
        
        # Evaluate each edge
        next_nodes = []
        fallback_nodes = []
        
        for edge in outgoing_edges:
            try:
                if await self.evaluate_condition(edge, context):
                    if edge.is_fallback:
                        fallback_nodes.append(edge.target_id)
                    else:
                        next_nodes.append(edge.target_id)
            except Exception as e:
                raise RoutingError(
                    f"Failed to evaluate edge '{edge.id}' condition: {str(e)}"
                )
        
        # Use fallback only if no regular edges matched
        if not next_nodes and fallback_nodes:
            return fallback_nodes
        
        return next_nodes
    
    async def evaluate_condition(
        self,
        edge: Edge,
        context: ExecutionContext
    ) -> bool:
        """Evaluate a single edge condition.
        
        Args:
            edge: The edge to evaluate
            context: Current execution context
            
        Returns:
            True if condition passes, False otherwise
            
        Raises:
            RoutingError: If condition evaluation fails
        """
        if edge.condition_type == ConditionType.ALWAYS:
            return True
        
        elif edge.condition_type == ConditionType.DSL:
            return self._evaluate_dsl(edge.condition, context)
        
        elif edge.condition_type == ConditionType.PREDICATE:
            return await self._evaluate_predicate(edge.condition, context)
        
        elif edge.condition_type == ConditionType.SEMANTIC:
            return await self._evaluate_semantic(edge, context)
        
        else:
            raise RoutingError(f"Unknown condition type: {edge.condition_type}")
    
    def _evaluate_dsl(self, expression: str, context: ExecutionContext) -> bool:
        """Evaluate a DSL expression safely.
        
        Supports simple comparisons like:
        - "output.score > 0.8"
        - "vars.category == 'technical'"
        - "outputs.classifier.confidence >= 0.9"
        
        Args:
            expression: DSL expression string
            context: Execution context
            
        Returns:
            Boolean result of expression
            
        Raises:
            RoutingError: If expression is invalid
        """
        if not expression:
            return True
        
        # Pattern: field operator value
        # e.g., "output.score > 0.8" or "vars.category == 'technical'"
        pattern = r"^(\w+(?:\.\w+)*)\s*(==|!=|>=|<=|>|<)\s*(.+)$"
        match = re.match(pattern, expression.strip())
        
        if not match:
            raise RoutingError(f"Invalid DSL expression: {expression}")
        
        field_path, op, value_str = match.groups()
        
        # Get field value from context
        try:
            field_value = self._get_field_value(field_path, context)
        except KeyError as e:
            raise RoutingError(f"Field not found in context: {field_path}")
        
        # Parse comparison value
        try:
            value = self._parse_value(value_str.strip())
        except ValueError as e:
            raise RoutingError(f"Invalid value in expression: {value_str}")
        
        # Perform comparison
        op_func = self._operators.get(op)
        if not op_func:
            raise RoutingError(f"Unknown operator: {op}")
        
        try:
            return op_func(field_value, value)
        except Exception as e:
            raise RoutingError(
                f"Comparison failed: {field_value} {op} {value} ({str(e)})"
            )
    
    def _get_field_value(self, field_path: str, context: ExecutionContext) -> Any:
        """Get a nested field value from context.
        
        Supports paths like:
        - "vars.category"
        - "outputs.node1"
        - "outputs.node1.score"
        
        Args:
            field_path: Dot-separated field path
            context: Execution context
            
        Returns:
            Field value
            
        Raises:
            KeyError: If field not found
        """
        parts = field_path.split(".")
        
        # Get root object
        if parts[0] == "vars":
            obj = context.vars
            parts = parts[1:]  # Skip root
        elif parts[0] == "outputs":
            obj = context.outputs
            parts = parts[1:]  # Skip root
        elif parts[0] == "output":
            # Shorthand for the last output
            if not context.outputs:
                raise KeyError("No outputs available")
            last_key = list(context.outputs.keys())[-1]
            obj = context.outputs[last_key]
            parts = parts[1:]  # Skip "output" prefix
        else:
            raise KeyError(f"Unknown root: {parts[0]}")
        
        # Navigate nested fields
        for part in parts:
            if isinstance(obj, dict):
                obj = obj[part]
            else:
                obj = getattr(obj, part)
        
        return obj
    
    def _parse_value(self, value_str: str) -> Any:
        """Parse a value string into appropriate Python type.
        
        Args:
            value_str: String representation of value
            
        Returns:
            Parsed value
        """
        # String literals
        if (value_str.startswith("'") and value_str.endswith("'")) or \
           (value_str.startswith('"') and value_str.endswith('"')):
            return value_str[1:-1]
        
        # Boolean
        if value_str.lower() == "true":
            return True
        if value_str.lower() == "false":
            return False
        
        # None
        if value_str.lower() == "none":
            return None
        
        # Number (int or float)
        try:
            if "." in value_str:
                return float(value_str)
            else:
                return int(value_str)
        except ValueError:
            # Return as string if all else fails
            return value_str
    
    async def _evaluate_predicate(
        self,
        predicate_code: str,
        context: ExecutionContext
    ) -> bool:
        """Evaluate a Python predicate function.
        
        The predicate should be a lambda or function that takes context
        and returns a boolean.
        
        Note: For security, this should be used carefully in production.
        Consider allowing only pre-registered predicates.
        
        Args:
            predicate_code: Python code for predicate
            context: Execution context
            
        Returns:
            Boolean result
        """
        # For Phase 1, we'll keep this simple and secure
        # In production, you'd want to use pre-registered functions
        # rather than eval()
        raise RoutingError(
            "PREDICATE condition type not yet implemented. "
            "Use DSL expressions or register custom predicates."
        )
    
    async def _evaluate_semantic(
        self,
        edge: Edge,
        context: ExecutionContext
    ) -> bool:
        """Evaluate semantic similarity condition.
        
        Requires embeddings to be available in context.
        This is a placeholder for Phase 1.
        
        Args:
            edge: Edge with semantic condition
            context: Execution context
            
        Returns:
            True if similarity exceeds threshold
        """
        # Placeholder for Phase 1
        # Will be fully implemented in Phase 2 with embedding adapters
        raise RoutingError(
            "SEMANTIC condition type requires Phase 2 (embedding adapters). "
            "Use DSL or ALWAYS conditions for now."
        )
