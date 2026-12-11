"""Ready kits: one grid of all of them (hamper page), one short phone-first page per kit (where ads
land), one cart bar that counts what you add, and a "back to the kit" strip on product pages.

    python3 tools/kits_v2.py && python3 tools/hamper_v2.py && python3 tools/build.py

Pages written: /pages/kits/<slug>/
Styles and script: habit-kits.css, habit-kits.js (class prefix hkt-).

Prices are today's shop prices with the live hamper discount (3 items 10%, 5 15%, 7 18%, 8 20%).
Everything a kit adds shares one _habit_hamper id ("kits"), so each new item counts towards the
next step, in the cart as well as on the bar. No bundle products are needed on Shopify.
Kit line-ups are suggestions for the owner to confirm.
"""
import json
import os

from gifting_v2 import IMG, PAGES, prepare
from home_v2 import products, rupees, write_page
from pdp_v2 import ASSET, ROOT, esc

KITS_DIR = os.path.join(PAGES, "kits")
FILES = "/cdn/shop/files/"
CUP = ASSET + "habit-rcp-elixir.jpg"  # cup, not pouch: every Golden Elixir pack photo still carries the old brand
STYLES = ("habit-kits.css",)
SCRIPTS = ("habit-kits.js",)
TIERS = [(3, 10), (5, 15), (7, 18), (8, 20)]
GE = "golden-elixir-jar-50g"

# key: (handle, variant index, name, pack, picture, one line)
ITEMS = {
    "elixir": (GE, 0, "Golden Elixir", "Pouch · 25 sachets", CUP, "Lakadong turmeric and ginger."),
    "elixirjar": (GE, 1, "Golden Elixir jar", "Loose jar · 50 g", CUP, "Lakadong turmeric and ginger, loose."),
    "throat": ("sore-throat-infusion-jar-50g", 0, "Sore Throat", "Loose jar · 50 g", FILES + "SoreThroatHerbalInfusionAdvertisement.png", "A warm cup that soothes the throat."),
    "breathe": ("breathe-well-infusion-jar-50g", 0, "Breathe Well", "Loose jar · 50 g", IMG["breathe"], "A peppery cup that supports easier breathing."),
    "choco": ("habit-choco-bliss-15-sachets", 0, "Choco Bliss", "15 sachets", IMG["choco"], "Real cocoa, roasted seeds and nuts."),
    "kesar": ("habit-kesar-elaichi-15-sachets", 0, "Kesar Elaichi", "15 sachets", IMG["kesar"], "Saffron and cardamom with seeds and nuts."),
    "classic": ("habit-classic-unsweetened-15-sachets", 0, "Classic", "15 sachets", FILES + "ChatGPTImageSep29_2026_01_07_38AM.png", "Unsweetened nut and seed mix."),
    "latte": ("golden-latte-jar-90g", 0, "Golden Latte", "Jar · 90 g", IMG["latte"], "Golden turmeric milk for the evening."),
    "hib": ("hibiscus-infusion-25-sachets", 0, "Hibiscus", "Pouch · 25 sachets", IMG["hibpouch"], "Whole hibiscus. Brews ruby."),
    "rose": ("blue-rose-infusion-jar-20g", 0, "Blue Rose", "Loose jar · 20 g", FILES + "Blue_Rose_Sachet_Edition.png", "Brews blue, turns violet with lemon."),
    "kanji": ("kanji-trial-pack", 0, "Kanji", "Pack of 6 bottles", IMG["kanji"], "Slow-fermented beetroot and carrot."),
}


def K(slug, name, flag, tone, items, hook, day):
    return {"slug": slug, "name": name, "flag": flag, "tone": tone, "items": items, "hook": hook, "day": day}


