#!/usr/bin/env python3
"""
Business Automation Templates - Setup Wizard

Interactive setup to configure your business automation templates.
Run this first to personalize the system for your business.

Usage:
    python setup.py
"""

import os
import sys
from pathlib import Path
import yaml

# Simple setup without rich for initial run
def setup():
    """Run the setup wizard."""
    print("\n" + "="*60)
    print("  Business Automation Templates - Setup Wizard")
    print("="*60 + "\n")

    print("This wizard will help you configure the automation templates")
    print("for your consulting business.\n")

    # Load existing config
    config_path = Path(__file__).parent / "config" / "business_config.yaml"

    if config_path.exists():
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
    else:
        print("Error: business_config.yaml not found")
        sys.exit(1)

    # Business Information
    print("-" * 40)
    print("Business Information")
    print("-" * 40)

    config['business']['name'] = input(f"Business Name [{config['business'].get('name', '')}]: ").strip() or config['business'].get('name', '')
    config['business']['email'] = input(f"Business Email [{config['business'].get('email', '')}]: ").strip() or config['business'].get('email', '')
    config['business']['phone'] = input(f"Phone [{config['business'].get('phone', '')}]: ").strip() or config['business'].get('phone', '')
    config['business']['website'] = input(f"Website [{config['business'].get('website', '')}]: ").strip() or config['business'].get('website', '')
    config['business']['tagline'] = input(f"Tagline [{config['business'].get('tagline', '')}]: ").strip() or config['business'].get('tagline', '')

    # Owner Information
    print("\n" + "-" * 40)
    print("Owner Information")
    print("-" * 40)

    config['owner']['name'] = input(f"Your Name [{config['owner'].get('name', '')}]: ").strip() or config['owner'].get('name', '')
    config['owner']['email'] = input(f"Your Email [{config['owner'].get('email', '')}]: ").strip() or config['owner'].get('email', '')
    config['owner']['calendar_link'] = input(f"Calendar Link (Calendly, etc.) [{config['owner'].get('calendar_link', '')}]: ").strip() or config['owner'].get('calendar_link', '')

    # Pricing
    print("\n" + "-" * 40)
    print("Pricing")
    print("-" * 40)

    rate_input = input(f"Hourly Rate [{config['pricing'].get('hourly_rate', 150)}]: ").strip()
    if rate_input:
        config['pricing']['hourly_rate'] = int(rate_input)

    # Branding Colors
    print("\n" + "-" * 40)
    print("Branding Colors (hex format, e.g., #2563EB)")
    print("-" * 40)

    config['branding']['primary_color'] = input(f"Primary Color [{config['branding'].get('primary_color', '#2563EB')}]: ").strip() or config['branding'].get('primary_color', '#2563EB')
    config['branding']['accent_color'] = input(f"Accent Color [{config['branding'].get('accent_color', '#10B981')}]: ").strip() or config['branding'].get('accent_color', '#10B981')

    # Save configuration
    print("\n" + "-" * 40)
    print("Saving Configuration...")
    print("-" * 40)

    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)

    print(f"\n✓ Configuration saved to: {config_path}")

    # Create directories
    print("\nCreating data directories...")
    base_path = Path(__file__).parent

    directories = [
        "data/projects",
        "data/clients",
        "data/analytics",
        "data/onboarding",
        "data/portfolio/projects",
        "data/portfolio/case_studies",
        "data/proposals",
        "data/discovery_calls",
        "data/email_queue",
        "assets/branding",
        "backups"
    ]

    for dir_path in directories:
        full_path = base_path / dir_path
        full_path.mkdir(parents=True, exist_ok=True)
        print(f"  ✓ {dir_path}")

    # Environment file
    env_example = base_path / ".env.example"
    env_file = base_path / ".env"

    if not env_file.exists():
        env_content = """# Business Automation Templates - Environment Variables

# Email Configuration
EMAIL_PASSWORD=your_app_password_here

# Project Management API
PM_API_KEY=your_pm_api_key_here

# Google Drive (optional)
# Place google_credentials.json in config/

# Trello (if using)
TRELLO_TOKEN=your_trello_token_here
"""
        with open(env_example, 'w') as f:
            f.write(env_content)
        print(f"\n✓ Created .env.example - copy to .env and add your credentials")

    # Final instructions
    print("\n" + "="*60)
    print("  Setup Complete!")
    print("="*60)

    print(f"""
Next Steps:

1. Add your logo to: assets/branding/logo.png

2. Set up environment variables:
   cp .env.example .env
   # Edit .env with your credentials

3. Install dependencies:
   pip install -r requirements.txt

4. Start the dashboard:
   python dashboard.py

5. Create your first project:
   python templates/project_setup/setup_project.py --interactive

Quick Reference:
- Project Setup:    python templates/project_setup/setup_project.py
- Handoff Package:  python templates/handoff_generator/generate_handoff.py
- Run Tests:        python templates/testing_framework/test_automation.py
- Discovery Docs:   python templates/discovery_system/discovery_processor.py
- Onboarding:       python templates/onboarding_sequence/onboarding_manager.py
- Time Tracking:    python templates/project_analytics/analytics_tracker.py
- Communications:   python templates/communication_templates/template_manager.py
- Portfolio:        python templates/portfolio_generator/generate_portfolio.py
- Dashboard:        python dashboard.py

Documentation: See README.md for full documentation
""")

if __name__ == "__main__":
    setup()
