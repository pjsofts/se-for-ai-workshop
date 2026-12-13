"""The customer accounts, and who is logged in.

In the real app, the phone number comes from the login (an SMS code), not
from the chat. No tool takes a phone number, so the model cannot read or
change someone else's account, whatever the user types.
"""

import json

from agent import config

PHONE = "09120000002"  # who is logged in (chat.py changes it after the login)


def load_all() -> dict:
    """All accounts. After a purchase, the changed copy in .runtime/ is used."""
    changed = config.RUNTIME / "accounts.json"
    path = changed if changed.exists() else config.DATA / "accounts.json"
    return json.loads(path.read_text(encoding="utf-8"))


def save_all(accounts: dict) -> None:
    config.RUNTIME.mkdir(exist_ok=True)
    text = json.dumps(accounts, ensure_ascii=False, indent=2)
    (config.RUNTIME / "accounts.json").write_text(text, encoding="utf-8")


def me() -> dict:
    """The logged-in customer's account."""
    return load_all()[PHONE]
