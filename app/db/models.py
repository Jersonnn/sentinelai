from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Text
from sqlalchemy.sql import func
from app.db.database import Base

class AnalysisRecord(Base):
    __tablename__ = "analysis_records"
    
    id = Column(Integer, primary_key=True, index=True)
    entity_name = Column(String, index=True, nullable=False)
    entity_type = Column(String, nullable=False)
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)
    confidence_score = Column(Float, nullable=False)
    summary = Column(Text)
    risk_breakdown = Column(JSON)
    positive_signals = Column(JSON)
    contradictions = Column(JSON)
    recommendation = Column(Text)
    citations = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

class WatchlistRecord(Base):
    __tablename__ = "watchlist"
    
    id = Column(Integer, primary_key=True, index=True)
    entity_name = Column(String, unique=True, index=True, nullable=False)
    entity_type = Column(String, nullable=False)
    alert_threshold = Column(Float, default=7.0)
    check_frequency_hours = Column(Integer, default=24)
    last_checked = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
