"""What is an API call? Exactly this: one HTTP POST with a JSON body.

    python scripts/raw_call.py
    python scripts/raw_call.py "Hello!"

Uses only Python's standard library (no openai package), so you can see
every part: the URL, the headers, the JSON we send and the JSON we get back.
With LLM_PROVIDER=fake (no key) it prints the request and stops there.
"""

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent import config  # noqa: E402

url = config.BASE_URL.rstrip("/") + "/chat/completions"
body = {
    "model": config.MODEL,
    "messages": [
        {"role": "system", "content": "You are a helpful support agent. Answer briefly."},
        {"role": "user", "content": " ".join(sys.argv[1:]) or "Hello!"},
    ],
}

print("POST", url)
print("Content-Type: application/json")
print("Authorization: Bearer <your key>")
print(json.dumps(body, ensure_ascii=False, indent=2))

if config.PROVIDER == "fake" or not config.API_KEY:
    print("\n(no real call: set LLM_PROVIDER=openai, LLM_BASE_URL, LLM_API_KEY and LLM_MODEL in .env)")
    sys.exit(0)

request = urllib.request.Request(
    url,
    data=json.dumps(body).encode("utf-8"),
    headers={"Content-Type": "application/json", "Authorization": f"Bearer {config.API_KEY}"},
    method="POST",
)
try:
    with urllib.request.urlopen(request, timeout=config.TIMEOUT) as resp:
        status, payload = resp.status, json.loads(resp.read())
except urllib.error.HTTPError as e:  # 401 wrong key, 404 wrong URL or model, 429 too many requests...
    status, payload = e.code, e.read().decode("utf-8", "replace")

print("\nHTTP", status)
print(json.dumps(payload, ensure_ascii=False, indent=2) if isinstance(payload, dict) else payload)
if isinstance(payload, dict) and payload.get("choices"):
    print("\nThe answer is in choices[0].message.content:")
    print(payload["choices"][0]["message"]["content"])
