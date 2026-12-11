/* Every "Add to cart" on the site raises a sheet with add-ons at a special price instead of the side
   cart, and the button that was tapped becomes a − n + counter. One tap on Go to cart, the cross, the
   dimmed page, a swipe down or Escape gets out of the way. Buy now and adds made inside the cart are
   never interrupted. The reward moments only ever celebrate real cart numbers. */
(() => {
  const C = window.HABIT_UPSELL;
  if (!C || !C.offers.length) return;
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const nativeFetch = window.fetch.bind(window);
  let holdCartUntil = 0, skipUntil = 0, sheet = null, lastFocus = null, tapped = null, tappedAt = 0, lastAdded = [];
  let busy = false, wasFree = null, total = 0, saved = 0;
  const counters = new Set();

  const readCart = () => nativeFetch("/habit-updated/cart.js", { headers: { Accept: "application/json" }, cache: "no-store" }).then((r) => r.json());
  const post = (url, body) => nativeFetch(url, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(body) });

  /* what is this request adding? the theme sends FormData, a query string or JSON */
  const addedItems = (body) => {
    try {
      let form = null;
      if (body instanceof FormData || body instanceof URLSearchParams) form = body;
      else if (typeof body !== "string") return [];
      else if (body.trim().startsWith("{")) {
        const data = JSON.parse(body);
        return (data.items || [data]).map((i) => ({ id: Number(i.id), quantity: Number(i.quantity) || 1, properties: i.properties || {} }));
      } else form = new URLSearchParams(body);
      const id = Number(form.get("id") || form.get("items[0][id]"));
      return id ? [{ id, quantity: Number(form.get("quantity") || form.get("items[0][quantity]")) || 1, properties: {} }] : [];
    } catch (error) { return []; }
  };

  window.fetch = (input, options) => {
    const url = String(input && input.url ? input.url : input);
    const items = /cart\/add(\.js)?(\?|$)/.test(url) ? addedItems(options && options.body) : [];
    const drawer = document.getElementById("HabitCartDrawer");
    const fromShop = items.length && Date.now() > skipUntil && Date.now() - tappedAt < 5000 && !(drawer && drawer.classList.contains("is-open"));
    if (!fromShop) return nativeFetch(input, options);
    const button = tapped;
    tappedAt = 0;
    holdCartUntil = Date.now() + 8000;
    return nativeFetch(input, options).then((res) => {
      if (res.ok) {
        holdCartUntil = Date.now() + 2500;
        lastAdded = items.map((i) => i.id);
        if (items.length === 1 && button) counter(button, items[0]);
        setTimeout(open, 350);
      } else holdCartUntil = 0;
      return res;
    }, (error) => { holdCartUntil = 0; throw error; });
  };

  /* the page asks for the side cart right after adding: hold it while the sheet takes its place */
  window.addEventListener("habit:cart-open", (event) => {
    if (Date.now() < holdCartUntil) event.stopImmediatePropagation();
  }, true);
  window.addEventListener("click", (event) => {
    if (!event.target.closest) return;
    if (event.target.closest("[data-habit-buy-now], [data-pdp2-buy]")) skipUntil = Date.now() + 3000;
    /* choosing another pack or format brings the plain button back */
    if (event.target.closest("[data-pack], [data-variant], [data-hpk]")) counters.forEach((c) => c.picks && c.drop());
    const button = event.target.closest("button, a, input[type=submit]");
    if (button && !button.closest("#HabitCartDrawer, .hup, .hup-count")) { tapped = button; tappedAt = Date.now(); }
  }, true);

  /* the tapped button becomes a counter for exactly what it added */
  const same = (a, b) => JSON.stringify(Object.entries(a || {}).sort()) === JSON.stringify(Object.entries(b || {}).sort());
  const told = () => {
    window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
    window.dispatchEvent(new CustomEvent("habit:cart-updated"));
  };
  function counter(button, item) {
    if (!button.isConnected || button.classList.contains("hup-hidden")) return;
    /* product cards and the product page's bottom bar already turn into their own counter */
    if (button.closest(".habit-inline-cart, .pdp2-bar")) return;
    /* a pack moves by the whole pack, anything else by one */
    const step = item.properties.Pack ? item.quantity : 1;
    const box = button.getBoundingClientRect();
    const el = document.createElement("span");
    el.className = "hup-count";
    el.setAttribute("role", "group");
    el.setAttribute("aria-label", "Quantity in your cart");
    el.innerHTML = '<button type="button" data-n="-1" aria-label="One less">−</button><output aria-live="polite">1</output><button type="button" data-n="1" aria-label="One more">+</button>';
    if (box.width) { el.style.width = `${Math.max(box.width, 96)}px`; el.style.height = `${Math.min(Math.max(box.height, 34), 58)}px`; }
    const lineOf = (i) => i.variant_id === item.id && same(i.properties, item.properties);
    const own = {
      picks: button.matches("[data-pdp2-add], .hpk-add, [name=add], .habit-product-sticky__add"),
      drop() { el.remove(); button.classList.remove("hup-hidden"); counters.delete(own); },
      async sync() {
        const cart = await readCart();
        const n = Math.floor(cart.items.filter(lineOf).reduce((sum, i) => sum + i.quantity, 0) / step);
        if (!n) return own.drop();
        el.querySelector("output").textContent = n;
      },
    };
    let working = false;
    el.addEventListener("click", async (event) => {
      event.preventDefault();
      event.stopPropagation();
      const hit = event.target.closest("[data-n]");
      if (!hit || working) return;
      working = true;
      try {
        if (hit.dataset.n === "1") await post("/habit-updated/cart/add.js", { items: [{ id: item.id, quantity: step, properties: item.properties }] });
        else {
          const cart = await readCart();
          const at = cart.items.findIndex(lineOf);
          if (at >= 0) await post("/habit-updated/cart/change.js", { line: at + 1, quantity: Math.max(0, cart.items[at].quantity - step) });
        }
        await own.sync();
        told();
      } catch (error) { /* the number on screen stays what is really in the cart */ }
      working = false;
    });
    button.classList.add("hup-hidden");
    button.after(el);
    counters.add(own);
    own.sync().catch(() => {});
  }
  const syncAll = () => counters.forEach((c) => c.sync().catch(() => {}));
  window.addEventListener("habit:cart-updated", () => setTimeout(syncAll, 200));
  /* the side cart can change quantities too: catch up after a tap inside it */
  document.addEventListener("click", (event) => {
    if (event.target.closest && event.target.closest("#HabitCartDrawer")) setTimeout(syncAll, 900);
  });

  /* confetti out of whatever was just won */
  const burst = (from, count = 22) => {
    if (calm || !from || !sheet) return;
    const box = from.getBoundingClientRect();
    const colours = ["#FF5A4E", "#7B5CFF", "#FFE34F", "#4ADE80", "#FCFAF6"];
    for (let n = 0; n < count; n++) {
      const bit = document.createElement("i");
      bit.className = "hup-bit";
      bit.style.left = `${box.left + box.width / 2}px`;
      bit.style.top = `${box.top + box.height / 2}px`;
      bit.style.background = colours[n % colours.length];
      sheet.append(bit);
      const angle = (Math.PI * 2 * n) / count + Math.random() * .5;
      const reach = 40 + Math.random() * 70;
      const x = Math.cos(angle) * reach, y = Math.sin(angle) * reach - 30;
      if (bit.animate) bit.animate([
        { transform: "translate(0,0) rotate(0) scale(1)", opacity: 1 },
        { transform: `translate(${x}px,${y}px) rotate(${200 + n * 30}deg) scale(1)`, opacity: 1, offset: .6 },
        { transform: `translate(${x * 1.15}px,${y + 55}px) rotate(${320 + n * 30}deg) scale(.4)`, opacity: 0 },
      ], { duration: 750 + Math.random() * 350, easing: "cubic-bezier(.15,.7,.35,1)" });
      setTimeout(() => bit.remove(), 1200);
    }
  };

  /* money counts up or down instead of jumping */
  const roll = (el, from, to) => {
    clearInterval(el.rolling);
    if (calm || from === to) { el.textContent = rupees(to); return; }
    const start = Date.now();
    el.rolling = setInterval(() => {
      const t = Math.min(1, (Date.now() - start) / 450);
      el.textContent = rupees(from + (to - from) * (1 - Math.pow(1 - t, 3)));
      if (t === 1) clearInterval(el.rolling);
    }, 30);
  };

  /* the same product window as the rest of the site */
  const card = (o, n) => `
    <li class="hup-card" data-hup-id="${o.id}" style="--n:${n}">
      <span class="hup-img"><img src="${o.image}" alt="" width="360" height="360">
        <b class="hup-off">${o.percent}% OFF</b><i class="hup-tag">✓ In your cart</i><span class="hup-band">${o.moment}</span></span>
      <span class="hup-body">
        <span class="hup-pack">${o.pack}</span>
        <strong>${o.name}</strong>
        <span class="hup-stars"><i aria-hidden="true">★★★★★</i> ${o.rating} <em>sample</em></span>
        <span class="hup-line">${o.line}</span>
        <span class="hup-price"><b>${rupees(o.price)}</b><s>${rupees(o.mrp)}</s></span>
        <span class="hup-save">You save ${rupees(o.mrp - o.price)}</span>
        <span class="hup-ctl">
          <button type="button" class="hup-add" data-hup-step="1" aria-label="Add ${o.name} for ${rupees(o.price)}">+ Add</button>
          <span class="hup-qty" role="group" aria-label="${o.name} quantity">
            <button type="button" data-hup-step="-1" aria-label="Remove one ${o.name}">−</button>
            <output aria-live="polite">1</output>
            <button type="button" data-hup-step="1" data-hup-plus aria-label="Add one more ${o.name}">+</button>
          </span>
        </span>
      </span>
    </li>`;

  const build = () => {
    const el = document.createElement("div");
    el.className = "hup";
    el.innerHTML = `<div class="hup-scrim" data-hup-close></div>
      <div class="hup-sheet" role="dialog" aria-modal="true" aria-labelledby="hupTitle" tabindex="-1">
        <div class="hup-top">
          <span class="hup-grip" aria-hidden="true"></span>
          <span class="hup-tick" aria-hidden="true"><svg viewBox="0 0 52 52"><circle cx="26" cy="26" r="23"/><path d="M15.5 27l7.5 7.5L37 19"/></svg></span>
          <div class="hup-head">
            <p>Added to your cart</p>
            <h2 id="hupTitle">You unlocked <mark>extra ${C.offers[0].extra}% off</mark></h2>
          </div>
          <button type="button" class="hup-x" data-hup-close aria-label="Close">×</button>
        </div>
        <div class="hup-meter"><p aria-live="polite"></p><span><i></i></span><ol class="hup-tiers" aria-hidden="true"></ol></div>
        <ul class="hup-rail"></ul>
        <div class="hup-foot">
          <p class="hup-saved" aria-live="polite"><span>✦ You’re saving <b></b> on add-ons</span></p>
          <button type="button" class="hup-go"><span>Go to cart</span><b data-hup-total></b><i aria-hidden="true">→</i></button>
          <button type="button" class="hup-no" data-hup-close>No thanks, keep browsing</button>
        </div>
      </div>`;
    document.body.append(el);

    el.addEventListener("click", async (event) => {
      if (event.target.closest("[data-hup-close]")) return close();
      if (event.target.closest(".hup-go")) {
        close();
        holdCartUntil = 0;
        window.dispatchEvent(new CustomEvent("habit:cart-open"));
        return;
      }
      const button = event.target.closest("[data-hup-step]");
      if (!button || busy) return;
      busy = true;
      const li = button.closest("li");
      const id = Number(li.dataset.hupId);
      const step = Number(button.dataset.hupStep);
      try {
        const cart = await readCart();
        const line = cart.items.findIndex((i) => i.variant_id === id) + 1;
        const quantity = (line ? cart.items[line - 1].quantity : 0) + step;
        const res = line ? await post("/habit-updated/cart/change.js", { line, quantity }) : await post("/habit-updated/cart/add.js", { items: [{ id, quantity: 1, properties: { _habit_deal: "upsell" } }] });
        if (!res.ok) throw new Error("cart");
        await refresh();
        if (step > 0) {
          burst(li.querySelector(".hup-ctl"));
          if (navigator.vibrate) navigator.vibrate(12);
          li.classList.remove("is-pop");
          void li.offsetWidth;
          li.classList.add("is-pop");
        }
        /* the button that was tapped may have just been swapped out: keep keyboard focus on this card */
        if (!button.offsetParent) li.querySelector(quantity > 0 ? "[data-hup-plus]" : ".hup-add").focus({ preventScroll: true });
        told();
      } catch (error) {
        li.querySelector(".hup-add").textContent = "Try again";
      }
      busy = false;
    });

    el.addEventListener("keydown", (event) => {
      if (event.key === "Escape") return close();
      if (event.key !== "Tab") return;
      const items = [...el.querySelectorAll(".hup-sheet button")].filter((b) => !b.disabled && b.offsetParent);
      const first = items[0], last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    });

    /* swipe down on the top part closes it */
    const top = el.querySelector(".hup-top"), panel = el.querySelector(".hup-sheet");
    let from = null, pulled = 0;
    top.addEventListener("touchstart", (e) => { from = e.touches[0].clientY; pulled = 0; panel.style.transition = "none"; }, { passive: true });
    top.addEventListener("touchmove", (e) => {
      if (from === null) return;
      pulled = Math.max(0, e.touches[0].clientY - from);
      panel.style.transform = `translateY(${pulled}px)`;
    }, { passive: true });
    top.addEventListener("touchend", () => {
      from = null;
      panel.style.transition = panel.style.transform = "";
      if (pulled > 70) close();
    });
    return el;
  };

  /* counters, savings, free delivery and total follow what is really in the cart */
  const refresh = async () => {
    const cart = await readCart();
    let nowSaved = 0;
    sheet.querySelectorAll(".hup-card").forEach((li) => {
      const id = Number(li.dataset.hupId);
      const offer = C.offers.find((o) => o.id === id);
      const quantity = cart.items.filter((i) => i.variant_id === id).reduce((sum, i) => sum + i.quantity, 0);
      nowSaved += quantity * (offer.mrp - offer.price);
      li.classList.toggle("is-in", quantity > 0);
      li.querySelector("output").textContent = quantity || 1;
      li.querySelector("[data-hup-plus]").disabled = quantity >= C.max;
      li.querySelector(".hup-add").textContent = "+ Add";
    });

    const savedBox = sheet.querySelector(".hup-saved");
    savedBox.classList.toggle("is-on", nowSaved > 0);
    if (nowSaved > 0) roll(savedBox.querySelector("b"), saved, nowSaved);
    roll(sheet.querySelector("[data-hup-total]"), total || cart.total_price, cart.total_price);

    const free = cart.total_price >= C.freeAt;
    const meter = sheet.querySelector(".hup-meter");
    meter.classList.toggle("is-done", free);
    meter.querySelector("i").style.width = `${Math.min(100, (cart.total_price / C.freeAt) * 100)}%`;
    if (free && wasFree === false) setTimeout(() => burst(meter, 28), 350);
    /* once delivery is free the same bar moves on to the next reward: more items, bigger discount */
    const tiers = C.tiers || [];
    const ladder = free && tiers.length > 0;
    meter.classList.toggle("is-tiers", ladder);
    if (ladder) {
      /* the same count the cart discount uses: shop products only */
      const count = cart.items.filter((i) => i.variant_id < 990000000000 || i.variant_id >= 1000000000000).reduce((sum, i) => sum + i.quantity, 0);
      const next = tiers.find(([need]) => count < need);
      const got = [...tiers].reverse().find(([need]) => count >= need);
      meter.querySelector("p").innerHTML = `<em>✓ Free delivery</em>${got ? `<em>✓ ${got[1]}% off</em>` : ""}`
        + (next ? `<span>Add <b>${next[0] - count} more</b> for <b>${next[1]}% off</b></span>` : "<span><b>Biggest discount unlocked</b></span>");
      const row = meter.querySelector(".hup-tiers");
      if (!row.children.length) row.innerHTML = tiers.map(([need, off]) => `<li><s><u></u></s><small>${off}% · ${need} items</small></li>`).join("");
      tiers.forEach(([need], n) => {
        const from = n ? tiers[n - 1][0] : 0;
        const li = row.children[n];
        li.querySelector("u").style.width = `${Math.max(0, Math.min(1, (count - from) / (need - from))) * 100}%`;
        li.classList.toggle("is-won", count >= need);
        li.classList.toggle("is-next", Boolean(next) && next[0] === need);
      });
    } else {
      meter.querySelector("p").innerHTML = free ? "<b>Free delivery unlocked</b> on this order" : `You’re <b>${rupees(C.freeAt - cart.total_price)}</b> away from <b>free delivery</b>`;
    }

    wasFree = free;
    saved = nowSaved;
    total = cart.total_price;
  };

  async function open() {
    if (sheet && sheet.classList.contains("is-open")) return;
    lastFocus = document.activeElement;
    sheet = sheet || build();
    /* three add-ons, never the thing they have just added */
    const rail = sheet.querySelector(".hup-rail");
    rail.innerHTML = C.offers.filter((o) => !o.real.some((id) => lastAdded.includes(id))).slice(0, 3).map(card).join("");
    rail.scrollLeft = 0;
    wasFree = null;
    try { await refresh(); } catch (error) { /* the sheet still offers the way to the cart */ }
    document.documentElement.classList.add("hup-lock");
    requestAnimationFrame(() => requestAnimationFrame(() => {
      sheet.classList.add("is-open");
      sheet.querySelector(".hup-sheet").focus({ preventScroll: true });
      setTimeout(() => burst(sheet.querySelector(".hup-tick"), 26), 520);
    }));
  }

  function close() {
    if (!sheet) return;
    sheet.classList.remove("is-open");
    document.documentElement.classList.remove("hup-lock");
    lastFocus && lastFocus.focus && lastFocus.focus({ preventScroll: true });
  }
})();

