import { isMuted } from '/penalty/sound.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { makePodiumMTB } from './podium-mtb.js?v=3';
import { helmPrep, helmSet, helmInfo } from './mtb-helmet.js?v=2';   // (2026-12-06: each player's own helmet colour, the same on the phone and the whiteboard)
import { LOW, QL } from '/sports/perf.js?v=4';
// (2026-12-03, Prompt Queue: "a smaller set of textures and models that fits in memory on slow Android phones") a phone loads the "-m" files of the
// riders, the finish arch and the start crag: the same models with only their colour picture at 1024 px (no normal and roughness pictures): a third
// of the download and of the texture memory; tablets, computers and whiteboards keep the full files. Made by Mountain Bike/tools/slimglb.cjs.
const MOB = LOW ? '-m' : '';   /* (2026-12-04: the light files go with the Low graphics level now, not with every phone: Medium and High keep the full pictures) */
// MOUNTAIN BIKE (2026-12-01 night, B1 of 7; the plan: Obsidian Vault/Foxino/Game Making/Mountain Bike Plan.md, Michal's OK 22:28:
// "you have all night work on the MTB game for foxino sports try to imply learning and beauty of nature make it that the answering to
// questions ties up with the game something like snowboard or the paddling").
// "Foxino's Trail Race": ONE sunny summer mountain, top to bottom in about 90 s, in four nature zones: alpine meadow → pine forest → creek and
// waterfall (a wooden bridge) → golden birch valley → the bike-park finish. Marked for the later steps: 6 forks (the trail splits into 3 lanes
// that rejoin: a smooth flow line, a rock garden, a muddy root section; each lane has its own sign for a word), 5 tabletop dirt jumps, and the
// north-shore boardwalk that ends in the big final drop.
// B1 (this file now): the trail, a code bike with Foxino on it, and riding: he rides by himself (no steering between questions), his speed comes
// from the slope, the berms bank the bike, the rollers bob the suspension, he pedals on the flats; a close chase camera plus a few camera-director
// cuts on the scenery; the golden late-afternoon summer look. Reached only with ?bike=1.
// B2 (2026-12-02 night): 12 questions steer the ride. FORKS (6): he rolls to the split and waits; the 3 signs carry the 3 words (the right one on a
// random lane; the lanes look alike until he commits); right = the flow line with a speed burst, wrong = the rock garden or the mud (slower, a
// wobble, never hurt) and the right sign glows. JUMPS (5): the question on the run-in in slow motion that waits; right = a trick that grows with the
// streak (tabletop → no-hander → superman → 360 → backflip → superman 360) with a slow-mo moment at the top; wrong = a small hop and a soft landing.
// The BIG DROP (1): the question in the air, frozen until answered; right = a big stomp and a cheer, wrong = a soft roll-out. Points like the
// Snowboard: 100 + 50 × the streak + a small bonus for a quick answer; only the total shows. While a question is up the clock stops.
// B3 (2026-12-02 night): NATURE. Each zone comes alive (meadow flowers and butterflies, ferns, mushrooms and light rays in the forest, the waterfall's
// mist and splash, falling golden leaves) and 8 animals (Tripo statues, given life in code) for NATURE SPOTTING: the eagle, the deer, the marmot
// and the trout are on the main trail; the owl, the squirrel, the frog and the hedgehog sit beside the FLOW LINE of a fork, so only a right answer
// rides past them. Passing one shows its English word and a short A1 sentence (the helper line in the player's language, Czech now; ?hl=en: none)
// with a soft chime and a short camera look; the results open the NATURE BOOK (8 cards, kept across rides).
// B4: the Tripo riders (rider + fitted bike + 19 clips). B5 (2026-12-02 night): THE RACE. Rob (a steady e-bike), Bruno (strong on the steeps) and
// Holly (fast on the flats, sometimes into the mud) race the same trail with their own pace (no rubber-banding); at each fork each takes the flow
// line or a slow lane by their own chance, rolled once per ride; they freeze while a question is up, so reading never costs a place. The places
// are by the ride clock (it stops during questions). 2 players (the lobby's party): the friend rides as Holly. Results board → the Nature Book.
// B6: the look and sound pass: each zone its own light and haze, zone ambience (birds, a woodpecker, the creek, wind in the leaves), the bike's
// sounds (tyres by speed, freewheel ticks, pedal swishes, whoosh, thump, mud, rocks), the eagle and waterfall camera moments, and a 3D podium in
// the bike park with an orbit round the winner before the results board.
// The trail is described in SPINE coordinates: s = metres along a gentle centre line (the spine), d = metres to its right. The trail itself
// wiggles round the spine (dT(s)), so the ground can be one smooth strip along the spine without folding.

// (2026-12-02, Michal through the Prompt Queue: "MTB: a new multiplayer version with a student side and a teacher side, up to 20 players")
// ?cls=1 (a student's phone in /sports/mtbclass/): the same race, no computer rivals, the rider the student picked, the place in the class from
// the teacher's screen, the start when the teacher presses START. ?cast=1 (the teacher's whiteboard): mtbcast.js draws every phone's rider.
const QS = new URLSearchParams(location.search), CLS = QS.get('cls') === '1' && window.parent !== window, CAST = QS.get('cast') === '1';
// (2026-12-06, Michal: "make new characters slimmer and animated add them to the current ones") four slim class-race riders: Mia the cat, Rico the
// raccoon, Ollie the otter, Penny the panda (Tripo + lanes A-D: same skeleton, same 20 clips, fitted to the bike; only in the class race's picker)
const RIDER_FILES = { fox: 'foxino-ride', rob: 'rob-ride', bear: 'bear-ride', hare: 'hare-ride', cat: 'cat-ride', raccoon: 'raccoon-ride', otter: 'otter-ride', panda: 'panda-ride' };
const MY_RIDER = RIDER_FILES[QS.get('rider')] ? QS.get('rider') : 'fox';
const SKIN_OF = Object.fromEntries(Object.entries(RIDER_FILES).map(([k, f]) => [f, k]));   // (a ride file's skin, for its helmet colours)
let MY_HELM = Math.max(0, Math.min(19, parseInt(QS.get('helm'), 10) || 0));   // (the class host's helmet number for this phone's rider; 0 = the rider's own colour)
const S0 = -60, STEP = 0.5;
// (2026-12-03, Michal through the Prompt Queue: "make each branch section about three times longer, and have the paths split away out of sight")
// each fork grew from 40 m to 112 m (it splits over 14 m, runs apart for 84 m, rejoins over 14 m), and everything after a fork moved down the trail
// by the same 72 m: the numbers below are still written as on the old 955 m trail and moved by SH().
const FLEN = 112, FSPLIT = 14, FEXT = FLEN - 40, FORKS0 = [118, 262, 398, 508, 698, 806];
const SH = (s) => s + FEXT * FORKS0.filter((f) => s > f + 20).length;
const SC = SH(565);                                 // the creek crosses the trail here (the wooden bridge)
const JUMPS = [175, 330, 452, 612, 748].map(SH);            // the 5 tabletops (the lip starts here)
// (2026-12-02, Michal: "make there more unique jumps: wooden structures, over rock, mini rideable mountain") each jump its own kind; the riding
// shape stays the tabletop (so the questions, the tricks and the wrong-answer hop work as before), only what it is made of and what is round it change
const JKIND = ['mountain', 'kicker', 'rock', 'logs', 'bridge'], JNAMES = ['MINI MOUNTAIN', 'WOODEN KICKER', 'ROCK JUMP', 'LOG RAMP', 'THE BRIDGE'];
// (2026-12-06, Michal: "when the player jumps, slow the character down, start the trick in slow motion, display a question ... if not answered in
// time the character falls and respawns at the jump start") a jump's question: the slow-motion trick waits this long (real seconds) for the answer
const preJump = (s) => JUMPS.some((j) => s > j - 13 && s < j + 5) || (s > DROP - 18 && s < DROP);   // (the last ~18 m before a lip (j + 5) or the big drop: the ready position)
const JQ_SECS = 9, JQ_BACK = 22;   // (JQ_BACK: after a fall he starts again this many metres before the lip's foot)
const MNT = { s: JUMPS[0] + 7, rs: 26, rd: 24, h: 4.4 };   // the mini mountain: a round hill the first jump sits on top of (ride up, launch near the summit, land down its back)
const FORKS = FORKS0.map((f, i) => f + FEXT * i);  // the 6 forks (112 m each)
// each fork's three paths, left to right: up and over a rocky hill, through a rock tunnel, through the mud. Any of them can be the right one
// (the right word's path rides fast and smooth; a wrong one loses 1.5-2 s in its obstacle: ZA..ZB metres into the fork)
const LK = [['hill', 'tunnel', 'mud'], ['mud', 'hill', 'tunnel'], ['tunnel', 'mud', 'hill'], ['hill', 'mud', 'tunnel'], ['tunnel', 'hill', 'mud'], ['mud', 'tunnel', 'hill']];
const ZA = 38, ZB = 74, SLOW = 0.7;
const LANE_W = 10.5;                                // the paths' spacing in a fork: far apart, with rock ridges between them
// (2026-12-06 night, Michal: "every path will be the same length ... every path will have one jump, the right one one more jump; choose the right
// one and it speeds you up, you can see it on the screen ... the right one gets two boosts, the wrong one is slowed down two times; at all the
// path decisions") each fork's path has a wooden kicker soon after the split (KX1, on all three); the right word's path has a second one near its
// end (KX2: only on that path, so a phone's own right path and the board's agree: the class race shares one seed). Right = a boost at the answer
// and a second boost off the second kicker's landing; wrong (or too late) = slowed at once and again in the path's obstacle. The paths take the
// same time: in a fork every path moves along the spine's own length.
const KX1 = 19, KX2 = 91, KL = 3.6, KH = 0.85, KW = 3.2;   // (the lips' metres into the fork, the ramp's length, height and width)
function kickY(s, lane) { const fi = forkAt(s); if (fi < 0) return 0; const fx = s - FORKS[fi]; let h = 0;
  for (const kx of [KX1, S.forkFlow && S.forkFlow[fi] === lane ? KX2 : null]) { if (kx == null) continue; const x = fx - (kx - KL); if (x > 0 && x < KL) h = Math.max(h, KH * Math.pow(x / KL, 1.6)); } return h; }
const kickLips = (fi, lane) => (S.forkFlow && S.forkFlow[fi] === lane ? [KX1, KX2] : [KX1]).map((kx) => FORKS[fi] + kx);
const BW0 = SH(852), DROP = SH(897);                // the north-shore boardwalk, and where it ends in the big drop
const FIN = SH(955), STOP = SH(990);                // the finish arch, and where he stops
const SPK = (SH(1220) + 80) / 1300;                 // the spine's control points stretched to the longer trail
// (2026-12-03, Michal: "make the start steep rock so you gather some speed") the start drop: from the gate on the lip the trail falls about
// 15 m down a steep rock face (32 degrees) between crags, then eases into the first S-bends; he leaves it at about 16 m/s
const SD0 = -8, SD1 = 22, RD_V = 16.5;
const ZONES = [
  { id: 'meadow', name: 'ALPINE MEADOW', short: 'MEADOW', s: -1e9, grass: [0x8cc25a, 0xa9cf63], floor: 0x7fb24f },
  { id: 'forest', name: 'PINE FOREST', short: 'PINE FOREST', s: SH(220), grass: [0x5f8f3e, 0x77a048], floor: 0x6b6a3c },
  { id: 'creek', name: 'CREEK AND WATERFALL', short: 'WATERFALL', s: SH(480), grass: [0x5c9a49, 0x79b257], floor: 0x5e8f45 },
  { id: 'birch', name: 'GOLDEN BIRCH VALLEY', short: 'BIRCH VALLEY', s: SH(640), grass: [0xc2ad4a, 0xd8c060], floor: 0xb59a40 },
  { id: 'park', name: 'BIKE PARK', short: 'BIKE PARK', s: SH(850), grass: [0x7fbf52, 0x95cc60], floor: 0x7fb24f },
];
// the slope (grade = metres down per metre along) by place; the trail's height is its integral
const GRADE = [[-60, 0], [SD0, 0], [SD0 + 4, 0.62], [SD1 - 9, 0.62], [SD1, 0.10], [215, 0.10], [235, 0.15], [470, 0.15], [500, 0.09], [538, 0.045], [590, 0.045], [612, 0.11], [640, 0.12], [838, 0.12], [852, 0.03], [905, 0.03], [915, 0.012], [1200, 0.004]].map(([s2, v]) => [SH(s2), v]);
// the mountainside: how the ground rises across the trail (SIDE: m per m to the right) and how much it curves up (RIDGE: a valley; < 0: a ridge)
const SIDE_K = [[-60, 0.07], [200, 0.08], [300, -0.12], [470, -0.2], [640, -0.14], [760, 0.07], [900, 0.03], [1200, 0.02]].map(([s2, v]) => [SH(s2), v]);
const RIDGE_K = [[-60, -0.002], [180, -0.001], [260, 0.005], [470, 0.006], [600, 0.004], [700, 0.0015], [840, 0.0008], [1200, 0.0005]].map(([s2, v]) => [SH(s2), v]);

const S = { phase: 'menu', time: 0, s: -14, v: 0, y: 0, vy: 0, air: false, lane: 1, crank: 0, wheel: 0, steer: 0, lean: 0, pitch: 0, sus: 0, susV: 0, yaw: 0,
  zone: 0, cut: null, cutsDone: new Set(), shotT: 0, chunks: [], bike: null, a: null, land: 0, hintS: 0, laneKind: 'flow', uT: { value: 0 } };
export const _S = S;

// ---------- small maths ----------
const cl = (v, a, b) => Math.max(a, Math.min(b, v));
const sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const pw = (K, s) => { if (s <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (s <= K[i][0]) { const [a, va] = K[i - 1], [b, vb] = K[i], t = (s - a) / (b - a), u = t * t * (3 - 2 * t); return va + (vb - va) * u; } return K[K.length - 1][1]; };
const hh = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
function vn(x, y) { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf), a = hh(xi, yi), b = hh(xi + 1, yi), c = hh(xi, yi + 1), d = hh(xi + 1, yi + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; }
const fbm = (x, y) => vn(x, y) * 0.55 + vn(x * 2.1 + 5.3, y * 2.1 + 9.1) * 0.3 + vn(x * 4.3 + 11.7, y * 4.3 + 3.2) * 0.15;
let rs = 12345; const rnd = () => { rs = (rs * 16807) % 2147483647; return (rs - 1) / 2147483646; };
const win = (s, a, b, ramp) => sstep(a - ramp, a, s) * (1 - sstep(b, b + ramp, s));   // (1 inside [a, b], easing out over ramp metres)

// ---------- the trail: features along s ----------
function forkW(s) { for (const f of FORKS) { const x = s - f; if (x > -0.01 && x < FLEN + 0.01) return x < FSPLIT ? sstep(0, FSPLIT, x) : x < FLEN - FSPLIT ? 1 : 1 - sstep(FLEN - FSPLIT, FLEN, x); } return 0; }
function forkAt(s) { for (let i = 0; i < FORKS.length; i++) { const x = s - FORKS[i]; if (x > -0.01 && x < FLEN + 0.01) return i; } return -1; }
// a fork's hill path: a rocky hump 4 m high that the path goes up and over (d: metres to the spine's right)
function hillH(s, d) { const fi = forkAt(s); if (fi < 0) return 0; const x = s - FORKS[fi], a = ZA - 16, b = ZB + 16; if (x <= a || x >= b) return 0; const e = Math.abs(d - (at(A_.DT, s) + (LK[fi].indexOf('hill') - 1) * LANE_W * forkW(s))); if (e > 6.5) return 0;
  return 4.0 * (0.5 - 0.5 * Math.cos(2 * Math.PI * (x - a) / (b - a))) * (1 - sstep(3.4, 6.5, e)); }
function tabletop(x) { if (x <= 0 || x >= 28) return 0; if (x < 5) return 1.5 * Math.pow(x / 5, 1.7); if (x < 10) return 1.5; return 0.75 * (1 + Math.cos(Math.PI * (x - 10) / 18)); }
function mntH(s, dc) { const r = Math.hypot((s - MNT.s) / MNT.rs, dc / MNT.rd); return r >= 1 ? 0 : MNT.h * 0.5 * (1 + Math.cos(Math.PI * r)); }
// how much of the earth tabletop is taken away under the jumps built of wood or rock (they stand on their own, the ground stays low beneath)
function jumpCut(s, e) { let y = 0; const k = 1 - sstep(3.0, 5.5, e);
  { const x = s - JUMPS[1]; if (x > -1 && x < 29) y += tabletop(x) * k; }   // the wooden kicker: on stilts
  { const x = s - JUMPS[2]; if (x > -1 && x < 12) y += tabletop(x) * (1 - sstep(10.2, 11.4, x)) * k; }   // the rock jump: the rock is the lip and the table
  // (2026-12-15, Michal: "fix this jump": the log ramp keeps its earth: the logs lie set into it, no loose pile)
  { const x = s - JUMPS[4]; if (x > -5.5 && x < 33.5) y += (tabletop(x) + 1.4 * win(x, -2, 30, 2.5)) * (1 - sstep(3.2, 7.5, e)); }   // the bridge: over a ditch
  return y; }
function feat(s) {
  let y = 0; for (const j of JUMPS) y += tabletop(s - j);
  y += rollH(s);
  y -= 3.4 * sstep(DROP - 0.3, DROP + 2.2, s);   // (the big drop: the ground falls away at the end of the boardwalk)
  return y;
}
const wigMask = (s) => { let m = 1; for (const j of JUMPS) m *= 1 - 0.88 * win(s, j - 8, j + 26, 12); m *= 1 - 0.92 * win(s, SC - 14, SC + 14, 12); m *= 1 - 0.9 * win(s, BW0 - 6, DROP + 14, 14); m *= 1 - 0.95 * win(s, -100, SD1 + 2, 14); m *= 1 - 0.85 * win(s, FIN - 30, FIN + 400, 14); for (const f of FORKS) m *= 1 - 0.8 * win(s, f, f + FLEN, 14); return m; };
// (2026-12-03, Michal: "a smooth, flowing dirt pump track: S-bends and linked berm turns, with rhythmic rollers instead of random bumps") the main
// trail swings left and right in one steady rhythm (a berm turn every 36 m), and on every straight between two turns come three rollers, always
// the same size and spacing (the old two overlaid waves and the three roller patches are gone)
const WAVE = 72, WPH = 0.3;
const wig = (s) => wigMask(s) * 5.6 * Math.sin(2 * Math.PI * s / WAVE + WPH);
function rollZone(s) { const m = wigMask(s) * (1 - forkW(s)) * (1 - win(s, -100, SD1 + 18, 8)); if (m < 0.05) return [0, 0]; const k = Math.round((2 * Math.PI * s / WAVE + WPH) / Math.PI), x = s - (k * Math.PI - WPH) * WAVE / (2 * Math.PI); return Math.abs(x) < 5.4 ? [m, x] : [0, 0]; }
function rollH(s) { const [m, x] = rollZone(s); return m ? 0.3 * m * (0.5 - 0.5 * Math.cos(2 * Math.PI * (x + 5.4) / 3.6)) : 0; }
const inRollers = (s) => rollZone(s)[0] > 0.4;

// ---------- sampled arrays along the spine ----------
let N = 0, S1 = 0;
const A_ = {};   // CX, CZ, NX, NZ (right), YS (height of the spine line), SIDE, RIDGE, DT (trail's centre), BANK (tan of the berm's angle)
const ix = (s) => cl((s - S0) / STEP, 0, N - 1.001);
function at(arr, s) { const f = ix(s), i = Math.floor(f), t = f - i; return arr[i] + (arr[i + 1] - arr[i]) * t; }
function buildSpine(THREE) {
  const pts = [[0, -80], [5, 60], [-6, 200], [5, 340], [-5, 480], [6, 620], [-4, 760], [4, 900], [0, 1040], [-2, 1140], [0, 1220]].map(([x, z]) => new THREE.Vector3(x, 0, -80 + (z + 80) * SPK));
  const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal'); const Lc = curve.getLength();
  S1 = S0 + Lc - 2; N = Math.floor((S1 - S0) / STEP) + 1;
  for (const k of ['CX', 'CZ', 'NX', 'NZ', 'YS', 'SIDE', 'RIDGE', 'DT', 'BANK', 'G']) A_[k] = new Float32Array(N);
  const p = new THREE.Vector3(), t = new THREE.Vector3(); let y = 230;
  for (let i = 0; i < N; i++) {
    const s = S0 + i * STEP, u = (s - S0) / Lc; curve.getPointAt(Math.min(1, u), p); curve.getTangentAt(Math.min(1, u), t);
    A_.CX[i] = p.x; A_.CZ[i] = p.z; const l = Math.hypot(t.x, t.z) || 1; A_.NX[i] = -t.z / l; A_.NZ[i] = t.x / l;
    const g = pw(GRADE, s); A_.G[i] = g; if (i) y -= g * STEP; A_.YS[i] = y; A_.SIDE[i] = pw(SIDE_K, s); A_.RIDGE[i] = pw(RIDGE_K, s); A_.DT[i] = wig(s);
  }
  // the berms: from the trail line's own curvature (the outside of each turn is raised), at a design speed of 11 m/s; flat in forks, on jumps, the bridge
  const hd = new Float32Array(N); for (let i = 0; i < N; i++) { const a = Math.max(0, i - 1), b = Math.min(N - 1, i + 1); const xa = A_.CX[a] + A_.NX[a] * A_.DT[a], za = A_.CZ[a] + A_.NZ[a] * A_.DT[a], xb = A_.CX[b] + A_.NX[b] * A_.DT[b], zb = A_.CZ[b] + A_.NZ[b] * A_.DT[b]; hd[i] = Math.atan2(xb - xa, zb - za); }
  const raw = new Float32Array(N); for (let i = 1; i < N - 1; i++) { let dh = hd[i + 1] - hd[i - 1]; if (dh > Math.PI) dh -= 2 * Math.PI; if (dh < -Math.PI) dh += 2 * Math.PI; const s = S0 + i * STEP; raw[i] = cl(121 * (dh / (2 * STEP)) / 9.8, -0.5, 0.5) * (1 - forkW(s)) * wigMask(s); }
  const K = 8; for (let i = 0; i < N; i++) { let sum = 0, n = 0; for (let k = -K; k <= K; k++) { const j = i + k; if (j < 0 || j >= N) continue; sum += raw[j]; n++; } A_.BANK[i] = sum / n; }
}
// the riding lines at s (1, or 3 in a fork) as lateral offsets d
function lines(s, out) { const w = forkW(s), dt = at(A_.DT, s); if (w <= 0.0005) { out.length = 1; out[0] = dt; return out; } out.length = 3; for (let k = 0; k < 3; k++) out[k] = dt + (k - 1) * LANE_W * w; return out; }
const _L = [];
function lineY(s, dl) { return at(A_.YS, s) + at(A_.SIDE, s) * dl + at(A_.RIDGE, s) * soft(dl) + feat(s) + mntH(s, dl - at(A_.DT, s)) + hillH(s, dl); }
const soft = (d) => d * d / (1 + Math.abs(d) / 60);
function nearestLine(s, d) { lines(s, _L); let best = _L[0], bd = Math.abs(d - best); for (let k = 1; k < _L.length; k++) { const e = Math.abs(d - _L[k]); if (e < bd) { bd = e; best = _L[k]; } } return best; }
// the riding surface (a line's height, plus the berm's tilt near it)
function surf(s, d) { const dl = nearestLine(s, d), e = cl(d - dl, -3.6, 3.6); return lineY(s, dl) + at(A_.BANK, s) * e; }
// the ground everywhere: the trail's surface near the lines, the wild mountainside further out
function base(s, d) { const dt = at(A_.DT, s), amp = Math.min(3.2, 0.35 + 0.03 * Math.abs(d - dt)); return at(A_.YS, s) + at(A_.SIDE, s) * d + at(A_.RIDGE, s) * soft(d) + (fbm(s * 0.035, d * 0.035) - 0.5) * 2 * amp + (fbm(s * 0.12 + 40, d * 0.12) - 0.5) * 0.35 + mntH(s, d - dt) + hillH(s, d); }
function creekS(d) { return SC + 2.5 * Math.sin(d / 9); }
function ground(s, d) {
  const dl = nearestLine(s, d), e = Math.abs(d - dl), sr = surf(s, d) - 0.07, b = base(s, d);
  let y = sr + (b - sr) * sstep(2.6, 9.5, e);
  const fw = forkW(s); if (fw > 0.02 && e > 1.4) { lines(s, _L); const k2 = fw * fw * sstep(2.7, 5.0, e); y += d > _L[0] && d < _L[_L.length - 1] ? 3.6 * k2 : 1.8 * k2 * (1 - sstep(8, 14, e)); }   /* (2026-12-03: rock ridges between the three paths, a lower bank outside them: each path in its own corridor, out of sight of the others) */   // (the little islands between the lanes)
  // the creek: a channel across the whole slope; uphill of the trail it falls over a rock step (the waterfall)
  const cw = win(s, SC - 30, SC + 30, 16), wf = sstep(-24.6, -27.4, d) * cw; y += 4.6 * wf;
  const ce = Math.abs(s - creekS(d)); y -= 2.7 * (1 - sstep(3.0, 8.5, ce));
  // the jumps built of wood or rock stand on lower ground
  if (s > JUMPS[1] - 3 && s < JUMPS[4] + 32) y -= jumpCut(s, e);
  // the boardwalk's gully: the ground falls away under the north-shore bridge
  y -= 2.6 * win(s, BW0 + 5, DROP - 3, 6) * (1 - sstep(4, 13, e));
  // the start drop: a craggy rock face on both sides of the smooth slab he rides down (the trail runs in a chute between the crags)
  { const rk = win(s, SD0 + 2, SD1 - 5, 4); if (rk > 0) y += rk * sstep(3.5, 7.5, e) * (1 - sstep(46, 80, e)) * ((fbm(s * 0.19 + 7, d * 0.19) - 0.4) * 5.2 + (vn(s * 0.42 + 3, d * 0.42) - 0.5) * 1.5); }
  // the start and the finish: wide, flat ground
  const st = win(s, -100, SD0 - 2, 5), fi = win(s, FIN - 20, FIN + 400, 12); if (st > 0 || fi > 0) { const flat = surf(s, d) - 0.07; y += (flat - y) * Math.max(st * (1 - sstep(9, 30, e)), fi * (1 - sstep(14, 46, e))); }
  return y;
}
function zoneAt(s) { let z = 0; for (let i = 0; i < ZONES.length; i++) if (s >= ZONES[i].s) z = i; return z; }
function zoneMix(s) { const z = zoneAt(s), n = ZONES[z + 1]; const t = n ? sstep(n.s - 16, n.s + 16, s) : 0, p = ZONES[z - 1], tp = p ? 1 - sstep(ZONES[z].s - 16, ZONES[z].s + 16, s) : 0; return tp > 0 ? [z - 1, z, 1 - tp] : t > 0 ? [z, z + 1, t] : [z, z, 0]; }
// world position of (s, d), and back
function wpos(s, d, out) { out.x = at(A_.CX, s) + at(A_.NX, s) * d; out.z = at(A_.CZ, s) + at(A_.NZ, s) * d; return out; }
function toSD(x, z, hint, span = 220) {   /* (span: how many samples each way from the hint are searched) */
  const i0 = Math.round(ix(hint)); let bi = i0, bd = 1e18;
  for (let i = Math.max(0, i0 - span); i <= Math.min(N - 1, i0 + span); i += 2) { const dx = x - A_.CX[i], dz = z - A_.CZ[i], q = dx * dx + dz * dz; if (q < bd) { bd = q; bi = i; } }
  for (let i = Math.max(0, bi - 2); i <= Math.min(N - 1, bi + 2); i++) { const dx = x - A_.CX[i], dz = z - A_.CZ[i], q = dx * dx + dz * dz; if (q < bd) { bd = q; bi = i; } }
  return { s: S0 + bi * STEP, d: (x - A_.CX[bi]) * A_.NX[bi] + (z - A_.CZ[bi]) * A_.NZ[bi] };
}

// ---------- geometry helpers ----------
let THREE = null;
// bake simple parts into one geometry with vertex colours: parts = [[geometry, matrix, colour]]
function bake(parts) {
  let n = 0; const gs = parts.map(([g, m, c]) => { const q = (g.index ? g.toNonIndexed() : g.clone()); q.applyMatrix4(m); if (!q.attributes.normal) q.computeVertexNormals(); n += q.attributes.position.count; return [q, c]; });
  const P = new Float32Array(n * 3), Nn = new Float32Array(n * 3), C = new Float32Array(n * 3); let o = 0; const col = new THREE.Color();
  for (const [q, c] of gs) { const k = q.attributes.position.count; P.set(q.attributes.position.array, o * 3); Nn.set(q.attributes.normal.array, o * 3); const cc = q.attributes.color; col.set(c);
    for (let i = 0; i < k; i++) { if (cc) { C[(o + i) * 3] = cc.getX(i); C[(o + i) * 3 + 1] = cc.getY(i); C[(o + i) * 3 + 2] = cc.getZ(i); } else { C[(o + i) * 3] = col.r; C[(o + i) * 3 + 1] = col.g; C[(o + i) * 3 + 2] = col.b; } } o += k; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Nn, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.computeBoundingSphere(); return g;
}
const M4 = () => new THREE.Matrix4();
function tube(a, b, r, seg = 8) { const d = new THREE.Vector3().subVectors(b, a), len = d.length(), g = new THREE.CylinderGeometry(r, r, len, seg, 1, true); const m = M4().compose(new THREE.Vector3().addVectors(a, b).multiplyScalar(0.5), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), new THREE.Vector3(1, 1, 1)); return [g, m]; }
function vcolGrad(g, c0, c1, y0, y1) { const P = g.attributes.position, C = new Float32Array(P.count * 3), a = new THREE.Color(c0), b = new THREE.Color(c1), t = new THREE.Color(); for (let i = 0; i < P.count; i++) { t.copy(a).lerp(b, cl((P.getY(i) - y0) / (y1 - y0), 0, 1)); C[i * 3] = t.r; C[i * 3 + 1] = t.g; C[i * 3 + 2] = t.b; } g.setAttribute('color', new THREE.BufferAttribute(C, 3)); return g; }

// ---------- the ground: one strip along the spine, cut into 40 m chunks ----------
const DCOL = (() => { const o = [0, 1.4, 2.8, 4.3, 5.8, 7.4, 9.1, 11, 13.2, 15.6, 18.3, 21.3, 24.5, 26, 27.5, 30.5, 36, 45, 58, 76, 100, 140, 210]; return [...o.slice(1).map((v) => -v).reverse(), ...o]; })();
const CH = 40;
function makeGround(E) {
  const rowS = []; for (let s = S0; s <= S1 - 0.01; s += 2) rowS.push(s); rowS.push(S1 - 0.01);
  const R = rowS.length, C = DCOL.length, P = new Float32Array(R * C * 3), COL = new Float32Array(R * C * 3), w = { x: 0, z: 0 }, c = new THREE.Color(), c2 = new THREE.Color(), dirt = new THREE.Color(0xa47a4e), rock = new THREE.Color(0x8b8274), rockB = new THREE.Color(0xab9f90), sand = new THREE.Color(0xb7a582), mtn = new THREE.Color(), mtnB = new THREE.Color(0x4f86a0), snowC = new THREE.Color(0xf4f7fb);
  for (let r = 0; r < R; r++) for (let k = 0; k < C; k++) { const s = rowS[r], d = DCOL[k], o = (r * C + k) * 3; wpos(s, d, w); P[o] = w.x; P[o + 1] = ground(s, d); P[o + 2] = w.z; }
  // normals over the whole strip (no seams between chunks)
  const NR = new Float32Array(R * C * 3), va = new THREE.Vector3(), vb = new THREE.Vector3(), n = new THREE.Vector3();
  const V = (r, k, out) => { r = cl(r, 0, R - 1); k = cl(k, 0, C - 1); const o = (r * C + k) * 3; return out.set(P[o], P[o + 1], P[o + 2]); };
  const t1 = new THREE.Vector3(), t2 = new THREE.Vector3();
  for (let r = 0; r < R; r++) for (let k = 0; k < C; k++) { V(r + 1, k, va); V(r - 1, k, vb); t1.subVectors(va, vb); V(r, k + 1, va); V(r, k - 1, vb); t2.subVectors(va, vb); n.crossVectors(t1, t2).normalize(); if (n.y < 0) n.negate(); const o = (r * C + k) * 3; NR[o] = n.x; NR[o + 1] = n.y; NR[o + 2] = n.z; }
  // colours: the zone's grass (patchy), dirt near the riding lines, rock on steep ground, sand and pebbles in the creek
  for (let r = 0; r < R; r++) for (let k = 0; k < C; k++) {
    const s = rowS[r], d = DCOL[k], o = (r * C + k) * 3, [za, zb, t] = zoneMix(s), A = ZONES[za], B = ZONES[zb], pn = fbm(s * 0.08, d * 0.08);
    c.set(A.grass[0]).lerp(c2.set(A.grass[1]), pn); if (t > 0) c.lerp(c2.set(B.grass[0]).lerp(new THREE.Color(B.grass[1]), pn), t);
    c.multiplyScalar(0.92 + 0.16 * vn(s * 0.5, d * 0.5));
    const e = Math.abs(d - nearestLine(s, d)); c.lerp(dirt, (1 - sstep(0.5, 1.4, e)) * 0.8);
    const ad = Math.abs(d - at(A_.DT, s)), hRel = P[o + 1] - at(A_.YS, s);
    c.lerp(rock, sstep(0.86, 0.7, NR[o + 1]) * (1 - sstep(35, 60, ad)));
    { const rk = win(s, SD0 + 0.5, SD1 - 4, 3.5) * (1 - sstep(50, 85, ad)); if (rk > 0) c.lerp(c2.set(0x8a8480).lerp(rockB, vn(s * 0.3 + 2, d * 0.3)).multiplyScalar(0.84 + 0.22 * vn(P[o + 1] * 1.3, d * 0.15)), rk * 0.94); }   /* (the start drop: bare rock, lighter and darker bands) */
    c.lerp(mtn.set(0x4f8f6c).lerp(mtnB, sstep(90, 210, ad)), sstep(45, 190, ad) * 0.8);   /* (2026-12-02: the far slopes clear blue-green, not washed-out grey) */
    c.lerp(snowC, sstep(34, 50, hRel) * sstep(60, 130, ad));   /* (snow only on the highest tops) */
    const ce = Math.abs(s - creekS(d)); c.lerp(sand, (1 - sstep(2.5, 5.5, ce)) * win(s, SC - 20, SC + 20, 1));
    COL[o] = c.r; COL[o + 1] = c.g; COL[o + 2] = c.b;
  }
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0, envMapIntensity: 0.25 });
  mat.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;\nfloat mh(vec2 p){ p = fract(p * vec2(0.1031, 0.103)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }')
      .replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb *= 0.93 + 0.1 * mh(floor(vWp.xz * 1.7)) + 0.05 * mh(floor(vWp.xz * 0.37));'); };
  mat.customProgramCacheKey = () => 'mtbground';
  const rowsPer = Math.round(CH / 2);
  for (let r0 = 0; r0 < R - 1; r0 += rowsPer) {
    const r1 = Math.min(R - 1, r0 + rowsPer), nr = r1 - r0 + 1, kA = DCOL.indexOf(-27.5), kB = DCOL.indexOf(27.5), C0 = chunk((rowS[r0] + rowS[r1]) / 2); C0.ground = [];
    for (const [k0, k1, band] of [[0, kA, 'out'], [kA, kB, 'mid'], [kB, C - 1, 'out']]) {
      const nc = k1 - k0 + 1, pos = new Float32Array(nr * nc * 3), nor = new Float32Array(nr * nc * 3), col = new Float32Array(nr * nc * 3), idx = [];
      for (let r = 0; r < nr; r++) for (let k = 0; k < nc; k++) { const src = ((r0 + r) * C + k0 + k) * 3, dst = (r * nc + k) * 3; for (let q = 0; q < 3; q++) { pos[dst + q] = P[src + q]; nor[dst + q] = NR[src + q]; col[dst + q] = COL[src + q]; } }
      for (let r = 0; r < nr - 1; r++) for (let k = 0; k < nc - 1; k++) { const a = r * nc + k, b = a + 1, c3 = a + nc, d3 = c3 + 1; idx.push(a, b, c3, b, d3, c3); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(idx); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, mat); m.receiveShadow = band === 'mid'; m.castShadow = false; m.userData.noCast = true; m.userData.band = band; E.scene.add(m); C0.ground.push(m);
    }
  }
}
// a chunk: everything in 40 m of trail, shown or hidden (and its trees' detail picked) by the camera's distance
function chunk(s) { const i = cl(Math.floor((s - S0) / CH), 0, 99); if (!S.chunks[i]) S.chunks[i] = { s: S0 + (i + 0.5) * CH, ground: null, ribbon: [], near: [], far: [], band: [], grass: [], rocks: [] }; return S.chunks[i]; }

