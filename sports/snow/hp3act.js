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
import { toyMaterial } from '../toy/toykit.js?v=3';
import { makeAvalanche, makeFire } from '../toy/toysnow.js?v=1';
// (3) angles in degrees, metres, seconds; share = his height as a part of the picture's height (in the hero view: what he really takes up, crouched or stretched); az + = the lens stands on his right, el + = over him; x, y = -1 .. 1.
export const N = {
  tall: 1.3, mid: 0.62,                                    // his height on the board, and his middle over it
  slowV: 9, fastV: 22,                                     // from .. to: the speeds between which the lens opens
  ride: { pt: { fov0: 64, fov1: 77, share: 0.32, el: 6, y: -0.1 }, ls: { fov0: 54, fov1: 68, share: 0.34, el: 6, y: -0.14 } },
  ahead: 0.32, turn: 4.6, slope: 0.88, steep: 0.27, wide: 5, roll: 0.42, rollMax: 12,       // (looks 0.42 s ahead into the bend; lies along the slope; on a steep face he sits lower and the lens opens: the horizon stands high in the picture and the ground falls away under him; leans with him)
  // a question in the air: the lens lets him rise, swings round to his front and sinks from over him (the drop below) to his height; it never stands still
  hero: { pt: { fov: 58, share: [0.35, 0.42], az: [12, 34], el: [24, 2] }, ls: { fov: 48, share: [0.41, 0.47], az: [16, 44], el: [20, 1] }, tau: 2.3, drift: 4.6, in: 0.62, out: 0.75, from: 0.42 },
  rail: { az: [22, 44], el: [13, 5], share: 0.95 },
  over: { az: [16, 40], el: [54, 39], share: 0.78, under: 12 },        // over the railway the lens stands higher: the train runs under his board
  pow: { stop: 0.06, back: 0.8, two: 0.66, up: 5, fov: 14, under: [-17, -21], in: 4.2, out: 0.36, side: 50, swing: [3.8, 1.5] },          // the right answer: the time cracks to a stop, then everything explodes; the lens is thrown back and dives under him: the trick stands against the sky
  big: { share: 0.62, el: 17, az: -14, fov: 70 },          // the big air after its last answer: far back, he turns over the lights
  crash: { az: 24, el: 11, share: 0.42 },
  pipe: { back: 4.6, up: 1.1, side: 0.58, lift: 0.4, share: 0.235, fov: [40, 74], az: [58, -30], el: [-24, 21], tau: 0.95, drift: -3.2, from: 0.8, roll: 7 },   // (between the walls the lens stays low over the flat bottom and looks up at him; in the air it rises beside him until the pipe lies open below)
  lip: 9, low: 0.75, hard: 0.32,                                   // the lens keeps that far from the snow; over a sudden edge it may come down to the second for a blink, so it glides and never jumps
  land: { stop: 0.05, sink: 0.17, dip: 3.0 },
  slam: { end: 2.0 },                                      // (seconds until he rides again: the length of the slam clips)
  hang: { up: 0.3, len: 0.5, tau: 3, burst: 0.14, sway: [4, 3, 3] },   // (a trick clip: pulls up, hangs while the question is open, explodes; the hang is stretched for as long as he thinks, and he sways a little, so it is never a still picture)
  creep: 0.6, first: 0.16,                                 // (a question is over at the latest after 0.6 of the flight, so there is always air left for the trick; the first 0.16 run nearly at full speed: he shoots up before the time sinks)
};
const D = Math.PI / 180, TAU = Math.PI * 2, cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), mix = (a, b, t) => a + (b - a) * t, sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, ang = (a) => Math.atan2(Math.sin(a), Math.cos(a));

// THE TRICKS. Blender E's clips hold the whole turn, this file only sets the time in them: 0 .. 0.3 he pulls up, 0.3 .. 0.8 he hangs there (the question),
// 0.8 .. 2.0 the trick and the look for the landing. fs = to the left, bs = to the right; land = the clip of the landing (after half a turn he comes down backwards).
// The name on the screen is always what he really does.
const TK = Object.fromEntries([['method', 'METHOD'], ['indy', 'INDY'], ['stalefish', 'STALEFISH'], ['japan', 'JAPAN'], ['fs360', '360', 1], ['bs360', 'BACKSIDE 360', -1], ['backflip', 'BACKFLIP'], ['fs540', '540', 1.5, 'land_fs'], ['bs540', 'BACKSIDE 540', -1.5, 'land_bs'], ['fs720', '720', 2], ['bs720', 'BACKSIDE 720', -2], ['fs900', '900', 2.5, 'land_fs'], ['bs900', 'BACKSIDE 900', -2.5, 'land_bs'], ['doublecork', 'DOUBLE CORK 1080', 3, 'land_deep'], ['big', 'DOUBLE CORK 1080', 3, 'land_deep']].map(([k, name, spin = 0, land = 'land']) => [k, { name, spin, clip: 'trick_' + k, land, rail: '' }]));
const RK = [['BOARDSLIDE', 'rail_boardslide'], ['50-50', 'rail_5050'], ['LIPSLIDE', 'rail_lipslide'], ['NOSE PRESS', 'rail_nosepress']].map(([name, rail], i) => ({ name, spin: 0, clip: ['trick_method', 'trick_indy', 'trick_japan', 'trick_stalefish'][i], land: 'land', rail }));   // (clip: for the others, who fly beside the rail)
const TOP = [['bs720', 'fs720', 'backflip', 'fs900'], ['fs900', 'doublecork', 'bs720', 'bs900', 'backflip']], STEPS = [['fs360', 'bs360', 'backflip'], ['fs540', 'backflip', 'bs540'], ['backflip', 'fs720', 'bs540'], ...TOP], WALLS = [['method', 'bs360', 'japan', 'fs360'], ['fs540', 'method', 'bs540', 'stalefish'], ['fs720', 'indy', 'bs540', 'backflip'], ...TOP];   // (over a jump the lens looks up at him from below: there he always turns; a still grab belongs in the pipe, where the lens is beside him)
// the longer the streak, the bigger the trick; n = the number of the question
export const trickAt = (J, streak, n) => (J.big ? TK.big : J.kind === 'rail' ? RK[(n >> 1) % 4] : ((L) => TK[L[n % L.length]])((J.kind === 'pipe' ? WALLS : STEPS)[Math.max(0, Math.min(4, streak | 0))]));
export const trickOf = (t) => (t && t.clip ? t : TK.method);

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
    } else {   // out: down the last wall, one hard carve back to straight ahead; on the flat bottom before the walls end (they end in a cut: higher up he would drop), in the middle again a little later
      let s = h.landS, vq = 0, vs = U, e = 0; while (Math.abs(q) > F * 1.7) { vq = up(q, hh[i], -h.side); row(s, q, vs, vq, 'out', i, 0, 0, 0, Math.hypot(vs, vq)); q += vq * dt; s += vs * dt; }
      const an = Math.atan2(vq, vs), To = 0.62; let A = an, V = Math.hypot(vq, vs); for (; e < To; e += dt) { const g = an * (1 - sm(e / To)), da = g - A; A = g; V += (v1 - V) * dt; vs = V * Math.cos(A); vq = V * Math.sin(A); row(s, q, vs, vq, 'out', i, 0, Math.atan(V * da / dt / G) * 0.72, 0, V); q += vq * dt; s += vs * dt; }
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
    { const l = o.lean, k = 0.25 * sm(Math.abs(l) / 0.25); o.own = air || !l ? 0 : l > 0 ? Math.max(l + ph, -k) : Math.min(l + ph, k); }   // (the wall already tilts him: his own lean is only what is left of it, + = to his right; the carve clips show it)
    xs.crossVectors(nn, f).normalize(); nn.crossVectors(f, xs); mx.makeBasis(xs, nn, f); (o.quat = o.quat || new THREE.Quaternion()).setFromRotationMatrix(mx); eu.setFromQuaternion(o.quat, 'YXZ'); o.head = eu.y; o.pitch = -eu.x; o.roll = eu.z; return o; };
  // the lens never inside a wall: pushes a point back to the free side, m metres from the snow
  const inside = (pos, sHint, m) => { const w = T.toSD(pos.x, pos.z, sHint, 14), gr = T.grow(w.s), h = T.heading(w.s), y0 = T.y(w.s); if (w.s < P.s0 || w.s > P.out || gr < 0.3) return false; let d = w.d, y = pos.y - y0, ch = false; if (y < R && Math.abs(d) > F) { const e = Math.abs(d) - F, l = Math.hypot(e, R - y); if (l > R - m) { const k = (R - m) / l; d = Math.sign(d) * (F + e * k); y = R - (R - y) * k; ch = true; } } else if (y >= R && Math.abs(d) > LD - m && y < LY + m) { const i = Math.abs(d) - LD + m, u = LY + m - y; if (Math.abs(d) < LD) { const e = LD - Math.abs(d), l = Math.hypot(e, Math.max(0, y - LY)); if (y < LY) d = Math.sign(d) * (LD - m); else if (l < m) { const k = m / Math.max(0.05, l); d = Math.sign(d) * (LD - e * k); y = LY + (y - LY) * k; } } else if (i < u) d = Math.sign(d) * (LD - m); else y = LY + m; ch = true; } if (y < m) { y = m; ch = true; } if (ch) { const g = d - w.d; pos.x -= Math.cos(h) * g; pos.z += Math.sin(h) * g; pos.y = y0 + y; } return true; };
  const API = { at, inside, lipQ: Q, hits: lips, secs, length: len, rows, lips: lips.map((l) => l.x0), lands: lips.map((l) => l.x1), sOf: (X) => { const i = find(10, cl(X, 0, len - 1e-6)); return rows[i][1]; }, xOf: (s) => rows[find(1, s)][10], speed: (X) => rows[find(10, cl(X, 0, len - 1e-6))][11], surf: (d) => T.pipeH(d), grow: T.grow, half: LD, wall: LY };
  for (const J of C.jumps || []) if (J.kind === 'pipe') { J.x0 = API.lips[J.hit]; J.x1 = API.lands[J.hit]; }
  return API;
}

