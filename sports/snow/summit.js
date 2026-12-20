// Summit Club: Michal's four-world climbing wall ("Climb the four worlds", Summit-Club.html), his generator as he wrote it.
// FoxSports changes are marked "(FoxSports: ...)": our lanes, a narrow ledge step on each route, no decor over the answer rows and the
// question slab, no robot climbers or grips (climb.js draws our own climbers and holds). Coordinates: metres, x across, y up, z out of the wall.
export function buildSummitClub(opt = {}) {


const sin=Math.sin,cos=Math.cos,PI=Math.PI,TAU=2*PI,abs=Math.abs,
clamp=(n,a=0,b=1)=>Math.max(a,Math.min(n,b)),mix=(a,b,t)=>a+(b-a)*t,
smooth=v=>(v=clamp(v), v*v*(3-2*v)),
dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],
cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],
sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],
unit=a=>{let k=1/(Math.sqrt(dot(a,a))||1);return [a[0]*k,a[1]*k,a[2]*k]},
plus=(a,b,s=1)=>[a[0]+b[0]*s,a[1]+b[1]*s,a[2]+b[2]*s],
lerp3=(a,b,s)=>[mix(a[0],b[0],s),mix(a[1],b[1],s),mix(a[2],b[2],s)];
let state=33089;
const random=()=>((state=Math.imul(1664525,state)+1013904223>>>0)/4294967296),
rr=(a,b)=>mix(a,b,random()),pick=a=>a[Math.floor(random()*a.length)];
const palette=new Map();
function rgb(c){
 if(typeof c!=='string')return c;
 if(palette.has(c))return palette.get(c);
 let i=parseInt(c.slice(1),16),v=[(i>>16)/255,(i>>8&255)/255,(i&255)/255];palette.set(c,v);return v;
}
const tone=(c,k)=>{let a=rgb(c);return [a[0]*k,a[1]*k,a[2]*k]};
class Geometry{
 constructor(capacity=60){this.data=new Float32Array(9*capacity);this.reset()}
 reset(){this.count=0;this.min=[1e6,1e6,1e6];this.max=[-1e6,-1e6,-1e6];return this}
 vert(v,c,n){
  let j=this.count++*9,d=this.data;
  for(let k=0;k<3;k++){
   let x=v[k];d[j+k]=x;d[j+3+k]=c[k];d[j+6+k]=n[k];
   if(x<this.min[k])this.min[k]=x;if(x>this.max[k])this.max[k]=x;
  }
 }
 tri(a,b,c,col,na,nb,nc){
  if(this.count+3>this.data.length/9){let d=new Float32Array(this.data.length*2);d.set(this.data);this.data=d}
  if(!na){
   na=unit(cross(sub(b,a),sub(c,a)));
   if(na[2]<-.00005)na=[-na[0],-na[1],-na[2]];
   nb=nc=na;
  }
  let co=rgb(col);this.vert(a,co,na);this.vert(b,co,nb);this.vert(c,co,nc)
 }
 quad(a,b,c,d,co){this.tri(a,b,c,co);this.tri(c,d,a,co)}
 box([x,y,z],[w,h,d],co){
  w/=2;h/=2;d/=2;
  let a=[[x-w,y-h,z-d],[x-w,y-h,z+d],[x+w,y-h,z+d],[x+w,y-h,z-d]],b=a.map(p=>[p[0],y+h,p[2]]);
  this.quad(...a,tone(co,.83));this.quad(...b,tone(co,1.05));
  for(let i=0;i<4;i++){let j=(i+1)%4;this.quad(a[i],a[j],b[j],b[i],co)}
 }
 tube(a,b,r,s,co,k=7,caps=true){
  let z=unit(sub(b,a)),u=unit(cross(z,abs(z[1])<.98?[0,1,0]:[1,0,0])),v=cross(z,u),A,B;
  for(let i=0;i<=k;i++){
   let q=TAU*i/k,w=plus([u[0]*cos(q),u[1]*cos(q),u[2]*cos(q)],v,sin(q)),
   C=plus(a,w,r),D=plus(b,w,s);
   if(i){if(r)this.tri(A,C,D,co);if(s)this.tri(A,D,B,co);
    if(caps){if(r)this.tri(a,C,A,co);if(s)this.tri(b,B,D,co)}
   }A=C;B=D;
  }
 }
 ell([x,y,z],[a,b,c],co,k=8,m=5){
  let prev;
  for(let i=0;i<=m;i++){
   let p=PI*i/m,ring=[];
   for(let j=0;j<=k;j++){
    let q=TAU*(j+.5*(i%2))/k;
    ring.push([x+a*sin(p)*cos(q),y+b*cos(p),z+c*sin(p)*sin(q)]);
    if(i&&j){if(i>1)this.tri(prev[j-1],prev[j],ring[j],co);if(i<m)this.tri(prev[j-1],ring[j],ring[j-1],co)}
   }prev=ring
  }
 }
 finish(){
  this.mid=lerp3(this.min,this.max,.5);this.half=sub(this.max,this.mid);this.data=this.data.slice(0,this.count*9);
  return this
 }
}
function camera(at,yaw,pitch,d,aspect,tan){
 let right=[cos(yaw),0,-sin(yaw)],fwd=[-sin(yaw)*cos(pitch),-sin(pitch),-cos(yaw)*cos(pitch)],up=cross(right,fwd),eye=plus(at,fwd,-d);
 const slopes=[plus(right,fwd,aspect*tan),plus([-right[0],0,-right[2]],fwd,aspect*tan),plus(up,fwd,tan),plus(up,fwd,-tan).map(x=>-x)];
 return {at,eye,tan,aspect,right,fwd,up,d,canSee(o){
  let delta=sub(o.mid,eye),h=o.half;
  for(let n of slopes)if(dot(n,delta)<-abs(n[0])*h[0]-abs(n[1])*h[1]-abs(n[2])*h[2]-.03)return false;return true
 },project(p){let a=sub(p,eye),z=dot(fwd,a);return [.5+.5*dot(a,right)/(z*tan*aspect),.5-.5*dot(a,up)/(z*tan),z]}}
}
// Project into a directional light atlas. Depth is quantized in five-centimetre steps.
function depthMap(w,h,s,x0,y0){
 const bytes=new Uint8Array(w*h);
 return {bytes,w,h,x0,y0,s,add(o){
 const d=o.data,L=o.count*9,ox=this.x0*s+.5,oy=this.y0*s+.5;
 for(let j=0;j<L;j+=27){
  let z=d[j+2],zB=d[j+11],zC=d[j+20],
   x=(d[j]+.5*z)*s-ox,y=(d[j+1]-.8*z)*s-oy,
   bx=(d[j+9]+.5*zB)*s-ox,by=(d[j+10]-.8*zB)*s-oy,
   cx=(d[j+18]+.5*zC)*s-ox,cy=(d[j+19]-.8*zC)*s-oy;
  let x1=Math.max(0,Math.ceil(Math.min(x,bx,cx))),x2=Math.min(w-1,Math.floor(Math.max(x,bx,cx))),
   y1=Math.max(0,Math.ceil(Math.min(y,by,cy))),y2=Math.min(h-1,Math.floor(Math.max(y,by,cy)));
  if(x2<x1||y2<y1)continue;
  bx-=x;cx-=x;by-=y;cy-=y;
  let den=bx*cy-cx*by;
  if(abs(den)<.00001)continue;
  by/=den;bx/=den;cy/=den;cx/=den;
  for(let Y=y1;Y<=y2;Y++){
   let u=(x1-x)*cy-(Y-y)*cx,v=(Y-y)*bx-(x1-x)*by,k=Y*w+x1;
   for(let X=x1;X<=x2;X++,k++,u+=cy,v-=by)if(u>=0&&v>=0&&u+v<=1.00001){
    let hgt=(80.5+20*(z+(zB-z)*u+(zC-z)*v))|0;
    if(hgt>bytes[k])bytes[k]=Math.min(255,hgt)
   }
  }
 }
 }}
}
function buildAO(list){
 const scale=42,w=24*scale,h=76*scale,grid=new Float32Array(w*h).fill(-5);
 // Store a height field in wall coordinates for per-vertex contact darkening.
 for(let o of list){let d=o.data;
 for(let i=0;i<o.count*9;i+=27){
  let x=(d[i]+12)*scale,y=(d[i+1]+3)*scale,z=d[i+2];
  let b=(d[i+9]-d[i])*scale,c=(d[i+10]-d[i+1])*scale,e=(d[i+18]-d[i])*scale,f=(d[i+19]-d[i+1])*scale;
  let n=b*f-c*e;if(abs(n)<.01)continue;
  let x0=Math.max(0,Math.ceil(x+Math.min(0,b,e))),x1=Math.min(w-1,x+Math.max(0,b,e)),y0=Math.max(0,Math.ceil(y+Math.min(0,c,f))),y1=Math.min(h-1,y+Math.max(0,c,f));
  for(let j=y0;j<=y1;j++)for(let k=x0;k<=x1;k++){
   let u=((k-x)*f-(j-y)*e)/n,v=((j-y)*b-(k-x)*c)/n;
   if(u>=0&&v>=0&&u+v<=1)grid[j*w+k]=Math.max(grid[j*w+k],z+(d[i+11]-z)*u+(d[i+20]-z)*v)
  }
 }}
 let offsets=[2,-2,2*w,-2*w,4*w+4,-4*w+4,4*w-4,-4*w-4,10,-10,10*w,-10*w];
 for(let o of list){let d=o.data;
  for(let i=0;i<o.count*9;i+=9){
   let j=Math.round((d[i]+12)*scale)+w*Math.round((d[i+1]+3)*scale),a=0;
   for(let r=0;r<12;r++){let p=grid[j+offsets[r]]-d[i+2];if(p>.025)a+=Math.min(1,(p-.025)*(r<4?12:r<8?6:3))}
   d[i+3]*=1-.036*a;d[i+4]*=1-.031*a;d[i+5]*=1-.022*a
  }
 }
}
function makeRenderer(canvas,statics,staticShadow){
 const gl=canvas.getContext('webgl',{antialias:true,alpha:true,preserveDrawingBuffer:false,powerPreference:'low-power'});
 if(!gl)return makeSoftware(canvas);
 const G=gl,program=G.createProgram();
 function shader(type,source){let s=G.createShader(type);G.shaderSource(s,source);G.compileShader(s);if(!G.getShaderParameter(s,G.COMPILE_STATUS))throw Error(G.getShaderInfoLog(s));G.attachShader(program,s)}
 shader(G.VERTEX_SHADER,`
 attribute vec3 pos,col,norm;
 uniform vec3 eye,right,up,fwd;
 varying highp vec3 p;
 varying mediump vec3 v,n;
 void main(){
 vec3 a=pos-eye;float z=dot(fwd,a);
 gl_Position=vec4(dot(a,right),dot(a,up),1.001*z-.24012,z);
 p=pos;v=col;n=norm;
 }`);
 shader(G.FRAGMENT_SHADER,`
 precision highp float;
 varying highp vec3 p;
 varying mediump vec3 v,n;
 uniform sampler2D sun, actors;
 uniform vec4 S,A;
 uniform vec3 eye;
 float shadow(sampler2D tex,vec4 transform,vec2 q,vec2 d,float depth){
 vec2 uv=(q-transform.xy)*transform.zw;
 if(any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.))))return 0.;
 vec4 r=vec4(texture2D(tex,uv+d).r,texture2D(tex,uv-d).r,texture2D(tex,uv+vec2(-d.x,d.y)).r,texture2D(tex,uv+vec2(d.x,-d.y)).r);
 return dot(smoothstep(vec4(depth),vec4(depth+.008),r),vec4(.25));
 }
 void main(){
 vec2 q=p.xy+vec2(.5,-.8)*p.z;vec3 N=normalize(n+vec3(.0001));
 float l=max(0.,dot(normalize(vec3(-.5,.8,1.)),N));
 float depth=(p.z*20.+80.+.55+(1.-l)*1.15)/255.;
 float a=shadow(sun,S,q,vec2(.013)*S.zw,depth);
 float b=shadow(actors,A,q,vec2(.018)*A.zw,depth);
 float lit=1.-.94*max(a,b);
 vec3 light=vec3(.68,.745,.84)+.105*N.y+vec3(.46,.395,.32)*l*lit;
 vec3 view=normalize(eye-p);
 float rim=pow(clamp(1.-abs(dot(N,view)),0.,1.),3.);
 vec3 color=v*light+vec3(.048,.06,.073)*rim;
 color+=vec3(.055,.023,.005)*max(0.,1.-length((p-vec3(0.,42.1,.4))*vec3(.43,.58,.49)));
 color=mix(color,vec3(.67,.84,.99),.65*smoothstep(3.,30.,-p.z));
 gl_FragColor=vec4(color,1.);
 }`);
 G.linkProgram(program);
 if(!G.getProgramParameter(program,G.LINK_STATUS))throw Error(G.getProgramInfoLog(program));
 G.useProgram(program);G.enable(G.DEPTH_TEST);G.depthFunc(G.LEQUAL);
 let U=k=>G.getUniformLocation(program,k),un={};for(let k of ['eye','right','up','fwd','S','A','sun','actors'])un[k]=U(k);
 let attr=['pos','col','norm'].map(n=>G.getAttribLocation(program,n));for(let a of attr)G.enableVertexAttribArray(a);
 let buf=G.createBuffer(),dyn=G.createBuffer(),at=0;
 for(let o of statics){o.offset=at;at+=o.count}
 G.bindBuffer(G.ARRAY_BUFFER,buf);
 G.bufferData(G.ARRAY_BUFFER,at*36,G.STATIC_DRAW);
 for(let o of statics)G.bufferSubData(G.ARRAY_BUFFER,o.offset*36,o.data);
 function bind(b){G.bindBuffer(G.ARRAY_BUFFER,b);for(let i=0;i<3;i++)G.vertexAttribPointer(attr[i],3,G.FLOAT,false,36,i*12)}
 function tex(i,name){
  G.activeTexture(G.TEXTURE0+i);G.bindTexture(G.TEXTURE_2D,G.createTexture());
  for(let p of [G.TEXTURE_MIN_FILTER,G.TEXTURE_MAG_FILTER])G.texParameteri(G.TEXTURE_2D,p,G.LINEAR);
  for(let p of [G.TEXTURE_WRAP_S,G.TEXTURE_WRAP_T])G.texParameteri(G.TEXTURE_2D,p,G.CLAMP_TO_EDGE);
  G.uniform1i(un[name],i)
 }
 function upload(a,k){
  G.texImage2D(G.TEXTURE_2D,0,G.LUMINANCE,a.w,a.h,0,G.LUMINANCE,G.UNSIGNED_BYTE,a.bytes);
  G.uniform4f(un[k],a.x0,a.y0,a.s/a.w,a.s/a.h)
 }
 tex(0,'sun');upload(staticShadow,'S');tex(1,'actors');
 canvas.addEventListener('webglcontextrestored',()=>location.reload());
 return (list,cam,sun,actors)=>{
  let w=canvas.clientWidth,h=canvas.clientHeight,r=Math.min(devicePixelRatio||1,2,Math.sqrt(2350000/(w*h)));
  w=Math.round(w*r);h=Math.round(h*r);
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
  G.viewport(0,0,w,h);G.clear(G.COLOR_BUFFER_BIT|G.DEPTH_BUFFER_BIT);
  G.uniform3fv(un.eye,cam.eye);G.uniform3fv(un.right,cam.right.map(n=>n/(cam.tan*cam.aspect)));
  G.uniform3fv(un.up,cam.up.map(n=>n/cam.tan));G.uniform3fv(un.fwd,cam.fwd);upload(actors,'A');
  bind(buf);
  let start=-1,end=0;
  for(let o of list){
   if(o.offset==null)continue;
   if(start>=0&&end!==o.offset){G.drawArrays(G.TRIANGLES,start,end-start);start=-1}
   if(start<0)start=o.offset;end=o.offset+o.count
  }
  if(start>=0)G.drawArrays(G.TRIANGLES,start,end-start);
  bind(dyn);
  for(let o of list)if(o.offset==null){G.bufferData(G.ARRAY_BUFFER,o.data.subarray(0,o.count*9),G.DYNAMIC_DRAW);G.drawArrays(G.TRIANGLES,0,o.count)}
 }
}



