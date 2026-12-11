/* The side cart (hcl-). Reading order: reward bar, your items (each with its own subscribe switch),
   the bill, checkout-only deals on a countdown, coupons, the Club, a couple of suggestions; the
   checkout button stays pinned. Runs after cartplus and clubcart and rearranges and extends them.
   PROPOSALS for the owner: delivery intervals, 15% subscribe price, the 5 minute deal window.
   On the live shop each needs Shopify selling plans and a discount that really ends with the timer. */
(() => {
  const D = window.HABIT_CART;
  const drawer = document.getElementById("HabitCartDrawer");
  if (!D || !drawer) return;
  const body = drawer.querySelector(".habit-cart-drawer__body");
  const items = drawer.querySelector("[data-habit-cart-items]");
  const head = drawer.querySelector(".habit-cart-drawer__head");
  const ship = drawer.querySelector("[data-habit-shipping]");
  const foot = drawer.querySelector(".habit-cart-drawer__foot");
  const form = foot && foot.querySelector("form");
  const bill = body && body.querySelector(".hcp-bill");
  const extras = body && body.querySelector(".hcp-extras");
  if (!items || !head || !ship || !form || !bill || !extras) return;
  const pay = form.querySelector("button");

  const PLAN = 2707259474;
  const OFF = 15;
  const EVERY = [["2w", "2 weeks"], ["1m", "Month"], ["2m", "2 months"]];
  const SAID = { "2w": "every 2 weeks", "1m": "every month", "2m": "every 2 months" };
  const DEAL_MS = 10 * 60 * 1000;
  const DEAL_KEY = "habit-deal-until-3";
  const ASSET = "/habit-updated/cdn/shop/t/25/assets/";
  const base = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  const readCart = () => fetch(base + "cart.js", { headers: { Accept: "application/json" }, cache: "no-store" }).then((r) => r.json());
  const post = async (url, data) => {
    const res = await fetch(base + url, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data) });
    if (!res.ok) throw new Error("cart change failed");
    return res.json();
  };
  const make = (tag, cls, html) => {
    const node = document.createElement(tag);
    node.className = cls;
    if (html) node.innerHTML = html;
    return node;
  };
  const isStandIn = (i) => i.variant_id >= 990000000000 && i.variant_id < 1000000000000;
  /* deals, free gifts and pop-up add-ons: they never count towards unlocking anything */
  const isExtra = (i) => i.variant_id >= 990000000100 && i.variant_id < 990000000300;
  const store = {
    get: (k) => { try { return localStorage.getItem(k); } catch { return null; } },
    set: (k, v) => { try { localStorage.setItem(k, v); } catch {} },
  };

  drawer.classList.add("hcl");

  /* ---------- confetti ---------- */
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const burst = (box, count = 28) => {
    if (calm || !box || !box.width) return;
    const colours = ["#FF5A4E", "#7B5CFF", "#FFE34F", "#4ADE80", "#E8364F"];
    const cx = box.left + box.width / 2, cy = box.top + box.height / 2;
    for (let n = 0; n < count; n++) {
      const bit = make("i", "hcl-bit");
      bit.style.left = `${cx}px`;
      bit.style.top = `${cy}px`;
      bit.style.background = colours[n % colours.length];
      drawer.append(bit);
      /* the drawer may be a moved box: see where the piece landed and correct for it */
      const at = bit.getBoundingClientRect();
      bit.style.left = `${2 * cx - at.left - 3}px`;
      bit.style.top = `${2 * cy - at.top - 5}px`;
      const angle = (Math.PI * 2 * n) / count + Math.random() * .5;
      const reach = 45 + Math.random() * 80;
      const x = Math.cos(angle) * reach, y = Math.sin(angle) * reach - 35;
      if (bit.animate) bit.animate([
        { transform: "translate(0,0) rotate(0)", opacity: 1 },
        { transform: `translate(${x}px,${y}px) rotate(${200 + n * 30}deg)`, opacity: 1, offset: .6 },
        { transform: `translate(${x * 1.15}px,${y + 65}px) rotate(${320 + n * 30}deg) scale(.4)`, opacity: 0 },
      ], { duration: 800 + Math.random() * 350, easing: "cubic-bezier(.15,.7,.35,1)" });
      setTimeout(() => bit.remove(), 1250);
    }
  };
  const cheer = (from) => {
    burst(from.getBoundingClientRect());
    if (navigator.vibrate && navigator.userActivation?.hasBeenActive) navigator.vibrate(12);
    pay.classList.remove("hcl-bump");
    void pay.offsetWidth;
    pay.classList.add("hcl-bump");
  };

  const refresh = () => readCart().then(draw).catch(() => {});
  const changed = () => {
    window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
    window.dispatchEvent(new CustomEvent("habit:cart-updated"));
    const at = body.scrollTop;
    document.activeElement?.blur();
    window.dispatchEvent(new CustomEvent("habit:cart-open"));
    setTimeout(() => { body.scrollTop = at; refresh(); }, 500);
  };

  /* ---------- one reward bar, pinned at the top: spend rewards and item discounts together ---------- */
  const tiers = make("div", "hcl-tiers", "<p aria-live=\"polite\"></p><div class=\"hcl-bar\"><i><u></u></i><ol></ol></div>");
  ship.append(tiers);
  const marks = [
    { ship: true, need: D.freeAt, tag: "Free ship", label: "free delivery", icon: "🚚" },
    ...D.deals.map((d) => ({ need: d.need, tag: d.short, label: d.price ? `the ${d.short}` : "a free Blue Rose jar", icon: d.price ? "🏷️" : "🎁" })),
    ...D.tiers.filter(([n]) => n !== 7).map(([n, off]) => ({ count: true, need: n, tag: `${off}% off`, label: `${off}% off`, icon: "%" })),
  ];
  let reachedBefore = null;
  function drawTiers(cart) {
    const value = cart.items.filter((i) => !isExtra(i)).reduce((s, i) => s + i.final_line_price, 0);
    const shipValue = D.shipValue ? D.shipValue(cart) : cart.total_price;
    const count = cart.items.filter((i) => !isStandIn(i)).reduce((s, i) => s + i.quantity, 0);
    tiers.hidden = !cart.item_count;
    /* won rewards sit first, then the rest, closest first, so the bar always fills left to right */
    const list = marks.map((m) => {
      const has = m.count ? count : m.ship ? shipValue : value;
      return { ...m, has, share: Math.min(1, has / m.need) };
    }).sort((x, y) => (y.share === 1) - (x.share === 1) || (x.share === 1 ? x.count - y.count || x.need - y.need : y.share - x.share));
    const won = list.filter((m) => m.share === 1).length;
    const next = list[won];
    const at = (n) => (n < 0 ? 0 : (n + .5) / list.length);
    const fill = next ? at(won - 1) + (at(won) - at(won - 1)) * next.share : 1;
    tiers.querySelector("u").style.width = `${Math.round(fill * 100)}%`;
    tiers.querySelector("ol").innerHTML = list.map((m, n) =>
      `<li class="${m.share === 1 ? "is-on" : n === won ? "is-next" : ""}"><span aria-hidden="true">${m.share === 1 ? "✓" : m.icon}</span><b>${m.tag}</b><small>${m.count ? `${m.need} items` : rupees(m.need)}</small></li>`).join("");
    tiers.querySelector("p").innerHTML = !next ? "<b>Every reward is yours 🎉</b>"
      : next.count ? `Add <b>${next.need - next.has} more item${next.need - next.has > 1 ? "s" : ""}</b> to get <b>${next.label}</b>`
      : `Add <b>${rupees(next.need - next.has)}</b> to get <b>${next.label}</b>`;
    if (reachedBefore !== null && won > reachedBefore && drawer.classList.contains("is-open")) setTimeout(() => burst(tiers.getBoundingClientRect(), 34), 250);
    reachedBefore = won;
  }

  /* ---------- each item: tighter, with its own subscribe switch ---------- */
  const intervals = () => { try { return JSON.parse(store.get("habit-sub-intervals")) || {}; } catch { return {}; } };
  const everyOf = (id) => intervals()[id] || "1m";
  const canSubscribe = (i) => !isStandIn(i);
  const ladder = (cart) => {
    const n = cart.items.filter((i) => !isStandIn(i)).reduce((s, i) => s + i.quantity, 0);
    return ([...D.tiers].reverse().find(([need]) => n >= need) || [0, 0])[1];
  };
  /* a subscribed line gets whichever is bigger: the subscribe price or the multi-buy discount */
  const gainOf = (cart, i) => Math.max(0, i.final_line_price - Math.round(i.original_price * (100 - Math.max(OFF, ladder(cart))) / 100) * i.quantity);
  const savingOf = (i) => Math.max(0, (i.selling_plan_allocation.compare_at_price || i.price) * i.quantity - i.final_line_price);

  const strip = make("p", "hcl-save");
  strip.hidden = true;
  body.prepend(strip);

  function drawLines(cart) {
    for (const s of items.querySelectorAll(".habit-cart-line__prices s")) {
      const mrp = /^M\.R\.P\s*([\d,]+(\.\d+)?)$/.exec(s.textContent.trim());
      if (mrp) s.textContent = "₹" + Math.round(Number(mrp[1].replace(/,/g, ""))).toLocaleString("en-IN");
    }
    for (const b of items.querySelectorAll(".habit-cart-line__prices b")) {
      const long = /^(?:M\.R\.P\s*|₹\s*)([\d,]+\.\d+)$/.exec(b.textContent.trim());
      if (long) b.textContent = "₹" + Math.round(Number(long[1].replace(/,/g, ""))).toLocaleString("en-IN");
    }
    /* the old brand name still sits on some Shopify variants */
    for (const v of items.querySelectorAll(".habit-cart-line__variant")) if (/thanda|earth infused/i.test(v.textContent)) v.textContent = "210 ml bottles";

    let could = 0, doing = 0;
    for (const i of cart.items) {
      const row = items.querySelector(`[data-habit-cart-line="${CSS.escape(i.key)}"]`)?.closest(".habit-cart-line");
      if (i.selling_plan_allocation) doing += savingOf(i);
      else if (canSubscribe(i)) could += gainOf(cart, i);
      if (!row) continue;
      /* a checkout deal covers one: say what any extra ones cost */
      const deal = i.quantity > 1 && D.deals.find((d) => d.id === i.variant_id);
      const variant = deal && row.querySelector(".habit-cart-line__variant");
      if (variant) variant.textContent = `1 ${deal.price ? `at ${rupees(deal.price)}` : "free"}, then ${rupees(deal.was)}`;
      row.querySelectorAll(".hcl-line-sub,.hcl-line-every").forEach((el) => el.remove());
      if (!canSubscribe(i)) continue;
      const on = Boolean(i.selling_plan_allocation);
      const amount = on ? savingOf(i) : gainOf(cart, i);
      const sw = make("button", "hcl-line-sub", `<span><b>${on ? "Subscribed" : "Subscribe"}</b><small>${amount > 0 ? `${on ? "saving" : "save"} ${rupees(amount)}` : "never run out"}</small></span><i><u></u></i>`);
      sw.type = "button";
      sw.setAttribute("role", "switch");
      sw.setAttribute("aria-checked", String(on));
      sw.setAttribute("aria-label", `Subscribe to ${i.product_title}`);
      sw.dataset.key = i.key;
      row.append(sw);
      if (on) {
        const pick = make("div", "hcl-line-every", `<span>Every</span>${EVERY.map(([key, label]) =>
          `<button type="button" data-every="${key}" data-id="${i.variant_id}" aria-pressed="${everyOf(i.variant_id) === key}">${label}</button>`).join("")}`);
        row.append(pick);
      }
    }
    strip.hidden = !could && !doing;
    strip.classList.toggle("is-done", !could);
    strip.innerHTML = could ? `<i aria-hidden="true">↻</i><span>Save <b>${rupees(could)} more</b> by subscribing. Switch it on under any item.</span>`
      : `<i aria-hidden="true">✓</i><span>You’re saving <b>${rupees(doing)}</b> with subscriptions. Cancel anytime.</span>`;
  }

  let busy = false;
  items.addEventListener("click", async (e) => {
    const chip = e.target.closest(".hcl-line-every [data-every]");
    if (chip) {
      store.set("habit-sub-intervals", JSON.stringify({ ...intervals(), [chip.dataset.id]: chip.dataset.every }));
      chip.parentElement.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b === chip)));
      post("cart/update.js", { attributes: { [`Delivery ${chip.dataset.id}`]: SAID[chip.dataset.every] } }).catch(() => {});
      return;
    }
    const sw = e.target.closest(".hcl-line-sub");
    if (!sw || busy) return;
    busy = true;
    const turnOn = sw.getAttribute("aria-checked") !== "true";
    sw.setAttribute("aria-checked", String(turnOn));
    try {
      const cart = await readCart();
      const line = cart.items.findIndex((i) => i.key === sw.dataset.key) + 1;
      if (line) await post("cart/change.js", { line, quantity: cart.items[line - 1].quantity, selling_plan: turnOn ? PLAN : null });
      if (turnOn) cheer(sw);
      setTimeout(changed, turnOn ? 450 : 0);
    } catch {
      sw.setAttribute("aria-checked", String(!turnOn));
    }
    busy = false;
  });

  /* the bill comes straight after the items */
  items.after(bill);

  /* ---------- checkout-only deals, on a real countdown ---------- */
  const deals = extras.querySelector(".hcp-deals");
  const pill = make("button", "hcl-timer", "<i aria-hidden=\"true\">⏱</i><span></span>");
  pill.type = "button";
  pill.hidden = true;
  head.insertBefore(pill, head.lastElementChild);
  let clock = null;
  if (deals) {
    deals.querySelector("h3").innerHTML = "<span><b>Checkout-only deals</b><small>Not sold on the shop</small></span><em class=\"hcl-clock\"></em>";
    for (const d of D.deals) {
      const row = deals.querySelector(`[data-deal="${d.id}"]`);
      row?.querySelector("p")?.insertAdjacentHTML("beforeend", ` <em class="hcl-pct">${d.price ? `${Math.round((1 - d.price / d.was) * 100)}% OFF` : "FREE"}</em>`);
    }
    pill.addEventListener("click", () => deals.scrollIntoView({ behavior: "smooth", block: "start" }));
  }
  if (new URLSearchParams(location.search).get("deals") === "reset") store.set(DEAL_KEY, "0");
  /* the window opens the first time the cart is opened, survives a refresh, and a new one only comes a day later */
  const until = () => Number(store.get(DEAL_KEY)) || 0;
  const expired = () => until() > 0 && Date.now() >= until();
  function tick() {
    if (!deals || !until()) return;
    const left = Math.max(0, until() - Date.now());
    const text = `${String(Math.floor(left / 60000)).padStart(2, "0")}:${String(Math.floor(left / 1000) % 60).padStart(2, "0")}`;
    const closed = left === 0;
    deals.classList.toggle("hcl-expired", closed);
    deals.classList.toggle("hcl-hurry", !closed && left < 60000);
    deals.querySelector(".hcl-clock").textContent = closed ? "🔒 Closed" : `Ends in ${text}`;
    pill.classList.toggle("is-closed", closed);
    pill.querySelector("span").textContent = closed ? "Deals closed" : text;
    if (closed) { clearInterval(clock); clock = null; }
  }
  function startClock() {
    if (!deals || !drawer.classList.contains("is-open")) return;
    if (!until() || Date.now() > until() + 24 * 60 * 60 * 1000) store.set(DEAL_KEY, String(Date.now() + DEAL_MS));
    pill.hidden = false;
    tick();
    if (!clock && !expired()) clock = setInterval(tick, 1000);
  }
  extras.addEventListener("click", (e) => {
    const button = e.target.closest(".hcp-deal button");
    if (!button) return;
    const inCart = button.closest(".hcp-deal").classList.contains("is-in");
    if (expired() && !inCart) { e.stopPropagation(); e.preventDefault(); return; }
    if (!inCart && !button.disabled) cheer(button);
  }, true);

  /* ---------- coupons, the way delivery apps show them ---------- */
  const offers = extras.querySelector(".hcp-offers");
  const coupons = D.coupons || [];
  const coupon = make("section", "hcl-coupon", `<div class="hcl-coupon__best"><i aria-hidden="true">%</i><div><b></b><small></small></div><button type="button" data-best></button></div>
    <button type="button" class="hcl-coupon__all" aria-expanded="false">View all ${coupons.length} coupons or enter a code <span aria-hidden="true">›</span></button>`);
  if (offers && coupons.length) {
    offers.before(coupon);
    coupon.querySelector(".hcl-coupon__all").addEventListener("click", (e) => {
      const open = offers.classList.toggle("hcl-open");
      e.currentTarget.setAttribute("aria-expanded", String(open));
    });
    coupon.querySelector("[data-best]").addEventListener("click", (e) => {
      const code = e.currentTarget.dataset.code;
      const real = offers.querySelector(`.hcp-apply[data-apply="${code}"]`);
      if (!real || real.disabled) return;
      if (e.currentTarget.dataset.state === "use") cheer(e.currentTarget);
      real.click();
      setTimeout(refresh, 900);
    });
  }
  function drawCoupon(cart) {
    if (!coupons.length) return;
    coupon.hidden = !cart.item_count;
    const value = cart.items.filter((i) => !isExtra(i)).reduce((s, i) => s + i.final_line_price, 0);
    const worth = (c) => c.off || c.gift?.was || 0;
    const kit = (c) => !c.kit || cart.items.some((i) => (i.properties || {})._habit_kit === c.kit);
    const applied = coupons.find((c) => (cart.discount_codes || []).some((x) => x.code === c.code && x.applicable));
    const ready = coupons.filter((c) => kit(c) && value >= c.need).sort((a, b) => worth(b) - worth(a))[0];
    const near = coupons.filter(kit).sort((a, b) => a.need - b.need || worth(b) - worth(a))[0];
    const c = applied || ready || near || coupons[0];
    const deal = c.off ? `Save ${rupees(c.off)}` : `Free gift worth ${rupees(worth(c))}`;
    const state = applied ? "on" : ready ? "use" : "locked";
    coupon.dataset.state = state;
    coupon.querySelector("b").textContent = applied ? `${c.code} applied ✓` : `${deal} with ${c.code}`;
    coupon.querySelector("small").textContent = applied ? `${c.off ? `${rupees(c.off)} saved` : c.title} on this order`
      : ready ? c.title : `Add ${rupees(Math.max(0, c.need - value))} more to unlock it`;
    const button = coupon.querySelector("[data-best]");
    button.textContent = applied ? "Remove" : "Apply";
    button.disabled = state === "locked";
    button.dataset.code = c.code;
    button.dataset.state = state;
  }

  /* ---------- the Club: big for a guest, one switch for a member ---------- */
  const club = extras.querySelector(".hcc");
  if (club) {
    const R = window.HabitRules;
    const off = R ? rupees(R.welcome * R.pointValue) : "money";
    const times = (t) => (R ? `${R.multiplier[t]}× points` : "More points");
    const promo = make("div", "hcl-club", `<p>HABIT Club</p><h4>Save <mark>${off}</mark> on this order</h4><span>Join free. Every order after earns points you spend like money.</span>
      <ul>${[["club", "Club", "Free today"], ["reserve", "Reserve", "Unlock next"], ["private", "Private", "Top tier"]].map(([t, name, when]) =>
        `<li><img src="${ASSET}habit-card-${t}-s.jpg" alt="" width="92" height="147" loading="lazy"><b>${name}</b><small>${times(t)}</small><em>${when}</em></li>`).join("")}</ul>
      <button type="button" class="hcl-join" aria-expanded="false">Join free · get ${off} off</button>`);
    club.prepend(promo);
    const join = promo.querySelector(".hcl-join");
    join.addEventListener("click", () => {
      const open = club.classList.toggle("hcl-open");
      join.setAttribute("aria-expanded", String(open));
      join.textContent = open ? "Close" : `Join free · get ${off} off`;
      if (open) setTimeout(() => {
        const field = club.querySelector("[data-join] input");
        field?.focus({ preventScroll: true });
        field?.scrollIntoView({ behavior: "smooth", block: "center" });
      }, 50);
    });
  }

  /* ---------- Complete your mix: two things they do not have yet ---------- */
  const mix = make("section", "hcl-mix", "<h3>Complete your mix</h3><ul></ul>");
  mix.hidden = true;
  extras.append(mix);
  let drawn = "";
  function drawMix(cart) {
    const two = (D.mix || []).filter((m) => !cart.items.some((i) => i.variant_id === m.id
      || (i.handle || "").startsWith(m.kind) || (i.product_title || "").toLowerCase().startsWith(m.name.split(/[ ,]/)[0].toLowerCase()))).slice(0, 2);
    mix.hidden = !cart.item_count || !two.length;
    const key = two.map((m) => m.id).join();
    if (key === drawn) return;
    drawn = key;
    mix.querySelector("ul").innerHTML = two.map((m) => `
      <li><span class="hcl-mix__pic"><img src="${m.img}" alt="" width="64" height="64" loading="lazy">${m.off ? `<b>${m.off}% OFF</b>` : ""}</span>
        <span class="hcl-mix__text"><strong>${m.name}</strong><small>${m.line}</small>
          <span><em>${rupees(m.price)}</em>${m.mrp > m.price ? `<s>${rupees(m.mrp)}</s>` : ""}</span></span>
        <button type="button" data-mix="${m.id}" aria-label="Add ${m.name} to your order">+ Add</button></li>`).join("");
  }
  mix.addEventListener("click", async (e) => {
    const button = e.target.closest("[data-mix]");
    if (!button || button.disabled) return;
    button.disabled = true;
    try {
      await post("cart/add.js", { items: [{ id: Number(button.dataset.mix), quantity: 1 }] });
      button.textContent = "✓ Added";
      button.classList.add("is-done");
      cheer(button);
      setTimeout(changed, 800);
    } catch {
      button.textContent = "Try again";
      button.disabled = false;
    }
  });

  /* ---------- pinned: what has been won, the button, how to pay ---------- */
  const win = make("p", "hcl-win");
  win.setAttribute("aria-live", "polite");
  form.before(win);
  form.after(make("p", "hcl-trust", "🔒 Secure checkout · UPI · Cards · Cash on delivery"));

  function draw(cart) {
    const empty = !cart.item_count;
    drawer.classList.toggle("hcl-empty", empty);
    for (const part of head.querySelector("h2")?.childNodes || []) {
      if (part.nodeType === 3 && /mix/i.test(part.textContent)) part.textContent = part.textContent.replace(/mix/i, "order");
    }
    drawTiers(cart);
    drawLines(cart);
    drawCoupon(cart);
    drawMix(cart);
    if (!empty) startClock();
    if (empty) pill.hidden = true;

    const full = cart.items.reduce((s, i) => s + Math.max((i.compare_at_price || 0) * i.quantity, i.original_line_price), 0);
    const saved = full - cart.total_price;
    const shipped = (D.shipValue ? D.shipValue(cart) : cart.total_price) >= D.freeAt;
    pay.dataset.total = rupees(cart.total_price);
    pay.setAttribute("aria-label", `Checkout, ${rupees(cart.total_price)}`);
    const won = [shipped ? "Free delivery" : "", saved > 0 ? `You save ${rupees(saved)}` : ""].filter(Boolean);
    win.textContent = won.length ? `✓ ${won.join(" · ")}` : `Add ${rupees(D.freeAt - cart.total_price)} for free delivery`;
    win.classList.toggle("is-won", won.length > 0);
  }

  let wait = 0;
  const soon = () => { clearTimeout(wait); wait = setTimeout(refresh, 160); };
  new MutationObserver(soon).observe(items, { childList: true });
  new MutationObserver(() => { if (drawer.classList.contains("is-open")) soon(); }).observe(drawer, { attributes: true, attributeFilter: ["class"] });
  window.addEventListener("habit:cart-updated", soon);
  window.addEventListener("habit:points", () => setTimeout(refresh, 700));
  refresh();
})();
