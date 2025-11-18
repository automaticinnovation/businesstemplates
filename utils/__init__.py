"""
Business Automation Templates - Shared Utilities
"""

from .config import load_config, get_config_value, save_config
from .templates import render_template, load_template
from .file_ops import (
    ensure_directory,
    create_project_structure,
    copy_template_files,
    create_zip_package,
    get_project_path
)
from .branding import apply_branding, get_brand_colors, generate_header
from .email_utils import send_email, create_email_from_template
from .integrations import (
    GoogleDriveClient,
    ProjectManagementClient,
    get_integration_client
)
from .validators import (
    validate_email,
    validate_project_name,
    validate_config,
    ValidationError
)
from .formatters import (
    format_currency,
    format_date,
    format_duration,
    slugify
)

__all__ = [
    'load_config',
    'get_config_value',
    'save_config',
    'render_template',
    'load_template',
    'ensure_directory',
    'create_project_structure',
    'copy_template_files',
    'create_zip_package',
    'get_project_path',
    'apply_branding',
    'get_brand_colors',
    'generate_header',
    'send_email',
    'create_email_from_template',
    'GoogleDriveClient',
    'ProjectManagementClient',
    'get_integration_client',
    'validate_email',
    'validate_project_name',
    'validate_config',
    'ValidationError',
    'format_currency',
    'format_date',
    'format_duration',
    'slugify'
]