// All offsets are in metres, relative to the foot of the plant.
function garden(g,x,y,z,size=1,type='fern',seed=1) {
  let state=(Math.imul(seed|0,2654435761)^0x81d95c63)>>>0;
  const rand=()=>((state^=state<<13,state^=state>>>17,state^=state<<5,state>>>0)/4294967296);
  const {sin,cos,PI}=Math, tau=2*PI, flip=rand()<.5?1:-1;
  const P=(u,v,w)=>[x+size*u,y+size*v,z+size*w];
  const tri=(a,b,c,k)=>g.tri(a,b,c,k);
  const tube=(a,b,r,s,k,n=5)=>g.tube(a,b,size*r,size*s,k,n,false);
  const colors=[
    ['#0f8363','#075d55','#24ac62'],['#26ac50','#0e8256','#63cd50'],
    ['#55c940','#239d51','#97e342'],['#91d934','#4bb034','#d0f04f']
  ];

  // Two sides of each blade meet at a raised fold.
  function leaf(u,v,w,du,dv,dw,breadth,pal,short=false) {
    const [main,shade,tip]=colors[pal], len=Math.hypot(du,dv)||1;
    const roll=(rand()-.5)*.8, curve=breadth*(.5+rand()*.45);
    const l=(t,h,r)=>P(u+t*du-h*dv/len*breadth,
      v+t*dv+h*du/len*breadth+curve*4*t*(1-t),w+t*dw+breadth*(h*roll+r));
    const base=P(u,v,w), end=P(u+du,v+dv,w+dw);
    const L=l(.45,1,0),R=l(.45,-1,0),M=l(.45,0,.44);
    tri(base,M,L,main);tri(base,R,M,shade);
    if(short){tri(L,M,end,tip);tri(M,R,end,main);return;}
    const a=l(.79,.68,0),b=l(.79,-.68,0),c=l(.79,0,.25);
    g.quad(L,M,c,a,main);g.quad(M,R,b,c,shade);
    tri(a,c,end,tip);tri(c,b,end,main);
  }
  function tuft(u,v,w,scale,n){
    for(let i=0;i<n;i++){
      const m=(2*i/(n-1)-1), f=1-Math.abs(m);
      leaf(u+.09*scale*m,v,w,scale*(.2*m+(rand()-.5)*.075),
        scale*(.10+f*.195+rand()*.105),scale*(.035+rand()*.12),
        scale*(.025+rand()*.022),1+Math.floor(rand()*3),true);
    }
  }
  if(type==='grass'){tuft(0,-.013,0,1,10);return;}

  if(type==='tree'){
    const d=flip*(.11+rand()*.09), bark='#975639',wood='#b97545';
    const root=P(0,-.075,0), bend=P(.6*d,.57,.035), fork=P(-.42*d,1.05,.08);
    tube(root,bend,.181,.116,bark,7);
    tube(bend,fork,.125,.095,wood,7);
    tube(fork,P(d,1.96,.14),.106,.054,bark,6);
    for(let sign of [-1,1]){
      const joint=P(.32*sign,.99+sign*d*.53,.14);
      tube(P(d*.24,.72,.05),joint,.084,.06,bark);
      tube(joint,P(.57*sign,1.54+sign*d,.14),.066,.034,wood);
      tube(P(0,.23,.015),P(sign*.31,-.02,.13),.088,.024,wood);
    }
    // Overlapping asymmetric crowns, cool shadow underneath, yellow-green at the top.
    function crown(u,v,w,r,h,color,n=6,m=4){
      g.ell(P(u,v,w),[r*size,h*size,r*.84*size],color,n,m);
    }
    crown(0,1.58,.01,.75,.49,'#087a55',7);
    crown(-.49,1.48-d,.13,.47,.42,'#25a74a');
    crown(.51,1.45+d,.115,.48,.43,'#159859');
    crown(d*.82,1.93,.085,.62,.51,'#65be37',7);
    crown(-.36*flip,1.78,.40,.45,.385,'#53c53e');
    crown(.24*flip,1.53,.47,.405,.36,'#37ac3c');
    crown(-.05,2.13,.31,.38,.28,'#96d63b',5,3);
    return;
  }

  if(type==='vine'){
    for(let k=0;k<2;k++){
      const n=k?7:11, start=flip*(k?.088:-.07), phase=rand()*tau;
      const a=i=>start+sin(.66*i+phase)*.063+(k?flip*.073:-flip*.042)*i/n;
      const b=i=>.044-.134*i, c=i=>.034+.071*Math.min(i/2,1)+.022*cos(i*.86)+k*.04;
      for(let i=0;i<n;i++){
        const u=a(i),v=b(i),w=c(i), side=flip*((i+k)%2?1:-1);
        const f=1.1-.39*i/n, r=.01*f;
        g.quad(P(u-r,v,w),P(u+r,v,w),P(a(i+1)+r,b(i+1),c(i+1)),P(a(i+1)-r,b(i+1),c(i+1)),'#267039');
        leaf(u,v,w,side*f*(.122+.085*rand()),-f*(.175+.079*rand()),.053+rand()*.067,
          f*.085,Math.min(3,Math.floor(rand()*2.2+i/n*1.63)));
      }
      leaf(a(n),b(n),c(n),flip*(rand()-.5)*.2,-.146,.035,.057,3);
    }
    tuft(0,0,0,.65,6);
    return;
  }

  if(type==='flower'){
    for(let i=0;i<10;i++){
      const side=i%2?1:-1,t=i/10;
      leaf(.025*side,-.01,0,side*(.42-.26*t+rand()*.083),
        .074+.21*t+rand()*.069,.18+rand()*.14,.072+.032*rand(),1+i%3);
    }
    for(let j=0;j<3;j++){
      const u=flip*((j-1)*.285+(rand()-.5)*.08);
      const v=[.38,.565,.441][j]+rand()*.038,w=.21+rand()*.05;
      const r=[.111,.143,.113][j]*(.96+rand()*.12);
      tube(P(.22*u,0,.06),P(u,v,w),.017,.012,'#489626',4);
      const phase=tau*rand(), tilt=.15+.36*rand();
      const p=(a,d,h)=>P(u+r*cos(a)*d,v+r*(sin(a)*d+tilt*h),w+r*(h-tilt*d*sin(a)));
      const center=P(u,v,w), warm=(j===1)===(flip>0);
      const petal=warm?'#ffac1d':'#ff5160',tip=warm?'#ffdf36':'#ff8276';
      for(let i=0;i<5;i++){
        const a=phase+i*tau/5;
        const l=p(a-.56,.75,.14),m=p(a,1,.28),b=p(a+.56,.75,.14),h=p(a,.57,.04);
        tri(center,l,h,petal);tri(center,h,b,petal);tri(l,m,h,tip);tri(h,m,b,tip);
      }
      for(let i=0;i<6;i++)tri(p(tau*i/6,.35,.105),p(tau*(i+1)/6,.35,.105),
        p(0,0,.4),warm?'#fffb9b':'#ffda27');
    }
    tuft(0,0,.23,.57,6);
    return;
  }

  // Three pinnate fronds against a lower fan of broad leaves.
  for(let j=0;j<3;j++){
    const f=flip*(j-1),h=(j===1?.696:.478)+.048*rand();
    const dx=f*(.43+.073*rand())+(rand()-.5)*.15;
    const q=(t,off,depth)=>P(dx*t*(.66+.34*t)+off,
      h*(1.55*t-.55*t*t)-off*dx*.71,t*.21+depth);
    for(let i=0;i<5;i++){
      const t=i*.18, a=t+.18, r=.011-t*.006;
      g.quad(q(t,-r,0),q(t,r,0),q(a,r,0),q(a,-r,0),'#92d339');
      for(let s of [-1,1]){
        const w=s*(.127-.072*t)*(1+rand()*.27), b=q(t,0,.001);
        const mid=q(t+.107,w*.52,.034), end=q(t+.18,w,.017);
        const shade=colors[i<2?1:j===1&&i>2?3:2];
        tri(b,q(t+.048,w*.72,.025),mid,shade[1]);
        tri(mid,q(t+.048,w*.72,.025),end,shade[0]);
        tri(b,mid,q(t+.14,0,.001),shade[0]);
        tri(mid,end,q(t+.14,0,.001),shade[2]);
      }
    }
    tri(q(.89,-.035,0),q(.89,.035,0),q(1,0,.012),'#ade44a');
  }
  for(let j=0;j<7;j++){
    const u=j/3-1;
    leaf(.043*u,-.011,.023,.54*u+(rand()-.5)*.121,.116+(.29+rand()*.14)*(1-Math.abs(u)),
      .234+rand()*.142,.082+rand()*.033,j%3);
  }
  tuft(.031,0,.26,.56,5);
}



