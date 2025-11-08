# app/routers/telegram_webhook.py
# Purpose: Receive Telegram updates via webhook and respond with answers.

from fastapi import APIRouter, Request, Header
import httpx
from app.config import TELEGRAM_BOT_TOKEN, NGROK_PUBLIC_URL, ALLOWED_WEBHOOK_SECRET_HEADER, TELEGRAM_WEBHOOK_SECRET
from app.services.qa_service import answer_question
from app.utils.logging import logger
# from app.services.dialogue_service import continue_dialogue

router = APIRouter()

TELEGRAM_API_BASE = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

@router.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str = Header(None),
):
#    message = update["message"]["text"]
#    chat_id = update["message"]["chat"]["id"]

    if x_telegram_bot_api_secret_token != TELEGRAM_WEBHOOK_SECRET:
        logger.warning("[WEBHOOK] Invalid secret.")
        return {"ok": False}

    data = await request.json()
    logger.info(f"[WEBHOOK] Received update: {data}")


    message = None
    chat_id = None
    if "message" in data and "text" in data["message"]:
        message = data["message"]["text"]
        chat_id = data["message"]["chat"]["id"]

    if not message or not chat_id:
        return {"ok": True}

    result = answer_question(message)
    answer_text = result["answer"]
#    answer = continue_dialogue(message)


    async with httpx.AsyncClient() as client:
        await client.post(f"{TELEGRAM_API_BASE}/sendMessage", json={
            "chat_id": chat_id,
            "text": answer_text
        })
    return {"ok": True}

@router.get("/telegram/set_webhook")
async def set_webhook():
    """
    Configure Telegram webhook to point to the ngrok public URL.
    """
    import httpx
    url = f"{NGROK_PUBLIC_URL}/telegram/webhook"
    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{TELEGRAM_API_BASE}/setWebhook", json={
            "url": url,
            "secret_token": TELEGRAM_WEBHOOK_SECRET,
            "drop_pending_updates": True,
            "allowed_updates": ["message"]
        })
    return {"ok": True, "url": url}