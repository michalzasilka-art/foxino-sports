// p3_extract.mjs - Ollie (otter) pass 3 step 0: the v150 ride file back into the pipeline's own inputs, so pass 3 starts
// from exactly what is live (no re-mesh, no re-bake, no re-fit):
//   node p3_extract.mjs <otter-ride.glb> <otter-ride-m.glb> <outdir>
// writes <outdir>/ot_body.json   (bind mesh in the Armature's scene frame, as ot_rig.py writes it; joints index hare's
//                                skin order = ot_rig.py's ORDER)
//        <outdir>/ot_anim.json   (joints rest TRS + bind, bike scale / T, every clip's 17 rotations + Hips translation on
//                                the clip's full key grid, as ot_anim.py writes it)
//        <outdir>/otter_color.jpg, otter_normal.jpg (from the full file), otter_color_1024.jpg (from -m): the same bytes.
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const { decodeGLB } = await import(pathToFileURL(path.join(HERE, '..', '..', 'mtb-bike', 'glbio.mjs')).href);
const [FULL, MFILE, OUTD] = process.argv.slice(2);
const doc = await decodeGLB(FULL), J = doc.json, D = (i) => doc.data.get(i).array, P = 'mixamorig:';
const ni = (name) => J.nodes.findIndex((n) => n.name === name);
const bi = J.nodes.findIndex((n) => n.skin != null), skin = J.skins[J.nodes[bi].skin], prim = J.meshes[J.nodes[bi].mesh].primitives[0];
const ORDER = skin.joints.map((j) => J.nodes[j].name.replace(P, ''));
const grp = (a, n) => { const o = []; for (let i = 0; i < a.length; i += n) o.push(Array.from(a.slice(i, i + n))); return o; };
const r6 = (x) => Math.round(x * 1e6) / 1e6;
const body = {
  pos: grp(D(prim.attributes.POSITION), 3).map((v) => v.map(r6)),
  nor: grp(D(prim.attributes.NORMAL), 3).map((v) => v.map((x) => Math.round(x * 1e5) / 1e5)),
  uv: grp(D(prim.attributes.TEXCOORD_0), 2).map((v) => v.map(r6)),
  joints: grp(D(prim.attributes.JOINTS_0), 4),
  weights: grp(D(prim.attributes.WEIGHTS_0), 4).map((w) => { const s = w.reduce((a, b) => a + b, 0) || 1; return w.map((x) => Math.round(x / s * 1e5) / 1e5); }),
  ind: Array.from(D(prim.indices)),
  order: ORDER,
};
fs.writeFileSync(path.join(OUTD, 'ot_body.json'), JSON.stringify(body));
// ---- joints: rest TRS, bind (Bm = Marm^-1 * inverse(IBM)) ----
const qmat = ([x, y, z, w]) => [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 0, 2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w), 0, 2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y), 0, 0, 0, 0, 1];
const mul = (a, b) => { const o = new Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
const rigidInv = (m) => { const o = new Array(16).fill(0); for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o[c * 4 + r] = m[r * 4 + c]; for (let r = 0; r < 3; r++) o[12 + r] = -(o[r] * m[12] + o[4 + r] * m[13] + o[8 + r] * m[14]); o[15] = 1; return o; };
const mat2q = (m) => { // column-major 3x3 -> [x,y,z,w]
  const m00 = m[0], m11 = m[5], m22 = m[10], m21 = m[6], m12 = m[9], m02 = m[8], m20 = m[2], m10 = m[1], m01 = m[4];
  const tr = m00 + m11 + m22; let x, y, z, w;
  if (tr > 0) { const s = Math.sqrt(tr + 1) * 2; w = 0.25 * s; x = (m21 - m12) / s; y = (m02 - m20) / s; z = (m10 - m01) / s; }
  else if (m00 > m11 && m00 > m22) { const s = Math.sqrt(1 + m00 - m11 - m22) * 2; w = (m21 - m12) / s; x = 0.25 * s; y = (m01 + m10) / s; z = (m02 + m20) / s; }
  else if (m11 > m22) { const s = Math.sqrt(1 + m11 - m00 - m22) * 2; w = (m02 - m20) / s; x = (m01 + m10) / s; y = 0.25 * s; z = (m12 + m21) / s; }
  else { const s = Math.sqrt(1 + m22 - m00 - m11) * 2; w = (m10 - m01) / s; x = (m02 + m20) / s; y = (m12 + m21) / s; z = 0.25 * s; }
  const l = Math.hypot(x, y, z, w); return [x / l, y / l, z / l, w / l]; };
const Marm = qmat(J.nodes[ni('Armature')].rotation || [0, 0, 0, 1]), MarmInv = rigidInv(Marm);
const ibm = D(skin.inverseBindMatrices);
const anim = { bike_scale: J.nodes[ni('mtb_bike')].scale[0], bike_T: J.nodes[ni('mtb_bike')].translation, joints: {}, clips: {}, stats: {}, anim_bones: [] };
anim.k = anim.bike_scale / 0.902;
skin.joints.forEach((jn, k) => {
  const n = J.nodes[jn], key = n.name.replace(P, '');
  const inv = Array.from(ibm.slice(k * 16, k * 16 + 16));
  // inverse(IBM) for a rigid matrix
  const Bm = mul(MarmInv, rigidInv(inv));
  anim.joints[key] = { t: n.translation || [0, 0, 0], r: n.rotation || [0, 0, 0, 1], bind_r: mat2q(Bm), bind_p: [Bm[12], Bm[13], Bm[14]] };
});
// ---- clips: every mixamorig channel resampled onto the clip's full key grid ----
const slerp = (a, b, t) => { let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]; const bb = d < 0 ? b.map((x) => -x) : b; d = Math.abs(d);
  if (d > 0.9995) { const o = a.map((x, i) => x + (bb[i] - x) * t); const l = Math.hypot(...o); return o.map((x) => x / l); }
  const th = Math.acos(d), s = Math.sin(th); return a.map((x, i) => (Math.sin((1 - t) * th) * x + Math.sin(t * th) * bb[i]) / s); };
