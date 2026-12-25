from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

from app.api.routes import router as api_router


# Initialize FastAPI application
app = FastAPI(
    title="ASHA Mitra AI",
    description="Multilingual Healthcare Field Assistant",
    version="1.0.0"
)

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Register chat API routes
app.include_router(api_router)


# Homepage
@app.get("/", response_class=HTMLResponse)
async def home():

    html_file = BASE_DIR / "templates" / "index.html"

    if not html_file.exists():
        return HTMLResponse(
            content="<h1>ASHA Mitra AI</h1><p>index.html not found</p>",
            status_code=404
        )

    return HTMLResponse(
        content=html_file.read_text(encoding="utf-8")
    )


# Health check API
@app.get("/health")
async def health():

    return {
        "status": "healthy",
        "application": "ASHA Mitra AI",
        "version": "1.0.0"
    }


# Application information
@app.get("/api/info")
async def app_info():

    return {
        "name": "ASHA Mitra AI",
        "description": "Multilingual Healthcare Field Assistant",
        "supported_languages": [
            "Hindi",
            "English",
            "Assamese",
            "Bengali",
            "Bodo",
            "Dogri",
            "Gujarati",
            "Kannada",
            "Kashmiri",
            "Konkani",
            "Maithili",
            "Malayalam",
            "Manipuri",
            "Marathi",
            "Nepali",
            "Odia",
            "Punjabi",
            "Sanskrit",
            "Santali",
            "Sindhi",
            "Tamil",
            "Telugu",
            "Urdu"
        ]
    }


# Welcome endpoint
@app.get("/api/welcome")
async def welcome():

    return {
        "message": "Welcome to ASHA Mitra AI!",
        "status": "Running"
    }


# Global error handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error"
        }
    )