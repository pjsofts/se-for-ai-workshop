"""A fake model, so everything works offline: no key, no internet, same answer every time.

It is not smart. It follows a few if-rules written for this workshop. But its
replies have exactly the same shape as a real model's replies, tool calls
included, so the rest of the code cannot tell the difference.

You don't need to read this file.
"""

import json
import re

NAME_IS = re.compile(r"(?:my name is|اسم من|اسمم)\s+([^\s.,!؟?،]+)", re.IGNORECASE)
ASKS_NAME = re.compile(r"what'?s my name|what is my name|اسمم چیه|اسم من چیست|اسمم چیست", re.IGNORECASE)
PACKAGE_ID = re.compile(r"\b([DWM]\d{1,2})\b", re.IGNORECASE)
OFFERED_ID = re.compile(r"\(id ([DWM]\d{1,2})\)")

CITIES = {"tehran": "Tehran", "isfahan": "Isfahan", "shiraz": "Shiraz", "mashhad": "Mashhad", "tabriz": "Tabriz",
          "تهران": "Tehran", "اصفهان": "Isfahan", "شیراز": "Shiraz", "مشهد": "Mashhad", "تبریز": "Tabriz"}

REMEMBER = ["remember", "یادت باشه", "یادت باشد", "به خاطر بسپار"]
BUY = ["buy", "بخر", "خرید"]
YES = ["yes", "ok", "sure", "بله", "آره", "باشه"]
NO = ["no", "نه", "نمی‌خوام", "نمیخوام"]
NETWORK = ["slow", "outage", "down", "not working", "no internet", "کند", "قطع", "آنتن", "وصل نمی"]
PACKAGES = ["packages", "which package", "بسته‌ها", "بسته ها", "چه بسته"]
ACCOUNT = ["plan", "balance", "data", "account", "بسته", "اعتبار", "حجم", "حساب", "شارژ"]
QUESTION = ["how", "what", "why", "?", "چطور", "چگونه", "چیست", "چیه", "؟", "آیا"]


def fake_chat(messages: list[dict], tools: list[dict] | None = None) -> dict:
    available = {tool["function"]["name"] for tool in tools or []}
    if messages[0]["content"].startswith("SUMMARIZE"):
        return text_reply(summarize(messages[-1]["content"]))
    if "run_tests" in available:
        return fake_coder(messages)

    question, calls = this_turn(messages)
    done = {name: result for name, result in calls}

    def step(name, arguments):
        if name in available and name not in done:
            return tool_reply(name, arguments, len(messages))
        return None

    reply = next_tool(question, done, messages, step)
    return reply or text_reply(answer(question, done, messages))


# ----------------------------------------------------------------------------- the rules


def next_tool(text, done, messages, step):
    """Which tool would a sensible model ask for next? None means: answer now."""
    if has(text, REMEMBER):
        return step("remember", {"fact": text})

    package_id = find_package(text) or (offered_package(messages) if has(text, YES) else None)
    if package_id and (has(text, BUY) or has(text, YES)):
        return step("buy_package", {"package_id": package_id})

    if has(text, NETWORK):
        city = city_in(text) or done.get("my_account", {}).get("city")
        if city is None:
            return step("my_account", {})
        if "check_outage" not in done:
            return step("check_outage", {"city": city})
        if done["check_outage"].get("outage"):
            return None
        if "my_account" not in done:
            return step("my_account", {})
        if done["my_account"].get("data_left_gb", 99) < 1:
            return step("list_packages", {})
        return None

    if has(text, PACKAGES):
        return step("list_packages", {})
    if has(text, ACCOUNT):
        return step("my_account", {})
    if has(text, QUESTION) and not ASKS_NAME.search(text):
        return step("search_help", {"query": text})
    return None


