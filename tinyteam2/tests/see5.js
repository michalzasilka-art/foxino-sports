// Planet 5: how often does a coral stand between the lens and the hero? (Coder 4)
// Real triangles, not boxes: rays to his head, chest and feet, and a grid of 6 x 10 rays over the whole picture.
//   const S = {}; await see(B, S, 24000); report(S)        B = bot-p5, page with ?solo=1&hold=1 and window 390 x 844 = a phone upright (?split=1 at 1280 x 640 = the computer)
import * as THREE from '/penalty/lib/three.module.min.js';
const T = () => window.TT, KIND = /^(coral|kelp|flower|lampweed|grass|stones|terrace)/, MAT = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), v = new THREE.Vector3(), c = new THREE.Vector3(), R = new THREE.Raycaster(), P2 = new THREE.Vector2();
const meshOf = (h) => { if (!h._see) { h._see = new THREE.Mesh(h.p.near, MAT); h._see.matrixAutoUpdate = false; } h._see.matrixWorld.copy(h.m); return h._see; };
export function look(i, all = false) {   // all: also what seethrough.js leaves out = as it was before
  const { G } = T(), V = T().view()[i]; if (!V) return { hid: 0, part: 0, by: null, who: 'a' }; const p = G.P[V.who].pos, cam = V.cam, e = cam.position, H = G.data.H; cam.updateMatrixWorld(); const L = e.distanceTo(c.set(p.x, p.y + 0.9, p.z));
  const near = H.all.filter((h) => h.seen && KIND.test(h.name) && (all || !(H.skip && H.skip(h, i))) && Math.hypot(h.x - e.x, h.z - e.z) < L + h.p.r * Math.max(h.sx, h.sz)).map(meshOf), hit = (far) => { R.far = far; return R.intersectObjects(near, false)[0]; }, name = (q) => H.all.find((h) => h._see === q.object);
  let hid = 0, by = null; for (const y of [0.35, 0.9, 1.5]) { v.set(p.x, p.y + y, p.z).sub(e); const d = v.length(); R.set(e, v.divideScalar(d)); const q = hit(d - 0.35); if (q) { hid++; by = name(q); } }
  let n = 0; for (let a = 0; a < 6; a++) for (let b = 0; b < 10; b++) { R.setFromCamera(P2.set((a + 0.5) / 3 - 1, (b + 0.5) / 5 - 1), cam); const y1 = R.ray.direction.y, q = hit(Math.min(L - 0.4, y1 < -0.01 ? Math.max(0, e.y - p.y) / -y1 : 1e3));   /* (not through the ground) */ if (q) { n++; by = by || name(q); } }
  return { hid, part: n / 60, by: by && `${by.name} ${by.x.toFixed(1)} ${by.z.toFixed(1)}`, who: V.who };
}
export async function see(B, S = {}, ms = 24000) {
  const t0 = performance.now(), { G } = T(); Object.assign(S, { n: S.n || 0, hid: S.hid || 0, big: S.big || 0, run: S.run || {}, long: S.long || [], by: S.by || {} });
  while (T().S.phase === 'play' && performance.now() - t0 < ms) { B.think(); T().step(0.1); if (!G.data.H || G.data.on || G.data.duel.on || G.data.step >= 8) { S.run = {}; continue; }
    T().view().forEach((V, i) => { { const q = look(i, true); S.old = (S.old || 0) + (q.hid >= 2 ? 1 : 0); S.oldBig = (S.oldBig || 0) + (q.part > 0.3 ? 1 : 0); } const r = look(i), bad = r.hid >= 2 || r.part > 0.3, k = V.who; S.n++; if (r.hid >= 2) S.hid++; if (r.part > 0.3) S.big++; if (bad) { S.by[r.by] = (S.by[r.by] || 0) + 1; const q = S.run[k] || (S.run[k] = { from: G.T, by: r.by, part: 0 }); q.to = G.T; q.part = Math.max(q.part, r.part); } else if (S.run[k]) { S.long.push({ w: k, at: +S.run[k].from.toFixed(1), secs: +(S.run[k].to - S.run[k].from + 0.1).toFixed(1), part: +S.run[k].part.toFixed(2), by: S.run[k].by }); S.run[k] = null; } }); }
  return S; }
export const report = (S) => JSON.stringify({ T: +T().G.T.toFixed(0), phase: T().S.phase, looks: S.n, hidden: +(100 * S.hid / S.n).toFixed(2) + ' %', bigPart: +(100 * S.big / S.n).toFixed(2) + ' %', before: [S.old, S.oldBig].map((k) => +(100 * k / S.n).toFixed(2) + ' %'), longest: [...S.long].sort((a, b) => b.secs - a.secs).slice(0, 8), by: S.by });
