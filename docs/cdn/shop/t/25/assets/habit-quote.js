/* Bulk quote: four fields become a WhatsApp message. The visitor presses send in WhatsApp. */
(() => {
  document.querySelectorAll("[data-bulk]").forEach((box) => {
    const form = box.querySelector("form");
    const error = box.querySelector(".hbq-error");
    const done = box.querySelector(".hbq-done");
    const again = box.querySelector("[data-again]");
    const doors = [...box.querySelectorAll("[data-door]")];
    const value = (name) => form.elements.namedItem(name).value.trim();

    /* arriving from an ad or a hamper page: ?for=wedding picks the picture, ?box= starts the message */
    const params = new URLSearchParams(location.search);
    const door = { corporate: "Teams and clients", wedding: "Weddings", events: "Events" }[params.get("for")];
    doors.forEach((d) => d.setAttribute("aria-pressed", String(d.dataset.door === door)));
    const slug = (params.get("box") || "").replace(/[^a-z-]/g, "");
    if (slug) form.elements.namedItem("message").value = "About the " + slug.replace(/-/g, " ") + " box.";

    /* one optional tap says who it is for; tapping again clears it */
    doors.forEach((door) => door.addEventListener("click", () => {
      const on = door.getAttribute("aria-pressed") !== "true";
      doors.forEach((d) => d.setAttribute("aria-pressed", String(on && d === door)));
    }));

    const checks = {
      name: (v) => (v ? "" : "Please add your name."),
      phone: (v) => (v.replace(/\D/g, "").length >= 10 ? "" : "Please add a 10-digit phone number."),
      email: (v) => (!v || /^\S+@\S+\.\S+$/.test(v) ? "" : "That email looks incomplete."),
    };

    form.addEventListener("input", (e) => {
      e.target.removeAttribute("aria-invalid");
      error.hidden = true;
    });

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      let first = null, say = "";
      Object.entries(checks).forEach(([name, check]) => {
        const field = form.elements.namedItem(name);
        const problem = check(value(name));
        field.toggleAttribute("aria-invalid", !!problem);
        if (problem) field.setAttribute("aria-invalid", "true");
        if (problem && !first) { first = field; say = problem; }
      });
      if (first) {
        error.textContent = say;
        error.hidden = false;
        done.hidden = true;
        first.focus();
        return;
      }
      const picked = doors.find((d) => d.getAttribute("aria-pressed") === "true");
      const lines = [
        "Hi, I would like a quote for bulk gifting.",
        picked && "For: " + picked.dataset.door,
        "Name: " + value("name"),
        "Phone: " + value("phone"),
        value("email") && "Email: " + value("email"),
        value("message") && "Message: " + value("message"),
      ].filter(Boolean);
      const url = `https://wa.me/${box.dataset.wa}?text=${encodeURIComponent(lines.join("\n"))}`;
      again.href = url;
      done.hidden = false;
      window.open(url, "_blank", "noopener");
    });

    form.addEventListener("focusin", (e) => {
      if (e.target.matches("input,textarea")) document.body.classList.add("hbq-typing");
    });
    form.addEventListener("focusout", () => setTimeout(() => {
      if (!document.activeElement.matches("[data-bulk] input,[data-bulk] textarea")) document.body.classList.remove("hbq-typing");
    }, 150));
  });
})();
