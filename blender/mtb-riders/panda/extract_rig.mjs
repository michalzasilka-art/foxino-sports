// extract_rig.mjs: get fit.py / build_glb.mjs's input data back out of a built panda-ride.glb (so a later pass can refit and rebuild
// without redoing the Tripo -> bake -> rig steps).
//   node extract_rig.mjs <panda-ride.glb> <panda-ride-m.glb> <out_dir>
// Writes rig.json (joints t / r / world / ibm, parent, order, the same schema rig.py writes; no r_bind / hare_rest_world, fit.py does
// not use them), mesh.json + mesh_{pos,nrm,uv,jnt,wgt,idx}.bin (the body as it is in the file: gltfpack's vertex order, positions
// de-quantised back to the mesh space of the inverse bind matrices), panda_color.jpg, panda_normal.jpg, panda_color_1024.jpg.
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const { decodeGLB } = await import(pathToFileURL(path.resolve(HERE, '../../mtb-bike/glbio.mjs')).href);
const [FULL, LIGHT, OUT] = process.argv.slice(2);
fs.mkdirSync(OUT, { recursive: true });
const doc = await decodeGLB(FULL), J = doc.json;
const bodyNi = J.nodes.findIndex((n) => n.skin != null), bodyN = J.nodes[bodyNi], prim = J.meshes[bodyN.mesh].primitives[0];
const skin = J.skins[bodyN.skin], order = skin.joints.map((j) => J.nodes[j].name);
const parentOf = new Map(); J.nodes.forEach((n, i) => (n.children || []).forEach((c) => parentOf.set(c, i)));
const get = (ai) => doc.data.get(ai);
const ibmA = get(skin.inverseBindMatrices).array;
// 4x4 column-major inverse (general)
function inv(m) {
  const a = Array.from(m), r = new Array(16).fill(0), M = [0, 1, 2, 3].map((i) => [0, 1, 2, 3].map((j) => a[j * 4 + i])); // M[row][col]
  const I = [0, 1, 2, 3].map((i) => [0, 1, 2, 3].map((j) => (i === j ? 1 : 0)));
  for (let c = 0; c < 4; c++) {
    let p = c; for (let k = c + 1; k < 4; k++) if (Math.abs(M[k][c]) > Math.abs(M[p][c])) p = k;
    [M[c], M[p]] = [M[p], M[c]]; [I[c], I[p]] = [I[p], I[c]];
    const d = M[c][c]; for (let k = 0; k < 4; k++) { M[c][k] /= d; I[c][k] /= d; }
    for (let rI = 0; rI < 4; rI++) if (rI !== c) { const f = M[rI][c]; for (let k = 0; k < 4; k++) { M[rI][k] -= f * M[c][k]; I[rI][k] -= f * I[c][k]; } }
  }
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) r[j * 4 + i] = I[i][j];
  return { rows: I, colMajor: r };
}
const rig = { joints: {}, order, parent: {} };
order.forEach((n, k) => {
  const ni = J.nodes.findIndex((x) => x.name === n), N = J.nodes[ni], ibm = Array.from(ibmA.slice(16 * k, 16 * k + 16));
  const p = parentOf.get(ni), pn = p != null ? J.nodes[p].name : null;
  rig.parent[n] = pn && pn.startsWith('mixamorig:') ? pn : null;
  rig.joints[n] = { t: N.translation || [0, 0, 0], r: N.rotation || [0, 0, 0, 1], world: inv(ibm).rows, ibm };
});
fs.writeFileSync(path.join(OUT, 'rig.json'), JSON.stringify(rig));
// body mesh
const A = (k) => get(prim.attributes[k]);
const pos = Float32Array.from(A('POSITION').array), nrm = Float32Array.from(A('NORMAL').array), uv = Float32Array.from(A('TEXCOORD_0').array);
const jnt = Uint16Array.from(A('JOINTS_0').array);
const wd = A('WEIGHTS_0'), wgt = new Float32Array(wd.array.length);
const den = wd.normalized ? { 5121: 255, 5123: 65535 }[wd.componentType] : 1;
for (let v = 0; v < wgt.length; v += 4) { let s = 0; for (let c = 0; c < 4; c++) { wgt[v + c] = wd.array[v + c] / den; s += wgt[v + c]; } for (let c = 0; c < 4; c++) wgt[v + c] /= s; }
const idx = Uint32Array.from(get(prim.indices).array);
const w = (f, a) => fs.writeFileSync(path.join(OUT, f), Buffer.from(a.buffer, a.byteOffset, a.byteLength));
w('mesh_pos.bin', pos); w('mesh_nrm.bin', nrm); w('mesh_uv.bin', uv); w('mesh_jnt.bin', jnt); w('mesh_wgt.bin', wgt); w('mesh_idx.bin', idx);
const nv = pos.length / 3;
fs.writeFileSync(path.join(OUT, 'mesh.json'), JSON.stringify({ POSITION: [nv, 3], NORMAL: [nv, 3], TEXCOORD_0: [nv, 2], JOINTS_0: [nv, 4], WEIGHTS_0: [nv, 4], indices: [idx.length], tris: idx.length / 3, verts: nv }));
// pictures
const imgOf = (d, name) => { const k = d.json.images.findIndex((im) => im.name === name); if (k < 0) throw new Error('no image ' + name); return d.images[k]; };
fs.writeFileSync(path.join(OUT, 'panda_color.jpg'), imgOf(doc, 'panda_BaseColor'));
fs.writeFileSync(path.join(OUT, 'panda_normal.jpg'), imgOf(doc, 'panda_Normal'));
const dl = await decodeGLB(LIGHT);
fs.writeFileSync(path.join(OUT, 'panda_color_1024.jpg'), imgOf(dl, 'panda_BaseColor'));
console.log(JSON.stringify({ joints: order.length, verts: nv, tris: idx.length / 3, wgtType: wd.componentType }));
