"""Make Your Own Hamper, rebuilt phone-first: ready boxes first, a box that fills as you tap,
one frozen bar with the next saving, and a last sheet for the note.

    python3 tools/hamper_v2.py && python3 tools/build.py

Keeps the live theme's mechanics, so it moves to Liquid unchanged: the same discount tiers and
codes (HABITHAMPER3/5/7/8), the same line item properties, /cart/add.js then /cart/update.js.
Ready box line-ups and their names are suggestions for the owner to confirm.
"""
import json
import os

from cards_v2 import copy_for
from home_v2 import products, rupees, write_page
from kits_v2 import hamper_section
from pdp_v2 import ROOT, esc

PAGE = os.path.join(ROOT, "src", "pages", "pages", "hamper")

GE = "golden-elixir-jar-50g"
BREATHE = "breathe-well-infusion-jar-50g"
KANJI = "kanji-trial-pack"
CHOCO = "habit-choco-bliss-15-sachets"
THROAT = "sore-throat-infusion-jar-50g"
LATTE = "golden-latte-jar-90g"
CLASSIC = "habit-classic-unsweetened-15-sachets"
KESAR = "habit-kesar-elaichi-15-sachets"
ROSE = "blue-rose-infusion-jar-20g"
HIB25 = "hibiscus-infusion-25-sachets"
HIBJAR = "hibiscus-infusion"

FILES = "/cdn/shop/files/"
# (handle, short name, pack, shelf group, picture). Sold-out, subscription and single-bottle listings are left out.
SHELF = [
    (GE, "Golden Elixir", "Pouch · 25 sachets", "brew", "GoldenElixirSeesawStillLife_5dc001ef-5b7b-4719-825e-6f73be5e680c.png"),
    (BREATHE, "Breathe Well", "Loose-leaf jar · 50 g", "brew", "Breathe_Well_Infusion_Still_Life.png"),
    (KANJI, "Kanji", "Pack of 6 bottles", "pour", "SunlitKanjiBottlewithBeetrootGarnishes.png"),
    (CHOCO, "Choco Bliss", "15 sachets", "stir", "ChocoBlissFlavorFatigueEndsHere.png"),
    (THROAT, "Sore Throat", "Loose-leaf jar · 50 g", "brew", None),
    (LATTE, "Golden Latte", "Jar · 90 g", "stir", "Golden_Turmeric_Latte_Product_Display.png"),
    (KESAR, "Kesar Elaichi", "15 sachets", "stir", None),
    (CLASSIC, "Classic, unsweetened", "15 sachets", "stir", "ChatGPTImageSep29_2026_01_07_38AM.png"),
    (ROSE, "Blue Rose", "Loose jar · 20 g", "brew", "Blue_Rose_Sachet_Edition.png"),
    (HIB25, "Hibiscus", "Pouch · 25 sachets", "brew", "Hibiscus_Infusion_Product_Poster.png"),
    (HIBJAR, "Hibiscus jar", "Loose jar", "brew", "HibiscusInfusion_TwoIngredients.png"),
]
TOP = (GE, BREATHE, KANJI, CHOCO)
CHIPS = [("all", "All"), ("brew", "Brew"), ("stir", "Stir"), ("pour", "Kanji")]

# (id, name, who it is for, handles, flag)
READY = [
    ("first", "The first box", "Not sure? Start here", [GE, BREATHE, CHOCO], "Our pick"),
    ("parents", "For Mum and Dad", "Easy daily habits", [GE, KANJI, CLASSIC], ""),
    ("season", "Season-change care", "Throat and breathing", [THROAT, BREATHE, GE], ""),
    ("big", "The big one", "Five blends, bigger saving", [GE, BREATHE, KANJI, CHOCO, LATTE], ""),
]

SHOW_KITS = True  # False brings back the four ready boxes in place of the pre-made kits

TIERS = [(3, 10), (5, 15), (7, 18), (8, 20)]
NOTES = [
    ("Get well", "Get well soon. One warm cup at a time."),
    ("Birthday", "Happy birthday. Here is to feeling good all year."),
    ("Thank you", "Thank you for everything. Now sit down and have a cup."),
    ("Thinking of you", "Fifteen days. Then tell me how you feel."),
]
FAQ = [
    ("Can I add the same blend twice?", "Yes. Tap + again. Every item counts towards your saving."),
    ("How does the saving work?", "3 items take 10% off, 5 take 15%, 7 take 18% and 8 or more take 20%. It applies to the hamper in your cart."),
    ("Who writes the note?", "We hand-write your words and tuck them into the box."),
    ("Can it go straight to them?", "Yes. Enter their address at checkout."),
]


