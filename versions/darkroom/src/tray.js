/* The developer tray on the home page: raw WebGL2, no libraries.
   A small wave simulation (height, velocity, touched-development) drives refraction, caustics
   and the lamp's reflection; the photograph is "developed" in the final shader, shadows first. */

const CELLS = 62000;

const VS = `#version 300 es
precision highp float; layout(location=0) in vec2 p; out vec2 uv; void main(){ uv=p*.5+.5; gl_Position=vec4(p,0.,1.); }`;

const SIM = `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D S; uniform vec2 px; uniform vec4 seg; uniform vec3 br; uniform vec2 tilt; uniform float asp;
float capsule(vec2 p, vec2 a, vec2 b){ vec2 pa=p-a, ba=b-a; float h=clamp(dot(pa,ba)/max(dot(ba,ba),1e-6),0.,1.); return length(pa-ba*h); }
void main(){
  vec4 c=texture(S,uv);
  float n=texture(S,uv+vec2(0.,px.y)).r, s=texture(S,uv-vec2(0.,px.y)).r, e=texture(S,uv+vec2(px.x,0.)).r, w=texture(S,uv-vec2(px.x,0.)).r;
  float ne=texture(S,uv+px).r, sw=texture(S,uv-px).r, nw=texture(S,uv+vec2(-px.x,px.y)).r, se=texture(S,uv+vec2(px.x,-px.y)).r;
  float avg=(n+s+e+w)*.2+(ne+sw+nw+se)*.05;
  c.g+=(avg-c.r)*1.55; c.g*=.9925; c.r+=c.g; c.r=mix(c.r,avg,.045)*.9992;
  c.r+=dot(uv-.5,tilt)*.00115;
  vec2 a=vec2(asp,1.);
  float d=capsule(uv*a,seg.xy*a,seg.zw*a);
  float k=smoothstep(br.x,0.,d);
  c.r-=k*k*br.y;
  float wide=smoothstep(br.x*3.2,0.,d);
  c.b=min(1.,c.b+wide*br.z);
  o=c;
}`;

const CVS = `#version 300 es
precision highp float; layout(location=0) in vec2 p; uniform sampler2D S; uniform vec2 px; uniform float bend; uniform vec2 half_; out vec2 a; out vec2 b;
void main(){ vec2 uv=p; float l=textureLod(S,uv-vec2(px.x*1.5,0.),0.).r, r=textureLod(S,uv+vec2(px.x*1.5,0.),0.).r, d=textureLod(S,uv-vec2(0.,px.y*1.5),0.).r, u=textureLod(S,uv+vec2(0.,px.y*1.5),0.).r;
  vec2 g=vec2((r-l)/(3.*px.x*2.*half_.x),(u-d)/(3.*px.y*2.*half_.y));
  a=(uv-.5)*2.*half_; b=a-g*bend; gl_Position=vec4(b/half_*.96,0.,1.); }`;
const CFS = `#version 300 es
precision highp float; in vec2 a; in vec2 b; out vec4 o; void main(){ float A=length(dFdx(a))*length(dFdy(a)); float B=length(dFdx(b))*length(dFdy(b)); o=vec4(min(A/max(B,1e-9),9.),0.,0.,1.); }`;

