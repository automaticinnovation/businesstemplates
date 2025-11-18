# Project Lifecycle Workflow

## Overview Diagram

```
┌─────────────────┐
│  Discovery Call │
│  (discovery_    │
│   processor)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Send Proposal   │
│ (generated      │
│  documents)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Client Signs    │
│ Contract        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Start           │
│ Onboarding      │
│ (onboarding_    │
│  manager)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Set Up Project  │
│ (setup_project) │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│         ACTIVE DEVELOPMENT          │
├─────────────────────────────────────┤
│                                     │
│  ┌─────────┐  ┌─────────────────┐   │
│  │ Log Time│  │ Send Weekly     │   │
│  │(tracker)│  │ Updates         │   │
│  └────┬────┘  │ (template_      │   │
│       │       │  manager)       │   │
│       │       └─────────────────┘   │
│       │                             │
└───────┼─────────────────────────────┘
        │
        ▼
┌─────────────────┐
│ Test Automation │
│ (test_          │
│  automation)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Generate        │
│ Handoff Package │
│ (generate_      │
│  handoff)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Client Training │
│ & Delivery      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Project         │
│ Complete        │
└────────┬────────┘
         │
         ├───────────────────┐
         │                   │
         ▼                   ▼
┌─────────────────┐  ┌─────────────────┐
│ Add to          │  │ Analyze         │
│ Portfolio       │  │ Profitability   │
│ (portfolio_     │  │ (analytics_     │
│  generator)     │  │  tracker)       │
└─────────────────┘  └─────────────────┘
```

## Template Connections

### Discovery → Project Setup

The discovery processor generates a `project_config.yaml` that can be directly used by the project setup:

```
discovery_processor --interactive
         │
         ▼
    project_config.yaml
         │
         ▼
setup_project --config project_config.yaml
```

### Project Setup → Onboarding

Project setup automatically:
- Sends welcome email (first onboarding email)
- Creates tracking entry
- Sets up integrations

### Time Tracking → Reports

```
Log entries (daily)
         │
         ▼
   time_log.yaml
         │
    ┌────┴────┐
    ▼         ▼
Monthly    Profitability
Report     Analysis
```

### Project → Handoff

Handoff generator auto-detects project contents:
- Scripts and code
- Configuration files
- Documentation
- Test files

### Project → Portfolio

After completion, add project to portfolio:
- Creates case study
- Generates website content
- Manages testimonials

## Data Flow

```
┌──────────────┐
│    Input     │
├──────────────┤
│ • Discovery  │
│   notes      │
│ • Time logs  │
│ • Project    │
│   files      │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Processing  │
├──────────────┤
│ • Templates  │
│ • Generators │
│ • Analyzers  │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   Output     │
├──────────────┤
│ • Documents  │
│ • Reports    │
│ • Emails     │
│ • Packages   │
└──────────────┘
```

## Integration Points

### Email
- Welcome emails
- Onboarding sequence
- Status updates
- Handoff delivery

### Project Management
- Board creation
- Task management
- Phase tracking

### Google Drive
- Folder creation
- Client sharing
- Document storage

### Calendar
- Kickoff scheduling
- Check-in meetings
