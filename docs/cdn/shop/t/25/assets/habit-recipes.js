/* Recipes: what you cooked and what is in the basket live in localStorage "habit-recipes". */
(() => {
  const root = document.querySelector("[data-recipes]");
  if (!root) return;
  const $ = (s, r = root) => r.querySelector(s);
  const $$ = (s, r = root) => Array.from(r.querySelectorAll(s));
  const data = JSON.parse($("[data-hrc-data]").textContent);
  const { recipes, blends, tiers } = data;
  const byId = Object.fromEntries(recipes.map((r) => [r.id, r]));
  const pic = (r) => `${data.asset}habit-rcp-${r.pic}.jpg`;
  const rs = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const smooth = calm ? "auto" : "smooth";
  const KEY = "habit-recipes";
  let state = { basket: [], cooked: [] };
  try { state = Object.assign(state, JSON.parse(localStorage.getItem(KEY)) || {}); } catch (e) { /* private mode */ }
  state.basket = state.basket.filter((h) => blends[h]);
  state.cooked = state.cooked.filter((i) => byId[i]);
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* private mode */ } };

  function flecks(from, host = document.body) {
    if (calm || !from) return;
    const r = from.getBoundingClientRect();
    for (let i = 0; i < 26; i++) {
      const f = document.createElement("i");
      f.className = "hrc-fleck";
      f.style.cssText = `left:${r.left + r.width / 2}px;top:${r.top + r.height / 2}px;background:${["#815CFF", "#FF5A4E", "#FFDE56", "#1E7A4F"][i % 4]};--x:${(Math.random() - 0.5) * 320}px;--y:${Math.random() * 240 - 150}px;--r:${Math.random() * 720 - 360}deg`;
      host.appendChild(f);
      setTimeout(() => f.remove(), 1500);
    }
  }

  /* ---- the pick for this time of day ---- */
  const hour = new Date().getHours();
  const moment = hour < 11 ? ["breakfast", "Good morning. Make this."] : hour < 17 ? ["4pm", "The 4 pm cup."] : ["evening", "For this evening."];
  const pool = recipes.filter((r) => r.moments.includes(moment[0]));
  let featured = pool[new Date().getDate() % pool.length];
  function feature(r, label) {
    featured = r;
    $("[data-now-pic]").src = pic(r);
    $("[data-now-when]").textContent = label;
    $("[data-now-name]").textContent = r.name;
    $("[data-now-meta]").textContent = `${r.line} ${r.time} · serves ${r.serves}`;
  }
  feature(featured, moment[1]);
  $("[data-now-cook]").addEventListener("click", () => openSheet(featured.id));
  $("[data-shuffle]").addEventListener("click", () => {
    const others = recipes.filter((r) => r !== featured);
    const next = others[Math.floor(Math.random() * others.length)];
    const box = $("[data-now]");
    box.classList.add("is-swapping");
    setTimeout(() => { feature(next, "How about this?"); box.classList.remove("is-swapping"); }, calm ? 0 : 220);
  });

  $$("[data-chip]").forEach((chip) => chip.addEventListener("click", () => {
    $$("[data-chip]").forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
    $$("[data-card]").forEach((card) => { card.hidden = chip.dataset.chip !== "all" && !card.dataset.moments.split(" ").includes(chip.dataset.chip); });
  }));

  /* ---- basket: one of each blend, with the store's hamper steps ---- */
  const sums = () => {
    const count = state.basket.length;
    const full = state.basket.reduce((a, h) => a + blends[h].price, 0);
    const tier = [...tiers].reverse().find(([n]) => count >= n);
    const off = tier ? tier[1] : 0;
    const pay = state.basket.reduce((a, h) => a + blends[h].price - Math.round(blends[h].price * off / 100), 0);
    return { count, full, pay, off, next: tiers.find(([n]) => count < n) };
  };
  /* the benchmarks sit evenly along the bar; the fill runs between them */
  const along = (count) => {
    const stops = [[0, 0], ...tiers.map(([n], i) => [n, ((i + 1) / tiers.length) * 100])];
    for (let i = 1; i < stops.length; i++) {
      const [a, x] = stops[i - 1], [b, y] = stops[i];
      if (count <= b) return x + ((count - a) / (b - a)) * (y - x);
    }
    return 100;
  };
  $$("[data-meter] li").forEach((li, i) => li.style.setProperty("--at", ((i + 1) / tiers.length) * 100));

  let lastOff = null;
  let pending = false; /* items already in the cart, discount still to apply */
  let added = false;
  function paint() {
    const s = sums();
    const say = !s.count ? "Add a recipe’s blend and it lands here."
      : s.next ? `Add ${s.next[0] - s.count} more ${s.next[0] - s.count === 1 ? "blend" : "blends"} for ${s.next[1]}% off.` : "You have the full 20% off.";
    $("[data-say]").textContent = say;
    $("[data-meter]").style.setProperty("--fill", `${along(s.count)}%`);
    $$("[data-meter] li").forEach((li) => li.classList.toggle("is-on", s.count >= Number(li.dataset.need)));
    $("[data-lines]").innerHTML = state.basket.map((h) => `<li><img src="${blends[h].image}" alt=""><span><b>${blends[h].name}</b><small>${blends[h].pack}</small></span><strong>${rs(blends[h].price)}</strong><button type="button" data-drop="${h}" aria-label="Remove ${blends[h].name}">✕</button></li>`).join("");
    $$("[data-drop]").forEach((b) => b.addEventListener("click", () => toggle(b.dataset.drop)));
    const suggest = s.count && s.next ? recipes.find((r) => !state.basket.includes(r.blend)) : null;
    const next = $("[data-next]");
    next.hidden = !suggest;
    if (suggest) {
      next.dataset.blend = suggest.blend;
      next.innerHTML = `<img src="${pic(suggest)}" alt=""><span><b>${blends[suggest.blend].name} · ${rs(blends[suggest.blend].price)}</b>for ${suggest.name}</span><em>Add</em>`;
    }
    $("[data-total]").hidden = !s.count;
    $("[data-pay]").textContent = rs(s.pay);
    $("[data-was]").textContent = s.off ? rs(s.full) : "";
    const sub = $("[data-sub]");
    sub.hidden = !s.count;
    /* subscriptions sell Kanji as the monthly pack, not the trial pack */
    sub.href = "/habit-updated/pages/subscriptions?add=" + state.basket.map((h) => (h === "kanji-trial-pack" ? "kanji-monthly-subscription" : h)).join(",");
    $$("[data-buy]").forEach((b) => {
      b.disabled = false;
      b.textContent = !s.count ? "Pick a recipe above" : pending ? "Apply discount" : added ? "In your cart ✓"
        : b.closest("[data-bar]") ? "Add to cart" : `Add ${s.count} ${s.count === 1 ? "blend" : "blends"} · ${rs(s.pay)}`;
    });
    $$("[data-basket]").forEach((b) => {
      const on = state.basket.includes(byId[b.dataset.basket].blend);
      b.setAttribute("aria-pressed", String(on));
      b.textContent = on ? "In basket ✓" : "+ Add blend";
    });
    $("[data-bar-say]").textContent = say;
    $("[data-bar-fill]").style.setProperty("--fill", `${along(s.count)}%`);
    $("[data-bar-pay]").textContent = rs(s.pay);
    $("[data-bar-sub]").textContent = s.off ? `${s.off}% OFF applied` : `${s.count} ${s.count === 1 ? "blend" : "blends"}`;
    $("[data-bar-pics]").innerHTML = state.basket.slice(-3).map((h) => `<img src="${blends[h].image}" alt="">`).join("");
    $("[data-day]").textContent = data.day.every((i) => state.basket.includes(byId[i].blend)) ? "All three in your basket ✓" : "Add all three blends · 10% OFF";

    $$("[data-card]").forEach((c) => { $("[data-stamp]", c).hidden = !state.cooked.includes(c.dataset.card); });
    $("[data-book-count]").textContent = `${state.cooked.length} / ${recipes.length}`;
    $("[data-book]").innerHTML = recipes.map((r) => `<li class="${state.cooked.includes(r.id) ? "is-done" : ""}"><button type="button" data-page="${r.id}" aria-label="${r.name}"><img src="${pic(r)}" alt=""></button></li>`).join("");
    $$("[data-page]").forEach((b) => b.addEventListener("click", () => openSheet(b.dataset.page)));
    const left = recipes.length - state.cooked.length;
    $("[data-book-say]").textContent = !state.cooked.length ? "Cook one and its stamp lands here." : left ? `${left} still to try. Tap any circle.` : "The whole book, cooked. Take a bow.";
    if (lastOff !== null && s.off > lastOff) flecks($("[data-meter]"));
    lastOff = s.off;
    save();
    place();
  }

  function place() {
    const r = $("#hrc-basket [data-buy]").getBoundingClientRect();
    $("[data-bar]").hidden = !state.basket.length || (r.top < innerHeight - 10 && r.bottom > 70);
  }
  addEventListener("scroll", place, { passive: true });
  addEventListener("resize", place);

  function toggle(handle) {
    state.basket = state.basket.includes(handle) ? state.basket.filter((h) => h !== handle) : [...state.basket, handle];
    added = pending = false;
    paint();
  }
  $$("[data-basket]").forEach((b) => b.addEventListener("click", () => toggle(byId[b.dataset.basket].blend)));
  $("[data-next]").addEventListener("click", (e) => toggle(e.currentTarget.dataset.blend));
  $("[data-day]").addEventListener("click", () => {
    data.day.forEach((i) => { if (!state.basket.includes(byId[i].blend)) state.basket.push(byId[i].blend); });
    added = pending = false;
    paint();
    $("#hrc-basket").scrollIntoView({ behavior: smooth });
  });
  $("[data-peek]").addEventListener("click", () => $("#hrc-basket").scrollIntoView({ behavior: smooth }));

  const base = () => (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
  const json = { "Content-Type": "application/json", Accept: "application/json" };
  const openCart = () => { window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true })); window.dispatchEvent(new CustomEvent("habit:cart-open")); };
  const CODE = /^HABITHAMPER/i;
  let busy = false;
  $$("[data-buy]").forEach((b) => b.addEventListener("click", async () => {
    const s = sums();
    if (!s.count) { $(".hrc-grid").scrollIntoView({ behavior: smooth }); return; }
    if (added) return openCart();
    if (busy) return;
    busy = true;
    $("[data-msg]").textContent = "";
    $$("[data-buy]").forEach((x) => { x.disabled = true; x.textContent = "Adding…"; });
    try {
      if (!pending) {
        const id = "recipes-" + Date.now().toString(36);
        const items = state.basket.map((h) => ({ id: blends[h].id, quantity: 1, properties: s.off ? { "Recipe basket": `${s.count} blends`, _habit_hamper: id } : {} }));
        const res = await fetch(base() + "cart/add.js", { method: "POST", headers: json, body: JSON.stringify({ items }) });
        if (!res.ok) throw new Error("We could not add these. Please try again.");
        pending = s.off > 0;
      }
      if (pending) {
        const fail = "Your blends are in the cart. Tap again to apply the discount.";
        const cart = await (await fetch(base() + "cart.js", { headers: { Accept: "application/json" } })).json();
        const others = (cart.discount_codes || []).map((d) => d.code).filter((c) => !CODE.test(c));
        const update = await fetch(base() + "cart/update.js", { method: "POST", headers: json, body: JSON.stringify({ discount: [...others, "HABITHAMPER3", "HABITHAMPER5", "HABITHAMPER7", "HABITHAMPER8"].join(",") }) });
        if (!update.ok) throw new Error(fail);
        const done = await update.json();
        if (!done.items.some((i) => (i.line_level_discount_allocations || []).some((a) => CODE.test(a.discount_application?.title || "")))) throw new Error(fail);
        pending = false;
      }
      added = true;
      busy = false;
      paint();
      flecks(b);
      openCart();
    } catch (error) {
      busy = false;
      paint();
      $("[data-msg]").textContent = error.message;
      $("#hrc-basket").scrollIntoView({ behavior: smooth });
    }
  }));

  /* ---- the recipe sheet: read, tick, then cook one step at a time ---- */
  const sheet = $("[data-sheet]");
  const view = $("[data-view]", sheet);
  const foot = $("[data-foot]", sheet);
  let ticking = null;
  const stop = () => { clearInterval(ticking); ticking = null; };
  const half = (n) => (n % 1 === 0 ? String(n) : `${Math.floor(n) || ""}½`);
  const amount = (row, factor) => {
    const [n, one, many] = row;
    if (n === null) return one;
    const v = Math.round(n * factor * 2) / 2;
    return `${half(v)} ${v > 1 ? many : one}`;
  };

  function blendRow(r) {
    const b = blends[r.blend];
    const on = state.basket.includes(r.blend);
    return `<div class="hrc-blend"><img src="${b.image}" alt=""><span><b>${b.name}</b><small>${b.pack} · ${rs(b.price)}</small></span><button type="button" data-sheet-add aria-pressed="${on}">${on ? "In basket ✓" : "+ Add"}</button></div>`;
  }
  const wireBlend = (r) => {
    const b = $("[data-sheet-add]", sheet);
    b.addEventListener("click", () => {
      toggle(r.blend);
      const on = state.basket.includes(r.blend);
      b.setAttribute("aria-pressed", String(on));
      b.textContent = on ? "In basket ✓" : "+ Add";
    });
  };

  function read(r, serves) {
    stop();
    const factor = serves / r.serves;
    const page = r.draft ? "" : `<a href="/habit-updated/blogs/recipes/${r.id}">Open the full recipe page →</a>`;
    view.innerHTML = `<img class="hrc-hero" src="${pic(r)}" alt=""><div class="hrc-body"><h2>${r.name}</h2>
      <div class="hrc-meta"><span>${r.time}</span><span>${r.steps.length} steps</span>${r.draft ? '<span class="hv2-sample">Sample recipe</span>' : ""}</div>
      <div class="hrc-serves"><h3>You need</h3><div><button type="button" data-less aria-label="Fewer servings">−</button><output>serves ${serves}</output><button type="button" data-more aria-label="More servings">+</button></div></div>
      <ul class="hrc-need">${r.need.map((row) => `<li><label><input type="checkbox"><span>${amount(row, factor)}</span></label></li>`).join("")}</ul>
      <p class="hrc-tip"><b>Tip.</b> ${r.tip}${serves !== r.serves ? ` Steps are written for ${r.serves}.` : ""}</p>${page}</div>`;
    foot.innerHTML = `${blendRow(r)}<button type="button" class="hrc-cta" data-start>Start cooking</button>`;
    $("[data-less]", view).addEventListener("click", () => read(r, Math.max(1, serves - 1)));
    $("[data-more]", view).addEventListener("click", () => read(r, Math.min(8, serves + 1)));
    $("[data-start]", foot).addEventListener("click", () => cook(r, 0, serves));
    wireBlend(r);
  }

  function cook(r, at, serves) {
    stop();
    const [text, seconds] = r.steps[at];
    const clock = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
    view.innerHTML = `<div class="hrc-cook"><div class="hrc-cook__bar">${r.steps.map((_, i) => `<i class="${i <= at ? "is-on" : ""}"></i>`).join("")}</div>
      <small>Step ${at + 1} of ${r.steps.length}</small><p>${text}</p>
      ${seconds ? `<button type="button" class="hrc-timer" data-timer>▶ Start ${clock(seconds)}</button>` : ""}</div>`;
    view.scrollTop = 0;
    const last = at === r.steps.length - 1;
    foot.innerHTML = `<div class="hrc-two"><button type="button" class="hrc-ghost" data-back>Back</button><button type="button" class="hrc-cta" data-go>${last ? "Done, it’s made ✓" : "Next step"}</button></div>`;
    $("[data-back]", foot).addEventListener("click", () => (at ? cook(r, at - 1, serves) : read(r, serves)));
    $("[data-go]", foot).addEventListener("click", () => (last ? done(r) : cook(r, at + 1, serves)));
    const timer = $("[data-timer]", view);
    if (timer) timer.addEventListener("click", () => {
      if (ticking) return;
      const end = Date.now() + seconds * 1000;
      const tick = () => {
        const left = Math.max(0, Math.ceil((end - Date.now()) / 1000));
        timer.textContent = left ? clock(left) : "Time ✓";
        if (!left) { stop(); timer.classList.add("is-done"); if (navigator.vibrate) navigator.vibrate(180); }
      };
      ticking = setInterval(tick, 500);
      tick();
    });
  }

  function done(r) {
    stop();
    const fresh = !state.cooked.includes(r.id);
    if (fresh) state.cooked.push(r.id);
    const next = recipes.find((x) => !state.cooked.includes(x.id) && x.moments.some((m) => r.moments.includes(m))) || recipes.find((x) => !state.cooked.includes(x.id));
    view.innerHTML = `<div class="hrc-cook hrc-done"><img src="${pic(r)}" alt=""><small>${fresh ? "New stamp" : "Made again"}</small><p>${r.name}. Enjoy it while it’s fresh.<br>Recipe book: ${state.cooked.length} of ${recipes.length}.</p></div>`;
    view.scrollTop = 0;
    foot.innerHTML = `${blendRow(r)}<button type="button" class="hrc-cta" data-after>${next ? `Next: ${next.name}` : "Back to recipes"}</button>`;
    $("[data-after]", foot).addEventListener("click", () => (next ? read(next, next.serves) : sheet.close()));
    wireBlend(r);
    paint();
    flecks($(".hrc-done img", view), sheet);
  }

  function openSheet(id) {
    const r = byId[id];
    if (!r) return;
    read(r, r.serves);
    if (!sheet.open) sheet.showModal();
    view.scrollTop = 0;
    document.documentElement.style.overflow = "hidden";
    history.replaceState(null, "", "#" + id);
  }
  sheet.addEventListener("close", () => { stop(); document.documentElement.style.overflow = ""; history.replaceState(null, "", location.pathname + location.search); });
  $("[data-close]", sheet).addEventListener("click", () => sheet.close());
  sheet.addEventListener("click", (e) => { if (e.target === sheet) sheet.close(); });
  $$("[data-open]").forEach((b) => b.addEventListener("click", () => openSheet(b.dataset.open)));

  paint();
  if (location.hash) openSheet(location.hash.slice(1));
})();
