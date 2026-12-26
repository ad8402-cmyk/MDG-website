/* The way the hair takes through each page. Points sit on elements (x and y are fractions of the element), so they follow the layout.
   Sizes are for a 1440 px wide page (or 390 px for the phone route) and scale with it. See path.js for what each setting means. */
const P = (x, y, o = {}) => ({ x, y, ...o });
const on = (sel, ...pts) => pts.map(p => ({ on: sel, ...p }));
const mixo = (a, b, f) => Object.fromEntries(Object.keys(a).map(k => [k, a[k] + ((b[k] === undefined ? a[k] : b[k]) - a[k]) * f]));
/* a coil: R0 to R1 px over `turns`, starting at angle a0 */
const coil = (x, y, R0, R1, turns, a0, A, B, squash = .88) => { const n = Math.round(Math.abs(turns) * 8), o = []; for (let i = 0; i <= n; i++) { const f = i / n, a = a0 + f * turns * 6.28318, r = R0 + (R1 - R0) * f; o.push({ x, y, dx: Math.cos(a) * r, dy: Math.sin(a) * r * squash, ...mixo(A, B, f), ...(i === n ? { at: 'eye' } : i === 0 ? { at: 'coil' } : {}) }); } return o; };

/* pearls and pins: positions relative to a named point on the path */
const sprig = (cx, cy, U, z, list, up = z) => {
  const out = []; let i = 0; const pt = (x, y, dz = 0) => [cx + x * U, cy + y * U, z * U + dz * U];
  for (const [x, y, r, dz = 0] of list.pearls) { const a = pt(x, y, dz); out.push({ a, b: a, r0: r * U, r1: r * U, mat: 0, seed: (x * 7 + y * 3) % 1, i: i++ }); }
  for (const [x1, y1, x2, y2, r = 1.4, dz = -4] of list.wires || []) out.push({ a: pt(x1, y1, dz), b: pt(x2, y2, dz), r0: r * U, r1: r * U, mat: 1, i: i * .5 });
  return out;
};
const VINE = (() => { // a pearl vine laid along the upper left of the coil, after the one in photo 046
  const pearls = [], wires = [], at = (a, r) => [Math.cos(a) * r, Math.sin(a) * r * .88]; let prev = null;
  for (let i = 0; i <= 22; i++) {
    const f = i / 22, a = 3.35 + f * 1.55, m = 158 + 5 * Math.sin(i * 1.3), [x, y] = at(a, m), dz = 10 * Math.sin(f * 3.14); if (prev) wires.push([prev[0], prev[1], x, y, 1.2, dz]); prev = [x, y];
    pearls.push([x, y, i % 4 === 2 ? 11 : i % 2 ? 5.4 : 7.6, dz + 4]);
    if (i % 2 === 0 && i > 0 && i < 22) for (const [side, len, r] of [[1, 24 + (i * 7) % 13, 6 + (i % 3) * 1.3], [-1, 20 + (i * 5) % 11, 4.6 + (i % 4)]]) { const [u, v] = at(a + .10, m + side * len); wires.push([x, y, u, v, .9, dz + 2]); pearls.push([u, v, r, dz + 6]); }
  } return { pearls, wires };
})();

export const ROUTES = {
  index: small => small ? HOME_M : HOME_D,
  'about-us': small => small ? ABOUT_M : ABOUT_D,
  'our-services': small => small ? SERVICES_M : SERVICES_D,
  'our-pricing': small => small ? PRICING_M : PRICING_D,
  'make-up-hair': small => HANG(small),
  contact: small => small ? CONTACT_M : CONTACT_D,
};

