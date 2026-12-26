/* Portfolio categories: other strips slide off the lightbox. Works with #bridal and friends in the address. */
const DR = window.DR, d = document, t = DR.tables[0], bs = [...d.querySelectorAll("[data-f]")], out = d.querySelector("[data-count]"), cats = bs.map(b => b.dataset.f);
const set = (c, push) => { bs.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.f === c))); t.filter(c); const n = d.querySelectorAll(c ? `.fr[data-c="${c}"]` : ".fr").length; out.textContent = `${n} photos on the lightbox`; if (push) history.replaceState(null, "", c ? "#" + c : location.pathname); };
bs.forEach(b => b.addEventListener("click", () => set(b.dataset.f, true)));
const hash = () => { const c = location.hash.slice(1); if (c && cats.includes(c)) { set(c); requestAnimationFrame(() => { t.el.scrollTop = t.el.scrollLeft = 0; d.querySelector(".port-bar").scrollIntoView({ block: "start" }); }); } };
addEventListener("hashchange", hash); hash();
