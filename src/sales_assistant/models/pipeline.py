from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from .deals import Deal, DealStage


class PipelineMetrics(BaseModel):
    total_value: float
    weighted_value: float  # value * probability
    deal_count: int
    avg_deal_size: float
    avg_sales_cycle_days: float
    win_rate: float  # 0.0 - 1.0
    stage_distribution: dict[str, int] = Field(default_factory=dict)
    at_risk_deals: list[str] = Field(default_factory=list)
    stalling_deals: list[str] = Field(default_factory=list)
    hot_deals: list[str] = Field(default_factory=list)


class Pipeline(BaseModel):
    owner: Optional[str] = None
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    deals: list[Deal] = Field(default_factory=list)
    metrics: Optional[PipelineMetrics] = None
    quota: Optional[float] = None
    quota_attainment: Optional[float] = None  # percentage

    def get_deals_by_stage(self, stage: DealStage) -> list[Deal]:
        return [d for d in self.deals if d.stage == stage]

    def get_at_risk_deals(self) -> list[Deal]:
        """Deals that haven't had activity in 14+ days or have low probability."""
        at_risk = []
        for deal in self.deals:
            if deal.stage not in (DealStage.CLOSED_WON, DealStage.CLOSED_LOST):
                if deal.days_in_stage > 21 or deal.probability < 20:
                    at_risk.append(deal)
        return at_risk
