
import os
import logging
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cdz-assistant")

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "miniapp"


class SolveRequest(BaseModel):
    task: str = Field(min_length=5, max_length=10000)


async def telegram_api(method: str, payload: dict):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        logger.error("Telegram token is missing")
        return None

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                f"https://api.telegram.org/bot{token}/{method}",
                json=payload,
            )
            if not response.is_success:
                logger.error("Telegram API error: HTTP %s", response.status_code)
                return None
            return response.json()
    except httpx.HTTPError as error:
        logger.error("Telegram connection error: %s", type(error).__name__)
        return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    webhook_url = os.getenv("WEBHOOK_URL")
    secret = os.getenv("WEBHOOK_SECRET")

    if webhook_url and secret:
        result = await telegram_api(
            "setWebhook",
            {"url": webhook_url, "secret_token": secret},
        )
        if result and result.get("ok"):
            logger.info("Telegram webhook configured")
        else:
            logger.error("Telegram webhook was not configured")

    yield


app = FastAPI(title="CDZ Assistant", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok", "app": "cdz-assistant"}


@app.post("/api/solve")
async def solve_task(payload: SolveRequest):
    task = payload.task.strip()

    if len(task) < 5:
        raise HTTPException(
            status_code=422,
            detail="Добавь полное условие задания.",
        )

    logger.info("Task received: %s characters", len(task))

    return {
        "ok": True,
        "status": "received",
        "message": (
            "Сервер получил условие задания. "
            "Связь с приложением работает. "
            "Модуль ИИ для решения пока не подключён."
        ),
    }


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
        reply = "Привет! Открой приложение и пришли условие задания."
    else:
        reply = "Сообщение получил! Отправляй задания через Mini App."

    await telegram_api(
        "sendMessage",
        {"chat_id": chat["id"], "text": reply},
    )
    return {"ok": True}


app.mount(
    "/assets",
    StaticFiles(directory=WEB_DIR),
    name="assets",
)


@app.get("/")
async def home():
    return FileResponse(WEB_DIR / "index.html")
