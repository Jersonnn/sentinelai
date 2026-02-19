from typing import Dict, Any, List
from app.agents.base_agent import BaseAgent
from app.models.schemas import RiskSignal, RiskBreakdown

class RiskCategorizerAgent(BaseAgent):
    """Categorizes evidence into risk categories"""
    
    def __init__(self):
        super().__init__("RiskCategorizer")
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        evidence = context.get("evidence", [])
        
        self.log_execution(f"Categorizing {len(evidence)} evidence items")
        
        risk_breakdown = self._categorize_risks(evidence)
        positive_signals = self._extract_positive_signals(evidence)
        
        return {
            **context,
            "risk_breakdown": risk_breakdown,
            "positive_signals": positive_signals
        }
    
    def _categorize_risks(self, evidence: List[Dict]) -> RiskBreakdown:
        """Categorize evidence into risk types"""
        
        categories = {
            "legal_risk": [],
            "financial_risk": [],
            "governance_risk": [],
            "reputation_risk": [],
            "operational_risk": []
        }
        
        for item in evidence:
            if item.get("signal_type") == "positive":
                continue  # Skip positive signals
            
            risk_type = item.get("risk_type", "operational")
            category_key = f"{risk_type}_risk"
            
            if category_key in categories:
                signal = RiskSignal(
                    description=item.get("description", ""),
                    severity=float(item.get("severity", 5.0)),
                    date=item.get("date"),
                    source=item.get("source_url", ""),
                    category=risk_type
                )
                categories[category_key].append(signal)
        
        return RiskBreakdown(**categories)
    
    def _extract_positive_signals(self, evidence: List[Dict]) -> List[RiskSignal]:
        """Extract positive signals"""
        
        positive = []
        
        for item in evidence:
            if item.get("signal_type") == "positive":
                signal = RiskSignal(
                    description=item.get("description", ""),
                    severity=0.0,  # Positive signals have 0 severity
                    date=item.get("date"),
                    source=item.get("source_url", ""),
                    category=item.get("risk_type", "general")
                )
                positive.append(signal)
        
        return positive
