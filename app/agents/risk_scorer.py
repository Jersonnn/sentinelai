from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.models.schemas import RiskBreakdown, RiskLevel

class RiskScorerAgent(BaseAgent):
    """Calculates weighted risk scores"""
    
    # Risk category weights (must sum to 1.0)
    WEIGHTS = {
        "legal_risk": 0.30,
        "financial_risk": 0.25,
        "reputation_risk": 0.20,
        "governance_risk": 0.15,
        "operational_risk": 0.10
    }
    
    def __init__(self):
        super().__init__("RiskScorer")
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        risk_breakdown = context.get("risk_breakdown")
        evidence = context.get("evidence", [])
        
        self.log_execution("Calculating risk scores")
        
        risk_score, category_scores = self._calculate_risk_score(risk_breakdown)
        risk_level = self._determine_risk_level(risk_score)
        confidence_score = self._calculate_confidence(evidence)
        
        # Convert category_scores keys to match frontend expectations
        breakdown_scores = {
            "legal": category_scores.get("legal_risk", 0.0),
            "financial": category_scores.get("financial_risk", 0.0),
            "reputation": category_scores.get("reputation_risk", 0.0),
            "governance": category_scores.get("governance_risk", 0.0),
            "operational": category_scores.get("operational_risk", 0.0)
        }
        
        return {
            **context,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "confidence_score": confidence_score,
            "risk_breakdown_scores": breakdown_scores
        }
    
    def _calculate_risk_score(self, risk_breakdown: RiskBreakdown) -> tuple[float, Dict[str, float]]:
        """Calculate weighted risk score (0-10) and individual category scores"""
        
        category_scores = {}
        
        for category, weight in self.WEIGHTS.items():
            risks = getattr(risk_breakdown, category, [])
            
            if not risks:
                category_scores[category] = 0.0
            else:
                # Average severity of all risks in category
                avg_severity = sum(r.severity for r in risks) / len(risks)
                category_scores[category] = avg_severity
        
        # Weighted sum
        total_score = sum(
            category_scores[cat] * weight 
            for cat, weight in self.WEIGHTS.items()
        )
        
        return round(min(10.0, max(0.0, total_score)), 2), category_scores
    
    def _determine_risk_level(self, risk_score: float) -> RiskLevel:
        """Map risk score to risk level"""
        
        if risk_score < 3.0:
            return RiskLevel.LOW
        elif risk_score < 5.5:
            return RiskLevel.MODERATE
        elif risk_score < 7.5:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _calculate_confidence(self, evidence: List[Dict]) -> float:
        """Calculate confidence score based on source diversity and quality"""
        
        if not evidence:
            return 0.0
        
        # Factor 1: Number of unique sources
        unique_sources = len(set(e.get("source_url", "") for e in evidence))
        source_diversity = min(1.0, unique_sources / 10.0)
        
        # Factor 2: Average evidence confidence
        avg_confidence = sum(e.get("confidence", 0.5) for e in evidence) / len(evidence)
        
        # Factor 3: Source credibility (based on domain)
        credible_domains = ["sec.gov", "reuters.com", "bloomberg.com", "wsj.com", "ft.com"]
        credible_count = sum(
            1 for e in evidence 
            if any(domain in e.get("source_domain", "") for domain in credible_domains)
        )
        credibility_score = min(1.0, credible_count / 5.0)
        
        # Weighted combination
        confidence = (
            source_diversity * 0.4 +
            avg_confidence * 0.4 +
            credibility_score * 0.2
        )
        
        return round(confidence, 2)
