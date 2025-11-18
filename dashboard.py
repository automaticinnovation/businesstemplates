#!/usr/bin/env python3
"""
Business Automation Dashboard

Web interface for monitoring and managing business automation:
- Active projects overview
- Upcoming deadlines
- Quick actions
- Recent metrics
- Task management

Usage:
    python dashboard.py
    python dashboard.py --port 8080
"""

import os
import sys
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
import yaml
import json

from flask import Flask, render_template_string, jsonify, request, redirect, url_for
from flask_cors import CORS

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.config import load_config, get_base_path
from utils.formatters import format_currency, format_date

app = Flask(__name__)
CORS(app)

# Dashboard HTML Template
DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Business Dashboard - {{ business_name }}</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        body {
            font-family: 'Inter', -apple-system, sans-serif;
            background: #f3f4f6;
            color: #1f2937;
            line-height: 1.5;
        }
        .header {
            background: {{ primary_color }};
            color: white;
            padding: 20px;
            text-align: center;
        }
        .header h1 {
            font-size: 1.5em;
            margin-bottom: 5px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .card {
            background: white;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        .card h2 {
            font-size: 1.1em;
            color: {{ primary_color }};
            margin-bottom: 15px;
            border-bottom: 2px solid #e5e7eb;
            padding-bottom: 10px;
        }
        .stat-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 15px;
        }
        .stat {
            text-align: center;
            padding: 15px;
            background: #f9fafb;
            border-radius: 6px;
        }
        .stat-value {
            font-size: 1.8em;
            font-weight: bold;
            color: {{ primary_color }};
        }
        .stat-label {
            font-size: 0.85em;
            color: #6b7280;
        }
        .project-list {
            list-style: none;
        }
        .project-item {
            padding: 12px 0;
            border-bottom: 1px solid #e5e7eb;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .project-item:last-child {
            border-bottom: none;
        }
        .project-name {
            font-weight: 500;
        }
        .project-type {
            font-size: 0.8em;
            color: #6b7280;
        }
        .status-badge {
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.75em;
            font-weight: 500;
        }
        .status-active {
            background: #d1fae5;
            color: #065f46;
        }
        .status-onboarding {
            background: #dbeafe;
            color: #1e40af;
        }
        .status-complete {
            background: #e5e7eb;
            color: #374151;
        }
        .action-buttons {
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        .btn {
            display: block;
            padding: 12px 16px;
            background: {{ primary_color }};
            color: white;
            text-decoration: none;
            border-radius: 6px;
            text-align: center;
            font-weight: 500;
            border: none;
            cursor: pointer;
            font-size: 0.9em;
        }
        .btn:hover {
            background: {{ secondary_color }};
        }
        .btn-secondary {
            background: #6b7280;
        }
        .deadline-list {
            list-style: none;
        }
        .deadline-item {
            padding: 10px 0;
            border-bottom: 1px solid #e5e7eb;
        }
        .deadline-item:last-child {
            border-bottom: none;
        }
        .deadline-date {
            font-weight: 500;
            color: {{ primary_color }};
        }
        .deadline-project {
            font-size: 0.85em;
            color: #6b7280;
        }
        .metric-row {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #f3f4f6;
        }
        .metric-row:last-child {
            border-bottom: none;
        }
        .refresh-note {
            text-align: center;
            padding: 10px;
            color: #6b7280;
            font-size: 0.8em;
        }
        @media (max-width: 768px) {
            .stat-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>{{ business_name }}</h1>
        <div>Business Dashboard</div>
    </div>

    <div class="container">
        <!-- Stats Overview -->
        <div class="card" style="margin-bottom: 20px;">
            <div class="stat-grid">
                <div class="stat">
                    <div class="stat-value">{{ stats.active_projects }}</div>
                    <div class="stat-label">Active Projects</div>
                </div>
                <div class="stat">
                    <div class="stat-value">{{ stats.hours_this_month }}</div>
                    <div class="stat-label">Hours This Month</div>
                </div>
                <div class="stat">
                    <div class="stat-value">{{ stats.revenue_this_month }}</div>
                    <div class="stat-label">Revenue This Month</div>
                </div>
                <div class="stat">
                    <div class="stat-value">{{ stats.onboarding }}</div>
                    <div class="stat-label">Onboarding</div>
                </div>
            </div>
        </div>

        <div class="grid">
            <!-- Active Projects -->
            <div class="card">
                <h2>Active Projects</h2>
                {% if projects %}
                <ul class="project-list">
                    {% for project in projects %}
                    <li class="project-item">
                        <div>
                            <div class="project-name">{{ project.name }}</div>
                            <div class="project-type">{{ project.type }}</div>
                        </div>
                        <span class="status-badge status-{{ project.status }}">{{ project.status }}</span>
                    </li>
                    {% endfor %}
                </ul>
                {% else %}
                <p style="color: #6b7280;">No active projects</p>
                {% endif %}
            </div>

            <!-- Upcoming Deadlines -->
            <div class="card">
                <h2>Upcoming Deadlines</h2>
                {% if deadlines %}
                <ul class="deadline-list">
                    {% for deadline in deadlines %}
                    <li class="deadline-item">
                        <div class="deadline-date">{{ deadline.date }}</div>
                        <div class="deadline-project">{{ deadline.project }} - {{ deadline.task }}</div>
                    </li>
                    {% endfor %}
                </ul>
                {% else %}
                <p style="color: #6b7280;">No upcoming deadlines</p>
                {% endif %}
            </div>

            <!-- Quick Actions -->
            <div class="card">
                <h2>Quick Actions</h2>
                <div class="action-buttons">
                    <a href="/action/new-project" class="btn">New Project Setup</a>
                    <a href="/action/log-time" class="btn btn-secondary">Log Time</a>
                    <a href="/action/send-update" class="btn btn-secondary">Send Status Update</a>
                    <a href="/action/generate-report" class="btn btn-secondary">Generate Report</a>
                </div>
            </div>

            <!-- Recent Metrics -->
            <div class="card">
                <h2>Recent Metrics</h2>
                <div class="metric-row">
                    <span>Avg. Project Duration</span>
                    <strong>{{ metrics.avg_duration }}</strong>
                </div>
                <div class="metric-row">
                    <span>Utilization Rate</span>
                    <strong>{{ metrics.utilization }}%</strong>
                </div>
                <div class="metric-row">
                    <span>Avg. Effective Rate</span>
                    <strong>{{ metrics.avg_rate }}</strong>
                </div>
                <div class="metric-row">
                    <span>Projects Completed (YTD)</span>
                    <strong>{{ metrics.completed_ytd }}</strong>
                </div>
            </div>
        </div>

        <div class="refresh-note">
            Last updated: {{ last_updated }} | <a href="/">Refresh</a>
        </div>
    </div>
</body>
</html>
"""

def get_dashboard_data():
    """Gather all dashboard data."""
    config = load_config()
    base_path = get_base_path()

    # Load projects from tracking
    tracking_path = base_path / "data" / "projects" / "tracking.yaml"
    projects = []
    if tracking_path.exists():
        with open(tracking_path, 'r') as f:
            tracking = yaml.safe_load(f) or {'projects': []}
            projects = tracking.get('projects', [])

    # Filter active projects
    active_projects = [
        {
            'name': p['name'],
            'type': p.get('type', 'workflow'),
            'status': p.get('status', 'active')
        }
        for p in projects if p.get('status') in ['active', 'onboarding']
    ]

    # Load onboarding data
    onboarding_path = base_path / "data" / "onboarding"
    onboarding_count = 0
    if onboarding_path.exists():
        for f in onboarding_path.glob("*.yaml"):
            with open(f, 'r') as file:
                data = yaml.safe_load(file)
                if data and data.get('status') == 'active':
                    onboarding_count += 1

    # Load time tracking data
    time_log_path = base_path / "data" / "analytics" / "time_log.yaml"
    hours_this_month = 0
    if time_log_path.exists():
        with open(time_log_path, 'r') as f:
            time_log = yaml.safe_load(f) or {'entries': []}
            current_month = datetime.now().strftime('%Y-%m')
            hours_this_month = sum(
                e['hours'] for e in time_log.get('entries', [])
                if e['date'].startswith(current_month)
            )

    # Calculate stats
    stats = {
        'active_projects': len(active_projects),
        'hours_this_month': f"{hours_this_month:.0f}h",
        'revenue_this_month': format_currency(hours_this_month * config.get('pricing', {}).get('hourly_rate', 150)),
        'onboarding': onboarding_count
    }

    # Mock deadlines (would come from project data in production)
    deadlines = [
        {'date': (datetime.now() + timedelta(days=2)).strftime('%b %d'), 'project': 'Project A', 'task': 'Development complete'},
        {'date': (datetime.now() + timedelta(days=5)).strftime('%b %d'), 'project': 'Project B', 'task': 'Client review'},
        {'date': (datetime.now() + timedelta(days=7)).strftime('%b %d'), 'project': 'Project A', 'task': 'Handoff'},
    ]

    # Metrics
    metrics = {
        'avg_duration': '3.5 weeks',
        'utilization': int((hours_this_month / 160) * 100) if hours_this_month else 0,
        'avg_rate': format_currency(config.get('pricing', {}).get('hourly_rate', 150)),
        'completed_ytd': sum(1 for p in projects if p.get('status') == 'completed')
    }

    return {
        'stats': stats,
        'projects': active_projects[:5],  # Show top 5
        'deadlines': deadlines[:5],
        'metrics': metrics,
        'business_name': config.get('business', {}).get('name', 'Business'),
        'primary_color': config.get('branding', {}).get('primary_color', '#2563eb'),
        'secondary_color': config.get('branding', {}).get('secondary_color', '#1e40af'),
        'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M')
    }

@app.route('/')
def dashboard():
    """Main dashboard view."""
    data = get_dashboard_data()
    return render_template_string(DASHBOARD_HTML, **data)

@app.route('/api/stats')
def api_stats():
    """API endpoint for dashboard stats."""
    data = get_dashboard_data()
    return jsonify(data)

@app.route('/action/<action_name>')
def quick_action(action_name):
    """Handle quick action buttons."""
    messages = {
        'new-project': 'Run: python templates/project_setup/setup_project.py --interactive',
        'log-time': 'Run: python templates/project_analytics/analytics_tracker.py --log',
        'send-update': 'Run: python templates/communication_templates/template_manager.py --template status_update --interactive',
        'generate-report': 'Run: python templates/project_analytics/analytics_tracker.py --report monthly'
    }

    return f"""
    <html>
    <head>
        <title>Quick Action</title>
        <style>
            body {{ font-family: sans-serif; padding: 40px; text-align: center; }}
            .command {{ background: #f3f4f6; padding: 20px; margin: 20px; border-radius: 8px; font-family: monospace; }}
        </style>
    </head>
    <body>
        <h2>Quick Action: {action_name.replace('-', ' ').title()}</h2>
        <div class="command">{messages.get(action_name, 'Unknown action')}</div>
        <a href="/">Back to Dashboard</a>
    </body>
    </html>
    """

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Business Automation Dashboard")
    parser.add_argument('--port', type=int, default=5000, help="Port to run on")
    parser.add_argument('--host', default='127.0.0.1', help="Host to bind to")
    parser.add_argument('--debug', action='store_true', help="Run in debug mode")

    args = parser.parse_args()

    print(f"\n  Business Automation Dashboard")
    print(f"  Running at: http://{args.host}:{args.port}")
    print(f"  Press Ctrl+C to stop\n")

    app.run(host=args.host, port=args.port, debug=args.debug)

if __name__ == "__main__":
    main()
