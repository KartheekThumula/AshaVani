# """Code-mixed Hinglish, Hindi, Tenglish, and Telugu clinical entity extractor."""

# import difflib
# import re
# from typing import Any, Dict, List, Optional, Tuple


# # Spoken word-to-number normalization for common Hinglish/Hindi/Telugu clinical speech
# SPOKEN_REPLACEMENTS: List[Tuple[str, str]] = [
#     # Hindi & Hinglish compound numbers
#     ("ek sau paintalis", "145"),
#     ("ek sau pachees", "125"),
#     ("ek sau pachpan", "155"),
#     ("ek sau chalis", "140"),
#     ("ek sau tees", "130"),
#     ("ek sau bees", "120"),
#     ("ek sau das", "110"),
#     ("panchaanve", "95"),
#     ("panchanve", "95"),
#     ("nabbe", "90"),
#     ("pachasi", "85"),
#     ("assi", "80"),
#     ("sattar", "70"),
#     ("chawan", "54"),
#     ("baavan", "52"),
#     ("pachpan", "55"),
#     ("sath", "60"),
#     # Hindi ordinals (pregnancy months)
#     ("paanchva", "5th"),
#     ("panchva", "5th"),
#     ("पांचवां", "5th"),
#     ("पांचवा", "5th"),
#     ("chhatha", "6th"),
#     ("छठा", "6th"),
#     ("saatva", "7th"),
#     ("satva", "7th"),
#     ("सातवां", "7th"),
#     ("सातवा", "7th"),
#     ("aathva", "8th"),
#     ("आठवां", "8th"),
#     ("आठवा", "8th"),
#     ("nauva", "9th"),
#     ("नौवां", "9th"),
#     # Telugu ordinals & words
#     ("aidava", "5th"),
#     ("ఐదవ", "5th"),
#     ("aarava", "6th"),
#     ("ఆరవ", "6th"),
#     ("yedava", "7th"),
#     ("edava", "7th"),
#     ("ఏడవ", "7th"),
#     ("enimidava", "8th"),
#     ("ఎనిమిదవ", "8th"),
#     ("tommidava", "9th"),
#     ("తొమ్మిదవ", "9th"),
#     # Phonetic BP variants
#     ("bee-pee", "bp"),
#     ("bee pee", "bp"),
#     ("बीपी", "bp"),
#     ("బీపీ", "bp"),
#     ("బై", "by"),
#     ("बाय", "by"),
#     ("వార్డు", "ward"),
#     ("वार्ड", "ward"),
#     ("నెల", "month"),
#     ("महीना", "month"),
#     ("mahina", "month"),
#     ("mahine", "month"),
#     ("కిలో", "kg"),
#     ("किलो", "kg"),
#     ("kilo", "kg"),
#     ("kilos", "kg"),
#     ("బరువు", "weight"),
#     ("वजन", "weight"),
#     ("wajan", "weight"),
#     ("vajan", "weight"),
# ]

# # Devanagari & Telugu numerals -> ASCII digits
# UNICODE_DIGITS = str.maketrans(
#     "०१२३४५६७८९౦౧౨౩౪౫౬౭౮౯",
#     "01234567890123456789",
# )

# SYMPTOM_PATTERNS: Dict[str, List[str]] = {
#     "Swelling in feet/face": [
#         r"swelling",
#         r"swollen",
#         r"sujan",
#         r"soojan",
#         r"सूजन",
#         r"vaapu",
#         r"vapu",
#         r"వాపు",
#         r"edema",
#     ],
#     "Severe headache": [
#         r"headache",
#         r"sar\s*dard",
#         r"sir\s*dard",
#         r"सिर\s*दर्द",
#         r"talanoppi",
#         r"tala\s*noppi",
#         r"తలనొప్పి",
#     ],
#     "Blurred vision": [
#         r"blur",
#         r"dhundhla",
#         r"धुंधला",
#         r"masaka",
#         r"మసక",
#         r"vision",
#     ],
#     "Dizziness / weakness": [
#         r"dizz",
#         r"chakkar",
#         r"चक्कर",
#         r"tala\s*tirug",
#         r"తల\s*తిరుగు",
#         r"weakness",
#         r"kamzori",
#     ],
#     "Vaginal bleeding": [
#         r"bleeding",
#         r"khoon",
#         r"रक्तस्राव",
#         r"raktam",
#         r"రక్తస్రావం",
#     ],
#     "Fever": [
#         r"fever",
#         r"bukhar",
#         r"बुखार",
#         r"jwaram",
#         r"జ్వరం",
#     ],
#     "Missed supplements": [
#         r"missed\s*(iron|tablet|supplement|goli)",
#         r"goli\s*nahi\s*khayi",
#         r"गोली\s*नहीं",
#         r"maatralu\s*vesukoledu",
#         r"మాత్రలు\s*వేసుకోలేదు",
#     ],
# }

# MEDICINE_PATTERNS: Dict[str, List[str]] = {
#     "Iron & Folic Acid (IFA) tablets": [
#         r"iron",
#         r"ifa",
#         r"आयरन",
#         r"ఐరన్",
#         r"folic",
#     ],
#     "Calcium tablets": [
#         r"calcium",
#         r"कैल्शियम",
#         r"కాల్షియం",
#     ],
#     "TT Injection": [
#         r"\btt\b",
#         r"tetanus",
#         r"injection",
#         r"teeka",
#         r"टीका",
#         r"టీకా",
#     ],
# }

# # Known Hindi/Telugu phonetic aliases for seeded mock patients
# PATIENT_SCRIPT_ALIASES: Dict[str, str] = {
#     "सुनीता": "Sunita Devi",
#     "सुनीता देवी": "Sunita Devi",
#     "సునీత": "Sunita Devi",
#     "సునీతా దేవి": "Sunita Devi",
#     "लक्ष्मी": "Lakshmi Rao",
#     "लक्ष्मी राव": "Lakshmi Rao",
#     "లక్ష్మి": "Lakshmi Rao",
#     "లక్ష్మీ రావు": "Lakshmi Rao",
#     "कविता": "Kavita Bai",
#     "कविता बाई": "Kavita Bai",
#     "కవిత": "Kavita Bai",
#     "కవితా బాయి": "Kavita Bai",
# }


# def normalize_text(raw: str) -> str:
#     text = raw.translate(UNICODE_DIGITS).lower().strip()
#     for src, dst in SPOKEN_REPLACEMENTS:
#         text = text.replace(src, dst)
#     text = re.sub(r"\s+", " ", text)
#     return text


# def match_patient(
#     raw_text: str,
#     norm_text: str,
#     known_patients: List[Dict[str, Any]],
# ) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
#     """Match spoken transcript against known patients, or extract an unknown name."""
#     # 1. Script alias lookup (Devanagari / Telugu)
#     for alias, canonical_name in PATIENT_SCRIPT_ALIASES.items():
#         if alias in raw_text:
#             for p in known_patients:
#                 if p["name"].lower() == canonical_name.lower():
#                     return p, p["name"]

