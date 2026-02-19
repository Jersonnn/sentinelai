from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.schemas import AnalysisRequest, AnalysisResponse
from app.agents.orchestrator import OrchestratorAgent
from app.services.cache_service import CacheService
from app.db.crud import save_analysis
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_entity(
    request: AnalysisRequest,
    background_tasks: BackgroundTasks
):
    """
    Perform comprehensive due diligence analysis on an entity.
    
    Returns structured risk assessment with citations.
    """
    
    try:
        # Check cache first
        cache_service = CacheService()
        cached_result = await cache_service.get_analysis(request.entity_name)
        
        if cached_result:
            logger.info(f"Returning cached analysis for {request.entity_name}")
            return cached_result
        
        # Execute analysis pipeline
        orchestrator = OrchestratorAgent()
        
        context = {
            "entity_name": request.entity_name,
            "entity_type": request.entity_type,
            "deep_dive": request.deep_dive,
            "timeline_days": request.timeline_days
        }
        
        result = await orchestrator.execute(context)
        
        # Cache result
        background_tasks.add_task(cache_service.set_analysis, request.entity_name, result)
        
        # Save to database
        background_tasks.add_task(save_analysis, result)
        
        return result
        
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
