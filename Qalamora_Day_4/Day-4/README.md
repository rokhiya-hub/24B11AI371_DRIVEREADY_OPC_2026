# Day 4: Tools, Structured Output and Google Sheets

**Qalamora | Roll number: 24B11AI371 | Drive Ready OPC 2026**

## Objective
Expose pricing, catalogue, hours and order preview as tools; extract five messy orders using Pydantic; compare clear and vague descriptions; count tool and AI messages; connect a private test sheet and save only after explicit confirmation. Prepare twenty facts for RAG.

## Business
Fictional personalized calligraphy studio in Kakinada. Hours 10 AM–7 PM, pickup only, custom orders require at least 48 hours notice.

## Files
- `task.py`: implementation
- `Tools_Structured_Output_Google_Sheets.ipynb`: runnable Colab exercises
- `requirements.txt`: dependencies
- `tests.csv`: question and expected keyword test plan
- `test_task.py`: offline tests
- `qalamora_facts.txt`: Day 5 preparation

## Run
Install with `python -m pip install -r requirements.txt`. Set `GROQ_API_KEY` privately or add a Colab secret. Run notebook cells in order. CLI: `python task.py --demos` or `python task.py --sheet-id YOUR_TEST_SHEET_ID`. Sheet first row must be: name,item,qty,date,language,inscription,total. Use a private test spreadsheet and authenticated credentials.

## Results and limitations
Live execution pending. Record genuine responses, scores, and observations after running. Keyword checks do not prove factual accuracy. No real orders, payments, legal certificates or live inventory. Never commit keys, credentials or private customer details.

## Reference
[Workshop assignment structure](https://github.com/SWETHA-SRI-SABBELLA/24P31A0557_DriveReady_OPC_2026/tree/main/Day-4). Independent Qalamora implementation.
