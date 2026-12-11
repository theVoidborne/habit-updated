"""Subscriptions, rebuilt phone-first: ready plans, a monthly box that fills as you tap, one
continuous unlock bar, what it costs a day and keeps a year, and the controls up front.

    python3 tools/subs_v2.py && python3 tools/build.py

Confirmed on the live page: 15% off, free shipping, every 30/45/60 days, skip/swap/stop.
In Shopify today only Choco Bliss carries a selling plan (monthly): every other product needs
one before this page works on the live store, plus 45 and 60 day options.
Plan line-ups and the unlocks after the first item are proposals (SAMPLE).
Styles and script: habit-subs.css, habit-subs.js (class prefix hsb-).
"""
import json
import os

from cards_v2 import copy_for
from club_blocks import sample, wa
from home_v2 import products, rupees, write_page
from pdp_v2 import ROOT, esc

PAGE = os.path.join(ROOT, "src", "pages", "pages", "subscriptions")
FILES = "/cdn/shop/files/"
PLAN_ID = 2707259474  # the monthly "15% off" selling plan on the live store
RATE = 15

GE, BREATHE = "golden-elixir-jar-50g", "breathe-well-infusion-jar-50g"
KANJI, CHOCO = "kanji-monthly-subscription", "habit-choco-bliss-15-sachets"
LATTE, KESAR = "golden-latte-jar-90g", "habit-kesar-elaichi-15-sachets"
CLASSIC, THROAT = "habit-classic-unsweetened-15-sachets", "sore-throat-infusion-jar-50g"
HIB, HIBJAR, ROSE = "hibiscus-infusion-25-sachets", "hibiscus-infusion", "blue-rose-infusion-jar-20g"

# (handle, short name, pack, group, picture)
SHELF = [
    (GE, "Golden Elixir", "25 sachets", "brew", "GoldenElixirSeesawStillLife_5dc001ef-5b7b-4719-825e-6f73be5e680c.png"),
    (CHOCO, "Choco Bliss", "15 sachets", "stir", "ChocoBlissFlavorFatigueEndsHere.png"),
    (KANJI, "Kanji", "6 bottles", "pour", "SunlitKanjiBottlewithBeetrootGarnishes.png"),
    (BREATHE, "Breathe Well", "Jar · 50 g", "brew", "Breathe_Well_Infusion_Still_Life.png"),
    (LATTE, "Golden Latte", "Jar · 90 g", "stir", "Golden_Turmeric_Latte_Product_Display.png"),
    (KESAR, "Kesar Elaichi", "15 sachets", "stir", "ChatGPTImageSep26_2026_04_27_41PM.png"),
    (CLASSIC, "Classic, unsweetened", "15 sachets", "stir", "ChatGPTImageSep29_2026_01_07_38AM.png"),
    (HIB, "Hibiscus", "25 sachets", "brew", "Hibiscus_Infusion_Product_Poster.png"),
    (THROAT, "Sore Throat", "Jar · 50 g", "brew", "SoreThroatHerbalInfusionAdvertisement.png"),
    (HIBJAR, "Hibiscus jar", "Loose jar", "brew", "HibiscusInfusion_TwoIngredients.png"),
    (ROSE, "Blue Rose", "Loose jar · 20 g", "brew", "BlueRoseInfusionAdvertisement.png"),
]
TOP = (GE, CHOCO, KANJI, BREATHE)

# (id, name, line, handles, flag)  SAMPLE: line-ups
PLANS = [
    ("start", "The daily start", "A cup on waking, a mix at breakfast", [GE, CHOCO], "Easiest first plan"),
    ("day", "Morning to night", "Three moments, covered", [GE, KESAR, LATTE], ""),
    ("home", "The family shelf", "Something for everyone at home", [GE, CLASSIC, KANJI, BREATHE], "Unlocks the most"),
]

# (items needed, headline, detail, proposal?)
UNLOCKS = [
    (1, "15% OFF", "+ free shipping", False),
    (2, "2× points", "every delivery", True),
    (3, "Sampler", "a new blend to try", True),
    (4, "Dr. Aneet", "a monthly check-in", True),
]

FAQ = [
    ("Can I stop whenever I like?", "Yes. Skip, swap or stop from WhatsApp or your account. No calls, no forms."),
    ("How often will it come?", "Every 30, 45 or 60 days, your choice. You can change it later."),
    ("Is shipping really free?", "Yes, every subscription order ships free."),
    ("Why is Kanji priced differently?", "The monthly Kanji pack is already at the subscriber price of ₹60 a bottle, so no further discount is added on top."),
    ("What if I still have some left?", "Skip the next delivery or move to a longer gap. Nothing is wasted."),
]


