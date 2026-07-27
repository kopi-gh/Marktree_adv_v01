from __future__ import annotations

from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.analyzer import analyze_ad_report
from app.llm_client import generate_ai_report
from app.agent_service import run_ppc_advisor_agent


app = FastAPI(
    title="Amazon Ads Search Term Analyzer API",
    version="0.1.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "amazon-ads-analyzer"}


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)) -> dict[str, Any]:
    try:
        content = await file.read()
        result = analyze_ad_report(file.filename or "uploaded_file", content)
        return result
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/generate-report")
async def generate_report(analysis: dict[str, Any]) -> dict[str, Any]:
    try:
        report = generate_ai_report(analysis)
        return {"ai_report": report}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/generate-agent-report")
async def generate_agent_report(analysis: dict[str, Any]) -> dict[str, Any]:
    if not analysis or "summary" not in analysis:
        raise HTTPException(
            status_code=422,
            detail="Invalid input: analysis data with 'summary' field is required.",
        )
    try:
        report = await run_ppc_advisor_agent(analysis)
        return {"agent_report": report}
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc