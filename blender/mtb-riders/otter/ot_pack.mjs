// ot_pack.mjs - Ollie (otter) step 5: write otter-ride.glb (and -m) from hare-ride.glb's file.
//   node ot_pack.mjs <hare-ride.glb> <ot_body.json> <ot_anim.json> <color.jpg> <normal.jpg|-> <out.glb> [--gltfpack cli.js]
// Keeps hare's node tree, names, the bike (meshes, material, vertex colours), every clip's trick / mtb_bike / crank / pedal
// channels and timing. Replaces: the body mesh + its material and pictures, the 65 joints' rest TRS, the skin's inverse
// bind matrices, the 18 body channels of every clip (17 rotations + Hips translation, on the clip's full key grid) and
// mtb_bike's scale/height. Packs with gltfpack -cc -kn -km -ke (meshopt + KHR_mesh_quantization), then puts the named
// nodes' TRS back bit for bit (gltfpack rewrites them from floats).
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { fileURLToPath, pathToFileURL } from 'url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const { decodeGLB, writeDoc, addAccessor, pruneAccessors, pruneTextures, collapseMeshNodes, readGLB, writeGLB } = await import(pathToFileURL(path.join(HERE, '..', '..', 'mtb-bike', 'glbio.mjs')).href);

const args = process.argv.slice(2), flag = (k) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : null; };
const GP = flag('--gltfpack') || process.env.GLTFPACK || path.join(process.env.LOCALAPPDATA || '', 'npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack/cli.js');
const [HARE, BODY, ANIM, COL, NOR, OUT] = args;
const body = JSON.parse(fs.readFileSync(BODY, 'utf8')), anim = JSON.parse(fs.readFileSync(ANIM, 'utf8'));
const doc = await decodeGLB(HARE); collapseMeshNodes(doc);
const J = doc.json, P = 'mixamorig:';
const ni = (name) => J.nodes.findIndex((n) => n.name === name);

// ---- body mesh ----
const bi = J.nodes.findIndex((n) => n.skin != null), bnode = J.nodes[bi];
bnode.name = 'otter_body';
const F32 = (a) => Float32Array.from(a.flat()), nv = body.pos.length;
const prim = {
  attributes: {
    POSITION: addAccessor(doc, F32(body.pos), 'VEC3', 5126),
    NORMAL: addAccessor(doc, F32(body.nor), 'VEC3', 5126),
    TEXCOORD_0: addAccessor(doc, F32(body.uv), 'VEC2', 5126),
    JOINTS_0: addAccessor(doc, Uint8Array.from(body.joints.flat()), 'VEC4', 5121),
    WEIGHTS_0: addAccessor(doc, F32(body.weights), 'VEC4', 5126),
  },
  indices: addAccessor(doc, (nv < 65536 ? Uint16Array : Uint32Array).from(body.ind), 'SCALAR', nv < 65536 ? 5123 : 5125),
  material: J.meshes[bnode.mesh].primitives[0].material,
};
J.meshes[bnode.mesh] = { name: 'otter_body', primitives: [prim] };

// ---- material + pictures ----
const mi = prim.material, imgs = [], texs = [];
const addImg = (file, name) => { J.images = J.images || []; J.textures = J.textures || []; const k = J.images.length; J.images.push({ name, mimeType: 'image/jpeg' }); doc.images[k] = new Uint8Array(fs.readFileSync(file)); J.textures.push({ sampler: 0, source: k }); return J.textures.length - 1; };
const mat = { name: 'otter_body', pbrMetallicRoughness: { baseColorTexture: { index: addImg(COL, 'otter_color') }, metallicFactor: 0, roughnessFactor: 0.8 }, doubleSided: true };
if (NOR && NOR !== '-') mat.normalTexture = { index: addImg(NOR, 'otter_normal') };
J.materials[mi] = mat;

