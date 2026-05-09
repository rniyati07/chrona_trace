from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.intelligence.scenario_engine import ScenarioEngine
from app.services.intelligence.ranker import ForensicRanker, CorrelationMapper

router = APIRouter()
scenario_engine = ScenarioEngine()
ranker = ForensicRanker()
correlator = CorrelationMapper()

@router.get("/scenarios")
async def get_scenarios(db: AsyncSession = Depends(get_db)):
    return await scenario_engine.generate_intelligence(db)

@router.get("/ranking")
async def get_ranking(db: AsyncSession = Depends(get_db)):
    return await ranker.rank_evidence(db)

@router.get("/correlations")
async def get_correlations(db: AsyncSession = Depends(get_db)):
    return await correlator.get_correlations(db)
