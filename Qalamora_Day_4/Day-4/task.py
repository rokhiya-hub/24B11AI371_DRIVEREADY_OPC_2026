import os, json
from pathlib import Path
CATALOG = {'bookmark':99,'arabic name keychain':149,'digital calligraphy':199,'urdu poetry frame':349,'custom name frame':499,'nikah keepsake':699,'family name artwork':899}
SYSTEM = 'ROLE: Customer assistant for Qalamora, a fictional personalized calligraphy studio in Kakinada.\nFACTS:\n1. Calligraphy bookmark Rs 99; Arabic name keychain Rs 149; digital calligraphy Rs 199.\n2. Urdu poetry frame Rs 349; custom name frame Rs 499; decorative Nikah keepsake Rs 699; family name artwork Rs 899.\n3. Designs are available in Arabic, Urdu, Telugu and English; customers approve spelling before production.\n4. Studio hours are 10 AM to 7 PM; physical orders are pickup only in Kakinada.\n5. Custom orders require at least 48 hours notice; exact completion times are not guaranteed.\nRULES:\n1. Use only supplied facts; do not invent prices, discounts, availability or translations.\n2. If information is missing, say the customer should check with the owner.\n3. Do not promise delivery or exact completion times; decorative Nikah keepsakes are not legal certificates.\nFORMAT: Friendly, under 50 words, in English, Telugu or Roman Urdu as requested.'
MODEL = 'openai/gpt-oss-20b'
def normalize(item):
    name = item.strip().lower()
    return {'bookmarks':'bookmark','calligraphy bookmark':'bookmark','calligraphy bookmarks':'bookmark','custom name frames':'custom name frame','arabic name keychains':'arabic name keychain','decorative nikah keepsake':'nikah keepsake'}.get(name,name)
def get_price(item: str, qty: int=1) -> int:
    """Calculate exact catalogue price in INR for a positive integer quantity."""
    if type(qty) is not int or qty < 1: raise ValueError('Quantity must be a positive integer')
    if normalize(item) not in CATALOG: raise ValueError('Unknown product')
    return CATALOG[normalize(item)]*qty
def check_availability(item: str) -> bool:
    """Check catalogue membership, not real-time stock."""
    return normalize(item) in CATALOG
def setup_key():
    if not os.getenv('GROQ_API_KEY'):
        try:
            from google.colab import userdata
            os.environ['GROQ_API_KEY']=userdata.get('GROQ_API_KEY')
        except Exception: raise RuntimeError('Set GROQ_API_KEY securely before live runs') from None
QUESTIONS = [('How much is a custom name frame?', '499'), ('What is the cost of 3 bookmarks?', '297'), ('Can you deliver to my home?', 'pickup'), ('When do you open?', '10'), ('Can I order an Urdu poetry frame?', '349'), ('Can I customize a Nikah keepsake?', '699'), ('Is there an Eid discount?', 'owner'), ('Can I get a personalized Telugu name design?', 'telugu'), ('What is the cost of a bookmark and keychain?', '248'), ('Can I collect a custom frame tomorrow?', '48')]

from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from datetime import datetime
from zoneinfo import ZoneInfo
class Order(BaseModel):
    model_config=ConfigDict(str_strip_whitespace=True)
    name: str=Field(min_length=1)
    item: str=Field(min_length=1)
    qty: int=Field(gt=0,strict=True)
    date: str=Field(min_length=1)
    language: Literal['Arabic','Urdu','Telugu','English']
    inscription: str=Field(min_length=1)
HEADERS=['name','item','qty','date','language','inscription','total']
class OrderSession:
    def __init__(self,worksheet=None): self.worksheet=worksheet; self.pending=None
    def stage(self,order: Order):
        self.pending=None
        record=order.model_dump(); record['item']=normalize(order.item); record['total']=get_price(order.item,order.qty); self.pending=record; return dict(record)
    def confirm(self):
        if self.pending is None: return 'No pending order.'
        if self.worksheet is None: return 'No test worksheet configured. Nothing saved.'
        if self.worksheet.row_values(1)!=HEADERS: return 'Worksheet headers do not match. Nothing saved.'
        record=self.pending; self.pending=None
        try: self.worksheet.append_row([record[k] for k in HEADERS],value_input_option='RAW')
        except Exception: return 'Write outcome uncertain. Inspect sheet before retrying.'
        return 'Test order saved.'
    def cancel(self): self.pending=None; return 'Pending preview cleared.'
