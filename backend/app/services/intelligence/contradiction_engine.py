import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.evidence import Evidence, TimelineEvent, Contradiction
from datetime import timedelta

class ContradictionEngine:
    async def analyze_inconsistencies(self, db: AsyncSession):
        # Clean previous detections
        await db.execute(Contradiction.__table__.delete())
        await db.commit()
        
        # 1. Fetch Timeline Data
        result = await db.execute(select(TimelineEvent).order_by(TimelineEvent.timestamp.asc()))
        events = result.scalars().all()
        
        contradictions = []
        
        # 2. Rule: Spatial/Temporal Inconsistency (Impossible Movement)
        # Check for events within 1 hour of each other mentioning same entity but different locations
        for i in range(len(events)):
            for j in range(i + 1, len(events)):
                ev1 = events[i]
                ev2 = events[j]
                
                # Max 1 hour window for distance check
                diff_seconds = abs((ev2.timestamp - ev1.timestamp).total_seconds())
                if diff_seconds > 3600 or diff_seconds == 0:
                    continue
                    
                loc1 = self._extract_location(ev1.event_description)
                loc2 = self._extract_location(ev2.event_description)
                
                if loc1 and loc2 and loc1.lower() != loc2.lower():
                    desc = f"Temporal/Spatial Conflict: Evidence suggests presence at '{loc1}' and '{loc2}' within an impossible timeframe ({int(diff_seconds/60)} mins)."
                    
                    contradictions.append(Contradiction(
                        contradiction_type="spatial",
                        description=desc,
                        evidence_ids=[ev1.evidence_id, ev2.evidence_id],
                        timeline_event_ids=[ev1.id, ev2.id],
                        severity="high",
                        priority_score=0.85,
                        confidence=0.9,
                        resolution_status="open"
                    ))
                    
        # 3. Rule: CCTV vs Witness Statement Mismatch
        for ev in events:
            if "cctv" in ev.source.lower() and "detected" in ev.event_description.lower():
                # Look for witness events at same time
                for w_ev in events:
                    if "witness" in w_ev.event_description.lower() or "extracted" in w_ev.event_description.lower():
                        # Overlap within 5 mins
                        if abs((ev.timestamp - w_ev.timestamp).total_seconds()) < 300:
                            loc_cctv = self._extract_location(ev.event_description)
                            loc_witness = self._extract_location(w_ev.event_description)
                            
                            if loc_cctv and loc_witness and loc_cctv.lower() != loc_witness.lower():
                                contradictions.append(Contradiction(
                                    contradiction_type="statement_mismatch",
                                    description=f"Direct Mismatch: Witness claims activity at '{loc_witness}' while CCTV confirms presence at '{loc_cctv}' simultaneously.",
                                    evidence_ids=[ev.evidence_id, w_ev.evidence_id],
                                    timeline_event_ids=[ev.id, w_ev.id],
                                    severity="critical",
                                    priority_score=0.95,
                                    confidence=0.95,
                                    resolution_status="open"
                                ))

        if contradictions:
            db.add_all(contradictions)
            await db.commit()
            
        return contradictions

    def _extract_location(self, text: str) -> str:
        # Heuristic: look for "Context: [location]" or "at [location]"
        if "Context:" in text:
            parts = text.split("Context:")
            return parts[1].split(",")[0].strip()
            
        # Handle "at [Location Name]" or "near [Location Name]"
        for prep in ["at ", "near ", "in "]:
            if prep in text:
                # Extract up to the end of the sentence or first comma
                loc_part = text.split(prep)[1].split(".")[0].split(",")[0].strip()
                # Clean common prefixes
                for prefix in ["the ", "a ", "an "]:
                    if loc_part.lower().startswith(prefix):
                        loc_part = loc_part[len(prefix):]
                return loc_part
        return None