def catalogue(P):
    out = {}
    for handle, name, pack, group, picture in SHELF:
        p = P.get(handle)
        if not p or not p.get("available", True):
            continue
        v = p["variants"][0]
        if handle == KANJI:
            full, price, plan = v.get("compare_at_price") or v["price"], v["price"], 0
        else:
            full, price, plan = v["price"], round(v["price"] * (100 - RATE) / 100), PLAN_ID
        out[handle] = {"id": v["id"], "name": name, "pack": pack, "group": group, "full": full, "price": price,
                       "plan": plan, "off": round((full - price) * 100 / full), "image": FILES + picture,
                       "line": copy_for(handle)[1]}
    return out


def money(paise):
    return rupees(int(round(paise / 100)) * 100)


def meter():
    marks = "".join(f'<li data-need="{n}"><b>{head}</b><i>{n}</i><small>{detail}</small></li>'
                    for n, head, detail, _ in UNLOCKS)
    return f'<div class="hsb-meter" data-meter><i aria-hidden="true"><u></u></i><ol aria-label="What your plan unlocks">{marks}</ol></div>'


def plan_card(C, pid, name, line, handles, flag):
    handles = [h for h in handles if h in C]
    full = sum(C[h]["full"] for h in handles)
    now = sum(C[h]["price"] for h in handles)
    inside = "".join(f'<li><img src="{C[h]["image"]}" alt="" loading="lazy"><span><b>{esc(C[h]["name"])}</b><small>{C[h]["pack"]}</small></span>'
                     f'<strong>{money(C[h]["price"])}</strong></li>' for h in handles)
    pics = "".join(f'<img src="{C[h]["image"]}" alt="">' for h in handles[:4])
    return (f'<article class="hsb-plan" data-plan-card>'
            f'<button type="button" class="hsb-plan__head" data-open aria-expanded="false" aria-controls="hsb-in-{pid}">'
            f'<span class="hsb-plan__pics">{pics}</span>'
            f'<span class="hsb-plan__text">' + (f"<i>{flag}</i>" if flag else "") + f'<b>{name}</b><small>{line}</small></span>'
            f'<span class="hsb-plan__price"><strong>{money(now / 30)}<small>/day</small></strong><em>{round((full - now) * 100 / full)}% OFF</em></span></button>'
            f'<div class="hsb-plan__body" id="hsb-in-{pid}" hidden><ul>{inside}</ul>'
            f'<p><span>{money(now)} every 30 days</span><s>{money(full)}</s></p>'
            f'<button type="button" class="hsb-cta" data-use="{",".join(handles)}">Choose this plan</button></div></article>')


def row(handle, item):
    top = " data-top" if handle in TOP else ""
    return (f'<li class="hsb-item" data-item="{handle}" data-group="{item["group"]}"{top}>'
            f'<a href="/products/{handle}" class="hsb-item__pic" aria-label="About {esc(item["name"])}"><img src="{item["image"]}" alt="" loading="lazy"></a>'
            f'<div class="hsb-item__text"><b>{esc(item["name"])}</b><p>{esc(item["line"])}</p>'
            f'<span><strong>{money(item["price"])}</strong><s>{money(item["full"])}</s><small>{item["pack"]}</small></span></div>'
            '<div class="hsb-item__act">'
            f'<button type="button" class="hsb-add" data-plus="{handle}" aria-label="Add {esc(item["name"])}">Add</button>'
            f'<div class="hsb-qty" hidden><button type="button" data-minus="{handle}" aria-label="One less {esc(item["name"])}">−</button><output>0</output>'
            f'<button type="button" data-plus="{handle}" aria-label="One more {esc(item["name"])}">+</button></div></div></li>')


