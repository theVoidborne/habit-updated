"""Extra PDP v2 sections, round 2 (owner brief 3 Dec 2026):

- product cards in the Sereko format (photo, black benefit band, name, rating, price + MRP + % off,
  one-line benefit, full-width Add to cart)
- ingredients rail in the d'you format (name + line above, picture with tag pills)
- "N ingredients only" layered cup + nutrition tiles (The Whole Truth)
- "What's not inside" sticky notes + a promise row + a no-nasties marquee (The Whole Truth / Earthful)
- the daily lineup as a d'you-style timeline (Morning / Afternoon / Night)
- customer reviews (summary, star bars, filters, list)

Everything not confirmed yet carries the SAMPLE tag. Used by tools/pdp_v2.py.
"""
import html

esc = html.escape


def sample():
    return '<span class="pdp2-sample">sample</span>'


GE, KANJI = "golden-elixir-jar-50g", "thanda-club-kanji-210ml"

# Sereko card copy: black band (the moment) + one-line benefit. Ratings are SAMPLE until Judge.me is wired.
CARD = {
    GE: ("Morning turmeric", "Supports joints and digestion", "4.8"),
    KANJI: ("Probiotic kanji", "Supports a happy gut", "4.7"),
    "hibiscus-infusion-25-sachets": ("Afternoon cooler", "Tart, ruby-red, caffeine-free", "4.7"),
    "hibiscus-infusion": ("Afternoon cooler", "Tart, ruby-red, caffeine-free", "4.7"),
    "golden-latte-jar-90g": ("Bedtime haldi doodh", "A warm cup to wind down", "4.8"),
    "habit-kesar-elaichi-15-sachets": ("Breakfast milk", "Kesar and elaichi in every glass", "4.7"),
    "habit-choco-bliss-15-sachets": ("Breakfast shake", "Chocolate milk, made better", "4.6"),
    "habit-classic-unsweetened-15-sachets": ("No sugar added", "The everyday nutri-mix", "4.6"),
    "sore-throat-infusion-jar-50g": ("Season change", "Soothes a scratchy throat", "4.8"),
    "breathe-well-infusion-jar-50g": ("Morning breath-easy", "Traditionally used for clear breathing", "4.7"),
    "blue-rose-infusion-jar-20g": ("Evening calm", "Butterfly pea and rose", "4.7"),
}


def product_card(p, local_img, routine=False, note=""):
    band, benefit, rating = CARD.get(p["handle"], ("Daily ritual", "", "4.7"))
    v = p["variants"][0]
    price, mrp = v["price"], v.get("compare_at_price") or 0
    off = round((1 - price / mrp) * 100) if mrp and mrp > price else 0
    rid = f' data-routine-id="{v["id"]}"' if routine else ""
    return (
        f'<article class="pdp2-card" data-habit-product-title="{esc(p["title"])}"{rid}>'
        f'<a class="pdp2-card__img" href="/products/{p["handle"]}"><img src="{local_img(p["featured_image"])}" alt="{esc(p["title"])}" loading="lazy">'
        f'<span class="pdp2-card__band">{esc(band)}</span></a>'
        f'<div class="pdp2-card__body"><b class="pdp2-card__name">{esc(p["title"])}</b>'
        f'<span class="pdp2-card__rating"><span class="pdp2-stars">★★★★★</span> {rating}</span>'
        f'<span class="pdp2-card__price"><b>₹{price // 100:,}</b>'
        + (f'<s>₹{mrp // 100:,}</s>' if off else "")
        + (f'<em>{off}% OFF</em>' if off else "")
        + f'</span><span class="pdp2-card__benefit">{esc(note or benefit)}</span>'
        f'<button type="button" class="pdp2-card__add js-grid-cart" data-id="{v["id"]}">Add to cart</button></div></article>'
    )


