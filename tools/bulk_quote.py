"""The bulk-gifting section with its quote form, shared by the gifting page and the business quote page.

Four fields (name and phone required; email and message optional). Submitting writes the details
into a WhatsApp message to HABIT and opens it; the visitor presses send there. Nothing is stored
or sent by the page itself. Styles and script: habit-quote.css, habit-quote.js (class prefix hbq-).
"""
from club_blocks import WHATSAPP, wa
from pdp_v2 import ASSET

DOORS = [
    ("Teams & clients", "HR, admin, procurement", "habit-gift-box-open.jpg"),
    ("Weddings", "Invites, welcome, favours", "habit-gift-keepsake.jpg"),
    ("Events", "Speakers, delegates, returns", "habit-gift-xmas-mix.jpg"),
]

# the WhatsApp mark, filled so it reads at button size
WA_MARK = ('<svg class="hbq-wa" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="currentColor">'
           '<path d="M12.04 2a9.9 9.9 0 0 0-8.5 14.98L2.1 22l5.14-1.35A9.9 9.9 0 1 0 12.04 2zm0 1.8a8.1 8.1 0 1 1-4.13 15.07l-.3-.18-3.05.8.82-2.97-.2-.31A8.1 8.1 0 0 1 12.04 3.8z"/>'
           '<path d="M8.9 7.3c-.2-.44-.4-.45-.6-.46h-.5c-.18 0-.46.07-.7.33-.24.27-.92.9-.92 2.19s.94 2.54 1.07 2.71c.13.18 1.82 2.9 4.5 3.95 2.22.88 2.68.7 3.16.66.48-.04 1.56-.64 1.78-1.25.22-.62.22-1.15.15-1.26-.06-.11-.24-.18-.5-.31-.27-.13-1.57-.77-1.81-.86-.24-.09-.42-.13-.6.13-.18.27-.68.86-.84 1.04-.15.18-.31.2-.57.07-.27-.13-1.12-.41-2.13-1.32-.79-.7-1.32-1.57-1.47-1.84-.16-.26-.02-.4.11-.54.12-.12.27-.31.4-.47.13-.15.18-.26.27-.44.09-.18.04-.33-.02-.46-.07-.13-.58-1.45-.8-1.97z"/></svg>')

NUMBER = f"+{WHATSAPP[:2]} {WHATSAPP[2:7]} {WHATSAPP[7:]}"


def quote_section(key, anchor="hbq-quote", form_only=False, more=True):
    """key keeps the field ids unique per page. form_only drops the headline pictures for the foot of a page."""
    doors = "".join(
        f'<button type="button" class="hbq-door" data-door="{name.replace("&", "and")}" aria-pressed="false">'
        f'<img src="{ASSET}{img}" alt="" loading="lazy"><span><b>{name.replace("&", "&amp;")}</b><small>{line}</small></span><i aria-hidden="true">✓</i></button>'
        for name, line, img in DOORS)

    def field(name, label, extra, optional=False):
        tag = " <small>optional</small>" if optional else ""
        return (f'<label class="hbq-label" for="{key}-{name}"><span>{label}{tag}</span>'
                f'<input class="hbq-field" id="{key}-{name}" name="{name}" {extra}></label>')

    chat = wa("Hi, I would like a quote for bulk gifting.")
    head = f"""<p class="hbq-kicker">For companies, weddings and events</p>
    <h2>One gift, two hundred <em>smiles.</em></h2>
    <div class="hbq-doors" role="group" aria-label="Who is it for (optional)">{doors}</div>"""
    if form_only:
        head = '<p class="hbq-kicker">25 boxes or more?</p>'
    bulk = '<a href="/pages/corporate-gifting/">See bulk options →</a>' if more else ""
    return f"""<section class="hbq{" hbq--end" if form_only else ""}" id="{anchor}" data-bulk data-wa="{WHATSAPP}">
  <div class="hbq-card">
    {head}
    <form class="hbq-form" novalidate>
      <p class="hbq-lead">Get a quote in 24 hours</p>
      <div class="hbq-row">
        {field("name", "Your name", 'autocomplete="name" required')}
        {field("phone", "Phone number", 'type="tel" inputmode="tel" autocomplete="tel" required')}
        {field("email", "Email", 'type="email" inputmode="email" autocomplete="email"', True)}
      </div>
      <label class="hbq-label" for="{key}-message"><span>Message <small>optional</small></span>
        <textarea class="hbq-field" id="{key}-message" name="message" rows="3" placeholder="Anything we should know? Quantity, date, budget…"></textarea></label>
      <p class="hbq-error" role="alert" hidden></p>
      <button type="submit" class="hbq-send">{WA_MARK}<span>Send on WhatsApp</span></button>
      <p class="hbq-how">Opens WhatsApp to <b>{NUMBER}</b> with your details filled in. Just press send.</p>
      <div class="hbq-done" role="status" hidden>
        <b>Almost done: press send in WhatsApp.</b>
        <p>WhatsApp did not open? <a data-again href="{chat}" target="_blank" rel="noopener">{WA_MARK} Open it again</a></p>
      </div>
    </form>
    <p class="hbq-fine">From 25 boxes. Your logo on the sleeve, a note from Dr. Aneet inside.</p>
    <p class="hbq-links"><a href="{chat}" target="_blank" rel="noopener">{WA_MARK} Just chat with us</a>{bulk}</p>
  </div>
</section>"""