def answer(text, done, messages):
    """Write the final answer from the tool results."""
    fa = is_persian(text)

    if "buy_package" in done:
        result = done["buy_package"]
        if "denied" in result:
            return say(fa, "OK, I did not buy anything.", "باشه، چیزی نخریدم.")
        if result.get("error") == "not enough balance":
            return say(fa, f"Your balance ({money(result['balance_toman'])} toman) is not enough. "
                           f"This package costs {money(result['price_toman'])} toman.",
                       f"اعتبار شما ({money(result['balance_toman'])} تومان) کافی نیست. "
                       f"قیمت این بسته {money(result['price_toman'])} تومان است.")
        if "error" in result:
            return say(fa, f"Sorry, that did not work: {result['error']}.", f"متأسفم، انجام نشد: {result['error']}")
        return say(fa, f"Done: you bought {result['bought']}. You now have {result['data_left_gb']} GB "
                       f"and {money(result['balance_toman'])} toman.",
                   f"انجام شد: بسته {result['bought']} خریده شد. حالا {result['data_left_gb']} گیگابایت "
                   f"و {money(result['balance_toman'])} تومان اعتبار دارید.")

    if "remember" in done:
        return say(fa, "OK, I will remember that.", "باشه، یادم می‌ماند.")

    if "check_outage" in done:
        outage = done["check_outage"]
        if outage.get("outage"):
            return say(fa, f"There is an outage in {outage['city']} ({outage['area']}): {outage['cause']}. "
                           f"It should be fixed in about {outage['eta_hours']} hours. You don't need to buy anything.",
                       f"در {outage['city']} ({outage['area']}) قطعی داریم: {outage['cause']}. "
                       f"حدود {outage['eta_hours']} ساعت دیگر درست می‌شود. لازم نیست بسته‌ای بخرید.")
        if "list_packages" in done:
            account = done["my_account"]
            package = suggest(done["list_packages"]["packages"], account)
            return say(fa, f"There is no outage in {outage['city']}. Your data is almost finished "
                           f"({account['data_left_gb']} GB left). I suggest {package['name']} (id {package['id']}) "
                           f"for {money(package['price_toman'])} toman. Shall I buy it?",
                       f"در {outage['city']} قطعی نداریم. حجم اینترنت شما تقریباً تمام شده "
                       f"({account['data_left_gb']} گیگابایت مانده). پیشنهاد من {package['name']} (id {package['id']}) "
                       f"با قیمت {money(package['price_toman'])} تومان است. بخرم؟")
        extra = ""
        if "my_account" in done:
            extra = say(fa, f" You still have {done['my_account']['data_left_gb']} GB, so try restarting your phone.",
                        f" هنوز {done['my_account']['data_left_gb']} گیگابایت دارید؛ گوشی را یک بار خاموش و روشن کنید.")
        return say(fa, f"There is no outage in {outage['city']}.", f"در {outage['city']} قطعی نداریم.") + extra

    if "list_packages" in done:
        lines = [f"- {p['name']} (id {p['id']}): {money(p['price_toman'])}" for p in done["list_packages"]["packages"]]
        return say(fa, "Packages you can buy (price in toman):\n", "بسته‌های قابل خرید (قیمت به تومان):\n") + "\n".join(lines)

    if "my_account" in done:
        a = done["my_account"]
        return say(fa, f"{a['name']}, your plan is {a['plan']}. You have {a['data_left_gb']} GB left "
                       f"and {money(a['balance_toman'])} toman. It renews on {a['renews_on']}.",
                   f"{a['name']} عزیز، بسته شما {a['plan']} است. {a['data_left_gb']} گیگابایت حجم "
                   f"و {money(a['balance_toman'])} تومان اعتبار دارید. تمدید: {a['renews_on']}.")

    if "search_help" in done:
        results = done["search_help"].get("results") or []
        if not results:
            return say(fa, "I could not find a help article about that.", "مقاله‌ای درباره این موضوع پیدا نکردم.")
        top = results[0]
        body = " ".join(top["text"].splitlines()[1:4]).strip()
        return f"{top['title']}: {body}\n(source: {top['source']})"

    if ASKS_NAME.search(text):
        for message in reversed(messages[:-1]):
            found = NAME_IS.search(message.get("content") or "")
            if found:
                return say(fa, f"Your name is {found.group(1)}.", f"اسم شما {found.group(1)} است.")
        return say(fa, "Sorry, I don't know your name.", "متأسفم، اسم شما را نمی‌دانم.")
    if NAME_IS.search(text):
        name = NAME_IS.search(text).group(1)
        return say(fa, f"Nice to meet you, {name}! How can I help?", f"خوشبختم {name}! چطور می‌توانم کمک کنم؟")
    if offered_package(messages) and has(text, NO):
        return say(fa, "OK, I did not buy anything.", "باشه، چیزی نخریدم.")
    return say(fa, "Hi! I am the My Hamrah assistant. Ask me about your plan, a slow internet, or how to do something.",
               "سلام! من دستیار همراه من هستم. درباره بسته، اینترنت کند یا هر سؤال دیگری بپرسید.")


