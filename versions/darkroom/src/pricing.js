/* The order form: ticks add up from the listed prices only. */
const d = document, f = d.querySelector("[data-est]"), $ = s => f.querySelector(s), rows = [...f.querySelectorAll(".row")], money = n => "$" + Math.round(n).toLocaleString("en-AU");
const out = $(".est-total output"), list = $(".est-list"), KEY = "mdg-estimate";
const get = r => { const i = r.querySelector("input"), o = r.querySelector(".step output"); return { i, o, n: o ? +o.textContent : 1, step: r.querySelector(".step") }; };
function sum() {
  let total = 0, from = false, pct = 0; const lines = [], kinds = new Set();
  rows.forEach(r => { const { i, n, step } = get(r); r.classList.toggle("on", i.checked); if (step) step.hidden = !i.checked; if (!i.checked) return; kinds.add(i.dataset.k || ""); if (i.dataset.price.endsWith("%")) { pct = parseFloat(i.dataset.price); return; }
    const v = +i.dataset.price * n; total += v; from = from || !!i.dataset.from; lines.push([i.dataset.name + (n > 1 ? ` × ${n}` : ""), (i.dataset.from ? "from " : "") + money(v)]); });
  if (pct && total) { const v = total * pct / 100; total += v; lines.push([`Public holiday, ${pct}%`, money(v)]); }
  list.replaceChildren(...lines.map(([a, b]) => { const li = d.createElement("li"), s = d.createElement("span"), t = d.createElement("b"); s.textContent = a; t.textContent = b; li.append(s, t); return li; }));
  out.textContent = money(total); f.classList.toggle("has", lines.length > 0); f.classList.toggle("from", from); $(".est-warn").hidden = !(kinds.has("single") && !kinds.has("bridal"));
  try { lines.length ? sessionStorage.setItem(KEY, JSON.stringify({ lines, total: (from ? "from " : "") + money(total), kinds: [...kinds] })) : sessionStorage.removeItem(KEY); } catch (e) {}
}
rows.forEach(r => { const { step, o } = get(r); if (!step) return; const [a, b] = step.querySelectorAll("button"); const go = k => { o.textContent = Math.max(1, Math.min(20, +o.textContent + k)); a.disabled = o.textContent === "1"; sum(); }; a.disabled = true; a.addEventListener("click", () => go(-1)); b.addEventListener("click", () => go(1)); });
f.addEventListener("change", sum); f.addEventListener("submit", e => e.preventDefault());
$("[data-clear]").addEventListener("click", () => { rows.forEach(r => { const { i, o } = get(r); i.checked = false; if (o) o.textContent = "1"; }); sum(); rows[0].querySelector("input").focus({ preventScroll: true }); });
sum(); addEventListener("pageshow", sum);
