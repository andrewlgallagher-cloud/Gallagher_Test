"""Tool registry — maps Claude tool names to implementations and defines JSON schemas."""
import json
from typing import Any, Callable
from .apollo import ApolloTool
from .gong import GongTool
from .granola import GranolaTool
from .crm import CRMTool
from .email_tool import EmailTool
from .research import ResearchTool


def build_tool_registry() -> dict[str, Callable]:
    """Build a map of tool name → callable handler."""
    apollo = ApolloTool()
    gong = GongTool()
    granola = GranolaTool()
    crm = CRMTool()
    email = EmailTool()
    research = ResearchTool()

    registry: dict[str, Callable] = {
        # ── Apollo.io ──────────────────────────────────────────────────────
        "apollo_search_people": lambda args: apollo.search_people(**args),
        "apollo_get_person": lambda args: apollo.get_person(**args),
        "apollo_search_companies": lambda args: apollo.search_companies(**args),
        "apollo_get_sequences": lambda args: apollo.get_sequences(),
        "apollo_add_to_sequence": lambda args: apollo.add_to_sequence(**args),
        "apollo_get_contact_activity": lambda args: apollo.get_contact_activity(**args),

        # ── Gong ───────────────────────────────────────────────────────────
        "gong_get_calls": lambda args: gong.get_calls(**args),
        "gong_get_call_transcript": lambda args: gong.get_call_transcript(**args),
        "gong_get_call_insights": lambda args: gong.get_call_insights(**args),
        "gong_get_deal_insights": lambda args: gong.get_deal_insights(**args),
        "gong_get_team_performance": lambda args: gong.get_team_performance(**args),

        # ── Granola ────────────────────────────────────────────────────────
        "granola_get_meetings": lambda args: granola.get_meetings(**args),
        "granola_get_meeting_notes": lambda args: granola.get_meeting_notes(**args),
        "granola_create_meeting_notes": lambda args: granola.create_meeting_notes(**args),
        "granola_get_pending_action_items": lambda args: granola.get_pending_action_items(**args),

        # ── CRM ────────────────────────────────────────────────────────────
        "crm_get_pipeline": lambda args: crm.get_pipeline(**args),
        "crm_get_opportunity": lambda args: crm.get_opportunity(**args),
        "crm_update_opportunity": lambda args: crm.update_opportunity(**args),
        "crm_log_activity": lambda args: crm.log_activity(**args),
        "crm_get_account": lambda args: crm.get_account(**args),
        "crm_get_forecast": lambda args: crm.get_forecast(),

        # ── Email ──────────────────────────────────────────────────────────
        "email_draft": lambda args: email.draft_email(**args),
        "email_send": lambda args: email.send_email(**args),
        "email_get_templates": lambda args: email.get_email_templates(**args),
        "email_get_stats": lambda args: email.get_email_stats(**args),

        # ── Research ───────────────────────────────────────────────────────
        "research_company": lambda args: research.get_company_intelligence(**args),
        "research_company_news": lambda args: research.get_company_news(**args),
        "research_person": lambda args: research.get_person_intelligence(**args),
        "research_competitive_intel": lambda args: research.get_competitive_intel(**args),
        "web_search": lambda args: research.web_search(**args),
    }
    return registry


def execute_tool(tool_name: str, tool_input: dict, registry: dict[str, Callable]) -> str:
    """Execute a tool call and return result as JSON string."""
    handler = registry.get(tool_name)
    if not handler:
        return json.dumps({"error": f"Unknown tool: {tool_name}"})
    try:
        result = handler(tool_input)
        return json.dumps(result, default=str, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e), "tool": tool_name})


