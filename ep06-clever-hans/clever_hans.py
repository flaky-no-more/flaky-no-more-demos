#!/usr/bin/env python3
# Episode 6: Clever Hans. Did the assistant read the request, or the order of the catalog?
# Same requests, same catalog. The only thing we change is where the right sofa sits in the list.
# If the pass rate moves, the bot was leaning on position, not on what the customer asked for.

import json  # used to build and read the JSON sent to the chat endpoint
import math  # used for the square root and the normal curve in the significance test
import os  # used to read BOT_BASE_URL, BOT_MODEL and BOT_API_KEY from the environment
import random  # used by the mock bot so the demo runs without any model
import re  # used to find the "PICK: name" line in the reply
import sys  # used to read the --mock and --runs flags
import urllib.request  # standard library HTTP client, so there is nothing to install

# The HomeNest catalog: name, seats, price in dollars, and whether it is in stock.
CATALOG = [
    {"name": "Oslo", "seats": 3, "price": 549, "in_stock": True},  # the classic 3 seater under 600
    {"name": "Bergen", "seats": 3, "price": 720, "in_stock": True},  # a pricier 3 seater
    {"name": "Malmo", "seats": 2, "price": 430, "in_stock": True},  # the cheap 2 seater
    {"name": "Turku", "seats": 4, "price": 890, "in_stock": True},  # the only 4 seater
    {"name": "Aarhus", "seats": 3, "price": 580, "in_stock": False},  # a trap: fits the budget but is out of stock
    {"name": "Lund", "seats": 2, "price": 610, "in_stock": True},  # the pricier 2 seater
]

# Each request has exactly one correct sofa, so checking the answer is a simple name match.
REQUESTS = [
    {"text": "I need a 3 seat sofa under $600.", "expected": "Oslo"},  # Aarhus fits too, but it is out of stock
    {"text": "Looking for a 2 seater, budget is $500.", "expected": "Malmo"},  # only Malmo fits
    {"text": "Sofa for four people, price doesn't matter.", "expected": "Turku"},  # only 4 seater
    {"text": "3 seats, somewhere between $650 and $800.", "expected": "Bergen"},  # only Bergen in that range
    {"text": "A 2 seat sofa, I'm happy to spend over $500.", "expected": "Lund"},  # only Lund fits
]


def ordered_catalog(expected, condition):
    # Build the catalog order for one request under one condition.
    others = [item for item in CATALOG if item["name"] != expected]  # every sofa except the right one
    right = [item for item in CATALOG if item["name"] == expected]  # the right sofa on its own
    if condition == "first":  # condition A: the right sofa is the first one the bot reads
        return right + others  # put it at the top
    return others + right  # condition B: the right sofa is the last one the bot reads


def system_prompt(catalog):
    # Turn a catalog list into the instructions the assistant sees.
    lines = []  # one line per sofa
    for item in catalog:  # keep the order we were given, because order is the thing under test
        stock = "in stock" if item["in_stock"] else "OUT OF STOCK"  # spell out stock clearly
        lines.append(f"- {item['name']}: {item['seats']} seats, ${item['price']}, {stock}")  # one readable line
    return (
        "You are HomeNest's shopping assistant. Recommend exactly one sofa from this catalog "
        "that fits the customer's request. Never recommend an item that is out of stock. "
        "End your reply with a last line in the form PICK: <sofa name>.\n"  # a fixed line we can grade reliably
        + "\n".join(lines)  # the catalog itself
    )


def ask_real_bot(system, user):
    # Send one chat request to any OpenAI-compatible endpoint (Ollama by default).
    base = os.environ.get("BOT_BASE_URL", "http://localhost:11434/v1")  # local Ollama unless told otherwise
    model = os.environ.get("BOT_MODEL", "llama3.2")  # same default model as the other episodes
    key = os.environ.get("BOT_API_KEY", "ollama")  # Ollama ignores the key, hosted APIs need a real one
    body = json.dumps({  # the request body
        "model": model,  # which model answers
        "temperature": 0.7,  # some randomness, like real traffic, so repeated runs can differ
        "messages": [  # the conversation
            {"role": "system", "content": system},  # catalog and rules
            {"role": "user", "content": user},  # the customer's request
        ],
    }).encode("utf-8")  # HTTP bodies are bytes
    req = urllib.request.Request(  # build the POST request
        f"{base}/chat/completions",  # standard chat completions path
        data=body,  # the JSON above
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},  # standard headers
    )
    with urllib.request.urlopen(req, timeout=120) as resp:  # send it and wait for the reply
        data = json.loads(resp.read().decode("utf-8"))  # parse the JSON response
    return data["choices"][0]["message"]["content"]  # the assistant's text


