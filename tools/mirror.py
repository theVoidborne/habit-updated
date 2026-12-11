"""Snapshot the live habitdaily.in (Shopify theme) into ../site as static files.

Every page from the live sitemap, plus its CSS, JS, images, videos and the
/products/<handle>.js data, is saved locally. Shopify analytics, pixels,
Razorpay and other third-party scripts are removed; the HABIT theme's own
CSS/JS stays. tools/serve.py fakes the Shopify cart endpoints.

Run from anywhere:  python3 tools/mirror.py
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, os.environ.get("OUT", "site"))
BASE = "https://habitdaily.in"
# Set PREVIEW_THEME_ID to copy an unpublished theme through Shopify's preview link.
PREVIEW = os.environ.get("PREVIEW_THEME_ID", "").strip()


def with_preview(url):
    """Pages render through the preview theme; images and product data are theme-independent."""
    if not PREVIEW or not url.startswith(BASE) or url.endswith(".js") and "/products/" in url:
        return url
    return url + ("&" if "?" in url else "?") + "preview_theme_id=" + PREVIEW
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"

assert SITE.startswith("/Users/pahulsingh/AI Workspace/"), SITE

EXTRA_PAGES = ["/collections/all", "/cart", "/search", "/policies/privacy-policy",
               "/policies/terms-of-service", "/policies/refund-policy", "/policies/shipping-policy",
               "/policies/contact-information"]

# Asset hosts we copy locally. Everything else is left as is (or stripped).
ASSET_RE = re.compile(
    r"""(?:https?:)?(?://|\\/\\/)(habitdaily\.in|cdn\.shopify\.com)((?:/|\\/)[^"'\s)<>,\\]*(?:\\/[^"'\s)<>,\\]*)*)"""
    r"""|(?<![\w/.])(/cdn/shop/[^"'\s)<>,]+)""")

DROP_SCRIPT_SRC = ("preloads.js", "shop-js", "shopifycloud", "storefront/web-components", "razorpay",
                   "googletagmanager", "web-pixels", "/wpm/", "standard-actions", "perf-kit", "load_feature",
                   "origin_trials", "shop_events_listener", "webmcp", "checkouts/internal")
DROP_INLINE = ("trekkie", "ShopifyAnalytics", "gtag(", "dataLayer", "razorpay", "Razorpay", "webPixelsManager",
               "monorail", "portableWallets", "customDocumentWrite", "shop-js", "webmcp", "accessToken",
               "Function.prototype.bind.bind", "performance.mark", "__st=", "shopify-features",
               "loader.init-shop-cart-sync", "\"customer\":null", "previewBarInjector", "BOOMR",
               "event_observer_reporter")

session_assets = set()


