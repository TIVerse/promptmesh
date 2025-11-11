"""Template rendering utilities."""

from jinja2 import Template, Environment, StrictUndefined, TemplateSyntaxError, UndefinedError
from typing import Dict, Any, List


def render_template(template_str: str, variables: Dict[str, Any]) -> str:
    """Render Jinja2 template safely with strict undefined checking.
    
    Args:
        template_str: Template string with {{variable}} syntax
        variables: Dictionary of variables for rendering
        
    Returns:
        Rendered string
        
    Raises:
        TemplateSyntaxError: If template syntax is invalid
        UndefinedError: If template references undefined variable
        
    Example:
        >>> result = render_template("Hello {{name}}!", {"name": "World"})
        >>> print(result)
        Hello World!
    """
    env = Environment(undefined=StrictUndefined)
    template = env.from_string(template_str)
    return template.render(**variables)


def validate_template(template_str: str) -> tuple[bool, str]:
    """Validate Jinja2 template syntax.
    
    Args:
        template_str: Template string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
        
    Example:
        >>> valid, error = validate_template("Hello {{name}}")
        >>> print(valid)
        True
    """
    try:
        env = Environment()
        env.from_string(template_str)
        return True, ""
    except TemplateSyntaxError as e:
        return False, str(e)


def extract_variables(template_str: str) -> List[str]:
    """Extract variable names from template.
    
    Args:
        template_str: Template string
        
    Returns:
        List of variable names
        
    Example:
        >>> vars = extract_variables("Hello {{name}}, age: {{age}}")
        >>> print(vars)
        ['name', 'age']
    """
    import re
    pattern = r'\{\{\s*(\w+)\s*\}\}'
    return list(set(re.findall(pattern, template_str)))


def safe_render(template_str: str, variables: Dict[str, Any], default: str = "") -> str:
    """Render template with fallback to default on error.
    
    Args:
        template_str: Template string
        variables: Variables dictionary
        default: Default value if rendering fails
        
    Returns:
        Rendered string or default
    """
    try:
        return render_template(template_str, variables)
    except (TemplateSyntaxError, UndefinedError):
        return default
