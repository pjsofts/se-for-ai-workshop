"""Mission 5b: compaction.

The context window is a fixed-size buffer, and every call resends the whole
messages array: a long conversation gets slower, more expensive, and finally
too big. Compaction keeps the recent turns as they are and replaces the older
ones with a short summary written by the model.
"""

from agent.llm import LLM, estimate_tokens

SUMMARY_PROMPT = ("SUMMARIZE the conversation below in a few short lines. Keep names, phone numbers, "
                  "decisions and open problems. Drop greetings and small talk.")


MARKER = "\n\nSummary of the earlier conversation:\n"


def transcript(messages: list[dict]) -> str:
    lines = []
    for m in messages:
        if m["role"] == "tool":
            lines.append(f"tool result: {m['content'][:200]}")
        elif m.get("content"):
            lines.append(f"{m['role']}: {m['content']}")
    return "\n".join(lines)


def compact(messages: list[dict], llm: LLM, *, budget: int, keep_last: int = 6) -> list[dict]:
    if estimate_tokens(messages) <= budget:
        return messages

    # Cut only at a user message, so a tool call is never separated from its result.
    cut = len(messages) - keep_last
    while cut > 1 and messages[cut]["role"] != "user":
        cut -= 1
    if cut <= 1:
        return messages

    system, old, recent = messages[0], messages[1:cut], messages[cut:]
    # A summary from an earlier compaction is folded into the new one.
    base, _, earlier = system["content"].partition(MARKER)
    text = (f"(earlier summary)\n{earlier}\n" if earlier else "") + transcript(old)
    summary = llm.chat([
        {"role": "system", "content": SUMMARY_PROMPT},
        {"role": "user", "content": text},
    ])["content"]

    return [{"role": "system", "content": base + MARKER + summary}] + recent
