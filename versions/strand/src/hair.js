/* The hair. One WebGL2 context, two passes over the same strands:
   1. a depth map seen from the light (a tenth of the strands, drawn fatter), used for soft self-shadowing and the shadow on the page;
   2. the strands themselves: ribbons a pixel or so wide, opaque, depth-tested and multisampled, so they never need sorting.
   Where the hair goes comes from path.js as one row of samples along its length; the vertex shader lays every strand around it. */

const POS = `
uniform highp sampler2D uP;
uniform vec4 uPtr[3];
uniform float uTime, uWind, uSway;
in vec4 aS; // across, depth, random, random
in vec4 aC; // the clump it belongs to: across, depth, random; and a third random
out vec3 vC;

struct H { vec3 p; vec2 q; float a; float b; vec2 n; };

H hair(int i){
  vec4 A=texelFetch(uP,ivec2(i,0),0), B=texelFetch(uP,ivec2(i,1),0), C=texelFetch(uP,ivec2(i,2),0), D=texelFetch(uP,ivec2(i,3),0);
  vec2 N=B.xy, T=vec2(-B.y,B.x);
  float ph=A.w, w=B.z, d=B.w, wave=C.x, twist=C.y, braid=C.z, split=C.w, loose=D.x, comb=D.y, s=D.z, lr=D.w;
  float r1=aS.z, r2=aS.w, r3=aC.w, rc=aC.z;

  // where in the lock: clumps gather and let go along the length
  vec2 q=aS.xy;
  float g=(.34+.34*sin(s*.0058+rc*37.))*smoothstep(0.,.35,loose);
  q=mix(q,aC.xy,g);
  float n1=sin(s*.0043+rc*41.)+.6*sin(s*.0097+rc*87.);
  float n2=sin(s*.0121+r1*51.)+.6*sin(s*.0263+r2*83.);
  float free=loose*(1.-max(twist,braid)*.6), rim=aS.x*aS.x*aS.x*aS.x;
  q.x+=free*((.05+.07*rim)*n1+(.014+.03*rim)*n2);
  q.y+=free*(.10*sin(s*.0071+rc*63.)+.05*n2);
  // a few that got away
  float fly=smoothstep(.972,1.,r3)*(.12+.75*free)*(1.-.65*clamp(abs(split)/14.,0.,1.));
  q.x+=fly*(.20*sin(s*.0043+r2*70.)+.13*sin(s*.0104+r1*33.)+.03*sin(s*.031+r2*9.))*sin(s*.0023+r1*60.);
  q.y+=fly*(.5+.5*sin(s*.0061+r1*20.));
  // comb lanes
  float lanes=13.; q.x=mix(q.x,(floor(q.x*lanes)+.5)/lanes+.012*(r1-.5),comb*.8);

  float wide=1.+fly*.4;
  // one sheet (or three, once it is parted)
  float k3=aS.x<-.3333?-1.:(aS.x>.3333?1.:0.);
  float a3=(q.x-k3*.6667)*3., b=q.y;
  float round1=sqrt(max(0.,1.-min(1.,q.x*q.x)*.92)), round3=sqrt(max(0.,1.-min(1.,a3*a3)*.92));
  float sp=clamp(abs(split)/14.,0.,1.);
  float body=mix(round1,round3,sp);
  vec2 o=vec2(w*q.x, d*b*body);
  float t=0.;
  // falling free: slow bends the clumps share, never quite together
  float bend=free*(1.-sp*.6)*(1.-clamp(wave/30.,0.,1.)*.8), bp=s*.0086+q.x*1.1+(rc-.5)*2.2;
  o.x+=bend*w*(.085*sin(bp)+.05*sin(s*.0151+rc*6.)); o.y+=bend*26.*cos(bp+.6);
  // waves: the whole sheet swings, and rises where it turns, which is what lights the ridges
  float wp=ph+q.x*.75+(rc-.5)*.7+(r1-.5)*.16;
  o.x+=wave*sin(wp); o.y+=wave*.85*cos(wp+.5);
  float ua=mix(q.x,a3,sp), ub=b;

  // two strands, twisted
  if(twist>.001){
    float k=aS.x<0.?0.:1., a=(q.x+(k<.5?.5:-.5))*2., bb=b*sqrt(max(0.,1.-min(1.,a*a)*.95));
    float th=ph+k*3.14159265;
    float cs=cos(th), sn=sin(th);
    float R=max(0.,w-lr);
    float dth=C.y>0.?A.w:0.;
    // each strand also turns on itself as it goes round
    vec2 l=vec2(a*cs+bb*sn*.8, bb*cs*.8-a*sn)*lr;
    vec2 e=vec2(R*sn+l.x, R*.8*cs+l.y);
    o=mix(o,e,twist); ua=mix(ua,clamp(l.x/lr,-1.,1.),twist); ub=mix(ub,l.y/lr,twist);
    t+=-twist*l.x*cs*.55;
  }
  // three strands, plaited
  if(braid>.001){
    float th=ph+(k3+1.)*2.0943951;
    float sn=sin(th), cs=cos(th);
    float R=max(0.,w-lr), bb=b*round3;
    float slope=R*cs*D.y; slope=R*cs*uPitch(i);
    float inv=1./sqrt(1.+slope*slope);
    vec2 e=vec2(R*sn+a3*lr*mix(1.,inv,.8), d*.62*sin(2.*th)+bb*lr*.72+(1.-a3*a3)*lr*.35);
    o=mix(o,e,braid); ua=mix(ua,a3,braid); ub=mix(ub,bb,braid);
    t+=-braid*a3*lr*slope*inv;
  }
  o*=1.; 
  // air
  float air=loose*uWind;
  o.x+=air*(5.*sin(s*.0052-uTime*.9+q.x*.8)+3.*sin(s*.0113-uTime*1.6+rc*9.))+uSway*loose*(14.+10.*r1)*sin(s*.0035+rc*2.);
  o.y+=air*(6.*sin(s*.0061-uTime*1.1+rc*5.));

  // a parted strand leans with its own path, not the middle one's
  float open=k3*(1.-braid)*(1.-twist), slope3=open*(texelFetch(uP,ivec2(i+1,2),0).w-split+.6667*sp*(texelFetch(uP,ivec2(i+1,1),0).z-w))/max(1.,texelFetch(uP,ivec2(i+1,3),0).z-s);
  slope3*=1.-smoothstep(4.5,8.,w/max(1.,d)); vec2 TL=T+vec2(slope3,0.), NL=normalize(vec2(TL.y,-TL.x)); float hub=open*w*.6667*sp;
  vec2 xy=A.xy+N*hub+NL*(o.x-hub)*wide+T*t+vec2(open*split,0.);
  float z=A.z+o.y;
  // the pointer parts it: top layers most
  float part=0.;
  for(int j=0;j<3;j++){
    vec4 m=uPtr[j]; if(abs(m.z)<.001) continue;
    vec2 e=xy-m.xy; float f=exp(-dot(e,e)/(m.w*m.w))*m.z;
    float side=dot(e,N)+(r1-.5)*8.; side=side/(abs(side)+6.);
    xy+=N*side*f*m.w*.55*(.35+.65*smoothstep(-.6,.8,ub)); z-=f*m.w*.12; part+=f;
  }
  H h; h.p=vec3(xy,z); h.q=q; h.a=ua; h.b=ub; h.n=N; return h;
}`;

