"""Mission 2: tools.

A tool is three things:
  1. a plain Python function that does the work,
  2. a schema (JSON) that describes it to the model: name, purpose, arguments,
  3. an entry in a table, so the name the model sends finds the function.

The model never runs anything. It only ASKS for a tool by name with JSON
arguments; your code decides whether and how to run it.
"""

import json

from agent import memory, rag
from agent.config import DATA, RUNTIME

# --------------------------------------------------------------------------
# 1. The functions (given): ordinary Python, testable without any model
# --------------------------------------------------------------------------


def get_plan(phone: str) -> dict:
    customers = json.loads((DATA / "customers.json").read_text(encoding="utf-8"))
    customer = customers.get(phone)
    if customer is None:
        return {"error": f"no customer with phone {phone}"}
    return customer


def check_outage(city: str) -> dict:
    outages = json.loads((DATA / "outages.json").read_text(encoding="utf-8"))
    return outages.get(city, {"city": city, "outage": False})


def create_ticket(phone: str, summary: str) -> dict:
    if not phone:
        return {"error": "a phone number is required to create a ticket"}
    RUNTIME.mkdir(exist_ok=True)
    path = RUNTIME / "tickets.jsonl"
    count = len(path.read_text(encoding="utf-8").splitlines()) if path.exists() else 0
    ticket = {"ticket_id": f"T-{1001 + count}", "phone": phone, "summary": summary}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(ticket, ensure_ascii=False) + "\n")
    return ticket


def search_faq(query: str) -> dict:
    return {"results": rag.search(query, k=2)}


def save_memory(fact: str) -> dict:
    memory.save(fact)
    return {"saved": fact}


# --------------------------------------------------------------------------
# 2. The schemas: how the model learns what each tool is for
# --------------------------------------------------------------------------


def _schema(name: str, description: str, properties: dict, required: list[str]) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {"type": "object", "properties": properties, "required": required},
        },
    }


SCHEMAS = [
    _schema("get_plan", "Look up a customer's current plan, remaining data and balance by phone number.",
            {"phone": {"type": "string", "description": "Mobile number, 11 digits, starting with 09"}},
            ["phone"]),
    _schema("check_outage", "Check whether there is a known network outage in a city.",
            {"city": {"type": "string", "description": "City name in English, e.g. Tehran"}},
            ["city"]),
    _schema("create_ticket", "Open a support ticket for a problem the agent cannot solve. Needs approval.",
            {"phone": {"type": "string"}, "summary": {"type": "string", "description": "One-line summary"}},
            ["phone", "summary"]),
    _schema("search_faq", "Search the operator's help articles (roaming, SIM, payment, porting...).",
            {"query": {"type": "string"}},
            ["query"]),
    _schema("save_memory", "Remember a fact about the user for future conversations.",
            {"fact": {"type": "string"}},
            ["fact"]),
]

# --------------------------------------------------------------------------
# 3. The table and the dispatcher
# --------------------------------------------------------------------------

FUNCTIONS = {
    "get_plan": get_plan,
    "check_outage": check_outage,
    "create_ticket": create_ticket,
    "search_faq": search_faq,
    "save_memory": save_memory,
}

# Tools that change something in the world wait for a person's yes.
NEEDS_APPROVAL = {"create_ticket"}


def execute(call: dict) -> str:
    """Run one tool call from the model and return the result as a JSON string.

    Errors go back to the model as data, never as a crash: the model can read
    "unknown tool" or "bad arguments" and try again or explain.
    """
    name = call["function"]["name"]
    if name not in FUNCTIONS:
        return json.dumps({"error": f"unknown tool {name!r}"})
    try:
        args = json.loads(call["function"]["arguments"] or "{}")
        result = FUNCTIONS[name](**args)
    except (json.JSONDecodeError, TypeError) as e:
        result = {"error": f"bad arguments for {name}: {e}"}
    except NotImplementedError as e:
        result = {"error": f"{name} is not implemented yet: {e}"}
    return json.dumps(result, ensure_ascii=False)
