from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ActionItem(BaseModel):
    description: str
    owner: str  # "rep" or "prospect"
    due_date: Optional[datetime] = None
    completed: bool = False
    priority: str = "medium"  # "high", "medium", "low"


class MeetingNote(BaseModel):
    id: Optional[str] = None
    meeting_id: Optional[str] = None
    raw_transcript: Optional[str] = None
    summary: str
    key_topics: list[str] = Field(default_factory=list)
    pain_points: list[str] = Field(default_factory=list)
    budget_signals: list[str] = Field(default_factory=list)
    timeline_signals: list[str] = Field(default_factory=list)
    authority_signals: list[str] = Field(default_factory=list)
    need_signals: list[str] = Field(default_factory=list)
    competitor_mentions: list[str] = Field(default_factory=list)
    objections: list[str] = Field(default_factory=list)
    action_items: list[ActionItem] = Field(default_factory=list)
    sentiment: str = "neutral"  # "positive", "neutral", "negative"
    next_meeting_suggested: bool = False
    deal_advancement_score: int = 0  # 0-100, how much this meeting advanced the deal


class Meeting(BaseModel):
    id: Optional[str] = None
    title: str
    date: datetime
    duration_minutes: int = 60
    attendees: list[str] = Field(default_factory=list)
    deal_id: Optional[str] = None
    company: Optional[str] = None
    meeting_type: str = "discovery"  # "discovery", "demo", "follow_up", "negotiation", "qbr"
    platform: Optional[str] = None  # "zoom", "teams", "google_meet", "gong"
    recording_url: Optional[str] = None
    notes: Optional[MeetingNote] = None
    source: Optional[str] = None  # "gong", "granola", "manual"
