from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class EntityType(str, Enum):
    COMPANY = "company"
    STARTUP = "startup"
    CRYPTO_PROJECT = "crypto_project"
    AI_TOOL = "ai_tool"

class RiskLevel(str, Enum):
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    CRITICAL = "Critical"

class AnalysisRequest(BaseModel):
    entity_name: str = Field(..., description="Name of the entity to analyze")
    entity_type: EntityType = Field(default=EntityType.COMPANY, description="Type of entity")
    deep_dive: bool = Field(default=False, description="Enable founder background deep dive")
    timeline_days: Optional[int] = Field(default=90, description="Days for risk evolution analysis")

class Citation(BaseModel):
    claim: str
    source_title: str
    source_url: str
    publication_date: Optional[str] = None
    credibility_score: float = Field(default=0.5, ge=0.0, le=1.0)

class RiskSignal(BaseModel):
    description: str
    severity: float = Field(ge=0.0, le=10.0)
    date: Optional[str] = None
    source: str
    category: str

class RiskBreakdown(BaseModel):
    legal_risk: List[RiskSignal] = []
    financial_risk: List[RiskSignal] = []
    governance_risk: List[RiskSignal] = []
    reputation_risk: List[RiskSignal] = []
    operational_risk: List[RiskSignal] = []

class Contradiction(BaseModel):
    claim_a: str
    source_a: str
    claim_b: str
    source_b: str
    explanation: str

class AnalysisResponse(BaseModel):
    company_name: str
    risk_score: float = Field(ge=0.0, le=10.0)
    risk_level: RiskLevel
    confidence_score: float = Field(ge=0.0, le=1.0)
    summary: str
    risk_breakdown: RiskBreakdown
    positive_signals: List[RiskSignal] = []
    contradictions_detected: List[Contradiction] = []
    recommendation: str
    citations: List[Citation]
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)
    
class WatchlistItem(BaseModel):
    entity_name: str
    entity_type: EntityType
    alert_threshold: float = Field(default=7.0, ge=0.0, le=10.0)
    check_frequency_hours: int = Field(default=24, ge=1)

class RiskEvolution(BaseModel):
    entity_name: str
    timeline: List[Dict[str, Any]]
    risk_trend: str  # "increasing", "decreasing", "stable"
    spike_detected: bool
    spike_details: Optional[str] = None
