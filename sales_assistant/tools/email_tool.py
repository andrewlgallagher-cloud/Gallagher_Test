"""Email drafting and sending via SendGrid / Gmail.

Supports drafting, sending, and tracking emails.
"""
from datetime import datetime
import httpx
from ..config import config


class EmailTool:
    """Email tool for drafting and sending sales emails."""

    def __init__(self):
        self.live = config.use_live_email
        self.provider = config.email_provider
        self.seller = config.seller

    def draft_email(
        self,
        to_email: str,
        to_name: str,
        subject: str,
        context: str,
        email_type: str = "follow_up",
        tone: str = "professional",
        include_cta: bool = True,
    ) -> dict:
        """
        Draft a personalized email. Use this to create email drafts before sending.

        email_type: follow_up | intro | meeting_recap | proposal | re_engagement | check_in
        tone: professional | casual | formal
        """
        # This returns a draft — Claude crafts the content using its own generation
        # The assistant will fill in the actual email body
        return {
            "draft_id": f"draft_{hash(to_email + subject) % 9999:04d}",
            "to": {"email": to_email, "name": to_name},
            "from": {"email": self.seller.email, "name": self.seller.name},
            "subject": subject,
            "email_type": email_type,
            "tone": tone,
            "context_provided": context,
            "status": "draft_ready",
            "message": "Email drafted. Review and confirm to send.",
        }

    def send_email(
        self,
        to_email: str,
        to_name: str,
        subject: str,
        body_html: str,
        body_text: str = "",
        cc_emails: list[str] | None = None,
        schedule_at: str = "",
        track_opens: bool = True,
        track_clicks: bool = True,
    ) -> dict:
        """Send an email immediately or schedule it."""
        if self.live and self.provider == "sendgrid":
            payload = {
                "personalizations": [{"to": [{"email": to_email, "name": to_name}]}],
                "from": {"email": self.seller.email, "name": self.seller.name},
                "subject": subject,
                "content": [
                    {"type": "text/html", "value": body_html},
                    {"type": "text/plain", "value": body_text or body_html},
                ],
                "tracking_settings": {
                    "click_tracking": {"enable": track_clicks},
                    "open_tracking": {"enable": track_opens},
                },
            }
            if cc_emails:
                payload["personalizations"][0]["cc"] = [{"email": e} for e in cc_emails]
            if schedule_at:
                payload["send_at"] = schedule_at

            resp = httpx.post(
                "https://api.sendgrid.com/v3/mail/send",
                headers={"Authorization": f"Bearer {config.sendgrid_api_key}", "Content-Type": "application/json"},
                json=payload,
                timeout=30,
            )
            resp.raise_for_status()
            return {"status": "sent", "message_id": resp.headers.get("X-Message-Id", ""), "to": to_email}

        return {
            "status": "sent" if not schedule_at else "scheduled",
            "message_id": f"msg_{hash(to_email + subject) % 99999:05d}",
            "to": to_email,
            "subject": subject,
            "scheduled_at": schedule_at or "immediate",
            "tracking": {"opens": track_opens, "clicks": track_clicks},
            "message": f"Email {'scheduled' if schedule_at else 'sent'} to {to_name} <{to_email}>",
        }

    def get_email_templates(self, category: str = "") -> dict:
        """Get available email templates for different sales scenarios."""
        templates = {
            "intro": {
                "id": "tmpl_001",
                "name": "Cold Intro - Engineering Leader",
                "subject_options": [
                    "Quick question about your deployment pipeline, {{first_name}}",
                    "{{company}} + {{seller_company}}: faster deployments",
                    "Congrats on the Series C, {{first_name}}",
                ],
                "key_elements": ["Hook with insight", "1 pain point question", "Social proof", "Soft CTA"],
            },
            "follow_up": {
                "id": "tmpl_002",
                "name": "Post-Call Follow-Up",
                "subject_options": [
                    "Following up from our call + next steps",
                    "{{company}} — resources from today's conversation",
                    "Next steps: {{next_step}}",
                ],
                "key_elements": ["Brief thank you", "Meeting recap (3 bullets)", "Resources shared", "Clear next steps with date"],
            },
            "meeting_recap": {
                "id": "tmpl_003",
                "name": "Meeting Recap + Action Items",
                "subject_options": [
                    "Meeting recap + next steps — {{meeting_title}}",
                    "Summary from today's {{meeting_title}}",
                ],
                "key_elements": ["Participants", "Key discussion points", "Action items with owners and dates", "Next meeting invite"],
            },
            "proposal": {
                "id": "tmpl_004",
                "name": "Proposal Delivery",
                "subject_options": [
                    "{{company}} — {{seller_company}} proposal",
                    "Your {{seller_company}} proposal: {{deal_name}}",
                ],
                "key_elements": ["Executive summary", "Proposal link", "ROI summary", "Decision timeline", "Response request"],
            },
            "re_engagement": {
                "id": "tmpl_005",
                "name": "Re-engagement (Gone Dark)",
                "subject_options": [
                    "Still relevant for {{company}}?",
                    "Checking in — {{company}} + {{seller_company}}",
                    "Anything change at {{company}}?",
                ],
                "key_elements": ["Acknowledge the gap", "New value/insight", "Low-friction CTA", "Easy opt-out"],
            },
            "check_in": {
                "id": "tmpl_006",
                "name": "Champion Check-in",
                "subject_options": [
                    "Quick update — {{deal_name}}",
                    "{{first_name}}, quick question",
                ],
                "key_elements": ["Brief and respectful", "Value-add content", "Status pulse question", "Next step ask"],
            },
            "mutual_action_plan": {
                "id": "tmpl_007",
                "name": "Mutual Action Plan",
                "subject_options": [
                    "{{company}} + {{seller_company}} — mutual success plan",
                    "Our path to go-live: {{company}} action plan",
                ],
                "key_elements": ["Shared goals", "Milestones with dates", "Owners on each side", "Success criteria"],
            },
        }
        if category and category in templates:
            return {"template": templates[category]}
        return {"templates": templates}

    def get_email_stats(self, days_back: int = 30) -> dict:
        """Get email engagement stats for sent emails."""
        return {
            "period": f"Last {days_back} days",
            "sent": 47,
            "open_rate": 0.52,
            "click_rate": 0.18,
            "reply_rate": 0.21,
            "top_performing_subjects": [
                {"subject": "Quick question about your deployment pipeline", "open_rate": 0.74},
                {"subject": "Following up from our call + next steps", "open_rate": 0.68},
            ],
            "contacts_requiring_follow_up": [
                {"name": "Sarah Mitchell", "company": "TechCorp", "last_open": "2 days ago", "opens": 3},
                {"name": "James Nguyen", "company": "DataStream IO", "last_open": "7 days ago", "opens": 1},
            ],
        }
