// AQUA ISLANDS, the riders are alive (23 Dec 2026, Michal: "take every fox sport game and fix characters animations"). On top of the clips, with Coder 5's sports/toy/toylife.js and lifegrip.js:
// the jet ski works on the water under him and his knees take it; he goes down before the ramp and jumps off the lip; in the bend he hangs inside with his leg out, one arm in the air for balance;
// a trick opens and closes over the whole flight, big enough to be seen from behind; the landing goes through his knees.
//   const B = makeSkiLife(THREE, R, { seed, mass })      R = the rider of makeClipRider(). B.ok is false when the file has other bones
//   B.tick(dt, rdt, o)      instead of mixer.update(rdt), once a picture. dt = seconds of the world, rdt = of the pictures. o = { race, v (m/s), k (the turn, -1 left .. 1 right), run (0 .. 1 up the ramp), air, w (0 .. 1 of the
//                           flight), left (seconds to the water), trick (id or ''), u (0 .. 1 of the trick), side (1 / -1), q (a question is open), wait (he floats), turbo, look (Vector3, list, null), lookK, far }
//   B.hit(kind)             'land' · 'splash' (a bucket of water in the face) · 'wobble' · 'launch' · 'brake'
// Nothing is made anew while it runs.
import { makeLife } from '../toy/toylife.js?v=1';
import { makeGrip, way, go } from './lifegrip.js?v=1';
const D = Math.PI / 180, cl = (v, a, b) => (v < a ? a : v > b ? b : v), ease = (k, dt) => 1 - Math.exp(-k * dt), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
export const F = {
  hand: [0.14, 0.2], foot: [0.05, 0.12],                                  // (metres off the bar or the footwell: nearer than the first he holds on, farther than the second he has let go)
  chop: { y: 0.012, pitch: 1.5, roll: 1.6, every: [0.55, 1.5], up: 0.62, nose: 95, ahead: 0.24, rise: 0.13 },     // (the small water: always a little, and every second or so a wave: how fast it throws the ski up (m/s) and its nose (degrees/s); he stands up a moment before)
  legs: { w: 13, z: 0.5, run: -0.2, pop: 3.4, tuck: -0.07, reach: 0.2, land: -4.4, lim: [-0.24, 0.42] },          // (parts of his leg: down before the lip, the jump off it, knees up in the air, long legs before the water, the blow)
  bend: { hip: 0.2, twist: 13, tip: 12, sink: 0.07, leg: [0.42, 0.8], out: 40, fwd: 14, knee: -44 },
  arm: { up: 62, wide: 34, wave: 12, k: 0.5, wait: 0.35, T: 0.95, rest: [1.4, 3] },       // (one arm in the air: degrees up and out; from which turn on, after how long, for how long, the rest after it)
  air: { yaw: 13, pitch: 9, roll: 9 },                                    // (without a trick: how the ski swings under him)
  near: [18, 21], nearLow: [12, 15] };

// a clip that snaps open and then waits, played evenly: evenTime(clip) gives a list; at(list, u) = where in the clip (0 .. 1) he is at u of the trick. The fastest joint decides, k = how much of its hurry is taken away
export function evenTime(clip, k = 0.75, N = 48) { const T = clip.tracks.filter((t) => /\.quaternion$/.test(t.name) && !/^trick\./.test(t.name)).map((t) => ({ f: t.createInterpolant(new Float32Array(4)), p: null })), c = new Float32Array(N + 1); let sum = 0; for (let i = 0; i <= N; i++) { let m = 0; for (const t of T) { const q = t.f.evaluate(clip.duration * i / N * 0.9995); if (t.p) m = Math.max(m, 1 - Math.min(1, Math.abs(t.p[0] * q[0] + t.p[1] * q[1] + t.p[2] * q[2] + t.p[3] * q[3]))); t.p = [q[0], q[1], q[2], q[3]]; } sum += Math.acos(1 - m); c[i] = sum; }
  const out = new Float32Array(N + 1); for (let i = 0; i <= N; i++) c[i] = k * c[i] / (sum || 1) + (1 - k) * i / N; for (let i = 0, j = 0; i <= N; i++) { const w = i / N; while (j < N - 1 && c[j + 1] < w) j++; out[i] = Math.min(1, (j + Math.min(1, (w - c[j]) / Math.max(1e-6, c[j + 1] - c[j]))) / N); } return out; }
