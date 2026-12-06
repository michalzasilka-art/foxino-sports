// measure.mjs ride.glb [--dump]  -> the bike's contact points in bike-local space (mtb_bike's own frame, before its scale), rest pose.
// grips: area-weighted centroid of the bar-end triangles (|x| beyond 70% of the bar half-width, top 6 cm of fork_bars); saddle: the top of the frame
// mesh behind the crank (highest point; x/z = area-weighted centroid of the triangles within 12 mm of it); pedals: the pedal mesh centre and top;
// axles and crank: the node origins; wheel radius: the furthest wheel vertex from the axle in the wheel plane.
import { THREE, loadRide } from './three_node.mjs';

const PARTS = ['frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R', 'pegs', 'mtb_bike'];
export async function measure(file) {
  const g = await loadRide(file); g.scene.updateMatrixWorld(true);
  const bike = g.scene.getObjectByName('mtb_bike'), inv = new THREE.Matrix4().copy(bike.matrixWorld).invert();
  // bike-local without mtb_bike's scale: undo the scale of mtb_bike so the numbers are in the brief's "bike-local units"
  const pts = (nodeName) => { const n = g.scene.getObjectByName(nodeName), out = []; if (!n) return out; n.traverse((o) => { if (!o.isMesh) return; let own = o.parent; while (own && !PARTS.includes(own.name)) own = own.parent; if (own !== n) return;
      const M = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), P = o.geometry.attributes.position, v = new THREE.Vector3();
      for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(M); out.push(v.clone()); } }); return out; };
  // the same part as triangles (area, centroid), so the grip / saddle centres do not depend on how the mesh is tessellated
  const tris = (nodeName) => { const n = g.scene.getObjectByName(nodeName), out = []; if (!n) return out; n.traverse((o) => { if (!o.isMesh) return; let own = o.parent; while (own && !PARTS.includes(own.name)) own = own.parent; if (own !== n) return;
      const M = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), P = o.geometry.attributes.position, I = o.geometry.index, cnt = I ? I.count : P.count, at = (k) => new THREE.Vector3().fromBufferAttribute(P, I ? I.getX(k) : k).applyMatrix4(M);
      for (let k = 0; k < cnt; k += 3) { const a = at(k), b = at(k + 1), c = at(k + 2), area = new THREE.Vector3().crossVectors(b.clone().sub(a), c.clone().sub(a)).length() / 2; out.push({ c: a.add(b).add(c).multiplyScalar(1 / 3), area }); } }); return out; };
  const acen = (T) => { const s = new THREE.Vector3(); let A = 0; T.forEach((t) => { s.addScaledVector(t.c, t.area); A += t.area; }); return s.multiplyScalar(1 / Math.max(A, 1e-12)); };
  const origin = (nm) => { const n = g.scene.getObjectByName(nm); return n ? new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().multiplyMatrices(inv, n.matrixWorld)) : null; };
  const box = (P) => { const b = new THREE.Box3(); P.forEach((p) => b.expandByPoint(p)); return b; };
  const cen = (P) => P.reduce((a, p) => a.add(p), new THREE.Vector3()).multiplyScalar(1 / Math.max(1, P.length));
  const r = {};
  const fb = pts('fork_bars'), fbb = box(fb), half = Math.max(-fbb.min.x, fbb.max.x);
  const top = fb.filter((p) => p.y > fbb.max.y - 0.06);
  const ft = tris('fork_bars').filter((t) => t.c.y > fbb.max.y - 0.06);
  r.gripL = acen(ft.filter((t) => t.c.x < -0.7 * half)); r.gripR = acen(ft.filter((t) => t.c.x > 0.7 * half)); r.barHalfWidth = half; r.barTop = fbb.max.y;
  const crank = origin('crank'); r.crankAxle = crank;
  const fr = pts('frame').filter((p) => p.z > crank.z - 0.02), ymax = Math.max(...fr.map((p) => p.y));
  r.saddleTop = acen(tris('frame').filter((t) => t.c.z > crank.z - 0.02 && t.c.y > ymax - 0.012)); r.saddleTop.y = ymax;
  for (const s of ['pedal_L', 'pedal_R']) { const P = pts(s), b = box(P); r[s] = { axle: origin(s), meshCentre: b.getCenter(new THREE.Vector3()), top: b.max.y, size: b.getSize(new THREE.Vector3()) }; }
  for (const w of ['wheel_front', 'wheel_rear']) { const a = origin(w), P = pts(w); let R = 0; P.forEach((p) => { R = Math.max(R, Math.hypot(p.y - a.y, p.z - a.z)); }); r[w] = { axle: a, radius: R, width: box(P).getSize(new THREE.Vector3()).x }; }
  r.groundY = Math.min(...['wheel_front', 'wheel_rear'].map((w) => r[w].axle.y - r[w].radius));
  const parts = {}; for (const nm of ['frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R', 'pegs']) { const P = pts(nm); if (P.length) { const b = box(P); parts[nm] = { min: b.min.toArray().map((v) => +v.toFixed(3)), max: b.max.toArray().map((v) => +v.toFixed(3)), verts: P.length }; } }
  r.parts = parts; r.scale = bike.scale.x;
  return { r, g };
}

const fmt = (o) => JSON.stringify(o, (k, v) => (typeof v === 'number' ? +v.toFixed(4) : v && v.isVector3 ? v.toArray().map((x) => +x.toFixed(4)) : v), 1);
if (process.argv[1] && process.argv[1].endsWith('measure.mjs')) { for (const f of process.argv.slice(2)) { const { r } = await measure(f); console.log('==', f); console.log(fmt(r)); } }
export { fmt };
