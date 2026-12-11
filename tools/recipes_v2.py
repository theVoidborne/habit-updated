"""Recipes, rebuilt phone-first: a pick for this time of day, a photo grid by moment, a recipe
sheet with a one-step-at-a-time cook mode, a recipe book that fills as you cook, and a basket that
turns chosen recipes into blends with the store's hamper discount.

    python3 tools/recipes_v2.py && python3 tools/build.py

The first three recipes are the live store's own text. The other six are drafts (SAMPLE) for
Dr. Aneet to approve. Discounting a recipe basket with the HABITHAMPER codes is a proposal.
Styles and script: habit-recipes.css, habit-recipes.js (class prefix hrc-).
Pictures are crops of live product images: habit-rcp-*.jpg (crops() remakes them with Pillow).
"""
import json
import os
import sys

from club_blocks import sample, wa
from home_v2 import products, write_page
from pdp_v2 import ASSET, ROOT

PAGE = os.path.join(ROOT, "src", "pages", "pages", "recipes")
OUT = os.path.join(ROOT, "src", "assets", "cdn", "shop", "t", "25", "assets")
SRC = os.path.join(ROOT, "site", "_ext", "cdn.shopify.com", "s", "files", "1", "0603", "3876", "5906", "files")

CHOCO, GE, HIB = "habit-choco-bliss-15-sachets", "golden-elixir-jar-50g", "hibiscus-infusion-25-sachets"
KESAR, CLASSIC = "habit-kesar-elaichi-15-sachets", "habit-classic-unsweetened-15-sachets"
ROSE, LATTE = "blue-rose-infusion-jar-20g", "golden-latte-jar-90g"
KANJI, BREATHE = "kanji-trial-pack", "breathe-well-infusion-jar-50g"

BLENDS = {CHOCO: ("Choco Bliss", "15 sachets"), GE: ("Golden Elixir", "25 sachets"), HIB: ("Hibiscus", "25 sachets"),
          KESAR: ("Kesar Elaichi", "15 sachets"), CLASSIC: ("Classic, unsweetened", "15 sachets"),
          ROSE: ("Blue Rose", "Jar · 20 g"), LATTE: ("Golden Latte", "Jar · 90 g"),
          KANJI: ("Kanji", "6 bottles"), BREATHE: ("Breathe Well", "Jar · 50 g")}

# picture name -> (live image, crop box)
CROPS = {
    "choco": ("ChocoBlissFlavorFatigueEndsHere.png", (200, 760, 820, 1536)),
    "elixir": ("GoldenElixirSeesawStillLife_5dc001ef-5b7b-4719-825e-6f73be5e680c.png", (742, 520, 1100, 968)),
    "hib": ("HibiscusInfusion_TwoIngredients.png", (500, 480, 880, 955)),
    "oats": ("ChatGPTImageSep26_2026_04_27_41PM.png", (40, 150, 1030, 1388)),
    "curd": ("ChatGPTImageSep29_2026_01_07_38AM.png", (0, 500, 384, 980)),
    "rose": ("BlueRoseInfusionAdvertisement.png", (490, 505, 850, 955)),
    "latte": ("Golden_Turmeric_Latte_Product_Display.png", (500, 420, 880, 895)),
    "kanji": ("SunlitKanjiBottlewithBeetrootGarnishes.png", (310, 170, 1086, 1140)),
    "breathe": ("Breathe_Well_Infusion_Still_Life.png", (520, 300, 1016, 920)),
}

