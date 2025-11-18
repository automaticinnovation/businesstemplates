"""
Branding and styling utilities
"""

from pathlib import Path
from typing import Dict, Optional

from .config import load_config, get_base_path

def get_brand_colors() -> Dict[str, str]:
    """
    Get brand colors from configuration.

    Returns:
        Dictionary of color names to hex values
    """
    config = load_config()
    branding = config.get('branding', {})

    return {
        'primary': branding.get('primary_color', '#2563EB'),
        'secondary': branding.get('secondary_color', '#1E40AF'),
        'accent': branding.get('accent_color', '#10B981'),
        'text': branding.get('text_color', '#1F2937'),
        'background': branding.get('background_color', '#F9FAFB')
    }

def apply_branding(content: str) -> str:
    """
    Apply branding variables to content.

    Args:
        content: Content with branding placeholders

    Returns:
        Content with branding applied
    """
    config = load_config()
    branding = config.get('branding', {})
    business = config.get('business', {})

    replacements = {
        '{{PRIMARY_COLOR}}': branding.get('primary_color', '#2563EB'),
        '{{SECONDARY_COLOR}}': branding.get('secondary_color', '#1E40AF'),
        '{{ACCENT_COLOR}}': branding.get('accent_color', '#10B981'),
        '{{TEXT_COLOR}}': branding.get('text_color', '#1F2937'),
        '{{BACKGROUND_COLOR}}': branding.get('background_color', '#F9FAFB'),
        '{{FONT_HEADING}}': branding.get('font_heading', 'Inter'),
        '{{FONT_BODY}}': branding.get('font_body', 'Inter'),
        '{{BUSINESS_NAME}}': business.get('name', 'Your Business'),
        '{{BUSINESS_EMAIL}}': business.get('email', ''),
        '{{BUSINESS_PHONE}}': business.get('phone', ''),
        '{{BUSINESS_WEBSITE}}': business.get('website', ''),
    }

    for placeholder, value in replacements.items():
        content = content.replace(placeholder, str(value))

    return content

def generate_header(
    title: str,
    subtitle: str = None,
    include_logo: bool = True
) -> str:
    """
    Generate a branded header for documents.

    Args:
        title: Header title
        subtitle: Optional subtitle
        include_logo: Whether to include logo reference

    Returns:
        HTML/Markdown header string
    """
    config = load_config()
    business = config.get('business', {})
    branding = config.get('branding', {})

    header_parts = []

    if include_logo:
        logo_path = branding.get('logo_path', '')
        if logo_path:
            header_parts.append(f'![{business.get("name", "Logo")}]({logo_path})')

    header_parts.append(f'# {title}')

    if subtitle:
        header_parts.append(f'*{subtitle}*')

    header_parts.append(f'\n**{business.get("name", "")}**')
    header_parts.append(f'{business.get("email", "")} | {business.get("phone", "")}')

    return '\n\n'.join(header_parts)

def generate_footer() -> str:
    """
    Generate a branded footer for documents.

    Returns:
        HTML/Markdown footer string
    """
    config = load_config()
    business = config.get('business', {})

    return f"""
---

**{business.get('name', '')}**
{business.get('website', '')} | {business.get('email', '')} | {business.get('phone', '')}

*{business.get('tagline', '')}*
"""

def get_css_styles() -> str:
    """
    Get CSS styles with branding colors.

    Returns:
        CSS string
    """
    colors = get_brand_colors()
    config = load_config()
    branding = config.get('branding', {})

    return f"""
:root {{
    --primary-color: {colors['primary']};
    --secondary-color: {colors['secondary']};
    --accent-color: {colors['accent']};
    --text-color: {colors['text']};
    --background-color: {colors['background']};
    --font-heading: '{branding.get('font_heading', 'Inter')}', sans-serif;
    --font-body: '{branding.get('font_body', 'Inter')}', sans-serif;
}}

body {{
    font-family: var(--font-body);
    color: var(--text-color);
    background-color: var(--background-color);
    line-height: 1.6;
    margin: 0;
    padding: 20px;
}}

h1, h2, h3, h4, h5, h6 {{
    font-family: var(--font-heading);
    color: var(--primary-color);
    margin-top: 1.5em;
    margin-bottom: 0.5em;
}}

h1 {{ font-size: 2.5em; }}
h2 {{ font-size: 2em; }}
h3 {{ font-size: 1.5em; }}

a {{
    color: var(--primary-color);
    text-decoration: none;
}}

a:hover {{
    color: var(--secondary-color);
    text-decoration: underline;
}}

.accent {{
    color: var(--accent-color);
}}

.button {{
    display: inline-block;
    padding: 10px 20px;
    background-color: var(--primary-color);
    color: white;
    border-radius: 5px;
    text-decoration: none;
    font-weight: 600;
}}

.button:hover {{
    background-color: var(--secondary-color);
    text-decoration: none;
}}

.card {{
    background: white;
    border-radius: 8px;
    padding: 20px;
    margin: 10px 0;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}}

table {{
    width: 100%;
    border-collapse: collapse;
    margin: 20px 0;
}}

th, td {{
    padding: 12px;
    text-align: left;
    border-bottom: 1px solid #e5e7eb;
}}

th {{
    background-color: var(--primary-color);
    color: white;
    font-weight: 600;
}}

tr:hover {{
    background-color: #f3f4f6;
}}

.header {{
    text-align: center;
    padding: 40px 0;
    border-bottom: 3px solid var(--primary-color);
    margin-bottom: 30px;
}}

.footer {{
    text-align: center;
    padding: 20px 0;
    margin-top: 40px;
    border-top: 1px solid #e5e7eb;
    font-size: 0.9em;
    color: #6b7280;
}}
"""

def get_email_styles() -> str:
    """
    Get inline-safe CSS styles for emails.

    Returns:
        CSS string suitable for email
    """
    colors = get_brand_colors()
    config = load_config()
    branding = config.get('branding', {})

    return f"""
body {{
    font-family: {branding.get('font_body', 'Arial')}, sans-serif;
    color: {colors['text']};
    background-color: {colors['background']};
    line-height: 1.6;
    margin: 0;
    padding: 20px;
}}
h1, h2, h3 {{
    color: {colors['primary']};
}}
a {{
    color: {colors['primary']};
}}
.button {{
    display: inline-block;
    padding: 12px 24px;
    background-color: {colors['primary']};
    color: white;
    border-radius: 5px;
    text-decoration: none;
    font-weight: bold;
}}
"""

def create_letterhead(
    output_path: str,
    title: str = ""
) -> str:
    """
    Create a letterhead document template.

    Args:
        output_path: Path to save letterhead
        title: Document title

    Returns:
        Path to created letterhead
    """
    config = load_config()
    business = config.get('business', {})
    branding = config.get('branding', {})

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{title or business.get('name', 'Document')}</title>
    <style>
    {get_css_styles()}
    </style>
</head>
<body>
    <div class="header">
        <h1>{business.get('name', '')}</h1>
        <p>{business.get('tagline', '')}</p>
        <p>{business.get('email', '')} | {business.get('phone', '')} | {business.get('website', '')}</p>
    </div>

    <div class="content">
        {'<h2>' + title + '</h2>' if title else ''}
        <!-- Content goes here -->
    </div>

    <div class="footer">
        <p>{business.get('legal_name', business.get('name', ''))}</p>
        <p>{business.get('address', {}).get('street', '')}, {business.get('address', {}).get('city', '')}, {business.get('address', {}).get('state', '')} {business.get('address', {}).get('zip', '')}</p>
    </div>
</body>
</html>
"""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    with open(output, 'w') as f:
        f.write(html)

    return str(output)
