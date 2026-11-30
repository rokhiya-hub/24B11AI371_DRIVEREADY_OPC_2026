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

import csv, unicodedata
SYSTEM_V2=SYSTEM+' For unknown information explicitly say: Please check with the studio owner. Never claim an order has been placed. For pricing questions include the exact INR amount.'
def llm(temp=0.3):
    setup_key()
    from langchain_groq import ChatGroq
    return ChatGroq(model=MODEL,temperature=temp)
def chain(prompt=SYSTEM,temp=0.3):
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.output_parsers import StrOutputParser
    return ChatPromptTemplate.from_messages([('system',prompt),MessagesPlaceholder('history'),('human','{question}')]) | llm(temp) | StrOutputParser()
def run_tests(prompt=SYSTEM,temp=0.3):
    pipeline=chain(prompt,temp); results=[]
    with open(Path(__file__).with_name('tests.csv'),encoding='utf-8') as f: cases=list(csv.DictReader(f))
    for case in cases:
        try:
            answer=pipeline.invoke({'history':[],'question':case['question']}); normalized=unicodedata.normalize('NFKC',answer).casefold(); status='PASS' if case['expected_keyword'].casefold() in normalized else 'FAIL'
        except Exception as e: answer=type(e).__name__; status='ERROR'
        results.append({**case,'answer':answer,'status':status}); print(results[-1])
    print('Pass rate:',sum(r['status']=='PASS' for r in results)/len(results)*100,'%'); return results

def experiments():
    results={name:run_tests(prompt,temp) for name,prompt,temp in [('baseline',SYSTEM,.3),('improved',SYSTEM_V2,.3),('high_1',SYSTEM_V2,1.0),('high_2',SYSTEM_V2,1.0)]}
    Path('experiment_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')

def template_demo():
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    prompt=ChatPromptTemplate.from_messages([('system','You represent {business}. '+SYSTEM),('human','{question}')]); print((prompt|llm()|StrOutputParser()).invoke({'business':'Qalamora','question':'What does a bookmark cost?'}))
def agent_demo():
    from langchain.agents import create_agent
    agent=create_agent(model=llm(),tools=[],system_prompt=SYSTEM); print(agent.invoke({'messages':[{'role':'user','content':'What languages can you design in?'}]})['messages'][-1].content)
def chat():
    from langchain_core.messages import HumanMessage, AIMessage
    history=[]; pipeline=chain()
    while (q:=input('Customer: ')).strip().lower()!='exit':
        try:
            a=pipeline.invoke({'history':history[-8:],'question':q}); print(a); history.extend([HumanMessage(content=q),AIMessage(content=a)])
        except Exception as e: print(type(e).__name__)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--mode',choices=['tools','template','chat','tests','experiments','agent'],default='tools'); a=p.parse_args()
    if a.mode=='tools':
        assert get_price('bookmarks',3)==297; assert get_price('custom name frame')==499; assert not check_availability('mug'); print('Local checks passed')
    else: {'template':template_demo,'chat':chat,'tests':run_tests,'experiments':experiments,'agent':agent_demo}[a.mode]()
