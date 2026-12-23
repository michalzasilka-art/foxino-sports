// both hands on a thing of models/touch.glb (Blender E). The numbers are in models/gadgets.json: touch[name] = { node, a: { L, R }, b: { L, R } }: p, q = the joint of the hand seen from the node that moves (metres); hold / left = the turns of the fingers
//   const H = handsOn(f, J, 'wheel', () => node, 'a')     f = one of the two (figs.js), J = gadgets.json
//   H.before()  before A.step (after A.begin): the arms go there           H.after()  after it: hands and fingers exactly on the grip           H.slot = [0, 0]: which grip each hand has (wheel: steps of 60 degrees)
import * as THREE from '/penalty/lib/three.module.min.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), Z = V(0, 0, 1);
export function handsOn(f, J, name, node, who) {
  const T = J.touch[name], A = f.A, B = f.F.bones, H = [who === 'a' ? B.LeftHand : B.HandL, who === 'a' ? B.RightHand : B.HandR], FG = [J.left[who].fingers, J.hold[who].fingers], tw = [0, 0], p = [V(), V()], q = [Q(), Q()], nq = Q(), a = V(), b = V(), d = Q(), e = Q(), o = { slot: [0, 0], spin: null, w: 1 };
  const place = () => { const n = node(); n.updateWorldMatrix(true, false); n.getWorldQuaternion(nq); ['L', 'R'].forEach((s, j) => { const h = T[who][s]; p[j].fromArray(h.p); q[j].fromArray(h.q);
    if (o.spin != null) { const m = j ? -1 : 1; a.fromArray(T.thumb[who]); a.x *= m; a.normalize(); b.fromArray(T.at); b.x *= m; d.setFromAxisAngle(a, m * (o.spin - (T.turn ? T.turn[who] : 0)) * Math.PI / 180); p[j].sub(b).applyQuaternion(d).add(b); q[j].premultiply(d); }      // (only for finding the best turn round the bar)
    if (o.slot[j]) { d.setFromAxisAngle(Z, o.slot[j] * T.next * Math.PI / 180); p[j].applyQuaternion(d); q[j].premultiply(d); } n.localToWorld(p[j]); q[j].premultiply(nq); }); };
  o.before = () => { place(); for (const j of [0, 1]) A.hand(j, p[j], o.w, tw[j], 0); };
  o.after = () => { f.root.updateMatrixWorld(true); place(); for (const j of [0, 1]) { const R = A.ARM[j], h = H[j]; h.getWorldPosition(a); R.f.b.getWorldPosition(b); a.sub(b).normalize(); h.getWorldQuaternion(d); e.copy(q[j]).multiply(d.invert()); const s = 2 * Math.atan2(e.x * a.x + e.y * a.y + e.z * a.z, e.w), t = Math.atan2(Math.sin(s), Math.cos(s));      // the forearm turns with the hand: what is missing goes into the next picture
      tw[j] = Math.max(-1.6, Math.min(1.9, tw[j] - R.s * t / (Math.PI / 2) * 0.5)); h.parent.getWorldQuaternion(d); h.quaternion.copy(d.invert().multiply(q[j])); for (const n in FG[j]) if (B[n]) B[n].quaternion.fromArray(FG[j][n]); } f.root.updateMatrixWorld(true); };
  o.measure = () => [0, 1].map((j) => { const R = A.ARM[j], h = H[j], u = V(), s = V(), k = V(), w = V(); h.getWorldPosition(w); R.f.b.getWorldPosition(k); R.a.b.getWorldPosition(s); u.copy(w).sub(k).normalize(); const ax = V(0, who === 'a' ? 1 : -1, 0).applyQuaternion(h.getWorldQuaternion(Q())); return [w.distanceTo(p[j]) * 1000, u.angleTo(ax) * 180 / Math.PI, w.distanceTo(s) / R.L, tw[j]]; });
  return o;
}
