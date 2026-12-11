"""One product window for the home page and the shop pages, in the format of the "Pairs well with"
cards on the Golden Elixir page: moment on a dark band, name, stars, price with percentage off,
one line on what it is for, then the theme's own Add to cart and Buy now buttons.

Home cards are built with card(); the live collection cards are rewritten at build time by apply().
Ratings are SAMPLE until real reviews are wired.
"""
import json
import os
import re

from pdp_v2 import ASSET, LIVE, apply_demo_mrp, esc
from pdp_v2_blocks import CARD
from points_rules import earns

MORE = {
    "blue-rose": ("Evening calm", "Butterfly pea and rose", "4.7"),
    "kanji-trial-pack": ("Probiotic kanji", "Supports a happy gut", "4.7"),
    "kanji-monthly-subscription": ("Kanji on repeat", "Fresh bottles, every two weeks", "4.7"),
}
LIVE_CARD = re.compile(r'<article class="card habit-reference-card"([^>]*)>(.*?)</article>', re.S)
GRID = re.compile(r'<div class="grid[^"]*"[^>]*>\s*(?=<article class="card habit-reference-card hpc")')
_products = None


def copy_for(handle):
    return MORE.get(handle) or CARD.get(handle) or ("Daily ritual", "Made by a physician", "4.7")


def buttons(variant, title):
    """The theme's own pair, exactly as its collection cards write it."""
    sold = not variant.get("available", True)
    off = " disabled" if sold else ""
    return (f'<div class="cbtns"><div class="habit-inline-cart" data-habit-inline-cart>'
            f'<button class="btn btn-line js-grid-cart" type="button" data-id="{variant["id"]}" aria-label="Add {esc(title)} to cart"{off}>'
            f'{"Sold out" if sold else "Add to cart"}</button>'
            '<div class="habit-inline-quantity" hidden role="group" aria-label="Quantity"><button type="button" data-habit-inline-step="-1" aria-label="Decrease quantity">−</button>'
            '<output aria-live="polite">0</output><button type="button" data-habit-inline-step="1" aria-label="Increase quantity">+</button></div>'
            '<span class="habit-inline-status" role="status" aria-live="polite"></span></div>'
            f'<button class="btn btn-ink habit-reference-card__buy" type="button" data-habit-buy-now data-variant-id="{variant["id"]}"{off}>Buy now</button></div>')


def window(handle, name, image, variant, band="", pack="", badge="", cbtns=""):
    """The inside of a product window."""
    moment, line, rating = copy_for(handle)
    price, mrp = variant["price"], variant.get("compare_at_price") or 0
    off = round((1 - price / mrp) * 100) if mrp and mrp > price else 0
    return (f'<a class="hpc-img" href="/products/{handle}">{image}'
            + (f'<i class="hpc-flag">{badge}</i>' if badge else "")
            + f'<span class="hpc-band">{esc(band or moment)}</span></a>'
            '<div class="hpc-body">'
            + (f'<small class="hpc-pack">{pack}</small>' if pack else "")
            + f'<h3 class="hpc-name"><a href="/products/{handle}">{name}</a></h3>'
            f'<p class="hpc-stars"><span aria-hidden="true">★★★★★</span> {rating}</p>'
            f'<p class="hpc-price"><b>₹{price // 100:,}</b>'
            + (f'<s>₹{mrp // 100:,}</s><em>{off}% OFF</em>' if off else "")
            + f'</p><p class="hpc-line">{esc(line)}</p>'
            f'<p class="hpc-earn">✦ Earns {earns(price)} points</p>'
            + (cbtns or buttons(variant, re.sub("<[^>]+>", "", name)))
            + "</div>")


def products():
    global _products
    if _products is None:
        data = apply_demo_mrp(json.load(open(os.path.join(LIVE, "_mirror", "products.json"), encoding="utf-8")))
        _products = {p["handle"]: p for p in data}
    return _products


def _rewrite(match):
    attrs, inner = match.group(1), match.group(2)
    link = re.search(r'class="phl" href="/products/([\w-]+)"', inner)
    image = re.search(r"<img [^>]*>", inner)
    name = re.search(r"<h3>\s*(.*?)\s*</h3>", inner, re.S)
    pair = re.search(r'(<div class="cbtns">.*</div>)\s*</div>\s*$', inner, re.S)
    if not (link and image and name and pair):
        return match.group(0)
    handle, cbtns = link.group(1), pair.group(1)
    variants = products()[handle]["variants"]
    wanted = re.search(r'data-id="(\d+)"', cbtns)
    variant = next((v for v in variants if wanted and str(v["id"]) == wanted.group(1)), variants[0])
    if "Sold out</button>" in cbtns:
        cbtns = cbtns.replace("data-habit-buy-now", "disabled data-habit-buy-now", 1)
    pack = re.search(r'habit-reference-card__pack">(.*?)</span>', inner, re.S)
    title = re.sub(r"<a [^>]*>|</a>", "", name.group(1))
    body = window(handle, title.strip(), image.group(0), variant, pack=pack.group(1).strip() if pack else "", cbtns=cbtns)
    return f'<article class="card habit-reference-card hpc"{attrs}>{body}</article>'


def apply(html):
    """Rewrite any live collection cards in a built page and add the stylesheet where windows exist."""
    html = LIVE_CARD.sub(_rewrite, html)
    html = GRID.sub(lambda m: '<p class="hpc-note">Star ratings are <span>sample</span></p>' + m.group(0), html)
    if 'class="hpc-body"' in html:
        html = html.replace("</head>", f'<link href="{ASSET}habit-cards-v2.css" rel="stylesheet" type="text/css" media="all" />\n</head>', 1)
    return html
