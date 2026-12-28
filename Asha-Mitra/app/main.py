import logging
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router as api_router

logging.basicConfig(level=logging.INFO)

# main.py "app" folder ke andar hai, isliye parent.parent = project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = PROJECT_ROOT / "templates"
STATIC_DIR = PROJECT_ROOT / "static"
TEMPLATE_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="ASHA Mitra AI",
    description="Multilingual healthcare awareness assistant for ASHA workers in India.",
    version="2.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # deploy karte waqt apna domain likhein
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# /api/health aur /api/languages sirf routes.py mein hain (duplicate hata diye)
app.include_router(api_router)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def home():
    index_file = TEMPLATE_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="templates/index.html not found.")
    return FileResponse(index_file)


@app.get("/health")
def application_health():
    return {
        "success": True,
        "project": "ASHA Mitra AI",
        "status": "online",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api")
def api_information():
    return {
        "success": True,
        "project": "ASHA Mitra AI",
        "version": app.version,
        "documentation": "/docs",
        "health": "/api/health",
    }
