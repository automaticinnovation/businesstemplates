"""
Email utilities
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime

from .config import load_config
from .templates import render_string_template

def send_email(
    to: str,
    subject: str,
    body: str,
    html_body: str = None,
    attachments: List[str] = None,
    cc: List[str] = None,
    bcc: List[str] = None,
    reply_to: str = None
) -> bool:
    """
    Send an email.

    Args:
        to: Recipient email address
        subject: Email subject
        body: Plain text body
        html_body: Optional HTML body
        attachments: List of file paths to attach
        cc: CC recipients
        bcc: BCC recipients
        reply_to: Reply-to address

    Returns:
        True if sent successfully

    Raises:
        Exception: If sending fails
    """
    config = load_config()
    email_config = config.get('integrations', {}).get('email', {})

    # Get credentials
    username = email_config.get('username', '')
    password = os.getenv('EMAIL_PASSWORD', '')

    if not username or not password:
        raise ValueError("Email credentials not configured. Set EMAIL_PASSWORD environment variable.")

    # Create message
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = f"{email_config.get('from_name', '')} <{email_config.get('from_email', username)}>"
    msg['To'] = to

    if cc:
        msg['Cc'] = ', '.join(cc)

    if reply_to:
        msg['Reply-To'] = reply_to

    # Add body
    msg.attach(MIMEText(body, 'plain'))

    if html_body:
        msg.attach(MIMEText(html_body, 'html'))

    # Add attachments
    if attachments:
        for file_path in attachments:
            path = Path(file_path)
            if path.exists():
                with open(path, 'rb') as f:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename="{path.name}"'
                    )
                    msg.attach(part)

    # Get all recipients
    recipients = [to]
    if cc:
        recipients.extend(cc)
    if bcc:
        recipients.extend(bcc)

    # Send email
    smtp_server = email_config.get('smtp_server', 'smtp.gmail.com')
    smtp_port = email_config.get('smtp_port', 587)

    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(username, password)
        server.sendmail(msg['From'], recipients, msg.as_string())

    return True

def create_email_from_template(
    template_name: str,
    context: Dict,
    to: str,
    subject: str = None
) -> Dict:
    """
    Create an email from a template.

    Args:
        template_name: Name of email template
        context: Context for template rendering
        to: Recipient email
        subject: Optional subject override

    Returns:
        Dictionary with email fields ready to send
    """
    from .templates import render_template

    # Render template
    body = render_template(
        f"communication_templates/email/{template_name}.md",
        context
    )

    # Extract subject from template if not provided
    if not subject and body.startswith('Subject:'):
        lines = body.split('\n')
        subject = lines[0].replace('Subject:', '').strip()
        body = '\n'.join(lines[1:]).strip()

    # Create HTML version
    import markdown
    html_body = markdown.markdown(body)

    # Apply branding
    from .branding import get_email_styles
    config = load_config()
    business = config.get('business', {})

    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>{get_email_styles()}</style>
    </head>
    <body>
        {html_body}
        <hr>
        <p style="font-size: 12px; color: #666;">
            {business.get('name', '')} | {business.get('email', '')} | {business.get('website', '')}
        </p>
    </body>
    </html>
    """

    return {
        'to': to,
        'subject': subject,
        'body': body,
        'html_body': html_body
    }

def preview_email(
    template_name: str,
    context: Dict,
    output_path: str = None
) -> str:
    """
    Preview an email template without sending.

    Args:
        template_name: Name of email template
        context: Context for template rendering
        output_path: Optional path to save HTML preview

    Returns:
        HTML preview string
    """
    email_data = create_email_from_template(
        template_name,
        context,
        "preview@example.com"
    )

    if output_path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w') as f:
            f.write(email_data['html_body'])

    return email_data['html_body']

def queue_email(
    to: str,
    subject: str,
    body: str,
    send_at: datetime = None,
    **kwargs
) -> str:
    """
    Queue an email for later sending.

    Args:
        to: Recipient email
        subject: Email subject
        body: Email body
        send_at: When to send (None for immediate)
        **kwargs: Additional email parameters

    Returns:
        Queue ID
    """
    import json
    import uuid
    from .config import get_base_path

    queue_id = str(uuid.uuid4())[:8]
    queue_dir = get_base_path() / "data" / "email_queue"
    queue_dir.mkdir(parents=True, exist_ok=True)

    email_data = {
        'id': queue_id,
        'to': to,
        'subject': subject,
        'body': body,
        'send_at': send_at.isoformat() if send_at else None,
        'created_at': datetime.now().isoformat(),
        'status': 'queued',
        **kwargs
    }

    queue_file = queue_dir / f"{queue_id}.json"
    with open(queue_file, 'w') as f:
        json.dump(email_data, f, indent=2)

    return queue_id

def process_email_queue() -> int:
    """
    Process queued emails that are ready to send.

    Returns:
        Number of emails sent
    """
    import json
    from .config import get_base_path

    queue_dir = get_base_path() / "data" / "email_queue"
    if not queue_dir.exists():
        return 0

    sent_count = 0
    now = datetime.now()

    for queue_file in queue_dir.glob("*.json"):
        with open(queue_file, 'r') as f:
            email_data = json.load(f)

        if email_data['status'] != 'queued':
            continue

        # Check if it's time to send
        send_at = email_data.get('send_at')
        if send_at:
            send_time = datetime.fromisoformat(send_at)
            if send_time > now:
                continue

        try:
            # Send the email
            send_email(
                to=email_data['to'],
                subject=email_data['subject'],
                body=email_data['body'],
                html_body=email_data.get('html_body'),
                attachments=email_data.get('attachments'),
                cc=email_data.get('cc'),
                bcc=email_data.get('bcc')
            )

            # Update status
            email_data['status'] = 'sent'
            email_data['sent_at'] = datetime.now().isoformat()

            with open(queue_file, 'w') as f:
                json.dump(email_data, f, indent=2)

            sent_count += 1

        except Exception as e:
            # Mark as failed
            email_data['status'] = 'failed'
            email_data['error'] = str(e)

            with open(queue_file, 'w') as f:
                json.dump(email_data, f, indent=2)

    return sent_count

def get_email_templates() -> List[Dict]:
    """
    Get list of available email templates.

    Returns:
        List of template info dictionaries
    """
    from .config import get_base_path

    templates_dir = get_base_path() / "templates" / "communication_templates" / "email"
    if not templates_dir.exists():
        return []

    templates = []
    for template_file in templates_dir.glob("*.md"):
        templates.append({
            'name': template_file.stem,
            'path': str(template_file),
            'category': 'email'
        })

    return sorted(templates, key=lambda x: x['name'])
