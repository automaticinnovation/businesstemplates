# Business Automation Templates

A comprehensive suite of production-ready automation templates for running an automation consulting practice. Eliminate manual setup work, ensure consistency across client engagements, and look professional at every touchpoint.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run setup wizard
python setup.py

# 3. Start the dashboard
python dashboard.py

# 4. Open http://localhost:5000 in your browser
```

## Overview

This system automates the repetitive tasks in your consulting business:

- **Project Setup** - Create standardized project infrastructure in seconds
- **Handoff Packages** - Generate professional deliverable packages automatically
- **Testing Framework** - Validate automations before deployment
- **Discovery Processing** - Turn call notes into proposals instantly
- **Client Onboarding** - Automated email sequences and tracking
- **Time & Profitability** - Track every hour and know what's profitable
- **Communications** - Professional templates for every situation
- **Portfolio Generation** - Create case studies from completed projects

## System Architecture

```
businesstemplates/
├── config/
│   └── business_config.yaml    # Master configuration
├── templates/
│   ├── project_setup/          # Project initialization
│   ├── handoff_generator/      # Deliverable packaging
│   ├── testing_framework/      # Automation testing
│   ├── discovery_system/       # Discovery to proposal
│   ├── onboarding_sequence/    # Client onboarding
│   ├── project_analytics/      # Time & profitability
│   ├── communication_templates/# Email templates
│   └── portfolio_generator/    # Case studies
├── utils/                      # Shared utilities
├── data/                       # Project data storage
├── assets/                     # Branding assets
├── dashboard.py                # Web dashboard
├── setup.py                    # Setup wizard
└── requirements.txt            # Dependencies
```

## Template Systems

### 1. Client Project Setup (`templates/project_setup/`)

Automates complete project initialization:

```bash
# Using a config file
python templates/project_setup/setup_project.py --config project.yaml

# Using command line
python templates/project_setup/setup_project.py \
  --client "Acme Corp" \
  --type workflow \
  --email "client@acme.com"
```

**Creates:**
- Local folder structure with standard phases
- Git repository with .gitignore and README
- Google Drive folder (shared with client)
- Project management board with phases
- Project documentation (brief, checklist, timeline)
- Welcome email to client
- Tracking entry in your system

**Project Types:** `migration`, `integration`, `workflow`, `fullstack`

### 2. Handoff Package Generator (`templates/handoff_generator/`)

Generates professional client deliverable packages:

```bash
python templates/handoff_generator/generate_handoff.py --project "Acme Corp"
```

**Auto-generates:**
- Architecture overview
- Setup & installation guide
- User manual
- Troubleshooting guide
- Maintenance recommendations
- Credential handoff template
- Training video script outline
- Handoff checklist
- Email template for delivery
- Organized ZIP file

### 3. Automation Testing Framework (`templates/testing_framework/`)

Test your automations before deployment:

```bash
python templates/testing_framework/test_automation.py --project "Acme Corp"
python templates/testing_framework/test_automation.py --project "Acme Corp" --full --report
```

**Tests:**
- Environment setup
- Configuration validation
- API connections
- Data handling
- Integration points
- Error handling
- Performance (optional)

### 4. Discovery Call Documentation (`templates/discovery_system/`)

Transform discovery calls into proposals:

```bash
# Interactive capture
python templates/discovery_system/discovery_processor.py --interactive

# From existing notes
python templates/discovery_system/discovery_processor.py --notes call_notes.yaml
```

**Generates:**
- Follow-up email
- Project scope document
- Proposal with pricing tiers
- Technical requirements checklist
- Project setup configuration

### 5. Client Onboarding Sequence (`templates/onboarding_sequence/`)

Automated onboarding workflow:

```bash
# Start onboarding
python templates/onboarding_sequence/onboarding_manager.py \
  --client "Acme Corp" \
  --email "client@acme.com"

# Check status
python templates/onboarding_sequence/onboarding_manager.py --status

# Update checklist
python templates/onboarding_sequence/onboarding_manager.py --update "Acme Corp" credentials
```

**Includes:**
- Welcome email sequence
- Information gathering
- Credential collection
- Progress tracking
- Automated reminders
- Completion report

### 6. Project Time Tracking & Analytics (`templates/project_analytics/`)

Track time and analyze profitability:

```bash
# Log time
python templates/project_analytics/analytics_tracker.py \
  --log --project "Acme Corp" --hours 2.5 --task development

# View profitability
python templates/project_analytics/analytics_tracker.py --profitability

