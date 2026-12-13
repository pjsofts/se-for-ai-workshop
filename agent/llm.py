"""The API call. This is the only file that talks to a model provider.

Calling a chat model is one HTTP POST:

    we send:     {"model": "...", "messages": [the WHOLE conversation], "tools": [...]}
    we get back: {"choices": [{"message": {the model's ONE new message}}], ...}

The model remembers nothing between calls. Our code keeps the conversation
and sends all of it, every time.
"""

import json
import urllib.error
import urllib.request

from agent import config
from agent.fake_llm import fake_chat


def chat(messages: list[dict], tools: list[dict] | None = None) -> dict:
    """Send the conversation to the model. Return the model's new message."""
    if config.PROVIDER == "fake":
        return fake_chat(messages, tools)

    body = request_body(messages, tools)
    response = post_json(config.BASE_URL.rstrip("/") + "/chat/completions", body)
    return reply_message(response)


def request_body(messages: list[dict], tools: list[dict] | None = None) -> dict:
    """The JSON we send to the model."""
    body = {"model": config.MODEL, "messages": messages, "temperature": 0}
    if tools:
        body["tools"] = tools
    return body


def reply_message(response: dict) -> dict:
    """Take the model's new message out of the JSON it sent back."""
    message = response["choices"][0]["message"]
    reply = {"role": "assistant", "content": message.get("content")}
    if message.get("tool_calls"):
        reply["tool_calls"] = message["tool_calls"]
    return reply


def post_json(url: str, body: dict) -> dict:
    """Send a POST request with a JSON body and return the JSON answer."""
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {config.API_KEY}",
            "User-Agent": "workshop-agent/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=config.TIMEOUT) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        # 401: wrong key. 404: wrong URL or model name. 429: too many requests.
        details = error.read().decode("utf-8", "replace")[:300]
        raise RuntimeError(f"the model API answered HTTP {error.code}: {details}") from None


def estimate_tokens(messages: list[dict]) -> int:
    """A rough count: about 3 characters per token.

    Real tokenizers depend on the model. Persian usually needs more tokens than English.
    """
    return len(json.dumps(messages, ensure_ascii=False)) // 3
