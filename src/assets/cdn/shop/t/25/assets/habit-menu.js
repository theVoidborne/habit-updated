/* Shop menu: add to cart without leaving the menu. */
(() => {
  const base = () => (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || "/";
  document.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-hmn-add]");
    if (!button || button.disabled) return;
    button.disabled = true;
    button.textContent = "Adding…";
    try {
      const res = await fetch(base() + "cart/add.js", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ items: [{ id: Number(button.dataset.hmnAdd), quantity: 1 }] }) });
      if (!res.ok) throw new Error("add failed");
      button.textContent = "Added ✓";
      button.classList.add("is-done");
      /* the theme refreshes its cart count and drawer on this */
      window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
    } catch (error) {
      button.textContent = "Try again";
    }
    setTimeout(() => {
      button.disabled = false;
      button.classList.remove("is-done");
      button.textContent = "Add";
    }, 1800);
  });
})();