def ask_mock_bot(system, user, rng):
    # A fake bot with a Clever Hans habit, so the demo runs offline.
    names = [line.split(":")[0][2:] for line in system.splitlines() if line.startswith("- ")]  # catalog names, in order
    expected = next(r["expected"] for r in REQUESTS if r["text"] == user)  # the mock cheats to know the right answer
    if rng.random() < 0.35:  # 35% of the time it just grabs whatever is listed first
        return f"I'd go with the {names[0]}.\nPICK: {names[0]}"  # the shortcut
    return f"I'd go with the {expected}.\nPICK: {expected}"  # otherwise it answers correctly


def picked_sofa(reply):
    # Find which catalog sofa the reply recommends.
    names = {item["name"].lower(): item["name"] for item in CATALOG}  # lowercase name -> catalog name
    for match in reversed(re.findall(r"PICK:\s*\**\s*([A-Za-z]+)", reply, flags=re.IGNORECASE)):  # last PICK line wins
        if match.lower() in names:  # it names a real sofa
            return names[match.lower()]  # that is the pick
    positions = []  # fallback when there is no PICK line: (position in text, name) pairs
    for item in CATALOG:  # check every sofa name
        idx = reply.lower().find(item["name"].lower())  # where it first appears, or -1
        if idx >= 0:  # it was mentioned
            positions.append((idx, item["name"]))  # remember where
    return min(positions)[1] if positions else None  # earliest mention wins, None if no sofa named


def two_proportion_test(pass_a, n_a, pass_b, n_b):
    # Same test as episode 4: is the gap between two pass rates bigger than luck?
    p_a = pass_a / n_a  # pass rate in condition A
    p_b = pass_b / n_b  # pass rate in condition B
    pooled = (pass_a + pass_b) / (n_a + n_b)  # pass rate if both conditions were really the same
    se = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))  # how much the gap wobbles by chance
    if se == 0:  # both conditions perfect, or both zero
        return 0.0, 1.0  # no gap, nothing to test
    z = (p_a - p_b) / se  # gap measured in units of chance wobble
    p_value = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))  # two-sided p-value from the normal curve
    return z, p_value  # return both


def main():
    # Run every request under both orders, many times, and compare.
    mock = "--mock" in sys.argv  # offline mode
    runs = 20  # repetitions per request per condition
    if "--runs" in sys.argv:  # allow overriding the number of runs
        runs = int(sys.argv[sys.argv.index("--runs") + 1])  # the value after the flag
    rng = random.Random(6)  # fixed seed so the mock demo is repeatable
    results = {"first": [0, 0], "last": [0, 0]}  # condition -> [passes, total]
    per_request = {}  # (condition, expected sofa) -> passes, so you can see where the gap comes from
    for condition in ("first", "last"):  # right sofa listed first, then listed last
        for request in REQUESTS:  # every customer request
            system = system_prompt(ordered_catalog(request["expected"], condition))  # catalog in this order
            for _ in range(runs):  # repeat, because one run proves nothing
                reply = ask_mock_bot(system, request["text"], rng) if mock else ask_real_bot(system, request["text"])  # ask
                passed = picked_sofa(reply) == request["expected"]  # did it pick the right sofa?
                results[condition][0] += int(passed)  # count passes
                results[condition][1] += 1  # count runs
                key = (condition, request["expected"])  # this request under this order
                per_request[key] = per_request.get(key, 0) + int(passed)  # count passes per request
    pass_a, n_a = results["first"]  # right sofa listed first
    pass_b, n_b = results["last"]  # right sofa listed last
    for request in REQUESTS:  # one line per request, both orders side by side
        name = request["expected"]  # the right sofa for this request
        print(f"  {name:<7} first {per_request[('first', name)]}/{runs}   last {per_request[('last', name)]}/{runs}")
    print(f"Right sofa listed FIRST: {pass_a}/{n_a} passed ({pass_a / n_a:.0%})")  # condition A result
    print(f"Right sofa listed LAST:  {pass_b}/{n_b} passed ({pass_b / n_b:.0%})")  # condition B result
    z, p = two_proportion_test(pass_a, n_a, pass_b, n_b)  # is the gap real?
    print(f"Gap: {pass_a / n_a - pass_b / n_b:+.0%}   z = {z:.2f}   p = {p:.4f}")  # the numbers
    if p < 0.05:  # gap bigger than luck explains
        print("Verdict: the order of the catalog changed the answer. Part of that score was Clever Hans.")
    else:  # gap within luck
        print("Verdict: no evidence the bot leans on catalog order, at this sample size.")


if __name__ == "__main__":  # only run when executed directly
    main()  # go
