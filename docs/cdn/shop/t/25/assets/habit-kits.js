/* Ready kits: one tap adds the real products (the floating cart bar in habit-floatbar.js counts
   them), and product pages reached from a kit show the way back. */
(() => {
  /* product page reached from a kit */
  const from = new URLSearchParams(location.search).get("kit");
  const kit = from && window.HABIT_KITS && window.HABIT_KITS[from];
  const main = document.getElementById("MainContent");
  if (kit && main) {
    const back = document.createElement("a");
    back.className = "hkt-back";
    back.href = `/habit-updated/pages/kits/${from}/`;
    const text = document.createElement("span");
    text.textContent = `← ${kit.name}: ${kit.count} items${kit.off ? `, ${kit.off}% off together` : ""}`;
    const tag = document.createElement("em");
    tag.textContent = kit.price;
    back.append(text, tag);
    main.prepend(back);
  }

  const root = document.querySelector("[data-hkt]");
  if (!root) return;
  const D = JSON.parse(root.querySelector("[data-hkt-data]").textContent);
  const BASKET = "kits";
  const base = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
  const headers = { "Content-Type": "application/json", Accept: "application/json" };
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  const readCart = () => fetch(base + "cart.js", { headers: { Accept: "application/json" }, cache: "no-store" }).then((r) => r.json());
  const post = async (url, body) => {
    const res = await fetch(base + url, { method: "POST", headers, body: JSON.stringify(body) });
    if (!res.ok) throw new Error("add failed");
    return res.json();
  };

  const props = (i) => i.properties || {};
  const inBasket = (i) => props(i)._habit_hamper === BASKET;
  /* cart lines, with their 1-based line number, that belong to a kit or to a single "Add" */
  const lines = (cart, el, id) => cart.items.map((item, i) => ({ item, line: i + 1 }))
    .filter(({ item }) => inBasket(item) && item.variant_id === id && (props(item)._habit_kit || "") === (el.dataset.hktKit || ""));
  const held = (cart, el) => {
    const ids = el.dataset.hktKit ? el.dataset.ids.split(",").map(Number) : [Number(el.dataset.hktOne)];
    return Math.min(...ids.map((id) => lines(cart, el, id).reduce((n, l) => n + l.item.quantity, 0)));
  };

  const mainBuy = root.querySelector(".hkt-buy.is-main");

  function draw(cart) {
    root.querySelectorAll("[data-hkt-kit], [data-hkt-one]").forEach((el) => {
      const n = held(cart, el);
      el.querySelector("[data-hkt-add]").hidden = n > 0;
      el.querySelector(".hkt-qty").hidden = !n;
      el.querySelector("output").textContent = n;
    });
  }
  const refresh = () => readCart().then(draw).catch(() => {});

  let busy = false;
  async function change(el, delta) {
    if (busy) return;
    busy = true;
    el.setAttribute("aria-busy", "true");
    const ids = el.dataset.hktKit ? el.dataset.ids.split(",").map(Number) : [Number(el.dataset.hktOne)];
    try {
      const cart = await readCart();
      if (delta > 0) {
        const properties = { _habit_hamper: BASKET };
        if (el.dataset.hktKit) Object.assign(properties, { _habit_kit: el.dataset.hktKit, Kit: el.dataset.name });
        await post("cart/add.js", { items: ids.map((id) => ({ id, quantity: 1, properties })) });
        const others = (cart.discount_codes || []).map((d) => d.code).filter((c) => !/^HABITHAMPER/i.test(c));
        await post("cart/update.js", { discount: [...others, "HABITHAMPER3", "HABITHAMPER5", "HABITHAMPER7", "HABITHAMPER8"].join(",") });
      } else {
        /* from the last line up, so removing one does not renumber the ones still to change */
        const mine = ids.map((id) => lines(cart, el, id).pop()).filter(Boolean).sort((a, b) => b.line - a.line);
        for (const { item, line } of mine) await post("cart/change.js", { line, quantity: item.quantity - 1 });
      }
      window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
      window.dispatchEvent(new CustomEvent("habit:cart-updated"));
    } catch (e) {
      el.querySelector("[data-hkt-add]").textContent = "Try again";
    }
    await refresh();
    el.removeAttribute("aria-busy");
    busy = false;
  }

  root.addEventListener("click", (e) => {
    /* press a kit to see what is inside it, in a small card */
    const peek = e.target.closest("[data-kb-peek]");
    if (peek) document.getElementById(peek.dataset.kbPeek).showModal();
    if (e.target.closest("[data-kb-close]") || e.target.matches("dialog.hkt-peek")) e.target.closest("dialog").close();
    const el = e.target.closest("[data-hkt-kit], [data-hkt-one]");
    if (el) {
      const sheet = el.closest("dialog");
      if (e.target.closest("[data-hkt-add]")) change(el, 1).then(() => sheet && sheet.close());
      const step = e.target.closest("[data-hkt-step]");
      if (step) change(el, Number(step.dataset.hktStep));
    }
    const own = e.target.closest("[data-hkt-own]");
    const shelf = document.getElementById("hbx-shelf");
    if (own && shelf) { e.preventDefault(); shelf.scrollIntoView({ behavior: "smooth", block: "start" }); }
  });
  window.addEventListener("habit:cart-updated", refresh);
  /* the cart drawer and the hamper builder change the cart too */
  document.addEventListener("click", (e) => { if (!e.target.closest("[data-hkt]")) setTimeout(refresh, 900); });
  refresh();
})();
