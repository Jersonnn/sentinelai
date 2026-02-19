from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.query_expander import QueryExpanderAgent
from app.agents.search_agent import SearchAgent
from app.agents.mock_search_agent import MockSearchAgent
from app.agents.evidence_extractor import EvidenceExtractorAgent
from app.agents.risk_categorizer import RiskCategorizerAgent
from app.agents.risk_scorer import RiskScorerAgent
from app.agents.contradiction_detector import ContradictionDetectorAgent
from app.agents.report_generator import ReportGeneratorAgent
from app.models.schemas import AnalysisResponse
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Check if we should use demo mode
USE_DEMO_MODE = getattr(settings, 'DEMO_MODE', False)

class OrchestratorAgent(BaseAgent):
    """Orchestrates the multi-agent pipeline"""
    
    def __init__(self):
        super().__init__("Orchestrator")
        
        # Initialize all agents
        self.query_expander = QueryExpanderAgent()
        
        # Use mock search agent if demo mode is enabled
        if USE_DEMO_MODE:
            self.search_agent = MockSearchAgent()
            logger.warning("🎭 DEMO MODE ENABLED - Using mock search results")
        else:
            self.search_agent = SearchAgent()
        
        self.evidence_extractor = EvidenceExtractorAgent()
        self.risk_categorizer = RiskCategorizerAgent()
        self.risk_scorer = RiskScorerAgent()
        self.contradiction_detector = ContradictionDetectorAgent()
        self.report_generator = ReportGeneratorAgent()
    
    async def execute(self, context: Dict[str, Any]) -> AnalysisResponse:
        """Execute the full analysis pipeline"""
        
        entity_name = context.get("entity_name")
        self.log_execution(f"Starting analysis pipeline for {entity_name}")
        
        try:
            # Step 1: Query Expansion
            context = await self.query_expander.execute(context)
            
            # Step 2: Live Search
            context = await self.search_agent.execute(context)
            
            # Check if we have results
            if context.get("total_sources", 0) == 0:
                return self._insufficient_data_response(entity_name)
            
            # Step 3: Evidence Extraction
            context = await self.evidence_extractor.execute(context)
            
            # Step 4: Risk Categorization
            context = await self.risk_categorizer.execute(context)
            
            # Step 5: Risk Scoring
            context = await self.risk_scorer.execute(context)
            
            # Step 6: Contradiction Detection
            context = await self.contradiction_detector.execute(context)
            
            # Step 7: Report Generation
            context = await self.report_generator.execute(context)
            
            # Build final response
            response = AnalysisResponse(
                company_name=entity_name,
                risk_score=context.get("risk_score", 0.0),
                risk_level=context.get("risk_level"),
                confidence_score=context.get("confidence_score", 0.0),
                summary=context.get("summary", ""),
                risk_breakdown=context.get("risk_breakdown"),
                positive_signals=context.get("positive_signals", []),
                contradictions_detected=context.get("contradictions_detected", []),
                recommendation=context.get("recommendation", ""),
                citations=context.get("citations", [])
            )
            
            self.log_execution(f"Analysis complete for {entity_name}")
            return response
            
        except Exception as e:
            self.log_error(f"Pipeline failed: {str(e)}")
            raise
    
    def _insufficient_data_response(self, entity_name: str) -> AnalysisResponse:
        """Return response when insufficient data is found"""
        
        from app.models.schemas import RiskBreakdown, RiskLevel
        
        return AnalysisResponse(
            company_name=entity_name,
            risk_score=0.0,
            risk_level=RiskLevel.LOW,
            confidence_score=0.0,
            summary=f"Insufficient evidence found for {entity_name}. Unable to perform comprehensive risk assessment.",
            risk_breakdown=RiskBreakdown(),
            positive_signals=[],
            contradictions_detected=[],
            recommendation="⚠️ INSUFFICIENT EVIDENCE: No significant data found. This could indicate limited public information or a very new entity. Independent verification strongly recommended.",
            citations=[]
        )