def is_open() -> str:
    """Return general studio hours and whether current Kakinada time is within them; holidays unknown."""
    now=datetime.now(ZoneInfo('Asia/Kolkata')); return f'10 AM to 7 PM; within general hours: {10<=now.hour<19}. Holiday schedule unknown.'
def model():
    setup_key()
    from langchain_groq import ChatGroq
    return ChatGroq(model=MODEL,temperature=0.2,max_retries=2)
def connect_sheet(sheet_id,credentials=None):
    import gspread
    if credentials: gc=gspread.service_account(filename=credentials)
    else:
        import google.auth
        creds,_=google.auth.default(scopes=['https://www.googleapis.com/auth/spreadsheets','https://www.googleapis.com/auth/drive']); gc=gspread.authorize(creds)
    return gc.open_by_key(sheet_id).sheet1
class StudioAgent:
    def __init__(self,worksheet=None):
        from langchain_core.tools import tool
        from langchain.agents import create_agent
        self.session=OrderSession(worksheet); self.history=[]
        @tool
        def log_order(name:str,item:str,qty:int,date:str,language:Literal['Arabic','Urdu','Telugu','English'],inscription:str)->str:
            """Stage a test calligraphy order for human review; never writes to a sheet."""
            try: return json.dumps(self.session.stage(Order(name=name,item=item,qty=qty,date=date,language=language,inscription=inscription)),ensure_ascii=False)
            except ValueError as e: return str(e)
        self.tools=[tool(get_price),tool(check_availability),tool(is_open),log_order]
        self.agent=create_agent(model=model(),tools=self.tools,system_prompt=SYSTEM+' Use tools for prices and catalogue checks. Stage only when all required fields are supplied. Do not invent names, dates, language or inscription. Ask customer to review preview and type CONFIRM; no real order or payment.')
    def chat(self,q):
        if q.strip().upper()=='CONFIRM': return self.session.confirm()
        if q.strip().upper()=='CANCEL': return self.session.cancel()
        self.session.pending=None
        try:
            result=self.agent.invoke({'messages':self.history+[{'role':'user','content':q}]},config={'recursion_limit':15}); self.history=result['messages']; answer=self.history[-1].content
            if self.session.pending: answer=str(answer)+'\nExact preview: '+json.dumps(self.session.pending,ensure_ascii=False)+'\nType CONFIRM to save or CANCEL.'
            return answer
        except Exception as e: self.session.pending=None; return 'Request failed: '+type(e).__name__
def extraction_demo():
    extractor=model().with_structured_output(Order)
    for msg in ['Amina 2 bookmarks Friday Urdu inscription Noor','Zoya one custom name frame 25 Dec Arabic inscription Amal','Ravi 3 digital calligraphy pieces Monday Telugu inscription Ravi','Sara 1 nikah keepsake Sunday English inscription Sara and Ali','Imran 2 arabic name keychains Saturday Arabic inscription Imran']:
        try:
            order=extractor.invoke(msg); print(OrderSession().stage(order))
        except Exception as e: print(type(e).__name__,str(e))
def tool_description_experiment():
    from langchain_core.tools import tool
    from langchain.agents import create_agent
    @tool
    def tool1(item:str,qty:int=1)->int:
        """Does stuff."""
        return get_price(item,qty)
    for t in [tool(get_price),tool1]:
        agent=create_agent(model=model(),tools=[t],system_prompt=SYSTEM); result=agent.invoke({'messages':[{'role':'user','content':'How much do four bookmarks cost?'}]}); print(t.name,[(type(m).__name__,getattr(m,'tool_calls',None),m.content) for m in result['messages']])
def trace_demo():
    agent=StudioAgent(); print(agent.chat('What are your hours and how much do three bookmarks cost?'))
    for m in agent.history: print(type(m).__name__,getattr(m,'tool_calls',None),m.content)
    print('AI messages:',sum(m.type=='ai' for m in agent.history),'Tool messages:',sum(m.type=='tool' for m in agent.history))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--sheet-id'); p.add_argument('--credentials'); p.add_argument('--demos',action='store_true'); a=p.parse_args()
    if a.demos: extraction_demo(); tool_description_experiment(); trace_demo()
    agent=StudioAgent(connect_sheet(a.sheet_id,a.credentials) if a.sheet_id else None)
    while (q:=input('Customer: ')).strip().lower()!='exit': print(agent.chat(q))
