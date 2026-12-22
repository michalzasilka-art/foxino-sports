// HALFPIPE EXTREME, the action (22 Dec 2026, Michal: "comepletly redo HalfPipe", "make it extreme make it actionate"): the cameras, the slow motion of the
// jumps, the tricks, the landings, the slams, his line through the pipe. The game (hp3.js, Coder 4) says what happens, this file says how it feels.
// Michal's rules in it: he is always in the middle of the picture, seen from behind; the question comes once he is in the air; no 1440.
//   ACT = makeAct(E, { T, C, low })           ACT.reset()          ACT.off()  (menu, finish, podium: the picture stands level again)
//   ACT.camera({ st, P, q, others, snap }, rdt)   every frame of the ride; returns { s, yaw, back, behind, side } (where the lens is, for what is drawn)
//   E.slow = ACT.slow(st, left, u1)           while a question is up: left = real seconds he still has, u1 = the part of the flight where the time is over
//   ACT.on(name, A)                           takeoff · answer · land · slam · up · rail · off · bump · boost · boom
//   ACT.body(st, R, dt, rdt)                  after his root stands on the snow and before his clips run on: trick, landing, slam. ACT.owns = this file has his clip now
//   ACT.covers(p)                             would somebody at p hide him?          ACT.solids = [{ x, z, r, y0, y1 }]  trunks, rocks, masts: the lens goes to the side where none is in the way
//   ACT.view = { w, az, el, share, fov, x, y, roll, open } | null       a moment wants another view; a question's view always wins
//   ACT.pipe = makePipe(...)                  his line through the pipe, by the seconds he is in it
// One camera: every view is { yaw, el, dist, fov, x, y, roll } round him, the views are mixed, and the lens always looks so that he is exactly where the view
// wants him in the picture. So it moves on arcs, never cuts, and he can not leave the picture.
// (3) angles in degrees, metres, seconds; share = his height as a part of the picture's height (in the hero view: what he really takes up, crouched or stretched); az + = the lens stands on his right, el + = over him; x, y = -1 .. 1.
export const N = {
  tall: 1.3, mid: 0.62,                                    // his height on the board, and his middle over it
  slowV: 9, fastV: 22,                                     // from .. to: the speeds between which the lens opens
  ride: { pt: { fov0: 64, fov1: 78, share: 0.27, el: 9, y: -0.09 }, ls: { fov0: 54, fov1: 68, share: 0.3, el: 8, y: -0.13 } },
  ahead: 0.42, turn: 4.6, slope: 0.88, steep: 0.12, roll: 0.42, rollMax: 12,       // (looks 0.42 s ahead into the bend; lies along the slope; on a steep face he sits a little lower, so the depth ahead is seen; leans with him)
  // a question in the air: the lens lets him rise, swings round to his front and sinks from over him (the drop below) to his height; it never stands still
  hero: { pt: { fov: 58, share: [0.35, 0.42], az: [12, 34], el: [24, 2] }, ls: { fov: 48, share: [0.41, 0.47], az: [16, 44], el: [20, 1] }, tau: 2.3, drift: 4.6, in: 0.62, out: 0.75, from: 0.42 },
  rail: { az: [22, 44], el: [13, 5], share: 0.95 },
  pow: { stop: 0.06, back: 0.84, two: 0.66, up: 5, fov: 9 },          // the right answer: the time cracks to a stop, then everything explodes; the lens is thrown back and up so the whole trick is seen
  big: { share: 0.62, el: 17, az: -14, fov: 70 },          // the big air after its last answer: far back, he turns over the lights
  crash: { az: 26, el: 17, share: 0.27 },
  pipe: { back: 5.0, up: 1.15, side: 0.58, lift: 0.4, share: 0.21, fov: [40, 74], az: [58, -30], el: [-24, 21], tau: 0.95, drift: -3.2, from: 0.8, roll: 7 },   // (between the walls the lens stays low over the flat bottom and looks up at him; in the air it rises beside him until the pipe lies open below)
  low: 0.75, hard: 0.32,                                   // the lens keeps that far from the snow; over a sudden edge it may come down to the second for a blink, so it glides and never jumps
  land: { stop: 0.05, sink: 0.17, dip: 3.0 },
  slam: { air: 205, roll: 720, rolled: 0.98, hop: 1.38, ride: 1.72, end: 2.0 },     // (degrees he has tipped when he hits, degrees in all; seconds: rolled out, jumps up, rides, over)
  creep: 0.6, first: 0.16,                                 // (a question is over at the latest after 0.6 of the flight, so there is always air left for the trick; the first 0.16 run nearly at full speed: he shoots up before the time sinks)
};
const D = Math.PI / 180, TAU = Math.PI * 2, cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), mix = (a, b, t) => a + (b - a) * t, sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, ang = (a) => Math.atan2(Math.sin(a), Math.cos(a));

// how far a trick is turned (0 .. 1) when the part w of the flight after the answer is over: it bursts off, goes round evenly, and is done early enough that he
// sees his landing. clipAt = where the grab's clip (0 .. 1) stands then: down to the board in a flash, held, opened in time
export const turnAt = (w) => { const x = cl(w / 0.86, 0, 1); return 0.45 * (1 - Math.pow(1 - x, 1.6)) + 0.55 * sm(x); };
export const clipAt = (w) => (w < 0.16 ? 0.3 * sm(w / 0.16) : w < 0.7 ? 0.3 + 0.2 * (w - 0.16) / 0.54 : 0.5 + 0.5 * sm((w - 0.7) / 0.3));

