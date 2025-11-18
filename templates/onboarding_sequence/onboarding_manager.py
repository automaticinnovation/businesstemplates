#!/usr/bin/env python3
"""
Client Onboarding Sequence Manager

Manages automated onboarding workflow including:
- Email sequences
- Information collection
- Progress tracking
- Automated reminders

Usage:
    python onboarding_manager.py --client "Client Name" --email "client@email.com"
    python onboarding_manager.py --status
"""

import os
import sys
import argparse
import json
from pathlib import Path
from datetime import datetime, timedelta
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.config import load_config, get_base_path
from utils.email_utils import send_email, queue_email
from utils.formatters import format_date, slugify

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

class OnboardingManager:
    """Manage client onboarding sequences."""

    def __init__(self):
        self.business_config = load_config()
        self.data_path = get_base_path() / "data" / "onboarding"
        self.data_path.mkdir(parents=True, exist_ok=True)

        # Email sequence definition
        self.email_sequence = [
            {
                'id': 'welcome',
                'name': 'Welcome Email',
                'delay_days': 0,
                'subject': 'Welcome to {business_name}!',
                'template': 'onboarding_welcome'
            },
            {
                'id': 'info_request',
                'name': 'Information Request',
                'delay_days': 1,
                'subject': 'Quick questions to get started',
                'template': 'onboarding_info_request'
            },
            {
                'id': 'credentials',
                'name': 'Credential Collection',
                'delay_days': 2,
                'subject': 'System access for your project',
                'template': 'onboarding_credentials'
            },
            {
                'id': 'kickoff_prep',
                'name': 'Kickoff Preparation',
                'delay_days': 4,
                'subject': 'Preparing for our kickoff call',
                'template': 'onboarding_kickoff_prep'
            }
        ]

        # Onboarding checklist items
        self.checklist_items = [
            {'id': 'contract', 'name': 'Contract signed', 'required': True},
            {'id': 'deposit', 'name': 'Deposit received', 'required': True},
            {'id': 'questionnaire', 'name': 'Questionnaire completed', 'required': True},
            {'id': 'credentials', 'name': 'System credentials provided', 'required': True},
            {'id': 'kickoff_scheduled', 'name': 'Kickoff call scheduled', 'required': True},
            {'id': 'stakeholders', 'name': 'Stakeholders identified', 'required': False},
            {'id': 'documentation', 'name': 'Existing documentation shared', 'required': False}
        ]

    def start_onboarding(self, client_name: str, email: str, project_type: str = 'workflow'):
        """Start onboarding sequence for a new client."""
        client_id = slugify(client_name)

        # Create onboarding record
        onboarding = {
            'client_id': client_id,
            'client_name': client_name,
            'email': email,
            'project_type': project_type,
            'started_at': datetime.now().isoformat(),
            'status': 'active',
            'emails_sent': [],
            'checklist': {item['id']: False for item in self.checklist_items},
            'collected_info': {}
        }

        # Save onboarding record
        record_path = self.data_path / f"{client_id}.yaml"
        with open(record_path, 'w') as f:
            yaml.dump(onboarding, f, default_flow_style=False)

        console.print(f"[green]✓[/green] Started onboarding for {client_name}")

        # Queue email sequence
        self._queue_email_sequence(onboarding)

        return onboarding

    def _queue_email_sequence(self, onboarding: dict):
        """Queue all emails in the sequence."""
        start_date = datetime.now()

        for email_config in self.email_sequence:
            send_at = start_date + timedelta(days=email_config['delay_days'])

            context = {
                'client_name': onboarding['client_name'],
                'business_name': self.business_config.get('business', {}).get('name', ''),
                'owner_name': self.business_config.get('owner', {}).get('name', ''),
                'calendar_link': self.business_config.get('owner', {}).get('calendar_link', '')
            }

            subject = email_config['subject'].format(**context)

            # Get email body (simplified - would use template in production)
            body = self._get_email_body(email_config['id'], context)

            queue_email(
                to=onboarding['email'],
                subject=subject,
                body=body,
                send_at=send_at
            )

            console.print(f"  [blue]📧[/blue] Queued: {email_config['name']} for {format_date(send_at)}")

    def _get_email_body(self, email_id: str, context: dict) -> str:
        """Get email body for sequence email."""
        templates = {
            'onboarding_welcome': f"""Hi {context['client_name']},

Welcome! I'm thrilled to have you on board and excited to get started on your project.

Over the next few days, I'll send you a few emails to gather the information I need to make your project a success.

Here's what to expect:
1. A brief questionnaire about your needs
2. Instructions for sharing system access
3. Details for our kickoff call

If you have any questions in the meantime, just reply to this email.

Looking forward to working together!

{context['owner_name']}
{context['business_name']}""",

            'onboarding_info_request': f"""Hi {context['client_name']},

To ensure I fully understand your needs, please take 5 minutes to answer these questions:

1. What's the #1 outcome you want from this project?
2. Who else will be involved in this project?
3. Are there any deadlines I should know about?
4. What does success look like to you?

Just reply to this email with your answers.

Thanks!
{context['owner_name']}""",

            'onboarding_credentials': f"""Hi {context['client_name']},

To get started on your project, I'll need access to your systems.

Please provide:
- Admin access or API credentials for each system we're integrating
- Any relevant documentation
- Test/sandbox environment access (if available)

For security, please use a password manager sharing feature or a secure file sharing service.

Let me know if you have any questions about what's needed!

{context['owner_name']}""",

            'onboarding_kickoff_prep': f"""Hi {context['client_name']},

Our kickoff call is coming up! Here's how to prepare:

Before the call:
- [ ] Confirm you've shared all necessary system access
- [ ] Identify any stakeholders who should join
- [ ] Prepare any questions you have

During our call, we'll:
- Review your goals and success criteria
- Walk through the project timeline
- Discuss communication preferences

Book your kickoff call here: {context['calendar_link']}

See you soon!
{context['owner_name']}"""
        }

        return templates.get(email_id, "Email template not found")

    def update_checklist(self, client_name: str, item_id: str, completed: bool = True):
        """Update checklist item status."""
        client_id = slugify(client_name)
        record_path = self.data_path / f"{client_id}.yaml"

        if not record_path.exists():
            console.print(f"[red]Client not found: {client_name}[/red]")
            return

        with open(record_path, 'r') as f:
            onboarding = yaml.safe_load(f)

        if item_id in onboarding['checklist']:
            onboarding['checklist'][item_id] = completed

            with open(record_path, 'w') as f:
                yaml.dump(onboarding, f, default_flow_style=False)

            status = "completed" if completed else "pending"
            console.print(f"[green]✓[/green] {item_id}: {status}")
        else:
            console.print(f"[red]Unknown checklist item: {item_id}[/red]")

    def get_status(self, client_name: str = None):
        """Get onboarding status for one or all clients."""
        if client_name:
            client_id = slugify(client_name)
            record_path = self.data_path / f"{client_id}.yaml"

            if not record_path.exists():
                console.print(f"[red]Client not found: {client_name}[/red]")
                return

            with open(record_path, 'r') as f:
                onboarding = yaml.safe_load(f)

            self._print_client_status(onboarding)
        else:
            # Show all active onboardings
            table = Table(title="Active Onboardings")
            table.add_column("Client", style="cyan")
            table.add_column("Started", style="dim")
            table.add_column("Progress", style="green")
            table.add_column("Status")

            for record_file in self.data_path.glob("*.yaml"):
                with open(record_file, 'r') as f:
                    onboarding = yaml.safe_load(f)

                if onboarding.get('status') == 'active':
                    completed = sum(1 for v in onboarding['checklist'].values() if v)
                    total = len(onboarding['checklist'])
                    progress = f"{completed}/{total}"

                    started = datetime.fromisoformat(onboarding['started_at'])

                    table.add_row(
                        onboarding['client_name'],
                        format_date(started),
                        progress,
                        onboarding['status']
                    )

            console.print(table)

    def _print_client_status(self, onboarding: dict):
        """Print detailed status for a client."""
        console.print(Panel(
            f"[bold]Onboarding Status: {onboarding['client_name']}[/bold]",
            border_style="blue"
        ))

        # Checklist
        console.print("\n[bold cyan]Checklist[/bold cyan]")
        for item in self.checklist_items:
            status = "✓" if onboarding['checklist'].get(item['id']) else "○"
            color = "green" if onboarding['checklist'].get(item['id']) else "dim"
            required = "*" if item['required'] else ""
            console.print(f"  [{color}]{status}[/{color}] {item['name']}{required}")

        # Check for blockers
        required_incomplete = [
            item['name'] for item in self.checklist_items
            if item['required'] and not onboarding['checklist'].get(item['id'])
        ]

        if required_incomplete:
            console.print(f"\n[yellow]⚠ Blocking items: {', '.join(required_incomplete)}[/yellow]")

    def send_reminder(self, client_name: str, item_id: str):
        """Send reminder for incomplete checklist item."""
        client_id = slugify(client_name)
        record_path = self.data_path / f"{client_id}.yaml"

        if not record_path.exists():
            console.print(f"[red]Client not found: {client_name}[/red]")
            return

        with open(record_path, 'r') as f:
            onboarding = yaml.safe_load(f)

        # Find item name
        item_name = next(
            (item['name'] for item in self.checklist_items if item['id'] == item_id),
            item_id
        )

        # Send reminder email
        body = f"""Hi {onboarding['client_name']},

Just a friendly reminder that I'm still waiting on: {item_name}

This is needed before we can proceed with your project. Please let me know if you have any questions or need help with this.

Thanks!
{self.business_config.get('owner', {}).get('name', '')}"""

        console.print(f"[blue]📧[/blue] Reminder queued for: {item_name}")
        queue_email(
            to=onboarding['email'],
            subject=f"Reminder: {item_name}",
            body=body
        )

    def complete_onboarding(self, client_name: str):
        """Mark onboarding as complete."""
        client_id = slugify(client_name)
        record_path = self.data_path / f"{client_id}.yaml"

        if not record_path.exists():
            console.print(f"[red]Client not found: {client_name}[/red]")
            return

        with open(record_path, 'r') as f:
            onboarding = yaml.safe_load(f)

        onboarding['status'] = 'completed'
        onboarding['completed_at'] = datetime.now().isoformat()

        with open(record_path, 'w') as f:
            yaml.dump(onboarding, f, default_flow_style=False)

        console.print(f"[green]✓[/green] Onboarding completed for {client_name}")

        # Generate completion report
        self._generate_completion_report(onboarding)

    def _generate_completion_report(self, onboarding: dict):
        """Generate onboarding completion report."""
        report = f"""# Onboarding Completion Report

## Client: {onboarding['client_name']}
## Completed: {format_date(datetime.now(), '%B %d, %Y')}

---

## Checklist Summary

"""
        for item in self.checklist_items:
            status = "✓" if onboarding['checklist'].get(item['id']) else "✗"
            report += f"- [{status}] {item['name']}\n"

        report += f"""

## Duration

- Started: {format_date(datetime.fromisoformat(onboarding['started_at']), '%B %d, %Y')}
- Completed: {format_date(datetime.now(), '%B %d, %Y')}

## Ready for Kickoff

The client has completed onboarding and is ready to begin the project.

---

*Generated by {self.business_config.get('business', {}).get('name', '')}*
"""

        report_path = self.data_path / f"{onboarding['client_id']}_completion_report.md"
        with open(report_path, 'w') as f:
            f.write(report)

        console.print(f"  [green]✓[/green] Report saved: {report_path}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Manage client onboarding")

    parser.add_argument('--client', help="Client name")
    parser.add_argument('--email', help="Client email")
    parser.add_argument('--type', dest='project_type', default='workflow', help="Project type")
    parser.add_argument('--status', action='store_true', help="Show onboarding status")
    parser.add_argument('--complete', help="Mark client onboarding as complete")
    parser.add_argument('--update', nargs=2, metavar=('CLIENT', 'ITEM'), help="Update checklist item")
    parser.add_argument('--remind', nargs=2, metavar=('CLIENT', 'ITEM'), help="Send reminder")

    args = parser.parse_args()

    manager = OnboardingManager()

    if args.status:
        manager.get_status(args.client)
    elif args.complete:
        manager.complete_onboarding(args.complete)
    elif args.update:
        manager.update_checklist(args.update[0], args.update[1])
    elif args.remind:
        manager.send_reminder(args.remind[0], args.remind[1])
    elif args.client and args.email:
        manager.start_onboarding(args.client, args.email, args.project_type)
    else:
        manager.get_status()


if __name__ == "__main__":
    main()
