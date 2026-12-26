/* The colours of the day. Everything on the site that has a colour gets it from here.
   Each row is one hour: sky colours from the horizon up to the top of the sky, then the light itself.
   Hours are ordinary clock hours of an imagined day (6 = six in the morning, 18.5 = half past six in the evening). */
export const STOPS = [0, .09, .28, .7, 1.7];          // how high above the horizon each sky colour sits, in screen heights
export const DAY = [
  // hour  horizon    low        middle     high       top        sun light  cloud lit  cloud dark glow clouds mist stars lamps
  [ 3.6, "#2b3158", "#22294f", "#181f42", "#0f1531", "#080c20", "#3c4675", "#2b3360", "#151b3a", .00, .55, .35, 1.0, .0],
  [ 4.4, "#a8644f", "#6a4a5c", "#363a5e", "#1b2547", "#0d152d", "#c0755c", "#76586a", "#272e4e", .60, .70, .70, .55, .0],
  [ 5.0, "#ffbb87", "#d58f82", "#80657f", "#3c4168", "#1b2345", "#ffa673", "#e39a88", "#484a72", .85, .85, 1.0, .16, .0],
  [ 5.6, "#ffcd97", "#f7b08e", "#cd97a0", "#8485ab", "#4f6092", "#ffb87e", "#ffbf9e", "#8f80a2", 1.0, .85, .90, .0, .0],
  [ 6.2, "#ffdfb4", "#ffd0b3", "#f5c5bf", "#d6bfd3", "#adb3d5", "#ffc98f", "#ffe3cb", "#cfb2c4", 1.0, .75, .75, .0, .0],
  [ 7.4, "#fff1de", "#fdebe0", "#f5e8e5", "#e8e4e8", "#d2d8e4", "#ffe4bd", "#fffaf2", "#d9d3de", .80, .65, .40, .0, .0],
  [ 9.0, "#fbf6ec", "#f5f3ee", "#e6edf0", "#cbdfea", "#a6c8de", "#fff3dc", "#ffffff", "#cfd8df", .60, .75, .10, .0, .0],
  [12.0, "#ffffff", "#fdfcf8", "#eff5f6", "#cfe4ee", "#9cc8e0", "#fffaf0", "#ffffff", "#d5dfe3", .85, .75, .00, .0, .0],
  [15.0, "#fff6e4", "#fcf1e0", "#f3ece2", "#dce3e4", "#aecad9", "#fff0d2", "#fffdf5", "#d8d4cf", .75, .70, .00, .0, .0],
  [16.8, "#ffdf9e", "#ffd79f", "#fbd2a8", "#f0ccb0", "#d6bab4", "#ffca75", "#ffedc4", "#d9ac98", 1.0, .70, .15, .0, .0],
  [17.6, "#ffbd6e", "#ffab6c", "#f7a47d", "#dd9a92", "#a5829f", "#ffa84f", "#ffcf94", "#ab7386", 1.0, .80, .35, .0, .0],
  [18.1, "#ff985c", "#f58068", "#c66478", "#7f4a78", "#47345f", "#ff854d", "#ffa27c", "#683d66", .90, .85, .40, .0, .1],
  [18.5, "#e97c68", "#b95f70", "#75446b", "#3a2f58", "#1c1f42", "#ee7262", "#cf6a78", "#33264f", .60, .75, .40, .1, .6],
  [19.2, "#755f94", "#57508a", "#373f76", "#1f2a59", "#111a3a", "#6f68b0", "#4f5491", "#1d2650", .20, .55, .40, .6, 1.0],
  [20.4, "#33406f", "#273261", "#1b244c", "#111837", "#090e24", "#44538c", "#2f3a68", "#141a39", .00, .50, .35, 1.0, 1.0],
  [22.0, "#262f58", "#1d254c", "#141b3c", "#0c122b", "#070a1b", "#3a4778", "#262f58", "#10152f", .00, .45, .35, 1.0, 1.0],
];
const s2l = v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, l2s = v => v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055;
export const lin = h => [1, 3, 5].map(i => s2l(parseInt(h.slice(i, i + 2), 16) / 255));
export const hex = c => "#" + c.map(v => Math.round(Math.min(1, Math.max(0, l2s(v))) * 255).toString(16).padStart(2, "0")).join("");
export const lum = c => .2126 * c[0] + .7152 * c[1] + .0722 * c[2];
// colours are mixed the way the eye sees them (OKLab), so no hour passes through grey
const toLab = ([r, g, b]) => { const l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b);
  return [.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s]; };
