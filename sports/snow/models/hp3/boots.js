// Boots stay on the board, whatever is mixed. The mixer turns every joint on its own: half 'ride' + half 'carve_right' would pull the boots 15 cm off the board.
//   import { bootsOn } from './models/hp3/boots.js';
//   const boots = bootsOn(gltf.scene, THREE);     once per rider (after cloning)
//   boots.undo(); mixer.update(dt); boots();      every frame, for every rider, always (a clip that plays alone is not changed)
//   boots.low = 0.3                               v3: how near a hip may come to its boot, in parts of the leg. Half 'carve_left' + half 'carve_right' would put him through his own board: he goes up over it instead
// The board leads (it comes from the mix), hips and arms stay as mixed, only the two legs are bent again. The places of the boots come from the file (Board.userData.boots).
export function bootsOn(scene, THREE) {
  const N = {}; scene.traverse((o) => { N[o.name.replace(/^mixamorig:?/, '')] = o; });
  const B = N.Board, D = B && B.userData.boots; if (!D) return Object.assign(() => 0, { undo() {}, cut() {}, low: 0 });
  const H = N.Hips, h0 = H.position.clone(), h1 = H.position.clone(); let lifted = false;
  const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion(), a = V(), k = V(), c = V(), to = V(), n = V(), pole = V(), u = V(), w = V(), s = V(), hinge = V(), h2 = V(), up = V(), push = V(), h3 = V(), g = V(), t2 = Q(), ID = Q(), bq = Q(), pq = Q(), oq = Q(), t = Q();
  const legs = ['Left', 'Right'].map((l, i) => ({ up: N[l + 'UpLeg'], knee: N[l + 'Leg'], foot: N[l + 'Foot'], at: V().fromArray(D[i]), turn: Q().fromArray(D[i], 3) }));
  // turns a joint by a world turn that brings the direction `from` to the direction `dir`
  const swing = (o, from, dir) => { t.setFromUnitVectors(from.normalize(), dir.normalize()); o.getWorldQuaternion(oq); o.parent.getWorldQuaternion(pq); o.quaternion.copy(pq.invert().multiply(t.multiply(oq))); o.updateMatrix(); o.updateWorldMatrix(false, true); };
  // the same, and the hinge of the knee comes along: (from, h) goes to (dir, g), so a bone never lies twisted
  const place = (o, from, h, dir, g) => { t.setFromUnitVectors(from.normalize(), dir.normalize()); h2.copy(h).applyQuaternion(t); t2.setFromAxisAngle(dir, Math.atan2(h3.crossVectors(h2, g).dot(dir), h2.dot(g))); t.premultiply(t2); o.getWorldQuaternion(oq); o.parent.getWorldQuaternion(pq); o.quaternion.copy(pq.invert().multiply(t.multiply(oq))); o.updateMatrix(); o.updateWorldMatrix(false, true); };
  const run = (dt = 1 / 60) => {
    let miss = 0; scene.updateWorldMatrix(true, true); B.matrixWorld.decompose(s, bq, w); up.set(0, 0, 1).applyQuaternion(bq); push.set(0, 0, 0);
    // (away from the boot, and the nearer he is, the more straight up from the board: so there is no jump, wherever the hip passes)
    for (let e = 0; e < 4; e++) { const L = legs[e & 1]; a.setFromMatrixPosition(L.up.matrixWorld); k.setFromMatrixPosition(L.knee.matrixWorld); c.setFromMatrixPosition(L.foot.matrixWorld); to.copy(L.at).applyMatrix4(B.matrixWorld); const L0 = a.distanceTo(k) + k.distanceTo(c), d = a.add(push).distanceTo(to), x = (d / L0 - run.low) / 0.045; if (x > 8) continue; const want = (run.low + 0.045 * Math.log(1 + Math.exp(x))) * L0, r = Math.min(1, d / want), m = want - d; push.addScaledVector(up, m * (1 - r)).addScaledVector(a.sub(to), m * r / Math.max(d, 1e-6)); }
    if (push.lengthSq() > 1e-10) { h0.copy(H.position); H.parent.worldToLocal(u.setFromMatrixPosition(H.matrixWorld).add(push)); H.position.copy(u); h1.copy(u); lifted = true; scene.updateWorldMatrix(true, true); }
    for (const L of legs) {
      a.setFromMatrixPosition(L.up.matrixWorld); k.setFromMatrixPosition(L.knee.matrixWorld); c.setFromMatrixPosition(L.foot.matrixWorld); to.copy(L.at).applyMatrix4(B.matrixWorld);
      const l1 = a.distanceTo(k), l2 = k.distanceTo(c), far = a.distanceTo(to), d = Math.min(Math.max(far, Math.abs(l1 - l2) * 1.001), (l1 + l2) * .9995); miss = Math.max(miss, Math.abs(far - d));
      n.copy(to).sub(a).divideScalar(far || 1);
      // the way the knee points comes from its hinge (Blender's x of the thigh when the leg is nearly straight), so it never turns over when hip and boot come near each other
      u.copy(k).sub(a).normalize(); w.copy(c).sub(k).normalize(); hinge.crossVectors(w, u); const sn = hinge.length(), y = Math.min(1, Math.max(0, (sn - 0.08) / 0.3)); if (sn > 1e-6) hinge.divideScalar(sn); h2.set(1, 0, 0).applyQuaternion(L.up.getWorldQuaternion(oq)); hinge.multiplyScalar(y).addScaledVector(h2, 1 - y).normalize();
      // on a board the knees always point about the same way, seen from the board. Two mixed clips can turn them over for some pictures: the hinge follows only as fast as a knee can
      h3.copy(hinge).applyQuaternion(t2.copy(bq).invert()); if (!L.h) L.h = h3.clone(); else { const an = L.h.angleTo(h3), most = run.rate * dt; if (an > most) { t2.setFromUnitVectors(L.h, h3); t2.slerp(ID, 1 - most / an); L.h.applyQuaternion(t2).normalize(); } else L.h.copy(h3); }
      g.copy(L.h).applyQuaternion(bq); pole.crossVectors(g, n); if (pole.lengthSq() < 1e-10) pole.set(0, 1, 0).addScaledVector(n, -n.y); pole.normalize();
      const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
      u.copy(k).sub(a); w.copy(n).multiplyScalar(x).addScaledVector(pole, h); g.crossVectors(n, pole); place(L.up, u, hinge, w, g);
      k.setFromMatrixPosition(L.knee.matrixWorld); c.setFromMatrixPosition(L.foot.matrixWorld); u.copy(c).sub(k); w.copy(a).addScaledVector(n, d).sub(k); swing(L.knee, u, w);
      L.foot.parent.getWorldQuaternion(pq); L.foot.quaternion.copy(pq.invert().multiply(oq.copy(bq).multiply(L.turn))); L.foot.updateMatrix(); L.foot.updateWorldMatrix(false, true);
    }
    return miss;      // more than 0 only if a leg is too short to reach
  };
  run.low = 0.3; run.rate = 3; run.cut = () => { for (const L of legs) L.h = null; }; run.undo = () => { if (lifted && H.position.equals(h1)) H.position.copy(h0); lifted = false; }; return run;
}