# Ingredient: (amount, one, many) with amount None for "to taste". Step: (text, timer seconds or 0).
RECIPES = [
    {"id": "choco-bliss-banana-smoothie", "name": "Choco Bliss banana smoothie", "pic": "choco", "blend": CHOCO,
     "moments": ["breakfast", "4pm"], "time": "5 min", "serves": 1, "draft": False,
     "line": "A creamy breakfast, or the 4 pm one.",
     "need": [(1, "Choco Bliss sachet", "Choco Bliss sachets"), (1, "ripe banana", "ripe bananas"),
              (200, "ml chilled milk of your choice", "ml chilled milk of your choice"),
              (2, "tablespoon rolled oats, optional", "tablespoons rolled oats, optional"), (None, "Ice, optional", "")],
     "steps": [("Add everything to a blender.", 0), ("Blend until smooth and creamy, about 30 to 45 seconds.", 45),
               ("Taste, add a little milk if you like it thinner, and serve.", 0)],
     "tip": "Freeze banana slices ahead."},
    {"id": "golden-elixir-milk", "name": "Golden Elixir milk for slow evenings", "pic": "elixir", "blend": GE,
     "moments": ["evening"], "time": "5 min", "serves": 1, "draft": False, "line": "Warm milk, one sachet, lights low.",
     "need": [(1, "Golden Elixir sachet", "Golden Elixir sachets"), (150, "ml milk", "ml milk"),
              (60, "ml hot water", "ml hot water"), (None, "Honey, optional", "")],
     "steps": [("Steep the sachet in 60 ml hot water for 4 minutes.", 240), ("Warm the milk, keeping it below a boil.", 0),
               ("Remove the sachet, pour in the milk, stir and sweeten.", 0)],
     "tip": "Make it yours: foam it, or pour it over ice."},
    {"id": "hibiscus-orange-cold-brew", "name": "Hibiscus and orange cold brew", "pic": "hib", "blend": HIB,
     "moments": ["4pm", "guests"], "time": "5 min + chill", "serves": 2, "draft": False, "line": "Ruby red, made the night before.",
     "need": [(2, "Hibiscus sachet", "Hibiscus sachets"), (400, "ml cold water", "ml cold water"),
              (2, "orange slice", "orange slices"), (None, "Ice", ""), (None, "Honey, optional", "")],
     "steps": [("Put the sachets in a covered jug of cold water.", 0), ("Refrigerate for 6 to 8 hours.", 0),
               ("Remove the sachets, pour over ice, add orange slices and sweeten.", 0)],
     "tip": "Add a splash of sparkling water."},
    {"id": "kesar-elaichi-overnight-oats", "name": "Kesar Elaichi overnight oats", "pic": "oats", "blend": KESAR,
     "moments": ["breakfast"], "time": "5 min + overnight", "serves": 1, "draft": True, "line": "Breakfast that is ready before you are.",
     "need": [(1, "Kesar Elaichi sachet", "Kesar Elaichi sachets"), (4, "tablespoon rolled oats", "tablespoons rolled oats"),
              (150, "ml milk", "ml milk"), (1, "tablespoon curd, optional", "tablespoons curd, optional"), (None, "Fruit and nuts on top", "")],
     "steps": [("Stir the sachet, oats and milk together in a jar.", 0), ("Cover and refrigerate overnight.", 0),
               ("Stir, loosen with a splash of milk, and top.", 0)],
     "tip": "Make three jars at once."},
    {"id": "classic-fruit-lassi", "name": "Classic fruit lassi", "pic": "curd", "blend": CLASSIC,
     "moments": ["breakfast", "4pm"], "time": "4 min", "serves": 1, "draft": True, "line": "Seeds and almond, whirled into curd and fruit.",
     "need": [(1, "Classic sachet", "Classic sachets"), (150, "g curd", "g curd"), (100, "ml water", "ml water"),
              (1, "cup chopped seasonal fruit", "cups chopped seasonal fruit"), (None, "Honey, optional", "")],
     "steps": [("Add everything to a blender.", 0), ("Blend until smooth, about 30 seconds.", 30), ("Rest it for a minute, then pour and serve.", 60)],
     "tip": "Banana or mango works well."},
    {"id": "blue-rose-colour-change", "name": "Blue Rose colour-change cup", "pic": "rose", "blend": ROSE,
     "moments": ["guests"], "time": "6 min", "serves": 1, "draft": True, "line": "Violet, until the lemon goes in.",
     "need": [(1, "teaspoon Blue Rose", "teaspoons Blue Rose"), (200, "ml hot water", "ml hot water"),
              (1, "lemon wedge", "lemon wedges"), (None, "Honey, optional", "")],
     "steps": [("Steep the flowers in hot water for 4 minutes.", 240), ("Strain into a clear glass.", 0),
               ("Squeeze in the lemon at the table and watch the colour turn.", 0)],
     "tip": "Use clear glass, and do the squeeze in front of your guests."},
    {"id": "golden-latte-night-mug", "name": "Golden Latte night mug", "pic": "latte", "blend": LATTE,
     "moments": ["evening"], "time": "5 min", "serves": 1, "draft": True, "line": "Haldi doodh with a little ceremony.",
     "need": [(1, "teaspoon Golden Latte", "teaspoons Golden Latte"), (150, "ml warm milk", "ml warm milk"), (None, "Honey, optional", "")],
     "steps": [("Spoon the mix into your mug.", 0), ("Add a splash of warm milk and whisk to a smooth paste.", 0),
               ("Pour in the rest, froth if you like, and sit down with it.", 0)],
     "tip": "Whisking the paste first stops lumps."},
    {"id": "kanji-mint-glass", "name": "Kanji mint and lemon glass", "pic": "kanji", "blend": KANJI,
     "moments": ["4pm", "guests"], "time": "3 min", "serves": 1, "draft": True, "line": "Tangy, ruby, ready in minutes.",
     "need": [(1, "bottle of Kanji", "bottles of Kanji"), (6, "mint leaf", "mint leaves"), (1, "lemon wedge", "lemon wedges"), (None, "Ice, optional", "")],
     "steps": [("Press the mint lightly in the bottom of a tall glass.", 0), ("Shake the bottle, open it slowly and pour.", 0),
               ("Squeeze in the lemon, stir once and serve.", 0)],
     "tip": "A pinch of roasted jeera suits it."},
    {"id": "breathe-well-lemon-cup", "name": "Breathe Well lemon cup", "pic": "breathe", "blend": BREATHE,
     "moments": ["evening"], "time": "7 min", "serves": 1, "draft": True, "line": "Warm and peppery, with a bright edge.",
     "need": [(1, "teaspoon Breathe Well", "teaspoons Breathe Well"), (200, "ml hot water", "ml hot water"),
              (1, "lemon slice", "lemon slices"), (None, "Honey, optional", "")],
     "steps": [("Steep the blend in hot water for 5 minutes.", 300), ("Strain into your cup.", 0), ("Add the lemon, sweeten if you like.", 0)],
     "tip": "Warm the cup first."},
]
BY_ID = {r["id"]: r for r in RECIPES}
DAY = ["choco-bliss-banana-smoothie", "hibiscus-orange-cold-brew", "golden-elixir-milk"]
TIERS = [(3, 10), (5, 15), (7, 18), (8, 20)]


