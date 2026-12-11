"""Split the mirrored pages into Shopify-shaped source files (run once).

site-live/<page>/index.html  ->  src/pages/<page>/layout.html   (page shell with <!-- @section name --> slots)
                                 src/pages/<page>/<name>.html    (one file per Shopify section)
                                 src/shared/<name>.html          (header/footer sections, identical on every page)

Each section file is one `shopify-section` wrapper from the live render, so it maps
1:1 to a .liquid section in the agency theme (see theme/sections/). tools/build.py
puts the pages back together into site/.
"""
import collections
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = os.path.join(ROOT, "site-live")
SRC = os.path.join(ROOT, "src")
OPEN_RE = re.compile(r'<div id="shopify-section-([^"]+)" class="shopify-section[^"]*"[^>]*>')
TAG_RE = re.compile(r"<(/?)div\b[^>]*?(/?)>", re.I)


def block_end(html, start):
    """Index just past the </div> that closes the <div> opened at `start`."""
    depth = 0
    for m in TAG_RE.finditer(html, start):
        if m.group(2):
            continue
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    raise ValueError("unbalanced div at %d" % start)


def section_name(sid):
    # template--16983221796946__habit_hero -> habit_hero ; sections--1698…__habit-header -> habit-header
    return sid.split("__", 1)[-1] if "__" in sid else sid


def split(html):
    parts, out, pos = [], [], 0
    for m in OPEN_RE.finditer(html):
        if m.start() < pos:
            continue  # nested inside a section we already took
        end = block_end(html, m.start())
        name = section_name(m.group(1))
        out.append(html[pos:m.start()])
        out.append(f"<!-- @section {name} -->")
        parts.append((name, m.group(1), html[m.start():end]))
        pos = end
    out.append(html[pos:])
    return "".join(out), parts


def main():
    pages = []
    for d, _, files in os.walk(LIVE):
        if "index.html" in files:
            rel = os.path.relpath(d, LIVE)
            pages.append("home" if rel == "." else rel)
    if os.path.isdir(SRC):
        shutil.rmtree(SRC)
    split_pages, seen = {}, collections.defaultdict(set)
    for page in sorted(pages):
        path = os.path.join(LIVE, "" if page == "home" else page, "index.html")
        layout, parts = split(open(path, encoding="utf-8").read())
        split_pages[page] = (layout, parts)
        for name, sid, body in parts:
            if sid.startswith("sections--"):
                seen[name].add(body)
    shared = {n for n, bodies in seen.items() if len(bodies) == 1}
    for page, (layout, parts) in split_pages.items():
        pdir = os.path.join(SRC, "pages", page)
        os.makedirs(pdir, exist_ok=True)
        for name, sid, body in parts:
            if name in shared:
                layout = layout.replace(f"<!-- @section {name} -->", f"<!-- @shared {name} -->")
                target = os.path.join(SRC, "shared", name + ".html")
            else:
                target = os.path.join(pdir, name + ".html")
            os.makedirs(os.path.dirname(target), exist_ok=True)
            open(target, "w", encoding="utf-8").write(body + "\n")
        open(os.path.join(pdir, "layout.html"), "w", encoding="utf-8").write(layout)
    print(f"{len(split_pages)} pages, shared sections: {', '.join(sorted(shared)) or 'none'}")
    varies = sorted(set(seen) - shared)
    if varies:
        print("header/footer sections that differ per page (kept per page):", ", ".join(varies))


if __name__ == "__main__":
    main()
