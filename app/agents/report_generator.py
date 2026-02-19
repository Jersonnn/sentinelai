from typing import Dict, Any, List
from app.agents.base_agent import BaseAgent
from app.core.config import settings
from app.models.schemas import Citation, AnalysisResponse, RiskLevel
import json

class ReportGeneratorAgent(BaseAgent):
    """Generates final analysis report with recommendations"""
    
    def __init__(self):
        super().__init__("ReportGenerator")
        self.api_key = settings.YOU_API_KEY
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.log_execution("Generating final report")
        
        summary = await self._generate_summary(context)
        recommendation = self._generate_recommendation(context)
        citations = self._compile_citations(context)
        
        return {
            **context,
            "summary": summary,
            "recommendation": recommendation,
            "citations": citations
        }
    
    async def _generate_summary(self, context: Dict[str, Any]) -> str:
        """Generate executive summary based on analysis results"""
        
        entity_name = context.get("entity_name")
        risk_score = context.get("risk_score", 0)
        risk_level = context.get("risk_level", RiskLevel.LOW)
        evidence = context.get("evidence", [])
        positive_signals = context.get("positive_signals", [])
        
        # Count risk indicators by severity
        high_severity = len([e for e in evidence if e.get("severity", 0) >= 7])
        
        # Build summary
        summary_parts = []
        summary_parts.append(f"{entity_name} presents a {risk_level.value} risk profile with an overall score of {risk_score:.1f}/10.")
        
        if high_severity > 0:
            summary_parts.append(f"Analysis identified {high_severity} high-severity risk indicator(s) requiring attention.")
        
        if positive_signals:
            summary_parts.append(f"However, {len(positive_signals)} positive signal(s) were also identified.")
        
        if context.get("contradictions_detected"):
            summary_parts.append(f"Note: {len(context['contradictions_detected'])} contradiction(s) detected in source data.")
        
        return " ".join(summary_parts)
    
    def _generate_recommendation(self, context: Dict[str, Any]) -> str:
        """Generate actionable recommendation"""
        
        risk_score = context.get("risk_score", 0)
        risk_level = context.get("risk_level", RiskLevel.LOW)
        confidence = context.get("confidence_score", 0.5)
        contradictions = context.get("contradictions_detected", [])
        
        if confidence < 0.4:
            return "⚠️ INSUFFICIENT EVIDENCE: Cannot make a reliable recommendation. More research required."
        
        if len(contradictions) > 2:
            return "⚠️ CONFLICTING INFORMATION: Multiple contradictions detected. Independent verification strongly recommended before proceeding."
        
        if risk_score >= 7.5:
            return "🚫 HIGH RISK: Significant concerns identified. Not recommended without thorough independent investigation and risk mitigation strategies."
        elif risk_score >= 5.5:
            return "⚠️ PROCEED WITH CAUTION: Moderate risks detected. Recommend additional due diligence and risk assessment before commitment."
        elif risk_score >= 3.0:
            return "✓ ACCEPTABLE WITH MONITORING: Low-moderate risk profile. Proceed with standard due diligence and ongoing monitoring."
        else:
            return "✓ LOW RISK: No significant red flags identified. Standard due diligence protocols apply."
    
    def _extract_key_findings(self, evidence: List[Dict]) -> str:
        """Extract top findings for summary"""
        
        # Sort by severity
        sorted_evidence = sorted(
            evidence,
            key=lambda x: x.get("severity", 0),
            reverse=True
        )
        
        findings = []
        for item in sorted_evidence[:5]:
            findings.append(f"- {item.get('description', '')} (Severity: {item.get('severity', 0)}/10)")
        
        return "\n".join(findings) if findings else "No significant findings."
    
    def _compile_citations(self, context: Dict[str, Any]) -> List[Citation]:
        """Compile all citations from evidence"""
        
        evidence = context.get("evidence", [])
        citations = []
        seen_urls = set()
        
        for item in evidence:
            url = item.get("source_url", "")
            if url and url not in seen_urls:
                citations.append(Citation(
                    claim=item.get("description", ""),
                    source_title=item.get("source_title", ""),
                    source_url=url,
                    publication_date=item.get("date"),
                    credibility_score=item.get("confidence", 0.5)
                ))
                seen_urls.add(url)
        
        return citations
