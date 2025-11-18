#!/usr/bin/env python3
"""
Portfolio & Case Study Generator

Auto-generate portfolio content from completed projects:
- Case studies
- Portfolio website content
- Before/after comparisons
- Testimonial management
- Privacy-safe versions

Usage:
    python generate_portfolio.py --project "Client Name"
    python generate_portfolio.py --all
    python generate_portfolio.py --website
"""

import os
import sys
import argparse
import re
from pathlib import Path
from datetime import datetime
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.config import load_config, get_base_path, get_project_config
from utils.formatters import format_date, format_currency, slugify
from utils.file_ops import create_zip_package

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm

console = Console()

class PortfolioGenerator:
    """Generate portfolio content and case studies."""

    def __init__(self):
        self.business_config = load_config()
        self.portfolio_path = get_base_path() / "data" / "portfolio"
        self.portfolio_path.mkdir(parents=True, exist_ok=True)

        self.testimonials_file = self.portfolio_path / "testimonials.yaml"
        self._load_testimonials()

    def _load_testimonials(self):
        """Load existing testimonials."""
        if self.testimonials_file.exists():
            with open(self.testimonials_file, 'r') as f:
                self.testimonials = yaml.safe_load(f) or []
        else:
            self.testimonials = []

    def add_testimonial(self, client: str, quote: str, contact: str, title: str = ""):
        """Add a new testimonial."""
        testimonial = {
            'client': client,
            'quote': quote,
            'contact': contact,
            'title': title,
            'date': datetime.now().isoformat(),
            'approved': False
        }

        self.testimonials.append(testimonial)

        with open(self.testimonials_file, 'w') as f:
            yaml.dump(self.testimonials, f, default_flow_style=False)

        console.print(f"[green]✓[/green] Added testimonial from {client}")

    def generate_case_study(self, project_data: dict, anonymize: bool = False) -> str:
        """Generate a case study from project data."""
        # Apply anonymization if requested
        if anonymize:
            client_name = project_data.get('industry', 'Client') + " Company"
            contact_name = "Client Contact"
        else:
            client_name = project_data.get('client_name', 'Client')
            contact_name = project_data.get('contact_name', '')

        project_type = project_data.get('project_type', 'workflow')
        type_config = self.business_config.get('project_types', {}).get(project_type, {})

        case_study = f"""# Case Study: {client_name}

## {type_config.get('name', 'Automation')} Project

---

## Client Overview

**Industry:** {project_data.get('industry', 'Technology')}
**Company Size:** {project_data.get('company_size', 'SMB')}

---

## The Challenge

{project_data.get('challenge', 'The client was experiencing inefficiencies in their manual processes that were impacting productivity and growth.')}

### Pain Points

"""
        for point in project_data.get('pain_points', ['Manual data entry', 'Error-prone processes', 'Time-consuming tasks']):
            case_study += f"- {point}\n"

        case_study += f"""

---

## The Solution

{project_data.get('solution', f"We implemented a custom {type_config.get('name', 'automation')} solution to streamline their workflows.")}

### Key Features

"""
        for feature in project_data.get('features', ['Automated data sync', 'Error handling', 'Reporting dashboard']):
            case_study += f"- {feature}\n"

        case_study += f"""

### Technology Used

"""
        for tech in project_data.get('technologies', ['Python', 'APIs', 'Cloud services']):
            case_study += f"- {tech}\n"

        case_study += f"""

---

## Results

"""
        results = project_data.get('results', {
            'Time saved': '10 hours per week',
            'Error reduction': '95%',
            'ROI': '3 months'
        })

        case_study += "| Metric | Result |\n|--------|--------|\n"
        for metric, value in results.items():
            case_study += f"| {metric} | **{value}** |\n"

        # Add testimonial if available
        project_testimonials = [t for t in self.testimonials if t['client'] == client_name]
        if project_testimonials:
            t = project_testimonials[0]
            case_study += f"""

---

## Client Feedback

> "{t['quote']}"
>
> — {t['contact']}{', ' + t['title'] if t['title'] else ''}, {client_name}
"""

        case_study += f"""

---

## Project Timeline

**Duration:** {project_data.get('duration', '4 weeks')}

---

*Case study by {self.business_config.get('business', {}).get('name', '')}*
"""

        return case_study

    def generate_portfolio_entry(self, project_data: dict, anonymize: bool = False) -> dict:
        """Generate a portfolio entry for website."""
        if anonymize:
            title = project_data.get('industry', 'Industry') + " Automation"
        else:
            title = project_data.get('client_name', 'Client') + " Project"

        project_type = project_data.get('project_type', 'workflow')
        type_config = self.business_config.get('project_types', {}).get(project_type, {})

        entry = {
            'title': title,
            'slug': slugify(title),
            'type': type_config.get('name', 'Automation'),
            'industry': project_data.get('industry', ''),
            'summary': project_data.get('summary', 'Custom automation solution'),
            'results': project_data.get('results', {}),
            'technologies': project_data.get('technologies', []),
            'featured': project_data.get('featured', False),
            'date': project_data.get('completed_date', datetime.now().strftime('%Y-%m-%d'))
        }

        return entry

    def generate_website_content(self):
        """Generate all portfolio content for website."""
        console.print("[blue]Generating website portfolio content...[/blue]")

        # Load all project data
        projects_dir = get_base_path() / "data" / "portfolio" / "projects"
        projects_dir.mkdir(parents=True, exist_ok=True)

        entries = []

        for project_file in projects_dir.glob("*.yaml"):
            with open(project_file, 'r') as f:
                project_data = yaml.safe_load(f)

            if project_data.get('include_in_portfolio', True):
                anonymize = project_data.get('anonymize', False)
                entry = self.generate_portfolio_entry(project_data, anonymize)
                entries.append(entry)

        # Generate index
        index = {
            'generated': datetime.now().isoformat(),
            'count': len(entries),
            'projects': entries
        }

        index_path = self.portfolio_path / "website_index.json"
        import json
        with open(index_path, 'w') as f:
            json.dump(index, f, indent=2)

        # Generate HTML page
        html = self._generate_portfolio_html(entries)
        html_path = self.portfolio_path / "portfolio.html"
        with open(html_path, 'w') as f:
            f.write(html)

        console.print(f"[green]✓[/green] Generated {len(entries)} portfolio entries")
        console.print(f"  Index: {index_path}")
        console.print(f"  HTML: {html_path}")

        return entries

    def _generate_portfolio_html(self, entries: list) -> str:
        """Generate portfolio HTML page."""
        business = self.business_config.get('business', {})
        branding = self.business_config.get('branding', {})

        projects_html = ""
        for entry in entries:
            results = ", ".join(f"{k}: {v}" for k, v in entry.get('results', {}).items())
            techs = ", ".join(entry.get('technologies', []))

            projects_html += f"""
            <div class="project-card">
                <h3>{entry['title']}</h3>
                <p class="project-type">{entry['type']} | {entry['industry']}</p>
                <p>{entry['summary']}</p>
                <p><strong>Results:</strong> {results}</p>
                <p><small>Technologies: {techs}</small></p>
            </div>
"""

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Portfolio - {business.get('name', 'Business')}</title>
    <style>
        body {{
            font-family: 'Inter', sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 20px;
            background: {branding.get('background_color', '#f9fafb')};
            color: {branding.get('text_color', '#1f2937')};
        }}
        h1 {{
            color: {branding.get('primary_color', '#2563eb')};
            text-align: center;
        }}
        .project-card {{
            background: white;
            padding: 20px;
            margin: 20px 0;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .project-card h3 {{
            color: {branding.get('primary_color', '#2563eb')};
            margin-top: 0;
        }}
        .project-type {{
            color: {branding.get('secondary_color', '#1e40af')};
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <h1>{business.get('name', 'Portfolio')}</h1>
    <p style="text-align: center;">{business.get('tagline', 'Automation Solutions')}</p>

    <div class="projects">
        {projects_html}
    </div>

    <footer style="text-align: center; margin-top: 40px; color: #666;">
        <p>{business.get('email', '')} | {business.get('website', '')}</p>
    </footer>
</body>
</html>"""

        return html

    def interactive_add_project(self):
        """Interactively add a project to portfolio."""
        console.print(Panel("[bold]Add Project to Portfolio[/bold]", border_style="blue"))

        project_data = {
            'client_name': Prompt.ask("Client name"),
            'industry': Prompt.ask("Industry"),
            'company_size': Prompt.ask("Company size", default="SMB"),
            'project_type': Prompt.ask("Project type", default="workflow"),
            'challenge': Prompt.ask("Main challenge"),
            'solution': Prompt.ask("Solution summary"),
            'duration': Prompt.ask("Project duration", default="4 weeks"),
            'pain_points': Prompt.ask("Pain points (comma separated)").split(','),
            'features': Prompt.ask("Key features (comma separated)").split(','),
            'technologies': Prompt.ask("Technologies used (comma separated)").split(','),
            'results': {},
            'anonymize': Confirm.ask("Anonymize client name?", default=False),
            'include_in_portfolio': True,
            'completed_date': datetime.now().strftime('%Y-%m-%d')
        }

        # Add results
        console.print("\n[bold]Add Results (enter blank to finish)[/bold]")
        while True:
            metric = Prompt.ask("Metric", default="")
            if not metric:
                break
            value = Prompt.ask("Value")
            project_data['results'][metric] = value

        # Clean up lists
        project_data['pain_points'] = [p.strip() for p in project_data['pain_points']]
        project_data['features'] = [f.strip() for f in project_data['features']]
        project_data['technologies'] = [t.strip() for t in project_data['technologies']]

        # Save
        projects_dir = self.portfolio_path / "projects"
        projects_dir.mkdir(parents=True, exist_ok=True)

        slug = slugify(project_data['client_name'])
        project_file = projects_dir / f"{slug}.yaml"

        with open(project_file, 'w') as f:
            yaml.dump(project_data, f, default_flow_style=False)

        console.print(f"\n[green]✓[/green] Project saved: {project_file}")

        # Generate case study
        if Confirm.ask("Generate case study?", default=True):
            case_study = self.generate_case_study(project_data, project_data['anonymize'])

            case_study_path = self.portfolio_path / "case_studies" / f"{slug}.md"
            case_study_path.parent.mkdir(parents=True, exist_ok=True)

            with open(case_study_path, 'w') as f:
                f.write(case_study)

            console.print(f"[green]✓[/green] Case study: {case_study_path}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Generate portfolio and case studies")

    parser.add_argument('--add', action='store_true', help="Add project to portfolio")
    parser.add_argument('--testimonial', action='store_true', help="Add testimonial")
    parser.add_argument('--website', action='store_true', help="Generate website content")
    parser.add_argument('--project', help="Project name for case study")

    args = parser.parse_args()

    generator = PortfolioGenerator()

    if args.add:
        generator.interactive_add_project()
    elif args.testimonial:
        client = Prompt.ask("Client name")
        quote = Prompt.ask("Quote")
        contact = Prompt.ask("Contact name")
        title = Prompt.ask("Title", default="")
        generator.add_testimonial(client, quote, contact, title)
    elif args.website:
        generator.generate_website_content()
    else:
        # Show menu
        console.print(Panel("[bold]Portfolio Generator[/bold]", border_style="blue"))
        console.print("Options:")
        console.print("  --add         Add project to portfolio")
        console.print("  --testimonial Add client testimonial")
        console.print("  --website     Generate website content")


if __name__ == "__main__":
    main()
