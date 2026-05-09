from typing import List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.evidence import Evidence, Contradiction

class ForensicRanker:
    async def rank_evidence(self, db: AsyncSession) -> List[Dict]:
        ev_result = await db.execute(select(Evidence))
        all_ev = ev_result.scalars().all()
        
        con_result = await db.execute(select(Contradiction))
        all_con = con_result.scalars().all()
        
        con_map = {}
        for con in all_con:
            for ev_id in con.evidence_ids:
                con_map[ev_id] = con_map.get(ev_id, 0) + 1
        
        ranked_list = []
        for ev in all_ev:
            score = 0.0
            
            if ev.entities:
                score += len(ev.entities) * 0.1
                
            con_count = con_map.get(ev.evidence_id, 0)
            score += con_count * 0.5
            
            if ev.file_metadata:
                ocr_conf = ev.file_metadata.get("ocr_confidence", 0.0)
                score += ocr_conf * 0.2
            
            ranked_list.append({
                "evidence_id": ev.evidence_id,
                "score": round(score, 2),
                "contradiction_count": con_count,
                "entity_count": len(ev.entities) if ev.entities else 0,
                "original_filename": ev.file_metadata.get("original_filename", "Unknown")
            })
            
        return sorted(ranked_list, key=lambda x: x["score"], reverse=True)

class CorrelationMapper:
    async def get_correlations(self, db: AsyncSession) -> List[Dict]:
        ev_result = await db.execute(select(Evidence))
        all_ev = ev_result.scalars().all()
        
        entity_map = {}
        for ev in all_ev:
            if ev.entities:
                for ent in ev.entities:
                    val = ent.get("value", "").lower()
                    if val and len(val) > 2:
                        if val not in entity_map:
                            entity_map[val] = []
                        if ev.evidence_id not in entity_map[val]:
                            entity_map[val].append(ev.evidence_id)
        
        correlations = []
        for val, ids in entity_map.items():
            if len(ids) > 1:
                correlations.append({
                    "entity": val,
                    "evidence_ids": ids,
                    "count": len(ids)
                })
                
        return sorted(correlations, key=lambda x: x["count"], reverse=True)
