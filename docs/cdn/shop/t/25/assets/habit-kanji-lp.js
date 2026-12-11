/* Kanji landing page: add a pack, play a video, show the bottom bar once the opening offer is gone.
   Packs are multiples of the live 6-bottle product, so the cart charges what the card says. */
(() => {
  const root = document.querySelector(".klp");
  if (!root) return;
  const SINGLE = 42831742664786, SIX = 42931341033554;
  const PACKS = {
    1: { id: SINGLE, quantity: 1 },
    6: { id: SIX, quantity: 1, properties: { Pack: "Pack of 6" } },
    12: { id: SIX, quantity: 2, properties: { Pack: "Pack of 12" } },
    24: { id: SIX, quantity: 4, properties: { Pack: "Monthly pack", Delivery: "12 bottles every 2 weeks" } },
    72: { id: SIX, quantity: 12, properties: { Pack: "Quarter pack", Delivery: "12 bottles every 2 weeks" } },
  };

  root.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-klp-add]");
    if (!button || button.disabled) return;
    const label = button.textContent;
    button.disabled = true;
    button.textContent = "Adding…";
    let ok = false;
    try {
      const res = await fetch("/habit-updated/cart/add.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({ items: [PACKS[button.dataset.klpAdd]] }) });
      ok = res.ok;
    } catch (error) { ok = false; }
    button.textContent = ok ? "Added ✓" : "Try again";
    if (ok) {
      /* the theme refreshes its cart count and drawer on these */
      window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
      setTimeout(() => window.dispatchEvent(new CustomEvent("habit:cart-open")), 450);
    }
    setTimeout(() => { button.disabled = false; button.textContent = label; }, 1600);
  });

  root.querySelectorAll(".klp-video").forEach((tile) => {
    const id = tile.dataset.yt;
    if (!id) return;
    tile.classList.add("has-video");
    tile.style.backgroundImage = `url(https://i.ytimg.com/vi/${encodeURIComponent(id)}/hqdefault.jpg)`;
    tile.addEventListener("click", () => {
      const frame = document.createElement("iframe");
      frame.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(id)}?autoplay=1&rel=0`;
      frame.allow = "autoplay; encrypted-media; picture-in-picture";
      frame.allowFullscreen = true;
      frame.title = "Kanji video";
      const box = Object.assign(document.createElement("div"), { className: "klp-video" });
      box.append(frame);
      tile.replaceWith(box);
    });
  });
})();