def pic(name):
    return f"{ASSET}habit-rcp-{name}.jpg"


def crops():
    """Remake the recipe pictures. Needs Pillow (Kalakaar/.tools/effects-studio/.venv)."""
    from PIL import Image
    for name, (source, box) in CROPS.items():
        im = Image.open(os.path.join(SRC, source)).convert("RGB").crop(box)
        im.resize((640, round(640 * im.height / im.width)), Image.LANCZOS).save(
            os.path.join(OUT, f"habit-rcp-{name}.jpg"), quality=84, optimize=True)
    print(f"cropped {len(CROPS)} recipe pictures")


def blends(P):
    out = {}
    for handle, (name, pack) in BLENDS.items():
        p = P[handle]
        v = p["variants"][0]
        mrp = v.get("compare_at_price") or 0
        out[handle] = {"id": v["id"], "name": name, "pack": pack, "price": v["price"], "mrp": mrp if mrp > v["price"] else 0,
                       "image": pic(next(r["pic"] for r in RECIPES if r["blend"] == handle))}
    return out


def card(r):
    name, _ = BLENDS[r["blend"]]
    return (f'<li class="hrc-card" data-card="{r["id"]}" data-moments="{" ".join(r["moments"])}">'
            f'<button type="button" class="hrc-card__open" data-open="{r["id"]}">'
            f'<span class="hrc-card__pic"><img src="{pic(r["pic"])}" alt="" loading="lazy"><i>{r["time"]}</i><em data-stamp hidden>Cooked ✓</em></span>'
            f'<b>{r["name"]}</b></button>'
            f'<small>{name}{" " + sample() if r["draft"] else ""}</small>'
            f'<button type="button" class="hrc-card__add" data-basket="{r["id"]}" aria-pressed="false">+ Add blend</button></li>')


