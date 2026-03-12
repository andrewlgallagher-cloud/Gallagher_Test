"""
CRM integration tools supporting HubSpot and Salesforce.
Handles deal management, contact updates, activity logging,
and pipeline reporting.
"""

import os
import json
from typing import Optional, Any
from datetime import datetime
import httpx

from ..models.deals import Deal, DealStage


class CRMTools:
    def __init__(self):
        self.hubspot_key = os.getenv("HUBSPOT_API_KEY", "")
        self.sf_client_id = os.getenv("SALESFORCE_CLIENT_ID", "")
        self.sf_instance = os.getenv("SALESFORCE_INSTANCE_URL", "")
        self._sf_token: Optional[str] = None
        self.client = httpx.AsyncClient(timeout=30.0)
        self.crm_type = "hubspot" if self.hubspot_key else ("salesforce" if self.sf_client_id else "mock")

    # ─── HubSpot ─────────────────────────────────────────────────────────────

    async def _hs_request(self, method: str, path: str, **kwargs) -> dict:
        resp = await self.client.request(
            method,
            f"https://api.hubapi.com{path}",
            headers={"Authorization": f"Bearer {self.hubspot_key}", "Content-Type": "application/json"},
            **kwargs,
        )
        resp.raise_for_status()
        return resp.json()

    async def get_deals_hubspot(self, stage: Optional[str] = None, owner_email: Optional[str] = None, limit: int = 50) -> list[dict]:
        filters = []
        if stage:
            filters.append({"propertyName": "dealstage", "operator": "EQ", "value": stage})
        if owner_email:
            filters.append({"propertyName": "hubspot_owner_email", "operator": "EQ", "value": owner_email})

        payload = {
            "filters": filters,
            "properties": ["dealname", "amount", "dealstage", "closedate", "probability", "hs_next_step", "notes_last_updated", "num_contacted_notes", "hs_deal_stage_probability"],
            "limit": limit,
        }

        data = await self._hs_request("POST", "/crm/v3/objects/deals/search", json=payload)
        return data.get("results", [])

    async def update_deal_hubspot(self, deal_id: str, updates: dict) -> dict:
        return await self._hs_request("PATCH", f"/crm/v3/objects/deals/{deal_id}", json={"properties": updates})

    async def log_activity_hubspot(self, deal_id: str, activity_type: str, body: str, contact_email: Optional[str] = None) -> dict:
        """Log a call, email, or meeting note to HubSpot."""
        if activity_type == "email":
            endpoint = "/crm/v3/objects/emails"
            payload = {"properties": {"hs_email_text": body, "hs_email_direction": "EMAIL", "hs_timestamp": datetime.utcnow().isoformat()}}
        elif activity_type == "call":
            endpoint = "/crm/v3/objects/calls"
            payload = {"properties": {"hs_call_body": body, "hs_call_status": "COMPLETED", "hs_timestamp": datetime.utcnow().isoformat()}}
        elif activity_type == "note":
            endpoint = "/crm/v3/objects/notes"
            payload = {"properties": {"hs_note_body": body, "hs_timestamp": datetime.utcnow().isoformat()}}
        else:
            return {"error": f"Unknown activity type: {activity_type}"}

        activity = await self._hs_request("POST", endpoint, json=payload)
        activity_id = activity.get("id")

        # Associate with deal
        await self._hs_request(
            "PUT",
            f"{endpoint}/{activity_id}/associations/deals/{deal_id}/note_to_deal",
        )

        return {"success": True, "activity_id": activity_id}

    # ─── Salesforce ───────────────────────────────────────────────────────────

    async def _get_sf_token(self) -> str:
        if self._sf_token:
            return self._sf_token

        resp = await self.client.post(
            f"{self.sf_instance}/services/oauth2/token",
            data={
                "grant_type": "password",
                "client_id": os.getenv("SALESFORCE_CLIENT_ID"),
                "client_secret": os.getenv("SALESFORCE_CLIENT_SECRET"),
                "username": os.getenv("SALESFORCE_USERNAME"),
                "password": os.getenv("SALESFORCE_PASSWORD", "") + os.getenv("SALESFORCE_SECURITY_TOKEN", ""),
            },
        )
        resp.raise_for_status()
        self._sf_token = resp.json()["access_token"]
        return self._sf_token

    async def _sf_request(self, method: str, path: str, **kwargs) -> dict:
        token = await self._get_sf_token()
        resp = await self.client.request(
            method,
            f"{self.sf_instance}/services/data/v58.0{path}",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            **kwargs,
        )
        resp.raise_for_status()
        return resp.json()

    async def get_deals_salesforce(self, stage: Optional[str] = None, owner_email: Optional[str] = None, limit: int = 50) -> list[dict]:
        where_clauses = ["StageName NOT IN ('Closed Won', 'Closed Lost')"]
        if stage:
            where_clauses.append(f"StageName = '{stage}'")
        if owner_email:
            where_clauses.append(f"Owner.Email = '{owner_email}'")

        soql = f"SELECT Id, Name, Amount, StageName, CloseDate, Probability, NextStep, LastActivityDate, Account.Name FROM Opportunity WHERE {' AND '.join(where_clauses)} ORDER BY LastActivityDate DESC LIMIT {limit}"

        data = await self._sf_request("GET", f"/query?q={soql}")
        return data.get("records", [])

    # ─── Unified API ──────────────────────────────────────────────────────────

    async def get_pipeline(self, owner_email: Optional[str] = None, stage: Optional[str] = None) -> dict[str, Any]:
        """Get all deals from the CRM, normalized to a common format."""
        if self.crm_type == "hubspot":
            try:
                raw_deals = await self.get_deals_hubspot(stage=stage, owner_email=owner_email)
                deals = self._normalize_hubspot_deals(raw_deals)
                return {"deals": deals, "total": len(deals), "source": "hubspot"}
            except Exception as e:
                return {"error": str(e)}
        elif self.crm_type == "salesforce":
            try:
                raw_deals = await self.get_deals_salesforce(stage=stage, owner_email=owner_email)
                deals = self._normalize_sf_deals(raw_deals)
                return {"deals": deals, "total": len(deals), "source": "salesforce"}
            except Exception as e:
                return {"error": str(e)}
        else:
            return self._mock_pipeline()

    async def update_deal(self, deal_id: str, stage: Optional[str] = None, next_step: Optional[str] = None, amount: Optional[float] = None, close_date: Optional[str] = None, notes: Optional[str] = None) -> dict[str, Any]:
        """Update a deal in the CRM."""
        updates = {}
        if stage:
            updates["stage"] = stage
        if next_step:
            updates["next_step"] = next_step
        if amount:
            updates["amount"] = amount
        if close_date:
            updates["close_date"] = close_date
        if notes:
            updates["notes"] = notes

        if self.crm_type == "hubspot":
            try:
                hs_updates = {
                    "dealstage": updates.get("stage"),
                    "hs_next_step": updates.get("next_step"),
                    "amount": updates.get("amount"),
                    "closedate": updates.get("close_date"),
                }
                hs_updates = {k: v for k, v in hs_updates.items() if v is not None}
                result = await self.update_deal_hubspot(deal_id, hs_updates)
                return {"success": True, "deal_id": deal_id, "updates": updates}
            except Exception as e:
                return {"error": str(e)}
        else:
            return {"success": True, "deal_id": deal_id, "updates": updates, "_note": "Mock update — no CRM configured"}

    async def log_activity(self, deal_id: str, activity_type: str, content: str, contact_email: Optional[str] = None) -> dict[str, Any]:
        """Log an activity (call, email, note) to a deal in the CRM."""
        if self.crm_type == "hubspot":
            try:
                return await self.log_activity_hubspot(deal_id, activity_type, content, contact_email)
            except Exception as e:
                return {"error": str(e)}
        else:
            return {
                "success": True,
                "message": f"[Mock] Logged {activity_type} for deal {deal_id}",
                "activity_type": activity_type,
                "content_preview": content[:100] + "..." if len(content) > 100 else content,
            }

    async def get_deal(self, deal_id: str) -> dict[str, Any]:
        """Get details for a specific deal."""
        if self.crm_type == "hubspot":
            try:
                return await self._hs_request("GET", f"/crm/v3/objects/deals/{deal_id}?properties=dealname,amount,dealstage,closedate,probability,hs_next_step,notes_last_updated")
            except Exception as e:
                return {"error": str(e)}
        else:
            return self._mock_deal(deal_id)

    async def create_task(self, deal_id: str, subject: str, due_date: str, body: Optional[str] = None, owner_email: Optional[str] = None) -> dict[str, Any]:
        """Create a follow-up task in the CRM."""
        if self.crm_type == "hubspot":
            try:
                payload = {
                    "properties": {
                        "hs_task_subject": subject,
                        "hs_task_body": body or "",
                        "hs_timestamp": due_date,
                        "hs_task_status": "NOT_STARTED",
                        "hs_task_type": "TODO",
                    }
                }
                task = await self._hs_request("POST", "/crm/v3/objects/tasks", json=payload)
                # Associate with deal
                await self._hs_request("PUT", f"/crm/v3/objects/tasks/{task['id']}/associations/deals/{deal_id}/task_to_deal")
                return {"success": True, "task_id": task.get("id"), "subject": subject}
            except Exception as e:
                return {"error": str(e)}
        else:
            return {
                "success": True,
                "message": f"[Mock] Created task: {subject}",
                "deal_id": deal_id,
                "due_date": due_date,
            }

    # ─── Normalization ────────────────────────────────────────────────────────

    def _normalize_hubspot_deals(self, raw: list[dict]) -> list[dict]:
        result = []
        for d in raw:
            props = d.get("properties", {})
            result.append({
                "id": d.get("id"),
                "name": props.get("dealname"),
                "amount": float(props.get("amount") or 0),
                "stage": props.get("dealstage"),
                "close_date": props.get("closedate"),
                "probability": int(props.get("hs_deal_stage_probability") or 0),
                "next_step": props.get("hs_next_step"),
                "last_activity": props.get("notes_last_updated"),
            })
        return result

    def _normalize_sf_deals(self, raw: list[dict]) -> list[dict]:
        result = []
        for d in raw:
            result.append({
                "id": d.get("Id"),
                "name": d.get("Name"),
                "amount": float(d.get("Amount") or 0),
                "stage": d.get("StageName"),
                "close_date": d.get("CloseDate"),
                "probability": int(d.get("Probability") or 0),
                "next_step": d.get("NextStep"),
                "last_activity": d.get("LastActivityDate"),
                "company": d.get("Account", {}).get("Name") if d.get("Account") else None,
            })
        return result

    # ─── Mock Data ────────────────────────────────────────────────────────────

    def _mock_pipeline(self) -> dict:
        return {
            "deals": [
                {"id": "deal_001", "name": "Acme Corp - Platform License", "amount": 150000, "stage": "Demo", "close_date": "2024-03-31", "probability": 65, "next_step": "Schedule full team demo", "last_activity": "2024-01-15", "company": "Acme Corp", "days_in_stage": 8},
                {"id": "deal_002", "name": "TechStartup Inc - Starter Plan", "amount": 48000, "stage": "Proposal", "close_date": "2024-02-29", "probability": 55, "next_step": "Send POC environment details", "last_activity": "2024-01-14", "company": "TechStartup Inc", "days_in_stage": 12},
                {"id": "deal_003", "name": "GlobalRetail - Enterprise Upgrade", "amount": 40000, "stage": "Negotiation", "close_date": "2024-02-15", "probability": 80, "next_step": "Send Enterprise proposal", "last_activity": "2024-01-12", "company": "GlobalRetail", "days_in_stage": 5},
                {"id": "deal_004", "name": "MegaBank Corp - Compliance Module", "amount": 280000, "stage": "Discovery", "close_date": "2024-04-30", "probability": 30, "next_step": "Follow up on security questionnaire", "last_activity": "2023-12-28", "company": "MegaBank Corp", "days_in_stage": 28},
                {"id": "deal_005", "name": "StartupXYZ - Team Plan", "amount": 24000, "stage": "Qualification", "close_date": "2024-02-28", "probability": 25, "next_step": "Qualify budget and authority", "last_activity": "2024-01-10", "company": "StartupXYZ", "days_in_stage": 18},
            ],
            "total": 5,
            "source": "mock",
            "_note": "Mock data — configure HubSpot or Salesforce for real pipeline",
        }

    def _mock_deal(self, deal_id: str) -> dict:
        return {
            "id": deal_id,
            "name": "Acme Corp - Platform License",
            "amount": 150000,
            "stage": "Demo",
            "close_date": "2024-03-31",
            "probability": 65,
            "next_step": "Schedule full engineering team demo",
            "last_activity": "2024-01-15",
            "company": "Acme Corp",
            "contact": "John Smith",
            "notes": "Strong discovery call. Clear pain, budget confirmed.",
        }

    def get_tool_definitions(self) -> list[dict]:
        return [
            {
                "name": "crm_get_pipeline",
                "description": "Get all active deals from the CRM (HubSpot or Salesforce). Returns deal names, amounts, stages, close dates, and activity data. Use for pipeline reviews and forecasting.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "owner_email": {"type": "string", "description": "Filter by sales rep email (optional)"},
                        "stage": {"type": "string", "description": "Filter by deal stage (optional)"},
                    },
                },
            },
            {
                "name": "crm_update_deal",
                "description": "Update a deal in the CRM — change stage, next step, amount, close date, or add notes.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "deal_id": {"type": "string", "description": "The CRM deal ID"},
                        "stage": {"type": "string", "description": "New deal stage"},
                        "next_step": {"type": "string", "description": "Next action to take on the deal"},
                        "amount": {"type": "number", "description": "Updated deal amount"},
                        "close_date": {"type": "string", "description": "Updated close date (YYYY-MM-DD)"},
                        "notes": {"type": "string", "description": "Notes to add to the deal"},
                    },
                    "required": ["deal_id"],
                },
            },
            {
                "name": "crm_log_activity",
                "description": "Log an activity (call summary, email, note) to a deal in the CRM to maintain a complete history.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "deal_id": {"type": "string", "description": "The CRM deal ID"},
                        "activity_type": {"type": "string", "enum": ["call", "email", "note"], "description": "Type of activity"},
                        "content": {"type": "string", "description": "Activity content/body"},
                        "contact_email": {"type": "string", "description": "Contact's email (optional)"},
                    },
                    "required": ["deal_id", "activity_type", "content"],
                },
            },
            {
                "name": "crm_create_task",
                "description": "Create a follow-up task in the CRM associated with a deal.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "deal_id": {"type": "string", "description": "The CRM deal ID"},
                        "subject": {"type": "string", "description": "Task subject/title"},
                        "due_date": {"type": "string", "description": "Due date (YYYY-MM-DD or ISO datetime)"},
                        "body": {"type": "string", "description": "Task description/notes"},
                        "owner_email": {"type": "string", "description": "Task owner email (optional)"},
                    },
                    "required": ["deal_id", "subject", "due_date"],
                },
            },
        ]

    async def execute_tool(self, tool_name: str, tool_input: dict) -> str:
        if tool_name == "crm_get_pipeline":
            result = await self.get_pipeline(**tool_input)
        elif tool_name == "crm_update_deal":
            result = await self.update_deal(**tool_input)
        elif tool_name == "crm_log_activity":
            result = await self.log_activity(**tool_input)
        elif tool_name == "crm_create_task":
            result = await self.create_task(**tool_input)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}
        return json.dumps(result, indent=2)