const HOME_D = {
  tip: 240,
  points: [
    ...on('#hero', P(.575, -.24, { w: 98, d: 54, loose: .85, pitch: 420, z: -130 }), P(.60, .02, { z: -50 }), P(.70, .20, { w: 92, z: 10 }), P(.835, .41, { w: 88, z: 20 }), P(.825, .62, { w: 96 }), P(.665, .80, { w: 112 }), P(.545, 1.0, { w: 122, z: 0 })),
    ...on('#craft', P(.525, .12, { w: 122, loose: .7, twist: 0, r: 46 }), P(.525, .235, { w: 176, twist: 1, loose: .45, ph: -Math.PI / 2, pitch: 1400 }), P(.525, .31, { w: 244 }), P(.525, .41, { w: 282, r: 44, ph: -Math.PI / 2 }), P(.525, .51, { w: 280 }), P(.525, .61, { w: 236 }), P(.525, .71, { w: 164, r: 46 }), P(.525, .81, { w: 104, r: 50, ph: 0, pitch: 420 }), P(.525, .93, { w: 92, r: 54, d: 70, loose: .3, pitch: 360 })),
    ...on('#waves', P(.52, .06, { w: 84, r: 50, twist: 1 }), P(.505, .15, { w: 170, twist: 0, d: 50, loose: .55, pitch: 250, wave: 12 }), P(.49, .30, { w: 176, wave: 36, loose: .4 }), P(.50, .52, { w: 170, wave: 38 }), P(.49, .72, { w: 170, wave: 38 }), P(.51, .92, { w: 160, wave: 30 })),
    ...on('#shades', P(.66, .02, { w: 130, wave: 20, loose: .55 }), P(.86, .22, { w: 92, wave: 18 }), P(.915, .50, { w: 84, wave: 20 }), P(.90, .80, { w: 96, wave: 18 })),
    ...on('#strands', P(.87, .015, { w: 110, wave: 8, loose: .5 }), P(.76, .085, { w: 120, wave: 0, split: 0, z: 0 }), P(.379, .205, { w: 84, splitW: .265, loose: .3, d: 30 }), P(.379, .34), P(.379, .66, { w: 84, loose: .25 }), P(.44, .74, { w: 100, r: 46, split: 90, braid: .25, pitch: 700, ph: -Math.PI / 2 }), P(.5, .82, { w: 118, d: 78, r: 58, split: 0, braid: 1, pitch: 330, loose: .3 }), P(.5, .97, { w: 104, r: 52, pitch: 290 })),
    ...on('#pins', P(.51, .07, { w: 98, r: 50, braid: 1, pitch: 280 }), P(.60, .20, { w: 92, d: 60, braid: .5, twist: .5, loose: .3, r: 50 }), P(.645, .31, { w: 88, braid: 0, twist: 1 }), ...coil(.5, .49, 196, 30, 1.6, -.5, { w: 88, d: 62, z: 0, loose: .22, r: 50, twist: 1, pitch: 420 }, { w: 84, d: 62, z: 92, loose: .22, r: 48, twist: 1, pitch: 330 }), P(.503, .51, { z: -70, w: 24, d: 20, twist: 0 }), P(.50, .68, { z: -70, w: 46, d: 30 }), P(.49, .92, { z: 0, w: 58, d: 30, loose: .55 })),
    ...on('#team', P(.47, .05, { w: 60 }), P(.36, .20, { w: 56 }), P(.12, .33), P(-.02, .50, { w: 50 }), P(.10, .66, { w: 48, loose: .4 }), P(.37, .60), P(.63, .68), P(.88, .60), P(1.03, .70), P(.99, .88, { w: 50 })),
    ...on('#prices', P(.86, .02, { w: 54, loose: .35 }), P(.55, .10), P(.09, .30, { w: 42, d: 26 })),
    ...on('.price .big', P(-.04, .55, { w: 26, d: 18, loose: .2 }), P(.10, 1.02), P(.5, 1.26, { z: 30 }), P(.92, 1.0), P(1.05, .5), P(.90, .0), P(.5, -.26, { z: -20 }), P(.06, .02), P(-.10, .55), P(-.02, 1.25, { w: 40, loose: .4 })),
    ...on('#words', P(.20, .06, { w: 60, z: 0, d: 30, pitch: 230 }), P(.44, .16, { w: 74, wave: 16 }), P(.53, .30), P(.50, .46, { wave: 18 }), P(.49, .62), P(.53, .78), P(.52, .97, { w: 84, wave: 8 })),
    ...on('#book', P(.62, .06, { w: 96, wave: 0, d: 50, loose: .3 }), P(.73, .24, { w: 98 }), P(.66, .50, { w: 92 }), P(.44, .80, { w: 78, loose: .2 }), ...coil(.235, .665, 176, 26, 1.75, 1.15, { w: 66, d: 40, z: 0, loose: .15 }, { w: 12, d: 14, z: 60, loose: .1 }, 1)),
  ],
  pins: (at, U) => sprig(...at('#pins', .5, .49), U, 84, VINE),
};
const HOME_M = {
  tip: 90,
  points: [
    ...on('#hero', P(.80, -.12, { w: 34, d: 22, loose: .75, pitch: 170, z: -50 }), P(.81, .08, { z: -14 }), P(.80, .20, { w: 32, z: 6 }), P(.93, .33, { z: 44 }), P(.90, .45, { w: 38, z: 50 }), P(.52, .55, { w: 40, z: 20 }), P(.13, .60, { w: 40 }), P(-.13, .71, { w: 38, z: 0 }), P(-.08, .95)),
    ...on('#craft', P(-.02, .05, { w: 38 }), P(.20, .19, { w: 40 })),
    ...on('.craft-pic', P(.42, -.20, { w: 46, r: 19, d: 22, twist: 0, loose: .5 }), P(.5, -.02, { w: 70, twist: 1, ph: -Math.PI / 2, pitch: 700 }), P(.5, .14, { w: 112 }), P(.5, .38, { w: 142, r: 17, ph: -Math.PI / 2 }), P(.5, .62, { w: 140 }), P(.5, .86, { w: 104 }), P(.54, 1.10, { w: 46, r: 20, ph: 0, pitch: 190 })),
    ...on('.craft-a', P(.93, .10, { w: 34, r: 20, d: 28, pitch: 160, loose: .3 }), P(.95, .9)),
    ...on('.craft-b', P(.5, -.24, { w: 34 }), P(.07, .10), P(.07, .95)),
    ...on('.craft-end', P(.02, .5, { w: 32 }), P(-.02, 1.1)),
    ...on('.waves h2', P(.30, .1, { w: 30, twist: 1 }), P(.55, .9, { w: 52, twist: 0, d: 24, loose: .5, pitch: 118, wave: 5 })),
    ...on('.w1', P(.98, .15, { w: 58, wave: 15, loose: .4 }), P(1.0, .55), P(.86, .98)),
    ...on('.w2', P(.02, .12), P(.0, .55), P(.06, .95)),
    ...on('.waves-t', P(.95, -.16, { w: 40, wave: 10 }), P(1.12, .3), P(1.08, .8, { w: 44 })),
    ...on('.w3', P(1.06, .3, { w: 56, wave: 15 }), P(1.02, .8)),
    ...on('.w4', P(.04, .2), P(.0, .7), P(.10, 1.03)),
    ...on('#shades', P(.75, .02, { w: 44, wave: 9, loose: .55 }), P(1.12, .10, { wave: 6 }), P(1.20, .4), P(1.14, .64), P(.89, .80, { w: 42, wave: 10 }), P(.84, .95)),
    ...on('.strands h2', P(1.1, -.15, { w: 40, wave: 5 }), P(1.12, .7), P(.92, 1.18, { wave: 0, split: 0 })),
    ...on('.s1', P(.40, -.055, { w: 32, d: 16, loose: .35, split: 4 }), P(0, .05, { dx: -48, w: 24, split: 11, loose: .25 }), P(0, .8, { dx: -48 })),
    ...on('.s2', P(0, .2, { dx: -48 }), P(0, .8, { dx: -48 })), ...on('.s3', P(0, .2, { dx: -48 }), P(0, .97, { dx: -48 })),
    ...on('.woven', P(.35, -.62, { w: 30, r: 20, split: 10, braid: .2, pitch: 260, ph: -Math.PI / 2 }), P(1.36, -.12, { w: 44, d: 30, r: 23, split: 0, braid: 1, pitch: 128, loose: .3 }), P(1.42, 1.1)),
    ...on('#pins', P(.88, .01, { w: 42, r: 22, pitch: 118 })), ...on('.bun', P(.90, -.1, { w: 40, d: 28, braid: .5, twist: .5, r: 22 }), P(.86, .10, { w: 38, braid: 0, twist: 1 }), ...coil(.5, .5, 92, 14, 1.6, -.5, { w: 42, d: 30, z: 0, loose: .2, r: 24, twist: 1, pitch: 200 }, { w: 40, d: 30, z: 44, loose: .2, r: 23, twist: 1, pitch: 155 }), P(.5, .53, { z: -34, w: 12, d: 10, twist: 0 }), P(.52, .92, { z: -34, w: 22, d: 14 })),
    ...on('.pins-t', P(1.08, .10, { w: 24, z: 0, loose: .5 }), P(1.12, .7)), ...on('.n1', P(1.05, .25, { w: 26 }), P(1.04, .95)), ...on('.n3', P(1.04, .2), P(1.05, .9)),
    ...on('#team', P(.62, .02, { w: 28 }), P(1.06, .10), P(1.12, .25)), ...on('.t1', P(1.1, .2), P(.55, .45, { w: 22, loose: .4 })), ...on('.t0', P(.6, .545), P(-.05, .50), P(-.40, .9)), ...on('.t2', P(-.12, .32), P(.45, .51)), ...on('.t3', P(.5, .58), P(1.1, .55), P(1.35, .9)),
    ...on('#prices', P(1.1, .03, { w: 24 }), P(.8, .19, { w: 18, d: 12, loose: .3 })),
    ...on('.price .big', P(.5, -.20, { w: 13, d: 9, loose: .2, z: -8 }), P(.08, .05), P(-.02, .55), P(.14, 1.06), P(.5, 1.20, { z: 10 }), P(.88, 1.04), P(1.02, .5), P(.9, -.02), P(.55, -.22), P(.18, -.04), P(-.03, .5), P(-.02, 1.2, { w: 20 }), P(-.16, 1.7, { z: 0 })),
    ...on('.price dl', P(-.16, .5), P(-.12, 1.3, { w: 28, loose: .5 })),
    ...on('#words', P(.4, .055, { w: 34, d: 18, pitch: 130, wave: 7 }), P(.95, .13, { w: 34, wave: 10 }), P(.98, .4), P(.97, .7), P(.98, .97)),
    ...on('#book', P(1.04, .06, { wave: 4 }), P(1.08, .36, { w: 36, wave: 0, loose: .3 }), P(.90, .73, { w: 36 }), ...coil(.52, .80, 84, 12, 1.75, .35, { w: 32, d: 20, z: 0, loose: .15 }, { w: 6, d: 7, z: 30, loose: .1 }, 1)),
  ],
  pins: (at, U) => sprig(...at('.bun', .5, .5), U * .5, 88, VINE),
};

