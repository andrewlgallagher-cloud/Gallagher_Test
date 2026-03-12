"""Gong.io integration — call recording, transcripts, and deal intelligence.

Real API docs: https://us-55025.api.gong.io/v2/
Set USE_LIVE_GONG=true with GONG_ACCESS_KEY + GONG_ACCESS_KEY_SECRET to use live API.
"""
import base64
from datetime import datetime, timedelta
import httpx
from ..config import config


class GongTool:
    """Gong API client with RouteIQ demo data."""

    BASE_URL = config.gong_base_url + "/v2"

    def __init__(self):
        self.live = config.use_live_gong and bool(config.gong_access_key)
        if self.live:
            creds = base64.b64encode(
                f"{config.gong_access_key}:{config.gong_access_key_secret}".encode()
            ).decode()
            self.headers = {"Authorization": f"Basic {creds}", "Content-Type": "application/json"}

    def get_calls(self, account_name="", days_back=30, limit=10):
        """Get recent sales calls from Gong."""
        if self.live:
            from_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%dT00:00:00+00:00")
            resp = httpx.get(f"{self.BASE_URL}/calls", headers=self.headers,
                             params={"fromDateTime": from_date, "limit": limit}, timeout=30)
            resp.raise_for_status()
            return resp.json()

        now = datetime.now()
        return {
            "calls": [
                {
                    "id": "gong_call_001",
                    "title": "Summit Freight — Discovery Call",
                    "scheduled": (now - timedelta(days=2)).isoformat(),
                    "duration": 2940,
                    "direction": "OUTBOUND",
                    "system": "Zoom",
                    "parties": [
                        {"name": "Andrew Gallagher", "email": "andrew.gallagher@routeiq.ai", "affiliation": "Internal", "speakingTime": 890},
                        {"name": "Debbie Kowalski", "email": "d.kowalski@summitfreight.com", "affiliation": "External", "speakingTime": 1740},
                        {"name": "Ron Marsh", "email": "r.marsh@summitfreight.com", "affiliation": "External", "speakingTime": 310},
                    ],
                    "account": {"id": "acc_001", "name": "Summit Freight Solutions"},
                    "opportunity": {"id": "opp_001", "name": "Summit Freight — New Logo"},
                    "call_brief": "Discovery with VP Ops and Dispatch Manager. Core pain: Samsara contract up in 90 days, dissatisfied with reporting. Fuel costs 12% above benchmark ($450K). Agreed on demo + CFO Gary next Thursday.",
                    "talk_ratio": {"seller": 30, "prospect": 70},
                    "questions_asked": {"seller": 14, "prospect": 5},
                    "sentiment": "very_positive",
                    "key_topics": ["Samsara dissatisfaction", "fuel costs $450K gap", "driver coaching", "CFO Gary", "January deadline"],
                },
                {
                    "id": "gong_call_002",
                    "title": "Tyler Brooks 1:1 — Deal Coaching Session",
                    "scheduled": (now - timedelta(days=1)).isoformat(),
                    "duration": 1680,
                    "direction": "INTERNAL",
                    "system": "Teams",
                    "parties": [
                        {"name": "Andrew Gallagher", "email": "andrew.gallagher@routeiq.ai", "affiliation": "Internal", "speakingTime": 950},
                        {"name": "Tyler Brooks", "email": "t.brooks@routeiq.ai", "affiliation": "Internal", "speakingTime": 730},
                    ],
                    "account": {"id": "acc_000", "name": "Internal"},
                    "opportunity": None,
                    "call_brief": "Pipeline coaching with Tyler (ramping AE). Summit Freight: CFO not engaged 4 weeks in. Iron Road: price shared before value, no next step. Coached on economic buyer access, discovery discipline.",
                    "talk_ratio": {"seller": 57, "prospect": 43},
                    "questions_asked": {"seller": 9, "prospect": 4},
                    "sentiment": "neutral",
                    "key_topics": ["multi-threading", "economic buyer", "discovery coaching", "pipeline coverage"],
                },
                {
                    "id": "gong_call_003",
                    "title": "Midwest Logistics — Renewal QBR",
                    "scheduled": (now - timedelta(days=5)).isoformat(),
                    "duration": 4320,
                    "direction": "OUTBOUND",
                    "system": "Zoom",
                    "parties": [
                        {"name": "Jennifer Park", "email": "j.park@routeiq.ai", "affiliation": "Internal", "speakingTime": 1600},
                        {"name": "Sharon Breckenridge", "email": "s.breckenridge@midwestlogistics.com", "affiliation": "External", "speakingTime": 2200},
                        {"name": "Dave Kimura", "email": "d.kimura@midwestlogistics.com", "affiliation": "External", "speakingTime": 520},
                    ],
                    "account": {"id": "acc_004", "name": "Midwest Logistics Partners"},
                    "opportunity": {"id": "opp_004", "name": "Midwest Logistics — Renewal + Predictive Maintenance Upsell"},
                    "call_brief": "QBR with CFO and Fleet Director. ROI confirmed: $840K fuel savings + 31% downtime reduction. CFO asked about 3-year pricing. Dave interested in predictive maintenance upsell ($48K). Decision by end of quarter.",
                    "talk_ratio": {"seller": 37, "prospect": 63},
                    "questions_asked": {"seller": 11, "prospect": 8},
                    "sentiment": "very_positive",
                    "key_topics": ["$840K ROI confirmed", "3-year renewal", "predictive maintenance upsell $48K", "Q4 close"],
                },
                {
                    "id": "gong_call_004",
                    "title": "Apex Delivery — Post-Demo Check-In",
                    "scheduled": (now - timedelta(days=8)).isoformat(),
                    "duration": 2100,
                    "direction": "OUTBOUND",
                    "system": "Google Meet",
                    "parties": [
                        {"name": "Sarah Chen", "email": "s.chen@routeiq.ai", "affiliation": "Internal", "speakingTime": 980},
                        {"name": "Mike Tomlinson", "email": "mike@apexdeliverygroup.com", "affiliation": "External", "speakingTime": 1120},
                    ],
                    "account": {"id": "acc_003", "name": "Apex Delivery Group"},
                    "opportunity": {"id": "opp_003", "name": "Apex Delivery — New Logo"},
                    "call_brief": "Strong call. CEO is economic buyer, very positive on AI dispatch. Price sensitivity at $52K. Requesting references. Board meeting in 3 weeks — needs to close before then.",
                    "talk_ratio": {"seller": 47, "prospect": 53},
                    "questions_asked": {"seller": 9, "prospect": 11},
                    "sentiment": "positive",
                    "key_topics": ["AI dispatch enthusiasm", "price sensitivity", "references needed", "board meeting deadline"],
                },
                {
                    "id": "gong_call_005",
                    "title": "Tyler Brooks — Iron Road Transport Discovery",
                    "scheduled": (now - timedelta(days=11)).isoformat(),
                    "duration": 1920,
                    "direction": "OUTBOUND",
                    "system": "Zoom",
                    "parties": [
                        {"name": "Tyler Brooks", "email": "t.brooks@routeiq.ai", "affiliation": "Internal", "speakingTime": 1100},
                        {"name": "Carlos Reyes", "email": "c.reyes@ironroadtransport.com", "affiliation": "External", "speakingTime": 820},
                    ],
                    "account": {"id": "acc_005", "name": "Iron Road Transport"},
                    "opportunity": {"id": "opp_005", "name": "Iron Road — New Logo"},
                    "call_brief": "Tyler's discovery call — coaching flags. Talk ratio 57/43, only 6 questions. Opened with product pitch. Carlos mentioned 'fuel costs out of control' — Tyler didn't follow up. Price shared before value established. No next steps confirmed.",
                    "talk_ratio": {"seller": 57, "prospect": 43},
                    "questions_asked": {"seller": 6, "prospect": 2},
                    "sentiment": "neutral",
                    "key_topics": ["fuel costs (unquantified)", "Home Depot contract win", "no next steps set"],
                },
            ],
            "requestId": "demo-request-id",
            "records": {"totalRecords": 5},
        }

    def get_call_transcript(self, call_id):
        """Get full transcript for a specific call."""
        if self.live:
            resp = httpx.post(f"{self.BASE_URL}/calls/transcript", headers=self.headers,
                              json={"filter": {"callIds": [call_id]}}, timeout=30)
            resp.raise_for_status()
            return resp.json()

        transcripts = {
            "gong_call_001": {
                "callId": call_id,
                "transcript": [
                    {"speakerId": "andrew.gallagher@routeiq.ai", "sentences": [
                        {"start": 0, "end": 15, "text": "Debbie, Ron — really appreciate you making time today. Before we dive in, I want to make sure this conversation is genuinely useful for you. Can you tell me what's actually driving you to look at alternatives to Samsara right now?"},
                    ]},
                    {"speakerId": "d.kowalski@summitfreight.com", "sentences": [
                        {"start": 16, "end": 60, "text": "Honestly, we've been with Samsara two years and the reporting is just garbage. I can see where my trucks are but I can't tell you why my fuel costs are 12% above industry benchmark. I have 85 trucks and I have no idea which routes are costing me money. Contract's up in January and I'm not renewing on autopilot."},
                    ]},
                    {"speakerId": "andrew.gallagher@routeiq.ai", "sentences": [
                        {"start": 61, "end": 80, "text": "12% above benchmark — can you put a number on that? What does fuel cost you annually?"},
                    ]},
                    {"speakerId": "d.kowalski@summitfreight.com", "sentences": [
                        {"start": 81, "end": 110, "text": "Fuel is about $4.2 million a year. So 12% above benchmark is probably $400 to $500K I'm leaving on the table. And that's before driver overtime from inefficient routing."},
                    ]},
                    {"speakerId": "r.marsh@summitfreight.com", "sentences": [
                        {"start": 111, "end": 135, "text": "Driver coaching is also huge. Three accidents in 6 months. Our insurance went up 18%. If we could get ahead of that with data, that alone would pay for a new platform."},
                    ]},
                    {"speakerId": "andrew.gallagher@routeiq.ai", "sentences": [
                        {"start": 136, "end": 165, "text": "Ron, so between the fuel inefficiency — call it $450K — and the insurance impact, you're looking at potentially $600K+ in recoverable cost. Have you built a business case internally, or is this still gut feeling?"},
                    ]},
                    {"speakerId": "d.kowalski@summitfreight.com", "sentences": [
                        {"start": 166, "end": 200, "text": "Gut feeling with back-of-napkin math. Our CFO Gary will want hard numbers. He controls the budget. He's not on this call but he'll be the one approving."},
                    ]},
                    {"speakerId": "andrew.gallagher@routeiq.ai", "sentences": [
                        {"start": 380, "end": 410, "text": "Our AI route optimization delivers an average 18% fuel reduction for fleets your size — that's $750K annually based on what you've shared. For next week, I'd love to do a live demo and bring our CS team to walk through the actual ROI from Heartland Carriers, which is a nearly identical operation. Can we get Gary on that call too?"},
                    ]},
                    {"speakerId": "d.kowalski@summitfreight.com", "sentences": [
                        {"start": 411, "end": 440, "text": "Yes. If you can show Gary real numbers from a real fleet, he'll move fast. He's been burned by vendor promises. Next Thursday works."},
                    ]},
                ],
            },
            "gong_call_005": {
                "callId": call_id,
                "transcript": [
                    {"speakerId": "t.brooks@routeiq.ai", "sentences": [
                        {"start": 0, "end": 28, "text": "Hi Carlos, I'm Tyler from RouteIQ. We're an AI-powered fleet management platform. I wanted to tell you about what we do because I think it could be a fit for Iron Road. We have route optimization, driver tracking, predictive maintenance, fuel analytics, ELD compliance, dispatch dashboards..."},
                    ]},
                    {"speakerId": "c.reyes@ironroadtransport.com", "sentences": [
                        {"start": 29, "end": 48, "text": "Okay, we just won a big contract with Home Depot. We're adding trucks. Fuel costs are definitely a problem right now."},
                    ]},
                    {"speakerId": "t.brooks@routeiq.ai", "sentences": [
                        {"start": 49, "end": 88, "text": "That's great! RouteIQ would be perfect for that. Our platform handles everything — real-time tracking, AI dispatch, the whole nine yards. Our pricing is really competitive. Do you want to see a demo? I can show you everything we do."},
                    ]},
                    {"speakerId": "c.reyes@ironroadtransport.com", "sentences": [
                        {"start": 89, "end": 108, "text": "Sure, I guess. What does it cost?"},
                    ]},
                    {"speakerId": "t.brooks@routeiq.ai", "sentences": [
                        {"start": 109, "end": 145, "text": "For 68 trucks you'd be looking at around $4,500 a month. We can probably work on pricing. Should I send over some info and we can schedule a demo?"},
                    ]},
                    {"speakerId": "c.reyes@ironroadtransport.com", "sentences": [
                        {"start": 146, "end": 158, "text": "Yeah, send it over."},
                    ]},
                ],
            },
        }

        return {"callTranscripts": [transcripts.get(call_id, {"callId": call_id, "transcript": []})]}

    def get_call_insights(self, call_id):
        """Get AI-generated insights, action items, and deal signals for a call."""
        if self.live:
            resp = httpx.get(f"{self.BASE_URL}/calls/{call_id}/highlights",
                             headers=self.headers, timeout=30)
            resp.raise_for_status()
            return resp.json()

        insights_db = {
            "gong_call_001": {
                "callId": call_id,
                "highlights": {
                    "key_moments": [
                        {"timestamp": 81, "type": "pain_quantified", "text": "$4.2M fuel spend, 12% above benchmark = ~$450K recoverable. Insurance up 18% from accidents = ~$180K. Total pain: $630K+", "importance": "critical"},
                        {"timestamp": 166, "type": "economic_buyer_identified", "text": "CFO Gary controls the budget — NOT on this call. Critical to engage before proposal.", "importance": "critical"},
                        {"timestamp": 411, "type": "next_step_confirmed", "text": "Demo + Gary invited + Heartland Carriers ROI — Thursday confirmed", "importance": "high"},
                    ],
                    "action_items": [
                        {"owner": "seller", "text": "Build Summit ROI model: 85 trucks, $4.2M fuel — 18% reduction = $756K savings", "due": "2 days", "priority": "critical"},
                        {"owner": "seller", "text": "Get Gary (CFO) on Thursday demo invite — ask Debbie for intro today", "due": "today", "priority": "critical"},
                        {"owner": "seller", "text": "Prepare Heartland Carriers case study for comparable fleet-size ROI proof", "due": "3 days", "priority": "high"},
                    ],
                    "deal_signals": {
                        "budget_mentioned": True,
                        "timeline": "January — Samsara contract renewal deadline",
                        "decision_makers_mentioned": ["Debbie Kowalski (Champion)", "Gary (CFO — Economic Buyer, not yet engaged)"],
                        "competitors_mentioned": ["Samsara (incumbent, dissatisfied)"],
                        "risk_factors": ["CFO Gary not engaged", "Samsara retention discount incoming", "Need hard ROI data"],
                        "positive_signals": ["Incumbent dissatisfaction confirmed", "$630K pain quantified", "Hard deadline January", "Champion highly engaged"],
                    },
                    "coaching_tips": [
                        "Excellent talk ratio (30/70) — textbook discovery. You let the pain build naturally.",
                        "14 questions in 49 minutes — outstanding discovery depth.",
                        "Consider getting Gary on a brief intro call BEFORE Thursday — warm him up to the ROI story.",
                    ],
                },
            },
            "gong_call_005": {
                "callId": call_id,
                "highlights": {
                    "key_moments": [
                        {"timestamp": 0, "type": "coaching_flag_critical", "text": "Opening was a product feature dump — lost control of the call immediately, no discovery question", "importance": "critical"},
                        {"timestamp": 29, "type": "missed_pain_signal", "text": "Carlos said 'fuel costs are definitely a problem' — Tyler did not follow up or quantify", "importance": "critical"},
                        {"timestamp": 109, "type": "price_without_value", "text": "Price ($4,500/mo) shared before ANY value established — anchored low without ROI context", "importance": "high"},
                        {"timestamp": 146, "type": "weak_close", "text": "'Send it over' = deal going cold. No next step, no commitment, no follow-up date.", "importance": "high"},
                    ],
                    "action_items": [
                        {"owner": "rep", "text": "Call Carlos today — reopen with 'Congrats on Home Depot — what's the fuel impact of 15 new trucks on your P&L?'", "priority": "critical"},
                        {"owner": "manager", "text": "1:1 coaching: (1) open with a question, (2) quantify pain before product, (3) never price without ROI anchor", "priority": "high"},
                        {"owner": "manager", "text": "Review this recording together in Monday coaching session", "priority": "high"},
                    ],
                    "deal_signals": {
                        "budget_mentioned": False,
                        "timeline_mentioned": False,
                        "risk_factors": ["No next step", "Price anchored without value", "Pain not quantified", "Economic buyer unknown"],
                        "positive_signals": ["Real pain exists (fuel costs)", "Growth trigger (Home Depot contract)", "COO is engaged"],
                    },
                    "coaching_tips": [
                        "TALK RATIO: 57/43 — Tyler talked more than the prospect. Target is <40% for discovery.",
                        "Only 6 questions in 32 minutes. Top reps ask 12-15 in a good discovery.",
                        "Carlos handed Tyler a golden pain signal and Tyler walked right past it.",
                        "Recommend: listen to Sarah Chen's last 3 discovery calls as models.",
                    ],
                },
            },
        }

        return insights_db.get(call_id, {
            "callId": call_id,
            "highlights": {"key_moments": [], "action_items": [], "deal_signals": {}, "coaching_tips": []},
        })

    def get_deal_insights(self, opportunity_id):
        """Get Gong's AI deal intelligence for an opportunity."""
        if self.live:
            resp = httpx.get(f"{self.BASE_URL}/deals/{opportunity_id}",
                             headers=self.headers, timeout=30)
            resp.raise_for_status()
            return resp.json()

        deal_insights = {
            "opp_001": {
                "dealId": "opp_001",
                "dealName": "Summit Freight — New Logo",
                "amount": 95000,
                "stage": "Discovery / Demo Scheduled",
                "closeDate": (datetime.now() + timedelta(days=52)).strftime("%Y-%m-%d"),
                "probability": 55,
                "gong_probability": 62,
                "gong_probability_change": +12,
                "engagement_score": 84,
                "warning_flags": ["CFO Gary not yet engaged", "No proposal sent", "Samsara will discount heavily to retain"],
                "positive_flags": ["$630K pain quantified", "Samsara contract expires January — hard deadline", "Champion opened email 4x, clicked case study"],
                "recommended_actions": ["Get Gary on Thursday demo", "Pre-send ROI teaser to Debbie today", "Prepare Heartland Carriers comparable case study"],
            },
            "opp_004": {
                "dealId": "opp_004",
                "dealName": "Midwest Logistics — Renewal + Predictive Maintenance Upsell",
                "amount": 273000,
                "stage": "Negotiation / Renewal",
                "closeDate": (datetime.now() + timedelta(days=22)).strftime("%Y-%m-%d"),
                "probability": 82,
                "gong_probability": 79,
                "gong_probability_change": +5,
                "engagement_score": 91,
                "warning_flags": ["Contract not sent — 22 days to close date", "3-year ask may be negotiation tactic"],
                "positive_flags": ["$840K ROI confirmed by CFO", "Upsell opportunity: predictive maintenance $48K", "Long tenure, strong relationship"],
                "recommended_actions": ["Send renewal proposal with 3-year option this week", "Include PM module bundle pricing", "Escalate to exec sponsor for relationship call"],
            },
        }

        return deal_insights.get(opportunity_id, {
            "dealId": opportunity_id, "dealName": "Deal not found", "amount": 0, "stage": "Unknown",
        })

    def get_team_performance(self, days_back=30):
        """Get team-level call performance metrics."""
        return {
            "period": f"Last {days_back} days",
            "team_summary": {
                "total_calls": 187,
                "avg_talk_ratio_seller": 41,
                "avg_questions_per_call": 9.2,
                "team_win_rate": 31,
                "avg_deal_size": 78000,
            },
            "reps": [
                {"name": "Sarah Chen", "calls": 52, "avg_talk_ratio": 33, "avg_questions": 13, "win_rate": 44, "pipeline_created": 380000, "avg_deal_size": 95000, "coaching_note": "Top performer. Excellent discovery discipline. Potential mentor/team lead."},
                {"name": "Jennifer Park", "calls": 38, "avg_talk_ratio": 38, "avg_questions": 11, "win_rate": 39, "pipeline_created": 290000, "avg_deal_size": 88000, "coaching_note": "Strong renewal/expansion. Push toward new logo for growth."},
                {"name": "Marcus Davis", "calls": 47, "avg_talk_ratio": 42, "avg_questions": 10, "win_rate": 28, "pipeline_created": 240000, "avg_deal_size": 72000, "coaching_note": "Good activity, needs multi-threading. Rarely reaches economic buyer."},
                {"name": "Tyler Brooks", "calls": 31, "avg_talk_ratio": 55, "avg_questions": 6.5, "win_rate": 15, "pipeline_created": 145000, "avg_deal_size": 58000, "coaching_note": "RAMPING — needs discovery coaching urgently. Talk ratio critical issue. Coachable."},
                {"name": "Rachel Kim (BDR Lead)", "calls": 19, "avg_talk_ratio": 44, "avg_questions": 8, "win_rate": None, "pipeline_created": 520000, "meetings_set": 34, "coaching_note": "Outperforming BDR target by 42%. Meeting quality high — 68% opp conversion."},
            ],
            "benchmark": {
                "top_quartile_talk_ratio": "< 38%",
                "top_quartile_questions": "> 12 per call",
                "team_target_win_rate": "35%",
            },
        }
