"""Home page v3: writes src/pages/home/hv2_*.html and a new layout.html.

    python3 tools/home_v2.py && python3 tools/club_v2.py && python3 tools/build.py

The live copy of the home layout is kept as layout.v1.html (delete the new layout.html and
rename it back to return to the live page). Styles and script: habit-home-v2.css, habit-home-v3.css,
habit-home-v2.js. Chat screenshots dropped into review-screenshots/home or /all appear at the bottom.
Anything not confirmed carries a SAMPLE tag.
"""
import json
import os
import re

from club_blocks import consult, floating, mint, sample, wa
import cards_v2
import points_rules
from points_rules import earns
from pdp_v2 import ASSET, LIVE, ROOT, apply_demo_mrp, esc, local_img, screenshots

HOME = os.path.join(ROOT, "src", "pages", "home")
FILES = "/cdn/shop/files/"

HIB, CHOCO, KANJI = "hibiscus-infusion-25-sachets", "habit-choco-bliss-15-sachets", "kanji-trial-pack"
GE, LATTE = "golden-elixir-jar-50g", "golden-latte-jar-90g"
THROAT, BREATHE, ROSE = "sore-throat-infusion-jar-50g", "breathe-well-infusion-jar-50g", "blue-rose-infusion-jar-20g"
KESAR, CLASSIC = "habit-kesar-elaichi-15-sachets", "habit-classic-unsweetened-15-sachets"
BOTTLE, MONTHLY = "thanda-club-kanji-210ml", "kanji-monthly-subscription"

# Shop by need: the shopper names their own problem first (self-selection), one tap to the product.
# The four products the owner wants pushed come first: Golden Elixir, Breathe Well, Kanji, Choco Bliss.
NEEDS = [
    ("Stiff mornings", GE, FILES + "GoldenElixirSeesawStillLife_5dc001ef-5b7b-4719-825e-6f73be5e680c.png", "100% 58%", 2.8),
    ("Easy breathing", BREATHE, FILES + "Breathe_Well_Infusion_Still_Life.png", "50% 30%", 1.6),
    ("Gut &amp; 4 pm", KANJI, FILES + "SunlitKanjiBottlewithBeetrootGarnishes.png", "42% 45%", 1.35),
    ("Breakfast", CHOCO, FILES + "Choco_Bliss_Plant_Nutrition_Pouch_2.png", "50% 55%", 1.35),
    ("Sore throat", THROAT, FILES + "SoreThroatHerbalInfusionAdvertisement.png", "50% 30%", 1.6),
    ("Night cup", LATTE, FILES + "Golden_Turmeric_Latte_Product_Display.png", "50% 32%", 1.6),
    ("Skin &amp; calm", ROSE, FILES + "Blue_Rose_Sachet_Edition.png", "50% 52%", 1.6),
]

# The opening banner is a picture with one button, not a checkout.
BANNER_IMG = FILES + "SunlitKanjiBottlewithBeetrootGarnishes.png"
BANNER_URL = "/collections/all"

# One-tap helpers offered by the mini cart to close the gap to free delivery: (handle, short name)
HELPERS = [(GE, "Golden Elixir"), (KANJI, "Kanji x6"), (BREATHE, "Breathe Well"), (CHOCO, "Choco Bliss")]
FREE_AT = 36100

# Bestsellers: the four the owner wants pushed. Everything else is reached through the three range
# cards (the live "Three ways to start" section), which open the collections.
# (handle, name, band, image or None)
BEST = [
    (GE, "Golden Elixir", "On waking", None),
    (BREATHE, "Breathe Well", "A warm, peppery cup", ASSET + "habit-best-breathe.jpg"),
    (KANJI, "Kanji · pack of 6", "Probiotic kanji", FILES + "SunlitKanjiBottlewithBeetrootGarnishes.png"),
    (CHOCO, "Choco Bliss", "Real cocoa", FILES + "Elegant_Choco_Bliss_Product_Reveal.png"),
]
# marked as the place to begin
START = {GE}

