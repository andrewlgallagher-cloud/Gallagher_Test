"""Structured workflow prompts for the sales assistant.

Each workflow is a carefully crafted prompt that directs the assistant to use
specific tools in a meaningful sequence and produce actionable outputs.
"""
from datetime import date


WORKFLOW_CATALOG = {
    "morning_briefing": {
        "name": "Morning Briefing",
        "description": "Daily briefing: pending action items, hot deals, follow-ups needed, and agenda",
        "emoji": "☀️",
    },
    "deal_review": {
        "name": "Deal Review",
        "description": "Comprehensive MEDDIC deal review with risk assessment and next steps",
        "emoji": "🔍",
    },
    "post_call_recap": {
        "name": "Post-Call Recap",
        "description": "Auto-generate meeting recap, CRM update, and follow-up email after a call",
        "emoji": "📞",
    },
    "meeting_prep": {
        "name": "Meeting Prep",
        "description": "Full meeting preparation: research, talking points, discovery questions",
        "emoji": "📋",
    },
    "follow_up_email": {
        "name": "Follow-Up Email",
        "description": "Draft a personalized follow-up email for a specific contact/deal",
        "emoji": "✉️",
    },
    "pipeline_review": {
        "name": "Pipeline Review",
        "description": "Full pipeline analysis with forecast, risk flags, and prioritized actions",
        "emoji": "📊",
    },
    "prospect_research": {
        "name": "Prospect Research",
        "description": "Deep research on a company and contact for outreach preparation",
        "emoji": "🔎",
    },
    "competitive_analysis": {
        "name": "Competitive Analysis",
        "description": "Battle card and win strategy for a competitor in a specific deal",
        "emoji": "⚔️",
    },
    "sequence_enrollment": {
        "name": "Sequence Enrollment",
        "description": "Find and enroll prospects in the right Apollo sequence",
        "emoji": "📧",
    },
    "renewal_prep": {
        "name": "Renewal Preparation",
        "description": "Prepare for a renewal conversation: usage, health, upsell opportunities",
        "emoji": "🔄",
    },
}