# ---------------------------------------------------------------------------------------------
# Ingredient colours (for the layered cup and the ingredient cards)
COLOURS = [
    ("turmeric", "#E9A21B"), ("tamarind", "#7A4527"), ("cinnamon", "#A85A2E"), ("fennel", "#8FA34B"),
    ("ginger", "#D2A653"), ("mint", "#3F9A5C"), ("beetroot", "#9E1B3F"), ("carrot", "#EE7A2B"),
    ("mustard", "#B8911A"), ("hing", "#BFA06A"), ("pepper", "#3E3A36"), ("black salt", "#7E6A86"),
    ("pink salt", "#E59AA6"), ("sea salt", "#7FB3CF"), ("salt", "#B9B0A6"), ("cocoa", "#5A3424"),
    ("rose", "#E0577F"), ("butterfly", "#3E5BD8"), ("hibiscus", "#C2185B"), ("kesar", "#E05A1C"),
    ("saffron", "#E05A1C"), ("elaichi", "#7FA650"), ("cardamom", "#7FA650"), ("tulsi", "#4C8A4F"),
    ("liquorice", "#8A5A35"), ("mulethi", "#8A5A35"), ("clove", "#5D3A2A"), ("milk", "#E8DCC4"),
]
FALLBACK = ["#7B5CFF", "#FF5A4E", "#E8C400", "#1F8A4C", "#3E5BD8", "#C2185B"]


def colour(name, i=0):
    n = name.lower()
    for k, c in COLOURS:
        if k in n:
            return c
    return FALLBACK[i % len(FALLBACK)]


def darker(hex_, f=0.72):
    h = hex_.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * f), int(g * f), int(b * f))


def stack_svg(names):
    """A glass with one layer per ingredient and a coloured label on a leader line (The Whole Truth)."""
    n = len(names)
    lh = 30 if n <= 6 else 22
    top, x0, x1 = 24, 10, 104          # glass from x0..x1 (leaves room for the longest label)
    h = n * lh
    rows = []
    for i, name in enumerate(names):
        y = top + i * lh
        c = colour(name, i)
        ly = y + lh / 2
        rows.append(
            f'<rect class="pdp2-stack__layer" style="--d:{i * 90}ms" x="{x0 + 3}" y="{y}" width="{x1 - x0 - 6}" height="{lh + .5}" fill="{c}"/>'
            f'<line x1="{x1 + 6}" y1="{ly}" x2="{x1 + 26}" y2="{ly}" stroke="{c}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<text x="{x1 + 32}" y="{ly + 5}" fill="{darker(c) if c not in ("#3E3A36", "#5A3424", "#7A4527") else c}">{esc(name.upper())}</text>'
        )
    H = top + h + 22
    return (
        f'<svg class="pdp2-stack__svg" viewBox="0 0 360 {H}" role="img" aria-label="{esc(", ".join(names))}">'
        + "".join(rows)
        + f'<path d="M{x0} 10 L{x0} {top + h + 6} Q{x0} {top + h + 16} {x0 + 10} {top + h + 16} L{x1 - 10} {top + h + 16} Q{x1} {top + h + 16} {x1} {top + h + 6} L{x1} 10" '
          f'fill="rgba(255,255,255,.18)" stroke="#16151C" stroke-width="3" stroke-linejoin="round"/>'
        + f'<path d="M{x0 + 10} 30 L{x0 + 10} {top + h - 6}" stroke="rgba(255,255,255,.65)" stroke-width="5" stroke-linecap="round"/>'
        + "</svg>"
    )


# ---------------------------------------------------------------------------------------------
def ingredient_cards(x):
    """One card per ingredient: name, line, picture with pill tags."""
    from pdp_v2 import ING_TAGS  # noqa: circular-safe (called at build time)
    seen, cards = set(), []
    for i, (img, n, d) in enumerate(x["ingredients"]):
        c = colour(n, i)
        dup = img in seen or ("cocoa" in img and "cocoa" not in n.lower())
        seen.add(img)
        pic = (f'<img src="{img}" alt="" loading="lazy">' if not dup else
               f'<svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="34" fill="{c}"/><circle cx="48" cy="48" r="9" fill="rgba(255,255,255,.35)"/></svg>{sample()}')
        tags = "".join(f"<span>{esc(t)}</span>" for t in ING_TAGS.get(n.lower(), ["Whole ingredient"]))
        cards.append(
            f'<article class="pdp2-ing2"><h3 style="color:{darker(c, .8)}">{esc(n)}</h3><p>{esc(d)}</p>'
            f'<div class="pdp2-ing2__pic" style="--c:{c}">{pic}<div class="pdp2-ing2__tags">{tags}</div></div></article>')
    return "".join(cards)


