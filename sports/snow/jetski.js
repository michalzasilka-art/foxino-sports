// JETSKI (overnight 16 → 17 Dec 2026, plan pages 4–5, owner C1). A loud, splashy arcade race on the sea: throttle is automatic, drag left/right
// (or the arrow keys) to steer. Twenty questions on the way: three inflatable gates side by side, a word over each; ride through your answer at
// full speed (right = a 2 s turbo with a water jet, longer on every third right in a row; wrong = a splash of foam, no turbo, speed kept).
// Ramps and big waves throw him into the air: swipe up (or ↑ / W / space) for a trick, which fills the turbo meter. Pairs of buoys mark the fast
// line. Skimming past a foam barrel bursts it behind him, onto whoever follows. Three computer riders (Rob, Bruno, Holly) race on the same water;
// their wakes rock his jet ski, nobody is ever stopped dead. The run (17 Dec, the circuit): three laps of a 1.24 km loop through five zones (harbour,
// palm reef, sea cave, shipwreck bay, storm), each with its own play: kickers and a double jump, boost pads, a slalom, a narrow tunnel, a ramp
// shortcut round a sandbar, rolling storm waves, walled hairpins; the 20 gates spread over the laps, in new places each lap. The question strip is the shared sports/snow/fastask.js: no pause, no slow motion; no hazard hits him while a question is up.
// The water is the star. ONE wave function (WAVES below) moves both the water you see (its vertex shader is written from the same table)
// and everything floating on it (the jet skis, gates, buoys, barrels, ramps), so nothing ever floats above or sinks into the surface it is drawn on.
// Models: Blender lane A (B1) in models/jetski/ (jetski, gate, island, ramp); grey stand-ins when one is missing.

import { makeFastAsk } from './fastask.js?v=3';
import { QL } from '/sports/perf.js?v=4';
import { isMuted } from '/penalty/sound.js';
import { MOODS } from '../mood.js?v=4';   // (the same module the engine uses)
import * as K from '../podium-kit.js?v=1'; import { mergeGeometries } from '/penalty/lib/BufferGeometryUtils.js';   // (the finish podium's shared pieces)   // (the game's mute button)   // (Low / Medium / High: the engine sets the resolution, shadows and haze; here the water grid, the spray and the rain, how far scenery is drawn)

const NG = 20, LAPS = 3, OPEN = 118;   // (OPEN: the question comes up 118 m before its gates: ≥ 4.4 s even at full turbo)
const GX = [-6.3, 0, 6.3], GCLR = 1.85, LANE = 15;
// (B1's v3 jet ski is Foxino size, 1.49 m: the ramps go to 0.65 (B1's advice), the wake and the jet start at its stern)
const RK = 0.65, RL = 6 * RK, RH = 1.52 * RK, RW = 2.1 * RK + 0.15, STERN = 0.8, SK = 0.58;   // (the three gates' centres across the lane, half their clear opening; the lane's half-width)
const V_CRUISE = 20.5, V_TURBO = 26.5, GRAV = 21;
const SECTIONS = [   // amp: the swell; col / deep: the water's crest and trough colours; dark: the light (the cave); wall: the lane's half-width
  { name: 'HARBOUR', hint: 'Steer through the gates', amp: 0.35, col: 0x2a9fd8, deep: 0x11507e, dark: 1, wall: LANE },
  { name: 'PALM REEF', hint: 'Weave round the buoys!', amp: 0.45, col: 0x2fd2cc, deep: 0x13809a, dark: 1, wall: LANE },
  { name: 'SEA CAVE', hint: 'A narrow tunnel!', amp: 0.3, col: 0x2a86a8, deep: 0x0b3350, dark: 0.42, wall: 10.5 },
  { name: 'SHIPWRECK BAY', hint: 'Jump! Take the shortcut!', amp: 0.75, col: 0x2a8fc0, deep: 0x0f4a72, dark: 0.95, wall: LANE },
  { name: 'STORM', hint: 'Ride the big waves!', amp: 1.3, col: 0x3d7a96, deep: 0x16344c, dark: 0.62, wall: LANE },
];
const TRICKS = [{ id: 'spin', name: '360 SPIN!', dur: 0.62 }, { id: 'flip', name: 'BACKFLIP!', dur: 0.72 }, { id: 'super', name: 'SUPERMAN!', dur: 0.6 }, { id: 'nohand', name: 'NO HANDS!', dur: 0.5 }];
// ---------- the one wave function: a sum of travelling waves (height in metres at world x, z, time t; `amp` scales them all) ----------
const WAVES = [   // dir (unit), wavelength m, height m, speed m/s
  { d: [0.96, 0.28], l: 34, a: 0.55, c: 5.2 },
  { d: [-0.42, 0.91], l: 21, a: 0.32, c: 4.1 },
  { d: [0.62, -0.78], l: 13, a: 0.16, c: 3.3 },
  { d: [-0.85, -0.53], l: 7.5, a: 0.07, c: 2.4 },
];
for (const w of WAVES) { w.k = 2 * Math.PI / w.l; w.w = w.k * w.c; }
function waveH(x, z, t, amp) { let h = 0; for (const w of WAVES) h += w.a * Math.sin(w.k * (w.d[0] * x + w.d[1] * z) - w.w * t); return h * amp + (ROL.length ? rollH(x, z, t) : 0); }   // (+ the storm's rollers, full size whatever the swell)
// the same table, written out as GLSL: h and its slope (dh/dx, dh/dz)
const GLSL_WAVES = `uniform float uT; uniform float uAmp; uniform vec4 uRP[4]; uniform vec4 uRF[4];
vec3 waveHD(vec2 p) { vec3 r = vec3(0.0); float ph;
${WAVES.map((w) => `  ph = ${w.k.toFixed(6)} * (${w.d[0].toFixed(4)} * p.x + ${w.d[1].toFixed(4)} * p.y) - ${w.w.toFixed(6)} * uT; r.x += ${w.a.toFixed(4)} * sin(ph); r.yz += ${(w.a * w.k).toFixed(6)} * cos(ph) * vec2(${w.d[0].toFixed(4)}, ${w.d[1].toFixed(4)});`).join('\n')}
  r *= uAmp;
  for (int i = 0; i < 4; i++) { vec4 P = uRP[i]; if (P.z <= 0.0) continue; vec2 d = p - P.xy; float a = dot(d, uRF[i].xy), b = abs(dot(d, uRF[i].zw));
    float e = P.z * exp(-a * a / (P.w * P.w)) * (1.0 - smoothstep(16.0, 24.0, b)) * step(abs(a), 20.0); r.x += e; r.yz += (-2.0 * a / (P.w * P.w)) * e * uRF[i].xy; }
  return r; }`;

const S = { s: 0, x: 0, y: 0, vx: 0, vy: 0, v: 0, air: false, pts: 0, right: 0, phase: 'menu', turboT: 0, splashT: 0, roll: 0, pitch: 0, yawOff: 0,
  gates: [], riders: [], items: [], input: { on: false, tx: null }, amp: 0.35, place: 1, meter: 0 };
export const _S = S;
if (typeof window !== 'undefined') window.JETSKI = S;   // (tests)
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const hh = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const QS = typeof location !== 'undefined' ? new URLSearchParams(location.search) : new URLSearchParams('');
const BOT = QS.get('bot') || '', HOW = QS.get('how') || 'ride';   // (tests: ?how=tap|world tries fastask's other two ways)
const PLACE = ['', '1st', '2nd', '3rd', '4th'];
const FROM = Math.max(0, Math.min(4, +QS.get('from') || 0)), FROM_LAP = Math.max(1, Math.min(LAPS, +QS.get('lap') || 1)), BARE = QS.get('bare') === '1';   // (tests: ?from=0..4 starts at that zone, ?lap=1..3 in that lap, its next gate next; ?bare=1 hides Foxino and the riders to measure the world's triangles)

// ---------- the circuit (17 Dec, the lead's brief): a closed loop of about 1.2 km raced three times. A centripetal Catmull-Rom curve through
// these points (metres), resampled every metre. Its left and right bends: the reef's long sweep, the wreck bay's S-bends, the storm's hairpin.
// Race distance s runs 0 → L over the three laps; u = s mod C is the place on the loop (the scenery and the floating course sit at a u, the gates at an s).
function makeLoop() {
  const PTS = [[0, 0], [0, 99], [-22.5, 171], [-81, 211.5], [-130.5, 261], [-121.5, 324], [-54, 355.5], [36, 360], [112.5, 342], [160.2, 292.5], [151.2, 229.5], [171, 166.5], [160.2, 103.5], [162, 36], [124.2, -36], [70.2, -72], [8, -62]];
  const crp = (p0, p1, p2, p3, t) => { const d = (p, q) => Math.sqrt(Math.hypot(q[0] - p[0], q[1] - p[1])) || 1e-3, t1 = d(p0, p1), t2 = t1 + d(p1, p2), t3 = t2 + d(p2, p3), tt = t1 + (t2 - t1) * t;
    const Lp = (A, B, ta, tb) => [((tb - tt) * A[0] + (tt - ta) * B[0]) / (tb - ta), ((tb - tt) * A[1] + (tt - ta) * B[1]) / (tb - ta)];
    const A1 = Lp(p0, p1, 0, t1), A2 = Lp(p1, p2, t1, t2), A3 = Lp(p2, p3, t2, t3); return Lp(Lp(A1, A2, 0, t2), Lp(A2, A3, t1, t3), t1, t2); };
  const n = PTS.length, D = []; for (let i = 0; i < n; i++) for (let j = 0; j < 120; j++) D.push(crp(PTS[(i - 1 + n) % n], PTS[i], PTS[(i + 1) % n], PTS[(i + 2) % n], j / 120));
  const cum = [0]; let len = 0; for (let i = 1; i <= D.length; i++) { const a = D[i - 1], b = D[i % D.length]; len += Math.hypot(b[0] - a[0], b[1] - a[1]); cum.push(len); }
  const C = Math.round(len), X = new Float32Array(C + 1), Z = new Float32Array(C + 1), YAW = new Float32Array(C + 1), K = new Float32Array(C); let k = 0;
  for (let i = 0; i <= C; i++) { const ss = (i % C) * len / C; if (i % C === 0) k = 0; while (cum[k + 1] < ss) k++; const f = (ss - cum[k]) / (cum[k + 1] - cum[k]), a = D[k], b = D[(k + 1) % D.length]; X[i] = a[0] + (b[0] - a[0]) * f; Z[i] = a[1] + (b[1] - a[1]) * f; }
  let prev = 0; for (let i = 0; i <= C; i++) { let y = Math.atan2(X[(i + 1) % C] - X[(i - 1 + C) % C], Z[(i + 1) % C] - Z[(i - 1 + C) % C]); y += 2 * Math.PI * Math.round((prev - y) / (2 * Math.PI)); YAW[i] = prev = y; }   // (unwrapped: one turn more at the end)
  for (let i = 0; i < C; i++) K[i] = (YAW[Math.min(C, i + 4)] - YAW[Math.max(0, i - 4)]) / (Math.min(C, i + 4) - Math.max(0, i - 4));   // (the bend: 1 / radius)
  return { C, X, Z, YAW, K };
}
function makePath() {   // (the race's frame at any s: where the loop is, which way it runs; +r is his left)
  const { X, Z, YAW } = LOOP, at = (u, k) => { const i = Math.floor(u), f = u - i; return k[i] + (k[i + 1] - k[i]) * f; };
  return { frame(s, o = {}) { const u = ((s % C) + C) % C; o.x = at(u, X); o.z = at(u, Z); o.yaw = at(u, YAW); o.fx = Math.sin(o.yaw); o.fz = Math.cos(o.yaw); o.rx = -o.fz; o.rz = o.fx; return o; } };
}
const LOOP = makeLoop(), C = LOOP.C, ARCH = 10, L = LAPS * C + ARCH;   // (the start and finish arch is 10 m into the loop: the grid waits behind it)
const uOf = (s) => ((s % C) + C) % C, wrapD = (d) => ((d % C) + C * 1.5) % C - C / 2;   // (a place on the loop; a distance along it, the short way round)
const occ = (o, s) => Math.round((s - o.s) / C), isDone = (o, s) => o.dk === occ(o, s);   // (each lap passes every piece again: done is per pass)
const lapOf = (s) => cl(Math.floor((s - ARCH) / C) + 1, 1, LAPS);
// the zones round the loop (u, metres): the harbour (start and finish), the palm reef's slalom and long sweep, the sea cave's narrow tunnel,
// the wreck bay's kickers, double jump and shortcut, the storm's rolling waves and walled hairpin
const ZONES = [[1170, 190], [190, 440], [440, 640], [640, 900], [900, 1170]], ZU = (k) => ZONES[k][0];
const secOf = (s) => { const u = uOf(s); for (let k = 1; k < 5; k++) if (u >= ZONES[k][0] && u < ZONES[k][1]) return k; return 0; };
const T0 = 485, T1 = 585, TW = 6.8;   // (the narrow cave tunnel: u from, to; its half-width)
const SPLIT = [868, 905];   // (the shortcut: a sandbar splits the lane; on his left the kicker line, quicker but narrow)
// the lane's half-width at each metre: 15 on open water, 13 on the walled bends (radius under 75 m), the tunnel's 6.8 (with a 40 m funnel each side); WALLED: inflatable walls along it
const WALLW = new Float32Array(C), WALLED = new Uint8Array(C);
{ const raw = new Float32Array(C); for (let u = 0; u < C; u++) { const bend = Math.abs(LOOP.K[u]) > 1 / 75 && !(u > SPLIT[0] - 20 && u < SPLIT[1] + 10);
    raw[u] = Math.abs(((u - ARCH + C * 1.5) % C) - C / 2) < 9 ? 13.6 : u > T0 - 40 && u < T1 + 40 ? LANE - (LANE - TW) * sstep(T0 - 40, T0, u) * (1 - sstep(T1, T1 + 40, u)) : bend ? 13 : LANE; WALLED[u] = bend || (u > T0 - 40 && u < T1 + 40) ? 1 : 0; }
  for (let u = 0; u < C; u++) { let a = 0; for (let j = -10; j <= 10; j++) a += raw[(u + j + C) % C]; WALLW[u] = Math.min(raw[u], a / 21); }   // (smoothed, never wider than its own)
  for (let u = 0; u < C; u++) if (WALLED[u] && !WALLED[(u + C - 1) % C]) for (let j = 1; j <= 6; j++) WALLED[(u - j + C) % C] = 1; }
const wallAt = (s) => WALLW[Math.floor(uOf(s))];
// the storm's rolling waves: big smooth swells across the lane that throw him (and everyone) into the air; drawn by the water's shader too
const CKIT = ['circuit-kicker', 'circuit-boost', 'circuit-wall', 'circuit-slalom', 'circuit-pontoon', 'circuit-sandbar', 'cave-narrow', 'hoop'];   // (B1's circuit kit files that have landed in models/jetski/ (kicker, boost, wall, slalom, pontoon, sandbar, cave-narrow); the rest are grey boxes)
const ROLLERS = [950, 980, 1010, 1040].map((u) => ({ u, a: 2.1, sg: 6 })), ROL = [];   // (ROL: them in world xz; the shader gets the same four)
for (const r of ROLLERS) { const u = r.u, y = LOOP.YAW[u], fx = Math.sin(y), fz = Math.cos(y); ROL.push({ x: LOOP.X[u], z: LOOP.Z[u], fx, fz, rx: -fz, rz: fx, A: r.a, a0: r.a, sg: r.sg }); }
function rollH(x, z, t) { let h = 0; for (const r of ROL) { const dx = x - r.x, dz = z - r.z, a = dx * r.fx + dz * r.fz, b = Math.abs(dx * r.rx + dz * r.rz); if (b > 24 || Math.abs(a) > 20) continue; h += r.A * Math.exp(-(a * a) / (r.sg * r.sg)) * (1 - sstep(16, 24, b)); } return h; }
// what floats on the loop (u, his x; +x is his left): kickers and ramps, the double jump, boost pads, the reef's slalom, the shortcut's sandbar, foam barrels
function makeCourse() {
  const it = [], add = (o) => { it.push(o); return o; };
  add({ t: 'ramp', s: 60, x: 0, k: RK });   // (the harbour: a small ramp to learn the jump on)
  for (const x of [-4.5, 4.5]) add({ t: 'boost', s: 142, x });
  [3, -3, 3, -3, 3].forEach((x, j) => add({ t: 'slalom', s: 210 + j * 13, x, j }));   // (the reef: round each buoy on its outside)
  add({ t: 'boost', s: 432, x: 0 });
  add({ t: 'boost', s: 535, x: 0 });   // (in the tunnel)
  add({ t: 'ramp', s: 760, x: 0, k: 1.0, kick: true });   // (the wreck bay's big kicker)
  add({ t: 'hoop', s: 774, x: 0, y: 4.9, r: 2.55 });   // (and a ring to fly through at the top of the jump)
  for (const s of [805, 831]) add({ t: 'ramp', s, x: -4, k: 0.85, dbl: true });   // (the double jump: he lands on the second one and goes again)
  add({ t: 'div', s: (SPLIT[0] + SPLIT[1]) / 2, a: SPLIT[0], b: SPLIT[1], x: 0, w: 2.2 });
  add({ t: 'ramp', s: 874, x: 6.5, k: 0.85, cut: true }); add({ t: 'boost', s: 897, x: 6.5, cut: true });   // (the shortcut: the kicker line onto a boost)
  [[1062, 4], [1071, -2], [1080, 5]].forEach(([s, x]) => add({ t: 'barrel', s, x }));   // (the storm: foam barrels after the rollers)
  add({ t: 'boost', s: 1202, x: 0 });   // (out of the hairpin: onto the home straight)
  for (const o of it) if (o.t === 'ramp') { o.L = 6 * o.k; o.H = 1.52 * o.k; o.W = 2.1 * o.k + 0.15; }
  return it;
}
// the 20 gates: spread evenly over the three laps, each moved to the nearest place clear of the features (so each lap has them in new places)
function gatePlaces(items) {
  const EX = [[ARCH - 12, ARCH + 15]];   /* (+ where the lane is under 9.2 m: the tunnel and its funnels have no room for three gates) */
  for (let u = 0, a = -1; u <= C; u++) { const n = u < C && WALLW[u] < 9.2; if (n && a < 0) a = u; if (!n && a >= 0) { EX.push([a - 4, u + 4]); a = -1; } }
  EX.push( [SPLIT[0] - 8, SPLIT[1] + 6]);
  for (const o of items) { if (o.t === 'ramp') EX.push([o.s - 8 - o.L / 2, o.s + 30]); else if (o.t === 'boost') EX.push([o.s - 40, o.s + 8]);   /* (a boost just after a gate carries him through the pure play and eats the next question's time) */ else if (o.t === 'slalom') EX.push([o.s - 7, o.s + 7]); else if (o.t === 'barrel') EX.push([o.s - 5, o.s + 6]); }
  for (const r of ROLLERS) EX.push([r.u - 10, r.u + 14]);
  const bad = (s) => { const u = uOf(s); return EX.some(([a, b]) => (u >= a && u <= b) || (u + C >= a && u + C <= b) || (u - C >= a && u - C <= b)); };
  /* the solved layout (17 Dec): every gap >= 165 m, so the 3.15 s of pure play after an answer still leaves the next question its full 118 m; 6/7/7 a lap, no gate in the 40 m before a boost pad.
     Free water is short (ramps, tunnel, rollers), so a few spots come back on another lap: the pocket between the big kicker and the double jump is used every lap. Checked against the features; any clash -> the placer below */
  const PRE = [154, 365, 608, 792, 995, 1161, 1329, 1508, 1681, 1847, 2029, 2206, 2379, 2577, 2775, 2940, 3105, 3270, 3471, 3637];
  if (PRE.length === NG && PRE.every((s, i) => !bad(s) && s < L - 60 && (!i || s - PRE[i - 1] >= 160))) return PRE;
  const lo0 = 132, hi0 = L - 70, g = []; for (let i = 0; i < NG; i++) { const s0 = lo0 + i * (hi0 - lo0) / (NG - 1); let b = null; for (let d = 0; d < 120 && b == null; d++) for (const s1 of [s0 + d, s0 - d]) if (b == null && !bad(s1)) b = s1; g.push(Math.round(b)); }
  for (let it = 0; it < 40; it++) for (let i = 0; i < NG; i++) { const lo = i ? g[i - 1] : -1e9, hi = i < NG - 1 ? g[i + 1] : 1e9; let best = g[i], bv = -1;
    for (let s1 = Math.max(lo0, lo + 1); s1 <= Math.min(hi0, hi - 1); s1++) { if (bad(s1)) continue; let v = Math.min(s1 - lo, hi - s1); for (let j = 0; j < NG; j++) if (j !== i && Math.abs(wrapD(s1 - g[j])) < 45) v -= 80;   /* (and away from the other laps' gates: a new place each lap) */ if (v > bv) { bv = v; best = s1; } } g[i] = best; }
  return g;
}

