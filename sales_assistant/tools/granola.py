"""Granola integration — AI meeting notes and action item capture."""
from datetime import datetime, timedelta
import httpx
from ..config import config


class GranolaTool:
    """Granola API client with RouteIQ demo data."""

    BASE_URL = config.granola_base_url

    def __init__(self):
        self.live = config.use_live_granola and bool(config.granola_api_key)
        self.headers = {"Authorization": f"Bearer {config.granola_api_key}", "Content-Type": "application/json"}

    def get_meetings(self, days_back=14, limit=10):
        """Get recent meetings from Granola."""
        if self.live:
            from_date = (datetime.now() - timedelta(days=days_back)).isoformat()
            resp = httpx.get(f"{self.BASE_URL}/meetings", headers=self.headers,
                             params={"from": from_date, "limit": limit}, timeout=30)
            resp.raise_for_status()
            return resp.json()

        now = datetime.now()
        return {
            "meetings": [
                {"id": "gran_001", "title": "Summit Freight — Discovery Call", "date": (now - timedelta(days=2)).strftime("%Y-%m-%dT10:00:00"), "duration_minutes": 49, "attendees": ["andrew.gallagher@routeiq.ai", "d.kowalski@summitfreight.com", "r.marsh@summitfreight.com"], "platform": "Zoom", "has_notes": True, "has_action_items": True, "opportunity": "Summit Freight — New Logo"},
                {"id": "gran_002", "title": "Tyler Brooks 1:1 — Deal Coaching", "date": (now - timedelta(days=1)).strftime("%Y-%m-%dT09:00:00"), "duration_minutes": 28, "attendees": ["andrew.gallagher@routeiq.ai", "t.brooks@routeiq.ai"], "platform": "Teams", "has_notes": True, "has_action_items": True, "opportunity": None},
                {"id": "gran_003", "title": "Midwest Logistics — Renewal QBR", "date": (now - timedelta(days=5)).strftime("%Y-%m-%dT14:00:00"), "duration_minutes": 72, "attendees": ["j.park@routeiq.ai", "s.breckenridge@midwestlogistics.com", "d.kimura@midwestlogistics.com"], "platform": "Zoom", "has_notes": True, "has_action_items": True, "opportunity": "Midwest Logistics — Renewal + Upsell"},
                {"id": "gran_004", "title": "Apex Delivery — Post-Demo Check-In", "date": (now - timedelta(days=8)).strftime("%Y-%m-%dT15:00:00"), "duration_minutes": 35, "attendees": ["s.chen@routeiq.ai", "mike@apexdeliverygroup.com"], "platform": "Google Meet", "has_notes": True, "has_action_items": True, "opportunity": "Apex Delivery — New Logo"},
                {"id": "gran_005", "title": "Weekly Pipeline Review — Sales Team", "date": (now - timedelta(days=3)).strftime("%Y-%m-%dT09:00:00"), "duration_minutes": 45, "attendees": ["andrew.gallagher@routeiq.ai", "s.chen@routeiq.ai", "j.park@routeiq.ai", "m.davis@routeiq.ai", "t.brooks@routeiq.ai"], "platform": "Teams", "has_notes": True, "has_action_items": True, "opportunity": None},
            ]
        }

    def get_meeting_notes(self, meeting_id):
        """Get full notes, action items, and summary for a meeting."""
        if self.live:
            resp = httpx.get(f"{self.BASE_URL}/meetings/{meeting_id}", headers=self.headers, timeout=30)
            resp.raise_for_status()
            return resp.json()

        notes_db = {
            "gran_001": {
                "id": "gran_001",
                "title": "Summit Freight — Discovery Call",
                "date": (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%dT10:00:00"),
                "duration_minutes": 49,
                "summary": "Exceptional discovery call. Debbie (VP Ops) and Ron (Dispatch Mgr) confirmed deep dissatisfaction with Samsara. Pain quantified: $450K fuel + $180K insurance = $630K recoverable. CFO Gary controls budget — not on call. Hard deadline: January Samsara renewal. Confirmed demo + Gary next Thursday.",
                "notes": """## Attendees
- Debbie Kowalski (VP Operations) — Champion
- Ron Marsh (Dispatch Manager) — Technical Influencer
- Andrew Gallagher (RouteIQ VP Sales)

## Situation
- Fleet: 85 trucks, Chicago-based, regional freight
- Current tech: Samsara (2 years) + McLeod TMS + QuickBooks
- Contract renewal: **January** — hard deadline, evaluating alternatives

## Pain Points (Quantified)
- **Fuel inefficiency**: $4.2M annual fuel spend, 12% above benchmark = **$450-500K overspend**
- **Driver accidents**: 3 incidents in 6 months, insurance up 18% = **~$180K impact**
- **Routing**: No AI routing — dispatch still manual, overtime from inefficiency
- **Reporting**: "Samsara's reporting is garbage" — can see location, can't diagnose cost

## Total Quantified Pain: ~$630K annually

## Budget / Buying Process
- **Economic Buyer**: Gary (CFO) — NOT on call, controls budget approval
- Debbie willing to intro Andrew to Gary
- Decision timeline: **Before January Samsara renewal**

## Next Steps
1. ✅ Andrew: Request intro to Gary (CFO) from Debbie today
2. ✅ Andrew: Send pre-demo ROI teaser for Gary to review beforehand
3. Andrew: Build Summit-specific ROI model (85 trucks, $4.2M fuel, 18% reduction = $756K)
4. Andrew: Book demo + Gary for **Thursday**
5. Andrew: Prepare Heartland Carriers case study (comparable fleet, comparable ROI)""",
                "action_items": [
                    {"id": "ai_001", "owner": "Andrew Gallagher", "text": "Request intro to Gary (CFO) from Debbie Kowalski", "due": datetime.now().strftime("%Y-%m-%d"), "completed": False, "priority": "critical"},
                    {"id": "ai_002", "owner": "Andrew Gallagher", "text": "Send pre-demo ROI teaser email to Debbie (for Gary)", "due": datetime.now().strftime("%Y-%m-%d"), "completed": False, "priority": "critical"},
                    {"id": "ai_003", "owner": "Andrew Gallagher", "text": "Build Summit-specific ROI model: 85 trucks, $4.2M fuel, 18% reduction", "due": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                    {"id": "ai_004", "owner": "Andrew Gallagher", "text": "Schedule demo + Gary for Thursday — confirm with Debbie", "due": datetime.now().strftime("%Y-%m-%d"), "completed": False, "priority": "critical"},
                    {"id": "ai_005", "owner": "Andrew Gallagher", "text": "Prepare Heartland Carriers case study for Thursday demo", "due": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                ],
            },
            "gran_002": {
                "id": "gran_002",
                "title": "Tyler Brooks 1:1 — Deal Coaching",
                "date": (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%dT09:00:00"),
                "duration_minutes": 28,
                "summary": "Coaching session with Tyler (ramping AE, 4 months in). Discussed Summit Freight and Iron Road deals. Key issues: CFO not engaged on Summit after 4 weeks, Iron Road has no next step and price was anchored without ROI context. Tyler is receptive and coachable.",
                "notes": """## Session Focus
Deal review: Summit Freight + Iron Road Transport

## Summit Freight (Tyler's Deal)
- 4 weeks in, CFO Gary still not engaged — RISK
- Debbie (VP Ops) is champion but Tyler hasn't escalated
- No business case built, no ROI model
- **Coaching**: Multi-threading is non-negotiable. Every deal needs economic buyer access by week 3.

## Iron Road Transport (Tyler's Deal)
- Discovery call was problematic — reviewed Gong recording together
- Tyler talked 57% of the time (target: <40%)
- Only 6 questions asked (target: 12-15)
- Missed Carlos's "fuel costs out of control" pain signal entirely
- Price shared before value ($4,500/mo) — now anchored without ROI context
- No next step confirmed — deal will go cold
- **Action**: Tyler to call Carlos TODAY, reopen with Home Depot/fuel cost question

## Coaching Moments Identified
1. Opening: Start with a question, not a product pitch
2. Talk ratio: Practice "ask and shut up" — let silence work
3. Pain quantification: Never move on from a pain signal without quantifying it
4. Economic buyer: Ask "who else needs to be comfortable with this decision?" in every call
5. Pricing: Never share price without establishing ROI context first

## Tyler's Development Plan
- Weekly 1:1 Mondays 9am starting next week
- Listen to Sarah Chen's last 3 discovery calls as models
- Shadow Andrew on Summit Freight Thursday demo

## Tyler's Coachability
- High. He acknowledged every coaching point, didn't get defensive.
- Good attitude, needs reps and deliberate practice.""",
                "action_items": [
                    {"id": "ai_006", "owner": "Tyler Brooks", "text": "Call Carlos Reyes (Iron Road) today — reopen discovery with Home Depot fuel cost question", "due": datetime.now().strftime("%Y-%m-%d"), "completed": False, "priority": "critical"},
                    {"id": "ai_007", "owner": "Tyler Brooks", "text": "Get CFO Gary engaged on Summit Freight deal this week", "due": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"), "completed": False, "priority": "critical"},
                    {"id": "ai_008", "owner": "Andrew Gallagher", "text": "Set up weekly Monday 9am coaching cadence with Tyler", "due": (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d"), "completed": False, "priority": "medium"},
                    {"id": "ai_009", "owner": "Andrew Gallagher", "text": "Share Sarah Chen's top 3 Gong calls with Tyler as discovery models", "due": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"), "completed": False, "priority": "medium"},
                    {"id": "ai_010", "owner": "Tyler Brooks", "text": "Shadow Andrew on Summit Freight Thursday demo", "due": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                ],
            },
            "gran_003": {
                "id": "gran_003",
                "title": "Midwest Logistics — Renewal QBR",
                "date": (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%dT14:00:00"),
                "duration_minutes": 72,
                "summary": "Outstanding QBR. CFO confirmed $840K in fuel savings and 31% downtime reduction. Very positive relationship. CFO asked about 3-year pricing — strong renewal signal. Dave (Fleet Director) wants predictive maintenance module ($48K upsell). Decision by end of quarter.",
                "notes": """## ROI Delivered (Confirmed by CFO)
- Fuel savings: **$840K annually** (22% reduction on $3.8M spend)
- Unplanned downtime: **31% reduction** = $290K in maintenance cost avoidance
- Driver safety scores: Up 28% since RouteIQ driver coaching module
- Total ROI delivered: **~$1.13M annually** on $225K ARR investment = **5x ROI**

## Renewal Discussion
- Sharon (CFO) asked about 3-year pricing options
- Current ARR: $225K — renewal at same rate or multi-year structure
- Dave (Fleet Director) enthusiastic about predictive maintenance module
- PM module pricing: $48K ARR additional

## Upsell Opportunity
- Predictive maintenance: Dave said "this would save us another $200K in unplanned repairs"
- Bundle: 3-year renewal + PM module = $273K ARR
- Decision timeline: **End of this quarter**

## Next Steps
1. Jennifer: Send renewal proposal with 3-year option + PM module bundle by Friday
2. Jennifer: Offer 5% multi-year discount on 3-year deal
3. Andrew: Executive sponsor call to Sharon this week (CEO-to-CFO relationship)
4. Jennifer: Arrange PM module demo for Dave's team""",
                "action_items": [
                    {"id": "ai_011", "owner": "Jennifer Park", "text": "Send renewal proposal with 3-year option + PM module bundle pricing by Friday", "due": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"), "completed": False, "priority": "critical"},
                    {"id": "ai_012", "owner": "Andrew Gallagher", "text": "Make executive sponsor call to Sharon Breckenridge (CFO) this week", "due": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                    {"id": "ai_013", "owner": "Jennifer Park", "text": "Schedule predictive maintenance module demo for Dave Kimura's team", "due": (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                ],
            },
            "gran_005": {
                "id": "gran_005",
                "title": "Weekly Pipeline Review — Sales Team",
                "date": (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%dT09:00:00"),
                "duration_minutes": 45,
                "summary": "Full pipeline review. Q4 commit: $398K vs $450K quota. Key risks: Tyler's deals need coaching intervention. Midwest Logistics renewal close this quarter is critical. Sarah Chen pipeline strongest. Rachel Kim BDR outperforming +42%.",
                "notes": """## Pipeline Summary
- Total open pipeline: $1.24M
- Commit this quarter: $398K (88% of $450K quota)
- Best case: $541K
- Gap to quota: $52K

## Deal Reviews
- **Midwest Logistics ($273K)**: COMMIT — 82%. Proposal going out Friday. Must close.
- **Summit Freight ($95K)**: BEST CASE — 55%. Demo Thursday with CFO. High upside.
- **Apex Delivery ($52K)**: BEST CASE — 60%. References being sent. Board meeting catalyst.
- **BlueLine Distribution ($145K)** [Marcus Davis]: PIPELINE — 35%. Champion but no EB access.
- **Iron Road ($78K)** [Tyler Brooks]: PIPELINE — 20%. Stalled. Needs coaching intervention.

## Team Alerts
- Tyler needs urgent coaching — 2 deals at risk of going cold
- Marcus: BlueLine has been in Discovery for 6 weeks, needs push to demo
- Rachel Kim promoted to Sr. BDR — announce next week

## Actions
- Andrew to coach Tyler on Iron Road recovery this week (done)
- Marcus to schedule BlueLine demo by end of week
- Jennifer to send Midwest proposal by Friday""",
                "action_items": [
                    {"id": "ai_014", "owner": "Marcus Davis", "text": "Schedule BlueLine Distribution demo by end of week — 6 weeks in Discovery is too long", "due": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                    {"id": "ai_015", "owner": "Jennifer Park", "text": "Send Midwest Logistics renewal proposal by Friday", "due": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"), "completed": False, "priority": "critical"},
                    {"id": "ai_016", "owner": "Andrew Gallagher", "text": "Announce Rachel Kim promotion to Sr. BDR at next all-hands", "due": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"), "completed": False, "priority": "medium"},
                ],
            },
        }

        return notes_db.get(meeting_id, {"id": meeting_id, "title": "Meeting not found", "notes": "", "action_items": []})

    def create_meeting_notes(self, title, date, attendees, notes, action_items=None):
        """Create meeting notes in Granola."""
        if self.live:
            payload = {"title": title, "date": date, "attendees": attendees, "notes": notes, "action_items": action_items or []}
            resp = httpx.post(f"{self.BASE_URL}/meetings", headers=self.headers, json=payload, timeout=30)
            resp.raise_for_status()
            return resp.json()

        return {
            "id": f"gran_{hash(title) % 9999:04d}",
            "title": title,
            "status": "created",
            "message": f"Meeting notes created for '{title}'",
        }

    def get_pending_action_items(self, owner_email=""):
        """Get all open action items across recent meetings."""
        if self.live:
            resp = httpx.get(f"{self.BASE_URL}/action_items", headers=self.headers,
                             params={"owner": owner_email, "completed": False}, timeout=30)
            resp.raise_for_status()
            return resp.json()

        return {
            "action_items": [
                {"id": "ai_001", "meeting": "Summit Freight Discovery", "owner": "Andrew Gallagher", "text": "Request intro to Gary (CFO) from Debbie Kowalski", "due": datetime.now().strftime("%Y-%m-%d"), "completed": False, "priority": "critical"},
                {"id": "ai_002", "meeting": "Summit Freight Discovery", "owner": "Andrew Gallagher", "text": "Send pre-demo ROI teaser email to Debbie for Gary", "due": datetime.now().strftime("%Y-%m-%d"), "completed": False, "priority": "critical"},
                {"id": "ai_003", "meeting": "Summit Freight Discovery", "owner": "Andrew Gallagher", "text": "Build Summit ROI model: 85 trucks, $4.2M fuel, 18% reduction = $756K", "due": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
                {"id": "ai_008", "meeting": "Tyler Brooks 1:1", "owner": "Andrew Gallagher", "text": "Set up weekly Monday 9am coaching cadence with Tyler", "due": (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d"), "completed": False, "priority": "medium"},
                {"id": "ai_009", "meeting": "Tyler Brooks 1:1", "owner": "Andrew Gallagher", "text": "Share Sarah Chen's top 3 Gong calls with Tyler as discovery models", "due": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"), "completed": False, "priority": "medium"},
                {"id": "ai_012", "meeting": "Midwest Logistics QBR", "owner": "Andrew Gallagher", "text": "Executive sponsor call to Sharon Breckenridge (CFO) this week", "due": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"), "completed": False, "priority": "high"},
            ],
            "total": 6,
            "overdue": 0,
            "critical": 2,
        }
