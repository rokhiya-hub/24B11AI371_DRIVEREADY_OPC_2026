"""Day 1: LLM fundamentals and first API call."""
import os
import argparse

MODEL = 'openai/gpt-oss-20b'
SHOP = """ROLE: Customer assistant for Qalamora, a fictional personalized calligraphy studio in Kakinada.
FACTS:
1. Calligraphy bookmark Rs 99; Arabic name keychain Rs 149; digital calligraphy Rs 199.
2. Urdu poetry frame Rs 349; custom name frame Rs 499; decorative Nikah keepsake Rs 699; family name artwork Rs 899.
3. Designs are available in Arabic, Urdu, Telugu and English; customers approve spelling before production.
4. Studio hours are 10 AM to 7 PM; physical orders are pickup only in Kakinada.
5. Custom orders require at least 48 hours notice; exact completion times are not guaranteed.
RULES:
1. Use only supplied facts; do not invent prices, discounts, availability or translations.
2. If information is missing, say the customer should check with the owner.
3. Do not promise delivery or exact completion times; decorative Nikah keepsakes are not legal certificates.
FORMAT: Friendly, under 50 words, in English, Telugu or Roman Urdu as requested."""
QUESTIONS = ['How much is a custom name frame?', 'What is the cost of 3 bookmarks?', 'Can you deliver to my home?', 'When do you open?', 'Can I order an Urdu poetry frame?', 'Can I customize a Nikah keepsake?', 'Is there an Eid discount?', 'Can I get a personalized Telugu name design?', 'What is the cost of a bookmark and keychain?', 'Can I collect a custom frame tomorrow?']

def make_client():
    from openai import OpenAI
    key = os.getenv('GROQ_API_KEY')
    if not key:
        try:
            from google.colab import userdata
            key = userdata.get('GROQ_API_KEY')
        except Exception:
            pass
    if not key:
        raise RuntimeError('Set GROQ_API_KEY in your environment or Colab Secrets.')
    return OpenAI(api_key=key, base_url='https://api.groq.com/openai/v1')

def ask(client, question, system=None, temperature=0.2, history=None):
    messages = ([{'role':'system','content':system}] if system else [])
    messages += list(history or [])
    messages.append({'role':'user','content':question})
    response = client.chat.completions.create(model=MODEL, messages=messages, temperature=temperature, max_completion_tokens=1024)
    answer = response.choices[0].message.content or ''
    print(f'Q: {question}\nA: {answer}')
    if response.usage:
        print(f'Tokens: input={response.usage.prompt_tokens}, output={response.usage.completion_tokens}, total={response.usage.total_tokens}')
    return answer, response.usage

def first(client):
    ask(client, 'Can I order a custom name frame for tomorrow?', SHOP)

def temperature(client):
    for value in (0.2, 1.2):
        for trial in range(3):
            print(f'\nTemperature {value}, trial {trial+1}')
            ask(client, 'Write a tagline for Qalamora.', SHOP, value)

def hallucination(client):
    ungrounded = SHOP.split('FACTS:')[0] + 'RULES:' + SHOP.split('RULES:', 1)[1]
    for label, prompt in [('With facts', SHOP), ('Without facts', ungrounded)]:
        print(label)
        ask(client, 'Do you deliver to homes in Kakinada?', prompt)

def memory(client):
    intro = 'My name is Ravi.'
    reply, _ = ask(client, intro)
    print('Independent call:')
    ask(client, 'What is my name?')
    print('With conversation history:')
    ask(client, 'What is my name?', history=[{'role':'user','content':intro},{'role':'assistant','content':reply}])

def tokens(client):
    for question in ['How much does a custom name frame cost?', 'కస్టమ్ పేరు ఫ్రేమ్ ధర ఎంత?']:
        ask(client, question, SHOP)

def business(client):
    for question in QUESTIONS[:3]:
        ask(client, question, SHOP)

EXPERIMENTS = dict(first=first, temperature=temperature, hallucination=hallucination, memory=memory, tokens=tokens, business=business)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('experiment', choices=[*EXPERIMENTS, 'all'], nargs='?', default='all')
    args = parser.parse_args()
    client = make_client()
    for name in EXPERIMENTS if args.experiment == 'all' else [args.experiment]:
        print(f'\n=== {name.upper()} ===')
        EXPERIMENTS[name](client)

if __name__ == '__main__':
    main()
