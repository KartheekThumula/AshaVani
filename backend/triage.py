"""Deterministic maternal clinical triage engine (zero LLM hallucination risk)."""

from typing import Any, Dict, List


def evaluate_triage(extracted: Dict[str, Any]) -> Dict[str, Any]:
    """Classify visit into RED (High Risk), AMBER (Moderate), GREEN (Normal), or PENDING_REVIEW."""
    invalid_fields = extracted.get("invalid_fields") or []
    if invalid_fields:
        return {
            "risk_level": "PENDING_REVIEW",
            "risk_title": "Needs Vital Verification",
            "risk_reasons": [
                extracted.get("validation_notes", {}).get(f, f"Please re-check {f}")
                for f in invalid_fields
            ],
            "recommended_action": "Ask ASHA worker to repeat only the highlighted field.",
            "requires_phc_alert": False,
        }

    bp_sys = extracted.get("bp_systolic")
    bp_dia = extracted.get("bp_diastolic")
    hb = extracted.get("hemoglobin")
    symptoms: List[str] = extracted.get("symptoms") or []

    has_swelling = "Swelling in feet/face" in symptoms
    has_headache_or_vision = (
        "Severe headache" in symptoms or "Blurred vision" in symptoms
    )
    has_bleeding = "Vaginal bleeding" in symptoms

    red_reasons: List[str] = []
    amber_reasons: List[str] = []

    # High-Risk (RED) Rules
    if (bp_sys is not None and bp_sys >= 140) or (bp_dia is not None and bp_dia >= 90):
        red_reasons.append(f"High BP ({bp_sys}/{bp_dia} mmHg) — possible preeclampsia")
    if has_swelling and has_headache_or_vision:
        red_reasons.append("Swelling combined with headache/blurred vision — severe preeclampsia warning")
    if hb is not None and hb < 7.0:
        red_reasons.append(f"Severe anemia (Hemoglobin {hb} g/dL < 7)")
    if has_bleeding:
        red_reasons.append("Reported vaginal bleeding — urgent referral required")

    if red_reasons:
        return {
            "risk_level": "RED",
            "risk_title": "HIGH RISK — Urgent PHC Referral",
            "risk_reasons": red_reasons,
            "recommended_action": "Refer patient to Primary Health Centre today and alert PHC nurse.",
            "requires_phc_alert": True,
        }

    # Moderate-Risk (AMBER) Rules
    if (bp_sys is not None and 130 <= bp_sys <= 139) or (bp_dia is not None and 85 <= bp_dia <= 89):
        amber_reasons.append(f"Elevated BP ({bp_sys}/{bp_dia} mmHg) — monitor closely")
    if has_swelling:
        amber_reasons.append("Isolated swelling in feet/face")
    if "Missed supplements" in symptoms:
        amber_reasons.append("Missed iron/calcium supplements")
    if "Dizziness / weakness" in symptoms or "Fever" in symptoms:
        amber_reasons.append("Reported fever or dizziness")

    if amber_reasons:
        return {
            "risk_level": "AMBER",
            "risk_title": "MODERATE RISK — Follow-up Needed",
            "risk_reasons": amber_reasons,
            "recommended_action": "Counsel family, re-check vitals in 48 hours, and notify PHC nurse.",
            "requires_phc_alert": True,
        }

    # Normal (GREEN)
    return {
        "risk_level": "GREEN",
        "risk_title": "NORMAL — Routine Care",
        "risk_reasons": ["All recorded vitals are within normal antenatal range."],
        "recommended_action": "Continue iron/calcium supplements and schedule routine checkup.",
        "requires_phc_alert": False,
    }