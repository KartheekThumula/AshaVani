# """Bilingual (Hindi & Telugu) spoken readback, repair, and confirmation dialog generator."""

# import re
# from typing import Any, Dict, Tuple


# YES_PATTERNS = [
#     r"\b(haan|han|haa|yes|yeah|ok|okay|bhej|bhej do|save|kar do|theek|thik)\b",
#     r"\b(avunu|avnu|pampu|pampandi|cheyandi|sari|sare)\b",
#     r"हां|हाँ|भेज|ठीक|అవును|పంపు|సరే",
# ]

# NO_OR_CORRECTION_HINTS = [
#     r"\b(nahi|nahin|no|galat|change|badlo|kaadu|kadu|ledu|marchu)\b",
#     r"नहीं|गलत|కాదు|మార్చు",
# ]


# def detect_followup_intent(transcript: str) -> str:
#     """Classify 6-second follow-up utterance: 'confirm', 'correct', or 'unclear'."""
#     text = transcript.lower().strip()
#     has_numbers = bool(re.search(r"\d", text))
#     has_correction_word = any(re.search(p, text) for p in NO_OR_CORRECTION_HINTS)

#     if has_numbers or has_correction_word:
#         return "correct"
#     if any(re.search(p, text) for p in YES_PATTERNS):
#         return "confirm"
#     return "unclear"


# def build_low_confidence_response(language: str) -> Tuple[str, str]:
#     if language == "te-IN":
#         return (
#             "మాట స్పష్టంగా వినిపించలేదు. ఫోన్ దగ్గరగా ఉంచి మళ్ళీ చెప్పండి.",
#             "Audio wasn't clear due to background noise. Please bring the phone closer and speak again.",
#         )
#     return (
#         "आवाज़ साफ नहीं आई। फोन पास लाकर दोबारा बोलें।",
#         "Audio wasn't clear due to background noise. Please bring the phone closer and speak again.",
#     )


# def build_repair_prompt(invalid_fields: list, language: str) -> Tuple[str, str]:
#     if "bp" in invalid_fields:
#         if language == "te-IN":
#             return (
#                 "బీపీ నంబర్ సరిగ్గా అర్థం కాలేదు. దయచేసి బీపీ మాత్రమే మళ్ళీ చెప్పగలరా?",
#                 "BP reading was unclear or out of range — could you please repeat just the BP?",
#             )
#         return (
#             "बीपी का नंबर समझ नहीं आया। क्या आप सिर्फ बीपी दोबारा बोल सकती हैं?",
#             "BP reading was unclear or out of range — could you please repeat just the BP?",
#         )
#     if "weight_kg" in invalid_fields:
#         if language == "te-IN":
#             return (
#                 "బరువు సరిగ్గా అర్థం కాలేదు. దయచేసి బరువు మాత్రమే మళ్ళీ చెప్పండి.",
#                 "Weight reading looked unusual — could you please repeat just the weight in kilos?",
#             )
#         return (
#             "वजन का नंबर सही नहीं लग रहा है। क्या आप सिर्फ वजन दोबारा बोल सकती हैं?",
#             "Weight reading looked unusual — could you please repeat just the weight in kilos?",
#         )
#     return build_low_confidence_response(language)


# def build_unknown_patient_prompt(patient_name: str, language: str) -> Tuple[str, str]:
#     name = patient_name or "new patient"
#     if language == "te-IN":
#         return (
#             f"{name} పేరు జాబితాలో లేదు. కొత్త పేషెంట్ కార్డు తయారు చేయడానికి 'అవును' అని చెప్పండి.",
#             f"{name} is not in your patient list. Say 'Yes' (Avunu) to create a new patient card.",
#         )
#     return (
#         f"{name} का नाम लिस्ट में नहीं है। नया पेशेंट कार्ड बनाने के लिए 'हां' बोलें।",
#         f"{name} is not in your patient list. Say 'Yes' (Haan) to create a new patient card.",
#     )


# def build_readback_dialog(
#     extracted: Dict[str, Any],
#     triage: Dict[str, Any],
#     language: str,
# ) -> Tuple[str, str, str]:
#     """Return (spoken_text, english_subtitle, next_action)."""
#     invalid_fields = extracted.get("invalid_fields") or []
#     if invalid_fields:
#         spoken, sub = build_repair_prompt(invalid_fields, language)
#         return spoken, sub, "repair_field"

