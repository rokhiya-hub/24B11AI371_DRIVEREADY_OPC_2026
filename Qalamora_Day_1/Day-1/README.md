# Day 1 | LLM Fundamentals and First API Call

**Drive Ready – AI Agents | OPC 2026**

## Business: Qalamora
A fictional Kakinada-based personalized calligraphy studio. The assistant answers questions about prices, languages, customization and pickup policies using a grounded system prompt.

## Concepts
LLMs, next-token prediction, tokens, temperature, context windows, stateless API calls, hallucination and Role/Facts/Rules/Format prompting.

## Catalogue (fictional)
| Product | INR |
|---|---:|
| Bookmark | 99 |
| Arabic name keychain | 149 |
| Digital calligraphy | 199 |
| Urdu poetry frame | 349 |
| Custom name frame | 499 |
| Decorative Nikah keepsake | 699 |
| Family name artwork | 899 |

Hours: 10 AM–7 PM. Physical orders are pickup only. Custom orders need at least 48 hours notice. Customers approve spelling before production.

## Experiments
| Experiment | Method | Expected observation (not yet measured) |
|---|---|---|
| First API call | Ask for a frame tomorrow | At least 48 hours notice |
| Temperature | Three taglines each at 0.2 and 1.2 | Higher temperature may increase variety |
| Hallucination | Delivery question with and without facts | Grounded response should say pickup only; ungrounded response may admit uncertainty |
| Memory | Ask name with and without history | Name available when history is supplied |
| Tokens | Same price question in English and Telugu | Compare actual prompt token counts |
| Own business | Five facts, three rules, three customer questions | Rs 499 for frame; Rs 297 for three bookmarks; no delivery |

## Day 2 preparation
1. How much is a custom name frame?
2. What is the cost of 3 bookmarks?
3. Can you deliver to my home?
4. When do you open?
5. Can I order an Urdu poetry frame?
6. Can I customize a Nikah keepsake?
7. Is there an Eid discount?
8. Can I get a personalized Telugu name design?
9. What is the cost of a bookmark and keychain?
10. Can I collect a custom frame tomorrow?

## Run
Install dependencies: `pip install -r requirements.txt`.
Set `GROQ_API_KEY` in your environment or Colab Secrets. Never commit your key.
Run `python task.py all`, or open `LLM_Fundamentals.ipynb` in Colab and run all cells. Model: `openai/gpt-oss-20b` through Groq's OpenAI-compatible API.

## Results
Live API execution pending. Record your actual temperature outputs, hallucination comparison, memory responses, token counts and three business responses after execution. This is a prompt-based assistant, not yet an autonomous agent.

## Reference
Department training material: Day 1 – How LLMs work and your first API call.