// ---- joints: rest TRS + inverse bind matrices ----
const qmat = ([x, y, z, w]) => [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 0, 2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w), 0, 2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y), 0, 0, 0, 0, 1];
const mul = (a, b) => { const o = new Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
const rigidInv = (m) => { const o = new Array(16).fill(0); for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o[c * 4 + r] = m[r * 4 + c]; for (let r = 0; r < 3; r++) o[12 + r] = -(o[r] * m[12] + o[4 + r] * m[13] + o[8 + r] * m[14]); o[15] = 1; return o; };
const arm = J.nodes[ni('Armature')], Marm = qmat(arm.rotation || [0, 0, 0, 1]);   // Armature's scene-world rotation at rest (trick + Armature translations cancel)
const skin = J.skins[bnode.skin], ibm = new Float32Array(skin.joints.length * 16);
skin.joints.forEach((jn, k) => {
  const n = J.nodes[jn], key = n.name.replace(P, ''), d = anim.joints[key];
  if (!d) throw new Error('no joint ' + key);
  n.translation = d.t; n.rotation = d.r; delete n.scale;
  const Bm = qmat(d.bind_r); Bm[12] = d.bind_p[0]; Bm[13] = d.bind_p[1]; Bm[14] = d.bind_p[2];
  ibm.set(rigidInv(mul(Marm, Bm)), k * 16);
});
skin.inverseBindMatrices = addAccessor(doc, ibm, 'MAT4', 5126);

// ---- bike: scale + height ----
const bk = J.nodes[ni('mtb_bike')]; bk.scale = [anim.bike_scale, anim.bike_scale, anim.bike_scale]; bk.translation = anim.bike_T;

// ---- clips ----
for (const a of J.animations) {
  const c = anim.clips[a.name]; if (!c) throw new Error('no clip ' + a.name);
  const tin = addAccessor(doc, Float32Array.from(c.times), 'SCALAR', 5126);
  J.accessors[tin].min = [Math.min(...c.times)]; J.accessors[tin].max = [Math.max(...c.times)];
  for (const ch of a.channels) {
    const name = J.nodes[ch.target.node].name; if (!name.startsWith(P)) continue;
    const key = name.replace(P, ''), s = a.samplers[ch.sampler];
    let vals;
    if (ch.target.path === 'rotation') vals = addAccessor(doc, F32(c.rot[key]), 'VEC4', 5126);
    else if (ch.target.path === 'translation' && key === 'Hips') vals = addAccessor(doc, F32(c.hips_t), 'VEC3', 5126);
    else throw new Error(`unexpected channel ${name} ${ch.target.path}`);
    a.samplers[ch.sampler] = { input: tin, output: vals, interpolation: s.interpolation || 'LINEAR' };
  }
}
// ---- pass 3: the bike's sideways throw of a clip cut (anim.bike_throw = {clip: s}, BRIEF-P3's last resort, s >= 0.85):
//      every mtb_bike rotation key turned back toward the clip's first key, q_k' = slerp(q_0, q_k, s); same keys, same timing
const slerp = (a, b, t) => { let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]; const bb = d < 0 ? b.map((x) => -x) : b; d = Math.abs(d);
  if (d > 0.9995) { const o = a.map((x, i) => x + (bb[i] - x) * t); const l = Math.hypot(...o); return o.map((x) => x / l); }
  const th = Math.acos(d), s = Math.sin(th); return a.map((x, i) => (Math.sin((1 - t) * th) * x + Math.sin(t * th) * bb[i]) / s); };
for (const a of J.animations) {
  const s = (anim.bike_throw || {})[a.name]; if (s == null || s === 1) continue;
  if (s < 0.85) throw new Error('bike_throw under 0.85 for ' + a.name);
  for (const ch of a.channels) {
    if (J.nodes[ch.target.node].name !== 'mtb_bike' || ch.target.path !== 'rotation') continue;
    const smp = a.samplers[ch.sampler];
    if ((smp.interpolation || 'LINEAR') === 'CUBICSPLINE') throw new Error('cubic bike channel');
    const v = Array.from(doc.data.get(smp.output).array), q = [];
    for (let i = 0; i < v.length; i += 4) { const x = v.slice(i, i + 4), l = Math.hypot(...x); q.push(x.map((t) => t / l)); }
    smp.output = addAccessor(doc, F32(q.map((x) => slerp(q[0], x, s))), 'VEC4', 5126);
    console.log(JSON.stringify({ bikeThrow: a.name, s, keys: q.length }));
  }
}
pruneAccessors(doc); pruneTextures(doc);
const plain = OUT.replace(/\.glb$/, '.plain.tmp.glb');
writeDoc(doc, plain);
const plainJ = readGLB(plain).json;
const gpArgs = ['-i', plain, '-o', OUT, '-cc', '-kn', '-km', '-ke'];
const txt = GP.endsWith('.js') ? execFileSync(process.execPath, [GP, ...gpArgs], { encoding: 'utf8' }) : execFileSync(GP, gpArgs, { encoding: 'utf8' });
if (txt.trim()) console.log(txt.trim());
if (!process.env.OT_KEEP_PLAIN) fs.unlinkSync(plain);   // OT_KEEP_PLAIN=1: kept for ot_zfix.py (vertex order = ot_body)
// named nodes' TRS back from the plain doc
const out = readGLB(OUT), by = new Map(plainJ.nodes.filter((n) => n.name).map((n) => [n.name, n]));
let fixed = 0;
for (const n of out.json.nodes) { const s = n.name && by.get(n.name); if (!s) continue;
  for (const k of ['translation', 'rotation', 'scale']) { if (JSON.stringify(n[k] || null) !== JSON.stringify(s[k] || null)) { if (s[k]) n[k] = s[k]; else delete n[k]; fixed++; } } }
if (fixed) writeGLB(out.json, out.bin, OUT);
const tris = body.ind.length / 3;
console.log(JSON.stringify({ out: OUT, bytes: fs.statSync(OUT).size, bodyTris: tris, bodyVerts: nv, trsRestored: fixed, bikeScale: anim.bike_scale }));
