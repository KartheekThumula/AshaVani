"""FastAPI application entrypoint for AshaVani."""

from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.cloud_adapter import CloudAIAdapter
from backend.database import (
    create_patient,
    init_db,
    list_alerts,
    list_patients,
    save_visit_and_optional_alert,
)
from backend.extractor import extract_clinical_fields
from backend.triage import evaluate_triage
from backend.voice_dialog import (
    build_low_confidence_response,
    build_readback_dialog,
    build_saved_confirmation,
    detect_followup_intent,
)

load_dotenv()

app = FastAPI(
    title="AshaVani API",
    description="Voice-first patient logging & maternal triage assistant for rural ASHA workers.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

cloud_adapter = CloudAIAdapter()
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class ProcessVoiceRequest(BaseModel):
    transcript: str = Field(..., min_length=1)
    language: str = Field(default="hi-IN")
    confidence: float = Field(default=0.92, ge=0.0, le=1.0)
    existing_draft: Optional[Dict[str, Any]] = None
    correction_mode: bool = False


class FollowupVoiceRequest(BaseModel):
    transcript: str = Field(..., min_length=1)
    language: str = Field(default="hi-IN")
    confidence: float = Field(default=0.92, ge=0.0, le=1.0)
    draft: Dict[str, Any]
    pending_action: str = Field(default="confirm_alert")


class ConfirmVisitRequest(BaseModel):
    draft: Dict[str, Any]
    send_alert: bool = False
    create_if_new: bool = True
    language: str = Field(default="hi-IN")


@app.get("/api/health")
def health_check() -> Dict[str, Any]:
    return {
        "status": "ok",
        "app": "AshaVani",
        "ai_status": cloud_adapter.get_status(),
    }


@app.get("/api/patients")
def get_patients() -> Dict[str, Any]:
    return {"patients": list_patients()}


@app.get("/api/alerts")
def get_alerts() -> Dict[str, Any]:
    return {"alerts": list_alerts()}


@app.post("/api/voice/process")
def process_voice(req: ProcessVoiceRequest) -> Dict[str, Any]:
    # Handle noisy rural audio / low ASR confidence without guessing
    if req.confidence < 0.55:
        spoken, subtitle = build_low_confidence_response(req.language)
        return {
            "status": "low_confidence",
            "spoken_response": spoken,
            "english_subtitle": subtitle,
            "next_action": "retry_audio",
            "draft": req.existing_draft,
            "triage": None,
        }

    known_patients = list_patients()
    extracted = extract_clinical_fields(
        transcript=req.transcript,
        known_patients=known_patients,
        existing_draft=req.existing_draft,
        correction_mode=req.correction_mode,
    )
    extracted["language"] = req.language

    triage = evaluate_triage(extracted)
    extracted["risk_level"] = triage["risk_level"]
    extracted["risk_title"] = triage["risk_title"]
    extracted["risk_reasons"] = triage["risk_reasons"]
    extracted["recommended_action"] = triage["recommended_action"]

    spoken, subtitle, next_action = build_readback_dialog(extracted, triage, req.language)

    return {
        "status": "ok",
        "spoken_response": spoken,
        "english_subtitle": subtitle,
        "next_action": next_action,
        "draft": extracted,
        "triage": triage,
    }


@app.post("/api/voice/followup")
def process_followup(req: FollowupVoiceRequest) -> Dict[str, Any]:
    """Process the 6-second confirmation, new-patient approval, or single-field correction."""
    if req.confidence < 0.55:
        spoken, subtitle = build_low_confidence_response(req.language)
        return {
            "status": "low_confidence",
            "spoken_response": spoken,
            "english_subtitle": subtitle,
            "next_action": req.pending_action,
            "draft": req.draft,
        }

    intent = detect_followup_intent(req.transcript)

    # Case 1: User is repairing a highlighted field or correcting a vital
    if req.pending_action == "repair_field" or intent == "correct":
        known_patients = list_patients()
        updated = extract_clinical_fields(
            transcript=req.transcript,
            known_patients=known_patients,
            existing_draft=req.draft,
            correction_mode=True,
        )
        updated["language"] = req.language
        triage = evaluate_triage(updated)
        updated["risk_level"] = triage["risk_level"]
        updated["risk_title"] = triage["risk_title"]
        updated["risk_reasons"] = triage["risk_reasons"]
        updated["recommended_action"] = triage["recommended_action"]

        spoken, subtitle, next_action = build_readback_dialog(updated, triage, req.language)
        return {
            "status": "updated",
            "spoken_response": spoken,
            "english_subtitle": subtitle,
            "next_action": next_action,
            "draft": updated,
            "triage": triage,
        }

    # Case 2: User confirmed creating a new patient card
    if req.pending_action == "confirm_new_patient" and intent == "confirm":
        new_p = create_patient(
            name=req.draft.get("patient_name") or "New Patient",
            ward=req.draft.get("ward") or "Ward 1",
            pregnancy_month=req.draft.get("pregnancy_month"),
        )
        updated = dict(req.draft)
        updated["patient_id"] = new_p["id"]
        updated["patient_name"] = new_p["name"]
        updated["patient_matched"] = True
        triage = evaluate_triage(updated)
        spoken, subtitle, next_action = build_readback_dialog(updated, triage, req.language)
        return {
            "status": "patient_created",
            "spoken_response": spoken,
            "english_subtitle": subtitle,
            "next_action": next_action,
            "draft": updated,
            "triage": triage,
        }

    # Case 3: User confirmed saving visit / sending PHC alert
    if intent == "confirm":
        send_alert = req.pending_action == "confirm_alert" or req.draft.get("risk_level") in ("RED", "AMBER")
        result = save_visit_and_optional_alert(req.draft, send_alert=send_alert)
        spoken, subtitle = build_saved_confirmation(alert_sent=send_alert, language=req.language)
        return {
            "status": "saved",
            "spoken_response": spoken,
            "english_subtitle": subtitle,
            "next_action": "done",
            "saved_result": result,
            "draft": req.draft,
        }

    # Unclear follow-up: politely prompt again
    if req.language == "te-IN":
        spoken = "సరిగ్గా అర్థం కాలేదు. 'అవును' అని చెప్పండి లేదా మార్చాల్సిన వివరాలను చెప్పండి."
    else:
        spoken = "समझ नहीं आया। कृपया 'हां' बोलें या जो नंबर बदलना है वह बताएं।"
    return {
        "status": "unclear",
        "spoken_response": spoken,
        "english_subtitle": "Didn't catch that. Please say 'Yes' to confirm or state the corrected vital.",
        "next_action": req.pending_action,
        "draft": req.draft,
    }


@app.post("/api/visits/confirm")
def confirm_visit_manual(req: ConfirmVisitRequest) -> Dict[str, Any]:
    if not req.draft:
        raise HTTPException(status_code=400, detail="Missing visit draft")

    draft = dict(req.draft)
    if draft.get("invalid_fields"):
        raise HTTPException(
            status_code=400,
            detail="Please correct highlighted vitals before saving.",
        )

    result = save_visit_and_optional_alert(draft, send_alert=req.send_alert)
    spoken, subtitle = build_saved_confirmation(alert_sent=req.send_alert, language=req.language)
    return {
        "status": "saved",
        "spoken_response": spoken,
        "english_subtitle": subtitle,
        "saved_result": result,
    }


# Serve static frontend assets
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(str(FRONTEND_DIR / "index.html"))