# the four earlier ready boxes (season-change care is now the Winter Throat Kit) plus the new kits
KITS = [
    K("first-box", "The First Box", "Start here", "violet", ["elixir", "breathe", "choco"], "Not sure where to begin? One cup, one jar, one breakfast.",
      [("Morning", "choco"), ("Afternoon", "elixir"), ("Evening", "breathe")]),
    K("winter-throat", "Winter Throat Kit", "Smog season", "ink", ["throat", "breathe", "elixir"], "Delhi winter is hard on the throat. Three warm cups for it.",
      [("Morning", "elixir"), ("Afternoon", "breathe"), ("Night", "throat")]),
    K("30-day-habit", "30-Day Habit", "One a day", "sun", ["choco", "kesar"], "One sachet a day. A new flavour on day 16.",
      [("Days 1-15", "choco"), ("Days 16-30", "kesar")]),
    K("big-one", "The Big One", "Biggest saving", "coral", ["elixir", "breathe", "kanji", "choco", "latte"], "Five blends that cover the whole day.",
      [("Morning", "choco"), ("Lunch", "kanji"), ("Night", "latte")]),
    K("mum-and-dad", "For Mum and Dad", "Family", "pine", ["elixir", "kanji", "classic"], "Easy daily habits, nothing sweet to argue about.",
      [("Breakfast", "classic"), ("Lunch", "kanji"), ("Evening", "elixir")]),
    K("colour-cups", "Colour Cups", "To gift", "berry", ["hib", "rose", "elixir"], "Ruby, blue and gold in one box.",
      [("Morning", "elixir"), ("Afternoon", "hib"), ("Evening", "rose")]),
    K("golden-evenings", "Golden Evenings", "Turmeric", "gold", ["latte", "elixirjar"], "Turmeric two ways: a light brew and a warm latte.",
      [("After lunch", "elixirjar"), ("Night", "latte")]),
]

# the boxes offered in the empty side cart (habit-emptycart.js): they get a page each,
# but stay out of the kit grids
BOXES = [
    K("full-day", "The Full Day", "Unlocks everything", "gold", ["elixir", "hib", "kanji"], "A warm cup, a ruby one and a gut shot: your whole day.",
      [("Morning", "elixir"), ("Afternoon", "hib"), ("4 pm", "kanji")]),
    K("warm-and-gut", "Warm + Gut", "Two habits", "coral", ["elixir", "kanji"], "Turmeric in the morning, Kanji for the gut.",
      [("Morning", "elixir"), ("4 pm", "kanji")]),
]


def catalogue():
    P = products()
    out = {}
    for key, (handle, n, name, pack, img, line) in ITEMS.items():
        v = P[handle]["variants"][n]
        out[key] = {"handle": handle, "id": v["id"], "price": v["price"], "name": name, "pack": pack, "img": img, "line": line}
    return out


def rate(n):
    return next((p for need, p in reversed(TIERS) if n >= need), 0)


def sums(C, k):
    full = sum(C[i]["price"] for i in k["items"])
    off = rate(len(k["items"]))
    now = full - round(full * off / 100)
    return full, now, off


def link(C, k, i):
    return f'/products/{C[i]["handle"]}?kit={k["slug"]}'


def price(C, k):
    full, now, off = sums(C, k)
    if off:
        return f'<p class="hkt-price"><b>{rupees(now)}</b><s>{rupees(full)}</s><em>{off}% OFF</em></p>'
    return f'<p class="hkt-price"><b>{rupees(now)}</b><small>+1 item = 10% off</small></p>'


def buy(C, k, label, cls=""):
    ids = ",".join(str(C[i]["id"]) for i in k["items"])
    return (f'<div class="hkt-buy {cls}" data-hkt-kit="{k["slug"]}" data-name="{esc(k["name"])}" data-ids="{ids}">'
            f'<button type="button" class="hkt-btn" data-hkt-add>{label}</button>'
            f'<div class="hkt-qty" role="group" aria-label="Quantity of {esc(k["name"])}" hidden>'
            '<button type="button" data-hkt-step="-1" aria-label="Remove one">−</button><output aria-live="polite">0</output>'
            '<button type="button" data-hkt-step="1" aria-label="Add one more">+</button></div></div>')


