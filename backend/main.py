from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "miniapp"

app = FastAPI(title="CDZ Assistant", version="0.1.0")


@app.get("/health")
async def health():
    return {"status": "ok", "app": "cdz-assistant"}


@app.get("/api")
async def api_info():
    return {
        "name": "CDZ Assistant",
        "message": "Учебный помощник запущен. Интеграция Telegram и AI будет добавлена отдельно.",
    }


app.mount("/assets", StaticFiles(directory=WEB_DIR), name="assets")


@app.get("/")
async def home():
    return FileResponse(WEB_DIR / "index.html")