def ingredients(x, cfg, style, local_img):
    """d'you 'Inside every drop': heading block + rail of ingredient cards."""
    what = "bottle" if cfg.get("kanji") else "cup"
    return f'''<section class="pdp2-sec pdp2-ingsec" id="pdp2-ingredients" {style}>
  <div class="pdp2-ingsec__head"><span class="mono">Inside every {what}</span>
    <h2>Powered by {len(x["ingredients"])} <em>whole</em> ingredients.</h2>
    <a href="#pdp2-truth" class="pdp2-btn-line">View all ingredients</a></div>
  <div class="pdp2-rail pdp2-ingsec__rail">{ingredient_cards(x)}</div>
</section>'''


def truth(x, cfg, style):
    """The Whole Truth: 'N ingredients only', a layered cup, then nutrition per serve as tiles."""
    names = [n for _, n, _ in x["ingredients"]]
    what = "bottle" if cfg.get("kanji") else "cup"
    rows = x["nutrition"]
    # Highlight boxes: the four numbers people look for first, in this order, if the label has them.
    order = ["energy", "sugar", "total fat", "protein", "carbohydrate", "sodium", "dietary fibre"]
    key = sorted((r for r in rows if r[0].lower() in order), key=lambda r: order.index(r[0].lower()))[:4]
    tiles = "".join(f'<div class="pdp2-nut2__tile"><b>{esc(v)}</b><span>{esc(k)}</span></div>' for k, v in key)
    # Full table, label style. Sugar and fibre sit under carbohydrate, as on a pack label.
    sub = {"sugar", "sugars", "added sugar", "dietary fibre", "fibre"}
    trs = "".join(
        f'<tr class="{"is-sub" if k.lower() in sub else ""}"><th scope="row">{esc(k)}</th><td>{esc(v)}</td></tr>' for k, v in rows)
    serving = x["nut_source"].split(":")[0] if x["nut_source"].lower().startswith("per serve") else "Per serve"
    table = ""
    if rows:
        table = f'''<div class="pdp2-ntab">
      <h3>Nutrition information</h3>
      <p class="pdp2-ntab__serve">{esc(serving)}</p>
      <table><thead><tr><th scope="col">Nutrient</th><th scope="col">Per serve</th></tr></thead><tbody>{trs}</tbody></table>
      <p class="pdp2-ntab__src">{esc(x["nut_source"]) if not x["nut_source"].lower().startswith("per serve") else "Values from the pack label."}</p>
    </div>'''
    return f'''<section class="pdp2-sec pdp2-truth" id="pdp2-truth" {style}>
  <div class="pdp2-truth__head"><h2>{len(names)} ingredients only!</h2><p>Let's break it down, {what} by {what}.</p></div>
  <div class="pdp2-truth__grid">
    <div class="pdp2-truth__ing">
      <div class="pdp2-stack" data-pdp2-reveal>{stack_svg(names)}</div>
      <p class="pdp2-truth__list"><b>Full list:</b> {esc(", ".join(names))}. That's it. Nothing else goes in.</p>
    </div>
    {table}
  </div>
  {f'<div class="pdp2-nut2__grid pdp2-truth__keys">{tiles}</div>' if tiles else ""}
</section>'''


