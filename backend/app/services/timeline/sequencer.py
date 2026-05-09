from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.evidence import Evidence, TimelineEvent
from datetime import datetime
import dateutil.parser
import json
import os
from app.core.config import settings

class TimelineEngine:
    async def rebuild_timeline(self, db: AsyncSession):
        # Clear existing timeline
        await db.execute(TimelineEvent.__table__.delete())
        await db.commit()
        
        result = await db.execute(select(Evidence))
        all_evidence = result.scalars().all()
        
        events = []
        
        for ev in all_evidence:
            # 1. Map Evidence ingestion timestamp as an event
            if ev.timestamp:
                events.append(TimelineEvent(
                    evidence_id=ev.evidence_id,
                    timestamp=ev.timestamp,
                    event_description=f"Evidence {ev.source_type} recorded/uploaded.",
                    source="system_ingestion",
                    confidence=1.0
                ))
                
            # 2. Extract LLM entities with "timestamp" type
            if ev.entities:
                for ent in ev.entities:
                    if isinstance(ent, dict) and ent.get("entity_type") == "timestamp":
                        try:
                            dt = dateutil.parser.parse(ent["value"], fuzzy=True)
                            
                            context_ents = [e.get("value") for e in ev.entities if e.get("entity_type") in ["location", "weapon", "injury", "witness_reference"]]
                            context_str = f" Context: {', '.join(context_ents)}" if context_ents else ""
                            
                            events.append(TimelineEvent(
                                evidence_id=ev.evidence_id,
                                timestamp=dt,
                                event_description=f"Extracted chronology: {ent['value']}.{context_str}",
                                source=ent.get("source_model", "llm_extraction"),
                                confidence=ent.get("confidence", 0.8)
                            ))
                        except Exception:
                            pass 
                            
            # 3. Load CCTV Events from Cache if MP4
            if ev.file_type == "mp4" and ev.file_metadata and ev.file_metadata.get("cctv_cache_key"):
                cache_path = os.path.join(settings.CACHE_DIR, f"{ev.file_metadata['cctv_cache_key']}.json")
                if os.path.exists(cache_path):
                    with open(cache_path, "r", encoding="utf-8") as f:
                        cctv_data = json.load(f)
                        for cctv_ev in cctv_data.get("events", []):
                            events.append(TimelineEvent(
                                evidence_id=ev.evidence_id,
                                timestamp=dateutil.parser.parse(cctv_ev["timestamp"]),
                                event_description=cctv_ev["event_description"],
                                source=cctv_ev["source"],
                                confidence=cctv_ev["confidence"]
                            ))
                            
        # Bulk insert
        if events:
            db.add_all(events)
            await db.commit()