def body(C):
    data = {"items": C, "unlocks": [[n, say] for n, say in zip((u[0] for u in UNLOCKS), ("15% off and free shipping", "double points", "a free sampler", "a monthly check-in with Dr. Aneet"))]}
    plans = "".join(plan_card(C, *p) for p in PLANS)
    rows = "".join(row(h, i) for h, i in C.items())
    chips = "".join(f'<button type="button" data-chip="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>'
                    for k, t in [("all", "All"), ("brew", "Brew"), ("stir", "Stir"), ("pour", "Kanji")])
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
    return f"""<div class="hsb" data-subs>
<script type="application/json" data-hsb-data>{json.dumps(data, ensure_ascii=False)}</script>
<section class="hsb-hero">
  <p class="hsb-kicker">Subscriptions</p>
  <h1>Never miss the cup that’s working.</h1>
  <p>Pick once. It arrives before you run out, at 15% off.</p>
  <ul><li><b>15% OFF</b>every order</li><li><b>Free</b>shipping</li><li><b>Anytime</b>skip or stop</li></ul>
</section>

<section class="hsb-sec" id="hsb-plans">
  <div class="hsb-title"><h2>Start with a plan</h2><a href="#hsb-shelf">or build my own ↓</a></div>
  <div class="hsb-plans">{plans}</div>
  <p class="hsb-fine">Plan line-ups {sample()}</p>
</section>

<div class="hsb-build">
  <section class="hsb-sec hsb-shelf" id="hsb-shelf">
    <div class="hsb-title"><h2>Build your box</h2></div>
    <div class="hsb-chips" role="group" aria-label="Show">{chips}</div>
    <ul class="hsb-list is-short">{rows}</ul>
    <button type="button" class="hsb-all" data-all>Show all {len(C)} ↓</button>
  </section>

  <aside class="hsb-side">
    <section class="hsb-box" id="hsb-box">
      <div class="hsb-box__top"><h2>Your plan</h2><button type="button" data-empty hidden>Clear</button></div>
      <p class="hsb-box__say" data-say aria-live="polite">Add your first item to unlock 15% off.</p>
      {meter()}
      <p class="hsb-box__note">Extras from 2 items up {sample()}</p>
      <ul class="hsb-lines" data-lines></ul>
      <div class="hsb-rhythm" role="group" aria-label="Delivery every">
        <span>Deliver every</span>
        <div><button type="button" data-days="30" aria-pressed="true">30 days</button><button type="button" data-days="45" aria-pressed="false">45 days</button><button type="button" data-days="60" aria-pressed="false">60 days</button></div>
      </div>
      <div class="hsb-sum" data-sum hidden>
        <div><strong data-day></strong><small>a day</small></div>
        <div class="is-keep"><strong data-year></strong><small>you keep in a year</small></div>
      </div>
      <p class="hsb-total" data-total hidden><span>Each delivery</span><b data-now></b><s data-was></s></p>
      <button type="button" class="hsb-cta" data-start>Pick a plan above</button>
      <p class="hsb-earn" data-earn hidden></p>
      <p class="hsb-msg" data-msg role="status"></p>
    </section>
  </aside>
</div>

<section class="hsb-sec">
  <div class="hsb-title"><h2>Your first 90 days</h2></div>
  <ol class="hsb-time" data-timeline></ol>
  <p class="hsb-fine">Dates assume you start today. The reminder before each delivery {sample()}</p>
</section>

<section class="hsb-sec hsb-control" data-account>
  <div class="hsb-title"><h2>You stay in charge</h2><small>Try it: preview only</small></div>
  <div class="hsb-account">
    <div class="hsb-account__next"><img src="{C[GE]["image"]}" alt=""><div><b>Golden Elixir</b><small>Next delivery <strong data-next></strong></small><small data-every>Every 30 days</small></div></div>
    <div class="hsb-account__acts"><button type="button" data-act="skip">Skip next</button><button type="button" data-act="now">Send now</button><button type="button" data-act="swap">Swap</button><button type="button" data-act="gap">Change gap</button><button type="button" data-act="pause">Pause</button><button type="button" data-act="stop">Stop</button></div>
    <p data-act-say aria-live="polite">One tap each. Nobody calls you to talk you out of it.</p>
  </div>
</section>

<section class="hsb-sec">
  <div class="hsb-title"><h2>Subscribe or buy once</h2></div>
  <table class="hsb-vs"><thead><tr><th scope="col"><span class="hsb-sr">Benefit</span></th><th scope="col">Subscribe</th><th scope="col">Once</th></tr></thead>
  <tbody><tr><th scope="row">15% off every order</th><td>✓</td><td>—</td></tr>
  <tr><th scope="row">Free shipping at any value</th><td>✓</td><td>Over ₹361</td></tr>
  <tr><th scope="row">Arrives before you run out</th><td>✓</td><td>—</td></tr>
  <tr><th scope="row">Skip, swap or stop</th><td>✓</td><td>—</td></tr></tbody></table>
</section>

<section class="hsb-ask">
  <h2>Not sure what to put in it?</h2>
  <p>Tell Dr. Aneet what your day looks like. The consultation is free.</p>
  <a class="hsb-cta" href="{wa("Hi Dr. Aneet, help me choose what to subscribe to.")}" target="_blank" rel="noopener">Ask on WhatsApp</a>
</section>

<section class="hsb-sec hsb-faq">{faq}</section>

<div class="hsb-bar" data-bar hidden>
  <div class="hsb-bar__track"><u data-bar-fill></u></div>
  <p data-bar-say></p>
  <div><button type="button" class="hsb-bar__money" data-peek><span data-bar-pics></span><span><b data-bar-now></b><small data-bar-sub></small></span></button>
  <button type="button" class="hsb-cta" data-start>Subscribe</button></div>
</div>
</div>"""


def main():
    write_page(PAGE, {"sb_main": body(catalogue(products()))}, ["sb_main"], "subscriptions v2",
               styles=("habit-subs.css",), scripts=("habit-subs.js",))


if __name__ == "__main__":
    main()
