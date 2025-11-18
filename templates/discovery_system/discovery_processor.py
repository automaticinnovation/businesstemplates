#!/usr/bin/env python3
"""
Discovery Call Documentation System

Processes discovery call notes and generates:
- Follow-up email
- Project scope document
- Time/cost estimate
- Proposal with pricing tiers
- Technical requirements checklist
- Project setup configuration

Usage:
    python discovery_processor.py --notes discovery_notes.yaml
    python discovery_processor.py --interactive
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
from utils.templates import render_template, create_document_from_template
from utils.formatters import format_currency, format_date, slugify
from utils.validators import validate_email

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table

console = Console()

class DiscoveryProcessor:
    """Process discovery call notes and generate documents."""

    def __init__(self):
        self.business_config = load_config()
        self.discovery_data = {}
        self.estimates = {}

    def load_notes(self, notes_path: str):
        """Load discovery notes from YAML file."""
        with open(notes_path, 'r') as f:
            self.discovery_data = yaml.safe_load(f)

    def interactive_capture(self):
        """Interactively capture discovery call information."""
        console.print(Panel(
            "[bold]Discovery Call Note Capture[/bold]\n"
            "Enter information from your discovery call",
            border_style="blue"
        ))

        # Client information
        console.print("\n[bold cyan]Client Information[/bold cyan]")
        self.discovery_data['client'] = {
            'company': Prompt.ask("Company name"),
            'contact_name': Prompt.ask("Primary contact name"),
            'email': Prompt.ask("Email"),
            'phone': Prompt.ask("Phone", default=""),
            'website': Prompt.ask("Website", default=""),
            'industry': Prompt.ask("Industry", default=""),
            'company_size': Prompt.ask("Company size", default="")
        }

        # Project requirements
        console.print("\n[bold cyan]Project Requirements[/bold cyan]")
        self.discovery_data['project'] = {
            'type': Prompt.ask(
                "Project type",
                choices=['migration', 'integration', 'workflow', 'fullstack'],
                default='workflow'
            ),
            'summary': Prompt.ask("Brief project summary"),
            'goals': Prompt.ask("Main goals (comma separated)").split(','),
            'timeline': Prompt.ask("Desired timeline", default=""),
            'budget': Prompt.ask("Budget range", default="")
        }

        # Current state
        console.print("\n[bold cyan]Current State[/bold cyan]")
        self.discovery_data['current_state'] = {
            'systems': Prompt.ask("Current systems in use (comma separated)").split(','),
            'pain_points': Prompt.ask("Main pain points (comma separated)").split(','),
            'manual_processes': Prompt.ask("Manual processes to automate").split(',')
        }

        # Technical details
        console.print("\n[bold cyan]Technical Details[/bold cyan]")
        self.discovery_data['technical'] = {
            'integrations_needed': Prompt.ask("Systems to integrate (comma separated)").split(','),
            'data_volume': Prompt.ask("Estimated data volume", default=""),
            'user_count': Prompt.ask("Number of users", default=""),
            'security_requirements': Prompt.ask("Security requirements", default="")
        }

        # Decision factors
        console.print("\n[bold cyan]Decision Factors[/bold cyan]")
        self.discovery_data['decision'] = {
            'decision_maker': Prompt.ask("Decision maker", default=self.discovery_data['client']['contact_name']),
            'timeline_to_decide': Prompt.ask("Timeline to decide", default=""),
            'other_options': Prompt.ask("Considering other solutions?", default=""),
            'success_criteria': Prompt.ask("How will they measure success?", default="")
        }

        # Notes
        console.print("\n[bold cyan]Additional Notes[/bold cyan]")
        self.discovery_data['notes'] = Prompt.ask("Additional notes", default="")

        # Save notes
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = get_base_path() / "data" / "discovery_calls"
        output_dir.mkdir(parents=True, exist_ok=True)

        output_file = output_dir / f"{slugify(self.discovery_data['client']['company'])}_{timestamp}.yaml"
        with open(output_file, 'w') as f:
            yaml.dump(self.discovery_data, f, default_flow_style=False)

        console.print(f"\n[green]✓[/green] Notes saved to: {output_file}")

    def calculate_estimates(self):
        """Calculate time and cost estimates based on requirements."""
        project_type = self.discovery_data.get('project', {}).get('type', 'workflow')
        project_types = self.business_config.get('project_types', {})
        type_config = project_types.get(project_type, {})

        # Base estimates
        base_hours = type_config.get('typical_duration_weeks', 3) * 8
        hourly_rate = self.business_config.get('pricing', {}).get('hourly_rate', 150)

        # Adjustments based on complexity
        multiplier = 1.0

        # Integration complexity
        integrations = self.discovery_data.get('technical', {}).get('integrations_needed', [])
        if len(integrations) > 3:
            multiplier += 0.3

        # Data volume
        data_volume = self.discovery_data.get('technical', {}).get('data_volume', '').lower()
        if 'large' in data_volume or 'high' in data_volume:
            multiplier += 0.2

        # Calculate estimates
        estimated_hours = int(base_hours * multiplier)

        self.estimates = {
            'hours': {
                'minimum': int(estimated_hours * 0.8),
                'expected': estimated_hours,
                'maximum': int(estimated_hours * 1.3)
            },
            'cost': {
                'minimum': int(estimated_hours * 0.8 * hourly_rate),
                'expected': int(estimated_hours * hourly_rate),
                'maximum': int(estimated_hours * 1.3 * hourly_rate)
            },
            'duration_weeks': type_config.get('typical_duration_weeks', 3),
            'project_type': project_type,
            'hourly_rate': hourly_rate
        }

        return self.estimates

    def generate_followup_email(self) -> str:
        """Generate follow-up email from discovery notes."""
        client = self.discovery_data.get('client', {})
        project = self.discovery_data.get('project', {})

        email = f"""Subject: Great speaking with you - Next steps for {project.get('summary', 'your project')}

