"""CRM integration — Salesforce / HubSpot deal and pipeline management."""
from datetime import datetime, timedelta
import httpx
from ..config import config


class CRMTool:
    """CRM client with RouteIQ demo data."""

    def __init__(self):
        self.live = config.use_live_crm
        self.crm_type = config.crm_type

    def get_pipeline(self, stage="", owner="", min_amount=0, close_date_range_days=90):
        """Get current sales pipeline."""
        if self.live and self.crm_type == "salesforce":
            soql = f"SELECT Id,Name,Amount,StageName,CloseDate,Probability,Account.Name,Owner.Name,NextStep FROM Opportunity WHERE IsClosed=false AND CloseDate<=NEXT_N_DAYS:{close_date_range_days} ORDER BY CloseDate ASC LIMIT 50"
            resp = httpx.get(f"{config.salesforce_instance_url}/services/data/v59.0/query",
                             headers={"Authorization": f"Bearer {config.salesforce_access_token}"},
                             params={"q": soql}, timeout=30)
            resp.raise_for_status()
            return resp.json()

        now = datetime.now()
        return {
            "opportunities": [
                {
                    "id": "opp_004",
                    "name": "Midwest Logistics — Renewal + Predictive Maintenance Upsell",
                    "account": "Midwest Logistics Partners",
                    "rep": "Jennifer Park",
                    "amount": 273000,
                    "stage": "Negotiation / Renewal",
                    "probability": 82,
                    "close_date": (now + timedelta(days=22)).strftime("%Y-%m-%d"),
                    "next_step": "Send renewal proposal with 3-year option + PM module bundle by Friday",
                    "last_activity": (now - timedelta(days=5)).strftime("%Y-%m-%d"),
                    "days_in_stage": 14,
                    "arr": 273000,
                    "deal_type": "Renewal + Upsell",
                    "fleet_size": 310,
                    "meddic": {"metrics": True, "economic_buyer": True, "decision_criteria": True, "decision_process": True, "identify_pain": True, "champion": True},
                    "forecast_category": "Commit",
                },
                {
                    "id": "opp_001",
                    "name": "Summit Freight — New Logo",
                    "account": "Summit Freight Solutions",
                    "rep": "Andrew Gallagher",
                    "amount": 95000,
                    "stage": "Discovery / Demo Scheduled",
                    "probability": 55,
                    "close_date": (now + timedelta(days=52)).strftime("%Y-%m-%d"),
                    "next_step": "Demo + CFO Gary Thursday — prep ROI model and Heartland case study",
                    "last_activity": (now - timedelta(days=2)).strftime("%Y-%m-%d"),
                    "days_in_stage": 5,
                    "arr": 95000,
                    "deal_type": "New Logo",
                    "fleet_size": 85,
                    "meddic": {"metrics": True, "economic_buyer": False, "decision_criteria": True, "decision_process": False, "identify_pain": True, "champion": True},
                    "forecast_category": "Best Case",
                },
                {
                    "id": "opp_003",
                    "name": "Apex Delivery — New Logo",
                    "account": "Apex Delivery Group",
                    "rep": "Sarah Chen",
                    "amount": 52000,
                    "stage": "Proof of Value / References",
                    "probability": 60,
                    "close_date": (now + timedelta(days=18)).strftime("%Y-%m-%d"),
                    "next_step": "Send references to Mike — 2 comparable last-mile operators",
                    "last_activity": (now - timedelta(days=8)).strftime("%Y-%m-%d"),
                    "days_in_stage": 8,
                    "arr": 52000,
                    "deal_type": "New Logo",
                    "fleet_size": 45,
                    "meddic": {"metrics": True, "economic_buyer": True, "decision_criteria": True, "decision_process": True, "identify_pain": True, "champion": True},
                    "forecast_category": "Best Case",
                },
                {
                    "id": "opp_002",
                    "name": "BlueLine Distribution — Expansion",
                    "account": "BlueLine Distribution",
                    "rep": "Marcus Davis",
                    "amount": 145000,
                    "stage": "Discovery",
                    "probability": 35,
                    "close_date": (now + timedelta(days=75)).strftime("%Y-%m-%d"),
                    "next_step": "Schedule demo — stuck in discovery 6 weeks, needs push",
                    "last_activity": (now - timedelta(days=9)).strftime("%Y-%m-%d"),
                    "days_in_stage": 42,
                    "arr": 145000,
                    "deal_type": "New Logo",
                    "fleet_size": 200,
                    "meddic": {"metrics": True, "economic_buyer": False, "decision_criteria": False, "decision_process": False, "identify_pain": True, "champion": True},
                    "forecast_category": "Pipeline",
                    "risk_flag": "42 days in Discovery — needs to advance or disqualify",
                },
                {
                    "id": "opp_005",
                    "name": "Iron Road Transport — New Logo",
                    "account": "Iron Road Transport",
                    "rep": "Tyler Brooks",
                    "amount": 78000,
                    "stage": "Discovery",
                    "probability": 20,
                    "close_date": (now + timedelta(days=90)).strftime("%Y-%m-%d"),
                    "next_step": "Tyler to call Carlos today — reopen discovery, quantify fuel pain",
                    "last_activity": (now - timedelta(days=11)).strftime("%Y-%m-%d"),
                    "days_in_stage": 11,
                    "arr": 78000,
                    "deal_type": "New Logo",
                    "fleet_size": 68,
                    "meddic": {"metrics": False, "economic_buyer": False, "decision_criteria": False, "decision_process": False, "identify_pain": True, "champion": False},
                    "forecast_category": "Pipeline",
                    "risk_flag": "No next step, price shared without value, needs coaching intervention",
                },
            ],
            "total_pipeline": 643000,
            "weighted_pipeline": 362650,
            "quota": 450000,
            "commit": 273000,
            "best_case": 420000,
            "closed_won_qtd": 127000,
            "quota_attainment_qtd": 28.2,
            "days_left_in_quarter": 47,
            "pipeline_coverage_ratio": 3.2,
        }

    def get_opportunity(self, opportunity_id):
        """Get detailed record for a specific opportunity."""
        pipeline = self.get_pipeline()
        for opp in pipeline["opportunities"]:
            if opp["id"] == opportunity_id:
                return opp
        return {"error": f"Opportunity {opportunity_id} not found"}

    def update_opportunity(self, opportunity_id, updates):
        """Update opportunity fields."""
        if self.live and self.crm_type == "salesforce":
            resp = httpx.patch(
                f"{config.salesforce_instance_url}/services/data/v59.0/sobjects/Opportunity/{opportunity_id}",
                headers={"Authorization": f"Bearer {config.salesforce_access_token}", "Content-Type": "application/json"},
                json=updates, timeout=30)
            resp.raise_for_status()
            return {"id": opportunity_id, "updated": True, "fields": updates}

        return {
            "id": opportunity_id,
            "updated": True,
            "fields": updates,
            "message": f"Updated {len(updates)} field(s) on {opportunity_id}",
        }

    def log_activity(self, opportunity_id, activity_type, subject, description, contact_email=""):
        """Log a completed activity to the CRM."""
        if self.live and self.crm_type == "salesforce":
            payload = {"WhatId": opportunity_id, "Subject": subject, "Description": description,
                       "Type": activity_type, "Status": "Completed", "ActivityDate": datetime.now().strftime("%Y-%m-%d")}
            resp = httpx.post(f"{config.salesforce_instance_url}/services/data/v59.0/sobjects/Task",
                              headers={"Authorization": f"Bearer {config.salesforce_access_token}", "Content-Type": "application/json"},
                              json=payload, timeout=30)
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

    def get_account(self, account_name):
        """Get account details, contacts, and history."""
        accounts = {
            "summit freight": {
                "id": "acc_001", "name": "Summit Freight Solutions",
                "industry": "Freight & Logistics", "employees": 420, "fleet_size": 85,
                "annual_revenue": 62000000, "city": "Chicago", "state": "IL",
                "health_score": 72,
                "contacts": [
                    {"name": "Debbie Kowalski", "title": "VP Operations", "email": "d.kowalski@summitfreight.com", "role": "Champion"},
                    {"name": "Ron Marsh", "title": "Dispatch Manager", "email": "r.marsh@summitfreight.com", "role": "Technical Influencer"},
                    {"name": "Gary (last name TBD)", "title": "CFO", "email": "TBD — get from Debbie", "role": "Economic Buyer"},
                ],
                "current_tech": ["Samsara (unhappy, contract Jan)", "McLeod TMS", "QuickBooks"],
                "recent_activities": [
                    {"date": (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"), "type": "Call", "summary": "Discovery call — $630K pain quantified, demo + CFO Thursday"},
                ],
            },
            "midwest logistics": {
                "id": "acc_004", "name": "Midwest Logistics Partners",
                "industry": "Regional Freight", "employees": 1100, "fleet_size": 310,
                "annual_revenue": 210000000, "city": "Columbus", "state": "OH",
                "health_score": 91,
                "contacts": [
                    {"name": "Sharon Breckenridge", "title": "CFO", "email": "s.breckenridge@midwestlogistics.com", "role": "Economic Buyer"},
                    {"name": "Dave Kimura", "title": "Fleet Director", "email": "d.kimura@midwestlogistics.com", "role": "Champion"},
                ],
                "current_tech": ["RouteIQ (3 years)", "SAP TMS"],
                "roi_delivered": {"fuel_savings": 840000, "downtime_reduction_pct": 31, "safety_score_improvement_pct": 28},
                "recent_activities": [
                    {"date": (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d"), "type": "QBR", "summary": "ROI confirmed $840K, 3-year renewal + PM upsell discussion"},
                ],
            },
        }

        key = account_name.lower()
        for k, v in accounts.items():
            if k in key or key in k:
                return v

        return {"name": account_name, "message": "Account not found in CRM. Search Apollo for contact info."}

    def get_forecast(self):
        """Get current quarter forecast vs. quota."""
        now = datetime.now()
        return {
            "quarter": "Q4",
            "quota": 450000,
            "closed_won_qtd": 127000,
            "quota_attainment_qtd_pct": 28.2,
            "commit": 273000,
            "commit_deals": ["Midwest Logistics — Renewal ($273K)"],
            "best_case": 420000,
            "best_case_deals": ["Midwest Logistics ($273K)", "Summit Freight ($95K)", "Apex Delivery ($52K)"],
            "total_pipeline": 643000,
            "pipeline_coverage_ratio": "3.2x",
            "gap_to_quota": 323000,
            "gap_to_quota_note": "Need $323K more closed won. Midwest Logistics at $273K would get us to 89%. Summit Freight at $95K would push over quota.",
            "days_left_in_quarter": 47,
            "at_risk": [
                {"name": "BlueLine Distribution ($145K)", "rep": "Marcus Davis", "risk": "42 days in Discovery, no EB access, needs to move or disqualify"},
                {"name": "Iron Road Transport ($78K)", "rep": "Tyler Brooks", "risk": "Stalled, no next step, coaching intervention underway"},
            ],
            "forecast_summary": "On track if Midwest Logistics closes this quarter and Summit Freight accelerates. At risk if Midwest slips to Q1.",
        }
