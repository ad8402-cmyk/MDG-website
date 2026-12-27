// Every surface of the set. Light comes from the bake (sky and bounces in tAmb, direct sun in tSun); what moves, and what has to be finer than the bake, is added here.
const HEAD = '#version 300 es\nprecision highp float;precision highp int;precision mediump sampler2DArray;\nfloat fade(float a, float b, float x){ x = clamp((x - a)/(b - a), 0., 1.); return x*x*(3. - 2.*x); }\n';      // smoothstep whose edges may run either way

// One response for the whole picture, like one film stock: a soft shoulder, open shade, powdery colours that pale in strong light and never turn orange.
// The curve is the published AgX one, lifted a little: nothing in this picture is dark except the photographs.
const RESPONSE = `
uniform float uExp;
const vec3 SUN = vec3(-.65329, .51471, .55430), BALANCE = vec3(.985, 1.02, 1.08);
const mat3 INTO = mat3(0.54481, 0.14042, 0.08882, 0.37380, 0.75411, 0.17886, 0.08138, 0.10540, 0.73232), BACK = mat3(1.12710, -0.14133, -0.14133, -0.11061, 1.15782, -0.11061, -0.01649, -0.01649, 1.25194), WIDE = mat3(1.66050, -0.12460, -0.01820, -0.58760, 1.13290, -0.10060, -0.07280, -0.00830, 1.11870);
float lum(vec3 c){ return dot(c, vec3(.2126, .7152, .0722)); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056, .00583715)))); }
vec3 toLin(vec3 c){ return mix(c/12.92, pow((c + .055)/1.055, vec3(2.4)), step(.04045, c)); }
vec3 toScreen(vec3 c){ return mix(c*12.92, 1.055*pow(max(c, 1e-5), vec3(1./2.4)) - .055, step(.0031308, c)); }
vec3 tone(vec3 c){
  c = INTO*(max(c, 0.)*BALANCE + vec3(.0044, .0046, .0050)); vec3 x = clamp((log2(max(c, 1e-10)) + 12.47393)/16.5, 0., 1.), x2 = x*x, x4 = x2*x2;
  x = 15.5*x4*x2 - 40.14*x4*x + 31.96*x4 - 6.868*x2*x + .4298*x2 + .1191*x - .00232; x = x*1.13; float l = lum(x); x = BACK*(l + (x - l)*1.14);
  return clamp(WIDE*pow(max(x, 0.), vec3(2.2)), 0., 1.);
}
float grain(){ return (ign(gl_FragCoord.xy) - .5)/255.; }
vec4 finish(vec3 c){ c *= uExp; return vec4(toScreen(tone(c)) + grain(), clamp((max(max(c.r, c.g), c.b) - 2.5)*.22, 0., 1.)); }
// things that already are pictures keep the colours they were taken in; only what is brighter than paper white is rolled off
vec4 shown(vec3 c){ float p = max(max(c.r, c.g), max(c.b, 1e-4)), q = p < .88 ? p : .88 + .12*(1. - exp((.88 - p)/.12)); return vec4(toScreen(c*q/p + max(p - 1., 0.)*.06) + grain(), clamp((p - 1.05)*.4, 0., 1.)); }`;

const ARCH = `
// distance to the edge of a round-headed opening (negative inside); p from the middle of its sill
float arch(vec2 p, vec2 s){ float r = s.x*.5; vec2 q = vec2(abs(p.x), p.y - (s.y - r)); return q.y > 0. ? length(q) - r : max(q.x - r, -p.y); }`;

const LEAVES = `
uniform sampler2D tLeaf, tLeaf2; uniform vec4 uLeafA, uLeafB; uniform vec3 uLeafC; uniform float uTime, uLeaf;
const vec3 LU = vec3(.64694, 0., .76254), LV = vec3(-.39249, -.85676, .33299);
// two boughs between the sun and the wall, each moving in its own slow wind
vec2 bough(vec2 u, vec4 b, float t, float k){
  vec2 a = (u - b.xy)/b.z; float r = b.w + .020*sin(t*.61 + k) + .012*sin(t*1.37 + k*2.);
  a += vec2(.010*sin(t*.83 + a.y*4.1 + k), .007*sin(t*1.09 + a.x*5.3 + k*1.7))*(.35 + length(a));
  return mat2(cos(r), sin(r), -sin(r), cos(r))*a + .5;
}
float leaves(vec3 P){
  if (uLeaf <= 0.) return 1.; vec2 u = vec2(dot(P, LU), -dot(P, LV));
  float l = texture(tLeaf, bough(u, uLeafA, uTime, 0.)).r*texture(tLeaf2, bough(u, uLeafB, uTime*1.13, 2.4)).r;
  return mix(1., l, uLeaf*mix(1., uLeafC.z, smoothstep(uLeafC.x, uLeafC.y, P.x)));
}`;

const VS = HEAD + `
layout(location=0) in vec3 aPos; layout(location=1) in vec3 aNor; layout(location=2) in vec2 aUv; layout(location=3) in vec2 aLight; layout(location=4) in vec4 aCol;
uniform mat4 uVP, uM; uniform float uTop; out vec3 vP; centroid out vec3 vN, vC; centroid out vec2 vU, vL;       // centroid: at a clean edge nothing is read from beyond it
void main(){ vec4 p = uM*vec4(aPos, 1.); vP = p.xyz; vN = mat3(uM)*aNor; vC = aCol.rgb; vU = aUv; vL = vec2(aLight.x, uTop > .5 ? aLight.y : 1. - aLight.y); gl_Position = uVP*p; }`;