// ====================================================================================================================================================
export function makeAct(E, { T, C, low = false }) {
  const THREE = E.THREE, V3 = THREE.Vector3, cam = E.camera, pos = new V3(), look = new V3(), toP = new V3(), toL = new V3(), HID = new Set(), mid = new V3(), _a = {}, calm = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches ? 0.3 : 1;
  const c = { s: 0, yaw: 0, back: 4.6, behind: 0, side: 0 }, M = {}, B = {}, free = { top: 0.2, bottom: 0.78 };   // (c: what the game reads; M: what the camera remembers; B: what his body remembers; free: the part of the picture between question and cards, 0 = the upper edge)
  const PIPE = C && C.pipe && C.pipe.hits ? makePipe(T, C, THREE) : null; if (PIPE) T.pipeLine = PIPE;
  const reset = () => {
    Object.assign(M, { on: false, sd: 1, s0: 1, s1: 1, sk: 1, y: 0, vy: 0, ty: 0, tv: 0, slope: 0, roll: 0, hot: 0, hv: 0, h: 0, ht: 0, hs: 1, h0: 0, lift: 0, amp: 1, kind: 'jump', pp: 0, cr: 0, crS: 0, kick: 0, kk: 0, tr: 0, t: 0, dip: 0, dipV: 0, pow: 9, sh: 0, bg: 0, un: 0, fa: 0, pb: 0, hit: 0, big: 0, last: false, seen: null, lag: 0 });
    Object.assign(B, fresh()); api.owns = false; const w = innerWidth > innerHeight; const big = innerWidth >= 700 && innerHeight >= 560; free.top = big ? 0.25 : w ? 0.19 : 0.2; free.bottom = big ? 0.78 : w ? 0.72 : 0.84; M.ft = free.top; M.fb = free.bottom; };
  // 0 .. 1 over the last 16 m before a lip: he already rises to where the question leaves him free
  const fresh = () => ({ hang: 0, up: 0, h0: 0, tc: null, key: null, part: 0, kind: 'b', sink: 0, sinkV: 0, land: 9, lc: 'land', was: null, fell: false }), LASTPIPE = (((C && C.jumps) || []).filter((J) => J.kind === 'pipe').pop() || {}).id;
  const landed = (b, A, k = 1) => { b.land = 0; b.sinkV -= 1.6 * k; b.lc = !A || A.plain || !A.J ? 'land' : trickOf(A.trick).land; if (A && A.J && A.J.kind === 'rail') b.lc = 'land'; };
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
    for (const x of best) if (x[1]) L.push({ b: o, p: x[1], m: 0.02 }); });
    // the board: its four corners on its own joint (a slide clip carries it half a metre along)
    let bo = null; G.traverse((o) => { if (!bo && o.name === 'Board') bo = o; }); if (bo) { const inv = new THREE.Matrix4().copy(bo.matrixWorld).invert(), mx = new THREE.Matrix4(), v = new V3(), box = new THREE.Box3(); G.traverse((o) => { if (!o.isMesh) return; const A = o.geometry.attributes, P = A.position, j = o.isSkinnedMesh ? o.skeleton.bones.indexOf(bo) : -1; if (o.isSkinnedMesh) { if (j < 0) return; mx.multiplyMatrices(o.skeleton.boneInverses[j], o.bindMatrix); } else { let q = o; while (q && q !== bo) q = q.parent; if (!q) return; mx.multiplyMatrices(inv, o.matrixWorld); }
      for (let i = 0; i < P.count; i++) { if (o.isSkinnedMesh) { let w = 0; for (let k = 0; k < 4; k++) if (A.skinIndex.getComponent(i, k) === j) w += A.skinWeight.getComponent(i, k); if (w < 0.7) continue; } box.expandByPoint(v.fromBufferAttribute(P, i).applyMatrix4(mx)); } });
      if (!box.isEmpty()) { const S = box.getSize(new V3()).toArray(), thin = S.indexOf(Math.min(...S)), a = (thin + 1) % 3, b = (thin + 2) % 3, lo = box.min.toArray(), hi = box.max.toArray(); for (const i of [0, 1]) for (const k of [0, 1]) { const q = [0, 0, 0]; q[thin] = (lo[thin] + hi[thin]) / 2; q[a] = i ? hi[a] : lo[a]; q[b] = k ? hi[b] : lo[b]; L.push({ b: bo, p: new V3(...q), m: 0.02 }); } L.board = bo; let hip = null; G.traverse((o) => { if (o.isBone && /Hips$/.test(o.name)) hip = o; }); L.axis = new V3().setComponent(thin, hip && hip.getWorldPosition(new V3()).applyMatrix4(inv).getComponent(thin) < (lo[thin] + hi[thin]) / 2 ? -1 : 1); } } return L; };

  // how much room he really takes in the picture, crouched or stretched, however he is turned: his outline seen along (yaw, el): the middle (x, y) and the size (w, h) in metres round his middle, softly followed
  const O = { x: 0, y: 0, w: 1, h: 1, on: false }, O2 = { x: 0, y: 0, w: 1, h: 1, on: false }, _p = new V3(), _q = new V3(), outline = (yaw, el, kk, O_ = O) => { const O = O_;
    const G = B.G; let x0 = -0.4, x1 = 0.4, y0 = -0.6, y1 = 0.6; if (G) { G.updateWorldMatrix(true, false); x0 = y0 = 9; x1 = y1 = -9; const cy = Math.cos(yaw), sy = Math.sin(yaw), ce = Math.cos(el), se = Math.sin(el); let bone = null; for (let i = B.J.board ? 4 : 0; i < 4 + B.J.length; i++) { const p = HULL[i], b = i > 3 && B.J[i - 4]; if (b) { if (b.b !== bone) { bone = b.b; bone.updateWorldMatrix(true, false); } _p.copy(b.p).applyMatrix4(bone.matrixWorld); } else _p.set(p[0], p[1], p[2]).applyMatrix4(G.matrixWorld); _p.sub(mid); const x = -_p.x * cy + _p.z * sy, f = _p.x * sy + _p.z * cy, y = _p.y * ce + f * se; const m = b ? b.m : 0.02; x0 = Math.min(x0, x - m); x1 = Math.max(x1, x + m); y0 = Math.min(y0, y - m); y1 = Math.max(y1, y + m); } }
    const k = O.on ? kk : 1; O.on = true; O.x += ((x0 + x1) / 2 - O.x) * k; O.y += ((y0 + y1) / 2 - O.y) * k; O.w += (x1 - x0 - O.w) * (x1 - x0 > O.w ? Math.min(1, k * 2) : k); O.h += (y1 - y0 - O.h) * (y1 - y0 > O.h ? Math.min(1, k * 2) : k); return O; };

  const api = { cheer: null, N, M, B, pipe: PIPE, view: null, alone: false, hum: 0, solids: null, owns: false, free, reset,
    off() { cam.up.set(0, 1, 0); M.on = false; },
    // the flight's slow motion: he shoots off the lip, then the time sinks; at the latest at u1 of the flight his time is over
    slow(st, left, u1 = N.creep) { const A = st.air || st.rail; if (!A) return 1; const F = A.T || A.f.T, k = cl((u1 - A.u) * F / Math.max(0.05, left), 0.02, 1), a = A.u0 || 0; return A.u - a < N.first * (A === st.rail ? 0.6 : 1) ? Math.max(k, 0.62) : k; },
    on(name, A) {
      const big = A && A.J && A.J.kind === 'big', J = A && A.J;
      if (name === 'takeoff' || name === 'rail') { M.kick = Math.max(M.kick, 6); hurt(name === 'rail' ? 0.45 : 0.25); if (J) { M.ht = 1e-6; M.hs = 0; M.seen = null; M.big = big ? 1 : 0; M.last = false; M.kind = name === 'rail' ? 'rail' : J.kind || 'jump'; } }
      else if (name === 'answer') { M.pow = 0; if (A && A.ok) { M.kick = N.pow.fov; M.last = !A.more; } else { M.kick = -4; hurt(0.35); if (A && A.side && M.kind === 'rail') M.hs = Math.sign(A.side); } }
      else if (name === 'land' || name === 'off') { const k = big ? 1.3 : J ? 1 : 0.6; hurt(big ? 0.9 : J ? 0.68 : 0.4); M.dipV -= N.land.dip * k; M.hit = J ? N.land.stop : 0; M.kick = Math.min(M.kick, -5 * k); M.lag = 0.35 * k; landed(B, A, k); if (J && !A.plain && api.cheer) api.cheer(big || A.J.id === LASTPIPE ? 1 : 0.6); }
      else if (name === 'slam') { hurt(1); M.dipV -= 4.2; M.hit = N.land.stop + 0.03; M.kick = -7; M.crS = 1; M.cd = M.hs || 1; B.land = 9; }
      else if (name === 'up') { M.crS = 0; M.kick = 6; B.land = 9; } else if (name === 'bump') { hurt(0.55); M.dipV -= 1.6; } else if (name === 'boost') { M.kick = Math.max(M.kick, 7); M.lag = -0.3; } else if (name === 'boom') { hurt(0.9 * (A ?? 1)); M.dipV -= 2 * (A ?? 1); }
    },
    get M() { return M; }, get O() { return O; },   // (for tests)
    // (whoever is hidden in the air, in a tumble or in a moment's view stays hidden until it is over: he never flickers. Known by his own place vector, so always hand over the same one)
    covers(p) { const on = M.h > 0.06 || M.ht > 0 || M.crS > 0 || M.vw > 0.5; if (!on) HID.clear(); else if (HID.has(p)) return true; const c = api.coversNow(p); if (c && on) HID.add(p); return c; },
    coversNow(p) { if (M.vw > 0.5 && api.alone) return true; if (M.vw > 0.5 && Math.hypot(p.x - cam.position.x, p.y + 0.6 - cam.position.y, p.z - cam.position.z) < mid.distanceTo(cam.position) + 0.6) return true;   // (a moment's view: nobody stands between him and the lens)
      if (M.h > 0.06 || M.ht > 0 || M.crS > 0) { _p.set(p.x, p.y + 0.6, p.z); const far = _p.distanceTo(cam.position); _p.project(cam); if (_p.z < 1 && Math.abs(_p.x) - 0.5 / (far * Math.tan(cam.fov * D / 2) * Math.max(0.2, cam.aspect || 1)) < 0.5) return true; }
      if (M.h > 0.25) { const a = _p.copy(mid).sub(pos), da = a.length(), b = _q.set(p.x - pos.x, p.y + 0.6 - pos.y, p.z - pos.z), db = b.length(); if (db < 0.5 || a.dot(b) / (da * db) > Math.cos(Math.min(1.4, Math.atan(0.95 / da) + Math.atan(0.8 / db)))) return true; }   // (while a question is up nobody stands in front of him, beside his board or behind him in the picture, however far away)
      if (Math.hypot(p.x - pos.x, p.z - pos.z) < 2.3 && Math.abs(p.y - pos.y) < 2.4) return true; const ax = pos.x, az = pos.z, bx = M.px - ax, bz = M.pz - az, l = bx * bx + bz * bz || 1, t = ((p.x - ax) * bx + (p.z - az) * bz) / l; if (t < 0 || t > (M.h > 0.25 ? 1.5 : 0.9)) return false; const o = Math.hypot(ax + bx * t - p.x, az + bz * t - p.z); return o < (M.h > 0.25 ? 0.95 + 1.6 * Math.max(0, 1 - t) : 0.7); },   // (while a question is up nobody is in front of him or right behind him either: he hangs there alone)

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
      { const l = A || st.fall ? 0 : pip ? pip.own || 0 : st.lean || 0, h = T.heading(st.s); M.ln = first ? l : (M.ln || 0) + (l - (M.ln || 0)) * k(8); const w = Math.sin(M.ln) * N.mid; mid.set(P.x - Math.cos(h) * w, P.y + N.mid * Math.cos(M.ln), P.z + Math.sin(h) * w); } if (pip) mid.set(-Math.sin(M.ln) * N.mid, N.mid * Math.cos(M.ln), 0).applyQuaternion(pip.quat).add(P);

      // ---- RIDE: low, close, wide, along the slope ----
      const sl = Math.max(0, M.slope), stp = sm((sl / D - 14) / 20), fr = cl(mix(R.fov0, R.fov1, M.hot * calm + (1 - calm) * 0.2) + N.wide * stp * calm + M.kk * calm, 46, 88), near = lipNear(st.s); let v = { yaw: c.yaw, el: (R.el + N.lip * near) * D + M.slope * N.slope, dist: N.tall / (R.share * (1 - (pt ? 0.2 : 0.3) * near) * 2 * Math.tan(fr * D / 2)) * (1 - M.lg * 0.45), fov: fr, x: 0, y: R.y - N.steep * stp + near * (pt ? 0.06 : 0.22), roll: M.roll, dy: (M.y - P.y) + M.dip * 0.1 };
      const blend = (w, o) => { if (w <= 0) return; v = { yaw: v.yaw + ang(o.yaw - v.yaw) * w, el: mix(v.el, o.el, w), dist: Math.exp(mix(Math.log(v.dist), Math.log(o.dist), w)), fov: mix(v.fov, o.fov, w), x: mix(v.x, o.x || 0, w), y: mix(v.y, o.y, w), roll: mix(v.roll, o.roll || 0, w), dy: mix(v.dy, o.dy || 0, w) }; };
      const distOf = (share, fov) => N.tall / (share * 2 * Math.tan(fov * D / 2)), h0 = T.heading(st.s);

      // ---- PIPE: the lens low over the flat bottom, he shoots up the wall ----
      M.pp += ((pip ? 1 : 0) - M.pp) * k(pip ? 3.2 : 2.4); if (first) M.pp = pip ? 1 : 0;
      if (M.pp > 0.001) { const X = N.pipe, y = P.y - T.y(st.s), dn = st.d || 0, a = Math.hypot(X.back, 0.001), dL = dn * X.side, up = (PIPE ? PIPE.surf(dL) * PIPE.grow(st.s) : 0) * 0.55 + X.up + X.lift * Math.max(0, y); T.pos(st.s - a, dL, _a); look.set(mid.x - _a.x, mid.y - (T.y(st.s - a) + up), mid.z - _a.z); const di = look.length(), fv = cl(2 * Math.atan(N.tall / (2 * X.share * di)) / D, X.fov[0], X.fov[1] - 4 + M.kk) * (pt ? 1 : 0.86); blend(sm(M.pp), { yaw: Math.atan2(look.x, look.z), el: -Math.asin(look.y / di), dist: di, fov: fv, y: pt ? -0.02 : -0.03, roll: M.roll * 0.6 - Math.sign(dn) * X.roll * D * sm(Math.abs(dn) / 9) * calm, dy: M.dip * 0.08 }); }

      // ---- CRASH: a little from the side, so the roll is seen ----
      M.cr += (M.crS - M.cr) * k(M.crS ? 5 : 2.4); if (M.cr > 0.002) { const X = N.crash, yw = c.yaw + (M.cd || 1) * X.az * D, ev = X.el * D + M.slope * N.slope * 0.8, o = outline(yw, ev, k(14), O2), th = Math.tan(fr * D / 2), di = Math.max(distOf(X.share, fr), o.w / (0.84 * 2 * th * asp)), tn = di * th; blend(sm(M.cr) * (1 - 0.5 * sm(M.pp)), { yaw: yw, el: ev, dist: di, fov: fr, x: -o.x / (tn * asp), y: v.y * 0.6 - o.y / tn, roll: 0, dy: v.dy * 0.4 }); } else O2.on = false;

      // ---- HERO: he hangs in the air and the question is up ----
      if (M.ht > 0) { M.ht += rdt; if (!M.hs && A) { M.H = heroOf(M.kind); if (A.J && A.J.void && A.J.void.kind === 'railway') M.H = { ...M.H, ...N.over, share: M.H.share.map((x) => x * N.over.share) }; M.hs = M.kind === 'pipe' ? -(Math.sign(st.d) || 1) : pickSide(st, others, M.H); if (M.kind === 'pipe') M.amp = 1; M.sd = M.s0 = M.s1 = M.hs; } if (q && M.ht > 0.3 && M.seen !== q) { measure(); M.seen = q; } M.ft += (free.top - M.ft) * k(7); M.fb += (free.bottom - M.fb) * k(7); const left = A ? (1 - A.u) * (A.T || A.f.T) : 0; if (!A || (M.last || A.ok === false ? left < (M.kind === 'pipe' ? N.pipe.from : N.hero.from) : false)) M.ht = 0; }
      M.hv = M.ht > 0 ? Math.min(1, M.hv + rdt / N.hero.in) : Math.max(0, M.hv - rdt / N.hero.out); if (first) M.hv = 0; const h = M.h = sm(M.hv); if (M.ht > 0) M.dr = M.ht; else if (h === 0) M.dr = 0;
      if (h > 0) { if (M.s1 !== M.hs) { M.s0 = M.sd; M.s1 = M.hs; M.sk = 0; } M.sk = Math.min(1, M.sk + rdt / 0.7); M.sd = mix(M.s0, M.s1, sm(M.sk)); const H = M.H, t = Math.max(0, M.dr - 0.2), sd = M.sd || 1, pb = M.pb, bg = M.bg += ((M.big && M.last ? pb : 0) - M.bg) * k(5.5); let sh = along(H, 'share', t) * mix(1, M.big && !M.last ? N.pow.two : N.pow.back, pb); sh = Math.min(sh, (pt ? 0.78 : 0.68) * (M.fb - M.ft)); sh = mix(sh, H.share[0] * N.big.share, bg); M.un += ((A && A.ok && M.kind !== 'rail' && M.kind !== 'pipe' && !q && (1 - A.u) * (A.T || A.f.T) > N.pow.out ? 1 - bg : 0) - M.un) * k(N.pow.in); const fv = mix(H.fov, N.big.fov * (pt ? 1 : 0.84), bg) + M.kk * 0.7 * calm, az = sd * M.amp * (along(H, 'az', t, (H.drift ?? N.hero.drift) * calm) + N.big.az * bg) * (M.kind === 'pipe' && M.last ? 1 - 0.85 * sm(M.pow / 0.85) : 1);
        // (a grab can turn the underside of the board flat to the lens and he is gone behind it: then the lens swings out to his side. Measured from where it would stand without the swing, so it never chases itself)
        let fa = 0; if (B.G && B.J.board && A && A.ok && !q && M.kind !== 'rail' && M.kind !== 'pipe') { B.J.board.updateWorldMatrix(true, false); _q.copy(B.J.axis).transformDirection(B.J.board.matrixWorld); const U = (H.under ?? (pt ? N.pow.under[1] : N.pow.under[0])) * D, y0 = h0 + az * D; fa = sm((Math.sin(y0) * Math.cos(U) * _q.x - Math.sin(U) * _q.y + Math.cos(y0) * Math.cos(U) * _q.z - 0.55) / 0.35) * (1 - bg); } M.fa += (fa - M.fa) * k(N.pow.swing[fa > M.fa ? 0 : 1]);
        const yw = h0 + (az + sd * N.pow.side * M.fa) * D, ev = mix((along(H, 'el', t, M.kind === 'pipe' ? 0.5 : -0.5) + N.pow.up * pb * (1 - M.un) + N.big.el * bg), H.under ?? (pt ? N.pow.under[1] : N.pow.under[0]), M.un * M.un * (3 - 2 * M.un)) * D, o = outline(yw, ev, k(q ? 5 : M.big && !M.last ? 10 : M.kind === 'rail' ? 9 : 3.5)), tn = 2 * Math.tan(fv * D / 2), di = Math.max(Math.max(0.8, o.h) / (sh * tn), o.w / (0.78 * tn * asp)), vy = v.y; blend(h, { yaw: yw, el: ev, dist: di, fov: fv, x: (pt ? 0 : -sd * 0.06) - o.x / (di * tn / 2 * asp), y: 1 - (M.ft + M.fb) - o.y / (di * tn / 2), roll: calm * (sd * -2.5 * Math.sin(t * 0.55) + (M.kind === 'pipe' ? -Math.sign(st.d) * 4 : 0) + pb * sd * 2) * D, dy: 0 }); if (q || M.hv < 1) { const e = sm(M.hv * 2); if (M.ht > 0 && e > h) v.y = mix(vy, 1 - (M.ft + M.fb) - o.y / (di * tn / 2), e); } } else O.on = false;

      // ---- a moment's view (helicopter, avalanche, train), never over a question ----
      const W = api.view, w = W ? cl(W.w, 0, 1) * (1 - h) : 0; M.vw = w; if (w > 0) blend(w, { yaw: (W.yaw != null ? W.yaw : c.yaw) + (W.az || 0) * D, el: W.el * D + (W.level ? 0 : M.slope * N.slope * Math.cos((W.az || 0) * D)), dist: distOf(pt ? W.share : W.ls || W.share * 1.12, W.fov ? W.fov * (pt ? 1 : 0.84) : v.fov), fov: W.fov ? W.fov * (pt ? 1 : 0.84) : v.fov, x: W.x || 0, y: W.y ?? v.y, roll: (W.roll || 0) * D, dy: v.dy * 0.5 });

      // ---- where the lens stands ----
      dirTo(v.yaw, v.el, look); pos.set(mid.x, mid.y + v.dy, mid.z).addScaledVector(look, -v.dist);
      if (!(PIPE && (pip || M.pp > 0.3) && PIPE.inside(pos, st.s, 0.8)) || M.pp < 0.3) { const Q = T.toSD(pos.x, pos.z, st.s, 16), flo = (s, d) => (T.inVoid(s) && h > 0.4 ? T.y(s) - 16 * (1 - Math.min(1, M.un * 1.4)) : Math.max(Math.abs(d) < T.hw(s) + 0.3 ? T.ride(s, d) : -1e9, T.ground(s, d))); let fl = flo(Q.s, Q.d); if (M.un > 0.01) for (const f of [0.2, 0.4, 0.6, 0.8]) { const g = flo(mix(Q.s, st.s, f), mix(Q.d, st.d || 0, f)); if (g > -1e8) fl = Math.max(fl, (g - (P.y - 0.1) * f) / (1 - f) - N.low); } fl += N.low; const up = Math.max(0, fl - pos.y); M.lift = first ? up : M.lift + (up - M.lift) * ease(up > M.lift ? 13 : 4, rdt); pos.y += Math.max(M.lift, up - N.low + N.hard); } else M.lift = 0;
      // ---- the way it looks: he is exactly at (x, y) of the picture; dy lets him bob a little ----
      const tv = Math.tan(v.fov * D / 2), bob = cl((P.y - M.y) * 0.05 - M.dip * 0.035, -0.07, 0.07) * (1 - h), dx = mid.x - pos.x, dy = mid.y - pos.y, dz = mid.z - pos.z, hd = Math.hypot(dx, dz) || 1e-6, yN = v.y + bob; let vy = Math.atan2(dx, dz) + Math.atan(v.x * tv * asp), vp = Math.atan2(dy, hd) - Math.atan(yN * tv);
      // ---- the shake: soft waves; a hit dies away in a quarter of a second, the snow hums all the time, a question is calm ----
      if (E.shakeA > 0) { hurt(Math.min(1, E.shakeA * 1.1)); E.shakeA = 0; } M.tr = Math.max(0, M.tr - rdt * (M.tr > 0.5 ? 3.2 : 2.2)); const quiet = q ? 0 : 1, hum = (q ? 0 : (api.hum || 0) * 0.34 * D) + (A || st.fin || (pip && pip.seg === 'air') ? 0 : (0.05 + 0.24 * M.hot) * D * quiet * (st.wood ? 1.6 : 1)), sh = M.sh += (M.tr * M.tr * 2.6 * D * (q ? 0.35 : 1) - M.sh) * ease(38, rdt), t = M.t; let ro = v.roll;
      vp += calm * (hum * (Math.sin(t * 71) * 0.6 + Math.sin(t * 113 + 1) * 0.4) + sh * (Math.sin(t * 58) * 0.7 + Math.sin(t * 91 + 2) * 0.3)); vy += calm * (hum * 0.5 * Math.sin(t * 83 + 3) + sh * 0.6 * Math.sin(t * 67 + 4)); ro += calm * (hum * 0.6 * Math.sin(t * 61 + 5) + sh * 0.9 * Math.sin(t * 49 + 6));
      const cp = Math.cos(vp); look.set(pos.x + Math.sin(vy) * cp * 10, pos.y + Math.sin(vp) * 10, pos.z + Math.cos(vy) * cp * 10); cam.up.set(-Math.cos(vy) * Math.sin(ro), Math.cos(ro), Math.sin(vy) * Math.sin(ro));   // (+ leans to the right, as he does)
      /* (the engine keeps both vectors and reads them after the frame: never hand it one that is used again) */ E.cam(toP.copy(pos), toL.copy(look), 1e4, pt ? v.fov : v.fov / 0.78); if (Math.abs(cam.fov - v.fov) > 1e-3) { cam.fov = v.fov; if (cam.updateProjectionMatrix) cam.updateProjectionMatrix(); } cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld(); E.focusAt = P; E.focus = v.dist;
      const az = ang(v.yaw - c.yaw); c.s = st.s; c.back = Math.max(2, v.dist * Math.cos(v.el) * Math.cos(az)); c.side = az; c.view = vy; c.behind = Math.abs(ang(vy - c.yaw)) + Math.atan(tv * asp) > 1.6 ? 34 : 0; c.dist = v.dist; return c;
    },

    // ================================================================ HIS BODY ================================================================
    // R = { root, body (a group in it, its origin between the bindings), acts, cur, play(name, fade, speed) }. The clips hold every turn; this file says which one runs and where in it he is
    body(st, R, dt, rdt) { if (B.G !== R.body) { B.G = R.body; B.J = marks(R.body); } api.owns = false; api.pose(B, st, R, dt, rdt, true); },
    // the same for somebody else: his answer, his landing and his slam are read from his state
    bodyOf(st, R, dt, rdt) { const b = R.act3 || (R.act3 = fresh()), A = st.air || st.rail, own = api.owns; if (!A && b.was && !st.fall) landed(b, b.was); if (A || st.fall) b.land = 9; b.was = A || null; api.pose(b, st, R, dt, rdt, false); api.owns = own; },
    pose(B, st, R, dt, rdt, me) {
      const A = st.air || st.rail, J = A && A.J, G = R.body, H = N.hang, len = (n) => R.acts[n].getClip().duration; let sway = 0;
      const pin = (n, t, fade = 0.12) => { const a = R.acts[n]; if (!a) return false; if (R.cur !== n) R.play(n, fade * Math.max(0.12, E.timeScale ?? 1), 0); a.timeScale = 0; a.paused = false; a.time = cl(t, 0, a.getClip().duration - 0.002); api.owns = true; return true; };
      const fly = (fade = 0.15) => { if (R.cur !== 'air') R.play('air', fade * Math.max(0.12, E.timeScale ?? 1), 1); };
      if (J && !st.fall) { const X = trickOf(A.trick), f = A.f, slide = J.kind === 'rail' && f.mode && f.b > 0 && f.mode((f.a + f.b) / 2) === 'rail', second = !!A.half, two = !!J.big && !!R.acts[X.clip] && len(X.clip) > 3, clip = R.acts[X.clip] ? X.clip : 'trick_method';
        if (B.key !== A || B.part !== second) { if (B.key !== A) B.tc = null; B.key = A; B.part = second; B.hang = 0; B.up = 0; B.h0 = 0; B.down = false; }
        // the parts of the clip: from .. to = the hang, the trick starts at go and is over at end
        const [from, go, end] = two ? (second ? [1.7, 2.2, 3.4] : [0.3, 0.8, 1.7]) : [0.3, 0.8, 2], ok = A.ok ?? (!me && A.more ? true : null), u0 = Math.max(A.liftU || 0, second ? 0.5 : 0), u1 = A.more ? 0.5 : slide && ok ? f.b : 1, w = cl((A.u - u0) / Math.max(0.02, u1 - u0), 0, 1);
        if (A.plain) fly();
        else if (ok == null) {   // he waits for the word
          B.hang += rdt; if (slide) { if (A.u < f.a) fly(); else pin('rail_wait', (B.hang * 0.7) % 2, 0.14); }
          else { if (!second && B.up < H.up) { B.up += Math.max(dt, rdt * 0.5); B.h0 = B.hang; B.tc = Math.min(H.up, B.up); } else B.tc = from + H.len * (1 - Math.exp(-(B.hang - B.h0) / H.tau)); pin(clip, B.tc, second ? 0.2 : 0.1); sway = sm(B.hang / 0.7); } }
        else if (ok) {
          if (slide) { if (A.u <= f.b) pin(X.rail || 'rail_boardslide', len(X.rail || 'rail_boardslide') * w, 0.08); else { const t = (A.u - f.b) * f.T; if (t < 0.24) pin('pop', t, 0.06); else fly(); } }
          else if (!me && A.u < u0) pin(clip, second ? from + H.len * (A.u - 0.5) / Math.max(0.01, u0 - 0.5) : H.up * A.u / u0, 0.1);   // (the others know it at the lip)
          else { const tc = B.tc ?? (me ? go - H.len * 0.5 : second ? go : from); pin(clip, go + (end - go) * w - (go - tc) * (1 - sm(w / H.burst)), 0.08); sway = me ? 1 - sm(w / 0.2) : 0; } }
        else if (A.more) { pin('wobble', len('wobble') * w, 0.1); B.tc = null; }   // (the first of the two in the big air: he rows with his arms and catches himself)
        else { if (!B.down) { B.down = true; B.kind = B.kind === 'a' ? 'b' : 'a'; } pin('slam_air_' + B.kind, len('slam_air_a') * w, 0.12); } }
      else if (st.fall) pin('slam_' + B.kind, st.fall.t * len('slam_a') / N.slam.end, 0.05);
      else { B.key = null; B.land += dt; const n = R.acts[B.lc] ? B.lc : 'land', d = len(n), p = st.pipe; if (B.land < d || (B.land < d + 0.2 && R.cur === n && !p)) pin(n, B.land, 0.04);
        // between the walls he pumps: deep over the flat bottom, long on the wall; the last quarter of a second before the lip he pops
        else if (p && p.seg !== 'out' && p.seg !== 'in') { const z = cl(p.q * (Math.sign(p.vq) || 1) / PIPE.lipQ, -1, 1), t = p.seg === 'up' ? (1 - z) * PIPE.lipQ / Math.max(3, Math.abs(p.vq)) : 9; if (t < 0.24) pin('pop', 0.24 - t, 0.08); else pin('pump', z < 0 ? 1 + 0.5 * z : 0.5 * z, 0.16); } }
      // the powder: he sinks in and comes out again
      for (let i = 0; i < 2; i++) { B.sinkV += (-B.sink * 150 - B.sinkV * 15) * dt / 2; B.sink = cl(B.sink + B.sinkV * dt / 2, -0.12, 0.05); }
      const y = A || st.fall ? 0 : B.sink * (st.pipe ? 0.25 : 1);   /* (the pipe is hard snow) */ if (sway < 1e-3 && Math.abs(y) < 1e-4) { if (G.rotation.x || G.rotation.y || G.rotation.z || G.position.y) { G.rotation.set(0, 0, 0); G.position.set(0, 0, 0); } return; }
      const t = B.hang; G.rotation.set(H.sway[1] * D * sway * Math.sin(t * 0.9 + 0.6), H.sway[0] * D * sway * Math.sin(t * 1.25), H.sway[2] * D * sway * Math.sin(t * 0.7), 'YZX'); const v = look.set(0, N.mid, 0).applyEuler(G.rotation); G.position.set(-v.x, N.mid - v.y + y, -v.z);   // (round his own middle)
    },
  };
  reset(); return api;
}
const HULL = [[0.14, 0, 0.74], [-0.14, 0, 0.74], [0.14, 0, -0.74], [-0.14, 0, -0.74], [0, 1.24, 0.1], [0.24, 0.72, 0.16], [-0.24, 0.72, 0.16], [0.24, 0.6, -0.16], [-0.24, 0.6, -0.16], [0, 1.1, -0.12]];

