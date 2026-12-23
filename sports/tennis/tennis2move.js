// TENNIS 2 · how the players move (Blender E, 23 Dec 2026). The moves themselves are the Blender lanes' clips; this file puts them together the way a body does it:
// - legs and arms are two layers: he can swing the racket back while he still runs, and his chest stays where the stroke wants it
// - the steps are counted by the way he really makes (metres, not seconds), and a foot on the ground stays on its place (two-bone IK); when he stands badly he makes a small step
// - he leans into the start and against the stop
// - from one move to the next the old one runs out softly on top of the new one (its place AND its speed), and the new one is never late: at the hit the strings are where the clip has them
//   const M = makeMover(body, root);   M.go(vx, vz, ax, az)  (his own frame: +x = his left, +z = forward, metres)   M.pose({ base, bt, act, t, legs, free }, dt)
//   body = { bones: the joints, the hips first, then those that also change their place; places: how many of them do; more: other numbers (fingers); read(name, t, o), put(o, name, t);
//            spine: [rows], neck, head, legs: [[up, low, foot, tip], ...] (tip = the row of the toes, or a point of the ball of the foot in the foot's own frame), sole: height of the tip when he stands on it;
//            quick: true = after pose() only the places of the legs in the world are up to date (whoever asks for it brings all of them up to date himself, once a picture),
//            run, sideL, sideR: { name, v: metres a second the clip is made for, T: its seconds } }
//   course(p, dt, left, pace)        = the run itself: from p.x p.z to p.tx p.tz with p.vx p.vz; left = seconds until the strings have to be there, or null: then in his own time, pace metres a second
//   timeLeft(B)                      = seconds until the ball is at the end of its flight, with the change of its speed that is under way
import * as THREE from '/penalty/lib/three.module.min.js';

const PI = Math.PI, cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, Qn = () => new THREE.Quaternion(), Vn = () => new THREE.Vector3(), I = Qn();
const HOP = [0.10, 0.30];

// ---------- where he runs: he knows when he has to be there, starts, runs and brakes so that he is (the speed goes up and down like a bell). Nothing jumps: not the place, not the speed
export function course(p, dt, left = null, pace = 3.4) {
  if (dt <= 0) return; const dx = p.tx - p.x, dz = p.tz - p.z, D = Math.hypot(dx, dz), v = Math.hypot(p.vx, p.vz); if (D < 0.012 && v < 0.12) { p.x = p.tx; p.z = p.tz; p.vx = p.vz = p.ax = p.az = 0; p.time = 0; return; }
  if (p.time == null || p.goX !== p.tx || p.goZ !== p.tz) { p.goX = p.tx; p.goZ = p.tz; p.time = 0.4 + D / pace; } p.time -= dt; const T = Math.max(0.14, left != null ? Math.max(left, 0.62 * D / 6) : p.time), most = left != null ? 60 : 30;
  let ax = 6 * dx / (T * T) - 4 * p.vx / T, az = 6 * dz / (T * T) - 4 * p.vz / T; const a = Math.hypot(ax, az); if (a > most) { ax *= most / a; az *= most / a; } const k = Math.min(1, 14 * dt); p.ax = (p.ax || 0) + (ax - (p.ax || 0)) * k; p.az = (p.az || 0) + (az - (p.az || 0)) * k; p.vx += ax * dt; p.vz += az * dt; p.x += p.vx * dt; p.z += p.vz * dt;   // (p.ax, p.az: softened, only for his lean)
}

// the ball flies in slow motion while he reads and speeds up when the answer is there (tennis2.js: scale goes to 1.3, nine times a second): how long will it really take?
export function timeLeft(B, to = 1.3, k = 9) {
  const A = B.arcs[B.i]; if (!A) return 0; let R = A.d * (1 - B.u); for (let j = B.i + 1; j < B.arcs.length; j++) R += B.arcs[j].d; let t = R / to; for (let i = 0; i < 4; i++) t = (R + (to - B.scale) / k * (1 - Math.exp(-k * t))) / to; return Math.max(0, t);
}

