# Day 8: Qalamora AI Workforce with a Supervisor

**Qalamora | 24B11AI371 | Drive Ready OPC 2026**

This continues the Qalamora calligraphy studio project from Day 7 with a
supervisor-managed team:

- **Marketing** drafts owner-requested posts; it does not publish.
- **Sales & Support** answers customer questions, uses the catalogue and policy
  tools, and extracts complete order requests.
- **Operations** records approved requests and creates an invoice.
- **Owner approval** is a mandatory pause before Operations can save an order.
- **Supervisor** routes one worker at a time, applies finish rules, and logs its
  routing reason.

The shared-state contract and graph are in `team.py`; worker behavior is in
`agents.py`; business facts, tools, and order persistence are in `tools.py`.

## Setup

Open this `Day-7` folder in VS Code. Create and activate a virtual environment,
install the packages, and make a private environment file:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Put your own `GROQ_API_KEY` in `.env`. Never commit a real key. The app creates
`team.log` and `data/orders.csv` locally; both are ignored by Git.

## Run

```powershell
python app.py
```

Type a customer question, such as `Do you deliver?`, an order request, or an
owner request such as `Owner: draft a post about calligraphy`. For complete
orders, the owner must enter `yes` before Operations records the order. A `no`
does not write an order. Marketing produces a draft only; it never posts
publicly. The graph uses an in-memory checkpointer, so finish the owner decision
in the running process.

Qalamora is fictional: prices and policies are workshop examples, inventory is
not live, and an owner approval does not promise availability or a completion
time. Physical orders are pickup-only in Kakinada; do not promise delivery.

## Offline tests

Run the unit and graph tests without a Groq API key:

```powershell
python -m unittest -v
```

The tests cover catalogue and policy tools, customer questions, owner marketing
requests, the approval interrupt, the approved and declined order paths, and
the supervisor's guard against sending an incomplete order to Operations.
The original Day 7 approval graph and its tests remain available as
`graph.py` and `test_task.py`.