def suggest(packages, account):
    """The package with the same name as the customer's plan, or the cheapest one they can pay for."""
    for package in packages:
        if package["name"] == account["plan"] and package["price_toman"] <= account["balance_toman"]:
            return package
    affordable = [p for p in packages if p["price_toman"] <= account["balance_toman"]] or packages
    return min(affordable, key=lambda p: p["price_toman"])


def summarize(text):
    kept = []
    for line in text.splitlines():
        if line.startswith("- "):           # lines of an earlier summary
            kept.append(line)
        elif line.startswith("user:"):
            kept.append("- " + line[5:].strip()[:80])
    return "\n".join(kept[-10:])


# ----------------------------------------------------------------------------- the coding agent's script

BUG = "subtotal * discount_percent"
FIX = "subtotal * discount_percent / 100"


def fake_coder(messages):
    """The fake only knows one task: the demo bug in coder/example_project/cart.py."""
    _, calls = this_turn(messages)
    if not calls:
        return tool_reply("run_tests", {}, len(messages))

    names = [name for name, _ in calls]
    last_name, last = calls[-1]
    if last_name == "run_tests":
        if last.get("passed"):
            if "write_file" in names:
                return text_reply("I fixed the discount in cart.py: it took off the percent as a whole number "
                                  "(10 instead of 10%). Now it divides by 100, and all tests pass.")
            return text_reply("All tests pass already. There is nothing to fix.")
        if "write_file" in names:
            return text_reply("The tests still fail after my change. I am stopping here.")
        return tool_reply("search_code", {"text": "discount"}, len(messages))
    if last_name == "search_code":
        return tool_reply("read_file", {"path": "cart.py"}, len(messages))
    if last_name == "read_file":
        code = last.get("content", "")
        if BUG not in code or FIX in code:
            return text_reply("(The fake model only knows the demo bug. Set LLM_PROVIDER=openai to use a real model.)")
        return tool_reply("write_file", {"path": "cart.py", "content": code.replace(BUG, FIX)}, len(messages))
    if last_name == "write_file":
        if "denied" in last:
            return text_reply("OK, I did not change any file.")
        return tool_reply("run_tests", {}, len(messages))
    return text_reply("I am not sure what to do next.")


# ----------------------------------------------------------------------------- small helpers


def this_turn(messages):
    """The user's latest message, and the tool calls made since then: [(name, result), ...]."""
    names, results = {}, []
    question = ""
    for message in reversed(messages):
        if message["role"] == "user":
            question = message.get("content") or ""
            break
        if message["role"] == "tool":
            results.append((message["tool_call_id"], parse(message["content"])))
        for call in message.get("tool_calls") or []:
            names[call["id"]] = call["function"]["name"]
    results.reverse()
    return question, [(names[call_id], result) for call_id, result in results if call_id in names]


def offered_package(messages):
    """The package id the assistant offered in its last answer, if any."""
    for message in reversed(messages):
        if message["role"] == "assistant" and message.get("content"):
            found = OFFERED_ID.search(message["content"])
            return found.group(1) if found else None
    return None


def find_package(text):
    found = PACKAGE_ID.search(text)
    return found.group(1).upper() if found else None


def city_in(text):
    lowered = text.lower()
    return next((city for word, city in CITIES.items() if word in lowered), None)


def has(text, phrases):
    text = (text or "").lower().replace("‌", " ")
    return any(phrase.replace("‌", " ") in text for phrase in phrases)


def is_persian(text):
    return bool(re.search(r"[؀-ۿ]", text or ""))


def say(fa, english, persian):
    return persian if fa else english


def money(amount):
    return f"{amount:,}"


def parse(content):
    try:
        return json.loads(content)
    except (TypeError, ValueError):
        return {"text": content}


def text_reply(text):
    return {"role": "assistant", "content": text}


def tool_reply(name, arguments, number):
    call = {"id": f"call_{number}", "type": "function",
            "function": {"name": name, "arguments": json.dumps(arguments, ensure_ascii=False)}}
    return {"role": "assistant", "content": None, "tool_calls": [call]}
