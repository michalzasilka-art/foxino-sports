// glbio.mjs - small GLB reader/writer for the MTB ride files (no npm packages; the meshopt decoder is vendored in lib/).
// readGLB(file) -> { json, bin }            (the raw chunks)
// decodeGLB(file) -> doc                    (every EXT_meshopt_compression view decoded, every quantized vertex stream turned
//                                            into float32 with the mesh node's dequantisation TRS and the KHR_texture_transform
//                                            baked in, so Blender and gltfpack read it without any extension)
// writeDoc(doc, file)                       (packs every accessor into its own tight bufferView)
// A doc is { json, data: Map(accessorIndex -> {array, comps, type, componentType, normalized}), images: [Uint8Array] }.
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
let MD = null;
async function decoder() {
  if (!MD) { MD = (await import(pathToFileURL(path.join(HERE, 'lib', 'meshopt_decoder.module.js')).href)).MeshoptDecoder; await MD.ready; }
  return MD;
}

export function readGLB(file) {
  const b = fs.readFileSync(file);
  if (b.readUInt32LE(0) !== 0x46546c67) throw new Error('not a GLB: ' + file);
  const jl = b.readUInt32LE(12), json = JSON.parse(b.slice(20, 20 + jl).toString('utf8'));
  let bin = null; const o = 20 + jl;
  if (o < b.length) { const bl = b.readUInt32LE(o); bin = new Uint8Array(b.buffer, b.byteOffset + o + 8, bl); }
  return { json, bin };
}

export function writeGLB(json, bin, file) {
  const jb = Buffer.from(JSON.stringify(json), 'utf8'), jp = (4 - (jb.length % 4)) % 4;
  const bb = bin ? Buffer.from(bin.buffer, bin.byteOffset, bin.byteLength) : Buffer.alloc(0), bp = (4 - (bb.length % 4)) % 4;
  const total = 12 + 8 + jb.length + jp + (bin ? 8 + bb.length + bp : 0), out = Buffer.alloc(total);
  out.writeUInt32LE(0x46546c67, 0); out.writeUInt32LE(2, 4); out.writeUInt32LE(total, 8);
  out.writeUInt32LE(jb.length + jp, 12); out.writeUInt32LE(0x4e4f534a, 16); jb.copy(out, 20); out.fill(0x20, 20 + jb.length, 20 + jb.length + jp);
  if (bin) { const o = 20 + jb.length + jp; out.writeUInt32LE(bb.length + bp, o); out.writeUInt32LE(0x004e4942, o + 4); bb.copy(out, o + 8); }
  fs.writeFileSync(file, out);
}

const CT = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
export const NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
const norm = (ct, v) => ct === 5120 ? Math.max(v / 127, -1) : ct === 5121 ? v / 255 : ct === 5122 ? Math.max(v / 32767, -1) : ct === 5123 ? v / 65535 : v;

// decoded bytes of every bufferView
async function viewBytes(json, bin) {
  const out = [];
  for (const bv of json.bufferViews) {
    const ex = bv.extensions && bv.extensions.EXT_meshopt_compression;
    if (ex) {
      const D = await decoder(), dst = new Uint8Array(ex.count * ex.byteStride), src = bin.subarray(ex.byteOffset || 0, (ex.byteOffset || 0) + ex.byteLength);
      D.decodeGltfBuffer(dst, ex.count, ex.byteStride, src, ex.mode, ex.filter || 'NONE');
      out.push(dst);
    } else out.push(bin.subarray(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength));
  }
  return out;
}