#     # 2. Direct substring match on full or first name
#     for p in known_patients:
#         full_lower = p["name"].lower()
#         first_lower = full_lower.split()[0]
#         if full_lower in norm_text or re.search(rf"\b{re.escape(first_lower)}\b", norm_text):
#             return p, p["name"]

#     # 3. Fuzzy token match for accented spelling (e.g., "Suneetha", "Lakshmee")
#     tokens = re.findall(r"[a-z]{4,}", norm_text)
#     for p in known_patients:
#         first_lower = p["name"].lower().split()[0]
#         close = difflib.get_close_matches(first_lower, tokens, n=1, cutoff=0.75)
#         if close:
#             return p, p["name"]

#     # 4. Heuristic extraction of a new/unknown patient name at start of utterance
#     # e.g., "Meena Devi, Ward 3, 6th month..." or "Radha Ward 5..."
#     name_match = re.match(
#         r"^\s*([A-Za-z][A-Za-z]+(?:\s+[A-Za-z][A-Za-z]+)?)\s*(?:,|ward|\d)",
#         raw_text.strip(),
#         flags=re.IGNORECASE,
#     )
#     if name_match:
#         candidate = name_match.group(1).strip().title()
#         stop_words = {"Ward", "Weight", "Bp", "Normal", "Nahi", "Haan", "Kaadu", "Avunu", "Patient"}
#         if candidate.split()[0] not in stop_words:
#             return None, candidate

#     return None, None


# def extract_clinical_fields(
#     transcript: str,
#     known_patients: List[Dict[str, Any]],
#     existing_draft: Optional[Dict[str, Any]] = None,
#     correction_mode: bool = False,
# ) -> Dict[str, Any]:
#     """Extract structured clinical JSON from spoken Hinglish/Tenglish text."""
#     norm = normalize_text(transcript)

#     # Start from existing draft if doing a single-field voice correction
#     if correction_mode and existing_draft:
#         data = {
#             "patient_id": existing_draft.get("patient_id"),
#             "patient_name": existing_draft.get("patient_name"),
#             "patient_matched": existing_draft.get("patient_matched", False),
#             "ward": existing_draft.get("ward"),
#             "pregnancy_month": existing_draft.get("pregnancy_month"),
#             "weight_kg": existing_draft.get("weight_kg"),
#             "bp_systolic": existing_draft.get("bp_systolic"),
#             "bp_diastolic": existing_draft.get("bp_diastolic"),
#             "hemoglobin": existing_draft.get("hemoglobin"),
#             "symptoms": list(existing_draft.get("symptoms") or []),
#             "medicines_given": list(existing_draft.get("medicines_given") or []),
#         }
#     else:
#         matched_patient, extracted_name = match_patient(transcript, norm, known_patients)
#         data = {
#             "patient_id": matched_patient["id"] if matched_patient else None,
#             "patient_name": matched_patient["name"] if matched_patient else extracted_name,
#             "patient_matched": matched_patient is not None,
#             "ward": matched_patient["ward"] if matched_patient else None,
#             "pregnancy_month": matched_patient["pregnancy_month"] if matched_patient else None,
#             "weight_kg": None,
#             "bp_systolic": None,
#             "bp_diastolic": None,
#             "hemoglobin": None,
#             "symptoms": [],
#             "medicines_given": [],
#         }

#     # Extract Ward
#     ward_match = re.search(r"ward\s*(?:number|no\.?)?\s*(\d{1,2})", norm)
#     if ward_match:
#         data["ward"] = f"Ward {ward_match.group(1)}"

#     # Extract Pregnancy Month
#     month_match = re.search(r"(\d{1,2})(?:st|nd|rd|th)?\s*month", norm)
#     if not month_match:
#         month_match = re.search(r"month\s*(\d{1,2})", norm)
#     if month_match:
#         m_val = int(month_match.group(1))
#         if 1 <= m_val <= 10:
#             data["pregnancy_month"] = m_val

#     # Extract Weight (kg)
#     weight_match = re.search(r"(?:weight)\s*(?:is|hai)?\s*(\d{1,4}(?:\.\d+)?)", norm)
#     if not weight_match:
#         weight_match = re.search(r"(\d{1,4}(?:\.\d+)?)\s*kg\b", norm)
#     if weight_match:
#         data["weight_kg"] = float(weight_match.group(1))

#     # Extract BP (Systolic / Diastolic)
#     bp_mentioned = "bp" in norm or "pressure" in norm or "/" in norm or " by " in norm
#     bp_match = re.search(
#         r"(?:bp|blood\s*pressure)?\s*(?:is|hai)?\s*(\d{2,4})\s*(?:/|by|over|bata|-)\s*(\d{2,4})",
#         norm,
#     )
#     if bp_match:
#         data["bp_systolic"] = int(bp_match.group(1))
#         data["bp_diastolic"] = int(bp_match.group(2))
#     elif bp_mentioned:
#         # Handle garbled single-number BP (e.g., "BP 1450" or "BP garbled")
#         single_bp = re.search(r"(?:bp|blood\s*pressure)\s*(?:is|hai)?\s*(\d{2,5})", norm)
#         if single_bp:
#             data["bp_systolic"] = int(single_bp.group(1))
#             data["bp_diastolic"] = None

#     # Extract Hemoglobin (optional)
#     hb_match = re.search(r"(?:hemoglobin|haemoglobin|\bhb\b)\s*(?:is|hai)?\s*(\d{1,2}(?:\.\d+)?)", norm)
#     if hb_match:
#         data["hemoglobin"] = float(hb_match.group(1))

#     # Extract Symptoms (ignore negated normal statements like "no swelling" / "sujan nahi hai")
#     for label, patterns in SYMPTOM_PATTERNS.items():
#         for pat in patterns:
#             m = re.search(pat, norm)
#             if m:
#                 window_start = max(0, m.start() - 18)
#                 window_end = min(len(norm), m.end() + 18)
#                 context_window = norm[window_start:window_end]
#                 is_negated = bool(
#                     re.search(r"\b(no|nahi|nahin|ledu|illa|without)\b|नहीं|లేదు", context_window)
#                 )
#                 if not is_negated and label not in data["symptoms"]:
#                     data["symptoms"].append(label)
#                 elif is_negated and label in data["symptoms"]:
#                     data["symptoms"].remove(label)
#                 break

#     # Extract Medicines Given (skip if explicitly missed/not given)
#     if "Missed supplements" not in data["symptoms"]:
#         for med_label, patterns in MEDICINE_PATTERNS.items():
#             for pat in patterns:
#                 if re.search(pat, norm):
#                     if med_label not in data["medicines_given"]:
#                         data["medicines_given"].append(med_label)
#                     break

