"""
Formatting utilities
"""

import re
from datetime import datetime, timedelta
from typing import Union

from .config import load_config

def format_currency(
    amount: Union[int, float],
    currency_symbol: str = None,
    include_cents: bool = True
) -> str:
    """
    Format a number as currency.

    Args:
        amount: Amount to format
        currency_symbol: Currency symbol (uses config default if not provided)
        include_cents: Whether to include cents

    Returns:
        Formatted currency string
    """
    if currency_symbol is None:
        config = load_config()
        currency_symbol = config.get('pricing', {}).get('currency_symbol', '$')

    if include_cents:
        return f"{currency_symbol}{amount:,.2f}"
    else:
        return f"{currency_symbol}{amount:,.0f}"

def format_date(
    date: Union[datetime, str],
    format_str: str = None
) -> str:
    """
    Format a date according to business preferences.

    Args:
        date: Date to format (datetime or ISO string)
        format_str: Custom format string

    Returns:
        Formatted date string
    """
    if isinstance(date, str):
        date = datetime.fromisoformat(date)

    if format_str is None:
        config = load_config()
        format_str = config.get('defaults', {}).get('date_format', '%Y-%m-%d')

    return date.strftime(format_str)

def format_datetime(
    dt: Union[datetime, str],
    format_str: str = None
) -> str:
    """
    Format a datetime according to business preferences.

    Args:
        dt: Datetime to format
        format_str: Custom format string

    Returns:
        Formatted datetime string
    """
    if isinstance(dt, str):
        dt = datetime.fromisoformat(dt)

    if format_str is None:
        config = load_config()
        format_str = config.get('defaults', {}).get('datetime_format', '%Y-%m-%d %H:%M')

    return dt.strftime(format_str)

def format_duration(
    hours: float,
    compact: bool = False
) -> str:
    """
    Format duration in hours to human readable string.

    Args:
        hours: Number of hours
        compact: Use compact format

    Returns:
        Formatted duration string
    """
    if hours < 1:
        minutes = int(hours * 60)
        return f"{minutes}m" if compact else f"{minutes} minutes"
    elif hours < 24:
        if compact:
            return f"{hours:.1f}h"
        else:
            h = int(hours)
            m = int((hours - h) * 60)
            if m > 0:
                return f"{h} hours {m} minutes"
            return f"{h} hours"
    else:
        days = hours / 8  # Assuming 8-hour work days
        if compact:
            return f"{days:.1f}d"
        else:
            return f"{days:.1f} days"

def format_percentage(
    value: float,
    decimals: int = 1
) -> str:
    """
    Format a decimal as percentage.

    Args:
        value: Decimal value (0.5 = 50%)
        decimals: Number of decimal places

    Returns:
        Formatted percentage string
    """
    return f"{value * 100:.{decimals}f}%"

def slugify(text: str) -> str:
    """
    Convert text to URL-safe slug.

    Args:
        text: Text to slugify

    Returns:
        Slugified string
    """
    # Convert to lowercase
    slug = text.lower()

    # Replace spaces and underscores with hyphens
    slug = re.sub(r'[\s_]+', '-', slug)

    # Remove non-alphanumeric characters (except hyphens)
    slug = re.sub(r'[^a-z0-9-]', '', slug)

    # Remove multiple consecutive hyphens
    slug = re.sub(r'-+', '-', slug)

    # Remove leading/trailing hyphens
    slug = slug.strip('-')

    return slug

def format_phone(phone: str) -> str:
    """
    Format phone number consistently.

    Args:
        phone: Phone number string

    Returns:
        Formatted phone number
    """
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)

    # Format based on length
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    elif len(digits) == 11 and digits[0] == '1':
        return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
    else:
        return phone  # Return original if can't format

def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted size string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"

def truncate_text(
    text: str,
    max_length: int = 100,
    suffix: str = "..."
) -> str:
    """
    Truncate text to maximum length.

    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix

def format_list(
    items: list,
    conjunction: str = "and",
    oxford_comma: bool = True
) -> str:
    """
    Format a list as a grammatical string.

    Args:
        items: List of items
        conjunction: Conjunction word
        oxford_comma: Whether to use Oxford comma

    Returns:
        Formatted string
    """
    if not items:
        return ""
    elif len(items) == 1:
        return str(items[0])
    elif len(items) == 2:
        return f"{items[0]} {conjunction} {items[1]}"
    else:
        if oxford_comma:
            return f"{', '.join(str(i) for i in items[:-1])}, {conjunction} {items[-1]}"
        else:
            return f"{', '.join(str(i) for i in items[:-1])} {conjunction} {items[-1]}"

def camel_to_title(text: str) -> str:
    """
    Convert camelCase to Title Case.

    Args:
        text: camelCase text

    Returns:
        Title Case text
    """
    # Insert space before capital letters
    result = re.sub(r'([A-Z])', r' \1', text)
    return result.strip().title()
