from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import evidence, timeline, contradiction, rag, reasoning, chatbot
from app.core.config import settings

app = FastAPI(title=settings.APP_NAME, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(evidence.router, prefix="/api/evidence", tags=["evidence"])
app.include_router(timeline.router, prefix="/api/timeline", tags=["timeline"])
app.include_router(contradiction.router, prefix="/api/contradiction", tags=["contradiction"])
app.include_router(rag.router, prefix="/api/rag", tags=["rag"])
app.include_router(reasoning.router, prefix="/api/reasoning", tags=["reasoning"])
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["chatbot"])

@app.get("/health")
async def health():
    return {"status": "ok", "system": settings.APP_NAME}
