/* The empty side cart (hec-). It looks and behaves like the filled one: the same reward bar on top,
   then the way to the shop and three ready boxes, then the filled cart's own sections (checkout-only
   deals, the Club card, Complete your mix), borrowed as they are. Each box opens its kit page and has
   its own counter; nothing is picked for the shopper. Every price, threshold and discount comes from
   HABIT_CART, so it can only promise what the cart really does. Runs after cartlite.
   PROPOSALS for the owner: the three boxes (PICKS) and their names. */
(() => {
  const D = window.HABIT_CART;
  const drawer = document.getElementById("HabitCartDrawer");
  if (!D || !D.mix || !drawer) return;
  const body = drawer.querySelector(".habit-cart-drawer__body");
  const extras = body && body.querySelector(".hcp-extras");
  if (!extras) return;

  const base = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  const readCart = () => fetch(base + "cart.js", { headers: { Accept: "application/json" }, cache: "no-store" }).then((r) => r.json());
  const product = (name) => D.mix.find((m) => m.name === name);
  const offFor = (count) => ([...D.tiers].reverse().find(([n]) => count >= n) || [0, 0])[1];

  const PICKS = [
    { key: "day", name: "The Full Day", url: "/habit-updated/pages/kits/full-day/", items: ["Golden Elixir", "Hibiscus", "Kanji, 6 bottles"] },
    { key: "duo", name: "Warm + Gut", url: "/habit-updated/pages/kits/warm-and-gut/", items: ["Golden Elixir", "Kanji, 6 bottles"] },
    { key: "one", name: "Just one to start", url: "/habit-updated/products/golden-elixir-jar-50g", items: ["Golden Elixir"] },
  ].map((p) => {
    const list = p.items.map(product);
    if (list.some((m) => !m)) return null;
    const off = offFor(list.length);
    const value = list.reduce((s, m) => s + Math.round((m.price * (100 - off)) / 100), 0);
    const mrp = list.reduce((s, m) => s + m.mrp, 0);
    return { ...p, list, off, value, mrp, percent: Math.round((1 - value / mrp) * 100) };
  }).filter(Boolean);
  if (!PICKS.length) return;

  /* the same checkpoints as the filled cart's bar */
  const MARKS = [
    { need: D.freeAt, tag: "Free ship", label: "free delivery", icon: "🚚" },
    ...D.deals.map((d) => ({ need: d.need, tag: d.short, label: d.price ? `the ${d.short}` : "a free Blue Rose jar", icon: d.price ? "🏷️" : "🎁" })),
    ...D.tiers.filter(([n]) => n !== 7).map(([n, off]) => ({ count: true, need: n, tag: `${off}% off`, label: `${off}% off`, icon: "%" })),
  ];
  const spend = MARKS.filter((m) => !m.count);
  const unlocks = (value) => spend.filter((m) => value >= m.need).length;
  const extraWorth = D.deals.reduce((s, d) => s + d.was - d.price, 0);

  /* how many of each box are picked: none until they tap Add */
  const qty = Object.fromEntries(PICKS.map((p) => [p.key, 0]));
  /* what the picked boxes cost together: the multi-buy discount counts every item in them */
  function picked() {
    const lines = new Map();
    for (const p of PICKS) {
      if (!qty[p.key]) continue;
      for (const m of p.list) lines.set(m.id, { m, n: (lines.get(m.id)?.n || 0) + qty[p.key] });
    }
    const all = [...lines.values()];
    const count = all.reduce((s, l) => s + l.n, 0);
    const off = offFor(count);
    const value = all.reduce((s, l) => s + l.m.price * l.n - Math.round((l.m.price * l.n * off) / 100), 0);
    return { lines: all, boxes: Object.values(qty).reduce((s, n) => s + n, 0), count, value };
  }

  const shop = document.createElement("div");
  shop.className = "hec";
  shop.hidden = true;
  shop.innerHTML = `
    <section class="hec-hero" aria-label="Rewards waiting for you">
      <p class="hec-verdict" aria-live="polite"></p>
      <div class="hcl-bar"><i><u></u></i><ol></ol></div>
    </section>

    <a class="hec-shop" href="/habit-updated/collections/all"><span><b>Shop all blends</b><small>Brew · Stir · Kanji</small></span><i aria-hidden="true">→</i></a>

    <section class="hec-picks">
      <h4>Unlock them in one tap</h4>
      <ul>${PICKS.map((p) => `
        <li class="hec-pick" data-box="${p.key}">
          <a class="hec-pick__link" href="${p.url}">
            <span class="hec-pick__text"><b>${p.name} <i aria-hidden="true">›</i></b><small>${p.list.map((m) => m.name.replace(", 6 bottles", " ×6")).join(" + ")}</small>
              <span class="hec-price"><strong>${rupees(p.value)}</strong><s>${rupees(p.mrp)}</s><em>${p.percent}% OFF</em></span></span>
            <span class="hec-pics" aria-hidden="true">${p.list.map((m) => `<img src="${m.img}" alt="" width="46" height="46" loading="lazy">`).join("")}</span>
          </a>
          <span class="hec-foot">
            <span class="hec-gets">${unlocks(p.value) === spend.length ? `Unlocks all ${spend.length} rewards` : `Unlocks ${unlocks(p.value)} of ${spend.length} rewards`}${p.off ? ` + ${p.off}% off` : ""}</span>
            <button type="button" class="hec-add" data-step="1" aria-label="Add ${p.name}">Add</button>
            <span class="hec-has" hidden>
              <button type="button" class="hec-remove" data-step="0" aria-label="Remove ${p.name}">Remove</button>
              <span class="hec-qty" role="group" aria-label="${p.name} quantity"><button type="button" data-step="-1" aria-label="One less ${p.name}">−</button><output aria-live="polite">0</output><button type="button" data-step="1" aria-label="One more ${p.name}">+</button></span>
            </span>
          </span>
        </li>`).join("")}</ul>
    </section>

    <div class="hec-slot"></div>

    <a class="hec-all" href="/habit-updated/collections/all">See all blends →</a>

    <div class="hec-go" hidden>
      <button type="button" data-add-pick></button>
      <p>Your 10-minute deal window starts with your first item</p>
    </div>`;
  body.append(shop);
  const $ = (s) => shop.querySelector(s);

  /* filled the way the filled cart fills it: won rewards first, then the closest ones */
  function drawBar(value, count) {
    const list = MARKS.map((m) => ({ ...m, has: m.count ? count : value, share: Math.min(1, (m.count ? count : value) / m.need) }))
      .sort((x, y) => (y.share === 1) - (x.share === 1) || (x.share === 1 ? x.count - y.count || x.need - y.need : y.share - x.share));
    const won = list.filter((m) => m.share === 1).length;
    const next = list[won];
    const at = (n) => (n < 0 ? 0 : (n + 0.5) / list.length);
    $(".hcl-bar u").style.width = `${Math.round((next ? at(won - 1) + (at(won) - at(won - 1)) * next.share : 1) * 100)}%`;
    $(".hcl-bar ol").innerHTML = list.map((m, n) =>
      `<li class="${m.share === 1 ? "is-on" : n === won ? "is-next" : ""}"><span aria-hidden="true">${m.share === 1 ? "✓" : m.icon}</span><b>${m.tag}</b><small>${m.count ? `${m.need} items` : rupees(m.need)}</small></li>`).join("");
    $(".hec-verdict").innerHTML = !count ? `Your cart is empty. Add a box to unlock <b>${rupees(extraWorth)} in extras</b>`
      : !next ? "<b>Every reward is yours 🎉</b>"
      : next.count ? `Add <b>${next.need - next.has} more item${next.need - next.has > 1 ? "s" : ""}</b> to get <b>${next.label}</b>`
      : `Add <b>${rupees(next.need - next.has)}</b> to get <b>${next.label}</b>`;
  }

  function drawPick() {
    const { boxes, count, value } = picked();
    for (const li of shop.querySelectorAll("[data-box]")) {
      const q = qty[li.dataset.box];
      li.classList.toggle("is-in", q > 0);
      li.querySelector(".hec-add").hidden = q > 0;
      li.querySelector(".hec-gets").hidden = q > 0;
      li.querySelector(".hec-has").hidden = !q;
      li.querySelector("output").textContent = q;
    }
    drawBar(value, count);
    $(".hec-go").hidden = !boxes;
    $("[data-add-pick]").innerHTML = `<span>Add ${boxes} box${boxes > 1 ? "es" : ""} to cart</span><b>${rupees(value)} →</b>`;
  }

  /* the deals, the Club card and the suggestions are the real ones: borrow them while the cart is empty */
  let home = null;
  function borrow(empty) {
    if (empty && !home) {
      home = document.createComment("cart extras");
      extras.before(home);
      $(".hec-slot").append(extras);
    } else if (!empty && home) {
      home.replaceWith(extras);
      home = null;
    }
  }

  function draw(cart) {
    const empty = !cart.item_count;
    if (empty && shop.hidden) body.scrollTop = 0;
    shop.hidden = !empty;
    drawer.classList.toggle("hec-on", empty);
    borrow(empty);
  }

  const refresh = () => readCart().then(draw).catch(() => {});
  let busy = false;
  /* true once the boxes are really in the cart */
  async function add(rows, button) {
    if (busy) return false;
    busy = true;
    button.disabled = true;
    let ok = false;
    try {
      const res = await fetch(base + "cart/add.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ items: rows }) });
      if (!res.ok) throw new Error("add failed");
      ok = true;
      if (navigator.vibrate && navigator.userActivation?.hasBeenActive) navigator.vibrate(12);
      document.activeElement?.blur();
      window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
      window.dispatchEvent(new CustomEvent("habit:cart-updated"));
      window.dispatchEvent(new CustomEvent("habit:cart-open"));
      body.scrollTop = 0;
      setTimeout(refresh, 500);
    } catch {
      button.textContent = "That did not go through. Tap again";
    }
    button.disabled = false;
    busy = false;
    return ok;
  }

  shop.addEventListener("click", async (e) => {
    const step = e.target.closest("[data-step]");
    if (step) {
      const li = step.closest("[data-box]");
      const key = li.dataset.box;
      const by = Number(step.dataset.step); /* 0 is Remove */
      qty[key] = by ? Math.max(0, Math.min(9, qty[key] + by)) : 0;
      drawPick();
      /* the button that was tapped may have just been swapped out: keep the keyboard on this box */
      if (step.closest("[hidden]") || step.hidden) li.querySelector(qty[key] ? '.hec-qty [data-step="1"]' : ".hec-add").focus({ preventScroll: true });
      return;
    }
    const go = e.target.closest("[data-add-pick]");
    if (go && await add(picked().lines.map((l) => ({ id: l.m.id, quantity: l.n })), go)) {
      for (const key in qty) qty[key] = 0;
      drawPick();
    }
  });

  let wait = 0;
  const soon = () => { clearTimeout(wait); wait = setTimeout(refresh, 120); };
  const items = drawer.querySelector("[data-habit-cart-items]");
  if (items) new MutationObserver(soon).observe(items, { childList: true });
  new MutationObserver(() => { if (drawer.classList.contains("is-open")) soon(); }).observe(drawer, { attributes: true, attributeFilter: ["class"] });
  window.addEventListener("habit:cart-updated", soon);
  drawPick();
  refresh();
})();