# Sticky notes: what is NOT in the product. Claims come from the product's own page copy;
# anything not on the label yet is marked SAMPLE so it gets checked before launch.
NOT_IN = {
    GE: [("No caffeine", "Your morning cup, minus the 11 am crash.", False),
         ("No added sugar", "Cinnamon and fennel bring the sweetness.", False),
         ("No 'natural flavours'", "Six whole ingredients. You can read every one.", False),
         ("No tea dust or fillers", "Whole spice, cut and blended. Nothing to bulk it up.", True)],
    KANJI: [("No added sugar", "0.85 g sugar per serve, all from the vegetables.", False),
            ("No fizz, no colour", "The ruby colour is just beetroot.", True),
            ("No vinegar shortcut", "Soured slowly by fermentation, the old way.", True),
            ("No preservatives", "Which is why it travels chilled.", True)],
}
PROMISE = {
    GE: ["Caffeine-free", "No added sugar", "Nothing artificial", "Made by a physician"],
    KANJI: ["No added sugar", "Naturally fermented", "Nothing artificial", "Delivered chilled"],
}
MARQUEE = {
    GE: ["no caffeine", "no added sugar", "no artificial flavour", "no fillers", "nothing to hide"],
    KANJI: ["no added sugar", "no fizz", "no artificial colour", "no shortcuts", "nothing to hide"],
}
ICONS = {  # simple line icons, drawn inside a crossed circle like Earthful's promise row
    "cup": '<path d="M20 22h20v10a10 10 0 0 1-20 0z M40 25h4a4 4 0 0 1 0 8h-4"/>',
    "cube": '<path d="M21 24l9-5 9 5v11l-9 5-9-5z M21 24l9 5 9-5 M30 29v11"/>',
    "flask": '<path d="M26 17h8 M27 17v8l-7 13h20l-7-13v-8"/>',
    "leaf": '<path d="M19 40c0-12 8-20 22-21-1 14-9 22-21 22 M20 40l12-12"/>',
    "doc": '<path d="M22 18h12l6 6v18H22z M27 30h8 M31 26v8"/>',
    "jar": '<path d="M24 17h12v4l3 4v17H21V25l3-4z M24 21h12"/>',
    "snow": '<path d="M30 17v26 M19 23l22 14 M41 23L19 37"/>',
}
PROMISE_ICON = {"Caffeine-free": ("cup", True), "No added sugar": ("cube", True), "Nothing artificial": ("flask", True),
                "Made by a physician": ("doc", False), "Naturally fermented": ("jar", False), "Delivered chilled": ("snow", False)}


def promise_icon(label):
    k, crossed = PROMISE_ICON.get(label, ("leaf", False))
    cross = '<path d="M14 14l32 32"/>' if crossed else ""
    return (f'<svg viewBox="0 0 60 60" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle cx="30" cy="30" r="23"/>{ICONS[k]}{cross}</svg>')


def notin(handle, cfg, style, title):
    notes = NOT_IN.get(handle, [])
    if not notes:
        return ""
    tilt = ["-2deg", "1.5deg", "-1deg", "2deg"]
    cards = "".join(
        f'<article class="pdp2-note2" style="--t:{tilt[i % 4]}"><i class="pdp2-note2__clip"></i><h3>{esc(h)}</h3>'
        f'<p>{esc(t)}</p>{sample() if s else ""}<svg class="pdp2-note2__x" viewBox="0 0 24 24"><path d="M5 5l14 14M19 5L5 19"/></svg></article>'
        for i, (h, t, s) in enumerate(notes))
    words = MARQUEE.get(handle, [])
    run = "".join(f"<span>{esc(w)}</span><i>•</i>" for w in words) * 3
    prom = "".join(f'<div class="pdp2-promise__item">{promise_icon(p)}<span>{esc(p)}</span></div>' for p in PROMISE.get(handle, []))
    return f'''<section class="pdp2-sec pdp2-notin" id="pdp2-notin" {style}>
  <div class="pdp2-notin__head"><h2>What's <u>not</u> in my {esc(title)}</h2>
    <svg class="pdp2-notin__doodle" viewBox="0 0 80 80" aria-hidden="true"><path d="M14 12l8 34 M30 8l4 36" /><circle cx="22" cy="58" r="4"/><circle cx="36" cy="54" r="4"/><circle cx="60" cy="30" r="14"/><path d="M50 20l20 20M70 20L50 40 M60 44v26 M50 72h20"/></svg></div>
  <div class="pdp2-rail">{cards}</div>
</section>
<div class="pdp2-marquee" aria-hidden="true"><div>{run}</div></div>
<section class="pdp2-sec pdp2-promise" {style}><h2>Our promise</h2><div class="pdp2-promise__row">{prom}</div></section>'''


