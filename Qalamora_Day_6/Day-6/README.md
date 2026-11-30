# Day 6: LangGraph Routing

**Qalamora | 24B11AI371 | Drive Ready OPC 2026**

## Objective
Structured intent classification, typed state, conditional edges and three specialists: inventory, FAQ and other. CSV stock quantities are invented demonstration data, not real stock.

## Setup
Install dependencies with `pip install -r requirements.txt`. Set `GROQ_API_KEY` privately in your environment or Colab Secrets. Keep all files together and run `python task.py` or open the supplied notebook in Colab. Never commit credentials. Type `exit` to quit.

## Evaluation
Use `test.csv` to verify expected behavior; record actual results after running. Live Groq execution has not been verified. Run python -m unittest test_task for offline pricing and quantity tests. Inventory is sample only.

Reference learning objectives: https://github.com/satya-sri-karri/24B11AI172_DriveReady_OPC_2026/tree/main/day6