// ---------- the trail's dirt ribbons: smooth, finer than the ground (the jumps' shape, the rollers, the ruts) ----------
const RCOL = [-3.4, -2.3, -1.5, -0.75, 0, 0.75, 1.5, 2.3, 3.4];
function makeRibbons(E) {
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, metalness: 0, envMapIntensity: 0.2, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
  mat.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aCx; varying float vCx; varying vec3 vWp;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.0)).xyz; vCx = aCx;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vCx; varying vec3 vWp;\nfloat rh(vec2 p){ p = fract(p * vec2(0.1031, 0.103)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }')
      .replace('#include <color_fragment>', `#include <color_fragment>
        float rut = smoothstep(0.2, 0.06, abs(abs(vCx) - 0.3));
        diffuseColor.rgb *= (1.0 - 0.12 * rut) * (0.9 + 0.16 * rh(floor(vWp.xz * 6.0))) * (0.95 + 0.08 * rh(floor(vWp.xz * 1.3)));
        diffuseColor.rgb += vec3(0.05, 0.04, 0.02) * step(0.985, rh(floor(vWp.xz * 9.0)));`); };
  mat.customProgramCacheKey = () => 'mtbribbon';
  const dirt = new THREE.Color(0xa87b4f), wet = new THREE.Color(0x5e4330), slab = new THREE.Color(0xa39b90), c = new THREE.Color(), g2 = new THREE.Color(), w = { x: 0, z: 0 };
  // segments: [s0, s1, which lane (-1 = the main line) or the fork]; the bridge and the boardwalk have wooden decks instead
  const segs = []; let s = S0 + 1;
  const cuts = [...FORKS.map((f) => [f, f + FLEN, 'fork']), [SC - 6.6, SC + 6.6, 'deck'], [BW0, DROP + 0.2, 'deck'], [JUMPS[1] - 0.6, JUMPS[1] + 28.6, 'deck'], [JUMPS[2] - 0.4, JUMPS[2] + 11.4, 'deck'], [JUMPS[4] - 4.6, JUMPS[4] + 32.6, 'deck']].sort((a, b) => a[0] - b[0]);
  for (const [a, b, k] of cuts) { if (a > s) segs.push([s, a, -1]); if (k === 'fork') for (let l = 0; l < 3; l++) segs.push([a, b, l, FORKS.indexOf(a)]); s = b; }
  segs.push([s, S1 - 1, -1]);
  for (const [a, b, lane, fi] of segs) {
    for (let c0 = a; c0 < b - 0.01; c0 += CH) {
      const c1 = Math.min(b, c0 + CH), rows = []; for (let q = c0; q < c1 - 0.01; q += 0.8) rows.push(q); rows.push(c1);
      const R = rows.length, C = RCOL.length, P = new Float32Array(R * C * 3), COL = new Float32Array(R * C * 3), CX = new Float32Array(R * C), idx = [];
      const kind = lane >= 0 ? LK[fi][lane] : 'main';
      for (let r = 0; r < R; r++) { const q = rows[r], dl = lane < 0 ? at(A_.DT, q) : at(A_.DT, q) + (lane - 1) * LANE_W * forkW(q), [za, zb, t] = zoneMix(q);
        g2.set(ZONES[za].grass[0]).lerp(c.set(ZONES[zb].grass[0]), t);
        const rk2 = lane < 0 ? win(q, SD0 + 0.5, SD1 - 3, 3) : 0; if (rk2 > 0) g2.lerp(c.set(0x8a8480), rk2);   /* (the start drop: a rock slab, rock at its edges) */
        for (let k = 0; k < C; k++) { const o = (r * C + k), e = RCOL[k], edge = Math.abs(e) > 3; wpos(q, dl + e, w);
          let y = lineY(q, dl) + at(A_.BANK, q) * e + 0.03 - (edge ? 0.3 : 0) - (Math.abs(e) > 2 ? 0.04 : 0);
          P[o * 3] = w.x; P[o * 3 + 1] = y; P[o * 3 + 2] = w.z; CX[o] = e;
          c.copy(dirt); if (rk2 > 0) c.lerp(slab, rk2 * 0.92); if (kind === 'mud') c.lerp(wet, 0.75 * win(q, FORKS[fi] + ZA - 2, FORKS[fi] + ZB + 2, 4)); c.lerp(g2, sstep(0.62, 1.5, Math.abs(e)) * 0.94);
          COL[o * 3] = c.r; COL[o * 3 + 1] = c.g; COL[o * 3 + 2] = c.b; } }
      for (let r = 0; r < R - 1; r++) for (let k = 0; k < C - 1; k++) { const a1 = r * C + k, b1 = a1 + 1, c1_ = a1 + C, d1 = c1_ + 1; idx.push(a1, b1, c1_, b1, d1, c1_); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(COL, 3)); g.setAttribute('aCx', new THREE.BufferAttribute(CX, 1)); g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.userData.noCast = true; m.renderOrder = 1; E.scene.add(m); chunk((c0 + c1) / 2).ribbon.push(m);
    }
  }
}

// ---------- wooden decks: the creek bridge and the north-shore boardwalk; the start ramp, the arches, the fork signs ----------
const WOOD = [0xb07a48, 0x9b6a3e, 0xc08a55];
function deck(E, s0, s1, width, { rails = true, posts = 3 } = {}) {
  const parts = [], w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }, plank = new THREE.BoxGeometry(width, 0.1, 0.44), post = new THREE.CylinderGeometry(0.09, 0.11, 1, 6), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);
  for (let s = s0; s < s1; s += 0.5) { const dl = at(A_.DT, s), y = lineY(s, dl); wpos(s, dl, w); wpos(s + 0.5, dl, w2); const yaw = Math.atan2(w2.x - w.x, w2.z - w.z), y2 = lineY(s + 0.5, at(A_.DT, s + 0.5)), pitch = Math.atan2(y2 - y, 0.5);
    parts.push([plank, M4().compose(new THREE.Vector3(w.x, y - 0.03, w.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(-pitch, yaw, 0, 'YXZ')), new THREE.Vector3(1, 1, 1)), WOOD[Math.floor(hh(s, 3) * 3)]]); }
  for (let s = s0; s <= s1 + 0.01; s += posts) { const dl = at(A_.DT, s), y = lineY(s, dl);
    for (const sd of [-1, 1]) { wpos(s, dl + sd * (width / 2 - 0.08), w); const gy = ground(s, dl + sd * (width / 2 - 0.08)) - 0.3, top = y + (rails ? 0.95 : -0.05), h = top - gy; if (h < 0.1) continue;
      parts.push([post, M4().compose(new THREE.Vector3(w.x, gy + h / 2, w.z), q.identity(), new THREE.Vector3(1, h, 1)), 0x8a5a32]); } }
  if (rails) for (let s = s0; s < s1 - 0.01; s += posts) { const s2 = Math.min(s1, s + posts); for (const sd of [-1, 1]) { const a = new THREE.Vector3(), b = new THREE.Vector3(); wpos(s, at(A_.DT, s) + sd * (width / 2 - 0.08), w); a.set(w.x, lineY(s, at(A_.DT, s)) + 0.95, w.z); wpos(s2, at(A_.DT, s2) + sd * (width / 2 - 0.08), w); b.set(w.x, lineY(s2, at(A_.DT, s2)) + 0.95, w.z); const [g, m] = tube(a, b, 0.055, 6); parts.push([g, m, 0xc59358]); } }
  void Y; const mesh = new THREE.Mesh(bake(parts), S.woodMat); mesh.castShadow = true; mesh.receiveShadow = true; E.scene.add(mesh); chunk((s0 + s1) / 2).rocks.push(mesh); return mesh;
}
// (2026-12-02) the five jumps, each its own: the mini mountain (rocks round its summit), the wooden kicker on stilts, the rock jump (a rock slab
// and a big flat rock to fly over), the log ramp (a stack of logs as the lip), the bridge (a wooden ramp with rails over a ditch)
function lumpyRock(seg = 1) { const g = new THREE.IcosahedronGeometry(1, seg), P = g.attributes.position, C = new Float32Array(P.count * 3), c = new THREE.Color();
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), k = 0.8 + 0.32 * vn(x * 2.3 + 7, z * 2.3 + y * 1.7); P.setXYZ(i, x * k, y * k * 0.72, z * k);
    c.setHex(0x8e8a84).lerp(new THREE.Color(0x6f7a5a), sstep(0.35, 0.8, y) * 0.55).multiplyScalar(0.88 + 0.2 * hh(Math.round(x * 5), Math.round(z * 5 + y * 3))); C.set([c.r, c.g, c.b], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.computeVertexNormals(); return g; }
function makeJumps(E) {
  const w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; S.jRockMat = S.jRockMat || new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.88, metalness: 0, envMapIntensity: 0.3 });
  // 1. the mini mountain: boulders and a little cairn round the summit (the hill itself is in the ground)
  { const rg = lumpyRock(1), parts = []; rs = 4242;
    for (let k = 0; k < 14; k++) { const a = rnd() * 6.28, r = 0.32 + rnd() * 0.5, ss = MNT.s + Math.cos(a) * r * MNT.rs, dc = Math.sin(a) * r * MNT.rd; if (Math.abs(dc) < 4.2) continue; const d = at(A_.DT, ss) + dc, sz = 0.7 + rnd() * 1.3; wpos(ss, d, w);
      parts.push([rg, M4().compose(new THREE.Vector3(w.x, ground(ss, d) - 0.25 * sz, w.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rnd() * 6.28, 0)), new THREE.Vector3(sz * 1.3, sz, sz * 1.1)), null]); }
    const m = new THREE.Mesh(bake(parts), S.jRockMat); m.castShadow = true; m.receiveShadow = true; E.scene.add(m); chunk(MNT.s).rocks.push(m); }
  // 2. the wooden kicker: a plank ramp, table and landing on stilts
  deck(E, JUMPS[1] - 0.6, JUMPS[1] + 28.6, 2.9, { rails: false, posts: 2 });
  // 3. the rock jump: one rock body whose top is the riding surface (the lip and the table), its sides falling to the ground, boulders beside it
  { const j = JUMPS[2], X = [-3.6, -3.0, -2.4, -1.75, -1.1, -0.5, 0, 0.5, 1.1, 1.75, 2.4, 3.0, 3.6], rows = []; for (let q = j - 0.5; q < j + 11.5; q += 0.4) rows.push(q); rows.push(j + 11.6);
    const P = [], C = [], I = [], c = new THREE.Color(), nc = X.length;
    rows.forEach((q, r) => { const dl = at(A_.DT, q), top = lineY(q, dl);
      X.forEach((x, k) => { const ax = Math.abs(x), gy = ground(q, dl + x) - 0.35, bulge = 0.3 * vn(q * 0.9, x * 1.3 + 3) * (1 - sstep(2.9, 3.6, ax)), y = ax <= 1.75 ? top + 0.025 - (ax > 1.1 ? 0.05 : 0) : top + 0.025 + (gy - top) * sstep(1.75, 3.6, ax) + bulge;   /* (flat where he rides, rounded rock shoulders falling to the ground) */
        wpos(q, dl + x * (1 + 0.08 * vn(q * 0.7, x)), w); P.push(w.x, Math.max(gy, y), w.z);
        c.setHex(0x8f8b84).lerp(new THREE.Color(0x6c6a66), 0.5 * vn(q * 1.7, x * 2.1)).lerp(new THREE.Color(0x6f8a4c), ax > 1.75 && ax < 2.8 ? 0.45 * vn(q * 0.6 + 9, x) : 0).multiplyScalar(0.9 + 0.18 * hh(Math.round(q * 3), k)); C.push(c.r, c.g, c.b); }); });
    for (let r = 0; r < rows.length - 1; r++) for (let k = 0; k < nc - 1; k++) { const a = r * nc + k, b = a + 1, c3 = a + nc, d3 = c3 + 1; I.push(a, c3, b, b, c3, d3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); { const n = g.attributes.normal; let up = 0; for (let i = 0; i < n.count; i++) up += n.getY(i); if (up < 0) { const ix2 = g.index.array; for (let i = 0; i < ix2.length; i += 3) { const t = ix2[i + 1]; ix2[i + 1] = ix2[i + 2]; ix2[i + 2] = t; } g.computeVertexNormals(); } }
    g.computeBoundingSphere(); const m = new THREE.Mesh(g, S.jRockMat); m.castShadow = true; m.receiveShadow = true; E.scene.add(m); chunk(j + 5).rocks.push(m);
    const rg = lumpyRock(1), parts = []; rs = 5151; for (let k = 0; k < 7; k++) { const ss = j - 3 + rnd() * 18, sd = rnd() < 0.5 ? -1 : 1, d = at(A_.DT, ss) + sd * (4.2 + rnd() * 3.5), sz = 0.8 + rnd() * 1.6; wpos(ss, d, w);
      parts.push([rg, M4().compose(new THREE.Vector3(w.x, ground(ss, d) - 0.3 * sz, w.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rnd() * 6.28, 0)), new THREE.Vector3(sz * 1.2, sz, sz)), null]); }
    const b2 = new THREE.Mesh(bake(parts), S.jRockMat); b2.castShadow = true; b2.receiveShadow = true; E.scene.add(b2); chunk(j + 5).rocks.push(b2); }
  // 4. the log ramp (2026-12-15 rebuilt): an earth ramp with a row of logs laid across it, each half sunk in the dirt (a corduroy run-in up to
  // the lip), the lip edged by one bigger log, and a long log along each side that follows the ramp's curve, resting on the ground
  { const j = JUMPS[3], parts = [], lg = new THREE.CylinderGeometry(0.16, 0.16, 3.1, 10, 1), big = new THREE.CylinderGeometry(0.22, 0.22, 3.3, 10, 1);
    const lay = (q, geo, r, sink, n) => {   // (each end rests on the dirt where it is: the trail is crowned and banked, a level log would sink at its ends)
      const dl = at(A_.DT, q), L = geo.parameters.height / 2, a = new THREE.Vector3(), b = new THREE.Vector3(); wpos(q, dl - L, w); a.set(w.x, Math.max(ground(q, dl - L), lineY(q, dl) - 0.1) + r - sink, w.z); wpos(q, dl + L, w); b.set(w.x, Math.max(ground(q, dl + L), lineY(q, dl) - 0.1) + r - sink, w.z);
      const mid = a.clone().add(b).multiplyScalar(0.5), cy = Math.max(mid.y, lineY(q, dl) + r - sink); mid.y = cy;
      parts.push([geo, M4().compose(mid, new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()), new THREE.Vector3(1, 1 + 0.06 * hh(n, q), 1)), WOOD[Math.floor(hh(q * 7, n) * 3)]]); };
    let n = 0; for (let q = j + 0.35; q < j + 4.7; q += 0.34) lay(q, lg, 0.16, 0.1, n++);   // (tops 6 cm proud of the dirt: a ribbed run-in, not steps)
    lay(j + 4.95, big, 0.22, 0.12, 99);   // (the lip log)
    for (const sd of [-1, 1]) { const pts = []; for (let q = j - 0.6; q <= j + 5.4; q += 0.5) { const d = at(A_.DT, q) + sd * 1.72; wpos(q, d, w); pts.push(new THREE.Vector3(w.x, Math.max(ground(q, d), lineY(q, at(A_.DT, q)) - 0.25) + 0.1, w.z)); }
      const tg = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.2, 8, false); parts.push([tg, M4(), 0x8a5a32]);
      for (const k of [0, pts.length - 1]) { const cap = new THREE.CircleGeometry(0.2, 8), p = pts[k], o = pts[k === 0 ? 1 : k - 1], dir = new THREE.Vector3().subVectors(p, o).normalize(); parts.push([cap, M4().compose(p, new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), dir), new THREE.Vector3(1, 1, 1)), 0xc9965e]); } }
    const m = new THREE.Mesh(bake(parts), S.woodMat); m.castShadow = true; m.receiveShadow = true; E.scene.add(m); chunk(j + 3).rocks.push(m); }
  // 5. the bridge: a wooden ramp with rails over a ditch
  deck(E, JUMPS[4] - 4.6, JUMPS[4] + 32.6, 3.1, { rails: true, posts: 2.6 });
}
function signTex(text, bg = '#c58a52') {
  const c = document.createElement('canvas'); c.width = 256; c.height = 96; const g = c.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, 256, 96);
  g.fillStyle = 'rgba(80,45,20,.25)'; for (let y = 10; y < 96; y += 22) g.fillRect(0, y, 256, 3);
  g.strokeStyle = '#6b4024'; g.lineWidth = 8; g.strokeRect(4, 4, 248, 88);
  g.textAlign = 'center'; g.textBaseline = 'middle'; let fs = 54, rows = [text];
  for (; fs >= 16; fs -= 2) { g.font = `400 ${fs}px "Lilita One", sans-serif`; if (g.measureText(text).width <= 230) { rows = [text]; break; }
    const ws = text.split(' '); if (ws.length > 1 && fs <= 40) { let best = null; for (let i = 1; i < ws.length; i++) { const a = ws.slice(0, i).join(' '), b = ws.slice(i).join(' '), w = Math.max(g.measureText(a).width, g.measureText(b).width); if (!best || w < best[0]) best = [w, a, b]; } if (best[0] <= 230) { rows = [best[1], best[2]]; break; } } }
  g.font = `400 ${fs}px "Lilita One", sans-serif`; g.fillStyle = '#fff7e6'; g.lineWidth = Math.max(4, fs / 7); g.strokeStyle = '#5a3418';
  rows.forEach((r, i) => { const y = 51 + (i - (rows.length - 1) / 2) * fs * 1.02; g.strokeText(r, 128, y); g.fillText(r, 128, y); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function makeSigns(E) {
  S.signs = [];
  FORKS.forEach((f, fi) => { const s = f + FSPLIT + 5, row = [];
    for (let k = 0; k < 3; k++) { lines(s, _L); const dl = _L[k], w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; wpos(s, dl + 2.3, w); wpos(s + 1, dl + 2.3, w2); const yaw = Math.atan2(w2.x - w.x, w2.z - w.z), gy = ground(s, dl + 2.3);
      const g = new THREE.Group(); g.position.set(w.x, gy, w.z); g.rotation.y = yaw + Math.PI;
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.14, 2.3, 0.14), S.woodMat2); post.position.y = 1.15; post.castShadow = true;
      const board = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.62, 0.08), [S.woodMat2, S.woodMat2, S.woodMat2, S.woodMat2, new THREE.MeshStandardMaterial({ map: signTex('?'), roughness: 0.8 }), S.woodMat2]);
      board.position.set(-0.8, 2.05, 0); board.castShadow = true; g.add(post, board); E.scene.add(g); chunk(s).rocks.push(g);
      row.push({ g, board, k }); }
    S.signs.push(row); });
}
// (2026-12-03) what each fork's three paths are made of (always there, whichever word is right): the hill path's rocks beside it, the rock
// tunnel over its path, the mud path's wet puddles. Nothing stands on a riding line.
function makeForkDress(E) {
  const rockG = new THREE.IcosahedronGeometry(1, 0), rmat = new THREE.MeshStandardMaterial({ color: 0x9a968c, roughness: 0.9, envMapIntensity: 0.3 }), mmat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.14, metalness: 0.08, envMapIntensity: 1.5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
  const w = { x: 0, z: 0 }, m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), sc = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), col = new THREE.Color(); rs = 4242; S.tunnels = [];
  FORKS.forEach((f, fi) => { for (let k = 0; k < 3; k++) { const kind = LK[fi][k], dOf = (s2) => at(A_.DT, s2) + (k - 1) * LANE_W * forkW(s2), mid = f + (ZA + ZB) / 2;
    if (kind === 'hill') {   // rocks up both sides of the hump (1.9 m and more from the line)
      const items = []; for (let s2 = f + ZA - 14; s2 < f + ZB + 14; s2 += 1.9) for (const sd of [-1, 1]) items.push([s2 + rnd(), dOf(s2) + sd * (1.9 + rnd() * 2.6), rnd() * 6.28, 0.3 + rnd() * 0.55]);
      const im = new THREE.InstancedMesh(rockG, rmat, items.length); items.forEach(([s2, d, yaw, scl], i) => { wpos(s2, d, w); q.setFromAxisAngle(Y, yaw); sc.set(scl * 1.2, scl * 0.75, scl); m4.compose(v.set(w.x, ground(s2, d) + scl * 0.15, w.z), q, sc); im.setMatrixAt(i, m4); im.setColorAt(i, col.setHSL(0.09, 0.06, 0.5 + rnd() * 0.25)); });
      im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true; im.receiveShadow = true; E.scene.add(im); chunk(mid).rocks.push(im); }
    else if (kind === 'tunnel') {   // a rock arch 3 m high over the path, between the two ridges
      const a0 = f + ZA + 1, a1 = f + ZB - 1, NS = Math.round((a1 - a0) / 2), NA = 7, P = [], C = [], idx = [];
      for (let r = 0; r <= NS; r++) { const s2 = a0 + (a1 - a0) * r / NS, dl = dOf(s2), y0 = lineY(s2, dl) - 0.4, end = r === 0 || r === NS;
        for (let a = 0; a <= NA; a++) { const an = Math.PI * a / NA, R = (end ? 3.5 : 3.15) + 0.4 * hh(r * 3 + a, fi + k), sh = 0.55 + 0.3 * hh(a, r * 7 + fi); wpos(s2 + (end ? (r ? 0.6 : -0.6) : 0), dl + Math.cos(an) * R, w); P.push(w.x, y0 + Math.sin(an) * R * 1.02, w.z); col.setHSL(0.08, 0.07, sh * 0.62); C.push(col.r, col.g, col.b); } }
      for (let r = 0; r < NS; r++) for (let a = 0; a < NA; a++) { const i0 = r * (NA + 1) + a, i1 = i0 + 1, i2 = i0 + NA + 1, i3 = i2 + 1; idx.push(i0, i2, i1, i1, i2, i3); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, S.vcolMat2); m.castShadow = true; m.receiveShadow = true; m.userData.tunnel = true; E.scene.add(m); chunk(mid).rocks.push(m); S.tunnels.push({ fi, k, a0, a1 }); }
    else {   // the mud: wet dark puddles all along the path's middle stretch
      const parts = []; for (let s2 = f + ZA - 1; s2 < f + ZB + 1; s2 += 1.5 + rnd()) { const d = dOf(s2) + (rnd() - 0.5) * 1.2; wpos(s2, d, w); const c = new THREE.CircleGeometry(1, 10); c.rotateX(-Math.PI / 2);
        parts.push([c, m4.clone().compose(v.set(w.x, surf(s2, d) + 0.04, w.z), q.setFromAxisAngle(Y, rnd() * 6.28), sc.set(0.8 + rnd() * 0.7, 1, 0.5 + rnd() * 0.4)), rnd() < 0.5 ? 0x4a3322 : 0x5a3e28]); }
      const mud = new THREE.Mesh(bake(parts), mmat); mud.receiveShadow = true; mud.userData.noCast = true; E.scene.add(mud); chunk(mid).rocks.push(mud); } } });
}
// the speed lines (a boost) and the dim blue edges (a slow-down), over the picture, under the question card
const SPEED_CSS = `#mtbSpeed{position:fixed;inset:0;z-index:3;pointer-events:none;overflow:hidden}#mtbSpeed i{position:absolute;inset:-30%;opacity:0}
#mtbSpeed i:first-child{background:repeating-conic-gradient(from 3deg at 50% 52%,rgba(255,255,255,0) 0deg 5.2deg,rgba(255,255,255,.78) 5.6deg 6.3deg,rgba(255,255,255,0) 6.7deg 11deg);-webkit-mask:radial-gradient(circle at 50% 52%,transparent 0 30%,#000 62%);mask:radial-gradient(circle at 50% 52%,transparent 0 30%,#000 62%)}
#mtbSpeed i:last-child{background:radial-gradient(circle at 50% 50%,transparent 38%,rgba(30,60,120,.55) 100%)}
#mtbSpeed.go i:first-child{animation:mtbSpd 1.6s ease-out forwards}#mtbSpeed.slow i:last-child{animation:mtbSlw 1.25s ease-out forwards}
@keyframes mtbSpd{0%{opacity:0;transform:scale(1.25) rotate(0deg)}12%{opacity:1}55%{opacity:.85;transform:scale(1) rotate(6deg)}100%{opacity:0;transform:scale(.92) rotate(9deg)}}
@keyframes mtbSlw{0%{opacity:0}15%{opacity:1}100%{opacity:0}}`;
// (2026-12-06 night) the forks' wooden kickers: one instanced mesh (a curved plank ramp with a dark lip edge, sunk into the ground at its foot);
// the first on every path, the second moved onto the right path whenever the fork's right path is known (placeKicks: the phone at the ride's
// start, the board when the teacher's page gives the race's seed)
function makeKickers(E) {
  const prof = []; for (let i = 0; i <= 16; i++) { const x = KL * i / 16; prof.push([x, KH * Math.pow(i / 16, 1.6)]); }
  const sh = new THREE.Shape(); sh.moveTo(0, -0.6); prof.forEach(([x, y]) => sh.lineTo(x, y)); sh.lineTo(KL, -0.6); sh.lineTo(0, -0.6);
  const g = new THREE.ExtrudeGeometry(sh, { depth: KW, bevelEnabled: false, steps: 1 }); g.rotateY(-Math.PI / 2); g.translate(KW / 2, 0, 0);   /* (the profile along +Z, across x) */
  const P = g.attributes.position, C = new Float32Array(P.count * 3), c = new THREE.Color();
  for (let i = 0; i < P.count; i++) { const y = P.getY(i), z = P.getZ(i), top = y > -0.55; c.setHex(z > KL - 0.05 && top ? 0x6b4526 : top ? (Math.floor(z / 0.225 + 0.5) % 2 ? 0xe2ad72 : 0xb07a48) : 0x7a5434); C[i * 3] = c.r; C[i * 3 + 1] = c.g; C[i * 3 + 2] = c.b; }
  g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.computeVertexNormals();
  const im = new THREE.InstancedMesh(g, S.vcolMat, FORKS.length * 4); im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; E.scene.add(im); S.kickIM = im;
  FORKS.forEach((f, fi) => { for (let l = 0; l < 3; l++) kickAt(fi * 4 + l, fi, l, KX1); }); placeKicks();
}
function kickAt(i, fi, lane, kx) {
  const im = S.kickIM, a = FORKS[fi] + kx - KL, b = FORKS[fi] + kx, dOf = (s2) => at(A_.DT, s2) + (lane - 1) * LANE_W * forkW(s2), w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 };
  wpos(a, dOf(a), w); wpos(b, dOf(b), w2); const y0 = lineY(a, dOf(a)), y1 = lineY(b, dOf(b)), yaw = Math.atan2(w2.x - w.x, w2.z - w.z), pitch = Math.atan2(y1 - y0, Math.hypot(w2.x - w.x, w2.z - w.z));
  const m = new THREE.Matrix4().compose(new THREE.Vector3(w.x, y0, w.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(-pitch, yaw, 0, 'YXZ')), new THREE.Vector3(1, 1, 1)); im.setMatrixAt(i, m);
}
function placeKicks() { const im = S.kickIM; if (!im) return; const z = new THREE.Matrix4().makeScale(0, 0, 0);
  FORKS.forEach((f, fi) => { const l = S.forkFlow ? S.forkFlow[fi] : null; if (l == null) im.setMatrixAt(fi * 4 + 3, z); else kickAt(fi * 4 + 3, fi, l, KX2); }); im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); }
// (B5) the Tripo start hut behind the riders, the Tripo finish arch with a FINISH banner (Foxino Sports/MTB/models)
async function makeGates(E) {
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const w = { x: 0, z: 0 };
  const place = (g, s2, d, width, axis, yaw0) => { const sc = g.scene; sc.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(sc), sz = box.getSize(new THREE.Vector3()), k = width / (axis === 'z' ? sz.z : sz.x), c = box.getCenter(new THREE.Vector3());
    sc.scale.setScalar(k); sc.position.set(-c.x * k, -box.min.y * k, -c.z * k); sc.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; const m = o.material; if (m) { m.envMapIntensity = 0.5; if (m.map) m.map.colorSpace = THREE.SRGBColorSpace; } } });
    const root = new THREE.Group(); root.add(sc); const dl = at(A_.DT, s2) + d; wpos(s2, dl, w); root.position.set(w.x, Math.min(ground(s2, dl), lineY(s2, dl)) - 0.05, w.z); root.rotation.y = MOD_.headAt(s2) + yaw0; E.scene.add(root); chunk(s2).rocks.push(root); return { root, h: sz.y * k }; };
  try { const g = await L.loadAsync(`models/mtb/finish-arch${MOB}.glb?v=1`), A = place(g, FIN, 0, 9.5, 'z', Math.PI / 2);
    const bm = E.bannerMaterial('FINISH', '#7b3fd1'); for (const sd of [1, -1]) { const ban = new THREE.Mesh(new THREE.PlaneGeometry(4.3, 0.82), bm); ban.position.set(sd * 0.24, A.h * 0.835, 0); ban.rotation.y = sd * Math.PI / 2; A.root.add(ban); } }   /* (on both faces of the arch's own blank banner) */ catch (e) { console.warn('finish arch', e); }
}
function makeArch(E, s, text, bg) {
  const dl = at(A_.DT, s), w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; wpos(s, dl, w); wpos(s + 1, at(A_.DT, s + 1), w2); const yaw = Math.atan2(w2.x - w.x, w2.z - w.z), y = lineY(s, dl);
  const g = new THREE.Group(); g.position.set(w.x, y, w.z); g.rotation.y = yaw;
  for (const sd of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.22, 4.6, 8), S.woodMat2); p.position.set(sd * 3.4, 2.3, 0); p.castShadow = true; g.add(p); }
  const ban = new THREE.Mesh(new THREE.BoxGeometry(7.4, 1.1, 0.18), [S.woodMat2, S.woodMat2, S.woodMat2, S.woodMat2, E.bannerMaterial(text, bg), E.bannerMaterial(text, bg)]);
  ban.position.y = 4.5; ban.castShadow = true; g.add(ban);
  E.scene.add(g); chunk(s).rocks.push(g); return g;
}
function makeStart(E) {
  // the lift station at the top: a wooden start platform, a hut with a red roof, a little lift pylon with a chair; then the START arch
  const parts = [], w = { x: 0, z: 0 }, s0 = -24, s1 = SD0 - 0.4; const dl0 = at(A_.DT, s0);
  for (let s = s0; s < s1; s += 0.5) { const dl = at(A_.DT, s), y = lineY(s, dl); wpos(s, dl, w); parts.push([new THREE.BoxGeometry(5.8, 0.4, 0.46), M4().makeTranslation(w.x, y - 0.17, w.z), WOOD[Math.floor(hh(s, 7) * 3)]]); }
  void dl0;   /* (2026-12-03: the hut and the lift pylon are gone: a half-circle grandstand of fans stands round the start, see makeCrowds) */
  const mesh = new THREE.Mesh(bake(parts), S.vcolMat); mesh.castShadow = true; mesh.receiveShadow = true; E.scene.add(mesh); chunk(-10).rocks.push(mesh);
  makeArch(E, SD0 - 0.2, 'START', '#2f9e5a');
  makeStartRocks(E);
}
// the rock of the start drop: two tall rock pillars beside the START gate, crags and boulders down both sides of the slab (all beyond the
// tape, clear of the four riders), bunting from the gate to the pillars
function cragRock(seg, seed) { const g = new THREE.IcosahedronGeometry(1, seg), P = g.attributes.position, C = new Float32Array(P.count * 3), c = new THREE.Color(), cuts = []; let r0 = seed * 7919 + 13; const r = () => { r0 = (r0 * 16807) % 2147483647; return (r0 - 1) / 2147483646; };
  for (let k = 0; k < 5 + seg * 2; k++) { const a = r() * 6.283, y = r() * 1.5 - 0.45, l = Math.hypot(1, y); cuts.push([Math.cos(a) / l, y / l, Math.sin(a) / l, 0.5 + r() * 0.34]); }
  for (let i = 0; i < P.count; i++) { let x = P.getX(i), y = P.getY(i), z = P.getZ(i); const k = 0.9 + 0.25 * vn(x * 1.7 + seed * 3.1, z * 1.7 + y * 1.3); x *= k; y *= k; z *= k;
    for (const [nx, ny, nz, o] of cuts) { const dd = x * nx + y * ny + z * nz - o; if (dd > 0) { x -= nx * dd; y -= ny * dd; z -= nz * dd; } }
    P.setXYZ(i, x, y, z); c.setHex(0x8e8a84).lerp(new THREE.Color(0xb3a796), vn(x * 2.1 + seed, y * 3.3)).lerp(new THREE.Color(0x6f7a5a), sstep(0.42, 0.7, y) * 0.5).multiplyScalar(0.84 + 0.24 * hh(Math.round(x * 4 + seed), Math.round(z * 4 + y * 3))); C.set([c.r, c.g, c.b], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.computeVertexNormals(); return g; }
function makeStartRocks(E) {
  const parts = [], w = { x: 0, z: 0 }, q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), e3 = new THREE.Euler(), GS = [cragRock(1, 1), cragRock(1, 2), cragRock(1, 3), cragRock(1, 4)]; rs = 9091; let gi = 0; const G1 = () => GS[gi++ % GS.length];
  const put = (g, s, d, sx, sy, sz, sink = 0.25) => { wpos(s, d, w); q.setFromEuler(e3.set((rnd() - 0.5) * 0.36, rnd() * 6.28, (rnd() - 0.5) * 0.36)); parts.push([g, M4().compose(new THREE.Vector3(w.x, ground(s, d) + sy * 0.8 * (1 - sink) - 0.3, w.z), q, new THREE.Vector3(sx, sy, sz)), 0x8e8a84]); };
  const dt = (s) => at(A_.DT, s);
  for (const sd of [-1, 1]) {
    put(G1(), SD0 - 3.4, dt(SD0) + sd * 9.6, 1.7, 2.3, 1.6, 0.4); put(G1(), SD0 + 2.6, dt(SD0) + sd * 11.2, 2.1, 2.6, 1.9, 0.4);   // small rocks at the feet of the gate's two big pillars (the pillars: makeStartCrags)
    for (let s = SD0 + 3; s < SD1 - 1; s += 3.1) { const scl = 1.1 + rnd() * 1.5, d = dt(s) + sd * (4.6 + scl * 1.2 + rnd() * 2.4); put(G1(), s + rnd() * 1.6, d, scl * 1.15, scl * (1.0 + rnd() * 1.1), scl, 0.35);
      if (rnd() < 0.55) { const sc2 = 1.8 + rnd() * 2.2; put(G1(), s + rnd() * 2, dt(s) + sd * (10.5 + sc2 + rnd() * 7), sc2 * 1.2, sc2 * (0.9 + rnd() * 1.0), sc2, 0.4); } }
    for (let k = 0; k < 3; k++) { const scl = 0.5 + rnd() * 0.9; put(G1(), SD1 + rnd() * 9, dt(SD1 + 4) + sd * (4.6 + scl + rnd() * 4), scl * 1.2, scl * 0.8, scl, 0.3); }   // boulders at the foot
  }
  const mesh = new THREE.Mesh(bake(parts), S.vcolMat); mesh.castShadow = true; mesh.receiveShadow = true; E.scene.add(mesh); chunk(SD0 + 6).rocks.push(mesh);
  // bunting: little flags on two lines from the top of the gate out to the pillars
  { const fl = [], s = SD0 - 0.2, y0 = lineY(s, dt(s)), cols = [0xe94f4f, 0xffc83a, 0x3fa0e0, 0x4cb86a, 0xf07d14], wa = wpos(s, dt(s), { x: 0, z: 0 }), wb = wpos(s + 1, dt(s + 1), { x: 0, z: 0 }), yaw0 = Math.atan2(wb.x - wa.x, wb.z - wa.z);
    for (const sd of [-1, 1]) for (let k = 0; k < 7; k++) { const u = (k + 0.5) / 7, d = dt(s) + sd * (3.5 + u * 2.9), y = y0 + 4.5 + u * 0.4 - 0.5 * Math.sin(Math.PI * u); wpos(s, d, w);
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-0.16, 0, 0, 0.16, 0, 0, 0, -0.42, 0, 0.16, 0, 0, -0.16, 0, 0, 0, -0.42, 0], 3)); g.computeVertexNormals();
      fl.push([g, M4().compose(new THREE.Vector3(w.x, y, w.z), q.setFromAxisAngle(Y, yaw0), new THREE.Vector3(1, 1, 1)), cols[(k + (sd > 0 ? 2 : 0)) % cols.length]]); }
    const bm = new THREE.Mesh(bake(fl), S.vcolMat); bm.userData.noCast = true; E.scene.add(bm); chunk(SD0).rocks.push(bm); }
}
// (2026-12-03, Michal: "work on the start's 3D model, use Tripo for some stuff if you want") the big crags of the start drop: one Tripo rock
// (1,172 triangles, its own painted texture, never shrunk) six times: the two pillars beside the START gate, two on the rock face, two at its foot
// (2026-12-06, Michal: "remake the fan stands ... we are working on MTB") the three grandstands are Blender models now (Claudee RCC, branch
// blender/mtb-stands): the start half-circle, the finish stands and the podium's two stands. One mesh each with vertex colours, drawn with
// S.vcolMat; the Low level loads the lighter -m files. A stand whose file fails falls back to the old wooden boxes.
async function loadStands() {
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder);
  const one = async (n) => { try { const g = await L.loadAsync(`models/mtb/${n}${MOB || n === 'stand-start' ? '-m' : ''}.glb?v=1`);   /* (the start stand: the light file on every level; the full one took the start view over 100k triangles on High) */ let src = null; g.scene.updateMatrixWorld(true); g.scene.traverse((o) => { if (o.isMesh && !src) src = o; }); if (!src || !src.geometry.attributes.color) return null;
    const geo = src.geometry.clone();
    for (const n of ['position', 'normal']) { const a = geo.attributes[n]; if (!a || a.array instanceof Float32Array) continue;   /* (packed files keep positions as whole numbers with the scale on the node: to floats first, or applyMatrix4 writes back into the integers) */
      const f = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) { f[i * 3] = a.getX(i); f[i * 3 + 1] = a.getY(i); f[i * 3 + 2] = a.getZ(i); } geo.setAttribute(n, new THREE.BufferAttribute(f, 3)); }
    geo.applyMatrix4(src.matrixWorld); geo.computeBoundingSphere(); return geo; } catch (e) { console.warn('stand', n, e); return null; } };
  const [start, finish, podium] = await Promise.all(['stand-start', 'stand-finish', 'stand-podium'].map(one)); return { start, finish, podium };
}
// the world yaw that turns a model's +Z along (ds, dd) in the trail's own (s, d) frame at (s, d): measured on the trail itself, so no sign to guess
function yawToward(s, d, ds, dd) { const a = { x: 0, z: 0 }, b = { x: 0, z: 0 }; wpos(s - ds * 0.5, d - dd * 0.5, a); wpos(s + ds * 0.5, d + dd * 0.5, b); return Math.atan2(b.x - a.x, b.z - a.z); }
// a point (x, y, z) of a model placed at (ox, oy, oz) turned by yaw, in the world
function placeLocal(x, y, z, ox, oy, oz, yaw, out = []) { const c = Math.cos(yaw), sn = Math.sin(yaw); out[0] = ox + x * c + z * sn; out[1] = oy + y; out[2] = oz - x * sn + z * c; return out; }
async function makeStartCrags(E) {
  try { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const g = await L.loadAsync(`models/mtb/start-crag${MOB}.glb?v=1`); let src = null; g.scene.updateMatrixWorld(true); g.scene.traverse((o) => { if (o.isMesh && !src) src = o; }); if (!src) return;
    const mat = src.material; if (mat.map) mat.map.colorSpace = THREE.SRGBColorSpace; mat.envMapIntensity = 0.4; mat.roughness = 0.95; mat.metalness = 0;
    const geo = src.geometry.clone(); geo.applyMatrix4(src.matrixWorld); geo.computeBoundingBox(); const bb = geo.boundingBox; geo.translate(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2); const h0 = bb.max.y - bb.min.y;
    const dt = (s) => at(A_.DT, s), w = { x: 0, z: 0 }, m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), sc = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0);
    const spots = [[SD0 - 0.4, dt(SD0) - 7.5, 7.8, 0.4, 1], [SD0 - 0.2, dt(SD0) + 7.6, 7.2, 3.3, 1.05], [SD0 + 10, dt(SD0 + 10) - 10.5, 6.2, 1.9, 1.15], [SD0 + 15, dt(SD0 + 15) + 10.8, 6.6, 5.1, 1.1], [SD1 - 3, dt(SD1 - 3) - 8.6, 4.2, 2.6, 1.2], [SD1 + 2, dt(SD1 + 2) + 8.2, 3.6, 4.4, 1.2]];
    for (let a = 0; a < spots.length; a += 2) { const im = new THREE.InstancedMesh(geo, mat, 2);   /* (in pairs, so the pairs out of the picture are not drawn; no shadow pass for them: the budget) */
      spots.slice(a, a + 2).forEach(([s, d, h, yaw, wide], i) => { wpos(s, d, w); const k = h / h0; m4.compose(v.set(w.x, ground(s, d) - h * 0.1, w.z), q.setFromAxisAngle(Y, yaw), sc.set(k * wide, k, k * wide)); im.setMatrixAt(i, m4); });
      im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = false; im.userData.noCast = true; im.receiveShadow = true; E.scene.add(im); chunk(SD0 + 6).rocks.push(im); }
  } catch (e) { console.warn('start crags', e); }
}
function makeFinish(E) {
  // flags and a fence along the bike park
  const parts = [], w = { x: 0, z: 0 }, cols = [0xff4d6d, 0xffc23a, 0x36d6e0, 0x7b3fd1, 0x2fbf6a];
  for (let s = FIN - 34; s < FIN + 30; s += 4) for (const sd of [-1, 1]) { const dl = at(A_.DT, s) + sd * 5.2; wpos(s, dl, w); const y = ground(s, dl);
    parts.push([new THREE.CylinderGeometry(0.05, 0.05, 3.2, 5), M4().makeTranslation(w.x, y + 1.6, w.z), 0xeeeeee]);
    const f = new THREE.BufferGeometry(); f.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 0, -0.8, 0, 0, -0.4, 0.9 * sd * -1], 3)); f.computeVertexNormals();
    parts.push([f, M4().makeTranslation(w.x, y + 3.15, w.z), cols[Math.floor(hh(s, sd) * cols.length)]]);
    parts.push([new THREE.BoxGeometry(0.08, 0.9, 0.08), M4().makeTranslation(w.x, y + 0.45, w.z), 0xf2f2f2]); }
  const mesh = new THREE.Mesh(bake(parts), S.vcolMat2); mesh.castShadow = true; E.scene.add(mesh); chunk(FIN).rocks.push(mesh);
}