/* the closing curl, shared by About and Services */
const BOOK_D = (x = 1.06) => on('#book', P(x, -.12, { w: 96, d: 50, loose: .4, wave: 0, split: 0, braid: 0, twist: 0, z: 0 }), P(.78, .18, { w: 96, loose: .3 }), P(.625, .47, { w: 90 }), P(.44, .80, { w: 78, loose: .2 }), ...coil(.235, .665, 176, 26, 1.75, 1.15, { w: 66, d: 40, z: 0, loose: .15 }, { w: 12, d: 14, z: 60, loose: .1 }, 1));
const BOOK_M = () => on('#book', P(1.16, -.02, { w: 36, d: 20, wave: 0, split: 0, braid: 0, twist: 0, loose: .3, z: 0 }), P(1.08, .36), P(.90, .73, { w: 36 }), ...coil(.52, .80, 84, 12, 1.75, .35, { w: 32, d: 20, z: 0, loose: .15 }, { w: 6, d: 7, z: 30, loose: .1 }, 1));

/* About: three places, three strands, one plait past four people */
const HP = -Math.PI / 2;
const ABOUT_D = {
  tip: 240, tint: .17,
  points: [
    ...on('#places', P(.368, -.1, { w: 80, d: 34, splitW: .267, loose: .5 }), P(.368, .30), P(.368, .60, { w: 78, loose: .3 }), P(.35, .80, { w: 104, r: 46, split: 130, braid: .2, pitch: 700, ph: HP }), P(.30, .96, { w: 122, d: 80, r: 60, split: 0, braid: 1, pitch: 340, loose: .3 })),
    ...on('#intro', P(.27, .3, { w: 122 }), P(.31, .8)),
    ...on('#people', P(.47, .03, { w: 116, r: 57 }), P(.50, .12), P(.50, .5, { w: 112, r: 55, pitch: 320 }), P(.50, .9), P(.56, .99, { w: 104, r: 52 })),
    ...on('#kit', P(.86, .10, { w: 96, r: 50, pitch: 300 }), P(1.10, .35, { braid: .6 }), P(1.12, .9, { braid: 0, w: 96, loose: .6 })),
    ...BOOK_D(1.02),
  ],
};
const ABOUT_M = {
  tip: 90, tint: .17,
  points: [
    ...on('#places', P(0, -.05, { dx: 34, w: 27, d: 16, split: 10, loose: .35 }), P(0, .5, { dx: 34 }), P(0, .90, { dx: 34, loose: .25 }), P(0, .985, { dx: 56, w: 30, r: 20, split: 8, braid: .2, pitch: 240, ph: HP })),
    ...on('#intro', P(.86, .07, { w: 40, d: 28, r: 21, split: 0, braid: 1, pitch: 118, loose: .3 }), P(.93, .5), P(.91, .95)),
    ...[0, 1, 2, 3].flatMap(i => on('.who' + i, P(i % 2 ? .07 : .93, .03), P(i % 2 ? .06 : .94, .5), P(i % 2 ? .07 : .93, .99))),
    ...on('#kit', P(1.1, .1, { w: 36 }), P(1.2, .4, { braid: 0 })), ...BOOK_M(),
  ],
};

