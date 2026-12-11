/* The HABIT Club card inside the side cart: join without leaving, see your points, spend them here.
   Preview build: the member lives in this browser, no email or code is really sent. On the live shop
   this needs customer accounts and a loyalty app behind the same screen. */
(() => {
  const D = window.HABIT_CART;
  const R = window.HabitRules;
  const H = window.HabitPoints;
  const drawer = document.getElementById("HabitCartDrawer");
  if (!D || !D.pointsGift || !R || !H || !drawer) return;
  const body = drawer.querySelector(".habit-cart-drawer__body");
  const items = drawer.querySelector("[data-habit-cart-items]");
  if (!body || !items) return;

  const base = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
  const headers = { "Content-Type": "application/json", Accept: "application/json" };
  const readCart = () => fetch(base + "cart.js", { headers: { Accept: "application/json" }, cache: "no-store" }).then((r) => r.json());
  const post = async (url, data) => {
    const res = await fetch(base + url, { method: "POST", headers, body: JSON.stringify(data) });
    if (!res.ok) throw new Error("cart change failed");
    return res.json();
  };
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  const ASSET = "/habit-updated/cdn/shop/t/25/assets/";
  const GIFT = D.pointsGift;
  const CASH = /^HABITPTS-(\d+)$/;
  const ours = (code) => CASH.test(code) || code === GIFT.code;
  const BOOK = "habit-club-book";
  const book = () => { try { return JSON.parse(localStorage.getItem(BOOK)) || {}; } catch { return {}; } };
  const keep = (m) => { try { localStorage.setItem(BOOK, JSON.stringify({ ...book(), [m.email.toLowerCase()]: m })); } catch {} };
  const isEmail = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);

  const card = document.createElement("section");
  card.className = "hcc";
  card.hidden = true;
  card.setAttribute("aria-label", "HABIT Club card");
  card.innerHTML = `
    <header><span>HABIT Club</span><em data-tag></em></header>
    <div class="hcc-top">
      <figure><img src="${ASSET}habit-card-club-s.jpg" alt="" data-art width="92" height="147"><figcaption data-face>Your name</figcaption></figure>
      <div class="hcc-say"><h3 data-title></h3><p data-sub></p><div class="hcc-bal" data-bal><b></b><small></small></div></div>
    </div>

    <form class="hcc-form" data-join novalidate>
      <input name="first" autocomplete="given-name" aria-label="First name" placeholder="First name" maxlength="24">
      <input name="email" type="email" autocomplete="email" inputmode="email" aria-label="Email" placeholder="Email">
      <button data-go>Get my card · ${rupees(R.welcome * R.pointValue)} off now</button>
      <p class="hcc-err" role="alert" hidden></p>
      <small>Free to join, no password. <button type="button" data-mode="in">Already a member?</button></small>
    </form>

    <form class="hcc-form" data-signin novalidate hidden>
      <input name="email" type="email" autocomplete="email" inputmode="email" aria-label="Email on your card" placeholder="Email on your card">
      <input name="code" inputmode="numeric" autocomplete="one-time-code" maxlength="6" aria-label="6 digit code" placeholder="6 digit code" hidden>
      <button data-go>Email me a code</button>
      <p class="hcc-err" role="alert" hidden></p>
      <small>Preview: nothing is sent, any 6 digits work. <button type="button" data-mode="join">New here? Join free</button></small>
    </form>

    <div class="hcc-mine" data-mine hidden>
      <ul>
        <li data-use="cash"><i aria-hidden="true">✦</i><div><b></b><small></small></div><button type="button" role="switch"><u></u></button></li>
        <li data-use="pouch"><img src="${GIFT.img}" alt="" width="34" height="34"><div><b>Free Golden Elixir pouch</b><small></small></div><button type="button" role="switch"><u></u></button></li>
      </ul>
      <div class="hcc-next"><p data-next></p><span><u data-next-bar></u></span></div>
    </div>
    <footer><p data-earn></p><button type="button" data-out hidden>Sign out</button></footer>`;
  const offers = body.querySelector(".hcp-offers");
  if (offers) offers.before(card);
  else body.insertBefore(card, body.querySelector("[data-habit-cart-mix]"));
  const $ = (s) => card.querySelector(s);
  const join = $("[data-join]");
  const signin = $("[data-signin]");
  let mode = "join";
  let cart = { items: [], item_count: 0, total_price: 0, discount_codes: [] };

  const usedCode = () => (cart.discount_codes || []).map((d) => CASH.exec(d.code)).find(Boolean);
  const pouchLine = () => cart.items.findIndex((i) => i.variant_id === GIFT.id) + 1;
  /* the cart before any points came off it */
  const before = () => cart.total_price + (usedCode() ? Number(usedCode()[1]) * R.pointValue : 0);
  /* how many points this cart can take: whole rupees, never more than the cart itself */
  const spendable = (m) => {
    const perRupee = 100 / R.pointValue;
    const p = Math.floor(Math.min(m.points, before() / R.pointValue) / perRupee) * perRupee;
    return p >= R.useMin ? p : 0;
  };

  function draw() {
    const m = H.read();
    card.hidden = !cart.item_count;
    card.classList.toggle("is-member", Boolean(m));
    join.hidden = Boolean(m) || mode !== "join";
    signin.hidden = Boolean(m) || mode !== "in";
    $("[data-mine]").hidden = !m;
    $("[data-bal]").hidden = !m;
    $("[data-out]").hidden = !m;
    const tier = m ? m.tier : "club";
    const art = `${ASSET}habit-card-${tier}-s.jpg`;
    if ($("[data-art]").getAttribute("src") !== art) $("[data-art]").src = art;
    $("[data-tag]").textContent = m ? `${m.sample ? "Sample · " : ""}${tier[0].toUpperCase() + tier.slice(1)} · ${m.number.slice(-4)}` : "Free card";
    const earn = H.earnFor(cart.total_price, tier);
    if (!m) {
      $("[data-face]").textContent = join.elements.first.value.trim() || "Your name";
      $("[data-title]").textContent = mode === "in" ? "Welcome back" : "Your card is waiting";
      $("[data-sub]").innerHTML = mode === "in" ? "Open your card and spend your points on this order."
        : `<b>${R.welcome} ✦ the moment you join.</b> That is ${rupees(R.welcome * R.pointValue)} off this order.`;
      $("[data-earn]").innerHTML = `This order also earns members <b>+${earn} ✦</b>`;
      return;
    }
    $("[data-face]").textContent = m.name;
    $("[data-title]").textContent = `${m.back ? "Welcome back" : "You're in"}, ${m.name}`;
    $("[data-sub]").textContent = "Your points work as money, right here.";
    $("[data-bal] b").textContent = `${m.points} ✦`;
    $("[data-bal] small").textContent = `worth ${rupees(m.points * R.pointValue)}`;

    const cash = spendable(m);
    const usingCash = m.use === "cash" && cash > 0;
    const usingPouch = m.use === "pouch" && m.points >= GIFT.cost;
    const row = (key, on, off, title, line) => {
      const li = card.querySelector(`[data-use="${key}"]`);
      li.classList.toggle("is-on", on);
      li.classList.toggle("is-locked", off);
      if (title) li.querySelector("b").textContent = title;
      li.querySelector("small").textContent = line;
      const sw = li.querySelector("button");
      sw.disabled = off;
      sw.setAttribute("aria-checked", String(on));
      sw.setAttribute("aria-label", li.querySelector("b").textContent);
    };
    row("cash", usingCash, !cash, cash ? `${rupees(cash * R.pointValue)} off with ${cash} ✦` : "Use points as money",
      usingCash ? "Taken off this order ✓" : cash ? "Switch on to use them now" : `Needs ${R.useMin} ✦`);
    row("pouch", usingPouch, m.points < GIFT.cost, "",
      usingPouch ? "Free in your cart ✓" : m.points >= GIFT.cost ? `For ${GIFT.cost} ✦ · worth ${rupees(GIFT.was)}` : `${GIFT.cost - m.points} ✦ to go`);

    const left = R.reserveAt - m.earned;
    $("[data-next]").innerHTML = m.tier === "club" && left > 0 ? `<b>${left} ✦</b> to your Reserve card (${R.multiplier.reserve}× points)`
      : `<b>${R.multiplier[tier === "private" ? "private" : "reserve"]}× points</b> on every order`;
    $("[data-next-bar]").style.width = (m.tier === "club" ? Math.min(100, (m.earned * 100) / R.reserveAt) : 100) + "%";
    const spent = usingCash ? cash : usingPouch ? GIFT.cost : 0;
    $("[data-earn]").innerHTML = `Earns <b>+${earn} ✦</b> · after this order <b>${m.points - spent + earn} ✦</b>`;
  }

  const changed = () => {
    window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
    window.dispatchEvent(new CustomEvent("habit:cart-updated"));
    if (!drawer.classList.contains("is-open")) return;
    const at = body.scrollTop;
    window.dispatchEvent(new CustomEvent("habit:cart-open"));
    setTimeout(() => { body.scrollTop = at; }, 500);
  };

  /* make the cart say what the card says: other buttons rewrite the code list, so this re-checks */
  let busy = false;
  let again = false;
  async function sync() {
    if (busy) { again = true; return; }
    busy = true;
    try {
      cart = await readCart();
      const m = H.read();
      const cash = m && m.use === "cash" && cart.item_count ? spendable(m) : 0;
      const pouch = Boolean(m && m.use === "pouch" && m.points >= GIFT.cost && cart.items.some((i) => i.variant_id !== GIFT.id));
      const want = cash ? `HABITPTS-${cash}` : pouch ? GIFT.code : "";
      const codes = (cart.discount_codes || []).map((d) => d.code);
      const line = pouchLine();
      if (codes.filter(ours).join(",") !== want || pouch !== Boolean(line)) {
        if (line && !pouch) await post("cart/change.js", { line, quantity: 0 });
        await post("cart/update.js", { discount: [...codes.filter((c) => !ours(c)), ...(want ? [want] : [])].join(",") });
        if (pouch && !line) await post("cart/add.js", { items: [{ id: GIFT.id, quantity: 1, properties: { _habit_deal: GIFT.code } }] });
        cart = await readCart();
        changed();
      }
    } catch { /* the card still shows what it last knew */ }
    draw();
    busy = false;
    if (again) { again = false; sync(); }
  }

  const error = (form, text, field) => {
    const p = form.querySelector(".hcc-err");
    p.textContent = text; p.hidden = !text;
    field?.focus();
  };
  const stamp = () => {
    const d = new Uint32Array(2);
    crypto.getRandomValues(d);
    return { number: (String(d[0]) + String(d[1])).padEnd(8, "0").slice(0, 8), since: new Date().toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric" }) };
  };

  join.addEventListener("input", () => { error(join, ""); $("[data-face]").textContent = join.elements.first.value.trim() || "Your name"; });
  join.addEventListener("submit", (e) => {
    e.preventDefault();
    const name = join.elements.first.value.trim();
    const email = join.elements.email.value.trim();
    if (name.length < 2) return error(join, "Type your first name for the card.", join.elements.first);
    if (!isEmail(email)) return error(join, "That email looks incomplete.", join.elements.email);
    if (book()[email.toLowerCase()]) return error(join, "This email already has a card. Tap “Already a member?”");
    /* the welcome points go straight onto this order; the switch keeps them for later instead */
    H.save({ name, email, ...stamp(), use: "cash" });
    keep(H.read());
    join.reset();
    H.toast(`+${R.welcome} ✦ welcome points`, `${rupees(R.welcome * R.pointValue)} off this order`);
  });

  signin.elements.code.addEventListener("input", (e) => { e.target.value = e.target.value.replace(/\D/g, ""); });
  signin.addEventListener("submit", (e) => {
    e.preventDefault();
    const email = signin.elements.email.value.trim();
    const code = signin.elements.code;
    if (!isEmail(email)) return error(signin, "That email looks incomplete.", signin.elements.email);
    if (code.hidden) {
      code.hidden = false;
      signin.querySelector("[data-go]").textContent = "Open my card";
      error(signin, "");
      return code.focus();
    }
    if (!/^\d{6}$/.test(code.value)) return error(signin, "The code has 6 digits.", code);
    /* an email this browser has not seen shows a made-up repeat buyer, marked as a sample */
    const known = book()[email.toLowerCase()];
    const first = email.split("@")[0].split(/[._+\d-]/)[0] || "Friend";
    signin.reset(); code.hidden = true; signin.querySelector("[data-go]").textContent = "Email me a code";
    mode = "join";
    H.save(known ? { ...known, back: true, use: "" }
      : { name: first[0].toUpperCase() + first.slice(1, 14), email, ...stamp(), points: 420, earned: 420, sample: true, back: true, use: "",
          log: [{ p: 420, why: "Sample past orders", d: "" }] });
  });

  card.addEventListener("click", (e) => {
    const to = e.target.closest("[data-mode]");
    if (to) { mode = to.dataset.mode; draw(); return; }
    if (e.target.closest("[data-out]")) {
      const m = H.read();
      if (m) keep({ ...m, use: "" });
      H.save(null);
      return;
    }
    const sw = e.target.closest("[data-use] button");
    if (!sw) return;
    const m = H.read();
    const key = sw.closest("[data-use]").dataset.use;
    m.use = m.use === key ? "" : key;
    H.save(m);
  });

  /* the footer's "join to keep them" line stays inside the cart */
  drawer.addEventListener("click", (e) => {
    if (!e.target.closest(".hp-drawer")) return;
    e.preventDefault();
    card.scrollIntoView({ behavior: "smooth", block: "start" });
    if (!H.read() && mode === "join") setTimeout(() => join.elements.first.focus({ preventScroll: true }), 450);
  });

  let wait = 0;
  const soon = () => { clearTimeout(wait); wait = setTimeout(sync, 120); };
  new MutationObserver(soon).observe(items, { childList: true });
  window.addEventListener("habit:cart-updated", soon);
  window.addEventListener("habit:points", () => { sync(); setTimeout(H.drawer, 600); });
  sync();
})();
