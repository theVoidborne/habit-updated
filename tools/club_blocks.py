"""Blocks shared by the home page and the Club page: membership cards, the name-your-card
widget, the Dr. Aneet consultation and the WhatsApp links. Anything not confirmed is tagged SAMPLE.
"""
from urllib.parse import quote

from menu_v2 import club_lockup
from pdp_v2 import ASSET

WHATSAPP = "919910258919"
WHATSAPP_SHOWN = "+91 99102 58919"

# Tier names, order and card art follow the owner's Club, Reserve, Private choice. Fees and rates are proposals.
TIERS = [
    {"key": "club", "name": "Club", "art": "habit-card-club.jpg", "fee": 0, "rate": 3,
     "tag": "Free to join", "line": "Your first card. No fee, ever.",
     "perks": ["10% off your first order", "1 point for every ₹10|sample", "15% off and free shipping when you subscribe",
               "₹200 for you and ₹200 for a friend", "Dr. Aneet’s weekly note", "A birthday cup"]},
    {"key": "reserve", "name": "Reserve", "art": "habit-card-reserve.jpg", "fee": 499, "rate": 6,
     "tag": "500 points, or ₹499 a year", "line": "For the ones who show up daily.",
     "perks": ["Everything in Club", "1.5× points on every order|sample", "New blends 48 hours early",
               "Monthly group session with Dr. Aneet|sample", "Your year in habits, every December"]},
    {"key": "private", "name": "Private", "art": "habit-card-private.jpg", "fee": 1999, "rate": 10,
     "tag": "₹1,999 a year|sample", "line": "Closest to Dr. Aneet.",
     "perks": ["Everything in Reserve", "2× points on every order|sample", "One-to-one time with Dr. Aneet, booked around her hours|sample",
               "First taste of anything new", "Your name on a handwritten note|sample"]},
]


def sample():
    return '<span class="pdp2-sample hv2-sample">sample</span>'


def tagged(text):
    """'text|sample' becomes text followed by the SAMPLE tag."""
    body, _, flag = text.partition("|")
    return body + (" " + sample() if flag else "")


def wa(message):
    return f"https://wa.me/{WHATSAPP}?text={quote(message)}"


WA_ICON = ('<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" '
           'stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 20.5l1.4-4.2a8.4 8.4 0 1 1 3 3z"/>'
           '<path d="M8.8 8.4c-.4 2.9 3.8 7.2 6.8 6.8l.7-1.5-2.1-1-1 .9c-1.2-.4-2.4-1.6-2.9-2.9l.9-1-1-2.1z"/></svg>')


def mint(ident="hv3-mint", more=True):
    """Name your card: the shopper sees their own name on it before being asked for anything."""
    deck = "".join(
        f'<button type="button" class="hv3-card hv3-card--{t["key"]}" data-card="{t["key"]}" aria-label="Preview the {t["name"]} card">'
        f'<img src="{ASSET}{t["art"]}" alt="HABIT {t["name"]} card" loading="lazy">'
        f'<span class="hv3-card__tier">{t["name"]}</span><span class="hv3-card__name" data-mint-name></span></button>'
        for t in TIERS)
    more_link = '<a class="hv3-mint__more" href="/pages/club">See all three cards and what they unlock →</a>' if more else ""
    return f"""  <section class="hv3-mint" id="{ident}" data-mint data-wa="{WHATSAPP}">
    <header class="hv2-head"><p class="hv2-kicker hclub-kick">{club_lockup("ivory")}<span>Free to join</span></p><h2>Your card is waiting. <em>Put your name on it.</em></h2></header>
    <div class="hv3-deck" data-deck data-front="club">{deck}</div>
    <p class="hv3-mint__peek" data-mint-peek aria-live="polite">Tap a card to look closer.</p>
    <div class="hv3-mint__form">
      <label for="{ident}-name">Your first name</label>
      <input id="{ident}-name" type="text" maxlength="14" autocomplete="given-name" placeholder="Type it here" data-mint-input>
      <div class="hv3-progress" aria-hidden="true"><i data-mint-bar></i></div>
      <ol class="hv3-steps"><li class="is-done">Card picked</li><li data-step="2">Name on it</li><li data-step="3">Open it</li></ol>
      <a class="hv2-btn hv3-claim" data-mint-claim href="/pages/club/">Get my free card <span aria-hidden="true">&nbsp;→</span></a>
      <p class="hv3-mint__fine">Takes a minute. No fee, no password.</p>
    </div>
    <ul class="hv3-unlock"><li><b>10%</b><span>off your first order</span></li><li><b>₹200</b><span>for you and a friend</span></li><li><b>1</b><span>birthday cup, on us</span></li></ul>
    {more_link}
  </section>"""


TOPICS = ["Digestion", "Throat and voice", "Stiff joints", "Sleep", "Breathing", "Daily energy"]


def consult(ident="hv3-consult"):
    chips = "".join(f'<button type="button" data-topic="{t}" aria-pressed="false">{t}</button>' for t in TOPICS)
    return f"""  <section class="hv3-consult" id="{ident}" data-consult data-wa="{WHATSAPP}">
    <figure><span aria-hidden="true">Dr. Aneet</span><img src="{ASSET}habit-img-dr-aneet.jpg" alt="Dr. Aneet" loading="lazy" onerror="this.remove()">
      <figcaption><b>Dr. Aneet</b>Physician · 29 years</figcaption></figure>
    <div class="hv3-consult__body">
      <p class="hv2-kicker">Free consultation</p>
      <h2>Not sure what to drink? <em>Ask the doctor.</em></h2>
      <p class="hv3-consult__lead">Message us on WhatsApp and talk to Dr. Aneet about your routine. No fee, no order needed.</p>
      <p class="hv3-consult__q">What would you like help with?</p>
      <div class="hv3-topics">{chips}</div>
      <a class="hv2-btn hv3-wa" data-consult-link href="{wa("Hi Dr. Aneet, I would like a free consultation.")}" target="_blank" rel="noopener">{WA_ICON} Chat on WhatsApp</a>
      <p class="hv3-consult__num">{WHATSAPP_SHOWN} · your message is written for you</p>
      <blockquote>“I don’t want you to try this once. Have it every day for fifteen days, then tell me how you feel.”</blockquote>
    </div>
  </section>"""


def floating():
    return (f'  <a class="hv3-float" data-float href="{wa("Hi Dr. Aneet, I would like a free consultation.")}" target="_blank" rel="noopener">'
            f'<img src="{ASSET}habit-img-dr-aneet.jpg" alt="" onerror="this.remove()"><span><b>Ask Dr. Aneet</b>Free on WhatsApp</span></a>')
