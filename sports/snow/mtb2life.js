// MOUNTAIN BIKE, the riders are alive (23 Dec 2026, Michal: "take every fox sport game and fix characters animations"). On top of the clips, with Coder 5's sports/toy/toylife.js:
// from one clip to the next bike AND rider move over like bodies, never in one picture; hands and feet stay on grips and pedals while the bike turns under him; he works with every bump, leans before
// the bend comes, looks where he rides or at the cards; and he lives on while the time stands still.
//   const B = makeBikeLife(THREE, R, { seed, mass })      right after makeRider(), R = the rider. R.B = B; B.ok is false when the file has other bones
//   B.over(name)                                          a clip begins now (R.play calls it)
//   B.tick(dt, rdt, o)                                    instead of mixer.update(dt), once a picture. o = { st, T, me, q (a question is open), wait (he stands), look (Vector3, a list or null), lookK, bend (-1 .. 1 the bend he will
//                                                         be in half a second from now, + = left), now (the same for this moment), push (an even stretch, he may pedal), far (nobody sees how he lives) }
// Nothing is made anew while it runs.
import { makeLife } from '../toy/toylife.js?v=1';
import { makeGrip, way, go } from './lifegrip.js?v=1';
const D = Math.PI / 180, cl = (v, a, b) => (v < a ? a : v > b ? b : v), ease = (k, dt) => 1 - Math.exp(-k * dt), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
export const F = {
  // how long he takes to come into a clip (seconds of the pictures). Clips that begin where the last one ends (off the lip, the landing, the crash) need nothing, a little covers what is left
  over: [[/^wipeout_air/, 0.4], [/^wipeout/, 0.1], [/^trick/, 0.15], [/^spring/, 0.12], [/^land/, 0.15], [/^wobble/, 0.24], [/^pump/, 0.3], [/^pedal/, 0.32], [/^(cheer|idle)/, 0.42], [/./, 0.38]],
  hand: [0.14, 0.2], foot: [0.02, 0.08],            // (metres off grip or pedal: nearer than the first he holds it, farther than the second he has let go)
  air: { pitch: 14, roll: 13, yaw: 10, up: 0.04, f: [2.3, 1.7, 1.3] },          // (degrees, metres: how the bike turns under him while he waits in the air, and how fast these three waves run)
  drift: [6, 9, 7],                                                             // (degrees: how he and his bike together roll through the air meanwhile: pitch, yaw, roll)
  spin: { backflip: [-1, 0, 0, 58], frontflip: [1, 0, 0, 58], backflip_nohander: [-1, 0, 0, 52], 360: [0, 1, 0, 66], 720: [0, 1, 0, 76] },   // (a trick that turns goes on turning while he reads: its axis, degrees a second; a right answer whips it round to the end)
  arms: { up: 14, wide: 26, wave: 28, big: [26, 34] }, kick: 24, whip: 30,      // (degrees: hands off the bar: up, out to the sides, balancing; big = thrown out after a right answer · superman: his legs kick · tailwhip: the bike swings on round the bar)
  big: { superman: [-13, 0, 0], nohander: [-9, 0, 5], tabletop: [0, 11, 0], any: [-6, 5, 0] },     // (a right answer: he throws the trick out once more, the bike by so many degrees: pitch, roll, yaw)
  bump: { w: 12, z: 0.42, g: 0.6, lim: [-0.13, 0.06] },                         // (metres: the bike comes up, knees and elbows fold; into a hollow they stretch)
  bend: { hip: 0.09, twist: 17, tip: 7, sink: 0.05 },
  pedal: { f: 1.75, n: [2, 3], calm: 0.35, rest: [0.9, 2.2], tilt: 5, hip: 0.07, bob: 0.05, twist: 5 },   // (on an even stretch he stands up on the pedals: turns a second, how many, how long it has to be calm first, the rest after it; the bike swings under him)
  near: [21, 24],                                                               // (metres from the lens: nearer than that a rival lives, farther he only rides his clips)
};

