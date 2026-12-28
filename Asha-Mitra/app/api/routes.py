import io
import logging
import os
from typing import Literal

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sarvamai import SarvamAI

load_dotenv()
logger = logging.getLogger("asha_mitra")

router = APIRouter(prefix="/api", tags=["ASHA Mitra AI"])

API_KEY = os.getenv("SARVAM_API_KEY")
client = SarvamAI(api_subscription_key=API_KEY) if API_KEY else None


# ---------------- LANGUAGE SUPPORT ----------------

LANGUAGE_NAMES = {
    "hi-IN": "Hindi",
    "en-IN": "English",
    "bn-IN": "Bengali",
    "ta-IN": "Tamil",
    "te-IN": "Telugu",
    "mr-IN": "Marathi",
    "gu-IN": "Gujarati",
    "kn-IN": "Kannada",
    "ml-IN": "Malayalam",
    "pa-IN": "Punjabi",
    "od-IN": "Odia",
    "as-IN": "Assamese",
    "ur-IN": "Urdu",
    "ne-IN": "Nepali",
    "kok-IN": "Konkani",
    "ks-IN": "Kashmiri",
    "sd-IN": "Sindhi",
    "sa-IN": "Sanskrit",
    "doi-IN": "Dogri",
    "mni-IN": "Manipuri",
    "brx-IN": "Bodo",
    "sat-IN": "Santali",
    "mai-IN": "Maithili",
}

# Bulbul (TTS) aur Mayura (translation) sirf in 11 languages ko support karte hain
CORE_LANGUAGES = {
    "hi-IN", "en-IN", "bn-IN", "ta-IN", "te-IN", "mr-IN",
    "gu-IN", "kn-IN", "ml-IN", "pa-IN", "od-IN",
}

ALLOWED_AUDIO_TYPES = {
    "audio/wav",
    "audio/x-wav",
    "audio/mpeg",
    "audio/mp3",
    "audio/webm",
    "audio/ogg",
    "audio/mp4",
    "audio/x-m4a",
    "audio/aac",
    "video/webm",
    "audio/flac",
    "application/octet-stream",
}

ALLOWED_DOCUMENT_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png",
}

TERMINAL_STATUSES = {
    "completed",
    "partially_completed",
    "failed",
    "rejected",
}


# ---------------- COMMON HELPERS ----------------

def check_client():
    if not API_KEY or client is None:
        raise HTTPException(
            status_code=500,
            detail="SARVAM_API_KEY missing. Please check your .env file."
        )


def get_field(data, *names, default=None):
    """
    Safely read a field from either a dictionary
    or an SDK response object.
    """
    for name in names:
        if isinstance(data, dict):
            value = data.get(name)
        else:
            value = getattr(data, name, None)

        if value is not None:
            return value

    return default


def get_status(value):
    """Convert SDK status values into lowercase text."""
    if value is None:
        return "unknown"

    status = str(value).strip().lower()
    status = status.split(".")[-1]

    return status.replace(" ", "_")


def extract_text(data):
    """
    Parse result: documents -> pages -> blocks -> text.
    Blocks ko reading_order ke hisaab se jodta hai.
    """
    pages_text = []
    for document in data.get("documents") or []:
        for page in document.get("pages") or []:
            blocks = sorted(
                page.get("blocks") or [],
                key=lambda b: b.get("reading_order") or 0,
            )
            text = "\n".join(
                b["text"].strip() for b in blocks if (b.get("text") or "").strip()
            )
            if text:
                pages_text.append(text)
    return "\n\n".join(pages_text)


def server_error(action, error):
    """Poora error server log mein, user ko chhota message."""
    logger.exception("%s failed", action)
    return HTTPException(
        status_code=502,
        detail=f"{action} failed ({type(error).__name__}). Check the server log.",
    )


# ---------------- REQUEST MODELS ----------------

class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    language: str = "hi-IN"
    history: list[ChatTurn] = Field(default_factory=list, max_length=6)


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2500)
    language_code: str = "hi-IN"


class TranslationRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    source_language_code: str = "hi-IN"
    target_language_code: str = "en-IN"


# ---------------- BASIC API ROUTES ----------------

@router.get("/")
def api_home():
    return {
        "success": True,
        "message": "ASHA Mitra AI API is running"
    }


