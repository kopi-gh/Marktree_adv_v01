from __future__ import annotations

from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.analyzer import analyze_ad_report
from app.llm_client import generate_ai_report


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