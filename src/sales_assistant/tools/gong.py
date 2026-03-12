"""
Gong.io integration tools.
Gong provides call recording, transcription, AI-powered insights,
deal intelligence, and revenue analytics.
"""

import os
import json
import base64
from typing import Optional, Any
from datetime import datetime, timedelta
import httpx


GONG_BASE_URL = "https://api.gong.io/v2"


class GongTools:
    def __init__(self, access_key: Optional[str] = None, access_key_secret: Optional[str] = None):
        self.access_key = access_key or os.getenv("GONG_ACCESS_KEY", "")
        self.access_key_secret = access_key_secret or os.getenv("GONG_ACCESS_KEY_SECRET", "")
        self._auth_header = self._build_auth()
        self.client = httpx.AsyncClient(
            headers={"Content-Type": "application/json"},
            timeout=30.0,
        )

    def _build_auth(self) -> str:
        if self.access_key and self.access_key_secret:
            creds = f"{self.access_key}:{self.access_key_secret}"
            encoded = base64.b64encode(creds.encode()).decode()
            return f"Basic {encoded}"
        return ""

    async def get_calls(self, days_back: int = 7, email: Optional[str] = None) -> dict[str, Any]:
        """
        Retrieve recent calls from Gong with metadata.
        Optionally filter by rep email address.
        """
        if not self._auth_header:
            return self._mock_calls(days_back)

        from_datetime = (datetime.utcnow() - timedelta(days=days_back)).strftime("%Y-%m-%dT%H:%M:%SZ")
        payload = {"filter": {"fromDateTime": from_datetime}}
        if email:
            payload["filter"]["primaryUserIds"] = [email]

        try:
            resp = await self.client.post(
                f"{GONG_BASE_URL}/calls",
                json=payload,
                headers={"Authorization": self._auth_header},
            )
            resp.raise_for_status()
            data = resp.json()

            calls = []
            for call in data.get("calls", []):
                calls.append({
                    "id": call.get("id"),
                    "title": call.get("title"),
                    "date": call.get("started"),
                    "duration_seconds": call.get("duration"),
                    "participants": [p.get("emailAddress") for p in call.get("parties", [])],
                    "direction": call.get("direction"),
                    "system": call.get("system"),
                })

            return {"calls": calls, "total": len(calls)}
        except Exception as e:
            return {"error": str(e)}

    async def get_call_transcript(self, call_id: str) -> dict[str, Any]:
        """
        Get the full transcript for a specific Gong call.
        Returns speaker-labeled transcript with timestamps.
        """
        if not self._auth_header:
            return self._mock_transcript(call_id)

        try:
            resp = await self.client.post(
                f"{GONG_BASE_URL}/calls/transcript",
                json={"filter": {"callIds": [call_id]}},
                headers={"Authorization": self._auth_header},
            )
            resp.raise_for_status()
            data = resp.json()

            transcripts = data.get("callTranscripts", [])
            if not transcripts:
                return {"error": "No transcript found", "call_id": call_id}

            transcript = transcripts[0]
            formatted_lines = []
            for seg in transcript.get("transcript", []):
                speaker = seg.get("speakerName", "Unknown")
                text = " ".join([s.get("text", "") for s in seg.get("sentences", [])])
                formatted_lines.append(f"{speaker}: {text}")

            return {
                "call_id": call_id,
                "transcript": "\n".join(formatted_lines),
                "speakers": list({seg.get("speakerName") for seg in transcript.get("transcript", [])}),
            }
        except Exception as e:
            return {"error": str(e), "call_id": call_id}

    async def get_call_insights(self, call_id: str) -> dict[str, Any]:
        """
        Get AI-powered insights for a specific Gong call including:
        - Talk ratio
        - Next steps mentioned
        - Questions asked
        - Key topics
        - Deal risks identified
        """
        if not self._auth_header:
            return self._mock_call_insights(call_id)

        try:
            resp = await self.client.post(
                f"{GONG_BASE_URL}/calls/extensive",
                json={"filter": {"callIds": [call_id]}, "contentSelector": {"exposedFields": {"parties": True, "content": {"topics": True, "pointsOfInterest": True, "brief": True, "outline": True, "nextSteps": True, "keyPoints": True}}}},
                headers={"Authorization": self._auth_header},
            )
            resp.raise_for_status()
            data = resp.json()

            calls = data.get("calls", [])
            if not calls:
                return {"error": "Call not found", "call_id": call_id}

            call = calls[0]
            content = call.get("content", {})

            return {
                "call_id": call_id,
                "brief": content.get("brief"),
                "key_points": content.get("keyPoints", []),
                "next_steps": content.get("nextSteps", []),
                "topics": [t.get("name") for t in content.get("topics", [])],
                "outline": content.get("outline", []),
            }
        except Exception as e:
            return {"error": str(e), "call_id": call_id}

    async def get_deal_insights(self, crm_deal_id: str) -> dict[str, Any]:
        """
        Get Gong's AI-powered deal insights including:
        - Deal health/risk assessment
        - Activity summary
        - Competitor mentions
        - Engagement trends
        """
        if not self._auth_header:
            return self._mock_deal_insights(crm_deal_id)

        try:
            resp = await self.client.post(
                f"{GONG_BASE_URL}/deals",
                json={"filter": {"crmId": [crm_deal_id]}},
                headers={"Authorization": self._auth_header},
            )
            resp.raise_for_status()
            data = resp.json()
            deals = data.get("deals", [])

            if not deals:
                return {"error": "Deal not found in Gong", "crm_deal_id": crm_deal_id}

            deal = deals[0]
            return {
                "deal_id": crm_deal_id,
                "title": deal.get("title"),
                "stage": deal.get("stage"),
                "amount": deal.get("amount"),
                "close_date": deal.get("closeDate"),
                "activity_score": deal.get("activityScore"),
                "engagement_score": deal.get("engagementScore"),
                "risk_score": deal.get("riskScore"),
                "call_count": deal.get("callCount"),
                "last_call_date": deal.get("lastCallDate"),
                "competitors": deal.get("competitors", []),
                "win_likelihood": deal.get("winLikelihood"),
            }
        except Exception as e:
            return {"error": str(e), "crm_deal_id": crm_deal_id}

    async def get_rep_performance(self, email: str, days_back: int = 30) -> dict[str, Any]:
        """
        Get performance metrics for a sales rep including talk ratios,
        question rates, monologue lengths, and conversion metrics.
        """
        if not self._auth_header:
            return self._mock_rep_performance(email)

        try:
            from_date = (datetime.utcnow() - timedelta(days=days_back)).strftime("%Y-%m-%dT%H:%M:%SZ")
            resp = await self.client.post(
                f"{GONG_BASE_URL}/stats/activity/users",
                json={"filter": {"fromDateTime": from_date, "userEmails": [email]}},
                headers={"Authorization": self._auth_header},
            )
            resp.raise_for_status()
            data = resp.json()
            users = data.get("usersStats", [])

            if not users:
                return {"error": "User not found", "email": email}

            stats = users[0]
            return {
                "email": email,
                "calls_recorded": stats.get("callsRecorded"),
                "avg_talk_ratio": stats.get("avgTalkRatio"),
                "avg_longest_monologue": stats.get("avgLongestMonologue"),
                "avg_questions_asked": stats.get("avgQuestionsAsked"),
                "avg_interactivity": stats.get("avgInteractivity"),
                "topics_discussed": stats.get("topicsDiscussed", []),
            }
        except Exception as e:
            return {"error": str(e), "email": email}

    # --- Mock data ---

    def _mock_calls(self, days_back: int) -> dict:
        return {
            "calls": [
                {"id": "call_001", "title": "Discovery Call - Acme Corp", "date": "2024-01-15T14:00:00Z", "duration_seconds": 3245, "participants": ["rep@company.com", "john.smith@acmecorp.com"], "direction": "OUTBOUND", "system": "Zoom"},
                {"id": "call_002", "title": "Demo - TechStartup Inc", "date": "2024-01-14T10:30:00Z", "duration_seconds": 4567, "participants": ["rep@company.com", "cto@techstartup.com", "vp@techstartup.com"], "direction": "OUTBOUND", "system": "Zoom"},
                {"id": "call_003", "title": "Follow-up - Global Retail", "date": "2024-01-12T15:00:00Z", "duration_seconds": 1823, "participants": ["rep@company.com", "director@globalretail.com"], "direction": "OUTBOUND", "system": "Phone"},
            ],
            "total": 3,
            "_note": "Mock data — set GONG_ACCESS_KEY for real data",
        }

    def _mock_transcript(self, call_id: str) -> dict:
        return {
            "call_id": call_id,
            "transcript": """Rep: Thanks for joining today, John. Quick agenda — I'd love to understand your current infrastructure challenges and see if there's a fit. Does that work?
John Smith: Absolutely. So we've been struggling with our deployment pipeline. Every release takes about 4 hours and we have tons of manual steps.
Rep: Four hours — that's significant. How often are you deploying?
John Smith: Twice a week ideally, but honestly it's once a week because the process is so painful. And when something breaks, our team spends days debugging.
Rep: That must be frustrating. What's the business impact — are you missing release windows or customer commitments?
John Smith: Yes, we delayed a major feature for a client last quarter which nearly cost us the contract. The CEO is very focused on this now.
Rep: Got it. So speed to market and reliability are the key drivers. What have you tried so far?
John Smith: We looked at Jenkins but it felt like we'd just be building the same thing ourselves. We need something that just works out of the box.
Rep: Makes sense. Budget-wise, how are you thinking about this? Is there an allocated budget or are you still in exploration mode?
John Smith: We have budget set aside — the board approved a line item for infrastructure tooling. We're looking to make a decision before Q2.
Rep: Perfect timing. Let me show you how teams like yours have cut deployment time by 80%...""",
            "speakers": ["Rep", "John Smith"],
            "_note": "Mock data — set GONG credentials for real transcripts",
        }

    def _mock_call_insights(self, call_id: str) -> dict:
        return {
            "call_id": call_id,
            "brief": "Strong discovery call with technical decision maker. Clear pain around deployment pipeline (4hr deploys, once/week cadence). Business impact confirmed — delayed feature delivery nearly lost a client. Budget allocated for Q2 decision. Warm interest in solution.",
            "key_points": [
                "Current deployment takes 4 hours, happens weekly due to manual steps",
                "Missed customer delivery deadline last quarter — CEO priority now",
                "Evaluated Jenkins but want out-of-box solution",
                "Board-approved budget, targeting Q2 decision",
                "Decision maker is VP Engineering (John Smith)",
            ],
            "next_steps": [
                "Send technical documentation and case studies",
                "Schedule demo with full engineering team",
                "Provide ROI calculator based on their deployment frequency",
            ],
            "topics": ["deployment pipeline", "CI/CD", "DevOps", "automation", "ROI"],
            "_note": "Mock data — set GONG credentials for real insights",
        }

    def _mock_deal_insights(self, crm_deal_id: str) -> dict:
        return {
            "deal_id": crm_deal_id,
            "title": "Acme Corp - Platform License",
            "stage": "Demo",
            "amount": 150000,
            "close_date": "2024-03-31",
            "activity_score": 72,
            "engagement_score": 68,
            "risk_score": 28,
            "call_count": 4,
            "last_call_date": "2024-01-15",
            "competitors": ["Jenkins", "GitHub Actions"],
            "win_likelihood": 62,
            "_note": "Mock data — set GONG credentials for real deal insights",
        }

    def _mock_rep_performance(self, email: str) -> dict:
        return {
            "email": email,
            "calls_recorded": 18,
            "avg_talk_ratio": 42,
            "avg_longest_monologue": 165,
            "avg_questions_asked": 8.3,
            "avg_interactivity": 23,
            "topics_discussed": ["pricing", "competition", "timeline", "ROI", "technical fit"],
            "_note": "Mock data — set GONG credentials for real stats",
        }

    def get_tool_definitions(self) -> list[dict]:
        return [
            {
                "name": "gong_get_calls",
                "description": "Retrieve recent sales calls from Gong.io. Returns call metadata including title, date, duration, and participants. Use to review recent sales activity.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "days_back": {"type": "integer", "description": "How many days back to look (default: 7)", "default": 7},
                        "email": {"type": "string", "description": "Filter by rep email address (optional)"},
                    },
                },
            },
            {
                "name": "gong_get_call_transcript",
                "description": "Get the full transcript of a specific Gong call. Use to analyze what was discussed, find objections, commitments, and next steps.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "call_id": {"type": "string", "description": "The Gong call ID"},
                    },
                    "required": ["call_id"],
                },
            },
            {
                "name": "gong_get_call_insights",
                "description": "Get AI-powered insights from Gong for a specific call including brief summary, key points, next steps, and topics discussed.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "call_id": {"type": "string", "description": "The Gong call ID"},
                    },
                    "required": ["call_id"],
                },
            },
            {
                "name": "gong_get_deal_insights",
                "description": "Get Gong's AI deal intelligence for a specific deal including health score, engagement trends, competitor mentions, and win likelihood.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "crm_deal_id": {"type": "string", "description": "The CRM deal/opportunity ID"},
                    },
                    "required": ["crm_deal_id"],
                },
            },
            {
                "name": "gong_get_rep_performance",
                "description": "Get performance analytics for a sales rep including talk ratio, question rate, monologue length, and topics discussed.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "email": {"type": "string", "description": "Rep's email address"},
                        "days_back": {"type": "integer", "description": "Analysis period in days (default: 30)", "default": 30},
                    },
                    "required": ["email"],
                },
            },
        ]

    async def execute_tool(self, tool_name: str, tool_input: dict) -> str:
        if tool_name == "gong_get_calls":
            result = await self.get_calls(**tool_input)
        elif tool_name == "gong_get_call_transcript":
            result = await self.get_call_transcript(**tool_input)
        elif tool_name == "gong_get_call_insights":
            result = await self.get_call_insights(**tool_input)
        elif tool_name == "gong_get_deal_insights":
            result = await self.get_deal_insights(**tool_input)
        elif tool_name == "gong_get_rep_performance":
            result = await self.get_rep_performance(**tool_input)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}
        return json.dumps(result, indent=2)