// a fault in the file: on the way back from the Superman his right shin turned a whole turn through the knee (in one or two pictures, his leg went through the saddle). A joint that turns through and
// comes back on the other side goes the straight way instead: from the key before to the key where it is right again
function mend(clip, THREE) { if (!clip || clip.mended) return; clip.mended = true; const a = new THREE.Quaternion(), b = new THREE.Quaternion(), q = new THREE.Quaternion(); for (const T of clip.tracks) { if (!/Leg\.quaternion$/.test(T.name) || /UpLeg/.test(T.name)) continue; const V = T.values, n = T.times.length, K = (i) => { const w = V[i * 4 + 3], g = w < 0 ? -1 : 1, s = Math.hypot(V[i * 4], V[i * 4 + 1], V[i * 4 + 2]) || 1; return [V[i * 4] / s * g, V[i * 4 + 1] / s * g, V[i * 4 + 2] / s * g, 2 * Math.atan2(s, Math.abs(w)) / D]; }, dot = (p, r) => p[0] * r[0] + p[1] * r[1] + p[2] * r[2];
    for (let i = 1; i < n; i++) { const p = K(i - 1), r = K(i); if (p[3] < 100 || r[3] < 100 || dot(p, r) > 0) continue; let i0 = i - 1, i1 = i; while (i0 > 0 && K(i0)[3] > 135) i0--; while (i1 < n - 1 && !(dot(K(i1), p) > 0.5 && K(i1)[3] > 12)) i1++; a.fromArray(V, i0 * 4); b.fromArray(V, i1 * 4); for (let k = i0 + 1; k < i1; k++) q.slerpQuaternions(a, b, sm((T.times[k] - T.times[i0]) / (T.times[i1] - T.times[i0]))).toArray(V, k * 4); i = i1; } } }

