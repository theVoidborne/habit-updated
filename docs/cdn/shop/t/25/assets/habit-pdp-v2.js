/* HABIT product page v2 (local MVP). Reads #pdp2-data, drives packs, sticky bar, rails, tabs.
   Cart calls are the standard Shopify Ajax API (/cart/add.js, /cart/change.js, /cart.js), so the
   same script works on the real store; the theme's drawer opens via the "habit:cart-open" event. */
(() => {
  const root = document.querySelector("[data-pdp2]");
  const dataEl = document.getElementById("pdp2-data");
  if (!root || !dataEl) return;
  const D = JSON.parse(dataEl.textContent);
  document.body.classList.add("pdp2-page");

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  /* ?pack=12 (from the Kanji landing page cards) opens the page with that pack already chosen */
  const asked = Number(new URLSearchParams(location.search).get("pack"));
  const state = { variant: D.variants[0], pack: D.packs.find((p) => p.n === asked) || D.packs.find((p) => p.default) || D.packs[0], cartTotal: 0, cartQty: 0 };

  /* ---------- price maths (all from real variant prices; offers from the brand book) ---------- */
  const packLine = (pack, variant) => {
    if (pack.via) { // a pack sold as N of another live product (Kanji: multiples of the 6-bottle pack)
      const o = D.extra[pack.via[0]], k = pack.via[1], total = o.price * k, compare = (o.compare || o.price) * k;
      const props = { Pack: pack.label, ...(pack.delivery ? { Delivery: pack.delivery } : {}) };
      return { id: o.id, qty: k, bottles: pack.n, props, total, compare: compare > total ? compare : 0, image: D.image, title: o.title };
    }
    const v = pack.variant ? D.extra[pack.variant] : variant;
    const qty = pack.variant ? 1 : pack.n;
    const unit = v.price, mrp = v.compare || v.price;
    let total = unit * qty, compare = mrp * qty;
    if (pack.box_off) total = Math.min(total, Math.round(mrp * qty * (1 - pack.box_off)));
    /* multi-buy packs: priced as the cart prices them, struck against today's price */
    if (D.ladder && pack.off != null) {
      total = unit * qty - Math.round((unit * qty * pack.off) / 100);
      compare = pack.off ? unit * qty : 0;
      const props = pack.off ? { _habit_hamper: "pdp", Pack: pack.label } : undefined;
      return { id: v.id, qty, props, total, compare, image: v.image || D.image, title: v.title };
    }
    return { id: v.id, qty, total, compare: compare > total ? compare : 0, image: v.image || D.image, title: v.title };
  };
  const pctOff = (l) => (l.compare ? Math.round((1 - l.total / l.compare) * 100) : 0);

  /* ---------- gallery ---------- */
  const track = $(".pdp2-gallery__track", root);
  if (track) {
    const slides = $$(".pdp2-gallery__slide", track);
    const dots = $$(".pdp2-gallery__dots button", root);
    const count = $(".pdp2-gallery__count", root);
    const thumbs = $$(".pdp2-gallery__thumbs button", root);
    const prog = $(".pdp2-gallery__bar i", root);
    // one slide's width plus gap: equals the track width on laptops, less on phones where the next image peeks
    const step = () => (slides.length > 1 ? slides[1].offsetLeft - slides[0].offsetLeft : track.clientWidth) || 1;
    const go = (n) => track.scrollTo({ left: n * step(), behavior: "smooth" });
    thumbs.forEach((t, n) => t.addEventListener("click", () => go(n)));
    const onScroll = () => {
      const i = Math.min(slides.length - 1, Math.round(track.scrollLeft / step()));
      dots.forEach((d, n) => d.classList.toggle("is-on", n === i));
      thumbs.forEach((t, n) => t.classList.toggle("is-on", n === i));
      if (prog) { prog.style.width = 100 / slides.length + "%"; prog.style.marginLeft = (100 / slides.length) * i + "%"; }
      if (count) count.textContent = `${i + 1} / ${slides.length}`;
      slides.forEach((s, n) => { const v = $("video", s); if (v) n === i ? v.play().catch(() => {}) : v.pause(); });
    };
    track.addEventListener("scroll", () => requestAnimationFrame(onScroll), { passive: true });
    dots.forEach((d, n) => d.addEventListener("click", () => go(n)));
    onScroll();
  }

  /* ---------- formats + packs ---------- */
  const packsEl = $(".pdp2-packs", root);
  const renderPacks = () => {
    $$(".pdp2-pack", packsEl).forEach((btn) => {
      const pack = D.packs[+btn.dataset.pack];
      const l = packLine(pack, state.variant);
      $(".pdp2-pack__price", btn).textContent = rupees(l.total);
      $("s", btn).textContent = l.compare ? rupees(l.compare) : "";
      const save = $(".pdp2-pack__save", btn);
      save.textContent = D.ladder ? (l.compare ? `Save ${rupees(l.compare - l.total)}` : pack.note || "") : pctOff(l) ? `${pctOff(l)}% OFF` : pack.note || "";
      const badge = $(".pdp2-pack__badge", btn);
      if (badge && !pack.badge) badge.textContent = pctOff(l) ? `${pctOff(l)}% OFF` : "";
      if (badge) badge.hidden = !badge.textContent;
      // Per-serve price (Earthful ₹/g, The Whole Truth ₹/kg): only where the serves per pack are known.
      const u = (D.units || {})[pack.variant ? "" : state.variant.title] || (D.units || {})["*"];
      let unit = $(".pdp2-pack__unit", btn);
      if (!unit) { unit = document.createElement("span"); unit.className = "pdp2-pack__unit"; $(".pdp2-pack__price", btn).after(unit); }
      const serves = u && !pack.variant ? u[0] * (l.bottles || l.qty) : 0;
      unit.textContent = serves ? `₹${(l.total / 100 / serves).toFixed(l.total / 100 / serves < 100 ? 1 : 0).replace(/\.0$/, "")} / ${u[1]}` : "";
      btn.classList.toggle("is-on", pack === state.pack);
      btn.setAttribute("aria-pressed", pack === state.pack);
    });
  };
  $$(".pdp2-formats button", root).forEach((b) => b.addEventListener("click", () => {
    state.variant = D.variants.find((v) => String(v.id) === b.dataset.variant);
    $$(".pdp2-formats button", root).forEach((x) => x.classList.toggle("is-on", x === b));
    renderPacks(); renderSelection();
  }));
  $$(".pdp2-pack", root).forEach((b) => b.addEventListener("click", () => {
    state.pack = D.packs[+b.dataset.pack]; renderPacks(); renderSelection();
  }));

  /* ---------- "there is more to the right": arrows, progress, a count and one gentle nudge ---------- */
  if (packsEl) {
    const cards = $$(".pdp2-pack", packsEl);
    const more = document.createElement("div");
    more.className = "pdp2-more";
    more.innerHTML = '<button type="button" data-dir="-1" aria-label="Earlier packs">‹</button>' +
      '<div><i><b></b></i><span></span></div><button type="button" data-dir="1" aria-label="More packs">›</button>';
    packsEl.after(more);
    const [prev, next] = $$("button", more);
    const thumb = $("i b", more), label = $("span", more);
    const stride = () => (cards.length > 1 ? cards[1].offsetLeft - cards[0].offsetLeft : packsEl.clientWidth);
    const update = () => {
      const max = packsEl.scrollWidth - packsEl.clientWidth;
      more.hidden = max <= 8;
      const atEnd = packsEl.scrollLeft >= max - 8, atStart = packsEl.scrollLeft <= 8;
      packsEl.classList.toggle("has-more", max > 8 && !atEnd);
      if (max <= 8) return;
      prev.disabled = atStart; next.disabled = atEnd;
      const view = packsEl.clientWidth / packsEl.scrollWidth;
      thumb.style.width = view * 100 + "%";
      thumb.style.marginLeft = (1 - view) * Math.min(1, packsEl.scrollLeft / max) * 100 + "%";
      const edge = packsEl.getBoundingClientRect().right;
      const hidden = cards.filter((c) => { const r = c.getBoundingClientRect(); return r.left + r.width * 0.7 > edge; }).length;
      label.textContent = hidden ? `Swipe · ${hidden} more pack${hidden > 1 ? "s" : ""}` : `All ${cards.length} packs seen`;
    };
    [prev, next].forEach((b) => b.addEventListener("click", () => packsEl.scrollBy({ left: +b.dataset.dir * stride(), behavior: "smooth" })));
    packsEl.addEventListener("scroll", () => requestAnimationFrame(update), { passive: true });
    addEventListener("resize", update);
    setTimeout(update, 0); addEventListener("load", update);
    // once, when the packs first come into view: slide a little and come back
    let touched = false;
    ["pointerdown", "touchstart", "wheel"].forEach((e) => packsEl.addEventListener(e, () => (touched = true), { passive: true }));
    if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const seen = new IntersectionObserver(([e]) => {
        if (!e.isIntersecting) return;
        seen.disconnect();
        if (touched || packsEl.scrollLeft > 4 || packsEl.scrollWidth - packsEl.clientWidth <= 8) return;
        packsEl.style.scrollSnapType = "none";
        setTimeout(() => packsEl.scrollTo({ left: 64, behavior: "smooth" }), 350);
        setTimeout(() => { if (!touched) packsEl.scrollTo({ left: 0, behavior: "smooth" }); }, 950);
        setTimeout(() => (packsEl.style.scrollSnapType = ""), 1600);
      }, { threshold: 0.8 });
      seen.observe(packsEl);
    }
  }

  /* ---------- selection → hero price, CTA, sticky bar, shipping strip ---------- */
  const bar = $(".pdp2-bar");
  /* Phone footer works like the live site: Add to cart first, then a quantity box for that cart line. */
  const phone = matchMedia("(max-width:989px)");
  const lineOf = (l) => (state.items || []).find((i) => i.variant_id === l.id);
  const packsInCart = (l) => { const i = lineOf(l); return i ? Math.floor(i.quantity / l.qty) : 0; };
  const renderSelection = () => {
    const l = packLine(state.pack, state.variant);
    const off = pctOff(l);
    const hp = $(".pdp2-price", root);
    if (hp) {
      // Bottle packs (Kanji): headline is the chosen pack's price per bottle, struck against the single-bottle MRP.
      const perBottle = !!l.bottles;
      const u = perBottle ? { total: l.total / l.bottles, compare: l.compare / l.bottles } : packLine({ n: 1 }, state.variant);
      $("b", hp).textContent = rupees(u.total);
      if (perBottle) $("b", hp).insertAdjacentHTML("beforeend", '<span class="pdp2-price__per"> / bottle</span>');
      $("s", hp).textContent = u.compare ? "MRP " + rupees(u.compare) : "";
      $("em", hp).textContent = pctOff(u) ? `${pctOff(u)}% OFF` : "";
      $("em", hp).hidden = !pctOff(u);
    }
    $$("[data-pdp2-add]:not([data-pdp2-bar-add])").forEach((b) => { if (!b.classList.contains("is-added")) b.innerHTML = `Add to cart <small>· ${rupees(l.total)}</small>`; });
    if (bar) {
      const inCart = phone.matches ? packsInCart(l) : 0;
      const q = phone.matches ? 1 : state.barQty || 1;
      bar.classList.toggle("has-line", inCart > 0);
      $(".pdp2-bar__thumb", bar).src = l.image;
      const nm = $("[data-pdp2-bar-name]", bar);
      const fmt = state.pack.variant || D.variants.length < 2 ? "" : " · " + state.variant.title;
      nm.textContent = `${nm.dataset.title} · ${state.pack.label}${fmt}`;
      $(".pdp2-bar__price b", bar).textContent = rupees(l.total * q);
      $(".pdp2-bar__price s", bar).textContent = l.compare ? rupees(l.compare * q) : "";
      const em = $(".pdp2-bar__price em", bar); em.textContent = off ? `${off}% off` : ""; em.hidden = !off;
      $("[data-pdp2-qty]", bar).textContent = inCart || q;
      $('[data-qty="-1"]', bar).classList.toggle("is-min", !inCart && q <= 1);
    }
    renderStrip(l);
  };
  const renderStrip = (l = packLine(state.pack, state.variant)) => {
    const pts = window.HabitPoints ? window.HabitPoints.earnFor(l.total) : Math.floor((l.total / 100) * (D.points_per_rupee || 0));
    const withSel = state.cartTotal + (state.cartQty ? 0 : l.total * (state.barQty || 1));
    const gap = D.free_ship - withSel;
    const pct = Math.min(100, Math.round((withSel / D.free_ship) * 100));
    const strip = $(".pdp2-bar__strip");
    const ship = $(".pdp2-ship i", root);
    const shipTxt = $("[data-pdp2-ship-text]", root);
    const ptsTxt = $("[data-pdp2-points]", root);
    if (ptsTxt) ptsTxt.textContent = pts;
    if (ship) ship.style.width = Math.min(100, (withSel / D.free_ship) * 100) + "%";
    if (ship) ship.closest(".pdp2-perks").classList.toggle("is-done", gap <= 0);
    /* tapping anywhere else closes the points explainer */
    const info = $(".pdp2-pts", root);
    if (info && !info.dataset.bound) { info.dataset.bound = "1"; document.addEventListener("click", (e) => { if (!info.contains(e.target)) info.open = false; }); }
    if (D.ladder) return ladderStrip(l, strip);
    if (shipTxt) shipTxt.textContent = gap > 0 ? `Add ${rupees(gap)} more for free shipping` : "Free shipping unlocked on this order";
    if (strip) {
      strip.classList.toggle("is-done", gap <= 0);
      // goal in sight: one line and a filling bar, nothing else competing with the button
      strip.style.setProperty("--p", pct + "%");
      strip.innerHTML = gap > 0 ? `<span><b>${rupees(gap)}</b> more for free shipping</span>` : `<span><b>✓ Free shipping</b> unlocked</span>`;
    }
  };

  /* Two goals, in plain words: free delivery (green) and the multi-buy discount (the crimson to orange
     tiered bar). Counted on what is in the cart plus the pack now selected. */
  function ladderStrip(l, strip) {
    const STEPS = [[3, 10], [5, 15], [7, 18], [8, 20]];
    const slot = 100 / STEPS.length;
    const inLine = phone.matches && packsInCart(l) > 0; /* the phone footer then edits that cart line */
    const adding = inLine ? 0 : l.qty * (state.barQty || 1);
    const mine = state.cartCount || 0;
    const n = mine + adding;
    const value = state.cartTotal + (inLine ? 0 : l.total * (state.barQty || 1));
    const gap = D.free_ship - value;
    const now = [...STEPS].reverse().find(([need]) => n >= need);
    const next = STEPS.find(([need]) => n < need);
    const done = next ? STEPS.indexOf(next) : STEPS.length;
    const from = done ? STEPS[done - 1][0] : 0;
    const start = done ? (done - 1) * slot + slot / 2 : 0;
    const fill = !next ? 100 : start + (done * slot + slot / 2 - start) * ((n - from) / (next[0] - from));
    const items = (k) => `${k} item${k > 1 ? "s" : ""}`;
    const more = next ? next[0] - n : 0;
    const headline = !next ? "<em>✓ 20% OFF unlocked.</em> That is our biggest saving"
      : now ? `<em>✓ ${now[1]}% OFF unlocked.</em> Add ${more} more for <b>${next[1]}% OFF</b>`
      : `Add ${more} more item${more > 1 ? "s" : ""} and get <b>${next[1]}% OFF</b>`;
    const unit = l.total / (1 - (state.pack.off || 0) / 100) / l.qty; /* today's price of one */
    const example = next ? `${next[0]} of these: ${rupees(unit * next[0] * (1 - next[1] / 100))}, you save ${rupees((unit * next[0] * next[1]) / 100)}.`
      : `You save ${rupees(l.compare ? l.compare - l.total : 0)} on this pack.`;
    const counting = mine && adding ? `${items(mine)} in your cart + ${adding} selected = ${items(n)}.` : mine ? `${items(mine)} in your cart.` : `${items(n)} selected.`;
    const rail = () => `<div class="pdp2-tier"><ol>${STEPS.map(([need, off]) => `<li class="${n >= need ? "is-on" : next && need === next[0] ? "is-next" : ""}">
      <button type="button" data-tier="${need}" aria-label="${off}% off at ${need} items"><b>${off}% OFF</b><i>${n >= need ? "✓" : need}</i><small>${need}${need === 8 ? "+" : ""} items</small></button></li>`).join("")}</ol>
      <span class="pdp2-tier__rail" aria-hidden="true"><u style="width:${fill}%"></u></span></div>`;
    const delivery = gap > 0 ? `Add <b>${rupees(gap)}</b> more for FREE delivery` : "<em>FREE delivery unlocked</em>";
    const deliveryFill = Math.min(100, (value / D.free_ship) * 100);

    const perks = $(".pdp2-perks", root);
    if (perks) {
      let box = $(".pdp2-goals", perks);
      if (!box) {
        $("[data-pdp2-ship-text]", perks)?.closest("div").remove();
        $(".pdp2-ship", perks)?.remove();
        box = document.createElement("section");
        box.className = "pdp2-goals";
        box.setAttribute("aria-live", "polite");
        perks.prepend(box);
      }
      box.innerHTML = `<div class="pdp2-free${gap > 0 ? "" : " is-done"}"><p><i aria-hidden="true">✓</i><span>${delivery}</span></p><span class="pdp2-free__bar"><u style="width:${deliveryFill}%"></u></span></div>
        <div class="pdp2-off"><p>${headline}</p>${rail()}<small>${counting} ${example} Mix any HABIT products.</small></div>`;
    }
    if (strip) {
      /* slim: FREE delivery in green, then the items to the next discount; one quarter of the bar per step */
      const goal = !next ? "<em>20% OFF unlocked</em>" : `Add <b>${more} item${more > 1 ? "s" : ""}</b> for <b>${next[1]}% OFF</b>`;
      const say = gap > 0 ? `Add <b>${rupees(gap)}</b> for FREE delivery` : `<em>✓ FREE delivery</em>${now ? ` <em>✓ ${now[1]}% OFF</em>` : ""}<span aria-hidden="true"> · </span>${now && next ? `<b>${more} more</b> for <b>${next[1]}%</b>` : goal}`;
      const quarters = !next ? 100 : (done + (n - from) / (next[0] - from)) * slot;
      strip.classList.add("is-ladder");
      strip.innerHTML = `<p>${say}</p><span class="pdp2-slim" aria-hidden="true"><u style="width:${quarters}%"></u>${
        STEPS.slice(1).map((step, i) => `<i style="left:${(i + 1) * slot}%"></i>`).join("")}</span>`;
    }
    if (!root.dataset.tiers) {
      root.dataset.tiers = "1";
      /* tap a step to pick the pack that reaches it */
      document.addEventListener("click", (e) => {
        const step = e.target.closest("[data-tier]");
        if (!step) return;
        const pack = D.packs.find((p) => p.n >= Number(step.dataset.tier));
        if (!pack) return;
        state.pack = pack; state.barQty = 1; renderPacks(); renderSelection();
      });
    }
  }

  /* ---------- cart ---------- */
  const syncCart = async () => {
    const c = await fetch("/habit-updated/cart.js", { headers: { Accept: "application/json" } }).then((r) => r.json());
    const l = packLine(state.pack, state.variant);
    const line = c.items.find((i) => i.variant_id === l.id);
    state.cartTotal = window.HABIT_CART?.shipValue ? window.HABIT_CART.shipValue(c) : c.total_price; state.cartQty = line ? line.quantity : 0; state.items = c.items;
    state.cartCount = c.items.filter((i) => !i.selling_plan_allocation && !(i.variant_id >= 990000000000 && i.variant_id < 1000000000000)).reduce((s, i) => s + i.quantity, 0);
    $$("[data-cart-count], .cart-n, #cartN").forEach((n) => (n.textContent = c.item_count));
    renderSelection();
    return c;
  };
  const addItems = async (items, btn) => {
    if (btn) { btn.disabled = true; btn.dataset.label = btn.innerHTML; btn.textContent = "Adding…"; }
    const r = await fetch("/habit-updated/cart/add.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ items }) });
    if (btn) {
      btn.disabled = false;
      if (r.ok) { btn.classList.add("is-added"); btn.textContent = "Added ✓"; setTimeout(() => { btn.classList.remove("is-added"); btn.innerHTML = btn.dataset.label; renderSelection(); }, 1600); }
      else btn.innerHTML = btn.dataset.label;
    }
    if (r.ok && D.ladder && items.some((i) => i.properties && i.properties._habit_hamper)) {
      await fetch("/habit-updated/cart/update.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ discount: "HABITHAMPER3,HABITHAMPER5,HABITHAMPER7,HABITHAMPER8" }) });
    }
    await syncCart();
    if (r.ok) setTimeout(() => window.dispatchEvent(new CustomEvent("habit:cart-open")), 450);
  };
  $$("[data-pdp2-add]").forEach((b) => b.addEventListener("click", () => {
    const l = packLine(state.pack, state.variant);
    const q = b.hasAttribute("data-pdp2-bar-add") ? state.barQty || 1 : 1;
    addItems([{ id: l.id, quantity: l.qty * q, properties: l.props }], b);
  }));
  // The Whole Truth: Buy now adds the selection and goes straight to checkout, no drawer.
  $$("[data-pdp2-buy]").forEach((b) => b.addEventListener("click", async () => {
    const l = packLine(state.pack, state.variant);
    b.disabled = true; b.textContent = "One sec…";
    const r = await fetch("/habit-updated/cart/add.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({ items: [{ id: l.id, quantity: l.qty * (state.barQty || 1), properties: l.props }] }) });
    if (r.ok) location.href = "/habit-updated/checkout";
    else { b.disabled = false; b.textContent = "Buy now"; }
  }));
  if (bar) {
    // First screen on phones: buttons only, so the packs and offer box fit. Price joins on scroll.
    const atTop = () => bar.classList.toggle("is-top", scrollY < 240);
    atTop(); addEventListener("scroll", atTop, { passive: true });
    // Earthful: pick how many of the chosen pack, price updates live.
    phone.addEventListener("change", () => renderSelection());
    /* the quantity may have been changed inside the cart drawer */
    let drawerOpen = false;
    new MutationObserver(() => { const now = document.body.classList.contains("habit-cart-open"); if (drawerOpen && !now) syncCart(); drawerOpen = now; }).observe(document.body, { attributes: true, attributeFilter: ["class"] });
    $$("[data-qty]", bar).forEach((b) => b.addEventListener("click", async () => {
      if (bar.classList.contains("has-line")) {
        const l = packLine(state.pack, state.variant), i = lineOf(l);
        await fetch("/habit-updated/cart/change.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ id: i.key, quantity: Math.max(0, i.quantity + +b.dataset.qty * l.qty) }) });
        return syncCart();
      }
      state.barQty = Math.min(20, Math.max(1, (state.barQty || 1) + +b.dataset.qty));
      renderSelection();
    }));
    // Hide only while the in-page Add to cart is on screen (d'you); visible from the first screen otherwise.
    const inPage = $(".pdp2-add", root);
    if (inPage && "IntersectionObserver" in window) {
      new IntersectionObserver(([e]) => bar.classList.toggle("is-hidden", e.isIntersecting), { threshold: 0.6 }).observe(inPage);
    }
  }
  /* chat screenshots: tap to read it full size */
  $$("[data-pdp2-ss]").forEach((b) => b.addEventListener("click", () => {
    const d = document.createElement("dialog");
    d.className = "pdp2-zoom";
    d.appendChild($("img", b).cloneNode());
    d.addEventListener("click", () => d.close());
    d.addEventListener("close", () => d.remove());
    document.body.appendChild(d);
    d.showModal();
  }));

  $$("[data-pdp2-add-all]").forEach((b) => b.addEventListener("click", () => {
    const items = $$("[data-routine-id]", b.closest("section")).map((n) => ({ id: +n.dataset.routineId, quantity: 1 }));
    addItems(items, b);
  }));

  /* ---------- jump nav (Forest Essentials) ---------- */
  const setTop = () => {
    const hdr = $(".hdr") || $("header");
    const h = Math.round(hdr ? Math.max(0, hdr.getBoundingClientRect().bottom) : 64);
    if (h !== setTop.h) { setTop.h = h; document.documentElement.style.setProperty("--pdp2-top", h + "px"); }
  };
  let topTick = 0;
  setTop(); addEventListener("resize", setTop);
  addEventListener("scroll", () => { if (!topTick) topTick = requestAnimationFrame(() => { topTick = 0; setTop(); }); }, { passive: true });
  const jumps = $$(".pdp2-jump a");
  // The pills sit after the marquee and stick under the header from there (pure CSS sticky).

  /* ---------- layered cup fills in when it comes on screen ---------- */
  $$("[data-pdp2-reveal]").forEach((el) => {
    if (!("IntersectionObserver" in window)) return el.classList.add("is-in");
    const o = new IntersectionObserver(([e]) => { if (e.isIntersecting) { el.classList.add("is-in"); o.disconnect(); } }, { threshold: 0.3 });
    o.observe(el);
  });

  jumps.forEach((a) => a.addEventListener("click", (e) => {
    const t = document.getElementById(a.getAttribute("href").slice(1)); if (!t) return;
    e.preventDefault();
    const off = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--pdp2-top")) + 56;
    scrollTo({ top: t.getBoundingClientRect().top + scrollY - off, behavior: "smooth" });
  }));
  if ("IntersectionObserver" in window && jumps.length) {
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (!e.isIntersecting) return;
      jumps.forEach((a) => {
        const on = a.getAttribute("href") === "#" + e.target.id;
        a.classList.toggle("is-on", on);
        // Move only the pill rail sideways; never touch the page's own scroll.
        if (on) { const r = a.parentElement; r.scrollTo({ left: a.offsetLeft - (r.clientWidth - a.offsetWidth) / 2 }); }
      });
    }), { rootMargin: "-45% 0px -50% 0px" });
    jumps.forEach((a) => { const t = document.getElementById(a.getAttribute("href").slice(1)); if (t) io.observe(t); });
  }

  /* ---------- AM / PM tabs ---------- */
  $$("[data-pdp2-tab]").forEach((b) => b.addEventListener("click", () => {
    const box = b.closest("section");
    $$("[data-pdp2-tab]", box).forEach((x) => x.classList.toggle("is-on", x === b));
    $$(".pdp2-steps__panel", box).forEach((p) => (p.hidden = p.dataset.panel !== b.dataset.pdp2Tab));
  }));

  /* ---------- "View all ingredients" opens the full list ---------- */
  $$("[data-pdp2-open]").forEach((a) => a.addEventListener("click", (e) => {
    const d = document.getElementById(a.dataset.pdp2Open); if (!d) return;
    e.preventDefault(); d.open = true;
    const off = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--pdp2-top")) + 60;
    scrollTo({ top: d.getBoundingClientRect().top + scrollY - off, behavior: "smooth" });
  }));

  /* ---------- videos play on tap; they pause when scrolled away ---------- */
  $$("[data-pdp2-clip]").forEach((b) => {
    const v = $("video", b);
    b.addEventListener("click", () => (v.paused ? v.play().catch(() => {}) : v.pause()));
    v.addEventListener("play", () => b.classList.add("is-playing"));
    v.addEventListener("pause", () => b.classList.remove("is-playing"));
    if ("IntersectionObserver" in window) new IntersectionObserver(([e]) => { if (!e.isIntersecting) v.pause(); }, { threshold: 0.2 }).observe(b);
  });

  /* ---------- video library filters ---------- */
  $$("[data-pdp2-lib]").forEach((b) => b.addEventListener("click", () => {
    const box = b.closest("section"), cat = b.dataset.pdp2Lib;
    $$("[data-pdp2-lib]", box).forEach((x) => x.classList.toggle("is-on", x === b));
    $$("[data-cat]", box).forEach((c) => (c.hidden = cat !== "all" && c.dataset.cat !== cat));
    $(".pdp2-lib__grid", box).classList.toggle("is-filtered", cat !== "all");
    $(".pdp2-lib__grid", box).scrollLeft = 0;
  }));

  /* ---------- phones: start calm, offers and long text stay folded (Sereko) ---------- */
  if (matchMedia("(max-width:989px)").matches) {
    $$(".pdp2-hero .pdp2-acc details").forEach((d) => (d.open = false)); // offers stay open (owner)
  }

  renderPacks(); renderSelection(); syncCart();
  window.addEventListener("habit:cart-updated", syncCart);
  document.addEventListener("visibilitychange", () => document.visibilityState === "visible" && syncCart());
})();
