"""The pop-up after "Add to cart": add-ons at a special price. build.py calls write_stand_ins() and apply().

It shows on every page, after any Add to cart, and the tapped button becomes a counter. The cards follow the site's product window (cards_v2): moment band, name,
stars, price with percentage off, one line on what it does. Front end: habit-upsell.js/css (hup-).

OFF is a PROPOSAL for the owner to approve. On the live shop each add-on price needs a Shopify
automatic discount (or an upsell app); the local fake cart prices them from the file written here.
Struck MRPs and star ratings are the same sample values the rest of the site uses.
"""
import json
import os

import cart_deals
import menu_v2
from cards_v2 import copy_for, products
from pdp_v2 import ASSET, ROOT

OFF = 15  # percent off the shop price, only while something full price is in the cart
MAX = 3  # most of one add-on that gets the price

GE, HIB = "golden-elixir-jar-50g", "hibiscus-infusion-25-sachets"
KANJI, SIX = "thanda-club-kanji-210ml", "kanji-trial-pack"
LATTE, CHOCO = "golden-latte-jar-90g", "habit-choco-bliss-15-sachets"

# handle -> (stand-in variant id, name, pack, what it does, picture handle)
POOL = {
    GE: (990000000201, "Golden Elixir", "25 sachets", "Turmeric cup that supports joints and digestion", GE),
    HIB: (990000000202, "Hibiscus", "25 sachets", "Tart, ruby-red and caffeine-free for your afternoons", HIB),
    SIX: (990000000203, "Kanji, 6 bottles", "6 × 210 ml", "Naturally fermented good bacteria for a happy gut", KANJI),
    LATTE: (990000000204, "Golden Latte", "90 g jar", "Warm haldi doodh to help you wind down", LATTE),
    CHOCO: (990000000205, "Choco Bliss", "15 sachets", "A chocolatey breakfast shake, made better", CHOCO),
}
PAIRS = {  # what goes best with the product on the page
    GE: [SIX, HIB, LATTE],
    KANJI: [GE, HIB, CHOCO],
}
DEFAULT = [GE, SIX, HIB, LATTE]


def offer(handle):
    stand_in, name, pack, line, pic = POOL[handle]
    variant = products()[handle]["variants"][0]
    shop = variant["price"]
    price = round(shop * (100 - OFF) / 10000) * 100  # whole rupees
    mrp = max(variant.get("compare_at_price") or 0, shop)
    moment, _, rating = copy_for(handle)
    return {"id": stand_in, "name": name, "pack": pack, "line": line, "moment": moment, "rating": rating,
            "price": price, "mrp": mrp, "percent": round((1 - price / mrp) * 100), "extra": OFF,
            "image": menu_v2.picture(pic), "url": f"/products/{pic}"}


def write_stand_ins():
    rows = []
    for handle in POOL:
        o = offer(handle)
        rows.append({"id": o["id"], "title": o["name"], "price": o["price"], "compare": o["mrp"],
                     "image": o["image"], "url": o["url"], "need": 1, "max": MAX})
    with open(os.path.join(ROOT, "src", "data", "upsell-products.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)


def apply(html, page):
    """On every page: any Add to cart opens the sheet and turns into a counter."""
    if page == "cart":
        return html
    handle = KANJI if page == "pages/how-kanji-is-made" else page.split("/")[-1] if page.startswith("products/") else None
    catalogue = products()
    first = [h for h in PAIRS.get(handle, DEFAULT) if h != handle]
    order = first + [h for h in POOL if h not in first and h != handle]

    def real(h):  # the shop variants that count as "they already added this one"
        family = [KANJI, SIX, "kanji-monthly-subscription"] if h == SIX else [h]
        return [v["id"] for f in family if f in catalogue for v in catalogue[f]["variants"]]

    config = json.dumps({"max": MAX, "freeAt": cart_deals.FREE_AT, "tiers": cart_deals.TIERS,
                         "offers": [{**offer(h), "real": real(h)} for h in order]}, ensure_ascii=False)
    # in the head, so it hears an add before the page's own scripts open the cart
    tags = (f'<link href="{ASSET}habit-upsell.css" rel="stylesheet" type="text/css" />\n'
            f"<script>window.HABIT_UPSELL={config}</script>\n"
            f'<script src="{ASSET}habit-upsell.js" defer></script>\n')
    return html.replace("</head>", tags + "</head>", 1)
