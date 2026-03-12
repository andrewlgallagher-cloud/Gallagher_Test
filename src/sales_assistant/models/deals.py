from enum import Enum
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class DealStage(str, Enum):
    PROSPECTING = "prospecting"
    QUALIFICATION = "qualification"
    DISCOVERY = "discovery"
    DEMO = "demo"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"


class Deal(BaseModel):
    id: str
    name: str
    company: str
    contact_name: str
    contact_email: Optional[str] = None
    stage: DealStage
    amount: float = 0.0
    currency: str = "USD"
    probability: int = 0  # 0-100
    close_date: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.now)
    last_activity: Optional[datetime] = None
    next_step: Optional[str] = None
    notes: Optional[str] = None
    owner: Optional[str] = None
    competitors: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    crm_link: Optional[str] = None
    days_in_stage: int = 0
    call_count: int = 0
    email_count: int = 0


class DealReview(BaseModel):
    deal: Deal
    health_score: int  # 0-100
    risk_factors: list[str]
    positive_signals: list[str]
    recommended_actions: list[str]
    suggested_next_step: str
    coaching_notes: str
    momentum: str  # "accelerating", "steady", "stalling", "at_risk"
    estimated_close_probability: int
    analysis_summary: str
