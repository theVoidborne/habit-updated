/* HABIT Points, wherever the shopper is: the member record, the earning maths, and the small
   places points show up (thumb bar badge, home strip, cart drawer, product page).
   Preview build: the record lives in this browser only. On Shopify a loyalty app holds it. */
(() => {
  const R = window.HabitRules;
  if (!R) return;
  const KEY = "habit-club";
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  const complete = (m) => ({
    points: R.welcome, earned: R.welcome, tier: "club", cups: 0, lastCup: "", waiting: 0,
    bought: [], rewards: [], done: {}, log: [{ p: R.welcome, why: "Welcome points", d: m.since }], ...m,
  });
  const read = () => { try { const m = JSON.parse(localStorage.getItem(KEY)); return m ? complete(m) : null; } catch { return null; } };
  const save = (m) => {
    try { m ? localStorage.setItem(KEY, JSON.stringify(m)) : localStorage.removeItem(KEY); } catch {}
    paint();
    window.dispatchEvent(new CustomEvent("habit:points"));
  };
  const earnFor = (paise, tier) => Math.floor((paise / R.paisePerPoint) * R.multiplier[tier || read()?.tier || "club"]);
  const nextReward = (points) => R.rewards.find((r) => r.cost > points) || null;
  const today = () => new Date().toLocaleDateString("en-CA");
  const nice = () => new Date().toLocaleDateString("en-IN", { day: "numeric", month: "short" });

  /* add points to a record (the caller saves); crossing the line opens Reserve */
  const give = (m, p, why) => {
    m.points += p;
    if (p > 0) m.earned += p;
    m.log.unshift({ p, why, d: nice() });
    if (m.tier === "club" && m.earned >= R.reserveAt) {
      m.tier = "reserve";
      m.log.unshift({ p: 0, why: "Reserve card unlocked", d: nice() });
      return true;
    }
    return false;
  };

  let timer = 0;
  const toast = (title, text) => {
    let box = document.querySelector(".hp-toast");
    if (!box) {
      box = document.createElement("div");
      box.className = "hp-toast";
      box.setAttribute("role", "status");
      box.append(document.createElement("b"), document.createElement("span"));
      document.body.append(box);
    }
    box.firstChild.textContent = title;
    box.lastChild.textContent = text;
    box.classList.remove("is-on"); void box.offsetWidth; box.classList.add("is-on");
    clearTimeout(timer);
    timer = setTimeout(() => box.classList.remove("is-on"), 3600);
  };

  const logCup = () => {
    const m = read();
    if (!m || m.lastCup === today()) return;
    m.cups = m.cups >= R.cups ? 1 : m.cups + 1;
    m.lastCup = today();
    const bonus = R.cupBonus[m.cups] || 0;
    m.waiting += R.cup + bonus;
    save(m);
    toast(`Cup ${m.cups} of ${R.cups} ✓`, bonus ? `+${R.cup + bonus} bonus points, landing with your next delivery` : `+${R.cup} points, landing with your next delivery`);
  };

  const paint = () => {
    const m = read();
    $$("[data-tab-club]").forEach((tab) => {
      let badge = tab.querySelector(".hp-badge");
      if (!m) return badge?.remove();
      if (!badge) { badge = document.createElement("em"); badge.className = "hp-badge"; tab.append(badge); }
      badge.textContent = `✦ ${m.points}`;
    });
    $$("[data-points-strip]").forEach((strip) => {
      strip.hidden = !m;
      if (!m) return;
      const next = nextReward(m.points);
      const logged = m.lastCup === today();
      strip.querySelector("[data-hp-who]").textContent = `${m.name} · ${m.points} ✦`;
      strip.querySelector("[data-hp-next]").textContent = next ? `${next.cost - m.points} more for ${next.short}` : "A reward is ready to unlock";
      strip.querySelector("[data-hp-bar]").style.width = next ? `${(m.points * 100) / next.cost}%` : "100%";
      const cup = strip.querySelector("[data-hp-cup]");
      cup.disabled = logged;
      cup.textContent = logged ? "Cup logged ✓" : `Log today’s cup +${R.cup}`;
    });
    $$("[data-hp-have]").forEach((el) => (el.textContent = m ? `${m.points} ✦ saved` : ""));
  };

  /* the cart drawer says what this order is worth */
  const drawer = async () => {
    const foot = document.querySelector(".habit-cart-drawer__foot");
    if (!foot) return;
    const cart = await fetch("/habit-updated/cart.js", { headers: { Accept: "application/json" } }).then((r) => r.json()).catch(() => null);
    if (!cart) return;
    let line = foot.querySelector(".hp-drawer");
    if (!cart.item_count) return line?.remove();
    if (!line) { line = document.createElement("a"); line.className = "hp-drawer"; line.href = "/habit-updated/pages/club/"; foot.prepend(line); }
    const m = read();
    line.textContent = `✦ This order earns ${earnFor(cart.total_price)} HABIT points` + (m ? "" : " · Join free to keep them →");
  };

  window.HabitPoints = { read, save, give, earnFor, nextReward, toast, logCup, today, drawer };

  $$("[data-hp-cup]").forEach((b) => b.addEventListener("click", (e) => { e.preventDefault(); logCup(); }));
  new MutationObserver(() => { if (document.body.classList.contains("habit-cart-open")) drawer(); })
    .observe(document.body, { attributes: true, attributeFilter: ["class"] });
  let wait = 0;
  $$(".cart-n").forEach((el) => new MutationObserver(() => { clearTimeout(wait); wait = setTimeout(drawer, 250); })
    .observe(el, { childList: true, characterData: true, subtree: true }));
  paint();
  drawer();
})();
