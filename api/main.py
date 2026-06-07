"""
AI Recruitment Platform — FastAPI Backend
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

import shutil
import asyncio
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agents.orchestrator import RecruitmentOrchestrator
from pipeline.resume_ingestion import extract_resume_text, extract_candidate_metadata
from pipeline.rag_pipeline import RecruitmentRAG

app = FastAPI(
    title="AI Recruitment & Talent Intelligence API",
    description="Multi-Agent Recruitment Platform by Basant Yadav",
    version="1.0.0"
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

UPLOAD_DIR = Path("./uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

rag = RecruitmentRAG()
orchestrator = RecruitmentOrchestrator()


class ScreenRequest(BaseModel):
    job_title: str
    job_description: str
    top_k: int = 5


class SearchRequest(BaseModel):
    query: str
    top_k: int = 10


@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):
    """Upload and index a resume (PDF, DOCX, TXT)."""
    ext = Path(file.filename).suffix.lower()
    if ext not in {".pdf", ".docx", ".doc", ".txt"}:
        raise HTTPException(400, detail=f"Unsupported file type: {ext}")

    dest = UPLOAD_DIR / f"{uuid4().hex}{ext}"
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        text = extract_resume_text(str(dest))
        meta = extract_candidate_metadata(text)
        meta["source_file"] = file.filename
        cid = rag.ingest_resume(text, meta)
        return {"status": "indexed", "candidate_id": cid, "name": meta.get("name"), "skills": meta.get("skills", [])}
    except Exception as e:
        raise HTTPException(500, detail=str(e))


@app.post("/screen")
async def screen_candidates(req: ScreenRequest):
    """Run full multi-agent screening pipeline for a job."""
    try:
        result = await asyncio.to_thread(
            orchestrator.run, req.job_title, req.job_description, req.top_k
        )
        return result
    except Exception as e:
        raise HTTPException(500, detail=str(e))


@app.post("/search")
async def search_candidates(req: SearchRequest):
    """Semantic search across all indexed candidates."""
    results = rag.search(req.query, k=req.top_k)
    return {"query": req.query, "results": results, "total": len(results)}


@app.get("/candidates")
async def list_candidates():
    """List all indexed candidates."""
    return {"candidates": list(rag.candidate_registry.values()), "total": len(rag.candidate_registry)}


@app.delete("/candidates/{candidate_id}")
async def delete_candidate(candidate_id: str):
    """Remove a candidate from the index."""
    if candidate_id not in rag.candidate_registry:
        raise HTTPException(404, detail="Candidate not found")
    del rag.candidate_registry[candidate_id]
    return {"status": "deleted", "candidate_id": candidate_id}


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "project": "AI Recruitment Platform",
        "author": "Basant Yadav",
        "github": "github.com/BasantYadav51/ai-recruitment",
        "indexed_candidates": len(rag.candidate_registry)
    }
