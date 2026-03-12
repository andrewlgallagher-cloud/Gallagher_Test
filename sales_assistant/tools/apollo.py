"""Apollo.io integration — prospecting, contact enrichment, and sequence management.

Real API docs: https://apolloio.github.io/apollo-api-docs/
Set USE_LIVE_APOLLO=true and APOLLO_API_KEY to use the live API.
"""
import json
from datetime import datetime, timedelta
from typing import Any
import httpx
from ..config import config


class ApolloTool:
    """Apollo.io API client with demo fallback."""

    BASE_URL = config.apollo_base_url

    def __init__(self):
        self.live = config.use_live_apollo and bool(config.apollo_api_key)
        self.headers = {
            "Content-Type": "application/json",
            "Cache-Control": "no-cache",
        }
        if self.live:
            self.headers["x-api-key"] = config.apollo_api_key

    # ──────────────────────────────────────────────
    # People / Contacts
    # ──────────────────────────────────────────────

    def search_people(
        self,
        query: str = "",
        company_name: str = "",
        titles: list[str] | None = None,
        seniority_levels: list[str] | None = None,
        industries: list[str] | None = None,
        page: int = 1,
        per_page: int = 10,
    ) -> dict:
        """Search Apollo's database of 275M+ contacts."""
        if self.live:
            payload = {
                "q_organization_name": company_name,
                "q_keywords": query,
                "page": page,
                "per_page": per_page,
            }
            if titles:
                payload["person_titles"] = titles
            if seniority_levels:
                payload["person_seniorities"] = seniority_levels
            if industries:
                payload["organization_industry_tag_ids"] = industries
            resp = httpx.post(
                f"{self.BASE_URL}/mixed_people/search",
                headers=self.headers,
                json=payload,
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        # Demo data
        return {
            "people": [
                {
                    "id": "apo_001",
                    "first_name": "Sarah",
                    "last_name": "Mitchell",
                    "name": "Sarah Mitchell",
                    "title": "VP of Engineering",
                    "email": "sarah.mitchell@techcorp.com",
                    "phone": "+1-415-555-0101",
                    "linkedin_url": "https://linkedin.com/in/sarahmitchell",
                    "organization": {
                        "name": "TechCorp Inc.",
                        "website_url": "techcorp.com",
                        "industry": "Software",
                        "employees": 850,
                        "annual_revenue": 75000000,
                    },
                    "seniority": "vp",
                    "city": "San Francisco",
                    "state": "CA",
                    "intent_data": {"score": 87, "topics": ["cloud migration", "DevOps"]},
                },
                {
                    "id": "apo_002",
                    "first_name": "James",
                    "last_name": "Nguyen",
                    "name": "James Nguyen",
                    "title": "CTO",
                    "email": "james.nguyen@datastream.io",
                    "phone": "+1-650-555-0202",
                    "linkedin_url": "https://linkedin.com/in/jamesnguyen",
                    "organization": {
                        "name": "DataStream IO",
                        "website_url": "datastream.io",
                        "industry": "Data & Analytics",
                        "employees": 320,
                        "annual_revenue": 28000000,
                    },
                    "seniority": "c_suite",
                    "city": "Austin",
                    "state": "TX",
                    "intent_data": {"score": 92, "topics": ["data pipeline", "real-time analytics"]},
                },
                {
                    "id": "apo_003",
                    "first_name": "Elena",
                    "last_name": "Rodriguez",
                    "name": "Elena Rodriguez",
                    "title": "Director of IT",
                    "email": "e.rodriguez@mediasync.net",
                    "phone": "+1-212-555-0303",
                    "linkedin_url": "https://linkedin.com/in/elenarodriguez",
                    "organization": {
                        "name": "MediaSync Networks",
                        "website_url": "mediasync.net",
                        "industry": "Media & Entertainment",
                        "employees": 1200,
                        "annual_revenue": 145000000,
                    },
                    "seniority": "director",
                    "city": "New York",
                    "state": "NY",
                    "intent_data": {"score": 74, "topics": ["streaming infrastructure", "CDN"]},
                },
            ],
            "pagination": {"page": 1, "per_page": 10, "total_entries": 247, "total_pages": 25},
            "breadcrumbs": [{"label": "Job Title", "value": titles or query}],
        }

    def get_person(self, person_id: str) -> dict:
        """Get detailed profile for a contact, including email/phone verification."""
        if self.live:
            resp = httpx.get(
                f"{self.BASE_URL}/people/match",
                headers=self.headers,
                params={"id": person_id, "reveal_personal_emails": True},
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        return {
            "person": {
                "id": person_id,
                "first_name": "Sarah",
                "last_name": "Mitchell",
                "name": "Sarah Mitchell",
                "title": "VP of Engineering",
                "email": "sarah.mitchell@techcorp.com",
                "email_status": "verified",
                "phone": "+1-415-555-0101",
                "phone_status": "likely_valid",
                "linkedin_url": "https://linkedin.com/in/sarahmitchell",
                "github_url": "https://github.com/smitchell",
                "twitter_url": "https://twitter.com/sarahmitchell",
                "bio": "Engineering leader with 15+ years building scalable cloud infrastructure.",
                "organization": {
                    "name": "TechCorp Inc.",
                    "website_url": "techcorp.com",
                    "industry": "Software",
                    "employees": 850,
                    "founded_year": 2012,
                    "technologies": ["AWS", "Kubernetes", "Terraform", "Go", "Python"],
                    "funding_stage": "Series C",
                    "total_funding": 45000000,
                },
                "employment_history": [
                    {"title": "VP of Engineering", "company": "TechCorp Inc.", "start_date": "2021-03"},
                    {"title": "Engineering Manager", "company": "CloudBase Inc.", "start_date": "2018-06", "end_date": "2021-02"},
                ],
            }
        }

    def search_companies(
        self,
        query: str = "",
        industries: list[str] | None = None,
        employee_ranges: list[str] | None = None,
        revenue_ranges: list[str] | None = None,
        technologies: list[str] | None = None,
        page: int = 1,
    ) -> dict:
        """Search companies in Apollo's database."""
        if self.live:
            payload = {
                "q_organization_name": query,
                "page": page,
                "per_page": 10,
            }
            if industries:
                payload["organization_industry_tag_ids"] = industries
            if technologies:
                payload["currently_using_any_of_technology_uids"] = technologies
            resp = httpx.post(
                f"{self.BASE_URL}/mixed_companies/search",
                headers=self.headers,
                json=payload,
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        return {
            "organizations": [
                {
                    "id": "org_001",
                    "name": "TechCorp Inc.",
                    "website_url": "techcorp.com",
                    "industry": "Software",
                    "employees": 850,
                    "annual_revenue": 75000000,
                    "founded_year": 2012,
                    "technologies": ["AWS", "Kubernetes", "Terraform"],
                    "funding_stage": "Series C",
                    "total_funding": 45000000,
                    "city": "San Francisco",
                    "state": "CA",
                    "country": "US",
                    "description": "TechCorp builds developer tooling for cloud-native applications.",
                    "intent_data": {"score": 85, "topics": ["cloud migration", "DevOps automation"]},
                    "growth_signals": {
                        "hiring_growth_6m": 22,
                        "web_traffic_growth_6m": 34,
                        "recent_funding": True,
                    },
                },
            ],
            "pagination": {"total_entries": 1},
        }

    def get_sequences(self) -> dict:
        """Get all active email sequences/cadences."""
        if self.live:
            resp = httpx.get(f"{self.BASE_URL}/emailer_campaigns", headers=self.headers, timeout=30)
            resp.raise_for_status()
            return resp.json()

        return {
            "emailer_campaigns": [
                {"id": "seq_001", "name": "Inbound Trial → Demo", "num_steps": 5, "active": True, "type": "outbound"},
                {"id": "seq_002", "name": "Cold Outreach - Engineering Leaders", "num_steps": 7, "active": True, "type": "outbound"},
                {"id": "seq_003", "name": "Post-Demo Nurture", "num_steps": 4, "active": True, "type": "outbound"},
                {"id": "seq_004", "name": "Champion Re-engage", "num_steps": 3, "active": True, "type": "outbound"},
                {"id": "seq_005", "name": "Closed Lost 90-day Follow-up", "num_steps": 3, "active": True, "type": "outbound"},
            ]
        }

    def add_to_sequence(self, contact_email: str, sequence_id: str, personalization: dict | None = None) -> dict:
        """Add a contact to an email sequence."""
        if self.live:
            payload = {
                "emailer_campaign_id": sequence_id,
                "contact_email": contact_email,
                "send_email_from_email_account_id": "default",
            }
            if personalization:
                payload["custom_fields"] = personalization
            resp = httpx.post(
                f"{self.BASE_URL}/emailer_campaigns/{sequence_id}/add_contact_ids",
                headers=self.headers,
                json=payload,
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        return {
            "contact": {"email": contact_email, "emailer_campaign_id": sequence_id},
            "status": "enrolled",
            "message": f"Successfully enrolled {contact_email} in sequence {sequence_id}",
        }

    def get_contact_activity(self, contact_email: str) -> dict:
        """Get email open/click activity for a contact."""
        if self.live:
            resp = httpx.get(
                f"{self.BASE_URL}/contacts/search",
                headers=self.headers,
                params={"email": contact_email},
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()
            if data.get("contacts"):
                cid = data["contacts"][0]["id"]
                resp2 = httpx.get(f"{self.BASE_URL}/contacts/{cid}/activities", headers=self.headers, timeout=30)
                return resp2.json()
            return {"activities": []}

        return {
            "activities": [
                {"type": "email_open", "email_subject": "Quick question about your deployment pipeline", "timestamp": (datetime.now() - timedelta(days=2)).isoformat(), "count": 3},
                {"type": "email_click", "link": "https://acme.com/case-study", "timestamp": (datetime.now() - timedelta(days=2, hours=1)).isoformat()},
                {"type": "email_open", "email_subject": "Following up on cloud infrastructure", "timestamp": (datetime.now() - timedelta(days=8)).isoformat(), "count": 1},
            ]
        }