def rate(n):
    return next((p for need, p in reversed(TIERS) if n >= need), 0)


def catalogue(P):
    out = {}
    for handle, name, pack, group, picture in SHELF:
        p = P.get(handle)
        if not p:
            continue
        v = p["variants"][0]
        image = FILES + picture if picture else p.get("featured_image")
        if isinstance(image, dict):
            image = image.get("src") or image.get("url")
        out[handle] = {"id": v["id"], "name": name, "pack": pack, "group": group, "price": v["price"],
                       "image": image, "line": copy_for(handle)[1], "sold": not v.get("available", True)}
    return out


def picture(item, cls=""):
    return f'<img class="{cls}" src="{esc(item["image"])}" alt="" loading="lazy">'


def ready_card(C, rid, name, who, handles, flag):
    """A closed row says what it costs; tapping it lists everything inside before anything is added."""
    handles = [h for h in handles if h in C and not C[h]["sold"]]
    full = sum(C[h]["price"] for h in handles)
    off = rate(len(handles))
    now = rupees(round((full - round(full * off / 100)) / 100) * 100)
    shown = handles[:3]
    pics = "".join(picture(C[h]).replace(' loading="lazy"', "") for h in shown)
    more = f"<u>+{len(handles) - 3}</u>" if len(handles) > 3 else ""
    inside = "".join(f'<li>{picture(C[h])}<span><b>{esc(C[h]["name"])}</b><small>{C[h]["pack"]}</small></span>'
                     f'<strong>{rupees(C[h]["price"])}</strong></li>' for h in handles)
    return (f'<div class="hbx-ready" data-ready-card>'
            f'<button type="button" class="hbx-ready__head" data-open aria-expanded="false" aria-controls="hbx-in-{rid}">'
            f'<span class="hbx-ready__pics{" is-four" if more else ""}">{pics}{more}</span>'
            f'<span class="hbx-ready__text">' + (f"<i>{flag}</i>" if flag else "")
            + f'<b>{name}</b><small>{who}</small>'
            f'<span class="hbx-ready__tag"><em>{off}% OFF</em>{len(handles)} items</span></span>'
            f'<span class="hbx-ready__price"><strong>{now}</strong><s>{rupees(full)}</s>'
            f'<span class="hbx-ready__see" data-see>See inside</span></span></button>'
            f'<div class="hbx-ready__body" id="hbx-in-{rid}" hidden><p>Inside this box</p><ul>{inside}</ul>'
            f'<button type="button" class="hbx-cta" data-ready="{rid}" data-items="{",".join(handles)}" data-label="Use this box · {now}">Use this box · {now}</button></div></div>')


def meter(cls):
    """One continuous bar, like the cart's: the four discounts are marks along it."""
    marks = "".join(f'<li data-need="{need}"><b>{off}% OFF</b><span>{need}</span><small>{need}{"+" if need == TIERS[-1][0] else ""} items</small></li>' for need, off in TIERS)
    return f'<div class="hbx-meter {cls}" data-meter><i aria-hidden="true"><u></u></i><ol aria-label="Hamper discounts by number of items">{marks}</ol></div>'


def row(handle, item):
    top = ' data-top' if handle in TOP else ""
    return (f'<li class="hbx-item" data-item="{handle}" data-group="{item["group"]}"{top}>'
            f'<a class="hbx-item__pic" href="/products/{handle}" aria-label="About {esc(item["name"])}">{picture(item)}</a>'
            f'<div class="hbx-item__text"><b>{esc(item["name"])}</b><p>{esc(item["line"])}</p>'
            f'<span><strong>{rupees(item["price"])}</strong><small>{item["pack"]}</small></span></div>'
            '<div class="hbx-item__act">'
            + ('<button type="button" class="hbx-add" disabled>Sold out</button>' if item["sold"] else
               f'<button type="button" class="hbx-add" data-plus="{handle}" aria-label="Add {esc(item["name"])} to the box">Add</button>'
               f'<div class="hbx-qty" hidden><button type="button" data-minus="{handle}" aria-label="Remove one {esc(item["name"])}">−</button>'
               f'<output>0</output><button type="button" data-plus="{handle}" aria-label="Add one more {esc(item["name"])}">+</button></div>')
            + "</div></li>")


