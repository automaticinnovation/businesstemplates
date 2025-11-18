#!/usr/bin/env python3
"""
Client Communication Templates Manager

Generate and send templated communications:
- Status updates
- Change request responses
- Delay notifications
- Invoice reminders
- Weekly reports
- Meeting agendas

Usage:
    python template_manager.py --list
    python template_manager.py --template status_update --project "Client"
    python template_manager.py --weekly-report --project "Client"
"""

import os
import sys
import argparse
from pathlib import Path
from datetime import datetime, timedelta
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.config import load_config, get_base_path, get_project_config
from utils.email_utils import send_email, queue_email
from utils.formatters import format_date, format_currency

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt

console = Console()

# Template definitions
TEMPLATES = {
    'status_update': {
        'name': 'Status Update',
        'subject': 'Project Update: {project_name}',
        'category': 'progress',
        'template': """Hi {client_name},

Here's your weekly update on the {project_name} project:

## Progress This Week

{progress_items}

## Next Steps

{next_steps}

## Timeline Status

{timeline_status}

{blockers_section}

Let me know if you have any questions!

Best,
{owner_name}"""
    },

    'milestone_complete': {
        'name': 'Milestone Completion',
        'subject': 'Milestone Complete: {milestone_name}',
        'category': 'progress',
        'template': """Hi {client_name},

Great news! We've completed the **{milestone_name}** milestone for {project_name}.

## What Was Delivered

{deliverables}

## Next Phase

{next_phase}

The project remains on track for completion by {end_date}.

{action_items}

Best,
{owner_name}"""
    },

    'blocker_notification': {
        'name': 'Blocker Notification',
        'subject': 'Action Needed: {project_name}',
        'category': 'urgent',
        'template': """Hi {client_name},

I've encountered a blocker on {project_name} that needs your attention:

## Issue

{blocker_description}

## Impact

{impact}

## What I Need

{action_needed}

Please let me know by {deadline} so we can keep the project on track.

Thanks,
{owner_name}"""
    },

    'change_request_response': {
        'name': 'Change Request Response',
        'subject': 'Re: Change Request - {change_summary}',
        'category': 'scope',
        'template': """Hi {client_name},

Thank you for your change request regarding {change_summary}.

## Assessment

{assessment}

## Impact on Project

- **Timeline:** {timeline_impact}
- **Budget:** {budget_impact}

## Recommendation

{recommendation}

Please let me know if you'd like to proceed with this change or if you have questions.

Best,
{owner_name}"""
    },

    'delay_notification': {
        'name': 'Delay Notification',
        'subject': 'Schedule Update: {project_name}',
        'category': 'urgent',
        'template': """Hi {client_name},

I want to give you a heads up about a schedule adjustment for {project_name}.

## Situation

{reason}

## Revised Timeline

- Original completion: {original_date}
- New completion: {new_date}

## What I'm Doing

{mitigation}

I apologize for any inconvenience this may cause. I'm committed to delivering a quality solution and will keep you updated on progress.

Please let me know if you have any questions or concerns.

Best,
{owner_name}"""
    },

    'invoice_reminder': {
        'name': 'Invoice Reminder',
        'subject': 'Reminder: Invoice #{invoice_number}',
        'category': 'billing',
        'template': """Hi {client_name},

This is a friendly reminder that invoice #{invoice_number} for {amount} is due on {due_date}.

## Invoice Details

- Invoice #: {invoice_number}
- Amount: {amount}
- Due Date: {due_date}
- Project: {project_name}

## Payment Methods

{payment_methods}

If you've already sent payment, please disregard this message.

Let me know if you have any questions!

Best,
{owner_name}"""
    },

    'meeting_agenda': {
        'name': 'Meeting Agenda',
        'subject': '{meeting_type} - {project_name}',
        'category': 'meeting',
        'template': """Hi {client_name},

Looking forward to our {meeting_type} on {meeting_date}.

## Agenda

{agenda_items}

## Please Prepare

{preparation_items}

## Meeting Details

- **Date:** {meeting_date}
- **Time:** {meeting_time}
- **Duration:** {duration}
- **Location:** {meeting_link}

See you then!

{owner_name}"""
    },

    'meeting_followup': {
        'name': 'Meeting Follow-up',
        'subject': 'Follow-up: {meeting_type} Notes',
        'category': 'meeting',
        'template': """Hi {client_name},

Thanks for meeting today! Here's a summary of what we discussed:

## Discussion Summary

{summary}

## Action Items

{action_items}

## Next Steps

{next_steps}

Let me know if I missed anything or if you have questions.

Best,
{owner_name}"""
    },

    'upsell_suggestion': {
        'name': 'Additional Services',
        'subject': 'Idea: {suggestion_title}',
        'category': 'sales',
        'template': """Hi {client_name},

While working on {project_name}, I noticed an opportunity that might interest you:

## Opportunity

{opportunity}

## Benefits

{benefits}

## Investment

{investment}

This is completely optional - just wanted to share in case it's helpful. Happy to discuss if you're interested.

Best,
{owner_name}"""
    }
}


