"""Your first LLM call with the openai library.

    python scripts/first_chat.py
    python scripts/first_chat.py "What is an API, in one sentence?"

Reads LLM_BASE_URL, LLM_API_KEY and LLM_MODEL from your .env file, so the same
code talks to AvalAI, Liara, OpenAI or any other OpenAI-compatible provider.
"""

import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),  # which provider
    api_key=os.getenv("LLM_API_KEY"),    # who you are (keep it secret)
)

question = " ".join(sys.argv[1:]) or "In one sentence, what is an API?"

response = client.chat.completions.create(
    model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "system", "content": "You are a helpful assistant. Answer briefly."},
        {"role": "user", "content": question},
    ],
)

print(response.choices[0].message.content)
usage = response.usage
if usage:
    print(f"\n(model: {response.model}, tokens in: {usage.prompt_tokens}, out: {usage.completion_tokens})")
