"""Gifting, rebuilt: a seasonal hamper collection, one page per hamper, and a quote page for
companies, wedding planners and event planners.

    python3 tools/gifting_v2.py && python3 tools/build.py

Pages written:
    /pages/gifting/                 the collection
    /pages/gifting/<slug>/          one page per hamper, with everything inside it
    /pages/corporate-gifting/       the page ads for B2B buyers should point at (?for=wedding or ?for=events)

Hamper line-ups, names and any price tagged SAMPLE are proposals for the owner to confirm.
Boxes made only of products already in the shop go into the cart with the live hamper code;
the others are ordered on WhatsApp until they exist as Shopify products.
Styles and script: habit-gifting.css, habit-gifting.js (class prefix hgf-).
"""
import json
import os
import re
import shutil

from bulk_quote import quote_section
from club_blocks import floating, sample, wa
from home_v2 import dock, products, rupees, write_page
from pdp_v2 import ASSET, ROOT, esc

PAGES = os.path.join(ROOT, "src", "pages", "pages")
GIFT = os.path.join(PAGES, "gifting")
B2B = os.path.join(PAGES, "corporate-gifting")
FILES = "/cdn/shop/files/"
STYLES = ("habit-gifting.css",)
SCRIPTS = ("habit-gifting.js",)

GE, LATTE = "golden-elixir-jar-50g", "golden-latte-jar-90g"
BREATHE, CHOCO = "breathe-well-infusion-jar-50g", "habit-choco-bliss-15-sachets"
KESAR, HIB25 = "habit-kesar-elaichi-15-sachets", "hibiscus-infusion-25-sachets"
KANJI = "kanji-trial-pack"

IMG = {
    "open": ASSET + "habit-gift-box-open.jpg",
    "closed": ASSET + "habit-gift-box-closed.jpg",
    "br": ASSET + "habit-gift-jar-br.jpg",
    "gl": ASSET + "habit-gift-jar-gl.jpg",
    "hib": ASSET + "habit-gift-hands-hib.jpg",
    "berry": ASSET + "habit-gift-hands-berry.jpg",
    "card": ASSET + "habit-gift-card-in-box.jpg",
    "keepsake": ASSET + "habit-gift-keepsake.jpg",
    "mix": ASSET + "habit-gift-xmas-mix.jpg",
    "ge": ASSET + "habit-gift-p-ge.jpg",
    "latte": ASSET + "habit-gift-p-latte.jpg",
    "breathe": ASSET + "habit-gift-p-breathe.jpg",
    "choco": ASSET + "habit-gift-p-choco.jpg",
    "kesar": ASSET + "habit-gift-p-kesar.jpg",
    "lattefull": FILES + "Golden_Turmeric_Latte_Product_Display.png",
    "breathefull": FILES + "Breathe_Well_Infusion_Still_Life.png",
    "chocofull": FILES + "Elegant_Choco_Bliss_Product_Reveal.png",
    "kanji": FILES + "SunlitKanjiBottlewithBeetrootGarnishes.png",
    "hibpouch": FILES + "Hibiscus_Infusion_Product_Poster.png",
}
VIDEO = ASSET + "habit-gift-hero.mp4"


def item(name, size, note, img, handle=None):
    return {"name": name, "size": size, "note": note, "img": img, "handle": handle}


