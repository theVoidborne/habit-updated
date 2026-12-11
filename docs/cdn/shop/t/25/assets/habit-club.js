/* HABIT Club: join on the page, then your card, rewards and referral.
   Preview build: no account is created and nothing is sent; details stay in this browser. */
(() => {
  const club = document.querySelector("[data-club]");
  if (!club) return;
  const $ = (s) => club.querySelector(s);
  const $$ = (s) => [...club.querySelectorAll(s)];
  const R = window.HabitRules;
  const H = window.HabitPoints;
  const { read, save } = H;
  const arts = JSON.parse(club.dataset.arts);
  const cap = (t) => t[0].toUpperCase() + t.slice(1);

  const form = $("[data-join]");
  const inName = $("[data-in-name]");
  const inEmail = $("[data-in-email]");
  const inCode = $("[data-in-code]");
  const error = $("[data-error]");
  let step = 1;

  const setName = (name) => $$("[data-name]").forEach((el) => (el.textContent = name));
  const say = (text, field) => { error.textContent = text; error.hidden = !text; if (field) field.focus(); };
  const go = (n) => {
    step = n;
    form.querySelectorAll("[data-step]").forEach((el) => (el.hidden = el.dataset.step !== String(n)));
    say("");
  };

  const text = (sel, value) => $$(sel).forEach((el) => (el.textContent = value));

  /* everything on the member side is drawn from the record, so any change just redraws */
  const render = (m) => {
    setName(m.name);
    text("[data-number]", "HBT " + m.number.replace(/(\d{4})/g, "$1 ").trim());
    text("[data-last]", "* " + m.number.slice(-4));
    text("[data-since]", "Joined " + m.since);
    text("[data-tier]", cap(m.tier));
    text("[data-points]", m.points);
    $("[data-art]").src = arts[m.tier];
    const tag = m.name.toUpperCase().replace(/[^A-Z]/g, "").slice(0, 8) || "FRIEND";
    text("[data-code]", tag + "-" + m.number.slice(-4));
    $("[data-birthday]").value = m.birthday || "";

    /* the ring always points at the closest reward */
    const next = H.nextReward(m.points);
    const ring = $("[data-ring]");
    const arc = $("[data-arc]");
    arc.style.setProperty("--len", Math.min(1, next ? m.points / next.cost : 1) * +arc.dataset.arc);
    const line = $("[data-next]");
    line.replaceChildren(Object.assign(document.createElement("b"), { textContent: next ? `${next.cost - m.points} points to ${next.short}.` : "Every reward is within reach." }),
      next ? ` That is about ₹${((next.cost - m.points) * R.paisePerPoint / 100).toLocaleString("en-IN")} of shopping.` : " Pick one below.");
    requestAnimationFrame(() => setTimeout(() => ring.classList.add("is-drawn"), 150));

    /* fifteen cups */
    const logged = m.lastCup === H.today();
    text("[data-cups]", m.cups);
    $$("[data-dot]").forEach((d) => d.classList.toggle("is-on", +d.dataset.dot <= m.cups));
    text("[data-waiting]", m.waiting ? `${m.waiting} ✦ waiting` : "");
    const cup = $("[data-cup]");
    cup.disabled = logged;
    cup.textContent = logged ? "Counted. See you tomorrow ✓" : "Log today’s cup";

    /* Reserve: earned points count, spending them never takes you back */
    const inReserve = m.tier === "reserve";
    $("[data-reserve]").classList.toggle("is-in", inReserve);
    text("[data-reserve-title]", inReserve ? "You are in Reserve" : `${R.reserveAt - m.earned} points to Reserve`);
    text("[data-reserve-text]", inReserve ? `${R.multiplier.reserve}× points on every order from now.` : `${m.earned} of ${R.reserveAt} collected. Spending points keeps your progress.`);
    $("[data-reserve-bar]").style.width = Math.min(100, (m.earned * 100) / R.reserveAt) + "%";
    $("[data-reserve-join]").hidden = inReserve;
    $$("[data-sheet-card]").forEach((row) => {
      const mine = row.dataset.sheetCard === m.tier;
      const open = mine || (inReserve && row.dataset.sheetCard === "club");
      row.className = mine ? "is-mine" : open ? "" : "is-locked";
      row.querySelector("[data-tick]").textContent = mine ? "✓" : open ? "" : "🔒";
      if (mine && inReserve) row.querySelector("small").textContent = "* " + m.number.slice(-4);
    });

    /* redeem and won rewards */
    R.rewards.forEach((r) => {
      const btn = $(`[data-redeem="${r.id}"]`);
      const gap = r.cost - m.points;
      btn.disabled = gap > 0;
      btn.textContent = gap > 0 ? `${gap} points to go` : "Unlock reward";
      $(`[data-meter="${r.id}"]`).style.width = Math.min(100, (m.points * 100) / r.cost) + "%";
    });
    $("[data-won]").replaceChildren(...m.rewards.map((title) => {
      const el = document.createElement("div");
      el.className = "hc-won";
      el.append(Object.assign(document.createElement("b"), { textContent: title }),
        Object.assign(document.createElement("a"), { textContent: "Use it", href: "/habit-updated/collections/all", className: "hc-gold hc-gold--small" }));
      return el;
    }));

    /* the daily four */
    const missing = [];
    $$("[data-four]").forEach((li) => {
      const got = m.bought.includes(li.dataset.four);
      li.classList.toggle("is-got", got);
      if (!got) missing.push(li.dataset.id);
    });
    text("[data-four-count]", m.done.four ? "Done. Points added ✓" : `${4 - missing.length} of 4 delivered`);
    const add = $("[data-four-add]");
    add.hidden = !missing.length;
    add.dataset.addAll = missing.join(",");

    $("[data-log]").replaceChildren(...m.log.slice(0, 6).map((row) => {
      const li = document.createElement("li");
      li.className = row.p < 0 ? "is-spent" : "";
      li.append(Object.assign(document.createElement("b"), { textContent: row.p ? `${row.p > 0 ? "+" : "−"}${Math.abs(row.p)} ✦` : "✦" }),
        Object.assign(document.createElement("span"), { textContent: row.why }),
        Object.assign(document.createElement("small"), { textContent: row.d }));
      return li;
    }));
  };

  const show = (member, scroll) => {
    $("[data-guest]").hidden = !!member;
    $("[data-member]").hidden = !member;
    if (member) render(member);
    else {
      $("[data-ring]").classList.remove("is-drawn");
      $("[data-flip]").classList.remove("is-turned");
      form.reset(); setName(""); go(1);
    }
    if (scroll) window.scrollTo({ top: 0, behavior: "auto" });
  };

  inName.addEventListener("input", () => setName(inName.value.trim()));

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const name = inName.value.trim();
    const email = inEmail.value.trim();
    if (step === 1) {
      if (name.length < 2) return say("Type your first name for the card.", inName);
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return say("That email looks incomplete.", inEmail);
      $("[data-sent]").textContent = email;
      go(2);
      inCode.focus();
      return;
    }
    if (!/^\d{6}$/.test(inCode.value.trim())) return say("The code has 6 digits.", inCode);
    const digits = new Uint32Array(2);
    crypto.getRandomValues(digits);
    const number = (String(digits[0]) + String(digits[1])).padEnd(8, "0").slice(0, 8);
    const since = new Date().toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric" });
    save({ name, email, number, since });
    show(read(), true);
    H.toast(`+${R.welcome} ✦ welcome points`, `You are halfway to ${R.rewards[0].short}`);
  });
  inCode.addEventListener("input", () => { inCode.value = inCode.value.replace(/\D/g, ""); });
  $("[data-back]").addEventListener("click", () => { go(1); inEmail.focus(); });
  $("[data-signout]").addEventListener("click", () => { save(null); show(null, true); });

  const card = $("[data-flip]");
  card.addEventListener("click", () => card.classList.toggle("is-turned"));

  const sheet = $("[data-sheet]");
  $("[data-sheet-open]").addEventListener("click", () => sheet.showModal());
  $("[data-sheet-close]").addEventListener("click", () => sheet.close());
  sheet.addEventListener("click", (e) => { if (e.target === sheet && e.clientY < sheet.getBoundingClientRect().top) sheet.close(); });

  $$("[data-rtab]").forEach((tab) => tab.addEventListener("click", () => {
    $$("[data-rtab]").forEach((t) => t.setAttribute("aria-selected", String(t === tab)));
    $$("[data-rpanel]").forEach((p) => (p.hidden = p.dataset.rpanel !== tab.dataset.rtab));
  }));

  /* every action that changes points goes through here */
  const change = (fn) => {
    const m = read();
    if (!m) return;
    const note = fn(m);
    if (note === false) return;
    save(m);
    if (note) H.toast(...note);
  };
  window.addEventListener("habit:points", () => { const m = read(); if (m) render(m); });

  $("[data-birthday]").addEventListener("change", (e) => change((m) => {
    m.birthday = e.target.value;
    if (!e.target.value || m.done.birthday) return null;
    m.done.birthday = true;
    H.give(m, R.birthday, "Birthday month added");
    return [`+${R.birthday} ✦`, "Your birthday cup is saved"];
  }));

  $("[data-cup]").addEventListener("click", () => H.logCup());

  $$("[data-redeem]").forEach((btn) => btn.addEventListener("click", () => change((m) => {
    const r = R.rewards.find((x) => x.id === btn.dataset.redeem);
    if (m.points < r.cost) return false;
    H.give(m, -r.cost, r.title);
    m.rewards.unshift(r.title);
    return ["Reward unlocked ✓", "You will find it in My rewards"];
  })));

  $("[data-reserve-join]").addEventListener("click", () => H.toast("Reserve · ₹" + R.reserveFee + " a year", "On the real store this opens checkout"));

  /* preview only: lets the owner see points land without a real order */
  $('[data-demo="deliver"]').addEventListener("click", async () => {
    const cart = await fetch("/habit-updated/cart.js", { headers: { Accept: "application/json" } }).then((r) => r.json());
    if (!cart.item_count) return H.toast("Your basket is empty", "Add something, then deliver it");
    await fetch("/habit-updated/cart/clear.js", { method: "POST" });
    window.dispatchEvent(new PageTransitionEvent("pageshow", { persisted: true }));
    const cashed = (cart.discount_codes || []).map((d) => /^HABITPTS-(\d+)$/.exec(d.code)).find(Boolean);
    const pouch = (cart.discount_codes || []).some((d) => d.code === "HABITPOINTSGE" && d.applicable);
    change((m) => {
      if (cashed) H.give(m, -Number(cashed[1]), "Points off an order");
      if (pouch) H.give(m, -R.rewards.find((r) => r.id === "pouch").cost, "Golden Elixir pouch, with points");
      m.use = "";
      const sunday = new Date().getDay() === 0 ? 2 : 1;
      const points = H.earnFor(cart.total_price, m.tier) * sunday;
      let total = points;
      let opened = H.give(m, points, sunday > 1 ? "Order delivered, Sunday double" : "Order delivered");
      if (m.waiting) { total += m.waiting; opened = H.give(m, m.waiting, "Daily cup bonus") || opened; m.waiting = 0; }
      m.bought = [...new Set([...m.bought, ...cart.items.map((i) => i.handle)])];
      if (!m.done.four && $$("[data-four]").every((li) => m.bought.includes(li.dataset.four))) {
        m.done.four = true; total += R.four; opened = H.give(m, R.four, "The daily four, complete") || opened;
      }
      return opened ? ["Reserve unlocked ✦", `+${total} points, and a new card`] : [`+${total} ✦ landed`, "Your order was delivered"];
    });
    window.dispatchEvent(new CustomEvent("habit:cart-updated"));
  });
  $('[data-demo="day"]').addEventListener("click", () => change((m) => { m.lastCup = ""; return ["A new day", "You can log another cup"]; }));

  const share = $("[data-share]");
  share.addEventListener("click", async () => {
    const text = `Join me on Dr. Aneet’s HABIT Club. Use my code ${$("[data-code]").textContent} for ₹200 off your first order.`;
    try {
      if (navigator.share) await navigator.share({ text });
      else { await navigator.clipboard.writeText(text); share.textContent = "Invite copied ✓"; }
    } catch {}
  });

  /* a name typed on the home page arrives with the shopper */
  const given = new URLSearchParams(location.search).get("name");
  const member = read();
  show(member);
  if (!member && given) { inName.value = given.slice(0, 18); setName(inName.value); }
})();