class TemplateManager:
    """Manage and generate communication templates."""

    def __init__(self):
        self.business_config = load_config()
        self.templates = TEMPLATES

    def list_templates(self):
        """List all available templates."""
        table = Table(title="Available Templates")
        table.add_column("ID", style="cyan")
        table.add_column("Name")
        table.add_column("Category")

        for tid, template in self.templates.items():
            table.add_row(tid, template['name'], template['category'])

        console.print(table)

    def generate_template(self, template_id: str, context: dict) -> dict:
        """Generate email from template with context."""
        if template_id not in self.templates:
            raise ValueError(f"Unknown template: {template_id}")

        template = self.templates[template_id]

        # Add default context
        full_context = {
            'owner_name': self.business_config.get('owner', {}).get('name', ''),
            'business_name': self.business_config.get('business', {}).get('name', ''),
            'owner_email': self.business_config.get('owner', {}).get('email', '')
        }
        full_context.update(context)

        # Generate subject and body
        try:
            subject = template['subject'].format(**full_context)
            body = template['template'].format(**full_context)
        except KeyError as e:
            raise ValueError(f"Missing required field: {e}")

        return {
            'subject': subject,
            'body': body,
            'category': template['category']
        }

    def generate_weekly_report(self, project_name: str, data: dict) -> dict:
        """Generate weekly status report for a project."""
        # Build report sections
        progress = "\n".join(f"- {item}" for item in data.get('progress', ['No updates']))
        next_steps = "\n".join(f"- {item}" for item in data.get('next_steps', ['Continue work']))

        timeline = data.get('timeline_status', 'On track')

        blockers = data.get('blockers', [])
        if blockers:
            blockers_section = "\n## Blockers\n\n" + "\n".join(f"- {b}" for b in blockers)
        else:
            blockers_section = ""

        context = {
            'project_name': project_name,
            'client_name': data.get('client_name', 'there'),
            'progress_items': progress,
            'next_steps': next_steps,
            'timeline_status': timeline,
            'blockers_section': blockers_section
        }

        return self.generate_template('status_update', context)

    def interactive_generate(self, template_id: str):
        """Interactively generate a template."""
        if template_id not in self.templates:
            console.print(f"[red]Unknown template: {template_id}[/red]")
            return

        template = self.templates[template_id]
        console.print(Panel(f"[bold]Generate: {template['name']}[/bold]", border_style="blue"))

        # Extract required fields from template
        import re
        fields = set(re.findall(r'\{(\w+)\}', template['template'] + template['subject']))

        # Remove auto-filled fields
        auto_fields = {'owner_name', 'business_name', 'owner_email'}
        required_fields = fields - auto_fields

        # Collect values
        context = {}
        for field in sorted(required_fields):
            value = Prompt.ask(field.replace('_', ' ').title())
            context[field] = value

        # Generate
        result = self.generate_template(template_id, context)

        console.print("\n[bold]Generated Email:[/bold]\n")
        console.print(f"[cyan]Subject:[/cyan] {result['subject']}\n")
        console.print(result['body'])

        # Offer to send
        if Prompt.ask("\nSend this email?", choices=['y', 'n'], default='n') == 'y':
            to = Prompt.ask("To email")
            try:
                send_email(to, result['subject'], result['body'])
                console.print("[green]✓ Email sent![/green]")
            except Exception as e:
                console.print(f"[red]Failed to send: {e}[/red]")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Communication template manager")

    parser.add_argument('--list', action='store_true', help="List available templates")
    parser.add_argument('--template', help="Generate specific template")
    parser.add_argument('--project', help="Project name for context")
    parser.add_argument('--weekly-report', action='store_true', help="Generate weekly report")
    parser.add_argument('--interactive', action='store_true', help="Interactive mode")

    args = parser.parse_args()

    manager = TemplateManager()

    if args.list:
        manager.list_templates()
    elif args.template:
        if args.interactive:
            manager.interactive_generate(args.template)
        else:
            console.print(f"Use --interactive to generate {args.template}")
    elif args.weekly_report and args.project:
        # Interactive weekly report
        console.print(Panel(f"[bold]Weekly Report: {args.project}[/bold]", border_style="blue"))

        progress = Prompt.ask("Progress items (comma separated)").split(',')
        next_steps = Prompt.ask("Next steps (comma separated)").split(',')
        timeline = Prompt.ask("Timeline status", default="On track")
        client = Prompt.ask("Client name")

        data = {
            'progress': [p.strip() for p in progress],
            'next_steps': [n.strip() for n in next_steps],
            'timeline_status': timeline,
            'client_name': client
        }

        result = manager.generate_weekly_report(args.project, data)
        console.print(f"\n[cyan]Subject:[/cyan] {result['subject']}\n")
        console.print(result['body'])
    else:
        manager.list_templates()


if __name__ == "__main__":
    main()
