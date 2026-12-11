"""About us and Contact, rebuilt phone-first as the trust pages.

    python3 tools/about_v2.py && python3 tools/build.py

Facts come from the HABIT brand book, the "Story and Range" document and JAAP Enterprises'
registration papers in Earth Infused/. Booking only writes a WhatsApp message; nothing is sent
by the site. Time slots are proposals (SAMPLE). Styles and script: habit-about.css/js (hab-).
Replaces the theme's contact page, which carried placeholder addresses from the template.
"""
import json
import os

from club_blocks import WHATSAPP_SHOWN, sample, wa
from home_v2 import dock, products, write_page
from menu_v2 import club_lockup
from pdp_v2 import ASSET, ROOT, esc

ABOUT = os.path.join(ROOT, "src", "pages", "pages", "about-habit")
CONTACT = os.path.join(ROOT, "src", "pages", "pages", "contact")
EMAIL = "habitdaily.in@gmail.com"
PORTRAIT = ASSET + "habit-img-dr-aneet.jpg"

TIMELINE = [
    ("1992–97", "Medical training", "Studies classical homoeopathy (BHMS). Early work includes emergency medicine."),
    ("1998", "Her own practice", "Opens a holistic practice. Long-term lifestyle conditions fill the chair: asthma, migraine, blood pressure, diabetes, low mood."),
    ("The clinic years", "A pattern she couldn’t unsee", "More acidity, bloating and fatty liver. More diabetes. More restless children. And what people sipped all day."),
    ("The kitchen", "Grandmother’s remedies, made daily", "She goes back to turmeric, ginger, fennel and kanji, and makes them into food a busy day can hold."),
    ("October 2026", "One name on everything", "Earth Infused, HABIT and Thanda Club become one brand: Dr. Aneet’s HABIT."),
]

VIDEOS = [
    ("habit-about-turmeric", "Where our turmeric comes from", "Lakadong, Meghalaya · 0:36"),
    ("habit-about-latte", "Dr. Aneet on the golden latte", "World Arthritis Day · 1:26"),
]

DO = ["Name every ingredient", "Cook with things a grandmother would know", "Call food food, never medicine",
      "Answer your questions free on WhatsApp", "Let you skip, swap or stop a subscription"]
DONT = ["Add artificial colour or flavour", "Promise a cure", "Sell you a quick fix", "Hide who is behind the pack"]

# picture key, name, ingredients, allergens
LABELS = [
    ("ge", "Golden Elixir", "Lakadong turmeric|Ceylon cinnamon|Fennel|Lakadong ginger|Mint|Tamarind", ""),
    ("throat", "Sore Throat", "Lakadong ginger|Licorice (mulethi)|Tulsi|Mint|Ceylon cinnamon", ""),
    ("breathe", "Breathe Well", "Lakadong turmeric|Licorice|Black pepper|Ceylon cinnamon|Lakadong ginger|Nigella (kalonji)|Pure A2 desi ghee", ""),
    ("hib", "Hibiscus", "Hibiscus flowers|Ceylon cinnamon", ""),
    ("latte", "Golden Latte", "Lakadong turmeric|Chickpea flour|Khandsari|Desi ghee|Black pepper|Elaichi|Kesar|Cinnamon|Ginger|Saunf|Cloves", ""),
    ("rose", "Blue Rose", "Red rose|Butterfly pea flowers|Hibiscus flowers", ""),
    ("choco", "Choco Bliss", "Chickpea|Mishri|Soybean|Cocoa|Fennel|Almonds|Pumpkin seeds|Chia seeds|Flax seeds|Sunflower seeds|Peanuts|Black pepper", "Soy, almonds, peanuts"),
    ("kesar", "Kesar Elaichi", "Chickpea|Soybean|Mishri|Almonds|Pumpkin seeds|Sunflower seeds|Chia seeds|Flax seeds|Fennel seeds|Elaichi|Kesar|Black pepper", "Soy, almonds"),
    ("classic", "Classic", "Chickpea|Soybean|Almonds|Seeds|Fennel|Black pepper|Salt", "Soy, almonds"),
    ("kanji", "Kanji", "Beetroot|Carrots|Lakadong turmeric|Mustard seeds (rai)|Ginger|Hing|Salts|Black pepper", "Mustard"),
]

STILL = [
    ("New packs", "Some photos still show our older Earth Infused and Thanda Club labels. Same kitchen, new name."),
    ("Monthly delivery", "We are still setting up subscriptions for every blend."),
    ("Kanji everywhere", "It is fresh and fermented, so it can’t travel to every address yet. Check if we deliver to you."),
]

TOPICS = ["Gut and digestion", "Joints and stiffness", "Throat and breathing", "Sleep and stress",
          "Sugar and weight", "My child’s nutrition", "Help me pick a blend"]