// ====================================================================================================================================================
// HIS LINE THROUGH THE PIPE. Real physics, worked out once: he swings out, carves across the flat bottom, his speed carries him up the wall, over the lip and
// back onto the same wall; on the way down and over the flat he pumps for the next, higher one. Lips and landings stand where the course file has them
// (C.pipe.hits), the way between them follows from the speed; nothing is bent by hand, that's why it looks natural.
//   The calls are those of T.pipeLine (hp3track.js), so it can take its place: length, sOf(x), xOf(s), lips[], lands[] (as x), speed(x), at(x, o) -> o:
//   s, d, y, a (metres along the snow from the middle, + right), air (0 .. 1 in a flight, else -1), hit, head, pitch, roll ('YXZ')
//   and for the camera and his body: pos, quat, seg 'in' | 'up' | 'flat' | 'air' | 'down' | 'out', side (+ right), u, v, lean, over (metres over the lip)
//   x = metres along the line; in a flight it runs evenly with the time. x += speed(x) * dt and he moves as he would
export function makePipe(T, C, THREE) {
  const P = C.pipe, HT = P.hits, n0 = HT.length, G = 9.8, F = P.flat, R = P.R, Q = T.PA, LY = P.H, LD = T.PX, c = {}, dt = 1 / 240;
  const need = (h) => Math.sqrt(2 * G * (h + LY)), hh = HT.map((h) => need(h.H)), UA = HT.map((h) => (h.landS - h.lip) / Math.sqrt(8 * h.H / G));   // (the speed across he needs on the flat bottom to fly h metres over the lip; the speed down the pipe in each flight)
  const v0 = P.v0 ?? 17.5, v1 = P.v1 ?? 17.5, rows = []; let t = 0, x = 0;
  const row = (s, q, vs, vq, seg, hit, u, lean, over, sp) => { rows.push([t, s, q, vs, vq, seg, hit, u, lean, over, x, sp]); t += dt; x += sp * dt; };
  const up = (q, e, side) => { T.wall(q, c); return side * Math.sqrt(Math.max(1, e * e - 2 * G * c.h)); };
  // in: a swing away from the first wall, one long carve towards it, up to its lip. k stretches it so that the lip lies where it should
  const S1 = HT[0].side, U1 = UA[0], th1 = Math.atan2(hh[0], U1), V1 = Math.hypot(hh[0], U1), into = (k, put) => {
    const Ta = 0.85 * k, Tb = 1.0 * k, A = (P.swingDeg ?? 20) * D; let s = P.in, q = 0, V = v0, th = 0, e = 0;
    for (; e < Ta + Tb; e += dt) { const a = e < Ta ? -A * Math.sin(Math.PI * e / Ta) ** 2 : th1 * sm((e - Ta) / Tb), da = a - th; th = a; V += (V1 - V) * dt * 1.6; if (e > Ta) V = mix(V, V1, 0.02); const vs = V * Math.cos(th); let vq = S1 * V * Math.sin(th); T.wall(q, c); if (Math.abs(q) > F && e > Ta && Math.sign(q) === S1) vq = Math.sign(vq) * Math.min(Math.abs(vq), Math.sqrt(Math.max(1, hh[0] ** 2 - 2 * G * c.h * T.grow(s)))); if (put) row(s, q, vs, vq, 'in', 0, 0, Math.atan(V * da / dt / G) * 0.72 * S1, 0, Math.hypot(vs, vq)); q += vq * dt; s += vs * dt; if (S1 * q >= Q) break; }
    const u0 = V * Math.cos(th); let w = 0; while (S1 * q < Q) { const vq = up(q, hh[0], S1), vs = mix(u0, U1, sm(w / 0.5)); w += dt; if (put) row(s, q, vs, vq, 'up', 0, 0, 0, 0, Math.hypot(vs, vq)); q += vq * dt; s += vs * dt; }
    return s; };
  let a = 0.5, b = 2; for (let i = 0; i < 24; i++) { const k = (a + b) / 2; if (into(k, false) > HT[0].lip) b = k; else a = k; } into(a, true);
  const lips = [];
  HT.forEach((h, i) => {
    // over the lip: straight up and down again, a little towards the inside
    const v = Math.sqrt(2 * G * h.H), Tf = 2 * v / G, U = UA[i], sp = Math.hypot(U, v), t0 = t, x0 = x; for (let e = 0; e < Tf - dt / 2; e += dt) row(h.lip + U * e, h.side * Q, U, h.side * (v - G * e), 'air', i, e / Tf, 0, v * e - G * e * e / 2, sp);
    lips.push({ t0, t1: t, x0, x1: x, s: h.lip, land: h.landS, side: h.side, H: h.H, T: Tf });
    const nx = HT[i + 1]; let q = h.side * Q; const W = [];
    if (nx) {   // down, and he pumps until the flat bottom is over: faster than he came; then up the other wall. The time is what it is; how fast he goes down the pipe meanwhile is chosen so that the next lip lies in its place
      const e0 = hh[i], e1 = hh[i + 1]; while (h.side * q > -Q) { const m = sm(1 - Math.max(0, h.side * q) / Q), vq = up(q, mix(e0, e1, m), -h.side), y = h.side * q; W.push([q, vq, y > F ? 'down' : y > -F ? 'flat' : 'up']); q += vq * dt; }
      const Tc = W.length * dt, Ua = U, Ub = UA[i + 1], Um = (nx.lip - h.landS) / Tc; let s = h.landS, sum = 0; const V = W.map((_, j) => { const z = (j + 0.5) / W.length; return [mix(Ua, Ub, z), 6 * z * (1 - z)]; }); for (const o of V) sum += o[0]; const amp = Um - sum / V.length;
      W.forEach((o, j) => { const vs = V[j][0] + amp * V[j][1]; row(s, o[0], vs, o[1], o[2], o[2] === 'up' ? i + 1 : i, 0, 0, 0, Math.hypot(vs, o[1])); s += vs * dt; });
    } else {   // out: down the last wall, one long carve back to straight ahead, in the middle again where the pipe ends
      let s = h.landS, vq = 0, vs = U, e = 0; while (Math.abs(q) > F * 1.7) { vq = up(q, hh[i], -h.side); row(s, q, vs, vq, 'out', i, 0, 0, 0, Math.hypot(vs, vq)); q += vq * dt; s += vs * dt; }
      const an = Math.atan2(vq, vs), To = 0.95; let A = an, V = Math.hypot(vq, vs); for (; e < To; e += dt) { const g = an * (1 - sm(e / To)), da = g - A; A = g; V += (v1 - V) * dt; vs = V * Math.cos(A); vq = V * Math.sin(A); row(s, q, vs, vq, 'out', i, 0, Math.atan(V * da / dt / G) * 0.72, 0, V); q += vq * dt; s += vs * dt; }
      const q0 = q, s0 = s; while (s < P.out) { const z = (s - s0) / (P.out - s0), e2 = q0 * (1 - sm(z)); vq = (e2 - q) / dt; q = e2; vs = Math.sqrt(Math.max(1, V * V - vq * vq)); V += (v1 - V) * dt; row(s, q, vs, vq, 'out', i, 0, 0, 0, V); s += vs * dt; } } });
  { let l = 0; const k = dt / 0.14; for (const o of rows) o[8] = l += (o[8] - l) * k; l = 0; for (let i = rows.length - 1; i >= 0; i--) rows[i][8] = l += (rows[i][8] - l) * k; for (let i = 0; i < 40; i++) rows[i][8] *= sm(i / 40); }   // (nobody leans over in no time)
  const N1 = rows.length - 1, len = rows[N1][10], secs = t;
  // ---- reading it ----
  const find = (col, v) => { let i = 0, j = N1; while (j - i > 1) { const m = (i + j) >> 1; if (rows[m][col] <= v) i = m; else j = m; } return i; };
  const V = () => new THREE.Vector3(), base = {}, f = V(), nn = V(), r = V(), u3 = V(), tn = V(), eq = V(), xs = V(), UP = new THREE.Vector3(0, 1, 0), mx = new THREE.Matrix4(), eu = new THREE.Euler(0, 0, 0, 'YXZ');
  const at = (X, o = {}) => {
    const i = find(10, cl(X, 0, len - 1e-6)), A = rows[i], B = rows[Math.min(N1, i + 1)], k = cl((X - A[10]) / Math.max(1e-6, B[10] - A[10]), 0, 1), m = (j) => mix(A[j], B[j], k), s = m(1), q = m(2), vs = m(3), vq = m(4), air = A[5] === 'air', h = T.heading(s), sl = Math.atan2(T.y(s - 1) - T.y(s + 1), 2), gr = T.grow(s); T.wall(q, c);
    const ph = c.tilt * gr, side = Math.sign(air || A[5] === 'up' || A[5] === 'down' ? q : vq) || 1, u = air ? (A[6] === B[6] && B[5] === 'air' ? m(7) : A[7]) : 0, bul = air ? 0.45 * Math.sin(Math.PI * u) : 0; let d = c.d; if (gr < 0.999) d += (q - d) * (1 - gr); d = cl(d, -LD, LD) - side * bul;
    o.s = s; o.d = d; o.a = o.q = q; o.seg = A[5]; o.hit = A[6]; o.air = air ? u : -1; o.u = u; o.side = side; o.v = Math.hypot(vs, vq); o.vs = vs; o.vq = vq; o.lean = m(8); o.phi = ph; o.over = air ? m(9) : 0; o.t = m(0);
    tn.set(Math.sin(h) * Math.cos(sl), -Math.sin(sl), Math.cos(h) * Math.cos(sl)); r.set(-Math.cos(h), 0, Math.sin(h)); u3.crossVectors(r, tn).negate(); if (u3.y < 0) u3.negate();
    eq.copy(r).multiplyScalar(Math.cos(ph)).addScaledVector(u3, Math.sin(ph)); nn.copy(u3).multiplyScalar(Math.cos(ph)).addScaledVector(r, -Math.sin(ph)); f.copy(tn).multiplyScalar(vs).addScaledVector(eq, vq).normalize();
    T.pos(s, d, base); o.y = T.y(s) + gr * c.h + o.over; o.pos = (o.pos || V()).set(base.x, o.y, base.z); if (air) nn.lerp(UP, 0.72 * Math.sin(Math.PI * u)).normalize();   // (at the top he hangs nearly upright, at the lip he is square to the wall)
    if (o.lean) nn.addScaledVector(xs.crossVectors(f, nn), Math.tan(cl(o.lean, -1, 1))).normalize();   // (+ = leans to his right)
    xs.crossVectors(nn, f).normalize(); nn.crossVectors(f, xs); mx.makeBasis(xs, nn, f); (o.quat = o.quat || new THREE.Quaternion()).setFromRotationMatrix(mx); eu.setFromQuaternion(o.quat, 'YXZ'); o.head = eu.y; o.pitch = -eu.x; o.roll = eu.z; return o; };
  // the lens never inside a wall: pushes a point back to the free side, m metres from the snow
  const inside = (pos, sHint, m) => { const w = T.toSD(pos.x, pos.z, sHint, 14), gr = T.grow(w.s), h = T.heading(w.s), y0 = T.y(w.s); if (w.s < P.s0 || w.s > P.out || gr < 0.3) return false; let d = w.d, y = pos.y - y0, ch = false; if (y < R && Math.abs(d) > F) { const e = Math.abs(d) - F, l = Math.hypot(e, R - y); if (l > R - m) { const k = (R - m) / l; d = Math.sign(d) * (F + e * k); y = R - (R - y) * k; ch = true; } } else if (y >= R && Math.abs(d) > LD - m && y < LY + m) { const i = Math.abs(d) - LD + m, u = LY + m - y; if (Math.abs(d) < LD) { const e = LD - Math.abs(d), l = Math.hypot(e, Math.max(0, y - LY)); if (y < LY) d = Math.sign(d) * (LD - m); else if (l < m) { const k = m / Math.max(0.05, l); d = Math.sign(d) * (LD - e * k); y = LY + (y - LY) * k; } } else if (i < u) d = Math.sign(d) * (LD - m); else y = LY + m; ch = true; } if (y < m) { y = m; ch = true; } if (ch) { const g = d - w.d; pos.x -= Math.cos(h) * g; pos.z += Math.sin(h) * g; pos.y = y0 + y; } return true; };
  const API = { at, inside, hits: lips, secs, length: len, rows, lips: lips.map((l) => l.x0), lands: lips.map((l) => l.x1), sOf: (X) => { const i = find(10, cl(X, 0, len - 1e-6)); return rows[i][1]; }, xOf: (s) => rows[find(1, s)][10], speed: (X) => rows[find(10, cl(X, 0, len - 1e-6))][11], surf: (d) => T.pipeH(d), grow: T.grow, half: LD, wall: LY };
  for (const J of C.jumps || []) if (J.kind === 'pipe') { J.x0 = API.lips[J.hit]; J.x1 = API.lands[J.hit]; }
  return API;
}