/* habit-milestone: when the cart reaches a new reward step (free delivery, then each multi-buy tier),
   whichever bar is on screen shines and throws confetti. It only fires on a real step up. */
(() => {
  const D = window.HABIT_CART, U = window.HABIT_UPSELL;
  const tiers = (D && D.tiers) || (U && U.tiers) || [];
  const freeAt = (D && D.freeAt) || (U && U.freeAt);
  if (!tiers.length || !freeAt) return;
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const native = window.fetch.bind(window);
  const counted = (i) => !i.selling_plan_allocation && !(i.variant_id >= 990000000000 && i.variant_id < 1000000000000);
  /* 0 nothing yet, 1 free delivery, 2 and up one per discount tier on top of it */
  const levelOf = (cart) => {
    const value = D && D.shipValue ? D.shipValue(cart) : cart.total_price;
    if (value < freeAt) return 0;
    const n = cart.items.filter(counted).reduce((sum, i) => sum + i.quantity, 0);
    return 1 + tiers.filter(([need]) => n >= need).length;
  };
  let level = null, wait = 0;
  const check = () => native("/habit-updated/cart.js", { headers: { Accept: "application/json" }, cache: "no-store" })
    .then((r) => r.json())
    .then((cart) => {
      const now = levelOf(cart);
      const up = level !== null && now > level;
      level = now;
      if (up) setTimeout(() => settled(() => party(now === 1 ? "Free delivery unlocked" : `${tiers[now - 2][1]}% OFF unlocked`)), 450); /* let the bar fill first */
    })
    .catch(() => {});
  const soon = (ms) => { clearTimeout(wait); wait = setTimeout(check, ms); };

  const onScreen = (el) => {
    if (!el || !el.getClientRects().length) return false;
    const style = getComputedStyle(el), r = el.getBoundingClientRect();
    return style.visibility !== "hidden" && Number(style.opacity) > .5 && r.height > 8 && r.top < innerHeight - 8 && r.bottom > 8;
  };
  /* front-most first: the add-on sheet, the side cart, then the bars along the bottom */
  const target = () => [".hup.is-open .hup-meter", "#HabitCartDrawer.is-open .hcl-bar",
    ".pdp2-bar", ".hfb", ".hfw", ".hv5-mini", ".hbx-bar, .hrc-bar, .hsb-bar"]
    .map((s) => [...document.querySelectorAll(s)].find(onScreen)).find(Boolean);

  /* the add-on pop-up may still be on its way up: hold the celebration until it has landed */
  function settled(go, tries = 25, last = null, none = 0) {
    const panel = document.querySelector(".hup.is-open .hup-sheet");
    const top = panel ? Math.round(panel.getBoundingClientRect().top) : null;
    const landed = panel && top === last && top < innerHeight - 120;
    if (tries <= 0 || landed || none >= 4) return go();
    setTimeout(() => settled(go, tries - 1, top, panel ? 0 : none + 1), 140);
  }

  const laptop = window.matchMedia("(min-width:860px)");
  let lastWon = "", lastAt = 0;
  function party(won, from) {
    if (won === lastWon && Date.now() - lastAt < 2500) return;
    lastWon = won; lastAt = Date.now();
    const wide = laptop.matches;
    const el = from || target();
    const r = el ? el.getBoundingClientRect() : { left: 20, width: innerWidth - 40, top: innerHeight - 90, height: 70 };
    const made = [];
    const add = (tag, name) => { const node = document.createElement(tag); node.className = name; node.setAttribute("aria-hidden", "true"); document.body.append(node); made.push(node); return node; };
    if (el) {
      const shine = add("div", "hms-shine");
      Object.assign(shine.style, { left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px`, borderRadius: getComputedStyle(el).borderRadius });
    }
    const chip = add("div", "hms-chip");
    chip.textContent = `🎉 ${won}`;
    /* on laptops the message sits above the whole pop-up or side cart, not on top of its words */
    const panel = wide && el && el.closest(".hup-sheet");
    const edge = panel ? panel.getBoundingClientRect().top : r.top;
    chip.style.bottom = `${Math.max(12, Math.min(innerHeight - (wide ? 84 : 60), innerHeight - edge + 12))}px`;
    if (wide) {
      chip.classList.add("hms-chip--wide");
      chip.style.left = `${Math.max(190, Math.min(innerWidth - 190, r.left + r.width / 2))}px`;
    }
    chip.setAttribute("role", "status");
    chip.removeAttribute("aria-hidden");
    if (!calm) {
      const colours = ["#FF5A4E", "#7B5CFF", "#FFE34F", "#4ADE80", "#FD297B"];
      if (wide) cannons(add, colours);
      for (let n = 0; n < 60; n++) {
        const bit = add("i", "hms-bit");
        const x = r.left + r.width * (.12 + .76 * Math.random());
        bit.style.left = `${x}px`;
        bit.style.top = `${r.top + 6}px`;
        bit.style.background = colours[n % colours.length];
        const dx = (Math.random() - .5) * 170, rise = 70 + Math.random() * 190, turn = (Math.random() - .5) * 900;
        if (bit.animate) bit.animate([
          { transform: "translate(0,0) rotate(0)", opacity: 1 },
          { transform: `translate(${dx * .7}px,${-rise}px) rotate(${turn * .6}deg)`, opacity: 1, offset: .5 },
          { transform: `translate(${dx}px,${-rise + 110}px) rotate(${turn}deg)`, opacity: 0 },
        ], { duration: 1100 + Math.random() * 600, easing: "cubic-bezier(.2,.65,.4,1)", fill: "forwards" });
      }
    }
    if (navigator.vibrate && navigator.userActivation && navigator.userActivation.hasBeenActive) navigator.vibrate([14, 40, 24]);
    setTimeout(() => made.forEach((node) => node.remove()), 2500);
  }

  /* laptops have room for two bursts from the bottom corners as well */
  function cannons(add, colours) {
    for (let n = 0; n < 70; n++) {
      const side = n % 2 ? 1 : -1;
      const bit = add("i", "hms-bit hms-bit--big");
      bit.style.left = side < 0 ? "0px" : `${innerWidth}px`;
      bit.style.top = `${innerHeight - 20}px`;
      bit.style.background = colours[n % colours.length];
      const x = -side * innerWidth * (.06 + .38 * Math.random()), rise = innerHeight * (.35 + .5 * Math.random()), turn = (Math.random() - .5) * 1400;
      if (bit.animate) bit.animate([
        { transform: "translate(0,0) rotate(0)", opacity: 1, easing: "cubic-bezier(.1,.7,.4,1)" },
        { transform: `translate(${x * .8}px,${-rise}px) rotate(${turn * .5}deg)`, opacity: 1, offset: .45, easing: "cubic-bezier(.5,0,.8,.6)" },
        { transform: `translate(${x}px,${-rise * .15}px) rotate(${turn}deg)`, opacity: 0 },
      ], { duration: 1700 + Math.random() * 600, fill: "both" });
    }
  }

  /* bars that fill before anything is in the cart: the product page's pack choice (laptop), and the
     hamper, subscription and recipe builders. Compare each bar just before and just after a click. */
  const BARS = ".pdp2-goals .pdp2-tier, [data-meter]";
  const reached = () => {
    const found = [...document.querySelectorAll(BARS)].map((el) => ({ el, on: [...el.querySelectorAll("li.is-on")] }));
    return found.sort((a, b) => onScreen(b.el) - onScreen(a.el) || b.on.length - a.on.length)[0] || null;
  };
  document.addEventListener("click", (event) => {
    const t = event.target.closest ? event.target : null;
    if (!t || t.closest(".hup, #HabitCartDrawer")) return;
    const onProduct = document.querySelector(".pdp2-goals");
    if (onProduct && !(laptop.matches && t.closest("[data-pack], [data-tier]"))) return;
    const was = reached();
    if (!was) return;
    const had = was.on.length;
    setTimeout(() => {
      const is = reached();
      if (!is || is.on.length <= had || document.querySelector(".hup.is-open")) return;
      const step = is.on[is.on.length - 1];
      const words = /\d+% ?off/i.exec(step.textContent);
      const name = words ? words[0].toUpperCase() : (step.querySelector("b, strong") || step).textContent.replace(/✓/g, "").trim();
      party(`${name} unlocked`, onScreen(is.el) ? is.el : undefined);
    }, 350);
  }, true);

  const before = window.fetch;
  window.fetch = function (input, options) {
    const url = String(input && input.url ? input.url : input);
    const result = before.call(this, input, options);
    if (/cart\/(add|change|update|clear)(\.js)?(\?|$)/.test(url)) result.then(() => soon(250), () => {});
    return result;
  };
  window.addEventListener("habit:cart-updated", () => soon(250));
  document.addEventListener("click", () => soon(1000), true);
  window.addEventListener("pageshow", () => soon(300));
  check();
})();
