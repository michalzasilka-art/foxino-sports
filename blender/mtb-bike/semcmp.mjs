// semcmp.mjs A.glb B.glb [--skip-bike]
// Proves two ride files are semantically the same rider, as three.js sees them:
// - named nodes: the same names, parents and TRS;
// - clips: the same names and durations; every named node's world matrix sampled at 8 times per clip;
// - the skinned body: triangle count, morph target names, and its posed vertices (nearest-point match both ways) at 3 clip times;
// - with --skip-bike the meshes under mtb_bike are not compared (they are the ones swapped).
import { THREE, loadRide, worldVerts } from './three_node.mjs';

const [A, B] = process.argv.slice(2).filter((x) => !x.startsWith('--')), skipBike = process.argv.includes('--skip-bike');
const ga = await loadRide(A), gb = await loadRide(B);
const rep = { nodes: 0, nodeErr: [], clips: 0, clipErr: [], maxNodeDiff: 0, body: [], bike: [] };
const named = (g) => { const m = new Map(); g.scene.traverse((o) => { if (o.name && !o.isMesh && !o.isSkinnedMesh) m.set(o.name, o); }); return m; };
const na = named(ga), nb = named(gb);
for (const [k, o] of na) {
  const p = nb.get(k); rep.nodes++;
  if (!p) { rep.nodeErr.push('missing ' + k); continue; }
  if ((o.parent && o.parent.name) !== (p.parent && p.parent.name)) rep.nodeErr.push('parent ' + k);
  const d = Math.max(o.position.distanceTo(p.position), Math.hypot(o.quaternion.x - p.quaternion.x, o.quaternion.y - p.quaternion.y, o.quaternion.z - p.quaternion.z, o.quaternion.w - p.quaternion.w), o.scale.distanceTo(p.scale));
  if (d > 1e-5) rep.nodeErr.push(`trs ${k} ${d.toExponential(2)}`);
}
for (const k of nb.keys()) if (!na.has(k)) rep.nodeErr.push('extra ' + k);
const meshes = (g) => { const out = []; g.scene.traverse((o) => { if (o.isMesh) { let b = false; for (let q = o; q; q = q.parent) if (q.name === 'mtb_bike') b = true; out.push({ o, bike: b }); } }); return out; };
const ma = meshes(ga), mb = meshes(gb);
const body = (L) => L.filter((x) => !x.bike).map((x) => x.o), bike = (L) => L.filter((x) => x.bike).map((x) => x.o);
const tris = (o) => (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3;
// nearest-point distance between two point sets (grid hash)
function setDist(P, Q) {
  const cell = 0.01, H = new Map(), key = (x, y, z) => `${Math.floor(x / cell)},${Math.floor(y / cell)},${Math.floor(z / cell)}`;
  for (let i = 0; i < Q.length; i += 3) { const k = key(Q[i], Q[i + 1], Q[i + 2]); (H.get(k) || H.set(k, []).get(k)).push(i); }
  let worst = 0;
  for (let i = 0; i < P.length; i += 3) { let best = Infinity; const cx = Math.floor(P[i] / cell), cy = Math.floor(P[i + 1] / cell), cz = Math.floor(P[i + 2] / cell);
    for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++) for (const j of H.get(`${cx + dx},${cy + dy},${cz + dz}`) || []) { const d = Math.hypot(P[i] - Q[j], P[i + 1] - Q[j + 1], P[i + 2] - Q[j + 2]); if (d < best) best = d; }
    if (best > worst) worst = best; }
  return worst;
}
const ba = body(ma), bb = body(mb);
rep.body.push(`body meshes ${ba.length} vs ${bb.length}; tris ${ba.map(tris)} vs ${bb.map(tris)}`);
ba.forEach((o, i) => { const p = bb[i]; if (!p) return; const ta = JSON.stringify(Object.keys(o.morphTargetDictionary || {})), tb = JSON.stringify(Object.keys(p.morphTargetDictionary || {})); rep.body.push(`morphs ${ta === tb ? 'same' : 'DIFF ' + ta + ' / ' + tb}`); });
if (!skipBike) rep.bike.push(`bike tris ${bike(ma).map(tris)} vs ${bike(mb).map(tris)}`);
const mxa = new THREE.AnimationMixer(ga.scene), mxb = new THREE.AnimationMixer(gb.scene);
const ca = new Map(ga.animations.map((c) => [c.name, c])), cb = new Map(gb.animations.map((c) => [c.name, c]));
let worstBody = 0, worstBike = 0; const ka = bike(ma), kb = bike(mb);
for (const [name, c] of ca) {
  const d = cb.get(name); rep.clips++;
  if (!d) { rep.clipErr.push('missing clip ' + name); continue; }
  if (Math.abs(c.duration - d.duration) > 1e-3) rep.clipErr.push(`dur ${name} ${c.duration} ${d.duration}`);
  mxa.stopAllAction(); mxb.stopAllAction(); const aa = mxa.clipAction(c), ab = mxb.clipAction(d); aa.play(); ab.play();
  for (let s = 0; s < 8; s++) {
    const t = c.duration * s / 7.0001; mxa.setTime(t); mxb.setTime(t); ga.scene.updateMatrixWorld(true); gb.scene.updateMatrixWorld(true);
    for (const [k, o] of na) { const p = nb.get(k); if (!p) continue; const e1 = o.matrixWorld.elements, e2 = p.matrixWorld.elements; let m = 0; for (let q = 0; q < 16; q++) m = Math.max(m, Math.abs(e1[q] - e2[q])); if (m > rep.maxNodeDiff) rep.maxNodeDiff = m; }
    if (s % 3 === 0) ba.forEach((o, i) => { if (!bb[i]) return; const P = worldVerts(o), Q = worldVerts(bb[i]); worstBody = Math.max(worstBody, setDist(P, Q), setDist(Q, P)); });
    if (s % 3 === 0 && !skipBike) ka.forEach((o, i) => { if (!kb[i]) return; const P = worldVerts(o), Q = worldVerts(kb[i]); worstBike = Math.max(worstBike, setDist(P, Q), setDist(Q, P)); });
  }
  aa.stop(); ab.stop();
}
for (const k of cb.keys()) if (!ca.has(k)) rep.clipErr.push('extra clip ' + k);
rep.maxBodyVertexDiff_m = +worstBody.toFixed(6); if (!skipBike) rep.maxBikeVertexDiff_m = +worstBike.toFixed(6); rep.maxNodeDiff = +rep.maxNodeDiff.toExponential(3);
console.log(JSON.stringify(rep, null, 1));
