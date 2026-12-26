/* The price palette: press a pan to add someone, watch it wear, carry the list to the enquiry form. */
(function () {
  "use strict";
  var d = document, box = d.querySelector("[data-case]"), sum = d.querySelector("[data-sum]"); if (!box || !sum) return;
  var pans = [].slice.call(box.querySelectorAll("button.slab")), total = sum.querySelector("[data-total]"), list = sum.querySelector("[data-list]"), n = pans.map(function () { return 0; });
  try { var old = JSON.parse(sessionStorage.getItem("mdg-palette") || "[]"); if (old.length === n.length) n = old; } catch (e) {}
  [1, 2, 3].forEach(function (i) { (window.requestIdleCallback || setTimeout)(function () { new Image().src = "img/slab-" + i + ".webp"; }); });
  var money = function (v) { return "$" + v.toLocaleString("en-AU"); };
  function words() { return pans.map(function (p, i) { return n[i] ? n[i] + " × " + p.dataset.name : ""; }).filter(Boolean).join(", "); }
  function draw() {
    var t = 0, from = false, any = 0, group = 0;
    pans.forEach(function (p, i) {
      var li = p.parentElement, c = n[i], tag = p.querySelector(".n"), less = li.querySelector(".slab-less"), m = p.querySelector(".mat");
      t += c * +p.dataset.price; any += c; if (c && "from" in p.dataset) from = true; if (c && !("single" in p.dataset)) group += c;
      m.className = "mat near slab-" + Math.min(3, c);
      if (c && !tag) { tag = d.createElement("span"); tag.className = "n"; p.appendChild(tag); } if (tag) { if (c) tag.textContent = "×" + c; else tag.remove(); }
      if (c && !less) { less = d.createElement("button"); less.type = "button"; less.className = "slab-less " + p.className.match(/s-\w+/)[0]; less.textContent = "−"; less.setAttribute("aria-label", "Remove one " + p.dataset.name); less.addEventListener("click", function () { n[i]--; draw(); if (!n[i]) p.focus(); }); li.appendChild(less); }
      if (!c && less) less.remove();
    });
    sum.classList.toggle("on", !!any);
    total.textContent = (from ? "From " : "") + money(t);
    var alone = any && !group;
    list.textContent = any ? words() + ". Travel is extra, from $55 and quoted by location." + (alone ? " Hair-only and makeup-only wedding services must form part of a group booking." : "") : "Nothing pressed yet.";
    try { sessionStorage.setItem("mdg-palette", JSON.stringify(n)); sessionStorage.setItem("mdg-list", any ? words() + " (" + total.textContent + " plus travel, from the online price list)" : ""); } catch (e) {}
  }
  pans.forEach(function (p, i) { p.addEventListener("click", function () { n[i] = Math.min(30, n[i] + 1); draw(); }); });
  sum.querySelector("[data-clear-all]").addEventListener("click", function () { n = n.map(function () { return 0; }); draw(); });
  draw();
})();