// ------------------------------------------------------------------ the plaster work
// A moulding is a line drawn along a wall, so its section says everything about it. Four sections are used: the slim frame of a panel, the frame of an arch, the cornice, the skirting.
// For each of them, and for every slope the sun can have across it, one small table holds what reaches the eye: sun with the moulding's own shadows, the way the surface leans, how much of it
// is moulding, and how open to the sky it lies. The wall shader only asks how far across a moulding a point lies. Smaller copies of the table are not shrunk but worked out again for
// their own width: near the profiles are crisp, far away they are calm, and nothing flickers while the camera moves.
const SECTIONS = `
const vec2 REACH[4] = vec2[4](vec2(-.10, .20), vec2(-.03, .27), vec2(-.03, .47), vec2(0., .36));      // where each table begins and how wide it is
const float SLOPE = 1.65;`;
export const LINES = { w: 256, h: 32, n: 4 };
const FULL = HEAD + `out vec2 vT; void main(){ vec2 p = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.); vT = p*.5 + .5; gl_Position = vec4(p, 0., 1.); }`;
const lines = HEAD + SECTIONS + `
in vec2 vT; out vec4 o; uniform int uWhich; uniform float uCells;      // uCells: how many the table has across, at this size
float at(float a, float b, float x){ return clamp((x - a)/(b - a), 0., 1.); }
float edge(float a, float x){ return smoothstep(a - .0009, a + .0009, x); }
float swell(float t){ return sqrt(max(1. - (1. - t)*(1. - t), 0.)); }       // a quarter of a round: steep first, then level
float bead(float x, float c, float r){ return sqrt(max(r*r - (x - c)*(x - c), 0.)); }
/** Height of the section above the wall, in metres, and in y whether there is moulding at all. */
vec2 section(float t){
  if (uWhich == 0) {                                                        // panel: from its inside to its outside
    float h = .0045*edge(-.044, t) + .0145*swell(at(-.036, -.014, t)) - .0045*edge(-.003, t) - .0100*swell(at(.001, .021, t)); return vec2(max(h*(1. - edge(.041, t)), 0.) + bead(t, .0335, .0048), edge(-.044, t)*(1. - edge(.041, t)));
  }
  if (uWhich == 1) {                                                        // arch: from the edge of the opening outwards
    float h = .0080*at(-.002, .003, t) + bead(t, .0130, .0070)*.8 + .0050*edge(.0245, t) + bead(t, .0765, .0045) + .0060*edge(.0735, t); h += .0165*swell(at(.0830, .1160, t));
    h -= .0050*edge(.1290, t) + .0200*at(.1290, .1500, t)*(2. - at(.1290, .1500, t))*.98; return vec2(max(h*(1. - edge(.1530, t)), 0.), 1. - edge(.1530, t));
  }
  if (uWhich == 2) {                                                        // cornice: from the top of the wall downwards
    float s = at(.052, .108, t), h = .050 - .006*edge(.046, t) - .018*s*s*(3. - 2.*s) - .005*edge(.114, t) - .009*edge(.176, t) - .012*swell(at(.182, .216, t)); h = max(h*(1. - edge(.217, t)), 0.) + bead(t, .3060, .0070);
    return vec2(h, 1. - edge(.217, t) + edge(.2985, t)*(1. - edge(.3135, t)));
  }
  float s = at(.176, .206, t), h = .022 - .009*s*s*(3. - 2.*s) - .003*edge(.212, t) - .009*swell(at(.216, .240, t)); h = max(h*(1. - edge(.241, t)), 0.) + bead(t, .2540, .0055);      // skirting: from the floor upwards
  return vec2(h, 1. - edge(.2600, t));
}
void main(){
  float slope = (vT.y*2. - 1.)*SLOPE, d = REACH[uWhich].x + vT.x*REACH[uWhich].y, wide = REACH[uWhich].y/uCells; int n = int(clamp(wide/.0005, 3., 40.)); vec4 sum = vec4(0.);
  for (int i = 0; i < n; i++) {
    float t = d + ((float(i) + .5)/float(n) - .5)*wide, k = .0007; vec2 s = section(t); float g = (section(t + k).x - section(t - k).x)/(2.*k), up = 1./sqrt(1. + g*g), lit = 1., left = 0., right = 0.;
    for (int j = 1; j <= 34; j++) { float q = float(j)*.0016; lit = min(lit, 1. - smoothstep(-.0004, .0016, section(t + slope*q).x - s.x - q)); }                             // its own small shadows
    for (int j = 1; j <= 9; j++) { float q = float(j)*.0045; left = max(left, (section(t - q).x - s.x)/q); right = max(right, (section(t + q).x - s.x)/q); }           // and how much sky is hidden
    float open = 1. - .5*(left/sqrt(1. + left*left) + right/sqrt(1. + right*right));
    sum += vec4(max(1. - g*slope, 0.)*up*lit*.5, .5 - .5*g*up, s.y, open);
  }
  o = sum/float(n);
}`;
const PLASTERWORK = SECTIONS + `
uniform sampler2DArray tLines; uniform vec4 uPanels[2], uArches[3], uWall; uniform ivec2 uCount; uniform bool uMoulded;      // uWall: foot and head of the wall, its left and right end
vec4 line(int which, float d, float e, float slope){ vec2 r = REACH[which]; return textureLod(tLines, vec3((d - r.x)/r.y, .5 + .5*slope/SLOPE, float(which)), log2(max(e*float(${LINES.w})/r.y, 1.)) - .35); }
/** Which moulding runs through this point of the wall (-1: none), how far across it the point lies, and in which direction that distance grows. */
int moulding(vec2 p, bool front, float px, out float d, out vec2 way){
  if (front) {
    for (int i = 0; i < uCount.y; i++) { vec2 q = p - uArches[i].xy, s = uArches[i].zw; float r = s.x*.5, u = q.y - s.y + r, k = arch(q, s); if (k > .1535 && p.y < uWall.x + .30) continue; if (k < .20) { d = k; way = u > 0. ? normalize(vec2(q.x, u)) : abs(q.x) - r > -q.y ? vec2(sign(q.x), 0.) : vec2(0., -1.); return 1; } }
    for (int i = 0; i < uCount.x; i++) { vec4 r = uPanels[i]; vec2 c = p - (r.xy + r.zw)*.5, q = abs(c) - (r.zw - r.xy)*.5; float k = max(q.x, q.y); if (abs(k) < .10) { d = k; float w = clamp((q.y - q.x)/px + .5, 0., 1.); way = normalize(vec2(sign(c.x)*(1. - w), sign(c.y)*w)); return 0; } }
  }
  if (p.y > uWall.y - .44) { d = uWall.y - p.y; way = vec2(0., -1.); return 2; }
  if (p.y < uWall.x + .36) { d = p.y - uWall.x; way = vec2(0., 1.); return 3; }
  return -1;
}`;

const FINE = `
uniform sampler2D tSkin;
const vec3 TRIM = vec3(.93, .885, .835);                    // the pearl of all mouldings
// a thin line seen by a pixel of the width e: when it gets finer than the pixel it pales instead of breaking up
float hair(float x, float w, float e){ return clamp((w + e*.5 - abs(x))/e, 0., min(1., 2.*w/e)); }`;
// Soft gold: it shows the light around it more than a colour of its own.
const GILT = `
const vec3 GOLD = vec3(.80, .575, .345);
vec3 gilt(vec3 n, vec3 v, vec3 amb, float sun){ vec3 r = reflect(-v, n); float up = smoothstep(-.35, .7, r.y); return GOLD*(mix(vec3(.50, .42, .36), vec3(1.55, 1.45, 1.32), up)*(.55 + .45*lum(amb)) + pow(max(dot(r, SUN), 0.), 10.)*2.2*sun + sun*.55); }`;

