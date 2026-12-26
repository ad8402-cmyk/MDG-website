// Five lengths of cloth, drawn per pixel. Each material is lit by the same north window; the pointer is a hand moving the light.
const V = `#version 300 es
precision highp float; out vec2 v; void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); v=p; gl_Position=vec4(p*2.-1.,0.,1.); }`;
const F = `#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform int uM; uniform vec2 uR, uOff; uniform float uT, uPx, uSeed; uniform vec2 uL;
float h1(vec2 p){ p=fract(p*vec2(123.34,345.45)); p+=dot(p,p+34.345); return fract(p.x*p.y); }
vec2 h2(vec2 p){ return vec2(h1(p),h1(p+7.7)); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
// hanging folds: long vertical waves that wander and pinch. p in css px / 100
float folds(vec2 p,float amp){ float w=fbm(vec2(p.x*.35+uSeed,p.y*.10-uT*.02))*2.6; float x=p.x*1.05+w+.10*sin(p.y*.32+uT*.12+uSeed);
  float a=sin(x*2.1), b=sin(x*4.7+1.3+sin(p.y*.21+uT*.10)), c=sin(x*1.1+.6); a=sign(a)*pow(abs(a),.75); return amp*(.55*a+.18*b+.5*c); }
// satin falls in deep columns that lean and catch on each other
float satin(vec2 p){ float w=fbm(vec2(p.x*.32+uSeed,p.y*.16-uT*.015)), w2=fbm(vec2(p.x*.7-uT*.02,p.y*.28+uSeed)); float x=p.x*1.0+w*3.0+p.y*.16; float a=sin(x*2.6+w2*1.6), b=sin(x*5.4+w*5.+p.y*.35); return .30*a+.10*b*(.5+.5*a)+.30*sin(x*1.2+1.); }
// silk runs in long S waves, like brushed-out hair
float silk(vec2 p){ float s=.55*sin(p.y*1.05+uT*.10+p.x*.35)+.22*sin(p.y*2.0+1.+p.x*.5); float w=fbm(vec2(p.x*.5,p.y*.14+uSeed)); float x=p.x+s+w*1.3; return .20*sin(x*3.1)+.085*sin(x*7.3+w*4.)+.035*sin(x*14.+w*9.)+.12*sin(x*1.3); }
vec3 nrm(float a,float b,float c,float e,float z){ return normalize(vec3((a-b)/e,(a-c)/e,z)); }
float hexd(vec2 p){ p=abs(p); return max(p.x*.8660254+p.y*.5,p.y); }
vec4 hex(vec2 p){ vec2 r=vec2(1.7320508,1.),h=r*.5,a=mod(p,r)-h,b=mod(p-h,r)-h; vec2 g=dot(a,a)<dot(b,b)?a:b; return vec4(g,p-g); }
float netA(vec2 p,float per,float th){ float w=1./(uPx*per); vec4 g=hex(p/per); float e=.5-hexd(g.xy); float l=1.-smoothstep(th-w*.5,th+w,e); return mix(l,1.-pow(1.-2.*(th+w*.2),2.),smoothstep(.3,.8,w)); }
void main(){
  vec2 px=vec2(v.x,1.-v.y)*uR/uPx+uOff, p=px/100.; vec3 L=normalize(vec3(uL.x,uL.y,.72)), E=vec3(0,0,1), H=normalize(L+E), c; float e=.02;
  if(uM==0){                                                  // tulle: four layers of net over pearl light
    c=mix(vec3(.68,.67,.67),vec3(.83,.82,.812),smoothstep(0.,1.,v.y)+.12*sin(p.x*1.3));
    for(int i=0;i<4;i++){ float s=float(i), sd=s*5.3+uSeed; float lean=(s-1.5)*.10+.05*sin(p.y*.5+sd); float x=p.x*(1.25+.22*s)+p.y*lean*1.6+sd+.35*fbm(vec2(p.x*.6+sd,p.y*.22+uT*.03))*2.; 
      float id=floor(x), f=fract(x), w=.42+.30*h1(vec2(id,sd)), q=clamp(f/w,0.,1.); float roll=q*2.-1.; float in1=step(f,w); float cz=sqrt(max(0.,1.-roll*roll*.985)); float nx=roll*in1; float cv=mix(.22,1.-pow(1.-.24,1./max(cz,.10)),in1);
      vec2 m=vec2((asin(clamp(roll,-1.,1.))*in1+f*(1.-in1))*w*34.+id*9.,px.y)+s*vec2(3.,5.); float t=netA(m,4.6,.09); float al=clamp(cv*mix(.62,1.75,t),0.,1.); float lt=.80+.30*(-nx)*(L.x<0.?1.:-1.); c*=1.-.07*al; c=mix(c,mix(vec3(.60,.595,.60),vec3(1.,.997,.99),clamp(lt,0.,1.)),al*.80); }
  } else if(uM==1){                                           // sequins, each on its own thread and so at its own angle
    float a=folds(p,.42),b=folds(p+vec2(e,0),.42),d=folds(p+vec2(0,e),.42); vec3 n=nrm(a,b,d,e,1.); float per=8.5; vec2 q=vec2(px.x+a*16.,px.y); vec3 cc=vec3(.33,.30,.28);
    for(int r=2;r>=0;r--){ float row=floor(q.y/(per*.62))+float(1-r); vec2 cell=vec2(floor(q.x/per+.5*mod(row,2.)),row); vec2 ctr=vec2((cell.x+.5-.5*mod(row,2.))*per,(row+.62)*per*.62); vec2 dd=(q-ctr)/(per*.60); float rr=length(dd); float w=1./(uPx*per*.6); float m=1.-smoothstep(1.-w*1.5,1.,rr); vec2 j=h2(cell+uSeed)-.5; vec3 sn=normalize(n+vec3(j*.75,0.)+vec3(0.,-.12,0.)+vec3(dd*.16,0.)); float tw=sin(uT*.6*(.4+h1(cell))+h1(cell+3.)*6.28)*.08; sn=normalize(sn+vec3(tw,tw*.5,0.));
      float sp=pow(max(dot(sn,H),0.),34.), df=max(dot(sn,L),0.); vec3 rf=reflect(-E,sn); float sky=smoothstep(-.2,.9,-rf.y*.6+rf.x*-.5+.2); vec3 k=mix(vec3(.50,.46,.43),vec3(.90,.865,.83),sky*.75+df*.3); k+=sp*vec3(1.,.97,.92)*.8; k*=.80+.20*smoothstep(1.02,.72,rr); k*=mix(.62,1.,smoothstep(.98,.90,rr)*.5+.5); k=mix(k,vec3(.40,.36,.33),1.-smoothstep(.09,.14+w,length(dd-vec2(0.,-.52)))); cc=mix(cc,k,m); cc*=mix(1.,.86,(1.-m)*smoothstep(1.35,1.,rr)*step(.0,dd.y)); }
    c=cc*(.80+.36*dot(n.xy,L.xy)+.18*n.z);
  } else if(uM==2||uM==3){                                    // satin and silk
    float a,b,d; if(uM==2){ a=satin(p); b=satin(p+vec2(e,0)); d=satin(p+vec2(0,e)); } else { a=silk(p); b=silk(p+vec2(e,0)); d=silk(p+vec2(0,e)); } vec3 n=nrm(a,b,d,e,uM==2?.95:.90);
    vec3 T=normalize(vec3(.12,1.,0.)-n*dot(n,vec3(.12,1.,0.))); float th=dot(T,H), an=pow(sqrt(max(0.,1.-th*th)),18.)*pow(max(0.,dot(normalize(n.xz),normalize(H.xz))),uM==2?26.:60.); float df=dot(n,L)*.5+.5, fr=pow(1.-n.z,2.);
    if(uM==2){ c=mix(vec3(.54,.505,.475),vec3(.90,.88,.85),smoothstep(.30,.98,df)); c+=an*vec3(.22,.22,.21); c+=fr*vec3(.12,.11,.10); }
    else { c=mix(vec3(.60,.545,.545),vec3(.905,.87,.855),smoothstep(.30,.98,df)); c+=an*vec3(.17,.16,.16); c+=fr*mix(vec3(.14,.05,.06),vec3(.05,.08,.10),.5+.5*sin(a*9.)); }
    c-=.010*sin((px.x+px.y*.25)*3.14159/1.4)*smoothstep(1.,3.,uPx*1.4);
  } else {                                                    // linen: slubbed plain weave
    float a=folds(p*.7+2.,.30),b=folds(p*.7+vec2(e,0)+2.,.30),d=folds(p*.7+vec2(0,e)+2.,.30); vec3 n=nrm(a,b,d,e,1.); float per=3.1; vec2 q=px+vec2(a*10.,0.); q+=vec2(vn(q*vec2(.05,.4))-.5,vn(q*vec2(.4,.05)+9.)-.5)*2.4; vec2 g=q/per,i=floor(g),f=fract(g)-.5; float over=mod(i.x+i.y,2.);
    float slx=vn(vec2(i.x*3.1,q.y*.03)),sly=vn(vec2(q.x*.03,i.y*3.7+50.)); float wx=.36+.16*slx,wy=.36+.16*sly; float warp=1.-smoothstep(wx-.08,wx+.12,abs(f.x)),weft=1.-smoothstep(wy-.08,wy+.12,abs(f.y)); float bulgeA=cos(f.y*3.14159),bulgeB=cos(f.x*3.14159); vec3 ca=vec3(.915,.885,.835)*(.86+.18*slx),cb=vec3(.935,.91,.865)*(.86+.18*sly); vec3 gap=vec3(.56,.52,.47);
    vec3 A=mix(gap,ca*(.80+.22*bulgeA-.18*f.x),warp),B=mix(gap,cb*(.80+.22*bulgeB-.18*f.y),weft); vec3 w1=over>.5?mix(B,A,warp):mix(A,B,weft); c=w1*(.80+.42*dot(n.xy,L.xy)+.24*n.z); c*=.95+.1*fbm(px*.02);
  }
  c*=mix(1.,.93,smoothstep(.3,.9,abs(v.x-.5)*1.1)); o=vec4(clamp(c,0.,1.),1.);
}`;
export class Fabric {
  constructor(canvas, keep) {
    const gl = this.gl = canvas.getContext("webgl2", { alpha: true, antialias: false, depth: false, preserveDrawingBuffer: !!keep }); if (!gl) throw new Error("no webgl2"); this.canvas = canvas;
    const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; };
    const p = this.p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, V)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, F)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    this.u = {}; for (const n of ["uM", "uR", "uOff", "uT", "uPx", "uSeed", "uL"]) this.u[n] = gl.getUniformLocation(p, n); gl.useProgram(p); gl.bindVertexArray(gl.createVertexArray()); gl.enable(gl.SCISSOR_TEST); this.light = [-.55, -.60];
  }
  // panels: [{ m, x, y, w, h, ox }] in css px, drawn into one canvas
  draw(panels, t, dpr) {
    const gl = this.gl, u = this.u, H = this.canvas.height; for (const q of panels) { if (q.w < 1) continue; const x = Math.round(q.x * dpr), y = Math.round(q.y * dpr), w = Math.round((q.x + q.w) * dpr) - x, h = Math.round(q.h * dpr); gl.viewport(x, H - y - h, w, h); gl.scissor(x, H - y - h, w, h);
      gl.uniform1i(u.uM, q.m); gl.uniform2f(u.uR, w, h); gl.uniform2f(u.uOff, q.ox || 0, 0); gl.uniform1f(u.uT, t); gl.uniform1f(u.uPx, dpr); gl.uniform1f(u.uSeed, q.m * 3.7 + 1.3); gl.uniform2f(u.uL, this.light[0], this.light[1]); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  }
}
