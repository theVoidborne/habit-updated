"""HABIT Points rules, in one place: the Python pages print them and the browser script reads them.

Reserve unlocking both ways (500 points, or ₹499 a year) is the owner's choice (2026-12-05).
Every other number here is a proposal and is tagged SAMPLE on the page.
"""
import json

RULES = {
    "paisePerPoint": 1000,                      # 1 point for every ₹10 spent
    "multiplier": {"club": 1, "reserve": 1.5, "private": 2},
    "welcome": 50,
    "pointValue": 50,                           # paise: 2 points = ₹1, the same rate as ₹100 off for 200
    "useMin": 50,                               # smallest spend, so the welcome points work on the first order
    "reserveAt": 500,
    "reserveFee": 499,
    "cup": 2,                                   # per logged cup
    "cups": 15,                                 # one round
    "cupBonus": {"7": 20, "15": 50},
    "four": 100,                                # first time all of the daily four have arrived
    "birthday": 20,
    "friend": 100,
    "word": 30,
    "rewards": [
        {"id": "ship", "cost": 100, "title": "Free delivery on one order", "short": "free delivery"},
        {"id": "off", "cost": 200, "title": "₹100 off your order", "short": "₹100 off"},
        {"id": "pouch", "cost": 400, "title": "A Golden Elixir pouch, on us", "short": "a free Golden Elixir"},
    ],
}


def earns(paise):
    return paise // RULES["paisePerPoint"]


def script():
    return f"<script>window.HabitRules={json.dumps(RULES, ensure_ascii=False)}</script>\n"
