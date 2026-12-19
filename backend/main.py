"""FastAPI entry point for the StackMind backend."""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

try:
    from .ai_analyzer import (
        AIAnalyzer,
        AIConfigurationError,
        AIProviderError,
    )
    from .hindsight_connector import HindsightConnector
    from .schemas import ErrorResponse, IncidentAnalysis, IncidentRequest
except ImportError:
    from ai_analyzer import AIAnalyzer, AIConfigurationError, AIProviderError
    from hindsight_connector import HindsightConnector
    from schemas import ErrorResponse, IncidentAnalysis, IncidentRequest

load_dotenv()

app = FastAPI(
    title="StackMind API",
    description="AI-powered incident management backend",
    version="1.0.0",
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:8501,http://127.0.0.1:8501",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

hindsight = HindsightConnector()
analyzer: AIAnalyzer | None = None
HISTORY_FILE = Path(__file__).resolve().parent / "incident_history.json"


def load_local_history(limit: int = 50) -> List[Dict[str, Any]]:
    if not HISTORY_FILE.exists():
        return []
    try:
        records = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        if not isinstance(records, list):
            return []
        return records[:limit]
    except (json.JSONDecodeError, OSError):
        return []


def save_local_history(
    incident: Dict[str, Any],
    analysis: IncidentAnalysis,
) -> None:
    records = load_local_history(limit=100)
    records.insert(
        0,
        {
            "stored_at": datetime.now(timezone.utc).isoformat(),
            "confirmed": False,
            "incident": incident,
            "analysis": analysis.model_dump(mode="json"),
        },
    )
    try:
        HISTORY_FILE.write_text(
            json.dumps(records[:100], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError:
        # History is supplementary; it must not block incident analysis.
        return


@app.exception_handler(ValidationError)
async def validation_exception_handler(
    request: Request, exc: ValidationError
) -> JSONResponse:
    del request
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(detail="Invalid incident data.").model_dump(),
    )


@app.get("/", tags=["System"])
async def root() -> Dict[str, str]:
    return {
        "name": "StackMind API",
        "status": "running",
        "documentation": "/docs",
    }


@app.get("/health", tags=["System"])
async def health() -> Dict[str, Any]:
    return {
        "status": "healthy",
        "groq_configured": bool(os.getenv("GROQ_API_KEY")),
        "hindsight_available": hindsight.is_available(),
    }


@app.post(
    "/analyze",
    response_model=IncidentAnalysis,
    responses={422: {"model": ErrorResponse}},
    tags=["Incidents"],
)
async def analyze_incident(request: IncidentRequest) -> IncidentAnalysis:
    global analyzer

    incident = request.model_dump(exclude_none=True)

    try:
        similar_incidents = hindsight.retrieve_similar_incidents(incident)
    except Exception:
        similar_incidents = []

    try:
        if analyzer is None:
            analyzer = AIAnalyzer()
        analysis = analyzer.analyze(
            incident=incident,
            similar_incidents=similar_incidents,
        )
        save_local_history(incident, analysis)
        return analysis
    except AIConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AIProviderError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="An unexpected incident analysis error occurred.",
        ) from exc


@app.get("/history", tags=["Incidents"])
async def history(limit: int = 50) -> Dict[str, List[Dict[str, Any]]]:
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=422,
            detail="limit must be between 1 and 100.",
        )
    local_records = load_local_history(limit=limit)
    return {"incidents": local_records}
