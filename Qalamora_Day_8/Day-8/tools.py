"""Qalamora model setup and approved-order persistence."""
import csv
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_core.tools import tool

ROOT = Path(__file__).resolve().parent
ORDERS_FILE = ROOT / "data" / "orders.csv"
MODEL = "openai/gpt-oss-20b"
CATALOG = {
    "bookmark": 99,
    "arabic name keychain": 149,
    "digital calligraphy": 199,
    "urdu poetry frame": 349,
    "custom name frame": 499,
    "nikah keepsake": 699,
    "family name artwork": 899,
}
ORDER_FIELDS = [
    "request_id",
    "customer_name",
    "product_type",
    "quantity",
    "requested_date",
    "personalized_text",
    "design_notes",
    "total_inr",
]


def normalize_item(item: str) -> str:
    name = item.strip().casefold()
    aliases = {
        "bookmarks": "bookmark",
        "calligraphy bookmark": "bookmark",
        "calligraphy bookmarks": "bookmark",
        "arabic name keychains": "arabic name keychain",
        "custom name frames": "custom name frame",
        "decorative nikah keepsake": "nikah keepsake",
        "decorative nikah keepsakes": "nikah keepsake",
    }
    return aliases.get(name, name)


def get_price_amount(item: str, qty: int = 1) -> int:
    if type(qty) is not int or qty < 1:
        raise ValueError("Quantity must be a positive integer.")
    normalized = normalize_item(item)
    if normalized not in CATALOG:
        raise ValueError(f"Unknown Qalamora product: {item}")
    return CATALOG[normalized] * qty


@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the catalogue price in INR for one Qalamora product and quantity."""
    return f"{qty} x {normalize_item(item)} = Rs {get_price_amount(item, qty)}"


@tool
def is_open() -> str:
    """Check Qalamora's general studio hours and pickup location."""
    return "Qalamora is open 10 AM to 7 PM. Physical orders are pickup-only in Kakinada."


FAQS = {
    "custom orders": (
        "Custom orders require at least 48 hours' notice. Exact completion times "
        "are not guaranteed; check with the owner."
    ),
    "languages and spelling": (
        "Designs are available in Arabic, Urdu, Telugu, and English. Customers "
        "must approve spelling before production."
    ),
    "pickup and delivery": (
        "Physical orders are pickup-only in Kakinada; delivery is not available."
    ),
    "nikah keepsake": "A decorative Nikah keepsake is not a legal certificate.",
    "discounts": "Discounts are not listed in the catalogue; check with the owner.",
}

FAQ_KEYWORDS = {
    "custom orders": ("custom", "notice", "completion", "ready", "tomorrow"),
    "languages and spelling": (
        "language", "arabic", "urdu", "telugu", "english", "spelling", "approve",
    ),
    "pickup and delivery": ("pickup", "collect", "delivery", "deliver", "location"),
    "nikah keepsake": ("nikah", "certificate", "legal"),
    "discounts": ("discount", "offer", "sale"),
}


@tool
def search_faq(question: str) -> str:
    """Search Qalamora's policies about custom orders, language, pickup, and discounts."""
    query = question.casefold()
    matches = [
        answer
        for topic, answer in FAQS.items()
        if any(keyword in query for keyword in FAQ_KEYWORDS[topic])
    ]
    if not matches:
        return "I don't have a confirmed answer for that. Please check with the Qalamora owner."
    return "\n".join(matches)


@lru_cache(maxsize=1)
def get_llm() -> Any:
    load_dotenv(ROOT / ".env")
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError(
            "GROQ_API_KEY is missing. Copy .env.example to .env and add your key."
        )

    from langchain_groq import ChatGroq
    return ChatGroq(
        model=MODEL,
        temperature=0,
        max_retries=3,
    )


def create_order_extractor() -> Any:
    """Keep the original Day 7 graph's structured-extraction interface."""
    from models import CommissionRequest

    return get_llm().with_structured_output(CommissionRequest)


def save_order(order: dict[str, Any], path: Path = ORDERS_FILE) -> None:
    """Append one owner-approved request to the local CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as orders_file:
        writer = csv.DictWriter(orders_file, fieldnames=ORDER_FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(
            {
                field: order.get(field, "") if field == "total_inr" else order[field]
                for field in ORDER_FIELDS
            }
        )
