// FUTURE KIT · how a small body moves (Coder 5, 23 Dec 2026). No clips: every picture is made here from a few numbers (where the hips, the chest, the head, the hands and the feet want to be), so nothing ever jumps from move to move:
// - his steps are made in the world: a foot that stands stays on its place until it is lifted, also when he brakes, turns on the spot, walks sideways or stands on something that moves
// - every number hangs on a spring of its own: hips first, then the chest, the head and the hands a little later, a little too far and back
// - the hands go to what they hold (two bones to a place); on top lies toylife.js (breath, swinging, looking)
//   const A = makeActor(F, 'a');    F = a figure of sports/tennis/tennis2fig.js; from now on it writes his bones (its clips win, sad are still there: A.clip = 0 .. 1)
//   A.step(dt, s)     s = { vx, vz (in his own directions: to his left, ahead), ax, az (how his speed changes), turn (radians a second), ground, vy, air (seconds), yaw, x, y, z (the root), floor(x, y, z) -> height, ride: { x, z, a } what he stands on moved by, run: 0..1 allowed,
//                   bed: with 'free' legs: how high over his root there is a floor (he sits on it, twirls or slides on it): no foot goes into it; null = none
//                   legs: 'free' = the feet go where the pose says also on the ground (sitting, twirling, sliding), flat: both soles on the ground meanwhile, q: the turn of the root when he leans with a slope (else null: only yaw) }
//   before it: A.want(pose, how much) for every layer of this picture, later ones lie over earlier ones;   A.add('cp', degrees) for this picture only, without the spring;   A.hand(0 | 1, place in the world or null, how much, twist, bend)
import * as THREE from '/penalty/lib/three.module.min.js';

const D = Math.PI / 180, TAU = Math.PI * 2, cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t, frac = (x) => x - Math.floor(x);
export const wrap = (a) => { a %= TAU; return a > Math.PI ? a - TAU : a < -Math.PI ? a + TAU : a; };
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), AX = V(1, 0, 0), AY = V(0, 1, 0), AZ = V(0, 0, 1);

// ---------- the numbers of a pose. Lengths: hips in legs, hands in arms (from his shoulder: out, up, ahead), feet in legs (from his hip); turns in degrees: p = forward, r = to his left side, w = turned to his left
const NAMES = 'hx hy hz hp hr hw cp cr cw np nr nw sL sR gL gR iL iR l0 l1 l2 le0 le1 le2 lt lf r0 r1 r2 re0 re1 re2 rt rf p0 p1 p2 pp q0 q1 q2 qp'.split(' '), IX = Object.fromEntries(NAMES.map((n, i) => [n, i])), N = NAMES.length;
// how quickly each number follows (w) and how much it swings (z = 1: not at all)
const SPR = { h: [17, 0.62], c: [14, 0.55], n: [12, 0.6], s: [13, 0.6], g: [20, 0.9], i: [22, 1], l: [17, 0.62], r: [17, 0.62], p: [19, 0.75], q: [19, 0.75] };
// { h: [p, r, w], c: [p, r, w], n: [p, r, w], x, y, z (hips), s (shoulders up), g (0 open .. 1 fist), i (1 = the pointing finger stays straight), A | L, R (hands), E | EL, ER (where the elbow points), t | tL, tR (1 = palm up, -1 = palm down .. in quarter turns), f (hand bent back), F | FL, FR (feet in the air: out, up, ahead, heel up) }
export function pose(o) {
  const L = [], put = (k, a) => a.forEach((v, i) => { if (v != null) L.push(IX[k[i]], v); }), two = (v) => (Array.isArray(v) ? v : [v, v]);
  if (o.h) put(['hp', 'hr', 'hw'], o.h); if (o.c) put(['cp', 'cr', 'cw'], o.c); if (o.n) put(['np', 'nr', 'nw'], o.n); if (o.x != null) put(['hx'], [o.x]); if (o.y != null) put(['hy'], [o.y]); if (o.z != null) put(['hz'], [o.z]); if (o.s != null) put(['sL', 'sR'], two(o.s)); if (o.g != null) put(['gL', 'gR'], two(o.g)); if (o.i != null) put(['iL', 'iR'], two(o.i));
  const l = o.L || o.A, r = o.R || o.A, el = o.EL || o.E, er = o.ER || o.E; if (l) put(['l0', 'l1', 'l2'], l); if (r) put(['r0', 'r1', 'r2'], r); if (el) put(['le0', 'le1', 'le2'], el); if (er) put(['re0', 're1', 're2'], er); if (o.t != null) put(['lt', 'rt'], two(o.t)); if (o.f != null) put(['lf', 'rf'], two(o.f));
  const a = o.FL || o.F, b = o.FR || o.F; if (a) put(['p0', 'p1', 'p2', 'pp'], a); if (b) put(['q0', 'q1', 'q2', 'qp'], b); return Float32Array.from(L);
}
export const REST = pose({ h: [0, 0, 0], c: [0, 0, 0], n: [0, 0, 0], x: 0, y: -0.035, z: 0, s: 0, g: 0.32, i: 0, A: [0.27, -0.93, 0.1], E: [0.55, 0, -0.85], t: 0, f: 0, F: [0.12, -0.9, 0.05, 12] });
// the same pose seen in a mirror (his left hand does what the right one did)
const MIR = new Map(), SWAP = NAMES.map((n) => IX[{ sL: 'sR', sR: 'sL', gL: 'gR', gR: 'gL', iL: 'iR', iR: 'iL' }[n] || (/^l/.test(n) ? 'r' + n.slice(1) : /^r/.test(n) ? 'l' + n.slice(1) : n === 'pp' ? 'qp' : n === 'qp' ? 'pp' : /^p/.test(n) ? 'q' + n.slice(1) : /^q/.test(n) ? 'p' + n.slice(1) : n)]), NEG = new Set(['hx', 'hr', 'hw', 'cr', 'cw', 'nr', 'nw'].map((n) => IX[n]));
export const mirror = (p) => { let m = MIR.get(p); if (!m) { m = Float32Array.from(p); for (let i = 0; i < p.length; i += 2) { m[i] = SWAP[p[i]]; if (NEG.has(p[i])) m[i + 1] = -p[i + 1]; } MIR.set(p, m); } return m; };
const ARMR = new Set(NAMES.filter((n) => /^r|^sR|^gR|^iR/.test(n)).map((n) => IX[n]));
const LEGS = new Set('hx hy hz hp hr hw'.split(' ').map((n) => IX[n]));

