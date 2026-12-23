// AQUA ISLANDS (night 20 → 21 Dec 2026, owner C1). Michal's own map (Foxino-Aqua-Islands.html): a turquoise river loop round four floating
// islands in the sky, with four ramps that throw the riders over the gaps between them. A race of four laps against Rob, Bruno and Holly (or a
// friend): throttle is automatic, drag left/right (or the arrow keys, or tap an answer card) to steer.
// AQUA ISLANDS 2 (22 Dec 2026, Michal: "redesign the jet ski ... make the turning animations better make a question every jump and find a way to make
// the answers and the question good visible before the jump so the student has time to pick the right side"): sixteen questions, one at every jump.
// The question opens when he has landed from the last jump and stays until the ramp, at least 5.5 s; three big answer cards that never move
// (../toy/toyask.js) = the three lanes = the three hoops: left a magenta triangle, middle a gold circle, right a royal blue square, on the cards, the
// water, the ramps and the hoops alike. The right hoop = a turbo (wrong = no turbo, speed kept). ?aqua=old: the version before (aqua1.js).
// Swipe up (↑ / W / space) in the air for a trick, which fills the turbo meter. Kid-friendly: nobody is ever stopped dead, every jump lands.
// Built on jetski.js (same riders and jet skis, same questions, podium, party mode, sounds); the course is Michal's path module ported as it is.
// The map: his "Download GLB", slimmed, its river 100 m longer (models/aqua/aqua-map2.glb, blender/aqua2); the hoops, the arch and the riders are drawn here.
import { makeFastAsk, laneShape, makeSign, COLORS as LANEC } from '../toy/toyask.js?v=3';
import { applyToy, toyMaterial, toyTone } from '../toy/toykit.js?v=4';
import { makeToyFx } from '../toy/toyfx.js?v=5';
import { QL } from '/sports/perf.js?v=4';
import { isMuted } from '/penalty/sound.js';
import { MOODS } from '../mood.js?v=4';   // (the same module the engine uses)
import * as K from '../podium-kit.js?v=4'; import { mergeGeometries } from '/penalty/lib/BufferGeometryUtils.js';   // (the finish podium's shared pieces)   // (the game's mute button)   // (Low / Medium / High: the engine sets the resolution, shadows and haze; here the water grid, the spray and the rain, how far scenery is drawn)