// two bones to a place in the world: the last joint c goes to `to` and keeps its turn. The knee (or elbow) stays on the side where the pose has it; is the limb nearly straight, `pole` says which side, so it never turns over
const _a = Vn(), _b = Vn(), _c = Vn(), _u = Vn(), _t = Vn(), _k = Vn(), _n = Vn(), _d = Vn(), _e = Vn(), _q0 = Qn(), _q1 = Qn(), _q2 = Qn(), _q3 = Qn();
const _p9 = Vn(), _s9 = Vn(), turnOf = (o, q) => { o.matrixWorld.decompose(_p9, q, _s9); return q; };
export function twoBones(a, b, c, to, pole, fresh = false) {   // (fresh: the matrices of the whole leg are of this picture; then it costs a third)
  const wq = fresh ? turnOf : (o, q) => o.getWorldQuaternion(q);
  _a.setFromMatrixPosition(a.matrixWorld); _b.setFromMatrixPosition(b.matrixWorld); _c.setFromMatrixPosition(c.matrixWorld); wq(c, _q3); const l1 = _a.distanceTo(_b), l2 = _b.distanceTo(_c); _u.subVectors(_c, _a).normalize(); _t.subVectors(to, _a); const L = cl(_t.length(), Math.abs(l1 - l2) * 1.01 + 1e-4, (l1 + l2) * 0.9985); _t.normalize();
  _k.subVectors(_b, _a); _k.addScaledVector(_u, -_k.dot(_u)); _n.copy(pole).addScaledVector(_u, -pole.dot(_u)); _k.addScaledVector(_n, Math.max(0, 0.1 * l1 - 0.5 * _k.length())).applyQuaternion(_q0.setFromUnitVectors(_u, _t)); _k.addScaledVector(_t, -_k.dot(_t)).normalize();
  const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)); _d.copy(_t).multiplyScalar(x).addScaledVector(_k, h); _e.copy(_t).multiplyScalar(L).sub(_d).normalize(); _d.normalize();   // (the new directions of the two bones)
  const go = (o, from, dir) => { wq(o, _q1); _q2.setFromUnitVectors(from.normalize(), dir).multiply(_q1); o.quaternion.copy(wq(o.parent, _q1).invert().multiply(_q2)); o.updateWorldMatrix(false, true); };
  go(a, _n.subVectors(_b, _a), _d); _b.setFromMatrixPosition(b.matrixWorld); _c.setFromMatrixPosition(c.matrixWorld); go(b, _n.subVectors(_c, _b), _e); c.quaternion.copy(wq(c.parent, _q1).invert().multiply(_q3)); c.updateWorldMatrix(false, true);
}

