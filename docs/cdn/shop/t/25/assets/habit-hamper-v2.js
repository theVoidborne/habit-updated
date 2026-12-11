/* Make Your Own Hamper. The box is a list of handles, saved in this browser so a half-built
   hamper is still there on the next visit. Adding to cart follows the live theme exactly. */
(() => {
  const root = document.querySelector("[data-hamper-v2]");
  if (!root) return;
  const $ = (s) => root.querySelector(s);
  const $$ = (s) => [...root.querySelectorAll(s)];
  const D = JSON.parse($("[data-hbx-data]").textContent);
  const C = D.items;
  const KEY = "habit-hamper";
  const MAX = 24;
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };

  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; } catch {}
  let box = (saved.box || []).filter((h) => C[h] && !C[h].sold);
  const form = $("[data-form]");
  form.elements.to.value = saved.to || "";
  form.elements.note.value = saved.note || "";
  const keep = () => localStorage.setItem(KEY, JSON.stringify({ box, to: form.elements.to.value, note: form.elements.note.value }));

  const sheet = $("[data-sheet]");
  const bar = $("[data-bar]");
  const message = $("[data-msg]");
  let busy = false;
  let pending = null; /* items already in the cart, discount still to apply */

  /* items already in the cart from kits or earlier boxes: they sit in the box and count to the saving */
  const BASKET = "kits";
  /* the saving counts the whole cart, apart from subscriptions, gift boxes and cart deals */
  const counted = (i) => !i.selling_plan_allocation && !(i.variant_id >= 990000000000 && i.variant_id < 1000000000000);
  let held = [];
  const byId = Object.fromEntries(Object.entries(C).map(([h, i]) => [i.id, h]));
  const readCart = () => fetch((window.Shopify?.routes?.root || "/") + "cart.js", { headers: { Accept: "application/json" }, cache: "no-store" }).then((r) => r.json());
  const readHeld = () => readCart().then((cart) => {
    held = cart.items.filter(counted).flatMap((i) => {
      const h = byId[i.variant_id];
      const item = { vid: i.variant_id, handle: h, name: h ? C[h].name : i.product_title, image: h ? C[h].image : i.image, price: i.original_line_price / i.quantity };
      return Array.from({ length: i.quantity }, () => item);
    });
    draw();
  }).catch(() => {});
  async function dropHeld(vid) {
    busy = true;
    try {
      const cart = await readCart();
      let line = 0;
      cart.items.forEach((i, n) => { if (i.variant_id === vid && counted(i)) line = n + 1; });
      if (line) {
        await fetch((window.Shopify?.routes?.root || "/") + "cart/change.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ line, quantity: cart.items[line - 1].quantity - 1 }) });
        window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
        window.dispatchEvent(new CustomEvent("habit:cart-updated"));
      }
    } catch {}
    busy = false;
    readHeld();
  }

  const priced = (full, off) => full - Math.round((full * off) / 100);
  const sums = () => {
    const n = held.length + box.length;
    const added = box.reduce((s, h) => s + C[h].price, 0);
    const full = added + held.reduce((s, i) => s + i.price, 0);
    const tier = [...D.tiers].reverse().find(([need]) => n >= need);
    const off = tier ? tier[1] : 0;
    const next = D.tiers.find(([need]) => n < need);
    return { n, full, off, next, now: priced(full, off), added, addedNow: priced(added, off) };
  };

  const nudge = ({ n, off, next }) => {
    if (!next) return "20% off unlocked. That is our biggest saving ✓";
    const gap = next[0] - n;
    if (!n) return `Add any ${gap} items to get ${next[1]}% off.`;
    if (!off) return `Add ${gap} more to get ${next[1]}% off.`;
    return `${off}% off is yours ✓ Add ${gap} more for ${next[1]}% off.`;
  };

  const counts = () => box.reduce((m, h) => m.set(h, (m.get(h) || 0) + 1), new Map());

  const money = (prefix, s) => {
    $(`[data-${prefix}now]`).textContent = rupees(s.now);
    const was = $(`[data-${prefix}was]`);
    const off = $(`[data-${prefix}off]`);
    was.textContent = s.off ? rupees(s.full) : "";
    off.textContent = s.off ? `${s.off}% OFF` : "";
    off.hidden = !s.off;
  };

  let before = box.length + 99; /* no pop-in on the first paint */
  const draw = () => {
    const s = sums();
    const q = counts();

    /* slots run only as far as the next discount */
    const total = s.next ? s.next[0] : s.n;
    const slots = $("[data-slots]");
    slots.classList.toggle("is-three", total <= 3);
    const filled = [...held, ...box.map((h, i) => ({ ...C[h], drop: i }))];
    slots.replaceChildren(...Array.from({ length: total }, (_, i) => {
      const li = el("li");
      const it = filled[i];
      if (it) {
        li.className = "is-full" + (i >= before ? " is-new" : "") + (it.drop === undefined ? " is-held" : "");
        const x = el("button", { type: "button", className: "hbx-x", textContent: "×" });
        if (it.drop === undefined) x.dataset.held = it.vid;
        else x.dataset.drop = it.drop;
        x.setAttribute("aria-label", "Remove " + it.name);
        li.append(el("span", { className: "hbx-slot" }, el("img", { src: it.image, alt: "" }), x), el("span", { textContent: it.name }));
      } else {
        const empty = el("button", { type: "button", className: "hbx-slot", textContent: "+" });
        empty.dataset.own = "";
        empty.setAttribute("aria-label", "Add an item");
        li.append(empty);
      }
      return li;
    }));
    before = s.n;

    /* the marks sit at the middle of four equal columns; the line fills evenly between them */
    const stops = [[0, 0], ...D.tiers.map(([need], i) => [need, ((i + 0.5) / D.tiers.length) * 100])];
    const at = stops.findIndex(([need]) => s.n < need);
    const fill = at < 0 ? 100 : stops[at - 1][1] + ((s.n - stops[at - 1][0]) / (stops[at][0] - stops[at - 1][0])) * (stops[at][1] - stops[at - 1][1]);
    const current = D.tiers.filter(([t]) => s.n >= t).pop();
    $$("[data-meter]").forEach((m) => m.style.setProperty("--fill", fill + "%"));
    $$("[data-meter] li").forEach((li) => {
      const need = +li.dataset.need;
      li.classList.toggle("is-on", s.n >= need);
      li.classList.toggle("is-now", !!current && current[0] === need);
      li.classList.toggle("is-next", !!s.next && s.next[0] === need);
      li.querySelector("span").textContent = s.n >= need ? "✓" : need;
    });

    const say = nudge(s);
    $("[data-say]").textContent = say;
    $("#hbx-box").classList.toggle("is-open", !!s.off);
    $("[data-empty]").hidden = !box.length;
    const lead = $(".hbx-sub");
    if (lead) lead.textContent = held.length ? `${held.length} item${held.length > 1 ? "s" : ""} in your cart count. ${say}` : "Add more items, get a bigger discount:";

    /* one clear next blend, until the box is at the top saving */
    const have = new Set([...q.keys(), ...held.map((i) => i.handle)]);
    const idea = D.top.find((h) => !have.has(h) && !C[h].sold) || Object.keys(C).find((h) => !have.has(h) && !C[h].sold);
    const suggest = $("[data-suggest]");
    suggest.hidden = !(s.n && s.next && idea);
    if (!suggest.hidden) {
      suggest.dataset.plus = idea;
      suggest.replaceChildren(el("img", { src: C[idea].image, alt: "" }),
        el("span", { textContent: "Goes well: " + C[idea].name }, el("small", { textContent: `${rupees(C[idea].price)} · ${C[idea].line}` })),
        el("b", { textContent: "+ Add" }));
    }

    $("[data-total]").hidden = !s.n;
    $("[data-count]").textContent = held.length && !box.length ? `${s.n} ${s.n === 1 ? "item" : "items"}, already in your cart` : `${s.n} ${s.n === 1 ? "item" : "items"} in the box` + (held.length ? ` · ${held.length} already in cart` : "");
    money("", s);
    const points = window.HabitPoints ? window.HabitPoints.earnFor(s.now) : 0;
    $("[data-extra]").textContent = [s.now >= D.freeAt ? "Free delivery ✓" : `${rupees(D.freeAt - s.now)} more for free delivery`, points ? `Earns ${points} points ✦` : ""].filter(Boolean).join(" · ");

    const need = Math.max(0, D.tiers[0][0] - s.n);
    const label = !box.length ? (held.length ? "View cart" : "See ready kits") : need ? `Add ${need} more` : "Next: add your note";
    $$("[data-cta]").forEach((b) => (b.textContent = b.closest("[data-bar]") ? (need ? label : "Next: note →") : label));

    /* frozen bar */
    bar.dataset.has = box.length ? "1" : "";
    bar.hidden = !box.length; /* with nothing picked, the cart bar of the kits shows instead */
    bar.classList.toggle("is-open", !!s.off);
    bar.classList.toggle("is-max", !s.next);
    $("[data-bar-say]").textContent = say;
    $("[data-pics]").replaceChildren(...box.slice(-3).map((h) => el("img", { src: C[h].image, alt: "" })),
      ...(box.length > 3 ? [el("i", { textContent: "+" + (box.length - 3) })] : []));
    money("bar-", s);

    /* shelf */
    $$("[data-item]").forEach((li) => {
      const n = q.get(li.dataset.item) || 0;
      li.classList.toggle("is-in", n > 0);
      const add = li.querySelector(".hbx-add");
      const qty = li.querySelector(".hbx-qty");
      if (!qty) return;
      add.hidden = n > 0;
      qty.hidden = !n;
      qty.querySelector("output").textContent = n;
    });

    /* ready boxes light up when the box matches */
    const same = [...box].sort().join();
    $$("[data-ready]").forEach((b) => {
      const on = b.dataset.items.split(",").sort().join() === same;
      const row = b.closest("[data-ready-card]");
      row.classList.toggle("is-mine", on);
      b.textContent = on ? "In your box ✓ See it" : b.dataset.label;
      row.querySelector("[data-see]").textContent = on ? "In your box ✓" : row.classList.contains("is-open") ? "Close" : "See inside";
    });

    /* sheet */
    $("[data-lines]").replaceChildren(...[...q].map(([h, n]) => {
      const minus = el("button", { type: "button", textContent: "−" });
      minus.dataset.minus = h;
      minus.setAttribute("aria-label", "Remove one " + C[h].name);
      const plus = el("button", { type: "button", textContent: "+" });
      plus.dataset.plus = h;
      plus.setAttribute("aria-label", "Add one more " + C[h].name);
      return el("li", {}, el("img", { src: C[h].image, alt: "" }),
        el("div", {}, el("b", { textContent: C[h].name }), el("small", { textContent: rupees(C[h].price * n) })),
        el("div", { className: "hbx-qty" }, minus, el("output", { textContent: n }), plus));
    }));
    $("[data-sheet-count]").textContent = `${box.length} ${box.length === 1 ? "item" : "items"}` + (held.length ? ` + ${held.length} in cart` : "");
    money("sheet-", { ...s, full: s.added, now: s.addedNow });
    const submit = $("[data-submit]");
    submit.disabled = busy || (!pending && (need > 0 || !box.length));
    submit.textContent = pending ? "Apply hamper discount" : need ? `Add ${need} more` : `Add hamper to cart · ${rupees(s.addedNow)}`;
    if (!sheet.open) message.textContent = "";
    keep();
    place();
  };

  /* the bar stays out of the way while the box itself (with the same button) is on screen */
  const place = () => {
    const r = $("#hbx-box").getBoundingClientRect();
    const cta = $("#hbx-box [data-cta]").getBoundingClientRect();
    bar.classList.toggle("is-off", r.top < innerHeight && cta.bottom < innerHeight - 20 && cta.top > 60);
  };
  addEventListener("scroll", place, { passive: true });
  addEventListener("resize", place);

  const card = () => {
    const to = form.elements.to.value.trim();
    const note = form.elements.note.value.trim();
    $("[data-card-to]").textContent = to ? `For ${to},` : "For you,";
    $("[data-card-note]").textContent = note || "Your words go here.";
    $$("[data-note]").forEach((b) => b.classList.toggle("is-on", b.dataset.note === note));
  };

  const go = (sel) => $(sel).scrollIntoView({ behavior: "smooth", block: "start" });

  const add = (h) => { if (!busy && !pending && held.length + box.length < MAX && C[h] && !C[h].sold) { before = held.length + box.length; box.push(h); draw(); } };

  root.addEventListener("click", (e) => {
    const t = e.target.closest("button");
    if (!t || busy) return;
    if (t.dataset.plus) return add(t.dataset.plus);
    if (t.dataset.held) return dropHeld(+t.dataset.held);
    if (pending && (t.dataset.minus || t.dataset.drop || t.dataset.ready)) return;
    if (t.dataset.minus) { const i = box.lastIndexOf(t.dataset.minus); if (i >= 0) box.splice(i, 1); draw(); if (!box.length && sheet.open) sheet.close(); return; }
    if (t.dataset.drop) { box.splice(+t.dataset.drop, 1); return draw(); }
    if (t.dataset.ready) { box = t.dataset.items.split(","); before = 0; draw(); return go("#hbx-box"); }
    if (t.matches("[data-own]")) return go("#hbx-shelf");
    if (t.matches("[data-all]")) return $(".hbx-list").classList.remove("is-short");
    if (t.matches("[data-open]")) {
      const row = t.closest("[data-ready-card]");
      const opening = !row.classList.contains("is-open");
      $$("[data-ready-card]").forEach((r) => {
        const on = r === row && opening;
        r.classList.toggle("is-open", on);
        r.querySelector("[data-open]").setAttribute("aria-expanded", String(on));
        r.querySelector(".hbx-ready__body").hidden = !on;
      });
      draw();
      /* closing a row above can push this one out of view */
      if (row.getBoundingClientRect().top < 80) row.scrollIntoView({ block: "start" });
      return;
    }
    if (t.matches("[data-empty]")) { box = []; pending = null; return draw(); }
    if (t.matches("[data-chip]")) {
      $$("[data-chip]").forEach((c) => c.setAttribute("aria-pressed", String(c === t)));
      $(".hbx-list").classList.toggle("is-short", t.dataset.chip === "all");
      return $$("[data-item]").forEach((li) => (li.hidden = t.dataset.chip !== "all" && li.dataset.group !== t.dataset.chip));
    }
    if (t.matches("[data-cta]")) {
      if (!box.length) return held.length ? window.dispatchEvent(new CustomEvent("habit:cart-open")) : go(".hbx-start");
      if (held.length + box.length < D.tiers[0][0]) return go("#hbx-shelf");
      return sheet.showModal();
    }
    if (t.matches("[data-peek]")) return sheet.showModal();
    if (t.matches("[data-close]")) return sheet.close();
    if (t.matches("[data-more]")) { sheet.close(); return go("#hbx-shelf"); }
    if (t.dataset.note) { form.elements.note.value = t.dataset.note; card(); keep(); }
  });
  sheet.addEventListener("click", (e) => { if (e.target === sheet) sheet.close(); });
  form.addEventListener("input", () => { card(); keep(); });

  const json = { "Content-Type": "application/json", Accept: "application/json" };
  const CODE = /^HABITHAMPER[3578]$/i;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (busy || (!pending && (!box.length || held.length + box.length < D.tiers[0][0]))) return;
    const base = window.Shopify?.routes?.root || "/";
    const fail = "Your hamper could not be added. Please try again.";
    const discountFail = "Your products are in the cart. Tap again to apply your hamper saving.";
    busy = true;
    message.textContent = "";
    draw();
    $("[data-submit]").textContent = "Wrapping your hamper…";
    try {
      if (!pending) {
        const id = BASKET; /* one shared hamper, so kits and picks count towards the same saving */
        const note = form.elements.note.value.trim();
        const to = form.elements.to.value.trim();
        const items = [...counts()].map(([h, quantity]) => ({ id: C[h].id, quantity, properties: { "Gift box size": `${held.length + box.length} items`, ...(to ? { "Gift for": to } : {}), "Gift note": note, _habit_hamper: id } }));
        const added = await fetch(base + "cart/add.js", { method: "POST", headers: json, body: JSON.stringify({ items }) });
        if (!added.ok) throw new Error((await added.json().catch(() => ({}))).description || fail);
        pending = id;
      }
      const cart = await fetch(base + "cart.js", { headers: { Accept: "application/json" } }).then((r) => r.json());
      const others = (cart.discount_codes || []).map((d) => d.code).filter((c) => !CODE.test(c));
      const update = await fetch(base + "cart/update.js", { method: "POST", headers: json, body: JSON.stringify({ discount: [...others, "HABITHAMPER3", "HABITHAMPER5", "HABITHAMPER7", "HABITHAMPER8"].join(",") }) });
      if (!update.ok) throw new Error(discountFail);
      const done = await update.json();
      if (!done.items.some((i) => (i.line_level_discount_allocations || []).some((a) => CODE.test(a.discount_application?.title || "")))) throw new Error(discountFail);
      pending = null;
      box = [];
      form.elements.to.value = form.elements.note.value = "";
      card();
      busy = false;
      sheet.close();
      await readHeld();
      window.dispatchEvent(new CustomEvent("habit:cart-updated"));
      window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
      window.dispatchEvent(new CustomEvent("habit:cart-open"));
    } catch (error) {
      busy = false;
      draw();
      message.textContent = error.message || fail;
    }
  });

  window.addEventListener("habit:points", draw);
  window.addEventListener("habit:cart-updated", readHeld);
  /* the cart drawer changes quantities too */
  document.addEventListener("click", (e) => { if (!root.contains(e.target)) setTimeout(readHeld, 900); });
  card();
  draw();
  readHeld();
})();

/* habit-shelf-jump: links to #hbx-shelf (home "Build your own kit") must open at the item picker.
   The browser's own jump is lost while the page is still laying out, so do it again once loaded. */
(() => {
  if (location.hash !== "#hbx-shelf") return;
  const jump = () => {
    const el = document.getElementById("hbx-shelf");
    if (el) window.scrollTo({ top: el.getBoundingClientRect().top + scrollY - 80, behavior: "instant" });
  };
  const run = () => setTimeout(jump, 250);
  if (document.readyState === "complete") run();
  else window.addEventListener("load", run, { once: true });
})();