// one accessor as a tight typed array (raw component values)
function readAccessor(json, views, i) {
  const a = json.accessors[i], C = CT[a.componentType], n = NC[a.type], cs = C.BYTES_PER_ELEMENT, arr = new C(a.count * n);
  const GET = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' };
  const dvOf = (vi) => { const b = views[vi]; return new DataView(b.buffer, b.byteOffset, b.byteLength); };
  if (a.bufferView != null) {
    const bv = json.bufferViews[a.bufferView], stride = bv.byteStride || n * cs, dv = dvOf(a.bufferView), base = a.byteOffset || 0, get = GET[a.componentType];
    for (let e = 0; e < a.count; e++) for (let c = 0; c < n; c++) arr[e * n + c] = dv[get](base + e * stride + c * cs, true);
  }
  if (a.sparse) { // sparse: the listed elements replace the base (zeros when there is no bufferView), e.g. face morph targets
    const s = a.sparse, di = dvOf(s.indices.bufferView), dv = dvOf(s.values.bufferView), io = s.indices.byteOffset || 0, vo = s.values.byteOffset || 0;
    const ic = CT[s.indices.componentType].BYTES_PER_ELEMENT, gi = GET[s.indices.componentType], get = GET[a.componentType];
    for (let k = 0; k < s.count; k++) { const e = di[gi](io + k * ic, true); for (let c = 0; c < n; c++) arr[e * n + c] = dv[get](vo + (k * n + c) * cs, true); }
  }
  return { array: arr, comps: n };
}

const toFloat = (acc, raw) => { if (acc.componentType === 5126) return Float32Array.from(raw); const f = new Float32Array(raw.length); for (let k = 0; k < raw.length; k++) f[k] = acc.normalized ? norm(acc.componentType, raw[k]) : raw[k]; return f; };

