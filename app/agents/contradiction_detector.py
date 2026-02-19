from typing import Dict, Any, List
from app.agents.base_agent import BaseAgent
from app.core.config import settings
from app.models.schemas import Contradiction

class ContradictionDetectorAgent(BaseAgent):
    """Detects contradictions between sources using pattern matching"""
    
    def __init__(self):
        super().__init__("ContradictionDetector")
        self.api_key = settings.YOU_API_KEY
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        evidence = context.get("evidence", [])
        
        self.log_execution(f"Detecting contradictions in {len(evidence)} evidence items")
        
        contradictions = await self._detect_contradictions(evidence)
        
        # Reduce confidence if contradictions found
        if contradictions and "confidence_score" in context:
            penalty = min(0.2, len(contradictions) * 0.05)
            context["confidence_score"] = max(0.0, context["confidence_score"] - penalty)
        
        return {
            **context,
            "contradictions_detected": contradictions
        }
    
    async def _detect_contradictions(self, evidence: List[Dict]) -> List[Contradiction]:
        """Detect contradictory claims using simple heuristics"""
        
        if len(evidence) < 2:
            return []
        
        # Simple contradiction detection based on keywords
        # In a production system, you could use the search snippets more intelligently
        contradictions = []
        
        # Look for opposing signals about the same topic
        positive_items = [e for e in evidence if e.get("signal_type") == "positive"]
        negative_items = [e for e in evidence if e.get("signal_type") == "negative"]
        
        # Check for contradictions between positive and negative signals in same category
        for pos in positive_items[:3]:  # Limit to avoid too many comparisons
            for neg in negative_items[:3]:
                if pos.get("risk_type") == neg.get("risk_type"):
                    # Found potential contradiction in same risk category
                    contradictions.append(Contradiction(
                        claim_a=pos.get("description", ""),
                        source_a=pos.get("source_url", "Unknown"),
                        claim_b=neg.get("description", ""),
                        source_b=neg.get("source_url", "Unknown"),
                        explanation=f"Conflicting signals in {pos.get('risk_type', 'unknown')} category"
                    ))
                    
                    if len(contradictions) >= 3:  # Limit to 3 contradictions
                        return contradictions
        
        return contradictions
