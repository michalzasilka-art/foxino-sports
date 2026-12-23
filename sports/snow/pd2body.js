// FOXINO SPORTS · PADDLING (23 Dec 2026, C1; Michal: "take every fox sport game and fix characters animations"): the body that paddles, new. pd2row.js was the first one: only its arms moved.
// Now the stroke comes out of the hips: he folds forward from the hip with the outer shoulder in front and long arms, the blade goes in, the back pulls while it comes up and turns, the blade comes out at the
// hip, and he swings forward again. One solver for all: Foxino (his shipped body, Mixamo bones) and every crew figure (eleven bones). No clips. Both hands keep their place on the shaft.
//   const R = makeRower(THREE, root, names, { size, top, low, head, share, fold, hang, grip });   // root = the figure's group: +z is ahead, its origin is where it sits
//   R.pose(phase, { side: 1 | -1, power, cheer, amp, look, nod, lean, tilt })   // side 1 = he paddles on his left; phase 0 .. 1 = one stroke; lean, tilt (rad) = what the boat does to him
//   R.drum(phase, { power, cheer, look, lean, tilt })                  // one arm on the catch, the other one when the blades come out
//   R.top, R.low = where the hands hold the paddle now, in the boat's metres round his seat
const TAU = Math.PI * 2, cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); };

// ---- one stroke: [phase, low hand x y z, top hand x y z, lean forward, turn, side lean]; x = metres to the paddling side
const STROKE = [
  [0.00, 0.44, 0.20, 0.74, 0.19, 0.66, 0.56, 0.70, 0.58, 0.10],    // the catch: folded forward from the hip, outer shoulder in front, the blade goes in
  [0.12, 0.45, 0.11, 0.62, 0.20, 0.61, 0.50, 0.64, 0.46, 0.16],
  [0.26, 0.45, 0.09, 0.38, 0.20, 0.59, 0.38, 0.38, 0.10, 0.15],    // the pull: the back comes up and turns, the arms stay long
  [0.40, 0.45, 0.14, 0.13, 0.20, 0.62, 0.29, 0.08, -0.24, 0.09],
  [0.50, 0.47, 0.27, 0.03, 0.17, 0.70, 0.25, -0.07, -0.32, 0.03],  // the blade is out, beside his hip; he sits tall
  [0.64, 0.50, 0.45, 0.17, 0.14, 0.80, 0.28, 0.00, -0.14, -0.03],  // it swings forward, just over the water
  [0.82, 0.48, 0.44, 0.50, 0.14, 0.82, 0.40, 0.40, 0.28, -0.01],
  [0.93, 0.45, 0.33, 0.69, 0.17, 0.75, 0.52, 0.64, 0.52, 0.05],
];
const row = new Float64Array(9), row2 = new Float64Array(9);
export function stroke(ph, out = row) {   // a closed curve through the places above
  const n = STROKE.length; ph -= Math.floor(ph); let i = n - 1; while (i > 0 && STROKE[i][0] > ph) i--; const a = STROKE[(i + n - 1) % n], b = STROKE[i], c = STROKE[(i + 1) % n], d = STROKE[(i + 2) % n], t1 = i + 1 < n ? c[0] : 1, t = (ph - b[0]) / (t1 - b[0]);
  for (let k = 1; k < 10; k++) { const p0 = a[k], p1 = b[k], p2 = c[k], p3 = d[k]; out[k - 1] = 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t); } return out;
}
export const PULL = [0.02, 0.44];   // (the blade is in the water between these phases)
const GRIP = 0.56;   // (from hand to hand on the shaft, m: it never changes)

export const MIXAMO = { hips: 'Hips', spine: ['Spine', 'Spine1', 'Spine2'], neck: 'Neck', head: 'Head', shL: 'LeftShoulder', armL: 'LeftArm', foreL: 'LeftForeArm', handL: 'LeftHand', shR: 'RightShoulder', armR: 'RightArm', foreR: 'RightForeArm', handR: 'RightHand' };
export const CREW = { hips: 'Hips', spine: ['Spine', 'Chest'], neck: 'Neck', head: 'Head', armL: 'ArmL', foreL: 'ForeL', handL: 'HandL', armR: 'ArmR', foreR: 'ForeR', handR: 'HandR' };

