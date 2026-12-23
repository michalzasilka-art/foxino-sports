// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): how a body paddles. One solver for all: Foxino (his shipped body, Mixamo bones) and every crew figure (Blender D's, eleven bones).
// The paddle moves along a fixed path; the back leans and turns with it, both hands stay on the shaft, the elbows bend, the head keeps looking ahead. No clips: every figure can be a
// little early or late (that is what a crew out of rhythm looks like), pull harder in the sprint, or throw its arms up.
//   const R = makeRower(THREE, root, names, { scale });       // root = the figure's group: +z is ahead, its origin is where it sits
//   R.pose(phase, { side: 1 | -1, power, cheer, drum, look })  // side 1 = he paddles on his left; phase 0 .. 1 = one stroke
//   R.grip(topHand, lowHand)                                   // where the paddle is now, in the boat's metres round his seat
const TAU = Math.PI * 2, cl = (v, a, b) => Math.max(a, Math.min(b, v));

// ---- one stroke: [phase, low hand x y z, top hand x y z, lean forward, turn, side lean]; x = metres to the paddling side
const STROKE = [
  [0.00, 0.44, 0.24, 0.62, 0.17, 0.72, 0.42, 0.54, 0.36, 0.10],    // the catch: far forward, the blade goes in
  [0.12, 0.44, 0.14, 0.50, 0.18, 0.66, 0.38, 0.46, 0.26, 0.13],
  [0.26, 0.44, 0.11, 0.30, 0.19, 0.63, 0.33, 0.28, 0.06, 0.12],    // the pull: the back comes up and turns
  [0.40, 0.44, 0.15, 0.10, 0.19, 0.63, 0.28, 0.10, -0.16, 0.08],
  [0.50, 0.46, 0.27, 0.04, 0.17, 0.70, 0.26, 0.04, -0.20, 0.04],   // the blade is out, beside his hip
  [0.64, 0.50, 0.46, 0.18, 0.14, 0.76, 0.28, 0.13, -0.04, 0.00],   // it swings forward, just over the water
  [0.82, 0.48, 0.46, 0.46, 0.14, 0.79, 0.36, 0.38, 0.24, 0.02],
  [0.93, 0.45, 0.36, 0.60, 0.16, 0.77, 0.41, 0.52, 0.34, 0.06],
];
const row = new Float64Array(9);
export function stroke(ph, out = row) {   // a closed curve through the places above
  const n = STROKE.length; ph -= Math.floor(ph); let i = n - 1; while (i > 0 && STROKE[i][0] > ph) i--; const a = STROKE[(i + n - 1) % n], b = STROKE[i], c = STROKE[(i + 1) % n], d = STROKE[(i + 2) % n], t1 = i + 1 < n ? c[0] : 1, t = (ph - b[0]) / (t1 - b[0]);
  for (let k = 1; k < 10; k++) { const p0 = a[k], p1 = b[k], p2 = c[k], p3 = d[k]; out[k - 1] = 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t); } return out;
}
export const PULL = [0.02, 0.44];   // (the blade is in the water between these phases)

export const MIXAMO = { hips: 'Hips', spine: ['Spine', 'Spine1', 'Spine2'], neck: 'Neck', head: 'Head', shL: 'LeftShoulder', armL: 'LeftArm', foreL: 'LeftForeArm', handL: 'LeftHand', shR: 'RightShoulder', armR: 'RightArm', foreR: 'RightForeArm', handR: 'RightHand' };
export const CREW = { hips: 'Hips', spine: ['Spine', 'Chest'], neck: 'Neck', head: 'Head', armL: 'ArmL', foreL: 'ForeL', handL: 'HandL', armR: 'ArmR', foreR: 'ForeR', handR: 'HandR' };

