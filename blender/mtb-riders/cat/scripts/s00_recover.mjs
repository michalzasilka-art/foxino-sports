// s00_recover.mjs <cat-ride.glb> <cat-ride-m.glb> <out_dir>: rebuild the build intermediates from the shipped files
// (cat_mesh.json, cat_rig.json, cat_color.jpg, cat_normal.jpg, cat_color_1k.jpg), so build.sh can run without the
// original bake / rig steps. Positions / IBMs come back through decodeGLB (dequantised, gltfpack's TRS folded back).
import fs from 'fs';
import path from 'path';
import { decodeGLB } from '../../../mtb-bike/glbio.mjs';
const [FULL, LOW, OUT] = process.argv.slice(2);
const doc = await decodeGLB(FULL), J = doc.json;
const bodyNode = J.nodes.find((n) => n.skin != null), prim = J.meshes[bodyNode.mesh].primitives[0];
const arr = (ai) => Array.from(doc.data.get(ai).array), grp = (a, n) => { const o = []; for (let i = 0; i < a.length; i += n) o.push(a.slice(i, i + n)); return o; };
const A = prim.attributes;
const W = grp(arr(A.WEIGHTS_0), 4).map((w) => { const s = w.reduce((x, y) => x + y, 0) || 1; return w.map((x) => x / s); });
const mesh = { pos: grp(arr(A.POSITION), 3), nor: grp(arr(A.NORMAL), 3), uv: grp(arr(A.TEXCOORD_0), 2), joints: grp(arr(A.JOINTS_0), 4).map((j) => j.map((x) => Math.round(x))), weights: W, idx: arr(prim.indices) };
const sk = J.skins[bodyNode.skin], P = 'mixamorig:', ibm = arr(sk.inverseBindMatrices);
// invert a column-major 4x4 -> row-major world matrix
function inv(m) { // m column-major flat
  const a = [[m[0], m[4], m[8], m[12]], [m[1], m[5], m[9], m[13]], [m[2], m[6], m[10], m[14]], [m[3], m[7], m[11], m[15]]];
  const n = 4, I = a.map((r, i) => [...r, ...[0, 1, 2, 3].map((k) => (k === i ? 1 : 0))]);
  for (let c = 0; c < n; c++) { let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(I[r][c]) > Math.abs(I[p][c])) p = r; [I[c], I[p]] = [I[p], I[c]]; const d = I[c][c]; for (let k = 0; k < 2 * n; k++) I[c][k] /= d; for (let r = 0; r < n; r++) if (r !== c) { const f = I[r][c]; for (let k = 0; k < 2 * n; k++) I[r][k] -= f * I[c][k]; } }
  return I.map((r) => r.slice(n)); }
const order = [], world_rest = {}, local_rest = {};
sk.joints.forEach((ni, k) => { const nd = J.nodes[ni], j = nd.name.slice(P.length); order.push(j);
  world_rest[j] = inv(ibm.slice(k * 16, k * 16 + 16)); local_rest[j] = { t: nd.translation || [0, 0, 0], r: nd.rotation || [0, 0, 0, 1] }; });
fs.writeFileSync(path.join(OUT, 'cat_mesh.json'), JSON.stringify(mesh));
fs.writeFileSync(path.join(OUT, 'cat_rig.json'), JSON.stringify({ order, world_rest, local_rest }));
const img = (d, i) => Buffer.from(d.images[i]);
fs.writeFileSync(path.join(OUT, 'cat_color.jpg'), img(doc, 0)); fs.writeFileSync(path.join(OUT, 'cat_normal.jpg'), img(doc, 1));
const low = await decodeGLB(LOW); fs.writeFileSync(path.join(OUT, 'cat_color_1k.jpg'), img(low, 0));
console.log('recovered', mesh.pos.length, 'verts', mesh.idx.length / 3, 'tris', order.length, 'joints', J.images.map((i) => i.name).join(','));
