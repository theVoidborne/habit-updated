"""Build the v2 product page (PDP) for the products listed in CONFIG.

    python3 tools/pdp_v2.py && python3 tools/build.py

Content (benefits, ingredients, Dr Aneet's note, nutrition, FAQs, how to have it) is read from
the live sections already copied into src/pages/products/<handle>/ (*.html). Prices, variants
and images come from site-live/_mirror/products.json. Only CONFIG below is written by hand.
Writes src/pages/products/<handle>/pdp2-*.html and a new layout.html (the old one is kept
as layout.v1.html). Anything not real yet is marked with a SAMPLE tag on the page.
"""
import html
import json
import os
import re

import pdp_v2_blocks as B

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src", "pages", "products")
LIVE = os.path.join(ROOT, "site-live")
ASSET = "/cdn/shop/t/25/assets/"
FREE_SHIP = 36100          # owner, 2026-12-06: free shipping above ₹361
import points_rules

POINTS_PER_RUPEE = 0.1     # SAMPLE: reward rate not decided yet

LINES = {
    "inf": {"acc": "#7B5CFF", "soft": "#EEE9FF", "label": "Herbal Infusions · Brew"},
    "nut": {"acc": "#E8C400", "soft": "#FFF6C2", "label": "Nutri-mixes · Stir"},
    "kan": {"acc": "#FF5A4E", "soft": "#FFE6E2", "label": "Kanji · Ready to drink"},
}
OFFERS = [  # all from the brand book's pricing section
    ("Free shipping", "On every order over ₹361.", "Applied at checkout"),
    ("Any box of 3", "15% off MRP on all three, shipped together.", "Pick a pack of 3 above"),
    ("Free Discovery Set", "Spend ₹1,799 and we add one in.", "Added at checkout"),
    ("Join the HABIT Club", "10% off your first order, plus Dr Aneet's weekly notes.", "Free on WhatsApp"),
]
ING_TAGS = {
    "lakadong turmeric": ["Warming", "High curcumin"], "lakadong ginger": ["Warming", "Digestion"],
    "ceylon cinnamon": ["Sweet spice"], "fennel seeds": ["After-meal"], "mint": ["Cooling"],
    "tamarind": ["Bright"], "beetroot": ["Fermented", "Colour"], "carrot": ["Fermented"],
    "mustard": ["Tang"], "ginger": ["Warming"], "black pepper": ["Absorption"], "hing": ["Digestion"],
}
DMS = {  # SAMPLE: hard-coded for the visual only. Replace with real DMs before launch.
    "generic": [
        ("riya.k", "2 days ago", "Didn't expect it to taste this good. It's part of my day now.", "That's the whole idea 💛"),
        ("arjun_m", "last week", "Ordered one on a whim. Already back for the next.", "Welcome back!"),
        ("neha.cooks", "last week", "Everyone at home has started asking for it.", "Converting one family at a time."),
        ("sanjana.p", "2 weeks ago", "Packed it for a trip. Finished it in three days.", "Ordering you a bigger pack 😄"),
    ],
    "default": [
        ("riya.k", "2 days ago", "Swapped my second chai for this. It tastes like nani's haldi water, minus the bitterness.", "That's the whole idea 💛"),
        ("arjun_m", "last week", "Ordered the pouch on a whim. Came back for the jar.", "Welcome back!"),
        ("neha.cooks", "last week", "My husband who hates 'healthy stuff' now asks for a cup after dinner.", "Converting one husband at a time."),
        ("sanjana.p", "2 weeks ago", "Packed it for a Shimla trip. Whole group finished it in 3 days.", "Ordering you a bigger pack 😄"),
    ],
    "kan": [
        ("kabir.s", "3 days ago", "Swapped my 4 pm cold drink for Kanji. Did not expect to like it this much.", "4 pm club, welcome!"),
        ("meera_t", "last week", "Tangy, salty, a little spicy. Exactly like my dadi used to make in winter.", "Highest compliment there is."),
        ("rohan.d", "last week", "Trial pack done. Moving to the monthly one.", "Your fridge will thank you."),
        ("ishita.v", "2 weeks ago", "The colour alone makes me happy before lunch.", "Beetroot does the work 🙂"),
    ],
}
GE, KANJI = "golden-elixir-jar-50g", "thanda-club-kanji-210ml"
CONFIG = {
    GE: {
        "line": "inf", "sub": "Herbal infusion · caffeine-free", "badge": "Bestseller",
        "oneliner": "For stiff mornings, heavy meals and slow digestion.",
        "units": {"Pouch · 25 sachets": [25, "cup"]},
        "rating": ("4.8", "126"), "tagline": ["Morning cup", "Lakadong turmeric + ginger", "Caffeine-free"],
        "tablets": ["☀ Best in the morning", "7–12% curcumin turmeric", "0 caffeine"],
        "zoom": (2.1, "50% 46%"),  # crop of the product photo used in the pack-size cards
        "made_for": ["Stiff mornings", "Heavy meals", "Change of season", "Slow digestion"],
        # the same steps the cart applies: 3 items 10%, 5 15%, 8 20%, struck against today's price
        "ladder": True,
        "packs": [
            {"n": 1, "label": "Pack of 1", "sub": "Add 2 for 10% off", "off": 0},
            {"n": 2, "label": "Pack of 2", "sub": "Add 1 for 10% off", "off": 0},
            {"n": 3, "label": "Pack of 3", "sub": "A season of mornings", "off": 10, "badge": "10% OFF"},
        ],
        "routine": [("hibiscus-infusion-25-sachets", "Afternoon cup, hot or iced"),
                    ("golden-latte-jar-90g", "Haldi doodh at night"),
                    ("thanda-club-kanji-210ml", "One bottle before lunch")],
        "am": [(GE, "On waking, before chai"), ("habit-kesar-elaichi-15-sachets", "Stir into breakfast milk"),
               (KANJI, "One bottle before lunch")],
        "pm": [("hibiscus-infusion-25-sachets", "4 pm cup, hot or iced"), ("golden-latte-jar-90g", "Before bed")],
        "videos": [("habit-vid-t1", "What's in the cup"), ("habit-vid-t2", "Why Lakadong"), ("habit-vid-t4", "How to brew it")],
        "why_img": ASSET + "habit-img-ing-GE.jpg",
        "range": [GE, "hibiscus-infusion-25-sachets", "blue-rose-infusion-jar-20g", "golden-latte-jar-90g"],
    },
    KANJI: {
        "line": "kan", "sub": "Fermented beetroot drink · 210 ml bottle", "badge": "Bestseller",
        "oneliner": "For the 4 pm cold-drink craving and a gut that feels off.",
        "units": {"*": [1, "bottle"]},
        "rating": ("4.7", "88"), "tagline": ["Naturally probiotic", "No added sugar", "38 kcal a bottle"],
        "tablets": ["Fermented for days", "0 added sugar", "38 kcal a bottle"],
        "zoom": (1.6, "50% 55%"),
        "made_for": ["Before lunch", "The 4 pm cold-drink swap", "Hot afternoons", "A gut-friendly routine"],
        "for_short": ["Before lunch", "4 pm cravings", "Hot afternoons"],
        "packs": [
            # Owner's packs (4 Dec 2026). Multiples of the live 6-bottle pack (₹360, MRP ₹480),
            # so the cart charges what the card says. "via" = [product handle, how many of it].
            {"n": 1, "label": "Single bottle", "sub": "Just one"},
            {"n": 6, "label": "Pack of 6", "sub": "Trial pack", "via": ["kanji-trial-pack", 1], "default": True},
            {"n": 12, "label": "Pack of 12", "sub": "Stock up", "via": ["kanji-trial-pack", 2]},
            {"n": 24, "label": "Monthly pack", "sub": "24 bottles · 2 deliveries", "via": ["kanji-trial-pack", 4],
             "delivery": "12 bottles every 2 weeks"},
            {"n": 72, "label": "Quarter pack", "sub": "72 bottles · 6 deliveries", "via": ["kanji-trial-pack", 12],
             "delivery": "12 bottles every 2 weeks"},
        ],
        "routine": [(GE, "Morning cup"), ("hibiscus-infusion-25-sachets", "Afternoon cup"),
                    ("habit-choco-bliss-15-sachets", "Breakfast shake")],
        "am": [(GE, "On waking, before chai"), ("habit-kesar-elaichi-15-sachets", "Stir into breakfast milk"),
               (KANJI, "One bottle before lunch")],
        "pm": [("hibiscus-infusion-25-sachets", "4 pm cup, hot or iced"), ("golden-latte-jar-90g", "Before bed")],
        "videos": [("habit-vid-t2", "Why Kanji at 4 pm"), ("habit-vid-t1", "How it's fermented"), ("habit-vid-t3", "How to have it")],
        "why_img": ASSET + "habit-img-kanji.jpg", "kanji": True,
        "range": [KANJI, GE, "hibiscus-infusion-25-sachets", "habit-choco-bliss-15-sachets"],
    },
}