// ====================================================================================================================================================
// THE FOUR BIG MOMENTS: the drop from the helicopter, the avalanche behind them, the red train under him, the big air. They look dangerous and never touch
// him, whatever he answers: everything here is only drawn. Where he rides, how fast and how high comes from the course alone; the moments look where he is
// and follow. A view of theirs never stands over a question: as soon as he is in the air for a word, the lens is his alone.
//   MOM = await makeMoments(E, { T, C, act, FX, snd, low, find })     find(name) = a piece of the world by its name, or null
//   MOM.reset() · MOM.count(t) in 3-2-1 · MOM.go() at GO · MOM.update({ st, phase, others }, dt, rdt) every frame before the camera · MOM.slow = how fast the time may go now
// The avalanche, the fire and the fireworks are Coder 3's (toysnow.js); this file says where they are, how big, and when.
export const BIG = {
  heli: { hold: 0.8, swing: 1.5, slow: 0.55, view: { az: 150, el: 5, share: 0.23, ls: 0.3, fov: 60, y: -0.12 } },
  // look = [from s, latest s, seconds]: the lens is in front of him for a moment and looks back: he, and the white wall over him. A clean cut there and back
  // big = how high it stands; the second time he is alone with it (the others are not drawn, the cut hides that)
  // near = metres between him and the wall while the lens looks back (at the cut, at its end)
  ava: { look: [[44, 90, 2.0], [463, 488, 1.5]], near: [[17, 13.5], [19, 15.5]], wide: 36, big: [1.45, 1.75], slow: 0.45, view: { az: 168, drift: -16, el: 6, share: 0.2, ls: 0.27, fov: 70, y: -0.42 }, side: { from: 566, to: 604, secs: 1.7, slow: 0.6, view: { az: -44, el: 17, share: 0.18, ls: 0.24, fov: 72, y: -0.2 } },
    // wing = on the great face one arm of it overtakes him on his left (from .. to), then turns away into the side gully, long before the question
    wing: { from: 58, to: 110, wide: 8, big: 0.95, d: 13 } },
  train: { horn: 66, hum: 34 },
  air: { slow: 0.4 },
};
export async function makeMoments(E, { T, C, act, FX, snd = {}, low = false, find = () => null, world = null, mountain = null }) {
  const all = () => (typeof window !== 'undefined' && window.HP3) || {}, slabs = () => { const m = mountain || all().MT, B = m && m.slabs; if (B && B.front && !B.beat) { const f = B.front; B.beat = true; B.front = () => f(S.crk || 0); } return B; };   // (how far the crack has run comes from here, on the beat; which plate bursts out, and when, stays with hp3mountain.js: never under a board) act.cheer = (k) => { const w = world || all().W; if (w && w.arena && w.arena.cheer) w.arena.cheer(k); };
  const THREE = E.THREE, V3 = THREE.Vector3, MO = C.moments || {}, root = new THREE.Group(), p = {}, _v = new V3(), _w = new V3(), _q = new THREE.Quaternion(), _e = new THREE.Euler(0, 0, 0, 'YXZ'), _m = new THREE.Matrix4(), _c = new THREE.Color(), ZERO = new THREE.Matrix4().makeScale(0, 0, 0), S = {}, calm = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches ? 0.35 : 1; root.name = 'Moments'; E.scene.add(root);
  const rnd = ((a) => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; })(505);
  const top = (s, d) => (T.inVoid(s) ? T.y(s) - 5 : Math.max(T.ground(s, d), Math.abs(d) < T.hw(s) + 0.2 ? T.ride(s, d) : -1e9)), put = (s, d, up, out) => { T.pos(s, d, p); return out.set(p.x, top(s, d) + up, p.z); };
  const WHITE = [0xffffff, 0xf0f5ff, 0xdde7fb], puff = (at, k) => { if (FX.powder) FX.powder(at, k); else FX.dust(at, k, WHITE); };

  // ---------- sounds: Coder 3's own when they are there (avalanche, heli, train, horn, crack, boom), else these, made of the noise that is already loaded ----------
  const ok = () => snd.ctx && snd.nodes && snd.nodes.b && snd.nodes.fx, LOOP = {}, KIND = { avalanche: ['pink', 'lowpass', 170, 0], heli: ['pink', 'lowpass', 320, 11], train: ['pink', 'bandpass', 300, 5.5] };
  const loop = (n, k) => { if (snd[n]) { snd[n](k); return; } if (!ok() || (!LOOP[n] && k < 0.01)) return; const A = snd.ctx, N = snd.nodes, [b, type, f, wob] = KIND[n]; let L = LOOP[n]; if (!L) { const s = A.createBufferSource(), fl = A.createBiquadFilter(), g = A.createGain(), g2 = A.createGain(); s.buffer = N.b[b]; s.loop = true; fl.type = type; fl.frequency.value = f; g.gain.value = 0; s.connect(fl); fl.connect(g2); g2.connect(g); g.connect(N.fx); if (wob) { const o = A.createOscillator(), og = A.createGain(); o.frequency.value = wob; og.gain.value = 0.45; g2.gain.value = 0.55; o.connect(og); og.connect(g2.gain); o.start(); } s.start(); L = LOOP[n] = { g, v: 0 }; } if (Math.abs(L.v - k) > 0.01) { L.v = k; L.g.gain.setTargetAtTime(k, A.currentTime, 0.12); } };
  const noise = (b, type, f0, f1, dur, vol, at = 0) => { if (!ok()) return; const A = snd.ctx, N = snd.nodes, t = A.currentTime + at, s = A.createBufferSource(), f = A.createBiquadFilter(), g = A.createGain(); s.buffer = N.b[b]; f.type = type; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(Math.max(40, f1), t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); s.connect(f); f.connect(g); g.connect(N.fx); s.start(t, Math.random()); s.stop(t + dur + 0.03); };
  const tone = (type, f0, f1, dur, vol, at = 0) => { if (!ok()) return; const A = snd.ctx, t = A.currentTime + at, o = A.createOscillator(), g = A.createGain(), f = A.createBiquadFilter(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur); f.type = 'lowpass'; f.frequency.value = 1100; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + 0.03); g.gain.setValueAtTime(vol, t + dur * 0.7); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(f); f.connect(g); g.connect(snd.nodes.fx); o.start(t); o.stop(t + dur + 0.03); };
  const say = (n, k = 1) => { try { if (snd[n]) { snd[n](k); return; } if (n === 'crack') { noise('white', 'bandpass', 2300, 500, 0.16, 0.5 * k); noise('white', 'lowpass', 900, 90, 0.7, 0.6 * k, 0.06); } else if (n === 'boom') { tone('sine', 82, 30, 0.7, 0.9 * k); noise('pink', 'lowpass', 700, 70, 0.8, 0.7 * k); } else if (n === 'horn') { for (const f of [311, 392]) { tone('sawtooth', f, f * 0.995, 0.45, 0.09 * k); tone('sawtooth', f, f * 0.98, 0.9, 0.1 * k, 0.55); } } else if (n === 'whoosh') noise('pink', 'bandpass', 300, 2400, 0.5, 0.5 * k); else if (n === 'rocket') { noise('white', 'bandpass', 500, 3000, 0.5, 0.12 * k); noise('white', 'lowpass', 3000, 200, 0.7, 0.5 * k, 0.5); } } catch (e) { /* no sound */ } };

  // ---------- small shapes ----------
  const lumpy = (det, dent) => { const g = new THREE.IcosahedronGeometry(1, det), P = g.attributes.position, h = (x, y, z) => { const s = Math.sin(x * 12.99 + y * 78.23 + z * 37.72) * 43758.5; return s - Math.floor(s); }; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), k = 1 - dent * h(Math.round(x * 50) / 50, Math.round(y * 50) / 50, Math.round(z * 50) / 50); P.setXYZ(i, x * k, y * k, z * k); } g.computeVertexNormals(); return g; };
  const inst = (g, m, n, name) => { const x = new THREE.InstancedMesh(g, m, n); x.name = name; x.frustumCulled = false; x.castShadow = false; x.receiveShadow = false; x.userData.noCast = true; x.instanceMatrix.setUsage(THREE.DynamicDrawUsage); x.setColorAt(0, _c.set(0xffffff)); for (let i = 0; i < n; i++) x.setMatrixAt(i, ZERO); x.visible = false; root.add(x); return x; };
  const snowM = toyMaterial('cloth', { color: 0xffffff, rim: 0.1, cap: 0 }), glowM = toyMaterial('glow', { color: 0xffffff, keep: 1 });

  // ================= 1. THE HELICOPTER =================
  const heli = (() => { const g = find('helicopter'); if (!g || !MO.heli) return null; return { g, rotor: () => find('Rotor'), tail: () => find('TailRotor'), y: T.ride(MO.heli.s) + (MO.heli.up || 3.4), h: T.heading(MO.heli.s) }; })();
  const fly = (t) => { const x = Math.max(0, t - 0.45), up = 0.25 * t * t + 0.9 * x * x, side = -(0.5 * x * x + 0.9 * x * x * x * 0.6), on = 1.2 * x * x; T.pos(MO.heli.s + on, 0, p); const q = T.pos(MO.heli.s, 0, {}), h = heli.h; heli.g.position.set(q.x + Math.sin(h) * on - Math.cos(h) * side, heli.y + up, q.z + Math.cos(h) * on + Math.sin(h) * side); heli.g.rotation.set(0, h - 0.5 * sm(x / 1.8), 0.16 * sm(x / 0.7), 'YXZ'); heli.g.rotateX(-0.34 * sm(x / 1.1)); };

  // ================= 2. THE AVALANCHE =================
  // Coder 3's cloud, one of it: the wall over them when the lens looks back, the arm beside him on the face, the race down the gorge. Round it blocks of snow
  // that fly past him. reach = how far to the side its heads bulge out over its width, so it can be kept clear of him
  const AV = MO.avalanche ? (() => { const cloud = makeAvalanche(E, { low }), K = inst(lumpy(0, 0.3), snowM, low ? 16 : 34, 'Clumps'); for (let i = 0; i < K.instanceMatrix.count; i++) K.setColorAt(i, _c.set(rnd() < 0.6 ? 0xffffff : 0xe3ebff)); const clumps = Array.from({ length: K.instanceMatrix.count }, () => ({ t: 9 })); return { cloud, K, clumps, ci: 0, own: 0, crack: null }; })() : null;
  const cloudAt = (s, d, wide, k, sink = 0, turn = 0) => { const h = T.heading(s) + turn, g = (T.y(s + 5) - T.y(s - 5)) / 10; T.pos(s, d, p); AV.cloud.at(_v.set(p.x, Math.max(top(s, d), T.y(s) - 9) - sink, p.z), _w.set(Math.sin(h), g, Math.cos(h)), wide, k); S.cloud = { s, d, wide, k }; };
  if (AV && MO.avalanche.crack) { const n = 26, P = [], X = [], s0 = MO.avalanche.crack, at = (i, w) => { const d = (i / n * 2 - 1) * 15, z = (i % 2 ? 0.7 : -0.7) * (0.6 + 0.8 * rnd()); put(s0 + z + w, d, 0.07, _v); return [_v.x, _v.y, _v.z]; }; for (let i = 0; i <= n; i++) { const w = 0.35 * Math.sin(Math.PI * i / n) + 0.04; P.push(...at(i, -w), ...at(i, w)); if (i) X.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2, i * 2 - 1, i * 2 + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(X); g.computeVertexNormals(); AV.crack = new THREE.Mesh(g, toyMaterial('glow', { color: 0x4a63b8, keep: 1, side: THREE.DoubleSide })); AV.crack.name = 'Crack'; AV.crack.userData.noCast = true; AV.crack.visible = false; root.add(AV.crack); }
  const setI = (I, i, x, r, kx, ky, kz) => { _q.setFromEuler(_e.set(r[0], r[1], r[2])); I.setMatrixAt(i, _m.compose(x, _q, _w.set(kx, ky, kz))); };
  // on the great face: from behind him past his left shoulder, some metres ahead, then away to the left
  const wing = (s) => { const W = BIG.ava.wing, u = sm((s - W.from) / 19), a = sm((s - W.to + 18) / 18), k = W.big * sm((s - W.from) / 5) * (1 - 0.9 * a); if (k < 0.02) { AV.cloud.off(); return; } cloudAt(s + mix(-19, 24, u), -(W.d + 26 * a), W.wide, k, 3 * a, 0.5 * a); };   // (turn + = to his left)
  // behind the tunnel it runs down the gorge on his right, faster than he does, and falls away into the depth; it stays clear of his line
  const race = (s) => { const sd = MO.avalanche.side || 1, s1 = C.tunnel.s1, head = s - 15 + 36 * sm((s - s1 + 6) / 15); cloudAt(head, sd * 13, 8, 0.85, 16 * sm((s - s1 - 20) / 14)); };
  const clump = (st) => { const c = AV.clumps[AV.ci++ % AV.clumps.length], sd = rnd() < 0.5 ? -1 : 1, s = st.s - 5 - 2 * rnd(), d = st.d + sd * (2.8 + 4 * rnd()), h = T.heading(s); T.pos(s, d, p); c.t = 0; c.x = p.x; c.z = p.z; c.y = top(s, d) + 1.6 + 2.2 * rnd(); const v = st.v + 9 + 8 * rnd(), o = sd * (0.5 + 1.4 * rnd()); c.vx = Math.sin(h) * v - Math.cos(h) * o; c.vz = Math.cos(h) * v + Math.sin(h) * o; c.vy = -2 + 3 * rnd(); c.k = 0.14 + 0.46 * rnd() * rnd(); c.w = 5 + 9 * rnd(); c.a = rnd() * 6; c.n = 0; c.s = s; };
  const clumpsGo = (dt, others) => { let any = false; AV.clumps.forEach((c, i) => { if (c.t > 2.4) return; c.t += dt; if (c.t > 2.4) { AV.K.setMatrixAt(i, ZERO); any = true; return; } any = true; c.vy -= 9.8 * dt; c.x += c.vx * dt; c.y += c.vy * dt; c.z += c.vz * dt; const w = T.toSD(c.x, c.z, c.s, 14); c.s = w.s; for (const o of others) if (o && Math.abs(o.s - w.s) < 1.6 && Math.abs((o.d || 0) - w.d) < 1.5) c.t = 9; if (c.t > 8) { AV.K.setMatrixAt(i, ZERO); return; }   // (none flies through another rider)
      const g = top(w.s, w.d) + c.k * 0.6; if (c.y < g && c.vy < 6) { c.y = g; if (c.n++ === 0 && !low) puff(_v.set(c.x, c.y, c.z), 0.45); const gr = (top(w.s + 0.5, w.d) - g) * 2; c.vy = Math.max(-c.vy * 0.36, gr * 14 + 0.8); c.vx *= 0.93; c.vz *= 0.93; } const k = c.k * (c.t > 1.9 ? (2.4 - c.t) / 0.5 : 1); _v.set(c.x, c.y, c.z); setI(AV.K, i, _v, [c.t * c.w, c.a, c.t * c.w * 0.6], k, k, k); }); AV.K.visible = any; if (any) AV.K.instanceMatrix.needsUpdate = true; };

  // ================= 3. THE TRAIN =================
  const train = MO.train ? find('train') : null;

  // ================= 4. THE BIG AIR: two jets of fire at the lip, rings that burst, rockets over the arena =================
  const BA = MO.big ? (() => { const J = C.jumps.find((x) => x.big), at = [-1, 1].map((sd) => { const n = find(sd > 0 ? 'Fire_R' : 'Fire_L'); if (n) { n.updateWorldMatrix(true, false); _w.setFromMatrixPosition(n.matrixWorld); } else { T.pos(J.lip - 0.6, sd * 3.5, p); _w.set(p.x, T.ride(J.lip - 0.6, 0) + 0.1, p.z); } return { at: _w.toArray(), scale: 1.25 }; }); return { J, fire: makeFire(E, at, { low }), shells: low ? 5 : 8, COL: [0xffd05a, 0xff5fc8, 0x5fe0ff, 0xffffff, 0xff8a3a], rings: (J.rings || []).map((u, i) => ({ u, i, s: J.lip + (J.landS - J.lip) * u, t: -1 })) }; })() : null;
  // rockets over the arena, one after the other
  const rocketsGo = (rdt) => { const B = BA; if (S.rock < 0) return; const t0 = S.rock; S.rock += rdt; for (let k = 0; k < B.shells; k++) { const at = 0.05 + k * 0.4; if (t0 < at && S.rock >= at) say('rocket', 0.8); if (t0 < at + 0.5 && S.rock >= at + 0.5 && FX.firework) { const sd = k % 2 ? 1 : -1; T.pos(1312 + [0, 16, 6, 24, 10, 30, 18, 4][k], sd * [8, 11, 15, 5, 12, 9, 3, 14][k], p); FX.firework(_v.set(p.x, T.y(1290) + [15, 20, 13, 24, 18, 14, 26, 21][k], p.z), B.COL[k % B.COL.length], 1); } } if (S.rock > 0.6 + B.shells * 0.4) S.rock = -1; };

  // ---------- a view: the lens belongs to the camera, a moment only asks for it ----------
  const view = { w: 0, az: 0, el: 0, share: 0, fov: 0, y: 0, x: 0, roll: 0, level: false }, show = (w, o, az = o.az, level = false) => { Object.assign(view, { w, az, el: o.el, share: o.share, ls: o.ls, fov: o.fov, y: o.y, x: o.x || 0, level }); act.view = w > 0.001 ? view : null; return w > 0.001; };
  const rest = () => { slabs(); if (heli) { heli.g.visible = true; fly(0); } if (AV) { AV.cloud.off(); AV.K.visible = false; for (const c of AV.clumps) c.t = 9; for (let i = 0; i < AV.clumps.length; i++) AV.K.setMatrixAt(i, ZERO); if (AV.crack) AV.crack.visible = false; } if (BA) { BA.fire.set(-1, 0); BA.fire.burst(-1, 0); BA.fire.update(0); for (const r of BA.rings) { r.t = -1; const x = find('Ring_' + (r.i + 1)); if (x) x.scale.setScalar(1); } } };

  const api = { root, slow: 1, S, BIG,
    reset() { Object.assign(S, { crk: 0, gap: -14, burst: false, t: 0, go: -1, at: 0, front: -1e9, on: false, look: [-1, -1, -1], cut: 0, boomS: 0, horn: false, jetOn: 0, cloud: null, rock: -1, fin: false, was: null, land: 0, gapK: 1 }); api.slow = 1; act.view = null; act.alone = false; act.hum = 0; rest(); for (const n in KIND) loop(n, 0); },
    count(t) { S.t = t; loop('heli', 0.5); },
    go() { S.go = 0; S.real = 0; say('whoosh', 0.8); },
    // where the wall stands now (metres along the course), for the snow and the light; null while there is none
    get front() { return S.on ? S.front : null; },
    update({ st, phase, others = [] }, dt, rdt) {
      const s = st.s, A = st.air, word = !!A && !A.plain && A.J && !A.J.noQ, riding = phase === 'ride'; api.slow = 1; let v = false, hum = 0; S.at += dt; S.down = st.air ? 0 : (S.down || 0) + rdt;   // (down = seconds he has been on the snow)

      // 1. he jumps off the skid, the lens before him; then it swings round behind him while the helicopter banks away
      if (heli) { const r = heli.rotor(), r2 = heli.tail(); if (heli.g.visible) { if (r) r.rotation.y += Math.min(0.5, dt * 26 + rdt * 4); if (r2) r2.rotation.z += rdt * 31; } if (S.go >= 0 && S.go < 7) { S.go += dt; S.real += rdt; fly(S.go); heli.g.visible = S.go < 6.5; loop('heli', 0.5 * Math.max(0, 1 - S.go / 5)); const H = BIG.heli, w = 1 - sm((S.real - H.hold) / H.swing); if (riding && w > 0 && s < 30) { v = show(w, H.view, H.view.az * (0.4 + 0.6 * w), true); if (S.go > 0.1 && S.go < 0.8) api.slow = mix(1, H.slow, calm < 1 ? 0.4 : 1); } if (S.go < 1.6) { hum = 0.5; if (FX.drift) FX.drift(put(MO.heli.s + 6 + 5 * rnd(), (rnd() - 0.5) * 9, 0.2, _v), _w.set(Math.sin(heli.h), 0, Math.cos(heli.h)), 2.5); if (!low && Math.floor(S.go * 9) !== Math.floor((S.go - dt) * 9)) puff(put(MO.heli.s + 6 + 5 * rnd(), (rnd() - 0.5) * 9, 0.3, _v), 1.1); } } }

      // 2. the avalanche
      if (AV && riding) { const Q = MO.avalanche, L = BIG.ava, end = Q.end + 24; if (!S.on && s >= Q.from && s < Q.tunnel) { S.on = true; S.front = Math.min(Q.crack - 2, s - Q.behind[0] + 4); say('crack'); say('boom'); act.on('boom', 0.8); }
        // the face breaks open on the beat: with the first crack it runs 24 m ahead of him, and when the lens is behind him again it shoots on down the hill, plates and all
        { const B = slabs(); if (B && S.on && s < 160) { const far = S.look[0] < 0 || (S.look[0] >= 0 && S.look[0] < L.look[0][2]) ? 24 : 42; if (far === 42 && !S.burst) { S.burst = true; say('crack', 0.8); act.on('boom', 0.5); } S.gap += (far - S.gap) * ease(far === 42 ? 6 : 9, rdt); S.crk = Math.max(S.crk, s + S.gap); } } if (S.on && s > end) { S.on = false; AV.cloud.off(); if (AV.crack) AV.crack.visible = false; loop('avalanche', 0); }
        if (S.on) { const out = s > C.tunnel.s1 - 8, inside = s > C.tunnel.s0 && !out; S.gapK += ((st.fall ? 0.86 : 1) - S.gapK) * ease(1.5, dt); const gap = Math.max(Q.behind[1] - 1.5, mix(Q.behind[0], Q.behind[1], cl((s - Q.from) / (C.tunnel.s0 - Q.from), 0, 1)) * S.gapK); S.front = Math.max(S.front, s - gap) ; if (S.front > s - gap) S.front = s - gap;   // (never nearer than the course file allows, also when he falls)
          loop('avalanche', word ? 0.35 : inside ? 0.95 : 0.62 * (out ? cl((end - s) / 40, 0, 1) : 1)); if (!word) hum = Math.max(hum, inside ? 0.8 : 0.45);
          for (const q of [C.tunnel.s0 + 10, C.tunnel.s0 + 24, C.tunnel.s1 - 16]) if (inside && s >= q && S.boomS < q) { S.boomS = q; say('boom', 0.8); if (!word) act.on('boom', 0.5); const J_ = st.rail || st.air; if (!(J_ && J_.J && !J_.J.noQ && !J_.plain && J_.ok == null)) for (let i = 0; i < 3; i++) { T.pos(s + 5 + 4 * i, (rnd() - 0.5) * 4, p); puff(_v.set(p.x, T.y(s + 5 + 4 * i) + C.tunnel.axis + C.tunnel.inner * 0.8, p.z), 1); } }
          let seen = false; act.alone = false; L.look.forEach(([a, b, secs], i) => { if (S.look[i] < 0 && s >= a && s < b - 9 && S.down > 0.3 && !st.fall && calm === 1) { S.look[i] = 0; if (i) say('boom', 0.7); } if (S.look[i] >= 0 && S.look[i] < secs) { S.look[i] += rdt; if (word || st.fall || s >= b || S.look[i] >= secs) { S.look[i] = 99; return; } seen = true; act.alone = i === 1; api.slow = Math.min(api.slow, L.slow); v = show(1, L.view, (i ? -1 : 1) * (L.view.az + L.view.drift * sm(S.look[i] / secs))); } });
          { const X = L.side; if (S.look[2] < 0 && s >= X.from && s < X.to && !st.air && !st.fall) S.look[2] = 0; if (S.look[2] >= 0 && S.look[2] < X.secs) { S.look[2] += rdt; const u = S.look[2] / X.secs, w = word ? 0 : sm(u / 0.3) * (1 - sm((u - 0.7) / 0.3)); if (w > 0) { api.slow = Math.min(api.slow, mix(1, X.slow, w)); v = show(w, X.view, X.view.az * (MO.avalanche.side || 1)); } } }
          if (seen) { const i = S.look[1] >= 0 ? 1 : 0; S.front = s - mix(L.near[i][0], L.near[i][1], cl(S.look[i] / L.look[i][2], 0, 1)); if (!i) for (const o of others) if (o && o.s < s && o.s > s - 34) S.front = Math.min(S.front, o.s - 3.5 - 5 * L.big[i]); }   // (the wall stands close when the lens looks back, but behind the last of the others too; the cut hides the step)
          if (seen) cloudAt(S.front, 0, L.wide, L.big[S.look[1] >= 0 ? 1 : 0]); else if (out) { race(s); if (s < C.tunnel.s1 + 8 && !word && (S.dustT = (S.dustT || 0) + dt) > 0.07) { S.dustT = 0; for (const e of [-1, 1]) puff(put(s + 6 + 7 * rnd(), (st.d || 0) + e * (5.2 + 2.6 * rnd()), 0.4 + 1.6 * rnd(), _v), 0.95);   /* (the mouth of the tunnel bursts open beside him, never on his own line: a burst reaches nearly 4 m) */ } } else if (s >= L.wing.from && s < L.wing.to && !word && S.look[0] >= 0) wing(s); else AV.cloud.off(); if (AV.crack) AV.crack.visible = S.front < Q.crack + 3;
          if (!word && !inside && !out && s < C.tunnel.s0 - 14) { AV.own += dt * (low ? 5 : 11); while (AV.own > 1) { AV.own -= 1; clump(st); } } }
        clumpsGo(dt, others); AV.cloud.update(dt); }

      // 3. the train: it always runs under him, however long he thinks; its horn is heard before it is seen
      if (train) { const Q = MO.train, e = s - Q.s, d = Q.k * e; T.pos(Q.s, d, p); train.position.x = p.x; train.position.z = p.z; const near = riding ? cl(1 - (Math.abs(e) - 12) / (BIG.train.hum), 0, 1) : 0; if (Math.abs(e) < 110) loop('train', 0.75 * near); if (riding && !S.horn && e > -BIG.train.horn && e < 0) { S.horn = true; say('horn'); } if (near > 0) { if (!word) hum = Math.max(hum, 0.7 * near); S.tr = (S.tr || 0) + dt; for (let i = 0; i < Q.cars; i++) { const c = find('Car_' + i); if (c) { c.rotation.x = 0.012 * Math.sin(S.tr * 9 + i * 1.9); } } if (S.tr > 0.11) { S.tr = 0; T.pos(Q.s + (rnd() - 0.5) * 2, d + (rnd() - 0.5) * 48, p); puff(_v.set(p.x, Q.rail + Q.height, p.z), 0.8); } } }

      // 4. the big air
      if (BA) { const J = BA.J; if (riding && s > J.lip - 26 && s < J.lip + 4 && S.jetOn <= 0 && S.was !== J) { S.jetOn = 2.4; S.was = J; say('whoosh'); BA.fire.burst(-1, 1.1); } if (S.jetOn > 0) { const b = S.jetOn; S.jetOn -= dt; BA.fire.set(-1, S.jetOn > 0 ? 0.42 : 0); if (b > 1.3 && S.jetOn <= 1.3) BA.fire.burst(-1, 1); } BA.fire.update(dt); if (S.jetOn > 0 && !word) hum = Math.max(hum, 0.3);
        for (const r of BA.rings) { const x = r.t < 0.3 ? find('Ring_' + (r.i + 1)) : null; if (r.t < 0 && riding && s > r.s) { r.t = 0; if (x && A && A.ok !== false) { x.updateWorldMatrix(true, false); for (const a of [0.6, 2.7, 4.8]) FX.power(x.localToWorld(_v.set(Math.cos(a) * 5.2, Math.sin(a) * 5.2, 0)), 1.1); } } if (r.t >= 0 && r.t < 0.3) { r.t += rdt; const k = r.t / 0.12; if (x) x.scale.setScalar(k < 1 ? 1 + 0.16 * k : 1e-4); } }
        if (A && A.J === J && A.ok && !A.more && A.u > 0.9 && calm === 1) api.slow = Math.min(api.slow, BIG.air.slow);   // (the last metres before the landing: a long breath, then the hit)
        if (A && A.J === J) S.last = A; else if (S.last) { if (S.last.ok) { S.rock = 0; act.on('boom', 0.6); } S.last = null; } if (st.fin && !S.fin) { S.fin = true; if (S.rock < 0) S.rock = 0; } rocketsGo(rdt); }   // (and once more over the finish, whatever he answered)
      act.hum = hum * calm; if (!v) act.view = null;
    } };
  api.reset(); return api;
}
