"""Check that every local asset referenced by site/ exists.  python3 tools/check.py"""
import os
import re
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
REF = re.compile(r"(?<![\w/.:])(/(?:cdn/shop|_ext)/[^\"'\s)<>,\\?#]+)")

missing, pages = {}, 0
for d, _, files in os.walk(SITE):
    for f in files:
        if not f.endswith((".html", ".css", ".js")):
            continue
        pages += f.endswith(".html")
        path = os.path.join(d, f)
        text = open(path, encoding="utf-8", errors="ignore").read()
        for ref in REF.findall(text):
            if not os.path.exists(os.path.join(SITE, urllib.parse.unquote(ref).lstrip("/"))):
                missing.setdefault(ref, set()).add(os.path.relpath(path, SITE))
print(f"{pages} html pages scanned; missing local files: {len(missing)}")
for ref, where in list(missing.items())[:25]:
    print("  ", ref, "<-", ", ".join(sorted(where)[:2]))