const HEAD = `#version 300 es
precision highp float; precision highp int;
uniform vec2 uView; uniform vec3 uL;
float uPitch(int i);
`;
const TAIL = `
float uPitch(int i){ return texelFetch(uP,ivec2(i,4),0).x; }
`;

const VS = HEAD + POS + TAIL + `
uniform highp sampler2D uSh;
uniform float uW, uMix, uEnd, uTip, uGloss, uTint;
uniform vec3 uA[4], uB[4], uAmb;
out float vE;

float occ(vec2 p,float z){
  vec2 c=(p-uL.xy/uL.z*z)/uView; if(c.x<0.||c.x>1.||c.y<0.||c.y>1.) return 0.;
  float m=texture(uSh,vec2(c.x,1.-c.y)).r; float mz=(1.-2.*m)*1000.;
  return clamp(mz-z,0.,90.);
}
void main(){
  int i=gl_VertexID>>1; float side=float(gl_VertexID&1)*2.-1.;
  H h=hair(i), g=hair(i+1);
  vec3 p=h.p, T=normalize(g.p-h.p);
  vec4 D=texelFetch(uP,ivec2(i,3),0); vec4 E=texelFetch(uP,ivec2(i,4),0);
  float r1=aS.z,r2=aS.w,rc=aC.z,r3=aC.w,s=D.z;

  // ends: every strand stops at its own place
  float end=smoothstep(-6.,22.+uTip*.2,uEnd-r1*r1*uTip-s)*smoothstep(0.,40.,s+20.-r2*20.);
  float fly=step(.965,r3);
  float wd=uW*E.y*(.75+.6*r2)*mix(1.,.6,fly)*end;
  vec2 dir=T.xy; float dl=length(dir); dir=dl>1e-4?dir/dl:vec2(0.,1.);
  vec2 pp=p.xy+vec2(dir.y,-dir.x)*side*wd*.5;

  // light: long highlight (white), a second one under it (hair coloured), light through the edges, and shade from the hair above
  vec3 L=uL, V=vec3(0.,0.,1.), Hf=normalize(L+V);
  float ua=clamp(h.a,-1.,1.);
  vec3 Nn=normalize(vec3(h.n*ua*.95,sqrt(1.-ua*ua*.9)+.12));
  Nn=normalize(Nn-T*dot(Nn,T));
  float j=(r1-.5);
  float k=fract(r1*17.3+r2*5.1)-.5; vec3 T1=normalize(T+Nn*(-.07+k*.20+(rc-.5)*.10)), T2=normalize(T+Nn*(.13+k*.34+(rc-.5)*.16));
  float h1=dot(T1,Hf), h2=dot(T2,Hf);
  float s1=pow(max(0.,1.-h1*h1),70.), s2=pow(max(0.,1.-h2*h2),15.);
  float tl=dot(T,L); float dif=sqrt(max(0.,1.-tl*tl));
  float nl=dot(Nn,L); float wrap=clamp(nl*.62+.38,0.,1.);
  float jx=r1*6.283; vec2 o1=vec2(cos(jx),sin(jx))*3.2, o2=vec2(-o1.y,o1.x)*2.1;
  float oc=(occ(p.xy+o1,p.z)+occ(p.xy-o1,p.z)+occ(p.xy+o2,p.z)+occ(p.xy-o2,p.z))*.25;
  float sh=exp(-oc*.085), sh2=exp(-oc*.028);

  float turn=smoothstep(0.,1.,(uMix*1.5-r2*.3-clamp(pp.y/uView.y,0.,1.)*.2-r1*.0)); turn=uMix>=1.?1.:clamp(turn,0.,1.);
  float pick=step(.0001,uMix)*step(1.-turn,r2*.98+.01);
  vec3 c0=mix(uA[0],uB[0],pick),c1=mix(uA[1],uB[1],pick),c2=mix(uA[2],uB[2],pick),c3=mix(uA[3],uB[3],pick);
  float root=clamp(E.z,0.,1.);
  float tone=.47+.30*(rc-.5)+.62*(r2-.5)+(root-.5)*.34+uTint*(aS.x<-.3333?-1.:(aS.x>.3333?1.:0.));
  vec3 base=mix(c0,c1,smoothstep(0.,.55,tone)); base=mix(base,c2,smoothstep(.5,1.05,tone));
  float glint=.30+1.35*pow(fract(r1*7.13+r2*3.7),1.6);
  vec3 col=base*(.05+.50*dif*dif*wrap*sh+.10*sh2);
  col+=base*uAmb*.22*sh2*(.5+.5*Nn.x);
  col+=mix(c3*base*1.45,base,.2)*s2*glint*sh*uGloss;
  col+=mix(c3,vec3(1.),.28)*s1*.40*glint*sh*uGloss;
  // light through thin edges
  float edge=smoothstep(.55,1.,abs(ua)); col+=base*c3*edge*.30*sh2;
  col*=mix(1.,.86+.28*r2,1.);
  vC=col; vE=side;
  gl_Position=vec4(pp/uView*vec2(2.,-2.)+vec2(-1.,1.),-p.z/1000.,1.);
}`;
const FS = `#version 300 es
precision mediump float; in vec3 vC; in float vE; out vec4 o;
void main(){ vec3 c=vC*(1.06-.22*vE*vE); float l=dot(c,vec3(.3,.55,.15)); c=mix(c,vec3(l),smoothstep(.35,1.2,l)*.35); c=c/(1.+max(0.,max(c.r,max(c.g,c.b))-.7)*.6); o=vec4(pow(c,vec3(.4545)),1.); }`;