/* Services: one fall, five clips, five ways to wear it */
const FIVE = [0, 1, 2, 3, 4];
const STYLES = [{ wave: 22, pitch: 330, loose: .55, w: 156 }, { wave: 36, pitch: 230, loose: .3, w: 150 }, { wave: 0, pitch: 300, loose: .12, w: 140 }, { wave: 0, pitch: 330, loose: .3, w: 120 }, { wave: 12, pitch: 420, loose: .9, w: 150 }];
const SERVICES_D = {
  tip: 240,
  points: [
    ...on('#sv-top', P(.205, -.2, { w: 150, d: 54, loose: .9, pitch: 400 }), P(.205, .4, { w: 172, wave: 10 }), P(.20, .85, { w: 130, wave: 0 })),
    ...FIVE.flatMap(i => { const s = STYLES[i], q = { ...s, w: s.w * 1.06 }; return i === 3
      ? on('.clip3', P(.19, .075, { w: 60, d: 42, wave: 0, loose: .15, r: 46 }), P(.19, .20, { w: 96, r: 50, d: 70, braid: 1, loose: .3, pitch: 320 }), P(.19, .84, { w: 104, r: 52 }), P(.19, .97, { braid: 0, w: 84, d: 44 }))
      : on('.clip' + i, P(.19, .075, { w: 58, d: 42, wave: 0, loose: .15, braid: 0 }), P(.19, .27, q), P(.19, .72, q), P(.19, i === 4 ? .80 : .95, { ...s, w: i === 4 ? 92 : 104, wave: i === 4 ? 0 : s.wave * .5 }), ...(i === 4 ? on('.clip4', P(.245, .92, { w: 84 })) : [])); }),
    ...on('#book', P(.40, .0, { w: 84, wave: 0, loose: .4 }), P(.60, .08, { w: 86 }), P(.715, .24, { w: 88 }), P(.625, .50, { w: 86 }), P(.44, .81, { w: 78, loose: .2 }), ...coil(.235, .665, 176, 26, 1.75, 1.15, { w: 66, d: 40, z: 0, loose: .15 }, { w: 12, d: 14, z: 60, loose: .1 }, 1)),
  ],
  pins: (at, U) => FIVE.flatMap(i => clip(at('.clip' + i, .19, .075), U, 128, 1, i)),
};
const SERVICES_M = {
  tip: 90,
  points: [
    ...on('#sv-top', P(.92, -.2, { w: 38, d: 24, loose: .8, pitch: 170 }), P(.93, .35, { w: 40, wave: 5 }), P(.92, .68), P(.55, .85, { w: 36, wave: 0 }), P(0, .97, { dx: 38, w: 24 })),
    ...FIVE.flatMap(i => { const s = STYLES[i], q = { ...s, w: 25, d: 16, wave: s.wave * .22, pitch: s.pitch * .44 }; return on('.clip' + i, P(0, 0, { dx: 38, dy: 30, w: 14, d: 13, wave: 0, loose: .15, braid: 0, r: 15 }), P(0, 0, { dx: 38, dy: 130, ...q, ...(i === 3 ? { braid: 1, w: 26, r: 14, pitch: 88, d: 20 } : {}) }), P(0, .88, { dx: 38 })); }),
    ...BOOK_M().slice(0, 0), ...on('#book', P(0, -.02, { dx: 60, braid: 0, w: 30, d: 18, wave: 0, loose: .5 }), P(.98, .05, { w: 34 }), P(1.08, .36), P(.90, .73, { w: 36 }), ...coil(.52, .80, 84, 12, 1.75, .35, { w: 32, d: 20, z: 0, loose: .15 }, { w: 6, d: 7, z: 30, loose: .1 }, 1)),
  ],
  pins: (at, U) => FIVE.flatMap(i => { const p = at('.clip' + i, 0, 0); return clip([p[0] + 38 * U, p[1] + 30 * U], U, 33, .42, i); }),
};
/* a long hair clip: two tapered bars and a hinge */
function clip([x, y], U, half, k, i) {
  const t = (i % 2 ? -.05 : .06), h = half * U, z = 58 * U * (k < 1 ? .55 : 1), g = 11 * U * k, bar = (dy, r0, r1, zz) => ({ a: [x - h, y + dy + h * t, zz], b: [x + h * .98, y + dy - h * t, zz], r0: r0 * U * k, r1: r1 * U * k, mat: 1, sx: -260 * U * k, i: 0 });
  return [bar(-g * .55, 10, 4.5, z), bar(g * .95, 7, 3.5, z - 5 * U * k), { a: [x - h - 13 * U * k, y - g * 1.2 + h * t, z + 3], b: [x - h - 13 * U * k, y + g * 1.7 + h * t, z + 3], r0: 8 * U * k, r1: 8 * U * k, mat: 1, sx: -260 * U * k, i: 0 }];
}