// Sun-temple masonry.  Coordinates are local to the middle of the footing.
function ruin(g,x,y,z,size=1,type='pillar',seed=1) {
  let state=(seed*2654435761+73856093)>>>0;
  const rand=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
  const pt=(a,b,c)=>[x+a*size,y+b*size,z+c*size];
  const tri=(a,b,c,col)=>g.tri(pt(...a),pt(...b),pt(...c),col);
  const quad=(a,b,c,d,col)=>g.quad(pt(...a),pt(...b),pt(...c),pt(...d),col);
  const pi=Math.PI;
  const sand=['#eeb274','#f0b779','#e6a674','#ffd093','#f7be81','#f5c18b'];
  const sandstone=()=>sand[(rand()*sand.length)|0];
  const shadow='#945044',bronze='#b96337',teal='#087d83',jade='#38d3bd',gold='#ffd052';

  // Cut away individual corners before cutting a second bevel around the face.
  function chip(points,n,amount){
    const m=points.length, a=points[(n+m-1)%m], b=points[n], c=points[(n+1)%m];
    function move(q) {
      const dx=q[0]-b[0],dy=q[1]-b[1];
      const t=Math.min(.32, amount*(.65+.65*rand())/Math.hypot(dx,dy));
      return [b[0]+t*dx,b[1]+t*dy];
    }
    points.splice(n,1,move(a),move(c));
    return points;
  }
  function stone(poly,depth,face,bevel=.034,edges=null) {
    const n=poly.length;
    const normals=poly.map(([a,b],i)=>{
      const [u,v]=poly[(i+1)%n],l=Math.hypot(u-a,v-b);
      return [(b-v)/l,(u-a)/l];
    });
    const rear=[],rim=[],front=[];
    for(let i=0;i<n;i++) {
      const [a,b]=poly[i], [u,v]=normals[(i+n-1)%n], [r,s]=normals[i];
      const t=bevel/(1+u*r+v*s);
      rear.push([a,b,-depth]);
      rim.push([a,b,depth-bevel*1.25]);
      front.push([a+(r+u)*t,b+(s+v)*t,depth]);
    }
    for(let i=0;i<n;i++){
      const j=(i+1)%n,[u,v]=normals[i];
      quad(rear[i],rear[j],rim[j],rim[i],edges?edges[0]:v<-.65?'#edb679':'#c18057');
      const light=u*.65-v;
      quad(rim[i],rim[j],front[j],front[i],edges?edges[light>0?1:2]:
        light>.7?'#ffe9b6':light>.12?'#ffd89c':light<-.73?'#aa5c40':'#d48957');
      if(i>0&&i<n-1){
        tri(rear[0],rear[j],rear[i],bronze);
        tri(front[0],front[i],front[j],face);
      }
    }
  }
  function block(cx,y0,y1,w,depth,col,bev=.034,wear=.056,taper=0){
    const r=w*.5, pts=[[cx-r,y0],[cx+r,y0],[cx+r-taper,y1],[cx-r+taper,y1]];
    if(wear>0) {
      const side=rand()<.5?0:1;
      chip(pts,2+side,wear);
      chip(pts,side,wear*.8);
    }
    stone(pts,depth,col,bev);
  }
  // All inlays are shallow reliefs. Stagger depths so they remain crisp at distance.
  function plate(cx,cy,w,h,d,c){
    quad([cx-w,cy-h,d],[cx+w,cy-h,d],[cx+w,cy+h,d],[cx-w,cy+h,d],c);
  }
  function jewel(cx,cy,w,h,d) {
    const diamond=(a,b,f,c)=>quad([cx-a,cy,f],[cx,cy-b,f],[cx+a,cy,f],[cx,cy+b,f],c);
    diamond(w,h,d,shadow);
    diamond(.87*w,.87*h,d+.008,gold);
    diamond(.67*w,.67*h,d+.015,'#164e5c');
    const t=d+.021,[a,b]=[w*.54,h*.54];
    const corners=[[cx-a,cy,t],[cx,cy-b,t],[cx+a,cy,t],[cx,cy+b,t]];
    for(let i=0;i<4;i++)tri(corners[i],corners[(i+1)%4],[cx,cy,t+.055],
      ['#149d9d','#127881','#34d7c1','#94ffe1'][i]);
  }
  function crack(cx,cy,d,w,h) {
    const a=[cx,cy,d],b=[cx+.045*w,cy-.29*h,d],c=[cx+.13*w,cy-.35*h,d];
    const k=[cx+.085*w,cy-.34*h,d],tip=[cx+.063*w,cy-.69*h,d];
    quad([cx-.035*w,cy,d],a,b,[cx+.018*w,cy-.32*h,d],shadow);
    quad([cx+.018*w,cy-.32*h,d],b,c,k,shadow);
    tri(k,c,tip,shadow);
  }
  function frieze(cx,cy,w,d){
    plate(cx,cy,w,.069,d,'#165363');
    plate(cx,cy+.01,w-.012,.048,d+.006,teal);
    for(let i=-1;i<=1;i++){
      const a=cx+i*w*.63;
      quad([a-.06,cy,d+.013],[a,cy-.049,d+.013],[a+.06,cy,d+.013],[a,cy+.049,d+.013],
        i===0?gold:jade);
    }
  }
  function column(cx,kind){
    const gate=kind==='arch', broken=kind==='broken';
    const w=gate?.98:1.13;
    block(cx,0,.24,w,.452,sandstone(),.044,.088,.035);
    block(cx,.24,.455,w*.87,.395,'#e69b5e',.025,.055,.038);
    const h=gate?.985:1.06;
    block(cx,.455,h,w*.742,.329,sandstone(),.033,.061,.013);
    crack(cx+(rand()-.5)*.22,h-.032,.335,rand()<.5?-1:1,h-.455);
    if(broken){
      const a=cx-w*.354,b=cx+w*.354;
      const stump=[[a,h],[b,h],[b-.01,1.29],[cx+.20,1.42],[a+.13,1.58],[a+.02,1.51]];
      stone(stump,.32,'#f8c183',.033);
      crack(cx-.11,1.50,.326,.82,.59);
      // Exposed remains of the turquoise course.
      frieze(cx,1.209,w*.289,.327);
      return;
    }
    const top=gate?1.69:2.215;
    block(cx,h,top,w*.712,.32,'#ffd397',.03,.069,.021);
    jewel(cx,(h+top)*.5,w*.22,gate?.265:.321,.328);
    if(!gate){
      for(const side of [-1,1]){
        plate(cx+side*.286,1.634,.012,.466,.327,'#d58b54');
        plate(cx+side*.286+.012,1.634,.006,.466,.331,'#ffecb4');
        plate(cx,1.64+side*.394,.069,.026,.328,bronze);
      }
      block(cx,top,2.447,.88,.378,sandstone(),.023,.048,-.036);
    }
    const end=gate?2.105:3.0,base=gate?top:2.447;
    block(cx,base,base+.213,w*.91,.416,'#d78b4e',.023,0);
    frieze(cx,base+.105,w*.412,.424);
    block(cx,base+.213,end,w,.455,'#ffdba0',.037,.074,.022);
  }
  if(type==='pillar'||type==='broken'){
    column(0,type);
  }else if(type==='arch'){
    column(-1.325,'arch');
    column(1.325,'arch');
    const n=9;
    for(let i=0;i<n;i++){
      const key=i===4, lo=i*pi/n,hi=(i+1)*pi/n;
      const outer=key?1.745:1.639+rand()*.05, inner=key?.878:.996;
      const radial=(r,a)=>[r*Math.cos(a),2.105+r*Math.sin(a)];
      const pts=[radial(outer,lo),radial(outer,hi),radial(inner,hi),radial(inner,lo)];
      chip(pts,rand()<.5?2:3,.042+rand()*.05);
      chip(pts,rand()<.5?0:1,.06+rand()*.064);
      const d=key?.485:.362+rand()*.046;
      stone(pts,d,key?'#ffdba0':sandstone(),key?.035:.028);
      if(key)jewel(0,3.407,.179,.303,d+.008);
      if(i===2||i===6){
        const [u,v]=radial(1.333,(hi+lo)/2);
        jewel(u,v,.138,.152,d+.007);
      }
    }
  }else if(type==='tablet'){
    block(0,0,.203,1.15,.236,'#de925e',.035,.059,.03);
    const frame=[[-.502,.203],[.502,.203],[.478,1.312],[.272,1.55],[-.284,1.55],[-.478,1.356]];
    chip(frame,4,.059);
    chip(frame,2,.046);
    stone(frame,.183,'#ffd395',.043);
    const panel=[[-.376,.301],[.376,.301],[.36,1.26],[.199,1.433],[-.199,1.433],[-.36,1.26]];
    stone(panel,.201,'#c27d4a',.038,[bronze,'#995334','#ffeab2']);
    const field=panel.map(([a,b])=>[a*.828,(b-.862)*.904+.862]);
    stone(field,.21,'#265b61',.016,[shadow,'#143846','#77b6a2']);
    jewel(0,1.035,.215,.233,.218);
    for(const side of [-1,1]){
      for(let j=0;j<2;j++){
        const a=.627-j*.141;
        quad([0,a+.106,.218],[side*.203,a,.218],[side*.203,a-.069,.218],[0,a+.035,.218],
          j?'#55ccae':'#ffce6b');
      }
      plate(side*.219,.797,.027,.035,.219,gold);
    }
    crack(-.379,.628,.19,-.45,.471);
  }else if(type==='cactus'){
    // Ribbed stems use a swept cross-section through each elbow.
    const mirror=rand()<.5?1:-1;
    const colors=['#419d66','#79bd52','#a9d955','#74bd5c','#32977c','#2d8066','#237668','#63b94e'];
    function stem(coords,n){
      let prev=null;
      for(const [a,b,r,tilt] of coords){
        const current=[];
        for(let i=0;i<n;i++){
          const angle=(i+.18)*pi*2/n;
          const u=Math.cos(angle)*r;
          current.push([(a+u*Math.cos(tilt))*mirror,b-u*Math.sin(tilt),r*Math.sin(angle)]);
        }
        if(prev)for(let i=0;i<n;i++){
          const j=(i+1)%n;
          if(!r)tri(prev[i],prev[j],current[i],colors[i]);
          else quad(prev[i],prev[j],current[j],current[i],colors[i]);
        }
        prev=current;
      }
    }
    stem([[0,0,.145,0],[0,.49,.182,0],[0,1.265,.164,0],[0,1.39,.126,0],[0,1.462,0,0]],8);
    const h=rand()*.085;
    for(const s of [-1,1]){
      const b=s<0?.686+h:.431, a=s<0?1.207:.937+h;
      stem([[s*.094,b,.105,s*pi/2],[s*.276,b,.128,s*pi/2],
        [s*.381,b+.078,.126,s*.707],[s*.421,b+.199,.125,0],
        [s*.421,a-.105,.115,0],[s*.421,a-.037,.081,0],[s*.421,a,0,0]],6);
    }
    // Each flower has a flared pink corolla with a small gold centre.
    function bloom(a,b,r){
      a*=mirror;
      const ring=(angle,d,up)=>[a+Math.cos(angle)*r*d,b+r*(up-.42*Math.sin(angle)*d),
        Math.sin(angle)*d*r+.018];
      const center=ring(0,0,.883),base=ring(0,0,-.37);
      for(let i=0;i<5;i++){
        const angle=i*2*pi/5;
        const left=ring(angle,.52,.52),right=ring(angle+pi*.4,.52,.52);
        const tip=ring(angle+pi*.2,1,1.07);
        tri(left,tip,base,'#f34360');
        tri(tip,right,base,'#c62559');
        tri(left,tip,right,'#ff8072');
        tri(left,right,center,'#ffda56');
      }
    }
    bloom(0,1.432,.12);
    bloom(-.421,1.183,.092);
    bloom(.421,.911+h,.075);
    for(const s of [-1,1]){
      for(let i=0;i<5;i++){
        const b=.203+.252*i+(s===1?.085:0),a=.064*s;
        tri([a-.012,b,.168],[a+.012,b,.168],[a*1.17,b+.048,.203],'#ffe8a6');
      }
    }
  }
}




