/* Home v2: the "which sounds like you" picker and "add all three". */
(() => {
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  /* after we add something ourselves: the theme re-reads the cart (header count, quantity boxes) on a restored page */
  const syncTheme = () => window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));

  const chips = $$("[data-find]");
  chips.forEach((chip) => chip.addEventListener("click", () => {
    chips.forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
    $$("[data-pick]").forEach((card) => (card.hidden = card.dataset.pick !== chip.dataset.find));
    const card = document.querySelector(`[data-pick="${chip.dataset.find}"]`);
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    card.scrollIntoView({ block: "nearest", behavior: calm ? "auto" : "smooth" });
  }));

  $$("[data-add-all]").forEach((btn) => btn.addEventListener("click", async () => {
    const label = btn.textContent;
    btn.disabled = true; btn.textContent = "Adding…";
    const items = btn.dataset.addAll.split(",").map((id) => ({ id: +id, quantity: 1 }));
    const r = await fetch("/habit-updated/cart/add.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ items }) });
    btn.textContent = r.ok ? "Added ✓" : label;
    if (r.ok) {
      syncTheme();
      window.dispatchEvent(new CustomEvent("habit:cart-updated"));
      setTimeout(() => window.dispatchEvent(new CustomEvent("habit:cart-open")), 450);
    }
    setTimeout(() => { btn.disabled = false; btn.textContent = label; }, 1800);
  }));

  const waLink = (number, text) => `https://wa.me/${number}?text=${encodeURIComponent(text)}`;

  /* name your card: the name appears on the card as it is typed, and the message carries it */
  $$("[data-mint]").forEach((mint) => {
    const deck = mint.querySelector("[data-deck]");
    const input = mint.querySelector("[data-mint-input]");
    const claim = mint.querySelector("[data-mint-claim]");
    const bar = mint.querySelector("[data-mint-bar]");
    const peek = mint.querySelector("[data-mint-peek]");
    const step = (n) => mint.querySelector(`[data-step="${n}"]`);
    const NOTE = {
      club: "Club: free. 10% off your first order, ₹200 referrals and a birthday cup.",
      reserve: "Reserve: more back, new blends early and group time with Dr. Aneet.",
      private: "Private: the most back, and the closest you get to Dr. Aneet.",
    };
    const shine = (card) => { card.classList.remove("is-shine"); void card.offsetWidth; card.classList.add("is-shine"); };
    const front = () => deck.querySelector(`[data-card="${deck.dataset.front}"]`);

    $$("[data-card]", deck).forEach((card) => card.addEventListener("click", () => {
      deck.dataset.front = card.dataset.card;
      peek.textContent = NOTE[card.dataset.card];
      shine(card);
    }));

    let had = false;
    input.addEventListener("input", () => {
      const name = input.value.trim();
      const ready = name.length > 1;
      $$("[data-mint-name]", mint).forEach((el) => (el.textContent = name));
      step(2).classList.toggle("is-done", ready);
      bar.style.width = ready ? "66%" : "33%";
      claim.classList.toggle("is-ready", ready);
      if (ready && !had) { deck.dataset.front = "club"; shine(front()); }
      had = ready;
      peek.textContent = ready ? `Looking good, ${name}. One tap and it is yours.` : "Tap a card to look closer.";
      claim.href = "/habit-updated/pages/club/" + (ready ? "?name=" + encodeURIComponent(name) : "");
    });

    claim.addEventListener("click", () => { step(3).classList.add("is-done"); bar.style.width = "100%"; });

    if ("IntersectionObserver" in window) {
      const seen = new IntersectionObserver((e) => { if (e[0].isIntersecting) { shine(front()); seen.disconnect(); } }, { threshold: 0.6 });
      seen.observe(deck);
    }
  });

  /* consultation: picking a topic writes the first message for them */
  $$("[data-consult]").forEach((box) => {
    const link = box.querySelector("[data-consult-link]");
    const topics = $$("[data-topic]", box);
    topics.forEach((t) => t.addEventListener("click", () => {
      t.setAttribute("aria-pressed", String(t.getAttribute("aria-pressed") !== "true"));
      const picked = topics.filter((x) => x.getAttribute("aria-pressed") === "true").map((x) => x.dataset.topic.toLowerCase());
      link.href = waLink(box.dataset.wa, "Hi Dr. Aneet, I would like a free consultation" + (picked.length ? ` about ${picked.join(", ")}.` : "."));
    }));
  });

  /* promo banner: preview any of its versions with ?banner=sale, combo, product or announcement */
  const wanted = new URLSearchParams(location.search).get("banner");
  const promos = $$("[data-banner]");
  if (wanted && promos.some((el) => el.dataset.banner === wanted)) {
    promos.forEach((el) => (el.hidden = el.dataset.banner !== wanted));
  }

  /* review wall on phones */
  $$("[data-wall-more]").forEach((btn) => btn.addEventListener("click", () => {
    const open = btn.parentElement.querySelector("[data-wall]").classList.toggle("is-open");
    btn.textContent = open ? "Show less" : "Show more";
  }));

  /* one shelf at a time on phones; on laptops all three show and the tabs simply scroll */
  $$("[data-verts]").forEach((box) => {
    const phone = matchMedia("(max-width: 989px)");
    $$("[data-tab]", box).forEach((tab) => tab.addEventListener("click", (e) => {
      if (!phone.matches) return;
      e.preventDefault();
      const key = tab.dataset.tab;
      $$("[data-panel]", box).forEach((p) => p.classList.toggle("is-on", p.dataset.panel === key));
      $$(".hv3-jump [data-tab]", box).forEach((t) => t.classList.toggle("is-on", t.dataset.tab === key));
      box.querySelector(`[data-panel="${key}"] [data-rail]`).scrollLeft = 0;
      if (tab.classList.contains("hv4-next")) box.querySelector(".hv3-jump").scrollIntoView({ block: "start", behavior: "smooth" });
    }));
  });

  /* thumb bar and mini cart: count, thumbnails, the distance to free delivery and one suggestion that closes it */
  const dock = document.querySelector("[data-dock]");
  if (dock) {
    const mini = dock.querySelector("[data-ship]");
    const say = dock.querySelector("[data-ship-say]");
    const act = dock.querySelector("[data-ship-act]");
    const bar = dock.querySelector("[data-ship-bar]");
    const pics = dock.querySelector("[data-mini-pics]");
    const many = dock.querySelector("[data-mini-count]");
    const count = dock.querySelector("[data-dock-count]");
    const free = +dock.dataset.free;
    const helpers = JSON.parse(dock.dataset.helpers);
    const money = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
    const openCart = () => window.dispatchEvent(new CustomEvent("habit:cart-open"));
    let suggestion = null;

    const draw = (cart) => {
      const n = cart.item_count;
      count.hidden = !n; count.textContent = n;
      mini.hidden = !n;
      document.body.classList.toggle("hv4-has-ship", !!n);
      if (!n) return;
      const gap = free - cart.total_price;
      mini.classList.toggle("is-done", gap <= 0);
      bar.style.width = Math.min(100, (cart.total_price * 100) / free) + "%";
      many.textContent = n + (n === 1 ? " item" : " items") + (window.HabitPoints ? ` · +${window.HabitPoints.earnFor(cart.total_price)} ✦` : "");
      pics.replaceChildren(...cart.items.slice(0, 3).map((item) => { const img = new Image(); img.src = item.image; img.alt = ""; return img; }));
      const inCart = cart.items.map((i) => i.variant_id || i.id);
      const rest = helpers.filter((h) => !inCart.includes(h.id)).sort((a, b) => a.price - b.price);
      suggestion = gap > 0 ? rest.find((h) => h.price >= gap) || rest[rest.length - 1] || null : null;
      say.innerHTML = gap > 0 ? `<b>${money(gap)}</b> more for free delivery` : "<b>Free delivery unlocked!</b>";
      act.hidden = !suggestion;
      if (suggestion) act.textContent = `+ ${suggestion.name} ${money(suggestion.price)}`;
    };
    const refresh = () => fetch("/habit-updated/cart.js", { headers: { Accept: "application/json" } }).then((r) => r.json()).then(draw).catch(() => {});

    act.addEventListener("click", async () => {
      if (!suggestion) return;
      act.disabled = true; act.textContent = "Adding…";
      await fetch("/habit-updated/cart/add.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ items: [{ id: suggestion.id, quantity: 1 }] }) });
      act.disabled = false;
      syncTheme();
      refresh();
    });
    $$("[data-dock-cart], [data-dock-open]", dock).forEach((b) => b.addEventListener("click", openCart));
    window.addEventListener("habit:cart-updated", refresh);
    window.addEventListener("habit:points", refresh);
    /* the theme sends no event of its own, but it rewrites the header count on every change */
    let wait = 0;
    const soon = () => { clearTimeout(wait); wait = setTimeout(refresh, 150); };
    $$(".cart-n").forEach((el) => new MutationObserver(soon).observe(el, { childList: true, characterData: true, subtree: true }));
    new MutationObserver(() => { if (!document.body.classList.contains("habit-cart-open")) refresh(); })
      .observe(document.body, { attributes: true, attributeFilter: ["class"] });
    refresh();

    /* step aside on the way down, return on a small nudge up (and always near the top) */
    let last = scrollY, run = 0;
    addEventListener("scroll", () => {
      const y = Math.max(0, scrollY);
      const d = y - last;
      last = y;
      if ((d > 0) !== (run > 0)) run = 0;
      run += d;
      if (y < 120 || run < -14) dock.classList.remove("is-away");
      else if (run > 28) dock.classList.add("is-away");
    }, { passive: true });
    dock.addEventListener("focusin", () => dock.classList.remove("is-away"));
  }

  /* the search bar suggests one thing at a time, and opens the theme's own search */
  $$("[data-search-open]").forEach((box) => {
    const hint = box.querySelector("[data-hint]");
    const hints = box.dataset.hints.split("|");
    let n = 0;
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setInterval(() => {
        n = (n + 1) % hints.length;
        hint.textContent = hints[n];
        hint.classList.remove("is-swap"); void hint.offsetWidth; hint.classList.add("is-swap");
      }, 2800);
    }
    box.addEventListener("click", (e) => { e.stopPropagation(); document.querySelector("[data-habit-search-open]")?.click(); });
  });

  /* the floating button and the Club bar step aside while their own section is on screen */
  const floats = $$("[data-float], [data-bar]");
  if (floats.length) {
    const blockers = $$("[data-consult], [data-mint], [data-club-mini]");
    let queued = false;
    const place = () => {
      queued = false;
      const busy = blockers.some((el) => { const r = el.getBoundingClientRect(); return r.top < innerHeight - 90 && r.bottom > 90; });
      floats.forEach((f) => f.classList.toggle("is-on", scrollY > 500 && !busy));
    };
    addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(place); } }, { passive: true });
    place();
  }
})();
