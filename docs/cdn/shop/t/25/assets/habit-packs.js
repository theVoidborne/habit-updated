/* Pack options on product pages. Pack of 1 leaves the theme's own buttons in charge; 2 or 3 swaps in
   one clear button and makes Buy now and the sticky bar add that pack too. */
(() => {
  const box = document.querySelector(".hpk");
  if (!box) return;
  const prices = JSON.parse(box.dataset.prices);
  const cards = [...box.querySelectorAll("[data-hpk]")];
  const add = box.querySelector(".hpk-add");
  const rupees = (p) => "₹" + Math.round(p / 100).toLocaleString("en-IN");
  let chosen = 1;

  const variant = () => document.querySelector("#HabitProductForm [name=id]")?.value || Object.keys(prices)[0];
  const subscribing = () => document.querySelector('input[name="habit_purchase_choice"]:checked')?.value === "subscribe";
  const total = (card) => {
    const full = (prices[variant()] || Object.values(prices)[0]) * Number(card.dataset.hpk);
    return { full, pay: full - Math.round((full * Number(card.dataset.off)) / 100) };
  };

  const render = () => {
    box.hidden = subscribing();
    if (box.hidden) chosen = 1;
    cards.forEach((card) => {
      const { full, pay } = total(card);
      const on = Number(card.dataset.hpk) === chosen;
      card.classList.toggle("is-on", on);
      card.setAttribute("aria-pressed", String(on));
      card.querySelector("b").textContent = rupees(pay);
      card.querySelector("s").textContent = pay < full ? rupees(full) : "";
    });
    const card = cards.find((c) => Number(c.dataset.hpk) === chosen);
    add.hidden = chosen === 1;
    if (chosen > 1 && !add.disabled) add.textContent = `Add pack of ${chosen} · ${rupees(total(card).pay)}`;
    document.body.classList.toggle("hpk-multi", chosen > 1);
    /* Buy now has to quote the pack it will buy */
    const label = document.querySelector("[data-habit-buy-price]");
    if (label) {
      if (!label.dataset.single || chosen === 1) label.dataset.single = `· ${rupees(total(cards[0]).full)}`;
      label.textContent = chosen > 1 ? `· ${rupees(total(card).pay)}` : label.dataset.single;
    }
  };

  const post = (url, body) => fetch(url, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(body) });

  const addPack = async (buyNow) => {
    if (add.disabled) return;
    add.disabled = true;
    add.textContent = "Adding…";
    const item = { id: Number(variant()), quantity: chosen, properties: { Pack: `Pack of ${chosen}` } };
    if (chosen === 3) item.properties._habit_hamper = "pdp";
    let ok = false;
    try {
      ok = (await post("/habit-updated/cart/add.js", { items: [item] })).ok;
      if (ok && chosen === 3) await post("/habit-updated/cart/update.js", { discount: "HABITHAMPER3,HABITHAMPER5,HABITHAMPER7,HABITHAMPER8" });
    } catch (error) { ok = false; }
    if (ok && buyNow) { location.href = "/habit-updated/checkout"; return; }
    add.textContent = ok ? "Added ✓" : "Try again";
    if (ok) {
      window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
      setTimeout(() => window.dispatchEvent(new CustomEvent("habit:cart-open")), 450);
    }
    setTimeout(() => { add.disabled = false; render(); }, 1500);
  };

  cards.forEach((card) => card.addEventListener("click", () => { chosen = Number(card.dataset.hpk); render(); }));
  add.addEventListener("click", () => addPack(false));
  /* capture on window, so this runs before the theme's own add-to-cart handlers */
  window.addEventListener("click", (event) => {
    if (chosen === 1) return;
    const button = event.target.closest("[data-habit-buy-now], .habit-product-sticky__add");
    if (!button) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    addPack(button.matches("[data-habit-buy-now]"));
  }, true);
  document.addEventListener("click", (event) => { if (event.target.closest("[data-habit-variant-choice]")) setTimeout(render, 0); });
  document.addEventListener("change", (event) => { if (event.target.name === "habit_purchase_choice") render(); });
  render();
})();