// ---------- (2026-12-03, Michal through the Prompt Queue) fans, course tape and sponsor boards ----------
// "simple spectator fans standing by the trail, very basic and low-poly (a few blocks per person, a bit of colour variety, a light idle bob or
// wave), behind a course tape line strung between small posts; a few sponsor boards (made-up or Foxino brands only); on the steeper sections
// black-and-yellow warning tape along the trail edges instead; a half-circle grandstand of cheering fans round the start; a grandstand at the
// finish". A fan = a body with a raised-arms bar (36 triangles with the head), all fans of a group in two instanced meshes; they bob and wave in
// the vertex shader (no per-frame work).
const FAN_COLS = [0xff4d6d, 0xffc23a, 0x36d6e0, 0x7b3fd1, 0x2fbf6a, 0xff8a3d, 0x4d8dff, 0xf06fd0, 0xffffff, 0xe5483a], FAN_SKIN = [0xf2c9a0, 0xd9a273, 0x8a5a3c, 0xf7dcc0, 0xb9793f, 0xff9a3d];
const SPONSORS = [['FOXINO', '#7b3fd1'], ['FUGIO', '#1d1640'], ["ROB'S BIKES", '#e5483a'], ['GUMMY FISH CO.', '#ff5fa2'], ['FOXINO SPORTS', '#f07d14'], ['PIX PEDALS', '#2f9e5a'], ['HOLLY HOPS', '#3f7fd0'], ['BRUNO HONEY', '#c98a12']];
function crowdPlan() {   // where the fan sections, the sponsor boards and the warning tape go (decided before the trees are planted, so they keep clear)
  const off = (s2, m) => forkAt(s2 - m) < 0 && forkAt(s2 + m) < 0 && forkAt(s2) < 0, noJump = (s2, a, b) => !JUMPS.some((j) => s2 > j - a && s2 < j + b);
  const fans = [], boards = [], steep = []; let lastF = -1e9, lastB = -1e9, nb = 0;
  for (let s2 = 44; s2 < FIN - 60; s2 += 4) { if (!off(s2, 9) || !noJump(s2, 12, 40) || Math.abs(s2 - SC) < 30 || s2 > BW0 - 16) continue; const g = at(A_.G, s2);
    if (s2 - lastF > 120 && s2 - lastB > 20) { fans.push(s2); lastF = s2; continue; }
    if (g < 0.14 && s2 - lastB > 36 && s2 - lastF > 14) { boards.push({ s: s2, sd: nb % 2 ? 1 : -1, i: nb++ }); lastB = s2; } }
  for (let s2 = SD0 + 2; s2 < BW0 - 6; s2 += 4) if (at(A_.G, s2 + 2) >= 0.14 && off(s2 + 2, 2) && noJump(s2 + 2, 4, 32) && Math.abs(s2 + 2 - SC) > 12 && !fans.some((f) => Math.abs(f - s2 - 2) < 11)) steep.push(s2);
  return { fans, boards, steep };
}
async function makeCrowds(E) {
  const ST = S.stands = await loadStands();
  const P2 = S.crowd, w = { x: 0, z: 0 }, m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1), col = new THREE.Color();
  const bodyG = bake([[new THREE.BoxGeometry(0.42, 0.62, 0.26), M4().makeTranslation(0, 0.31, 0), 0xffffff], [new THREE.BoxGeometry(0.7, 0.11, 0.11), M4().makeTranslation(0, 0.9, 0), 0xffffff]]), headG = new THREE.BoxGeometry(0.3, 0.3, 0.3); headG.translate(0, 0.79, 0);
  const fanMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, envMapIntensity: 0.3 }), headMat = new THREE.MeshStandardMaterial({ roughness: 0.8, envMapIntensity: 0.3 });
  for (const m of [fanMat, headMat]) { m.onBeforeCompile = (sh) => { sh.uniforms.uT = S.uT; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace('#include <begin_vertex>', `#include <begin_vertex>
    #ifdef USE_INSTANCING
    { float ph = instanceMatrix[3][0] * 1.7 + instanceMatrix[3][2] * 1.3; transformed.y += abs(sin(uT * 4.6 + ph)) * 0.15 + step(0.84, position.y) * step(position.y, 0.97) * (0.5 + 0.5 * sin(uT * 2.3 + ph * 2.0)) * 0.34; }
    #endif`); }; m.customProgramCacheKey = () => 'mtbfan'; }
  // a group of fans from world spots [x, y, z, yaw]
  const fans = (spots, sKey) => { if (!spots.length) return; const body = new THREE.InstancedMesh(bodyG, fanMat, spots.length), head = new THREE.InstancedMesh(headG, headMat, spots.length);
    spots.forEach(([x, y, z, yaw], i) => { m4.compose(v.set(x, y, z), q.setFromAxisAngle(Y, yaw), one); body.setMatrixAt(i, m4); head.setMatrixAt(i, m4); body.setColorAt(i, col.setHex(FAN_COLS[Math.floor(hh(x * 3.1, z * 1.7) * FAN_COLS.length)])); head.setColorAt(i, col.setHex(FAN_SKIN[Math.floor(hh(z * 2.3, x * 5.1) * FAN_SKIN.length)])); });
    for (const im of [body, head]) { im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true; im.computeBoundingSphere(); im.receiveShadow = true; im.userData.noCast = true; E.scene.add(im); chunk(sKey).rocks.push(im); } };
  const tapeTex = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 16; const g = c.getContext('2d'); g.fillStyle = '#ffd21f'; g.fillRect(0, 0, 64, 16); g.fillStyle = '#1b1b1f'; for (let k = -1; k < 5; k++) { g.beginPath(); g.moveTo(k * 16, 16); g.lineTo(k * 16 + 8, 16); g.lineTo(k * 16 + 16, 0); g.lineTo(k * 16 + 8, 0); g.fill(); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; return t; })();
  const tapeMat = new THREE.MeshStandardMaterial({ map: tapeTex, roughness: 0.6, side: THREE.DoubleSide }), postG = new THREE.BoxGeometry(0.09, 1.0, 0.09);
  // tape along one side of the trail from sa to sb at e metres from the line: posts every `step`, the tape strip between them (uv: one stripe pair per metre)
  const tapeRun = (sa, sb, e, step = 3.5) => { const Pp = [], U = [], idx = [], posts = []; let n = 0;
    for (let s2 = sa; s2 <= sb + 0.01; s2 += step) { const d = at(A_.DT, s2) + e; wpos(s2, d, w); const y = ground(s2, d); posts.push([postG, M4().makeTranslation(w.x, y + 0.5, w.z), 0xe9e4d8]); Pp.push(w.x, y + 0.93, w.z, w.x, y + 0.79, w.z); U.push((s2 - sa) / 1.1, 1, (s2 - sa) / 1.1, 0); if (n) { const a = (n - 1) * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } n++; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(Pp, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(idx); g.computeVertexNormals(); const t = new THREE.Mesh(g, tapeMat); t.userData.noCast = true; E.scene.add(t);
    const pm = new THREE.Mesh(bake(posts), S.vcolMat); pm.userData.noCast = true; E.scene.add(pm); const C = chunk((sa + sb) / 2); C.rocks.push(t, pm); };
  const facing = (s2, sd) => MOD_.headAt(s2) - sd * Math.PI / 2;   // (a fan on side sd looks across at the trail)
  // 1. fan sections by the trail: both sides, two rows behind the tape
  for (const s0 of P2.fans) { const spots = []; for (const sd of [-1, 1]) { tapeRun(s0 - 7, s0 + 7, sd * 3.9); for (let r = 0; r < 2; r++) for (let k = 0; k < 7; k++) { const s2 = s0 - 5.4 + k * 1.8 + r * 0.8 + (hh(k, s0 + r) - 0.5) * 0.5, d = at(A_.DT, s2) + sd * (4.8 + r * 1.0); wpos(s2, d, w); spots.push([w.x, ground(s2, d) + r * 0.12, w.z, facing(s2, sd) + (hh(s2, k) - 0.5) * 0.5]); } } fans(spots, s0); }
  // 2. sponsor boards on the gentler parts (two posts and a board, turned a little towards the riders coming down)
  for (const b of P2.boards) { const [text, bg] = SPONSORS[b.i % SPONSORS.length], d = at(A_.DT, b.s) + b.sd * 4.5; wpos(b.s, d, w); const g = new THREE.Group(), y = ground(b.s, d); g.position.set(w.x, y, w.z); g.rotation.y = MOD_.headAt(b.s) + Math.PI + b.sd * 0.55;
    const bm = E.bannerMaterial(text, bg), board = new THREE.Mesh(new THREE.BoxGeometry(2.7, 0.9, 0.08), [S.woodMat2, S.woodMat2, S.woodMat2, S.woodMat2, bm, bm]); board.position.y = 1.25; board.castShadow = true; g.add(board);
    for (const sx of [-1, 1]) { const pst = new THREE.Mesh(new THREE.BoxGeometry(0.1, 1.3, 0.1), S.woodMat2); pst.position.set(sx * 1.2, 0.6, 0); g.add(pst); } E.scene.add(g); chunk(b.s).rocks.push(g); }
  // 3. black-and-yellow tape along both edges of the steep parts
  { let a = null, prev = null; const flush = () => { if (a != null && prev - a >= 8) for (const sd of [-1, 1]) for (let c0 = a; c0 < prev; c0 += 40) tapeRun(c0, Math.min(prev, c0 + 40), sd * 3.8, 4); a = null; };
    for (const s2 of P2.steep) { if (a == null) a = s2; else if (s2 - prev > 4.5) { flush(); a = s2; } prev = s2 + 4; } flush(); }
  // 4. the start: a half-circle grandstand of three tiers round the back of the start, open where the trail goes out
  if (ST.start) {   // (the Blender stand: origin = the circle's centre on the ground, open towards +Z = down the trail; tiers r 9.6/10.65/11.7, tops 0.45/0.95/1.45)
    const sc0 = -17, dc = at(A_.DT, sc0), spots = [], TH = [0.45, 0.95, 1.45], A0 = 58 * Math.PI / 180, A1 = 2 * Math.PI - A0; wpos(sc0, dc, w);
    const ox = w.x, oz = w.z, oy = ground(sc0, dc), yaw = yawToward(sc0, dc, 1, 0), m = new THREE.Mesh(ST.start, S.vcolMat), pt = [];
    m.position.set(ox, oy, oz); m.rotation.y = yaw; m.receiveShadow = true; m.userData.noCast = true; E.scene.add(m); chunk(sc0).rocks.push(m);
    TH.forEach((th, t) => { const r = 9.6 + t * 1.05, n = Math.floor(r * (A1 - A0) / 1.5);
      for (let k = 0; k < n; k++) { const a = A0 + (A1 - A0) * (k + 0.5) / n; placeLocal(Math.sin(a) * r, th, Math.cos(a) * r, ox, oy, oz, yaw, pt); spots.push([pt[0], pt[1], pt[2], Math.atan2(ox - pt[0], oz - pt[2])]); } });
    fans(spots, sc0); }
  else { const sc0 = -17, dc = at(A_.DT, sc0), spots = [], parts = [], TH = [0.45, 0.95, 1.45], A0 = 58 * Math.PI / 180, A1 = 2 * Math.PI - A0;
    TH.forEach((th, t) => { const r = 9.6 + t * 1.05, n = Math.floor(r * (A1 - A0) / 1.5), NS = 16;
      for (let k = 0; k < NS; k++) { const a = A0 + (A1 - A0) * (k + 0.5) / NS, s2 = sc0 + Math.cos(a) * r, d = dc + Math.sin(a) * r; wpos(s2, d, w); const gy = ground(s2, d), seg = r * (A1 - A0) / NS + 0.1;
        parts.push([new THREE.BoxGeometry(seg, th + 0.6, 1.05), M4().compose(new THREE.Vector3(w.x, gy + (th - 0.6) / 2, w.z), new THREE.Quaternion().setFromAxisAngle(Y, MOD_.headAt(sc0) - a + Math.PI), one), WOOD[(k + t) % 3]]); }
      for (let k = 0; k < n; k++) { const a = A0 + (A1 - A0) * (k + 0.5) / n, s2 = sc0 + Math.cos(a) * r, d = dc + Math.sin(a) * r; wpos(s2, d, w); spots.push([w.x, ground(s2, d) + th, w.z, MOD_.headAt(sc0) - a + Math.PI / 2 + Math.PI]); } });
    const m = new THREE.Mesh(bake(parts), S.vcolMat); m.receiveShadow = true; m.userData.noCast = true; E.scene.add(m); chunk(sc0).rocks.push(m); fans(spots, sc0); }
  // 5. the finish: a three-tier grandstand on each side of the line
  if (ST.finish) {   // (the Blender stand, one each side: origin on the ground under the front centre, front +Z towards the trail, 7.5 m from the line; tiers 1 m deep, tops 0.45/0.95/1.45)
    const spots = [], sm = FIN - 4, pt = [];
    for (const sd of [-1, 1]) { const d0 = at(A_.DT, sm) + sd * 7.5; wpos(sm, d0, w); const ox = w.x, oz = w.z, oy = ground(sm, d0), yaw = yawToward(sm, d0, 0, -sd), m = new THREE.Mesh(ST.finish, S.vcolMat);
      m.position.set(ox, oy, oz); m.rotation.y = yaw; m.receiveShadow = true; m.userData.noCast = true; E.scene.add(m); chunk(sm).rocks.push(m);
      for (let t = 0; t < 3; t++) for (let k = 0; k < 10; k++) { placeLocal(k * 1.1 - 4.95, 0.45 + t * 0.5, -0.5 - t, ox, oy, oz, yaw, pt); spots.push([pt[0], pt[1], pt[2], yaw]); } }
    fans(spots, sm); }
  else { const spots = [], parts = []; for (const sd of [-1, 1]) for (let t = 0; t < 3; t++) { const e = sd * (8.0 + t * 1.0), th = 0.45 + t * 0.5, sa = FIN - 9.5, sb = FIN + 1.5, sm = (sa + sb) / 2, d = at(A_.DT, sm) + e; wpos(sm, d, w);
      parts.push([new THREE.BoxGeometry(1.0, th + 0.6, sb - sa), M4().compose(new THREE.Vector3(w.x, ground(sm, d) + (th - 0.6) / 2, w.z), new THREE.Quaternion().setFromAxisAngle(Y, MOD_.headAt(sm)), one), WOOD[t % 3]]);
      for (let k = 0; k < 10; k++) { const s2 = sa + 0.6 + k * 1.1, d2 = at(A_.DT, s2) + e; wpos(s2, d2, w); spots.push([w.x, ground(sm, d) + th, w.z, facing(s2, sd)]); } }
    const m = new THREE.Mesh(bake(parts), S.vcolMat); m.receiveShadow = true; m.userData.noCast = true; E.scene.add(m); chunk(FIN - 4).rocks.push(m); fans(spots, FIN - 4); }
}

// ---------- the creek: water down the channel (it falls over the rock step: the waterfall), mist at its foot ----------
function makeCreek(E) {
  const rows = []; for (let d = -120; d <= 120; d += 0.8) rows.push(d);
  const P = [], UV = [], ST = [], idx = [], w = { x: 0, z: 0 };
  rows.forEach((d, r) => { const sc = creekS(d), hw = 3.1 + (d < -19 && d > -24.5 ? 1.8 : 0), bed = ground(sc, d) + 0.42, bedU = ground(creekS(d - 0.8), d - 0.8) + 0.42;
    const steep = cl((bedU - bed) / 0.8 / 1.2, 0, 1);
    for (const e of [-hw, 0, hw]) { wpos(sc + e, d, w); P.push(w.x, Math.max(bed, ground(sc + e, d) - 0.25 + (e ? 0 : 0)), w.z); UV.push(e / hw, d * 0.12); ST.push(steep); } });
  for (let r = 0; r < rows.length - 1; r++) for (let k = 0; k < 2; k++) { const a = r * 3 + k, b = a + 1, c = a + 3, d = c + 1; idx.push(a, c, b, b, c, d); }
  // the water's surface is flat across: each row at its bed height
  for (let r = 0; r < rows.length; r++) { const y = P[(r * 3 + 1) * 3 + 1]; for (let k = 0; k < 3; k++) P[(r * 3 + k) * 3 + 1] = y; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2)); g.setAttribute('aSteep', new THREE.Float32BufferAttribute(ST, 1)); g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
  const m = new THREE.MeshStandardMaterial({ color: 0x5fb6cf, roughness: 0.12, metalness: 0.0, transparent: true, opacity: 0.88, envMapIntensity: 1.3 });
  m.onBeforeCompile = (sh) => { sh.uniforms.uT = S.uT;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aSteep; varying float vSt; varying vec2 vU;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvSt = aSteep; vU = uv;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uT; varying float vSt; varying vec2 vU;\nfloat wh(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }\nfloat wn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(wh(i), wh(i+vec2(1,0)), f.x), mix(wh(i+vec2(0,1)), wh(i+vec2(1,1)), f.x), f.y); }')
      .replace('#include <color_fragment>', `#include <color_fragment>
        float sp = 1.0 + vSt * 5.0; vec2 q = vec2(vU.x * 3.0, vU.y * 2.0 + uT * 0.9 * sp);
        float streak = smoothstep(0.62, 0.9, wn(q * vec2(1.0, 0.6)) * 0.7 + wn(q * 2.3) * 0.4);
        float edge = smoothstep(0.7, 1.0, abs(vU.x));
        float foam = clamp(streak * (0.35 + vSt) + edge * 0.5 + vSt * 0.75, 0.0, 1.0);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.93, 0.97, 1.0), foam); diffuseColor.a = mix(diffuseColor.a, 0.96, vSt);`); };
  m.customProgramCacheKey = () => 'mtbwater';
  const mesh = new THREE.Mesh(g, m); mesh.receiveShadow = true; mesh.renderOrder = 2; E.scene.add(mesh); chunk(SC).rocks.push(mesh); S.water = mesh;
  // the waterfall's foot (for the mist)
  wpos(creekS(-23), -23, w); S.fallFoot = new THREE.Vector3(w.x, ground(creekS(-23), -23) + 0.6, w.z);
}

// ---------- nature: trees (detailed near the trail, simpler far away), rocks, grass, flowers ----------
// (2026-12-03, Michal: "make the trees low poly, all of them") every tree is flat-faceted now (the tree material has flat shading) and built of few,
// big faces: cones of 5–6 sides with an uneven rim, each tier turned a little; trunks of 5 sides; the far versions are faceted the same way
function lpCone(r, h, sides, seed) { const g = new THREE.ConeGeometry(r, h, sides, 1, true), P = g.attributes.position;
  for (let i = 0; i < P.count; i++) { const y = P.getY(i); if (y < 0) { const a = ((Math.round(Math.atan2(P.getX(i), P.getZ(i)) * sides / (2 * Math.PI)) % sides) + sides) % sides, k = 0.86 + 0.3 * hh(a + 0.5, seed), dy = (hh(a + 2.5, seed + 3) - 0.5) * h * 0.14; P.setXYZ(i, P.getX(i) * k, y + dy, P.getZ(i) * k); } }
  g.rotateY(hh(seed, 7.7) * 6.283); return g; }