TIMES = ["Morning", "Afternoon", "Evening"]

COMPANY = [("Legal name", "JAAP Enterprises Private Limited"), ("GSTIN", "09AAHCJ5776E1Z7")]  # owner: nothing else

POLICIES = [("shipping-policy", "Shipping"), ("refund-policy", "Refunds"), ("privacy-policy", "Privacy"), ("terms-of-service", "Terms")]


def section(name, kicker, title, inner, cls=""):
    head = f'<div class="hab-head"><p class="hab-kicker">{kicker}</p><h2>{title}</h2></div>' if title else ""
    return f'  <section class="hab hab-{name}{cls}" id="{name}">{head}{inner}</section>'


def hero():
    facts = "".join(f"<li><b>{big}</b><span>{small}</span></li>" for big, small in
                    [("29+", "years as a practising physician"), ("1998", "her own holistic practice"), ("0", "artificial colours or flavours")])
    return f"""  <section class="hab hab-hero">
    <figure><img src="{PORTRAIT}" alt="Dr. Aneet Kaur Sawhney, founder of HABIT" fetchpriority="high">
      <figcaption><span>Dr. Aneet</span><small>Dr. Aneet Kaur Sawhney · physician and founder</small></figcaption></figure>
    <div class="hab-hero__text">
      <p class="hab-kicker">About us</p>
      <h1>A doctor, a daughter, and one <em>daily</em> habit.</h1>
      <p>We make Indian kitchen remedies into food you can have every day, and we put our name on every pack.</p>
      <div class="hab-cta"><a class="hab-btn is-main" href="#book">Book a free consultation</a><a class="hab-btn" href="#contact">Contact us</a></div>
      <ul class="hab-facts">{facts}</ul>
    </div>
  </section>"""


def story():
    stops = "".join(f'<li><span>{when}</span><h3>{what}</h3><p>{line}</p></li>' for when, what, line in TIMELINE)
    people = ('<div class="hab-people">'
              f'<article><img src="{PORTRAIT}" alt="" loading="lazy"><h3>Dr. Aneet Kaur Sawhney</h3><p>Founder and CEO. Makes the blends and answers the health questions.</p></article>'
              '<article><i aria-hidden="true">J</i><h3>Japni Kaur Sawhney</h3><p>Co-founder, and her daughter. Looks after the brand, marketing and community.</p></article></div>')
    quote = ('<blockquote><p>“The beverages available in the market were loaded with added colours and flavours.”</p>'
             '<cite>Dr. Aneet, on why she started</cite></blockquote>')
    return section("story", "How we got here", "It started in a clinic, <em>not a boardroom.</em>", f'{quote}<ol class="hab-time">{stops}</ol>{people}')


def watch():
    cards = "".join(
        f'<figure><video src="{ASSET}{key}.mp4" poster="{ASSET}{key}.jpg" preload="none" playsinline controls></video>'
        f'<figcaption><b>{title}</b><span>{line}</span></figcaption></figure>' for key, title, line in VIDEOS)
    return section("watch", "See for yourself", "Hear it from <em>her.</em>", f'<div class="hab-reel">{cards}</div>')


def promise():
    do = "".join(f"<li>{x}</li>" for x in DO)
    dont = "".join(f"<li>{x}</li>" for x in DONT)
    return section("promise", "Our rules", "Nothing artificial. <em>Nothing to hide.</em>",
                   f'<div class="hab-rules"><div class="is-do"><h3>We will</h3><ul>{do}</ul></div><div class="is-dont"><h3>We won’t</h3><ul>{dont}</ul></div></div>')


def label():
    chips = "".join(
        f'<button type="button" class="hab-jar{" is-on" if i == 0 else ""}" data-label="{key}" aria-pressed="{"true" if i == 0 else "false"}">'
        f'<img src="{ASSET}habit-menu-{key}.jpg" alt="" width="360" height="360" loading="lazy"><span>{name}</span></button>'
        for i, (key, name, _, _) in enumerate(LABELS))
    sheets = ""
    for i, (key, name, items, allergens) in enumerate(LABELS):
        parts = items.split("|")
        sheets += (f'<div class="hab-sheet" data-sheet="{key}"{"" if i == 0 else " hidden"}>'
                   f'<p class="hab-sheet__head"><b>{name}</b><span>{len(parts)} ingredients</span></p>'
                   f'<ul>{"".join(f"<li>{p}</li>" for p in parts)}</ul>'
                   + (f'<p class="hab-sheet__warn">Allergens: {allergens}</p>' if allergens else "")
                   + "</div>")
    return section("label", "Read any label", "Tap a blend. <em>That’s the whole list.</em>", f'<div class="hab-jars">{chips}</div><div aria-live="polite">{sheets}</div>')


