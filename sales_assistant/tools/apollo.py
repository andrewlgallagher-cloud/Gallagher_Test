"""Apollo.io integration — prospecting, contact enrichment, and sequence management.

Real API docs: https://apolloio.github.io/apollo-api-docs/
Set USE_LIVE_APOLLO=true and APOLLO_API_KEY to use the live API.
"""
from datetime import datetime, timedelta
import httpx
from ..config import config


class ApolloTool:
    """Apollo.io API client with RouteIQ demo data."""

    BASE_URL = config.apollo_base_url

    def __init__(self):
        self.live = config.use_live_apollo and bool(config.apollo_api_key)
        self.headers = {"Content-Type": "application/json", "Cache-Control": "no-cache"}
        if self.live:
            self.headers["x-api-key"] = config.apollo_api_key

    def search_people(self, query="", company_name="", titles=None,
                      seniority_levels=None, industries=None, page=1, per_page=10):
        """Search Apollo's database of 275M+ contacts."""
        if self.live:
            payload = {"q_organization_name": company_name, "q_keywords": query,
                       "page": page, "per_page": per_page}
            if titles:
                payload["person_titles"] = titles
            if seniority_levels:
                payload["person_seniorities"] = seniority_levels
            resp = httpx.post(f"{self.BASE_URL}/mixed_people/search",
                              headers=self.headers, json=payload, timeout=30)
            resp.raise_for_status()
            return resp.json()

        return {
            "people": [
                {
                    "id": "apo_001",
                    "name": "Debbie Kowalski",
                    "title": "VP of Operations",
                    "email": "d.kowalski@summitfreight.com",
                    "phone": "+1-312-555-0141",
                    "linkedin_url": "https://linkedin.com/in/debbiekowalski",
                    "organization": {
                        "name": "Summit Freight Solutions",
                        "website_url": "summitfreight.com",
                        "industry": "Freight & Logistics",
                        "employees": 420,
                        "annual_revenue": 62000000,
                        "fleet_size": 85,
                    },
                    "seniority": "vp",
                    "city": "Chicago", "state": "IL",
                    "intent_data": {
                        "score": 91,
                        "topics": ["fleet management software", "route optimization", "ELD compliance"],
                    },
                },
                {
                    "id": "apo_002",
                    "name": "Ray Delgado",
                    "title": "Director of Fleet Operations",
                    "email": "rdelgado@bluelinedist.com",
                    "phone": "+1-713-555-0209",
                    "linkedin_url": "https://linkedin.com/in/raydelgado",
                    "organization": {
                        "name": "BlueLine Distribution",
                        "website_url": "bluelinedist.com",
                        "industry": "Distribution & Logistics",
                        "employees": 780,
                        "annual_revenue": 145000000,
                        "fleet_size": 200,
                    },
                    "seniority": "director",
                    "city": "Houston", "state": "TX",
                    "intent_data": {
                        "score": 78,
                        "topics": ["driver safety analytics", "predictive maintenance", "fuel cost reduction"],
                    },
                },
                {
                    "id": "apo_003",
                    "name": "Mike Tomlinson",
                    "title": "CEO",
                    "email": "mike@apexdeliverygroup.com",
                    "phone": "+1-602-555-0317",
                    "linkedin_url": "https://linkedin.com/in/miketomlinson",
                    "organization": {
                        "name": "Apex Delivery Group",
                        "website_url": "apexdeliverygroup.com",
                        "industry": "Last-Mile Delivery",
                        "employees": 185,
                        "annual_revenue": 28000000,
                        "fleet_size": 45,
                    },
                    "seniority": "c_suite",
                    "city": "Phoenix", "state": "AZ",
                    "intent_data": {
                        "score": 85,
                        "topics": ["last-mile optimization", "customer delivery notifications", "fleet tracking"],
                    },
                },
                {
                    "id": "apo_004",
                    "name": "Sharon Breckenridge",
                    "title": "CFO",
                    "email": "s.breckenridge@midwestlogistics.com",
                    "phone": "+1-614-555-0422",
                    "linkedin_url": "https://linkedin.com/in/sharonbreckenridge",
                    "organization": {
                        "name": "Midwest Logistics Partners",
                        "website_url": "midwestlogistics.com",
                        "industry": "Regional Freight",
                        "employees": 1100,
                        "annual_revenue": 210000000,
                        "fleet_size": 310,
                    },
                    "seniority": "c_suite",
                    "city": "Columbus", "state": "OH",
                    "intent_data": {
                        "score": 72,
                        "topics": ["fleet cost reduction", "compliance automation", "renewal evaluation"],
                    },
                },
                {
                    "id": "apo_005",
                    "name": "Carlos Reyes",
                    "title": "COO",
                    "email": "c.reyes@ironroadtransport.com",
                    "phone": "+1-469-555-0530",
                    "linkedin_url": "https://linkedin.com/in/carlosreyes",
                    "organization": {
                        "name": "Iron Road Transport",
                        "website_url": "ironroadtransport.com",
                        "industry": "Regional Trucking",
                        "employees": 290,
                        "annual_revenue": 41000000,
                        "fleet_size": 68,
                    },
                    "seniority": "c_suite",
                    "city": "Dallas", "state": "TX",
                    "intent_data": {
                        "score": 88,
                        "topics": ["fuel efficiency AI", "driver coaching", "route optimization"],
                    },
                },
            ],
            "pagination": {"page": 1, "per_page": 10, "total_entries": 1847, "total_pages": 185},
        }

    def get_person(self, person_id):
        """Get detailed enriched profile for a specific Apollo contact."""
        if self.live:
            resp = httpx.get(f"{self.BASE_URL}/people/match", headers=self.headers,
                             params={"id": person_id, "reveal_personal_emails": True}, timeout=30)
            resp.raise_for_status()
            return resp.json()

        return {
            "person": {
                "id": person_id,
                "name": "Debbie Kowalski",
                "title": "VP of Operations",
                "email": "d.kowalski@summitfreight.com",
                "email_status": "verified",
                "phone": "+1-312-555-0141",
                "linkedin_url": "https://linkedin.com/in/debbiekowalski",
                "bio": "Operations leader with 18 years running high-volume freight networks. Focused on cost efficiency and driver retention.",
                "organization": {
                    "name": "Summit Freight Solutions",
                    "industry": "Freight & Logistics",
                    "employees": 420,
                    "fleet_size": 85,
                    "founded_year": 2004,
                    "technologies": ["Samsara (current — evaluating alternatives)", "McLeod TMS", "QuickBooks"],
                    "annual_revenue": 62000000,
                },
                "employment_history": [
                    {"title": "VP of Operations", "company": "Summit Freight Solutions", "start_date": "2019-04"},
                    {"title": "Director of Dispatch", "company": "Heartland Carriers", "start_date": "2014-01", "end_date": "2019-03"},
                ],
            }
        }

    def search_companies(self, query="", industries=None, employee_ranges=None,
                         revenue_ranges=None, technologies=None, page=1):
        """Search companies in Apollo."""
        if self.live:
            payload = {"q_organization_name": query, "page": page, "per_page": 10}
            resp = httpx.post(f"{self.BASE_URL}/mixed_companies/search",
                              headers=self.headers, json=payload, timeout=30)
            resp.raise_for_status()
            return resp.json()

        return {
            "organizations": [
                {
                    "id": "org_001",
                    "name": "Summit Freight Solutions",
                    "industry": "Freight & Logistics",
                    "employees": 420,
                    "fleet_size": 85,
                    "annual_revenue": 62000000,
                    "city": "Chicago", "state": "IL",
                    "technologies": ["Samsara", "McLeod TMS"],
                    "growth_signals": {
                        "hiring_growth_6m": 18,
                        "job_posts": ["Dispatch Coordinator (2)", "Fleet Manager"],
                        "recent_news": "Expanded into Wisconsin and Indiana — added 15 trucks Q3",
                    },
                    "intent_data": {"score": 91, "topics": ["fleet management", "route optimization"]},
                },
                {
                    "id": "org_005",
                    "name": "Iron Road Transport",
                    "industry": "Regional Trucking",
                    "employees": 290,
                    "fleet_size": 68,
                    "annual_revenue": 41000000,
                    "city": "Dallas", "state": "TX",
                    "technologies": ["Motive (KeepTruckin)", "basic GPS"],
                    "growth_signals": {
                        "hiring_growth_6m": 24,
                        "job_posts": ["CDL Driver (8)", "Operations Analyst"],
                        "recent_news": "Won 3-year contract with Home Depot regional distribution",
                    },
                    "intent_data": {"score": 88, "topics": ["fuel efficiency AI", "driver coaching"]},
                },
            ],
            "pagination": {"total_entries": 2},
        }

    def get_sequences(self):
        """Get all active email sequences/cadences."""
        if self.live:
            resp = httpx.get(f"{self.BASE_URL}/emailer_campaigns", headers=self.headers, timeout=30)
            resp.raise_for_status()
            return resp.json()

        return {
            "emailer_campaigns": [
                {"id": "seq_001", "name": "VP Ops / Fleet Director — Cold Outreach (7-step)", "num_steps": 7, "active": True, "avg_open_rate": 0.54, "avg_reply_rate": 0.18},
                {"id": "seq_002", "name": "CEO/COO — Regional Carrier Cold (5-step)", "num_steps": 5, "active": True, "avg_open_rate": 0.49, "avg_reply_rate": 0.14},
                {"id": "seq_003", "name": "Post-Demo Nurture — No Decision (4-step)", "num_steps": 4, "active": True, "avg_open_rate": 0.61, "avg_reply_rate": 0.22},
                {"id": "seq_004", "name": "Samsara/Motive Displacement — Competitive (6-step)", "num_steps": 6, "active": True, "avg_open_rate": 0.58, "avg_reply_rate": 0.21},
                {"id": "seq_005", "name": "Renewal At-Risk Re-Engagement (3-step)", "num_steps": 3, "active": True, "avg_open_rate": 0.66, "avg_reply_rate": 0.29},
                {"id": "seq_006", "name": "New Contract Win — Referral Ask (2-step)", "num_steps": 2, "active": True, "avg_open_rate": 0.71, "avg_reply_rate": 0.38},
            ]
        }

    def add_to_sequence(self, contact_email, sequence_id, personalization=None):
        """Enroll a contact in an Apollo email sequence."""
        if self.live:
            payload = {"emailer_campaign_id": sequence_id, "contact_email": contact_email}
            resp = httpx.post(f"{self.BASE_URL}/emailer_campaigns/{sequence_id}/add_contact_ids",
                              headers=self.headers, json=payload, timeout=30)
            resp.raise_for_status()
            return resp.json()

        return {
            "contact": {"email": contact_email, "emailer_campaign_id": sequence_id},
            "status": "enrolled",
            "message": f"Successfully enrolled {contact_email} in sequence {sequence_id}. First email sends in 24 hours.",
        }

    def get_contact_activity(self, contact_email):
        """Get email open/click activity history for a contact."""
        if self.live:
            resp = httpx.get(f"{self.BASE_URL}/contacts/search", headers=self.headers,
                             params={"email": contact_email}, timeout=30)
            resp.raise_for_status()
            return resp.json()

        return {
            "activities": [
                {"type": "email_open", "email_subject": "Summit Freight + RouteIQ: 18% fuel savings in 90 days", "timestamp": (datetime.now() - timedelta(days=1)).isoformat(), "count": 4},
                {"type": "email_click", "link": "https://routeiq.ai/case-study/heartland-carriers", "timestamp": (datetime.now() - timedelta(days=1, hours=2)).isoformat()},
                {"type": "email_open", "email_subject": "How Heartland Carriers cut dispatch costs by $420K", "timestamp": (datetime.now() - timedelta(days=6)).isoformat(), "count": 2},
                {"type": "email_open", "email_subject": "Quick question about Summit's dispatch ops", "timestamp": (datetime.now() - timedelta(days=14)).isoformat(), "count": 1},
            ]
        }
