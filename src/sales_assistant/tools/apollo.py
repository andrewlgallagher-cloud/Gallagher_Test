"""
Apollo.io integration tools.
Apollo.io provides contact/company data enrichment, lead scoring,
email sequences, and prospecting capabilities.
"""

import os
import json
from typing import Optional, Any
import httpx

from ..models.contacts import Contact, Company


APOLLO_BASE_URL = "https://api.apollo.io/v1"


class ApolloTools:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("APOLLO_API_KEY", "")
        self.client = httpx.AsyncClient(
            headers={"Cache-Control": "no-cache", "Content-Type": "application/json"},
            timeout=30.0,
        )

    async def enrich_contact(self, email: str = "", first_name: str = "", last_name: str = "", domain: str = "") -> dict[str, Any]:
        """
        Enrich a contact using Apollo.io's People Match API.
        Returns detailed contact information including job title, phone, LinkedIn, etc.
        """
        if not self.api_key:
            return self._mock_contact_enrichment(email, first_name, last_name)

        payload = {
            "api_key": self.api_key,
            "reveal_personal_emails": False,
            "reveal_phone_number": True,
        }
        if email:
            payload["email"] = email
        if first_name:
            payload["first_name"] = first_name
        if last_name:
            payload["last_name"] = last_name
        if domain:
            payload["domain"] = domain

        try:
            resp = await self.client.post(f"{APOLLO_BASE_URL}/people/match", json=payload)
            resp.raise_for_status()
            data = resp.json()
            person = data.get("person", {})

            return {
                "id": person.get("id"),
                "first_name": person.get("first_name", first_name),
                "last_name": person.get("last_name", last_name),
                "email": person.get("email", email),
                "title": person.get("title"),
                "seniority": person.get("seniority"),
                "department": person.get("departments", [None])[0],
                "phone": person.get("sanitized_phone"),
                "linkedin_url": person.get("linkedin_url"),
                "company_name": person.get("organization", {}).get("name"),
                "company_domain": person.get("organization", {}).get("primary_domain"),
                "employee_count": person.get("organization", {}).get("estimated_num_employees"),
                "industry": person.get("organization", {}).get("industry"),
                "technologies": person.get("organization", {}).get("current_technologies", []),
                "intent_topics": person.get("intent_data", {}).get("topics", []),
                "engagement_score": person.get("contact_engagement_score"),
            }
        except Exception as e:
            return {"error": str(e), "email": email}

    async def enrich_company(self, domain: str = "", company_name: str = "") -> dict[str, Any]:
        """
        Enrich company data using Apollo.io's Organization Enrich API.
        Returns headcount, revenue, tech stack, funding, and more.
        """
        if not self.api_key:
            return self._mock_company_enrichment(domain, company_name)

        params = {"api_key": self.api_key}
        if domain:
            params["domain"] = domain
        if company_name:
            params["name"] = company_name

        try:
            resp = await self.client.get(f"{APOLLO_BASE_URL}/organizations/enrich", params=params)
            resp.raise_for_status()
            org = resp.json().get("organization", {})

            return {
                "id": org.get("id"),
                "name": org.get("name"),
                "domain": org.get("primary_domain"),
                "website": org.get("website_url"),
                "linkedin_url": org.get("linkedin_url"),
                "industry": org.get("industry"),
                "employee_count": org.get("estimated_num_employees"),
                "annual_revenue": org.get("annual_revenue_printed"),
                "funding_total": org.get("total_funding"),
                "funding_stage": org.get("latest_funding_stage"),
                "technology_stack": [t.get("name") for t in org.get("current_technologies", [])],
                "seo_description": org.get("seo_description"),
                "short_description": org.get("short_description"),
                "hq_location": f"{org.get('city', '')}, {org.get('state', '')}, {org.get('country', '')}".strip(", "),
            }
        except Exception as e:
            return {"error": str(e), "domain": domain}

    async def search_contacts(self, job_titles: list[str], company_domain: str = "", keywords: list[str] = None, page: int = 1) -> dict[str, Any]:
        """
        Search for contacts matching specific criteria (title, company, keywords).
        Useful for finding additional stakeholders at a prospect company.
        """
        if not self.api_key:
            return self._mock_contact_search(job_titles, company_domain)

        payload = {
            "api_key": self.api_key,
            "page": page,
            "per_page": 10,
            "person_titles": job_titles,
        }
        if company_domain:
            payload["q_organization_domains"] = company_domain
        if keywords:
            payload["q_keywords"] = " ".join(keywords)

        try:
            resp = await self.client.post(f"{APOLLO_BASE_URL}/mixed_people/search", json=payload)
            resp.raise_for_status()
            data = resp.json()

            contacts = []
            for p in data.get("people", []):
                contacts.append({
                    "id": p.get("id"),
                    "name": f"{p.get('first_name', '')} {p.get('last_name', '')}".strip(),
                    "title": p.get("title"),
                    "email": p.get("email"),
                    "seniority": p.get("seniority"),
                    "linkedin_url": p.get("linkedin_url"),
                    "company": p.get("organization", {}).get("name"),
                })

            return {
                "contacts": contacts,
                "total": data.get("pagination", {}).get("total_entries", len(contacts)),
                "page": page,
            }
        except Exception as e:
            return {"error": str(e)}

    async def get_intent_data(self, domain: str) -> dict[str, Any]:
        """
        Get buyer intent signals for a company from Apollo.io.
        Shows what topics they're researching, indicating purchase readiness.
        """
        if not self.api_key:
            return self._mock_intent_data(domain)

        try:
            params = {"api_key": self.api_key, "domain": domain}
            resp = await self.client.get(f"{APOLLO_BASE_URL}/organizations/intent", params=params)
            resp.raise_for_status()
            data = resp.json()

            return {
                "domain": domain,
                "intent_score": data.get("intent_score"),
                "intent_topics": data.get("intent_topics", []),
                "buying_committee_size": data.get("buying_committee_size"),
                "page_views_growth": data.get("page_views_growth"),
                "is_buying_signal": data.get("is_buying_signal", False),
            }
        except Exception as e:
            return {"error": str(e), "domain": domain}

    async def create_sequence_enrollment(self, contact_id: str, sequence_id: str) -> dict[str, Any]:
        """Enroll a contact in an Apollo.io email sequence."""
        if not self.api_key:
            return {"success": True, "message": f"[MOCK] Enrolled {contact_id} in sequence {sequence_id}"}

        try:
            payload = {
                "api_key": self.api_key,
                "contact_ids": [contact_id],
                "sequence_id": sequence_id,
            }
            resp = await self.client.post(f"{APOLLO_BASE_URL}/sequence_steps/enrollments", json=payload)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            return {"error": str(e)}

    # --- Mock data for when API key is not available ---

    def _mock_contact_enrichment(self, email: str, first_name: str, last_name: str) -> dict:
        return {
            "id": "mock_contact_001",
            "first_name": first_name or "John",
            "last_name": last_name or "Smith",
            "email": email or "john.smith@acmecorp.com",
            "title": "VP of Engineering",
            "seniority": "vp",
            "department": "Engineering",
            "phone": "+1 (555) 123-4567",
            "linkedin_url": "https://linkedin.com/in/johnsmith",
            "company_name": "Acme Corp",
            "company_domain": "acmecorp.com",
            "employee_count": 2500,
            "industry": "Software",
            "technologies": ["AWS", "Kubernetes", "Terraform", "Datadog"],
            "intent_topics": ["cloud infrastructure", "developer tools"],
            "engagement_score": 72,
            "_note": "Mock data — set APOLLO_API_KEY for real enrichment",
        }

    def _mock_company_enrichment(self, domain: str, company_name: str) -> dict:
        return {
            "id": "mock_org_001",
            "name": company_name or "Acme Corp",
            "domain": domain or "acmecorp.com",
            "website": f"https://{domain or 'acmecorp.com'}",
            "industry": "Software",
            "employee_count": 2500,
            "annual_revenue": "$50M-$100M",
            "funding_stage": "Series C",
            "funding_total": "$75M",
            "technology_stack": ["AWS", "React", "Python", "PostgreSQL", "Kubernetes"],
            "short_description": "Leading provider of enterprise software solutions for mid-market companies.",
            "hq_location": "San Francisco, CA, US",
            "_note": "Mock data — set APOLLO_API_KEY for real enrichment",
        }

    def _mock_contact_search(self, job_titles: list, domain: str) -> dict:
        return {
            "contacts": [
                {"id": "c001", "name": "Sarah Johnson", "title": "CTO", "email": "sjohnson@acme.com", "seniority": "c_suite", "company": "Acme Corp"},
                {"id": "c002", "name": "Mike Chen", "title": "Director of IT", "email": "mchen@acme.com", "seniority": "director", "company": "Acme Corp"},
                {"id": "c003", "name": "Lisa Park", "title": "VP Engineering", "email": "lpark@acme.com", "seniority": "vp", "company": "Acme Corp"},
            ],
            "total": 3,
            "_note": "Mock data — set APOLLO_API_KEY for real search",
        }

    def _mock_intent_data(self, domain: str) -> dict:
        return {
            "domain": domain,
            "intent_score": 78,
            "intent_topics": ["cloud migration", "developer productivity", "cost optimization"],
            "buying_committee_size": 4,
            "is_buying_signal": True,
            "_note": "Mock data — set APOLLO_API_KEY for real intent data",
        }

    def get_tool_definitions(self) -> list[dict]:
        """Return Anthropic tool definitions for Apollo.io capabilities."""
        return [
            {
                "name": "apollo_enrich_contact",
                "description": "Enrich a contact with detailed information from Apollo.io including job title, phone, LinkedIn, company details, and intent signals. Use when you need to learn more about a prospect or stakeholder.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "email": {"type": "string", "description": "Contact's email address"},
                        "first_name": {"type": "string", "description": "Contact's first name"},
                        "last_name": {"type": "string", "description": "Contact's last name"},
                        "domain": {"type": "string", "description": "Company domain (e.g., acme.com)"},
                    },
                },
            },
            {
                "name": "apollo_enrich_company",
                "description": "Enrich a company with detailed firmographic data from Apollo.io including employee count, revenue, technology stack, funding info, and more.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "domain": {"type": "string", "description": "Company domain (e.g., acme.com)"},
                        "company_name": {"type": "string", "description": "Company name"},
                    },
                },
            },
            {
                "name": "apollo_search_contacts",
                "description": "Search for contacts at a company by job title. Use to find additional stakeholders, decision makers, or build a buying committee map.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "job_titles": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of job titles to search for (e.g., ['CTO', 'VP Engineering', 'Director of IT'])",
                        },
                        "company_domain": {"type": "string", "description": "Company domain to filter by"},
                        "keywords": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Additional keywords to filter results",
                        },
                    },
                    "required": ["job_titles"],
                },
            },
            {
                "name": "apollo_get_intent_data",
                "description": "Get buyer intent signals for a company showing what topics they're actively researching. High intent scores indicate the company is in-market and ready to buy.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "domain": {"type": "string", "description": "Company domain"},
                    },
                    "required": ["domain"],
                },
            },
        ]

    async def execute_tool(self, tool_name: str, tool_input: dict) -> str:
        """Execute an Apollo tool by name and return result as string."""
        if tool_name == "apollo_enrich_contact":
            result = await self.enrich_contact(**tool_input)
        elif tool_name == "apollo_enrich_company":
            result = await self.enrich_company(**tool_input)
        elif tool_name == "apollo_search_contacts":
            result = await self.search_contacts(**tool_input)
        elif tool_name == "apollo_get_intent_data":
            result = await self.get_intent_data(**tool_input)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}
        return json.dumps(result, indent=2)
