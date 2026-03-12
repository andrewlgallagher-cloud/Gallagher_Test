"""
Research tools for gathering company intelligence, news, and competitive insights.
"""

import json
from typing import Any
import httpx


class ResearchTools:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)

    async def search_company_news(self, company_name: str, domain: str = "") -> dict[str, Any]:
        """Search for recent news about a company to find triggers and conversation starters."""
        # Uses a simple RSS/news aggregation approach
        return self._mock_company_news(company_name)

    async def get_linkedin_insights(self, company_domain: str) -> dict[str, Any]:
        """Get LinkedIn company insights like job postings, recent hires, and growth signals."""
        return self._mock_linkedin_insights(company_domain)

    async def analyze_website(self, url: str) -> dict[str, Any]:
        """Analyze a company's website to extract technology stack, messaging, and priorities."""
        try:
            resp = await self.client.get(url, follow_redirects=True)
            text = resp.text[:10000]
            return {
                "url": url,
                "status": resp.status_code,
                "content_preview": text[:2000],
                "note": "Use AI analysis on this content to extract relevant insights",
            }
        except Exception as e:
            return {"error": str(e), "url": url}

    def _mock_company_news(self, company_name: str) -> dict:
        return {
            "company": company_name,
            "news": [
                {
                    "title": f"{company_name} Raises Series C to Accelerate Platform Growth",
                    "date": "2024-01-08",
                    "source": "TechCrunch",
                    "summary": f"{company_name} announced $75M in Series C funding led by Sequoia Capital to expand their platform capabilities and go-to-market motion.",
                    "relevance": "Funding event — great time to reach out, they'll be investing in tooling",
                    "url": "https://techcrunch.com/example",
                },
                {
                    "title": f"{company_name} Announces New VP of Engineering",
                    "date": "2024-01-02",
                    "source": "LinkedIn",
                    "summary": "Sarah Kim joins as VP of Engineering from Google Cloud, with a mandate to modernize infrastructure.",
                    "relevance": "New technical leader — likely evaluating existing tools and processes",
                    "url": "https://linkedin.com/example",
                },
                {
                    "title": f"{company_name} Named in Gartner Magic Quadrant",
                    "date": "2023-12-15",
                    "source": "Gartner",
                    "summary": f"{company_name} was named a Visionary in the 2023 Gartner Magic Quadrant for their category.",
                    "relevance": "Company momentum — good reference for enterprise credibility",
                    "url": "https://gartner.com/example",
                },
            ],
            "triggers": [
                "Series C funding closed — company is in growth mode",
                "New VP Engineering — fresh eyes on tooling decisions",
            ],
            "_note": "Mock data — integrate with news API for real results",
        }

    def _mock_linkedin_insights(self, domain: str) -> dict:
        return {
            "domain": domain,
            "employee_count": 2500,
            "growth_6m": "+12%",
            "recent_hires": [
                {"title": "VP Engineering", "date": "2024-01"},
                {"title": "Director of DevOps", "date": "2024-01"},
                {"title": "Senior Platform Engineer", "date": "2023-12"},
            ],
            "open_roles": [
                "Platform Engineer (5 openings)",
                "Site Reliability Engineer (3 openings)",
                "DevOps Architect (1 opening)",
            ],
            "signals": [
                "Significant hiring in DevOps/Platform — infrastructure is a priority",
                "New VP Engineering suggests tooling refresh likely",
            ],
            "_note": "Mock data",
        }

    def get_tool_definitions(self) -> list[dict]:
        return [
            {
                "name": "research_company_news",
                "description": "Search for recent news, funding events, leadership changes, and other triggers for a company. Use to find conversation starters and understand company momentum.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "company_name": {"type": "string", "description": "Company name to research"},
                        "domain": {"type": "string", "description": "Company domain (optional)"},
                    },
                    "required": ["company_name"],
                },
            },
            {
                "name": "research_linkedin_insights",
                "description": "Get LinkedIn insights for a company including hiring trends, recent leadership changes, and growth signals that indicate buying intent.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "company_domain": {"type": "string", "description": "Company domain"},
                    },
                    "required": ["company_domain"],
                },
            },
        ]

    async def execute_tool(self, tool_name: str, tool_input: dict) -> str:
        if tool_name == "research_company_news":
            result = await self.search_company_news(**tool_input)
        elif tool_name == "research_linkedin_insights":
            result = await self.get_linkedin_insights(**tool_input)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}
        return json.dumps(result, indent=2)
