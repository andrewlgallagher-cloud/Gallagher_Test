"""Granola integration — AI meeting notes and action item capture.

Granola is an AI notepad for meetings. It auto-captures notes, action items,
and key decisions from your meetings.
Real API: Contact Granola team for API access.
"""
from datetime import datetime, timedelta
import httpx
from ..config import config


class GranolaTool:
    """Granola API client with demo fallback."""

    BASE_URL = config.granola_base_url

    def __init__(self):
        self.live = config.use_live_granola and bool(config.granola_api_key)
        self.headers = {
            "Authorization": f"Bearer {config.granola_api_key}",
            "Content-Type": "application/json",
        }

    def get_meetings(self, days_back: int = 14, limit: int = 10) -> dict:
        """Get recent meetings from Granola."""
        if self.live:
            from_date = (datetime.now() - timedelta(days=days_back)).isoformat()
            resp = httpx.get(
                f"{self.BASE_URL}/meetings",
                headers=self.headers,
                params={"from": from_date, "limit": limit},
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        now = datetime.now()
        return {
            "meetings": [
                {
                    "id": "gran_001",
                    "title": "TechCorp Discovery Call",
                    "date": (now - timedelta(days=3)).strftime("%Y-%m-%dT10:00:00"),
                    "duration_minutes": 47,
                    "attendees": ["andrew@acmecorp.com", "sarah.mitchell@techcorp.com", "tom.walsh@techcorp.com"],
                    "platform": "Zoom",
                    "has_notes": True,
                    "has_action_items": True,
                    "opportunity": "TechCorp - Platform Expansion",
                },
                {
                    "id": "gran_002",
                    "title": "DataStream IO Demo",
                    "date": (now - timedelta(days=7)).strftime("%Y-%m-%dT14:00:00"),
                    "duration_minutes": 61,
                    "attendees": ["andrew@acmecorp.com", "james.nguyen@datastream.io", "priya.patel@datastream.io"],
                    "platform": "Google Meet",
                    "has_notes": True,
                    "has_action_items": True,
                    "opportunity": "DataStream IO - New Logo",
                },
                {
                    "id": "gran_003",
                    "title": "Internal Deal Review - Weekly Pipeline",
                    "date": (now - timedelta(days=1)).strftime("%Y-%m-%dT09:00:00"),
                    "duration_minutes": 35,
                    "attendees": ["andrew@acmecorp.com", "manager@acmecorp.com", "jessica@acmecorp.com"],
                    "platform": "Teams",
                    "has_notes": True,
                    "has_action_items": True,
                    "opportunity": None,
                },
            ]
        }

    def get_meeting_notes(self, meeting_id: str) -> dict:
        """Get full notes, action items, and key decisions from a meeting."""
        if self.live:
            resp = httpx.get(
                f"{self.BASE_URL}/meetings/{meeting_id}",
                headers=self.headers,
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        notes_db = {
            "gran_001": {
                "id": "gran_001",
                "title": "TechCorp Discovery Call",
                "date": (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%dT10:00:00"),
                "duration_minutes": 47,
                "summary": "Productive discovery call with Sarah (VP Eng) and Tom (Sr DevOps). Core pain: deployment pipeline taking 45 min–2 hours, blocking release cadence. 12 microservices, 40-50 deploys/week. Q3 budget cycle — strong buying signal. Agreed to technical deep-dive next Thursday.",
                "notes": """## Context
- TechCorp: 850 employees, Series C, 12 microservices
- Participants: Sarah Mitchell (VP Eng), Tom Walsh (Sr DevOps Eng)

## Pain Points Identified
- Deployment pipeline: 45 min to 2 hours depending on environment
- Kubernetes cluster management cobbled together with scripts — "a maintenance nightmare" (Tom)
- Blocking release cadence — currently limited to 2-3 releases/week

## Key Discovery Answers
- **Scale**: 40-50 deployments/week across dev, staging, prod
- **Team size**: 24 engineers, 4 DevOps
- **Current stack**: AWS EKS, Terraform, GitHub Actions
- **Budget cycle**: Q3 planning underway — window is open NOW

## Positive Signals
- Sarah explicitly mentioned budget cycle alignment
- Tom very engaged on technical specifics
- Pain clearly articulated and quantified

## Risks / Open Questions
- Security team (Karen) not on call — need to loop in
- Have not seen pricing yet
- Evaluating 1-2 other vendors (not named)

## Agreed Next Steps
1. Andrew: Send security questionnaire to Sarah + Karen
2. Andrew: Schedule technical deep-dive for Thursday
3. Andrew: Share Cloudify case study
4. Sarah: Loop in Tom and Karen for next session""",
                "action_items": [
                    {"id": "ai_001", "owner": "Andrew Gallagher", "text": "Send security questionnaire to sarah.mitchell@techcorp.com and Karen", "due": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                    {"id": "ai_002", "owner": "Andrew Gallagher", "text": "Schedule technical deep-dive for Thursday", "due": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                    {"id": "ai_003", "owner": "Andrew Gallagher", "text": "Share Cloudify case study", "due": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"), "completed": False, "priority": "medium"},
                    {"id": "ai_004", "owner": "Andrew Gallagher", "text": "Build ROI model: 45-120 min → 8 min deployments", "due": (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d"), "completed": False, "priority": "medium"},
                    {"id": "ai_005", "owner": "Sarah Mitchell", "text": "Loop in Karen from security for next call", "due": (datetime.now() + timedelta(days=4)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                ],
                "key_decisions": [],
                "topics_discussed": ["deployment pipeline", "Kubernetes", "team structure", "budget", "next steps"],
            },
            "gran_002": {
                "id": "gran_002",
                "title": "DataStream IO Demo",
                "date": (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%dT14:00:00"),
                "duration_minutes": 61,
                "summary": "Full platform demo to DataStream CTO James and Data Eng Lead Priya. Very positive reaction — especially real-time ingestion module. Price sensitivity raised. Proposed 2-week PoC. James wants to loop in CFO for commercial discussion.",
                "notes": """## Attendees
- James Nguyen (CTO), Priya Patel (Data Engineering Lead)

## Demo Highlights
- **Real-time ingestion**: James said "this is exactly what we've been trying to build ourselves"
- **Kafka integration**: Priya asked multiple deep technical questions — highly engaged
- **Security compliance**: SOC2 Type II confirmation requested

## Pricing Discussion
- James noted the price is "at the high end" of their range
- Asked about startup pricing / multi-year discounts
- Annual contract value: ~$180K discussed

## PoC Discussion
- 2-week PoC proposed around real-time ingestion use case
- Priya to lead technical evaluation
- Need to define success criteria before PoC starts

## Risks
- CFO budget approval needed — deal stuck until CFO involved
- Competitive eval ongoing (Confluent mentioned)
- PoC timeline has not been finalized

## Action Items
1. Andrew: Send PoC proposal with success criteria by Friday
2. Andrew: Share SOC2 report + security documentation
3. Andrew: Prepare ROI analysis showing build vs. buy
4. James: Set up call with CFO next week
5. Priya: Define technical success criteria for PoC""",
                "action_items": [
                    {"id": "ai_006", "owner": "Andrew Gallagher", "text": "Send PoC proposal with defined success criteria", "due": (datetime.now() - timedelta(days=4)).strftime("%Y-%m-%d"), "completed": True, "priority": "high"},
                    {"id": "ai_007", "owner": "Andrew Gallagher", "text": "Share SOC2 report and security documentation", "due": (datetime.now() - timedelta(days=4)).strftime("%Y-%m-%d"), "completed": True, "priority": "high"},
                    {"id": "ai_008", "owner": "Andrew Gallagher", "text": "Prepare build vs. buy ROI analysis", "due": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                    {"id": "ai_009", "owner": "James Nguyen", "text": "Set up call with CFO next week", "due": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                ],
                "key_decisions": [
                    {"decision": "Proceed with 2-week PoC on real-time ingestion", "owner": "James Nguyen"},
                ],
                "topics_discussed": ["real-time ingestion", "Kafka", "pricing", "PoC", "SOC2", "CFO involvement", "Confluent competitive"],
            },
        }
        return notes_db.get(meeting_id, {"id": meeting_id, "title": "Meeting not found", "notes": "", "action_items": []})

    def create_meeting_notes(
        self,
        title: str,
        date: str,
        attendees: list[str],
        notes: str,
        action_items: list[dict] | None = None,
    ) -> dict:
        """Create or update meeting notes in Granola."""
        if self.live:
            payload = {
                "title": title,
                "date": date,
                "attendees": attendees,
                "notes": notes,
                "action_items": action_items or [],
            }
            resp = httpx.post(f"{self.BASE_URL}/meetings", headers=self.headers, json=payload, timeout=30)
            resp.raise_for_status()
            return resp.json()

        return {
            "id": f"gran_{hash(title) % 9999:04d}",
            "title": title,
            "date": date,
            "status": "created",
            "message": f"Meeting notes created for '{title}'",
        }

    def get_pending_action_items(self, owner_email: str = "") -> dict:
        """Get all open action items across recent meetings."""
        if self.live:
            resp = httpx.get(
                f"{self.BASE_URL}/action_items",
                headers=self.headers,
                params={"owner": owner_email, "completed": False},
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        seller = config.seller.name
        return {
            "action_items": [
                {"id": "ai_001", "meeting": "TechCorp Discovery Call", "owner": seller, "text": "Send security questionnaire to Sarah and Karen", "due": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                {"id": "ai_002", "meeting": "TechCorp Discovery Call", "owner": seller, "text": "Schedule technical deep-dive for Thursday", "due": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                {"id": "ai_003", "meeting": "TechCorp Discovery Call", "owner": seller, "text": "Share Cloudify case study", "due": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"), "completed": False, "priority": "medium"},
                {"id": "ai_008", "meeting": "DataStream IO Demo", "owner": seller, "text": "Prepare build vs. buy ROI analysis for DataStream", "due": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                {"id": "ai_010", "meeting": "DataStream IO Demo", "owner": seller, "text": "Follow up on CFO meeting scheduling with James", "due": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
            ],
            "total": 5,
            "overdue": 0,
        }