# ---------------------------------------------------------------------------------------------
LINEUP = {  # brand book time-of-day rituals
    "morning": [(GE, "7 AM", "On waking, before chai"),
                ("habit-kesar-elaichi-15-sachets", "8 AM", "Stir into breakfast milk")],
    "afternoon": [(KANJI, "12 PM", "One bottle, before lunch"),
                  ("hibiscus-infusion-25-sachets", "4 PM", "Hot, or over ice")],
    "night": [("golden-latte-jar-90g", "9 PM", "Haldi doodh before bed")],
}
NODE = {
    "morning": '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2"/>',
    "afternoon": '<path d="M3 17h18M7 17a5 5 0 0 1 10 0M12 6v3M5 10l2 2M19 10l-2 2"/>',
    "night": '<path d="M20 14A8 8 0 0 1 10 4a8 8 0 1 0 10 10z"/>',
}


def lineup(P, handle, style, local_img):
    here = next((k for k, rows in LINEUP.items() if any(h == handle for h, _, _ in rows)), "morning")
    tabs, panels, step = [], [], 0
    for key, rows in LINEUP.items():
        tabs.append(f'<button type="button" class="{"is-on" if key == here else ""}" data-pdp2-tab="{key}">{key.title()}</button>')
        items = []
        for h, t, note in rows:
            if h not in P:
                continue
            step += 1
            p = P[h]
            v = p["variants"][0]
            act = ('<span class="pdp2-line__here">You are here</span>' if h == handle else
                   f'<button type="button" class="pdp2-line__add js-grid-cart" data-id="{v["id"]}">Add · ₹{v["price"] // 100:,}</button>')
            items.append(
                f'<article class="pdp2-line__step{" is-here" if h == handle else ""}" data-habit-product-title="{esc(p["title"])}">'
                f'<a href="/products/{h}" class="pdp2-line__img"><img src="{local_img(p["featured_image"])}" alt="" loading="lazy"></a>'
                f'<span class="pdp2-line__n">Step {step} · {t}</span>'
                f'<span class="pdp2-line__node"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">{NODE[key]}</svg></span>'
                f'<b>{esc(p["title"])}</b><p>{esc(note)}</p>{act}</article>')
        panels.append(f'<div class="pdp2-steps__panel" data-panel="{key}"{"" if key == here else " hidden"}><div class="pdp2-rail pdp2-line">{"".join(items)}</div></div>')
    return f'''<section class="pdp2-sec pdp2-lineup" id="pdp2-lineup" {style}>
  <div class="pdp2-lineup__head"><span class="mono">Step by step</span><h2>Your daily lineup, <em>sorted</em>.</h2></div>
  <div class="pdp2-ttabs" role="tablist">{"".join(tabs)}</div>
  {"".join(panels)}
</section>'''


# ---------------------------------------------------------------------------------------------
REVIEWS = {  # SAMPLE: hard-coded for the visual only. Real reviews come from Judge.me.
    "generic": [
        (5, "Priya Malhotra", "28/11/2026", True, "Part of my day now", "I wasn't sure I'd keep it up, but it is easy to make and I enjoy it."),
        (5, "Karan Sethi", "24/11/2026", True, "Better than I expected", "Bought it for my mother, ended up using half of it myself."),
        (4, "Ananya Rao", "19/11/2026", True, "Good, took a few tries", "I adjusted how much water I use and now it is just right."),
        (5, "Vikram Joshi", "11/11/2026", False, "Ordering again", "Tastes real, nothing artificial about it. Repeat order placed."),
    ],
    "default": [
        (5, "Priya Malhotra", "28/11/2026", True, "My 7 am cup now", "I used to wake up feeling like a rusty hinge. Two weeks of this before chai and mornings feel easier. Tastes warm, not medicinal."),
        (5, "Karan Sethi", "24/11/2026", True, "Better than I expected", "Bought it for my mother, ended up stealing half the pouch. The ginger kick is lovely."),
        (4, "Ananya Rao", "19/11/2026", True, "Good, a little strong", "Nice and earthy. I steep it a minute less than the pack says and it is perfect."),
        (5, "Vikram Joshi", "11/11/2026", False, "Heavy dinners, sorted", "A cup after a big meal and I don't feel like a balloon. Repeat order placed."),
    ],
    "kan": [
        (5, "Sneha Kapoor", "29/11/2026", True, "Replaced my cold drink", "4 pm used to mean a cola. Now it is a chilled Kanji. Tangy, salty, a bit of spice. Love it."),
        (5, "Rahul Mehra", "25/11/2026", True, "Tastes like home", "Exactly like the kanji my nani made every winter. Arrived cold and well packed."),
        (4, "Divya Iyer", "20/11/2026", True, "Acquired taste, now hooked", "First sip was a surprise. By the third bottle I was looking forward to it before lunch."),
        (5, "Arjun Bhatia", "13/11/2026", False, "Moved to the monthly plan", "Did the trial pack, felt lighter after meals, switched to monthly."),
    ],
}