Hi {client.get('contact_name', '')},

Thank you for taking the time to discuss your automation needs today. I enjoyed learning about {client.get('company', 'your company')} and the challenges you're facing.

## Summary of Our Discussion

Based on our conversation, here's what I understood about your needs:

**Goals:**
{chr(10).join('- ' + goal.strip() for goal in project.get('goals', ['Improve efficiency']))}

**Current Pain Points:**
{chr(10).join('- ' + point.strip() for point in self.discovery_data.get('current_state', {}).get('pain_points', ['Manual processes']))}

**Systems to Connect:**
{chr(10).join('- ' + system.strip() for system in self.discovery_data.get('technical', {}).get('integrations_needed', ['TBD']))}

## Next Steps

I'll prepare a detailed proposal for you that includes:

1. **Project Scope** - Detailed breakdown of what we'll accomplish
2. **Timeline** - Phase-by-phase schedule
3. **Investment Options** - Pricing tiers to fit your needs

I'll have this ready for you by {(datetime.now() + timedelta(days=2)).strftime('%A, %B %d')}.

## Questions?

If you think of anything else or have questions, don't hesitate to reach out. I'm here to help!

Looking forward to working together.

Best regards,

{self.business_config.get('owner', {}).get('name', '')}
{self.business_config.get('business', {}).get('name', '')}
{self.business_config.get('owner', {}).get('email', '')}
{self.business_config.get('business', {}).get('phone', '')}
"""
        return email

    def generate_scope_document(self) -> str:
        """Generate project scope document."""
        client = self.discovery_data.get('client', {})
        project = self.discovery_data.get('project', {})
        current = self.discovery_data.get('current_state', {})
        technical = self.discovery_data.get('technical', {})

        self.calculate_estimates()

        project_types = self.business_config.get('project_types', {})
        type_config = project_types.get(project.get('type', 'workflow'), {})

        scope = f"""# Project Scope Document

## Client: {client.get('company', 'Client')}
## Date: {format_date(datetime.now(), '%B %d, %Y')}

---

## Executive Summary

{client.get('company', 'The client')} requires a {type_config.get('name', 'automation')} solution to address current operational challenges and improve efficiency. This document outlines the project scope, deliverables, and approach.

---

## Business Context

