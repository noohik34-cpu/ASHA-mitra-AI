import os

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sarvamai import SarvamAI

load_dotenv()

router = APIRouter(prefix="/api", tags=["Chat"])

API_KEY = os.getenv("SARVAM_API_KEY")

client = (
    SarvamAI(api_subscription_key=API_KEY)
    if API_KEY else None
)


class ChatRequest(BaseModel):
    message: str
    language: str = "Hindi"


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

    try:
        result = client.chat.completions_v2(
            model="sarvam-105b-conversations",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are ASHA Mitra AI, a multilingual "
                        "healthcare field assistant in India. "
                        "Respond in the user's selected language: "
                        + request.language
                        + ". Give clear, simple and safe healthcare "
                        "information. Never claim to diagnose or "
                        "prescribe medicines. For serious symptoms, "
                        "recommend immediate medical assistance. "
                        "For pregnancy and child health concerns, "
                        "provide evidence-based guidance."
                    )
                },
                {
                    "role": "user",
                    "content": message
                }
            ]
        )

        answer = result.choices[0].message.content

        if not answer:
            answer = "Please try asking your question again."

        return {
            "success": True,
            "message": message,
            "response": answer,
            "reply": answer,
            "answer": answer,
            "language": request.language
        }

    except Exception as e:
        print("Sarvam API Error:", str(e))

        raise HTTPException(
            status_code=502,
            detail="AI service temporarily unavailable."
        )