# SAMPLE: line-ups, names and the prices marked sample=True are proposals.
HAMPERS = [
    {"slug": "artisanal-wellness-box", "name": "The Artisanal Wellness Box", "short": "Artisanal Box",
     "tag": "Signature", "line": "Four jars on gold satin, in a peacock keepsake trunk.",
     "who": "For the person who has everything", "occ": "festive family thanks", "price": 249900, "sample": True,
     "video": True, "tone": "peacock", "cover": IMG["open"],
     "gallery": [IMG["open"], IMG["closed"], IMG["gl"], IMG["br"], IMG["card"]],
     "box": "A hinged peacock trunk with a gold handle and satin lining. It stays on their shelf long after the jars are empty.",
     "items": [
         item("Golden Latte", "Jar", "Lakadong turmeric, roasted besan, desi ghee and khandsari. Stir into warm milk.", IMG["gl"]),
         item("Blue Rose Infusion", "Jar", "Rose petals, butterfly pea flowers and hibiscus. It brews violet.", IMG["br"]),
         item("Hibiscus Infusion", "Jar", "Whole hibiscus, brewed into a deep ruby cup.", IMG["hib"]),
         item("Berry Seed Mix", "Jar", "Seeds, nuts and berries for the 5 pm crunch.", IMG["berry"]),
     ]},
    {"slug": "winter-table", "name": "The Winter Table", "short": "Winter Table",
     "tag": "Christmas", "line": "A warm cup, a cocoa breakfast and a peppery brew.",
     "who": "For a home in December", "occ": "festive family", "tone": "pine", "cover": IMG["latte"], "trio": True,
     "gallery": [IMG["lattefull"], IMG["chocofull"], IMG["breathefull"]],
     "box": "Packed as a HABIT hamper with a hand-written card.", "cart": True,
     "items": [
         item("Golden Latte", "Jar · 90 g", "Golden turmeric milk for cold evenings.", IMG["latte"], LATTE),
         item("Choco Bliss", "15 sachets", "Real cocoa, roasted seeds and nuts. Breakfast in a minute.", IMG["choco"], CHOCO),
         item("Breathe Well", "Loose-leaf jar · 50 g", "A warm, peppery cup that supports easier breathing.", IMG["breathe"], BREATHE),
     ]},
    {"slug": "christmas-crunch", "name": "The Christmas Crunch", "short": "Christmas Crunch",
     "tag": "Christmas", "line": "Berry seed mix and golden latte. The December pairing.",
     "who": "For desks, hosts and neighbours", "occ": "festive thanks host", "price": 129900, "sample": True,
     "tone": "berry", "cover": IMG["mix"], "gallery": [IMG["mix"], IMG["berry"], IMG["gl"]],
     "box": "Two gold-lid jars in a festive gift box.",
     "items": [
         item("Berry Seed Mix", "Jar", "Seeds, nuts and berries. Crunchy, bright, gone by evening.", IMG["berry"]),
         item("Golden Latte", "Jar", "Golden turmeric milk to drink alongside.", IMG["gl"]),
     ]},
    {"slug": "keepsake-pair", "name": "The Keepsake Pair", "short": "Keepsake Pair",
     "tag": "Keepsake", "line": "A blue rose, a berry handful, one floral trunk.",
     "who": "For her, for mothers, for brides-to-be", "occ": "family wedding thanks", "price": 159900, "sample": True,
     "tone": "wine", "cover": IMG["keepsake"], "gallery": [IMG["keepsake"], IMG["br"], IMG["berry"]],
     "box": "A floral keepsake trunk with satin lining, a brass-tone clasp and handle.",
     "items": [
         item("Blue Rose Infusion", "Jar", "Rose petals, butterfly pea flowers and hibiscus. It brews violet.", IMG["br"]),
         item("Berry Seed Mix", "Jar", "Seeds, nuts and berries, sweet and salty.", IMG["berry"]),
     ]},
    {"slug": "morning-to-night", "name": "Morning to Night", "short": "Morning to Night",
     "tag": "Everyday", "line": "One cup on waking, one at breakfast, one before bed.",
     "who": "For parents", "occ": "family", "price": 148500, "tone": "sun", "cover": IMG["ge"], "trio": True,
     "gallery": [IMG["ge"], IMG["kesar"], IMG["lattefull"]], "box": "Packed as a HABIT gift set.",
     "items": [
         item("Golden Elixir", "Pouch · 25 sachets", "Lakadong turmeric and ginger, as a morning cup.", IMG["ge"], GE),
         item("Kesar Elaichi", "15 sachets", "Saffron and cardamom with roasted seeds and nuts.", IMG["kesar"], KESAR),
         item("Golden Latte", "Jar · 90 g", "A warm golden cup before bed.", IMG["latte"], LATTE),
     ]},
    {"slug": "kanji-party-crate", "name": "Kanji Party Crate", "short": "Party Crate",
     "tag": "For the host", "line": "Twelve bottles of Kanji and a pouch of Hibiscus for mocktails.",
     "who": "For whoever is hosting", "occ": "host festive", "price": 105600, "tone": "ruby", "cover": IMG["kanji"],
     "gallery": [IMG["kanji"], IMG["hibpouch"]], "box": "Delivered as a crate for the party table.",
     "items": [
         item("Kanji × 12", "12 bottles", "Slow-fermented beetroot and carrot with rai.", IMG["kanji"], KANJI),
         item("Hibiscus", "Pouch · 25 sachets", "For ruby mocktails.", IMG["hibpouch"], HIB25),
     ]},
]

