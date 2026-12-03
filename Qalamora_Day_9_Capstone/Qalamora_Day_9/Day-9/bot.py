"""Telegram entry point for Qalamora Day 9: Telegram + Sheets + Gmail."""
from __future__ import annotations

import logging
import os
import uuid
from datetime import datetime, timezone

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from teams import handle_customer_message, handle_order
from tools import integration_status

ROOT = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(ROOT, ".env"))
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger("qalamora.telegram")

WELCOME = (
    "Hello! Welcome to Qalamora Calligraphy Studio. ✨\n\n"
    "Ask me about products, prices, custom orders, or studio policies.\n"
    "To record an order, use:\n"
    "/order Name | email@example.com | product | quantity | requested date | personalization\n\n"
    "Physical orders are pickup-only in Kakinada."
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(WELCOME)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "Send a question for customer support.\n"
        "/order Name | email | product | quantity | requested date | personalization\n"
        "/status shows whether integrations are configured."
    )


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    status = integration_status()
    lines = [f"{name.replace('_', ' ').title()}: {'configured' if ready else 'not configured'}"
             for name, ready in status.items()]
    await update.effective_message.reply_text("Integration status (no secrets shown):\n" + "\n".join(lines))


async def order_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = " ".join(context.args).strip()
    parts = [part.strip() for part in raw.split("|")]
    if len(parts) != 6 or any(not part for part in parts[:5]):
        await update.effective_message.reply_text(
            "Order format:\n/order Name | email@example.com | product | quantity | requested date | personalization"
        )
        return
    name, email, product, quantity, requested_date, personalization = parts
    order = {
        "request_id": str(uuid.uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "customer_name": name,
        "email": email,
        "product": product,
        "quantity": quantity,
        "requested_date": requested_date,
        "personalized_text": personalization,
        "status": "new - owner review required",
        "source": "Telegram",
    }
    result = handle_order(order)
    await update.effective_message.reply_text(result)


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message.text or ""
    # Keep the Telegram event loop responsive while the LLM responds.
    from telegram.ext import Application
    reply = await context.application.run_async(handle_customer_message, message) if hasattr(context.application, "run_async") else None
    if reply is None:
        import asyncio
        reply = await asyncio.to_thread(handle_customer_message, message)
    await update.effective_message.reply_text(reply)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.exception("Telegram update failed", exc_info=context.error)


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("TELEGRAM_BOT_TOKEN is missing. Copy .env.example to .env and add your bot token.")
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("order", order_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    application.add_error_handler(error_handler)
    log.info("Starting Qalamora Telegram bot")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
