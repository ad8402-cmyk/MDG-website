/* First Light: the sky, the river and the trees, painted live in WebGL2.
   Two passes. The soft things (sky, sun, cloud, far ranges) are painted at half size; the second pass adds water, trees,
   grasses, stars and film grain at full size. The colours all come from palette.js. */
import { hour, wall as wallAt, clamp, smooth } from "./palette.js";

const VERT = `#version 300 es
in vec2 p; void main(){ gl_Position=vec4(p,0.,1.); }`;
const COMMON = `#version 300 es
precision highp float; precision highp sampler2D;
uniform vec2 uSize; uniform float uHz, uTime; uniform sampler2D uNoise, uGrad;
uniform vec2 uSun; uniform vec3 uSunCol, uHaze; uniform float uGlow, uMist, uDay;
#define sat(x) clamp(x,0.,1.)
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.); return textureLod(uNoise,(i+f+.5)/256.,0.).r; }
float fbm(vec2 p){ float a=.5, s=0.; mat2 m=mat2(1.6,1.2,-1.2,1.6); for(int i=0;i<5;i++){ s+=a*vn(p); p=m*p+17.3; a*=.5; } return s; }
float fbm3(vec2 p){ float a=.5, s=0.; mat2 m=mat2(1.6,1.2,-1.2,1.6); for(int i=0;i<3;i++){ s+=a*vn(p); p=m*p+17.3; a*=.5; } return s; }
vec3 grad(float e){ return textureLod(uGrad,vec2(sqrt(sat((e+.02)/1.92)),.5),0.).rgb; }
`;
const SKY = COMMON + `
uniform vec3 uLit, uDark; uniform float uClouds, uVeil, uPx; out vec4 o;
float ridge(float x,float s,float seed){ return fbm(vec2(x*s+seed,seed*3.1)); }
void main(){
  vec2 p=vec2(gl_FragCoord.x,uSize.y*uPx-gl_FragCoord.y)/uPx; float H=uSize.y;
  float e=(uHz-p.y)/H; vec2 q=vec2((p.x-uSize.x*.5)/H, e);
  vec2 sd=(p-uSun)/H; float r=length(sd);
  vec3 c=grad(max(e-.045,0.));
  // the side of the sky away from the sun is a little cooler and deeper
  float away=sat(abs(sd.x)*.55); c*=mix(vec3(1.),vec3(.86,.89,.97),away*uGlow*.8);
  // light gathered around the sun: wide and flat near the horizon, round and tight close in
  float low=exp(-max(e,0.)*3.6);
  c+=uSunCol*uGlow*(.34*exp(-abs(sd.x)*1.9)*low*exp(-abs(sd.y)*1.6)+.22*exp(-r*2.8)+.20*exp(-r*7.));
  // cloud, seen in perspective, thinning high up
  float k=1./(max(e,0.)+.16); vec2 cp=vec2(q.x*k*.8,k*1.35)+vec2(uTime*.0045,0.);
  vec2 w=vec2(fbm3(cp*.8+3.7),fbm3(cp*.8+vec2(9.1,uTime*.004)));
  vec2 cq=cp*vec2(.62,1.)+w*1.5; float d=fbm(cq), d2=fbm(cq+vec2(clamp(-sd.x*3.,-1.,1.)*.10,.16));
  float cover=smoothstep(.47,.86,d+.05*low)*uClouds*smoothstep(-.01,.05,e)*mix(1.,.42,smoothstep(.5,1.2,e));
  float lit=sat(.5+(d-d2)*3.2+.35*exp(-r*2.2));
  vec3 cl=mix(uDark,uLit,lit); cl+=uSunCol*uGlow*.35*exp(-r*3.)*(1.-cover*.6);
  c=mix(c,cl,cover*.82);
  // sheer cloth moving across the high sky
  if(uVeil>.001){ vec2 v=q*vec2(1.,.62)+vec2(0.,uTime*.012); float a=fbm3(v*1.3+vec2(uTime*.02,0.)); float f=v.x*2.2+v.y*3.1+a*4.6;
    float fold=pow(sat(.5+.5*sin(f*3.1)),3.)*.55+pow(sat(.5+.5*sin(f*5.3+a*7.)),6.)*.45; float body=smoothstep(.22,.55,fbm3(v*.9+5.)+.12);
    c=mix(c,vec3(1.),uVeil*body*(.12+.75*fold)); c-=uVeil*body*.20*pow(sat(.5-.5*sin(f*3.1)),2.)*vec3(.55,.42,.3); }
  // the sun itself, behind the cloud
  float R=.021; float disc=smoothstep(R*1.12,R*.86,r); float open=1.-cover*.55;
  c+=uSunCol*disc*open*3.2*uGlow + uSunCol*uGlow*open*(.0016/(r*r+.0016))*.5;
  // three soft ranges, each closer one deeper in colour
  vec3 deep=mix(grad(.6)*.55,uHaze*vec3(.42,.42,.56),.5);
  for(int i=0;i<3;i++){ float fi=float(i); float hgt=(.135-.034*fi)*(.22+1.25*ridge(q.x+fi*7.,1.15+fi*.7,3.+fi*5.7))-.012*fi+.004*ridge(q.x,14.,fi);
    float m=smoothstep(-.0018,.0018,hgt-e); vec3 rc=mix(mix(uHaze,grad(.3),.45),deep,.42+.24*fi); rc=mix(rc,uHaze,.50*exp(-max(e,0.)*30.)*(1.-.25*fi)); rc+=uSunCol*uGlow*.16*exp(-r*4.5);
    c=mix(c,rc,m); }
  // river mist
  float mi=fbm3(vec2(q.x*2.4-uTime*.012,e*13.+uTime*.006)); c=mix(c,uHaze*1.02+uSunCol*uGlow*.06,uMist*.75*exp(-max(e,0.)*24.)*smoothstep(.2,.7,mi+.12));
  o=vec4(max(c,0.),1.);
}`;
const MAIN = COMMON + `
uniform sampler2D uSky, uGum, uGumB, uJac, uJacB, uBank, uBankB, uGrass, uGrassB, uPrint;
uniform vec4 uGumR, uJacR, uGrassR, uPrintR; uniform vec3 uEarth; uniform vec3 uBasis, uAmb, uWallCol, uShadeCol, uDeep; uniform vec4 uWall; uniform float uPx, uStars, uLand, uGrain, uPrintOn, uWind, uCrop;
out vec4 o;
float h21(vec2 p){ vec3 a=fract(vec3(p.xyx)*.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
vec4 lightUp(sampler2D A,sampler2D B,vec2 uv,vec3 leaf,vec3 bloom,vec3 bark,float bias){
  vec4 t=texture(A,uv,bias); if(t.a<.004) return vec4(0.); vec3 g=texture(B,uv,bias).rgb; vec3 l=t.rgb/t.a; l*=l;
  vec3 alb=mix(mix(leaf,bark,sat(g.b*1.2)),bloom,sat(g.g*1.3));
  return vec4(alb*(uSunCol*dot(l,uBasis)+uAmb*g.r*g.r)*t.a,t.a); }
const vec3 LEAF=vec3(.20,.27,.13), BLOOM=vec3(.50,.30,.78), BARK=vec3(.62,.52,.44), STRAW=vec3(.72,.55,.34);
vec4 bank(vec2 p,float bias){ float h=.165*uSize.y; vec2 uv=vec2((p.x-uSize.x*.5)/(h*8.)+.37,(p.y-(uHz+.014*uSize.y-h))/h);
  if(uv.y<0.||uv.y>1.) return vec4(0.); return lightUp(uBank,uBankB,uv,LEAF,BLOOM,BARK,bias); }
vec4 piece(sampler2D A,sampler2D B,vec4 R,vec2 p,vec3 bloom,vec3 bark,float amp){
  vec2 uv=(p-R.xy)/R.zw; if(uv.x<-.05||uv.x>1.05||uv.y<-.02||uv.y>1.02) return vec4(0.);
  float up=1.-uv.y; float gust=vn(vec2(uTime*.23+R.x*.01,p.x/uSize.y*1.2))-.5; float fl=vn(p/uSize.y*9.+vec2(uTime*.55,uTime*.4))-.5;
  uv.x+=amp*up*up*(.020*gust+.006*sin(uTime*.8+uv.y*4.)) + amp*.006*fl*smoothstep(.15,.6,up); uv.y+=amp*.004*fl*up;
  if(uv.x<.002||uv.x>.998||uv.y<.002) return vec4(0.); uv.y=min(uv.y,.94); return lightUp(A,B,uv,LEAF,bloom,bark,-.35); }
vec3 stars(vec2 p){ vec3 s=vec3(0.); for(int i=0;i<2;i++){ float g=i==0?46.:23.; vec2 q=p/g+float(i)*31.7, id=floor(q), f=fract(q)-.5; float h=h21(id); if(h>.62){ vec2 j=(vec2(h21(id+7.),h21(id+13.))-.5)*.8; float m=pow(h21(id+3.),7.)*1.1+.10; float tw=.75+.25*sin(uTime*(1.+2.*h)+h*40.); float d=length((f-j)*g);
    s+=mix(vec3(1.,.86,.72),vec3(.78,.87,1.),h21(id+5.))*m*tw*exp(-d*d*1.5); } } return s; }
void main(){
  vec2 fc=gl_FragCoord.xy; vec2 p=vec2(fc.x,uSize.y*uPx-fc.y)/uPx; vec2 S=uSize; float H=S.y; vec2 suv=vec2(p.x/S.x,1.-p.y/H); vec3 c;
  float e=(uHz-p.y)/H;
  if(e>=-.0005){ c=texture(uSky,suv).rgb; if(uStars>.01) c+=stars(p)*uStars*smoothstep(.06,.5,e)*(.35+1.5*smoothstep(.35,.75,fbm3(vec2(p.x+p.y*.6,p.y-p.x*.5)/H*1.7+8.))); 
    if(uLand>.001){ vec4 b=bank(p,0.)*uLand; vec3 bc=mix(b.rgb,uHaze*b.a,.66+.2*uMist*exp(-e*22.)); c=c*(1.-b.a)+bc; } }
  else { // the river
    float d=-e, z=1./(d+.022); float nx=(p.x-S.x*.5)/H;
    vec2 wp=vec2(nx*z*2.1,z*5.2); float t=uTime*.35;
    float w1=vn(wp*vec2(.7,1.)+vec2(t*.5,t))-.5, w2=vn(wp*vec2(2.1,2.4)+vec2(-t*.7,t*1.7))-.5, w3=vn(wp*vec2(6.,6.2)+vec2(t*1.3,t*2.6))-.5;
    float calm=smoothstep(.30,.62,vn(vec2(nx*1.1+uTime*.01,z*.33)+4.)); float amp=mix(.35,1.,calm);
    float ry=(w1*.6+w2*.45+w3*.3)*amp, rx=(w2*.5-w1*.3+w3*.35)*amp;
    float my=d*(.92+.5*ry)+.006*ry; vec2 rp=vec2(p.x+rx*H*.055*(d*2.+.12), uHz-abs(my)*H);
    c=textureLod(uSky,vec2(rp.x/S.x,1.-rp.y/H),0.).rgb;
    vec4 b=bank(rp,1.2); c=c*(1.-b.a)+mix(b.rgb,uHaze*b.a,.60);
    float fres=mix(.90,.46,smoothstep(.0,.36,d)); c=mix(uDeep,c,fres); c*=1.+.22*ry;
    // the sun's path on the water
    float dx=(p.x-uSun.x)/H; float wid=.016+.30*d; float path=exp(-dx*dx/(wid*wid)); float sp=pow(sat(.5+w2*.9+w3*1.25+w1*.35),6.)*3.4;
    float up=smoothstep(-.03,.02,(uHz-uSun.y)/H)*exp(-max((uHz-uSun.y)/H-.1,0.)*1.7);
    c+=uSunCol*uGlow*up*path*(.20+1.7*sp)*mix(1.,.55,sat(d*3.));
    // the print standing in the shallows, given back by the water
    if(uPrintOn>.001){ float yb=uPrintR.y+uPrintR.w; float dd=(p.y-yb)/H; if(dd>-.004){ float wob=(rx*.5+w3*.5)*H*(.006+.10*max(dd,0.)); vec2 uv=vec2((p.x-uPrintR.x+wob)/uPrintR.z,1.-(max(dd,0.)*H*1.02+ry*H*.05*dd)/uPrintR.w);
        float side=smoothstep(0.,.012,uv.x)*smoothstep(0.,.012,1.-uv.x)*step(0.,uv.y); vec3 im=textureLod(uPrint,vec2(clamp(uv.x,0.,1.),uv.y),1.+3.*dd).rgb; im*=im; 
        c=mix(c,im*mix(vec3(1.),uAmb*1.1+uSunCol*.35*uDay,.45)*.86,side*uPrintOn*mix(.78,.0,smoothstep(0.,.25,dd))); c*=1.-.45*exp(-abs(dd)*260.)*side*uPrintOn; } }
    c=mix(c,uHaze,(.55*uMist+.12)*exp(-d*34.));
  }
  if(uWall.x>.001){ // pale plaster with the trees' shadows on it
    float gr=fbm(p/H*5.)*.5+vn(p/1.7)*.12+vn(vec2(p.x/90.,p.y/2.2))*.10; vec3 wl=uWallCol*(.955+.10*gr); wl*=1.+.05*(1.-p.y/H);
    vec2 sw=vec2(vn(vec2(uTime*.22,1.5))-.5,vn(vec2(uTime*.19,7.5))-.5)*.010;
    vec2 a=(p-vec2(S.x,0.))/H; vec2 u1=vec2(a.x*.62+1.02+uWall.z*a.y,a.y*.5+.02)+sw+(vn(p/H*7.+uTime*.3)-.5)*.004; float sh=texture(uJac,u1,uWall.y).a*step(0.,u1.y);
    vec2 l=p/H; vec2 u2=vec2(l.x*.50+.42+uWall.z*l.y,(1.-l.y)*-.46+.60)+sw*1.4; sh=max(sh,texture(uGum,u2,uWall.y+.6).a*uCrop);
    wl*=mix(vec3(1.),uShadeCol,sh*uWall.w); c=mix(c,wl,uWall.x); }
  if(uLand>.001){ vec3 bare=c;
    vec4 j=piece(uJac,uJacB,uJacR,p,BLOOM,BARK*.7,uWind); j.rgb=mix(j.rgb,mix(uHaze,vec3(.42,.36,.56),.5)*j.a,.72); c=c*(1.-j.a)+j.rgb;
    vec4 g=piece(uGum,uGumB,uGumR,p,BLOOM,BARK,uWind); g.rgb=mix(g.rgb,mix(uHaze,vec3(.42,.38,.54),.55)*g.a,.74); c=c*(1.-g.a)+g.rgb;
    vec4 r=piece(uGrass,uGrassB,uGrassR,p,STRAW,STRAW,uWind*1.6); r.rgb=mix(r.rgb,mix(uHaze,vec3(.50,.42,.56),.5)*r.a,.74); float gy=(p.y-uGrassR.y)/uGrassR.w; r.rgb=mix(r.rgb,uEarth*r.a,smoothstep(.62,.93,gy)); c=c*(1.-r.a)+r.rgb; if(gy>.93) c=uEarth; c=mix(bare,c,uLand);
  }
  // print it like film: soft shoulder, a breath of vignette, grain, and dither so no gradient ever bands
  vec2 vq=(p/S-.5); c*=1.-.16*dot(vq,vq)*(1.-uWall.x*.6);
  c=mix(c,.82+.18*(1.-exp(-(c-.82)/.18)),step(.82,c));
  c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c));
  float n1=h21(fc+fract(uGrain)*311.), n2=h21(fc*1.7+71.+fract(uGrain*1.7)*173.); float n=n1+n2-1.;
  c+=n*(.0045+.016*uCrop*sat(1.-abs(dot(c,vec3(.333))-.45)*1.7));
  o=vec4(c,1.);
}`;
const LAMP_V = `#version 300 es
in vec2 p; in vec4 a; uniform vec2 uSize; uniform float uPx; out vec2 v; out float k; flat out float m;
void main(){ v=p; k=a.w; m=step(0.,-a.z); float s=abs(a.z); vec2 q=a.xy+p*vec2(s,m>.5?s*3.4:s); gl_Position=vec4(q.x/uSize.x*2.-1.,1.-q.y/uSize.y*2.,0.,1.); }`;
const LAMP_F = `#version 300 es
precision highp float; in vec2 v; in float k; flat in float m; out vec4 o;
void main(){ float r=length(v); float g=exp(-r*r*5.)*.34; if(m<.5){ g+=.055/(r*r*9.+.05)*smoothstep(1.,.3,r); g+=smoothstep(.10,.05,r)*1.4; } else g*=.9*smoothstep(1.,.4,abs(v.y)); vec3 c=mix(vec3(1.,.56,.22),vec3(1.,.86,.62),smoothstep(.35,0.,r)); o=vec4(c*g*k,0.); }`;
const WIRE_V = `#version 300 es
in vec2 p; uniform vec2 uSize; void main(){ gl_Position=vec4(p.x/uSize.x*2.-1.,1.-p.y/uSize.y*2.,0.,1.); }`;
const WIRE_F = `#version 300 es
precision mediump float; uniform float uK; out vec4 o; void main(){ o=vec4(.66,.55,.56,1.)*uK*.9; }`;

