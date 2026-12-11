/* About us and Contact: label viewer, booking message, copy number, one video at a time. */
(() => {
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  $$("[data-label]").forEach((jar) => jar.addEventListener("click", () => {
    $$("[data-label]").forEach((other) => {
      other.classList.toggle("is-on", other === jar);
      other.setAttribute("aria-pressed", String(other === jar));
    });
    $$("[data-sheet]").forEach((sheet) => (sheet.hidden = sheet.dataset.sheet !== jar.dataset.label));
  }));

  const videos = $$(".hab video");
  videos.forEach((v) => v.addEventListener("play", () => videos.forEach((o) => { if (o !== v) o.pause(); })));

  /* booking only writes the WhatsApp message; the visitor sends it */
  $$("[data-book]").forEach((form) => {
    const days = form.querySelector("[data-days]");
    for (let i = 1; i <= 6; i++) {
      const date = new Date();
      date.setDate(date.getDate() + i);
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.pick = "day";
      button.dataset.value = date.toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "short" });
      button.setAttribute("aria-pressed", "false");
      const top = document.createElement("small");
      const bottom = document.createElement("b");
      top.textContent = i === 1 ? "Tmrw" : date.toLocaleDateString("en-IN", { weekday: "short" });
      bottom.textContent = date.getDate();
      button.append(top, bottom);
      days.append(button);
    }
    const chosen = {};
    const name = form.querySelector("[data-name]");
    const write = () => {
      const who = name.value.trim();
      let text = `Hi Dr. Aneet, ${who ? `I am ${who}. ` : ""}I would like to book a free consultation.`;
      if (chosen.topic) text += ` It is about: ${chosen.topic}.`;
      if (chosen.day || chosen.time) text += ` Best for me: ${[chosen.day, chosen.time?.toLowerCase()].filter(Boolean).join(", ")}.`;
      form.querySelector("[data-preview]").textContent = text;
      form.querySelector("[data-send]").href = `${form.dataset.number}?text=${encodeURIComponent(text)}`;
    };
    form.addEventListener("click", (event) => {
      const button = event.target.closest("[data-pick]");
      if (!button) return;
      const kind = button.dataset.pick;
      const on = button.getAttribute("aria-pressed") !== "true";
      $$(`[data-pick="${kind}"]`, form).forEach((o) => o.setAttribute("aria-pressed", "false"));
      button.setAttribute("aria-pressed", String(on));
      chosen[kind] = on ? button.dataset.value || button.textContent : "";
      write();
    });
    name.addEventListener("input", write);
  });

  $$("[data-copy]").forEach((button) => button.addEventListener("click", async () => {
    const say = button.querySelector("[data-copy-say]");
    try {
      await navigator.clipboard.writeText(button.dataset.copy);
      say.textContent = "Copied ✓";
    } catch (error) {
      say.textContent = button.dataset.copy;
    }
    setTimeout(() => (say.textContent = "Copy it"), 2200);
  }));
})();
