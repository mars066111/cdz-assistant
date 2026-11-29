import os
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "miniapp"


async def telegram_api(method: str, payload: dict):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.post(
            f"https://api.telegram.org/bot{token}/{method}",
            json=payload,
        )
        response.raise_for_status()
        return response.json()


@asynccontextmanager
async def lifespan(app: FastAPI):
    webhook_url = os.getenv("WEBHOOK_URL")
    secret = os.getenv("WEBHOOK_SECRET")

    if webhook_url and secret:
        await telegram_api(
            "setWebhook",
            {"url": webhook_url, "secret_token": secret},
        )
    yield


app = FastAPI(title="CDZ Assistant", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
):
    secret = os.getenv("WEBHOOK_SECRET")
    if not secret or x_telegram_bot_api_secret_token != secret:
        raise HTTPException(status_code=403, detail="Invalid secret")

    update = await request.json()
    message = update.get("message", {})
    text = message.get("text", "")
    chat = message.get("chat", {})

    if not text or not chat.get("id"):
        return {"ok": True}

    if text.startswith("/start"):
        reply = (
            "Привет! Я учебный помощник по ЦДЗ. "
            "Пришли условие задания — помогу разобраться!"
        )
    else:
        reply = (
            "Сообщение получил! Пока подключается функция "
            "разбора заданий. Пароли от школьного дневника не присылай."
        )

    await telegram_api(
        "sendMessage",
        {"chat_id": chat["id"], "text": reply},
    )
    return {"ok": True}


app.mount("/assets", StaticFiles(directory=WEB_DIR), name="assets")


@app.get("/")
async def home():
    return FileResponse(WEB_DIR / "index.html")
