/* Loose pigment: a small WebGL2 powder simulation, drawn as crushed eyeshadow under one raking light.

   How it works
   1. Crumbs. Three tiles of faceted crumbs (big, middling, fine) are rasterised once on the GPU. Every texel knows the
      centre, height and random id of the crumb it belongs to, so crumbs always appear, vanish and change colour whole.
   2. Simulation. Two low-resolution buffers hold what lies where: how much loose powder of each of three pigments (P) and
      how much is rubbed into the paper as a thin film (F). A brush stroke drags powder along, throws ridges up at its sides
      and leaves streaky film behind.
   3. Surface. The buffers and the crumbs are combined into a height and a colour for every screen pixel.
   4. Light. Normals, marched shadows, occlusion and mica glints turn that surface into the picture. Output is transparent
      where there is no powder, so the real headline and the real photograph sit underneath as ordinary HTML.
   Nothing is drawn while nothing moves. */

const VS = `#version 300 es
void main(){ vec2 p = vec2((gl_VertexID<<1)&2, gl_VertexID&2); gl_Position = vec4(p*2.-1.,0.,1.); }`;

const NOISE = `
float h1(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }`;

const CRUMB_VS = `#version 300 es
precision highp float; precision highp int;
uniform float T,rMin,rMax,seed; uniform int N;
out vec2 v; flat out vec4 a; flat out float r;
float h(float n){ return fract(sin(n*12.9898+seed)*43758.5453); }
void main(){
  int k=gl_InstanceID/4, c=gl_InstanceID%4; float f=float(k);
  r=mix(rMin,rMax,pow(h(f+.7),2.6));
  vec2 p=vec2(h(f+.13),h(f+.41))*T+r-vec2(c&1,c>>1)*T;
  vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;
  v=q*r; a=vec4(h(f+.29),h(f+.61),h(f+.83),h(f+.97));
  gl_Position=vec4((p+v)/T*2.-1.,0.,1.);
}`;
const CRUMB_FS = `#version 300 es
precision highp float; precision highp int;
in vec2 v; flat in vec4 a; flat in float r; out vec4 o;
void main(){
  // a crumb is a flat-topped lump cut by seven slanted planes, like a broken corner of pressed powder
  float ang=a.x*6.283, top=r*(.42+.4*a.y)+dot(v,vec2(cos(ang),sin(ang)))*(.1+.45*a.z), h=top;
  for(int i=0;i<7;i++){
    float k=float(i), t=ang*1.7+k*.8976+(fract(sin(k*7.13+a.w*91.7)*437.5)-.5)*.75;
    float d=r*(.62+.38*fract(sin(k*3.31+a.y*57.1)*917.3)), s=.7+1.7*fract(sin(k*5.7+a.z*31.)*271.);
    h=min(h,(d-dot(v,vec2(cos(t),sin(t))))*s);
  }
  if(h<=0.) discard;
  o=vec4(-v,h,a.w); gl_FragDepth=1.-clamp(h/30.,0.,1.);
}`;