# Monthly report
python templates/project_analytics/analytics_tracker.py --report monthly

# Export for accounting
python templates/project_analytics/analytics_tracker.py --export --year 2024
```

### 7. Communication Templates (`templates/communication_templates/`)

Professional email templates:

```bash
# List templates
python templates/communication_templates/template_manager.py --list

# Generate interactively
python templates/communication_templates/template_manager.py \
  --template status_update --interactive

# Weekly report
python templates/communication_templates/template_manager.py \
  --weekly-report --project "Acme Corp"
```

**Templates:** status updates, milestone completions, blocker notifications, change requests, delay notifications, invoice reminders, meeting agendas, follow-ups, upsell suggestions

### 8. Portfolio & Case Study Generator (`templates/portfolio_generator/`)

Generate portfolio content from projects:

```bash
# Add project
python templates/portfolio_generator/generate_portfolio.py --add

# Add testimonial
python templates/portfolio_generator/generate_portfolio.py --testimonial

# Generate website content
python templates/portfolio_generator/generate_portfolio.py --website
```

## Dashboard

Web-based business dashboard:

```bash
python dashboard.py
# Open http://localhost:5000
```

**Shows:**
- Active projects and status
- Hours and revenue this month
- Upcoming deadlines
- Quick action buttons
- Key business metrics

## Configuration

### Master Config (`config/business_config.yaml`)

```yaml
business:
  name: "Your Business Name"
  email: "hello@yourbusiness.com"

owner:
  name: "Your Name"
  calendar_link: "https://calendly.com/you"

pricing:
  hourly_rate: 150

branding:
  primary_color: "#2563EB"
```

### Environment Variables (`.env`)

```bash
EMAIL_PASSWORD=your_app_password
PM_API_KEY=your_project_management_key
```

## Typical Project Lifecycle

1. **Discovery Call**
   ```bash
   python templates/discovery_system/discovery_processor.py --interactive
   ```

2. **Send Proposal** → Review generated proposal and send to client

3. **Start Onboarding**
   ```bash
   python templates/onboarding_sequence/onboarding_manager.py \
     --client "Client Name" --email "client@email.com"
   ```

4. **Set Up Project**
   ```bash
   python templates/project_setup/setup_project.py --config client_config.yaml
   ```

5. **Track Time** (throughout project)
   ```bash
   python templates/project_analytics/analytics_tracker.py \
     --log --project "Client" --hours 2 --task development
   ```

6. **Send Updates** (weekly)
   ```bash
   python templates/communication_templates/template_manager.py \
     --weekly-report --project "Client"
   ```

7. **Test Before Delivery**
   ```bash
   python templates/testing_framework/test_automation.py --project "Client" --full
   ```

8. **Generate Handoff**
   ```bash
   python templates/handoff_generator/generate_handoff.py --project "Client"
   ```

9. **Add to Portfolio**
   ```bash
   python templates/portfolio_generator/generate_portfolio.py --add
   ```

10. **Analyze Profitability**
    ```bash
    python templates/project_analytics/analytics_tracker.py --profitability
    ```

## Best Practices

### Consistency
- Use the same project structure for every client
- Send weekly updates using templates
- Always generate handoff packages

### Time Tracking
- Log time immediately after working
- Use consistent task types
- Track all billable and non-billable time

### Documentation
- Keep discovery notes in the system
- Generate case studies for every project
- Collect testimonials at project end

### Quality
- Run tests before every deployment
- Use the handoff checklist
- Get sign-off on deliverables

## Integrations

### Google Drive
Place `google_credentials.json` in `config/` and enable in config.

### Project Management (Asana/Trello)
Set `PM_API_KEY` environment variable and configure in `business_config.yaml`.

### Email
Configure SMTP settings and set `EMAIL_PASSWORD` environment variable.

## Customization

### Adding Project Types
Edit `project_types` in `business_config.yaml`:

```yaml
project_types:
  custom_type:
    name: "Custom Project"
    description: "Description here"
    default_phases:
      - "Phase 1"
      - "Phase 2"
    typical_duration_weeks: 3
    base_price: 5000
```

### Custom Email Templates
Add templates to `templates/communication_templates/email/` using Jinja2 syntax.

### Branding
Update colors and fonts in `business_config.yaml` under `branding`.

## Support

For issues or feature requests:
- GitHub Issues: [Report issues here]
- Documentation: See `/docs` folder

## License

MIT License - Use freely for your consulting business.

---

Built for automation consultants who want to spend less time on admin and more time delivering value.
