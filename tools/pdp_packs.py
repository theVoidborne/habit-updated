"""Pack options (1, 2, 3) on every product page that still uses the live layout. build.py calls apply().

Golden Elixir and Kanji have their own packs in pdp_v2.py. The two Kanji pack products have no page
of their own any more: they open the Kanji page with that pack chosen.
Pricing is the same step the cart already applies: three items, 10% off. Styles and cart: habit-packs.css/js.
"""
import json
import os

import menu_v2
from cards_v2 import products
from pdp_v2 import ASSET, ROOT, esc, local_img

OWN_PACKS = {"golden-elixir-jar-50g", "thanda-club-kanji-210ml"}
REDIRECT = {"kanji-trial-pack": 6, "kanji-monthly-subscription": 24}
KANJI_PDP = "/products/thanda-club-kanji-210ml"
SLOT = '<div class="habit-product-hero-block habit-product-hero-block--buttons"'
PACKS = [(1, "Pack of 1", "Add 2 for 10% off", 0), (2, "Pack of 2", "Add 1 for 10% off", 0), (3, "Pack of 3", "Best value", 10)]


def picker(product):
    handle = product["handle"]
    # the menu's close crops read better at thumbnail size than the posters with big lettering
    image = menu_v2.picture(handle) if handle in menu_v2.ITEMS else local_img(product["featured_image"])
    prices = {str(v["id"]): v["price"] for v in product["variants"]}
    cards = "".join(
        f'<button type="button" class="hpk-pack{" is-on" if n == 1 else ""}" data-hpk="{n}" data-off="{off}" aria-pressed="{"true" if n == 1 else "false"}">'
        + (f'<span class="hpk-badge">{off}% OFF</span>' if off else "")
        + '<span class="hpk-shot" aria-hidden="true">' + f'<i><img src="{image}" alt="" loading="lazy"></i>' * n + "</span>"
        f'<span class="hpk-name">{label}</span><span class="hpk-sub">{sub}</span><s></s><b></b></button>'
        for n, label, sub, off in PACKS)
    return (f'<div class="hpk" data-prices="{esc(json.dumps(prices))}"><span class="hpk-title">Pack size</span>'
            f'<div class="hpk-row" role="group" aria-label="Pack size">{cards}</div>'
            '<button type="button" class="hpk-add" hidden></button></div>\n')


def apply(html, page):
    handle = page.split("/")[-1]
    if handle in REDIRECT:
        target = f"{KANJI_PDP}?pack={REDIRECT[handle]}"
        return html.replace("<head>", f'<head>\n<script>location.replace("{target}")</script>', 1)
    product = products().get(handle)
    if handle in OWN_PACKS or not product or SLOT not in html:
        return html
    if not any(v.get("available", True) for v in product["variants"]):
        return html  # sold out: nothing to upgrade
    html = html.replace(SLOT, picker(product) + SLOT, 1)
    html = html.replace("</head>", f'<link href="{ASSET}habit-packs.css" rel="stylesheet" type="text/css" />\n</head>', 1)
    return html.replace("</body>", f'<script src="{ASSET}habit-packs.js" defer></script>\n</body>', 1)
