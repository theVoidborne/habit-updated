/* The side cart, extended: a reward track on top, last-minute deals under the items, the
   multi-buy ladder, a code box and a plain bill. The theme still draws the cart lines. */
(() => {
  const D = window.HABIT_CART;
  const drawer = document.getElementById("HabitCartDrawer");
  if (!D || !drawer) return;
  const body = drawer.querySelector(".habit-cart-drawer__body");
  const ship = drawer.querySelector("[data-habit-shipping]");
  const items = drawer.querySelector("[data-habit-cart-items]");
  if (!body || !ship || !items) return;

  const base = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
  const headers = { "Content-Type": "application/json", Accept: "application/json" };
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  const readCart = () => fetch(base + "cart.js", { headers: { Accept: "application/json" }, cache: "no-store" }).then((r) => r.json());
  const post = async (url, data) => {
    const res = await fetch(base + url, { method: "POST", headers, body: JSON.stringify(data) });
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
  const counted = (i) => !isStandIn(i);
  const coupons = D.coupons || [];
  const gifts = coupons.filter((c) => c.gift).map((c) => c.gift);
  const dealIds = [...D.deals, ...gifts].map((d) => d.id);
  const COPY = '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h8"/></svg>';

  /* the track: free shipping, then the bigger multi-buy savings (cart deals show their own progress) */
  const marks = [{ ship: true, label: "Free ship", sub: `at ${rupees(D.freeAt)}` },
    ...D.tiers.filter(([n]) => n !== 7).map(([n, off]) => ({ n, off, label: `${off}% off`, sub: `${n}${n === 8 ? "+" : ""} items` }))];
  const slot = 100 / marks.length;
  const track = make("div", "hcp-track", `<p aria-live="polite"></p><div class="hcp-rail" aria-hidden="true"><u></u>${
    marks.map((s, i) => `<i style="left:${i * slot + slot / 2}%"></i>`).join("")}</div><ol>${
    marks.map((s) => `<li><b>${s.label}<span class="hcp-short">${s.ship ? "" : ` at ${s.n}`}</span></b><small>${s.sub}</small></li>`).join("")}</ol>`);
  ship.append(track);

  const extras = make("div", "hcp-extras", `
    <section class="hcp-deals" aria-label="Cart deals"><h3>Before you check out</h3><ul></ul></section>
    <section class="hcp-offers" aria-label="Coupons"><h3>Coupons for you <small>one per order</small></h3><ul>${
      coupons.map((c) => `<li data-code="${c.code}"><b>${c.title}</b>
        <button type="button" class="hcp-copy" data-copy="${c.code}" aria-label="Copy code ${c.code}">${COPY}<span>${c.code}</span></button>
        <small>${c.note}${c.need ? ` · above ${rupees(c.need)}` : ""}</small>
        <p><em></em><button type="button" class="hcp-apply" data-apply="${c.code}"></button></p></li>`).join("")}</ul>
      <form><input name="code" autocomplete="off" autocapitalize="characters" aria-label="Coupon code" placeholder="Paste a code here"><button>Apply</button></form><p class="hcp-code" role="status"></p></section>`);
  const bill = make("dl", "hcp-bill");
  body.insertBefore(extras, body.querySelector("[data-habit-cart-mix]"));
  body.append(bill);

  const dealList = extras.querySelector(".hcp-deals ul");
  for (const d of D.deals) {
    const row = make("li", "hcp-deal", `<img src="${d.img}" alt="" loading="lazy" width="60" height="60">
      <div><b>${d.title}</b><small>${d.line}</small><p><strong>${d.price ? rupees(d.price) : "Free"}</strong> <s>${rupees(d.was)}</s></p></div>
      <button type="button"></button><span class="hcp-deal__lock"><i><u></u></i><em></em></span>`);
    row.dataset.deal = d.id;
    dealList.append(row);
  }

  function draw(cart) {
    const value = cart.items.filter((i) => !dealIds.includes(i.variant_id)).reduce((s, i) => s + i.final_line_price, 0);
    const empty = !cart.item_count;
    drawer.classList.toggle("hcp-empty", empty);
    const n = cart.items.filter(counted).reduce((s, i) => s + i.quantity, 0);
    const worth = D.shipValue(cart);
    const shipped = worth >= D.freeAt;
    const reached = (s) => (s.ship ? shipped : n >= s.n);
    const next = marks.find((s) => !reached(s));
    const done = next ? marks.indexOf(next) : marks.length;
    const from = done ? marks[done - 1].n || 0 : 0;
    const share = !next ? 0 : next.ship ? worth / D.freeAt : Math.max(0, (n - from) / (next.n - from));
    const start = done ? (done - 1) * slot + slot / 2 : 0;
    const end = done * slot + slot / 2;
    track.querySelector(".hcp-rail u").style.width = (next ? start + (end - start) * Math.min(1, share) : 100) + "%";
    track.querySelectorAll(".hcp-rail i").forEach((dot, i) => dot.classList.toggle("is-on", reached(marks[i])));
    track.querySelectorAll("li").forEach((li, i) => li.classList.toggle("is-on", reached(marks[i])));
    const tier = [...D.tiers].reverse().find(([need]) => n >= need);
    const up = D.tiers.find(([need]) => n < need);
    const push = up ? `Add <b>${up[0] - n} more<span class="hcp-long"> item${up[0] - n > 1 ? "s" : ""}</span></b> for ${up[1]}% off<span class="hcp-long"> everything</span>` : "<em>20% off is on ✓</em>";
    track.querySelector("p").innerHTML = !shipped ? `Add <b>${rupees(D.freeAt - worth)}</b> for free shipping`
      : `<em>Free shipping ✓</em> ${tier && up ? `<em>${tier[1]}% off ✓</em> ` : ""}${push}`;

    extras.querySelector(".hcp-deals").hidden = empty;
    extras.querySelector(".hcp-offers").hidden = empty;
    for (const c of coupons) {
      const card = extras.querySelector(`.hcp-offers li[data-code="${c.code}"]`);
      const on = (cart.discount_codes || []).some((x) => x.code === c.code && x.applicable);
      const kit = !c.kit || cart.items.some((i) => (i.properties || {})._habit_kit === c.kit);
      const open = kit && value >= c.need;
      card.classList.toggle("is-on", on);
      card.querySelector("em").textContent = on ? "Applied ✓" : !kit ? "Add the kit to use it" : open ? "Ready to use" : `Add ${rupees(c.need - value)} to use it`;
      const apply = card.querySelector(".hcp-apply");
      if (c.kit && !kit) { apply.textContent = "See kit"; apply.disabled = false; apply.dataset.see = `/habit-updated/pages/kits/${c.kit}/`; }
      else { delete apply.dataset.see; apply.textContent = on ? "Remove" : "Apply"; apply.disabled = !open && !on; }
    }
    for (const d of D.deals) {
      const row = dealList.querySelector(`[data-deal="${d.id}"]`);
      const have = cart.items.some((i) => i.variant_id === d.id);
      const open = value >= d.need;
      row.classList.toggle("is-in", have);
      row.classList.toggle("is-locked", !open && !have);
      const button = row.querySelector("button");
      button.textContent = have ? "Remove" : open ? (d.price ? "Add" : "Claim") : "Locked";
      button.disabled = !open && !have;
      button.setAttribute("aria-label", `${button.textContent} ${d.title}`);
      row.querySelector(".hcp-deal__lock u").style.width = Math.min(100, (value * 100) / d.need) + "%";
      row.querySelector(".hcp-deal__lock em").textContent = `Add ${rupees(d.need - value)} more`;
    }

    /* an undiscounted line shows its price plainly, which also leaves room for the controls */
    for (const price of items.querySelectorAll(".habit-cart-line__prices b")) {
      const plain = /^M\.R\.P\s*([\d,]+(\.\d+)?)$/.exec(price.textContent.trim());
      if (plain) price.textContent = "₹" + Math.round(Number(plain[1].replace(/,/g, ""))).toLocaleString("en-IN");
    }

    /* a gift reads as free, not as a zero price */
    for (const d of [...D.deals.filter((x) => !x.price), ...gifts, ...(D.pointsGift ? [D.pointsGift] : [])]) {
      const mine = items.querySelector(`[data-habit-cart-line^="${d.id}"]`)?.closest(".habit-cart-line");
      const price = mine?.querySelector(".habit-cart-line__prices b");
      if (price) price.textContent = "Free";
    }

    /* the theme's subscribe wording, said in fewer words */
    const offer = drawer.querySelector("[data-habit-cart-offer]");
    if (offer && !offer.hidden) {
      const amount = /[\d,]+(\.\d+)?/.exec(offer.querySelector("h3").textContent);
      if (amount) offer.querySelector("h3").textContent = `Save ₹${Math.round(Number(amount[0].replace(/,/g, ""))).toLocaleString("en-IN")} with monthly delivery`;
      offer.querySelector("p").textContent = "Skip or cancel anytime";
      offer.querySelector("button").textContent = "Switch";
    }
    for (const label of items.querySelectorAll(".habit-cart-subscription")) {
      const text = label.querySelector("span");
      const amount = /₹\s?([\d,]+(\.\d+)?)/.exec(text.textContent);
      if (label.querySelector("input").checked) text.textContent = "Delivered monthly";
      else if (amount) text.textContent = `Monthly: save ₹${Math.round(Number(amount[1].replace(/,/g, "")))}`;
    }

    const full = cart.items.reduce((s, i) => s + Math.max((i.compare_at_price || 0) * i.quantity, i.original_line_price), 0);
    const saved = full - cart.total_price;
    bill.hidden = empty;
    bill.innerHTML = `<div><dt>Items at full price</dt><dd>${rupees(full)}</dd></div>${
      saved > 0 ? `<div class="is-save"><dt>You save</dt><dd>−${rupees(saved)}</dd></div>` : ""}
      <div><dt>Delivery</dt><dd>${shipped ? "<em>Free</em>" : "Added at checkout"}</dd></div>
      <div class="is-pay"><dt>To pay${shipped ? "" : ", before delivery"}</dt><dd>${rupees(cart.total_price)}</dd></div>
      <p>Prices include GST. UPI, cards and cash on delivery.</p>`;
  }

  const refresh = () => readCart().then(draw).catch(() => {});
  const changed = () => {
    window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
    window.dispatchEvent(new CustomEvent("habit:cart-updated"));
    /* the theme redraws its lines only when the cart is opened: ask for that, keeping the scroll */
    if (!drawer.classList.contains("is-open")) return;
    const at = body.scrollTop;
    document.activeElement?.blur();
    window.dispatchEvent(new CustomEvent("habit:cart-open"));
    setTimeout(() => { body.scrollTop = at; }, 500);
  };

  let busy = false;
  dealList.addEventListener("click", async (e) => {
    const button = e.target.closest("button");
    if (!button || busy) return;
    busy = true;
    const id = Number(button.closest("[data-deal]").dataset.deal);
    try {
      const cart = await readCart();
      const line = cart.items.findIndex((i) => i.variant_id === id) + 1;
      if (line) await post("cart/change.js", { line, quantity: 0 });
      else await post("cart/add.js", { items: [{ id, quantity: 1, properties: { _habit_deal: "cart" } }] });
      changed();
    } catch {
      button.textContent = "Try again";
    }
    busy = false;
  });

  /* one coupon per order: putting one on takes the others off, and its free line with it */
  async function setCoupon(code) {
    const cart = await readCart();
    const mine = coupons.map((c) => c.code);
    const keep = (cart.discount_codes || []).map((d) => d.code).filter((c) => /^HABITHAMPER/i.test(c));
    for (let line = cart.items.length; line > 0; line--) {
      if (gifts.some((g) => g.id === cart.items[line - 1].variant_id)) await post("cart/change.js", { line, quantity: 0 });
    }
    const others = (cart.discount_codes || []).map((d) => d.code).filter((c) => !mine.includes(c) && !keep.includes(c));
    const wanted = code ? [code] : [];
    await post("cart/update.js", { discount: [...keep, ...(mine.includes(code) ? [] : others), ...wanted].join(",") });
    const gift = coupons.find((c) => c.code === code)?.gift;
    if (gift) await post("cart/add.js", { items: [{ id: gift.id, quantity: 1, properties: { _habit_deal: code } }] });
    const after = await readCart();
    changed();
    return after;
  }
  const noteLine = () => extras.querySelector(".hcp-code");
  async function enter(code) {
    try {
      const after = await setCoupon(code);
      const ok = (after.discount_codes || []).some((d) => d.code === code && d.applicable);
      const known = coupons.find((c) => c.code === code);
      noteLine().textContent = ok ? `${code} applied ✓`
        : known ? `${code} is saved. It works once the cart meets its terms.` : `${code} is not a code we recognise.`;
    } catch {
      noteLine().textContent = "That did not go through. Try again.";
    }
  }

  extras.querySelector(".hcp-offers").addEventListener("click", async (e) => {
    const copy = e.target.closest("[data-copy]");
    if (copy) {
      const code = copy.dataset.copy;
      extras.querySelector("input[name=code]").value = code;
      try { await navigator.clipboard.writeText(code); } catch { /* the box below is already filled */ }
      copy.querySelector("span").textContent = "Copied ✓";
      setTimeout(() => { copy.querySelector("span").textContent = code; }, 1600);
      noteLine().textContent = `${code} copied. It is in the box below too.`;
      return;
    }
    const apply = e.target.closest("[data-apply]");
    if (!apply || busy) return;
    if (apply.dataset.see) { location.href = apply.dataset.see; return; }
    busy = true;
    if (apply.textContent === "Remove") { await setCoupon("").catch(() => {}); noteLine().textContent = ""; }
    else await enter(apply.dataset.apply);
    busy = false;
  });
  extras.querySelector("form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const code = e.target.code.value.trim().toUpperCase();
    if (!code || busy) return;
    busy = true;
    await enter(code);
    busy = false;
  });

  /* the theme redraws its lines on every change: follow it */
  let wait = 0;
  const soon = () => { clearTimeout(wait); wait = setTimeout(refresh, 80); };
  new MutationObserver(soon).observe(items, { childList: true });
  window.addEventListener("habit:cart-updated", soon);
  refresh();
})();