function treeGeos() {
  // pine: three stacked cones on a trunk (detailed) / one cone (far); birch: a white trunk with dark marks and golden blobs; a round leafy tree
  const pine = bake([[vcolGrad(new THREE.CylinderGeometry(0.14, 0.22, 1.6, 5, 1, true), 0x5a3a24, 0x6e4a2c, 0, 1.6), M4().makeTranslation(0, 0.8, 0)],
    [vcolGrad(lpCone(1.8, 2.7, 6, 1), 0x2e5a2c, 0x4f8a3f, -1.3, 1.3), M4().makeTranslation(0, 2.6, 0)],
    [vcolGrad(lpCone(1.35, 2.4, 6, 2), 0x356634, 0x5a9846, -1.15, 1.15), M4().makeTranslation(0.06, 3.9, -0.04)],
    [vcolGrad(lpCone(0.9, 2.1, 5, 3), 0x3d7038, 0x67a44e, -1, 1), M4().makeTranslation(-0.04, 5.1, 0.05)]]);
  const pineFar = bake([[vcolGrad(lpCone(1.6, 5.6, 5, 4), 0x2c5530, 0x5a9446, -2.8, 2.8), M4().makeTranslation(0, 3.3, 0)]]);
  const bt = vcolGrad(new THREE.CylinderGeometry(0.11, 0.15, 3.4, 5, 2, true), 0xf2efe6, 0xffffff, 0, 3.4); { const P = bt.attributes.position, C = bt.attributes.color; for (let i = 0; i < P.count; i++) if (hh(Math.round(P.getY(i) * 3), Math.round(Math.atan2(P.getX(i), P.getZ(i)) * 2)) > 0.62) C.setXYZ(i, 0.25, 0.24, 0.22); }
  const blob = (r, x, y, z, c0, c1) => [vcolGrad(new THREE.IcosahedronGeometry(r, 0), c0, c1, -r, r), M4().makeTranslation(x, y, z)];
  const birch = bake([[bt, M4().makeTranslation(0, 1.7, 0)], blob(1.2, 0, 3.75, 0, 0xc78a1f, 0xf5c542), blob(0.9, 0.7, 3.2, 0.3, 0xc98c22, 0xf7cd52), blob(0.85, -0.55, 3.4, -0.4, 0xbf8420, 0xf0bc3c)]);
  const birchFar = bake([[vcolGrad(new THREE.CylinderGeometry(0.12, 0.15, 3, 3, 1, true), 0xf0ede4, 0xffffff, 0, 3), M4().makeTranslation(0, 1.5, 0)], [vcolGrad(new THREE.OctahedronGeometry(1.45, 0), 0xc78a1f, 0xf5c542, -1.4, 1.4), M4().compose(new THREE.Vector3(0, 3.8, 0), new THREE.Quaternion(), new THREE.Vector3(1, 1.15, 1))]]);
  const leafy = bake([[vcolGrad(new THREE.CylinderGeometry(0.16, 0.26, 2.2, 5, 1, true), 0x5a3a24, 0x6e4a2c, 0, 2.2), M4().makeTranslation(0, 1.1, 0)], blob(1.5, 0, 3.0, 0, 0x3f7a35, 0x7fb850), blob(1.05, 0.95, 2.6, 0.4, 0x447f38, 0x86bf55), blob(1.0, -0.85, 2.75, -0.3, 0x3a7232, 0x7ab24c)]);
  const leafyFar = bake([[vcolGrad(new THREE.OctahedronGeometry(1.8, 0), 0x3f7a35, 0x7fb850, -1.8, 1.8), M4().makeTranslation(0, 2.9, 0)]]);
  // (2026-12-02, Michal through the Prompt Queue: "make the forest taller: mostly bare trunks, the leaves only at the very top, well above the rider;
  // a few small broken branch stubs around the rider's height; fewer, lighter trees") two tall conifers, used again and again: a gently bent trunk with
  // bark streaks and a root flare, 4–5 broken stubs (three of them at 1.6–3.3 m), the crown from 13–17 m up; each with a ~20-triangle far version
  const tallTree = (H, cb, bend, seed) => {
    // (2026-12-04, Michal: "make the tall trees less detailed") the near version is now about 40 triangles instead of about 105: a 4-sided trunk in two
    // pieces (was 5-sided in three), a 4-sided root flare, two broken stubs at the rider's height (were five), and the crown as two big cones (were four)
    const tr = new THREE.CylinderGeometry(0.2, 0.38, H, 4, 2, true); tr.translate(0, H / 2, 0);
    { const P = tr.attributes.position, C = new Float32Array(P.count * 3), c = new THREE.Color(), a = new THREE.Color(0x40322a), b = new THREE.Color(0x8a6e52);
      for (let i = 0; i < P.count; i++) { const y = P.getY(i), u = y / H; P.setX(i, P.getX(i) + bend * u * u); const col = Math.round(Math.atan2(P.getX(i), P.getZ(i)) * 1.15);
        c.copy(a).lerp(b, Math.min(1, u * 1.6)).multiplyScalar(0.82 + 0.3 * hh(col, seed)); C.set([c.r, c.g, c.b], i * 3); } tr.setAttribute('color', new THREE.BufferAttribute(C, 3)); tr.computeVertexNormals(); }
    const flare = vcolGrad(new THREE.CylinderGeometry(0.36, 0.66, 0.9, 4, 1, true), 0x35231a, 0x4a3222, 0, 0.9);
    const stub = (y, ang, len, up) => { const g = vcolGrad(new THREE.ConeGeometry(0.1, len, 3, 1, true), 0x5b4532, 0xb39a7a, -len / 2, len / 2); const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ang, -Math.PI / 2 + up, 'YXZ')); const u = y / H, r = 0.36 - 0.16 * u;
      return [g, M4().compose(new THREE.Vector3(Math.cos(ang) * (r + len * 0.42) + bend * u * u, y, -Math.sin(ang) * (r + len * 0.42)), q, new THREE.Vector3(1, 1, 1))]; };
    const crown = (r, h, y, c0, c1) => [vcolGrad(lpCone(r, h, r > 1 ? 6 : 5, seed + y), c0, c1, -h / 2, h / 2), M4().makeTranslation(bend + (hh(y, seed) - 0.5) * 0.25, y, (hh(y + 1, seed) - 0.5) * 0.25)];
    const near = bake([[tr, M4()], [flare, M4().makeTranslation(0, 0.45, 0)],
      stub(2.0, seed, 0.9, 0.3), stub(3.2, seed + 3.1, 0.8, 0.25),
      crown(2.9, 6.4, cb + 2.9, 0x24492a, 0x4c8640), crown(1.7, 5.2, cb + 7.2, 0x336236, 0x6aa852)]);
    const far = bake([[vcolGrad(new THREE.CylinderGeometry(0.2, 0.4, cb + 2, 4, 1, true), 0x3f2a1c, 0x6e4e34, 0, cb + 2), M4().makeTranslation(bend * 0.3, (cb + 2) / 2, 0)],
      [vcolGrad(lpCone(2.8, H - cb + 1, 5, seed + 9), 0x264b2b, 0x5a9446, -(H - cb) / 2, (H - cb) / 2), M4().makeTranslation(bend, cb + (H - cb + 1) / 2, 0)]]);
    return [near, far]; };
  return { pine: [pine, pineFar], birch: [birch, birchFar], leafy: [leafy, leafyFar], tallA: tallTree(22, 13, 0.35, 1.3), tallB: tallTree(27, 17, -0.5, 4.7) };
}
function grassGeo() {
  const P = [], C = [], c0 = new THREE.Color(0x4d7a2e), c1 = new THREE.Color(0xc7e07a), t = new THREE.Color();
  for (let b = 0; b < 5; b++) { const a = b / 5 * Math.PI * 2 + 0.4, r = 0.06, h = 0.32 + 0.1 * (b % 2), lx = Math.cos(a), lz = Math.sin(a), tx = lx * 0.12, tz = lz * 0.12;
    P.push(lx * r - lz * 0.035, 0, lz * r + lx * 0.035, lx * r + lz * 0.035, 0, lz * r - lx * 0.035, lx * r + tx, h, lz * r + tz);
    for (const k of [0, 0, 1]) { t.copy(c0).lerp(c1, k); C.push(t.r, t.g, t.b); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.computeVertexNormals();
  const n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0);   // (lit like the ground under it: no dark backsides)
  return g;
}
function fernGeo() {   // a fan of 7 arching fronds (14 triangles), lit from above like the ground
  const P = [], C = [], c0 = new THREE.Color(0x2f5a22), c1 = new THREE.Color(0x7fb24a), t = new THREE.Color();
  for (let f = 0; f < 7; f++) { const a = f / 7 * Math.PI * 2 + 0.3, L = 0.55 + 0.15 * (f % 2), ca = Math.cos(a), sa = Math.sin(a), w = 0.09, px = -sa * w, pz = ca * w;
    const mx = ca * L * 0.5, mz = sa * L * 0.5, my = 0.32, tx = ca * L, tz = sa * L, ty = 0.12;
    P.push(0, 0, 0, mx + px, my, mz + pz, mx - px, my, mz - pz, mx + px, my, mz + pz, tx, ty, tz, mx - px, my, mz - pz);
    for (const k of [0, 0.6, 0.6, 0.6, 1, 0.6]) { t.copy(c0).lerp(c1, k); C.push(t.r, t.g, t.b); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.computeVertexNormals(); const n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0); return g;
}
function mushGeo() {   // a red cap with white dots on a pale stem
  const cap = new THREE.SphereGeometry(0.12, 6, 3, 0, Math.PI * 2, 0, Math.PI / 2); cap.scale(1, 0.75, 1); const P = cap.attributes.position, C = new Float32Array(P.count * 3);
  for (let i = 0; i < P.count; i++) { const dot = P.getY(i) > 0.03 && hh(Math.round(P.getX(i) * 40), Math.round(P.getZ(i) * 40)) > 0.72; C.set(dot ? [1, 0.97, 0.9] : [0.86, 0.16, 0.12], i * 3); } cap.setAttribute('color', new THREE.BufferAttribute(C, 3));
  return bake([[new THREE.CylinderGeometry(0.035, 0.045, 0.14, 4, 1, true), M4().makeTranslation(0, 0.07, 0), 0xf3ead8], [cap, M4().makeTranslation(0, 0.13, 0)]]);
}
function flowerGeo() {   // 6 triangles: a thin stem (one quad) and a 4-sided head
  const stem = new THREE.PlaneGeometry(0.022, 0.34); stem.translate(0, 0.17, 0); const head = new THREE.ConeGeometry(0.075, 0.06, 4, 1, true); head.rotateX(Math.PI); head.translate(0, 0.36, 0);
  return bake([[stem, M4(), 0x4f8a35], [head, M4(), 0xffffff]]); }
function makeNature(E) {
  const G = treeGeos(), gg = grassGeo(), fg = flowerGeo(), rockG = new THREE.IcosahedronGeometry(1, 0);
  { const P = rockG.attributes.position; for (let i = 0; i < P.count; i++) { const k = 0.82 + 0.3 * hh(Math.round(P.getX(i) * 9), Math.round(P.getZ(i) * 9 + P.getY(i) * 5)); P.setXYZ(i, P.getX(i) * k, P.getY(i) * k * 0.7, P.getZ(i) * k); } rockG.computeVertexNormals(); }
  const treeMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, metalness: 0, envMapIntensity: 0.3, flatShading: true });   /* (2026-12-03: low-poly trees: every face flat) */
  treeMat.onBeforeCompile = (sh) => { sh.uniforms.uT = S.uT; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace('#include <begin_vertex>', `#include <begin_vertex>
    #ifdef USE_INSTANCING
    { float ph = instanceMatrix[3][0] * 0.21 + instanceMatrix[3][2] * 0.17; float sw = max(0.0, transformed.y - 1.2) * 0.022; transformed.x += sin(uT * 1.3 + ph) * sw; transformed.z += cos(uT * 1.1 + ph) * sw * 0.6; }
    #endif`); };
  treeMat.customProgramCacheKey = () => 'mtbtree';
  const grassMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide, envMapIntensity: 0.2 });
  grassMat.onBeforeCompile = (sh) => { sh.uniforms.uT = S.uT; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace('#include <begin_vertex>', `#include <begin_vertex>
    #ifdef USE_INSTANCING
    { float ph = instanceMatrix[3][0] * 0.5 + instanceMatrix[3][2] * 0.43; float k = transformed.y * 0.35; transformed.x += sin(uT * 2.1 + ph) * k; transformed.z += cos(uT * 1.7 + ph) * k * 0.5; }
    #endif`); };
  grassMat.customProgramCacheKey = () => 'mtbgrass';
  const flowerMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7, envMapIntensity: 0.2 }); flowerMat.onBeforeCompile = grassMat.onBeforeCompile; flowerMat.customProgramCacheKey = () => 'mtbflower';
  const rockMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, envMapIntensity: 0.3 });
  S.natMats = [treeMat, grassMat, flowerMat, rockMat];
  // what grows where (per 3 m × 3 m cell), by zone: [pine, birch, leafy] near the trail (|d| < 34) and far
  // (2026-12-02, Michal: "make it more in a tight deep forest, tall") denser, taller pines, closer to the trail in the forest and by the creek
  // (2026-12-02 evening, Michal: "the small pines packed next to each other are heavy; replace them with tall trees") the forest and the creek: tall trees
  // (the 4th entry) with room between their trunks, a few young pines under them
  const DENS = { meadow: { near: [0.02, 0, 0.012], far: [0.055, 0, 0.008], grass: 0.85, flowers: 0.48, ferns: 0, mush: 0, rocks: 0.02 }, forest: { near: [0.05, 0, 0, 0.2], far: [0.015, 0, 0, 0.1], grass: 0.3, flowers: 0.04, ferns: 0.5, mush: 0.14, rocks: 0.03 },
    creek: { near: [0.04, 0.05, 0.02, 0.13], far: [0.02, 0.025, 0.01, 0.08], grass: 0.55, flowers: 0.12, ferns: 0.35, mush: 0.05, rocks: 0.05 }, birch: { near: [0.06, 0.17, 0], far: [0.05, 0.045, 0], grass: 0.6, flowers: 0.18, ferns: 0.04, mush: 0.04, rocks: 0.02 },
    park: { near: [0.01, 0.02, 0.03], far: [0.04, 0.01, 0.03], grass: 0.45, flowers: 0.1, ferns: 0, mush: 0, rocks: 0.01 } };
  const keep = (S.cutSpots || []).concat(S.keepClear || []), w = { x: 0, z: 0 }, Y = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), m4 = new THREE.Matrix4(), v = new THREE.Vector3(), sc = new THREE.Vector3();
  const L = { trees: {}, grass: {}, flowers: {}, rocks: {}, ferns: {}, mush: {} };
  const push = (bag, key, ci, item) => { const k = key + '|' + ci; (bag[k] || (bag[k] = [])).push(item); };
  const clearOf = (s, d) => { const dl = nearestLine(s, d), e = Math.abs(d - dl); if (Math.abs(s - creekS(d)) < 7.5) return false; if (win(s, BW0 - 4, DROP + 6, 1) > 0.5 && Math.abs(d - at(A_.DT, s)) < 7) return false;
    wpos(s, d, w); for (const k of keep) if ((w.x - k.x) ** 2 + (w.z - k.z) ** 2 < k.r * k.r) return false; return e; };
  rs = 777;
  const DS = []; for (let d = -200; d <= 200; d += 3) DS.push(d);
  for (let s = S0 + 2; s < S1 - 2; s += 3) for (const d0 of DS) {
    const d = d0 + (rnd() - 0.5) * 2.6, ss = s + (rnd() - 0.5) * 2.6, z = ZONES[zoneAt(ss)], D = DENS[z.id], e = clearOf(ss, d); if (e === false) continue;
    const nearD = Math.abs(d - at(A_.DT, ss)), nearB = nearD < 34, dens = nearB ? D.near : D.far, ci = Math.floor((ss - S0) / CH), detail = nearD < (z.id === 'forest' || z.id === 'creek' ? 16 : 34);   /* (the deep forest: detailed trees only along the trail) */
    if (e > (nearB ? (z.id === 'forest' || z.id === 'creek' ? 3.2 : 4.6) : 4) && mntH(ss, d - at(A_.DT, ss)) < 0.4) { const roll = rnd(); let acc = 0; for (let t = 0; t < dens.length; t++) { acc += dens[t]; if (roll < acc) { if (t < 3 && e < 3.7 && nearB) break;   /* (only the tall trunks stand right beside the trail: their crowns meet over it) */
      const sp = t === 3 ? (rnd() < 0.55 ? 'tallA' : 'tallB') : ['pine', 'birch', 'leafy'][t], scl = t === 3 ? 0.82 + rnd() * 0.36 : (t === 0 ? 1.0 : 0.95) * (0.75 + rnd() * 0.6) * (z.id === 'meadow' && t === 0 ? 0.85 : 1);
      const tree = [ss, d, rnd() * 6.28, scl, rnd()]; if (!(t === 3 && hh(ss * 7.13 + 3.7, d * 3.31) < 0.2)) push(L.trees, sp + (detail ? 'N' : 'F'), ci, tree);   /* (2026-12-04, Michal: "remove 20% of tall trees": one tall tree in five is left out, picked by its place, so every other tree stays where it was) */ break; } } }
    // the floor: grass, flowers, rocks (only near the trail, where they are seen)
    if (Math.abs(d - at(A_.DT, ss)) < 24 && e > 2.1) {
      const ng = Math.floor(D.grass * 4 + rnd()); for (let k = 0; k < ng; k++) { const s2 = ss + (rnd() - 0.5) * 3, d2 = d + (rnd() - 0.5) * 3, e2 = Math.abs(d2 - nearestLine(s2, d2)); if (e2 > 2.0) { const tuft = [s2, d2, rnd() * 6.28, 0.8 + rnd() * 0.7, rnd()]; if (hh(s2 * 5.17 + 1.3, d2 * 9.73) < 0.5) push(L.grass, 'g', ci, tuft); } }   /* (2026-12-04, Michal: "remove 50% of grass": every second tuft, picked by its place) */
      if (rnd() < D.flowers) { const n = z.id === 'meadow' ? 6 : 3, fc = rnd(); for (let k = 0; k < n; k++) { const s2 = ss + (rnd() - 0.5) * 2.2, d2 = d + (rnd() - 0.5) * 2.2; if (Math.abs(d2 - nearestLine(s2, d2)) > 2.2) push(L.flowers, 'f', ci, [s2, d2, rnd() * 6.28, 0.8 + rnd() * 0.6, rnd() < 0.7 ? fc : rnd()]); } }   /* (clusters of one colour, a few others mixed in) */
      if (rnd() < D.ferns && e > 2.6) push(L.ferns, 'n', ci, [ss + (rnd() - 0.5) * 2, d + (rnd() - 0.5) * 2, rnd() * 6.28, 0.7 + rnd() * 0.6, rnd()]);
      if (rnd() < D.mush && e > 2.4) for (let k = 0; k < 1 + Math.floor(rnd() * 3); k++) push(L.mush, 'm', ci, [ss + (rnd() - 0.5) * 1.2, d + (rnd() - 0.5) * 1.2, rnd() * 6.28, 0.7 + rnd() * 0.7, rnd()]);
    }
    if (Math.abs(d - at(A_.DT, ss)) < 40 && rnd() < D.rocks * 1.5 && e > 3.2) push(L.rocks, 'r', ci, [ss, d, rnd() * 6.28, 0.35 + rnd() * 0.9, rnd()]);
  }
  // the rock garden lanes and the cliff of the waterfall
  for (let s = SC - 24; s < SC + 24; s += 1.6) { const d = -26 + (rnd() - 0.5) * 2.5; if (Math.abs(s - creekS(d)) > 3.2) push(L.rocks, 'r', Math.floor((s - S0) / CH), [s, d, rnd() * 6.28, 0.7 + rnd() * 1.1, rnd()]); }
  const flowerCols = [0xffffff, 0xffd84a, 0xb98cff, 0xff8fc4, 0x6fb4ff, 0xff6f4d].map((c) => new THREE.Color(c)), col = new THREE.Color();
  const mk = (geo, mat, items, opts) => { const im = new THREE.InstancedMesh(geo, mat, items.length);
    items.forEach(([s, d, yaw, scl, r, sink = 0], i) => { wpos(s, d, w); const y = ground(s, d); q.setFromAxisAngle(Y, yaw); sc.setScalar(scl); if (opts.squash) sc.y *= 0.6 + r * 0.5; if (opts.tall) sc.y *= opts.tall(s, r); m4.compose(v.set(w.x, y - (opts.sink || 0) * scl - sink * scl, w.z), q, sc); im.setMatrixAt(i, m4);
      if (opts.tint) { col.copy(opts.tint(r, s, d)); im.setColorAt(i, col); } });
    im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = !!opts.cast; im.receiveShadow = true; if (!opts.cast) im.userData.noCast = true; E.scene.add(im); return im; };
  const tintTree = (r) => col.setHSL(0, 0, 0.88 + r * 0.24), tintRock = (r, s) => col.set(zoneAt(s) === 3 ? 0xa89a86 : 0x9a968c).multiplyScalar(0.85 + r * 0.3);
  let tris = 0;
  S.treeXY = [];   /* (where the trees near the trail stand: the broadcast's trackside camera keeps clear of them) */
  for (const key in L.trees) { const [sp, ci] = key.split('|'), kind = sp.slice(0, -1), near = sp.endsWith('N'), C = S.chunks[+ci] || chunk(S0 + (+ci + 0.5) * CH), it = L.trees[key];
    { const tw = { x: 0, z: 0 }; for (const t of it) if (Math.abs(t[1] - at(A_.DT, t[0])) < 16) { wpos(t[0], t[1], tw); S.treeXY.push(tw.x, tw.z); } }
    const tall = kind === 'pine' ? (s2, r) => { const zi = ZONES[zoneAt(s2)].id; return zi === 'forest' || zi === 'creek' ? 0.95 + 0.4 * ((r * 7.31) % 1) : 1.25 + 0.3 * ((r * 7.31) % 1); } : null;   /* (2026-12-02 evening: under the tall trees the pines are young ones again) */
    if (near) { const a = mk(G[kind][0], treeMat, it, { sink: 0.15, tint: tintTree, cast: true, tall }), b = mk(G[kind][1], treeMat, it, { sink: 0.15, tint: tintTree, tall }); C.near.push(a); C.far.push(b); }
    else C.band.push(mk(G[kind][1], treeMat, it, { sink: 0.15, tint: tintTree, tall }));
    tris += it.length; }
  for (const key in L.grass) { const ci = +key.split('|')[1]; (S.chunks[ci] || chunk(S0 + (ci + 0.5) * CH)).grass.push(mk(gg, grassMat, L.grass[key], { tint: (r, s) => { const [za] = zoneMix(s); return col.set(ZONES[za].grass[1]).multiplyScalar(0.85 + r * 0.35); } })); }
  for (const key in L.flowers) { const ci = +key.split('|')[1]; (S.chunks[ci] || chunk(S0 + (ci + 0.5) * CH)).grass.push(mk(fg, flowerMat, L.flowers[key], { tint: (r) => flowerCols[Math.floor(r * flowerCols.length)] })); }
  { const fern = fernGeo(), mush = mushGeo(); for (const key in L.ferns) { const ci = +key.split('|')[1]; (S.chunks[ci] || chunk(S0 + (ci + 0.5) * CH)).grass.push(mk(fern, grassMat, L.ferns[key], { tint: (r) => col.setHSL(0.27 + r * 0.05, 0.5, 0.32 + r * 0.1) })); }
    for (const key in L.mush) { const ci = +key.split('|')[1]; (S.chunks[ci] || chunk(S0 + (ci + 0.5) * CH)).grass.push(mk(mush, flowerMat, L.mush[key], { tint: () => col.set(0xffffff) })); } }
  for (const key in L.rocks) { const ci = +key.split('|')[1]; (S.chunks[ci] || chunk(S0 + (ci + 0.5) * CH)).rocks.push(mk(rockG, rockMat, L.rocks[key], { sink: 0.3, squash: true, tint: tintRock, cast: true })); }
  S.treeCount = tris;
}

// ---------- B4: the riders (Tripo, rigged, each on its own fitted bike with 19 clips: Foxino Sports/MTB/ride, README "Ride files") ----------
// ride_root sits on the ground midway between the wheels and faces +Z; its child "trick" is the clips' spin pivot. The clips drive the body, the
// crank and the pedals; the code moves and pitches the rider, spins the wheels and turns the fork a little.
const RIDER_K = 1.3;
// (B5) the rivals: their pace (from the trail's base speed vt and the grade g), their chance of the flow line at a fork, their trick chance; slots side by side at the start
const RIVALS = [
  { file: 'rob-ride', name: 'Rob', head: 'rob', flow: 0.8, trick: 0.3, slot: -1.65, pace: () => 11.9 },   // (a steady e-bike: the same speed everywhere)
  { file: 'bear-ride', name: 'Bruno', head: 'bear', flow: 0.7, trick: 0.45, slot: 0.55, pace: (vt, g) => vt * (g > 0.11 ? 1.17 : 1.03) },   // (strong on the steeps)
  { file: 'hare-ride', name: 'Holly', head: 'hare', flow: 0.55, mud: true, trick: 0.6, slot: 1.65, pace: (vt, g) => vt * (g < 0.085 ? 1.22 : 1.07) },   // (fastest on the flats; sometimes the mud)
];
const START_SLOT = { fox: -0.55 };
const ORD = ['st', 'nd', 'rd', 'th', 'th'];
const mulb = (a) => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
function raceSeed() { const q = new URLSearchParams(location.search); if (q.get('seed')) return +q.get('seed') >>> 0; if (q.get('party') === '1' || /^(host|join)$/.test(q.get('mp') || '')) { const k = `${q.get('mps') || ''}|${q.get('mpr') || 0}|${q.get('mpi') || 0}`; let h = 2166136261; for (const ch of k) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; } return (Math.random() * 4294967295) >>> 0; }
// (B6) the podium: three blocks with their numbers (the riders stand on them with their bikes)
function makePodium(E) {
  const g = new THREE.Group(), num = (n, bg) => { const c = document.createElement('canvas'); c.width = 128; c.height = 128; const x = c.getContext('2d'); x.fillStyle = bg; x.fillRect(0, 0, 128, 128); x.font = "400 92px 'Lilita One',sans-serif"; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#fff'; x.strokeStyle = 'rgba(40,20,60,.6)'; x.lineWidth = 8; x.strokeText(n, 64, 70); x.fillText(n, 64, 70); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
  [[0, 1.0, '1', '#f5b521'], [-1.8, 0.7, '2', '#b9c3d6'], [1.8, 0.45, '3', '#d08a4a']].forEach(([x, h, n, bg]) => { const side = new THREE.MeshStandardMaterial({ color: bg, roughness: 0.6 }), front = new THREE.MeshStandardMaterial({ map: num(n, bg), roughness: 0.6 }), top = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.7 });
    const m = new THREE.Mesh(new THREE.BoxGeometry(1.7, h, 1.5), [side, side, top, side, front, side]); m.position.set(-x, h / 2, 0); m.castShadow = true; m.receiveShadow = true; g.add(m); });
  g.visible = false; E.scene.add(g); S.podium = g;
}
// (B6) each zone its own colour mood: the haze, the sun and the sky light blend as he rides from one zone to the next
const MOOD = [
  // (2026-12-02: every zone in the golden hour now, each its own shade of it)
  { fog: 0xf2cfa4, sun: 0xffc383, sunI: 2.9, sky: 0xb4bcff, gnd: 0xa89058, exp: 1.02 },   // fresh green meadow
  { fog: 0xd6bcb0, sun: 0xffb877, sunI: 2.25, sky: 0xa2acec, gnd: 0x76704c, exp: 0.95 },   // cool pine forest (2026-12-02 evening: a little dimmer under the tall canopy)
  { fog: 0xf0d0b4, sun: 0xffc890, sunI: 2.8, sky: 0xb2c0ff, gnd: 0x8a9070, exp: 1.02 },   // sparkly creek
  { fog: 0xf6cf98, sun: 0xffb46a, sunI: 3.0, sky: 0xc0b4f0, gnd: 0xb08a50, exp: 1.05 },   // golden birch valley
  { fog: 0xf2cda6, sun: 0xffc080, sunI: 2.85, sky: 0xb4bcff, gnd: 0xa08c5c, exp: 1.02 },   // the bike park
];
const _mc = [], _mc2 = [];
function zoneMood(E, rdt) {
  if (E.moodc) return;   // (2026-12-15, ?look=2: the style guide's mood sets the light; the zones' golden shades are the old look)
  if (!_mc.length) for (let i = 0; i < 4; i++) { _mc.push(new THREE.Color()); _mc2.push(new THREE.Color()); }
  const [za, zb, t] = zoneMix(S.phase === 'menu' || S.phase === 'start' ? -10 : S.s), A = MOOD[za], B = MOOD[zb], k = 1 - Math.exp(-2 * rdt), mix = (i, a, b) => _mc[i].set(a).lerp(_mc2[i].set(b), t);
  S.mood = S.mood || { fog: new THREE.Color(A.fog), sun: new THREE.Color(A.sun), sky: new THREE.Color(A.sky), gnd: new THREE.Color(A.gnd), sunI: A.sunI, exp: A.exp };
  const M = S.mood; M.fog.lerp(mix(0, A.fog, B.fog), k); M.sun.lerp(mix(1, A.sun, B.sun), k); M.sky.lerp(mix(2, A.sky, B.sky), k); M.gnd.lerp(mix(3, A.gnd, B.gnd), k); M.sunI += (A.sunI + (B.sunI - A.sunI) * t - M.sunI) * k; M.exp += (A.exp + (B.exp - A.exp) * t - M.exp) * k;
  E.fogColor = M.fog.getHex(); E.sun.color.copy(M.sun); E.sun.intensity = M.sunI; E.hemi.color.copy(M.sky); E.hemi.groundColor.copy(M.gnd); E.renderer.toneMappingExposure = M.exp;
}
// (B6) the sounds, all made with WebAudio (like the other sports' synth sounds): zone ambience and the bike. Asleep until the first tap (iOS).
const SND = { ok: false };
function sndInit() {
  try { if (!AC) AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; } if (SND.ok) return; const A = AC; SND.ok = true;
  const n = A.sampleRate * 2, nb = A.createBuffer(1, n, A.sampleRate), d = nb.getChannelData(0); let br = 0; for (let i = 0; i < n; i++) { const wn = Math.random() * 2 - 1; br = (br + 0.02 * wn) / 1.02; d[i] = br * 3.5; }   /* (brown noise: soft, rumbly) */
  const wb = A.createBuffer(1, n, A.sampleRate), wd = wb.getChannelData(0); for (let i = 0; i < n; i++) wd[i] = Math.random() * 2 - 1; SND.white = wb;
  SND.master = A.createGain(); SND.master.gain.value = 0; SND.master.connect(A.destination);
  const loop = (buf, type, f, q) => { const src = A.createBufferSource(); src.buffer = buf; src.loop = true; const fl = A.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = A.createGain(); g.gain.value = 0; src.connect(fl).connect(g).connect(SND.master); src.start(); return { fl, g }; };
  SND.roll = loop(nb, 'lowpass', 400, 0.7); SND.water = loop(wb, 'bandpass', 900, 0.5); SND.wind = loop(wb, 'bandpass', 520, 0.8);
  SND.next = { bird: 1, peck: 3, tick: 0, swish: 0, rock: 0 };
}
function blip(type, f0, f1, dur, vol, when = 0) { const A = AC, t = A.currentTime + when, o = A.createOscillator(), g = A.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + Math.min(0.02, dur / 4)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g).connect(SND.master); o.start(t); o.stop(t + dur + 0.05); }
function noiseHit(f, q, dur, vol, type = 'bandpass', when = 0, f1 = null) { const A = AC, t = A.currentTime + when, src = A.createBufferSource(); src.buffer = SND.white; const fl = A.createBiquadFilter(); fl.type = type; fl.frequency.setValueAtTime(f, t); if (f1) fl.frequency.exponentialRampToValueAtTime(f1, t + dur); fl.Q.value = q; const g = A.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); src.connect(fl).connect(g).connect(SND.master); src.start(t, Math.random() * 1.5); src.stop(t + dur + 0.05); }
function snd(kind, vol = 1) {
  if (!SND.ok || !AC || AC.state !== 'running' || isMuted()) return;
  try { if (kind === 'whoosh') whoosh(0.3 * vol); else if (kind === 'thump') { blip('sine', 110, 38, 0.22, 0.5 * vol); noiseHit(300, 0.8, 0.12, 0.25 * vol, 'lowpass'); }
    else if (kind === 'squelch') { for (let i = 0; i < 2; i++) noiseHit(260, 4, 0.16, 0.3 * vol, 'bandpass', i * 0.11, 900); blip('sine', 180, 90, 0.18, 0.12 * vol); }
    else if (kind === 'rattle') { for (let i = 0; i < 5; i++) noiseHit(1800 + Math.random() * 1500, 6, 0.04, 0.18 * vol, 'bandpass', i * 0.05 + Math.random() * 0.03); } } catch (e) {}
}
function sndTick(E, dt, rdt) {
  if (!SND.ok || !AC) return; const run = AC.state === 'running', on = run && !isMuted(); SND.master.gain.value = on ? 0.9 : 0; if (!on) return; const A = AC, ride = S.phase === 'ride' || S.phase === 'done', N = SND.next;
  // ambience by zone: birds in the meadow and the forest (and a woodpecker), the creek's rush near the water, wind in the birch leaves
  const [za, zb, t] = zoneMix(S.phase === 'menu' || S.phase === 'start' ? -10 : S.s), w = (z) => (za === z ? 1 - t : 0) + (zb === z ? t : 0), birds = w(0) * 0.8 + w(1) + w(2) * 0.5 + w(4) * 0.4;
  N.bird -= rdt; if (N.bird <= 0) { N.bird = 0.6 + Math.random() * (2.2 - birds); if (Math.random() < birds) { const f = 2200 + Math.random() * 1800, k = 2 + Math.floor(Math.random() * 4); for (let i = 0; i < k; i++) blip('sine', f * (1 + 0.1 * Math.random()), f * (1.2 + Math.random() * 0.3), 0.07, 0.035, i * 0.09); } }
  N.peck -= rdt; if (N.peck <= 0) { N.peck = 4 + Math.random() * 5; if (w(1) > 0.5) for (let i = 0; i < 8; i++) noiseHit(1400, 3, 0.025, 0.07, 'bandpass', i * 0.065); }
  const cp = E.camera.position, wc = { x: 0, z: 0 }; wpos(SC, at(A_.DT, SC), wc); const dCreek = Math.min(Math.hypot(cp.x - wc.x, cp.z - wc.z), S.fallFoot ? cp.distanceTo(S.fallFoot) * 0.8 : 1e9);
  SND.water.g.gain.value += ((1 - sstep(10, 90, dCreek)) * 0.16 - SND.water.g.gain.value) * (1 - Math.exp(-3 * rdt));
  SND.wind.g.gain.value += ((w(3) * 0.05 + 0.012) * (0.75 + 0.25 * Math.sin(S.uT.value * 0.6)) - SND.wind.g.gain.value) * (1 - Math.exp(-2 * rdt)); SND.wind.fl.frequency.value = 480 + 120 * Math.sin(S.uT.value * 0.37);
  // the bike: tyres on dirt (louder and brighter with speed), freewheel ticks when coasting, a soft swish each pedal stroke, rocks under the wheels
  const v = ride && !S.air && S.phase !== 'podium' ? S.v : 0, onDeck = (S.s > SC - 7 && S.s < SC + 7) || (S.s > BW0 && S.s < DROP);
  SND.roll.g.gain.value += (Math.min(0.22, v / 14 * 0.22) * (onDeck ? 0.6 : 1) - SND.roll.g.gain.value) * (1 - Math.exp(-6 * rdt)); SND.roll.fl.frequency.value = (onDeck ? 700 : 260) + v * 55;
  if (v > 1 && !S.pedalOn) { N.tick -= dt; if (N.tick <= 0) { N.tick = cl(0.9 / v, 0.03, 0.25); noiseHit(5200, 8, 0.012, 0.05, 'bandpass'); } }
  if (v > 0.5 && S.pedalOn) { N.swish -= dt; if (N.swish <= 0) { const a = S.bike.acts.pedal; N.swish = 0.4 / Math.max(0.3, a ? a.timeScale : 1); noiseHit(700, 1.2, 0.14, 0.035, 'bandpass'); } }
  if (v > 1 && S.laneKind === 'rocks') { N.rock -= dt; if (N.rock <= 0) { N.rock = 0.07 + Math.random() * 0.12; noiseHit(2000 + Math.random() * 2500, 7, 0.03, 0.09, 'bandpass'); } }
  if (v > 1 && S.laneKind === 'mud' && Math.random() < dt * 1.5) snd('squelch', 0.5);
  void A;
}
// ---------- (2026-12-03, Michal through the Prompt Queue) the question UI on the phone: framed wooden panels, no bubbles; the top bar = the
// question on the left three quarters and a live minimap on the right quarter (the design: Foxino Sports/Mountain Bike/Question UI design) ----------
const showCard = () => { const c = document.getElementById('card'); if (c) c.classList.remove('hidden'); };
const MTB_Q_CSS = `body.mtb #card{left:calc(10px + var(--safe-l,0px));transform:none;width:min(calc(75% - 18px),720px);top:calc(62px + var(--safe-t,0px));box-sizing:border-box;min-height:92px;padding:18px 12px 9px;text-align:left;display:flex;flex-direction:column;justify-content:center;background:#fff3d6;border:5px solid #b9824e;border-radius:14px;box-shadow:0 0 0 2px #6b4526,0 5px 0 2px #6b4526,0 12px 18px rgba(0,0,0,.25)}
body.mtb #card.hidden{display:none}
body.mtb #cardTop{position:absolute;left:50%;top:-13px;transform:translateX(-50%);width:max-content;max-width:96%;gap:12px;padding:4px 11px 5px;border-radius:9px;background:#6b4526;box-shadow:0 0 0 2px #4a2e17;font-size:11px;letter-spacing:.8px;color:#fff3d6}body.mtb #cardTop span{white-space:nowrap;color:#fff3d6}body.mtb #cardTop #cardNum{color:#ffd451}
body.mtb #sentence{margin:0;text-align:center;font-size:clamp(16px,4.5vw,25px);line-height:1.22;color:#3a2413}body.mtb #sentence i{color:#8a6a48}
body.mtb #sentence .gap{border:0;min-width:3em;height:1em;vertical-align:-.12em;border-radius:8px;background:#ecd3a4;box-shadow:inset 0 0 0 2px #b98a55}body.mtb #sentence .gap.ok{height:auto;background:#3faa55;box-shadow:none}
body.mtb #note{display:none}body.mtb #note.good,body.mtb #note.bad{display:block;min-height:0;margin-top:3px;font-size:13px}
body.mtb.tabs #labels{inset:auto 0 calc(58px + var(--safe-b,0px)) 0;z-index:4;display:flex;flex-direction:column;align-items:center;gap:9px}
body.mtb.tabs .blabel{transform:none!important;left:auto;top:auto;width:min(84vw,430px);max-width:none;padding:0;display:none}body.mtb.tabs .blabel.on{display:block}
body.mtb.tabs .blabel span{position:relative;display:flex;align-items:center;justify-content:center;min-height:54px;box-sizing:border-box;padding:7px 34px 9px;border:0;border-radius:12px;color:#3a2413;text-shadow:none;-webkit-text-stroke:0;font:400 clamp(24px,6.8vw,34px)/1.05 'Lilita One',sans-serif;letter-spacing:.4px;background:linear-gradient(180deg,#e9bd84 0,#d6a468 55%,#c48f55 100%);box-shadow:inset 0 0 0 3px #a8733f,inset 0 -5px 0 3px rgba(107,69,38,.22),0 0 0 2px #6b4526,0 5px 0 2px #6b4526,0 10px 14px rgba(0,0,0,.28)}
body.mtb.tabs .blabel.long span{font-size:clamp(17px,4.7vw,24px)}
body.mtb.tabs .blabel span::before,body.mtb.tabs .blabel span::after{content:"";position:absolute;top:50%;width:9px;height:9px;margin-top:-5px;border-radius:50%;background:#8b9099;box-shadow:inset 0 -2px 0 rgba(0,0,0,.35),0 0 0 2px #6b4526}
body.mtb.tabs .blabel span::before{left:12px}body.mtb.tabs .blabel span::after{right:12px}
body.mtb.tabs .blabel:active span{transform:translateY(3px);box-shadow:inset 0 0 0 3px #a8733f,0 0 0 2px #6b4526,0 2px 0 2px #6b4526}
body.mtb.tabs .blabel.right span{color:#fff;background:linear-gradient(180deg,#7fd66c,#3faa55);box-shadow:inset 0 0 0 3px #2f8a43,0 0 0 2px #1f5a2e,0 5px 0 2px #1f5a2e,0 0 22px rgba(120,255,150,.9)}
body.mtb.tabs .blabel.on.wrong{opacity:.4}body.mtb.tabs .blabel{position:relative}body.mtb.tabs .blabel.right::after{content:"✓";position:absolute;right:34px;top:50%;transform:translateY(-54%);font:900 28px/1 Nunito,sans-serif;color:#fff;text-shadow:0 2px 0 #1f5a2e}
#mtbBar{position:fixed;left:calc(10px + var(--safe-l,0px));top:calc(168px + var(--safe-t,0px));z-index:3;width:min(calc(75% - 18px),720px);box-sizing:border-box;display:none;align-items:center;gap:8px;padding:4px 8px 4px 9px;border-radius:99px;background:#6b4526;box-shadow:0 0 0 2px #4a2e17,0 4px 10px rgba(0,0,0,.25);font:400 11px/1 'Lilita One',sans-serif;letter-spacing:1px;color:#fff3d6}
#mtbBar.on{display:flex}#mtbBar span{flex:1;height:10px;border-radius:99px;background:#3a2413;overflow:hidden}#mtbBar i{display:block;height:100%;border-radius:99px;transition:width .12s linear}
#mtbMap{position:fixed;right:calc(10px + var(--safe-r,0px));top:calc(62px + var(--safe-t,0px));z-index:3;width:min(calc(25% - 12px),118px);height:92px;box-sizing:border-box;display:none;background:#2f5d3c;border:5px solid #b9824e;border-radius:14px;box-shadow:0 0 0 2px #6b4526,0 5px 0 2px #6b4526,0 12px 18px rgba(0,0,0,.25);overflow:hidden}
#mtbMap.on{display:block}#mtbMap svg{display:block;width:100%;height:100%}body.mtbpod #mtbMap,body.cine #mtbMap{display:none}
#mtbMap .me{animation:mtbPulse 1.1s ease-in-out infinite}@keyframes mtbPulse{50%{stroke-width:4.5}}
body.mtb .mtbPos{right:auto;left:calc(12px + var(--safe-l,0px));top:calc(64px + var(--safe-t,0px))}body.mtb .mtbToast{top:calc(170px + var(--safe-t,0px))}
@media (min-aspect-ratio:1/1){body.mtb.tabs #labels{flex-direction:row;justify-content:center;gap:14px;bottom:calc(46px + var(--safe-b,0px))}body.mtb.tabs .blabel{width:min(27vw,320px)}#mtbMap{width:118px}}
@media (prefers-reduced-motion:reduce){#mtbMap .me{animation:none}}`;
function forkBar(on, u, label = 'FORK') { let b = document.getElementById('mtbBar'); if (!b) { b = document.createElement('div'); b.id = 'mtbBar'; b.innerHTML = '<b>FORK</b><span><i></i></span>'; document.body.appendChild(b); }
  if (on) { const lb = b.querySelector('b'); if (lb.textContent !== label) lb.textContent = label; }   /* (the same bar for a jump's question: TRICK) */
  b.classList.toggle('on', !!on); if (on) { const i = b.querySelector('i'); i.style.width = `${Math.round(u * 100)}%`; i.style.background = u > 0.5 ? '#3faa55' : u > 0.25 ? '#f5a623' : '#e5483a'; } }
const MAP_COL = { fox: '#ffcf3a', rob: '#ff5f5f', bear: '#7ac74f', hare: '#6fc3ff', cat: '#ff7fc8', raccoon: '#ff9b3d', otter: '#3dd6c9', panda: '#fff06a' }, MAP_PAL = ['#ff6b8b', '#53d3ff', '#7ee06a', '#c38bff', '#ff9b3d', '#3df0c4', '#ff5f5f', '#9fb4ff', '#f78fe0', '#d8ff6a'];
// (2026-12-06 night, Michal: "redo the mini map: make it align with the real map, not just in the percentage, but the real map, in 2D") the
// minimap is the real trail from above at its real scale and shape (the old one stretched the bends and placed everyone by how far along they
// were): a window of the trail round the rider that moves with them, the trail's own bends, each fork's three paths where they really run,
// the five jumps, the paths' kickers (the second one on the right path), the start and the finish; every rider is a dot where they really are
// (their own path in a fork). The whole trail is drawn once in world metres (mapWorld); each frame only the window's transform and the dots move.
// mode 'up' (the phone: downhill is up the map, like a racing game) or 'right' (the board: downhill to the right, under the title)
function mapWorld() {
  const w = { x: 0, z: 0 }, P = (s2, d) => { wpos(s2, d, w); return `${w.x.toFixed(1)} ${w.z.toFixed(1)}`; }, segs = [];
  let cur = ''; for (let s2 = -16; s2 <= STOP + 0.01; s2 += 2) { const fi = forkAt(s2); if (fi >= 0 && s2 > FORKS[fi] + 0.5 && s2 < FORKS[fi] + FLEN - 0.5) { if (cur) { segs.push(cur); cur = ''; } continue; } cur += `${cur ? 'L' : 'M'}${P(s2, at(A_.DT, s2))}`; } if (cur) segs.push(cur);
  FORKS.forEach((f) => { for (let l = 0; l < 3; l++) { let d = ''; for (let s2 = f; s2 <= f + FLEN + 0.01; s2 += 2) d += `${d ? 'L' : 'M'}${P(s2, at(A_.DT, s2) + (l - 1) * LANE_W * forkW(s2))}`; segs.push(d); } });
  const path = segs.join(''), mark = (s2, half, col, wd) => { const dt = at(A_.DT, s2); return `<path d="M${P(s2, dt - half)}L${P(s2, dt + half)}" stroke="${col}" stroke-width="${wd}" vector-effect="non-scaling-stroke" stroke-linecap="round"/>`; };
  const fin = { x: 0, z: 0 }; wpos(FIN, at(A_.DT, FIN), fin);
  return `<path d="${path}" fill="none" stroke="#1f4029" stroke-width="9" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/><path d="${path}" fill="none" stroke="#f3e3b5" stroke-width="4.6" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/>`
    + JUMPS.map((j) => mark(j + 5, 3.2, '#e8742a', 3.4)).join('') + mark(-14, 4, '#ffffff', 3) + mark(FIN, 4.5, '#1b1b1f', 4.2) + mark(FIN, 4.5, '#ffffff', 1.6) + `<g class="kicks"></g><g class="dots"></g>`;
}
// the kickers on the map: the first on every path, the second on the right path once it is known
function mapKicks(g) { if (!g) return; const w = { x: 0, z: 0 }; let h = '';
  FORKS.forEach((f, fi) => { for (let l = 0; l < 3; l++) for (const ls of kickLips(fi, l)) { wpos(ls, at(A_.DT, ls) + (l - 1) * LANE_W * forkW(ls), w); h += `<circle cx="${w.x.toFixed(1)}" cy="${w.z.toFixed(1)}" r="1.9" fill="#b9824e" stroke="#6b4526" stroke-width="1" vector-effect="non-scaling-stroke"/>`; } });
  g.innerHTML = h; }
// the window: (cx, cz) = the world point at its centre (a little behind it), k = pixels per metre; the group's matrix maps world x/z to the box
function mapXf(mode, W, H, cx, cz, k) { return mode === 'up' ? `matrix(${-k} 0 0 ${-k} ${(W / 2 + k * cx).toFixed(2)} ${(H * 0.62 + k * cz).toFixed(2)})` : `matrix(0 ${-k} ${k} 0 ${(W * 0.4 - k * cz).toFixed(2)} ${(H / 2 + k * cx).toFixed(2)})`; }
const MAP_W = 110, MAP_H = 84, MAP_K = 0.62;   // (the phone's box: about 135 m of trail from bottom to top)
function mapBuild() {
  const st = document.createElement('style'); st.textContent = MTB_Q_CSS; document.head.appendChild(st);
  const el = document.createElement('div'); el.id = 'mtbMap';
  el.innerHTML = `<svg viewBox="0 0 ${MAP_W} ${MAP_H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><g class="world">${mapWorld()}</g></svg>`;
  document.body.appendChild(el); S.map = { el, world: el.querySelector('.world'), g: el.querySelector('.dots'), kicks: el.querySelector('.kicks'), dots: [], sm: {}, cx: null, cz: null }; mapKicks(S.map.kicks);
}
function mapDot(i, me, colr) { const M2 = S.map; let c = M2.dots[i]; if (!c) { c = document.createElementNS('http://www.w3.org/2000/svg', 'circle'); c.setAttribute('vector-effect', 'non-scaling-stroke'); M2.g.appendChild(c); M2.dots[i] = c; }
  const k = (me ? 'm' : 'o') + colr; if (c._k !== k) { c._k = k; c.setAttribute('r', ((me ? 5.6 : 3.8) / MAP_K).toFixed(2)); c.setAttribute('fill', colr); c.setAttribute('stroke', me ? '#fff' : '#1f4029'); c.setAttribute('stroke-width', me ? '2.4' : '1.3'); c.setAttribute('class', me ? 'me' : ''); if (me) M2.g.appendChild(c); } return c; }
