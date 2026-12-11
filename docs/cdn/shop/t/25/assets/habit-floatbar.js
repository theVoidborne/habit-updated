/* The floating cart bar on every common page, in the shape of the home page's mini cart: a card with
   what is won and the next goal beside the cart block; on scroll it folds into a small cart pill
   and the tab bar steps away. Free delivery first, then the bar turns into the four discount steps.
   Product pages keep their own buy bar. */
(() => {
  const D = window.HABIT_CART;
  if (!D || !document.getElementById("HabitCartDrawer")) return;
  const base = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  const readCart = () => fetch(base + "cart.js", { headers: { Accept: "application/json" }, cache: "no-store" }).then((r) => r.json());
  const counted = (i) => !i.selling_plan_allocation && !(i.variant_id >= 990000000000 && i.variant_id < 1000000000000);
  const steps = D.tiers;
  const quarter = 100 / steps.length;

  const wide = matchMedia("(min-width:860px)");
  const bar = document.createElement("aside");
  bar.className = "hfb";
  bar.hidden = true;
  bar.setAttribute("aria-label", "Your cart");
  bar.innerHTML = `<div class="hfb__say"><p aria-live="polite"></p></div>
    <button type="button" class="hfb__cart"><span class="hfb__words"><b></b><small></small></span><span class="hfb__pics"></span><em aria-hidden="true">›</em></button>
    <span class="hfb__bar" aria-hidden="true"><u></u>${steps.slice(1).map((s, i) => `<s style="left:${(i + 1) * quarter}%"></s>`).join("")}</span>`;
  document.body.append(bar);
  const $ = (s) => bar.querySelector(s);
  const mainBuy = document.querySelector(".hkt-buy.is-main"); /* kit pages: offer the kit while its button is off screen */
  const others = [...document.querySelectorAll(".hbx-bar, .hrc-bar, .hsb-bar")]; /* builders keep their own bar while filling */
  const dock = document.querySelector("[data-dock]");
  let cart = { items: [], item_count: 0, total_price: 0 };
  let act = "cart";
  let folded = false;

  const offScreen = (node) => { const r = node.getBoundingClientRect(); return !(r.bottom > 70 && r.top < innerHeight - 10); };
  const shown = (node) => !node.hidden && !node.classList.contains("is-off") && getComputedStyle(node).display !== "none";

  /* what is won keeps its green tick, then the next goal in plain words, and how far along the bar is */
  function goal(n, total) {
    if (total < D.freeAt) return { html: `<b>${rupees(D.freeAt - total)}</b> more for free delivery`, fill: (total / D.freeAt) * 100, stage: "ship" };
    const done = steps.filter(([need]) => n >= need).length;
    const up = steps[done];
    const won = `<em>✓ FREE delivery</em>${done ? `<em>✓ ${steps[done - 1][1]}% OFF</em>` : ""}`;
    if (!up) return { html: `${won}<span>Our biggest saving</span>`, fill: 100, stage: "max" };
    const from = done ? steps[done - 1][0] : 0;
    return { html: `${won}<span><b>${up[0] - n} more</b> for <b>${up[1]}% OFF</b></span>`, fill: (done + (n - from) / (up[0] - from)) * quarter, stage: "off" };
  }

  function lift() {
    const tabs = !folded && dock && getComputedStyle(dock).display !== "none" ? dock.querySelector(".hv4-tabs") : null;
    return tabs ? tabs.offsetHeight : 0;
  }

  function draw() {
    const count = cart.item_count;
    const kitOffer = !count && mainBuy && offScreen(mainBuy);
    const show = !wide.matches && (count > 0 || kitOffer) && !others.some(shown);
    bar.hidden = !show;
    if (document.body.classList.contains("hfb-on") !== show) document.body.classList.toggle("hfb-on", show);
    if (!show) return;

    bar.classList.toggle("is-min", folded);
    bar.style.setProperty("--lift", lift() + "px");

    const n = cart.items.filter(counted).reduce((s, i) => s + i.quantity, 0);
    const total = D.shipValue(cart);
    const g = kitOffer ? { html: mainBuy.dataset.name, fill: 0, stage: "ship" } : goal(n, total);
    $(".hfb__say p").innerHTML = g.html;
    $(".hfb__bar u").style.width = Math.min(100, g.fill) + "%";
    bar.dataset.stage = g.stage;

    const pics = cart.items.slice(0, 3).map((i) => { const img = new Image(); img.src = i.image || ""; img.alt = ""; return img; });
    $(".hfb__pics").replaceChildren(...pics);
    act = kitOffer ? "kit" : "cart";
    /* open: items and the points this order earns, as on the home mini cart; folded: items and total */
    const earn = window.HabitPoints ? `+${window.HabitPoints.earnFor(cart.total_price)} ✦` : rupees(cart.total_price);
    $(".hfb__words b").textContent = kitOffer ? "Add kit" : "Cart";
    $(".hfb__words small").textContent = kitOffer ? document.querySelector(".hkt-info .hkt-price b")?.textContent || ""
      : `${count} item${count > 1 ? "s" : ""} · ${folded ? rupees(cart.total_price) : earn}`;
    $(".hfb__cart").setAttribute("aria-label", kitOffer ? "Add kit" : `Open cart, ${count} item${count > 1 ? "s" : ""}, ${rupees(cart.total_price)}`);
    if (!folded) document.documentElement.style.setProperty("--hfb-pad", bar.offsetHeight + lift() + 20 + "px");
  }

  const refresh = () => readCart().then((c) => { cart = c; draw(); }).catch(() => {});
  let wait = 0;
  const soon = (ms = 150) => { clearTimeout(wait); wait = setTimeout(refresh, ms); };
  let frame = 0;
  const redraw = () => { if (!frame) frame = setTimeout(() => { frame = 0; draw(); }, 80); };

  $(".hfb__cart").addEventListener("click", () => {
    if (act === "kit") mainBuy.querySelector("[data-hkt-add]").click();
    else window.dispatchEvent(new CustomEvent("habit:cart-open"));
  });
  /* fold on the way down, open on a small nudge up (and always near the top), like the tab bar */
  let last = scrollY;
  let run = 0;
  addEventListener("scroll", () => {
    const y = Math.max(0, scrollY);
    const d = y - last;
    last = y;
    if ((d > 0) !== (run > 0)) run = 0;
    run += d;
    const next = y < 120 || run < -14 ? false : run > 28 ? true : folded;
    if (next !== folded) { folded = next; dock?.classList.toggle("is-away", folded); draw(); }
    redraw();
  }, { passive: true });
  addEventListener("resize", redraw);
  window.addEventListener("habit:cart-updated", () => soon(0));
  window.addEventListener("habit:points", () => soon(0));
  window.addEventListener("pageshow", () => soon());
  document.addEventListener("click", () => soon(900));
  document.querySelectorAll(".cart-n").forEach((n) => new MutationObserver(() => soon()).observe(n, { childList: true, characterData: true, subtree: true }));
  others.forEach((n) => new MutationObserver(redraw).observe(n, { attributes: true, attributeFilter: ["hidden", "class"] }));
  new MutationObserver(redraw).observe(document.body, { attributes: true, attributeFilter: ["class"] });
  refresh();
})();