const SVS = HEAD + POS + TAIL + `
uniform float uW,uEnd,uTip;
void main(){
  int i=gl_VertexID>>1; float side=float(gl_VertexID&1)*2.-1.;
  H h=hair(i), g=hair(i+1); vec2 dir=normalize(g.p.xy-h.p.xy+vec2(0.,1e-4));
  vec4 D=texelFetch(uP,ivec2(i,3),0); float s=D.z;
  float end=step(0.,uEnd-aS.z*aS.z*uTip-s)*step(0.,s);
  vec3 p=h.p; p.xy+=vec2(dir.y,-dir.x)*side*uW*.5*end; p.xy-=uL.xy/uL.z*p.z; vC=vec3(0.);
  gl_Position=vec4(p.xy/uView*vec2(2.,-2.)+vec2(-1.,1.),-p.z/1000.,1.);
}`;
const SFS = `#version 300 es
precision mediump float; void main(){}`;

/* the shadow the hair drops on the page */
const GVS = `#version 300 es
out vec2 v; void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); v=p*.5+.5; gl_Position=vec4(p,.9999,1.); }`;
const GFS = `#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform highp sampler2D uSh; uniform vec2 uView; uniform vec3 uL,uShade; uniform float uDrop;
void main(){
  float a=0.; float r=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)*6.283;
  vec2 c=v+vec2(uL.x,-uL.y)/uL.z*uDrop/uView;
  for(int i=0;i<16;i++){ float f=(float(i)+.5)/16.; float t=r+float(i)*2.39996; vec2 q=c+vec2(cos(t),sin(t))*sqrt(f)*34./uView; a+=texture(uSh,q).r<.999?1.:0.; }
  a=a/16.; a=a*a*(3.-2.*a)*.30; o=vec4(uShade*a,a);
}`;

