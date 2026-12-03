"""Qalamora customer and supervisor agents used by the Telegram bot."""
from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from tools import append_order_to_sheet, send_owner_notification

load_dotenv()

SYSTEM_PROMPT = """You are Qalamora's friendly customer-support assistant, continuing the
fictional calligraphy studio project from Days 7-8. Be concise and polite. Qalamora
products and sample prices: bookmark Rs 99, Arabic name keychain Rs 149, digital
calligraphy Rs 199, Urdu poetry frame Rs 349, custom name frame Rs 499, Nikah
keepsake Rs 699, family name artwork Rs 899. Physical orders are pickup-only in
Kakinada. Do not promise stock, discounts, delivery, or exact completion times.
Custom orders need at least 48 hours' notice. Customers must approve spelling
before production. A Nikah keepsake is decorative, not a legal certificate.
For placing an order, ask for customer name, email, product, quantity and requested
date. Never claim an order was saved or an email sent unless the tool succeeded."""


def customer_reply(message: str) -> str:
    """Generate a grounded customer response; use a deterministic fallback offline."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return (
            "Thanks for contacting Qalamora! I can help with products, prices, and "
            "custom orders. Please share your name, email, product, quantity, and "
            "requested date to start an order. Physical orders are pickup-only in Kakinada."
        )
    try:
        from langchain_groq import ChatGroq
        model = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"), temperature=0)
        result = model.invoke([("system", SYSTEM_PROMPT), ("human", message)])
        return str(result.content)
    except Exception:
        return "Sorry, I couldn't process that just now. Please try again or contact the Qalamora owner."


def record_order(order: dict[str, Any]) -> tuple[bool, str]:
    """Persist order to Sheets, then notify the owner by Gmail.

    The order is marked as saved only after the Sheets append succeeds. Gmail
    notification failure is reported separately so the record is not duplicated.
    """
    try:
        sheet_result = append_order_to_sheet(order)
    except Exception as exc:
        return False, f"I couldn't save the order to Google Sheets: {exc}"
    email_result = "Owner email notification was not configured or could not be sent."
    try:
        body = "A new Qalamora order was received:\n" + "\n".join(
            f"{key}: {value}" for key, value in order.items()
        )
        email_result = send_owner_notification("New Qalamora order", body)
    except Exception as exc:
        email_result = f"Google Sheets saved the order, but Gmail notification failed: {exc}"
    return True, f"{sheet_result} {email_result}"
