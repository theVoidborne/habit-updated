"""Ready-made hampers shown elsewhere: the ready kits on every product page, the gift boxes on the home page.

Names, prices and contents come from kits_v2.KITS and gifting_v2.HAMPERS, so each card matches the page it opens.

    python3 tools/hamper_band.py     writes the home section
    python3 tools/pdp_v2.py          writes the product page sections (calls pdp_section)

Styles: habit-hamperband.css (class prefix hhb-).
"""
import os

from gifting_v2 import HAMPERS, count_words, rate_price
from home_v2 import products, rupees
from kits_v2 import KITS, catalogue, sums
from pdp_v2 import ASSET, ROOT, esc, sample

HOME = os.path.join(ROOT, "src", "pages", "home", "hv2_hampers.html")
CSS = f'<link href="{ASSET}habit-hamperband.css" rel="stylesheet" type="text/css" />'


def _has(h, title):
    return any(i["name"].lower().startswith(title.lower()) for i in h["items"])


def _media(h):
    """The box photo, or the things inside it side by side when there is no photo of the box yet."""
    if h.get("trio"):
        return ('<span class="hhb-media is-trio">'
                + "".join(f'<img src="{i["img"]}" alt="{esc(i["name"])}" loading="lazy">' for i in h["items"])
                + "</span>")
    return f'<span class="hhb-media"><img src="{h["cover"]}" alt="{esc(h["name"])}" loading="lazy"></span>'


def _card(C, h, badge="", feature=False):
    now, was, off, tagged = rate_price(C, h)
    inside = " · ".join(i["name"] for i in h["items"])
    return (f'<a class="hhb-card{" is-feature" if feature else ""}" href="/pages/gifting/{h["slug"]}/">'
            f'{_media(h)}<i class="hhb-tag">{esc(badge or h["tag"])}</i>'
            f'<span class="hhb-body"><small>{count_words(h)}</small><b>{h["name"]}</b>'
            f'<span class="hhb-inside">{esc(inside)}</span>'
            f'<span class="hhb-foot"><span class="hhb-price"><strong>{rupees(now)}</strong>'
            + (f"<s>{rupees(was)}</s><em>{off}% off</em>" if off else "")
            + (sample() if tagged else "")
            + '</span><span class="hhb-go">View <span aria-hidden="true">→</span></span></span></span></a>')


def _kit_card(C, k, title):
    """One ready-made kit; the whole card opens its kit page."""
    full, now, off = sums(C, k)
    names = [C[i]["name"] for i in k["items"]]
    pics = "".join(f'<img src="{C[i]["img"]}" alt="" loading="lazy">' for i in k["items"][:3])
    badge = f"With {title}" if _in_kit(C, k, title) else k["flag"]
    return (f'<a class="hhb-card" href="/pages/kits/{k["slug"]}/">'
            f'<span class="hhb-media is-trio">{pics}</span><i class="hhb-tag">{esc(badge)}</i>'
            f'<span class="hhb-body"><b>{k["name"]}</b><span class="hhb-inside">{esc(" · ".join(names))}</span>'
            f'<span class="hhb-foot"><span class="hhb-price"><strong>{rupees(now)}</strong>'
            + (f"<s>{rupees(full)}</s><em>{off}% off</em>" if off else "")
            + '</span><span class="hhb-go">View <span aria-hidden="true">→</span></span></span></span></a>')


def _in_kit(C, k, title):
    t = title.lower()
    return any(t.startswith(C[i]["name"].lower()) or C[i]["name"].lower().startswith(t) for i in k["items"])


def pdp_section(title, style=""):
    """Three ready-made kits for a product page, the ones that contain this product first."""
    C = catalogue()
    picks = sorted(KITS, key=lambda k: not _in_kit(C, k, title))[:3]
    cards = "".join(_kit_card(C, k, title) for k in picks)
    return f'''<section class="pdp2-sec hhb-pdp" id="pdp2-routine" {style}>
  {CSS}
  <div class="pdp2-sec__head"><div><span class="mono">Ready-made kits</span><h2>Get it in a hamper.</h2></div></div>
  <div class="hhb-rail">{cards}</div>
  <a class="hhb-all" href="/pages/hamper/#hbx-start">See all hampers →</a>
</section>'''


def home_section():
    C = products()
    by = {h["slug"]: h for h in HAMPERS}
    first = _card(C, by["artisanal-wellness-box"], "Signature box", feature=True)
    rest = "".join(_card(C, by[s]) for s in ("keepsake-pair", "christmas-crunch", "winter-table", "kanji-party-crate"))
    return f'''<div id="shopify-section-hv2-hv2_hampers" class="shopify-section hv2">
  {CSS}
  <section class="hhb-home" aria-labelledby="hhbTitle">
    <div class="hhb-wrap">
      <header class="hhb-head">
        <div><p>The hamper edit</p><h2 id="hhbTitle">Ready to gift. <em>Hard to give away.</em></h2></div>
        <a href="/pages/gifting/">All hampers →</a>
      </header>
      <div class="hhb-grid">{first}<div class="hhb-rail">{rest}</div></div>
    </div>
  </section>
</div>
'''


def main():
    with open(HOME, "w", encoding="utf-8") as f:
        f.write(home_section())
    print("wrote", os.path.relpath(HOME, ROOT))


if __name__ == "__main__":
    main()
