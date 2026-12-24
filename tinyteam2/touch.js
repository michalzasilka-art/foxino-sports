// TINY TEAM 2 · both hands on a thing (Coder 5; the things and the numbers of the hands: Blender E, models/touch.glb and "touch", "left", "hold" in gadgets.json).
// figs.js uses it. For a level:
//   const T = FIG.thing('wheel' | 'lever' | 'key' | 'tray' | 'handle', 'a' | 'b' | colour)   -> { mesh, node, v, set(v) }   put T.mesh into the level (front = -z: he stands there and looks to +z); T.set(v) turns it (wheel: any angle, lever -0.38 .. 0.18, key -0.4 .. 0.4)
//   FIG.a.both(T)       he steps in front of it and takes it with both hands; from now on hands, arms and body follow it wherever it goes and however it turns. The wheel: one hand after the other takes the next grip
//   FIG.a.both(null)    he lets go         FIG.a.held = 0..1: how firmly he has it (above 0.9 he may turn it)
//   the tray is for two: each of them takes the end he stands at. The handle: he hangs on it and swings; the engine puts him under it (p.pos about 1.6 m below, 1.2 m for a body with Foxino's hands) and says he is not on the ground
//   call it on both devices in the same way (from the state of the level); nothing goes over the net
import * as THREE from '/penalty/lib/three.module.min.js';
import { pose, wrap, REST } from './acting.js?v=1';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, AY = V(0, 1, 0), AZ = V(0, 0, 1), DOWN = V(0, -1, 0), D = Math.PI / 180;
const HANG = pose({ FL: [0.16, -0.8, 0.22, 30], FR: [0.14, -0.92, -0.06, 40] }), OPEN = pose({ g: 0.12 }), REGRIP = 0.2, LIM = 0.6;

