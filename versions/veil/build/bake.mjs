// Lets the veil fall and settle, then stores the resting pose so the page opens on finished folds.
//   node build/bake.mjs           writes js/pose-wide.bin and js/pose-tall.bin (Int16, 1/8000 unit)
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
import { Cloth, BODY, comb, hold, PATTERN, lengthAt } from "../src/cloth.js";
import { TRAIN } from "../src/stations.js";
const out = path.join(path.dirname(fileURLToPath(import.meta.url)), "../js"); const COLS = 84, ROWS = 56;
for (const kind of ["wide", "tall"]) {
  const c = new Cloth(COLS, ROWS), pins = comb(c), tr = TRAIN[kind];
  c.set((i, j, u, v) => { const p = pins[i], L = lengthAt(u) * v, a = Math.PI / 2 + (0.5 - u) * 2.0; return [p[0] + Math.cos(a) * L * .8, p[1] + Math.sin(a) * L * .92, .30 + p[2] * 1.5 + .05 * Math.sin(u * 40 + v * 5)]; });
  hold(c, pins); c.bodies = BODY; c.leash = 1.02; c.gust = .25; c.wind = tr.wind;
  const N = 1500;
  for (let s = 0; s < N; s++) { c.pull = tr.pull(c, Math.min(1, s / 300)); c.gust = s < 900 ? .5 : .5 - .35 * Math.min(1, (s - 900) / 400); c.step(1 / 60); }
  const b = new Int16Array(c.n * 3); for (let k = 0; k < b.length; k++) b[k] = Math.max(-32767, Math.min(32767, Math.round(c.p[k] * 8000)));
  fs.writeFileSync(path.join(out, `pose-${kind}.bin`), Buffer.from(b.buffer));
  let ex = [9, -9, 9, -9]; for (let k = 0; k < c.p.length; k += 3) { ex = [Math.min(ex[0], c.p[k]), Math.max(ex[1], c.p[k]), Math.min(ex[2], c.p[k + 1]), Math.max(ex[3], c.p[k + 1])]; } console.log(kind, ex.map(x => x.toFixed(2)).join(" "));
}