def body(C):
    data = {"items": C, "tiers": TIERS, "top": [h for h in TOP if h in C], "freeAt": 36100}
    ready = "".join(ready_card(C, *r) for r in READY)
    chips = "".join(f'<button type="button" data-chip="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in CHIPS)
    rows = "".join(row(h, i) for h, i in C.items())
    notes = "".join(f'<button type="button" data-note="{esc(text)}">{label}</button>' for label, text in NOTES)
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
    ready_section = ('<section class="hbx-start" aria-labelledby="hbx-start"><div class="hbx-title"><h2 id="hbx-start">Pick a ready box</h2>'
                     f'<button type="button" data-own>or build my own ↓</button></div><div class="hbx-readies">{ready}</div></section>')
    return f"""<div class="hbx" data-hamper-v2>
<script type="application/json" data-hbx-data>{json.dumps(data, ensure_ascii=False)}</script>
<div class="hbx-head">
  <p class="hbx-kicker">Make your own hamper</p>
  <h1>A gift they will actually use.</h1>
  <p class="hbx-sub">Add more items, get a bigger discount:</p>
  {meter("is-top")}
</div>

{hamper_section() if SHOW_KITS else ready_section}

<aside class="hbx-side">
  <section class="hbx-box" id="hbx-box" aria-labelledby="hbx-boxh">
    <div class="hbx-box__top"><h2 id="hbx-boxh">Your box</h2><button type="button" data-empty hidden>Empty it</button></div>
    <p class="hbx-box__say" data-say aria-live="polite">Add any 3 to unlock 10% off.</p>
    {meter("is-dark")}
    <ol class="hbx-slots" data-slots></ol>
    <button type="button" class="hbx-suggest" data-suggest hidden></button>
    <div class="hbx-total" data-total hidden>
      <span data-count></span>
      <p><strong data-now></strong><s data-was></s><em data-off></em></p>
      <small data-extra></small>
    </div>
    <button type="button" class="hbx-cta" data-cta>Pick a ready box</button>
  </section>
</aside>

<section class="hbx-shelf" id="hbx-shelf" aria-labelledby="hbx-shelfh">
  <div class="hbx-title"><h2 id="hbx-shelfh">Add to your box</h2></div>
  <div class="hbx-chips" role="group" aria-label="Show">{chips}</div>
  <ul class="hbx-list is-short">{rows}</ul>
  <button type="button" class="hbx-all" data-all>Show all {len(C)} blends ↓</button>
</section>

<section class="hbx-faq" aria-label="Questions">
<ul class="hbx-trust"><li>Made by a physician</li><li>Nothing artificial</li><li>Hand-written note, free</li><li>Free delivery over ₹361</li></ul>
{faq}</section>

<div class="hbx-bar" data-bar hidden>
  {meter("is-dark is-slim")}
  <p class="hbx-bar__say" data-bar-say></p>
  <div class="hbx-bar__row">
    <button type="button" class="hbx-bar__peek" data-peek aria-label="See your box"><span data-pics></span><span class="hbx-bar__money"><b data-bar-now></b><small><s data-bar-was></s> <em data-bar-off></em></small></span></button>
    <button type="button" class="hbx-cta" data-cta></button>
  </div>
</div>

<dialog class="hbx-sheet" data-sheet aria-labelledby="hbx-sheeth">
  <form data-form>
    <div class="hbx-sheet__top"><h2 id="hbx-sheeth">Almost wrapped</h2><button type="button" data-close aria-label="Close">×</button></div>
    <div class="hbx-sheet__scroll">
      <ul class="hbx-lines" data-lines></ul>
      <button type="button" class="hbx-more" data-more>+ Add more</button>
      <fieldset class="hbx-note">
        <legend>Your note <span>free, we hand-write it</span></legend>
        <div class="hbx-note__chips">{notes}</div>
        <input type="text" name="to" maxlength="30" placeholder="Their name (optional)" aria-label="Their name">
        <textarea name="note" rows="2" maxlength="240" placeholder="Write it in your words, or tap one above" aria-label="Your note"></textarea>
        <div class="hbx-card" aria-hidden="true"><small data-card-to>For you,</small><p data-card-note>Your words go here.</p></div>
      </fieldset>
    </div>
    <div class="hbx-sheet__foot">
      <div class="hbx-sheet__sum"><span data-sheet-count></span><p><strong data-sheet-now></strong><s data-sheet-was></s><em data-sheet-off></em></p></div>
      <button type="submit" class="hbx-cta" data-submit>Add hamper to cart</button>
      <p class="hbx-msg" data-msg role="status"></p>
    </div>
  </form>
</dialog>
</div>"""


def main():
    write_page(PAGE, {"hm_builder": body(catalogue(products()))}, ["hm_builder"], "hamper v2",
               styles=("habit-hamper-v2.css", "habit-kits.css"), scripts=("habit-hamper-v2.js", "habit-kits.js"))


if __name__ == "__main__":
    main()
