"""
Validation utilities
"""

import re
from pathlib import Path
from typing import List, Optional

class ValidationError(Exception):
    """Custom exception for validation errors."""

    def __init__(self, message: str, field: str = None):
        self.message = message
        self.field = field
        super().__init__(message)

def validate_email(email: str) -> bool:
    """
    Validate email address format.

    Args:
        email: Email address to validate

    Returns:
        True if valid

    Raises:
        ValidationError: If email is invalid
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if not email:
        raise ValidationError("Email is required", "email")

    if not re.match(pattern, email):
        raise ValidationError(f"Invalid email format: {email}", "email")

    return True

def validate_project_name(name: str) -> bool:
    """
    Validate project name.

    Args:
        name: Project name to validate

    Returns:
        True if valid

    Raises:
        ValidationError: If name is invalid
    """
    if not name:
        raise ValidationError("Project name is required", "project_name")

    if len(name) < 2:
        raise ValidationError("Project name must be at least 2 characters", "project_name")

    if len(name) > 100:
        raise ValidationError("Project name must be less than 100 characters", "project_name")

    # Check for invalid characters
    if re.search(r'[<>:"/\\|?*]', name):
        raise ValidationError(
            "Project name contains invalid characters: < > : \" / \\ | ? *",
            "project_name"
        )

    return True

def validate_phone(phone: str) -> bool:
    """
    Validate phone number format.

    Args:
        phone: Phone number to validate

    Returns:
        True if valid

    Raises:
        ValidationError: If phone is invalid
    """
    # Remove common formatting characters
    digits = re.sub(r'[\s\-\(\)\+\.]', '', phone)

    if not digits.isdigit():
        raise ValidationError("Phone number must contain only digits", "phone")

    if len(digits) < 10 or len(digits) > 15:
        raise ValidationError("Phone number must be between 10 and 15 digits", "phone")

    return True

def validate_url(url: str) -> bool:
    """
    Validate URL format.

    Args:
        url: URL to validate

    Returns:
        True if valid

    Raises:
        ValidationError: If URL is invalid
    """
    pattern = r'^https?://[^\s<>"{}|\\^`\[\]]+'

    if not url:
        raise ValidationError("URL is required", "url")

    if not re.match(pattern, url):
        raise ValidationError(f"Invalid URL format: {url}", "url")

    return True

def validate_config(config: dict) -> List[str]:
    """
    Validate business configuration.

    Args:
        config: Configuration dictionary

    Returns:
        List of validation errors (empty if valid)
    """
    errors = []

    # Required business fields
    required_business = ['name', 'email']
    business = config.get('business', {})

    for field in required_business:
        if not business.get(field):
            errors.append(f"Business {field} is required")

    # Validate email if present
    if business.get('email'):
        try:
            validate_email(business['email'])
        except ValidationError as e:
            errors.append(f"Business email: {e.message}")

    # Required owner fields
    required_owner = ['name', 'email']
    owner = config.get('owner', {})

    for field in required_owner:
        if not owner.get(field):
            errors.append(f"Owner {field} is required")

    # Validate owner email if present
    if owner.get('email'):
        try:
            validate_email(owner['email'])
        except ValidationError as e:
            errors.append(f"Owner email: {e.message}")

    # Validate pricing
    pricing = config.get('pricing', {})
    if pricing.get('hourly_rate'):
        rate = pricing['hourly_rate']
        if not isinstance(rate, (int, float)) or rate <= 0:
            errors.append("Hourly rate must be a positive number")

    # Validate branding colors
    branding = config.get('branding', {})
    color_pattern = r'^#[0-9A-Fa-f]{6}$'

    for color_field in ['primary_color', 'secondary_color', 'accent_color']:
        color = branding.get(color_field, '')
        if color and not re.match(color_pattern, color):
            errors.append(f"Invalid {color_field} format (use #RRGGBB)")

    return errors

def validate_required_fields(data: dict, required: List[str], context: str = "") -> List[str]:
    """
    Validate that required fields are present.

    Args:
        data: Data dictionary to validate
        required: List of required field names
        context: Context for error messages

    Returns:
        List of missing fields
    """
    missing = []

    for field in required:
        if field not in data or not data[field]:
            field_name = f"{context}.{field}" if context else field
            missing.append(field_name)

    return missing

def validate_file_exists(file_path: str) -> bool:
    """
    Validate that a file exists.

    Args:
        file_path: Path to file

    Returns:
        True if file exists

    Raises:
        ValidationError: If file doesn't exist
    """
    path = Path(file_path)

    if not path.exists():
        raise ValidationError(f"File not found: {file_path}", "file_path")

    if not path.is_file():
        raise ValidationError(f"Not a file: {file_path}", "file_path")

    return True

def validate_directory_exists(dir_path: str) -> bool:
    """
    Validate that a directory exists.

    Args:
        dir_path: Path to directory

    Returns:
        True if directory exists

    Raises:
        ValidationError: If directory doesn't exist
    """
    path = Path(dir_path)

    if not path.exists():
        raise ValidationError(f"Directory not found: {dir_path}", "directory")

    if not path.is_dir():
        raise ValidationError(f"Not a directory: {dir_path}", "directory")

    return True

def validate_date_format(date_str: str, format_str: str = "%Y-%m-%d") -> bool:
    """
    Validate date string format.

    Args:
        date_str: Date string to validate
        format_str: Expected format

    Returns:
        True if valid

    Raises:
        ValidationError: If date format is invalid
    """
    from datetime import datetime

    try:
        datetime.strptime(date_str, format_str)
        return True
    except ValueError:
        raise ValidationError(
            f"Invalid date format: {date_str} (expected {format_str})",
            "date"
        )
