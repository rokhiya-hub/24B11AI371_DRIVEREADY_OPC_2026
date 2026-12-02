"""Qalamora model setup and approved-order persistence."""
import csv
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
ORDERS_FILE = ROOT / "data" / "orders.csv"
ORDER_FIELDS = [
    "request_id",
    "customer_name",
    "product_type",
    "quantity",
    "requested_date",
    "personalized_text",
    "design_notes",
]


def create_order_extractor() -> Any:
    load_dotenv(ROOT / ".env")
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError(
            "GROQ_API_KEY is missing. Copy .env.example to .env and add your key."
        )

    from langchain_groq import ChatGroq
    from models import CommissionRequest

    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        max_retries=3,
    )
    return llm.with_structured_output(CommissionRequest)


def save_order(order: dict[str, Any], path: Path = ORDERS_FILE) -> None:
    """Append one owner-approved request to the local CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as orders_file:
        writer = csv.DictWriter(orders_file, fieldnames=ORDER_FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow({field: order[field] for field in ORDER_FIELDS})