ICON = {
    "cup": '<path d="M4 9h12v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zM16 11h2a2.5 2.5 0 0 1 0 5h-2.4M8 3.5v2.5M12 3.5v2.5"/>',
    "leaf": '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-12 14M5 20c2-5 5-8 9-10"/>',
    "drop": '<path d="M12 3.5s6.5 7 6.5 11a6.5 6.5 0 0 1-13 0c0-4 6.5-11 6.5-11z"/>',
    "moon": '<path d="M19.5 14.5A8 8 0 0 1 9.5 4.500a8 8 0 1 0 10 10z"/>',
    "bowl": '<path d="M3.500 11h17a8.500 8.500 0 0 1-17 0zM9 7.500c0-2 2-2 2-4M13.500 7.500c0-2 2-2 2-4"/>',
    "bottle": '<path d="M10 3h4v4l2 3v10a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1V10l2-3zM8 14h8"/>',
}

# SAMPLE: no search analytics yet, so these are the likely ones. Four with pictures, the rest as words.
TREND_TILES = [
    ("Haldi &amp; ginger", "Golden Elixir", GE, FILES + "GoldenElixirSeesawStillLife_5dc001ef-5b7b-4719-825e-6f73be5e680c.png", "100% 58%", 2.8),
    ("Easy breathing", "Breathe Well", BREATHE, FILES + "Breathe_Well_Infusion_Still_Life.png", "50% 30%", 1.6),
    ("Gut-friendly drink", "Kanji", KANJI, FILES + "SunlitKanjiBottlewithBeetrootGarnishes.png", "50% 45%", 1.35),
    ("Cocoa breakfast", "Choco Bliss", CHOCO, FILES + "Choco_Bliss_Plant_Nutrition_Pouch_2.png", "50% 55%", 1.35),
]
TREND_WORDS = [("Sore throat tea", "/products/" + THROAT), ("Haldi doodh", "/products/" + LATTE),
               ("Caffeine-free", "/collections/earth-infused"), ("Plant protein", "/collections/habit"),
               ("Unsweetened mix", "/products/" + CLASSIC)]

FIND = [
    ("My mornings feel stiff", GE, "Lakadong turmeric and ginger, as a morning cup."),
    ("My breathing feels heavy", BREATHE, "A warm, peppery cup that supports easier breathing."),
    ("My gut feels off", KANJI, "Naturally fermented, one bottle before lunch."),
    ("I skip breakfast", CHOCO, "Roasted seeds and real cocoa, ready in a minute."),
    ("My throat is tired", THROAT, "A warm loose-leaf cup for a tired throat."),
    ("I want to wind down", LATTE, "A warm golden cup before bed."),
]

DAY = [
    ("Morning", "On waking, before chai", GE),
    ("Breakfast", "Stirred in a minute", CHOCO),
    ("Before lunch", "One 210 ml bottle", KANJI),
    ("Evening", "Warm and peppery", BREATHE),
]
DAY_SHORT = {GE: "Golden Elixir", CHOCO: "Choco Bliss", KANJI: "Kanji x6", BREATHE: "Breathe Well"}

# SAMPLE: stand-in quotes and chats until real ones are collected.
QUOTES = [
    ("q", "Radhika M.", "Warm, gingery and not medicinal. It has quietly replaced my second chai."),
    ("p", "tall", FILES + "SunlitKanjiBottlewithBeetrootGarnishes.png", "50% 50%"),
    ("q", "Neha A.", "Kanji that tastes like the one at home. My 4 pm cold drink is gone."),
    ("q", "Amit V.", "Takes two minutes at my desk."),
    ("p", "short", FILES + "Elegant_Choco_Bliss_Product_Reveal.png", "50% 70%"),
    ("p", "tall", FILES + "Breathe_Well_Infusion_Still_Life.png", "50% 40%"),
    ("q", "Shweta K.", "I like that I can read every ingredient on the front of the pack."),
    ("q", "Nitin A.", "The cup after a heavy dinner is the one I never skip now."),
    ("p", "short", FILES + "Golden_Turmeric_Latte_Product_Display.png", "50% 45%"),
    ("q", "Ananya G.", "My mother asked where I got it, then kept the pouch."),
]
CHATS = [
    ("Meera", "Today", "The Golden Elixir mornings are a thing now. Ordering two more", "Lovely to hear. Packing them today."),
    ("Rohit", "Yesterday", "Mum finished the Breathe Well jar. She wants another", "Sending it. Tell her warm, not boiling."),
    ("Simran", "Monday", "Choco Bliss has fixed my skipped breakfasts honestly", "That is the best thing we could read."),
]

