// keepswap.mjs - put a new bike into a ride file and keep every other byte of the rider (the preferred swap since 2026-12-06).
//   node keepswap.mjs <ride.glb> <bike.glb> <out.glb> [--gltfpack <cli.js or exe>] [--packed <bike-packed.glb>]
// ride.glb : a packed ride file (gltfpack -cc), e.g. sports/snow/models/mtb/foxino-ride.glb, with any morphs (sparse or not) and clips
// bike.glb : the bike exported by build_bike.py (plain floats, meshes on nodes named frame/fork_bars/... in that node's local space)
// What it does:
//  1. packs the bike alone with gltfpack -cc -kn -km -ke (meshopt + quantization, the game's loader decodes it);
//  2. copies the packed bike's compressed bufferViews and accessors into the ride file, untouched;
//  3. each bike part's mesh in the ride gets the new primitives, and its unnamed mesh node (the child of the named part node) gets the
//     packed bike's dequantisation translation/scale; the named nodes are never touched;
//  4. the material "Bike" becomes the packed bike's (white, vertex colours, no picture); the BikePalette picture is dropped;
//  5. drops accessors, pictures and bufferViews nothing uses any more and repacks the BIN chunk view by view: every kept view's bytes are
//     copied verbatim (body, skin, morph targets incl. sparse ones, clips, pictures stay byte-identical; only offsets change).
// Cost: the old bike's vertices live inside bufferViews it shares with the body, so those bytes stay in the file unused (about 30 KB).
// Check the result with keepcheck.mjs (byte identity), semcmp.mjs and contact.mjs.
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { readGLB, writeGLB } from './glbio.mjs';

const PARTS = ['frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R', 'pegs'];
const args = process.argv.slice(2), flag = (k) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : null; };
const GP = flag('--gltfpack') || process.env.GLTFPACK || path.join(process.env.LOCALAPPDATA || '', 'npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack/cli.js');
let packed = flag('--packed');
const [RIDE, BIKE, OUT] = args;
if (!OUT) { console.error('usage: node keepswap.mjs ride.glb bike.glb out.glb [--gltfpack cli.js] [--packed bike-packed.glb]'); process.exit(1); }

// 1. pack the bike alone
const tmpPacked = !packed;
if (!packed) {
  packed = OUT.replace(/\.glb$/, '.bikepk.tmp.glb');
  const a = ['-i', BIKE, '-o', packed, '-cc', '-kn', '-km', '-ke'];
  const t = GP.endsWith('.js') ? execFileSync(process.execPath, [GP, ...a], { encoding: 'utf8' }) : execFileSync(GP, a, { encoding: 'utf8' });
  if (t.trim()) console.log(t.trim());
}
const R = readGLB(RIDE), P = readGLB(packed), J = R.json, PJ = P.json;
if (tmpPacked) fs.unlinkSync(packed);

const fallbackIdx = (j) => (j.buffers || []).findIndex((b) => b.extensions && b.extensions.EXT_meshopt_compression && b.extensions.EXT_meshopt_compression.fallback);
if (J.buffers.length > 2 || PJ.buffers.length > 2) throw new Error('expected one data buffer (+ one meshopt fallback buffer)');
const rFb = fallbackIdx(J), pFb = fallbackIdx(PJ);
if (pFb >= 0 && rFb < 0) throw new Error('ride has no meshopt fallback buffer');

// the bytes in buffer 0 that a view owns (compressed data for meshopt views)
const own = (j, bin, v) => { const e = v.extensions && v.extensions.EXT_meshopt_compression; const o = e ? e.byteOffset || 0 : v.byteOffset || 0, l = e ? e.byteLength : v.byteLength; return bin.subarray(o, o + l); };

// 2. append the packed bike's views and accessors
const viewBase = J.bufferViews.length, accBase = J.accessors.length;
const newViewBytes = new Map(); // view index -> bytes it owns in buffer 0 (for the repack below)
J.bufferViews.forEach((v, i) => newViewBytes.set(i, own(J, R.bin, v)));
PJ.bufferViews.forEach((v, i) => {
  const c = JSON.parse(JSON.stringify(v));
  if (c.extensions && c.extensions.EXT_meshopt_compression) { c.buffer = rFb; c.extensions.EXT_meshopt_compression.buffer = 0; } else c.buffer = 0;
  J.bufferViews.push(c); newViewBytes.set(viewBase + i, own(PJ, P.bin, v));
});
PJ.accessors.forEach((a) => { const c = JSON.parse(JSON.stringify(a)); if (c.bufferView != null) c.bufferView += viewBase;
  if (c.sparse) { c.sparse.indices.bufferView += viewBase; c.sparse.values.bufferView += viewBase; } J.accessors.push(c); });

