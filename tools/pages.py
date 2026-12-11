"""Make docs/, the version GitHub Pages shows, from the built site/ folder.

    python3 tools/build.py && python3 tools/pages.py

GitHub Pages serves the repo under /habit-updated/ and has no server, so this
adds that folder to every site address and swaps tools/serve.py for pages_shim.js.
"""
import hashlib
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
OUT = os.path.join(ROOT, "docs")
BASE = os.environ.get("PAGES_BASE", "/habit-updated")

TOP = r"(?:cdn|_ext|pages|products|collections|cart|checkout|search|policies|blogs|buy|account|recommendations)(?![\w-])"
QUOTED = re.compile(r"""(["'`]|&quot;)/(?=%s)""" % TOP)
ESCAPED = re.compile(r'"\\/(?=%s)' % TOP)
SRCSET = re.compile(r"""([,\s(])/(?=(?:cdn|_ext)/)""")
HOME = re.compile(r'((?:href|action)=")/(?=["#?])')


def rebase(text, kind):
    text = QUOTED.sub(lambda m: m.group(1) + BASE + "/", text)
    if kind in ("html", "css"):
        text = SRCSET.sub(lambda m: m.group(1) + BASE + "/", text)
    if kind == "html":
        text = ESCAPED.sub(lambda _: '"' + BASE.replace("/", "\\/") + "\\/", text)
        text = HOME.sub(lambda m: m.group(1) + BASE + "/", text)
    return text


NOTICE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>HABIT preview</title></head>
<body style="font:17px/1.5 system-ui;background:#F4EFE6;color:#1b1b1b;padding:48px 24px;max-width:520px;margin:auto">
<p>%s</p><p><a href="__BASE__/" style="color:inherit">Back to the site</a></p></body></html>
""".replace("__BASE__", BASE)


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return f.read()


def write(text, *parts):
    path = os.path.join(*parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


OURS = re.compile(r'((?:href|src)="%s/(cdn/[^"?]*?/habit-[\w-]+\.(?:css|js)))"' % re.escape(BASE))


def stamp(html):
    """Put each file's fingerprint on its address, so browsers fetch it again as soon as it changes."""
    def mark(m):
        path = os.path.join(OUT, m.group(2))
        if not os.path.exists(path):
            return m.group(0)
        with open(path, "rb") as f:
            return f'{m.group(1)}?v={hashlib.md5(f.read()).hexdigest()[:8]}"'
    return OURS.sub(mark, html)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(SITE, OUT, ignore=shutil.ignore_patterns("_mirror", ".DS_Store"))

    stand_ins = []
    for name in ("hamper-products.json", "cart-deals-products.json", "upsell-products.json"):
        path = os.path.join(ROOT, "src", "data", name)
        if os.path.exists(path):
            stand_ins += json.loads(read(path))
    data = json.dumps({"products": json.loads(read(SITE, "_mirror", "products.json")), "standIns": stand_ins,
                       "coupons": json.loads(read(ROOT, "src", "data", "cart-coupons.json"))}, ensure_ascii=False)
    shim = read(ROOT, "tools", "pages_shim.js").replace('"__BASE__"', json.dumps(BASE)).replace("__DATA__", rebase(data, "js"))
    write(shim, OUT, "cdn", "pages-shim.js")

    count = 0
    for folder, _, files in os.walk(OUT):
        for name in files:
            kind = name.rsplit(".", 1)[-1]
            path = os.path.join(folder, name)
            if kind not in ("html", "css", "js") or name == "pages-shim.js":
                continue
            text = rebase(read(path), kind)
            if kind == "html":
                text = text.replace("<head>", f'<head>\n<script src="{BASE}/cdn/pages-shim.js"></script>', 1)
                count += 1
            write(text, path)

    # after every file has its final content
    for folder, _, files in os.walk(OUT):
        for name in files:
            if name.endswith(".html"):
                path = os.path.join(folder, name)
                write(stamp(read(path)), path)

    write(NOTICE % "Checkout is switched off in this preview. Nothing was ordered.", OUT, "checkout", "index.html")
    write(NOTICE % "This page is not part of the preview.", OUT, "404.html")
    write("", OUT, ".nojekyll")
    print(f"docs/ ready: {count} pages under {BASE}/")


if __name__ == "__main__":
    main()