// Carving by steering strength: the two carve clips lie over whatever he rides with (ride, steep, tuck, crouch, pump ...).
//   const steer = carver(acts);                              acts = { name: AnimationAction } of one rider
//   steer(own, dt);                                          before mixer.update; own = his lean AGAINST THE SNOW in radians, + = to the right (toe side), - = to the left (heel side)
// The clips lean him over by themselves (full = 55 to 60 degrees of edge), so the figure itself gets only the slope of the snow: root.rotation.z = bank, NOT bank + lean. In the air and in a slam call steer(0, dt, true).
export function carver(acts, full = 0.78, speed = 9) {
  const R = acts.carve_right, L = acts.carve_left, base = Object.keys(acts).filter((n) => n !== 'carve_right' && n !== 'carve_left').map((n) => acts[n]); let e = 0;
  for (const a of [R, L]) { a.enabled = true; a.setEffectiveTimeScale(1); a.weight = 0; a.play(); }
  return (own, dt, now = false) => { const to = Math.max(-1, Math.min(1, own / full)); e += (to - e) * (1 - Math.exp(-(now ? 24 : speed) * dt)); if (Math.abs(e) < 0.004 && !to) e = 0; R.weight = Math.max(0, e); L.weight = Math.max(0, -e); const w = 1 - Math.abs(e); for (const a of base) a.weight = w; return e; };      // (.weight, not setEffectiveWeight: running cross-fades go on)
}

// The clips of the rider files are one packed block (a glTF clip list would cost 170 KB of text for each rider). Right after loading, before the mixer:
//   const g = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(file); await clips(g, THREE);      g.animations is then the full list of AnimationClips, names as always
// A file that still has its clips the usual way is left alone.
export async function clips(g, THREE) {
  const C = g.userData && g.userData.clips; if (!C || g.animations.length) return g.animations; const P = g.parser, view = (i) => P.getDependency('bufferView', i), [cn, tm, rt, ps] = await Promise.all([C.count, C.time, C.rot, C.pos].map(view)), N = new Uint8Array(cn), D = new Uint8Array(tm), Q = new Int16Array(rt), M = new Uint16Array(ps);
  const turn = await Promise.all(C.turn.map((i) => P.getDependency('node', i))), move = await Promise.all(C.move.map((m) => P.getDependency('node', m[0]))); let c = 0, t = 0, q = 0, m = 0;
  for (const [name, T] of C.names) {
    const tracks = [], f = T / Math.round(T * 60), times = (n) => { const a = new Float32Array(n); let k = 0; for (let i = 0; i < n; i++) a[i] = Math.min(T, (k += D[t++]) * f); return a; };
    for (const o of turn) { const n = N[c++], a = times(n), v = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) v[i] = Q[q++] / 32767; tracks.push(new THREE.QuaternionKeyframeTrack(o.name + '.quaternion', a, v)); }
    move.forEach((o, i) => { const n = N[c++], a = times(n), v = new Float32Array(n * 3), [, lo, k] = C.move[i]; for (let y = 0; y < n; y++, m += 4) for (let x = 0; x < 3; x++) v[y * 3 + x] = lo[x] + M[m + x] * k; tracks.push(new THREE.VectorKeyframeTrack(o.name + '.position', a, v)); });
    g.animations.push(new THREE.AnimationClip(name, T, tracks));
  }
  return g.animations;
}
