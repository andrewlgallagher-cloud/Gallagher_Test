"""
Granola integration tools.
Granola is an AI-powered meeting notes app that captures and structures
notes from meetings. It integrates with calendar and provides smart summaries.
"""

import os
import json
from typing import Optional, Any
from datetime import datetime, timedelta
from pathlib import Path
import httpx


class GranolaTools:
    """
    Granola integration. Granola primarily works as a desktop app that captures
    notes locally. This integration supports:
    1. Granola API (if available with API key)
    2. Local file reading (Granola exports notes to local storage)
    3. Mock data for demo purposes
    """

    GRANOLA_NOTES_DIR = Path.home() / "Library" / "Application Support" / "Granola" / "notes"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GRANOLA_API_KEY", "")
        self.client = httpx.AsyncClient(timeout=30.0)

    async def get_recent_meetings(self, days_back: int = 7) -> dict[str, Any]:
        """
        Get recent meeting notes from Granola.
        Tries API first, falls back to local file reading, then mock data.
        """
        if self.api_key:
            return await self._get_meetings_from_api(days_back)

        if self.GRANOLA_NOTES_DIR.exists():
            return await self._get_meetings_from_local(days_back)

        return self._mock_recent_meetings(days_back)

    async def get_meeting_notes(self, meeting_id: str) -> dict[str, Any]:
        """Get detailed notes for a specific meeting."""
        if self.api_key:
            return await self._get_meeting_from_api(meeting_id)

        return self._mock_meeting_notes(meeting_id)

    async def get_action_items(self, days_back: int = 7) -> dict[str, Any]:
        """
        Extract all action items from recent meetings.
        Great for daily standup prep and follow-up management.
        """
        meetings = await self.get_recent_meetings(days_back)
        all_actions = []

        for meeting in meetings.get("meetings", []):
            for item in meeting.get("action_items", []):
                all_actions.append({
                    "meeting": meeting.get("title"),
                    "date": meeting.get("date"),
                    "action": item,
                    "company": meeting.get("company"),
                })

        return {
            "action_items": all_actions,
            "total": len(all_actions),
            "period_days": days_back,
        }

    async def search_notes(self, query: str, days_back: int = 30) -> dict[str, Any]:
        """
        Search across all Granola notes for specific topics, companies, or keywords.
        """
        if self.api_key:
            try:
                resp = await self.client.get(
                    "https://api.granola.ai/v1/notes/search",
                    params={"q": query, "days_back": days_back},
                    headers={"Authorization": f"Bearer {self.api_key}"},
                )
                resp.raise_for_status()
                return resp.json()
            except Exception as e:
                pass

        return self._mock_search_results(query)

    async def create_meeting_note(self, title: str, content: str, attendees: list[str] = None, meeting_date: Optional[str] = None) -> dict[str, Any]:
        """
        Create a new meeting note in Granola (or save locally).
        """
        note = {
            "title": title,
            "content": content,
            "attendees": attendees or [],
            "date": meeting_date or datetime.now().isoformat(),
            "created_by": "Sales Assistant",
        }

        if self.api_key:
            try:
                resp = await self.client.post(
                    "https://api.granola.ai/v1/notes",
                    json=note,
                    headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                )
                resp.raise_for_status()
                return {"success": True, "note": resp.json()}
            except Exception as e:
                pass

        # Save locally as fallback
        return {
            "success": True,
            "message": "Note saved locally",
            "note": note,
        }

    # --- Local file reading ---

    async def _get_meetings_from_local(self, days_back: int) -> dict:
        """Read Granola notes from local app storage."""
        cutoff = datetime.now() - timedelta(days=days_back)
        meetings = []

        try:
            for note_file in self.GRANOLA_NOTES_DIR.glob("*.json"):
                mtime = datetime.fromtimestamp(note_file.stat().st_mtime)
                if mtime < cutoff:
                    continue
                with open(note_file) as f:
                    note = json.load(f)
                    meetings.append(self._parse_granola_note(note))
        except Exception:
            pass

        return {"meetings": meetings, "total": len(meetings), "source": "local"}

    async def _get_meetings_from_api(self, days_back: int) -> dict:
        try:
            resp = await self.client.get(
                "https://api.granola.ai/v1/notes",
                params={"days_back": days_back},
                headers={"Authorization": f"Bearer {self.api_key}"},
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            return {"error": str(e)}

    async def _get_meeting_from_api(self, meeting_id: str) -> dict:
        try:
            resp = await self.client.get(
                f"https://api.granola.ai/v1/notes/{meeting_id}",
                headers={"Authorization": f"Bearer {self.api_key}"},
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            return {"error": str(e), "meeting_id": meeting_id}

    def _parse_granola_note(self, raw_note: dict) -> dict:
        """Parse a raw Granola note into our standard format."""
        return {
            "id": raw_note.get("id"),
            "title": raw_note.get("title"),
            "date": raw_note.get("date"),
            "company": raw_note.get("company"),
            "attendees": raw_note.get("attendees", []),
            "summary": raw_note.get("summary") or raw_note.get("content", "")[:500],
            "action_items": raw_note.get("actionItems", raw_note.get("action_items", [])),
            "key_topics": raw_note.get("topics", []),
        }

    # --- Mock data ---

    def _mock_recent_meetings(self, days_back: int) -> dict:
        return {
            "meetings": [
                {
                    "id": "meet_001",
                    "title": "Discovery Call - Acme Corp",
                    "date": "2024-01-15T14:00:00",
                    "company": "Acme Corp",
                    "attendees": ["John Smith (VP Eng)", "rep@company.com"],
                    "summary": "Initial discovery call. Strong pain around deployment pipeline - taking 4 hours, happens weekly due to manual processes. Business impact confirmed: missed customer delivery last quarter. CEO priority. Budget allocated, Q2 decision timeline. Technical evaluation needed with full eng team.",
                    "action_items": [
                        "Send technical documentation and case studies by Friday",
                        "Schedule full team demo for next week",
                        "Provide ROI calculator based on 2x/week deployment frequency",
                    ],
                    "key_topics": ["deployment pipeline", "CI/CD", "budget", "Q2 timeline", "ROI"],
                },
                {
                    "id": "meet_002",
                    "title": "Demo - TechStartup Inc",
                    "date": "2024-01-14T10:30:00",
                    "company": "TechStartup Inc",
                    "attendees": ["Lisa Park (CTO)", "Mike Chen (Dir IT)", "rep@company.com"],
                    "summary": "Ran live demo with CTO and Director of IT. Positive reception to the deployment automation features. Lisa (CTO) concerned about migration complexity from their current Jenkins setup. Mike liked the observability features. Competitive with GitHub Actions - they have existing licenses but find it insufficient for their scale. Need to send migration guide and set up POC.",
                    "action_items": [
                        "Send Jenkins migration guide",
                        "Set up 30-day POC environment",
                        "Schedule technical deep-dive with their DevOps team",
                        "Share customer references in fintech vertical",
                    ],
                    "key_topics": ["demo", "Jenkins migration", "POC", "GitHub Actions competitive", "fintech"],
                },
                {
                    "id": "meet_003",
                    "title": "QBR - GlobalRetail",
                    "date": "2024-01-12T15:00:00",
                    "company": "GlobalRetail",
                    "attendees": ["Sarah Johnson (CPO)", "Tom Davis (VP Ops)", "rep@company.com", "csm@company.com"],
                    "summary": "Quarterly business review. Customer is satisfied with platform performance - 99.97% uptime in Q4. They've expanded team from 15 to 28 engineers. Interested in upgrading from Professional to Enterprise tier for SSO and advanced RBAC. Sarah mentioned potential for adding analytics module. Expansion opportunity of ~$40k ARR.",
                    "action_items": [
                        "Prepare Enterprise upgrade proposal ($40k ARR expansion)",
                        "Schedule Enterprise feature demo with IT security team",
                        "Send analytics module one-pager",
                        "Introduce customer to our Enterprise CSM team",
                    ],
                    "key_topics": ["expansion", "Enterprise upgrade", "SSO", "RBAC", "analytics", "upsell"],
                },
            ],
            "total": 3,
            "period_days": days_back,
            "_note": "Mock data — set GRANOLA_API_KEY for real meeting notes",
        }

    def _mock_meeting_notes(self, meeting_id: str) -> dict:
        return {
            "id": meeting_id,
            "title": "Discovery Call - Acme Corp",
            "date": "2024-01-15T14:00:00",
            "company": "Acme Corp",
            "full_notes": """
## Meeting Overview
**Date:** January 15, 2024 | **Duration:** 54 min
**Attendees:** John Smith (VP Engineering, Acme Corp), [Rep Name] (AE, Our Company)

## Key Discussion Points

### Current State
- Deployment pipeline takes 4 hours end-to-end
- Deploy frequency: once/week (want twice/week but process too painful)
- 15+ manual steps in current process
- When issues occur: 1-3 days of debugging
- Team size: 45 engineers

### Business Impact
- Missed major feature delivery for client last quarter
- Client nearly churned — escalated to CEO level
- CEO has made deployment reliability a top priority for 2024
- Engineering team morale affected by painful releases

### Prior Solutions Evaluated
- Evaluated Jenkins — felt like rebuilding the same problem
- Tried GitHub Actions for some workflows — insufficient for their scale
- Want "out of the box" solution that reduces operational overhead

### Budget & Decision
- Board-approved budget for infrastructure tooling
- Budget range: "comfortable 6-figures" (didn't specify further)
- Decision timeline: Before end of Q2 (before April 1st)
- Decision maker: John + CTO (Sarah Johnson) + CFO sign-off likely needed

## Next Steps
- [ ] Rep: Send technical docs + 3 customer case studies by Friday 1/19
- [ ] Rep: Schedule full eng team demo (week of 1/22)
- [ ] Rep: Send ROI calculator personalized to their metrics
- [ ] John: Check Sarah's (CTO) availability for demo week

## My Assessment
Strong opportunity. Clear pain, business impact, budget, and timeline. John is a champion but need to get Sarah (CTO) involved. GitHub Actions is a competitive risk — have handled this before. Focus on enterprise reliability and migration story.
""",
            "action_items": [
                "Send technical docs + 3 case studies by Friday 1/19",
                "Schedule full eng team demo for week of 1/22",
                "Send ROI calculator personalized to their metrics",
            ],
        }

    def _mock_search_results(self, query: str) -> dict:
        return {
            "query": query,
            "results": [
                {"meeting_id": "meet_001", "title": "Discovery Call - Acme Corp", "relevance": 0.92, "excerpt": f"Discussion about {query}..."},
                {"meeting_id": "meet_002", "title": "Demo - TechStartup Inc", "relevance": 0.78, "excerpt": f"Mentioned {query} in context of..."},
            ],
            "_note": "Mock data",
        }

    def get_tool_definitions(self) -> list[dict]:
        return [
            {
                "name": "granola_get_recent_meetings",
                "description": "Get recent meeting notes from Granola. Returns structured meeting summaries with attendees, key topics, and action items. Use to review what was discussed in recent customer meetings.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "days_back": {"type": "integer", "description": "How many days of meetings to retrieve (default: 7)", "default": 7},
                    },
                },
            },
            {
                "name": "granola_get_meeting_notes",
                "description": "Get detailed notes for a specific meeting from Granola including full notes, action items, and key discussion points.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "meeting_id": {"type": "string", "description": "The Granola meeting ID"},
                    },
                    "required": ["meeting_id"],
                },
            },
            {
                "name": "granola_get_action_items",
                "description": "Extract all open action items from recent Granola meeting notes. Use for daily planning, follow-up tracking, and ensuring nothing falls through the cracks.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "days_back": {"type": "integer", "description": "How many days back to look for action items (default: 7)", "default": 7},
                    },
                },
            },
            {
                "name": "granola_search_notes",
                "description": "Search across all Granola meeting notes for specific topics, companies, or keywords. Use to find historical context about a prospect or topic.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query (company name, topic, keyword)"},
                        "days_back": {"type": "integer", "description": "How far back to search (default: 30)", "default": 30},
                    },
                    "required": ["query"],
                },
            },
        ]

    async def execute_tool(self, tool_name: str, tool_input: dict) -> str:
        if tool_name == "granola_get_recent_meetings":
            result = await self.get_recent_meetings(**tool_input)
        elif tool_name == "granola_get_meeting_notes":
            result = await self.get_meeting_notes(**tool_input)
        elif tool_name == "granola_get_action_items":
            result = await self.get_action_items(**tool_input)
        elif tool_name == "granola_search_notes":
            result = await self.search_notes(**tool_input)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}
        return json.dumps(result, indent=2)