### Company Overview
- **Company:** {client.get('company', '')}
- **Industry:** {client.get('industry', '')}
- **Size:** {client.get('company_size', '')}

### Current Challenges
{chr(10).join('- ' + point.strip() for point in current.get('pain_points', ['Identified during discovery']))}

### Project Goals
{chr(10).join('- ' + goal.strip() for goal in project.get('goals', ['To be defined']))}

---

## Scope of Work

### Included

{chr(10).join(f'#### Phase: {phase}' + chr(10) + '- Deliverables to be defined' + chr(10) for phase in type_config.get('default_phases', ['Discovery', 'Development', 'Testing', 'Deployment']))}

### Out of Scope

- Items not discussed during discovery
- Ongoing maintenance (available separately)
- Training beyond initial handoff session

---

## Technical Requirements

### Systems to Integrate
{chr(10).join('- ' + system.strip() for system in technical.get('integrations_needed', ['TBD']))}

### Data Requirements
- **Volume:** {technical.get('data_volume', 'TBD')}
- **Users:** {technical.get('user_count', 'TBD')}

### Security Requirements
{technical.get('security_requirements', 'Standard security practices')}

---

## Timeline

**Estimated Duration:** {self.estimates['duration_weeks']} weeks

### Phase Schedule

| Phase | Duration | Description |
|-------|----------|-------------|
"""
        for i, phase in enumerate(type_config.get('default_phases', []), 1):
            scope += f"| {phase} | Week {i} | TBD |\n"

        scope += f"""

---

## Investment

### Estimate Range

| Option | Hours | Investment |
|--------|-------|------------|
| Minimum | {self.estimates['hours']['minimum']} | {format_currency(self.estimates['cost']['minimum'])} |
| Expected | {self.estimates['hours']['expected']} | {format_currency(self.estimates['cost']['expected'])} |
| Maximum | {self.estimates['hours']['maximum']} | {format_currency(self.estimates['cost']['maximum'])} |

*Final pricing will be confirmed in proposal*

---

## Success Criteria

{self.discovery_data.get('decision', {}).get('success_criteria', 'To be defined with client')}

---

## Assumptions & Dependencies

### Assumptions
- Client will provide timely access to systems
- Requirements are final after Discovery phase
- Client available for weekly check-ins

### Dependencies
- API access and credentials
- Sample data for testing
- Stakeholder availability

---

## Next Steps

1. Review and approve scope
2. Receive proposal with final pricing
3. Sign agreement and schedule kickoff

---

*Prepared by {self.business_config.get('business', {}).get('name', '')}*
"""
        return scope

    def generate_proposal(self) -> str:
        """Generate proposal with pricing tiers."""
        client = self.discovery_data.get('client', {})
        project = self.discovery_data.get('project', {})

        self.calculate_estimates()

        # Create three pricing tiers
        base = self.estimates['cost']['expected']

        tiers = {
            'essential': {
                'name': 'Essential',
                'price': int(base * 0.7),
                'description': 'Core automation functionality',
                'includes': [
                    'Core automation development',
                    'Basic documentation',
                    'Single integration point',
                    '7-day support period'
                ]
            },
            'professional': {
                'name': 'Professional',
                'price': base,
                'description': 'Complete solution with full features',
                'includes': [
                    'Everything in Essential',
                    'Multiple integrations',
                    'Comprehensive documentation',
                    'Training session',
                    '30-day support period',
                    'Performance optimization'
                ]
            },
            'enterprise': {
                'name': 'Enterprise',
                'price': int(base * 1.5),
                'description': 'Premium package with extended support',
                'includes': [
                    'Everything in Professional',
                    'Priority development',
                    'Advanced error handling',
                    'Monitoring dashboard',
                    '90-day support period',
                    'Monthly check-ins for 3 months'
                ]
            }
        }

        proposal = f"""# Project Proposal

## {client.get('company', 'Client')} - {project.get('summary', 'Automation Project')}
## Prepared: {format_date(datetime.now(), '%B %d, %Y')}

---

## Introduction

Dear {client.get('contact_name', '')},

