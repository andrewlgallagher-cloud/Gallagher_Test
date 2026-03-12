# 🤖 AI Sales Assistant

An AI-powered sales assistant for technology sellers, built on **Claude Opus 4.6** with deep integrations into the modern SaaS sales stack.

## What It Does

Automates and streamlines the most time-consuming parts of a technology seller's day:

| Task | How It Helps |
|------|-------------|
| **Morning Briefing** | Pulls action items from Granola, hot deals from CRM, call insights from Gong, email signals from Apollo — all in one 5-minute brief |
| **Post-Call Automation** | After any call: auto-generates meeting recap, updates CRM, drafts follow-up email, extracts action items |
| **Deal Reviews** | Full MEDDIC analysis pulling data from Gong, CRM, and Granola — flags risks and recommends next steps |
| **Meeting Prep** | 10-minute pre-meeting brief: company research, contact intel, discovery questions, competitive positioning |
| **Follow-Up Emails** | Personalized, ready-to-send follow-up emails leveraging call transcripts and company news |
| **Pipeline Reviews** | Forecast vs. quota analysis, at-risk deal identification, prioritized weekly action plan |
| **Prospect Research** | Deep research on any company/contact — tech stack, intent signals, personalization hooks |
| **Sequence Enrollment** | Find and enroll the right prospects in the right Apollo sequences |
| **Competitive Intel** | Live battle cards, win strategy, objection handlers for specific deals |

## Integrations

| Platform | Capabilities |
|---------|-------------|
| **Apollo.io** | 275M+ contact search, lead enrichment, email verification, sequence enrollment, engagement tracking |
| **Gong** | Call recordings, transcripts, deal intelligence, AI insights, action items, team performance |
| **Granola** | AI meeting notes, action item capture, meeting history, recap generation |
| **Salesforce / HubSpot** | Pipeline management, deal updates, activity logging, forecast, account 360° |
| **SendGrid / Gmail** | Personalized email drafting and sending, open/click tracking, template management |
| **Research Engine** | Company intelligence, news monitoring, competitive intel, intent signals |

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY (required)
# Add other API keys as needed
```

Minimum required:
```env
ANTHROPIC_API_KEY=sk-ant-...
SELLER_NAME=Your Name
SELLER_COMPANY=Your Company
SELLER_TITLE=Account Executive
```

### 3. Run

```bash
# Interactive chat
python main.py

# Run a specific workflow immediately
python main.py --workflow morning_briefing

# Demo mode (walks through sample interactions)
python main.py --demo

# List all workflows
python main.py workflows
```

## Usage

### Interactive Chat

Just type naturally — the assistant understands sales context:

```
You: What's the status of my TechCorp deal and what should I do next?
You: Draft a follow-up email to Sarah Mitchell from our call yesterday
You: Prepare me for my DataStream IO call tomorrow
You: Who are the top prospects to target at Series B SaaS companies?
You: We have Harness in our DataStream deal — how do I win?
```

### Command Shortcuts

| Command | Action |
|---------|--------|
| `/workflow morning_briefing` | Run morning briefing |
| `/pipeline` | Full pipeline review |
| `/briefing` | Morning briefing shortcut |
| `/deal TechCorp` | Deal review for TechCorp |
| `/prep DataStream` | Meeting prep for DataStream |
| `/research Acme Corp` | Prospect research |
| `/competitive Harness` | Battle card for Harness |
| `/workflows` | List all workflows |
| `/clear` | Reset conversation |
| `/help` | Show help |

### Run Workflows Directly

```bash
# Morning briefing
python main.py workflow morning_briefing

# Deal review for a specific deal
python main.py workflow deal_review --deal "TechCorp Platform Expansion"

# Meeting prep
python main.py workflow meeting_prep --account "DataStream IO"

# Competitive analysis
python main.py workflow competitive_analysis --deal "DataStream"

# List all workflows
python main.py workflow list
```

## Architecture

```
sales_assistant/
├── assistant.py              # Core Claude agent (streaming, tool loop)
├── config.py                 # Configuration + .env loading
├── tools/
│   ├── apollo.py             # Apollo.io integration
│   ├── gong.py               # Gong integration
│   ├── granola.py            # Granola integration
│   ├── crm.py                # Salesforce / HubSpot
│   ├── email_tool.py         # Email (SendGrid / Gmail)
│   ├── research.py           # Company & person intelligence
│   └── registry.py           # Tool dispatch + Claude schemas
├── workflows/
│   └── prompts.py            # Structured workflow prompts
└── ui/
    └── cli.py                # Rich terminal UI
```

## Connecting Real APIs

Each integration has a feature flag. Set to `true` in your `.env` to use the live API:

```env
USE_LIVE_APOLLO=true
APOLLO_API_KEY=your_key

USE_LIVE_GONG=true
GONG_ACCESS_KEY=your_key
GONG_ACCESS_KEY_SECRET=your_secret

USE_LIVE_GRANOLA=true
GRANOLA_API_KEY=your_key

USE_LIVE_CRM=true
CRM_TYPE=salesforce
SALESFORCE_ACCESS_TOKEN=your_token
SALESFORCE_INSTANCE_URL=https://yourorg.salesforce.com

USE_LIVE_EMAIL=true
EMAIL_PROVIDER=sendgrid
SENDGRID_API_KEY=your_key
```

When flags are `false` (default), the system runs with rich demo data so you can explore all capabilities immediately.

## Extending the Assistant

### Adding a New Tool Integration

1. Create `sales_assistant/tools/mytool.py` with your client class
2. Add tool definitions to `registry.py` (JSON schema format)
3. Register the handler in `build_tool_registry()`
4. The assistant automatically gains access to the new tools

### Adding a New Workflow

Add a new entry to `WORKFLOW_CATALOG` and a matching prompt in `get_workflow_prompt()` in `sales_assistant/workflows/prompts.py`.

### Integrating Additional SaaS Tools

The architecture supports easy addition of:
- **Outreach / Salesloft** — sequence management
- **LinkedIn Sales Navigator** — prospect research
- **ZoomInfo / Clearbit** — data enrichment
- **Clari / Boostup** — AI forecasting
- **Chorus / Wingman** — alternative call intelligence
- **Slack** — notifications and deal room updates

## Model

Uses **Claude Opus 4.6** with adaptive thinking for complex analysis, and streaming for all responses. The assistant maintains conversation history for multi-turn interactions.
