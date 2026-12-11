"""Little pictures of each ingredient, shown in a bowl beside its layer of the cup (pdp_v2_blocks.stack).

Most come from the shop's own ingredient icons (habit-img-ing-icons-*.png). The ones the shop has
no icon for are drawn here as flat SVGs in the same style. Some icons are cut off at the bottom, so
every picture sits in a bowl that hides its lower edge.
"""
ASSET = "/cdn/shop/t/25/assets/"
VB = "0 0 80 60"


def _svg(body):
    return f'<svg viewBox="{VB}" aria-hidden="true">{body}</svg>'


def _dots(points, r, fill, shine):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/><circle cx="{x - r * .3:.1f}" cy="{y - r * .35:.1f}" r="{r * .28:.1f}" fill="{shine}"/>' for x, y in points)


HEAP = [(12, 54), (24, 55), (36, 56), (48, 55), (60, 56), (70, 54), (18, 45), (30, 46), (42, 46), (54, 46), (64, 45), (25, 36), (36, 37), (47, 37), (57, 36), (32, 28), (42, 28), (50, 28), (40, 19)]


def _seeds(fill, shine):
    return _svg(_dots(HEAP, 6.4, fill, shine))


def _powder(light, dark):
    return _svg(f'<path d="M4 60C14 50 22 28 34 20c7-5 14-1 19 7 7 11 14 25 23 33z" fill="{light}"/>'
                f'<path d="M44 20c6 1 8 6 11 11 6 10 13 22 21 29H52c2-14-1-29-8-40z" fill="{dark}" opacity=".5"/>'
                f'<g fill="{dark}"><circle cx="26" cy="44" r="1.6"/><circle cx="36" cy="32" r="1.5"/><circle cx="33" cy="52" r="1.6"/><circle cx="43" cy="44" r="1.4"/><circle cx="18" cy="54" r="1.5"/></g>')


def _crystals(light, mid, dark):
    return _svg(f'<path d="M30 14l13-6 12 9-4 18-17 3-9-12z" fill="{light}"/><path d="M43 8l12 9-4 18-6-14z" fill="{mid}"/>'
                f'<path d="M6 44l12-13 14 4 4 25H8z" fill="{mid}"/><path d="M18 31l14 4 4 25-11-12z" fill="{dark}" opacity=".75"/>'
                f'<path d="M34 42l13-9 13 8 2 19H36z" fill="{light}"/><path d="M47 33l13 8 2 19-12-13z" fill="{dark}" opacity=".6"/>'
                f'<path d="M58 40l9-6 8 9-1 17H62z" fill="{mid}"/>')


DRAWN = {
    "beetroot": _svg('<path d="M40 24C34 14 26 8 20 6c3 9 10 15 17 20M41 24c2-11 8-18 15-21 0 9-5 17-13 22" fill="#4C8A4F"/>'
                     '<path d="M40 26V10" stroke="#9E1B3F" stroke-width="3" stroke-linecap="round"/>'
                     '<path d="M40 22c16-4 28 7 26 21-2 13-14 20-26 22-12-2-24-9-26-22-2-14 10-25 26-21z" fill="#9E1B3F"/>'
                     '<path d="M20 40c1-8 7-13 14-13" stroke="#D0567A" stroke-width="3.5" fill="none" stroke-linecap="round"/>'),
    "carrot": _svg('<g fill="#4C8A4F"><path d="M55 22c-2-9 1-15 5-19 3 7 1 13-3 19z"/><path d="M57 23c4-8 10-11 17-11-3 7-8 11-15 12z"/><path d="M52 22c-6-6-7-12-5-18 6 4 8 10 7 18z"/></g>'
                   '<path d="M62 24c6 6 4 12-2 17L24 62c-6 4-16 4-18 0 0-6 8-13 12-17l28-22c6-5 11-4 16 1z" fill="#EE7A2B"/>'
                   '<path d="M44 33l6 6M32 42l6 6M22 51l5 5" stroke="#C85A14" stroke-width="2.4" stroke-linecap="round"/>'),
    "rose": _svg('<path d="M10 58c-6-16 2-28 16-30 10 8 10 22 4 34z" fill="#C73563"/><path d="M70 58c6-16-2-28-16-30-10 8-10 22-4 34z" fill="#C73563"/>'
                 '<path d="M40 62c-16-8-20-24-12-38 9-6 17-6 24 0 8 14 4 30-12 38z" fill="#E0577F"/>'
                 '<path d="M30 28c6 4 14 4 20 0M40 34v20" stroke="#F3A3BC" stroke-width="2.4" fill="none" stroke-linecap="round"/>'),
    "licorice": _svg('<g stroke-linecap="round"><path d="M8 54L58 16" stroke="#7A4B28" stroke-width="11"/><path d="M24 58L72 28" stroke="#936038" stroke-width="11"/><path d="M14 34l46 24" stroke="#A8733F" stroke-width="10"/></g>'
                     '<circle cx="58" cy="16" r="4.4" fill="#EBC56B"/><circle cx="72" cy="28" r="4.4" fill="#EBC56B"/><circle cx="14" cy="34" r="4" fill="#EBC56B"/>'),
    "nigella": _seeds("#25232B", "#77748A"),
    "mustard": _seeds("#D5A021", "#F8DE8C"),
    "ghee": _svg('<path d="M6 62c-2-12 8-18 14-22 8-6 8-20 21-22 13-1 15 14 22 20 8 6 14 12 11 24z" fill="#F4C64C"/>'
                 '<path d="M22 46c8-4 10-18 18-20" stroke="#FFF0B8" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M56 42c4 4 8 8 10 14" stroke="#D99E1E" stroke-width="3" fill="none" stroke-linecap="round"/>'),
    "besan": _powder("#E9C46A", "#C4943A"),
    "hing": _powder("#CDAE74", "#957441"),
    "khandsari": _powder("#C98E4D", "#8F5B27"),
    "pink salt": _crystals("#F7C9CF", "#EDA3AE", "#CF7685"),
    "black salt": _crystals("#B7A3BC", "#86708F", "#584562"),
    "sea salt": _crystals("#F4FAFD", "#C7E0EC", "#94BCD0"),
    "salt": _crystals("#FFFFFF", "#E4DED6", "#BDB5AA"),
}
ICONS = {
    "turmeric": "lakadong-turmeric", "ginger": "lakadong-ginger", "cinnamon": "ceylon-cinnamon", "fennel": "fennel-seeds",
    "saunf": "fennel-seeds", "mint": "mint", "tamarind": "tamarind", "pepper": "black-pepper", "butterfly": "butterfly-pea-flowers",
    "hibiscus": "hibiscus-flowers", "cocoa": "cocoa", "chickpea": "chickpea", "almond": "almonds", "pumpkin": "pumpkin-seeds",
    "peanut": "peanuts", "mishri": "mishri", "kesar": "kesar", "elaichi": "elaichi", "tulsi": "tulsi",
}


def pictures(name, most=2):
    """Pictures for one ingredient line, in the order the words appear. 'Salt' alone never matches inside 'pink salt'."""
    n = name.lower()
    hits, taken = [], []
    for key in sorted([*ICONS, *DRAWN], key=len, reverse=True):
        at = n.find(key)
        if at < 0 or any(a <= at < b for a, b in taken):
            continue
        taken.append((at, at + len(key)))
        pic = DRAWN.get(key) or f'<img src="{ASSET}habit-img-ing-icons-{ICONS[key]}.png" alt="" decoding="async">'
        hits.append((at, pic))
    return [pic for _, pic in sorted(hits)][:most]