// ------------------------------------------------------------------ marble, and the skin of the plaster
// One tile, made once: r the fine veins of the stone, g the clouds between them; b, a the relief a trowel leaves in plaster, as its slope to the right and upwards.
// The marble picks its step of the tile by the average width of a pixel on the floor (.0053144 = .27 to the fourth, the size of the tile): half the price of letting the card look along both directions.
const LATTICE = `
float h(vec2 p){ vec3 a = fract(vec3(p.xyx)*.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y)*a.z); }
float v(vec2 p, vec2 n){ vec2 i = floor(p), f = fract(p); f = f*f*f*(f*(f*6. - 15.) + 10.); return mix(mix(h(mod(i, n)), h(mod(i + vec2(1, 0), n)), f.x), mix(h(mod(i + vec2(0, 1), n)), h(mod(i + 1., n)), f.x), f.y); }
float fbm(vec2 p, vec2 n, int k, float g){ float s = 0., a = 1., t = 0.; for (int i = 0; i < k; i++){ s += a*v(p*n + float(i)*17., n); t += a; a *= g; n *= 2.; } return s/t; }`;
const skin = HEAD + LATTICE + `
in vec2 vT; out vec4 o; uniform float uSide; uniform sampler2D tNoise;
/** Veins are the lines along which a slow, torn field crosses its middle: how far away the next one is, in tiles. */
float vein(vec2 p, vec2 n, float seed){ float f = fbm(p + seed, n, 5, .52) - .5; return abs(f)/max(length(vec2(dFdx(f), dFdy(f)))*uSide, .35); }
float rise(vec2 p, vec2 s){ return texture(tNoise, p).g - texture(tNoise, p + s*.0052).g + .55*(texture(tNoise, p*3.).r - texture(tNoise, p*3. + s*.0044).r); }
void main(){
  vec2 p = vT, w = vec2(fbm(p, vec2(3.), 4, .5), fbm(p + .37, vec2(3.), 4, .5)) - .5, q = p + w*.16; vec2 a = vec2(q.x + q.y, q.x - q.y), b = vec2(q.x*2. + q.y, q.x - q.y*2.);
  float thick = fbm(p + .61, vec2(5.), 3, .5), here = smoothstep(.40, .72, fbm(p + .19, vec2(3.), 3, .5)), there = smoothstep(.45, .80, fbm(p + .83, vec2(4.), 3, .5));
  float long_ = vein(a, vec2(1., 3.), 0.), fine = vein(b, vec2(2., 3.), .5), veins = max((1. - smoothstep(0., .0008 + .0040*thick*thick, long_))*(.35 + .65*here), (1. - smoothstep(0., .0006 + .0016*thick, fine))*.55*there), mist = (1. - smoothstep(0., .030 + .05*thick, long_))*here;
  o = vec4(max(veins, mist*.22), clamp((fbm(p + w*.1, vec2(3.), 5, .55) - .5)*1.7 + .5, 0., 1.), .5 + 2.*vec2(rise(p, vec2(1., 0.)), rise(p, vec2(0., 1.))));
}`;
const MARBLE = `
uniform vec4 uSlab, uBack[3], uBand; uniform vec3 uTone[3], uMedal; uniform float uInlay, uGloss; uniform int uBacks; uniform sampler2D tMirror; uniform vec2 uRes;
const vec3 ROSE = vec3(.66, .48, .45), DOVE = vec3(.60, .61, .64);
/** The star under the chandelier: rings and sixteen facets, light and shade side by side. q from its middle, in radii. */
vec4 star(vec2 q, float e, out float gold){
  float r = length(q), a = atan(q.y, q.x)/6.2831853*8., f = fract(a) - .5, g = fract(a + .5) - .5, A = clamp((mix(.80, .20, min(abs(g)*2., 1.)) - r)/e + .5, 0., 1.), B = clamp((mix(.60, .18, min(abs(f)*2., 1.)) - r)/e + .5, 0., 1.); vec3 c = vec3(.93, .89, .84);
  c = mix(c, f > 0. ? vec3(.86, .80, .75) : DOVE*1.18, B); c = mix(c, g > 0. ? ROSE*1.22 : ROSE*.92, A); c = mix(c, ROSE, clamp((r - .885)/e + .5, 0., 1.)); c = mix(c, vec3(.93, .89, .84), clamp((.125 - r)/e + .5, 0., 1.)); c = mix(c, ROSE*.95, clamp((.075 - r)/e + .5, 0., 1.));
  gold = max(max(hair(r - .885, .006, e), hair(r - .995, .007, e)), max(hair(r - .84, .003, e), hair(r - .125, .004, e))); return vec4(c, clamp((1. - r)/e + .5, 0., 1.));
}
/** Colour of the floor at p. No vein runs on across a joint; at the corners of the slabs lies a small rose stone with a hair of gold round it. */
vec3 marble(vec3 c, vec2 p, vec2 dx, vec2 dy, out float gold){
  vec2 at = (p - uSlab.zw)/uSlab.xy, id = floor(at), turn = vec2(ign(id.yx*7.13 + 3.) > .5 ? 1. : -1., ign(id*5.71 + 1.) > .5 ? 1. : -1.)*.27, from = vec2(ign(id*11.3 + 2.), ign(id.yx*13.7 + 5.));
  float lod = .25*log2(max(dot(dx, dx)*dot(dy, dy)*.0053144, 1e-12)) + log2(float(textureSize(tSkin, 0).x)); vec2 s = textureLod(tSkin, p*turn + from, lod).rg, b = textureLod(tSkin, (p*turn).yx*.43 + from.yx, lod - 1.2).rg; gold = 0.;
  c *= vec3(1.16, 1.12, 1.075)*mix(vec3(1.), vec3(.60, .565, .56), clamp(s.r*.62 + b.r*.78, 0., 1.))*(1. + (s.g - .5)*.10 + (b.g - .5)*.13);
  if (uInlay > 0.) {
    vec2 k = abs(fract(at + .5) - .5), way = sign(fract(at + .5) - .5)/uSlab.xy; float d = k.x + k.y, e = abs(dot(way, dx)) + abs(dot(way, dy)), far = fade(.030, .110, e);
    c = mix(c, ROSE*(1. + (s.g - .5)*.35 - s.r*.12), clamp((.0555 - d)/e + .5, 0., 1.)*(1. - far)); gold = hair(d - .0588, .0033, e)*(1. - far);
  }
  float px = length(dx) + length(dy), grain = 1. + (s.g - .5)*.30 - s.r*.16 - b.r*.10;
  if (uBand.y > uBand.x) {                                                             // a border of rose stone along the walls
    float d = min(min(p.x - uBand.x, uBand.y - p.x), min(p.y - uBand.z, uBand.w - p.y)), k = clamp((d - .30)/px + .5, 0., 1.)*clamp((.46 - d)/px + .5, 0., 1.); c = mix(c, ROSE*grain, k); gold = max(gold*(1. - k), max(hair(d - .295, .0045, px), hair(d - .465, .0045, px)));
  }
  if (uMedal.z > 0.) { vec2 q = (p - uMedal.xy)/uMedal.z; if (dot(q, q) < 1.05) { float g; vec4 m = star(q, px/uMedal.z, g); c = mix(c, pow(m.rgb, vec3(1.35))*vec3(1.05, 1.02, .99)*grain, m.a); gold = mix(gold, g, m.a); } }
  return c;
}
/** The flatter one looks at polished stone, the more it shows of what stands behind it. */
float polish(float up){ return .02 + .58*pow(1. - max(up, 0.), 5.); }
/** What that is, softer with every step between the floor and the wall: skirting, colour of the wall, and above it the pale sky. r: the way the look goes on from here. */
vec3 behind(vec3 p, vec3 r){
  vec3 c = vec3(1.36, 1.20, 1.08); if (r.z > -.02) return c;
  for (int i = 0; i < uBacks; i++) {
    vec4 w = uBack[i]; float t = (p.z - w.z)/-r.z; if (t < 0.) continue; vec2 h = p.xy + r.xy*t; float s = .03 + t*.12;
    c = mix(c, mix(TRIM*1.35, uTone[i], smoothstep(.26 - s, .26 + s, h.y - p.y)), smoothstep(-s, s, h.x - w.x)*smoothstep(-s, s, w.y - h.x)*smoothstep(-s, s, w.w - h.y));
  }
  return c;
}`;

