"""Cart deals, reward milestones and the tags build.py adds to every page.

Prices and thresholds here are PROPOSALS for the owner to approve. On the live shop the
taster needs a real product, and the Kanji price and free jar need a Shopify automatic
discount; the local fake cart (serve.py) enforces the same rules from the file written here.

Struck prices are real ones: Kanji is 80 rupees for one bottle (60 in a pack of 6), the
Blue Rose jar is 359, and three sachets cost about 45 at today's 25-sachet pack prices.
"""
import json
import os

import points_rules

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET = "/cdn/shop/t/25/assets/"
FREE_AT = 36100  # owner, 2026-12-06: free shipping above Rs 361
TIERS = [[3, 10], [5, 15], [7, 18], [8, 20]]
# stand-in variant ids (not shop products yet): 990000000000 up to a million million
DEALS = [  # sold only inside the cart; thresholds from the owner's examples, 2026-12-10
    {"id": 990000000102, "key": "kanji", "need": 49900, "price": 6000, "was": 8000,
     "title": "Kanji, 1 bottle", "line": "The six-pack price, on a single bottle",
     "short": "₹60 Kanji", "img": ASSET + "habit-menu-kanji.jpg", "url": "/products/thanda-club-kanji-210ml"},
    {"id": 990000000101, "key": "taster", "need": 80000, "price": 100, "was": 4500,
     "title": "Trial pack, 3 teas", "line": "One sachet each: Golden Elixir, Hibiscus, Blue Rose",
     "short": "₹1 trial", "img": ASSET + "habit-rcp-elixir.jpg", "url": "/pages/kits/colour-cups/"},
    {"id": 990000000103, "key": "jar", "need": 100000, "price": 0, "was": 35900,
     "title": "Blue Rose jar, 20 g", "line": "Our thank-you on a bigger cart",
     "short": "Free jar", "img": ASSET + "habit-menu-rose.jpg", "url": "/products/blue-rose-infusion-jar-20g"},
]

# One coupon per order (codes proposed in the pricing strategy; none exists on the live shop yet).
# "off" takes money off the cart; "gift" adds a free line.
COUPONS = [
    {"code": "FIRSTHABIT", "title": "Free tea taster, 12 bags", "note": "First prepaid order", "need": 89900,
     "gift": {"id": 990000000104, "title": "Brew Taster, 12 tea bags", "was": 19900,
              "img": ASSET + "habit-rcp-hib.jpg", "url": "/pages/kits/colour-cups/"}},
    {"code": "FRIEND100", "title": "\u20b9100 off your first order", "note": "A friend sent you", "need": 89900, "off": 10000},
    {"code": "WINTERTHROAT", "title": "2 extra sachets with the Winter Throat Kit", "note": "December to February",
     "need": 0, "kit": "winter-throat",
     "gift": {"id": 990000000105, "title": "Winter extra, 2 sachets", "was": 3000,
              "img": ASSET + "habit-rcp-breathe.jpg", "url": "/pages/kits/winter-throat/"}},
]

# the points reward that arrives as a product: a free line, unlocked with HABIT Points in the side cart
POINTS_GIFT = {"id": 990000000106, "code": "HABITPOINTSGE", "cost": 400, "was": 36900,
               "title": "Golden Elixir pouch, with points", "img": ASSET + "habit-menu-ge.jpg",
               "url": "/products/golden-elixir-jar-50g"}

# pages where the floating bar stays away: a product or a gift box has its own buy bar, and the cart is the cart
def has_floatbar(page):
    return not (page.startswith("products") or page.startswith("cart") or page.startswith("pages/gifting/"))


def free_shipping(html):
    """Older sections were written with the 999 figure: say and compute the current one."""
    rupees = f"\u20b9{FREE_AT // 100:,}"
    for old in ('data-threshold="99900"', 'data-free="99900"', '"free_ship": 99900', '"freeAt": 99900'):
        html = html.replace(old, old.replace("99900", str(FREE_AT)))
    for old in ("Free shipping over \u20b9999", "every order over \u20b9999", "cart reaches \u20b9999",
                "Free delivery over \u20b9999", "<td>Over \u20b9999</td>"):
        html = html.replace(old, old.replace("\u20b9999", rupees))
    return html


