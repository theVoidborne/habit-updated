/* Subscriptions: the box lives in localStorage "habit-subs" as {box:{handle:qty}, days}.
   Adding to cart uses the store's selling plan on each line (Kanji's monthly pack needs none). */
(() => {
  const root = document.querySelector("[data-subs]");
  if (!root) return;
  const $ = (s, r = root) => r.querySelector(s);
  const $$ = (s, r = root) => Array.from(r.querySelectorAll(s));
  const data = JSON.parse($("[data-hsb-data]").textContent);
  const items = data.items;
  const KEY = "habit-subs";
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const rs = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  let state = { box: {}, days: 30 };
  try { state = Object.assign(state, JSON.parse(localStorage.getItem(KEY)) || {}); } catch (e) { /* private mode */ }
  Object.keys(state.box).forEach((h) => { if (!items[h]) delete state.box[h]; });
  /* a link such as ?add=handle,handle (from the recipes page) fills the box */
  const wanted = (new URLSearchParams(location.search).get("add") || "").split(",").filter((h) => items[h]);
  if (wanted.length) state.box = Object.fromEntries(wanted.map((h) => [h, 1]));

  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* private mode */ } };
  const sums = () => {
    let count = 0, now = 0, full = 0;
    Object.entries(state.box).forEach(([h, q]) => { count += q; now += items[h].price * q; full += items[h].full * q; });
    return { count, now, full, year: Math.round((full - now) * 365 / state.days), day: now / state.days };
  };
  const date = (plus) => { const d = new Date(); d.setDate(d.getDate() + plus); return d.toLocaleDateString("en-IN", { day: "numeric", month: "short" }); };

  function flecks(from) {
    if (calm || !from) return;
    const r = from.getBoundingClientRect();
    for (let i = 0; i < 22; i++) {
      const f = document.createElement("i");
      f.className = "hsb-fleck";
      f.style.cssText = `left:${r.left + r.width / 2}px;top:${r.top}px;background:${["#9B82FF", "#FF5A4E", "#FFE34F", "#B9A8FF"][i % 4]};--x:${(Math.random() - 0.5) * 300}px;--y:${Math.random() * 180 - 110}px;--r:${Math.random() * 720 - 360}deg`;
      document.body.appendChild(f);
      setTimeout(() => f.remove(), 1500);
    }
  }

  /* numbers glide to their new value */
  const shown = new WeakMap();
  function roll(el, to) {
    const from = shown.get(el) || 0;
    shown.set(el, to);
    if (calm || from === to) { el.textContent = rs(to); return; }
    const t0 = performance.now();
    const step = (t) => {
      if (shown.get(el) !== to) return;
      const k = Math.min(1, (t - t0) / 450);
      el.textContent = rs(from + (to - from) * (1 - Math.pow(1 - k, 3)));
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
    setTimeout(() => { if (shown.get(el) === to) el.textContent = rs(to); }, 600);
  }

  function timeline() {
    const d = state.days;
    const steps = [[0, "Today", "You pay for the first box at 15% off. It ships free."], [d - 4, "A heads-up", "A message before the next box: keep, skip or swap."], [d, "Box two", "Lands before the first one runs out."]];
    for (let n = 2; n * d <= 90; n++) steps.push([n * d, `Box ${["three", "four"][n - 2] || n + 1}`, "By now the cup is part of the day."]);
    if (steps[steps.length - 1][0] < 90) steps.push([90, "Three months in", "Keep going, change it, or stop. Your call."]);
    $("[data-timeline]").innerHTML = steps.map(([day, title, line]) => `<li><time>${day ? date(day) : "Today"}</time><div><b>${title === "Today" ? "Box one" : title}</b><span>${line}</span></div></li>`).join("");
  }

  let lastLevel = null;
  function paint() {
    const s = sums();
    const unlocks = data.unlocks;
    const level = unlocks.filter(([n]) => s.count >= n).length;
    const next = unlocks[level];
    const say = s.count === 0 ? "Add your first item to unlock 15% off."
      : next ? `Add ${next[0] - s.count} more to unlock ${next[1]}.` : "Everything is unlocked. This is the full shelf.";
    $("[data-say]").textContent = say;
    /* mark i sits at the centre of column i; the line starts at the first mark */
    const fill = level === 0 ? 0 : level >= unlocks.length ? 100 : ((level - 1) / (unlocks.length - 0.5)) * 100 + 5;
    $("[data-meter]").style.setProperty("--fill", `${fill}%`);
    $$("[data-meter] li").forEach((li, i) => { li.classList.toggle("is-on", i < level); li.classList.toggle("is-next", i === level); });

    $$("[data-item]").forEach((row) => {
      const q = state.box[row.dataset.item] || 0;
      row.classList.toggle("is-in", q > 0);
      $(".hsb-add", row).hidden = q > 0;
      $(".hsb-qty", row).hidden = q === 0;
      $("output", row).textContent = q;
    });
    $("[data-lines]").innerHTML = Object.entries(state.box).map(([h, q]) => `<li><img src="${items[h].image}" alt=""><span>${items[h].name}${q > 1 ? ` × ${q}` : ""}</span><strong>${rs(items[h].price * q)}</strong></li>`).join("");
    $("[data-empty]").hidden = s.count === 0;
    $("[data-sum]").hidden = $("[data-total]").hidden = s.count === 0;
    $("[data-earn]").hidden = s.count === 0;
    if (s.count) {
      roll($("[data-day]"), Math.max(100, s.day));
      roll($("[data-year]"), s.year);
      $("[data-now]").textContent = rs(s.now);
      $("[data-was]").textContent = rs(s.full);
      const points = Math.floor(s.now / 1000) * (level >= 2 ? 2 : 1);
      $("[data-earn]").textContent = `✦ About ${points} HABIT points each delivery (sample)`;
    }
    $$("[data-days]").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.days) === state.days)));
    $$("[data-start]").forEach((b) => {
      b.disabled = false;
      b.textContent = !s.count ? "Pick a plan above" : b.closest("[data-bar]") ? "Subscribe" : `Start my plan · ${rs(s.now)}`;
    });
    $$("[data-plan-card]").forEach((card) => {
      const want = $("[data-use]", card).dataset.use.split(",");
      const mine = want.length === Object.keys(state.box).length && want.every((h) => state.box[h] === 1);
      card.classList.toggle("is-mine", mine);
      $("[data-use]", card).textContent = mine ? "Chosen ✓ See my plan" : "Choose this plan";
    });
    $("[data-bar-now]").textContent = s.count ? `${rs(s.now)} / ${state.days} days` : "";
    $("[data-bar-sub]").textContent = s.count ? `Keep ${rs(s.year)} a year` : "";
    $("[data-bar-say]").textContent = say;
    $("[data-bar-fill]").style.setProperty("--fill", `${Math.min(100, (s.count / unlocks[unlocks.length - 1][0]) * 100)}%`);
    $("[data-bar-pics]").innerHTML = Object.keys(state.box).slice(0, 3).map((h) => `<img src="${items[h].image}" alt="">`).join("");
    if (lastLevel !== null && level > lastLevel) flecks($("[data-meter]"));
    lastLevel = level;
    timeline();
    save();
    place();
  }

  /* the frozen bar shows once something is chosen and the plan's own button is off screen */
  function place() {
    const bar = $("[data-bar]");
    const r = $(".hsb-box [data-start]").getBoundingClientRect();
    bar.hidden = !sums().count || (r.top < innerHeight - 10 && r.bottom > 70);
  }
  addEventListener("scroll", place, { passive: true });
  addEventListener("resize", place);

  const change = (h, by) => {
    const q = Math.max(0, Math.min(9, (state.box[h] || 0) + by));
    if (q) state.box[h] = q; else delete state.box[h];
    added = false;
    paint();
  };
  $$("[data-plus]").forEach((b) => b.addEventListener("click", () => change(b.dataset.plus, 1)));
  $$("[data-minus]").forEach((b) => b.addEventListener("click", () => change(b.dataset.minus, -1)));
  $("[data-empty]").addEventListener("click", () => { state.box = {}; paint(); });
  $$("[data-days]").forEach((b) => b.addEventListener("click", () => { state.days = Number(b.dataset.days); paint(); }));
  $$("[data-plan-card]").forEach((card) => {
    $("[data-open]", card).addEventListener("click", () => {
      const open = !card.classList.contains("is-open");
      $$("[data-plan-card]").forEach((c) => {
        c.classList.toggle("is-open", c === card && open);
        $("[data-open]", c).setAttribute("aria-expanded", String(c === card && open));
        $(".hsb-plan__body", c).hidden = !(c === card && open);
      });
    });
    $("[data-use]", card).addEventListener("click", () => {
      state.box = {};
      $("[data-use]", card).dataset.use.split(",").forEach((h) => { state.box[h] = 1; });
      added = false;
      paint();
      $("#hsb-box").scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" });
    });
  });
  $$("[data-chip]").forEach((chip) => chip.addEventListener("click", () => {
    const want = chip.dataset.chip;
    $$("[data-chip]").forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
    $(".hsb-list").classList.toggle("is-short", want === "all" && !$("[data-all]").hidden);
    $$("[data-item]").forEach((row) => { row.hidden = want !== "all" && row.dataset.group !== want; });
  }));
  $("[data-all]").addEventListener("click", (e) => { $(".hsb-list").classList.remove("is-short"); e.currentTarget.hidden = true; });
  $("[data-peek]").addEventListener("click", () => $("#hsb-box").scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" }));

  let busy = false;
  let added = false;
  $$("[data-start]").forEach((b) => b.addEventListener("click", async () => {
    const s = sums();
    if (!s.count) { $("#hsb-plans").scrollIntoView({ behavior: calm ? "auto" : "smooth" }); return; }
    const base = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
    const open = () => { window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true })); window.dispatchEvent(new CustomEvent("habit:cart-open")); };
    if (added) return open();
    if (busy) return;
    busy = true;
    $("[data-msg]").textContent = "";
    $$("[data-start]").forEach((x) => { x.disabled = true; x.textContent = "Adding…"; });
    try {
      const lines = Object.entries(state.box).map(([h, q]) => {
        const line = { id: items[h].id, quantity: q, properties: { "Delivery": `Every ${state.days} days` } };
        if (items[h].plan) line.selling_plan = items[h].plan;
        return line;
      });
      const res = await fetch(base + "cart/add.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ items: lines }) });
      if (!res.ok) throw new Error("We could not start the plan. Please try again.");
      paint();
      added = true;
      flecks(b);
      $$("[data-start]").forEach((x) => { x.textContent = "In your cart ✓"; });
      open();
    } catch (error) {
      paint();
      $("[data-msg]").textContent = error.message;
    }
    busy = false;
  }));

  /* the controls, playable: nothing here touches a real subscription */
  const account = $(".hsb-account");
  const acc = { gap: 30, next: 30, off: false };
  const tell = (t) => { $("[data-act-say]").textContent = t; };
  const show = () => {
    $("[data-next]").textContent = acc.off ? "none" : date(acc.next);
    $("[data-every]").textContent = `Every ${acc.gap} days`;
    account.classList.toggle("is-off", acc.off);
  };
  $$("[data-act]").forEach((b) => b.addEventListener("click", () => {
    const act = b.dataset.act;
    if (acc.off && act !== "pause" && act !== "stop") { acc.off = false; acc.next = acc.gap; }
    if (act === "skip") { acc.next += acc.gap; tell("Skipped. Nothing is charged for that one."); }
    if (act === "now") { acc.next = 1; tell("Moved up: it leaves tomorrow."); }
    if (act === "swap") tell("Pick another blend and the next box changes with it.");
    if (act === "gap") { acc.gap = { 30: 45, 45: 60, 60: 30 }[acc.gap]; acc.next = acc.gap; tell(`Now arriving every ${acc.gap} days.`); }
    if (act === "pause") { acc.off = true; tell("Paused. Tap any other button to wake it."); }
    if (act === "stop") { acc.off = true; tell("Stopped. No fee and no follow-up call."); }
    show();
  }));

  if (wanted.length) $(".hsb-list").classList.remove("is-short"), ($("[data-all]").hidden = true);
  show();
  paint();
  if (wanted.length) {
    const jump = () => setTimeout(() => $("#hsb-box").scrollIntoView({ block: "start", behavior: "instant" }), 400);
    if (document.readyState === "complete") jump(); else addEventListener("load", jump, { once: true });
    history.replaceState(null, "", location.pathname);
  }
})();