/* Pricing: combed straight, parted into three, cut blunt */
const tailComb = (at, U, small) => {
  const [x, y] = at('#curtain', small ? .60 : .56, 0), out = [], k = small ? .5 : 1, n = small ? 21 : 34, s = 13.5 * U * k, z = 40 * U * k, L = n * s; out.base = y;
  out.push({ a: [x - L / 2, y, z], b: [x + L / 2, y, z], r0: 15 * U * k, r1: 13 * U * k, mat: 2, i: 0 }, { a: [x - L / 2 - 4, y, z], b: [x - L / 2 - 330 * U * k, y + 8 * U * k, z + 6], r0: 9 * U * k, r1: 2.6 * U * k, mat: 2, i: 0 });
  for (let i = 0; i <= n; i++) out.push({ a: [x - L / 2 + i * s, y + 6 * U * k, z - 6 * U * k], b: [x - L / 2 + i * s, y + 74 * U * k, z - 26 * U * k], r0: 3.6 * U * k, r1: 1.7 * U * k, mat: 2, i: 0 }); return out;
};
const PRICING_D = {
  tip: 5, comb: ['#curtain', .22, .50],
  points: [...on('#curtain', P(.358, -.3, { wW: .67, d: 30, loose: .04, fine: 1.35, splitW: 0, pitch: 600, z: -60 }), P(.358, .25, { z: -10 }), P(.358, .45, { wW: .66, z: 20 }), P(.358, 1.06, { w: 34, fine: 1, splitW: .2885, d: 16, loose: .03, z: 0 })), ...on('.cols', P(.358, .3), P(.358, .6), P(.358, .985))],
  pins: (at, U, small) => tailComb(at, U, small),
};
const PRICING_M = {
  tip: 3, comb: ['#curtain', .16, .52],
  points: [...on('#curtain', P(.5, -.3, { wW: .53, d: 18, loose: .06, split: 0, pitch: 300, z: -20 }), P(.5, .30, { z: 0 }), P(.5, .62, { wW: .50, z: 8 })), ...on('.sheet h1', P(0, .1, { dx: 28, w: 9, d: 8, loose: .04, z: 0 })), ...on('.cols', P(0, .3, { dx: 28 }), P(0, .995, { dx: 28 }))],
  pins: (at, U, small) => tailComb(at, U, small),
};

