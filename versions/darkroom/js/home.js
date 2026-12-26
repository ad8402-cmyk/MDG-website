(()=>{var z=`#version 300 es
precision highp float; layout(location=0) in vec2 p; out vec2 uv; void main(){ uv=p*.5+.5; gl_Position=vec4(p,0.,1.); }`,Q=`#version 300 es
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
}`,Z=`#version 300 es
precision highp float; layout(location=0) in vec2 p; uniform sampler2D S; uniform vec2 px; uniform float bend; uniform vec2 half_; out vec2 a; out vec2 b;
void main(){ vec2 uv=p; float l=textureLod(S,uv-vec2(px.x*1.5,0.),0.).r, r=textureLod(S,uv+vec2(px.x*1.5,0.),0.).r, d=textureLod(S,uv-vec2(0.,px.y*1.5),0.).r, u=textureLod(S,uv+vec2(0.,px.y*1.5),0.).r;
  vec2 g=vec2((r-l)/(3.*px.x*2.*half_.x),(u-d)/(3.*px.y*2.*half_.y));
  a=(uv-.5)*2.*half_; b=a-g*bend; gl_Position=vec4(b/half_*.96,0.,1.); }`,tt=`#version 300 es
precision highp float; in vec2 a; in vec2 b; out vec4 o; void main(){ float A=length(dFdx(a))*length(dFdy(a)); float B=length(dFdx(b))*length(dFdy(b)); o=vec4(min(A/max(B,1e-9),9.),0.,0.,1.); }`,et=`#version 300 es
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
}`;function D(o,e,r){let t=o.createProgram();for(let[f,n]of[[o.VERTEX_SHADER,e],[o.FRAGMENT_SHADER,r]]){let s=o.createShader(f);if(o.shaderSource(s,n),o.compileShader(s),o.attachShader(t,s),!o.getShaderParameter(s,o.COMPILE_STATUS)&&!o.isContextLost())throw new Error(o.getShaderInfoLog(s))}o.linkProgram(t);let i={},c=o.getProgramParameter(t,o.ACTIVE_UNIFORMS);for(let f=0;f<c;f++){let n=o.getActiveUniform(t,f);i[n.name]=o.getUniformLocation(t,n.name)}return{p:t,u:i}}var M=class{constructor(e,r){let t=this.gl=e.getContext("webgl2",{antialias:!1,alpha:!1,powerPreference:"high-performance"});if(!t)throw new Error("no webgl2");if(!t.getExtension("EXT_color_buffer_float")&&!t.getExtension("EXT_color_buffer_half_float"))throw new Error("no float buffers");this.canvas=e,this.time=0,this.dev=.3,this.white=0,this.burst=0,this.drops=[],this.paper=[.945,.957,.961],this.sim=D(t,z,Q),this.cau=D(t,Z,tt),this.fin=D(t,z,et),this.quad=t.createVertexArray(),t.bindVertexArray(this.quad),t.bindBuffer(t.ARRAY_BUFFER,t.createBuffer()),t.bufferData(t.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),t.STATIC_DRAW),t.enableVertexAttribArray(0),t.vertexAttribPointer(0,2,t.FLOAT,!1,0,0),this.photo=t.createTexture(),t.bindTexture(t.TEXTURE_2D,this.photo),t.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,!0),t.texImage2D(t.TEXTURE_2D,0,t.SRGB8_ALPHA8,t.RGBA,t.UNSIGNED_BYTE,r),t.generateMipmap(t.TEXTURE_2D),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_MIN_FILTER,t.LINEAR_MIPMAP_LINEAR),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_S,t.CLAMP_TO_EDGE),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_T,t.CLAMP_TO_EDGE),t.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,!1)}target(e,r,t){let i=this.gl,c=i.createTexture();i.bindTexture(i.TEXTURE_2D,c),i.texImage2D(i.TEXTURE_2D,0,i.RGBA16F,e,r,0,i.RGBA,i.HALF_FLOAT,null);for(let n of[i.TEXTURE_MIN_FILTER,i.TEXTURE_MAG_FILTER])i.texParameteri(i.TEXTURE_2D,n,i.LINEAR);for(let n of[i.TEXTURE_WRAP_S,i.TEXTURE_WRAP_T])i.texParameteri(i.TEXTURE_2D,n,i.CLAMP_TO_EDGE);let f=i.createFramebuffer();return i.bindFramebuffer(i.FRAMEBUFFER,f),i.framebufferTexture2D(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,c,0),i.clearColor(0,0,0,0),i.clear(i.COLOR_BUFFER_BIT),{t:c,f,w:e,h:r}}layout(e,r,t,i,c,f){this.canvas.width=Math.round(e*t),this.canvas.height=Math.round(r*t);let n=this.aspect=e/r,s=this.L={};if(s.headY=.5-(f||60)/r,n>1.05){let l=n/2,d=n-(c||e*.5)/r-.05,w=Math.min(.43,n*.27,d/1.41/1.17),y=w*.705;s.half=[y+.4,.535],s.textX=(c||e*.5)/r-l,s.tray=[l-y-.115,-.075],s.rot=-.075,s.print=[-.02,.02],s.printHalf=[y,w],s.printRot=.125,s.side=1}else{let l=64/r,d=(i||r*.55)/r-.012,w=Math.max(.12,Math.min((d-l)/2,n*.44/.705)),y=w*.705,J=.5-(l+d)/2;s.half=[n*.6,.6],s.tray=[n*.13,-.105],s.rot=-.055,s.print=[-n*.13-n*.015,J+.105],s.printHalf=[y,w],s.printRot=.1,s.side=-1,s.textY=.5-d}let h=Math.round(Math.sqrt(62e3*s.half[0]/s.half[1])),p=Math.round(62e3/h);if(!this.A||Math.abs(this.A.h-p)>8||Math.abs(this.A.w-h)>8){let l=this.gl;for(let d of[this.A,this.B,this.C])d&&(l.deleteTexture(d.t),l.deleteFramebuffer(d.f));this.A=this.target(h,p),this.B=this.target(h,p),this.C=this.target(Math.round(h*1.5),Math.round(p*1.5)),this.mesh(Math.round(h*.8),Math.round(p*.8))}}mesh(e,r){let t=this.gl,i=new Float32Array((e+1)*(r+1)*2),c=new Uint32Array(e*r*6),f=0;for(let n=0;n<=r;n++)for(let s=0;s<=e;s++)i[f++]=s/e,i[f++]=n/r;f=0;for(let n=0;n<r;n++)for(let s=0;s<e;s++){let h=n*(e+1)+s,p=h+1,l=h+e+1,d=l+1;c[f++]=h,c[f++]=p,c[f++]=l,c[f++]=p,c[f++]=d,c[f++]=l}this.grid=this.grid||t.createVertexArray(),t.bindVertexArray(this.grid),t.bindBuffer(t.ARRAY_BUFFER,t.createBuffer()),t.bufferData(t.ARRAY_BUFFER,i,t.STATIC_DRAW),t.enableVertexAttribArray(0),t.vertexAttribPointer(0,2,t.FLOAT,!1,0,0),t.bindBuffer(t.ELEMENT_ARRAY_BUFFER,t.createBuffer()),t.bufferData(t.ELEMENT_ARRAY_BUFFER,c,t.STATIC_DRAW),this.nIdx=c.length}toTray(e,r){let t=this.L,i=(e-.5)*this.aspect,c=.5-r,f=.968,n=.251,s=2.35,h=[i,n*s+f*c,-f*s+n*c],p=(.045-f*s)/h[2],l=h[0]*p-t.tray[0],d=-n*s+h[1]*p-t.tray[1],w=Math.cos(t.rot),y=Math.sin(t.rot);return[(l*w+d*y)/t.half[0]*.5+.5,(-l*y+d*w)/t.half[1]*.5+.5]}poke(e,r,t,i,c){this.drops.push([e[0],e[1],r[0],r[1],t,i,c]),this.drops.length>12&&this.drops.shift()}bind(e){return this.gl.useProgram(e.p),e.u}tex(e,r,t){let i=this.gl;i.activeTexture(i.TEXTURE0+e),i.bindTexture(i.TEXTURE_2D,r),i.uniform1i(t,e)}step(e=1){let r=this.gl,t=this.bind(this.sim),i=this.drops.shift()||[-9,-9,-9,-9,.02,0,0];r.disable(r.BLEND),r.bindVertexArray(this.quad),r.viewport(0,0,this.A.w,this.A.h),r.bindFramebuffer(r.FRAMEBUFFER,this.B.f),this.tex(0,this.A.t,t.S),r.uniform2f(t.px,1/this.A.w,1/this.A.h),r.uniform4f(t.seg,i[0],i[1],i[2],i[3]),r.uniform3f(t.br,i[4],i[5],i[6]),r.uniform2f(t.tilt,Math.sin(this.time*1.25)*.55*e,Math.cos(this.time*.83)*.35*e),r.uniform1f(t.asp,this.L.half[0]/this.L.half[1]),r.drawArrays(r.TRIANGLES,0,3);let c=this.A;this.A=this.B,this.B=c}render(){let e=this.gl,r=this.L,t=this.bind(this.cau);e.bindVertexArray(this.grid),e.viewport(0,0,this.C.w,this.C.h),e.bindFramebuffer(e.FRAMEBUFFER,this.C.f),e.clearColor(0,0,0,1),e.clear(e.COLOR_BUFFER_BIT),e.enable(e.BLEND),e.blendFunc(e.ONE,e.ONE),this.tex(0,this.A.t,t.S),e.uniform2f(t.px,1/this.A.w,1/this.A.h),e.uniform1f(t.bend,.095),e.uniform2f(t.half_,r.half[0],r.half[1]),e.drawElements(e.TRIANGLES,this.nIdx,e.UNSIGNED_INT,0),e.disable(e.BLEND),t=this.bind(this.fin),e.bindVertexArray(this.quad),e.bindFramebuffer(e.FRAMEBUFFER,null),e.viewport(0,0,this.canvas.width,this.canvas.height),this.tex(0,this.A.t,t.S),this.tex(1,this.C.t,t.C),this.tex(2,this.photo,t.P),e.uniform2f(t.res,this.canvas.width,this.canvas.height),e.uniform2f(t.px,1/this.A.w,1/this.A.h),e.uniform2f(t.half_,r.half[0],r.half[1]),e.uniform2f(t.trayAt,r.tray[0],r.tray[1]),e.uniform2f(t.printAt,r.print[0],r.print[1]),e.uniform2f(t.printHalf,r.printHalf[0],r.printHalf[1]),e.uniform1f(t.trayRot,r.rot),e.uniform1f(t.printRot,r.printRot),e.uniform1f(t.dev,this.dev),e.uniform1f(t.white,this.white),e.uniform1f(t.burst,this.burst),e.uniform1f(t.time,this.time),e.uniform1f(t.textMode,r.side),e.uniform1f(t.textSide,r.textX||0),e.uniform1f(t.textTop,r.textY||0),e.uniform1f(t.headY,r.headY),e.uniform1f(t.amp,2.7),e.uniform3f(t.paper,...this.paper),e.drawArrays(e.TRIANGLES,0,3)}};var m=document,_=window,u=m.documentElement,g=_.DR,R=(o,e=m)=>e.querySelector(o),rt=R("[data-hero]"),x=R(".hero-pin"),Y=R(".hero-gl"),T=R(".still"),G=R(".hero-text"),H=(o,e,r)=>Math.max(e,Math.min(r,o)),K=.66,a=null,B=0,L=.3,E=null,v=!1,X=!0,U=0,W=0,q=1,I=0,O=0,k=0,P=null,S=!1,A=!0,N=o=>{o!==S&&(S=o,u.classList.toggle("lit",o),o&&R(".ul").classList.add("drawn"),a&&(a.white=o?1:0,a.burst=o?.92:0),A=!0,b())},it=()=>{if(g.reduce||g.save)return!1;let o=m.createElement("canvas"),e=o.getContext("webgl2");if(!e)return!1;let r=!!(e.getExtension("EXT_color_buffer_float")||e.getExtension("EXT_color_buffer_half_float")),t=e.getExtension("WEBGL_lose_context");return t&&t.loseContext(),r},F=it();u.classList.toggle("live",F);u.classList.toggle("flat",!F);F||R(".ul").classList.add("drawn");g.cordHandler=()=>(E=!S,N(E),g.setSafe(!E),!0);u.classList.contains("safe")&&(E=!1);g.ticks.push((o,e)=>{let r=rt.offsetHeight;u.classList.toggle("past",o>r-e+24),u.classList.toggle("hero-on",o<r-60),F&&(B=H(o/Math.max(1,r-e),0,1),(E===null||a&&!E&&!u.classList.contains("safe"))&&N(B>K&&!!a),o>r&&(E=u.classList.contains("safe")?!1:null),A=!0,b())});function C(){if(!a)return;let o=x.clientWidth,e=x.clientHeight,r=o<800?1.5:1.75;a.layout(o,e,Math.min(_.devicePixelRatio||1,r)*q,G.getBoundingClientRect().top-x.getBoundingClientRect().top,Math.max(...[...G.querySelectorAll("h1 > span, p")].map(t=>{let i=m.createRange();return i.selectNodeContents(t),t.classList.contains("ul")?0:i.getBoundingClientRect().right})),62),A=!0,b()}function b(){a&&!U&&X&&!m.hidden&&(W=performance.now(),U=requestAnimationFrame($))}function $(o){U=0;let e=Math.min(.05,(o-W)/1e3);if(W=o,!(!X||m.hidden)){if(!v||a.drops.length||A||a.burst>.004){if(!v&&(a.time+=e,L=Math.min(.66,L+e*.05),k-=e,k<0)){k=1.1+Math.random()*1.9;let t=[Math.random(),Math.random()];a.poke(t,t,.042,.0034,0)}a.dev=H(L+B/K*.85,0,1),a.burst=a.burst>.004?a.burst*Math.exp(-e*6.5):0;let r=H(Math.round(e*120),1,3);for(let t=0;t<r;t++)a.step(v?0:1);a.render(),A=!1,e>.026&&I++,++O===45&&(I>24&&q>.55&&(q*=.8,C(),a.render()),O=I=0)}(!v||A||a.drops.length||a.burst)&&(U=requestAnimationFrame($))}}function V(){let o=new Image;o.src="img/develop.webp",o.decode().then(()=>{a=new M(Y,o),C(),a.white=S?1:0;for(let e=0;e<90;e++){if(e%22===4){let r=[.25+e*.006,.3+e*.37%.5];a.poke(r,r,.042,.0034,0)}a.time+=1/120,a.step()}a.dev=L,a.render(),u.classList.add("gl"),T.hidden=!1,_.__tray=a,g.tick(),b(),_.addEventListener("resize",C),m.fonts&&m.fonts.ready.then(C),Y.addEventListener("webglcontextlost",e=>{e.preventDefault(),j()}),new IntersectionObserver(e=>{X=e.pop().isIntersecting,b()}).observe(x),m.addEventListener("visibilitychange",b),x.addEventListener("pointermove",e=>{let r=x.getBoundingClientRect(),t=a.toTray((e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height),i=P||t,c=Math.hypot(t[0]-i[0],t[1]-i[1]);P=t,c>.0015&&t[0]>-.05&&t[0]<1.05&&a.poke(i,t,.04,Math.min(.0027,7e-4+c*.04),.03),v&&(A=!0,b())}),x.addEventListener("pointerleave",()=>{P=null}),x.addEventListener("pointerdown",e=>{let r=x.getBoundingClientRect(),t=a.toTray((e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height);P=t,a.poke(t,t,.055,.005,.16),b()})}).catch(j)}function j(){a=null,u.classList.remove("live","gl","lit"),u.classList.add("flat"),S=!1,T.hidden=!0,R(".ul").classList.add("drawn"),g.tick()}T.addEventListener("click",()=>{v=!v,T.setAttribute("aria-pressed",String(v)),T.setAttribute("aria-label",v?"Move the water":"Still the water"),innerWidth>860&&(T.textContent=v?"Move the water":"Still the water"),A=!0,b()});if(F){let o=()=>_.requestIdleCallback?_.requestIdleCallback(V,{timeout:700}):setTimeout(V,120);m.readyState==="complete"?o():_.addEventListener("load",o)}g.demo=(o,e,r=60)=>{v=!0,L=o,B=0,E=!!e,N(!!e),a.burst=0;for(let t=0;t<r;t++){if(t%26===3){let i=[.2+t*.0137%.65,.15+t*.021%.7];a.poke(i,i,.042,.0038,0)}a.time+=1/120,a.step()}a.dev=o,a.render()};g.tick();})();