export const at = (list, u) => { const x = cl(u, 0, 1) * (list.length - 1), i = Math.min(list.length - 2, Math.floor(x)); return list[i] + (list[i + 1] - list[i]) * (x - i); };

export function makeSkiLife(THREE, R, { seed = 1, mass = 1 } = {}) {
  const sc = R.sc, n = (x) => sc.getObjectByName(x), top = n('trick'), ski = n('JetSki'), bar = n('SM_JetSki_Handlebar'), L = makeLife(sc, { seed, mass, soft: 0 }), none = { ok: false, L, hit() {}, cut() {}, tick(dt, rdt) { R.mixer.update(rdt); } };
  if (!L.ok || !top || !ski || !bar) return none;
  const V3 = THREE.Vector3, Q4 = THREE.Quaternion, H = [['handL', bar], ['handR', bar], ['footL', ski], ['footR', ski]].map(([k, on]) => ({ k, on, b: L.bones[k], ref: new V3(), at: new V3(), to: new V3(), w: 1, hand: /hand/.test(k) }));
  const G = makeGrip(THREE, L, [bar, bar], { at: 0.9 }), all = way(sc, [...H.map((x) => x.b), bar]), craft = way(top, [bar]), m4 = new THREE.Matrix4(), v1 = new V3(), v2 = new V3(), q1 = new Q4(), e1 = new THREE.Euler(0, 0, 0, 'YXZ'), low = new V3();
  const N = [top, ski].map((o) => ({ o, q: new Q4(), p: new V3(), mq: new Q4(), mp: new V3() })), rnd = (x) => { const s = Math.sin(x * 127.1 + seed * 11.7) * 43758.5453; return s - Math.floor(s); };
  let wrote = false, fresh = true, t = seed * 3.7, size = 1, room = 1;
  { const a = R.acts.ride; a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play(); R.mixer.update(0); sc.updateMatrixWorld(true); size = v1.setFromMatrixScale(ski.matrixWorld).x; for (const h of H) { v1.setFromMatrixPosition(h.b.matrixWorld); h.on.worldToLocal(h.ref.copy(v1)); if (!h.hand) low.addScaledVector(top.worldToLocal(v1), 0.5); }
    const U = L.bones, d = (a, b) => v1.setFromMatrixPosition(a.matrixWorld).distanceTo(v2.setFromMatrixPosition(b.matrixWorld)), r = Math.min(d(U.armL, U.handL) / (d(U.armL, U.foreL) + d(U.foreL, U.handL)), d(U.armR, U.handR) / (d(U.armR, U.foreR) + d(U.foreR, U.handR))); room = cl((r - 0.2) / 0.5, 0.35, 1); a.stop(); }   // (where hands and feet are when he rides; room: who holds the bar close to his chest has less way to go)
  const S = { y: 0, vy: 0, p: 0, vp: 0, r: 0, vr: 0, next: 0.6, pre: 0, lf: 0, lv: 0, air: false, run: 0, k: 0, kt: 0, leg: 0, arm: [0, 0], av: [0, 0], on: -1, at: 0, rest: 1, tr: 0, sh: 9, blip: 1.5, x: [0, 0, 0], X: [0, 0, 0], n: 0, w: 0, tu: 0, op: 0, in: 0 };
  const undo = () => { if (!wrote) return; for (const e of N) { if (e.o.quaternion.equals(e.mq)) e.o.quaternion.copy(e.q); if (e.o.position.equals(e.mp)) e.o.position.copy(e.p); } wrote = false; };
  const B = { ok: true, L, G, S, F, holds: H, room, cut() { fresh = true; L.cut(); G.cut(); for (const h of H) h.w = -1; Object.assign(S, { y: 0, vy: 0, p: 0, vp: 0, r: 0, vr: 0, lf: 0, lv: 0, leg: 0, on: -1, tr: 0, sh: 9, run: 0, pre: 0, k: 0, kt: 0, tu: 0, op: 0, in: 0 }); S.arm[0] = S.arm[1] = S.av[0] = S.av[1] = 0; },
    hit(kind) { if (fresh) return; /* (far away: nothing is saved up for later) */ sc.updateWorldMatrix(true, false); const f = v1.set(0, 0, 1).transformDirection(sc.matrixWorld), P = F.legs;
      if (kind === 'land') { S.lv = P.land; S.vp += 120; L.kick(f.x * 3.2, -5, f.z * 3.2); } else if (kind === 'splash') { S.sh = 0; S.vp -= 70; L.kick(-f.x * 5.5, 1.5, -f.z * 5.5); } else if (kind === 'wobble') { S.vr += 150 * (rnd(t) < 0.5 ? -1 : 1); S.vy += 0.5; S.lv -= 1; } else if (kind === 'launch') { S.vp -= 110; S.lv += 1; L.kick(-f.x * 5, 0, -f.z * 5); } else if (kind === 'brake') { S.vp += 120; L.kick(f.x * 4.5, 0, f.z * 4.5); } } };
  // the landing squashes the whole ski for a moment (o.root, wider and flatter): worked out without it, then the picture is squashed with him in it (a skewed frame turns the arms over)
  const sq = new V3(); B.tick = (dt, rdt, o = {}) => { const g = o.root; if (!g) return tick(dt, rdt, o); sq.copy(g.scale); g.scale.setScalar(1); tick(dt, rdt, o); g.scale.copy(sq); };
  const tick = (dt, rdt, o) => {
    G.undo(); L.undo(); undo(); R.mixer.update(rdt); if (o.far && (o.gone || S.in <= 0)) { if (!fresh) B.cut(); return; }
    const h = Math.min(0.05, Math.max(1e-4, rdt)); S.in = cl(S.in + (o.far ? -3 : 3) * h, 0, 1); const all1 = sm(S.in),   // (all of this comes and goes softly where a rider gets near or far)
      hw = Math.min(0.05, Math.max(1e-5, dt)), tk = o.air && o.trick ? o.trick : '', sd = o.side || 1; t += h;
    // ---- 1. where hands and feet are in the pose, seen from the bar and from the ski ----
    sc.parent.updateWorldMatrix(true, false); go(all); for (const x of H) { x.at.setFromMatrixPosition(x.b.matrixWorld).applyMatrix4(m4.copy(x.on.matrixWorld).invert()); const d = x.at.distanceTo(x.ref) * size, [a, b] = x.hand ? F.hand : F.foot, w = 1 - sm((d - a - (x.hand ? 0 : 0.06 * cl(x.w * 4 - 3, 0, 1))) / (b - a)); x.free = d > (a + b) / 2; x.raw = w; }
    // ---- 2. the ski on the water: small water all the time, a wave now and then, the nose up in the air ----
    const C = F.chop, wet = !o.air && !o.wait && o.race !== false, fast = cl((o.v || 0) / 17, 0, 1.25), ph = seed * 1.9;
    if (wet) { S.next -= hw * (0.5 + 0.5 * fast); if (S.next < 0 && !(o.run > 0)) { S.n++; S.next = mix(C.every[0], C.every[1], rnd(S.n)); const a = (0.65 + 0.6 * rnd(S.n + 0.3)) * fast; S.vy += C.up * a; S.vp -= C.nose * a; S.vr += 60 * a * (rnd(S.n + 0.6) - 0.5) * 2; } }
    if (o.wait) { S.blip -= h; if (S.blip < 0) { S.blip = 1.6 + 1.6 * rnd(t); S.vp -= 34; S.lv -= 0.5; } }   // (he plays with the throttle while he waits)
    S.pre += ((wet && S.next < C.ahead && !(o.run > 0) ? 1 : 0) - S.pre) * ease(11, h);
    for (let i = 0; i < 2; i++) { const g = h / 2; S.vy += (-150 * S.y - 9 * S.vy) * g; S.y += S.vy * g; S.vp += (-170 * S.p - 10 * S.vp) * g; S.p += S.vp * g; S.vr += (-150 * S.r - 8 * S.vr) * g; S.r += S.vr * g; }
    S.p = cl(S.p, -14, 14); S.r = cl(S.r, -13, 13); S.y = cl(S.y, -0.09, 0.12);
    const s1 = Math.sin(t * 9.3 + ph), s2 = Math.sin(t * 14.7 + 1.3 * ph), s3 = Math.sin(t * 3.1 + ph), c0 = wet ? fast : 0, I = o.wait ? 1 : 0;
    // what the ski does by itself: degrees nose down, to his left, right side down; metres up. Then the whole of him and the ski together (X)
    let px = S.p + C.pitch * (0.6 * s1 + 0.4 * s2) * c0 + I * 1.6 * Math.sin(t * 1.5 + ph), py = 0, pz = S.r + C.roll * (0.5 * Math.sin(t * 7.7 + ph) + 0.5 * s3) * c0 + I * 2.4 * Math.sin(t * 1.1 + ph), up = S.y + C.y * (0.5 * s2 + 0.5 * s1) * c0, X0 = 0, X1 = 0, X2 = 0;
    // ---- 3. legs: down before the lip, off it with a jump, knees up, long before the water, and through the blow ----
    const P = F.legs, A = !!o.air; if (A && !S.air) { S.lv += P.pop; S.tr = 0; } S.air = A; S.run += ((o.run > 0 ? sm(o.run * 1.25) : 0) - S.run) * ease(16, h);
    const open = A ? sm((0.44 - (o.left ?? 9)) / 0.3) : 0, aim = A ? mix(P.tuck, P.reach, open) : P.run * S.run + C.rise * S.pre; for (let i = 0; i < 2; i++) { S.lv += (P.w * P.w * (aim - S.lf) - 2 * P.z * P.w * S.lv) * h / 2; S.lf += S.lv * h / 2; } if (S.lf < P.lim[0]) { S.lf = P.lim[0]; S.lv = Math.max(0, S.lv); } else if (S.lf > P.lim[1]) { S.lf = P.lim[1]; S.lv = Math.min(0, S.lv); }
    let lift = S.lf, fore = 0, tw = 0, tip = 0, mx = 0, mz = 0, legX = 0, legZ = 0, kick = 0, armU = [0, 0], armW = [0, 0], armZ = [0, 0], free = [0, 0];
    S.op += (open - S.op) * ease(14, h); S.tu += ((o.turbo && wet ? 1 : 0) - S.tu) * ease(6, h); fore += 9 * S.run - 5 * S.pre - 6 * S.op - 3 * S.tu; mz -= 0.07 * S.tu;
    // ---- 4. the bend: he hangs inside, his inner leg out over the water ----
    const bd = F.bend, k = cl(o.k || 0, -1, 1) * (A ? 0.35 : 1), ak = Math.abs(k); S.k += (k - S.k) * ease(12, h); S.leg += ((wet ? sm((ak - bd.leg[0]) / (bd.leg[1] - bd.leg[0])) : 0) - S.leg) * ease(wet ? 7 : 11, h); const inn = S.k > 0 ? 1 : 0;
    mx -= bd.hip * S.k * room; tw -= bd.twist * S.k; tip += bd.tip * S.k; lift -= bd.sink * Math.abs(S.k); py -= 3 * S.k;
    // ---- 5. one arm in the air for balance: the outer one, in a long bend and now and then after a landing ----
    { const Q = F.arm; S.rest -= h; S.kt = wet && ak > Q.k ? S.kt + h : 0; if (S.on < 0 && S.rest < 0 && S.kt > Q.wait) { S.on = S.k > 0 ? 0 : 1; S.at = 0; } if (S.on >= 0) { S.at += h; if (S.at > Q.T * (0.8 + 0.5 * rnd(S.n)) || A || o.run > 0 || o.wait) { S.on = -1; S.rest = mix(Q.rest[0], Q.rest[1], rnd(t)); } }
      for (let i = 0; i < 2; i++) { S.av[i] += ((S.on === i ? 1 : 0) - S.arm[i]) * 90 * h - S.av[i] * 14 * h; S.arm[i] = cl(S.arm[i] + S.av[i] * h, 0, 1.12); const a = S.arm[i]; if (a > 0.01) { free[i] = Math.min(1, a * 1.5); armU[i] += a * (Q.up + Q.wave * Math.sin(t * 7 + i)); armW[i] += a * (Q.wide + Q.wave * Math.sin(t * 5.2 + 1)); } } }
    // ---- 6. in the air ----
    if (A) { const w = o.w || 0, u = tk ? cl(o.u || 0, 0, 1) : 0; S.tr += ((tk ? 1 : 0) - S.tr) * ease(12, h); const e = sm(u / 0.24) * (1 - sm((u - 0.72) / 0.24)), f = Math.sin(Math.PI * cl(w, 0, 1)) * (1 - S.tr), a = F.air;
      px -= a.pitch * f * Math.sin(w * 7 + ph); py += sd * a.yaw * f * Math.sin(w * 6.3); pz += sd * a.roll * f * Math.sin(w * 6.3 + 0.7); tip += sd * 6 * f; tw -= sd * 8 * f;
      if (tk === 'super') { X1 += sd * 46 * e; X2 -= sd * 16 * e; X0 -= 8 * e; px += 17 * e; up -= 0.1 * e; lift += 0.3 * e; fore -= 10 * e; const c = Math.sin(t * 11) * e; kick = c * 17; legX = 16 * e; }
      else if (tk === 'nohand') { X1 -= sd * 24 * e * Math.cos(u * 3); X0 += 16 * e; px += 9 * e; up -= 0.05 * e; lift += 0.36 * e; fore -= 24 * e; for (let i = 0; i < 2; i++) armZ[i] += e * (4 + 17 * Math.sin(t * 9 + i * 0.7)); }
      else if (tk === 'flip') { X2 += sd * 15 * e; lift += 0.28 * e; fore -= 14 * e; px -= 10 * e; mz -= 0.1 * e; }
      else if (tk === 'spin') { X2 -= sd * 20 * e; X0 -= 9 * e; lift += 0.14 * e; tip += sd * 14 * e; const i = sd > 0 ? 1 : 0; free[i] = Math.max(free[i], sm(e * 1.4)); armU[i] += 58 * e; armW[i] += 44 * e; } } else S.tr = 0;
    // ---- 7. a bucket of water in the face: thrown back, then he shakes it off ----
    S.sh += h; if (A && S.sh > 0.45 && S.sh < 0.6) S.sh = 0.45; const wetHead = sm((S.sh - 0.5) / 0.15) * (1 - sm((S.sh - 1.15) / 0.35)); if (wetHead > 0.01) L.bend('head', 6 * wetHead, 27 * Math.sin(S.sh * 24) * wetHead, 0); { const b = sm(S.sh / 0.12) * (1 - sm((S.sh - 0.3) / 0.4)); fore -= 13 * b; lift += 0.06 * b; }
    if (o.wait) { mx += 0.05 * Math.sin(t * 1.1 + ph); fore += 2.5 * Math.sin(t * 0.8); tip += 3 * Math.sin(t * 1.1 + ph); } if (o.cheer) { lift += 0.2 + 0.1 * Math.sin(t * 8.5); fore -= 7; tw += 8 * Math.sin(t * 4.2); }
    if (all1 < 1) { px *= all1; py *= all1; pz *= all1; up *= all1; X0 *= all1; X1 *= all1; X2 *= all1; lift *= all1; fore *= all1; tw *= all1; tip *= all1; mx *= all1; mz *= all1; legX *= all1; kick *= all1; for (let i = 0; i < 2; i++) { armU[i] *= all1; armW[i] *= all1; armZ[i] *= all1; free[i] *= all1; } }
    // ---- 8. the ski goes where it is now, hands and feet with it ----
    for (const e of N) { e.q.copy(e.o.quaternion); e.p.copy(e.o.position); e.mq.copy(e.q); e.mp.copy(e.p); }
    if (X0 || X1 || X2) N[0].mq.multiply(q1.setFromEuler(e1.set(X0 * D, X1 * D, X2 * D))); q1.setFromEuler(e1.set(px * D, py * D, pz * D)); N[1].mq.premultiply(q1); N[1].mp.sub(low).applyQuaternion(q1).add(low); N[1].mp.y += up / size;
    for (const e of N) { e.o.quaternion.copy(e.mq); e.o.position.copy(e.mp); } wrote = true;
    for (let i = 0; i < 4; i++) { const x = H[i], w = Math.min(x.raw, x.hand ? 1 - Math.min(1, free[i]) : 1 - (i - 2 === inn ? S.leg : 0)); x.w = x.w < 0 ? w : x.w + cl(w - x.w, -(x.hand ? 5 : 6) * h, (x.hand ? 3.6 : 4.5) * h); }
    for (let i = 0; i < 2; i++) { const g = G.H[i]; g.free = H[i].free; g.w = Math.max(0, H[i].w) * all1; }
    G.read(h); go(craft); for (const x of H) { if (x.hand) continue; L.pin[x.k] = Math.max(0, x.w); L.to[x.k] = x.w > 0.001 ? x.to.copy(x.at).applyMatrix4(x.on.matrixWorld) : null; }
    // ---- 9. the body ----
    if (S.leg > 0.01) { const a = S.leg * all1, s = inn ? 'R' : 'L', g = inn ? 1 : -1; L.bend('leg' + s, -bd.fwd * a, 0, -g * bd.out * a); L.bend('shin' + s, bd.knee * a); }
    if (legX || kick) { const a = 1 - Math.max(0, H[2].w); L.bend('legL', (legX + kick) * a, 0, 0); L.bend('legR', (legX - kick) * a, 0, 0); L.bend('shinL', 12 * Math.abs(kick) / 17 * a); L.bend('shinR', 12 * Math.abs(kick) / 17 * a); }
    for (let i = 0; i < 2; i++) { const a = 1 - Math.max(0, H[i].w), s = i ? -1 : 1; if (a > 0.02 && (armU[i] || armW[i] || armZ[i])) { L.bend(i ? 'armR' : 'armL', -armU[i] * a, s * armW[i] * a, s * armZ[i] * a); L.bend(i ? 'foreR' : 'foreL', -14 * a); } }
    L.move(mx * room, lift * room, mz * room); L.bend('spine', fore * room, tw * room, tip * room);
    L.k = all1; L.amp.sink = 0; L.amp.lag = A ? 0.8 : 1; L.low = 0.3; L.soft = 26; L.update(rdt, { wdt: dt, hold: o.wait ? 1 : A ? 0.25 : o.q ? 0.75 : 0.45, look: S.sh < 1.3 ? null : o.look || null, lookK: o.lookK ?? 1 }); for (let i = 0; i < 2; i++) G.H[i].w = Math.max(0, H[i].w) * all1; G.hold(); fresh = false;
  };
  return B;
}
