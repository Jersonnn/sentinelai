from fastapi import APIRouter, HTTPException
from app.models.schemas import RiskEvolution
from app.db.crud import get_risk_history
from app.services.risk_evolution_service import analyze_risk_evolution

router = APIRouter()

@router.get("/history/{entity_name}", response_model=RiskEvolution)
async def get_entity_history(entity_name: str, days: int = 90):
    """Get risk evolution timeline for an entity"""
    try:
        history = await get_risk_history(entity_name, days)
        
        if not history:
            raise HTTPException(status_code=404, detail="No history found for this entity")
        
        evolution = await analyze_risk_evolution(entity_name, history)
        return evolution
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