/* one step of the simulation */
const SIM_FS = `#version 300 es
precision highp float; precision highp int;
uniform sampler2D P,F,TX; uniform vec2 S; uniform int mode; uniform vec4 seg; uniform vec4 br; /* radius, strength, seed, lift */
uniform vec4 ph; uniform vec4 bu; /* origin, t0, t1 */ uniform vec4 add; uniform float amount;
layout(location=0) out vec4 oP; layout(location=1) out vec4 oF;
${NOISE}
void target(vec2 p, out vec3 w, out float t){
  float un=clamp(S.x/1440.,.55,1.25);
  vec2 q=p/un; float n=fbm(q*.0062+3.1), n2=fbm(q*.021+9.), n3=fbm(q*.0025+1.7);
  vec4 tx=texture(TX,vec2(p.x/S.x,1.-p.y/S.y));
  t=0.;
  // a long broken bank of powder down the join between colour and photograph, spilling into the photograph's lower corner
  float dx=(p.x-ph.x)/un+(n-.5)*260.-20.; bool wide=ph.w>S.y*.8;
  vec2 c=(p-ph.xy)/ph.zw;
  if(!wide) dx=(ph.y+ph.w-p.y)/un+(n-.5)*150.-10.;
  t+=1.55*exp(-pow(abs(dx)/(74.+60.*n3),1.7))*smoothstep(.2,.62,n+.35*(wide?c.y:c.x));
  float inPh=step(0.,c.x)*step(0.,c.y)*step(c.x,1.)*(wide?step(c.y,1.):smoothstep(46.,0.,p.y-ph.y-ph.w+(n2-.5)*50.));
  t+=inPh*1.7*smoothstep(.62,1.25,c.y*.95+.33*(1.-c.x)*.6+(n-.5)*1.2);
  t+=inPh*.9*smoothstep(1.0,1.5,c.x*.5+(1.-c.y)*.95+(n-.5)*1.3);
  // drift caught on the letters
  t+=tx.g*(.55+1.5*n2);
  // dusting
  t+=.2*smoothstep(.52,.75,n2)*smoothstep(.3,.7,n3+.2*c.x);
  t*=1.-.96*tx.r;
  t=clamp(t*(.72+.6*n2),0.,1.9);
  float m=smoothstep(.55,.63,n+.35*(n2-.5)+.25*(n3-.5)), acc=smoothstep(.6,.72,fbm(q*.012+31.));
  w=vec3(1.-m,m,0.); w=mix(w,vec3(0,0,1),acc*.75*(1.-smoothstep(.0,.05,tx.g)));
}
void main(){
  vec2 p=vec2(gl_FragCoord.x,textureSize(P,0).y-0)*0.; vec2 sz=vec2(textureSize(P,0)); vec2 uv=gl_FragCoord.xy/sz; p=vec2(uv.x,1.-uv.y)*S;
  vec4 a=texture(P,uv), f=texture(F,uv);
  if(mode==0){ // brush
    vec2 A=seg.xy,B=seg.zw,d=B-A; float L=max(length(d),.001); vec2 dir=d/L,per=vec2(-dir.y,dir.x);
    float al=dot(p-A,dir), u=dot(p-A,per)/br.x, ac=clamp(al,0.,L); float dist=length(p-(A+dir*ac))/br.x;
    if(dist<1.6){
      float wob=.12*(vn(p*.02+br.z)-.5);
      float bri=.55+.45*smoothstep(.2,.7,vn(vec2(u*9.+br.z*17.,br.z*3.+al*.004)))*(.6+.4*vn(vec2(u*31.+br.z,al*.01)));
      float w=smoothstep(1.02,.7,dist+wob)*br.y*bri;
      vec2 back=dir*min(L+3.,br.x*.8);
      #define SM(q) vec2((q).x/S.x,1.-(q).y/S.y)
      vec4 pa=texture(P,SM(p-back)), fa=texture(F,SM(p-back));
      float th=a.a;
      vec4 na=mix(a,pa*.93,w*.92);
      // powder thrown to the sides and piled ahead of the brush
      float side=exp(-pow((abs(u)-1.05+wob)/.16,2.))*step(-br.x*.2,al)*step(al,L+br.x*.2);
      vec4 inside=texture(P,SM(p-per*sign(u)*br.x*.5));
      na+=inside*side*.16*br.y*min(1.,L/(br.x*.35));
      float front=smoothstep(0.,1.,(al-L)/br.x+.5)*smoothstep(1.,.75,dist);
      na+=pa*front*.05*br.y;
      na*=1.-.05*w;
      na.a=min(na.a,2.1); float ws=max(dot(na.rgb,vec3(1)),1e-4); na.rgb*=na.a/ws;
      // what stays rubbed into the paper
      float rub=w*min(th,1.)*(.25+.75*smoothstep(.35,.8,vn(vec2(u*22.+br.z*5.,al*.006+br.z))));
      vec4 nf=mix(f,fa,w*.75)*(1.-.17*w);
      vec3 pc=a.rgb/max(a.a,1e-3);
      nf+=vec4(pc,1.)*rub*.5*br.w*(1.-nf.a);
      nf.a=clamp(nf.a,0.,.92); float fs=max(dot(nf.rgb,vec3(1)),1e-4); nf.rgb*=nf.a/fs;
      a=na; f=nf;
      // letters shed powder
      a*=1.-.5*texture(TX,uv).r*w;
    }
  } else if(mode==1){ // the burst lands, nearest first
    vec3 w; float t; target(p,w,t);
    float D=length(p-bu.xy), arr=.10+D/(S.x*1.35)+.22*vn(p*.05)+.18*fbm(p*.01+7.);
    float k0=smoothstep(0.,.22,bu.z-arr), k1=smoothstep(0.,.22,bu.w-arr);
    float k=clamp((k1-k0)/max(1.-k0,1e-3),0.,1.); a=mix(a,vec4(w,1.)*t,k); f*=1.-k;
  } else if(mode==2){ // a puff dropped from a pan
    float D=length(p-seg.xy)/br.x, n=fbm(p*.02+br.z*13.);
    float t=1.5*exp(-D*D*2.2)*smoothstep(.25,.65,n+.25*(1.-D)); t*=1.-.96*texture(TX,uv).r;
    a+=vec4(add.rgb,1.)*t*amount; a.a=min(a.a,2.1); float ws=max(dot(a.rgb,vec3(1)),1e-4); a.rgb*=a.a/ws;
  } else if(mode==3){ // blown clean
    float D=length(p-seg.xy); float k=smoothstep(amount+80.,amount-120.,D+(vn(p*.02)-.5)*160.);
    vec2 back=normalize(p-seg.xy+.01)*26.; vec4 pa=texture(P,vec2((p.x-back.x)/S.x,1.-(p.y-back.y)/S.y));
    a=mix(a,pa*.55,k); f*=1.-.5*k;
  } else { a=vec4(0); f=vec4(0); }
  oP=a; oF=f;
}`;

