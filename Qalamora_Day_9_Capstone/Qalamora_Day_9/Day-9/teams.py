"""Request routing for Qalamora's Day 9 Telegram capstone."""
from __future__ import annotations

from agents import customer_reply, record_order


def handle_customer_message(message: str) -> str:
    """Route an ordinary Telegram message to the customer-support agent."""
    clean = message.strip()
    if not clean:
        return "Please send a message so I can help."
    return customer_reply(clean)


def handle_order(order: dict) -> str:
    """Validate the minimum order fields and run the Sheets/Gmail workflow."""
    required = ("request_id", "created_at", "customer_name", "email", "product",
                "quantity", "requested_date", "personalized_text", "status", "source")
    missing = [field for field in required if not str(order.get(field, "")).strip()]
    if missing:
        return "Order not saved. Please provide: " + ", ".join(missing)
    try:
        quantity = int(order["quantity"])
        if not 1 <= quantity <= 100:
            raise ValueError
    except (TypeError, ValueError):
        return "Quantity must be a whole number from 1 to 100."
    saved, message = record_order(order)
    return ("✅ Order recorded. " if saved else "⚠️ Order not recorded. ") + message
