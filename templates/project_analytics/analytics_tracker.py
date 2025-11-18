#!/usr/bin/env python3
"""
Project Time Tracking & Profitability Analyzer

Track time, analyze profitability, and generate business reports:
- Time tracking per project and task
- Actual vs estimated comparisons
- Profitability calculations
- Monthly analytics reports
- Visualizations and charts

Usage:
    python analytics_tracker.py --log --project "Client" --hours 2.5 --task "development"
    python analytics_tracker.py --report monthly
    python analytics_tracker.py --profitability
"""

import os
import sys
import argparse
import json
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.config import load_config, get_base_path
from utils.formatters import format_currency, format_date, format_duration

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

class AnalyticsTracker:
    """Track time and analyze project profitability."""

    def __init__(self):
        self.business_config = load_config()
        self.data_path = get_base_path() / "data" / "analytics"
        self.data_path.mkdir(parents=True, exist_ok=True)

        self.time_log_path = self.data_path / "time_log.yaml"
        self.projects_path = self.data_path / "projects.yaml"

        self._load_data()

    def _load_data(self):
        """Load existing data."""
        if self.time_log_path.exists():
            with open(self.time_log_path, 'r') as f:
                self.time_log = yaml.safe_load(f) or {'entries': []}
        else:
            self.time_log = {'entries': []}

        if self.projects_path.exists():
            with open(self.projects_path, 'r') as f:
                self.projects = yaml.safe_load(f) or {}
        else:
            self.projects = {}

    def _save_data(self):
        """Save data to files."""
        with open(self.time_log_path, 'w') as f:
            yaml.dump(self.time_log, f, default_flow_style=False)

        with open(self.projects_path, 'w') as f:
            yaml.dump(self.projects, f, default_flow_style=False)

    def register_project(self, name: str, project_type: str, revenue: float, estimated_hours: float):
        """Register a new project for tracking."""
        self.projects[name] = {
            'name': name,
            'type': project_type,
            'revenue': revenue,
            'estimated_hours': estimated_hours,
            'created_at': datetime.now().isoformat(),
            'status': 'active'
        }
        self._save_data()
        console.print(f"[green]✓[/green] Registered project: {name}")

    def log_time(self, project: str, hours: float, task_type: str, description: str = "", date: str = None):
        """Log time entry for a project."""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')

        entry = {
            'project': project,
            'hours': hours,
            'task_type': task_type,
            'description': description,
            'date': date,
            'logged_at': datetime.now().isoformat()
        }

        self.time_log['entries'].append(entry)
        self._save_data()

        # Show running total for project
        total = sum(e['hours'] for e in self.time_log['entries'] if e['project'] == project)

        console.print(f"[green]✓[/green] Logged {hours}h for {project}")
        console.print(f"  Total for project: {total}h")

        # Check against estimate
        if project in self.projects:
            estimated = self.projects[project].get('estimated_hours', 0)
            if estimated > 0:
                percentage = (total / estimated) * 100
                if percentage > 90:
                    console.print(f"  [yellow]⚠ At {percentage:.0f}% of estimated hours[/yellow]")

    def get_project_summary(self, project: str):
        """Get summary for a specific project."""
        entries = [e for e in self.time_log['entries'] if e['project'] == project]

        if not entries:
            console.print(f"[yellow]No time entries for {project}[/yellow]")
            return

        # Calculate totals
        total_hours = sum(e['hours'] for e in entries)
        by_task = defaultdict(float)
        for e in entries:
            by_task[e['task_type']] += e['hours']

        # Project info
        proj_info = self.projects.get(project, {})
        estimated = proj_info.get('estimated_hours', 0)
        revenue = proj_info.get('revenue', 0)

        console.print(Panel(f"[bold]Project Summary: {project}[/bold]", border_style="blue"))

        # Main stats
        table = Table()
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Total Hours", f"{total_hours:.1f}")
        if estimated > 0:
            table.add_row("Estimated Hours", f"{estimated:.1f}")
            table.add_row("Variance", f"{total_hours - estimated:+.1f}")
            table.add_row("% of Estimate", f"{(total_hours/estimated)*100:.0f}%")

        if revenue > 0:
            hourly_rate = revenue / total_hours if total_hours > 0 else 0
            table.add_row("Revenue", format_currency(revenue))
            table.add_row("Effective Rate", format_currency(hourly_rate) + "/hr")

        console.print(table)

        # By task type
        console.print("\n[bold]Hours by Task Type[/bold]")
        task_table = Table()
        task_table.add_column("Task", style="cyan")
        task_table.add_column("Hours", style="green")
        task_table.add_column("Percentage")

        for task, hours in sorted(by_task.items(), key=lambda x: -x[1]):
            pct = (hours / total_hours * 100) if total_hours > 0 else 0
            task_table.add_row(task, f"{hours:.1f}", f"{pct:.0f}%")

        console.print(task_table)

    def analyze_profitability(self):
        """Analyze profitability across all projects."""
        console.print(Panel("[bold]Profitability Analysis[/bold]", border_style="blue"))

        hourly_rate = self.business_config.get('pricing', {}).get('hourly_rate', 150)
        profitability = []

        for project_name, project in self.projects.items():
            entries = [e for e in self.time_log['entries'] if e['project'] == project_name]
            total_hours = sum(e['hours'] for e in entries)

            if total_hours == 0:
                continue

            revenue = project.get('revenue', 0)
            time_cost = total_hours * hourly_rate
            profit = revenue - time_cost
            margin = (profit / revenue * 100) if revenue > 0 else 0
            effective_rate = revenue / total_hours

            profitability.append({
                'project': project_name,
                'type': project.get('type', 'unknown'),
                'hours': total_hours,
                'revenue': revenue,
                'profit': profit,
                'margin': margin,
                'effective_rate': effective_rate
            })

        # Sort by profit margin
        profitability.sort(key=lambda x: -x['margin'])

        # Display table
        table = Table(title="Project Profitability")
        table.add_column("Project", style="cyan")
        table.add_column("Type")
        table.add_column("Hours", justify="right")
        table.add_column("Revenue", justify="right")
        table.add_column("Profit", justify="right")
        table.add_column("Margin", justify="right")
        table.add_column("$/hr", justify="right")

        for p in profitability:
            margin_style = "green" if p['margin'] > 30 else "yellow" if p['margin'] > 0 else "red"
            table.add_row(
                p['project'],
                p['type'],
                f"{p['hours']:.1f}",
                format_currency(p['revenue']),
                format_currency(p['profit']),
                f"[{margin_style}]{p['margin']:.0f}%[/{margin_style}]",
                format_currency(p['effective_rate'])
            )

        console.print(table)

        # Summary stats
        total_revenue = sum(p['revenue'] for p in profitability)
        total_hours = sum(p['hours'] for p in profitability)
        total_profit = sum(p['profit'] for p in profitability)
        avg_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0

        console.print(f"\n[bold]Overall:[/bold] {format_currency(total_revenue)} revenue, "
                      f"{total_hours:.0f} hours, {avg_margin:.0f}% margin")

        # Best and worst
        if profitability:
            best = profitability[0]
            worst = profitability[-1]
            console.print(f"\n[green]Best:[/green] {best['project']} ({best['margin']:.0f}% margin)")
            console.print(f"[red]Worst:[/red] {worst['project']} ({worst['margin']:.0f}% margin)")

    def generate_monthly_report(self, year: int = None, month: int = None):
        """Generate monthly business analytics report."""
        if year is None:
            year = datetime.now().year
        if month is None:
            month = datetime.now().month

        # Filter entries for the month
        month_start = datetime(year, month, 1)
        if month == 12:
            month_end = datetime(year + 1, 1, 1)
        else:
            month_end = datetime(year, month + 1, 1)

        entries = [
            e for e in self.time_log['entries']
            if month_start <= datetime.strptime(e['date'], '%Y-%m-%d') < month_end
        ]

        # Aggregate data
        total_hours = sum(e['hours'] for e in entries)
        by_project = defaultdict(float)
        by_task = defaultdict(float)

        for e in entries:
            by_project[e['project']] += e['hours']
            by_task[e['task_type']] += e['hours']

        # Calculate revenue for completed projects
        hourly_rate = self.business_config.get('pricing', {}).get('hourly_rate', 150)

        # Generate report
        report = f"""# Monthly Analytics Report

## {month_start.strftime('%B %Y')}

---

## Summary

- **Total Hours:** {total_hours:.1f}
- **Billable Value:** {format_currency(total_hours * hourly_rate)}
- **Projects Worked:** {len(by_project)}

---

## Hours by Project

| Project | Hours | % of Total |
|---------|-------|------------|
"""
        for project, hours in sorted(by_project.items(), key=lambda x: -x[1]):
            pct = (hours / total_hours * 100) if total_hours > 0 else 0
            report += f"| {project} | {hours:.1f} | {pct:.0f}% |\n"

        report += f"""
---

## Hours by Task Type

| Task Type | Hours | % of Total |
|-----------|-------|------------|
"""
        for task, hours in sorted(by_task.items(), key=lambda x: -x[1]):
            pct = (hours / total_hours * 100) if total_hours > 0 else 0
            report += f"| {task} | {hours:.1f} | {pct:.0f}% |\n"

        report += f"""
---

## Capacity Analysis

- **Work Days:** ~{20}
- **Available Hours:** {20 * 8}
- **Hours Logged:** {total_hours:.1f}
- **Utilization:** {(total_hours / 160 * 100):.0f}%

---

*Generated on {format_date(datetime.now(), '%B %d, %Y')}*
"""

        # Save report
        report_path = self.data_path / f"report_{year}_{month:02d}.md"
        with open(report_path, 'w') as f:
            f.write(report)

        console.print(f"[green]✓[/green] Report saved: {report_path}")
        return report

    def export_for_accounting(self, year: int = None, format: str = 'csv'):
        """Export data for tax/accounting purposes."""
        if year is None:
            year = datetime.now().year

        entries = [
            e for e in self.time_log['entries']
            if e['date'].startswith(str(year))
        ]

        if format == 'csv':
            output = "Date,Project,Task,Hours,Description\n"
            for e in sorted(entries, key=lambda x: x['date']):
                output += f"{e['date']},{e['project']},{e['task_type']},{e['hours']},{e.get('description', '')}\n"

            export_path = self.data_path / f"time_export_{year}.csv"
            with open(export_path, 'w') as f:
                f.write(output)
        else:
            export_path = self.data_path / f"time_export_{year}.json"
            with open(export_path, 'w') as f:
                json.dump(entries, f, indent=2)

        console.print(f"[green]✓[/green] Exported: {export_path}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Time tracking and profitability analysis")

    parser.add_argument('--log', action='store_true', help="Log time entry")
    parser.add_argument('--project', help="Project name")
    parser.add_argument('--hours', type=float, help="Hours to log")
    parser.add_argument('--task', default='development', help="Task type")
    parser.add_argument('--desc', default='', help="Description")
    parser.add_argument('--date', help="Date (YYYY-MM-DD)")

    parser.add_argument('--register', action='store_true', help="Register new project")
    parser.add_argument('--type', dest='project_type', default='workflow')
    parser.add_argument('--revenue', type=float, default=0)
    parser.add_argument('--estimate', type=float, default=0)

    parser.add_argument('--summary', help="Show project summary")
    parser.add_argument('--profitability', action='store_true', help="Show profitability analysis")
    parser.add_argument('--report', help="Generate report (monthly)")
    parser.add_argument('--export', action='store_true', help="Export for accounting")
    parser.add_argument('--year', type=int, help="Year for report/export")

    args = parser.parse_args()

    tracker = AnalyticsTracker()

    if args.log and args.project and args.hours:
        tracker.log_time(args.project, args.hours, args.task, args.desc, args.date)
    elif args.register and args.project:
        tracker.register_project(args.project, args.project_type, args.revenue, args.estimate)
    elif args.summary:
        tracker.get_project_summary(args.summary)
    elif args.profitability:
        tracker.analyze_profitability()
    elif args.report:
        tracker.generate_monthly_report(args.year)
    elif args.export:
        tracker.export_for_accounting(args.year)
    else:
        # Show dashboard view
        tracker.analyze_profitability()


if __name__ == "__main__":
    main()