/* powder + crumbs -> height and colour */
const SURF_FS = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D P,F,TX,C0,C1,C2; uniform vec2 S; uniform float dpr,cs; uniform vec3 pg[3],po[3]; uniform float sw;
layout(location=0) out vec4 oA; layout(location=1) out vec4 oB;
${NOISE}
vec2 sm(vec2 p){ return vec2(p.x/S.x,1.-p.y/S.y); }
vec3 col(int i,float id){ return id<sw?pg[i]:po[i]; }
vec3 pick(vec4 s,float id){ vec3 w=s.rgb/max(s.a,1e-3); float r=fract(id*61.7);
  int i = r<w.x?0:(r<w.x+w.y?1:2); return col(i,fract(id*17.3)); }
void main(){
  vec2 p=vec2(gl_FragCoord.x,S.y*dpr-gl_FragCoord.y)/dpr;
  vec4 s=texture(P,sm(p)), f=texture(F,sm(p));
  vec4 inL=texture(TX,sm(p)); s*=step(inL.b,.5); f*=step(inL.b,.5);
  float mound=min(s.a,2.); float base=mound*mound*3.2*cs;
  float H=0.,A=0.; vec3 K=vec3(0); float g=0.,pw=0.;
  // film: thin, streaky, satin
  if(f.a>.01){ vec3 w=f.rgb/f.a; K=w.x*col(0,.5)+w.y*col(1,.5)+w.z*col(2,.5);
    float gr=vn(p*.9)*.6+vn(p*2.1)*.4; A=smoothstep(.0,.5,f.a*(.75+.5*gr)-.03)*smoothstep(0.,.25,f.a); H=.15+gr*.8*f.a; g=.6; }
  // continuous bed of fine dust under the crumbs
  float bed=smoothstep(.42,.62,s.a+(vn(p*.35)-.5)*.34+(vn(p*1.3)-.5)*.2);
  if(bed>.5){ float id=h1(floor(p*1.7)); K=pick(s,id)*(.82+.3*vn(p*1.9)); H=base+1.2*vn(p*.8)+.9*vn(p*2.); A=1.; g=.35; pw=1.; }
  vec4 t; vec4 q; vec2 c; float cov,h;
  float gn=vn(p*1.15/cs)+.7*vn(p*2.6/cs), pit=smoothstep(.62,.75,vn(p*.33/cs+4.)); 
  #define LAYER(TEX,T,OX,ROT,COV,LIFT,GR) t=texture(TEX,(ROT*p/cs+OX)/T); if(t.z>0.){ c=p+(t.xy*ROT)*cs; q=texture(P,sm(c)); COV; vec4 m=texture(TX,sm(c)); cov*=(1.-.93*m.r)*step(m.b,.5); \
    if(t.w<cov){ h=base*LIFT+t.z*cs+GR; if(h>H){ H=h; K=pick(q,t.w)*(.80+.42*fract(t.w*331.)); A=1.; g=fract(t.w*97.); pw=1.; } } }
  LAYER(C2,192.,vec2(31.,77.),mat2(1.),cov=1.15*smoothstep(.0,.55,q.a),.95,0.)
  LAYER(C1,384.,vec2(11.,5.),mat2(.8,.6,-.6,.8),cov=.9*smoothstep(.12,1.05,q.a),.9,gn*.45*cs)
  LAYER(C0,512.,vec2(90.,40.),mat2(.96,-.28,.28,.96),cov=.55*smoothstep(.6,1.6,q.a),.8,(gn*1.5-pit*2.2)*cs)
  oA=vec4(K,H); oB=vec4(A,g,pw,1.);
}`;

const LIGHT_FS = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D A,B,TX; uniform float dpr,cs; uniform vec2 S,Lx; uniform float shine; uniform vec4 cloud; uniform vec3 dust; uniform vec2 gl; out vec4 o;
${NOISE}
float H(vec2 q){ return texture(A,q).a; }
void main(){
  vec2 R=1./(S*dpr), uv=gl_FragCoord.xy*R; vec4 a=texture(A,uv), b=texture(B,uv); float h=a.a;
  vec2 px=R*dpr; // one css pixel
  vec2 L2=normalize(Lx); float el=.62; vec3 L=normalize(vec3(L2,el));
  // marched shadow
  float occ=0., j=h1(gl_FragCoord.xy)*.6;
  for(int i=1;i<=11;i++){ float s=(pow(float(i)+j,1.55)*.62+.6)*cs; float hh=H(uv+vec2(L2)*px*s)-h-s*el; occ=max(occ,hh/(.9*cs+s*.16)); }
  float sh=1.-smoothstep(0.,1.,occ);
  float ao=0.; for(int i=0;i<6;i++){ float t=float(i)*1.047+j; vec2 d=vec2(cos(t),sin(t)); ao+=clamp((H(uv+d*px*2.2*cs)-h)/(4.*cs),0.,1.)+clamp((H(uv+d*px*6.*cs)-h)/(9.*cs),0.,1.); }
  ao=1.-clamp(ao/7.5,0.,.85);
  vec4 res;
  if(b.r<.004){ float k=(1.-sh)*.5+(1.-ao)*.35; res=vec4(vec3(.06,.01,.02)*k,k); }
  else {
    vec2 e=R; float hx=H(uv+vec2(e.x,0.))-H(uv-vec2(e.x,0.)), hy=H(uv+vec2(0.,e.y))-H(uv-vec2(0.,e.y));
    vec2 gr=clamp(vec2(hx,hy)*dpr*.5,-2.4,2.4); gr/=1.+.22*length(gr);
    vec2 mi=(h2(floor(gl_FragCoord.xy/dpr*1.6))-.5)*.55*b.b;   // tooth of the grain itself
    vec3 N=normalize(vec3(-gr*.95+mi,1.)); float nl=max(dot(N,L),0.);
    float flatL=L.z; float dif=(.30*(.55+.45*N.z)*ao + 1.02*nl*sh/flatL*.72)*mix(.72,1.,ao);
    vec3 K=a.rgb; vec3 c=K*dif;
    c+=K*K*.22*(1.-sh)*ao;                                       // light bleeding through the powder
    vec3 Hv=normalize(L+vec3(0,0,1)); float nh=max(dot(N,Hv),0.);
    c+=(K*.6+.25)*pow(nh,22.)*.16*sh*b.r;
    // mica: single grains whose own little mirror happens to face the light
    vec2 cell=floor(gl_FragCoord.xy/dpr*1.05); vec2 rr=h2(cell+7.); vec3 M=normalize(vec3((rr-.5)*1.5+gl,1.));
    float gls=pow(max(dot(M,normalize(N*.4+Hv)),0.),240.)*step(.62,h1(cell+3.)); c+=(K*.5+.6)*gls*2.6*shine*sh*max(b.b,.45);
    c=c/(1.+max(max(c.r,max(c.g,c.b))-.92,0.)*.75);
    c=pow(clamp(c,0.,1.),vec3(.4545)); float k=b.r; float bg=(1.-sh)*.4*(1.-k);
    res=vec4(c*k,k+bg*(1.-k));
  }
  // the cloud thrown up by the burst
  if(cloud.w>.002){ vec2 p=vec2(gl_FragCoord.x,S.y*dpr-gl_FragCoord.y)/dpr; vec2 d=p-cloud.xy; float r=length(d)/cloud.z;
    float n=fbm(d*.010+vec2(cloud.z*.0016,-cloud.z*.001)), n2=fbm(d*.031+n*2.); float den=smoothstep(1.,.2,r+(n-.5)*.9)*(.35+.9*n2);
    float k=clamp(den*cloud.w,0.,.93)*(1.-.9*texture(TX,uv).r); vec3 dc=pow(dust*(.62+.75*n2-.25*r),vec3(.4545)); res=mix(res,vec4(dc,1.),k); }
  o=res;
}`;