#     # Run clinical sanity checks on extracted vitals
#     invalid_fields: List[str] = []
#     validation_notes: Dict[str, str] = {}

#     # Weight check: 30 - 120 kg
#     if data["weight_kg"] is not None:
#         if not (30.0 <= data["weight_kg"] <= 120.0):
#             invalid_fields.append("weight_kg")
#             validation_notes["weight_kg"] = (
#                 f"Weight {data['weight_kg']} kg is outside plausible adult range (30–120 kg)."
#             )

#     # BP check: systolic 70 - 250, diastolic 40 - 150, systolic > diastolic
#     sys_val = data["bp_systolic"]
#     dia_val = data["bp_diastolic"]
#     if sys_val is None or dia_val is None:
#         invalid_fields.append("bp")
#         validation_notes["bp"] = "Blood pressure is missing or incomplete."
#     elif not (70 <= sys_val <= 250 and 40 <= dia_val <= 150 and sys_val > dia_val):
#         invalid_fields.append("bp")
#         validation_notes["bp"] = (
#             f"BP {sys_val}/{dia_val} is outside plausible clinical range (Sys 70–250, Dia 40–150)."
#         )

#     data["invalid_fields"] = invalid_fields
#     data["validation_notes"] = validation_notes
#     data["raw_transcript"] = transcript
#     return data

"""Code-mixed Hinglish, Hindi, Tenglish, Telugu, and Indian-English clinical extractor."""

import difflib
import re
from typing import Any, Dict, List, Optional, Tuple


# Devanagari & Telugu numerals -> ASCII digits
UNICODE_DIGITS = str.maketrans(
    "०१२३४५६७८९౦౧౨౩౪౫౬౭౮౯",
    "01234567890123456789",
)