esc = html.escape

# Every other product gets the same page (owner, 10 Dec 2026). One row each:
# handle: (line, kind line, badge, the problem it is for, three facts, three "for" moments, (units, unit word))
HIB, LATTE = "hibiscus-infusion-25-sachets", "golden-latte-jar-90g"
CHOCO, KESAR = "habit-choco-bliss-15-sachets", "habit-kesar-elaichi-15-sachets"
CLASSIC, ROSE = "habit-classic-unsweetened-15-sachets", "blue-rose-infusion-jar-20g"
THROAT, BREATHE = "sore-throat-infusion-jar-50g", "breathe-well-infusion-jar-50g"
REST = {
    HIB: ("inf", "Herbal infusion · caffeine-free", "Caffeine-free", "For the afternoon slump, without another coffee.",
          ["☀ Best in the afternoon", "Hot or iced", "0 caffeine"], ["4 pm cup", "Iced coolers", "Cutting back on coffee"], (25, "cup")),
    "hibiscus-infusion": ("inf", "Herbal infusion · jar or pouch", "Caffeine-free", "For the afternoon slump, without another coffee.",
                          ["☀ Best in the afternoon", "Hot or iced", "0 caffeine"], ["4 pm cup", "Iced coolers", "Cutting back on coffee"], None),
    ROSE: ("inf", "Flower infusion · caffeine-free", "Caffeine-free", "For evenings when your head will not slow down.",
           ["☾ Best in the evening", "Turns blue in the cup", "0 caffeine"], ["Winding down", "After dinner", "Screen-off time"], None),
    THROAT: ("inf", "Herbal infusion · caffeine-free", "Physician-made", "For a scratchy throat when the season changes.",
             ["Sip it warm", "Whole herbs", "0 caffeine"], ["Season changes", "Long speaking days", "Cold mornings"], None),
    BREATHE: ("inf", "Herbal infusion · caffeine-free", "Physician-made", "For heavy mornings and dusty, smoggy days.",
              ["☀ Best in the morning", "Whole herbs", "0 caffeine"], ["Smoggy days", "Season changes", "Mornings"], None),
    LATTE: ("nut", "Golden milk mix · 90 g jar", "Physician-made", "For nights when you want something warm, not another snack.",
            ["☾ Best before bed", "Real spices", "Stirs into milk"], ["Bedtime", "Cold evenings", "A chai swap"], None),
    CHOCO: ("nut", "Nutri-mix · 15 sachets", "Physician-made", "For rushed breakfasts that leave you hungry by 11.",
            ["☀ Breakfast in a glass", "Seeds and real food", "15 sachets"], ["Busy mornings", "Chocolate cravings", "Kids and adults"], (15, "glass")),
    KESAR: ("nut", "Nutri-mix · 15 sachets", "Physician-made", "For breakfast milk that does more than taste nice.",
            ["☀ Breakfast in a glass", "Kesar and elaichi", "15 sachets"], ["Busy mornings", "Evening milk", "Festive days"], (15, "glass")),
    CLASSIC: ("nut", "Nutri-mix · unsweetened · 15 sachets", "No added sugar", "For anyone who wants the goodness without the sweetness.",
              ["No added sugar", "Seeds and real food", "15 sachets"], ["Smoothies", "Porridge", "Plain milk"], (15, "glass")),
}
SAME_AS = {"hibiscus-infusion": HIB}  # a second listing with no page copy of its own


