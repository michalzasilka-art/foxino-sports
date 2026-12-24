// FUTURE KIT · ground that belongs to a moving thing (Coder 2, 24 Dec 2026): the back of a whale that breathes, a boat, a gecko on its rail, a giant's hand
//   const R = makeRide(W, node, { w: 5.4, d: 6.9, oval: true, x: 0, y: 3.12, z: -0.4, top: (x, z) => 0.3 - 0.02 * (x * x + z * z), move(t, dt) { node.position.set(…); node.rotation.set(…); } });      (in a game with a core: G.ride(node, …))
//     w, d, oval   how big the ground is        x, y, z = its middle, in the metres of the node        top(x, z) = how high it is there over that middle (hills, a round back); without it: flat
//     move(t, dt)  puts the node where it belongs; it is called before anybody walks, so ground and picture are never one picture apart. Or path: (t) => ({ x, y, z, yaw, pitch, roll }) and the node is put there. Calculate from t, then both devices agree by themselves.
//     share: true  the way is not in the clock (somebody steers): the host's place is sent, the other device follows it (only on the host is move called then)
// The ground takes yaw, lean and the breath (scale.y) from the node, also from a node deep inside a GLB that a clip moves. Who stands on it is taken along, also while he jumps; his last safe place goes with it; the partner on another device is shown where he stands ON IT.
//   R.box({ x, y, z, w, h, d, yaw })  R.cyl({ x, y, z, r, h })   something solid on it, places as on the ground (y = over the ground at that place)       R.at(x, z, y = 0) → the place in the world       R.local({ x, y, z }) → on the ground (y over it)
//   R.solid = the ground in W · R.yaw · R.speed (metres a second) · R.close()
import * as THREE from '/penalty/lib/three.module.min.js';
const M = new THREE.Matrix4(), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), N = new THREE.Vector3(), turnTo = (a, b) => Math.atan2(Math.sin(b - a), Math.cos(b - a));

// (o.far() = this device only follows; n() = numbers for the solids, the same on both devices)
export function makeRide(W, node, o = {}, n = null) {
  const far = o.far || (() => false), kids = [], at = new THREE.Vector3(o.x || 0, o.y || 0, o.z || 0), p = new THREE.Vector3(), snaps = []; let was = null, id = n;
  const read = () => {
    node.updateWorldMatrix(true, false); M.copy(node.matrixWorld); p.copy(at).applyMatrix4(M); M.extractBasis(X, Y, Z); const sy = Y.length(); N.crossVectors(Z, X); if (Math.abs(N.y) < 1e-3) N.y = 1e-3; const yaw = Math.atan2(Z.x, Z.z), c = Math.cos(yaw), s = Math.sin(yaw);
    return { x: p.x, y: p.y, z: p.z, yaw, tx: -(N.x * c - N.z * s) / N.y, tz: -(N.x * s + N.z * c) / N.y, sy }; };
  const put = (q) => { node.position.set(q[0], q[1], q[2]); node.rotation.set(q[4], q[3], q[5], 'YXZ'); };
  const R = { node, share: !!o.share, time: null,
    get yaw() { return R.solid.yaw; }, get speed() { const s = R.solid; return s.dt ? Math.hypot(s.mx, s.mz) / s.dt : 0; },
    at: (x, z, y = 0, v = new THREE.Vector3()) => W.world(R.solid, { x, y, z }, v), local: (q, v = new THREE.Vector3()) => W.local(R.solid, q, v),
    kid(k) { const q = { x: k.x || 0, y: k.y || 0, z: k.z || 0, a: k.yaw || 0 }, s = { ...k, n: id ? id() : k.n, frame: true, deck: R.solid, x: 0, y: 0, z: 0, yaw: 0 }; s.path = () => { const w = W.world(R.solid, q, X); return { x: w.x, y: w.y, z: w.z, yaw: R.solid.yaw + q.a }; }; Object.assign(s, s.path()); kids.push(W.add(s)); return s; },
    box: (k) => R.kid({ kind: 'box', w: 1, h: 1, d: 1, ...k }), cyl: (k) => R.kid({ kind: 'cyl', r: 0.5, h: 1, ...k }),
    // the host's place for the other device, and what that device does with it: a tenth of a second late, in between it glides
    pose: () => [node.position.x, node.position.y, node.position.z, node.rotation.y, node.rotation.x, node.rotation.z].map((v) => Math.round(v * 1000) / 1000), set(q) { put(q); snaps.length = 0; }, hear(s, q) { snaps.push([s, q]); if (snaps.length > 12) snaps.shift(); },
    close() { for (const k of kids) W.remove(k); W.remove(R.solid); } };
  const follow = (t) => { while (snaps.length > 2 && snaps[1][0] <= t) snaps.shift(); const a = snaps[0], b = snaps[1] || a, k = b[0] > a[0] ? Math.max(0, Math.min(1.5, (t - a[0]) / (b[0] - a[0]))) : 0; put(a[1].map((v, i) => (i < 3 ? v + (b[1][i] - v) * k : v + turnTo(v, b[1][i]) * k))); };
  const path = (t) => { const dt = was == null ? 0 : Math.max(0, t - was); was = t; if (R.share && far()) { if (snaps.length && R.time) follow(R.time()); } else if (o.move) o.move(t, dt); else if (o.path) { const q = o.path(t); node.position.set(q.x ?? node.position.x, q.y ?? node.position.y, q.z ?? node.position.z); node.rotation.set(q.pitch || 0, q.yaw || 0, q.roll || 0, 'YXZ'); } R.solid.dt = dt; return read(); };
  R.solid = { kind: 'field', n: id ? id() : undefined, frame: true, cam: false, solid: true, w: o.w ?? 4, d: o.d ?? 4, h: 0, oval: !!o.oval, top: o.top || null, x: 0, y: 0, z: 0, yaw: 0, tx: 0, tz: 0, sy: 1 }; Object.assign(R.solid, path(W.t || 0)); R.solid.path = path; W.add(R.solid); return R;
}
