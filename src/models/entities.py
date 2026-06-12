from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class AlertEvent:
    event_type: str
    severity: str
    message: str
    recommendation: str
    event_time: datetime
    source_module: str


@dataclass(frozen=True)
class IrrigationRecommendation:
    recommended_ml: float
    risk_level: str
    reason: str
    should_irrigate: bool


@dataclass(frozen=True)
class YieldPrediction:
    predicted_yield: float
    confidence_score: float
    risk_level: str
    model_name: str
