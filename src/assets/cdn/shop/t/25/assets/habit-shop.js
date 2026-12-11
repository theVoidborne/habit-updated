/* Shop all (hsp-): tap a range to see only that range. The choice sits in the address (#brew),
   so a link can open the shop on one range and Back works. */
(() => {
  const nav = document.querySelector(".hsp-nav");
  if (!nav) return;
  const wrap = nav.parentElement;
  const status = document.querySelector(".hsp-status");
  const NAMES = { brew: "Brew", stir: "Stir", pour: "Kanji" };
  const HASH = { brew: "brew", stir: "stir", pour: "kanji" };
  const cards = wrap.querySelectorAll("article[data-range]");
  const parts = wrap.querySelectorAll("[data-range]");
  const fromAddress = () => Object.keys(HASH).find((k) => `#${HASH[k]}` === location.hash) || "";

  /* the bar stays under the site header while scrolling */
  const header = document.querySelector(".habit-header, header.hdr, #shopify-section-habit-header header, header");
  const place = () => {
    const h = header && /sticky|fixed/.test(getComputedStyle(header.closest(".shopify-section") || header).position + getComputedStyle(header).position)
      ? header.getBoundingClientRect().height : 0;
    nav.style.top = `${Math.round(h)}px`;
  };
  place();
  window.addEventListener("resize", place);

  function show(range) {
    for (const el of parts) el.hidden = Boolean(range) && el.dataset.range !== range;
    for (const b of nav.querySelectorAll("[data-hsp]")) b.setAttribute("aria-pressed", String(b.dataset.hsp === range));
    nav.classList.toggle("has-pick", Boolean(range));
    const n = [...cards].filter((c) => !c.hidden).length;
    status.querySelector("span").textContent = range ? `Showing ${n} in ${NAMES[range]}` : `Showing all ${n}`;
    status.querySelector("button").hidden = !range;
  }

  wrap.addEventListener("click", (e) => {
    const button = e.target.closest("[data-hsp]");
    if (!button) return;
    const range = button.getAttribute("aria-pressed") === "true" ? "" : button.dataset.hsp;
    history.replaceState(null, "", range ? `#${HASH[range]}` : location.pathname + location.search);
    show(range);
    /* if they had scrolled down, bring the first products of the choice into view */
    const top = status.getBoundingClientRect().top - nav.getBoundingClientRect().bottom;
    if (top < 0) window.scrollBy({ top: top - 8, behavior: "smooth" });
  });
  window.addEventListener("hashchange", () => show(fromAddress()));
  show(fromAddress());
})();
