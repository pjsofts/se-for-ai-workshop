"""Mission 2: tools.

A tool is three things:
  1. a normal Python function that does the work,
  2. a schema: JSON that tells the model the tool's name, what it is for, and its arguments,
  3. a line in the FUNCTIONS table, so the name the model sends finds the function.

The model never runs anything. It only ASKS for a tool, by name, with JSON
arguments. Our code decides whether to run it.
"""

import json

from agent import accounts, config, memory, rag

# ----------------------------------------------------------------------------
# 1. The functions
# ----------------------------------------------------------------------------


def read_data(file_name: str):
    return json.loads((config.DATA / file_name).read_text(encoding="utf-8"))


def my_account() -> dict:
    return accounts.me()


def check_outage(city: str) -> dict:
    outages = read_data("outages.json")
    return outages.get(city.title(), {"city": city, "outage": False})


def list_packages() -> dict:
    return {"packages": read_data("packages.json")}


def buy_package(package_id: str) -> dict:
    packages = {package["id"]: package for package in read_data("packages.json")}
    package = packages.get(package_id.upper())
    if package is None:
        return {"error": f"there is no package with id {package_id}"}

    everyone = accounts.load_all()
    customer = everyone[accounts.PHONE]
    if customer["balance_toman"] < package["price_toman"]:
        return {"error": "not enough balance",
                "balance_toman": customer["balance_toman"], "price_toman": package["price_toman"]}

    customer["balance_toman"] -= package["price_toman"]
    customer["data_left_gb"] = round(customer["data_left_gb"] + package["gb"], 1)
    accounts.save_all(everyone)
    return {"bought": package["name"], "paid_toman": package["price_toman"],
            "balance_toman": customer["balance_toman"], "data_left_gb": customer["data_left_gb"]}


def search_help(query: str) -> dict:
    return {"results": rag.search(query)}


def remember(fact: str) -> dict:
    memory.save(accounts.PHONE, fact)
    return {"remembered": fact}


# ----------------------------------------------------------------------------
# 2. The schemas: how the model learns what each tool is for
# ----------------------------------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "my_account",
            "description": "Get the logged-in customer's plan, data left, balance and city.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_outage",
            "description": "Check if there is a network outage in a city. "
                           "Use it first when the internet is slow or not working.",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string", "description": "City name in English, like Tehran"}},
                "required": ["city"],
            },
        },
    },
    # MISSION 2a: write the schemas for list_packages, buy_package, search_help and remember.
    # Copy the two examples above. A good description says WHEN the model should use the tool.
    #   list_packages: no arguments
    #   buy_package:   one required string, "package_id"
    #   search_help:   one required string, "query"
    #   remember:      one required string, "fact"
]

# ----------------------------------------------------------------------------
# 3. The table, and running a tool call
# ----------------------------------------------------------------------------

FUNCTIONS = {
    "my_account": my_account,
    "check_outage": check_outage,
    "list_packages": list_packages,
    "buy_package": buy_package,
    "search_help": search_help,
    "remember": remember,
}

# Tools that change something (here: spend the customer's money) wait for a person's yes.
NEEDS_APPROVAL = {"buy_package"}


def execute(call: dict) -> str:
    """Run one tool call from the model. Return the result as a JSON string.

    Errors go back to the model as data, not as a crash. The model can read
    "unknown tool" or "bad arguments", then try again or explain.
    """
    # MISSION 2b (about 10 lines). A call looks like this:
    #   {"id": "call_1", "type": "function", "function": {"name": "check_outage", "arguments": "{\"city\": \"Tehran\"}"}}
    #
    #   1. name = call["function"]["name"]
    #      a name that is not in FUNCTIONS -> return json.dumps({"error": f"unknown tool {name}"})
    #   2. arguments = json.loads(call["function"]["arguments"] or "{}")   (a string -> a dict)
    #   3. result = FUNCTIONS[name](**arguments)
    #      put steps 2 and 3 inside try:
    #        except (TypeError, ValueError)  -> result = {"error": f"bad arguments for {name}: ..."}
    #        except NotImplementedError      -> result = {"error": f"{name} is not built yet"}
    #   4. return json.dumps(result, ensure_ascii=False)
    raise NotImplementedError("mission 2: execute")