export function makeRower(THREE, root, N, o = {}) {
  const Q = () => new THREE.Quaternion(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), by = {}; root.traverse((b) => { by[b.name.replace(/^mixamorig[:_]?/, '')] = b; });
  root.updateMatrixWorld(true); const inv = root.matrixWorld.clone().invert(), M = new THREE.Matrix4(), list = [], at = {}, S = root.scale.x || 1, reach = o.reach || 1;
  const add = (key, name) => { const b = by[name]; if (!b) return null; const e = { key, b, p: null, q0: Q(), p0: V(), lp: b.position.clone(), q: Q(), pos: V(), D: Q(), s: 1 }; M.multiplyMatrices(inv, b.matrixWorld).decompose(e.p0, e.q0, V()); const k = V(); b.parent.matrixWorld.decompose(V(), e.pq = Q(), k); M.multiplyMatrices(inv, b.parent.matrixWorld).decompose(V(), e.pq, k); e.s = k.x; e.p = list.find((x) => x.b === b.parent) || null; list.push(e); at[key] = e; return e; };
  add('hips', N.hips); const SP = N.spine.map((n, i) => add('sp' + i, n)).filter(Boolean); add('neck', N.neck); add('head', N.head); for (const s of ['L', 'R']) { if (N['sh' + s]) add('sh' + s, N['sh' + s]); add('arm' + s, N['arm' + s]); add('fore' + s, N['fore' + s]); add('hand' + s, N['hand' + s]); }
  const dir = (a, b) => b.p0.clone().sub(a.p0), ARM = {}; for (const s of ['L', 'R']) { const a = at['arm' + s], f = at['fore' + s], h = at['hand' + s], u = dir(a, f), w = dir(f, h); ARM[s] = { a, f, h, la: u.length(), lf: w.length(), ua: u.normalize(), uf: w.normalize() };
    // the hand: which way it points, and the way a shaft lies in it (from the little finger to the thumb); a body with fingers holds the shaft in its fist, a little beyond the wrist
    const pre = s === 'L' ? 'LeftHand' : 'RightHand', at0 = (n) => { const x = V(), b = by[n]; return b ? x.setFromMatrixPosition(M.multiplyMatrices(inv, b.matrixWorld)) : null; }, mid = at0(pre + 'Middle1'), ix = at0(pre + 'Index1'), pk = at0(pre + 'Pinky1'), al = mid ? mid.clone().sub(h.p0) : ARM[s].uf.clone(), ac = ix && pk ? ix.sub(pk) : V(0, 1, 0); ARM[s].fist = mid ? al.length() * (o.fist ?? 0.8) : 0; al.normalize(); ac.addScaledVector(al, -ac.dot(al)).normalize(); ARM[s].H0 = new THREE.Matrix4().makeBasis(al, ac, al.clone().cross(ac)).transpose(); }
  const e1 = new THREE.Euler(), qT = Q(), qI = Q(), d1 = V(), d2 = V(), t = V(), pole = V(), el = V(), v = V(), top = V(), low = V(), X = V(1, 0, 0), HEAD = o.head ?? 0.72, SZ = o.size || 1, OFF = o.top || null;   // (OFF: a body with a big head and short arms holds the top hand lower and further ahead, under its chin)
  // (SZ: a bigger body makes a bigger stroke)
  const put = (e, D) => { e.D.copy(D); e.q.copy(D).multiply(e.q0); const pq = e.p ? e.p.q : e.pq; if (e.p) e.pos.copy(e.lp).multiplyScalar(e.s).applyQuaternion(e.p.q).add(e.p.pos); else e.pos.copy(e.p0); e.b.quaternion.copy(pq).invert().multiply(e.q); };
  // both bones of an arm: the hand goes to `to`, the elbow bends towards `pole`
  const hx = V(), hy = V(), hz = V(), H1 = new THREE.Matrix4(), arm = (s, to, bend, twist = 0, hold = null, free = false) => { const A = ARM[s], a = A.a, base = a.p; put(a, base.D); t.copy(to).sub(a.pos); if (hold) { hy.copy(hold).normalize(); hx.copy(t).addScaledVector(pole.copy(bend).normalize(), -0.35 * t.length()); hx.addScaledVector(hy, -hx.dot(hy)).normalize(); t.addScaledVector(hx, -A.fist); } let L = t.length(); const R = (A.la + A.lf) * 0.985; if (L > R) { t.multiplyScalar(R / L); L = R; } t.divideScalar(L || 1); const c = cl((A.la * A.la + L * L - A.lf * A.lf) / (2 * A.la * L), -1, 1), h = A.la * Math.sqrt(1 - c * c); pole.copy(bend).addScaledVector(t, -bend.dot(t)).normalize(); el.copy(t).multiplyScalar(A.la * c).addScaledVector(pole, h);
    d1.copy(A.ua).applyQuaternion(base.D); d2.copy(el).normalize(); qI.setFromUnitVectors(d1, d2).multiply(base.D); put(a, qI); v.copy(t).multiplyScalar(L).sub(el).normalize(); d1.copy(A.uf).applyQuaternion(a.D); qI.setFromUnitVectors(d1, v).multiply(a.D); put(A.f, qI); if (twist) { qT.setFromAxisAngle(v, twist); qI.premultiply(qT); }
    if (hold) { if (free) { d1.setFromMatrixColumn(H1.copy(A.H0).transpose(), 1).applyQuaternion(qI); if (d1.dot(hy) < 0) hy.negate(); } hz.crossVectors(hx, hy); qI.setFromRotationMatrix(H1.makeBasis(hx, hy, hz).multiply(A.H0)); } put(A.h, qI); };
  const sh = V(), bar = V(), T = V(), B = V(), bendO = V(), bendI = V(), D0 = Q(), DH = Q(), DS = [Q(), Q(), Q()];
  const R = { root, at, side: 1, top, low, bones: by,
    // the back: lean, turn and side lean are shared out over the spine; the head turns most of it back
    back(lean, turn, tilt, nod = 0, look = 0) { put(at.hips, D0.identity()); e1.set(lean, turn, -tilt, 'YXZ'); qT.setFromEuler(e1); SP.forEach((s, i) => { DS[i].identity().slerp(qT, (i + 1) / SP.length); put(s, DS[i]); }); const all = SP[SP.length - 1].D; e1.set(lean * (1 - HEAD) + nod, turn * 0.25 + look, -tilt * 0.3, 'YXZ'); DH.setFromEuler(e1); if (at.neck) put(at.neck, qI.copy(all).slerp(DH, 0.5)); if (at.head) put(at.head, DH); for (const s of ['shL', 'shR']) if (at[s]) put(at[s], all); },
    pose(ph, { side = 1, power = 1, cheer = 0, look = 0, nod = 0, amp = 1, solo = 0 } = {}) {
      const r = stroke(ph), out = side > 0 ? 'L' : 'R', inn = side > 0 ? 'R' : 'L', k = (0.75 + 0.35 * power) * amp; R.side = side;
      R.back((r[6] * k) * (1 - cheer) - 0.12 * cheer, side * -r[7] * k * (1 - cheer), side * r[8] * (1 - cheer), nod - 0.1 * cheer, look);
      low.set(side * r[0], r[1], r[2] * (0.82 + 0.18 * k)).multiplyScalar(SZ); top.set(side * r[3], r[4], r[5] * (0.82 + 0.18 * k)).multiplyScalar(SZ); if (OFF) { top.x += side * OFF[0]; top.y += OFF[1]; top.z += OFF[2]; low.y += OFF[3]; }
      if (cheer > 0.001 && solo) { const w = Math.sin(ph * TAU * 2) * 0.05; low.lerp(v.set(solo * 0.5, 0.62 + w, 0.26), cheer); top.lerp(v.set(solo * 0.54, 0.62 + w - 0.86, 0.3), cheer); }   // (solo = the side: he holds the paddle upright beside him in one hand, the other fist goes up)
      else if (cheer > 0.001) { const w = Math.sin(ph * TAU * 2) * 0.05; low.lerp(v.set(side * 0.46, 1.18 + w, 0.12), cheer); top.lerp(v.set(-side * 0.46, 1.18 - w, 0.12), cheer); }
      T.copy(top); if (solo && cheer > 0.001) T.lerp(v.set(-solo * 0.62, 1.16 + 0.07 * Math.sin(ph * TAU * 2 + 0.6), 0.14), cheer); T.divideScalar(S); B.copy(low).divideScalar(S); sh.copy(top).sub(low).normalize(); bar.set(-sh.y, sh.x, 0); arm(out, B, bendO.set(side * 0.9, -0.5, -0.5 + cheer), 0, sh); arm(inn, T, bendI.set(-side * 0.8, -0.35 + 0.2 * cheer, -0.45 + cheer), 0, bar, true); },
    // the drummer: two beats a stroke, one arm after the other
    drum(ph, { power = 1, cheer = 0, look = 0 } = {}) { const a = ph * TAU * 2, hit = (x) => Math.pow(0.5 + 0.5 * Math.cos(x), 2.2), l = hit(a), r = hit(a + Math.PI); R.back(0.1 + 0.12 * (l + r - 0.6) * power, 0.16 * (l - r), 0, 0.12 * Math.sin(a), look);
      low.set(0.22, 0.52 + 0.42 * (1 - l) * (0.7 + 0.5 * power), 0.44 - 0.12 * (1 - l)); top.set(-0.22, 0.52 + 0.42 * (1 - r) * (0.7 + 0.5 * power), 0.44 - 0.12 * (1 - r)); if (cheer > 0) { low.lerp(v.set(0.44, 1.2, 0.1), cheer); top.lerp(v.set(-0.44, 1.2, 0.1), cheer); }
      T.copy(low).divideScalar(S); B.copy(top).divideScalar(S); arm('L', T, bendO.set(0.9, -0.5, -0.4)); arm('R', B, bendI.set(-0.9, -0.5, -0.4)); },
    // legs of a body that has them: he sits, knees up a little and apart (once is enough: they never move)
    sit(spread = 0.2, thigh = 0.05, shin = -0.75) { for (const [s, k] of [['Left', 1], ['Right', -1]]) { const U = by[s + 'UpLeg'], G = by[s + 'Leg'], F = by[s + 'Foot']; if (!U || !G || !F) continue; const aim = (b, c, d) => { root.updateMatrixWorld(true); const w = V(), x = V(), q = Q(), pq = Q(), rq = Q(); b.getWorldPosition(w); c.getWorldPosition(x); x.sub(w).normalize(); root.getWorldQuaternion(rq); d.normalize().applyQuaternion(rq); b.getWorldQuaternion(q); q.premultiply(qI.setFromUnitVectors(x, d)); b.parent.getWorldQuaternion(pq); b.quaternion.copy(pq.invert().multiply(q)); }; aim(U, G, V(k * spread, thigh, 1)); aim(G, F, V(k * spread * 0.2, shin, 0.62)); } root.updateMatrixWorld(true); },
  };
  return R;
}