/* pearls, pins and clips: round-ended rods; a pearl is one with no length */
const CVS = `#version 300 es
precision highp float;
uniform vec2 uView,uOff; uniform vec3 uL; uniform float uShear;
in vec4 aA,aB; in vec4 aM;
out vec2 vP; flat out vec4 vA,vB,vM;
void main(){
  vec2 c=vec2(float(gl_VertexID&1)*2.-1.,float(gl_VertexID>>1)*2.-1.);
  vec3 A=aA.xyz,B=aB.xyz; A.xy+=uOff; B.xy+=uOff;
  if(uShear>.5){A.xy-=uL.xy/uL.z*A.z;B.xy-=uL.xy/uL.z*B.z;}
  vec2 d=B.xy-A.xy; float l=length(d); d=l>.01?d/l:vec2(1.,0.); vec2 n=vec2(-d.y,d.x); float r=max(aA.w,aB.w)+1.5;
  vec2 p=(A.xy+B.xy)*.5+d*c.x*(l*.5+r)+n*c.y*r;
  vP=p; vA=vec4(A,aA.w); vB=vec4(B,aB.w); vM=aM;
  gl_Position=vec4(p/uView*vec2(2.,-2.)+vec2(-1.,1.),0.,1.);
}`;
const CFS = `#version 300 es
precision highp float; in vec2 vP; flat in vec4 vA,vB,vM; out vec4 o; uniform vec3 uL,uHair,uGround,uEnamel; uniform float uShear; uniform highp sampler2D uSh; uniform vec2 uView;
void main(){
  vec2 d=vB.xy-vA.xy; float l2=dot(d,d); float t=l2>.01?clamp(dot(vP-vA.xy,d)/l2,0.,1.):0.;
  vec3 c=mix(vA.xyz,vB.xyz,t); float r=mix(vA.w,vB.w,t); vec2 e=vP-c.xy; float k=dot(e,e)/(r*r);
  float aa=fwidth(sqrt(k)); if(k>1.) discard;
  float flat_=vM.y; float h=sqrt(1.-k); if(flat_>0.) h=min(h,.62)/.62*.55;
  float z=c.z+h*r; gl_FragDepth=clamp(.5-z/2000.,0.,1.);
  if(uShear>.5){o=vec4(1.);return;}
  vec3 n=normalize(vec3(e/r,flat_>0.?max(.02,sqrt(1.-k)*(k<.45?3.:.8)):h));
  vec3 H=normalize(uL+vec3(0.,0.,1.)); float nl=max(0.,dot(n,uL)), nh=max(0.,dot(n,H)), fr=pow(1.-n.z,2.);
  vec2 q=(vP-uL.xy/uL.z*z)/uView; float mz=(1.-2.*texture(uSh,vec2(q.x,1.-q.y)).r)*1000.; float sh=exp(-clamp(mz-z-3.,0.,60.)*.06);
  vec3 col;
  if(vM.x<.5){ // pearl
    vec3 b=mix(vec3(.93,.88,.82),vec3(.96,.93,.95),n.y*-.5+.5); b=mix(b,b*vec3(1.,.93,.90),smoothstep(.2,.9,fr)); b+=vec3(.02,.05,.05)*sin(n.x*5.+n.y*4.+vM.z*6.)*.6;
    col=b*(.34+.74*nl*sh); col=mix(col,uHair*1.1,smoothstep(.1,.95,n.y)*.32); col+=uGround*fr*.32;
    col+=vec3(1.)*(pow(nh,260.)*1.3+pow(nh,18.)*.20)*sh;
  } else if(vM.x<1.5){ // gold
    float q1=n.y*.8-n.x*.45; float m=.5+.5*sin(q1*5.2+1.); col=mix(vec3(.24,.12,.04),vec3(.95,.68,.33),smoothstep(.1,.95,m)*(.35+.65*sh)); col+=vec3(1.,.9,.7)*pow(nh,60.)*sh;
  } else { // enamel clip
    vec3 b=uEnamel; col=b*(.34+.78*nl*sh); col+=vec3(1.)*(pow(nh,120.)*.9+pow(nh,10.)*.10)*sh+uGround*fr*.3;
  }
  col=col/(1.+max(0.,max(col.r,max(col.g,col.b))-.9)*.6);
  float a=smoothstep(0.,aa*1.5,1.-sqrt(k)); a=max(a,.0); o=vec4(pow(col,vec3(.4545))*a,a);
}`;