/* crumbs in flight */
const FLY_VS = `#version 300 es
precision highp float; precision highp int;
uniform float t,dpr,cs; uniform vec2 S,O,Lx; uniform int shadow; uniform vec3 pg[3]; out vec3 k; out float al; flat out vec4 a;
float h(float n){ return fract(sin(n*78.233+4.7)*43758.5453); }
void main(){
  float f=float(gl_VertexID); a=vec4(h(f+.1),h(f+.2),h(f+.3),h(f+.4)); float e=h(f+.5), g=h(f+.6);
  float ang=a.x*6.2832, sp=pow(a.y,.55)*S.x*(.95+.5*g), dr=2.6+2.2*a.z; float tt=max(t-.03*g,0.);
  float life=.55+.75*a.w; float q=clamp(tt/life,0.,1.);
  vec2 p=O+vec2(cos(ang),sin(ang)*.82)*sp*(1.-exp(-dr*tt))/dr*1.55 + vec2(sin(tt*5.+f),cos(tt*4.+f*1.3))*7.*q;
  float z=sin(q*3.1416)*(.6+1.7*e);                                 // up towards the lens and down again
  float r=mix(1.3,9.5,pow(g,5.))*cs*(1.+z*.75);
  al=step(.001,tt)*(1.-smoothstep(.92,1.,q));
  if(shadow==1){ p-=vec2(Lx.x,-Lx.y)*z*26.*cs; r*=1.25; al*=.26/(1.+z*.8); }
  float ck=h(f+.9); k=pg[ck<.6?0:(ck<.88?1:2)]*(.7+.6*a.z);
  gl_Position=vec4(p.x/S.x*2.-1.,1.-p.y/S.y*2.,0.,1.); gl_PointSize=max(r*2.*dpr,1.5)*step(.001,al);
}`;
const FLY_FS = `#version 300 es
precision highp float; precision highp int; in vec3 k; in float al; flat in vec4 a; uniform vec2 Lx; uniform int shadow; out vec4 o;
void main(){ vec2 v=gl_PointCoord*2.-1.; v.y=-v.y;
  if(shadow==1){ float s=smoothstep(1.,.3,length(v))*al; o=vec4(vec3(.05,.01,.02)*s,s); return; }
  float ang=a.x*6.283,h=.55+dot(v,vec2(cos(ang*3.),sin(ang*3.)))*.3; vec2 n=vec2(-cos(ang*3.),-sin(ang*3.))*.3;
  for(int i=0;i<6;i++){ float kf=float(i), t=ang+kf*1.047+.5*a.y*sin(kf*3.); vec2 d=vec2(cos(t),sin(t)); float s=.9+a.z, hh=(.55+.4*fract(a.w*(kf+3.)*7.)-dot(v,d))*s; if(hh<h){ h=hh; n=d*s; } }
  if(h<=0.) discard; vec3 N=normalize(vec3(n,1.)); float l=max(dot(N,normalize(vec3(Lx,.62))),0.);
  vec3 c=k*(.32+1.35*l); o=vec4(pow(clamp(c,0.,1.),vec3(.4545))*al,al); }`;