export function bothHands(f, s, J) {
  const who = f.F.hands || f.who, fox = f.F.kind === 'fox', A = f.A, B = f.F.bones, HB = fox ? [B.LeftHand, B.RightHand] : [B.HandL, B.HandR], FG = [J.left[who].fingers, J.hold[who].fingers].map((l) => Object.entries(l).filter(([n]) => B[n]).map(([n, q]) => [B[n], new THREE.Quaternion().fromArray(q)])), P0 = {}, PM = {};
  for (const n in J.touch) { P0[n] = pose(J.touch[n].pose); PM[n] = pose(J.touch[n].more || {}); }
  const pl = [V(), V()], qu = [Q(), Q()], pn = V(), qn = Q(), nq = Q(), rq = Q(), a = V(), b = V(), d = Q(), e = Q(), last = [null, null];
  const H = { on: false, w: 0, hang: false, at: V(), yaw: 0, body: V(), q: Q(), th: null, T: null };
  let far = 0; let slot = [0, 0], re = [0, 0], old = [0, 0], tw = [0, 0], flip = false, v = 0, vs = 0, lean = 0, t = 0, near = false; const pv = V(), vel = V(), th = V(), thv = V(); let run = false;
  const turnOf = () => { const m = H.T.move && H.T.move[0]; return m ? H.th.node[m[1]][m[2]] : 0; };
  H.take = (x) => { if (!x) { H.on = false; return; } const T = J.touch[x.name]; if (!T) return; if (H.on && H.th === x) return; if (H.th !== x) H.w = Math.min(H.w, 0.02); H.th = x; H.T = T; H.on = true; H.hang = x.name === 'handle'; run = false; t = far = 0; re = [0, 0]; flip = false;
    x.mesh.updateWorldMatrix(true, false); if (T.other) { b.copy(f.root.position); x.mesh.worldToLocal(b); flip = b.z > 0; } v = turnOf(); const n = T.next ? T.next * D : 0; slot = [0, 0]; if (n) { const k = -Math.round(v / n); slot = [k, k]; } old = [...slot]; vs = 0; lean = 0; };
  H.cut = () => { run = false; last[0] = last[1] = null; if (H.on) H.w = 1; else H.w = 0; };
  H.busy = (j) => re[j] > 0; H.fresh = () => { H.on = false; H.w = 0; H.th = null; last[0] = last[1] = null; };
  // where he stands (and hangs): before his body is put into the world
  H.where = (dt) => {
    if (!H.th) return false; H.w = cl(H.w + (H.on && near ? dt / 0.16 : -dt / 0.16)); if (!H.on) { if (H.hang) tip(); if (H.w <= 0) H.th = null; return false; }
    const m = H.th.mesh, st = H.T.stand[who]; m.updateWorldMatrix(true, false); m.getWorldQuaternion(rq); a.set(0, 0, flip ? -1 : 1).applyQuaternion(rq); H.yaw = Math.atan2(a.x, a.z); m.getWorldPosition(b); const c = Math.hypot(a.x, a.z) || 1; H.at.set(b.x - a.x / c * st.d, b.y - st.y + (H.hang ? 0.13 : 0), b.z - a.z / c * st.d);   // (the handle: Blender E measured it with his root 0.12 m over the floor)
    if (H.hang) { if (!run) { pv.copy(b); vel.set(0, 0, 0); th.set(0, 0, 0); thv.set(0, 0, 0); } const L = st.y; a.copy(b).sub(pv).divideScalar(dt); pv.copy(b); if (a.length() > 14) a.copy(vel); const k = 1 - Math.exp(-18 * dt); a.lerp(vel, 1 - k); const ax = (a.x - vel.x) / dt, az = (a.z - vel.z) / dt; vel.copy(a);
      const n = dt > 0.02 ? 2 : 1, h = dt / n; for (let i = 0; i < n; i++) { thv.x += (-13 / L * th.x - 1.5 * thv.x - cl(ax, -14, 14) / L) * h; thv.z += (-13 / L * th.z - 1.5 * thv.z - cl(az, -14, 14) / L) * h; th.addScaledVector(thv, h); } const l = Math.hypot(th.x, th.z); if (l > 0.7) { th.multiplyScalar(0.7 / l); thv.multiplyScalar(0.8); } a.set(th.x, -1, th.z).normalize(); H.q.setFromUnitVectors(DOWN, a); H.body.copy(H.at).sub(b).applyQuaternion(H.q).add(b); tip(); }
    run = true; return true; };
  // (the handle leans with him, so his hands stay in the rings)
  function tip() { const n = H.th.node; if (n === H.th.mesh) return; d.identity().slerp(H.q, sm(H.w)); H.th.mesh.getWorldQuaternion(e); n.quaternion.copy(e).invert().multiply(d).multiply(e); }
  H.near = (p, y) => { near = Math.hypot(p.x - H.at.x, p.z - H.at.z) < (H.hang ? 1.2 : 0.32) && Math.abs(y - H.at.y) < (H.hang ? 1.6 : 0.7); return near; };
  function spot(j, k, o, q) { const h = H.T[who][j ? 'R' : 'L']; o.fromArray(h.p); q.fromArray(h.q); if (k) { d.setFromAxisAngle(AZ, k * H.T.next * D); o.applyQuaternion(d); q.premultiply(d); } if (flip) { d.setFromAxisAngle(AY, Math.PI); o.applyQuaternion(d); q.premultiply(d); } o.applyMatrix4(H.th.node.matrixWorld); q.premultiply(nq); }
  // the grips of this picture; the wheel: a hand that is turned too far lets go, comes back towards him and takes the next one, never both at once
  function grips(dt) { const n = H.th.node; n.updateWorldMatrix(true, false); n.getWorldQuaternion(nq);
    if (H.T.next) { const k = H.T.next * D, eff = (j) => v + slot[j] * k; for (const j of [0, 1]) { if (re[j] > 0) { re[j] += dt / (REGRIP - 0.09 * cl((Math.abs(vs) - 1.5) / 2.5)); if (re[j] >= 1) re[j] = 0; } else if (H.w >= 1 && !(re[1 - j] > 0 && re[1 - j] < 0.8) && Math.abs(eff(j)) > LIM - 0.1 * cl(Math.abs(vs) / 3) && eff(j) * vs > -1e-3 && Math.abs(eff(j)) >= Math.abs(eff(1 - j)) - 1e-6) { old[j] = slot[j]; const e0 = eff(j); slot[j] -= Math.sign(e0) * Math.max(1, Math.round((Math.abs(e0) + 0.42) / k)); re[j] = 1e-3; } } }
    for (const j of [0, 1]) { spot(j, slot[j], pl[j], qu[j]); if (re[j] > 0) { const u = sm(re[j]); spot(j, old[j], pn, qn); pl[j].lerpVectors(pn, pl[j], u); qu[j].slerpQuaternions(qn, qu[j], u); a.set(0, 0, -1).applyQuaternion(rq); pl[j].addScaledVector(a, 0.1 * Math.sin(Math.PI * re[j])); } } }
  // the pose of his body and the way of his arms: before A.step
  H.want = (dt, moving, effort) => {
    if (!H.th || H.w <= 0) return; t += dt; const w = sm(H.w), n = H.th.name, want = moving ? A.wantTop : A.want, v1 = turnOf(); vs += ((dt > 0 ? wrap(v1 - v) / dt : 0) - vs) * (1 - Math.exp(-12 * dt)); v = v1; if (H.on) grips(dt); const k = H.T.next ? H.T.next * D : 0, go = k ? (cl(v + slot[0] * k, -0.7, 0.7) + cl(v + slot[1] * k, -0.7, 0.7)) / 2 : v - (H.T.zero || 0); lean += (go - lean) * (1 - Math.exp(-26 * dt));
    want(REST, w); if (H.hang) { A.want(HANG, w); const a1 = t * 9, kick = Math.exp(-t * 1.6); A.add('p2', w * (0.05 * Math.sin(t * 2.1) + 0.3 * kick * Math.sin(a1))); A.add('q2', w * (0.05 * Math.sin(t * 2.1 + 2) - 0.3 * kick * Math.sin(a1))); } A.wantTop(OPEN, w); want(P0[n], w); { const L = PM[n]; for (let i = 0; i < L.length; i += 2) A.plus(L[i], L[i + 1] * lean * w); }
    A.add('cp', w * cl(Math.abs(vs) * 2.4, 0, 6)); if (effort > 0) { const q = effort * w; A.add('cp', q * 1.3 * Math.sin(t * 47)); A.add('cr', q * 1.5 * Math.sin(t * 39)); A.add('hy', -0.05 * q); }
    // (a grip he does not quite reach: his hips go a little nearer)
    if (!H.hang) { const m = H.w >= 1 ? Math.max(A.ARM[0].miss || 0, A.ARM[1].miss || 0) + 0.004 : 0; far = cl(far + (m > 0.004 ? Math.min(0.4 * dt, m) : -0.03 * dt), 0, 0.07); if (far > 0) A.add('hz', far * w / A.L); }
    if (H.on) for (const j of [0, 1]) A.hand(j, pl[j], 1, tw[j], 0, 1); };
  // hands and fingers exactly on the grip: after the step and after the breath. (The forearm turns with the hand: what is missing goes into the next picture)
  H.after = (dt, cut) => { if (!H.th || H.w <= 0) { last[0] = last[1] = null; return; } for (const j of [0, 1]) { const R = A.ARM[j], h = HB[j], w = sm(H.w); h.updateWorldMatrix(true, false); h.getWorldPosition(a); R.f.b.getWorldPosition(b); a.sub(b).normalize(); h.getWorldQuaternion(d); e.copy(qu[j]).multiply(d.invert()); const x = 2 * Math.atan2(e.x * a.x + e.y * a.y + e.z * a.z, e.w), y = Math.atan2(Math.sin(x), Math.cos(x)); if (H.on) tw[j] = cl(tw[j] - R.s * y / (Math.PI / 2) * 0.5, -1.6, 1.9);
      h.parent.getWorldQuaternion(d); d.invert().multiply(qu[j]); h.quaternion.slerp(d, w); const l = last[j]; if (l && !cut) { e.copy(h.quaternion); if (l.angleTo(e) < Math.PI - 1e-3) h.quaternion.copy(l).rotateTowards(e, 17 * dt); } (last[j] = l || Q()).copy(h.quaternion); const g = w * (re[j] > 0 ? Math.abs(Math.cos(Math.PI * re[j])) : 1); for (const [o, q] of FG[j]) o.quaternion.slerp(q, g); h.updateMatrixWorld(true); } };
  // (for the tests: how far each hand is from its grip in mm, how bent the wrist, how straight the arm)
  H.measure = () => [0, 1].map((j) => { const R = A.ARM[j], w = V(), k = V(), sh = V(); HB[j].getWorldPosition(w); R.f.b.getWorldPosition(k); R.a.b.getWorldPosition(sh); const u = w.clone().sub(k).normalize(), ax = V(0, fox ? 1 : -1, 0).applyQuaternion(HB[j].getWorldQuaternion(Q())); return [w.distanceTo(pl[j]) * 1000, u.angleTo(ax) / D, w.distanceTo(sh) / R.L]; });
  Object.defineProperty(H, 'slots', { get: () => slot }); return H;
}
