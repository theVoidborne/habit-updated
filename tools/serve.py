"""Serve the local habitdaily.in mirror (../site) with a fake Shopify cart.

    python3 tools/serve.py            # http://localhost:8830

Stubs: /cart.js, /cart/add.js, /cart/change.js, /cart/update.js, /cart/clear.js,
/search/suggest.json, /recommendations/products.json. Checkout is disabled.
The cart lives in memory and resets when the server restarts.
"""
import http.server
import json
import os
import re
import sys
import urllib.parse
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, os.environ.get("SITE_DIR", "site"))
PORT = int(os.environ.get("PORT", sys.argv[1] if len(sys.argv) > 1 else 8830))

try:
    with open(os.path.join(SITE, "_mirror", "products.json"), encoding="utf-8") as f:
        PRODUCTS = json.load(f)
except FileNotFoundError:
    PRODUCTS = []
RAW = os.path.join(ROOT, ".tmp", "raw-live")
UPLOAD_ORIGIN = "https://habitdaily.in"
# One-time token for /_mirror/bundle, printed at start-up; only the copy step knows it.
BUNDLE_TOKEN = os.environ.get("BUNDLE_TOKEN") or os.urandom(8).hex()
VARIANTS = {v["id"]: (p, v) for p in PRODUCTS for v in p.get("variants", [])}
# gift boxes that are not shop products yet (written by gifting_v2.py), so they can be added to the local cart
DEALS = {}  # stand-in variant id -> cart value needed before it can sit in the cart
CHECKOUT_DEALS = {990000000101, 990000000102, 990000000103}  # these may be bought in any number
for _stand_ins in ("hamper-products.json", "cart-deals-products.json", "upsell-products.json"):
  try:
    with open(os.path.join(ROOT, "src", "data", _stand_ins), encoding="utf-8") as f:
        for b in json.load(f):
            v = {"id": b["id"], "title": "Default Title", "price": b["price"], "featured_image": b["image"], "compare_at_price": b.get("compare")}
            if "need" in b:
                DEALS[b["id"]] = b
            VARIANTS[b["id"]] = ({"id": b["id"], "title": b["title"], "handle": b["url"].strip("/").split("/")[-1],
                                  "url": b["url"], "price": b["price"], "variants": [v]}, v)
  except FileNotFoundError:
    pass
try:
    with open(os.path.join(ROOT, "src", "data", "cart-coupons.json"), encoding="utf-8") as f:
        COUPONS = json.load(f)
except FileNotFoundError:
    COUPONS = {"money": [], "gifts": []}
CART = []  # list of dicts: {"variant_id", "quantity", "properties"}
CODES = []  # discount codes sent to /cart/update.js


def img(u):
    if not u:
        return None
    if isinstance(u, dict):
        u = u.get("src") or u.get("url")
    return u


PLAN_NAME = "Deliver every month, 15% off"


def line_key(line):
    """Like Shopify: two packs of the same product (different properties) are two separate lines."""
    key = f'{line["variant_id"]}:{"plan" if line.get("selling_plan") else "local"}'
    props = line.get("properties")
    if props:
        key += "-" + format(zlib.crc32(json.dumps(props, sort_keys=True).encode()), "x")
    return key


def cart_json():
    items = []
    for line in CART:
        p, v = VARIANTS[line["variant_id"]]
        price = v.get("price", p.get("price", 0))
        compare = v.get("compare_at_price") or price
        image = img(v.get("featured_image")) or img(p.get("featured_image"))
        q = line["quantity"]
        plan, list_price, allocation = line.get("selling_plan"), price, None
        if plan:
            compare = max(compare, price)
        if plan:  # stand-in for Shopify's subscription price; the Kanji monthly pack is already at it
            if p["handle"] != "kanji-monthly-subscription":
                price = round(price * 0.85)
            allocation = {"price": price, "compare_at_price": list_price, "selling_plan": {"id": plan, "name": PLAN_NAME}}
        items.append({
            "id": v["id"], "key": line_key(line), "variant_id": v["id"], "product_id": p["id"],
            "quantity": q, "title": p["title"] + ("" if v.get("title") == "Default Title" else f' - {v["title"]}'),
            "product_title": p["title"], "variant_title": None if v.get("title") == "Default Title" else v.get("title"),
            "price": price, "original_price": price, "final_price": price, "discounted_price": price,
            "line_price": price * q, "original_line_price": price * q, "final_line_price": price * q,
            "compare_at_price": compare, "total_discount": 0, "discounts": [],
            "image": image, "featured_image": {"url": image, "alt": p["title"]},
            "url": p.get("url") or f'/products/{p["handle"]}?variant={v["id"]}', "handle": p["handle"],
            "properties": line.get("properties") or {}, "selling_plan_allocation": allocation,
            "options_with_values": [], "requires_shipping": True, "vendor": p.get("vendor"),
            "product_type": p.get("type"), "sku": v.get("sku"),
        })
    original = sum(i["final_line_price"] for i in items)
    ladder_discounts(items)
    items = gate_deals(items)
    codes, off, applied = coupons(items)
    total = sum(i["final_line_price"] for i in items) - off
    return {"token": "local-mirror", "note": None, "attributes": {}, "items": items,
            "item_count": sum(i["quantity"] for i in items), "total_price": total,
            "original_total_price": original, "items_subtotal_price": total, "total_discount": original - total,
            "total_weight": 0, "currency": "INR", "requires_shipping": bool(items),
            "discount_codes": codes,
            "cart_level_discount_applications": applied}