def reviews(cfg, style):
    rating, count = cfg["rating"]
    total = int(count)
    split = [0.78, 0.15, 0.04, 0.02, 0.01]
    bars = "".join(
        f'<div class="pdp2-rev__bar"><span>{5 - i} ★</span><i><b style="width:{s * 100:.0f}%"></b></i><small>{round(total * s)}</small></div>'
        for i, s in enumerate(split))
    items = "".join(
        f'<article class="pdp2-rev__item"><div class="pdp2-rev__stars">{"★" * r}<span>{"★" * (5 - r)}</span></div>'
        f'<div class="pdp2-rev__who"><i>{esc(n[0])}</i><div><b>{esc(n)}</b>{"<em>Verified</em>" if v else ""}<small>{esc(d)}</small></div></div>'
        f'<h3>{esc(t)}</h3><p>{esc(b)}</p><button type="button" class="pdp2-rev__help">Helpful?  👍 {(len(b) % 17) + 2}</button></article>'
        for r, n, d, v, t, b in REVIEWS["kan" if cfg.get("kanji") else "generic" if cfg.get("generic") else "default"])
    return f'''<section class="pdp2-sec pdp2-rev" id="pdp2-reviews" {style}>
  <div class="pdp2-rev__head"><span class="mono">Customer reviews {sample()}</span><h2>Real people. Real reviews.</h2></div>
  <div class="pdp2-rev__summary">
    <div class="pdp2-rev__score"><b>{rating}</b><div><span class="pdp2-stars">★★★★★</span><small>out of 5 · based on {count} reviews</small></div></div>
    <div class="pdp2-rev__bars">{bars}</div>
    <button type="button" class="pdp2-rev__write">Write a review</button>
  </div>
  <div class="pdp2-rev__filters pdp2-rail"><button type="button" class="is-on">All</button><button type="button">With photos</button><button type="button">Verified</button><button type="button">5 ★</button><button type="button">Most recent ▾</button></div>
  <div class="pdp2-rev__list">{items}</div>
  <button type="button" class="pdp2-btn-line pdp2-rev__more">View all {count} reviews</button>
</section>'''