def still():
    rows = "".join(f"<li><h3>{t}</h3><p>{line}</p></li>" for t, line in STILL)
    return section("still", "Being straight with you", "What we are <em>still working on.</em>", f'<ul class="hab-still">{rows}</ul>')


def day():
    dots = "".join(f"<i></i>" for _ in range(15))
    return section("day", "The one thing we ask", "", (
        '<blockquote><p>“Don’t try it once. Have it every day for fifteen days, then tell me how you feel.”</p><cite>Dr. Aneet</cite></blockquote>'
        f'<div class="hab-dots" aria-hidden="true">{dots}</div>'
        '<a class="hab-btn is-sun" href="/collections/bestseller">Pick my fifteen-day cup</a><p class="hab-tag">#DailyHABIT</p>'))


def book():
    topics = "".join(f'<button type="button" data-pick="topic" aria-pressed="false">{t}</button>' for t in TOPICS)
    times = "".join(f'<button type="button" data-pick="time" aria-pressed="false">{t}</button>' for t in TIMES)
    start = wa("Hi Dr. Aneet, I would like to book a free consultation.")
    return section("book", "Free · on WhatsApp · no purchase needed", "Book a <em>free consultation.</em>", f"""
    <div class="hab-form" data-book data-number="{start.split("?")[0]}">
      <p class="hab-step"><i>1</i>What is it about?</p><div class="hab-chips">{topics}</div>
      <p class="hab-step"><i>2</i>Which day suits you?</p><div class="hab-chips is-days" data-days></div>
      <p class="hab-step"><i>3</i>What time of day? {sample()}</p><div class="hab-chips is-times">{times}</div>
      <label class="hab-step" for="hab-name"><i>4</i>Your first name <span>optional</span></label>
      <input id="hab-name" type="text" maxlength="30" autocomplete="given-name" placeholder="Type it here" data-name>
      <p class="hab-preview" data-preview>Hi Dr. Aneet, I would like to book a free consultation.</p>
      <a class="hab-btn is-wa" data-send href="{start}" target="_blank" rel="noopener">Open in WhatsApp</a>
      <p class="hab-fine">Nothing is sent until you press send in WhatsApp. We confirm the time there.</p>
    </div>
    <p class="hab-medical">Our blends are food, not medicine, and a chat with us does not replace your own doctor. In an emergency, call 112.</p>""")


def contact():
    links = "".join(f'<a href="/policies/{slug}">{name}</a>' for slug, name in POLICIES)
    hello = wa("Hi HABIT, I have a question.")
    return section("contact", "Real people, one tap away", "Talk to <em>us.</em>", f"""
    <div class="hab-ways">
      <a href="{hello}" target="_blank" rel="noopener" class="is-wa"><span><small>WhatsApp</small><b>{WHATSAPP_SHOWN}</b></span><i aria-hidden="true">→</i></a>
      <a href="mailto:{EMAIL}"><span><small>Email</small><b>{EMAIL}</b></span><i aria-hidden="true">→</i></a>
      <button type="button" data-copy="{WHATSAPP_SHOWN}"><span><small>Save our number</small><b data-copy-say>Copy it</b></span><i aria-hidden="true">⧉</i></button>
    </div>
    <p class="hab-links">{links}</p>""")


def company():
    rows = "".join(f"<div><dt>{k}</dt><dd>{esc(v)}</dd></div>" for k, v in COMPANY)
    return section("company", "Who you are buying from", "The company <em>behind the name.</em>", f'<dl class="hab-reg">{rows}</dl>')


def club():
    cards = "".join(f'<img src="{ASSET}habit-card-{c}-s.jpg" alt="" width="180" height="288" loading="lazy">' for c in ("private", "reserve", "club"))
    return section("join", "", "", f"""<a class="hab-club" href="/pages/club"><span class="hab-fan" aria-hidden="true">{cards}</span>
      {club_lockup("ivory")}<strong>Come back every day. We’ll make it worth it.</strong><em>Get your free card →</em></a>""")


def main():
    P = products()
    about = [hero(), story(), watch(), promise(), label(), still(), day(), book(), contact(), company(), club()]
    write_page(ABOUT, {"ab_main": "\n".join(about) + "\n" + dock(P)}, ["ab_main"], "about v2",
               styles=("habit-about.css",), scripts=("habit-about.js",))
    top = ('  <section class="hab hab-top"><p class="hab-kicker">Contact us</p><h1>Ask us <em>anything.</em></h1>'
           '<p>A question about a blend, an order or your health. Start wherever is easiest.</p></section>')
    talk = [top, contact(), book(), company()]
    write_page(CONTACT, {"ct_main": "\n".join(talk) + "\n" + dock(P)}, ["ct_main"], "contact v2",
               styles=("habit-about.css",), scripts=("habit-about.js",))


if __name__ == "__main__":
    main()
