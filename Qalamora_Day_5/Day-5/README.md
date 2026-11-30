# Day 5: PDF RAG and Conversation Memory

**Qalamora | 24B11AI371 | Drive Ready OPC 2026**

## Objective
PyPDFLoader, overlapping chunks, Hugging Face embeddings, Chroma retrieval, LangChain tool and InMemorySaver thread isolation. The supplied two-page policy PDF uses the same Day 4 facts.

## Setup
Install dependencies with `pip install -r requirements.txt`. Set `GROQ_API_KEY` privately in your environment or Colab Secrets. Keep all files together and run `python task.py` or open the supplied notebook in Colab. Never commit credentials. Type `exit` to quit.

## Evaluation
Use `test.csv` to verify expected behavior; record actual results after running. Live Groq execution has not been verified. Use switch to change customer threads. Only load authorized, non-sensitive PDFs.

Reference learning objectives: https://github.com/satya-sri-karri/24B11AI172_DriveReady_OPC_2026/tree/main/day5