def get_workflow_prompt(workflow_name: str, **kwargs) -> str:
    """Get the prompt for a named workflow with optional parameters."""
    today = date.today().isoformat()

    prompts = {

        "morning_briefing": f"""
Good morning! Please run my morning sales briefing for today ({today}).

Do the following in sequence:
1. **Pending Action Items**: Check Granola for all my open action items from recent meetings
2. **Hot Deals Check**: Pull my CRM pipeline and identify deals requiring immediate attention today
3. **Call Activity**: Check Gong for any new call insights from the past 3 days
4. **Email Engagement**: Check email stats for contacts who've been opening/clicking
5. **At-Risk Deals**: Flag any deals with no activity in 7+ days or approaching close dates

Then give me:
- A prioritized **To-Do List** for today (max 7 items)
- **Top 3 deals** I should focus on this week and why
- Any **risks or surprises** I should know about

Be concise and actionable. I have 5 minutes to read this.
""",

        "deal_review": f"""
Please conduct a comprehensive deal review for the deal: **{kwargs.get('deal_name', 'my pipeline')}**
{f"(Opportunity ID: {kwargs.get('opportunity_id', '')})" if kwargs.get('opportunity_id') else ""}

Do the following:
1. Pull the deal from CRM and get all current details
2. Get Gong deal insights and recent call data
3. Get Granola meeting notes for relevant meetings
4. Check Apollo for contact engagement signals

Then provide a structured analysis using the **MEDDIC framework**:

**MEDDIC Analysis:**
- **M**etrics: What business metrics/ROI has the prospect confirmed?
- **E**conomic Buyer: Who controls the budget? Have we reached them?
- **D**ecision Criteria: What are their evaluation criteria? Do we know them?
- **D**ecision Process: What's the buying process and approval chain?
- **I**dentify Pain: Is the pain clearly articulated and quantified?
- **C**hampion: Who is our champion? How strong are they?

**Deal Health Assessment:**
- Overall health: Red / Yellow / Green
- Win probability (your assessment vs. Gong's)
- Top 3 risks
- Top 3 positive signals

**Recommended Next Steps** (prioritized, with specific actions and dates):

**Suggested Follow-Up Email**: Draft a brief check-in email to the champion.
""",

        "post_call_recap": f"""
I just finished a sales call. Please help me with post-call automation.

Call details:
- Account: {kwargs.get('account_name', 'please retrieve from Gong')}
- Contact: {kwargs.get('contact_name', 'see call participants')}
{f"- Call ID: {kwargs.get('call_id', '')}" if kwargs.get('call_id') else ""}

Please:
1. Get the most recent call from Gong {f"for {kwargs.get('account_name', '')}" if kwargs.get('account_name') else ""}
2. Retrieve call insights and action items from Gong
3. Pull any existing meeting notes from Granola

Then automatically:

**1. Generate Meeting Recap**
Create a professional meeting recap with:
- 3-5 bullet summary of key discussion points
- Pain points / challenges identified
- Positive buying signals
- Open questions / next steps agreed

**2. Update CRM**
- Log the call activity in the CRM
- Update the opportunity stage if appropriate
- Update "Next Step" field with agreed actions

**3. Draft Follow-Up Email**
Write a complete follow-up email to the primary contact that:
- Thanks them for their time (1 sentence)
- Recaps the 3 key points discussed
- Lists the agreed next steps with dates and owners
- Has a single clear CTA for the next meeting/action
- Is under 200 words

**4. Action Item Summary**
List all action items with owner and due date.

Format clearly so I can quickly review and approve before sending.
""",

        "meeting_prep": f"""
I have an upcoming meeting and need to be fully prepared.

Meeting details:
- Account: {kwargs.get('account_name', 'please ask me')}
- Contact(s): {kwargs.get('contact_names', 'please ask me')}
- Meeting type: {kwargs.get('meeting_type', 'discovery')}
- Meeting date: {kwargs.get('meeting_date', 'soon')}
{f"- Additional context: {kwargs.get('context', '')}" if kwargs.get('context') else ""}

Please prepare a comprehensive meeting brief:

1. **Company Research**
   - Research the company and get recent news
   - Pull any existing account/opportunity data from CRM
   - Review any previous calls from Gong
   - Get meeting notes from Granola if we've met before

2. **Contact Intelligence**
   - Research each contact's background, LinkedIn activity, talking points
   - Check Apollo for any recent activity/signals

3. **Preparation Brief** (format as a 1-page brief):
   - **Company Snapshot**: Key facts, recent news, relevant signals
   - **Contact Profiles**: Background and personalized hooks for each attendee
   - **Previous Interaction Summary**: What we've discussed, where we are
   - **Recommended Opening**: How to start the meeting
   - **Top 5 Discovery Questions**: Tailored to their industry/stage
   - **Value Props to Lead With**: 2-3 most relevant to their situation
   - **Potential Objections + Responses**: What they might push back on
   - **Desired Outcome**: What success looks like for this meeting
   - **Specific CTA**: What to ask for at the end

Make this brief scannable — I want to review it in 10 minutes before the call.
""",

        "follow_up_email": f"""
Please draft a personalized follow-up email.

Details:
- Recipient: {kwargs.get('contact_name', 'please specify')} ({kwargs.get('contact_email', 'please specify')})
- Company: {kwargs.get('company_name', 'please specify')}
- Email type: {kwargs.get('email_type', 'follow_up')}
- Context: {kwargs.get('context', 'follow up after recent meeting or outreach')}
- Deal stage: {kwargs.get('deal_stage', '')}
- Key points to include: {kwargs.get('key_points', 'recap, next steps, CTA')}

Please:
1. Get the email template guidelines for this type
2. Research the contact and company for personalization hooks
3. Check recent Gong call insights if this is post-meeting
4. Check email engagement stats to see if they've been engaging

Then draft a complete, ready-to-send email that:
- Has a compelling subject line (give me 3 options)
- Is personalized with a relevant hook (recent news, LinkedIn post, our call)
- Is concise (under 150 words for follow-ups, under 200 for recaps)
- Has a single, clear CTA
- Matches the appropriate tone
- Does NOT use clichéd openers ("I hope this email finds you well...")

Show me the full email, ready to copy-paste and send.
After I approve, I can enroll them in a sequence or send directly.
""",

        "pipeline_review": f"""
Please run a comprehensive pipeline review for today ({today}).

1. Pull the full pipeline from CRM
2. Get Gong's deal insights for each opportunity
3. Check the current forecast vs. quota
4. Identify any Granola action items related to pipeline deals

Then produce a structured pipeline review:

**Forecast Summary**
- Quota, closed won QTD, commit, best case, gap to quota

**Deal-by-Deal Analysis** (for each open deal):
| Deal | Stage | Amount | Close Date | Health | Top Risk | Recommended Action |
Format as a clear table.

**Deals to Prioritize This Week** (top 3 with rationale)

**At-Risk Deals** (deals that might slip or be lost)
- What's the risk
- What action could save them

**Pipeline Gaps**
- Do I have enough pipeline to hit quota?
- Where should I focus prospecting?

**Action Plan for This Week**
Prioritized list of the 5-7 most impactful actions I can take to hit my number.
""",

        "prospect_research": f"""
I need deep research on a prospect for {kwargs.get('purpose', 'outreach and first contact')}.

Target:
- Company: {kwargs.get('company_name', 'please specify')}
- Contact: {kwargs.get('contact_name', 'please specify or find the right contact')}
- Contact Title: {kwargs.get('contact_title', '')}

Please:
1. Search Apollo for the contact and get their full profile
2. Research the company intelligence (tech stack, funding, hiring)
3. Get recent company news and signal events
4. Research the contact's LinkedIn activity
5. Check if we have any existing relationship (CRM, previous calls)
6. Check intent data for relevant topics

Then produce an **Outreach Brief**:

**Company Intelligence**
- What they do, company stage, tech stack, recent news
- Buying signals and intent topics

**Contact Profile**
- Background, career history, personality signals
- Recent LinkedIn activity to reference
- Shared connections or mutual context

**Personalization Hooks** (3-5 specific, relevant reasons to reach out now)

**Recommended Outreach Approach**
- Best channel (email, LinkedIn, cold call)
- Recommended sequence to enroll them in
- Suggested subject line and opening line

**Draft Intro Email or LinkedIn Message**
Write a complete, personalized outreach message ready to send.
""",

        "competitive_analysis": f"""
I need competitive intelligence for a deal where {kwargs.get('competitor', 'a competitor')} is involved.

Deal context:
- Our deal: {kwargs.get('deal_name', 'please check CRM')}
- Competitor: {kwargs.get('competitor', 'please specify')}
- What we know: {kwargs.get('context', 'competitor mentioned on a recent call')}

Please:
1. Get competitive intel and battle card for {kwargs.get('competitor', 'the competitor')}
2. Pull the deal from CRM to understand our current position
3. Review Gong calls for any competitor mentions or objections

Then provide:

**Battle Card Summary**
- Their strengths (be honest)
- Their weaknesses (specific and provable)
- Our key differentiators for this deal

**Win Strategy** for this specific deal
- How to position against them
- 3 "trap questions" to ask that expose their weaknesses
- Proof points and references to use

**Objection Handlers**
- Most likely objections when they're comparing to us
- Responses with evidence

**Champion Coaching**
- How to coach our champion to sell internally against this competitor
- What to say in the next call

**Suggested Email to Champion** re: competitive differentiation
""",

        "sequence_enrollment": f"""
I want to build a prospecting sequence and enroll targets.

Target profile:
- Company type: {kwargs.get('company_type', 'mid-market technology companies')}
- Contact persona: {kwargs.get('persona', 'VP Engineering or CTO')}
- Pain point to address: {kwargs.get('pain_point', 'deployment automation and developer productivity')}
- Additional criteria: {kwargs.get('criteria', '')}

Please:
1. Get available Apollo sequences to find the right one
2. Search Apollo for prospects matching the target profile
3. Check which prospects are in our CRM already (avoid duplicates)
4. Recommend the best sequence for this persona

Then:
- Show me the top 5-10 prospects with their details
- Recommend which sequence to use and why
- Draft personalized first-touch email variations for the top 3 prospects
- Prepare them for enrollment

For each prospect, give me:
- Name, title, company, email
- Their specific pain hook (based on company intel)
- Personalized first-line for their outreach

After I approve, I can enroll them in the sequence.
""",

        "renewal_prep": f"""
I have an upcoming renewal with {kwargs.get('account_name', 'a customer')}.
{f"Opportunity: {kwargs.get('deal_name', '')}" if kwargs.get('deal_name') else ""}

Please prepare me for the renewal conversation:

1. Pull the account and renewal opportunity from CRM
2. Get Gong insights from recent calls with this account
3. Review Granola notes from the last QBR or check-in
4. Research the company for any relevant news or changes

Then produce a **Renewal Preparation Brief**:

**Account Health Summary**
- Contract value, renewal date, current health score
- Support case history (any red flags?)
- Recent engagement and sentiment from calls

**Expansion Opportunities**
- What additional products/modules fit their needs?
- Quantify potential upsell value

**Risk Assessment**
- Churn risk indicators
- Budget/economic buyer changes
- Competitive threats

**Renewal Conversation Strategy**
- How to open the renewal conversation
- Value delivered (ROI they've received)
- How to frame the price increase (if any)
- Upsell pitch and timing

**Negotiation Prep**
- Expected objections and responses
- Walk-away position
- What concessions to offer strategically

**Draft Renewal Proposal Email** to send before the meeting
""",
    }

    prompt = prompts.get(workflow_name)
    if not prompt:
        available = ", ".join(WORKFLOW_CATALOG.keys())
        return f"Unknown workflow '{workflow_name}'. Available workflows: {available}\n\nOr just ask me anything — I'm here to help with any sales task!"

    return prompt.strip()