def ladder_discounts(items):
    """Stand-in for a store-wide automatic discount: the more items in the whole cart, the bigger
    the saving. Deals and gift boxes neither count nor get it. A subscribed line counts, and gets
    whichever is bigger, its subscribe price or this discount, so subscribing never costs more.
    On the live shop this needs an automatic discount; today only the HABITHAMPER codes exist."""
    counted = [i for i in items if not 990000000000 <= i["variant_id"] < 1000000000000]
    n = sum(i["quantity"] for i in counted)
    tier, percent = next(((t, p) for t, p in ((8, 20), (7, 18), (5, 15), (3, 10)) if n >= t), (0, 0))
    if not percent:
        return
    for i in counted:
        plan = i["selling_plan_allocation"]
        if plan:
            best = round(plan["compare_at_price"] * i["quantity"] * (100 - percent) / 100)
            if best >= i["original_line_price"]:
                continue
            off = i["original_line_price"] - best
        else:
            off = round(i["original_line_price"] * percent / 100)
        i["final_line_price"] = i["line_price"] = i["original_line_price"] - off
        i["final_price"] = i["discounted_price"] = round(i["final_line_price"] / i["quantity"])
        i["total_discount"] = off
        i["line_level_discount_allocations"] = [{"amount": off, "discount_application": {"title": f"HABITHAMPER{tier}"}}]


def gate_deals(items):
    """A deal stays only while the rest of the cart is big enough, and its low price covers one of each."""
    value = sum(i["final_line_price"] for i in items if i["variant_id"] not in DEALS)
    keep, kept_lines, seen = [], [], set()
    for item, line in zip(items, list(CART)):
        vid = item["variant_id"]
        if vid in DEALS:
            rule = DEALS[vid]
            if value < rule["need"] or vid in seen or (rule.get("code") and rule["code"] not in CODES):
                continue
            if rule.get("kit") and not any((c.get("properties") or {}).get("_habit_kit") == rule["kit"] for c in CART):
                continue
            seen.add(vid)
            limit = rule.get("max", 1)
            if vid in CHECKOUT_DEALS:  # one at the deal price, any more at the normal price
                extra = max(0, item["quantity"] - limit)
                total = item["price"] * (item["quantity"] - extra) + item["compare_at_price"] * extra
                for k in ("line_price", "original_line_price", "final_line_price"):
                    item[k] = total
            elif item["quantity"] > limit:
                line["quantity"] = item["quantity"] = limit
                for k in ("line_price", "original_line_price", "final_line_price"):
                    item[k] = item["price"] * limit
        keep.append(item)
        kept_lines.append(line)
    CART[:] = kept_lines
    return keep


def coupons(items):
    """Which codes work on this cart, and the money a coupon takes off it."""
    value = sum(i["final_line_price"] for i in items if i["variant_id"] not in DEALS)
    codes, off, applied = [], 0, []
    for code in CODES:
        ok = code.upper().startswith("HABITHAMPER")
        if code in COUPONS["gifts"]:
            ok = any(i["variant_id"] in DEALS and DEALS[i["variant_id"]].get("code") == code for i in items)
        for c in COUPONS["money"]:
            if c["code"] == code and value >= c["need"]:
                ok, off = True, off + c["off"]
                applied.append({"title": code, "total_allocated_amount": c["off"]})
        spend = re.fullmatch(r"HABITPTS-(\d{1,5})", code)
        if spend:  # HABIT Points as money; on the live shop the loyalty app makes this discount
            worth = min(int(spend[1]) * COUPONS.get("pointValue", 0), max(value - off, 0))
            if worth:
                ok, off = True, off + worth
                applied.append({"title": code, "total_allocated_amount": worth})
        codes.append({"code": code, "applicable": ok})
    return codes, off, applied


