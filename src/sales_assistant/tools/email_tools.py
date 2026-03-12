"""
Email automation tools.
Handles drafting, personalizing, and sending follow-up emails.
Integrates with Gmail API and supports template management.
"""

import os
import json
import base64
from typing import Optional, Any
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import httpx


class EmailTools:
    def __init__(self):
        self.sender_email = os.getenv("SENDER_EMAIL", "")
        self.sender_name = os.getenv("SENDER_NAME", "Sales Rep")
        self.gmail_client_id = os.getenv("GMAIL_CLIENT_ID", "")
        self.gmail_refresh_token = os.getenv("GMAIL_REFRESH_TOKEN", "")
        self._access_token: Optional[str] = None
        self.client = httpx.AsyncClient(timeout=30.0)

    async def _get_access_token(self) -> str:
        """Get a fresh Gmail OAuth access token."""
        if self._access_token:
            return self._access_token

        resp = await self.client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "client_id": self.gmail_client_id,
                "client_secret": os.getenv("GMAIL_CLIENT_SECRET"),
                "refresh_token": self.gmail_refresh_token,
                "grant_type": "refresh_token",
            },
        )
        resp.raise_for_status()
        self._access_token = resp.json()["access_token"]
        return self._access_token

    async def send_email(self, to_email: str, subject: str, body: str, cc: Optional[str] = None, is_html: bool = False) -> dict[str, Any]:
        """
        Send an email via Gmail API.
        Falls back to printing the email if credentials aren't configured.
        """
        if not self.gmail_client_id or not self.gmail_refresh_token:
            return self._mock_send_email(to_email, subject, body, cc)

        try:
            message = MIMEMultipart("alternative")
            message["to"] = to_email
            message["from"] = f"{self.sender_name} <{self.sender_email}>"
            message["subject"] = subject
            if cc:
                message["cc"] = cc

            if is_html:
                message.attach(MIMEText(body, "html"))
            else:
                message.attach(MIMEText(body, "plain"))

            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            token = await self._get_access_token()

            resp = await self.client.post(
                "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
                json={"raw": raw},
                headers={"Authorization": f"Bearer {token}"},
            )
            resp.raise_for_status()
            data = resp.json()

            return {
                "success": True,
                "message_id": data.get("id"),
                "to": to_email,
                "subject": subject,
                "sent_at": datetime.now().isoformat(),
            }
        except Exception as e:
            return {"error": str(e), "to": to_email}

    async def draft_follow_up_email(self, contact_name: str, company: str, meeting_summary: str, action_items: list[str], deal_stage: str = "discovery", tone: str = "professional") -> dict[str, Any]:
        """
        Generate a follow-up email draft based on meeting context.
        Returns the email draft — does NOT send automatically.
        """
        # This generates structured content that the AI agent will use
        return {
            "type": "email_draft",
            "to": f"{contact_name} at {company}",
            "suggested_subject": f"Follow-up: {company} - Next Steps",
            "context": {
                "contact": contact_name,
                "company": company,
                "meeting_summary": meeting_summary,
                "action_items": action_items,
                "stage": deal_stage,
                "tone": tone,
            },
            "instructions": "Use this context to write a personalized follow-up email. The email should reference specific points from the meeting, confirm action items, and clearly state next steps.",
        }

    async def get_email_templates(self, template_type: str = "all") -> dict[str, Any]:
        """Get available email templates by type."""
        templates = {
            "post_discovery": {
                "subject": "Following up on our conversation, {contact_first_name}",
                "body": """Hi {contact_first_name},

Thank you for your time today. I really enjoyed learning about {company}'s approach to {pain_point}.

As promised, here are the resources I mentioned:
{resources}

Your next steps:
{prospect_action_items}

My next steps:
{rep_action_items}

I'm looking forward to {next_step}. Does {suggested_time} work for you?

Best,
{sender_name}""",
            },
            "post_demo": {
                "subject": "Resources from today's demo + next steps",
                "body": """Hi {contact_first_name},

Great meeting with you and the team today! I loved seeing the enthusiasm around {key_feature}.

Based on our discussion, I think we're well positioned to help {company} achieve {outcome}.

I've included the materials we discussed:
{resources}

Proposed next steps:
1. {next_step_1}
2. {next_step_2}
3. {next_step_3}

Let me know if you have any questions in the meantime!

Best,
{sender_name}""",
            },
            "proposal_follow_up": {
                "subject": "Quick question about the {company} proposal",
                "body": """Hi {contact_first_name},

I wanted to follow up on the proposal I sent over on {proposal_date}.

Have you had a chance to review it with {stakeholder}? I'd love to get your initial thoughts and answer any questions.

Is there a quick 15 minutes this week to connect?

{sender_name}""",
            },
            "re_engagement": {
                "subject": "Checking in, {contact_first_name}",
                "body": """Hi {contact_first_name},

I know things get busy — I wanted to reach out since we haven't connected in a while.

Since we last spoke, {relevant_update} that I thought might be relevant to {company}'s goals around {goal}.

Would love to reconnect. Are you still exploring solutions for {pain_point}?

{sender_name}""",
            },
            "executive_sponsor": {
                "subject": "Introduction: {sender_name} + {company}",
                "body": """Hi {exec_name},

{champion_name} suggested I reach out — I understand you're leading the evaluation of {category} solutions.

We've been working with {reference_company} and helped them {achievement}. Given your goals around {goal}, I thought there might be a strong fit.

I'd welcome 20 minutes to share what we've learned from companies in your situation.

{sender_name}""",
            },
        }

        if template_type == "all":
            return {"templates": templates}
        elif template_type in templates:
            return {"template": {template_type: templates[template_type]}}
        else:
            return {"error": f"Unknown template type: {template_type}", "available": list(templates.keys())}

    async def get_recent_emails(self, contact_email: str, max_results: int = 10) -> dict[str, Any]:
        """Get recent email thread with a specific contact from Gmail."""
        if not self.gmail_client_id:
            return self._mock_email_history(contact_email)

        try:
            token = await self._get_access_token()
            resp = await self.client.get(
                f"https://gmail.googleapis.com/gmail/v1/users/me/messages",
                params={"q": f"from:{contact_email} OR to:{contact_email}", "maxResults": max_results},
                headers={"Authorization": f"Bearer {token}"},
            )
            resp.raise_for_status()
            messages = resp.json().get("messages", [])

            emails = []
            for msg in messages[:5]:
                detail_resp = await self.client.get(
                    f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{msg['id']}",
                    params={"format": "metadata", "metadataHeaders": ["Subject", "From", "Date"]},
                    headers={"Authorization": f"Bearer {token}"},
                )
                if detail_resp.status_code == 200:
                    detail = detail_resp.json()
                    headers = {h["name"]: h["value"] for h in detail.get("payload", {}).get("headers", [])}
                    emails.append({
                        "id": msg["id"],
                        "subject": headers.get("Subject"),
                        "from": headers.get("From"),
                        "date": headers.get("Date"),
                    })

            return {"emails": emails, "total": len(messages), "contact": contact_email}
        except Exception as e:
            return {"error": str(e)}

    def _mock_send_email(self, to_email: str, subject: str, body: str, cc: Optional[str] = None) -> dict:
        return {
            "success": True,
            "message": "[MOCK] Email would be sent — configure Gmail credentials to enable actual sending",
            "to": to_email,
            "subject": subject,
            "body_preview": body[:200] + "..." if len(body) > 200 else body,
            "sent_at": datetime.now().isoformat(),
        }

    def _mock_email_history(self, contact_email: str) -> dict:
        return {
            "emails": [
                {"id": "email_001", "subject": "Re: Discovery Call - Acme Corp", "from": contact_email, "date": "Mon, 15 Jan 2024 15:30:00 GMT"},
                {"id": "email_002", "subject": "Follow-up materials as promised", "from": f"{self.sender_name} <{self.sender_email}>", "date": "Mon, 15 Jan 2024 10:00:00 GMT"},
                {"id": "email_003", "subject": "Intro - Acme Corp x Our Company", "from": f"{self.sender_name} <{self.sender_email}>", "date": "Fri, 12 Jan 2024 09:00:00 GMT"},
            ],
            "total": 3,
            "contact": contact_email,
            "_note": "Mock data",
        }

    def get_tool_definitions(self) -> list[dict]:
        return [
            {
                "name": "email_send",
                "description": "Send an email to a prospect or customer. Use only after getting explicit confirmation from the user. Always show the email content before sending.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "to_email": {"type": "string", "description": "Recipient email address"},
                        "subject": {"type": "string", "description": "Email subject line"},
                        "body": {"type": "string", "description": "Email body (plain text or HTML)"},
                        "cc": {"type": "string", "description": "CC email address (optional)"},
                        "is_html": {"type": "boolean", "description": "Whether body is HTML (default: false)", "default": False},
                    },
                    "required": ["to_email", "subject", "body"],
                },
            },
            {
                "name": "email_get_templates",
                "description": "Get available email templates for different sales situations (post-discovery, post-demo, proposal follow-up, re-engagement, executive sponsor intro).",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "template_type": {"type": "string", "enum": ["all", "post_discovery", "post_demo", "proposal_follow_up", "re_engagement", "executive_sponsor"], "description": "Type of template to retrieve", "default": "all"},
                    },
                },
            },
            {
                "name": "email_get_history",
                "description": "Get recent email history with a specific contact from Gmail. Use to review prior communication before drafting a new email.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "contact_email": {"type": "string", "description": "Contact's email address"},
                        "max_results": {"type": "integer", "description": "Max number of emails to retrieve (default: 10)", "default": 10},
                    },
                    "required": ["contact_email"],
                },
            },
        ]

    async def execute_tool(self, tool_name: str, tool_input: dict) -> str:
        if tool_name == "email_send":
            result = await self.send_email(**tool_input)
        elif tool_name == "email_get_templates":
            result = await self.get_email_templates(**tool_input)
        elif tool_name == "email_get_history":
            result = await self.get_recent_emails(**tool_input)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}
        return json.dumps(result, indent=2)