// ------------------------------------------------------------------ plaster, marble, gold, letters
/** kinds: STONE marble instead of plaster; FORE the front of the house, with leaves in the sun; LAMP a place with lamps of its own */
const surface = (...kinds) => HEAD + kinds.map(k => `#define ${k}\n`).join('') + RESPONSE + ARCH + FINE + GILT + (kinds.includes('STONE') ? MARBLE : PLASTERWORK) + (kinds.includes('FORE') ? LEAVES : '') + `
in vec3 vP; centroid in vec3 vN, vC; centroid in vec2 vL; out vec4 o;
uniform sampler2D tAmb, tSun, tNoise; uniform vec3 uAmb, uSun, uEye; uniform float uScale, uClip, uLift;
#ifdef FORE
uniform float uSpill;
#endif
#ifdef LAMP
uniform sampler2D tLamp; uniform vec3 uHaze; uniform float uLamp, uLampScale;
#endif
void main(){
  if (vP.y < uClip) discard;
  vec3 n = normalize(vN), a = abs(n), dx = dFdx(vP), dy = dFdy(vP), v = normalize(uEye - vP), c = vC, gn = n; bool flr = a.y > max(a.x, a.z), side = a.x > a.z;
  vec3 amb = texture(tAmb, vL).rgb; amb *= amb*uScale; amb = max(amb, vec3(.20)); float al = lum(amb), sun = texture(tSun, vL).r, gold = 0.; amb = mix(vec3(al), amb, .66*smoothstep(-.02, .34, al));      // the eye takes most of the colour out of bounced light
#ifdef STONE
  c = flr ? marble(c, vP.xz, dx.xz, dy.xz, gold) : side ? marble(c, vP.zy, dx.zy, dy.zy, gold) : marble(c, vP.xy, dx.xy, dy.xy, gold); if (!flr) gold = 0.;
#else
  // hand-finished plaster: broad clouds of tone, trowel marks, and a grain that only the raking sun brings out
  vec2 q = flr ? vP.xz : side ? vP.zy : vP.xy, big = texture(tNoise, q*vec2(.061, .072) + .21).bg - .5; float clouds = 1. + big.x*.085 + big.y*.055, g = dot(texture(tSkin, q*1.35).ba - .5, normalize(flr ? SUN.xz : side ? SUN.zy : SUN.xy))*.5;
  if (uMoulded) {
    if (vP.y > uWall.y - .052) c = TRIM;                                                // the coping is pearl all round
    if (a.y < .5 && !(uCount.y > 0 && n.z < .3 && vP.x > uWall.z + .02 && vP.x < uWall.w - .02)) {        // mouldings run on every upright face, but not into the reveal of an arch
      vec3 t = normalize(vec3(n.z, 0., -n.x)); vec2 u = vec2(dot(dx, t), dx.y), w = vec2(dot(dy, t), dy.y), way, L = vec2(dot(SUN, t), SUN.y)/max(dot(SUN, n), .2); float d; int which = moulding(vP.xy, n.z > .3, length(u) + length(w), d, way);
      if (which >= 0) {
        float e = abs(dot(way, u)) + abs(dot(way, w)); vec4 m = line(which, d, e, clamp(dot(L, way), -SLOPE, SLOPE)); float lean = m.g*2. - 1.;
        sun *= mix(1., m.r*2., .94); amb *= (1. + lean*dot(way, vec2(-.14, .50)))*mix(1., m.a, .8); c = mix(c, TRIM, m.b); g *= 1. - m.b*.7;
        if (which == 1) { gold = hair(d - .0130, .0068, e)*fade(.021, .011, e); gn = normalize(n + (t*way.x + vec3(0., way.y, 0.))*clamp((d - .0130)/.0068, -1., 1.)*.7); }
      }
    }
  }
  c *= clouds; sun *= clamp(1. + g*.72, .6, 1.4); amb *= 1. + g*.16;
#endif
#ifdef FORE
  sun *= leaves(vP); amb = max(amb, vec3(.62, .60, .58)*uLift*(.72 + .28*n.y));              // a leaf that has swung open stands in the light of the court
#endif
  vec3 l = amb*uAmb + sun*uSun;
#ifdef FORE
  // the court behind the middle door throws its light out onto the steps
  if (uSpill > 0.) { vec3 d = vec3(.15, 1.75, -1.5) - vP; float r2 = dot(d, d); vec3 w = d/sqrt(r2); float k = clamp(vP.z/max(vP.z + 1.5, .01), 0., 1.); vec2 x = mix(vP.xy, vec2(.15, 1.75), k) - vec2(0., .45);
    l += vec3(1., .93, .88)*uSpill*max(dot(n, w), 0.)*step(-.6, vP.z)*fade(.55, -.45, arch(x, vec2(2.2, 4.3)))*7./(1. + r2); }
#endif
  c *= l; if (gold > 0.) c = mix(c, gilt(gn, v, amb, sun), gold);
#ifdef STONE
  if (n.y > .5 && uGloss <= 0.) c = mix(c, behind(vP, vec3(-v.x, v.y, -v.z)), polish(v.y));
#endif
#ifdef LAMP
  vec3 k = texture(tLamp, vL).rgb; k *= k*uLampScale*uLamp; k /= 1. + lum(k)*1.15; c += vC*vec3(1., .86, .74)*k*1.1; c = mix(c, uHaze, 1. - exp(-max(distance(uEye, vP) - 14., 0.)*.050));
#endif
  o = finish(c);
#ifdef STONE
  if (n.y > .5 && uGloss > 0.) {                                                       // a polished floor holds the whole room upside down: clear at its feet, softer the higher it reaches
    vec2 u = gl_FragCoord.xy/uRes, w = (texture(tSkin, vP.xz*.31).ba - .5)*.012; float jig = ign(gl_FragCoord.xy) - .5, sp = .0035 + .006*v.y; vec3 m = vec3(0.); float t = 0.;
    for (int i = 0; i < 5; i++) { float k = (float(i) - 2. + jig)*1.35, q = exp(-k*k*.16); vec3 r = textureLod(tMirror, clamp(u + w*vec2(.6, 1.) + vec2(ign(gl_FragCoord.yx + float(i)*7.) - .5, k)*vec2(.0012, sp), .002, .998), 1.5 + abs(k)*.45).rgb; m += r*r*q; t += q; }
    float F = uGloss*(.055 + .80*pow(1. - max(v.y, 0.), 4.2))*(1. - gold*.6); o.rgb = sqrt(mix(o.rgb*o.rgb, m/t, clamp(F, 0., .72)));
  }
#endif
}`;