def add(variant_id, quantity=1, properties=None, selling_plan=None):
    try:
        variant_id = int(variant_id)
    except (TypeError, ValueError):
        return None
    if variant_id not in VARIANTS:
        return None
    for line in CART:
        same = (line.get("properties") or {}) == (properties or {})
        if line["variant_id"] == variant_id and same and line.get("selling_plan") == (int(selling_plan) if selling_plan else None):
            line["quantity"] += int(quantity)
            return line
    line = {"variant_id": variant_id, "quantity": int(quantity), "properties": properties or {},
            "selling_plan": int(selling_plan) if selling_plan else None}
    CART.append(line)
    return line


def set_qty(index_or_id, quantity, by_line=False, plan=False):
    quantity = int(quantity)
    if by_line:
        i = int(index_or_id) - 1
    else:
        vid, _, kind = str(index_or_id).partition(":")
        found = [n for n, l in enumerate(CART) if l["variant_id"] == int(vid)]
        i = next((n for n in found if line_key(CART[n]) == str(index_or_id)),
                 next((n for n in found if kind and bool(CART[n].get("selling_plan")) == kind.startswith("plan")), found[0] if found else -1))
    if 0 <= i < len(CART):
        if plan is not False:  # the cart drawer's "subscribe" switch
            CART[i]["selling_plan"] = int(plan) if plan else None
        if quantity <= 0:
            CART.pop(i)
        else:
            CART[i]["quantity"] = quantity


