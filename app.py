import json
import os
import time
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse
from groq import Groq
from pydantic import BaseModel, Field

RegisterType = Literal["soft_izzat", "firm_escalate", "warm_local"]
ScriptType = Literal["english", "hinglish", "devanagari"]

SYSTEM_PROMPT = """You are ToneSetu, an Indian socio-linguistic communication calibrator.
Take a raw spoken vent (Hinglish, Hindi, Marathi, or English) and rewrite it into a polite, culturally appropriate message.

Rules:
1. Preserve 100% of the factual intent, deadlines, and core request.
2. Remove anger, sarcasm, or bluntness without sounding robotic.
3. Register:
   - "soft_izzat": Warm, deferential, polite, relationship-preserving.
   - "firm_escalate": Calm, unambiguous, states deadlines/consequences clearly without rudeness.
   - "warm_local": Simple, respectful, everyday tone for domestic staff, drivers, or local vendors.
4. Script:
   - "english": Strictly pure, clean English throughout (no Hindi/Hinglish words like Namaste or ji unless asked).
   - "hinglish": Natural Roman-script Hindi-English code-mixing.
   - "devanagari": Natural Hindi in Devanagari script.

Return ONLY valid JSON:
{
  "calibrated_text": "string",
  "tone_notes": "short 1-line explanation"
}"""

CONTEXT_PRESETS = {
    "Society Secretary / Elders": ("soft_izzat", "High deference & community harmony"),
    "Manager / Client / Email": ("soft_izzat", "Polite, accountable corporate tone"),
    "Landlord / Service Escalation": ("firm_escalate", "Calm, firm boundary with clear timeline"),
    "Domestic Help / Local Vendor": ("warm_local", "Warm, simple, respectful everyday clarity"),
    "Placement Coordinator / TPO / Recruiter": ("soft_izzat", "Urgent academic/placement professionalism with zero panic"),
}

app = FastAPI(title="ToneSetu Single-Page Prototype", version="1.0.0")
BASE_DIR = Path(__file__).resolve().parent


class TransformPayload(BaseModel):
    raw_transcript: str = Field(..., min_length=1)
    recipient_context: str = Field(default="Society Secretary / Elders")
    conversation_context: str = Field(default="")
    register_mode: RegisterType = Field(default="soft_izzat", alias="register")
    script: ScriptType = Field(default="english")

    model_config = {"populate_by_name": True}


def _get_client(override_key: Optional[str]) -> Groq:
    api_key = (override_key or os.environ.get("GROQ_API_KEY") or "").strip()
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is not set. Enter your Groq API key in the UI or set GROQ_API_KEY.",
        )
    return Groq(api_key=api_key)


@app.get("/")
def serve_home() -> FileResponse:
    return FileResponse(BASE_DIR / "index.html")


@app.get("/hero.png")
def serve_hero() -> FileResponse:
    hero_path = BASE_DIR / "hero.png"
    if not hero_path.is_file():
        raise HTTPException(status_code=404, detail="Hero image not found")
    return FileResponse(hero_path)


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "key_configured": bool((os.environ.get("GROQ_API_KEY") or "").strip()),
        "stt_model": "whisper-large-v3-turbo",
        "llm_model": "openai/gpt-oss-120b",
    }


@app.post("/api/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    x_groq_api_key: Optional[str] = Header(default=None),
) -> dict:
    audio_bytes = await file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio recording.")

    client = _get_client(x_groq_api_key)
    started = time.perf_counter()
    try:
        res = client.audio.transcriptions.create(
            file=(file.filename or "voice.webm", audio_bytes),
            model="whisper-large-v3-turbo",
            response_format="verbose_json",
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Transcription failed: {exc}") from exc

    transcript = (getattr(res, "text", None) or "").strip()
    if not transcript:
        raise HTTPException(status_code=422, detail="No speech detected.")
    return {
        "transcript": transcript,
        "stt_ms": int((time.perf_counter() - started) * 1000),
    }


@app.post("/api/transform")
def transform(
    payload: TransformPayload,
    x_groq_api_key: Optional[str] = Header(default=None),
) -> dict:
    client = _get_client(x_groq_api_key)
    started = time.perf_counter()
    _, dynamic = CONTEXT_PRESETS.get(
        payload.recipient_context, ("soft_izzat", "Balanced polite communication")
    )
    user_msg = json.dumps(
        {
            "raw_transcript": payload.raw_transcript,
            "recipient_context": payload.recipient_context,
            "recent_chat_context": payload.conversation_context,
            "power_dynamic": dynamic,
            "requested_register": payload.register_mode,
            "requested_script": payload.script,
        },
        ensure_ascii=False,
    )
    try:
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg},
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Transform failed: {exc}") from exc

    raw_json = completion.choices[0].message.content if completion.choices else ""
    parsed = json.loads(raw_json or "{}")
    calibrated = str(parsed.get("calibrated_text") or "").strip()
    if not calibrated:
        raise HTTPException(status_code=502, detail="Model returned empty calibrated_text.")

    return {
        "calibrated_text": calibrated,
        "tone_notes": str(parsed.get("tone_notes") or "Calibrated for clarity and respect."),
        "transform_ms": int((time.perf_counter() - started) * 1000),
    }
