/* Footer sign-up: email in, Club card and welcome reward out. Uses the same member record as the
   cart (HabitPoints), so the reward is waiting there. Preview build: nothing is emailed; on the live
   shop this needs customer accounts and a loyalty app. */
(() => {
  const root = document.querySelector("[data-hfc]");
  if (!root) return;
  const form = root.querySelector("form");
  const face = root.querySelector("[data-hfc-face]");
  const err = root.querySelector(".hfc-err");
  const BOOK = "habit-club-book";
  const book = () => { try { return JSON.parse(localStorage.getItem(BOOK)) || {}; } catch { return {}; } };
  const say = (text, field) => { err.textContent = text; err.hidden = !text; field?.focus(); };

  function draw() {
    const m = window.HabitPoints?.read();
    root.classList.toggle("is-member", Boolean(m));
    form.hidden = Boolean(m);
    root.querySelector(".hfc-done").hidden = !m;
    if (!m) return;
    face.textContent = m.name;
    const worth = Math.round((m.points * (window.HabitRules?.pointValue || 50)) / 100);
    root.querySelector("[data-hfc-title]").textContent = `Your card is ready, ${m.name}.`;
    root.querySelector("[data-hfc-sub]").textContent = `${m.points} points on it, worth ₹${worth}. Use them in your cart.`;
    root.querySelector(".hfc-done").textContent = `Shop and use my ₹${worth} →`;
  }

  form.addEventListener("input", () => { say(""); face.textContent = form.elements.first.value.trim() || "Your name"; });
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const H = window.HabitPoints;
    const email = form.elements["contact[email]"].value.trim();
    const typed = form.elements.first.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return say("That email looks incomplete.", form.elements["contact[email]"]);
    if (!H) return say("One moment, then try again.");
    const known = book()[email.toLowerCase()];
    if (known) H.save({ ...known, back: true });
    else {
      const guess = email.split("@")[0].split(/[._+\d-]/)[0] || "Friend";
      const name = typed || guess[0].toUpperCase() + guess.slice(1, 14);
      const d = new Uint32Array(2);
      crypto.getRandomValues(d);
      H.save({ name, email, number: (String(d[0]) + String(d[1])).padEnd(8, "0").slice(0, 8),
        since: new Date().toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric" }), use: "cash" });
      try { localStorage.setItem(BOOK, JSON.stringify({ ...book(), [email.toLowerCase()]: H.read() })); } catch {}
      H.toast("Your HABIT card is ready", "₹25 is waiting in your cart");
    }
    root.classList.add("is-new");
    draw();
  });

  window.addEventListener("habit:points", draw);
  if (document.readyState === "complete") draw();
  else window.addEventListener("load", draw);
})();
