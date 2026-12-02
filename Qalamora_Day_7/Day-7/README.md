# Day 7: Qalamora Owner-Approval Workflow

**Qalamora | 24B11AI371 | Drive Ready OPC 2026**

This continues the fictional Qalamora calligraphy studio from Days 1–6. It
demonstrates a typed hand-off, a human approval pause, and a separate Operations
node that records an order only after approval.

## Role split and hand-off

- **Sales & Support:** turns a customer's message into a validated
  `CommissionRequest`; it does not promise stock, a price, or a delivery date.
- **Operations:** records the request only after the owner approves it, then
  follows up to confirm availability, quote, and pickup details.
- **Hand-off:** `CommissionRequest` in `models.py` contains the customer's name,
  product type, quantity, requested date, personalization, and design notes.

## Setup

Open this `Day-7` folder in VS Code. Create and activate a virtual environment,
install the packages, and make a private environment file:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Put your own `GROQ_API_KEY` in `.env`. `.env`, `.venv`, local order data, and the
SQLite checkpoint database are ignored by Git. Never commit a real key.

## Run and resume

```powershell
python app.py
```

Describe an order (for example, “I'm Ravi, two calligraphy bookmarks for 24
December, personalized with R.B.”), then answer the owner prompt with `yes` or
`no`. A yes creates `data/orders.csv`; a no does not. The workflow uses a local
SQLite checkpointer. If you stop while it is waiting for approval, use the
printed command and thread ID to resume:

```powershell
python app.py --resume <THREAD_ID>
```

This is a practice workflow: inventory and prices from earlier days are sample
data, and owner approval does not promise stock, a quote, or a completion time.

## Tests and the interrupt replay exercise

Run the offline tests without a Groq key:

```powershell
python -m unittest -v
```

The tests cover the yes and no paths and validate the hand-off model. The replay
exercise builds a deliberately unsafe test graph that calls `save_order`
immediately before `interrupt()`. The first invocation writes one row; resuming
restarts that node from its first line, so it writes a second row. Keep the
production graph safe: `owner_approval` only asks for approval, and
`save_order` is called by the separate `operations` node after a yes.

Before Day 8, the three role jobs are: **Marketing** brings new customers to
Qalamora; **Sales & Support** understands the request and communicates with the
customer; **Operations** records approved requests and coordinates fulfillment.