Thank you for considering {self.business_config.get('business', {}).get('name', 'us')} for your automation needs. Based on our discovery conversation, I've prepared this proposal outlining how we can help {client.get('company', 'you')} achieve your goals.

---

## Understanding Your Needs

### Current Challenges
{chr(10).join('- ' + point.strip() for point in self.discovery_data.get('current_state', {}).get('pain_points', ['Manual processes', 'Inefficiency']))}

### Desired Outcomes
{chr(10).join('- ' + goal.strip() for goal in project.get('goals', ['Improved efficiency', 'Time savings']))}

---

## Proposed Solution

{self.business_config.get('project_types', {}).get(project.get('type', 'workflow'), {}).get('description', 'A custom automation solution tailored to your needs.')}

### Key Benefits

- **Time Savings** - Eliminate manual work
- **Accuracy** - Reduce human error
- **Scalability** - Handle growth without added headcount
- **Visibility** - Better insights into your processes

---

## Investment Options

"""
        for tier_key, tier in tiers.items():
            proposal += f"""### {tier['name']} - {format_currency(tier['price'])}

*{tier['description']}*

**Includes:**
{chr(10).join('- ' + item for item in tier['includes'])}

"""

        proposal += f"""---

## Timeline

Estimated project duration: **{self.estimates['duration_weeks']} weeks**

| Milestone | Timing |
|-----------|--------|
| Kickoff | Week 1 |
| Development Complete | Week {max(1, self.estimates['duration_weeks'] - 1)} |
| Testing & Refinement | Week {self.estimates['duration_weeks']} |
| Handoff & Training | Week {self.estimates['duration_weeks']} |

---

## Terms

### Payment Schedule
- **50%** due upon agreement signing
- **50%** due upon project completion

### What's Needed From You
- Access to relevant systems
- Availability for weekly check-ins (30 min)
- Timely feedback on deliverables

---

## Why Work With Me

- **Specialized Focus** - I work exclusively on automation projects
- **Proven Process** - Structured approach ensures nothing is missed
- **Clear Communication** - Regular updates and transparent timeline
- **Quality Guarantee** - 30-day support included with Professional tier

---

## Next Steps

1. **Select your tier** - Choose the option that fits your needs
2. **Sign agreement** - Simple contract with clear terms
3. **Schedule kickoff** - We'll start within 1 week of signing

Ready to move forward? Reply to this email or book a call: {self.business_config.get('owner', {}).get('calendar_link', '[Calendar Link]')}

I'm excited about the opportunity to help {client.get('company', 'you')} achieve your automation goals!

Best regards,

{self.business_config.get('owner', {}).get('name', '')}
{self.business_config.get('business', {}).get('name', '')}
{self.business_config.get('owner', {}).get('email', '')}

---

*This proposal is valid for 30 days from the date above.*
"""
        return proposal

    def generate_requirements_checklist(self) -> str:
        """Generate technical requirements checklist."""
        technical = self.discovery_data.get('technical', {})

        checklist = f"""# Technical Requirements Checklist

## Project: {self.discovery_data.get('client', {}).get('company', 'Client')}
## Date: {format_date(datetime.now(), '%B %d, %Y')}

---

## Access Requirements

### Systems to Access
{chr(10).join('- [ ] ' + system.strip() + ' - Admin/API access' for system in technical.get('integrations_needed', ['System 1', 'System 2']))}

### Credentials Needed
- [ ] API keys for each integration
- [ ] OAuth tokens (if applicable)
- [ ] Service account credentials

### Environments
- [ ] Production access
- [ ] Sandbox/test environment (preferred)
- [ ] Staging environment (if available)

---

## Technical Specifications

### API Requirements
- [ ] REST APIs available
- [ ] API documentation provided
- [ ] Rate limits documented
- [ ] Authentication method confirmed

### Data Requirements
- [ ] Sample data provided
- [ ] Data schema documented
- [ ] Data volume confirmed: {technical.get('data_volume', 'TBD')}
- [ ] Data sensitivity classified

### Security Requirements
- [ ] Security requirements documented
- [ ] Compliance needs identified (GDPR, HIPAA, etc.)
- [ ] Data encryption requirements
- [ ] Access control requirements