# points work like money, so what they paid still counts towards free delivery
SHIP_VALUE = ("window.HABIT_CART.shipValue=function(c){return c.total_price+(c.cart_level_discount_applications||[])"
              ".reduce(function(s,a){return s+(/^HABITPTS-/.test(a.title)?a.total_allocated_amount:0)},0)};")


def mix():
    """"Complete your mix" in the cart: the same products and one-liners as the add-on pop-up, at shop price."""
    import upsell  # imported here: upsell imports this file
    rows = []
    for handle, (_, name, pack, line, picture) in upsell.POOL.items():
        v = upsell.products()[handle]["variants"][0]
        mrp = max(v.get("compare_at_price") or 0, v["price"])
        rows.append({"id": v["id"], "name": name, "line": line, "price": v["price"], "mrp": mrp,
                     "off": round((1 - v["price"] / mrp) * 100), "img": upsell.menu_v2.picture(picture),
                     "kind": "kanji" if "kanji" in handle else handle.split("-")[0]})
    return rows


def tags(page, html):
    cfg = json.dumps({"freeAt": FREE_AT, "tiers": TIERS, "deals": DEALS, "coupons": COUPONS, "pointsGift": POINTS_GIFT, "mix": mix()}, ensure_ascii=False)
    names = ["habit-cartbar.css", "habit-cartplus.css", "habit-cartplus.js", "habit-clubcart.css"]
    rules = points_rules.script()  # always the current rules, even on pages generated earlier
    if "habit-points.js" not in html:
        names += ["habit-points.css", "habit-points.js"]
    names += ["habit-clubcart.js", "habit-cartlite.css", "habit-cartlite.js"]  # cartlite rearranges the rest
    names += ["habit-emptycart.css", "habit-emptycart.js"]  # the empty cart's shop window; needs cartlite's Club promo
    if has_floatbar(page):
        names += ["habit-floatbar.css", "habit-floatbar.js", "habit-floatbar-wide.css", "habit-floatbar-wide.js"]
    out = [f"<script>window.HABIT_CART={cfg};{SHIP_VALUE}</script>", rules]
    for n in names:
        out.append(f'<link href="{ASSET}{n}" rel="stylesheet" type="text/css" />' if n.endswith(".css")
                   else f'<script src="{ASSET}{n}" defer></script>')
    return "\n".join(out) + "\n"


def write_stand_ins():
    rows = [{"id": d["id"], "title": d["title"], "price": d["price"], "compare": d["was"],
             "image": d["img"], "url": d["url"], "need": d["need"]} for d in DEALS]
    rows += [{"id": c["gift"]["id"], "title": c["gift"]["title"], "price": 0, "compare": c["gift"]["was"], "image": c["gift"]["img"],
              "url": c["gift"]["url"], "need": c["need"], "code": c["code"], "kit": c.get("kit")} for c in COUPONS if "gift" in c]
    g = POINTS_GIFT
    rows.append({"id": g["id"], "title": g["title"], "price": 0, "compare": g["was"], "image": g["img"],
                 "url": g["url"], "need": 0, "code": g["code"]})
    money = [{k: c[k] for k in ("code", "off", "need")} for c in COUPONS if "off" in c]
    with open(os.path.join(ROOT, "src", "data", "cart-coupons.json"), "w", encoding="utf-8") as f:
        json.dump({"money": money, "gifts": [c["code"] for c in COUPONS if "gift" in c] + [g["code"]],
                   "pointValue": points_rules.RULES["pointValue"]}, f)
    path = os.path.join(ROOT, "src", "data", "cart-deals-products.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    write_stand_ins()
    print("wrote src/data/cart-deals-products.json")