const LAPS = 4, NG = LAPS * 4, READ = 5.6, MAP_V = 1, HR = 2.25;   // (READ: the seconds he has at least from the question to the lift-off; after a turbo he eases off a little for it)
const GX = [-6.15, 0, 6.15], GCLR = 1.85, LANE = 7.35;   // (Michal's three lanes; LANE: the river's widest half-width, at the jumps)
// (B1's v3 jet ski is Foxino size, 1.49 m: the ramps go to 0.65 (B1's advice), the wake and the jet start at its stern)
const RK = 0.65, RL = 6 * RK, RH = 1.52 * RK, RW = 2.1 * RK + 0.15, STERN = 0.8, SK = 0.58;   // (the three gates' centres across the lane, half their clear opening; the lane's half-width)
const V_CRUISE = 16, V_TURBO = 22, GRAV = 21;   // (Michal rides at 15.6 m/s; the jumps are drawn by distance, not speed)
const BANK = 0.61, NOSE = 0.75;   // (his lean in a full turn, 35°; how much of his real heading the nose shows)
const SECTIONS = [   // the four islands the river runs through (his node names); amp: a little ripple on the river
  { name: 'SHELL COVE', hint: 'Start and finish', amp: 0.05, dark: 1 },
  { name: 'EAST PALMS', hint: 'Fly through your answer!', amp: 0.05, dark: 1 },
  { name: 'CORAL KEY', hint: 'Big air!', amp: 0.05, dark: 1 },
  { name: 'SUNSET BAY', hint: 'Nearly home!', amp: 0.05, dark: 1 },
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
if (typeof window !== 'undefined') window.AQUA = S;   // (tests)
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const hh = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const QS = typeof location !== 'undefined' ? new URLSearchParams(location.search) : new URLSearchParams('');
const BOT = QS.get('bot') || '', BOTWAIT = +QS.get('botms') / 1000 || 2;   // (tests: the bot reads for 2 s, then steers over)
const PLACE = ['', '1st', '2nd', '3rd', '4th'];
const FROM = Math.max(0, Math.min(4, +QS.get('from') || 0)), FROM_LAP = Math.max(1, Math.min(LAPS, +QS.get('lap') || 1)), BARE = QS.get('bare') === '1';   // (tests: ?from=0..4 starts at that zone, ?lap=1..3 in that lap, its next gate next; ?bare=1 hides Foxino and the riders to measure the world's triangles)

// ---------- Michal's course (his path module, ported as it is: x east, z south, metres). Six corners joined by straights and circular bends,
// so the lap is a known length (467.7 m). Four of the straights cross a gap between two islands: a ramp (its lip LIPS m up, RUN m long), a
// flight over the gap (HGT m high at the top), a landing on the far island. Over each gap's middle (MID) hang the three hoops.
const CORN = [[-94, -38, 19], [-5, -15, 18], [77, -48, 19], [95, 36, 19], [7, 15, 19], [-77, 50, 19]];
const TURNS = CORN.map(([x, z, r], i) => { const [px, pz] = CORN.at(i - 1), [nx, nz] = CORN[(i + 1) % CORN.length]; const a = Math.atan2(z - pz, x - px), b = Math.atan2(nz - z, nx - x), d = Math.atan2(Math.sin(b - a), Math.cos(b - a)); return { x, z, r, d, trim: r * Math.tan(Math.abs(d) / 2), straight: Math.hypot(nx - x, nz - z) }; });
let C0 = 0; { let hd = Math.atan2(CORN[0][1] - CORN.at(-1)[1], CORN[0][0] - CORN.at(-1)[0]);
  for (const [i, v] of TURNS.entries()) { const nx = TURNS[(i + 1) % TURNS.length]; v.start = C0; v.a = hd; v.end = v.start + v.r * Math.abs(v.d); v.rad = v.r * Math.sign(v.d);
    v.cx = v.x - v.trim * Math.cos(v.a) - v.rad * Math.sin(v.a); v.cz = v.z - v.trim * Math.sin(v.a) + v.rad * Math.cos(v.a); hd += v.d; v.line = v.straight - v.trim - nx.trim; C0 = v.end + v.line; } }
// Aqua Islands 2 (22 Dec 2026, Michal: "a question every jump ... so the student has time to pick the right side"): the lap is 100 m longer. The map is
// cut twice where the river runs along TH (in the bend of corner 1, and in that of corner 4, where it runs back the other way); everything east
// of the cuts moves ADD m along TH, and the river gets a straight piece of ADD m at each cut. blender/aqua2/course.py is the same in Python.
const TH = -4 * Math.PI / 180, ADD = 50, SHX = ADD * Math.cos(TH), SHZ = ADD * Math.sin(TH), C = C0 + 2 * ADD;
const [CUTA, CUTB] = [[1, TH], [4, TH + Math.PI]].map(([i, want]) => { const v = TURNS[i], d = want - v.a; return v.start + Math.atan2(Math.sin(d), Math.cos(d)) * v.rad; });
const mod = (a, b) => a - b * Math.floor(a / b);
const oldU = (u) => { u = mod(u, C); if (u < CUTA) return [u, 0, 0]; if (u < CUTA + ADD) return [CUTA, u - CUTA, 0]; if (u < CUTB + ADD) return [u - ADD, 0, 1]; if (u < CUTB + 2 * ADD) return [CUTB, u - CUTB - ADD, 1]; return [u - 2 * ADD, 0, 0]; };   // (a place on the new lap: the place on his old one, the metres into a new straight, east of the cuts or not)
const newU = (u) => u + (u >= CUTA ? ADD : 0) + (u >= CUTB ? ADD : 0);
const partOf = (u) => { let k = 0; while (k < TURNS.length - 1 && u >= TURNS[k + 1].start) k++; return TURNS[k]; };
function route(u, side = 0) { const [o, m, east] = oldU(u), v = partOf(o), a = v.a + Math.min(o - v.start, v.end - v.start) / v.rad, d = Math.max(0, o - v.end) + m; return [v.cx + (v.rad + side) * Math.sin(a) + d * Math.cos(a) + (east ? SHX : 0), v.cz - (v.rad + side) * Math.cos(a) + d * Math.sin(a) + (east ? SHZ : 0)]; }
function angleAt(u) { const o = oldU(u)[0], v = partOf(o); return v.a + Math.min(o - v.start, v.end - v.start) / v.rad; }
function bendAt(u) { const [o, m] = oldU(u), v = partOf(o); return m > 0 || o >= v.end ? 0 : 1 / v.rad; }   // (how sharply the river turns there: 1 / metres, + = to his right)
const MID = [0, 1, 3, 4].map((i) => newU(TURNS[i].end + TURNS[i].line * 0.5 - 0.85));
const GAPS = [10.25, 9.3, 9.65, 11.8], LIPS = [3.15, 2.52, 3.0, 2.8], RUN = [9, 7.6, 9, 8.4], HGT = [5.4, 3.8, 5.75, 4.2];
const LIFT = (i) => MID[i] - GAPS[i], LAND = (i) => MID[i] + GAPS[i], SPAN = (i) => 2 * GAPS[i] + 2.7;
function rise(i, u) { const d = u - LIFT(i); if (d < 0) { const f = Math.max(0, Math.min(1, 1 + d / RUN[i])); return LIPS[i] * f * f; } const w = Math.max(0, Math.min(1, d / SPAN(i))); return LIPS[i] * (1 - w) + 4 * HGT[i] * w * (1 - w); }
const DECK = 0.27;   // (his ramps' deck stands 0.27 m over the curve: up onto it in the last metre before the ramp, eased off over the flight)
function deck(i, u) { const d = u - LIFT(i); if (d < 0) return DECK * Math.max(0, Math.min(1, (d + RUN[i] + 1) / 1)); return DECK * (1 - Math.max(0, Math.min(1, d / SPAN(i)))); }
function jumpAt(u) { u = mod(u, C); for (let i = 0; i < 4; i++) { const d = u - LIFT(i); if (d >= -RUN[i] - 1 && d <= SPAN(i)) return i; } return -1; }   // (on a ramp or over its gap)
const hLine = (u) => { u = mod(u, C); const i = jumpAt(u); return i < 0 ? 0 : rise(i, u) + deck(i, u); };   // (the ride's height at u: the river, a ramp, a flight)
const inAir = (u) => { u = mod(u, C); const i = jumpAt(u); return i >= 0 && u >= LIFT(i); };
function reach(u) { u = mod(u, C); let w = 5.1; for (let k = 0; k < 4; k++) { const d = u - MID[k], edge = GAPS[k] + (d < 0 ? 8 : 4); w = Math.max(w, 5.1 + 2.25 * sstep(0, 1, (edge + 12 - Math.abs(d)) / 12)); } return w; }   // (the river's half-width: wider round the jumps, where the three lanes are)
// the race: s from the grid (10 m behind his start stripe, 16 m before the loop's end) over five laps; u = the place on his loop
const STRIPE = C - 16, ARCH = 10, OFF = STRIPE - ARCH, L = LAPS * C + ARCH;
function makePath() {   // (the race's frame at any s: where the river is, which way it runs; +r is his left, as in jetski.js)
  return { frame(s, o = {}) { const u = s + OFF, p = route(u), a = angleAt(u); o.x = p[0]; o.z = p[1]; o.yaw = Math.PI / 2 - a; o.fx = Math.cos(a); o.fz = Math.sin(a); o.rx = -o.fz; o.rz = o.fx; return o; } };
}
const uOf = (s) => mod(s + OFF, C), wrapD = (d) => mod(d + C / 2, C) - C / 2;
const occ = (o, s) => Math.round((s - o.s) / C), isDone = (o, s) => o.dk === occ(o, s);
const lapOf = (s) => cl(Math.floor((s - ARCH) / C) + 1, 1, LAPS);
const secOf = (s) => { const u = uOf(s); for (let k = 3; k >= 0; k--) if (u >= MID[k]) return (k + 1) % 4; return 0; };   // (the island he is on: each jump lands on the next)
// the end card in landscape: two columns between LEAVE and the sound button, so all of it fits a 360 px high screen (the same as Darts)
const ENDCSS = ' @media (orientation:landscape) and (max-height:560px){body.aqOn #end{padding:calc(8px + var(--safe-t,0px)) calc(118px + var(--safe-r,0px)) calc(16px + var(--safe-b,0px)) calc(118px + var(--safe-l,0px))}' +
  'body.aqOn #end .panel{box-sizing:border-box;width:min(560px,100%);padding:12px 16px 10px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);grid-template-rows:auto auto auto 1fr auto;column-gap:14px;grid-template-areas:"kick line" "medal line" "title miss" "score miss" "btns btns"}' +
  'body.aqOn #endKick{grid-area:kick}body.aqOn #endMedal{grid-area:medal;font-size:50px}body.aqOn #endTitle{grid-area:title;font-size:26px}body.aqOn #end .endscore{grid-area:score}body.aqOn #endLine{grid-area:line;margin:0;align-self:center}' +
  'body.aqOn #missed{grid-area:miss;margin:4px 0 0;max-height:calc(100vh - 226px)}body.aqOn #end .endbtns{grid-area:btns;flex-direction:row;align-items:center;justify-content:center;gap:12px}body.aqOn #againBtn{font-size:24px;padding:11px 22px 10px}}';
const wallAt = (s) => Math.max(3.7, reach(uOf(s)) - 1.4);   // (inside Michal's buoys, 5.65 m out along the islands; the river opens to the outer hoops at the jumps)
const laneGap = (u) => Math.max(3.9, Math.min(GX[2], reach(u) - 1.2));   // (how far the outer lanes are from the middle one: 3.9 m along the islands, 6.15 at the ramps)
const steerQ = (vx, u) => cl(vx / 8.5 + bendAt(u) * 19 * 0.5, -1, 1);   // (how hard a rider turns, -1 left .. 1 right: sliding over, and half a turn for the river's own bends)
// the turn, as loose parts follow it: b = bars, head and body at once, n = the nose 0.08 s later, k = the bank 0.12 s later, each on its own spring with
// about 10 % overshoot, settled in a quarter second
const mkTurn = () => ({ H: [], b: 0, bv: 0, n: 0, nv: 0, k: 0, kv: 0 });
function turnStep(T, q, nose, t, dt) {
  const H = T.H; if (H.length && t < H[0][0]) H.length = 0; H.unshift([t, q, nose]); while (H.length > 2 && H[H.length - 1][0] < t - 0.3) H.pop();
  const ago = (d, c) => { for (const h of H) if (h[0] <= t - d) return h[c]; return H[H.length - 1][c]; }, a = ago(0.08, 2), b = ago(0.12, 1), n = Math.max(1, Math.ceil(dt / 0.01)), h = Math.min(0.1, dt) / n;
  for (let i = 0; i < n; i++) { T.bv += (400 * (q - T.b) - 24.8 * T.bv) * h; T.b += T.bv * h; T.nv += (289 * (a - T.n) - 20.4 * T.nv) * h; T.n += T.nv * h; T.kv += (225 * (b - T.k) - 17.7 * T.kv) * h; T.k += T.kv * h; }
}
const ROL = []; function rollH() { return 0; }   // (no storm rollers here)
function makeCourse() { return []; }   // (no floating course: the jumps are the islands' own ramps)
// the 16 questions: one at each jump, four a lap (s: its hoops, lift: the ramp's lip, land: back on the water)
function gatePlaces() { const g = []; for (let k = 0; k < LAPS; k++) for (let j = 0; j < 4; j++) { const s = k * C + mod(MID[j] - OFF, C); g.push({ s, j, lift: s - GAPS[j], land: s - GAPS[j] + SPAN(j) }); } return g.sort((a, b) => a.s - b.s); }
function sandbar(u, x) { u = mod(u, C); for (let i = 0; i < 4; i++) { const l = (u - LAND(i) - 0.4) / 7.6; if (l <= 0 || l >= 1) continue; const r = 1.7 * Math.sqrt(Math.sin(Math.PI * l)); for (const e of [-3.075, 3.075]) if (Math.abs(x - e) < r) x = e + r * Math.sign(x - e || 1); } return x; }   // (his sandbars between the landing lanes: a rider is eased off them)
S.geo = { hLine, uOf, jumpAt, MID, GAPS, LIFT, LAND, SPAN, RUN, reach, wallAt, laneGap, C, OFF, L, route };   // (tests: the course)

export default {   // (opened by aqua.js for ?aqua=old; the first version is aqua1.js, ?aqua=1)
  id: 'aqua', blurb: 'Four laps of a river round floating islands! Read the question, steer to the lane with the right word and fly through its hoop for a turbo. Swipe up in the air for a trick.',
  look2: true, mood: MOODS.ocean ? 'ocean' : 'day', moodSeed: 2.1,   // (the lead's ocean preset in mood.js; 'day' on a branch without it)
  light: { sunDir: [-0.4, 0.8, 0.45], fog: [160, 560], env: 0.7, flakes: 0 },
  bestShown: (s) => `${s} points`, bestKey: 'aqua1',
  async build(E, prog) {
    const { THREE } = E; S.path = makePath(); const P = S.path, fr = {}; _c = new THREE.Color(); _c2 = new THREE.Color(); _c3 = new THREE.Vector3(); _v = new THREE.Vector3();
    S.FA = makeFastAsk(E, { total: NG, burst: 'drops', gap: 0.1, onPick: (k) => { S.input.pick = k; S.input.tx = null; } });   // (the pure play is the flight; a tap on a card steers him to its lane)
    prog(5, 'Filling the lagoon…');
    const load = (n) => E.loadGLB(`models/jetski/${n}.glb?v=3`).then((g) => g.scene).catch((e) => { console.warn('aqua model', n, e); return null; });
    const [skiM, toyM, archM, mapM] = await Promise.all([FOX_ON ? null : load('jetski'), FOX_ON ? load('toy-jetski') : null, load('finish-arch'), E.loadGLB(`models/aqua/aqua-map2.glb?v=${MAP_V}`).then((g) => g.scene).catch((e) => { console.warn('aqua map', e); return null; })]);
    prog(30, 'Filling the lagoon…');
    S.water = new THREE.Object3D(); S.waterU = { uT: { value: 0 }, uAmp: { value: 0.05 } };   // (no sea under the islands: the river is the map's own water)
    prog(40, 'Hanging the hoops…');
    // ---- the hoops: three over each gap's middle, one per lane, in the lanes' colours (a ring and a see-through disc); shared by the laps
    const ringG = new THREE.TorusGeometry(HR + 0.08, 0.34, 8, 32), discG = new THREE.CircleGeometry(HR - 0.12, 24);
    S.hoopSets = [0, 1, 2, 3].map((j) => GX.map((x, k) => { const c = new THREE.Color(LANEC[k]), g = new THREE.Group();
      const ring = new THREE.Mesh(ringG, toyMaterial('glow', { color: LANEC[k], edge: true, keep: 1, own: true, transparent: true })), disc = new THREE.Mesh(discG, new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false }));
      ring.material.emissive.copy(c); ring.material.emissiveIntensity = 0; g.add(ring, disc); const u = MID[j], p = route(u, -x), a = angleAt(u); g.position.set(p[0], 1.25 + rise(j, u), p[1]); g.rotation.y = Math.PI / 2 - a;
      g.traverse((o) => { o.userData.noCast = true; }); g.userData.ring = ring; g.userData.k = k; E.scene.add(g); return g; }));
    S.items = makeCourse(); const GP = gatePlaces();
    for (let i = 0; i < NG; i++) { const g = GP[i]; S.gates.push({ ...g, set: S.hoopSets[g.j], i, done: false, ph: hh(i) * 6 }); }
    S.gateMats = [];
    // the signs over the three hoops: the same cards as on the screen, drawn anew for each question (the next jump's hoops carry them)
    S.signs = [0, 1, 2].map((k) => { const cv = makeSign('abc', k), tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(5, 2.5), new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, fog: false, toneMapped: false })); m.frustumCulled = false; m.renderOrder = 4; m.visible = false; m.userData.noCast = true; E.scene.add(m); return { cv, tx, m }; });
    this.lanes(E);
    prog(55, 'Raising the islands…');
    this.scenery(E, mapM, archM);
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
    S.a = null; S.fox = null; S.podA = null; S.toy = null; toyTone(E.renderer);   // (the toy look keeps its own colours under this game's light)
    if (FOX_ON) { try { S.fox = await makeClipRider(E, `models/jetski/${FOX_FILE}.glb?v=4`); } catch (e) { console.warn('foxino clips', e); S.fox = null; } }
    if (S.fox) { S.fox.sc.traverse((o) => { if ((o.isSkinnedMesh && !/Body/.test(o.name)) || (o.isMesh && /^SM_JetSki/.test(o.name))) { o.castShadow = false; o.userData.noCast = true; } });   // (his goggles and jacket: no shadow of their own)
      S.ski.add(S.fox.sc); if (S.fox.hasCraft) { S.craft.visible = false; S.bars = null; S.jetOut = S.fox.jetOut || S.jetOut; S.bow = S.fox.bow || S.bow; }   // (B1's Foxino and his jet ski, 20 clips; the clips turn the bars)
      try { S.podA = makeBoneRider(E, S.fox.podSrc); } catch (e) { console.warn('podium foxino', e); S.podA = null; }   // (a still copy of him, posed by the podium)
      if (toyM) { S.toy = putToySki(THREE, S.fox.sc, toyM, 'Foxino'); S.toy.show(QL.level === 'low' ? 1 : 0); } applyToy(S.fox.sc); if (S.podA) applyToy(S.podA.g); }   // (Blender D's jet ski on the same nodes: the clips go on turning its bars and jet)
    else { try { S.a = await E.makeActor({ gear: 'none' }); S.craft.add(S.a.g); S.a.g.position.copy(seatP).add(new THREE.Vector3(0, -0.02, -0.22)); S.a.g.scale.setScalar(0.85 * (skiM ? SK : 1)); } catch (e) { console.warn('foxino', e); S.a = null; } }
    S.face = (S.fox && S.fox.face) || (S.a && S.a.face) || null;
    S.craft.traverse((o) => { if (o.isMesh) o.userData.noCast = true; }); if (S.fox && S.fox.hasCraft) S.fox.sc.traverse((o) => { if (o.isMesh && !o.isSkinnedMesh) o.userData.noCast = true; });   // (the jet ski casts no shadow: 3.9k triangles saved in the shadow pass; Foxino casts his)
    S.ski.traverse((o) => { if (o.isMesh && !o.userData.noCast) o.castShadow = true; });
    S.wake = makeWake(THREE, E.scene, 34, 0.45, 3.6, 0.85); S.turn = mkTurn();
    // the splash rings where he lands: two flat rings that spread and fade
    { const rg = new THREE.RingGeometry(0.82, 1, 36); rg.rotateX(-Math.PI / 2); S.rings = [0, 1].map(() => { const m = new THREE.Mesh(rg, new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false })); m.frustumCulled = false; m.visible = false; m.renderOrder = 2; m.userData.noCast = true; E.scene.add(m); return { m, t: 9 }; }); }
    S.tfx = makeToyFx(E, { low: QL.level === 'low' }); S.tfx.warm();   // (the toy effects: chunky drops, stars, speed streaks)
    // ---- three computer riders: Rob, Bruno and Holly (B4 brings their riders; for now a grey rider on a jet ski in their colour)
    // (a party game: the friend is really on the water in Holly's place (their own phone's state, through sports/mp.js), with Rob and Bruno; the two
    // players start side by side, the host on the left)
    S.mp = !!(E.MP && E.MP.on); S.x0 = S.mp ? (E.MP.host ? -2.2 : 2.2) : 0;
    const RD = S.mp ? [['ROB', 0xe63d33, -3.4], ['BRUNO', 0x62b843, 3.4], [String(E.MP.fname || 'FRIEND').toUpperCase(), 0xf0399b, -S.x0, true]] : [['ROB', 0xe63d33, -3.4], ['BRUNO', 0x62b843, 3.4], ['HOLLY', 0x4d99f2, 0]];   // (the river is 10 m wide: two abreast ahead, one behind)
    // (B4's riders: Rob, Bruno the bear, Holly the hare and the friend (Foxino in magenta), each on a light jet ski, with Foxino's 20 clip names)
    const RFILE = { ROB: 'rob', BRUNO: 'bear', HOLLY: 'hare' }, rv = FOX_ON ? await Promise.all(RD.map(([nm, , , fr]) => { const f = fr ? 'friend' : RFILE[nm]; return f ? makeClipRider(E, `models/jetski/${f}-jetski${QL.level === 'low' ? '-m' : ''}.glb?v=4`).catch((e) => { console.warn('rider', f, e); return null; }) : null; })) : RD.map(() => null);
    S.riders = RD.map(([name, c, x, friend], i) => { const g = new THREE.Group(), R = rv[i], ski = R ? R.sc : mkSki(c); g.add(ski); const toy = R && toyM ? putToySki(THREE, R.sc, toyM, friend ? 'Friend' : name) : null; if (toy) toy.show(2);
      if (!R) { const f = farRider(THREE, friend ? 'FRIEND' : name); f.scale.setScalar(skiM ? 1 : 1 / SK); g.add(f); }   // (his file did not load: the small figure stands in)
      const lo = new THREE.Group(); lo.visible = false; g.add(lo);   /* (far off he is ~25 pixels tall: the far jet ski (805 triangles) with a simple rider in his colour) */
      { const lm = new THREE.MeshStandardMaterial({ color: c, roughness: 0.6 });
        if (toy) { g.updateMatrixWorld(true); const gi = g.matrixWorld.clone().invert(); for (const h of toy.lod[2]) { const m = new THREE.Mesh(h.geometry, h.material); m.applyMatrix4(gi.clone().multiply(h.matrixWorld)); lo.add(m); } } else { const h = new THREE.Mesh(new THREE.BoxGeometry(0.58, 0.3, 1.5), lm); h.position.y = 0.05; lo.add(h); }
        const f = farRider(THREE, friend ? 'FRIEND' : name); if (R) { g.updateMatrixWorld(true); f.applyMatrix4(g.matrixWorld.clone().invert().multiply(R.sc.matrixWorld)); } lo.add(f); }
      g.traverse((o) => { o.userData.noCast = true; o.castShadow = false; }); E.scene.add(g);   // (the riders cast no shadow: their bodies would be drawn twice)
      const mats = []; applyToy(g, { own: true }); g.traverse((o) => { if (o.isMesh && o !== (toy && toy.glow)) { o.material.transparent = true; mats.push(o.material); } });   /* (its own materials: it fades when it is between the camera and him) */
      let podA = null; if (R) { try { podA = makeBoneRider(E, R.podSrc); if (podA) applyToy(podA.g, { cast: false }); } catch (e) { podA = null; } }   // (their still copy for the podium)
      const r = { c, ski, lo, toy, mats, clip: R, podA, vxs: 0, turn: mkTurn(), fade: 1, fadeSet: 1, name, g, x0: x, x, s: 0, v: 0, y: 0, vy: 0, air: false, skill: [0.98, 1.0, 0.96][i], wob: hh(i + 3) * 6, slowT: 0, wake: makeWake(THREE, E.scene, 22, 0.6, 3.2, 0.6) };
      if (friend) { r.friend = true; r.tag = document.createElement('div'); r.tag.className = 'jsTag'; r.tag.textContent = name.slice(0, 12); document.body.appendChild(r.tag); }
      return r; });
    { const sp = (o) => o.traverse((q) => { if (!q.isMesh) return; for (const m of [].concat(q.material)) if (m.transparent && m.side === THREE.DoubleSide) m.forceSinglePass = true; }); for (const r of S.riders) sp(r.g); if (S.ski) sp(S.ski); }   // (see-through and two-sided, so they can fade: three drew each of them twice, ~14k a frame)
    prog(80, 'Polishing the hoops…');
    // ---- the HUD extras: the turbo meter, rain on the lens
    if (!document.getElementById('jsCss')) { const st = document.createElement('style'); st.id = 'jsCss'; st.textContent = `
      #jsTurbo { position: fixed; right: calc(12px + var(--safe-r, 0px)); bottom: calc(70px + var(--safe-b, 0px)); z-index: 2; width: 26px; height: 120px; border-radius: 14px; background: rgba(29,22,64,.45); border: 3px solid #fff; overflow: hidden; pointer-events: none; transition: opacity .3s; }
      #jsTurbo i { position: absolute; left: 0; right: 0; bottom: 0; height: 0; background: #5cc8ff; transition: height .25s; }   /* (one colour: the first fill's gradient cost a ~90 ms frame, a raster pipeline built on the first landing) */
      #jsTurbo b { position: absolute; left: 50%; bottom: -24px; transform: translateX(-50%); font: 400 12px/1 'Lilita One', sans-serif; color: #fff; text-shadow: 0 2px 0 #1b0f4a; letter-spacing: .5px; }
      #jsTurbo.full { box-shadow: 0 0 18px #9ff3ff; } #jsTurbo.hidden { opacity: 0; }
      #fxText .ptext { will-change: transform; }   /* (a pop gets its own layer, as the banner does in comic.css 7: its shadows are not redrawn on every frame of its animation) */
      #jsLens { position: fixed; inset: 0; z-index: 1; pointer-events: none; }
      #jsLens i { position: absolute; border-radius: 50%; background: radial-gradient(circle at 35% 30%, rgba(255,255,255,.7), rgba(200,235,255,.25) 45%, rgba(255,255,255,0) 70%); transition: opacity .9s ease-in; }
      body.cine #jsTurbo { opacity: 0; }
      .jsTag { position: fixed; left: 0; top: 0; z-index: 1; transform: translate(-50%, -100%); padding: 4px 9px 5px; border-radius: 10px; background: rgba(240,57,155,.9); border: 2px solid #fff; color: #fff; font: 400 13px/1 'Lilita One', sans-serif; letter-spacing: .4px; text-shadow: 0 1px 0 #7a3a00; white-space: nowrap; pointer-events: none; display: none; }`; document.head.appendChild(st); }
    S.meterEl = document.createElement('div'); S.meterEl.id = 'jsTurbo'; S.meterEl.className = 'hidden'; S.meterEl.innerHTML = '<i></i><b>TURBO</b>'; document.body.appendChild(S.meterEl);
    S.lensEl = document.createElement('div'); S.lensEl.id = 'jsLens'; document.body.appendChild(S.lensEl);
    if (!document.getElementById('aqCss')) { const st = document.createElement('style'); st.id = 'aqCss'; st.textContent = 'body #combo { top: calc(130px + var(--safe-t, 0px)); } body.aqFin #banner { top: max(30%, 235px); } @media (orientation: landscape) and (max-height: 560px) { body.aqOn #banner { top: 27%; font-size: 48px; } body.aqOn.ta-open #banner { top: 53%; font-size: 40px; } }' + ENDCSS;   /* (GO! clear of the answer cards) */ document.body.classList.add('aqOn'); document.head.appendChild(st); }
    // ---- steering: drag left/right anywhere (the drag carries on from where the last one aimed), or the arrow keys / A D; swipe up (↑ W space) for a trick
    const I = S.input, onBtn = (e) => e.target && e.target.closest && e.target.closest('button,.blabel,#card,a,input');
    addEventListener('pointerdown', (e) => { if (onBtn(e)) return; I.on = true; I.px = e.clientX; I.py = e.clientY; I.t0 = performance.now(); I.x0 = I.tx != null ? I.tx : S.x; I.tx = I.x0; I.pick = null; I.swiped = false; I.tc = false; });
    const mv = (e) => { const kx = (LANE * 2) / Math.max(260, innerWidth * 0.75); I.tx = I.x0 + (e.clientX - I.px) * kx;
      if (Math.abs(I.tx) > LANE) { I.x0 -= I.tx - Math.sign(I.tx) * LANE; I.tx = Math.sign(I.tx) * LANE; }
      if (!I.swiped && I.py - e.clientY > Math.max(45, innerHeight * 0.06) && Math.abs(e.clientX - I.px) < (I.py - e.clientY) * 1.2) { I.swiped = true; S.trickReq = performance.now(); I.py = e.clientY; } };
    addEventListener('pointermove', (e) => { if (I.on && !I.tc) mv(e); });
    addEventListener('pointerup', () => { I.on = false; I.tc = false; }); addEventListener('pointercancel', (e) => { if (e.pointerType === 'touch' && I.on) I.tc = true; else I.on = false; });   // (a phone that still takes the finger for a pan: the drag goes on from touchmove until touchend)
    const steerT = () => S.phase === 'race' || S.phase === 'start';
    addEventListener('touchmove', (e) => { if (!steerT() || onBtn(e)) return; if (e.cancelable) e.preventDefault(); const t = e.touches[0]; if (I.on && I.tc && t) mv(t); }, { passive: false });
    const tEnd = (e) => { if (I.tc && !(e.touches && e.touches.length)) { I.on = false; I.tc = false; } }; addEventListener('touchend', tEnd); addEventListener('touchcancel', tEnd);
    addEventListener('pointerdown', sndWake); addEventListener('keydown', sndWake);   // (the sounds wake with the first tap or key)
    const keys = {}; addEventListener('keydown', (e) => { keys[e.key] = 1; if (['ArrowUp', 'w', 'W', ' '].includes(e.key)) S.trickReq = performance.now(); }); addEventListener('keyup', (e) => { keys[e.key] = 0; }); I.keys = keys;
    await this.podKit(E); sndInit(); if (AC && AC.state === 'running') AC.suspend().catch(() => {}); E.drawDist = 400; S.warmN = 3;   /* (BUG 225: the sound context opens here, behind the loading screen (49 ms on this PC); held suspended: the first tap or PLAY resumes it, as before) */   // (see warm(): the third frame draws the hidden pieces once)
    this.reset(E);
  },
  // ---------- the three lanes on the water before every ramp: soft stripes in the lanes' colours that follow the river from 40 m before the ramp and open out
  // to its three tracks, each with its shape three times (white with a dark rim, as on the ramps). One mesh a lane and jump; the lane he is in shines.
  lanes(E) {
    const { THREE } = E, RIM = ['#8D1A68', '#A35400', '#0F2F9E'], LEN = 40, N = 24, Y = 0.07, mk = (o) => new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true, ...o });
    S.laneM = LANEC.map((c) => mk({ color: c, vertexColors: true })); const whiteM = mk({ color: 0xffffff }), rimM = RIM.map((c) => mk({ color: c }));
    S.laneMeshes = []; const add = (g, m, ro) => { g.computeBoundingSphere(); const o = new THREE.Mesh(g, m); o.renderOrder = ro; o.userData.noCast = true; o.castShadow = false; E.scene.add(o); S.laneMeshes.push(o); };
    for (let j = 0; j < 4; j++) { const u1 = LIFT(j) - RUN[j] - 0.2, u0 = u1 - LEN, hw = (u) => 0.36 * laneGap(u);
      for (let k = 0; k < 3; k++) { const pos = [], col = [], idx = [];
        for (let i = 0; i <= N; i++) { const f = i / N, u = u0 + f * LEN, x = (k - 1) * laneGap(u), w = hw(u) * (0.75 + 0.25 * Math.min(1, f * 3)), a = Math.min(1, f * 4);
          const mid = k === 1 ? 0.92 : 0.58;   /* (half-clear gold over blue water is grey) */
          for (const [e, al] of [[-1, 0.95], [-0.8, mid], [0.8, mid], [1, 0.95]]) { const p = route(u, -(x + e * w)); pos.push(p[0], Y, p[1]); col.push(1, 1, 1, al * a); } }
        for (let i = 0; i < N; i++) for (let e = 0; e < 3; e++) { const a = i * 4 + e, b = a + 4; idx.push(a, a + 1, b, b, a + 1, b + 1); }
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4)); g.setIndex(idx); add(g, S.laneM[k], -3);
        const put = (scale, m, ro) => { const parts = [7, 18, 29].map((d) => { const u = u1 - d, sg = new THREE.ShapeGeometry(laneShape(THREE, k, hw(u) * 0.52 * scale), 8), P = sg.attributes.position;
          for (let i = 0; i < P.count; i++) { const q = route(u + P.getY(i) * 1.9, -((k - 1) * laneGap(u) + P.getX(i))); P.setXYZ(i, q[0], Y, q[1]); } sg.deleteAttribute('normal'); sg.deleteAttribute('uv'); return sg; }); add(mergeGeometries(parts), m, ro); };   /* (1.9 times as long as wide: from the water they look as tall as wide) */
        put(1.28, rimM[k], -2); put(1, whiteM, -1); } }
  },
  // ---------- the scenery: Michal's map (his islands, river, waterfalls, wreck, pontoon; his racers, hoops, question boards and printed start
  // banner are left out: ours are drawn here) and B1's finish arch over his start stripe. The river: his water with a slow glitter.
  scenery(E, mapM, archM) {
    const { THREE } = E, fr = {}; S.scen = []; S.insts = []; S.T = THREE;   // (S.T: tests)
    if (mapM) {
      const DROP = /^(Ember|Violet|Jump[ _]\d|Question[ _]board|Start[ _]and[ _]finish)/, kill = []; mapM.traverse((o) => { if (o !== mapM && DROP.test(o.name)) kill.push(o); }); for (const o of kill) o.removeFromParent();
      mapM.traverse((o) => { if (!o.isMesh) return; o.userData.noCast = true; o.castShadow = false; o.receiveShadow = true;
        if (/Lagoon[ _]water/.test(o.name) || /Lagoon[ _]water/.test((o.parent && o.parent.name) || '')) { const m = o.material.clone(); m.roughness = 0.2; m.metalness = 0; m.envMapIntensity = 1.1; const U = S.waterU;
          m.onBeforeCompile = (sh) => { sh.uniforms.uT = U.uT; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
            sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
              uniform float uT; varying vec3 vWP; float hs1(vec2 i) { return fract(sin(dot(i, vec2(12.9898, 78.233))) * 43758.5453); }
              float vnz(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hs1(i), hs1(i + vec2(1.0, 0.0)), f.x), mix(hs1(i + vec2(0.0, 1.0)), hs1(i + vec2(1.0, 1.0)), f.x), f.y); }`)
              .replace('#include <color_fragment>', `#include <color_fragment>
              float g1 = vnz(vWP.xz * 0.45 + vec2(uT * 0.32, uT * 0.18)), g2 = vnz(mat2(0.8, -0.6, 0.6, 0.8) * vWP.xz * 0.9 - uT * 0.22);
              diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.0), smoothstep(0.62, 0.9, g1 * 0.55 + g2 * 0.45) * 0.28);`); };
          o.material = m; } });
      mapM.updateMatrixWorld(true); S.map = mapM;
      // big pieces cut into 32 m tiles (by each triangle's middle), so the camera inside the ring of islands draws only the tiles in front of it
      const big = []; mapM.traverse((o) => { if (o.isMesh && (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3 > 2500) big.push(o); });
      for (const o of big) { const g0 = o.geometry, gi = g0.index ? g0.toNonIndexed() : g0, P = gi.attributes.position, n = P.count / 3, cells = new Map(), T = 32, m = o.matrixWorld, v = new THREE.Vector3();
        for (let t = 0; t < n; t++) { let cx = 0, cz = 0; for (let j = 0; j < 3; j++) { v.fromBufferAttribute(P, t * 3 + j).applyMatrix4(m); cx += v.x; cz += v.z; } const key = Math.floor(cx / 3 / T) + ',' + Math.floor(cz / 3 / T); let c = cells.get(key); if (!c) cells.set(key, (c = [])); c.push(t); }
        if (cells.size < 2) continue; const par = o.parent;
        for (const [key, tris] of cells) { const g = new THREE.BufferGeometry(); for (const [nm, at] of Object.entries(gi.attributes)) { const w = at.itemSize, src = at.array, out = new src.constructor(tris.length * 3 * w); tris.forEach((t, i) => out.set(src.subarray(t * 3 * w, t * 3 * w + 3 * w), i * 3 * w)); g.setAttribute(nm, new THREE.BufferAttribute(out, w, at.normalized)); }
          g.computeBoundingSphere(); const p = new THREE.Mesh(g, o.material); p.name = o.name + '_' + key; p.position.copy(o.position); p.quaternion.copy(o.quaternion); p.scale.copy(o.scale); p.userData.noCast = true; p.receiveShadow = true; par.add(p); }
        par.remove(o); g0.dispose(); }
      // (the fox statue: a see-through copy of its material for the fade; worn while loading, so its shader is ready before the race)
      S.foxM = []; mapM.traverse((o) => { if (o.isMesh && (/^Fox[ _]waterfall/.test(o.name) || (o.parent && /^Fox[ _]waterfall/.test(o.parent.name)))) { const m0 = o.material, m1 = m0.clone(); m1.transparent = true; o.material = m1; S.foxM.push({ o, m0, m1 }); } });
      E.scene.add(mapM);
      // (small things far away, a few pixels each: ~3-5k triangles in the busiest view. Drawn only up to 85 m on Low, 150 m on High)
      mapM.updateMatrixWorld(true); S.small = []; mapM.traverse((o) => { if (!o.isMesh || !/^(Golden|Pearl|Landing|Coral_garden|Pontoon|Shipwreck|Breakwater)/.test(/^(mesh|Mesh|Object)/.test(o.name) || !o.name ? (o.parent && o.parent.name) || '' : o.name)) return; if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); const b = o.geometry.boundingSphere.clone().applyMatrix4(o.matrixWorld); S.small.push({ o, c: b.center, r: b.radius }); });
    }
    // the start and finish: B1's arch across the river, its posts on the banks
    { const g = new THREE.Group(); if (archM) { const a = archM.clone(true); a.scale.set(0.78, 0.95, 0.95); g.add(a); } else { const a = new THREE.Mesh(new THREE.TorusGeometry(6.6, 0.6, 8, 28, Math.PI), new THREE.MeshStandardMaterial({ color: 0xff4d6d, roughness: 0.45 })); a.scale.y = 0.75; g.add(a); }
      S.path.frame(ARCH, fr); g.position.set(fr.x, 0, fr.z); g.rotation.y = fr.yaw; g.traverse((q) => { q.userData.noCast = true; }); E.scene.add(g); S.ends = [g]; S.arch = g; }
  },
  reset(E) {
    if (S.pod) { S.pod.dispose(); S.pod = null; } S.finOrder = null;
    Object.assign(S, { lap: 1, lapLate: null, slal: 0, s: 0, x: S.x0 || 0, vx: 0, v: 0, vy: 0, air: false, airT: 0, pts: 0, right: 0, phase: 'menu', turboT: 0, splashT: 0, roll: 0, pitch: 0, yawOff: 0, place: 1, streak: 0, jumps: 0, tricks: 0, skims: 0, sec: -1, secLate: null, meter: 0, trick: null, trickReq: 0, slowT: 0, rockT: 0, ramp: null, boltT: 0, nextBolt: 6, lane: 1, lock: null, hoopFx: null, sq: 0, sqv: 0, qlog: [], signG: null });
    document.body.classList.remove('aqFin'); S.input.tx = S.input.pick = null; S.turn = mkTurn(); S.y = null; S.cA = null; for (const s of S.signs || []) s.m.visible = false; for (const r of S.rings || []) { r.t = 9; r.m.visible = false; } if (S.FA) S.FA.reset(); if (S.wake) S.wake.reset();
    for (const g of S.gates) g.done = false;
    for (const o of S.items) { o.done = false; o.hit = false; o.dk = null; o.hk = null; if (o.t === 'barrel') { o.g.visible = true; o.foam.visible = false; o.foamT = 0; } }
    S.riders.forEach((r, i) => { r.s = r.friend ? 0 : [4, 4, -4.5][i]; r.x = r.x0; r.n = 0; r.fin = false; if (r.tag) r.tag.style.display = 'none'; r.v = 0; r.y = null; r.vy = 0; r.air = false; r.slowT = 0; r.wake && r.wake.reset(); r.launched = false; r.doneT = 0; r.wasAir = false; r.cn = 0; r.vxs = r.vx = 0; r.turn = mkTurn(); if (r.clip) r.clip.play('idle_float', 0); });
    if (S.meterEl) { S.meterEl.querySelector('i').style.height = '0%'; S.meterEl.className = 'hidden'; }
    E.snapCam && E.snapCam();
  },
  menu() { S.phase = 'menu'; },
  async run(E) {
    this.reset(E); S.phase = 'start'; S.startT = E.T; const FA = S.FA; sndWake();
    E.banner('3', '', 700); await E.wait(0.8); E.banner('2', '', 700); await E.wait(0.8); E.banner('1', '', 700); await E.wait(0.8);
    S.base = { sun: E.sun.intensity, hemi: E.hemi.intensity, rim: E.rim.intensity, fog: E.fogColor != null ? E.fogColor : E.scene.fog.color.getHex() };   // (the cave and the storm dim these)
    E.banner('GO!', innerWidth > innerHeight ? '' : 'AQUA ISLANDS', innerWidth > innerHeight ? 700 : 900); S.goT = E.T; S.phase = 'race'; S.clipEv = 'launch'; S.v = 9; S.meterEl.className = '';
    if (FROM || FROM_LAP > 1) { const i0 = Math.min(NG - 1, (FROM_LAP - 1) * 4 + Math.max(0, FROM - 1)), s0 = i0 ? S.gates[i0 - 1].land : 0;   /* (tests: ?from=1..4 starts where he has just landed before that jump, ?lap= in that lap) */ S.s = s0; for (const r of S.riders) r.s += s0; for (const g of S.gates) if (g.i < i0) g.done = true; S.y = null; S.lap = lapOf(s0); if (s0) S.v = V_CRUISE; }
    for (let i = S.gates.findIndex((g) => !g.done); i >= 0 && i < NG; i++) {
      const G = S.gates[i], back = i ? S.gates[i - 1].land : 0;
      await E.until(() => S.s >= back && !S.air && FA.ready());   // (as soon as he is back on the water: never in the air, never over the last answer)
      let r = null; const t0 = E.T, sA = S.s;
      FA.ask({ how: 'steer', tag: `JUMP ${i + 1} / ${NG}`, left: () => (G.lift - S.s) / Math.max(1, G.lift - sA) }).then((x) => { r = x; }); this.signUp(G);
      await E.until(() => S.s >= G.lift || (r && !FA.open));
      if (!r) { S.lock = S.lane; FA.lane(S.lane, S.lane); FA.tuck(); S.qlog.push({ i, j: G.j, read: +(E.T - t0).toFixed(2), from: +(G.lift - sA).toFixed(1), v: +S.v.toFixed(1), lane: S.lane, bot: FA.botPick() }); }   // (the lift-off: the cards make room for the hoops; the lane he left the ramp in is his answer. qlog: tests)
      await E.until(() => S.s >= G.s || (r && !FA.open));
      if (!r) FA.pass(S.lock == null ? this.gateAt(S.x) : S.lock);
      await E.until(() => r); const took = S.lock == null ? this.gateAt(S.x) : S.lock; G.done = true; S.lock = null; S.input.pick = null; S.hoopFx = { set: G.set, k: took, ok: !!r.ok, t: E.T };   // (the hoop he flew through flashes green or red)
      if (r.q && !r.cancelled) this.signMark(r.q, took);
      const at = S.ski.position.clone().setY(S.ski.position.y + 1.5);
      if (r.ok) { if (S.face) S.face.smile(1.4); S.streak++; const add = 100 + 50 * Math.max(0, E.combo - 1); S.pts += add; S.right++; S.turboT = Math.max(S.turboT, 2 + (S.streak % 3 === 0 ? 1 : 0)); snd('turbo'); E.juice(r, this.popAt(E), `+${add}`); E.shake(0.25);
        if (S.streak % 3 === 0) E.pop('SUPER TURBO!', this.popAt(E), 'perfect'); S.tfx.reward(at, S.streak % 3 === 0 ? 1.7 : 1.3); }
      else if (!r.cancelled) { S.streak = 0; S.splashT = 1; S.clipEv = 'splash'; E.pop('SPLASH!', this.popAt(E), 'bad'); S.tfx.splash(at, 1.5); E.sfx.thud && E.sfx.thud(); }
    }
    await E.until(() => S.s >= L);
    S.phase = 'done'; S.doneT = E.T; const place = S.place; if (S.meterEl) S.meterEl.className = 'hidden';   // (BUG 104: the turbo meter goes with the race)
    S.finOrder = [{ me: true, s: S.s }, ...S.riders.filter((r) => !r.friend || (E.MP.alive && E.mpFriend && E.mpFriend.s != null)).map((r) => ({ r, s: r.s }))].sort((a, b) => b.s - a.s);   // (the order as they crossed: the podium's)
    document.body.classList.add('aqFin');   // (upright: the banner above his head, not over his face)
    E.banner('FINISH!', `${PLACE[place]} place${place === 1 ? '!' : ''}`, 1800); E.sfx.cheer && E.sfx.cheer();
    S.pts += [0, 300, 200, 100, 50][place];
    await E.wait(3);
    // a party game: wait (a little) for the friend to finish too, so both see the results together; never if they left
    const fr = S.riders.find((r) => r.friend);
    if (fr && E.MP.alive && E.mpFriend && !E.mpFriend.fin) { E.banner(`WAITING FOR ${fr.name}…`, 'they are still riding', 2600); const t0 = E.T; await E.until(() => !E.MP.alive || (E.mpFriend && E.mpFriend.fin) || E.T - t0 > 20); }
    const endKick = new MutationObserver(() => { const k = document.getElementById('endKick'); if (k && k.textContent !== 'AQUA ISLANDS') k.textContent = 'AQUA ISLANDS'; }), kEl = document.getElementById('endKick');
    if (kEl) { kEl.textContent = 'AQUA ISLANDS'; endKick.observe(kEl, { childList: true, characterData: true, subtree: true }); }
    E.medalFor = () => [0, 3, 2, 1, 0][place] || 0;   // (a race: the medal goes by place, 1st gold .. 3rd bronze; the card still says how many were right)
    await E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${PLACE[place]} place · ${S.tricks} trick${S.tricks === 1 ? '' : 's'} · ${S.jumps} jump${S.jumps === 1 ? '' : 's'}` });
    if (kEl) kEl.textContent = 'AQUA ISLANDS'; endKick.disconnect(); if (S.meterEl) S.meterEl.className = 'hidden';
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
    const fr = S.path.frame(Math.min(Math.max(S.s + 10, L + 34), L + 50), {}); root.position.set(fr.x, 0, fr.z); root.rotation.y = fr.yaw; root.visible = conf.mesh.visible = spray.points.visible = true; root.updateMatrixWorld(true);
    const W = (x, y, z) => root.localToWorld(new THREE.Vector3(x, y, z)), DW = 7.4, DD = 5.6, TOP = 0.35;
    const rows = (S.finOrder || [{ me: true }]).map((o) => (o.me ? { me: true, name: 'YOU', line: `${S.pts} pts` } : { r: o.r, name: o.r.name, line: o.r.friend && E.mpFriend && E.mpFriend.pts != null ? `${E.mpFriend.pts} pts` : '' }));
    const tags = new K.Tags(), C = [];
    rows.forEach((R, i) => {
      const at = i < 3 ? steps.tops[i].clone().add(steps.group.position) : new THREE.Vector3(2.0, TOP, 2.2), role = i === 0 ? 'cheer' : i === 1 ? 'clap' : 'wave';
      let g, fox = null, back = null;
      if (R.me && S.podA) { fox = S.podA; g = fox.g; g.visible = true; if (S.fox && S.fox.body) S.fox.body.visible = false; }   // (B1's Foxino steps off his jet ski onto the block)
      else if (R.r && R.r.podA) { fox = R.r.podA; g = fox.g; g.visible = true; }   // (B4's rider steps onto the block)
      else if (R.me && S.a) { fox = S.a; g = fox.g; back = { parent: g.parent, p: g.position.clone(), r: g.rotation.clone(), s: g.scale.clone() }; g.rotation.set(0, 0, 0); g.scale.setScalar(1); }
      else { g = new THREE.Group(); const f = farRider(THREE, R.r && !R.r.friend ? R.r.name : 'FRIEND'); f.position.y = -0.17; g.add(f); }   // (his file did not load: the small figure)
      root.add(g); g.position.copy(at); g.rotation.y = i === 1 ? 0.3 : i === 2 ? -0.3 : 0;
      const head = fox && fox.fox && fox.fox.bones && fox.fox.bones.Head, up = i === 0 ? 0.42 : i === 3 ? -0.28 : 0;
      tags.add({ place: i + 1, name: R.name, line: R.line, me: !!R.me, scale: i === 0 ? 1.12 : i < 3 ? 1 : 0.82, at: head ? (v) => { head.getWorldPosition(v); v.y += 0.62 + up; return v; } : (v) => { g.getWorldPosition(v); v.y += 1.2 + up; return v; } });
      C.push({ g, fox, back, role, ph: i * 1.3, y0: at.y });
    });
    const moor = W(-DW / 2 - 1.15, 0, 0.5); S.wake.reset && S.wake.reset();   // (his jet ski, tied up alongside the pontoon)
    const aspect = innerWidth / innerHeight, fov1 = aspect < 1 ? 54 : 44, d = aspect < 1 ? K.fitDistance((S.finOrder || []).length > 3 ? 5.2 : 4.4, 3.6, fov1, aspect) : K.fitDistance(7.8, 4.6, fov1, aspect) * 1.14;
    const cam = E.camera, end = W(0, TOP + 1.25 + d * 0.09, 0.6 + d), look1 = W(0, TOP + (aspect < 1 ? 1.6 : 1.45), 0.1), look0 = look1.clone();   // (the camera turns to the podium at once: he has just stepped off the water onto it)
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
  // the next jump's signs: the three words over its three hoops
  signUp(G) { const q = S.FA.q; S.signG = G; if (!q) return; S.signs.forEach((s, k) => { const w = q.words[k]; s.w = w ? w.text : ''; if (w) { makeSign(w.text, k, { canvas: s.cv }); s.tx.needsUpdate = true; } const h = G.set[k]; const ld = innerWidth > innerHeight, ry = h.rotation.y + Math.PI; s.m.position.copy(h.position); s.m.rotation.y = ry; s.m.scale.setScalar(ld ? 0.8 : 1);
    if (ld) { s.m.position.y += HR + 0.35; s.m.position.x += Math.sin(ry) * 0.5; s.m.position.z += Math.cos(ry) * 0.5; } else s.m.position.y += HR + 1.5; }); },   // (on its side the screen is low: the signs hang on the rings, clear of the question)
  // after the hoop: a tick on the right word's sign, a cross on his if it was wrong
  signMark(q, took) { S.signs.forEach((s, k) => { const st = k === q.correct ? 'ok' : k === took ? 'no' : null; if (st && s.w) { makeSign(s.w, k, { canvas: s.cv, state: st }); s.tx.needsUpdate = true; } }); },
  // which clip he plays: the state of the ride, in order of what matters most (a trick, a fall into foam, the jump, the speed); the turn is mixed in by R.update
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
      else { want = S.turboT > 0 ? (R.acts.turbo ? 'turbo' : 'ride_fast') : 'ride';
        if (race && want === 'ride' && !S.FA.open && Math.abs(S.turn.b) < 0.15 && (S.lookT = (S.lookT || 0) - rdt) <= 0 && S.riders.some((r) => r.g.visible && r.s < S.s - 1 && r.s > S.s - 6)) { want = 'look_back'; S.lookT = 8; } }
      if (R.acts[want] && want !== R.cur) R.play(want, want === 'air' || want === 'look_back' ? 0.15 : 0.22); else if (want !== 'ride' && R.acts.ride && !R.acts[R.cur]) R.play('ride', 0.2);
    }
    R.update(rdt, S.turn.b); if (S.toy && S.toy.glow) S.toy.glow.visible = S.turboT > 0 && race;   // (the turbo lights the nozzle)
  },
  // a rider's clip: the same names as Foxino's; computer riders sometimes trick off a ramp, the friend's tricks come from their phone
  rivalClips(E, r, F, rdt, race) {
    const R = r.clip, trk = (id, air) => { const nm = TRICK_CLIP[id]; if (!R.acts[nm]) return false; R.play(nm, 0.15, R.dur(nm) / Math.max(0.35, air)); return true; };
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
      else want = (F ? F.tu : r.v > V_CRUISE * 1.12) ? (R.acts.turbo ? 'turbo' : 'ride_fast') : 'ride';
      if (want !== R.cur && R.acts[want]) R.play(want, want === 'air' ? 0.15 : 0.22); }
    R.update(rdt, r.turn.b);
  },
  // where a pop goes: over him, and one above the other while the last ones are still up (never stacked on top of each other)
  popAt(E) { const now = E.T; S.pops = (S.pops || []).filter((x) => now - x < 1); S.pops.push(now); const n = S.pops.length - 1, V = E.THREE.Vector3, W = innerWidth, H = innerHeight, safe = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--safe-t')) || 0;
    const top = new V().copy(S.ski.position).setY(S.ski.position.y + 1.9).project(E.camera), ty = (-top.y * 0.5 + 0.5) * H, lo = Math.max(W > H ? 170 : 330, S.FA.bottom() + 84) + (S.FA.open ? 0 : safe);   // (a pop floats up ~80 px from where it starts: it stays under the answer cards)
    let y = lo + n * 62, x = W / 2; if (W > H && y > ty - 34) { y = Math.max(lo, Math.min(ty - 34, H * 0.62)); x = W * [0.28, 0.72, 0.5][n % 3]; }
    return new V(x / W * 2 - 1, 1 - y / H * 2, 0.5).unproject(E.camera); },
  gateAt(x) { let b = -1; GX.forEach((gx, k) => { if (Math.abs(x - gx) < GCLR + 0.4) b = k; }); return b; },
  update(E, dt, rdt) {
    if (!S.ski || !S.path) return; const { THREE } = E, P = S.path, I = S.input, t = E.T, FA = S.FA, race = S.phase === 'race';
    { const ta = race || S.phase === 'start' ? 'none' : ''; if (S.ta !== ta) { S.ta = ta; document.documentElement.style.touchAction = document.body.style.touchAction = ta; const gl = document.getElementById('gl'); if (gl) gl.style.touchAction = ta; } }   // (snow.css says manipulation: a phone took a sideways finger drag as a pan and cancelled the steering after ~12 px)
    // the sea: swell, colours and light change section by section; the same amp lifts the water and everything on it
    const sec = secOf(S.s), SC = SECTIONS[S.phase === 'menu' || S.phase === 'start' ? 0 : sec], k1 = 1 - Math.exp(-0.6 * rdt);
    S.amp += (SC.amp - S.amp) * k1; S.waterU.uT.value = t; S.waterU.uAmp.value = S.amp;
    this.light(E, rdt, sec);
    if (race) { const lp = lapOf(S.s); if (lp !== S.lap) { S.lap = lp; this.lapCall(E); } }
    if (race) S.sec = sec;   // (no island banners: the questions come back to back, a banner would cover the words)
    if (race || S.phase === 'done') {
      S.dblT = Math.max(0, (S.dblT || 0) - dt); S.cutT = Math.max(0, (S.cutT || 0) - dt); S.turboT = Math.max(0, S.turboT - dt); S.splashT = Math.max(0, S.splashT - dt); S.slowT = Math.max(0, S.slowT - dt); S.rockT = Math.max(0, S.rockT - dt);
      const cruise = S.phase === 'done' ? (E.T - (S.doneT || 0) > 4 ? 3 : 9) : S.turboT > 0 ? V_TURBO : V_CRUISE - (S.slowT > 0 ? 4 : 0);
      S.v += (cruise - S.v) * (1 - Math.exp(-(S.turboT > 0 ? 2.5 : 0.9) * dt));
      const G = S.gates.find((g) => !g.done && g.s - S.s > -2);
      if (FA.open && G && G.lift > S.s && FA.openFor() < READ - 0.3) { const need = Math.max(V_CRUISE * 0.7, (G.lift - S.s) / (READ - FA.openFor())); if (need < V_CRUISE * 0.96 && S.v > need) S.v = need + (S.v - need) * Math.exp(-3 * dt); }   // (his reading time: a turbo runs as long as the rest of the water still gives him READ seconds, then he eases off a little)
      S.s += S.v * dt;
      // where he wants to be: the finger / keys, or (tests) the bot's gate
      let tx = S.x; const K = I.keys || {}, kx = (K.ArrowRight || K.d || K.D ? 1 : 0) - (K.ArrowLeft || K.a || K.A ? 1 : 0);
      if (kx) { tx = S.x + kx * 2.4; I.tx = I.pick = null; } else if (I.pick != null) tx = GX[I.pick]; else if (I.tx != null) tx = I.tx;   // (a finger's aim stays when it lets go; a tapped card is an aim too)
      if (BOT && race) tx = this.botLine(G);
      // the ramp draws him into the lane nearest where he is heading, more and more over its last 14 m; from the lip on that lane is his (the hoop hangs right in it)
      const gp = laneGap(uOf(S.s)), dl = G ? G.lift - S.s : 99;
      if (S.lock != null) tx = GX[S.lock]; else if (dl < 14) { const b = cl(Math.round(tx / gp), -1, 1); tx += (b * GX[2] - tx) * (1 - sstep(0, 14, dl)); }
      { const xn = S.x / gp + 1; if (Math.abs(xn - S.lane) > 0.62) S.lane = cl(Math.round(xn), 0, 2); if (dl < 3) S.lane = cl(Math.round(tx / gp), -1, 1) + 1; if (FA.open && S.lock == null) FA.lane(S.lane, dl < 3 ? S.lane : cl(xn, 0, 2)); }   // (the lane he is in: his card stands up. The same 0.62 as the cards use, so the lit card is always the lane that counts)
      const wall = wallAt(S.s + 10), wb = wallAt(S.s); tx = cl(tx, -wall, wall);
      const w = 5.2, sub = Math.max(1, Math.ceil(dt / 0.012)), h = dt / sub;
      for (let j = 0; j < sub; j++) { S.vx += (w * w * (tx - S.x) - 2 * w * S.vx) * h; S.vx = cl(S.vx, -16, 16); S.x += S.vx * h; }
      if (Math.abs(S.x) > wb + 0.3) { S.x = Math.sign(S.x) * (wb + 0.3); S.vx *= -0.3; }   // (the banks: a soft bounce, never a stop)
      { const u = uOf(S.s); for (let i = 0; i < 4; i++) { const l = (u - LAND(i) - 0.4) / 7.6; if (l <= 0 || l >= 1) continue; const r = 1.7 * Math.sqrt(Math.sin(Math.PI * l));   // (Michal's sandbars between the landing lanes: a glancing bounce off them, speed kept)
        for (const e of [-3.075, 3.075]) if (Math.abs(S.x - e) < r) { const sd = Math.sign(S.x - e || S.vx || 1); S.x = e + r * sd; if (S.vx * sd < 0) S.vx *= -0.25; } } }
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
    else if (S.phase !== 'done') E.hud('', 'AQUA ISLANDS');
    FA.update(rdt); if (race && S.turboT > 0) S.tfx.speed(_v.copy(S.ski.position).setY(S.ski.position.y + 0.6), _c3.set(Math.sin(S.ski.rotation.y), 0, Math.cos(S.ski.rotation.y)), rdt); S.tfx.update(rdt);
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
    for (const m of [...S.signs.map((s) => s.m), ...S.rings.map((r) => r.m), ...S.laneMeshes, ...(S.toy && S.toy.glow ? [S.toy.glow] : []), ...S.riders.flatMap((r) => [r.lo, ...(r.toy ? [...r.toy.lod[1], ...r.toy.lod[2], ...(r.toy.glow ? [r.toy.glow] : [])] : [])])]) { const v = m.visible, c = m.frustumCulled; m.visible = true; m.frustumCulled = false; undo.push(() => { m.visible = v; m.frustumCulled = c; }); }   /* (the signs' pictures, the splash rings, the lanes on the water, the jet skis' other levels and the turbo's glow) */
    if (S.meterEl && S.meterEl.className === 'hidden') { S.meterEl.className = ''; undo.push(() => { if (S.phase !== 'race') S.meterEl.className = 'hidden'; }); }   /* (BUG 225: the turbo meter is first drawn at GO: 90-100 ms of raster on this PC) */
    try { const fxT = document.getElementById('fxText'), bn = document.getElementById('banner'), n0 = fxT ? fxT.children.length : 0; for (const el of [fxT, bn]) if (el) el.style.filter = 'opacity(.02)';   /* (21 Dec, lead: these warm-up words are drawn, but too faint to see: on a slow phone the menu showed them for 2-3 s) */
      setTimeout(() => { while (fxT && fxT.children.length > n0) fxT.lastElementChild.remove(); for (const el of [fxT, bn]) if (el) el.style.filter = ''; }, 1400);
      E.banner('GO!', 'AQUA ISLANDS', 250); const c = S.ski.position.clone().setY(S.ski.position.y + 1.5); const AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ!', NUM = '+0123456789'; for (const k of ['perfect', 'good', 'bad']) E.pop(AZ, c, k, NUM); E.pop((S.riders[1] && S.riders[1].name || 'Abc') + ': abcdefghijklmnopqrstuvwxyz', c, 'good');   /* (and a rider's trick pop: lower case and the colon) */   /* (every letter and digit in each pop style: a first BACKFLIP! or DOUBLE JUMP! then has its glyphs ready) */ S.FA.warmFx && S.FA.warmFx(); this.lens(8); } catch (e) {}   /* (and the drops on the lens after a big jump) */   /* (BUG 225: the first pop of each kind and the first answer burst, drawn once behind the loading screen) */
    const pk = S.pk; if (pk && !pk.root.visible) { const p = pk.root.position.clone(); pk.root.position.copy(at); pk.root.visible = pk.conf.mesh.visible = pk.spray.points.visible = true; pk.root.updateMatrixWorld(true);
      undo.push(() => { pk.root.position.copy(p); pk.root.updateMatrixWorld(true); pk.hide(); }); }   /* (BUG 222: the podium's own shaders and textures too) */
  },
  // the test bot: the gate fastask wants (right, or wrong for ?bot=wrong), otherwise the fast-line buoys, the ramps and round the barrels
  botLine(G) {
    const FA = S.FA, k = FA.botPick(); if (S.lock != null) return GX[S.lock]; if (k >= 0 && FA.openFor() > BOTWAIT) return GX[k];
    return FA.open ? S.x : 1.5 * Math.sin(S.s * 0.03);
  },
  lapCall(E) { const last = S.lap === LAPS; E.pop(last ? 'FINAL LAP!' : `LAP ${S.lap}!`, this.popAt(E), last ? 'perfect' : 'good'); if (last) E.sfx.star && E.sfx.star(3); snd('turbo', 0.5); },   // (a question is up nearly all the time now: a small word under the cards, never a banner over them)
  // the light: the cave is dark (Foxino, the gates and the words stay bright), the storm grey with lightning far away
  light() {},
  // the craft on the wave: it floats at the surface's height and leans with its slope; off a crest that drops faster than gravity, or off a ramp's lip, it flies
  place(E, rdt, t) {
    if (S.pod) return;   // (on the podium his jet ski is moored alongside it)
    const P = S.path, fr = P.frame(S.s, {}), p = S.ski.position, A = S.amp;
    const wx = fr.x + fr.rx * S.x, wz = fr.z + fr.rz * S.x;
    const u = uOf(S.s), J = jumpAt(u), hs = hLine(u), air = J >= 0 && u >= LIFT(J) && S.phase !== 'menu', slope = (hLine(u + 0.6) - hLine(u - 0.6)) / 1.2;
    const d = 1.1, hf = 0, hb = 0, hl = 0, hr = 0, rampPitch = J >= 0 ? -Math.atan(slope) * (air ? 0.85 : 1) : null;
    if (air && !S.air) { S.air = true; S.airT = 0; S.flightEnd = LIFT(J) + SPAN(J); S.clipEv = 'takeoff'; E.sfx.whoosh && E.sfx.whoosh(); }   // (off the lip: up he goes)
    else if (!air && S.air) { const airT = S.airT || 0; S.air = false; S.airT = 0; if (airT > 0.35) this.land(E, airT); }
    if (S.air) S.airT = (S.airT || 0) + rdt;
    const y = hs + (J < 0 ? 0.03 * Math.sin(t * 2.3 + S.s * 0.2) : 0); S.vy = slope * S.v; S.y = y; S.hsPrev = hs;
    p.set(wx, y - 0.04 + 0.07 * Math.min(1, Math.abs(S.turn.k)), wz);   // (a little higher in a full lean: his inside foot stays out of the water)
    // tricks: asked for by a swipe up while in the air (a recent one counts as soon as he takes off); the bot does one on every jump
    if (S.air && !S.trick && S.phase === 'race' && (performance.now() - (S.trickReq || 0) < 450 || (BOT && S.airT > 0.05))) {
      const left = (S.flightEnd - uOf(S.s)) / Math.max(5, S.v);   // (time until he lands)
      if (left > 0.42) { const tk = TRICKS[S.tricksTried = ((S.tricksTried || 0) + 1) % TRICKS.length]; S.trick = { ...tk, T: 0, dur: Math.min(tk.dur, left * 0.88) }; S.trickReq = 0; S.clipEv = { trick: tk.id, dur: S.trick.dur }; E.sfx.click && E.sfx.click(); } }
    // lean: the slope under it (front-back and side-to-side) plus the bank of the turn; smoothed, slower in the air
    const k = 1 - Math.exp(-(S.air ? 2 : 8) * rdt), wob = (S.splashT > 0 || S.rockT > 0 || S.slowT > 0) ? Math.sin(t * 16) * 0.12 : 0, T0 = S.turn;
    turnStep(T0, S.phase === 'race' ? steerQ(S.vx, u) * (S.air ? 0.3 : 1) : 0, NOSE * Math.atan2(S.vx, Math.max(8, S.v)), t, rdt);
    { const h = Math.min(0.05, rdt) / 2; for (let i = 0; i < 2; i++) { S.sqv += (-520 * S.sq - 17.3 * S.sqv) * h; S.sq += S.sqv * h; } S.ski.scale.set(1 + S.sq * 0.45, 1 - S.sq, 1 + S.sq * 0.45); }   // (the landing: squashed flat for a moment, then he springs back)
    S.pitch += (cl(rampPitch != null ? rampPitch : -Math.atan2(hf - hb, 2 * d), -0.5, 0.5) + (S.air ? -0.1 + S.vy * 0.015 : 0) - S.pitch) * k;
    S.roll = T0.k * BANK + wob; S.yawOff = T0.n;   // (into the turn: + = to his right. Until 22 Dec 2026 both had the wrong sign, he leaned out of every turn)
    let ry = 0, rx = 0;
    if (S.trick) { const T = S.trick; T.T += rdt; const u = cl(T.T / T.dur, 0, 1), e = u * u * (3 - 2 * u); if (T.id === 'spin') ry = e * Math.PI * 2; if (T.id === 'flip') rx = -e * Math.PI * 2; T.u = u; }
    S.trx = rx; S.try = ry; if (S.trick && S.fox && CLIP_TRICK_ROT && S.fox.acts[TRICK_CLIP[S.trick.id]]) rx = ry = 0;   // (his clip spins him and the craft; the friend's phone still gets the turn to draw)
    S.ski.rotation.order = 'YXZ'; S.ski.rotation.set(S.pitch + rx, fr.yaw - S.yawOff + ry, S.roll);
    if (S.bars) S.bars.rotation.y = cl(-S.vx * 0.04, -0.45, 0.45);
    // the wake and spray start at the craft (the wake rides the same waves and fades as it spreads); a water jet in a turbo
    const hAt = () => 0, race = S.phase === 'race' || S.phase === 'done';
    const hd = fr.yaw - S.yawOff, sn = Math.sin(hd), cs = Math.cos(hd); S.wake.update(t, wx - sn * STERN, wz - cs * STERN, -cs, sn, race && !S.air ? (S.turboT > 0 ? 1.25 : 1) + 0.2 * Math.abs(T0.k) : 0, hAt);
    if (S.phase === 'race' && !S.air && rdt > 0.002) { const back = _v.set(wx - fr.fx * (STERN + 0.1), y + 0.1, wz - fr.fz * (STERN + 0.1));
      if (S.turboT > 0) { spray(E, back, 3, -fr.fx * 3, 2.6, -fr.fz * 3, 2.4, 0.13); spray(E, back, 2, 0, 1.8, 0, 3, 0.1); } else if (Math.random() < 0.5) spray(E, back, 1, 0, 0.7, 0, 1.2, 0.12);
      if (Math.abs(T0.k) > 0.42) { const o = -Math.sign(T0.k), f = (Math.abs(T0.k) - 0.42) / 0.58; if (Math.random() < 0.35 + 0.65 * f) spray(E, _v.set(wx + sn * 0.25 + fr.rx * o * 0.35, y + 0.12, wz + cs * 0.25 + fr.rz * o * 0.35), 2 + 2 * f, o * fr.rx * (3 + 2 * f) - sn * 2, 1.8 + f, o * fr.rz * (3 + 2 * f) - cs * 2, 1.6, 0.17); } }   // (a hard turn throws a fan of thick drops to the outside)
    if (S.face && !S.pod) S.face.update(rdt, S.phase === 'done');
    if (S.fox && !S.pod) this.clips(E, rdt); else if (S.a && !S.pod) { S.a.pose(this.pose(t), S.trick ? 18 : 10, rdt); S.a.update(); }   // (on the podium the podium poses him)
  },
  land(E, airT) {
    S.jumps++; S.clipEv = 'land'; if (S.face && !S.trick) S.face.smile(0.9); snd('splash', Math.min(1.2, 0.5 + airT * 0.5)); const p = S.ski.position; spray(E, p, 18, 0, 2.4, 0, 3.6, 0.2); S.tfx.splash(_v.copy(p).setY(0.12), 1.2 + 0.3 * Math.min(1, airT)); E.shake(0.12 + Math.min(0.2, airT * 0.12)); S.sqv = 5.2; const rg = S.rings.find((r) => r.t > 0.6) || S.rings[0]; rg.t = 0; rg.m.position.set(p.x, 0.09, p.z);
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
    for (const r of S.rings) { r.t += rdt; const f = r.t / 0.6; r.m.visible = f < 1; if (f < 1) { r.m.scale.setScalar(0.8 + 4.4 * (1 - (1 - f) * (1 - f))); r.m.material.opacity = 0.9 * (1 - f * f); } }
    S.laneM.forEach((m, k) => { const on = race && FA.open && S.lane === k ? 1 : 0.86; m.opacity += (on - m.opacity) * (1 - Math.exp(-10 * rdt)); });   // (the lane he is in shines)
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
      if (r.friend) { F = E.mpFriend; if (!(S.mp && E.MP.alive && F && F.s != null && F.ph !== 'menu')) { r.g.visible = false; r.tag.style.display = 'none'; r.wake.update(t, r.g.position.x, r.g.position.z, 1, 0, 0, () => 0); continue; }
        r.g.visible = true; const tgt = F.s + (F.fin ? 0 : Math.min(0.4, (performance.now() - F.at) / 1000) * (F.v || 0));
        r.s = Math.abs(tgt - r.s) > 30 ? tgt : r.s + (tgt - r.s) * (1 - Math.exp(-6 * rdt)); r.v = F.v || 0; r.fin = !!F.fin; }
      r.slowT = Math.max(0, r.slowT - dt);
      if (race && !F) { const gapM = r.s - S.s, want = 17.0 * r.skill + cl(-gapM * 0.03, -2, 2) + Math.sin(t * 0.3 + r.wob) * 1.2 - (r.slowT > 0 ? 5 : 0); r.v += (want - r.v) * (1 - Math.exp(-0.8 * dt)); if (r.s < L + 60) r.s += r.v * dt; }
      const G = S.gates.find((g) => g.s > r.s - 1), nx = S.items.find((o) => { const d = wrapD(o.s - r.s); return d > 3 && d < 50 && (o.t === 'ramp' || o.t === 'boost' || o.t === 'slalom'); }), wall = wallAt(r.s) - 0.7, inSplit = false;
      const want = G && G.s - r.s < 62 ? GX[Math.floor(hh(G.i * 7 + r.wob) * 3)] : inSplit ? (hh(r.wob * 3 + lapOf(r.s)) < 0.5 ? 6.5 : -8) : nx && hh(r.wob + nx.s) < 0.6 ? nx.x + (nx.t === 'slalom' ? Math.sign(nx.x) * 1.4 : 0) : r.x0 * (wall / LANE) + 1.4 * Math.sin(r.s * 0.03 + r.wob);
      const px = r.x; if (F) r.x += (F.x - r.x) * (1 - Math.exp(-8 * dt)); else { const h = Math.min(0.05, dt), wr = 2.6; r.vx = (r.vx || 0) + (wr * wr * (cl(want, -wall, wall) - r.x) - 2 * wr * (r.vx || 0)) * h; r.x = sandbar(uOf(r.s), r.x + r.vx * h); } if (dt > 1e-4) r.vxs += (cl((r.x - px) / dt, -9, 9) - r.vxs) * (1 - Math.exp(-9 * dt));
      turnStep(r.turn, race ? steerQ(r.vxs, uOf(r.s)) * (r.air ? 0.3 : 1) : 0, NOSE * Math.atan2(r.vxs, Math.max(8, r.v)), t, rdt);
      // barrels: a rival bursts what it skims; foam slows it
      for (const o of S.items) { if ((o.t !== 'barrel' && o.t !== 'boost') || Math.abs(wrapD(r.s - o.s)) > (o.t === 'boost' ? 2.5 : 1.5) || Math.abs(r.x - o.x) > (o.t === 'boost' ? 1.8 : 2.6)) continue; const k = occ(o, r.s), key = o.s + '_' + k;
        if (o.t === 'boost') { if (r.bk !== key && race) { r.bk = key; r.v += 4; } continue; }
        if (o.dk !== k && race) { o.dk = o.hk = k; this.burst(E, o, r.g.position); } else if (o.foamT > 0 && o.burstBy === 'me' && r.fk !== key) { r.fk = key; r.slowT = 1; } }
      { const dv = S.items.find((o) => o.t === 'div' && wrapD(r.s - o.a) > 0 && wrapD(r.s - o.b) < 0); if (dv && Math.abs(r.x - dv.x) < dv.w + 0.6) r.x = dv.x + Math.sign(r.x - dv.x || 1) * (dv.w + 0.6); }   // (round the sandbar, never over it)
      P.frame(r.s, fr); const wx = fr.x + fr.rx * r.x, wz = fr.z + fr.rz * r.x, ur = uOf(r.s), Jr = jumpAt(ur), air = race && Jr >= 0 && ur >= LIFT(Jr), y = hLine(ur), pitch = Jr >= 0 ? -Math.atan((hLine(ur + 0.6) - hLine(ur - 0.6)) / 1.2) * (air ? 0.85 : 1) : 0;
      if (air && !r.air) r.vy = GRAV * (SPAN(Jr) / Math.max(8, r.v || V_CRUISE)) / 1.7;   // (their clips' air time, from the flight)
      r.air = air; r.y = y;
      r.g.position.set(wx, y - 0.04, wz); const dc = r.g.position.distanceTo(E.camera.position); r.nk = race || S.phase === 'done' ? cl((-_v.copy(r.g.position).setY(y + 0.9).applyMatrix4(E.camera.matrixWorldInverse).z - 5) / 2.5, 0, 1) : (dc > 5.5 ? 1 : 0); r.g.visible = !S.pod && dc > 2.5 && (r.nk > 0 || r.fade > 0.04);   /* (near the camera he fades by depth: riding beside the camera he filled a corner of the frame) */ { const cs = dc < 24; if (r.cs !== cs) { r.cs = cs; r.g.traverse((o) => { if (!o.isMesh) return; if (o.userData.cast0 == null) o.userData.cast0 = o.castShadow; o.castShadow = cs && o.userData.cast0; }); } }   /* (a shadow only near the camera: the shadow pass drew every rival again) */ const lth = (S.mp ? (!r.friend && innerWidth > innerHeight ? 10 : 18) : 24) * (QL.level === 'low' ? (r.friend ? 0.6 : S.mp ? 0.42 : 0.6) : 1), lod = dc > lth + (r.lo.visible ? -1.5 : 1.5);   /* (BUG 226: 3 m between going light and going full again: no one-frame flips) */   /* (BUG 224: a party in landscape sees more riders at once: the computer riders go light from 10 m) */   /* (a party game: the friend is a full Foxino, so the others go light sooner) */ if (r.lo.visible !== lod) { r.lo.visible = lod; r.ski.visible = !lod; }
      if (r.toy && !lod) { const lv = QL.level === 'low' || dc > (r.toyLv === 1 ? 13 : 11) ? 2 : 1; if (lv !== r.toyLv) { r.toyLv = lv; r.toy.show(lv); } if (r.toy.glow) r.toy.glow.visible = !!(F && F.tu) && r.fade > 0.9; }   /* (never right in the lens: a rider just behind him passes under the camera) */ r.g.rotation.order = 'YXZ'; let tx = 0, ty = 0;
      if (F) { const k = 1 - Math.exp(-15 * rdt); for (const [a, b] of [['tx', F.tx || 0], ['ty', F.ty || 0]]) { const c = r[a] || 0; r[a] = Math.abs(b - c) > 3 ? b : c + (b - c) * k; } if (r.air && !r.clip) { tx = r.tx; ty = r.ty; } }   /* (their tricks, only while it is in the air here; with clips the trick clip spins them) */
      r.g.rotation.set((r.air ? -0.1 : pitch) + tx, fr.yaw - r.turn.n + ty, r.turn.k * BANK + Math.sin(t * 1.3 + r.wob) * (r.clip ? 0.04 : 0.1));
      if (r.clip && r.g.visible && !lod) this.rivalClips(E, r, F, rdt, race); else if (r.clip) { r.wasAir = r.air; r.cn = F ? F.n || 0 : 0; }
      r.wake.update(t, wx - fr.fx * STERN, wz - fr.fz * STERN, fr.rx, fr.rz, race && !r.air && r.g.visible ? 1 : 0,   /* (no foam from a rider hidden next to the camera: it smeared white over the screen's edge) */ () => 0);
      if (race && rdt > 0.002 && !r.air && Math.random() < 0.35) spray(E, _v.set(wx - fr.fx * (STERN + 0.1), y + 0.1, wz - fr.fz * (STERN + 0.1)), 1, 0, 0.7, 0, 1.2, 0.12);
      if (F && F.tu && race && rdt > 0.002 && !r.air) spray(E, _v.set(wx - fr.fx * (STERN + 0.1), y + 0.1, wz - fr.fz * (STERN + 0.1)), 2, -fr.fx * 3, 2.4, -fr.fz * 3, 2.4, 0.13);   // (their turbo jet)
      // its wake rocks him (a nudge and a wobble, never while a question is up)
      // side by side: nobody rides through anybody. A computer rider makes room; the friend and he each nudge themselves away on their own phone (never during a question)
      const dxs = r.x - S.x, dss = r.s - S.s;
      if (S.phase === 'race' && Math.abs(dss) < 2.8 && Math.abs(dxs) < 1.7 && !S.air && !r.air) { if (!F) r.x += Math.sign(dxs || 1) * (1.7 - Math.abs(dxs)) * Math.min(1, 8 * dt); else if (!S.FA.open && S.rockT <= 0) { S.rockT = 0.6; S.vx -= Math.sign(dxs || 1) * 5; E.shake(0.1); } }
      const hc = _c3.copy(S.ski.position).setY(S.y + 0.9).applyMatrix4(E.camera.matrixWorldInverse), rc = _v.copy(r.g.position).setY(y + 0.9).applyMatrix4(E.camera.matrixWorldInverse), blk = S.phase !== 'menu' && rc.z > hc.z + 0.4 && rc.z < -0.5 && Math.abs(rc.x * hc.z / rc.z - hc.x) < 1.9 && Math.abs(rc.y * hc.z / rc.z - hc.y) < 2.2 || F && Math.abs(dss) < 1.6 && Math.abs(dxs) < 1.1 && !S.air;   /* (between the camera and him, wherever the camera has swung) */ r.fade += (Math.min(blk ? 0.28 : 1, r.nk == null ? 1 : r.nk) - r.fade) * (1 - Math.exp(-8 * rdt));   // (in the camera's line to him: see-through)
      if (Math.abs(r.fade - r.fadeSet) > 0.01) { r.fadeSet = r.fade; for (const m of r.mats) { m.opacity = r.fade; m.depthWrite = r.fade > 0.97; } }
      const ds = r.s - S.s; if (S.phase === 'race' && ds > 2.5 && ds < 14 && Math.abs(r.x - S.x) < 2.6 && !S.air && !S.FA.open && S.rockT <= 0) { S.rockT = 0.7; S.vx += Math.sign(S.x - r.x || 1) * 3; E.shake(0.08); }
      if (F) { const sp = _v.copy(r.g.position); sp.y += 2.2; sp.project(E.camera); const vis = sp.z < 1 && Math.abs(sp.x) < 1.05 && sp.y > -1.05 && (0.5 - sp.y * 0.5) * innerHeight > S.FA.bottom() + 34 && !S.pod && dc > 8 && dc < 90;   /* (their name over them; never over the question or its cards) */
        r.tag.style.display = vis ? 'block' : 'none'; if (vis) r.tag.style.transform = `translate(${((sp.x * 0.5 + 0.5) * innerWidth).toFixed(1)}px, ${((-sp.y * 0.5 + 0.5) * innerHeight).toFixed(1)}px) translate(-50%, -100%)`;
        if ((F.n || 0) > r.n) { r.n = F.n; if (vis && F.tr) E.pop(`${r.name}: ${F.tr}`, r.g.position.clone().setY(r.g.position.y + 1.8), 'good'); } }
      if (r.s > S.s) ahead++;
    }
    if (S.phase === 'race') S.place = ahead + 1;
  },
  cull(E) {
    const t = S.waterU.uT.value, fx = S.hoopFx, a = fx ? E.T - fx.t : 9;
    { const far = QL.level === 'low' ? 85 : 150; for (const q of S.small || []) q.o.visible = E.camera.position.distanceTo(q.c) - q.r < far; }
    if (S.arch) S.arch.visible = !!S.pod || E.camera.position.distanceTo(S.arch.position) < 80;   // (the arch: only near, ~6k)
    const nG = S.gates.find((g) => !g.done), pG = S.gates.filter((g) => g.done).pop(), showSet = (set) => (nG && nG.set === set) || (pG && pG.set === set && S.s - pG.s < 30) || S.phase === 'menu' || S.phase === 'start';   // (only the next question's hoops, and the last ones while he is still under them)
    for (const [j, set] of (S.hoopSets || []).entries()) if (set) { const on = showSet(set); for (const h of set) h.visible = on; if (on) for (const h of set) { h.userData.ring.rotation.z = Math.sin(t * 1.3 + j * 2 + h.userData.k) * 0.06;
      const dc = E.camera.position.distanceTo(h.position), op = Math.min(pG && pG.set === set && S.s > pG.s ? 0.4 : 1, Math.max(0.12, Math.min(1, (dc - 2.5) / 5))); h.userData.ring.material.opacity = op; h.children[1].visible = op > 0.6;   // (fading as the camera goes through)
      const on = fx && fx.set === set && h.userData.k === fx.k && a < 1.2, m = h.userData.ring.material; m.emissiveIntensity = on ? 0.8 * (1 - a / 1.2) : 0; h.scale.setScalar(on ? 1 + 0.18 * Math.sin(Math.min(1, a / 0.3) * Math.PI) : 1);
      if (on && !h.userData.flash) { h.userData.flash = true; m.emissive.setHex(fx.ok ? 0x3cff6a : 0xff4a3a); } else if (!on && h.userData.flash) { h.userData.flash = false; m.emissive.copy(m.color); } } }
    // the signs over the hoops: gone as the camera goes under them
    const sg = S.signG; for (const s of S.signs) { const on = !!sg && !!s.w && !S.pod && (S.phase === 'race' || S.phase === 'start') && (!sg.done || S.s - sg.s < 24), dc = on ? E.camera.position.distanceTo(s.m.position) : 0; s.m.visible = on && dc > 3; if (s.m.visible) s.m.material.opacity = Math.min(1, (dc - 3) / 4); }
  },
  camera(E, rdt) {
    const { THREE } = E, P = S.path, portrait = innerHeight > innerWidth, p = S.ski.position;
    E.camera.up.set(0, 1, 0);
    if (S.pod) { const c = S.pod.cam(); E.cam(c.pos, c.look, c.k, c.fov); E.focusAt = c.focus; E.focus = c.pos.distanceTo(c.focus); S.water.position.set(E.camera.position.x, 0, E.camera.position.z); return; }   // (the podium's camera move)
    const cs = window.JS_CAM != null ? window.JS_CAM : CAMSIDE; if (cs != null) { const a = S.ski.rotation.y + cs, v = new THREE.Vector3(Math.sin(a), 0, Math.cos(a)); E.cam(p.clone().addScaledVector(v, 3.2).setY(p.y + 1.0), p.clone().setY(p.y + 0.75), 30, 40); E.focusAt = p; E.focus = 3.2; S.water.position.set(p.x, 0, p.z); return; }   // (test: ?cam=side|front|back, close on the rider)
    if (S.phase === 'menu') { const ang = E.T * 0.25 + 2.4; E.cam(new THREE.Vector3(p.x + Math.sin(ang) * 7, p.y + 2.2, p.z + Math.cos(ang) * 7), p.clone().setY(p.y + 0.8), 3, 52); E.focusAt = p; E.focus = 7;
      S.water.position.set(p.x, 0, p.z); S.water.rotation.y = 0; return; }

    // the chase (22 Dec 2026: it looks into the bend early). It looks at the river 27 m ahead, near a ramp at the ramp itself, and swings out behind him most
    // of the way to that line, so the ramp's three lanes are in the picture while he is still in the bend; he stays in the middle ~55 % of the width
    // (a soft limit, no edge to feel). The horizon stays just under the answer cards. Everything here is a smooth function of where he is, so the
    // camera needs next to no easing of its own (that made it lag). During 3 2 1 it swings from his front quarter round to behind him: at GO it is in place.
    const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), G = S.gates.find((g) => !g.done), dl = G ? G.lift - S.s : 99, uc = uOf(S.s), ap = dl > 0 ? 1 - sstep(22, 50, dl) : S.air ? 1 : 0;
    const aim = dl > 0 ? cl(dl + 3, 12, 27) : 14; S.cA = S.cA == null ? aim : S.cA + (aim - S.cA) * (1 - Math.exp(-3 * rdt));
    S.cT = (S.cT || 0) + ((S.turboT > 0 ? 1 : 0) - (S.cT || 0)) * (1 - Math.exp(-3 * rdt)); S.cP = S.cP == null ? ap : S.cP + (ap - S.cP) * (1 - Math.exp(-2.5 * rdt));
    const fr = P.frame(S.s, {}), f = P.frame(S.s + S.cA, {}), lat = portrait ? 0.86 : 0.7, cx = fr.x + fr.rx * S.x * lat, cz = fr.z + fr.rz * S.x * lat, tx = f.x + f.rx * S.x * 0.12, tz = f.z + f.rz * S.x * 0.12;
    const D = (portrait ? 7.3 : 7.6) + S.cP * (portrait ? 1.1 : 0.8) + S.cT * 0.5, sw = portrait ? 0.72 : 0.5, aimY = Math.atan2(tx - cx, tz - cz), dy = wrap(aimY - fr.yaw), back = fr.yaw + dy * sw, foxUp = (portrait ? 1.6 : 1.0) * sstep(MID[0] - 14, MID[0] - 5, uc) * (1 - sstep(MID[0] + 6, MID[0] + 18, uc));
    const hc = Math.max(0, p.y) * 0.87, px = cx - Math.sin(back) * D, pz = cz - Math.cos(back) * D, py = hc + (portrait ? 3.0 : 3.1) + 0.6 * S.cP + 0.2 * S.cT + foxUp;   // (20° or more down on him: lower, and the ski's wing hides his feet)
    const fov = (portrait ? 65 : 58) + S.cP * (portrait ? 4 : 0) + S.cT * 5, tanV = Math.tan(E.camera.fov * Math.PI / 360), him = Math.atan2(p.x - px, p.z - pz), lim = Math.atan(0.55 * tanV * innerWidth / innerHeight), yaw = him - lim * Math.tanh(wrap(him - aimY) / lim);
    const pitch = Math.tan(Math.atan(portrait ? 0.105 : 0.08)) + (S.air ? 0.02 : 0), r = -S.turn.k * 0.065;   // (it leans up to 3.7° into the turn with him)
    E.camera.up.set(Math.cos(yaw) * Math.sin(r), Math.cos(r), -Math.sin(yaw) * Math.sin(r));
    // (the finish: the same swing the other way, to his front quarter, on the side with more river)
    const done = S.phase === 'done', st = S.phase === 'start' ? 1 - sstep(0.15, 2.1, E.T - S.startT) : done ? sstep(0, 1.5, E.T - S.doneT) : 0, sd = done && S.x > 2 ? -1 : 1, pos = new THREE.Vector3(px, py, pz), look = new THREE.Vector3(px + Math.sin(yaw) * 12, py - 12 * pitch, pz + Math.cos(yaw) * 12);
    if (st > 0) { const a = back + Math.PI + sd * st * 2.3, d = D - st * (done ? 2.5 : 1.6); pos.set(p.x + (cx - p.x) * (1 - st) + Math.sin(a) * d, py - st * 1.1, p.z + (cz - p.z) * (1 - st) + Math.cos(a) * d); look.lerp(new THREE.Vector3(p.x, p.y + 0.9, p.z), sstep(0, 0.45, st)); }
    E.cam(pos, look, 60, fov - (done ? st * 6 : 0));
    E.focusAt = p; E.focus = p.distanceTo(E.camera.position);
    // (the fox statue under jump 1: gone while he is in the air over it, back once it is behind the camera)
    if (S.foxM && !(S.warmN > 0)) { const op = S.phase === 'race' ? 1 - sstep(MID[0] - 13, MID[0] - 7.5, uc) * (1 - sstep(MID[0] + 16, MID[0] + 24, uc)) : 1; for (const F of S.foxM) { F.o.visible = op > 0.03; F.o.material = op < 1 ? F.m1 : F.m0; F.m1.opacity = op; } }
    // the water patch rides with the camera, turned to the course: most of it ahead
    const cr = P.frame(S.s, {}); S.water.position.set(E.camera.position.x, 0, E.camera.position.z); S.water.rotation.y = cr.yaw;
  },
};
// ---------- Foxino's clips (B1's foxino-jetski.glb: life jacket, shorts, goggles; the jet ski under its `trick` node, like MTB's bike). Taken only
// when the file has its clips (?rider=old: the engine's drawn Foxino instead; the phone copy -m on Low). One-shots hold their last
// frame; 0.15-0.25 s cross-fades. A turn is not a state of its own: R.update(dt, q) mixes the full-lock clip of that side into the ride by |q|, so any
// strength of turn looks right. The course's +x is his RIGHT. The craft's own bank is taken out of those clips: the game banks it, a moment later.
// a rider far off (22 Dec 2026; it was a capsule with a ball on top, and 30 cm taller than the rider): one small figure of ~320 triangles, one draw, in his own
// colours: helmet with its strap, face, ears (Rob: his antenna with the heart), vest, arms on the bars, legs apart, shoes. The joints are measured in the 'ride' clip
const FARR = {
  FRIEND: { r: 0.168, hz: 0.0, hy: 0.745, b: 0.1, a: 0.034, l: 0.05, hip: [0, 0.42, -0.17], neck: [0, 0.62, -0.05], sh: [0.08, 0.57, -0.08], el: [0.17, 0.54, -0.06], ha: [0.15, 0.51, 0.02], th: [0.06, 0.4, -0.17], kn: [0.17, 0.33, -0.12], ft: [0.18, 0.23, -0.17], c: { helm: 0x7d2a9c, mid: 0xff7a1a, fur: 0xb04fc0, vest: 0xf0397a, strap: 0x8a3aa8, arm: 0x35b5a6, pants: 0x17705f }, ear: 'cat' },
  ROB: { r: 0.18, hz: 0.05, hy: 0.755, b: 0.15, a: 0.05, l: 0.075, hip: [0, 0.34, -0.16], neck: [0, 0.62, 0], sh: [0.18, 0.57, -0.02], el: [0.25, 0.48, -0.02], ha: [0.14, 0.47, 0], th: [0.1, 0.34, -0.17], kn: [0.15, 0.25, -0.16], ft: [0.14, 0.17, -0.19], c: { helm: 0xb81414, mid: 0, fur: 0x26324a, vest: 0xf0402f, strap: 0xffc928, arm: 0x1f6f80, pants: 0x15586c }, ear: 'heart' },
  BRUNO: { r: 0.162, hz: 0.03, hy: 0.785, b: 0.12, a: 0.045, l: 0.065, hip: [0, 0.44, -0.17], neck: [0, 0.7, -0.03], sh: [0.12, 0.64, -0.06], el: [0.22, 0.6, -0.07], ha: [0.16, 0.54, 0.03], th: [0.09, 0.42, -0.17], kn: [0.2, 0.34, -0.1], ft: [0.17, 0.21, -0.15], c: { helm: 0x4aa82a, mid: 0, fur: 0xa8602c, vest: 0x63bd34, strap: 0xffc928, arm: 0xffc928, pants: 0x6b4528 }, ear: 'bear' },
  HOLLY: { r: 0.148, hz: -0.05, hy: 0.715, b: 0.085, a: 0.032, l: 0.045, hip: [0, 0.44, -0.18], neck: [0, 0.62, -0.1], sh: [0.06, 0.58, -0.13], el: [0.12, 0.57, -0.07], ha: [0.155, 0.565, 0.01], th: [0.05, 0.43, -0.18], kn: [0.165, 0.39, -0.11], ft: [0.19, 0.255, -0.12], c: { helm: 0x55aee6, mid: 0, fur: 0xc9803c, vest: 0x5a9fe0, strap: 0xffc928, arm: 0x4a90d8, pants: 0x34344a }, ear: 'hare' } };
