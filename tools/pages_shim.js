/* Runs first on every page of the GitHub preview. Stands in for tools/serve.py:
   keeps the demo cart in the browser and adds the repo folder to site addresses.
   Nothing is sent anywhere. pages.py fills in the two placeholders below. */
(() => {
  const BASE = "__BASE__";
  const { products: PRODUCTS, standIns: STAND_INS, coupons: COUPONS } = __DATA__;
  const KEY = "habit-preview-cart";
  const CHECKOUT_DEALS = [990000000101, 990000000102, 990000000103];
  const VARIANTS = new Map(), DEALS = new Map();
  const img = (u) => (u && typeof u === "object" ? u.src || u.url : u) || null;

  for (const p of PRODUCTS) for (const v of p.variants || []) VARIANTS.set(v.id, [p, v]);
  for (const b of STAND_INS) {
    const v = { id: b.id, title: "Default Title", price: b.price, featured_image: b.image, compare_at_price: b.compare };
    if ("need" in b) DEALS.set(b.id, b);
    VARIANTS.set(b.id, [{ id: b.id, title: b.title, handle: b.url.replace(/\/$/, "").split("/").pop(), url: b.url, price: b.price, variants: [v] }, v]);
  }

  let state = { cart: [], codes: [] };
  const load = () => { try { state = JSON.parse(localStorage.getItem(KEY)) || state; } catch {} };
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch {} };
  const sorted = (o) => JSON.stringify(Object.entries(o || {}).sort());
  const hash = (s) => { let h = 5381; for (const c of s) h = (h * 33 + c.charCodeAt(0)) >>> 0; return h.toString(16); };
  const lineKey = (l) => `${l.variant_id}:${l.selling_plan ? "plan" : "local"}` + (Object.keys(l.properties || {}).length ? "-" + hash(sorted(l.properties)) : "");
  const LINE_FIELDS = ["line_price", "original_line_price", "final_line_price"];
  const sum = (a, f) => a.reduce((t, x) => t + f(x), 0);

  function cartJson() {
    let items = state.cart.map((line) => {
      const [p, v] = VARIANTS.get(line.variant_id), q = line.quantity;
      let price = v.price ?? p.price ?? 0, compare = v.compare_at_price || price, allocation = null;
      const list = price, named = v.title !== "Default Title";
      if (line.selling_plan) {
        compare = Math.max(compare, price);
        if (p.handle !== "kanji-monthly-subscription") price = Math.round(price * 0.85);
        allocation = { price, compare_at_price: list, selling_plan: { id: line.selling_plan, name: "Deliver every month, 15% off" } };
      }
      const image = img(v.featured_image) || img(p.featured_image);
      return {
        id: v.id, key: lineKey(line), variant_id: v.id, product_id: p.id, quantity: q,
        title: p.title + (named ? ` - ${v.title}` : ""), product_title: p.title, variant_title: named ? v.title : null,
        price, original_price: price, final_price: price, discounted_price: price,
        line_price: price * q, original_line_price: price * q, final_line_price: price * q,
        compare_at_price: compare, total_discount: 0, discounts: [], image, featured_image: { url: image, alt: p.title },
        url: p.url || `${BASE}/products/${p.handle}/?variant=${v.id}`, handle: p.handle,
        properties: line.properties || {}, selling_plan_allocation: allocation, options_with_values: [],
        requires_shipping: true, vendor: p.vendor, product_type: p.type, sku: v.sku,
      };
    });
    const original = sum(items, (i) => i.final_line_price);

    const counted = items.filter((i) => !(i.variant_id >= 990000000000 && i.variant_id < 1000000000000));
    const n = sum(counted, (i) => i.quantity);
    const [tier, percent] = [[8, 20], [7, 18], [5, 15], [3, 10]].find(([t]) => n >= t) || [0, 0];
    if (percent) for (const i of counted) {
      const plan = i.selling_plan_allocation;
      let off = Math.round((i.original_line_price * percent) / 100);
      if (plan) {
        const best = Math.round((plan.compare_at_price * i.quantity * (100 - percent)) / 100);
        if (best >= i.original_line_price) continue;
        off = i.original_line_price - best;
      }
      i.final_line_price = i.line_price = i.original_line_price - off;
      i.final_price = i.discounted_price = Math.round(i.final_line_price / i.quantity);
      i.total_discount = off;
      i.line_level_discount_allocations = [{ amount: off, discount_application: { title: `HABITHAMPER${tier}` } }];
    }

    const value = sum(items.filter((i) => !DEALS.has(i.variant_id)), (i) => i.final_line_price);
    const keep = [], kept = [], seen = new Set();
    items.forEach((item, x) => {
      const line = state.cart[x], id = item.variant_id, rule = DEALS.get(id);
      if (rule) {
        if (value < rule.need || seen.has(id) || (rule.code && !state.codes.includes(rule.code))) return;
        if (rule.kit && !state.cart.some((c) => (c.properties || {})._habit_kit === rule.kit)) return;
        seen.add(id);
        const limit = rule.max || 1;
        if (CHECKOUT_DEALS.includes(id)) {
          const extra = Math.max(0, item.quantity - limit);
          for (const k of LINE_FIELDS) item[k] = item.price * (item.quantity - extra) + item.compare_at_price * extra;
        } else if (item.quantity > limit) {
          line.quantity = item.quantity = limit;
          for (const k of LINE_FIELDS) item[k] = item.price * limit;
        }
      }
      keep.push(item); kept.push(line);
    });
    items = keep; state.cart = kept;

    let off = 0;
    const applied = [];
    const discount_codes = state.codes.map((code) => {
      let ok = code.toUpperCase().startsWith("HABITHAMPER");
      if (COUPONS.gifts.includes(code)) ok = items.some((i) => DEALS.get(i.variant_id)?.code === code);
      const take = (amount) => { ok = true; off += amount; applied.push({ title: code, total_allocated_amount: amount }); };
      for (const c of COUPONS.money) if (c.code === code && value >= c.need) take(c.off);
      const spend = /^HABITPTS-(\d{1,5})$/.exec(code);
      if (spend) {
        const worth = Math.min(+spend[1] * (COUPONS.pointValue || 0), Math.max(value - off, 0));
        if (worth) take(worth);
      }
      return { code, applicable: ok };
    });
    const total = sum(items, (i) => i.final_line_price) - off;
    save();
    return {
      token: "preview", note: null, attributes: {}, items, item_count: sum(items, (i) => i.quantity),
      total_price: total, original_total_price: original, items_subtotal_price: total, total_discount: original - total,
      total_weight: 0, currency: "INR", requires_shipping: items.length > 0, discount_codes,
      cart_level_discount_applications: applied,
    };
  }

  function add(item) {
    const id = Number(item.id), plan = Number(item.selling_plan) || null, properties = item.properties || {};
    if (!VARIANTS.has(id)) return false;
    const same = state.cart.find((l) => l.variant_id === id && l.selling_plan === plan && sorted(l.properties) === sorted(properties));
    const quantity = Number(item.quantity) || 1;
    if (same) same.quantity += quantity;
    else state.cart.push({ variant_id: id, quantity, properties, selling_plan: plan });
    return true;
  }

  function setQty(ref, quantity, byLine, plan) {
    quantity = Number(quantity) || 0;
    let i = byLine ? Number(ref) - 1 : state.cart.findIndex((l) => lineKey(l) === String(ref));
    if (!byLine && i < 0) {
      const [id, kind] = String(ref).split(":");
      const found = state.cart.map((l, n) => n).filter((n) => state.cart[n].variant_id === Number(id));
      i = (kind && found.find((n) => !!state.cart[n].selling_plan === kind.startsWith("plan"))) ?? found[0] ?? -1;
    }
    const line = state.cart[i];
    if (!line) return;
    if (plan !== undefined) line.selling_plan = Number(plan) || null;
    if (quantity <= 0) state.cart.splice(i, 1);
    else line.quantity = quantity;
  }

  function readBody(body) {
    if (!body) return {};
    let pairs;
    if (typeof body === "string") {
      if (/^\s*[{[]/.test(body)) { try { return JSON.parse(body); } catch { return {}; } }
      pairs = new URLSearchParams(body);
    } else if (body instanceof FormData || body instanceof URLSearchParams) pairs = body;
    else return {};
    const data = {}, items = {}, updates = {}, properties = {};
    for (const [k, v] of pairs) {
      let m;
      if ((m = /^items\[(\d+)\]\[(\w+)\](?:\[(.+)\])?$/.exec(k))) {
        const it = (items[m[1]] ||= {});
        if (m[3]) (it[m[2]] ||= {})[m[3]] = v; else it[m[2]] = v;
      } else if ((m = /^updates\[(.+)\]$/.exec(k))) updates[m[1]] = v;
      else if ((m = /^properties\[(.+)\]$/.exec(k))) properties[m[1]] = v;
      else data[k] ??= v;
    }
    if (Object.keys(items).length) data.items = Object.keys(items).sort((a, b) => a - b).map((k) => items[k]);
    if (Object.keys(updates).length) data.updates = updates;
    if (Object.keys(properties).length) data.properties = properties;
    return data;
  }

  const reply = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json" } });

  function answer(path, query, body) {
    load();
    if (/^\/cart(\.js|\.json)$/.test(path)) return reply(cartJson());
    if (path.startsWith("/cart/add")) {
      const data = readBody(body), added = (data.items || [data]).map(add);
      if (!added.some(Boolean)) return reply({ status: 422, message: "Unknown variant", description: "Not in this preview" }, 422);
      const cart = cartJson();
      return reply(data.items ? { items: cart.items } : cart.items[cart.items.length - 1]);
    }
    if (path.startsWith("/cart/change")) {
      const d = readBody(body);
      "line" in d ? setQty(d.line, d.quantity, true, d.selling_plan) : setQty(d.id, d.quantity, false, d.selling_plan);
      return reply(cartJson());
    }
    if (path.startsWith("/cart/update")) {
      const d = readBody(body);
      if ("discount" in d) state.codes = String(d.discount).split(",").filter(Boolean);
      for (const [k, v] of Object.entries(d.updates || {})) setQty(k, v);
      return reply(cartJson());
    }
    if (path.startsWith("/cart/clear")) { state = { cart: [], codes: [] }; return reply(cartJson()); }
    if (path.startsWith("/search/suggest")) {
      const q = (query.get("q") || "").toLowerCase();
      const products = PRODUCTS.filter((p) => (p.title + " " + (p.tags || []).join(" ")).toLowerCase().includes(q)).slice(0, 6).map((p) => ({
        title: p.title, handle: p.handle, url: `${BASE}/products/${p.handle}/`, image: img(p.featured_image),
        featured_image: { url: img(p.featured_image) }, price: (p.price / 100).toFixed(2), variants: p.variants || [], available: p.available ?? true,
      }));
      return reply({ resources: { results: { products, queries: [], collections: [], pages: [], articles: [] } } });
    }
    if (path.startsWith("/recommendations/products")) {
      const id = Number(query.get("product_id"));
      return reply({ products: PRODUCTS.filter((p) => p.id !== id).slice(0, 8).map((p) => ({ ...p, url: `${BASE}/products/${p.handle}/` })) });
    }
    return null;
  }

  const strip = (path) => (path === BASE || path.startsWith(BASE + "/") ? path.slice(BASE.length) || "/" : path);

  const realFetch = window.fetch.bind(window);
  window.fetch = async (input, options = {}) => {
    const url = new URL(typeof input === "string" || input instanceof URL ? input : input.url, location.href);
    if (url.origin !== location.origin) return realFetch(input, options);
    const path = strip(url.pathname);
    const local = answer(path, url.searchParams, options.body);
    if (local) return local;
    url.pathname = BASE + path;
    return realFetch(url, options);
  };

  addEventListener("submit", (e) => {
    const form = e.target;
    if (e.defaultPrevented || (form.getAttribute("method") || "get").toLowerCase() !== "post") return;
    e.preventDefault();
    const path = strip(new URL(form.getAttribute("action") || "", location.href).pathname);
    if (path.startsWith("/cart/add")) {
      answer(path, new URLSearchParams(), new FormData(form));
      location.href = BASE + "/cart/";
    } else if (path.startsWith("/cart")) location.href = BASE + "/checkout/";
    else alert("This is a preview, so the form is switched off. Nothing was sent.");
  });
})();