export function makeRower(THREE, root, N, o = {}) {
  const Q = () => new THREE.Quaternion(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), by = {}; root.traverse((b) => { by[b.name.replace(/^mixamorig[:_]?/, '')] = b; });
  root.updateMatrixWorld(true); const inv = root.matrixWorld.clone().invert(), M = new THREE.Matrix4(), list = [], at = {}, S = root.scale.x || 1;
  const add = (key, name) => { const b = by[name]; if (!b) return null; const e = { key, b, p: null, q0: Q(), p0: V(), lp: b.position.clone(), q: Q(), pos: V(), D: Q(), s: 1 }; M.multiplyMatrices(inv, b.matrixWorld).decompose(e.p0, e.q0, V()); const k = V(); b.parent.matrixWorld.decompose(V(), e.pq = Q(), k); M.multiplyMatrices(inv, b.parent.matrixWorld).decompose(V(), e.pq, k); e.s = k.x; e.p = list.find((x) => x.b === b.parent) || null; list.push(e); at[key] = e; return e; };
  add('hips', N.hips); const SP = N.spine.map((n, i) => add('sp' + i, n)).filter(Boolean); add('neck', N.neck); add('head', N.head); for (const s of ['L', 'R']) { if (N['sh' + s]) add('sh' + s, N['sh' + s]); add('arm' + s, N['arm' + s]); add('fore' + s, N['fore' + s]); add('hand' + s, N['hand' + s]); }
  const dir = (a, b) => b.p0.clone().sub(a.p0), ARM = {}; for (const s of ['L', 'R']) { const a = at['arm' + s], f = at['fore' + s], h = at['hand' + s], u = dir(a, f), w = dir(f, h); ARM[s] = { a, f, h, la: u.length(), lf: w.length(), ua: u.normalize(), uf: w.normalize() };
    // the hand: which way it points, and the way a shaft lies in it (from the little finger to the thumb); a body with fingers holds the shaft in its fist, a little beyond the wrist
    const pre = s === 'L' ? 'LeftHand' : 'RightHand', at0 = (n) => { const x = V(), b = by[n]; return b ? x.setFromMatrixPosition(M.multiplyMatrices(inv, b.matrixWorld)) : null; }, mid = at0(pre + 'Middle1'), ix = at0(pre + 'Index1'), pk = at0(pre + 'Pinky1'), al = mid ? mid.clone().sub(h.p0) : ARM[s].uf.clone(), ac = ix && pk ? ix.sub(pk) : V(0, 1, 0); ARM[s].fist = mid ? al.length() * (o.fist ?? 0.8) : 0; al.normalize(); ac.addScaledVector(al, -ac.dot(al)).normalize(); ARM[s].H0 = new THREE.Matrix4().makeBasis(al, ac, al.clone().cross(ac)).transpose(); }
  const e1 = new THREE.Euler(), qT = Q(), qI = Q(), d1 = V(), d2 = V(), d3 = V(), t = V(), pole = V(), el = V(), v = V(), top = V(), low = V(), K = { head: 0.74, size: 1, top: [0, 0, 0], low: [0, 0, 0], share: [0.7, 1], fold: 1, hang: 1, grip: GRIP, ...o };   // (top, low: where a body of another shape holds its hands instead, m; fold, hang: how far it bends forward and over its side; share: how much of the back's bend every piece of the spine has taken; the first one is the hip)
  // (size: a bigger body makes a bigger stroke)
  const LEG = [], put = (e, D) => { e.D.copy(D); e.q.copy(D).multiply(e.q0); const pq = e.p ? e.p.q : e.pq; if (e.p) e.pos.copy(e.lp).multiplyScalar(e.s).applyQuaternion(e.p.q).add(e.p.pos); else e.pos.copy(e.p0); e.b.quaternion.copy(pq).invert().multiply(e.q); };
  // both bones of an arm: the hand goes to `to`, the elbow bends towards `pole`
  const hx = V(), hy = V(), hz = V(), nn = V(), H1 = new THREE.Matrix4(), frame = (m, x, y) => m.makeBasis(x, y, d3.crossVectors(x, y)); let cal = false; for (const s in ARM) { ARM[s].U0 = new THREE.Matrix4(); ARM[s].F0 = new THREE.Matrix4(); ARM[s].sg = 1; }
  const arm = (s, to, bend, hold = null, free = false) => { const A = ARM[s], a = A.a, base = a.p; put(a, base.D); t.copy(to).sub(a.pos); if (hold) { hy.copy(hold).normalize(); hx.copy(t).addScaledVector(pole.copy(bend).normalize(), -0.35 * t.length()); hx.addScaledVector(hy, -hx.dot(hy)).normalize(); t.addScaledVector(hx, -A.fist); } let L = t.length(); const R = (A.la + A.lf) * 0.985; A.gap = L - R; if (L > R) { t.multiplyScalar(R / L); L = R; } t.divideScalar(L || 1); const c = cl((A.la * A.la + L * L - A.lf * A.lf) / (2 * A.la * L), -1, 1), h = A.la * Math.sqrt(1 - c * c); pole.copy(bend).addScaledVector(t, -bend.dot(t)).normalize(); el.copy(t).multiplyScalar(A.la * c).addScaledVector(pole, h);
    d2.copy(el).normalize(); v.copy(t).multiplyScalar(L).sub(el).normalize(); nn.crossVectors(t, pole).normalize();
    // (the plane of the elbow says how the arm is turned round its own length: the shortest way there would flip it over when the arm goes across the chest. How it lies in that plane is measured once)
    if (cal) { d1.copy(A.ua).applyQuaternion(base.D); qI.setFromUnitVectors(d1, d2).multiply(base.D); frame(A.U0, A.ua, d1.copy(nn).applyQuaternion(qT.copy(qI).invert())).transpose(); d1.copy(A.uf).applyQuaternion(qI); qT.setFromUnitVectors(d1, v).multiply(qI); frame(A.F0, A.uf, d1.copy(nn).applyQuaternion(qT.invert())).transpose(); }
    put(a, qI.setFromRotationMatrix(frame(H1, d2, nn).multiply(A.U0))); put(A.f, qI.setFromRotationMatrix(frame(H1, v, nn).multiply(A.F0)));
    if (hold) { if (free) { d1.setFromMatrixColumn(H1.copy(A.H0).transpose(), 1).applyQuaternion(qI); const k = d1.dot(hy); if (cal || k * A.sg < -0.6) A.sg = k < 0 ? -1 : 1; if (A.sg < 0) hy.negate(); } hz.crossVectors(hx, hy); qI.setFromRotationMatrix(H1.makeBasis(hx, hy, hz).multiply(A.H0)); } put(A.h, qI); };
  // a paddle that is too far away for his arms comes nearer, with both hands on it (never a hand beside the shaft)
  const fit = (s, p) => { const A = ARM[s], a = A.a, b = a.p, L1 = (A.la + A.lf) * 0.97 + A.fist * 0.85; v.copy(a.lp).multiplyScalar(a.s).applyQuaternion(b.q).add(b.pos); d1.copy(p).divideScalar(S).sub(v); const L = d1.length(); if (L > L1) { d1.multiplyScalar((L1 / L - 1) * S); low.add(d1); top.add(d1); } };
  const sh = V(), bar = V(), T = V(), B = V(), bendO = V(), bendI = V(), D0 = Q(), DH = Q(), DS = [Q(), Q(), Q()];
  const R = { root, at, K, side: 1, top, low, bones: by, ARM,
    // the back: `hip` = how far the pelvis goes along (only a body with legs of its own: they stay where they are), then the spine; the head turns most of it back, a moment later
    back(lean, turn, tilt, nod = 0, look = 0, hip = 0, reach = 0, lead = lean) { if (LEG.length) { e1.set(hip, turn * 0.12, 0, 'YXZ'); D0.setFromEuler(e1); } put(at.hips, D0); for (const l of LEG) l.b.quaternion.copy(l.a).invert().multiply(qT.copy(D0).invert()).multiply(l.a).multiply(l.q);
      SP.forEach((s, i) => { const k = K.share[i], x = i < SP.length - 1 ? lead : lean; e1.set(x * k, turn * (0.35 + 0.65 * (i + 1) / SP.length) * (i < SP.length - 1 ? 0.75 : 1), -tilt * k, 'YXZ'); put(s, DS[i].setFromEuler(e1)); }); const all = SP[SP.length - 1].D; e1.set(lean * (1 - K.head) + nod, turn * 0.2 + look, -tilt * 0.35, 'YXZ'); DH.setFromEuler(e1); if (at.neck) put(at.neck, qI.copy(all).slerp(DH, 0.5)); if (at.head) put(at.head, DH); for (const s of ['shL', 'shR']) if (at[s]) { e1.set(0, reach * (s === 'shL' ? -1 : 1), 0); put(at[s], qI.copy(all).multiply(qT.setFromEuler(e1))); } },
    pose(ph, { side = 1, power = 1, cheer = 0, look = 0, nod = 0, amp = 1, solo = 0, lean = 0, tilt = 0 } = {}) {
      if (R.cal !== side) { R.cal = side; cal = true; R.pose(0.2, { side }); cal = false; }
      const r = stroke(ph), h = stroke(ph + 0.04, row2), out = side > 0 ? 'L' : 'R', inn = side > 0 ? 'R' : 'L', k = (0.7 + 0.35 * power) * amp, kl = k * K.fold, c1 = 1 - cheer, hop = cheer * Math.sin(ph * TAU * 2); R.side = side;
      R.back(r[6] * kl * c1 + lean - 0.1 * cheer + 0.1 * hop, side * -r[7] * k * c1 + 0.12 * cheer * Math.sin(ph * TAU), side * r[8] * K.hang * c1 * (0.6 + 0.4 * k) + tilt + 0.1 * cheer * Math.sin(ph * TAU + 0.8), nod - 0.12 * cheer - 0.05 * hop - 0.09 * k * c1 * Math.cos(ph * TAU + 0.5), look, h[6] * kl * c1 * 0.25 + lean * 0.3, side * r[7] * 0.45 * k * c1, h[6] * kl * c1 + lean - 0.1 * cheer);
      const z = 0.55 + 0.45 * k; low.set(side * (r[0] + K.low[0]), r[1] + K.low[1], 0.3 + (r[2] - 0.3) * z + K.low[2]); top.set(side * (r[3] + K.top[0]), r[4] + K.top[1], 0.32 + (r[5] - 0.32) * z + K.top[2]); sh.copy(top).sub(low).normalize(); top.copy(low).addScaledVector(sh, K.grip); low.multiplyScalar(K.size); top.multiplyScalar(K.size); for (let i = 0; i < 3; i++) { fit(out, low); fit(inn, top); }
      if (cheer > 0.001 && solo) { const w = 0.09 * Math.sin(ph * TAU * 2); low.lerp(v.set(solo * 0.5, 0.62 + w, 0.26), cheer); top.lerp(v.set(solo * 0.54, 0.62 + w - 0.86, 0.3), cheer); }   // (solo = the side: he holds the paddle upright beside him in one hand, the other fist goes up)
      else if (cheer > 0.001) { const w = 0.1 * Math.sin(ph * TAU * 2), q = 0.07 * Math.sin(ph * TAU); low.lerp(v.set(side * 0.46, 1.13 + w + q, 0.12), cheer); top.lerp(v.set(-side * 0.46, 1.13 + w - q, 0.12), cheer); }
      T.copy(top); if (solo && cheer > 0.001) T.lerp(v.set(-solo * 0.62, 1.1 + 0.15 * Math.sin(ph * TAU * 2 + 0.6), 0.14), cheer); T.divideScalar(S); B.copy(low).divideScalar(S); sh.copy(top).sub(low).normalize(); bar.set(-sh.y, sh.x, 0); arm(out, B, bendO.set(side * 0.9, -0.5, -0.5 + cheer), sh); arm(inn, T, bendI.set(-side * (0.5 + 0.3 * cheer), -0.85 + 0.7 * cheer, 0.1 + 0.45 * cheer), bar, true); },
    // the drummer: the whole arm goes up over his head, his body with it, and comes down with weight; one arm on the catch, the other one half a stroke later
    drum(ph, { power = 1, cheer = 0, look = 0, lean = 0, tilt = 0 } = {}) { if (R.cal !== 2) { R.cal = 2; cal = true; R.drum(0.05); cal = false; } const lift = (p) => { p -= Math.floor(p); return Math.min(sm(p / 0.62), sm((1 - p) / 0.27)); }, blow = (p) => { p -= Math.floor(p); return p < 0.4 ? 1 - sm(p / 0.4) : sm((p - 0.84) / 0.16); }, l = lift(ph), r = lift(ph + 0.5), bl = blow(ph), br = blow(ph + 0.5), k = 0.75 + 0.25 * power, c1 = 1 - cheer, pump = 0.09 * Math.sin(ph * TAU * 2) * cheer;
      R.back((0.46 * Math.max(bl, br) - 0.1) * k * c1 + lean - 0.08 * cheer, 0.5 * (l - r) * k * c1, 0.13 * (br - bl) * c1 + tilt, (0.14 * Math.max(bl, br) - 0.08) * c1 - 0.1 * cheer, look - 0.12 * (l - r) * c1);   // (the arm in the air opens the chest to its side, the blow takes the whole back along)
      low.set(0.24 + 0.1 * l, 0.5 + 0.66 * l * k, 0.46 - 0.34 * l * l); top.set(-0.24 - 0.1 * r, 0.5 + 0.66 * r * k, 0.46 - 0.34 * r * r); if (cheer > 0) { low.lerp(v.set(0.44, 1.14 + pump, 0.1), cheer); top.lerp(v.set(-0.44, 1.14 + pump, 0.1), cheer); }
      T.copy(low).divideScalar(S); B.copy(top).divideScalar(S); arm('L', T, bendO.set(0.9, -0.5, -0.4)); arm('R', B, bendI.set(-0.9, -0.5, -0.4)); },
    // legs of a body that has them: he sits, knees up a little and apart (once is enough: they stay, only the pelvis moves)
    sit(spread = 0.2, thigh = 0.05, shin = -0.75) { for (const [s, k] of [['Left', 1], ['Right', -1]]) { const U = by[s + 'UpLeg'], G = by[s + 'Leg'], F = by[s + 'Foot']; if (!U || !G || !F) continue; const aim = (b, c, d) => { root.updateMatrixWorld(true); const w = V(), x = V(), q = Q(), pq = Q(), rq = Q(); b.getWorldPosition(w); c.getWorldPosition(x); x.sub(w).normalize(); root.getWorldQuaternion(rq); d.normalize().applyQuaternion(rq); b.getWorldQuaternion(q); q.premultiply(qI.setFromUnitVectors(x, d)); b.parent.getWorldQuaternion(pq); b.quaternion.copy(pq.invert().multiply(q)); }; aim(U, G, V(k * spread, thigh, 1)); aim(G, F, V(k * spread * 0.2, shin, 0.62)); if (U.parent === at.hips.b) LEG.push({ b: U, q: U.quaternion.clone(), a: at.hips.q0.clone() }); } root.updateMatrixWorld(true); },
  };
  return R;
}
