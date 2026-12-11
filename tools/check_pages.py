"""List links in docs/ that miss the repo folder or point at nothing."""
import glob
import os
import re
from collections import Counter
from urllib.parse import unquote

from pages import BASE, OUT

bad = Counter()
for f in glob.glob(os.path.join(OUT, "**", "*.html"), recursive=True):
    with open(f, encoding="utf-8") as h:
        s = h.read()
    for m in re.finditer(r'(?:href|src|poster|action)="(/(?!/)[^"]*)"', s):
        u = unquote(m[1].split("?")[0].split("#")[0])
        if not u.startswith(BASE + "/"):
            bad["no prefix: " + u] += 1
            continue
        p = os.path.join(OUT, u[len(BASE) + 1:])
        if not (os.path.isfile(p) or os.path.isfile(os.path.join(p, "index.html"))):
            bad["missing: " + u] += 1
for k, v in bad.most_common(40):
    print(v, k)
print(len(bad), "problems")
