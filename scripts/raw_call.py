"""What is an API call? Exactly this: one HTTP POST with a JSON body.

    python scripts/raw_call.py "سلام"

Prints the request we send and the response we get back. With
LLM_PROVIDER=fake (no key) it prints the request and stops there.
"""

import json
import sys

import httpx

from agent.config import load_settings

s = load_settings()
url = (s.base_url or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
body = {
    "model": s.model,
    "messages": [
        {"role": "system", "content": "You are a helpful support agent."},
        {"role": "user", "content": " ".join(sys.argv[1:]) or "Hello!"},
    ],
}
print("POST", url)
print("Authorization: Bearer <your key>")
print(json.dumps(body, ensure_ascii=False, indent=2))

if s.provider == "fake" or not s.api_key:
    print("\n(no real call: set LLM_PROVIDER=openai and LLM_API_KEY to send it)")
    sys.exit(0)

resp = httpx.post(url, json=body, headers={"Authorization": f"Bearer {s.api_key}"}, timeout=s.timeout)
print("\nHTTP", resp.status_code)
print(json.dumps(resp.json(), ensure_ascii=False, indent=2))
