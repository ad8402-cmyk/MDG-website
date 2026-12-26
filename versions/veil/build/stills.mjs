// Renders the still images (needs Playwright and a local server at BASE).   BASE=http://127.0.0.1:8834/versions/veil/ node build/stills.mjs [lace veil net cloth motif]
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url"; import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright"); const HERE = path.dirname(fileURLToPath(import.meta.url)), IMG = path.join(HERE, "../img"), BASE = process.env.BASE || "http://127.0.0.1:8834/versions/veil/";
const only = process.argv.slice(2), want = k => !only.length || only.includes(k);
const jobs = [["lace", "lace", null, "lace.png"], ["veil", "veil", "wide", "veil-wide.png"], ["veil", "veil", "tall", "veil-tall.png"], ["net", "net", 0, "net.png"], ["net", "net", 1, "net-black.png"], ...["tulle", "sequin", "satin", "silk", "linen"].map((n, i) => ["cloth", "cloth", i, `cloth-${n}.webp`]), ["motif", "motif", null, "motif.png"]].filter(j => want(j[0]));
const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
for (const [, fn, arg, out] of jobs) { const p = await b.newPage(); p.on("pageerror", e => console.log(e.message)); await p.goto(BASE + "build/stills.html"); await p.waitForFunction("window.ready"); const d = await p.evaluate(([f, a]) => window.make[f](a), [fn, arg]); const buf = Buffer.from(d.split(",")[1], "base64"); fs.writeFileSync(path.join(out === "motif.png" ? HERE : IMG, out), buf); console.log(out, buf.length >> 10, "KB"); await p.close(); }
await b.close();
// transparent stills: PNG from the canvas, then webp with a lighter alpha channel
import { execFileSync } from "node:child_process"; execFileSync("python3", [path.join(HERE, "alpha.py")], { stdio: "inherit" });
