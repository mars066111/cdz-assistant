
import os
import logging
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# Логи
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cdz-assistant")

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "miniapp"


async def telegram_api(method: str, payload: dict):
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        logger.error("TELEGRAM_BOT_TOKEN is not set")
        return None

    url = f"https://api.telegram.org/bot{token}/{method}"

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(url, json=payload)

            if not response.is_success:
                # Не выводим URL: в нём находится токен бота.
                try:
                    details = response.json()
                    description = details.get(
                        "description", "Unknown Telegram API error"
                    )
                except ValueError:
                    description = response.text[:300]

                logger.error(
                    "Telegram API %s failed: HTTP %s: %s",
                    method,
                    response.status_code,
                    description,
                )
                return None

            return response.json()

    except httpx.HTTPError as error:
        logger.error(
            "Telegram API %s connection error: %s",
            method,
            type(error).__name__,
        )
        return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    webhook_url = os.getenv("WEBHOOK_URL")
    secret = os.getenv("WEBHOOK_SECRET")

    if webhook_url and secret:
        result = await telegram_api(
            "setWebhook",
            {
                "url": webhook_url,
                "secret_token": secret,
            },
        )

        if result and result.get("ok"):
            logger.info("Telegram webhook configured")
        else:
            logger.error("Telegram webhook was not configured")

    else:
        logger.warning(
            "WEBHOOK_URL or WEBHOOK_SECRET is missing"
        )

    yield


app = FastAPI(
    title="CDZ Assistant",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "app": "cdz-assistant",
    }


@app.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(
        default=None
    ),
):
    secret = os.getenv("WEBHOOK_SECRET")

    if (
        not secret
        or x_telegram_bot_api_secret_token != secret
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid secret",
        )

    try:
        update = await request.json()
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON",
        )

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
            "разбора заданий. Пароли от школьного дневника "
            "не присылай."
        )

    await telegram_api(
        "sendMessage",
        {
            "chat_id": chat["id"],
            "text": reply,
        },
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
