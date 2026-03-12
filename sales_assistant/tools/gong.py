"""Gong.io integration — call recording, transcripts, and deal intelligence.

Real API docs: https://us-55025.api.gong.io/v2/
Set USE_LIVE_GONG=true with GONG_ACCESS_KEY + GONG_ACCESS_KEY_SECRET to use live API.
"""
import base64
from datetime import datetime, timedelta
from typing import Any
import httpx
from ..config import config


class GongTool:
    """Gong API client with demo fallback."""

    BASE_URL = config.gong_base_url + "/v2"

    def __init__(self):
        self.live = config.use_live_gong and bool(config.gong_access_key)
        if self.live:
            creds = base64.b64encode(
                f"{config.gong_access_key}:{config.gong_access_key_secret}".encode()
            ).decode()
            self.headers = {
                "Authorization": f"Basic {creds}",
                "Content-Type": "application/json",
            }

    # ──────────────────────────────────────────────
    # Calls
    # ──────────────────────────────────────────────

    def get_calls(
        self,
        account_name: str = "",
        days_back: int = 30,
        limit: int = 10,
    ) -> dict:
        """Get recent calls. Filter by account name or date range."""
        if self.live:
            from_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%dT00:00:00+00:00")
            resp = httpx.get(
                f"{self.BASE_URL}/calls",
                headers=self.headers,
                params={"fromDateTime": from_date, "limit": limit},
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        now = datetime.now()
        return {
            "calls": [
                {
                    "id": "gong_call_001",
                    "title": "TechCorp Discovery Call",
                    "scheduled": (now - timedelta(days=3)).isoformat(),
                    "started": (now - timedelta(days=3, hours=-9)).isoformat(),
                    "duration": 2847,  # seconds
                    "direction": "OUTBOUND",
                    "system": "Zoom",
                    "parties": [
                        {"name": "Andrew Gallagher", "email": "andrew@acmecorp.com", "affiliation": "Internal", "speakingTime": 950},
                        {"name": "Sarah Mitchell", "email": "sarah.mitchell@techcorp.com", "affiliation": "External", "speakingTime": 1650},
                        {"name": "Tom Walsh", "email": "tom.walsh@techcorp.com", "affiliation": "External", "speakingTime": 247},
                    ],
                    "account": {"id": "acc_001", "name": "TechCorp Inc."},
                    "opportunity": {"id": "opp_001", "name": "TechCorp - Platform Expansion"},
                    "call_brief": "Discovery with VP Eng and CTO. Discussed current deployment pain points and vendor evaluation process.",
                    "talk_ratio": {"seller": 33, "prospect": 67},
                    "longest_monologue_seller": 145,
                    "questions_asked": {"seller": 12, "prospect": 4},
                    "sentiment": "positive",
                    "key_topics": ["deployment automation", "Kubernetes", "vendor evaluation", "budget", "timeline Q3"],
                },
                {
                    "id": "gong_call_002",
                    "title": "DataStream IO - Demo",
                    "scheduled": (now - timedelta(days=7)).isoformat(),
                    "started": (now - timedelta(days=7, hours=-14)).isoformat(),
                    "duration": 3654,
                    "direction": "OUTBOUND",
                    "system": "Google Meet",
                    "parties": [
                        {"name": "Andrew Gallagher", "email": "andrew@acmecorp.com", "affiliation": "Internal", "speakingTime": 1800},
                        {"name": "James Nguyen", "email": "james.nguyen@datastream.io", "affiliation": "External", "speakingTime": 1600},
                        {"name": "Priya Patel", "email": "priya.patel@datastream.io", "affiliation": "External", "speakingTime": 254},
                    ],
                    "account": {"id": "acc_002", "name": "DataStream IO"},
                    "opportunity": {"id": "opp_002", "name": "DataStream IO - New Logo"},
                    "call_brief": "Product demo of data pipeline features. Strong positive reaction to real-time ingestion module. Price sensitivity noted.",
                    "talk_ratio": {"seller": 49, "prospect": 51},
                    "longest_monologue_seller": 312,
                    "questions_asked": {"seller": 8, "prospect": 9},
                    "sentiment": "very_positive",
                    "key_topics": ["real-time ingestion", "pricing", "Kafka integration", "PoC", "security compliance"],
                },
                {
                    "id": "gong_call_003",
                    "title": "MediaSync Networks - QBR",
                    "scheduled": (now - timedelta(days=14)).isoformat(),
                    "started": (now - timedelta(days=14, hours=-10)).isoformat(),
                    "duration": 5412,
                    "direction": "OUTBOUND",
                    "system": "Teams",
                    "parties": [
                        {"name": "Andrew Gallagher", "email": "andrew@acmecorp.com", "affiliation": "Internal", "speakingTime": 2100},
                        {"name": "Elena Rodriguez", "email": "e.rodriguez@mediasync.net", "affiliation": "External", "speakingTime": 2800},
                        {"name": "Mark Chen", "email": "mark.chen@mediasync.net", "affiliation": "External", "speakingTime": 512},
                    ],
                    "account": {"id": "acc_003", "name": "MediaSync Networks"},
                    "opportunity": {"id": "opp_003", "name": "MediaSync - Renewal + Upsell"},
                    "call_brief": "Quarterly business review. Customer satisfied with current deployment but budget cycle concerns for renewal. Mentioned competitor Vendor X.",
                    "talk_ratio": {"seller": 39, "prospect": 61},
                    "longest_monologue_seller": 198,
                    "questions_asked": {"seller": 15, "prospect": 7},
                    "sentiment": "neutral",
                    "key_topics": ["renewal", "budget", "Vendor X competitive", "new features", "support SLA"],
                },
            ],
            "requestId": "demo-request-id",
            "records": {"totalRecords": 3, "currentPageNumber": 1},
        }

    def get_call_transcript(self, call_id: str) -> dict:
        """Get full transcript for a specific call."""
        if self.live:
            resp = httpx.post(
                f"{self.BASE_URL}/calls/transcript",
                headers=self.headers,
                json={"filter": {"callIds": [call_id]}},
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        transcripts = {
            "gong_call_001": {
                "callId": call_id,
                "transcript": [
                    {"speakerId": "andrew@acmecorp.com", "topic": "opener", "sentences": [
                        {"start": 0, "end": 12, "text": "Hi Sarah, Tom, thanks so much for making time today. Really excited to learn more about TechCorp's infrastructure goals."},
                    ]},
                    {"speakerId": "sarah.mitchell@techcorp.com", "topic": "pain_point", "sentences": [
                        {"start": 13, "end": 45, "text": "Absolutely. So our main challenge right now is that our deployment pipeline is taking anywhere from 45 minutes to 2 hours depending on the environment. It's blocking our release cadence significantly."},
                    ]},
                    {"speakerId": "andrew@acmecorp.com", "topic": "discovery", "sentences": [
                        {"start": 46, "end": 65, "text": "That's a significant blocker — 2 hours for a deployment. How many deployments are you running per week across your environments?"},
                    ]},
                    {"speakerId": "sarah.mitchell@techcorp.com", "topic": "discovery_answer", "sentences": [
                        {"start": 66, "end": 90, "text": "We're doing about 40 to 50 deployments per week across dev, staging, and prod. And we have 12 microservices now, with more on the way."},
                    ]},
                    {"speakerId": "tom.walsh@techcorp.com", "topic": "additional_context", "sentences": [
                        {"start": 91, "end": 110, "text": "The Kubernetes cluster management is where most of the time is lost. We've patched together a few scripts but it's become a maintenance nightmare."},
                    ]},
                    {"speakerId": "andrew@acmecorp.com", "topic": "value_prop", "sentences": [
                        {"start": 111, "end": 145, "text": "That's exactly what we hear from a lot of teams at your stage. What we've seen with similar customers — Cloudify and DevStream for example — is they went from 90-minute deployments down to under 8 minutes. Would it be useful to walk through how they approached that?"},
                    ]},
                    {"speakerId": "sarah.mitchell@techcorp.com", "topic": "buying_signal", "sentences": [
                        {"start": 146, "end": 170, "text": "Yes definitely. And I want to understand the pricing model too. We're in budget planning for Q3 and this could be a good fit if the numbers work out."},
                    ]},
                    {"speakerId": "andrew@acmecorp.com", "topic": "next_steps", "sentences": [
                        {"start": 380, "end": 410, "text": "Great. So our next step is to set up a technical deep-dive with your DevOps team. I'll send over a meeting invite and also share the security questionnaire so we can get that running in parallel. Does next Thursday work?"},
                    ]},
                    {"speakerId": "sarah.mitchell@techcorp.com", "topic": "close", "sentences": [
                        {"start": 411, "end": 430, "text": "Thursday works. Send me the questionnaire and I'll loop in Tom and Karen from security."},
                    ]},
                ],
                "monologues": [
                    {"speakerId": "sarah.mitchell@techcorp.com", "start": 66, "end": 90, "duration": 24, "type": "prospect"},
                ],
            }
        }
        return {"callTranscripts": [transcripts.get(call_id, {"callId": call_id, "transcript": []})]}

    def get_call_insights(self, call_id: str) -> dict:
        """Get AI-generated insights, action items, and deal signals for a call."""
        if self.live:
            resp = httpx.get(
                f"{self.BASE_URL}/calls/{call_id}/highlights",
                headers=self.headers,
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        return {
            "callId": call_id,
            "highlights": {
                "key_moments": [
                    {"timestamp": 146, "type": "buying_signal", "text": "Mentioned Q3 budget planning window — strong buying signal", "importance": "high"},
                    {"timestamp": 110, "type": "pain_point", "text": "Kubernetes management is 'a maintenance nightmare'", "importance": "high"},
                    {"timestamp": 411, "type": "next_step_agreed", "text": "Agreed to technical deep-dive next Thursday", "importance": "high"},
                    {"timestamp": 90, "type": "qualification", "text": "40-50 deployments/week across 12 microservices — significant scale", "importance": "medium"},
                ],
                "action_items": [
                    {"owner": "seller", "text": "Send security questionnaire to Sarah and Karen by EOD"},
                    {"owner": "seller", "text": "Schedule technical deep-dive for next Thursday"},
                    {"owner": "seller", "text": "Prepare ROI analysis based on 45-120 min deployment time → 8 min"},
                    {"owner": "seller", "text": "Share Cloudify case study"},
                    {"owner": "prospect", "text": "Loop in Tom Walsh and Karen (security) for next call"},
                ],
                "deal_signals": {
                    "budget_mentioned": True,
                    "timeline_mentioned": True,
                    "timeline": "Q3 budget cycle",
                    "decision_makers_mentioned": ["Sarah Mitchell", "Karen (security)"],
                    "competitors_mentioned": [],
                    "risk_factors": ["Needs security team buy-in", "Budget approval still pending"],
                    "positive_signals": ["Strong pain acknowledged", "Budget cycle alignment", "CTO engaged", "Next steps agreed"],
                },
                "coaching_tips": [
                    "Talk ratio was 33/67 — excellent! You let the prospect do most of the talking.",
                    "12 questions asked — good discovery depth.",
                    "Consider sending a mutual action plan to formalize the next steps.",
                ],
            }
        }

    def get_deal_insights(self, opportunity_id: str) -> dict:
        """Get Gong's AI deal intelligence for an opportunity."""
        if self.live:
            resp = httpx.get(
                f"{self.BASE_URL}/deals/{opportunity_id}",
                headers=self.headers,
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        return {
            "dealId": opportunity_id,
            "dealName": "TechCorp - Platform Expansion",
            "amount": 145000,
            "stage": "Technical Evaluation",
            "closeDate": (datetime.now() + timedelta(days=45)).strftime("%Y-%m-%d"),
            "probability": 65,
            "gong_probability": 58,
            "gong_probability_change": -7,
            "engagement_score": 72,
            "next_activity_date": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"),
            "days_since_last_contact": 3,
            "warning_flags": [
                "No multi-threading — only one champion engaged",
                "Security team not yet contacted",
                "Proposal not yet sent",
            ],
            "positive_flags": [
                "Champion has executive access",
                "Budget cycle alignment confirmed",
                "Strong pain acknowledgment on calls",
            ],
            "call_stats": {
                "total_calls": 3,
                "avg_talk_ratio_seller": 38,
                "avg_questions_seller": 10,
                "last_call_sentiment": "positive",
            },
            "competitor_mentions": [],
            "recommended_actions": [
                "Send mutual success plan to multi-thread with security team",
                "Schedule executive sponsor meeting",
                "Deliver ROI analysis this week",
            ],
        }

    def get_team_performance(self, days_back: int = 30) -> dict:
        """Get team-level call performance metrics."""
        return {
            "period": f"Last {days_back} days",
            "reps": [
                {"name": "Andrew Gallagher", "calls": 47, "avg_talk_ratio": 36, "avg_questions": 11, "win_rate": 34, "avg_deal_size": 82000},
                {"name": "Jessica Park", "calls": 51, "avg_talk_ratio": 42, "avg_questions": 9, "win_rate": 28, "avg_deal_size": 68000},
                {"name": "Marcus Davis", "calls": 38, "avg_talk_ratio": 38, "avg_questions": 13, "win_rate": 41, "avg_deal_size": 95000},
            ],
            "team_avg": {"talk_ratio": 39, "questions": 11, "win_rate": 34},
        }
