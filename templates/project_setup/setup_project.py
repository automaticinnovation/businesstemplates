#!/usr/bin/env python3
"""
Client Project Setup Automation

Automates the complete setup of a new client project including:
- Local folder structure
- Git repository initialization
- Google Drive folder with permissions
- Project management board with phases
- Project documentation
- Welcome email to client
- Tracking entry

Usage:
    python setup_project.py --config project_config.yaml
    python setup_project.py --client "Acme Corp" --type workflow --email "client@acme.com"
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path
from datetime import datetime, timedelta
import yaml

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.config import load_config, save_project_config, get_base_path
from utils.file_ops import create_project_structure, ensure_directory, copy_template_files
from utils.templates import render_template, create_document_from_template
from utils.email_utils import send_email, create_email_from_template
from utils.integrations import GoogleDriveClient, ProjectManagementClient
from utils.validators import validate_email, validate_project_name, ValidationError
from utils.formatters import slugify, format_date, format_currency

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

console = Console()

def load_project_config_file(config_path: str) -> dict:
    """Load project configuration from YAML file."""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def validate_project_config(config: dict) -> list:
    """Validate project configuration."""
    errors = []

    # Required fields
    required = ['client_name', 'project_type', 'client_email']
    for field in required:
        if not config.get(field):
            errors.append(f"Missing required field: {field}")

    # Validate email
    if config.get('client_email'):
        try:
            validate_email(config['client_email'])
        except ValidationError as e:
            errors.append(str(e))

    # Validate project name
    if config.get('client_name'):
        try:
            validate_project_name(config['client_name'])
        except ValidationError as e:
            errors.append(str(e))

    # Validate project type
    business_config = load_config()
    valid_types = list(business_config.get('project_types', {}).keys())
    if config.get('project_type') and config['project_type'] not in valid_types:
        errors.append(f"Invalid project type. Must be one of: {', '.join(valid_types)}")

    return errors

def create_local_structure(project_name: str, project_type: str, base_path: str = None) -> Path:
    """Create local folder structure for project."""
    console.print("[blue]Creating local folder structure...[/blue]")

    project_path = create_project_structure(
        project_name,
        base_path=base_path,
        project_type=project_type
    )

    console.print(f"  [green]✓[/green] Created project folder: {project_path}")
    return project_path

def initialize_git_repo(project_path: Path, project_name: str) -> bool:
    """Initialize Git repository with standard files."""
    console.print("[blue]Initializing Git repository...[/blue]")

    # Create .gitignore
    gitignore_content = """# Environment
.env
.venv
venv/
env/
*.pyc
__pycache__/

# Credentials and secrets
*credentials*.json
*secret*
*.pem
*.key

# Logs
*.log
logs/

# OS files
.DS_Store
Thumbs.db

# IDE
.vscode/
.idea/

# Backups
*.bak
backups/

# Temporary files
*.tmp
temp/
"""

    gitignore_path = project_path / ".gitignore"
    with open(gitignore_path, 'w') as f:
        f.write(gitignore_content)

    # Create README
    business_config = load_config()
    readme_content = f"""# {project_name}

## Project Overview

This project was set up by {business_config.get('business', {}).get('name', 'Your Business')}.

## Folder Structure

- `01_Discovery/` - Discovery documents, requirements, notes
- `02_Planning/` - Project plans, timelines, specifications
- `03_Development/` - Source code, scripts, configurations
- `04_Testing/` - Test cases, test data, test results
- `05_Deployment/` - Deployment scripts, production configs
- `06_Documentation/` - User guides, technical docs
- `07_Client_Communications/` - Emails, meeting notes
- `08_Deliverables/` - Final deliverables for client

## Contact

{business_config.get('owner', {}).get('name', '')}
{business_config.get('owner', {}).get('email', '')}

