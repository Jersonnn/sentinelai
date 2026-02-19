from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import AsyncSessionLocal
from app.db.models import AnalysisRecord, WatchlistRecord
from app.models.schemas import AnalysisResponse, WatchlistItem
from datetime import datetime, timedelta
from typing import List, Optional

async def save_analysis(analysis: AnalysisResponse):
    """Save analysis result to database"""
    async with AsyncSessionLocal() as session:
        record = AnalysisRecord(
            entity_name=analysis.company_name,
            entity_type="company",  # Could be extracted from context
            risk_score=analysis.risk_score,
            risk_level=analysis.risk_level.value,
            confidence_score=analysis.confidence_score,
            summary=analysis.summary,
            risk_breakdown=analysis.risk_breakdown.dict(),
            positive_signals=[s.dict() for s in analysis.positive_signals],
            contradictions=[c.dict() for c in analysis.contradictions_detected],
            recommendation=analysis.recommendation,
            citations=[c.dict() for c in analysis.citations]
        )
        session.add(record)
        await session.commit()

async def get_risk_history(entity_name: str, days: int = 90) -> List[dict]:
    """Get historical risk scores for an entity"""
    async with AsyncSessionLocal() as session:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        stmt = select(AnalysisRecord).where(
            AnalysisRecord.entity_name == entity_name,
            AnalysisRecord.created_at >= cutoff_date
        ).order_by(AnalysisRecord.created_at)
        
        result = await session.execute(stmt)
        records = result.scalars().all()
        
        return [
            {
                "date": record.created_at.isoformat(),
                "risk_score": record.risk_score,
                "risk_level": record.risk_level,
                "confidence_score": record.confidence_score
            }
            for record in records
        ]

async def add_to_watchlist(item: WatchlistItem) -> WatchlistItem:
    """Add entity to watchlist"""
    async with AsyncSessionLocal() as session:
        record = WatchlistRecord(
            entity_name=item.entity_name,
            entity_type=item.entity_type.value,
            alert_threshold=item.alert_threshold,
            check_frequency_hours=item.check_frequency_hours
        )
        session.add(record)
        await session.commit()
        return item

async def get_watchlist() -> List[WatchlistItem]:
    """Get all watchlist items"""
    async with AsyncSessionLocal() as session:
        stmt = select(WatchlistRecord)
        result = await session.execute(stmt)
        records = result.scalars().all()
        
        return [
            WatchlistItem(
                entity_name=r.entity_name,
                entity_type=r.entity_type,
                alert_threshold=r.alert_threshold,
                check_frequency_hours=r.check_frequency_hours
            )
            for r in records
        ]

async def remove_from_watchlist(entity_name: str):
    """Remove entity from watchlist"""
    async with AsyncSessionLocal() as session:
        stmt = select(WatchlistRecord).where(WatchlistRecord.entity_name == entity_name)
        result = await session.execute(stmt)
        record = result.scalar_one_or_none()
        
        if record:
            await session.delete(record)
            await session.commit()