const lin = h => [1, 3, 5].map(i => Math.pow(parseInt(h.slice(i, i + 2), 16) / 255, 2.2));
const rnd = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

export const SMAX = 1024, ROWS = 5;

export class Hair {
  constructor(canvas, opt = {}) {
    const gl = this.gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true, powerPreference: 'high-performance', failIfMajorPerformanceCaveat: !opt.force, preserveDrawingBuffer: !!opt.keep });
    if (!gl) throw new Error('no webgl2');
    const info = gl.getExtension('WEBGL_debug_renderer_info'), name = String(info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
    if (!opt.force && /swiftshader|llvmpipe|software|basic render/i.test(name)) throw new Error('software rendering');
    this.c = canvas; this.max = opt.count || 20000; this.n = this.max; this.width = opt.width || 1.25;
    const prog = (v, f) => {
      const p = gl.createProgram();
      for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); gl.attachShader(p, o); p['s' + t] = o; }
      gl.bindAttribLocation(p, 0, v === CVS ? 'aA' : 'aS'); gl.bindAttribLocation(p, 1, v === CVS ? 'aB' : 'aC'); if (v === CVS) gl.bindAttribLocation(p, 2, 'aM');
      gl.linkProgram(p); return p;
    };
    this.P = { hair: prog(VS, FS), shadow: prog(SVS, SFS), ground: prog(GVS, GFS), rod: prog(CVS, CFS) };
    for (const k in this.P) {
      const p = this.P[k]; if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(k + ': ' + gl.getShaderInfoLog(p['s' + gl.VERTEX_SHADER]) + gl.getShaderInfoLog(p['s' + gl.FRAGMENT_SHADER]) + gl.getProgramInfoLog(p));
      p.u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i).name; p.u[a.replace('[0]', '')] = gl.getUniformLocation(p, a); }
    }
    // strands, shuffled so that drawing fewer just thins the hair evenly
    const r = rnd(7), N = this.max, data = new Float32Array(N * 8), CX = 38, CY = 4, cl = [];
    for (let i = 0; i < CX * CY; i++) cl.push([((i % CX) + .5 + (r() - .5) * .9) / CX * 2 - 1, ((Math.floor(i / CX)) + .5 + (r() - .5) * .8) / CY * 2 - 1, r()]);
    for (let i = 0; i < N; i++) {
      const x = r() * 2 - 1, y = r() * 2 - 1; let b = 0, bd = 9;
      for (let k = 0; k < cl.length; k++) { const dx = (cl[k][0] - x) * CX * .5, dy = (cl[k][1] - y) * CY * .5, d = dx * dx + dy * dy; if (d < bd) { bd = d; b = k; } }
      data.set([x, y, r(), r(), cl[b][0], cl[b][1], cl[b][2], r()], i * 8);
    }
    this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
    for (const i of [0, 1]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, i * 16); gl.vertexAttribDivisor(i, 1); }
    this.rodVao = gl.createVertexArray(); gl.bindVertexArray(this.rodVao); this.rodBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.rodBuf);
    for (const i of [0, 1, 2]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 48, i * 16); gl.vertexAttribDivisor(i, 1); }
    this.empty = gl.createVertexArray(); this.rods = 0;
    const tex = (f) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return t; };
    this.pt = tex(); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, SMAX, ROWS);
    this.buf = new Float32Array(SMAX * ROWS * 4);
    this.st = tex(); this.fb = gl.createFramebuffer();
    this.light = (() => { const v = [-.42, -.34, .84], l = Math.hypot(...v); return v.map(x => x / l); })();
    this.mix = 1; this.tip = 260; this.end = 1e9; this.time = 0; this.wind = 1; this.sway = 0; this.gloss = 1; this.tint = 0; this.ptr = new Float32Array(12); this.shadow = 1; this.enamel = lin('#8FB9C4');
  }
  shade(a, b, ground) { const f = s => new Float32Array([s.root, s.mid, s.tip, s.shine].flatMap(lin)); this.a = f(a); this.b = f(b); this.amb = lin(ground); this.hc = lin(b.mid); this.sd = lin(b.root).map(x => Math.pow(x * .5, .4545)); }
  size(w, h, dpr) {
    const gl = this.gl; this.w = w; this.h = h; this.c.width = Math.round(w * dpr); this.c.height = Math.round(h * dpr);
    this.sw = Math.max(64, Math.round(w * .6)); this.shh = Math.max(64, Math.round(h * .6));
    gl.bindTexture(gl.TEXTURE_2D, this.st); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, this.sw, this.shh, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.st, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  setRods(list) { const gl = this.gl; this.rods = list.length; if (!list.length) return; gl.bindBuffer(gl.ARRAY_BUFFER, this.rodBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(list.flat()), gl.DYNAMIC_DRAW); }
  /* S samples are already in this.buf */
  draw(S, off = [0, 0]) {
    const gl = this.gl, P = this.P; gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.pt); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, SMAX, ROWS, gl.RGBA, gl.FLOAT, this.buf);
    const common = p => { const u = p.u; gl.useProgram(p); gl.uniform1i(u.uP, 0); gl.uniform2f(u.uView, this.w, this.h); gl.uniform3fv(u.uL, this.light); gl.uniform4fv(u.uPtr, this.ptr); gl.uniform1f(u.uTime, this.time); gl.uniform1f(u.uWind, this.wind); gl.uniform1f(u.uSway, this.sway); gl.uniform1f(u.uEnd, this.end); gl.uniform1f(u.uTip, this.tip); };
    const verts = Math.max(0, (S - 1) * 2);
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.viewport(0, 0, this.sw, this.shh); gl.clearDepth(1); gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, null);
    const rods = sh => { if (!this.rods) return; const p = P.rod, u = p.u; gl.useProgram(p); gl.uniform2f(u.uView, this.w, this.h); gl.uniform2f(u.uOff, off[0], off[1]); gl.uniform3fv(u.uL, this.light); gl.uniform1f(u.uShear, sh); gl.uniform1i(u.uSh, 1); gl.uniform3fv(u.uHair, this.hc); gl.uniform3fv(u.uGround, this.amb); gl.uniform3fv(u.uEnamel, this.enamel); gl.bindVertexArray(this.rodVao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, this.rods); };
    if (verts) { common(P.shadow); gl.uniform1f(P.shadow.u.uW, Math.max(2.6, 3.2)); gl.bindVertexArray(this.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, verts, Math.floor(this.n / 9)); }
    rods(1);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.c.width, this.c.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.bindTexture(gl.TEXTURE_2D, this.st);
    if (this.shadow) { const p = P.ground; gl.useProgram(p); gl.uniform1i(p.u.uSh, 1); gl.uniform2f(p.u.uView, this.w, this.h); gl.uniform3fv(p.u.uL, this.light); gl.uniform3fv(p.u.uShade, this.sd); gl.uniform1f(p.u.uDrop, 46); gl.depthMask(false); gl.bindVertexArray(this.empty); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.depthMask(true); }
    if (verts) {
      const p = P.hair, u = p.u; common(p); gl.uniform1i(u.uSh, 1); gl.uniform1f(u.uW, this.width * Math.pow(this.max / this.n, .55)); gl.uniform1f(u.uMix, this.mix); gl.uniform1f(u.uGloss, this.gloss); gl.uniform1f(u.uTint, this.tint);
      gl.uniform3fv(u.uA, this.a); gl.uniform3fv(u.uB, this.b); gl.uniform3fv(u.uAmb, this.amb);
      gl.bindVertexArray(this.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, verts, this.n);
    }
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); rods(0); gl.disable(gl.BLEND);
  }
}