const objects=[],H=17.5,STEP=H/40,lanes=opt.lanes||[-4.65,-1.55,1.55,4.65],   /* (FoxSports: our lanes) */

inks=['#ff7032','#119cff','#ffcc1a','#ad66ff'],edges=['#b53a19','#135ac2','#cf7914','#7131b8'],
rockColors=[
 ['#b2b6af','#a3acaa','#bcc0b6','#c3c4b8','#aeb6b4','#b9bfbe','#9ea9ac'],
 ['#f69b6b','#ed8d65','#ffc089','#efa175','#f8ac80','#ffb17a'],
 ['#535e73','#697284','#455069','#616b80','#727e90','#52627b'],
 ['#9de9fd','#72c7f7','#87dfff','#a1e8fa','#6ebff3','#c0f6ff']
],caps=['#87ca3b','#ffc18c','#f5fbff','#e2ffff'];
function mesh(rank,fn,tag=''){
 let g=new Geometry();fn(g);if(!g.count)return;
 g.rank=rank;g.tag=tag;g.finish();if(opt.reject&&opt.reject(g))return;objects.push(g);return g   /* (FoxSports: nothing over an answer row or the question slab) */
}
function laneDist(x){return Math.min(...lanes.map(l=>abs(x-l)))}
function pathX(l,n){return lanes[l]+.188*sin(n*.327+l*2)+.091*sin(n*.565+3*l)}
function lip(y){let d=y-Math.round(y/H)*H;return y<2?0:smooth(1-abs(d+.04)/(d>0?1.64:1.55))*.58}
function hold(l,n){
 let t=n*STEP,edge=(l===1||l===2)?smooth(1-Math.max(0,abs(t-42.8)-1.9)/1.22):0;
 return [pathX(l,n)+((n&1)?1:-1)*(.315+.048*sin(n*2.35+l))+(l===1?-1:1)*edge*.26,t,.245+.018*cos(n*2.2+l)+lip(t)+edge*.085]
}
function mount(g,l,n,simple){
 const [x,y,z]=hold(l,n),q=.4*sin(n*3+l*20),k=7,r=.19+.022*sin(n*1.6+l),
 P=(a,b,c)=>[x+a*cos(q)-b*sin(q),y+a*sin(q)+b*cos(q),z+c];
 let A=[],B=[],C=[];
 for(let i=0;i<k;i++){
  let h=TAU*(i+.22)/k,a=r*cos(h)*(1+.115*sin(n+i*4)),b=.119*sin(h)*(1+.14*sin(i*1.4+n));
  A.push(P(a*1.14,b*1.14,-.35-lip(y)*.88));B.push(P(a,b,-.05));C.push(P(a*.77,b*.68,.003))
 }
 for(let i=0;i<k;i++){
  let j=(i+1)%k;
  if(simple){g.tri(B[i],B[j],P(0,0,.002),inks[l]);continue}
  g.quad(A[i],A[j],B[j],B[i],edges[l]);
  g.quad(B[i],B[j],C[j],C[i],tone(inks[l],1.06));
  g.tri(C[i],C[j],P(.01,.014,.021),inks[l])
 }
 if(!simple)for(let i=0;i<5;i++){
  let a=TAU*i/5,b=TAU*(i+1)/5;
  g.tri(P(.023*cos(a),.023*sin(a),.022),P(.023*cos(b),.023*sin(b),.022),P(0,0,.024),'#303549')
 }
}
function stone(g,x0,x1,y0,y1,w,wave,zOverride){
 let x=(x0+x1)/2,y=(y0+y1)/2,d=x1-x0,h=y1-y0,
 c=pick(rockColors[w]),z=zOverride??rr(-.047,.056);
 let cuts=Array.from({length:8},()=>rr(.07,.28));
 let sides=[[cuts[0],0],[1-cuts[1],0],[1,cuts[2]],[1,1-cuts[3]],[1-cuts[4],1],[cuts[5],1],[0,1-cuts[6]],[0,cuts[7]]];
 let a=[],b=[],e=[];
 for(let [u,v] of sides){
  let X=x0+d*u,Y=y0+h*v+wave(X,v),r=rr(.77,.94);
  let u0=mix(x,X,r),v0=mix(y,Y,r);
  a.push([mix(x,X,1.045),mix(y,Y,1.05),-.48]);
  b.push([X,Y,z-rr(.085,.18)]);
  e.push([u0,v0,z+rr(-.04,.046)])
 }
 const center=[x+rr(-.23,.23)*d,y+rr(-.22,.22)*h,z+rr(.015,.07)];
 for(let i=0;i<8;i++){
  let j=(i+1)%8,k=i===4?1.07:i===0?.73:.97;
  g.quad(a[i],a[j],b[j],b[i],tone(c,.75));
  g.quad(b[i],b[j],e[j],e[i],tone(c,k*rr(.93,1.025)));
  g.tri(e[i],e[j],center,tone(c,w===3?rr(.91,1.065):rr(.98,1.018)))
 }
 // Small flaked seams, bedding lines, frozen veins.
 if(d>1.3&&h>.8&&random()<.52){
  let side=pick([0,2,4,6]),a=e[side],b=e[side+1],p=lerp3(a,b,rr(.32,.68)),end=lerp3(p,center,rr(.4,.96)),
    edge=lerp3(p,b,w===3?.16:.051);
  for(let f of [p,end,edge])f[2]+=.004;
  g.tri(p,end,edge,w===3?'#e1ffff':tone(c,.68))
 }
 if(w===1&&random()<.5){
  const u=lerp3(e[7],center,.38),v=lerp3(e[0],center,.38);
  let a=lerp3(u,v,.23),b=lerp3(u,v,.37),d=lerp3(e[7],center,.83);
  for(let p of [a,b,d])p[2]+=.003;
  g.tri(a,b,d,tone(c,.85))
 }
}
function stripe(g,w,x0,x1,y0,y1,row){
 let wave=(X,v)=>{function f(i){return .124*sin(X*1.21+3.1*i)+.092*sin(.55*X-15*i)}
 return mix(y0%H===0||y0===41.55?0:f(row),y1%H===0||y1===44.6?0:f(row+1),v)*(w===1?.54:1)};
 let x=x0;while(x<x1-.01){
  let end=x+(w===1?rr(1.7,3.8):w===3?rr(.9,2.1):rr(1.16,2.8));
  if(end>x1-.7)end=x1;
  stone(g,x,end,y0,y1,w,wave);x=end
 }
}
function terrain(){
 const breaks=[[0,1.38,3.18,4.37,6.11,7.79,9.3,10.48,12.25,14.18,15.46,17.5],
 [17.5,18.55,19.36,20.86,21.67,22.72,24.3,25.32,26.61,27.7,28.46,29.89,30.85,32.28,33.93,35],
 [35,36.8,38.04,39.43,40.5,41.55,42.96,44.6,46.19,47.48,48.6,50.2,51.25,52.5],
 [52.5,54.76,57.79,59.68,62.64,64.68,67.63,70]];
 for(let w=0;w<4;w++){
  let ys=breaks[w];
  for(let i=1;i<ys.length;i++){
   let a=ys[i-1],b=ys[i],cave=w===2&&a>=41.55&&a<44.6;
   for(let [u,v] of cave?[[-10,-1.12],[1.12,10]]:[[-10,10]]){
    let d=b===70?.115:0;
    mesh(0,g=>g.box([(u+v)/2,(a+b-d)/2,-1.56],[v-u,b-a-d,2.52],['#788381','#b55841','#283449','#429bd4'][w]),'core');
    mesh(0,g=>stripe(g,w,u,v,a,b,i),'face')
   }
   for(let s of [-1,1]){
    let r=rr(.55,1.25);
    mesh(1,g=>stone(g,s*9.68-r,s*9.68+r,a-.32,b+.09,w,()=>0,rr(.38,1.08)),'edges')
   }
  }
 }
}
function capRock(g,x,y,w,z,depth=.54,h=.51,b=0){
 let pts=[[-.54,-.22],[-.40,-.7],[.19,-.82],[.52,-.55],[.55,.05],[.45,.68],[.13,1],[-.29,.91],[-.53,.39]],
 ring=(r,k,t)=>pts.map(([a,c])=>[x+a*w*r,y+k+(t?rr(-.034,.033):0),z+depth*c*r]),
 B=ring(.69,-h,1),C=ring(.94,-h*.48,1),D=ring(1,-.114,1),E=ring(1.024,-.07,1),F=ring(.935,.018,0),col=pick(rockColors[b]),top=caps[b];
 for(let i=0;i<pts.length;i++){
  let j=(i+1)%pts.length;
  g.quad(B[i],B[j],C[j],C[i],tone(col,.78));
  g.quad(C[i],C[j],D[j],D[i],col);
  g.quad(D[i],D[j],E[j],E[i],tone(top,b===0?.68:.88));
  g.quad(E[i],E[j],F[j],F[i],top);
  g.tri(F[i],F[j],[x,y+.018,z],top);g.tri(B[i],B[j],[x,y-h,z],tone(col,.69))
 }
}
function shelf(w,x,y,width,z=.19,d=.57,h=.5){
 mesh(2,g=>capRock(g,x,y,width,z,d,h,w),'shelf')
}
function pine(g,x,y,z,s,snow){
 g.tube([x,y,z],[x,y+1.6*s,z],s*.108,s*.06,'#705047',6,false);
 for(let i=0;i<3;i++){
  let r=(.65-.118*i)*s,Y=y+(.36+i*.51)*s;
  g.tube([x,Y,z],[x,Y+1.2*s,z],r,0,['#195050','#196061','#267475'][i],8);
  if(snow)g.tube([x,Y+.2*s,z],[x,Y+1.22*s,z],r*.92,0,'#e1f4ff',8)
 }
}
function flag(g,x,y,z,h,s){
 let A=[x,y,z],B=[x,y+h,z],a=h*.035;
 g.tube(A,B,a,a*.81,'#654945',7);g.ell(B,[a*1.45,a*1.45,a*1.45],'#ffc334',7,4);
 let pt=(u,v,d)=>[x+s*u*h,y+h*(.96-v),z+h*d];
 g.quad(pt(0,0,0),pt(.22,.03,.095),pt(.22,.305,.095),pt(0,.27,0),'#ff572a');
 g.quad(pt(.22,.03,.095),pt(.4,0,.05),pt(.38,.275,.05),pt(.22,.305,.095),'#eb321c');
 g.tri(pt(.39,0,.05),pt(.59,.08,.08),pt(.38,.18,.05),'#ff5222');g.tri(pt(.39,.115,.05),pt(.59,.3,.08),pt(.38,.275,.05),'#ff5222');
 g.tri(pt(.046,.206,.025),pt(.138,.07,.07),pt(.209,.226,.103),'#fff7cd')
}
function decks(){
 for(let m=0;m<=4;m++){
  let y=H*m,k=Math.max(0,m-1),top=caps[k];
  let z=x=>m===0?5.8:mix(opt.notch??.51,1.37,   /* (FoxSports: a narrow step where a route passes) */smooth((laneDist(x)-.54)/.89));
  for(let i=-10;i<10;i++){
   mesh(0,g=>{
    for(let n=0;n<3;n++){
     let a=i+n/3,b=i+(n+1)/3,d=z(a),e=z(b),c=pick(rockColors[k]),
     p=(x,z)=>[[x,y,-.55],[x,y,z-.063],[x,y-.085,z],[x,y-.19,z-.03],[x,y-.44,z*.74],[x,y-.79,-.08]],
     A=p(a,d),B=p(b,e);
     [top,top,tone(top,.79),tone(c,.97),tone(c,.76)].forEach((col,j)=>g.quad(A[j],B[j],B[j+1],A[j+1],col))
    }
   },'deck')
  }
  for(let s of [-1,1]){
   mesh(2,g=>flag(g,s*6.4,y,.8,m===4?2.45:1.6,s),'flag');
   if(!m)continue;
   for(let i=0;i<4;i++){let x=s*(7.5+i*.67);
    if(k===0)mesh(4,g=>garden(g,x,y,.81,.74,pick(['flower','fern']),Math.floor(x*103)));
    if(k===1&&i%2===0)mesh(3,g=>ruin(g,x,y,.47,.8,i===0?'broken':'cactus',i+11));
    if(k===2&&i%2===0)mesh(3,g=>pine(g,x,y,.52,.62+i*.15,true));
    if(k===3)mesh(3,g=>crystals(g,x,y,.35,.68))
   }
  }
 }
 mesh(0,g=>{g.box([0,70-.125,-1.55],[20,.24,2.54],'#eefaff');flag(g,0,70,.01,2.36,1)},'summit');
 mesh(0,g=>g.box([0,-1.19,2],[42,1,14],'#85c342'),'meadow');
 for(let s of [-1,1]){
  for(let i=0;i<7;i++){
   let x=s*(6+i*.8);
   mesh(3,g=>{
    garden(g,x,0,rr(.62,2.2),rr(.87,1.86),i%2?'tree':'fern',i*19+3);
    garden(g,x,0,2.8,rr(.7,1.1),'flower',i*11+23)
   })
  }
  for(let i=0;i<3;i++){
   let x=s*(5.6+i*1.46);mesh(2,g=>{
    g.box([x,.53,3.25],[.166,1.06,.166],'#925327');g.box([x,1.047,3.25],[.19,.084,.19],'#d08c43');
    if(i===2)return;
    for(let y of [.35,.83])g.box([x+s*.73,y,3.19],[1.45,.153,.1],'#bc793b')
   })
  }
 }
 for(let i=-7;i<=7;i++){let x=i*.89;if(laneDist(x)>.65)mesh(4,g=>garden(g,x,0,1.04,.79,i%2?'flower':'grass',i+102))}
}
function greenery(){
 let places=[[-3.04,1.33,1.77],[.18,2.88,1.54],[3.32,1.91,1.76],[-3.2,5.51,1.7],[.1,7.12,1.51],[3.09,5.04,1.59],
 [-3.02,9.24,1.62],[-.12,10.5,1.64],[3.1,8.75,1.72],[-3.2,13.66,1.87],[.1,15.43,1.5],[3.19,13.07,1.67]];
 for(let s of [-1,1]){
  for(let i=0;i<8;i++)places.push([s*rr(6.82,8.24),1.2+i*2.06+rr(-.44,.35),rr(2.4,3.52)])
 }
 places.forEach(([x,y,d],i)=>{
  let side=abs(x)>5;
  shelf(0,x,y,d,.185,side?.87:.5,rr(.4,.76));
  mesh(3,g=>garden(g,x-.17,y,.28,side?1.36:.92,i%2?'fern':'flower',12+i),'plant');
  mesh(4,g=>garden(g,x+.36,y,.35,side?1:.86,i%2?'flower':'grass',14+i*4),'plant');
  if(i%3!==2||side)mesh(4,g=>garden(g,x+rr(-.24,.27),y-.07,side?1.08:.724,rr(.58,1.12),'vine',14+i),'vine');
  if(side){
   mesh(3,g=>garden(g,x+Math.sign(x)*.68,y,.17,rr(.69,1.35),'tree',i*151),'tree');
   mesh(4,g=>garden(g,x-.74,y,.44,1,'fern',i*81),'plant')
  }
 });
 for(let i=0;i<42;i++){
  let x=pick([-6.1,-3.1,0,3.1,6.1])+rr(-.3,.3),y=rr(.84,16.9);
  mesh(5,g=>{
   g.ell([x,y,.04],[rr(.23,.48),.094,.19],pick(['#75aa28','#8ecb37','#6caf29']),7,3);
   garden(g,x,y+.04,.14,rr(.35,.91),'grass',i*7+1)
  },'moss')
 }
}
function desert(){
 function relic(x,y,s,type,w){
  if(y!==H)shelf(1,x,y,w,.24,.8,.58);
  mesh(3,g=>ruin(g,x,y,.45,s,type,Math.floor(230*x+y*5)),'relic')
 }
 for(let d of [-1,1]){
  relic(d*7.9,d<0?19.1:22.3,.96,'arch',4.26);
  relic(d*7.39,d<0?26.4:28.84,1.27,'pillar',2.24);
  relic(d*8.83,d<0?26.4:28.84,1.13,'broken',1.8);
  relic(d*6.53,d<0?22.39:19.2,.96,'cactus',1.7);
  relic(d*7.38,31.98,.83,'cactus',2);
  relic(d*3.06,17.5,.87,d===1?'broken':'pillar',1.6);
  relic(d*3.08,d<0?21.98:23,.97,d===1?'pillar':'tablet',1.66);
  relic(d*3.11,d<0?26.17:28.61,.89,d===1?'cactus':'pillar',1.68);
  relic(d*3.11,32.23,.85,d===1?'tablet':'broken',1.65)
 }
 relic(0,19.53,.81,'cactus',1.67);relic(0,24.16,1.04,'broken',1.6);
 relic(0,29.65,.94,'tablet',1.67);
 for(let i=0;i<40;i++){let x=pick([-6,-3.1,0,3.1,6])+rr(-.44,.44),y=rr(17.85,34.8);
  mesh(5,g=>{for(let k=0;k<3;k++)g.ell([x+.175*k,y+rr(-.06,.06),.067],[.13,.089,.148],pick(rockColors[1]),5,3)},'chips')
 }
}