function mapTick(racing) {
  const M2 = S.map; if (!M2) return; M2.el.classList.toggle('on', racing || S.phase === 'start'); if (!M2.el.classList.contains('on')) return; M2.n = (M2.n || 0) + 1; if (M2.n % 2) return;   /* (every other frame) */
  if (M2.flow !== S.forkFlow) { M2.flow = S.forkFlow; mapKicks(M2.kicks); }   /* (a new ride: the right paths' second kickers moved) */
  const L2 = [], w = { x: 0, z: 0 }, me = S.bike.root.position;   // [x, z, me, colour]
  if (CLS) { const D = S.clsDots; if (D && Array.isArray(D.d)) D.d.forEach((p, i) => { if (i === D.i) return; const key = D.j ? D.j[i] : i, s2 = p * (FIN + 14) - 14, ln = D.l ? D.l[i] ?? 1 : 1; const o = M2.sm[key] = M2.sm[key] || { s: s2 }; o.s += (s2 - o.s) * 0.2; o.ln = ln;
      wpos(o.s, at(A_.DT, o.s) + (o.ln - 1) * LANE_W * forkW(o.s), w); L2.push([w.x, w.z, false, MAP_COL[D.k && D.k[i]] || MAP_PAL[key % MAP_PAL.length]]); }); L2.push([me.x, me.z, true, MAP_COL[MY_RIDER]]); }
  else { for (const rc of S.racers || []) { const p = rc.R.root.position; L2.push([p.x, p.z, false, MAP_COL[rc.def.head] || '#fff']); } L2.push([me.x, me.z, true, MAP_COL.fox]); }
  M2.cx = M2.cx == null ? me.x : M2.cx + (me.x - M2.cx) * 0.25; M2.cz = M2.cz == null ? me.z : M2.cz + (me.z - M2.cz) * 0.25;
  M2.world.setAttribute('transform', mapXf('up', MAP_W, MAP_H, M2.cx, M2.cz, MAP_K));
  L2.forEach(([x, z, isMe, colr], i) => { const c = mapDot(i, isMe, colr); c.setAttribute('cx', x.toFixed(1)); c.setAttribute('cy', z.toFixed(1)); c.style.display = ''; });
  for (let i = L2.length; i < M2.dots.length; i++) if (M2.dots[i]) M2.dots[i].style.display = 'none';
}
function raceUiBuild(E) {
  void E; if (!document.getElementById('mtbRaceCss')) { const st = document.createElement('style'); st.id = 'mtbRaceCss'; st.textContent = RACE_CSS; document.head.appendChild(st); }
  S.posEl = document.createElement('div'); S.posEl.className = 'mtbPos'; document.body.appendChild(S.posEl);
  S.toastEl = document.createElement('div'); S.toastEl.className = 'mtbToast'; document.body.appendChild(S.toastEl); if (!CAST) mapBuild();
  const prog = document.getElementById('prog'), me = document.getElementById('progMe'); { const fc = document.getElementById('friendChip'); if (fc) fc.style.display = 'none'; }   /* (the friend is in the race UI: their head on the bar and their place) */ if (me) me.classList.add('mtbMe'); const fr = document.getElementById('progFr'); if (fr) fr.style.display = 'none';
  for (const rc of S.racers || []) { const h = document.createElement('i'); h.className = 'mtbHead'; h.style.backgroundImage = `url(ui/mtb/head-${rc.def.head}.webp)`; if (prog) prog.insertBefore(h, me); rc.head = h; }
}
const RACE_CSS = `.mtbPos{position:fixed;right:calc(12px + var(--safe-r,0px));top:calc(60px + var(--safe-t,0px));z-index:4;display:none;align-items:baseline;gap:3px;padding:5px 12px 6px;border-radius:99px;background:linear-gradient(180deg,#ffd84a,#f39a1d);box-shadow:0 0 0 3px #1d1640,0 4px 0 3px #1d1640;color:#1d1640;font:400 24px/1 'Lilita One',sans-serif}
.mtbPos.on{display:flex}.mtbPos small{font:800 12px/1 Nunito,sans-serif}.mtbPos.bump{animation:cbump .45s cubic-bezier(.2,1.8,.4,1)}body.asking .mtbPos,body.cine .mtbPos{opacity:0}
#prog .mtbHead{width:26px;height:26px;margin:-13px 0 0 -13px;border:2px solid #fff;background:#fff center/cover no-repeat;border-radius:50%;box-shadow:0 2px 5px rgba(0,0,0,.35);z-index:1}
#prog #progMe.mtbMe{width:30px;height:30px;margin:-15px 0 0 -15px;background:#ffd84a url(ui/mtb/head-fox.webp) center/cover no-repeat;border:3px solid #ffd84a;z-index:2}
.mtbToast{position:fixed;left:50%;top:calc(98px + var(--safe-t,0px));z-index:30;display:flex;align-items:center;gap:8px;padding:6px 14px 6px 6px;border-radius:99px;background:rgba(29,22,64,.82);color:#fff;font:400 clamp(16px,4.6vw,21px)/1 'Lilita One',sans-serif;letter-spacing:.3px;pointer-events:none;opacity:0;transform:translate(-50%,-8px) scale(.85);transition:opacity .2s,transform .3s cubic-bezier(.2,1.6,.4,1);white-space:nowrap}
.mtbToast.show{opacity:1;transform:translate(-50%,0) scale(1)}.mtbToast.good{background:rgba(31,120,60,.88)}.mtbToast i{width:30px;height:30px;border-radius:50%;background:#fff center/cover no-repeat;flex:none}body.asking .mtbToast{display:none}
.mtbRes .rows{list-style:none;margin:6px 0 8px;padding:0;display:flex;flex-direction:column;gap:6px}.mtbRes li{display:flex;align-items:center;gap:8px;padding:6px 10px;border-radius:14px;background:#fff;box-shadow:0 0 0 2px #cfe0c2;text-align:left}
.mtbRes li.me{background:#fff1d6;box-shadow:0 0 0 3px #f39a1d}.mtbRes li b{font:400 20px/1 'Lilita One',sans-serif;color:#2f8a3e;min-width:38px}.mtbRes li i{width:38px;height:38px;border-radius:50%;background:#eef6e2 center/cover no-repeat;flex:none}
.mtbRes li span{flex:1;display:flex;flex-direction:column;font:400 18px/1.1 'Lilita One',sans-serif;color:#24402a;min-width:0}.mtbRes li em{font:800 12px/1.2 Nunito,sans-serif;font-style:normal;color:#5a7a5e}.mtbRes li u{text-decoration:none;font:800 15px/1 Nunito,sans-serif;color:#24402a}
.mtbRes .stars{font-size:34px;line-height:1;color:#ffb020;-webkit-text-stroke:1.5px #2f4a2a}.mtbRes .stars s{text-decoration:none;color:#dfe6d6}
@media (max-height:520px){.mtbRes .bk{padding:8px 12px 10px}.mtbRes h3{font-size:22px}.mtbRes .sub{margin:2px 0 4px}.mtbRes .rows{gap:3px;margin:3px 0 4px}.mtbRes li{padding:3px 10px}.mtbRes li i{width:26px;height:26px}.mtbRes li b{font-size:16px}.mtbRes li span{font-size:15px}.mtbRes .stars{font-size:24px}.mtbRes .go{margin-top:4px;padding:7px 22px;font-size:16px}}`;   // (0.98 m tall in the file; Foxino rides at his usual size)
const ONCE = new Set(['takeoff', 'land', 'trick_tabletop', 'trick_nohander', 'trick_superman', 'trick_360', 'trick_backflip', 'wobble', 'bush_land', 'cheer', 'spot_left', 'spot_right', 'look_back']);
const TRICK_CLIPS = ['trick_tabletop', 'trick_nohander', 'trick_superman', 'trick_360', 'trick_backflip', 'trick_superman'];   // (streak 6+: the superman with a spin in code)
// each ride file is loaded once; every rider is a copy of it (its own bones, the same meshes and textures: 20 riders cost no more texture memory than 4)
const GLB = new Map();
function rideGLB(file) { if (!GLB.has(file)) { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); GLB.set(file, L.loadAsync(`models/mtb/${file}${MOB}.glb?v=5`).then((g) => { try { helmPrep(THREE, g.scene, SKIN_OF[file]); } catch (e) { console.warn('helmet', e); } return g; })); } return GLB.get(file); }
function cloneSkinned(src) {
  const out = src.clone(true), from = new Map(), to = new Map();
  (function par(a, b) { from.set(b, a); to.set(a, b); for (let i = 0; i < a.children.length; i++) par(a.children[i], b.children[i]); })(src, out);
  out.traverse((n) => { if (!n.isSkinnedMesh) return; const o = from.get(n); n.skeleton = o.skeleton.clone(); n.bindMatrix.copy(o.bindMatrix); n.skeleton.bones = o.skeleton.bones.map((b) => to.get(b)); n.bind(n.skeleton, n.bindMatrix); });
  return out;
}
// (2026-12-03, Michal: "display all the players on the broadcast, right now it shows only 5") a light version of each rider for the whiteboard: the
// same skinned model, the same clips and pictures, but drawn with about a tenth of its triangles (the mesh simplifier of meshoptimizer picks which
// triangles stay; the vertices are shared, so nothing more is downloaded). The riders far from the camera wear it, so all 20 fit under 100k.
let SIMP_P = null;
const simplifier = () => SIMP_P || (SIMP_P = import('/adventures/lib/meshopt_simplifier.module.js').then(async (m) => { await m.MeshoptSimplifier.ready; return m.MeshoptSimplifier; }));
function liteGeo(SIMP, o) {
  const g = o.geometry; if (g.userData.liteG !== undefined) return g.userData.liteG; g.userData.liteG = null;
  if (!g.index || g.index.count < 240) return null;
  const P = g.attributes.position, pos = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { pos[i * 3] = P.getX(i); pos[i * 3 + 1] = P.getY(i); pos[i * 3 + 2] = P.getZ(i); }
  const src = g.index.array, want = Math.max(o.isSkinnedMesh ? 600 : 50, Math.floor(src.length / 3 * (o.isSkinnedMesh ? 0.11 : 0.13)));
  const lg = new THREE.BufferGeometry(); for (const k of Object.keys(g.attributes)) lg.setAttribute(k, g.attributes[k]); lg.boundingSphere = g.boundingSphere; lg.boundingBox = g.boundingBox;
  // the bike's parts go through the simplifier. The body cannot: these meshes are cut into many small islands (picture seams, split normals) that
  // the simplifier will not cross. So the body is thinned by a grid: all the vertices in one cell become one of them, the triangles that fold
  // flat are dropped, and the cell grows until the body is light enough. Its picture would stretch over the merged triangles, so the light body
  // is painted with flat colours instead, read from the model's own picture (the average of each cell): a clean low-poly rider.
  let idx = null;
  if (!o.isSkinnedMesh) { const [out] = SIMP.simplify(new Uint32Array(src), pos, 3, want * 3, 0.12, ['Prune']); if (out.length / 3 <= want * 1.7 && out.length >= 9) idx = out; }
  if (!idx) { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < pos.length; i += 3) for (let a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], pos[i + a]); hi[a] = Math.max(hi[a], pos[i + a]); } const ext = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]); let map = null;
    for (let N = 30; N >= 6; N -= 2) { const cell = ext / N, rep = new Map(), seen = new Set(), out = []; map = new Uint32Array(P.count);
      for (let v = 0; v < P.count; v++) { const key = Math.floor((pos[v * 3] - lo[0]) / cell) + Math.floor((pos[v * 3 + 1] - lo[1]) / cell) * 64 + Math.floor((pos[v * 3 + 2] - lo[2]) / cell) * 4096; let c = rep.get(key); if (c === undefined) { c = v; rep.set(key, v); } map[v] = c; }
      for (let k = 0; k < src.length; k += 3) { const a = map[src[k]], b = map[src[k + 1]], c = map[src[k + 2]]; if (a === b || b === c || a === c) continue; const s3 = [a, b, c].sort((x, y) => x - y).join(','); if (seen.has(s3)) continue; seen.add(s3); out.push(a, b, c); }
      idx = new Uint32Array(out); if (out.length / 3 <= want) break; }
    const tex = o.material && o.material.map, UV = g.attributes.uv;
    if (tex && tex.image && UV) { try { const W = 128, cv = document.createElement('canvas'); cv.width = cv.height = W; const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(tex.image, 0, 0, W, W); const px = cx.getImageData(0, 0, W, W).data; tex.updateMatrix(); const e = tex.matrix.elements;
        const sum = new Float32Array(P.count * 3), cnt = new Uint16Array(P.count), col = new THREE.Color(), fr = (x) => x - Math.floor(x);
        for (let v = 0; v < P.count; v++) { const u0 = UV.getX(v), v0 = UV.getY(v), u = fr(e[0] * u0 + e[3] * v0 + e[6]), w0 = fr(e[1] * u0 + e[4] * v0 + e[7]), w = tex.flipY ? 1 - w0 : w0, k = (Math.min(W - 1, Math.floor(w * W)) * W + Math.min(W - 1, Math.floor(u * W))) * 4, c = map[v];
          col.setRGB(px[k] / 255, px[k + 1] / 255, px[k + 2] / 255, THREE.SRGBColorSpace); sum[c * 3] += col.r; sum[c * 3 + 1] += col.g; sum[c * 3 + 2] += col.b; cnt[c]++; }
        for (let v = 0; v < P.count; v++) if (cnt[v]) { sum[v * 3] /= cnt[v]; sum[v * 3 + 1] /= cnt[v]; sum[v * 3 + 2] /= cnt[v]; }
        lg.setAttribute('color', new THREE.BufferAttribute(sum, 3)); lg.userData.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, metalness: 0, flatShading: true, envMapIntensity: 0.5 }); } catch (err) { console.warn('light rider colours', err); } } }
  lg.setIndex(new THREE.BufferAttribute(idx, 1));
  return (g.userData.liteG = lg);
}
async function makeRider(E, file, { cast = true, lite = false, helm = 0 } = {}) {
  const g = await rideGLB(file), sc = cloneSkinned(g.scene); sc.scale.setScalar(RIDER_K);
  sc.traverse((o) => { if (o.isMesh) { o.castShadow = cast && o.isSkinnedMesh; if (!cast || !o.isSkinnedMesh) o.userData.noCast = true;   /* (B6: only the rider's body casts; the bike's shadow is left out for the 100k budget) */ o.receiveShadow = true; if (o.isSkinnedMesh) o.frustumCulled = false; const m = o.material; if (m) { m.envMapIntensity = 0.7; if (m.map) m.map.colorSpace = THREE.SRGBColorSpace; } } });
  const root = new THREE.Group(); root.add(sc); E.scene.add(root);
  const n = (nm) => sc.getObjectByName(nm), bikeN = n('mtb_bike'), bs = bikeN ? bikeN.scale.x : 0.8, fork = n('fork_bars');
  const mixer = new THREE.AnimationMixer(sc), acts = {}; for (const c of g.animations) { const a = mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } acts[c.name] = a; }
  const wb = 0.614 * bs * RIDER_K, R = { file, root, sc, mixer, acts, cur: '', curT: 0, fork, forkRest: fork ? fork.quaternion.clone() : null, axis: new THREE.Vector3(0, 0.941, 0.337).normalize(),
    wheelF: n('wheel_front'), wheelR: n('wheel_rear'), wb, wr: 0.19 * bs * RIDER_K, RA: { z: -wb / 2 }, FA: { z: wb / 2 },
    // one clip helper: 0.2 s cross-fades; the one-shot clips start from the top and hold their last frame
    play(name, fade = 0.2, speed = 1) { const a = acts[name]; if (!a) return; a.timeScale = speed; if (name === R.cur && !ONCE.has(name)) return; const old = acts[R.cur]; a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play(); if (old && old !== a) a.crossFadeFrom(old, fade, false); R.cur = name; R.curT = 0; },
    busy() { const a = acts[R.cur]; return !!a && ONCE.has(R.cur) && a.time < a.getClip().duration - 0.04; },
    steer(v) { if (R.fork) R.fork.quaternion.copy(R.forkRest).multiply(_fq.setFromAxisAngle(R.axis, cl(v, -0.17, 0.17))); },
    spin(v, dt) { const w = v / (R.wr) * dt; if (R.wheelF) R.wheelF.rotation.x -= w; if (R.wheelR) R.wheelR.rotation.x -= w; } };
  // (B6) a far-away wheel: a 200-triangle tyre and rim (code) instead of the Tripo spoked wheel (1.5k) when the rider is far from the camera
  R.wheelLod = []; const tyre = new THREE.MeshStandardMaterial({ color: 0x26262c, roughness: 0.8 }), rim = new THREE.MeshStandardMaterial({ color: 0xb8bcc8, roughness: 0.4, metalness: 0.4 });
  for (const wn of [R.wheelF, R.wheelR]) { if (!wn) continue; const tri = []; wn.traverse((o) => { if (o.isMesh) tri.push(o); }); const g = new THREE.Group(), t1 = new THREE.Mesh(new THREE.TorusGeometry(0.165, 0.028, 5, 16), tyre), t2 = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.01, 3, 12), rim), hub = new THREE.Mesh(new THREE.CircleGeometry(0.12, 8), new THREE.MeshStandardMaterial({ color: 0xdfe3ea, roughness: 0.6, transparent: true, opacity: 0.35, side: THREE.DoubleSide }));
    for (const m of [t1, t2, hub]) { m.rotation.y = Math.PI / 2; m.userData.noCast = true; g.add(m); } g.visible = false; wn.add(g); R.wheelLod.push({ tri, g }); }
  R.lodFar = false; R.setFar = (far) => { if (far === R.lodFar) return; R.lodFar = far; for (const w of R.wheelLod) { w.g.visible = far; for (const m of w.tri) m.visible = !far; } };
  if (lite) { const SIMP = await simplifier(), wheels = new Set(); for (const w of R.wheelLod) for (const m of w.tri) wheels.add(m); R.liteParts = [];
    sc.traverse((o) => { if (!o.isMesh || wheels.has(o) || o.geometry.type !== 'BufferGeometry') return; const lg = liteGeo(SIMP, o); if (lg) R.liteParts.push({ m: o, full: o.geometry, lite: lg, mat: o.material, liteMat: lg.userData.mat || o.material }); });
    R.isLite = false; R.setLite = (on) => { if (on === R.isLite) return; R.isLite = on; for (const x of R.liteParts) { x.m.geometry = on ? x.lite : x.full; x.m.material = on ? x.liteMat : x.mat; } for (const w of R.wheelLod) if (w.g.children[1]) w.g.children[1].visible = !on; };   /* (the light rider's wheels: the tyre and the hub, no rim ring) */
    R.liteTris = R.liteParts.reduce((a, x) => a + x.lite.index.count / 3, 0); R.liteList = R.liteParts.map((x) => `${x.full.index.count / 3}>${x.lite.index.count / 3}`).join(' '); }
  R.skin = SKIN_OF[file]; if (helm) helmSet(R, R.skin, helm);
  // (2026-12-06, Michal: "give him the same facial expressions as in snowboard") the face: the snowboard's rig (engine.js faceRig: mouth closed,
  // a short smile for a right answer or a clean landing, the open grin only in the cheer, lids resting 15% closed with natural blinks, neutral on a
  // fall). Only a ride file with face shape keys gets one (Foxino); it runs whenever the rider's clips run, so the phone, the whiteboard and the podium all show it.
  R.face = E.faceRig ? E.faceRig(sc) : null;
  if (R.face && R.face.ok) { const mu = mixer.update.bind(mixer); mixer.update = (dt) => { mu(dt); R.face.auto(R.cur); R.face.update(Math.min(0.1, dt)); return mixer; }; } else R.face = null;
  R.smile = (secs) => { if (R.face) R.face.smile(secs); }; R.calm = () => { if (R.face) R.face.smileT = 0; };
  R.play('idle_start', 0); return R;
}
let _fq = null;
let _tc = null, _tq = null, _tq2 = null, _te = null, MOD_ = null;
const TRICKS = ['TABLETOP', 'NO-HANDER', 'SUPERMAN', '360', 'BACKFLIP', 'SUPERMAN 360'];
// a quick whoosh (filtered noise sweeping up) for the flow line's speed burst
let AC = null;
function whoosh(vol = 0.5) { if (isMuted()) return; try { const A = AC || (AC = new (window.AudioContext || window.webkitAudioContext)()); if (A.state === 'suspended') A.resume(); const n = Math.floor(A.sampleRate * 0.6), b = A.createBuffer(1, n, A.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * i / n);
  const src = A.createBufferSource(); src.buffer = b; const f = A.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = 1.3; const t = A.currentTime; f.frequency.setValueAtTime(320, t); f.frequency.exponentialRampToValueAtTime(2600, t + 0.45); const g = A.createGain(); g.gain.value = vol; src.connect(f).connect(g).connect(A.destination); src.start(t); } catch (e) {} }

// ---------- dust (dirt puffs on landings and in the rock garden) and mist at the waterfall ----------
function makeDust(E) {
  const Np = 220, g = new THREE.BufferGeometry(), pos = new Float32Array(Np * 3), life = new Float32Array(Np), size = new Float32Array(Np), tint = new Float32Array(Np), vel = new Float32Array(Np * 3); let next = 0;
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('life', new THREE.BufferAttribute(life, 1)); g.setAttribute('size', new THREE.BufferAttribute(size, 1)); g.setAttribute('tint', new THREE.BufferAttribute(tint, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: 'attribute float life; attribute float size; attribute float tint; varying float vL; varying float vT; void main(){ vL = life; vT = tint; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = size * (1.0 + (1.0 - life) * 2.0) * 300.0 / -mv.z; }',
    fragmentShader: 'varying float vL; varying float vT; void main(){ if (vL <= 0.0) discard; vec2 d = gl_PointCoord - .5; float a = smoothstep(.5, .05, length(d)) * vL * mix(0.55, 0.45, vT); gl_FragColor = vec4(mix(vec3(0.78, 0.64, 0.47), vec3(0.96, 0.98, 1.0), vT), a); }' });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; pts.renderOrder = 3; E.scene.add(pts);
  S.dust = { emit(p, n, vx, vy, vz, spread, sz, white = 0) { for (let k = 0; k < n; k++) { const i = next; next = (next + 1) % Np; pos[i * 3] = p.x + (Math.random() - 0.5) * 0.4; pos[i * 3 + 1] = p.y + Math.random() * 0.1; pos[i * 3 + 2] = p.z + (Math.random() - 0.5) * 0.4;
      vel[i * 3] = vx + (Math.random() - 0.5) * spread; vel[i * 3 + 1] = vy * (0.5 + Math.random()); vel[i * 3 + 2] = vz + (Math.random() - 0.5) * spread; life[i] = 1; size[i] = sz * (0.6 + Math.random() * 0.8); tint[i] = white; } },
    update(dt) { for (let i = 0; i < Np; i++) { if (life[i] <= 0) continue; life[i] -= dt * (tint[i] > 0.5 ? 0.5 : 1.1); vel[i * 3 + 1] -= (tint[i] > 0.5 ? -0.3 : 3) * dt; vel[i * 3] *= 0.97; vel[i * 3 + 2] *= 0.97; pos[i * 3] += vel[i * 3] * dt; pos[i * 3 + 1] += vel[i * 3 + 1] * dt; pos[i * 3 + 2] += vel[i * 3 + 2] * dt; }
      g.attributes.position.needsUpdate = true; g.attributes.life.needsUpdate = true; g.attributes.size.needsUpdate = true; g.attributes.tint.needsUpdate = true; } };
}

// ---------- the camera director: a few cuts on the scenery (fixed trackside cameras that follow him for ~2.5 s) ----------
function cutSpots() {
  const sp = [], w = { x: 0, z: 0 };
  const add = (id, s, d, h, sFrom, sTo, opts = {}) => { const dl = at(A_.DT, s) + d; wpos(s, dl, w); const y = Math.max(ground(s, dl), surf(s, dl)) + h; sp.push({ id, x: w.x, y, z: w.z, r: 4.5, from: sFrom, to: sTo, ...opts }); };
  add('meadow', 62, -5.5, 1.5, 34, 66, { name: 'ALPINE MEADOW' });
  add('forest', SH(222), 4.8, 1.7, SH(222) - 26, SH(222) + 4);
  add('jump1', JUMPS[0] + 10, 7.5, 1.4, JUMPS[0] - 4, JUMPS[0] + 30, { jump: true });
  add('jump3', JUMPS[2] + 10, -7.5, 1.4, JUMPS[2] - 4, JUMPS[2] + 30, { jump: true });
  add('falls', SC + 11, 6.5, 2.2, SC - 24, SC + 7, { dyn: 'falls' });
  /* (2026-12-02: no animals, so no eagle shot) add('eagle', 592, 0, 0, 575, 591, { dyn: 'eagle' }); */
  add('birch', SH(672), -5, 1.2, SH(672) - 26, SH(672) + 4);
  add('jump5', JUMPS[4] + 10, 7.5, 1.4, JUMPS[4] - 4, JUMPS[4] + 30, { jump: true });
  add('drop', DROP + 7, 7.5, 0.9, DROP - 16, DROP + 10, { jump: true });
  return sp;
}


// ---------- B3: the animals (Nature Spotting) ----------
const NATURE = [
  { id: 'marmot', sent: 'The marmot lives in the mountains.', cs: ['svišť', 'Svišť žije v horách.'], h: 0.95 },
  { id: 'owl', sent: 'The owl sleeps in the day.', cs: ['sova', 'Sova ve dne spí.'], h: 0.8, fork: 1 },
  { id: 'squirrel', sent: 'The squirrel likes nuts.', cs: ['veverka', 'Veverka má ráda oříšky.'], h: 0.78, fork: 2 },
  { id: 'frog', sent: 'The frog can jump.', cs: ['žába', 'Žába umí skákat.'], h: 0.62, fork: 3 },
  { id: 'trout', sent: 'The trout swims in the river.', cs: ['pstruh', 'Pstruh plave v řece.'], h: 1.0 },
  { id: 'eagle', sent: 'The eagle flies high.', cs: ['orel', 'Orel létá vysoko.'], h: 3.2 },
  { id: 'hedgehog', sent: 'The hedgehog is small and round.', cs: ['ježek', 'Ježek je malý a kulatý.'], h: 0.66, fork: 4 },
  { id: 'deer', sent: 'The deer eats grass.', cs: ['jelen', 'Jelen jí trávu.'], h: 1.75 },
];
const HELP = { cs: true };   // (the helper languages we have; the player's setting: ?hl=xx, else the saved one, else Czech; English players get no helper line)
const HL = (() => { let v = new URLSearchParams(location.search).get('hl'); if (!v) { try { v = localStorage.getItem('fugio-hl'); } catch (e) {} } return (v || 'cs').toLowerCase(); })();
const BOOK_KEY = 'mtb-nature-v1';
const bookLoad = () => { try { return new Set(JSON.parse(localStorage.getItem(BOOK_KEY) || '[]')); } catch (e) { return new Set(); } };
const bookSave = (set) => { try { localStorage.setItem(BOOK_KEY, JSON.stringify([...set])); } catch (e) {} };
async function makeAnimals(E) {
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); S.animals = {};
  const gs = await Promise.all(NATURE.map((n) => L.loadAsync(`models/mtb/${n.id}.glb?v=1`).catch((e) => { console.warn('animal', n.id, e); return null; })));
  const prop = (geo, col, rough = 0.85) => { const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: col, roughness: rough, envMapIntensity: 0.4 })); m.castShadow = true; m.receiveShadow = true; return m; };
  NATURE.forEach((n, i) => { const g = gs[i]; if (!g) return; const inner = g.scene; inner.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(inner), sz = box.getSize(new THREE.Vector3()), k = n.h / Math.max(sz.x, sz.y, sz.z), c = box.getCenter(new THREE.Vector3());
    inner.scale.setScalar(k); inner.position.set(-c.x * k, -box.min.y * k, -c.z * k);
    inner.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; const m = o.material; if (m) { m.envMapIntensity = 0.55; if (m.map) m.map.colorSpace = THREE.SRGBColorSpace; } } });
    const body = new THREE.Group(); body.add(inner); const root = new THREE.Group(); root.add(body); root.visible = false; E.scene.add(root);
    const A = { n, root, body, inner, base: new THREE.Vector3(), yaw: 0, on: false, ph: i * 1.7, size: sz.multiplyScalar(k) }; S.animals[n.id] = A; });
  const w = { x: 0, z: 0 }, at3 = (s, d, dy = 0) => { wpos(s, d, w); return new THREE.Vector3(w.x, ground(s, d) + dy, w.z); }, faceTrail = (s, d) => { const q = new THREE.Vector3(); wpos(s - 6, at(A_.DT, s - 6), q); wpos(s, d, w); return Math.atan2(q.x - w.x, q.z - w.z); };
  // the trail ones: the marmot on a rock in the meadow, the deer at the edge of the birch valley, the eagle circling over the creek, the trout in the creek
  { const A = S.animals.marmot; if (A) { const s2 = 92, d = at(A_.DT, s2) + (at(A_.DT, 80) < at(A_.DT, 92) ? 3.6 : -3.6), rock = prop(new THREE.IcosahedronGeometry(0.75, 1), 0x9a958a, 0.95); rock.scale.set(1.2, 0.55, 1); rock.position.y = 0.15; A.root.add(rock); A.body.position.y = 0.52; A.base.copy(at3(s2, d)); A.yaw = faceTrail(s2, d); A.on = true; } }
  { const A = S.animals.deer; if (A) { const s2 = 782, d = at(A_.DT, s2) - 5.2; A.base.copy(at3(s2, d)); A.yaw = faceTrail(s2, d) + 0.6; A.on = true; } }
  { const A = S.animals.eagle; if (A) { const s2 = 600; wpos(s2, at(A_.DT, s2) - 10, w); A.center = new THREE.Vector3(w.x, lineY(s2, at(A_.DT, s2)) + 17, w.z); A.on = true; A.far = 190; } }
  { const A = S.animals.trout; if (A) { const d = at(A_.DT, SC) + 3.8, sc = creekS(d); A.base.copy(at3(sc, d, 0.25)); A.on = true; A.leap = 0; A.far = 70; } }
  // the fork ones get their perch now and their place beside the flow line when the answer is right
  { const A = S.animals.owl; if (A) { const post = prop(new THREE.CylinderGeometry(0.13, 0.2, 2.6, 7), 0x6b4a30); post.position.y = 1.3; const br = prop(new THREE.CylinderGeometry(0.06, 0.07, 1.1, 6), 0x7a5536); br.rotation.z = Math.PI / 2; br.position.set(-0.45, 2.05, 0); A.root.add(post, br); A.body.position.set(-0.6, 2.1, 0); } }
  { const A = S.animals.squirrel; if (A) { const st = prop(new THREE.CylinderGeometry(0.5, 0.6, 0.5, 9), 0x8a6040); st.position.y = 0.25; const top = prop(new THREE.CylinderGeometry(0.49, 0.49, 0.02, 9), 0xd9b07a); top.position.y = 0.51; A.root.add(st, top); A.body.position.y = 0.52; } }
  { const A = S.animals.frog; if (A) { const pond = prop(new THREE.CircleGeometry(1.25, 18), 0x4a9bb4, 0.15); pond.rotation.x = -Math.PI / 2; pond.position.y = 0.04; pond.material.metalness = 0.1; pond.material.envMapIntensity = 1.2; const pad = prop(new THREE.CircleGeometry(0.6, 14, 0.5, Math.PI * 1.75), 0x4fa13a, 0.6); pad.rotation.x = -Math.PI / 2; pad.position.y = 0.06; A.root.add(pond, pad); A.body.position.y = 0.06; } }
  { const A = S.animals.hedgehog; if (A) { A.walk = 0; } }
  for (const id in S.animals) S.animals[id].root.updateMatrixWorld(true);
}
// a fork's animal sits beside the lane he took, only when it was the flow line (a right answer)
function placeForkAnimal(fi, lane, ok) {
  const A = Object.values(S.animals || {}).find((a) => a.n.fork === fi); if (!A) return; A.on = ok; A.root.visible = false; if (!ok) return;
  const f = FORKS[fi], s2 = f + ({ owl: 21, squirrel: 19, frog: 22, hedgehog: 17 })[A.n.id], side = lane === 0 ? -1 : 1; lines(s2, _L); const d = _L[lane] + side * (A.n.id === 'frog' ? 2.9 : 2.3), w = { x: 0, z: 0 };
  wpos(s2, d, w); A.base.set(w.x, ground(s2, d), w.z); const q = { x: 0, z: 0 }; wpos(s2 - 5, _L[lane], q); A.yaw = Math.atan2(q.x - w.x, q.z - w.z); A.side = side;
}
// their life: breathing, head turns, a bob or a walk, the eagle's glide, the trout's leap; hidden past ~60 m
function animalLife(E, t, dt) {
  if (!S.animals) return; const cp = E.camera.position;
  for (const id in S.animals) { const A = S.animals[id]; if (!A.on) { A.root.visible = false; continue; } const b = A.body, ph = A.ph;
    if (id === 'eagle') { const a = t * 0.22 + ph, r = 22; A.root.position.set(A.center.x + Math.cos(a) * r, A.center.y + Math.sin(t * 0.7) * 0.8, A.center.z + Math.sin(a) * r); A.root.rotation.set(0, -a, 0); b.rotation.set(0, 0, -0.32 + 0.06 * Math.sin(t * 1.3)); }
    else if (id === 'trout') { A.leap -= dt; const rp = S.bike ? S.bike.root.position : cp, rd = Math.hypot(A.base.x - rp.x, A.base.z - rp.z), near = rd > 9 && rd < 24 && !S.spotted.has('trout'); if (A.leap < (near ? -0.6 : -2.4)) { A.leap = 0.95; if (S.dust) S.dust.emit(A.base, 8, 0, 1.6, 0, 1.1, 0.12, 1); } const u = 1 - Math.max(0, A.leap) / 0.95; A.root.visible = A.leap > 0; A.root.position.set(A.base.x + (u - 0.5) * 1.6, A.base.y + Math.sin(Math.PI * u) * 1.25 - 0.2, A.base.z); A.root.rotation.set(0, Math.PI / 2, 0); b.rotation.set(0, 0, (0.5 - u) * 2.2); if (A.leap > 0 && A.leap - dt <= 0 && S.dust) S.dust.emit(A.root.position, 10, 0, 1.4, 0, 1.2, 0.12, 1); if (A.leap <= 0) { continue; } }
    else if (id === 'hedgehog') { A.walk += dt * 0.35; const u = Math.sin(A.walk), fw2 = new THREE.Vector3(Math.sin(A.yaw), 0, Math.cos(A.yaw)); A.root.position.copy(A.base).addScaledVector(fw2, u * 1.2); A.root.rotation.y = A.yaw + (Math.cos(A.walk) < 0 ? Math.PI : 0); b.position.y = Math.abs(Math.sin(t * 9)) * 0.015; }
    else { A.root.position.copy(A.base); A.root.rotation.y = A.yaw;
      const look = Math.sin(t * 0.45 + ph) * 0.45 + (Math.sin(t * 0.13 + ph * 3) > 0.7 ? 0.5 : 0); b.rotation.y = look * (id === 'deer' ? 0.5 : 1);
      if (id === 'deer') b.rotation.x = Math.max(0, Math.sin(t * 0.3 + ph)) * 0.12;   /* (grazing: the head down now and then) */
      if (id === 'squirrel') b.position.y = 0.52 + Math.max(0, Math.sin(t * 5 + ph)) * Math.max(0, Math.sin(t * 0.7)) * 0.08;
      if (id === 'frog') { const hop = Math.max(0, Math.sin(t * 0.9 + ph)); b.position.y = 0.06 + (hop > 0.97 ? (hop - 0.97) * 6 : 0); } }
    const br = 1 + 0.025 * Math.sin(t * 2.2 + ph); A.inner.scale.y = A.inner.userData.sy || (A.inner.userData.sy = A.inner.scale.y); A.inner.scale.y = A.inner.userData.sy * br;
    const far = A.far || 60; A.root.visible = A.root.position.distanceTo(cp) < far; }
}
// the spotting moment: the word and its sentence over the animal, a soft chime, a short camera look
let spotEl = null;
function chime() { if (isMuted()) return; try { const A = AC || (AC = new (window.AudioContext || window.webkitAudioContext)()); if (A.state === 'suspended') A.resume(); const t = A.currentTime;
  [[1046.5, 0], [1568, 0.11], [2093, 0.22]].forEach(([f, d]) => { const o = A.createOscillator(), g = A.createGain(); o.type = 'sine'; o.frequency.value = f; g.gain.setValueAtTime(0.0001, t + d); g.gain.exponentialRampToValueAtTime(0.16, t + d + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t + d + 0.9); o.connect(g).connect(A.destination); o.start(t + d); o.stop(t + d + 1); }); } catch (e) {} }
