(()=>{var ce=`#version 300 es
void main(){ vec2 p = vec2((gl_VertexID<<1)&2, gl_VertexID&2); gl_Position = vec4(p*2.-1.,0.,1.); }`,fe=`
float h1(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }`,pe=`#version 300 es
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
}`,ue=`#version 300 es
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
}`,de=`#version 300 es
precision highp float; precision highp int;
uniform sampler2D P,F,TX; uniform vec2 S; uniform int mode; uniform vec4 seg; uniform vec4 br; /* radius, strength, seed, lift */
uniform vec4 ph; uniform vec4 bu; /* origin, t0, t1 */ uniform vec4 add; uniform float amount;
layout(location=0) out vec4 oP; layout(location=1) out vec4 oF;
${fe}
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
}`,he=`#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D P,F,TX,C0,C1,C2; uniform vec2 S; uniform float dpr,cs; uniform vec3 pg[3],po[3]; uniform float sw;
layout(location=0) out vec4 oA; layout(location=1) out vec4 oB;
${fe}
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
  #define LAYER(TEX,T,OX,ROT,COV,LIFT,GR) t=texture(TEX,(ROT*p/cs+OX)/T); if(t.z>0.){ c=p+(t.xy*ROT)*cs; q=texture(P,sm(c)); COV; vec4 m=texture(TX,sm(c)); cov*=(1.-.93*m.r)*step(m.b,.5);     if(t.w<cov){ h=base*LIFT+t.z*cs+GR; if(h>H){ H=h; K=pick(q,t.w)*(.80+.42*fract(t.w*331.)); A=1.; g=fract(t.w*97.); pw=1.; } } }
  LAYER(C2,192.,vec2(31.,77.),mat2(1.),cov=1.15*smoothstep(.0,.55,q.a),.95,0.)
  LAYER(C1,384.,vec2(11.,5.),mat2(.8,.6,-.6,.8),cov=.9*smoothstep(.12,1.05,q.a),.9,gn*.45*cs)
  LAYER(C0,512.,vec2(90.,40.),mat2(.96,-.28,.28,.96),cov=.55*smoothstep(.6,1.6,q.a),.8,(gn*1.5-pit*2.2)*cs)
  oA=vec4(K,H); oB=vec4(A,g,pw,1.);
}`,me=`#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D A,B,TX; uniform float dpr,cs; uniform vec2 S,Lx; uniform float shine; uniform vec4 cloud; uniform vec3 dust; uniform vec2 gl; out vec4 o;
${fe}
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
}`,ve=`#version 300 es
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
}`,ge=`#version 300 es
precision highp float; precision highp int; in vec3 k; in float al; flat in vec4 a; uniform vec2 Lx; uniform int shadow; out vec4 o;
void main(){ vec2 v=gl_PointCoord*2.-1.; v.y=-v.y;
  if(shadow==1){ float s=smoothstep(1.,.3,length(v))*al; o=vec4(vec3(.05,.01,.02)*s,s); return; }
  float ang=a.x*6.283,h=.55+dot(v,vec2(cos(ang*3.),sin(ang*3.)))*.3; vec2 n=vec2(-cos(ang*3.),-sin(ang*3.))*.3;
  for(int i=0;i<6;i++){ float kf=float(i), t=ang+kf*1.047+.5*a.y*sin(kf*3.); vec2 d=vec2(cos(t),sin(t)); float s=.9+a.z, hh=(.55+.4*fract(a.w*(kf+3.)*7.)-dot(v,d))*s; if(hh<h){ h=hh; n=d*s; } }
  if(h<=0.) discard; vec3 N=normalize(vec3(n,1.)); float l=max(dot(N,normalize(vec3(Lx,.62))),0.);
  vec3 c=k*(.32+1.35*l); o=vec4(pow(clamp(c,0.,1.),vec3(.4545))*al,al); }`,xe=v=>[1,3,5].map(q=>{let e=parseInt(v.substr(q,2),16)/255;return e<=.04045?e/12.92:Math.pow((e+.055)/1.055,2.4)});function le(v,q){let e=v.getContext("webgl2",{alpha:!0,premultipliedAlpha:!0,antialias:!1,depth:!1,preserveDrawingBuffer:!!q.keep,powerPreference:"high-performance"});if(!e||!e.getExtension("EXT_color_buffer_float")&&!e.getExtension("EXT_color_buffer_half_float"))return null;let re=!1,V=q.small,y=(n,o)=>{let i=e.createProgram();if([[e.VERTEX_SHADER,n],[e.FRAGMENT_SHADER,o]].forEach(([d,S])=>{let A=e.createShader(d);e.shaderSource(A,S),e.compileShader(A),e.attachShader(i,A),i["s"+d]=A}),e.linkProgram(i),!e.getProgramParameter(i,e.LINK_STATUS))throw new Error("powder: "+[e.VERTEX_SHADER,e.FRAGMENT_SHADER].map(d=>e.getShaderInfoLog(i["s"+d])).join(" ")+e.getProgramInfoLog(i));let c={},f=e.getProgramParameter(i,e.ACTIVE_UNIFORMS);for(let d=0;d<f;d++){let S=e.getActiveUniform(i,d),A=S.name.replace("[0]","");c[A]=e.getUniformLocation(i,S.name)}return{p:i,u:c}},X=(n,o,i,c,f,d,S)=>{let A=e.createTexture();e.bindTexture(e.TEXTURE_2D,A),e.texImage2D(e.TEXTURE_2D,0,i,n,o,0,c,f,null);for(let _ of[e.TEXTURE_MIN_FILTER,e.TEXTURE_MAG_FILTER])e.texParameteri(e.TEXTURE_2D,_,d);for(let _ of[e.TEXTURE_WRAP_S,e.TEXTURE_WRAP_T])e.texParameteri(e.TEXTURE_2D,_,S);return A},p=(...n)=>{let o=e.createFramebuffer();return e.bindFramebuffer(e.FRAMEBUFFER,o),n.forEach((i,c)=>e.framebufferTexture2D(e.FRAMEBUFFER,e.COLOR_ATTACHMENT0+c,e.TEXTURE_2D,i,0)),e.drawBuffers(n.map((i,c)=>e.COLOR_ATTACHMENT0+c)),o},ae=e.createVertexArray();e.bindVertexArray(ae);let U=e.HALF_FLOAT,K=e.RGBA16F,w=e.CLAMP_TO_EDGE,E=y(pe,ue),M=[];[[512,1024,340,5,22,1.3],[384,1024,V?3600:5200,2.1,7.5,5.1],[192,512,7e3,.75,2.3,9.7]].forEach(([n,o,i,c,f,d])=>{let S=X(o,o,K,e.RGBA,U,e.NEAREST,e.REPEAT),A=p(S),_=e.createRenderbuffer();e.bindRenderbuffer(e.RENDERBUFFER,_),e.renderbufferStorage(e.RENDERBUFFER,e.DEPTH_COMPONENT24,o,o),e.framebufferRenderbuffer(e.FRAMEBUFFER,e.DEPTH_ATTACHMENT,e.RENDERBUFFER,_),e.viewport(0,0,o,o),e.clearColor(0,0,0,0),e.clearDepth(1),e.clear(e.COLOR_BUFFER_BIT|e.DEPTH_BUFFER_BIT),e.enable(e.DEPTH_TEST),e.useProgram(E.p),e.uniform1f(E.u.T,n),e.uniform1f(E.u.rMin,c),e.uniform1f(E.u.rMax,f),e.uniform1f(E.u.seed,d),e.drawArraysInstanced(e.TRIANGLE_STRIP,0,4,i*4),e.disable(e.DEPTH_TEST),e.deleteFramebuffer(A),e.deleteRenderbuffer(_),M.push(S)});let L=y(ce,de),Y=y(ce,he),k=y(ce,me),W=y(ve,ge),R=0,H=0,D=1,$=1,j=0,C=0,z=[],N=0,J,P,O,I=[0,0,1,1],G=X(2,2,e.RGBA8,e.RGBA,e.UNSIGNED_BYTE,e.LINEAR,w),B=[[1,0,0],[1,.5,.3],[.2,0,.1]],Q=B,g=1,b=(n,o,i)=>{e.activeTexture(e.TEXTURE0+n),e.bindTexture(e.TEXTURE_2D,i),e.uniform1i(o,n)},Z=()=>{z.forEach(n=>{e.deleteTexture(n.P),e.deleteTexture(n.F),e.deleteFramebuffer(n.f)}),[J,P].forEach(n=>n&&e.deleteTexture(n)),O&&e.deleteFramebuffer(O),z=[]};function se(n,o,i){Z(),R=n,H=o,D=i,$=Math.max(.72,Math.min(1.35,n/1300)),v.width=Math.round(n*D),v.height=Math.round(o*D);let c=V?2:2.2;j=Math.round(n/c),C=Math.round(o/c);for(let f=0;f<2;f++){let d=X(j,C,K,e.RGBA,U,e.LINEAR,w),S=X(j,C,K,e.RGBA,U,e.LINEAR,w);z.push({P:d,F:S,f:p(d,S)})}J=X(v.width,v.height,K,e.RGBA,U,e.NEAREST,w),P=X(v.width,v.height,e.RGBA8,e.RGBA,e.UNSIGNED_BYTE,e.NEAREST,w),O=p(J,P),N=0,r(4,{})}function ne(n){e.bindTexture(e.TEXTURE_2D,G),e.pixelStorei(e.UNPACK_FLIP_Y_WEBGL,!0),e.texImage2D(e.TEXTURE_2D,0,e.RGBA8,e.RGBA,e.UNSIGNED_BYTE,n),e.pixelStorei(e.UNPACK_FLIP_Y_WEBGL,!1)}function r(n,o){let i=z[N],c=z[1-N],f=L.u;e.useProgram(L.p),e.bindFramebuffer(e.FRAMEBUFFER,c.f),e.viewport(0,0,j,C),e.disable(e.BLEND),b(0,f.P,i.P),b(1,f.F,i.F),b(2,f.TX,G),e.uniform2f(f.S,R,H),e.uniform1i(f.mode,n),e.uniform4fv(f.seg,o.seg||[0,0,0,0]),e.uniform4fv(f.br,o.br||[1,1,0,0]),e.uniform4fv(f.ph,I),e.uniform4fv(f.bu,o.bu||[0,0,0,0]),e.uniform4fv(f.add,o.add||[1,0,0,0]),e.uniform1f(f.amount,o.amount==null?1:o.amount),e.drawArrays(e.TRIANGLES,0,3),N=1-N,a=!0}let a=!0,t=null,u=[0,0],x=q.shine||1,m=1,s=[-.86,.5];function l(){let n=z[N];e.disable(e.BLEND);let o=Y.u;e.useProgram(Y.p),e.bindFramebuffer(e.FRAMEBUFFER,O),e.viewport(0,0,v.width,v.height),b(0,o.P,n.P),b(1,o.F,n.F),b(2,o.TX,G),M.forEach((c,f)=>b(3+f,o["C"+f],c)),e.uniform2f(o.S,R,H),e.uniform1f(o.dpr,D),e.uniform1f(o.cs,$),e.uniform3fv(o.pg,B.flat()),e.uniform3fv(o.po,Q.flat()),e.uniform1f(o.sw,g*1.001),e.drawArrays(e.TRIANGLES,0,3),o=k.u,e.useProgram(k.p),e.bindFramebuffer(e.FRAMEBUFFER,null),e.viewport(0,0,v.width,v.height),b(0,o.A,J),b(1,o.B,P),b(2,o.TX,G),e.uniform1f(o.dpr,D),e.uniform1f(o.cs,$),e.uniform2f(o.S,R,H),e.uniform2fv(o.Lx,s),e.uniform1f(o.shine,x),e.uniform2fv(o.gl,u);let i=[0,0,1,0];if(t){let c=t.t;i=[t.x,t.y,R*(.12+.75*(1-Math.exp(-3.1*c))),Math.max(0,Math.min(1,c*14))*1.75*Math.exp(-3.1*c)*(1-Math.min(1,c/1.35))]}if(e.uniform4fv(o.cloud,i),e.uniform3fv(o.dust,B[0]),e.drawArrays(e.TRIANGLES,0,3),t&&t.t<1.4){o=W.u,e.useProgram(W.p),e.enable(e.BLEND),e.blendFunc(e.ONE,e.ONE_MINUS_SRC_ALPHA),e.uniform1f(o.t,t.t),e.uniform1f(o.dpr,D),e.uniform1f(o.cs,$),e.uniform2f(o.S,R,H),e.uniform2f(o.O,t.x,t.y),e.uniform2fv(o.Lx,s),e.uniform3fv(o.pg,B.flat());for(let c of[1,0])e.uniform1i(o.shadow,c),e.drawArrays(e.POINTS,0,V?1100:2600);e.disable(e.BLEND)}a=!1}return{gl:e,resize:se,mask:ne,draw:l,photo(n){I=n},colours(n,o){let i=n.map(xe);o?(B=Q=i,g=1):(Q=g>.5?B:Q,B=i,g=0),a=!0},clear(){r(4,{}),t=null},burst(n,o){t={x:n,y:o,t:0},a=!0},settle(n,o){r(1,{bu:[n,o,-9,9]}),t=null},stroke(n,o,i,c,f,d,S=.8){let A=Math.hypot(i-n,c-o),_=Math.max(1,Math.ceil(A/(f*.42)));for(let ee=0;ee<_;ee++)r(0,{seg:[n+(i-n)*ee/_,o+(c-o)*ee/_,n+(i-n)*(ee+1)/_,o+(c-o)*(ee+1)/_],br:[f,d??1,m,S]})},lift(){m=(m*1.37+.73)%9},puff(n,o,i,c,f){r(2,{seg:[n,o,0,0],br:[i,1,Math.random()*9,0],add:[...c||[1,0,0],0],amount:f})},blow(n,o,i){r(3,{seg:[n,o,0,0],amount:i})},glint(n,o){u=[n,o],a=!0},step(n){if(t){let o=t.t;t.t+=n,r(1,{bu:[t.x,t.y,o,t.t]}),t.t>1.75&&(t=null)}return g<1&&(g=Math.min(1,g+n/.7),a=!0),a&&l(),!!t||g<1},get busy(){return!!t||g<1||a},destroy(){re||(re=!0,Z())}}}var F=document,oe=window,ie=F.documentElement,T=F.querySelector("[data-powder]"),te=oe.matchMedia("(prefers-reduced-motion: reduce)").matches,be=navigator.connection&&navigator.connection.saveData;T&&!be&&we();function we(){let v=T.querySelector("canvas"),q=T.querySelector("[data-powder-photo]"),e=[...T.querySelectorAll("[data-letter]")],re=[...T.querySelectorAll("[data-clear]")],V=T.dataset.powder==="graphite",y=oe.innerWidth<760,X=y?1.5:1.75,p;try{p=le(v,{small:y,shine:V?.35:1,keep:/[?&]grab/.test(location.search)})}catch(r){/[?&]debug/.test(location.search)&&console.warn(r),p=null}let ae=()=>{ie.classList.add("powder-off"),ie.classList.remove("powder-on");let r=F.querySelector("[data-dust]");r&&(r.hidden=!0)};if(!p){ae();return}v.addEventListener("webglcontextlost",()=>{ae(),v.hidden=!0});let U=r=>getComputedStyle(ie).getPropertyValue(r).trim(),K=r=>p.colours(V?["#4d4e55","#74767e","#1a1a1e"]:[U("--p1"),U("--p2"),U("--p3")],r),w,E,M,L,Y=!0,k=0,W=0,R=[],H=r=>[r.left-M.left,r.top-M.top,r.width,r.height];function D(){let r=F.createElement("canvas"),a=.5;r.width=Math.ceil(w*a),r.height=Math.ceil(E*a);let t=r.getContext("2d");t.fillStyle="#000",t.fillRect(0,0,r.width,r.height),t.globalCompositeOperation="lighter";let u=[];e.forEach(s=>{let l=getComputedStyle(s),h=`${l.fontWeight} ${parseFloat(l.fontSize)*a}px ${l.fontFamily}`;t.font=h;let n=t.measureText("M").fontBoundingBoxAscent,o=F.createTreeWalker(s,NodeFilter.SHOW_TEXT),i;for(;i=o.nextNode();)for(let c=0;c<i.data.length;c++){if(!i.data[c].trim())continue;let f=F.createRange();f.setStart(i,c),f.setEnd(i,c+1);let d=f.getBoundingClientRect();u.push([h,i.data[c],(d.left-M.left)*a,(d.top-M.top)*a+n,parseFloat(l.fontSize),s.classList.contains("mid")])}});let x=4e3,m=u.filter(s=>!s[5]&&s[4]>(y?80:120));t.fillStyle="#000",t.shadowColor="#0f0",m.forEach(s=>{t.font=s[0],t.shadowBlur=s[4]*.055,t.shadowOffsetX=x+s[4]*.028,t.shadowOffsetY=-s[4]*.03,t.fillText(s[1],s[2]-x,s[3])}),t.shadowColor="transparent",t.shadowBlur=0,t.shadowOffsetX=t.shadowOffsetY=0,t.globalCompositeOperation="multiply",t.fillStyle="#f0f",u.forEach(s=>{t.font=s[0],t.fillText(s[1],s[2],s[3])}),t.globalCompositeOperation="lighter",t.fillStyle="#f00",u.forEach(s=>{t.font=s[0],t.fillText(s[1],s[2],s[3]),(s[5]||s[4]<=(y?80:120))&&(t.strokeStyle="#f00",t.lineWidth=s[4]*.09*a,t.lineJoin="round",t.strokeText(s[1],s[2],s[3]))}),re.forEach(s=>{let l=H(s.getBoundingClientRect());t.fillStyle="#f0f";let h=y?-14:8;y||(t.shadowColor="#f0f",t.shadowBlur=34*a,t.shadowOffsetX=x,t.fillRect((l[0]-12)*a-x,(l[1]-h)*a,(l[2]+24)*a,(l[3]+h+8)*a),t.shadowColor="transparent",t.shadowBlur=t.shadowOffsetX=0),t.fillRect((l[0]-12)*a,(l[1]-h)*a,(l[2]+24)*a,(l[3]+h+8)*a)}),p.mask(r)}function $(){M=T.getBoundingClientRect(),w=Math.round(M.width),E=Math.round(M.height),L=q?H(q.getBoundingClientRect()):[0,0,w,E],p.resize(w,E,Math.min(oe.devicePixelRatio||1,X)),p.photo(L),D()}let j=()=>{let[r,a,t,u]=L,x=Math.min(t,u)*.15,m=(l,h)=>[r+t*l,a+u*h];return(T.dataset.strokes||"").split("|").map(l=>l.trim().split(/\s+/).map(h=>m(...h.split(",").map(Number)))).filter(l=>l.length>1).map(l=>({pts:l,r:x}))},C=(r,a)=>{let t=r.length-1,u=Math.min(a,.9999)*t,x=Math.floor(u),m=u-x,s=i=>r[Math.max(0,Math.min(t,i))],l=s(x-1),h=s(x),n=s(x+1),o=s(x+2);return[0,1].map(i=>.5*(2*h[i]+(n[i]-l[i])*m+(2*l[i]-5*h[i]+4*n[i]-o[i])*m*m+(3*h[i]-l[i]-3*n[i]+o[i])*m*m*m))};function z(r){if(!R.length)return!1;let a=R[0];if(a.wait>0)return a.wait-=r,!0;let t=a.t,u=Math.min(1,t+r/a.dur);a.t=u;let x=s=>s<.5?2*s*s:1-Math.pow(-2*s+2,2)/2,m=Math.max(1,Math.ceil((u-t)*26));for(let s=0;s<m;s++){let l=C(a.pts,x(t+(u-t)*s/m)),h=C(a.pts,x(t+(u-t)*(s+1)/m));p.stroke(l[0],l[1],h[0],h[1],a.r,1,.12)}return u>=1&&(R.shift(),p.lift()),!0}let N=(r,a)=>{R=j().map((t,u)=>({...t,t:0,wait:u?.02:r,dur:a}))};function J(r){k=0;let a=Math.min(.04,W?(r-W)/1e3:.016);W=r;let t=z(a),u=p.step(a);(t||u)&&Y&&!F.hidden?k=requestAnimationFrame(J):W=0}let P=()=>{!k&&Y&&!F.hidden&&(k=requestAnimationFrame(J))},O=()=>L[3]>E*.8?[L[0]+L[2]*.1,E*.62]:[w*.5,L[1]+L[3]*.35];function I(){p.settle(...O()),j().forEach(r=>{for(let a=0;a<40;a++)p.stroke(...C(r.pts,a/40),...C(r.pts,(a+1)/40),r.r,1,.12);p.lift()}),p.step(0)}function G(r,a){let t=O();p.burst(r??t[0],a??t[1]),N(1.02,.85),P()}$(),K(!0),te?I():G(),ie.classList.add("powder-on"),F.fonts&&F.fonts.ready.then(()=>{D(),te&&I()});let B,Q=w;oe.addEventListener("resize",()=>{clearTimeout(B),B=setTimeout(()=>{let r=T.getBoundingClientRect();if(Math.round(r.width)===w&&Math.round(r.height)===E)return;let a=Math.round(r.width)!==Q;Q=Math.round(r.width),!(!a&&y)&&(R=[],$(),I())},180)}),new IntersectionObserver(r=>{Y=r[0].isIntersecting,Y&&(p.busy||R.length)&&P()}).observe(T),F.addEventListener("visibilitychange",()=>{!F.hidden&&(p.busy||R.length)&&P()});let g=null,b,Z=null,se=y?34:46,ne=r=>{let a=T.getBoundingClientRect();return[r.clientX-a.left,r.clientY-a.top]};T.addEventListener("pointermove",r=>{if(r.pointerType!=="mouse"&&r.pointerId!==Z)return;let[a,t]=ne(r);if(g==null){g=a,b=t;return}let u=Math.hypot(a-g,t-b);u<3||(u<500&&p.stroke(g,b,a,t,se*(1+Math.min(.5,u/160)),r.buttons?1:.8),g=a,b=t,r.pointerType==="mouse"&&p.glint((a/w-.5)*.5,(.5-t/E)*.5),P())},{passive:!0}),T.addEventListener("pointerdown",r=>{r.pointerType!=="mouse"&&(Z=r.pointerId,[g,b]=ne(r))}),["pointerup","pointercancel","pointerleave"].forEach(r=>T.addEventListener(r,a=>{a.pointerType==="mouse"&&r!=="pointerleave"||(Z=g=null,p.lift())})),F.addEventListener("mdg:shade",r=>{if(V)return;let a=r.detail&&r.detail.from;if(K(te),te){I();return}if(a){let t=T.getBoundingClientRect();G(Math.max(0,Math.min(w,a[0]-t.left)),Math.max(0,Math.min(E,a[1]-t.top)))}else P()}),F.addEventListener("mdg:dust",()=>{te?I():G()}),oe.__pigment={P:p,stop(){cancelAnimationFrame(k),k=1},play(r,a=30){for(let t=0;t<r*a;t++)z(1/a),p.step(1/a);p.draw(),p.gl.finish()},burst:()=>{let r=O();p.clear(),p.burst(...r),N(1.02,.85)},rest:I,idle:()=>!k}}})();