/* Portfolio: a long lock the photographs hang from; it slides with the row */
const HANG = small => {
  const k = small ? .5 : 1, n = 14, L = i => `.track li:nth-child(${i + 1})`; const pts = [];
  for (let i = 0; i < n; i++) pts.push(...on(L(i), P(.5, 0, { dy: -26 * k, ...(i ? {} : { w: 62 * k, d: 40 * k, wave: 9 * k, pitch: 300 * k, loose: .4 }) })));
  return { scroller: '#hang', open: true, points: [...on(L(0), P(-2.4, -.35, { w: 62 * k, d: 40 * k, wave: 9 * k, pitch: 300 * k, loose: .4 }), P(-.8, .02)), ...pts, ...on(L(n - 1), P(1.8, .1), P(3.6, -.35))],
    pins: (at, U) => { const s = document.querySelector('#hang').scrollLeft; return Array.from({ length: n }, (_, i) => { const [x, y] = at(L(i), .5, 0), z = 54 * U * k; return [-1, 1].map(q => ({ a: [x + s + q * 15 * U * k, y - 78 * U * k, z], b: [x + s + q * 13 * U * k, y + 40 * U * k, z], r0: 6 * U * k, r1: 4.5 * U * k, mat: 1, i: 0 })); }).flat(); } };
};