function farRider(THREE, name) {
  const F = FARR[name] || FARR.FRIEND, C = F.c, INK = 0x2a2540, pos = [], nor = [], col = [], k = new THREE.Color(), Y = new THREE.Vector3(0, 1, 0), M = new THREE.Matrix4(), N = new THREE.Matrix3(), v = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
  const put = (g, hex, p, q = new THREE.Quaternion(), s = one) => { g = g.index ? g.toNonIndexed() : g; M.compose(new THREE.Vector3(...p), q, s); N.getNormalMatrix(M); k.setHex(hex); const P = g.attributes.position, Q = g.attributes.normal; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(M); pos.push(v.x, v.y, v.z); v.fromBufferAttribute(Q, i).applyMatrix3(N).normalize(); nor.push(v.x, v.y, v.z); col.push(k.r, k.g, k.b); } g.dispose(); };
  const limb = (a, b, r0, r1, hex, n = 5, open = true) => { const A = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(A), L = d.length() + r1 * 0.6; put(new THREE.CylinderGeometry(r1, r0, L, n, 1, open), hex, A.addScaledVector(d.normalize(), L / 2 - r1 * 0.3).toArray(), new THREE.Quaternion().setFromUnitVectors(Y, d)); };
  const S3 = (x, y, z) => new THREE.Vector3(x, y, z), rot = (x, y, z) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z)), r = F.r, H = [0, F.hy, F.hz];
  { const A = S3(...F.hip), d = S3(...F.neck).sub(A), L = d.length(), q = new THREE.Quaternion().setFromUnitVectors(Y, d.clone().normalize()), at = (u) => A.clone().addScaledVector(d, u).toArray();   // (the vest: egg-shaped, wider at the shoulders, a strap round it; the hips wider than the waist)
    put(new THREE.SphereGeometry(1, 8, 6), C.vest, at(0.62), q, S3(F.b * 1.32, L * 0.56, F.b * 1.05)); put(new THREE.CylinderGeometry(1, 1, 0.035, 8, 1, true), C.strap, at(0.55), q, S3(F.b * 1.35, 1, F.b * 1.09)); put(new THREE.SphereGeometry(1, 8, 4), C.pants, at(0.02), undefined, S3(F.b * 1.5, F.b * 0.85, F.b * 1.15)); }
  for (const m of [-1, 1]) { const f = (a) => [a[0] * m, a[1], a[2]]; limb(f(F.sh), f(F.el), F.a * 1.2, F.a, C.arm); limb(f(F.el), f(F.ha), F.a, F.a * 1.1, C.fur, 5, false); limb(f(F.th), f(F.kn), F.l * 1.2, F.l * 1.1, C.pants, 5, false); limb(f(F.kn), f(F.ft), F.l * 0.8, F.l * 0.7, C.fur); put(new THREE.BoxGeometry(F.l * 1.7, 0.06, 0.15), INK, [F.ft[0] * m, F.ft[1] - 0.02, F.ft[2] + 0.03]);
    if (F.ear === 'cat') put(new THREE.ConeGeometry(r * 0.42, r * 0.95, 4), C.helm, [m * r * 0.72, F.hy + r * 1.0, F.hz], rot(0, 0.6, -m * 0.42)); else if (F.ear === 'bear') put(new THREE.SphereGeometry(r * 0.32, 6, 4), C.fur, [m * r * 0.9, F.hy + r * 0.62, F.hz]); else if (F.ear === 'hare') put(new THREE.SphereGeometry(r * 0.3, 6, 5), C.fur, [m * r * 0.62, F.hy + r * 1.5, F.hz], rot(0, 0, -m * 0.3), S3(1, 2.4, 0.7)); }
  put(new THREE.SphereGeometry(r * 0.9, 8, 5), C.fur, [0, F.hy - r * 0.32, F.hz + r * 0.14], undefined, S3(1.08, 0.85, 1)); put(new THREE.SphereGeometry(r, 10, 5, 0, Math.PI * 2, 0, Math.PI * 0.62), C.helm, H, undefined, S3(1.05, 1, 1.05)); put(new THREE.CylinderGeometry(r * 1.09, r * 1.09, r * 0.22, 10, 1, true), INK, [0, F.hy + r * 0.12, F.hz]);
  if (C.mid) put(new THREE.TorusGeometry(r * 1.0, r * 0.13, 3, 8, Math.PI), C.mid, [0, F.hy, F.hz], rot(0, Math.PI / 2, 0)); if (F.ear === 'heart') { put(new THREE.CylinderGeometry(0.008, 0.008, 0.1, 4, 1, true), INK, [0, F.hy + r + 0.04, F.hz]); put(new THREE.OctahedronGeometry(0.045), 0xff3b3b, [0, F.hy + r + 0.1, F.hz]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6 })); m.name = 'FarRider'; return m;
}
// the toy jet ski (Blender D) hung on a rider's file: its meshes go below the old ones' nodes, which stay (not drawn) and keep turning with the clips.
// One copy in memory for all five; set = whose colours; three levels: 0 close (4.8k triangles), 1 (2.4k), 2 far (0.8k); glow = the disc in the nozzle
function putToySki(THREE, rider, toy, set) {
  const out = { lod: [[], [], []], glow: null }, key = '_color_' + set.toLowerCase();
  for (const n of ['SM_JetSki_Hull', 'SM_JetSki_Handlebar', 'SM_JetSki_Throttle', 'SM_JetSki_Jet']) {
    const to = rider.getObjectByName(n), from = toy.getObjectByName(n); if (!to || !from) continue; to.traverse((o) => { if (o.isMesh) o.layers.disableAll(); });
    for (const c of from.children.filter((c) => c.isMesh)) { const a = c.geometry.attributes, g = new THREE.BufferGeometry(), m = c.clone(false);
      g.setIndex(c.geometry.index); g.setAttribute('position', a.position); g.setAttribute('normal', a.normal); g.setAttribute('color', a[key] || a.color); g.computeBoundingSphere(); m.geometry = g; to.add(m);
      if (c.name === 'JetGlow') out.glow = m; else out.lod[+/_LOD(\d)/.exec(c.name)[1]].push(m); } }
  out.show = (l) => out.lod.forEach((a, i) => a.forEach((m) => { m.visible = i === l; })); out.show(0); if (out.glow) out.glow.visible = false; return out;
}
const CAMSIDE = { side: Math.PI / 2, front: 0, back: Math.PI, q: Math.PI / 4 }[QS.get('cam')] ?? null, FOX_FILE = 'foxino-jetski' + (QL.level === 'low' ? '-m' : ''), FOX_ON = QS.get('rider') !== 'old', CLIP_TRICK_ROT = true, STEERS = new Set(['ride', 'ride_fast', 'turbo', 'look_back', 'land', 'takeoff', 'start_launch']);   // (CLIP_TRICK_ROT: the trick clips spin/flip rider and craft themselves)
const ONCE = new Set(['start_launch', 'brake', 'cheer', 'takeoff', 'land', 'trick_superman', 'trick_nohander', 'trick_360', 'trick_backflip', 'wobble', 'splash_hit', 'look_back']);
const TRICK_CLIP = { spin: 'trick_360', flip: 'trick_backflip', super: 'trick_superman', nohand: 'trick_nohander' };
async function makeClipRider(E, url) {
  const { THREE } = E, g = await E.loadGLB(url); if (!g || !g.animations || g.animations.length < 8) return null;   // (no clips yet: the drawn Foxino rides)
  const sc = g.scene; sc.traverse((o) => { if (!o.isMesh) return; o.castShadow = !!o.isSkinnedMesh; if (!o.isSkinnedMesh) o.userData.noCast = true; else o.frustumCulled = false; o.receiveShadow = true; });
  sc.traverse((o) => { if (o.isMesh && o.material && o.material.map) o.material.map.colorSpace = THREE.SRGBColorSpace; });
  const names = new Set(g.animations.map((c) => c.name)), CL = names.has('carve_left') ? 'carve_left' : 'hard_turn_left', CR = names.has('carve_right') ? 'carve_right' : 'hard_turn_right';
  for (const c of g.animations) if (c.name === CL || c.name === CR) c.tracks = c.tracks.filter((t) => !/^trick\.quaternion$/.test(t.name));
  const mixer = new THREE.AnimationMixer(sc), acts = {}, W = {}; for (const c of g.animations) { const a = mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } acts[c.name] = a; W[c.name] = 0; }
  const R = { sc, mixer, acts, cur: '', left: 0, hasCraft: !!sc.getObjectByName('SM_JetSki_Hull'), bars: sc.getObjectByName('SM_JetSki_Handlebar'), jetOut: sc.getObjectByName('JetOut'),
    play(name, fade = 0.2, speed = 1) { const a = acts[name]; if (!a) return false; a.timeScale = speed; if (name === R.cur && !ONCE.has(name)) return true; a.reset(); a.enabled = true; a.play(); R.cur = name; R.left = fade; if (fade <= 0) { for (const k in W) W[k] = 0; W[name] = 1; } return true; },
    // the weights: the clip he plays now fades in over its time while the others fade out together (their sum stays 1); a part |q| of the riding ones goes to the turn clip of that side
    update(dt, q = 0) { const p = R.left > 1e-3 ? Math.min(1, dt / R.left) : 1; R.left = Math.max(0, R.left - dt); let st = 0; for (const k in W) { W[k] = k === R.cur ? W[k] + (1 - W[k]) * p : W[k] * (1 - p); if (STEERS.has(k)) st += W[k]; }
      const m = Math.min(1, Math.abs(q)), T = q > 0 ? CR : CL, O = q > 0 ? CL : CR; for (const k in W) { if (k === CL || k === CR) continue; const w = STEERS.has(k) ? W[k] * (1 - m) : W[k]; if (w > 0 && !acts[k].isRunning() && !ONCE.has(k)) acts[k].play(); acts[k].enabled = true; acts[k].setEffectiveWeight(w); }
      if (acts[T]) { if (!acts[T].isRunning()) { acts[T].play(); acts[O].play(); if (acts.ride) acts[T].time = acts[O].time = acts.ride.time; }   /* (a turn loop is exactly two rounds of the riding one: they bob together) */ acts[T].enabled = acts[O].enabled = true; acts[T].setEffectiveWeight(st * m); acts[O].setEffectiveWeight(0); }
      mixer.update(dt); },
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
  N.gull -= rdt; if (N.gull <= 0) { N.gull = 2.5 + Math.random() * 4; if (sec <= 3) { const f = 1700 + Math.random() * 500, v = 0.02 + Math.random() * 0.015; blip('sine', f, f * 0.62, 0.28, v); blip('sine', f * 0.9, f * 0.55, 0.32, v * 0.8, 0.32); } }
  N.drip -= rdt; if (N.drip <= 0) { N.drip = 0.5 + Math.random() * 1.3; if (false && !menu) { const f = 1200 + Math.random() * 900; blip('sine', f, f * 1.6, 0.07, 0.04); blip('sine', f, f * 1.6, 0.07, 0.015, 0.22); blip('sine', f, f * 1.6, 0.07, 0.006, 0.44); } }
}
// the spray: the level's share of the drops (a single drop comes with that chance)
function spray(E, p, n, ...a) { n *= QL.fx; const k = Math.floor(n) + (Math.random() < n % 1 ? 1 : 0); if (k > 0) E.spray.emit(p, k, ...a); }
let _c = null, _c2 = null, _c3 = null, _v = null;   // (scratch objects, made in build(): THREE comes from the engine)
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