function spotCheck(E, rdt) {
  if (!S.animals || S.phase !== 'ride') return; const P = S.bike.root.position;
  if (S.spot) { S.spot.t -= rdt; const A = S.spot.A, v = A.root.position.clone().add(new THREE.Vector3(0, (A.body.position.y || 0) + A.size.y + 0.45, 0)).project(E.camera), on = v.z < 1 && Math.abs(v.x) < 1.1 && Math.abs(v.y) < 1.1;
    const ew = spotEl.offsetWidth || 260, eh = spotEl.offsetHeight || 90, x = cl((v.x * 0.5 + 0.5) * innerWidth, ew / 2 + 12, innerWidth - ew / 2 - 12), cardB = document.body.classList.contains('asking') ? 9999 : 0, y = cl((-v.y * 0.5 + 0.5) * innerHeight, eh + 140, innerHeight - 60);   /* (its top below the place pill) */
    spotEl.style.transform = `translate(${x}px, ${on ? y : innerHeight * 0.3}px) translate(-50%, calc(-100% - 22px))`;   /* (above the animal, never on it) */ const other = S.cut && !(S.cut.dyn === 'eagle' && S.spot.A.n.id === 'eagle'); spotEl.classList.toggle('show', S.spot.t > 0 && !cardB && !other); spotEl.classList.toggle('gone', !!cardB || other); if (S.spot.t <= 0) S.spot = null; return; }
  if (S.asking) return;
  for (const id in S.animals) { const A = S.animals[id]; if (!A.on || S.spotted.has(id) || !A.root.visible) continue;
    if (S.cut && !(S.cut.dyn === 'eagle' && id === 'eagle')) continue;   /* (B7: during a director shot only the animal in it gets its card) */
    const dx = A.root.position.x - P.x, dz = A.root.position.z - P.z, dist = Math.hypot(dx, dz), R = id === 'eagle' ? 55 : id === 'deer' ? 24 : 16;
    if (dist > R || (id === 'trout' && !(A.leap > 0))) continue;
    const sv = (S._sv || (S._sv = new THREE.Vector3())).copy(A.root.position).add(_lq2.set(0, A.size.y * 0.5 + (A.body.position.y || 0), 0)).project(E.camera); if ((sv.z > 1 || Math.abs(sv.x) > 0.9 || Math.abs(sv.y) > 0.9) && dist > 8) continue;   /* (only while it is ahead, on screen) */
    S.spotted.add(id); S.spot = { A, t: 3.2 }; chime(); { const fz = Math.cos(S.yaw), fx = Math.sin(S.yaw), side = dx * -fz + dz * fx; if (!S.air && !S.bike.busy()) S.bike.play(side > 0 ? 'spot_right' : 'spot_left', 0.2); } if (S.look == null || S.look.t <= 0) S.look = { p: A.root.position.clone().add(new THREE.Vector3(0, Math.max(A.size.y * 0.5 + (A.body.position.y || 0), id === 'trout' ? 1.2 : 0), 0)), t: 1.5, T: 1.5, k: id === 'eagle' ? 0.6 : 0.62 }; if (!S.air) { E.slow = 0.45; S.slowT = Math.max(S.slowT, 1.1); }   /* (a short slow-motion nature moment) */
    if (!spotEl) { spotEl = document.createElement('div'); spotEl.className = 'mtbSpot'; document.body.appendChild(spotEl); }
    const n = A.n, help = HELP[HL] && n[HL] ? n[HL] : null;
    spotEl.innerHTML = `<b>${n.id}</b><span>${n.sent}</span>${help ? `<i>${help[0]} · ${help[1]}</i>` : ''}<em>${S.spotted.size} / ${NATURE.length}</em>`; break; }
}
// the NATURE BOOK (the results): this ride's animals and the whole collection (kept across rides)
function showBook(E) {
  return new Promise((res) => {
    const all = bookLoad(), before = new Set(all); for (const id of S.spotted) all.add(id); bookSave(all);
    const el = document.createElement('div'); el.className = 'mtbBook';
    el.innerHTML = `<div class="bk"><h3>NATURE BOOK</h3><p class="sub">You spotted <b>${S.spotted.size} of ${NATURE.length}</b> on this ride${all.size > S.spotted.size ? ` · your book: <b>${all.size} of ${NATURE.length}</b>` : ''}</p>
      <div class="grid">${NATURE.map((n) => { const seen = all.has(n.id), now = S.spotted.has(n.id), help = HELP[HL] && n[HL] ? n[HL] : null;
        return `<div class="cd ${seen ? 'seen' : 'unseen'}">${now && !before.has(n.id) ? '<s>NEW!</s>' : ''}<img src="ui/mtb/${n.id}.webp?v=1" alt=""><div class="tx"><b>${seen ? n.id : '?'}</b><span>${seen ? n.sent : 'Ride past it to find it!'}</span>${seen && help ? `<i>${help[1]}</i>` : ''}</div></div>`; }).join('')}</div>
      <button type="button" class="go">CONTINUE</button></div>`;
    document.body.appendChild(el); const done = () => { el.remove(); res(); }; el.querySelector('.go').onclick = done;
    if (/[?&](bot|list)=/.test(location.search) && /[?&]bot=/.test(location.search)) setTimeout(done, 2600); else setTimeout(done, 25000);
  });
}
const MTB_CSS = `.mtbSpot{position:fixed;left:0;top:0;z-index:31;pointer-events:none;display:flex;flex-direction:column;align-items:center;gap:3px;max-width:min(78vw,340px);padding:9px 16px 10px;border-radius:18px;background:rgba(255,253,244,.94);box-shadow:0 0 0 3px #2f6b3a,0 6px 0 3px #2f6b3a,0 12px 24px rgba(0,0,0,.25);color:#1f3a24;text-align:center;opacity:0;scale:.6;transition:opacity .25s,scale .35s cubic-bezier(.2,1.6,.4,1)}
.mtbSpot.show{opacity:1;scale:1}.mtbSpot.gone{display:none}.mtbSpot b{font:400 clamp(26px,7.5vw,36px)/1 'Lilita One',sans-serif;color:#2f8a3e;letter-spacing:.5px}.mtbSpot span{font:800 clamp(14px,3.9vw,17px)/1.2 Nunito,sans-serif}.mtbSpot i{font:700 13px/1.2 Nunito,sans-serif;color:#5a7a5e;font-style:normal}.mtbSpot em{position:absolute;top:-11px;right:-8px;font:400 13px/1 'Lilita One',sans-serif;font-style:normal;color:#fff;background:#f39a1d;border-radius:99px;padding:4px 8px;box-shadow:0 0 0 2px #2f6b3a}
.mtbBook{position:fixed;inset:0;z-index:40;display:grid;place-items:center;padding:12px;background:radial-gradient(circle,rgba(20,50,30,.55),rgba(20,50,30,.25) 70%)}
.mtbBook .bk{width:min(100%,760px);max-height:100%;overflow:auto;padding:14px 14px 16px;border-radius:22px;background:linear-gradient(180deg,#fffdf3,#eef6e2);border:6px solid #8a5a32;box-shadow:0 0 0 3px #2f4a2a,0 10px 30px rgba(0,0,0,.35);text-align:center;color:#24402a}
.mtbBook h3{margin:0;font:400 clamp(24px,7vw,36px)/1 'Lilita One',sans-serif;color:#2f8a3e;letter-spacing:1px}.mtbBook .sub{margin:4px 0 10px;font:800 clamp(13px,3.6vw,16px)/1.25 Nunito,sans-serif}
.mtbBook .grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.mtbBook .cd{position:relative;display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 5px 7px;border-radius:14px;background:#fff;box-shadow:0 0 0 2px #cfe0c2;min-width:0}
.mtbBook .cd img{width:100%;max-width:120px;aspect-ratio:1;object-fit:contain}.mtbBook .cd.unseen img{filter:brightness(0);opacity:.22}.mtbBook .cd.unseen{background:#f1f3ec}
.mtbBook .tx{display:flex;flex-direction:column;gap:1px;min-width:0}.mtbBook .tx b{font:400 clamp(15px,4.2vw,20px)/1.05 'Lilita One',sans-serif;color:#2f8a3e}.mtbBook .unseen .tx b{color:#9aa596}.mtbBook .tx span{font:700 clamp(11px,3vw,13px)/1.2 Nunito,sans-serif;overflow-wrap:anywhere}.mtbBook .tx i{font:700 11px/1.2 Nunito,sans-serif;color:#6a8a6e;font-style:normal}
.mtbBook .cd s{position:absolute;top:-7px;right:-4px;text-decoration:none;font:400 12px/1 'Lilita One',sans-serif;color:#fff;background:#f36a45;border-radius:99px;padding:4px 7px;box-shadow:0 0 0 2px #fff}
.mtbBook .go{margin-top:12px;padding:12px 30px;border:0;border-radius:99px;font:400 20px/1 'Lilita One',sans-serif;color:#fff;background:linear-gradient(180deg,#5fd06b,#2f9e44);box-shadow:0 4px 0 #1f6e2e;cursor:pointer}
@media (orientation:portrait){.mtbBook .grid{grid-template-columns:repeat(2,1fr)}.mtbBook .cd{flex-direction:row;text-align:left;gap:6px}.mtbBook .cd img{width:30%;max-width:74px}.mtbBook .tx{flex:1}}
@media (orientation:portrait) and (max-height:700px){.mtbBook .bk{padding:10px 9px 12px}.mtbBook .cd{padding:4px 5px}.mtbBook .cd img{max-width:56px}.mtbBook .go{margin-top:8px;padding:10px 26px}.mtbBook .sub{margin-bottom:6px}}
@media (orientation:landscape) and (max-height:500px){.mtbBook .cd img{max-width:62px}.mtbBook .tx span{font-size:11px}.mtbBook h3{font-size:24px}.mtbBook .sub{margin:2px 0 6px}.mtbBook .go{margin-top:6px;padding:8px 24px}}`;

// ---------- B3: life in the zones: butterflies, falling birch leaves, light rays in the forest ----------
function makeLife(E) {
  const NB = 14, wing = new THREE.BufferGeometry(); wing.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 0.1, 0, 0.07, 0.11, 0, -0.03, 0, 0, 0, 0.11, 0, -0.03, 0.06, 0, -0.07], 3)); wing.computeVertexNormals();
  const wm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.7, side: THREE.DoubleSide, envMapIntensity: 0.3 });
  const L = new THREE.InstancedMesh(wing, wm, NB), Rw = new THREE.InstancedMesh(wing, wm, NB), cols = [0xffa21f, 0xffe14a, 0xffffff, 0x6fb4ff, 0xff8fc4, 0xffc65a].map((c) => new THREE.Color(c));
  for (let i = 0; i < NB; i++) { L.setColorAt(i, cols[i % cols.length]); Rw.setColorAt(i, cols[i % cols.length]); } L.frustumCulled = Rw.frustumCulled = false; E.scene.add(L, Rw);
  S.bflies = { L, R: Rw, homes: Array.from({ length: NB }, () => ({ p: new THREE.Vector3(0, -999, 0), s: -1e9 })) };
  const NL = 46, leaf = new THREE.PlaneGeometry(0.09, 0.07); const lm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, side: THREE.DoubleSide, envMapIntensity: 0.3 }), LV = new THREE.InstancedMesh(leaf, lm, NL);
  const lc = [0xf2b52a, 0xe8961c, 0xffd34a, 0xd97a1c].map((c) => new THREE.Color(c)); for (let i = 0; i < NL; i++) LV.setColorAt(i, lc[i % 4]); LV.frustumCulled = false; E.scene.add(LV);
  S.leaves = { m: LV, p: Array.from({ length: NL }, () => new THREE.Vector3(0, -999, 0)), on: false };
  // light rays: soft additive beams down through the pine forest, along the sun's direction
  const c = document.createElement('canvas'); c.width = 64; c.height = 256; const g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.25, 'rgba(255,255,255,.9)'); gr.addColorStop(0.75, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 256);
  const g2 = g.createLinearGradient(0, 0, 64, 0); g2.addColorStop(0, 'rgba(0,0,0,1)'); g2.addColorStop(0.5, 'rgba(0,0,0,0)'); g2.addColorStop(1, 'rgba(0,0,0,1)'); g.globalCompositeOperation = 'destination-out'; g.fillStyle = g2; g.fillRect(0, 0, 64, 256);
  const tex = new THREE.CanvasTexture(c); S.rays = [];
  const w = { x: 0, z: 0 }; rs = 919; for (let s2 = 238; s2 < 470; s2 += 15 + rnd() * 10) { const d = at(A_.DT, s2) + (rnd() < 0.5 ? -1 : 1) * (2.5 + rnd() * 6); wpos(s2, d, w);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.4 + rnd() * 1.4, 16), new THREE.MeshBasicMaterial({ map: tex, color: 0xffe2a0, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide }));
    m.userData.foot = new THREE.Vector3(w.x, ground(s2, d), w.z); m.renderOrder = 4; E.scene.add(m); S.rays.push(m); }
}
let _lv = null, _lq = null, _lq2 = null;
function lifeTick(E, t, dt) {
  const cp = E.camera.position, z = zoneAt(S.s), m4 = S._m4 || (S._m4 = new THREE.Matrix4()), q = S._q || (S._q = new THREE.Quaternion()), q2 = S._q2 || (S._q2 = new THREE.Quaternion()), one = S._one || (S._one = new THREE.Vector3(1, 1, 1)), X = S._X || (S._X = new THREE.Vector3(0, 0, 1)), Y = S._Y || (S._Y = new THREE.Vector3(0, 1, 0)), w = { x: 0, z: 0 };
  // butterflies: near the trail ahead in the meadow, by the creek, in the birch valley and the park; they flutter round a home spot
  const B = S.bflies; if (B) { const sunny = z !== 1; B.homes.forEach((h, i) => {
      if (sunny && (h.s < S.s - 12 || h.s > S.s + 90)) { h.s = S.s + 15 + ((i * 37) % 70); const d = at(A_.DT, h.s) + ((i % 2) ? 1 : -1) * (2.4 + (i % 5) * 1.3); wpos(h.s, d, w); h.p.set(w.x, ground(h.s, d) + 0.6, w.z); }
      const ok = sunny && zoneAt(h.s) !== 1, a = t * (0.8 + (i % 3) * 0.2) + i, p = _lv.set(h.p.x + Math.sin(a * 0.7) * 1.3, h.p.y + 0.35 * Math.sin(a * 1.9) + 0.2, h.p.z + Math.cos(a * 0.6) * 1.3), yaw = a * 0.7 + Math.PI / 2, fl = Math.sin(t * 22 + i * 1.7) * 1.0;
      if (!ok) p.y = -999; q.setFromAxisAngle(Y, yaw); q2.setFromAxisAngle(X, fl); m4.compose(p, _lq.copy(q).multiply(q2), one); B.L.setMatrixAt(i, m4); q2.setFromAxisAngle(X, Math.PI - fl); m4.compose(p, _lq.copy(q).multiply(q2), one); B.R.setMatrixAt(i, m4); });
    B.L.instanceMatrix.needsUpdate = B.R.instanceMatrix.needsUpdate = true; }
  // golden leaves drift down round the camera in the birch valley
  const Lv = S.leaves; if (Lv) { const on = z === 3; if (on || Lv.on) { Lv.on = on; const ahead = S.bike ? S.bike.root.position : cp;
      Lv.p.forEach((p, i) => { if (!on) p.y = -999; else if (p.y < ahead.y - 2 || p.distanceTo(ahead) > 22) p.set(ahead.x + (hh(i, t) - 0.5) * 26, ahead.y + 3 + hh(i + 7, t) * 7, ahead.z + (hh(i + 3, t) - 0.5) * 26); else { p.y -= dt * 0.8; p.x += Math.sin(t * 1.3 + i) * dt * 0.6; p.z += Math.cos(t * 1.1 + i * 2) * dt * 0.4; }
        q.setFromAxisAngle(Y, t * 1.5 + i); q2.setFromAxisAngle(X, Math.sin(t * 3 + i) * 1.2); m4.compose(p, _lq.copy(q).multiply(q2), one); Lv.m.setMatrixAt(i, m4); }); Lv.m.instanceMatrix.needsUpdate = true; } }
  // the rays: lean along the sun, turned to face the camera round their own long axis, faded near and far
  if (S.rays) { const sd = _lv.copy(E.sun.position).sub(E.sun.target.position).normalize(); for (const r of S.rays) { const d = r.userData.foot.distanceTo(cp); r.visible = d < 85; if (!r.visible) continue;
      const mid = r.userData.foot.clone().addScaledVector(sd, 7); r.position.copy(mid); const toC = cp.clone().sub(mid), side = new THREE.Vector3().crossVectors(sd, toC).normalize(), nrm = new THREE.Vector3().crossVectors(side, sd).normalize();
      r.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(side, sd, nrm)); r.material.opacity = 0.22 * sstep(4, 14, d) * (1 - sstep(55, 85, d)) * (0.8 + 0.2 * Math.sin(t * 0.7 + mid.x)); } }
  // the waterfall: mist and splash at its foot
  if (S.fallFoot && S.dust && cp.distanceTo(S.fallFoot) < 150 && Math.random() < dt * 14) S.dust.emit(S.fallFoot, 2, (Math.random() - 0.5) * 2.4, 2.6, (Math.random() - 0.5) * 2.4, 1.2, 0.2, 1);
}

// (the igloo lesson, 2026-12-01) everything that appears later (animals, mud, rocks, signs, leaves, rays, far trees) gets its shaders built and its
// pictures uploaded while the game loads, for the post pass's real target: nothing compiles mid-ride
function precompile(E) {
  const R2 = E.renderer, hid = []; E.scene.traverse((o) => { if (!o.visible && !o.isLight) { hid.push(o); o.visible = true; } });
  const prev = R2.getRenderTarget(), rt = E.POSTFX && E.POSTFX.target ? E.POSTFX.target() : prev;
  try { R2.setRenderTarget(rt); R2.compile(E.scene, E.camera); } catch (e) {} finally { R2.setRenderTarget(prev); }
  for (const o of hid) o.visible = false;
  const done = new Set(); E.scene.traverse((o) => { if (!o.material) return; for (const m of [].concat(o.material)) for (const k in m) { const t = m[k]; if (t && t.isTexture && !t.isRenderTargetTexture && t.image && !done.has(t)) { done.add(t); try { R2.initTexture(t); } catch (e) {} } } });
}

// (B8) answer bubbles about phone-sized on every screen: their world size set each frame from the camera so the radius on screen is ~13 % of the
// shorter side, 34–62 px (a near-square tablet made them huge glass spheres over the card)
function fitBubbles(E, opts, out) { const cam = E.camera; let d = 0; for (let k = 0; k < 3; k++) d += cam.position.distanceTo(out[k]); d /= 3;
  const px = cl(0.13 * Math.min(innerWidth, innerHeight), 34, 62); opts.size = px * d * Math.tan(cam.fov * Math.PI / 360) / (innerHeight / 2) / 1.04; }

