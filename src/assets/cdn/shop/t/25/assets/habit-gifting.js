/* Gifting: occasion filter, unwrapping, the card designer, ordering a box and the bulk brief.
   Cart adds follow the hamper page: /cart/add.js with line properties, then /cart/update.js. */
(() => {
  const root = document.querySelector("[data-gifting]");
  if (!root) return;
  const $ = (s, r = root) => r.querySelector(s);
  const $$ = (s, r = root) => Array.from(r.querySelectorAll(s));
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const PHONE = "919910258919";
  const read = (k) => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch (e) { return {}; } };
  const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } };

  function flecks(from) {
    if (calm || !from) return;
    const r = from.getBoundingClientRect();
    const colours = ["#DDB668", "#F2DCA6", "#A97C2F", "#F4EFE6"];
    for (let i = 0; i < 26; i++) {
      const f = document.createElement("i");
      f.className = "hgf-fleck";
      f.style.cssText = `left:${r.left + r.width / 2}px;top:${r.top + 10}px;background:${colours[i % 4]};--x:${(Math.random() - 0.5) * 320}px;--y:${Math.random() * 220 - 60}px;--r:${Math.random() * 720 - 360}deg`;
      document.body.appendChild(f);
      setTimeout(() => f.remove(), 1600);
    }
  }

  /* videos play only while on screen */
  if ("IntersectionObserver" in window) {
    const films = new IntersectionObserver((list) => list.forEach((e) => {
      if (e.isIntersecting && !calm) e.target.play().catch(() => {});
      else e.target.pause();
    }), { threshold: 0.35 });
    $$("video[data-loop]").forEach((v) => { v.muted = true; films.observe(v); });
  }

  /* occasion filter */
  $$("[data-occasion]").forEach((chip) => chip.addEventListener("click", () => {
    const want = chip.dataset.occasion;
    $$("[data-occasion]").forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
    $$("[data-occ]").forEach((card) => {
      card.hidden = want !== "all" && !card.dataset.occ.split(" ").includes(want);
      card.classList.remove("is-in");
      if (!card.hidden) { void card.offsetWidth; card.classList.add("is-in"); }
    });
  }));

  /* unwrapping */
  const wraps = $$("[data-unwrap]");
  if (wraps.length) {
    const count = $("[data-unwrapped]");
    let done = 0;
    const open = (li) => {
      if (li.classList.contains("is-open")) return;
      li.classList.add("is-open");
      done += 1;
      count.textContent = done;
      if (done === wraps.length) setTimeout(() => flecks(count.closest("header")), 450);
    };
    wraps.forEach((li) => li.addEventListener("click", () => open(li)));
    if ("IntersectionObserver" in window) {
      const seen = new IntersectionObserver((list) => list.forEach((e) => {
        if (e.isIntersecting) { seen.unobserve(e.target); setTimeout(() => open(e.target), 220); }
      }), { threshold: 0.75, rootMargin: "0px 0px -8% 0px" });
      wraps.forEach((li) => seen.observe(li));
    } else wraps.forEach(open);
  }

  /* gallery */
  const rail = $("[data-gallery]");
  if (rail) {
    const slides = Array.from(rail.children);
    const thumbs = $$("[data-thumb]");
    const mark = (n) => thumbs.forEach((t, i) => t.classList.toggle("is-on", i === n));
    thumbs.forEach((t) => t.addEventListener("click", () => {
      const n = Number(t.dataset.thumb);
      rail.scrollTo({ left: slides[n].offsetLeft - slides[0].offsetLeft, behavior: calm ? "auto" : "smooth" });
      mark(n);
    }));
    let wait;
    rail.addEventListener("scroll", () => {
      clearTimeout(wait);
      wait = setTimeout(() => {
        const at = rail.scrollLeft;
        const end = at >= rail.scrollWidth - rail.clientWidth - 4;
        let best = 0;
        slides.forEach((s, i) => { if (Math.abs(s.offsetLeft - slides[0].offsetLeft - at) < Math.abs(slides[best].offsetLeft - slides[0].offsetLeft - at)) best = i; });
        mark(end ? slides.length - 1 : best);
      }, 90);
    }, { passive: true });
  }

  /* one hamper: card designer and ordering */
  const raw = $("[data-hgf-box]");
  if (raw) {
    const box = JSON.parse(raw.textContent);
    const card = Object.assign({ design: "wine", to: "", message: "" }, read("habit-gift"));
    const sleeve = $("[data-sleeve]");
    const to = $("[data-to]");
    const message = $("[data-message]");
    const designName = () => { const b = $(`[data-design="${card.design}"] span`); return b ? b.textContent : card.design; };

    function paint() {
      sleeve.className = `hgf-sleeve hgf-tone--${card.design}`;
      $$("[data-design]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.design === card.design)));
      $$("[data-note]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.note === card.message)));
      $("[data-sleeve-to]").textContent = card.to ? `For ${card.to},` : "For you,";
      $("[data-sleeve-note]").textContent = card.message || "Your words will appear here.";
      save("habit-gift", card);
    }
    const shine = () => { sleeve.classList.remove("is-shine"); void sleeve.offsetWidth; sleeve.classList.add("is-shine"); };
    to.value = card.to;
    message.value = card.message;
    $$("[data-design]").forEach((b) => b.addEventListener("click", () => { card.design = b.dataset.design; paint(); shine(); }));
    $$("[data-note]").forEach((b) => b.addEventListener("click", () => { card.message = b.dataset.note; message.value = card.message; paint(); shine(); }));
    to.addEventListener("input", () => { card.to = to.value.trim(); paint(); });
    message.addEventListener("input", () => { card.message = message.value.trim(); paint(); });
    paint();

    /* the frozen bar waits until the page's own button has scrolled away */
    const bar = $("[data-bar]");
    const main = $("[data-main-cta]");
    const place = () => {
      const r = main.getBoundingClientRect();
      bar.hidden = r.top < innerHeight - 20 && r.bottom > 60;
    };
    addEventListener("scroll", place, { passive: true });
    addEventListener("resize", place);
    place();
  }

  /* hamper add to cart: the button becomes a quantity counter, like the collection pages.
     One box is one set of cart lines sharing a _habit_hamper id, so the card design travels with it. */
  const stores = $$("[data-hamper]");
  if (stores.length) {
    const base = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
    const json = { "Content-Type": "application/json", Accept: "application/json" };
    const post = async (url, body) => {
      const res = await fetch(base + url, { method: "POST", headers: json, body: JSON.stringify(body) });
      if (!res.ok) throw new Error("That did not go through. Please try again.");
      return res.json();
    };
    const readCart = () => fetch(base + "cart.js", { headers: { Accept: "application/json" }, cache: "no-store" }).then((r) => r.json());
    const linesOf = (cart, el) => cart.items.map((item, i) => ({ item, line: i + 1 }))
      .filter(({ item }) => item.properties && item.properties["Gift box"] === el.dataset.hamper);
    const boxesIn = (cart, el) => {
      const first = Number(el.dataset.ids.split(",")[0]);
      return linesOf(cart, el).filter(({ item }) => item.variant_id === first).reduce((n, { item }) => n + item.quantity, 0);
    };
    const draw = (cart) => stores.forEach((el) => {
      const n = boxesIn(cart, el);
      $("[data-hamper-add]", el).hidden = n > 0;
      $(".hgf-qty__count", el).hidden = n === 0;
      $("output", el).textContent = n;
    });
    const refresh = () => readCart().then(draw).catch(() => {});
    let busy = false;

    async function change(el, delta, from) {
      if (busy) return;
      busy = true;
      el.setAttribute("aria-busy", "true");
      $(".hgf-qty__say", el).textContent = "";
      try {
        const cart = await readCart();
        const mine = linesOf(cart, el);
        if (delta > 0) {
          const gift = read("habit-gift");
          const design = $(`[data-design="${gift.design || "wine"}"] span`);
          const properties = { "Gift box": el.dataset.hamper, "Card design": design ? design.textContent : gift.design || "wine",
            _habit_hamper: mine.length ? mine[mine.length - 1].item.properties._habit_hamper : `${el.dataset.slug}-${Date.now()}` };
          if (gift.to) properties["Gift for"] = gift.to;
          if (gift.message) properties["Gift note"] = gift.message;
          await post("cart/add.js", { items: el.dataset.ids.split(",").map((id) => ({ id: Number(id), quantity: 1, properties })) });
          if (el.hasAttribute("data-saving")) {
            const others = (cart.discount_codes || []).map((d) => d.code).filter((c) => !/^HABITHAMPER/i.test(c));
            await post("cart/update.js", { discount: [...others, "HABITHAMPER3", "HABITHAMPER5", "HABITHAMPER7", "HABITHAMPER8"].join(",") });
          }
          if (from) flecks(from);
        } else if (mine.length) {
          const group = mine[mine.length - 1].item.properties._habit_hamper;
          /* from the last line up, so removing one does not renumber the ones still to change */
          for (const { item, line } of mine.filter((m) => m.item.properties._habit_hamper === group).reverse()) {
            await post("cart/change.js", { line, quantity: item.quantity - 1 });
          }
        }
        window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
        window.dispatchEvent(new CustomEvent("habit:cart-updated"));
      } catch (error) {
        $(".hgf-qty__say", el).textContent = error.message;
      }
      await refresh();
      el.removeAttribute("aria-busy");
      busy = false;
    }

    stores.forEach((el) => {
      const add = $("[data-hamper-add]", el);
      add.addEventListener("click", () => change(el, 1, add));
      $$("[data-hamper-step]", el).forEach((b) => b.addEventListener("click", () => change(el, Number(b.dataset.hamperStep))));
    });
    /* the cart drawer changes quantities too */
    let wait;
    const soon = () => { clearTimeout(wait); wait = setTimeout(() => { if (!busy) refresh(); }, 200); };
    document.querySelectorAll(".cart-n").forEach((n) => new MutationObserver(soon).observe(n, { childList: true, characterData: true, subtree: true }));
    new MutationObserver(soon).observe(document.body, { attributes: true, attributeFilter: ["class"] });
    addEventListener("pageshow", soon);
    refresh();
  }

  /* quote page: who the opening is written for */
  const tabs = $$("[data-for]");
  const audience = (key) => {
    tabs.forEach((t) => t.setAttribute("aria-selected", String(t.dataset.for === key)));
    $$("[data-aud]").forEach((p) => { p.hidden = p.dataset.aud !== key; });
  };
  tabs.forEach((t) => t.addEventListener("click", () => {
    audience(t.dataset.for);
    const name = { corporate: "Teams and clients", wedding: "Weddings", events: "Events" }[t.dataset.for];
    $$("[data-door]").forEach((d) => d.setAttribute("aria-pressed", String(d.dataset.door === name)));
  }));
  const wanted = new URLSearchParams(location.search).get("for");
  if (tabs.some((t) => t.dataset.for === wanted)) audience(wanted);
})();
