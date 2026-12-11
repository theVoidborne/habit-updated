"""HABIT Club page v4: writes src/pages/pages/club/cv_*.html and a new layout.html.

    python3 tools/club_v2.py && python3 tools/build.py

Guests join on the page itself (name, email, code) and land on their own card, rewards and
referral. In this local build the sign-in is a stand-in: nothing is sent, and the details stay in
the browser. On Shopify it maps to customer accounts, with points from a loyalty app.
The live copy of the page layout is kept as layout.v1.html. Fees, points, rewards and several
perks are proposals and carry a SAMPLE tag.
"""
import json
import os

import points_rules
from club_blocks import TIERS, consult, floating, sample, tagged
from home_v2 import HELPERS, dock, icon, products, write_page
from menu_v2 import club_lockup
from pdp_v2 import ASSET, ROOT, local_img
from points_rules import RULES

CLUB = os.path.join(ROOT, "src", "pages", "pages", "club")

WELCOME = [("10%", "off your first order", False), (str(RULES["welcome"]), "welcome points", True), ("1", "birthday cup, on us", False)]
UNLOCK = {"reserve": f'{RULES["reserveAt"]} points, or ₹{RULES["reserveFee"]} a year', "private": "₹1,999 a year"}

FAQ = [
    ("Is the Club card free?", "Yes. There is no fee for the Club card."),
    ("How do I join?", "Enter your name and email, then the code we send you. Your card opens right here."),
    ("How do HABIT Points work?", "You collect 1 point for every ₹10. They land once your order is delivered, and you trade them for rewards. " + sample()),
    ("How do I reach Reserve?", f'Collect {RULES["reserveAt"]} points, or join straight away for ₹{RULES["reserveFee"]} a year. Spending points never takes you backwards.'),
    ("Do I have to subscribe?", "No. Subscribing adds 15% off and free shipping, and you can skip or cancel anytime."),
    ("Can I speak to Dr. Aneet without joining?", "Yes. A consultation on WhatsApp is free for everyone."),
]

STAR = '<svg viewBox="0 0 24 24" width="1em" height="1em" fill="currentColor" aria-hidden="true"><path d="M12 2l2.4 7.600L22 12l-7.600 2.400L12 22l-2.400-7.600L2 12l7.600-2.400z"/></svg>'
GIFT = icon('<path d="M4 10h16v10H4zM3 7h18v3H3zM12 7v13M12 7C9 7 7.500 5.800 8 4.500S11 3.500 12 7zm0 0c3 0 4.500-1.200 4-2.500S13 3.500 12 7z"/>')
TRUCK = icon('<path d="M3 6h11v10H3zM14 10h4l3 3v3h-7M7 19a1.500 1.500 0 1 0 0-3 1.500 1.500 0 0 0 0 3zM17 19a1.500 1.500 0 1 0 0-3 1.500 1.500 0 0 0 0 3z"/>')
TAG = icon('<path d="M3 12V4h8l10 10-8 8zM7.500 8.500h.010"/>')
CUP = icon('<path d="M5 9h12v6a5 5 0 0 1-5 5h-2a5 5 0 0 1-5-5zM17 11h1a2.500 2.500 0 0 1 0 5h-1M8 3v3M12 3v3"/>')


def art(key):
    return ASSET + next(t["art"] for t in TIERS if t["key"] == key)


def ladder():
    rows = "".join(
        f'<li class="hc-row"><img src="{ASSET}{t["art"]}" alt="HABIT {t["name"]} card" loading="lazy">'
        f'<details{" open" if t["key"] == "club" else ""}><summary><span><b>{t["name"]}</b><small>{tagged(t["tag"])}</small></span></summary>'
        f'<p>{t["line"]}</p><ul>{"".join(f"<li>{tagged(p)}</li>" for p in t["perks"])}</ul></details></li>'
        for t in TIERS)
    return f"""    <div class="hc-ladder">
      <h2>Three cards. <em>Start with the first.</em></h2>
      <ol>{rows}</ol>
    </div>"""


def guest():
    welcome = "".join(f'<li><b>{big}</b><span>{small}{" " + sample() if s else ""}</span></li>' for big, small, s in WELCOME)
    return f"""  <div class="hc-guest" data-guest>
    <div class="hc-join">
      <header><p class="hc-kicker hclub-kick">{club_lockup("ivory")}</p><h1>Your card is <em>one minute</em> away.</h1></header>
      <div class="hc-fan" aria-hidden="true">
        <img class="hc-fan__l" src="{art("private")}" alt="">
        <img class="hc-fan__r" src="{art("reserve")}" alt="">
        <figure><img src="{art("club")}" alt=""><figcaption data-name></figcaption></figure>
      </div>
      <form class="hc-form" data-join novalidate>
        <div data-step="1">
          <input name="name" type="text" maxlength="18" autocomplete="given-name" placeholder="First name" aria-label="First name" data-in-name>
          <input name="email" type="email" maxlength="80" autocomplete="email" inputmode="email" placeholder="Email" aria-label="Email" data-in-email>
          <button type="submit" class="hc-gold">Get my card</button>
          <p class="hc-fine">Free. No password: we email you a code.</p>
        </div>
        <div data-step="2" hidden>
          <p class="hc-sent">Enter the 6-digit code for <b data-sent></b></p>
          <input name="code" type="text" maxlength="6" inputmode="numeric" autocomplete="one-time-code" placeholder="••••••" aria-label="6-digit code" class="hc-code" data-in-code>
          <button type="submit" class="hc-gold">Open my card</button>
          <p class="hc-fine">Preview build: nothing is emailed, any 6 digits work. <button type="button" data-back>Change email</button></p>
        </div>
        <p class="hc-error" data-error role="alert" hidden></p>
      </form>
    </div>
    <ul class="hc-welcome">{welcome}</ul>
{ways()}
{ladder()}
  </div>"""