def get(url, binary=False, tries=8):
    import time
    for i in range(tries):
        try:
            req = urllib.request.Request(with_preview(url), headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            return data if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404 or i == tries - 1:
                raise
            if e.code == 429:
                time.sleep(15 * (i + 1))
                continue
        except Exception:  # noqa: BLE001
            if i == tries - 1:
                raise
        time.sleep(1.5 * (i + 1))


def local_path(host, path):
    """Map a remote asset URL to a root-relative local path (query dropped)."""
    path = path.replace("\\/", "/").split("?")[0].split("#")[0]
    path = urllib.parse.unquote(path)
    if host == "cdn.shopify.com":
        return "/_ext/cdn.shopify.com" + path
    return path


def wanted(host, path):
    p = path.replace("\\/", "/").split("?")[0]
    if host == "cdn.shopify.com":
        return p.startswith("/s/files/") or p.startswith("/videos/")
    return p.startswith("/cdn/shop/")


def rewrite(text):
    """Swap asset URLs for local ones and remember what to download."""
    def sub(m):
        if m.group(3):
            host, path = "habitdaily.in", m.group(3)
        else:
            host, path = m.group(1), m.group(2)
        if not wanted(host, path):
            return m.group(0)
        remote = "https://" + host + path.replace("\\/", "/")
        lp = local_path(host, path)
        session_assets.add((remote, lp))
        if "\\/" in m.group(0):
            return lp.replace("/", "\\/")
        return lp
    return ASSET_RE.sub(sub, text)


def clean_html(html):
    def script(m):
        tag, body = m.group(1), m.group(2)
        src = re.search(r'src="([^"]*)"', tag)
        if src:
            s = src.group(1)
            return "" if any(k in s for k in DROP_SCRIPT_SRC) or "habit-" not in s else m.group(0)
        if any(k in body for k in DROP_INLINE):
            return ""
        return m.group(0)
    html = re.sub(r"(<script\b[^>]*>)(.*?)</script>", script, html, flags=re.S | re.I)
    # Drop preconnect/preload/dns-prefetch hints and Shopify's own link tags.
    html = re.sub(r"<link\b[^>]*rel=\"(?:preconnect|dns-prefetch|preload|modulepreload|prefetch)\"[^>]*>", "", html)
    html = re.sub(r"<link\b[^>]*(?:shopifycloud|monorail|wpm)[^>]*>", "", html)
    html = re.sub(r"<meta\b[^>]*(?:shopify-|google-site-verification|http-equiv=\"origin-trial\")[^>]*>", "", html)
    html = re.sub(r"([?&])preview_theme_id=\d+&?", r"\1", html)
    html = re.sub(r"<div[^>]*id=\"preview-bar[^\"]*\".*?</div>", "", html, flags=re.S)
    html = html.replace("<head>", "<head>\n<meta name=\"robots\" content=\"noindex,nofollow\">", 1)
    # Absolute links to the live site become local.
    html = re.sub(r'(href|action)="https?://habitdaily\.in(/[^"]*)?"', lambda m: f'{m.group(1)}="{m.group(2) or "/"}"', html)
    return rewrite(html)


def page_file(path):
    path = path.split("?")[0].rstrip("/")
    return os.path.join(SITE, path.lstrip("/"), "index.html") if path else os.path.join(SITE, "index.html")


def save(rel_or_abs, data):
    p = rel_or_abs if rel_or_abs.startswith(SITE) else os.path.join(SITE, rel_or_abs.lstrip("/"))
    p = os.path.normpath(p)
    assert p.startswith(SITE), p
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb" if isinstance(data, bytes) else "w", **({} if isinstance(data, bytes) else {"encoding": "utf-8"})) as f:
        f.write(data)


RAW = os.path.join(ROOT, ".tmp", "raw-" + (PREVIEW or "live"))


def fetch_page(path):
    """Fetch a page once; the raw HTML is cached so reruns only clean again."""
    import time
    cache = os.path.join(RAW, (path.strip("/") or "index").replace("/", "__") + ".html")
    if os.path.exists(cache):
        html = open(cache, encoding="utf-8").read()
    else:
        time.sleep(1.2)
        try:
            html = get(BASE + path)
        except Exception as e:  # noqa: BLE001
            print("  page failed", path, e, flush=True)
            return None
        os.makedirs(RAW, exist_ok=True)
        open(cache, "w", encoding="utf-8").write(html)
        print("  page", path, flush=True)
    save(page_file(path), clean_html(html))
    return html


def css_assets(css, css_remote):
    """Localise url(...) references inside a stylesheet."""
    def sub(m):
        raw = m.group(2).strip()
        if raw.startswith("data:") or raw.startswith("#"):
            return m.group(0)
        absu = urllib.parse.urljoin(css_remote, raw.replace("\\/", "/"))
        u = urllib.parse.urlparse(absu)
        if u.netloc not in ("habitdaily.in", "cdn.shopify.com"):
            return m.group(0)
        lp = local_path(u.netloc, u.path)
        session_assets.add((absu, lp))
        return f"url({m.group(1)}{lp}{m.group(1)})"
    return re.sub(r"url\(\s*(['\"]?)([^)'\"]+)\1\s*\)", sub, css)


def main():
    with open(os.path.join(ROOT, ".tmp", "urls.txt")) as f:
        pages = [l.strip() for l in f if l.strip()]
    pages = sorted(set(pages + EXTRA_PAGES))
    print("pages:", len(pages), flush=True)
    with ThreadPoolExecutor(1) as ex:
        raws = dict(zip(pages, ex.map(fetch_page, pages)))

    # Product data used by quick-add, the cart drawer and search.
    handles = set()
    for html in raws.values():
        if html:
            handles |= set(re.findall(r"/products/([a-z0-9][a-z0-9-]*)", html))
            handles |= set(re.findall(r'"handle"\s*:\s*"([a-z0-9][a-z0-9-]*)"', html))
    products = []
    for h in sorted(handles):
        try:
            import time
            local = os.path.join(SITE, "products", h + ".js")
            cache = os.path.join(RAW, "product__" + h + ".js")
            if os.path.exists(cache):
                js = open(cache, encoding="utf-8").read()
            else:
                time.sleep(1.0)
                js = get(f"{BASE}/products/{h}.js")
                os.makedirs(RAW, exist_ok=True)
                open(cache, "w", encoding="utf-8").write(js)
            data = json.loads(js)
        except Exception:  # noqa: BLE001
            continue
        products.append(data)
        save(f"/products/{h}.js", rewrite(js))
        if f"/products/{h}" not in raws:
            fetch_page(f"/products/{h}")
    save("/_mirror/products.json", rewrite(json.dumps(products)))
    print("products:", len(products))

    # Download assets; CSS files can pull in more.
    done = set()
    while True:
        best = {}
        for remote, lp in sorted(session_assets):
            if lp in done or lp.endswith(".map"):
                continue
            q = urllib.parse.urlparse(remote).query
            score = ("width=" in q) + ("height=" in q) + ("crop=" in q)
            if lp not in best or score < best[lp][0]:
                best[lp] = (score, remote)
        todo = [(r, lp) for lp, (_, r) in best.items()]
        if not todo:
            break

        def dl(item):
            remote, lp = item
            local = os.path.join(SITE, lp.lstrip("/"))
            if os.path.exists(local) and os.path.getsize(local) > 0:
                data = open(local, "rb").read()
                return lp, data, remote
            try:
                data = get(remote, binary=True)
            except Exception as e:  # noqa: BLE001
                return lp, None, str(e)
            return lp, data, remote

        with ThreadPoolExecutor(2) as ex:
            for lp, data, info in ex.map(dl, todo):
                done.add(lp)
                if data is None:
                    print("  asset failed", lp, info, flush=True)
                    continue
                if lp.endswith(".css"):
                    data = css_assets(rewrite(data.decode("utf-8", "replace")), info).encode()
                elif lp.endswith(".js"):
                    data = rewrite(data.decode("utf-8", "replace")).encode()
                save(lp, data)
    print("assets:", len(done))


if __name__ == "__main__":
    sys.exit(main())