OCCASIONS = [("all", "All"), ("festive", "Christmas &amp; festive"), ("family", "Family"), ("thanks", "Thank you"), ("host", "Hosts"), ("wedding", "Wedding")]

# (id, label, swatch class)
DESIGNS = [("wine", "Wine &amp; gold"), ("peacock", "Peacock"), ("pine", "Pine"), ("ivory", "Ivory bloom")]
NOTES = [
    ("Christmas", "Merry Christmas. Here is to warm cups and slow mornings."),
    ("New year", "A new year, one small good habit at a time."),
    ("Thank you", "Thank you, for everything. Now sit down and have a cup."),
    ("Wedding", "For your first mornings together."),
]

# SAMPLE: the calendar of future drops is a proposal.
DROPS = [
    ("Now", "Christmas &amp; New Year", "Keepsake trunks and winter jars", True),
    ("January", "Lohri &amp; Sankranti", "Warm, nutty, made for the bonfire", False),
    ("February", "Valentine’s", "The blue rose that turns violet", False),
    ("March", "Holi", "Ruby coolers and Kanji", False),
    ("August", "Rakhi", "Something your sibling will finish", False),
    ("October", "Diwali", "The year’s biggest boxes", False),
]


def rate_price(C, h):
    """(price, was, percent, sample) for a hamper, in paise."""
    if h.get("cart"):
        full = sum(C[i["handle"]]["variants"][0]["price"] for i in h["items"])
        return round(full * 0.9 / 100) * 100, full, 10, False
    return h["price"], 0, 0, h.get("sample", False)


def money(C, h, big=False):
    now, was, off, tagged = rate_price(C, h)
    return (f'<span class="hgf-price{" is-big" if big else ""}"><b>{rupees(now)}</b>'
            + (f"<s>{rupees(was)}</s><em>{off}% OFF</em>" if off else "")
            + (sample() if tagged else "") + "</span>")


def count_words(h):
    n = len(h["items"])
    return f'{n} treat{"s" if n > 1 else ""} inside'


def dots(h):
    return "".join(f'<img src="{i["img"]}" alt="" loading="lazy">' for i in h["items"][:4])


def trio(h):
    """No photo of this box yet, so the cover shows exactly what goes in it."""
    return (f'<span class="hgf-trio"><span>'
            + "".join(f'<img src="{i["img"]}" alt="{esc(i["name"])}">' for i in h["items"])
            + f'</span><b>{h["name"]}</b></span>')


def box_ids(C, h):
    """What goes into the cart for one box: the shop products it is made of, or the box itself."""
    if h.get("cart"):
        return [C[i["handle"]]["variants"][0]["id"] for i in h["items"]]
    return [box_variant(h)]


def box_variant(h):
    """Stand-in id for a box that is not a shop product yet (the local fake cart knows these)."""
    return 990000000000 + [x["slug"] for x in HAMPERS].index(h["slug"])


