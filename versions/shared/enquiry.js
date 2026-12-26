/* Enquiry form for the second collection: polite validation, then opens the visitor's email app. */
(function () {
  "use strict";
  var d = document, w = window, $ = function (s, c) { return (c || d).querySelector(s); }, $$ = function (s, c) { return [].slice.call((c || d).querySelectorAll(s)); };
  /* ---------- enquiry form (mailto; see the FORM SERVICE comment in the HTML) ---------- */
  $$("form[data-mailto]").forEach(function (form) {
    var statusEl = $(".form-status", form);
    var err = function (input, msg) {
      var id = input.id + "-err", el = d.getElementById(id);
      if (!msg) { input.removeAttribute("aria-invalid"); input.removeAttribute("aria-describedby"); if (el) el.remove(); return; }
      if (!el) { el = d.createElement("p"); el.id = id; el.className = "field-error"; input.parentElement.appendChild(el); }
      el.textContent = msg; input.setAttribute("aria-invalid", "true"); input.setAttribute("aria-describedby", id);
    };
    var check = function (input) {
      var v = input.value.trim(), msg = "";
      if (input.required && !v) msg = "Please fill in this field.";
      else if (input.type === "email" && v && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) msg = "Please enter a valid email address.";
      err(input, msg); return !msg;
    };
    $$("input, textarea", form).forEach(function (i) { i.addEventListener("blur", function () { if (i.hasAttribute("aria-invalid")) check(i); }); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var fields = $$("input:not([type=checkbox]), textarea", form), bad = fields.filter(function (i) { return !check(i); });
      if (bad.length) { bad[0].focus(); statusEl.textContent = "Please check the highlighted fields."; return; }
      var lines = [], services = $$("input[type=checkbox]:checked", form).map(function (c) { return c.value; });
      fields.forEach(function (i) { if (i.value.trim()) lines.push(i.name + ": " + i.value.trim()); if (i.name === "Phone" && services.length) lines.push("Services: " + services.join(", ")); });
      var href = form.getAttribute("action") + "?subject=" + encodeURIComponent(form.getAttribute("data-mailto")) + "&body=" + encodeURIComponent(lines.join("\n"));
      statusEl.textContent = "Opening your email app. If nothing happens, email us at " + form.getAttribute("action").replace("mailto:", "") + ".";
      w.location.href = href;
    });
  });
})();
