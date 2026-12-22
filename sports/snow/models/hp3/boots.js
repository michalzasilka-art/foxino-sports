// Boots stay on the board, whatever is mixed. The mixer turns every joint on its own: half 'ride' + half 'carve_right' would pull the boots 15 cm off the board.
//   import { bootsOn } from './models/hp3/boots.js';
//   const boots = bootsOn(gltf.scene, THREE);     once per rider (after cloning)
//   mixer.update(dt); boots();                    every frame, for every rider, always (a clip that plays alone is not changed)
// The board leads (it comes from the mix), hips and arms stay as mixed, only the two legs are bent again. The places of the boots come from the file (Board.userData.boots).
export function bootsOn(scene, THREE) {
  const N = {}; scene.traverse((o) => { N[o.name.replace(/^mixamorig:?/, '')] = o; });
  const B = N.Board, D = B && B.userData.boots; if (!D) return () => 0;
  const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion(), a = V(), k = V(), c = V(), to = V(), n = V(), pole = V(), u = V(), w = V(), s = V(), bq = Q(), pq = Q(), oq = Q(), t = Q();
  const legs = ['Left', 'Right'].map((l, i) => ({ up: N[l + 'UpLeg'], knee: N[l + 'Leg'], foot: N[l + 'Foot'], at: V().fromArray(D[i]), turn: Q().fromArray(D[i], 3) }));
  // turns a joint by a world turn that brings the direction `from` to the direction `dir`
  const swing = (o, from, dir) => { t.setFromUnitVectors(from.normalize(), dir.normalize()); o.getWorldQuaternion(oq); o.parent.getWorldQuaternion(pq); o.quaternion.copy(pq.invert().multiply(t.multiply(oq))); o.updateMatrix(); o.updateWorldMatrix(false, true); };
  return () => {
    let miss = 0; scene.updateWorldMatrix(true, true); B.matrixWorld.decompose(s, bq, w);
    for (const L of legs) {
      a.setFromMatrixPosition(L.up.matrixWorld); k.setFromMatrixPosition(L.knee.matrixWorld); c.setFromMatrixPosition(L.foot.matrixWorld); to.copy(L.at).applyMatrix4(B.matrixWorld);
      const l1 = a.distanceTo(k), l2 = k.distanceTo(c), far = a.distanceTo(to), d = Math.min(Math.max(far, Math.abs(l1 - l2) * 1.001), (l1 + l2) * .9995); miss = Math.max(miss, Math.abs(far - d));
      n.copy(to).sub(a).divideScalar(far || 1); pole.copy(k).sub(a); pole.addScaledVector(n, -pole.dot(n)); if (pole.lengthSq() < 1e-10) pole.set(0, 1, 0).addScaledVector(n, -n.y); pole.normalize();
      const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
      u.copy(k).sub(a); w.copy(n).multiplyScalar(x).addScaledVector(pole, h); swing(L.up, u, w);
      k.setFromMatrixPosition(L.knee.matrixWorld); c.setFromMatrixPosition(L.foot.matrixWorld); u.copy(c).sub(k); w.copy(a).addScaledVector(n, d).sub(k); swing(L.knee, u, w);
      L.foot.parent.getWorldQuaternion(pq); L.foot.quaternion.copy(pq.invert().multiply(oq.copy(bq).multiply(L.turn))); L.foot.updateMatrix(); L.foot.updateWorldMatrix(false, true);
    }
    return miss;      // more than 0 only if a leg is too short to reach
  };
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
