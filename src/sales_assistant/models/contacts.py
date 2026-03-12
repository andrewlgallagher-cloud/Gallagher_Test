from typing import Optional
from pydantic import BaseModel, Field


class Company(BaseModel):
    id: Optional[str] = None
    name: str
    domain: Optional[str] = None
    industry: Optional[str] = None
    employee_count: Optional[int] = None
    annual_revenue: Optional[float] = None
    linkedin_url: Optional[str] = None
    website: Optional[str] = None
    technology_stack: list[str] = Field(default_factory=list)
    funding_stage: Optional[str] = None
    funding_amount: Optional[float] = None
    location: Optional[str] = None
    description: Optional[str] = None


class Contact(BaseModel):
    id: Optional[str] = None
    first_name: str
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    title: Optional[str] = None
    department: Optional[str] = None
    seniority: Optional[str] = None  # "c_suite", "vp", "director", "manager", "individual"
    linkedin_url: Optional[str] = None
    company: Optional[Company] = None
    is_decision_maker: bool = False
    buying_role: Optional[str] = None  # "champion", "economic_buyer", "technical", "gatekeeper"
    engagement_score: int = 0  # 0-100

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