# Number word lexicon: word -> (kind, value)
# kind is one of: "UNIT" (0-9), "TENS" (20..90), "COMPOUND" (10..99), "HUNDRED" (100)
NUMBER_WORDS: Dict[str, Tuple[str, int]] = {
    # --- English ---
    "zero": ("UNIT", 0), "oh": ("UNIT", 0),
    "one": ("UNIT", 1), "two": ("UNIT", 2), "three": ("UNIT", 3),
    "four": ("UNIT", 4), "five": ("UNIT", 5), "six": ("UNIT", 6),
    "seven": ("UNIT", 7), "eight": ("UNIT", 8), "nine": ("UNIT", 9),
    "ten": ("COMPOUND", 10), "eleven": ("COMPOUND", 11), "twelve": ("COMPOUND", 12),
    "thirteen": ("COMPOUND", 13), "fourteen": ("COMPOUND", 14), "fifteen": ("COMPOUND", 15),
    "sixteen": ("COMPOUND", 16), "seventeen": ("COMPOUND", 17), "eighteen": ("COMPOUND", 18),
    "nineteen": ("COMPOUND", 19),
    "twenty": ("TENS", 20), "thirty": ("TENS", 30), "forty": ("TENS", 40),
    "fourty": ("TENS", 40), "fifty": ("TENS", 50), "sixty": ("TENS", 60),
    "seventy": ("TENS", 70), "eighty": ("TENS", 80), "ninety": ("TENS", 90),
    "hundred": ("HUNDRED", 100),

    # --- Hindi (Devanagari) ---
    "शून्य": ("UNIT", 0), "एक": ("UNIT", 1), "दो": ("UNIT", 2), "तीन": ("UNIT", 3),
    "चार": ("UNIT", 4), "पांच": ("UNIT", 5), "पाँच": ("UNIT", 5), "छह": ("UNIT", 6),
    "छे": ("UNIT", 6), "सात": ("UNIT", 7), "आठ": ("UNIT", 8), "नौ": ("UNIT", 9),
    "दस": ("COMPOUND", 10), "ग्यारह": ("COMPOUND", 11), "बारह": ("COMPOUND", 12),
    "तेरह": ("COMPOUND", 13), "चौदह": ("COMPOUND", 14), "पंद्रह": ("COMPOUND", 15),
    "सोलह": ("COMPOUND", 16), "सत्रह": ("COMPOUND", 17), "अठारह": ("COMPOUND", 18),
    "उन्नीस": ("COMPOUND", 19), "बीस": ("COMPOUND", 20),
    "इक्कीस": ("COMPOUND", 21), "बाईस": ("COMPOUND", 22), "तेईस": ("COMPOUND", 23),
    "चौबीस": ("COMPOUND", 24), "पच्चीस": ("COMPOUND", 25), "छब्बीस": ("COMPOUND", 26),
    "सत्ताईस": ("COMPOUND", 27), "अट्ठाईस": ("COMPOUND", 28), "उनतीस": ("COMPOUND", 29),
    "तीस": ("COMPOUND", 30), "इकतीस": ("COMPOUND", 31), "बत्तीस": ("COMPOUND", 32),
    "तैंतीस": ("COMPOUND", 33), "चौंतीस": ("COMPOUND", 34), "पैंतीस": ("COMPOUND", 35),
    "छत्तीस": ("COMPOUND", 36), "सैंतीस": ("COMPOUND", 37), "अड़तीस": ("COMPOUND", 38),
    "उनतालीस": ("COMPOUND", 39), "चालीस": ("COMPOUND", 40),
    "इकतालीस": ("COMPOUND", 41), "बयालीस": ("COMPOUND", 42), "तैंतालीस": ("COMPOUND", 43),
    "चवालीस": ("COMPOUND", 44), "पैंतालीस": ("COMPOUND", 45), "छियालीस": ("COMPOUND", 46),
    "सैंतालीस": ("COMPOUND", 47), "अड़तालीस": ("COMPOUND", 48), "उनचास": ("COMPOUND", 49),
    "पचास": ("COMPOUND", 50), "इक्यावन": ("COMPOUND", 51), "बावन": ("COMPOUND", 52),
    "तिरपन": ("COMPOUND", 53), "चौवन": ("COMPOUND", 54), "पचपन": ("COMPOUND", 55),
    "छप्पन": ("COMPOUND", 56), "सत्तावन": ("COMPOUND", 57), "अट्ठावन": ("COMPOUND", 58),
    "उनसठ": ("COMPOUND", 59), "साठ": ("COMPOUND", 60),
    "इकसठ": ("COMPOUND", 61), "बासठ": ("COMPOUND", 62), "तिरसठ": ("COMPOUND", 63),
    "चौंसठ": ("COMPOUND", 64), "पैंसठ": ("COMPOUND", 65), "छियासठ": ("COMPOUND", 66),
    "सड़सठ": ("COMPOUND", 67), "अड़सठ": ("COMPOUND", 68), "उनहत्तर": ("COMPOUND", 69),
    "सत्तर": ("COMPOUND", 70), "इकहत्तर": ("COMPOUND", 71), "बहत्तर": ("COMPOUND", 72),
    "तिहत्तर": ("COMPOUND", 73), "चौहत्तर": ("COMPOUND", 74), "पचहत्तर": ("COMPOUND", 75),
    "छिहत्तर": ("COMPOUND", 76), "सतहत्तर": ("COMPOUND", 77), "अठहत्तर": ("COMPOUND", 78),
    "उनासी": ("COMPOUND", 79), "अस्सी": ("COMPOUND", 80),
    "इक्यासी": ("COMPOUND", 81), "बयासी": ("COMPOUND", 82), "तिरासी": ("COMPOUND", 83),
    "चौरासी": ("COMPOUND", 84), "पचासी": ("COMPOUND", 85), "छियासी": ("COMPOUND", 86),
    "सत्तासी": ("COMPOUND", 87), "अट्ठासी": ("COMPOUND", 88), "नवासी": ("COMPOUND", 89),
    "नब्बे": ("COMPOUND", 90), "इक्यानवे": ("COMPOUND", 91), "बानवे": ("COMPOUND", 92),
    "तिरानवे": ("COMPOUND", 93), "चौरानवे": ("COMPOUND", 94), "पचानवे": ("COMPOUND", 95),
    "पंचानेवे": ("COMPOUND", 95), "छियानवे": ("COMPOUND", 96), "सत्तानवे": ("COMPOUND", 97),
    "अट्ठानवे": ("COMPOUND", 98), "निन्यानवे": ("COMPOUND", 99),
    "सौ": ("HUNDRED", 100),

    # --- Romanized Hinglish (skipping bare "do" to avoid colliding with "bhej do") ---
    "ek": ("UNIT", 1), "teen": ("UNIT", 3), "char": ("UNIT", 4), "chaar": ("UNIT", 4),
    "paanch": ("UNIT", 5), "panch": ("UNIT", 5), "chhe": ("UNIT", 6), "che": ("UNIT", 6),
    "saat": ("UNIT", 7), "sat": ("UNIT", 7), "aath": ("UNIT", 8), "ath": ("UNIT", 8),
    "nau": ("UNIT", 9), "das": ("COMPOUND", 10), "gyarah": ("COMPOUND", 11),
    "barah": ("COMPOUND", 12), "pandrah": ("COMPOUND", 15), "bees": ("COMPOUND", 20),
    "pachees": ("COMPOUND", 25), "pachis": ("COMPOUND", 25), "tees": ("COMPOUND", 30),
    "paintees": ("COMPOUND", 35), "chalis": ("COMPOUND", 40), "chaalis": ("COMPOUND", 40),
    "paintalis": ("COMPOUND", 45), "paitalis": ("COMPOUND", 45), "pachas": ("COMPOUND", 50),
    "baavan": ("COMPOUND", 52), "bavan": ("COMPOUND", 52), "tirpan": ("COMPOUND", 53),
    "chawan": ("COMPOUND", 54), "chauvan": ("COMPOUND", 54), "pachpan": ("COMPOUND", 55),
    "chhappan": ("COMPOUND", 56), "sattavan": ("COMPOUND", 57), "satavan": ("COMPOUND", 57),
    "atthavan": ("COMPOUND", 58), "saath": ("COMPOUND", 60), "painsath": ("COMPOUND", 65),
    "sattar": ("COMPOUND", 70), "pachhattar": ("COMPOUND", 75), "assi": ("COMPOUND", 80),
    "pachasi": ("COMPOUND", 85), "pachaasi": ("COMPOUND", 85), "nabbe": ("COMPOUND", 90),
    "panchanve": ("COMPOUND", 95), "panchaanve": ("COMPOUND", 95), "pachaanve": ("COMPOUND", 95),
    "sau": ("HUNDRED", 100),

    # --- Telugu Script ---
    "సున్నా": ("UNIT", 0), "ఒకటి": ("UNIT", 1), "ఒక": ("UNIT", 1), "రెండు": ("UNIT", 2),
    "మూడు": ("UNIT", 3), "నాలుగు": ("UNIT", 4), "ఐదు": ("UNIT", 5), "అయిదు": ("UNIT", 5),
    "ఆరు": ("UNIT", 6), "ఏడు": ("UNIT", 7), "ఎనిమిది": ("UNIT", 8), "తొమ్మిది": ("UNIT", 9),
    "పది": ("COMPOUND", 10), "పదకొండు": ("COMPOUND", 11), "పన్నెండు": ("COMPOUND", 12),
    "పదమూడు": ("COMPOUND", 13), "పద్నాలుగు": ("COMPOUND", 14), "పదిహేను": ("COMPOUND", 15),
    "పదహారు": ("COMPOUND", 16), "పదిహేడు": ("COMPOUND", 17), "పద్దెనిమిది": ("COMPOUND", 18),
    "పందొమ్మిది": ("COMPOUND", 19),
    "ఇరవై": ("TENS", 20), "ముప్పై": ("TENS", 30), "నలభై": ("TENS", 40),
    "యాభై": ("TENS", 50), "అరవై": ("TENS", 60), "డెబ్బై": ("TENS", 70),
    "ఎనభై": ("TENS", 80), "తొంభై": ("TENS", 90),
    "వంద": ("HUNDRED", 100), "వందల": ("HUNDRED", 100), "వందలు": ("HUNDRED", 100),
    "నూరు": ("HUNDRED", 100), "నూట": ("HUNDRED", 100),

    # --- Romanized Tenglish ---
    "okati": ("UNIT", 1), "oka": ("UNIT", 1), "rendu": ("UNIT", 2), "moodu": ("UNIT", 3),
    "naalugu": ("UNIT", 4), "nalugu": ("UNIT", 4), "aidu": ("UNIT", 5), "ayidu": ("UNIT", 5),
    "aaru": ("UNIT", 6), "edu": ("UNIT", 7), "yedu": ("UNIT", 7),
    "enimidi": ("UNIT", 8), "yenimidi": ("UNIT", 8), "tommidi": ("UNIT", 9),
    "padi": ("COMPOUND", 10), "padakondu": ("COMPOUND", 11), "pannendu": ("COMPOUND", 12),
    "padimoodu": ("COMPOUND", 13), "padnalugu": ("COMPOUND", 14), "padihenu": ("COMPOUND", 15),
    "padahaaru": ("COMPOUND", 16), "padihedu": ("COMPOUND", 17), "paddenimidi": ("COMPOUND", 18),
    "pandommidi": ("COMPOUND", 19),
    "iravai": ("TENS", 20), "muppai": ("TENS", 30), "nalabhai": ("TENS", 40),
    "nalabai": ("TENS", 40), "yabhai": ("TENS", 50), "yabai": ("TENS", 50),
    "aravai": ("TENS", 60), "debbai": ("TENS", 70), "enabhai": ("TENS", 80),
    "yenabhai": ("TENS", 80), "enabai": ("TENS", 80), "tombhai": ("TENS", 90),
    "thombai": ("TENS", 90), "tombai": ("TENS", 90),
    "vanda": ("HUNDRED", 100), "vandala": ("HUNDRED", 100),
    "nooru": ("HUNDRED", 100), "noota": ("HUNDRED", 100), "nuta": ("HUNDRED", 100),
}