export async function decodeGLB(file, { bake = true } = {}) {
  const { json, bin } = readGLB(file), views = await viewBytes(json, bin);
  const data = new Map();
  json.accessors.forEach((a, i) => { const r = readAccessor(json, views, i); data.set(i, { array: r.array, comps: r.comps, type: a.type, componentType: a.componentType, normalized: !!a.normalized }); });
  // which node shows each mesh (one node per mesh in these files)
  const meshNode = new Map(); json.nodes.forEach((n, ni) => { if (n.mesh != null) { if (meshNode.has(n.mesh)) throw new Error('mesh ' + n.mesh + ' on two nodes'); meshNode.set(n.mesh, ni); } });
  const done = new Set(), once = (i, f) => { if (done.has(i)) return; done.add(i); f(); };
  const texT = (mat) => { const m = json.materials[mat]; const ti = m && m.pbrMetallicRoughness && m.pbrMetallicRoughness.baseColorTexture; return ti && ti.extensions && ti.extensions.KHR_texture_transform; };
  json.meshes.forEach((m, mi) => {
    const ni = meshNode.get(mi), node = ni != null ? json.nodes[ni] : {}, skinned = node.skin != null;
    // the dequantisation TRS (T, S) is baked into the positions. A skinned mesh: gltfpack folded T,S into the inverse bind matrices
    // (bone x IBM = T,S at rest), so those get x inverse(T,S) and the positions get T + S x p: three.js draws exactly the same
    const T = bake ? node.translation || [0, 0, 0] : [0, 0, 0], S = bake ? node.scale || [1, 1, 1] : [1, 1, 1];
    if (skinned && (T.some((v) => v) || S.some((v) => v !== 1))) once('ibm' + node.skin, () => { const sk = json.skins[node.skin], d = data.get(sk.inverseBindMatrices), f = Float32Array.from(d.array);
      for (let e = 0; e < f.length; e += 16) { const M = f.slice(e, e + 16); // column-major: M x [[1/S, -T/S]]
        for (let r = 0; r < 4; r++) { for (let c = 0; c < 3; c++) f[e + c * 4 + r] = M[c * 4 + r] / S[c]; f[e + 12 + r] = M[12 + r] - (M[r] * T[0] / S[0] + M[4 + r] * T[1] / S[1] + M[8 + r] * T[2] / S[2]); } }
      Object.assign(d, { array: f, componentType: 5126, normalized: false }); });
    if (bake && node.rotation && node.rotation.some((v, k) => Math.abs(v - (k === 3 ? 1 : 0)) > 1e-6)) throw new Error('rotated mesh node ' + ni);
    for (const p of m.primitives) {
      for (const [k, ai] of Object.entries(p.attributes)) once(ai, () => {
        const acc = json.accessors[ai], d = data.get(ai);
        if (k === 'POSITION') { const f = toFloat(acc, d.array); for (let e = 0; e < f.length; e += 3) for (let c = 0; c < 3; c++) f[e + c] = T[c] + S[c] * f[e + c]; Object.assign(d, { array: f, componentType: 5126, normalized: false }); }
        else if (k === 'NORMAL' || k === 'TANGENT') { const f = toFloat(acc, d.array); for (let e = 0; e < f.length; e += d.comps) { const l = Math.hypot(f[e], f[e + 1], f[e + 2]) || 1; f[e] /= l; f[e + 1] /= l; f[e + 2] /= l; } Object.assign(d, { array: f, componentType: 5126, normalized: false }); }
        else if (k.startsWith('TEXCOORD')) { const f = toFloat(acc, d.array), tt = texT(p.material); if (tt) { const o = tt.offset || [0, 0], s = tt.scale || [1, 1]; if (tt.rotation) throw new Error('uv rotation'); for (let e = 0; e < f.length; e += 2) { f[e] = o[0] + s[0] * f[e]; f[e + 1] = o[1] + s[1] * f[e + 1]; } } Object.assign(d, { array: f, componentType: 5126, normalized: false }); }
        else if (k.startsWith('COLOR')) { if (acc.componentType !== 5126) Object.assign(d, { array: toFloat(acc, d.array), componentType: 5126, normalized: false }); }
      });
      (p.targets || []).forEach((t) => { for (const [k, ai] of Object.entries(t)) once(ai, () => {
        const acc = json.accessors[ai], d = data.get(ai), f = toFloat(acc, d.array);
        if (k === 'POSITION') for (let e = 0; e < f.length; e += 3) for (let c = 0; c < 3; c++) f[e + c] *= S[c];
        Object.assign(d, { array: f, componentType: 5126, normalized: false }); }); });
    }
    if (ni != null && bake) { delete node.translation; delete node.scale; delete node.rotation; }
  });
  // drop texture transforms (baked into the UVs above)
  const strip = (o) => { if (!o || typeof o !== 'object') return; if (o.extensions && o.extensions.KHR_texture_transform) { delete o.extensions.KHR_texture_transform; if (!Object.keys(o.extensions).length) delete o.extensions; } for (const v of Object.values(o)) strip(v); };
  (json.materials || []).forEach(strip);
  const images = (json.images || []).map((im) => im.bufferView != null ? views[im.bufferView] : null);
  for (const k of ['extensionsUsed', 'extensionsRequired']) if (json[k]) { json[k] = json[k].filter((e) => !['EXT_meshopt_compression', 'KHR_mesh_quantization', 'KHR_texture_transform'].includes(e)); if (!json[k].length) delete json[k]; }
  return { json, data, images };
}

