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

from functools import wraps
from time import perf_counter

def log_call(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        start=perf_counter()
        try: return fn(*args, **kwargs)
        finally: print(f'{fn.__name__}: {perf_counter()-start:.2f}s')
    return wrapped

def client():
    setup_key()
    from openai import OpenAI
    return OpenAI(api_key=os.environ['GROQ_API_KEY'],base_url='https://api.groq.com/openai/v1')

@log_call
def ask(c, question, prompt=SYSTEM, history=(), json_mode=False):
    opts={'response_format':{'type':'json_object'}} if json_mode else {}
    result=c.chat.completions.create(model=MODEL,temperature=0.2,messages=[{'role':'system','content':prompt},*history,{'role':'user','content':question}],**opts)
    answer=result.choices[0].message.content or ''
    print(question, '=>', answer)
    return answer

def prompt_experiment(c):
    no_rules=SYSTEM.split('RULES:')[0]+'FORMAT:'+SYSTEM.split('FORMAT:',1)[1]
    for prompt in (no_rules,SYSTEM): ask(c,'Can you deliver my frame in one hour?',prompt)

def classifier_experiment(c):
    prompt='Classify as order, question or complaint. Reply with label only. Examples: I need two bookmarks -> order; What are your hours? -> question; My frame is damaged -> complaint.'
    for message, expected in [('Please make a name frame','order'),('How much is a keychain?','question'),('My spelling is wrong','complaint'),('I want three bookmarks','order'),('Do you support Urdu?','question')]:
        print('Expected:',expected); ask(c,message,prompt)

def extract_order(c, message):
    prompt='Return JSON object only with keys name, item, qty, date, language, inscription. Use null for missing fields; do not invent. qty must be a positive integer or null.'
    try:
        data=json.loads(ask(c,message,prompt,json_mode=True))
        if not isinstance(data,dict): raise ValueError('Expected object')
        fields={k:data.get(k) for k in ('name','item','qty','date','language','inscription')}
        if fields['qty'] is not None and (type(fields['qty']) is not int or fields['qty']<1): raise ValueError('Invalid quantity')
        return fields
    except (ValueError,TypeError) as e: print('Invalid extraction:',e); return None

def memory_experiment(c):
    history=[]; MAX_TURNS=2
    for q in ['My name is Amina','What languages are supported?','What are your hours?','What is my name?']:
        recent=history[-MAX_TURNS:]; print('History sent:',recent)
        a=ask(c,q,history=recent); history.extend([{'role':'user','content':q},{'role':'assistant','content':a}])

class QalamoraChatbot:
    def __init__(self,c): self.client=c; self.history=[]
    def chat(self,question):
        try:
            answer=ask(self.client,question,history=self.history[-8:])
            if answer: self.history.extend([{'role':'user','content':question},{'role':'assistant','content':answer}])
            return answer
        except Exception as e: print('Request failed:',type(e).__name__); return None

def demos():
    c=client(); prompt_experiment(c); classifier_experiment(c); print(extract_order(c,'Amina wants 2 bookmarks in Urdu for Friday, inscribed Noor.')); memory_experiment(c)
    bot=QalamoraChatbot(c)
    for q,_ in QUESTIONS: bot.chat(q)

def local_demo():
    print(json.dumps(CATALOG,ensure_ascii=False)); print(CATALOG.get('bookmark')); print(get_price('bookmarks',3)); print(check_availability('mug'))

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--mode',choices=['local','all','chat'],default='local'); a=p.parse_args()
    if a.mode=='local': local_demo()
    elif a.mode=='all': demos()
    else:
        bot=QalamoraChatbot(client())
        while (q:=input('Customer: ')).strip().lower()!='exit': bot.chat(q)
