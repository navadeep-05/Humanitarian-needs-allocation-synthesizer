"""Agent 1: Individual Needs Assessment Agent (Ollama local LLM + Pydantic validation)."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import requests
from pydantic import BaseModel, Field

from src.intake import parse_household_text_request
from src.models import IndividualNeedRecord

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")


class _OllamaExtractionSchema(BaseModel):
    """Intermediate schema for LLM extraction before Sphere quantity calculation."""

    state: str = Field(default="Unknown")
    district: str = Field(default="Unknown")
    village: str = Field(default="Unknown")
    household_size: int = Field(default=1, ge=1)
    vulnerable_members: int = Field(default=0, ge=0)
    water: int = Field(default=0, ge=0, le=1)
    food: int = Field(default=0, ge=0, le=1)
    medical_help: int = Field(default=0, ge=0, le=1)
    shelter: int = Field(default=0, ge=0, le=1)
    urgency_level: str = Field(default="Moderate")


def _extract_with_ollama(text: str, model: str = OLLAMA_MODEL, url: str = OLLAMA_URL) -> Optional[_OllamaExtractionSchema]:
    """Call local Ollama chat API with JSON format; return None if unavailable."""
    system_prompt = (
        "You are a humanitarian intake analyst. Extract ONLY facts explicitly stated in the message. "
        "Do NOT invent locations or numbers. If state, district, or village is not mentioned, output 'Unknown'. "
        "If household_size is not mentioned, output 1. If vulnerable_members is not mentioned, output 0. "
        "Return valid JSON with keys: state, district, village, household_size, vulnerable_members, "
        "water (0 or 1), food (0 or 1), medical_help (0 or 1), shelter (0 or 1), urgency_level (Critical/High/Moderate/Low)."
    )
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ],
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.0},
    }
    try:
        resp = requests.post(url, json=payload, timeout=8)
        resp.raise_for_status()
        content = resp.json()["message"]["content"]
        data = json.loads(content)
        return _OllamaExtractionSchema(**data)
    except Exception:
        return None


def _extract_location_and_size_fallback(text: str) -> Dict[str, Any]:
    """Conservative regex/keyword extraction that never invents missing locations."""
    hh_match = re.search(
        r"(?:(\d+)\s*(?:people|persons|members|family|household)|(?:family|household)\s+of\s+(\d+))",
        text,
        re.IGNORECASE,
    )
    hh_size = int(hh_match.group(1) or hh_match.group(2)) if hh_match else 1
    hh_size = max(1, min(hh_size, 25))

    vuln_match = re.search(r"(\d+)\s*(?:elderly|infant|infants|child|children|pregnant)", text, re.IGNORECASE)
    vuln = int(vuln_match.group(1)) if vuln_match else 0
    if vuln == 0 and any(w in text.lower() for w in ["elderly", "infant", "pregnant", "baby"]):
        vuln = 1
    vuln = min(vuln, hh_size)

    known_states = [
        "Andhra Pradesh", "Assam", "Bihar", "Kerala", "Odisha",
        "Telangana", "Uttar Pradesh", "West Bengal", "Maharashtra", "Uttarakhand",
    ]
    state = next((s for s in known_states if s.lower() in text.lower()), "Unknown")
    return {
        "state": state,
        "district": "Unknown",
        "village": "Unknown",
        "household_size": hh_size,
        "vulnerable_members": vuln,
    }


def assess_individual_request(
    text: str,
    request_id: str = "REQ-IND-001",
    use_ollama: bool = True,
    ollama_model: str = OLLAMA_MODEL,
) -> IndividualNeedRecord:
    """
    Process a natural-language household disaster request into a validated IndividualNeedRecord.
    Uses local Ollama LLM when available and falls back to conservative rule-based extraction.
    """
    cleaned_text = text.strip()
    if not cleaned_text:
        raise ValueError("Household request text cannot be empty.")

    llm_data = _extract_with_ollama(cleaned_text, model=ollama_model) if use_ollama else None

    if llm_data is not None:
        base = parse_household_text_request(
            text=cleaned_text,
            state=llm_data.state or "Unknown",
            district=llm_data.district or "Unknown",
            village=llm_data.village or "Unknown",
            household_size=llm_data.household_size,
            vulnerable_members=llm_data.vulnerable_members,
            request_id=request_id,
        )
        base["water"] = llm_data.water
        base["food"] = llm_data.food
        base["medical_help"] = llm_data.medical_help
        base["shelter"] = llm_data.shelter
        if llm_data.urgency_level in {"Critical", "High", "Moderate", "Low"}:
            base["urgency_level"] = llm_data.urgency_level
    else:
        meta = _extract_location_and_size_fallback(cleaned_text)
        base = parse_household_text_request(
            text=cleaned_text,
            state=meta["state"],
            district=meta["district"],
            village=meta["village"],
            household_size=meta["household_size"],
            vulnerable_members=meta["vulnerable_members"],
            request_id=request_id,
        )

    return IndividualNeedRecord(**base)


def save_validated_requests(
    records: List[IndividualNeedRecord],
    output_path: Path,
) -> Path:
    """Save validated IndividualNeedRecord objects to CSV compatible with individual_needs.csv."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame([r.model_dump() for r in records])
    df.to_csv(output_path, index=False)
    return output_path