export default {
  id: 'jetski', blurb: 'Three laps round a sea circuit! Drag to steer, hit the kickers and boost pads, swipe up for tricks and ride through the gate with the right word for a turbo.',
  look2: true, mood: MOODS.ocean ? 'ocean' : 'day', moodSeed: 2.1,   // (the lead's ocean preset in mood.js; 'day' on a branch without it)
  light: { sunDir: [-0.4, 0.8, 0.45], fog: [90, 420], env: 0.7, flakes: 0 },
  bestShown: (s) => `${s} points`, bestKey: 'jetski1',
  async build(E, prog) {
    const { THREE } = E; S.path = makePath(); const P = S.path, fr = {}; _c = new THREE.Color(); _c2 = new THREE.Color(); _v = new THREE.Vector3();
    S.FA = makeFastAsk(E, { total: NG, burst: 'drops', gap: 3.15 });   // (a hair over the 3 s of pure play, so a frame's rounding never makes it 2.99)
    prog(5, 'Filling the sea…');
    const load = (n) => E.loadGLB(`models/jetski/${n}.glb?v=3`).then((g) => g.scene).catch((e) => { console.warn('jetski model', n, e); return null; });
    const WKN = ['island-small', 'palm', 'rock-a', 'rock-b', 'rock-stack', 'cave-tunnel', 'cave-mouth', 'crystal', 'wreck', 'pier', 'boat', 'lighthouse', ...CKIT];   // (B1's world kit; his circuit kit as its files land (CKIT))   // (B1's world kit)
    const [[skiM, gateM, islandM, rampM, buoyM2, barrelM2, archM], wkL] = await Promise.all([Promise.all(['jetski', 'gate', 'island', 'ramp', 'buoy', 'barrel', 'finish-arch'].map((n) => (n === 'jetski' && FOX_ON ? null : load(n)))), Promise.all(WKN.map(load))]), wk = {}; WKN.forEach((n, i) => { wk[n] = wkL[i]; });
    prog(25, 'Filling the sea…');
    // ---- the water: one grid patch that travels with the camera; the vertex shader lifts it with waveHD, the fragment shader lights it with its slope
    const party = !!(E.MP && E.MP.on), seg = QL.level === 'low' ? [36, 54] : party ? [40, 60] : QL.level === 'medium' ? [46, 69] : [54, 81],   /* (a party game draws the friend's full Foxino: the water takes Medium's grid on High there, -2.4k triangles) */ geo = new THREE.PlaneGeometry(220, 330, seg[0], seg[1]); geo.rotateX(-Math.PI / 2); geo.translate(0, 0, 120);   // (66 × 99 × 2 = 13k triangles; most of it ahead of the camera)
    const wm = new THREE.MeshStandardMaterial({ color: SECTIONS[0].col, roughness: 0.18, metalness: 0.05, envMapIntensity: 1.0 });
    const U = S.waterU = { uRP: { value: ROL.map((r) => new THREE.Vector4(r.x, r.z, r.A, r.sg)) }, uRF: { value: ROL.map((r) => new THREE.Vector4(r.fx, r.fz, r.rx, r.rz)) }, uT: { value: 0 }, uAmp: { value: 0.35 }, uDeep: { value: new THREE.Color(SECTIONS[0].deep) }, uFoam: { value: new THREE.Color(0xf4fbff) } };
    wm.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, U);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${GLSL_WAVES}\nvarying vec3 vWP; varying float vH;`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>\n vec4 wp0 = modelMatrix * vec4(transformed, 1.0); vec3 hd = waveHD(wp0.xz); transformed.y += hd.x; vH = hd.x; vWP = wp0.xyz;`);
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${GLSL_WAVES}\nuniform vec3 uDeep; uniform vec3 uFoam; varying vec3 vWP; varying float vH;
        float hs1(vec2 i) { return fract(sin(dot(i, vec2(12.9898, 78.233))) * 43758.5453); }
        float vnz(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hs1(i), hs1(i + vec2(1.0, 0.0)), f.x), mix(hs1(i + vec2(0.0, 1.0)), hs1(i + vec2(1.0, 1.0)), f.x), f.y); }`)
        .replace('#include <color_fragment>', `#include <color_fragment>\n vec3 hdF = waveHD(vWP.xz); float hn = hdF.x / max(0.2, uAmp);
          diffuseColor.rgb = mix(uDeep, diffuseColor.rgb, clamp(0.5 + 0.55 * hn, 0.0, 1.0));   // (troughs deep, crests lighter)
          float fn = vnz(vWP.xz * 0.8 + vec2(uT * 0.35, uT * 0.2)) * 0.6 + vnz(vWP.xz * 2.4 - vec2(uT * 0.5, 0.0)) * 0.4;
          float fn2 = vnz(mat2(0.8, -0.6, 0.6, 0.8) * vWP.xz * 1.3 + uT * 0.25); float crest = smoothstep(0.7, 1.1, hn + 0.2 * fn) * smoothstep(0.45, 0.7, 0.5 * fn + 0.5 * fn2);
          diffuseColor.rgb = mix(diffuseColor.rgb, uFoam, crest * 0.7);   // (soft foam patches on the crests, drifting)
          // small ripples: in the light only (they never move the surface), for the glitter
          float r1 = 2.03 * (0.8 * vWP.x + 0.6 * vWP.z) - 5.6 * uT, r2 = 3.31 * (-0.5 * vWP.x + 0.87 * vWP.z) - 7.1 * uT; vec2 rip = (0.6 + 0.4 * uAmp) * (0.07 * cos(r1) * vec2(0.8, 0.6) + 0.05 * cos(r2) * vec2(-0.5, 0.87));`)
        .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>\n normal = normalize((viewMatrix * vec4(normalize(vec3(-hdF.y - rip.x, 1.0, -hdF.z - rip.y)), 0.0)).xyz);`);
    };
    S.water = new THREE.Mesh(geo, wm); S.water.name = 'Water'; S.water.frustumCulled = false; S.water.userData.noCast = true; E.scene.add(S.water);
    prog(40, 'Blowing up the gates…');
    // ---- the gates: three inflatable arches side by side in the slots' colours (B1's gate.glb, the banner is where the word goes), every GAP metres
    const gateProto = (k) => { const c = new THREE.Color(S.FA.COLORS[k]);
      if (gateM) { const g = gateM.clone(true); g.traverse((o) => { if (!o.isMesh) return; o.userData.noCast = true; o.material = o.material.clone(); if (/Frame|Straps/.test(o.name)) o.material.color.lerp(c, o.name.includes('Frame') ? 0.9 : 0.5); if (o.material.emissive) { o.material.emissive.copy(c); o.material.emissiveIntensity = 0; } }); return g; }
      const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.45, emissive: c, emissiveIntensity: 0 }), post = new THREE.CylinderGeometry(0.4, 0.45, 3.4, 10);
      for (const sd of [-1, 1]) { const p = new THREE.Mesh(post, m); p.position.set(sd * 2.2, 1.6, 0); g.add(p); } const b = new THREE.Mesh(new THREE.BoxGeometry(3.8, 0.9, 0.3), new THREE.MeshStandardMaterial({ color: 0xffffff })); b.position.y = 2.5; g.add(b); return g; };
    const protos = [0, 1, 2].map(gateProto);
    S.items = makeCourse(); const GP = gatePlaces(S.items);
    for (let i = 0; i < NG; i++) { const s = GP[i]; P.frame(s, fr); const set = GX.map((x, k) => { const g = protos[k].clone(true); g.position.set(fr.x + fr.rx * x, 0, fr.z + fr.rz * x); g.rotation.y = fr.yaw; E.scene.add(g); return g; });
      S.gates.push({ s, set, i, done: false, ph: hh(i) * 6, gap: i ? s - GP[i - 1] : 250 }); }
    S.gateMats = []; for (const p of protos) p.traverse((o) => { if (o.isMesh && o.material.emissive) S.gateMats.push(o.material); });   // (clones share the protos' materials: they glow a little in the cave)
    // ---- the floating course: ramps (B1's ramp.glb), buoy pairs, foam barrels
    const buoyG = new THREE.SphereGeometry(0.5, 8, 5), buoyM = [new THREE.MeshStandardMaterial({ color: 0xff5a4a, roughness: 0.5 }), new THREE.MeshStandardMaterial({ color: 0xffd23a, roughness: 0.5 })];
    const barrelG = new THREE.CylinderGeometry(0.55, 0.55, 1.2, 10), barrelM = new THREE.MeshStandardMaterial({ color: 0xff8a2a, roughness: 0.5 }), bandM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5 }), bandG = new THREE.CylinderGeometry(0.57, 0.57, 0.18, 10);
    const foamG = new THREE.IcosahedronGeometry(1, 2), foamM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, transparent: true, opacity: 0.9, flatShading: false });
    const ck = (n) => wk[n] || null, kickM = ck('circuit-kicker'), boostM = ck('circuit-boost'), slalomM = ck('circuit-slalom'), sandM = ck('circuit-sandbar'), hoopM = ck('hoop');
    const chev = (() => { const sh = new THREE.Shape([[-1.4, -0.7], [0, 0.5], [1.4, -0.7], [1.4, -0.05], [0, 1.15], [-1.4, -0.05]].map(([x, y]) => new THREE.Vector2(x, y))), g = new THREE.ShapeGeometry(sh); g.rotateX(-Math.PI / 2); return g; })();
    const chevM = new THREE.MeshBasicMaterial({ color: 0xffd23a, toneMapped: false, side: THREE.DoubleSide }); chevM.name = 'Boost';
    const padG = new THREE.PlaneGeometry(3.2, 5); padG.rotateX(-Math.PI / 2); const padM = new THREE.MeshStandardMaterial({ color: 0x1d3f8a, roughness: 0.5, transparent: true, opacity: 0.75, depthWrite: false });
    S.boostMats = [];
    const sandG = new THREE.SphereGeometry(1, 18, 6), sandMat = new THREE.MeshStandardMaterial({ color: 0xeed49a, roughness: 0.95 });
    for (const o of S.items) {
      P.frame(o.s, fr); o.wx = fr.x + fr.rx * o.x; o.wz = fr.z + fr.rz * o.x; o.yaw = fr.yaw; const g = new THREE.Group(); g.position.set(o.wx, 0, o.wz); g.rotation.y = fr.yaw;
      if (o.t === 'boost') { if (boostM) { const m = boostM.clone(true); g.add(m); m.traverse((q) => { if (q.isMesh && /Boost/.test(q.material.name)) { q.material = q.material.clone(); S.boostMats.push(q.material); } }); }
        else { const pad = new THREE.Mesh(padG, padM); pad.position.y = 0.04; pad.renderOrder = 1; g.add(pad); for (let j = 0; j < 3; j++) { const c = new THREE.Mesh(chev, chevM); c.position.set(0, 0.07, -1.5 + j * 1.45); g.add(c); } } }   // (grey-box: a dark pad with three yellow chevrons)
      else if (o.t === 'slalom') { if (slalomM) g.add(slalomM.clone(true)); else { const m = new THREE.Mesh(new THREE.ConeGeometry(0.42, 1.6, 10), new THREE.MeshStandardMaterial({ color: o.x > 0 ? 0xff5a4a : 0xffd23a, roughness: 0.5 })); m.position.y = 0.55; g.add(m);
        const f = new THREE.Mesh(new THREE.PlaneGeometry(0.55, 0.38), new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide })); f.position.set(0, 1.25, -0.3); f.rotation.y = Math.PI / 2; g.add(f); } o.r = 0.9; }
      else if (o.t === 'hoop') { if (hoopM) { const m = hoopM.clone(true); m.position.y = o.y - 5.5; g.add(m); } else { const m = new THREE.Mesh(new THREE.TorusGeometry(o.r + 0.3, 0.3, 8, 24), new THREE.MeshStandardMaterial({ color: 0xff8a2a, roughness: 0.4 })); m.position.y = o.y; g.add(m); } }   /* (B1's ring: its centre at 5.5 in the file) */
      else if (o.t === 'div') { if (sandM) g.add(sandM.clone(true)); else { const f2 = {}; for (let j = 0; j < 6; j++) { const sj = o.a + (o.b - o.a) * (j + 0.5) / 6; P.frame(sj, f2); const dx = f2.x - o.wx, dz = f2.z - o.wz, c = Math.cos(-fr.yaw), sn = Math.sin(-fr.yaw), m = new THREE.Mesh(sandG, sandMat);   /* (six mounds along the path's own bend, so the bank is where he bumps into it) */
          m.scale.set(o.w + 0.4 - (j === 0 || j === 5 ? 0.7 : 0), 0.55, (o.b - o.a) / 12 + 1.2); m.position.set(dx * c + dz * sn, -0.05, -dx * sn + dz * c); m.rotation.y = f2.yaw - fr.yaw; g.add(m); }
          if (wk.palm) { const p = wk.palm.clone(true); p.position.set(0, 0.35, 4); p.scale.setScalar(1.1); g.add(p); } if (wk['rock-b']) { const r = wk['rock-b'].clone(true); r.position.set(0.3, 0, -9); r.scale.setScalar(0.8); g.add(r); } } }   // (grey-box: a sand bank, a palm, a rock)
      else if (o.t === 'ramp') { const src = kickM || rampM;   /* (B1's circuit kicker (736 triangles) for every ramp, the learner one too) */ if (src) { const m = src.clone(true); m.scale.setScalar(o.k); g.add(m); } else { const m = new THREE.Mesh(new THREE.BoxGeometry(4.2 * o.k, 0.3, o.L + 0.3), new THREE.MeshStandardMaterial({ color: 0xffb84a })); m.rotation.x = -Math.atan2(o.H, o.L); m.position.y = o.H / 2 + 0.04; g.add(m); } }
      else if (o.t === 'fast') { for (const sd of [-1, 1]) { const b = buoyM2 ? buoyM2.clone(true) : new THREE.Mesh(buoyG, buoyM[sd < 0 ? 0 : 1]); b.position.x = -sd * 1.7; g.add(b); } o.r = 1.7; }   // (local +X is his left)
      else if (o.t === 'barrel') { if (barrelM2) { const b = barrelM2.clone(true); b.scale.setScalar(1.15); g.add(b); } else { const b = new THREE.Mesh(barrelG, barrelM); b.position.y = 0.25; g.add(b); for (const y of [-0.15, 0.55]) { const r = new THREE.Mesh(bandG, bandM); r.position.y = y; g.add(r); } } o.foam = new THREE.Mesh(foamG, foamM.clone()); o.foam.visible = false; E.scene.add(o.foam); }
      g.traverse((q) => { q.userData.noCast = true; }); E.scene.add(g); o.g = g;
    }
    prog(55, 'Building the harbour…');
    this.scenery(E, islandM, archM, wk);
    prog(65, 'Fuelling the jet ski…');
    // ---- the jet ski (B1's jetski.glb: Seat, JetOut, Bow, the bars turn) and Foxino on it
    const mkSki = (tint) => { if (skiM) { const g = skiM.clone(true); if (tint != null) g.traverse((o) => { if (o.isMesh && /Purple/.test(o.material.name)) { o.material = o.material.clone(); o.material.color.setHex(tint); if (/Deep/.test(o.material.name)) o.material.color.multiplyScalar(0.6); } }); return g; }
      const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: tint ?? 0x7b3fd1, roughness: 0.4 }), d = new THREE.MeshStandardMaterial({ color: 0x2b2b3a, roughness: 0.6 });
      const hull = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.45, 2.6), m); hull.position.y = 0.02; g.add(hull);
      const seat = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.2, 1.0), d); seat.position.set(0, 0.48, -0.42); g.add(seat);
      const bar = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.08, 0.08), d); bar.name = 'SM_JetSki_Handlebar'; bar.position.set(0, 0.92, 0.14); g.add(bar); return g; };
    S.ski = new THREE.Group(); E.scene.add(S.ski); S.craft = mkSki(null); S.ski.add(S.craft); S.craft.updateMatrixWorld(true);
    S.bars = S.craft.getObjectByName('SM_JetSki_Handlebar'); S.jetOut = S.craft.getObjectByName('JetOut'); S.bow = S.craft.getObjectByName('Bow');
    const seat = S.craft.getObjectByName('Seat'), seatP = seat ? seat.position.clone() : new THREE.Vector3(0, 0.6, -0.42);
    S.a = null; S.fox = null; S.podA = null;
    if (FOX_ON) { try { S.fox = await makeClipRider(E, `models/jetski/${FOX_FILE}.glb?v=3`); } catch (e) { console.warn('foxino clips', e); S.fox = null; } }
    if (S.fox) { S.fox.sc.traverse((o) => { if ((o.isSkinnedMesh && !/Body/.test(o.name)) || (o.isMesh && /^SM_JetSki/.test(o.name))) { o.castShadow = false; o.userData.noCast = true; } });   // (his goggles and jacket: no shadow of their own)
      S.ski.add(S.fox.sc); if (S.fox.hasCraft) { S.craft.visible = false; S.bars = null; S.jetOut = S.fox.jetOut || S.jetOut; S.bow = S.fox.bow || S.bow; }   // (B1's Foxino and his jet ski, 20 clips; the clips turn the bars)
      try { S.podA = makeBoneRider(E, S.fox.podSrc); } catch (e) { console.warn('podium foxino', e); S.podA = null; } }   // (a still copy of him, posed by the podium)
    else { try { S.a = await E.makeActor({ gear: 'none' }); S.craft.add(S.a.g); S.a.g.position.copy(seatP).add(new THREE.Vector3(0, -0.02, -0.22)); S.a.g.scale.setScalar(0.85 * (skiM ? SK : 1)); } catch (e) { console.warn('foxino', e); S.a = null; } }
    S.face = (S.fox && S.fox.face) || (S.a && S.a.face) || null;
    S.craft.traverse((o) => { if (o.isMesh) o.userData.noCast = true; }); if (S.fox && S.fox.hasCraft) S.fox.sc.traverse((o) => { if (o.isMesh && !o.isSkinnedMesh) o.userData.noCast = true; });   // (the jet ski casts no shadow: 3.9k triangles saved in the shadow pass; Foxino casts his)
    S.ski.traverse((o) => { if (o.isMesh && !o.userData.noCast) o.castShadow = true; });
    S.wake = makeWake(THREE, E.scene, 34, 0.45, 3.6, 0.85);
    // ---- three computer riders: Rob, Bruno and Holly (B4 brings their riders; for now a grey rider on a jet ski in their colour)
    // (a party game: the friend is really on the water in Holly's place (their own phone's state, through sports/mp.js), with Rob and Bruno; the two
    // players start side by side, the host on the left)
    S.mp = !!(E.MP && E.MP.on); S.x0 = S.mp ? (E.MP.host ? -3 : 3) : 0;
    const RD = S.mp ? [['ROB', 0xe63d33, -8], ['BRUNO', 0x62b843, 8], [String(E.MP.fname || 'FRIEND').toUpperCase(), 0xf0399b, -S.x0, true]] : [['ROB', 0xe63d33, -5.5], ['BRUNO', 0x62b843, 5.5], ['HOLLY', 0x4d99f2, -11]];
    // (B4's riders: Rob, Bruno the bear, Holly the hare and the friend (Foxino in magenta), each on a light jet ski, with Foxino's 20 clip names)
    const RFILE = { ROB: 'rob', BRUNO: 'bear', HOLLY: 'hare' }, rv = FOX_ON ? await Promise.all(RD.map(([nm, , , fr]) => { const f = fr ? 'friend' : RFILE[nm]; return f ? makeClipRider(E, `models/jetski/${f}-jetski${QL.level === 'low' ? '-m' : ''}.glb?v=3`).catch((e) => { console.warn('rider', f, e); return null; }) : null; })) : RD.map(() => null);
    S.riders = RD.map(([name, c, x, friend], i) => { const g = new THREE.Group(), R = rv[i], ski = R ? R.sc : mkSki(c); g.add(ski);
      if (!R) { const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.6 }), body = new THREE.Mesh(new THREE.CapsuleGeometry(0.17, 0.3, 3, 8), m), head = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 7), new THREE.MeshStandardMaterial({ color: 0xffd9b0, roughness: 0.7 }));
      const sk = skiM ? 1 : 1 / SK; body.position.set(0, 0.6 * sk, -0.17 * sk); body.rotation.x = 0.35; head.position.set(0, 0.92 * sk, -0.07 * sk); g.add(body, head); }
      const lo = new THREE.Group(), hullLo = new THREE.Mesh(new THREE.BoxGeometry(0.58, 0.3, 1.5), new THREE.MeshStandardMaterial({ color: c, roughness: 0.45 })); hullLo.position.y = 0.05; lo.add(hullLo); lo.visible = false; g.add(lo);   /* (far off it is a speck: a box jet ski, 12 triangles instead of 3.9k) */
      g.traverse((o) => { o.userData.noCast = true; o.castShadow = false; }); E.scene.add(g);   // (the riders cast no shadow: their bodies would be drawn twice)
      const mats = []; g.traverse((o) => { if (o.isMesh) { o.material = o.material.clone(); o.material.transparent = true; mats.push(o.material); } });   /* (its own materials: it fades when it is between the camera and him) */
      let podA = null; if (R) { try { podA = makeBoneRider(E, R.podSrc); if (podA) podA.g.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.userData.noCast = true; } }); } catch (e) { podA = null; } }   // (their still copy for the podium)
      const r = { c, ski, lo, mats, clip: R, podA, vxs: 0, fade: 1, fadeSet: 1, name, g, x0: x, x, s: 0, v: 0, y: 0, vy: 0, air: false, skill: [0.98, 1.01, 0.96][i], wob: hh(i + 3) * 6, slowT: 0, wake: makeWake(THREE, E.scene, 22, 0.6, 3.2, 0.6) };
      if (friend) { r.friend = true; r.tag = document.createElement('div'); r.tag.className = 'jsTag'; r.tag.textContent = name.slice(0, 12); document.body.appendChild(r.tag); }
      return r; });
    prog(80, 'Waxing the waves…');
    // ---- the HUD extras: the turbo meter, rain on the lens
    if (!document.getElementById('jsCss')) { const st = document.createElement('style'); st.id = 'jsCss'; st.textContent = `
      #jsTurbo { position: fixed; right: calc(12px + var(--safe-r, 0px)); bottom: calc(70px + var(--safe-b, 0px)); z-index: 2; width: 26px; height: 120px; border-radius: 14px; background: rgba(29,22,64,.45); border: 3px solid #fff; overflow: hidden; pointer-events: none; transition: opacity .3s; }
      #jsTurbo i { position: absolute; left: 0; right: 0; bottom: 0; height: 0; background: linear-gradient(0deg, #2fb6ff, #9ff3ff); transition: height .25s; }
      #jsTurbo b { position: absolute; left: 50%; bottom: -24px; transform: translateX(-50%); font: 400 12px/1 'Lilita One', sans-serif; color: #fff; text-shadow: 0 2px 0 #1b0f4a; letter-spacing: .5px; }
      #jsTurbo.full { box-shadow: 0 0 18px #9ff3ff; } #jsTurbo.hidden { opacity: 0; }
      #fxText .ptext { will-change: transform; }   /* (a pop gets its own layer, as the banner does in comic.css 7: its shadows are not redrawn on every frame of its animation) */
      #jsLens { position: fixed; inset: 0; z-index: 1; pointer-events: none; }
      #jsLens i { position: absolute; border-radius: 50%; background: radial-gradient(circle at 35% 30%, rgba(255,255,255,.7), rgba(200,235,255,.25) 45%, rgba(255,255,255,0) 70%); transition: opacity .9s ease-in; }
      body.cine #jsTurbo { opacity: 0; }
      .jsTag { position: fixed; left: 0; top: 0; z-index: 1; transform: translate(-50%, -100%); padding: 4px 9px 5px; border-radius: 10px; background: rgba(240,57,155,.9); border: 2px solid #fff; color: #fff; font: 400 13px/1 'Lilita One', sans-serif; letter-spacing: .4px; text-shadow: 0 1px 0 #7a3a00; white-space: nowrap; pointer-events: none; display: none; }`; document.head.appendChild(st); }
    S.meterEl = document.createElement('div'); S.meterEl.id = 'jsTurbo'; S.meterEl.className = 'hidden'; S.meterEl.innerHTML = '<i></i><b>TURBO</b>'; document.body.appendChild(S.meterEl);
    S.lensEl = document.createElement('div'); S.lensEl.id = 'jsLens'; document.body.appendChild(S.lensEl);
    // ---- steering: drag left/right anywhere (the drag carries on from where the last one aimed), or the arrow keys / A D; swipe up (↑ W space) for a trick
    const I = S.input, onBtn = (e) => e.target && e.target.closest && e.target.closest('button,.blabel,#card,a,input');
    addEventListener('pointerdown', (e) => { if (onBtn(e)) return; I.on = true; I.px = e.clientX; I.py = e.clientY; I.t0 = performance.now(); I.x0 = I.tx != null ? I.tx : S.x; I.tx = I.x0; I.swiped = false; });
    addEventListener('pointermove', (e) => { if (!I.on) return; const kx = (LANE * 2) / Math.max(260, innerWidth * 0.75); I.tx = I.x0 + (e.clientX - I.px) * kx;
      if (Math.abs(I.tx) > LANE) { I.x0 -= I.tx - Math.sign(I.tx) * LANE; I.tx = Math.sign(I.tx) * LANE; }
      if (!I.swiped && I.py - e.clientY > Math.max(45, innerHeight * 0.06) && Math.abs(e.clientX - I.px) < (I.py - e.clientY) * 1.2) { I.swiped = true; S.trickReq = performance.now(); I.py = e.clientY; } });
    addEventListener('pointerup', () => { I.on = false; }); addEventListener('pointercancel', () => { I.on = false; });
    addEventListener('pointerdown', sndWake); addEventListener('keydown', sndWake);   // (the sounds wake with the first tap or key)
    const keys = {}; addEventListener('keydown', (e) => { keys[e.key] = 1; if (['ArrowUp', 'w', 'W', ' '].includes(e.key)) S.trickReq = performance.now(); }); addEventListener('keyup', (e) => { keys[e.key] = 0; }); I.keys = keys;
    await this.podKit(E); sndInit(); if (AC && AC.state === 'running') AC.suspend().catch(() => {}); E.drawDist = 400; S.warmN = 3;   /* (BUG 225: the sound context opens here, behind the loading screen (49 ms on this PC); held suspended: the first tap or PLAY resumes it, as before) */   // (see warm(): the third frame draws the hidden pieces once)
    this.reset(E);
  },
  // ---------- the sections' scenery (grey boxes until B1's world kit is in): harbour piers and boats, palm islands, the sea cave, the wreck, storm rocks
  scenery(E, islandM, archM, wk = {}) {
    const { THREE } = E, P = S.path, fr = {}; S.scen = [];
    // nothing beside one stretch of the loop may land on another: far from every lane by its own size (the loop sampled every 4 m)
    const LX = [], LZ = []; for (let u = 0; u < C; u += 4) { LX.push(LOOP.X[u]); LZ.push(LOOP.Z[u]); }
    const free = (wx, wz, r) => { for (let k = 0; k < LX.length; k++) { const dx = wx - LX[k], dz = wz - LZ[k]; if (dx * dx + dz * dz < (LANE + r) * (LANE + r)) return false; } return true; };
    const wpos = (s, x) => { P.frame(s, fr); return [fr.x + fr.rx * x, fr.z + fr.rz * x]; };
    const put = (o, s, x, y = 0, ry = 0) => { P.frame(s, fr); o.position.set(fr.x + fr.rx * x, y, fr.z + fr.rz * x); o.rotation.y = fr.yaw + ry; o.traverse((q) => { q.userData.noCast = true; }); E.scene.add(o); S.scen.push(o); return o; };
    const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
    const wood = M(0xa8784e), sand = M(0xf0d9a0);
    // B1's world kit: a piece that repeats is drawn as instances (one draw call per part, however many copies), and only its copies near the camera
    S.insts = []; const UP = new THREE.Vector3(0, 1, 0);
    const inst = (src, cap, far, rise = 1, skip = null, r = 0) => { if (!src) return null; src.updateMatrixWorld(true); const parts = [];
      src.traverse((o) => { if (!o.isMesh || (skip && skip.test(o.material.name))) return; const g = o.geometry.clone(); g.applyMatrix4(o.matrixWorld); const m = new THREE.InstancedMesh(g, o.material, cap); m.name = 'I_' + (o.name || src.name || 'piece'); m.count = 0; m.visible = false; m.frustumCulled = false; m.castShadow = false; m.userData.noCast = true; E.scene.add(m); parts.push(m); });
      const I = { parts, cap, far, rise, list: [], add(s, x, y = 0, ry = 0, sc = 1, sx = 1, c = null) { P.frame(s, fr); const wx = fr.x + fr.rx * x, wz = fr.z + fr.rz * x; if (r && !free(wx, wz, r * sc)) return null;
        const m = new THREE.Matrix4().compose(new THREE.Vector3(wx, y, wz), new THREE.Quaternion().setFromAxisAngle(UP, fr.yaw + ry), new THREE.Vector3(sc * sx, sc, sc)); I.list.push({ s, m, x: wx, z: wz, c }); return m; } };
      S.insts.push(I); return I; };
    const PT = !!(E.MP && E.MP.on), ra = inst(wk['rock-a'], PT ? (innerWidth > innerHeight ? 4 : 8) : 12, 175, 1, null, 5), rb = inst(wk['rock-b'], PT ? (innerWidth > innerHeight ? 4 : 8) : 12, 175, 1, null, 5),   /* (PT: a party game draws the friend's full Foxino, 6.4k: fewer rocks, islands and walls) */ rs = inst(wk['rock-stack'], 8, 260, 1, null, 7);
    // harbour (round the start and finish): jetties out from both sides with a boat at each, the lighthouse on its rock (its lamp blinks)
    { const PL = PT && innerWidth > innerHeight, pier = inst(wk.pier, PL ? 2 : 4, 130, 1), boat = PL ? null : inst(wk.boat, 2, 190, 0, null, 4);   /* (BUG 216: they rise out of the sea at the far edge; BUG 224: a party in landscape sees wider) */   /* (the nearest two jetties and three boats: 1.8k triangles a jetty piece, and the start is where all four riders bunch) */
      for (let s = -50, i = 0; s < 175; s += 90, i++) {   /* (a jetty is two 1,824-triangle pieces: three of them round the start, where all four riders bunch) */ const sd = i % 2 ? 1 : -1; if (Math.abs(s - ARCH) < 16) continue;
        if (pier && free(...wpos(s, sd * (LANE + 18)), 3)) { const [cx, cz] = wpos(s, sd * (LANE + 9.5)); for (let k = 0; k < 2; k++) { pier.add(s, sd * (LANE + 5.5 + 8 * k), 0, Math.PI / 2); const it = pier.list[pier.list.length - 1]; it.x = cx; it.z = cz; } }   /* (BUG 216: both pieces of a jetty share its middle for the culling, so whole jetties come and go, rising out of the sea at the far edge) */   // (two 8 m pieces end to end, out from the lane's edge)
        if (boat) { boat.add(s + 4.6, sd * (LANE + 6.5), 0, 0.12 * sd);  } }
      if (wk.lighthouse) { const g = put(wk.lighthouse.clone(true), 90, LANE + 22, 0, 0.5); g.userData.far = 420; S.lamp = g.getObjectByName('SM_Lighthouse_Lamp');
        if (S.lamp && S.lamp.material) { S.lamp.material = S.lamp.material.clone(); S.lamp.material.emissive = S.lamp.material.color.clone(); } } }
    // the start-line pontoon beside the grid, on his left (B1's, or a wooden float with bollards and two flags)
    { let g = wk['circuit-pontoon'] ? wk['circuit-pontoon'].clone(true) : null;
      if (!g) { g = new THREE.Group(); const deck = new THREE.Mesh(new THREE.BoxGeometry(3, 0.45, 10), wood); deck.position.y = 0.12; g.add(deck); const dk = M(0x2b2b3a), fl = [M(0x36b5e0, { side: THREE.DoubleSide }), M(0xff4d6d, { side: THREE.DoubleSide })];
        for (const z of [-4.4, 4.4]) for (const x of [-1.2, 1.2]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.16, 0.5, 8), dk); b.position.set(x, 0.55, z); g.add(b); }
        [-3.5, 3.5].forEach((z, k) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 4, 6), M(0xf4f1ea)); p.position.set(0, 2.3, z); g.add(p); const f = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.8), fl[k]); f.position.set(0, 3.8, z + 0.72); f.rotation.y = Math.PI / 2; g.add(f); }); }
      const p = put(g, ARCH - 6, LANE + 3, 0, wk['circuit-pontoon'] ? Math.PI : 0); p.userData.far = 300; }   /* (turned round: B1's pennants fly over the lane) */
    // palm reef: islands outside its long sweep, small islands between, a palm on a flat rock now and then; a few far islands elsewhere
    const mergeLo = (g) => { const by = new Map(); g.updateMatrix(); g.traverse((o) => { if (!o.isMesh) return; o.updateMatrix(); const k = o.material.color.getHex(); if (!by.has(k)) by.set(k, { m: o.material, gs: [] }); const q = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(); q.applyMatrix4(o.matrix); by.get(k).gs.push(q); });
      const out = new THREE.Group(); for (const { m, gs } of by.values()) { let n = 0; for (const q of gs) n += q.attributes.position.count; const p3 = new Float32Array(n * 3), n3 = new Float32Array(n * 3); let o = 0;
        for (const q of gs) { p3.set(q.attributes.position.array, o * 3); n3.set(q.attributes.normal.array, o * 3); o += q.attributes.position.count; }
        const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.BufferAttribute(p3, 3)); bg.setAttribute('normal', new THREE.BufferAttribute(n3, 3)); out.add(new THREE.Mesh(bg, m)); } return out; };   // (one mesh per colour: the far island costs 3 draw calls, not 7)
    const islandLo = () => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.CylinderGeometry(8, 10, 4, 12), sand); m.position.y = 0.6; g.add(m); for (const [x, z, h] of [[1, 0, 7], [-3, 2.5, 5.5], [3.5, -3, 6]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.4, h, 5), wood); p.position.set(x, 2.6 + h / 2, z); g.add(p); const l = new THREE.Mesh(new THREE.ConeGeometry(3, 1.4, 7), M(0x3cb44a)); l.position.set(x, 2.6 + h + 0.4, z); g.add(l); } return mergeLo(g); };   // (~200 triangles)
    const island = () => { if (!islandM) return islandLo(); const g = new THREE.Group(), hi = islandM.clone(true), lo = islandLo(); lo.visible = false; g.add(hi, lo); g.userData.lod = { hi, lo }; return g; };   // (B1's 4k island near, the light one beyond 100 m)
    const isle = (s, x, sc, far) => { const [wx, wz] = wpos(s, x); if (!free(wx, wz, 14 * sc)) return; const g = put(island(), s, x, 0, hh(s) * 6); g.scale.setScalar(sc); g.userData.far = far; g.userData.rise = 1; };
    for (let s = ZU(1) + 25, i = 0; s < ZU(2) - 20; s += 80, i++) { const sd = i % 2 ? 1 : -1; isle(s, sd * (LANE + 16 + 6 * hh(s)), 0.9 + 0.4 * hh(s * 3), 215); }   // (4k triangles each: they rise from the sea 215 m ahead)
    for (const [s, sd] of [[700, 1], [1000, -1]]) isle(s, sd * (LANE + 40), 1.3, 250);
    { const PLs = PT && innerWidth > innerHeight, ism = inst(wk['island-small'], PLs ? 1 : PT ? 2 : 4, 170, 1, null, 8), pm = inst(wk.palm, PLs ? 2 : 4, 190, 1);   /* (BUG 224: a landscape party sees the reef wide: one small island, two palms, four rocks of each kind) */
      for (let s = ZU(1) + 62, i = 0; s < ZU(2) - 20; s += 80, i++) { const sd = i % 2 ? -1 : 1; if (ism) ism.add(s, sd * (LANE + 10 + 5 * hh(s)), 0, hh(s * 5) * 6, 1 + 0.3 * hh(s * 7)); }
      for (let s = ZU(1) + 110, i = 0; s < ZU(2) - 20; s += 105, i++) { const sd = i % 2 ? 1 : -1, x = sd * (LANE + 6 + 3 * hh(s)), ry = hh(s * 7) * 6; if (rb && rb.add(s, x, 0, ry, 0.9) && pm) pm.add(s, x, 1.0, ry, 1.1); } }
    // the sea cave: a headland with a narrow tunnel through it: B1's mouth at each end, his tunnel pieces (narrowed) along the path, crystals on their marks;
    // a plain rock tube outside them for the far view; inflatable walls funnel the lane in
    { const c0 = T0, c1 = T1, N = Math.ceil((c1 - c0) / 6), narrow = !!wk['cave-narrow'], tsrc = wk['cave-narrow'] || wk['cave-tunnel'], SX = narrow ? 1 : TW / 10.5;
      const pos = [], idx = [], Hh = 11;
      for (let i = 0; i <= N; i++) { P.frame(c0 + i * 6, fr); const W = wallAt(c0 + i * 6) + 4, wob = (a) => 1 + 0.05 * Math.sin(i * 1.7 + a);
        const pts = [[-W * wob(1), -2], [-W * wob(2), Hh * 0.7], [-W * 0.6, Hh * wob(3)], [W * 0.6, Hh * wob(4)], [W * wob(5), Hh * 0.7], [W * wob(6), -2]];   // (a rough rock ring: left wall, roof, right wall)
        for (const [x, y] of pts) pos.push(fr.x + fr.rx * x, y, fr.z + fr.rz * x);
        if (i < N) for (let j = 0; j < 5; j++) { const a = i * 6 + j, b = a + 6; idx.push(a, b, a + 1, a + 1, b, b + 1); } }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
      const cave = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: narrow ? 0x8e97ad : 0x2e2c3c, roughness: 0.95, side: THREE.DoubleSide }));   /* (with B1's pale narrow cave the shell matches its rock) */ cave.userData.noCast = true; E.scene.add(cave); S.cave = cave; S.caveAt = wpos((c0 + c1) / 2, 0);
      const tun = inst(tsrc, 8, 170, 0, narrow ? null : /^WK_Rock$/),   /* (BUG 218: from 170 m) */   /* (only its inside: the outer shell is never seen from in there, and the plain tube is the outside) */ cry = inst(wk.crystal, 16, 170, 0);
      if (tun) { const n = Math.round((c1 - c0 - 20) / 19) + 1, st = (c1 - c0 - 20) / (n - 1), em = ['CrystalL1', 'CrystalR2', 'CrystalR1', 'CrystalL2'].map((k) => { const o = tsrc.getObjectByName(k); return o ? o.matrixWorld.clone() : null; });
        for (let i = 0; i < n; i++) { const s = c0 + 10 + st * i, m = tun.add(s, 0, 0, 0, 1.03, SX); if (cry) for (const k of [(i % 2) * 2, (i % 2) * 2 + 1]) if (em[k]) { const e = em[k].clone(), p = new THREE.Vector3().setFromMatrixPosition(e); if (narrow) { e.setPosition(p.x + Math.sign(p.x || 1) * 2.0, p.y, p.z); e.multiply(new THREE.Matrix4().makeScale(0.75, 0.75, 0.75)); } cry.list.push({ s, m: m.clone().multiply(e) }); } } }   /* (BUG 221: in the narrow cave pushed 2 m into the rock, 3/4 size) */   // (pieces 3 % longer than their spacing: no cracks where the path bends)
      if (wk['cave-mouth']) for (const [s, ry] of [[c0 + 8, 0], [c1 - 8, Math.PI]]) { const m = put(wk['cave-mouth'].clone(true), s, 0, 0, ry);   /* (BUG 220: 8 m in, its rock is outside the funnel's lane) */ m.scale.x = narrow ? TW / 10.5 : SX; m.userData.far = 300; }
      for (let s = ZU(2) + 5, i = 0; s < ZU(3) - 5; s += 34, i++) { if (s > c0 - 8 && s < c1 + 8) continue; const sd = i % 2 ? 1 : -1, r = i % 3 ? ra : rb; if (r) r.add(s, sd * (LANE + 5 + 5 * hh(s)), 0, hh(s) * 6, 1.2 + 0.7 * hh(s * 2)); } }   // (rocks on the headland's shore)
    // shipwreck bay: B1's wreck aground on the sides, rocks round it
    { const wr = inst(wk.wreck, 3, 260, 1, null, 10);
      if (wr) for (const [s, sd] of [[660, -1], [790, 1], [930, -1]]) wr.add(s, sd * (LANE + 10), 0.3, sd * 0.6 + 0.25, 1.4);
      for (let s = ZU(3) + 20, i = 0; s < ZU(4) - 10; s += 52, i++) { const sd = i % 2 ? 1 : -1, r = i % 3 ? ra : rb; if (r) r.add(s, sd * (LANE + 6 + 7 * hh(s)), 0, hh(s) * 6, 1.3 + 0.8 * hh(s * 2)); } }
    // storm: sea stacks and rocks on both sides
    for (let s = ZU(4) + 5, i = 0; s < ZU(0) - 5; s += 40, i++) { const sd = i % 2 ? 1 : -1;
      if (i % 2 === 0) { if (rs) rs.add(s, sd * (LANE + 10 + 8 * hh(s * 2)), 0, hh(s) * 6, 1 + 0.5 * hh(s * 3)); }
      else { const r = i % 4 === 1 ? ra : rb; if (r) r.add(s, sd * (LANE + 6 + 6 * hh(s)), 0, hh(s) * 6, 1.3 + 0.6 * hh(s * 5)); } }
    // the inflatable track walls: along both sides of every tight bend and the tunnel's funnels, a piece every 3.9 m (B1's, or red and white tubes)
    { const src = wk['circuit-wall'] || (() => { const g = new THREE.Group(), m = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 3.8, 8, 1), M(0xffffff, { roughness: 0.4 })); m.rotation.x = Math.PI / 2; m.position.y = 0.3; g.add(m); return g; })();
      const wl = inst(src, PT ? (innerWidth > innerHeight ? 44 : 56) : 100, PT ? 90 : 120, 1),   /* (BUG 217: rising out of the sea at the far edge) */ red = new THREE.Color(0xff4d4d), wht = new THREE.Color(0xffffff); S.walls = wl;
      if (wl) for (let u = 0, n = 0; u < C; u += 3.9) { const i = Math.floor(u); if (!WALLED[i] || (u > T0 + 2 && u < T1 - 2)) continue; const tilt = Math.atan2(WALLW[(i + 2) % C] - WALLW[(i + C - 2) % C], 4);   // (inside the tunnel its rock is the wall)
        for (const sd of [-1, 1]) { const x = sd * (WALLW[i] + 0.9); wl.add(u, x, 0, -sd * tilt, 1, 1, wk['circuit-wall'] ? null : (n++ % 2 ? red : wht)); } } }
    // the start and finish: B1's arch across the lane (or an inflatable ring)
    { const g = new THREE.Group(); if (archM) { const a = archM.clone(true); a.scale.set(1.68, 1.45, 1.45); g.add(a);   /* (BUG 219: wider, so its posts stand outside the lane; the lane narrows to 13.6 m under it) */ } else { const a = new THREE.Mesh(new THREE.TorusGeometry(LANE + 1.5, 0.9, 8, 28, Math.PI), M(0xff4d6d, { roughness: 0.45 })); a.scale.y = 0.55; g.add(a); }
      put(g, ARCH, 0, archM ? 0 : -0.5); g.userData.far = 260; S.ends = [g]; }
    // the storm: rain streaks round the camera (lines, no triangles) and a far lightning bolt
    { const N = Math.round(360 * QL.fx), pos = new Float32Array(N * 6); for (let i = 0; i < N; i++) { const x = (hh(i) - 0.5) * 50, y = hh(i * 2) * 26, z = (hh(i * 3) - 0.3) * 60; pos.set([x, y, z, x + 0.15, y + 1.3, z - 0.3], i * 6); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); S.rain = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xdfe8f5, transparent: true, opacity: 0, depthWrite: false })); S.rain.frustumCulled = false; S.rain.userData.noCast = true; E.scene.add(S.rain); S.rainPos = pos; }
    { const pts = []; let x = 0, y = 60; for (let i = 0; i < 9; i++) { pts.push(new THREE.Vector3(x, y, 0)); x += (hh(i * 7) - 0.5) * 8; y -= 7; } const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.5, 4); S.bolt = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xf6f4ff, toneMapped: false, fog: false })); S.bolt.visible = false; S.bolt.userData.noCast = true; E.scene.add(S.bolt); }
  },
  reset(E) {
    if (S.pod) { S.pod.dispose(); S.pod = null; } S.finOrder = null;
    Object.assign(S, { lap: 1, lapLate: null, slal: 0, s: 0, x: S.x0 || 0, vx: 0, v: 0, vy: 0, air: false, airT: 0, pts: 0, right: 0, phase: 'menu', turboT: 0, splashT: 0, roll: 0, pitch: 0, yawOff: 0, place: 1, streak: 0, jumps: 0, tricks: 0, skims: 0, sec: -1, secLate: null, meter: 0, trick: null, trickReq: 0, slowT: 0, rockT: 0, ramp: null, boltT: 0, nextBolt: 6 });
    S.input.tx = null; S.y = null; if (S.FA) S.FA.reset(); if (S.wake) S.wake.reset();
    for (const g of S.gates) g.done = false;
    for (const o of S.items) { o.done = false; o.hit = false; o.dk = null; o.hk = null; if (o.t === 'barrel') { o.g.visible = true; o.foam.visible = false; o.foamT = 0; } }
    S.riders.forEach((r, i) => { r.s = r.friend ? 0 : [3, 1.5, -1][i]; r.x = r.x0; r.n = 0; r.fin = false; if (r.tag) r.tag.style.display = 'none'; r.v = 0; r.y = null; r.vy = 0; r.air = false; r.slowT = 0; r.wake && r.wake.reset(); r.launched = false; r.doneT = 0; r.wasAir = false; r.cn = 0; r.vxs = 0; if (r.clip) r.clip.play('idle_float', 0); });
    if (S.meterEl) { S.meterEl.querySelector('i').style.height = '0%'; S.meterEl.className = 'hidden'; }
    E.snapCam && E.snapCam();
  },
  menu() { S.phase = 'menu'; },
  async run(E) {
    this.reset(E); S.phase = 'start'; const FA = S.FA; sndWake();
    E.banner('3', '', 700); await E.wait(0.8); E.banner('2', '', 700); await E.wait(0.8); E.banner('1', '', 700); await E.wait(0.8);
    S.base = { sun: E.sun.intensity, hemi: E.hemi.intensity, rim: E.rim.intensity, fog: E.fogColor != null ? E.fogColor : E.scene.fog.color.getHex() };   // (the cave and the storm dim these)
    E.banner('GO!', 'JETSKI', 900); S.phase = 'race'; S.clipEv = 'launch'; S.v = 9; S.meterEl.className = '';
    if (FROM || FROM_LAP > 1) { const s0 = (FROM_LAP - 1) * C + (FROM ? ZU(FROM) + (FROM === 4 ? 12 : -15) : ARCH - 15);   /* (the storm starts just past the shortcut's sandbar) */ S.s = s0; for (const r of S.riders) r.s += s0; for (const g of S.gates) if (g.s < s0 + OPEN + 15) g.done = true; S.y = null; S.lap = lapOf(s0); }
    for (let i = S.gates.findIndex((g) => !g.done); i >= 0 && i < NG; i++) {
      const G = S.gates[i];
      await E.until(() => S.s >= G.s - OPEN && FA.ready());
      let r = null;
      FA.ask({ how: HOW, tag: `GATE ${i + 1}/${NG}`, left: () => (G.s - S.s) / OPEN,
        anchors: (out) => { for (let k = 0; k < 3; k++) { const g = G.set[k]; out[k].set(0, 2.5, -0.15).applyMatrix4(g.matrixWorld); } } }).then((x) => { r = x; });
      await E.until(() => S.s >= G.s || (r && !FA.open));
      if (!r) { const k = this.gateAt(S.x); FA.pass(HOW === 'ride' ? k : -1); }   // (ride: the gate he went through; tap/world: passing it unanswered is a miss)
      await E.until(() => r); G.done = true;
      const at = this.popAt(E);
      if (r.ok) { if (S.face) S.face.smile(1.4); S.streak++; const add = 100 + 50 * Math.max(0, E.combo - 1); S.pts += add; S.right++; S.turboT = Math.max(S.turboT, 2 + (S.streak % 3 === 0 ? 1 : 0)); snd('turbo'); E.juice(r, at, `+${add}`); E.shake(0.25);
        if (S.streak % 3 === 0) E.pop('SUPER TURBO!', this.popAt(E), 'perfect'); for (let j = 0; j < 3; j++) spray(E, at, 14, 0, 1.5, 0, 4, 0.18); }
      else if (!r.cancelled) { S.streak = 0; S.splashT = 1; S.clipEv = 'splash'; E.pop('SPLASH!', at, 'bad'); for (let j = 0; j < 3; j++) spray(E, at, 16, 0, 2, 0, 3, 0.2); E.sfx.thud && E.sfx.thud(); }
    }
    await E.until(() => S.s >= L);
    S.phase = 'done'; S.doneT = E.T; const place = S.place; if (S.meterEl) S.meterEl.className = 'hidden';   // (BUG 104: the turbo meter goes with the race)
    S.finOrder = [{ me: true, s: S.s }, ...S.riders.filter((r) => !r.friend || (E.MP.alive && E.mpFriend && E.mpFriend.s != null)).map((r) => ({ r, s: r.s }))].sort((a, b) => b.s - a.s);   // (the order as they crossed: the podium's) E.banner('FINISH!', `${PLACE[place]} place${place === 1 ? '!' : ''}`, 1800); E.sfx.cheer && E.sfx.cheer();
    S.pts += [0, 300, 200, 100, 50][place];
    await E.wait(3);
    // a party game: wait (a little) for the friend to finish too, so both see the results together; never if they left
    const fr = S.riders.find((r) => r.friend);
    if (fr && E.MP.alive && E.mpFriend && !E.mpFriend.fin) { E.banner(`WAITING FOR ${fr.name}…`, 'they are still riding', 2600); const t0 = E.T; await E.until(() => !E.MP.alive || (E.mpFriend && E.mpFriend.fin) || E.T - t0 > 20); }
    const endKick = new MutationObserver(() => { const k = document.getElementById('endKick'); if (k && k.textContent !== 'JETSKI') k.textContent = 'JETSKI'; }), kEl = document.getElementById('endKick');   // (BUG 103: the engine has no name for us; the end card says JETSKI the moment it is filled in)
    if (kEl) { kEl.textContent = 'JETSKI'; endKick.observe(kEl, { childList: true, characterData: true, subtree: true }); }
    await E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${PLACE[place]} place · ${S.tricks} trick${S.tricks === 1 ? '' : 's'} · ${S.jumps} jump${S.jumps === 1 ? '' : 's'}` });
    if (kEl) kEl.textContent = 'JETSKI'; endKick.disconnect(); if (S.meterEl) S.meterEl.className = 'hidden';
  },
  // ---------- the finish podium (the engine calls this from E.finish; ?podium=0 skips it): a floating pontoon past the finish line with the 1-2-3
  // blocks, Foxino and the others in finishing order (the friend in orange), name tags, water spouts at the corners and confetti over the winner,
  // the camera swinging round to its front. Built here from the shared sports/podium-kit.js (~6k triangles); the riders are stand-ins until B4's.
  // the podium's fixed pieces (deck, posts, bunting, the 1-2-3 blocks, confetti, spray): built once while loading, hidden, drawn once by warm()
  async podKit(E) {
    if (S.pk) return S.pk; const { THREE } = E; await K.fontsReady();
    const root = new THREE.Group(), DW = 7.4, DD = 5.6, TOP = 0.35; root.name = 'podium';
    const dk = K.deck({ w: DW, d: DD, t: 0.6, wood: 0xd99a5a }); dk.position.y += TOP; root.add(dk);
    const posts = [[-1, 1], [1, 1], [-1, -1], [1, -1]].map(([sx, sz]) => { const p = K.post({ h: 0.9 }); p.position.set(sx * (DW / 2 - 0.25), TOP, sz * (DD / 2 - 0.25)); root.add(p); return p; });
    for (const sz of [1, -1]) root.add(K.bunting(new THREE.Vector3(-DW / 2 + 0.25, TOP + 0.82, sz * (DD / 2 - 0.25)), new THREE.Vector3(DW / 2 - 0.25, TOP + 0.82, sz * (DD / 2 - 0.25)), { colors: sz > 0 ? [0x38c8f0, 0xff9a1f] : [0xff9a1f, 0x38c8f0], n: 14, sag: 0.3 }));
    const steps = K.podiumSteps({ colors: [0x7b3fd1, 0x2f8fe0, 0xff8a2a], heights: [1.1, 0.8, 0.56], w: 1.4, d: 1.2 }); steps.group.position.set(0, TOP, 0.3); root.add(steps.group);
    { root.updateMatrixWorld(true); const B = new Map();   /* (BUG 223: the deck, posts, bunting and blocks never move: one mesh per look (the kit makes a material per piece). The posts and blocks stay as empty places for the riders and the spray) */
      root.traverse((o) => { if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || Array.isArray(o.material) || Object.keys(o.geometry.morphAttributes).length) return; const g = o.geometry, mt = o.material, k = [mt.type, mt.color && mt.color.getHex(), mt.emissive && mt.emissive.getHex(), mt.map && mt.map.uuid, mt.transparent, mt.opacity, mt.vertexColors, mt.side, mt.roughness, mt.metalness, mt.flatShading, mt.alphaTest].join() + '|' + Object.keys(g.attributes).sort().join() + '|' + !!g.index; if (!B.has(k)) B.set(k, { mat: o.material, gs: [], ms: [] }); const b = B.get(k); b.gs.push(g.clone().applyMatrix4(o.matrixWorld)); b.ms.push(o); });
      for (const b of B.values()) { if (b.ms.length < 2) continue; const g = mergeGeometries(b.gs); if (!g) continue; g.computeBoundingSphere(); const m = new THREE.Mesh(g, b.mat); m.name = 'podiumPiece'; m.castShadow = b.ms.some((o) => o.castShadow); m.receiveShadow = b.ms.some((o) => o.receiveShadow); root.add(m); for (const o of b.ms) o.visible = false; } }
    const conf = new K.Confetti({ n: 180 }), spray = new K.Spray({ n: 240, color: 0xe8fbff, size: 0.18 });
    root.visible = conf.mesh.visible = spray.points.visible = false; root.position.y = -60; E.scene.add(root, conf.mesh, spray.points);
    const hide = () => { root.visible = conf.mesh.visible = spray.points.visible = false; root.position.set(0, -60, 0); root.updateMatrixWorld(true);   /* (parked under the sea while hidden) */ conf.life.fill(0); spray.life.fill(0); const z = new THREE.Matrix4().makeScale(0, 0, 0);
      for (let i = 0; i < conf.n; i++) conf.mesh.setMatrixAt(i, z); for (let i = 0; i < spray.n; i++) spray.pos[i * 3 + 1] = -999; conf.mesh.instanceMatrix.needsUpdate = true; spray.points.geometry.attributes.position.needsUpdate = true; };
    return (S.pk = { root, posts, steps, conf, spray, hide });
  },
  async podium(E) {
    const { THREE } = E; await K.fontsReady();
    const PK = await this.podKit(E), { root, posts, steps, conf, spray } = PK;   /* (BUG 222: built and drawn once while loading; here it is only moved into place and shown) */
    const fr = S.path.frame(S.s + 34, {}); root.position.set(fr.x, 0, fr.z); root.rotation.y = fr.yaw; root.visible = conf.mesh.visible = spray.points.visible = true; root.updateMatrixWorld(true);
    const W = (x, y, z) => root.localToWorld(new THREE.Vector3(x, y, z)), DW = 7.4, DD = 5.6, TOP = 0.35;
    const rows = (S.finOrder || [{ me: true }]).map((o) => (o.me ? { me: true, name: 'YOU', line: `${S.pts} pts` } : { r: o.r, name: o.r.name, line: o.r.friend && E.mpFriend && E.mpFriend.pts != null ? `${E.mpFriend.pts} pts` : '' }));
    const tags = new K.Tags(), C = [];
    rows.forEach((R, i) => {
      const at = i < 3 ? steps.tops[i].clone().add(steps.group.position) : new THREE.Vector3(2.0, TOP, 2.2), role = i === 0 ? 'cheer' : i === 1 ? 'clap' : 'wave';
      let g, fox = null, back = null;
      if (R.me && S.podA) { fox = S.podA; g = fox.g; g.visible = true; if (S.fox && S.fox.body) S.fox.body.visible = false; }   // (B1's Foxino steps off his jet ski onto the block)
      else if (R.r && R.r.podA) { fox = R.r.podA; g = fox.g; g.visible = true; }   // (B4's rider steps onto the block)
      else if (R.me && S.a) { fox = S.a; g = fox.g; back = { parent: g.parent, p: g.position.clone(), r: g.rotation.clone(), s: g.scale.clone() }; g.rotation.set(0, 0, 0); g.scale.setScalar(1); }
      else { g = new THREE.Group(); const c = R.r ? R.r.c : 0x888888, body = new THREE.Mesh(new THREE.CapsuleGeometry(0.15, 0.36, 3, 10), new THREE.MeshStandardMaterial({ color: c, roughness: 0.6 })), head = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 8), new THREE.MeshStandardMaterial({ color: 0xffd9b0, roughness: 0.7 }));
        body.position.y = 0.36; head.position.y = 0.78; g.add(body, head); }   // (B1's Foxino's size)
      root.add(g); g.position.copy(at); g.rotation.y = i === 1 ? 0.3 : i === 2 ? -0.3 : 0;
      const head = fox && fox.fox && fox.fox.bones && fox.fox.bones.Head, up = i === 0 ? 0.42 : i === 3 ? -0.28 : 0;
      tags.add({ place: i + 1, name: R.name, line: R.line, me: !!R.me, scale: i === 0 ? 1.12 : i < 3 ? 1 : 0.82, at: head ? (v) => { head.getWorldPosition(v); v.y += 0.62 + up; return v; } : (v) => { g.getWorldPosition(v); v.y += 1.2 + up; return v; } });
      C.push({ g, fox, back, role, ph: i * 1.3, y0: at.y });
    });
    const moor = W(-DW / 2 - 1.15, 0, 0.5); S.wake.reset && S.wake.reset();   // (his jet ski, tied up alongside the pontoon)
    const aspect = innerWidth / innerHeight, fov1 = aspect < 1 ? 54 : 44, d = aspect < 1 ? K.fitDistance((S.finOrder || []).length > 3 ? 5.2 : 4.4, 3.6, fov1, aspect) : K.fitDistance(7.8, 4.6, fov1, aspect) * 0.95;
    const cam = E.camera, end = W(0, TOP + 1.25 + d * 0.09, 0.6 + d), look1 = W(0, TOP + (aspect < 1 ? 1.6 : 1.75), 0.1), look0 = look1.clone();   // (the camera turns to the podium at once: he has just stepped off the water onto it)
    const path = new K.CamPath({ points: [cam.position.clone(), W(DW * 1.1, 7, d * 0.75 + 4), end], look0, look1, fov0: cam.fov, fov1, dur: 3.0, drift: 0.22 });
    for (const id of ['hud']) { const el = document.getElementById(id); if (el) el.classList.add('hidden'); } if (S.meterEl) S.meterEl.className = 'hidden'; for (const r of S.riders) if (r.tag) r.tag.style.display = 'none';
    const H = S.pod = { root, tags, C, conf, spray, t: 0,
      cam() { const c = path.at(H.t); return { pos: c.pos, look: c.look, fov: c.fov, k: 16, focus: look1 }; },
      update(dt, t) { H.t += dt; conf.update(dt); spray.update(dt); if (S.podA && S.podA.face) S.podA.face.update(dt, true); S.ski.position.set(moor.x, waveH(moor.x, moor.z, t, S.amp) * 0.8 - 0.04, moor.z); S.ski.rotation.set(Math.sin(t * 1.1) * 0.03, fr.yaw + 0.08, Math.sin(t * 0.8) * 0.05); root.position.y = waveH(fr.x, fr.z, t, S.amp) * 0.3; root.rotation.z = Math.sin(t * 0.9) * 0.015;
        for (const c of C) { if (c.fox) { c.fox.pose(K.FOX_POSES[c.role](H.t, c.ph), 10, dt); c.fox.update && c.fox.update(); } else { const h = c.role === 'cheer' ? Math.abs(Math.sin(H.t * 5 + c.ph)) * 0.22 : c.role === 'clap' ? Math.abs(Math.sin(H.t * 7 + c.ph)) * 0.06 : 0; c.g.position.y = c.y0 + h; if (c.role === 'wave') c.g.rotation.z = Math.sin(H.t * 4 + c.ph) * 0.12; } }
        tags.update(E.camera); },
      dispose() { if (S.podA) S.podA.g.removeFromParent(); for (const r of S.riders) if (r.podA) r.podA.g.removeFromParent(); if (S.fox && S.fox.body) S.fox.body.visible = true; for (const c of C) if (c.back) { c.back.parent.add(c.g); c.g.position.copy(c.back.p); c.g.rotation.copy(c.back.r); c.g.scale.copy(c.back.s); } tags.remove(); for (const c of C) if (!c.fox && !c.back) c.g.removeFromParent(); PK.hide(); }
    };
    const spout = () => posts.forEach((p) => spray.burst(p.getWorldPosition(new THREE.Vector3()).setY(0.2), 26, { up: 6.2, spread: 0.9 }));
    (async () => { await E.wait(2.4); tags.show(); await E.wait(0.4); spout(); snd('splash', 0.8); conf.burst(W(-1.1, TOP + 2.6, 0.6), 70, { up: 5.5, spread: 2.2 }); conf.burst(W(1.1, TOP + 2.6, 0.6), 70, { up: 5.5, spread: 2.2 }); try { E.sfx.cheer && E.sfx.cheer(); } catch (e) {}
      await E.wait(2.2); if (S.pod === H) { spout(); conf.burst(W(0, TOP + 3.2, 0.6), 60, { up: 4.5, spread: 2.6 }); } })();
    let tapped = false; const tap = () => { if (H.t >= 3.6) tapped = true; }; addEventListener('pointerdown', tap);   // (it holds for reading; a tap after 3.6 s goes on)
    try { await E.until(() => tapped || H.t >= 8.6); } finally { removeEventListener('pointerdown', tap); tags.show(false); }
  },
  // which clip he plays: the state of the ride, in order of what matters most (a trick, a fall into foam, the jump, the turn, the speed)
  clips(E, rdt) {
    const R = S.fox, race = S.phase === 'race', ev = S.clipEv; S.clipEv = null;
    if (ev === 'splash' || ev === 'wobble') R.play(ev === 'splash' ? 'splash_hit' : 'wobble', 0.15);
    else if (ev === 'land') R.play('land', 0.15);
    else if (ev === 'takeoff') R.play('takeoff', 0.15);
    else if (ev === 'launch') R.play('start_launch', 0.2);
    else if (ev && ev.trick) { const nm = TRICK_CLIP[ev.trick]; if (R.acts[nm]) R.play(nm, 0.15, R.dur(nm) / Math.max(0.3, ev.dur)); }
    if (!R.busy()) {
      let want;
      if (S.phase === 'menu' || S.phase === 'start') want = 'idle_float';
      else if (S.phase === 'done') want = E.T - S.doneT > 1.2 ? 'cheer' : 'brake';
      else if (S.air) want = 'air';
      else { const side = S.vx * LEFT; want = Math.abs(S.vx) > 8 ? (side > 0 ? 'hard_turn_left' : 'hard_turn_right') : Math.abs(S.vx) > 3 ? (side > 0 ? 'lean_left' : 'lean_right') : S.turboT > 0 ? 'ride_fast' : 'ride';
        if (race && want === 'ride' && !S.FA.open && (S.lookT = (S.lookT || 0) - rdt) <= 0 && S.riders.some((r) => r.g.visible && r.s < S.s - 1 && r.s > S.s - 6)) { want = 'look_back'; S.lookT = 8; } }
      if (R.acts[want] && want !== R.cur) R.play(want, want === 'air' || want === 'look_back' ? 0.15 : 0.22); else if (want !== 'ride' && R.acts.ride && !R.acts[R.cur]) R.play('ride', 0.2);
    }
    R.mixer.update(rdt);
  },
  // a rider's clip: the same names as Foxino's; computer riders sometimes trick off a ramp, the friend's tricks come from their phone
  rivalClips(E, r, F, rdt, race) {
    const R = r.clip, vx = r.vxs || 0, trk = (id, air) => { const nm = TRICK_CLIP[id]; if (!R.acts[nm]) return false; R.play(nm, 0.15, R.dur(nm) / Math.max(0.35, air)); return true; };
    if (race && !r.launched) { r.launched = true; R.play('start_launch', 0.2); }
    if (r.air && !r.wasAir) { const air = 0.85 * 2 * Math.max(1, r.vy) / GRAV, tk = !F && hh(r.s * 0.37 + r.wob) < 0.5 ? TRICKS[Math.floor(hh(r.s + r.wob) * TRICKS.length) % TRICKS.length] : null; if (!(tk && air > 0.5 && trk(tk.id, air))) R.play('takeoff', 0.15); }
    else if (!r.air && r.wasAir) R.play('land', 0.15);
    r.wasAir = r.air;
    if (F && (F.n || 0) > (r.cn || 0)) { r.cn = F.n; const tk = TRICKS.find((k) => k.name === F.tr); if (tk) trk(tk.id, 0.7); }
    if (r.slowT > 0.9 && !r.splashed) { r.splashed = true; R.play('splash_hit', 0.15); } if (r.slowT <= 0) r.splashed = false;
    if (!R.busy()) { let want; const done = F ? r.fin : r.s >= L;
      if (S.phase === 'menu' || S.phase === 'start') want = 'idle_float';
      else if (done) { r.doneT = r.doneT || E.T; want = E.T - r.doneT > 1.2 ? 'cheer' : 'brake'; }
      else if (r.air) want = 'air';
      else want = Math.abs(vx) > 6 ? (vx * LEFT > 0 ? 'hard_turn_left' : 'hard_turn_right') : Math.abs(vx) > 2 ? (vx * LEFT > 0 ? 'lean_left' : 'lean_right') : (F ? F.tu : r.v > V_CRUISE * 1.12) ? 'ride_fast' : 'ride';
      if (want !== R.cur && R.acts[want]) R.play(want, want === 'air' ? 0.15 : 0.22); }
    R.mixer.update(rdt);
  },
  // where a pop goes: over him, and one above the other while the last ones are still up (never stacked on top of each other)
  popAt(E) { const now = E.T; S.pops = (S.pops || []).filter((x) => now - x < 1); S.pops.push(now); return S.ski.position.clone().setY(S.ski.position.y + 1.5 + (S.pops.length - 1) * 1.6); },
  gateAt(x) { let b = -1; GX.forEach((gx, k) => { if (Math.abs(x - gx) < GCLR + 0.4) b = k; }); return b; },
  update(E, dt, rdt) {
    if (!S.ski || !S.path) return; const { THREE } = E, P = S.path, I = S.input, t = E.T, FA = S.FA, race = S.phase === 'race';
    // the sea: swell, colours and light change section by section; the same amp lifts the water and everything on it
    const sec = secOf(S.s), SC = SECTIONS[S.phase === 'menu' || S.phase === 'start' ? 0 : sec], k1 = 1 - Math.exp(-0.6 * rdt);
    S.amp += (SC.amp - S.amp) * k1; S.waterU.uT.value = t; S.waterU.uAmp.value = S.amp;
    S.water.material.color.lerp(_c.setHex(SC.col), k1); S.waterU.uDeep.value.lerp(_c.setHex(SC.deep), k1);
    this.light(E, rdt, sec);
    if (race) { const lp = lapOf(S.s); if (lp !== S.lap) { S.lap = lp; if (!FA.open) this.lapCall(E); else S.lapLate = lp; } }
    if (race && S.lapLate != null && !FA.open && E.T - FA.closedAt > 0.4) { S.lapLate = null; this.lapCall(E); }
    if (race && sec !== S.sec) { S.sec = sec; if (!FA.open) E.banner(SECTIONS[sec].name, SECTIONS[sec].hint, 1200); else S.secLate = sec; }
    if (race && S.secLate != null && !FA.open && E.T - FA.closedAt > 0.4) { E.banner(SECTIONS[S.secLate].name, SECTIONS[S.secLate].hint, 1100); S.secLate = null; }
    if (race || S.phase === 'done') {
      S.dblT = Math.max(0, (S.dblT || 0) - dt); S.cutT = Math.max(0, (S.cutT || 0) - dt); S.turboT = Math.max(0, S.turboT - dt); S.splashT = Math.max(0, S.splashT - dt); S.slowT = Math.max(0, S.slowT - dt); S.rockT = Math.max(0, S.rockT - dt);
      const cruise = S.phase === 'done' ? (E.T - (S.doneT || 0) > 4 ? 3 : 9) : S.turboT > 0 ? V_TURBO : V_CRUISE - (S.slowT > 0 ? 4 : 0);
      S.v += (cruise - S.v) * (1 - Math.exp(-(S.turboT > 0 ? 2.5 : 0.9) * dt));
      const G = S.gates.find((g) => !g.done && g.s - S.s > -2);
      if (FA.open && G && G.s > S.s) { const cap = Math.max(V_CRUISE * 0.7, (G.s - S.s) / Math.max(0.3, 4.6 - FA.openFor())); if (S.v > cap) S.v = cap + (S.v - cap) * Math.exp(-8 * dt); }   // (boosts, or a question that came up late after a wrong answer, never cut its 4 s: he eases off a little)
      S.s += S.v * dt;
      // where he wants to be: the finger / keys, or (tests) the bot's gate
      let tx = S.x; const K = I.keys || {}, kx = (K.ArrowRight || K.d || K.D ? 1 : 0) - (K.ArrowLeft || K.a || K.A ? 1 : 0);
      if (I.on && I.tx != null) tx = I.tx; else if (kx) { tx = S.x + kx * 14 * dt * 2; I.tx = null; }
      if (BOT && race) tx = this.botLine(G);
      // the gate assist: in the last 22 m he is drawn into the gate nearest where he is heading (never onto a post), gently
      if (G && G.s - S.s < 22 && G.s - S.s > 0) { const a = 1 - sstep(4, 22, G.s - S.s); let b = 0; GX.forEach((gx, k) => { if (Math.abs(gx - tx) < Math.abs(GX[b] - tx)) b = k; }); tx += (GX[b] - tx) * a * 0.85; }
      const wall = wallAt(S.s + 10), wb = wallAt(S.s); tx = cl(tx, -wall, wall);
      const w = 4.2, sub = Math.max(1, Math.ceil(dt / 0.012)), h = dt / sub;
      for (let j = 0; j < sub; j++) { S.vx += (w * w * (tx - S.x) - 2 * w * S.vx) * h; S.vx = cl(S.vx, -16, 16); S.x += S.vx * h; }
      if (Math.abs(S.x) > wb + 0.3) { S.x = Math.sign(S.x) * (wb + 0.3); S.vx *= -0.3; }   // (the walls: a soft bounce, never a stop)
      const dv = S.items.find((o) => o.t === 'div' && wrapD(S.s - o.a) > 0 && wrapD(S.s - o.b) < 0); if (dv && Math.abs(S.x - dv.x) < dv.w + 0.5) { const sd = Math.sign(S.x - dv.x || S.vx || 1); S.x = dv.x + sd * (dv.w + 0.5); S.vx = sd * Math.abs(S.vx) * 0.3; }   // (the sandbar: he slides off it to the side he is on)
    } else { S.s = 0; S.x = S.x0 || 0; }
    this.place(E, rdt, t);
    this.course(E, dt, rdt, t);
    this.rivals(E, dt, rdt, t);
    // the friend's phone gets ours 10 times a second (sports/mp.js); the lobby gets the progress and the points
    if (S.mp && S.phase !== 'menu') E.mpSend({ ph: S.phase, s: Math.round(S.s * 100) / 100, x: Math.round(S.x * 100) / 100, v: Math.round(S.v * 10) / 10, tx: Math.round((S.trx || 0) * 100) / 100, ty: Math.round((S.try || 0) * 100) / 100, tu: S.turboT > 0 ? 1 : 0, n: S.tricks, tr: S.lastTrick || '', pts: S.pts, fin: S.phase === 'done' ? 1 : 0 });
    if (race) E.send({ p: Math.min(1, S.s / L), v: String(S.pts) });
    this.cull(E);
    if (BARE) { if (S.a) S.a.g.visible = false; if (S.fox) S.fox.sc.visible = false; for (const r of S.riders) r.g.visible = false; }
    if (race) { E.hud(PLACE[S.place], `LAP ${S.lap}/${LAPS} · ${S.pts} pts`); E.progress(S.s / L); }
    else if (S.phase !== 'done') E.hud('', 'JETSKI');
    FA.update(rdt);
    if (S.pod) S.pod.update(rdt, t);
    this.camera(E, rdt);
    sndTick(E, rdt);
    this.warm(E);
  },
  // (T1's sign-off: the first race in a fresh window had one 0.8–0.9 s frame where the race hands over to the podium, the second race none.
  //  The podium copies of the riders are never drawn in the race, and the rivals' copies keep their opaque materials (in the race theirs fade),
  //  so their shaders compiled right there. On the third frame after the build they are drawn once, 30 m behind the camera, where nothing
  //  shows; the next frame takes them out again.)
  warm(E) {
    if (S.warmUndo) { for (const f of S.warmUndo) f(); S.warmUndo = null; E.maxTris = 0; return; }
    if (!(S.warmN > 0) || --S.warmN > 0 || QS.get('warm') === '0') return;   // (?warm=0: without it, for tests)
    const undo = S.warmUndo = [], cam = E.camera, at = new E.THREE.Vector3(); cam.getWorldDirection(at); at.multiplyScalar(-30).add(cam.position);
    for (const a of [S.podA, ...S.riders.map((r) => r.podA)]) { if (!a || !a.g || a.g.parent) continue;
      const g = a.g, v = g.visible, p = g.position.clone(); g.visible = true; g.position.copy(at); E.scene.add(g); g.updateMatrixWorld(true);
      undo.push(() => { E.scene.remove(g); g.visible = v; g.position.copy(p); g.updateMatrixWorld(true); }); }
    if (S.meterEl && S.meterEl.className === 'hidden') { S.meterEl.className = ''; undo.push(() => { if (S.phase !== 'race') S.meterEl.className = 'hidden'; }); }   /* (BUG 225: the turbo meter is first drawn at GO: 90-100 ms of raster on this PC) */
    try { E.banner('GO!', 'JETSKI', 250); const c = S.ski.position.clone().setY(S.ski.position.y + 1.5); const AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ!', NUM = '+0123456789'; for (const k of ['perfect', 'good', 'bad']) E.pop(AZ, c, k, NUM); E.pop((S.riders[1] && S.riders[1].name || 'Abc') + ': abcdefghijklmnopqrstuvwxyz', c, 'good');   /* (and a rider's trick pop: lower case and the colon) */   /* (every letter and digit in each pop style: a first BACKFLIP! or DOUBLE JUMP! then has its glyphs ready) */ S.FA.warmFx && S.FA.warmFx(); this.lens(8); } catch (e) {}   /* (and the drops on the lens after a big jump) */   /* (BUG 225: the first pop of each kind and the first answer burst, drawn once behind the loading screen) */
    const pk = S.pk; if (pk && !pk.root.visible) { const p = pk.root.position.clone(); pk.root.position.copy(at); pk.root.visible = pk.conf.mesh.visible = pk.spray.points.visible = true; pk.root.updateMatrixWorld(true);
      undo.push(() => { pk.root.position.copy(p); pk.root.updateMatrixWorld(true); pk.hide(); }); }   /* (BUG 222: the podium's own shaders and textures too) */
  },
  // the test bot: the gate fastask wants (right, or wrong for ?bot=wrong), otherwise the fast-line buoys, the ramps and round the barrels
  botLine(G) {
    const FA = S.FA, k = FA.botPick(); if (G && G.s - S.s < OPEN + 20 && k >= 0) return GX[k];
    let nx = null, nd = 1e9; for (const o of S.items) { if (o.t !== 'ramp' && o.t !== 'boost' && o.t !== 'slalom') continue; const d = wrapD(o.s - S.s); if (d > 2 && d < 60 && d < nd && !isDone(o, S.s)) { nd = d; nx = o; } }
    return nx ? nx.x + (nx.t === 'slalom' ? Math.sign(nx.x) * 1.4 : 0) : 3 * Math.sin(S.s * 0.02);
  },
  lapCall(E) { if (S.lap === LAPS) { E.banner('FINAL LAP!', `lap ${LAPS} of ${LAPS}`, 1500); E.sfx.star && E.sfx.star(3); } else E.banner(`LAP ${S.lap}/${LAPS}`, 'round again!', 1200); snd('turbo', 0.5); },
  // the light: the cave is dark (Foxino, the gates and the words stay bright), the storm grey with lightning far away
  light(E, rdt, sec) {
    if (!S.base) return; const race = S.phase === 'race' || S.phase === 'done';
    const u = uOf(S.s), cave = race ? sstep(T0 - 16, T0 + 6, u) * (1 - sstep(T1 - 6, T1 + 16, u)) : 0, storm = race ? sstep(ZU(4) - 40, ZU(4) + 40, u) * (1 - sstep(ZU(0) - 40, ZU(0) + 20, u)) : 0;
    const dk = 1 - cave * (1 - SECTIONS[2].dark) - storm * (1 - SECTIONS[4].dark);
    S.boltT = Math.max(0, S.boltT - rdt); let flash = 0;
    if (storm > 0.5) { S.nextBolt -= rdt; if (S.nextBolt <= 0) { S.nextBolt = 4 + 4 * Math.random(); S.boltT = 0.22; const f = S.path.frame(S.s + 260, {}), sd = Math.random() < 0.5 ? -1 : 1; S.bolt.position.set(f.x + f.rx * sd * 90, 0, f.z + f.rz * sd * 90); S.bolt.rotation.y = Math.random() * 6;
      E.flash('rgba(235,240,255,.35)'); setTimeout(() => snd('thunder', 0.6 + 0.4 * Math.random()), 700); } }
    if (S.boltT > 0) flash = S.boltT > 0.11 || S.boltT < 0.05 ? 1 : 0; S.bolt.visible = flash > 0;
    E.sun.intensity = S.base.sun * dk * (1 + flash * 0.8); E.hemi.intensity = S.base.hemi * (0.55 + 0.45 * dk) * (1 + flash * 0.5); E.rim.intensity = S.base.rim * (0.8 + 0.2 * dk);
    E.fogColor = _c.setHex(S.base.fog).lerp(_c2.setHex(cave > 0.5 ? 0x1a2a3a : 0x8796aa), Math.max(cave * 0.85, storm * 0.6)).getHex();
    for (const m of S.gateMats) m.emissiveIntensity = cave * 0.55;   // (the gates glow a little in the dark)
    S.rain.material.opacity = storm * 0.45; S.rain.visible = storm > 0.02;
    if (S.rain.visible) { const c = E.camera.position, p = S.rainPos, n = p.length / 6, fall = rdt * 26; S.rain.position.set(c.x, 0, c.z); S.rain.rotation.y = S.path.frame(S.s, {}).yaw;
      for (let i = 0; i < n; i++) { let y = p[i * 6 + 1] - fall; if (y < -1) y += 27; p[i * 6 + 1] = y; p[i * 6 + 4] = y + 1.3; } S.rain.geometry.attributes.position.needsUpdate = true; }
  },
  // the craft on the wave: it floats at the surface's height and leans with its slope; off a crest that drops faster than gravity, or off a ramp's lip, it flies
  place(E, rdt, t) {
    if (S.pod) return;   // (on the podium his jet ski is moored alongside it)
    const P = S.path, fr = P.frame(S.s, {}), p = S.ski.position, A = S.amp;
    const wx = fr.x + fr.rx * S.x, wz = fr.z + fr.rz * S.x;
    const d = 1.1, hf = waveH(wx + fr.fx * d, wz + fr.fz * d, t, A), hb = waveH(wx - fr.fx * d, wz - fr.fz * d, t, A), hl = waveH(wx - fr.rx * 0.6, wz - fr.rz * 0.6, t, A), hr = waveH(wx + fr.rx * 0.6, wz + fr.rz * 0.6, t, A);
    let hs = Math.max(waveH(wx, wz, t, A), (hf + hb) / 2), rampPitch = null;   // (the higher of the middle and the ends: the waves never wash over the deck)
    const rp = S.items.find((o) => o.t === 'ramp' && Math.abs(wrapD(S.s - o.s)) < o.L / 2 + 0.2 && Math.abs(S.x - o.x) < o.W);
    if (rp) { const u = wrapD(S.s - rp.s) / rp.L + 0.5, ry = waveH(rp.wx, rp.wz, t, A) * 0.6 + 0.08 * rp.k + cl(u, 0, 1) * rp.H; if (ry > hs - 0.05) { hs = ry; rampPitch = -Math.atan2(rp.H, rp.L); S.ramp = rp; } }
    if (S.y == null) { S.y = hs; S.vy = 0; }
    S.vy -= GRAV * rdt; let y = S.y + S.vy * rdt;
    if (S.ramp && !rp && !S.air) { S.vy = (4.5 + S.v * 0.2) * Math.sqrt(S.ramp.k / RK); y = S.y + S.vy * rdt; S.air = true; S.airT = 0; S.ramp.dk = occ(S.ramp, S.s); if (S.ramp.dbl && S.dblT > 0 && S.phase === 'race') { S.pts += 40; E.pop('DOUBLE JUMP!', this.popAt(E), 'perfect', '+40'); } if (S.ramp.dbl) S.dblT = 2.5; if (S.ramp.cut && S.phase === 'race') S.cutT = 3; S.clipEv = 'takeoff'; S.ramp = null; E.sfx.whoosh && E.sfx.whoosh(); }   // (off the lip: up he goes)
    if (y <= hs) { const was = S.air, airT = S.airT || 0; const vSurf = (hs - (S.hsPrev ?? hs)) / Math.max(1e-3, rdt); y = hs; S.vy = Math.max(vSurf, 0); S.air = false; S.airT = 0;
      if (was && airT > 0.35) this.land(E, airT); }
    else { if (!S.air && y - hs > 0.12) { S.air = true; S.airT = 0; } if (S.air) S.airT = (S.airT || 0) + rdt; }
    if (!rp) S.ramp = null;
    S.y = y; S.hsPrev = hs;
    p.set(wx, y - 0.04, wz);
    // tricks: asked for by a swipe up while in the air (a recent one counts as soon as he takes off); the bot does one on every jump
    if (S.air && !S.trick && S.phase === 'race' && (performance.now() - (S.trickReq || 0) < 450 || (BOT && S.airT > 0.05))) {
      const left = (S.vy + Math.sqrt(Math.max(0, S.vy * S.vy + 2 * GRAV * Math.max(0, y - hs)))) / GRAV;   // (time until he is back on the water)
      if (left > 0.42) { const tk = TRICKS[S.tricksTried = ((S.tricksTried || 0) + 1) % TRICKS.length]; S.trick = { ...tk, T: 0, dur: Math.min(tk.dur, left * 0.88) }; S.trickReq = 0; S.clipEv = { trick: tk.id, dur: S.trick.dur }; E.sfx.click && E.sfx.click(); } }
    // lean: the slope under it (front-back and side-to-side) plus the bank of the turn; smoothed, slower in the air
    const k = 1 - Math.exp(-(S.air ? 2 : 8) * rdt), wob = (S.splashT > 0 || S.rockT > 0 || S.slowT > 0) ? Math.sin(t * 16) * 0.12 : 0;
    S.pitch += (cl(rampPitch != null ? rampPitch : -Math.atan2(hf - hb, 2 * d), -0.5, 0.5) + (S.air ? -0.1 + S.vy * 0.015 : 0) - S.pitch) * k;
    S.roll += (cl(Math.atan2(hr - hl, 1.2) * 0.8 - S.vx * (S.fox ? 0.02 : 0.045), -0.7, 0.7) + wob - S.roll) * k;
    S.yawOff += (cl(-S.vx * 0.02, -0.3, 0.3) - S.yawOff) * (1 - Math.exp(-6 * rdt));
    let ry = 0, rx = 0;
    if (S.trick) { const T = S.trick; T.T += rdt; const u = cl(T.T / T.dur, 0, 1), e = u * u * (3 - 2 * u); if (T.id === 'spin') ry = e * Math.PI * 2; if (T.id === 'flip') rx = -e * Math.PI * 2; T.u = u; }
    S.trx = rx; S.try = ry; if (S.trick && S.fox && CLIP_TRICK_ROT && S.fox.acts[TRICK_CLIP[S.trick.id]]) rx = ry = 0;   // (his clip spins him and the craft; the friend's phone still gets the turn to draw)
    S.ski.rotation.order = 'YXZ'; S.ski.rotation.set(S.pitch + rx, fr.yaw - S.yawOff + ry, S.roll);
    if (S.bars) S.bars.rotation.y = cl(-S.vx * 0.04, -0.45, 0.45);
    // the wake and spray start at the craft (the wake rides the same waves and fades as it spreads); a water jet in a turbo
    const hAt = (x, z) => waveH(x, z, t, A), race = S.phase === 'race' || S.phase === 'done';
    S.wake.update(t, wx - fr.fx * STERN, wz - fr.fz * STERN, fr.rx, fr.rz, race && !S.air ? (S.turboT > 0 ? 1.25 : 1) : 0, hAt);
    if (S.phase === 'race' && !S.air && rdt > 0.002) { const back = _v.set(wx - fr.fx * (STERN + 0.1), y + 0.1, wz - fr.fz * (STERN + 0.1));
      if (S.turboT > 0) { spray(E, back, 3, -fr.fx * 3, 2.6, -fr.fz * 3, 2.4, 0.13); spray(E, back, 2, 0, 1.8, 0, 3, 0.1); } else if (Math.random() < 0.5) spray(E, back, 1, 0, 0.7, 0, 1.2, 0.12);
      if (Math.abs(S.vx) > 7 && Math.random() < 0.6) spray(E, _v.set(wx + fr.fx * 0.6, y + 0.2, wz + fr.fz * 0.6), 2, -Math.sign(S.vx) * fr.rx * 3, 1.6, -Math.sign(S.vx) * fr.rz * 3, 2, 0.12); }   // (a hard turn throws a sheet of spray)
    if (S.face && !S.pod) S.face.update(rdt, S.phase === 'done');
    if (S.fox && !S.pod) this.clips(E, rdt); else if (S.a && !S.pod) { S.a.pose(this.pose(t), S.trick ? 18 : 10, rdt); S.a.update(); }   // (on the podium the podium poses him)
  },
  land(E, airT) {
    S.jumps++; S.clipEv = 'land'; if (S.face && !S.trick) S.face.smile(0.9); snd('splash', Math.min(1.2, 0.5 + airT * 0.5)); const p = S.ski.position; for (let j = 0; j < 2; j++) spray(E, p, 18, 0, 2.4, 0, 3.6, 0.2); E.shake(0.15 + Math.min(0.25, airT * 0.15));
    if (airT > 0.75) this.lens(4 + Math.floor(airT * 4));
    const T = S.trick; S.trick = null; if (!T) return;
    if (T.u >= 0.96) { S.tricks++; S.lastTrick = T.name; const add = 60; S.pts += add; this.fill(E, 0.34); E.pop(T.name, this.popAt(E), 'perfect', `+${add}`); E.sfx.star && E.sfx.star(2); }
    else { S.splashT = 0.6; S.clipEv = 'wobble'; E.pop('WOBBLE!', this.popAt(E), 'bad'); }
  },
  // the turbo meter: tricks and skims fill it; full = a turbo by itself
  fill(E, a) {
    S.meter = Math.min(1, S.meter + a); const el = S.meterEl; el.querySelector('i').style.height = `${S.meter * 100}%`; el.classList.toggle('full', S.meter >= 1);
    if (S.meter >= 1) { S.meter = 0; S.turboT = Math.max(S.turboT, 2.5); snd('turbo'); setTimeout(() => { el.querySelector('i').style.height = '0%'; el.classList.remove('full'); }, 500); E.pop('TURBO!', this.popAt(E), 'good'); E.sfx.star && E.sfx.star(3); E.shake(0.2); }
  },
  lens(n) { const el = S.lensEl; n = Math.round(n * (0.4 + 0.6 * QL.fx)); for (let i = 0; i < n; i++) { const d = document.createElement('i'), r = 30 + Math.random() * 70; d.style.cssText = `left:${Math.random() * 100}%;top:${Math.random() * 100}%;width:${r}px;height:${r}px;margin:-${r / 2}px`; el.appendChild(d);
    setTimeout(() => { d.style.opacity = '0'; }, 400 + Math.random() * 500); setTimeout(() => d.remove(), 1600); } },
  // the floating course: everything bobs on the waves; buoy pairs (fast line), ramps (in place()), barrels and their foam
  course(E, dt, rdt, t) {
    const FA = S.FA, race = S.phase === 'race';
    for (const o of S.items) {
      const d = wrapD(o.s - S.s), k = occ(o, S.s), near = d > -30 && d < (o.t === 'ramp' || o.t === 'div' ? 165 : S.mp ? 130 : 160);   /* (ramps (2k triangles each: the wreck bay has four) and the sandbar from 165 m, the rest from 160 m: specks before that) */
      o.g.visible = near && !S.pod && !(o.t === 'barrel' && o.hk === k); if (o.foam)   /* (BUG 223: not on the podium) */ o.foam.visible = o.foamT > 0;
      if (o.foamT > 0) { o.foamT -= dt; const u = 1 - o.foamT / 3.2; o.foam.scale.set(1.2 + 2.4 * Math.min(1, u * 3), 0.7 + 0.6 * Math.min(1, u * 3), 1.6 + 2.6 * Math.min(1, u * 3)); o.foam.material.opacity = 0.85 * Math.min(1, o.foamT); o.foam.position.y = waveH(o.wx, o.wz, t, S.amp) + 0.2; }
      if (!near) continue;
      if (o.t !== 'div' && o.t !== 'hoop') o.g.position.y = waveH(o.wx, o.wz, t, S.amp) * (o.t === 'ramp' ? 0.6 : 1) + (o.t === 'boost' ? 0.02 : 0);
      if (o.t === 'barrel') o.g.rotation.z = Math.sin(t * 1.4 + o.s) * 0.12; else if (o.t === 'slalom') o.g.rotation.z = Math.sin(t * 1.7 + o.s) * 0.07;
      if (!race) continue;
      const ds = -d, dx = S.x - o.x;
      if (o.t === 'barrel' && o.foamT > 0 && Math.abs(ds) < 2.5 && Math.abs(dx) < 2.6 && !FA.open && o.foamHitMe !== k && o.burstBy !== 'me') { o.foamHitMe = k; S.slowT = 0.8; E.pop('FOAM!', this.popAt(E), 'bad'); }   // (a rival burst it just ahead: a short slow-down)
      if (o.dk === k) continue;
      if (o.t === 'boost' && Math.abs(ds) < 2.5 && Math.abs(dx) < 1.8) { o.dk = k; S.turboT = Math.max(S.turboT, 1.4); S.v = Math.max(S.v, V_CRUISE + 2); snd('turbo', 0.7); E.shake(0.12);
        if (o.cut && S.cutT > 0) { S.pts += 30; E.pop('SHORTCUT!', this.popAt(E), 'perfect', '+30'); E.sfx.star && E.sfx.star(2); } else E.pop('BOOST!', this.popAt(E), 'good'); }
      if (o.t === 'slalom' && ds > 0 && ds < 3) { o.dk = k; if (o.j === 0) S.slal = 0; const ok = o.x > 0 ? S.x > o.x + 0.5 : S.x < o.x - 0.5;   // (round each buoy on its outside: a weave)
        if (ok) { S.slal++; const all = o.j === 4 && S.slal === 5; S.pts += all ? 60 : 10; E.pop(all ? 'PERFECT SLALOM!' : 'SLALOM!', this.popAt(E), all ? 'perfect' : 'good', all ? '+60' : '+10'); if (all) { this.fill(E, 0.34); E.sfx.star && E.sfx.star(3); } else E.sfx.star && E.sfx.star(1); }
        else if (Math.abs(dx) < o.r + 0.3 && !FA.open) { S.rockT = 0.4; E.shake(0.06); } }   // (a bump on the buoy: a wobble, never a stop)
      if (o.t === 'hoop' && ds > 0 && ds < 3) { o.dk = k; if (Math.abs(dx) < o.r && Math.abs(S.y + 0.7 - o.y) < o.r) { S.pts += 50; this.fill(E, 0.34); E.pop('THROUGH THE HOOP!', this.popAt(E), 'perfect', '+50'); E.sfx.star && E.sfx.star(3); } }
      if (o.t === 'barrel' && Math.abs(ds) < 1.2 && Math.abs(dx) < 2.6) { o.dk = o.hk = k; this.burst(E, o, S.ski.position);
        if (Math.abs(dx) < 1.0 && !FA.open) { S.slowT = 0.6; S.v = Math.max(12, S.v - 3); S.clipEv = 'wobble'; E.pop('BONK!', this.popAt(E), 'bad'); E.shake(0.3); }   // (straight into it: a wobble, never a stop)
        else { S.skims++; S.pts += 15; this.fill(E, 0.12); E.pop('SKIM!', this.popAt(E), 'good', '+15'); } }
    }
    for (const m of S.boostMats || []) m.emissiveIntensity = 0.6 + 0.6 * Math.sin(t * 6);
  },
  burst(E, o, at) { if (at === S.ski.position || at.distanceTo(S.ski.position) < 30) snd('burst'); o.foamT = 3.2; o.foam.position.set(o.wx, at.y, o.wz); o.foam.rotation.y = o.yaw; o.burstBy = at === S.ski.position ? 'me' : 'rival'; for (let j = 0; j < 3; j++) spray(E, _v.set(o.wx, at.y + 0.5, o.wz), 16, 0, 2.5, 0, 4, 0.22); E.sfx.pop && E.sfx.pop(true); },
  pose(t) {
    const p = { y: 0, tail: 0 }; for (const j of ['hips', 'spine', 'neck', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'ankleL', 'legR', 'kneeR', 'ankleR']) p[j] = [0, 0, 0];
    const lean = S.roll, T = S.trick;
    p.legL = [-1.25, 0, 0.3]; p.legR = [-1.25, 0, -0.3]; p.kneeL = [1.45, 0, 0]; p.kneeR = [1.45, 0, 0];
    p.spine = [0.4 + (S.turboT > 0 ? 0.15 : 0), 0, lean * 0.35]; p.head = [-0.3 + 0.03 * Math.sin(t * 3), 0, -lean * 0.45];
    p.armL = [-1.05, 0, 0.3]; p.armR = [-1.05, 0, -0.3]; p.elbowL = [-0.55, 0, 0]; p.elbowR = [-0.55, 0, 0];
    if (T && T.id === 'nohand') { const a = Math.sin(Math.PI * cl(T.u || 0, 0, 1)); p.armL = [-1.05 - 1.6 * a, 0, 0.3 + 0.9 * a]; p.armR = [-1.05 - 1.6 * a, 0, -0.3 - 0.9 * a]; p.elbowL = p.elbowR = [-0.55 * (1 - a), 0, 0]; }
    if (T && T.id === 'super') { const a = Math.sin(Math.PI * cl(T.u || 0, 0, 1)); p.legL = [-1.25 + 1.9 * a, 0, 0.3]; p.legR = [-1.25 + 1.9 * a, 0, -0.3]; p.kneeL = p.kneeR = [1.45 * (1 - a), 0, 0]; p.spine = [0.4 + 0.5 * a, 0, 0]; }
    if (S.phase === 'done') { p.armR = [-2.6, 0, -0.4]; p.elbowR = [-0.2, 0, 0]; }   // (a wave at the finish)
    p.y = -0.33; return p;
  },
  // the computer riders: on the same water, near his pace (a little rubber band), through a gate of their own, over the ramps; their wakes rock him
  rivals(E, dt, rdt, t) {
    const P = S.path, fr = {}, race = S.phase === 'race' || S.phase === 'done';
    let ahead = 0;
    for (const r of S.riders) {
      // the friend: where their own phone says they are (smoothed, a little ahead by their speed since the last word); hidden if they left
      let F = null;
      if (r.friend) { F = E.mpFriend; if (!(S.mp && E.MP.alive && F && F.s != null && F.ph !== 'menu')) { r.g.visible = false; r.tag.style.display = 'none'; r.wake.update(t, r.g.position.x, r.g.position.z, 1, 0, 0, (x, z) => waveH(x, z, t, S.amp)); continue; }
        r.g.visible = true; const tgt = F.s + (F.fin ? 0 : Math.min(0.4, (performance.now() - F.at) / 1000) * (F.v || 0));
        r.s = Math.abs(tgt - r.s) > 30 ? tgt : r.s + (tgt - r.s) * (1 - Math.exp(-6 * rdt)); r.v = F.v || 0; r.fin = !!F.fin; }
      r.slowT = Math.max(0, r.slowT - dt);
      if (race && !F) { const gapM = r.s - S.s, want = (V_CRUISE + 1.0) * r.skill + cl(-gapM * 0.06, -3, 3) + Math.sin(t * 0.3 + r.wob) * 1.2 - (r.slowT > 0 ? 5 : 0); r.v += (want - r.v) * (1 - Math.exp(-0.8 * dt)); if (r.s < L + 60) r.s += r.v * dt; }
      const G = S.gates.find((g) => g.s > r.s - 1), nx = S.items.find((o) => { const d = wrapD(o.s - r.s); return d > 3 && d < 50 && (o.t === 'ramp' || o.t === 'boost' || o.t === 'slalom'); }), wall = wallAt(r.s) - 1, inSplit = wrapD(r.s - SPLIT[0]) > -45 && wrapD(r.s - SPLIT[1]) < 0;
      const want = G && G.s - r.s < 50 ? GX[Math.floor(hh(G.i * 7 + r.wob) * 3)] : inSplit ? (hh(r.wob * 3 + lapOf(r.s)) < 0.5 ? 6.5 : -8) : nx && hh(r.wob + nx.s) < 0.6 ? nx.x + (nx.t === 'slalom' ? Math.sign(nx.x) * 1.4 : 0) : r.x0 * (wall / LANE) + 3 * Math.sin(r.s * 0.03 + r.wob);
      const px = r.x; r.x += ((F ? F.x : cl(want, -wall, wall)) - r.x) * (1 - Math.exp(-(F ? 8 : 1.6) * dt)); if (dt > 1e-4) r.vxs += ((r.x - px) / dt - r.vxs) * (1 - Math.exp(-6 * dt));
      // barrels: a rival bursts what it skims; foam slows it
      for (const o of S.items) { if ((o.t !== 'barrel' && o.t !== 'boost') || Math.abs(wrapD(r.s - o.s)) > (o.t === 'boost' ? 2.5 : 1.5) || Math.abs(r.x - o.x) > (o.t === 'boost' ? 1.8 : 2.6)) continue; const k = occ(o, r.s), key = o.s + '_' + k;
        if (o.t === 'boost') { if (r.bk !== key && race) { r.bk = key; r.v += 4; } continue; }
        if (o.dk !== k && race) { o.dk = o.hk = k; this.burst(E, o, r.g.position); } else if (o.foamT > 0 && o.burstBy === 'me' && r.fk !== key) { r.fk = key; r.slowT = 1; } }
      { const dv = S.items.find((o) => o.t === 'div' && wrapD(r.s - o.a) > 0 && wrapD(r.s - o.b) < 0); if (dv && Math.abs(r.x - dv.x) < dv.w + 0.6) r.x = dv.x + Math.sign(r.x - dv.x || 1) * (dv.w + 0.6); }   // (round the sandbar, never over it)
      P.frame(r.s, fr); const wx = fr.x + fr.rx * r.x, wz = fr.z + fr.rz * r.x; let hs = waveH(wx, wz, t, S.amp), pitch = -Math.atan2(waveH(wx + fr.fx, wz + fr.fz, t, S.amp) - waveH(wx - fr.fx, wz - fr.fz, t, S.amp), 2);
      const rp = S.items.find((o) => o.t === 'ramp' && Math.abs(wrapD(r.s - o.s)) < o.L / 2 + 0.2 && Math.abs(r.x - o.x) < o.W);
      if (rp) { const ry = waveH(rp.wx, rp.wz, t, S.amp) * 0.6 + 0.08 * rp.k + cl(wrapD(r.s - rp.s) / rp.L + 0.5, 0, 1) * rp.H; if (ry > hs) { hs = ry; pitch = -0.25; r.onRamp = rp; } }
      if (r.y == null) r.y = hs; r.vy -= GRAV * rdt; let y = r.y + r.vy * rdt;
      if (r.onRamp && !rp && !r.air) { r.vy = (4.5 + r.v * 0.2) * Math.sqrt(r.onRamp.k / RK); y = r.y + r.vy * rdt; r.air = true; r.onRamp = false; }
      if (y <= hs) { y = hs; r.vy = 0; r.air = false; } r.y = y; if (!rp) r.onRamp = false;
      r.g.position.set(wx, y - 0.04, wz); const dc = r.g.position.distanceTo(E.camera.position); r.g.visible = dc > 5.5 && !S.pod; const lth = S.mp ? (!r.friend && innerWidth > innerHeight ? 10 : 18) : 24, lod = dc > lth + (r.lo.visible ? -1.5 : 1.5);   /* (BUG 226: 3 m between going light and going full again: no one-frame flips) */   /* (BUG 224: a party in landscape sees more riders at once: the computer riders go light from 10 m) */   /* (a party game: the friend is a full Foxino, so the others go light sooner) */ if (r.lo.visible !== lod) { r.lo.visible = lod; r.ski.visible = !lod; }   /* (never right in the lens: a rider just behind him passes under the camera) */ r.g.rotation.order = 'YXZ'; let tx = 0, ty = 0;
      if (F) { const k = 1 - Math.exp(-15 * rdt); for (const [a, b] of [['tx', F.tx || 0], ['ty', F.ty || 0]]) { const c = r[a] || 0; r[a] = Math.abs(b - c) > 3 ? b : c + (b - c) * k; } if (r.air && !r.clip) { tx = r.tx; ty = r.ty; } }   /* (their tricks, only while it is in the air here; with clips the trick clip spins them) */
      r.g.rotation.set((r.air ? -0.1 : pitch) + tx, fr.yaw + ty, Math.sin(t * 1.3 + r.wob) * (r.clip ? 0.05 : 0.12));
      if (r.clip && r.g.visible && !lod) this.rivalClips(E, r, F, rdt, race); else if (r.clip) { r.wasAir = r.air; r.cn = F ? F.n || 0 : 0; }
      r.wake.update(t, wx - fr.fx * STERN, wz - fr.fz * STERN, fr.rx, fr.rz, race && !r.air && r.g.visible ? 1 : 0,   /* (no foam from a rider hidden next to the camera: it smeared white over the screen's edge) */ (x, z) => waveH(x, z, t, S.amp));
      if (race && rdt > 0.002 && !r.air && Math.random() < 0.35) spray(E, _v.set(wx - fr.fx * (STERN + 0.1), y + 0.1, wz - fr.fz * (STERN + 0.1)), 1, 0, 0.7, 0, 1.2, 0.12);
      if (F && F.tu && race && rdt > 0.002 && !r.air) spray(E, _v.set(wx - fr.fx * (STERN + 0.1), y + 0.1, wz - fr.fz * (STERN + 0.1)), 2, -fr.fx * 3, 2.4, -fr.fz * 3, 2.4, 0.13);   // (their turbo jet)
      // its wake rocks him (a nudge and a wobble, never while a question is up)
      // side by side: nobody rides through anybody. A computer rider makes room; the friend and he each nudge themselves away on their own phone (never during a question)
      const dxs = r.x - S.x, dss = r.s - S.s;
      if (S.phase === 'race' && Math.abs(dss) < 2.8 && Math.abs(dxs) < 1.7 && !S.air && !r.air) { if (!F) r.x += Math.sign(dxs || 1) * (1.7 - Math.abs(dxs)) * Math.min(1, 8 * dt); else if (!S.FA.open && S.rockT <= 0) { S.rockT = 0.6; S.vx -= Math.sign(dxs || 1) * 5; E.shake(0.1); } }
      const blk = S.phase !== 'menu' && dss < -0.5 && dss > -8.5 && Math.abs(dxs) < 2.6; r.fade += ((blk ? 0.28 : 1) - r.fade) * (1 - Math.exp(-8 * rdt));   // (right behind him, in the camera's line: see-through)
      if (Math.abs(r.fade - r.fadeSet) > 0.01) { r.fadeSet = r.fade; for (const m of r.mats) { m.opacity = r.fade; m.depthWrite = r.fade > 0.97; } }
      const ds = r.s - S.s; if (S.phase === 'race' && ds > 2.5 && ds < 14 && Math.abs(r.x - S.x) < 2.6 && !S.air && !S.FA.open && S.rockT <= 0) { S.rockT = 0.7; S.vx += Math.sign(S.x - r.x || 1) * 3; E.shake(0.08); }
      if (F) { const sp = _v.copy(r.g.position); sp.y += 2.2; sp.project(E.camera); const vis = sp.z < 1 && Math.abs(sp.x) < 1.05 && Math.abs(sp.y) < 1.05 && !S.FA.open && !S.pod && dc > 8 && dc < 90;   /* (their name over them; never over a question) */
        r.tag.style.display = vis ? 'block' : 'none'; if (vis) r.tag.style.transform = `translate(${((sp.x * 0.5 + 0.5) * innerWidth).toFixed(1)}px, ${((-sp.y * 0.5 + 0.5) * innerHeight).toFixed(1)}px) translate(-50%, -100%)`;
        if ((F.n || 0) > r.n) { r.n = F.n; if (vis && F.tr) E.pop(`${r.name}: ${F.tr}`, r.g.position.clone().setY(r.g.position.y + 1.8), 'good'); } }
      if (r.s > S.s) ahead++;
    }
    if (S.phase === 'race') S.place = ahead + 1;
  },
  cull(E) {
    for (const g of S.gates) { const d = g.s - S.s, on = d > -8 && d < g.gap - 8.5, inf = sstep(g.gap - 8.5, g.gap - 34, d);   /* (one set in view at a time (two sets = 15k triangles): the next set comes up when the last one is 8 m behind him and the camera is past it, and inflates) */
      for (const m of g.set) { m.visible = on; if (on) { const y = waveH(m.position.x, m.position.z, S.waterU.uT.value, S.amp); m.position.y = y * 0.85; m.rotation.z = Math.sin(S.waterU.uT.value * 1.1 + g.ph + m.position.x) * 0.04; m.scale.set(0.3 + 0.7 * inf, Math.max(0.02, inf), 0.3 + 0.7 * inf); } } }
    const cp = E.camera.position, cd = S._cd || (S._cd = new E.THREE.Vector3()); E.camera.getWorldDirection(cd); const cx = cp.x, cz = cp.z, nl = Math.hypot(cd.x, cd.z) || 1, fx = cd.x / nl, fz = cd.z / nl;
    const see = (x, z, far) => { const dx = x - cx, dz = z - cz, dd = Math.hypot(dx, dz), ah = dx * fx + dz * fz, sd = Math.abs(dx * fz - dz * fx); return dd < far && ah > -14 && sd < ah * 1.6 + 40 ? dd : -1; };   // (near enough and in front of the camera, give or take a big piece's size: the instances are drawn wherever they are, on screen or not)
    for (const o of S.scen) { const far = (o.userData.far || 330) * QL.dist, dd = see(o.position.x, o.position.z, far); o.visible = dd >= 0;
      if (o.userData.rise && o.visible) o.position.y = -9 * (1 - sstep(far, far - 35, dd));
      const lod = o.userData.lod; if (lod && o.visible) { const fa = dd > 100; if (lod.lo.visible !== fa) { lod.lo.visible = fa; lod.hi.visible = !fa; } } }   // (islands come up out of the sea far ahead: no pop-in)
    const M4 = S._m4 || (S._m4 = new E.THREE.Matrix4()), cand = S._cand || (S._cand = []);
    for (const I of S.insts || []) { const far = I.far * QL.dist; cand.length = 0;
      for (const it of I.list) { const x = it.x != null ? it.x : it.m.elements[12], z = it.z != null ? it.z : it.m.elements[14], dd = see(x, z, far); if (dd >= 0) cand.push([dd, it]); }
      if (cand.length > I.cap) cand.sort((a, b) => a[0] - b[0]);   // (more than it can draw: the nearest)
      const n = Math.min(I.cap, cand.length);
      for (let k = 0; k < n; k++) { const [dd, it] = cand[k]; let m = it.m; if (I.rise) { M4.copy(m); M4.elements[13] -= 9 * (1 - sstep(far, far - 35, dd)); m = M4; } for (const p of I.parts) { p.setMatrixAt(k, m); if (it.c) p.setColorAt(k, it.c); } }
      for (const p of I.parts) { p.count = n; p.visible = n > 0; if (n) { p.instanceMatrix.needsUpdate = true; if (p.instanceColor) p.instanceColor.needsUpdate = true; } } }   // (they come up out of the sea far ahead, like the islands)
    const u = uOf(S.s), inCave = u > T0 + 4 && u < T1 - 4 && !S.pod && S.phase !== 'menu';   // (in the tunnel no shadows are cast (the roof would hide them anyway): the shadow pass costs nothing there)
    if (inCave !== !!S.inCave) { S.inCave = inCave; E.scene.traverse((o) => { if (!o.isMesh) return; if (inCave) { if (o.castShadow) { o.userData.cs = 1; o.castShadow = false; } } else if (o.userData.cs) { o.userData.cs = 0; o.castShadow = true; } }); }
    if (S.lamp) S.lamp.material.emissiveIntensity = (performance.now() % 2400) < 420 ? 2.4 : 0.2;
    if (S.cave) S.cave.visible = see(S.caveAt[0], S.caveAt[1], 420) >= 0;
    for (const [i, r] of ROL.entries()) { r.A = r.a0 * (0.9 + 0.1 * Math.sin(S.waterU.uT.value * 1.1 + i * 1.7)); S.waterU.uRP.value[i].z = r.A; }   // (the rollers breathe a little)
  },
  camera(E, rdt) {
    const { THREE } = E, P = S.path, portrait = innerHeight > innerWidth, p = S.ski.position;
    if (S.pod) { const c = S.pod.cam(); E.cam(c.pos, c.look, c.k, c.fov); E.focusAt = c.focus; E.focus = c.pos.distanceTo(c.focus); S.water.position.set(E.camera.position.x, 0, E.camera.position.z); return; }   // (the podium's camera move)
    const cs = window.JS_CAM != null ? window.JS_CAM : CAMSIDE; if (cs != null) { const a = S.ski.rotation.y + cs, v = new THREE.Vector3(Math.sin(a), 0, Math.cos(a)); E.cam(p.clone().addScaledVector(v, 3.2).setY(p.y + 1.0), p.clone().setY(p.y + 0.75), 30, 40); E.focusAt = p; E.focus = 3.2; S.water.position.set(p.x, 0, p.z); return; }   // (test: ?cam=side|front|back, close on the rider)
    if (S.phase === 'menu' || S.phase === 'start') { const ang = E.T * 0.25 + 2.4; E.cam(new THREE.Vector3(p.x + Math.sin(ang) * 7, p.y + 2.2, p.z + Math.cos(ang) * 7), p.clone().setY(p.y + 0.8), 3, 52); E.focusAt = p; E.focus = 7;
      S.water.position.set(p.x, 0, p.z); S.water.rotation.y = 0; return; }
    if (S.phase === 'done') { const f = P.frame(S.s + 3.4, {}), sd = S.x > 4 ? -1 : 1;   // (BUG 214: the finish shot from his front quarter, a little above him, quick to follow: all of Foxino in frame)
      E.cam(new THREE.Vector3(f.x + f.rx * (S.x + 3.5 * sd), Math.max(0, p.y) + 2.0, f.z + f.rz * (S.x + 3.5 * sd)), p.clone().setY(Math.max(0, p.y) + 0.7), 7, portrait ? 52 : 42); E.focusAt = p; E.focus = p.distanceTo(E.camera.position);
      S.water.position.set(E.camera.position.x, 0, E.camera.position.z); S.water.rotation.y = f.yaw + Math.PI; return; }
    const c = P.frame(S.s - 5.4, {}), f = P.frame(S.s + 16, {}), lat = S.x * 0.85, fov = (portrait ? 68 : 58) + (S.turboT > 0 ? 7 : 0);
    const pos = new THREE.Vector3(c.x + c.rx * lat, Math.max(p.y * 0.6, 0) + 2.35, c.z + c.rz * lat), look = new THREE.Vector3(f.x + f.rx * S.x * 0.6, (portrait ? 1.25 : 0.8) + Math.max(0, p.y) * 0.3, f.z + f.rz * S.x * 0.6);
    E.cam(pos, look, 6, fov); E.focusAt = p; E.focus = p.distanceTo(E.camera.position);
    // the water patch rides with the camera, turned to the course: most of it ahead
    const cr = P.frame(S.s, {}); S.water.position.set(E.camera.position.x, 0, E.camera.position.z); S.water.rotation.y = cr.yaw;
  },
};
// ---------- Foxino's clips (B1's foxino-jetski.glb: life jacket, shorts, goggles; the jet ski under its `trick` node, like MTB's bike). Taken only
// when the file has its clips (?rider=old: the engine's drawn Foxino instead; the phone copy -m on Low). One-shots hold their last
// frame; 0.15-0.25 s cross-fades. LEFT: +1 if lean_left is the way he goes when S.vx > 0 (his left is the course's +x).
const CAMSIDE = { side: Math.PI / 2, front: 0, back: Math.PI, q: Math.PI / 4 }[QS.get('cam')] ?? null, FOX_FILE = 'foxino-jetski' + (QL.level === 'low' ? '-m' : ''), FOX_ON = QS.get('rider') !== 'old', LEFT = 1, CLIP_TRICK_ROT = true;   // (CLIP_TRICK_ROT: the trick clips spin/flip rider and craft themselves)
const ONCE = new Set(['start_launch', 'brake', 'cheer', 'takeoff', 'land', 'trick_superman', 'trick_nohander', 'trick_360', 'trick_backflip', 'wobble', 'splash_hit', 'look_back']);
const TRICK_CLIP = { spin: 'trick_360', flip: 'trick_backflip', super: 'trick_superman', nohand: 'trick_nohander' };
async function makeClipRider(E, url) {
  const { THREE } = E, g = await E.loadGLB(url); if (!g || !g.animations || g.animations.length < 8) return null;   // (no clips yet: the drawn Foxino rides)
  const sc = g.scene; sc.traverse((o) => { if (!o.isMesh) return; o.castShadow = !!o.isSkinnedMesh; if (!o.isSkinnedMesh) o.userData.noCast = true; else o.frustumCulled = false; o.receiveShadow = true; });
  sc.traverse((o) => { if (o.isMesh && o.material && o.material.map) o.material.map.colorSpace = THREE.SRGBColorSpace; });
  const mixer = new THREE.AnimationMixer(sc), acts = {}; for (const c of g.animations) { const a = mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } acts[c.name] = a; }
  const R = { sc, mixer, acts, cur: '', hasCraft: !!sc.getObjectByName('SM_JetSki_Hull'), bars: sc.getObjectByName('SM_JetSki_Handlebar'), jetOut: sc.getObjectByName('JetOut'),
    play(name, fade = 0.2, speed = 1) { const a = acts[name]; if (!a) return false; a.timeScale = speed; if (name === R.cur && !ONCE.has(name)) return true; const old = acts[R.cur]; a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play(); if (old && old !== a) a.crossFadeFrom(old, fade, false); R.cur = name; return true; },
    busy() { const a = acts[R.cur]; return !!a && ONCE.has(R.cur) && a.time < a.getClip().duration - 0.04; },
    dur(name) { const a = acts[name]; return a ? a.getClip().duration : 0; } };
  R.bow = sc.getObjectByName('Bow'); R.body = sc.getObjectByName('Armature'); R.podSrc = K.cloneSkinned(sc); R.face = miniFace(sc);
  R.play('idle_float', 0); return R;
}
// ---------- the podium's Foxino: a copy of B1's rider (made before any clip plays, so his bones are at rest) posed by the shared podium poses, with
// the same joint map as the football Foxino (penalty/foxino-glb.js), on B1's own materials and with no cuts to his mesh. Same shape as
// E.makeActor's result (g, fox.bones, pose, update). Its jet-ski parts stay hidden: he stands on the block, his jet ski is moored alongside.
const PB = { hips: 'Hips', spine: 'Spine', neck: 'Neck', head: 'Head', armL: 'LeftArm', elbowL: 'LeftForeArm', armR: 'RightArm', elbowR: 'RightForeArm',
  legL: 'LeftUpLeg', kneeL: 'LeftLeg', ankleL: 'LeftFoot', legR: 'RightUpLeg', kneeR: 'RightLeg', ankleR: 'RightFoot' };
const PP = { hips: null, spine: 'hips', neck: 'spine', head: 'neck', armL: 'spine', elbowL: 'armL', armR: 'spine', elbowR: 'armR', legL: 'hips', kneeL: 'legL', ankleL: 'kneeL', legR: 'hips', kneeR: 'legR', ankleR: 'kneeR' };
const PO = Object.keys(PP), PSTR = new Set(['armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'legR', 'kneeR']);
// his face (B1 kept the shape keys): mouth closed, a short smile on a right answer or a clean landing, held at the finish; a blink every 2-6 s
function miniFace(root) {
  const ms = []; root.traverse((o) => { if (o.isMesh && o.morphTargetDictionary && Object.keys(o.morphTargetDictionary).some((n) => /^(Mouth|Eye)/.test(n))) ms.push(o); }); if (!ms.length) return null;
  const has = (n) => ms.some((m) => m.morphTargetDictionary[n] != null), eyes = has('EyesClosed') ? ['EyesClosed'] : ['EyeClosedL', 'EyeClosedR'].filter(has);
  const set = (n, v) => { for (const m of ms) { const i = m.morphTargetDictionary[n]; if (i != null) m.morphTargetInfluences[i] = v; } };
  const F = { sm: 0, smT: 0, next: 1 + Math.random() * 3, bt: -1,
    smile(s = 1.2) { F.smT = Math.max(F.smT, s); },
    update(dt, hold = false) { F.smT = Math.max(0, F.smT - dt); F.sm += ((hold || F.smT > 0 ? 1 : 0) - F.sm) * (1 - Math.exp(-dt * 20)); set('MouthClosed', 1); set('MouthSmile', F.sm);
      if (F.bt < 0) { F.next -= dt; if (F.next <= 0) F.bt = 0; } else { F.bt += dt; if (F.bt > 0.16) { F.bt = -1; F.next = 2 + Math.random() * 4; } }
      const u = F.bt < 0 ? 1 : F.bt / 0.16, c = u < 0.4 ? u / 0.4 : Math.max(0, 1 - (u - 0.4) / 0.6); for (const n of eyes) set(n, 0.15 + 0.85 * c * c * (3 - 2 * c)); } };
  F.update(0); return F;
}
function makeBoneRider(E, sc) {
  const { THREE } = E; if (!sc) return null; sc.updateMatrixWorld(true);
  const bones = {}; sc.traverse((o) => { if (o.isBone) bones[o.name.replace(/^mixamorig:?/, '')] = o; }); if (!bones.Hips) return null;
  const skin = []; sc.traverse((o) => { if (!o.isMesh) return; if (o.isSkinnedMesh) { skin.push(o); o.frustumCulled = false; o.castShadow = true; o.receiveShadow = true; } else { o.visible = false; o.userData.noCast = true; } });   // (a craft inside his file stays hidden: the game's own jet ski carries him)
  const box = new THREE.Box3(); for (const m of skin) box.expandByObject(m, true);
  const hp = bones.Hips.getWorldPosition(new THREE.Vector3()), g = new THREE.Group(), body = new THREE.Group(); g.add(body); body.add(sc);
  sc.position.set(-hp.x, -box.min.y, -hp.z); sc.updateMatrixWorld(true);
  const all = []; bones.Hips.traverse((b) => { if (b.isBone) all.push(b); });
  const rest = new Map(); for (const b of all) rest.set(b, { local: b.quaternion.clone(), world: b.getWorldQuaternion(new THREE.Quaternion()) });
  const armQ = bones.Hips.parent.getWorldQuaternion(new THREE.Quaternion()), DOWN = new THREE.Vector3(0, -1, 0), fix = {};
  for (const j of PO) { const b = bones[PB[j]]; fix[j] = new THREE.Quaternion(); if (!b || !PSTR.has(j)) continue; const ch = b.children.find((c) => c.isBone); if (!ch) continue;
    fix[j].setFromUnitVectors(ch.getWorldPosition(new THREE.Vector3()).sub(b.getWorldPosition(new THREE.Vector3())).normalize(), DOWN); }
  const jointOf = new Map(PO.filter((j) => bones[PB[j]]).map((j) => [bones[PB[j]], j])), sp1 = bones.Spine1, sp2 = bones.Spine2;
  const cur = { y: 0 }, D = {}, R = {}; for (const j of PO) { cur[j] = [0, 0, 0]; D[j] = new THREE.Quaternion(); R[j] = new THREE.Quaternion(); }
  const eul = new THREE.Euler(), tgt = new Map(), tmp = new THREE.Quaternion(), inv = new THREE.Quaternion(), I = new THREE.Quaternion(); for (const b of all) tgt.set(b, new THREE.Quaternion());
  const solve = () => {
    for (const j of PO) { const c = cur[j]; R[j].setFromEuler(eul.set(c[0], c[1], c[2], j === 'armL' || j === 'armR' ? 'ZXY' : 'XYZ')); if (PP[j]) D[j].copy(D[PP[j]]).multiply(R[j]); else D[j].copy(R[j]); }
    for (const b of all) { const j = jointOf.get(b), T = tgt.get(b), r = rest.get(b), pT = b.parent && tgt.has(b.parent) ? tgt.get(b.parent) : armQ;
      if (j === 'spine') T.copy(D.hips).multiply(tmp.copy(I).slerp(R.spine, 1 / 3)).multiply(r.world);
      else if (b === sp1) T.copy(D.hips).multiply(tmp.copy(I).slerp(R.spine, 2 / 3)).multiply(r.world);
      else if (b === sp2) T.copy(D.spine).multiply(r.world);
      else if (j) T.copy(D[j]).multiply(fix[j]).multiply(r.world);
      else T.copy(pT).multiply(r.local);
      b.quaternion.copy(inv.copy(pT).invert().multiply(T)); } };
  const A = { g, fox: { bones }, hipsY: hp.y - box.min.y, b1: true, tris: skin.reduce((n, m) => n + (m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count) / 3, 0),
    pose(P, k = 12, dt = 1 / 60) { const a = k === Infinity ? 1 : 1 - Math.exp(-k * dt); for (const j of PO) { const c = cur[j], t = P[j]; if (!t) continue; c[0] += (t[0] - c[0]) * a; c[1] += (t[1] - c[1]) * a; c[2] += (t[2] - c[2]) * a; }
      cur.y += ((P.y || 0) - cur.y) * a; body.position.y = cur.y; solve(); },
    update() {} };
  A.face = miniFace(sc); A.pose({ y: 0 }, Infinity, 0); return A;
}
// ---------- the sounds, all made with WebAudio in code (like MTB's): the motor (it revs with the speed, higher in a turbo and when the jet is out
// of the water in a jump), the water rushing under the hull, the sea's swell; gulls over the harbour and the reef, drips echoing in the cave, rain
// and far thunder in the storm; one-shots for a landing splash, a barrel bursting, a turbo. Asleep until the first tap or PLAY (phones' rule).
const SND = { ok: false };
let AC = null;
function sndInit() {
  if (SND.ok) return; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; } const A = AC; SND.ok = true;
  const n = A.sampleRate * 2, wb = A.createBuffer(1, n, A.sampleRate), wd = wb.getChannelData(0); for (let i = 0; i < n; i++) wd[i] = Math.random() * 2 - 1; SND.white = wb;
  const bb = A.createBuffer(1, n, A.sampleRate), bd = bb.getChannelData(0); let br = 0; for (let i = 0; i < n; i++) { br = (br + 0.02 * (Math.random() * 2 - 1)) / 1.02; bd[i] = br * 3.5; } SND.brown = bb;
  SND.master = A.createGain(); SND.master.gain.value = 0; SND.master.connect(A.destination);
  SND.an = A.createAnalyser(); SND.an.fftSize = 512; SND.master.connect(SND.an);   // (tests: window.JETSKI_SND() reads the level)
  if (typeof window !== 'undefined') window.JETSKI_SND = () => { const d = new Float32Array(512); SND.an.getFloatTimeDomainData(d); let r = 0; for (const x of d) r += x * x; return { state: AC.state, rms: Math.sqrt(r / 512), eng: SND.eng.o1.frequency.value, rush: SND.rush.g.gain.value, rain: SND.rain.g.gain.value }; };
  const loop = (buf, type, f, q) => { const src = A.createBufferSource(); src.buffer = buf; src.loop = true; const fl = A.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = A.createGain(); g.gain.value = 0; src.connect(fl).connect(g).connect(SND.master); src.start(); return { fl, g }; };
  SND.rush = loop(wb, 'bandpass', 1000, 0.7); SND.sea = loop(bb, 'lowpass', 420, 0.5); SND.rain = loop(wb, 'highpass', 2800, 0.5);
  const ef = A.createBiquadFilter(); ef.type = 'lowpass'; ef.frequency.value = 500; ef.Q.value = 2.5; const eg = A.createGain(); eg.gain.value = 0; ef.connect(eg).connect(SND.master);
  const o1 = A.createOscillator(); o1.type = 'sawtooth'; o1.frequency.value = 60; const o2 = A.createOscillator(); o2.type = 'square'; o2.frequency.value = 30; const g2 = A.createGain(); g2.gain.value = 0.45;
  const lfo = A.createOscillator(); lfo.frequency.value = 11; const lg = A.createGain(); lg.gain.value = 2.5; lfo.connect(lg); lg.connect(o1.frequency);   // (the motor's chug)
  o1.connect(ef); o2.connect(g2).connect(ef); o1.start(); o2.start(); lfo.start(); SND.eng = { o1, o2, ef, eg, lfo };
  SND.next = { gull: 1.5, drip: 0.8 };
  document.addEventListener('visibilitychange', () => { if (document.hidden) A.suspend().catch(() => {}); else A.resume().catch(() => {}); });   // (silent while the page is hidden)
}
function sndWake() { sndInit(); if (AC && AC.state === 'suspended') AC.resume().catch(() => {}); }
function blip(type, f0, f1, dur, vol, when = 0) { const A = AC, t = A.currentTime + when, o = A.createOscillator(), g = A.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + Math.min(0.02, dur / 4)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g).connect(SND.master); o.start(t); o.stop(t + dur + 0.05); }
function noiseHit(buf, type, f, q, dur, vol, when = 0, f1 = null) { const A = AC, t = A.currentTime + when, src = A.createBufferSource(); src.buffer = buf; const fl = A.createBiquadFilter(); fl.type = type; fl.frequency.setValueAtTime(f, t); if (f1) fl.frequency.exponentialRampToValueAtTime(f1, t + dur); fl.Q.value = q; const g = A.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + Math.min(0.03, dur / 5)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); src.connect(fl).connect(g).connect(SND.master); src.start(t, Math.random() * 1.5); src.stop(t + dur + 0.05); }
function snd(kind, vol = 1) {
  if (!SND.ok || !AC || AC.state !== 'running' || isMuted()) return;
  try { if (kind === 'splash') { noiseHit(SND.white, 'lowpass', 2400, 0.7, 0.5 * vol + 0.25, 0.35 * vol, 0, 300); noiseHit(SND.brown, 'lowpass', 300, 0.7, 0.35, 0.4 * vol); }
    else if (kind === 'burst') { blip('sine', 420, 160, 0.12, 0.2); noiseHit(SND.white, 'bandpass', 1600, 1.2, 0.45, 0.28, 0.02, 400); }
    else if (kind === 'turbo') { noiseHit(SND.white, 'bandpass', 500, 1.5, 0.7, 0.22, 0, 3200); blip('sawtooth', 90, 180, 0.6, 0.06); }
    else if (kind === 'thunder') { noiseHit(SND.brown, 'lowpass', 260, 0.6, 2.2, 0.55 * vol, 0, 70); noiseHit(SND.brown, 'lowpass', 180, 0.6, 1.4, 0.35 * vol, 0.35, 60); } } catch (e) {}
}
function sndTick(E, rdt) {
  if (!SND.ok || !AC) return; const on = AC.state === 'running' && !isMuted(); SND.master.gain.value = on ? 0.85 : 0; if (!on) return;
  const k = 1 - Math.exp(-5 * rdt), to = (g, v) => { g.gain.value += (v - g.gain.value) * k; }, menu = S.phase === 'menu' || S.phase === 'start', done = S.phase === 'done';
  const sp = menu ? 0 : cl(S.v / V_TURBO, 0, 1.1), rev = menu ? 0.05 : sp + (S.air ? 0.35 : 0) + (S.turboT > 0 ? 0.12 : 0) + (S.splashT > 0 ? -0.15 : 0), M = SND.eng;
  M.o1.frequency.value += (52 + 92 * rev - M.o1.frequency.value) * k; M.o2.frequency.value = M.o1.frequency.value * 0.5; M.ef.frequency.value += (320 + 1500 * rev - M.ef.frequency.value) * k;
  to(M.eg, menu ? 0.03 : done && E.T - S.doneT > 4 ? 0.025 : 0.05 + 0.05 * rev);
  to(SND.rush.g, menu || S.air ? 0 : 0.04 + 0.13 * sp); SND.rush.fl.frequency.value = 800 + 700 * sp;
  to(SND.sea.g, 0.05 + 0.06 * Math.min(1.3, S.amp));
  const sec = menu ? 0 : secOf(S.s), storm = S.rain ? S.rain.material.opacity / 0.45 : 0, N = SND.next; to(SND.rain.g, storm * 0.06);
  N.gull -= rdt; if (N.gull <= 0) { N.gull = 2.5 + Math.random() * 4; if (sec <= 1) { const f = 1700 + Math.random() * 500, v = 0.02 + Math.random() * 0.015; blip('sine', f, f * 0.62, 0.28, v); blip('sine', f * 0.9, f * 0.55, 0.32, v * 0.8, 0.32); } }
  N.drip -= rdt; if (N.drip <= 0) { N.drip = 0.5 + Math.random() * 1.3; if (sec === 2 && !menu) { const f = 1200 + Math.random() * 900; blip('sine', f, f * 1.6, 0.07, 0.04); blip('sine', f, f * 1.6, 0.07, 0.015, 0.22); blip('sine', f, f * 1.6, 0.07, 0.006, 0.44); } }
}
// the spray: the level's share of the drops (a single drop comes with that chance)
function spray(E, p, n, ...a) { n *= QL.fx; const k = Math.floor(n) + (Math.random() < n % 1 ? 1 : 0); if (k > 0) E.spray.emit(p, k, ...a); }
let _c = null, _c2 = null, _v = null;   // (scratch objects, made in build(): THREE comes from the engine)
// the white wake: a ribbon through the craft's last ~1.6 s of positions at the stern, lying on the waves, widening and fading as it ages (one draw, 2×N triangles)
function makeWake(THREE, scene, N, w0, w1, a0, life = 1.6) {
  const pos = new Float32Array(N * 6), col = new Float32Array(N * 8).fill(1), idx = [], H = [];
  for (let i = 0; i < N - 1; i++) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 4)); g.setIndex(idx);
  const uv = new Float32Array(N * 4); for (let i = 0; i < N; i++) uv.set([0, i * 0.18, 1, i * 0.18], i * 4); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  const m = new THREE.MeshBasicMaterial({ map: foamTex(THREE), vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.userData.noCast = true; mesh.renderOrder = 1; scene.add(mesh); let vOff = 0;
  return { mesh, reset() { H.length = 0; },
    update(t, x, z, rx, rz, on, hAt) {
      const add = !H.length || H.length < 2 || Math.hypot(x - H[1].x, z - H[1].z) > 0.9, head = { x, z, rx, rz, on, t, id: add ? ++vOff : H[0].id };
      if (add) H.unshift(head); else H[0] = head;   // (the head follows the stern; a new point every 0.9 m; each point keeps its own texture row, so the foam stays put on the water)
      if (H.length > N) H.length = N;
      for (let i = 0; i < N; i++) { const h = H[Math.min(i, H.length - 1)], age = Math.min(1, (t - h.t) / life), w = (w0 + (w1 - w0) * Math.sqrt(age)) / 2, y = hAt(h.x, h.z) + 0.05;
        const al = i < H.length ? a0 * Math.min(1, h.on) * Math.pow(1 - age, 1.6) * (i === 0 ? 0 : i === 1 ? 0.5 : 1) * Math.min(1, (Math.min(H.length, N) - 1 - i) / 6) : 0,   /* (BUG 213: no hard start at the stern, the end tapers over its last 6 points) */ wk = w * Math.min(1.3, h.on || 1);
        pos.set([h.x - h.rx * wk, y, h.z - h.rz * wk, h.x + h.rx * wk, y, h.z + h.rz * wk], i * 6); col[i * 8 + 3] = al; col[i * 8 + 7] = al; uv[i * 4 + 1] = uv[i * 4 + 3] = h.id * 0.12; }
      g.attributes.position.needsUpdate = true; g.attributes.color.needsUpdate = true; g.attributes.uv.needsUpdate = true; } };
}
// the wake's foam: white blobs, densest along the middle and the two edges (the V of a wake), soft sides; tiles along the ribbon
let FOAM = null;
function foamTex(THREE) {
  if (FOAM) return FOAM; const c = document.createElement('canvas'); c.width = 64; c.height = 128; const g = c.getContext('2d'); g.clearRect(0, 0, 64, 128);
  for (let i = 0; i < 260; i++) { const u = Math.random(), x = u * 64, edge = Math.max(Math.exp(-((u - 0.5) ** 2) / 0.012), 0.8 * Math.exp(-((u - 0.2) ** 2) / 0.004), 0.8 * Math.exp(-((u - 0.8) ** 2) / 0.004));
    if (Math.random() > edge * 0.9 + 0.1) continue; const y = Math.random() * 128, r = 2 + Math.random() * 5; g.fillStyle = `rgba(255,255,255,${0.35 + 0.5 * Math.random()})`;
    for (const dy of [-128, 0, 128]) { g.beginPath(); g.arc(x, y + dy, r, 0, 6.283); g.fill(); } }
  g.globalCompositeOperation = 'destination-in'; const gr = g.createLinearGradient(0, 0, 64, 0); for (const [o, a] of [[0, 0], [0.3, 1], [0.7, 1], [1, 0]]) gr.addColorStop(o, `rgba(255,255,255,${a})`); g.fillStyle = gr; g.fillRect(0, 0, 64, 128); g.globalCompositeOperation = 'source-over';   // (BUG 213: the foam fades out towards the ribbon's sides: no ruler-straight edges)
  FOAM = new THREE.CanvasTexture(c); FOAM.wrapT = THREE.RepeatWrapping; FOAM.colorSpace = THREE.SRGBColorSpace; return FOAM;
}