const fromLab = ([L, a, b]) => { const l = (L + .3963377774 * a + .2158037573 * b) ** 3, m = (L - .1055613458 * a - .0638541728 * b) ** 3, s = (L - .0894841775 * a - 1.291485548 * b) ** 3;
  return [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s].map(v => Math.max(0, v)); };
const LAB = DAY.map(r => r.map(v => typeof v === "string" ? toLab(lin(v)) : v));
const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };

/* Where the sun is. Looking north, as we do in Queensland, it crosses from right to left. x is a share of the width, up is in screen heights above the horizon. */
export const RISE = 5.75, SET = 18.05;
export const sunAt = t => { const k = (t - RISE) / (SET - RISE); return { x: .74 - .52 * clamp(k, -.2, 1.2), up: 1.75 * Math.sin(Math.PI * clamp(k, -.35, 1.35)), k }; };

/* All the light at one hour. */
export function hour(t) {
  t = clamp(t, DAY[0][0], DAY[DAY.length - 1][0]);
  let i = 0; while (i < DAY.length - 2 && DAY[i + 1][0] < t) i++;
  const a = LAB[i], b = LAB[i + 1], f = (t - a[0]) / (b[0] - a[0]);
  const v = a.map((x, j) => Array.isArray(x) ? mix(x, b[j], f) : x + (b[j] - x) * f);
  const sky = v.slice(1, 6), sun = sunAt(t), low = clamp(1 - sun.up / 1.2);
  const at = e => {                                    // sky colour at height e (screen heights above the horizon), smooth through every stop
    e = clamp(e, 0, 1.7); let j = 0; while (j < 3 && STOPS[j + 1] < e) j++;
    const h = STOPS[j + 1] - STOPS[j], u = (e - STOPS[j]) / h, u2 = u * u, u3 = u2 * u;
    const tan = q => q === 0 ? mix(sky[0], sky[1], 1).map((x, n) => (x - sky[0][n]) / STOPS[1]) : q === 4 ? sky[4].map((x, n) => (x - sky[3][n]) / (STOPS[4] - STOPS[3])) :
      sky[q].map((x, n) => { const d0 = (x - sky[q - 1][n]) / (STOPS[q] - STOPS[q - 1]), d1 = (sky[q + 1][n] - x) / (STOPS[q + 1] - STOPS[q]); return d0 * d1 <= 0 ? 0 : 2 * d0 * d1 / (d0 + d1); });
    const m0 = tan(j), m1 = tan(j + 1);
    return fromLab(sky[j].map((p, n) => (2 * u3 - 3 * u2 + 1) * p + (u3 - 2 * u2 + u) * h * m0[n] + (3 * u2 - 2 * u3) * sky[j + 1][n] + (u3 - u2) * h * m1[n]));
  };
  const day = smooth(-.12, .12, sun.up);
  // shadows: things on the page stand upright with the sun behind them, so their shadows fall towards us, long when it is low
  const reach = clamp(.42 * Math.max(.05, Math.abs(sun.up)) ** -1.3, .16, 1.7), lean = clamp((sun.x - .5) * -230 * low, -56, 56);
  const deep = fromLab(mix(sky[3], [.16, .02, -.04], .62));
  return { t, at, sun, low, day, sunCol: fromLab(v[6]), lit: fromLab(v[7]), dark: fromLab(v[8]), glow: v[9], clouds: v[10], mist: v[11], stars: v[12], lamps: v[13],
    haze: at(.05), earth: mix([.0040, .0050, .0085], [.0130, .0150, .0095], day), shadow: { reach, lean, noon: 1 - smooth(.3, .75, reach), strength: smooth(-.02, .16, sun.up) * (.32 + .2 * (1 - low)), col: hex(deep) } };
}
/* The wall some pages use instead of open sky: pale plaster in the same light. */
export const wall = h => mix(h.at(.7), h.at(.02), .72).map((v, i) => v * .55 + .45 * [.96, .93, .88][i] * (0.2 + .8 * h.day));
