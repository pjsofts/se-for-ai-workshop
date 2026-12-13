"""Talk to the agent in your terminal.

    python chat.py            # the agent (mission 3 and later)
    python chat.py --simple   # plain chat, no tools (mission 1)

Type /messages to print the messages array, /tokens for its estimated size,
/forget to start over with an empty history, /quit to leave.
"""

import json
import sys

from agent import memory
from agent.config import load_settings
from agent.conversation import Conversation, chat_once
from agent.llm import build_llm, estimate_tokens
from agent.loop import run_turn
from agent.prompting import system_prompt


def new_conversation() -> Conversation:
    try:
        facts = memory.load()
    except NotImplementedError:
        facts = []
    return Conversation(system_prompt(facts))


def main() -> None:
    settings = load_settings()
    llm = build_llm(settings)
    simple = "--simple" in sys.argv
    conv = new_conversation()
    print(f"provider={settings.provider}  mode={'simple chat' if simple else 'agent'}  (/quit to leave)")

    while True:
        try:
            text = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        if text == "/quit":
            break
        if text == "/messages":
            print(json.dumps(conv.messages, ensure_ascii=False, indent=2))
            continue
        if text == "/tokens":
            print(f"{len(conv.messages)} messages, about {estimate_tokens(conv.messages)} tokens")
            continue
        if text == "/forget":
            conv = new_conversation()
            print("(history cleared: the model now knows nothing about this conversation)")
            continue

        try:
            if simple:
                answer = chat_once(conv, llm, text)
            else:
                try:
                    answer = run_turn(conv, llm, text, budget=settings.context_budget)
                except NotImplementedError as e:
                    print(f"  (agent loop not ready yet: {e}; falling back to plain chat)")
                    answer = chat_once(conv, llm, text)
        except NotImplementedError as e:
            print(f"  (not built yet: {e}. Open the file and follow the MISSION comments.)")
            continue
        print(f"agent> {answer}")


if __name__ == "__main__":
    main()