// 3. the parts
let bikeMat = J.materials.findIndex((m) => m.name === 'Bike');
if (bikeMat < 0) { bikeMat = J.materials.length; J.materials.push({}); }
const pMat = PJ.materials.find((m) => m.name === 'Bike') || PJ.materials[0];
J.materials[bikeMat] = JSON.parse(JSON.stringify(pMat)); J.materials[bikeMat].name = 'Bike';
const parentOf = (j) => { const m = new Map(); j.nodes.forEach((n, i) => (n.children || []).forEach((c) => m.set(c, i))); return m; };
const meshChild = (j, ni) => { const n = j.nodes[ni]; if (n.mesh != null) return ni; const k = (n.children || []).filter((c) => j.nodes[c].mesh != null && !j.nodes[c].name); if (k.length !== 1) throw new Error('node ' + n.name + ': expected one unnamed mesh child'); return k[0]; };
const report = {};
for (const part of PARTS) {
  const ri = J.nodes.findIndex((n) => n.name === part); if (ri < 0) continue;
  const pi = PJ.nodes.findIndex((n) => n.name === part || (n.name || '').split('.')[0] === part);
  if (pi < 0) throw new Error(`the bike has no ${part}, but the ride file has that node`);
  const rm = meshChild(J, ri), pm = meshChild(PJ, pi);
  if (rm === ri || pm === pi) throw new Error(part + ': mesh directly on the named node (not the gltfpack layout)');
  const users = J.nodes.filter((n) => n.mesh === J.nodes[rm].mesh).length; if (users !== 1) throw new Error(part + ': mesh used by ' + users + ' nodes');
  const prims = PJ.meshes[PJ.nodes[pm].mesh].primitives.map((p) => {
    const q = { attributes: {} }; for (const [k, a] of Object.entries(p.attributes)) q.attributes[k] = a + accBase;
    if (p.indices != null) q.indices = p.indices + accBase; if (p.mode != null) q.mode = p.mode; q.material = bikeMat; return q; });
  const old = J.meshes[J.nodes[rm].mesh]; J.meshes[J.nodes[rm].mesh] = Object.assign(old.name ? { name: old.name } : {}, { primitives: prims });
  const dst = J.nodes[rm], src = PJ.nodes[pm];
  for (const k of ['translation', 'rotation', 'scale', 'matrix']) { if (src[k]) dst[k] = src[k].slice(); else delete dst[k]; }
  report[part] = prims.reduce((s, p) => s + PJ.accessors[p.indices - accBase].count / 3, 0);
}

// 5a. drop accessors nothing uses
const usedA = new Set();
J.meshes.forEach((m) => m.primitives.forEach((p) => { Object.values(p.attributes).forEach((a) => usedA.add(a)); if (p.indices != null) usedA.add(p.indices); (p.targets || []).forEach((t) => Object.values(t).forEach((a) => usedA.add(a))); }));
(J.animations || []).forEach((a) => a.samplers.forEach((s) => { usedA.add(s.input); usedA.add(s.output); }));
(J.skins || []).forEach((s) => { if (s.inverseBindMatrices != null) usedA.add(s.inverseBindMatrices); });
const aMap = new Map(), acc = []; J.accessors.forEach((a, i) => { if (usedA.has(i)) { aMap.set(i, acc.length); acc.push(a); } });
const RA = (i) => aMap.get(i);
J.meshes.forEach((m) => m.primitives.forEach((p) => { for (const k in p.attributes) p.attributes[k] = RA(p.attributes[k]); if (p.indices != null) p.indices = RA(p.indices); (p.targets || []).forEach((t) => { for (const k in t) t[k] = RA(t[k]); }); }));
(J.animations || []).forEach((a) => a.samplers.forEach((s) => { s.input = RA(s.input); s.output = RA(s.output); }));
(J.skins || []).forEach((s) => { if (s.inverseBindMatrices != null) s.inverseBindMatrices = RA(s.inverseBindMatrices); });
J.accessors = acc;