export function makeActor(F, who) {
  const root = F.root, fox = F.kind === 'fox', R = F.life.bones, T = new Float32Array(N), X = new Float32Array(N), VV = new Float32Array(N), ADD = new Float32Array(N), O = new Float32Array(N), W0 = new Float32Array(N), Z0 = new Float32Array(N); NAMES.forEach((n, i) => { [W0[i], Z0[i]] = SPR[n[0]]; });
  const e1 = new THREE.Matrix4(), qa = Q(), qb = Q(), qc = Q(), qd = Q(), va = V(), vb = V(), vc = V(), vd = V(), ve = V(), vf = V(), vg = V(), vh = V();

  // ---------- his bones as they were bound: he stands straight, arms hanging. From there everything is measured
  let sk = null; root.traverse((o) => { if (o.isSkinnedMesh && !sk && o.skeleton.bones.length > 20) sk = o.skeleton; }); const BIND = new Map(); sk.bones.forEach((b, i) => { const q = Q(); sk.boneInverses[i].clone().invert().decompose(va, q, vb); BIND.set(b, q); });
  const G = F.bones, at0 = root.position.clone(), rot0 = root.rotation.clone(); root.position.set(0, 0, 0); root.rotation.set(0, 0, 0); F.life.undo(); root.updateMatrixWorld(true); const base = R.hips.parent, baseQ = base.getWorldQuaternion(Q()), baseI = baseQ.clone().invert(), baseP = base.getWorldPosition(V()), ALL = [];
  const rec = (b, p) => { const r = { b, p, k: (BIND.get(b) || Q()).clone(), q: Q(), w: V(), sc: b.parent.getWorldScale(V()).x, l: Q(), o: b.position.clone() }; ALL.push(r); return r; };
  const hips = rec(R.hips, null), spine = []; { let p = hips; for (const k of ['spine0', 'spine1', 'spine2']) if (R[k]) { p = rec(R[k], p); spine.push(p); } } const chest = spine[spine.length - 1], neck = rec(R.neck, chest), head = rec(R.head, neck);
  const ARM = ['L', 'R'].map((s) => { const sh = rec(R['sh' + s], chest), a = rec(R['arm' + s], sh), f = rec(R['fore' + s], a), m = R['hand' + s].parent !== R['fore' + s] ? rec(R['hand' + s].parent, f) : null, h = rec(R['hand' + s], m || f); return { sh, a, f, m, h, s: s === 'L' ? 1 : -1, i: IX[s === 'L' ? 'l0' : 'r0'], con: V(), cw: 0, cs: 0, on: false, ct: 0, cf: 0 }; });
  const LEG = ['L', 'R'].map((s, j) => { const a = rec(R['leg' + s], hips), k = rec(R['shin' + s], a), f = rec(R['foot' + s], k), t = fox ? rec(G[(s === 'L' ? 'Left' : 'Right') + 'ToeBase'], f) : null; return { a, k, f, t, s: j ? -1 : 1, i: IX[j ? 'q0' : 'p0'], on: true, x: 0, y: 0, z: 0, yaw: 0, g: 0, gT: 0.2, from: V(), fromP: 0, fromY: 0, tip: V(), pit: 0, ang: 0, err: V(), eP: 0, eA: 0, lift: 0 }; });
  // the length of everything, from the straight pose
  const fk = (r) => { if (!r.p) { r.w.copy(r.b.position).multiplyScalar(r.sc).applyQuaternion(baseQ).add(baseP); return; } r.w.copy(r.o).multiplyScalar(r.sc).applyQuaternion(r.p.q).add(r.p.w); }; for (const r of ALL) r.q.copy(r.k); for (const r of ALL) fk(r); { const x = hips.w.x; for (const r of ALL) r.w.x -= x; }
  const basis = (o, d, n) => { va.crossVectors(n, vb.copy(d).negate()); return o.setFromRotationMatrix(e1.makeBasis(n, vb, va)); }, len = (a, b) => a.w.distanceTo(b.w);   // (columns: the hinge, against the bone, the rest)
  for (const A of ARM) { A.l1 = len(A.a, A.f); A.l2 = len(A.f, A.h); A.L = A.l1 + A.l2; const n = V(), d = V().subVectors(A.f.w, A.a.w).normalize(); n.crossVectors(d, vc.set(0, 0, -1)).normalize(); A.ka = basis(Q(), d, n).invert().multiply(A.a.k); d.subVectors(A.h.w, A.f.w).normalize(); n.crossVectors(d, vc.set(0, 0, -1)).normalize(); const kf = basis(Q(), d, n).invert(); A.kf = kf.clone().multiply(A.f.k); A.km = A.m && kf.clone().multiply(A.m.k); A.kh = kf.clone().multiply(A.h.k); }
  for (const L of LEG) { L.l1 = len(L.a, L.k); L.l2 = len(L.k, L.f); L.L = L.l1 + L.l2; const n = V(), d = V().subVectors(L.k.w, L.a.w).normalize(); n.crossVectors(d, AZ).normalize(); L.ka = basis(Q(), d, n).invert().multiply(L.a.k); d.subVectors(L.f.w, L.k.w).normalize(); n.crossVectors(d, AZ).normalize(); L.kk = basis(Q(), d, n).invert().multiply(L.k.k); }
  // the foot: from the ankle to the place it rolls over (body 'fox': the joint of his toes, 'rob' and 'hero': the front of the sole), how high that place is when he stands on it
  const size = F.tall || (fox ? 1.55 : 1.6), SOLE = fox ? 0.0325 * size : 0, LL = LEG[0].L; for (const L of LEG) { L.toe = fox ? L.t.w.clone().sub(L.f.w) : V(L.s * 0.012, -0.123, 0.135); L.hx = Math.abs(L.a.w.x); } const H0 = hips.w.y - LEG[0].f.w.y - LEG[0].toe.y + SOLE, HOME = LEG.map((L) => V(L.s * (L.hx + (fox ? 0.05 : 0.03)) + L.toe.x * 0.5, 0, L.toe.z - 0.035));
  // the fingers close towards the palm; the hands of 'rob' and 'hero' hang with the thumb outside, so they are turned by a quarter first
  const FING = ['L', 'R'].map((s, j) => { const list = fox ? Object.keys(G).filter((n) => n.startsWith(j ? 'RightHand' : 'LeftHand') && /[123]$/.test(n)).map((n) => [G[n], /Thumb/.test(n) ? 0.5 : 1, /Index/.test(n), /Thumb/.test(n)]) : [['Fingers', 1], ['Tips', 1], ['Thumb', 0.7]].map(([n, k]) => [G[n + s], k, false, n === 'Thumb']), up = ARM[j], fd = V().subVectors(up.h.w, up.f.w).normalize(), palm = fox ? V(j ? 1 : -1, 0, 0) : V(0, 0, 1); const a = V().crossVectors(fd, palm).normalize();
    return { c: -1, d: -1, L: list.filter(([b]) => b && BIND.has(b)).map(([b, k, idx, th]) => { const q = BIND.get(b), rest = (BIND.get(b.parent) || Q()).clone().invert().multiply(q), ax = (th ? V().crossVectors(palm, fd).multiplyScalar(j ? 1 : -1).add(a).normalize() : a).clone().applyQuaternion(q.clone().invert()); return { b, k, idx, rest, ax, q: Q() }; }) }; });
  const TW0 = fox ? 0 : -1;

  // ---------- small helpers
  const turned = (o, p, r, w) => { qa.setFromAxisAngle(AY, w * D); qb.setFromAxisAngle(AX, p * D); qc.setFromAxisAngle(AZ, -r * D); return o.copy(qa).multiply(qb).multiply(qc); };
  const DH = Q(), DC = Q(), DN = Q(), DK = Q(), qi = Q(), n1 = V(), n2 = V(), u1 = V(), u2 = V(), pol = V(), qh = Q();
  // two bones from S to d (seen from S), the joint between them on the side of pol: n1 = the hinge, u1, u2 = the two directions
  const two = (d, l1, l2, arm, most) => { const l = d.length() || 1e-6, m = cl(l, Math.abs(l1 - l2) * 1.03 + 1e-4, (l1 + l2) * 0.997); vd.copy(d).divideScalar(l); n1.crossVectors(vd, pol); if (n1.lengthSq() < 1e-6) n1.set(1, 0, 0); n1.normalize(); if (arm) { if (arm.n) { va.copy(arm.n).applyQuaternion(DC); va.addScaledVector(vd, -va.dot(vd)); if (va.lengthSq() > 0.01) { va.normalize(); const c = cl(va.dot(n1), -1, 1), g = Math.acos(c); if (g > most) { vb.crossVectors(va, n1); const sg = vb.dot(vd) >= 0 ? 1 : -1; n1.copy(va).applyAxisAngle(vd, sg * most); } } } else arm.n = V(); arm.n.copy(n1).applyQuaternion(qa.copy(DC).invert()); } ve.crossVectors(n1, vd); const x = (l1 * l1 - l2 * l2 + m * m) / (2 * m), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)); u1.copy(vd).multiplyScalar(x).addScaledVector(ve, h); u2.copy(vd).multiplyScalar(m).sub(u1).normalize(); u1.normalize(); return l - m; };
  const toRoot = (o, p) => { if (S.q) return o.set(p.x - S.x, p.y - S.y, p.z - S.z).applyQuaternion(qi.copy(S.q).invert()); const c = Math.cos(S.yaw), n = Math.sin(S.yaw), x = p.x - S.x, z = p.z - S.z; return o.set(x * c - z * n, p.y - S.y, x * n + z * c); };
  let S = { yaw: 0, x: 0, y: 0, z: 0 };
  const A = { who, L: LL, H: H0, ARM, LEG, ph: 0, gw: 0, clip: 0, stiff: 1, airW: 0, ALL, IX, X, pins: [0, 0], short: 1, wide: 0, over: 0, slow: 1, mode: 'ground', still: 0, off: 0,
    want(p, w = 1) { if (w <= 0.001) return; for (let i = 0; i < p.length; i += 2) { const k = p[i]; T[k] += (p[i + 1] - T[k]) * w; } },
    // the same without the legs and hips (he runs on while his arms do it)
    wantTop(p, w = 1) { if (w <= 0.001) return; for (let i = 0; i < p.length; i += 2) { const k = p[i]; if (LEGS.has(k)) continue; T[k] += (p[i + 1] - T[k]) * w; } },
    // his right arm does only this (he holds a tool in it), whatever the rest of him does
    armR(p) { for (const k of ARMR) { T[k] = 0; ADD[k] = 0; } for (const q of [REST, p]) for (let i = 0; i < q.length; i += 2) if (ARMR.has(q[i])) T[q[i]] = q[i + 1]; },
    begin() { T.fill(0); ADD.fill(0); A.want(REST); A.stiff = 1; for (const a of ARM) a.on = false; },
    add(n, v) { ADD[IX[n]] += v; }, to(n, v) { T[IX[n]] += v; }, plus(i, v) { ADD[i] += v; }, push(n, v) { VV[IX[n]] += v; }, get: (n) => X[IX[n]],
    hand(j, p, w = 1, t = 0, f = 0, hard = 0) { const a = ARM[j]; if (!p) return; a.on = true; a.want = w; a.con.copy(p); a.ct = t; a.cf = f; a.hard = hard; },   // (hard = 1: exactly there in this picture, it does not come after)
    cut() { first = true; for (const l of LEG) l.has = false; for (const a of ARM) { a.cw = 0; a.on = false; a.n = a.v = null; } },
  };
  let first = true;

  // ---------- the feet
  const cycle = (sp) => (sp < 1 ? mix(0.7, 0.62, sp) : sp < 2.2 ? mix(0.62, 0.5, (sp - 1) / 1.2) : sp < 3.2 ? mix(0.5, 0.44, sp - 2.2) : Math.max(0.36, mix(0.44, 0.39, (sp - 3.2) / 1.1))) * (fox ? 1 : 1.04) * A.short;
  const world = (o, p) => { if (S.q) { o.copy(p).applyQuaternion(S.q); o.x += S.x; o.z += S.z; return o; } const c = Math.cos(S.yaw), n = Math.sin(S.yaw); return o.set(S.x + p.x * c + p.z * n, 0, S.z - p.x * n + p.z * c); };
  const keep = (L, x, y, z, p, a) => { L.err.set(L.tip.x - x, L.tip.y - y, L.tip.z - z); L.eP = L.pit - p; L.eA = wrap(L.ang - a); };   // (what he does now begins where the foot is; the rest runs out)
  const here = (L) => { if (L.w) toRoot(L.tip, vh.set(L.w[0], L.w[1], L.w[2])); };   // (where the foot was in the last picture, seen from where he is now)
  // how high the ground is under this foot (the ball of the foot and a little ahead of it), against his own place
  const ground = (floor, L, x = L.x, z = L.z) => { if (!floor) return 0; const a = S.yaw + L.ang, f = floor(x, S.y, z) - S.y, g = floor(x + Math.sin(a) * 0.07, S.y, z + Math.cos(a) * 0.07) - S.y, r = Math.hypot(S.x - x, S.z - z), n = (m) => { const k = Math.min(1, m / (r || 1)); return floor(x + (S.x - x) * k, S.y, z + (S.z - z) * k) - S.y; }, e = f < -0.08 ? Math.max(n(0.08), n(0.17)) : n(0.08), h = Math.max(Math.abs(f) < 0.4 ? f : -9, Math.abs(g) < 0.3 ? g : -9, Math.abs(e) < 0.3 ? e : -9); return h < -1 ? 0 : h; };   // (and a little nearer to him: on the edge of a step the foot stays on it)
  function plant(L, floor) { here(L); world(vh, L.tip); L.x = vh.x; L.z = vh.z; const f = ground(floor, L); L.y = f + S.y; L.yaw = S.yaw + L.ang; L.on = true; L.g = 0; keep(L, L.tip.x, L.y - S.y, L.tip.z, 0, L.ang); }
  function lift(L, secs) { here(L); L.on = L.late = false; L.g = 0; L.gT = secs; L.from.copy(L.tip); L.fromP = L.pit; L.fromY = L.ang; L.err.set(0, 0, 0); L.eP = L.eA = 0; }
  function feet(dt, s) {
    const sp = Math.hypot(s.vx, s.vz), go = s.go && sp > 0.3, run = sm((sp - 1.3) / 1.5), Tc = cycle(sp), duty = Math.min(mix(0.6, 0.37, run), 1.18 * LL / Math.max(0.1, sp * Tc)), fade = Math.exp(-20 * dt); A.run = run; A.duty = duty;
    A.gw += cl((go ? cl(sp / 1.1) : 0) - A.gw, -dt / 0.13, dt / 0.09); A.still = go ? 0 : A.still + dt; const vx = s.vx, vz = s.vz;
    if (s.ride) for (const L of LEG) if (L.on) { const r = s.ride; if (r.a) { const dx = L.x - r.x0, dz = L.z - r.z0, c = Math.cos(r.a), n = Math.sin(r.a); L.x = r.x0 + dx * c + dz * n; L.z = r.z0 - dx * n + dz * c; L.yaw += r.a; } L.x += r.x; L.z += r.z; L.y += r.y; }
    if (go && !A.was) { let b = 0, bd = -1e9; LEG.forEach((L, i) => { const d = L.on ? -(L.tip.x * vx + L.tip.z * vz) - (L.g > 0 ? 9 : 0) : 5; if (d > bd) { bd = d; b = i; } }); A.ph = frac(duty - 0.5 * b + (LEG[b].on ? 0 : (1 - duty) * Math.min(LEG[b].g, 0.3))); } if (go !== A.was) for (const L of LEG) if (!L.on) { here(L); L.from.copy(L.tip); L.fromP = L.pit; L.fromY = L.ang; L.err.set(0, 0, 0); L.eP = L.eA = 0; L.gT = Math.max(0.09, 0.2 * (1 - L.g)); L.late = !go && L.g > 0.5; L.g = L.g0 = 0; L.re = go; }   // (his step goes on from where the foot is)
    A.tick = (A.tick || 0) + 1; A.was = go; if (go) A.ph = s.sync != null ? s.sync : frac(A.ph + dt / Tc);
    LEG.forEach((L, i) => {
      const h = HOME[i], ha = L.s * (fox ? 6 : 9) * D; let x, y, z, p, a; 
      if (go) {
        const f = frac(A.ph + 0.5 * i), Tsw = Tc * (1 - duty); if (f < duty) { if (!L.on && (L.g = Math.min(1, L.g + dt * 9)) > 0.86) plant(L, s.floor); } else { const g = (f - duty) / (1 - duty); if (L.on || L.re) { L.g0 = Math.min(g, 0.85); if (L.on) lift(L, 0); L.gT = Math.max(0.11, Tsw * (1 - L.g0)); L.re = false; } L.g = Math.max(L.g, Math.min(L.g + dt * 9, cl((g - (L.g0 || 0)) / (1 - (L.g0 || 0))))); }   // (lifted late in the step: the whole way in the time that is left, but never in less than a ninth of a second)
        L.u = f;
      } else if (!L.on) { L.g += dt / Math.min(L.gT, 0.2); if (L.g >= 1) { L.g = 1; } }
      if (L.on) {
        if ((A.tick + 2 * i) % 4 === 0) { const y1 = S.y + ground(s.floor, L); if (Math.abs(y1 - L.y) > 0.02) { L.err.y += L.y - y1; L.y = y1; } }
        va.set(L.x, L.y, L.z); toRoot(vb, va); x = vb.x; z = vb.z; y = vb.y + SOLE; a = wrap(L.yaw - S.yaw); const u = go ? L.u / duty : 0, back = -(x - h.x) * vx - (z - h.z) * vz; p = go ? mix(24, 46, run) * sm((u - 0.38) / 0.62) * cl(back / (sp * 0.1)) - (1 - run) * 14 * (1 - sm(u / 0.3)) : 0; if (Math.abs(a - ha) > 1.0) { const k = a - ha - Math.sign(a - ha); L.yaw -= k; a -= k; }   // (turned too far: the foot turns on its ball)
        if (p < 0) y += Math.sin(-p * D) * 0.2 * size / 1.55;
      } else {
        // through the air: from the speed of the ground to the speed of the ground, so it neither tears off nor lands with a slip
        const g = L.g, Tsw = L.gT, k = go ? 1 : 0, reach = Tc * duty * mix(0.5, 0.42, run); if (go && (g < 0.4 || sp >= L.vs)) { L.vx = vx * reach; L.vz = vz * reach; L.vs = sp; } if (go || !L.late) { L.tx = h.x * (1 - 0.35 * run * k) + (go ? L.vx : 0); L.tz = h.z + (go ? L.vz : 0); } va.set(L.tx, 0, L.tz); world(vb, va); L.fy = ground(s.floor, L, vb.x, vb.z);   // (when he brakes, the foot in the air comes down ahead of him, where it wanted to go)
        const tx = L.tx, tz = L.tz, m0 = -Tsw * k, m1 = -Tsw * 0.75 * k, g2 = g * g, g3 = g2 * g, a0 = 2 * g3 - 3 * g2 + 1, b0 = g3 - 2 * g2 + g, a1 = 3 * g2 - 2 * g3, b1 = g3 - g2;
        x = a0 * L.from.x + b0 * m0 * vx + a1 * tx + b1 * m1 * vx; z = a0 * L.from.z + b0 * m0 * vz + a1 * tz + b1 * m1 * vz; const hi = Math.max(0, (go ? mix(0.13, 0.4, run) * A.L * A.lift0 : 0.07) - Math.max(0, L.from.y - SOLE - 0.03)), up = Math.sin(Math.PI * Math.pow(g, 0.85)); y = mix(L.from.y, SOLE + (L.fy || 0), a1) + hi * up;
        // (an edge on the way: he lifts the foot over it, also when it comes down on the other side)
        if (s.floor) { const over = (k1) => { va.set(x + (tx - x) * k1, 0, z + (tz - z) * k1); world(vb, va); const q = s.floor(vb.x, S.y, vb.z) - S.y; return q > 0.02 && q < 0.4 ? q : 0; }, e = Math.max(over(0), 0.8 * over(Math.min(1, 0.12 / (Math.hypot(tx - x, tz - z) || 1)))); if (e > 0) y = Math.max(y, e + SOLE + 0.012); }
        const fw = vz >= -0.3 ? 1 : -0.6; p = go ? mix(L.fromP, -10 * fw, sm(g / 0.95)) + mix(18, 46, run) * fw * Math.sin(Math.PI * Math.min(1, g * 1.5)) * (g < 0.67 ? 1 : 0) : mix(L.fromP, 0, sm(g * 1.4)) + 16 * up; a = mix(L.fromY, ha + (go && Math.abs(vx) < Math.abs(vz) ? Math.atan2(vx, Math.abs(vz)) * 0.5 : 0), sm(g)); if (!go && L.g >= 1) { L.w = null; L.tip.set(x, y, z); L.pit = p; L.ang = a; L.err.set(0, 0, 0); L.eP = L.eA = 0; plant(L, s.floor); L.err.set(0, 0, 0); y = L.y - S.y + SOLE; p = 0; }
      }
      L.err.multiplyScalar(fade); L.eP *= fade; L.eA *= fade; va.set(x + L.err.x, Math.max(y + L.err.y, y > 0 ? SOLE * 0.9 : -9), z + L.err.z);
      if (!L.on && L.has) { const d = va.distanceTo(L.tip), m = 7.5 * dt; if (d > m) { va.lerp(L.tip, 1 - m / d); L.err.set(va.x - x, va.y - y, va.z - z); } }   // (a foot in the air has a speed limit too: a new floor or a new way is not reached in one picture)
      L.tip.copy(va); L.has = true; L.pit = p + L.eP; L.ang = a + L.eA;
    });
    // he stands badly (he was pushed, or he turned): one small step after the other
    if (!go && LEG[0].on && LEG[1].on) { let b = -1, bd = 1; LEG.forEach((L, i) => { const h = HOME[i], d = Math.hypot(L.tip.x - h.x * (1 + A.wide), L.tip.z - h.z) / (A.still < 0.35 ? 0.17 : 0.075) + Math.abs(wrap(L.ang - L.s * 7 * D)) / (A.still < 0.3 ? 0.95 : 0.5); if (d > bd) { bd = d; b = i; } }); if (b >= 0) lift(LEG[b], 0.17); }
  }
  A.lift0 = 1;
  // in the air (or sitting, hanging): where the numbers p, q say
  function free(dt, s, k = 13) { const fade = Math.exp(-k * dt); if (s.legs) A.gw = Math.max(0, A.gw - dt / 0.13); LEG.forEach((L, i) => { const c = L.i, h = L.a.w, x = h.x + L.s * O[c] * LL, y = s.flat ? SOLE : h.y + O[c + 1] * LL + L.toe.y, z = h.z + O[c + 2] * LL + L.toe.z, p = s.flat ? 0 : O[c + 3]; if (L.on || L.g > 0 || L.fresh) { keep(L, x, y, z, p, L.s * 5 * D); L.on = false; L.g = 0; L.fresh = false; } L.err.multiplyScalar(fade); L.eP *= fade; L.eA *= fade; L.pit = p + L.eP; L.tip.set(x + L.err.x, y + L.err.y, z + L.err.z); if (s.bed != null) { const m = s.bed + SOLE * 0.95 + Math.sin(Math.max(0, -L.pit) * D) * 0.2 * size / 1.55; if (L.tip.y < m) { L.err.y += m - L.tip.y; L.tip.y = m; } if (S.q && s.floor) { world(vh, L.tip); const g = s.floor(vh.x, S.y + 0.2, vh.z) + SOLE - S.y - vh.y; if (g > 0 && g < 0.5) { L.err.y += g; L.tip.y += g; } } } L.ang = L.s * 5 * D + L.eA; }); }
  // back on the ground: both feet stand where they are
  A.land = (s) => { S = s; for (const L of LEG) { here(L); L.w = null; const x = L.tip.x, z = L.tip.z; L.tip.x = cl(x, -0.5, 0.5); L.tip.z = cl(z, -0.45, 0.45); plant(L, s.floor); L.err.set(0, L.tip.y - (L.y - S.y + SOLE), 0); L.g = 0; } A.was = false; };
  A.place = (s) => { S = s; LEG.forEach((L, i) => { L.w = L.pp = null; L.tip.copy(HOME[i]).setY(SOLE); L.pit = 0; L.ang = L.s * 7 * D; plant(L, s.floor); L.err.set(0, 0, 0); L.eP = L.eA = 0; }); A.was = false; A.gw = 0; };

  A.step = (dt, s) => {
    S = s; if (first) { X.set(T); VV.fill(0); A.place(s); A.off = 0; first = false; }
    // the springs
    { const n = dt > 0.02 ? 2 : 1, h = dt / n, k = A.stiff; for (let i = 0; i < N; i++) { const w = Math.min(W0[i] * k, 1.1 / h), z = Z0[i]; let x = X[i], v = VV[i]; const t = T[i]; for (let j = 0; j < n; j++) { v += (w * w * (t - x) - 2 * z * w * v) * h; x += v * h; } X[i] = x; VV[i] = v; O[i] = x + ADD[i]; } }
    const sit = s.legs === 'free', fly = !s.ground || sit; A.mode = fly ? 'air' : 'ground';
    // ----- hips, back, head
    turned(DH, O[0 + 3], O[4], O[5]); turned(DC, O[6], O[7], O[8]); turned(DN, O[9], O[10], O[11]); hips.q.copy(DH).multiply(hips.k); hips.w.set(O[0] * LL, H0 + O[1] * LL, O[2] * LL); for (let i = 0; i < spine.length; i++) { const r = spine[i]; DK.slerpQuaternions(DH, DC, (i + 1) / spine.length); r.q.copy(DK).multiply(r.k); fk(r); } fk(neck); neck.q.slerpQuaternions(DC, DN, 0.45).multiply(neck.k); fk(head); head.q.copy(DN).multiply(head.k); for (const L of LEG) fk(L.a);
    // ----- feet and legs
    if (fly) free(dt, s, sit ? s.bed != null ? 16 : 9 : 15); else { if (A.legsFree) A.land(s); feet(dt, s); } A.legsFree = fly;
    // (a leg cannot be longer than it is: first the heel comes up, then the hips come down)
    { A.heel = cl(A.was && !fly ? 64 : 24, (A.heel ?? 24) - 260 * dt, (A.heel ?? 24) + 900 * dt); let sink = 0; for (const L of LEG) { let o = short(L); if (o <= 0) continue; if (!fly && (L.tip.x - L.toe.x - L.a.w.x) * s.vx + (L.tip.z - L.toe.z - L.a.w.z) * s.vz > 0) { if (L.on) sink = Math.max(sink, o); else L.tip.addScaledVector(vc.normalize(), -o); continue; } const p0 = L.pit, top = fly ? p0 : Math.max(p0, A.heel);   /* (standing, with his feet far apart: the heel comes up only a little, then the hips come down) */ L.pit = top; o = short(L); if (o > 0) { if (L.on) sink = Math.max(sink, o); continue; } let lo = p0, hi = top; for (let i = 0; i < 7; i++) { const m = (lo + hi) / 2; L.pit = m; if (short(L) > 0) lo = m; else hi = m; } L.pit = hi; } A.sink = Math.max(Math.min(sink, 0.12), (A.sink || 0) - dt * 0.6); if (A.sink > 0) for (const r of ALL) r.w.y -= A.sink; }
    for (const L of LEG) { const m = 1500 * dt, n = 24 * dt; if (L.pp != null) { L.pit = cl(L.pit, L.pp - m, L.pp + m); L.ang = L.pa + cl(wrap(L.ang - L.pa), -n, n); } L.pp = L.pit; L.pa = L.ang; ankle(L); const d = vc.copy(vh).sub(L.a.w), w = L.ang * 0.6 + O[5] * D * 0.4 + L.s * 0.12; pol.set(Math.sin(w), 0.02, Math.cos(w)); if (fly && d.z > L.L * 0.6) pol.y = 1; two(d, L.l1, L.l2); n2.copy(n1); basis(L.a.q, u1, n2).multiply(L.ka); basis(L.k.q, u2, n2).multiply(L.kk); L.f.q.copy(qh).multiply(L.f.k); if (L.t) { qa.setFromAxisAngle(AY, L.ang); qb.setFromAxisAngle(AX, fly ? 0.4 * L.pit * D : Math.min(0, L.pit) * D); L.t.q.copy(qa).multiply(qb).multiply(L.t.k); } }
    for (const L of LEG) { world(vh, L.tip); const w = L.w || (L.w = [0, 0, 0]); w[0] = vh.x; w[1] = S.y + (S.q ? vh.y : L.tip.y); w[2] = vh.z; }
    // ----- arms
    ARM.forEach((a, j) => {
      const i = a.i, s1 = a.s; qa.setFromAxisAngle(AZ, s1 * O[12 + j] * D); a.sh.q.copy(DC).multiply(qa).multiply(a.sh.k); fk(a.sh); fk(a.a); vf.set(s1 * O[i], O[i + 1], O[i + 2]).multiplyScalar(a.L).applyQuaternion(DC); pol.set(s1 * O[i + 3], O[i + 4], O[i + 5]).applyQuaternion(DC); let t = O[i + 6], f = O[i + 7]; a.cw += cl((a.on ? a.want : 0) - a.cw, -dt / 0.16, dt / 0.1); const c = sm(a.cw);
      if (c > 0.001) { if (a.on) { toRoot(vg, a.con); if (a.cs) a.cp.lerp(vg, a.hard ? 1 : 1 - Math.exp(-(a.cp.distanceTo(vg) > 0.14 ? 16 : 45) * dt)); else a.cp = (a.cp || V()).copy(vg); a.cs = 1; } vg.copy(a.cp).sub(a.a.w); const l = mix(vf.length(), vg.length(), c); vf.lerp(vg, c); if (vf.lengthSq() > 1e-6) vf.setLength(l); { const k = a.fresh ? 1 : 1 - Math.exp(-20 * dt); a.tt = (a.tt || 0) + (a.ct - (a.tt || 0)) * k; a.ff = (a.ff || 0) + (a.cf - (a.ff || 0)) * k; a.fresh = false; } t = mix(t, a.tt, c); f = mix(f, a.ff, c); a.miss = Math.max(0, vg.length() - a.L); } else { a.cs = 0; a.miss = 0; a.fresh = true; }
      if (vf.lengthSq() < 0.09 * a.L * a.L) vf.setLength(0.3 * a.L); swing(a, dt); two(vf, a.l1, a.l2, a, 13 * dt); basis(a.a.q, u1, n1).multiply(a.ka); basis(qh, u2, n1); t = (t + TW0) * -s1 * Math.PI / 2; qa.setFromAxisAngle(u2, t * 0.45); a.f.q.copy(qa).multiply(qh).multiply(a.kf); qa.setFromAxisAngle(u2, t); if (a.m) a.m.q.copy(qh).multiply(a.km); vg.copy(n1).applyQuaternion(qa); a.h.q.copy(qa).multiply(qh).multiply(a.kh); if (f) { const pn = vg.crossVectors(palmOf(j, a), u2).normalize(); qb.setFromAxisAngle(pn, f * D); a.h.q.premultiply(qb); }
    });
    // ----- on the bones (with a clip under it: win, sad)
    const k = sm(A.clip); for (const r of ALL) { if (r.p) qd.copy(r.p.q).invert().multiply(r.q); else qd.copy(baseI).multiply(r.q); if (k > 0.001) { qa.copy(qd); if (k >= 0.999) continue; r.b.quaternion.slerp(qa, 1 - k); } else r.b.quaternion.copy(qd); if (r === hips) { vc.copy(hips.w).sub(baseP).applyQuaternion(qa.copy(baseI)).divideScalar(hips.sc); if (k > 0.001) r.b.position.lerp(vc, 1 - k); else r.b.position.copy(vc); } }
    if (k < 0.5) FING.forEach((g, j) => { const c = Math.round(cl(O[14 + j]) * 50) / 50, e = Math.round(cl(O[16 + j]) * 20) / 20, f = g.L[0]; if (!f || (g.c === c && g.d === e && f.b.quaternion.equals(f.q))) return; g.c = c; g.d = e; for (const x of g.L) { const m = (x.idx ? c * (1 - e) : c) * x.k * (fox ? 78 : 62) * D; x.b.quaternion.copy(x.rest).multiply(qa.setFromAxisAngle(x.ax, m)); x.q.copy(x.b.quaternion); } });
    A.pins[0] = ARM[0].cw * (1 - k); A.pins[1] = ARM[1].cw * (1 - k);
  };
  // the hand goes round the shoulder, never through it, and never in no time: its way in one picture has a limit (seen from the chest)
  function swing(a, dt) { va.copy(vf).applyQuaternion(qa.copy(DC).invert()); if (a.v) { const l1 = a.l1, l2 = a.l2, el = (l) => Math.acos(cl((l1 * l1 + l2 * l2 - l * l) / (2 * l1 * l2), -1, 1)), e0 = el(a.v.length()), e = e0 + cl(el(va.length()) - e0, -15 * dt, 15 * dt), l = Math.max(0.05, Math.sqrt(Math.max(0, l1 * l1 + l2 * l2 - 2 * l1 * l2 * Math.cos(e)))), g = a.v.angleTo(va), m = 16 * dt; if (g > m) { vb.crossVectors(a.v, va); if (vb.lengthSq() < 1e-8) vb.set(1, 0, 0); va.copy(a.v).applyAxisAngle(vb.normalize(), m); } va.setLength(l); a.v.copy(va); } else a.v = va.clone(); vf.copy(va).applyQuaternion(DC); }
  const short = (L) => { ankle(L); return vc.copy(vh).sub(L.a.w).length() - L.L * 0.995; };
  // the ankle over the place the foot rolls on -> vh; the turn of the foot -> qh
  function ankle(L) { qa.setFromAxisAngle(AY, L.ang); qb.setFromAxisAngle(AX, L.pit * D); qh.copy(qa).multiply(qb); vh.copy(L.toe).applyQuaternion(qh).negate().add(L.tip); return vh; }
  const palm0 = V(), palmOf = (j, a) => palm0.set(fox ? (j ? 1 : -1) : 0, 0, fox ? 0 : 1).applyQuaternion(qc.copy(a.h.k).invert()).applyQuaternion(a.h.q);
  // where the middle of his hand is now, in the world (after F.update)
  A.palm = (j, o) => { const a = ARM[j]; a.h.b.getWorldPosition(o); a.f.b.getWorldPosition(vd); const l = o.distanceTo(vd) || 1; return o.addScaledVector(vd.sub(o).negate(), 0.07 / l); };
  root.position.copy(at0); root.rotation.copy(rot0); root.updateMatrixWorld(true); return A;
}
