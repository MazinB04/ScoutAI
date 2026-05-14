from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from backend.agent import ResearchAgent
from backend.utils import logger

app = FastAPI(title="ScoutAI Backend", description="API for AI Research Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ResearchRequest(BaseModel):
    query: str
    mode: str = "balanced"

class SourceItem(BaseModel):
    title: str
    url: str
    content: str
    score: float

class EvaluationScores(BaseModel):
    factuality: int
    source_quality: int
    completeness: int

class AgentTrace(BaseModel):
    draft: str
    critiques: List[str]

class ResearchResponse(BaseModel):
    query: str
    sub_queries: List[str]
    sources: List[SourceItem]
    report: str
    scores: EvaluationScores
    trace: AgentTrace

agent = ResearchAgent()

@app.get("/")
def read_root():
    return {"message": "Welcome to ScoutAI Backend"}

@app.post("/api/research", response_model=ResearchResponse)
async def perform_research(request: ResearchRequest):
    try:
        logger.info(f"Received research request for: {request.query}")
        result = await agent.execute_research(request.query, request.mode)
        return result
    except Exception as e:
        logger.error(f"Error during research: {e}")
        raise HTTPException(status_code=500, detail=str(e))