// 5b. drop textures / images / samplers nothing uses
const texRefs = []; const walk = (o) => { if (!o || typeof o !== 'object') return; for (const [k, v] of Object.entries(o)) { if (/Texture$/.test(k) && v && typeof v.index === 'number') texRefs.push(v); walk(v); } };
J.materials.forEach(walk);
if (J.textures) {
  const usedT = new Set(texRefs.map((t) => t.index)), tMap = new Map(), tex = [];
  J.textures.forEach((t, i) => { if (usedT.has(i)) { tMap.set(i, tex.length); tex.push(t); } }); texRefs.forEach((t) => { t.index = tMap.get(t.index); });
  const usedI = new Set(tex.map((t) => t.source)), usedS = new Set(tex.map((t) => t.sampler).filter((s) => s != null));
  const iMap = new Map(), imgs = []; (J.images || []).forEach((im, i) => { if (usedI.has(i)) { iMap.set(i, imgs.length); imgs.push(im); } });
  const sMap = new Map(), smp = []; (J.samplers || []).forEach((s, i) => { if (usedS.has(i)) { sMap.set(i, smp.length); smp.push(s); } });
  tex.forEach((t) => { t.source = iMap.get(t.source); if (t.sampler != null) t.sampler = sMap.get(t.sampler); });
  J.textures = tex; J.images = imgs; J.samplers = smp; for (const k of ['textures', 'images', 'samplers']) if (!J[k].length) delete J[k];
}
const ttUsed = JSON.stringify(J.materials).includes('KHR_texture_transform');
for (const k of ['extensionsUsed', 'extensionsRequired']) if (J[k]) { if (!ttUsed) J[k] = J[k].filter((e) => e !== 'KHR_texture_transform'); if (!J[k].length) delete J[k]; }

// 5c. drop views nothing uses and repack buffer 0 (and the fallback buffer's layout) view by view, bytes copied verbatim
const usedV = new Set(); J.accessors.forEach((a) => { if (a.bufferView != null) usedV.add(a.bufferView); if (a.sparse) { usedV.add(a.sparse.indices.bufferView); usedV.add(a.sparse.values.bufferView); } });
(J.images || []).forEach((im) => { if (im.bufferView != null) usedV.add(im.bufferView); });
const vMap = new Map(), views = [], chunks = []; let off = 0, fbOff = 0;
const al = (x, n) => x + ((n - (x % n)) % n);
J.bufferViews.forEach((v, i) => {
  if (!usedV.has(i)) return; vMap.set(i, views.length);
  const bytes = newViewBytes.get(i), e = v.extensions && v.extensions.EXT_meshopt_compression;
  const o = al(off, 4); if (o > off) chunks.push(new Uint8Array(o - off)); chunks.push(bytes); off = o + bytes.byteLength;
  if (e) { e.byteOffset = o; fbOff = al(fbOff, 4); v.byteOffset = fbOff; fbOff += v.byteLength; } else v.byteOffset = o;
  views.push(v);
});
J.accessors.forEach((a) => { if (a.bufferView != null) a.bufferView = vMap.get(a.bufferView); if (a.sparse) { a.sparse.indices.bufferView = vMap.get(a.sparse.indices.bufferView); a.sparse.values.bufferView = vMap.get(a.sparse.values.bufferView); } });
(J.images || []).forEach((im) => { if (im.bufferView != null) im.bufferView = vMap.get(im.bufferView); });
J.bufferViews = views;
const padEnd = al(off, 4) - off; if (padEnd) { chunks.push(new Uint8Array(padEnd)); off += padEnd; }
const bin = new Uint8Array(off); { let o = 0; for (const c of chunks) { bin.set(c, o); o += c.byteLength; } }
J.buffers[0].byteLength = off; if (rFb >= 0) J.buffers[rFb].byteLength = fbOff;
writeGLB(J, bin, OUT);
console.log(JSON.stringify({ out: OUT, bytes: fs.statSync(OUT).size, bikeTris: report, totalBike: Object.values(report).reduce((a, b) => a + b, 0), views: views.length, accessors: J.accessors.length }));
