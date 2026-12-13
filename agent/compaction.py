"""Mission 5b: compaction.

Every call sends the whole messages array, and the model can only read so
much (its context window). A long chat gets slow, expensive, and at last too
big. Compaction keeps the last few messages as they are, and replaces the
older ones with a short summary that the model writes.
"""

from agent import llm

SUMMARY_PROMPT = ("SUMMARIZE the conversation below in a few short lines. Keep names, "
                  "packages, decisions and open problems. Drop greetings and small talk.")

MARKER = "\n\nSummary of the earlier conversation:\n"


def transcript(messages: list[dict]) -> str:
    """The messages as plain text lines, for the summary request."""
    lines = []
    for message in messages:
        if message["role"] == "tool":
            lines.append(f"tool result: {message['content'][:200]}")
        elif message.get("content"):
            lines.append(f"{message['role']}: {message['content']}")
    return "\n".join(lines)


def compact(messages: list[dict], budget: int, keep_last: int = 6) -> list[dict]:
    """Return a shorter messages array if this one is over the budget."""
    # MISSION 5c (about 14 lines):
    #   1. llm.estimate_tokens(messages) <= budget  -> return messages (the same list)
    #   2. cut = len(messages) - keep_last
    #      move cut back while messages[cut] is not a "user" message
    #      (so a tool call is never separated from its result); cut <= 1 -> return messages
    #   3. system, _, earlier_summary = messages[0]["content"].partition(MARKER)
    #   4. summary = llm.chat([{"role": "system", "content": SUMMARY_PROMPT},
    #                          {"role": "user", "content": earlier_summary + "\n" + transcript(messages[1:cut])}])["content"]
    #   5. return [{"role": "system", "content": system + MARKER + summary}] + messages[cut:]
    raise NotImplementedError("mission 5: compact")