@router.get("/health")
def health():
    return {
        "status": "online",
        "project": "ASHA Mitra AI",
        "sarvam_configured": bool(API_KEY)
    }


@router.get("/languages")
def get_languages():
    return {
        "total": len(LANGUAGE_NAMES),
        "languages": [
            {"code": code, "name": name, "voice": code in CORE_LANGUAGES}
            for code, name in LANGUAGE_NAMES.items()
        ]
    }


# ---------------- AI HEALTHCARE CHAT ----------------

@router.post("/chat")
def chat(request: ChatRequest):
    check_client()

    language = LANGUAGE_NAMES.get(request.language, "Hindi")

    try:
        response = client.chat.completions(
            model="sarvam-105b-conversations",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are ASHA Mitra AI, a healthcare awareness "
                        "assistant for ASHA workers in India. "
                        f"Reply in {language}, using simple language. "
                        "Provide general health awareness only. "
                        "Do not diagnose diseases or prescribe medicines. "
                        "Do not recommend starting, stopping or changing "
                        "medicines. For emergencies, advise contacting "
                        "emergency services or a qualified healthcare "
                        "professional. For danger signs (heavy bleeding, "
                        "fits, unconsciousness, breathing difficulty, a "
                        "newborn not feeding), say first to call 108 or 112. "
                        "Keep the answer short, in plain text without markdown."
                    )
                },
                *[turn.model_dump() for turn in request.history],
                {
                    "role": "user",
                    "content": request.message
                }
            ]
        )

        answer = response.choices[0].message.content

        return {
            "success": True,
            "reply": answer,
            "language": request.language,
            "model": "sarvam-105b-conversations"
        }

    except Exception as e:
        raise server_error("Chat", e)


# ---------------- SARVAM SAARAS SPEECH TO TEXT ----------------

@router.post("/speech-to-text")
def speech_to_text(
    audio: UploadFile = File(...),
    language: str = "unknown"
):
    check_client()

    content_type = (
        (audio.content_type or "")
        .lower()
        .split(";")[0]
        .strip()
    )

    if content_type not in ALLOWED_AUDIO_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Unsupported audio format. Upload WAV, MP3, WEBM or OGG."
        )

    try:
        audio_bytes = audio.file.read()

        if not audio_bytes:
            raise HTTPException(
                status_code=400,
                detail="Audio file is empty."
            )

        if len(audio_bytes) > 25 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="Audio file is too large. Maximum size is 25 MB."
            )

        audio_file = io.BytesIO(audio_bytes)
        audio_file.name = audio.filename or "recording.webm"

        response = client.speech_to_text.transcribe(
            file=audio_file,
            model="saaras:v4",
            mode="transcribe",
            language_code=language if language in LANGUAGE_NAMES else "unknown"
        )

        transcript = get_field(
            response,
            "transcript",
            default=""
        )

        return {
            "success": True,
            "transcript": transcript,
            "model": "saaras:v4"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise server_error("Speech recognition (max 30 seconds)", e)

    finally:
        audio.file.close()


# ---------------- SARVAM BULBUL TEXT TO SPEECH ----------------

@router.post("/text-to-speech")
def text_to_speech(request: TTSRequest):
    check_client()

    if request.language_code not in CORE_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail="Voice is not available for this language."
        )

    try:
        response = client.text_to_speech.convert(
            text=request.text,
            model="bulbul:v4-flash",
            language_code=request.language_code,
            speaker="simran_en_customer"
        )

        audios = get_field(response, "audios", default=[])

        if not audios:
            raise HTTPException(
                status_code=500,
                detail="Sarvam did not return audio."
            )

        return {
            "success": True,
            "audio_base64": audios[0],
            "format": "wav",
            "model": "bulbul:v4-flash"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise server_error("Text to speech", e)


# ---------------- SARVAM MAYURA TRANSLATION ----------------

@router.post("/translate")
def translate(request: TranslationRequest):
    check_client()

    if request.source_language_code not in LANGUAGE_NAMES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported source language."
        )

    if request.target_language_code not in LANGUAGE_NAMES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported target language."
        )

    if request.source_language_code == request.target_language_code:
        raise HTTPException(
            status_code=400,
            detail="Source and target language must be different."
        )

    # Mayura: 11 languages, 1000 chars. Baaki sab: sarvam-translate (formal only).
    use_mayura = (
        {request.source_language_code, request.target_language_code} <= CORE_LANGUAGES
        and len(request.text) <= 1000
    )
    model = "mayura:v1" if use_mayura else "sarvam-translate:v1"

    try:
        response = client.text.translate(
            input=request.text,
            source_language_code=request.source_language_code,
            target_language_code=request.target_language_code,
            model=model,
            mode="modern-colloquial" if use_mayura else "formal"
        )

        return {
            "success": True,
            "translated_text": get_field(response, "translated_text", default=""),
            "source_language": request.source_language_code,
            "target_language": request.target_language_code,
            "model": model
        }

    except Exception as e:
        raise server_error("Translation", e)


