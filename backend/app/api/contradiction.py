from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import get_db
from app.models.evidence import Contradiction
from app.services.intelligence.contradiction_engine import ContradictionEngine
from app.services.intelligence.memory import InvestigationMemory

router = APIRouter()
engine = ContradictionEngine()
memory = InvestigationMemory()

@router.get("/")
async def get_contradictions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Contradiction).order_by(Contradiction.priority_score.desc()))
    return result.scalars().all()

@router.post("/analyze")
async def analyze_contradictions(db: AsyncSession = Depends(get_db)):
    contradictions = await engine.analyze_inconsistencies(db)
    
    # Index into RAG memory
    for c in contradictions:
        memory.add_contradiction(
            contradiction_id=f"conf_{c.id}",
            text=c.description,
            metadata={"id": c.id, "type": c.contradiction_type}
        )
        
    return {"status": "success", "count": len(contradictions)}

@router.patch("/{contradiction_id}/status")
async def update_status(contradiction_id: int, status: str, db: AsyncSession = Depends(get_db)):
    contradiction = await db.get(Contradiction, contradiction_id)
    if not contradiction:
        raise HTTPException(404, "Contradiction not found")
    contradiction.resolution_status = status
    await db.commit()
    return contradiction