FAQ = [
    ("Is delivery free?", "Yes, on every order over ₹361."),
    ("Can I pay cash on delivery?", "Yes. UPI, cards and cash on delivery are all accepted."),
    ("Do the infusions have caffeine?", "No. The herbal infusions are caffeine free."),
    ("Can I subscribe, and can I stop?", "Subscribers get 15% off every order and free shipping. Skip or cancel anytime."),
    ("How do I speak to Dr. Aneet?", "Message +91 99102 58919 on WhatsApp for a free consultation."),
    ("Are these medicines?", "No. They are daily foods made to be part of a routine, not a treatment."),
]


DAY_PICS = {BREATHE: ASSET + "habit-best-breathe.jpg", CHOCO: FILES + "Elegant_Choco_Bliss_Product_Reveal.png"}


def rupees(paise):
    return f"₹{paise // 100:,}"


def section(name, body):
    return f'<div id="shopify-section-hv2-{name}" class="shopify-section hv2">\n{body}\n</div>\n'


def price(v):
    mrp = v.get("compare_at_price") or 0
    off = round((mrp - v["price"]) * 100 / mrp) if mrp > v["price"] else 0
    return (f'<p class="hv2-price"><b>{rupees(v["price"])}</b>'
            + (f'<s>{rupees(mrp)}</s><em>{off}% OFF</em>' if off else "") + "</p>")


def add_button(p, label="Add to cart"):
    # .js-grid-cart inside [data-habit-product-title] is the theme's own add button; after adding it turns into a quantity box.
    return f'<button type="button" class="hv2-btn js-grid-cart" data-id="{p["variants"][0]["id"]}">{label}</button>'


def promo(P):
    """The owner's banner slot: one product, a combo, a sale or an announcement, set in src/data/banner.json.
    All four are in the page so each can be previewed with ?banner=<key>; only the 'live' one shows."""
    cfg = json.load(open(os.path.join(ROOT, "src", "data", "banner.json"), encoding="utf-8"))
    cards = []
    for key, b in cfg["banners"].items():
        items = [P[h] for h in b["products"]]
        pics = "".join(f'<img src="{src}" alt="" loading="lazy" style="object-position:{pos}">' for src, pos in b["images"])
        money, action, hold = "", "", ""
        if len(items) == 1:
            money = price(items[0]["variants"][0])
            action = add_button(items[0], b["button"])
            hold = f' data-habit-product-title="{esc(items[0]["title"])}"'
        elif items:
            total = sum(p["variants"][0]["price"] for p in items)
            ids = ",".join(str(p["variants"][0]["id"]) for p in items)
            ships = " · ships free" if total >= FREE_AT else ""
            money = f'<p class="hv2-price"><b>{rupees(total)}</b><span>for both{ships}</span></p>'
            action = f'<button type="button" class="hv2-btn" data-add-all="{ids}">{b["button"]}</button>'
        text, url = b["link"]
        out_of_site = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
        more = f'<a class="{"hv6-promo__more" if action else "hv2-btn"}" href="{url}"{out_of_site}>{text} →</a>'
        main = url if not items or len(items) > 1 else "/products/" + b["products"][0]
        cards.append(
            f'<article class="hv6-promo__card" data-banner="{key}" style="--c:{b["colour"]}"{hold}{"" if key == cfg["live"] else " hidden"}>'
            f'<a class="hv6-promo__pics" href="{main}"{out_of_site if main == url else ""} aria-label="{esc(b["title"])}">{pics}</a>'
            f'<div class="hv6-promo__say"><p class="hv6-promo__tag">{b["tag"]}{" " + sample() if b["sample"] else ""}</p>'
            f'<h2>{b["title"]}</h2><p>{b["line"]}</p>{money}<div class="hv6-promo__go">{action}{more}</div></div></article>')
    return f"""  <section class="hv6-promo" aria-label="What is on now">{"".join(cards)}</section>"""