// ------------------------------------------------------------------ photographs and films
const picture = HEAD + RESPONSE + ARCH + LEAVES + `
in vec3 vP; centroid in vec3 vN; centroid in vec2 vU; out vec4 o;
uniform sampler2D tPic, tFilm, tNoise; uniform vec4 uCrop, uFrame; uniform vec3 uEye, uTintSun, uTintAir; uniform float uMix, uFlip, uGlow, uAir, uSunK, uDim, uClip;
uniform vec4 uHole; uniform float uDepth;     // the opening it stands in (middle x, sill, width, height) and how deep
void main(){
  if (vP.y < uClip) discard;
  vec2 u = (vU - uFrame.xy)/uFrame.zw; if (uFlip > .5) u.y = 1. - u.y;               // 0..1 from the top left
  vec3 n = normalize(vN), v = normalize(uEye - vP); if (!gl_FrontFacing) n = -n;
  float g = texture(tNoise, vP.xy*3.1 + vP.z*2.7).r - .5;
  vec2 t = uCrop.xy + u*uCrop.zw; vec3 c = texture(tPic, t).rgb;
  if (uMix > 0.) c = mix(c, texture(tFilm, t).rgb, uMix);
  c = toLin(c);
  // light on the print: its own glow, open air, and the sun where it reaches past the edge of the opening
  float sun = uSunK, rim = 1.;
  if (uHole.z > 0.) {
    vec2 w = vP.xy - uHole.xy; rim = 1. - .40*exp(arch(w, uHole.zw)/.075)*step(.01, uDepth);
    sun *= fade(.14, -.20, arch(w + SUN.xy/SUN.z*uDepth, uHole.zw));
  }
  sun *= clamp(dot(n, SUN)/.5543, 0., 1.)*mix(1., leaves(vP), smoothstep(.36, .60, length((u - vec2(.5, .40))*vec2(1., 1.45))));      // leaves brush the corners, never a face
  c *= uGlow + (uAir*uTintAir + sun*uTintSun)*rim;
  float f = pow(1. - abs(dot(n, v)), 5.); c = c*(1. + g*.03) + vec3(.78, .85, .95)*(.008 + .30*f)*(uAir + sun)*rim;
  o = shown(c*uDim);
}`;

const SKYLIB = `
uniform sampler2D tNoise; uniform vec4 uSky[5]; uniform float uCloud, uDrift, uPale;
vec3 air(float y){ vec3 c = uSky[0].rgb; for (int i = 1; i < 5; i++) { float a = uSky[i-1].w, b = uSky[i].w, k = (b - a)*.35; c = mix(c, uSky[i].rgb, smoothstep(i > 1 ? a - k : a, b + k, y)); } return c; }      // each colour begins before the last one has ended: no bands
vec3 sky(vec3 d){
  float y = max(d.y, 0.); vec3 c = air(y);
  if (uCloud > 0.) {                                                                   // a breath of high cloud, combed by the wind
    vec2 w = d.xz/(y + .12); float t = uDrift*.0011;
    float a = texture(tNoise, w*vec2(.038, .072) + vec2(t, t*.2)).b, b = texture(tNoise, w*vec2(.10, .21) + vec2(t*2.3, .3) + a*.11).b, f = texture(tNoise, w*vec2(.27, .62) + vec2(t*3.1, .7) + b*.09).g;
    float k = smoothstep(.54, .98, a*.62 + b*.42 + (f - .5)*.24)*smoothstep(.02, .20, y); c = mix(c, mix(uSky[0].rgb, uSky[1].rgb, uPale)*mix(1., exp(-y*3.2), uPale) + .02, k*uCloud);
  }
  return c;
}`;

