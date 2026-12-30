"""FastAPI backend for the Humanitarian Needs Assessment & Aid Allocation workflow."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.agent_graph import run_revised_pipeline
from src.data_loader import _validate_and_clean_df, load_validated_synthetic_datasets
from src.db import clear_citizen_requests, fetch_all_citizen_requests, insert_citizen_requests
from src.individual_needs_agent import assess_individual_request
from src.models import IndividualNeedRecord, RevisedPipelineOutput
from src.rag_engine import HumanitarianRAGEngine
from src.regional_aggregation_agent import aggregate_regional_needs
from src.voice_input import transcribe_audio_bytes

app = FastAPI(
    title="Humanitarian Needs Assessment & Aid Allocation API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_rag_engine: Optional[HumanitarianRAGEngine] = None


def get_rag_engine() -> HumanitarianRAGEngine:
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = HumanitarianRAGEngine()
    return _rag_engine


class TextNeedRequest(BaseModel):
    text: str = Field(..., min_length=5, description="Natural-language household disaster request.")
    request_id: str = Field(default="REQ-API-001", min_length=1)
    use_ollama: bool = Field(default=True)


class WorkflowRunRequest(BaseModel):
    new_household_requests: List[Dict[str, Any]] = Field(default_factory=list)
    states_filter: Optional[List[str]] = None
    top_n_regions: int = Field(default=8, ge=1, le=50)
    equity_weight: float = Field(default=0.35, ge=0.0, le=1.0)
    llm_provider: str = Field(default="groq")
    use_synthetic: bool = Field(default=True)


_USER_SUBMITTED_REQUESTS: List[Dict[str, Any]] = []


@app.get("/health")
def health_check() -> Dict[str, Any]:
    """Health-check endpoint."""
    rag = get_rag_engine()
    return {
        "status": "ok",
        "rag_index_ready": rag.is_index_ready(),
    }


@app.get("/api/v1/organizations")
def list_organizations() -> List[Dict[str, Any]]:
    """Return all relief provider organizations (NGO, Govt, Charity, Private) and their available supplies."""
    datasets, _ = load_validated_synthetic_datasets()
    orgs_df = datasets["organization_resources"]
    return orgs_df.to_dict(orient="records")


@app.get("/api/v1/logistics")
def list_logistics() -> List[Dict[str, Any]]:
    """Return available transport vehicles and logistics capacities by distribution centre."""
    datasets, _ = load_validated_synthetic_datasets()
    trans_df = datasets["transport_logistics"]
    return trans_df[trans_df["availability_status"] == "Available"].to_dict(orient="records")


@app.post("/api/v1/needs/text", response_model=IndividualNeedRecord)
def submit_text_need(payload: TextNeedRequest) -> IndividualNeedRecord:
    """Submit an individual household need in natural-language text."""
    try:
        return assess_individual_request(
            text=payload.text,
            request_id=payload.request_id,
            use_ollama=payload.use_ollama,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/v1/needs/audio", response_model=IndividualNeedRecord)
async def submit_audio_need(
    file: UploadFile = File(...),
    request_id: str = "REQ-AUDIO-001",
    use_ollama: bool = True,
) -> IndividualNeedRecord:
    """Submit an individual household need via audio (.wav, .mp3, .m4a), transcribe locally, and assess."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Audio filename is required.")
    ext = "." + file.filename.split(".")[-1].lower()
    if ext not in {".wav", ".mp3", ".m4a", ".ogg"}:
        raise HTTPException(status_code=400, detail="Unsupported audio format. Use .wav, .mp3, .m4a, or .ogg.")

    audio_bytes = await file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Uploaded audio file is empty.")

    transcript, warn = transcribe_audio_bytes(audio_bytes, suffix=ext)
    if not transcript:
        raise HTTPException(
            status_code=422,
            detail=warn or "Could not transcribe audio locally.",
        )

    try:
        return assess_individual_request(
            text=transcript,
            request_id=request_id,
            use_ollama=use_ollama,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/v1/needs/upload-csv")
async def upload_household_csv(file: UploadFile = File(...)) -> Dict[str, Any]:
    """Upload household CSV data, validate it, and return regional aggregation summary."""
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are supported.")

    raw_bytes = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(raw_bytes), low_memory=False)
        cleaned = _validate_and_clean_df(
            df,
            required_cols=[
                "request_id", "state", "district", "village", "household_size",
                "water_liters_needed", "food_kits_needed", "medical_kits_needed",
                "shelter_kits_needed", "urgency_level", "urgency_score", "request_status",
            ],
            id_col="request_id",
            numeric_cols=[
                "latitude", "longitude", "household_size", "vulnerable_members",
                "water_liters_needed", "food_kits_needed", "medical_kits_needed",
                "shelter_kits_needed", "urgency_score",
            ],
            non_negative_cols=[
                "household_size", "vulnerable_members", "water_liters_needed",
                "food_kits_needed", "medical_kits_needed", "shelter_kits_needed",
            ],
            dataset_name=file.filename,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV: {exc}") from exc

    reg_df = aggregate_regional_needs(cleaned)
    return {
        "filename": file.filename,
        "requests_count": len(cleaned),
        "regions_count": len(reg_df),
        "regional_summary": reg_df.to_dict(orient="records"),
    }


@app.delete("/api/v1/needs/reset")
def reset_submitted_needs() -> Dict[str, str]:
    """Clear persisted citizen household requests from the database."""
    clear_citizen_requests()
    return {"status": "cleared"}


@app.post("/api/v1/workflow/run", response_model=RevisedPipelineOutput)
def run_workflow(payload: WorkflowRunRequest) -> RevisedPipelineOutput:
    """Run the complete 5-node LangGraph workflow and return priorities, allocations, and explanations."""
    try:
        datasets, _ = load_validated_synthetic_datasets()
        if payload.new_household_requests:
            insert_citizen_requests(payload.new_household_requests)

        if not payload.use_synthetic:
            stored_rows = fetch_all_citizen_requests()
            if stored_rows:
                datasets["individual_needs"] = pd.DataFrame(stored_rows)
            else:
                datasets["individual_needs"] = datasets["individual_needs"].iloc[0:0].copy()
            requests_to_run = []
        else:
            requests_to_run = payload.new_household_requests

        rag = get_rag_engine()
        if rag.is_index_ready() and rag._index is None:
            rag.load_index()

        return run_revised_pipeline(
            synthetic_datasets=datasets,
            rag_engine=rag,
            new_household_requests=requests_to_run,
            states_filter=payload.states_filter,
            top_n_regions=payload.top_n_regions,
            equity_weight=payload.equity_weight,
            llm_provider=payload.llm_provider,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Workflow execution error: {exc}") from exc


# --- Serve built React + Vite frontend in production (Render) ---
_FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if _FRONTEND_DIST.exists():
    _ASSETS_DIR = _FRONTEND_DIST / "assets"
    if _ASSETS_DIR.exists():
        app.mount("/assets", StaticFiles(directory=str(_ASSETS_DIR)), name="assets")

    @app.get("/")
    def serve_spa() -> FileResponse:
        return FileResponse(str(_FRONTEND_DIST / "index.html"))
