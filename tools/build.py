"""Assemble src/ into site/ (the folder tools/serve.py serves).

    python3 tools/build.py

Pages: src/pages/<page>/layout.html with <!-- @section x --> (from the page folder)
and <!-- @shared x --> (from src/shared/). Static files (CSS, JS, images, product
data) come from site-live/, except anything in src/assets/, which wins. Put edited
or new CSS/JS in src/assets/ under the same path, e.g.
src/assets/cdn/shop/t/25/assets/habit-storefront.css
"""
import os
import re
import shutil

import cards_v2
import cart_deals
import kits_v2
import menu_v2
import pdp_packs
import shop_v2
import upsell

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = os.path.join(ROOT, "site-live")
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "site")
SLOT = re.compile(r"<!-- @(section|shared) ([\w.-]+) -->")


KANJI_STORY = "/pages/how-kanji-is-made"
KANJI_LINK = re.compile(r'href="(?:https://habitdaily\.in)?(?:/collections/[\w-]+)?/products/thanda-club-kanji-210ml/?(?:\?variant=\d+)?"')


def kanji_route(html, page):
    """Owner, 10 Dec 2026: Kanji is introduced by its story page, so every plain Kanji link goes there.
    The product page opens only for a chosen pack (?pack=N), which the story page's cards link to."""
    html = KANJI_LINK.sub(f'href="{"#klp-packs" if page == KANJI_STORY.strip("/") else KANJI_STORY}"', html)
    if page == "products/thanda-club-kanji-210ml":
        html = html.replace("<head>", f'<head>\n<script>if(!new URLSearchParams(location.search).has("pack"))location.replace("{KANJI_STORY}")</script>', 1)
    return html


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(LIVE, OUT, ignore=lambda d, names: [n for n in names if n == "index.html"])
    assets = os.path.join(SRC, "assets")
    if os.path.isdir(assets):
        shutil.copytree(assets, OUT, dirs_exist_ok=True)
    pages_dir = os.path.join(SRC, "pages")
    cart_deals.write_stand_ins()
    upsell.write_stand_ins()
    n = 0
    for d, _, files in os.walk(pages_dir):
        if "layout.html" not in files:
            continue
        page = os.path.relpath(d, pages_dir)

        def fill(m, d=d):
            base = os.path.join(SRC, "shared") if m.group(1) == "shared" else d
            p = os.path.join(base, m.group(2) + ".html")
            if not os.path.exists(p):
                return ""  # section removed on purpose
            return open(p, encoding="utf-8").read().rstrip("\n")

        html = SLOT.sub(fill, open(os.path.join(d, "layout.html"), encoding="utf-8").read())
        html = menu_v2.apply(cards_v2.apply(html))
        html = shop_v2.apply(html, page.replace(os.sep, "/"))
        if page.startswith("products"):
            html = pdp_packs.apply(kits_v2.product_strip(html), page.replace(os.sep, "/"))
        html = upsell.apply(cart_deals.free_shipping(html), page.replace(os.sep, "/"))
        html = kanji_route(html, page.replace(os.sep, "/"))
        html = html.replace("</body>", cart_deals.tags(page.replace(os.sep, "/"), html) + "</body>", 1)
        target = os.path.join(OUT, "" if page == "home" else page, "index.html")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        open(target, "w", encoding="utf-8").write(html)
        n += 1
    print(f"built {n} pages into site/")


if __name__ == "__main__":
    main()