const FS = `#version 300 es
precision highp float; in vec2 uv; out vec4 o;
uniform sampler2D S, C, P; uniform vec2 res, px, half_, trayAt, printAt, printHalf; uniform float trayRot, printRot, dev, white, burst, time, textSide, textTop, textMode, headY, amp; uniform vec3 paper;
const float HR=.075, HW=.045, RW=.022;
mat2 rot(float a){ float c=cos(a), s=sin(a); return mat2(c,s,-s,c); }
float rbox(vec2 p, vec2 b, float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return noise(p)*.55+noise(p*2.1+3.)*.28+noise(p*4.3+7.)*.17; }
/* smooth (B-spline) height lookup so the reflections stay liquid when the grid is magnified */
float H(vec2 u){ vec2 s=1./px, t=u*s-.5, i=floor(t), f=t-i; vec2 w0=(1.-f)*(1.-f)*(1.-f)/6., w1=(4.-6.*f*f+3.*f*f*f)/6., w3=f*f*f/6., w2=1.-w0-w1-w3; vec2 g0=w0+w1, g1=w2+w3; vec2 h0=(i-.5+w1/g0)*px, h1=(i+1.5+w3/g1)*px;
  return (texture(S,vec2(h0.x,h0.y)).r*g0.x+texture(S,vec2(h1.x,h0.y)).r*g1.x)*g0.y+(texture(S,vec2(h0.x,h1.y)).r*g0.x+texture(S,vec2(h1.x,h1.y)).r*g1.x)*g1.y; }
vec3 lampPos(){ return vec3(half_.x*.62, half_.y*.98, 1.1); }
/* what the liquid mirrors: one red safelight box in the dark, or two cold tubes with the lights on */
vec3 sky(vec3 p, vec3 r){
  vec3 L=lampPos(); vec2 h=p.xy+r.xy/max(r.z,.05)*(L.z-p.z);
  float box=smoothstep(.10,-.05,rbox(h-L.xy,vec2(.17,.10),.03));
  float glow=exp(-dot(h-L.xy,h-L.xy)*3.);
  vec3 red=vec3(1.,.10,.055)*(box*20.+glow*.9);
  float tubes=smoothstep(.09,0.,abs(h.y-.95))+smoothstep(.09,0.,abs(h.y+1.05));
  vec3 cold=vec3(.96,.99,1.)*(tubes*smoothstep(1.9,1.4,abs(h.x))*5.+.75);
  return mix(red,cold,white);
}
float redLight(vec2 q){ vec2 c=printAt+vec2(.05,.08); float d=length((q-c)*vec2(.95,.85)); return 1./(1.+pow(d/.52,3.2)*1.35); }
vec3 lightAt(vec2 q){ return mix(vec3(1.,.030,.022)*redLight(q)*1.05, vec3(.965,.985,1.)*.93, white); }
vec3 develop(vec3 c, float d, vec2 puv){
  float L=dot(c,mix(vec3(.66,.28,.06),vec3(.3,.59,.11),white));
  float tone=pow(clamp(L,0.,1.),.4545);
  float n=(fbm(puv*vec2(5.,7.))-.5)*.16+(noise(puv*vec2(60.,85.))-.5)*.05;
  float t=d*1.12+n*(1.-smoothstep(.75,1.,d));
  float on=smoothstep(tone*.66,tone*.66+.36,t);
  vec3 dens=-log(max(mix(vec3(pow(L,1.12)),c,white),vec3(.0035)));
  return exp(-dens*on)*.93;
}
void main(){
  vec2 v=(gl_FragCoord.xy-.5*res)/res.y;
  /* a camera above the bench, leaning in a little */
  float ca=.968, sa=.251, D=2.35; vec3 cam=vec3(0.,-sa*D,ca*D);
  vec3 f=vec3(0.,sa,-ca), u=vec3(0.,ca,sa); vec3 rd=normalize(f*D+vec3(v.x,0.,0.)+u*v.y);
  mat2 R=rot(-trayRot); cam.xy=R*(cam.xy-trayAt); rd.xy=R*rd.xy;
  float aa=1.4/res.y;
  vec2 rimP=cam.xy+rd.xy*((HR-cam.z)/rd.z), benchP=cam.xy+rd.xy*(-cam.z/rd.z);
  float dr=rbox(rimP,half_+RW,.07);
  float db=rbox(benchP,half_+RW*.6,.07);
  vec3 L=normalize(vec3(.42,.72,.62));
  /* bench */
  float occ=smoothstep(-.02,.16,rbox(benchP+vec2(.035,.05),half_+RW,.09)), con=smoothstep(-.01,.035,db);
  float wood=.75+.25*noise(benchP*vec2(3.,60.));
  vec3 benchR=vec3(.030,.0034,.0036)*(.25+1.5*redLight(benchP))*wood*mix(.25,1.,occ);
  vec3 benchW=pow(paper,vec3(2.2))*mix(vec3(.60,.63,.67),vec3(1.),occ)*mix(.72,1.,con);
  vec3 col=mix(benchR,benchW,white);
  /* tray */
  if(dr<aa*2.){
    vec3 body; vec3 wall=vec3(.80,.81,.82);
    vec2 e=vec2(.002,0.); vec2 gr=normalize(vec2(rbox(rimP+e.xy,half_+RW,.07)-rbox(rimP-e.xy,half_+RW,.07),rbox(rimP+e.yx,half_+RW,.07)-rbox(rimP-e.yx,half_+RW,.07))+1e-5);
    if(dr>-RW*2.){
      float x=(dr+RW)/RW; vec3 n=normalize(vec3(gr*x*.95,sqrt(max(0.,1.-x*x*.88))+.05));
      float dif=max(dot(n,L),0.); vec3 rr=reflect(rd,n);
      body=wall*lightAt(rimP)*mix(.10+.55*dif,.52+.50*dif,white)+sky(vec3(rimP,HR),rr)*mix(.035,.05,white);
      body*=mix(1.,.55,smoothstep(.55,1.,abs(x))*(1.-dif)*(1.-white*.55));
    } else {
      vec2 wp=cam.xy+rd.xy*((HW-cam.z)/rd.z); vec2 inner=half_-.018; float dw=rbox(wp,inner,.05);
      if(dw>0.){ /* dry wall above the liquid */
        float g=smoothstep(0.,.03,dw); float dif=max(dot(normalize(vec3(-gr*1.4,1.)),L),0.);
        body=wall*lightAt(wp)*mix(.10+.42*dif,.50+.42*dif,white)*mix(.62,1.,g); body*=1.-.35*smoothstep(.006,0.,dw)*(1.-white);
      }
      if(dw<aa*1.5){
        vec2 su=wp/half_*.5+.5; vec2 k=px*1.25;
        float l=H(su-vec2(k.x,0.)), r=H(su+vec2(k.x,0.)), d=H(su-vec2(0.,k.y)), t=H(su+vec2(0.,k.y));
        vec2 g=vec2((r-l)/(2.*k.x*2.*half_.x),(t-d)/(2.*k.y*2.*half_.y))*amp;
        /* slow rocking of the tray and fine shiver that never quite stops */
        g+=vec2(cos(wp.x*9.+time*1.1),sin(wp.y*8.-time*.9))*.010+vec2(sin(wp.y*23.+wp.x*11.+time*1.7),cos(wp.x*27.-wp.y*9.-time*1.4))*.0055;
        /* her face is never bent or lit up by the water: the surface lies flat above it */
        vec3 r0=refract(rd,vec3(0.,0.,1.),1./1.33); vec2 q0=rot(-printRot)*(wp+r0.xy*(HW/-r0.z)-printAt)/printHalf*.5+.5;
        float face=1.-smoothstep(.72,1.45,length((q0-vec2(.60,.69))/vec2(.21,.185))); g*=1.-.94*face;
        vec3 n=normalize(vec3(-g,1.));
        vec3 rf=refract(rd,n,1./1.33); vec2 fp=wp+rf.xy*(HW/-rf.z); vec2 cp=fp;
        vec2 cu=(cp/half_*.96)*.5+.5, ct=1.25/vec2(textureSize(C,0)); float caus=0.; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++) caus+=texture(C,cu+vec2(i,j)*ct).r*(i==0?.5:.25)*(j==0?.5:.25); caus=mix(min(caus,3.2),1.,.88*face);
        float df=rbox(fp,half_-.035,.045);
        /* floor with moulded ribs */
        float rib=sin(fp.x*88.); float ribS=smoothstep(.35,1.,rib)*.10-smoothstep(-.35,-1.,rib)*.05;
        vec3 alb=vec3(.74,.75,.76)*(1.+ribS*(1.-smoothstep(-.05,0.,df)));
        if(df>0.) alb*=mix(.78,.52,smoothstep(0.,.03,df))*(.7+.5*max(dot(normalize(vec3(-gr,1.)),L),0.));
        alb*=.78+.22*smoothstep(.0,-.10,df);
        vec3 li=lightAt(fp)*mix(.52+.50*caus,.80+.21*caus,white);
        /* the sheet of paper, floating just under the surface */
        vec2 sway=vec2(sin(time*.42)*.006,cos(time*.35)*.007); float srot=printRot+sin(time*.29)*.006;
        vec2 pp=rot(-srot)*(fp-printAt-sway);
        float ps=rbox(pp-vec2(-.012,-.018),printHalf,.004); alb*=mix(.50,1.,smoothstep(-.012,.05,ps));
        float pd=rbox(pp,printHalf,.0025); float inP=smoothstep(aa,-aa,pd);
        vec3 body0=alb*li*mix(vec3(.62),vec3(.955,.985,.985),white);
        if(inP>0.){
          vec2 bh=printHalf-printHalf.x*.052; vec2 q=pp/bh*.5+.5; float inI=smoothstep(aa,-aa,rbox(pp,bh,.0005));
          float touched=texture(S,su).b; float dv=max(clamp(dev+touched*.62,0.,1.),white);
          vec3 img=develop(texture(P,clamp(q,0.,1.),-.4).rgb,dv,q);
          vec3 pap=mix(vec3(.93),img,inI);
          float curl=1.+.05*pp.x/printHalf.x-.03*pp.y/printHalf.y;
          vec3 shade=pap*lightAt(fp)*mix(.72+.30*caus,.93+.085*caus,white)*curl*mix(1.12,1.04,white);
          body0=mix(body0,shade,inP);
          body0+=smoothstep(.0035,0.,abs(pd))*.06*lightAt(fp);
        }
        vec3 rl=reflect(rd,n); float fr=.022+.978*pow(1.-max(dot(-rd,n),0.),5.);
        body=body0*(1.-fr)+sky(vec3(wp,HW),rl)*fr*mix(1.25,.55,white);
        body+=smoothstep(-.007,0.,dw)*lightAt(wp)*.10;
        body*=mix(.55,1.,smoothstep(.0,-.02,dw)*.5+.5);
        if(dw>-aa*1.5){ float gw=smoothstep(0.,.03,max(dw,0.)); float dfw=max(dot(normalize(vec3(-gr*1.4,1.)),L),0.); vec3 wl=wall*lightAt(wp)*mix(.10+.42*dfw,.50+.42*dfw,white)*mix(.62,1.,gw); body=mix(body,wl,smoothstep(-aa*1.5,aa*1.5,dw)); }
      }
    }
    col=mix(col,body,smoothstep(aa,-aa,dr));
  }
  /* red light: bright paper leans towards orange, as it does to the eye */
  float rr0=col.r; vec3 red=vec3(1.-exp(-rr0*1.75), col.g*.55+rr0*rr0*.062, col.b*.55+rr0*rr0*.030); red.gb=min(red.gb,vec2(.42,.30));
  col=mix(red,min(col,1.),white);
  /* keep the words' side of the room dark */
  float ts=textMode>0.?smoothstep(textSide+.13,textSide-.01,v.x)*.94+smoothstep(textSide,textSide-.45,v.x)*.06:smoothstep(textTop+.085,textTop-.022,v.y);
  float tp=smoothstep(headY-.055,headY-.004,v.y);
  col*=mix((1.-.84*ts)*(1.-.89*tp),1.,white); col=mix(col,vec3(.93,.95,.955),.4*tp*white);
  col=mix(col,vec3(1.),burst);
  col=pow(max(col,0.),vec3(.4545));
  col+=(hash(gl_FragCoord.xy+fract(time)*61.)-.5)*mix(.030,.012,white);
  o=vec4(col,1.);
}`;

