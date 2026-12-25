from pathlib import Path
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as chat_router


# ---------------------------------
# PROJECT CONFIGURATION
# ---------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = PROJECT_ROOT / "templates"
STATIC_DIR = PROJECT_ROOT / "static"

TEMPLATE_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)


# ---------------------------------
# FASTAPI APPLICATION
# ---------------------------------

app = FastAPI(
    title="ASHA Mitra AI",
    description="Multilingual AI Healthcare Assistant",
    version="1.0.0"
)


# ---------------------------------
# CORS CONFIGURATION
# ---------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------
# STATIC FILES
# ---------------------------------

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)


# ---------------------------------
# SUPPORTED LANGUAGES
# ---------------------------------

LANGUAGES = [
    {"code": "as-IN", "name": "Assamese"},
    {"code": "bn-IN", "name": "Bengali"},
    {"code": "brx-IN", "name": "Bodo"},
    {"code": "doi-IN", "name": "Dogri"},
    {"code": "en-IN", "name": "English"},
    {"code": "gu-IN", "name": "Gujarati"},
    {"code": "hi-IN", "name": "Hindi"},
    {"code": "kn-IN", "name": "Kannada"},
    {"code": "ks-IN", "name": "Kashmiri"},
    {"code": "kok-IN", "name": "Konkani"},
    {"code": "mai-IN", "name": "Maithili"},
    {"code": "ml-IN", "name": "Malayalam"},
    {"code": "mni-IN", "name": "Manipuri"},
    {"code": "mr-IN", "name": "Marathi"},
    {"code": "ne-IN", "name": "Nepali"},
    {"code": "or-IN", "name": "Odia"},
    {"code": "pa-IN", "name": "Punjabi"},
    {"code": "sa-IN", "name": "Sanskrit"},
    {"code": "sat-IN", "name": "Santali"},
    {"code": "sd-IN", "name": "Sindhi"},
    {"code": "ta-IN", "name": "Tamil"},
    {"code": "te-IN", "name": "Telugu"},
    {"code": "ur-IN", "name": "Urdu"},
]


# ---------------------------------
# HOME DASHBOARD
# ---------------------------------

@app.get("/")
async def home():

    index_file = TEMPLATE_DIR / "index.html"

    if not index_file.exists():
        raise HTTPException(
            status_code=404,
            detail="templates/index.html not found"
        )

    return FileResponse(index_file)


# ---------------------------------
# HEALTH CHECK
# ---------------------------------
@app.get("/health")
@app.get("/api/health")
async def health():

    return {
        "status": "online",
        "project": "ASHA Mitra AI",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# ---------------------------------
# LANGUAGE API
# ---------------------------------

@app.get("/api/languages")
async def get_languages():

    return {
        "total": len(LANGUAGES),
        "languages": LANGUAGES
    }


# ---------------------------------
# API STATUS
# ---------------------------------

@app.get("/api")
async def api_status():

    return {
        "project": "ASHA Mitra AI",
        "message": "Backend is running",
        "documentation": "/docs"
    }


# ---------------------------------
# SARVAM AI CHAT ROUTER
# ---------------------------------

app.include_router(chat_router)


# ---------------------------------
# RUN SERVER
# ---------------------------------

# uvicorn app.main:app --reload
