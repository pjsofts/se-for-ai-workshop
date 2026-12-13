"""Talk to the My Hamrah assistant in your terminal.

    python chat.py            # the agent (mission 3 and later)
    python chat.py --simple   # plain chat, no tools (mission 1)

Commands: /messages shows the messages array, /tokens its size,
/forget starts a new conversation, /quit leaves.
"""

import json
import sys

from agent import accounts, config, memory
from agent.compaction import compact
from agent.conversation import chat_once
from agent.llm import estimate_tokens
from agent.loop import run_turn
from agent.prompting import system_prompt


def log_in() -> None:
    """Pretend login. In the real app, this is the SMS code screen."""
    everyone = accounts.load_all()
    phones = list(everyone)
    print("Log in as:")
    for number, phone in enumerate(phones, start=1):
        customer = everyone[phone]
        print(f"  {number}. {customer['name']} ({customer['city']}, {customer['data_left_gb']} GB left)")
    while True:
        choice = input("number [2]> ").strip() or "2"
        if choice.isdigit() and 1 <= int(choice) <= len(phones):
            accounts.PHONE = phones[int(choice) - 1]
            return
        print(f"  type a number from 1 to {len(phones)}")


def new_conversation() -> list[dict]:
    try:
        facts = memory.load(accounts.PHONE)
    except NotImplementedError:  # before mission 5
        facts = []
    return [{"role": "system", "content": system_prompt(accounts.me(), facts)}]


def compact_if_built(messages: list[dict]) -> list[dict]:
    try:
        return compact(messages, config.CONTEXT_BUDGET)
    except NotImplementedError:  # before mission 5
        return messages


def main() -> None:
    simple = "--simple" in sys.argv
    log_in()
    messages = new_conversation()
    print(f"\nmodel: {config.PROVIDER}   mode: {'simple chat' if simple else 'agent'}   (/quit to leave)")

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
            print(json.dumps(messages, ensure_ascii=False, indent=2))
            continue
        if text == "/tokens":
            print(f"{len(messages)} messages, about {estimate_tokens(messages)} tokens")
            continue
        if text == "/forget":
            messages = new_conversation()
            print("(a new messages array: the model now knows nothing about this conversation)")
            continue

        try:
            if simple:
                answer = chat_once(messages, text)
            else:
                messages = compact_if_built(messages)
                answer = run_turn(messages, text)
        except NotImplementedError as error:
            print(f"  (not built yet: {error}. Open the file and follow the MISSION comments.)")
            continue
        except RuntimeError as error:
            print(f"  (error: {error})")
            continue
        print(f"agent> {answer}")


if __name__ == "__main__":
    main()
