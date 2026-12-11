"""The Shop menu, rebuilt for every page. build.py calls apply() on each assembled page.

Laptop: ranges and "shop by need" on the left, product cards with prices and Add in the middle,
hamper / subscribe / gifting offers on the right. Phone: one screen with no scrolling and no
products or pictures: the three ranges, ways to save, page links and Dr. Aneet on WhatsApp.

The theme's own script still opens the menu and switches panels (data-habit-mega-target/panel,
data-habit-menu-close). Pictures are crops of live product images (habit-menu-*.jpg); remake with
crops(). Some percentages come from sample MRPs and are tagged. Styles: habit-menu.css/js (hmn-).
"""
import os

from cards_v2 import copy_for, products
from pdp_v2 import ASSET, ROOT, esc

OUT = os.path.join(ROOT, "src", "assets", "cdn", "shop", "t", "25", "assets")
SRC = os.path.join(ROOT, "site", "_ext", "cdn.shopify.com", "s", "files", "1", "0603", "3876", "5906", "files")
WHATSAPP = "https://wa.me/919910258919?text=Hi%20Dr.%20Aneet%2C%20help%20me%20pick%20a%20blend."

GE, BREATHE = "golden-elixir-jar-50g", "breathe-well-infusion-jar-50g"
THROAT, HIB = "sore-throat-infusion-jar-50g", "hibiscus-infusion-25-sachets"
LATTE, ROSE = "golden-latte-jar-90g", "blue-rose-infusion-jar-20g"
CHOCO, KESAR = "habit-choco-bliss-15-sachets", "habit-kesar-elaichi-15-sachets"
CLASSIC, KANJI = "habit-classic-unsweetened-15-sachets", "thanda-club-kanji-210ml"
KANJI_ADD = "kanji-trial-pack"
KANJI_PAGE = "/pages/how-kanji-is-made"  # the Kanji landing page (section kanji_lp.html)

# handle -> (picture key, short name, live image, crop box)
ITEMS = {
    GE: ("ge", "Golden Elixir", "GoldenElixirSeesawStillLife_5dc001ef-5b7b-4719-825e-6f73be5e680c.png", (230, 290, 890, 950)),
    BREATHE: ("breathe", "Breathe Well", "Breathe_Well_Infusion_Still_Life.png", (60, 320, 660, 920)),
    KANJI: ("kanji", "Kanji", "SunlitKanjiBottlewithBeetrootGarnishes.png", (210, 270, 1030, 1090)),
    CHOCO: ("choco", "Choco Bliss", "Choco_Bliss_Plant_Nutrition_Pouch_2.png", None),
    THROAT: ("throat", "Sore Throat", "SoreThroatHerbalInfusionAdvertisement.png", (90, 300, 630, 840)),
    HIB: ("hib", "Hibiscus", "Hibiscus_Infusion_Product_Poster.png", (190, 490, 720, 1020)),
    LATTE: ("latte", "Golden Latte", "Golden_Turmeric_Latte_Product_Display.png", (90, 300, 690, 900)),
    ROSE: ("rose", "Blue Rose", "BlueRoseInfusionAdvertisement.png", (70, 520, 580, 1030)),
    CLASSIC: ("classic", "Classic, unsweetened", "ChatGPTImageSep29_2026_01_07_38AM.png", (290, 200, 1086, 996)),
    KESAR: ("kesar", "Kesar Elaichi", "ChatGPTImageSep26_2026_04_27_41PM.png", (40, 220, 1030, 1210)),
}
BEST = [GE, BREATHE, KANJI, CHOCO]
RANGES = [  # key, name, line, colour, collection, handles
    ("brew", "Brew", "Herbal infusions", "#7B5CFF", "/collections/earth-infused", [GE, BREATHE, THROAT, HIB, LATTE, ROSE]),
    ("stir", "Stir", "Nutri-mixes", "#E8B800", "/collections/habit", [CHOCO, KESAR, CLASSIC]),
    ("pour", "Kanji", "Fermented, ready to drink", "#FF5A4E", KANJI_PAGE, [KANJI]),
]
NEEDS = [("Stiff mornings", GE), ("Easy breathing", BREATHE), ("Gut &amp; 4 pm", KANJI), ("Breakfast", CHOCO),
         ("Sore throat", THROAT), ("Night cup", LATTE), ("Skin &amp; calm", ROSE)]
PACKS = [("1", "₹80", ""), ("6", "₹360", "25% OFF"), ("12", "₹720", "25% OFF"), ("24", "₹1,440", "25% OFF"), ("72", "₹4,320", "25% OFF")]
OFFERS = [("/pages/hamper", "hamper", "Build a hamper", "Up to 20% off"),
          ("/pages/subscriptions", "subs", "Subscribe", "15% off, free shipping"),
          ("/pages/gifting", "gift", "Gifting", "Hampers and bulk orders")]


