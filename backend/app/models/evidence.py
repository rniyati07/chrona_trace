from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float
from sqlalchemy.orm import declarative_base
import datetime

Base = declarative_base()

class Evidence(Base):
    __tablename__ = "evidence"
    evidence_id = Column(String, primary_key=True, index=True)
    case_id = Column(String, index=True)
    source_type = Column(String)
    file_type = Column(String)
    timestamp = Column(DateTime, nullable=True)
    raw_text = Column(Text, default="")
    file_metadata = Column("metadata", JSON, default={})
    entities = Column(JSON, default=[])
    source_path = Column(String)
    ingestion_status = Column(String, default="uploaded")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class TimelineEvent(Base):
    __tablename__ = "timeline_events"
    id = Column(Integer, primary_key=True)
    evidence_id = Column(String)
    timestamp = Column(DateTime)
    event_description = Column(Text)
    source = Column(String)
    confidence = Column(Float)

class Contradiction(Base):
    __tablename__ = "contradictions"
    id = Column(Integer, primary_key=True)
    contradiction_type = Column(String)
    description = Column(Text)
    evidence_ids = Column(JSON)
    timeline_event_ids = Column(JSON)
    severity = Column(String)   # low, medium, high, critical
    priority_score = Column(Float, default=0.0)
    confidence = Column(Float, default=0.0)
    resolution_status = Column(String, default="open") # open, investigating, resolved, dismissed
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class CachedOutput(Base):
    __tablename__ = "cached_outputs"
    id = Column(Integer, primary_key=True)
    cache_key = Column(String, unique=True, index=True)
    output = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