def build(P):
    out = {}
    out["hv6_promo"] = promo(P)

    needs = "".join(
        f'<a class="hv2-need" href="/products/{h}"><span><img src="{img}" alt="" style="object-position:{pos};transform:scale({z});transform-origin:{pos}" loading="eager"></span><small>{label}</small></a>'
        for label, h, img, pos, z in NEEDS)
    out["hv2_needs"] = f"""  <div class="hv2-note">Free shipping over ₹361 <i></i> 10% off your first order</div>
  <nav class="hv2-needs" aria-label="Shop by need">{needs}</nav>"""

    out["hv2_banner"] = f"""  <section class="hv5-banner">
    <img src="{BANNER_IMG}" alt="HABIT slow-fermented Kanji with beetroot and carrot" fetchpriority="high">
    <div><p>Dr. Aneet’s HABIT · made by a physician</p><h1>Make it a <em>daily</em> habit.</h1><a class="hv5-shop" href="{BANNER_URL}">Shop now <span aria-hidden="true">→</span></a></div>
  </section>"""

    tiles = "".join(
        f'<a class="hv5-tile" href="/products/{h}"><span><img src="{img}" alt="" style="object-position:{pos};transform:scale({z});transform-origin:{pos}"></span><div><b>{term}</b><small>{name}</small></div></a>'
        for term, name, h, img, pos, z in TREND_TILES)
    words = "".join(f'<a href="{url}">{label}</a>' for label, url in TREND_WORDS)
    hints = "|".join(["Golden Elixir", "Breathe Well", "Kanji", "Choco Bliss"])
    search = icon('<circle cx="11" cy="11" r="6.500"/><path d="M16 16l4.500 4.500"/>')
    out["hv2_trending"] = f"""  <section class="hv5-trend">
    <button type="button" class="hv5-search" data-search-open data-hints="{hints}">{search}<span>Search for “<b data-hint>Golden Elixir</b>”</span></button>
    <h2>Trending searches {sample()}</h2>
    <div class="hv5-tiles">{tiles}</div>
    <div class="hv5-words">{words}</div>
  </section>"""

    out["hv2_trust"] = """  <ul class="hv2-trust">
    <li><b>29 years</b><span>of a physician’s practice</span></li>
    <li><b>Nothing artificial</b><span>real herbs, seeds and ferments</span></li>
    <li><b>Free consultation</b><span><a href="#hv3-consult">talk to Dr. Aneet →</a></span></li>
    <li><b>UPI · Cards · COD</b><span>pay the way you like</span></li>
  </ul>"""

    cards = "".join(
        f'<article class="hv6-item card habit-reference-card hpc" data-habit-product-title="{esc(P[h]["title"])}">'
        + cards_v2.window(h, short, f'<img src="{img or local_img(P[h]["featured_image"])}" alt="{esc(short)}" loading="lazy">',
                          P[h]["variants"][0], band=band, badge="Start here" if h in START else "")
        + "</article>"
        for h, short, band, img in BEST)
    out["hv6_best"] = f"""  <section class="wrap sec hv6-best" id="hv3-shop">
    <div class="sec-h"><h2>Bestsellers.</h2><a class="mlink" href="/collections/bestseller">Shop all products →</a></div>
    <p class="hpc-note">Star ratings are <span>sample</span></p>
    <div class="hv6-best__grid">{cards}</div>
  </section>"""

    chips = "".join(f'<button type="button" data-find="{i}" aria-pressed="false">{q}</button>' for i, (q, _, _) in enumerate(FIND))
    results = "".join(
        f'<article class="hv2-pick" data-pick="{i}" data-habit-product-title="{esc(P[h]["title"])}" hidden>'
        f'<a href="/products/{h}"><img src="{local_img(P[h]["featured_image"])}" alt="{esc(P[h]["title"])}" loading="lazy"></a>'
        f'<div><p class="hv2-kicker">Because “{q.lower().replace("my ", "your ").replace("i ", "you ")}”</p><h3>{esc(P[h]["title"])}</h3><p>{why}</p>'
        f'{price(P[h]["variants"][0])}{add_button(P[h])}<a class="hv2-link" href="/products/{h}">Read more →</a></div></article>'
        for i, (q, h, why) in enumerate(FIND))
    out["hv2_find"] = f"""  <section class="hv2-find" id="hv2-find">
    <header class="hv2-head"><p class="hv2-kicker">One tap · we pick for you</p><h2>Which sounds like you?</h2></header>
    <div class="hv2-chips">{chips}</div>
    <div class="hv2-picks" aria-live="polite">{results}</div>
  </section>"""

    # each of the four can be bought on its own or opened; "Add all four" stays underneath
    steps = "".join(
        f'<li data-habit-product-title="{esc(P[h]["title"])}"><a href="/products/{h}"><img src="{DAY_PICS.get(h) or local_img(P[h]["featured_image"])}" alt="{esc(P[h]["title"])}" loading="lazy"></a>'
        f'<div><small>{when}</small><b><a href="/products/{h}">{DAY_SHORT[h]}</a></b><span>{how}</span><em>{rupees(P[h]["variants"][0]["price"])}</em></div>'
        f'<div class="hv6-own">{add_button(P[h])}<a class="hv6-own__view" href="/products/{h}" aria-label="View {DAY_SHORT[h]}">View product →</a></div></li>'
        for when, how, h in DAY)
    total = sum(P[h]["variants"][0]["price"] for _, _, h in DAY)
    ids = ",".join(str(P[h]["variants"][0]["id"]) for _, _, h in DAY)
    ships = '<p class="hv3-ships">✓ This set ships free</p>' if total >= FREE_AT else ""
    out["hv2_day"] = f"""  <section class="hv2-sec">
    <header class="hv2-head"><h2>Your daily four</h2><p>One for each moment you already have.</p></header>
    <ol class="hv2-day hv5-four">{steps}</ol>
    {ships}
    <button type="button" class="hv2-btn hv2-btn--wide" data-add-all="{ids}">Add all four · {rupees(total)}</button>
    <p class="hp-earn hp-earn--wide">✦ Earns {earns(total)} points, plus {points_rules.RULES["four"]} the first time all four arrive {sample()}</p>
    <p class="hv2-fine">Any box of 3 or more: 15% off MRP, applied at checkout. {sample()}</p>
  </section>"""

    out["hv2_consult"] = consult()
    out["hv2_club"] = mint()

    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
    out["hv2_faq"] = f"""  <section class="hv2-sec hv2-faq"><header class="hv2-head"><h2>Before you order</h2></header>{faq}</section>"""

    shots = screenshots("home")
    if shots:
        chats = "".join(f'<a class="hv3-shot" href="{u}" target="_blank" rel="noopener"><img src="{u}" alt="Customer message screenshot {i + 1}" loading="lazy"></a>'
                        for i, u in enumerate(shots))
    else:
        chats = "".join(
            f'<article class="hv3-chat"><header><i>{n[0]}</i><b>{n}</b>{sample()}</header><div><small>{day}</small><p>{m}</p><p class="is-us">{r}</p></div></article>'
            for n, day, m, r in CHATS)
    tiles = []
    for item in QUOTES:
        if item[0] == "q":
            _, who, text = item
            initials = "".join(w[0] for w in who.split())[:2]
            tiles.append(f'<article class="hv3-wall__q"><span>★★★★★</span><p>{text}</p><div><i>{initials}</i><b>{who}</b></div></article>')
        else:
            _, size, img, pos = item
            tiles.append(f'<figure class="hv3-wall__p hv3-wall__p--{size}"><img src="{img}" alt="" loading="lazy" style="object-position:{pos}"></figure>')
    out["hv2_reviews"] = f"""  <section class="hv2-sec hv3-reviews" id="hv3-reviews">
    <header class="hv2-head"><h2>What people <em>say</em></h2><p>{sample()} stand-in quotes, chats and photos</p></header>
    <div class="hv3-chats" data-rail>{chats}</div>
    <div class="hv3-wall" data-wall>{"".join(tiles)}</div>
    <button type="button" class="hv2-btn hv2-btn--line hv3-wall__more" data-wall-more>Show more</button>
  </section>"""

    k = P[KANJI]
    out["hv2_last"] = f"""  <section class="hv4-last" data-habit-product-title="{esc(k["title"])}">
    <p class="hv2-kicker">Still deciding?</p>
    <h2>Start with six bottles.</h2>
    <div class="hv4-last__row"><a href="/products/{KANJI}"><img src="{FILES}SunlitKanjiBottlewithBeetrootGarnishes.png" alt="Kanji" loading="lazy"></a>
      <div><b>Kanji · pack of 6</b>{price(k["variants"][0])}</div></div>
    {add_button(k)}
    <a class="hv4-last__ask" href="{wa("Hi Dr. Aneet, I am not sure which one to start with.")}" target="_blank" rel="noopener">Or let Dr. Aneet choose, free on WhatsApp →</a>
  </section>
{floating()}
{dock(P)}"""
    return out


