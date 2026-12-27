import os
import io

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sarvamai import SarvamAI

load_dotenv()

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
    "mai-IN": "Maithili"
}

MAYURA_LANGUAGES = {
    "hi-IN", "en-IN", "bn-IN", "ta-IN", "te-IN",
    "mr-IN", "gu-IN", "kn-IN", "ml-IN", "pa-IN", "od-IN"
}

TTS_LANGUAGES = {
    "hi-IN", "en-IN", "bn-IN", "gu-IN", "kn-IN",
    "ml-IN", "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN"
}

TERMINAL_STATUSES = {
    "completed", "partially_completed", "failed", "rejected"
}


# ---------------- REQUEST MODELS ----------------

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    language: str = "hi-IN"


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2500)
    language_code: str = "hi-IN"


class TranslationRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    source_language_code: str = "hi-IN"
    target_language_code: str = "en-IN"


# ---------------- HELPER ----------------

def check_client():
    if client is None:
        raise HTTPException(
            status_code=500,
            detail="SARVAM_API_KEY is missing. Check your .env file."
        )


# ---------------- BASIC ROUTES ----------------

@router.get("/")
def api_status():
    return {
        "success": True,
        "message": "ASHA Mitra AI API is running",
        "sarvam_connected": client is not None
    }


@router.get("/health")
def health():
    return {
        "success": True,
        "status": "healthy",
        "project": "ASHA Mitra AI"
    }


@router.get("/languages")
def get_languages():
    return {
        "success": True,
        "languages": LANGUAGE_NAMES
    }


# ---------------- 1. SARVAM CHAT ----------------

@router.post("/chat")
def chat(request: ChatRequest):
    check_client()

    if request.language not in LANGUAGE_NAMES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported language code"
        )

    language_name = LANGUAGE_NAMES[request.language]

    try:
        result = client.chat.completions_v2(
            model="sarvam-105b-conversations",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are ASHA Mitra AI, a healthcare awareness "
                        "assistant supporting ASHA workers in India. "
                        f"Respond in {language_name}. Use simple language. "
                        "Provide general health education only. "
                        "Never diagnose diseases or prescribe medicines. "
                        "For emergencies, advise immediate professional "
                        "medical help. Do not replace a qualified doctor."
                    )
                },
                {
                    "role": "user",
                    "content": request.message
                }
            ]
        )

        answer = result.choices[0].message.content

        return {
            "success": True,
            "response": answer,
            "language": request.language,
            "model": "sarvam-105b-conversations"
        }

    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


# ---------------- 2. SAARAS SPEECH TO TEXT ----------------

@router.post("/speech-to-text")
def speech_to_text(audio: UploadFile = File(...)):
    check_client()

    allowed_types = {
        "audio/wav", "audio/x-wav", "audio/mpeg",
        "audio/mp3", "audio/webm", "audio/ogg",
        "audio/mp4", "audio/flac", "video/mp4"
    }

    if audio.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format. Upload WAV, MP3, WEBM or OGG."
        )

    try:
        result = client.speech_to_text.transcribe(
            file=audio.file,
            model="saaras:v4",
            mode="transcribe"
        )

        return {
            "success": True,
            "transcript": result.transcript,
            "model": "saaras:v4"
        }

    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

    finally:
        audio.file.close()


# ---------------- 3. BULBUL TEXT TO SPEECH ----------------

@router.post("/text-to-speech")
def text_to_speech(request: TTSRequest):
    check_client()

    if request.language_code not in TTS_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail="This language is not supported by this TTS configuration."
        )

    try:
        result = client.text_to_speech.convert(
            text=request.text,
            model="bulbul:v4-flash",
            language_code=request.language_code,
            speaker="simran_en_customer"
        )

        return {
            "success": True,
            "audio_base64": result.audios[0],
            "format": "wav",
            "model": "bulbul:v4-flash"
        }

    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


# ---------------- 4. MAYURA TRANSLATION ----------------

@router.post("/translate")
def translate_text(request: TranslationRequest):
    check_client()

    if request.source_language_code not in MAYURA_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported Mayura source language."
        )

    if request.target_language_code not in MAYURA_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported Mayura target language."
        )

    try:
        result = client.text.translate(
            input=request.text,
            source_language_code=request.source_language_code,
            target_language_code=request.target_language_code,
            model="mayura:v1",
            mode="modern-colloquial"
        )

        return {
            "success": True,
            "original_text": request.text,
            "translated_text": result.translated_text,
            "source_language": request.source_language_code,
            "target_language": request.target_language_code,
            "model": "mayura:v1"
        }

    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


# ---------------- 5. SARVAM VISION DOCUMENT PARSE ----------------

@router.post("/vision/parse")
def vision_parse(
    document: UploadFile = File(...),
    language: str = "hi-IN"
):
    check_client()

    allowed_types = {
        "application/pdf",
        "image/jpeg",
        "image/png"
    }

    if document.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Upload a PDF, JPG or PNG document."
        )

    if language not in LANGUAGE_NAMES:
        raise HTTPException(
            status_code=400,
            detail="Invalid language code"
        )

    try:
        content = document.file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        if len(content) > 100 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds 100 MB"
            )

        file_stream = io.BytesIO(content)

        job = client.doc_ai.parse(
            file=[
                (
                    document.filename or "document",
                    file_stream,
                    document.content_type
                )
            ],
            language=language,
            output_format="md"
        )

        return {
            "success": True,
            "message": "Document submitted for Sarvam Vision processing.",
            "job_id": job.job_id,
            "job_status": job.status,
            "model": "Sarvam Vision via Document AI"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    finally:
        document.file.close()


# ---------------- 6. VISION JOB STATUS ----------------

@router.get("/vision/status/{job_id}")
def vision_status(job_id: str):
    check_client()

    try:
        result = client.doc_ai.get_status(job_id=job_id)

        return {
            "success": True,
            "job_id": job_id,
            "status": result.status,
            "details": jsonable_encoder(result)
        }

    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


# ---------------- 7. VISION ACTUAL DOCUMENT RESULT ----------------

@router.get("/vision/result/{job_id}")
def vision_result(job_id: str):
    check_client()

    try:
        status = client.doc_ai.get_status(job_id=job_id)

        if status.status not in TERMINAL_STATUSES:
            return {
                "success": False,
                "job_id": job_id,
                "status": status.status,
                "message": "Document abhi process ho raha hai."
            }

        if status.status in {"failed", "rejected"}:
            return {
                "success": False,
                "job_id": job_id,
                "status": status.status,
                "message": "Document processing was not successful.",
                "details": jsonable_encoder(status)
            }

        result = client.doc_ai.get_results(job_id=job_id)

        return {
            "success": True,
            "job_id": job_id,
            "status": status.status,
            "document_result": jsonable_encoder(result)
        }

    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