# Ordinals (especially pregnancy months 1st - 9th across English, Hindi, Telugu)
ORDINAL_REPLACEMENTS: List[Tuple[str, str]] = [
    # English ordinals
    ("first", "1st"), ("second", "2nd"), ("third", "3rd"), ("fourth", "4th"),
    ("fifth", "5th"), ("sixth", "6th"), ("seventh", "7th"), ("eighth", "8th"),
    ("ninth", "9th"),
    # Hindi & Hinglish ordinals
    ("pehla", "1st"), ("pahla", "1st"), ("पहला", "1st"),
    ("doosra", "2nd"), ("dusra", "2nd"), ("दूसरा", "2nd"),
    ("teesra", "3rd"), ("tisra", "3rd"), ("तीसरा", "3rd"),
    ("chautha", "4th"), ("चौथा", "4th"),
    ("paanchva", "5th"), ("panchva", "5th"), ("पांचवां", "5th"), ("पांचवा", "5th"), ("पाँचवाँ", "5th"),
    ("chhatha", "6th"), ("chatha", "6th"), ("छठा", "6th"), ("छठवां", "6th"),
    ("saatva", "7th"), ("satva", "7th"), ("satwan", "7th"), ("सातवां", "7th"), ("सातवा", "7th"), ("सातवाँ", "7th"),
    ("aathva", "8th"), ("athva", "8th"), ("aathwan", "8th"), ("आठवां", "8th"), ("आठवा", "8th"), ("आठवाँ", "8th"),
    ("nauva", "9th"), ("nauwan", "9th"), ("नौवां", "9th"), ("नौवा", "9th"),
    # Telugu & Tenglish ordinals
    ("modati", "1st"), ("మొదటి", "1st"), ("ఒకటవ", "1st"),
    ("rendava", "2nd"), ("రెండవ", "2nd"), ("రెండో", "2nd"),
    ("moodava", "3rd"), ("మూడవ", "3rd"), ("మూడో", "3rd"),
    ("naalugava", "4th"), ("నాలుగవ", "4th"), ("నాలుగో", "4th"),
    ("aidava", "5th"), ("ayidava", "5th"), ("ఐదవ", "5th"), ("ఐదో", "5th"),
    ("aarava", "6th"), ("arava", "6th"), ("ఆరవ", "6th"), ("ఆరో", "6th"),
    ("yedava", "7th"), ("edava", "7th"), ("ఏడవ", "7th"), ("ఏడో", "7th"),
    ("enimidava", "8th"), ("yenimidava", "8th"), ("ఎనిమిదవ", "8th"), ("ఎనిమిదో", "8th"),
    ("tommidava", "9th"), ("తొమ్మిదవ", "9th"), ("తొమ్మిదో", "9th"),
]

# Phrase & dialect normalizations (applied before extraction)
PHRASE_REPLACEMENTS: List[Tuple[str, str]] = [
    # Safe Hindi "do sau" -> 200
    ("do sau", "200"),
    # Clinical term aliases & Indian-accent ASR confusions
    ("blood pressure", "bp"),
    ("ब्लड प्रेशर", "bp"),
    ("బ్లడ్ ప్రెషర్", "bp"),
    ("రక్తపోటు", "bp"),
    ("bee-pee", "bp"),
    ("bee pee", "bp"),
    ("bi pi", "bp"),
    ("b.p.", "bp"),
    ("b p", "bp"),
    ("b/p", "bp"),
    ("v.p.", "bp"),
    ("beepi", "bp"),
    ("बीपी", "bp"),
    ("बी पी", "bp"),
    ("वीपी", "bp"),
    ("पीपी", "bp"),
    ("బీపీ", "bp"),
    ("బిపి", "bp"),
    ("బీపి", "bp"),
    ("బి పి", "bp"),
    ("బీ పి", "bp"),
    ("వీపీ", "bp"),
    ("ప్రెషర్", "bp"),
    ("प्रेशर", "bp"),
    # Ward variants
    ("వార్డు", "ward"),
    ("వార్డ్", "ward"),
    ("वार्ड", "ward"),
    ("वर्ड", "ward"),
    # Pregnancy month variants
    ("నెలలు", "month"),
    ("నెలల", "month"),
    ("నెల", "month"),
    ("మంత్", "month"),
    ("महीना", "month"),
    ("महीने", "month"),
    ("माह", "month"),
    ("mahina", "month"),
    ("mahine", "month"),
    ("nela", "month"),
    ("nelalu", "month"),
    # Weight & kilo variants
    ("బరువు", "weight"),
    ("వెయిట్", "weight"),
    ("वजन", "weight"),
    ("वेट", "weight"),
    ("wajan", "weight"),
    ("vajan", "weight"),
    ("కిలోలు", "kg"),
    ("కిలో", "kg"),
    ("కేజీలు", "kg"),
    ("కేజీ", "kg"),
    ("किलोग्राम", "kg"),
    ("किलो", "kg"),
    ("केजी", "kg"),
    ("kilograms", "kg"),
    ("kilogram", "kg"),
    ("kilos", "kg"),
    ("kilo", "kg"),
    ("kgs", "kg"),
    # Hemoglobin variants
    ("హీమోగ్లోబిన్", "hemoglobin"),
    ("హెచ్ బి", "hemoglobin"),
    ("హెచ్బీ", "hemoglobin"),
    ("हिमोग्लोबिन", "hemoglobin"),
    ("एचबी", "hemoglobin"),
    ("h.b.", "hemoglobin"),
]

# Single-token ASCII ASR mishearings mapped carefully in context
ASCII_CONTEXT_FIXES: List[Tuple[str, str]] = [
    (r"\b(vp|pp|bb|beeping)\b", "bp"),
    (r"\b(word|world|vard|vaad)\b(?=\s*(?:no\.?|number)?\s*\d)", "ward"),
    (r"\b(wait|wate|vait|rate)\b(?=\s*(?:is|hai|undi)?\s*\d)", "weight"),
    (r"\b(mont|manth|mants)\b", "month"),
    (r"\bdo\b(?=\s*(?:kg|month))", "2"),
    (r"(?<=ward\s)\bdo\b", "2"),
]