# ---------------------------------------------------------------------------------------------
# Round 3: uneven "what people say" wall (after the KANJI+ reference) and a video library.
# SAMPLE: quotes, names and photos are stand-ins until real customer posts are collected.
ASSET = "/cdn/shop/t/25/assets/"
WALL = {
    "generic": [
        ("q", "Radhika M.", "Easy to make and it actually tastes good. I look forward to it."),
        ("q", "Nitin A.", "It slipped into my routine without any effort."),
        ("p", "tall", 0, "50% 45%"),
        ("q", "Shweta K.", "I like that I can read every ingredient on the pack."),
        ("p", "short", 1, "50% 50%"),
        ("q", "Amit V.", "Takes two minutes, even on a busy morning."),
        ("p", "tall", 2, "50% 60%"),
        ("q", "Ananya G.", "My mother asked where I got it, then kept the pack."),
        ("p", "short", 0, "30% 70%"),
    ],
    "default": [
        ("q", "Radhika M.", "Warm, gingery and not medicinal. It has quietly replaced my second chai."),
        ("q", "Nitin A.", "The cup after a heavy dinner is the one I never skip now."),
        ("p", "tall", 0, "50% 45%"),
        ("q", "Shweta K.", "I like that I can read every ingredient on the pack."),
        ("p", "short", 1, "50% 50%"),
        ("q", "Amit V.", "Tastes traditional, takes two minutes at my desk."),
        ("p", "tall", 2, "8% 70%"),
        ("q", "Ananya G.", "My mother asked where I got it, then kept the pouch."),
        ("p", "short", 0, "20% 70%"),
    ],
    "kan": [
        ("q", "Radhika M.", "Tastes fresh and homemade. It is an easy part of my day now."),
        ("q", "Neha A.", "The mustard and ginger come through. Nothing like a sugary drink."),
        ("p", "tall", 0, "50% 50%"),
        ("q", "Shweta K.", "Bold, sour, properly fermented. Best chilled before lunch."),
        ("p", "short", 1, "50% 50%"),
        ("q", "Amit V.", "One small bottle, very easy to fit into a work day."),
        ("p", "tall", 1, "30% 60%"),
        ("q", "Kunal M.", "Tangy and refreshing. My 4 pm cold drink is gone."),
        ("p", "short", 0, "30% 30%"),
    ],
}


def wall(P, handle, cfg, style, local_img):
    kan = cfg.get("kanji")
    pics = [local_img(P[handle]["featured_image"])]
    own = [local_img(i) for i in P[handle].get("images", [])]
    if kan:
        pics += [ASSET + "habit-img-kanji.jpg"]
    elif cfg.get("generic"):
        pics = (own + pics * 3)[:3]
    else:
        pics += [ASSET + "habit-img-golden-elixir.jpg", local_img(P[handle]["featured_image"])]
    tiles = []
    for item in WALL["kan" if kan else "generic" if cfg.get("generic") else "default"]:
        if item[0] == "q":
            _, name, quote = item
            initials = "".join(w[0] for w in name.split())[:2]
            tiles.append(f'<article class="pdp2-wall__q"><span class="pdp2-wall__stars">★★★★★</span>'
                         f'<div><i>{esc(initials)}</i><b>{esc(name)}</b></div><p>{esc(quote)}</p></article>')
        else:
            _, size, n, pos = item
            tiles.append(f'<figure class="pdp2-wall__p pdp2-wall__p--{size}"><img src="{pics[n]}" alt="" loading="lazy" style="object-position:{pos}">{sample()}</figure>')
    return f'''<section class="pdp2-sec pdp2-wallsec" id="pdp2-wall" {style}>
  <div class="pdp2-wallsec__head"><h2>What people <em>say</em></h2><span>{sample()} stand-in quotes and photos</span></div>
  <div class="pdp2-wall">{"".join(tiles)}</div>
</section>'''


def library(cfg, style):
    brew = "How to have it" if cfg.get("kanji") else "How to brew"
    clips = [("brew", brew, "The two-minute method"), ("ing", "Ingredients", "What goes in, and why"),
             ("dr", "Dr. Aneet explains", "Who it is for"), ("people", "Customer stories", "A week with it"),
             ("dr", "Dr. Aneet explains", "Questions we get most"), ("brew", brew, "Three ways to enjoy it")]
    cats = list(dict((k, label) for k, label, _ in clips).items())
    chips = '<button type="button" class="is-on" data-pdp2-lib="all">All</button>' + "".join(
        f'<button type="button" data-pdp2-lib="{k}">{esc(label)}</button>' for k, label in cats)
    cards = "".join(
        f'<figure class="pdp2-lib__item" data-cat="{k}"><div class="pdp2-lib__slot"><i></i><span>Video coming soon</span></div>'
        f'<figcaption><small>{esc(label)}</small>{esc(t)}</figcaption></figure>' for k, label, t in clips)
    return f'''<section class="pdp2-sec pdp2-lib" id="pdp2-library" {style}>
  <div class="pdp2-sec__head"><div><span class="mono">Video library {sample()}</span><h2>Still curious? Press play.</h2></div></div>
  <div class="pdp2-rail pdp2-lib__chips">{chips}</div>
  <div class="pdp2-lib__grid">{cards}</div>
</section>'''