#     name = extracted.get("patient_name") or "Patient"
#     ward = extracted.get("ward") or "Ward"
#     weight = extracted.get("weight_kg")
#     bp_sys = extracted.get("bp_systolic")
#     bp_dia = extracted.get("bp_diastolic")
#     symptoms = extracted.get("symptoms") or []
#     risk_level = triage["risk_level"]

#     if not extracted.get("patient_matched"):
#         spoken, sub = build_unknown_patient_prompt(name, language)
#         return spoken, sub, "confirm_new_patient"

#     weight_hi = f"वजन {int(weight) if weight and weight.is_integer() else weight} किलो, " if weight else ""
#     weight_te = f"బరువు {int(weight) if weight and weight.is_integer() else weight} కిలోలు, " if weight else ""
#     weight_en = f"Weight {weight} kg, " if weight else ""

#     bp_en = f"BP {bp_sys} by {bp_dia}" if bp_sys and bp_dia else "BP noted"
#     sym_en = f", symptoms: {', '.join(symptoms)}" if symptoms else ""

#     if language == "te-IN":
#         sym_te = "కాళ్ళలో వాపు ఉంది. " if "Swelling in feet/face" in symptoms else ""
#         if risk_level == "RED":
#             spoken = (
#                 f"{name}, {ward} రికార్డ్ సిద్ధమైంది. {weight_te}బీపీ {bp_sys} బై {bp_dia}. {sym_te}"
#                 f"జాగ్రత్త: హై రిస్క్ — ప్రీ-ఎక్లాంప్సియా ప్రమాదం ఉంది. ఈరోజే ప్రాథమిక ఆరోగ్య కేంద్రానికి పంపండి. "
#                 f"పీహెచ్‌సీ నర్సుకు అలర్ట్ పంపమంటారా?"
#             )
#             sub = (
#                 f"{name} ({ward}) recorded. {weight_en}{bp_en}{sym_en}. "
#                 f"WARNING: High Risk — possible preeclampsia. Refer to Primary Health Centre today. "
#                 f"Should I send an alert to the PHC nurse?"
#             )
#             return spoken, sub, "confirm_alert"
#         if risk_level == "AMBER":
#             spoken = (
#                 f"{name}, {ward} రికార్డ్ సిద్ధమైంది. {weight_te}బీపీ {bp_sys} బై {bp_dia}. {sym_te}"
#                 f"మధ్యస్థ రిస్క్ ఉంది — 48 గంటల్లో మళ్ళీ పరీక్ష చేయండి. పీహెచ్‌సీ నర్సుకు సమాచారం పంపమంటారా?"
#             )
#             sub = (
#                 f"{name} ({ward}) recorded. {weight_en}{bp_en}{sym_en}. "
#                 f"Moderate Risk — re-check within 48 hours. Should I notify the PHC nurse?"
#             )
#             return spoken, sub, "confirm_alert"

#         spoken = (
#             f"{name}, {ward} రికార్డ్ సిద్ధమైంది. {weight_te}బీపీ {bp_sys} బై {bp_dia}. "
#             f"అన్నీ సాధారణంగా ఉన్నాయి. ఈ రికార్డ్ సేవ్ చేయమంటారా?"
#         )
#         sub = (
#             f"{name} ({ward}) recorded. {weight_en}{bp_en}. "
#             f"All vitals are normal. Should I save this visit record?"
#         )
#         return spoken, sub, "confirm_save"

#     # Default: Hindi (hi-IN)
#     sym_hi = "पैरों में सूजन है। " if "Swelling in feet/face" in symptoms else ""
#     if risk_level == "RED":
#         spoken = (
#             f"{name}, {ward} का रिकॉर्ड बन गया। {weight_hi}बीपी {bp_sys} बाय {bp_dia}। {sym_hi}"
#             f"सावधान: हाई रिस्क — प्री-एक्लेम्पसिया का खतरा है। आज ही उन्हें प्राइमरी हेल्थ सेंटर भेजें। "
#             f"क्या मैं पीएचसी नर्स को अलर्ट भेज दूं?"
#         )
#         sub = (
#             f"{name} ({ward}) recorded. {weight_en}{bp_en}{sym_en}. "
#             f"WARNING: High Risk — possible preeclampsia. Refer to Primary Health Centre today. "
#             f"Should I send an alert to the PHC nurse?"
#         )
#         return spoken, sub, "confirm_alert"

