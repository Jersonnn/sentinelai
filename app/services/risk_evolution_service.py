from typing import List, Dict
from app.models.schemas import RiskEvolution
import statistics

async def analyze_risk_evolution(entity_name: str, history: List[Dict]) -> RiskEvolution:
    """Analyze risk evolution over time"""
    
    if not history:
        return RiskEvolution(
            entity_name=entity_name,
            timeline=[],
            risk_trend="unknown",
            spike_detected=False
        )
    
    # Calculate trend
    risk_scores = [h["risk_score"] for h in history]
    trend = _calculate_trend(risk_scores)
    
    # Detect spikes
    spike_detected, spike_details = _detect_spike(history)
    
    return RiskEvolution(
        entity_name=entity_name,
        timeline=history,
        risk_trend=trend,
        spike_detected=spike_detected,
        spike_details=spike_details
    )

def _calculate_trend(scores: List[float]) -> str:
    """Calculate risk trend direction"""
    
    if len(scores) < 2:
        return "stable"
    
    # Compare first half vs second half
    mid = len(scores) // 2
    first_half_avg = statistics.mean(scores[:mid])
    second_half_avg = statistics.mean(scores[mid:])
    
    diff = second_half_avg - first_half_avg
    
    if diff > 1.0:
        return "increasing"
    elif diff < -1.0:
        return "decreasing"
    else:
        return "stable"

def _detect_spike(history: List[Dict]) -> tuple[bool, str]:
    """Detect sudden risk spikes"""
    
    if len(history) < 2:
        return False, None
    
    scores = [h["risk_score"] for h in history]
    
    # Check for sudden increases
    for i in range(1, len(scores)):
        increase = scores[i] - scores[i-1]
        
        if increase >= 2.0:  # Spike threshold
            date = history[i]["date"]
            return True, f"Risk spike detected on {date}: +{increase:.1f} points"
    
    return False, None
