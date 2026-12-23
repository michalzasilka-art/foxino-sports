// SUMMIT CLUB, the new one (23 Dec 2026, Coder 4). Max, Mia, Leo and Zoe race up four worlds: a green hill, a desert ruin, a snowy mountain with a cave, a wall of ice.
// The rules are those of climb.js (?climb=old): tap to climb, tap the glowing hold with the right word for a leap; a wrong one breaks and costs a heart, the third is a fall into the rope.
// New: the walls and all gear are models (climbwall.js, climbset.js, put in by climb5world.js), four gaps he crosses with a leap or on a rope, falling stones, a storm, breaking ice (climb5act.js)
// and cameras that show the depth. Who writes which file: shared notes allgames/climb/BORDER5.md. He is on game x -1.7..4.65 (LANES), h = metres up the wall, the wall's plane is z = 0, the climbers are at z < 0.
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { makeWorld } from './climb5world.js?v=3';   // (Coder 3's file: everything that is not a climber)
import { makeAct } from './climb5act.js?v=1';   // (the moments and their cameras)
import { makeMoves } from './climb5move.js?v=1';   // (how he gets from hold to hold, and hangs; &mv2=0: the old player below)
import { LOW, QL } from '/sports/perf.js?v=4';
import { isMuted } from '/penalty/sound.js';
import { makeFastAsk } from './fastask.js?v=3';   // (C1's shared question strip: the sentence in a strip at the top, the words on the holds)
import { MOODS } from '/sports/mood.js?v=4';
// the jungle's three moods (warm low sun, a soft blue-green haze in the fog, green hills on the sky's ridges)
Object.assign(MOODS, {
  jungle: { top: 0x4f93dc, hor: 0xf1dcae, ridge: [0xb9cf9a, 0x86b075, 0x5b8f55], sun: 0xffe8c8, sunI: 3.1, sunEl: 0.4, sunK: 0.95, sunAz: 3.14,
    hemiSky: 0xf0f4f0, hemiGround: 0x5d8a3c, hemi: 1.0, rim: 0xffe2b0, rimI: 0.8, exposure: 1.02, fogK: 1.0, flakes: 0, flakeA: 0,
    grade: { sat: 1.14, warm: 0.2, gold: 0.08, vig: 0.5, con: 0.12, blur: 0, glow: 0.2 } },
  jcanopy: { top: 0x6aa0d2, hor: 0xd6e8cf, ridge: [0xbcd6bc, 0x8fbb98, 0x649f74], sun: 0xfff0c4, sunI: 2.8, sunEl: 0.48, sunK: 0.7, sunAz: 3.14,
    hemiSky: 0xeef7e8, hemiGround: 0x5f8f48, hemi: 1.1, rim: 0xfff2d4, rimI: 0.7, exposure: 1.0, fogK: 0.8, flakes: 0, flakeA: 0,
    grade: { sat: 1.16, warm: 0.24, gold: 0.12, vig: 0.5, con: 0.1, blur: 0, glow: 0.3 } },
  jsunny: { top: 0x3a86e2, hor: 0xffe2b4, ridge: [0xb8d6a6, 0x86b884, 0x5e9a66], sun: 0xffecd0, sunI: 3.3, sunEl: 0.45, sunK: 0.9, sunAz: 3.14,
    hemiSky: 0xf2f6f2, hemiGround: 0x6f9e4c, hemi: 1.0, rim: 0xffeccc, rimI: 0.7, exposure: 1.02, fogK: 1.15, flakes: 0, flakeA: 0,
    grade: { sat: 1.14, warm: 0.2, gold: 0.06, vig: 0.4, con: 0.1, blur: 0, glow: 0.12 } },
});

const Q = new URLSearchParams(location.search), BOT = Q.get('bot'), MOB = LOW ? '-m' : '', PAT = (Q.get('pat') || '').toLowerCase();   // (tests: ?bot=pat&pat=rwwr…: r right, w wrong by question, then all right)
// C2's two modules (sports/snow/hearts.js: the hearts top right; junglefx.js: waterfall, sun shafts, leaves, butterflies): taken when they are there
const modOr = (p, n) => import(p).then((m) => m[n] || null).catch(() => null);
let THREE = null;
// ---------- the course (rows of holds; a row = 0.36 m along the wall) ----------
// (v176, Michal: "question after question ... the time to answer the question will be until the fox climbs to the other piles ... make the map shorter, like 10 to 15
//  questions": B2B: NQ questions (&nq=10..15, 12 by default) one after another, the next up the moment the last one is done, its holds QD rows above; the wall
//  only as long as they need (12: 64.8 m). &b2b=0 (or the older looks): the v175 climb, 20 questions on 108 m)
const B2B = true, NQ = B2B ? Math.max(10, Math.min(15, Math.round(+(Q.get('nq') ?? 12)) || 12)) : 20, Q0 = 16, QD = 14, QTAIL = 10;
// (v178, Michal: "make the sections more different": FOUR WORLDS, 48 rows (17.3 m) each, a ledge between them on a tile seam: NATURE HILL (light grey rock, lots
//  of green), DESERT CANYON (the v176 peach), SNOWY PEAKS (dark grey, snow on every top), ICE WALL (ice tools, no holds). One rock colour, light, fog and sky a
//  world. &worlds=0: the v177 climb)
const WORLDS = true;
const SUMMIT = true;   // (v178, Michal 20 Dec: his Summit Club map replaces the jungle: 4 worlds x 17.5 m, 70 m; &summit=0 the Blender four worlds)
const ROW = SUMMIT ? 17.5 / 48 : 0.36, FR = 3, SEC_R = WORLDS ? 48 : B2B ? 2 * Math.round((Q0 + QD * (NQ - 1) + 2 + QTAIL) / 10) : 60, NSEC = WORLDS ? 4 : 5, TOPR = SEC_R * NSEC, TOP = TOPR * ROW;   // (v175: 108 m of wall)
// (v175, Michal: "make the piles further away" = the holds spaced apart: SP = 2: a hand hold every 2nd row in a lane (0.72 m, the sides taking turns,
//  so a reaching hand goes 1.44 m), the feet on the bare rock between, every move two rows (a reach with a little hop), the same metres a second.
//  &sp=1 (or the older looks) is the 0.36 m ladder)
const SP = 2, GR = SP === 2 ? 4 : 3;   // (GR: rows from the feet up to the hands when he takes hold from standing)
const QOFF = SP === 2 ? [8, 22, 38, 52] : [8, 23, 38, 53];   // the stop rows in each section (hands there; the three answer holds two rows higher; even rows when SP is 2)
const AUTO_W = +(Q.get('autow') ?? 0.2);   // (B2B: his own pace, a move every 0.85 + 0.2 s: 1.9 rows a second, ~7 s up to the next holds)
const LANES = SUMMIT ? [-1.7, 1.7, -4.65, 4.65] : [-2.7, -0.9, 0.9, 2.7], ME = 0, COL = 0.2, ANS_X = 0.72, ASK_AHEAD = 8;   // (ANS_X: the answer holds a little closer in: the camera is close, as in Michal's ref1)
const SECS = [
  { name: 'SANDY START', ang: 75, wind: 0.05, c0: 0x8f8a78, c1: 0x5f8a3e, mood: 'jungle' },
  { name: 'RED LEDGES', ang: 85, wind: 0.15, c0: 0x9a978c, c1: 0x6a8f45, mood: 'jungle' },
  { name: 'GOLDEN CLIFFS', ang: 90, wind: 0.25, c0: 0xa39a86, c1: 0x6f8a4a, mood: 'jungle' },
  { name: 'ROSE OVERHANG', ang: 95, wind: 0.4, c0: 0x87857a, c1: 0x4f7d3c, mood: 'jcanopy' },
  { name: 'SUNNY TOP', ang: 80, wind: 0.55, c0: 0x9a9580, c1: 0x7fa64a, mood: 'jsunny' },
];
if (WORLDS) SECS.splice(0, 5, { name: 'NATURE HILL', ang: 78, wind: 0.05, c0: 0x8f8a78, c1: 0x5f8a3e, mood: 'w1', fog: 1.25 }, { name: 'DESERT CANYON', ang: 85, wind: 0.15, c0: 0x9a978c, c1: 0x6a8f45, mood: 'w2', fog: 1 },
  { name: 'SNOWY PEAKS', ang: 90, wind: 0.35, c0: 0x87857a, c1: 0x4f7d3c, mood: 'w3', fog: 0.72 }, { name: 'ICE WALL', ang: 88, wind: 0.45, c0: 0x9a9580, c1: 0x7fa64a, mood: 'w4', fog: 0.85 });
if (SUMMIT) SECS.forEach((s, i) => Object.assign(s, { ang: 90, name: ['NATURE HILL', 'DESERT CANYON', 'SNOWY MOUNTAIN', 'FROZEN ICE WALL'][i] }));   // (Summit: one straight wall; his world names)
const GUSTS = [[], [1], [0, 2], [0, 1, 2], [0, 1, 2]];   // (per section: after which question a gust comes)
// (21 Dec, Michal: "For the climbing use the original characters from the file but make them a bit bulkier.": Max, Mia, Leo and Zoe of his Summit-Club.html: one body
//  and one clip file for all four, each with its own accent (stripe, zip, boot cuff), by lane; &crew=0: Foxino, Rob, Bruno and Holly as before (Darts keeps them))
const CREW = true, CREW_F = 'climb-crew', CREW_N = ['Max', 'Mia', 'Leo', 'Zoe'], CREW_C = [0xff7032, 0x119cff, 0xffcc1a, 0xad66ff], CREW_SKIN = [0xe3a67d, 0xf1d3b0, 0x8d5a3b, 0xc98d63], hexS = (n) => '#' + n.toString(16).padStart(6, '0');
const CREW_H = [[2.1, 2.3, 1], [1.2, 1.25, 1.15], [1.2, 1.2, 1], [1.25, 1.25, 1.1]];   // (the stone and the light take the accents down: Max's orange came out brick red on the holds)
const RIVALS = [{ file: 'rob-ride', name: 'Rob', lane: 1, rate: 2.3, bias: 0 }, { file: 'bear-ride', name: 'Bruno', lane: 2, rate: 2.15, bias: -5 }, { file: 'hare-ride', name: 'Holly', lane: 3, rate: 2.45, bias: 5 }]; if (CREW) for (const r of RIVALS) r.name = CREW_N[r.lane];   // (rows a second; bias: where each likes to be against Foxino)
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const hh = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
// (B2B: the stops spread evenly from row Q0 to QTAIL rows under the top, on even rows, none 6 rows under a ledge to 4 over it (his hands would be on the ledge, or
//  the answer holds in it); a stop moved off a ledge pulls its neighbours along: 12-16 rows apart, ~7 s at his own pace)
const stopBad = (s) => { for (let k = 1; k < NSEC; k++) { const L = k * SEC_R; if (s > L - 6 && s < L + 4) return L; } return 0; };
const STOPS = WORLDS ? (() => { const out = []; for (let w = 0; w < NSEC; w++) { const n = Math.floor((w + 1) * NQ / NSEC) - Math.floor(w * NQ / NSEC), a = n > 3 ? 8 : 12, b = n > 3 ? 38 : 36;
    const SOF = SUMMIT && w === 2 && n === 3 ? [8, 34, 40] : null;   // (Summit's snowy world: his cave with the campfire (40.8-44.7 m, 1.56 m out from the wall) sits between the middle routes; from our low camera its top shows ~3 m higher, so no question from 39 to 48 m)
    for (let j = 0; j < n; j++) out.push(w * SEC_R + (SOF ? SOF[j] : 2 * Math.round((n > 1 ? a + j * (b - a) / (n - 1) : 24) / 2))); } return out; })() : B2B ? (() => { const last = TOPR - QTAIL - 2, D = (last - Q0) / (NQ - 1), out = [], bad = stopBad;
  for (let i = 0; i < NQ; i++) { let s = 2 * Math.round((Q0 + i * D) / 2); const L = bad(s); if (L) s = s - (L - 6) < L + 4 - s ? L - 6 : L + 4; out.push(s); }
  for (let it = 0; it < 30; it++) for (let i = 1; i < NQ - 1; i++) { const m = 2 * Math.round((out[i - 1] + out[i + 1]) / 4); if (!bad(m)) out[i] = m; } return out; })() : null;
const stopRow = (i) => (B2B ? STOPS[Math.min(i, NQ - 1)] : Math.floor(i / 4) * SEC_R + QOFF[i % 4]);
// (v176, T1 bug 1: after a fall his next stop could be 40+ rows over the ledge he landed on: the slabs far above, 16 s of climbing with nothing to read.
//  When a question is due that far above him, his own stops from it on are planned again: the first a few moves up, the rest spread evenly to the last
//  (rivals keep the shared plan))
const LS_K0 = +(Q.get('lsk0') ?? 0.8);   // (landscape questions: the camera's height as at least 80% up the wall)
const ASK_GAP = +(Q.get('askgap') ?? 0.7);   // (B2B: the next question 0.7 s after an answer, while the last one's slabs fade)
let MYST = null; const STOP_GAP = +(Q.get('stopgap') ?? 20), STOP_FAR = 28, myStop = (i) => (MYST ? MYST[Math.min(i, NQ - 1)] : stopRow(i));
function replanStops(i, from) { const last = STOPS[NQ - 1], n = NQ - i, s0 = Math.min(last, 2 * Math.round((from + 12) / 2)), D = n > 1 ? (last - s0) / (n - 1) : 0, out = (MYST || STOPS).slice();
  for (let k = 0; k < n; k++) { let s = 2 * Math.round((s0 + k * D) / 2); const L = stopBad(s); if (L) s = s - (L - 6) < L + 4 - s && L - 6 > from + 4 ? L - 6 : L + 4; let t = Math.max(s, k ? out[i + k - 1] + 6 : s); if (caveBad(t)) t = t - CAVE_R[0] < CAVE_R[1] - t && CAVE_R[0] > from + 4 && (!k || out[i + k - 1] + 6 <= CAVE_R[0]) ? CAVE_R[0] : CAVE_R[1]; out[i + k] = SUMMIT ? clearRow(t, Math.max(k ? out[i + k - 1] + 6 : 0, from + 6), n - k - 1) : t; }
  MYST = out; }
// (Summit, T2 251: a question planned again only goes to a row whose surroundings buildSummitWorld keeps clear: the nearest one from lo up that leaves room for the questions after it)
const CLEAR_R = STOPS ? [...new Set([...STOPS, 52, 66, 100, 148, 164])].sort((a, b) => a - b) : [];
const roomOver = (r) => { let n = 0; for (const c of CLEAR_R) if (c >= r + 6) { n++; r = c; } return n; };
function clearRow(t, lo, need) { let best = null; for (const c of CLEAR_R) if (c >= lo && roomOver(c) >= need && (best == null || Math.abs(c - t) < Math.abs(best - t))) best = c; return best ?? t; }
// (Summit: his cave's rows: no stop in them, also when the stops are planned again after a fall (the snowy world's own stops are 104 and 130))
const CAVE_R = [2 * SEC_R + 8, 2 * SEC_R + 34]; function caveBad(s) { return SUMMIT && s > CAVE_R[0] && s < CAVE_R[1]; }
const qDone = (r) => { let n = 0; for (let i = 0; i < NQ; i++) if (stopRow(i) < r) n++; return n; };   // (questions under row r: a friend's guess)
const isLedge = (r) => r % SEC_R === 0 && r >= 0 && r <= TOPR;
const secOf = (r) => cl(Math.floor(r / SEC_R), 0, NSEC - 1);

// ---------- the wall's profile: the five angles, blended over ±2 m, integrated along the wall (h = metres along it) ----------
const H0 = -6, DH = 0.1, PN = Math.ceil((TOP + 16 - H0) / DH) + 1, PY = new Float32Array(PN), PZ = new Float32Array(PN), PA = new Float32Array(PN);
function angAt(h) {
  if (h > TOP) return lerp(SECS[NSEC - 1].ang, 6, sstep(TOP, TOP + 1.6, h));   // (the summit: the wall lies down into a little plateau)
  let a = SECS[0].ang; for (let k = 1; k < NSEC; k++) a = lerp(a, SECS[k].ang, sstep(k * SEC_R * ROW - 2, k * SEC_R * ROW + 2, h)); return a;
}
// a ledge between two sections is a step in the wall: over 0.2 m of h the wall goes 0.6 m back (a flat top to stand on); h stays the parameter
const LEDGE_D = SUMMIT ? 0 : 0.6, LEDGE_H = 0.2, ledgeStep = (h) => { let z = 0; for (let k = 1; k <= NSEC; k++) z += LEDGE_D * sstep(k * SEC_R * ROW - LEDGE_H / 2, k * SEC_R * ROW + LEDGE_H / 2, h); return z; };
(function buildProfile() { const i0 = Math.round(-H0 / DH); PY[i0] = 0; PZ[i0] = 0;
  for (let i = 0; i < PN; i++) PA[i] = angAt(H0 + i * DH) * Math.PI / 180;
  for (let i = i0 + 1; i < PN; i++) { const a = (PA[i - 1] + PA[i]) / 2, h = H0 + i * DH; PY[i] = PY[i - 1] + Math.sin(a) * DH; PZ[i] = PZ[i - 1] + Math.cos(a) * DH + ledgeStep(h) - ledgeStep(h - DH); }
  for (let i = i0 - 1; i >= 0; i--) { const a = (PA[i + 1] + PA[i]) / 2; PY[i] = PY[i + 1] - Math.sin(a) * DH; PZ[i] = PZ[i + 1] - Math.cos(a) * DH; } })();
const prof = (h, o) => { const f = cl((h - H0) / DH, 0, PN - 1.001), i = Math.floor(f), t = f - i, a = PA[i] + (PA[i + 1] - PA[i]) * t;
  o.y = PY[i] + (PY[i + 1] - PY[i]) * t; o.z = PZ[i] + (PZ[i + 1] - PZ[i]) * t; o.ty = Math.sin(a); o.tz = Math.cos(a); o.ny = o.tz; o.nz = -o.ty; return o; };   // (N: out of the wall, toward the climber)
const _pf = {};
function wp(u, h, d, out) { prof(h, _pf); return out.set(u, _pf.y + _pf.ny * d, _pf.z + _pf.nz * d); }
const windAt = (h) => { let w = SECS[0].wind; for (let k = 1; k < NSEC; k++) w = lerp(w, SECS[k].wind, sstep(k * SEC_R * ROW - 4, k * SEC_R * ROW + 1, h)); return w; };

// ---------- state ----------
const S = { phase: 'menu', t: 0, me: null, rivals: [], all: [], qi: 0, q: null, lastAns: -99, gi: [], gust: null, held: false, downT: 0, taps: 0, wind: 0,
  jugs: [], holdIMs: null, jugIM: null, flakes: null, built: false, finT: 0, place: 1, snowT: 0, chips: [], tiles: [], ledges: [], wall: [],
  hearts: 3, falls: 0, falling: false, lowerTo: null, zone: 1, brk: null, H: null, FX: null };
export const _S = S;

// ---------- the climbers: one rider skeleton each (bike hidden), posed every frame and corrected with IK ----------
const GLB = new Map();
function loadGLB(path) { if (!GLB.has(path)) { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); GLB.set(path, L.loadAsync(path)); } return GLB.get(path); }
const KV = 12, KVM = 17, KVC = 3;   // (the climb models' ?v= number; the hand-made clips' own; KVC: the crew's two files)
const CREW5 = 'models/climb5/crew5-moves.glb?v=1', mvURL = (k) => `models/climb/climb-${k}-moves.glb?v=${k === 'crew' ? KVC : KVM}`;
const rideGLB = (file) => loadGLB(file.startsWith('climb-') ? `models/climb/${file}.glb?v=${file === CREW_F ? KVC : KV}` : `models/mtb/${file}${MOB}.glb?v=5`);
// B3's climber (the rider's body and rig in a climbing outfit, ice axes and crampons, 20 clips) and B4's copies of it: the friend in a magenta jacket, and the phone files
const FOX = LOW ? 'climb-foxino-m' : 'climb-foxino', FOX_FRIEND = LOW ? 'climb-foxino-friend-m' : 'climb-foxino-friend';

// ---------- B3's kit (models/climb): four wall tiles a section (4 × 4 m on a 32 × 32 grid, every edge the same, so they fit turned and mirrored; the ice ones an
// opaque core under a see-through shell), three holds with grip points, the ledges (rock, ice with icicles, snow), the props and the summit ----------
const KIT = { sec: [], holds: [], holdsLo: [], grip: [], ledge: {}, props: {}, summit: null, edgeCol: [], meanCol: [], edgeZ: [] };
const SHELL_OP = 0.62, SHELL_TINT = 0xbcd9f5;   // (the ice shell: see-through enough for its deep blue core to show, a cold blue)

// a time as the end card and the HUD show it: 2:38.1 (BUG 110: the best was raw seconds, 158.1)
// ---------- the cartoon look (Michal, 18 Dec late: "the graphics should be cartoon with outline"; refs toon1/toon2) ----------
// The lanes' kits carry their light painted in (walls, ledges, summit, plants, backdrop): drawn unlit, the colours as painted. The holds carry their
// lit tones as vertex colours and get two hard steps here (lit / x0.42 shadow) with a small white highlight. A screen pass draws the ink lines
// from the depth (no triangles). ?toon=0: the old lit look; ?edge=0: no ink lines (T2 measures the pass)
const TOON = !/[?&]toon=0/.test(location.search), LPL = TOON && !/[?&]toon=1/.test(location.search), EDGE = TOON && (LPL ? /[?&]edge=1/.test(location.search) : !/[?&]edge=0/.test(location.search));
// ---------- v173, the low-poly look (Michal 19 Dec: "redo the graphics to be like crossy road walk about mini golf"; brief "v173 LOW-POLY REDO") ----------
// The lanes' kits flag their materials userData.lowpoly: drawn LIT (a warm sun with real shadows, a soft sky fill), flat facets (one normal a face, from the
// screen), roughness-free Lambert (cheap on a phone), no ink lines (&edge=1 brings them back). &toon=1: the 18 Dec cartoon look; &toon=0: the older lit look.
// ---------- v175 "Sunlit Canyon" (Michal 20 Dec, a photo of another climbing game: its MOOD only): smooth sculpted rock (no flat facets, no flat colour),
// a low warm sun raking in from the side to show the rock's forms, soft shadows, a cool blue sky fill, peach haze. &look=v174: the low-poly jungle light.
// Tuning: &saz (sun round the wall, rad), &sel (sun height 0-1), &sun, &hemi, &fogk, &exp
const CANYON = LPL && !/[?&]look=v174/.test(location.search);
// (v175: the canyon kits flag {canyon: true} instead (and the backdrop {lit: false} on its baked far layers): the same lit path, smooth under CANYON)
const kitFlag = (m) => !!(m && m.userData && (m.userData.toon || m.userData.lowpoly || m.userData.canyon)), isLP = (m) => !!(LPL && m && m.userData && (m.userData.lowpoly || m.userData.canyon));
const _lpm = new Map();
// (Lead 19 Dec: "make every face one solid colour": the vertex colour is read flat (one vertex's colour for the whole triangle, the last one of the three);
//  flatIdx turns each triangle's corners so that vertex carries the colour two of them share: moss caps stay caps, the edges go hard as the facets.
//  The same memory and triangles as before (no unwelding))
function flatVC(m, more = null) { m.onBeforeCompile = (sh) => { if (more) more(sh);
    sh.vertexShader = sh.vertexShader.replace('#include <color_pars_vertex>', THREE.ShaderChunk.color_pars_vertex.replace(/varying vec(3|4) vColor/g, 'flat varying vec$1 vColor'));
    sh.fragmentShader = sh.fragmentShader.replace('#include <color_pars_fragment>', THREE.ShaderChunk.color_pars_fragment.replace(/varying vec(3|4) vColor/g, 'flat varying vec$1 vColor')); };
  const k0 = m.customProgramCacheKey.bind(m); m.customProgramCacheKey = () => k0() + '|flatVC'; return m; }
const _cd2 = (C, a, b) => { const x = C.getX(a) - C.getX(b), y = C.getY(a) - C.getY(b), z = C.getZ(a) - C.getZ(b); return x * x + y * y + z * z; };
function flatIdx(I, C) { for (let i = 0; i + 2 < I.length; i += 3) { const a = I[i], b = I[i + 1], c = I[i + 2], ab = _cd2(C, a, b), ac = _cd2(C, a, c), bc = _cd2(C, b, c);
    const w = ab <= ac && ab <= bc ? (ac <= bc ? 0 : 1) : ac <= bc ? (ab <= bc ? 0 : 2) : (ab <= ac ? 1 : 2);   // (the corner in the closest pair, nearer the third)
    if (w === 0) { I[i] = b; I[i + 1] = c; I[i + 2] = a; } else if (w === 1) { I[i] = c; I[i + 1] = a; I[i + 2] = b; } } return I; }
// (the tiles' grid cells: one colour a whole cell (its two triangles split along the diagonal through the corner whose colour most corners share; a 2-2 tie
//  takes the less lime one), so a moss edge steps square along the grid instead of in sawteeth)
const _cdA = (C, a, b) => { const x = C[3 * a] - C[3 * b], y = C[3 * a + 1] - C[3 * b + 1], z = C[3 * a + 2] - C[3 * b + 2]; return x * x + y * y + z * z; }, _lime = (C, a) => C[3 * a + 1] - Math.max(C[3 * a], C[3 * a + 2]);
const _fg = new WeakSet(); function flatGeo(g) { if (CANYON || !g || _fg.has(g) || !g.index || !g.attributes.color) return; _fg.add(g); flatIdx(g.index.array, g.attributes.color); g.index.needsUpdate = true; }
function lpMat(m) { if (!m) return m; if (_lpm.has(m)) return _lpm.get(m);
  const a = m.alphaTest > 0 || m.transparent, b = new THREE.MeshLambertMaterial({ name: m.name, map: m.map || null, color: m.color ? m.color.clone() : 0xffffff, vertexColors: !!m.vertexColors, side: m.side, flatShading: !CANYON, alphaTest: a ? Math.max(0.5, m.alphaTest || 0) : 0 });
  if (b.map) b.map.anisotropy = 8; if (b.vertexColors && !CANYON) flatVC(b); if (b.vertexColors && /Climb2_(Ledge|Podium|Grass)$/.test(m.name)) monoVC(b, 'hue'); else if (b.vertexColors && MONO && m.name === 'Backdrop') monoVC(b, 'hue'); _lpm.set(m, b); return b; }
const WDS = +(Q.get('wds') ?? 0.5), WDL = +(Q.get('wdl') ?? 2.0);   // (measured: wall mid #e89f6e, highlights #f3b183, shade #c87c4f in zone 1)
// (v176, Michal: "the hill should be one color. Make it light": all the rock is one light sandstone, its shapes shown by the light alone; the rock's
//  painted strata, baked AO and zone tints are dropped. mode 'all': the wall tiles (every vertex); 'hue': a kit material holding rock and plants (a
//  reddish vertex colour is rock, an olive one stays); 'far': B4's unlit far layers (their baked sun and haze kept: the rock's hue, at their brightness))
const MONO = CANYON && Q.get('mono') !== '0', ROCKH = +(Q.get('rock') ?? 0xf7dcc0);   // (tuned from #f2c194: lit faces near cream, shade soft terracotta)
const WROCK = [+(Q.get('rock1') ?? 0xc3c7c4), ROCKH, +(Q.get('rock3') ?? 0x8d929b), +(Q.get('rock4') ?? 0x8cbde6)], WU = { uWR: { value: null }, uWY: { value: null } };   // (made in load(), when THREE is here)
function initWorlds() { WU.uWR.value = WROCK.map((h) => new THREE.Color(h)); WU.uWY.value = new THREE.Vector3(...[1, 2, 3].map((k) => (k < NSEC ? prof(k * SEC_R * ROW, {}).y : 1e4))); }
const WGLSL = `uniform vec3 uWR[4]; uniform vec3 uWY;
vec3 wRock(vec3 wp, vec3 wn, out float snow) { float b1 = smoothstep(uWY.x - 1.2, uWY.x + 0.1, wp.y), b2 = smoothstep(uWY.y - 1.2, uWY.y + 0.1, wp.y), b3 = smoothstep(uWY.z - 1.2, uWY.z + 0.1, wp.y);
  vec3 R = mix(mix(mix(uWR[0], uWR[1], b1), uWR[2], b2), uWR[3], b3); float up = smoothstep(0.32, 0.62, wn.y);
  R = mix(R, vec3(0.36, 0.6, 0.26), smoothstep(0.62, 0.86, wn.y) * 0.75 * (1.0 - b1));   // (the nature hill's tops: a moss green)
  snow = up * b2 * (1.0 - b3); return mix(R, vec3(1.0), snow); }   // (the snowy world: white on every top)
`;
function monoVC(m, mode) { if (!MONO) return mode === 'far' ? m : sandVC(m); const c = new THREE.Color(ROCKH), W = WORLDS && mode !== 'far', R = W ? 'wRock(wpW, wnW, snowW)' : `vec3(${c.r.toFixed(4)}, ${c.g.toFixed(4)}, ${c.b.toFixed(4)})`, ob = m.onBeforeCompile;
  m.onBeforeCompile = (sh, r) => { if (ob) ob.call(m, sh, r); if (W) { Object.assign(sh.uniforms, WU); sh.vertexShader = sh.vertexShader.replace('void main() {', WGLSL + 'void main() {'); }
    sh.vertexShader = sh.vertexShader.replace('#include <color_vertex>', `#include <color_vertex>
  ${W ? `vec4 wp4W = vec4(position, 1.0);
  #ifdef USE_INSTANCING
  wp4W = instanceMatrix * wp4W;
  #endif
  vec3 wpW = (modelMatrix * wp4W).xyz, wnW = normalize(mat3(modelMatrix) * normal); float snowW = 0.0;` : ''}
  #ifdef USE_COLOR
  { vec3 c0 = vColor.rgb, R = ${R}; float k = ${mode === 'all' ? '1.0' : 'smoothstep(1.1, 1.5, c0.r / max(c0.g, 0.001))'};
    ${mode === 'far' ? 'R *= dot(c0, vec3(0.2126, 0.7152, 0.0722)) / dot(R, vec3(0.2126, 0.7152, 0.0722));' : ''} vColor.rgb = mix(c0, R, k); }
  #endif`); }; const ok = m.customProgramCacheKey; m.customProgramCacheKey = () => (ok ? ok.call(m) : '') + 'mono' + mode + ROCKH + (WORLDS ? 'W' : ''); m.needsUpdate = true; return m; }
function sandVC(m) { if (!CANYON || (WDS === 0 && WDL === 1)) return m; m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <color_vertex>', `#include <color_vertex>
  #ifdef USE_COLOR
    vColor.rgb = mix(vColor.rgb, vec3(dot(vColor.rgb, vec3(0.2126, 0.7152, 0.0722))), ${WDS.toFixed(3)}) * ${WDL.toFixed(3)};
  #endif`); }; m.customProgramCacheKey = () => 'sand' + WDS + ':' + WDL; return m; }
let _lpW = null; const lpWallM = () => _lpW || (_lpW = CANYON ? monoVC(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), 'all') : flatVC(new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide })));
if (TOON) for (const n of ['jungle', 'jcanopy', 'jsunny']) if (MOODS[n]) MOODS[n].grade = { sat: 1.0, warm: 0.02, gold: 0, vig: 0.28, con: 0.04, blur: 0, glow: 0 };
// (the low-poly look's light: a light-blue sky and haze, a warm sun, a sky-blue fill over a grass-green bounce, the fog pushed far back, a clean grade)
if (LPL) for (const n of ['jungle', 'jcanopy', 'jsunny']) if (MOODS[n]) Object.assign(MOODS[n], { top: 0x56aef0, hor: 0xd2ecff, ridge: [0xb8dcf2, 0x9fd0ec, 0x86c2e6], sun: 0xfff1d8, sunI: +(Q.get('sun') ?? 2.6),
  hemiSky: 0xcfe7ff, hemiGround: 0x8fbf62, hemi: +(Q.get('hemi') ?? 1.25), rim: 0xfff4e0, rimI: 0.35, exposure: 1.0, fogK: +(Q.get('fogk') ?? 2.4), grade: { sat: 1.05, warm: 0.03, gold: 0, vig: 0.14, con: 0.04, blur: 0, glow: 0 } });
// (Sunlit Canyon: pale blue sky warming to peach at the horizon, peach/lavender far ridges, a low warm sun from the side (sunAz -1.3 against the
//  climb's sunDir: from +x (screen left), 17° in front of the wall, 20° up), a cool blue fill over a warm rock bounce, the haze nearer)
if (CANYON) for (const n of ['jungle', 'jcanopy', 'jsunny']) if (MOODS[n]) Object.assign(MOODS[n], { top: 0x76aee6, hor: 0xf6cfa8, ridge: [0xf0c3a2, 0xdcae9e, 0xc39daa], sun: +(Q.get('sunc') ?? (MONO ? 0xfff0dc : 0xffe4c4)), sunI: +(Q.get('sun') ?? (MONO ? 7 : 5.4)),   /* (v175 colour pass: a near-neutral warm sun; the rock carries the warmth) */
  sunEl: +(Q.get('sel') ?? 0.62) /* (v175 calm walls: the strata lips are horizontal: a higher sun lights their tops and shades under them; lower read flatter) */, sunAz: +(Q.get('saz') ?? -1.3), sunK: 0.8, hemiSky: +(Q.get('hs') ?? (MONO ? 0xc4d4ee : 0x9cc0f0)), hemiGround: +(Q.get('hg') ?? (MONO ? 0xffcaa4 : 0xc79a7a)), hemi: +(Q.get('hemi') ?? (MONO ? 2.3 : 0.6)) /* (less blue fill: the lips' shade keeps its contrast) */, rim: 0xffd2a4, rimI: 0.25,
  exposure: +(Q.get('exp') ?? (MONO ? 1.1 : 1.0)) /* (v176 one light rock: a stronger, more neutral sun and a warm bright ground fill: no dark ledge undersides) */, fogK: +(Q.get('fogk') ?? 1.5), grade: { sat: +(Q.get('gsat') ?? 1.02), warm: +(Q.get('gwarm') ?? 0), gold: 0, vig: 0.12, con: +(Q.get('gcon') ?? 0.06), blur: 0, glow: 0 } });
if (WORLDS) { const D = MOODS.jungle, W = (o) => Object.assign({}, D, { grade: Object.assign({}, D.grade, o.grade || {}) }, o, SUMMIT ? { top: 0x59aff5, hor: 0xddefff } : {}, { grade: Object.assign({}, D.grade, o.grade || {}) });
  MOODS.w2 = W({});
  MOODS.w1 = W({ top: 0x5aa8ee, hor: 0xd8eef0, ridge: [0xb6d6bf, 0x8fbf9c, 0x6fa67e], sun: 0xfff4e2, sunI: 5.6, hemiSky: 0xcfe6ff, hemiGround: 0xbcd8a0, hemi: 2.2, rim: 0xfff2d8, exposure: 1.05, grade: { sat: 1.08 } });
  MOODS.w3 = W({ top: 0x6d8ec2, hor: 0xd6dee9, ridge: [0xe6ecf4, 0xbcc8da, 0x93a1ba], sun: 0xe6eeff, sunI: 5.2, sunEl: 0.5, hemiSky: 0xc8d4ea, hemiGround: 0xaab2c2, hemi: 2.1, rim: 0xdfe8ff, exposure: 1.04, grade: { sat: 0.96, warm: -0.05 } });
  MOODS.w4 = W({ top: 0x3f8ee0, hor: 0xcfe6f6, ridge: [0xf0f7fc, 0xcbe2f4, 0xa6cbea], sun: 0xf4f9ff, sunI: 6, hemiSky: 0xd8ecff, hemiGround: 0xa6c8e0, hemi: 2.3, rim: 0xe8f4ff, exposure: 1.05, grade: { sat: 1.02, warm: -0.04 } }); }
// the answer words: printed on the pills (toon1): big, bold, dark navy, as wide as the pill's plate allows (C1's chips, restyled here, not in fastask.js)
const WFONT = "'Nunito', 'Arial Rounded MT Bold', 'Arial Black', system-ui, sans-serif";
const WCSS = `body.clToon .faW span { background: none !important; border: 0 !important; box-shadow: none !important; padding: .22em .18em !important; color: #14245c !important; font-family: ${WFONT} !important; font-weight: 900 !important; line-height: 1 !important; letter-spacing: 0 !important; text-shadow: none !important; -webkit-text-stroke: .2em #fff !important; paint-order: stroke fill !important; }
body.clFar .faW { opacity: 0 !important; pointer-events: none !important; }
body.clToon .faW.right span { color: #0b8a39 !important; text-shadow: 0 0 6px #fff, 0 0 14px #9dffbf !important; }
/* (the white rim round each letter: the rope or a hold edge behind a word never merges with it, "It" never reads "|t") */
html[data-fx] body.clToon #banner { filter: none !important; background-image: linear-gradient(180deg, var(--cm-hi) 0%, var(--cm-hi) 30%, var(--cm-mid) 31%, var(--cm-lo) 100%) !important; -webkit-background-clip: text !important; background-clip: text !important; }
@media (orientation: landscape) { html[data-fx] body.clToon.clAsk #banner { top: 72% !important; left: 21% !important; font-size: clamp(24px, 7.5vh, 46px) !important; } }   /* (landscape, a question up: the banner small, low on the left, off the pills and him) */
@media (orientation: portrait) { body.clToon.clAsk #banner { top: 31%; } html[data-fx] body.clToon #banner.cm-lift { top: 31% !important; } }   /* (a banner lifted off a pop word (comic.css: 25%) would sit on the hearts row) */
html[data-fx] body.clToon #banner.cm-bad { background-image: linear-gradient(180deg, var(--cm-bhi) 0%, var(--cm-bhi) 30%, var(--cm-bmid) 31%, var(--cm-blo) 100%) !important; }`;
// (the banners: the comic lettering and its ink stroke, without the four drop-shadow filters and the burst picture behind: the first draw of those
//  cost the GPU 50-90 ms in the frame a SECTION banner came up (Edge trace: a page-tile raster, not the 3D), so a section change hitched)
let _wctx = null;
function wordTick(E) { if (!TOON || !S.q || !KIT.answer) return; const LW = isLand(); /* (landscape: the words fill a little more of the plate; the white rim keeps them clear) */ const els = document.querySelectorAll('.faW'), W = innerWidth, H = innerHeight, cam = E.camera; if (!_wctx) _wctx = document.createElement('canvas').getContext('2d');
  for (let k = 0; k < 3 && k < els.length; k++) { const J = S.jugs[k], sp = els[k].querySelector('span'); if (!sp || !J.visible) continue; J.updateMatrixWorld();
    _v1.set(-0.18 * AS, 0, 0.065 * AS).applyMatrix4(J.matrixWorld).project(cam); _v2.set(0.18 * AS, 0, 0.065 * AS).applyMatrix4(J.matrixWorld).project(cam);
    const pw = Math.hypot((_v2.x - _v1.x) * W / 2, (_v2.y - _v1.y) * H / 2), txt = sp.textContent || ''; if (sp._t !== txt) { _wctx.font = '900 100px ' + WFONT; sp._w = Math.max(1, _wctx.measureText(txt).width) / 100; sp._t = txt; }
    if (k === 1) S.platePx = pw;   // (the middle plate's width on screen: the landscape framer's measure)
    sp.style.fontSize = Math.max(LW ? 14.5 : 13, LW ? Math.min(pw * 0.78 / sp._w, pw * 0.37) : Math.min(pw * 0.76 / sp._w, pw * 0.36)).toFixed(1) + 'px'; } }
// (v176, T1 nit: answered early, before he is at the holds: the strip's words close; the word he picked stays on its plate (green right, red wrong)
//  till he takes the hold, and the slab's gap shows it at once)
let _pick = null;
function wordLock(E) { const q = S.q; if (!TOON || !KIT.answer || !q) return; const els = document.querySelectorAll('.faW:not(#clPick)'), W = innerWidth, H = innerHeight, st = isLand() ? document.getElementById('faStrip') : null, top = st ? st.getBoundingClientRect().bottom + 8 : -1e4;
  for (let k = 0; k < 3 && k < els.length; k++) { const J = S.jugs[k], e = els[k]; if (!J.visible || !e.classList.contains('on')) continue; J.updateMatrixWorld(); _v1.set(0, 0, 0.065 * AS).applyMatrix4(J.matrixWorld).project(E.camera); if (_v1.z > 1) continue;
    const x = (_v1.x * 0.5 + 0.5) * W, y = Math.max((-_v1.y * 0.5 + 0.5) * H, top + (st ? parseFloat(e.firstChild.style.fontSize) || 16 : 0) * 0.72); e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%)`; } }
function pickTick(E) { const q = S.q, r = q && q.r, k = r && r.k >= 0 ? r.k : -1, J = k >= 0 ? S.jugs[k] : null, fq = r && r.q;
  const show = !!(J && J.visible && fq && fq.words && fq.words[k] && !document.querySelector('.faW.on:not(#clPick)'));
  if (r && S.qs && S.qs.on && !q.filled && S.qs.lay) { q.filled = true; const ok = !!(r.ok && !r.skipped); if (k >= 0 && fq && fq.words[k]) qsDraw(fq.words[k].text, ok ? '#2fbf6a' : '#e5484d'); }
  if (!_pick) { if (!show) return; _pick = document.createElement('div'); _pick.id = 'clPick'; _pick.className = 'faW'; _pick.innerHTML = '<span></span>'; document.body.appendChild(_pick); }
  if (!show) { if (_pick.classList.contains('on')) _pick.classList.remove('on'); return; }
  const sp = _pick.firstChild, ok = !!(r.ok && !r.skipped), txt = fq.words[k].text; if (sp.textContent !== txt) sp.textContent = txt;
  _pick.classList.toggle('right', ok); sp.style.background = ok ? '' : 'rgba(205,45,65,.95)'; sp.style.borderColor = ok ? '' : '#ffc2c9'; sp.style.boxShadow = ok ? '' : '0 0 18px rgba(255,80,100,.8)';
  J.updateMatrixWorld(); const W = innerWidth, H = innerHeight, cam = E.camera; prof(q.A * ROW, _pf);
  _v1.copy(J.position).add(_tmp.set(0, _pf.ny * 0.065 * AS * jugZ(), _pf.nz * 0.065 * AS * jugZ())).project(cam); const x = (_v1.x * 0.5 + 0.5) * W, y = (-_v1.y * 0.5 + 0.5) * H;
  _v1.set(-0.18 * AS, 0, 0.065 * AS).applyMatrix4(J.matrixWorld).project(cam); _v2.set(0.18 * AS, 0, 0.065 * AS).applyMatrix4(J.matrixWorld).project(cam);
  const pw = Math.hypot((_v2.x - _v1.x) * W / 2, (_v2.y - _v1.y) * H / 2); if (!_wctx) _wctx = document.createElement('canvas').getContext('2d'); _wctx.font = '900 100px ' + WFONT; const tw = Math.max(1, _wctx.measureText(txt).width) / 100;
  sp.style.fontSize = Math.max(13, Math.min(pw * 0.76 / tw, pw * 0.36)).toFixed(1) + 'px'; const bw = _pick.offsetWidth, bh = _pick.offsetHeight;
  _pick.style.transform = `translate(${(x - bw / 2).toFixed(1)}px, ${(y - bh / 2).toFixed(1)}px)`; if (!_pick.classList.contains('on')) _pick.classList.add('on'); }
// (BUG 228: the first right answer drew a 100-190 ms GPU frame: the page's first pop word, edge flash, answer burst, green word glow and strip ring.
//  As jetski does (its BUG 225): each once, behind the loading screen, so their glyphs and paint pipelines are ready before Play)
function domWarm(E) { try { const AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ!', NUM = '+0123456789', at = S.me.B.head.getWorldPosition(new THREE.Vector3());
    const fx = document.getElementById('fxText'), n0 = fx ? fx.children.length : 0; for (const k of ['perfect', 'good', 'bad']) E.pop(AZ, at, k, NUM);
    setTimeout(() => { while (fx && fx.children.length > n0) fx.lastElementChild.remove(); }, 700); E.banner('GO!', SECS[0].name, 250); E.flash('rgba(120,255,170,.55)');
    if (S.FA && S.FA.warmFx) requestAnimationFrame(() => requestAnimationFrame(() => S.FA.warmFx()));   /* (from a frame of its own: called inside the long loading task, the burst's first step got a time before its start and its drops flew off unseen, never drawn) */
    const d = document.createElement('div'); d.style.cssText = 'position:fixed;left:6px;top:40%;opacity:.03;pointer-events:none;z-index:1;font:900 24px ' + WFONT;
    d.innerHTML = '<span style="color:#0b8a39;-webkit-text-stroke:.2em #fff;paint-order:stroke fill;text-shadow:0 0 6px #fff,0 0 14px #9dffbf">' + AZ + AZ.toLowerCase() + '</span> <span style="color:#14245c;-webkit-text-stroke:.2em #fff;paint-order:stroke fill">' + AZ.toLowerCase() + '</span><div style="width:90px;height:30px;border-radius:16px;background:#fff;box-shadow:0 0 0 4px #4dff8a,0 8px 20px rgba(0,0,0,.18)"></div>';
    document.body.appendChild(d); setTimeout(() => d.remove(), 1500); } catch (e) { console.warn("domWarm", e); } }
// (BUG 227, landscape, a question: the framer measures on a camera of its own, set where the real one is heading (no lag: it never overshoots while the
//  real camera glides). Its rules: the pills' tops and his shoulders share the band under the strip; the camera drops and looks up when he is still far
//  below; the middle plate ~62-74 px wide (words ~22 px). At a new question it runs ~8 s of its steps at once: the camera heads straight for the framing)
const LSK = Q.get('lsk') !== '0', LSD = +(Q.get('lsd') ?? 5.5);   // (he and the next holds both stay in the picture: the camera goes back for the long way up and comes closer as he climbs)
function lsFrame(E, C, u, cx, k, d0, n, dt) {
  const R = E.camera, cam = S.lsCam || (S.lsCam = new THREE.PerspectiveCamera()); cam.fov = R.fov; cam.aspect = R.aspect; cam.near = R.near; cam.far = R.far; cam.updateProjectionMatrix();
  const H = innerHeight, W = innerWidth, q = S.q, J = 0.18 * AS * jugK(), st = document.getElementById('faStrip'), r = st && st.getBoundingClientRect(), lim = (r && r.height ? r.bottom : 0) + 0.03 * H;
  const sh = [C.B.armL.getWorldPosition(new THREE.Vector3()), C.B.armR.getWorldPosition(new THREE.Vector3())], pt = q.pos.map((p) => p.clone().add(_tmp.set(0, 0.17 * jugK(), 0))).concat(q.top ? q.top.map((p) => { const c = p.clone(), Q0 = S.qs; if (LSK && B2B && Q0 && Q0.on && Q0.top === q.top && Q0.nb > 1) c.y += Q0.H * (Q0.nb - 1); return c; }) : []);   // (room for the question board as large as its words need it)
  const hipW = C.B.hips.getWorldPosition(new THREE.Vector3()), pa = q.pos[1].clone().add(_tmp.set(-J, 0, 0)), pb = q.pos[1].clone().add(_tmp.set(J, 0, 0)), pos = new THREE.Vector3(), look = new THREE.Vector3(), v = new THREE.Vector3(), sy = (p) => (-v.copy(p).project(cam).y * 0.5 + 0.5) * H;
  let lo = S.lsLow || 0, X = S.lsLowX || 0, D = S.lsD || 0, L = S.lsLift || 0;
  for (let i = 0; i < n; i++) { const lh = (q.A * ROW + C.bodyH) / 2 + 0.25 + L; wp(u, lh - CAM_LOW - lo + 0.8 * k, d0 + D, pos); pos.y += 1.4 * k; wp(cx + 0.25, lh, 0, look); zoomOut(pos, look, ZQ);
    cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld();
    let yP = 1e9; for (const p of pt) yP = Math.min(yP, sy(p)); const yS = LSK && B2B ? sy(hipW) : Math.max(sy(sh[0]), sy(sh[1]));
    v.copy(pa).project(cam); const ax = v.x, ay = v.y; v.copy(pb).project(cam); const pp = Math.hypot((v.x - ax) * W / 2, (v.y - ay) * H / 2);
    const topM = yP - lim, botM = H - yS - 0.025 * H, e = (botM - topM) / H, m = Math.min(topM, botM) / H;
    X = cl(X + (pp < 64 && m < 0.05 && !B2B ? 1.2 : -0.8) * dt, 0, 2.2);   /* (B2B: not lower: looking up from under him the plates only get flatter) */ lo += (LS_LOW + X - lo) * Math.min(1, dt * 2);
    // (B2B: the next holds come up 4-6 m over him: the short screen cannot hold both at a readable size. The holds win: their plates stay 54 px+ (words ~19 px),
    //  right under the strip; he climbs up into the picture from its bottom edge)
    let ee = e; if (LSK && B2B) { if (botM < 0) ee = Math.min(e, -0.02); } else if (B2B) { if (topM < 0.01 * H) ee = 0.25; else if (botM < 0) ee = Math.max(-0.3, -topM / H); }
    L = cl(L + cl(ee, -0.3, 0.3) * 6 * dt, -4, 4);
    const dD = pp > 86 ? 1.4 : B2B && pp < LPP ? -1.4 : m < 0.02 ? (B2B && pp < LPP + 4 ? 0 : 1.4) : m > 0.05 && pp < 72 ? -cl((72 - pp) / 8, 1.2, 3.5) : 0;
    if (LSK && B2B) { const room = (topM + botM) / H; S.lsPP = pp; D = cl(D + (room < 0.01 ? Math.max(1.5, Math.min(8, -room * 40)) : room > 0.05 && pp < LPP + 8 ? -Math.min(2.4, (room - 0.05) * 14) : pp > 86 ? 1.4 : 0) * dt, -2.6, LSD); } else
    D = cl(D + dD * dt, B2B ? -2.6 : -1.6, 1.6); }   /* (v173: the plate 72-86 px: words ~20 px+ with the bigger pills) */
  S.lsLow = lo; S.lsLowX = X; S.lsD = D; S.lsLift = L; if (n > 1) S.lookH = (q.A * ROW + C.bodyH) / 2 + 0.25 + L; }
let KEYL = null;
function holdToon(color = 0xffffff) { if (!KEYL) KEYL = new THREE.Vector3(-0.5, 0.62, 0.6).normalize();   // (the key light from the upper left, in the camera's space: the same on every hold, as painted)
  const m = new THREE.MeshBasicMaterial({ vertexColors: true, color });
  m.onBeforeCompile = (sh) => { sh.uniforms.uKey = { value: KEYL }; sh.uniforms.uShade = { value: 0.42 };
    sh.vertexShader = 'varying vec3 vTN;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n  vec3 tN0 = normal;\n#ifdef USE_INSTANCING\n  tN0 = mat3(instanceMatrix) * tN0;\n#endif\n  vTN = normalize(normalMatrix * tN0);');
    sh.fragmentShader = 'varying vec3 vTN; uniform vec3 uKey; uniform float uShade;\n' + sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n  { vec3 n = normalize(vTN); if (!gl_FrontFacing) n = -n;\n    diffuseColor.rgb *= dot(n, uKey) > 0.05 ? 1.0 : uShade;\n    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.0), step(0.985, dot(n, normalize(uKey + vec3(0.0, 0.0, 1.0)))) * 0.9); }'); };
  m.customProgramCacheKey = () => 'holdToon'; return m; }
// the ink lines: after the engine's frame (High/Medium: from its own depth picture, drawn over the screen); Low draws to a picture of its own
// first (the engine has none there) and copies it to the screen with the lines in. The line: where the depth bends or jumps (the second
// difference of 1/depth: zero on any flat face, whatever its slant), 2-3 px on a phone, gone past ~45 m (the backdrop stays soft)
function makeEdges(E) {
  const R = E.renderer, PF = E.POSTFX; if (!EDGE || !PF || S.edges) return; const draw0 = PF.draw.bind(PF), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), sz = new THREE.Vector2();
  const U = { tC: { value: null }, tD: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uO: { value: 2 }, uNear: { value: 0.1 }, uFar: { value: 1000 }, uInk: { value: new THREE.Color(0x1d1a24) }, uFade: { value: new THREE.Vector2(16, 45) }, uT: { value: new THREE.Vector2(0.004, 0.012) } };
  const FS = `uniform sampler2D tC, tD; uniform vec2 uRes, uFade, uT; uniform float uO, uNear, uFar; uniform vec3 uInk; varying vec2 vUv;
    float lin(vec2 uv) { float z = texture2D(tD, uv).x * 2.0 - 1.0; return 2.0 * uNear * uFar / (uFar + uNear - z * (uFar - uNear)); }
    float ink() { vec2 o = uO / uRes; float d = lin(vUv); if (d > uFade.y) return 0.0;
      float c = 1.0 / d, l = 1.0 / lin(vUv - vec2(o.x, 0.0)), r = 1.0 / lin(vUv + vec2(o.x, 0.0)), b = 1.0 / lin(vUv - vec2(0.0, o.y)), t = 1.0 / lin(vUv + vec2(0.0, o.y));
      float e = (abs(l + r - 2.0 * c) + abs(b + t - 2.0 * c)) * d;
      return smoothstep(uT.x, uT.y, e) * (1.0 - smoothstep(uFade.x, uFade.y, d)); }
    void main() {
    #ifdef COPY
      gl_FragColor = vec4(texture2D(tC, vUv).rgb, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      gl_FragColor.rgb = mix(gl_FragColor.rgb, uInk, ink());
    #else
      gl_FragColor = vec4(uInk, ink());
    #endif
    }`, VS = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
  const quad = (copy) => { const m = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: (copy ? '#define COPY\n' : '') + FS, depthTest: false, depthWrite: false, transparent: !copy, toneMapped: copy });
    const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; const s = new THREE.Scene(); s.add(q); return s; };
  const OV = quad(false), CP = quad(true); let own = null;
  const size = () => { R.getDrawingBufferSize(sz); const w = Math.max(1, sz.x | 0), h = Math.max(1, sz.y | 0); U.uRes.value.set(w, h); U.uO.value = Math.max(1.4, h / 844 * 1.6); return [w, h]; };
  S.edges = { U, own: () => own };
  PF.draw = (scene, camera, focus) => {
    if (!S.edgeOn) return draw0(scene, camera, focus);
    U.uNear.value = camera.near; U.uFar.value = camera.far;
    if (PF.GFX.level > 0) { draw0(scene, camera, focus); const rt = PF.target(); if (!rt || !rt.depthTexture) return; size(); U.tD.value = rt.depthTexture; const ac = R.autoClear; R.autoClear = false; R.setRenderTarget(null); R.render(OV, cam); R.autoClear = ac; return; }
    const [w, h] = size(); if (!own || own.width !== w || own.height !== h) { if (own) own.dispose(); const dt = new THREE.DepthTexture(w, h); dt.type = THREE.UnsignedIntType; own = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthTexture: dt, depthBuffer: true }); }
    R.shadowMap.enabled = false; R.setRenderTarget(own); R.render(scene, camera); R.setRenderTarget(null); U.tC.value = own.texture; U.tD.value = own.depthTexture; R.render(CP, cam); };
  S.edgeOn = true;
}
// every shader and picture ready before the climb starts (T2: a 300-380 ms frame at each zone change and at the podium, things seen the first time):
// all of it shown for one compile, its pictures uploaded, then hidden again
function prewarm(E) { const R = E.renderer, hid = []; E.scene.traverse((o) => { if (!o.visible) { hid.push(o); o.visible = true; } });
  // (a shader is built anew for every setting: with or without sun shadows, for the screen or for the picture the post pass works on. So the warm-up has to have exactly the
  //  setting the game draws with (look.js draw): it used to build two sets nobody needed, 82 of 123 on Low, and 2 to 3 s of the loading)
  const HI = !!(E.POSTFX && E.POSTFX.GFX.level > 0), SM = R.shadowMap, sm0 = [SM.enabled, SM.autoUpdate, SM.needsUpdate]; if (!S.edgeOn) { SM.enabled = HI; SM.autoUpdate = SM.needsUpdate = false; }
  try { const PF = E.POSTFX, tmp = !(PF && PF.GFX.level > 0) && S.edgeOn ? new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType }) : null, tgt = PF && PF.GFX.level > 0 ? PF.target() : tmp, old = R.getRenderTarget(); R.setRenderTarget(tgt); R.compile(E.scene, E.camera); R.setRenderTarget(old); if (tmp) tmp.dispose(); } catch (e) { console.warn('prewarm', e); }
  const seen = new Set(); E.scene.traverse((o) => { const ms = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []; for (const m of ms) for (const k of ['map', 'alphaMap']) { const t = m[k]; if (t && !seen.has(t)) { seen.add(t); try { R.initTexture(t); } catch (e) {} } } });
  // (the geometry too: a mesh's buffers go to the GPU the first time it is drawn: every tile's fine level, every zone's plants and ledge, drawn once at load
  // into a tiny picture with nothing culled)
  // (BUG 228: an InstancedMesh still at count 0 (the jugs he has taken: none till the first right answer) is never drawn, so its first draw (a
  //  first-use GPU frame of 90-190 ms) came at the first right answer: one instance each for this draw; and on High into the real (multisampled) target)
  try { const cul = [], ims = []; E.scene.traverse((o) => { if (o.isMesh && o.frustumCulled) { cul.push(o); o.frustumCulled = false; } if (o.isInstancedMesh && o.count === 0 && o.instanceMatrix.count > 0) { ims.push(o); o.count = 1; } });
    const real = HI ? E.POSTFX.target() : null, old = R.getRenderTarget(), vp = R.getViewport(new THREE.Vector4());
    if (real) { R.setRenderTarget(real); R.render(E.scene, E.camera); } else { R.setRenderTarget(null); R.setViewport(0, 0, 8, 8); R.render(E.scene, E.camera); R.setViewport(vp); R.clear(); } R.setRenderTarget(old); for (const o of ims) o.count = 0;
    for (const o of cul) o.frustumCulled = true; } catch (e) { console.warn('prewarm geo', e); }
  [SM.enabled, SM.autoUpdate, SM.needsUpdate] = sm0; for (const o of hid) o.visible = false; return seen.size; }
const fmtClimb = (s0) => { const s = Math.round(s0 * 10) / 10, m = Math.floor(s / 60), r = s - m * 60; return m ? `${m}:${r.toFixed(1).padStart(4, '0')}` : `${r.toFixed(1)} s`; };
async function loadKit() {   // (the shapes the game counts with: grips, answer sizes; what is drawn comes from the gear set, WD.dress)
  const P = (f) => loadGLB(`models/climb/climb2-${f}.glb?v=${KV}`), [hs, it, ia, ic, qs] = await Promise.all([P('holds'), P('icetool').catch(() => null), P('iceanswer').catch(() => null), P('iceanswer-crack').catch(() => null), Promise.all([P('qslab'), P('qslab-s')]).catch(() => [])]);
  KIT.lp = true; KIT.icetool = it ? it.scene : null;
  { const pm = ia && ia.scene.getObjectByName('SM_IcePatch'), cm = ic && ic.scene.getObjectByName('SM_IcePatchCrack'), wo = ic && ic.scene.getObjectByName('WaterOut'); if (pm && cm) KIT.ice = { patch: pm.geometry, crack: cm.geometry, water: wo ? wo.position.clone() : new THREE.Vector3(0, -0.15, 0.04) }; }
  KIT.qsl = qs.map((g) => { const m = g.scene.getObjectByName('SM_QSlab'), t = g.scene.getObjectByName('Text_QSlab'); if (!m || !t) return null; m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox; return { geo: m.geometry, fw: +t.userData.face_w || 2.3, fh: +t.userData.face_h || 0.64, fz: t.position.z, w: b.max.x - b.min.x, h: b.max.y - b.min.y }; }).filter(Boolean);
  KIT.holdLP = true; for (const n of ['Jug', 'Edge', 'Sloper', 'Pinch', 'Bar', 'Crimp']) { const m = hs.scene.getObjectByName('SM_Hold_' + n), gp = hs.scene.getObjectByName('Grip_' + n); KIT.holds.push(m.geometry); KIT.holdsLo.push(m.geometry.clone()); KIT.grip.push(gp.position.clone()); } NH = KIT.holds.length;
  const rg = hs.scene.getObjectByName('SM_Hold_AnswerRing'), an = hs.scene.getObjectByName('SM_Hold_Answer'), ga = hs.scene.getObjectByName('Grip_Answer'); KIT.ring = rg ? rg.geometry.clone().scale(AS, AS, AS) : null; KIT.answer = an.geometry.clone().scale(AS, AS, AS); KIT.gripA = ga ? ga.position.clone().multiplyScalar(AS) : null; KIT.holdRough = an.material.roughness ?? 0.35;
  KIT.pieces = []; for (let i = 0; i < 12; i++) { const m = hs.scene.getObjectByName('SM_HoldBreak_' + i); if (!m) break; const g = m.geometry.clone().scale(AS, AS, AS); g.computeBoundingBox(); const c = g.boundingBox.getCenter(new THREE.Vector3()); g.translate(-c.x, -c.y, -c.z); KIT.pieces.push({ geo: g, at: c, mat: m.material }); }
}
// (v178: the ice tools: B1's tool (grip at its origin, shaft +Y, pick +Z) in a holder the old axe code knows (shaft +X, pick -Z), on each hand bone: the shaft
//  along the knuckle line (the head over the index finger), the pick the way the fingers point, the grip a little into the palm. The grip in the climber's colour)
const TOOL_COL = CREW ? CREW_C : [0xff8a1f, 0x3a8dff, 0xf2b705, 0xff5fa8], TOOL_S = +(Q.get('its') ?? 1);
function giveTools(C, sc, lane) { if (!KIT.icetool || C.axeL) return; const fb = (n) => { let b = null; sc.traverse((o) => { if (!b && o.isBone && o.name.replace(/^mixamorig:?/, '') === n) b = o; }); return b; }, w = (b) => b.getWorldPosition(new THREE.Vector3());
  const R = new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 0, -1)), tq = new THREE.Quaternion().setFromRotationMatrix(R);
  for (const [side, S0] of [['L', 'Left'], ['R', 'Right']]) { const H = C.B['hand' + side], M = C.B['mid' + side], I = fb(S0 + 'HandIndex1'), P = fb(S0 + 'HandPinky1'), T = fb(S0 + 'HandThumb1'); if (!H || !M || !I || !P) continue;
    const h = w(H), d = w(M).sub(h), f = d.clone().normalize(), k = w(I).sub(w(P)); k.addScaledVector(f, -k.dot(f)).normalize(); let n = new THREE.Vector3().crossVectors(f, k);
    if (T) { const t = w(T).sub(h); t.addScaledVector(f, -t.dot(f)).addScaledVector(k, -t.dot(k)); if (t.dot(n) < 0) n.negate(); }
    const g = h.clone().addScaledVector(f, d.length() * 0.75).addScaledVector(n, d.length() * 0.35), Y = new THREE.Vector3().crossVectors(f.clone().negate(), k);   // (holder: X = k (shaft), Z = -f (so -Z, its pick, = f))
    const Wm = new THREE.Matrix4().makeBasis(k, new THREE.Vector3().crossVectors(new THREE.Vector3().copy(f).negate(), k).normalize(), f.clone().negate()).setPosition(g); void Y;
    const G = new THREE.Group(); G.name = 'IceAxe_' + side; H.add(G); new THREE.Matrix4().copy(H.matrixWorld).invert().multiply(Wm).decompose(G.position, G.quaternion, G.scale); G.scale.multiplyScalar(TOOL_S);
    const tool = KIT.icetool.clone(true); tool.quaternion.copy(tq); tool.traverse((o) => { if (!o.isMesh) return; o.material = lpMat(o.material).clone(); if (o.material.userData.tint || /Grip$/.test(o.name)) o.material.color.setHex(TOOL_COL[lane % 4]); o.castShadow = false; o.userData.noCast = true; o.frustumCulled = false; });
    G.add(tool); G.visible = false; C.gear.push(G); C['axe' + side] = G; } }
let NH = 3; const HW = [0.3, 0.38, 0.65, 0.8, 0.86, 1];   // (B1's six: mostly round jugs and slopers as in Michal's ref1, fewer long edges and bars)
const HT = (lane, r, side) => { const x = hh(r * 2.31 + side * 0.77 + lane * 4.1); if (NH !== 6) return Math.floor(x * (NH - 0.001)); let i = 0; while (x > HW[i]) i++; return i; };   // (which hold shape: 0 jug, 1 edge, 2 sloper, 3 pinch, 4 bar, 5 crimp)
function cloneSkinned(src) {
  const out = src.clone(true), from = new Map(), to = new Map();
  (function par(a, b) { from.set(b, a); to.set(a, b); for (let i = 0; i < a.children.length; i++) par(a.children[i], b.children[i]); })(src, out);
  out.traverse((n) => { if (!n.isSkinnedMesh) return; const o = from.get(n); n.skeleton = o.skeleton.clone(); n.bindMatrix.copy(o.bindMatrix); n.skeleton.bones = o.skeleton.bones.map((b) => to.get(b)); n.bind(n.skeleton, n.bindMatrix); });
  return out;
}
const RK = 1.69;   // (1.3 × the Mountain Bike size: Foxino ~1.1 m to the top of his head, arms 0.30 m, legs 0.41 m: the hold ladder is sized for this)
const BN = { hips: 'Hips', spine: 'Spine1', chest: 'Spine2', head: 'Head', armL: 'LeftArm', foreL: 'LeftForeArm', handL: 'LeftHand', armR: 'RightArm', foreR: 'RightForeArm', handR: 'RightHand',
  legL: 'LeftUpLeg', kneeL: 'LeftLeg', footL: 'LeftFoot', toeL: 'LeftToe_End', legR: 'RightUpLeg', kneeR: 'RightLeg', footR: 'RightFoot', toeR: 'RightToe_End', midL: 'LeftHandMiddle1', midR: 'RightHandMiddle1' };
// each climber's own shoe: how far it reaches past the ankle toward the rock when the toes point up and in (each model's shoes differ: Rob's and Bruno's hung 6 cm short), and footholds high enough for his legs (Rob's are short)
function shoeFit(C, wpos) { const B = C.B, an = wpos(B.footL), to = wpos(B.toeL), th = Math.atan2(0.49, 0.87) - Math.atan2(to.y - an.y, to.z - an.z), c = Math.cos(th), s = Math.sin(th), v = new THREE.Vector3(); let hi = -1;
  const PT = { L: [], R: [] }, iq = {}; for (const k of ['L', 'R']) iq[k] = B['foot' + k].matrixWorld.clone().invert();
  C.sc.traverse((o) => { if (!o.isSkinnedMesh || !o.visible) return; const bs = o.skeleton.bones, sd = bs.map((b) => { let q = b; while (q && q !== B.footL && q !== B.footR) q = q.parent; return q === B.footL ? 'L' : q === B.footR ? 'R' : 0; }), fi = bs.indexOf(B.footL), si = o.geometry.attributes.skinIndex, sw = o.geometry.attributes.skinWeight, own = new Set(bs.map((b, i) => { let q = b; while (q && q !== B.footL) q = q.parent; return q ? i : -1; })); if (fi < 0) return;
    for (let i = 0; i < si.count; i++) { let w = 0; for (let k = 0; k < 4; k++) { const b = si.getComponent(i, k), x = sw.getComponent(i, k); if (own.has(b)) w += x; if (x > 0.5 && sd[b]) PT[sd[b]].push(o.getVertexPosition(i, new THREE.Vector3()).applyMatrix4(o.matrixWorld).applyMatrix4(iq[sd[b]])); } if (w < 0.6) continue; o.getVertexPosition(i, v).applyMatrix4(o.matrixWorld).sub(an); hi = Math.max(hi, v.z * c - v.y * s); } });
  C.shoe = ['L', 'R'].map((k) => { const out = new Set(); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let e = -1; e < 2; e++) { if (!a && !b && !e) continue; let m = -1e9, q = null; for (const p of PT[k]) { const d = p.x * a + p.y * b + p.z * e; if (d > m) { m = d; q = p; } } if (q) out.add(q); } return [...out]; }); C.fd = [0, 0];
  C.sole = hi > 0.02 ? hi : 0.8 * C.footLen + 0.02; const L = C.legLen, h = 0.24; C.fup = cl((0.78 * L - 0.45 * C.footLen + 0.07 - Math.sqrt(Math.max(0, (0.8 * L) ** 2 - h * h))) / L, FUP, 0.55); }
// a planted foot presses in until its shoe meets the rock (each shoe turns its own way as the leg bends)
function footFit(C, T, dt) { if (!(dt > 0) || !IZ.z || C.gearOn && !(RCH && ICEK)) return; const fd = C.gearOn ? C.fi || (C.fi = [0, 0]) : C.fd; const pz = _pf.z, m = [C.B.footL, C.B.footR];
  for (let j = 0; j < 2; j++) { if (FLY[j + 2] > 0.02 || T[j + 2].w < 0.9 || !C.shoe[j].length) continue; m[j].getWorldPosition(_v1); if (_v1.distanceTo(T[j + 2].p) > 0.03) continue; let g = 9; for (const q of C.shoe[j]) { _v2.copy(q).applyMatrix4(m[j].matrixWorld); g = Math.min(g, pz - _v2.z - iz(_v2.x, _v2.y)); }
    if (g < 1) fd[j] = cl(fd[j] - cl(g + 0.006, -0.05, 0.05) * Math.min(1, dt * 9), -0.12, 0.08); } }
// (the crampons came with Foxino's own mount: under Rob's, Bruno's and Holly's boots they hung lower and tilted, up to 17 cm off the sole. In the bind pose each one goes level under its own boot, along the foot)
function cramponFit(C, wpos) { ['L', 'R'].forEach((k, j) => { const o = C.sc.getObjectByName('Crampon_' + k), ft = C.B['foot' + k], toe = C.B['toe' + k]; if (!o || !ft || !toe || o.parent !== ft || !C.shoe[j].length) return;
  const d = wpos(toe).sub(wpos(ft)); d.y = 0; d.normalize(); const X = new THREE.Vector3(d.z, 0, -d.x), P = C.shoe[j].map((q) => q.clone().applyMatrix4(ft.matrixWorld)), R = (f) => { const a = P.map(f); return [Math.min(...a), Math.max(...a)]; }, x = R((p) => p.dot(X)), z = R((p) => p.dot(d)), y0 = R((p) => p.y)[0];
  const G = new THREE.Box3(), inv = o.matrixWorld.clone().invert(); o.traverse((m) => { if (m.isMesh) { m.geometry.computeBoundingBox(); G.union(m.geometry.boundingBox.clone().applyMatrix4(inv.clone().multiply(m.matrixWorld))); } });
  const ws = o.getWorldScale(new THREE.Vector3()), s = cl((z[1] - z[0]) * 1.04 / Math.max(0.01, (G.max.z - G.min.z) * ws.z), 0.7, 1.2), q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, new THREE.Vector3(0, 1, 0), d)); ws.multiplyScalar(s);
  const c = G.getCenter(new THREE.Vector3()); c.y = G.max.y; c.multiply(ws).applyQuaternion(q); const at = X.clone().multiplyScalar((x[0] + x[1]) / 2).addScaledVector(d, (z[0] + z[1]) / 2).setY(y0 + 0.002).sub(c);
  new THREE.Matrix4().compose(at, q, ws).premultiply(ft.matrixWorld.clone().invert()).decompose(o.position, o.quaternion, o.scale); o.updateMatrixWorld(true); }); }
// (the crew's colours: flat, as Michal's file draws them; "Accent" in the climber's own, "Skin" each one's own tone (the cheeks are a shade in the vertex colours); the other materials are shared by all four)
const _crewM = new Map(), SKIN_LIT = +(Q.get('skinlit') ?? 0.32);   // (lead: the faces came out dark on the podium, Mia's grey: the skin lights itself a little)
function crewTint(sc, lane) { const f = (m) => { const a = /accent/i.test(m.name), sk = /^skin/i.test(m.name), id = m.uuid + (a || sk ? lane : ''); let b = _crewM.get(id); if (!b) { b = new THREE.MeshLambertMaterial({ name: m.name, color: m.color.clone(), map: m.map || null, vertexColors: !!m.vertexColors, flatShading: true, side: m.side }); if (a) b.color.setHex(CREW_C[lane]); if (sk) { b.color.setHex(CREW_SKIN[lane]); b.emissive.setHex(CREW_SKIN[lane]).multiplyScalar(SKIN_LIT); } _crewM.set(id, b); } return b; };
  sc.traverse((o) => { if (o.isMesh) o.material = Array.isArray(o.material) ? o.material.map(f) : f(o.material); }); }
function giveAxes(C) { if (C.axeL) return; const lane = C.lane; giveTools(C, C.sc, lane); for (const a of [C.axeL, C.axeR]) if (a) { a.scale.multiply(new THREE.Vector3(1.2, 1.7, 1.3)); a.traverse((o) => { if (!o.isMesh) return; const f = (m) => { m = m.clone(); if (/grip|shaft/i.test(m.name)) m.color.setHex(TOOL_COL[lane % 4]); else m.color.setHex(0x26304f); return m; }; o.material = Array.isArray(o.material) ? o.material.map(f) : f(o.material); }); } }   // (thicker, a longer pick, a dark head: they read on a phone, on light ice)
async function makeClimber(E, file, lane, name, cast = true) {
  const g = await rideGLB(file), mk = MVF.find((m) => file.includes(m[0])), mg = RCH && MVC && mk ? await loadGLB(mvURL(mk[0])).catch(() => null) : null, m5 = mg && mk[0] === 'crew' ? await loadGLB(CREW5).catch(() => null) : null, sc = cloneSkinned(g.scene); sc.scale.setScalar(RK);   // (m5: the clips of the big moments; mg: Blender A's hand-made climbing clips, no mesh)
  sc.traverse((o) => { if (/bike|wheel|fork|chain|pedal|crank|saddle|handle/i.test(o.name) && o !== sc) o.visible = false; if (o.isMesh) { o.castShadow = cast && o.isSkinnedMesh; if (!o.castShadow) o.userData.noCast = true; if (!o.isSkinnedMesh) o.userData.noCast = true; o.receiveShadow = true; if (o.isSkinnedMesh) o.frustumCulled = false; } });
  if (file === CREW_F) crewTint(sc, lane);
  const root = new THREE.Group(); root.add(sc); E.scene.add(root);
  const B = {}; for (const k in BN) { let b = null; sc.traverse((o) => { if (!b && o.isBone && o.name.replace(/^mixamorig:?/, '') === BN[k]) b = o; }); B[k] = b; }
  const rest = new Map(); sc.traverse((o) => { if (o.isBone) rest.set(o, o.quaternion.clone()); });
  root.updateMatrixWorld(true);
  const wpos = (b) => b.getWorldPosition(new THREE.Vector3()), hip = wpos(B.hips), len = (a, b) => wpos(a).distanceTo(wpos(b));
  const gear = []; sc.traverse((o) => { if (/^(IceAxe|Crampon)_/.test(o.name)) { gear.push(o); o.visible = false; } });
  const C = { file, name, root, sc, B, rest, lane, u: LANES[lane], hipsLocal: hip, jugs: new Map(), jugList: [], hidden: null, gear, gearOn: false,
    axeL: sc.getObjectByName('IceAxe_L'), axeR: sc.getObjectByName('IceAxe_R'),
    armLen: len(B.armL, B.foreL) + len(B.foreL, B.handL), legLen: len(B.legL, B.kneeL) + len(B.kneeL, B.footL), footLen: len(B.footL, B.toeL),
    hr: FR, st: 'stand', p: 0, dur: 0, queue: 0, restT: 0, from: null, to: null, bodyH: 0, wait: 0, slowT: 0, fin: false, finT: 0, ai: null, grabbed: false,
    tgt: [0, 1, 2, 3].map(() => ({ p: new THREE.Vector3(), w: 1 })) };
  giveAxes(C); 
  C.jx = /bear|rob/.test(file) ? 0.48 : /foxino|hare/.test(file) ? 0.42 : 0.37; if (mg) mvBind(C, mg, mk, m5);
  // B3's 20 clips (when the file has them): they move the body, head, shoulders and fingers; the IK then puts the hands and feet on the holds
  // (v176: the hang and the feet from his own body: the hips hang arm×0.85 + the torso under the wrists, the ankles leg×0.78 under the hips (Rob's short legs, Bruno's long arms))
  { const sh = wpos(B.armL).add(wpos(B.armR)).multiplyScalar(0.5), hp = wpos(B.legL).add(wpos(B.legR)).multiplyScalar(0.5), tor = sh.y - hp.y;
    C.hipUp = FR * ROW - 0.03 - 0.85 * C.armLen - tor; C.fdrop = 0.03 + 0.85 * C.armLen + tor + 0.78 * C.legLen; C.hipW = wpos(B.legL).distanceTo(wpos(B.legR));
    if (RCH) rchFit(C, sh, hp, tor); }
  if (NAT) shoeFit(C, wpos); if (C.shoe && !/foxino/.test(file) && Q.get('crf') !== '0') cramponFit(C, wpos);
  // (v176: twist-free IK: each limb bone's own axis to its child and its hinge axis (elbows fold forward, knees back), in the bone's frame, from the bind pose)
  C.ikb = [[B.armL, B.foreL, B.handL, 1, B.midL], [B.armR, B.foreR, B.handR, 1, B.midR], [B.legL, B.kneeL, B.footL, -1, B.toeL], [B.legR, B.kneeR, B.footR, -1, B.toeR]].map(([a, b, c, fold, tip]) => {
    const pa = wpos(a), pb = wpos(b), pc = wpos(c), D1 = pb.clone().sub(pa).normalize(), D2 = pc.clone().sub(pb).normalize();
    const H = new THREE.Vector3().crossVectors(D1, new THREE.Vector3(0, 0, fold)).normalize();
    const loc = (bone, D) => { const qi = bone.getWorldQuaternion(new THREE.Quaternion()).invert(), h = H.clone().addScaledVector(D, -H.dot(D)).normalize(); return { d: D.clone().applyQuaternion(qi), h: h.applyQuaternion(qi) }; };
    return { a, b, c, tip, la: loc(a, D1), lb: loc(b, D2), lc: tip ? loc(c, wpos(tip).sub(pc).normalize()) : null, arm: fold > 0, amax: file === CREW_F ? CREW_ARM : 0, cRest: rest.get(c).clone(), Hc: new THREE.Vector3() }; });
  const AN = g.animations && g.animations.length ? g.animations : file === CREW_F && mg ? mg.animations.filter((a) => !/^(climb|ice)_|^ledge_(up|on|stand)/.test(a.name)) : [];   // (the crew: the standing, summit and podium loops come in the clip file)
  if (AN.length) { C.mixer = new THREE.AnimationMixer(sc); C.acts = {}; for (const a of AN) C.acts[a.name] = C.mixer.clipAction(a); C.hipsRest = B.hips.position.clone(); }
  return C;
}
// the hold a limb uses: lane, row, side (+1 = his left = +X); route jugs (after a right answer) hold both hands on one big hold
function latAt(C, r) { let o = 0; for (const [r0, off] of C.jugList) if (r >= r0) o = off * (1 - sstep(r0, r0 + 8, r)); return o; }
// the holds are staggered: each side has a hold every other row (his left on even rows, his right on odd ones), so they can be big, as in Michal's ref1;
// a hand or foot goes to its side's hold at or below the row (a route jug or a ledge: every row). One move = one hand and the other foot (a diagonal)
const LPP = +(Q.get('lpp') ?? 46);
const MATCH = B2B && Q.get('match') !== '0', MATCH_X = 0.055;   // (v176: matched hands on the spaced holds; &match=0 the v175 pose)   // (B2B landscape: the smallest plate on screen, px (words ~17 px))
const LS_NEAR = +(Q.get('lsnear') ?? 4), LS_LOW = +(new URLSearchParams(location.search).get('lslow') ?? 1.4), LANDK = +(Q.get('lk') ?? 1.9), PORTK = +(Q.get('pk') ?? 1.8), isLand = () => innerWidth > innerHeight * 1.05, NWK = () => (isLand() ? 1 : cl(390 / innerWidth, 1, 1.1)), jugK = () => (isLand() ? LANDK : PORTK * NWK()),   /* (v173b: a 360 px phone: pills ×1.08) */ jugZ = () => Math.min(jugK(), 1.3);   // (landscape: the answer jugs and their words 1.35x: the short screen shows them small)
// (v173, Michal: "make it from more far away": the camera sits ZW times further out between questions and ZQ times for a question (his words stay ~20 px+);
//  his answer pills are 1.85-2x as big (only 1.3x as thick), MY_X apart and nudged MY_S away from Rob's route so the big pills never touch Rob's holds)
const ZFAR = () => +(Q.get('zfar') ?? (isLand() ? ZQ : 2.5)),   /* (landscape: lsFrame frames it) */ ZW0 = +(Q.get('zw') ?? 0), ZWf = () => ZW0 || (isLand() ? 2.4 : LOW ? 2.05 : 2.2), ZQ = +(Q.get('zq') ?? 1.8), AHEAD = +(Q.get('ahead') ?? 1.0), MY_X = +(Q.get('ansx') ?? 1.1), MY_S = 0.1, myOff = (k) => [MY_X, 0, -MY_X][k] * NWK() - MY_S;
// (out Z times, to the side and down less (more frontal: the three pills nearly the same size): a level camera; from far below the climbers under him came up big in the front of the picture)
const QC_ON = Q.get('qcam') === '0' ? 0 : 1, QC_HOLD = 0.7;   // (the camera's middle on the question board, see camera(); &qcam=0: always on him, as before)
const CAM_FLOOR = 0.6, camFloor = (y) => { const d = y - CAM_FLOOR, b = CAM_FLOOR; return d >= b ? y : CAM_FLOOR + (d <= -b ? 0 : (d + b) * (d + b) / (4 * b)); };   // (T1: landscape, a big fall in the first world took the camera under the grass: from 1.2 m down it eases to a stop at 0.6 m)
const ZV = +(Q.get('zv') ?? 0.3), ZSD = +(Q.get('zs') ?? 0.5), zoomOut = (pos, look, Z) => { pos.sub(look); pos.x *= 1 + (Z - 1) * ZSD; pos.z *= Z; pos.y *= 1 + (Z - 1) * ZV; pos.add(look); };
const SC_INK = CREW ? CREW_C : [0xffb321, 0xe8423a, 0x3d9be9, 0xff6fae];   // (Summit: each route's holds in its climber's race colour (RACE_C), as Michal colours his routes; the answer pills and slab stay as they are)
const HMUL = +(Q.get('hmul') ?? (MONO ? 1.18 : 1)), HSC = +(Q.get('hsc') ?? (MONO ? 1.12 : 1));   // (v176 light rock: the holds' faces lighter (light grey stone, not dark specks); hsc: a test of their drawn size)
const HS = 1.45 * HSC, AS = 1.2, CAM_SIDE = +(Q.get('cside') ?? 1.5), CAM_LOW = +(Q.get('clow') ?? 1.5);   // (the holds' size over B1's, made for a 0.36 m ladder; the answer jug's)
const onRow = (r, side) => (SP === 2 ? (((r + (side > 0 ? 0 : 2)) % 4) + 4) % 4 === 0 : ((r + (side > 0 ? 0 : 1)) & 1) === 0);
// (the rest holds: where he waits for an answer there is a second hold, level with his high one, so he can hang from either arm)
const SWAP = Q.get('swap') !== '0', SWT0 = 3.6, SWT = 4.6, restRow = (C, r) => SWAP && RCH && C === S.me && r > 0 && !isLedge(r) && secOf(r) < 3 && !!((C.restH && C.restH.has(r)) || (B2B && S.phase === 'climb' && (MYST || STOPS).indexOf(r) >= S.qi));
// (waiting: how many times he has changed arms, and how long ago)
function swapOf(C) { const w = C.restT - SWT0; if (C.st !== 'idle' || !(w > 0) || C.gearOn || !restRow(C, C.hr)) return null; const n = Math.floor(w / SWT); _sw.odd = n % 2 === 0; _sw.t = w - n * SWT; return _sw; }
const _sw = { odd: false, t: 0 };
const sideRow = (C, r, side) => { for (let k = 0; k <= 2 * SP - 1; k++) { const rr = r - k; if (C.rsOn && k === 0 || C.jugs.has(rr) || isLedge(rr) || onRow(rr, side)) return rr; } return r - 2 * SP + 1; };
let WD = null, ACT = null, MV = null; const SEAT = true;   // (WD: the world of climb5world.js: WD.depth(u, h) = how far the rock stands in front of the plane of the holds)
function wz(u, h) { const d = WD ? WD.depth(u, h) : null; return d == null || d < -1.5 ? -0.4 : d; }
// a hold's (slab's, jug's) depth: its base plane SEAT_IN into the most forward rock under its footprint
const seatZ = (u, h, ru = 0.08, rh = 0.08) => SEAT && WD ? rockAt(u, h, ru * HSC, rh * HSC) - SEAT_IN : 0;
function rockAt(u, h, ru = 0.08, rh = 0.08) { if (!SEAT || !WD) return 0; let m = wz(u, h);
  for (const [a, b] of [[ru, 0], [-ru, 0], [0, rh], [0, -rh], [ru * 0.7, rh * 0.7], [-ru * 0.7, rh * 0.7], [ru * 0.7, -rh * 0.7], [-ru * 0.7, -rh * 0.7]]) m = Math.max(m, wz(u + a, h + b)); return m; }
const SEAT_IN = +(Q.get('seatin') ?? 0.02);   // (a hold's back sinks this far into the rock under it)
// a point kept at least minD in front of the rock (its height on the wall found by two steps along the profile): a swinging foot's straight path
// would cut through a lip that juts out between two footholds; the hips keep the belly off a lip
const _pk = {}; function keepOff(p, minD) { if (!SEAT || !WD) return p; let h = p.y; for (let k = 0; k < 2; k++) { prof(h, _pk); h += (p.y - _pk.y) * _pk.ty + (p.z - _pk.z) * _pk.tz; } prof(h, _pk);
  const need = rockAt(p.x, h, 0.08, 0.14) + minD - ((p.y - _pk.y) * _pk.ny + (p.z - _pk.z) * _pk.nz); if (need > 0) { p.y += _pk.ny * need; p.z += _pk.nz * need; } return p; }
const KEEP_F = +(Q.get('keepf') ?? 0.12), KEEP_H = +(Q.get('keeph') ?? 0.34), KEEP_B = +(Q.get('keepb') ?? 0.12), KEEP_CH = Q.get('keepch') === '1';   // (the hips' target is ~0.2 m out from the pelvis bone)
// a foot smearing on the bare rock: on the most forward rock round the shoe (its toe reaches ~12 cm, above or below the ankle)
// (T1, Summit's ice: up to 0.4 m deep gaps between its blocks: a foot or a pick set on the plane in front of one hung in the air. How deep the ice is, in
//  5 cm cells, from Michal's own blocks (~15 ms, once); a foot takes the flushest spot within 15 cm, a pick reaches in after the ice. A row's target
//  stands still, so this never jitters; &icefit=0: as before)
const ICEFIT = SUMMIT && Q.get('icefit') !== '0', IZ = { x0: SUMMIT && MATCH && Q.get('nat') !== '0' ? -6.4 : -5.4, y0: SUMMIT && MATCH && Q.get('nat') !== '0' ? -1 : 51.5, d: 0.05, w: SUMMIT && MATCH && Q.get('nat') !== '0' ? 256 : 216, h: SUMMIT && MATCH && Q.get('nat') !== '0' ? 1440 : 390, z: null }, FDY = [0, 0.05, -0.05, 0.1, -0.1, 0.15, -0.15], FDX = [0, 0.05, -0.05];
function rockGrid() { const { x0: X0, y0: Y0, d: D, w: W, h: H } = IZ, Z = new Float32Array(W * H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const d = WD.depth(-(X0 + x * D), Y0 + y * D); Z[y * W + x] = d == null ? -0.4 : Math.max(-0.4, d); } IZ.z = Z; _spot.clear(); }
const iz = (u, h) => (IZ.z ? IZ.z[cl(Math.round((h - IZ.y0) / IZ.d), 0, IZ.h - 1) * IZ.w + cl(Math.round((-u - IZ.x0) / IZ.d), 0, IZ.w - 1)] : 0);   // (over the hold plane, m; his x is mirrored)
const ICEK = Q.get('icek') !== '0';   // (0: the feet on the ice as before)
const FSOLE = +(Q.get('fsole') ?? -0.012);   // (the sole's outside this far into the rock's face: no gap shows)
const FUP = +(Q.get('fup') ?? 0.2);   // (bent knees: the feet this much of a leg higher than hanging straight)
const latF = (C, r) => latAt(C, NAT ? r + FR : r);
const _spot = new Map();
function footPos(C, r, side, out, lat = null) { const u = C.u + (lat != null ? lat : latAt(C, r)) + side * COL;
  if (ICEFIT && IZ.z && (NAT || secOf(r) >= 3)) { const h = r * ROW, fk = Math.round(h * 500) * 8192 + Math.round((u + 8) * 500), kn = _spot.get(fk); if (kn) return wp(kn[0], kn[1], kn[2], out); let best = 1e9, bu = u, bh = h, bz = 0;   // (each foothold is looked for once)
    for (const dy of FDY) for (const dx of FDX) { let lo = 9, hi = -9; for (const a of [-0.1, -0.05, 0, 0.05, 0.1]) for (const b of [-0.05, 0.05]) { const z = iz(u + dx + b, h + dy + a); lo = Math.min(lo, z); hi = Math.max(hi, z); }
      const c = (hi - lo) - 0.3 * hi + 0.25 * Math.abs(dy) + 0.3 * Math.abs(dx); if (c < best) { best = c; bu = u + dx; bh = h + dy; bz = hi; } }
    if (_spot.size > 6000) _spot.clear(); _spot.set(fk, [bu, bh, Math.max(bz, -0.25)]); return wp(bu, bh, Math.max(bz, -0.25), out); }
  return wp(u, r * ROW, SEAT && WD ? rockAt(u, r * ROW, 0.1, 0.2) : 0, out); }
function holdPos(C, r, side, out, d = 0.03) {
  if (C.jugs.has(r)) { const u = C.u + C.jugs.get(r); return wp(u + side * (RCH ? C.jugX : 0.07), r * ROW, d + 0.02 + seatZ(u, r * ROW, 0.22, 0.12), out); }
  const u = C.u + latAt(C, r) + side * colOf(C, r, side); return wp(u, r * ROW, d + seatZ(u, r * ROW), out);   // (B3's wall: nothing comes more than 2 cm out of the face plane, and his holds reach 16 cm back into it: holds sit on the plane)
}
// (v176, T1 bug 3: standing on a ledge he was sunk ~0.3 m into it: the profile's step is not B3's ledge model. Its real top, from a ray straight down
//  onto the model at that spot (once a spot), lifts his feet and hips)
const _ltop = new Map(); let _lray = null;
function ledgeDY(r, x, z) { if (!isLedge(r) || r <= 0 || r >= TOPR || !S.ledges || !S.ledges.length || Q.get('ltop') === '0') return 0; const key = r * 4096 + Math.round(x * 20) * 64 + Math.round(z * 20); let d = _ltop.get(key); if (d != null) return d;
  prof(r * ROW, _pf); const y0 = _pf.y; if (!_lray) _lray = new THREE.Raycaster(); _lray.set(_tmp.set(x, y0 + 1.5, z), new THREE.Vector3(0, -1, 0)); _lray.far = 3;
  const hit = _lray.intersectObjects(S.ledges, true).find((h) => h.object.isMesh && !/Plant|Leaf|Flower|Fern|Grass/i.test(h.object.name + ' ' + (h.object.material && h.object.material.name)));
  d = hit ? cl(hit.point.y - y0, -0.15, 0.6) : 0; _ltop.set(key, d); return d; }
// the targets for the wrist (hand) and the ankle (foot) on a hold; on a ledge row the hands grip its lip and the feet stand on its top
const NAT = MATCH && Q.get('nat') !== '0', NATL = NAT && SUMMIT;
// (Michal, 21 Dec: "work on fixing the animations of climbing": from behind he saw no arms. RCH: each hand keeps its own side, wide of the head, and a move
//  is ONE hand: from beside the hip past the other to its next hold (the holds were staggered so already); &reach=0: the matched hands of 590094a)
// (rows 114-122: the cave stands out between the first two routes: the holds beside it come in, or it hides them)
const RCH = NAT && Q.get('reach') !== '0', colOf = (C, r, side) => (!RCH ? COL : SUMMIT && r === 6 && C.lane === 2 && side < 0 ? Math.min(C.colW, 0.37) : SUMMIT && r > 113 && r < 123 && C.lane < 2 && side === (C.lane ? -1 : 1) ? Math.min(C.colW, C.lane ? 0.26 : 0.38) : C.colW), leadOf = (r) => (onRow(r, 1) ? 1 : -1);
const standZ = (r) => { prof(r * ROW, _pf); return r === 0 ? _pf.z - 0.3 : NATL && r < TOPR ? _pf.z - 0.07 : _pf.z; };   // (Summit: his ledges are 15-20 cm deep on a route)   // (the ground: 0.3 m from the wall; a ledge: the middle of its top)
// the ice wall and the summit's snow: no holds; he plants an ice axe there (the pick in the ice on the hold's spot, the hand on the shaft below it)
const axeRow = (C, r) => C.gearOn && C.axeL && secOf(r) >= 3 && r < TOPR && !C.jugs.has(r) && !isLedge(r);
const AXE_DOWN = 0.14, AXE_OUT = 0.19 + (RCH && ICEK ? 0.045 : 0);   // (the wrist: 14 cm below the spot and 19 cm out; the 36 cm shaft leans 32° into the wall, so the pick reaches the ice 25 cm above the spot)
function wristOn(C, r, side, out) {
  r = !RCH && SP === 2 && MATCH && (r & 1) === 0 && !C.jugs.has(r) && !isLedge(r) && (onRow(r, 1) || onRow(r, -1)) ? r : sideRow(C, r, side);
  if (isLedge(r) && r > 0) { prof(r * ROW - LEDGE_H / 2 - 0.02, _pf); return out.set(C.u + latAt(C, r) + side * colOf(C, r, side), _pf.y + (NATL ? 0.07 : 0.05), _pf.z - (NATL ? 0.24 : 0.17)); }   // (the slab's front is 12 cm out from the lip)
  if (axeRow(C, r)) { holdPos(C, r, side, out, 0); let ao = AXE_OUT;
    if (ICEFIT && IZ.z) { const u = C.u + latAt(C, r) + side * colOf(C, r, side), h = r * ROW; let rock = -9; for (const a of [-0.08, 0, 0.08]) for (const b of [-0.08, 0, 0.08]) rock = Math.max(rock, iz(u + a, h - AXE_DOWN + b));
      ao = cl(AXE_OUT + (iz(u, h) + iz(u, h - 0.05) + iz(u, h + 0.05)) / 3, Math.max(0.02, rock + 0.1), AXE_OUT + 0.1); if (LIPK < 1 && SUMMIT && r > TOPR - 4) ao = Math.max(ao, 0) + 0.1; }   /* (the hand reaches in after the ice, never into the ice under it) */
    prof(r * ROW, _pf); return out.add(_tmp.set(0, -_pf.ty * AXE_DOWN + _pf.ny * ao, -_pf.tz * AXE_DOWN + _pf.nz * ao)); }
  // (on B3's hold: the fingers on its grip point, the wrist 9 cm below it and 3 cm further out (holdPos is 3 cm off the rock); a route jug: its grip, 1.5 × as big)
  if (!RCH && SP === 2 && MATCH && !C.jugs.has(r) && (r & 1) === 0 && !onRow(r, side)) { const hs = -side; if (onRow(r, hs)) {   // (the hold is on the other side: this hand matches onto it, beside the other one)
    const g = KIT.grip.length ? KIT.grip[HT(C.lane, r, hs)] : null, gy = g ? g.y * HS - 0.09 : -0.09, gz = g ? g.z * HS : 0.075;
    holdPos(C, r, hs, out); out.x += side * MATCH_X; prof(r * ROW, _pf); return out.add(_tmp.set(0, _pf.ty * gy + _pf.ny * gz, _pf.tz * gy + _pf.nz * gz)); } }
  const jr = C.jugs.has(r), jk = jr && !KIT.gripA ? 1.5 : 1, g = jr && KIT.gripA ? KIT.gripA : KIT.grip.length ? KIT.grip[jr ? 0 : HT(C.lane, r, side)] : null, hk = jr ? jk : HS, gy = g ? g.y * hk - 0.09 : -0.09, gz = g ? g.z * hk : 0.075;   // (a route jug: the answer hold he leapt to, its own grip)
  holdPos(C, r, side, out); if (!RCH && SP === 2 && MATCH && !jr && !isLedge(r)) out.x += side * MATCH_X; prof(r * ROW, _pf); return out.add(_tmp.set(0, _pf.ty * gy + _pf.ny * gz, _pf.tz * gy + _pf.nz * gz));
}
function ankleOn(C, r, side, out) {
  if (SP === 2 && MATCH && !isLedge(r) && C.fdrop) {   // (v176: the feet smear on the rock leg-length under his hips (one 12 cm lower); on a ledge when it is that low)
    let Lb = r; if (!isLedge(r)) { const y = (r + FR) * ROW - C.fdrop - (side > 0 ? 0 : NAT ? 0.07 : 0.12) + (NAT ? C.fup * C.legLen + (C.gearOn ? 0 : 0.45 * C.footLen) : 0); Lb = Math.max(0, Math.floor(y / ROW / SEC_R) * SEC_R);
      if (y > Lb * ROW + 0.12) { footPos(C, y / ROW, side, out, NAT ? latF(C, r) : null); out.x += side * (Math.max(NAT ? 0.2 : 0.16, C.hipW * 0.55) - COL); prof(y, _pf); if (NAT && !C.gearOn) { const fo = C.sole + FSOLE + C.fd[side > 0 ? 0 : 1]; return out.add(_tmp.set(0, -_pf.ty * 0.45 * C.footLen + _pf.ny * fo, -_pf.tz * 0.45 * C.footLen + _pf.nz * fo)); } return out.add(_tmp.set(0, _pf.ty * 0.05 + _pf.ny * 0.15, _pf.tz * 0.05 + _pf.nz * 0.15)); } }
    const z = standZ(Lb), x = C.u + latAt(C, Lb) + side * 0.11; prof(Lb * ROW, _pf); return out.set(x, _pf.y + 0.1 + ledgeDY(Lb, x, z), z); }
  if (SP === 2) { r = side > 0 || isLedge(r) ? r : r - 1;   /* (T1 bug 3: on a ledge both feet on its top, not one under the lip) */   // (spaced holds: the feet smear on the bare rock (one a row lower), standing on a ledge or a jug they reach)
    if (!isLedge(r) && !C.jugs.has(r)) { footPos(C, r, side, out); prof(r * ROW, _pf); return out.add(_tmp.set(0, _pf.ty * 0.05 + _pf.ny * 0.15, _pf.tz * 0.05 + _pf.nz * 0.15)); } }
  else r = sideRow(C, r, side);
  if (isLedge(r)) { const z = standZ(r), x = C.u + latAt(C, r) + side * 0.11; prof(r * ROW, _pf); return out.set(x, _pf.y + 0.1 + ledgeDY(r, x, z), z); }   // (the ground, a ledge, the summit: standing)
  holdPos(C, r, side, out); prof(r * ROW, _pf); return out.add(_tmp.set(0, _pf.ty * 0.13 + _pf.ny * 0.25, _pf.tz * 0.13 + _pf.nz * 0.25));
}
let FM = null, FM2 = null, FM3 = null, PG0 = null, FLT = null, _tmp = null, _q = null, _q2 = null, _qp = null, _v1 = null, _v2 = null, _v3 = null, _v4 = null, _v5 = null, _m = null, _qs = null, _qc = null;
function initTmp() { FM = new THREE.Vector3(); FM2 = new THREE.Vector3(); FM3 = new THREE.Vector3(); PG0 = new THREE.Vector3(); _tmp = new THREE.Vector3(); _qa = new THREE.Vector3(); _qb = new THREE.Vector3(); _qu = new THREE.Vector3(); _qr = new THREE.Vector3(); _v5 = new THREE.Vector3(); _q = new THREE.Quaternion(); _q2 = new THREE.Quaternion(); _qp = new THREE.Quaternion(); _v1 = new THREE.Vector3(); _v2 = new THREE.Vector3(); _v3 = new THREE.Vector3(); _v4 = new THREE.Vector3(); _m = new THREE.Matrix4(); _qs = new THREE.Quaternion(); _qc = new THREE.Quaternion(); }
// a world-space rotation applied to a bone about its own joint
function rotWorld(bone, q) { bone.getWorldQuaternion(_q2); bone.parent.getWorldQuaternion(_qp); _q2.premultiply(q); bone.quaternion.copy(_qp.invert().multiply(_q2)); bone.updateMatrixWorld(true); }
function aim(bone, tip, dir) { bone.getWorldPosition(_v1); tip.getWorldPosition(_v2); _v2.sub(_v1).normalize(); _q.setFromUnitVectors(_v2, dir); rotWorld(bone, _q); }
// an ice axe in the hand: its shaft (the axe's +x) along dir, then turned about the shaft so its pick (-z) faces the wall (inw)
function aimAxe(hand, axe, dir, inw) {
  axe.getWorldPosition(_v1); axe.localToWorld(_v2.set(0.2, 0, 0)); _v2.sub(_v1).normalize(); _q.setFromUnitVectors(_v2, dir); rotWorld(hand, _q);
  axe.getWorldPosition(_v1); axe.localToWorld(_v2.set(0, 0, -0.1)); _v2.sub(_v1); _v2.addScaledVector(dir, -_v2.dot(dir)); _v3.copy(inw).addScaledVector(dir, -inw.dot(dir));
  if (_v2.lengthSq() < 1e-8 || _v3.lengthSq() < 1e-8) return; _v2.normalize(); _v3.normalize(); if (_v2.dot(_v3) < -0.999) _v3.addScaledVector(_tmp.crossVectors(dir, _v2), 0.05).normalize();
  _q.setFromUnitVectors(_v2, _v3); rotWorld(hand, _q);
}
// two-bone IK: a (upper), b (lower), c (end joint) to target T (weight w: 0 = the pose as it is), bending toward the pole P
function ik2(a, b, c, T, P, w) {
  a.getWorldPosition(_v1); b.getWorldPosition(_v2); c.getWorldPosition(_v3);
  const l1 = _v1.distanceTo(_v2), l2 = _v2.distanceTo(_v3);
  const tgt = _v4.copy(_v3).lerp(T, w), dir = tgt.sub(_v1); let d = dir.length(); dir.multiplyScalar(1 / Math.max(1e-6, d)); d = cl(d, Math.abs(l1 - l2) + 0.01, (l1 + l2) * 0.999);
  const ca = cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1), sa = Math.sqrt(1 - ca * ca);
  const pn = _tmp.copy(P).sub(_v1); pn.addScaledVector(dir, -pn.dot(dir)); if (pn.lengthSq() < 1e-8) pn.set(0, -1, 0); pn.normalize();
  const bx = _v1.x + dir.x * l1 * ca + pn.x * l1 * sa, by = _v1.y + dir.y * l1 * ca + pn.y * l1 * sa, bz = _v1.z + dir.z * l1 * ca + pn.z * l1 * sa;
  const ex = _v1.x + dir.x * d, ey = _v1.y + dir.y * d, ez = _v1.z + dir.z * d;   // (the end joint's place)
  _v2.sub(_v1).normalize(); _v3.set(bx - _v1.x, by - _v1.y, bz - _v1.z).normalize(); _q.setFromUnitVectors(_v2, _v3); rotWorld(a, _q);
  b.getWorldPosition(_v2); c.getWorldPosition(_v3); _v3.sub(_v2).normalize(); _v1.set(ex - _v2.x, ey - _v2.y, ez - _v2.z).normalize(); _q.setFromUnitVectors(_v3, _v1); rotWorld(b, _q);
}

// (v176) two-bone IK that sets each bone's whole turn (its axis to the child AND its hinge), so the bones never roll round (the old shortest-arc turns
//  piled the clips' twist up and flipped knees and elbows 90-180° in a frame). The hinge plane comes from the pole; w blends from the clip's turn
const _ikq = [0, 1, 2, 3, 4].map(() => null), _ikm = [null, null];
function boneTo(bone, L, D, H, w) {   // (the world turn taking the bone's own axis L.d to D and its hinge L.h to H, blended from its current turn by w)
  const h = _v5.copy(H).addScaledVector(D, -H.dot(D)).normalize(); _ikm[0].makeBasis(D, h, _tmp.crossVectors(D, h)); _ikq[0].setFromRotationMatrix(_ikm[0]);
  _ikm[1].makeBasis(L.d, L.h, _tmp.crossVectors(L.d, L.h)); _ikq[1].setFromRotationMatrix(_ikm[1]); _ikq[0].multiply(_ikq[1].invert());
  bone.getWorldQuaternion(_ikq[2]); if (w < 1) _ikq[0].copy(_ikq[2].slerp(_ikq[0], w));
  bone.parent.getWorldQuaternion(_ikq[3]); bone.quaternion.copy(_ikq[3].invert().multiply(_ikq[0])); bone.updateMatrixWorld(true);
}
const TCAP = +(Q.get('tcap') ?? 17);   // (rad/s: ~32° in a 30 fps frame)
function capTurn(K, k, bone, dt) { const q = bone.quaternion, o = K[k]; if (!o) { K[k] = q.clone(); return; } if (dt > 0) { const an = o.angleTo(q), mx = TCAP * Math.min(dt, 0.1); if (an > mx) { q.copy(o.slerp(q, mx / an)); bone.updateMatrixWorld(true); } } o.copy(q); }
// (the cartoon stretch: the two bones grow with the reach, from almost straight up to AST times; the model file stays as it is)
function stretch(K, T, w) { if (!K.pb) { K.pb = K.b.position.clone(); K.pc = K.c.position.clone(); K.L = K.b.getWorldPosition(new THREE.Vector3()).distanceTo(K.a.getWorldPosition(new THREE.Vector3())) + K.c.getWorldPosition(new THREE.Vector3()).distanceTo(K.b.getWorldPosition(new THREE.Vector3())); }
  const d = K.a.getWorldPosition(_v1).distanceTo(T) / (K.L * K.a.scale.x), mx = K.arm ? K.amax || AST : LST, f = w < 0.002 ? 1 : 1 + (cl(Math.max(1, d / 0.985), 1, mx) - 1) * w; if (Math.abs(f - (K.f || 1)) < 1e-4) return; K.f = f; K.b.position.copy(K.pb).multiplyScalar(f); K.c.position.copy(K.pc).multiplyScalar(f); K.a.updateMatrixWorld(true); }
// (the ankle stays near its rest against the shin: turned about it at most ANKT, bent at most ANKB; the rest of the turn comes from the knee. &leg=0: as before)
const LEGK = Q.get('leg') !== '0', ANKT = 0.5, ANKB = 0.75;
function ankleCap(K) { const c = K.c, r = _ikq[0].copy(c.quaternion).multiply(_ikq[1].copy(K.cRest).invert()), a = K.lb.d; if (r.w < 0) r.set(-r.x, -r.y, -r.z, -r.w); const tw = 2 * Math.atan2(r.x * a.x + r.y * a.y + r.z * a.z, r.w), t1 = cl(Math.atan2(Math.sin(tw), Math.cos(tw)), -ANKT, ANKT);
  _ikq[2].setFromAxisAngle(a, tw); r.multiply(_ikq[2].invert()); if (r.w < 0) r.set(-r.x, -r.y, -r.z, -r.w); const sw = 2 * Math.acos(Math.min(1, r.w)); if (sw > ANKB) r.slerp(_ikq[1].identity(), 1 - ANKB / sw);
  c.quaternion.copy(r.multiply(_ikq[2].setFromAxisAngle(a, t1)).multiply(K.cRest)); c.updateMatrixWorld(true); }
function ikB(K, T, P, w, dt) {
  if (!_ikq[0]) { for (let i = 0; i < 5; i++) _ikq[i] = new THREE.Quaternion(); _ikm[0] = new THREE.Matrix4(); _ikm[1] = new THREE.Matrix4(); }
  if (RCH && !K.ns) stretch(K, T, w); if (w < 0.002) { if (NAT) { (K.qa || (K.qa = K.a.quaternion.clone())).copy(K.a.quaternion); (K.qb || (K.qb = K.b.quaternion.clone())).copy(K.b.quaternion); } return; } const { a, b, c } = K;
  c.quaternion.copy(K.cRest);   // (the wrist/ankle straight on the bone; the hand/foot aim after this turns it from there: no clip twist left in it)
  a.getWorldPosition(_v1); b.getWorldPosition(_v2); c.getWorldPosition(_v3); const l1 = _v1.distanceTo(_v2), l2 = _v2.distanceTo(_v3);
  const D = _v4.copy(T).sub(_v1); let d = D.length(); D.multiplyScalar(1 / Math.max(1e-6, d)); d = cl(d, Math.abs(l1 - l2) + 0.01, (l1 + l2) * 0.999);
  const ca = cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1), sa = Math.sqrt(1 - ca * ca);
  const pn = _v2.copy(P).sub(_v1); pn.addScaledVector(D, -pn.dot(D)); if (pn.lengthSq() < 1e-8) pn.set(0, -1, 0); pn.normalize();
  // (the bend side turns round the limb at most 6 rad/s: when the pole lines up with the reach (a matched hand crossing up and in) it no longer flips in a frame)
  if (K.pn && dt > 0) { const pp = K.pn.addScaledVector(D, -K.pn.dot(D)); if (pp.lengthSq() > 1e-6) { pp.normalize(); const th = Math.atan2(D.dot(_tmp.crossVectors(pp, pn)), pp.dot(pn)), mx = 6 * dt;
    if (Math.abs(th) > mx) pn.copy(pp.applyAxisAngle(D, Math.sign(th) * mx)); } }
  (K.pn || (K.pn = new THREE.Vector3())).copy(pn);
  const H = _v3.crossVectors(pn, D).normalize(), Hk = H;
  const elb = new THREE.Vector3().copy(_v1).addScaledVector(D, l1 * ca).addScaledVector(pn, l1 * sa), end = new THREE.Vector3().copy(_v1).addScaledVector(D, d);
  const D1 = new THREE.Vector3().subVectors(elb, _v1).normalize(), D2 = end.sub(elb).normalize(), Hc = Hk.clone();
  boneTo(a, K.la, D1, Hc, w); if (NAT) capTurn(K, 'qa', a, dt); boneTo(b, K.lb, D2, Hc, w); if (NAT) capTurn(K, 'qb', b, dt); K.Hc.copy(Hc);
}

// ---------- the pose: a stance (hands on row hr, feet on hr-3) blended through the current move ----------
// limbs: 0 left hand, 1 right hand, 2 left foot, 3 right foot. Each has a target and a weight.
const SIDE = [1, -1, 1, -1];
function stance(C, hr) { const T = C.tgt; wristOn(C, hr, 1, T[0].p); wristOn(C, hr, -1, T[1].p); ankleOn(C, hr - FR, 1, T[2].p); ankleOn(C, hr - FR, -1, T[3].p); for (const t of T) t.w = 1; }
const _st = [0, 1, 2, 3].map(() => null), _dst = [0, 1, 2, 3].map(() => null); const FLY = [0, 0, 0, 0], FK = [-1, -1, -1, -1], FA = [0, 1, 2, 3].map(() => null), FB = [0, 1, 2, 3].map(() => null); let PL = null, HD = null, TD = null, FL = null, AX = null, AXI = null;
const NRISE = (p) => 0.35 * sstep(0.05, 0.9, p) + 0.65 * cl((p - 0.06) / 0.84, 0, 1);   // (the body's way up through a move: as fast as the standing leg can push)
// where a foot stands part-way up the move: on the rock there (kept for the move, so it stays put)
function natMid(C, r, side, a, b, k, out) { const M = C.nm || (C.nm = {}), key = (side > 0 ? 'l' : 'r') + (k > 0.8 ? 2 : 1), id = r * 100 + k; let m = M[key]; if (!m || m.id !== id) { m = M[key] = { id, d: 0 }; if (IZ.z && !C.gearOn) { const y = a.y + (b.y - a.y) * k + 0.45 * C.footLen, x = a.x + (b.x - a.x) * k; let hi = -9; for (const dx of [-0.05, 0, 0.05]) for (const dy of [-0.05, 0, 0.05]) hi = Math.max(hi, iz(x + dx, y + dy)); prof(y, _pf); m.d = _pf.z + _pf.nz * (Math.max(hi, -0.25) + C.sole + FSOLE + C.fd[side > 0 ? 0 : 1]) - (a.z + (b.z - a.z) * k); } }
  out.copy(a).lerp(b, k); out.z += m.d; return out; }
function limbArc(out, a, b, k, lift) { out.copy(a).lerp(b, k); prof(out.y, _pf); const s = Math.sin(Math.PI * k) * lift; out.y += _pf.ny * s; out.z += _pf.nz * s; return out; }
// (natural climbing: the holds and the timing stay as they were; the body no longer rides up like a lift. A springy layer on the hips: he hangs on straight
//  arms, shifts his weight onto the pushing foot, presses the hips to the wall to reach (the hand across from that foot), sinks back into the hang; a deep
//  crouch and a swing for a leap; waiting, he breathes, shifts about and shakes out an arm. In units of his arm; &nat=0: as before)
const NATK = +(Q.get('natk') ?? 1), NBK = ['x', 'y', 'o', 'rz', 'ry', 'rx'], _nt = {};
const bump = (a, m, b, p) => (p < m ? sstep(a, m, p) : 1 - sstep(m, b, p));
function natBody(C, dt) {
  const N = C.nb || (C.nb = { x: 0, y: 0, o: 0, rz: 0, ry: 0, rx: 0, v: { x: 0, y: 0, o: 0, rz: 0, ry: 0, rx: 0 }, si: -1, sk: 0, hs: 0 }), t = _nt, p = C.p, st = C.st, s = C.natS || 1; for (const k of NBK) t[k] = 0; let om = 13, ze = 1;
  if (st === 'move') { om = Math.max(13, 9.5 / C.dur);
    const load = bump(-0.2, 0.08, 0.26, p), push = bump(0.3, 0.6, 0.86, p), sag = sstep(0.8, 1, p);   // (load: down and back over the foot he leaves standing; push: hips in, the reaching side up; sag: into the hang)
    t.x = -0.16 * s * load - 0.2 * s * push + 0.16 * s * bump(0.14, 0.3, 0.46, p); t.y = -0.08 * load + 0.08 * push - 0.08 * sag; t.o = 0.1 * load - 0.22 * push + 0.08 * sag; t.rz = -s * (0.05 * load - 0.2 * push); t.ry = s * (0.1 * load - 0.32 * push); t.rx = 0.1 * load - 0.06 * push;
  } else if (st === 'dyno') { const d = C.dynS || 0, cr = bump(-0.05, 0.2, 0.34, p), fl = bump(0.22, 0.45, 0.66, p), ca = sstep(0.6, 0.78, p); om = 16; ze = p > 0.6 ? 0.42 : 0.9;   // (d: the side he leaps to)
    t.y = -0.4 * cr + 0.12 * fl - 0.2 * ca; t.o = 0.42 * cr - 0.22 * fl + 0.16 * ca; t.x = -0.42 * d * cr + 0.3 * d * bump(0.58, 0.74, 0.92, p); t.rz = 0.2 * d * cr - 0.32 * d * bump(0.6, 0.76, 0.95, p); t.rx = 0.2 * cr - 0.12 * fl;
  } else if (st === 'idle' || st === 'shake') { const w = C.restT, on = sstep(0.3, 1.4, w), a = w * 1.35 + C.lane * 1.7; ze = w < 0.6 && C.lastSt === 'dyno' ? 0.4 : 1; om = ze < 1 ? 14 : 9;
    t.y = -0.1 + 0.018 * Math.sin(w * 2.9); t.o = (NATL && isLedge(C.hr) ? 0.36 : 0.1) + 0.03 * on * Math.sin(a * 0.7); t.x = 0.2 * on * Math.sin(a); t.rz = 0.1 * on * Math.sin(a); t.ry = 0.14 * on * Math.sin(a + 0.6);
  } else if (st === 'mantle') { t.o = 0.42 * bump(-0.3, 0.1, 0.8, p); t.rx = 0.12 * bump(0.35, 0.58, 0.9, p); t.x = 0.2 * bump(0.4, 0.62, 0.9, p) - 0.16 * bump(0.05, 0.3, 0.5, p); t.rz = -0.12 * bump(0.05, 0.3, 0.5, p) + 0.12 * bump(0.4, 0.62, 0.9, p); }
  else om = 10;
  if (st !== 'idle') C.lastSt = st;
  for (let left = Math.min(dt, 0.1); left > 1e-5; left -= 0.012) { const h = Math.min(left, 0.012); for (const k of NBK) { N.v[k] += (om * om * (t[k] - N[k]) - 2 * ze * om * N.v[k]) * h; N[k] += N.v[k] * h; } }
  // (waiting: now and then one hand comes off, hangs and shakes out, and goes back; never with the ice tools or in a gust; any move ends it at once)
  { const w = C.restT, cyc = 7.2, c = w % cyc, on = st === 'idle' && !C.gearOn && !(S.q && S.q.r) && c > 1.9 && c < 3.5; if (on && N.sk < 0.02) N.si = (Math.floor(w / cyc) + C.lane) & 1; const g = on ? 1 : 0; N.sk += (g - N.sk) * (1 - Math.exp(-dt * (g ? 4.5 : st === 'idle' ? 5 : 14))); N.hs += dt; if (N.sk < 0.002) N.sk = 0; }
  return N;
}
// ---------- (RCH) hands apart, long arms, a pushing leg: the keys of one move, by the reaching side s (x, turns and leans times s; metres and radians) ----------
const RK_T = [0, 0.2, 0.42, 0.65, 0.8, 1], RKEY = {
  y: [0, -0.13, 0.32, 0.84, 0.67, 0.73],          // (up the wall: a dip, the pull, a little too high, sinks into the long arm)
  x: [-0.05, -0.12, -0.13, -0.02, 0.09, 0.05],   // (the hips swing to the holding hand)
  o: [0, 0.1, 0.04, -0.07, 0.05, 0],            // (off the wall in the dip, pressed in at the grab)
  rz: [-0.13, -0.3, 0, 0.36, 0.1, 0.13],     // (the chest tilts: the reaching shoulder up)
  ry: [0.1, 0.2, -0.1, -0.35, -0.18, -0.1],        // (and in)
  rx: [0, 0.2, 0.02, -0.12, 0.08, 0],
  hl: [-0.1, -0.12, 0.04, 0.14, 0.12, 0.1],        // (the head leans away from the reaching arm)
  hy: [0.28, 0.25, 0.5, 0.45, 0.05, -0.28] };      // (and turns to the next hold, also when the chest turns the other way)
const RNK = Object.keys(RKEY), IRY = [0, 0.01, 0.38, 0.78, 0.69, 0.73];   // (on the ice he goes up as he winds up: his feet kick in under him on the way)
const _rk = [0, 0, 0, 0, 0, 0];
function rsoft(K, f, y) { for (let i = 0; i < 6; i++) _rk[i] = K[i]; if (y) _rk[3] = lerp(0.77, K[3], f); _rk[4] = lerp((_rk[3] + K[5]) / 2, K[4], 0.25 + 0.75 * f); return _rk; }   // (a quick move settles in 0.1 s: a smaller overshoot, or he jolts)
function rkey(K, q) { let i = 0; while (i < 4 && q > RK_T[i + 1]) i++; const t0 = RK_T[i], t1 = RK_T[i + 1], h = t1 - t0, u = cl((q - t0) / h, 0, 1), a = K[i], b = K[i + 1],
    ta = i ? (b - K[i - 1]) / (t1 - RK_T[i - 1]) : 0, tb = i < 4 ? (K[i + 2] - a) / (RK_T[i + 2] - t0) : 0, u2 = u * u, u3 = u2 * u;
  return a * (2 * u3 - 3 * u2 + 1) + ta * h * (u3 - 2 * u2 + u) + b * (3 * u2 - 2 * u3) + tb * h * (u3 - u2); }
const RGRAB = 0.65;
// (a quick answer's move is shorter: the settle gives way, not the reach)
function rphase(C, p) { const g = cl(RGRAB * 0.85 / Math.max(0.3, C.dur), RGRAB, 0.8); return p < g ? p * RGRAB / g : RGRAB + (p - g) * (1 - RGRAB) / (1 - g); }
const AST = +(Q.get('ast') ?? 1.6), RST = +(Q.get('rst') ?? 1.25), LST = 1.2;   // (how far an arm and a leg may stretch)
function rchFit(C, sh, hp, tor) {   // (his own numbers: the hands clear of his head with the ears, how far under his hand the shoulders hang)
  let hw = 0; const v = new THREE.Vector3(), under = (b) => { while (b) { if (b === C.B.head) return true; b = b.parent; } return false; };
  C.sc.traverse((o) => { if (!o.isSkinnedMesh) return; const ok = o.skeleton.bones.map(under), si = o.geometry.attributes.skinIndex, sw = o.geometry.attributes.skinWeight;
    for (let i = 0; i < si.count; i += 3) { let h = 0; for (let k = 0; k < 4; k++) if (ok[si.getComponent(i, k)]) h += sw.getComponent(i, k); if (h < 0.5) continue; o.getVertexPosition(i, v).applyMatrix4(o.matrixWorld); hw = Math.max(hw, Math.abs(v.x - hp.x)); } });
  const shw = Math.abs(C.B.armL.getWorldPosition(v).x - hp.x); C.headW = hw; C.shw = shw; C.tor = tor; C.colW = C.mv ? C.mv.col : cl(Math.max(hw + 0.09, shw + Math.max(0.24, 0.85 * C.armLen)), shw + 0.1, 0.6);   /* (broad shoulders: the holds further out, or the low arm hides in front of his chest) */ C.jugX = C.jx;
  const dx = C.colW - shw - 0.1, L = C.armLen * RST; C.hdy = Math.min(0.42, Math.sqrt(Math.max(0.04, L * L - dx * dx - 0.0225)));
  C.hipUp = FR * ROW - 0.05 - C.hdy - tor; C.fdrop = 0.05 + C.hdy + tor + 0.85 * C.legLen; }
// a foot smeared on the rock at x (from his route), height y (the ankle)
function smear(C, x, y, side, out) { const h = y + (C.gearOn ? 0 : -0.45 * C.footLen), u = C.u + x, r = h / ROW, lb = Math.max(0, Math.floor(r / SEC_R + 1e-6) * SEC_R);
  if (lb * ROW > h - 0.02 && y < lb * ROW + 0.3) { /* (just over a ledge: on its top) */ const z = standZ(lb); prof(lb * ROW, _pf); return out.set(u, _pf.y + 0.1 + ledgeDY(lb, u, z), z); }
  let hi = -9; if (IZ.z && (!C.gearOn || ICEK)) { for (const dx of [-0.05, 0, 0.05]) for (const dy of [-0.06, 0, 0.06]) hi = Math.max(hi, iz(u + dx, h + dy)); hi = cl(hi, -0.25, 0.3); } else hi = 0;
  prof(h, _pf); const fo = C.gearOn ? 0.15 + (ICEK ? hi + (C.fi ? C.fi[side > 0 ? 0 : 1] : 0) : 0) : hi + C.sole + FSOLE + C.fd[side > 0 ? 0 : 1]; return out.set(u, _pf.y + (C.gearOn ? 0 : 0.45 * C.footLen * _pf.ty) + _pf.ny * fo, _pf.z + _pf.nz * fo + (C.gearOn ? 0 : 0.45 * C.footLen * _pf.tz)); }
// the feet at rest on row r: one knee high out to the side (across from the high hand), the other leg nearly straight
const hipU = (C) => C.hipUp - (C.icd || 0);   // (on the axes he hangs lower: the hand is on the shaft, under the pick)
function rchFeet(C, r, out) { const s = leadOf(r), hy = (r - FR) * ROW + hipU(C), lat = latAt(C, r); smear(C, lat - s * (C.hipW * 0.5 + 0.21), hy - 0.4 * C.legLen, -s, out[s > 0 ? 3 : 2]); smear(C, lat + s * (C.hipW * 0.5 + 0.03), hy - 0.99 * C.legLen, s, out[s > 0 ? 2 : 3]); }
const _ra = [0, 1, 2, 3].map(() => null), _rn = {}, LOOSE = [0, 0], AXB = [0, 0];
// the kicks of a move on the ice: one foot always stays in till the other has bitten higher up (short legs kick more often). [{f, a, b, y0, y}]: foot f swings from a to b (of the move) to y m over the hips' start
const IDRAG = Q.get('idrag') !== '0', ISK = +(Q.get('isk') ?? 1);
function iceKicks(C, fp, soft) { const L = C.legLen, id = fp + '|' + soft.toFixed(2); C.ik = C.ik || {}; if (C.ik[id]) return C.ik[id]; const K = rsoft(IRY, soft, true).slice(), Y = (q) => rkey(K, q), out = [], fo = 5 - fp, y = { [fp]: -0.4 * L, [fo]: -0.99 * L }, fin = { [fp]: 0.73 - 0.99 * L, [fo]: 0.73 - 0.4 * L };
  let s = fp, q = 0.04; for (let n = 0; n < 8; n++) { let ql = q; while (ql < 1 && Y(ql) - y[s] < 1.14 * L) ql += 0.01; if (ql >= 1) break; const g = 5 - s, b = Math.max(q + 0.09, ql - 0.01), a = Math.max(q, b - 0.14), h = Math.min(fin[g], Y(b) - 0.24 * L); out.push({ f: g, a, b, y0: y[g], y: h }); y[g] = h; s = g; q = b; }
  for (const g of [5 - s, s]) if (Math.abs(y[g] - fin[g]) > 0.01) { const a = Math.max(q + 0.01, 0.68), b = Math.min(0.99, a + 0.14); out.push({ f: g, a, b, y0: y[g], y: fin[g] }); y[g] = fin[g]; q = b; }
  return C.ik[id] = out; }
// the limbs' targets and the body's keys for the wall states that climb this way; returns the body's row
function rchPose(C, T, dt) {
  LOOSE[0] = LOOSE[1] = AXB[0] = AXB[1] = 0; const p = C.p, N = _rn, st = C.st, r = C.hr, fast = st + r; for (const k of RNK) N[k] = 0; if (!_ra[0]) for (let i = 0; i < 4; i++) _ra[i] = new THREE.Vector3();
  const L = C.rl || (C.rl = { key: '', t: 0, snap: [0, 1, 2, 3].map(() => new THREE.Vector3()), has: false });
  const fresh = L.key !== fast; if (fresh) { L.key = fast; for (let i = 0; i < 4; i++) L.snap[i].copy(C.lastT ? C.lastT[i] : T[i].p); L.snapOk = !!C.lastT; }
  wristOn(C, r, 1, T[0].p); wristOn(C, r, -1, T[1].p); for (const t of T) t.w = 1; const D = [T[0].p, T[1].p, _dst[2], _dst[3]]; rchFeet(C, r, D); const ice = C.gearOn && axeRow(C, r);
  if (st === 'move') { const q = rphase(C, p), s = leadOf(r), hi = s > 0 ? 0 : 1, lo = 1 - hi, fp = s > 0 ? 2 : 3, fo = 5 - fp, A = _ra;
    wristOn(C, r - SP, 1, A[0]); wristOn(C, r - SP, -1, A[1]); rchFeet(C, r - SP, A); C.natS = s;
    const soft = cl((C.dur - 0.5) / 0.3, 0, 1); for (const k of RNK) N[k] = rkey(rsoft(RKEY[k], soft, k === 'y'), q) * (k === 'y' || k === 'o' || k === 'rx' ? 1 : s); if (ice && ICEK) N.y = rkey(rsoft(IRY, soft, true), q); const rise = N.y / 0.73; N.y = 0;
    // the hands: the low one lets go, swings out wide past the head to its next hold; the other holds on (to a ledge or off an answer hold it follows)
    const swing = (i, a, b) => { const kk = sstep(a, b, q), from = L.snapOk ? L.snap[i] : A[i]; if (kk <= 0) { T[i].p.copy(from); return; } if (kk >= 1) return; _dst[i].copy(T[i].p); FLY[i] = Math.sin(Math.PI * kk); FK[i] = kk; FA[i].copy(from); FB[i].copy(_dst[i]); limbArc(T[i].p, from, _dst[i], kk, 0.2); };
    if (ice) { const sg = SIDE[hi], bk = sstep(0.1, 0.4, q), hit = cl((q - 0.46) / (0.62 - 0.46), 0, 1) ** 2.2, from = L.snapOk ? L.snap[hi] : A[hi]; _dst[hi].copy(T[hi].p); const sh = C.B[hi ? 'armR' : 'armL'].getWorldPosition(_v2); prof(sh.y, _pf);
      _v3.set(sh.x + sg * (ICEK ? 0.44 : 0.3), sh.y + (ICEK ? 0.2 : 0.24), sh.z + _pf.nz * 0.3); T[hi].p.copy(from).lerp(_v3, bk); T[hi].p.x += sg * 0.14 * Math.sin(Math.PI * bk); T[hi].p.lerp(_dst[hi], hit); FLY[hi] = 1 - (ICEK ? sstep(0.34, 0.68, q) : hit);   /* (the body comes over to the new axe while the swing is on its way: no jolt at the hit) */ AXB[hi] = bk * (1 - hit); const sk = q > 0.62 ? ISK * Math.exp(-(q - 0.62) * 22) * Math.sin((q - 0.62) * 95) : 0; N.x += 0.045 * sk; N.o += 0.03 * Math.abs(sk); N.rz += 0.08 * sk; }
    else { swing(hi, 0.14, RGRAB); if (q <= 0.3 && L.snapOk && L.snap[hi].distanceToSquared(A[hi]) > 9e-4) FLY[hi] = 1; }   // (it was off its hold already: it pulls on nothing)
    if (A[lo].distanceToSquared(T[lo].p) > 1e-4) swing(lo, 0.7, 0.98);
    else if (!ice && q > 0.8 && !C.jugs.has(r - SP)) { const g = sstep(0.8, 1, q); T[lo].p.x -= SIDE[lo] * 0.07 * g; T[lo].p.y += 0.07 * g; prof(T[lo].p.y, _pf); T[lo].p.z += _pf.nz * 0.1 * g; FLY[lo] = g; }   // (the low hand is done: it comes off as he sinks into the other arm)
    // the feet: the high one pushes till its leg is straight, then its toe drags up; the other swings up to a high knee as he grabs
    const kp = sstep(ice ? 0.78 : 0.4, ice ? 0.94 : 0.9, q), ko = sstep(ice ? 0.64 : 0.5, ice ? 0.8 : 0.74, q); limbArc(T[fp].p, A[fp], D[fp], kp, ice ? 0.12 : 0.02); FLY[fp] = Math.sin(Math.PI * kp);
    if (!ice) { const hy = (r - SP - FR + SP * rise) * ROW + hipU(C), k1 = sstep(0.74, 1, q), y = lerp(Math.max(A[fp].y, hy - 1.12 * C.legLen), D[fp].y, k1), k = cl((y - A[fp].y) / Math.max(0.05, D[fp].y - A[fp].y), 0, 1); if (k <= 0) T[fp].p.copy(A[fp]); else if (k1 >= 1) T[fp].p.copy(D[fp]); else { smear(C, lerp(A[fp].x, D[fp].x, sstep(0, 1, k)) - C.u, y, s, _v3); T[fp].p.copy(_v3); T[fp].p.z = lerp(lerp(A[fp].z, _v3.z, cl(k * 6, 0, 1)), D[fp].z, k1); } FLY[fp] = 0.6 * bump(0.02, 0.4, 0.98, k); }
    A[fo].y = Math.max(A[fo].y, (r - SP - FR + SP * rise) * ROW + hipU(C) - 1.12 * C.legLen); limbArc(T[fo].p, A[fo], D[fo], ko, 0.09);   // (it hangs long under him till then)
    FLY[fo] = Math.sin(Math.PI * ko);
    if (ice && ICEK) { const hy = (r - SP - FR) * ROW + hipU(C), hb = hy + SP * ROW * rise; for (const f of [fp, fo]) { let c = null, y0 = f === fp ? -0.4 * C.legLen : -0.99 * C.legLen, k = 0; const all = iceKicks(C, fp, soft); for (const e of all) if (e.f === f) { if (q >= e.b) y0 = e.y; else if (q > e.a) { c = e; k = (q - e.a) / (e.b - e.a); } }
        const ya = f === fp ? -0.4 * C.legLen : -0.99 * C.legLen, yb = f === fp ? 0.73 - 0.99 * C.legLen : 0.73 - 0.4 * C.legLen, X = (y) => lerp(A[f].x, D[f].x, cl((y - ya) / (yb - ya), 0, 1)) - C.u, sd = SIDE[f];
        const y1 = Math.max(hy + y0, hb - 1.17 * C.legLen); smear(C, X(y0), y1, sd, T[f].p); FLY[f] = 0; const dr = IDRAG ? sstep(0, 0.07, y1 - hy - y0) : 0; if (dr > 0) { prof(T[f].p.y, _pf); T[f].p.addScaledVector(_v3.set(0, _pf.ny, _pf.nz), 0.11 * dr); FLY[f] = dr; }
        if (c) { smear(C, X(c.y), hy + c.y, sd, _v3); const e = k * k * (3 - 2 * k); _v2.copy(T[f].p); T[f].p.lerp(_v3, e); prof(T[f].p.y, _pf); T[f].p.addScaledVector(_v3.set(0, _pf.ny, _pf.nz), 0.17 * Math.sin(Math.PI * Math.min(1, k * 1.02)) ** 0.8 * (k < 0.98 ? 1 : 0)); FLY[f] = Math.max(Math.sin(Math.PI * k), dr * (1 - k)); }
        const n = all.filter((e) => e.f === f && q >= e.b).length; if (C.ikn === undefined || L.kf !== fast) { L.kf = fast; C.ikn = [0, 0]; } if (n > C.ikn[f - 2]) { C.ikn[f - 2] = n; if (C === S.me) S.chips.push({ C, i: f }); } } }
    if (C.liPrev < 1 && q >= RGRAB - 0.02) { C.liPrev = 1; if (ice) S.chips.push({ C, i: hi }); else if (C === S.me) snd.grip(); }
    C.rlat = lerp(latAt(C, r - SP), latAt(C, r), sstep(0.2, 0.8, q)); return { row: r - SP - FR + SP * rise, N };
  }
  if (st === 'dyno') { const A = _ra, d = cl((latAt(C, r) - latAt(C, r - SP)) / 0.6, -1, 1); C.dynS = d; wristOn(C, r - SP, 1, A[0]); wristOn(C, r - SP, -1, A[1]); rchFeet(C, r - SP, A);
    const s = leadOf(r), s0 = -s, fly = sstep(0.27, 0.6, p), cr = bump(-0.05, 0.2, 0.36, p), ca = sstep(0.6, 0.74, p) * (1 - sstep(0.8, 1, p)), air = bump(0.25, 0.46, 0.72, p), rest = 1 - sstep(0, 0.2, p), end = sstep(0.75, 1, p);
    for (let i = 0; i < 2; i++) { const from = L.snapOk ? L.snap[i] : A[i]; _dst[i].copy(T[i].p); limbArc(T[i].p, from, _dst[i], fly, 0.2); FLY[i] = Math.sin(Math.PI * fly); if (fly > 0 && fly < 1) { FK[i] = fly; FA[i].copy(from); FB[i].copy(_dst[i]); } }
    const rise = -0.24 * cr + sstep(0.22, 0.6, p) + 0.12 * bump(0.45, 0.58, 0.72, p) - 0.1 * ca, row = r - SP - FR + SP * rise, hy = row * ROW + hipU(C), lat = lerp(latAt(C, r - SP), latAt(C, r), sstep(0.25, 0.62, p));
    for (let i = 2; i < 4; i++) { const sd = SIDE[i], go = sstep(0.27, 0.42, p), back = sstep(0.7, 0.92, p); prof(hy - C.legLen, _pf); FL.set(C.u + lat + sd * (C.hipW * 0.5 + 0.06) - d * 0.22 * air, _pf.y - 0.02, _pf.z + _pf.nz * 0.24); T[i].p.copy(A[i]).lerp(FL, go).lerp(D[i], back); FLY[i] = Math.max(go * (1 - back), 0); }
    N.x = -0.12 * d * cr + 0.08 * d * bump(0.58, 0.72, 0.92, p) + 0.05 * (s0 * rest + s * end); N.o = 0.12 * cr - 0.03 * air + 0.04 * ca; N.rz = 0.2 * d * cr - 0.3 * d * air + 0.18 * d * ca + 0.13 * (s0 * rest + s * end); N.rx = 0.2 * cr - 0.1 * air; N.ry = -0.1 * (s0 * rest + s * end); N.hl = -0.1 * d * air + 0.1 * (s0 * rest + s * end);
    C.rlat = lat; return { row, N };
  }
  // waiting (or shaking out after a crumbled hold): he hangs from the long high arm, the other one loose
  { const sw = swapOf(C), odd = sw && (sw.t > 0.34 ? sw.odd : !sw.odd), s = odd ? -leadOf(r) : leadOf(r), lo = s > 0 ? 1 : 0, w = C.restT, on = sstep(0.25, 0.9, sw && (sw.t > 0.34 ? 1 : 0) && (sw.odd || w > SWT0 + SWT) ? sw.t - 0.1 : w), a = w * 1.5 + C.lane * 1.7, sh = C.B[lo ? 'armR' : 'armL'];
    // (his legs hang easy: one knee up a little, and every few seconds the other one)
    { const c = w % 6.4, k = st === 'shake' ? 0 : sstep(2.6, 3.2, c) * (1 - sstep(5.8, 6.4, c)), hy = (r - FR) * ROW + hipU(C), lat = latAt(C, r), sg = -s, h = C.hipW * 0.5, up = lerp(0.4, 0.62, on) * C.legLen;
      if (!ice && w > 0.25) for (const sd of [1, -1]) { const hi = sd === sg ? 1 - k : k, i = sd > 0 ? 2 : 3; smear(C, lat + sd * (h + lerp(0.03, 0.19, hi)), hy - lerp(0.99 * C.legLen, up, hi), sd, _v3); T[i].p.copy(D[i]).lerp(_v3, sstep(0.25, 0.8, w)); const m = Math.sin(Math.PI * hi); if (hi > 0 && hi < 1) { T[i].p.z += _pf.nz * 0.06 * m; FLY[i] = m; } } else { T[2].p.copy(D[2]); T[3].p.copy(D[3]); } }
    N.x = 0.05 * s + 0.055 * on * Math.sin(a); N.rz = s * 0.13 + 0.1 * on * Math.sin(a); N.ry = -0.1 * s + 0.06 * on * Math.sin(a + 0.6); N.hl = 0.1 * s - 0.05 * on * Math.sin(a); N.y = 0.008 * Math.sin(w * 2.7) - 0.03 * on; N.o = 0.03 * on; N.hy = -0.28 * s + 0.22 * on * Math.sin(w * 0.7 + C.lane);
    const loose = !ice && !(isLedge(r) && r > 0) ? (st === 'shake' ? 1 : on) : 0;
    const off = !ice && !(isLedge(r) && r > 0) && L.snapOk && L.snap[lo].distanceToSquared(T[lo].p) > 9e-4 && L.snap[lo].distanceToSquared(T[lo].p) < 0.5; if (off) { T[lo].p.copy(L.snap[lo]); FLY[lo] = 1; }
    if (loose > 0) { const c = w % 5, shk = st === 'shake' ? 1 : bump(1.6, 2, 3.2, c), f = Math.sin(w * 34 + p * 30) * 0.045 * shk; if (st === 'shake') C.shakeI = lo; sh.getWorldPosition(_v2); prof(_v2.y, _pf);
      FA[lo].set(_v2.x + SIDE[lo] * (0.17 + (C.shw > 0.18 ? 0.13 : 0) + 0.1 * shk) + f + 0.03 * Math.sin(a), _v2.y - (0.93 - 0.25 * shk) * C.armLen + Math.abs(f), _v2.z + (C.shw > 0.18 ? 0.14 : 0.05) * _pf.nz); T[lo].p.lerp(FA[lo], loose); T[lo].p.x += SIDE[lo] * 0.12 * Math.sin(Math.PI * loose); FLY[lo] = off ? 1 : loose; LOOSE[lo] = loose; }
    if (sw) { C.rsOn = true; const hi = 1 - lo; wristOn(C, r, SIDE[hi], T[hi].p); FLY[hi] = 0; if (sw.t < 0.34) { wristOn(C, r, SIDE[lo], _v3); const k = sstep(0, 0.32, sw.t); T[lo].p.lerp(_v3, k); T[lo].p.z += _pf.nz * 0.1 * Math.sin(Math.PI * k); LOOSE[lo] *= 1 - k; FLY[lo] = 1 - k; } C.rsOn = false; }
    C.rlat = latAt(C, r); return { row: r - FR, N }; }
}
// (a change of state never jumps: what is left of the old pose fades out over a fifth of a second)
function rchEase(C, T, N, dt, on) { const E0 = C.re || (C.re = { key: '', t: 1, n: Object.fromEntries(RNK.map((k) => [k, 0])), l: Object.fromEntries(RNK.map((k) => [k, 0])), d: [0, 1, 2, 3].map(() => new THREE.Vector3()) }), sq = swapOf(C), key = C.st + C.hr + (sq ? (sq.t > 0.34 ? sq.odd : !sq.odd) : ''); if (!C.lastT) { C.lastT = [0, 1, 2, 3].map((i) => T[i].p.clone()); for (const k of RNK) { E0.n[k] = 0; E0.l[k] = N[k]; } E0.key = key; }
  if (key !== E0.key) { E0.key = key; E0.t = 0; for (const k of RNK) E0.n[k] = E0.l[k] - N[k]; for (let i = 0; i < 4; i++) { E0.d[i].subVectors(C.lastT[i], T[i].p); if (E0.d[i].lengthSq() > 1) E0.d[i].set(0, 0, 0); } }
  E0.t += dt; const g = 1 - sstep(0, 0.22, E0.t); for (const k of RNK) { N[k] += E0.n[k] * g; E0.l[k] = N[k]; } if (g > 0) for (let i = 0; i < 4; i++) T[i].p.addScaledVector(E0.d[i], g); for (let i = 0; i < 4; i++) C.lastT[i].copy(T[i].p); void on; }
// ---------- (Blender A's clips, climb3/a) one move = climb_move_L or _R (the hand that reaches), waiting = climb_hang_L or _R (the hand he hangs from). The joints
//  come from the clip; its extras say where the hips are (up, side, out: metres from the hang), how long each arm is and when a hand or shoe holds. Here only:
//  where he is on the wall, the time curve, and a small pull on a hand or shoe while it holds, so it meets the real hold and the real rock. &mvc=0: the code's own poses
const CREW_ARM = +(Q.get('crewarm') ?? 1.05), LEDC = Q.get('ledc') !== '0', MVC = Q.get('mvc') !== '0', MVG = 0.6333, MVA = 1.7;   // (the part of a move when the hand is on; how far an arm may stretch)
// (whose hand-made clips are in: name, half the way between his holds, and which clips are approved; the rest stays with the code poses)
const MVF = [['foxino', 0.42, /./], ['bear', 0.55, /./], ['rob', 0.6, /./], ['hare', 0.4, /./], ['crew', 0.5, /./, CREW_ARM]];   // (4th: the longest a clip may make his arm; the crew's own fall clips once asked for 1.9)
function mvBind(C, g, mk, g5) { const by = {}; C.sc.traverse((o) => { if (o.isBone) by[o.name] = o; }); const B = C.B, M = C.mv = { clips: {}, bones: Object.values(by), on: false, pin: {}, t: 1 };
  M.rest = M.bones.map((b) => [b, b.quaternion.clone(), b.position.clone()]); M.sn = M.bones.map((b) => ({ b, q: new THREE.Quaternion(), p: new THREE.Vector3(), s: new THREE.Vector3(), uq: new THREE.Quaternion(), up: new THREE.Vector3(), us: new THREE.Vector3() })); M.rp = new THREE.Vector3(); M.rq = new THREE.Quaternion();
  M.arm = [[B.foreL, B.handL], [B.foreR, B.handR]].map(([f, h]) => ({ f, h, fp: f.position.clone(), hp: h.position.clone(), k: 1 }));
  M.col = mk[1]; M.amax = mk[3] || MVA; for (const G of [g, g5]) if (G) G.animations.forEach((a, i) => { const js = G.parser && G.parser.json.animations || []; if (!mk[2].test(a.name)) return; const x = (js[i] && js[i].extras) || {}, ch = [], H = {}; for (const t of a.tracks) { const k = t.name.lastIndexOf('.'), b = by[t.name.slice(0, k)]; if (b && t.name.slice(k + 1) === 'quaternion') ch.push({ v: b.quaternion, it: t.createInterpolant() }); }
    for (const [n, l] of [['handL', 'armL'], ['handR', 'armR'], ['footL', 'legL'], ['footR', 'legR']]) for (const m of [n, n + '2', n + '3']) if (x[m]) (H[l] || (H[l] = [])).push([x[m][0] <= 0 ? -1 : x[m][0], x[m][1] >= a.duration - 0.01 ? 9 : x[m][1]]); M.clips[a.name] = { dur: a.duration, ch, x, H }; });
  const c = M.clips.climb_hang_L; if (!c || !c.x.up || !M.clips.climb_hang_R || !M.clips.climb_move_L || !M.clips.climb_move_R) { C.mv = null; return; }
  M.led = LEDC && ['ledge_up_L', 'ledge_up_ice_L', 'ledge_stand', 'ledge_on_L', 'ledge_on_ice_L'].every((n) => M.clips[n] && M.clips[n].x.up);
  M.leap = !!(M.clips.climb_leap_L && M.clips.climb_leap_R); if (M.leap) for (const n of ['climb_leap_L', 'climb_leap_R']) { const H = M.clips[n].H, a = H.armL[0][0] < 0 ? H.armR : H.armL; a[a.length - 1][1] = 9; }   // (the hand he hangs from after the leap holds on to the end)
  const w0 = (k) => { mvRest(M); mvSet(M, k, 0); C.root.updateMatrixWorld(true); return { W: B.handL.getWorldPosition(new THREE.Vector3()).sub(B.hips.getWorldPosition(_v1)), up: k.x.up[0], out: k.x.out[0] }; };
  M.ice = !!(ICEK && Q.get('mvi') !== '0' && ['ice_move_L', 'ice_move_R', 'ice_hang_L', 'ice_hang_R'].every((n) => M.clips[n] && M.clips[n].x.up)); M.fr = w0(c); M.fi = M.ice ? w0(M.clips.ice_hang_L) : M.fr; M.W = M.fr.W; M.o0 = M.fr; mvRest(M); C.root.updateMatrixWorld(true); }   // (from the hips to the wrist he hangs from)
const mvKey = (c, n, t) => { const a = c.x[n], x = cl(t * c.x.fps, 0, a.length - 1), i = Math.min(a.length - 2, Math.floor(x)); return a[i] + (a[i + 1] - a[i]) * (x - i); };
function mvSet(M, c, t) { for (const ch of c.ch) ch.v.fromArray(ch.it.evaluate(Math.min(t, c.dur))); M.arm.forEach((A, i) => mvArm(A, mvKey(c, i ? 'armR' : 'armL', t), M.amax)); }
const mvArm = (A, k, mx = MVA) => { A.k = cl(k, 0.8, mx); A.f.position.copy(A.fp).multiplyScalar(A.k); A.h.position.copy(A.hp).multiplyScalar(A.k); };   // (evenly from the shoulder)
// (a shorter move: the reach a little quicker, the settle a lot)
function mvTime(C, p, G = MVG) { const D = C.dur, g = Math.min(0.85, (G * D + Math.max(0, 0.85 - D) * 0.1) / D); return p < g ? p * G / g : G + (p - g) * (1 - G) / (1 - g); }
function mvSnapPose(M) { for (const s of M.sn) { (s.lq || (s.lq = new THREE.Quaternion())).copy(s.b.quaternion); (s.lp || (s.lp = new THREE.Vector3())).copy(s.b.position); (s.ls || (s.ls = new THREE.Vector3())).copy(s.b.scale); } M.shown = true; }
function mvSnap(C) { const M = C.mv; for (const s of M.sn) { if (M.shown) { s.q.copy(s.lq); s.p.copy(s.lp); s.s.copy(s.ls); } else { s.q.copy(s.b.quaternion); s.p.copy(s.b.position); s.s.copy(s.b.scale); } } M.rp.copy(C.root.position); M.rq.copy(C.root.quaternion); M.t = 0; }
function mvBlend(C, dt, T0) { const M = C.mv; if (M.t >= T0) return; M.t += dt; const g = 1 - sstep(0, T0, M.t); if (g <= 0) return; M.und = true; for (const s of M.sn) { s.uq.copy(s.b.quaternion); s.up.copy(s.b.position); s.us.copy(s.b.scale); s.b.quaternion.slerp(s.q, g); s.b.position.lerp(s.p, g); s.b.scale.lerp(s.s, g); } C.root.position.lerp(M.rp, g); C.root.quaternion.slerp(M.rq, g); C.root.updateMatrixWorld(true); }
const mvRest = (M) => { for (const [b, q, p] of M.rest) { b.quaternion.copy(q); b.position.copy(p); b.scale.setScalar(1); } };
// an arm turned about the shoulder, and made longer or shorter, so the wrist meets the target
function mvPull(M, i, a, e, T, w) { if (w <= 0) return; a.getWorldPosition(_v1); e.getWorldPosition(_v2); _v3.copy(_v2).lerp(T, w).sub(_v1); _v2.sub(_v1); const l = _v2.length(), k = _v3.length() / Math.max(1e-4, l); _v2.normalize(); _v3.normalize(); _q.setFromUnitVectors(_v2, _v3); rotWorld(a, _q); mvArm(M.arm[i], M.arm[i].k * k); a.updateMatrixWorld(true); }
// a leg at its true length: the knee opens or closes, the hip turns, the shoe keeps its angle
const _lq = [];
function mvLeg(a, b, e, T, w) { if (w <= 0) return; if (!_lq[0]) { _lq[0] = new THREE.Quaternion(); _lq[1] = new THREE.Vector3(); _lq[2] = new THREE.Vector3(); } e.getWorldQuaternion(_lq[0]); a.getWorldPosition(_v1); b.getWorldPosition(_v2); e.getWorldPosition(_v3); const l1 = _v1.distanceTo(_v2), l2 = _v2.distanceTo(_v3), d0 = _v1.distanceTo(_v3), t = _lq[1].copy(_v3).lerp(T, w), d = cl(t.distanceTo(_v1), Math.abs(l1 - l2) + 0.02, (l1 + l2) * 0.998);
  const bend = (x) => Math.PI - Math.acos(cl((l1 * l1 + l2 * l2 - x * x) / (2 * l1 * l2), -1, 1)), ax = _lq[2].subVectors(_v2, _v1).cross(_v3.sub(_v2)); if (ax.lengthSq() < 1e-8) ax.set(1, 0, 0); ax.normalize(); rotWorld(b, _q.setFromAxisAngle(ax, bend(d) - bend(cl(d0, 0, (l1 + l2) * 0.9999)))); a.updateMatrixWorld(true);
  e.getWorldPosition(_v3).sub(_v1).normalize(); _v2.copy(t).sub(_v1).normalize(); rotWorld(a, _q.setFromUnitVectors(_v3, _v2)); a.updateMatrixWorld(true); b.getWorldQuaternion(_q); e.quaternion.copy(_q.invert().multiply(_lq[0])); e.updateMatrixWorld(true); }
// (his leg in a clip, solved again: same place for the shoe, the kneecap out and toward the wall, the ankle near its rest, the leg its own length)
// (the leap that starts on the other hand than the one he lands to hang from: read from its contacts, whatever its name)
const mvLeap = (M, s) => { const from = s > 0 ? 'armR' : 'armL', H = M.clips.climb_leap_L.H[from]; return H && H[0][0] < 0 ? 'climb_leap_L' : 'climb_leap_R'; };
function mvKnee(C, j, T, dt) { const K = C.ikb[j + 2], q = C.root.quaternion, P = PL[j + 2]; K.ns = true; K.a.getWorldPosition(P).add(_tmp.set(SIDE[j] * 0.5, 0.4, 0.55).applyQuaternion(q)); ikB(K, T, P, 1, dt);
  prof(T.y, _pf); TD.set(0, -_pf.ny * 0.87 + _pf.ty * 0.49, -_pf.nz * 0.87 + _pf.tz * 0.49).normalize(); if (K.lc) { boneTo(K.c, K.lc, TD, K.Hc, 1); ankleCap(K); } }
const MVK = LEGK && Q.get('mvk') === '1', _mw = [null, null, null];
// (a hold breaks: a wrong answer always drops him one move. The first hand-made slip hangs on in place, so the code pose plays until the slip with the drop in it is there; &slc=1 shows the first one)
const SLC = Q.get('slc') === '1', slipClip = (C) => !!(SLC && C.mv && C.mv.clips.climb_slip_L && C.mv.clips.climb_slip_R && !C.gearOn && !(isLedge(C.hr) && C.hr > 0));
// (Blender A's drop: he reaches up, the hold breaks, he falls one move and one hand catches. The letter is the hand he hangs on at the start (_same_: he has swapped it, and must
//  end on that one). C.dropS: that hand; C.dropF: the last heart, only its start plays, then the big fall. &drop=0: the code slip)
const DROPC = Q.get('drop') !== '0', DROP_ASK = 1.15;   // (seconds into the drop before the next question comes and the camera looks up at it: he has caught himself, the wrong sentence has been read)
function dropClip(C) { const M = C.mv; if (!DROPC || !M || C.st !== 'slip') return null; const up = C.dropF ? C.hr : C.hr + SP, e = leadOf(up - SP), s0 = C.gearOn ? -e : C.dropS || leadOf(up), n = (C.gearOn ? 'ice_drop_' : s0 === e ? 'climb_drop_same_' : 'climb_drop_') + (s0 > 0 ? 'L' : 'R'), c = M.clips[n]; return c && c.x.up ? n : null; }
// (what goes with it, at the clip's own times: the crumble, the heart and OOPS! as the hold breaks (its pieces too, brkTick), a jolt and the scrape as he catches)
function dropTick(E, C) { const D = C.drop; if (!D) return; const t = C.st === 'slip' ? C.p * C.dur : 99;
  if (!D.done && t >= D.brk) { D.done = true; snd.crumble(); if (D.lost) { S.hearts = Math.max(0, S.hearts - 1); if (S.H) S.H.lose(); if (S.Hown) snd.heart(); }
    if (D.fall) { C.drop = null; C.dropF = false; E.juice(D.r, RCH ? byHim(C) : D.at, 'whoa!'); popSide(); startFall(E, C); return; }
    if (!D.quiet) { E.juice(D.r && D.r.q ? D.r : { ok: false, skipped: true }, RCH ? byHim(C, 0.55) : D.at, D.lost ? 'it breaks!' : 'too slow!'); popSide(true); } }
  if (t >= D.cat) { C.drop = null; E.shake(0.25); snd.grip(); snd.scrape(); if (C.gearOn) S.chips.push({ C, i: leadOf(C.hr) > 0 ? 0 : 1 }); } }
function mvPose(E, C, dt) { const M = C.mv, r = C.hr, sw = swapOf(C), dr = dropClip(C), rU = dr && !C.dropF ? r + SP : r, s = dr ? leadOf(rU - SP) : sw && sw.odd ? -leadOf(r) : leadOf(r), gap = C.st === 'gap', gn = gap && C.gap && C.gap.n, br = C.st === 'brace' && C.brace, N = gap ? (C.gap ? C.gap.N : 4) : SP, leap = C.st === 'dyno' || gap && !gn, move = leap || gap || C.st === 'move', ice = C.gearOn && M.ice && !leap, nm = dr || gn || br || (leap ? mvLeap(M, s) : (ice ? 'ice_' : 'climb_') + (move ? 'move_' : C.st === 'slip' ? 'slip_' : C.st === 'shake' && !ice && M.clips.climb_shake_L && M.clips.climb_shake_R ? 'shake_' : 'hang_') + (s > 0 ? 'L' : 'R')), G = leap || gap || ice ? 0.6 : MVG, c = M.clips[nm], R = C.root, T = C.tgt, key = nm + r; M.o0 = ice ? M.fi : M.fr; M.W = M.o0.W; if (key !== M.key) M.hit = 0;
  if (M.ledOn) { M.ledOn = false; M.on = false; } if (!M.on) { mvSnap(C); mvRest(M); M.on = true; M.pin = {}; for (const K of C.ikb) { K.f = 1; K.qa = K.qb = K.pn = null; } } else if (key !== M.key && (move ? !M.wasMove || M.wasIce !== ice : C.st === 'slip' || C.st === 'brace' || C.st === 'shake' || sw && !M.wasMove && M.hr === r)) mvSnap(C); M.key = key; M.hr = r; C.rsOn = !!sw; const st = sw ? sw.t : 9; M.wasMove = move; M.wasIce = ice;   // (from an ice move into the leap and back: two sets of clips, their ends don't meet, so it blends)
 
  const t = leap || gap || br ? C.p * c.dur : move ? mvTime(C, C.p, G) : C.st === 'slip' || C.st === 'shake' && !ice ? C.p * c.dur : (C.restT % c.dur), up = M.o0.up + (mvKey(c, 'up', t) - M.o0.up) * (gap && leap ? N / SP : 1), k = move || dr ? cl((up - M.o0.up) / (N * ROW), 0, 1) : 1, r0 = move ? r - N : dr ? rU - SP : r;
  // where he is: the hips under the wrist he held at the start of this clip, moved as the clip says (from the last hold to this one: their own heights and depths)
  _m.makeBasis(_v1.set(1, 0, 0), (prof(Math.max(r0 - 1.5, 0) * ROW + up, _pf), _v2.set(0, _pf.ty, _pf.tz)), _v3.set(0, -_pf.ny, -_pf.nz)); R.quaternion.setFromRotationMatrix(_m);
  wristOn(C, r0, move ? leadOf(r0) : s, _mw[2]); const same = !!dr && dr.includes('_same_'), wristUp = (side, out) => { const o = C.rsOn; C.rsOn = o || same; wristOn(C, rU, side, out); C.rsOn = o; };   // (he had swapped hands: the one he hangs on is on the high hold too)
  if (move || dr) { wristUp(same ? s : leadOf(rU), _mw[1]); _mw[1].y -= N * ROW * _pf.ty; _mw[1].z -= N * ROW * _pf.tz; _mw[2].lerp(_mw[1], k); }
  _v1.set(0, up - M.o0.up - M.W.y, -(mvKey(c, 'out', t) - M.o0.out) - M.W.z - (st === 'gap' && C.gapOut || 0)).applyQuaternion(R.quaternion).add(_mw[2]); _v1.x = C.u + (move || dr ? lerp(latAt(C, r0), latAt(C, rU), k) : latAt(C, r)) + mvKey(c, 'side', t);
  R.position.copy(_v1).sub(_v2.copy(C.hipsLocal).applyQuaternion(R.quaternion)); mvSet(M, c, t); R.updateMatrixWorld(true);
  mvBlend(C, dt, st < 0.7 ? 0.55 : 0.16);
  // the hands and shoes that hold
  FLY.fill(1); LOOSE[0] = LOOSE[1] = 0; const H = c.H, L = ['armL', 'armR', 'legL', 'legR'], En = ['handL', 'handR', 'footL', 'footR'], two = (i, out) => { wristOn(C, r, s, out); out.x += SIDE[i] * 0.11; return out; }, isTwo = (i) => br && !C.gearOn && SIDE[i] !== s;   // (the storm: both hands on the one hold, side by side)
  for (let i = 0; i < 4; i++) { const hs = H[L[i]], h = hs && (hs.find((x) => t <= x[1]) || hs[hs.length - 1]), a = C.B[L[i]], e = C.B[En[i]], on = h && t >= h[0] && t <= h[1]; if (i < 2 && st < 0.7) { wristOn(C, r, SIDE[i], T[i].p); if (on || C.restT > SWT0 + 0.02) mvPull(M, i, a, e, T[i].p, on ? sstep(0.08, 0.36, st) : 1 - sstep(0.42, 0.62, st)); FLY[i] = 0; continue; } if (!on) { e.getWorldPosition(T[i].p); if (h && i < 2 && h[0] > 0 && t > h[0] - 0.12 && t < h[0]) { if (isTwo(i)) two(i, _mw[0]); else wristOn(C, dr ? r0 : r, SIDE[i], _mw[0]); T[i].p.copy(_mw[0]); mvPull(M, i, a, e, _mw[0], sstep(h[0] - 0.12, h[0], t)); } if (i > 1) { M.pin[i] = null; if (MVK) mvKnee(C, i - 2, T[i].p, dt); } continue; }
    FLY[i] = 0; const ru = h[0] > 0 ? sstep(h[0], h[0] + 0.08, t) : 1, rd = h[1] < 9 ? 1 - sstep(h[1] - 0.05, h[1] + 0.001, t) : 1;
    if (i < 2) { if (dr && h[0] <= 0) wristUp(SIDE[i], T[i].p); else if (isTwo(i)) two(i, T[i].p); else wristOn(C, dr ? r0 : h[0] > 0 || !move ? r : r0, SIDE[i], T[i].p); mvPull(M, i, a, e, T[i].p, rd); }
    else if (MVK) { const j = i - 2; e.getWorldPosition(_mw[0]); let P = M.pin[i]; if (P && _mw[0].distanceToSquared(P.p) > 0.12) P = null; if (!P) P = M.pin[i] = { p: _mw[0].clone(), z: 0, n: 0 };
      const at = () => { _mw[1].copy(P.p); _mw[1].z += P.z; return T[i].p.copy(_mw[0]).lerp(_mw[1], ru * rd); }; mvKnee(C, j, at(), dt);
      if (IZ.z && C.shoe && C.shoe[j].length && P.n < 40) for (let n = P.n++ < 3 ? 2 : 1; n > 0; n--) { let g = 9; for (const q of C.shoe[j]) { _v2.copy(q).applyMatrix4(e.matrixWorld); prof(_v2.y, _pf); g = Math.min(g, _pf.z - _v2.z - iz(_v2.x, _v2.y)); } if (g < 1) P.z = cl(P.z + cl(g + 0.006, -0.3, 0.3) * (P.n < 4 ? 0.8 : 0.3), -0.12, 0.24); if (P.n < 4) mvKnee(C, j, at(), 0); } }
    else { const j = i - 2, kn = C.B[j ? 'kneeR' : 'kneeL']; let P = M.pin[i]; if (P && e.getWorldPosition(_mw[1]).distanceToSquared(P.p) > 0.12) P = null; if (!P) { P = M.pin[i] = { p: e.getWorldPosition(new THREE.Vector3()), z: 0, n: 0 }; }
      if (IZ.z && (!C.gearOn || ice) && C.shoe && C.shoe[j].length && P.n < 40) { P.n++; _mw[0].copy(P.p); _mw[0].z += P.z; mvLeg(a, kn, e, _mw[0], 1); let g = 9; const pz = _pf.z; for (const q of C.shoe[j]) { _v2.copy(q).applyMatrix4(e.matrixWorld); prof(_v2.y, _pf); g = Math.min(g, _pf.z - _v2.z - iz(_v2.x, _v2.y)); } void pz; if (g < 1) P.z = cl(P.z + cl(g + 0.006, -0.3, 0.3) * (P.n < 4 ? 0.8 : 0.3), -0.12, 0.24); }
      _mw[0].copy(P.p); _mw[0].z += P.z; T[i].p.copy(_mw[0]); mvLeg(a, kn, e, _mw[0], ru * rd); } }
  const bodyRow = r0 - FR + (move || dr ? N * k : 0); if (move && C.liPrev < 1 && t >= G - 0.01) { C.liPrev = 1; if (ice) S.chips.push({ C, i: s > 0 ? 0 : 1 }); else if (C === S.me) snd.grip(); }
  if (ice && move && C === S.me) for (const i of [2, 3]) for (const h of H[L[i]] || []) if (h[0] > 0 && t >= h[0] && !(M.hit & (1 << i))) { M.hit |= 1 << i; S.chips.push({ C, i }); }   // (each kick throws its chips)
  if (C.gearOn && C.axeL) mvAxes(C, H, t, bodyRow * ROW);
  if (!C.lastT) C.lastT = [0, 1, 2, 3].map(() => new THREE.Vector3()); for (let i = 0; i < 4; i++) C.lastT[i].copy(T[i].p); C.rsOn = false; C.natS = s; C.bodyH = bodyRow * ROW + 0.45; void E; }
// ---------- (Blender A's ledge clips) the pull-up onto a ledge, standing there, and back onto the wall. up, side and out are his hips from the middle of the route,
//  the ledge's top and the wall's face; the shoes are set on the real top of the ledge, a hand that lands on the wall on its real hold. &ledc=0: the code poses
const ledOn = (C) => !!(C.mv && C.mv.led) && (C.st === 'mantle' || C.st === 'stand' || C.st === 'grab');
function ledPose(E, C, dt) { const M = C.mv, R = C.root, T = C.tgt, r = C.hr, st = C.st, up = st === 'mantle', on = st === 'grab', ice = C.gearOn && r !== 0, nm = up ? (ice ? 'ledge_up_ice_L' : 'ledge_up_L') : on ? (ice ? 'ledge_on_ice_L' : 'ledge_on_L') : 'ledge_stand', c = M.clips[nm], key = nm + r, p = MV && (up || on) ? MV.time(C, nm, C.p) / c.dur : C.p;   // (its own clock: long where he turns much)
  if (key !== M.key || !M.ledOn) { mvSnap(C); mvRest(M); if (C.mixer) { C.mixer.stopAllAction(); C.curA = null; C.curN = ''; } C.keep = null; for (const K of C.ikb) { K.f = 1; K.ns = false; K.qa = K.qb = K.pn = null; } M.led0 = MV ? 0.3 : up ? 0.14 : 0.16; } M.key = key; M.on = true; M.ledOn = true; M.wasMove = false; M.pin = {};
  const t = up || on ? p * c.dur : C.restT % c.dur, k = up ? sstep(0.5, 0.95, p) : on ? 1 - sstep(0.1, 0.9, p) : 1, u = C.u + (on ? lerp(latAt(C, r), latAt(C, r + GR), sstep(0.2, 1, p)) : latAt(C, r)), z0 = st === 'stand' && r === TOPR ? 0.07 : 0;
  // the ground under him: the ledge's real top where he stands (0 while he hangs)
  prof(r * ROW, _pf); const y0 = _pf.y, zw = _pf.z, zs = zw - (0.2 - z0), dyL = ledgeDY(r, u + 0.11, zs), dyR = ledgeDY(r, u - 0.11, zs), dy = (dyL + dyR) / 2 * k;
  prof(r * ROW + 0.45 - (up ? 0.9 * (1 - k) : 0), _pf); _m.makeBasis(_v1.set(1, 0, 0), _v2.set(0, _pf.ty, _pf.tz), _v3.set(0, -_pf.ny, -_pf.nz)); R.quaternion.setFromRotationMatrix(_m).slerp(_qs.identity(), k);
  R.position.set(u + mvKey(c, 'side', t), y0 + dy + mvKey(c, 'up', t), zw - (mvKey(c, 'out', t) - z0)).sub(_v2.copy(C.hipsLocal).applyQuaternion(R.quaternion)); if (MV) MV.set(C, nm, t); else mvSet(M, c, t); R.updateMatrixWorld(true); mvBlend(C, dt, M.led0);
  FLY.fill(1); LOOSE[0] = LOOSE[1] = 0; const H = c.H, L = ['armL', 'armR', 'legL', 'legR'], En = ['handL', 'handR', 'footL', 'footR'];
  for (let i = 0; i < 4; i++) { const hs = H[L[i]] || [], a = C.B[L[i]], e = C.B[En[i]]; e.getWorldPosition(T[i].p); T[i].w = 1; const h = hs.find((x) => t >= x[0] && t <= x[1]); if (h) FLY[i] = 0;
    if (i < 2) { if (on) { const g = hs.find((x) => x[0] > 0); if (g && t > g[0] - 0.12) { wristOn(C, r + GR, SIDE[i], _mw[0]); T[i].p.copy(_mw[0]); mvPull(M, i, a, e, _mw[0], sstep(g[0] - 0.12, g[0], t)); } } }
    else if (h && k > 0.3) { const d = (i === 2 ? dyL : dyR) * k - dy; if (Math.abs(d) > 0.002) { T[i].p.y += d; mvLeg(a, C.B[i === 3 ? 'kneeR' : 'kneeL'], e, T[i].p, 1); } } }
  if (C.gearOn && C.axeL && !up) { if (!MV) axeOut(C); else { const h = [C.B.handL, C.B.handR], W = C.axW || (C.axW = [0, 1].map(() => ({ a: new THREE.Quaternion(), w: new THREE.Quaternion() }))); W.forEach((o, i) => o.a.copy(h[i].quaternion)); axeOut(C); W.forEach((o, i) => { _q.copy(o.a).invert().multiply(h[i].quaternion); o.w.slerp(_q, M.key !== C.axK ? 1 : 1 - Math.exp(-9 * dt)); h[i].quaternion.copy(o.a).multiply(o.w); h[i].updateMatrixWorld(true); }); C.axK = M.key; } }   // (turned out of the ice softly)
  if (on && C.liPrev < 1 && t >= 0.32) { C.liPrev = 1; if (ice) S.chips.push({ C, i: 0 }); else if (C === S.me) snd.grip(); }
  if (!C.lastT) C.lastT = [0, 1, 2, 3].map(() => new THREE.Vector3()); for (let i = 0; i < 4; i++) C.lastT[i].copy(T[i].p);
  const br = up ? r - FR + FR * (0.72 * sstep(0.04, 0.56, p) + 0.28 * sstep(0.46, 0.9, p)) : on ? r + (GR - FR) * sstep(0.25, 1, p) : r; C.rsOn = false; C.natS = 1; C.bodyH = br * ROW + 0.45; void E; }
// (mood.js draws its reflections anew when a change of light is done, with shaders made anew each time: a stop of 0.13 s, 3 s into every world. Nothing here shows them
//  (pictures with and without: the same), so the change stops a hair before its end)
function calmMood(m) { if (!m || !m.to || m.calm) return; m.calm = true; const to = m.to, up = m.update; let left = 0; m.to = (n, s = 2.5) => { to.call(m, n, s); left = Math.max(0.01, s) * 0.9995; }; m.update = (dt) => { if (left <= 0) return false; const d = Math.min(dt, left); left -= d; return up.call(m, d); }; }
// ---------- (Blender A's summit clip) on the top: a few steps in, out of breath, hands on his knees, then the fists go up and he jumps. up, side and out: his hips from where they are when he stands
const WIN_W = 0.45, winClip = (C) => (C.st === 'summit' && C.mv && C.mv.clips.summit_win && C.mv.clips.summit_win.x.up ? C.mv.clips.summit_win : null);
function winPose(C, dt, c) { const M = C.mv, R = C.root, T = C.tgt; if (!C.winT) { mvSnap(C); mvRest(M); if (C.mixer) { C.mixer.stopAllAction(); C.curA = null; C.curN = ''; } C.keep = null; for (const K of C.ikb) { K.f = 1; K.ns = false; K.qa = K.qb = K.pn = null; } } M.on = M.ledOn = true; M.key = 'win'; M.pin = {};
  const t = (C.winT = (C.winT || 0) + dt), sz = standZ(C.hr); prof(C.hr * ROW, _pf); R.quaternion.identity(); R.position.set(C.u + latAt(C, C.hr) + mvKey(c, 'side', t), _pf.y + WIN_Y + mvKey(c, 'up', t), sz + 0.03 + (C.walk || 0) - mvKey(c, 'out', t)); R.position.x -= C.hipsLocal.x; R.position.z -= C.hipsLocal.z; mvSet(M, c, t); R.updateMatrixWorld(true); mvBlend(C, dt, 0.25);
  if (!C.lastT) C.lastT = [0, 1, 2, 3].map(() => new THREE.Vector3()); ['handL', 'handR', 'footL', 'footR'].forEach((n, i) => { C.B[n].getWorldPosition(T[i].p); C.lastT[i].copy(T[i].p); }); C.rsOn = false; C.natS = 1; C.bodyH = C.hr * ROW + 0.45; }
const WIN_Y = +(Q.get('winy') ?? 0);
// ---------- (Blender A's big fall) the hold broke with the last heart: he drops, the rope catches him (_start), he slides down it (a loop), and lands on the ledge his world
//  starts from (_land). The clip says how far his hips drop from where they were at the break and how far they are off the wall; here: the way down, the hand on the real rope.
//  With the axes his own set (they stay as his hands hold them, away from his head). &fallc=0: the code pose; a climber without these clips has it too
const FALLC = Q.get('fallc') !== '0', FALL_LAND = 0.25, FALL_V = -1.8, fallClips = (C) => { const M = C.mv, k = C.gearOn && M && M.clips.ice_fall ? 'ice_' : 'climb_'; return FALLC && M && M.led && M.clips[k + 'fall'] && M.clips[k + 'fall_start_L'] && M.clips[k + 'fall_land'] ? k : null; };
function fallPose(E, C, dt, kd) { const M = C.mv, R = C.root, T = C.tgt, F = C.fall, st = C.st, S0 = M.clips[kd + 'fall_start_L'], L0 = M.clips[kd + 'fall_land'], tl = st === 'lower' ? C.p * C.dur - (C.dur - L0.dur) : -1, land = tl >= 0, nm = kd + (st === 'fall' ? 'fall_start_L' : land ? 'fall_land' : 'fall'), c = M.clips[nm];
  if (!M.fOn) { M.fOn = true; const h = C.B.hips.getWorldPosition(_v1); M.f0 = [h.x, h.y - (st === 'fall' ? mvKey(S0, 'up', C.p * C.dur) : -1.167), h.z]; mvSnap(C); mvRest(M); if (C.mixer) { C.mixer.stopAllAction(); C.curA = null; C.curN = ''; } C.keep = null; for (const K of C.ikb) { K.f = 1; K.ns = false; K.qa = K.qb = K.pn = null; } }
  M.on = true; M.ledOn = M.wasMove = false; M.pin = {}; M.key = nm; M.hr = C.hr;
  const t = st === 'fall' ? C.p * C.dur : land ? tl : (cl(C.p * C.dur / (C.dur - L0.dur), 0, 0.9999) * Math.max(1, Math.round((C.dur - L0.dur) / c.dur)) % 1) * c.dur, u = C.u + latAt(C, F.to), yT = F.to * ROW;
  prof(yT, _pf); const zw = _pf.z, y0 = _pf.y, dy = ledgeDY(F.to, u, zw - 0.1), yB = y0 + dy + L0.x.up[0], yA = M.f0[1] - 1.167, D = C.dur - L0.dur; let y;
  if (st === 'fall') y = M.f0[1] + mvKey(c, 'up', t); else if (land) y = y0 + dy + mvKey(c, 'up', t) + (t < 0.24 ? (FALL_V - (L0.x.up[2] - L0.x.up[0]) * L0.x.fps / 2) * t * (1 - t / 0.24) ** 2 : 0); else { const s = cl(C.p * C.dur / D, 0, 1), v1 = FALL_V * D; y = yA + (yB - yA) * s * s * (3 - 2 * s) + v1 * s * s * (s - 1) + mvKey(c, 'up', t) * (1 - sstep(0.8, 1, s)); }   // (as fast at the end as the landing starts)
  const near = 1 - sstep(0.3, 1.6, y - yB), kl = land ? sstep(0, 0.24, t) : 0; prof(y, _pf); const z = lerp(_pf.z, zw, land ? 1 : near); _m.makeBasis(_v1.set(1, 0, 0), _v2.set(0, _pf.ty, _pf.tz), _v3.set(0, -_pf.ny, -_pf.nz)); R.quaternion.setFromRotationMatrix(_m).slerp(_qs.identity(), Math.max(kl, near));
  const g = st === 'fall' ? 1 - sstep(0, 0.6, C.p) : 0, ub = lerp(C.u + latAt(C, Math.max(F.to, y / ROW + 2)), u, near); R.position.set(ub + mvKey(c, 'side', t), y, z - mvKey(c, 'out', t)); if (g > 0) { R.position.x = lerp(R.position.x, M.f0[0], g); if (M.fz == null || C.p < 0.02) M.fz = M.f0[2] - R.position.z; R.position.z += M.fz * g; } else M.fz = null;
  R.position.sub(_v2.copy(C.hipsLocal).applyQuaternion(R.quaternion)); if (MV) MV.set(C, nm, t); else mvSet(M, c, t); R.updateMatrixWorld(true); mvBlend(C, dt, MV ? 0.22 : 0.14);
  // the hand on the real rope (from the front of his hips up to the anchor)
  const En = ['handL', 'handR', 'footL', 'footR']; FLY.fill(1); LOOSE[0] = LOOSE[1] = 0;
  for (let i = 0; i < 2; i++) { const w = c.x[i ? 'ropeR' : 'ropeL']; if (!w || t > w[1] + 0.08) continue; const k = sstep(w[0] - 0.12, w[0], w[0] > 0 ? t : 9) * (1 - sstep(w[1], w[1] + 0.08, w[1] >= c.dur - 0.01 ? 0 : t)); if (k <= 0) continue;
    const e = C.B[En[i]], m = C.B[i ? 'midR' : 'midL']; ropeLine(C, _mw[0], _mw[1]); e.getWorldPosition(_mw[2]); m.getWorldPosition(_v3).sub(_mw[2]).multiplyScalar(0.75); const q = (_mw[2].y + _v3.y - _mw[0].y) / Math.max(0.1, _mw[1].y - _mw[0].y); _mw[0].lerp(_mw[1], q).sub(_v3); M.rp0 = _mw[0].distanceTo(_mw[2]); mvPull(M, i, C.B[i ? 'armR' : 'armL'], e, _mw[0], k); FLY[i] = 0; }
  if (land && C.gearOn && C.axeL) axeOut(C);
  for (let i = 0; i < 4; i++) { C.B[En[i]].getWorldPosition(T[i].p); T[i].w = 1; }
  if (!C.lastT) C.lastT = [0, 1, 2, 3].map(() => new THREE.Vector3()); for (let i = 0; i < 4; i++) C.lastT[i].copy(T[i].p); C.rsOn = false; C.natS = 1; C.bodyH = y + lerp(0.05, -0.13, kl); void E; }
// (standing on the ice ledge, or landing there: an axe that would reach into the ice turns out of it, in his hand)
function axeOut(C) { for (const k of ['L', 'R']) { const G = C['axe' + k], H = C.B['hand' + k]; if (!G || !G.visible) continue;
    if (!G.userData.ends) { const I = new THREE.Matrix4().copy(G.matrixWorld).invert(), v = new THREE.Vector3(), E4 = [null, null, null, null], b = [-9, -9, -9, -9]; G.traverse((o) => { if (!o.isMesh) return; const a = o.geometry.attributes.position; for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld).applyMatrix4(I); [v.x, -v.x, v.z, -v.z].forEach((d, j) => { if (d > b[j]) { b[j] = d; E4[j] = v.clone(); } }); } }); G.userData.ends = E4.filter(Boolean); }
    for (let n = 0; n < 3; n++) { let w = 0.012, q = null; for (const e of G.userData.ends) { G.localToWorld(_v1.copy(e)); prof(_v1.y, _pf); const g = _pf.z - _v1.z - iz(_v1.x, _v1.y); if (g < w) { w = g; q = _v1.clone(); } } if (!q) break;
      H.getWorldPosition(_v2); q.sub(_v2); _v3.set(0, 0, -1).cross(q).negate(); const l = _v3.length(); if (l < 0.02) break; rotWorld(H, _q.setFromAxisAngle(_v3.multiplyScalar(1 / l), Math.min(0.6, (0.016 - w) / l))); } } }
// (the axes in his hands: in the ice the shaft up the wall and the pick in it; on the wind-up the head goes back behind the shoulder, then the hit)
function mvAxes(C, H, t, fh, sm = 0) { if (!C.axb) C.axb = [0, 0]; prof(fh + 1.2, _pf); AX.set(0, _pf.ty * 0.95 - _pf.ny * 0.3, _pf.tz * 0.95 - _pf.nz * 0.3).normalize(); AXI.set(0, -_pf.ny, -_pf.nz);
  for (let i = 0; i < 2; i++) { const hs = H[i ? 'armR' : 'armL'] || []; let bk = 0; const on = hs.some((h) => t >= h[0] && t <= h[1]); if (!on) { let a = 0, b = 1; for (const h of hs) { if (h[1] < t) a = Math.max(a, h[1]); if (h[0] > t) b = Math.min(b, h[0]); } const k = (t - a) / Math.max(0.01, b - a), big = b - a > 0.45 || !hs.some((h) => h[0] < 0); bk = (big ? 1 : 0.3) * sstep(0, 0.6, k) * (1 - Math.pow(cl((k - 0.72) / 0.28, 0, 1), 2)); }
    if (sm) bk = C.axb[i] += (bk - C.axb[i]) * (1 - Math.exp(-(bk < C.axb[i] ? 38 : 15) * sm)); if (bk < 0.004) bk = 0;   // (no jump when one move runs into the next)
    const d = bk > 0 ? _v5.copy(AX).applyAxisAngle(FL.set(1, 0, 0), -bk * 1.25).applyAxisAngle(FL.set(0, 0, 1), -SIDE[i] * bk * 0.35) : AX; aimAxe(i ? C.B.handR : C.B.handL, i ? C.axeR : C.axeL, d, bk > 0 ? FL.copy(AXI).applyAxisAngle(_v1.set(1, 0, 0), -bk * 1.25) : AXI); } }
const _r0 = {}; function rchOff(C) { for (const k of RNK) _r0[k] = 0; C.rlat = null; return _r0; }
const NEWMV = Q.get('mv2') !== '0';
function poseClimber(E, C, dt) {
  if (MV) MV.undo(C);
  { const g = WORLDS && !!C.axeL && S.phase === 'climb' && (C.hr > 3 * SEC_R || C.hr === 3 * SEC_R && (C.st === 'stand' || C.st === 'grab')) && (C.hr < TOPR || C.st === 'move' || C.st === 'mantle'); if (g !== C.gearOn) { C.gearOn = g; for (const o of C.gear) o.visible = g; } }   // (v178: the ice tools out from the ice world's ledge)
  const T = C.tgt, R = C.root;
  if (!_st[0]) { for (let i = 0; i < 4; i++) { _st[i] = new THREE.Vector3(); _dst[i] = new THREE.Vector3(); } PL = [0, 1, 2, 3].map(() => new THREE.Vector3()); HD = new THREE.Vector3(); TD = new THREE.Vector3(); FL = new THREE.Vector3(); AX = new THREE.Vector3(); AXI = new THREE.Vector3(); }
  if (C.mv) { if (C.mv.und) { C.mv.und = false; mvSnapPose(C.mv); for (const s of C.mv.sn) { s.b.quaternion.copy(s.uq); s.b.position.copy(s.up); s.b.scale.copy(s.us); } }   // (the fade is laid on top and taken off again: nothing of it stays in the bones)
    if (!_mw[0]) for (let i = 0; i < 3; i++) _mw[i] = new THREE.Vector3();
    { const kd = C.fall && (C.st === 'fall' || C.st === 'lower') ? fallClips(C) : null; if (kd) { fallPose(E, C, dt, kd); C.mv.shown = false; return; } C.mv.fOn = false; }
    if (ledOn(C)) { ledPose(E, C, dt); C.mv.shown = false; return; }
    { const w = winClip(C); if (!w) C.winT = 0; else if ((C.walk || 0) >= WIN_W - 0.01 && (C.winT || 0) < w.dur) { winPose(C, dt, w); C.mv.shown = false; return; } }
    if ((C.st === 'move' && (!C.gearOn || C.mv.ice) || (C.st === 'dyno' || C.st === 'gap') && C.mv.leap) || C.st === 'brace' || C.st === 'slip' && (dropClip(C) || slipClip(C)) || (C.st === 'idle' || C.st === 'shake') && (!C.gearOn || C.mv.ice) && !(isLedge(C.hr) && C.hr > 0 && !MV)) { (MV ? MV.pose : mvPose)(E, C, dt); C.mv.shown = false; return; }
    if (C.mv.on) { mvSnap(C); C.mv.on = C.mv.ledOn = false; if (C.mixer) { C.mixer.stopAllAction(); C.curA = null; C.curN = ''; } mvRest(C.mv); C.keep = null; for (const K of C.ikb) { K.f = 1; K.ns = false; K.qa = K.qb = K.pn = null; } } }
  let standK = 0, bodyRow, hang = 0; FLY.fill(0); FK.fill(-1); if (!FA[0]) for (let i = 0; i < 4; i++) { FA[i] = new THREE.Vector3(); FB[i] = new THREE.Vector3(); }   // (FLY: how far each hand/foot is into its swing to the next hold, 0 on a hold)   // (standK: 1 = standing upright on the ground, a ledge or the summit)
  C.icd = C.icd || 0; if (RCH && ICEK) C.icd += ((axeRow(C, C.hr) ? 0.13 : 0) - C.icd) * Math.min(1, dt * 7); const p = C.p, RN = RCH && /^(move|dyno|idle|shake)$/.test(C.st) ? rchPose(C, T, dt) : null;
  if (RN) bodyRow = RN.row;
  else if (C.st === 'move') {   // one row up: left foot, right foot, right hand, left hand (a quarter each: step up, then reach), the body rising through it
    const r = C.hr; stance(C, r); const A = [_st[0], _st[1], _st[2], _st[3]];
    wristOn(C, r - SP, 1, A[0]); wristOn(C, r - SP, -1, A[1]); ankleOn(C, r - SP - FR, 1, A[2]); ankleOn(C, r - SP - FR, -1, A[3]);
    const order = [3, 2, 1, 0].filter((i) => A[i].distanceToSquared(T[i].p) > 1e-6), nm = order.length || 1, ax = C.gearOn && axeRow(C, r);   // (only the limbs whose hold changes: feet first, then the hand)
    if (SP === 2 && MATCH && nm === 4) { const lead = onRow(r, 1) ? 0 : 1; order[2] = lead; order[3] = 1 - lead; }
    const WIN = SP === 2 && MATCH && nm === 4 ? [[0.02, 0.3], [0.2, 0.48], [0.44, 0.77], [0.68, 1]] : null;
    for (let k = 0; k < order.length; k++) { const i = order[k], kk = WIN ? sstep(WIN[k][0], WIN[k][1], p) : sstep(k / nm, (k + 1) / nm, p); FLY[i] = Math.sin(Math.PI * kk); limbArc(T[i].p, A[i], _dst[i].copy(T[i].p), kk, i < 2 ? (ax ? 0.22 : SP === 2 ? 0.2 : 0.12) : (ax ? 0.14 : 0.09)); if (kk > 0 && kk < 1) { FK[i] = kk; FA[i].copy(A[i]); FB[i].copy(_dst[i]); } }
    let nat = NAT && nm === 4; if (nat) { const lead = order[2], s = SIDE[lead], fa = s > 0 ? 2 : 3, fb = s > 0 ? 3 : 2, sw = (i, a, b, from, to, lift) => { const kk = sstep(a, b, p); if (kk <= 0) { T[i].p.copy(from); return; } FLY[i] = Math.max(FLY[i], Math.sin(Math.PI * kk)); limbArc(T[i].p, from, to, kk, lift); if (kk < 1) { FK[i] = kk; FA[i].copy(from); FB[i].copy(to); } };
      C.natS = s; FLY.fill(0); FK.fill(-1); const ma = natMid(C, r, SIDE[fa], A[fa], _dst[fa], 0.23, FM), mb = natMid(C, r, SIDE[fb], A[fb], _dst[fb], 0.55, FM2), mc = natMid(C, r, SIDE[fa], A[fa], _dst[fa], 0.9, FM3);
      if (p < 0.43) sw(fa, 0, 0.18, A[fa], ma, 0.05); else if (p < 0.9) sw(fa, 0.43, 0.7, ma, mc, 0.05); else sw(fa, 0.9, 1, mc, _dst[fa], 0.02);
      if (p < 0.72) sw(fb, 0.18, 0.43, A[fb], mb, 0.05); else sw(fb, 0.72, 0.94, mb, _dst[fb], 0.05);
      sw(lead, 0.34, 0.76, A[lead], _dst[lead], ax ? 0.22 : 0.16); sw(1 - lead, 0.68, 0.98, A[1 - lead], _dst[1 - lead], ax ? 0.2 : 0.14); }
    const li = Math.min(nm, Math.floor(p * nm + 0.03)); if (li > (C.liPrev || 0) && order.length) { C.liPrev = li; if (ax) S.chips.push({ C, i: order[li - 1] }); else if (C === S.me && order[li - 1] < 2) snd.grip(); }
    bodyRow = nat ? -FR + r - 2 + 2 * NRISE(p) : (MATCH ? -FR : 0) + (SP === 2 ? r - 2 + 2 * sstep(MATCH ? 0.12 : 0.2, 0.85, p) + 0.35 * Math.sin(Math.PI * sstep(0.45, 1, p)) : r - 1 + sstep(0.1, 0.95, p));   // (v176: -FR: the body's row is his feet's, as at rest (it was 3 rows high and the reach pull dragged it down: a lurch at each start and end))   // (spaced: the feet step up, he pushes off them (a little hop, a third of a row over) as the hand reaches)
  } else if (C.st === 'dyno') {   // crouch, launch, both hands catch the jug two rows up, the feet swing in
    const r = C.hr; stance(C, r); const A = [_st[0], _st[1], _st[2], _st[3]];
    wristOn(C, r - 2, 1, A[0]); wristOn(C, r - 2, -1, A[1]); ankleOn(C, r - 2 - FR, 1, A[2]); ankleOn(C, r - 2 - FR, -1, A[3]);
    if (NAT) C.dynS = cl((T[0].p.x + T[1].p.x - A[0].x - A[1].x) / 2 / 0.6, -1, 1);
    const fly = sstep(NAT ? 0.27 : 0.22, NAT ? 0.6 : 0.62, p), feet = sstep(0.55, 0.95, p);
    for (let i = 0; i < 2; i++) { limbArc(T[i].p, A[i], _dst[i].copy(T[i].p), fly, 0.18); FLY[i] = Math.sin(Math.PI * fly); if (fly > 0 && fly < 1) { FK[i] = fly; FA[i].copy(A[i]); FB[i].copy(_dst[i]); } }
    for (let i = 2; i < 4; i++) { const tp = _dst[i].copy(T[i].p); T[i].p.copy(A[i]).lerp(tp, feet); T[i].w = 1 - 0.85 * Math.sin(Math.PI * sstep(0.25, 0.9, p)); FLY[i] = 1 - sstep(0.85, 1, feet); }   // (the swinging feet don't pull him off the jug until they land)
    bodyRow = (MATCH ? -FR : 0) + r - 2 - 0.25 * Math.sin(Math.PI * sstep(0, 0.25, p)) * (p < 0.25 ? 1 : 0) + 2 * sstep(0.2, 0.7, p);
  } else if (C.st === 'slip' || C.st === 'slide') {   // (slip: one hand reaches the crumbling hold first) down one row and catch
    const r = C.hr; stance(C, r); const A = [_st[0], _st[1], _st[2], _st[3]];
    wristOn(C, r + SP, 1, A[0]); wristOn(C, r + SP, -1, A[1]); ankleOn(C, r + SP - FR, 1, A[2]); ankleOn(C, r + SP - FR, -1, A[3]);
    const reach = C.st === 'slip' ? Math.sin(Math.PI * sstep(0, 0.4, p)) : 0, drop = sstep(C.st === 'slip' ? 0.35 : 0.1, C.st === 'slip' ? 0.7 : 0.5, p);
    for (let i = 0; i < 4; i++) { const tp = _dst[i].copy(T[i].p); T[i].p.copy(A[i]).lerp(tp, drop); }
    if (reach > 0 && C.slipAt) { const i = C.slipAt.x > T[0].p.x ? 0 : 1; T[i].p.lerp(C.slipAt, reach); FLY[i] = reach; }
    const air = Math.sin(Math.PI * sstep(0.3, 0.75, p)); T[0].w = T[1].w = 1 - 0.6 * air * (C.st === 'slip' ? 1 : 0.5);
    bodyRow = (MATCH ? -FR : 0) + r + SP * (1 - drop);
  } else if (C.st === 'mantle') {   // over the ledge: from hanging (hands on the lip) to standing on it
    const r = C.hr; stance(C, r); const A = [_st[0], _st[1], _st[2], _st[3]]; for (let i = 0; i < 4; i++) A[i].copy(T[i].p);
    ankleOn(C, r, 1, T[2].p); ankleOn(C, r, -1, T[3].p); C.natS = 1;
    const up = NAT ? 0.72 * sstep(0.04, 0.56, p) + 0.28 * sstep(0.46, 0.9, p) : sstep(0.1, 0.75, p), feet = sstep(0.45, 0.95, p);
    for (let i = 2; i < 4; i++) { const tp = _dst[i].copy(T[i].p); limbArc(T[i].p, A[i], tp, feet, 0.25); if (!NAT) continue;
      const kk = i === 2 ? sstep(0.32, 0.6, p) : sstep(0.52, 0.84, p), rise = Math.max(0, FR * ROW * up - 0.1), a = A[i]; a.y += rise; a.z -= 0.05 * sstep(0, 0.2, rise) + (i === 2 ? 1 : -1) * 0.04 * Math.sin(p * 26) * sstep(0, 0.1, rise);   /* (till it steps over, a foot paddles up the wall under him) */
      limbArc(T[i].p, a, tp, kk, 0.24); FLY[i] = 1 - sstep(0.85, 1, kk); if (kk > 0 && kk < 1) { FK[i] = kk; FA[i].copy(a); FB[i].copy(tp); } }
    T[0].w = T[1].w = NAT ? 1 - sstep(0.5, 0.74, p) : 1 - sstep(0.55, 0.95, p);
    bodyRow = r - FR + FR * up; standK = NAT ? sstep(0.56, 0.96, p) : sstep(0.5, 1, p);
  } else if (C.st === 'fall' || C.st === 'lower') {   // on the rope: off the wall, the hands on the rope over him, the feet walking down the wall
    const F = C.fall, fk = C.st === 'fall' ? p : 1, drop = FALL_DROP * sstep(0, 0.5, fk) - 0.6 * Math.sin(Math.PI * sstep(0.5, 1, fk));   // (a drop of a metre, the rope stretches and he bounces)
    const lk = C.st === 'lower' ? sstep(0, 1, p) : 0; bodyRow = lerp(F.from - drop, F.to, lk); standK = C.st === 'lower' ? sstep(0.9, 1, p) : 0; hang = 0.3 * (1 - standK);
    const h = bodyRow * ROW, u = C.u + latAt(C, Math.round(bodyRow + FR)), air = C.st === 'fall' ? 1 - sstep(0.55, 1, p) : 0, wk = E.T * 7.5;
    wp(u + 0.07, h + 1.05, 0.32 + hang + 0.12, T[0].p); wp(u - 0.07, h + 1.25, 0.32 + hang + 0.12, T[1].p); T[0].w = T[1].w = 1 - standK;
    wp(u + 0.13, h + 0.04 + 0.12 * Math.max(0, Math.sin(wk)) * (1 - air), 0.07, T[2].p); wp(u - 0.13, h + 0.04 + 0.12 * Math.max(0, -Math.sin(wk)) * (1 - air), 0.07, T[3].p);
    if (standK > 0) { ankleOn(C, F.to, 1, _v1); T[2].p.lerp(_v1, standK); ankleOn(C, F.to, -1, _v1); T[3].p.lerp(_v1, standK); }
    T[2].w = T[3].w = 1 - 0.9 * air; FLY[2] = FLY[3] = air;
  } else if (C.st === 'grab') {   // from standing (feet on row hr): the hands go up to the holds three rows up
    const r = C.hr; stance(C, r + GR); const k = MATCH ? sstep(0.25, 1, p) : sstep(0, 1, p); T[0].w = T[1].w = MATCH ? sstep(0, 0.55, p) : k; bodyRow = r + (GR - FR) * k; standK = 1 - k;
    if (MATCH) for (let i = 2; i < 4; i++) { ankleOn(C, r, SIDE[i], _st[i] || (_st[i] = new THREE.Vector3())); const kf = sstep(i === 2 ? 0.05 : 0.3, i === 2 ? 0.45 : 0.7, p); _dst[i].copy(T[i].p); limbArc(T[i].p, _st[i], _dst[i], kf, 0.12); FLY[i] = Math.sin(Math.PI * kf); if (kf > 0 && kf < 1) { FK[i] = kf; FA[i].copy(_st[i]); FB[i].copy(_dst[i]); } }
  } else if (C.st === 'stand' || C.st === 'summit') { const r = C.hr; stance(C, r); ankleOn(C, r, 1, T[2].p); ankleOn(C, r, -1, T[3].p); T[0].w = T[1].w = 0; bodyRow = r; standK = 1;
    if (C.walk) { T[2].p.z += C.walk; T[3].p.z += C.walk; } }
  else if (C.st === 'shake') {   // (after a crumbled hold: one hand off the wall, shaken out, then back on)
    stance(C, C.hr); bodyRow = C.hr - FR; const i = C.shakeI || 0, k = Math.sin(Math.PI * cl(p * 1.25, 0, 1)); prof(C.hr * ROW, _pf);
    T[i].p.add(_tmp.set(SIDE[i] * 0.12 * k + Math.sin(p * 60) * 0.035 * k, (-_pf.ty * 0.5 + _pf.ny * 0.3) * k, (-_pf.tz * 0.5 + _pf.nz * 0.3) * k));
  } else { stance(C, C.hr); bodyRow = C.hr - FR; }
  // the body: the hips 0.45 m above the feet row and 0.32 m off the wall, turned with the wall (upright when standing)
  const NR = RCH ? (RN ? RN.N : rchOff(C)) : null; if (RCH) rchEase(C, T, NR, dt, !!RN);
  if (standK < 1) for (let i = 2; i < 4; i++) keepOff(T[i].p, KEEP_F);
  const fh = bodyRow * ROW; prof(fh + (MATCH && C.hipUp != null ? hipU(C) : 0.45), _pf);
  const uB = (T[0].p.x * T[0].w + T[1].p.x * T[1].w + T[2].p.x + T[3].p.x) / (2 + T[0].w + T[1].w);
  const N = RCH ? NR : NAT ? natBody(C, dt) : null, nk = RCH ? 1 - standK : N ? NATK * C.armLen * (1 - standK) : 0, bd = 0.32 + hang + (N ? N.o * nk : 0);
  const hips = _v4.set((RCH && C.rlat != null ? C.u + C.rlat : uB) + (N ? N.x * nk : 0), _pf.y + _pf.ny * bd + (N ? N.y * nk * _pf.ty : 0), _pf.z + _pf.nz * bd + (N ? N.y * nk * _pf.tz : 0));
  if (standK > 0) { const rr = Math.round(bodyRow), sz = standZ(rr); prof(rr * ROW, _pf); const sy = _pf.y + 0.1 + C.legLen * 0.95 + ledgeDY(rr, C.u + latAt(C, rr), sz); hips.y = lerp(hips.y, sy, standK); hips.z = lerp(hips.z, sz + 0.03 + (C.walk || 0), standK); } else keepOff(hips, KEEP_H);
  // basis: X = his left (+X), Y = up the wall, Z = into the wall
  prof(fh + 0.45, _pf); _m.makeBasis(_v1.set(1, 0, 0), _v2.set(0, _pf.ty, _pf.tz), _v3.set(0, -_pf.ny, -_pf.nz)); _qc.setFromRotationMatrix(_m);
  _qs.identity(); R.quaternion.copy(_qc).slerp(_qs, standK);
  if (C.sway) R.quaternion.multiply(_q.setFromAxisAngle(_v1.set(0, 0, 1), C.sway));
  if (N) { const a = NATK * (1 - standK); R.quaternion.multiply(_q.setFromAxisAngle(_v1.set(0, 0, 1), N.rz * a)).multiply(_q.setFromAxisAngle(_v1.set(0, 1, 0), N.ry * a)).multiply(_q.setFromAxisAngle(_v1.set(1, 0, 0), N.rx * a)); }
  R.position.copy(hips).sub(_tmp.copy(C.hipsLocal).applyQuaternion(R.quaternion));
  if (C.mixer) { clipPick(C); C.mixer.update(dt); clipKeep(C); C.B.hips.position.copy(C.hipsRest); C.root.updateMatrixWorld(true); } else for (const [b, q] of C.rest) b.quaternion.copy(q);
  R.updateMatrixWorld(true);
  // lean the chest in, the head up to look at the next holds
  const B = C.B; _v1.set(1, 0, 0).applyQuaternion(R.quaternion);
  const lk = C.mixer ? 0.4 : 1;   // (the clips lean and look by themselves)
  if (B.spine) rotWorld(B.spine, _q.setFromAxisAngle(_v1, 0.14 * (1 - standK) * lk));
  if (B.head) rotWorld(B.head, _q.setFromAxisAngle(_v1, -0.35 * (1 - standK) * lk));
  if (N && B.spine) { rotWorld(B.spine, _q.setFromAxisAngle(_v3.set(0, 0, 1).applyQuaternion(R.quaternion), N.rz * 0.6 * (1 - standK))); rotWorld(B.spine, _q.setFromAxisAngle(_v3.set(0, 1, 0).applyQuaternion(R.quaternion), N.ry * 0.7 * (1 - standK))); }
  if (RCH && B.head) { rotWorld(B.head, _q.setFromAxisAngle(_v3.set(0, 0, 1).applyQuaternion(R.quaternion), (N.hl - N.rz * 0.6) * (1 - standK))); rotWorld(B.head, _q.setFromAxisAngle(_v3.set(0, 1, 0).applyQuaternion(R.quaternion), (N.hy || 0) * (1 - standK))); }
  else if (N && B.head) rotWorld(B.head, _q.setFromAxisAngle(_v3.set(0, 0, 1).applyQuaternion(R.quaternion), -N.rz * 1.2 * (1 - standK)));   // (the head stays level)
  if (N && N.sk > 0 && standK < 0.5) { const i = N.si, k = sstep(0, 1, N.sk), sh = B[i ? 'armR' : 'armL'].getWorldPosition(_v2), f = Math.sin(N.hs * 38) * 0.035 * sstep(0.6, 1, k); _v3.set(sh.x + SIDE[i] * 0.3 * C.armLen + f, sh.y - 0.82 * C.armLen + Math.abs(f), sh.z + 0.28 * C.armLen * _pf.nz); const a = _st[i].copy(T[i].p); T[i].p.lerp(_v3, k); T[i].p.x += SIDE[i] * 0.75 * C.armLen * Math.sin(Math.PI * k); T[i].p.z += _pf.nz * 0.45 * C.armLen * Math.sin(Math.PI * k); FLY[i] = Math.max(FLY[i], k); void a; }
  // reach: if a hand or foot on a hold can't get there, the body moves toward it (the hands and feet always touch the holds); one in mid-swing pulls less, so it can't drag the others off theirs
  const pg = NAT && C.st === 'mantle' ? 1 - sstep(0.36, 0.72, p) : 1; if (pg < 1) PG0.copy(R.position);
  for (let it = 0; it < 6; it++) { _v3.set(0, 0, 0); let n = 0;
    const chk = (bone, t, L, i) => { const wt = (1 - 0.9 * FLY[i]) * sstep(0.25, 0.75, t.w) * (i < 2 ? 3 * (MATCH ? 1 - standK : 1) : 1);   // (v176: still standing, the hands reach without hauling him up off his feet)   // (hands first: after a leap to a side jug the feet hang short a moment, the hands never float beside the jug)
      if (wt < 0.01) return; bone.getWorldPosition(_v2); const d = _v2.distanceTo(t.p), ex = d - L * 0.985; if (ex > 0) { _v3.addScaledVector(_v2.subVectors(t.p, _v2).normalize(), ex * wt); n += wt; } };
    const La = C.armLen * (RCH ? C.ikb[0].amax || AST : 1), Ll = C.legLen * (RCH ? LST : 1); chk(B.armL, T[0], La, 0); chk(B.armR, T[1], La, 1); chk(B.legL, T[2], Ll, 2); chk(B.legR, T[3], Ll, 3);
    if (!n) break; R.position.add(_v3.multiplyScalar(1 / (NAT ? Math.max(1, n) : n))); R.updateMatrixWorld(true); }
  if (pg < 1) { R.position.lerp(PG0, 1 - pg); R.updateMatrixWorld(true); }
  // (v176 deep walls: the reach pulls him toward grips that sit back in the rock: the pelvis and chest stay KEEP_B off the rock in front of them, the reach gives way)
  if (SEAT && WD && standK < 1) { let mx = 0; for (const b of KEEP_CH ? [B.hips, B.spine] : [B.hips]) { if (!b) continue; b.getWorldPosition(_v2); _v1.copy(_v2); keepOff(_v1, KEEP_B); mx = Math.max(mx, _v1.distanceTo(_v2)); if (mx === _v1.distanceTo(_v2) && mx > 0) _v3.subVectors(_v1, _v2); }
    if (mx > 0) { R.position.add(_v3.multiplyScalar(1 - standK)); R.updateMatrixWorld(true); } }
  // the poles: elbows down and out, knees out and toward the wall
  const up = _v1.set(0, 1, 0).applyQuaternion(R.quaternion), lf = _v2.set(1, 0, 0).applyQuaternion(R.quaternion), fw = _v3.set(0, 0, 1).applyQuaternion(R.quaternion);
  const pl = PL;
  const pole = (o, bone, s, kU, kS, kF) => { bone.getWorldPosition(o); return o.addScaledVector(up, kU).addScaledVector(lf, s * kS).addScaledVector(fw, kF); };
  pole(pl[0], B.armL, 1, -0.5, 0.45, -0.25); pole(pl[1], B.armR, -1, -0.5, 0.45, -0.25);
  if (standK > 0.5) { pole(pl[2], B.legL, 1, -0.2, 0.15, 0.6); pole(pl[3], B.legR, -1, -0.2, 0.15, 0.6); } else if (LEGK && RCH) { const ic = C.gearOn ? 1 : 0, kU = 0.4, kS = ic ? 0.35 : 0.5, kF = ic ? 0.8 : 0.55; pole(pl[2], B.legL, 1, kU, kS, kF); pole(pl[3], B.legR, -1, kU, kS, kF); }   // (the kneecap out, up and toward the wall, also when the foot is high beside him: it never turns to the camera)
  else if (NAT) { pole(pl[2], B.legL, 1, 0.12, 0.8, 0.12); pole(pl[3], B.legR, -1, 0.12, 0.8, 0.12); }
  else { pole(pl[2], B.legL, 1, -0.1, 0.5, 0.35); pole(pl[3], B.legR, -1, -0.1, 0.5, 0.35); }
  if (MATCH && C.ikb) for (let i = 0; i < 4; i++) { let tp = T[i].p;
    if (FK[i] > 0) { const K = C.ikb[i], s = FK[i], S0 = K.a.getWorldPosition(_v1), a = _v2.copy(FA[i]).sub(S0), b = _v3.copy(FB[i]).sub(S0), la = a.length(), lb = b.length(), L = (i < 2 ? C.armLen * (RCH ? C.ikb[0].amax || AST : 1) : C.legLen);
      a.multiplyScalar(1 / Math.max(1e-4, la)); b.multiplyScalar(1 / Math.max(1e-4, lb)); const out = _v4.set(0, 0, -1).applyQuaternion(R.quaternion), m = _v5.copy(a).add(b).addScaledVector(out, i < 2 ? 1.1 : NAT && C.st === 'move' ? 0.42 : 0.8).normalize();
      const u = (1 - s) * (1 - s), v = 2 * s * (1 - s) * 1.15, z = s * s; tp = (FLT || (FLT = new THREE.Vector3())).set(a.x * u + m.x * v + b.x * z, a.y * u + m.y * v + b.y * z, a.z * u + m.z * v + b.z * z).normalize()
        .multiplyScalar(Math.min(L, lerp(la, lb, s) + Math.max(0, 0.72 * L - lerp(la, lb, s)) * Math.sin(Math.PI * s))).add(S0); }   /* (kept out from the joint mid-way, exactly the hold at both ends) */
    if (NAT && i > 1 && (C.st === 'move' || C.st === 'dyno' || C.st === 'mantle' && standK < 1)) { const my = C.ikb[i].a.getWorldPosition(_v1).y - (RCH ? 0.15 : 0.36) * C.legLen; if (tp.y > my) { if (tp !== FLT) tp = (FLT || (FLT = new THREE.Vector3())).copy(tp); tp.y = my; } }
    ikB(C.ikb[i], tp, pl[i], T[i].w, dt); }
  else { ik2(B.armL, B.foreL, B.handL, T[0].p, pl[0], T[0].w); ik2(B.armR, B.foreR, B.handR, T[1].p, pl[1], T[1].w);
    ik2(B.legL, B.kneeL, B.footL, T[2].p, pl[2], T[2].w); ik2(B.legR, B.kneeR, B.footR, T[3].p, pl[3], T[3].w); }
  // the hands over the holds (fingers up the wall and in), the toes into the wall (flat when standing)
  prof(fh + 1, _pf); const hd = HD.set(0, _pf.ty * 0.85 - _pf.ny * 0.3, _pf.tz * 0.85 - _pf.nz * 0.3).normalize();
  if (C.gearOn && C.axeL) {   // (the axes: the shaft up the wall and into it, the pick toward the ice)
    prof(fh + 1.2, _pf); { const a = RCH && ICEK ? 0.95 : 0.85, b = RCH && ICEK ? 0.3 : 0.53; AX.set(0, _pf.ty * a - _pf.ny * b, _pf.tz * a - _pf.nz * b).normalize(); } AXI.set(0, -_pf.ny, -_pf.nz);
    for (let i = 0; i < 2; i++) { if (T[i].w <= 0.3) continue; const bk = RCH ? AXB[i] : 0, d = bk > 0 ? _v5.copy(AX).applyAxisAngle(FL.set(1, 0, 0), -bk * 1.25).applyAxisAngle(FL.set(0, 0, 1), -SIDE[i] * bk * 0.35) : AX; aimAxe(i ? B.handR : B.handL, i ? C.axeR : C.axeL, d, bk > 0 ? FL.copy(AXI).applyAxisAngle(_v1.set(1, 0, 0), -bk * 1.25) : AXI); }
  } else if (MATCH && C.ikb) { for (let i = 0; i < 2; i++) { const K = C.ikb[i]; if (K.lc && T[i].w > 0.3) boneTo(K.c, K.lc, hd, K.Hc, Math.min(1, (T[i].w - 0.3) * 3) * (RCH ? 1 - LOOSE[i] : 1)); } }   // (a loose hand hangs on from its arm)   // (v176: the hand's whole turn: fingers up over the hold, its roll from the elbow's hinge (no flip))
  else { if (B.midL && T[0].w > 0.3) aim(B.handL, B.midL, hd); if (B.midR && T[1].w > 0.3) aim(B.handR, B.midR, hd); }
  prof(fh, _pf); const td = TD.set(0, -_pf.ny * 0.85 - _pf.ty * 0.3, -_pf.nz * 0.85 - _pf.tz * 0.3).normalize(); if (NAT && !C.gearOn) td.set(0, -_pf.ny * 0.87 + _pf.ty * 0.49, -_pf.nz * 0.87 + _pf.tz * 0.49); td.lerp(FL.set(0, -0.05, 1).normalize(), standK).normalize();
  if (MATCH && C.ikb) { for (let i = 2; i < 4; i++) { const K = C.ikb[i]; if (K.lc && T[i].w > 0.3) boneTo(K.c, K.lc, td, K.Hc, Math.min(1, (T[i].w - 0.3) * 3)); if (LEGK && RCH) ankleCap(K); } }
  else { if (B.toeL && T[2].w > 0.3) aim(B.footL, B.toeL, td); if (B.toeR && T[3].w > 0.3) aim(B.footR, B.toeR, td); }
  if (NAT && C.shoe && standK < 0.01 && (C.st === 'idle' || C.st === 'move')) footFit(C, T, dt);
  C.bodyH = fh + 0.45; if (C.mixer) clipMark(C); if (C.mv) { mvBlend(C, dt, 0.2); C.mv.shown = false; }
  void dt; void E;
}
// three.js writes a bone from the clips only when the clip value changes; when a clip holds still (a held frame, a steady pose), put that value back
// before the IK, or the look-up and reach turns pile up frame after frame and the head spins round
function clipKeep(C) {
  if (!C.keep) C.keep = [...new Set(Object.values(C.B))].filter((b) => b && b.isBone).map((b) => ({ b, clip: b.quaternion.clone(), wrote: null }));
  for (const k of C.keep) { if (k.wrote && k.b.quaternion.equals(k.wrote)) k.b.quaternion.copy(k.clip); else k.clip.copy(k.b.quaternion); }
}
function clipMark(C) { for (const k of C.keep || []) (k.wrote || (k.wrote = k.b.quaternion.clone())).copy(k.b.quaternion); }

// which clip goes with what he is doing (scrubbed by the move's progress, or looping), faded over 0.2 s
function clipSet(C, n, t) {
  const A = C.acts[n]; if (!A) return;
  if (C.curA !== A) { const prev = C.curA; A.reset(); A.setEffectiveWeight(1); A.play(); if (prev) A.crossFadeFrom(prev, 0.2, false); C.curA = A; C.curN = n; }
  if (t != null) { A.timeScale = 0; A.time = cl(t, 0, 0.999) * A.getClip().duration; } else A.timeScale = 1;
}
function clipPick(C) {
  const st = C.st, p = C.p, ice = C.gearOn && axeRow(C, C.hr);
  if (RCH && /^(move|dyno|idle|shake)$/.test(st)) return clipSet(C, 'idle_hang', 0);   // (a quiet base for the fingers: the keys move the body)
  if (st === 'move') { if (!ice) { const v = C === S.me || C === S.friend ? 2 : (C.hr + C.lane) % 3;   // (the rivals mix in B3's reach clips, so they don't climb in step)
      return v === 2 || !C.acts.reach_left ? clipSet(C, 'climb_loop', ((SP === 2 ? (C.hr >> 1) % 2 : C.hr % 2) + p) * 0.5)   /* (v176: 2-row moves alternate the loop's halves: it no longer jumps back to its start at every move) */ : clipSet(C, v ? 'reach_right' : 'reach_left', p); }   // (on ice: kick the crampons in, then swing an axe)
    return p < 0.5 && C.acts.ice_kick_step ? clipSet(C, 'ice_kick_step', p * 2) : clipSet(C, C.hr % 2 ? 'ice_swing_left' : 'ice_swing_right', C.acts.ice_kick_step ? (p - 0.5) * 2 : p); }
  if (st === 'dyno') return clipSet(C, 'dyno', p);
  if (st === 'mantle') return clipSet(C, 'pull_over_ledge', p);
  if (st === 'grab') return clipSet(C, 'reach_up', p);
  if (st === 'slip') return p < 0.4 ? clipSet(C, 'slip', p / 0.4) : clipSet(C, 'catch', (p - 0.4) / 0.6);
  if (st === 'slide') return clipSet(C, 'slide_down', p);
  if (st === 'shake') return clipSet(C, 'shake_arm', p);
  if (st === 'fall') return p < 0.5 ? clipSet(C, 'slip', p / 0.5) : clipSet(C, 'catch', (p - 0.5) / 0.5);
  if (st === 'lower') return clipSet(C, 'wind_brace', null);
  if (st === 'summit') return clipSet(C, (C.walk || 0) < (winClip(C) ? WIN_W - 0.01 : 1.55) ? 'summit_walk' : 'cheer_summit', null);
  if (st === 'stand') return clipSet(C, 'ledge_idle', null);
  if (C.restT < 0.35 && /climb_loop|ice_swing|reach_|ice_kick/.test(C.curN || '')) return;   // (between two quick moves: hold the last frame)
  if (C.restT > 4 && C.restT < 5.5) return clipSet(C, 'look_down', (C.restT - 4) / 1.5);   // (waiting a while: a look down the drop)
  return clipSet(C, S.wind > 0.45 ? 'wind_sway' : 'idle_hang', null);
}

// ---------- the climbing: moves, the queue (taps), the questions, the gusts ----------
function startMove(C, st, dur) { C.st = st; C.p = 0; C.dur = dur; C.liPrev = 0; }
function stepClimber(E, C, dt) {
  if (C.st === 'stand' || C.st === 'idle') C.restT += dt;
  if (C.slowT > 0) { C.slowT -= dt; return; }
  if (['move', 'dyno', 'gap', 'brace', 'slip', 'slide', 'mantle', 'grab', 'shake', 'fall', 'lower'].includes(C.st)) {
    C.p += dt / C.dur; if (C.p < 1) return;
    const was = C.st; C.p = 0; C.restT = 0;
    if (was === 'fall') { startMove(C, 'lower', Math.max(1.4, (C.fall.from - FALL_DROP - C.fall.to) * ROW / 4.5) + (C.mv && fallClips(C) ? FALL_LAND : 0)); return; }   // (lowered at 4.5 m a second)
    if (was === 'lower') { C.hr = C.fall.to; C.fall = null; C.st = 'stand'; C.standT = 1.1; if (C === S.me) landed(E); return; }
    if (was === 'mantle') { C.st = 'stand'; C.standT = C.hr === TOPR ? 99 : 0.6; return; }
    if (was === 'grab') { C.st = 'idle'; C.hr += GR; return; }
    if (was === 'slip' && C.shakeI != null) { startMove(C, 'shake', 0.85); return; }
    if (was === 'shake') C.shakeI = null;   // (a wrong answer costs the shake as well)
    C.st = 'idle'; return;
  }
}
// (v177, Michal: "when you answer earlier, the foxino or any other character climbs faster". A right answer sets the climber's pace till the next
//  answer: x1.6 inside the first fifth of QB_T seconds, falling to x1.0 at QB_T; a wrong one, x1.0. Taps still give the fast move; no 2-row move
//  is shorter than 0.5 s. A quick climber kicks up a little chalk with each boosted move. Rivals: from their own reading time; the friend: their own, sent)
const QB_T = +(Q.get('qbt') ?? 7), QB_MAX = +(Q.get('qbmax') ?? 1.6), QB_MIN_DUR = 0.5, qBoost = (a) => 1 + (QB_MAX - 1) * cl((QB_T - a) / (QB_T * 0.8), 0, 1);
let _E = null;
function qbSet(C, q) { if (q.bset || !q.r) return; q.bset = true; const r = q.r, ok = !!(r.ok && !r.skipped); C.boost = ok ? qBoost(r.secs ?? 99) : 1; q.boost = C.boost; }
function climbPuff(C) { if (!_E || !_E.spray || (C.boost || 1) < 1.15 || !C.root.visible) return; for (const n of ['footL', 'footR']) { const b = C.B[n]; if (b) _E.spray.emit(b.getWorldPosition(_v4), 4, 0, -0.5, 0, 0.4, 0.05); } }
function wantMove(C) { return C.st === 'idle' && C.hr <= TOPR; }   // (can he climb one more row now? at the top row: the pull onto the summit)
const paceOf = (C) => (C === S.me && S.rush ? Math.max(S.rush, C.boost || 1) : C.boost || 1);   // (nothing to read till he is past the next moment: he hurries)
// (quick: one big jump over two holds in the time of two moves, instead of two hasty ones: never over a ledge, a stop, a moment, bare rock, and not on the ice)
const BOUND = 1.45, canBound = (C, stop) => { const r = C.hr, a = r + SP, b = a + SP; if (!MV || !C.mv || !C.mv.leap || C.gearOn || paceOf(C) < BOUND || b > stop || b >= TOPR || secOf(b) >= 3) return false; for (let k = r; k <= b; k++) if (isLedge(k) && k > 0 || k > r && WD.bare(C, k)) return false; return !(C === S.me && ACT.over(r, b)); };
function doMove(C, fast) {
  if (isLedge(C.hr) && C.hr > 0) { startMove(C, 'mantle', 1.3); return; }
  { const g = C === S.me && ACT.gapAt(C.hr); if (g) { ACT.leap(C, g); return; } }   // (rock without holds: the leap, the rope)
  if (C.hr + SP > TOPR) return;
  const rest = AUTO_W / paceOf(C); let d = moveDur(C, fast); C.nr = SP; if (canBound(C, S.qi < NQ ? myStop(S.qi) : 1e9)) { C.nr = 2 * SP; const f2 = S.taps > 0; d += f2 ? moveDur(C, true) : moveDur(C, false) + rest; S.taps = Math.max(0, S.taps - SP); }
  C.hr += C.nr; startMove(C, 'move', d); C.cyc = d + (S.taps > 0 ? 0.02 : rest); climbPuff(C);   // (cyc: the time up to the next move: his body uses all of it)
}
function moveDur(C, fast) { return Math.max(SP === 2 ? (C === S.me && S.rush > 1.7 ? 0.43 : QB_MIN_DUR) : QB_MIN_DUR / 2, (SP === 2 ? (fast ? 0.64 : 0.85) : fast ? 0.32 : 0.6) / paceOf(C));   // (spaced: two rows a move, the same pace; v177: a quick answer's pace)
}

// ---------- the world: B3's tiles over the routes, a wall made here round them ----------
let _wc1 = null, _wc2 = null;
// the ice tiles: B3's see-through shell over its blue core; B3's ledges on every section's step (rock, rock, ice with its icicles over the overhang, snow, snow)
// (the ledges' rock with a little light of its own: its underside faces the dark ground light and went navy)
// the snow lip stood 0.65 m out over the wall, a metre deep: every climber went through it (he was gone for a second). It is a thin cornice now: what
// stands out in front of LIPZ is pressed back to LIPK of its depth, so hands, body and knees pass in front of it (&lip=0: as it was)
const LIPK = +(Q.get('lip') === '0' ? 1 : Q.get('lipk') ?? 0.1);
// the holds: B3's jug, edge and sloper (grey boxes before they load), one instanced mesh each, only those the camera sees; local z = out of the rock
const HMAX = 220, HLOD = +(Q.get('hlod') ?? 4.5);   // (?hlod=0: every hold at full detail)
function buildHolds(E) {
  const geos = KIT.holds.length ? KIT.holds : [0, 1, 2].map(() => { const g = new THREE.SphereGeometry(1, 6, 3); g.scale(0.085, 0.06, 0.07); g.translate(0, 0, 0.03); return g; });
  const vc = !!KIT.holds.length;   // (B3's holds carry their chalk as vertex colours)
  const HM = TOON && vc ? (KIT.holdLP ? new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: !CANYON, emissive: CANYON ? +(Q.get('hlift') ?? (MONO ? 0x4c525a : 0x262c34)) : 0 })   /* (canyon: a cool lift: B1's pale stone stays grey on the orange rock, not beige) */ : holdToon()) : null; S.HM = HM; S.holdIMs = geos.map((g) => { const IM = new THREE.InstancedMesh(g, HM || new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: KIT.holdRough ?? 0.7, vertexColors: vc }), HMAX); IM.instanceMatrix.setUsage(THREE.DynamicDrawUsage); IM.setColorAt(0, new THREE.Color(1, 1, 1));
    IM.userData.noCast = true; IM.frustumCulled = false; IM.receiveShadow = true; E.scene.add(IM); return IM; });
  // (BUG 229: the far holds, past HLOD m from the camera (12-30 px wide on screen), as B1's shapes thinned to ~120 triangles (of 284): the landscape camera sees ~55 holds)
  S.holdLo = HLOD > 0 && KIT.holdsLo.length === geos.length ? KIT.holdsLo.map((g, t) => { const IM = new THREE.InstancedMesh(g, S.holdIMs[t].material, HMAX); IM.instanceMatrix.setUsage(THREE.DynamicDrawUsage); IM.setColorAt(0, new THREE.Color(1, 1, 1));
    IM.count = 0; IM.userData.noCast = true; IM.frustumCulled = false; IM.receiveShadow = true; E.scene.add(IM); return IM; }) : null;
  const jg = KIT.answer || geos[0].clone().scale(1.5, 1.5, 1.5);   // (a route jug: the answer hold where a right answer's leap landed, both hands on it)
  S.jugIM = new THREE.InstancedMesh(jg, HM || new THREE.MeshStandardMaterial({ color: KIT.answer ? 0xffffff : 0xffb347, roughness: KIT.holdRough ?? 0.6, vertexColors: vc }), 40); S.jugIM.instanceMatrix.setUsage(THREE.DynamicDrawUsage); S.jugIM.userData.noCast = true; S.jugIM.frustumCulled = false; E.scene.add(S.jugIM);
  // the three answer holds: B3's jug, twice as big, one colour each with a soft glow
  const ag = KIT.answer || geos[0].clone().scale(2, 2, 2);
  ag.computeBoundingBox(); const bb = ag.boundingBox; S.agBB = bb; const rs = 1.5 * Math.max(bb.max.x - bb.min.x, bb.max.y - bb.min.y), ringM = new THREE.MeshBasicMaterial({ map: glowTex(), color: 0xffd23c, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const RM = KIT.ring && TOON ? new THREE.MeshBasicMaterial({ color: 0xffd23a }) : null; S.ringM2 = RM;
  const PM = CANYON && KIT.holdLP && HM ? HM.clone() : null; if (PM) { PM.emissive.setHex(+(Q.get('plift') ?? 0x8a9ca6)); PM.color.setHex(+(Q.get('pcol') ?? 0xffffff)); }   // (canyon: the answer slabs' cream face stays bright under the warm sun (it went tan), the words keep their contrast)
  // (v176, T1 nit: two sets, used in turn: the next question's slabs come up while the last one's still fade)
  S.jugAll = [0, 1, 2, 3, 4, 5].map((k6) => { const k = k6 % 3, m = new THREE.Mesh(ag, PM || HM || new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35, vertexColors: vc, emissive: 0xffc93a, emissiveIntensity: 0.08 }));
    const ring = RM ? new THREE.Mesh(KIT.ring, RM) : new THREE.Mesh(new THREE.PlaneGeometry(rs, rs), ringM); if (RM) { m.add(ring); m.userData.ring = ring; ring.userData.noCast = true; m.visible = false; m.userData.noCast = true; m.userData.k = k; E.scene.add(m); return m; } ring.position.set((bb.max.x + bb.min.x) / 2, (bb.max.y + bb.min.y) / 2, 0.012); ring.renderOrder = 2; ring.userData.noCast = true; m.add(ring); m.userData.ring = ring;
    m.visible = false; m.userData.noCast = true; m.userData.k = k; E.scene.add(m); return m; });
  S.jugSets = [S.jugAll.slice(0, 3), S.jugAll.slice(3)]; S.jugs = S.jugSets[0]; iceJugs(E, ag);
  S.ringM = ringM;
  if (KIT.holdLP) { S.holdIMs.forEach((IM, t) => shadowTwin(IM, octOf(geos[t]))); if (S.holdLo) S.holdLo.forEach((IM, t) => shadowTwin(IM, octOf(geos[t]))); shadowTwin(S.jugIM, octOf(jg)); for (const m of S.jugAll) m.userData.lpCast = true; }
  S.frus = new THREE.Frustum(); S.sph = new THREE.Sphere(new THREE.Vector3(), 0.35); S.pm = new THREE.Matrix4();
}
// (the low-poly look's shadows, cheap: a hold casts through a twin of 8 triangles, an octahedron its size, on the same instances; the climbers through
//  a dozen 24-triangle posts on their bones (Foxino's own 25k never go to the shadow pass). The twins draw nothing in the picture: only in the sun's pass)
let _twM = null;
function shadowTwin(src, geo, n = 0) { _twM = _twM || new THREE.MeshBasicMaterial(); const tw = new THREE.InstancedMesh(geo, _twM, n || src.instanceMatrix.count); if (src) tw.instanceMatrix = src.instanceMatrix;
  tw.castShadow = true; tw.receiveShadow = false; tw.frustumCulled = false; tw.userData.lpCast = true; tw.userData.twin = true; tw.userData.n = 0;
  tw.onBeforeShadow = () => { tw.count = src ? src.count : tw.userData.n; }; tw.onBeforeRender = () => { tw.count = 0; }; if (src) src.add(tw); return tw; }
function octOf(g, k = 0.8) { g.computeBoundingBox(); const b = g.boundingBox, c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3()).multiplyScalar(k / 2); const o = new THREE.OctahedronGeometry(1, 0); o.scale(s.x, s.y, s.z); o.translate(c.x, c.y, c.z); return o; }
const CSEG = [['hips', 'chest', 0.13], ['chest', 'head', 0.1], ['head', null, 0.13], ['armL', 'foreL', 0.05], ['foreL', 'handL', 0.045], ['armR', 'foreR', 0.05], ['foreR', 'handR', 0.045], ['legL', 'kneeL', 0.07], ['kneeL', 'footL', 0.055], ['footL', 'toeL', 0.045], ['legR', 'kneeR', 0.07], ['kneeR', 'footR', 0.055], ['footR', 'toeR', 0.045]];
function buildClimbShadow(E, list) { const g = new THREE.CylinderGeometry(1, 1, 1, 6, 1); const tw = shadowTwin(null, g, CSEG.length * list.length); tw.instanceMatrix.setUsage(THREE.DynamicDrawUsage); E.scene.add(tw); S.cShadow = { tw, list };
  [_ca, _cb, _cd, _cs] = [0, 0, 0, 0].map(() => new THREE.Vector3()); _cq = new THREE.Quaternion(); _cm = new THREE.Matrix4(); _cy = new THREE.Vector3(0, 1, 0); }
let _ca, _cb, _cd, _cq, _cs, _cm, _cy;   // (made with the twins: THREE is in only once the engine has loaded it)
function climbShadowTick() { const X = S.cShadow; if (!X) return; let n = 0;
  for (const C of X.list) { if (!C || !C.root.visible || !C.sc.visible || (C === S.friend && S.fLost)) continue; const B = C.B;
    for (const [a, b, r] of CSEG) { if (!B[a]) continue; _ca.setFromMatrixPosition(B[a].matrixWorld);
      if (b) { if (!B[b]) continue; _cb.setFromMatrixPosition(B[b].matrixWorld); } else { _cd.setFromMatrixPosition(B.chest.matrixWorld); _cb.copy(_ca).sub(_cd).normalize().multiplyScalar(0.3).add(_ca); }
      _cd.subVectors(_cb, _ca); const L = _cd.length(); if (L < 1e-4) continue; _cq.setFromUnitVectors(_cy, _cd.multiplyScalar(1 / L)); _cm.compose(_ca.add(_cb).multiplyScalar(0.5), _cq, _cs.set(r, L, r)); X.tw.setMatrixAt(n++, _cm); } }
  X.tw.userData.n = n; X.tw.instanceMatrix.needsUpdate = true; }
// the light of the low-poly look: only the chosen ones cast (the climbers' and holds' twins, the answer jugs, the ledges' slabs, the summit's rocks and podium),
// the climbers take no shadow (their posts would mark them from inside)
function lpLight(E, list) { E.scene.traverse((o) => { if (o.isMesh) { const c = !!o.userData.lpCast; o.castShadow = c; o.userData.noCast = !c; } });
  for (const C of list) if (C) C.root.traverse((o) => { if (o.isMesh) o.receiveShadow = false; });
  if (E.sun) { E.sun.castShadow = true; E.sun.shadow.bias = -0.0005; E.sun.shadow.normalBias = 0.04; if (CANYON) E.sun.shadow.radius = +(Q.get('srad') ?? 7); } }   // (canyon: soft edges)
// a soft glow ring (additive): clear in the middle, where the hold sits
function glowTex() { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 26, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,0.9)'); g.addColorStop(0.68, 'rgba(255,255,255,0.45)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
// the tiles' detail by distance: full within 8.5 m of the camera, every 2nd line to 15 m, every 4th beyond
// (one level for a whole row of tiles, from the camera straight across to that row: no steps between two tiles side by side; the coarsest only past 20 m)
const TLOD = +(Q.get('tlod') ?? 1), TMIN = Q.get('tmin');   // (test: tmin=0 drops the outer columns' minimum level, tmin=1 caps it at 1, tmin=u the old even coarsening)   // (test: the tiles' detail distances × this)
// a hold's turn: local x along -X, y up the wall, z out of it
function holdQuat(h, q) { prof(h, _pf); _m.makeBasis(_v3.set(-1, 0, 0), _v4.set(0, _pf.ty, _pf.tz), _tmp.set(0, _pf.ny, _pf.nz)); return q.setFromRotationMatrix(_m); }
const HCOL = [0xffffff, 0xffffff, 0xffffff, 0xffffff, 0xffffff];   // (the jungle holds carry their own white and blue)
let _hc = null;
function drawHolds(E) {
  const IMs = S.holdIMs, JM = S.jugIM, cnt = IMs.map(() => 0), LO = S.holdLo, cntL = IMs.map(() => 0), cp = E.camera.position, d2 = (HLOD * cl(innerHeight / 390, 1, 1.25)) ** 2; let nj = 0;   /* (a tall window shows a hold bigger: its thin holds start further out, up to 5.6 m; v173's camera is ~9 m out, so nearly all are thin) */ const v = _v1, M = _m, q = _q, s = _v2, col = _hc || (_hc = new THREE.Color()), F = S.frus, cam = E.camera;
  cam.updateMatrixWorld(); F.setFromProjectionMatrix(S.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
  const vr = S.me.fall ? Math.round(S.me.bodyH / ROW) + FR : S.me.hr, r0 = Math.floor(vr) - (S.phase === 'summit' ? 9 : 22), r1 = Math.floor(vr) + 26;   // (on the rope: round where he is now)   // (at the summit the camera looks up at the top: the holds far below are a few pixels)
  // (v176, T1 bug 2: a rival or the friend far over or under him (after his fall) holds on: the rows round each one are drawn too)
  for (const C of S.all) { if (!C.root.visible) continue; const ch = C === S.me ? null : Math.round(C.fall ? C.bodyH / ROW + FR : C.hr), a = ch - 10, b = ch + 14;
    const RR = ch == null || (a >= r0 && b <= r1) ? [[r0, r1]] : a > r1 + 1 || b < r0 - 1 ? [[r0, r1], [a, b]] : [[Math.min(r0, a), Math.max(r1, b)]];
    for (const [ra, rb] of RR) for (let r = Math.max(1, ra); r <= Math.min(TOPR - 1, rb); r++) {
    if (isLedge(r) || WD.bare(C, r)) continue;
    if (C.hidden && r > C.hidden[0] && r <= C.hidden[1]) continue;
    if (C.hidOld && r > C.hidOld[0] && r <= C.hidOld[1] && !C.jugs.has(r)) continue;
    if (C.jugs.has(r)) { if (nj >= 40) continue; holdPos(C, r, 0, v, 0); S.sph.center.copy(v); if (!F.intersectsSphere(S.sph)) continue; holdQuat(r * ROW, q); M.compose(v, q, s.set(RCH ? Math.max(1.6, (C.jugX + 0.03) / 0.267) : 1, 1, 1)); JM.setMatrixAt(nj++, M); continue; }
    if (axeRow(C, r) || RCH && WORLDS && C.axeL && r > 3 * SEC_R && r < TOPR && !C.jugs.has(r)) continue;   // (the ice: no holds, the axes go in anywhere)
    let qd = false;
    for (const side of [1, -1]) { if (!onRow(r, side) && !restRow(C, r)) continue; const t = HT(C.lane, r, side); if (cnt[t] >= HMAX) continue; holdPos(C, r, side, v, 0); S.sph.center.copy(v); if (!F.intersectsSphere(S.sph)) continue;
      if (!qd) { holdQuat(r * ROW, q); qd = true; }
      const k = HS * (0.9 + 0.2 * hh(r * 1.7 + side + C.lane * 5)); M.compose(v, q, s.set(t === 3 ? k * 1.3 : k, k * (0.92 + 0.16 * hh(r + side * 3)) * (t === 3 ? 1.22 : 1), k));   // (the pinch a little bigger: a glove hid all of it, and he seemed to hold on to nothing)
      const far = LO && v.distanceToSquared(cp) > d2, IM = far ? LO[t] : IMs[t], ct = far ? cntL : cnt; if (ct[t] >= HMAX) continue; IM.setMatrixAt(ct[t], M);
      col.setHex(WD.W.hold && WD.W.hold(C.lane, r) || (SUMMIT ? SC_INK[C.lane | 0] : CANYON && KIT.holdLP ? 0xffffff : HCOL[secOf(r)])).multiplyScalar(((CANYON && KIT.holdLP ? 0.92 : 0.85) + (CANYON && KIT.holdLP ? 0.08 : 0.2) * hh(r * 3.3 + side)) * (CANYON && KIT.holdLP ? HMUL : 1)); if (CREW) { const g = CREW_H[C.lane]; col.r *= g[0]; col.g *= g[1]; col.b *= g[2]; }   /* (canyon: B1's own pale stone, no zone tint) */ IM.setColorAt(ct[t], col); ct[t]++; }
  } }
  for (let t = 0; t < IMs.length; t++) for (const [IM, c] of [[IMs[t], cnt[t]], ...(LO ? [[LO[t], cntL[t]]] : [])]) { IM.count = c; IM.instanceMatrix.needsUpdate = true; if (IM.instanceColor) IM.instanceColor.needsUpdate = true; }
  JM.count = nj; JM.instanceMatrix.needsUpdate = true;
}
// ---------- the sounds (WebAudio, made here like the other sports' sounds; asleep until the first tap, silent when muted) ----------
// the wind: a hiss and a low roar that grow with the wind value, swelling now and then, loudest in a gust; the ice: chips and a creak
let AC = null; const SND = { ok: false };
function sndInit() {
  try { if (!AC) AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; } if (SND.ok) return; const A = AC; SND.ok = true;
  const n = A.sampleRate * 2, wb = A.createBuffer(1, n, A.sampleRate), wd = wb.getChannelData(0), bb = A.createBuffer(1, n, A.sampleRate), bd = bb.getChannelData(0); let br = 0;
  for (let i = 0; i < n; i++) { wd[i] = Math.random() * 2 - 1; br = (br + 0.02 * wd[i]) / 1.02; bd[i] = br * 3.5; } SND.white = wb;
  SND.master = A.createGain(); SND.master.gain.value = 0; SND.master.connect(A.destination);
  const loop = (buf, type, f, q) => { const src = A.createBufferSource(); src.buffer = buf; src.loop = true; const fl = A.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = A.createGain(); g.gain.value = 0; src.connect(fl).connect(g).connect(SND.master); src.start(0, Math.random() * 1.5); return { fl, g }; };
  SND.hiss = loop(wb, 'bandpass', 600, 0.7); SND.roar = loop(bb, 'lowpass', 260, 0.7); SND.whistle = loop(wb, 'bandpass', 1800, 9);
}
function blip(type, f0, f1, dur, vol, when = 0) { const A = AC, t = A.currentTime + when, o = A.createOscillator(), g = A.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + Math.min(0.02, dur / 4)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g).connect(SND.master); o.start(t); o.stop(t + dur + 0.05); }
function noiseHit(f, q, dur, vol, type = 'bandpass', when = 0, f1 = null) { const A = AC, t = A.currentTime + when, src = A.createBufferSource(); src.buffer = SND.white; const fl = A.createBiquadFilter(); fl.type = type; fl.frequency.setValueAtTime(f, t); if (f1) fl.frequency.exponentialRampToValueAtTime(f1, t + dur); fl.Q.value = q; const g = A.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + Math.min(0.03, dur / 3)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); src.connect(fl).connect(g).connect(SND.master); src.start(t, Math.random() * 1.5); src.stop(t + dur + 0.05); }
const snd = {
  ok: () => SND.ok && AC && AC.state === 'running' && !isMuted(),
  chip(axe) { if (!this.ok()) return; try { for (let i = 0; i < 3; i++) noiseHit(3500 + Math.random() * 2500, 5, 0.05, axe ? 0.16 : 0.09, 'bandpass', i * 0.025); if (axe) blip('sine', 2300 + Math.random() * 400, 1900, 0.09, 0.05); if (axe && Math.random() < 0.25) { blip('sawtooth', 95, 70, 0.5, 0.025, 0.1); noiseHit(500, 2, 0.45, 0.04, 'lowpass', 0.1); } } catch (e) {} },   // (the ice creaks now and then)
  grip() { if (!this.ok()) return; try { noiseHit(900, 1.5, 0.05, 0.05, 'lowpass'); } catch (e) {} },
  leap() { if (!this.ok()) return; try { noiseHit(400, 1.2, 0.45, 0.22, 'bandpass', 0, 2400); blip('triangle', 330, 660, 0.25, 0.06); } catch (e) {} },
  crumble() { if (!this.ok()) return; try { for (let i = 0; i < 6; i++) noiseHit(250 + Math.random() * 600, 1.2, 0.12 + Math.random() * 0.1, 0.22, 'lowpass', i * 0.07); blip('sine', 120, 45, 0.3, 0.3); } catch (e) {} },
  scrape() { if (!this.ok()) return; try { noiseHit(1600, 2, 0.5, 0.14, 'bandpass', 0, 350); } catch (e) {} },
  gust() { if (!this.ok()) return; try { noiseHit(300, 1.1, 1.5, 0.12, 'bandpass', 0, 2200); } catch (e) {} },
  held() { if (!this.ok()) return; try { blip('sine', 520, 780, 0.12, 0.08); blip('sine', 780, 1040, 0.14, 0.07, 0.1); } catch (e) {} },
  heart() { if (!this.ok()) return; try { blip('sine', 700, 320, 0.28, 0.1); noiseHit(2200, 3, 0.08, 0.08, 'bandpass', 0.05); } catch (e) {} },
  fall() { if (!this.ok()) return; try { noiseHit(1400, 1, 0.7, 0.16, 'bandpass', 0, 260); blip('sine', 520, 170, 0.6, 0.07); } catch (e) {} },
  refill() { if (!this.ok()) return; try { [0, 0.14, 0.28].forEach((d, i) => blip('triangle', 523 * Math.pow(1.26, i), 523 * Math.pow(1.26, i), 0.18, 0.07, d)); } catch (e) {} },
  fanfare() { if (!this.ok()) return; try { [[523, 0], [659, 0.12], [784, 0.24], [1047, 0.38]].forEach(([f, d]) => { blip('triangle', f, f, 0.5, 0.12, d); blip('sine', f * 2, f * 2, 0.35, 0.04, d); }); } catch (e) {} },
};
function sndTick(E, rdt) {
  if (!SND.ok || !AC) return; const on = AC.state === 'running' && !isMuted(); SND.master.gain.value = on ? 0.3 : 0;   /* (Coder 3's own wind blows in every world: mine only under it) */
  if (!on) return;
  const play = S.phase === 'climb' || S.phase === 'summit' || S.phase === 'ready', W = play ? S.wind : 0.03, G = S.hold && ACT.id === 'storm' ? sstep(0, 1.5, S.hold.t) : 0;
  const swell = 0.7 + 0.3 * Math.sin(E.T * 0.53) * Math.sin(E.T * 0.21 + 1), top = S.phase === 'summit' ? 0.5 : 1, k = 1 - Math.exp(-3 * rdt);
  const set = (p, v) => { p.value += (v - p.value) * k; };
  set(SND.hiss.g.gain, (0.012 + 0.13 * W * swell + 0.2 * G) * top); SND.hiss.fl.frequency.value = 420 + 900 * W + 700 * G + 120 * Math.sin(E.T * 0.37);
  set(SND.roar.g.gain, (0.02 + 0.16 * W * swell + 0.18 * G) * top); SND.whistle.fl.frequency.value = 1500 + 600 * Math.sin(E.T * 0.8) + 500 * G;
  set(SND.whistle.g.gain, (sstep(0.35, 1, W) * 0.035 * swell + 0.05 * G) * top);
}

// ---------- the questions on the holds ----------
function askNow(E) {
  const C = S.me, i = S.qi; if (B2B && myStop(i) - C.hr > STOP_FAR) replanStops(i, C.hr); const stop = myStop(i), A = stop + 2;
  C.hidden = [stop, stop + 5]; (C.restH = C.restH || new Set()).add(stop);
  const us = [0, 1, 2].map((j) => C.u + latAt(C, A) + myOff(j)), pos = us.map((u) => wp(u, A * ROW, seatZ(u, A * ROW, 0.3, 0.12), new THREE.Vector3()));
  if (S.jugs.some((m) => m.visible)) { S.jugs = S.jugSets[S.jugs === S.jugSets[0] ? 1 : 0]; if (S.brk && S.jugs.includes(S.brk.J)) { S.brk = null; for (const s of S.shards) s.m.visible = false; } }
  jugLook(WORLDS && secOf(stop) === 3);   // (v178: frosted ice patches in the ice world)
  S.jugs.forEach((m, k) => { m.userData.fade = false; m.userData.fadeDelay = 0; m.position.copy(pos[k]); m.userData.gr = 1; holdQuat(A * ROW, m.quaternion); m.visible = true; m.scale.setScalar(0.01); m.userData.on = true; m.userData.g = 0; });
  const q = { i, stop, A, pos, us, r: null, t0: E.T };
  S.q = q;
  S.FA.ask({ how: 'world', tag: B2B ? `${i + 1} / ${NQ}` : `${(i % 4) + 1} / 4`, timeout: B2B ? 0 : 14,   /* (B2B: no time limit: he waits at the holds, they pulse) */ anchors: (out) => { prof(A * ROW, _pf); const ny = _pf.ny, nz = _pf.nz; for (let k = 0; k < 3; k++) { out[k].copy(pos[k]); if (TOON && KIT.answer) { out[k].y += ny * 0.065 * AS * jugZ(); out[k].z += nz * 0.065 * AS * jugZ(); } else out[k].y += 0.03; } } }).then((r) => { q.r = r; });   // (the word on the hold)
  if (S.qs && S.FA.open) qsShow(C, q, S.FA.q);   // (FA.open: a real question (none found: FA.q is still the last one))   // (14 s without an answer: missed, it comes back later)
}
const byHim = (C, dn = 0) => C.B.head.getWorldPosition(new THREE.Vector3()).add(_tmp.set(isLand() ? -1.9 : 0, isLand() ? -0.6 : -2.3 - dn, 0));   // (where PERFECT! and OOPS! stand: under him, beside him on a wide screen, off the question)
// (a wide screen: PERFECT! and OOPS! stand smaller under the hearts, right of all four climbers, instead of on the one next to him)
function popSide(low) { if (RCH && low && !isLand() && innerHeight < 720) { const d = document.getElementById('fxText')?.lastElementChild; if (d) d.style.top = innerHeight - 0.45 * d.offsetHeight - 4 + 'px'; }   // (a short phone: OOPS! at the very bottom, under his feet at the end of the drop)
  if (!RCH || !isLand()) return; const d = document.getElementById('fxText')?.lastElementChild, H = document.querySelector('#hrtRow, #clHearts'), h = H && H.getBoundingClientRect(); if (!d) return;
  d.style.fontSize = Math.round(cl(innerWidth * 0.038, 24, 44)) + 'px'; const w = d.offsetWidth * 0.6 + 6, e = d.offsetHeight, x = h && h.width ? (h.left + h.right) / 2 : innerWidth - w; d.style.left = Math.min(x, innerWidth - w) + 'px'; d.style.top = Math.min(innerHeight - e, (h && h.width ? h.bottom : innerHeight * 0.36) + 1.45 * e + 6) + 'px'; }
function resolveQ(E) {
  const q = S.q, r = q.r, C = S.me; if (C.hr !== q.stop || C.st !== 'idle') return false; qbSet(C, q);   // (he answers from the stop: a leap needs both hands on the holds)
  S.q = null; S.qi++; S.lastAns = E.T; C.hidOld = C.hidden; C.hidden = null; qsDone(r);   // (T1 nit: its holds stay hidden till the slabs have shrunk away (a hold no longer shows inside a slab))
  const k = r && r.k >= 0 ? r.k : 1, ok = !!(r && r.ok && !r.skipped);   // (no answer in time: he reaches for the middle hold, it crumbles)
  S.jugs.forEach((m, j) => { m.userData.on = false; if (j !== k || ok) m.userData.fade = true; });
  const at = q.pos[k].clone();
  if (ok) {
    const off = myOff(k) + latAt(C, q.A); C.jugs.set(q.A, off); C.jugList.push([q.A, off]); C.hr = q.A; startMove(C, 'dyno', 1.0);
    S.jugs[k].userData.fade = true; S.jugs[k].userData.fadeDelay = 0.55;
    E.juice(r, RCH ? byHim(C) : B2B ? C.B.head.getWorldPosition(new THREE.Vector3()) : at, (q.boost || 1) >= 1.15 ? `QUICK! ×${q.boost.toFixed(1)}` : 'BIG LEAP!'); popSide(); snd.leap();   /* (B2B: by his head, clear of the next question's holds) */
    if (E.combo > 0 && E.combo % 3 === 0) snowDrop(E);
  } else {
    const lost = !!(r && r.q && !r.ok && !r.timedOut && !r.skipped);   // (a wrong word costs a heart; no answer in time only breaks the hold)
    breakHold(E, k, at);
    { const sw = swapOf(C), s0 = sw && sw.odd ? -leadOf(C.hr) : leadOf(C.hr), fall = lost && S.hearts <= 1, h0 = C.hr; C.dropS = s0; C.dropF = fall; C.st = 'slip'; if (!fall) C.hr = q.stop - SP; const n = dropClip(C);
      if (n) { const x = C.mv.clips[n].x; C.slipAt = at; C.shakeI = fall ? null : at.x > C.root.position.x ? 0 : 1; C.drop = { brk: x.break ?? 0.32, cat: x.catch ?? 0.8, lost, fall, r, at }; startMove(C, 'slip', C.mv.clips[n].dur); if (S.qs && !S.qs.on) S.qs.delay = 1.4; return true; }
      C.st = 'idle'; C.hr = h0; C.dropF = false; }
    snd.crumble();
    if (lost) { S.hearts = Math.max(0, S.hearts - 1); if (S.H) S.H.lose(); if (S.Hown) snd.heart(); }
    if (lost && S.hearts <= 0) { E.juice(r, RCH ? byHim(C) : at, 'whoa!'); popSide(); startFall(E, C); }
    else { C.slipAt = at; C.shakeI = at.x > C.root.position.x ? 0 : 1; if (slipClip(C)) startMove(C, 'slip', 1.3); else { C.hr = q.stop - SP; startMove(C, 'slip', 1.15); } E.juice(r && r.q ? r : { ok: false, skipped: true }, RCH ? byHim(C, 0.55) : at, lost ? 'it breaks!' : 'too slow!'); popSide(); }
  }
  return true;
}
// ---------- a wrong hold breaks: it shakes and cracks for a moment, then falls apart in pieces that tumble down the wall ----------
// ---------- v176 the question slab (Michal: "a big pile above it with the question on it, so you don't roll your eyes up and then down") ----------
// a stone slab over the three answer holds with the sentence on it (B1's climb2-qslab GLBs, big and small; a canvas picture on a plane 8 mm in front of its flat face: no text in a model);
// the blank is a yellow line, the word he takes fills it (green right, red wrong); it grows in with the holds and goes with them.
// The top strip keeps only the "4 / 12" counter. &qbar=1: the old strip with the sentence, no slab.
const QSLAB = Q.get('qbar') !== '1', QS_FONT = "'Lilita One', 'Arial Rounded MT Bold', sans-serif", QS_CW = 1024, QS_F = +(Q.get('qsf') ?? 112), QS_FMIN = 54;
function slabGeo(W, H) { const r = Math.min(0.1, H * 0.28), w = W / 2 - 0.03, h = H / 2 - 0.03, s = new THREE.Shape();
  s.moveTo(-w + r, -h); s.lineTo(w - r, -h); s.quadraticCurveTo(w, -h, w, -h + r); s.lineTo(w, h - r); s.quadraticCurveTo(w, h, w - r, h); s.lineTo(-w + r, h); s.quadraticCurveTo(-w, h, -w, h - r); s.lineTo(-w, -h + r); s.quadraticCurveTo(-w, -h, -w + r, -h);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.05, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 2, curveSegments: 3 }); g.translate(0, 0, 0.03); g.computeVertexNormals(); return g; }   // (back at z 0, face at 0.11)
function buildQSlab(E) {
  if (!QSLAB) return;
  const vc = !!(KIT.qsl && KIT.qsl.length), mat = vc && S.HM && S.HM.isMeshLambertMaterial ? S.HM.clone() : new THREE.MeshLambertMaterial({ vertexColors: vc, color: vc ? 0xffffff : 0xd8dbde, emissive: CANYON ? +(Q.get('hlift') ?? (MONO ? 0x4c525a : 0x262c34)) : 0 });
  mat.color.setScalar(+(Q.get('qsmul') ?? (vc ? HMUL : 1)));   // (B1's #c9cdd1 stone, lifted as the holds are)
  const MS = vc ? KIT.qsl : [{ geo: slabGeo(2.6, 0.94), fw: 2.3, fh: 0.64, fz: 0.11, w: 2.6, h: 0.94 }];
  S.qsU = [0, 1].map(() => { const cv = document.createElement('canvas'); cv.width = QS_CW; cv.height = 256; const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const tm = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false }), grp = new THREE.Group(), slab = new THREE.Mesh(MS[0].geo, mat), txt = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), tm);
    slab.userData.noCast = true; txt.userData.noCast = true; txt.renderOrder = 2; grp.add(slab, txt); grp.visible = false; E.scene.add(grp);
    return { MS, mat0: mat, grp, slab, txt, cv, tex, on: false, g: 0, delay: 0, top: [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()] }; });
  S.qs = S.qsU[0];   // (two, used in turn, as the answer slabs)
  if (!document.getElementById('clQsCss')) { const st = document.createElement('style'); st.id = 'clQsCss'; st.textContent = 'body.clQS #faSent{display:none}body.clQS #faStrip{width:auto;padding:4px 6px}body.clQS.clQSt #faSent{display:block}body.clQS.clQSt #faStrip{width:max-content;max-width:min(600px,calc(100% - 200px));padding:5px 14px;opacity:1!important;top:calc(8px + var(--safe-t,0px))}body.clQSt #hudMain{opacity:0!important}body.clAnsF .faW{padding:0;min-width:36px}body.clAnsF .faW span{padding:.1em .1em!important}body.clAnsF .faW::after{content:"";position:absolute;inset:-15px -3px}'; document.head.appendChild(st); }
  document.body.classList.add('clQS'); try { document.fonts && document.fonts.load('64px "Lilita One"'); } catch (e) {}
}
function qsTokens(q) { const out = [], add = (t) => { for (const seg of String(t || '').split(/(\([^)]*\))/)) { if (!seg) continue; if (/^\(.*\)$/.test(seg)) { out.push({ t: seg, h: 1 }); continue; } for (const w of seg.split(/\s+/)) if (w) out.push({ t: w, np: out.length > 0 && out[out.length - 1].gap && /^[.,!?;:]/.test(w) }); } };
  add(q.before); out.push({ gap: 1 }); add(q.after); return out; }
function qsLay(ctx, toks, F, maxW, gapW) { const sp = F * 0.3, L = [[]]; let x = 0;
  for (const k of toks) { ctx.font = `${k.h ? Math.round(F * 0.78) : F}px ${QS_FONT}`; const w = k.gap ? gapW : ctx.measureText(k.t).width, cur = L[L.length - 1], s = cur.length && !k.np ? sp : 0;
    if (cur.length && x + s + w > maxW) { L.push([{ k, x: 0, w }]); x = w; continue; } cur.push({ k, x: x + s, w }); x += s + w; }
  return L; }
function qsDraw(fill, col) {
  const QS = S.qs, ctx = QS.cv.getContext('2d'), { L, F, CH, gapW } = QS.lay, lh = F * 1.2, pad = (CH - L.length * lh) / 2; ctx.clearRect(0, 0, QS_CW, CH); ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  L.forEach((line, i) => { const lw = line.length ? line[line.length - 1].x + line[line.length - 1].w : 0, x0 = (QS_CW - lw) / 2, y = pad + (i + 0.5) * lh;
    for (const { k, x, w } of line) {
      if (k.gap) { if (!fill) { ctx.fillStyle = '#f4b400'; rrect(ctx, x0 + x, y + F * 0.36, w, F * 0.13, F * 0.06); ctx.fill(); continue; }
        ctx.fillStyle = col; rrect(ctx, x0 + x, y - F * 0.6, w, F * 1.16, F * 0.3); ctx.fill(); ctx.fillStyle = '#fff'; ctx.font = `${F}px ${QS_FONT}`; const tw = ctx.measureText(fill).width; ctx.fillText(fill, x0 + x + (w - tw) / 2, y + F * 0.04); continue; }
      ctx.font = `${k.h ? Math.round(F * 0.78) : F}px ${QS_FONT}`; ctx.fillStyle = k.h ? '#5a4a8c' : '#1d1640'; ctx.fillText(k.t, x0 + x, y + F * 0.04); } });
  QS.tex.needsUpdate = true; }
function rrect(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
// (shown with a question: as wide as the three holds, its lines as they wrap (up to 3, the font steps down to fit), sat 2 cm into the most forward
//  rock under it, just over the holds' tops; the rows it covers hide his holds)
function qsShow(C, q, fq) {
  if (!S.qs || !fq) return; if (S.qs.grp.visible) { S.qs.delay = Math.min(S.qs.delay || 0, 0); S.qs = S.qsU[S.qs === S.qsU[0] ? 1 : 0]; } const QS = S.qs, ctx = QS.cv.getContext('2d'), toks = qsTokens(fq), JK = jugK(), bb = S.agBB, pw = (bb.max.x - bb.min.x) * JK;
  const W = Math.abs(q.us[0] - q.us[2]) + pw + 0.04, uc = (q.us[0] + q.us[2]) / 2;
  // (the big slab, as wide as the row (x0.85-1.4); the small one when the row is narrow (the wall goes on past the middle tiles: the outer columns))
  const big = QS.MS[0], sm = QS.MS[1] || big, ICE = WORLDS && !!KIT.qslIce && secOf(q.stop) === 3, M = ICE ? KIT.qslIce : W < +(Q.get('qssmall') ?? 2.4) ? sm : big, s = cl(W / M.w, 0.85, +(Q.get('qsmax') ?? 1.4));
  const CH = Math.round(QS_CW * M.fh / M.fw), maxW = QS_CW - 40;
  let F = Math.min(QS_F, Math.floor(CH / 1.5)), L, gapW; for (;;) { ctx.font = `${F}px ${QS_FONT}`; gapW = Math.max(F * 2.6, ...fq.words.map((w) => ctx.measureText(w.text).width + F * 0.7)); L = qsLay(ctx, toks, F, maxW, gapW); if (L.length <= 3 && L.length * F * 1.2 + F * 0.3 <= CH || F <= QS_FMIN) break; F -= 3; }
  if (QS.cv.height !== CH) { QS.cv.height = CH; QS.tex.dispose(); QS.tex = new THREE.CanvasTexture(QS.cv); QS.tex.colorSpace = THREE.SRGBColorSpace; QS.tex.anisotropy = 8; QS.txt.material.map = QS.tex; QS.txt.material.needsUpdate = true; }
  QS.lay = { L, F, CH, gapW, fq }; qsDraw(null);
  const SW = M.w * s, H = M.h * s, hc = q.A * ROW + bb.max.y * JK + 0.08 + H / 2;
  QS.slab.geometry = M.geo; QS.slab.material = ICE ? (S.iceSlabM || (S.iceSlabM = new THREE.MeshStandardMaterial({ color: 0xf2f9ff, roughness: 0.22, metalness: 0, envMapIntensity: 1.0, emissive: 0xa9c6de, emissiveIntensity: 0.4 }))) : QS.mat0; QS.txt.scale.set(M.fw, M.fh, 1); QS.txt.position.z = M.fz + 0.008; QS.s = s;   // (the words 8 mm in front of the face (x s))
  let z = -9; for (let i = 0; i <= 8; i++) for (let j = 0; j <= 4; j++) z = Math.max(z, SEAT && WD ? wz(uc - SW / 2 + SW * i / 8, hc - H / 2 + H * j / 4) : 0);   // (its flat back 2 cm into the most forward rock under it)
  if (SEAT && WD) { const N = (QS.need = QS.need || new Float32Array(40)); let m = -9; for (let k = 0; k < 40; k++) { for (const sd of [1, -1]) for (let j = 0; j <= 7; j++) m = Math.max(m, wz(uc + sd * (SW / 2 + k * 0.05), hc - H / 2 + H * 1.5 * j / 7)); N[k] = m - z; } }   // (how far the rock beside it stands out over the board, by the distance from its edge: it grows while it is far, and comes forward then)
  wp(uc, hc, z - SEAT_IN, QS.grp.position); holdQuat(hc, QS.grp.quaternion); QS.grp.visible = true; QS.grp.scale.setScalar(0.01); QS.on = true; QS.g = 0; QS.H = H; QS.W = SW; QS.b = 0; QS.nb = 0; QS.px = 0; QS.up = 0; QS.out = 0; (QS.p0 = QS.p0 || new THREE.Vector3()).copy(QS.grp.position); QS.fh = M.fh * s; QS.fw = M.fw * s;
  wp(uc + SW / 2, hc + H / 2, z + 0.1, QS.top[0]); wp(uc, hc + H / 2, z + 0.1, QS.top[1]); wp(uc - SW / 2, hc + H / 2, z + 0.1, QS.top[2]); q.top = QS.top;
  C.hidden[1] = Math.max(C.hidden[1], Math.ceil((hc + H / 2 + 0.15) / ROW));   // (his holds under the slab stay hidden)
}
function qsDone(r) { const QS = S.qs; if (!QS || !QS.on || !QS.lay) return; const fq = QS.lay.fq, ok = !!(r && r.ok && !r.skipped), k = r && r.k >= 0 ? r.k : -1;
  if (ok) qsDraw(fq.right, '#2fbf6a'); else if (k >= 0 && fq.words[k]) qsDraw(fq.words[k].text, '#e5484d'); else qsDraw(fq.right, '#2fbf6a');
  QS.on = false; QS.fix = !ok && k >= 0 ? 0.6 : 0; QS.delay = ok ? 0.75 : 2.0; }   // (after a mistake: his wrong word for 0.6 s, then the right one in green: he reads the whole right sentence before the board goes)
// (landscape: while the next answers are still far up, they are drawn bigger and a little further apart; at the holds they are their own size and place again)
const ANSG = +(Q.get('ansg') ?? 1.52), ANSC = 0.3, QST = 14;   // (at their largest the three move ANSC m toward the middle between the neighbours' holds: clear of both)
function ansGrow(rdt) { const q = S.q; if (!q || !LSK || !B2B || !isLand() || S.lsQ !== q || !S.lsPP) return; if (!q.p0) { q.p0 = q.pos.map((p) => p.x); q.gr = cl(LPP / S.lsPP, 1, ANSG); } q.gr += (cl(LPP / S.lsPP, 1, ANSG) - q.gr) * Math.min(1, rdt * 4); if (q.gr < 1.004) q.gr = 1;
  if (!q.z0) { q.z0 = q.pos.map((p) => p.z); q.fw = q.fT = 0; q.fN = 0; } if (!(q.fN++ % 6)) { let m = 0; if (WD) for (let k = 0; k < 3; k++) for (let i = -3; i <= 3; i++) for (let j = -2; j <= 2; j++) m = Math.max(m, wz(q.p0[1] + ANSC * (q.gr - 1) / 0.6 + (q.p0[k] - q.p0[1]) * q.gr + i * 0.17 * q.gr, q.A * ROW + j * 0.16 * q.gr)); q.fT = Math.min(1.2, m + 0.03) * cl((q.gr - 1) / 0.12, 0, 1); } q.fw += (q.fT - q.fw) * (q.fN < 3 ? 1 : Math.min(1, rdt * 6));   // (Blender G: far answers are bigger than the calm field of his route: they come forward together, in front of the pillars, and go back to the wall as they shrink)
  for (let k = 0; k < 3; k++) { q.pos[k].x = q.p0[1] + ANSC * (q.gr - 1) / 0.6 + (q.p0[k] - q.p0[1]) * q.gr; const m = S.jugs[k]; if (m) { m.position.x = q.pos[k].x; m.position.z = q.pos[k].z = q.z0[k] - q.fw; m.userData.gr = q.gr; } }
  const QS = S.qs; if (QS && QS.on && q.top === QS.top) { const up = S.agBB.max.y * jugK() * (q.gr - 1), d = up - (QS.up || 0); QS.up = up; QS.p0.y += d; for (const t of QS.top) t.y += d; } }
// (landscape, the question still so far up that its board's words are under QST px: the sentence in the strip at the top, till the board can be read)
function qsStrip() { const QS = S.qs, on = !!(LSK && B2B && isLand() && S.q && S.phase === 'climb' && QS && QS.on && QS.px > 0 && QS.px < (S.stripT ? QST + 0.2 : QST)); if (on !== !!S.stripT) { S.stripT = on; document.body.classList.toggle('clQSt', on); }
  const far = !!(LSK && B2B && isLand() && S.q && S.q.gr > 1.15); if (far !== !!S.ansF) { S.ansF = far; document.body.classList.toggle('clAnsF', far); } }   // (small far answers: a taller, wider place to tap)
function qsTick(rdt, E) { ansGrow(rdt); qsStrip(); if (S.qsU) for (const QS of S.qsU) if (QS.grp.visible) { if (QS.fix > 0 && (QS.fix -= rdt) <= 0 && QS === S.qs && QS.lay) qsDraw(QS.lay.fq.right, '#2fbf6a'); qsTick1(QS, rdt, E); } if (E && S.qsU) hudClear(E); }
// (T1, Summit: on the way up to it the words were 13-17 px on a small phone. The slab grows from its bottom edge (over the pills) till they are ~18.6 px, at most x QS_B,
//  and never past the screen's edges; at the holds it is its own size again)
const QS_PX = +(Q.get('qspx') ?? 18.6), QS_B = +(Q.get('qsb') ?? 1.6), QS_BL = +(Q.get('qsbl') ?? 2.3); let _qa = null, _qb = null, _qu = null, _qr = null;   // (made in initTmp: three is not loaded yet here)
function qsGrow(QS, E, rdt) {
  const cam = E.camera, W = innerWidth, H = innerHeight, px = (v) => { v.project(cam); v.x = (v.x * 0.5 + 0.5) * W; v.y = (-v.y * 0.5 + 0.5) * H; return v; };
  _qu.set(0, 1, 0).applyQuaternion(QS.grp.quaternion); _qr.set(1, 0, 0).applyQuaternion(QS.grp.quaternion);
  px(_qa.copy(QS.p0).addScaledVector(_qu, QS.fh / 2)); px(_qb.copy(QS.p0).addScaledVector(_qu, -QS.fh / 2)); const fh = Math.hypot(_qa.x - _qb.x, _qa.y - _qb.y), font = QS.lay ? fh * QS.lay.F / QS.lay.CH : 99, yb = _qb.y; QS.above = yb < 4;
  px(_qa.copy(QS.p0).addScaledVector(_qr, QS.W / 2)); px(_qb.copy(QS.p0).addScaledVector(_qr, -QS.W / 2)); const xc = (_qa.x + _qb.x) / 2, hw = Math.abs(_qa.x - _qb.x) / 2;
  const lim = Math.min((Math.min(xc - (S.rOn ? (S.race && S.race.x0 || 4) + 36 : 6), W - 6 - xc)) / Math.max(1, hw), (yb - 6) / Math.max(1, fh * QS.H / QS.fh)), LS = LSK && B2B && isLand(), want = cl((LS ? 17.5 : QS_PX) / Math.max(1, font), 1, Math.max(1, Math.min(LS ? QS_BL : QS_B, lim)));
  if (LS) { const nd = 17.5 / Math.max(1, font), nb = nd > QS_BL * (QS.farB ? 0.85 : 1) ? 1 : cl(nd, 1, QS_BL); QS.farB = nb === 1 && nd > 1.5; QS.nb = QS.nb ? QS.nb + (nb - QS.nb) * Math.min(1, rdt * 3) : nb; } else QS.nb = 1;
  QS.b = QS.b ? QS.b + (want - QS.b) * Math.min(1, rdt * 5) : want; QS.px = font * QS.b; }
// (T1: the height and time, the 4 / 12 strip, the hearts, the friend's chips lay over the sentence on the way up: whatever covers it fades back till it is clear)
const HUD_IDS = ['leaveBtn', 'muteBtn', 'hudMain', 'faStrip', 'hrtRow', 'friendChip', 'clFriend', 'combo'];
function hudClear(E) {
  if (!S.dimCss) { S.dimCss = 1; const st = document.createElement('style'); st.textContent = '#leaveBtn,#muteBtn,#hudMain,#friendChip{transition:opacity .18s}.clDim{opacity:.1!important}#faStrip.clDim{opacity:0!important}'; document.head.appendChild(st); }
  if ((S.dimN = (S.dimN || 0) + 1) % 3) return; let r = null; const QS = S.qs, W = innerWidth, H = innerHeight;
  if (QS && QS.grp.visible && S.phase === 'climb') { r = [1e9, 1e9, -1e9, -1e9]; QS.txt.updateWorldMatrix(true, false); for (const [x, y] of [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]]) { _qa.set(x, y, 0).applyMatrix4(QS.txt.matrixWorld).project(E.camera); const X = (_qa.x * 0.5 + 0.5) * W, Y = (-_qa.y * 0.5 + 0.5) * H; r[0] = Math.min(r[0], X); r[1] = Math.min(r[1], Y); r[2] = Math.max(r[2], X); r[3] = Math.max(r[3], Y); } }
  for (const id of HUD_IDS) { const el = document.getElementById(id); if (!el) continue; const was = el.classList.contains('clDim'); let hit = false;
    if (r && !(S.stripT && id === 'faStrip')) { const b = el.getBoundingClientRect(), m = was ? 20 : 12; hit = b.width > 0 && b.left < r[2] + m && b.right > r[0] - m && b.top < r[3] + m && b.bottom > r[1] - m; }
    if (hit !== was) el.classList.toggle('clDim', hit); } S.qsRect = r; }
// (portrait: a call-out never lies on him, on the question or its answers: it takes the middle of the biggest free strip; during a leap or a PERFECT! it waits and comes after)
const _bn = { y: -1, n: 0, on: false, q: null, last: null, t0: 0, free: 0 }, now = () => performance.now();
function banWrap(E) { const f = E.banner; E.banner = (txt, small = '', ms = 1400) => { _bn.q = null; const a = [txt, small, ms], b = document.getElementById('banner'), side = isLand() && WORLDS && S.phase === 'climb' && SECS.some((s) => s.name === txt); if (S.lowCls && !isLand() && banBusy(E) || side && sideBusy(E)) { _bn.q = a; return; }
  if (b) { b.classList.toggle('clSide', side); if (side) banSide(b); } _bn.last = a; _bn.t0 = now(); f(txt, small, ms); }; }
// (a wide screen: a world's name stands where PERFECT! does, under the hearts, right of all four; never the two at once: the name waits)
const sideBusy = (E) => (E._popUntil || 0) + 350 > now();
function banSide(b) { if (!S.sideCss) { S.sideCss = 1; const st = document.createElement('style'); st.textContent = '@media (orientation:landscape){html[data-fx] body.clToon #banner.clSide.clSide{top:var(--sT)!important;left:var(--sL)!important;bottom:auto!important;transform:translate(-50%,0)!important;animation:none!important;font-size:clamp(16px,2.45vw,34px)!important;line-height:1.05!important;white-space:normal!important;width:max-content;max-width:var(--sW)!important}html[data-fx] body.clToon #banner.clSide small{font-size:.62em}}'; document.head.appendChild(st); }
  const H = document.querySelector('#hrtRow, #clHearts'), h = H && H.getBoundingClientRect(), ok = h && h.width > 0, x = ok ? (h.left + h.right) / 2 : innerWidth * 0.89; b.style.setProperty('--sL', x + 'px'); b.style.setProperty('--sT', (ok ? h.bottom : innerHeight * 0.36) + 10 + 'px'); b.style.setProperty('--sW', 2 * (innerWidth - x) - 12 + 'px'); }
const banBusy = (E) => S.me && S.me.st === 'dyno' || (E._popUntil || 0) > now();
function banTick(E, C) { const b = document.getElementById('banner'); if (!b) return; if (isLand()) { _bn.on = false; const sb = sideBusy(E); if (sb && !b.hidden && b.innerHTML && b.classList.contains('clSide')) { b.hidden = true; clearTimeout(b._t); if (!_bn.q && _bn.last && now() - _bn.t0 < 900) _bn.q = _bn.last; } if (_bn.q && !sb) E.banner(..._bn.q); return; }
  if (banBusy(E)) { _bn.free = now() + 350; if (!b.hidden && b.innerHTML) { b.hidden = true; clearTimeout(b._t); if (!_bn.q && _bn.last && now() - _bn.t0 < 800) _bn.q = _bn.last; } _bn.on = false; return; }
  if (_bn.q && now() > _bn.free) E.banner(..._bn.q);
  if (b.hidden || !b.innerHTML) { _bn.on = false; return; } const fresh = !_bn.on; _bn.on = true; if (!fresh && ++_bn.n % 4) return;
  const H = innerHeight, bh = b.offsetHeight || 0.08 * H, m = 6, Y = (o, up) => { o.getWorldPosition(_v1); _v1.y += up; return (-_v1.project(E.camera).y * 0.5 + 0.5) * H; }, K = [[Y(C.B.head, 0.62), Math.max(Y(C.B.footL, -0.14), Y(C.B.footR, -0.14))]];
  if (S.qsRect) K.push([S.qsRect[1] - 8, S.qsRect[3] + 8]); for (const e of document.querySelectorAll('.faW.on')) { const r = e.getBoundingClientRect(); if (r.height) K.push([r.top - 10, r.bottom + 12]); }
  if (!fresh && K.every(([a, z]) => _bn.y + bh + m < a || _bn.y - m > z)) return;
  K.sort((p, q) => p[0] - q[0]); let y0 = 0.24 * H, g = -1, y = 0.95 * H - bh; for (const [a, z] of [...K, [0.97 * H, H]]) { if (a - y0 > g) { g = a - y0; y = y0 + (g - bh) / 2; } y0 = Math.max(y0, z); }
  _bn.y = y; b.style.setProperty('--bnY', y.toFixed(0) + 'px'); }
const overHead = (C) => { const p = C.B.head.getWorldPosition(new THREE.Vector3()); p.y += 1.25; return p; };   // (a word about him stands over his head, not on it)
function qsTick1(QS, rdt, E) {
  if (QS.on) QS.g = Math.min(1, QS.g + rdt * 4); else if ((QS.delay -= rdt) <= 0) { QS.g -= rdt * (QS === S.qs ? 3.5 : 10);   /* (the next question is up: the last board goes at once, never in front of the new answers) */ if (QS.g <= 0) { QS.g = 0; QS.grp.visible = false; } }
  const e = QS.on ? 1 - Math.pow(1 - QS.g, 3) : QS.g; if (E && QS.p0) qsGrow(QS, E, rdt); const b = QS.b || 1;
  QS.grp.scale.setScalar(Math.max(0.01, e) * (QS.s || 1) * b); if (QS.p0) QS.grp.position.copy(QS.p0).addScaledVector(_qu, QS.H * (b - 1) / 2); if (QS.p0 && QS.need) { const x = cl((QS.W * (b - 1) / 2 + 0.1) / 0.05, 0, 38), i = Math.floor(x), n = b > 1.01 ? cl(lerp(QS.need[i], QS.need[i + 1], x - i) + 0.03, 0, 0.9) : 0; QS.out = (QS.out || 0) + (n - (QS.out || 0)) * Math.min(1, rdt * 10); QS.grp.position.z -= QS.out; } }
// (v176 lead: nothing in front of the slab: C2's floating leaves, butterflies and gust leaves, the wall plants (a re-planned stop can sit by one) and the
//  plant cards at the screen's edge drop what falls in the slab's picture rectangle in front of its back, while a slab shows. Their materials get a
//  discard by clip position (junglefx.js untouched); the rect is NDC, empty when no slab)
const QSR = { value: null }, QSZ = { value: -2 };   // (THREE comes in load(): the vector is made there)
const WFX_FS = 'uniform vec4 uQsR; uniform float uQsZ, uSnow; varying float vA; varying vec4 vQ;\n' +
  'void main() { vec3 q = vQ.xyz / vQ.w; float y0 = uQsR.y - (uSnow > 0.5 ? (uQsR.w - uQsR.y) : 0.0); if (q.x > uQsR.x && q.x < uQsR.z && q.y > y0 && q.y < uQsR.w && (uSnow > 0.5 || q.z < uQsZ)) discard;' +
  ' vec2 c = gl_PointCoord - 0.5; float d = length(c), k = uSnow > 0.5 ? smoothstep(0.5, 0.2, d) : max(smoothstep(0.5, 0.0, d) * 0.6, max(smoothstep(0.08, 0.0, abs(c.x)) * smoothstep(0.5, 0.0, abs(c.y)), smoothstep(0.08, 0.0, abs(c.y)) * smoothstep(0.5, 0.0, abs(c.x))));' +
  ' if (k * vA < 0.01) discard; gl_FragColor = vec4(uSnow > 0.5 ? vec3(1.0) : vec3(0.92, 0.97, 1.0), k * vA); }';
// (v178: the worlds' landmarks, standing on their ledges beside the routes (never on a route, never in a question's rows): B1's ruins on the desert's ledge (the arch
//  and the guardian face at the world's start, a broken pillar, blocks, steps); B3's little cave on the snowy world's first ledge with a campfire and two torches
//  (flamekit; its light reaches 3 m, the question slab stays clear of orange; Low: glow sprites only))
// (the snow and ice worlds' gust: snowflakes stream across instead of green leaves; one draw, no triangles; behind the question slab's words as the snowfall)
const SGV = 'uniform float uT, uH, uSz, uA; uniform vec2 uD, uTan; attribute float aR; varying float vA; varying vec4 vQ;' +
  ' void main() { float d = 2.4 + position.z * 6.5; vec2 hw = d * uTan * 1.15; vec2 q = fract(position.xy + uD * uT * (0.7 + 0.6 * aR)) * 2.0 - 1.0; q.y += 0.05 * sin(uT * 7.0 + aR * 40.0);' +
  ' gl_Position = projectionMatrix * vec4(q * hw, -d, 1.0); vQ = gl_Position; vA = uA * (0.55 + 0.45 * aR); gl_PointSize = uSz * (0.5 + aR) * uH * projectionMatrix[1][1] * 0.5 / d; }';
function buildSnowGust(E) { const n = LOW ? 90 : 190, g = new THREE.BufferGeometry(), P = [], A = []; for (let i = 0; i < n; i++) { P.push(hh(i * 2.7 + 0.3), hh(i * 4.1 + 0.8), hh(i * 1.3 + 0.2)); A.push(hh(i * 6.1 + 0.4)); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aR', new THREE.Float32BufferAttribute(A, 1));
  const U = { uT: { value: 0 }, uH: { value: 800 }, uSz: { value: 0.085 }, uA: { value: 0 }, uD: { value: new THREE.Vector2(1, 0) }, uTan: { value: new THREE.Vector2(1, 1) }, uQsR: QSR, uQsZ: QSZ, uSnow: { value: 1 } };
  const o = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: U, vertexShader: SGV, fragmentShader: WFX_FS, transparent: true, depthWrite: false, depthTest: false, fog: false })); o.frustumCulled = false; o.renderOrder = 41; o.visible = false; o.userData.noCast = true; E.scene.add(o); S.sgust = { o, U, t: 9 }; }
const snowWorld = () => WORLDS && !!S.sgust && secOf(S.me.hr) >= 2;
function gustFX(dir, k) { if (snowWorld()) { const G = S.sgust; G.t = 0; G.U.uD.value.set(-dir.x * (dir.y < -0.5 ? 0.5 : 1.15), dir.y * (dir.y < -0.5 ? 0.9 : 0.6)); G.k = 0.5 + 0.5 * k; return; } if (S.FX) S.FX.gust(dir, k); }   // (the climbers' camera looks along +z: the wind's -x blows to the right)
function snowGustTick(E, dt) { const G = S.sgust; if (!G) return; G.t += dt; const on = G.t < 2 && (S.phase === 'climb' || S.phase === 'ready'); G.o.visible = on; if (!on) return; const c = E.camera, t = Math.tan(c.fov * Math.PI / 360);
  G.U.uT.value = G.t; G.U.uA.value = G.k * sstep(0, 0.2, G.t) * (1 - sstep(1.3, 2, G.t)); G.U.uTan.value.set(t * c.aspect, t); G.U.uH.value = E.renderer.domElement.height; }
function qsGuard(E) { if (!QSR.value) QSR.value = new THREE.Vector4(2, 2, -2, -2); if (!QSLAB || Q.get('qsguard') === '0') return; const ms = new Set(), add = (o) => o && o.traverse((c) => { if (c.isMesh) for (const m of Array.isArray(c.material) ? c.material : [c.material]) if (m) ms.add(m); });
  for (const p of S.plants || []) add(p); for (const c of S.cards || []) add(c); if (S.FX && S.FX.parts) for (const p of Object.values(S.FX.parts)) if (/leaves|butterflies|burst/.test(p.name || '')) add(p);
  for (const m of ms) { if (m.userData.qsG) continue; m.userData.qsG = true; const ob = m.onBeforeCompile, ck = m.customProgramCacheKey;
    m.onBeforeCompile = function (sh, r) { if (ob) ob.call(this, sh, r); if (!/void main\(\)\s*\{/.test(sh.fragmentShader) || sh.vertexShader.lastIndexOf('}') < 0) return;
      sh.uniforms.uQsR = QSR; sh.uniforms.uQsZ = QSZ; const vs = sh.vertexShader.replace(/void main\(\)/, 'varying vec4 vQsP;\nvoid main()'), e = vs.lastIndexOf('}');
      sh.vertexShader = vs.slice(0, e) + '\n  vQsP = gl_Position;\n' + vs.slice(e);
      sh.fragmentShader = sh.fragmentShader.replace(/void main\(\)\s*\{/, 'uniform vec4 uQsR; uniform float uQsZ; varying vec4 vQsP;\nvoid main() { { vec3 qn = vQsP.xyz / vQsP.w; if (qn.x > uQsR.x && qn.x < uQsR.z && qn.y > uQsR.y && qn.y < uQsR.w && qn.z < uQsZ) discard; }'); };
    m.customProgramCacheKey = function () { return (ck ? ck.call(this) : '') + '|qsG'; }; m.needsUpdate = true; } }
const _qc8 = []; function qsRect(E) { const R = QSR.value; if (!R) return; R.set(2, 2, -2, -2); QSZ.value = -2; if (!S.qsU || !E.camera) return; const cam = E.camera;
  if (!_qc8.length) for (let i = 0; i < 8; i++) _qc8.push(new THREE.Vector3());
  for (const U of S.qsU) { if (!U.grp.visible) continue; const g = U.slab.geometry; if (!g.boundingBox) g.computeBoundingBox(); const b = g.boundingBox; U.grp.updateMatrixWorld();
    for (let i = 0; i < 8; i++) { const v = _qc8[i].set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).applyMatrix4(U.slab.matrixWorld).project(cam);
      R.x = Math.min(R.x, v.x); R.y = Math.min(R.y, v.y); R.z = Math.max(R.z, v.x); R.w = Math.max(R.w, v.y); QSZ.value = Math.max(QSZ.value, v.z); } } }
function buildShards(E) {   // (B1's pieces of the answer jug when they are in: KIT.pieces [{ geo, at }], each where it sits in the whole jug; else rough chunks)
  const W = new THREE.MeshStandardMaterial({ color: 0xf4f1ea, roughness: 0.35 }), B = new THREE.MeshStandardMaterial({ color: 0x2c4fd6, roughness: 0.45 }), P = KIT.pieces, PT = TOON ? holdToon() : null;
  const parts = P && P.length ? P : [...Array(8)].map((_, i) => ({ geo: new THREE.DodecahedronGeometry(i < 5 ? 0.055 : 0.04, 0), at: new THREE.Vector3((hh(i * 3.3) - 0.5) * 0.3, (hh(i * 5.7) - 0.5) * 0.24, 0.04), mat: i < 5 ? W : B }));
  S.shards = parts.map((p) => { const m = new THREE.Mesh(p.geo, PT && P && P.length ? PT : (p.mat || W)); m.visible = false; m.userData.noCast = true; E.scene.add(m); return { m, at: p.at, v: new THREE.Vector3(), w: new THREE.Vector3() }; });
}
function breakHold(E, k, at) { const J = S.jugs[k]; J.userData.on = false; J.userData.fade = false; S.brk = { t: 0, J, at: J.position.clone(), q: J.quaternion.clone(), s: J.scale.x, out: false, ice: !!J.userData.ice }; void at; }
// (v178, Michal: "the right answer is where you will put it, wrong means hollow space and water starts pouring out of it": in the ice world the answers are B1's
//  frosted patches (a dark blue backing so they read on the pale ice, the yellow ring as on the slabs); a wrong one cracks open (his crack piece) and water pours out
//  of it with a splash below; a rival's wrong answer cracks the ice at their reach too, only when on screen, a shorter stream)
function iceJugs(E, ag) { if (!KIT.ice) return; const bb = ag.boundingBox, P = KIT.ice.patch; P.computeBoundingBox(); const pb = P.boundingBox, pcx = (pb.max.x + pb.min.x) / 2, pcy = (pb.max.y + pb.min.y) / 2, bcx = (bb.max.x + bb.min.x) / 2, bcy = (bb.max.y + bb.min.y) / 2;
  const sx = (bb.max.x - bb.min.x) / (pb.max.x - pb.min.x) * 1.02, sy = sx * +(Q.get('icey') ?? 0.66), fit = (g, k = 1, kz = 1, dz = 0) => g.clone().translate(-pcx, -pcy, 0).scale(sx * k, sy * k, sx * kz).translate(bcx, bcy, dz);
  const I = KIT.ice; I.pG = fit(I.patch); I.cG = fit(I.crack); I.bG = fit(I.patch, 1.24, 0.35, -0.004); I.wo = I.water.clone().sub(new THREE.Vector3(pcx, pcy, 0)).multiply(new THREE.Vector3(sx, sy, sx)).add(new THREE.Vector3(bcx, bcy, 0));
  S.iceM = new THREE.MeshStandardMaterial({ color: 0xeef8ff, roughness: 0.16, metalness: 0, envMapIntensity: 1.2, emissive: 0x9fc9ee, emissiveIntensity: 0.22 }); S.iceBackM = new THREE.MeshBasicMaterial({ color: 0x1d4a86 });
  for (const m of S.jugAll) { const b = new THREE.Mesh(I.bG, S.iceBackM); b.visible = false; b.userData.noCast = true; m.add(b); m.userData.iceBack = b; m.userData.pill = { g: m.geometry, mat: m.material }; }
  S.water = [0, 1, 2, 3].map((j) => waterMesh(E, j ? 36 : 72)); S.rCrack = [0, 1, 2, 3].map(() => { const m = new THREE.Mesh(I.cG, S.iceM), b = new THREE.Mesh(I.bG, S.iceBackM); m.add(b); m.visible = false; m.userData.noCast = true; b.userData.noCast = true; E.scene.add(m); return { m, t: 9 }; }); }
function jugLook(ice) { if (!KIT.ice || !KIT.ice.pG) return; for (const m of S.jugs) { const u = m.userData; if (u.ice === ice && !u.broken) continue; u.broken = false; m.geometry = ice ? KIT.ice.pG : u.pill.g; m.material = ice ? S.iceM : u.pill.mat; u.iceBack.visible = ice; u.ice = ice; } }
const WATER_VS = 'uniform float uT, uLife, uA, uH; uniform vec3 uO, uN; attribute float aR; varying float vA;\n' +
  'void main() { float ph = fract(aR * 7.13 + uT * 1.7), t = ph * 0.75, born = uT - t; vec3 s = vec3(fract(aR * 31.7) - 0.5, 0.0, fract(aR * 57.3) - 0.5);' +
  ' vec3 p = uO + uN * (0.06 + 0.5 * t) + vec3(0.0, -0.25 * t - 4.9 * t * t, 0.0) + s * (0.04 + 0.22 * t);' +
  ' vec4 mv = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = (0.08 + 0.1 * t) * uH * projectionMatrix[1][1] * 0.5 / max(0.3, -mv.z);' +
  ' vA = uA * (1.0 - ph * 0.7) * step(0.0, born) * step(born, uLife); }';
const WATER_FS = 'varying float vA; void main() { vec2 c = gl_PointCoord - 0.5; float d = length(c), k = smoothstep(0.5, 0.15, d); if (k * vA < 0.02) discard; gl_FragColor = vec4(mix(vec3(0.2, 0.55, 0.95), vec3(0.85, 0.95, 1.0), smoothstep(0.35, 0.0, d)), k * vA); }';
function waterMesh(E, n) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('aR', new THREE.Float32BufferAttribute(Float32Array.from({ length: n }, (_, i) => (i + 0.5) / n), 1));
  const U = { uT: { value: 0 }, uLife: { value: 1 }, uA: { value: 0 }, uH: { value: 800 }, uO: { value: new THREE.Vector3() }, uN: { value: new THREE.Vector3(0, 0, -1) } };
  const o = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: U, vertexShader: WATER_VS, fragmentShader: WATER_FS, transparent: true, depthWrite: false, fog: false })); o.frustumCulled = false; o.visible = false; o.renderOrder = 30; o.userData.noCast = true; E.scene.add(o); return { o, U, splash: 0 }; }
function waterAt(j, at, life) { const W = S.water && S.water[j]; if (!W) return; prof(at.y, _pf); W.U.uO.value.copy(at); W.U.uN.value.set(0, _pf.ny, _pf.nz); W.U.uT.value = 0; W.U.uLife.value = life; W.U.uA.value = 1; W.o.visible = true; W.splash = 0.3; }
function waterTick(E, dt) { if (!S.water) return; const Hp = E.renderer.domElement.height;
  for (const W of S.water) { if (!W.o.visible) continue; const U = W.U; U.uT.value += dt; U.uH.value = Hp; if (U.uT.value > U.uLife.value + 0.8) W.o.visible = false;
    if (W.splash > 0 && (W.splash -= dt) <= 0) { W.splash = 0; const p = _v4.copy(U.uO.value); p.y -= 1.4; p.addScaledVector(U.uN.value, 0.6); E.spray.emit(p, 9, 0, 1.6, 0, 0.7, 0.05); } }
  for (const c of S.rCrack || []) { if (!c.m.visible) continue; c.t += dt; if (c.t > 1.6) { const s = c.m.scale.x - dt * 3; if (s <= 0.03) c.m.visible = false; else c.m.scale.setScalar(s); } } }
function rivalCrack(E, R, qi) { const j = R.lane, c = S.rCrack && S.rCrack[j]; if (!c || !E) return; const h = (R.hr + 2) * ROW, u0 = R.u + latAt(R, R.hr + 2), off = [ANS_X, 0, -ANS_X][Math.floor(hh(qi * 3.1 + R.lane) * 3)], mine = S.me.u + latAt(S.me, R.hr + 2), u = Math.abs(u0 + off - mine) < 2.8 ? u0 : u0 + off;   // (never beside my three answers, where it looks like a fourth: they reach 1.65 to each side of my route, his hole 0.64)
  const p = wp(u, h, seatZ(u, h, 0.3, 0.12), _v5).clone();
  const n = p.clone().project(E.camera); if (Math.abs(n.x) > 1.05 || Math.abs(n.y) > 1.05 || n.z > 1) return;   // (off screen: they just slip)
  c.m.position.copy(p); holdQuat(h, c.m.quaternion); c.m.scale.setScalar(jugK()); c.m.visible = true; c.t = 0; waterAt(j, c.m.localToWorld(KIT.ice.wo.clone()), 0.8); E.spray.emit(p, 6, 0, 0.6, 0, 0.5, 0.04); }
function brkTick(E, dt) {
  const b = S.brk; if (!b) return; b.t += dt; const J = b.J;
  if (b.t < 0.32) { J.quaternion.copy(b.q).multiply(_q.setFromAxisAngle(_v1.set(0, 0, 1), 0.08 * Math.sin(b.t * 70) * (1 - b.t / 0.32))); return; }   // (it shakes and cracks)
  if (b.ice) { if (!b.out) { b.out = true; J.quaternion.copy(b.q); J.geometry = KIT.ice.cG; J.userData.broken = true; /* (whole again when the next question takes it: jugLook) */ waterAt(0, J.localToWorld(KIT.ice.wo.clone()), 1.6); E.spray.emit(b.at, 8, 0, 0.8, 0, 0.6, 0.045); } if (b.t > 2.0 && !J.userData.fade) { J.userData.fade = true; J.userData.fadeDelay = 0; } if (b.t > 2.4) S.brk = null; return; }   // (v178: the ice cracks open, water pours out)
  if (!b.out) { b.out = true; J.visible = false; J.quaternion.copy(b.q); prof(b.at.y, _pf); S.crumble = { at: b.at, t: 0 };
    for (const s of S.shards) { s.m.position.copy(s.at).multiplyScalar(b.s).applyQuaternion(b.q).add(b.at); s.m.quaternion.copy(b.q); s.m.visible = true;
      _v2.copy(s.at).applyQuaternion(b.q).normalize(); s.v.copy(_v2).multiplyScalar(0.9 + 0.6 * Math.random()).add(_v3.set(0, _pf.ny, _pf.nz).multiplyScalar(1.2 + 0.8 * Math.random())); s.v.y += 1.2;
      s.w.set(Math.random() * 12 - 6, Math.random() * 12 - 6, Math.random() * 12 - 6); } }
  for (const s of S.shards) { s.v.y -= 9.8 * dt; s.m.position.addScaledVector(s.v, dt); s.m.rotation.x += s.w.x * dt; s.m.rotation.y += s.w.y * dt; s.m.rotation.z += s.w.z * dt; }
  if (b.t > 2.4) { for (const s of S.shards) s.m.visible = false; S.brk = null; }
}
// ---------- the third wrong: he falls; the rope catches him and lowers him to the ledge at the start of his zone; the hearts fill again ----------
const FALL_DROP = 3.2;   // (rows he drops before the rope holds him)
function startFall(E, C) {
  const to = secOf(C.hr) * SEC_R; C.fall = { from: C.hr - FR, to }; C.slipAt = null; C.shakeI = null; startMove(C, 'fall', 0.75);
  if (C === S.me) { S.falling = true; S.falls++; S.lowerTo = to; snd.fall(); E.shake(0.7); }
}
function landed(E) { S.falling = false; S.hearts = 3; if (S.H) S.H.reset(); if (S.Hown) snd.refill(); E.pop('UP AGAIN!', S.me.B.head.getWorldPosition(new THREE.Vector3()), 'good', 'hearts back'); }
// ---------- the safety ropes: each climber's rope from the harness up to the anchor on the next ledge (one instanced mesh, one draw) ----------
function buildRopes(E) {
  const g = new THREE.CylinderGeometry(0.012, 0.012, 1, 5, 1, true); g.translate(0, 0.5, 0);
  S.ropeIM = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ color: 0xffb21e, roughness: 0.6, emissive: 0x7a4200, emissiveIntensity: 0.3 }), 12);
  S.ropeIM.frustumCulled = false; S.ropeIM.userData.noCast = true; S.ropeIM.instanceMatrix.setUsage(THREE.DynamicDrawUsage); E.scene.add(S.ropeIM);
}
function ropeLine(C, a, b) { const La = Math.min(TOPR, (secOf(C.hr) + 1) * SEC_R); C.B.hips.getWorldPosition(a); prof(a.y, _pf); a.add(_tmp.set(0, -_pf.ny * 0.08, -_pf.nz * 0.08));   // (the harness: the front of the hips, toward the wall)
  wp(C.u + latAt(C, La), La * ROW + 0.04, 0.14, b); }
function climbRopeTick() {
  const IM = S.ropeIM; if (!IM) return; let n = 0;
  if (S.phase !== 'podium') for (const C of S.all) { if (!C.root.visible || C.st === 'summit' || C.fin || C.hr >= TOPR) continue;
    ropeLine(C, _v1, _v2); _v3.subVectors(_v2, _v1); const L = _v3.length(); if (L < 0.2) continue;
    // (a question open: the rope goes behind any answer pill it crosses (a gap over the pill), so a word like "I" never sits on a black line)
    let cuts = null; if (S.q && S.q.pos && Math.abs(_v3.y) > 0.05) for (const p of S.q.pos) { const tc = (p.y - _v1.y) / _v3.y; if (tc <= 0 || tc >= 1) continue;
      if (Math.hypot(_v1.x + _v3.x * tc - p.x, _v1.z + _v3.z * tc - p.z) > 0.18 * AS * jugK() + 0.12) continue; const h = 0.21 * jugK() / Math.abs(_v3.y); (cuts ||= []).push([tc - h, tc + h]); }
    // (v179, lead: the rope passes behind a question slab too (it ran over the words in the ice world): a gap where it crosses a slab's face)
    if (Math.abs(_v3.y) > 0.05) for (const QS of S.qsU || []) { if (!QS.grp.visible || !QS.H) continue; const P = QS.grp.position, k = QS.grp.scale.x / (QS.s || 1), hh = QS.H * k / 2 + 0.04, hw = QS.W * k / 2 + 0.04;
      const ta = (P.y - hh - _v1.y) / _v3.y, tb = (P.y + hh - _v1.y) / _v3.y, a = Math.max(0, Math.min(ta, tb)), b = Math.min(1, Math.max(ta, tb)); if (b <= a) continue;
      if (Math.abs(_v1.x + _v3.x * (a + b) / 2 - P.x) > hw) continue; (cuts ||= []).push([a, b]); }
    _q.setFromUnitVectors(_v4.set(0, 1, 0), _tmp.copy(_v3).multiplyScalar(1 / L));
    let t0 = 0; for (const [a, b] of [...(cuts || []).sort((x, y) => x[0] - y[0]), [1, 1]]) { const t1 = Math.min(1, Math.max(t0, a));
      if (t1 - t0 > 0.02 && n < 12) { _m.compose(_v5.copy(_v1).addScaledVector(_v3, t0), _q, _v4.set(1, L * (t1 - t0), 1)); IM.setMatrixAt(n++, _m); } t0 = Math.max(t0, Math.min(1, b)); } }
  IM.count = n; IM.instanceMatrix.needsUpdate = true;
}
// a stand-in for C2's hearts.js: three red hearts top right, a lost one grey
function stubHearts(n = 3) {
  const el = document.createElement('div'); el.id = 'clHearts'; el.style.cssText = 'position:fixed;right:10px;top:calc(124px + var(--safe-t, 0px));z-index:5;pointer-events:none;display:flex;gap:4px';
  const svg = '<svg viewBox="0 0 32 29" width="30" height="27"><path d="M16 28C7 21 0 15 0 8.5 0 3.5 4 0 8.5 0c3 0 5.6 1.6 7.5 4.2C17.9 1.6 20.5 0 23.5 0 28 0 32 3.5 32 8.5 32 15 25 21 16 28z" fill="currentColor" stroke="#fff" stroke-width="2"/></svg>';
  for (let i = 0; i < n; i++) { const h = document.createElement('div'); h.innerHTML = svg; h.style.cssText = 'color:#ff3b4f;transition:transform .25s,color .25s,opacity .25s;filter:drop-shadow(0 2px 0 rgba(0,0,0,.25))'; el.appendChild(h); }
  document.body.appendChild(el); const H = { left: n, el };
  const paint = () => [...el.children].forEach((h, i) => { const on = i < H.left; h.style.color = on ? '#ff3b4f' : '#7a7f8c'; h.style.opacity = on ? 1 : 0.55; });
  H.lose = () => { if (H.left > 0) { H.left--; const h = el.children[H.left]; h.style.transform = 'scale(1.5)'; setTimeout(() => { h.style.transform = ''; }, 250); } paint(); return H.left; };
  H.reset = () => { H.left = n; paint(); [...el.children].forEach((h, i) => setTimeout(() => { h.style.transform = 'scale(1.3)'; setTimeout(() => { h.style.transform = ''; }, 200); }, i * 140)); };
  H.set = (k) => { H.left = k; paint(); }; H.show = (b) => { el.style.display = b ? 'flex' : 'none'; }; H.dispose = () => el.remove(); return H;
}
function snowDrop(E) {   // three right in a row: loose leaves and twigs rain on the rival just above (or the nearest); on the friend too (their phone slows them)
  let best = null, bd = 1e9; for (const R of others()) { const d = R.hr - S.me.hr, sc = d >= 0 ? d : 1000 - d; if (!R.fin && sc < bd) { bd = sc; best = R; } }
  if (!best) return; if (best === S.friend) E.MP.send({ t: 'snow' }); else best.slowT = 1.0; const at = best.B.head.getWorldPosition(new THREE.Vector3());
  const sn = snowWorld(); gustFX(new THREE.Vector3(0.3, -1, 0), 0.5); for (let j = 0; j < 4; j++) E.spray.emit(at.clone().add(new THREE.Vector3(0, 0.8, 0)), 16, 0, -2, 0, 1.2, 0.14);
  E.banner(sn ? 'SNOW GUST!' : 'LEAF DROP!', `${best.name} slows down`, 1300);
}
// rivals: their own pace (rows a second), a pause at each question stop, then a leap (3 in 4) or a slip
const RREAD = [0, 5.6, 6.6, 4.9];   // (B2B, by lane: each rival's reading time from the moment its question is up (Rob, Bruno, Holly); what is left when they get there, they wait)
const rivOk = (R, qi) => hh(qi * 13.7 + R.lane * 3.3) < 0.75, rivalBrk = (R) => { if (R.crk != null) { R.hr += SP; rivalCrack(_E, R, R.crk); R.hr -= SP; R.crk = null; } };   // (the ice breaks as his axe leaves it)
function rivalTick(E, R, dt) {
  stepClimber(E, R, dt); if (R.crk != null && (R.st !== 'slip' || R.p * R.dur >= 0.32)) rivalBrk(R); if (R.fin || R.slowT > 0) return;
  if (R.st === 'stand' && R.hr === TOPR) { R.fin = true; R.finT = S.t; return; }
  if (R.st === 'stand' && (R.standT -= dt) <= 0) { startMove(R, 'grab', 0.5); return; }
  if (R.st !== 'idle') return;
  const qi = R.ai.qi; if (qi < NQ && R.hr === stopRow(qi)) { R.ai.wait = R.ai.wait ?? (B2B ? Math.max(0.15, RREAD[R.lane] * (0.75 + 0.5 * hh(qi * 7 + R.lane)) - (S.t - (R.ai.qT || 0)) - (rivOk(R, qi) ? 0 : 0.4)) : 0.6 + 1.3 * hh(qi * 7 + R.lane)); R.ai.wait -= dt; if (R.ai.wait > 0) return; R.ai.wait = null; R.ai.qi++; R.ai.qT = S.t + 0.6;
    const ok = rivOk(R, qi); R.boost = ok ? qBoost(B2B ? RREAD[R.lane] * (0.75 + 0.5 * hh(qi * 7 + R.lane)) : 99) : 1;   // (v177: their reading time sets their pace)
    if (ok) { const off = [ANS_X, 0, -ANS_X][Math.floor(hh(qi + R.lane) * 3)]; R.jugs.set(R.hr + 2, off); R.jugList.push([R.hr + 2, off]); R.hr += 2; startMove(R, 'dyno', 1.0); } else { const sw = swapOf(R); R.dropS = sw && sw.odd ? -leadOf(R.hr) : leadOf(R.hr); R.crk = WORLDS && secOf(R.hr) === 3 ? qi : null; R.hr -= SP; R.st = 'slip'; const n = dropClip(R); if (n) startMove(R, 'slip', R.mv.clips[n].dur); else { rivalBrk(R); startMove(R, 'slide', 0.9); } }   // (the hand-made drop: 0.4 s longer than the slide, so they answered that much sooner: the race keeps its pace)
    return; }
  // (a light catch-up: more than 12 rows from where they like to be, they speed up or ease off; inside that the questions decide)
  const gap = R.hr - S.me.hr - R.ai.bias, band = gap > 12 ? 0.8 : gap < -12 ? 1.25 : 1;
  const bo = R.boost || 1, md = Math.max(SP === 2 ? QB_MIN_DUR : QB_MIN_DUR / 2, (SP === 2 ? 0.8 : 0.42) / bo); if (R.ai.next == null) R.ai.next = Math.max(0, SP / (R.ai.rate * bo * band * (0.85 + 0.3 * hh(R.hr * 0.37 + R.lane))) - md);   // (rows a second as before: SP rows a move)
  R.ai.next -= dt; if (R.ai.next > 0) return; R.ai.next = null;
  if (isLedge(R.hr) && R.hr > 0) { startMove(R, 'mantle', 1.3); return; }
  const cyc = () => Math.max(md + 0.02, SP / (R.ai.rate * bo * band * (0.85 + 0.3 * hh(R.hr * 0.37 + R.lane)))), two = canBound(R, qi < NQ ? stopRow(qi) : 1e9); R.hr += SP; R.nr = SP; let d = md; if (two) { d += cyc(); R.hr += SP; R.nr = 2 * SP; } startMove(R, 'move', d); R.cyc = d - md + cyc(); climbPuff(R);
}

// (a moment he did not hold on through: he slips one move, as after a wrong answer, no heart lost)
function slipOff(C) { if (C.hr - SP <= FR || isLedge(C.hr - SP) || WD.bare(C, C.hr - SP)) return false; C.dropS = leadOf(C.hr); C.dropF = false; C.st = 'slip'; C.hr -= SP; const n = dropClip(C); C.shakeI = null; if (n) { const x = C.mv.clips[n].x; C.drop = { brk: x.break ?? 0.32, cat: x.catch ?? 0.8, lost: false, fall: false, quiet: true, r: null, at: null }; startMove(C, 'slip', C.mv.clips[n].dur); } else startMove(C, 'slide', 0.9); snd.scrape(); return true; }

export default {
  id: 'climb', blurb: 'Four worlds, one race to the top. Tap the right word!',
  look2: true, mood: WORLDS ? 'w1' : 'jungle', moodSeed: 2.1,
  light: { sunDir: [0.4, 0.75, 0.55], fog: [60, 320], env: 0.5, flakes: 0 },   // (mood.js turns this by the mood's azimuth: day and snowfall (+180°) light the wall from the climbers' side)
  bestShown: (s) => fmtClimb(s), bestKey: 'climb1',
  async build(E, prog) {
    // (the end card's game name: the engine's NAMES list has no climb yet, so it would be blank; put it back whenever the engine clears it)
    const kick = document.getElementById('endKick'); if (kick && !kick._climb) { kick._climb = true; new MutationObserver(() => { if (!kick.textContent.trim() && /[?&]sport=climb/.test(location.search)) kick.textContent = SUMMIT ? 'SUMMIT CLUB' : 'SUMMIT CLUB'; }).observe(kick, { childList: true, characterData: true, subtree: true }); kick.textContent = SUMMIT ? 'SUMMIT CLUB' : 'SUMMIT CLUB'; }
    THREE = E.THREE; initTmp(); initWorlds(); banWrap(E);
    // (the words go on the pills when the frame is drawn: the engine eases the camera after our update, so placed there they hung behind, on the pills' upper edge, while it climbed to the next question)
    E.scene.onBeforeRender = (r, sc, cam) => { if (cam !== E.camera || !S.wordT) return; S.wordT = false; if (S.q) wordTick(E); pickTick(E); if (S.q) wordLock(E); };
    prog(10, 'Raising the mountain…');
    if (CREW && RCH && MVC) for (const u of [mvURL('crew'), CREW5]) loadGLB(u).catch(() => {});   // (the clips on their way from the first moment on, not only when the climbers stand)
    const kit = loadKit(), world = makeWorld(E, S, { THREE, LOW, Q, KIT, ROW, LANES, ME, AS, SEC_R, TOPR, TOP, prof, wp });
    // with a friend (sports/mp.js): the friend climbs the route beside him (lane 2, Bruno's), the two computer climbers Rob and Holly the outer ones
    S.mp = !!(E.MP && E.MP.on); const RV = S.mp ? RIVALS.filter((r) => r.lane !== 2) : RIVALS;
    const [me, fr, ...rv] = await Promise.all([makeClimber(E, CREW ? CREW_F : FOX, ME, CREW ? CREW_N[ME] : 'Foxino').catch((e) => { if (!CREW) throw e; console.warn('crew', e); return makeClimber(E, FOX, ME, CREW_N[ME]); }), S.mp ? makeClimber(E, CREW ? CREW_F : FOX_FRIEND, 2, (E.MP.fname || 'Friend').toUpperCase(), false).catch((e) => { if (!CREW) throw e; return makeClimber(E, FOX_FRIEND, 2, (E.MP.fname || 'Friend').toUpperCase(), false); }) : null,
      ...RV.map((r) => makeClimber(E, CREW ? CREW_F : `climb-${r.file.split('-')[0]}${LOW ? '-m' : ''}`, r.lane, r.name, false).catch(() => makeClimber(E, r.file, r.lane, r.name, false)))]);   // (B4's climbers in climbing kit with the 20 clips, axes and crampons; the riders if they fail)   // (the others cast no shadow: the 100k budget)
    await kit; WD = S.WD = await world; if (!me.axeL) [me, fr, ...rv].forEach((C) => C && giveAxes(C)); prog(40, 'Chalking the holds…'); rockGrid(); buildHolds(E); buildQSlab(E); buildSnowGust(E); buildShards(E); buildRopes(E); WD.dress(KIT); ACT = makeAct(E, S, { THREE, ROW, TOPR, wp, LOW, isLand, startMove, leadOf, snd, over: overHead, nextStop: () => (S.qi < NQ ? myStop(S.qi) : TOPR + 9), slip: slipOff, rock: rockAt, W: { u0: LANES[ME] } }); if (NEWMV) { MV = makeMoves({ THREE, S, ROW, SP, FR, SIDE, prof, iz, IZ, FLY, LOOSE, leadOf, latAt, wristOn, holdPos, onRow, swapOf, isLedge, bare: (C, r) => WD.bare(C, r), dropClip, mvLeap, mvLeg, mvArm, rotWorld, mvSnap, mvRest, mvBlend, mvAxes, snd, SWT0, SWT }); MV.bake(me); } S.podSpots = WD.spots.map((v) => v.clone()); S.podSpot = WD.spot.clone();
    if (TOON && (KIT.toon || KIT.lp)) { E.renderer.toneMapping = THREE.NeutralToneMapping; if (KIT.lp) { const L = [me, fr, ...rv]; buildClimbShadow(E, L); lpLight(E, L); } else { if (E.sun) E.sun.castShadow = false; E.scene.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.userData.noCast = true; } }); } makeEdges(E); document.body.classList.add('clToon'); if (!document.getElementById('clToonCss')) { const st = document.createElement('style'); st.id = 'clToonCss'; st.textContent = WCSS; document.head.appendChild(st); } }
    { const mkH = await modOr('./hearts.js?v=1', 'makeHearts'); S.H = mkH ? mkH(3) : stubHearts(3); S.Hown = !mkH; S.H.show(false); S.hOn = false; }   // (C2's hearts make their own crack, pop and refill sounds)
    S.me = me; S.friend = fr; S.rivals = rv; rv.forEach((R, i) => { R.ai = { rate: RV[i].rate, bias: RV[i].bias, qi: 0 }; }); S.all = [me, ...(fr ? [fr] : []), ...rv]; for (const n of CREW ? CREW_N.map((n) => n.toLowerCase()) : ['foxino', 'rob', 'bruno', 'holly']) new Image().src = `ui/climb/face-${n}.webp?v=1`;   // (the race bar's faces, ready before Play)
    if (fr) {
      E.onMp = (m) => { if (m && m.t === 'snow' && S.phase === 'climb') { S.me.slowT = 1; E.banner('LEAVES!', `from ${fr.name}`, 1200); } };
      E.MP.onLost(() => { S.fLost = true; fr.root.visible = false; });
    }
    // input: a tap = one more move (queued); pressing and holding = cling on in the wind; a tap on an answer hold answers
    const ray = new THREE.Raycaster(), nd = new THREE.Vector2(), onBtn = (e) => e.target && e.target.closest && e.target.closest('button,.blabel,#card,a,input,#start,#end');
    const wake = () => { sndInit(); try { if (AC && AC.state === 'suspended') AC.resume(); } catch (e) {} }; addEventListener('pointerdown', wake); addEventListener('keydown', wake);   // (iOS: sound only after a tap)
    addEventListener('keydown', (e) => { if (S.q && S.q.far && /^[123]$/.test(e.key)) e.stopImmediatePropagation(); }, true);   // (landscape: no answer by key 1-3 while the words still wait)
    addEventListener('pointerdown', (e) => { if (S.phase !== 'climb' || onBtn(e)) return; S.held = true; S.downT = performance.now();
      if (S.q && !S.q.r && !S.q.far) { nd.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1); ray.setFromCamera(nd, E.camera); const hit = ray.intersectObjects(S.jugs.filter((m) => m.visible), false)[0]; if (hit) { S.FA.pass(hit.object.userData.k); return; } }
      S.taps = Math.min(3, S.taps + 1); });
    addEventListener('pointerup', () => { S.held = false; }); addEventListener('pointercancel', () => { S.held = false; });
    addEventListener('keydown', (e) => { if (S.phase !== 'climb') return; if (e.key === 'ArrowUp' || e.key === 'w') S.taps = Math.min(3, S.taps + 1); if (e.key === ' ') S.held = true; });
    addEventListener('keyup', (e) => { if (e.key === ' ') S.held = false; });
    S.FA = makeFastAsk(E, { total: NQ, burst: 'drops', gap: B2B ? 0.6 : 3 });
    prog(90, 'Roping up…'); this.reset(E); S.phWas = 'menu'; WD.phase('menu'); qsGuard(E); S.warmed = prewarm(E); domWarm(E);
    // (v176 light rock: the engine's answer flash (a 120 px inset glow at .55 alpha) washed the whole light frame green or red: the climb's own,
    //  a thin edge at .25 that fades a little faster; the engine's E.flash is only replaced here, so the other sports keep theirs; &softflash=0: the old one)
    if (CANYON && Q.get('softflash') !== '0') E.flash = (col) => { const f = document.getElementById('flash'); if (!f) return; const c = String(col).replace(/,\s*[\d.]+\)\s*$/, ',.25)');
      f.style.transition = 'none'; f.style.boxShadow = `inset 0 0 60px 8px ${c}`; f.style.opacity = '1'; void f.offsetWidth; f.style.transition = 'opacity .45s'; f.style.opacity = '0'; };
    // (BUG 232: both sound setups (climb's and the engine's, ~90 ms each: a new AudioContext opens the audio device, 2 s of noise is made) ran in the
    //  Play tap's frame; made here during the menu (they wait suspended), the tap only resumes them)
    if (Q.get('audwarm') !== '0') setTimeout(() => { try { sndInit(); } catch (e) {} import('/penalty/sound.js').then((m) => { try { m.unlock(); } catch (e) {} }).catch(() => {}); }, 1500);
    window.CLIMB = { QSR, jugK, wz: (u, h) => wz(u, h), rockAt: (u, h, a, b) => rockAt(u, h, a, b), iz, S, E, ACT, ROW, TOPR, SEC_R, NQ, B2B, stopRow, wp, KIT, WD, jump: (r, qi) => { const C = S.me; ACT.reset(); MYST = null; S.q = null; S.planN = false; if (S.FA) S.FA.reset(); S.jugAll.forEach((m) => { m.visible = false; m.userData.on = false; }); for (const U of S.qsU || []) { U.grp.visible = false; U.on = false; } C.fall = C.drop = null; C.hidden = C.hidOld = null; C.hr = r; C.st = 'idle'; C.p = 0; C.restT = 0; S.qi = qi ?? STOPS.filter((x) => x < r).length; S.lastAns = E.T; S.lookH = null; E.snapCam(); for (const R of S.rivals) { R.hr = 2 * Math.round((r - 4 + 3 * R.lane) / 2); R.st = 'idle'; R.ai.qi = STOPS.filter((x) => x < R.hr).length; } } };   // (after the warm-up draw: test tools start counting here)
  },
  reset(E) {
    if (S.podFog) { E.scene.fog.near = S.podFog[0]; E.scene.fog.far = S.podFog[1]; S.podFog = null; }   // (the climb's haze back)
    for (const C of S.all) { Object.assign(C, { hr: 0, st: 'stand', p: 0, standT: 0.3, fin: false, finT: 0, slowT: 0, queue: 0, hidden: null, hidOld: null, boost: 1, slipAt: null, shakeI: null, walk: 0, sway: 0, fall: null, crk: null, dropS: null }); C.jugs.clear(); C.jugList.length = 0; if (C.ai) Object.assign(C.ai, { qi: 0, qT: 0, wait: null, next: null }); }
    MYST = null; S.qCx = null; S.qOp = S.qMid = 0; if (S.me) { S.me.restH = null; S.me.drop = null; S.me.dropF = false; } Object.assign(S, { phase: 'menu', t: 0, qi: 0, q: null, lastAns: -99, lookH: null, held: false, taps: 0, finT: 0, crumble: null, sec: 0, botT: 0, autoT: 0, secShown: 0, hearts: 3, falls: 0, falling: false, lowerTo: null, zone: 1 });
    if (S.qsU) for (const U of S.qsU) { U.grp.visible = false; U.on = false; } if (S.H) S.H.set(3); if (S.brk) { S.brk = null; for (const s of S.shards) s.m.visible = false; }
    podHide(); for (const C of S.all) { C.pod = null; C.podT0 = null; }
    for (const W of S.water || []) W.o.visible = false; for (const c of S.rCrack || []) c.m.visible = false;
    S.jugAll.forEach((m) => { m.visible = false; m.userData.on = false; m.userData.fade = false; m.userData.fadeDelay = 0; }); if (S.FA) S.FA.reset();
    calmMood(E.moodc); if (E.moodc && E.moodc.to) E.moodc.to(WORLDS ? 'w1' : 'jungle', 0.01);
    for (const C of S.all) { if (MV) MV.cut(C); poseClimber(E, C, 0); } drawHolds(E); E.snapCam && E.snapCam(); S.planF = 0; S.planN = false; S.rush = false; ACT.reset(); WD.reset();
  },
  menu() { S.phase = 'menu'; },
  // the podium on the summit plateau: snow-capped steps, the four climbers by their finish, the flag and the clouds behind, a snow burst
  async podium(E) {
    const P = S.pod || buildPodium(E), est = (R) => (R.fin ? R.finT : S.sumEst && S.sumEst.has(R) ? S.sumEst.get(R) : estFin(R));   /* (T1: the order the bar showed as it faded) */
    const list = [{ C: S.me, t: S.finT, name: 'YOU' }, ...others().map((R) => ({ C: R, t: est(R), name: R.name.toUpperCase() }))].sort((a, b) => a.t - b.t);
    P.g.visible = true; ACT.reset(); S.phase = 'podium'; S.podT = 0; S.podFog = [E.scene.fog.near, E.scene.fog.far]; S.podList = list; S.podDone = false; if (S.H) { S.H.show(false); S.hOn = false; }
   
    for (const IM of [...S.holdIMs, ...(S.holdLo || []), S.jugIM]) IM.count = 0; for (const m of S.jugAll) m.visible = false;   // (the holds are below the edge now)
    E.snapCam();   // (a cut to the podium: a flight there would see the whole top of the mountain at once)
    list.forEach((e, i) => { const C = e.C; C.pod = { i, at: P.spots[Math.min(i, 3)].clone() }; C.root.visible = true; C.gearOn = false; for (const o of C.gear) o.visible = false; C.st = 'pod'; });
    for (let j = 0; j < 4; j++) setTimeout(() => { if (S.phase === 'podium') E.spray.emit(P.spots[0].clone().add(new THREE.Vector3(0, 2.6, 0)), 30, 0, 2.5, 0, 2.2, 0.12); }, j * 260);
    await E.wait(5.5); S.podDone = true; { const el = document.getElementById('clPod'); if (el) el.hidden = true; }
  },
  async run(E) {
    this.reset(E); S.phase = 'ready';
    E.banner('3', '', 700); await E.wait(0.8); E.banner('2', '', 700); await E.wait(0.8); E.banner('1', '', 700); await E.wait(0.8);
    E.banner('CLIMB!', SECS[0].name, 1100); if (!S.fog0) S.fog0 = [E.scene.fog.near, E.scene.fog.far]; S.fogK = SECS[0].fog || 1; S.phase = 'climb'; S.t = 0; S.banUntil = 2.4;   // (no question while a banner is up: it would cover the word holds)
    for (const C of S.all) startMove(C, 'grab', 0.5);
    await E.until(() => S.phase === 'summit');
    E.cine(true); E.sfx.cheer && E.sfx.cheer();
    const t = S.finT, rivalsT = others().map((R) => (R.fin ? R.finT : estFin(R)));
    const oth = others(); S.place = 1 + rivalsT.filter((x, j) => x < t - 0.05 || (Math.abs(x - t) <= 0.05 && oth[j] === S.friend && !E.MP.host)).length;   // (a dead heat with the friend: the host's phone counts first on both)
    E.banner(S.place === 1 ? 'SUMMIT!' : `${['', '1st', '2nd', '3rd', '4th'][S.place]} PLACE`, E.fmtTime(t), 2200);
    await E.wait(winClip(S.me) ? 4.2 : 3.4); E.cine(false);
    E.medalFor = () => [0, 3, 2, 1, 0][S.place] || 0;   // (a race: the medal goes by place, as in Aqua Islands; the card still says how many were right)
    E.finish({ score: Math.round(t * 10) / 10, shown: E.fmtTime(t), unit: 'to the summit', better: 'low', line: `${['', '1st', '2nd', '3rd', '4th'][S.place]} of 4 climbers` });
  },
  update(E, dt, rdt) {
    if (!S.me) return;
    if (S.phase !== S.phWas) { S.phWas = S.phase; WD.phase(S.phase); }
    if (S.phase === 'podium') { podTick(E, dt, rdt); if (S.ropeIM) S.ropeIM.count = 0; sndTick(E, rdt); WD.tick(dt, rdt); return; }
    const C = S.me; S.wind = windAt(C.bodyH);
    if (S.phase === 'climb') {
      S.t += dt;
      // the bot: taps three times a second, holds on through every gust
      if (BOT && BOT !== 'idle') { S.botT -= dt; if (S.botT <= 0) { S.botT = 0.33; if (!/[?&]notap=1/.test(location.search)) S.taps = Math.min(3, S.taps + 1); } S.held = !!S.hold && !/[?&]nohold=1/.test(location.search); }   /* (tests: &notap=1: his own pace) */
      stepClimber(E, C, dt); dropTick(E, C); if (S.planF !== S.falls) { S.planF = S.falls; S.planN = true; } if (S.planN && !C.fall && !S.q) { S.planN = false; if (S.qi < NQ && myStop(S.qi) - C.hr > STOP_FAR) replanStops(S.qi, C.hr); }   /* (after a fall the stops are planned again at once: the moments look at the next one) */
      ACT.tick(E, C, dt, rdt); const far = S.qi < NQ ? myStop(S.qi) - C.hr : 0, wait = !S.q && !C.fall && (ACT.wait(C) || far > STOP_GAP && far <= STOP_FAR);   /* (its board would hang out of the picture: he hurries nearer first) */ S.rush = S.hold ? 0 : wait || S.qi >= NQ && !S.q && !C.fall ? 1.95 : S.q && S.q.r ? (S.q.r.ok ? 1.65 : 1.2) : 0;   /* (nothing to read: he hurries) */
      if (C.st === 'stand' && C.hr === TOPR) { S.phase = 'summit'; S.finT = S.t; C.st = 'summit'; }
      else if (C.st === 'stand' && (C.standT -= dt) <= 0) { startMove(C, 'grab', 0.5); }
      // the question: up ASK_AHEAD rows before its stop, at least 3 s after the last answer, never in a gust
      const nextStop = S.qi < NQ ? myStop(S.qi) : 1e9;
      const slabs = S.jugAll.some((m) => m.visible && !m.userData.on) || !!(S.qsU && S.qsU.some((U) => U.grp.visible && !U.on)); if (!slabs) C.hidOld = null;   // (the last question's slabs gone: its holds come back)
      if (B2B) { if (!S.q && !wait && !C.fall && S.qi < NQ && S.FA.ready() && E.T - S.lastAns >= ASK_GAP && !(C.st === 'slip' && C.p * C.dur < DROP_ASK && dropClip(C))) askNow(E); }   // (B2B: the next one 0.6 s after the last (once the old slabs are gone), wherever he is, gusts and ledges or not)   // (B2B: the next one 0.6 s after the last, wherever he is, gusts and ledges or not)
      else if (!S.q && !C.fall && S.qi < 20 && C.hr >= nextStop - ASK_AHEAD && S.FA.ready() && S.t >= (S.banUntil || 0) && E.T - S.lastAns >= 3 && E.T - S.lastGust >= 2 && C.st !== 'stand') askNow(E);
      if (BOT === 'pat' && S.q && !S.q.r && !S.q.bot && E.T - S.q.t0 > 0.9) { S.q.bot = true; const pk = S.FA.botPick(); if (pk >= 0) S.FA.pass(PAT[S.q.i] === 'w' ? (pk + 1) % 3 : pk); }   // (before fastask's own bot answers, at 1.5 s)
      if (S.q && S.q.r) { if (C.hr < S.q.stop && !B2B) S.taps = 3; resolveQ(E); }   /* (B2B: an early answer keeps his pace: he takes the hold when he gets there) */   // (answered early: he hurries up to the stop, then leaps)
      // (BUG 227, landscape: a question asked with him still more than LS_NEAR rows under its holds (a section's first: 8-10) cannot frame him and
      //  readable words on the short screen: the strip comes up (the sentence can be read), the holds and their words wait, and he scrambles up at
      //  the tapped pace till he is near, so the wait costs no time; then the holds and words come up and the camera frames them)
      if (S.q) { const f = !B2B && !S.q.near && isLand() && S.q.A - C.hr > LS_NEAR; if (!f) S.q.near = true; S.q.far = f; if (f) S.taps = Math.max(S.taps, 1); }
      // the climbing: a queued tap goes at once (fast move), else he climbs slowly by himself; never past the next question's stop
      _E = E; if (S.q && S.q.r) qbSet(C, S.q);   // (v177: the pace from the answer on)
      const block = C.hr >= nextStop && !wait || !!S.hold;
      if (!block && wantMove(C)) {
        if (S.taps > 0) { S.taps = Math.max(0, S.taps - SP); doMove(C, true); }   // (spaced: a move takes two taps' worth, one tap still moves him)
        else { S.autoT += dt; if (S.autoT > (B2B ? AUTO_W : SP === 2 ? 1.25 : 0.45) / paceOf(C)) { S.autoT = 0; doMove(C, false); } }
      } else if (block) S.autoT = 0;
      brkTick(E, dt); S.zone = secOf(C.fall ? C.fall.to : C.hr) + 1;
      for (const R of S.rivals) rivalTick(E, R, dt); friendTick(E, dt);
      // a new section: its name, its mood
      if (WORLDS && S.fog0) { S.fogK = lerp(S.fogK || 1, SECS[S.secShown ?? 0].fog || 1, 1 - Math.exp(-dt / 1.2)); E.scene.fog.near = S.fog0[0] * S.fogK; E.scene.fog.far = S.fog0[1] * S.fogK; }   // (each world's own haze)
      const sec = secOf(C.hr); if (sec !== S.secShown && C.st === 'stand') {   // (standing on the ground or a ledge: the section that starts there)
        S.secShown = sec; WD.world(sec + 1); E.banner(WORLDS ? SECS[sec].name : `SECTION ${sec + 1}`, WORLDS ? `WORLD ${sec + 1} OF ${NSEC}` : SECS[sec].name, 1500); S.banUntil = S.t + 2.5; if (E.moodc && E.moodc.to && E.moodc.name !== SECS[sec].mood) E.moodc.to(SECS[sec].mood, 3); }   // (the same mood again: no call (mood.js rebuilds its reflections after each change: the sky drawn six times in that frame))
      E.hud(`${Math.max(0, Math.round(C.bodyH))} m`, `${placeNow()} · ${E.fmtTime(S.t)}`); E.progress(C.hr / TOPR);
    } else if (S.phase === 'summit') {
      C.walk = Math.min(winClip(C) ? WIN_W : 1.6, (C.walk || 0) + dt * 0.8); for (const R of S.rivals) rivalTick(E, R, dt); friendTick(E, dt);
    }
    // the wind: the body sways, the flag flaps
    const W = S.wind;
    for (const X of S.all) X.sway = X.st === 'idle' || X.st === 'move' ? Math.sin(E.T * (1.3 + X.lane * 0.1)) * 0.03 * (W + (MATCH ? 0.4 : 0)) * (X === C && S.held ? 0.3 : 1) : 0;   /* (v176: a little hang sway in still air too; the rope hangs from his hips and follows) */
    for (const X of S.all) if (X.root.visible) { poseClimber(E, X, dt); if (MV) MV.life(E, X, dt, rdt); }
    climbRopeTick(); qsRect(E); snowGustTick(E, rdt); waterTick(E, rdt); raceTick(E); climbShadowTick(); if (!!S.q !== !!S.askCls) { S.askCls = !!S.q; document.body.classList.toggle('clAsk', S.askCls); }   // (a question up: a banner moves up between the hearts and the answer holds)
    const fw = !!(S.q && (S.q.far || !S.q.r && S.qs && S.qs.on && S.qs.above));   /* (T1: a stop 28 rows up: its words sat at the screen's top ~1 s before their slab: they wait for it) */
    if (fw !== !!S.farCls) { S.farCls = fw; document.body.classList.toggle('clFar', S.farCls); }   // (landscape: the words wait till he is near)
    if (S.H) { const on = S.phase === 'climb' || S.phase === 'ready'; if (on !== S.hOn) { S.hOn = on; S.H.show(on); } }
    { const low = B2B && S.phase === 'climb'; if (low !== !!S.lowCls) { S.lowCls = low; document.body.classList.toggle('clLow', low);   // (B2B: a question is always up: the call-outs (wind, leaf drop, a section) go low and small, under him)
      if (!S.lowCss) { S.lowCss = 1; const st = document.createElement('style'); st.textContent = 'html[data-fx] body.clLow #banner,html[data-fx] body.clLow #banner.cm-lift{top:auto!important;bottom:calc(5% + env(safe-area-inset-bottom,0px));transform:translate(-50%,0);font-size:clamp(26px,8vw,46px)!important;animation:none}html[data-fx] body.clLow #banner small{font-size:.5em}@media (orientation:portrait){html[data-fx] body.clLow #banner,html[data-fx] body.clLow #banner.cm-lift{bottom:auto!important;top:var(--bnY,88%)!important}}@media (orientation:landscape){html[data-fx] body.clLow #banner,html[data-fx] body.clLow #banner.cm-lift{font-size:30px!important;bottom:calc(3% + env(safe-area-inset-bottom,0px))!important}}'; document.head.appendChild(st); } }
      if (low) banTick(E, C); }
    if (S.phase === 'climb' || S.phase === 'summit') {
      E.mpSend({ hr: C.hr, st: C.dropF ? 'idle' : C.st, p: +C.p.toFixed(3), dur: C.dur, nr: C.nr || SP, cy: +(C.cyc || 0).toFixed(2), fin: S.phase === 'summit', finT: S.finT, walk: C.walk || 0, jl: C.jugList, fl: C.fall ? [C.fall.from, C.fall.to] : 0, bo: +(C.boost || 1).toFixed(2) });
      E.send({ p: C.hr / TOPR, v: `${Math.max(0, Math.round(C.bodyH))} m` });   // (the lobby's party bar)
    }
    friendChip(E);
    for (const ev of S.chips) { const X = ev.C; if (!X.root.visible) continue; const at = ev.i < 2 ? (ev.i === 0 ? X.axeL : X.axeR).localToWorld(_v1.set(0.21, 0, -0.02)) : _v1.copy(X.tgt[ev.i].p);
      prof(at.y, _pf); E.spray.emit(at, X === C ? 9 : 5, _pf.ny * 1.2, 0.6 + _pf.ny * 0.4, _pf.nz * 1.2, 0.7, 0.045); if (X === C) snd.chip(ev.i < 2); }
    S.chips.length = 0;
    S.FA.update(rdt); drawHolds(E); sndTick(E, rdt); this.answerHolds(E, rdt);
    E.focusAt = C.root.position;
    this.camera(E, rdt); ACT.after(); WD.tick(dt, rdt); ACT.late(); S.wordT = true;
  },
  answerHolds(E, rdt) {
    if (S.ringM) S.ringM.opacity = 0.7 + 0.3 * Math.sin(E.T * 4.5); qsTick(rdt, E);
    if (S.ringM2) S.ringM2.color.setHex(0xffd23a).multiplyScalar(1.0 + 0.35 * (0.5 + 0.5 * Math.sin(E.T * 5)));   // (the yellow ring round the answer pills: a soft pulse)
    const wt = B2B && S.q && !S.q.r && S.me.hr === S.q.stop && S.me.st === 'idle'; S.waitK = cl((S.waitK || 0) + (wt ? 2 : -3) * rdt, 0, 1);   // (B2B: he is at the holds and waits for a word: they pulse harder)
    for (const m of S.jugAll) { const u = m.userData; if (u.on) { u.g = S.q && S.q.far ? 0 : Math.min(1, (u.g || 0) + rdt * 4); const s = u.g * (1 + (0.05 + 0.09 * S.waitK) * Math.sin(E.T * (5 + 2.5 * S.waitK) + u.k)); const jg = u.gr || 1; m.scale.set(s * jugK() * jg, s * jugK() * jg, s * jugZ()); continue; }
      if (u.fade) { if ((u.fadeDelay -= rdt) > 0) continue; const s = m.scale.x - rdt * 3; if (s <= 0.02) { m.visible = false; u.fade = false; } else m.scale.multiplyScalar(s / m.scale.x); } }
    if (S.crumble) { const c = S.crumble; if (c.t === 0) for (let j = 0; j < 3; j++) E.spray.emit(c.at, 10, 0, -1.5, 0, 0.8, 0.06); c.t += rdt; if (c.t > 1) S.crumble = null; }
  },
  camera(E, rdt) {
    const C = S.me, k = cl(C.bodyH / TOP, 0, 1), W = S.wind, top = S.phase === 'summit';
    // (lead, v180: after an outer answer he hangs a metre beside the route; the camera on him cut the open question's outer word off. An open question: the camera's middle is the board's;
    //  between the questions most of the way there, so nothing swings when the next one opens; in a fall it is his again. The wind hardly moves the camera while he reads)
    const qo = !!(S.q && !S.q.r && !S.q.far && !top), ez = (a, b, v) => a + (b - a) * Math.min(1, rdt * v), qc = (S.q ? S.q.pos[1].x : C.u) + (isLand() ? 0 : innerWidth < 380 ? 0.15 : 0.08);   /* (a few px off the race bar and its row of faces) */
    S.qCx = S.qCx == null ? qc : ez(S.qCx, qc, 3); S.qOp = ez(S.qOp || 0, qo ? 1 : 0, qo ? 5 : 2); S.qMid = ez(S.qMid || 0, B2B && S.phase === 'climb' && !C.fall ? QC_HOLD : 0, 2); const qm = QC_ON * (S.qMid + (1 - S.qMid) * S.qOp);
    const sway = (Math.sin(E.T * 1.1) * 0.25 * W) * (1 - 0.92 * QC_ON * S.qOp);
    // (with a friend near him on the wall: the camera moves over between the two and back, so the friend is always in the picture)
    const F = S.friend, fOn = !!F && !S.fLost && F.root.visible && Math.abs(F.bodyH - C.bodyH) < 9; const ft = !fOn ? 0 : S.q && !top && !isLand() ? 0.2 : 1; S.fMix = (S.fMix || 0) + (ft - (S.fMix || 0)) * Math.min(1, rdt * (ft < S.fMix ? 4 : 1.5));   // (portrait, a question up: his slab wins, the friend's chip says where the friend is: the lean put the slab against the race bar, its words at 15 px)
   
    const cx = lerp(lerp(C.root.position.x, S.qCx, qm), F ? F.root.position.x : 0, 0.42 * S.fMix), back = S.fMix * (1.0 + 0.15 * Math.abs((F ? F.bodyH : 0) - C.bodyH));
    const u = cx + CAM_SIDE + sway;   // (from his left and a little below, looking up past him: Michal's ref1)
    const qq = S.q && !S.q.far ? S.q : null;   // (a landscape question whose holds still wait: framed as between questions)
    const d0 = (top ? 7.5 : 3.7 + 0.4 * W + (qq ? 0.5 : 0) + (C.fall ? 0.7 : 0)) + back / lerp(ZWf(), ZQ, S.zMix || 0);   /* (the step back for a friend near him: as before, not scaled by the wide zoom: the wide view holds them both) */
    // (v176 lead: landscape, the first questions: low on the wall (k ~0.1) the camera sat ~1 m lower than from Q6 on and looked up steeply: the slab slanted,
    //  his head over the middle pill. A question in landscape frames from at least k 0.8's height, as Q12 does)
    S.farBack = (S.farBack || 0) + ((qq && !top && !isLand() ? cl((qq.A * ROW - C.bodyH - 6) * 0.6, 0, 1.8) : 0) - (S.farBack || 0)) * Math.min(1, rdt * 3);   // (a stop 28 rows up: he hung off the bottom edge)
    const kc = qq && !top && isLand() ? Math.max(k, LS_K0) : k;
    const pos = wp(u, (S.lookH ?? C.bodyH) - CAM_LOW - (S.lsLow || 0) + 0.8 * kc, d0 + (S.lsD || 0) + S.farBack, new THREE.Vector3()); pos.y += 1.4 * kc;   // (close, as in Michal's ref1: he and the three holds fill the picture)
    // (a question: the camera frames him and the three answer holds; else it looks a little above him, more down the drop the higher he is)
    // (C3 WIP, ported by the lead for v171: if the hearts or the question strip cover an answer hold, the camera looks a little higher until they clear)
    const LD = isLand(); if (S.q && !top && !LD) { let lim = 0; for (const id of ['hrtRow', 'faStrip']) { const el = document.getElementById(id); if (el) { const r = el.getBoundingClientRect(); if (r.height) lim = Math.max(lim, r.bottom); } } lim += 10;
      let y0 = 1e9; for (const p of S.q.pos) { _v1.copy(p).add(_tmp.set(0, 0.16, 0)).project(E.camera); y0 = Math.min(y0, (-_v1.y * 0.5 + 0.5) * innerHeight); }
      if (S.q.top) for (const p of S.q.top) { _v1.copy(p).project(E.camera); y0 = Math.min(y0, (-_v1.y * 0.5 + 0.5) * innerHeight); }   // (v176: the question slab over them)
      S.askLift = cl((S.askLift || 0) + (y0 < lim ? 4.5 : y0 > lim + 70 ? -0.5 : 0) * rdt, 0, 1.6); } else S.askLift = Math.max(0, (S.askLift || 0) - rdt);
    if (qq && !top && !LD && qq !== S.ptQ) { S.ptQ = qq; S.lsGlide = 0.6; }   // (portrait too: a new question, the camera heads for it at once: the first half second had the slab at the screen's top edge)
    // (v171: while the camera lifts, a word that is still under the hearts wins: the hearts fade back behind it)
    { const hr = document.getElementById('hrtRow'); if (hr) { if (!S.hDimCss) { S.hDimCss = 1; const st = document.createElement('style'); st.textContent = '#hrtRow.hDim:not(.off){opacity:.28;z-index:2}'; document.head.appendChild(st); }
      let hit = false; if (S.q) { const H = hr.getBoundingClientRect(); for (const w of document.querySelectorAll('.faW.on')) { const r = w.getBoundingClientRect(); if (r.width && r.left < H.right && r.right > H.left && r.top < H.bottom && r.bottom > H.top) { hit = true; break; } } }
      if (hit !== !!S.hDim) { S.hDim = hit; hr.classList.toggle('hDim', hit); } } }
    // (BUG 227, landscape: the short screen cannot hold him and the answer row as portrait frames them. A framer of its own, from where things
    //  land on screen: during a question the pills' tops and his head and shoulders share the band under the strip, as close as fits;
    //  between questions all of him sits in the lower middle. Portrait never runs it: its offsets ease back to zero.)
    if (LD && !top && S.phase === 'climb' && E.camera) { const H = innerHeight, sy = (p) => (-p.project(E.camera).y * 0.5 + 0.5) * H;
      if (qq) { const fresh = qq !== S.lsQ; if (fresh) { S.lsQ = qq; S.lsGlide = 0.7; } lsFrame(E, C, u, cx, kc, d0, fresh ? 160 : 1, fresh ? 0.05 : Math.min(0.1, rdt * 2)); }
      else { const yHt = sy(C.B.head.getWorldPosition(_v1).add(_tmp.set(0, 0.2, 0))), yF = Math.max(sy(C.B.footL.getWorldPosition(_v1)), sy(C.B.footR.getWorldPosition(_v1)));
        const e = (0.6 * H - (yHt + yF) / 2) / H, span = (yF - yHt) / H, m = Math.min(yHt - 0.18 * H, 0.95 * H - yF) / H;
        S.lsLowX = Math.max(0, (S.lsLowX || 0) - 0.8 * rdt); S.lsLow = (S.lsLow || 0) * Math.max(0, 1 - rdt * 2);
        S.lsLift = cl((S.lsLift || 0) + cl(e, -0.3, 0.3) * 6 * rdt, -4, 4);
        S.lsD = cl((S.lsD || 0) + (m < 0.02 || span > 0.62 ? 1.4 : m > 0.06 && span < 0.45 ? -1.2 : 0) * rdt, -1.3, 1.6); } }
    else if (!LD || top) { S.lsLift = (S.lsLift || 0) * Math.max(0, 1 - rdt * 3); S.lsD = (S.lsD || 0) * Math.max(0, 1 - rdt * 3); S.lsLow = (S.lsLow || 0) * Math.max(0, 1 - rdt * 3); S.lsLowX = 0; }
    const qh = (qq ? (qq.A * ROW + C.bodyH) / 2 + 0.25 : C.bodyH + 1.0 - 1.2 * k + AHEAD) + (S.askLift || 0) + (S.lsLift || 0);
    const gl = (S.lsGlide = Math.max(0, (S.lsGlide || 0) - rdt)) > 0;   // (landscape, the first 0.7 s of a question: the camera heads for its framing quickly)
    S.lookH = S.lookH == null ? qh : S.lookH + (qh - S.lookH) * Math.min(1, rdt * (C.fall ? 7 : gl ? 6 : 2.5));
    const look = wp(cx + 0.15 + (qq ? 0.1 : 0), S.lookH, 0, new THREE.Vector3());   // (him in the middle, both side answer holds in view)
    // (the summit: the plateau's normal points up, so the wall camera would look straight down on his helmet; instead it hangs out over the drop
    // a little below him and looks up past him at the flag, the ridge and the sky)
    S.zMix = (S.zMix || 0) + ((qq ? 1 : 0) - (S.zMix || 0)) * Math.min(1, rdt * 5);
    // (B2B: the next holds come up 4-6 m over him: the camera steps back while they are far and comes in as he climbs to them, both always in the picture)
    S.zFar = (S.zFar || 0) + ((B2B && qq ? cl((qq.A - C.hr - 4) / 9, 0, 1) : 0) - (S.zFar || 0)) * Math.min(1, rdt * 2);
    zoomOut(pos, look, lerp(lerp(ZWf(), ZQ, S.zMix), ZFAR(), S.zFar)); pos.y = camFloor(pos.y);   // (v173: wide; a question zooms in a little)
    if (S.phase === 'menu' || S.phase === 'ready') { pos.set(C.root.position.x + 1.2, 2.2, -7.5); look.set(C.root.position.x, 1.8, 0); }
    if (C.st === 'dyno' && !top) { const n = Math.sin(Math.PI * cl(C.p / 0.9, 0, 1)) * 0.42 * ((C.jugs.get(C.hr) || 0) > latAt(C, C.hr - 2) ? -1 : 1), x = pos.x - look.x, z = pos.z - look.z, c = Math.cos(n), d = Math.sin(n); pos.x = look.x + x * c + z * d; pos.z = look.z - x * d + z * c; pos.y -= 0.5 * Math.abs(n); }   // (a right answer: the camera swings round him a little while he flies: the depth shows)
    const v = S.phase === 'climb' ? ACT.look(C, rdt) : top ? ACT.top(C, rdt) : null, fov = (f) => { E.camera.fov = isLand() ? f * 0.78 : f; E.camera.updateProjectionMatrix(); };
    if (v) { E.cam(v.pos, v.look, v.k, v.fov); if (v.cut) { E.snapCam(); fov(v.fov); } return; }
    if (ACT.K.back) { E.snapCam(); fov(58); }
    E.cam(pos, look, gl ? 7 : 4, 58);
  },
};
// (v173, Michal: "a vertical bar on the side so you can see how your opponents doing": the race up the left edge in place of the bottom bar.
//  The start ledge at the bottom, the summit flag at the top, the five zones as bands; a round face per climber (a picture of its own model on its
//  colour: ui/climb/face-*.webp, drawn once offline from the game's models, so the bar costs no triangles), Foxino's bigger with a white ring; each with its place. Heights from bodyH, so a fall slides down the bar)
const RACE_C = CREW ? Object.fromEntries(CREW_N.map((n, i) => [n, hexS(CREW_C[i])])) : { Foxino: '#ffb321', Rob: '#e8423a', Bruno: '#3d9be9', Holly: '#ff6fae' }, ZONE_C = SUMMIT ? ['linear-gradient(0deg,#b2b6af 0 70%,#87ca3b 70% 100%)', 'linear-gradient(0deg,#f69b6b 0 70%,#ffc18c 70% 100%)', 'linear-gradient(0deg,#535e73 0 70%,#f5fbff 70% 100%)', 'linear-gradient(0deg,#72c7f7 0 70%,#e2ffff 70% 100%)'] : WORLDS ? ['#5cb847', '#f0bf8f', 'linear-gradient(0deg,#6b707a 0 72%,#f4f7fb 72% 100%)', '#7fbcec'] : ['#9a7442', '#63b548', '#b1a893', '#2f9a5e', '#ffcd3c'];   // (v178: the four worlds: grass, desert peach, snowy grey with its white cap, ice)
const RCSS = `html[data-fx] #banner{z-index:6}#clRace{position:fixed;left:calc(4px + env(safe-area-inset-left,0px));top:var(--rT);bottom:var(--rB);width:56px;z-index:4;pointer-events:none;opacity:0;visibility:hidden;transition:opacity .45s,visibility 0s .45s}
body.clRace #clRace{opacity:1;visibility:visible;transition:opacity .25s} body.clNoProg #prog{display:none !important}
#clRace .trk{position:absolute;left:15px;top:0;bottom:0;width:12px;border-radius:7px;overflow:hidden;box-shadow:0 0 0 2.5px #fff,0 2px 7px rgba(0,0,0,.4);display:flex;flex-direction:column-reverse}
#clRace .trk i{flex:1} #clRace .trk i+i{border-bottom:${WORLDS ? '2.5px solid #1d1640' : '2px solid rgba(255,255,255,.75)'}}
#clRace .flg{position:absolute;left:19px;top:-25px;width:22px;height:24px}
#clRace .mk{position:absolute;left:0;top:0;width:26px;height:26px;border-radius:50%;background:var(--c) center/cover no-repeat;box-shadow:0 0 0 2.5px var(--c),0 2px 5px rgba(0,0,0,.45);will-change:transform}
#clRace .mk.me{width:34px;height:34px;box-shadow:0 0 0 3px #fff,0 0 0 5px var(--c),0 2px 6px rgba(0,0,0,.5);z-index:3}
#clRace .mk b{position:absolute;right:-7px;bottom:-6px;min-width:15px;height:15px;padding:0 2px;box-sizing:border-box;border-radius:8px;background:#1d1640;color:#fff;font:900 10px/15px ${WFONT};text-align:center;box-shadow:0 0 0 1.5px #fff}
#clRace .mk.me b{min-width:18px;height:18px;font-size:12px;line-height:18px;border-radius:9px;right:-8px;bottom:-7px}`;
function raceTick(E) {
  const on = (S.phase === 'climb' || S.phase === 'ready') && !!S.me; if (on !== !!S.rOn) { S.rOn = on; document.body.classList.toggle('clRace', on); if (on) document.body.classList.add('clNoProg'); }   // (off from the summit camera on: it faded over the podium's labels)
  if (!on) { const B0 = S.race; if (B0 && S.phase === 'summit' && !B0.finP) { B0.finP = true; const L0 = B0.mk.filter((k) => k.vis); S.sumEst = new Map(); for (const R of others()) if (!R.fin) S.sumEst.set(R, estFin(R)); const tf = (C) => (C === S.me ? S.finT : C.fin ? C.finT : S.sumEst.get(C) ?? 1e9);   /* (T1: unfinished climbers by guessed finish, as the podium) */
    for (const k of L0) { let p = 1; for (const o of L0) if (o !== k && (tf(o.C) < tf(k.C) || tf(o.C) === tf(k.C) && B0.mk.indexOf(o) < B0.mk.indexOf(k))) p++;   /* (T1 nit: a tie: the list's order, each place once) */ const ps = String(p); if (ps !== k.p) { k.p = ps; k.b.textContent = ps; } } } return; }   // (T1: the badges in finish order while the bar fades)
  let B = S.race; if (B) B.finP = false; S.sumEst = null;
  if (!B) { if (!document.getElementById('clRaceCss')) { const st = document.createElement('style'); st.id = 'clRaceCss'; st.textContent = RCSS; document.head.appendChild(st); }
    const el = document.createElement('div'); el.id = 'clRace'; el.innerHTML = '<div class="trk">' + ZONE_C.map((c) => `<i style="background:${c}"></i>`).join('') + '</div><svg class="flg" viewBox="0 0 22 24"><rect x="1" y="1" width="3" height="23" rx="1.5" fill="#fff" stroke="#1d1640" stroke-width="1.2"/><path d="M4 2 L21 7 L4 12 Z" fill="#ff4d3a" stroke="#1d1640" stroke-width="1.2" stroke-linejoin="round"/></svg>';
    document.body.appendChild(el); B = S.race = { el, h: 0, mk: [] };
    for (const C of S.all) { const me = C === S.me, hex = CREW ? hexS(CREW_C[C.lane]) : me ? RACE_C.Foxino : C === S.friend ? '#d63bd0' : RACE_C[C.name] || '#8a8aa0', m = document.createElement('div'); m.className = 'mk' + (me ? ' me' : ''); m.style.setProperty('--c', hex);
      m.innerHTML = '<b></b>'; const fn = CREW ? CREW_N[C.lane].toLowerCase() : me || C === S.friend ? 'foxino' : RACE_C[C.name] ? C.name.toLowerCase() : ''; if (fn) m.style.backgroundImage = `url(ui/climb/face-${fn}.webp?v=1)`; el.appendChild(m); B.mk.push({ C, m, b: m.firstChild, r: me ? 17 : 13, hex, y: -1, x: -1, p: '' }); } }
  // (the top (its flag 25 px higher) below LEAVE and a two-line question strip (portrait: to ~120 px; landscape: the strip starts right of it); the bottom clear of the edge)
  const W = innerWidth, H = innerHeight, land = isLand(), tT = Math.round(land ? Math.max(104, 0.27 * H) : Math.max(152, 0.18 * H)), tB = Math.round(land ? 22 : Math.max(40, 0.06 * H));
  if (B.tT !== tT || B.tB !== tB || B.W !== W || B.H !== H) { B.tT = tT; B.tB = tB; B.W = W; B.H = H; B.el.style.setProperty('--rT', tT + 'px'); B.el.style.setProperty('--rB', tB + 'px'); B.h = H - tT - tB; }
  const list = B.mk.filter((k) => k.C.root.visible && !(k.C === S.friend && S.fLost));
  for (const k of B.mk) { const C = k.C, f = C.fin || (C === S.me && S.phase === 'summit') ? 1 : cl((C.bodyH - 0.45) / (TOP - 0.45), 0, 1); k.ty = (1 - f) * B.h; k.dx = 0;
    let p = 1; for (const o of list) if (o !== k && (ahead(o.C, C) || !ahead(C, o.C) && (o.C.bodyH > C.bodyH || o.C.bodyH === C.bodyH && B.mk.indexOf(o) < B.mk.indexOf(k)))) p++;   /* (T1 nit: level: the higher, then the list's order: each place once) */ const ps = String(p); if (ps !== k.p) { k.p = ps; k.b.textContent = ps; } }
  // (faces at the same height step out to the right, up to four columns; the left ones on top so each place badge shows)
  // (BUG 233: on a narrow screen (360 px) the faces and their steps are smaller: four bunched reach x ~95, not 119)
  B.s = land ? 1 : cl(W / 430, 0.8, 1);
  // (the pills, words and strip on screen, read every 4th frame while a question is up: a face over one of them fades)
  B.fr = (B.fr || 0) + 1; if (B.fr % 4 === 1) { const rr = []; if (S.q || S.jugAll.some((m) => m.visible)) for (const e of document.querySelectorAll(S.q ? '.faW.on' : '.faW'))   /* (BUG 236: also while the last question's slabs and words fade out) */ { const r = e.getBoundingClientRect(); if (r.width) rr.push([r.left, r.top, r.right, r.bottom]); } if (S.qsRect) rr.push(S.qsRect); B.rects = rr; const er = B.el.getBoundingClientRect(); B.x0 = er.left; B.tOp = rr.some((r) => r[0] < er.left + 32 && r[2] > er.left + 10 && r[3] > er.top - 26 && r[1] < er.bottom) ? 0.25 : 1;   /* (a word over the bar's track or flag: they fade too) */
    // (BUG 234: the strip (landscape: it starts beside the bar's top) keeps the faces below its bottom while it shows)
    const st = document.getElementById('faStrip'), r = st && st.getBoundingClientRect(); B.sb = r && r.width && r.height && r.left < B.x0 + 21 + 74 * B.s + 30 ? r.bottom + 3 - tT : -1e9; }
  B.x0 = B.x0 ?? 4; B.rects = B.rects || []; if ((B.tOp ?? 1) !== (B.tOp0 ?? 1)) { B.tOp0 = B.tOp; for (const e of B.el.querySelectorAll('.trk,.flg')) e.style.opacity = B.tOp; }
  const srt = list.slice().sort((a, b) => (b.C === S.me) - (a.C === S.me) || a.ty - b.ty), XS = [0, 26, 50, 74]; for (let i = 0; i < srt.length; i++) { let c = 0; while (c < 3 && srt.slice(0, i).some((o) => o.col === c && Math.abs(srt[i].ty - o.ty) < (srt[i].r + o.r) * B.s + 6)) c++; srt[i].col = c; srt[i].dx = XS[c]; const z = srt[i].C === S.me ? 9 : 8 - c; if (srt[i].z !== z) { srt[i].z = z; srt[i].m.style.zIndex = z; } }
  for (const k of B.mk) { const vis = list.includes(k); if (vis !== k.vis) { k.vis = vis; k.m.style.display = vis ? '' : 'none'; } if (!vis) continue;
    const rs = k.r * B.s, x = 21 - rs + k.dx * B.s, y = Math.max(k.ty - rs, k.dx > 0 ? B.sb : -1e9); if (Math.abs(x - k.x) > 0.2 || Math.abs(y - k.y) > 0.2 || k.sc !== B.s) { k.x = x; k.y = y; k.sc = B.s; k.m.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) scale(${B.s})`; }
    // (BUG 233: a face (with its badge) over a pill, a word or the question strip fades to a quarter, behind the words)
    const L = B.x0 + x, T = tT + y, d = 2 * rs, hit = B.rects.some((r) => L < r[2] && L + d + 8 * B.s > r[0] && T < r[3] && T + d + 7 * B.s > r[1]), op = hit ? 0.25 : 1; if (k.op !== op) { k.op = op; k.m.style.opacity = op; } } }
function others() { return [...S.rivals, ...(S.friend && !S.fLost ? [S.friend] : [])]; }
// (a falling climber counts from where its body is now (as its face on the race bar), never below the row the fall ends on: hr drops only when the
//  rope has stopped, ~1 s later; so the place changes as the falling face passes another climber, on the bar and in the HUD alike)
const estFin = (R) => S.t + (TOPR - R.hr) / ((R.ai ? R.ai.rate : 2.2) * (R.boost || 1)) + (B2B ? 1.4 : 2.7) * (NQ - (R.ai ? R.ai.qi : B2B ? qDone(R.hr) : Math.floor(R.hr / 15)));   // (an unfinished climber's guessed finish time: the podium ranks by it)
const finAt = (C) => (C === S.me ? (S.phase === 'summit' || S.phase === 'podium' ? S.finT : null) : C.fin ? C.finT : null);   // (when a climber reached the top, else null: finishers rank by it)
const ahead = (A, B) => { const fa = finAt(A), fb = finAt(B); return fa != null ? fb == null || fa < fb : fb == null && rowNow(A) > rowNow(B); };   // (A is placed before B)
const rowNow = (C) => (C.fall && C.fall.to != null ? Math.min(C.hr, Math.max(C.fall.to, C.bodyH / ROW + FR)) : C.hr);
function placeNow() { let p = 1; for (const R of others()) if (ahead(R, S.me)) p++; return ['', '1st', '2nd', '3rd', '4th'][p]; }
// the friend: their phone sends where they are ~10 times a second; between two messages their move plays on here
function friendTick(E, dt) {
  const X = S.friend; if (!X || S.fLost) return; const F = E.mpFriend;
  if (F && F.at !== S.fAt && F.hr != null) {
    const nm = F.st === 'move' && (X.st !== 'move' || F.hr !== X.hr); S.fAt = F.at; Object.assign(X, { boost: F.bo || 1, hr: F.hr, st: F.st, p: F.p, dur: F.dur || 0.5, nr: F.nr || SP, cyc: F.cy || 1, fin: !!F.fin, finT: F.finT || 0, walk: F.walk || 0, fall: F.fl ? { from: F.fl[0], to: F.fl[1] } : null });
    if ((X.st === 'fall' || X.st === 'lower') && !X.fall) X.st = 'idle'; if (nm) climbPuff(X);
    if (F.jl && F.jl.length !== X.jugList.length) { X.jugList = F.jl.map((a) => a.slice()); X.jugs = new Map(X.jugList); }
  } else if (['move', 'dyno', 'gap', 'brace', 'slip', 'slide', 'mantle', 'grab', 'shake', 'fall', 'lower'].includes(X.st)) X.p = Math.min(0.999, X.p + dt / X.dur);
  X.restT = X.st === 'idle' || X.st === 'stand' ? X.restT + dt : 0;   // (how long he has been waiting: he lives like the others)
}
const PCX = -0.3, PLX = 1.2, PCY = +(Q.get('pcy') ?? 7.2), PCZ = +(Q.get('pcz') ?? 9.4), PLY = +(Q.get('ply') ?? 0), PLZ = +(Q.get('plz') ?? -10);   // (high behind the steps, looking down over them and the lip (3 m on) into the valley: ref9)
function buildPodium(E) {
  if (S.podSpots) { const g = new THREE.Group(); E.scene.add(g); S.pod = { g, P0: S.podSpot.clone(), spots: S.podSpots.map((v) => v.clone()) }; return S.pod; }   // (B3's stone steps on the summit: their empties are where each stands)
}
function podHide() { if (S.pod) S.pod.g.visible = false; const el = document.getElementById('clPod'); if (el) el.hidden = true; }
// on the podium: standing on his step facing the camera; Foxino plays his cheer (or stands if not 1st), the others wave with IK (their rest pose is a T)
function podTick(E, dt, rdt) {
  S.podT += rdt; const P = S.pod;
  if (S.podFog) { const f = 1 + 1.6 * sstep(0, 1.2, S.podT); E.scene.fog.near = S.podFog[0] * f; E.scene.fog.far = S.podFog[1] * f; }   // (the haze lifts over the valley)
  for (const e of S.podList) { const C = e.C, R = C.root, i = C.pod.i; R.quaternion.identity(); R.position.copy(C.pod.at); R.position.y -= 0.055;   /* (their boots on the step: Blender B's check) */
    if (MV) { MV.undo(C); if (C.podT0 == null) MV.cut(C); }
    if (C.mixer) { clipSet(C, i < 3 ? 'cheer_summit' : 'ledge_idle', null); if (C.podT0 == null) { C.podT0 = 1; if (i > 0 && C.acts.cheer_summit) C.acts.cheer_summit.time = i * 0.37; } C.mixer.update(dt); C.B.hips.position.copy(C.hipsRest); R.updateMatrixWorld(true); if (MV) MV.life(E, C, dt, rdt); continue; }
    for (const [b, q] of C.rest) b.quaternion.copy(q); R.updateMatrixWorld(true);
    // (arms: a V over the head, 4th place arms down)
    const B = C.B, up = i < 3; for (const [arm, fore, hand, s] of [[B.armL, B.foreL, B.handL, 1], [B.armR, B.foreR, B.handR, -1]]) { arm.getWorldPosition(_v1);
      const w = up ? Math.sin(S.podT * 7 + s) * 0.08 : 0; PL[0].copy(_v1).add(_tmp.set(s * (up ? 0.32 + w : 0.1), up ? 0.55 : -0.48, up ? 0.1 : 0.05)); PL[1].copy(_v1).add(_tmp.set(s * 0.5, up ? 0 : -0.2, -0.3)); ik2(arm, fore, hand, PL[0], PL[1], 1); }
    for (const [leg, knee, foot, s] of [[B.legL, B.kneeL, B.footL, 1], [B.legR, B.kneeR, B.footR, -1]]) { leg.getWorldPosition(_v1); PL[2].set(_v1.x + s * 0.03, C.pod.at.y + 0.09, _v1.z); PL[3].copy(_v1).add(_tmp.set(0, -0.2, 0.6)); ik2(leg, knee, foot, PL[2], PL[3], 1); }
    if (B.toeL) aim(B.footL, B.toeL, FL.set(0, -0.05, 1).normalize()); if (B.toeR) aim(B.footR, B.toeR, FL); }   // (straight legs on the step, whatever the rider's rest pose)
  // the camera: high behind the steps (they face it), a slow push in; past them the lip and the jungle valley (ref9)
  const k = sstep(0, 4, S.podT), LS = isLand(), cp = _v2.copy(P.P0).add(LS ? _tmp.set(PCX + 0.3 - 0.3 * k, 3.1 - 0.1 * k, 7.4 - 0.6 * k) : _tmp.set(PCX + 0.3 - 0.3 * k, PCY - 0.2 * k, PCZ - 1.0 * k)), lk = _v3.copy(P.P0).add(LS ? _tmp.set(0.1, 1.15, 0) : _tmp.set(PLX, PLY, PLZ)); E.cam(cp.clone(), lk.clone(), 3, 50);   // (turned a little toward the open valley and the low sun, away from the big tower)
  // the names over the heads
  let el = document.getElementById('clPod'); if (!el) { el = document.createElement('div'); el.id = 'clPod'; el.style.cssText = 'position:fixed;inset:0;z-index:3;pointer-events:none'; document.body.appendChild(el); for (let j = 0; j < 4; j++) { const d = document.createElement('div'); d.style.cssText = 'position:absolute;left:0;top:0;padding:4px 10px;border-radius:14px;color:#fff;font:400 16px/1.1 "Lilita One",sans-serif;box-shadow:0 3px 0 rgba(0,0,0,.2);white-space:nowrap;will-change:transform'; el.appendChild(d); } }
  el.hidden = !!S.podDone; if (!S.podDone) S.podList.forEach((e, j) => { const d = el.children[j], v = e.C.B.head.getWorldPosition(_v1); v.y += LS ? 0.42 : 0.75; v.project(E.camera); if (d._l !== LS) { d._l = LS; d.style.fontSize = LS ? '12px' : '16px'; d.style.padding = LS ? '2px 7px' : '4px 10px'; } const txt = `${['1st', '2nd', '3rd', '4th'][j]} ${e.name}`; if (d._t !== txt) { d.textContent = txt; d._t = txt; d.style.background = ['#f5b521', '#8f9bb3', '#c27a3a', '#6b7280'][j]; }
    d.style.transform = `translate(${(v.x * 0.5 + 0.5) * innerWidth - d.offsetWidth / 2}px, ${(-v.y * 0.5 + 0.5) * innerHeight - (LS ? d.offsetHeight : 0)}px)`; });
}
// where the friend is: a chip over their head, or at the screen's top or bottom edge with an arrow and how far up or down
function friendChip(E) {
  const X = S.friend; let el = document.getElementById('clFriend');
  if (!X || S.fLost || S.phase === 'menu' || S.phase === 'podium') { if (el) el.hidden = true; return; }
  if (S.phase === 'summit') { if (el) el.style.opacity = '0'; return; }   // (from the summit camera on: it sat on the podium's labels)
  if (!el) { el = document.createElement('div'); el.id = 'clFriend'; el.style.cssText = `position:fixed;left:0;top:0;z-index:3;pointer-events:none;transition:opacity .45s;padding:4px 10px;border-radius:14px;background:${CREW ? hexS(CREW_C[2]) : '#ff8a2a'};color:${CREW ? '#1d1640' : '#fff'};font:400 15px/1.1 "Lilita One",sans-serif;box-shadow:0 3px 0 rgba(0,0,0,.2);white-space:nowrap;will-change:transform`; document.body.appendChild(el); }
  const v = X.B.head.getWorldPosition(_v1); v.y += 0.45; v.project(E.camera); el.hidden = false; el.style.opacity = '1';
  const W = innerWidth, H = innerHeight, dm = Math.round((X.hr - S.me.hr) * ROW); let x = (v.x * 0.5 + 0.5) * W, y = (-v.y * 0.5 + 0.5) * H, txt = X.name;
  if (v.z > 1) y = dm >= 0 ? 0 : H;
  if (y < 120) { y = 120; txt = `▲ ${X.name} +${dm} m`; } else if (y > H - 70) { y = H - 70; txt = `▼ ${X.name} ${dm} m`; }
  if (X.fin) txt = `${X.name} ★ TOP`;
  if (el._t !== txt) { el.textContent = txt; el._t = txt; }
  const w = el.offsetWidth; x = cl(x, w / 2 + (S.rOn && S.race ? (S.race.x0 ?? 4) + 21 + (74 + 13) * (S.race.s ?? 1) + 12 : 6), W - w / 2 - 6);   /* (clear of the race bar on the left edge) */ el.style.transform = `translate(${x - w / 2}px, ${y}px)`;
}
