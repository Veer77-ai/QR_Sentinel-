from pathlib import Path
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from database import clear_history, get_recent_scans, init_db, save_scan
from ml_bridge import analyze_url_threat, decode_qr_image

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

# Ensure directories exist so FastAPI mounts cleanly even before Member 1 merges UI files
STATIC_DIR.mkdir(exist_ok=True)
TEMPLATES_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="QR_Sentinel API",
    description="Backend API for detecting Quishing and malicious URLs.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_MIME_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/webp"}


class UrlScanRequest(BaseModel):
    url: str = Field(..., min_length=1, description="The URL to analyze")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/", response_class=HTMLResponse)
async def serve_home(request: Request):
    index_file = TEMPLATES_DIR / "index.html"
    if index_file.exists():
        return templates.TemplateResponse("index.html", {"request": request})
    return JSONResponse(
        content={
            "status": "QR_Sentinel Backend API is running",
            "docs": "/docs",
            "note": "Place templates/index.html to render the full web interface.",
        }
    )


@app.post("/api/scan-qr")
async def scan_qr_endpoint(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Please upload a PNG, JPG, or WebP image.",
        )

    image_bytes = await file.read()
    if len(image_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(image_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=400, detail="File size exceeds the 5 MB limit.")

    decoded_url = decode_qr_image(image_bytes)
    if not decoded_url:
        raise HTTPException(
            status_code=400,
            detail="No readable QR code found in the uploaded image.",
        )

    result = analyze_url_threat(decoded_url)

    save_scan(
        scan_type="QR Image",
        url=result["url"],
        verdict=result["verdict"],
        confidence=result["confidence"],
        features=result["features"],
    )

    return result


@app.post("/api/scan-url")
async def scan_url_endpoint(payload: UrlScanRequest):
    clean_url = payload.url.strip()
    if not clean_url:
        raise HTTPException(status_code=400, detail="URL cannot be empty.")

    result = analyze_url_threat(clean_url)

    save_scan(
        scan_type="Direct URL",
        url=result["url"],
        verdict=result["verdict"],
        confidence=result["confidence"],
        features=result["features"],
    )

    return result


@app.get("/api/history")
async def get_history_endpoint(limit: int = 20):
    return get_recent_scans(limit=limit)


@app.delete("/api/history")
async def clear_history_endpoint():
    clear_history()
    return {"status": "cleared"}