// ------------------------------------------------------------------ the kit: gold, lacquer, pearl, glass
// What stands around it is worked out, not painted: open sky, the pale floor in the sun, the soft line where they meet, and the wall behind.
/** FINE: the small pieces of the house. They have no light map: every corner brings its own light along. */
const things = (...kinds) => HEAD + kinds.map(k => `#define ${k}\n`).join('') + RESPONSE + SKYLIB + `
in vec3 vP; centroid in vec3 vN, vC; centroid in vec2 vL, vU; out vec4 o;
uniform sampler2D tAmb, tSun, tCol; uniform vec3 uAmb, uSun, uEye, uWall; uniform float uScale, uClip, uTime;
uniform vec4 uMat;      // metal, roughness, edge strength, kind: 0 plain, 1 pearl, 2 mirror, 3 glass, 4 soft, 5 shell
vec3 around(vec3 d, float r){
  float s = mix(.010, .50, r); vec3 up = air(clamp(d.y + s*.3, 0., 1.)), low = vec3(1.42, 1.22, 1.08)*mix(.46, 1., smoothstep(-1., -.10, d.y));
  float indoors = smoothstep(15.2, 15.8, -vP.z)*step(-vP.z, 38.1); up = mix(up, vec3(1.62, 1.40, 1.20)*mix(.42, 1.30, smoothstep(.15, .85, d.y)), indoors); low *= 1. - .30*indoors;      // in the gallery it is a warm ceiling, not the sky
  vec3 c = mix(low, up, smoothstep(-s, s, d.y)); c *= 1. - .34*(1. - r*.7)*exp(-pow((d.y + .012)/(.030 + s*.9), 2.));
  // walls on both sides and open light between them: what turns a round shape into metal
  float side = atan(d.x, d.z), k = 1. - smoothstep(.55, .95, abs(d.y)), e = .05 + s*.8;
  float left = smoothstep(-2.05 - e, -2.05 + e, side)*(1. - smoothstep(-1.02 - e, -1.02 + e, side)), post = fade(.10 + e, 0., abs(side + .52)), right = smoothstep(.62 - e, .62 + e, side);
  c = mix(c, vec3(2.15, 1.92, 1.72), left*k*.85); c = mix(c, vec3(.34, .27, .25), post*k*.70*(1. - r*.5)); c = mix(c, c*vec3(.60, .55, .54), right*k);
  float w = smoothstep(.02, .22 + s, -d.z)*(1. - smoothstep(.50 - s*.4, .74 + s*.4, d.y)); c = mix(c, uWall*mix(.55, 1., smoothstep(-.6, .5, d.y)), w*.45);
  return c + vec3(1., .78, .56)*pow(max(dot(d, SUN), 0.), mix(60., 5., r))*mix(1.8, .5, r);
}
void main(){
  if (vP.y < uClip) discard;
  vec3 n = normalize(vN), v = normalize(uEye - vP); if (dot(n, v) < 0.) n = -n; float nv = max(dot(n, v), 1e-3), rough = uMat.y, kind = uMat.w;
#ifdef FINE
  vec3 amb = vec3(vU, vL.x); float sun = 1. - vL.y;
#else
  vec3 amb = texture(tAmb, vL).rgb; float sun = texture(tSun, vL).r;
#endif
  amb *= amb*uScale; float al = lum(amb); amb = mix(vec3(al), amb, .75); vec3 li = amb*uAmb + sun*uSun, c = vC;
#ifdef FINE
  if (kind > 5.5) { o = finish(vec3(1.62, 1.44, 1.24)*(.78 + .30*nv)); return; }                    // opal glass with a lamp behind it
#else
  c *= toLin(texture(tCol, vL).rgb);
#endif
  float nl = dot(n, SUN), lit = smoothstep(.02, .30, sun/max(nl, .10))*step(0., nl), open = clamp(al*1.35 + .08, 0., 1.); nl = max(nl, 0.);
  vec3 r = reflect(-v, n), h = normalize(v + SUN); float nh = max(dot(n, h), 0.);
  float a = max(rough*rough, .0045), d = nh*nh*(a*a - 1.) + 1., spec = a*a/(3.14159*d*d)*.25/max(nl*(1. - a) + a, .1)*nl*lit;
  vec3 f0 = mix(vec3(uMat.z), c, uMat.x), F = f0 + (max(vec3(1. - rough), f0) - f0)*pow(1. - nv, 5.)*(1. - .5*step(uMat.x, .5)), e = around(r, rough)*mix(open, 1., .25)*mix(vec3(1.), pow(max(c, vec3(.02))/max(max(c.r, c.g), max(c.b, .02)), vec3(.6*(1. - open))), uMat.x), dif = c*(1. - uMat.x)*li;
  if (kind > .5 && kind < 1.5) {                                                       // pearl: light from under the skin, rose to green towards the edge
    float w = pow(1. - nv, 1.5); vec3 lustre = .5 + .5*cos(6.2831853*(vec3(.02, .36, .64) + w*.90 + n.y*.14));
    dif = c*vec3(1.03, 1., .94)*(li*.90 + lum(li)*.06)*(.76 + .24*nv) + (lustre*vec3(1.05, 1., .84) - .34)*lum(li)*.20*smoothstep(.05, .75, w)*(1. - .5*w); F = vec3(.080) + .50*pow(1. - nv, 3.); spec = (smoothstep(.962, .990, nh)*11. + pow(nh, 20.)*2.2)*lit; e = mix(e, around(n, .9), .12);
  } else if (kind > 1.5 && kind < 2.5) { vec2 q = vP.xy*vec2(.10, .34) + vec2(uDrift*.0016, .1); float w = smoothstep(.50, .92, texture(tNoise, q).b*.7 + texture(tNoise, q*2.7 + .3).b*.36); e = mix(air(clamp(.30 + (vP.y - 1.3)*.48, .05, .9)), uSky[1].rgb*1.15, w*.5); F = vec3(.93, .95, .96)*(.86 + .14*smoothstep(0., .5, open)); dif = vec3(.004); spec = 0.; }
  else if (kind > 2.5 && kind < 3.5) { float w = 1. - nv; vec3 coat = .5 + .5*cos(6.2831853*(vec3(.78, .52, .10) + w*1.1)); dif = c*li*.5; F = vec3(.045) + coat*.13*smoothstep(.02, .55, w) + .9*pow(w, 4.5); }
  else if (kind > 3.5 && kind < 4.5) { float w = pow(1. - nv, 2.); dif = c*(li + lum(li)*w*.55); F *= .25; }
  else if (kind > 4.5) { float warm = pow(max(dot(-v, SUN)*.5 + .5, 0.), 2.); dif = c*(li*1.05 + uSun*.16*warm + amb*.25); }                                   // acetate lets some light through
  o = finish(dif + e*F + min(spec, 26.)*F*uSun*1.15);
}`;

// ------------------------------------------------------------------ sky
const SKYVS = HEAD + `out vec2 vR; uniform vec4 uRay; void main(){ vec2 p = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.); vR = p*uRay.xy + uRay.zw; gl_Position = vec4(p, 1., 1.); }`;
const skyfs = HEAD + RESPONSE + SKYLIB + `in vec2 vR; out vec4 o; void main(){ o = finish(sky(normalize(vec3(vR, -1.)))); o.a = 0.; }`;

// ------------------------------------------------------------------ water
const water = HEAD + RESPONSE + SKYLIB + `
in vec3 vP; out vec4 o; uniform sampler2D tMirror; uniform vec3 uEye, uDeep; uniform vec2 uRes; uniform vec4 uMist; uniform float uTime, uWave, uGlass;
// uGlass: how much of a mirror it is; uMist: from where to where the far end melts into the air, and where, on this side, the mirror gives way to clear pale water
void main(){
  vec3 e = uEye - vP; float d = length(e); vec3 v = e/d; vec2 w = vP.xz;
  vec2 a = texture(tNoise, w*vec2(.052, .083) + uTime*vec2(.0031, .0046)).gb - .5, b = texture(tNoise, w.yx*vec2(.13, .19) - uTime*vec2(.0062, .0041) + .37).bg - .5, c = texture(tNoise, w*.53 + uTime*vec2(.013, -.009)).gb - .5;
  vec2 n = (a*1.15 + b*.62 + c*.16)*uWave;
  float near = fade(26., 4., d); vec2 u = gl_FragCoord.xy/uRes;
  vec2 off = vec2(n.x*.030, n.y*.075)*(.35 + .65*near);
  // five looks into the mirror, spread upwards and downwards as real ripples do
  vec4 r = vec4(0.); float jig = ign(gl_FragCoord.xy) - .5, sp = (.0036 + .0050*(1. - near))*uWave, sum = 0.; for (int i = 0; i < 5; i++) { float k = float(i) - 2. + jig*.9, q = exp(-k*k*.42); vec4 m = textureLod(tMirror, clamp(u + off*(1. + k*.22) + vec2(0., k*sp), .002, .998), .30 + abs(k)*.45); r += vec4(m.rgb*m.rgb, m.a)*q; sum += q; } r /= sum;
  float nv = clamp(v.y + n.y*.35, .0, 1.), F = clamp(.13 + .87*pow(1. - nv, 2.9), 0., .94)*uGlass*(1. - .90*smoothstep(uMist.z, uMist.w, vP.z)); // long, low ripples: seen from here they are lines, not clouds
  float rip = (texture(tNoise, w*vec2(.09, .55) + uTime*vec2(.004, .010)).g - .5)*.9 + (texture(tNoise, w*vec2(.21, 1.35) - uTime*vec2(.006, .013)).b - .5)*.7*near;
  vec3 body = finish(uDeep*(1. + (a.x + b.y)*.10 + rip*.30)).rgb;
  o = vec4(mix(sqrt(mix(body*body, r.rgb*vec3(.965, .98, 1.), F)), finish(air(0.)).rgb, fade(uMist.x, uMist.y, d)) + grain(), r.a*F);
}`;