# ---------------- SARVAM VISION DOCUMENT SCANNER ----------------

@router.post("/vision/parse")
def parse_document(
    document: UploadFile = File(...),
    language: str = "hi-IN"
):
    check_client()

    content_type = (
        (document.content_type or "")
        .lower()
        .split(";")[0]
        .strip()
    )

    if content_type not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Please upload a PDF, JPG or PNG document."
        )

    if language not in LANGUAGE_NAMES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported document language."
        )

    try:
        content = document.file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded document is empty."
            )

        if len(content) > 100 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="Document is too large. Maximum size is 100 MB."
            )

        file_name = document.filename or "health_document.pdf"

        response = client.doc_ai.parse(
            file=[
                (
                    file_name,
                    io.BytesIO(content),
                    content_type
                )
            ],
            language=language,
            output_format="md"
        )

        # IMPORTANT FIX:
        # Some SDK responses do not contain job_status.
        # Read job_id and status safely instead of directly
        # accessing response.job_status.

        job_id = get_field(
            response,
            "job_id",
            "id"
        )

        if not job_id:
            raise HTTPException(
                status_code=502,
                detail="Sarvam Vision did not return a job ID."
            )

        job_status = get_status(
            get_field(
                response,
                "job_status",
                "status",
                default="submitted"
            )
        )

        return {
            "success": True,
            "job_id": str(job_id),
            "job_status": job_status,
            "filename": file_name,
            "message": "Document submitted successfully."
        }

    except HTTPException:
        raise

    except Exception as e:
        raise server_error("Document parsing (max 20 pages)", e)

    finally:
        document.file.close()


# ---------------- CHECK VISION PROCESSING STATUS ----------------

@router.get("/vision/status/{job_id}")
def vision_status(job_id: str):
    check_client()

    try:
        response = client.doc_ai.get_status(job_id=job_id)

        status_value = get_field(
            response,
            "job_status",
            "status",
            default="unknown"
        )

        status = get_status(status_value)

        return {
            "success": True,
            "job_id": job_id,
            "status": status,
            "completed": status in TERMINAL_STATUSES
        }

    except Exception as e:
        raise server_error("Document status check", e)


# ---------------- GET VISION DOCUMENT RESULT ----------------

@router.get("/vision/result/{job_id}")
def vision_result(job_id: str):
    check_client()

    try:
        status_response = client.doc_ai.get_status(
            job_id=job_id
        )

        status_value = get_field(
            status_response,
            "job_status",
            "status",
            default="unknown"
        )

        status = get_status(status_value)

        if status not in ("completed", "partially_completed"):

            if status in ("failed", "rejected"):
                return {
                    "success": False,
                    "status": status,
                    "message": "Document processing failed."
                }

            return {
                "success": False,
                "status": status,
                "message": (
                    "Document is still processing. "
                    "Please check again shortly."
                )
            }

        result = client.doc_ai.get_results(
            job_id=job_id
        )

        structured_result = jsonable_encoder(result)

        readable_text = extract_text(structured_result)

        return {
            "success": True,
            "status": status,
            "extracted_text": readable_text,
            "document_result": structured_result,
            "message": (
                "Text extracted successfully."
                if readable_text
                else (
                    "Processing completed, but no readable text "
                    "was found in the result."
                )
            ),
            "disclaimer": (
                "Extracted information is not a medical diagnosis. "
                "Please consult a qualified healthcare professional."
            )
        }

    except Exception as e:
        raise server_error("Document result", e)
