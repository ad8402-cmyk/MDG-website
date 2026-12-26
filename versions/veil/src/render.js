// Draws the cloth as tulle with WebGL2. Density, not opacity: each layer of net hides more of what is behind it
// the more it turns away from you, so folds and overlaps thicken exactly as they do in real tulle.
import { PATTERN, lengthAt } from "./cloth.js";
const HEAD = `#version 300 es
precision highp float; precision highp int;`;
const VERT = HEAD + `
layout(location=0) in vec2 g;                     // grid coordinate in cells
uniform highp sampler2D uPos; uniform ivec2 uGrid; uniform vec4 uView; uniform vec3 uLight; uniform int uShadow; uniform sampler2D uLen;
out vec2 vM; out vec3 vN; out float vZ; out vec2 vS; out vec2 vU;
vec3 P(ivec2 c){ ivec2 a=clamp(c,ivec2(0),uGrid-1); vec3 p=texelFetch(uPos,a,0).xyz; if(a!=c){ ivec2 b=clamp(2*a-c,ivec2(0),uGrid-1); p=2.*p-texelFetch(uPos,b,0).xyz; } return p; }   // beyond the edge the surface is carried on straight, so it ends exactly on its last thread
vec4 B(float t){ float s=1.-t; return vec4(s*s*s, 3.*t*t*t-6.*t*t+4., -3.*t*t*t+3.*t*t+3.*t+1., t*t*t)/6.; }
vec4 D(float t){ float s=1.-t; return vec4(-s*s, 3.*t*t-4.*t, -3.*t*t+2.*t+1., t*t)*.5; }
void main(){
  ivec2 c=ivec2(min(floor(g),vec2(uGrid-2))); vec2 t=g-vec2(c); vec4 bx=B(t.x),by=B(t.y),dx=D(t.x),dy=D(t.y);
  vec3 p=vec3(0),u=vec3(0),v=vec3(0);
  for(int j=0;j<4;j++){ vec3 r=vec3(0),s=vec3(0); for(int i=0;i<4;i++){ vec3 q=P(c+ivec2(i-1,j-1)); r+=q*bx[i]; s+=q*dx[i]; } p+=r*by[j]; u+=s*by[j]; v+=r*dy[j]; }
  vN=cross(u,v); vZ=p.z; vU=g/vec2(uGrid-1);
  if(uShadow==1){ float h=p.z+.36; p.xy+=vec2(.30,.42)*h; }
  vM=vec2(vU.x*${PATTERN.w.toFixed(3)}, vU.y);
  vec2 s=(p.xy-uView.xy)*uView.zw; vS=s; gl_Position=vec4(s.x*2.-1.,1.-s.y*2.,0.,1.);
}`;
// normals are worked out once per frame into a small texture, so shading follows the smooth surface and not the triangles
const NRM = HEAD + `in vec2 v; uniform highp sampler2D uPos; uniform ivec2 uGrid; out vec4 o; vec3 P(ivec2 c){ ivec2 a=clamp(c,ivec2(0),uGrid-1); vec3 p=texelFetch(uPos,a,0).xyz; if(a!=c){ ivec2 b=clamp(2*a-c,ivec2(0),uGrid-1); p=2.*p-texelFetch(uPos,b,0).xyz; } return p; }   // beyond the edge the surface is carried on straight, so it ends exactly on its last thread
vec4 B(float t){ float s=1.-t; return vec4(s*s*s, 3.*t*t*t-6.*t*t+4., -3.*t*t*t+3.*t*t+3.*t+1., t*t*t)/6.; }
vec4 D(float t){ float s=1.-t; return vec4(-s*s, 3.*t*t-4.*t, -3.*t*t+2.*t+1., t*t)*.5; }
void main(){ vec2 g=v*vec2(uGrid-1); ivec2 c=ivec2(min(floor(g),vec2(uGrid-2))); vec2 t=g-vec2(c); vec4 bx=B(t.x),by=B(t.y),dx=D(t.x),dy=D(t.y); vec3 p=vec3(0),u=vec3(0),w=vec3(0);
  for(int j=0;j<4;j++){ vec3 r=vec3(0),s=vec3(0); for(int i=0;i<4;i++){ vec3 q=P(c+ivec2(i-1,j-1)); r+=q*bx[i]; s+=q*dx[i]; } u+=s*by[j]; w+=r*dy[j]; } o=vec4(normalize(cross(u,w)+vec3(0,0,1e-9)),1.); }`;
