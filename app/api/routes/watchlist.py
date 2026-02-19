from fastapi import APIRouter, HTTPException
from typing import List
from app.models.schemas import WatchlistItem
from app.db.crud import add_to_watchlist, get_watchlist, remove_from_watchlist

router = APIRouter()

@router.post("/watchlist", response_model=WatchlistItem)
async def add_watchlist_item(item: WatchlistItem):
    """Add entity to monitoring watchlist"""
    try:
        result = await add_to_watchlist(item)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/watchlist", response_model=List[WatchlistItem])
async def list_watchlist():
    """Get all monitored entities"""
    try:
        return await get_watchlist()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/watchlist/{entity_name}")
async def remove_watchlist_item(entity_name: str):
    """Remove entity from watchlist"""
    try:
        await remove_from_watchlist(entity_name)
        return {"message": f"{entity_name} removed from watchlist"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