def icon(path):
    return f'<svg viewBox="0 0 24 24" width="23" height="23" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>'


def dock(P):
    """Phone only: a floating mini cart over a tab bar that holds the five things a shopper needs."""
    helpers = json.dumps([{"id": P[h]["variants"][0]["id"], "name": n, "price": P[h]["variants"][0]["price"]} for h, n in HELPERS])
    shop = icon('<path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/>')
    pick = icon('<path d="M12 3.500l2.200 5.300 5.300 2.200-5.300 2.200L12 18.500l-2.200-5.300L4.500 11l5.300-2.200zM18.500 16.500v4M16.500 18.500h4"/>')
    club = icon('<path d="M3.500 6.500h17v11h-17zM3.500 10h17M7 14.500h4"/>')
    cart = icon('<path d="M5.500 8h13l-1 12h-11zM9 8V6.500a3 3 0 0 1 6 0V8"/>')
    return f"""  <nav class="hv4-dock" data-dock data-free="{FREE_AT}" data-helpers='{helpers}' aria-label="Quick actions">
    <div class="hv5-mini" data-ship hidden>
      <div class="hv5-mini__say"><p data-ship-say aria-live="polite"></p><button type="button" data-ship-act hidden></button></div>
      <button type="button" class="hv5-mini__cart" data-dock-open><span><b>Cart</b><small data-mini-count></small></span><span class="hv5-mini__pics" data-mini-pics></span><em aria-hidden="true">›</em></button>
      <i><b data-ship-bar></b></i>
    </div>
    <div class="hv4-tabs">
      <a href="/#hv3-shop">{shop}<span>Shop</span></a>
      <a href="/#hv2-find">{pick}<span>For me</span></a>
      <a href="/pages/club" data-tab-club>{club}<span>Club</span></a>
      <a class="hv4-ask" href="{wa("Hi Dr. Aneet, I would like a free consultation.")}" target="_blank" rel="noopener"><img src="{ASSET}habit-img-dr-aneet.jpg" alt=""><span>Doctor</span></a>
      <button type="button" data-dock-cart>{cart}<em data-dock-count hidden></em><span>Cart</span></button>
    </div>
  </nav>"""