export function makeBikeLife(THREE, R, { seed = 1, mass = 1 } = {}) {
  const sc = R.sc, n = (x) => sc.getObjectByName(x), N = ['trick', 'mtb_bike', 'whip', 'crank', 'pedal_L', 'pedal_R'].map(n), bike = N[1], bar = n('fork_bars'), L = makeLife(sc, { seed, mass, soft: 0 }), none = { ok: false, L, over() {}, cut() {}, tick(dt) { R.mixer.update(dt); } };
  if (!L.ok || N.some((x) => !x) || !bar) return none;
  mend(R.acts.trick_superman && R.acts.trick_superman.getClip(), THREE);
  const V3 = THREE.Vector3, Q4 = THREE.Quaternion, H = [['handL', bar], ['handR', bar], ['footL', N[4]], ['footR', N[5]]].map(([k, on]) => ({ k, on, b: L.bones[k], ref: new V3(), at: new V3(), to: new V3(), w: 1, hand: /hand/.test(k) }));
  // what the bike's parts have (raw), what is shown (s, one picture earlier s2), what they still have to go (x, a turn; its speed v; for the bike also px, pv: a way)
  const E = N.map((o) => ({ o, was: new Q4(), raw: new Q4(), s: new Q4(), s2: new Q4(), mine: new Q4(), x: new V3(), v: new V3(), p: new V3(), sp: new V3(), sp2: new V3(), mp: new V3(), px: new V3(), pv: new V3(), on: false })), v1 = new V3(), v2 = new V3(), q1 = new Q4(), q2 = new Q4(), e1 = new THREE.Euler(0, 0, 0, 'YXZ'), piv = new V3(), low = new V3(), high = new V3();
  const log = (o, q) => { const g = q.w < 0 ? -1 : 1, s = Math.hypot(q.x, q.y, q.z), f = s > 1e-9 ? 2 * Math.atan2(s, q.w * g) / s * g : 2 * g; return o.set(q.x * f, q.y * f, q.z * f); }, exp = (o, v) => { const l = v.length(), s = l > 1e-9 ? Math.sin(l / 2) / l : 0.5; return o.set(v.x * s, v.y * s, v.z * s, Math.cos(l / 2)); };
  const G = makeGrip(THREE, L, [bar, bar], { at: 0.9 }), all = way(sc, [...H.map((x) => x.b), bar, N[4], N[5]]), wheels = way(N[0], [bar, N[4], N[5]]), m4 = new THREE.Matrix4();
  let wrote = false, fresh = true, clock = seed * 3.7, secs = 0, w0 = 12, size = 1, room = 1;
  { // where hands and feet are in the attack position: seen from the bar and from the pedals
    const a = R.acts.ready; a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play(); R.mixer.update(0); sc.updateMatrixWorld(true); size = v1.setFromMatrixScale(bike.matrixWorld).x; for (const h of H) { v1.setFromMatrixPosition(h.b.matrixWorld); h.on.worldToLocal(h.ref.copy(v1)); N[0].worldToLocal(v1); (h.hand ? high : low).addScaledVector(v1, 0.5); } { const U = L.bones, d = (a, b) => v1.setFromMatrixPosition(a.matrixWorld).distanceTo(v2.setFromMatrixPosition(b.matrixWorld)), r = Math.min(d(U.armL, U.handL) / (d(U.armL, U.foreL) + d(U.foreL, U.handL)), d(U.armR, U.handR) / (d(U.armR, U.foreR) + d(U.foreR, U.handR))); room = cl((r - 0.2) / 0.5, 0.35, 1); } a.stop(); }   // (room: a rider who holds the bar close to his chest, as the bear and the robot do, has less way to go)
  const S = { y: 0, vy: 0, a: 0, b: 0, bv: 0, pitch: 0, pre: 0, prv: 0, sup: 0, q: 0, big: 0, bigT: 9, hop: 0, arm: 0, spd: 0, seen: null, pk: 0, ps: 0, x: [0, 0, 0], up: 0, wh: 0, sp: 0, sv: 0, s0: 0, s1: 0, u0: -1, ax: null, ph: 0, pv: 0, to: 0, calm: 0, rest: 1 + (seed % 7) * 0.3 }, B = { ok: true, L, S, G, holds: H, F, seed,
    over(name) { const t = F.over.find(([r]) => r.test(name))[1]; secs = t; L.ease(t); if (/^wipeout_air/.test(name)) H[2].w = H[3].w = 0; }, cut() { fresh = true; L.cut(); for (const h of H) h.w = -1; S.q = 0; S.big = 0; S.sp = S.sv = 0; S.ax = null; S.b = S.bv = 0; S.pre = S.prv = 0; S.ph = S.pv = S.to = 0; G.cut(); },
    throwIt() { S.bigT = 0; },
    // the ground hits him: arms, legs and head keep going the way he came
    blow(st, what) { const v = what === 'land' ? 5.5 : 3; L.kick(Math.sin(st.yaw) * v, what === 'land' ? -5 : -3.5, Math.cos(st.yaw) * v); } };
  const undo = () => { if (!wrote) return; for (const e of E) { if (e.o.quaternion.equals(e.mine)) e.o.quaternion.copy(e.was); if (e === E[1] && e.o.position.equals(e.mp)) e.o.position.copy(e.p); } wrote = false; };
  B.tick = (dt, rdt, o = {}) => {
    G.undo(); L.undo(); undo(); R.mixer.update(dt); if (o.far) { fresh = true; L.cut(); G.cut(); for (const x of H) x.w = -1; return; }
    const h = Math.min(0.05, Math.max(1e-4, rdt)), st = o.st, A = st && st.air, t = clock += h, fall = !!(st && st.fall) || /^wipeout/.test(R.cur), kind = /^trick_(\w+)$/.exec(R.cur), name = kind ? kind[1] : '', q = !!(o.q && A);
    // ---- 0. a trick that turns goes on turning while the question is open; the right answer whips it round to a whole turn, whichever way is the shorter one, before the wheels come down ----
    for (const e of E) e.was.copy(e.o.quaternion);
    { const X = o.me && A && A.J ? F.spin[name] : null; if (X !== S.ax) { S.ax = X; S.sp = S.sv = 0; S.u0 = -1; } if (X) { if (q) { S.sv += ((A.hangT > 0.34 ? X[3] : 0) - S.sv) * ease(4, h); S.sp += S.sv * h; } else if (A.ok && S.sp) { if (S.u0 < 0) { S.u0 = A.u; S.s0 = S.sp; const m = S.sp % 360, T1 = (1 - A.u) * (A.T || A.f.T); S.s1 = S.sp - m + (m > (T1 > 0.9 ? 120 : 190) ? 360 : 0); } S.sp = mix(S.s0, S.s1, sm((A.u - S.u0) / (0.8 * (1 - S.u0)))); }
      if (S.sp) E[0].o.quaternion.multiply(q1.setFromAxisAngle(v1.set(X[0], X[1], X[2]), S.sp * D)); } }
    // ---- 1. where hands and feet are on the bike, as the clip has them ----
    sc.parent.updateWorldMatrix(true, false); go(all); for (const x of H) { x.at.setFromMatrixPosition(x.b.matrixWorld).applyMatrix4(m4.copy(x.on.matrixWorld).invert()); const d = x.at.distanceTo(x.ref) * size, [a, b] = x.hand ? F.hand : F.foot, g = x.hand ? 0 : 0.07 * cl(x.w * 4 - 3, 0, 1), w = 1 - sm((d - a - g) / (b - a));   // (a foot that stands on its pedal does not let go for a small step)
      x.w = x.w < 0 ? w : x.w + cl(w - x.w, (x.hand ? -4.5 : -7) * h, (x.hand ? 5 : 7) * h); }
    for (let i = 0; i < 2; i++) { const x = H[i], g = G.H[i]; g.free = x.at.distanceTo(x.ref) * size > (F.hand[0] + F.hand[1]) / 2; g.w = Math.max(0, x.w); } G.read(h);
    // ---- 2. the bike goes over from clip to clip as he does: from the speed it has, in the same time ----
    if (secs > 0) { w0 = 4.6 / Math.max(0.06, secs); if (!fresh) for (const e of E) { q1.copy(e.o.quaternion).invert().premultiply(e.s); log(e.x, q1); q1.copy(e.s2).invert().premultiply(e.s); log(e.v, q1).multiplyScalar(0.7 / h); if (e.v.length() > 9) e.v.setLength(9); e.on = true; if (e === E[1]) { e.px.copy(e.sp).sub(e.o.position); e.pv.copy(e.sp).sub(e.sp2).multiplyScalar(0.7 / h); } } secs = 0; }
    const w = Math.min(w0, 1.2 / h), spring = (x, v) => { for (let i = 0; i < 2; i++) { v.addScaledVector(x, -w * w * h / 2).multiplyScalar(Math.max(0, 1 - 1.72 * w * h / 2)); x.addScaledVector(v, h / 2); } };
    for (const e of E) { e.raw.copy(e.o.quaternion); if (e === E[1]) e.p.copy(e.o.position); if (fresh) { e.on = false; e.x.set(0, 0, 0); e.v.set(0, 0, 0); e.px.set(0, 0, 0); e.pv.set(0, 0, 0); } if (e.on) { spring(e.x, e.v); if (e === E[1]) spring(e.px, e.pv); if (e.x.lengthSq() + e.px.lengthSq() < 1e-7 && e.v.lengthSq() + e.pv.lengthSq() < 1e-5) { e.on = false; e.x.set(0, 0, 0); e.px.set(0, 0, 0); } } e.s2.copy(e.s); if (e.on) e.s.copy(exp(q1, e.x)).multiply(e.raw); else e.s.copy(e.raw); if (fresh) e.s2.copy(e.s); e.mine.copy(e.s); if (e === E[1]) { e.sp2.copy(e.sp); e.sp.copy(e.p).add(e.px); if (fresh) e.sp2.copy(e.sp); e.mp.copy(e.sp); } }
    // ---- 2b. he pedals: whole turns, so the cranks are level again when he needs his feet ----
    { const P = F.pedal, go = !!(o.push && !A && !fall && !o.wait && R.cur === 'ready'); S.rest -= h; S.calm = go && Math.abs(S.a) < 14 ? S.calm + h : 0; if (go && !S.to && S.rest < 0 && S.calm > P.calm) S.to = P.n[0] + Math.floor((Math.sin(clock * 7.7) * 0.5 + 0.5) * (P.n[1] - P.n[0] + 0.99)); if (!go && S.to) S.to = Math.min(S.to, Math.ceil(S.ph)); if (S.to) { const left = S.to - S.ph; S.pv += (cl(left * 6, 0.12, go ? P.f : 3.4) - S.pv) * ease(9, h); S.ph += S.pv * h; if (S.ph >= S.to - 0.004) { S.ph = S.pv = S.to = 0; S.rest = mix(P.rest[0], P.rest[1], Math.sin(clock * 3.1) * 0.5 + 0.5); } if (A || fall) { S.ph = S.pv = S.to = 0; } }
      if (S.ph) { q1.setFromAxisAngle(v1.set(1, 0, 0), S.ph * 2 * Math.PI); E[3].mine.multiply(q1); q1.invert(); E[4].mine.multiply(q1); E[5].mine.multiply(q1); } S.pk = cl(S.pv / P.f, 0, 1); S.ps = Math.sin(S.ph * 2 * Math.PI) * S.pk; }
    // ---- 3. in the air the bike turns under him: slowly for as long as the question is open, far out once more when he was right ----
    const I = F.air; S.q += ((q ? 1 : 0) - S.q) * ease(q ? 3.2 : 5, h); S.bigT += h; S.big = sm(S.bigT / 0.2) * (1 - sm((S.bigT - 0.34) / 0.42)); S.sup += ((name === 'superman' ? 1 : 0) - S.sup) * ease(9, h); S.wh += ((name === 'tailwhip' ? 1 : 0) - S.wh) * ease(9, h);
    { const g = F.big[name] || F.big.any, k = S.q * (name ? 1 : 0.6), G = A && !fall ? S.big : 0, x = S.x, to = [(I.pitch * Math.sin(t * I.f[0]) + 2.4 * Math.sin(t * 2.9)) * k + g[0] * G, I.roll * Math.sin(t * I.f[1] + 1) * k + g[1] * G, I.yaw * Math.sin(t * I.f[2] + 2) * k + g[2] * G]; x[0] = to[0]; x[1] = to[1] + F.pedal.tilt * S.ps; x[2] = to[2];
      S.up = I.up * Math.sin(t * I.f[0] + 0.9) * k + 0.03 * G; const any = Math.abs(x[0]) + Math.abs(x[1]) + Math.abs(x[2]) + Math.abs(S.up) * 99; if (any > 0.01) { const e = E[1]; piv.copy(low).lerp(high, S.sup); q2.setFromEuler(e1.set(x[0] * D, x[2] * D, x[1] * D)); e.mine.premultiply(q2); e.mp.sub(piv).applyQuaternion(q2).add(piv); e.mp.y += S.up; } }
    if (S.q > 0.01 && !fall) { const k = S.q * D, d = F.drift; E[0].mine.multiply(q2.setFromEuler(e1.set(d[0] * Math.sin(t * 1.4) * k, d[1] * Math.sin(t * 1.05 + 1.2) * k, d[2] * Math.sin(t * 1.75 + 2.1) * k))); if (S.wh > 0.01) E[2].mine.multiply(q2.setFromAxisAngle(v1.set(0, 0.95, 0.312), F.whip * Math.sin(t * 2.1) * S.wh * k)); }
    for (const e of E) e.o.quaternion.copy(e.mine); E[1].o.position.copy(E[1].mp); wrote = true;
    // ---- 4. hands and feet go where grip and pedal are now ----
    go(wheels);
    for (const x of H) { if (x.hand) continue; L.pin[x.k] = x.w; if (x.w > 0.001) L.to[x.k] = x.to.copy(x.at).applyMatrix4(x.on.matrixWorld); else L.to[x.k] = null; }
    // ---- 5. his body: with the bumps, into the bend, up and down, wide open for the landing ----
    let hold = o.wait ? 1 : q ? 1 : o.q ? 0.8 : A ? 0.3 : 0.42, lift = 0, fore = 0, tw = 0, tip = 0;
    if (st) { const on = !A && !fall && !o.wait, y = st.y, v = (y - S.y) / Math.max(1e-4, dt), far = Math.abs(y - S.y) > 1; if (dt > 1e-5 && !fresh && !far) { const a = cl((v - S.vy) / dt, -60, 60); S.a += (a - S.a) * ease(30, h); S.vy = v; } else if (far || fresh) { S.vy = 0; S.a = 0; } S.y = y;
      const P = F.bump, roll = R.cur === 'pump_roll' ? 0.35 : 1; for (let i = 0; i < 2; i++) { S.bv += (-P.w * P.w * S.b - 2 * P.z * P.w * S.bv - (on ? S.a * P.g * roll : 0)) * h / 2; S.b += S.bv * h / 2; } if (S.b < P.lim[0]) { S.b = P.lim[0]; S.bv = Math.max(0, S.bv); } else if (S.b > P.lim[1]) { S.b = P.lim[1]; S.bv = Math.min(0, S.bv); }
      const fast = cl(st.v / 17, 0, 1.2), sp = on ? fast * (0.55 * Math.sin(t * 17.3) * Math.sin(t * 2.7 + 1) + 0.45 * Math.sin(t * 29) * Math.sin(t * 4.1)) : 0; lift = S.b / 0.42 * 1.0 + 0.022 * sp;   // (parts of his leg; the ground hums in his knees)
      S.pitch += (st.pitch - S.pitch) * ease(5.5, h); const nod = on ? cl((st.pitch - S.pitch) / D, -14, 14) : 0; fore += nod * 0.6;   // (the bike climbs over a stone or a root: he stays level)
      const c = on && o.now ? o.now : 0, pre = on ? cl((o.bend || 0) - c, -1, 1) : 0; for (let i = 0; i < 2; i++) { S.prv += ((pre - S.pre) * 64 - 13.5 * S.prv) * h / 2; S.pre += S.prv * h / 2; } const G = F.bend; tw += G.twist * (S.pre + 0.35 * c); tip -= G.tip * S.pre; lift -= G.sink * Math.abs(S.pre) / 0.42; L.move(G.hip * S.pre * room, 0, 0);
      if (A && !fall) { const left = (1 - A.u) * (A.T || A.f.T), open = q || A.ok === false ? 0 : sm((0.42 - left) / 0.34); lift += 0.17 * open; fore -= 5 * open; }   // (long legs just before the wheels touch, so the knees have a way to go)
      if (S.q > 0.01) { const k = S.q, a = Math.sin(t * 2.1 + 0.5), b = Math.sin(t * 1.4 + 2); fore += 9 * k * a; tw += 10 * k * b; tip += 7 * k * Math.sin(t * 1.15); lift += 0.11 * k * Math.sin(t * 2.3 + 1.4); L.move(0.05 * room * k * Math.sin(t * 1.3), 0, 0.07 * room * k * Math.sin(t * 1.9 + 2)); }
      if (S.big > 0.01 && A && !fall) { fore -= 12 * S.big; lift += 0.1 * S.big; }
      { const k = Math.max(S.sup, 0.7 * S.wh) * (1 - Math.max(0, H[2].w)); if (k > 0.02 && A && !fall) { const c = F.kick * k * S.q * Math.sin(t * 5.2), g = 10 * S.big * S.sup; L.bend('legL', c + g, 0, 0); L.bend('legR', -c + g, 0, 0); L.bend('shinL', 10 * S.q * k * (1 + Math.sin(t * 5.2 + 1.2))); L.bend('shinR', 10 * S.q * k * (1 - Math.sin(t * 5.2 + 1.2))); } } }
    if (S.pk > 0.01) { const P = F.pedal; L.move(P.hip * S.ps * room, 0, 0); lift += (0.05 + P.bob * Math.cos(S.ph * 4 * Math.PI)) * S.pk; tip += 3 * S.ps; tw -= P.twist * S.ps; fore += 3 * S.pk; }   // (his weight goes from pedal to pedal)
    if (o.wait) { fore += 2 * Math.sin(t * 0.8); }
    L.move(0, lift * room, 0); L.bend('spine', fore * room, tw * room, tip * room); if (!fall) { const M = F.arms, k = S.q, g = S.big, w1 = Math.sin(t * 4.1), w2 = Math.sin(t * 2.6 + 1); for (let i = 0; i < 2; i++) { const a = 1 - Math.max(0, H[i].w), s = i ? -1 : 1; if (a < 0.02) continue; L.bend(i ? 'armR' : 'armL', a * (-(M.up + s * M.wave * 0.7 * w2) * k - M.big[0] * g), 0, -s * a * ((M.wide + s * M.wave * w1) * k + M.big[1] * g)); L.bend(i ? 'foreR' : 'foreL', a * k * 16 * (0.5 + 0.5 * Math.sin(t * 3.1 + i * 1.3))); } }
    L.amp.sink = fall || A ? 0.2 : o.wait ? 0.5 : 0.8; L.amp.lag = fall ? 1.35 : 1; L.low = 0.34; L.soft = A ? 0 : fall ? 22 : 26;
    if (o.wait) hold = 1; if (fall) hold = 0;
    L.update(rdt, { wdt: dt, hold, look: fall ? null : o.look || null, lookK: o.lookK ?? 1 }); G.H[0].w = Math.max(0, H[0].w); G.H[1].w = Math.max(0, H[1].w); G.hold(); fresh = false;
  };
  return B;
}
