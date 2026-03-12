# Sales Assistant — AI-Powered B2B Sales Copilot

An intelligent sales assistant built on **Claude claude-opus-4-6** that deeply integrates with modern SaaS sales tools to automate repetitive tasks, surface insights, and help technology sellers close more deals faster.

## Integrations

| Tool | What it enables |
|------|----------------|
| **Apollo.io** | Contact & company enrichment, buyer intent signals, stakeholder discovery, sequence enrollment |
| **Gong.io** | Call transcripts, AI insights, deal intelligence, rep performance analytics |
| **Granola** | Meeting notes, action item extraction, cross-meeting search |
| **HubSpot / Salesforce** | Pipeline management, deal updates, activity logging, task creation |
| **Gmail** | Follow-up email drafting & sending, template library, email history |
| **Research** | Company news, LinkedIn hiring signals, trigger event detection |

## Key Workflows

### 🌅 Daily Briefing
Get a complete morning brief: open action items from Granola, at-risk deals, pipeline health, and your top 3 priorities for the day.

```bash
sales-assistant brief
```

### 💼 Deal Review
AI-powered deal analysis using real data from Gong (engagement signals), CRM (stage/activity), and Granola (meeting context). Get health scores, risk flags, and specific recommended actions.

```bash
sales-assistant review                    # Full pipeline
sales-assistant review deal_abc123        # Specific deal
```

### 🎯 Meeting Prep
One-command meeting briefing: company research, contact enrichment, prior meeting notes, Gong call history, tailored discovery questions, and anticipated objections.

```bash
sales-assistant prep "Acme Corp" --type discovery
sales-assistant prep "TechCo" --type demo --attendees "john@techco.com,sarah@techco.com"
```

### ⚡ Post-Call Workflow
After every call, automate: pull Gong insights, update CRM deal stage/next steps, log call summary, draft follow-up email, create follow-up task. Under 5 minutes of manual work → under 30 seconds.

```bash
sales-assistant postcall --call call_id_123 --deal deal_id_456
```

### 📧 Follow-Up Email
Context-aware email drafting that references specific meeting points, confirms action items, and includes a clear CTA. Always shows draft before sending.

```bash
sales-assistant followup "John Smith" "Acme Corp" "Discovery call, discussed deployment pipeline pain" --goal "Schedule engineering team demo"
```

### 🔍 Prospect Research
Full company brief: firmographics, tech stack, funding, headcount trends, buyer intent, stakeholder map, news triggers, and LinkedIn hiring signals.

```bash
sales-assistant prospect "Acme Corp" --domain acmecorp.com
```

### 📈 Pipeline Forecast
AI forecast that adjusts CRM probabilities based on actual Gong engagement signals and meeting activity — not just deal stage. Categorizes into committed, upside, and at-risk.

```bash
sales-assistant forecast --owner rep@company.com
```

## Quick Start

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env and add your API keys
```

**Minimum required:**
```
ANTHROPIC_API_KEY=sk-ant-...
```

**Optional (enables real data; runs in mock mode without):**
```
APOLLO_API_KEY=...
GONG_ACCESS_KEY=...
GONG_ACCESS_KEY_SECRET=...
GRANOLA_API_KEY=...
HUBSPOT_API_KEY=...
SENDER_EMAIL=you@company.com
GMAIL_CLIENT_ID=...
GMAIL_REFRESH_TOKEN=...
```

> **Mock Mode**: Without API keys, the assistant uses realistic sample data. This lets you explore all workflows before configuring integrations.

### 3. Run

**Web UI (recommended for first use):**
```bash
python main.py
# → Opens at http://localhost:8000
```

**Interactive CLI:**
```bash
sales-assistant chat
```

**Or use a specific workflow:**
```bash
sales-assistant brief              # Daily briefing
sales-assistant review             # Deal review
sales-assistant forecast           # Pipeline forecast
```

## Architecture

```
src/sales_assistant/
├── agent.py              # Core Claude claude-opus-4-6 agent with agentic loop
├── cli.py                # Rich terminal UI (Typer)
├── api.py                # FastAPI web server + React-like UI
├── tools/
│   ├── apollo.py         # Apollo.io: enrichment, intent, search
│   ├── gong.py           # Gong.io: calls, transcripts, insights
│   ├── granola.py        # Granola: meeting notes, action items
│   ├── crm.py            # HubSpot/Salesforce: pipeline, updates
│   ├── email_tools.py    # Gmail: drafting, sending, templates
│   └── research.py       # News, LinkedIn signals
├── models/
│   ├── deals.py          # Deal, DealStage, DealReview models
│   ├── contacts.py       # Contact, Company models
│   ├── meetings.py       # Meeting, MeetingNote, ActionItem models
│   └── pipeline.py       # Pipeline, PipelineMetrics models
├── prompts/
│   └── system.py         # System prompt + task-specific prompts
└── utils/
    ├── display.py        # Rich console formatting
    └── config.py         # Environment configuration
```

## The Agent Loop

The assistant uses Claude claude-opus-4-6 with:
- **Adaptive thinking** (`thinking: {type: "adaptive"}`) for complex sales reasoning
- **Full tool suite** (20+ tools across all integrations)
- **Streaming** for real-time response display
- **Persistent conversation history** for multi-turn workflows
- **Automatic tool orchestration** — Claude decides which tools to call based on context

```python
# Use programmatically
import asyncio
from src.sales_assistant import SalesAssistant

assistant = SalesAssistant(api_key="sk-ant-...")

async def main():
    async for event in assistant.daily_briefing():
        if event.type == "text":
            print(event.content, end="", flush=True)

asyncio.run(main())
```

## CLI Reference

```
sales-assistant chat              Interactive chat mode
sales-assistant brief             Daily sales briefing
sales-assistant review [DEAL_ID]  Deal review (full pipeline or specific deal)
sales-assistant prep COMPANY      Meeting preparation
sales-assistant followup          Draft follow-up email
sales-assistant prospect COMPANY  Prospect research
sales-assistant forecast          Pipeline forecast
sales-assistant postcall          Post-call workflow automation
sales-assistant tools             Show integration status
```

All commands support `--thinking` to show Claude's reasoning process.

## Sales Methodology

The assistant is trained on and applies:
- **MEDDIC/MEDDPICC** — Metrics, Economic Buyer, Decision Criteria, Decision Process, Identify Pain, Champion, Competition
- **Challenger Sale** — Teach, Tailor, Take Control
- **SPIN Selling** — Situation, Problem, Implication, Need-Payoff
- **Command of the Message** — Value proposition, differentiators, proof points

## Extending

### Add a New Tool Integration

1. Create `src/sales_assistant/tools/mytool.py` with:
   - Methods that call the API
   - `get_tool_definitions()` returning Anthropic tool schemas
   - `execute_tool(tool_name, tool_input)` dispatcher

2. Register in `src/sales_assistant/agent.py`:
   ```python
   from .tools.mytool import MyTool
   self.mytool = MyTool()
   # Add to integrations list in _build_tool_registry()
   ```

That's it — Claude will automatically use the new tools.