function crystals(g,x,y,z,s){
 for(let i=0;i<4;i++){
  const a=rr(-.48,.48)*s,h=rr(.31,1.18)*s,r=rr(.12,.22)*s,
    A=[x+a*.55,y,z+i*.07],B=[x+a*1.14,y+h,z+i*.07];
  g.tube(A,B,r,r*.75,pick(['#50b4f4','#76edfb','#aaeaff']),5,false);
  g.tube(B,[B[0]+a*.12,y+h+r*1.47,B[2]],r*.75,0,'#e1ffff',5,false)
 }
}
function icicles(g,x,y,z,d,n){
 for(let i=0;i<n;i++){
  let a=x+d*((i+.41)/n-.5),r=d/n*rr(.21,.56),h=rr(.27,1.14)*Math.min(1,d*.56),b=rr(-.084,.07);
  g.tube([a,y,z+b],[a-.024,y-h,z+b-.02],r,.012,pick(['#adf4ff','#92e5ff','#e1ffff','#76cbff']),5,false)
 }
}
function alpine(){
 for(let w of [2,3]){
  let icy=w===3;
  for(let col of [-2,-1,0,1,2]){
   let outer=abs(col)===2;
   for(let j=0;j<(outer?7:4);j++){
    let x=col*(outer?3.77:3.1)+rr(-.107,.12),y=w*H+(outer?2.36:3.92)*(j+.61)+rr(-.54,.48);
    if(w===2&&col===0&&y>40&&y<46.7)continue;
    let d=outer?rr(3.2,3.98):rr(1.34,1.72);
    shelf(w,x,y,d,.19,.66,rr(.32,.68));
    if(icy||outer)mesh(3,g=>icicles(g,x,y-.07,.82,d*.87,outer?15:7),'ice');
    if(outer||j%2===0)mesh(3,g=>{
     if(icy)crystals(g,x,y,.33,rr(.7,1.24));
     else pine(g,x,y,.34,outer?rr(.8,1.21):rr(.51,.68),true)
    },'spire');
    if(outer)mesh(3,g=>{
     if(icy)crystals(g,x-1,y,.34,1.28);
     else pine(g,x+.97,y,.23,.69,true)
    },'spire')
   }
  }
  for(let i=0;i<56;i++){
   let x=rr(-9.8,9.8),y=H*w+rr(.65,17.33);
   if(x>-1.19&&x<1.19&&y>40.66&&y<45.12)continue;
   if(laneDist(x)<.68)continue;
   mesh(4,g=>{
    if(!icy||i%3===0)g.ell([x,y,.11],[rr(.26,.65),.14,.28],caps[w],7,3);
    if(icy)icicles(g,x,y,.26,.62,4)
   },'frost')
  }
 }
 for(let s of [-1,1]){
  for(let x of [1.32,4.35,7.5])mesh(2,g=>icicles(g,s*x,69.91,x>7?1.18:.43,2.7,13));
  mesh(3,g=>pine(g,s*3.1,35,.6,.81,true))
 }
}
function cave(){
 mesh(0,g=>{
  let Y=41.55;
  g.box([0,Y+1.53,-2.14],[2.5,3.09,.21],'#100f20');
  for(let i=0;i<8;i++){
   let a=PI*i/8,b=a+PI/8;
   let pt=(u,r,z)=>[cos(u)*r,Y+1.43+sin(u)*r*1.22,z];
   g.quad(pt(a,1.25,-2.15),pt(b,1.25,-2.15),pt(b,1.15,.03),pt(a,1.15,.03),'#30273a');
   g.tri(pt(a,1,0),pt(b,1,0),[0,Y+1.48,-1.92],'#242335')
  }
  for(let s of [-1,1]){
   g.box([s*1.14,Y+.77,-1],[.18,1.68,2.24],'#312b39');
   for(let i=0;i<4;i++)g.ell([s*1.088,Y+i*.46+.168,.055],[.267,.32,.271],pick(rockColors[2]),7,4)
  }
  for(let i=0;i<9;i++){
   let a=PI*i/8;
   g.ell([1.13*cos(a),Y+1.59+sin(a)*1.21,.09],[.38,.36,.33],pick(rockColors[2]),7,4)
  }
  for(let s of [-1,1])g.box([s*.79,44.22,-.44],[.93,.78,.62],'#414d65');
  capRock(g,0,Y,2.71,-.51,2.02,.71,2);
  g.box([0,Y,-.45],[2.23,.09,2.67],'#674237');
  for(let i=0;i<9;i++){
   let a=i*TAU/9;
   g.ell([.496*cos(a),Y+.09,.49+.45*sin(a)],[.142,.129,.15],pick(['#675364','#987067','#795554']),6,3)
  }
  for(let i=0;i<4;i++){
   let x=i%2?.32:-.32;
   g.tube([x,Y+.13,.45+(i<2?.34:-.34)],[0,Y+.43,.48],.076,.067,'#9b4722',6);
  }
  for(let i=0;i<5;i++){
   let u=(i-2)*.44;
   g.ell([u,44.36+.175*(1-abs(u)),.192],[.41,.148,.35],'#f4fcff',7,3)
  }
  icicles(g,0,44.32,.42,1.56,8)
 },'cave')
}
function blaze(g,t){
 let y=41.73;
 for(let i=0;i<8;i++){
  let a=i*2.452+t*.6,v=.177*sin(a),h=.39+.28*(1+sin(a+t*7.7))*.5+(i===0?.34:0);
  let u=[v,y,.52+.154*cos(a)],m=[v+.056*sin(a*7+t*4),y+h*.41,u[2]+.051];
  let z=i%3?'#ff7b12':'#ffc927';
  g.tube(u,m,.11,.149,z,5,false);g.tube(m,[m[0]+.12*sin(t*4+i),y+h,m[2]],.149,0,z,5,false)
 }
 g.ell([0,y+.23,.794],[.146,.23,.08],'#fff499',7,4);
 for(let i=0;i<14;i++){
  let p=(t*1.13+i*.236)%1;
  g.ell([.228*sin(i*7+p*4),y+.51+p*.92,.55+.13*cos(i)],[.017,.04,.019],i%2?'#ffb331':'#ff660b',4,2)
 }
}
function scenery(){
 for(let side of [-1,1]){
  for(let i=0;i<18;i++){
   let x=side*rr(10.2,58),h=rr(13,66),w=rr(3,10),z=rr(-29,-11);
   mesh(1,g=>{
    let n=7,top=[x+rr(-2,2),h,z];
    for(let k=0;k<n;k++){
     let A=[x+w*cos(TAU*k/n),-5,z+w*sin(TAU*k/n)],B=[x+w*cos(TAU*(k+1)/n),-5,z+w*sin(TAU*(k+1)/n)],
     c=lerp3(A,top,rr(.76,.88)),d=lerp3(B,top,rr(.76,.88));
     g.quad(A,B,d,c,h<22?'#63a597':'#6987ba');g.tri(c,d,top,'#f3fcff')
    }
   },'mountain')
  }
  for(let i=0;i<12;i++){
   let x=side*rr(11,26),y=rr(4,84),z=rr(-20,-8);
   mesh(5,g=>{for(let k=0;k<4;k++)g.ell([x+2.25*k,y,z],[3,rr(.68,1.7),2],'#fffaff',7,3)},'cloud')
  }
 }
}
function build(){
 terrain();decks();greenery();desert();alpine();cave();scenery();
 if(!opt.noGrips)for(let l=0;l<4;l++)for(let n=1;n<=160;n+=4){   /* (FoxSports: our own holds) */
  let group=mesh(1,g=>{for(let i=0;i<4;i++)mount(g,l,n+i,false)},'grips');
  let low=mesh(1,g=>{for(let i=0;i<4;i++)mount(g,l,n+i,true)},'simple');
  group.simple=low;low.alt=true;
 }
 objects.sort((a,b)=>a.rank-b.rank);
 if(opt.far)makeDistantView()
}
// Lightweight silhouettes keep the landmarks in every zone visible at map scale.
function makeDistantView(){
 let cache=[];
 for(let obj of objects){
  if(obj.alt)continue;
  if(obj.simple){cache.push(obj.simple);continue}
  let g=new Geometry(),[x,y,z]=obj.mid,[w,h,d]=obj.half;
  const b=Math.min(3,Math.max(0,Math.floor(y/H))),v=obj.tag;
  if(v==='face'||v==='edges'){
   let a=obj.data;
   for(let i=0;i<obj.count*9;i+=27){
    if(a[i+2]<-.24||a[i+11]<-.24||a[i+20]<-.24)continue;
    if(a[i+8]<.64)continue;
    if((a[i+2]+a[i+11]+a[i+20])/3<(v==='face'?-.04:z+.12))continue;
    g.tri(a.slice(i,i+3),a.slice(i+9,i+12),a.slice(i+18,i+21),a.slice(i+3,i+6))
   }
  }else if(v==='shelf'){
   g.box([x,y,z],[w*1.82,h*1.7,d*1.75],rockColors[b][1]);
   g.box([x,y+h-.064,z],[w*1.96,.14,d*1.86],caps[b])
  }else if(v==='plant'||v==='tree'||v==='vine'){
   g.ell([x,y,z],[w,h,d],v==='vine'?'#6ac83f':v==='tree'?'#45952a':'#95d328',5,3)
  }else if(v==='ice'||v==='spire'){
   if(v==='ice'){
    for(let i=-1;i<=1;i++)g.tube([x+i*w*.6,y+h,z],[x+i*w*.6,y-h,z],w*.26,0,'#b2f6ff',4,false)
   }else{
    g.tube([x,y-h,z],[x,y+h,z],w,0,b===2?'#155e59':'#72defb',6,false);
    g.tube([x,y-h*.33,z],[x,y+h,z],w*.8,0,'#e1fcff',6,false)
   }
  }else if(v==='relic'&&obj.count>1200){
   for(let s of [-1,1])g.box([x+s*w*.73,y,z],[w*.48,h*2,d*2],'#ffce94');
   g.box([x,y+h*.76,z],[w*2,h*.45,d*2],'#f4cb92')
  }else if(v==='relic'){
   g.box([x,y,z],[w*1.79,h*2,d*1.83],d<.23?'#389775':'#edc586')
  }else if(v==='cloud'||v==='chips'||v==='frost'||v==='moss')continue;
  else if(!v&&y<4&&obj.count>100){g.ell([x,y,z],[w,h,d],'#5cbe35',5,3)}
  else{cache.push(obj);continue}
  if(g.count){g.alt=true;g.rank=obj.rank;g.tag='lod';objects.push(g.finish());cache.push(g)}
 }
 objects.far=cache
}
function choose(cam,extra){
 let remaining=43500-extra,vis=[],far=cam.d>31;
 for(let o of (far?objects.far:objects)){
  if(!far&&o.alt)continue;
  if(!far&&cam.d>21&&o.simple)o=o.simple;
  if(!cam.canSee(o))continue;
  if(o.count>remaining*3)continue;
  remaining-=o.count/3;vis.push(o)
 }
 return vis
}


  build();
  const bake = () => { const main = objects.filter((o) => !o.alt && o.max[2] > -.5), sun = depthMap(1280, 4096, 52, -12, -4); for (const o of main) sun.add(o); buildAO(main); return sun; };   // (his start(): the sun's shadow map, the contact shading)
  return { objects, bake, H, STEP, lip, pathX, laneDist, blaze, Geometry, rgb, rockColors, caps };
}