function program(gl, vs, fs) {
  const p = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh); gl.attachShader(p, sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(sh));
  }
  gl.linkProgram(p);
  const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
  for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); }
  return { p, u };
}

export class Tray {
  constructor(canvas, image) {
    const gl = this.gl = canvas.getContext("webgl2", { antialias: false, alpha: false, powerPreference: "high-performance" });
    if (!gl) throw new Error("no webgl2");
    if (!gl.getExtension("EXT_color_buffer_float") && !gl.getExtension("EXT_color_buffer_half_float")) throw new Error("no float buffers");
    this.canvas = canvas; this.time = 0; this.dev = .3; this.white = 0; this.burst = 0; this.drops = []; this.paper = [0.945, 0.957, 0.961];
    this.sim = program(gl, VS, SIM); this.cau = program(gl, CVS, CFS); this.fin = program(gl, VS, FS);
    this.quad = gl.createVertexArray(); gl.bindVertexArray(this.quad);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    this.photo = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.photo);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.SRGB8_ALPHA8, gl.RGBA, gl.UNSIGNED_BYTE, image); gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
  }
  target(w, h, fmt) {
    const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null);
    for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.LINEAR);
    for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE);
    const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); return { t, f, w, h };
  }
  /* where the tray and the print lie, in units of the view height */
  layout(w, h, dpr, text, textRight, head) {
    this.canvas.width = Math.round(w * dpr); this.canvas.height = Math.round(h * dpr);
    const a = this.aspect = w / h, L = this.L = {}; L.headY = .5 - (head || 60) / h;
    if (a > 1.05) {
      /* wide: words on the left, print on the right */
      const right = a / 2, room = a - (textRight || w * .5) / h - .05, ph = Math.min(.43, a * .27, room / 1.41 / 1.17), pw = ph * .705;
      L.half = [pw + .40, .535]; L.textX = (textRight || w * .5) / h - right; L.tray = [right - pw - .115, -.075]; L.rot = -.075; L.print = [-.02, .02]; L.printHalf = [pw, ph]; L.printRot = .125; L.side = 1;
    } else {
      /* tall: print above, words below; `text` is where the words start, in pixels */
      const top = 64 / h, bot = (text || h * .55) / h - .012, ph = Math.max(.12, Math.min((bot - top) / 2, a * .44 / .705)), pw = ph * .705, cy = .5 - (top + bot) / 2;
      L.half = [a * .60, .60]; L.tray = [a * .13, -.105]; L.rot = -.055; L.print = [-a * .13 - a * .015, cy + .105]; L.printHalf = [pw, ph]; L.printRot = .10; L.side = -1; L.textY = .5 - bot;
    }
    const sw = Math.round(Math.sqrt(CELLS * L.half[0] / L.half[1])), sh = Math.round(CELLS / sw);
    if (!this.A || Math.abs(this.A.h - sh) > 8 || Math.abs(this.A.w - sw) > 8) {
      const gl = this.gl;
      for (const t of [this.A, this.B, this.C]) if (t) { gl.deleteTexture(t.t); gl.deleteFramebuffer(t.f); }
      this.A = this.target(sw, sh); this.B = this.target(sw, sh); this.C = this.target(Math.round(sw * 1.5), Math.round(sh * 1.5));
      this.mesh(Math.round(sw * .8), Math.round(sh * .8));
    }
  }
  mesh(nx, ny) {
    const gl = this.gl, v = new Float32Array((nx + 1) * (ny + 1) * 2), ix = new Uint32Array(nx * ny * 6); let k = 0;
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { v[k++] = i / nx; v[k++] = j / ny; }
    k = 0; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1; ix[k++] = a; ix[k++] = b; ix[k++] = c; ix[k++] = b; ix[k++] = d; ix[k++] = c; }
    this.grid = this.grid || gl.createVertexArray(); gl.bindVertexArray(this.grid);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); this.nIdx = ix.length;
  }
  /* client pixels (0..1 of the canvas) to tray water coordinates (0..1) */
  toTray(x, y) {
    const L = this.L, vx = (x - .5) * this.aspect, vy = .5 - y, ca = .968, sa = .251, D = 2.35;
    const rd = [vx, sa * D + ca * vy, -ca * D + sa * vy], t = (.045 - ca * D) / rd[2];
    const px = rd[0] * t - L.tray[0], py = -sa * D + rd[1] * t - L.tray[1], c = Math.cos(L.rot), s = Math.sin(L.rot);
    return [(px * c + py * s) / L.half[0] * .5 + .5, (-px * s + py * c) / L.half[1] * .5 + .5];
  }
  poke(a, b, radius, depth, dev) { this.drops.push([a[0], a[1], b[0], b[1], radius, depth, dev]); if (this.drops.length > 12) this.drops.shift(); }
  bind(prog) { const gl = this.gl; gl.useProgram(prog.p); return prog.u; }
  tex(unit, t, loc) { const gl = this.gl; gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(loc, unit); }
  step(rock = 1) {
    const gl = this.gl, u = this.bind(this.sim), d = this.drops.shift() || [-9, -9, -9, -9, .02, 0, 0];
    gl.disable(gl.BLEND); gl.bindVertexArray(this.quad); gl.viewport(0, 0, this.A.w, this.A.h); gl.bindFramebuffer(gl.FRAMEBUFFER, this.B.f);
    this.tex(0, this.A.t, u.S); gl.uniform2f(u.px, 1 / this.A.w, 1 / this.A.h); gl.uniform4f(u.seg, d[0], d[1], d[2], d[3]); gl.uniform3f(u.br, d[4], d[5], d[6]);
    gl.uniform2f(u.tilt, Math.sin(this.time * 1.25) * .55 * rock, Math.cos(this.time * .83) * .35 * rock); gl.uniform1f(u.asp, this.L.half[0] / this.L.half[1]);
    gl.drawArrays(gl.TRIANGLES, 0, 3); const t = this.A; this.A = this.B; this.B = t;
  }
  render() {
    const gl = this.gl, L = this.L; let u = this.bind(this.cau);
    gl.bindVertexArray(this.grid); gl.viewport(0, 0, this.C.w, this.C.h); gl.bindFramebuffer(gl.FRAMEBUFFER, this.C.f); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); this.tex(0, this.A.t, u.S); gl.uniform2f(u.px, 1 / this.A.w, 1 / this.A.h); gl.uniform1f(u.bend, .095); gl.uniform2f(u.half_, L.half[0], L.half[1]);
    gl.drawElements(gl.TRIANGLES, this.nIdx, gl.UNSIGNED_INT, 0); gl.disable(gl.BLEND);
    u = this.bind(this.fin); gl.bindVertexArray(this.quad); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.canvas.width, this.canvas.height);
    this.tex(0, this.A.t, u.S); this.tex(1, this.C.t, u.C); this.tex(2, this.photo, u.P);
    gl.uniform2f(u.res, this.canvas.width, this.canvas.height); gl.uniform2f(u.px, 1 / this.A.w, 1 / this.A.h); gl.uniform2f(u.half_, L.half[0], L.half[1]); gl.uniform2f(u.trayAt, L.tray[0], L.tray[1]);
    gl.uniform2f(u.printAt, L.print[0], L.print[1]); gl.uniform2f(u.printHalf, L.printHalf[0], L.printHalf[1]); gl.uniform1f(u.trayRot, L.rot); gl.uniform1f(u.printRot, L.printRot);
    gl.uniform1f(u.dev, this.dev); gl.uniform1f(u.white, this.white); gl.uniform1f(u.burst, this.burst); gl.uniform1f(u.time, this.time); gl.uniform1f(u.textMode, L.side); gl.uniform1f(u.textSide, L.textX || 0); gl.uniform1f(u.textTop, L.textY || 0); gl.uniform1f(u.headY, L.headY); gl.uniform1f(u.amp, 2.7); gl.uniform3f(u.paper, ...this.paper);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
}