def buy_box(C, h, cls="is-ink"):
    """Add to cart that turns into a quantity counter, as on the collection pages."""
    ids = ",".join(str(i) for i in box_ids(C, h))
    return (f'<div class="hgf-qty" data-hamper="{esc(h["name"])}" data-slug="{h["slug"]}" data-ids="{ids}"{" data-saving" if h.get("cart") else ""}>'
            f'<button type="button" class="hgf-btn {cls}" data-hamper-add>Add to cart</button>'
            f'<div class="hgf-qty__count" role="group" aria-label="Quantity of {esc(h["name"])}" hidden>'
            '<button type="button" data-hamper-step="-1" aria-label="Remove one">−</button><output aria-live="polite">0</output>'
            '<button type="button" data-hamper-step="1" aria-label="Add one">+</button></div>'
            '<p class="hgf-qty__say" role="status"></p></div>')


def card(C, h, feature=False):
    media = (f'<video src="{VIDEO}" poster="{IMG["open"]}" muted loop playsinline preload="metadata" data-loop aria-label="The box being opened"></video>'
             if feature and h.get("video") else trio(h) if h.get("trio") else f'<img src="{h["cover"]}" alt="{esc(h["name"])}" loading="lazy">')
    url = f'/pages/gifting/{h["slug"]}/'
    return (f'<article class="hgf-card hgf-tone--{h["tone"]}{" is-feature" if feature else ""}" data-occ="{h["occ"]}">'
            f'<a class="hgf-card__link" href="{url}"><span class="hgf-card__media">{media}<i>{h["tag"]}</i></span>'
            f'<span class="hgf-card__body"><small>{h["who"]}</small><b>{h["name"]}</b><span class="hgf-card__line">{h["line"]}</span>'
            f'<span class="hgf-card__inside"><span class="hgf-dots">{dots(h)}</span><u>{count_words(h)}</u></span></span></a>'
            f'<div class="hgf-card__shop"><div class="hgf-card__foot">{money(C, h)}<a class="hgf-more" href="{url}">See inside →</a></div>'
            f'{buy_box(C, h)}</div></article>')