const NET = `
const float PW=${PATTERN.w.toFixed(3)}, SH=${PATTERN.short.toFixed(3)}, LG=${PATTERN.long.toFixed(3)};
float len(float u){ float t=clamp((.62-u)/.62,0.,1.); return SH+(LG-SH)*t*t*(3.-2.*t); }
// hexagonal net, filtered: threads are widened to the pixel and fade to their average density before they can shimmer
float hexd(vec2 p){ p=abs(p); return max(p.x*.8660254+p.y*.5,p.y); }
float net(vec2 m,float per,float th,vec2 fw){
  vec2 p=m/per, r=vec2(1.7320508,1.), h=r*.5, a=mod(p,r)-h, b=mod(p-h,r)-h; vec2 gv=dot(a,a)<dot(b,b)?a:b;
  float e=.5-hexd(gv), w=max(fw.x,fw.y)/per, aa=clamp(w*.9,.02,.5);
  float l=1.-smoothstep(th-aa*.5,th+aa,e); float mean=1.-pow(1.-2.*min(th+aa*.25,.45),2.);
  return mix(l,mean,smoothstep(.22,.62,w));
}`;
const FRAG = HEAD + NET + `
in vec2 vM; in vec3 vN; in float vZ; in vec2 vS; in vec2 vU;
uniform int uShadow; uniform sampler2D uLace, uShad, uMask, uNrm; uniform float uHasN; uniform vec4 uMaskBox, uView; uniform float uMaskOn, uNight, uAlpha, uThick; uniform vec2 uRes; uniform vec3 uKey;
out vec4 o;
void main(){
  float L=len(vU.x); vec2 m=vec2(vU.x*PW,vU.y*L); vec2 fw=min(fwidth(m),vec2(.012));
  vec3 n=uHasN>.5?normalize(texture(uNrm,vU).xyz):normalize(vN); float c=abs(n.z); if(n.z<0.) n=-n;
  float hem=L-m.y, side=min(m.x,PW-m.x);
  // embroidered border along the hem, narrower cord on the long sides
  vec2 lu=vec2(m.x/.40, 1.-hem/.20); vec4 lace=vec4(0); float inL=step(0.,lu.y);
  lace=texture(uLace,vec2(lu.x,clamp(lu.y,0.,1.)))*inL;
  float cut=lace.b*step(.5,lu.y);                        // blue = cloth cut away outside the scallop
  float cord=1.-smoothstep(.0035,.0035+fw.x*1.2+.001,abs(side-.006)); cord*=smoothstep(.0,.004,hem-.03);
  float n1=net(m,.0050,.085,fw);
  float a=mix(.055,.62,n1)*uThick; a=1.-pow(1.-a,1./max(c,.11));
  a=mix(a,.93,lace.r*.92); a=mix(a,.85,cord*.8); a*=1.-cut;
  a*=smoothstep(0.,.002+fw.x,m.x)*smoothstep(0.,.002+fw.x,PW-m.x);
  if(uShadow==1){ o=vec4(a*.55); return; }
  // light: a tall window up and to the left. One flank of every fold catches it, the other turns to pearl.
  float slope=dot(n.xy,uKey.xy), face=dot(n,uKey);
  vec2 d=(lace.rg-.5); float relief=lace.g*2.-1.;
  float lit=.62+.62*slope+.20*face+relief*lace.r*.95;
  float thru=pow(1.-c,2.)*.22;                           // light carried inside the edge of a fold
  float dens=texture(uShad,vec2(vS.x,1.-vS.y)).r; float deep=smoothstep(.30,-.30,vZ);
  lit-=dens*(.10+.34*deep);
  float t=clamp(lit+thru,0.,1.25);
  vec3 hi=vec3(1.,.996,.986), lo=vec3(.66,.652,.656);
  vec3 col=mix(lo,hi,min(t,1.))+max(t-1.,0.)*.2;
  float gl=pow(max(0.,dot(reflect(-uKey,n),vec3(0,0,1))),24.)*.10; col+=gl;
  if(uNight>0.){ vec3 nh=vec3(.44,.43,.45), nl=vec3(.012,.012,.016); vec3 nc=mix(nl,nh,pow(clamp(t,0.,1.2),2.6))+gl*2.; col=mix(col,nc,uNight); }
  // behind the sitter: hide what the shoulders would hide
  if(uMaskOn>0.){ vec2 w=uView.xy+vS/uView.zw, q=(w-uMaskBox.xy)/uMaskBox.zw; if(all(greaterThan(q,vec2(0)))&&all(lessThan(q,vec2(1)))) a*=1.-uMaskOn*texture(uMask,q).r*smoothstep(-.045,-.10,vZ); }
  a*=uAlpha; o=vec4(min(col,1.)*a,a);
}`;
const QUAD = HEAD + `out vec2 v; void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); v=p; gl_Position=vec4(p*2.-1.,0.,1.); }`;
const BLUR = HEAD + `in vec2 v; uniform sampler2D uT; uniform vec2 uD; out vec4 o; void main(){ float s=0.,w=0.; for(int i=-7;i<=7;i++){ float g=exp(-float(i*i)/18.); s+=min(texture(uT,v+uD*float(i)).r,1.)*g; w+=g; } o=vec4(s/w); }`;
const CAST = HEAD + `in vec2 v; uniform sampler2D uT; uniform float uK; out vec4 o; void main(){ float s=texture(uT,v).r; s=1.-exp(-s*1.4); o=vec4(vec3(.17,.11,.09)*s*uK,s*uK); }`;