def rest_config(handle, row, products):
    line, sub, badge, problem, facts, moments, units = row
    p = next(q for q in products if q["handle"] == handle)
    images = [local_img(i) for i in p.get("images", [])] or [local_img(p["featured_image"])]
    infusion = line == "inf"
    pool = [GE, HIB, KANJI, LATTE, CHOCO, ROSE] if infusion else [CHOCO, KESAR, CLASSIC, GE, KANJI, LATTE]
    others = [h for h in pool if h not in (handle, SAME_AS.get(handle))]
    B.CARD.setdefault(handle, (badge, "Tart, ruby-red, caffeine-free" if handle in SAME_AS else problem, "4.7"))
    B.NOT_IN[handle] = ([("No caffeine", "Drink it late without lying awake.", True)] if infusion else []) + [
        ("Nothing artificial", "No artificial colour or flavour.", True),
        ("No preservatives", "Dry ingredients keep well on their own.", True),
        ("No mystery blend", "Every ingredient is listed on this page.", False)]
    B.PROMISE[handle] = (["Caffeine-free"] if infusion else []) + ["Nothing artificial", "Made by a physician"]
    B.MARQUEE[handle] = ["nothing artificial", "no shortcuts", "real ingredients", "nothing to hide"]
    return {
        "line": line, "sub": sub, "badge": badge, "oneliner": problem, "generic": True,
        "units": {"*": list(units)} if units else {},
        "rating": (B.CARD[handle][2], "64"), "tablets": facts, "zoom": (1.0, "50% 50%"),
        "made_for": moments, "for_short": moments, "ladder": True,
        "packs": [
            {"n": 1, "label": "Pack of 1", "sub": "Add 2 for 10% off", "off": 0},
            {"n": 2, "label": "Pack of 2", "sub": "Add 1 for 10% off", "off": 0},
            {"n": 3, "label": "Pack of 3", "sub": "Best value", "off": 10, "badge": "10% OFF"},
        ],
        "routine": [(h, B.CARD[h][1]) for h in others[:3]],
        "am": [(GE, "On waking, before chai"), (KESAR, "Stir into breakfast milk"), (KANJI, "One bottle before lunch")],
        "pm": [(HIB, "4 pm cup, hot or iced"), (LATTE, "Before bed")],
        "videos": [("habit-vid-t1", "What's inside"), ("habit-vid-t4", "How to have it"), ("habit-vid-t3", "Dr. Aneet explains")],
        "why_img": images[1] if len(images) > 1 else images[0],
        "range": [handle] + others[:3],
    }


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def read(handle, name):
    p = os.path.join(SRC, handle, name + ".html")
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def local_img(url):
    """Product JSON images point at the CDN copy; prefer the theme's /cdn/shop/files copy."""
    if not url:
        return ""
    base = os.path.basename(url.split("?")[0])
    if os.path.exists(os.path.join(LIVE, "cdn", "shop", "files", base)):
        return "/cdn/shop/files/" + base
    return url if url.startswith("/") else "/" + url.lstrip("/")