const lin = h => [1, 3, 5].map(i => { const c = parseInt(h.substr(i, 2), 16) / 255; return c <= .04045 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4); });

export function createPowder(canvas, opt) {
  const gl = canvas.getContext("webgl2", { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, preserveDrawingBuffer: !!opt.keep, powerPreference: "high-performance" });
  if (!gl || !gl.getExtension("EXT_color_buffer_float") && !gl.getExtension("EXT_color_buffer_half_float")) return null;
  let dead = false;
  const small = opt.small;
  const prog = (vs, fs) => {
    const p = gl.createProgram();
    [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]].forEach(([t, s]) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); gl.attachShader(p, x); p["s" + t] = x; });
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error("powder: " + [gl.VERTEX_SHADER, gl.FRAGMENT_SHADER].map(t => gl.getShaderInfoLog(p["s" + t])).join(" ") + gl.getProgramInfoLog(p));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i), nm = a.name.replace("[0]", ""); u[nm] = gl.getUniformLocation(p, a.name); }
    return { p, u };
  };
  const tex = (w, h, ifmt, fmt, type, filter, wrap) => {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texImage2D(gl.TEXTURE_2D, 0, ifmt, w, h, 0, fmt, type, null);
    for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, filter);
    for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, wrap); return t;
  };
  const fbo = (...ts) => { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f);
    ts.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0)); gl.drawBuffers(ts.map((_, i) => gl.COLOR_ATTACHMENT0 + i)); return f; };
  const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
  const HF = gl.HALF_FLOAT, F16 = gl.RGBA16F, CL = gl.CLAMP_TO_EDGE;

  /* 1. crumbs */
  const cp = prog(CRUMB_VS, CRUMB_FS), crumbs = [];
  [[512, 1024, 340, 5, 22, 1.3], [384, 1024, small ? 3600 : 5200, 2.1, 7.5, 5.1], [192, 512, 7000, .75, 2.3, 9.7]].forEach(([T, res, N, r0, r1, seed]) => {
    const t = tex(res, res, F16, gl.RGBA, HF, gl.NEAREST, gl.REPEAT), f = fbo(t), d = gl.createRenderbuffer();
    gl.bindRenderbuffer(gl.RENDERBUFFER, d); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, res, res);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, d);
    gl.viewport(0, 0, res, res); gl.clearColor(0, 0, 0, 0); gl.clearDepth(1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST); gl.useProgram(cp.p); gl.uniform1f(cp.u.T, T); gl.uniform1f(cp.u.rMin, r0); gl.uniform1f(cp.u.rMax, r1); gl.uniform1f(cp.u.seed, seed);
    gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, N * 4); gl.disable(gl.DEPTH_TEST);
    gl.deleteFramebuffer(f); gl.deleteRenderbuffer(d); crumbs.push(t);
  });

  const sim = prog(VS, SIM_FS), surf = prog(VS, SURF_FS), light = prog(VS, LIGHT_FS), fly = prog(FLY_VS, FLY_FS);
  let W = 0, H = 0, dpr = 1, cs = 1, sw = 0, sh = 0, A = [], cur = 0, gA, gB, gF, photo = [0, 0, 1, 1];
  const tx = tex(2, 2, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, gl.LINEAR, CL);
  let pg = [[1, 0, 0], [1, .5, .3], [.2, 0, .1]], po = pg, blendT = 1;
  const bind = (u, loc, t) => { gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(loc, u); };
  const free = () => { A.forEach(o => { gl.deleteTexture(o.P); gl.deleteTexture(o.F); gl.deleteFramebuffer(o.f); }); [gA, gB].forEach(t => t && gl.deleteTexture(t)); gF && gl.deleteFramebuffer(gF); A = []; };

  function resize(w, h, ratio) {
    free(); W = w; H = h; dpr = ratio; cs = Math.max(.72, Math.min(1.35, w / 1300));
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    const q = small ? 2 : 2.2; sw = Math.round(w / q); sh = Math.round(h / q);
    for (let i = 0; i < 2; i++) { const P = tex(sw, sh, F16, gl.RGBA, HF, gl.LINEAR, CL), F = tex(sw, sh, F16, gl.RGBA, HF, gl.LINEAR, CL); A.push({ P, F, f: fbo(P, F) }); }
    gA = tex(canvas.width, canvas.height, F16, gl.RGBA, HF, gl.NEAREST, CL); gB = tex(canvas.width, canvas.height, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, gl.NEAREST, CL); gF = fbo(gA, gB); cur = 0;
    pass(4, {});
  }
  /* letters: red = the glyphs themselves, green = where powder catches against them */
  function mask(cnv) { gl.bindTexture(gl.TEXTURE_2D, tx); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, cnv); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); }

  function pass(mode, o) {
    const s = A[cur], d = A[1 - cur], u = sim.u;
    gl.useProgram(sim.p); gl.bindFramebuffer(gl.FRAMEBUFFER, d.f); gl.viewport(0, 0, sw, sh); gl.disable(gl.BLEND);
    bind(0, u.P, s.P); bind(1, u.F, s.F); bind(2, u.TX, tx);
    gl.uniform2f(u.S, W, H); gl.uniform1i(u.mode, mode); gl.uniform4fv(u.seg, o.seg || [0, 0, 0, 0]); gl.uniform4fv(u.br, o.br || [1, 1, 0, 0]);
    gl.uniform4fv(u.ph, photo); gl.uniform4fv(u.bu, o.bu || [0, 0, 0, 0]); gl.uniform4fv(u.add, o.add || [1, 0, 0, 0]); gl.uniform1f(u.amount, o.amount == null ? 1 : o.amount);
    gl.drawArrays(gl.TRIANGLES, 0, 3); cur = 1 - cur; dirty = true;
  }

  let dirty = true, burst = null, glint = [0, 0], shine = opt.shine || 1, stroke = 1;
  const Lx = [-.86, .5];
  function draw() {
    const s = A[cur]; gl.disable(gl.BLEND);
    let u = surf.u; gl.useProgram(surf.p); gl.bindFramebuffer(gl.FRAMEBUFFER, gF); gl.viewport(0, 0, canvas.width, canvas.height);
    bind(0, u.P, s.P); bind(1, u.F, s.F); bind(2, u.TX, tx); crumbs.forEach((t, i) => bind(3 + i, u["C" + i], t));
    gl.uniform2f(u.S, W, H); gl.uniform1f(u.dpr, dpr); gl.uniform1f(u.cs, cs); gl.uniform3fv(u.pg, pg.flat()); gl.uniform3fv(u.po, po.flat()); gl.uniform1f(u.sw, blendT * 1.001);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    u = light.u; gl.useProgram(light.p); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, canvas.width, canvas.height);
    bind(0, u.A, gA); bind(1, u.B, gB); bind(2, u.TX, tx); gl.uniform1f(u.dpr, dpr); gl.uniform1f(u.cs, cs); gl.uniform2f(u.S, W, H); gl.uniform2fv(u.Lx, Lx); gl.uniform1f(u.shine, shine); gl.uniform2fv(u.gl, glint);
    let cl = [0, 0, 1, 0];
    if (burst) { const t = burst.t; cl = [burst.x, burst.y, W * (.12 + .75 * (1 - Math.exp(-3.1 * t))), Math.max(0, Math.min(1, t * 14)) * 1.75 * Math.exp(-3.1 * t) * (1 - Math.min(1, t / 1.35))]; }
    gl.uniform4fv(u.cloud, cl); gl.uniform3fv(u.dust, pg[0]);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (burst && burst.t < 1.4) {
      u = fly.u; gl.useProgram(fly.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.uniform1f(u.t, burst.t); gl.uniform1f(u.dpr, dpr); gl.uniform1f(u.cs, cs); gl.uniform2f(u.S, W, H); gl.uniform2f(u.O, burst.x, burst.y); gl.uniform2fv(u.Lx, Lx); gl.uniform3fv(u.pg, pg.flat());
      for (const k of [1, 0]) { gl.uniform1i(u.shadow, k); gl.drawArrays(gl.POINTS, 0, small ? 1100 : 2600); }
      gl.disable(gl.BLEND);
    }
    dirty = false;
  }

  const api = {
    gl, resize, mask, draw,
    photo(r) { photo = r; },
    colours(list, now) { const n = list.map(lin); if (now) { pg = po = n; blendT = 1; } else { po = blendT > .5 ? pg : po; pg = n; blendT = 0; } dirty = true; },
    clear() { pass(4, {}); burst = null; },
    burst(x, y) { burst = { x, y, t: 0 }; dirty = true; },
    /* everything at once, for the still versions */
    settle(x, y) { pass(1, { bu: [x, y, -9, 9] }); burst = null; },
    stroke(x0, y0, x1, y1, r, k, film = .8) { const L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(1, Math.ceil(L / (r * .42)));
      for (let i = 0; i < n; i++) pass(0, { seg: [x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (i + 1) / n], br: [r, k == null ? 1 : k, stroke, film] }); },
    lift() { stroke = (stroke * 1.37 + .73) % 9; },
    puff(x, y, r, w, amt) { pass(2, { seg: [x, y, 0, 0], br: [r, 1, Math.random() * 9, 0], add: [...(w || [1, 0, 0]), 0], amount: amt }); },
    blow(x, y, r) { pass(3, { seg: [x, y, 0, 0], amount: r }); },
    glint(x, y) { glint = [x, y]; dirty = true; },
    /* advance by dt seconds; returns true while something still moves */
    step(dt) {
      if (burst) { const a = burst.t; burst.t += dt; pass(1, { bu: [burst.x, burst.y, a, burst.t] }); if (burst.t > 1.75) burst = null; }
      if (blendT < 1) { blendT = Math.min(1, blendT + dt / .7); dirty = true; }
      if (dirty) draw(); return !!burst || blendT < 1;
    },
    get busy() { return !!burst || blendT < 1 || dirty; },
    destroy() { if (!dead) { dead = true; free(); } }
  };
  return api;
}
export { lin };
