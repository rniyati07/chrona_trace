from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.intelligence.assistant import InvestigativeAssistant
from pydantic import BaseModel

router = APIRouter()
assistant = InvestigativeAssistant()

class QueryRequest(BaseModel):
    query: str

@router.post("/query")
async def query_assistant(request: QueryRequest, db: AsyncSession = Depends(get_db)):
    if not request.query:
        raise HTTPException(400, "Query cannot be empty")
    
    response = await assistant.get_response(request.query, db)
    return response