SYMPTOM_PATTERNS: Dict[str, List[str]] = {
    "Swelling in feet/face": [
        r"swelling", r"swollen", r"swell", r"edema", r"oedema",
        r"sujan", r"soojan", r"sujjan", r"सूजन", r"सूज", r"फूल",
        r"vaapu", r"vapu", r"vappu", r"వాపు", r"వాచింది", r"ఉబ్బరం",
    ],
    "Severe headache": [
        r"headache", r"head\s*ache", r"migraine",
        r"sar\s*dard", r"sir\s*dard", r"matha\s*dard", r"सिर\s*दर्द", r"सर\s*दर्द",
        r"talanoppi", r"tala\s*noppi", r"తలనొప్పి", r"తల\s*నొప్పి",
    ],
    "Blurred vision": [
        r"blur", r"vision", r"dhundhla", r"dhundla", r"धुंधला", r"धुंधली",
        r"masaka", r"మసక", r"కళ్ళు\s*మసక", r"కళ్లు\s*మసక",
    ],
    "Dizziness / weakness": [
        r"dizz", r"giddiness", r"weakness", r"fatigue",
        r"chakkar", r"chakar", r"चक्कर", r"kamzori", r"कमजोरी",
        r"tala\s*tirug", r"తల\s*తిరుగు", r"తలతిరగ", r"neerasam", r"నీరసం",
    ],
    "Vaginal bleeding": [
        r"bleed", r"bliding", r"spotting",
        r"khoon", r"खून", r"रक्तस्राव",
        r"raktam", r"రక్తస్రావం", r"రక్తం\s*పడు", r"బ్లీడింగ్",
    ],
    "Fever": [
        r"fever", r"feaver", r"high\s*temp",
        r"bukhar", r"bukhaar", r"बुखार", r"ज्वर",
        r"jwaram", r"జ్వరం",
    ],
    "Missed supplements": [
        r"missed\s*(?:iron|tablet|supplement|goli|calcium)",
        r"goli\s*nahi\s*(?:khayi|li|di)",
        r"गोली\s*नहीं",
        r"maatralu\s*(?:vesukoledu|tinaledu)",
        r"మాత్రలు\s*(?:వేసుకోలేదు|తినలేదు)",
    ],
}

MEDICINE_PATTERNS: Dict[str, List[str]] = {
    "Iron & Folic Acid (IFA) tablets": [
        r"iron", r"iran", r"aayran", r"\bifa\b", r"folic",
        r"आयरन", r"फोलिक", r"ఐరన్", r"ఫోలిక్", r"ఇనుము",
    ],
    "Calcium tablets": [
        r"calcium", r"kalsiam", r"calsium",
        r"कैल्शियम", r"కాల్షియం", r"కాల్షియమ్",
    ],
    "TT Injection": [
        r"\btt\b", r"tetanus", r"injection", r"teeka", r"tika",
        r"टीका", r"इंजेक्शन", r"టీకా", r"ఇంజెక్షన్",
    ],
}

# Known Hindi/Telugu/accented aliases for seeded mock patients
PATIENT_SCRIPT_ALIASES: Dict[str, str] = {
    "सुनीता": "Sunita Devi",
    "सुनीता देवी": "Sunita Devi",
    "సునీత": "Sunita Devi",
    "సునీతా": "Sunita Devi",
    "సునీతా దేవి": "Sunita Devi",
    "suneetha": "Sunita Devi",
    "sunitha": "Sunita Devi",
    "लक्ष्मी": "Lakshmi Rao",
    "लक्ष्मी राव": "Lakshmi Rao",
    "లక్ష్మి": "Lakshmi Rao",
    "లక్ష్మీ": "Lakshmi Rao",
    "లక్ష్మీ రావు": "Lakshmi Rao",
    "lakshmee": "Lakshmi Rao",
    "laxmi": "Lakshmi Rao",
    "कविता": "Kavita Bai",
    "कविता बाई": "Kavita Bai",
    "కవిత": "Kavita Bai",
    "కవితా": "Kavita Bai",
    "కవితా బాయి": "Kavita Bai",
    "kavitha": "Kavita Bai",
}

# Fuzzy fallback dictionary for heavily accented ASCII clinical keywords
FUZZY_CLINICAL_TERMS: Dict[str, str] = {
    "weight": "weight",
    "pressure": "bp",
    "swelling": "swelling",
    "headache": "headache",
    "calcium": "calcium",
    "hemoglobin": "hemoglobin",
    "bleeding": "bleeding",
    "dizziness": "dizziness",
    "fever": "fever",
}


def _split_indic_joined_numbers(text: str) -> str:
    """Split commonly joined Telugu/Hindi hundred prefixes (e.g., నూటనలభై -> నూట నలభై)."""
    text = re.sub(r"నూట(?=\S)", "నూట ", text)
    text = re.sub(r"వందల(?=\S)", "వందల ", text)
    return text


def convert_spoken_numbers(text: str) -> str:
    """Convert English, Hindi, and Telugu spoken number phrases into ASCII digits."""
    text = _split_indic_joined_numbers(text)
    raw_tokens = re.split(r"(\s+|[/,;:!?()\"'])", text)

    out: List[str] = []
    current: Optional[int] = None
    has_hundred = False
    has_tens = False
    has_unit_after_tens = False
    pending_space = ""

    def flush_number() -> None:
        nonlocal current, has_hundred, has_tens, has_unit_after_tens
        if current is not None:
            out.append(str(current))
            current = None
            has_hundred = False
            has_tens = False
            has_unit_after_tens = False

    i = 0
    n = len(raw_tokens)
    while i < n:
        tok = raw_tokens[i]
        if not tok:
            i += 1
            continue

        if tok.isspace():
            if current is not None:
                pending_space = tok
            else:
                out.append(tok)
            i += 1
            continue

        clean = tok.strip(".,;:!?\"'()")
        suffix_punct = tok[len(clean):] if tok.startswith(clean) else ""

        # Allow "and" / "aur" / "और" inside "one hundred and forty five"
        if clean in {"and", "aur", "और"} and current is not None and has_hundred and not has_tens:
            j = i + 1
            while j < n and raw_tokens[j].isspace():
                j += 1
            if j < n and raw_tokens[j].strip(".,;:!?\"'()") in NUMBER_WORDS:
                i += 1
                continue

        num_info = NUMBER_WORDS.get(clean)
        if num_info is not None:
            kind, val = num_info
            if kind == "HUNDRED":
                if current is None:
                    current = 100
                elif 1 <= current <= 9:
                    current = current * 100
                else:
                    flush_number()
                    out.append(pending_space or " ")
                    current = 100
                has_hundred = True
                has_tens = False
                has_unit_after_tens = False
            elif kind == "TENS":
                if current is None:
                    current = val
                    has_tens = True
                elif has_hundred and not has_tens and not has_unit_after_tens:
                    current += val
                    has_tens = True
                elif not has_hundred and not has_tens and 1 <= current <= 2:
                    # Indian English shorthand: "one forty" -> 140, "two ten" -> 210
                    current = current * 100 + val
                    has_hundred = True
                    has_tens = True
                else:
                    flush_number()
                    out.append(pending_space or " ")
                    current = val
                    has_hundred = False
                    has_tens = True
                    has_unit_after_tens = False
            elif kind == "COMPOUND":
                if current is None:
                    current = val
                    has_tens = True
                    has_unit_after_tens = True
                elif has_hundred and not has_tens and not has_unit_after_tens:
                    current += val
                    has_tens = True
                    has_unit_after_tens = True
                elif not has_hundred and not has_tens and 1 <= current <= 2:
                    current = current * 100 + val
                    has_hundred = True
                    has_tens = True
                    has_unit_after_tens = True
                else:
                    flush_number()
                    out.append(pending_space or " ")
                    current = val
                    has_hundred = False
                    has_tens = True
                    has_unit_after_tens = True
            else:  # UNIT (0-9)
                if current is None:
                    current = val
                elif has_tens and not has_unit_after_tens and val >= 1:
                    current += val
                    has_unit_after_tens = True
                elif has_hundred and not has_tens and not has_unit_after_tens:
                    current += val
                    has_unit_after_tens = True
                else:
                    flush_number()
                    out.append(pending_space or " ")
                    current = val
                    has_hundred = False
                    has_tens = False
                    has_unit_after_tens = False

            pending_space = ""
            if suffix_punct:
                flush_number()
                out.append(suffix_punct)
        else:
            if current is not None:
                flush_number()
                if pending_space:
                    out.append(pending_space)
                    pending_space = ""
            out.append(tok)

        i += 1

    flush_number()
    return "".join(out)


