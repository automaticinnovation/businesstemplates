# Quick Reference Guide

## Common Commands

### Project Lifecycle

| Task | Command |
|------|---------|
| Process discovery call | `python templates/discovery_system/discovery_processor.py --interactive` |
| Start client onboarding | `python templates/onboarding_sequence/onboarding_manager.py --client "Name" --email "email"` |
| Set up new project | `python templates/project_setup/setup_project.py --config config.yaml` |
| Log time | `python templates/project_analytics/analytics_tracker.py --log --project "Name" --hours 2 --task dev` |
| Send status update | `python templates/communication_templates/template_manager.py --weekly-report --project "Name"` |
| Run tests | `python templates/testing_framework/test_automation.py --project "Name" --full` |
| Generate handoff | `python templates/handoff_generator/generate_handoff.py --project "Name"` |
| Add to portfolio | `python templates/portfolio_generator/generate_portfolio.py --add` |

### Analytics & Reports

| Task | Command |
|------|---------|
| View profitability | `python templates/project_analytics/analytics_tracker.py --profitability` |
| Monthly report | `python templates/project_analytics/analytics_tracker.py --report monthly` |
| Export for accounting | `python templates/project_analytics/analytics_tracker.py --export --year 2024` |
| Project summary | `python templates/project_analytics/analytics_tracker.py --summary "Project Name"` |

### Communication

| Task | Command |
|------|---------|
| List templates | `python templates/communication_templates/template_manager.py --list` |
| Generate template | `python templates/communication_templates/template_manager.py --template status_update --interactive` |

### Management

| Task | Command |
|------|---------|
| Start dashboard | `python dashboard.py` |
| Check onboarding status | `python templates/onboarding_sequence/onboarding_manager.py --status` |
| Update onboarding item | `python templates/onboarding_sequence/onboarding_manager.py --update "Client" item_id` |

## Project Types

- `migration` - System migrations
- `integration` - API integrations
- `workflow` - Workflow automation
- `fullstack` - Comprehensive projects

## Task Types for Time Tracking

- `discovery` - Client meetings, requirements
- `development` - Writing code
- `testing` - Testing and validation
- `documentation` - Docs and training
- `communication` - Emails, calls
- `admin` - Project management

## Template Categories

- `progress` - Status updates, milestones
- `urgent` - Blockers, delays
- `scope` - Change requests
- `billing` - Invoices, payments
- `meeting` - Agendas, follow-ups
- `sales` - Upsells, proposals

## File Locations

| Data | Path |
|------|------|
| Projects | `data/projects/` |
| Time logs | `data/analytics/time_log.yaml` |
| Onboarding | `data/onboarding/` |
| Proposals | `data/proposals/` |
| Portfolio | `data/portfolio/` |
| Config | `config/business_config.yaml` |

## Keyboard Shortcuts (Dashboard)

- `Ctrl+C` - Stop dashboard server
- `F5` / `Cmd+R` - Refresh dashboard

## Common Flags

- `--help` - Show help for any command
- `--interactive` - Interactive mode
- `--project "Name"` - Specify project
- `--full` - Run full/extended version
- `--report` - Generate report

## Environment Variables

```bash
EMAIL_PASSWORD      # SMTP password
PM_API_KEY         # Project management API
TRELLO_TOKEN       # Trello API token
```
