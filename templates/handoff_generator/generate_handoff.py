#!/usr/bin/env python3
"""
Client Data Handoff Package Generator

Compiles all project deliverables into an organized handoff package including:
- Auto-generated documentation
- Code with extracted comments
- Credential handoff template
- Training video script
- Handoff checklist
- Organized ZIP file

Usage:
    python generate_handoff.py --project "Client Name"
    python generate_handoff.py --path /path/to/project
"""

import os
import sys
import argparse
import shutil
import json
import re
from pathlib import Path
from datetime import datetime
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.config import load_config, get_project_config, get_base_path
from utils.file_ops import create_zip_package, ensure_directory, get_file_info
from utils.templates import render_template, create_document_from_template
from utils.branding import generate_header, generate_footer
from utils.formatters import format_date, format_file_size

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

console = Console()

class HandoffGenerator:
    """Generate client handoff packages."""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.project_name = self.project_path.name
        self.handoff_path = None
        self.detected_items = {}
        self.business_config = load_config()

        # Try to load project config
        config_file = self.project_path / "project_config.yaml"
        if config_file.exists():
            with open(config_file, 'r') as f:
                self.project_config = yaml.safe_load(f)
        else:
            self.project_config = {}

    def detect_project_contents(self):
        """Auto-detect project deliverables and structure."""
        console.print("[blue]Scanning project contents...[/blue]")

        self.detected_items = {
            'scripts': [],
            'configs': [],
            'documentation': [],
            'data_samples': [],
            'tests': [],
            'credentials_needed': [],
            'integrations': []
        }

        # Scan for scripts
        for ext in ['*.py', '*.js', '*.sh', '*.ps1']:
            for file in self.project_path.rglob(ext):
                if '__pycache__' not in str(file) and 'node_modules' not in str(file):
                    self.detected_items['scripts'].append(file)

        # Scan for configs
        for ext in ['*.yaml', '*.yml', '*.json', '*.env.example', '*.ini', '*.toml']:
            for file in self.project_path.rglob(ext):
                if 'node_modules' not in str(file):
                    self.detected_items['configs'].append(file)

        # Scan for documentation
        for ext in ['*.md', '*.txt', '*.rst', '*.pdf']:
            for file in self.project_path.rglob(ext):
                self.detected_items['documentation'].append(file)

        # Scan for test files
        for file in self.project_path.rglob('*test*.py'):
            self.detected_items['tests'].append(file)

        # Detect integrations from configs
        for config in self.detected_items['configs']:
            try:
                with open(config, 'r') as f:
                    content = f.read().lower()
                    if 'api_key' in content or 'token' in content:
                        self.detected_items['credentials_needed'].append(config.name)
                    for integration in ['zapier', 'make', 'google', 'slack', 'airtable', 'hubspot']:
                        if integration in content:
                            if integration not in self.detected_items['integrations']:
                                self.detected_items['integrations'].append(integration)
            except Exception:
                pass

        # Print summary
        table = Table(title="Detected Project Contents")
        table.add_column("Category", style="cyan")
        table.add_column("Count", style="green")

        for category, items in self.detected_items.items():
            table.add_row(category.replace('_', ' ').title(), str(len(items)))

        console.print(table)

    def create_handoff_structure(self):
        """Create handoff package folder structure."""
        console.print("[blue]Creating handoff package structure...[/blue]")

        timestamp = datetime.now().strftime("%Y%m%d")
        handoff_name = f"{self.project_name}_Handoff_{timestamp}"
        self.handoff_path = self.project_path / "08_Deliverables" / handoff_name

        # Create structure
        folders = [
            "01_Documentation",
            "02_Source_Code",
            "03_Configurations",
            "04_Training_Materials",
            "05_Credentials",
            "06_Maintenance"
        ]

        for folder in folders:
            (self.handoff_path / folder).mkdir(parents=True, exist_ok=True)

        console.print(f"  [green]✓[/green] Created handoff folder: {self.handoff_path.name}")

    def generate_architecture_doc(self):
        """Generate system architecture documentation."""
        console.print("  Generating architecture overview...")

        content = f"""# System Architecture Overview

## Project: {self.project_name}
## Generated: {format_date(datetime.now(), '%B %d, %Y')}

---

## System Overview

{self.project_config.get('project', {}).get('description', 'This document describes the architecture of the automation system.')}

## Components

### Scripts and Automations

"""
        # List scripts with descriptions extracted from docstrings
        for script in self.detected_items['scripts']:
            relative_path = script.relative_to(self.project_path)
            description = self._extract_docstring(script)
            content += f"- **{relative_path}**\n"
            if description:
                content += f"  - {description}\n"
            content += "\n"

        content += """
## Integrations

"""
        for integration in self.detected_items['integrations']:
            content += f"- {integration.title()}\n"

        content += """
## Data Flow

```
[Source System] → [Automation Scripts] → [Destination System]
```

_Detailed data flow diagrams should be added based on specific implementation._

## Configuration Files

"""
        for config in self.detected_items['configs']:
            relative_path = config.relative_to(self.project_path)
            content += f"- `{relative_path}`\n"

        content += f"""

## Technical Requirements

- Python 3.8+ (if using Python scripts)
- Required packages listed in requirements.txt
- API credentials for integrated systems

---

*Generated by {self.business_config.get('business', {}).get('name', '')}*
"""

        output_path = self.handoff_path / "01_Documentation" / "01_Architecture_Overview.md"
        with open(output_path, 'w') as f:
            f.write(content)

    def generate_setup_guide(self):
        """Generate setup and installation guide."""
        console.print("  Generating setup guide...")

        content = f"""# Setup and Installation Guide

## Project: {self.project_name}
## Generated: {format_date(datetime.now(), '%B %d, %Y')}

---

## Prerequisites

Before setting up this automation, ensure you have:

- [ ] Python 3.8 or higher installed
- [ ] Access to all integrated systems
- [ ] API credentials configured
- [ ] Required permissions granted

## Installation Steps

### 1. Download the Package

Extract the handoff package to your desired location.

### 2. Install Dependencies

```bash
cd {self.project_name}
pip install -r requirements.txt
```

### 3. Configure Environment

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your credentials:
   ```
   API_KEY=your_api_key_here
   ```

### 4. Configure Integration Settings

Review and update configuration files in the `configs/` folder:

"""
        for config in self.detected_items['configs']:
            if config.suffix in ['.yaml', '.yml', '.json']:
                content += f"- `{config.name}` - Update with your settings\n"

        content += """

### 5. Test the Setup

Run the test script to verify everything is configured correctly:

```bash
python test_setup.py
```

### 6. Schedule Automations

For recurring automations, set up scheduling:

**Linux/Mac (cron):**
```bash
# Run daily at 9 AM
0 9 * * * cd /path/to/project && python main_script.py
```

**Windows (Task Scheduler):**
Create a scheduled task pointing to your Python script.

## Verification Checklist

- [ ] All dependencies installed without errors
- [ ] Environment variables configured
- [ ] Test script runs successfully
- [ ] API connections verified
- [ ] First automation run completed

## Common Setup Issues

### Issue: ModuleNotFoundError

**Solution:** Ensure all packages are installed:
```bash
pip install -r requirements.txt
```

### Issue: API Connection Failed

**Solution:** Verify your API credentials in `.env` file and check network connectivity.

### Issue: Permission Denied

**Solution:** Ensure you have appropriate permissions for all integrated systems.

---

## Support

For technical support, contact:
- **{self.business_config.get('owner', {}).get('name', '')}**
- {self.business_config.get('owner', {}).get('email', '')}

---

*Generated by {self.business_config.get('business', {}).get('name', '')}*
"""

        output_path = self.handoff_path / "01_Documentation" / "02_Setup_Guide.md"
        with open(output_path, 'w') as f:
            f.write(content)

    def generate_user_manual(self):
        """Generate user manual."""
        console.print("  Generating user manual...")

        content = f"""# User Manual

## Project: {self.project_name}
## Generated: {format_date(datetime.now(), '%B %d, %Y')}

---

## Introduction

This manual explains how to use the automation system delivered for {self.project_name}.

## Getting Started

### Accessing the System

1. Ensure the automation is properly set up (see Setup Guide)
2. Navigate to the project folder
3. Run the main script as described below

## Running Automations

### Manual Execution

To run the automation manually:

```bash
python main_script.py
```

### Scheduled Execution

If configured, automations run automatically according to the schedule defined during setup.

## Main Features

"""
        # Extract features from scripts
        for i, script in enumerate(self.detected_items['scripts'][:5], 1):
            description = self._extract_docstring(script) or "Automation script"
            content += f"### Feature {i}: {script.stem}\n\n{description}\n\n"

        content += """
## Common Tasks

### Task 1: Running a Full Sync

```bash
python main_script.py --full-sync
```

### Task 2: Running in Test Mode

```bash
python main_script.py --test
```

### Task 3: Checking Logs

View the latest logs:
```bash
tail -f logs/automation.log
```

## Configuration

### Modifying Settings

Edit the configuration files in `configs/` to adjust:
- API endpoints
- Sync frequency
- Data mappings
- Notification settings

### Adding New Data Sources

1. Update the configuration file
2. Add necessary credentials
3. Restart the automation

## Troubleshooting

### Automation Not Running

1. Check if the script has errors: `python main_script.py`
2. Review logs for error messages
3. Verify all credentials are valid

### Data Not Syncing

1. Check source system connectivity
2. Verify API credentials
3. Review data transformation logs

### Unexpected Results

1. Run in test/debug mode
2. Check data mapping configuration
3. Verify source data format

## Best Practices

1. **Regular Monitoring** - Check logs weekly for errors
2. **Backup Data** - Keep backups before major changes
3. **Test Changes** - Always test in sandbox first
4. **Document Changes** - Keep notes on any modifications

---

## Support

For questions or issues:
- **Email:** {self.business_config.get('owner', {}).get('email', '')}
- **Response Time:** Within 24 business hours

---

*Generated by {self.business_config.get('business', {}).get('name', '')}*
"""

        output_path = self.handoff_path / "01_Documentation" / "03_User_Manual.md"
        with open(output_path, 'w') as f:
            f.write(content)

    def generate_troubleshooting_guide(self):
        """Generate troubleshooting guide."""
        console.print("  Generating troubleshooting guide...")

        content = f"""# Troubleshooting Guide

## Project: {self.project_name}
## Generated: {format_date(datetime.now(), '%B %d, %Y')}

---

## Quick Diagnostics

Run this command to check system status:

```bash
python diagnose.py
```

## Common Issues and Solutions

### Connection Issues

#### API Connection Timeout

**Symptoms:**
- Script hangs during API calls
- Timeout errors in logs

**Solutions:**
1. Check internet connectivity
2. Verify API endpoint is accessible
3. Check if API service is operational
4. Increase timeout values in config

#### Authentication Failed

**Symptoms:**
- 401 or 403 errors
- "Invalid credentials" messages

**Solutions:**
1. Verify API keys are correct
2. Check if tokens have expired
3. Regenerate credentials if needed
4. Verify account permissions

### Data Issues

#### Missing Data

**Symptoms:**
- Expected records not appearing
- Empty sync results

**Solutions:**
1. Check source system for data
2. Verify filter criteria in config
3. Check date range parameters
4. Review field mappings

#### Data Format Errors

**Symptoms:**
- Parse errors
- Type conversion failures

**Solutions:**
1. Check source data format
2. Update transformation rules
3. Handle edge cases in code

### Performance Issues

#### Slow Execution

**Symptoms:**
- Scripts taking longer than expected
- Timeouts on large datasets

**Solutions:**
1. Implement pagination
2. Add caching for repeated lookups
3. Optimize database queries
4. Consider batch processing

### System Issues

#### Out of Memory

**Symptoms:**
- MemoryError exceptions
- System slowdown

**Solutions:**
1. Process data in batches
2. Clear unnecessary variables
3. Increase system memory
4. Optimize data structures

## Error Messages Reference

| Error | Cause | Solution |
|-------|-------|----------|
| `ConnectionError` | Network issue | Check connectivity |
| `AuthenticationError` | Bad credentials | Verify API keys |
| `ValidationError` | Invalid data | Check input format |
| `TimeoutError` | Slow response | Increase timeout |
| `RateLimitError` | Too many requests | Add delays between calls |

## Log Analysis

### Log Locations

- Main logs: `logs/automation.log`
- Error logs: `logs/error.log`
- Debug logs: `logs/debug.log`

### Log Levels

- **ERROR** - Critical issues requiring attention
- **WARNING** - Potential problems
- **INFO** - Normal operations
- **DEBUG** - Detailed diagnostic info

### Useful Log Commands

```bash
# View recent errors
grep "ERROR" logs/automation.log | tail -20

# Watch logs in real-time
tail -f logs/automation.log

# Find specific date
grep "2024-01-15" logs/automation.log
```

## Diagnostic Steps

### Step-by-Step Diagnosis

1. **Check Logs**
   ```bash
   tail -100 logs/error.log
   ```

2. **Verify Connectivity**
   ```bash
   python test_connections.py
   ```

3. **Test Individual Components**
   ```bash
   python test_component.py --component api
   ```

4. **Run in Debug Mode**
   ```bash
   python main_script.py --debug
   ```

## When to Escalate

Contact support if:
- Issue persists after trying all solutions
- Error messages are unclear
- System behavior is unexpected
- Data integrity is compromised

## Support Contact

**{self.business_config.get('owner', {}).get('name', '')}**
Email: {self.business_config.get('owner', {}).get('email', '')}
Response: Within 24 business hours

---

*Generated by {self.business_config.get('business', {}).get('name', '')}*
"""

        output_path = self.handoff_path / "01_Documentation" / "04_Troubleshooting_Guide.md"
        with open(output_path, 'w') as f:
            f.write(content)

    def generate_maintenance_guide(self):
        """Generate maintenance recommendations."""
        console.print("  Generating maintenance guide...")

        content = f"""# Maintenance Guide

## Project: {self.project_name}
## Generated: {format_date(datetime.now(), '%B %d, %Y')}

---

## Maintenance Schedule

### Daily Tasks

- [ ] Check automation logs for errors
- [ ] Verify scheduled runs completed
- [ ] Monitor system resources

### Weekly Tasks

- [ ] Review warning messages in logs
- [ ] Check API rate limit usage
- [ ] Backup configuration files
- [ ] Test backup restoration

### Monthly Tasks

- [ ] Update dependencies (`pip install --upgrade`)
- [ ] Review and archive old logs
- [ ] Check for API deprecations
- [ ] Review performance metrics

### Quarterly Tasks

- [ ] Full system audit
- [ ] Security review
- [ ] Update documentation
- [ ] Capacity planning review

## Backup Procedures

### What to Backup

1. Configuration files (`configs/`)
2. Environment files (`.env`)
3. Custom scripts with modifications
4. Log files (retain 90 days)
5. Any local databases

### Backup Commands

```bash
# Create dated backup
tar -czf backup_$(date +%Y%m%d).tar.gz configs/ .env

# Restore from backup
tar -xzf backup_20240115.tar.gz
```

### Backup Storage

- Store backups in multiple locations
- Keep at least 3 recent backups
- Test restoration quarterly

## Updating Dependencies

### Check for Updates

```bash
pip list --outdated
```

### Update All Packages

```bash
pip install --upgrade -r requirements.txt
```

### Best Practices

1. Test in development first
2. Document version changes
3. Have rollback plan ready
4. Update one package at a time for critical systems

## Log Management

### Log Rotation

Set up log rotation to prevent disk space issues:

```bash
# Example logrotate config
/path/to/logs/*.log {{
    weekly
    rotate 12
    compress
    delaycompress
    missingok
    notifempty
}}
```

### Log Retention

- Keep error logs: 1 year
- Keep info logs: 90 days
- Keep debug logs: 30 days

## Security Maintenance

### Credential Rotation

Rotate API keys and tokens:
- Every 90 days for standard keys
- Immediately if compromised

### Security Checklist

- [ ] API keys not in code
- [ ] .env file not in version control
- [ ] Minimal permissions granted
- [ ] Access logs reviewed

## Performance Monitoring

### Key Metrics

- Execution time per run
- Memory usage
- API call count
- Error rate

### Monitoring Commands

```bash
# Check script memory usage
python -m memory_profiler main_script.py

# Time execution
time python main_script.py
```

## Emergency Procedures

### System Down

1. Check logs for immediate cause
2. Verify external dependencies
3. Restart scripts
4. Contact support if unresolved

### Data Issues

1. Stop automated runs
2. Identify scope of issue
3. Restore from backup if needed
4. Verify data integrity

## Support Plan

### Standard Support

- Email support during business hours
- 24-hour response time
- Bug fixes included

### Additional Support Options

Contact {self.business_config.get('owner', {}).get('email', '')} for:
- Extended support packages
- Enhancement requests
- Training sessions

---

*Generated by {self.business_config.get('business', {}).get('name', '')}*
"""

        output_path = self.handoff_path / "06_Maintenance" / "Maintenance_Guide.md"
        with open(output_path, 'w') as f:
            f.write(content)

    def generate_credentials_template(self):
        """Generate secure credential handoff template."""
        console.print("  Generating credentials template...")

        content = f"""# Credential Handoff Document

## Project: {self.project_name}
## Generated: {format_date(datetime.now(), '%B %d, %Y')}

---

## IMPORTANT SECURITY NOTES

- Store this document securely
- Do not share via unsecured channels
- Delete after credentials are configured
- Rotate credentials regularly

---

## Required Credentials

"""
        for cred in self.detected_items['credentials_needed']:
            content += f"""### {cred}

**Where to find:** [Location in source system]
**Format:** API Key / OAuth Token / Username+Password
**Value:**
```
[ENTER CREDENTIAL HERE]
```

---

"""

        content += """
## Environment Variables

Create a `.env` file with:

```
# API Credentials
API_KEY=
API_SECRET=

# Database
DB_HOST=
DB_USER=
DB_PASS=

# Service Accounts
SERVICE_ACCOUNT_EMAIL=
SERVICE_ACCOUNT_KEY=
```

## Access Checklist

- [ ] All credentials obtained
- [ ] Credentials tested
- [ ] .env file created
- [ ] Original document securely deleted

## Credential Storage Best Practices

1. **Never commit to version control**
2. **Use environment variables**
3. **Encrypt at rest**
4. **Limit access to need-to-know**
5. **Rotate regularly**

---

*This document should be destroyed after credentials are configured*
"""

        output_path = self.handoff_path / "05_Credentials" / "CREDENTIALS_TEMPLATE.md"
        with open(output_path, 'w') as f:
            f.write(content)

    def generate_video_script(self):
        """Generate training video script outline."""
        console.print("  Generating video script...")

        content = f"""# Training Video Script

## Project: {self.project_name}
## Total Duration: ~15-20 minutes

---

## Video 1: Overview (3-5 minutes)

### Introduction
- Welcome to the {self.project_name} training
- What you'll learn in this series
- Who this training is for

### System Overview
- What the automation does
- Key benefits
- How it fits into your workflow

### Prerequisites
- Required access
- Software needed
- Basic knowledge assumed

---

## Video 2: Setup and Configuration (5-7 minutes)

### Getting Started
- Where to find the files
- Installation steps
- Dependency installation

### Configuration Walkthrough
- Important configuration files
- Setting up credentials
- Customizing settings

### Testing Setup
- How to verify everything works
- Common setup issues
- Where to find help

---

## Video 3: Daily Operations (5-7 minutes)

### Running the Automation
- Manual execution
- Scheduled execution
- Monitoring progress

### Understanding Outputs
- Where to find results
- How to interpret logs
- Success indicators

### Common Tasks
- Typical daily activities
- Weekly maintenance
- Monthly reviews

---

## Video 4: Troubleshooting (3-5 minutes)

### Reading Logs
- Log file locations
- Understanding log levels
- Finding error messages

### Common Issues
- Connection problems
- Data issues
- Performance problems

### Getting Help
- Self-service resources
- When to escalate
- Support contacts

---

## Recording Notes

### Equipment Needed
- Screen recording software
- Microphone
- Test environment

### Best Practices
- Record in 1080p
- Use consistent pacing
- Include captions
- Show mouse clicks clearly

### Post-Production
- Add intro/outro
- Include timestamps
- Create chapter markers
- Add links to resources

---

*Script generated by {self.business_config.get('business', {}).get('name', '')}*
"""

        output_path = self.handoff_path / "04_Training_Materials" / "Video_Script_Outline.md"
        with open(output_path, 'w') as f:
            f.write(content)

    def generate_handoff_checklist(self):
        """Generate handoff completion checklist."""
        console.print("  Generating handoff checklist...")

        content = f"""# Handoff Completion Checklist

## Project: {self.project_name}
## Handoff Date: {format_date(datetime.now(), '%B %d, %Y')}

---

## Pre-Handoff (Consultant)

### Documentation
- [ ] Architecture overview complete
- [ ] Setup guide complete and tested
- [ ] User manual complete
- [ ] Troubleshooting guide complete
- [ ] Maintenance guide complete
- [ ] Code is documented

### Deliverables
- [ ] All source code included
- [ ] Configuration files templated
- [ ] Test scripts included
- [ ] Sample data provided

### Testing
- [ ] All features tested
- [ ] Error handling verified
- [ ] Performance acceptable
- [ ] Security review complete

### Knowledge Transfer
- [ ] Training materials created
- [ ] Video scripts prepared
- [ ] FAQs documented

---

## During Handoff Meeting

### Review Session
- [ ] Walk through architecture
- [ ] Demonstrate key features
- [ ] Show monitoring/logging
- [ ] Review troubleshooting steps

### Access Verification
- [ ] Client has all credentials
- [ ] Client can run automation
- [ ] Client can access logs
- [ ] Client can modify configs

### Q&A
- [ ] All questions addressed
- [ ] Action items documented
- [ ] Follow-up scheduled

---

## Post-Handoff (Client)

### Immediate (Day 1)
- [ ] Package downloaded
- [ ] Documentation reviewed
- [ ] Credentials configured
- [ ] Test run completed

### First Week
- [ ] Daily operations started
- [ ] Monitoring configured
- [ ] Team access set up
- [ ] Questions submitted

### First Month
- [ ] All features used
- [ ] First maintenance completed
- [ ] Issues resolved
- [ ] Feedback provided

---

## Sign-Off

### Consultant Confirmation
I confirm that all deliverables have been provided and the client has been trained.

Name: _______________________
Date: _______________________
Signature: ___________________

### Client Acceptance
I confirm receipt of all deliverables and successful knowledge transfer.

Name: _______________________
Date: _______________________
Signature: ___________________

---

## Support Information

**Support Period:** 30 days post-handoff
**Contact:** {self.business_config.get('owner', {}).get('email', '')}
**Response Time:** Within 24 business hours

---

*Generated by {self.business_config.get('business', {}).get('name', '')}*
"""

        output_path = self.handoff_path / "Handoff_Checklist.md"
        with open(output_path, 'w') as f:
            f.write(content)

    def copy_source_files(self):
        """Copy source code and configs to handoff package."""
        console.print("  Copying source files...")

        # Copy scripts
        for script in self.detected_items['scripts']:
            relative = script.relative_to(self.project_path)
            dest = self.handoff_path / "02_Source_Code" / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(script, dest)

        # Copy configs (with sensitive data removed)
        for config in self.detected_items['configs']:
            relative = config.relative_to(self.project_path)
            dest = self.handoff_path / "03_Configurations" / relative
            dest.parent.mkdir(parents=True, exist_ok=True)

            # Template sensitive values
            if config.suffix in ['.yaml', '.yml', '.json', '.env']:
                self._copy_and_template_config(config, dest)
            else:
                shutil.copy2(config, dest)

    def _copy_and_template_config(self, source: Path, dest: Path):
        """Copy config file with sensitive values templated."""
        with open(source, 'r') as f:
            content = f.read()

        # Replace common sensitive patterns
        patterns = [
            (r'(api_key["\']?\s*[:=]\s*["\']?)[^"\'\n]+', r'\1YOUR_API_KEY_HERE'),
            (r'(password["\']?\s*[:=]\s*["\']?)[^"\'\n]+', r'\1YOUR_PASSWORD_HERE'),
            (r'(token["\']?\s*[:=]\s*["\']?)[^"\'\n]+', r'\1YOUR_TOKEN_HERE'),
            (r'(secret["\']?\s*[:=]\s*["\']?)[^"\'\n]+', r'\1YOUR_SECRET_HERE'),
        ]

        for pattern, replacement in patterns:
            content = re.sub(pattern, replacement, content, flags=re.IGNORECASE)

        with open(dest, 'w') as f:
            f.write(content)

    def generate_email_template(self):
        """Generate email template for sending handoff."""
        console.print("  Generating email template...")

        content = f"""Subject: Project Handoff Package - {self.project_name}

Hi [Client Name],

I'm pleased to share the complete handoff package for your {self.project_name} project!

## What's Included

**Documentation**
- Architecture Overview
- Setup & Installation Guide
- User Manual
- Troubleshooting Guide
- Maintenance Recommendations

**Deliverables**
- All source code and scripts
- Configuration templates
- Credential setup guide
- Training materials

## Getting Started

1. Download and extract the attached package
2. Review the Setup Guide in `01_Documentation`
3. Configure credentials using the template in `05_Credentials`
4. Run the test script to verify setup

## Training Session

Let's schedule a 30-minute walkthrough to review the system together. Please use my calendar link to book a time:
{self.business_config.get('owner', {}).get('calendar_link', '[Calendar Link]')}

## Support

You have 30 days of complimentary support included. Feel free to reach out with any questions:
- Email: {self.business_config.get('owner', {}).get('email', '')}
- Response Time: Within 24 business hours

## Next Steps

1. [ ] Download and review package
2. [ ] Schedule training session
3. [ ] Configure credentials
4. [ ] Run first test

Thank you for your partnership on this project. I'm confident this automation will serve you well!

Best regards,

{self.business_config.get('owner', {}).get('name', '')}
{self.business_config.get('business', {}).get('name', '')}
{self.business_config.get('owner', {}).get('email', '')}
"""

        output_path = self.handoff_path / "EMAIL_TEMPLATE.md"
        with open(output_path, 'w') as f:
            f.write(content)

    def create_zip_package(self):
        """Create final ZIP package."""
        console.print("[blue]Creating ZIP package...[/blue]")

        zip_path = self.handoff_path.parent / f"{self.handoff_path.name}.zip"
        create_zip_package(
            str(self.handoff_path),
            str(zip_path),
            exclude_patterns=['*.pyc', '__pycache__', '.git']
        )

        size = format_file_size(zip_path.stat().st_size)
        console.print(f"  [green]✓[/green] Created: {zip_path.name} ({size})")

        return zip_path

    def _extract_docstring(self, file_path: Path) -> str:
        """Extract docstring from Python file."""
        if file_path.suffix != '.py':
            return ""

        try:
            with open(file_path, 'r') as f:
                content = f.read()

            # Simple docstring extraction
            match = re.search(r'"""(.*?)"""', content, re.DOTALL)
            if match:
                docstring = match.group(1).strip()
                # Get first line
                return docstring.split('\n')[0]
        except Exception:
            pass

        return ""

    def generate(self):
        """Generate complete handoff package."""
        console.print(Panel(
            f"[bold]Generating Handoff Package[/bold]\n"
            f"Project: {self.project_name}",
            border_style="blue"
        ))

        self.detect_project_contents()
        self.create_handoff_structure()

        console.print("\n[blue]Generating documentation...[/blue]")
        self.generate_architecture_doc()
        self.generate_setup_guide()
        self.generate_user_manual()
        self.generate_troubleshooting_guide()
        self.generate_maintenance_guide()
        self.generate_credentials_template()
        self.generate_video_script()
        self.generate_handoff_checklist()
        self.copy_source_files()
        self.generate_email_template()

        zip_path = self.create_zip_package()

        console.print("\n")
        console.print(Panel(
            f"[bold green]Handoff package generated![/bold green]\n\n"
            f"Folder: {self.handoff_path}\n"
            f"ZIP: {zip_path}\n\n"
            f"Next Steps:\n"
            f"  1. Review generated documentation\n"
            f"  2. Customize as needed\n"
            f"  3. Send to client using email template",
            title="Complete",
            border_style="green"
        ))

        return self.handoff_path


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Generate client handoff package"
    )

    parser.add_argument(
        '--project',
        help="Project name (looks in data/projects/)"
    )
    parser.add_argument(
        '--path',
        help="Direct path to project folder"
    )

    args = parser.parse_args()

    # Determine project path
    if args.path:
        project_path = Path(args.path)
    elif args.project:
        project_path = get_base_path() / "data" / "projects" / args.project
    else:
        console.print("[red]Error: Specify --project or --path[/red]")
        sys.exit(1)

    if not project_path.exists():
        console.print(f"[red]Error: Project not found: {project_path}[/red]")
        sys.exit(1)

    # Generate handoff
    generator = HandoffGenerator(str(project_path))
    generator.generate()


if __name__ == "__main__":
    main()
