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
    # MISSION 5b:
    #   1. under budget (estimate_tokens) -> return messages unchanged
    #   2. cut = len(messages) - keep_last, moved back until messages[cut] is a "user" message
    #      (so a tool call is never separated from its result)
    #   3. ask the model for a summary of messages[1:cut]:
    #        llm.chat([{"role": "system", "content": SUMMARY_PROMPT},
    #                  {"role": "user", "content": transcript(old)}])
    #      (if the system message already has a MARKER, include that earlier summary too)
    #   4. return [system message + MARKER + summary] + messages[cut:]
    raise NotImplementedError("mission 5: compact")