def tile(C, k):
    """One kit at a glance. Each picture opens that product; the name opens the kit."""
    url = f'/pages/kits/{k["slug"]}/'
    shown = k["items"][:3]
    pics = "".join(f'<a href="{link(C, k, i)}" aria-label="{esc(C[i]["name"])}"><img src="{C[i]["img"]}" alt=""></a>' for i in shown)
    more = len(k["items"]) - len(shown)
    if more:
        pics += f'<a class="hkt-more" href="{url}">+{more}</a>'
    names = ", ".join(C[i]["name"] for i in k["items"])
    return (f'<li class="hkt-tile hkt-tone--{k["tone"]}"><div class="hkt-tile__pics">{pics}<i>{k["flag"]}</i></div>'
            f'<button type="button" class="hkt-tile__name" data-kb-peek="hkt-in-{k["slug"]}" aria-haspopup="dialog"><b>{k["name"]}</b>'
            f'<small>{len(k["items"])} items: {names}</small><u>See inside</u></button>'
            f'{price(C, k)}{buy(C, k, "Add to cart")}</li>')


def peek(C, k):
    """The mini list that opens when a kit is pressed. Each row opens that product."""
    rows = "".join(f'<li><a href="{link(C, k, i)}"><img src="{C[i]["img"]}" alt=""><span><b>{C[i]["name"]}</b><small>{C[i]["pack"]}</small></span>'
                   f'<strong>{rupees(C[i]["price"])}</strong><i aria-hidden="true">›</i></a></li>' for i in k["items"])
    return (f'<dialog class="hkt-peek" id="hkt-in-{k["slug"]}" aria-label="Inside {esc(k["name"])}"><div>'
            f'<header><span><small>Inside this box</small><b>{k["name"]}</b></span><button type="button" data-kb-close aria-label="Close">×</button></header>'
            f'<ul>{rows}</ul>{price(C, k)}{buy(C, k, "Add to cart")}'
            f'<a class="hkt-peek__page" href="/pages/kits/{k["slug"]}/">Open the kit page ›</a></div></dialog>')


def grid(C, kits, own=True):
    cards = "".join(tile(C, k) for k in kits)
    if own:
        cards += ('<li class="hkt-tile is-own"><a href="/pages/hamper/#hbx-shelf" data-hkt-own><span aria-hidden="true">+</span>'
                  '<b>Build your own</b><small>Any 3 items 10% off, up to 20%</small></a></li>')
    return f'<ul class="hkt-grid">{cards}</ul>' + "".join(peek(C, k) for k in kits)


def data(C):
    payload = {"tiers": TIERS, "freeAt": 36100,
               "ids": {str(i["id"]): {"img": i["img"]} for i in C.values()}}
    return f'<script type="application/json" data-hkt-data>{json.dumps(payload)}</script>'