const PV = HEAD + `layout(location=0) in vec4 a; uniform vec4 uView; uniform vec2 uRes; uniform int uS; out float vr; void main(){ vec2 p=a.xy; float k=1.; if(uS==1){ p+=vec2(.35,.55)*a.w; k=1.5; } vec2 s=(p-uView.xy)*uView.zw; gl_Position=vec4(s.x*2.-1.,1.-s.y*2.,0.,1.); gl_PointSize=a.w*2.*k*uView.w*uRes.y+2.; vr=gl_PointSize; }`;
// a cultured pearl: soft body light, a window, a warm bounce from below and a breath of pink and green in the nacre
const PF = HEAD + `in float vr; uniform int uS; uniform float uAlpha,uNight; out vec4 o; void main(){ vec2 p=gl_PointCoord*2.-1.; float r=length(p), a=1.-smoothstep(1.-3./vr,1.,r); if(uS==1){ float s=exp(-r*r*3.4)*.42*uAlpha; o=vec4(vec3(.17,.12,.10)*s,s); return; } if(a<=0.) discard; vec3 n=vec3(p,sqrt(max(0.,1.-r*r)));
  float d=dot(n,normalize(vec3(-.5,-.62,.6))); vec3 c=mix(vec3(.62,.58,.57),vec3(.985,.97,.95),smoothstep(-.5,.75,d)); float e=pow(1.-n.z,2.2); c+=e*mix(vec3(.10,.01,.05),vec3(.0,.07,.05),.5+.5*sin(p.x*3.+p.y*4.)); c+=vec3(.16,.13,.11)*smoothstep(.35,1.,p.y)*(1.-e*.4);
  vec2 w=p-vec2(-.34,-.40); c+=smoothstep(.20,.10,length(w*vec2(1.,1.2)))*.55; c*=mix(1.,.62,uNight); a*=uAlpha; o=vec4(min(c,1.)*a,a); }`;