def extract(handle):
    main, use, hook = read(handle, "main"), read(handle, "use"), read(handle, "hook")
    ben, ing, health, faq = read(handle, "benefits"), read(handle, "ingredients"), read(handle, "health"), read(handle, "faq")
    return {
        "tagline": text((re.search(r'class="habit-pdp-tagline[^"]*">(.*?)</p>', main, re.S) or [None, ""])[1]),
        "use": [(text(a), text(b)) for a, b in re.findall(r'<span class="mono">(.*?)</span><p>(.*?)</p>', use)],
        "hook": [text(x) for x in re.findall(r"<(?:h2|p)>(.*?)</(?:h2|p)>", hook)],
        "ben_head": text((re.search(r"<h2>(.*?)</h2>", ben) or [None, ""])[1]),
        "benefits": [(text(h), text(p)) for h, p in re.findall(r"<h3>(.*?)</h3><p>(.*?)</p>", ben)],
        "ingredients": [(img, text(h), text(p)) for img, h, p in re.findall(
            r'<img src="([^"]+)"[^>]*>\s*<div><h3>(.*?)</h3><p>(.*?)</p>', ing, re.S)],
        "note": [text(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", (re.search(r'habit-product-health__doctor-copy">(.*?)</div>', health, re.S) or [None, ""])[1], re.S)],
        "nutrition": [(text(a), text(b)) for a, b in re.findall(r'nutrient-name">(.*?)</span>.*?<b role="cell"[^>]*>(.*?)</b>', health, re.S)],
        "nut_source": text((re.search(r'habit-product-health__source">(.*?)</p>', health, re.S) or [None, ""])[1]),
        "closing": text((re.search(r'habit-product-health__closing">(.*?)</p>', health, re.S) or [None, ""])[1]),
        "faq": [(text(q), text(a)) for q, a in re.findall(r"<summary>(.*?)</summary><div>(.*?)</div>", faq, re.S)],
    }


def sample():
    return '<span class="pdp2-sample">sample</span>'


def screenshots(slug):
    """Copy chat screenshots from review-screenshots/all and review-screenshots/<slug> into the theme assets."""
    out_dir = os.path.join(ROOT, "src", "assets", ASSET.strip("/"))
    for old in os.listdir(out_dir):  # generated copies only; the owner's originals are never touched
        if old.startswith(f"habit-ss-{slug}-"):
            os.remove(os.path.join(out_dir, old))
    urls = []
    for folder in (slug, "all"):
        src = os.path.join(ROOT, "review-screenshots", folder)
        for f in sorted(os.listdir(src)) if os.path.isdir(src) else []:
            ext = os.path.splitext(f)[1].lower()
            if f.startswith(".") or ext not in (".png", ".jpg", ".jpeg", ".webp"):
                continue
            name = f"habit-ss-{slug}-{len(urls) + 1:02d}{ext}"
            try:
                with open(os.path.join(src, f), "rb") as a:
                    data = a.read()
            except OSError as e:
                print(f"  could not read {folder}/{f}: {e.strerror}. Run the rebuild in your own terminal.")
                continue
            with open(os.path.join(out_dir, name), "wb") as b:
                b.write(data)
            urls.append(ASSET + name)
    return urls


def mini_card(p, note, routine=False):
    v = p["variants"][0]
    price = f'₹{v["price"] // 100:,}' + (f'<s>₹{v["compare_at_price"] // 100:,}</s>' if v.get("compare_at_price") else "")
    rid = f' data-routine-id="{v["id"]}"' if routine else ""
    return (f'<article class="pdp2-mini" data-habit-product-title="{esc(p["title"])}"{rid}>'
            f'<a href="/products/{p["handle"]}"><img src="{local_img(p["featured_image"])}" alt="{esc(p["title"])}" loading="lazy"></a>'
            f'<div><b>{esc(p["title"])}</b><span>{esc(note)}</span><small>{price}</small>'
            f'<button type="button" class="btn btn-ink js-grid-cart" data-id="{v["id"]}">Add</button></div></article>')


def step_card(i, p, note, here):
    v = p["variants"][0]
    btn = ('<span class="pdp2-step__here">YOU ARE HERE</span>' if here else
           f'<button type="button" class="btn btn-ink js-grid-cart" data-id="{v["id"]}">Add · ₹{v["price"] // 100:,}</button>')
    return (f'<article class="pdp2-step{" is-here" if here else ""}" data-habit-product-title="{esc(p["title"])}">'
            f'<span class="pdp2-step__n">STEP {i}</span><img src="{local_img(p["featured_image"])}" alt="" loading="lazy">'
            f'<b>{esc(p["title"])}</b><p>{esc(note)}</p>{btn}</article>')


def section(name, body):
    return f'<div id="shopify-section-pdp2-{name}" class="shopify-section pdp2" data-pdp2-section="{name}">\n{body}\n</div>\n'


def build(handle, cfg, products):
    P = {p["handle"]: p for p in products}
    p, x = P[handle], extract(SAME_AS.get(handle, handle))
    line = LINES[cfg["line"]]
    title = p["title"]
    images = [local_img(i) for i in p.get("images", [])] or [local_img(p["featured_image"])]
    variants = [{"id": v["id"], "title": v["title"], "price": v["price"], "compare": v.get("compare_at_price") or 0,
                 "image": local_img((v.get("featured_image") or {}).get("src")) or images[0]} for v in p["variants"]]
    extra = {}
    for pk in cfg["packs"]:
        other = pk.get("variant") or (pk.get("via") or [None])[0]
        if other:
            ev = P[other]["variants"][0]
            extra[other] = {"id": ev["id"], "title": P[other]["title"], "price": ev["price"],
                            "compare": ev.get("compare_at_price") or 0, "image": local_img(P[other]["featured_image"])}
    data = {"variants": variants, "packs": cfg["packs"], "extra": extra, "image": images[0],
            "ladder": bool(cfg.get("ladder")), "free_ship": FREE_SHIP, "points_per_rupee": POINTS_PER_RUPEE, "units": cfg.get("units", {})}
    style = f'style="--acc:{line["acc"]};--acc-soft:{line["soft"]}"'

    # ---- hero: gallery + buy box -------------------------------------------------------
    slides = [f'<div class="pdp2-gallery__slide"><img src="{u}" alt="{esc(title)}" loading="{"eager" if i == 0 else "lazy"}"></div>'
              for i, u in enumerate(images)]
    vid = cfg["videos"][0][0]
    slides.insert(1, f'<div class="pdp2-gallery__slide"><video src="{ASSET}{vid}.mp4" poster="{ASSET}{vid}.jpg" muted loop playsinline preload="none"></video>'
                     f'<span class="pdp2-gallery__play">▶ VIDEO {sample()}</span></div>')
    slides.append(f'<div class="pdp2-gallery__slide pdp2-gallery__slide--contain"><img src="{cfg["why_img"]}" alt="What is inside {esc(title)}" loading="lazy"></div>')
    dots = "".join(f'<button type="button" aria-label="Image {i + 1}"></button>' for i in range(len(slides)))
    thumb_src = list(images[:1]) + [f"{ASSET}{vid}.jpg"] + list(images[1:]) + [cfg["why_img"]]
    thumbs = "".join(f'<button type="button" class="{"is-on" if i == 0 else ""}" aria-label="Show image {i + 1}"><img src="{u}" alt="" loading="lazy">{"<i>▶</i>" if i == 1 else ""}</button>'
                     for i, u in enumerate(thumb_src))
    formats = ""
    if len(variants) > 1:
        formats = ('<div class="pdp2-label"><b>Choose a format</b></div><div class="pdp2-formats">' +
                   "".join(f'<button type="button" class="{"is-on" if i == 0 else ""}" data-variant="{v["id"]}">{esc(v["title"])}</button>'
                           for i, v in enumerate(variants)) + "</div>")
    packs = "".join(
        f'<button type="button" class="pdp2-pack" data-pack="{i}">'
        f'<span class="pdp2-pack__badge{" pdp2-pack__badge--ink" if pk.get("badge") else ""}">{esc(pk.get("badge", ""))}</span>'
        f'<span class="pdp2-pack__img" style="--zoom:{cfg["zoom"][0]};--at:{cfg["zoom"][1]}">' + "".join(f'<i><img src="{(extra[pk["variant"]]["image"] if pk.get("variant") else images[0])}" alt=""></i>' for _ in range(1 if pk.get("variant") else min(pk["n"], 3))) +
        (f'<b>×{pk["n"]}</b>' if pk.get("n", 1) > 3 else "") + '</span>'
        f'<span class="pdp2-pack__name">{esc(pk["label"])}</span><span class="pdp2-pack__sub">{esc(pk["sub"])}</span>'
        + (f'<span class="pdp2-pack__delivery">🚚 Delivery every 2 weeks</span>' if pk.get("delivery") else "") +
        f'<s></s><span class="pdp2-pack__price"></span><span class="pdp2-pack__save"></span>{sample() if pk.get("sample") else ""}</button>'
        for i, pk in enumerate(cfg["packs"]))
    box_note = ""
    if any(pk.get("box_off") for pk in cfg["packs"]):
        box_note = f'<p style="font-size:11.5px;color:#5C5866;margin:2px 0 0">Box of 3 uses the brand-book offer: 15% off MRP, ships free. {sample()} confirm it is on at checkout.</p>'
    kanji_note = ('<div><i>↻</i><span>Monthly and Quarter packs arrive 12 bottles at a time, every 2 weeks</span></div>' if cfg.get("kanji") else "")
    tiles = "".join(
        f'<a class="pdp2-range__item{" is-on" if h == handle else ""}" href="/products/{h}">'
        f'<span><img src="{local_img(P[h]["featured_image"])}" alt=""></span><small>{esc(P[h]["title"])}</small></a>'
        for h in cfg["range"] if h in P)
    swipe = "<span>Swipe for more →</span>" if len(cfg["packs"]) > 3 else ""
    tickets = OFFERS
    if cfg.get("ladder"):
        tickets = [("Buy more, save more", "3 items 10% off, 5 items 15%, 8 or more 20%.", "Mix any products. Applied in your cart"),
                   OFFERS[0], ("Free Blue Rose jar", "On carts above \u20b91,000.", "Claim it in your cart"), OFFERS[3]]
    offers = "".join(f'<div class="pdp2-ticket"><div class="pdp2-ticket__stub"></div><div class="pdp2-ticket__body"><b>{esc(a)}</b><p>{esc(b)}</p><small>{esc(c)}</small></div></div>'
                     for a, b, c in tickets if a != "Any box of 3" or any(pk.get("box_off") for pk in cfg["packs"]))
    hero = f'''<section class="pdp2-hero" data-pdp2 {style}>
  <div class="pdp2-gallery">
    <div class="pdp2-gallery__thumbs">{thumbs}</div>
    <div class="pdp2-gallery__main">
    <span class="pdp2-gallery__chip"><i></i>{esc(line["label"])}</span>
    <div class="pdp2-gallery__track">{"".join(slides)}</div>
    <span class="pdp2-gallery__count">1 / {len(slides)}</span>
    </div>
    <div class="pdp2-gallery__dots">{dots}</div>
    <div class="pdp2-gallery__bar"><i></i></div>
  </div>
  <div class="pdp2-buy">
    <div class="pdp2-rating"><span class="pdp2-stars">★★★★★</span><b>{cfg["rating"][0]}</b><a href="#pdp2-reviews" style="color:inherit">({cfg["rating"][1]} reviews)</a>{sample()}<span class="pdp2-pill">{esc(cfg["badge"])}</span></div>
    <div class="pdp2-intro">
      <h1>{esc(title)}</h1>
      <div class="pdp2-price"><b></b><s></s><em hidden></em><small>incl. of all taxes{" · MRP " + sample() if any(v.get("demo_mrp") for v in p["variants"]) else ""}</small></div>
      <div class="pdp2-intro__sub">{esc(cfg["sub"])}</div>
    </div>
    <p class="pdp2-problem"><i></i>{esc(cfg["oneliner"])}</p>
    <div class="pdp2-tags">{"".join("<span>" + esc(t).replace("☀ ", "<i>☀ </i>") + "</span>" for t in cfg["tablets"])}</div>
    {formats}
    <div class="pdp2-label"><b>Pack size</b>{swipe}</div>
    <div class="pdp2-rail pdp2-packs">{packs}</div>
    <div class="pdp2-perks">
      <details class="pdp2-pts">
        <summary><i>★</i><span>Earn up to <b data-pdp2-points>0</b> HABIT Points</span><small data-hp-have></small><em aria-hidden="true">i</em></summary>
        <section class="pdp2-pts__pop">
          <h4>What are HABIT Points?</h4>
          <p>Join the Club and collect 1 point for every ₹10. They land once your order is delivered, and 100 of them already unlock free delivery. {sample()}</p>
          <h4>HABIT Club is free to join</h4>
          <ul><li><b>10% off</b> your first order</li><li>Dr. Aneet’s weekly notes</li><li>First dibs on new drops</li><li>A birthday cup</li><li>Your yearly Habit Wrapped</li><li><b>₹200 each</b> when you refer a friend</li></ul>
          <a href="/pages/club">See the HABIT Club →</a>
        </section>
      </details>
      <div><i>🚚</i><span data-pdp2-ship-text>Free shipping over ₹361</span></div>
      <div class="pdp2-ship"><i></i></div>{kanji_note}
    </div>
    <div class="pdp2-cta"><button type="button" class="pdp2-add" data-pdp2-add>Add to cart</button></div>
    <p class="pdp2-assure"><span>UPI · Cards · COD</span><span>Nothing artificial</span><span>Made by a physician</span></p>{box_note}
    <nav class="pdp2-range" aria-label="More from HABIT">{tiles}</nav>
    <details class="pdp2-offers" open><summary class="pdp2-label" style="margin-top:0"><b>Offers for you</b><span>Swipe →</span></summary><div class="pdp2-rail">{offers}</div></details>
    @@COLUMN@@
  </div>
</section>
<script type="application/json" id="pdp2-data">{json.dumps(data)}</script>'''

    jump = ('<nav class="pdp2-jump" aria-label="On this page"><div class="pdp2-rail">'
            '<a href="#pdp2-ingredients">Ingredients</a><a href="#pdp2-why">Why it works</a><a href="#pdp2-truth">Nutrition</a>'
            '<a href="#pdp2-lineup">Daily lineup</a><a href="#pdp2-reviews">Reviews</a><a href="#pdp2-faq">FAQs</a><a href="#pdp2-library">Videos</a></div></nav>')

    # ---- ready-made hampers, each card opens that hamper's own page (AOV) --------------------
    from hamper_band import pdp_section  # imported here: gifting_v2 itself imports this module
    routine = pdp_section(title, style)

    clips = "".join(
        f'<figure class="pdp2-clip"><button type="button" class="pdp2-clip__media" data-pdp2-clip aria-label="Play: {esc(c)}">'
        f'<video src="{ASSET}{v}.mp4" poster="{ASSET}{v}.jpg" muted loop playsinline preload="none"></video><i></i></button>'
        f'{sample()}<figcaption>{esc(c)}</figcaption></figure>' for v, c in cfg["videos"])
    videos = f'''<section class="pdp2-sec" {style}>
  <div class="pdp2-sec__head"><div><span class="mono">The what, why &amp; how</span><h2>Watch it, then brew it.</h2></div></div>
  <div class="pdp2-rail pdp2-clips">{clips}</div>
</section>'''

    # ---- let's break it down (vertical accordion) ------------------------------------------
    def acc(summary, body, open_=False, id_=""):
        return f'<details{" open" if open_ else ""}{f" id={chr(34)}{id_}{chr(34)}" if id_ else ""}><summary>{esc(summary)}</summary><div class="pdp2-acc__body">{body}</div></details>'
    know = "".join(f"<p>{esc(t)}</p>" for t in x["hook"]) or f"<p>{esc(x['tagline'])}</p>"
    expect = "<ul>" + "".join(f"<li><b>{esc(h)}.</b> {esc(t)}</li>" for h, t in x["benefits"]) + "</ul>"
    how = "".join(f"<p><b>{esc(a.title())}:</b> {esc(b)}</p>" for a, b in x["use"])
    most = f"<p>{esc(x['closing'])}</p>" if x["closing"] else ""
    most += "".join(f"<p><b>{esc(q)}</b> {esc(a)}</p>" for q, a in x["faq"][-1:])
    full = "<p>" + esc(", ".join(n for _, n, _ in x["ingredients"])) + ".</p><p>Nothing artificial. Nothing to hide.</p>"
    nut = ""
    if x["nutrition"]:
        nut = '<div class="pdp2-nut">' + "".join(f"<span>{esc(a)}</span><b>{esc(b)}</b>" for a, b in x["nutrition"]) + "</div>"
        nut += f'<p style="font-size:12px;color:#5C5866;margin-top:8px">{esc(x["nut_source"])}</p>'
    breakdown = f'''<section class="pdp2-sec" id="pdp2-breakdown" {style}>
  <div class="pdp2-sec__head"><div><span class="mono">Let's break it down</span><h2>Everything, in one place.</h2></div></div>
  <div class="pdp2-acc">{acc("Get to know it", know, True)}{acc("What to expect", expect)}{acc("How to have it", how)}{acc("Make the most of it", most) if most else ""}{acc("Full ingredient list", full, id_="pdp2-ingredients-full")}{acc("Nutrition", nut) if nut else ""}</div>
</section>'''

    # phones only (Sereko): Benefits and Ingredients open, after the Add to cart button
    what = "bottle" if cfg.get("kanji") else "cup"
    glance = ('<div class="pdp2-glance"><details open><summary>Benefits</summary><ul class="pdp2-glance__ben">'
              + "".join(f"<li><i>✓</i><span>{esc(h)}</span></li>" for h, _ in x["benefits"][:5])
              + f'</ul></details><details open><summary>Inside every {what} · {len(x["ingredients"])} ingredients</summary>'
              f'<div class="pdp2-glance__ing">{B.ingredient_cards(x)}</div></details></div>')
    # phones only (Sereko): a short description above the tablets, and a "For:" line under them
    forline = "<b>For:</b>" + "".join(f"<span>{esc(t)}</span>" for t in cfg.get("for_short", cfg["made_for"][:3]))
    hero = hero.replace('<div class="pdp2-tags">', f'<p class="pdp2-desc">{esc(x["tagline"])}</p>\n    <p class="pdp2-for">{forline}</p>\n    <div class="pdp2-tags">', 1)

    # d'you: routine, what/why/how and break-it-down live in the right column, beside the frozen gallery
    hero = hero.replace("@@COLUMN@@", glance + "\n" + "\n".join(x.replace("pdp2-sec", "pdp2-sec pdp2-sec--col", 1) for x in (routine, videos, breakdown)))

    # ---- why you'll love it (split) ---------------------------------------------------------
    why_items = "".join(f'<details{" open" if i == 0 else ""}><summary><i>{i + 1:02d}</i>{esc(h)}</summary><div class="pdp2-acc__body"><p>{esc(t)}</p></div></details>'
                        for i, (h, t) in enumerate(x["benefits"]))
    note = ""
    if x["note"]:
        more = "".join(f"<p>{esc(t)}</p>" for t in x["note"][1:])
        more = f'<details class="pdp2-dr__more"><summary>Read the full note</summary>{more}</details>' if more else ""
        note = (f'<aside class="pdp2-dr"><span class="pdp2-dr__face"><b>Dr. A</b><img src="{ASSET}habit-img-dr-aneet.jpg" alt="Dr. Aneet" onerror="this.remove()"></span>'
                f'<div><span class="mono">A note from Dr. Aneet</span><p>{esc(x["note"][0])}</p>{more}<span class="hand">Dr. Aneet</span></div></aside>')
    why = f'''<section class="pdp2-sec" id="pdp2-why" {style}>
  <div class="pdp2-why">
    <div class="pdp2-why__img"><img src="{cfg["why_img"]}" alt="" loading="lazy"></div>
    <div class="pdp2-why__body"><span class="mono">{esc(x["ben_head"] or "What it does for you")}</span><h2>Why your body will love {esc(title)}.</h2>
      <div class="pdp2-acc" style="margin-top:12px">{why_items}</div>
      <p style="font-size:11.5px;color:#5C5866">Food, not medicine: it supports, it doesn't cure.</p>
    </div>
  </div>{note}
</section>'''

    # ---- step by step AM / PM ---------------------------------------------------------------
    def panel(key, rows):
        return (f'<div class="pdp2-steps__panel" data-panel="{key}"{" hidden" if key == "pm" else ""}><div class="pdp2-rail">' +
                "".join(step_card(i + 1, P[h], n, h == handle) for i, (h, n) in enumerate(rows) if h in P) + "</div></div>")
    steps = f'''<section class="pdp2-sec" {style}>
  <div class="pdp2-sec__head"><div><span class="mono">Step by step</span><h2>Your daily lineup, sorted.</h2></div></div>
  <div class="pdp2-tabs" role="tablist"><button type="button" class="is-on" data-pdp2-tab="am">☀ AM</button><button type="button" data-pdp2-tab="pm">☾ PM</button></div>
  {panel("am", cfg["am"])}{panel("pm", cfg["pm"])}
</section>'''

    # ---- inside every cup ---------------------------------------------------------------------
    cards = "".join(
        f'<article class="pdp2-ing"><div class="pdp2-ing__icon"><img src="{img}" alt="" loading="lazy"></div>'
        f'<div class="pdp2-ing__tags">{"".join(f"<span>{esc(t)}</span>" for t in ING_TAGS.get(n.lower(), ["Whole ingredient"]))}</div>'
        f'<b>{esc(n)}</b><p>{esc(d)}</p></article>' for img, n, d in x["ingredients"])
    inside = f'''<section class="pdp2-sec" id="pdp2-ingredients" {style}>
  <div class="pdp2-sec__head"><div><span class="mono">Inside every {"bottle" if cfg.get("kanji") else "cup"}</span><h2>{len(x["ingredients"])} real ingredients. All on the front.</h2></div><a href="#" data-pdp2-open="pdp2-ingredients-full">View all →</a></div>
  <div class="pdp2-rail">{cards}</div>
</section>'''

    # ---- straight from our chats: screenshots the owner drops into review-screenshots/ ------------
    shots = screenshots("kanji" if cfg.get("kanji") else handle if cfg.get("generic") else "golden-elixir")
    if shots:
        dm_cards = "".join(f'<button type="button" class="pdp2-ss" data-pdp2-ss aria-label="Open screenshot {i + 1}">'
                           f'<img src="{u}" alt="Customer message screenshot {i + 1}" loading="lazy"></button>' for i, u in enumerate(shots))
    else:  # stand-ins drawn as chat screenshots until real ones are dropped in
        dm_cards = "".join(
            f'<article class="pdp2-chat"><header><i>{esc(u[0].upper())}</i><b>{esc(u.split(".")[0].split("_")[0].title())}</b>{sample()}</header>'
            f'<div class="pdp2-chat__body"><small>{esc(t)}</small><p>{esc(m)}<time>10:{12 + n * 7}</time></p>'
            f'<p class="is-me">{esc(r)}<time>10:{15 + n * 7} ✓✓</time></p></div></article>'
            for n, (u, t, m, r) in enumerate(DMS["kan" if cfg.get("kanji") else "generic" if cfg.get("generic") else "default"]))
    dms = f'''<section class="pdp2-sec" id="pdp2-dms" {style}>
  <div class="pdp2-sec__head"><div><span class="mono">Straight from our chats</span><h2>The reviews we never had to ask for.</h2></div></div>
  <div class="pdp2-chats">{dm_cards}</div>
</section>'''

    faq = f'''<section class="pdp2-sec" id="pdp2-faq" {style}>
  <div class="pdp2-sec__head"><div><span class="mono">Curious minds</span><h2>Asked and answered.</h2></div></div>
  <div class="pdp2-acc">{"".join(acc(q, f"<p>{esc(a)}</p>") for q, a in x["faq"])}</div>
</section>'''

    steps = B.lineup(P, handle, style, local_img)
    inside = B.ingredients(x, cfg, style, local_img)
    truth = B.truth(x, cfg, style)
    notin = B.notin(handle, cfg, style, title)
    revs = B.reviews(cfg, style)
    wall = B.wall(P, handle, cfg, style, local_img)
    library = B.library(cfg, style)

    first = variants[0]
    bar = f'''<div class="pdp2-bar" role="region" aria-label="Add to cart">
  <div class="pdp2-bar__strip">Free shipping over ₹361</div>
  <div class="pdp2-bar__body">
    <div class="pdp2-bar__name"><img class="pdp2-bar__thumb" src="{first["image"]}" alt=""><span data-pdp2-bar-name data-title="{esc(title)}">{esc(cfg["packs"][0]["label"])} · {esc(title)}</span></div>
    <div class="pdp2-bar__price"><b></b><s></s><em hidden></em></div>
    <div class="pdp2-bar__row">
      <div class="pdp2-bar__qty"><button type="button" data-qty="-1" aria-label="One less">−</button><span data-pdp2-qty>1</span><button type="button" data-qty="1" aria-label="One more">+</button></div>
      <button type="button" class="pdp2-bar__btn" data-pdp2-add data-pdp2-bar-add>Add to cart</button>
      <button type="button" class="pdp2-bar__buy" data-pdp2-buy>Buy now</button>
    </div>
  </div>
</div>'''
    return {
        "pdp2-hero": hero, "pdp2-jump": jump, "pdp2-routine": routine, "pdp2-videos": videos,
        "pdp2-breakdown": breakdown, "pdp2-why": why, "pdp2-steps": steps, "pdp2-inside": inside,
        "pdp2-dms": dms, "pdp2-faq": faq, "pdp2-bar": bar,
        "pdp2-truth": truth, "pdp2-notin": notin, "pdp2-reviews": revs,
        "pdp2-wall": wall, "pdp2-library": library,
    }


ORDER = ["pdp2-hero", "value-scroller", "pdp2-jump",
         "pdp2-inside", "pdp2-why", "pdp2-truth", "pdp2-notin", "pdp2-steps", "pdp2-dms", "pdp2-reviews",
         "pdp2-faq", "pdp2-wall", "pdp2-library", "people-also", "pdp2-bar"]


# SAMPLE MRPs (paise) so the owner can see how discounts look. Only used where Shopify has no
# compare-at price. Never ship these without a real, printed MRP behind them (CCPA 2023).
DEMO_MRP = {
    ("golden-elixir-jar-50g", "Pouch · 25 sachets"): 42900,
    ("golden-latte-jar-90g", None): 89900,
    ("habit-kesar-elaichi-15-sachets", None): 89900,
    ("habit-classic-unsweetened-15-sachets", None): 84900,
    ("sore-throat-infusion-jar-50g", None): 74900,
    ("breathe-well-infusion-jar-50g", None): 74900,
    ("blue-rose-infusion-jar-20g", None): 39900,
}


def apply_demo_mrp(products):
    for p in products:
        for i, v in enumerate(p["variants"]):
            mrp = DEMO_MRP.get((p["handle"], v["title"])) or (DEMO_MRP.get((p["handle"], None)) if i == 0 else None)
            if mrp and not v.get("compare_at_price"):
                v["compare_at_price"] = mrp
                v["demo_mrp"] = True
    return products


def main():
    products = apply_demo_mrp(json.load(open(os.path.join(LIVE, "_mirror", "products.json"), encoding="utf-8")))
    everything = {**CONFIG, **{h: rest_config(h, row, products) for h, row in REST.items()}}
    for handle, cfg in everything.items():
        d = os.path.join(SRC, handle)
        v1 = os.path.join(d, "layout.v1.html")
        if not os.path.exists(v1):
            os.rename(os.path.join(d, "layout.html"), v1)
        layout = open(v1, encoding="utf-8").read()
        for name, body in build(handle, cfg, products).items():
            open(os.path.join(d, name + ".html"), "w", encoding="utf-8").write(section(name, body))
        slots = re.findall(r"<!-- @section ([\w.-]+) -->", layout)
        template = [s for s in slots if s != "habit-header"]
        first = layout.index(f"<!-- @section {template[0]} -->")
        last = layout.index(f"<!-- @section {template[-1]} -->") + len(f"<!-- @section {template[-1]} -->")
        layout = layout[:first] + "\n".join(f"<!-- @section {s} -->" for s in ORDER) + layout[last:]
        links = (f'<link href="{ASSET}habit-points.css" rel="stylesheet" type="text/css" media="all" />\n'
                 f'<link href="{ASSET}habit-pdp-v2.css" rel="stylesheet" type="text/css" media="all" />\n'
                 f'<link href="{ASSET}habit-pdp-v2b.css" rel="stylesheet" type="text/css" media="all" />\n'
                 f'<link href="{ASSET}habit-pdp-v2c.css" rel="stylesheet" type="text/css" media="all" />\n')
        layout = layout.replace("</head>", links + "</head>", 1)
        layout = layout.replace("</body>", points_rules.script() + f'<script src="{ASSET}habit-points.js" defer></script>\n'
                                f'<script src="{ASSET}habit-pdp-v2.js" defer></script>\n</body>', 1)
        open(os.path.join(d, "layout.html"), "w", encoding="utf-8").write(layout)
        print("built PDP v2:", handle)


if __name__ == "__main__":
    main()
