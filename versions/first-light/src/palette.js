/* The colours of the day. Everything on the site that has a colour gets it from here.
   Each row is one hour: sky colours from the horizon up to the top of the sky, then the light itself.
   Hours are ordinary clock hours of an imagined day (6 = six in the morning, 18.5 = half past six in the evening). */
export const STOPS = [0, .09, .28, .7, 1.7];          // how high above the horizon each sky colour sits, in screen heights
export const DAY = [
  // hour  horizon    low        middle     high       top        sun light  cloud lit  cloud dark glow clouds mist stars lamps
  [ 3.6, "#ecd9de", "#dfd3e4", "#d1cde6", "#c1c9e4", "#b0bfde", "#e8c9ca", "#f0e3e8", "#bebbd8", .40, .55, .60, .0, .0],
  [ 4.4, "#f6dcd0", "#ecd3d8", "#dccfe3", "#c8cce7", "#b5c4e1", "#f3cab9", "#f8e6e0", "#c5bedb", .70, .70, .85, .0, .0],
  [ 5.0, "#fce3cf", "#f8d7cb", "#ebced9", "#d5cee7", "#bdc9e4", "#ffd4b6", "#fceade", "#d0c4dd", .90, .80, .90, .0, .0],
  [ 5.6, "#fee8d3", "#fbdfcf", "#f4d4d6", "#e0d3e6", "#c7d1e8", "#ffd9ba", "#ffefe1", "#dacbde", 1.0, .80, .85, .0, .0],
  [ 6.2, "#feeddb", "#fde5d7", "#f8dcda", "#e8daea", "#ced8eb", "#ffdfc2", "#fff3e9", "#dfd1e3", 1.0, .75, .75, .0, .0],
  [ 7.4, "#fff6ec", "#fdefe8", "#f7ecea", "#ece8f0", "#d9e0ec", "#ffebd3", "#fffbf6", "#dfd9e5", .80, .65, .40, .0, .0],
  [ 9.0, "#fcf9f4", "#f8f5f2", "#ecf1f5", "#d8e6ef", "#c0d8e7", "#fff5e4", "#ffffff", "#d6dee5", .60, .75, .10, .0, .0],
  [12.0, "#ffffff", "#fdfcfa", "#f2f7f9", "#dceaf2", "#c2dcea", "#fffaf3", "#ffffff", "#dae3e8", .85, .75, .00, .0, .0],
  [15.0, "#fff9ee", "#fdf4ea", "#f6eee9", "#e5e8ec", "#c8d9e6", "#fff2dc", "#fffdf8", "#dddad8", .75, .70, .00, .0, .0],
  [16.8, "#ffebcb", "#fee3c9", "#fbdccd", "#f2d7d3", "#e0cfda", "#ffdfac", "#fff2da", "#e2c5c4", 1.0, .70, .20, .0, .0],
  [17.6, "#ffdfc1", "#fdd1bc", "#f8c9c3", "#e9c3d1", "#cfbfda", "#ffcfa4", "#ffe4c8", "#d3b4c8", 1.0, .80, .35, .0, .0],
  [18.1, "#fdd2bc", "#f8c4bb", "#edbccb", "#d4b9d8", "#b8b7db", "#ffbfa2", "#fdd5c4", "#c3a9ca", .90, .85, .40, .0, .1],
  [18.5, "#f6cfc9", "#ecc5d0", "#ddc3dc", "#cbc5e4", "#bbc4e6", "#f3beb8", "#f1cfd6", "#bdb6d8", .60, .75, .45, .0, .6],
  [19.2, "#e8d6e6", "#ddd0e8", "#d0cce9", "#c4cae9", "#b8c4e7", "#dccbe8", "#dcd6ee", "#b9bbdc", .30, .55, .45, .0, 1.0],
  [20.4, "#dfd8ee", "#d6d3ed", "#cbceeb", "#c0c9e9", "#b5c2e6", "#d0ceec", "#d5d6ee", "#b4bbde", .10, .50, .40, .0, 1.0],
  [22.0, "#dad5ed", "#d1d1ec", "#c6cbea", "#bbc6e7", "#b0bfe3", "#c9cbea", "#cfd3ed", "#aeb7dc", .10, .45, .40, .0, 1.0],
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
    haze: at(.05), earth: mix([.70, .67, .84], [.80, .75, .76], day), shadow: { reach, lean, noon: 1 - smooth(.3, .75, reach), strength: smooth(-.02, .16, sun.up) * (.23 + .14 * (1 - low)), col: hex(deep) } };
}
/* The wall some pages use instead of open sky: pale plaster in the same light. */
export const wall = h => mix(h.at(.7), h.at(.02), .72).map((v, i) => v * .55 + .45 * [.96, .93, .88][i] * (0.2 + .8 * h.day));
