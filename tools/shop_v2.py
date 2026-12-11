"""The Shop all page: three ranges to tap at the top, every product underneath, grouped by range.
Tapping a range shows only that range; tapping it again (or "Show all") brings everything back.

The live page splits 14 products over two pages, so the two on page 2 are added here and the page
links removed. build.py calls apply() after the product cards are rewritten. CSS/JS habit-shop.*
(prefix hsp-). On Shopify: set the collection to show all products, and group by product type.
"""
import re

import menu_v2
from cards_v2 import products, window
from pdp_v2 import ASSET, esc

CARD = re.compile(r'<article class="card habit-reference-card hpc"([^>]*)>.*?</article>', re.S)


def range_of(handle):
    if "kanji" in handle:
        return "pour"
    return "stir" if handle.startswith("habit-") else "brew"


def missing_card(handle):
    p = products()[handle]
    title = esc(p["title"])
    image = f'<img src="{p["featured_image"]}" alt="{title}" width="760" height="760" loading="lazy">'
    body = window(handle, title, image, p["variants"][0])
    return f'<article class="card habit-reference-card hpc" data-habit-product-title="{title}">{body}</article>'


def switcher(counts):
    tiles = ""
    for key, name, line, _, _, handles in menu_v2.RANGES:
        tiles += (f'<button type="button" class="hsp-tile is-{key}" data-hsp="{key}" aria-pressed="false">'
                  f'<img src="{menu_v2.picture(handles[0])}" alt="" width="52" height="52">'
                  f'<span><b>{name}</b><small>{counts[key]} <span class="hsp-word">products</span></small></span></button>')
    return (f'<nav class="hsp-nav" aria-label="Shop by range"><div class="hsp-tiles">{tiles}</div></nav>'
            f'<p class="hsp-status" aria-live="polite"><span>Showing all {sum(counts.values())}</span>'
            '<button type="button" data-hsp="" hidden>Show all ×</button></p>')


def apply(html, page):
    if page != "collections/all":
        return html
    cards = [(m.group(0), re.search(r'href="/products/([\w-]+)"', m.group(0)).group(1)) for m in CARD.finditer(html)]
    if not cards:
        return html
    have = {handle for _, handle in cards}
    cards += [(missing_card(h), h) for h in products() if h not in have]
    groups = {key: [c for c, h in cards if range_of(h) == key] for key, *_ in menu_v2.RANGES}
    grid = ""
    for key, name, line, *_ in menu_v2.RANGES:
        grid += f'<header class="hsp-head is-{key}" data-range="{key}"><h2>{name}</h2><span>{line}</span></header>'
        grid += "".join(c.replace("<article ", f'<article data-range="{key}" ', 1) for c in groups[key])
    spans = [m.span() for m in CARD.finditer(html)]
    html = html[:spans[0][0]] + grid + html[spans[-1][1]:]
    html = re.sub(r'<nav class="habit-pagination".*?</nav>', "", html, flags=re.S)
    html = html.replace(f'<span class="mono">{len(cards)} blends</span>', "", 1)
    nav = switcher({k: len(v) for k, v in groups.items()})
    html = re.sub(r'(<form class="habit-sort")', lambda m: nav + m.group(1), html, count=1)
    tags = (f'<link href="{ASSET}habit-shop.css" rel="stylesheet" type="text/css" />\n'
            f'<script src="{ASSET}habit-shop.js" defer></script>\n')
    return html.replace("</head>", tags + "</head>", 1)