def _apply_fuzzy_clinical_corrections(text: str) -> str:
    """Correct heavily accented ASCII clinical words (e.g., 'sweling' -> 'swelling')."""
    vocab = list(FUZZY_CLINICAL_TERMS.keys())
    tokens = text.split(" ")
    fixed: List[str] = []
    for tok in tokens:
        if tok.isascii() and tok.isalpha() and len(tok) >= 5 and tok not in FUZZY_CLINICAL_TERMS:
            match = difflib.get_close_matches(tok, vocab, n=1, cutoff=0.82)
            if match:
                fixed.append(FUZZY_CLINICAL_TERMS[match[0]])
                continue
        fixed.append(tok)
    return " ".join(fixed)


def normalize_text(raw: str) -> str:
    text = raw.translate(UNICODE_DIGITS).lower().strip()

    # 1. Replace ordinals (e.g. "seventh" / "सातवां" / "ఏడవ" -> "7th")
    for src, dst in ORDINAL_REPLACEMENTS:
        if src.isascii():
            text = re.sub(rf"\b{re.escape(src)}\b", dst, text)
        else:
            text = text.replace(src, dst)

    # 2. Replace clinical phrases & native-script labels
    for src, dst in PHRASE_REPLACEMENTS:
        if src.isascii():
            text = re.sub(rf"\b{re.escape(src)}\b", dst, text)
        else:
            text = text.replace(src, dst)

    # 3. Convert spoken numbers in English, Hindi, and Telugu into ASCII digits
    text = convert_spoken_numbers(text)

    # 4. Join spoken decimals ("7 point 5" / "54 पॉइंट 5" / "54 పాయింట్ 5" -> "54.5")
    text = re.sub(
        r"(\d+)\s+(?:point|dot|पॉइंट|दशमलव|పాయింట్)\s+(\d+)",
        r"\1.\2",
        text,
    )

    # 5. Normalize "by" variants ONLY when sitting between two numbers (protects "Kavita Bai")
    text = re.sub(
        r"(\d+)\s*(?:by|buy|bye|bai|bhai|over|bata|to|x|\*|×|बटा|बाय|बाई|भाई|बाए|బై|బాయ్|బయ్|ఓవర్)\s*(\d+)",
        r"\1 by \2",
        text,
    )

    # 6. Fix common Indian-accent ASR confusions in context
    for pat, repl in ASCII_CONTEXT_FIXES:
        text = re.sub(pat, repl, text)

    # 7. Join digit-by-digit BP speech ("bp 1 4 5 by 9 5" -> "bp 145 by 95")
    text = re.sub(
        r"\bbp\s+(?:is|hai|undi)?\s*(\d)\s+(\d)\s+(\d)\s*(?:by|/)\s*(\d)\s+(\d)\b",
        r"bp \1\2\3 by \4\5",
        text,
    )
    text = re.sub(
        r"\bbp\s+(?:is|hai|undi)?\s*(\d)\s+(\d)\s+(\d)\s+(\d)\s+(\d)\b",
        r"bp \1\2\3 by \4\5",
        text,
    )

    # 8. Fuzzy-correct heavily accented English clinical keywords
    text = re.sub(r"\s+", " ", text).strip()
    text = _apply_fuzzy_clinical_corrections(text)
    return text


