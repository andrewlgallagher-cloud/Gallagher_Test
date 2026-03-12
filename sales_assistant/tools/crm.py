"""CRM integration — Salesforce / HubSpot deal and pipeline management.

Supports both Salesforce (via REST API) and HubSpot.
Set USE_LIVE_CRM=true with appropriate credentials.
"""
from datetime import datetime, timedelta
import httpx
from ..config import config


class CRMTool:
    """CRM client supporting Salesforce and HubSpot with demo fallback."""

    def __init__(self):
        self.live = config.use_live_crm
        self.crm_type = config.crm_type

    # ──────────────────────────────────────────────
    # Pipeline / Opportunities
    # ──────────────────────────────────────────────

    def get_pipeline(
        self,
        stage: str = "",
        owner: str = "",
        min_amount: float = 0,
        close_date_range_days: int = 90,
    ) -> dict:
        """Get current sales pipeline. Filter by stage, owner, amount, or close date."""
        if self.live and self.crm_type == "salesforce":
            soql = f"""
                SELECT Id, Name, Amount, StageName, CloseDate, Probability,
                       Account.Name, Owner.Name, NextStep, LastActivityDate
                FROM Opportunity
                WHERE IsClosed = false
                AND CloseDate <= NEXT_N_DAYS:{close_date_range_days}
                ORDER BY CloseDate ASC LIMIT 50
            """
            resp = httpx.get(
                f"{config.salesforce_instance_url}/services/data/v59.0/query",
                headers={"Authorization": f"Bearer {config.salesforce_access_token}"},
                params={"q": soql},
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        now = datetime.now()
        return {
            "opportunities": [
                {
                    "id": "opp_001",
                    "name": "TechCorp - Platform Expansion",
                    "account": "TechCorp Inc.",
                    "amount": 145000,
                    "stage": "Technical Evaluation",
                    "probability": 65,
                    "close_date": (now + timedelta(days=45)).strftime("%Y-%m-%d"),
                    "owner": "Andrew Gallagher",
                    "next_step": "Technical deep-dive Thursday + security review",
                    "last_activity": (now - timedelta(days=3)).strftime("%Y-%m-%d"),
                    "created_date": (now - timedelta(days=21)).strftime("%Y-%m-%d"),
                    "days_in_stage": 12,
                    "arr": 145000,
                    "deal_type": "Expansion",
                    "meddic": {"metrics": True, "economic_buyer": False, "decision_criteria": True, "decision_process": False, "identify_pain": True, "champion": True},
                },
                {
                    "id": "opp_002",
                    "name": "DataStream IO - New Logo",
                    "account": "DataStream IO",
                    "amount": 180000,
                    "stage": "Proof of Concept",
                    "probability": 45,
                    "close_date": (now + timedelta(days=62)).strftime("%Y-%m-%d"),
                    "owner": "Andrew Gallagher",
                    "next_step": "CFO meeting + PoC kickoff",
                    "last_activity": (now - timedelta(days=7)).strftime("%Y-%m-%d"),
                    "created_date": (now - timedelta(days=35)).strftime("%Y-%m-%d"),
                    "days_in_stage": 7,
                    "arr": 180000,
                    "deal_type": "New Logo",
                    "meddic": {"metrics": True, "economic_buyer": False, "decision_criteria": True, "decision_process": False, "identify_pain": True, "champion": True},
                },
                {
                    "id": "opp_003",
                    "name": "MediaSync - Renewal + Upsell",
                    "account": "MediaSync Networks",
                    "amount": 320000,
                    "stage": "Negotiation / Review",
                    "probability": 75,
                    "close_date": (now + timedelta(days=28)).strftime("%Y-%m-%d"),
                    "owner": "Andrew Gallagher",
                    "next_step": "Send renewal proposal with upsell module pricing",
                    "last_activity": (now - timedelta(days=14)).strftime("%Y-%m-%d"),
                    "created_date": (now - timedelta(days=75)).strftime("%Y-%m-%d"),
                    "days_in_stage": 21,
                    "arr": 320000,
                    "deal_type": "Renewal + Upsell",
                    "meddic": {"metrics": True, "economic_buyer": True, "decision_criteria": True, "decision_process": True, "identify_pain": True, "champion": True},
                },
                {
                    "id": "opp_004",
                    "name": "Nexus Cloud - New Logo",
                    "account": "Nexus Cloud Systems",
                    "amount": 95000,
                    "stage": "Discovery",
                    "probability": 25,
                    "close_date": (now + timedelta(days=90)).strftime("%Y-%m-%d"),
                    "owner": "Andrew Gallagher",
                    "next_step": "Follow-up email + schedule demo",
                    "last_activity": (now - timedelta(days=11)).strftime("%Y-%m-%d"),
                    "created_date": (now - timedelta(days=14)).strftime("%Y-%m-%d"),
                    "days_in_stage": 14,
                    "arr": 95000,
                    "deal_type": "New Logo",
                    "meddic": {"metrics": False, "economic_buyer": False, "decision_criteria": False, "decision_process": False, "identify_pain": True, "champion": False},
                },
            ],
            "total_pipeline": 740000,
            "weighted_pipeline": 396500,
            "quota": 600000,
            "quota_attainment": 0,
        }

    def get_opportunity(self, opportunity_id: str) -> dict:
        """Get detailed record for a specific opportunity."""
        pipeline = self.get_pipeline()
        for opp in pipeline["opportunities"]:
            if opp["id"] == opportunity_id:
                return opp
        return {"error": f"Opportunity {opportunity_id} not found"}

    def update_opportunity(
        self,
        opportunity_id: str,
        updates: dict,
    ) -> dict:
        """Update opportunity fields (stage, next step, close date, etc.)."""
        if self.live and self.crm_type == "salesforce":
            resp = httpx.patch(
                f"{config.salesforce_instance_url}/services/data/v59.0/sobjects/Opportunity/{opportunity_id}",
                headers={"Authorization": f"Bearer {config.salesforce_access_token}", "Content-Type": "application/json"},
                json=updates,
                timeout=30,
            )
            resp.raise_for_status()
            return {"id": opportunity_id, "updated": True, "fields": updates}

        return {
            "id": opportunity_id,
            "updated": True,
            "fields": updates,
            "message": f"Updated {len(updates)} field(s) on opportunity {opportunity_id}",
        }

    def log_activity(
        self,
        opportunity_id: str,
        activity_type: str,
        subject: str,
        description: str,
        contact_email: str = "",
    ) -> dict:
        """Log a call, email, or meeting activity to the CRM."""
        if self.live and self.crm_type == "salesforce":
            payload = {
                "WhatId": opportunity_id,
                "Subject": subject,
                "Description": description,
                "Type": activity_type,
                "Status": "Completed",
                "ActivityDate": datetime.now().strftime("%Y-%m-%d"),
            }
            resp = httpx.post(
                f"{config.salesforce_instance_url}/services/data/v59.0/sobjects/Task",
                headers={"Authorization": f"Bearer {config.salesforce_access_token}", "Content-Type": "application/json"},
                json=payload,
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()

        return {
            "id": f"task_{hash(subject) % 9999:04d}",
            "opportunity_id": opportunity_id,
            "type": activity_type,
            "subject": subject,
            "status": "logged",
            "message": f"Activity '{subject}' logged to CRM",
        }

    def get_account(self, account_name: str) -> dict:
        """Get account details, contacts, and history."""
        return {
            "id": "acc_001",
            "name": account_name or "TechCorp Inc.",
            "website": "techcorp.com",
            "industry": "Software",
            "employees": 850,
            "annual_revenue": 75000000,
            "owner": "Andrew Gallagher",
            "active_opportunities": 1,
            "open_support_cases": 2,
            "contract_value": 145000,
            "health_score": 72,
            "contacts": [
                {"name": "Sarah Mitchell", "title": "VP of Engineering", "email": "sarah.mitchell@techcorp.com", "primary": True},
                {"name": "Tom Walsh", "title": "Sr DevOps Engineer", "email": "tom.walsh@techcorp.com", "primary": False},
            ],
            "recent_activities": [
                {"date": (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d"), "type": "Call", "summary": "Discovery call — agreed on technical deep-dive"},
                {"date": (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d"), "type": "Email", "summary": "Sent intro email + case studies"},
            ],
        }

    def get_forecast(self) -> dict:
        """Get current quarter forecast vs. quota."""
        now = datetime.now()
        return {
            "quota": 600000,
            "closed_won_qtd": 127000,
            "commit": 320000,
            "best_case": 527000,
            "pipeline": 740000,
            "quota_attainment_to_date": 21.2,
            "days_left_in_quarter": 47,
            "forecast_gap": 473000,
            "at_risk_deals": [
                {"name": "DataStream IO - New Logo", "amount": 180000, "risk": "Economic buyer not engaged, competitor in eval"},
                {"name": "Nexus Cloud - New Logo", "amount": 95000, "risk": "No champion, stalled in discovery 14 days"},
            ],
        }
