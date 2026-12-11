/* Laptop floating cart bar: free delivery first, then the multi-buy saving. Phones use habit-floatbar.js. */
(() => {
  const D = window.HABIT_CART;
  if (!D || !document.getElementById("HabitCartDrawer")) return;
  const base = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  const readCart = () => fetch(base + "cart.js", { headers: { Accept: "application/json" }, cache: "no-store" }).then((r) => r.json());
  const counted = (i) => !i.selling_plan_allocation && !(i.variant_id >= 990000000000 && i.variant_id < 1000000000000);
  const dealIds = D.deals.map((d) => d.id);
  const top = D.tiers[D.tiers.length - 1][0];

  const wide = matchMedia("(min-width:860px)");
  const bar = document.createElement("aside");
  bar.className = "hfw";
  bar.hidden = true;
  bar.setAttribute("aria-label", "Your cart");
  bar.innerHTML = `<div class="hfw__goal"><p aria-live="polite"></p><span class="hfw__track" aria-hidden="true"><u></u>${
    D.tiers.slice(0, -1).map(([n]) => `<i style="left:${(n / top) * 100}%"></i>`).join("")}</span></div>
    <button type="button" class="hfw__what"><span class="hfw__pics"></span><span><b></b><small></small></span></button>
    <button type="button" class="hfw__go"></button>`;
  document.body.append(bar);
  const $ = (s) => bar.querySelector(s);
  const mainBuy = document.querySelector(".hkt-buy.is-main"); /* kit pages: offer the kit while its button is off screen */
  const others = [...document.querySelectorAll(".hbx-bar, .hrc-bar, .hsb-bar")]; /* builders keep their own bar while filling */
  const dock = document.querySelector("[data-dock]");
  let cart = { items: [], item_count: 0, total_price: 0 };
  let act = "cart";

  const offScreen = (node) => { const r = node.getBoundingClientRect(); return !(r.bottom > 70 && r.top < innerHeight - 10); };
  const shown = (node) => !node.hidden && !node.classList.contains("is-off") && getComputedStyle(node).display !== "none";

  function goal(n, total) {
    if (total < D.freeAt) return { html: `Add <b>${rupees(D.freeAt - total)}</b> for free delivery`, fill: total / D.freeAt, stage: "ship" };
    const tier = [...D.tiers].reverse().find(([need]) => n >= need);
    const up = D.tiers.find(([need]) => n < need);
    if (!up) return { html: "<em>Free delivery ✓</em><em>20% off ✓</em> Our biggest saving", fill: 1, stage: "max" };
    const gap = up[0] - n;
    return { html: `<em>Free delivery ✓</em>${tier ? `<em>${tier[1]}% off ✓</em>` : ""} Add <b>${gap} more</b> for ${up[1]}% off`, fill: n / top, stage: "off" };
  }

  function draw() {
    const count = cart.item_count;
    const kitOffer = !count && mainBuy && offScreen(mainBuy);
    const show = wide.matches && (count > 0 || kitOffer) && !others.some(shown);
    bar.hidden = !show;
    if (document.body.classList.contains("hfw-on") !== show) document.body.classList.toggle("hfw-on", show);
    if (!show) return;

    const tabs = dock && getComputedStyle(dock).display !== "none" && !dock.classList.contains("is-away") ? dock.querySelector(".hv4-tabs") : null;
    const lift = tabs ? tabs.offsetHeight : 0;
    bar.style.setProperty("--lift", lift + "px");

    const n = cart.items.filter(counted).reduce((s, i) => s + i.quantity, 0);
    const g = kitOffer ? { html: "Ready to add as one kit", fill: 0, stage: "ship" } : goal(n, D.shipValue(cart));
    $(".hfw__goal p").innerHTML = g.html;
    $(".hfw__track u").style.width = Math.min(100, g.fill * 100) + "%";
    bar.dataset.stage = g.stage;

    const pics = cart.items.slice(0, 3).map((i) => { const img = new Image(); img.src = i.image || ""; img.alt = ""; return img; });
    $(".hfw__pics").replaceChildren(...pics);
    if (kitOffer) {
      act = "kit";
      $(".hfw__what b").textContent = mainBuy.dataset.name;
      $(".hfw__what small").textContent = document.querySelector(".hkt-info .hkt-price b")?.textContent || "";
      $(".hfw__go").textContent = "Add kit";
    } else {
      act = "cart";
      const full = cart.items.reduce((s, i) => s + Math.max((i.compare_at_price || 0) * i.quantity, i.original_line_price), 0);
      const value = cart.items.filter((i) => !dealIds.includes(i.variant_id)).reduce((s, i) => s + i.final_line_price, 0);
      const waiting = [...D.deals].reverse().find((d) => value >= d.need && !cart.items.some((i) => i.variant_id === d.id));
      $(".hfw__what b").textContent = `${count} item${count > 1 ? "s" : ""} · ${rupees(cart.total_price)}`;
      $(".hfw__what small").textContent = waiting ? `${waiting.short} unlocked in your cart` : full > cart.total_price ? `You save ${rupees(full - cart.total_price)}` : "Tap to see your cart";
      $(".hfw__what small").classList.toggle("is-deal", Boolean(waiting));
      $(".hfw__go").textContent = "View cart";
    }
    document.documentElement.style.setProperty("--hfw-pad", bar.offsetHeight + lift + 20 + "px");
  }

  const refresh = () => readCart().then((c) => { cart = c; draw(); }).catch(() => {});
  let wait = 0;
  const soon = (ms = 150) => { clearTimeout(wait); wait = setTimeout(refresh, ms); };
  let frame = 0;
  const redraw = () => { if (!frame) frame = setTimeout(() => { frame = 0; draw(); }, 80); };

  bar.addEventListener("click", (e) => {
    if (!e.target.closest("button")) return;
    if (act === "kit") mainBuy.querySelector("[data-hkt-add]").click();
    else window.dispatchEvent(new CustomEvent("habit:cart-open"));
  });
  window.addEventListener("habit:cart-updated", () => soon(0));
  window.addEventListener("pageshow", () => soon());
  document.addEventListener("click", () => soon(900));
  addEventListener("scroll", redraw, { passive: true });
  addEventListener("resize", redraw);
  document.querySelectorAll(".cart-n").forEach((n) => new MutationObserver(() => soon()).observe(n, { childList: true, characterData: true, subtree: true }));
  others.concat(dock || []).forEach((n) => new MutationObserver(redraw).observe(n, { attributes: true, attributeFilter: ["hidden", "class"] }));
  new MutationObserver(redraw).observe(document.body, { attributes: true, attributeFilter: ["class"] });
  refresh();
})();
