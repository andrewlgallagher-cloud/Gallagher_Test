"""Research tools — company intelligence, news, and web search.

Aggregates intel from news feeds, LinkedIn signals, and web search
to help sellers prepare for meetings and stay current on accounts.
"""
from datetime import datetime, timedelta
import httpx
from ..config import config


class ResearchTool:
    """Research and intelligence gathering tools."""

    def get_company_intelligence(self, company_name: str, company_url: str = "") -> dict:
        """Get comprehensive company intelligence: funding, tech stack, hiring, news."""
        return {
            "company": {
                "name": company_name,
                "website": company_url or f"{company_name.lower().replace(' ', '')}.com",
                "description": f"{company_name} is a leading technology company focused on cloud-native infrastructure and developer tooling.",
                "founded": 2012,
                "headquarters": "San Francisco, CA",
                "employees": 850,
                "employee_growth_yoy": 22,
                "annual_revenue": 75000000,
                "funding": {
                    "stage": "Series C",
                    "total_raised": 45000000,
                    "last_round": {"amount": 25000000, "date": "2023-08", "investors": ["Andreessen Horowitz", "Sequoia"]},
                },
                "tech_stack": {
                    "cloud": ["AWS", "GCP"],
                    "containers": ["Kubernetes", "Docker"],
                    "iac": ["Terraform", "Pulumi"],
                    "languages": ["Go", "Python", "TypeScript"],
                    "ci_cd": ["GitHub Actions", "ArgoCD"],
                    "monitoring": ["Datadog", "PagerDuty"],
                },
                "recent_hiring": [
                    {"role": "Senior Platform Engineer", "posted": "3 days ago"},
                    {"role": "DevOps Lead", "posted": "1 week ago"},
                    {"role": "VP Sales", "posted": "2 weeks ago"},
                ],
                "keywords_from_job_posts": ["Kubernetes", "GitOps", "CI/CD automation", "platform engineering"],
            },
            "intent_signals": {
                "score": 87,
                "trending_topics": ["cloud migration", "DevOps automation", "developer productivity"],
                "research_activity": "HIGH — 34% above baseline",
                "competitor_research": ["Harness", "Codefresh"],
            },
        }

    def get_company_news(self, company_name: str, days_back: int = 30) -> dict:
        """Get recent news, press releases, and signal events for a company."""
        now = datetime.now()
        return {
            "company": company_name,
            "news": [
                {
                    "title": f"{company_name} Raises $25M Series C to Accelerate Cloud Infrastructure Platform",
                    "source": "TechCrunch",
                    "date": (now - timedelta(days=5)).strftime("%Y-%m-%d"),
                    "url": "https://techcrunch.com/...",
                    "sentiment": "positive",
                    "relevance": "high",
                    "talking_point": "Congratulate on funding — signals growth mode and budget availability",
                },
                {
                    "title": f"{company_name} Announces Partnership with AWS for Infrastructure Automation",
                    "source": "Business Wire",
                    "date": (now - timedelta(days=12)).strftime("%Y-%m-%d"),
                    "url": "https://businesswire.com/...",
                    "sentiment": "positive",
                    "relevance": "high",
                    "talking_point": "AWS partnership signals cloud-first commitment — great fit for our platform",
                },
                {
                    "title": f"{company_name} Engineering Blog: Our Journey to 100 Microservices",
                    "source": f"{company_name.lower()} Engineering Blog",
                    "date": (now - timedelta(days=18)).strftime("%Y-%m-%d"),
                    "url": "https://engineering.techcorp.com/...",
                    "sentiment": "neutral",
                    "relevance": "very_high",
                    "talking_point": "Blog post about microservices growth — aligns directly with our deployment automation value prop",
                },
                {
                    "title": f"{company_name} Named to Forbes Cloud 100 List",
                    "source": "Forbes",
                    "date": (now - timedelta(days=25)).strftime("%Y-%m-%d"),
                    "url": "https://forbes.com/...",
                    "sentiment": "positive",
                    "relevance": "medium",
                    "talking_point": "Forbes Cloud 100 recognition — use as opener/congratulations",
                },
            ],
            "events": [
                {"type": "conference", "name": "KubeCon NA", "date": (now + timedelta(days=45)).strftime("%Y-%m-%d"), "note": f"{company_name} is presenting a talk on GitOps"},
                {"type": "earnings", "name": "Q3 Board Meeting", "date": (now + timedelta(days=30)).strftime("%Y-%m-%d"), "note": "Key decision window before board"},
            ],
        }

    def get_person_intelligence(self, person_name: str, company: str = "", linkedin_url: str = "") -> dict:
        """Get intelligence on a prospect: career history, content, mutual connections."""
        return {
            "person": {
                "name": person_name,
                "company": company,
                "linkedin": linkedin_url or f"https://linkedin.com/in/{person_name.lower().replace(' ', '')}",
                "bio_summary": f"{person_name} is an experienced engineering leader who has scaled infrastructure teams at high-growth startups.",
                "tenure_at_company": "2 years, 9 months",
                "previous_companies": ["CloudBase Inc. (2018-2021)", "AWS (2015-2018)"],
                "education": "BS Computer Science, Stanford University",
                "skills": ["Kubernetes", "Platform Engineering", "Team Leadership", "Cloud Architecture"],
                "recent_activity": [
                    {"type": "post", "platform": "LinkedIn", "date": (datetime.now() - timedelta(days=4)).strftime("%Y-%m-%d"), "content": "Excited to announce we just crossed 100 microservices in production! The team has done incredible work..."},
                    {"type": "comment", "platform": "LinkedIn", "date": (datetime.now() - timedelta(days=9)).strftime("%Y-%m-%d"), "content": "Great post on GitOps patterns. We've been exploring ArgoCD and the DX improvements are real."},
                ],
                "shared_connections": [
                    {"name": "Marcus Chen", "title": "VP Eng at CloudNative Co.", "connection": "1st"},
                    {"name": "Ravi Patel", "title": "Platform Lead at DevStream", "connection": "1st"},
                ],
                "talking_points": [
                    "Commented on GitOps content — mention our ArgoCD integration",
                    "Post about 100 microservices — tie to deployment complexity we solve",
                    "AWS background — speak to our enterprise-grade reliability",
                    "Mutual connection with Marcus Chen — potential warm intro",
                ],
            }
        }

    def get_competitive_intel(self, competitor: str, your_deal: str = "") -> dict:
        """Get competitive intelligence: strengths, weaknesses, differentiation."""
        competitors = {
            "harness": {
                "name": "Harness",
                "category": "CI/CD & Feature Flags",
                "strengths": ["Strong brand", "Extensive CI/CD coverage", "Feature flags", "Good enterprise support"],
                "weaknesses": ["Complex pricing (gets expensive fast)", "Steep learning curve", "Less flexible than our platform", "Slower deployment speeds on large clusters"],
                "win_rate_against": "61%",
                "common_in_deals": "Often compared when prospect has complex CI/CD needs",
                "battle_card": {
                    "our_advantages": ["3x faster deployments in benchmarks", "Simpler pricing model", "Better Kubernetes-native experience", "Stronger GitOps support"],
                    "trap_questions": [
                        "Ask about their pricing at scale (>20 developers) — Harness gets expensive",
                        "Ask about Kubernetes-native deployments vs. traditional pipeline model",
                        "Reference customers who switched: ask if they have case studies from K8s-native teams",
                    ],
                    "proof_points": ["Cloudify cut deploy time from 90min to 8min vs Harness", "DataPlex saved $180K/yr switching from Harness"],
                },
            },
            "codefresh": {
                "name": "Codefresh",
                "category": "CI/CD for Kubernetes",
                "strengths": ["Kubernetes-native from day one", "Good GitOps (Argo) integration", "Strong open source community"],
                "weaknesses": ["Smaller enterprise support team", "Less multi-cloud support", "Limited analytics/insights"],
                "win_rate_against": "54%",
                "common_in_deals": "Appears in Kubernetes-focused accounts",
                "battle_card": {
                    "our_advantages": ["Better enterprise support SLAs", "Superior multi-cloud support", "Richer deployment analytics", "Stronger security compliance (SOC2, HIPAA)"],
                    "trap_questions": [
                        "Ask about support response times for critical incidents",
                        "Ask about compliance certifications required",
                    ],
                    "proof_points": [],
                },
            },
            "vendor x": {
                "name": "Vendor X",
                "category": "General competitor",
                "strengths": ["Known brand", "Broad platform"],
                "weaknesses": ["Legacy architecture", "Poor Kubernetes support", "Slower innovation"],
                "win_rate_against": "67%",
                "common_in_deals": "Legacy accounts",
                "battle_card": {
                    "our_advantages": ["Modern cloud-native architecture", "Better performance", "Lower TCO"],
                    "trap_questions": ["Ask about their Kubernetes roadmap", "Ask about recent innovation"],
                    "proof_points": [],
                },
            },
        }

        key = competitor.lower()
        for k, v in competitors.items():
            if k in key:
                return v

        return {
            "name": competitor,
            "note": f"No specific battle card for {competitor}. General advice: focus on our unique value props.",
            "general_differentiators": ["Speed", "Simplicity", "Kubernetes-native", "Enterprise support"],
        }

    def web_search(self, query: str) -> dict:
        """Search the web for sales-relevant information."""
        # In production, integrate with Serper, Tavily, or Brave Search API
        return {
            "query": query,
            "results": [
                {
                    "title": f"Search result 1 for: {query}",
                    "url": "https://example.com/result1",
                    "snippet": f"Relevant information about {query}...",
                },
                {
                    "title": f"Search result 2 for: {query}",
                    "url": "https://example.com/result2",
                    "snippet": f"More information about {query}...",
                },
            ],
            "note": "Connect a real search API (Serper, Tavily, Brave) for live results.",
        }