// ------------------------------------------------------------------ the script, a thread of gold that is written stroke by stroke
const script = HEAD + RESPONSE + `
in vec3 vP; centroid in vec3 vN; centroid in vec2 vU; out vec4 o; uniform vec3 uEye; uniform float uWrite, uClip;
void main(){
  if (vP.y < uClip || vU.x > uWrite) discard; vec3 n = normalize(vN), v = normalize(uEye - vP), r = reflect(-v, n); float up = smoothstep(-.6, .8, r.y), tip = exp(-pow((uWrite - vU.x)*60., 2.))*step(uWrite, 1.01);
  vec3 g = vec3(.60, .37, .18)*(mix(vec3(.42, .34, .30), vec3(1.9, 1.7, 1.5), up) + pow(max(dot(r, normalize(vec3(-.55, .62, .56))), 0.), 14.)*3.2);
  o = finish(g + vec3(3., 2.2, 1.5)*tip*1.3); o.a = max(o.a, tip*.8);
}`;

// ------------------------------------------------------------------ the pictures in the polished floor
// Drawn on the very patch of floor on which a visitor sees them; the look goes on from there to the picture, and the longer the way, the softer it gets.
const SHEENVS = HEAD + `uniform mat4 uVP; uniform vec3 uFoot[4]; out vec3 vP; void main(){ vP = uFoot[gl_VertexID]; gl_Position = uVP*vec4(vP, 1.); }`;
const sheen = HEAD + RESPONSE + ARCH + `
in vec3 vP; out vec4 o; uniform sampler2D tPic; uniform vec3 uEye, uMid, uFace, uSide; uniform vec4 uCrop; uniform vec2 uHalf; uniform float uRound, uK, uLight;      // middle, facing, right and half size of the picture
void main(){
  vec3 v = normalize(uEye - vP), r = vec3(-v.x, v.y, -v.z); float t = dot(uMid - vP, uFace)/min(dot(r, uFace), -1e-3); vec3 h = vP + r*t - uMid; vec2 q = vec2(dot(h, uSide), h.y); float s = .012 + t*.045, k = 0.; vec3 c = vec3(0.);
  float l = log2(max(s*float(textureSize(tPic, 0).y)*uCrop.w/uHalf.y*.5, 1.)) + .4;
  for (int i = -1; i < 2; i++) {                                                        // stone stretches a reflection upwards and downwards
    vec2 p = q + vec2(0., float(i)*s*2.4); float a = 1. - smoothstep(-s, s, uRound > .5 ? arch(p + vec2(0., uHalf.y), uHalf*2.) : max(abs(p.x) - uHalf.x, abs(p.y) - uHalf.y));
    vec2 u = uCrop.xy + clamp(vec2(.5, .5) + vec2(p.x, -p.y)/uHalf*.5, .01, .99)*uCrop.zw; vec3 b = textureLod(tPic, u, l).rgb; c += b*b*a; k += a;
  }
  float f = uK*(.02 + .58*pow(1. - max(v.y, 0.), 5.))*exp(-t*.22)*k/3.; o = vec4(shown(c/max(k, .001)*uLight).rgb*f, f);
}`;

// ------------------------------------------------------------------ the sun in the compact's mirror
const FLAREVS = HEAD + `layout(location=0) in vec2 aQ; uniform mat4 uVP; uniform vec3 uO; uniform float uSize; out vec2 vQ; void main(){ vQ = aQ; gl_Position = uVP*vec4(uO + vec3(aQ*uSize, 0.), 1.); }`;
const flare = HEAD + RESPONSE + `
in vec2 vQ; out vec4 o; uniform vec4 uTint;
void main(){ float d = length(vQ), k = exp(-d*d*210.) + .13*exp(-d*d*22.) + .10*exp(-d*5.) + .42*exp(-abs(vQ.y)*95.)*exp(-abs(vQ.x)*4.6) + .22*exp(-abs(vQ.x)*95.)*exp(-abs(vQ.y)*8.); o = vec4(toScreen(uTint.rgb*k*(1. - smoothstep(.82, 1., d))*uTint.a) + grain(), 0.); }`;