// write a doc: every accessor (and image) gets its own tightly packed bufferView in one buffer
export function writeDoc(doc, file) {
  const { json, data } = doc, chunks = []; let off = 0; const bvs = [];
  const push = (u8, extra) => { const pad = (4 - (off % 4)) % 4; if (pad) { chunks.push(new Uint8Array(pad)); off += pad; } chunks.push(u8); bvs.push(Object.assign({ buffer: 0, byteOffset: off, byteLength: u8.byteLength }, extra || {})); off += u8.byteLength; return bvs.length - 1; };
  const target = new Map(); json.meshes.forEach((m) => m.primitives.forEach((p) => { for (const ai of Object.values(p.attributes)) target.set(ai, 34962); if (p.indices != null) target.set(p.indices, 34963); (p.targets || []).forEach((t) => { for (const ai of Object.values(t)) target.set(ai, 34962); }); }));
  const accessors = json.accessors.map((a, i) => {
    const d = data.get(i), C = CT[d.componentType], arr = d.array instanceof C ? d.array : C.from(d.array);
    const out = { componentType: d.componentType, count: arr.length / d.comps, type: d.type };
    if (d.normalized) out.normalized = true;
    let u8 = new Uint8Array(arr.buffer, arr.byteOffset, arr.byteLength);
    const elem = d.comps * C.BYTES_PER_ELEMENT, tg = target.get(i);
    if (tg === 34962 && elem % 4) { // vertex streams need a 4-byte stride
      const st = elem + (4 - (elem % 4)), p = new Uint8Array(st * out.count); for (let e = 0; e < out.count; e++) p.set(u8.subarray(e * elem, e * elem + elem), e * st); u8 = p;
      out.bufferView = push(u8, { byteStride: st, target: tg });
    } else out.bufferView = push(u8, tg ? { target: tg } : {});
    if (a.name) out.name = a.name;
    if (a.min || a.type === 'VEC3' && json.meshes.some((m) => m.primitives.some((p) => p.attributes.POSITION === i || (p.targets || []).some((t) => t.POSITION === i)))) {
      const mn = new Array(d.comps).fill(Infinity), mx = new Array(d.comps).fill(-Infinity);
      for (let e = 0; e < arr.length; e += d.comps) for (let c = 0; c < d.comps; c++) { const v = d.normalized ? norm(d.componentType, arr[e + c]) : arr[e + c]; if (v < mn[c]) mn[c] = v; if (v > mx[c]) mx[c] = v; }
      if (out.count) { out.min = mn; out.max = mx; }
    }
    return out;
  });
  (json.images || []).forEach((im, k) => { if (doc.images[k]) im.bufferView = push(doc.images[k]); });
  const bin = new Uint8Array(off); let o = 0; for (const c of chunks) { bin.set(c, o); o += c.byteLength; }
  const j2 = Object.assign({}, json, { accessors, bufferViews: bvs, buffers: [{ byteLength: off }] });
  writeGLB(j2, bin, file);
}

// add a new accessor to a doc and return its index
export function addAccessor(doc, array, type, componentType, normalized = false) {
  const i = doc.json.accessors.length; doc.json.accessors.push({});
  doc.data.set(i, { array, comps: NC[type], type, componentType, normalized });
  return i;
}

// remove accessors nothing points at any more and renumber the rest
export function pruneAccessors(doc) {
  const { json } = doc, used = new Set();
  json.meshes.forEach((m) => m.primitives.forEach((p) => { Object.values(p.attributes).forEach((a) => used.add(a)); if (p.indices != null) used.add(p.indices); (p.targets || []).forEach((t) => Object.values(t).forEach((a) => used.add(a))); }));
  (json.animations || []).forEach((a) => a.samplers.forEach((s) => { used.add(s.input); used.add(s.output); }));
  (json.skins || []).forEach((s) => { if (s.inverseBindMatrices != null) used.add(s.inverseBindMatrices); });
  const map = new Map(), acc = [], data = new Map();
  json.accessors.forEach((a, i) => { if (used.has(i)) { map.set(i, acc.length); data.set(acc.length, doc.data.get(i)); acc.push(a); } });
  const R = (i) => map.get(i);
  json.meshes.forEach((m) => m.primitives.forEach((p) => { for (const k in p.attributes) p.attributes[k] = R(p.attributes[k]); if (p.indices != null) p.indices = R(p.indices); (p.targets || []).forEach((t) => { for (const k in t) t[k] = R(t[k]); }); }));
  (json.animations || []).forEach((a) => a.samplers.forEach((s) => { s.input = R(s.input); s.output = R(s.output); }));
  (json.skins || []).forEach((s) => { if (s.inverseBindMatrices != null) s.inverseBindMatrices = R(s.inverseBindMatrices); });
  json.accessors = acc; doc.data = data;
}