export function makeMover(B, root) {
  const n = B.bones.length, S = B.spine, H = 0, new_ = () => ({ q: new Float32Array(n * 4), p: new Float32Array(B.places * 3), x: new Float32Array(B.more || 0) }), A = new_(), L = new_(), L2 = new_(), O = new_(), legs = new Set(B.legs.flat());
  const base = B.bones[H].parent, up0 = Vn(), left0 = Vn(), q = Array.from({ length: 12 }, Qn), v = Array.from({ length: 12 }, Vn);   // (the bones hang in a frame of their own: which way is up, and to his left, there?)
  root.updateMatrixWorld(true); { const r = root.getWorldQuaternion(Qn()).invert().multiply(base.getWorldQuaternion(Qn())).invert(); up0.set(0, 1, 0).applyQuaternion(r); left0.set(1, 0, 0).applyQuaternion(r); }
  const ORG = base.worldToLocal(root.getWorldPosition(Vn())).toArray();   // (the ground under him, in the frame of the bones)
  const fwd0 = Vn().crossVectors(left0, up0), size = base.getWorldScale(Vn()).x / root.getWorldScale(Vn()).x;
  const get = (o, i, t) => t.fromArray(o.q, 4 * i), put = (o, i, t) => t.toArray(o.q, 4 * i), turn = (ax, a, t) => t.setFromAxisAngle(ax, a);
  const st = { vx: 0, vz: 0, ax: 0, az: 0, ph: 0.02, w: 0, hd: 0, gait: 'sideL', lean: new THREE.Vector2(), act: '', base: '', hop: -1, at: null };

  // ---------- the old move runs out on top of the new one: every joint keeps its place and its speed and comes home like a door with a good closer
  const X = new Float32Array(n * 3), W = new Float32Array(n * 3), XP = new Float32Array(B.places * 3), WP = new Float32Array(B.places * 3), last = new_(), last2 = new_(); let y = 22, seen = 0, dt1 = 1 / 60, runs = false;
  const log = (a, o, k) => { if (a.w < 0) a.set(-a.x, -a.y, -a.z, -a.w); const s = Math.hypot(a.x, a.y, a.z), f = s > 1e-7 ? 2 * Math.atan2(s, a.w) / s : 2; o[k] = a.x * f; o[k + 1] = a.y * f; o[k + 2] = a.z * f; }, exp = (o, k, t) => { const a = Math.hypot(o[k], o[k + 1], o[k + 2]); if (a < 1e-7) return t.identity(); const s = Math.sin(a / 2) / a; return t.set(o[k] * s, o[k + 1] * s, o[k + 2] * s, Math.cos(a / 2)); }, tmp3 = new Float32Array(3);
  function cut(o, seconds, flow = 0.6) {
    y = 5.2 / cl(seconds, 0.09, 0.5); if (seen < 2) return; runs = true;   // (after so many seconds a fortieth of it is left)
    for (let i = 0; i < n; i++) { get(last, i, q[0]); get(o, i, q[1]).invert(); q[2].multiplyQuaternions(q[0], q[1]); log(q[2], X, 3 * i); get(last2, i, q[1]).invert(); q[2].multiplyQuaternions(q[0], q[1]); log(q[2], tmp3, 0); let a = 0; for (let k = 0; k < 3; k++) { W[3 * i + k] = tmp3[k] / dt1 * flow; a += W[3 * i + k] ** 2; } a = Math.sqrt(a); if (a > 9) for (let k = 0; k < 3; k++) W[3 * i + k] *= 9 / a; }
    for (let k = 0; k < XP.length; k++) { XP[k] = last.p[k] - o.p[k]; WP[k] = cl((last.p[k] - last2.p[k]) / dt1 * flow, -2.5 / size, 2.5 / size); }
  }
  function run_out(o, dt) { if (!runs) return; let most = 0; const e = Math.exp(-y * dt), g = (x, w, i) => { const j = w[i] + y * x[i]; x[i] = (x[i] + j * dt) * e; w[i] = (w[i] - j * y * dt) * e; const a = Math.abs(x[i]) + 0.04 * Math.abs(w[i]); if (a > most) most = a; }; for (let i = 0; i < n * 3; i++) g(X, W, i); for (let i = 0; i < XP.length; i++) { g(XP, WP, i); o.p[i] += XP[i]; } for (let i = 0; i < n; i++) put(o, i, exp(X, 3 * i, q[0]).multiply(get(o, i, q[1])).normalize()); if (most < 2e-4) { runs = false; for (const a of [X, W, XP, WP]) a.fill(0); } }   // (a hundredth of a degree is left: he has arrived)

  // ---------- the two layers. For the spine: the turns as the chest has them (not each bone's own), so that a turned pelvis does not carry the stroke away
  const chain = (o, to, r) => { const c = [H, ...S]; r.copy(get(o, H, q[9])); for (let k = 1; k < c.length && c[k - 1] !== to; k++) r.multiply(get(o, c[k], q[9])); return r; };
  const headOf = (o, r) => chain(o, S[S.length - 1], r).multiply(get(o, B.neck, q[9])).multiply(get(o, B.head, q[9]));
  function mix(act, arms) {   // A = the move (or what he does when he waits), L = the steps -> O
    const w = st.w, wu = act ? 0 : w * (1 - arms); O.q.set(A.q); O.p.set(A.p); O.x.set(A.x); if (w < 1e-3) return; const hd = st.hd, top = S[S.length - 1];
    const cA = chain(A, top, q[3]), hA = headOf(A, q[4]), run = st.gait === 'run', cL = chain(L, top, q[5]), hL = headOf(L, q[6]); cL.premultiply(turn(up0, hd * (run ? 0.42 : 0.25), q[7])); hL.premultiply(turn(up0, hd * (run ? 0.12 : 0.05), q[7]));
    const c1 = cA.slerp(cL, wu), h1 = hA.slerp(hL, wu); turn(up0, hd, q[7]);
    get(L, H, q[8]).premultiply(q[7]); get(A, H, q[10]); q[10].slerp(q[8], w); put(O, H, q[10]);
    for (let k = 0; k < 3; k++) v[0].setComponent(k, L.p[k] - ORG[k]); v[0].applyQuaternion(q[7]); for (let k = 0; k < 3; k++) O.p[k] = A.p[k] * (1 - w) + (v[0].getComponent(k) + ORG[k]) * w;
    for (let i = 0; i < n; i++) if (i !== H && (legs.has(i) ? w : wu) > 0) { get(O, i, q[0]).slerp(get(L, i, q[1]), legs.has(i) ? w : wu); put(O, i, q[0]); }
    for (let i = 1; i < B.places; i++) for (let k = 0; k < 3; k++) O.p[3 * i + k] = A.p[3 * i + k] * (1 - (legs.has(i) ? w : wu)) + L.p[3 * i + k] * (legs.has(i) ? w : wu);
    const now = chain(O, top, q[0]), fix = q[11].copy(c1).multiply(now.invert());   // the spine: what is missing up to the chest is shared by its bones
    if (fix.w < 0) fix.set(-fix.x, -fix.y, -fix.z, -fix.w); const par = q[8].copy(get(O, H, q[9])), want = q[7]; let old = q[2].copy(par); S.forEach((b, k) => { old.multiply(get(O, b, q[9])); want.copy(I).slerp(fix, (k + 1) / S.length).multiply(old); put(O, b, q[0].copy(par).invert().multiply(want)); par.copy(want); });
    const nk = get(O, B.neck, q[0]), hh = q[1].copy(par).multiply(nk).multiply(get(O, B.head, q[9])), d = q[2].copy(h1).multiply(hh.invert()); if (d.w < 0) d.set(-d.x, -d.y, -d.z, -d.w); const nw = q[10].copy(I).slerp(d, 0.45).multiply(q[5].copy(par).multiply(nk)); put(O, B.neck, q[6].copy(par).invert().multiply(nw)); put(O, B.head, q[6].copy(nw).invert().multiply(h1));
  }

  // the lean: the whole figure turns round the place where he stands
  function tilt(o, dt, k) {
    const g = cl(1 - Math.exp(-11 * dt), 0, 1), m = 0.0125; st.lean.x += (cl(st.ax * m, -0.3, 0.3) - st.lean.x) * g; st.lean.y += (cl(st.az * m, -0.3, 0.3) - st.lean.y) * g; const a = st.lean.length(); if (a * k < 1e-3) return; v[1].copy(left0).multiplyScalar(st.lean.x / a).addScaledVector(fwd0, st.lean.y / a); v[2].crossVectors(up0, v[1]); turn(v[2], a * k, q[0]);
    for (let i = 0; i < 3; i++) v[0].setComponent(i, o.p[i] - ORG[i]); v[0].applyQuaternion(q[0]); for (let i = 0; i < 3; i++) o.p[i] = v[0].getComponent(i) + ORG[i]; put(o, H, q[1].copy(q[0]).multiply(get(o, H, q[2])));
  }

  // ---------- the feet
  const F = B.legs.map((l) => ({ l, on: false, x: 0, z: 0, ox: 0, oz: 0, step: 1, sx: 0, sz: 0, tip: l[3] })), LOW = B.sole, w2 = Vn(), g2 = Qn(), CH = [B.bones[H]]; for (const l of B.legs) for (const i of l) { if (i.isVector3) continue; const way = []; for (let b = B.bones[i]; b && !CH.includes(b); b = b.parent) way.unshift(b); CH.push(...way); }   // (from the hips down to the toes)
  const at = (f, o) => (f.tip.isVector3 ? (B.quick ? o.copy(f.tip).applyMatrix4(B.bones[f.l[2]].matrixWorld) : B.bones[f.l[2]].localToWorld(o.copy(f.tip))) : o.setFromMatrixPosition(B.bones[f.l[3]].matrixWorld));
  function reach(f, dx, dy, dz) { const c = w2.setFromMatrixPosition(B.bones[f.l[2]].matrixWorld), t = B.bones[f.l[2]]; at(f, v[4]).sub(c).setY(0); if (v[4].lengthSq() < 1e-8) v[4].set(0, 0, 1).applyQuaternion(root.getWorldQuaternion(g2)); t && twoBones(B.bones[f.l[0]], B.bones[f.l[1]], t, v[3].copy(c).add(v[5].set(dx, dy, dz)), v[4].normalize(), !!B.quick); }
  function feet(dt, o) {
    const sp = Math.hypot(st.vx, st.vz), calm = sp < 0.35 && !o.act; if (B.quick) { base.updateWorldMatrix(true, false); for (const b of CH) { b.updateMatrix(); b.matrixWorld.multiplyMatrices(b.parent.matrixWorld, b.matrix); } } else root.updateMatrixWorld(true);
    F.forEach((f, i) => {
      const p = at(f, v[11]), low = p.y - LOW - root.position.y, on = low < (f.on ? 0.030 : 0.018) && !o.free; let lift = 0;
      if (on && !f.on) { f.x = p.x + f.ox; f.z = p.z + f.oz; f.step = 1; } f.on = on;
      if (on) {   // he stands on it: it stays there. Too far away (he slips a little) or badly placed while he waits (a small step)
        f.ox = f.x - p.x; f.oz = f.z - p.z; const d = Math.hypot(f.ox, f.oz), most = 0.24; if (f.step >= 1 && calm && d > 0.045 && F[1 - i].step >= 1) { f.step = 0; f.sx = f.ox; f.sz = f.oz; }
        if (f.step < 1) { f.step = Math.min(1, f.step + dt / 0.17); const u = 1 - sm(f.step); f.ox = f.sx * u; f.oz = f.sz * u; f.x = p.x + f.ox; f.z = p.z + f.oz; lift = 0.055 * Math.sin(PI * f.step) * cl(Math.hypot(f.sx, f.sz) / 0.12, 0.4, 1); }
        else if (d > most) { f.ox *= most / d; f.oz *= most / d; f.x = p.x + f.ox; f.z = p.z + f.oz; }
      } else { const e = Math.exp(-13 * dt); f.ox *= e; f.oz *= e; f.step = 1; }
      const c = Math.hypot(f.ox, f.oz); if (c > 0.0015 || lift > 0.001 || low < -0.002) reach(f, f.ox, lift + Math.max(0, -low), f.oz);
    });
  }

  const M = { st, feet: F, get split() { return st.hop >= 0; },
    // the small hop on both feet when the other one hits: he lands HOP[1] = 0.30 s after the call, wide and low, and can go to either side
    hop() { if (st.hop < 0) st.hop = 0; },
    cut: () => { seen = 0; runs = false; for (const a of [X, W, XP, WP]) a.fill(0); for (const f of F) { f.on = false; f.ox = f.oz = 0; f.step = 1; } st.w = 0; },
    // his place was set to another one on purpose (v, metres in the world) while his body stays where it is
    moved(v) { base.updateWorldMatrix(true, false); const a = base.worldToLocal(root.getWorldPosition(_a)), b = base.worldToLocal(root.getWorldPosition(_b).add(v)).sub(a); for (const l of [last, last2]) for (let k = 0; k < 3; k++) l.p[k] -= b.getComponent(k); },
    go(vx, vz, ax = 0, az = 0) { st.vx = vx; st.vz = vz; st.ax = ax; st.az = az; },
    // o = { base, bt: what he does when nothing happens and its second; act, t: the move that is playing and its second; soft: seconds of the change into it; stand: this move brings its own legs also while he moves (a jump); free: feet are not held; flow: how much of the old speed runs on (0 = the new move goes on from the old one by itself) }
    pose(o, dt) {
      dt = Math.max(0, dt) || 0;   // (the first picture after a stop can lie before the clock: time never runs backwards here)
      const name = o.act || o.base, sp = Math.hypot(st.vx, st.vz); let change = null; B.read(name, o.act ? o.t : o.bt, A);
      // the steps: which ones, how much of them, how far
      const want = o.stand ? 0 : cl(sp / 1.25, 0, 1); st.w += cl(want - st.w, -dt / 0.13, dt / 0.10); if (st.w < 1e-3 && want === 0) st.w = 0;
      const dir = Math.atan2(st.vx, st.vz), side = Math.abs(Math.abs(dir) - PI / 2), g0_ = st.gait; if (sp > 0.25) { const run = (st.gait === 'run' ? sp > 2.0 || side > 1.0 : sp > 3.4 || (side > 0.75 && sp > 1.6)) && Math.abs(dir) < 2.2; st.gait = run ? 'run' : st.vx > 0 ? 'sideL' : 'sideR'; }
      const G = B[st.gait], to = st.gait === 'run' ? cl(dir, -1.35, 1.35) : cl(st.vx > 0 ? dir - PI / 2 : dir + PI / 2, -0.95, 0.95); if (g0_ !== st.gait || st.w <= 0) { st.hd = to; if (g0_ !== st.gait && st.w > 0.05) change = 0.2; if (st.w <= 0) st.ph = G.ph || 0; } else st.hd += (to - st.hd) * (1 - Math.exp(-12 * dt));
      if (st.w > 0) { st.ph = (st.ph + dt * cl((sp / G.v) ** 0.7, 0.5, 1.7) / G.T) % 1; B.read(G.name, st.ph * G.T, L); }
      mix(!!o.act, o.arms || 0); tilt(O, dt, (o.stand ? 0.3 : 1) * (o.near ?? 1));
      if (st.hop >= 0) { st.hop += dt; const t = st.hop, h = t < HOP[0] ? -0.03 * sm(t / HOP[0]) : t < HOP[1] ? -0.03 + 0.10 * 4 * ((t - HOP[0]) / (HOP[1] - HOP[0])) * (1 - (t - HOP[0]) / (HOP[1] - HOP[0])) : -0.03 - 0.045 * Math.sin(PI * cl((t - HOP[1]) / 0.3, 0, 1)) + 0.03 * sm((t - HOP[1]) / 0.3); for (let k = 0; k < 3; k++) O.p[k] += up0.getComponent(k) * h / size * (1 - 0.6 * st.w); if (t > HOP[1] + 0.3) st.hop = -1; }
      if ((o.act || '') !== st.act) change = o.soft || (o.act ? 0.22 : 0.3); else if (!o.act && o.base !== st.base) change = o.soft || 0.3; st.act = o.act || ''; st.base = o.base; if (o.again) change = o.soft || 0.2;
      if (change) cut(O, change, o.flow); run_out(O, dt); if (dt > 0 || !seen) { last2.q.set(last.q); last2.p.set(last.p); last.q.set(O.q); last.p.set(O.p); seen = Math.min(3, seen + 1); if (dt > 0) dt1 = dt; }
      B.put(O, name, o.act ? o.t : o.bt); root.getWorldPosition(v[0]); if (st.at && st.at.distanceTo(v[0]) > 0.6) for (const f of F) { f.on = false; f.ox = f.oz = 0; f.step = 1; } st.at = (st.at || Vn()).copy(v[0]); feet(dt, o);
    } };
  return M;
}
