"""
Template rendering utilities using Jinja2
"""

from pathlib import Path
from typing import Any, Dict, Optional
from jinja2 import Environment, FileSystemLoader, select_autoescape
from datetime import datetime

from .config import load_config, get_base_path
from .formatters import format_currency, format_date, slugify

# Global Jinja2 environment
_jinja_env = None

def get_jinja_env() -> Environment:
    """Get or create the Jinja2 environment."""
    global _jinja_env

    if _jinja_env is None:
        base_path = get_base_path()

        _jinja_env = Environment(
            loader=FileSystemLoader([
                str(base_path / "templates"),
                str(base_path / "assets"),
            ]),
            autoescape=select_autoescape(['html', 'xml']),
            trim_blocks=True,
            lstrip_blocks=True
        )

        # Add custom filters
        _jinja_env.filters['currency'] = format_currency
        _jinja_env.filters['date'] = format_date
        _jinja_env.filters['slugify'] = slugify
        _jinja_env.filters['title'] = str.title

        # Add global functions
        _jinja_env.globals['now'] = datetime.now
        _jinja_env.globals['config'] = load_config

    return _jinja_env

def load_template(template_path: str) -> str:
    """
    Load a template file as a string.

    Args:
        template_path: Path to template relative to templates directory

    Returns:
        Template content as string
    """
    env = get_jinja_env()
    template = env.get_template(template_path)
    return template.module.__loader__.get_source(env, template_path)[0]

def render_template(
    template_path: str,
    context: Dict[str, Any],
    additional_context: Optional[Dict[str, Any]] = None
) -> str:
    """
    Render a Jinja2 template with the given context.

    Args:
        template_path: Path to template relative to templates directory
        context: Primary context dictionary
        additional_context: Additional context to merge

    Returns:
        Rendered template string
    """
    env = get_jinja_env()
    template = env.get_template(template_path)

    # Build full context
    full_context = {
        'business': load_config().get('business', {}),
        'owner': load_config().get('owner', {}),
        'branding': load_config().get('branding', {}),
        'generated_at': datetime.now(),
    }
    full_context.update(context)

    if additional_context:
        full_context.update(additional_context)

    return template.render(**full_context)

def render_string_template(template_string: str, context: Dict[str, Any]) -> str:
    """
    Render a template from a string.

    Args:
        template_string: Template content as string
        context: Context dictionary

    Returns:
        Rendered string
    """
    env = get_jinja_env()
    template = env.from_string(template_string)

    # Add standard context
    full_context = {
        'business': load_config().get('business', {}),
        'owner': load_config().get('owner', {}),
        'branding': load_config().get('branding', {}),
        'generated_at': datetime.now(),
    }
    full_context.update(context)

    return template.render(**full_context)

def create_document_from_template(
    template_path: str,
    output_path: str,
    context: Dict[str, Any]
) -> Path:
    """
    Create a document file from a template.

    Args:
        template_path: Path to template
        output_path: Path for output file
        context: Context dictionary

    Returns:
        Path to created document
    """
    content = render_template(template_path, context)

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    with open(output, 'w') as f:
        f.write(content)

    return output

def list_templates(template_dir: str = "") -> list:
    """
    List available templates in a directory.

    Args:
        template_dir: Subdirectory within templates folder

    Returns:
        List of template filenames
    """
    base_path = get_base_path() / "templates"
    if template_dir:
        base_path = base_path / template_dir

    if not base_path.exists():
        return []

    templates = []
    for file in base_path.rglob("*"):
        if file.is_file() and not file.name.startswith('.'):
            templates.append(str(file.relative_to(get_base_path() / "templates")))

    return sorted(templates)
