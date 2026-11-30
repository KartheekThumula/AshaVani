<p align="center">
  <img src="frontend/logo-banner.svg" width="100%" alt="AshaVani — Voice-First Maternal Triage Copilot" />
</p>

# AshaVani — Voice-First Patient Logging & Maternal Triage Copilot

AshaVani is a mobile-first, voice-driven clinical logging and maternal triage prototype built for India's 1M+ rural ASHA (Accredited Social Health Activist) workers. It converts natural spoken **Hindi, Telugu, Hinglish, Tenglish, and Indian-English** home-visit updates into structured patient records, runs deterministic preeclampsia risk triage, reads back urgent warnings aloud, and logs PHC nurse referral alerts.

**Zero API keys required:** AshaVani boots out of the box with its built-in **Offline Clinical Engine**, SQLite database, and 3 pre-seeded maternal records.

---

## System Architecture

<p align="center">
  <img src="frontend/architecture.png" width="100%" alt="AshaVani System Architecture" />
</p>

---

## Quick Start (Docker — One Command)

Make sure Docker Desktop is running, then run:

```bash
docker compose up --build
```

> **Recommended Browser:** Open **[http://localhost:8000](http://localhost:8000)** in **Microsoft Edge** for better use—Edge includes built-in natural **Hindi (`hi-IN`)** and **Telugu (`te-IN`)** neural voices for spoken clinical readback alongside smooth microphone capture. *(Google Chrome also works with automatic Indian-English voice fallback.)*

To stop the container:

```bash
docker compose down
```

> **Testing without a microphone?** Expand the **Demo Scenarios (1-Tap Simulated Voice)** drawer at the bottom of the Record tab to test Normal Visit, High-Risk Preeclampsia, Garbled BP single-field repair, Village Noise handling, and Unknown Patient creation.

---

## Local Run (Without Docker)

### Windows (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --only-binary=:all: -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

Open **[http://localhost:8000](http://localhost:8000)** in **Microsoft Edge** for the best bilingual voice and TTS experience.

---

## Environment Variables

AshaVani starts cleanly **without a `.env` file**. See `.env.example` for optional configuration:

```env
CLOUD_AI_PROVIDER=sarvam
CLOUD_AI_API_KEY=
```

When `CLOUD_AI_API_KEY` is not set, the top status banner displays:
`Cloud AI key not set — running Offline Clinical Engine (zero-key mode).`

---

## Code Architecture

### Repository Structure
```text
AshaVani/
├── Dockerfile               # Python 3.11-slim container serving FastAPI + static UI
├── docker-compose.yml       # One-command startup exposing port 8000 + SQLite volume
├── requirements.txt         # FastAPI, Uvicorn, Pydantic, python-dotenv, HTTPX
├── .env.example             # Optional cloud adapter placeholders
├── .gitignore               # Excludes .venv/, .env, local SQLite DBs, __pycache__/
├── README.md                # Setup, commands, and architecture documentation
├── backend/
│   ├── __init__.py          # Python package marker
│   ├── main.py              # FastAPI app, REST routes, static frontend serving
│   ├── database.py          # SQLite schema, auto-seeding, visits & alerts persistence
│   ├── extractor.py         # Multilingual number parser, dialect/ASR normalizer, entity extractor
│   ├── triage.py            # Deterministic Green / Amber / Red preeclampsia rules
│   ├── voice_dialog.py      # Bilingual (Hindi/Telugu) spoken readback & follow-up intent classifier
│   └── cloud_adapter.py     # Optional Sarvam/Bhashini/LLM hook with zero-key fallback
└── frontend/
    ├── index.html           # Mobile-first 3-tab shell (Record | Patients | Alerts)
    ├── styles.css           # High-contrast, single-hand mobile UI styling
    ├── app.js               # Web Speech STT/TTS, continuous capture, 7s follow-up loop, UI state
    ├── logo.svg             # Square app icon
    ├── logo-banner.svg      # Horizontal brand banner
    └── architecture.png     # System architecture diagram
```

### Module Responsibilities

| Component | Responsibility |
|---|---|
| `frontend/app.js` | Captures continuous voice via Web Speech API (`hi-IN` / `te-IN`), preserves interim transcripts across pauses, plays bilingual TTS with automatic Indian-English fallback if a device lacks a Telugu voice pack, and manages the 7-second follow-up confirmation/correction loop. |
| `backend/main.py` | Exposes REST endpoints for voice processing, follow-up replies, manual confirmation, patient lists, alerts, and health status; serves the frontend directly at `/`. |
| `backend/extractor.py` | Converts spoken numbers across English, Hindi (Devanagari + Hinglish), and Telugu (Telugu script + Tenglish) into digits; normalizes regional accents and ASR mishearings (`VP`→`BP`, `wait`→`weight`, merged `14595`→`145/95`); extracts vitals, symptoms (respecting negations), and medicines; runs clinical sanity checks (weight 30–120 kg, systolic 70–250, diastolic 40–150). |
| `backend/triage.py` | Evaluates extracted vitals using deterministic clinical thresholds: **RED** (BP ≥ 140/90, swelling + headache/blurred vision, Hb < 7, or bleeding), **AMBER** (BP 130–139/85–89, isolated swelling, missed supplements, fever/dizziness), **GREEN** (normal), or **PENDING_REVIEW** (invalid/missing vital). |
| `backend/voice_dialog.py` | Generates natural Hindi and Telugu spoken responses with English subtitles, detects follow-up intents (`confirm`, `correct`, `unclear`), and produces single-field repair prompts without forcing the worker to re-record the full visit. |
| `backend/database.py` | Initializes SQLite (`patients`, `visits`, `alerts`), pre-seeds 3 mock patients (*Sunita Devi*, *Lakshmi Rao*, *Kavita Bai*), updates patient risk summaries, and logs simulated WhatsApp/SMS PHC nurse referrals with 48-hour follow-up reminders. |
| `backend/cloud_adapter.py` | Provides a clean provider interface for swapping in Sarvam AI, Bhashini, or cloud LLMs in production while reporting zero-key offline status when no key is configured. |

### End-to-End Voice Flow
1. **Capture:** The ASHA worker selects **हिंदी** or **తెలుగు**, taps the mic, speaks the patient update naturally, and taps **Tap to Finish**.
2. **Noise & Confidence Gate:** `POST /api/voice/process` rejects low-confidence audio (`< 0.55`), triggers a yellow warning ring, and asks the worker to speak closer instead of guessing vitals.
3. **Extraction & Sanity Checks:** `extractor.py` parses code-mixed speech into structured fields. If BP or weight is missing or implausible, only that field highlights orange and AshaVani asks to repeat just that vital.
4. **Deterministic Triage & Spoken Readback:** `triage.py` classifies risk locally and `voice_dialog.py` speaks back the summary and warning aloud with English subtitles.
5. **Voice Confirmation or Single-Field Repair:** The mic reopens for 7 seconds (`POST /api/voice/followup`). Saying *"Haan, bhej do"* / *"Avunu, pampu"* saves the visit and dispatches a PHC alert to the **Alerts** tab; saying *"Nahi, BP 125 by 85"* updates only BP and recalculates risk live.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serves the AshaVani mobile web interface |
| `GET` | `/api/health` | Returns service health and Offline/Cloud AI engine status |
| `GET` | `/api/patients` | Lists registered mothers ordered by risk level with recent visits |
| `GET` | `/api/alerts` | Lists logged PHC nurse referral alerts and 48-hour follow-up schedules |
| `POST` | `/api/voice/process` | Processes initial spoken visit transcript into draft record, triage, and readback |
| `POST` | `/api/voice/followup` | Handles voice confirmation, new patient creation, or single-field vital correction |
| `POST` | `/api/visits/confirm` | Manual button backup to save a validated draft and optionally send a PHC alert |