# Phone order: banner, search, pick a range, buy a bestseller, whatever is being pushed now (promo),
# add the daily set, get guided, reassure. habit_lines and habit_videos are the live sections.
ORDER = ["hv2_needs", "hv2_banner", "hv2_trending", "hv2_vip", "habit_lines", "hv6_best", "hv6_promo", "hv2_hampers", "hv2_buildkit", "hv2_day", "hv2_find", "hv2_trust",
         "hv2_founders", "hv2_clubmini", "habit_videos", "hv2_faq", "hv2_reviews", "hv2_last"]

STYLES = ("habit-home-v2.css", "habit-home-v3.css", "habit-home-v4.css", "habit-home-v5.css", "habit-home-v6.css")


def write_page(folder, sections, order, name, styles=(), scripts=()):
    """Swap the page's own sections for ours, keeping the live layout beside it as layout.v1.html."""
    v1 = os.path.join(folder, "layout.v1.html")
    if not os.path.exists(v1):
        os.rename(os.path.join(folder, "layout.html"), v1)
    layout = open(v1, encoding="utf-8").read()
    for key, body in sections.items():
        open(os.path.join(folder, key + ".html"), "w", encoding="utf-8").write(section(key, body))
    main_open = re.search(r'<main id="MainContent"[^>]*>', layout)
    end = layout.index("</main>")
    layout = layout[:main_open.end()] + "".join(f"<!-- @section {s} -->" for s in order) + layout[end:]
    # no loading screen before the shop: the intro element stays hidden once its script is gone
    layout = re.sub(r"<script>(?:(?!</script>).)*?\[data-habit-intro\](?:(?!</script>).)*?</script>", "", layout, flags=re.S)
    links = "".join(f'<link href="{ASSET}{s}" rel="stylesheet" type="text/css" media="all" />\n' for s in STYLES + ("habit-points.css",) + tuple(styles))
    layout = layout.replace("</head>", links + "</head>", 1)
    tags = "".join(f'<script src="{ASSET}{s}" defer></script>\n' for s in ("habit-points.js", "habit-home-v2.js") + tuple(scripts))
    layout = layout.replace("</body>", points_rules.script() + tags + "</body>", 1)
    open(os.path.join(folder, "layout.html"), "w", encoding="utf-8").write(layout)
    print("built", name)


def products():
    data = apply_demo_mrp(json.load(open(os.path.join(LIVE, "_mirror", "products.json"), encoding="utf-8")))
    return {p["handle"]: p for p in data}


def main():
    pages = build(products())
    write_page(HOME, pages, ORDER, "home v4")


if __name__ == "__main__":
    main()