#     if risk_level == "AMBER":
#         spoken = (
#             f"{name}, {ward} का रिकॉर्ड बन गया। {weight_hi}बीपी {bp_sys} बाय {bp_dia}। {sym_hi}"
#             f"मध्यम रिस्क है — 48 घंटे में दोबारा जांच करें। क्या मैं पीएचसी नर्स को अलर्ट भेज दूं?"
#         )
#         sub = (
#             f"{name} ({ward}) recorded. {weight_en}{bp_en}{sym_en}. "
#             f"Moderate Risk — re-check within 48 hours. Should I notify the PHC nurse?"
#         )
#         return spoken, sub, "confirm_alert"

#     spoken = (
#         f"{name}, {ward} का रिकॉर्ड बन गया। {weight_hi}बीपी {bp_sys} बाय {bp_dia}। "
#         f"सभी जांच सामान्य हैं। क्या मैं यह रिकॉर्ड सेव कर दूं?"
#     )
#     sub = (
#         f"{name} ({ward}) recorded. {weight_en}{bp_en}. "
#         f"All vitals are normal. Should I save this visit record?"
#     )
#     return spoken, sub, "confirm_save"


# def build_saved_confirmation(alert_sent: bool, language: str) -> Tuple[str, str]:
#     if alert_sent:
#         if language == "te-IN":
#             return (
#                 "పీహెచ్‌సీ నర్సుకు అలర్ట్ పంపబడింది మరియు 48 గంటల ఫాలో-అప్ రిమైండర్ సెట్ చేయబడింది.",
#                 "Alert sent to the PHC nurse and 48-hour follow-up reminder scheduled.",
#             )
#         return (
#             "नर्स को अलर्ट भेज दिया गया है और 48 घंटे का फॉलो-अप रिमाइंडर सेट हो गया है।",
#             "Alert sent to the PHC nurse and 48-hour follow-up reminder scheduled.",
#         )

#     if language == "te-IN":
#         return (
#             "విజిట్ రికార్డ్ విజయవంతంగా సేవ్ చేయబడింది.",
#             "Visit record saved successfully.",
#         )
#     return (
#         "विजिट रिकॉर्ड सफलतापूर्वक सेव हो गया है।",
#         "Visit record saved successfully.",
#     )

"""Bilingual (Hindi & Telugu) spoken readback, repair, and confirmation dialog generator."""

import re
from typing import Any, Dict, Tuple

from backend.extractor import normalize_text


YES_PATTERNS = [
    r"\b(haan|han|haa|yes|yeah|ok|okay|bhej|bhej do|save|kar do|theek|thik)\b",
    r"\b(avunu|avnu|pampu|pampandi|cheyandi|sari|sare)\b",
    r"हां|हाँ|भेज|ठीक|అవును|పంపు|సరే",
]

NO_OR_CORRECTION_HINTS = [
    r"\b(nahi|nahin|no|galat|change|badlo|kaadu|kadu|ledu|marchu)\b",
    r"नहीं|गलत|కాదు|మార్చు",
]


def detect_followup_intent(transcript: str) -> str:
    """Classify 6-second follow-up utterance: 'confirm', 'correct', or 'unclear'."""
    raw_lower = transcript.lower().strip()
    norm = normalize_text(transcript)
    has_numbers = bool(re.search(r"\d", norm))
    has_correction_word = any(
        re.search(p, raw_lower) for p in NO_OR_CORRECTION_HINTS
    )

    if has_numbers or has_correction_word:
        return "correct"
    if any(re.search(p, raw_lower) for p in YES_PATTERNS):
        return "confirm"
    return "unclear"


def build_low_confidence_response(language: str) -> Tuple[str, str]:
    if language == "te-IN":
        return (
            "మాట స్పష్టంగా వినిపించలేదు. ఫోన్ దగ్గరగా ఉంచి మళ్ళీ చెప్పండి.",
            "Audio wasn't clear due to background noise. Please bring the phone closer and speak again.",
        )
    return (
        "आवाज़ साफ नहीं आई। फोन पास लाकर दोबारा बोलें।",
        "Audio wasn't clear due to background noise. Please bring the phone closer and speak again.",
    )