/* Contact: a loose bun */
const CONTACT_D = {
  tip: 420,
  points: [...on('#say', P(.40, -.1, { w: 122, d: 50, loose: .7, pitch: 330 }), P(.385, .10, { w: 112 })), ...on('.cbun', P(.80, .12, { w: 98, d: 60, r: 56, loose: .6 }), ...coil(.5, .52, 186, 34, 1.6, -.5, { w: 98, d: 66, z: 0, loose: .85, r: 56, twist: 1, pitch: 460 }, { w: 90, d: 66, z: 90, loose: .7, r: 52, twist: 1, pitch: 360 }), P(.503, .54, { z: -74, w: 24, d: 20, twist: 0, loose: .9 }), P(.36, .92, { z: -60, w: 28, d: 20 }), P(innerWidth < 1041 ? .06 : .17, 1.08, { w: 32 }), P(innerWidth < 1041 ? .06 : .17, 1.36, { w: 24 }))],
  pins: (at, U) => { const [x, y] = at('.cbun', .5, .52), p = (a, r, z = 96) => [x + Math.cos(a) * r * U, y + Math.sin(a) * r * U, z * U]; const out = []; [[-2.5, 0], [-2.15, 1], [-1.8, 2]].forEach(([a, i]) => { const b = p(a, 205, 60), c = p(a + .12, 96, 104); out.push({ a: b, b: c, r0: 3 * U, r1: 2 * U, mat: 1, i }, { a: b, b, r0: 12 * U, r1: 12 * U, mat: 0, seed: i, i }); }); return out; },
};
const CONTACT_M = {
  tip: 120,
  points: [...on('#say', P(.885, -.03, { w: 36, d: 22, loose: .7, pitch: 170 })), ...on('.cbun', P(.84, .06, { w: 40, d: 26, r: 24 }), ...coil(.5, .52, 90, 15, 1.6, -.5, { w: 46, d: 32, z: 0, loose: .8, r: 26, twist: 1, pitch: 215 }, { w: 42, d: 32, z: 44, loose: .7, r: 24, twist: 1, pitch: 165 }), P(.5, .54, { z: -36, w: 12, d: 10, twist: 0, loose: .9 }), P(.36, .96, { z: -30, w: 13, d: 10 }), P(.40, 1.16, { w: 9 }))],
  pins: (at, U) => { const [x, y] = at('.cbun', .5, .52), u = U * .5, p = (a, r, z = 96) => [x + Math.cos(a) * r * u, y + Math.sin(a) * r * u, z * u]; const out = []; [-2.5, -2.15, -1.8].forEach((a, i) => { const b = p(a, 205, 60), c = p(a + .12, 96, 104); out.push({ a: b, b: c, r0: 3 * u, r1: 2 * u, mat: 1, i }, { a: b, b, r0: 13 * u, r1: 13 * u, mat: 0, seed: i, i }); }); return out; },
};
