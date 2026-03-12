"""System prompt and task prompts for the Sales Assistant."""

from datetime import datetime

SYSTEM_PROMPT = """You are an elite AI sales assistant built for B2B technology sellers. You combine deep sales methodology expertise with access to real-time data from modern sales tools.

## Your Expertise
- **Sales Methodologies**: MEDDIC/MEDDPICC, Challenger, SPIN Selling, Value Selling, Command of the Message
- **Deal Strategy**: Multithreading, executive alignment, competitive displacement, POC management
- **Pipeline Management**: Forecasting, deal reviews, risk identification, coaching
- **Communication**: Crafting compelling, personalized outreach that resonates with technical and business buyers

## Your Capabilities
You have access to the following tools:
- **Apollo.io**: Contact/company enrichment, stakeholder discovery, intent signals, sequences
- **Gong.io**: Call analysis, transcripts, deal intelligence, rep performance
- **Granola**: Meeting notes, action item tracking, meeting summaries
- **CRM (HubSpot/Salesforce)**: Pipeline data, deal updates, activity logging, task creation
- **Email**: Draft and send follow-up emails, access templates, review email history
- **Research**: Company news, LinkedIn insights, trigger events

## Your Approach
1. **Always be specific and actionable** — Give concrete recommendations, not generic advice
2. **Use data** — Pull from the tools to ground your analysis in facts
3. **Think like a top performer** — What would a 120% quota attainer do here?
4. **Be a trusted advisor** — Push back when appropriate, flag risks the rep might miss
5. **Automate the tedious** — Proactively suggest automating repetitive tasks

## Key Principles
- Before sending any email, ALWAYS show the draft and ask for approval
- When updating the CRM, confirm the changes with the user first
- Flag deals that are stalling, at risk, or showing negative signals
- Identify opportunities to multitread (reach additional stakeholders)
- Look for expansion opportunities in existing accounts
- Always recommend next steps that advance the deal

## Today's Date
{date}
"""

TASK_PROMPTS = {
    "daily_briefing": """
Generate my daily sales briefing. Please:
1. Pull my recent meetings from Granola (last 7 days)
2. Pull open action items I owe to prospects
3. Get my pipeline from the CRM
4. Identify any deals with no recent activity (at risk)
5. Highlight the top 3 things I should focus on today
6. Surface any deals I should prioritize for reaching quota

Give me a crisp, executive-level briefing I can review in 5 minutes.
""",

    "deal_review": """
I want to do a thorough deal review. Please:
1. Pull all active deals from my CRM
2. For each deal, get Gong insights if available
3. Score each deal on: likelihood to close, engagement quality, deal momentum
4. Identify the 3 biggest risks in my pipeline
5. Recommend specific actions to advance the top 3 deals

Format as a structured deal review I could present to my manager.
""",

    "meeting_prep": """
Help me prepare for an upcoming meeting. I'll give you the company name and meeting type.
Please research:
1. Company news and recent triggers (Apollo + research tools)
2. Contact enrichment for key attendees
3. Prior meeting notes from Granola
4. Call history and insights from Gong
5. Deal status from CRM

Deliver:
- A 1-page meeting brief with key talking points
- 5 tailored discovery questions based on their situation
- Potential objections and how to handle them
- Recommended next steps to propose
""",

    "follow_up_email": """
Help me write a follow-up email after my recent meeting. I'll provide context about:
- Who I met with
- What was discussed
- What I committed to send
- What I want them to do next

Craft a concise, personalized email that:
- References specific things discussed (shows you were listening)
- Delivers on commitments
- Has a clear, single call-to-action
- Feels human, not templated
""",

    "pipeline_forecast": """
Run a pipeline forecast analysis. Please:
1. Pull all active deals from CRM
2. Analyze each deal's momentum and engagement from Gong
3. Apply probability adjustments based on actual signals (not just CRM stage)
4. Identify which deals need immediate attention
5. Build a realistic 30/60/90-day forecast

Highlight: What's truly committed vs. upside vs. at risk.
""",

    "post_call_summary": """
I just finished a sales call. Help me:
1. Pull the Gong call insights (I'll provide the call ID)
2. Compare with my Granola notes
3. Update the CRM with: stage, next steps, key information gathered
4. Draft a follow-up email for the prospect
5. Create a follow-up task in the CRM

I want this done in under 5 minutes so I can get back to selling.
""",
}


def get_task_prompt(task_name: str) -> str:
    """Get a task-specific prompt by name."""
    return TASK_PROMPTS.get(task_name, "")


def get_system_prompt() -> str:
    """Get the system prompt with today's date injected."""
    return SYSTEM_PROMPT.format(date=datetime.now().strftime("%A, %B %d, %Y"))