export class Tulle {
  constructor(canvas, cloth, opt = {}) {
    const gl = this.gl = canvas.getContext("webgl2", { alpha: true, premultipliedAlpha: true, antialias: true, depth: false, powerPreference: "high-performance", preserveDrawingBuffer: !!opt.keep });
    if (!gl) throw new Error("no webgl2");
    this.canvas = canvas; this.cloth = cloth; this.night = 0; this.alpha = 1; this.thick = 1; this.cast = .38; this.maskOn = 0; this.maskBox = [0, 0, 1, 1]; this.tu = opt.tu || 5; this.tv = opt.tv || 2; this.pearls = [];
    const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; };
    const prog = (v, f) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, v)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i--;) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); } return { p, u }; };
    this.main = prog(VERT, FRAG); this.blur = prog(QUAD, BLUR); this.nrm = prog(QUAD, NRM); this.castP = prog(QUAD, CAST); this.pearlP = prog(PV, PF); this.pvao = gl.createVertexArray(); this.pbuf = gl.createBuffer(); gl.bindVertexArray(this.pvao); gl.bindBuffer(gl.ARRAY_BUFFER, this.pbuf); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0);
    const { cols, rows } = cloth, U = this.tu, T = this.tv, W = (cols - 1) * U + 1, H = (rows - 1) * T + 1, v = new Float32Array(W * H * 2), ix = new Uint32Array((W - 1) * (H - 1) * 6);
    for (let j = 0, k = 0; j < H; j++) for (let i = 0; i < W; i++) { v[k++] = i / U; v[k++] = j / T; }
    for (let i = 0, k = 0; i < W - 1; i++) for (let j = 0; j < H - 1; j++) { const a = j * W + i;   /* column by column, so layers of a hanging fold always stack in the same order */ ix[k++] = a; ix[k++] = a + 1; ix[k++] = a + W; ix[k++] = a + 1; ix[k++] = a + W + 1; ix[k++] = a + W; }
    this.count = ix.length; this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); gl.bindVertexArray(null); this.empty = gl.createVertexArray();
    this.buf = new Float32Array(cols * rows * 4);
    this.pos = this.tex(cols, rows, gl.RGBA32F, gl.RGBA, gl.FLOAT, null, gl.NEAREST);
    this.lace = this.tex(1, 1, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4), gl.LINEAR); this.mask = this.tex(1, 1, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4), gl.LINEAR);
    this.sw = 0; this.half = !!(gl.getExtension("EXT_color_buffer_float") || gl.getExtension("EXT_color_buffer_half_float")); this.nw = cols * 5; this.nh = rows * 4;
    if (this.half) { this.nt = this.tex(this.nw, this.nh, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, null, gl.LINEAR); this.nf = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, this.nf); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.nt, 0); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) this.half = false; }
  }
  tex(w, h, i, f, t, d, filt) { const gl = this.gl, x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texImage2D(gl.TEXTURE_2D, 0, i, w, h, 0, f, t, d); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return x; }
  image(which, img, repeat) {
    const gl = this.gl, x = this[which]; gl.bindTexture(gl.TEXTURE_2D, x); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); if (repeat) gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    const an = gl.getExtension("EXT_texture_filter_anisotropic"); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 4);
  }
  size(w, h) {   // device pixels
    const gl = this.gl; if (this.canvas.width !== w || this.canvas.height !== h) { this.canvas.width = w; this.canvas.height = h; }
    const sw = Math.max(64, w >> 2), shh = Math.max(64, h >> 2); if (sw === this.sw && shh === this.shh) return; this.sw = sw; this.shh = shh;
    if (this.fb) for (const x of this.fb) { gl.deleteTexture(x.t); gl.deleteFramebuffer(x.f); }
    const half = this.half;
    this.fb = [0, 1].map(() => { const t = half ? this.tex(sw, shh, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, null, gl.LINEAR) : this.tex(sw, shh, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, null, gl.LINEAR), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f }; });
  }
  // view = [x0, y0, width, height] in cloth units
  draw(view) {
    const gl = this.gl, { p, n, cols, rows } = this.cloth, b = this.buf, M = this.main, W = this.canvas.width, H = this.canvas.height;
    for (let c = 0, k = 0, m = 0; c < n; c++, k += 3, m += 4) { b[m] = p[k]; b[m + 1] = p[k + 1]; b[m + 2] = p[k + 2]; }
    const bind = (u, t) => { gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(gl.TEXTURE_2D, t); };
    bind(0, this.pos); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, cols, rows, gl.RGBA, gl.FLOAT, b);
    if (this.half) { gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, this.nf); gl.viewport(0, 0, this.nw, this.nh); gl.useProgram(this.nrm.p); gl.uniform1i(this.nrm.u.uPos, 0); gl.uniform2i(this.nrm.u.uGrid, cols, rows); gl.bindVertexArray(this.empty); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    gl.enable(gl.BLEND);
    const mesh = shadow => {
      gl.useProgram(M.p); const u = M.u; gl.uniform1i(u.uPos, 0); gl.uniform1i(u.uLace, 1); gl.uniform1i(u.uShad, 2); gl.uniform1i(u.uMask, 3); gl.uniform1i(u.uNrm, 4); gl.uniform1f(u.uHasN, this.half ? 1 : 0); bind(4, this.nt || this.mask);
      gl.uniform2i(u.uGrid, cols, rows); gl.uniform4f(u.uView, view[0], view[1], 1 / view[2], 1 / view[3]); gl.uniform1i(u.uShadow, shadow); gl.uniform4f(u.uMaskBox, ...this.maskBox);
      gl.uniform1f(u.uMaskOn, this.maskOn); gl.uniform1f(u.uNight, this.night); gl.uniform1f(u.uAlpha, this.alpha); gl.uniform1f(u.uThick, this.thick); gl.uniform3f(u.uKey, -.62, -.52, .587);
      bind(1, this.lace); bind(2, shadow ? this.mask : this.fb[0].t); bind(3, this.mask); bind(0, this.pos); gl.bindVertexArray(this.vao); gl.drawElements(gl.TRIANGLES, this.count, gl.UNSIGNED_INT, 0);
    };
    gl.clearColor(0, 0, 0, 0);
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb[0].f); gl.viewport(0, 0, this.sw, this.shh); gl.clear(gl.COLOR_BUFFER_BIT); gl.blendFunc(gl.ONE, gl.ONE); mesh(1);
    gl.disable(gl.BLEND); gl.bindVertexArray(this.empty); gl.useProgram(this.blur.p); gl.uniform1i(this.blur.u.uT, 0); const px = this.shh / 260;
    for (let i = 0; i < 2; i++) { gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb[1 - i].f); bind(0, this.fb[i].t); gl.uniform2f(this.blur.u.uD, i ? 0 : px / this.sw, i ? px / this.shh : 0); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.clear(gl.COLOR_BUFFER_BIT);
    if (this.cast > 0) { gl.useProgram(this.castP.p); bind(0, this.fb[0].t); gl.uniform1i(this.castP.u.uT, 0); gl.uniform1f(this.castP.u.uK, this.cast * this.alpha); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    mesh(0);
    if (this.pearls.length) {
      const P = this.pearlP; gl.useProgram(P.p); gl.bindVertexArray(this.pvao); gl.bindBuffer(gl.ARRAY_BUFFER, this.pbuf); gl.bufferData(gl.ARRAY_BUFFER, Float32Array.from(this.pearls.flat()), gl.DYNAMIC_DRAW);
      gl.uniform4f(P.u.uView, view[0], view[1], 1 / view[2], 1 / view[3]); gl.uniform2f(P.u.uRes, W, H); gl.uniform1f(P.u.uAlpha, this.alpha); gl.uniform1f(P.u.uNight, this.night); for (const s of [1, 0]) { gl.uniform1i(P.u.uS, s); gl.drawArrays(gl.POINTS, 0, this.pearls.length); }
    }
  }
  clear() { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.canvas.width, this.canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
}