def build_repair_prompt(invalid_fields: list, language: str) -> Tuple[str, str]:
    if "bp" in invalid_fields:
        if language == "te-IN":
            return (
                "బీపీ నంబర్ సరిగ్గా అర్థం కాలేదు. దయచేసి బీపీ మాత్రమే మళ్ళీ చెప్పగలరా?",
                "BP reading was unclear or out of range — could you please repeat just the BP?",
            )
        return (
            "बीपी का नंबर समझ नहीं आया। क्या आप सिर्फ बीपी दोबारा बोल सकती हैं?",
            "BP reading was unclear or out of range — could you please repeat just the BP?",
        )
    if "weight_kg" in invalid_fields:
        if language == "te-IN":
            return (
                "బరువు సరిగ్గా అర్థం కాలేదు. దయచేసి బరువు మాత్రమే మళ్ళీ చెప్పండి.",
                "Weight reading looked unusual — could you please repeat just the weight in kilos?",
            )
        return (
            "वजन का नंबर सही नहीं लग रहा है। क्या आप सिर्फ वजन दोबारा बोल सकती हैं?",
            "Weight reading looked unusual — could you please repeat just the weight in kilos?",
        )
    return build_low_confidence_response(language)


def build_unknown_patient_prompt(patient_name: str, language: str) -> Tuple[str, str]:
    name = patient_name or "new patient"
    if language == "te-IN":
        return (
            f"{name} పేరు జాబితాలో లేదు. కొత్త పేషెంట్ కార్డు తయారు చేయడానికి 'అవును' అని చెప్పండి.",
            f"{name} is not in your patient list. Say 'Yes' (Avunu) to create a new patient card.",
        )
    return (
        f"{name} का नाम लिस्ट में नहीं है। नया पेशेंट कार्ड बनाने के लिए 'हां' बोलें।",
        f"{name} is not in your patient list. Say 'Yes' (Haan) to create a new patient card.",
    )