def crops():
    """Remake the menu pictures. Needs Pillow (Kalakaar/.tools/effects-studio/.venv)."""
    from PIL import Image
    for key, _, source, box in ITEMS.values():
        im = Image.open(os.path.join(SRC, source)).convert("RGB")
        if box is None:  # centre square
            side = min(im.size)
            box = ((im.width - side) // 2, (im.height - side) // 2, (im.width + side) // 2, (im.height + side) // 2)
        im.crop(box).resize((360, 360), Image.LANCZOS).save(os.path.join(OUT, f"habit-menu-{key}.jpg"), quality=84, optimize=True)
    print(f"cropped {len(ITEMS)} menu pictures")


def picture(handle):
    return f"{ASSET}habit-menu-{ITEMS[handle][0]}.jpg"


def money(handle):
    """(price html, uses a sample MRP)"""
    if handle == KANJI:
        return '<b>₹60</b><small>a bottle in packs</small>', False
    v = products()[handle]["variants"][0]
    price, mrp = v["price"], v.get("compare_at_price") or 0
    if mrp <= price:
        return f"<b>₹{price // 100:,}</b>", False
    return f'<b>₹{price // 100:,}</b><s>₹{mrp // 100:,}</s><em>{round((1 - price / mrp) * 100)}% OFF</em>', bool(v.get("demo_mrp"))


def act(handle):
    name = ITEMS[handle][1]
    if handle == KANJI:
        return f'<a class="hmn-add" href="/products/{KANJI}">Choose pack</a>'
    v = products()[handle]["variants"][0]
    if not v.get("available", True):
        return '<span class="hmn-add is-off">Sold out</span>'
    return f'<button type="button" class="hmn-add" data-hmn-add="{v["id"]}" aria-label="Add {esc(name)} to cart">Add</button>'


def card(handle, cls="hmn-card"):
    price, _ = money(handle)
    name = ITEMS[handle][1]
    return (f'<li class="{cls}"><a href="/products/{handle}"><img src="{picture(handle)}" alt="" width="360" height="360" loading="lazy">'
            f'<span><strong>{name}</strong><i>{esc(copy_for(handle)[1])}</i></span></a>'
            f'<p>{price}</p>{act(handle)}</li>')


def note(handles):
    return '<p class="hmn-note">Some MRPs are <span>sample</span></p>' if any(money(h)[1] for h in handles) else ""


def offers():
    return '<ul class="hmn-offers">' + "".join(
        f'<li><a href="{url}" class="is-{key}"><strong>{title}</strong><span>{line}</span></a></li>' for url, key, title, line in OFFERS) + "</ul>"


def packs():
    return '<ul class="hmn-packs">' + "".join(
        f'<li><a href="/products/{KANJI}"><b>{n}</b><span>{"bottle" if n == "1" else "bottles"}</span><strong>{price}</strong>'
        + (f"<em>{off}</em>" if off else "") + "</a></li>" for n, price, off in PACKS) + "</ul>"


def panel(key, title, url, link, inner, active=False):
    return (f'<section class="hmn-panel{" is-active" if active else ""}" data-habit-mega-panel="{key}">'
            f'<header class="hmn-head"><h2>{title}</h2><a href="{url}">{link} →</a></header>{inner}</section>')


def desktop():
    # links, not buttons: hover or focus previews the panel, a click opens that range's page
    tabs = ('<a href="/collections/bestseller" class="hmn-tab is-active" data-habit-mega-target="best" style="--c:#16151C">'
            '<strong>Bestsellers</strong><small>Start here</small></a>')
    tabs += "".join(f'<a href="{url}" class="hmn-tab" data-habit-mega-target="{key}" style="--c:{colour}">'
                    f'<strong>{name}</strong><small>{line}</small></a>' for key, name, line, colour, url, _ in RANGES)
    chips = "".join(f'<li><a href="/products/{h}">{label}</a></li>' for label, h in NEEDS)
    panels = panel("best", "Bestsellers", "/collections/bestseller", "See all",
                   f'<ul class="hmn-grid is-four">{"".join(card(h) for h in BEST)}</ul>{note(BEST)}', True)
    for key, name, line, _, url, handles in RANGES:
        if key == "pour":
            inner = (f'<div class="hmn-kanji"><a href="/products/{KANJI}"><img src="{picture(KANJI)}" alt="Kanji bottle" width="360" height="360" loading="lazy"></a>'
                     f'<div><p>{esc(copy_for(KANJI_ADD)[1])}. Pick how many bottles.</p>{packs()}</div></div>')
            panels += panel(key, "Kanji", url, "See Kanji", inner)
        else:
            panels += panel(key, line, url, "See all",
                            f'<ul class="hmn-grid is-{"six" if len(handles) > 4 else "four"}">{"".join(card(h) for h in handles)}</ul>{note(handles)}')
    return (f'<div class="habit-mega hmn-d" role="region" aria-label="Shop"><div class="hmn-cols">'
            f'<aside><div class="hmn-tabs">{tabs}</div><h3>Shop by need</h3><ul class="hmn-chips">{chips}</ul>'
            '<a class="hmn-all" href="/collections/all">Shop everything →</a></aside>'
            f'<div class="hmn-main">{panels}</div>'
            f'<aside class="hmn-side">{offers()}<a class="hmn-doc" href="{WHATSAPP}" target="_blank" rel="noopener">Not sure? Ask Dr. Aneet, free →</a></aside></div></div>')


# Phone: one screen, no scrolling, no products or pictures (owner, 2026-12-05).
SHOP = [("brew", "Brew", "6 herbal infusions", "Your calm cup", "/collections/earth-infused"),
        ("stir", "Stir", "3 nutri-mixes", "Your breakfast scoop", "/collections/habit"),
        ("pour", "Kanji", "Fresh, fermented", "Your 4 pm gut shot", KANJI_PAGE)]
QUICK = [("/", "Home"), ("/pages/recipes", "Recipes"), ("/pages/about-habit", "About us"), ("/pages/contact", "Contact")]
CARDS = ["private", "reserve", "club"]  # the membership card art, fanned on the Club banner


def club_lockup(tone="ivory"):
    """HABIT in its logo letters, then CLUB. tone: ivory on dark grounds, ink on light ones."""
    return f'<span class="hclub-lock is-{tone}"><img src="{ASSET}habit-wm-{tone}.svg" alt="HABIT" width="62" height="16"><b>Club</b></span>'


def club_banner():
    """HABIT Club first and premium: the logo wordmark, then CLUB, and the three cards."""
    fan = "".join(f'<img src="{ASSET}habit-card-{c}-s.jpg" alt="" width="180" height="288">' for c in CARDS)
    return ('<a href="/pages/club" class="hmn-club"><span class="hmn-club__text">'
            f'{club_lockup("ivory")}<small>Free to join · 10% off first order</small>'
            '<em>Get your card →</em></span>'
            f'<span class="hmn-club__fan" aria-hidden="true">{fan}</span></a>')
STEPS = [("3", "10%"), ("5", "15%"), ("7", "18%"), ("8+", "20%")]  # live hamper codes


def phone():
    shop = "".join(f'<a href="{url}" class="is-{key}"><strong>{name}</strong><span><b>{mood}</b><small>{line}</small></span><i aria-hidden="true">→</i></a>'
                   for key, name, line, mood, url in SHOP)
    steps = "".join(f"<span><b>{off} off</b><small>{n} items</small></span>" for n, off in STEPS)
    quick = "".join(f'<a href="{url}">{label}</a>' for url, label in QUICK)
    return (f'<div class="hmn-m">{club_banner()}'
            '<div class="hmn-title"><h3>All blends</h3><a href="/collections/all" class="hmn-shopall">Shop all →</a></div>'
            f'<div class="hmn-shop">{shop}</div>'
            '<div class="hmn-title is-save"><h3>Save more</h3></div>'
            '<a href="/pages/hamper" class="hmn-ham"><span class="hmn-ham__top"><strong>Build your own hamper</strong><i aria-hidden="true">→</i></span>'
            f'<span class="hmn-ham__meter" aria-label="More items in the box, bigger saving"><span class="hmn-ham__track"><i></i></span>{steps}</span></a>'
            '<div class="hmn-two"><a href="/pages/subscriptions" class="is-subs"><strong>Subscribe</strong><span><em>15% OFF</em> + free shipping</span></a>'
            '<a href="/pages/gifting" class="is-gift"><strong>Gifting</strong><span>Hampers and bulk orders</span></a></div>'
            f'<div class="hmn-quick">{quick}</div>'
            f'<a class="hmn-wa" href="{WHATSAPP}" target="_blank" rel="noopener">Ask Dr. Aneet on WhatsApp · free</a></div>')


def apply(html):
    start = html.find('<details class="habit-shop-menu"')
    drawer = html.find('<nav class="mnav"')
    if start < 0 or drawer < 0:
        return html
    head = html.find("</summary>", start) + len("</summary>")
    end = html.find("</details>", head)
    html = html[:head] + desktop() + html[end:]
    drawer = html.find('<nav class="mnav"')
    top = html.find("</button></div>", drawer) + len("</button></div>")
    # the drawer's own <nav> closes at the last </nav> before the header section ends
    close = html.find("</nav>", top)
    html = html[:top] + phone() + html[close:]
    html = html.replace("</head>", f'<link href="{ASSET}habit-menu.css" rel="stylesheet" type="text/css" media="all" />\n</head>', 1)
    return html.replace("</body>", f'<script src="{ASSET}habit-menu.js" defer></script>\n</body>', 1)