// ====================================================================================================================================================
export function makeAct(E, { T, C, low = false }) {
  const THREE = E.THREE, V3 = THREE.Vector3, cam = E.camera, pos = new V3(), look = new V3(), mid = new V3(), _a = {}, calm = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches ? 0.3 : 1;
  const c = { s: 0, yaw: 0, back: 4.6, behind: 0, side: 0 }, M = {}, B = {}, free = { top: 0.2, bottom: 0.78 };   // (c: what the game reads; M: what the camera remembers; B: what his body remembers; free: the part of the picture between question and cards, 0 = the upper edge)
  const PIPE = C && C.pipe && C.pipe.hits ? makePipe(T, C, THREE) : null; if (PIPE) T.pipeLine = PIPE;
  const reset = () => {
    Object.assign(M, { on: false, y: 0, vy: 0, ty: 0, tv: 0, slope: 0, roll: 0, hot: 0, hv: 0, h: 0, ht: 0, hs: 1, h0: 0, lift: 0, amp: 1, kind: 'jump', pp: 0, cr: 0, crS: 0, kick: 0, kk: 0, tr: 0, t: 0, dip: 0, dipV: 0, pow: 9, pb: 0, hit: 0, big: 0, last: false, seen: null, lag: 0 });
    Object.assign(B, { hang: 0, yaw: 0, pit: 0, rol: 0, sink: 0, sinkV: 0, rev: 0, land: 9, tip: 0, dir: 1 }); api.owns = false; const w = innerWidth > innerHeight; const big = innerWidth >= 700 && innerHeight >= 560; free.top = big ? 0.25 : w ? 0.19 : 0.2; free.bottom = big ? 0.78 : w ? 0.72 : 0.84; M.ft = free.top; M.fb = free.bottom; };
  // 0 .. 1 over the last 16 m before a lip: he already rises to where the question leaves him free
  const LIPS = ((C && C.jumps) || []).filter((J) => J.kind !== 'pipe' && !J.noQ).map((J) => J.lip), lipNear = (s) => { for (const l of LIPS) if (s > l - 16 && s < l + 16) return s < l ? sm((s - l + 16) / 14) : 1 - sm((s - l - 5) / 11); return 0; };   // (it holds past the lip until the lens of the air has taken over)
  // where the question ends and the cards begin, measured when they are up
  const measure = () => { if (typeof document === 'undefined' || !document.querySelector) return; const q = document.querySelector('#ta .ta-q'), r = document.querySelector('#ta .ta-row'); if (!q || !r || !q.getBoundingClientRect) return; const a = q.getBoundingClientRect(), b = r.getBoundingClientRect(); if (a.height > 8 && b.height > 8 && b.top > a.bottom) { free.top = a.bottom / innerHeight; free.bottom = (b.top - 12) / innerHeight; } };
  const hurt = (a) => { M.tr = Math.min(1, Math.max(M.tr, a)); };
  const dirTo = (yaw, el, o) => { const k = Math.cos(el); return o.set(Math.sin(yaw) * k, -Math.sin(el), Math.cos(yaw) * k); };   // (from the lens to him)
  const heroOf = (kind) => { const pt = innerWidth < innerHeight, H = pt ? N.hero.pt : N.hero.ls; return kind === 'rail' ? { ...H, ...N.rail, share: H.share.map((x) => x * N.rail.share) } : kind === 'pipe' ? { ...H, az: N.pipe.az, el: N.pipe.el, tau: N.pipe.tau, drift: N.pipe.drift } : H; };
  const along = (H, k, t, more) => H[k][0] + (H[k][1] - H[k][0]) * (1 - Math.exp(-t / (H.tau || N.hero.tau))) + (more || 0) * t;   // (from .. to in a long soft curve, and a little on for ever: no still picture)

  // the side the lens goes to, once, at the lip: his front (he faces to the right) unless a rival, a trunk or a mast is in the way there. The flight is known, so it looks ahead
  const pickSide = (st, others, H) => {
    const A = st.air || st.rail, f = A.f, J = A.J, best = [0, 0]; const near = (api.solids || []).filter((o) => Math.hypot(o.x - M.px, o.z - M.pz) < 60), e = {}, L = new V3(), W = new V3(), d0 = st.d || 0;
    const cost = (side, amp) => { let k = 0; for (let i = 0; i <= 6; i++) { const t = 0.35 + i * 0.75, u = Math.min(0.62, 0.1 + i * 0.08), s = f ? f.s0 + f.D * u : st.s, h = T.heading(s); T.pos(s, d0, e); W.set(e.x, (f ? f.y(u) : st.y) + N.mid, e.z); const az = side * amp * along(H, 'az', t, (H.drift ?? N.hero.drift)) * D, el = along(H, 'el', t) * D, di = N.tall / (H.share[0] * 2 * Math.tan(H.fov * D / 2)); dirTo(h + az, el, L).multiplyScalar(-di).add(W);
      for (const o of near) { const bx = W.x - L.x, bz = W.z - L.z, l = Math.hypot(bx, bz) || 1, q = ((o.x - L.x) * bx + (o.z - L.z) * bz) / l, x = Math.abs((o.x - L.x) * bz - (o.z - L.z) * bx) / l; if (q < -o.r - 0.6 || x > o.r + 0.7) continue; const y = mix(L.y, W.y, q / l); if (o.y1 != null && y > o.y1 + 0.6) continue; if (o.y0 != null && y < o.y0 - 0.6) continue; k += q < l - 0.4 ? 10 : q < l + 9 ? 2.5 * (1 - (q - l) / 12) : 0; }   // (between him and the lens: never; close behind him: better not)
      const g = T.ground && !T.inVoid(s) ? T.ground(s, d0 - side * 0) : -1e9; if (L.y < g + 0.4) k += 3; if (J && J.room) { const room = side > 0 ? J.room.right : J.room.left, off = di * Math.cos(el) * Math.abs(Math.sin(az)); if (off > room - 0.45) k += 12 * Math.min(1, (off - room + 0.45) * 2); } }
      for (const o of others || []) { const x = o.s - st.s; if (x < -8 || x > 10) continue; const s2 = Math.sign((o.d || 0) - d0) || 1; if (s2 === side) k += 6 * (1 - Math.abs(x) / 12); } return k; };
    for (const amp of J && J.view === 'behind' ? [0.6, 0.35, 0.2] : [1, 0.65, 0.35]) { const l = cost(-1, amp), r = cost(1, amp); best[0] = l < r - 0.5 ? -1 : 1; best[1] = Math.min(l, r); M.amp = amp; if (best[1] < 6) break; } M.cost = best[1]; return best[0]; };

  // the points that make his outline: of the head the tips of the ears, chin, snout and back (the outermost points that hang on that bone, found once in the model), and both hands
  const marks = (G) => { const L = []; let sk = null; G.updateWorldMatrix(true, true); G.traverse((o) => { if (o.isSkinnedMesh && (!sk || o.geometry.attributes.position.count > sk.geometry.attributes.position.count)) sk = o; }); G.traverse((o) => { if (!o.isBone || !/(Head|LeftHand|RightHand)$/.test(o.name)) return; const j = sk && /Head$/.test(o.name) ? sk.skeleton.bones.indexOf(o) : -1; if (j < 0) { L.push({ b: o, p: new V3(), m: /Head$/.test(o.name) ? 0.27 : 0.07 }); return; }
    const A = sk.geometry.attributes, P = A.position, I = A.skinIndex, Wt = A.skinWeight, mx = new THREE.Matrix4().multiplyMatrices(sk.skeleton.boneInverses[j], sk.bindMatrix), v = new V3(), D6 = [[1, 0.9, 0], [-1, 0.9, 0], [0, 1, 0.9], [0, 1, -0.9], [0, -1, 0.7], [0, -1, -0.7], [1, 0, 0], [-1, 0, 0]], best = D6.map(() => [-1e9, null]); for (let i = 0; i < P.count; i++) { let w = 0; for (let k = 0; k < 4; k++) if (I.getComponent(i, k) === j) w += Wt.getComponent(i, k); if (w < 0.7) continue; v.fromBufferAttribute(P, i).applyMatrix4(mx); D6.forEach((d, k) => { const q = d[0] * v.x + d[1] * v.y + d[2] * v.z; if (q > best[k][0]) best[k] = [q, v.clone()]; }); }
    for (const x of best) if (x[1]) L.push({ b: o, p: x[1], m: 0.02 }); }); return L; };

  // how much room he really takes in the picture, crouched or stretched, however he is turned: his outline seen along (yaw, el): the middle (x, y) and the size (w, h) in metres round his middle, softly followed
  const O = { x: 0, y: 0, w: 1, h: 1, x0: 0, x1: 0, y0: 0, y1: 0, on: false }, _p = new V3(), outline = (yaw, el, kk) => {
    const G = B.G; let x0 = -0.4, x1 = 0.4, y0 = -0.6, y1 = 0.6; if (G) { G.updateWorldMatrix(true, false); x0 = y0 = 9; x1 = y1 = -9; const cy = Math.cos(yaw), sy = Math.sin(yaw), ce = Math.cos(el), se = Math.sin(el); let bone = null; for (let i = 0; i < 4 + B.J.length; i++) { const p = HULL[i], b = i > 3 && B.J[i - 4]; if (b) { if (b.b !== bone) { bone = b.b; bone.updateWorldMatrix(true, false); } _p.copy(b.p).applyMatrix4(bone.matrixWorld); } else _p.set(p[0], p[1], p[2]).applyMatrix4(G.matrixWorld); _p.sub(mid); const x = -_p.x * cy + _p.z * sy, f = _p.x * sy + _p.z * cy, y = _p.y * ce + f * se; const m = b ? b.m : 0.02; x0 = Math.min(x0, x - m); x1 = Math.max(x1, x + m); y0 = Math.min(y0, y - m); y1 = Math.max(y1, y + m); } }
    const k = O.on ? kk : 1; O.on = true; O.x += ((x0 + x1) / 2 - O.x) * k; O.y += ((y0 + y1) / 2 - O.y) * k; O.w += (x1 - x0 - O.w) * (x1 - x0 > O.w ? Math.min(1, k * 2) : k); O.h += (y1 - y0 - O.h) * (y1 - y0 > O.h ? Math.min(1, k * 2) : k); return O; };

  const api = { N, M, B, pipe: PIPE, view: null, solids: null, owns: false, free, reset,
    off() { cam.up.set(0, 1, 0); M.on = false; },
    // the flight's slow motion: he shoots off the lip, then the time sinks; at the latest at u1 of the flight his time is over
    slow(st, left, u1 = N.creep) { const A = st.air || st.rail; if (!A) return 1; const F = A.T || A.f.T, k = cl((u1 - A.u) * F / Math.max(0.05, left), 0.02, 1), a = A.u0 || 0; return A.u - a < N.first * (A === st.rail ? 0.6 : 1) ? Math.max(k, 0.62) : k; },
    on(name, A) {
      const big = A && A.J && A.J.kind === 'big', J = A && A.J;
      if (name === 'takeoff' || name === 'rail') { M.kick = Math.max(M.kick, 6); hurt(name === 'rail' ? 0.45 : 0.25); if (J) { M.ht = 1e-6; M.hs = 0; M.seen = null; M.big = big ? 1 : 0; M.last = false; M.kind = name === 'rail' ? 'rail' : J.kind || 'jump'; B.hang = 0; B.dir = Math.sign((A.trick && (A.trick.spin || (Array.isArray(A.trick) && A.trick[1]))) || 1); } }
      else if (name === 'answer') { M.pow = 0; if (A && A.ok) { M.kick = N.pow.fov; M.last = !A.more; } else { M.kick = -4; hurt(0.35); } }
      else if (name === 'land' || name === 'off') { const k = big ? 1.3 : J ? 1 : 0.6; hurt(big ? 0.9 : J ? 0.68 : 0.4); M.dipV -= N.land.dip * k; M.hit = J ? N.land.stop : 0; M.kick = Math.min(M.kick, -5 * k); M.lag = 0.35 * k; B.land = 0; B.sinkV -= 2.6 * k; if (A && A.trick) { const t = trickOf(A.trick), h = ang(t.spin * TAU); B.rev = Math.abs(h) > 0.3 ? h : 0; } }
      else if (name === 'slam') { hurt(1); M.dipV -= 4.2; M.hit = N.land.stop + 0.03; M.kick = -7; M.crS = 1; M.cd = M.hs || 1; B.land = 9; B.tip = N.slam.air; }
      else if (name === 'up') { M.crS = 0; M.kick = 6; B.land = 0.12; B.sinkV -= 1.4; } else if (name === 'bump') { hurt(0.55); M.dipV -= 1.6; } else if (name === 'boost') { M.kick = Math.max(M.kick, 7); M.lag = -0.3; } else if (name === 'boom') { hurt(0.9 * (A ?? 1)); M.dipV -= 2 * (A ?? 1); }
    },
    covers(p) { if (Math.hypot(p.x - pos.x, p.z - pos.z) < 2.3 && Math.abs(p.y - pos.y) < 2.4) return true; const ax = pos.x, az = pos.z, bx = M.px - ax, bz = M.pz - az, l = bx * bx + bz * bz || 1, t = ((p.x - ax) * bx + (p.z - az) * bz) / l; if (t < 0 || t > (M.h > 0.25 ? 1.5 : 0.9)) return false; const o = Math.hypot(ax + bx * t - p.x, az + bz * t - p.z); return o < (M.h > 0.25 ? 0.95 + 1.6 * Math.max(0, 1 - t) : 0.7); },   // (while a question is up nobody is in front of him or right behind him either: he hangs there alone)

    // ================================================================ THE CAMERA ================================================================
    camera({ st, P, q = null, others = [], snap = false }, rdt) {
      const pt = innerWidth < innerHeight, asp = innerWidth / Math.max(1, innerHeight), first = snap || !M.on, k = (r) => (first ? 1 : ease(r, rdt)), A = st.air || st.rail, J = A && A.J, R = pt ? N.ride.pt : N.ride.ls, pip = st.pipe || null; M.on = true; M.t += rdt; M.px = P.x; M.pz = P.z;
      // time: a right answer cracks (the time stops for a blink), then runs at full speed at once; a landing stops it for a blink too: that gives it its weight
      M.pow += rdt; if (M.pow < N.pow.stop) E.timeScale = 0.03; else if (M.pow < 0.4 && !q) E.timeScale += (1 - E.timeScale) * ease(26, rdt); if (M.hit > 0) { M.hit -= rdt; E.timeScale = M.hit > 0 ? 0.08 : 1; }
      M.pb += ((M.pow < 0.15 || (A && A.ok && M.ht > 0) ? 1 : 0) - M.pb) * k(M.pow < 0.15 ? 22 : 3);

      // ---- springs: what the snow does to the lens ----
      const hot = sm((st.v - N.slowV) / (N.fastV - N.slowV)); M.hot += (hot - M.hot) * k(2.6); M.kick += (0 - M.kick) * ease(3, rdt); M.kk += (M.kick - M.kk) * ease(24, rdt); M.lag += (0 - M.lag) * ease(2.4, rdt); M.lg = (M.lg || 0) + (M.lag - (M.lg || 0)) * ease(9, rdt);
      { const d = ang(T.heading(Math.min(T.S1 ?? 1e9, st.s + (A ? 5 : Math.max(3, st.v * N.ahead)))) - c.yaw); c.yaw = ang(c.yaw + d * k(N.turn)); }
      M.slope += (Math.atan2(T.y(st.s - 2) - T.y(st.s + 8), 10) - M.slope) * k(3.2);
      const ty = P.y; if (first) { M.y = ty; M.ty = ty; M.tv = 0; M.vy = 0; } else { const v = (ty - M.ty) / Math.max(rdt, 0.004); M.ty = ty; M.tv += (cl(v, -40, 40) - M.tv) * ease(18, rdt); for (let i = 0, h = rdt / 2; i < 2; i++) { M.vy += ((ty - M.y) * 130 + (M.tv - M.vy) * 15) * h; M.y += M.vy * h; } const e = M.y - ty, m = A ? 0.7 : 0.32; if (Math.abs(e) > m) { M.y = ty + Math.sign(e) * m; M.vy = M.tv; } }   // (it sinks into a hollow after him, floats over a crest)
      for (let i = 0; i < 2; i++) { M.dipV += (-M.dip * 170 - M.dipV * 13) * rdt / 2; M.dip += M.dipV * rdt / 2; }
      M.roll += (cl((st.lean || 0) * N.roll, -N.rollMax * D, N.rollMax * D) * calm - M.roll) * k(6);
      { const l = A || st.fall || pip ? 0 : st.lean || 0, h = T.heading(st.s); M.ln = first ? l : (M.ln || 0) + (l - (M.ln || 0)) * k(8); const w = Math.sin(M.ln) * N.mid; mid.set(P.x - Math.cos(h) * w, P.y + N.mid * Math.cos(M.ln), P.z + Math.sin(h) * w); } if (pip) { mid.set(0, N.mid, 0).applyQuaternion(pip.quat).add(P); }

      // ---- RIDE: low, close, wide, along the slope ----
      const fr = cl(mix(R.fov0, R.fov1, M.hot * calm + (1 - calm) * 0.2) + M.kk * calm, 46, 88), sl = Math.max(0, M.slope), near = lipNear(st.s); let v = { yaw: c.yaw, el: R.el * D + M.slope * N.slope, dist: N.tall / (R.share * 2 * Math.tan(fr * D / 2)) * (1 - M.lg * 0.45), fov: fr, x: 0, y: R.y - N.steep * sm((sl / D - 18) / 18) + near * (pt ? 0.03 : 0.18), roll: M.roll, dy: (M.y - P.y) + M.dip * 0.1 };
      const blend = (w, o) => { if (w <= 0) return; v = { yaw: v.yaw + ang(o.yaw - v.yaw) * w, el: mix(v.el, o.el, w), dist: Math.exp(mix(Math.log(v.dist), Math.log(o.dist), w)), fov: mix(v.fov, o.fov, w), x: mix(v.x, o.x || 0, w), y: mix(v.y, o.y, w), roll: mix(v.roll, o.roll || 0, w), dy: mix(v.dy, o.dy || 0, w) }; };
      const distOf = (share, fov) => N.tall / (share * 2 * Math.tan(fov * D / 2)), h0 = T.heading(st.s);

      // ---- PIPE: the lens low over the flat bottom, he shoots up the wall ----
      M.pp += ((pip ? 1 : 0) - M.pp) * k(pip ? 3.2 : 2.4); if (first) M.pp = pip ? 1 : 0;
      if (M.pp > 0.001) { const X = N.pipe, y = P.y - T.y(st.s), dn = st.d || 0, a = Math.hypot(X.back, 0.001), dL = dn * X.side, up = (PIPE ? PIPE.surf(dL) * PIPE.grow(st.s) : 0) * 0.55 + X.up + X.lift * Math.max(0, y); T.pos(st.s - a, dL, _a); look.set(mid.x - _a.x, mid.y - (T.y(st.s - a) + up), mid.z - _a.z); const di = look.length(), fv = cl(2 * Math.atan(N.tall / (2 * X.share * di)) / D, X.fov[0], X.fov[1] - 4 + M.kk) * (pt ? 1 : 0.86); blend(sm(M.pp), { yaw: Math.atan2(look.x, look.z), el: -Math.asin(look.y / di), dist: di, fov: fv, y: pt ? -0.02 : -0.08, roll: M.roll * 0.6 - Math.sign(dn) * X.roll * D * sm(Math.abs(dn) / 9) * calm, dy: M.dip * 0.08 }); }

      // ---- CRASH: a little from the side, so the roll is seen ----
      M.cr += (M.crS - M.cr) * k(M.crS ? 5 : 2.4); if (M.cr > 0.002) { const X = N.crash; blend(sm(M.cr) * (1 - 0.5 * sm(M.pp)), { yaw: c.yaw + (M.cd || 1) * X.az * D, el: X.el * D + M.slope * N.slope * 0.8, dist: distOf(X.share, fr), fov: fr, y: v.y + 0.04, roll: 0, dy: v.dy * 0.4 }); }

      // ---- HERO: he hangs in the air and the question is up ----
      if (M.ht > 0) { M.ht += rdt; if (!M.hs && A) { M.H = heroOf(M.kind); M.hs = M.kind === 'pipe' ? -(Math.sign(st.d) || 1) : pickSide(st, others, M.H); if (M.kind === 'pipe') M.amp = 1; } if (q && M.ht > 0.3 && M.seen !== q) { measure(); M.seen = q; } M.ft += (free.top - M.ft) * k(7); M.fb += (free.bottom - M.fb) * k(7); const left = A ? (1 - A.u) * (A.T || A.f.T) : 0; if (!A || (M.last || A.ok === false ? left < (M.kind === 'pipe' ? N.pipe.from : N.hero.from) : false)) M.ht = 0; }
      M.hv = M.ht > 0 ? Math.min(1, M.hv + rdt / N.hero.in) : Math.max(0, M.hv - rdt / N.hero.out); if (first) M.hv = 0; const h = M.h = sm(M.hv); if (M.ht > 0) M.dr = M.ht; else if (h === 0) M.dr = 0;
      if (h > 0) { const H = M.H, t = Math.max(0, M.dr - 0.2), sd = M.hs || 1, pb = M.pb, bg = M.big && M.last ? pb : 0; let sh = along(H, 'share', t) * mix(1, M.big && !M.last ? N.pow.two : N.pow.back, pb); sh = Math.min(sh, 0.8 * (M.fb - M.ft)); sh = mix(sh, H.share[0] * N.big.share, bg); const fv = mix(H.fov, N.big.fov * (pt ? 1 : 0.84), bg) + M.kk * 0.7 * calm, az = sd * M.amp * (along(H, 'az', t, (H.drift ?? N.hero.drift) * calm) + N.big.az * bg) * (M.kind === 'pipe' && M.last ? 1 - 0.85 * sm(M.pow / 0.85) : 1);
        const yw = h0 + az * D, ev = (along(H, 'el', t, M.kind === 'pipe' ? 0.5 : -0.5) + N.pow.up * pb + N.big.el * bg) * D, o = outline(yw, ev, k(q ? 5 : M.big && !M.last ? 10 : 3.5)), tn = 2 * Math.tan(fv * D / 2), di = Math.max(Math.max(0.8, o.h) / (sh * tn), o.w / (0.78 * tn * asp)), vy = v.y; blend(h, { yaw: yw, el: ev, dist: di, fov: fv, x: (pt ? 0 : -sd * 0.06) - o.x / (di * tn / 2 * asp), y: 1 - (M.ft + M.fb) - o.y / (di * tn / 2), roll: calm * (sd * -2.5 * Math.sin(t * 0.55) + (M.kind === 'pipe' ? -Math.sign(st.d) * 4 : 0) + pb * sd * 2) * D, dy: 0 }); if (q || M.hv < 1) { const e = sm(M.hv * 2); if (M.ht > 0 && e > h) v.y = mix(vy, 1 - (M.ft + M.fb) - o.y / (di * tn / 2), e); } } else O.on = false;

      // ---- a moment's view (helicopter, avalanche, train), never over a question ----
      const W = api.view, w = W ? cl(W.w, 0, 1) * (1 - h) : 0; M.vw = w; if (w > 0) blend(w, { yaw: (W.yaw != null ? W.yaw : c.yaw) + (W.az || 0) * D, el: W.el * D + (W.level ? 0 : M.slope * N.slope * Math.cos((W.az || 0) * D)), dist: distOf(pt ? W.share : W.ls || W.share * 1.12, W.fov ? W.fov * (pt ? 1 : 0.84) : v.fov), fov: W.fov ? W.fov * (pt ? 1 : 0.84) : v.fov, x: W.x || 0, y: W.y ?? v.y, roll: (W.roll || 0) * D, dy: v.dy * 0.5 });

      // ---- where the lens stands ----
      dirTo(v.yaw, v.el, look); pos.set(mid.x, mid.y + v.dy, mid.z).addScaledVector(look, -v.dist);
      if (!(PIPE && (pip || M.pp > 0.3) && PIPE.inside(pos, st.s, 0.8)) || M.pp < 0.3) { const Q = T.toSD(pos.x, pos.z, st.s, 16), fl = T.inVoid(Q.s) && h > 0.4 ? -1e9 : Math.max(Math.abs(Q.d) < T.hw(Q.s) + 0.3 ? T.ride(Q.s, Q.d) : -1e9, T.ground(Q.s, Q.d)) + N.low, up = Math.max(0, fl - pos.y); M.lift = first ? up : M.lift + (up - M.lift) * ease(up > M.lift ? 13 : 4, rdt); pos.y += Math.max(M.lift, up - N.low + N.hard); } else M.lift = 0;
      // ---- the way it looks: he is exactly at (x, y) of the picture; dy lets him bob a little ----
      const tv = Math.tan(v.fov * D / 2), bob = cl((P.y - M.y) * 0.05 - M.dip * 0.035, -0.07, 0.07) * (1 - h), dx = mid.x - pos.x, dy = mid.y - pos.y, dz = mid.z - pos.z, hd = Math.hypot(dx, dz) || 1e-6, yN = v.y + bob; let vy = Math.atan2(dx, dz) + Math.atan(v.x * tv * asp), vp = Math.atan2(dy, hd) - Math.atan(yN * tv);
      // ---- the shake: soft waves; a hit dies away in a quarter of a second, the snow hums all the time, a question is calm ----
      if (E.shakeA > 0) { hurt(Math.min(1, E.shakeA * 1.1)); E.shakeA = 0; } M.tr = Math.max(0, M.tr - rdt * (M.tr > 0.5 ? 3.2 : 2.2)); const quiet = q ? 0 : 1, hum = A || st.fin || (pip && pip.seg === 'air') ? 0 : (0.05 + 0.24 * M.hot) * D * quiet * (st.wood ? 1.6 : 1), sh = M.tr * M.tr * 2.6 * D * (q ? 0.35 : 1), t = M.t; let ro = v.roll;
      vp += calm * (hum * (Math.sin(t * 71) * 0.6 + Math.sin(t * 113 + 1) * 0.4) + sh * (Math.sin(t * 58) * 0.7 + Math.sin(t * 91 + 2) * 0.3)); vy += calm * (hum * 0.5 * Math.sin(t * 83 + 3) + sh * 0.6 * Math.sin(t * 67 + 4)); ro += calm * (hum * 0.6 * Math.sin(t * 61 + 5) + sh * 0.9 * Math.sin(t * 49 + 6));
      const cp = Math.cos(vp); look.set(pos.x + Math.sin(vy) * cp * 10, pos.y + Math.sin(vp) * 10, pos.z + Math.cos(vy) * cp * 10); cam.up.set(-Math.cos(vy) * Math.sin(ro), Math.cos(ro), Math.sin(vy) * Math.sin(ro));   // (+ leans to the right, as he does)
      E.cam(pos, look, 1e4, pt ? v.fov : v.fov / 0.78); if (Math.abs(cam.fov - v.fov) > 1e-3) { cam.fov = v.fov; if (cam.updateProjectionMatrix) cam.updateProjectionMatrix(); } cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld(); E.focusAt = P; E.focus = v.dist;
      const az = ang(v.yaw - c.yaw); c.s = st.s; c.back = Math.max(2, v.dist * Math.cos(v.el) * Math.cos(az)); c.side = az; c.view = vy; c.behind = Math.abs(ang(vy - c.yaw)) + Math.atan(tv * asp) > 1.6 ? 34 : 0; c.dist = v.dist; return c;
    },

    // ================================================================ HIS BODY ================================================================
    // R = { root, body (a group in it, its origin between the bindings), acts, cur, play(name, fade, speed) }. It turns R.body and holds the clips of tricks, landings and slams
    body(st, R, dt, rdt) {
      const A = st.air || st.rail, J = A && A.J, G = R.body; if (B.G !== G) { B.G = G; B.J = marks(G); } let yaw = 0, pit = 0, rol = 0, cork = 0, down = 0, hull = false; api.owns = false; const has = (n) => R.acts[n];
      const pin = (n, t, fade = 0.12) => { const a = R.acts[n]; if (!a) return false; if (R.cur !== n) R.play(n, fade * Math.max(0.12, E.timeScale ?? 1), 0); a.timeScale = 0; a.paused = false; a.time = cl(t, 0, a.getClip().duration - 0.002); api.owns = true; return true; };
      if (J && !st.fall) { const X = trickOf(A.trick), dir = B.dir = Math.sign(X.spin) || B.dir || 1, turn = X.spin || X.flip, grab = has(X.clip) ? X.clip : 'grab_indy', gd = has(grab) ? has(grab).getClip().duration : 1.4;
        if (A.ok == null) {   // he waits for the word: wound up against the turn, slowly on the move, never a frozen puppet
          B.hang += rdt; const t = B.hang, k = 1 - Math.exp(-t / 1.1); B.yaw = -dir * (turn ? 12 + 20 * k : 6 + 8 * k) * D + 5 * D * Math.sin(t * 1.15); B.pit = (-5 - 7 * k + 4 * Math.sin(t * 0.8 + 0.6)) * D; B.rol = dir * (4 + 6 * k) * D * Math.sin(0.5 + t * 0.7); yaw = B.yaw; pit = B.pit; rol = B.rol;
          if (M.kind === 'rail' || st.rail) { pin('ride', (t * 0.6) % 1.9); B.rol = rol = 7 * D * Math.sin(t * 3.1); B.yaw = yaw = 5 * D * Math.sin(t * 1.9); B.pit = pit = 0; } else if (t < 0.24 && has('pump')) pin('pump', 0.35 + t); else if (X.spin) pin('windup_spin', 0.03 + 0.12 * k + 0.02 * Math.sin(t * 1.6), 0.2); else if (X.flip) pin('windup_flip', 0.03 + 0.12 * k + 0.02 * Math.sin(t * 1.6), 0.2); else pin(grab, gd * (0.05 + 0.13 * k + 0.02 * Math.sin(t * 1.6)), 0.2); }
        else { const u0 = A.liftU || 0, u1 = A.more ? 0.5 : 1, w = cl((A.u - u0) / Math.max(0.02, u1 - u0), 0, 1), un = 1 - sm(w / 0.14); yaw = B.yaw * un; pit = B.pit * un; rol = B.rol * un;
          if (A.ok) { if (st.rail) { const s = sm(w / 0.12) * (1 - sm((w - 0.86) / 0.14)); yaw += dir * (X.railYaw ?? 90) * D * s; pin(has(X.rail) ? X.rail : 'boardslide', (has(X.rail || 'boardslide') ? 1 : 0) * 1.5 * w, 0.06); down = 0; } else { const e = turnAt(w); yaw += X.spin * TAU * e; pit -= X.flip * TAU * e; cork = X.cork * 32 * D * Math.sin(Math.PI * e); pin(grab, gd * clipAt(w), 0.05); } }
          else { const e = Math.pow(w, 1.35); pit += N.slam.air * D * e; yaw += dir * 70 * D * Math.sin(Math.PI * 0.5 * e); rol += 26 * D * Math.sin(Math.PI * e); if (has('slam_air')) pin('slam_air', w * has('slam_air').getClip().duration, 0.06); else pin('wipeout_back', 0.05 + 0.06 * Math.sin(A.u * 60), 0.08); } } }   // (he tips forward, arms in the air)
      else if (st.fall) { const t = st.fall.t, X = N.slam, r = cl(t / X.rolled, 0, 1), ro = mix(X.air, X.roll, 1 - Math.pow(1 - r, 1.9)), up = cl((t - X.hop) / (X.ride - X.hop), 0, 1); pit = ro * D; yaw = B.dir * 70 * D * (1 - sm(r * 1.1)); rol = B.dir * 18 * D * Math.sin(Math.PI * r); hull = r < 1; const deep = 0.16 * (1 - sm((t - 0.7) / 0.5)); down = -deep + 0.62 * 4 * up * (1 - up);
        if (t < X.rolled * 0.82) { if (!pin('slam_roll', t, 0.05)) pin('grab_indy', 0.55, 0.08); } else if (t < X.hop) { pin('wipeout', 0.75 + (t - X.rolled) * 0.9, 0.12); } else if (up < 1) pin('windup_flip', 0.28 + 0.1 * up, 0.08); else pin('land', 0.2 + (t - X.ride) * 1.2, 0.08); }
      else { B.land += dt; if (B.land < 0.62 && has('land')) { const t = B.land; pin('land', t < 0.1 ? 0.2 * t / 0.1 : 0.2 + (t - 0.1) * 1.15, 0.04); } }
      // the powder: he sinks in and comes out again; a trick with half a turn too much lands backwards and he pivots round
      for (let i = 0; i < 2; i++) { B.sinkV += (-B.sink * 150 - B.sinkV * 15) * dt / 2; B.sink = cl(B.sink + B.sinkV * dt / 2, -0.26, 0.06); } if (!A && !st.fall) { B.rev += (0 - B.rev) * ease(B.land < 0.12 ? 1 : 7, dt); yaw += B.rev; }
      if (!yaw && !pit && !rol && !cork && !down && Math.abs(B.sink) < 1e-4) { if (G.rotation.x || G.rotation.y || G.rotation.z || G.position.y) { G.rotation.set(0, 0, 0); G.position.set(0, 0, 0); } return; }
      // turned round his own middle; on the ground the lowest point of him and the board lies in the snow
      G.rotation.set(pit, yaw, rol + cork, st.fall || (A && A.ok === false) ? 'XYZ' : 'YZX'); const v = look.set(0, N.mid, 0).applyEuler(G.rotation); let py = N.mid - v.y; const px = -v.x, pz = -v.z; if (hull) { let lo = 1e9; for (const p of HULL) lo = Math.min(lo, look.set(p[0], p[1], p[2]).applyEuler(G.rotation).y); py = -lo; } G.position.set(px, py + down + (A ? 0 : B.sink), pz);
    },
  };
  reset(); return api;
}
const HULL = [[0.14, 0, 0.74], [-0.14, 0, 0.74], [0.14, 0, -0.74], [-0.14, 0, -0.74], [0, 1.24, 0.1], [0.24, 0.72, 0.16], [-0.24, 0.72, 0.16], [0.24, 0.6, -0.16], [-0.24, 0.6, -0.16], [0, 1.1, -0.12]];
// a trick: { name, spin, flip, cork, clip, rail, railYaw } or the old rows [name, spins, flips, corks, grab]. spin + = to the left, flip + = backwards
const EMPTY = { spin: 0, flip: 0, cork: 0, clip: 'grab_indy' }, KEEP = new Map(), GRABS = { stale: 'stalefish' };
export const trickOf = (t) => { if (!t) return EMPTY; if (KEEP.has(t)) return KEEP.get(t); const o = Array.isArray(t) ? { name: t[0], spin: t[1] || 0, flip: (t[2] || 0) + (t[3] || 0), cork: t[3] || 0, clip: 'grab_' + (GRABS[t[4]] || t[4] || 'indy') } : { ...EMPTY, ...t }; KEEP.set(t, o); return o; };