---
*Generated on {datetime.now().strftime('%Y-%m-%d')}*
"""

    readme_path = project_path / "README.md"
    with open(readme_path, 'w') as f:
        f.write(readme_content)

    # Initialize Git
    try:
        subprocess.run(['git', 'init'], cwd=project_path, check=True, capture_output=True)
        subprocess.run(['git', 'add', '.'], cwd=project_path, check=True, capture_output=True)
        subprocess.run(
            ['git', 'commit', '-m', 'Initial project setup'],
            cwd=project_path,
            check=True,
            capture_output=True
        )
        console.print("  [green]✓[/green] Git repository initialized")
        return True
    except subprocess.CalledProcessError as e:
        console.print(f"  [yellow]![/yellow] Git initialization failed: {e}")
        return False
    except FileNotFoundError:
        console.print("  [yellow]![/yellow] Git not installed, skipping repository initialization")
        return False

def setup_google_drive(project_name: str, client_email: str) -> dict:
    """Create Google Drive folder structure and share with client."""
    console.print("[blue]Setting up Google Drive folder...[/blue]")

    try:
        drive_client = GoogleDriveClient()

        # Create project folder structure
        folders = drive_client.create_project_folder(project_name)
        console.print(f"  [green]✓[/green] Created Drive folder structure")

        # Share with client
        if client_email:
            drive_client.share_folder(folders['root'], client_email, role='writer')
            console.print(f"  [green]✓[/green] Shared with {client_email}")

        return folders

    except Exception as e:
        console.print(f"  [yellow]![/yellow] Google Drive setup failed: {e}")
        return {}

def create_pm_board(project_name: str, project_type: str) -> str:
    """Create project management board with phases."""
    console.print("[blue]Creating project management board...[/blue]")

    try:
        pm_client = ProjectManagementClient()

        project_id = pm_client.create_project_from_template(project_name, project_type)
        console.print(f"  [green]✓[/green] Created project board")

        return project_id

    except Exception as e:
        console.print(f"  [yellow]![/yellow] Project board creation failed: {e}")
        return ""

def generate_project_documents(
    project_path: Path,
    project_config: dict
) -> list:
    """Generate initial project documentation."""
    console.print("[blue]Generating project documentation...[/blue]")

    created_files = []
    business_config = load_config()
    project_type_config = business_config.get('project_types', {}).get(
        project_config['project_type'], {}
    )

    # Context for templates
    context = {
        'project': project_config,
        'project_type': project_type_config,
        'start_date': datetime.now(),
        'end_date': datetime.now() + timedelta(
            weeks=project_type_config.get('typical_duration_weeks', 4)
        )
    }

    # Generate project brief
    try:
        brief_path = create_document_from_template(
            'project_setup/templates/project_brief.md',
            str(project_path / "01_Discovery" / "project_brief.md"),
            context
        )
        created_files.append(brief_path)
        console.print("  [green]✓[/green] Project brief")
    except Exception as e:
        console.print(f"  [yellow]![/yellow] Project brief failed: {e}")

    # Generate kickoff checklist
    try:
        checklist_path = create_document_from_template(
            'project_setup/templates/kickoff_checklist.md',
            str(project_path / "01_Discovery" / "kickoff_checklist.md"),
            context
        )
        created_files.append(checklist_path)
        console.print("  [green]✓[/green] Kickoff checklist")
    except Exception as e:
        console.print(f"  [yellow]![/yellow] Kickoff checklist failed: {e}")

    # Generate timeline
    try:
        timeline_path = create_document_from_template(
            'project_setup/templates/project_timeline.md',
            str(project_path / "02_Planning" / "project_timeline.md"),
            context
        )
        created_files.append(timeline_path)
        console.print("  [green]✓[/green] Project timeline")
    except Exception as e:
        console.print(f"  [yellow]![/yellow] Project timeline failed: {e}")

    return created_files

def create_project_config_file(
    project_path: Path,
    project_config: dict,
    drive_folders: dict,
    pm_project_id: str
) -> Path:
    """Create project configuration file."""
    console.print("[blue]Creating project configuration...[/blue]")

    # Build complete project config
    full_config = {
        'project': {
            'name': project_config['client_name'],
            'type': project_config['project_type'],
            'created_at': datetime.now().isoformat(),
            'status': 'active'
        },
        'client': {
            'name': project_config['client_name'],
            'email': project_config['client_email'],
            'contact_name': project_config.get('client_contact', ''),
            'phone': project_config.get('client_phone', '')
        },
        'integrations': {
            'google_drive': {
                'folders': drive_folders
            },
            'project_management': {
                'project_id': pm_project_id
            }
        },
        'timeline': {
            'start_date': datetime.now().strftime('%Y-%m-%d'),
            'estimated_weeks': load_config().get('project_types', {}).get(
                project_config['project_type'], {}
            ).get('typical_duration_weeks', 4)
        },
        'billing': {
            'rate_type': project_config.get('rate_type', 'project'),
            'amount': project_config.get('project_fee', 0),
            'hours_estimated': project_config.get('hours_estimated', 0)
        }
    }

    config_path = project_path / "project_config.yaml"
    with open(config_path, 'w') as f:
        yaml.dump(full_config, f, default_flow_style=False, sort_keys=False)

    console.print("  [green]✓[/green] Project configuration saved")
    return config_path

def send_welcome_email(project_config: dict) -> bool:
    """Send welcome email to client."""
    console.print("[blue]Sending welcome email...[/blue]")

    try:
        business_config = load_config()
        project_type_config = business_config.get('project_types', {}).get(
            project_config['project_type'], {}
        )

        context = {
            'client_name': project_config.get('client_contact', project_config['client_name']),
            'project_name': project_config['client_name'],
            'project_type': project_type_config.get('name', project_config['project_type']),
            'calendar_link': business_config.get('owner', {}).get('calendar_link', ''),
            'owner_name': business_config.get('owner', {}).get('name', ''),
            'business_name': business_config.get('business', {}).get('name', '')
        }

        email_data = create_email_from_template(
            'welcome_email',
            context,
            project_config['client_email']
        )

        send_email(
            to=email_data['to'],
            subject=f"Welcome to Your {project_type_config.get('name', '')} Project!",
            body=email_data['body'],
            html_body=email_data['html_body']
        )

        console.print("  [green]✓[/green] Welcome email sent")
        return True

    except Exception as e:
        console.print(f"  [yellow]![/yellow] Welcome email failed: {e}")
        return False

def add_to_tracking(project_config: dict, project_path: Path) -> bool:
    """Add project to business tracking system."""
    console.print("[blue]Adding to project tracking...[/blue]")

    try:
        tracking_path = get_base_path() / "data" / "projects" / "tracking.yaml"

        # Load existing tracking data
        if tracking_path.exists():
            with open(tracking_path, 'r') as f:
                tracking = yaml.safe_load(f) or {'projects': []}
        else:
            tracking = {'projects': []}

        # Add new project
        business_config = load_config()
        project_type_config = business_config.get('project_types', {}).get(
            project_config['project_type'], {}
        )

        tracking['projects'].append({
            'id': slugify(project_config['client_name']),
            'name': project_config['client_name'],
            'type': project_config['project_type'],
            'client_email': project_config['client_email'],
            'status': 'active',
            'created_at': datetime.now().isoformat(),
            'path': str(project_path),
            'estimated_value': project_type_config.get('base_price', 0)
        })

        # Save tracking data
        tracking_path.parent.mkdir(parents=True, exist_ok=True)
        with open(tracking_path, 'w') as f:
            yaml.dump(tracking, f, default_flow_style=False)

        console.print("  [green]✓[/green] Added to tracking")
        return True

    except Exception as e:
        console.print(f"  [yellow]![/yellow] Tracking update failed: {e}")
        return False

def setup_project(project_config: dict, options: dict = None) -> dict:
    """
    Run complete project setup.

    Args:
        project_config: Project configuration dictionary
        options: Optional settings (skip_email, skip_drive, etc.)

    Returns:
        Dictionary with setup results
    """
    options = options or {}
    results = {
        'success': True,
        'project_path': None,
        'errors': [],
        'warnings': []
    }

    # Validate configuration
    errors = validate_project_config(project_config)
    if errors:
        results['success'] = False
        results['errors'] = errors
        return results

    project_name = project_config['client_name']
    project_type = project_config['project_type']

    console.print(Panel(
        f"[bold]Setting up project: {project_name}[/bold]\n"
        f"Type: {project_type}",
        title="Project Setup",
        border_style="blue"
    ))

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:

        task = progress.add_task("Setting up project...", total=None)

        # 1. Create local structure
        project_path = create_local_structure(
            project_name,
            project_type,
            options.get('base_path')
        )
        results['project_path'] = project_path

        # 2. Initialize Git
        if not options.get('skip_git'):
            initialize_git_repo(project_path, project_name)

        # 3. Setup Google Drive
        drive_folders = {}
        if not options.get('skip_drive'):
            drive_folders = setup_google_drive(
                project_name,
                project_config['client_email']
            )

        # 4. Create PM board
        pm_project_id = ""
        if not options.get('skip_pm'):
            pm_project_id = create_pm_board(project_name, project_type)

        # 5. Generate documents
        generate_project_documents(project_path, project_config)

        # 6. Create project config file
        create_project_config_file(
            project_path,
            project_config,
            drive_folders,
            pm_project_id
        )

        # 7. Send welcome email
        if not options.get('skip_email'):
            send_welcome_email(project_config)

        # 8. Add to tracking
        add_to_tracking(project_config, project_path)

        progress.update(task, completed=True)

    # Print summary
    console.print("\n")
    console.print(Panel(
        f"[bold green]Project setup complete![/bold green]\n\n"
        f"Project Path: {project_path}\n"
        f"Next Steps:\n"
        f"  1. Review generated documents in 01_Discovery\n"
        f"  2. Schedule kickoff call with client\n"
        f"  3. Complete kickoff checklist",
        title="Setup Complete",
        border_style="green"
    ))

    return results

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Set up a new client project with all necessary infrastructure"
    )

    # Config file option
    parser.add_argument(
        '--config',
        help="Path to project configuration YAML file"
    )

    # Individual options
    parser.add_argument('--client', help="Client/project name")
    parser.add_argument('--type', dest='project_type', help="Project type")
    parser.add_argument('--email', help="Client email address")
    parser.add_argument('--contact', help="Client contact name")
    parser.add_argument('--phone', help="Client phone number")
    parser.add_argument('--fee', type=float, help="Project fee")
    parser.add_argument('--hours', type=float, help="Estimated hours")

    # Skip options
    parser.add_argument('--skip-email', action='store_true', help="Skip welcome email")
    parser.add_argument('--skip-drive', action='store_true', help="Skip Google Drive setup")
    parser.add_argument('--skip-pm', action='store_true', help="Skip project management board")
    parser.add_argument('--skip-git', action='store_true', help="Skip Git initialization")

    # Output options
    parser.add_argument('--base-path', help="Base path for project folder")

    args = parser.parse_args()

    # Load configuration
    if args.config:
        project_config = load_project_config_file(args.config)
    else:
        project_config = {
            'client_name': args.client,
            'project_type': args.project_type,
            'client_email': args.email,
            'client_contact': args.contact,
            'client_phone': args.phone,
            'project_fee': args.fee,
            'hours_estimated': args.hours
        }

    # Check required fields
    if not project_config.get('client_name'):
        console.print("[red]Error: Client name is required[/red]")
        console.print("Use --client or provide a --config file")
        sys.exit(1)

    if not project_config.get('project_type'):
        # Show available types
        business_config = load_config()
        types = list(business_config.get('project_types', {}).keys())
        console.print("[red]Error: Project type is required[/red]")
        console.print(f"Available types: {', '.join(types)}")
        sys.exit(1)

    if not project_config.get('client_email'):
        console.print("[red]Error: Client email is required[/red]")
        sys.exit(1)

    # Setup options
    options = {
        'skip_email': args.skip_email,
        'skip_drive': args.skip_drive,
        'skip_pm': args.skip_pm,
        'skip_git': args.skip_git,
        'base_path': args.base_path
    }

    # Run setup
    results = setup_project(project_config, options)

    if not results['success']:
        console.print("\n[red]Setup failed with errors:[/red]")
        for error in results['errors']:
            console.print(f"  - {error}")
        sys.exit(1)

if __name__ == "__main__":
    main()
