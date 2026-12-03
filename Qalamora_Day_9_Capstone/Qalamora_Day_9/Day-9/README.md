# Day 9 — Qalamora Telegram + Google Sheets + Gmail Capstone

**Qalamora | 24B11AI371 | Drive Ready OPC 2026**

This folder extends the Day 7–8 Qalamora calligraphy-studio project with a Telegram customer interface and two business integrations:

- `bot.py` — Telegram bot commands and customer-message handler.
- `teams.py` — routes messages and validates order records.
- `agents.py` — customer-support response and order workflow.
- `tools.py` — Google Sheets append and Gmail notification integrations.
- `bot.requirements.py` — dependency list under the filename requested; use `requirements.txt` for installation.

## 1. Install

Open this folder in a terminal and create a virtual environment:

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 2. Configure Telegram

1. In Telegram, open `@BotFather` and create a bot with `/newbot`.
2. Copy the bot token into `TELEGRAM_BOT_TOKEN` in a local `.env` file.

## 3. Configure Google Sheets

1. In Google Cloud Console, create/select a project and enable the Google Sheets API.
2. Create a service account and download its JSON key.
3. Save the key in this folder as `service-account.json` (or set `GOOGLE_SERVICE_ACCOUNT_FILE`).
4. Create a spreadsheet and copy its ID from the spreadsheet URL into `GOOGLE_SHEET_ID`.
5. Share the spreadsheet with the service account's `client_email` as an Editor.
6. Create a worksheet tab named `Orders`, or set `GOOGLE_WORKSHEET_NAME` to an existing tab.

## 4. Configure Gmail

1. Enable 2-Step Verification on the Gmail account used for sending.
2. Create a Google App Password and put it in `GMAIL_APP_PASSWORD`.
3. Set `GMAIL_ADDRESS` to the sender Gmail address and `OWNER_EMAIL` to the studio owner's notification address.

Use an App Password, not your normal Gmail password. App Password availability depends on the Google account's security configuration.

## 5. Optional AI responses

Set `GROQ_API_KEY` to enable generated customer-support replies. If it is blank, the bot uses a simple offline fallback. Never commit `.env`, service-account JSON files, bot tokens, or passwords.

## 6. Run

Copy `.env.example` to `.env`, fill in your own values, then run:

```bash
python bot.py
```

In Telegram:

- `/start` — welcome message.
- `/help` — command help.
- `/status` — reports whether integrations appear configured (does not test credentials).
- `/order Name | email@example.com | product | quantity | requested date | personalization` — writes an order to Sheets and emails the owner.
- Send any ordinary text message to ask Qalamora a question.

Example:

```text
/order Ayesha | ayesha@example.com | bookmark | 2 | 2026-12-10 | Ayesha in Arabic
```

## Important behavior and limitations

- Order data is appended to Google Sheets before the Gmail notification is attempted. If email fails after the sheet write, the bot reports that distinction; do not repeat the order blindly or it may create a duplicate row.
- The `/status` command checks configuration presence only, not whether Google or Gmail credentials can authenticate.
- Qalamora is the fictional sample studio from Days 7–8. Its sample prices and policies are not live business data.
- This capstone records an order as `new - owner review required`; it does not automatically approve production, promise stock, or promise a completion date.