def landing(C):
    chips = "".join(f'<button type="button" data-occasion="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in OCCASIONS)
    cards = "".join(card(C, h, n == 0) for n, h in enumerate(HAMPERS))
    drops = "".join(
        f'<li class="{"is-now" if now else ""}"><small>{when}</small><b>{what}</b><span>{line}</span>'
        + (f'<a href="#hgf-shop">Shop this drop →</a>' if now else
           f'<a href="{wa("Hi, please tell me first when the " + what.replace("&amp;", "and") + " hampers open.")}" target="_blank" rel="noopener">Tell me first</a>')
        + "</li>" for when, what, line, now in DROPS)
    return f"""<div class="hgf" data-gifting>
<section class="hgf-hero">
  <div class="hgf-hero__text">
    <p class="hgf-kicker">The Christmas collection · 2026</p>
    <h1>Open <em>slowly.</em></h1>
    <p>Keepsake hampers of real herbs, seeds and spices. The kind of gift that gets finished, not forwarded.</p>
    <div class="hgf-hero__cta"><a class="hgf-btn is-gold" href="#hgf-shop">See the hampers</a><a class="hgf-link" href="#hbq-quote">25 boxes or more →</a></div>
  </div>
  <a class="hgf-hero__stage" href="/pages/gifting/artisanal-wellness-box/">
    <video src="{VIDEO}" poster="{IMG["open"]}" autoplay muted loop playsinline data-loop aria-label="A peacock gift box being opened to show four jars"></video>
    <span><small>Signature</small><b>The Artisanal Wellness Box</b><i aria-hidden="true">→</i></span>
  </a>
</section>

<ul class="hgf-promise"><li><b>Hand-written</b><span>your words on the card</span></li><li><b>Ready to give</b><span>no wrapping needed</span></li><li><b>To their door</b><span>add their address</span></li></ul>

{quote_section("hbq-gift")}

<section class="hgf-sec" id="hgf-shop">
  <header class="hgf-head"><p class="hgf-kicker">This season</p><h2>Pick a box, see what’s inside</h2></header>
  <div class="hgf-chips" role="group" aria-label="Occasion">{chips}</div>
  <div class="hgf-grid">{cards}
    <a class="hgf-card hgf-card--own" href="/pages/hamper/" data-occ="all festive family thanks host wedding">
      <span class="hgf-card__body"><small>Know them better than we do?</small><b>Build your own hamper</b><span class="hgf-card__line">Choose 3 to 8 items. Up to 20% off.</span><span class="hgf-card__foot"><span class="hgf-open">Start filling <i aria-hidden="true">→</i></span></span></span></a>
  </div>
</section>

<section class="hgf-sec hgf-how">
  <header class="hgf-head"><p class="hgf-kicker">A minute, start to finish</p><h2>How a gift lands</h2></header>
  <ol><li><i>1</i><b>Choose the box</b><span>Everything inside is listed before you pay.</span></li>
  <li><i>2</i><b>Design the card</b><span>Pick a sleeve colour, add their name and your line.</span></li>
  <li><i>3</i><b>We hand it over</b><span>Packed, carded and sent to them or to you.</span></li></ol>
</section>


<section class="hgf-sec">
  <header class="hgf-head"><p class="hgf-kicker">Seasonal drops {sample()}</p><h2>A new box for every season</h2></header>
  <ol class="hgf-drops">{drops}</ol>
</section>

<section class="hgf-sec hgf-faq">
  <details><summary>Can it go straight to them?</summary><p>Yes. Enter their address at checkout, or tell us on WhatsApp.</p></details>
  <details><summary>Does the card cost extra?</summary><p>No. We hand-write your words and tuck them into the box.</p></details>
  <details><summary>How are boxes without “Add to cart” ordered?</summary><p>Tap Order on WhatsApp. Your box, card and note are already filled in; we confirm and share the payment link.</p></details>
</section>
{quote_section("hbq-gift-end", anchor="hbq-quote-end", form_only=True)}
</div>"""


def designer(h):
    swatches = "".join(f'<button type="button" class="hgf-tone--{k}" data-design="{k}" aria-pressed="{"true" if k == h.get("card", "wine") else "false"}"><i></i><span>{t}</span></button>' for k, t in DESIGNS)
    notes = "".join(f'<button type="button" data-note="{esc(text)}">{label}</button>' for label, text in NOTES)
    return f"""<section class="hgf-sec hgf-design" id="hgf-card">
  <header class="hgf-head"><p class="hgf-kicker">Free · hand-written</p><h2>Make it theirs</h2></header>
  <div class="hgf-sleeve hgf-tone--wine" data-sleeve aria-live="polite">
    <span class="hgf-sleeve__brand">Dr. Aneet’s HABIT</span>
    <p class="hgf-sleeve__to" data-sleeve-to>For you,</p>
    <p class="hgf-sleeve__note" data-sleeve-note>Your words will appear here.</p>
    <span class="hgf-sleeve__box">{h["name"]}</span>
  </div>
  <div class="hgf-swatches" role="group" aria-label="Card design">{swatches}</div>
  <input type="text" class="hgf-field" data-to maxlength="30" placeholder="Their name" aria-label="Their name">
  <div class="hgf-notes" role="group" aria-label="Ready lines">{notes}</div>
  <textarea class="hgf-field" data-message rows="2" maxlength="200" placeholder="Or write your own line" aria-label="Your message"></textarea>
</section>"""


def pdp(C, h):
    slides, thumbs = [], []
    media = ([("video", VIDEO)] if h.get("video") else []) + ([("trio", h["cover"])] if h.get("trio") else []) + [("img", g) for g in h["gallery"]]
    for n, (kind, src) in enumerate(media):
        if kind == "video":
            slides.append(f'<figure><video src="{src}" poster="{IMG["closed"]}" autoplay muted loop playsinline data-loop aria-label="The box being opened"></video></figure>')
            thumb = IMG["closed"]
        elif kind == "trio":
            slides.append(f"<figure>{trio(h)}</figure>")
            thumb = src
        else:
            slides.append(f'<figure><img src="{src}" alt="{esc(h["name"])}, view {n + 1}"{"" if n == 0 else " loading=" + chr(34) + "lazy" + chr(34)}></figure>')
            thumb = src
        thumbs.append(f'<button type="button" data-thumb="{n}" aria-label="Show view {n + 1}"{" class=" + chr(34) + "is-on" + chr(34) if n == 0 else ""}><img src="{thumb}" alt="" loading="lazy">'
                      + ('<i aria-hidden="true">▶</i>' if kind == "video" else "") + "</button>")
    inside = "".join(
        f'<li data-unwrap><span class="hgf-wrap"><img src="{i["img"]}" alt="{esc(i["name"])}" loading="lazy"><span class="hgf-wrap__paper" aria-hidden="true"></span></span>'
        f'<div><small>{n + 1} of {len(h["items"])} · {i["size"]}</small><b>{i["name"]}</b><p>{i["note"]}</p>'
        + (f'<a href="/products/{i["handle"]}">About this →</a>' if i["handle"] else "") + "</div></li>"
        for n, i in enumerate(h["items"]))
    quick = "".join(f'<li><img src="{i["img"]}" alt=""><span>{i["name"]}</span></li>' for i in h["items"])
    now, was, off, tagged = rate_price(C, h)
    data = {"slug": h["slug"], "name": h["name"], "price": rupees(now), "cart": bool(h.get("cart")),
            "contents": [i["name"] for i in h["items"]]}
    after = "Goes to your cart with 10% hamper saving applied." if h.get("cart") else "Your card design and note travel with the box."
    ask = wa(f"Hi, I would like to order {h['name']} ({rupees(now)}).")

    def buy(cls):
        return buy_box(C, h, cls)

    hint = f"https://wa.me/?text=" + wa(f"Hint hint: I would love {h['name']} from Dr. Aneet's HABIT.").split("text=")[1]
    others = "".join(card(C, o) for o in [x for x in HAMPERS if x is not h][:3])
    value = ""
    if h.get("cart"):
        value = f'<p class="hgf-save">You save <b>{off}%</b> against buying the {len(h["items"])} separately.</p>'
    return f"""<div class="hgf hgf-pdp hgf-tone--{h["tone"]}" data-gifting>
<script type="application/json" data-hgf-box>{json.dumps(data, ensure_ascii=False)}</script>
<nav class="hgf-crumb"><a href="/pages/gifting/">← All hampers</a><a href="{hint}" target="_blank" rel="noopener">Drop a hint ♡</a></nav>
<div class="hgf-top">
<section class="hgf-gallery">
  <div class="hgf-gallery__rail" data-gallery>{"".join(slides)}</div>
  <div class="hgf-thumbs">{"".join(thumbs)}</div>
</section>
<section class="hgf-buy">
  <p class="hgf-pill">{h["tag"]} · {count_words(h)}</p>
  <h1>{h["name"]}</h1>
  <p class="hgf-lede">{h["line"]}</p>
  <p class="hgf-who">{h["who"]}</p>
  {money(C, h, True)}
  {value}
  <a class="hgf-quick" href="#hgf-inside"><ul>{quick}</ul><span>See everything inside ↓</span></a>
  <div class="hgf-buy__cta" data-main-cta>{buy("is-ink")}<a class="hgf-btn is-line" href="#hgf-card">Design the card first</a></div>
  <p class="hgf-fine">{after} <a class="hgf-ask" href="{ask}" target="_blank" rel="noopener">Or order on WhatsApp →</a></p>
  <p class="hgf-msg" data-msg role="status"></p>
</section>
</div>

<section class="hgf-sec hgf-inside" id="hgf-inside">
  <header class="hgf-head"><p class="hgf-kicker"><span data-unwrapped>0</span> of {len(h["items"])} unwrapped</p><h2>Inside the box</h2></header>
  <ol>{inside}</ol>
  <div class="hgf-trunk"><b>The box itself</b><p>{h["box"]}</p></div>
</section>

{designer(h)}

<section class="hgf-bulk">
  <p class="hgf-kicker">Need this for a team or a wedding?</p>
  <h2>25 boxes or more</h2>
  <p>Your logo on the sleeve, a note from Dr. Aneet inside, a quote in 24 hours.</p>
  <a class="hgf-btn is-gold" href="/pages/corporate-gifting/?box={h["slug"]}#hgf-quote">Get a bulk quote</a>
</section>

<section class="hgf-sec">
  <header class="hgf-head"><h2>Also wrapped this season</h2></header>
  <div class="hgf-grid is-more">{others}</div>
</section>

<div class="hgf-bar" data-bar hidden>
  <img src="{h["cover"]}" alt="">
  <div><b>{h["short"]}</b><span>{money(C, h)}</span></div>
  {buy("is-ivory")}
</div>
</div>"""


AUDIENCES = [
    ("corporate", "Teams &amp; clients", "Gifts your people will <em>talk about.</em>",
     "For HR, admin and procurement heads who are tired of sweet boxes that get passed on.", IMG["open"],
     ["New year and festive gifting", "Client and partner thank-yous", "Onboarding and work anniversaries", "Wellness week and Women’s Day"]),
    ("wedding", "Weddings", "A favour they <em>keep.</em>",
     "For wedding planners and families: a trunk that stays on the shelf and jars that get finished.", IMG["keepsake"],
     ["Invitation boxes", "Welcome hampers for guests", "Bridesmaid and family gifts", "Return favours in small sizes"]),
    ("events", "Events", "The gift bag nobody <em>leaves behind.</em>",
     "For event planners running conferences, launches and private evenings.", IMG["mix"],
     ["Speaker and VIP hampers", "Delegate kits", "Brand launch boxes", "Return gifts"]),
]

# (text, is it still a proposal)
PERKS = [
    ("Your logo", "on the sleeve of every box", False),
    ("Dr. Aneet’s note", "a physician’s hand inside", False),
    ("Quote in 24 hours", "with line-up and per-box price", False),
    ("Your line-up", "swap contents to fit the budget", True),
    ("Many addresses", "send us the list, we ship", True),
    ("Sample first", "see one box before you commit", True),
    ("GST invoice", "for company orders", True),
]

ASK = [
    ("role", "You are", ["HR or admin", "Procurement", "Founder", "Wedding planner", "Event planner", "Family"], False),
    ("qty", "How many boxes", ["25–50", "50–100", "100–300", "300+"], False),
    ("budget", "Budget per box", ["Under ₹750", "₹750–1,500", "₹1,500–3,000", "₹3,000+"], False),
    ("ship", "Delivery", ["One place", "Many addresses"], False),
    ("extras", "Add to it", ["Logo sleeve", "Dr. Aneet’s note", "Custom contents", "A sample first"], True),
]


def corporate(C):
    tabs = "".join(f'<button type="button" role="tab" data-for="{k}" aria-selected="{"true" if n == 0 else "false"}">{label}</button>' for n, (k, label, *_) in enumerate(AUDIENCES))
    panes = "".join(
        f'<section class="hgf-aud" data-aud="{k}"{"" if n == 0 else " hidden"}>'
        f'<div class="hgf-aud__text"><h1>{title}</h1><p>{line}</p><div class="hgf-hero__cta"><a class="hgf-btn is-gold" href="#hgf-quote">Get a quote</a>'
        f'<a class="hgf-link" href="{wa("Hi, I would like to discuss bulk gifting (" + label.replace("&amp;", "and") + ").")}" target="_blank" rel="noopener">Talk on WhatsApp →</a></div></div>'
        f'<figure><img src="{img}" alt="" {"" if n == 0 else "loading=" + chr(34) + "lazy" + chr(34)}></figure>'
        f'<ul>{"".join(f"<li>{u}</li>" for u in uses)}</ul></section>'
        for n, (k, label, title, line, img, uses) in enumerate(AUDIENCES))
    perks = "".join(f'<li><b>{a}</b><span>{b}</span>{sample() if s else ""}</li>' for a, b, s in PERKS)
    return f"""<div class="hgf hgf-corp" data-gifting data-corporate>
<div class="hgf-corp__hero">
  <div class="hgf-tabs" role="tablist" aria-label="Who are you gifting for">{tabs}</div>
  {panes}
</div>

{quote_section("hbq-corp", anchor="hgf-quote", more=False)}

<section class="hgf-sec">
  <header class="hgf-head"><p class="hgf-kicker">From 25 boxes</p><h2>What comes with a bulk order</h2></header>
  <ul class="hgf-perks">{perks}</ul>
</section>

<section class="hgf-sec hgf-how">
  <header class="hgf-head"><h2>From brief to doorstep</h2></header>
  <ol><li><i>1</i><b>Message us</b><span>Name, number and anything we should know.</span></li>
  <li><i>2</i><b>Quote in 24 hours</b><span>A line-up and a per-box price.</span></li>
  <li><i>3</i><b>Sign off</b><span>Contents, sleeve and note.</span></li>
  <li><i>4</i><b>Packed and sent</b><span>To one venue or your office.</span></li></ol>
</section>

<section class="hgf-sec hgf-faq">
  <details><summary>What is the smallest order?</summary><p>25 boxes. For fewer, shop the hampers directly.</p></details>
  <details><summary>How early should we ask?</summary><p>As early as you can. Festive and wedding dates fill first. Tell us your date and we confirm what is possible. {sample()}</p></details>
  <details><summary>Are these food products?</summary><p>Yes. Everything inside is food: herbs, seeds, spices and ferments. Ingredients are listed on every label.</p></details>
</section>
</div>"""


def prepare(folder, title, canonical):
    """A new page borrows the gifting page's original shell."""
    os.makedirs(folder, exist_ok=True)
    v1 = os.path.join(folder, "layout.v1.html")
    shutil.copyfile(os.path.join(GIFT, "habit-header.html"), os.path.join(folder, "habit-header.html"))
    shell = open(os.path.join(GIFT, "layout.v1.html"), encoding="utf-8").read()
    shell = re.sub(r"<title>.*?</title>", f"<title>{title} · HABIT</title>", shell, count=1, flags=re.S)
    shell = shell.replace('href="/pages/gifting">', f'href="{canonical}">', 1)
    open(v1, "w", encoding="utf-8").write(shell)
    open(os.path.join(folder, "layout.html"), "w", encoding="utf-8").write(shell)


def main():
    C = products()
    stand_ins = [{"id": box_variant(h), "title": h["name"], "price": h["price"], "image": h["cover"], "url": f"/pages/gifting/{h['slug']}/"}
                 for h in HAMPERS if not h.get("cart")]
    with open(os.path.join(ROOT, "src", "data", "hamper-products.json"), "w", encoding="utf-8") as f:
        json.dump(stand_ins, f, ensure_ascii=False, indent=1)
    write_page(GIFT, {"gf_home": landing(C) + floating() + dock(C)}, ["gf_home"], "gifting", styles=STYLES + ("habit-quote.css",), scripts=SCRIPTS + ("habit-quote.js",))
    for h in HAMPERS:
        folder = os.path.join(GIFT, h["slug"])
        prepare(folder, h["name"], f"/pages/gifting/{h['slug']}")
        write_page(folder, {"gf_box": pdp(C, h)}, ["gf_box"], h["slug"], styles=STYLES, scripts=SCRIPTS)
    prepare(B2B, "Corporate, wedding and event gifting", "/pages/corporate-gifting")
    write_page(B2B, {"gf_corp": corporate(C)}, ["gf_corp"], "corporate gifting", styles=STYLES + ("habit-quote.css",), scripts=SCRIPTS + ("habit-quote.js",))


if __name__ == "__main__":
    main()