---

## Integration Checklist

"""
        for system in technical.get('integrations_needed', ['System']):
            checklist += f"""### {system.strip()}

- [ ] API access confirmed
- [ ] Authentication tested
- [ ] Required endpoints identified
- [ ] Rate limits understood
- [ ] Error handling documented

"""

        checklist += f"""---

## Potential Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| Limited API access | Schedule delay | Request access early |
| Missing documentation | Development time | Allocate discovery time |
| Rate limiting | Performance issues | Implement caching/batching |
| Data quality issues | Transformation errors | Add validation layer |

---

## Pre-Kickoff Checklist

- [ ] All system access granted
- [ ] API documentation reviewed
- [ ] Sample data available
- [ ] Security requirements approved
- [ ] Test environment ready

---

*Generated by {self.business_config.get('business', {}).get('name', '')}*
"""
        return checklist

    def generate_project_config(self) -> dict:
        """Generate project setup configuration from discovery data."""
        client = self.discovery_data.get('client', {})
        project = self.discovery_data.get('project', {})

        self.calculate_estimates()

        config = {
            'client_name': client.get('company', ''),
            'project_type': project.get('type', 'workflow'),
            'client_email': client.get('email', ''),
            'client_contact': client.get('contact_name', ''),
            'client_phone': client.get('phone', ''),
            'project_fee': self.estimates['cost']['expected'],
            'hours_estimated': self.estimates['hours']['expected'],
            'rate_type': 'project',
            'notes': project.get('summary', '')
        }

        return config

    def process(self, output_dir: str = None):
        """Process discovery data and generate all documents."""
        if not self.discovery_data:
            console.print("[red]Error: No discovery data loaded[/red]")
            return

        client_name = self.discovery_data.get('client', {}).get('company', 'client')

        if output_dir is None:
            output_dir = get_base_path() / "data" / "proposals" / slugify(client_name)
        else:
            output_dir = Path(output_dir)

        output_dir.mkdir(parents=True, exist_ok=True)

        console.print(Panel(
            f"[bold]Generating Discovery Documents[/bold]\n"
            f"Client: {client_name}",
            border_style="blue"
        ))

        # Generate all documents
        documents = [
            ('follow_up_email.md', self.generate_followup_email()),
            ('project_scope.md', self.generate_scope_document()),
            ('proposal.md', self.generate_proposal()),
            ('technical_requirements.md', self.generate_requirements_checklist())
        ]

        for filename, content in documents:
            filepath = output_dir / filename
            with open(filepath, 'w') as f:
                f.write(content)
            console.print(f"  [green]✓[/green] {filename}")

        # Save project config
        config = self.generate_project_config()
        config_path = output_dir / "project_config.yaml"
        with open(config_path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False)
        console.print(f"  [green]✓[/green] project_config.yaml")

        # Print summary
        self.calculate_estimates()

        console.print("\n")
        table = Table(title="Estimate Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Hours (Expected)", str(self.estimates['hours']['expected']))
        table.add_row("Investment (Expected)", format_currency(self.estimates['cost']['expected']))
        table.add_row("Duration", f"{self.estimates['duration_weeks']} weeks")

        console.print(table)

        console.print(Panel(
            f"[bold green]Documents generated![/bold green]\n\n"
            f"Location: {output_dir}\n\n"
            f"Next Steps:\n"
            f"  1. Review and customize documents\n"
            f"  2. Send follow-up email to client\n"
            f"  3. Send proposal when ready",
            border_style="green"
        ))


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Process discovery call notes and generate documents"
    )

    parser.add_argument('--notes', help="Path to discovery notes YAML file")
    parser.add_argument('--interactive', action='store_true', help="Capture notes interactively")
    parser.add_argument('--output', help="Output directory for generated documents")

    args = parser.parse_args()

    processor = DiscoveryProcessor()

    if args.interactive:
        processor.interactive_capture()
        processor.process(args.output)
    elif args.notes:
        processor.load_notes(args.notes)
        processor.process(args.output)
    else:
        console.print("[red]Error: Specify --notes or --interactive[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