def ladder():
    marks = "".join(f'<li data-need="{n}"><b>{p}% OFF</b><i>{n}</i></li>' for n, p in TIERS)
    return f'<div class="hrc-meter" data-meter><span aria-hidden="true"><u></u></span><ol aria-label="Discount by number of blends">{marks}</ol></div>'


def body(P):
    data = {"recipes": RECIPES, "blends": blends(P), "tiers": TIERS, "day": DAY, "asset": ASSET}
    chips = "".join(f'<button type="button" data-chip="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>'
                    for k, t in [("all", "All"), ("breakfast", "Breakfast"), ("4pm", "4 pm"), ("evening", "Evening"), ("guests", "Guests")])
    day = "".join(f'<img src="{pic(BY_ID[i]["pic"])}" alt="" loading="lazy">' for i in DAY)
    cards = "".join(card(r) for r in RECIPES)
    return f"""<div class="hrc" data-recipes>
<script type="application/json" data-hrc-data>{json.dumps(data, ensure_ascii=False)}</script>
<section class="hrc-now" data-now>
  <img data-now-pic src="{pic(RECIPES[0]["pic"])}" alt="">
  <div>
    <p class="hrc-kicker" data-now-when>Today’s cup</p>
    <h1 data-now-name>{RECIPES[0]["name"]}</h1>
    <p data-now-meta></p>
    <div class="hrc-now__acts"><button type="button" class="hrc-cta" data-now-cook>Make this</button><button type="button" class="hrc-ghost" data-shuffle>⟳ Surprise me</button></div>
  </div>
</section>

<section class="hrc-sec">
  <div class="hrc-chips" role="group" aria-label="Pick a moment">{chips}</div>
  <ul class="hrc-grid">{cards}</ul>
</section>

<section class="hrc-book">
  <div><h2>Your recipe book</h2><strong data-book-count>0 / {len(RECIPES)}</strong></div>
  <ol data-book></ol>
  <p data-book-say>Cook one and its stamp lands here.</p>
</section>

<section class="hrc-day">
  <div class="hrc-day__pics">{day}</div>
  <h2>A full day of cups</h2>
  <p>Smoothie at breakfast, ruby brew at four, golden milk at night.</p>
  <button type="button" class="hrc-cta" data-day>Add all three blends · 10% OFF</button>
</section>

<section class="hrc-basket" id="hrc-basket">
  <h2>Your blend basket</h2>
  <p class="hrc-basket__say" data-say aria-live="polite">Add a recipe’s blend and it lands here.</p>
  {ladder()}
  <p class="hrc-note">Hamper discount on recipe baskets {sample()}</p>
  <ul data-lines></ul>
  <button type="button" class="hrc-next" data-next hidden></button>
  <p class="hrc-total" data-total hidden><span>Total</span><b data-pay></b><s data-was></s></p>
  <button type="button" class="hrc-cta" data-buy>Pick a recipe above</button>
  <a class="hrc-sub" data-sub href="/pages/subscriptions" hidden>Or have them every month at 15% off →</a>
  <p class="hrc-msg" data-msg role="status"></p>
</section>

<section class="hrc-ask">
  <h2>Made your own version?</h2>
  <p>Send it to us on WhatsApp. We would love to cook it.</p>
  <a class="hrc-ghost" href="{wa("Here is my HABIT recipe:")}" target="_blank" rel="noopener">Share a recipe</a>
</section>

<div class="hrc-bar" data-bar hidden>
  <div class="hrc-bar__track"><u data-bar-fill></u></div>
  <p data-bar-say></p>
  <div><button type="button" data-peek><span data-bar-pics></span><span><b data-bar-pay></b><small data-bar-sub></small></span></button>
  <button type="button" class="hrc-cta" data-buy>Add to cart</button></div>
</div>

<dialog class="hrc-sheet" data-sheet aria-label="Recipe">
  <button type="button" class="hrc-sheet__x" data-close aria-label="Close recipe">✕</button>
  <div class="hrc-sheet__scroll" data-view></div>
  <div class="hrc-sheet__foot" data-foot></div>
</dialog>
</div>"""


def main():
    if "--crops" in sys.argv:
        return crops()
    write_page(PAGE, {"rc_main": body(products())}, ["rc_main"], "recipes v2",
               styles=("habit-recipes.css",), scripts=("habit-recipes.js",))


if __name__ == "__main__":
    main()
