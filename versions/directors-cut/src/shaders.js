// Every surface of the set. Light comes from the bake (sky and bounces in tAmb, direct sun in tSun); what moves is added here.
const HEAD = '#version 300 es\nprecision highp float;precision highp int;\nfloat fade(float a, float b, float x){ x = clamp((x - a)/(b - a), 0., 1.); return x*x*(3. - 2.*x); }\n';      // smoothstep whose edges may run either way

// One response for the whole picture, like one film stock: soft shoulder, colours that pale a little in strong light and never go orange, blacks that keep some air.
// The curve is the published AgX one (the look the set was approved in), a touch firmer and richer.
const RESPONSE = `
uniform float uExp;
const vec3 SUN = vec3(-.65329, .51471, .55430);
const vec3 BLUSH = vec3(.9734, .5029, .4452), BALANCE = vec3(.965, 1.045, 1.25);
const mat3 INTO = mat3(0.54481, 0.14042, 0.08882, 0.37380, 0.75411, 0.17886, 0.08138, 0.10540, 0.73232), BACK = mat3(1.12710, -0.14133, -0.14133, -0.11061, 1.15782, -0.11061, -0.01649, -0.01649, 1.25194), WIDE = mat3(1.66050, -0.12460, -0.01820, -0.58760, 1.13290, -0.10060, -0.07280, -0.00830, 1.11870);
float lum(vec3 c){ return dot(c, vec3(.2126, .7152, .0722)); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056, .00583715)))); }
vec3 toLin(vec3 c){ return mix(c/12.92, pow((c + .055)/1.055, vec3(2.4)), step(.04045, c)); }
vec3 toScreen(vec3 c){ return mix(c*12.92, 1.055*pow(max(c, 1e-5), vec3(1./2.4)) - .055, step(.0031308, c)); }
vec3 tone(vec3 c){
  c = INTO*(max(c, 0.)*BALANCE + vec3(.0044, .0046, .0050)); vec3 x = clamp((log2(max(c, 1e-10)) + 12.47393)/16.5, 0., 1.), x2 = x*x, x4 = x2*x2;
  x = 15.5*x4*x2 - 40.14*x4*x + 31.96*x4 - 6.868*x2*x + .4298*x2 + .1191*x - .00232; x = (x - .5)*1.12 + .5; float l = lum(x); x = BACK*(l + (x - l)*mix(.92, 1.30, smoothstep(.12, .42, l)));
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

// ------------------------------------------------------------------ plaster, stone, letters
const surface = def => HEAD + def + RESPONSE + ARCH + `
in vec3 vP; centroid in vec3 vN, vC; centroid in vec2 vL; out vec4 o;
uniform sampler2D tAmb, tSun, tNoise; uniform vec3 uAmb, uSun, uEye; uniform float uScale, uClip, uLift, uDark, uFill;
#ifdef FORE
uniform float uSpill;
#endif
#ifdef LAMP
uniform sampler2D tLamp; uniform float uLamp, uLampScale;
#endif
` + (/FORE/.test(def) ? LEAVES : '') + `
void main(){
  if (vP.y < uClip) discard;
  vec3 n = normalize(vN), a = abs(n); bool flr = a.y > max(a.x, a.z), side = a.x > a.z;
  vec2 q = flr ? vP.xz : side ? vP.zy : vP.xy, s = flr ? SUN.xz : side ? SUN.zy : SUN.xy;
  // hand-finished plaster: broad clouds of tone, trowel marks, and a grain that only the raking sun brings out
  vec4 big = texture(tNoise, q*.061 + .21), mid = texture(tNoise, q*vec2(.31, .37) + .4);
  float g = texture(tNoise, q*1.35).g - texture(tNoise, q*1.35 + normalize(s)*.0052).g + .55*(texture(tNoise, q*3.7).r - texture(tNoise, q*3.7 + normalize(s)*.0044).r);
  float dark = 1. - smoothstep(.05, .12, vC.g), rosy = smoothstep(.2, .45, vC.r - vC.g), cool = fade(.115, .085, vC.r - vC.b)*(1. - dark); vec3 c = vC*mix(vec3(1.), vec3(1., .925, .99), rosy)*mix(vec3(1.), vec3(.93, .985, 1.10), cool)*(1. + (big.b - .5)*.085 + (mid.b - .5)*.055);
  c = mix(c, lum(c)*vec3(1.05, 1., .975), dark*.9);                                    // charcoal stays the brand's charcoal in warm sun and under a blue sky
  vec3 amb = texture(tAmb, vL).rgb; amb *= amb*uScale; float al = lum(amb), sun = texture(tSun, vL).r; amb = mix(vec3(al), amb, .66*smoothstep(-.02, .34, al))*(1. + dark*uDark);          // the eye takes most of the colour out of bounced light
  sun *= clamp(1. + g*.72, .6, 1.4); amb *= 1. + g*.16;
#ifdef FORE
  sun *= leaves(vP); amb = max(amb, vec3(.62, .47, .43)*uLift*(.72 + .28*n.y));              // a leaf that has swung open stands in the light of the court
#endif
  vec3 l = amb*uAmb + sun*uSun; l = mix(l, vec3(lum(l)), dark*.78); l += vec3(1.28, .95, .74)*max(uFill*fade(-13., -14.5, vP.z)*(1. - dark) - lum(l), 0.);
#ifdef FORE
  // the court behind the middle door throws its warm light out onto the steps
  if (uSpill > 0.) { vec3 d = vec3(.15, 1.75, -1.5) - vP; float r2 = dot(d, d); vec3 w = d/sqrt(r2); float k = clamp(vP.z/max(vP.z + 1.5, .01), 0., 1.); vec2 x = mix(vP.xy, vec2(.15, 1.75), k) - vec2(0., .45);
    l += vec3(1., .69, .50)*uSpill*max(dot(n, w), 0.)*step(-.6, vP.z)*fade(.55, -.45, arch(x, vec2(2.2, 4.3)))*7./(1. + r2); }
#endif
  c *= l;
#ifdef LAMP
  vec3 k = texture(tLamp, vL).rgb; k *= k*uLampScale*uLamp; k /= 1. + lum(k)*1.15; c += vC*mix(vec3(1.), BLUSH*1.25, .62)*k*1.75; float hz = 1. - exp(-max(distance(uEye, vP) - 14., 0.)*.028); c = mix(c, vec3(.30, .085, .078), hz);
#endif
  o = finish(c);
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
vec3 air(float y){ vec3 c = uSky[0].rgb; for (int i = 1; i < 5; i++) c = mix(c, uSky[i].rgb, smoothstep(uSky[i-1].w, uSky[i].w, y)); return c; }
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
// What stands around it is worked out, not painted: open sky, the pale floor in the sun, the dark line where they meet, and the wall behind.
const object = HEAD + RESPONSE + SKYLIB + `
in vec3 vP; centroid in vec3 vN, vC; centroid in vec2 vL; out vec4 o;
uniform sampler2D tAmb, tSun, tCol; uniform vec3 uAmb, uSun, uEye, uWall; uniform float uScale, uClip, uTime;
uniform vec4 uMat;      // metal, roughness, edge strength, kind: 0 plain, 1 pearl, 2 mirror, 3 glass, 4 soft, 5 shell
vec3 around(vec3 d, float r){
  float s = mix(.010, .50, r); vec3 up = air(clamp(d.y + s*.3, 0., 1.)), low = vec3(1.62, 1.20, .93)*mix(.24, 1., smoothstep(-1., -.10, d.y));
  vec3 c = mix(low, up, smoothstep(-s, s, d.y)); c *= 1. - .50*(1. - r*.7)*exp(-pow((d.y + .012)/(.030 + s*.9), 2.));
  // walls on both sides and open light between them: what turns a round shape into metal
  float side = atan(d.x, d.z), k = 1. - smoothstep(.55, .95, abs(d.y)), e = .05 + s*.8;
  float left = smoothstep(-2.05 - e, -2.05 + e, side)*(1. - smoothstep(-1.02 - e, -1.02 + e, side)), post = fade(.10 + e, 0., abs(side + .52)), right = smoothstep(.62 - e, .62 + e, side);
  c = mix(c, vec3(2.5, 1.95, 1.50), left*k*.85); c = mix(c, vec3(.045, .045, .050), post*k*.80*(1. - r*.5)); c = mix(c, c*.34, right*k);
  float w = smoothstep(.02, .22 + s, -d.z)*(1. - smoothstep(.50 - s*.4, .74 + s*.4, d.y)); c = mix(c, uWall*mix(.55, 1., smoothstep(-.6, .5, d.y)), w*.45);
  return c + vec3(1., .78, .56)*pow(max(dot(d, SUN), 0.), mix(60., 5., r))*mix(1.8, .5, r);
}
void main(){
  if (vP.y < uClip) discard;
  vec3 n = normalize(vN), v = normalize(uEye - vP); if (dot(n, v) < 0.) n = -n; float nv = max(dot(n, v), 1e-3), rough = uMat.y, kind = uMat.w;
  vec3 amb = texture(tAmb, vL).rgb; amb *= amb*uScale; float al = lum(amb), sun = texture(tSun, vL).r; amb = mix(vec3(al), amb, .75); vec3 li = amb*uAmb + sun*uSun, c = vC*toLin(texture(tCol, vL).rgb);
  float nl = dot(n, SUN), lit = smoothstep(.02, .30, sun/max(nl, .10))*step(0., nl), open = clamp(al*1.35 + .08, 0., 1.); nl = max(nl, 0.);
  vec3 r = reflect(-v, n), h = normalize(v + SUN); float nh = max(dot(n, h), 0.);
  float a = max(rough*rough, .0045), d = nh*nh*(a*a - 1.) + 1., spec = a*a/(3.14159*d*d)*.25/max(nl*(1. - a) + a, .1)*nl*lit;
  vec3 f0 = mix(vec3(uMat.z), c, uMat.x), F = f0 + (max(vec3(1. - rough), f0) - f0)*pow(1. - nv, 5.)*(1. - .5*step(uMat.x, .5)), e = around(r, rough)*mix(open, 1., .25)*mix(vec3(1.), pow(max(c, vec3(.02))/max(max(c.r, c.g), max(c.b, .02)), vec3(1.7*(1. - open))), uMat.x), dif = c*(1. - uMat.x)*li;
  if (kind > .5 && kind < 1.5) {                                                       // pearl: light from under the skin, rose to green towards the edge
    float w = pow(1. - nv, 1.5); vec3 lustre = .5 + .5*cos(6.2831853*(vec3(.02, .36, .64) + w*.90 + n.y*.14));
    dif = c*vec3(1.03, 1., .94)*(li*.90 + lum(li)*.06)*(.76 + .24*nv) + (lustre*vec3(1.05, 1., .84) - .34)*lum(li)*.20*smoothstep(.05, .75, w)*(1. - .5*w); F = vec3(.080) + .50*pow(1. - nv, 3.); spec = (smoothstep(.962, .990, nh)*11. + pow(nh, 20.)*2.2)*lit; e = mix(e, around(n, .9), .12);
  } else if (kind > 1.5 && kind < 2.5) { vec2 q = vP.xy*vec2(.10, .34) + vec2(uDrift*.0016, .1); float w = smoothstep(.50, .92, texture(tNoise, q).b*.7 + texture(tNoise, q*2.7 + .3).b*.36); e = mix(air(clamp(.30 + (vP.y - 1.3)*.48, .05, .9)), uSky[1].rgb*1.15, w*.5); F = vec3(.93, .95, .96)*(.86 + .14*smoothstep(0., .5, open)); dif = vec3(.004); spec = 0.; }
  else if (kind > 2.5 && kind < 3.5) { float w = 1. - nv; vec3 coat = .5 + .5*cos(6.2831853*(vec3(.78, .52, .10) + w*1.1)); dif = c*li*.5; F = vec3(.045) + coat*.13*smoothstep(.02, .55, w) + .9*pow(w, 4.5); }
  else if (kind > 3.5 && kind < 4.5) { float w = pow(1. - nv, 2.); dif = c*(li + lum(li)*w*.55); F *= .25; }
  else if (kind > 4.5) { float warm = pow(max(dot(-v, SUN)*.5 + .5, 0.), 2.); dif = c*(li*1.05 + uSun*lit*.0 + uSun*.16*warm + amb*.25); }                                   // acetate lets some light through
  o = finish(dif + e*F + min(spec, 26.)*F*uSun*1.15);
}`;

// ------------------------------------------------------------------ sky
const SKYVS = HEAD + `out vec2 vR; uniform vec4 uRay; void main(){ vec2 p = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.); vR = p*uRay.xy + uRay.zw; gl_Position = vec4(p, 1., 1.); }`;
const skyfs = HEAD + RESPONSE + SKYLIB + `in vec2 vR; out vec4 o; void main(){ o = finish(sky(normalize(vec3(vR, -1.)))); o.a = 0.; }`;

// ------------------------------------------------------------------ water
const water = HEAD + RESPONSE + SKYLIB + `
in vec3 vP; out vec4 o; uniform sampler2D tMirror; uniform vec3 uEye, uDeep, uGlowC; uniform vec2 uRes; uniform float uTime, uWave;
void main(){
  vec3 e = uEye - vP; float d = length(e); vec3 v = e/d; vec2 w = vP.xz;
  vec2 a = texture(tNoise, w*vec2(.052, .083) + uTime*vec2(.0031, .0046)).gb - .5, b = texture(tNoise, w.yx*vec2(.13, .19) - uTime*vec2(.0062, .0041) + .37).bg - .5, c = texture(tNoise, w*.53 + uTime*vec2(.013, -.009)).gb - .5;
  vec2 n = (a*1.15 + b*.62 + c*.16)*uWave;
  float near = fade(26., 4., d); vec2 u = gl_FragCoord.xy/uRes;
  vec2 off = vec2(n.x*.030, n.y*.075)*(.35 + .65*near);
  // nine looks into the mirror, spread upwards and downwards as real ripples do
  vec4 r = vec4(0.); float jig = ign(gl_FragCoord.xy) - .5, sp = (.0036 + .0050*(1. - near))*uWave, sum = 0.; for (int i = 0; i < 9; i++) { float k = (float(i) - 4. + jig*.9)*.5, q = exp(-k*k*.42); vec4 m = textureLod(tMirror, clamp(u + off*(1. + k*.22) + vec2(0., k*sp), .002, .998), .30 + abs(k)*.45); r += vec4(m.rgb*m.rgb, m.a)*q; sum += q; } r /= sum;
  float nv = clamp(v.y + n.y*.35, .0, 1.), F = clamp(.13 + .87*pow(1. - nv, 2.9), 0., .94); vec3 body = finish(uDeep*(1. + (a.x + b.y)*.30)).rgb;
  o = vec4(sqrt(mix(body*body, r.rgb*vec3(.965, .98, 1.), F)) + grain(), r.a*F);
}`;

// ------------------------------------------------------------------ the script, a line of light that is written
const script = HEAD + RESPONSE + `
in vec3 vP; centroid in vec3 vN; centroid in vec2 vU; out vec4 o; uniform vec3 uEye; uniform float uWrite, uPower, uClip, uTime;
void main(){
  if (vP.y < uClip) discard; vec3 n = normalize(vN); float f = pow(max(dot(n, normalize(uEye - vP)), 0.), 1.4), on = smoothstep(0., .02, uWrite - vU.x), tip = exp(-pow((uWrite - vU.x)*60., 2.))*step(.001, uWrite)*step(uWrite, 1.01);
  vec3 cold = BLUSH*.030*(.4 + .6*f), hot = mix(vec3(1.7, .27, .19), vec3(2.7, .84, .60), f);
  o = finish(cold + hot*on*uPower + vec3(3., 1.9, 1.4)*tip*1.6*uPower); o.a = max(o.a, on*.50*uPower + tip*.8);
}`;

// ------------------------------------------------------------------ light that hangs in the air or lies on the floor: all of it added
const GLOWVS = HEAD + `
layout(location=0) in vec2 aQ; uniform mat4 uVP; uniform vec3 uO, uX, uY; out vec2 vQ; out vec3 vP; void main(){ vQ = aQ; vP = uO + uX*aQ.x + uY*aQ.y; gl_Position = uVP*vec4(vP, 1.); }`;
const glow = HEAD + RESPONSE + `
in vec2 vQ; in vec3 vP; out vec4 o; uniform sampler2D tPic, tFilm, tNoise; uniform vec4 uCrop, uTone; uniform float uMix, uKind, uClip;
vec3 look(vec2 t, float l){ vec2 e = uCrop.zw*.06; t = clamp(uCrop.xy + t*uCrop.zw, uCrop.xy + e, uCrop.xy + uCrop.zw - e); vec3 c = textureLod(tPic, t, l).rgb; if (uMix > 0.) c = mix(c, textureLod(tFilm, t, l).rgb, uMix); return toLin(c); }
void main(){
  if (vP.y < uClip) discard; vec3 c; float k;
  if (uKind < .5) {                                                                   // a picture's light on the polished floor in front of it: vQ.y grows away from the wall
    float y = vQ.y*.5 + .5, x = vQ.x, s = .10 + y*.42; float g = texture(tNoise, vP.xz*.9).g - .5; vec2 t = vec2(.5 + x*.5/(1. + y*.35), 1. - y*.62);
    c = look(t + g*.03, 3.2 + y*2.6)*.72 + look(vec2(.5, .55), 7.)*.5; k = fade(1. + s*.4, 1. - s*2.1, abs(x)*1.12)*pow(1. - y, 1.7)*smoothstep(0., .015, y)*(1. + g*.35);
  } else if (uKind < 1.5) {                                                           // the breath of light a picture leaves on its own wall
    vec2 q = abs(vQ)*1.55 - 1.; float d = length(max(q, 0.)); k = exp(-d*d*13.)*.55 + exp(-d*4.6)*.25; c = look(vec2(.5) + clamp(vQ*.7, -.5, .5)*vec2(1., -1.), 6.);
  } else { float d = length(vQ); k = exp(-d*d*210.) + .13*exp(-d*d*22.) + .10*exp(-d*5.) + .42*exp(-abs(vQ.y)*95.)*exp(-abs(vQ.x)*4.6) + .22*exp(-abs(vQ.x)*95.)*exp(-abs(vQ.y)*8.); c = vec3(1.); k *= 1. - smoothstep(.82, 1., d); }
  o = vec4(toScreen(c*uTone.rgb*k*uTone.a) + grain(), 0.);
}`;

// ------------------------------------------------------------------ the satin strip across the foot of the first picture
// Height of the cloth at a place (all lengths in strip heights). Folds of uneven width lean into one another and travel slowly along the banner.
const FOLDS = `
float ridge(float a){ float s = .5 + .5*sin(a); return s*s*(3. - 2.*s); }
float cloth(vec2 p, float t){
  float a = p.x*1.35 + p.y*.62 + 1.25*sin(p.x*.36 + t*.09) + .34*sin(p.y*1.9 + p.x*.8 - t*.16);
  float b = p.x*3.10 - p.y*1.05 + 1.70*sin(p.x*.52 - t*.12 + 1.7) + .42*sin(p.y*2.4 + p.x*1.1 + t*.15);
  float c = p.x*7.2 + p.y*2.1 + 1.60*sin(p.x*.83 + t*.10 + .6) + .50*sin(p.y*3.1 - p.x*1.7);
  return .34*ridge(a - t*.30) + .185*ridge(b - t*.44)*(.45 + .55*ridge(a*.7 + 1.)) + .052*ridge(c - t*.58)*(.25 + .75*ridge(a*1.7 + 2.));
}`;
const STRIPVS = HEAD + FOLDS + `
layout(location=0) in vec2 aQ; uniform mat4 uVP; uniform vec4 uBand; uniform vec3 uAt; uniform float uTime, uDrop; out vec2 vQ; out vec3 vP;
void main(){
  float U = uBand.y, x = (aQ.x - .5)*uBand.x/U, y = aQ.y - .5, z = (cloth(vec2(x, y), uTime) - .24)*.26;
  float hem = .012*sin(x*.62 + uTime*.23) + .006*sin(x*1.9 - uTime*.41); vec3 q = uAt + U*vec3(x, y + hem - uDrop, z);
  vQ = aQ; vP = q; gl_Position = uVP*vec4(q, 1.);
}`;
const strip = HEAD + RESPONSE + FOLDS + `
in vec2 vQ; in vec3 vP; out vec4 o; uniform sampler2D tWords, tNoise; uniform vec4 uBand; uniform vec3 uEye, uInk; uniform float uSlide, uWordK, uTime, uWords;
void main(){
  vec2 w = vec2((vQ.x - .5)*uBand.x/uBand.y, vQ.y - .5); const float e = .012; float h0 = cloth(w, uTime), hx = cloth(w + vec2(e, 0.), uTime), hy = cloth(w + vec2(0., e), uTime);
  vec2 g = vec2(hx - h0, hy - h0)/e; float weave = texture(tNoise, w*vec2(1.3, 9.)).r - .5, thread = texture(tNoise, w*vec2(9., 2.2)).r - .5;
  vec3 n = normalize(vec3(-g*1.45 + vec2(thread*.05, weave*.07), 1.)), v = normalize(uEye - vP), L = normalize(vec3(-.52, .46, .72)), h = normalize(L + v);
  // satin: the light runs along the threads, so highlights are long, narrow and bright where a fold turns
  float nl = dot(n, L), band = max(dot(normalize(n.xz), normalize(h.xz)), 0.), silk = pow(band, 120.), soft = pow(band, 14.), turn = pow(1. - max(dot(n, v), 0.), 1.5);
  float d = smoothstep(.10, 1., nl); vec3 c = mix(vec3(.650, .215, .185), vec3(1., .545, .480), d); c = mix(c, BLUSH, .42);      // coral in the depth of a fold, the brand's blush in the light
  c += vec3(1., .84, .78)*(silk*.26 + soft*.075 + turn*.10);
  float rim = smoothstep(0., .020, vQ.y)*fade(1., .980, vQ.y), seam = fade(.004, 0., abs(vQ.y - .955)) ; c = min(c*(.99 + .12*rim)*(1. - seam*.10), vec3(1.));
  float ink = texture(tWords, vec2(vQ.x*uWordK + uSlide + g.x*.0010, vQ.y + g.y*.010)).r*uWords; c = mix(c, uInk*(.75 + .5*d) + silk*.05, ink);
  o = shown(c); o.a = 0.;
}`;

// ------------------------------------------------------------------ after the lens
const FULL = HEAD + `out vec2 vT; void main(){ vec2 p = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.); vT = p*.5 + .5; gl_Position = vec4(p, 0., 1.); }`;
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
const noise = HEAD + `in vec2 vT; out vec4 o;
float h(vec2 p){ vec3 a = fract(vec3(p.xyx)*.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y)*a.z); }
float v(vec2 p, float n){ vec2 i = floor(p), f = fract(p); f = f*f*f*(f*(f*6. - 15.) + 10.); return mix(mix(h(mod(i, n)), h(mod(i + vec2(1, 0), n)), f.x), mix(h(mod(i + vec2(0, 1), n)), h(mod(i + 1., n)), f.x), f.y); }
float fbm(vec2 p, float n, int k, float g){ float s = 0., a = 1., t = 0.; for (int i = 0; i < k; i++){ s += a*v(p*n + float(i)*17., n); t += a; a *= g; n *= 2.; } return s/t; }
void main(){ vec2 p = vT; float w = fbm(p, 4., 3, .5); o = vec4(fbm(p, 32., 3, .75), (fbm(p + .03*w, 12., 5, .62) - .5)*1.35 + .5, (fbm(p + .10*w, 4., 5, .5) - .5)*1.7 + .5, h(gl_FragCoord.xy + 3.7)); }`;

export const SHADERS = {
  wall: [VS, surface('')], fore: [VS, surface('#define FORE\n')], lamp: [VS, surface('#define LAMP\n')], picture: [VS, picture], object: [VS, object],
  sky: [SKYVS, skyfs], water: [VS, water], script: [VS, script], glow: [GLOWVS, glow], strip: [STRIPVS, strip],
  pick: [FULL, pick], down: [FULL, down], up: [FULL, up], final: [FULL, final], noise: [FULL, noise],
};