// ---------- the module ----------
export default {
  id: 'mtb', blurb: '',
  light: { sky: 'summer-forest', skyYaw: 0.25, skyBase: 0.2, skySpan: 1.25, sunDisc: true, sunDir: [-0.5, 0.36, 0.62], sun: 0xffbd78, sunI: 2.9, hemiSky: 0xb4bcff, hemiGround: 0xa89058, hemi: 0.82, rim: 0xff9a60, rimI: 1.1, exposure: 1.0,   /* (2026-12-02: the golden hour, as in Michal's picture: the low sun ahead) */
    fog: [110, 760], fogColor: 0xf2cfa4, env: 0.55, flakes: 0, flakeA: 0 },
  bestKey: 'mtb2', bestShown: (s) => `${s} points`,
  async build(E, prog) {
    THREE = E.THREE; rs = 12345; _tc = new THREE.Vector3(); _fq = new THREE.Quaternion(); _lv = new THREE.Vector3(); _lq = new THREE.Quaternion(); _lq2 = new THREE.Vector3(); _tq = new THREE.Quaternion(); _tq2 = new THREE.Quaternion(); _te = new THREE.Euler();
    S.vcolMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, envMapIntensity: 0.35 }); S.vcolMat2 = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.75, side: THREE.DoubleSide, envMapIntensity: 0.35 });
    S.woodMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, envMapIntensity: 0.3 }); S.woodMat2 = new THREE.MeshStandardMaterial({ color: 0xb98450, roughness: 0.85, envMapIntensity: 0.3 });
    S.bikeMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.45, metalness: 0.25, envMapIntensity: 0.9 }); S.pedalMat = new THREE.MeshStandardMaterial({ color: 0x2a2a32, roughness: 0.6, metalness: 0.4 });
    buildSpine(THREE); S.cutSpots = cutSpots();
    S.keepClear = [];
    { const w = { x: 0, z: 0 }; wpos(-27.5, at(A_.DT, -27.5), w); S.keepClear.push({ x: w.x, z: w.z, r: 7 }); wpos(FIN, at(A_.DT, FIN), w); S.keepClear.push({ x: w.x, z: w.z, r: 6.5 }); wpos(-30, at(A_.DT, -30) + 7, w); S.keepClear.push({ x: w.x, z: w.z, r: 3 }); }
    { const w = { x: 0, z: 0 }; wpos(FIN + 15, at(A_.DT, FIN + 15), w); S.keepClear.push({ x: w.x, z: w.z, r: 14 }); wpos(FIN - 4, at(A_.DT, FIN - 4), w); S.keepClear.push({ x: w.x, z: w.z, r: 13.5 }); wpos(-17, at(A_.DT, -17), w); S.keepClear.push({ x: w.x, z: w.z, r: 15 });
      S.crowd = crowdPlan(); for (const s2 of S.crowd.fans) for (const sd of [-1, 1]) { wpos(s2, at(A_.DT, s2) + sd * 5.3, w); S.keepClear.push({ x: w.x, z: w.z, r: 8.2 }); } for (const b of S.crowd.boards) { wpos(b.s, at(A_.DT, b.s) + b.sd * 4.5, w); S.keepClear.push({ x: w.x, z: w.z, r: 2.6 }); } }   /* (2026-12-03: the grandstands, the fan sections and the sponsor boards) */   /* (2026-12-03: the podium scene and its grandstands stand here) */
    { const w = { x: 0, z: 0 }; for (const s2 of [-3, 6, 15]) for (const d2 of [-26, -13, 0, 13, 26]) { wpos(s2, at(A_.DT, s2) + d2, w); S.keepClear.push({ x: w.x, z: w.z, r: 8.5 }); } }   /* (the start drop: bare rock, no trees or grass) */
    prog(10, 'Shaping the mountain…'); makeGround(E);
    prog(30, 'Raking the trail…'); makeRibbons(E);
    prog(45, 'Planting the forest…'); makeNature(E);
    prog(62, 'Building the bridges…'); deck(E, SC - 7, SC + 7, 2.7, { rails: true, posts: 2.33 }); deck(E, BW0, DROP, 2.3, { rails: false, posts: 3 }); makeJumps(E); makeCreek(E); makeSigns(E); makeForkDress(E); makeKickers(E); makeStart(E); makeFinish(E); makeDust(E); MOD_ = this; await makeGates(E); await makeStartCrags(E); await makeCrowds(E);
    // (2026-12-02, Michal: "remove the animal showing from the MTB game") no animals: no Nature Spotting cards, no fork animals, no eagle shot, no Nature
    // Book (makeAnimals, spotCheck and showBook stay in the file, unused; S.animals stays empty so every animal step does nothing)
    prog(70, 'Growing the ferns…'); makeLife(E);
    if (!document.getElementById('mtbCss')) { const st = document.createElement('style'); st.id = 'mtbCss'; st.textContent = MTB_CSS; document.head.appendChild(st); }
    prog(78, 'Pumping up the tyres…'); S.bike = await makeRider(E, CLS ? RIDER_FILES[MY_RIDER] : 'foxino-ride', { cast: !CAST, helm: CLS ? MY_HELM : 0 });
    if (CLS || CAST) S.racers = []; else try { const party = /[?&]party=1/.test(location.search) && window.parent !== window, fname = (new URLSearchParams(location.search).get('fname') || 'Friend').slice(0, 12);
      const Rs = await Promise.all(RIVALS.map((d) => makeRider(E, d.file, { cast: false })));
      S.racers = RIVALS.map((d, i) => ({ i, def: d, R: Rs[i], name: party && d.head === 'hare' ? fname : d.name, friend: party && d.head === 'hare', st: { s: -14, slot: d.slot, lane: 1, off: 0 } }));
      S.racers.forEach((rc) => { rc.st.slot = rc.def.slot; }); } catch (e) { console.warn('rivals', e); S.racers = []; }
    raceUiBuild(E);
    if (CLS) { const me = document.getElementById('progMe'); if (me) me.style.backgroundImage = `url(ui/mtb/head-${MY_RIDER}.webp)`; window.MTB_HELM = () => ({ skin: S.bike.skin, want: MY_HELM, ...helmInfo(S.bike) });   /* (tests) */
      addEventListener('message', (e) => { if (e.source !== window.parent) return; const m = e.data; if (!m || typeof m !== 'object' || !m.cls) return; if (m.cls === 'go') S.clsGo = true; else if (m.cls === 'pos') { S.clsPos = { p: m.p, n: m.n }; if (Array.isArray(m.d)) S.clsDots = { d: m.d, i: m.i, l: m.l, k: m.k, j: m.j }; } else if (m.cls === 'podium') this.clsPodium(E, m); else if (m.cls === 'helm') { MY_HELM = m.h | 0; helmSet(S.bike, S.bike.skin, MY_HELM); } }); }
    if (CAST) { S.bike.root.visible = false; S.castX = { pod: S.pod, S, THREE, A_, at, wpos, lineY, ground, surf, forkW, forkAt, FORKS, JUMPS, JNAMES, kickLips, placeKicks, mapWorld, mapKicks, mapXf, mulb, KX1, KX2, ZONES, zoneAt, FIN, STOP, DROP, BW0, SC, LANE_W, FLEN, ZA, ZB, SLOW, LK, inRollers, TRICKS, TRICK_CLIPS, ONCE, makeRider, RIDER_FILES, helmSet, helmInfo, cl, sstep, zoneMood, sndTick, lifeTick, M: this }; }
    { const k = document.querySelector('#start .kicker'); if (k) k.textContent = 'FOXINO SPORTS'; document.body.classList.add('mtb'); const st = document.createElement('style'); st.textContent = 'body.mtb #startSub,body.mtb #bestLine{display:none}'; document.head.appendChild(st); }   /* (B6: the menu shows only the title, PLAY and the word picker) */
    sndInit(); S.pod = makePodiumMTB({ THREE, at, A_, wpos, ground, lineY, FIN, makeRider, RIDER_FILES, headAt: (s2) => this.headAt(s2), stand: S.stands && S.stands.podium, standMat: S.vcolMat });   /* (2026-12-03: the 3D podium scene: podium-mtb.js) */
    // (2026-12-04, Session 2's profile: a quarter of the processor time went here: the camera asks for the ground 4-6 times a frame and every answer
    // searched 220 samples each way along the trail) a point near the rider is found within 48 samples; only when the best one lies on the edge of that
    // window, or far to the side, is the wide search run as before
    E.groundAt = (x, z) => { let q = toSD(x, z, S.hintS, 48); { const bi = Math.round(ix(q.s)), i0 = Math.round(ix(S.hintS)); if (Math.abs(bi - i0) >= 46 || Math.abs(q.d) > 22) q = toSD(x, z, S.hintS); } return Math.max(ground(q.s, q.d), Math.abs(q.d - nearestLine(q.s, q.d)) < 3 ? surf(q.s, q.d) : -1e9); };
    E.drawDist = 460;
    this.reset(E);
    precompile(E);
    // the spot card made and laid out now, the sound woken on the first tap (no stall at the first animal)
    if (!spotEl) { spotEl = document.createElement('div'); spotEl.className = 'mtbSpot'; spotEl.innerHTML = '<b>owl</b><span>The owl sleeps in the day.</span><i>sova</i><em>1 / 8</em>'; document.body.appendChild(spotEl); void spotEl.offsetWidth; }
    try { if (!AC) AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) {}   /* (made now, asleep until the first tap) */
    const wake = () => { try { if (!AC) AC = new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); } catch (e) {} removeEventListener('pointerdown', wake); removeEventListener('keydown', wake); }; addEventListener('pointerdown', wake); addEventListener('keydown', wake);
    // (tests) the clipping scan: along the main line and every fork path, short rays forward at wheel, chest and head height against everything but
    // the ground, the trail and the riders: what a rider would pass through
    const clipScan = () => { const rc = new THREE.Raycaster(), hits = {}, skip = new Set(), w1 = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }, o = new THREE.Vector3(), dir = new THREE.Vector3(); rc.far = 1.3;
      for (const C of S.chunks) if (C) { for (const m of C.ground || []) skip.add(m); for (const m of C.ribbon) skip.add(m); for (const m of C.grass) skip.add(m); } for (const R2 of [S.bike, ...(S.racers || []).map((r) => r.R)]) R2 && R2.root.traverse((x) => skip.add(x));
      const objs = []; E.scene.traverse((x) => { if ((x.isMesh || x.isInstancedMesh) && !skip.has(x) && !x.isSkinnedMesh && !x.userData.tunnel && x.geometry && x.geometry.attributes.position && x.material && !x.isSprite) objs.push(x); });
      const vis = objs.map((x) => { let a = x, was = []; while (a) { was.push([a, a.visible]); a.visible = true; a = a.parent; } return was; });
      const scan = (lane, a, b) => { for (let s2 = a; s2 < b; s2 += 1) { const dOf = (q) => at(A_.DT, q) + (lane < 0 ? 0 : (lane - 1) * LANE_W * forkW(q)); wpos(s2, dOf(s2), w1); wpos(s2 + 1.2, dOf(s2 + 1.2), w2);
          for (const h of [0.35, 0.95, 1.5]) { o.set(w1.x, lineY(s2, dOf(s2)) + h, w1.z); dir.set(w2.x - w1.x, lineY(s2 + 1.2, dOf(s2 + 1.2)) - lineY(s2, dOf(s2)), w2.z - w1.z).normalize(); rc.set(o, dir);
            for (const ht of rc.intersectObjects(objs, false)) { const nm = (ht.object.name || ht.object.parent?.name || ht.object.geometry.type) + (ht.object.isInstancedMesh ? '[inst]' : ''), k = `${lane < 0 ? 'main' : 'lane' + lane}@${Math.round(s2)}`; (hits[nm] = hits[nm] || new Set()).add(k); } } } };
      scan(-1, -12, STOP); FORKS.forEach((f) => { for (let l = 0; l < 3; l++) scan(l, f, f + FLEN); });
      for (const was of vis) for (const [a, vv] of was) a.visible = vv; return Object.fromEntries(Object.entries(hits).map(([k, v2]) => [k, [...v2].slice(0, 12).join(' ') + (v2.size > 12 ? ` …(${v2.size})` : '')])); };
    window.MTB = { clipScan, FORKS, JUMPS, FIN, forkW, forkAt, LK, ac: () => (AC ? AC.state : 'none') + (SND.ok ? '+snd' : ''), S, A: A_, ground, surf, toSD, lineY, wpos, feat, at };
    prog(95, 'Ready to ride!');
  },
  reset(E) { Object.assign(S, { phase: 'menu', time: 0, s: -14, v: 0, dropFx: false, reveal: null, revCut: false, air: false, vy: 0, lane: 1, crank: 0, sus: 0, susV: 0, cut: null, shotT: 0, zone: 0, fin: false, finT: 0, lean: 0, steer: 0,
      pts: 0, qn: 0, right: 0, asking: false, qMode: null, holdAt: null, freezeAt: null, airFreeze: false, jumpPlan: null, trick: null, hop: false, dropOk: null, wob: 0, boostT: 0, slowT: 0, poseSoft: 0, glow: null, prevKind: 'main', crash: null, jqHold: false });
    S.plan = []; S.lodK = S.warmK || 0.45; S.cutsDone = new Set(); S.clock = 0;   /* (warmK: how much far detail the start view settled on behind the loading screen) */
    { const rng = mulb(raceSeed()); S.forkFlow = FORKS.map(() => Math.floor(rng() * 3)); placeKicks();
      (S.racers || []).forEach((rc) => { const d = rc.def; rc.st = { s: -14, slot: d.slot, v: 0, lane: 1, off: 0, air: false, y: 0, vy: 0, fin: false, finT: 0, fork: -1, kind: 'main', wob: 0, trick: null, prevAhead: null, look: 0,
        forkLane: FORKS.map((f, fi) => { const fl = S.forkFlow[fi]; if (rng() < d.flow) return fl; const slow = [0, 1, 2].filter((l) => l !== fl); return d.mud && LK[fi].indexOf('mud') !== fl ? LK[fi].indexOf('mud') : slow[Math.floor(rng() * 2)]; }),
        tricks: JUMPS.map(() => (rng() < d.trick ? Math.floor(rng() * 3) : -1)) }; rc.R.play('idle_start', 0); }); }
    S.raceToast = null; S.lookT = 0; S.spotted = new Set(); S.spot = null; S.look = null; if (spotEl) spotEl.classList.remove('show');
    if (S.animals) for (const id in S.animals) { const A = S.animals[id]; if (A.n.fork != null) A.on = false; } S.y = lineY(S.s, at(A_.DT, S.s)); S.hintS = S.s;
    if (S.signs) S.signs.forEach((row) => row.forEach((sg) => this.paintSign(sg, '?'))); if (S.pod) S.pod.hide();
    if (E.slow != null) E.slow = 1; this.place(E, 0); if (E.cine) E.cine(false); E.snapCam(); },
  menu() { S.phase = 'menu'; },
  // (2026-12-03, Michal: "load everything the start needs while the loading screen is still showing; only leave it when the scene is fully ready; no
  // pop-in") behind the loading screen: the fonts, then the start view drawn for real until its far detail has settled (shaders compiled, textures
  // on the graphics card, the triangle guard at rest); at most 3.5 s. A frame that is not shown (a class phone waiting) cannot draw: it goes on at once.
  async warm(E) {
    try { if (document.fonts && document.fonts.ready) await Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 1500))]); } catch (e) { /* no fonts API */ }
    if (!innerWidth || document.hidden) return; S.lodK = 1;
    await new Promise((res) => { const t0 = performance.now(), tm = setTimeout(res, 3600); let n = 0, calm = 0, last = -1;
      const tick = () => { n++; calm = Math.abs(S.lodK - last) < 0.004 ? calm + 1 : 0; last = S.lodK; if ((n > 30 && calm > 14) || performance.now() - t0 > 3500) { clearTimeout(tm); res(); } else requestAnimationFrame(tick); }; requestAnimationFrame(tick); });
    S.warmK = S.lodK;
  },
  // the teacher's whiteboard (?cast=1): the broadcast (mtbcast.js) takes over the riders, the camera and the screen
  async cast(E) { const m = await import('./mtbcast.js?v=14'); S.cast = m.default; await S.cast.start(E, S.castX); },
  async run(E) {
    this.reset(E); S.phase = 'start'; E.snapCam();
    if (CLS) { try { window.parent.postMessage({ cls: 'ready' }, '*'); } catch (e) {} await E.until(() => S.clsGo); }   /* (the class race: every phone starts when the teacher presses START) */
    S.reveal = 0; S.revCut = false; S.lodSnap = true; E.snapCam();   /* (the countdown: first a look up the rock face from its foot, then from behind the riders at the gate) */
    E.banner('3', '', 700); await E.wait(0.8); E.banner('2', '', 700); await E.wait(0.8); E.banner('1', '', 700); await E.wait(0.8);
    E.banner('GO!', 'TAP THE RIGHT WORDS!', 1100); S.phase = 'ride'; S.shotT = 0; E.snapCam();
    // the questions in the order he meets them: 6 forks, 5 jumps, then the big drop
    const EV = [...FORKS.map((f, i) => ({ s: f - 33, kind: 'fork', i })), ...JUMPS.map((j, i) => ({ s: j - 19, kind: 'jump', i }))].sort((a, b) => a.s - b.s);
    for (const ev of EV) { await E.until(() => S.s >= ev.s); if (ev.kind === 'fork') await this.askFork(E, ev.i); else await this.askJump(E, ev.i); }
    await E.until(() => S.air && S.flight === 'drop'); await this.askDrop(E);
    await E.until(() => S.fin);
    E.banner('FINISH!', `${S.pts} points`, 2000); E.cine(true); try { E.sfx.cheer && E.sfx.cheer(); } catch (e) {}
    await E.until(() => S.v < 0.2); await E.wait(1.2);
    if (CLS) { E.cine(false); E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${E.fmtTime(S.finT)} s` }); return; }   /* (the class race: the board is on the teacher's screen) */
    { const fr = (S.racers || []).find((rc) => rc.friend); if (fr && !(E.friend && E.friend.fin)) { E.banner(`WAITING FOR ${fr.name.toUpperCase()}…`, 'they are still riding', 2600); const t0 = performance.now(); await E.until(() => (E.friend && E.friend.fin) || performance.now() - t0 > 25000); } }   /* (2 players: the podium and the board wait for the friend's real time) */
    const res = await this.podiumShow(E); E.cine(false);
    E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${res.place}${ORD[res.place - 1]} of ${res.n} · ${E.fmtTime(S.finT)} s` });
  },
  // the points (the Snowboard's rule): 100 for a right word, + 50 for every right word before it in a row (up to 9), + up to 40 for a quick answer
  score(E, r) { if (!r.ok || r.skipped) return 0; const streak = Math.min(9, Math.max(0, E.combo - 1)), fast = Math.round(40 * Math.max(0, 1 - (r.secs || 12) / 12)), pts = 100 + 50 * streak + fast;
    S.pts += pts; S.right++; const hb = document.getElementById('hudBig'); if (hb) { hb.classList.remove('bump'); void hb.offsetWidth; hb.classList.add('bump'); } return pts; },
  feedback(E, r) { const at = S.bike.root.position.clone().add(new THREE.Vector3(0, 1.7, 0)); if (r.skipped) return; if (r.ok) S.bike.smile(1.2); else S.bike.calm(); E.juice(r, at); if (!r.ok) { try { navigator.vibrate && navigator.vibrate([40, 40, 60]); } catch (e) {} } this.score(E, r); E.send({ p: cl(S.s / FIN, 0, 1), v: `${S.pts}` }); },
  paintSign(sg, text) { const m = sg.board.material[4]; const old = m.map; m.map = signTex(text); m.emissive = m.emissive || new THREE.Color(); m.emissive.setHex(0x000000); m.emissiveMap = null; m.needsUpdate = true; if (old) old.dispose(); },
  endCut(E) { if (S.cut) { S.cut = null; E.cine(false); E.snapCam(); } },
  // (2026-12-06 night, Michal: "it will speed you up, you can see it on the screen") a boost: white speed lines rush in from the edges and the
  // camera's lens widens for a moment; a slow-down (k < 0): the edges go dim and blue and the lens narrows
  speedFx(E, k) { void E; let el = document.getElementById('mtbSpeed'); if (!el) { const st = document.createElement('style'); st.textContent = SPEED_CSS; document.head.appendChild(st); el = document.createElement('div'); el.id = 'mtbSpeed'; el.innerHTML = '<i></i><i></i>'; document.body.appendChild(el); }
    el.className = ''; void el.offsetWidth; el.className = k > 0 ? 'go' : 'slow'; clearTimeout(el._t); el._t = setTimeout(() => { el.className = ''; }, k > 0 ? 1700 : 1300); S.fovKick = k > 0 ? 1 : -1; },
  // (2026-12-03, Michal: "the rider keeps riding towards the fork while the question is up, with a clear countdown or approach bar... if the player
  // hasn't answered by the fork, the rider automatically takes a wrong (slow) path; keep the time fair for kids") a fork: the question comes 33 m
  // before the split and he rides on towards it in slow motion (about 14 s); the bar under the question shrinks with the way left; the three words
  // are on the paths' signs too. The answer picks the path at once (an early answer rides the rest of the way at full speed).
  async askFork(E, i) {
    const f = FORKS[i], A0 = S.s; S.asking = true; S.qMode = { kind: 'fork', i, t: 0 }; this.endCut(E); let plan = null, late = false;
    const mk = (q) => { const right = S.forkFlow[i], others = [0, 1, 2].filter((l) => l !== right).sort(() => Math.random() - 0.5), laneOf = [];
      if (q) { let o = 0; q.words.forEach((w, k) => { laneOf[k] = k === q.correct ? right : others[o++]; }); q.words.forEach((w, k) => this.paintSign(S.signs[i][laneOf[k]], w.text)); } else laneOf.push(0, 1, 2);
      return { laneOf, right }; };
    forkBar(true, 1);
    E.until(() => { if (!S.asking || !S.qMode || S.qMode.kind !== 'fork' || S.qMode.i !== i || late) return true; forkBar(true, cl((f - 1 - S.s) / Math.max(1, f - 1 - A0), 0, 1)); if (S.s >= f - 1 && document.body.classList.contains('asking') && !document.querySelector('.blabel.off')) { late = true; E.cancelAsk(); return true; } return false; });
    const r = await E.ask({ tabs: 1, who: `FORK ${i + 1} OF ${FORKS.length}`, num: `${++S.qn}/12`, note: 'Pick the right word before the fork', slow: 0.25, onQ: (q) => { plan = mk(q); showCard(); } });
    forkBar(false, 0); if (!plan) plan = mk(null); S.plan[i] = plan;
    const lane = late ? [0, 1, 2].filter((l) => l !== plan.right)[Math.floor(Math.random() * 2)] : r.skipped || r.k == null ? plan.right : plan.laneOf[r.k]; S.lane = lane;
    const at3 = S.bike.root.position.clone().add(new THREE.Vector3(0, 2.4, 0));
    if (late) { E.combo = 0; E.pop('TOO SLOW!', at3, 'bad'); try { navigator.vibrate && navigator.vibrate([40, 40, 60]); } catch (e) {} } else this.feedback(E, r);
    const sg = S.signs[i][plan.right]; sg.board.material[4].emissive.setHex(0x3cff8a); sg.board.material[4].emissiveMap = sg.board.material[4].map; sg.board.material[4].needsUpdate = true; S.glow = { m: sg.board.material[4], t: r.ok ? 1.6 : 3.4 };
    if (r.ok && !late) { S.boostT = 1.8; S.boostN = 1; whoosh(0.55); this.speedFx(E, 1); E.pop('SPEED BOOST!', at3.clone().add(new THREE.Vector3(0, 0.5, 0)), 'perfect'); const p = S.bike.root.position; for (let k = 0; k < 3; k++) S.dust.emit(new THREE.Vector3(p.x, p.y + 0.6, p.z), 10, 0, 1.2, 0, 2.2, 0.09, 1); }
    else if (late || (!r.ok && !r.skipped)) { S.v *= 0.7; S.slowHit = 1.2; this.speedFx(E, -1); }   // (a wrong path, slow #1: at once; slow #2 is the path's obstacle)
    if (!r.ok && !late) await E.until(() => !document.body.classList.contains('asking'));   // (a wrong pick: the right word shows while he rides on)
    S.asking = false; S.qMode = null; E.slow = 1;
  },
  // a jump: the question on the run-in, in slow motion that waits (he holds just before the lip)
  // (2026-12-02, Michal: "make it ask you the question once you jump, not before") he takes off as usual; at the top of the flight he hangs there
  // (like the big drop) until the answer: right = a push up and a trick that grows with the streak; wrong = a flail and a wobbly landing
  // (2026-12-06, Michal: "when the player jumps, slow the character down, start the trick in slow motion, display a question the player must
  // answer; if answered correctly the trick completes and speed resumes, if not answered in time the character falls and respawns at the jump
  // start") he takes off; the world goes into slow motion and the trick for his streak STARTS at once, slowly (about 60% of it by the landing),
  // while the question is up with a TRICK bar for the time left (JQ_SECS). The slow motion is set every frame so the rest of the flight lasts
  // exactly the time left. Right = the trick finishes at full speed (a little push up), speed resumes; wrong = he bails out of it (a wobbly
  // landing, like before); no answer in time = he falls at the landing (TOO SLOW!), lies there a moment and starts again at the foot of the jump.
  // The teacher's whiteboard gets jq (the slowed trick), ts (how slow) and cts (how fast his clip runs), so it shows the same slow trick.
  async askJump(E, i) {
    await E.until(() => S.air && S.flight === 'jump' && S.jumpI === i);
    const bk = S.bike, idx = Math.min(TRICK_CLIPS.length - 1, Math.max(0, E.combo)), T0 = this.airtime(S.s, S.y, S.v, S.vy), cn = TRICK_CLIPS[idx];
    S.asking = true; S.qMode = { kind: 'jump', i, t: 0, T: JQ_SECS }; S.jqHold = true; S.airFreeze = false; this.endCut(E); let late = false;
    S.trick = { idx, t: 0, T: T0, slowDone: true, q: true };   // (the trick starts now, in the slow motion; slowDone: no extra slow-mo at its top)
    { const a = bk.acts[cn], dur = a ? a.getClip().duration : 1.2; bk.play(cn, 0.12, cl(0.6 * dur / Math.max(0.5, T0), 0.25, 1.6)); }
    forkBar(true, 1, 'TRICK'); const t0 = performance.now();
    E.until(() => {
      if (late || !S.qMode || S.qMode.kind !== 'jump' || S.qMode.i !== i) return true;
      const left = JQ_SECS - (performance.now() - t0) / 1000; S.qMode.t = JQ_SECS - left;
      if (!document.body.classList.contains('asking') || document.querySelector('.blabel.off')) return false;   /* (answered: the bar stays where it stopped) */
      forkBar(true, cl(left / JQ_SECS, 0, 1), 'TRICK');
      E.slow = cl(this.airtime(S.s, S.y, S.v, S.vy) / Math.max(0.25, left), 0.015, 0.6);   // (what is left of the flight spread over the time left)
      if (left <= 0) { late = true; E.cancelAsk(); return true; } return false; });
    const r = await E.ask({ tabs: 1, onQ: showCard, who: `JUMP ${i + 1} · ${JNAMES[i]}`, num: `${++S.qn}/12`, note: 'Right word = finish the trick!', size: 0.78, slow: cl(T0 / JQ_SECS, 0.015, 0.6), anchors(out) { E.around(S.bike.root.position.clone().add(new THREE.Vector3(0, 1.4, 0)), out, 1.8, 1.3); fitBubbles(E, this, out); } });
    if (late) { forkBar(false, 0); S.jqHold = false; S.asking = false; S.qMode = null; E.slow = 1; return this.jumpFall(E, i); }
    this.feedback(E, r);
    if (!r.ok) await E.until(() => !document.body.classList.contains('asking'));   /* (a wrong answer: the right word shows while he drifts on, then it is gone) */
    forkBar(false, 0); S.jqHold = false; S.asking = false; S.qMode = null; E.slow = 1;
    if (!S.air) return;   /* (landed already: nothing more to do) */
    if (r.ok) {   // the rest of the trick at full speed: a push up so there is air for it, the clip's rest spread over the new flight
      S.vy = Math.max(S.vy, 0) + 1.8; const T = this.airtime(S.s, S.y, S.v, S.vy), a = bk.acts[cn];
      if (S.trick) { S.trick.T = S.trick.t + T; }
      if (a && bk.cur === cn) { const dur = a.getClip().duration; a.timeScale = cl((dur - a.time) / Math.max(0.35, T - 0.05), 0.6, 3.2); } else bk.play(cn, 0.1, 1.2);
      E.pop(`${TRICKS[idx]}!`, S.bike.root.position.clone().add(new THREE.Vector3(0, 2.2, 0)), 'perfect');
    } else return this.jumpFall(E, i, true);   /* (2026-12-06 night, Michal: "if he answers late or wrong, he just falls badly, which will slow him down") */
  },
  // a wrong word or no answer in time: he comes down off the trick and falls badly at the landing, slides to a stop, gets up and rides on from
  // there (2026-12-06 night: no jump back to the foot of the jump any more: the fall itself is what costs the time, so the board shows one
  // smooth slow-down and restart instead of a rider vanishing)
  async jumpFall(E, i, wrong = false) {
    const bk = S.bike, at3 = bk.root.position.clone().add(new THREE.Vector3(0, 2.4, 0));
    E.combo = 0; if (!wrong) E.pop('TOO SLOW!', at3, 'bad'); try { navigator.vibrate && navigator.vibrate([60, 40, 120]); } catch (e) {}
    S.trick = null; S.hop = false; S.crash = { i, t: 0, ground: !S.air, roll: 0, side: Math.random() < 0.5 ? -1 : 1 }; bk.calm(); bk.play('bush_land', 0.08); if (!S.air) S.flight = null;
    await E.until(() => !S.crash);
  },
  // the fall, every frame: in the air he drops; on the ground the bike tips onto its side and slides to a stop (the speed melts away), he lies
  // there a moment, the bike comes back up and he pedals off from where he fell
  crashTick(E, dt, rdt) {
    const C = S.crash; if (!C) return; C.t += rdt;
    if (!C.ground) return;
    C.gt = (C.gt || 0) + rdt; const up = sstep(1.5, 2.3, C.gt), want = C.side * 1.32 * (1 - up); C.roll += (want - C.roll) * (1 - Math.exp(-(up > 0 ? 10 : 7) * rdt)); S.lean = C.roll;
    if (C.gt > 1.5 && !C.up) { C.up = true; S.bike.play(S.bike.acts.ready ? 'ready' : 'stand', 0.4); }
    if (C.gt > 2.4) {   // back on the bike: off he goes from here, slowly at first
      Object.assign(S, { crash: null, v: Math.max(S.v, 2.2), wob: 0, trick: null, hop: false, flight: null });
      S.bike.play('pedal', 0.3); E.pop('BACK ON THE BIKE!', S.bike.root.position.clone().add(new THREE.Vector3(0, 2.2, 0)), 'good');
    }
  },
  // the big drop: the question in the air in slow motion (2026-12-15, Michal: "at this point it stops ... make it slow mo"; it was frozen at the top):
  // like the jumps, the rest of the flight is spread over the time left (JQ_SECS, the bar shows it); too late = a soft roll-out
  async askDrop(E) {
    S.asking = true; S.qMode = { kind: 'drop', t: 0, T: JQ_SECS }; S.airFreeze = false; this.endCut(E); S.lodK = Math.min(S.lodK, 0.35); let late = false;
    const T0 = this.airtime(S.s, S.y, S.v, S.vy); forkBar(true, 1, 'LAND IT'); const t0 = performance.now();
    E.until(() => {
      if (late || !S.qMode || S.qMode.kind !== 'drop') return true;
      const left = JQ_SECS - (performance.now() - t0) / 1000; S.qMode.t = JQ_SECS - left;
      if (!document.body.classList.contains('asking') || document.querySelector('.blabel.off')) return false;   /* (answered: the bar stays where it stopped) */
      forkBar(true, cl(left / JQ_SECS, 0, 1), 'LAND IT');
      E.slow = S.air ? cl(this.airtime(S.s, S.y, S.v, S.vy) / Math.max(0.25, left), 0.015, 0.5) : 1;   // (what is left of the flight spread over the time left)
      if (left <= 0 || !S.air) { late = true; E.cancelAsk(); return true; } return false; });
    const r = await E.ask({ tabs: 1, onQ: showCard, who: 'THE BIG DROP', num: `${++S.qn}/12`, note: 'Last one: land it!', size: 0.8, slow: cl(T0 / JQ_SECS, 0.015, 0.5), anchors(out) { E.around(S.bike.root.position.clone().add(new THREE.Vector3(0, 1.4, 0)), out, 1.8, 1.3); fitBubbles(E, this, out); } });
    S.dropOk = !late && !!r.ok;
    if (late) { E.combo = 0; } else { this.feedback(E, r); if (!r.ok) await E.until(() => !document.body.classList.contains('asking')); }
    forkBar(false, 0); S.airFreeze = false; S.asking = false; S.qMode = null; E.slow = 1;
  },
  // how long a flight from here will last (for the tricks: they finish just before the landing)
  airtime(s, y, v, vy) { let t = 0, ss = s, yy = y, vv = vy; const w1 = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; for (let k = 0; k < 600; k++) { const dt = 1 / 120; wpos(ss, this.lineD(ss), w1); wpos(ss + 0.5, this.lineD(ss + 0.5), w2); const st = Math.max(0.5, Math.hypot(w2.x - w1.x, w2.z - w1.z) / 0.5); ss += v * dt / st; vv -= 9.8 * dt; yy += vv * dt; t += dt; if (yy <= this.rideY(ss) && vv < 0) break; } return t; },
  // the bike and Foxino at the trail position s
  place(E, rdt) {
    const bk = S.bike; if (!bk) return; const s = S.s, w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 };
    const dl = this.lineD(s); wpos(s, dl, w); wpos(s + 0.6, this.lineD(s + 0.6), w2); const yaw = Math.atan2(w2.x - w.x, w2.z - w.z);
    let dy = yaw - S.yaw; while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI; S.yaw += dy * (rdt ? 1 - Math.exp(-12 * rdt) : 1);
    // the wheels' contact: the front and back wheel heights give the pitch; in the air the bike follows its flight
    const half = bk.wb / 2, sf = s + half, sb = s - half, yf = this.rideY(sf), yb = this.rideY(sb);
    const gp = Math.atan2(yf - yb, bk.wb), ap = Math.atan2(S.vy, Math.max(4, S.v)) * 0.8;
    S.pitch = S.air ? S.pitch + (ap - S.pitch) * (rdt ? 1 - Math.exp(-4 * rdt) : 1) : gp;
    const y = S.air ? S.y : (yf + yb) / 2;
    const wob = S.wob > 0 ? 0.16 * Math.sin(S.uT.value * 13) * Math.min(1, S.wob) : 0;
    bk.root.position.set(w.x, y + S.sus, w.z); bk.root.rotation.set(-S.pitch, S.yaw, S.lean + wob, 'YXZ');
    bk.root.position.x -= Math.sin(S.yaw) * (bk.RA.z + bk.FA.z) / 2; bk.root.position.z -= Math.cos(S.yaw) * (bk.RA.z + bk.FA.z) / 2;   // (the wheels' midpoint over the trail position)
    if (S.trick && S.air) { const T = S.trick, u = cl(T.t / Math.max(0.3, T.T), 0, 1), e = sstep(0.06, 0.86, u), sn = Math.sin(Math.PI * cl(u / 0.9, 0, 1)); let rx = 0, ry = 0, rz = 0;
      void sn; if (T.idx === 5) ry = 2 * Math.PI * e;   /* (streak 6+: the superman clip with a full spin; the 360 and the backflip are in their own clips) */
      const C = _tc.set(0, 0.75, (bk.RA.z + bk.FA.z) / 2), qB = _tq.copy(bk.root.quaternion), qT = _tq2.setFromEuler(_te.set(rx, ry, rz, 'YXZ')); const a = C.clone().applyQuaternion(qB); bk.root.quaternion.multiply(qT); const b2 = C.clone().applyQuaternion(bk.root.quaternion); bk.root.position.add(a).sub(b2); }
    bk.steer(S.steer);
  },
  lineD(s) { const fw = forkW(s), dt = at(A_.DT, s) + START_SLOT.fox * (1 - sstep(-6, 22, s)); return fw > 0.0005 ? dt + (S.lane - 1) * LANE_W * fw : dt; },
  rideY(s) { return lineY(s, this.lineD(s)) + kickY(s, S.lane); },   /* (+ a fork path's wooden kicker) */
  update(E, dt, rdt) {
    if (!S.bike) return; if (CAST) { S.uT.value = E.T; if (S.cast) S.cast.update(E, dt, rdt); return; } const bk = S.bike, t = E.T; S.uT.value = t; let grade0 = 0;
    // riding: the speed from the slope (faster on steep parts, pedalling on the flats); the lane's surface slows him (rocks, mud)
    if (S.phase === 'ride' || S.phase === 'done') {
      const forkQ = !!(S.asking && S.qMode && S.qMode.kind === 'fork');   /* (a fork's question: everybody rides on in the same slow motion, the clock too) */
      if (S.phase === 'ride' && (!S.asking || forkQ)) S.time += dt;
      const fi = forkAt(S.s), plan = fi >= 0 ? S.plan[fi] : null, fx = fi >= 0 ? S.s - FORKS[fi] : -1, inZ = fx > ZA && fx < ZB, path = inZ ? LK[fi][S.lane] : '';
      const slowL = !!(inZ && plan && S.lane !== plan.right), kind = inZ ? path + (slowL ? '' : '+') : 'main'; S.laneKind = slowL ? (path === 'hill' ? 'rocks' : path) : 'main'; S.pathKind = path;   /* (the path he is on, and whether it is a wrong one: slow) */
      if (kind !== S.prevKind && inZ) { if (slowL) { S.wob = 1.6; bk.play(path === 'tunnel' ? 'tuck' : 'wobble', 0.15); snd(path === 'mud' ? 'squelch' : 'rattle', 0.8); E.pop(path === 'mud' ? 'STUCK IN THE MUD!' : path === 'tunnel' ? 'DUCK!' : 'ROCKY!', bk.root.position.clone().add(new THREE.Vector3(0, 2.3, 0)), 'bad'); }
        else { snd('whoosh', 0.4); if (path === 'tunnel') bk.play('tuck', 0.2); } } S.prevKind = kind;
      S.boostT = Math.max(0, S.boostT - dt); S.wob = Math.max(0, S.wob - dt);
      const g = -(this.rideY(S.s + 1.5) - this.rideY(S.s - 1.5)) / 3 - feat(S.s + 1.5) / 3 + feat(S.s - 1.5) / 3, grade = cl(at(A_.G, S.s) * 0.7 + g * 0.3, -0.1, 0.25);
      let vt = cl(8.0 + 36 * grade, 7.4, 15) * (slowL ? SLOW : 1);
      const onDrop = S.phase === 'ride' && S.s > SD0 + 1 && S.s < SD1 - 4; if (onDrop) { vt = Math.max(vt, RD_V); if (!S.dropFx) { S.dropFx = true; snd('whoosh', 0.7); } }   /* (the start drop: gravity does the work) */
      if (S.boostT > 0 && !slowL) vt += 4;
      if (forkQ) vt = Math.min(vt, 9);
      if (S.phase === 'done') vt = S.s > STOP - 4 ? 0 : Math.max(0, (STOP - S.s) * 0.5);
      if (S.crash) { vt = 0; if (S.crash.ground) S.v *= Math.exp(-3.2 * dt); }   /* (a fall: he slides to a stop) */
      if (!S.air) S.v += (vt - S.v) * (1 - Math.exp(-(vt < S.v ? (S.s < 90 && !forkQ && S.phase === 'ride' ? 0.4 : 1.1) : onDrop ? 1.9 : S.boostT > 0 ? 2.2 : 0.7) * dt));   /* (the speed from the drop lasts into the first bends) */
      const frozen = (S.freezeAt != null && S.s >= S.freezeAt) || (S.air && S.airFreeze && S.vy <= 0);   // (a jump's run-in and the drop's top: held until the answer)
      // advance along the spine: the line is longer than the spine where it wiggles
      // (2026-12-06 night: "every path will be the same length") in a fork every path is measured along the spine's own line, so all three take the same time
      const sdl = (q) => (forkW(q) > 0.0005 ? at(A_.DT, q) : this.lineD(q)), w1 = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; wpos(S.s, sdl(S.s), w1); wpos(S.s + 0.5, sdl(S.s + 0.5), w2); const stretch = Math.max(0.5, Math.hypot(w2.x - w1.x, w2.z - w1.z) / 0.5);
      const s0 = S.s; if (!frozen) S.s += S.v * dt / stretch;
      // flights: off each tabletop's lip and off the end of the boardwalk (the big drop); landing where the ground comes up to meet him
      const gy = this.rideY(S.s);
      if (!S.air) {
        let lip = null; for (const j of JUMPS) if (s0 < j + 5 && S.s >= j + 5) lip = j; const dropOff = s0 < DROP && S.s >= DROP;
        let kick = null; { const kf = forkAt(S.s); if (kf >= 0 && !S.crash) for (const ls of kickLips(kf, S.lane)) if (s0 < ls && S.s >= ls) kick = { fi: kf, second: ls - FORKS[kf] > 50, right: !!(S.plan[kf] && S.lane === S.plan[kf].right) }; }
        if (!S.air && !bk.busy()) { for (const j of JUMPS) { const tl = j + 5 - S.v * 0.28; if (s0 < tl && S.s >= tl && !(S.jumpPlan && !S.jumpPlan.ok)) bk.play('takeoff', 0.1); } if (s0 < DROP - S.v * 0.28 && S.s >= DROP - S.v * 0.28) bk.play('takeoff', 0.1); }
        if (lip != null || dropOff) { snd('whoosh', 0.35); S.air = true; S.y = this.rideY(s0); const slope = (this.rideY(s0) - this.rideY(s0 - 0.8)) / 0.8; S.vy = dropOff ? 2.6 : S.v * cl(slope, -0.2, 0.62) + 0.6; S.flight = dropOff ? 'drop' : 'jump'; S.jumpI = lip != null ? JUMPS.indexOf(lip) : -1; S.trick = null; S.hop = false;
          if (lip != null && S.jumpPlan) { const P2 = S.jumpPlan; S.jumpPlan = null;
            if (P2.ok) { S.vy += 0.9; S.trick = { idx: P2.idx, t: 0, T: this.airtime(s0, S.y, S.v, S.vy), slowDone: false }; { const cn = TRICK_CLIPS[P2.idx], a = bk.acts[cn], dur = a ? a.getClip().duration : 1.2; bk.play(cn, 0.12, cl(dur / Math.max(0.5, S.trick.T + 0.15), 0.7, 1.6)); } E.pop(`${TRICKS[P2.idx]}!`, S.bike.root.position.clone().add(new THREE.Vector3(0, 2.2, 0)), 'perfect'); }
            else { S.vy = 1.7; S.hop = true; S.v *= 0.8; bk.play('bush_land', 0.12); } }
          if (!S.trick && !S.hop) bk.play('air', 0.2); }
        else if (kick) {   // (a fork path's wooden kicker: a short flight, no question; on the right path a quick tabletop, and the second one's landing boosts)
          S.air = true; S.y = this.rideY(s0); const slope = (this.rideY(s0) - this.rideY(s0 - 0.6)) / 0.6; S.vy = S.v * cl(slope, 0, 0.5) * 0.85 + 0.5; S.flight = 'kick'; S.jumpI = -1; S.hop = false; S.kickBoost = kick.second;
          if (kick.right) { S.trick = { idx: 0, t: 0, T: this.airtime(s0, S.y, S.v, S.vy), slowDone: true }; const a = bk.acts.trick_tabletop, dur = a ? a.getClip().duration : 1.2; bk.play('trick_tabletop', 0.1, cl(dur / Math.max(0.4, S.trick.T + 0.1), 0.8, 2.4)); }
          else { S.trick = null; bk.play('air', 0.15); } snd('whoosh', 0.3); }
        else S.y = gy;
      }
      if (S.air && !frozen) { S.vy -= 9.8 * dt; S.y += S.vy * dt; if (S.trick) { S.trick.t += dt; if (!S.trick.slowDone && S.vy <= 0) { S.trick.slowDone = true; E.slow = 0.3; S.slowT = 0.45; } }
        if (S.jqHold && S.vy < 0 && S.y < gy + 0.3) { S.y = gy + 0.3; S.vy = Math.max(S.vy, -0.2); }   /* (a jump's question still up: he never lands before the time is out) */
        if (S.y <= gy && S.vy < 0) { S.air = false; const hit = Math.min(1, -S.vy / 8); snd('thump', 0.25 + 0.6 * hit); S.susV -= 2.2 * hit; S.land = 0.5; S.y = gy; E.shake(0.12 + 0.25 * hit); const p = bk.root.position, at = new THREE.Vector3(p.x, gy + 0.05, p.z);
          if (S.dust) for (let k = 0; k < 2; k++) S.dust.emit(at, 14, 0, 1.4, 0, 2.4, 0.16);
          if (S.crash) { S.crash.ground = true; S.trick = null; S.hop = false; S.flight = null; E.shake(0.45); snd('thump', 0.9); if (S.dust) for (let k = 0; k < 4; k++) S.dust.emit(at, 16, 0, 2.6, 0, 3.0, 0.18); }   /* (no answer in time: the fall) */
          else {
          if (S.trick) { S.poseSoft = 0.35; S.trick = null; bk.smile(1.6); } if (!S.hop) bk.play('land', 0.12);
          if (S.flight === 'kick') { if (S.kickBoost) { S.boostT = 1.8; S.boostN = (S.boostN || 0) + 1; whoosh(0.6); this.speedFx(E, 1); E.pop('BOOST ×2!', p.clone().add(new THREE.Vector3(0, 2.4, 0)), 'perfect'); } S.flight = null; S.kickBoost = false; }
          if (S.hop) { S.hop = false; S.wob = 1.5; for (let k = 0; k < 3; k++) S.dust.emit(at, 12, 0, 2.4, 0, 2.6, 0.13); E.pop('WOBBLE!', p.clone().add(new THREE.Vector3(0, 2.2, 0)), 'bad'); }
          if (S.flight === 'drop') { if (S.dropOk) { E.shake(0.65); for (let k = 0; k < 5; k++) S.dust.emit(at, 16, 0, 2.2, 0, 3.4, 0.2); E.pop('STOMPED IT!', p.clone().add(new THREE.Vector3(0, 2.4, 0)), 'perfect'); try { E.sfx.cheer && E.sfx.cheer(); } catch (e) {} }
            else { S.wob = 1.8; S.v *= 0.6; E.pop('ROLL-OUT', p.clone().add(new THREE.Vector3(0, 2.4, 0)), 'good'); } S.flight = null; } } } }
      // the finish line
      if (!S.fin && S.s >= FIN) { S.fin = true; S.finT = S.time; S.phase = 'done'; }
      // zones: a small call-out as he rides into each one
      const z = zoneAt(S.s); if (z !== S.zone && S.phase === 'ride') { S.zone = z; E.banner(ZONES[z].short, '', 1500); }
      // the cranks: pedalling when it is flat or he is slow; coasting with level pedals when it is steep or in the air
      const pedal = !S.air && !S.crash && (grade < 0.085 || S.v < vt - 0.6) && S.v > 0.3; grade0 = grade; S.pedalOn = pedal; S.vt = vt;
      if (pedal) S.crank += (S.v / bk.wr) / 2.4 * dt; else { const tgt = Math.round(S.crank / Math.PI) * Math.PI; S.crank += (tgt - S.crank) * (1 - Math.exp(-5 * dt)); }
      // the rock garden rattles him; the mud throws up brown spray
      if (!S.air && slowL && path === 'hill') { S.susV += (Math.random() - 0.5) * 18 * dt * S.v; if (Math.random() < dt * 6) S.dust.emit(bk.root.position.clone().setY(gy + 0.1), 3, 0, 1, 0, 1.2, 0.1); }
      if (!S.air && path === 'mud' && Math.random() < dt * (slowL ? 22 : 9)) { const p = bk.root.position; S.dust.emit(new THREE.Vector3(p.x, gy + 0.15, p.z), 3, 0, 2.2, 0, 1.4, 0.09); }
      if (!S.air && kind === 'main' && S.v > 9 && Math.random() < dt * 5) { const p = bk.root.position; S.dust.emit(new THREE.Vector3(p.x - Math.sin(S.yaw) * 0.5, gy + 0.05, p.z - Math.cos(S.yaw) * 0.5), 1, 0, 0.4, 0, 0.5, 0.12); }
    } else { S.v = 0; const tgt = 0; S.crank += (tgt - S.crank) * (1 - Math.exp(-5 * rdt)); S.y = this.rideY(S.s); }
    if (S.slowT > 0) { S.slowT -= rdt; if (S.slowT <= 0 && !S.asking) E.slow = 1; }
    if (S.glow) { S.glow.t -= rdt; const g = S.glow; g.m.emissiveIntensity = 0.55 + 0.45 * Math.sin(t * 9); if (g.t <= 0) { g.m.emissive.setHex(0); g.m.emissiveMap = null; g.m.needsUpdate = true; S.glow = null; } }
    // the suspension: a spring that the rollers and landings push
    const sTarget = 0; S.susV += (-(S.sus - sTarget) * 160 - S.susV * 14) * dt; S.sus += S.susV * dt; S.sus = cl(S.sus, -0.14, 0.08);
    if (!S.air) { const y0 = this.rideY(S.s - 0.4), y1 = this.rideY(S.s), y2 = this.rideY(S.s + 0.4), curv = (y0 - 2 * y1 + y2) / 0.16; S.susV -= curv * S.v * S.v * 0.0025; }
    // lean into the berms, the bars turned a little into the turn
    { const h0 = this.headAt(S.s - 1), h1 = this.headAt(S.s + 1); let dh = h1 - h0; if (dh > Math.PI) dh -= 2 * Math.PI; if (dh < -Math.PI) dh += 2 * Math.PI; const k = dh / 2;
      const want = S.air ? 0 : -cl(Math.atan(S.v * S.v * k / 9.8), -0.42, 0.42); S.lean += (want - S.lean) * (1 - Math.exp(-6 * dt)); S.steer += (cl(k * bk.wb * 2.2, -0.3, 0.3) - S.steer) * (1 - Math.exp(-8 * dt)); }
    this.crashTick(E, dt, rdt);
    S.hintS = S.s; if (S.phase !== 'podium') this.place(E, rdt);
    bk.spin(S.v, dt);
    this.riderAnim(E, dt, grade0); bk.mixer.update(dt); this.raceTick(E, dt, rdt);
    S.dust && S.dust.update(rdt);
    if (S.fallFoot && Math.random() < rdt * 22 && E.camera.position.distanceTo(S.fallFoot) < 140) S.dust.emit(S.fallFoot, 1, (Math.random() - 0.5) * 1.5, 0.9, (Math.random() - 0.5) * 1.5, 1.6, 0.55, 1);
    zoneMood(E, rdt); sndTick(E, dt, rdt); if (S.pod && S.pod.on) S.pod.update(E, rdt);
    this.lod(E); animalLife(E, t, dt); lifeTick(E, t, rdt); spotCheck(E, rdt); if (S.look) S.look.t -= rdt;
    E.hud(String(S.pts), S.phase === 'menu' || S.phase === 'start' ? 'MOUNTAIN BIKE' : `${ZONES[zoneAt(S.s)].name} · ${E.fmtTime(S.phase === 'done' ? S.finT : S.time)}`);
    E.progress(cl((S.s + 2) / (FIN + 2), 0, 1));
    if (S.phase === 'ride' || S.phase === 'done') { const jq = !!(S.qMode && S.qMode.kind === 'jump'), ca = bk.acts[bk.cur];
      E.send({ p: cl(S.s / FIN, 0, 1), v: `${S.pts}`, s: S.s, vv: S.v, lane: S.lane, air: S.air, y: S.y, clip: bk.cur, fin: S.fin, finT: S.finT, t: S.time, ask: S.asking, right: E.right, pts: S.pts, vy: S.vy, asked: E.asked, streak: E.combo, kind: S.laneKind, rider: MY_RIDER,
        // (the jump's slow-motion trick for the whiteboard: jq while the question is up, ts how slow the world is, cts how fast his clip really runs; crash/roll: a fall)
        jq: jq ? 1 : 0, ts: +E.timeScale.toFixed(3), cts: S.trick && ca ? +(ca.timeScale * E.timeScale).toFixed(3) : undefined, crash: S.crash ? 1 : 0, roll: S.crash ? +S.lean.toFixed(2) : undefined,
        // (2026-12-06 night, the board's smooth slow motion) ct: where his one-shot clip is (the board plays the same moment, in between too), tk: the
        // trick he is in, fz: held still (a question's freeze), bo: a speed boost on, sl: just slowed (a wrong path), up: getting up after a fall
        ct: ca && ONCE.has(bk.cur) ? +ca.time.toFixed(3) : undefined, tk: S.trick ? S.trick.idx : undefined, fz: (S.freezeAt != null && S.s >= S.freezeAt) || (S.air && S.airFreeze && S.vy <= 0) ? 1 : 0,
        bo: S.boostT > 0 ? (S.boostN || 1) : 0, sl: S.slowHit > 0 ? 1 : 0, up: S.crash && S.crash.up ? 1 : 0 }); }
    if (S.slowHit > 0) S.slowHit -= rdt;
    this.camera(E, rdt);
  },
  // the rider's clip: one-shots (take-off, tricks, landings, wobbles, spotting, the cheer) play out; otherwise the riding state, with hysteresis and a
  // 0.3 s minimum hold so it never flickers: pedal on the flats (its speed from the wheels), pump on rollers and berms, tuck when steep and fast, else stand
  riderAnim(E, dt, grade) {
    const R2 = S.bike; R2.curT += dt;
    if (S.phase === 'podium') return;
    if (S.phase === 'menu' || S.phase === 'start') { if (R2.cur !== 'idle_start') R2.play('idle_start', 0.3); return; }
    if (S.crash) return;   /* (a fall: the bail clip holds) */
    if (S.fin && S.v < 2) { if (R2.cur !== 'cheer') R2.play('cheer', 0.3); return; }
    if (S.air || R2.busy()) return;
    const inRoll = inRollers(S.s), lean = Math.abs(S.lean), cur = R2.cur, rdy = !!R2.acts.ready;
    // (2026-12-06, Michal: "make foxino on straight and before jump in prepared position") with a ride file that has the 'ready' clip (the attack
    // position: off the saddle, cranks level, knees and elbows bent, head up): always on a jump's or the drop's run-in, and on the straights instead of
    // standing; he pedals only to gain speed (slow, or well under the speed the trail wants). Without the clip: the old pedal / stand.
    let want = rdy ? 'ready' : 'stand';
    if (rdy && preJump(S.s)) want = 'ready';
    else if (S.pedalOn && S.v > 0.5 && (!rdy || S.v < 6 || S.v < (S.vt || 0) - 1.5)) want = 'pedal';
    else if (inRoll || lean > (cur === 'pump' ? 0.2 : 0.28)) want = 'pump';
    else if (grade > (cur === 'tuck' ? 0.1 : 0.125) && S.v > (cur === 'tuck' ? 10.5 : 11.5)) want = 'tuck';
    if (want === 'pedal') { const a = R2.acts.pedal; if (a) a.timeScale = cl((S.v / R2.wr) / (2 * Math.PI) / 2.4 * 0.8, 0.3, 2.2); }
    if (rdy) S.pedalOn = want === 'pedal';   /* (the freewheel tick instead of the pedal swish while he holds the ready position) */
    if (want !== cur && (R2.curT > 0.3 || ONCE.has(cur))) R2.play(want, want === 'ready' || cur === 'ready' ? 0.3 : 0.2, want === 'pedal' ? R2.acts.pedal.timeScale : 1);
  },
  // ---------- B6: the podium (the bike park, beside the trail): 1st on top cheering, 2nd and 3rd standing; an orbit round the winner ----------
  // (2026-12-03) the 3D podium scene (podium-mtb.js): everybody on the log podium by the finish, names and scores on wooden boards, then NEXT
  async podiumShow(E) {
    const order = this.finalOrder(E), f = E.friend || {}, me = order.findIndex((o) => o.me) + 1; if (!S.pod) return { place: me, n: order.length };
    const myName = (QS.get('name') || '').slice(0, 12) || 'You';
    const list = order.map((o) => (o.me ? { name: myName, rider: 'fox', score: `${S.pts} pts`, sub: `${E.right}/${E.asked} right`, me: true, R: S.bike }
      : { name: o.rc.name, rider: o.rc.def.head, score: o.rc.friend ? `${f.pts ?? '–'} pts` : '', sub: `${o.fin ? '' : '~'}${E.fmtTime(o.t)} s`, R: o.rc.R }));
    S.phase = 'podium'; S.lodK = Math.min(S.lodK, 0.45); await S.pod.show(E, list);
    const win = order[0]; E.banner(`${(win.me ? myName : win.rc.name).toUpperCase()} WIN${win.me && myName === 'You' ? '' : 'S'}!`, '', 2400); try { E.sfx.cheer && E.sfx.cheer(); } catch (e) {}
    await S.pod.next(E, /[?&]bot=/.test(location.search) || window.__mtbAuto ? 6000 : 30000);
    return { place: me, n: order.length };
  },
  // a student's phone in a class race: the whole class's podium, sent by the teacher's screen when the race is over
  async clsPodium(E, m) {
    if (!S.pod || !Array.isArray(m.list)) return; const fmt = (t) => (t == null ? '' : `${E.fmtTime(t)} s`);
    const list = m.list.map((o) => ({ name: o.name, rider: RIDER_FILES[o.rider] ? o.rider : 'fox', score: `${o.pts} pts`, sub: fmt(o.time), me: o.id === m.me, helm: o.id === m.me ? MY_HELM : o.helm | 0, R: o.id === m.me ? S.bike : null }));
    document.getElementById('end').classList.add('hidden'); document.getElementById('hud').classList.add('hidden'); S.phase = 'podium'; S.lodK = Math.min(S.lodK || 0.45, 0.45); await S.pod.show(E, list, { hold: 4 });
    const w = list[0]; if (w) E.banner(`${String(w.name).toUpperCase()} WINS!`, 'the class race', 2600);
  },
  // ---------- B5: the race ----------
  // each rival rides the same trail by the same rules as Foxino (speed from the slope, lanes, jumps, landings) with its own pace; frozen while a
  // question is up (the ride clock stops then too); passing with a soft sideways step; only the nearest one casts a shadow. In a party the friend
  // rides as Holly, placed from their own phone's state.
  raceTick(E, dt, rdt) {
    if (CLS) { this.raceUi(E, rdt); return; }
    if (!S.racers || !S.racers.length) return; if (S.phase === 'podium') { for (const rc of S.racers) rc.R.mixer.update(dt); return; } const hold = S.asking && !(S.qMode && S.qMode.kind === 'fork'), P = S.bike.root.position, w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 };
    if ((S.phase === 'ride' || S.phase === 'done') && !hold) S.clock += dt;
    let nearest = null, nd = 1e9;
    for (const rc of S.racers) { const st = rc.st, R2 = rc.R, def = rc.def;
      if (rc.friend) { this.friendTick(E, rc, rdt); }
      else if (S.phase === 'ride' || S.phase === 'done') {
        if (!hold) {
          const fi = forkAt(st.s); if (fi >= 0 && st.fork !== fi && st.s - FORKS[fi] < 2) { st.fork = fi; st.lane = st.forkLane[fi]; }
          const fx2 = fi >= 0 ? st.s - FORKS[fi] : -1, slow2 = fx2 > ZA && fx2 < ZB && st.lane !== S.forkFlow[fi], kind = slow2 ? LK[fi][st.lane] : 'main'; if (kind !== st.kind && slow2) { st.wob = 1.5; R2.play(kind === 'tunnel' ? 'tuck' : 'wobble', 0.15); } st.kind = kind; st.wob = Math.max(0, st.wob - dt);
          const sl = -(this.rideYFor(st, st.s + 1.5) - this.rideYFor(st, st.s - 1.5)) / 3 - feat(st.s + 1.5) / 3 + feat(st.s - 1.5) / 3, g = cl(at(A_.G, st.s) * 0.7 + sl * 0.3, -0.1, 0.25);
          const onDrop2 = st.s > SD0 + 1 && st.s < SD1 - 4; let vt = def.pace(onDrop2 ? RD_V : cl(8.0 + 36 * g, 7.4, 15), g) * (slow2 ? SLOW : 1); st.g = g;
          if (st.fin) vt = Math.max(0, (STOP - 5 - rc.i * 2.5 - st.s) * 0.5);
          if (!st.air) st.v += (vt - st.v) * (1 - Math.exp(-(vt < st.v ? (st.s < 90 && !st.fin ? 0.4 : 1.1) : onDrop2 ? 1.9 : 0.7) * dt));
          if (forkW(st.s) > 0.0005) { wpos(st.s, at(A_.DT, st.s), w); wpos(st.s + 0.5, at(A_.DT, st.s + 0.5), w2); } else { this.lineFor(st, st.s, w); this.lineFor(st, st.s + 0.5, w2); } const stretch = Math.max(0.5, Math.hypot(w2.x - w.x, w2.z - w.z) / 0.5), s0 = st.s; st.s += st.v * dt / stretch;
          const gy = this.rideYFor(st, st.s);
          if (!st.air) { let lip = -1; JUMPS.forEach((j, ji) => { if (s0 < j + 5 && st.s >= j + 5) lip = ji; const tl = j + 5 - st.v * 0.28; if (s0 < tl && st.s >= tl) R2.play('takeoff', 0.1); }); const drop = s0 < DROP && st.s >= DROP;
            let kk = false; { const kf = forkAt(st.s); if (kf >= 0) for (const ls of kickLips(kf, st.lane)) if (s0 < ls && st.s >= ls) kk = true; }   /* (a fork path's kicker: a short flight) */
            if (lip >= 0 || drop || kk) { st.air = true; st.y = this.rideYFor(st, s0); const slope = (this.rideYFor(st, s0) - this.rideYFor(st, s0 - (kk ? 0.6 : 0.8))) / (kk ? 0.6 : 0.8); st.vy = drop ? 2.4 : kk ? st.v * cl(slope, 0, 0.5) * 0.85 + 0.5 : st.v * cl(slope, -0.2, 0.62) + 0.6; st.trick = null;
              const tk = lip >= 0 ? st.tricks[lip] : -1; if (tk >= 0) { st.vy += 0.6; const T = this.airtime(s0, st.y, st.v, st.vy), a = R2.acts[TRICK_CLIPS[tk]]; st.trick = tk; R2.play(TRICK_CLIPS[tk], 0.12, cl((a ? a.getClip().duration : 1.2) / Math.max(0.5, T + 0.15), 0.7, 1.6)); } else R2.play('air', 0.2); }
            else st.y = gy; }
          if (st.air) { st.vy -= 9.8 * dt; st.y += st.vy * dt; if (st.y <= gy && st.vy < 0) { st.air = false; st.y = gy; st.trick = null; R2.play('land', 0.12); } }
          if (!st.fin && st.s >= FIN) { st.fin = true; st.finT = S.clock; }
          // passing: a soft step sideways when someone is close beside (never through each other)
          let want = 0; for (const o of S.racers.concat([{ me: true }])) { if (o === rc) continue; const os = o.me ? S.s : o.st.s, od = o.me ? this.lineD(S.s) : this.dFor(o.st, o.st.s); if (Math.abs(os - st.s) < 3.2 && Math.abs(od - this.dFor(st, st.s) + st.off) < 1.1) want = (this.dFor(st, st.s) - st.off >= od ? 1 : -1) * 1.05; } st.off += (want - st.off) * (1 - Math.exp(-2.5 * dt));
          // the clip: one-shots play out; otherwise pedal / pump / tuck / stand (hysteresis, 0.3 s hold)
          if (!st.air && !R2.busy()) { const cur = R2.cur, inRoll = inRollers(st.s); const rdyC = !!R2.acts.ready; let wantC = rdyC ? 'ready' : 'stand';   /* (a rival whose ride file has 'ready': the same rule as the player) */
            if (st.fin && st.v < 1.5) wantC = 'stand'; else if (rdyC && preJump(st.s)) wantC = 'ready'; else if ((g < 0.085 || st.v < vt - 0.6) && (!rdyC || st.v < 6 || st.v < vt - 1.5)) wantC = 'pedal'; else if (inRoll) wantC = 'pump'; else if (g > (cur === 'tuck' ? 0.1 : 0.125) && st.v > 11) wantC = 'tuck';
            if (wantC === 'pedal' && R2.acts.pedal) R2.acts.pedal.timeScale = cl((st.v / R2.wr) / (2 * Math.PI) / 2.4 * 0.8, 0.3, 2.2);
            R2.curT += dt; if (wantC !== cur && (R2.curT > 0.3 || ONCE.has(cur))) R2.play(wantC, 0.2, wantC === 'pedal' ? R2.acts.pedal.timeScale : 1); }
        }
      } else { st.s = -14; st.y = this.rideYFor(st, st.s); }
      this.placeRacer(rc);
      const cd = R2.root.position.distanceTo(E.camera.position); R2.setFar(cd > 12); R2.root.visible = cd < 230 && cd > 3.4 && !(S.cut && S.cut.dyn === 'eagle');   /* (the eagle shot: the riders far below would only be specks) */   /* (never a rider filling the lens) */ if (R2.root.visible && !(hold && (S.phase === 'ride'))) R2.mixer.update(rc.friend ? rdt : dt);
      const pd = R2.root.position.distanceTo(P); if (pd < nd) { nd = pd; nearest = rc; } }
    // only the nearest rival casts a shadow
    for (const rc of S.racers) { const c = rc === nearest && nd < 12 && !S.asking;   /* (no rival shadow while a question is up: the bubbles need the room) */ if (rc.cast !== c) { rc.cast = c; rc.R.sc.traverse((o) => { if (o.isMesh) o.castShadow = c && o.isSkinnedMesh; }); } }   /* (the rider's body only: the bike's shadow is left out to keep the frame under 100k) */
    this.raceUi(E, rdt);
  },
  // (2026-12-06, Michal: "players must stay in their assigned lanes without lagging between lanes, and must not overlap") keepSlot (the
  // whiteboard's riders): the lane across the trail (slot) stays for the whole race, a little narrower on a fork's path; the solo game's
  // rivals still fan out at the start only
  dFor(st, s) { const fw = forkW(s), k = st.keepSlot ? 1 - 0.3 * fw : 1 - sstep(-6, 22, s), dt = at(A_.DT, s) + (st.slot || 0) * k; return (fw > 0.0005 ? dt + (st.lane - 1) * LANE_W * fw : dt) + (st.off || 0); },
  lineFor(st, s, out) { return wpos(s, this.dFor(st, s), out); },
  rideYFor(st, s) { return surf(s, this.dFor(st, s)) + kickY(s, st.lane ?? 1); },   /* (2026-12-03, Michal: "the players bug into the ground": a rider pushed sideways by a pass rode at his line's height, up to half a metre under or over the banked trail; now the surface under his own wheels) */
  placeRacer(rc) {
    const st = rc.st, R2 = rc.R, w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; this.lineFor(st, st.s, w); this.lineFor(st, st.s + 0.6, w2); const yaw = Math.atan2(w2.x - w.x, w2.z - w.z);
    const yf = this.rideYFor(st, st.s + R2.wb / 2), yb = this.rideYFor(st, st.s - R2.wb / 2), pitch = st.air ? Math.atan2(st.vy, Math.max(4, st.v)) * 0.8 : Math.atan2(yf - yb, R2.wb);
    const h0 = this.headFor(st, st.s - 1), h1 = this.headFor(st, st.s + 1); let dh = h1 - h0; if (dh > Math.PI) dh -= 2 * Math.PI; if (dh < -Math.PI) dh += 2 * Math.PI;
    const lean = st.roll != null ? st.roll : st.air ? 0 : -cl(Math.atan(st.v * st.v * dh / 2 / 9.8), -0.42, 0.42); st.lean = (st.lean || 0) + (lean - (st.lean || 0)) * 0.15;   /* (roll: a phone's fall, the bike on its side) */
    let py = st.air ? st.y : Math.max((yf + yb) / 2, this.rideYFor(st, st.s)); const pdt = rc.dt || 1 / 60;
    if (st.yd != null && Math.abs(st.yd - py) < 3) { if (!st.air) { const fall = st.yd + (st.vyd || 0) * pdt - 9.8 * pdt * pdt; if (st.fallG || st.yd + (st.vyd || 0) * pdt - py > 0.12) { st.fallG = fall > py + 0.001; py = Math.max(py, fall); } } else st.fallG = false; st.vyd = (py - st.yd) / pdt; } else { st.vyd = 0; st.fallG = false; }   /* (2026-12-07, Michal: "the players are jumping on the straight": the fall with gravity was on everywhere, so every roller's crest threw the rider a few cm into the air and he landed in its dip with a jolt. Now only where the ground really drops away in one frame (more than 12 cm: a kicker's end, a deck's edge); on the rollers he follows the ground) */
    st.yd = py;   /* (2026-12-06 night: where the ground falls away (a kicker's end, a deck's edge, a landing a frame early) the rider falls onto it with gravity, never a one-frame snap) */
    R2.root.position.set(w.x, py, w.z);   /* (never under the ground beneath the rider: the front wheel off a kicker's end no longer pulled the rider down before the takeoff) */ R2.root.rotation.set(-pitch, yaw, st.lean + (st.wob > 0 ? 0.14 * Math.sin(S.uT.value * 12) * Math.min(1, st.wob) : 0), 'YXZ'); R2.spin(rc.spinV != null ? rc.spinV : rc.friend ? st.v * 0.9 : (S.asking ? 0 : st.v), rc.dt || 1 / 60); R2.steer(cl(dh / 2 * R2.wb * 2.2, -0.17, 0.17));
  },
  headFor(st, s) { const a = { x: 0, z: 0 }, b = { x: 0, z: 0 }; this.lineFor(st, s - 0.3, a); this.lineFor(st, s + 0.3, b); return Math.atan2(b.x - a.x, b.z - a.z); },
  // the friend (2 players): their own phone's state, smoothed
  friendTick(E, rc, rdt) {
    const st = rc.st, f = E.friend; if (!f || f.s == null) { st.s = -14; return; }
    const lag = f.at ? 0 : 0; void lag; const tgt = f.s + (f.air || f.fin || f.ask ? 0 : (f.vv || 0) * 0.2);
    st.s += (tgt - st.s) * (1 - Math.exp(-5 * rdt)); st.v = f.vv || 0; st.lane = f.lane ?? 1; st.air = !!f.air; if (f.air && f.y != null) st.y += (f.y - st.y) * (1 - Math.exp(-10 * rdt)); st.fin = !!f.fin; st.finT = f.finT || 0;
    if (f.clip && f.clip !== rc.R.cur && rc.R.acts[f.clip]) rc.R.play(f.clip, 0.2, f.clip === 'pedal' ? cl((st.v / rc.R.wr) / (2 * Math.PI) / 2.4 * 0.8, 0.3, 2.2) : 1);
  },
  // the race on screen: the place pill, the heads on the progress bar, the look back, the overtakes
  raceUi(E, rdt) {
    if (!S.posEl) return; const racing = S.phase === 'ride' || S.phase === 'done', order = this.order(); mapTick(racing); const me = CLS ? (S.clsPos ? S.clsPos.p : 0) : order.findIndex((o) => o.me) + 1;
    const txt = !racing ? '' : CLS ? (S.clsPos ? `<b>P${me}</b><small>/ ${S.clsPos.n}</small>` : '') : `<b>${me}${ORD[me - 1]}</b><small>of ${order.length}</small>`; if (S.posEl._t !== txt) { S.posEl._t = txt; S.posEl.innerHTML = txt; S.posEl.classList.toggle('on', !!txt); if (racing && S.posLast && S.posLast !== me) { S.posEl.classList.remove('bump'); void S.posEl.offsetWidth; S.posEl.classList.add('bump'); } S.posLast = me; }
    for (const rc of S.racers) if (rc.head) rc.head.style.left = `${cl((rc.st.s + 2) / (FIN + 2), 0, 1) * 100}%`;
    if (!racing) return;
    // look back when a rival is right behind
    S.lookT = Math.max(0, S.lookT - rdt); const bk = S.bike; if (!S.asking && !S.air && S.lookT <= 0 && !bk.busy() && S.racers.some((rc) => rc.st.s < S.s - 0.4 && rc.st.s > S.s - 3.2)) { bk.play('look_back', 0.2); S.lookT = 7; }
    // overtakes: a short call-out (never during a question, never over its card)
    if (S.raceToast) { S.raceToast.t -= rdt; S.toastEl.classList.toggle('show', S.raceToast.t > 0 && !S.asking); if (S.raceToast.t <= 0) S.raceToast = null; }
    for (const rc of S.racers) { const ahead = rc.st.s > S.s; if (rc.st.prevAhead == null) { rc.st.prevAhead = ahead; continue; } if (ahead === rc.st.prevAhead) continue; rc.st.prevAhead = ahead;
      if (S.asking || S.fin || rc.st.fin || Math.abs(rc.st.s - S.s) > 6 || S.s < 8 || (S.raceToast && S.raceToast.t > 1.2)) continue;
      S.toastEl.innerHTML = ahead ? `<i style="background-image:url(ui/mtb/head-${rc.def.head}.webp)"></i>${rc.name} overtakes!` : `<i style="background-image:url(ui/mtb/head-fox.webp)"></i>You pass ${rc.name}!`; S.toastEl.classList.toggle('good', !ahead); S.raceToast = { t: 1.8 }; }
  },
  // the order: the riders home by their ride clock, the rest by how far along they are
  order() { const L2 = [{ me: true, s: S.s, fin: S.fin, finT: S.finT }, ...S.racers.map((rc) => ({ rc, s: rc.st.s, fin: rc.st.fin, finT: rc.st.finT }))];
    return L2.sort((a, b) => (a.fin && b.fin ? a.finT - b.finT : a.fin ? -1 : b.fin ? 1 : b.s - a.s)); },
  // the final order (the podium and the board): riders home by their ride clock, the rest by when they will get there
  finalOrder(E) { const eta = (o) => (o.fin ? o.finT : o.me ? S.finT : o.rc.friend ? (E.friend && E.friend.t != null ? E.friend.t + (FIN - o.s) / Math.max(4, E.friend.vv || 8) : S.clock + (FIN - o.s) / 8) : S.clock + (FIN - o.s) / Math.max(4, o.rc.st.v || 8));
    return [{ me: true, s: S.s, fin: true, finT: S.finT }, ...S.racers.map((rc) => ({ rc, s: rc.st.s, fin: rc.st.fin, finT: rc.st.finT }))].map((o) => ({ ...o, t: eta(o) })).sort((a, b) => a.t - b.t); },
  // the results board: place, ride time, right answers, points, stars; then the Nature Book
  results(E) {
    return new Promise((res) => {
      const L2 = this.finalOrder(E);
      const place = L2.findIndex((o) => o.me) + 1, right = E.right, stars = right >= 10 ? 3 : right >= 7 ? 2 : right >= 4 ? 1 : 0, f = E.friend || {};
      const el = document.createElement('div'); el.className = 'mtbBook mtbRes';
      el.innerHTML = `<div class="bk"><h3>RACE RESULTS</h3><p class="sub">${place === 1 ? 'You won the race!' : `You finished ${place}${ORD[place - 1]}!`}</p><ol class="rows">${L2.map((o, i) => { const nm = o.me ? 'Foxino (you)' : o.rc.name, hd = o.me ? 'fox' : o.rc.def.head, extra = o.me ? `<em>${right}/${E.asked} right · ${S.pts} pts</em>` : o.rc.friend ? `<em>${f.right ?? '–'}/12 right · ${f.pts ?? '–'} pts</em>` : '';
        return `<li class="${o.me ? 'me' : ''}"><b>${i + 1}${ORD[i]}</b><i style="background-image:url(ui/mtb/head-${hd}.webp)"></i><span>${nm}${extra}</span><u>${o.fin || o.me ? '' : '~'}${E.fmtTime(o.t)} s</u></li>`; }).join('')}</ol>
        <div class="stars">${'★'.repeat(stars)}<s>${'★'.repeat(3 - stars)}</s></div><button type="button" class="go">NEXT ›</button></div>`;
      document.body.appendChild(el); const done = () => { el.remove(); res({ place, n: L2.length }); }; el.querySelector('.go').onclick = done; if (/[?&]bot=/.test(location.search) || window.__mtbAuto) setTimeout(done, 2600); else setTimeout(done, 30000);
    });
  },
  headAt(s) { const w1 = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; wpos(s - 0.3, this.lineD(s - 0.3), w1); wpos(s + 0.3, this.lineD(s + 0.3), w2); return Math.atan2(w2.x - w1.x, w2.z - w1.z); },
  // what is drawn: by each 40 m chunk's distance from the camera; trees near the camera in detail, the rest as simple shapes
  lod(E, at3 = null) {
    const cp = at3 || E.camera.position, w = { x: 0, z: 0 }; S.lodT = (S.lodT || 0) + 1;   /* (every frame: a camera cut or snap never shows a frame of everything) */
    // (the triangle guard: a view that goes over ~90k draws the far trees and hills a little nearer until it is back under; max 100k per frame)
    S.lodK = S.lodK || 0.6; if (at3) { /* (a cut: decide for the new camera now, no guard step) */ } else if (S.lodK > QL.dist) S.lodK = QL.dist;   /* (the graphics level's draw distance: Low and Medium never draw the far forest as far as High) */
    else if (S.lodFast === -1) S.lodFast = 12;   /* (the frame of a camera switch: its triangle count is still the old shot's) */
    else if (S.lodFast > 0) { S.lodFast--; if (E.tris > 1000) S.lodK = Math.max(0.14, Math.min(1, S.lodK * Math.max(0.72, Math.min(1.3, Math.sqrt(72000 / E.tris))))); }   /* (2026-12-04, Michal's recording: for the dozen frames after a camera switch the tree distance jumps straight to what the new view can carry (a fifth of a second), instead of creeping there over a second or two) */
    else if (E.tris > 88000) S.lodK = Math.max(0.11, S.lodK - 0.1);   /* (a heavy frame: pull in at once, as before) */ else if (E.tris > 78000) S.lodK = Math.max(0.18, S.lodK * 0.97);   /* (2026-12-04, Michal's recording: the guard used to take a tenth off in one step at 76k and give it back very slowly, so the forest kept thinning out and filling up; now it eases down 3 % a frame, holds between 68k and 78k, and grows 2 % a frame below) */ else if (E.tris < 68000) S.lodK = Math.min(1, S.lodK * 1.02 + 0.002);
    for (const C of S.chunks) { if (!C) continue; wpos(C.s, at(A_.DT, C.s), w); const d = Math.max(0, Math.hypot(w.x - cp.x, (lineY(C.s, 0) - cp.y) * 0.5, w.z - cp.z) - CH * 0.6) / S.lodK, q = /[?&]mtblod=all/.test(location.search);
      if (C.ground) for (const m of C.ground) m.visible = d < (m.userData.band === 'mid' ? 300 : 380) || q; for (const m of C.ribbon) m.visible = d < 190 || q;
      for (const m of C.near) { m.visible = d < 36 || q; m.castShadow = d < 12; }   /* (2026-12-02: with the deep forest, only the trees round him cast shadows) */ for (const m of C.far) m.visible = (d >= 36 && d < 260) && !q; for (const m of C.band) m.visible = d < 235 || q;
      for (const m of C.grass) m.visible = d < 56 || q; for (const m of C.rocks) m.visible = d < 170 || q; }
  },
  camera(E, rdt) {
    const bk = S.bike, P = bk.root.position.clone(), yaw = S.yaw, fw = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)), pr = innerWidth < innerHeight; S.shotT += rdt;
    let pos, look, k = 5, fov = 60;
    const test = /[?&]mtbcam=(\w+)/.exec(location.search);
    if (S.phase === 'podium' && S.pod && S.pod.on) { S.pod.camera(E); return; }   /* (the podium scene has its own camera) */
    if (S.phase === 'start' && S.reveal != null) S.reveal += rdt;
    const rv = S.phase === 'start' && S.reveal != null ? (S.reveal < 1.5 ? 1 : 2) : 0; if (rv === 2 && !S.revCut) { S.revCut = true; S.lodSnap = true; E.snapCam(); }
    if (rv === 1) { const u = S.reveal / 1.5, sa = 46 - 9 * u, da = at(A_.DT, sa) + 4.5 - 2 * u, w = { x: 0, z: 0 }; wpos(sa, da, w); pos = new THREE.Vector3(w.x, Math.max(ground(sa, da), lineY(sa, da)) + 2.6 + 1.6 * u, w.z); wpos(-3, at(A_.DT, -3), w); look = new THREE.Vector3(w.x, lineY(-3, at(A_.DT, -3)) + 4.5, w.z); k = 40; fov = pr ? 58 : 46; }
    else if (S.phase === 'menu' || (S.phase === 'start' && rv === 0)) {   // the start: in front of him on the platform, the grandstand behind, looking back
      const C0 = { x: 0, z: 0 }; wpos(-14, at(A_.DT, -14), C0); const Cv = new THREE.Vector3(C0.x, lineY(-14, at(A_.DT, -14)), C0.z), rt = new THREE.Vector3(-fw.z, 0, fw.x); const far = pr ? Math.max(5.6, 2.75 / Math.tan(Math.atan(Math.tan(32 * Math.PI / 180) * innerWidth / innerHeight))) : 5.6; pos = Cv.clone().addScaledVector(fw, far).add(new THREE.Vector3(0, pr ? 1.75 : 1.6, 0)).addScaledVector(rt, 0); look = Cv.clone().add(new THREE.Vector3(0, pr ? 1.15 : 1.0, 0)).addScaledVector(fw, -3);   /* (B6: closer and lower: the four riders twice as big) */   /* (a phone: far enough back that all four riders fit) */ k = 3; fov = 56;
    } else {
      // the director's cuts (one each, fixed trackside cameras); the rest of the time the close chase camera
      if (!S.cut && S.phase === 'ride') S.lodKride = S.lodK;   /* (how much the normal riding view shows: a trackside shot gives it back when it ends) */
      if (!S.cut && S.phase === 'ride' && !test && !S.asking && !S.qMode) for (const c of S.cutSpots) if (!S.cutsDone.has(c.id) && S.s >= c.from && S.s < c.from + 6 && !(c.dyn !== 'eagle' && S.racers && S.racers.filter((rc) => Math.abs(rc.st.s - S.s) < 25).length >= 2)) {   /* (B8: no trackside shot at all while 2+ rivals are near him: the whole pack in one frame breaks 100k) */   /* (B6: no side shot of a jump when the pack is bunched round him: four riders in one frame would break the 100k budget) */ S.cut = c; S.cutsDone.add(c.id); E.snapCam(); E.cine(true); S.lodK = Math.min(S.lodK, 0.18); S.lodSnap = true; break; }
      if (S.cut && (S.s > S.cut.to || (S.cut.jump && !S.air && S.s > S.cut.to - 18 && S.s > S.cut.from + 22))) { S.cut = null; E.snapCam(); E.cine(false); S.lodK = S.lodKride || S.lodK;   /* (2026-12-04, Michal: back from a trackside shot the forest no longer starts thin and fills up again: the riding view shows what it showed before the cut) */ S.lodSnap = true; }
      if (S.qMode && S.qMode.kind === 'forkcam') { const f = FORKS[S.qMode.i], w = { x: 0, z: 0 }, pr2 = innerWidth < innerHeight, a = f - (pr2 ? 7.5 : 6.5), b = f + 10; wpos(a, at(A_.DT, a) + 1.2, w); pos = new THREE.Vector3(w.x, lineY(a, at(A_.DT, a)) + (pr2 ? 2.9 : 2.4), w.z); wpos(b, at(A_.DT, b) + 1.75, w); look = new THREE.Vector3(w.x, lineY(b, at(A_.DT, b)) + (pr2 ? -0.7 : 1.2), w.z); k = 3.2; fov = pr2 ? 68 : 60; }   /* (2026-12-03: a phone looks a little lower: he and the signs sit above the answer boards) */
      else if (S.qMode && S.qMode.kind === 'drop') { const rt = new THREE.Vector3(fw.z, 0, -fw.x); pos = P.clone().addScaledVector(rt, -4.6).addScaledVector(fw, 3.2).add(new THREE.Vector3(0, 0.6, 0)); look = P.clone().add(new THREE.Vector3(0, 1.0, 0)).addScaledVector(fw, 0.6); k = 3; fov = pr ? 62 : 54; }
      else if (S.cut && S.cut.dyn === 'eagle' && S.animals && S.animals.eagle) { const eg = S.animals.eagle.root, a = S.uT.value * 0.22 + S.animals.eagle.ph, dir = new THREE.Vector3(-Math.sin(a), 0, Math.cos(a));   /* (B6: following the eagle over the valley) */
        pos = eg.position.clone().addScaledVector(dir, -7.5).add(new THREE.Vector3(0, 2.6, 0)); look = eg.position.clone().addScaledVector(dir, 3); k = 12; fov = 50; }
      else if (S.cut && S.cut.dyn === 'falls' && S.fallFoot) { const u = cl((S.s - S.cut.from) / (S.cut.to - S.cut.from), 0, 1), w = { x: 0, z: 0 }; wpos(SC - 13, at(A_.DT, SC - 13) - 3, w); const p0 = new THREE.Vector3(w.x, lineY(SC - 13, at(A_.DT, SC - 13)) + 5.2, w.z); wpos(SC + 9, at(A_.DT, SC + 9) + 6, w); const p1 = new THREE.Vector3(w.x, lineY(SC + 9, at(A_.DT, SC + 9)) + 2.3, w.z);   /* (B6: a flyby from the waterfall to the bridge) */
        pos = p0.lerp(p1, sstep(0, 1, u)); look = S.fallFoot.clone().add(new THREE.Vector3(0, 3.2, 0)).lerp(P.clone().add(new THREE.Vector3(0, 0.8, 0)), sstep(0.25, 0.8, u)); k = 6; fov = 54; }
      else if (S.cut) { pos = new THREE.Vector3(S.cut.x, S.cut.y, S.cut.z); look = P.clone().add(new THREE.Vector3(0, 0.8, 0)); k = 40; fov = S.cut.jump ? 50 : 54; }
      else { const close = S.racers && S.racers.some((rc) => rc.st.s < S.s - 0.3 && rc.st.s > S.s - 6.5 && Math.abs(this.dFor(rc.st, rc.st.s) - this.lineD(S.s)) < 2.8);   /* (a rival right behind: the camera rises over them) */
        S.camUp = (S.camUp || 0) + ((close ? 1 : 0) - (S.camUp || 0)) * (1 - Math.exp(-3 * rdt)); const back = (pr ? 4.4 : 4.1) - 0.5 * S.camUp, up = (pr ? 2.25 : 1.9) + 1.1 * S.camUp; pos = P.clone().addScaledVector(fw, -back).add(new THREE.Vector3(0, up, 0)); look = P.clone().addScaledVector(fw, pr ? 5.5 : 7).add(new THREE.Vector3(0, 0.75 - (S.asking ? (pr ? 1.5 : 1.0) : 0), 0)); k = 6; fov = pr ? 64 : 60;   /* (2026-12-03: while a question is up he rides above the answer boards) */
        { const dk = win(S.s, SD0 - 3, SD1 - 6, 4); if (dk > 0 && S.phase === 'ride') look.y += dk * 0.6 * (this.rideY(S.s + 6) - this.rideY(S.s)); }   /* (the start drop: the camera looks down the rock face) */
        if (S.look && S.look.t > 0 && !S.asking) look.lerp(S.look.p, S.look.k * Math.sin(Math.PI * (1 - S.look.t / S.look.T)));   /* (Nature Spotting: a short look at the animal) */
        if (S.phase === 'done' && S.v < 3) { pos = P.clone().addScaledVector(fw, 4.2).add(new THREE.Vector3(0, 1.4, 0)).add(new THREE.Vector3(fw.z, 0, -fw.x).multiplyScalar(1.6)); look = P.clone().add(new THREE.Vector3(0, 0.9, 0)); k = 3; fov = 52; } }
    }
    if (test) { const m = test[1]; if (m === 'side') { pos = P.clone().add(new THREE.Vector3(fw.z, 0, -fw.x).multiplyScalar(-3.6)).add(new THREE.Vector3(0, 0.75, 0)); look = P.clone().add(new THREE.Vector3(0, 0.65, 0)); k = 40; fov = 40; }
      else if (m === 'front') { pos = P.clone().addScaledVector(fw, 3).add(new THREE.Vector3(0, 1.2, 0)); look = P.clone().add(new THREE.Vector3(0, 0.8, 0)); k = 40; fov = 48; }
      else if (m === 'high') { pos = P.clone().addScaledVector(fw, -14).add(new THREE.Vector3(0, 9, 0)); look = P.clone().addScaledVector(fw, 6); k = 40; fov = 60; } }
    // (line of sight) the camera rises over any hump of ground between it and Foxino; it never goes through a fork's sign
    if (!test && S.phase !== 'menu' && rv !== 1 && E.groundAt) { const tgt = P.clone().add(new THREE.Vector3(0, 0.9, 0)); let up = 0; for (const u of [0.2, 0.4, 0.6, 0.8]) { const x = pos.x + (tgt.x - pos.x) * u, z = pos.z + (tgt.z - pos.z) * u, y = pos.y + (tgt.y - pos.y) * u, g = E.groundAt(x, z); if (g + 0.45 > y) up = Math.max(up, (g + 0.45 - y) / (1 - u)); } pos.y += Math.min(3, up); const g0 = E.groundAt(pos.x, pos.z); if (pos.y < g0 + 0.9) pos.y = g0 + 0.9; }   /* (and it never sits in the ground: the steep start drop is behind it) */
    if (S.signs) { const c = E.camera.position; S.signs.forEach((row, fi) => { const gone = S.phase !== 'menu' && S.s > FORKS[fi] + FSPLIT + 8; for (const sg of row) { const dx = sg.g.position.x - c.x, dz = sg.g.position.z - c.z; sg.g.visible = !gone && dx * dx + dz * dz > 30; } }); }   /* (a fork's signs go once he has ridden past the split: the chase camera never runs into them) */
    if (S.lodSnap) { S.lodSnap = false; S.lodFast = -1; this.lod(E, pos); }   /* (B6: a cut's first frame already drawn with the right detail for where the camera lands) */
    if (S.fovKick) { const fk = S.fovKick; fov += fk > 0 ? 11 * fk : 6 * fk; S.fovKick = fk > 0 ? Math.max(0, fk - rdt / 1.6) : Math.min(0, fk + rdt / 1.2); }   /* (a boost: the lens widens, then eases back) */
    E.cam(pos, look, k, fov); E.focusAt = P; E.focus = P.distanceTo(E.camera.position);
  },
};