def pdp(C, k):
    full, now, off = sums(C, k)
    n = len(k["items"])
    shelf = "".join(f'<a href="{link(C, k, i)}"><img src="{C[i]["img"]}" alt="{esc(C[i]["name"])}"></a>' for i in k["items"][:5])
    rows = "".join(
        f'<li><a href="{link(C, k, i)}"><img src="{C[i]["img"]}" alt="" loading="lazy"><span><b>{C[i]["name"]} <i aria-hidden="true">›</i></b>'
        f'<small>{C[i]["pack"]} · {rupees(C[i]["price"])}</small><small class="hkt-line">{C[i]["line"]}</small></span></a>'
        f'<div class="hkt-buy is-mini" data-hkt-one="{C[i]["id"]}"><button type="button" class="hkt-btn" data-hkt-add aria-label="Add only {esc(C[i]["name"])}">Add</button>'
        '<div class="hkt-qty" hidden><button type="button" data-hkt-step="-1" aria-label="Remove one">−</button><output>0</output>'
        '<button type="button" data-hkt-step="1" aria-label="Add one more">+</button></div></div></li>' for i in k["items"])
    day = "".join(f'<li><img src="{C[i]["img"]}" alt="" loading="lazy"><small>{when}</small><b>{C[i]["name"]}</b></li>' for when, i in k["day"])
    word = f"Add all {n} to cart" if n > 2 else "Add both to cart"
    saving = f"{rupees(full - now)} off when taken together" if off else "Add any third item for 10% off all of them"
    others = grid(C, [o for o in KITS if o is not k])
    return f"""<div class="hkt hkt-page hkt-tone--{k["tone"]}" data-hkt>{data(C)}
<nav class="hkt-top"><a href="/pages/hamper/">← All kits</a><a href="#more">Compare kits ↓</a></nav>
<div class="hkt-main">
<div class="hkt-hero"><span class="hkt-flag">{k["flag"]}</span><div class="hkt-shelf">{shelf}</div></div>
<div class="hkt-info">
  <h1>{k["name"]}</h1>
  <p class="hkt-hook">{k["hook"]}</p>
  {price(C, k)}
  <p class="hkt-per">{saving}</p>
  {buy(C, k, word, "is-main")}
  <h2 class="hkt-h">In this kit <small>or take just one</small></h2>
  <ul class="hkt-rows">{rows}</ul>
</div>
</div>
<section class="hkt-sec"><h2>Through your day</h2><ol class="hkt-day">{day}</ol></section>
<section class="hkt-sec hkt-faq"><div class="hkt-doc"><img src="{ASSET}habit-img-dr-aneet.jpg" alt="Dr. Aneet" loading="lazy"><p><b>Made by a physician.</b> Contains nothing artificial. <a href="/pages/about-habit/">About us →</a></p></div>
<details><summary>Can I buy only one?</summary><p>Yes. Tap Add beside it, or open its page.</p></details>
<details><summary>Is this medicine?</summary><p>No. These are foods: herbs, spices, seeds and nuts. They do not replace your doctor's advice.</p></details>
<details><summary>Is delivery free?</summary><p>Delivery is free once your cart reaches ₹361.</p></details></section>
<section class="hkt-sec" id="more"><h2>More kits</h2>{others}</section>
</div>"""


def hamper_section():
    C = catalogue()
    return (f'<section class="hbx-start hkt hkt-onhamper" data-hkt aria-labelledby="hbx-start">{data(C)}'
            '<div class="hbx-title"><h2 id="hbx-start">Ready kits</h2><button type="button" data-own>or build my own ↓</button></div>'
            f'{grid(C, KITS)}</section>')


def product_strip(html):
    """Product pages: arriving from a kit shows the way back to it."""
    C = catalogue()
    kits = {k["slug"]: {"name": k["name"], "price": rupees(sums(C, k)[1]), "off": sums(C, k)[2], "count": len(k["items"])} for k in KITS + BOXES}
    tags = (f'<link href="{ASSET}habit-kits.css" rel="stylesheet" type="text/css" />\n'
            f'<script>window.HABIT_KITS={json.dumps(kits)}</script>\n<script src="{ASSET}habit-kits.js" defer></script>\n')
    return html.replace("</body>", tags + "</body>", 1)


def pages(kits):
    C = catalogue()
    for k in kits:
        folder = os.path.join(KITS_DIR, k["slug"])
        prepare(folder, k["name"], f"/pages/kits/{k['slug']}")
        write_page(folder, {"kt_page": pdp(C, k)}, ["kt_page"], "kit " + k["slug"], styles=STYLES, scripts=SCRIPTS)


def main():
    pages(KITS + BOXES)
    stale = os.path.join(ROOT, "src", "data", "kit-products.json")  # stand-in kit products of the first version
    if os.path.exists(stale):
        os.remove(stale)


if __name__ == "__main__":
    main()