def match_patient(
    raw_text: str,
    norm_text: str,
    known_patients: List[Dict[str, Any]],
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Match spoken transcript against known patients, or extract an unknown name."""
    raw_lower = raw_text.lower()

    # 1. Script & pronunciation alias lookup (Devanagari / Telugu / accented spellings)
    for alias, canonical_name in PATIENT_SCRIPT_ALIASES.items():
        if alias in raw_text or alias in raw_lower:
            for p in known_patients:
                if p["name"].lower() == canonical_name.lower():
                    return p, p["name"]

    # 2. Direct substring match on full or first name
    for p in known_patients:
        full_lower = p["name"].lower()
        first_lower = full_lower.split()[0]
        if full_lower in norm_text or re.search(rf"\b{re.escape(first_lower)}\b", norm_text):
            return p, p["name"]

    # 3. Fuzzy token match for accented spelling (e.g., "Suneeta", "Kavitha", "Laksmi")
    tokens = re.findall(r"[a-z]{4,}", norm_text)
    for p in known_patients:
        first_lower = p["name"].lower().split()[0]
        close = difflib.get_close_matches(first_lower, tokens, n=1, cutoff=0.72)
        if close:
            return p, p["name"]

    # 4. Heuristic extraction of a new/unknown patient name at start (Latin, Hindi, or Telugu)
    name_match = re.match(
        r"^\s*([^\s,0-9]+(?:\s+[^\s,0-9]+)?)\s*(?:,|ward|वार्ड|వార్డు|వార్డ్|\d)",
        raw_text.strip(),
        flags=re.IGNORECASE,
    )
    if name_match:
        candidate = name_match.group(1).strip()
        stop_words = {
            "ward", "weight", "bp", "vp", "normal", "nahi", "haan",
            "kaadu", "avunu", "patient", "बीपी", "బీపీ", "वार्ड", "వార్డు",
        }
        first_word = candidate.split()[0].lower()
        if first_word not in stop_words:
            return None, candidate.title() if candidate.isascii() else candidate

    return None, None


def extract_clinical_fields(
    transcript: str,
    known_patients: List[Dict[str, Any]],
    existing_draft: Optional[Dict[str, Any]] = None,
    correction_mode: bool = False,
) -> Dict[str, Any]:
    """Extract structured clinical JSON from spoken Hindi/Telugu/Hinglish/Tenglish text."""
    norm = normalize_text(transcript)

    # Start from existing draft if doing a single-field voice correction
    if correction_mode and existing_draft:
        data = {
            "patient_id": existing_draft.get("patient_id"),
            "patient_name": existing_draft.get("patient_name"),
            "patient_matched": existing_draft.get("patient_matched", False),
            "ward": existing_draft.get("ward"),
            "pregnancy_month": existing_draft.get("pregnancy_month"),
            "weight_kg": existing_draft.get("weight_kg"),
            "bp_systolic": existing_draft.get("bp_systolic"),
            "bp_diastolic": existing_draft.get("bp_diastolic"),
            "hemoglobin": existing_draft.get("hemoglobin"),
            "symptoms": list(existing_draft.get("symptoms") or []),
            "medicines_given": list(existing_draft.get("medicines_given") or []),
        }
    else:
        matched_patient, extracted_name = match_patient(transcript, norm, known_patients)
        data = {
            "patient_id": matched_patient["id"] if matched_patient else None,
            "patient_name": matched_patient["name"] if matched_patient else extracted_name,
            "patient_matched": matched_patient is not None,
            "ward": matched_patient["ward"] if matched_patient else None,
            "pregnancy_month": matched_patient["pregnancy_month"] if matched_patient else None,
            "weight_kg": None,
            "bp_systolic": None,
            "bp_diastolic": None,
            "hemoglobin": None,
            "symptoms": [],
            "medicines_given": [],
        }

    # Extract Ward (e.g., "ward 4", "ward number 4", "4 ward")
    ward_match = re.search(r"ward\s*(?:number|no\.?|నెంబర్|नंबर)?\s*(\d{1,2})", norm)
    if not ward_match:
        ward_match = re.search(r"(\d{1,2})\s*ward\b", norm)
    if ward_match:
        data["ward"] = f"Ward {ward_match.group(1)}"

    # Extract Pregnancy Month (e.g., "7th month", "7 month", "month 7")
    month_match = re.search(r"(\d{1,2})(?:st|nd|rd|th)?\s*month", norm)
    if not month_match:
        month_match = re.search(r"month\s*(\d{1,2})", norm)
    if month_match:
        m_val = int(month_match.group(1))
        if 1 <= m_val <= 10:
            data["pregnancy_month"] = m_val

    # Extract Weight (kg)
    weight_match = re.search(r"weight\s*(?:is|hai|undi|lo|में)?\s*(\d{1,4}(?:\.\d+)?)", norm)
    if not weight_match:
        weight_match = re.search(r"(\d{1,4}(?:\.\d+)?)\s*kg\b", norm)
    if weight_match:
        data["weight_kg"] = float(weight_match.group(1))

    # Extract BP (supports "145 by 95", "145/95", "145 95", "145, 95", and merged "14595")
    bp_mentioned = "bp" in norm or "/" in norm or " by " in norm
    bp_match = re.search(
        r"(?:bp\s*(?:is|hai|undi|lo)?)?\s*(\d{2,4})\s*(?:/|by|-|:|,)\s*(\d{2,4})",
        norm,
    )
    if not bp_match:
        # Handle space-separated BP after "bp" (e.g., "bp 145 95")
        bp_match = re.search(
            r"\bbp\s*(?:is|hai|undi|lo)?\s*(\d{2,4})\s+(\d{2,3})\b",
            norm,
        )
    if not bp_match and correction_mode:
        # In single-field repair mode, accept bare two-number speech like "125 85"
        bp_match = re.search(r"\b(\d{2,3})\s+(\d{2,3})\b", norm)

    if bp_match:
        data["bp_systolic"] = int(bp_match.group(1))
        data["bp_diastolic"] = int(bp_match.group(2))
    elif bp_mentioned or correction_mode:
        # Handle ASR merging 3-digit systolic + 2-digit diastolic (e.g., "14595" -> 145/95)
        merged_bp = re.search(r"\b([12]\d{2})([4-9]\d)\b", norm)
        if merged_bp:
            data["bp_systolic"] = int(merged_bp.group(1))
            data["bp_diastolic"] = int(merged_bp.group(2))
        else:
            single_bp = re.search(r"(?:bp\s*(?:is|hai|undi|lo)?)?\s*(\d{2,5})", norm)
            if single_bp and (bp_mentioned or "weight" not in norm):
                data["bp_systolic"] = int(single_bp.group(1))
                data["bp_diastolic"] = None

    # Extract Hemoglobin (optional)
    hb_match = re.search(
        r"(?:hemoglobin|haemoglobin|\bhb\b)\s*(?:is|hai|undi)?\s*(\d{1,2}(?:\.\d+)?)",
        norm,
    )
    if hb_match:
        data["hemoglobin"] = float(hb_match.group(1))

    # Extract Symptoms (respect negations like "no swelling", "sujan nahi hai", "vaapu ledu")
    for label, patterns in SYMPTOM_PATTERNS.items():
        for pat in patterns:
            m = re.search(pat, norm)
            if m:
                window_start = max(0, m.start() - 22)
                window_end = min(len(norm), m.end() + 22)
                context_window = norm[window_start:window_end]
                is_negated = bool(
                    re.search(
                        r"\b(no|not|nahi|nahin|ledu|illa|without|none)\b|नहीं|లేదు|లేవు",
                        context_window,
                    )
                )
                if not is_negated and label not in data["symptoms"]:
                    data["symptoms"].append(label)
                elif is_negated and label in data["symptoms"]:
                    data["symptoms"].remove(label)
                break

    # Extract Medicines Given (skip if explicitly missed/not taken)
    if "Missed supplements" not in data["symptoms"]:
        for med_label, patterns in MEDICINE_PATTERNS.items():
            for pat in patterns:
                if re.search(pat, norm):
                    if med_label not in data["medicines_given"]:
                        data["medicines_given"].append(med_label)
                    break

    # Run clinical sanity checks on extracted vitals
    invalid_fields: List[str] = []
    validation_notes: Dict[str, str] = {}

    if data["weight_kg"] is not None:
        if not (30.0 <= data["weight_kg"] <= 120.0):
            invalid_fields.append("weight_kg")
            validation_notes["weight_kg"] = (
                f"Weight {data['weight_kg']} kg is outside plausible adult range (30–120 kg)."
            )

    sys_val = data["bp_systolic"]
    dia_val = data["bp_diastolic"]
    if sys_val is None or dia_val is None:
        invalid_fields.append("bp")
        validation_notes["bp"] = "Blood pressure is missing or incomplete."
    elif not (70 <= sys_val <= 250 and 40 <= dia_val <= 150 and sys_val > dia_val):
        invalid_fields.append("bp")
        validation_notes["bp"] = (
            f"BP {sys_val}/{dia_val} is outside plausible clinical range (Sys 70–250, Dia 40–150)."
        )

    data["invalid_fields"] = invalid_fields
    data["validation_notes"] = validation_notes
    data["raw_transcript"] = transcript
    return data