export const HORIZON = .665;

export class Light {
  constructor(canvas, { land = true, small = false } = {}) {
    const gl = canvas.getContext("webgl2", { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: "high-performance", preserveDrawingBuffer: !!window.__keep });
    if (!gl) throw new Error("no webgl2");
    this.gl = gl; this.canvas = canvas; this.small = small; this.land = land; this.time = 40; this.scale = 1; this.ready = false; this.grow = 1; this.key = "";
    const fl = gl.getExtension("EXT_color_buffer_float") || gl.getExtension("EXT_color_buffer_half_float");
    this.hdr = !!fl; gl.getExtension("OES_texture_float_linear"); this.aniso = gl.getExtension("EXT_texture_filter_anisotropic");
    this.sky = this.program(VERT, SKY); this.main = this.program(VERT, MAIN);
    this.lamp = this.program(LAMP_V, LAMP_F); this.wire = this.program(WIRE_V, WIRE_F);
    this.quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    this.square = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.square); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    this.inst = gl.createBuffer(); this.line = gl.createBuffer();
    // noise, the same every visit
    let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, px = new Uint8Array(256 * 256 * 4); for (let i = 0; i < px.length; i++) px[i] = rnd() * 256;
    this.noise = this.texture(gl.LINEAR, gl.REPEAT); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 256, 256, 0, gl.RGBA, gl.UNSIGNED_BYTE, px);
    this.gradData = new Float32Array(512 * 4); this.half = new Uint16Array(512 * 4);
    this.grad = this.texture(gl.LINEAR, gl.CLAMP_TO_EDGE);
    this.skyTex = this.texture(gl.LINEAR, gl.CLAMP_TO_EDGE); this.fbo = gl.createFramebuffer();
    this.blank = this.texture(gl.NEAREST, gl.CLAMP_TO_EDGE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
    this.tex = {}; this.prints = new Map();
  }
  program(v, f) {
    const gl = this.gl, mk = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
    const p = gl.createProgram(), a = mk(gl.VERTEX_SHADER, v), b = mk(gl.FRAGMENT_SHADER, f); gl.attachShader(p, a); gl.attachShader(p, b); gl.bindAttribLocation(p, 0, "p"); gl.bindAttribLocation(p, 1, "a"); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error("shader: " + (gl.getShaderInfoLog(b) || gl.getShaderInfoLog(a) || gl.getProgramInfoLog(p)));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const k = gl.getActiveUniform(p, i).name; u[k] = gl.getUniformLocation(p, k); }
    return { p, u };
  }
  texture(filter, wrap) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter === gl.LINEAR_MIPMAP_LINEAR ? gl.LINEAR : filter); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap); return t; }
  async picture(url, wrap) {
    const gl = this.gl, r = await fetch(url); if (!r.ok) throw new Error(url);
    const bmp = await createImageBitmap(await r.blob(), { premultiplyAlpha: "premultiply", colorSpaceConversion: "none" });
    const t = this.texture(gl.LINEAR_MIPMAP_LINEAR, wrap || gl.CLAMP_TO_EDGE); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, bmp); gl.generateMipmap(gl.TEXTURE_2D); bmp.close(); return t;
  }
  async load(base) {
    const s = this.small ? "-s" : "", R = this.gl.MIRRORED_REPEAT, names = this.land ? ["gum", "jacaranda", "bank", "grass"] : ["gum", "jacaranda"];
    await Promise.all(names.flatMap(n => [["", s + ".webp"], ["B", "-b.webp"]].map(async ([k, e]) => { this.tex[n + k] = await this.picture(base + n + e, n === "bank" ? R : 0); })));
    this.ready = true;
  }
  async print(url) { if (!this.prints.has(url)) { this.prints.set(url, null); try { this.prints.set(url, await this.picture(url)); } catch (e) { } } }
  resize(w, h, ratio) {
    const gl = this.gl; this.w = w; this.h = h; this.px = ratio * this.scale; const W = Math.round(w * this.px), Hh = Math.round(h * this.px);
    if (this.canvas.width !== W || this.canvas.height !== Hh) { this.canvas.width = W; this.canvas.height = Hh; }
    this.spx = Math.max(.42, this.px * .5); this.sw = Math.ceil(w * this.spx); this.sh = Math.ceil(h * this.spx); gl.bindTexture(gl.TEXTURE_2D, this.skyTex);
    if (this.hdr) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, this.sw, this.sh, 0, gl.RGBA, gl.HALF_FLOAT, null); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, this.sw, this.sh, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.skyTex, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  gradient(h) {
    const gl = this.gl, d = this.gradData, g = this.half, f = new Float32Array(1), u = new Uint32Array(f.buffer);
    const toHalf = v => { f[0] = v; const x = u[0], e = ((x >> 23) & 255) - 112; return e <= 0 ? 0 : (e << 10) | ((x >> 13) & 1023); };
    for (let i = 0; i < 512; i++) { const q = i / 511, c = h.at(q * q * 1.92 - .02); for (let j = 0; j < 3; j++) { d[i * 4 + j] = c[j]; g[i * 4 + j] = toHalf(c[j]); } g[i * 4 + 3] = 15360; }
    gl.bindTexture(gl.TEXTURE_2D, this.grad); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, 512, 1, 0, gl.RGBA, gl.HALF_FLOAT, g);
  }
  /* Where things stand, in page pixels. The horizon sinks by `tilt` screen heights as the view lifts. */
  layout(tilt, lift = 0, pan = 0) {
    const { w, h } = this, tall = w / h < .8, near = tilt * h * .45, gH = h * (tall ? .80 : 1.02), jH = h * (tall ? .50 : .74), gr = Math.max(w * 1.02, h * (tall ? .98 : 1.3)), grH = gr * 460 / 2600;
    return { hz: h * (HORIZON + tilt) - lift * .62, gum: [w * (tall ? Math.max(0, pan) * 2 - .5 : .075 + Math.min(0, pan)) - gH * .4, h * .985 - gH + tilt * h + near - lift * .97, gH * .8, gH],
      jac: [w * (tall ? 1.02 : .945) - jH * .667, h * .97 - jH + tilt * h + near - lift * .95, jH * 1.3333, jH], grass: [(w - gr) / 2, h - grH * .93 + tilt * h + near * 1.6 - lift, gr, grH] };
  }
  render(st) {
    const gl = this.gl, { w, h } = this, H = hour(st.t), L = this.layout(st.tilt, st.lift, st.pan), land = this.land && this.ready && L.hz < h * 1.9;
    if (this.key !== st.t) { this.gradient(H); this.key = st.t; }
    const sun = st.sun || [H.sun.x * w, L.hz - H.sun.up * h], bind = (P, i, n, t) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t || this.blank); gl.uniform1i(P.u[n], i); };
    const common = (P) => { gl.useProgram(P.p); gl.uniform2f(P.u.uSize, w, h); gl.uniform1f(P.u.uHz, L.hz); gl.uniform1f(P.u.uTime, this.time); gl.uniform2f(P.u.uSun, sun[0], sun[1]); gl.uniform3fv(P.u.uSunCol, H.sunCol); gl.uniform3fv(P.u.uHaze, H.haze); gl.uniform1f(P.u.uGlow, H.glow); gl.uniform1f(P.u.uMist, H.mist); gl.uniform1f(P.u.uDay, H.day); bind(P, 0, "uNoise", this.noise); bind(P, 1, "uGrad", this.grad); };
    gl.disable(gl.BLEND); gl.bindBuffer(gl.ARRAY_BUFFER, this.quad); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(0, 0); gl.disableVertexAttribArray(1);
    let P = this.sky; common(P); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fbo); gl.viewport(0, 0, this.sw, this.sh);
    gl.uniform1f(P.u.uPx, this.spx); gl.uniform3fv(P.u.uLit, H.lit); gl.uniform3fv(P.u.uDark, H.dark); gl.uniform1f(P.u.uClouds, H.clouds * (st.clouds ?? 1)); gl.uniform1f(P.u.uVeil, st.veil || 0);
    gl.uniform2f(P.u.uSize, w, this.sh / this.spx); gl.drawArrays(gl.TRIANGLES, 0, 3);
    P = this.main; common(P); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.canvas.width, this.canvas.height);
    bind(P, 2, "uSky", this.skyTex); let i = 3; for (const [n, u] of [["gum", "uGum"], ["jacaranda", "uJac"], ["bank", "uBank"], ["grass", "uGrass"]]) { bind(P, i++, u, this.tex[n]); bind(P, i++, u + "B", this.tex[n + "B"]); }
    const pr = st.print && this.prints.get(st.print.url); bind(P, i, "uPrint", pr); gl.uniform1f(P.u.uPrintOn, pr ? st.print.on : 0); if (st.print) gl.uniform4fv(P.u.uPrintR, st.print.rect);
    gl.uniform1f(P.u.uPx, this.px); gl.uniform1f(P.u.uLand, land ? this.grow : 0); gl.uniform1f(P.u.uStars, H.stars); gl.uniform1f(P.u.uGrain, st.grain || 0); gl.uniform1f(P.u.uWind, st.wind ?? 1); gl.uniform1f(P.u.uCrop, w / h < .8 ? .45 : 1);
    gl.uniform3fv(P.u.uEarth, H.earth); gl.uniform4fv(P.u.uGumR, L.gum); gl.uniform4fv(P.u.uJacR, L.jac); gl.uniform4fv(P.u.uGrassR, L.grass);
    const high = smooth(.25, 1.1, H.sun.up), warm = smooth(-.18, .05, H.sun.up), side = smooth(.3, .7, H.sun.x), k = .15 + 1.9 * warm * (1 - .35 * high);
    gl.uniform3f(P.u.uBasis, (1 - high) * side * k * 1.6, high * k * 1.1, (1 - high) * (1 - side) * k * 1.6);
    const up = H.at(.7), hz = H.at(.05); gl.uniform3f(P.u.uAmb, ...up.map((v, j) => (v * .75 + hz[j] * .2) * (.34 + .55 * high))); gl.uniform3f(P.u.uDeep, ...up.map((v, j) => v * .62 + hz[j] * .16));
    const wl = st.wall || 0, wc = wallAt(H); gl.uniform3fv(P.u.uWallCol, wc); const lodB = st.soft ?? 1.5;
    gl.uniform4f(P.u.uWall, wl, lodB, -(H.sun.x - .5) * (1 - high) * 1.3, (st.shade ?? .8) * smooth(-.02, .2, H.sun.up) * (this.ready ? this.grow : 0)); gl.uniform3f(P.u.uShadeCol, .62 + .06 * (1 - high), .70 - .08 * (1 - high), .82 - .04 * (1 - high));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    const lamps = land ? H.lamps * (st.lamps ?? 1) * this.grow : 0; if (lamps > .01) this.festoon(L, lamps, st);
  }
  festoon(L, k, { tilt, lift = 0, hang = 0 }) {
    const gl = this.gl, { w, h } = this, sh = tilt * h * 1.45 - lift * .95, tall = w / h < .8, runs = tall ? [[.04, .30, 1.02, .40, .10, 11], [-.04, .41, 1.02, .52, .07, 13]] : [[.125, .20, .93, .34, .17, 19], [.10, .43, .92, .47, .10, 21]];
    const q = [], l = [], a = [], sway = Math.sin(this.time * .5) * 3;
    runs.forEach(([x0, y0, x1, y1, sag, n], r) => { for (let i = 0; i <= n; i++) { const f = i / n, x = (x0 + (x1 - x0) * f) * w, y = (y0 + (y1 - y0) * f + sag * 4 * f * (1 - f) + hang * (r ? .6 : 1)) * h + sh + sway * Math.sin(f * 9 + r); l.push(x, y - 5); 
        if (i > 0 && i < n) { const lit = k * (.86 + .14 * Math.sin(this.time * 1.3 + i * 2.4 + r)); const s = (tall ? .030 : .034) * h * (r ? .72 : .9); q.push(x, y, s, lit); const wy = L.hz + h * (.075 + .045 * r + .012 * Math.sin(i * 2.1)); q.push(x + Math.sin(this.time * .9 + i * 1.7) * 5, wy, -s * .8, lit * (.42 + .16 * Math.sin(this.time * 1.9 + i * 3.1))); } }
      a.push(n + 1); });
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(this.wire.p); gl.uniform2f(this.wire.u.uSize, w, h); gl.uniform1f(this.wire.u.uK, k * .75); gl.bindBuffer(gl.ARRAY_BUFFER, this.line); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(l), gl.DYNAMIC_DRAW); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); let o = 0; for (const n of a) { gl.drawArrays(gl.LINE_STRIP, o, n); o += n; }
    gl.useProgram(this.lamp.p); gl.uniform2f(this.lamp.u.uSize, w, h); gl.bindBuffer(gl.ARRAY_BUFFER, this.square); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, this.inst); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(q), gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(1, 1);
    gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, q.length / 4); gl.vertexAttribDivisor(1, 0); gl.disableVertexAttribArray(1); gl.disable(gl.BLEND);
  }
}
