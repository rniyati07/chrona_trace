from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import get_db
from app.models.evidence import TimelineEvent
from app.services.timeline.sequencer import TimelineEngine

router = APIRouter()
engine = TimelineEngine()

@router.get("/")
async def get_timeline(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TimelineEvent).order_by(TimelineEvent.timestamp.asc()))
    return result.scalars().all()

@router.post("/generate")
async def generate_timeline(background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    await engine.rebuild_timeline(db)
    return {"status": "success", "message": "Timeline generated successfully."}
