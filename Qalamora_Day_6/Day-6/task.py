"""Qalamora LangGraph: inventory, FAQ and general design specialists."""
import csv, os, re
from pathlib import Path
from typing import TypedDict, Literal
DATA = Path(__file__).with_name("inventory_template.csv")
FAQ = "Qalamora is a fictional Kakinada studio. Hours 10 AM to 7 PM. Physical orders are pickup only. Custom orders require at least 48 hours notice. Customers approve spelling before production. Exact completion times and discounts are not guaranteed. Nikah keepsakes are decorative, not legal certificates."
class State(TypedDict, total=False):
    message: str
    intent: Literal["inventory", "faq", "other"]
    reply: str
    sources: list[str]

def lookup(question, path=DATA):
    q = question.lower()
    budget = re.search(r"(?:under|below|up to|maximum|max)\s*(?:rs\.?|inr|₹)?\s*(\d+)", q)
    quantity = re.search(r"\b(\d+)\s+(?:bookmarks?|keychains?|frames?|keepsakes?|artworks?|designs?)",q)
    limit = int(budget.group(1)) if budget else float("inf")
    count = int(quantity.group(1)) if quantity else 1
    categories = [k for k in ("bookmark","keychain","frame","keepsake","artwork","digital") if k in q]
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    return [r for r in rows if r["status"]=="AVAILABLE" and int(r["quantity_available"])>=count and int(r["price_inr"])<=limit and (not categories or any(k in (r["category"]+" "+r["item_name"]).lower() for k in categories))]

def build_graph():
    from langchain_groq import ChatGroq
    from langgraph.graph import StateGraph, START, END
    from pydantic import BaseModel
    class Route(BaseModel):
        intent: Literal["inventory", "faq", "other"]
    llm=ChatGroq(model="openai/gpt-oss-20b",temperature=0)
    router=llm.with_structured_output(Route)
    def classify(s):
        label=router.invoke("Classify: inventory for product price, stock or quantity; faq for studio policies, hours, pickup or order notice; other for greetings, design advice or general questions. Customer: "+s["message"])
        return {"intent":label.intent}
    def inventory(s):
        rows=lookup(s["message"])
        reply="\n".join(f"{r['item_name']}: INR {r['price_inr']}, {r['quantity_available']} sample units" for r in rows) or "No matching sample inventory found."
        return {"reply":reply+"\nSample inventory only; staff must confirm actual availability.","sources":[DATA.name]}
    def faq(s):
        return {"reply":str(llm.invoke("Answer only using these policies; admit missing evidence: "+FAQ+"\nQuestion: "+s["message"]).content),"sources":["Studio FAQ in task.py"]}
    def other(s):
        return {"reply":str(llm.invoke("Give general calligraphy design advice or greetings. Do not invent prices, discounts, availability or bookings. Question: "+s["message"]).content),"sources":[]}
    graph=StateGraph(State)
    for name,func in [("classify",classify),("inventory",inventory),("faq",faq),("other",other)]:graph.add_node(name,func)
    graph.add_edge(START,"classify")
    graph.add_conditional_edges("classify",lambda s:s["intent"],{k:k for k in ("inventory","faq","other")})
    for name in ("inventory","faq","other"):graph.add_edge(name,END)
    return graph.compile()

def main():
    if not os.getenv("GROQ_API_KEY"):
        from google.colab import userdata
        os.environ["GROQ_API_KEY"]=userdata.get("GROQ_API_KEY")
    app=build_graph()
    while True:
        q=input("You: ").strip()
        if q.lower()=="exit":break
        if q:
            try: print(app.invoke({"message":q}))
            except Exception as e: print("Request failed:",type(e).__name__)
if __name__=="__main__":main()