def parse_body(handler):
    n = int(handler.headers.get("Content-Length") or 0)
    body = handler.rfile.read(n) if n else b""
    ctype = handler.headers.get("Content-Type") or ""
    if "json" in ctype:
        return json.loads(body or b"{}")
    if "multipart/form-data" in ctype:
        # FormData(form) posts: turn the parts into the same {name: [values]} shape.
        import email.parser
        msg = email.parser.BytesParser().parsebytes(b"Content-Type: " + ctype.encode() + b"\r\n\r\n" + body)
        flat = {}
        for part in msg.get_payload():
            name = part.get_param("name", header="content-disposition")
            if name:
                flat.setdefault(name, []).append(part.get_payload(decode=True).decode("utf-8"))
    else:
        flat = urllib.parse.parse_qs(body.decode("utf-8"), keep_blank_values=True)
    data = {k: v[0] for k, v in flat.items()}
    # items[0][id]=..&items[0][quantity]=..  and updates[123]=2
    items, updates = {}, {}
    for k, v in flat.items():
        if k.startswith("items["):
            idx, field = k[6:].split("][", 1)
            items.setdefault(idx, {})[field.rstrip("]")] = v[0]
        elif k.startswith("updates["):
            updates[k[8:-1]] = v[0]
    if items:
        data["items"] = [items[k] for k in sorted(items, key=int)]
    if updates:
        data["updates"] = updates
    return data


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=SITE, **kw)

    def log_message(self, fmt, *args):
        if "/cart" in self.path or "suggest" in self.path or getattr(self, "_err", False):
            sys.stderr.write("%s\n" % (fmt % args))

    def send_json(self, data, code=200):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        path, qs = u.path, urllib.parse.parse_qs(u.query)
        if path in ("/cart.js", "/cart.json"):
            return self.send_json(cart_json())
        if path.startswith("/cart/add"):
            add(qs.get("id", [0])[0], qs.get("quantity", [1])[0])
            return self.redirect("/cart")
        if path.startswith("/search/suggest"):
            q = (qs.get("q", [""])[0]).lower()
            hits = [p for p in PRODUCTS if q in (p["title"] + " " + " ".join(p.get("tags", []))).lower()][:6]
            prods = [{"title": p["title"], "handle": p["handle"], "url": f'/products/{p["handle"]}',
                      "image": img(p.get("featured_image")), "featured_image": {"url": img(p.get("featured_image"))},
                      "price": f'{p["price"] / 100:.2f}', "variants": p.get("variants", []),
                      "available": p.get("available", True)} for p in hits]
            return self.send_json({"resources": {"results": {"products": prods, "queries": [], "collections": [], "pages": [], "articles": []}}})
        if path.startswith("/recommendations/products"):
            pid = int(qs.get("product_id", [0])[0] or 0)
            return self.send_json({"products": [p for p in PRODUCTS if p["id"] != pid][:8]})
        if path.startswith("/checkout") or path.startswith("/account"):
            return self.notice("Checkout and accounts are switched off in this local copy of habitdaily.in.")
        if path.endswith(".mp4") and self.headers.get("Range"):
            return self.send_part()
        # Pretty URLs: /products/x?variant=1 -> /products/x/index.html. File lookup ignores the query,
        # and keeping it means the add-a-slash redirect does not lose it.
        return super().do_GET()

    def send_part(self):
        """Byte ranges for video: iPhone Safari will not play an mp4 without them."""
        name = self.translate_path(self.path)
        match = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", "").strip())
        if not match or not os.path.isfile(name) or match.groups() == ("", ""):
            return super().do_GET()
        size = os.path.getsize(name)
        first, last = match.groups()
        start = int(first) if first else max(size - int(last), 0)
        end = min(int(last), size - 1) if first and last else size - 1
        if start > end:
            return self.send_error(416)
        self.send_response(206)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        with open(name, "rb") as f:
            f.seek(start)
            left = end - start + 1
            while left:
                chunk = f.read(min(65536, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    break
                left -= len(chunk)

    def do_OPTIONS(self):
        # Lets the habitdaily.in tab in Chrome hand pages it fetched to /_mirror/upload.
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", UPLOAD_ORIGIN)
        self.send_header("Access-Control-Allow-Methods", "POST")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.end_headers()

    def upload(self):
        """Save a page Chrome fetched from habitdaily.in into the mirror's raw cache."""
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        name = qs.get("name", [""])[0]
        if self.headers.get("Origin") not in (UPLOAD_ORIGIN, f"http://localhost:{PORT}") or not re.fullmatch(r"[a-z0-9_-]+\.(html|js)", name):
            return self.send_error(403)
        n = int(self.headers.get("Content-Length") or 0)
        os.makedirs(RAW, exist_ok=True)
        with open(os.path.join(RAW, name), "wb") as f:
            f.write(self.rfile.read(n))
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", UPLOAD_ORIGIN)
        self.end_headers()

    def bundle(self):
        """A habitdaily.in tab posts {name: html} for many pages in one form field."""
        n = int(self.headers.get("Content-Length") or 0)
        form = urllib.parse.parse_qs(self.rfile.read(n).decode("utf-8"))
        sys.stderr.write(f"bundle from Origin={self.headers.get('Origin')}\n")
        if form.get("token", [""])[0] != BUNDLE_TOKEN:
            return self.send_error(403)
        files = json.loads(form.get("bundle", ["{}"])[0])
        os.makedirs(RAW, exist_ok=True)
        saved = []
        for name, body in files.items():
            if re.fullmatch(r"[a-z0-9_-]+\.(html|js)", name):
                with open(os.path.join(RAW, name), "w", encoding="utf-8") as f:
                    f.write(body)
                saved.append(name)
        return self.notice(f"Saved {len(saved)} pages into the local copy: " + ", ".join(saved))

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        # The copy-in endpoints write files: refuse them for anyone arriving by another host name (a share tunnel).
        if path.startswith("/_mirror") and self.headers.get("Host") not in (f"localhost:{PORT}", f"127.0.0.1:{PORT}"):
            return self.send_error(403)
        if path == "/_mirror/upload":
            return self.upload()
        if path == "/_mirror/bundle":
            return self.bundle()
        data = parse_body(self)
        js = path.endswith(".js") or "json" in (self.headers.get("Accept") or "")
        if path.startswith("/cart/add"):
            items = data.get("items") or [data]
            added = [add(i.get("id"), i.get("quantity", 1), i.get("properties"), i.get("selling_plan")) for i in items]
            if not any(added):
                return self.send_json({"status": 422, "message": "Unknown variant", "description": "Not in mirror"}, 422)
            cj = cart_json()
            if not js:
                return self.redirect("/cart")
            return self.send_json({"items": cj["items"]} if "items" in data else cj["items"][-1])
        if path.startswith("/cart/change"):
            if "line" in data:
                set_qty(data["line"], data.get("quantity", 0), by_line=True, plan=data.get("selling_plan", False))
            else:
                set_qty(data.get("id"), data.get("quantity", 0), plan=data.get("selling_plan", False))
            return self.send_json(cart_json()) if js else self.redirect("/cart")
        if path.startswith("/cart/update"):
            if "discount" in data:
                CODES[:] = [c for c in str(data["discount"]).split(",") if c]
            for k, v in (data.get("updates") or {}).items():
                set_qty(k, v)
            return self.send_json(cart_json()) if js else self.redirect("/cart")
        if path.startswith("/cart/clear"):
            CART.clear()
            CODES.clear()
            return self.send_json(cart_json())
        if path.startswith("/cart") or path.startswith("/checkout"):
            return self.notice("Checkout is switched off in this local copy of habitdaily.in.")
        if path.startswith("/contact") or path.startswith("/account"):
            return self.notice("Forms are switched off in this local copy. Nothing was sent.")
        self.send_error(404)

    def redirect(self, to):
        self.send_response(303)
        self.send_header("Location", to)
        self.end_headers()

    def notice(self, msg):
        body = f"<!doctype html><meta charset=utf-8><title>Local copy</title><body style='font:16px system-ui;padding:40px'><p>{msg}</p><p><a href='/'>Back to the site</a></p>".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print(f"HABIT live mirror on http://localhost:{PORT}  (bundle token {BUNDLE_TOKEN})", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