def ways():
    """How a guest will collect: shown before they join, so the card has a reason."""
    rows = [(TAG, "Every order", "1 point for every ₹10"), (CUP, "Log your daily cup", f'+{RULES["cup"]} a day, bonus at 7 and 15'),
            (STAR, "Take the daily four", f'+{RULES["four"]} when all four arrive'), (GIFT, "Bring a friend", f'+{RULES["friend"]} on their first order')]
    items = "".join(f"<li><i>{svg}</i><div><b>{what}</b><span>{how}</span></div></li>" for svg, what, how in rows)
    first = RULES["rewards"][0]
    return f"""    <div class="hc-ways">
      <h2>Collect points. <em>Get things back.</em> {sample()}</h2>
      <p>Your {RULES["welcome"]} welcome points put you halfway to {first["short"]}.</p>
      <ul>{items}</ul>
    </div>"""


def ticket(kind, title, note, action, icon_svg, flag=True, attrs=""):
    return (f'<article class="hc-ticket" {attrs}><div class="hc-ticket__top"><div><p class="hc-ticket__kind">{STAR} {kind}</p>'
            f'<h3>{title}{" " + sample() if flag else ""}</h3><p>{note}</p></div><span>{icon_svg}</span></div>'
            f'<div class="hc-ticket__foot">{action}</div></article>')


def cups():
    dots = "".join(
        f'<li data-dot="{n}"{" class=" + chr(34) + "is-bonus" + chr(34) if str(n) in RULES["cupBonus"] else ""}>'
        + (f'<small>+{RULES["cupBonus"][str(n)]}</small>' if str(n) in RULES["cupBonus"] else str(n)) + "</li>"
        for n in range(1, RULES["cups"] + 1))
    return f"""    <div class="hc-cups">
      <header><div><p class="hc-kicker">Dr. Aneet’s fifteen {sample()}</p><h2>Cup <span data-cups>0</span> of {RULES["cups"]}</h2></div><p data-waiting></p></header>
      <ol>{dots}</ol>
      <button type="button" class="hc-gold" data-cup>Log today’s cup</button>
      <p class="hc-fine">+{RULES["cup"]} points a cup. They land with your next delivery. Miss a day and your count stays.</p>
    </div>"""