def get_all_tool_definitions() -> list[dict]:
    """Return all tool definitions in Anthropic tool-use format."""
    return [
        # ── Apollo.io ──────────────────────────────────────────────────────
        {
            "name": "apollo_search_people",
            "description": "Search Apollo.io database of 275M+ contacts. Find prospects by company, title, seniority, and industry. Returns contacts with emails, phones, LinkedIn, and intent data.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Keyword search query"},
                    "company_name": {"type": "string", "description": "Filter by company name"},
                    "titles": {"type": "array", "items": {"type": "string"}, "description": "Job titles to filter (e.g. ['VP Engineering', 'CTO'])"},
                    "seniority_levels": {"type": "array", "items": {"type": "string"}, "description": "Seniority levels: c_suite, vp, director, manager, ic"},
                    "industries": {"type": "array", "items": {"type": "string"}, "description": "Industry filters"},
                    "page": {"type": "integer", "description": "Page number", "default": 1},
                    "per_page": {"type": "integer", "description": "Results per page (max 25)", "default": 10},
                },
                "required": [],
            },
        },
        {
            "name": "apollo_get_person",
            "description": "Get detailed enriched profile for a specific Apollo contact, including verified email, phone, career history, and company data.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "person_id": {"type": "string", "description": "Apollo person ID"},
                },
                "required": ["person_id"],
            },
        },
        {
            "name": "apollo_search_companies",
            "description": "Search companies in Apollo. Filter by industry, size, revenue, tech stack, and intent signals.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Company name or keyword search"},
                    "industries": {"type": "array", "items": {"type": "string"}},
                    "employee_ranges": {"type": "array", "items": {"type": "string"}, "description": "e.g. ['1,10', '11,50', '51,200', '201,500', '501,1000', '1001,5000']"},
                    "technologies": {"type": "array", "items": {"type": "string"}, "description": "Tech stack filters (e.g. Kubernetes, Terraform)"},
                },
                "required": [],
            },
        },
        {
            "name": "apollo_get_sequences",
            "description": "Get all active email sequences/cadences in Apollo. Use before adding contacts to a sequence.",
            "input_schema": {"type": "object", "properties": {}, "required": []},
        },
        {
            "name": "apollo_add_to_sequence",
            "description": "Enroll a contact in an Apollo email sequence/cadence for automated follow-up.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "contact_email": {"type": "string", "description": "Contact's email address"},
                    "sequence_id": {"type": "string", "description": "Apollo sequence ID"},
                    "personalization": {"type": "object", "description": "Custom fields for personalization"},
                },
                "required": ["contact_email", "sequence_id"],
            },
        },
        {
            "name": "apollo_get_contact_activity",
            "description": "Get email open/click activity history for a specific contact. Shows engagement signals.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "contact_email": {"type": "string", "description": "Contact's email address"},
                },
                "required": ["contact_email"],
            },
        },

        # ── Gong ───────────────────────────────────────────────────────────
        {
            "name": "gong_get_calls",
            "description": "Get recent sales calls from Gong. Filter by account name or date range. Returns call metadata, participants, talk ratios, sentiment, and key topics.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "account_name": {"type": "string", "description": "Filter by account/company name"},
                    "days_back": {"type": "integer", "description": "How many days back to search", "default": 30},
                    "limit": {"type": "integer", "description": "Max calls to return", "default": 10},
                },
                "required": [],
            },
        },
        {
            "name": "gong_get_call_transcript",
            "description": "Get the full transcript for a specific Gong call. Use to extract exact quotes, pain points, and commitments.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "call_id": {"type": "string", "description": "Gong call ID"},
                },
                "required": ["call_id"],
            },
        },
        {
            "name": "gong_get_call_insights",
            "description": "Get AI-generated insights for a Gong call: action items, deal signals, buying signals, coaching feedback.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "call_id": {"type": "string", "description": "Gong call ID"},
                },
                "required": ["call_id"],
            },
        },
        {
            "name": "gong_get_deal_insights",
            "description": "Get Gong's AI deal intelligence for an opportunity: win probability, risk flags, engagement score, recommended actions.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "opportunity_id": {"type": "string", "description": "CRM opportunity/deal ID"},
                },
                "required": ["opportunity_id"],
            },
        },
        {
            "name": "gong_get_team_performance",
            "description": "Get team-level call performance metrics: talk ratios, questions asked, win rates by rep.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "days_back": {"type": "integer", "description": "Period in days", "default": 30},
                },
                "required": [],
            },
        },

        # ── Granola ────────────────────────────────────────────────────────
        {
            "name": "granola_get_meetings",
            "description": "Get recent meetings from Granola AI notepad. Returns list of meetings with titles, dates, and attendees.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "days_back": {"type": "integer", "description": "How many days back to look", "default": 14},
                    "limit": {"type": "integer", "description": "Max meetings to return", "default": 10},
                },
                "required": [],
            },
        },
        {
            "name": "granola_get_meeting_notes",
            "description": "Get full meeting notes, action items, key decisions, and summary for a specific meeting from Granola.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "meeting_id": {"type": "string", "description": "Granola meeting ID"},
                },
                "required": ["meeting_id"],
            },
        },
        {
            "name": "granola_create_meeting_notes",
            "description": "Create or save meeting notes in Granola after a meeting.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Meeting title"},
                    "date": {"type": "string", "description": "Meeting date (ISO format)"},
                    "attendees": {"type": "array", "items": {"type": "string"}, "description": "Attendee email addresses"},
                    "notes": {"type": "string", "description": "Meeting notes in markdown format"},
                    "action_items": {"type": "array", "items": {"type": "object"}, "description": "Action items with owner, text, due date"},
                },
                "required": ["title", "date", "attendees", "notes"],
            },
        },
        {
            "name": "granola_get_pending_action_items",
            "description": "Get all open/pending action items from recent Granola meetings. Great for daily standup prep.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "owner_email": {"type": "string", "description": "Filter by owner email"},
                },
                "required": [],
            },
        },

        # ── CRM ────────────────────────────────────────────────────────────
        {
            "name": "crm_get_pipeline",
            "description": "Get the current sales pipeline from CRM (Salesforce/HubSpot). Returns all open deals with stage, amount, close date, and MEDDIC status.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "stage": {"type": "string", "description": "Filter by deal stage"},
                    "min_amount": {"type": "number", "description": "Minimum deal amount"},
                    "close_date_range_days": {"type": "integer", "description": "Only show deals closing within N days", "default": 90},
                },
                "required": [],
            },
        },
        {
            "name": "crm_get_opportunity",
            "description": "Get detailed record for a specific CRM opportunity.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "opportunity_id": {"type": "string", "description": "CRM opportunity ID"},
                },
                "required": ["opportunity_id"],
            },
        },
        {
            "name": "crm_update_opportunity",
            "description": "Update a CRM opportunity — change stage, next step, close date, or other fields.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "opportunity_id": {"type": "string", "description": "CRM opportunity ID"},
                    "updates": {
                        "type": "object",
                        "description": "Fields to update, e.g. {stage: 'Proposal', next_step: 'Send proposal', close_date: '2024-06-30'}",
                    },
                },
                "required": ["opportunity_id", "updates"],
            },
        },
        {
            "name": "crm_log_activity",
            "description": "Log a completed activity (call, email, meeting) to the CRM opportunity.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "opportunity_id": {"type": "string", "description": "CRM opportunity ID"},
                    "activity_type": {"type": "string", "description": "Activity type: Call, Email, Meeting, Demo"},
                    "subject": {"type": "string", "description": "Activity subject line"},
                    "description": {"type": "string", "description": "Activity notes/description"},
                    "contact_email": {"type": "string", "description": "Primary contact email"},
                },
                "required": ["opportunity_id", "activity_type", "subject", "description"],
            },
        },
        {
            "name": "crm_get_account",
            "description": "Get account details, contacts, contract value, health score, and recent activity history.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "account_name": {"type": "string", "description": "Account/company name"},
                },
                "required": ["account_name"],
            },
        },
        {
            "name": "crm_get_forecast",
            "description": "Get current quarter forecast vs. quota — commit, best case, pipeline, and gap analysis.",
            "input_schema": {"type": "object", "properties": {}, "required": []},
        },

        # ── Email ──────────────────────────────────────────────────────────
        {
            "name": "email_draft",
            "description": "Prepare an email draft context. After calling this, compose the actual email content based on context.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "to_email": {"type": "string", "description": "Recipient email address"},
                    "to_name": {"type": "string", "description": "Recipient name"},
                    "subject": {"type": "string", "description": "Email subject line"},
                    "context": {"type": "string", "description": "Context for the email (meeting recap, deal stage, etc.)"},
                    "email_type": {
                        "type": "string",
                        "enum": ["follow_up", "intro", "meeting_recap", "proposal", "re_engagement", "check_in", "mutual_action_plan"],
                        "description": "Type of email",
                    },
                    "tone": {"type": "string", "enum": ["professional", "casual", "formal"], "default": "professional"},
                    "include_cta": {"type": "boolean", "description": "Include a call-to-action", "default": True},
                },
                "required": ["to_email", "to_name", "subject", "context"],
            },
        },
        {
            "name": "email_send",
            "description": "Send an email via the configured email provider (SendGrid/Gmail). Use after drafting and reviewing content.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "to_email": {"type": "string", "description": "Recipient email"},
                    "to_name": {"type": "string", "description": "Recipient name"},
                    "subject": {"type": "string"},
                    "body_html": {"type": "string", "description": "HTML email body"},
                    "body_text": {"type": "string", "description": "Plain text fallback"},
                    "cc_emails": {"type": "array", "items": {"type": "string"}, "description": "CC email addresses"},
                    "schedule_at": {"type": "string", "description": "Schedule time (ISO format). Leave empty to send immediately."},
                    "track_opens": {"type": "boolean", "default": True},
                    "track_clicks": {"type": "boolean", "default": True},
                },
                "required": ["to_email", "to_name", "subject", "body_html"],
            },
        },
        {
            "name": "email_get_templates",
            "description": "Get email template guidelines for different sales scenarios: intro, follow_up, meeting_recap, proposal, re_engagement, check_in.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "Template category. Leave empty for all."},
                },
                "required": [],
            },
        },
        {
            "name": "email_get_stats",
            "description": "Get email engagement stats: open rates, click rates, reply rates, and contacts needing follow-up.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "days_back": {"type": "integer", "description": "Period in days", "default": 30},
                },
                "required": [],
            },
        },

        # ── Research ───────────────────────────────────────────────────────
        {
            "name": "research_company",
            "description": "Get comprehensive company intelligence: funding, tech stack, hiring signals, intent data. Use before first contact or meeting prep.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "company_name": {"type": "string", "description": "Company name"},
                    "company_url": {"type": "string", "description": "Company website URL (optional)"},
                },
                "required": ["company_name"],
            },
        },
        {
            "name": "research_company_news",
            "description": "Get recent news, press releases, and signal events for a company. Essential for meeting prep and personalization.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "company_name": {"type": "string", "description": "Company name"},
                    "days_back": {"type": "integer", "description": "How many days back to search", "default": 30},
                },
                "required": ["company_name"],
            },
        },
        {
            "name": "research_person",
            "description": "Get intelligence on a prospect: LinkedIn activity, career history, shared connections, and personalized talking points.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "person_name": {"type": "string", "description": "Person's full name"},
                    "company": {"type": "string", "description": "Their company"},
                    "linkedin_url": {"type": "string", "description": "LinkedIn profile URL (optional)"},
                },
                "required": ["person_name"],
            },
        },
        {
            "name": "research_competitive_intel",
            "description": "Get competitive intelligence and battle card for a competitor: strengths/weaknesses, win rate, differentiation, trap questions.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "competitor": {"type": "string", "description": "Competitor name (e.g. 'Harness', 'Codefresh', 'Vendor X')"},
                    "your_deal": {"type": "string", "description": "Deal context (optional)"},
                },
                "required": ["competitor"],
            },
        },
        {
            "name": "web_search",
            "description": "Search the web for sales-relevant information about companies, people, or industry trends.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                },
                "required": ["query"],
            },
        },
    ]
