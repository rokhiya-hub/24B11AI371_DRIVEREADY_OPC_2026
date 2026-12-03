"""External integrations for the Qalamora Day 9 Telegram capstone.

Google Sheets uses a Google service-account JSON file. Gmail uses a Gmail
App Password over SMTP; neither credential should be committed to Git.
"""
from __future__ import annotations

import json
import os
import smtplib
from email.message import EmailMessage
from functools import lru_cache
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

SHEET_HEADERS = [
    "request_id", "created_at", "customer_name", "email", "product",
    "quantity", "requested_date", "personalized_text", "status", "source",
]


def _required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} is not configured. Check your .env file.")
    return value


@lru_cache(maxsize=1)
def get_worksheet() -> Any:
    """Return the configured Google worksheet, creating its header if empty."""
    import gspread
    from google.oauth2.service_account import Credentials

    credentials_path = Path(os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service-account.json"))
    if not credentials_path.is_absolute():
        credentials_path = ROOT / credentials_path
    if not credentials_path.exists():
        raise RuntimeError(
            "Google service-account file not found. Set GOOGLE_SERVICE_ACCOUNT_FILE "
            "to the downloaded JSON path and share the sheet with its client_email."
        )
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    credentials = Credentials.from_service_account_file(str(credentials_path), scopes=scopes)
    client = gspread.authorize(credentials)
    spreadsheet_id = _required_env("GOOGLE_SHEET_ID")
    worksheet_name = os.getenv("GOOGLE_WORKSHEET_NAME", "Orders")
    worksheet = client.open_by_key(spreadsheet_id).worksheet(worksheet_name)
    if not worksheet.get_all_values():
        worksheet.append_row(SHEET_HEADERS)
    return worksheet


def append_order_to_sheet(order: dict[str, Any]) -> str:
    """Append a validated order record to the configured Google Sheet."""
    row = [str(order.get(key, "")) for key in SHEET_HEADERS]
    get_worksheet().append_row(row, value_input_option="USER_ENTERED")
    return "Order saved to Google Sheets."


def send_gmail(to_email: str, subject: str, body: str) -> str:
    """Send a notification using a Gmail App Password (SMTP SSL)."""
    sender = _required_env("GMAIL_ADDRESS")
    app_password = _required_env("GMAIL_APP_PASSWORD").replace(" ", "")
    if not to_email or "@" not in to_email:
        raise ValueError("A valid recipient email address is required.")
    message = EmailMessage()
    message["From"] = sender
    message["To"] = to_email
    message["Subject"] = subject
    message.set_content(body)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=25) as smtp:
        smtp.login(sender, app_password)
        smtp.send_message(message)
    return f"Email sent to {to_email}."


def send_owner_notification(subject: str, body: str) -> str:
    """Send a capstone notification to the configured studio owner."""
    owner_email = _required_env("OWNER_EMAIL")
    return send_gmail(owner_email, subject, body)


def integration_status() -> dict[str, bool]:
    """Report configuration presence without exposing secret values."""
    credentials_path = Path(os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service-account.json"))
    if not credentials_path.is_absolute():
        credentials_path = ROOT / credentials_path
    return {
        "telegram": bool(os.getenv("TELEGRAM_BOT_TOKEN")),
        "google_sheets": bool(os.getenv("GOOGLE_SHEET_ID")) and credentials_path.exists(),
        "gmail": bool(os.getenv("GMAIL_ADDRESS") and os.getenv("GMAIL_APP_PASSWORD") and os.getenv("OWNER_EMAIL")),
    }