// ------------------------------------------------------------------ the satin strip across the foot of the first picture
// Height of the cloth at a place (all lengths in strip heights). It is heavy: a few broad folds of uneven width lean into one another and travel slowly along the band.
const FOLDS = `
float ridge(float a){ float s = .5 + .5*sin(a); return s*s*(3. - 2.*s); }
float cloth(vec2 p, float t){
  float a = p.x*.92 + p.y*.58 + 1.30*sin(p.x*.27 + t*.05) + .30*sin(p.y*1.5 + p.x*.6 - t*.09);
  float b = p.x*1.86 - p.y*.82 + 1.60*sin(p.x*.38 - t*.07 + 1.7) + .34*sin(p.y*1.9 + p.x*.8 + t*.08);
  return .40*ridge(a - t*.16) + .15*ridge(b - t*.23)*(.40 + .60*ridge(a*.7 + 1.));
}
const float OVER = 1.16;`;                               // the drawn piece is a little higher than the cloth: the rest is its shadow on the floor
const STRIPVS = HEAD + FOLDS + `
layout(location=0) in vec2 aQ; uniform mat4 uVP; uniform vec4 uBand; uniform vec3 uAt; uniform float uTime; out vec2 vQ, vG; out vec3 vP;
void main(){
  float U = uBand.y, x = (aQ.x - .5)*uBand.x/U, y = aQ.y*OVER - .5, hem = .012*sin(x*.62 + uTime*.13) + .006*sin(x*1.9 - uTime*.21); const float e = .02; vec2 w = vec2(x, min(y, .5)); float h = cloth(w, uTime); vec3 q = uAt + U*vec3(x, y + hem, (h - .24)*.26);
  vQ = vec2(aQ.x, aQ.y*OVER); vG = vec2(cloth(w + vec2(e, 0.), uTime) - h, cloth(w + vec2(0., e), uTime) - h)/e; vP = q; gl_Position = uVP*vec4(q, 1.);
}`;
const strip = HEAD + RESPONSE + `
const float OVER = 1.16; in vec2 vQ, vG; in vec3 vP; out vec4 o; uniform sampler2D tWords, tNoise; uniform vec4 uBand; uniform vec3 uEye, uInk; uniform float uSlide, uWordK, uTime, uWords;
void main(){
  float over = clamp((1. - vQ.y)/fwidth(vQ.y) + .5, 0., 1.), k = .17*pow(clamp((OVER - vQ.y)/(OVER - 1.), 0., 1.), 2.2); o = vec4(vec3(.42, .33, .33)*k, k); if (over <= 0.) return;
  vec2 w = vec2((vQ.x - .5)*uBand.x/uBand.y, vQ.y - .5), g = vG;
  float weave = texture(tNoise, w*vec2(1.3, 9.)).r - .5, thread = texture(tNoise, w*vec2(9., 2.2)).r - .5; vec3 n = normalize(vec3(-g*2.2 + vec2(thread*.035, weave*.05), 1.)), v = normalize(uEye - vP), L = normalize(vec3(-.52, .46, .72)), h = normalize(L + v);
  // satin: the light runs along the threads, so it lies in long soft bands on the shoulder of every fold and never sparkles
  float band = max(dot(normalize(n.xz), normalize(h.xz)), 0.), d = smoothstep(.20, .98, dot(n, L)), glow = .50*pow(band, 10.) + .50*pow(band, 60.);
  vec3 c = mix(vec3(.760, .535, .500), vec3(.925, .770, .722), d); c = mix(c, vec3(1., .950, .915), glow*.92*(.30 + .70*d)); c = mix(c, vec3(.93, .80, .76), pow(1. - max(dot(n, v), 0.), 2.)*.35);
  c *= 1. - .10*fade(.010, 0., abs(vQ.y - .945)) + .06*fade(.965, .985, vQ.y);                                                                            // a narrow hem, stitched
  float ink = texture(tWords, vec2(vQ.x*uWordK + uSlide + g.x*.0010, vQ.y + g.y*.008), -.5).r; ink = min(ink*uWords, 1.); c = mix(c, uInk*(.80 + .4*d)/max(uWords, 1.), ink); o = mix(o, vec4(shown(c).rgb, 1.), over);
}`;

// ------------------------------------------------------------------ after the lens
const pick = HEAD + `in vec2 vT; out vec4 o; uniform sampler2D tA; uniform vec2 uPx; void main(){ vec3 s = vec3(0.); for (int i = 0; i < 4; i++){ vec4 c = texture(tA, vT + uPx*vec2(i % 2 == 0 ? -1. : 1., i < 2 ? -1. : 1.)); s += c.rgb*c.rgb*c.a; } o = vec4(sqrt(s*.25), 1.); }`;
const down = HEAD + `in vec2 vT; out vec4 o; uniform sampler2D tA; uniform vec2 uPx; void main(){ vec3 s = texture(tA, vT).rgb*4.; for (int i = 0; i < 4; i++) s += texture(tA, vT + uPx*vec2(i % 2 == 0 ? -1. : 1., i < 2 ? -1. : 1.)).rgb; o = vec4(s/8., 1.); }`;
const up = HEAD + `in vec2 vT; out vec4 o; uniform sampler2D tA, tB; uniform vec2 uPx; uniform float uKeep; void main(){ vec3 s = vec3(0.); for (int i = 0; i < 4; i++){ vec2 d = vec2(i % 2 == 0 ? -1. : 1., i < 2 ? -1. : 1.); s += texture(tA, vT + uPx*d).rgb*2. + texture(tA, vT + uPx*2.*vec2(i == 0 ? 1. : i == 1 ? -1. : 0., i == 2 ? 1. : i == 3 ? -1. : 0.)).rgb; } o = vec4(max(texture(tB, vT).rgb, 0.)*uKeep + s/12.*(1. - uKeep), 1.); }`;
const final = HEAD + `
in vec2 vT; out vec4 o; uniform sampler2D tA, tB, tNoise; uniform vec2 uSize; uniform vec4 uDip; uniform float uBloom, uVig, uGrain, uSeed;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056, .00583715)))); }
void main(){
  vec3 c = texture(tA, vT).rgb; vec3 b = texture(tB, vT).rgb; b *= b; c = 1. - (1. - c)*(1. - clamp(b*uBloom, 0., 1.));
  vec2 q = (vT - .5)*vec2(min(uSize.x/uSize.y, 1.5), 1.); c *= 1. - uVig*smoothstep(.30, 1.05, length(q));
  c = mix(c, uDip.rgb, uDip.a);
  ivec2 g = ivec2(mod(gl_FragCoord.xy + floor(vec2(uSeed*197., uSeed*331.)), 256.)); float n = texelFetch(tNoise, g, 0).a - .5, l = dot(c, vec3(.3, .6, .1));
  c += n*uGrain*(.35 + .65*(1. - abs(l*2. - 1.))) + (ign(gl_FragCoord.xy + uSeed*5.) - .5)/255.; o = vec4(c, 1.);
}`;

// ------------------------------------------------------------------ one tile of chance, made once: fine, medium, broad, and pure noise
const noise = HEAD + LATTICE + `in vec2 vT; out vec4 o;
void main(){ vec2 p = vT; float w = fbm(p, vec2(4.), 3, .5); o = vec4(fbm(p, vec2(32.), 3, .75), (fbm(p + .03*w, vec2(12.), 5, .62) - .5)*1.35 + .5, (fbm(p + .10*w, vec2(4.), 5, .5) - .5)*1.7 + .5, h(gl_FragCoord.xy + 3.7)); }`;

export const SHADERS = {
  wall: [VS, surface()], floor: [VS, surface('STONE')], fore: [VS, surface('FORE')], steps: [VS, surface('FORE', 'STONE')], lamp: [VS, surface('LAMP')], picture: [VS, picture], object: [VS, things()], fine: [VS, things('FINE')],
  sky: [SKYVS, skyfs], water: [VS, water], script: [VS, script], sheen: [SHEENVS, sheen], flare: [FLAREVS, flare], strip: [STRIPVS, strip],
  pick: [FULL, pick], down: [FULL, down], up: [FULL, up], final: [FULL, final], noise: [FULL, noise], skin: [FULL, skin], lines: [FULL, lines],
};
