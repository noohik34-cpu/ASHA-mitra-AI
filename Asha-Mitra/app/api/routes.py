import os

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from sarvamai import SarvamAI

load_dotenv()

router = APIRouter(prefix="/api", tags=["ASHA Mitra AI"])

API_KEY = os.getenv("SARVAM_API_KEY")

client = SarvamAI(
    api_subscription_key=API_KEY
) if API_KEY else None


# -------------------------------
# LANGUAGE SUPPORT
# -------------------------------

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
    "or-IN": "Odia",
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


# -------------------------------
# REQUEST MODELS
# -------------------------------

class ChatRequest(BaseModel):
    message: str
    language: str = "hi-IN"


class TTSRequest(BaseModel):
    text: str
    language_code: str = "hi-IN"


# -------------------------------
# CHAT API
# -------------------------------

@router.post("/chat")
def chat(request: ChatRequest):

    if not client:
        raise HTTPException(
            status_code=500,
            detail="Sarvam API key not configured."
        )

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Please enter your question."
        )

    language = LANGUAGE_NAMES.get(request.language)

    if not language:
        raise HTTPException(
            status_code=400,
            detail="Unsupported language."
        )

    try:
        result = client.chat.completions_v2(
            model="sarvam-105b-conversations",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are ASHA Mitra AI, a safe multilingual "
                        "community healthcare assistant in India. "
                        f"Always respond in {language}. "
                        "Use simple language suitable for ASHA workers. "
                        "Provide reliable healthcare awareness information. "
                        "Never diagnose diseases or prescribe medicines. "
                        "For emergencies, recommend immediate professional "
                        "medical assistance. Encourage users to follow "
                        "official Indian health guidelines."
                    )
                },
                {
                    "role": "user",
                    "content": message
                }
            ]
        )

        answer = result.choices[0].message.content

        return {
            "success": True,
            "response": answer or "Please try again.",
            "language": request.language
        }

    except Exception as e:
        print("Sarvam Chat Error:", str(e))
        raise HTTPException(
            status_code=502,
            detail="AI service temporarily unavailable."
        )


# -------------------------------
# SAARAS V4 - SPEECH TO TEXT
# -------------------------------

@router.post("/speech-to-text")
def speech_to_text(audio: UploadFile = File(...)):

    if not client:
        raise HTTPException(
            status_code=500,
            detail="Sarvam API key missing."
        )

    if not audio.filename:
        raise HTTPException(
            status_code=400,
            detail="Please upload an audio file."
        )

    allowed = {
        "audio/wav",
        "audio/x-wav",
        "audio/mpeg",
        "audio/mp3",
        "audio/webm",
        "audio/ogg",
        "audio/mp4",
        "audio/flac",
        "video/mp4"
    }

    if audio.content_type not in allowed:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format."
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
        print("Saaras Error:", str(e))
        raise HTTPException(
            status_code=502,
            detail="Speech recognition failed."
        )

    finally:
        audio.file.close()


# -------------------------------
# BULBUL V4 - TEXT TO SPEECH
# -------------------------------

@router.post("/text-to-speech")
def text_to_speech(request: TTSRequest):

    if not client:
        raise HTTPException(
            status_code=500,
            detail="Sarvam API key missing."
        )

    text = request.text.strip()
    language_code = request.language_code

    if not text or len(text) > 2500:
        raise HTTPException(
            status_code=400,
            detail="Text must contain 1-2500 characters."
        )

    supported = {
        "hi-IN", "en-IN", "bn-IN", "gu-IN",
        "kn-IN", "ml-IN", "mr-IN", "od-IN",
        "pa-IN", "ta-IN", "te-IN"
    }

    if language_code not in supported:
        raise HTTPException(
            status_code=400,
            detail="Unsupported TTS language."
        )

    try:
        result = client.text_to_speech.convert(
            text=text,
            model="bulbul:v4-flash",
            language_code=language_code,
            speaker="simran_en_customer"
        )

        return {
            "success": True,
            "audio_base64": result.audios[0],
            "format": "wav",
            "model": "bulbul:v4-flash"
        }

    except Exception as e:
        print("Bulbul Error:", str(e))
        raise HTTPException(
            status_code=502,
            detail="Voice generation failed."
        )