// a one-key channel comes back as its raw normalized int16 (not dequantized): rotations are made unit length here
const unit = (q) => { const l = Math.hypot(...q); return q.map((x) => x / l); };
const sampleAt = (tin, vals, n, t, rot) => { if (tin.length === 1) return rot ? unit(vals.slice(0, n)) : vals.slice(0, n); let i = 0; while (i < tin.length - 2 && tin[i + 1] <= t + 1e-6) i++;
  const u = Math.min(1, Math.max(0, (t - tin[i]) / (tin[i + 1] - tin[i]))); const a = vals.slice(i * n, i * n + n), b = vals.slice(i * n + n, i * n + 2 * n);
  return rot ? slerp(a, b, u) : a.map((x, k) => x + (b[k] - x) * u); };
for (const a of J.animations) {
  let times = null;
  for (const ch of a.channels) { const t = Array.from(D(a.samplers[ch.sampler].input)); if (!times || t.length > times.length) times = t; }
  times = times.map((t) => Math.round(t * 30) / 30);
  const rot = {}; let hips_t = null;
  for (const ch of a.channels) {
    const name = J.nodes[ch.target.node].name; if (!name.startsWith(P)) continue;
    const key = name.replace(P, ''), s = a.samplers[ch.sampler], tin = Array.from(D(s.input)), vals = Array.from(D(s.output));
    if (ch.target.path === 'rotation') { rot[key] = times.map((t) => sampleAt(tin, vals, 4, t, true)); if (!anim.anim_bones.includes(key)) anim.anim_bones.push(key); }
    else if (ch.target.path === 'translation' && key === 'Hips') hips_t = times.map((t) => sampleAt(tin, vals, 3, t, false));
    else throw new Error('unexpected ' + name + ' ' + ch.target.path);
  }
  for (const k of Object.keys(rot)) { let prev = null; for (const v of rot[k]) { if (prev && v.reduce((s, x, i) => s + x * prev[i], 0) < 0) for (let i = 0; i < 4; i++) v[i] = -v[i]; prev = v; } }
  anim.clips[a.name] = { times, rot, hips_t };
}
fs.writeFileSync(path.join(OUTD, 'ot_anim.json'), JSON.stringify(anim));
// ---- pictures (the same bytes) ----
const imgOut = (d, name, file) => { const k = d.json.images.findIndex((im) => im.name === name); if (k < 0) throw new Error('no image ' + name); fs.writeFileSync(path.join(OUTD, file), d.images[k]); };
imgOut(doc, 'otter_color', 'otter_color.jpg'); imgOut(doc, 'otter_normal', 'otter_normal.jpg');
const dm = await decodeGLB(MFILE); imgOut(dm, 'otter_color', 'otter_color_1024.jpg');
console.log(JSON.stringify({ verts: body.pos.length, tris: body.ind.length / 3, joints: ORDER.length, clips: Object.keys(anim.clips).length, bike_scale: anim.bike_scale, bike_T: anim.bike_T, anim_bones: anim.anim_bones.length }));
