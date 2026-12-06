// ot_hare_joints.mjs <hare-ride.glb> <out.json>: hare's skin joints (order, parents, rest world positions) -> hare-joints.json (used by ot_rig.py)
import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const { decodeGLB } = await import(pathToFileURL(path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..', 'mtb-bike', 'glbio.mjs')).href);
import fs from 'fs';
const doc = await decodeGLB(process.argv[2]); const j = doc.json;
const par = {}; j.nodes.forEach((n,i)=>(n.children||[]).forEach(c=>par[c]=i));
// 4x4 column-major helpers
const mul=(a,b)=>{const o=new Array(16).fill(0);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o;};
const trs=(n)=>{const t=n.translation||[0,0,0],q=n.rotation||[0,0,0,1],s=n.scale||[1,1,1];const[x,y,z,w]=q;
 const R=[1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w),0, 2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w),0, 2*(x*z+y*w),2*(y*z-x*w),1-2*(x*x+y*y),0, t[0],t[1],t[2],1];
 for(let c=0;c<3;c++)for(let r=0;r<3;r++)R[c*4+r]*=s[c];return R;};
const arm = j.nodes.findIndex(n=>n.name==='Armature');
const W=(i)=> (i===arm||par[i]===undefined)? [1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1] : mul(W(par[i]), trs(j.nodes[i]));
const sk=j.skins[0]; const ibm=doc.data.get(sk.inverseBindMatrices).array;
const out={};
sk.joints.forEach((ji,k)=>{const w=W(ji); const ib=Array.from(ibm.slice(k*16,k*16+16)); const id=mul(w,ib); const err=Math.max(...id.map((v,i)=>Math.abs(v-([0,5,10,15].includes(i)?1:0))));
 out[j.nodes[ji].name]={p:[w[12],w[13],w[14]].map(v=>+v.toFixed(4)), parent:j.nodes[par[ji]].name, r:j.nodes[ji].rotation||[0,0,0,1], t:j.nodes[ji].translation, bindErr:+err.toFixed(5)};});
fs.writeFileSync(process.argv[3], JSON.stringify(out,null,0));
for (const [k,v] of Object.entries(out)) if(!/Hand[A-Z]|HandThumb|HandIndex|HandRing|HandPinky|HandMiddle[234]|_end|Top_End|HeadTop/.test(k)) console.log(k.replace('mixamorig:',''), v.p.join(','), 'par', v.parent.replace('mixamorig:',''), 'bindErr', v.bindErr);
// mesh bbox in armature space
const mi = j.nodes.findIndex(n=>n.skin!==undefined); const pos = doc.data.get(j.meshes[j.nodes[mi].mesh].primitives[0].attributes.POSITION).array;
const mn=[1e9,1e9,1e9], mx=[-1e9,-1e9,-1e9]; for(let i=0;i<pos.length;i+=3)for(let c=0;c<3;c++){mn[c]=Math.min(mn[c],pos[i+c]);mx[c]=Math.max(mx[c],pos[i+c]);}
console.log('mesh bbox (mesh space, = armature space?)', mn.map(v=>v.toFixed(3)), mx.map(v=>v.toFixed(3)), 'meshnode parent', j.nodes[par[mi]].name);
console.log('names', sk.joints.map(i=>j.nodes[i].name.replace('mixamorig:','')).join(' '));
{ const k=0, ji=sk.joints[k]; const w=W(ji); console.log('W', w.map(v=>v.toFixed(3)).join(' ')); console.log('IBM', Array.from(ibm.slice(0,16)).map(v=>v.toFixed(3)).join(' ')); console.log('W*IBM', mul(w,Array.from(ibm.slice(0,16))).map(v=>v.toFixed(3)).join(' ')); console.log('hips rot', JSON.stringify(j.nodes[ji].rotation)); }