def build_readback_dialog(
    extracted: Dict[str, Any],
    triage: Dict[str, Any],
    language: str,
) -> Tuple[str, str, str]:
    """Return (spoken_text, english_subtitle, next_action)."""
    invalid_fields = extracted.get("invalid_fields") or []
    if invalid_fields:
        spoken, sub = build_repair_prompt(invalid_fields, language)
        return spoken, sub, "repair_field"

    name = extracted.get("patient_name") or "Patient"
    ward = extracted.get("ward") or "Ward"
    weight = extracted.get("weight_kg")
    bp_sys = extracted.get("bp_systolic")
    bp_dia = extracted.get("bp_diastolic")
    symptoms = extracted.get("symptoms") or []
    risk_level = triage["risk_level"]

    if not extracted.get("patient_matched"):
        spoken, sub = build_unknown_patient_prompt(name, language)
        return spoken, sub, "confirm_new_patient"

    weight_hi = f"वजन {int(weight) if weight and weight.is_integer() else weight} किलो, " if weight else ""
    weight_te = f"బరువు {int(weight) if weight and weight.is_integer() else weight} కిలోలు, " if weight else ""
    weight_en = f"Weight {weight} kg, " if weight else ""

    bp_en = f"BP {bp_sys} by {bp_dia}" if bp_sys and bp_dia else "BP noted"
    sym_en = f", symptoms: {', '.join(symptoms)}" if symptoms else ""

    if language == "te-IN":
        sym_te = "కాళ్ళలో వాపు ఉంది. " if "Swelling in feet/face" in symptoms else ""
        if risk_level == "RED":
            spoken = (
                f"{name}, {ward} రికార్డ్ సిద్ధమైంది. {weight_te}బీపీ {bp_sys} బై {bp_dia}. {sym_te}"
                f"జాగ్రత్త: హై రిస్క్ — ప్రీ-ఎక్లాంప్సియా ప్రమాదం ఉంది. ఈరోజే ప్రాథమిక ఆరోగ్య కేంద్రానికి పంపండి. "
                f"పీహెచ్‌సీ నర్సుకు అలర్ట్ పంపమంటారా?"
            )
            sub = (
                f"{name} ({ward}) recorded. {weight_en}{bp_en}{sym_en}. "
                f"WARNING: High Risk — possible preeclampsia. Refer to Primary Health Centre today. "
                f"Should I send an alert to the PHC nurse?"
            )
            return spoken, sub, "confirm_alert"
        if risk_level == "AMBER":
            spoken = (
                f"{name}, {ward} రికార్డ్ సిద్ధమైంది. {weight_te}బీపీ {bp_sys} బై {bp_dia}. {sym_te}"
                f"మధ్యస్థ రిస్క్ ఉంది — 48 గంటల్లో మళ్ళీ పరీక్ష చేయండి. పీహెచ్‌సీ నర్సుకు సమాచారం పంపమంటారా?"
            )
            sub = (
                f"{name} ({ward}) recorded. {weight_en}{bp_en}{sym_en}. "
                f"Moderate Risk — re-check within 48 hours. Should I notify the PHC nurse?"
            )
            return spoken, sub, "confirm_alert"

        spoken = (
            f"{name}, {ward} రికార్డ్ సిద్ధమైంది. {weight_te}బీపీ {bp_sys} బై {bp_dia}. "
            f"అన్నీ సాధారణంగా ఉన్నాయి. ఈ రికార్డ్ సేవ్ చేయమంటారా?"
        )
        sub = (
            f"{name} ({ward}) recorded. {weight_en}{bp_en}. "
            f"All vitals are normal. Should I save this visit record?"
        )
        return spoken, sub, "confirm_save"

    # Default: Hindi (hi-IN)
    sym_hi = "पैरों में सूजन है। " if "Swelling in feet/face" in symptoms else ""
    if risk_level == "RED":
        spoken = (
            f"{name}, {ward} का रिकॉर्ड बन गया। {weight_hi}बीपी {bp_sys} बाय {bp_dia}। {sym_hi}"
            f"सावधान: हाई रिस्क — प्री-एक्लेम्पसिया का खतरा है। आज ही उन्हें प्राइमरी हेल्थ सेंटर भेजें। "
            f"क्या मैं पीएचसी नर्स को अलर्ट भेज दूं?"
        )
        sub = (
            f"{name} ({ward}) recorded. {weight_en}{bp_en}{sym_en}. "
            f"WARNING: High Risk — possible preeclampsia. Refer to Primary Health Centre today. "
            f"Should I send an alert to the PHC nurse?"
        )
        return spoken, sub, "confirm_alert"

    if risk_level == "AMBER":
        spoken = (
            f"{name}, {ward} का रिकॉर्ड बन गया। {weight_hi}बीपी {bp_sys} बाय {bp_dia}। {sym_hi}"
            f"मध्यम रिस्क है — 48 घंटे में दोबारा जांच करें। क्या मैं पीएचसी नर्स को अलर्ट भेज दूं?"
        )
        sub = (
            f"{name} ({ward}) recorded. {weight_en}{bp_en}{sym_en}. "
            f"Moderate Risk — re-check within 48 hours. Should I notify the PHC nurse?"
        )
        return spoken, sub, "confirm_alert"

    spoken = (
        f"{name}, {ward} का रिकॉर्ड बन गया। {weight_hi}बीपी {bp_sys} बाय {bp_dia}। "
        f"सभी जांच सामान्य हैं। क्या मैं यह रिकॉर्ड सेव कर दूं?"
    )
    sub = (
        f"{name} ({ward}) recorded. {weight_en}{bp_en}. "
        f"All vitals are normal. Should I save this visit record?"
    )
    return spoken, sub, "confirm_save"


def build_saved_confirmation(alert_sent: bool, language: str) -> Tuple[str, str]:
    if alert_sent:
        if language == "te-IN":
            return (
                "పీహెచ్‌సీ నర్సుకు అలర్ట్ పంపబడింది మరియు 48 గంటల ఫాలో-అప్ రిమైండర్ సెట్ చేయబడింది.",
                "Alert sent to the PHC nurse and 48-hour follow-up reminder scheduled.",
            )
        return (
            "नर्स को अलर्ट भेज दिया गया है और 48 घंटे का फॉलो-अप रिमाइंडर सेट हो गया है।",
            "Alert sent to the PHC nurse and 48-hour follow-up reminder scheduled.",
        )

    if language == "te-IN":
        return (
            "విజిట్ రికార్డ్ విజయవంతంగా సేవ్ చేయబడింది.",
            "Visit record saved successfully.",
        )
    return (
        "विजिट रिकॉर्ड सफलतापूर्वक सेव हो गया है।",
        "Visit record saved successfully.",
    )