def member(P):
    first = RULES["rewards"][0]
    mine = (ticket("Welcome reward", "10% off your first order", "Applied when you check out",
                   '<a class="hc-gold hc-gold--small" href="/collections/all">Use reward</a>', TAG, False)
            + ticket("Birthday", "A cup on us", f'Add your month: +{RULES["birthday"]} points now',
                     '<label>Birthday month <select data-birthday><option value="">Choose</option>'
                     + "".join(f"<option>{m}</option>" for m in ("January", "February", "March", "April", "May", "June", "July",
                                                                  "August", "September", "October", "November", "December"))
                     + "</select></label>", CUP, True))
    redeem = "".join(
        ticket("Reward", r["title"], f'{r["cost"]} points',
               f'<button type="button" class="hc-gold hc-gold--small" data-redeem="{r["id"]}"></button><u><u data-meter="{r["id"]}"></u></u>', svg)
        for r, svg in zip(RULES["rewards"], (TRUCK, TAG, GIFT)))
    four = "".join(
        f'<li data-four="{h}" data-id="{P[h]["variants"][0]["id"]}"><img src="{local_img(P[h]["featured_image"])}" alt="" loading="lazy"><span>{n}</span></li>'
        for h, n in HELPERS)
    sheet = "".join(
        f'<li data-sheet-card="{t["key"]}" class="{"is-mine" if t["key"] == "club" else "is-locked"}"><img src="{ASSET}{t["art"]}" alt="" loading="lazy">'
        f'<div><b>{t["name"]} card</b><small>'
        + ("<span data-last></span>" if t["key"] == "club" else UNLOCK[t["key"]] + ("" if t["key"] == "reserve" else " " + sample()))
        + "</small></div><em>Primary</em><i data-tick></i></li>"
        for t in TIERS)
    barcode = "".join(f'<i style="width:{w}px"></i>' for w in (3, 1, 2, 4, 1, 1, 3, 2, 1, 4, 2, 1, 3, 1, 2, 2, 4, 1, 3, 1, 1, 2, 3, 2, 1, 4, 1, 2))
    ring = 2 * 3.14159 * 92 * 0.75
    return f"""  <div class="hc-member" data-member hidden>
    <header class="hc-hello"><div><p class="hc-kicker hclub-kick">{club_lockup("ivory")}</p><h1>Hi, <span data-name></span></h1></div><button type="button" data-signout>Sign out</button></header>
    <div class="hc-wallet">
      <button type="button" class="hc-card" data-flip aria-label="Turn the card over">
        <span class="hc-card__in">
          <span class="hc-card__front"><img src="{art("club")}" alt="Your HABIT card" data-art><b data-name></b></span>
          <span class="hc-card__back"><small>HABIT <span data-tier></span> member</small><b data-name></b><span data-number></span><span class="hc-bars">{barcode}</span><small data-since></small></span>
        </span>
      </button>
      <div class="hc-balance">
        <div><b><span data-tier></span> card <span data-last></span></b><small>Tap the card to turn it</small></div>
        <div><b><span data-points></span> {STAR}</b><small>points to spend</small></div>
      </div>
      <div class="hc-two"><button type="button" class="hc-ghost" data-sheet-open>My cards</button><a class="hc-gold" href="/collections/all">Shop and earn</a></div>
    </div>

    <div class="hc-progress">
      <div class="hc-ring" data-ring>
        <svg viewBox="0 0 220 220" aria-hidden="true">
          <circle cx="110" cy="110" r="92" class="hc-ring__track" stroke-dasharray="{ring:.0f} 999"/>
          <circle cx="110" cy="110" r="92" class="hc-ring__fill" data-arc="{ring:.0f}"/>
        </svg>
        <div><small>Balance</small><b data-points></b><span>{STAR} points</span></div>
      </div>
      <p data-next></p>
    </div>

{cups()}

    <div class="hc-reserve" data-reserve>
      <img src="{art("reserve")}" alt="" loading="lazy">
      <div><h2 data-reserve-title>Reserve</h2><p data-reserve-text></p><u><u data-reserve-bar></u></u>
      <button type="button" data-reserve-join>Or join now · ₹{RULES["reserveFee"]} a year</button></div>
    </div>

    <div class="hc-rewards">
      <div class="hc-tabs" role="tablist">
        <button type="button" role="tab" aria-selected="true" data-rtab="mine">My rewards</button>
        <button type="button" role="tab" aria-selected="false" data-rtab="redeem">Redeem points</button>
      </div>
      <div data-rpanel="mine"><div data-won></div>{mine}</div>
      <div data-rpanel="redeem" hidden>{redeem}</div>
    </div>

    <div class="hc-more">
      <h2>Collect faster {sample()}</h2>
      <article class="hc-quest">
        <header><div><b>The daily four</b><span data-four-count></span></div><em>+{RULES["four"]}</em></header>
        <ul>{four}</ul>
        <button type="button" class="hc-gold hc-gold--small" data-four-add data-add-all="">Add the missing ones</button>
      </article>
      <ul class="hc-earnlist">
        <li><i>{TAG}</i><div><b>Sundays count double</b><span>On orders delivered on a Sunday</span></div><em>2×</em></li>
        <li><i>{GIFT}</i><div><b>Bring a friend</b><span>When their first order arrives</span></div><em>+{RULES["friend"]}</em></li>
        <li><i>{CUP}</i><div><b>Tell us how it went</b><span>Any honest word, after a delivery</span></div><em>+{RULES["word"]}</em></li>
      </ul>
    </div>

    <div class="hc-activity">
      <h2>Your points, line by line</h2>
      <ol data-log></ol>
    </div>

    <div class="hc-refer">
      <h2>Bring a friend in</h2>
      <p>₹200 for them on their first order. ₹200 and {RULES["friend"]} points for you when it arrives.</p>
      <code data-code></code>
      <button type="button" data-share>Share invite code</button>
    </div>

    <div class="hc-preview">
      <b>Preview tools · not part of the real page</b>
      <div><button type="button" data-demo="deliver">Deliver my basket</button><button type="button" data-demo="day">Next day</button></div>
    </div>
{ladder()}
    <dialog class="hc-sheet" data-sheet>
      <header><h2>My HABIT cards</h2><button type="button" data-sheet-close aria-label="Close">✕</button></header>
      <ol>{sheet}</ol>
    </dialog>
  </div>"""


def build():
    out = {}
    P = products()
    arts = json.dumps({t["key"]: ASSET + t["art"] for t in TIERS})
    out["cv_hero"] = f"""  <section class="hc" id="hv3-mint" data-club data-arts='{arts}'>
{guest()}
{member(P)}
  </section>"""
    out["cv_consult"] = consult()
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
    tabbar = dock(P).replace("data-tab-club>", 'data-tab-club class="is-here" aria-current="page">')
    out["cv_faq"] = f"""  <section class="hv2-sec hv2-faq"><header class="hv2-head"><h2>Good to know</h2></header>{faq}</section>
{floating()}
{tabbar}"""
    return out


ORDER = ["cv_hero", "cv_consult", "cv_faq"]


def main():
    write_page(CLUB, build(), ORDER, "club v4", styles=("habit-club.css",), scripts=("habit-club.js",))


if __name__ == "__main__":
    main()
