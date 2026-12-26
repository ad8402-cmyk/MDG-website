/* Prints the static colours each section needs (for visitors without the live sky). Used by build/build.py.
   Input on stdin: [{"id":"x","a":6.9,"b":7.5,"land":false,"wall":0}]  Output: CSS */
import { hour, wall, hex, lum } from "./palette.js";
import { readFileSync } from "node:fs";
const out = [], inks = {};
for (const s of JSON.parse(readFileSync(0, "utf8"))) {
  const A = hour(s.a), B = hour(s.b), M = hour((s.a + s.b) / 2), n = 5, c = [];
  for (let i = 0; i <= n; i++) { const h = hour(s.a + (s.b - s.a) * i / n), v = s.wall ? wall(h) : h.at(s.e ?? .95); c.push(hex(v)); }
  const v = s.wall ? wall(M) : M.at(s.e ?? .95), dark = 1.05 / (lum(v) + .05) > (lum(v) + .05) / .0544; inks[s.id] = dark ? "lt" : "dk";
  const h = M.shadow;
  out.push(`html:not(.live) .${s.id}{background:linear-gradient(${c.join(",")});--reach:${h.reach.toFixed(3)};--lean:${h.lean.toFixed(1)}deg;--shade:${h.strength.toFixed(3)};--noon:${(h.noon * M.day).toFixed(2)};--sc:${h.col};--g:${hex(v)}}`);
}
console.log(JSON.stringify({ css: out.join("\n"), inks }));