// drop images / textures / samplers nothing uses and renumber the material texture slots
export function pruneTextures(doc) {
  const { json } = doc; if (!json.textures) return;
  const usedT = new Set(), walk = (o, f) => { if (!o || typeof o !== 'object') return; if (typeof o.index === 'number' && ('texCoord' in o || 'scale' in o || 'strength' in o || Object.keys(o).every((k) => ['index', 'texCoord', 'extensions', 'extras', 'scale', 'strength'].includes(k)))) f(o); for (const v of Object.values(o)) walk(v, f); };
  (json.materials || []).forEach((m) => walk(m, (ti) => usedT.add(ti.index)));
  const tMap = new Map(), tex = []; json.textures.forEach((t, i) => { if (usedT.has(i)) { tMap.set(i, tex.length); tex.push(t); } });
  (json.materials || []).forEach((m) => walk(m, (ti) => { ti.index = tMap.get(ti.index); }));
  const usedI = new Set(tex.map((t) => t.source)), usedS = new Set(tex.map((t) => t.sampler).filter((s) => s != null));
  const iMap = new Map(), imgs = [], idata = []; (json.images || []).forEach((im, i) => { if (usedI.has(i)) { iMap.set(i, imgs.length); imgs.push(im); idata.push(doc.images[i]); } });
  const sMap = new Map(), smp = []; (json.samplers || []).forEach((s, i) => { if (usedS.has(i)) { sMap.set(i, smp.length); smp.push(s); } });
  tex.forEach((t) => { t.source = iMap.get(t.source); if (t.sampler != null) t.sampler = sMap.get(t.sampler); });
  json.textures = tex; json.images = imgs; json.samplers = smp; doc.images = idata;
  for (const k of ['textures', 'images', 'samplers']) if (!json[k].length) delete json[k];
}

// CLI: node glbio.mjs decode in.glb out.glb
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url) && process.argv[2] === 'decode') {
  const doc = await decodeGLB(process.argv[3]); writeDoc(doc, process.argv[4]); console.log('decoded', process.argv[3], '->', process.argv[4]);
}

// put each mesh back on its named parent: an unnamed, childless node with only a mesh (and skin) and no TRS (what decodeGLB leaves after
// baking the dequantisation) is folded into its parent when the parent has no mesh. gltfpack then writes named node > mesh node again,
// the same tree as the original files.
export function collapseMeshNodes(doc) {
  const { json } = doc, parent = new Map(); json.nodes.forEach((n, i) => (n.children || []).forEach((c) => parent.set(c, i)));
  const drop = new Set();
  json.nodes.forEach((n, i) => {
    if (n.name || n.mesh == null || (n.children && n.children.length) || n.translation || n.rotation || n.scale || n.matrix || n.weights) return;
    const p = parent.get(i); if (p == null) return; const P = json.nodes[p]; if (P.mesh != null || P.skin != null) return;
    P.mesh = n.mesh; if (n.skin != null) P.skin = n.skin; drop.add(i);
  });
  removeNodes(doc, drop);
}

export function removeNodes(doc, drop) {
  const { json } = doc; if (!drop.size) return; const map = new Map(), nodes = [];
  json.nodes.forEach((n, i) => { if (!drop.has(i)) { map.set(i, nodes.length); nodes.push(n); } });
  nodes.forEach((n) => { if (n.children) { n.children = n.children.filter((c) => !drop.has(c)).map((c) => map.get(c)); if (!n.children.length) delete n.children; } });
  (json.scenes || []).forEach((s) => { s.nodes = s.nodes.filter((c) => !drop.has(c)).map((c) => map.get(c)); });
  (json.skins || []).forEach((s) => { s.joints = s.joints.map((j) => { if (drop.has(j)) throw new Error('joint removed'); return map.get(j); }); if (s.skeleton != null) s.skeleton = map.get(s.skeleton); });
  (json.animations || []).forEach((a) => { const keep = []; a.channels.forEach((c) => { if (drop.has(c.target.node)) return; c.target.node = map.get(c.target.node); keep.push(c); }); a.channels = keep; });
  json.nodes = nodes;
}
