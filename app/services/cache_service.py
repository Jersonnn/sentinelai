import json
import redis.asyncio as redis
from app.core.config import settings
from app.models.schemas import AnalysisResponse
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class CacheService:
    """Redis-based caching service"""
    
    def __init__(self):
        try:
            self.redis_client = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}. Caching disabled.")
            self.redis_client = None
    
    async def get_analysis(self, entity_name: str) -> Optional[AnalysisResponse]:
        """Get cached analysis result"""
        if not self.redis_client:
            return None
        
        try:
            key = f"analysis:{entity_name.lower()}"
            cached = await self.redis_client.get(key)
            
            if cached:
                data = json.loads(cached)
                return AnalysisResponse(**data)
            
            return None
            
        except Exception as e:
            logger.error(f"Cache retrieval failed: {e}")
            return None
    
    async def set_analysis(self, entity_name: str, analysis: AnalysisResponse):
        """Cache analysis result"""
        if not self.redis_client:
            return
        
        try:
            key = f"analysis:{entity_name.lower()}"
            value = analysis.json()
            
            await self.redis_client.setex(
                key,
                settings.CACHE_TTL,
                value
            )
            
        except Exception as e:
            logger.error(f"Cache storage failed: {e}")
    
    async def invalidate(self, entity_name: str):
        """Invalidate cached analysis"""
        if not self.redis_client:
            return
        
        try:
            key = f"analysis:{entity_name.lower()}"
            await self.redis_client.delete(key)
        except Exception as e:
            logger.error(f"Cache invalidation failed: {e}")
