// CANYON FLIGHT (2026-12-15, Michal: "start working on a game about flying a plane through canyon"). Foxino flies a little propeller plane
// down a winding desert canyon. Drag (or the arrow keys) to steer: left/right and up/down. Gold rings hang in arcs that show the good line.
// Ten times a rock wall blocks the canyon with three arches; the word bubbles sit in the arches: tap the right word and he flies through
// that arch (right = a golden arch, a speed boost and points that grow with the streak; wrong = a bumpy, slow pass). The walls never crash
// him: too close and he bounces softly back. Built in the style guide's look (mood.js: a warm desert mood, a gradient sky with flat
// ridges, fog in the horizon colour); the canyon is banded sandstone in flat colours (one shared material, vertex colours).
// The plane: models/canyon-plane.glb when it is there (Blender lane A), else a toy plane made here.
// (2026-12-15 evening, Michal: "go through it with Blender ... make everything look really, really good, max 100k triangles, make the plane like F16
// animated jet"): Blender lanes A–D made the jet (canyon-jet.glb: canopy, flaperons, stabs, rudder, nozzle, afterburner, wingtip lights), the arch
// wall and start/finish gates (B), tiling cliff/ledge/sand/water textures and far mesas (C), and the props kit (D: cacti, shrubs, boulders, hoodoos,
// rope bridges, waterfalls, balloons, eagles, star rings). Frame peak ~85k triangles on a phone.
// (2026-12-15 night, Michal: "make the jet lid without foxino glitching through it + every option a bubble you fly through without slowing down, no clicking
// + improve the handling + make the canyon less wide + remodel the surroundings to be low poly except the jet and foxino"): a narrower canyon (half-width
// 9.5–12.5 m), faceted flat-shaded walls and floor, lanes B/C/D's low-poly arch wall, gates, mesas and props (models/*-lp.glb), fly-through answer bubbles
// (E.ask opts.fly + E.answerAsk), a spring-damped stick, Foxino seated lower and smaller under the canopy. Peak ~49k triangles.

// (2026-12-16, Michal: "look at games that do similar things, create 30 page PDF and based on it remake our game, make more obstacles"): the design
// study (Main Session/docs/Canyon-Flight-Design-Study.pdf) turned into v164: ten sections of ~260 m, each teaching one new obstacle and then mixing
// them (rock spires, hoodoos, rock fins = the slot, natural stone bridges = over or under, a mine trestle with a rolling ore cart, falling boulders with
// a growing shadow, drifting dust devils, timed sand geysers), the gold rings always threading the safe line, blue boost rings on the brave line, a
// shield gem, section pennants. A bump never ends the run: a wobble, -20 points (none with a shield), 1.2 s of safety; close calls +15, clean section +50.
// Models: Blender lanes A–D (canyon-obstacles-rock-lp, canyon-obstacles-mine-lp, canyon-hazards-lp, canyon-pickups-lp); simple stand-ins if one is missing.

import { mergeGeometries } from '/penalty/lib/BufferGeometryUtils.js';
const JET_GLB = 'models/canyon-jet-white-v2.glb?v=1';   // (2026-12-16, Michal: "make the jet lid smaller": lane A's v2, canopy 75% as wide and long and lower, Seat 0.10 m lower; Foxino scaled to fit, below)
const JET_V1 = 'models/canyon-jet-white.glb?v=1';   // (2026-12-16, Michal: "make it white and make it futuristic": lane A's white sci-fi jet, same parts and Seat as the F-16 one, models/canyon-jet.glb, which stays as the fallback below)
const JET_OLD = 'models/canyon-jet.glb?v=1';   // (2026-12-15, Michal: "make the plane like F16 animated jet": Blender lane A's jet, models/canyon-jet.glb, once it is in)
const PLANE_GLB = 'models/canyon-plane.glb?v=1';   // (lane A's propeller plane, 8.7k triangles: used until the jet is in; the toy plane below only if both fail)
const GAP = 190, G0 = 250, ASK = 112, GATES = Array.from({ length: 15 }, (_, i) => G0 + i * GAP), L = GATES[GATES.length - 1] + 150, ARCH_W = 6, ARCH_H = 6, ARCH_Y = 8, ARCH_X = 7.4, LS = 6, NCF = 4;   // (LS: the low-poly walls' step along the canyon, metres; NCF: floor columns)
const BRIDGES = [GATES[3] - 70, GATES[8] - 70, GATES[12] - 70], EAGLES = [GATES[0] - 80, GATES[4] - 80, GATES[8] - 80, GATES[12] - 80], BALLOONS = [[200, -1], [GATES[3] + 100, 1], [GATES[7] + 90, -1], [GATES[11] + 60, 1]];   // (2026-12-16, Michal: "make questions more frequent": 15 arches 190 m apart, was 10 at 260 m)
const JHX = 1.3, JHY = 0.55;   // (the jet's hit half-width and half-height: a little smaller than it looks, kids' rules)
// the fifteen sections: zone = where the obstacles stand (from 46 m after the last question wall to 115 m before the next one: the question's run-up stays clear)
// items: d = metres into the zone, u = sideways as a share of the floor's half-width (+ = right), pass = the side the coins go
const SECTIONS = [
  { name: 'GRAB THE COINS', hint: 'They show the safe way', items: [{ t: 'spire', d: 45, u: 0.45, pass: -1 }, { t: 'spire', d: 78, u: -0.4, pass: 1 }] },
  { name: 'ROCK SPIRES!', hint: 'Fly round them', items: [{ t: 'spire', d: 4, u: -0.35, pass: 1 }, { t: 'spire', d: 27, u: 0.35, pass: -1, v: 'B' }] },
  { name: 'OVER OR UNDER?', hint: 'The rock bridge', items: [{ t: 'bridge', d: 14, yb: 10, pass: -1 }, { t: 'boost', d: 14, u: 0, y: 17 }] },
  { name: 'THE SLOT', hint: 'Zig-zag past the rock fins', items: [{ t: 'fin', d: 4, side: -1 }, { t: 'fin', d: 27, side: 1 }] },
  { name: 'THE MINE BRIDGE', hint: 'Pick a gap, or go over', items: [{ t: 'shield', d: -2, u: 0, y: 8 }, { t: 'trestle', d: 18, gap: 0 }, { t: 'boost', d: 18, u: 0, y: 18.5 }] },
  { name: 'FALLING ROCKS!', hint: 'Watch the shadows', items: [{ t: 'boulder', d: 6, u: -0.4 }, { t: 'boulder', d: 28, u: 0.45 }] },
  { name: 'DUST DEVILS', hint: 'Slip past the swirls', items: [{ t: 'devil', d: 4, u: -0.45, amp: 0.22 }, { t: 'devil', d: 27, u: 0.42, amp: 0.22 }] },
  { name: 'GEYSERS', hint: 'Fly beside them', items: [{ t: 'geyser', d: 0, u: -0.35, ph: 0 }, { t: 'geyser', d: 14, u: 0.35, ph: 0.9 }, { t: 'geyser', d: 28, u: -0.35, ph: 1.8 }] },
  { name: 'HOODOO GATE', hint: 'Through the middle!', items: [{ t: 'hoodoo', d: 12, u: -0.66, pass: 1 }, { t: 'hoodoo', d: 12, u: 0.66, pass: -1, pair: true }, { t: 'boost', d: 26, u: 0, y: 9 }] },
  { name: 'BRIDGE AND SPIRE', hint: 'Under, then round', items: [{ t: 'bridge', d: 4, yb: 11, pass: -1 }, { t: 'boost', d: 4, u: 0.05, y: 17.5 }, { t: 'spire', d: 28, u: 0.3, pass: -1 }] },
  { name: 'MIX IT UP', hint: 'Rocks and fins', items: [{ t: 'spire', d: 4, u: 0.35, pass: -1 }, { t: 'fin', d: 27, side: 1 }] },
  { name: 'ROCKS AND SWIRLS', hint: 'Keep your eyes open', items: [{ t: 'shield', d: -2, u: 0, y: 8 }, { t: 'boulder', d: 6, u: 0.38 }, { t: 'devil', d: 28, u: -0.45, amp: 0.2 }] },
  { name: 'MINE TRACK', hint: 'Find the gap', items: [{ t: 'trestle', d: 14, gap: 2 }, { t: 'boost', d: 14, u: 0, y: 18.5 }] },
  { name: 'GEYSER SLALOM', hint: 'Steam and stone', items: [{ t: 'geyser', d: 2, u: 0.4, ph: 0.4 }, { t: 'fin', d: 27, side: -1 }] },
  { name: 'GRAND FINALE', hint: 'You can do it!', items: [{ t: 'trestle', d: 12, gap: 1 }, { t: 'devil', d: 29, u: 0.45, amp: 0.2 }] },
];
const FLAGS = [0xffffff, 0xff6b4a, 0x36b5e0, 0xffc928, 0x8f5bff, 0xff4d8d, 0x2fd39a, 0x36b5e0, 0xff8a2a, 0xffd34a, 0x6be0ff, 0xff6b4a, 0xb98cff, 0x2fd39a, 0xffd34a];
const S = { s: 0, ox: 0, oy: 9, vx: 0, vy: 0, v: 0, pts: 0, rings: 0, right: 0, phase: 'menu', asking: -1, auto: null, boostT: 0, bumpT: 0, wob: 0,
  plane: null, prop: null, a: null, chunks: [], ringObjs: [], gates: [], input: { x: 0, y: 0, on: false, px: 0, py: 0, kx: 0, ky: 0 }, roll: 0, pitch: 0, yawOff: 0, shotT: 0, path: null };
export const _S = S;
if (typeof window !== 'undefined') window.CANYON = S;   // (tests)
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const hh = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const vn = (x) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return hh(i) + (hh(i + 1) - hh(i)) * u; };

// ---------- the canyon's line: a winding river valley, sampled every metre ----------
function makePath() {
  const n = L + 400, X = new Float32Array(n), Z = new Float32Array(n), YAW = new Float32Array(n), F = new Float32Array(n), W = new Float32Array(n), H = new Float32Array(n);
  let x = 0, z = 0;
  for (let i = 0; i < n; i++) {
    const s = i - 60;   // (a little canyon behind the start too)
    const yaw = 0.55 * Math.sin(s * 0.0062) + 0.3 * Math.sin(s * 0.0145 + 1.3) + 0.12 * Math.sin(s * 0.031 + 4.0);
    YAW[i] = yaw; X[i] = x; Z[i] = z; x += Math.sin(yaw); z += Math.cos(yaw);
    F[i] = -0.012 * s + 2.2 * Math.sin(s * 0.009);   // (the river falls gently)
    // the half-width at the river: narrower before each gate (the wall spans it), wide bends between
    let w = 9.5 + 3 * vn(s * 0.012 + 3); for (const g of GATES) w += (10.5 - w) * (1 - sstep(10, 40, Math.abs(s - g)));   // (2026-12-15, Michal: "make the canyon less wide": was 15–20 m)
    W[i] = w; H[i] = 34 + 22 * vn(s * 0.008 + 11);
  }
  const at = (s, k) => { const u = cl(s + 60, 0, n - 1.001), i = Math.floor(u), f = u - i; return k[i] + (k[i + 1] - k[i]) * f; };
  return { at, X, Y: F, YAW, W, H,
    frame(s, o) { o.x = at(s, X); o.z = at(s, Z); o.yaw = at(s, YAW); o.f = at(s, F); o.w = at(s, W); o.h = at(s, H);
      o.fx = Math.sin(o.yaw); o.fz = Math.cos(o.yaw); o.rx = -o.fz; o.rz = o.fx; return o; } };   // (r: the screen-right of a camera looking along f)
}
// (2026-12-16) the course: every obstacle's place and hit shape, the pickups, the pennants, and the safe line the rings (and the test bot) follow
function makeCourse(P) {
  const fr = {}, obst = [], picks = [], vias = [{ s: -60, x: 0, y: 9 }, { s: 20, x: 0, y: 9 }], pens = [], zones = [];
  const via = (s, x, y, h) => { vias.push({ s: s - h, x, y }, { s: s + h, x, y }); };
  SECTIONS.forEach((sec, k) => {
    const z0 = k === 0 ? 40 : GATES[k - 1] + 46, z1 = GATES[k] - 115, sc = 1;   /* (46 m: the camera is clear of the last wall's arch ~1.7 s before the first obstacle) */ zones.push({ k, z0, z1 }); if (k > 0) pens.push({ s: z0 - 10, k });
    for (const it of sec.items) {
      const s = z0 + it.d * sc; P.frame(s, fr); const e = fr.w - 2.8, x = (it.u || 0) * e, o = { ...it, s, x, k, e, w: fr.w, minD: 99 };
      if (it.t === 'boost' || it.t === 'shield') { picks.push(o); continue; }
      obst.push(o);
      if (it.t === 'spire' || it.t === 'hoodoo') { o.r = it.t === 'hoodoo' ? 1.9 : 1.6; o.len = o.r + 1.6; if (it.t === 'spire') via(s, cl(x + it.pass * (o.r + 4.2), -0.8 * e, 0.8 * e), 8, 3); else if (!it.pair) via(s, 0, 8, 3); }
      else if (it.t === 'fin') { o.tip = -it.side * 0.1 * e; o.len10 = (fr.w + 1.2 + 0.1 * e) / 10; o.len = 3; via(s, -it.side * 0.55 * e, 8, 4); }
      else if (it.t === 'bridge') { o.len = 4.8; via(s, 0, it.yb - 4.5, 7); }
      else if (it.t === 'trestle') { o.sx = (fr.w + 4.5) / 20; o.y0 = -0.5; o.deckTop0 = 13; o.deckTop = 12.5; o.deckBot = 11.0; o.legs = [-10.5, -3.5, 3.5, 10.5].map((l) => l * o.sx); o.legHW = 0.75 * o.sx; o.cartA = 9 * o.sx; o.cx = 0; o.len = 4.1;
        via(s, [0, 7, -7][it.gap || 0] * o.sx, 5.5, 9); }
      else if (it.t === 'boulder') { const sd = Math.sign(x) || 1; o.fromX = sd * (fr.w + 4.6); o.fromY = 15.8; o.landY = 1.3; o.len = 3; o.st = 0; via(s, -sd * 0.45 * e, 8, 6); }
      else if (it.t === 'devil') { o.ampM = it.amp * e; o.cx = x; o.len = 6; via(s, -Math.sign(x) * 0.5 * e, 8, 6); }
      else if (it.t === 'geyser') { o.h = 0; o.len = 4; via(s, x - Math.sign(x || 1) * 4.6, 8, 4); }
    }
    vias.push({ s: GATES[k] - 55, x: 0, y: 8 }, { s: GATES[k] + 25, x: 0, y: 8 });   // (the run-up: straight at the middle arch; the assist then picks the nearest)
  });
  vias.push({ s: L + 200, x: 0, y: 8 }); vias.sort((a, b) => a.s - b.s);
  const line = (s) => { let i = 0; while (i < vias.length - 2 && vias[i + 1].s < s) i++; const a = vias[i], b = vias[i + 1], u = sstep(0, 1, (s - a.s) / Math.max(0.01, b.s - a.s)); return { x: a.x + (b.x - a.x) * u, y: a.y + (b.y - a.y) * u }; };
  return { obst, picks, pens, zones, vias, line };
}
// the walls' profile (lateral metres beyond the river edge, height): stepped sandstone terraces, each band its own flat colour
const PROF = [[0, -1], [0.6, 0], [1.2, 5], [3.4, 6.2], [4.2, 14], [7.2, 15.4], [8.2, 25], [10.8, 26.2], [11.6, 1], [32, 1.04]];   // (the last two: the top, as a share of the canyon's height)
const BAND = [0xd99a62, 0xc7643f, 0xe9a26a, 0xd0704a, 0xf2bf86, 0xb9553b, 0xe5935d, 0xc25d3e, 0xf0c690];
// the canyon floor (2026-12-15, Michal: "make the ground ground not water"): dry sandy dirt, a gentle dip with soft humps; t = -1..1 across
const FLAT = new Set();   // (floor grid points kept flat under the oasis ponds: "s:j")
const floorV = (s, j) => (j <= 0 || j >= NCF || FLAT.has(s + ':' + j) ? -0.7 : -0.7 + 0.5 * vn(s * 0.045 + j * 1.3 + 3));
const floorH = (s, t) => { const u = (t + 1) / 2 * NCF, j0 = Math.max(0, Math.min(NCF - 1, Math.floor(u))), fj = u - j0, s0 = Math.floor(s / LS) * LS, fs = (s - s0) / LS;
  const a = floorV(s0, j0) + (floorV(s0, j0 + 1) - floorV(s0, j0)) * fj, b = floorV(s0 + LS, j0) + (floorV(s0 + LS, j0 + 1) - floorV(s0 + LS, j0)) * fj; return a + (b - a) * fs; };
// (2026-12-16, Michal: "add some bushes or water to the canyon"): oasis ponds on the floor, one side then the other, clear of the arches and the obstacles; the floor under each is flat
function makePonds(P, C) {
  const out = [], fr = {}; let i = 0;
  for (let s = 95; s < L - 40; s += 100 + 40 * hh(s * 0.37)) {
    const big = hh(s * 1.9) < 0.45, hl = big ? 4.8 : 3.4, hw = big ? 2.7 : 2.0;
    if (GATES.some((g) => Math.abs(s - g) < hl + 14) || C.obst.some((o) => Math.abs(o.s - s) < hl + 12)) continue;
    P.frame(s, fr); const e = fr.w - 2.8, side = i++ % 2 ? 1 : -1, lat = side * Math.min(0.5 * e, e - hw - 0.8); out.push({ s, lat, big, side, hl, hw });
    for (let gs = Math.floor((s - hl) / LS) * LS; gs <= Math.ceil((s + hl) / LS) * LS; gs += LS) { P.frame(gs, fr); const e2 = fr.w - 2.8, tl = (lat - hw - 0.5) / e2, th = (lat + hw + 0.5) / e2, step = 2 / NCF;   // (every grid point of a cell the pond touches)
      for (let j = 0; j <= NCF; j++) { const tj = j / NCF * 2 - 1; if (tj > tl - step && tj < th + step) FLAT.add(gs + ':' + j); } }
  }
  return out;
}
function wallY(p, k, side) {   // height of profile point k (metres above the river)
  const [, hgt] = PROF[k]; return hgt <= 1.05 && k >= PROF.length - 2 ? p.h * hgt : hgt;
}

export default {
  id: 'canyon', blurb: 'Fly through the canyon! Drag to steer, dodge the rocks, bridges and dust devils, grab the coins, and fly through the bubble with the right word.',
  look2: true, mood: 'canyon', moodSeed: 3.3,
  light: { sunDir: [-0.45, 0.75, 0.5], fog: [70, 360], env: 0.5, flakes: 0 },
  bestShown: (s) => `${s} points`, bestKey: 'canyon1',
  async build(E, prog) {
    const { THREE } = E; S.path = makePath(); const P = S.path, fr = {}, fr2 = {}; S.course = makeCourse(P); FLAT.clear(); S.ponds = makePonds(P, S.course);
    // ---- (2026-12-15, Michal: "make everything look really, really good"): Blender lane C's tiling textures and mesas, lane D's props kit
    // the low-poly models (Blender lanes, models/<name>-lp.glb); the props and mesas fall back to the smooth ones, the arch wall and gates (sized for the old, wider canyon) to the ones made here
    const lp = (n, only) => E.loadGLB(`models/${n}-lp.glb?v=1`).catch(() => (only ? null : E.loadGLB(`models/${n}.glb?v=1`).catch((e) => { console.warn(n, e); return null; })));
    const TL = new THREE.TextureLoader(), tex = (n, srgb) => new Promise((res) => TL.load('models/canyon-tex/T_Canyon_' + n, (t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; res(t); }, undefined, () => res(null)));
    const [cliff, cliffN, cliffR, ledge, ledgeN, sand, sandN, waterN, foam, kitG, mesaG, oasisG, archG, startG, finG] = await Promise.all([null, null, null, null, null, null, null, null, null,   /* (2026-12-15, Michal: "remodel the surroundings to be low poly": flat colours, no textures) */
      lp('canyon-kit'), lp('canyon-mesas'), lp('canyon-oasis', true),
      lp('canyon-archwall', true), lp('canyon-startgate', true), lp('canyon-finishgate', true)]);
    S.tex = { cliff, cliffN, cliffR, ledge, ledgeN, sand, sandN, waterN, foam }; prog(20, 'Carving the canyon…');
    // ---- the canyon: per 60 m three meshes (cliff faces, ledges + foot, sandy banks) and the river. Indexed strips: smooth along the canyon,
    // crisp at each terrace edge. World UVs for Blender lane C's tiling textures (cliff: along / 24 m × height / 24 m; ledges: along × sideways).
    const TX = S.tex || {}, tint = (c, k) => (TX.cliff ? col.setHex(c).lerp(WHITE, k) : col.setHex(c));
    const WHITE = new THREE.Color(1, 1, 1), col = new THREE.Color(), CH = 60;
    const mk = (o) => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, metalness: 0, envMapIntensity: 0.25, flatShading: true, ...o });   // (low poly: flat-shaded facets)
    const cliffM = mk(TX.cliff ? { map: TX.cliff, normalMap: TX.cliffN || null, roughnessMap: TX.cliffR || null, normalScale: new THREE.Vector2(1.1, 1.1) } : {});
    const ledgeM = mk(TX.ledge ? { map: TX.ledge, normalMap: TX.ledgeN || null } : {});
    const sandM = mk(TX.sand ? { map: TX.sand, normalMap: TX.sandN || null, roughness: 0.95 } : { roughness: 0.95 });
    const wig0 = (s, side, k) => 1.8 * (vn(s * 0.05 + side * 7.3 + k * 0.7) - 0.5) + 1.1 * (vn(s * 0.017 + side * 3.1) - 0.5) * 2 + 1.1 * (hh(s * 0.37 + side * 3 + k * 11) - 0.5);   // (the walls bulge in and out; the last term: facets)
    const hig0 = (s, side, k) => (k >= 2 && k < PROF.length - 1 ? 1.6 * (vn(s * 0.06 + side * 5.1 + k * 2.3) - 0.5) + 0.5 * (hh(s * 0.53 + side + k * 5) - 0.5) : 0);   // (the ledges rise and fall)
    const q = (fn) => (s, side, k) => { const s0 = Math.floor(s / LS) * LS, u = (s - s0) / LS; return fn(s0, side, k) * (1 - u) + fn(s0 + LS, side, k) * u; };   // (sampled on the LS grid, straight between: props sit exactly on the facets)
    const wig = q(wig0), hig = q(hig0);
    for (let c0 = -60; c0 < L + 200; c0 += CH) {
      const n = Math.round(CH / LS), G = { cliff: { p: [], c: [], u: [], i: [] }, ledge: { p: [], c: [], u: [], i: [] }, sand: { p: [], c: [], u: [], i: [] } };
      const strip = (g, rows, flip) => {   // rows: n+1 rows of [left vertex, right vertex], each {p:[x,y,z], u:[u,v], c:hex|Color}
        const b = g.p.length / 3; for (const r of rows) for (const v of r) { g.p.push(...v.p); g.u.push(...v.u); g.c.push(v.c.r, v.c.g, v.c.b); }
        for (let i = 0; i < rows.length - 1; i++) { const a = b + i * 2, c = a + 2; if (flip) g.i.push(a, c, a + 1, a + 1, c, c + 1); else g.i.push(a, a + 1, c, a + 1, c + 1, c); } };
      const fs = []; for (let i = 0; i <= n; i++) fs.push(P.frame(c0 + i * LS, {}));
      for (const side of [-1, 1]) for (let k = 0; k < PROF.length - 1; k++) {
        const cliff = PROF[k + 1][1] - PROF[k][1] > PROF[k + 1][0] - PROF[k][0] && k > 0, g = cliff ? G.cliff : G.ledge;
        const rows = fs.map((F, i) => { const s = c0 + i * LS; const c = tint(BAND[(k + Math.floor(vn(s * 0.02 + side) * 2)) % BAND.length], 0.45).clone();
          return [k, k + 1].map((kk) => { const lat = side * (F.w + PROF[kk][0] + (kk > 0 ? wig(s, side, kk) : 0)), y = F.f + wallY(F, kk, side) + hig(s, side, kk);
            return { p: [F.x + F.rx * lat, y, F.z + F.rz * lat], u: cliff ? [s / 24, y / 24] : [s / 24, lat / 24], c }; }); });
        strip(g, rows, side < 0);   // (the faces turned to the river)
      }
      for (const sd of [-1, 1]) { const c = tint(0xf0cf98, 0.5).clone();   // the sandy banks
        strip(G.sand, fs.map((F, i) => { const s = c0 + i * LS; return [[F.w - 2.8, -0.7], [F.w + 0.8, -0.05]].map(([o, dy]) => { const lat = sd * o; return { p: [F.x + F.rx * lat, F.f + dy, F.z + F.rz * lat], u: [s / 8, lat / 8], c }; }); }), sd < 0); }
      { const NC = NCF, FL = G.sand, b0 = FL.p.length / 3, dirt = new THREE.Color(), pale = new THREE.Color(0xf3d6a4);   // the canyon floor
        fs.forEach((F, i) => { const s = c0 + i * LS, e = F.w - 2.8; for (let j = 0; j <= NC; j++) { const t = j / NC * 2 - 1, lat = t * e;
          dirt.setHex(0xcf7f48).lerp(pale, 0.1 + 0.45 * vn(s * 0.03 + t * 1.9 + 11)); if (TX.sand) dirt.lerp(WHITE, 0.12);
          FL.p.push(F.x + F.rx * lat, F.f + floorV(s, j), F.z + F.rz * lat); FL.u.push(s / 8, lat / 8); FL.c.push(dirt.r, dirt.g, dirt.b); } });
        for (let i = 0; i < n; i++) for (let j = 0; j < NC; j++) { const a = b0 + i * (NC + 1) + j, c = a + NC + 1; FL.i.push(a, a + 1, c, a + 1, c + 1, c); } }
      const mkMesh = (g, m) => { const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(g.p, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(g.c, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(g.u, 2)); geo.setIndex(g.i); const fg = geo.toNonIndexed(); fg.deleteAttribute('uv'); const C = fg.attributes.color, Pn = fg.attributes.position;
        for (let t = 0; t < C.count; t += 3) { const v = 0.93 + 0.14 * hh(Pn.getX(t) * 0.71 + Pn.getY(t) * 1.3 + Pn.getZ(t) * 0.37); const r = C.getX(t) * v, gg = C.getY(t) * v, b = C.getZ(t) * v; for (let j = 0; j < 3; j++) C.setXYZ(t + j, r, gg, b); }   // (each facet one shade)
        fg.computeVertexNormals(); fg.computeBoundingSphere(); const geo2 = fg;
        const me = new THREE.Mesh(geo2, m); me.receiveShadow = true; me.userData.noCast = true; E.scene.add(me); return me; };
      const ms = [mkMesh(G.cliff, cliffM), mkMesh(G.ledge, ledgeM), mkMesh(G.sand, sandM)];
      const w = ms[2];   /* (no river: the floor is part of the sand mesh) */
      S.chunks.push({ s0: c0, s1: c0 + CH, ms, w });
    }
    if (oasisG) { S.oasisK = oasisG.scene; S.oasisK.updateMatrixWorld(true); }
    if (kitG) { S.kitAnims = kitG.animations || []; this.dress(E, kitG.scene, wig, hig); }
    if (mesaG) this.mesas(E, mesaG.scene);
    prog(40, 'Building the rock arches…');
    // ---- the gates: a sandstone wall across the canyon with three arches (left, middle, right)
    const rock = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.82, envMapIntensity: 0.25 });
    GATES.forEach((gs, gi) => {
      P.frame(gs, fr); const parts = [], T = 7, span = fr.w + 9, xs = [-ARCH_X, 0, ARCH_X];
      const box = (x0, x1, y0, y1, c) => { const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, T, 1, 1, 1).toNonIndexed(); g.translate((x0 + x1) / 2, (y0 + y1) / 2, 0); col.setHex(c); const C = []; for (let i = 0; i < g.attributes.position.count; i++) C.push(col.r, col.g, col.b); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.deleteAttribute('uv'); parts.push(g); };
      const top = ARCH_Y + ARCH_H / 2, bot = ARCH_Y - ARCH_H / 2, H2 = Math.min(fr.h, 30);
      box(-span, span, -2, bot, 0xc7643f); box(-span, span, top + 3.5, H2, 0xd99a62); box(-span, span, top, top + 3.5, 0xf2bf86);   // the base, the top, a pale band over the arches
      const edges = [-span, ...xs.flatMap((x) => [x - ARCH_W / 2, x + ARCH_W / 2]), span];
      for (let k = 0; k < edges.length; k += 2) box(edges[k], edges[k + 1], bot, top, 0xe9a26a);   // the pillars between the arches
      // round arch tops: a half-ring of blocks in each opening
      for (const x of xs) for (let k = 0; k < 7; k++) { const a0 = Math.PI * k / 7, a1 = Math.PI * (k + 1) / 7, r = ARCH_W / 2; for (const sd of [-1, 1]) { void sd; }
        const yA = top - r * 0.55 * Math.sin((a0 + a1) / 2) * 0 , xa = x + Math.cos(a0) * r, xb = x + Math.cos(a1) * r, ya = top - 0.01 - (r * 0.5) * (1 - Math.sin(a0)), yb = top - 0.01 - (r * 0.5) * (1 - Math.sin(a1)); void yA;
        const xl = Math.min(xa, xb), xr = Math.max(xa, xb), yl = Math.min(ya, yb); if (yl < top - 0.05) box(xl, xr, yl, top, 0xe9a26a); }
      const g = archG ? null : mergeGeos(THREE, parts); if (g) g.computeVertexNormals();
      const m = archG ? archG.scene.clone(true) : new THREE.Mesh(g, rock); if (archG) m.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); m.position.set(fr.x, fr.f, fr.z); m.rotation.y = fr.yaw; m.castShadow = true; m.receiveShadow = true; E.scene.add(m);
      // the glow inside each arch (shown after an answer: gold = right, grey = wrong); at -x: the wall's local +X is the flight's left, xs[k] counts to the right
      const glows = xs.map((x) => { const gm = new THREE.Mesh(new THREE.TorusGeometry(ARCH_W / 2 - 0.2, 0.35, 4, 9, Math.PI), new THREE.MeshBasicMaterial({ color: 0xffd34a, transparent: true, opacity: 0, toneMapped: false, depthWrite: false })); gm.position.set(-x, top - ARCH_W * 0.25, -T / 2 - 0.05); gm.scale.y = 0.5; m.add(gm); return gm; });
      S.gates.push({ s: gs, m, xs, glows, done: false });
    });
    prog(55, 'Hanging the rings…');
    // ---- the rings: arcs of gold rings between the gates (they show the good line)
    const ringG = new THREE.TorusGeometry(1.5, 0.22, 6, 20), ringM = new THREE.MeshStandardMaterial({ color: 0xffc928, emissive: 0xff9a00, emissiveIntensity: 0.55, metalness: 0.6, roughness: 0.3 });
    // (2026-12-16, Michal: "make coins appear less, like 5 in a row once per question"): one row of 5 coins per section, 6 m apart, on the safe line, clear of the pickups
    const CO = S.course;
    const clash = (s0) => { let n = 0; for (let i = 0; i < 5; i++) { const s = s0 + i * 6, ln = CO.line(s); for (const p of CO.picks) if (Math.hypot(p.s - s, p.x - ln.x, p.y - ln.y) < 4.5) n++; } return n; };
    CO.zones.forEach((z) => { let s0 = z.k === 0 ? 52 : z.z0 - 2; for (let c = s0 + 1; c <= s0 + 8; c++) if (clash(c) < clash(s0)) s0 = c;
      for (let i = 0; i < 5; i++) { const s = s0 + i * 6, k = z.k; P.frame(s, fr); const ln = CO.line(s), ox = ln.x, oy = ln.y;
        const r = S.ringProto ? S.ringProto.clone() : new THREE.Mesh(ringG, ringM); if (S.ringProto) r.userData.star = r.getObjectByName('SM_RingStar'); r.position.set(fr.x + fr.rx * ox, fr.f + oy, fr.z + fr.rz * ox); r.rotation.y = fr.yaw; Object.assign(r.userData, { s, ox, oy, row: k, got: false, noCast: true }); r.traverse((o) => { o.userData.noCast = true; }); E.scene.add(r); S.ringObjs.push(r); } });   // (noCast: no shadows from the rings, they would double their triangles)
    prog(62, 'Placing the obstacles…');
    await this.buildObstacles(E);
    // ---- start and finish arches (the snow kit's gate with a banner)
    for (const [s, txt, c, G] of [[8, 'CANYON FLIGHT', '#36b5e0', startG], [L, 'FINISH', '#ff4d6d', finG]]) { if (G) { P.frame(s, fr); const gt = G.scene.clone(true); gt.position.set(fr.x, fr.f, fr.z); gt.rotation.y = fr.yaw;
      gt.traverse((o) => { if (!o.isMesh) return; o.castShadow = !/Banner/.test(o.name); o.receiveShadow = true; if (o.material.name === 'Banner') o.material = banner(THREE, txt, c); }); E.scene.add(gt); (S.endGates = S.endGates || []).push({ s, m: gt }); continue; }
      try { P.frame(s, fr); const gt = E.prop('Gate'); gt.scale.set(fr.w * 2 + 6, 15, 3); gt.position.set(fr.x, fr.f - 0.6, fr.z); gt.rotation.y = fr.yaw;
      gt.traverse((o) => { if (o.isMesh && o.material.name === 'Banner') o.material = E.bannerMaterial(txt, c); }); E.scene.add(gt); } catch (e) { console.warn('gate', e); } }
    prog(70, 'Fuelling the plane…');
    // ---- the plane and Foxino
    S.plane = new THREE.Group(); E.scene.add(S.plane);
    let seat = new THREE.Vector3(0, 0.42, -0.3);
    S.jet = null;
    if (JET_GLB) try { const g = await E.loadGLB(JET_GLB).catch(() => E.loadGLB(JET_V1)).catch(() => E.loadGLB(JET_OLD)), root = g.scene; S.jetV2 = !!root.getObjectByName('Seat') && root.getObjectByName('Seat').position.y < 0.2; S.plane.add(root); root.updateMatrixWorld(true); const J = S.jet = { glow: [] };
      root.traverse((o) => { const m = /^SM_Jet_(\w+)$/.exec(o.name); if (m) J[m[1]] = o; if (['Seat', 'Exhaust', 'WingtipL', 'WingtipR'].includes(o.name)) J[o.name] = o;
        if (!o.isMesh) return; o.castShadow = o.name === 'SM_Jet_Body'; if (!o.castShadow) o.userData.noCast = true;
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        mats.forEach((mt, i) => { if (/^Glow/.test(mt.name)) { const b = new THREE.MeshBasicMaterial({ color: (mt.emissive && mt.emissive.getHex() ? mt.emissive : mt.color).clone(), toneMapped: false, transparent: true, opacity: 0.95, depthWrite: false, blending: THREE.AdditiveBlending }); b.name = mt.name; if (mt.name === 'Glow_Outer') b.opacity = 0.6; if (Array.isArray(o.material)) o.material[i] = b; else o.material = b; J.glow.push(b); }
          if (mt.name === 'Glass') { mt.transparent = true; mt.depthWrite = false; mt.envMapIntensity = 1.4; o.renderOrder = 2; } }); });
      if (J.Seat) seat = J.Seat.getWorldPosition(new THREE.Vector3());
      if (J.Flame) J.Flame.renderOrder = 3;
      if (J.WingtipL && J.WingtipR) S.trails = [J.WingtipL, J.WingtipR].map((tip) => makeTrail(THREE, E.scene, tip));
    } catch (e) { console.warn('jet', e); S.jet = null; }
    if (!S.jet) try { if (!PLANE_GLB) throw 0; const g = await E.loadGLB(PLANE_GLB); const root = g.scene; S.plane.add(root);
      root.updateMatrixWorld(true); S.surf = {};
      root.traverse((o) => { if (o.isMesh) { o.castShadow = o.name === 'SM_Plane_Body'; if (!o.castShadow) o.userData.noCast = true; } if (o.name === 'SM_Plane_Prop') S.prop = o; if (/^SM_Plane_(Aileron[LR]|Rudder|Elevator)$/.test(o.name)) S.surf[o.name.slice(9)] = o; if (o.name === 'Seat') seat = o.getWorldPosition(new THREE.Vector3()); }); }
    catch (e) { const t = toyPlane(THREE); S.plane.add(t.g); S.prop = t.prop; }
    S.a = await E.makeActor({ gear: 'none' }); S.plane.add(S.a.g); S.a.g.position.copy(seat); if (S.jet) S.a.g.position.y += 0.05; S.a.g.scale.setScalar(S.jet ? (S.jetV2 ? 0.68 : 0.78) : 0.92);   /* (2026-12-15, Michal: "make the jet lid without foxino glitching through it": his ears stayed 0.29 m out of the glass; now inside it) */
    S.a.g.traverse((o) => { if (o.isMesh) { o.castShadow = !S.jet; if (S.jet) o.userData.noCast = true; } });   /* (in the jet his shadow is the jet's: ~9k triangles saved) */
    // steering: drag anywhere (left/right, up/down), or the arrow keys / WASD
    const I = S.input, onBtn = (e) => e.target && e.target.closest && e.target.closest('button,.blabel,#card,a,input');
    addEventListener('pointerdown', (e) => { if (onBtn(e)) return; I.on = true; I.px = e.clientX; I.py = e.clientY; I.x0 = I.tx != null ? I.tx : S.ox; I.y0 = I.ty != null ? I.ty : S.oy; I.tx = I.x0; I.ty = I.y0; });   // (a new touch carries on from where the last one aimed)
    // drag: ~70% of the screen's width sweeps the canyon's width, half its height ~20 m of climb; dragging past the wall re-anchors (no dead zone coming back)
    addEventListener('pointermove', (e) => { if (!I.on) return; const kx = 19 / Math.max(260, innerWidth * 0.7), ky = 20 / Math.max(300, innerHeight * 0.5); I.tx = I.x0 + (e.clientX - I.px) * kx; I.ty = I.y0 - (e.clientY - I.py) * ky;
      const hw = S.hw || 9; if (Math.abs(I.tx) > hw + 0.5) { I.x0 -= I.tx - Math.sign(I.tx) * (hw + 0.5); I.tx = Math.sign(I.tx) * (hw + 0.5); } if (I.ty < 2 || I.ty > 26) { const c = cl(I.ty, 2, 26); I.y0 += c - I.ty; I.ty = c; } });
    addEventListener('pointerup', () => { I.on = false; }); addEventListener('pointercancel', () => { I.on = false; });
    const keys = {}; addEventListener('keydown', (e) => { keys[e.key] = 1; }); addEventListener('keyup', (e) => { keys[e.key] = 0; });
    I.keys = keys; E.drawDist = 330;
    S.lines = makeSpeedLines(THREE, E.scene); S.sparks = makeSparks(THREE, E.scene);
    { const k = document.querySelector('#start .kicker'); if (k) k.textContent = 'FOXINO SPORTS'; }
    this.reset(E);
  },
  reset(E) {
    Object.assign(S, { rollT: 0, burn: 0, canopy: 1, s: 0, ox: 0, oy: 9, vx: 0, vy: 0, v: 0, pts: 0, rings: 0, row: [], right: 0, phase: 'menu', asking: -1, auto: null, boostT: 0, bumpT: 0, wob: 0, roll: 0, pitch: 0, yawOff: 0, shotT: 0 });
    S.input.tx = null; S.input.ty = null;
    Object.assign(S, { inv: 0, ccT: 0, shield: false, shieldPop: false, bumps: 0, close: 0, clean: 0, boosts: 0, secHit: [] }); if (S.plane) S.plane.visible = true;
    if (S.course) { for (const o of S.course.obst) { Object.assign(o, { hit: false, minD: 99, ccDone: false }); if (o.t === 'boulder') { o.st = 0; if (o.rub) o.rub.forEach((r) => { r.visible = false; }); } }
      for (const p of S.course.picks) { p.got = false; if (p.m) { p.m.scale.setScalar(1); p.m.visible = true; } } for (const z of S.course.zones) { z.shown = false; z.scored = false; } }
    for (const r of S.ringObjs) { r.userData.got = false; r.visible = true; r.scale.setScalar(1); }
    for (const g of S.gates) { g.done = false; g.gone = false; g.glows.forEach((m) => { m.material.opacity = 0; }); }
    E.snapCam && E.snapCam();
  },
  menu() { S.phase = 'menu'; },
  async run(E) {
    this.reset(E); S.phase = 'start';
    E.banner('3', '', 700); await E.wait(0.8); E.banner('2', '', 700); await E.wait(0.8); E.banner('1', '', 700); await E.wait(0.8);
    E.banner('FLY!', 'CANYON FLIGHT', 900); S.phase = 'fly'; S.v = 16;
    for (let i = 0; i < GATES.length; i++) {
      const G = S.gates[i];
      // (2026-12-15, Michal: "every option will be bubble like now and you will have to fly through it without slowing down, no clicking"):
      // the question comes up ~5 s before the wall, a bubble sits in each arch, and the bubble he flies into is the answer
      await E.until(() => S.s >= G.s - ASK);
      S.asking = i; let r = null;
      E.ask({ who: `ARCH ${i + 1} OF ${GATES.length}`, num: `${S.pts} pts`, size: 2.5, slow: 1, fly: true, note: 'Fly through the right word!',
        anchors: (out) => { for (let k = 0; k < 3; k++) out[k].copy(this.archPos(E, G, k)); } }).then((x) => { r = x; });
      await E.until(() => S.s >= G.s - 4.6 || (r && !r.q));
      const near = this.nearArch(G, S.ox);
      if (!r && E.answerAsk) E.answerAsk(near);
      await E.until(() => r);
      S.asking = -1;
      const k = r.q && r.k != null ? r.k : near, ok = !!r.ok && !!r.q;
      G.done = true; G.glows[k].material.color.setHex(ok ? 0xffd34a : 0x9aa2b8); G.glows[k].material.opacity = 0.95;
      const at = this.archPos(E, G, k);
      for (let j = 0; j < 3; j++) E.spray.emit(at, 10, 0, 1.2, 0, 4, 0.16);   // (the bubble pops)
      if (ok) { E.combo = E.combo || 0; const add = 100 + 50 * Math.max(0, E.combo - 1); S.pts += add; S.right++; S.boostT = 2.2; S.rollT = 1; S.rollDir = S.rollDir ? -S.rollDir : 1; E.juice(r, at, `+${add}`); E.shake(0.25); for (let j = 0; j < 4; j++) E.spray.emit(at, 14, 0, 1.5, 0, 4, 0.18); }
      else { S.bumpT = 1.2; S.wob = 1.0; E.juice(r.q ? r : { ok: false, skipped: true }, at, 'oops!'); }
      S.auto = null; S.shotT = 0;
    }
    await E.until(() => S.s >= L);
    S.phase = 'done'; S.snapCam = true; E.banner('FINISH!', `${S.pts} points`, 1800); E.cine(true); E.sfx.cheer && E.sfx.cheer();
    await E.wait(3.2); E.cine(false);
    E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${S.right} of ${GATES.length} arches · ${S.rings} coins · ${S.close} close calls · ${S.clean} clean` });
  },
  // ---------- (2026-12-16) the obstacles, pickups and pennants: Blender lanes A–D's low-poly models, simple stand-ins when one is missing ----------
  async buildObstacles(E) {
    const { THREE } = E, P = S.path, C = S.course, fr = {};
    const load = (n) => E.loadGLB(`models/${n}.glb?v=1`).then((g) => g.scene).catch(() => null);
    const kits = (await Promise.all(['canyon-obstacles-rock-lp', 'canyon-obstacles-mine-lp', 'canyon-hazards-lp', 'canyon-pickups-lp'].map(load))).filter(Boolean);
    const glowOf = (mt) => new THREE.MeshBasicMaterial({ color: (mt.emissive && mt.emissive.getHex() ? mt.emissive : mt.color).clone(), toneMapped: false, name: mt.name });
    for (const K of kits) { K.updateMatrixWorld(true); K.traverse((m) => { if (!m.isMesh) return; const fix = (mt) => { if (/^Glow/.test(mt.name)) return glowOf(mt);
      if (/^(Rock|Wood)/.test(mt.name) && m.geometry.attributes.color) mt.vertexColors = true;
      if (mt.name === 'Dust') Object.assign(mt, { transparent: true, opacity: 0.55, depthWrite: false });
      if (mt.name === 'Spray') Object.assign(mt, { transparent: true, opacity: 0.82, depthWrite: false });
      if (mt.isMeshStandardMaterial) { mt.flatShading = true; mt.envMapIntensity = 0.3; } return mt; };
      m.material = Array.isArray(m.material) ? m.material.map(fix) : fix(m.material); }); }
    const find = (n) => { for (const K of kits) { const o = K.getObjectByName(n); if (o) return o; } return null; };
    const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.9, flatShading: true, ...o });
    const box = (w, h, d, x, y, z, m) => { const g = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); g.position.set(x, y, z); return g; };
    const stand = {   // (stand-ins in the models' own sizes and pivots: the game never breaks if a model is missing)
      SM_Pillar_A: () => { const g = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.75, 28, 6), mat(0xb9553b)); g.position.y = 14; return g; },
      SM_Pillar_C: () => { const g = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 2.0, 28, 7), mat(0xc25d3e)); g.position.y = 14; return g; },
      SM_RockFin_L: () => { const g = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 1.0, 10, 4), mat(0xb9553b)); g.rotation.z = -Math.PI / 2; g.scale.set(1, 1, 11); g.position.set(5, 11, 0); const r = new THREE.Group(); g.scale.set(2.2, 1, 1); r.add(g); return r; },
      SM_RockBridge: () => box(40, 3.5, 6, 0, 1.75, 0, mat(0xc25d3e)),
      SM_Trestle: () => { const g = new THREE.Group(), w = mat(0x8a5a3a); g.add(box(40, 1.5, 4.6, 0, 12.25, 0, w)); for (const x of [-10.5, -3.5, 3.5, 10.5]) g.add(box(1.4, 11.5, 4, x, 5.75, 0, w)); return g; },
      SM_MineCart: () => box(2.1, 1.5, 1.2, 0, 0.75, 0, mat(0xd9483b)),
      SM_Boulder_Fall: () => new THREE.Mesh(new THREE.IcosahedronGeometry(1.6, 0), mat(0xc7643f)),
      SM_Rubble_A: () => new THREE.Mesh(new THREE.IcosahedronGeometry(0.45, 0), mat(0xc7643f)),
      SM_DustDevil: () => { const g = new THREE.Mesh(new THREE.CylinderGeometry(4.2, 1.0, 22, 7, 3, true), mat(0xe8c08a, { transparent: true, opacity: 0.5, depthWrite: false, side: THREE.DoubleSide })); g.position.y = 11; return g; },
      SM_Geyser_Base: () => new THREE.Mesh(new THREE.CylinderGeometry(1.8, 2.5, 0.8, 7), mat(0xb9553b)),
      SM_Geyser_Jet: () => { const g = new THREE.Mesh(new THREE.CylinderGeometry(3, 1.25, 18, 7), mat(0xfff3e0, { transparent: true, opacity: 0.8, depthWrite: false })); g.position.y = 9; const r = new THREE.Group(); r.add(g); return r; },
      SM_BoostRing: () => new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.24, 6, 18), new THREE.MeshBasicMaterial({ color: 0x3fd8ff, toneMapped: false })),
      SM_ShieldGem: () => new THREE.Mesh(new THREE.OctahedronGeometry(0.75, 0), new THREE.MeshBasicMaterial({ color: 0x4dffc3, toneMapped: false })),
      SM_Pennant_Pole: () => { const g = new THREE.Group(); g.add(box(0.18, 9, 0.18, 0, 4.5, 0, mat(0xeeeeee))); const f = new THREE.Mesh(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 8.8, 0), new THREE.Vector3(3, 7.9, 0), new THREE.Vector3(0, 7, 0)]), new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, name: 'Flag' })); f.geometry.computeVertexNormals(); g.add(f); return g; },
    };
    stand.SM_Pillar_B = stand.SM_Pillar_A; stand.SM_Rubble_B = stand.SM_Rubble_C = stand.SM_Rubble_A;
    const make = (n) => { const o = find(n); const m = o ? o.clone(true) : stand[n](); m.position.set(0, 0, 0); m.rotation.set(0, 0, 0); m.scale.set(1, 1, 1);
      m.traverse((q) => { q.userData.noCast = true; if (q.isMesh) q.receiveShadow = !/Dust|Spray|Glow/.test(q.material.name || ''); }); E.scene.add(m); return m; };
    S.models = { have: kits.length }; TMPO = new THREE.Object3D();
    const tints = {}, tint = (m, r, g, b) => { m.traverse((q) => { if (!q.isMesh || !q.material.isMeshStandardMaterial) return; const k = q.material.uuid + r; q.material = tints[k] || (tints[k] = q.material.clone()); q.material.color.setRGB(r, g, b); }); };   /* (darker, redder rock than the walls behind: obstacles must read at a glance) */
    const at = (m, s, x, y) => { P.frame(s, fr); m.position.set(fr.x + fr.rx * x, fr.f + y, fr.z + fr.rz * x); m.rotation.y = fr.yaw; return fr; };
    for (const o of C.obst) {
      o.parts = [];
      if (o.t === 'spire' || o.t === 'hoodoo') { const m = make(o.t === 'hoodoo' ? 'SM_Pillar_C' : o.v === 'B' ? 'SM_Pillar_B' : 'SM_Pillar_A'); at(m, o.s, o.x, floorH(o.s, cl(o.x / o.e, -1, 1)) - 0.25); m.rotation.y += hh(o.s) * 6.28;
        m.traverse((q) => { if (q.isMesh) { q.castShadow = true; q.userData.noCast = false; } }); o.parts.push(m); }
      else if (o.t === 'fin') { const m = make('SM_RockFin_L'); tint(m, 0.8, 0.5, 0.44); at(m, o.s, o.side * (o.w + 1.2), -0.6); m.scale.x = (o.side < 0 ? -1 : 1) * o.len10; o.parts.push(m); }
      else if (o.t === 'bridge') { const m = make('SM_RockBridge'); tint(m, 0.88, 0.62, 0.55); at(m, o.s, 0, o.yb); m.scale.x = (o.w + 6) / 20; o.parts.push(m); }
      else if (o.t === 'trestle') { const m = make('SM_Trestle'); at(m, o.s, 0, o.y0); m.scale.x = o.sx; o.parts.push(m); o.cart = make('SM_MineCart'); o.parts.push(o.cart); }
      else if (o.t === 'boulder') { o.ball = make('SM_Boulder_Fall'); o.parts.push(o.ball); o.rub = ['SM_Rubble_A', 'SM_Rubble_B', 'SM_Rubble_C', 'SM_Rubble_A'].map((n) => { const r = make(n); r.visible = false; return r; });
        o.shadow = new THREE.Mesh(new THREE.CircleGeometry(1.9, 10), new THREE.MeshBasicMaterial({ color: 0x3a1c10, transparent: true, opacity: 0, depthWrite: false })); o.shadow.rotation.x = -Math.PI / 2; E.scene.add(o.shadow);
        P.frame(o.s, fr); o.shadow.position.set(fr.x + fr.rx * o.x, fr.f + floorH(o.s, cl(o.x / o.e, -1, 1)) + 0.08, fr.z + fr.rz * o.x); }
      else if (o.t === 'devil') { o.dev = make('SM_DustDevil'); o.parts.push(o.dev); }
      else if (o.t === 'geyser') { const b = make('SM_Geyser_Base'), y = floorH(o.s, cl(o.x / o.e, -1, 1)) - 0.1; at(b, o.s, o.x, y); o.jet = make('SM_Geyser_Jet'); at(o.jet, o.s, o.x, y + 0.3); o.parts.push(b, o.jet); }
    }
    for (const p of C.picks) { p.m = make(p.t === 'boost' ? 'SM_BoostRing' : 'SM_ShieldGem'); at(p.m, p.s, p.x, p.y); p.m.traverse((q) => { q.userData.noCast = true; }); }
    for (const pn of C.pens) for (const sd of [-1, 1]) { const m = make('SM_Pennant_Pole'); P.frame(pn.s, fr); const lat = sd * (fr.w + 0.2); at(m, pn.s, lat, -0.25); m.scale.x = sd < 0 ? -1 : 1;
      m.traverse((q) => { if (q.isMesh && /Flag/.test(q.material.name || '')) { q.material = q.material.clone(); q.material.color.setHex(FLAGS[pn.k]); if (q.material.emissive) { q.material.emissive.setHex(FLAGS[pn.k]); q.material.emissiveIntensity = 0.25; } } }); (pn.parts = pn.parts || []).push(m); }
    // the shield bubble round the jet
    S.bubble = new THREE.Mesh(new THREE.IcosahedronGeometry(2.7, 1), new THREE.MeshBasicMaterial({ color: 0x4dffc3, transparent: true, opacity: 0.1, depthWrite: false, toneMapped: false, wireframe: false }));
    S.bubble.userData.noCast = true; S.bubble.visible = false;   /* (added to the plane once it is built) */
  },
  // obstacle motion, hits, close calls, pickups, section call-outs (every frame while flying)
  obstacles(E, dt, rdt, t) {
    const C = S.course; if (!C) return; const P = S.path, fr = {}, fly = S.phase === 'fly';
    S.inv = Math.max(0, (S.inv || 0) - dt); S.ccT = Math.max(0, (S.ccT || 0) - dt);
    const pos = (m, s, x, y) => { P.frame(s, fr); m.position.set(fr.x + fr.rx * x, fr.f + y, fr.z + fr.rz * x); return fr; };
    for (const o of C.obst) {
      const ds = S.s - o.s; let vis = ds > -240 && ds < 10;
      if (vis && ds > -3 && S.cam && o.t !== 'boulder' && this.clear(o, S.cam.s, S.cam.x, S.cam.y) < 1.2) vis = false;   /* (the chase camera, 8 m behind him, never sits inside a rock: it pops out of the way) */
      for (const m of o.parts) m.visible = vis;
      if (o.t === 'trestle' && vis) { o.cx = o.cartA * Math.sin(t * 0.6 + o.s); pos(o.cart, o.s, o.cx, o.y0 + o.deckTop0); o.cart.rotation.y = fr.yaw; }
      if (o.t === 'devil' && vis) { o.cx = o.x + o.ampM * Math.sin(t * 0.55 + o.s * 0.1); pos(o.dev, o.s, o.cx, floorH(o.s, cl(o.cx / o.e, -1, 1)) - 0.3); o.dev.rotation.y += rdt * 2.4;
        if (fly && Math.abs(ds) < 5) { const dx = S.ox - o.cx; if (Math.abs(dx) < 6.5) S.vx += Math.sign(dx || 1) * 16 * dt; } }   /* (a gust: it shoves him a little) */
      if (o.t === 'geyser' && vis) { const c = (t + o.ph) % 2.8; o.h = c < 1.2 ? Math.min(1, c / 0.22) * Math.min(1, (1.2 - c) / 0.3) : 0; o.jet.scale.y = Math.max(0.04, o.h); o.jet.visible = o.h > 0.02;
        if (c > 2.25 && dtOk(rdt) && Math.random() < 0.5) { pos(TMPO, o.s, o.x, 0.6); E.spray.emit(TMPO.position, 1, 0, 1.5, 0, 0.8, 0.14); } }   /* (it puffs before it blows) */
      if (o.t === 'boulder') this.boulder(E, o, ds, dt, rdt);
      if (fly && !o.ccDone && ds > o.len + 0.5) { o.ccDone = true; if (!o.hit && o.minD >= 0 && o.minD < 1.2) { S.pts += 15; S.close++; S.ccT = 0.7; E.pop('CLOSE CALL!', S.plane.position, 'perfect', '+15'); E.flash('rgba(255,255,255,.35)'); E.sfx.kick && E.sfx.kick(); } }
      if (!fly || Math.abs(ds) > 12 || o.hit) continue;
      const d = this.clear(o); if (d === Infinity) continue; o.minD = Math.min(o.minD, d); if (d < 0) this.bump(E, o);
    }
    for (const p of C.picks) { if (!p.m.visible && p.got) continue; const ds = S.s - p.s; if (!p.got) p.m.visible = ds > -230 && ds < 6;
      if (p.t === 'shield') p.m.rotation.y += rdt * 2; else p.m.rotation.z += rdt * 1.5;
      if (p.got) { p.m.scale.multiplyScalar(1 + rdt * 4); if (p.m.scale.x > 2.4) p.m.visible = false; continue; }
      if (fly && ds >= 0 && ds < 3 && Math.hypot(S.ox - p.x, S.oy - p.y) < 2.7) { p.got = true;
        if (p.t === 'boost') { S.boostT = 2.2; S.pts += 25; S.boosts++; E.pop('BOOST!', p.m.position, 'good', '+25'); E.sfx.star && E.sfx.star(2); E.shake(0.2); }
        else { S.shield = true; E.pop('SHIELD!', p.m.position, 'good'); E.sfx.pop && E.sfx.pop(true); }
        E.spray.emit(p.m.position, 12, 0, 1, 0, 2.5, 0.13); } }
    for (const pn of C.pens) { const ds = S.s - pn.s; for (const m of pn.parts || []) m.visible = ds > -240 && ds < 8; }
    if (!fly) return;
    // the section call-outs (a new idea starts here) and the clean-section bonus
    for (const z of C.zones) {
      if (!z.shown && S.s >= (z.k === 0 ? 30 : z.z0 - 30)) { z.shown = true; if (S.asking < 0) E.banner(SECTIONS[z.k].name, SECTIONS[z.k].hint, 1200); }
      if (!z.scored && S.s >= z.z1 + 6) { z.scored = true; if (!S.secHit[z.k]) { S.pts += 50; S.clean++; E.pop('CLEAN!', S.plane.position, 'perfect', '+50'); E.sfx.star && E.sfx.star(3); } }
    }
    if (S.bubble && !S.bubble.parent && S.plane) S.plane.add(S.bubble);
    if (S.bubble) { S.bubble.visible = !!S.shield; if (S.shield) { const k = 1 + 0.05 * Math.sin(t * 6); S.bubble.scale.set(k * 1.05, k * 0.62, k * 1.15); S.bubble.material.opacity = 0.09 + 0.04 * Math.sin(t * 4); } }
    S.plane.visible = !(S.inv > 0 && !S.shieldPop && Math.sin(t * 38) > 0.35);
  },
  boulder(E, o, ds, dt, rdt) {
    const P = S.path, fr = {};
    if (S.phase !== 'fly' && S.phase !== 'done') { o.st = 0; }
    if (o.st === 0) { o.ball.visible = ds > -240 && ds < 10; o.bx = o.fromX; o.by = o.fromY; o.T = 0; o.shadow.material.opacity = 0;
      if (S.phase === 'fly' && -ds < Math.max(20, S.v * 1.55)) { o.st = 1; } }
    else if (o.st === 1 || o.st === 2) { o.T += dt; const u = cl((o.T - 0.45) / 1.25, 0, 1);
      if (o.st === 1 && dtOk(rdt) && Math.random() < 0.6) E.spray.emit(o.ball.position, 2, 0, 0.6, 0, 1.2, 0.16);   /* (dust on the ledge: it is coming) */
      if (o.T > 0.45) o.st = 2;
      o.bx = o.fromX + (o.x - o.fromX) * (1 - (1 - u) * (1 - u)); o.by = o.fromY + (o.landY - o.fromY) * u * u;
      o.shadow.material.opacity = 0.18 + 0.32 * Math.min(1, o.T / 1.7); o.shadow.scale.setScalar(0.35 + 0.65 * Math.min(1, o.T / 1.7));
      o.ball.rotation.x += rdt * 5; o.ball.rotation.z += rdt * 3;
      if (u >= 1) { o.st = 3; o.ball.visible = false; o.shadow.material.opacity = 0; const c = o.ball.position; for (let j = 0; j < 3; j++) E.spray.emit(c, 12, 0, 2, 0, 3, 0.2);
        o.rub.forEach((r, j) => { r.visible = true; r.position.copy(c); r.userData.v = new E.THREE.Vector3(Math.cos(j * 1.7) * 4, 5 + j, Math.sin(j * 1.7) * 4); r.userData.T = 0; });
        if (Math.abs(ds) < 40) E.shake(0.25); E.sfx.thud && E.sfx.thud(); } }
    else if (o.st === 3) { for (const r of o.rub) { if (!r.visible) continue; const u = r.userData; u.T += dt; u.v.y -= 18 * dt; r.position.addScaledVector(u.v, dt); r.rotation.x += rdt * 6; if (u.T > 1.6) r.visible = false; } }
    if (o.st === 1 || o.st === 2) { P.frame(o.s, fr); o.ball.visible = true; o.ball.position.set(fr.x + fr.rx * o.bx, fr.f + o.by, fr.z + fr.rz * o.bx); }
  },
  // signed clearance between the jet and an obstacle's hit shape (metres; < 0 = a bump; Infinity = not alongside it)
  clear(o, ps = S.s, x = S.ox, y = S.oy) {
    const ds = Math.abs(ps - o.s);
    switch (o.t) {
      case 'spire': case 'hoodoo': return ds > o.r + 1.6 ? Infinity : Math.abs(x - o.x) - o.r - JHX;
      case 'fin': return ds > 2.8 || y - JHY > 22 ? Infinity : (o.side < 0 ? x - o.tip : o.tip - x) - JHX;
      case 'bridge': return ds > 4.8 ? Infinity : Math.max(o.yb - (y + JHY), y - JHY - (o.yb + 3.5));
      case 'trestle': { if (ds > 4.1) return Infinity; let d = Math.max(o.deckBot - (y + JHY), y - JHY - o.deckTop);
        if (y - JHY < o.deckTop) for (const lx of o.legs) d = Math.min(d, Math.abs(x - lx) - o.legHW - JHX);
        if (ds < 2.5) d = Math.min(d, Math.max(Math.abs(x - o.cx) - 1.06 - JHX, y - JHY - (o.deckTop + 1.6), o.deckTop - (y + JHY) + 0.01)); return d; }
      case 'boulder': return o.st !== 2 ? Infinity : Math.hypot(ps - o.s, x - o.bx, y - o.by) - 1.6 - 1.2;
      case 'devil': { if (ds > 6) return Infinity; const r = 1.4 + 2.6 * cl(y / 20, 0, 1); return Math.hypot(ds, x - o.cx) - r - JHX * 0.7; }
      case 'geyser': return ds > 4 || !o.h || y - JHY > o.h * 18 ? Infinity : Math.hypot(ds, x - o.x) - 1.8 - JHX * 0.8;
    } return Infinity;
  },
  bump(E, o) {
    if (S.inv > 0) return; S.inv = 1.2; o.hit = true; const at = S.plane.position;
    for (let j = 0; j < 2; j++) E.spray.emit(at, 12, 0, 1.2, 0, 2.5, 0.16);
    if (S.shield) { S.shield = false; S.shieldPop = true; setTimeout(() => { S.shieldPop = false; }, 1200); E.pop('SHIELD SAVE!', at, 'good'); E.flash('rgba(77,255,195,.45)'); E.sfx.pop && E.sfx.pop(true); E.shake(0.15); }
    else { S.pts = Math.max(0, S.pts - 20); S.bumps++; S.secHit[o.k] = true; E.pop('BONK!', at, 'bad', '-20'); E.flash('rgba(255,140,80,.45)'); E.sfx.thud && E.sfx.thud(); E.shake(0.4); S.v = Math.max(12, S.v - 5); S.wob = 0.8; S.bumpT = 0.8; }
    // pushed out the way he came closest to: up or down off a deck, else sideways
    const slab = o.t === 'bridge' || (o.t === 'trestle' && S.oy > o.deckBot - 1);
    if (slab) { const mid = o.t === 'bridge' ? o.yb + 1.75 : (o.deckBot + o.deckTop) / 2; S.vy = S.oy < mid ? -10 : 10; }
    else { const cx = o.t === 'fin' ? o.tip + o.side * 3 : o.cx != null ? o.cx : o.bx != null && o.t === 'boulder' ? o.bx : o.x; S.vx = Math.sign(S.ox - cx || 1) * 12; }
  },
  nearArch(G, x) { let b = 0; G.xs.forEach((ax, k) => { if (Math.abs(ax - x) < Math.abs(G.xs[b] - x)) b = k; }); return b; },
  archPos(E, G, k) { const fr = S.path.frame(G.s - 3.6, {}); const x = G.xs[k]; return new E.THREE.Vector3(fr.x + fr.rx * x, fr.f + ARCH_Y - 0.2, fr.z + fr.rz * x); },
  update(E, dt, rdt) {
    if (!S.plane || !S.path || window.__camTest) return;   /* (__camTest: still shots from fixed cameras) */ const { THREE } = E, P = S.path, fr = P.frame(Math.max(-40, S.s), {}), I = S.input, t = E.T;
    if (S.phase === 'menu' || S.phase === 'start') {   // the plane hovers at the start, the camera circles it
      S.s = 0; S.ox = 0; S.oy = 9; this.place(E, P.frame(0, {}), rdt, t);
      const p = S.plane.position, ang = t * 0.2 + 2.2; E.cam(new THREE.Vector3(p.x + Math.sin(ang) * 9, p.y + 2.5, p.z + Math.cos(ang) * 9), p.clone(), 3, 50); E.focusAt = p; E.focus = 9;
      E.hud('0', 'CANYON FLIGHT'); this.obstacles(E, dt, rdt, t); this.cull(); return;   // (2026-12-15: culled here too: the countdown drew the whole canyon, 95k triangles)
    }
    // speed: cruise, boost after a right arch, slower after a bumpy one
    S.boostT = Math.max(0, S.boostT - dt); S.bumpT = Math.max(0, S.bumpT - dt); S.wob = Math.max(0, S.wob - dt);
    const cruise = S.phase === 'done' ? 14 : 22 + Math.min(5, S.right * 0.5) + (S.boostT > 0 ? 9 : 0);   // (no slowing down: a wrong arch only wobbles)
    S.v += (cruise - S.v) * (1 - Math.exp(-1.6 * dt)); S.s += S.v * dt;
    // where he wants to be: the finger / keys, the autopilot through the chosen arch, or (tests) the next ring
    const hw = Math.max(4, fr.w + 2.2 - 3.2 + Math.max(0, S.oy - 5) * 0.32);   // (the canyon widens with height: the terraces)
    let tx = S.ox, ty = S.oy;
    const K = I.keys || {}; const kx = (K.ArrowRight || K.d || K.D ? 1 : 0) - (K.ArrowLeft || K.a || K.A ? 1 : 0), ky = (K.ArrowUp || K.w || K.W ? 1 : 0) - (K.ArrowDown || K.s || K.S ? 1 : 0);
    if (I.on && I.tx != null) { tx = I.tx; ty = I.ty; } else if (kx || ky) { tx = S.ox + kx * 9 * dt * 2; ty = S.oy + ky * 7 * dt * 2; }
    const bot = /[?&]bot=/.test(location.search) && S.phase === 'fly';
    if (bot) { if (/bot=straight/.test(location.search)) { tx = 0; ty = 9; } else { const ln = S.course.line(S.s + Math.max(6, S.v * 0.3)); tx = ln.x; ty = ln.y; } }   /* (tests: the bot flies the rings' safe line; bot=straight flies down the middle and must bump) */
    const G = S.gates.find((g) => !g.done && g.s - S.s < 125 && g.s - S.s > -4);
    if (G && bot && S.asking >= 0 && window.MPBOT) { const q = window.MPBOT.q(); if (q) { const kk = /bot=wrong/.test(location.search) ? (q.correct + 1) % q.n : q.correct; tx = G.xs[kk]; ty = ARCH_Y; } }   // (tests: the bot flies to its answer)
    // the arch assist: in the last ~30 m he is drawn into the arch nearest where he is heading (never into the rock), gently, so the choice stays his
    if (G && G.s - S.s < 32) { const a = 1 - sstep(7, 32, G.s - S.s), best = G.xs[this.nearArch(G, tx)]; tx += (best - tx) * a; ty += (ARCH_Y - 0.2 - ty) * a; }
    // soft walls: past the edge he is pushed back with a little wobble (no crash)
    if (Math.abs(tx) > hw) { if (Math.abs(S.ox) > hw - 0.4 && S.wob < 0.2) { S.wob = 0.6; E.shake(0.15); } tx = Math.sign(tx) * hw; }
    ty = cl(ty, 3.2, Math.min(24, fr.h - 4));
    for (const b of BRIDGES) if (Math.abs(S.s - b) < 14) ty = Math.min(ty, 14);   // (under the rope bridges)
    S.hw = hw;
    // a critically damped spring (no overshoot): he accelerates into a turn and eases out of it, and the bank follows his sideways speed
    const wx = 6.5, wy = 5.2, sub = Math.max(1, Math.ceil(dt / 0.012)), h = dt / sub;
    for (let j = 0; j < sub; j++) { S.vx += (wx * wx * (tx - S.ox) - 2 * wx * S.vx) * h; S.vy += (wy * wy * (ty - S.oy) - 2 * wy * S.vy) * h; S.vx = cl(S.vx, -24, 24); S.vy = cl(S.vy, -16, 16); S.ox += S.vx * h; S.oy += S.vy * h; }
    this.place(E, P.frame(S.s, fr), rdt, t);
    // the rings: caught when he passes close to the centre
    for (const r of S.ringObjs) { const u = r.userData; if (!r.visible) continue; if (u.star) u.star.rotation.y += rdt * 3; else r.rotation.z += rdt * 0.8;
      if (u.got) { r.scale.multiplyScalar(Math.exp(-rdt * 9)); r.rotation.y += rdt * 14; if (r.scale.x < 0.06) r.visible = false; continue; }   // (a caught coin spins away small: it no longer fills the screen and hides the sparkles)
      if (S.s >= u.s && S.s < u.s + 3) { if (Math.hypot(S.ox - u.ox, S.oy - u.oy) < 2.4) { u.got = true; S.rings++; S.pts += 20; const n = S.row[u.row] = (S.row[u.row] || 0) + 1; E.sfx.star && E.sfx.star(Math.min(3, n - 1));
        if (S.sparks) S.sparks.burst(r.position, S.plane, S.v, n === 5 ? 70 : 40); if (n === 5) { S.pts += 50; E.pop('ALL 5 COINS!', S.plane.position, 'perfect', '+50'); } } } }
    if (S.sparks) S.sparks.update(rdt);
    this.obstacles(E, dt, rdt, t);
    this.live(E, rdt, t);
    this.cull();
    if (S.phase === 'fly') { E.hud(String(S.pts), `${S.rings} coin${S.rings === 1 ? '' : 's'} · CANYON FLIGHT`); E.progress(S.s / L); }
    this.camera(E, rdt, fr);
  },
  // the canyon's props (lane D's kit): merged per 60 m chunk and per material, so each chunk adds a few draws; positions follow the walls' own shape
  dress(E, K, wig, hig) {
    const { THREE } = E, P = S.path; K.updateMatrixWorld(true); const cache = {};
    for (const o of K.children) o.traverse((m) => { if (!m.isMesh) return; const mats = Array.isArray(m.material) ? m.material : [m.material];
      mats.forEach((mt, i) => { if (/^Glow/.test(mt.name)) { const b = new THREE.MeshBasicMaterial({ color: (mt.emissive && mt.emissive.getHex() ? mt.emissive : mt.color).clone(), toneMapped: false }); if (Array.isArray(m.material)) m.material[i] = b; else m.material = b; } }); });
    const parts = (name) => cache[name] || (cache[name] = (() => { const o = K.getObjectByName(name) || (S.oasisK && S.oasisK.getObjectByName(name)); if (!o) return []; const inv = o.matrixWorld.clone().invert(), out = []; o.traverse((m) => { if (m.isMesh && !m.isSkinnedMesh) out.push({ g: m.geometry, mat: m.material, rel: inv.clone().multiply(m.matrixWorld) }); }); return out; })());
    const norm = (g) => { const n = g.attributes.position.count, out = new THREE.BufferGeometry(); out.setAttribute('position', g.attributes.position.clone()); out.setAttribute('normal', g.attributes.normal.clone());   /* (copies: applyMatrix4 must not move the kit's own buffers) */
      const uv = new Float32Array(n * 2), c = new Float32Array(n * 3).fill(1); if (g.attributes.uv) for (let i = 0; i < n; i++) { uv[i * 2] = g.attributes.uv.getX(i); uv[i * 2 + 1] = g.attributes.uv.getY(i); }
      if (g.attributes.color) for (let i = 0; i < n; i++) { c[i * 3] = g.attributes.color.getX(i); c[i * 3 + 1] = g.attributes.color.getY(i); c[i * 3 + 2] = g.attributes.color.getZ(i); }
      out.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); out.setAttribute('color', new THREE.BufferAttribute(c, 3)); out.setIndex(g.index ? g.index.clone() : [...Array(n).keys()]); return out; };
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), SC = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), B = {};
    const put = (s, name, x, y, z, ry, sx, sy = sx, sz = sx) => { const c0 = Math.floor((s + 60) / 60) * 60 - 60; M.compose(V.set(x, y, z), Q.setFromAxisAngle(UP, ry), SC.set(sx, sy, sz));
      for (const p of parts(name)) { const g = norm(p.g).applyMatrix4(M.clone().multiply(p.rel)), k = c0 + ':' + p.mat.uuid; (B[k] || (B[k] = { c0, mat: p.mat, gs: [] })).gs.push(g); } };
    const fr = {}, nearObs = (s) => S.course && S.course.obst.some((o) => Math.abs(o.s - s) < 7), nearGate = (s) => GATES.some((g) => Math.abs(s - g) < 9) || s < 14 || BRIDGES.some((b) => Math.abs(s - b) < 3) || nearObs(s);
    const ledgeAt = (s, side, k) => { P.frame(s, fr); const a = PROF[k], b = PROF[k + 1], u = 0.35 + 0.3 * hh(s * 1.7 + k), lat = side * (fr.w + a[0] + (b[0] - a[0]) * u + (wig(s, side, k) + wig(s, side, k + 1)) / 2), y = fr.f + a[1] + (b[1] - a[1]) * u + (hig(s, side, k) + hig(s, side, k + 1)) / 2;
      return [fr.x + fr.rx * lat, y - 0.15, fr.z + fr.rz * lat]; };
    const bankAt = (s, side, o) => { P.frame(s, fr); const lat = side * (fr.w + o); return [fr.x + fr.rx * lat, fr.f - 0.35 + Math.max(0, o + 0.6) * 0.18, fr.z + fr.rz * lat]; };
    for (let s = -40; s < L + 160; s += 7) {
      const r = hh(s * 0.37 + 1), side = hh(s * 0.91 + 4) < 0.5 ? -1 : 1, ry = hh(s * 2.3) * 6.28, sc = 0.8 + 0.5 * hh(s * 1.1 + 9);
      if (nearGate(s)) continue;
      if (r < 0.22) put(s, hh(s) < 0.5 ? 'SM_Cactus_A' : 'SM_Cactus_B', ...ledgeAt(s, side, hh(s * 3) < 0.6 ? 2 : 4), ry, sc);
      else if (r < 0.5) put(s, hh(s * 5) < 0.5 ? 'SM_Shrub_A' : 'SM_Shrub_B', ...(hh(s * 7) < 0.5 ? bankAt(s, side, -0.4 + hh(s * 8) * 1.1) : ledgeAt(s, side, [2, 4, 6][Math.floor(hh(s * 6) * 3)])), ry, sc);
      else if (r < 0.66) put(s, ['SM_Boulder_A', 'SM_Boulder_B', 'SM_Boulder_C'][Math.floor(hh(s * 4) * 3)], ...bankAt(s, side, -1.9 + hh(s * 9) * 1.2), ry, sc * 0.9);
    }
    for (let s = 20; s < L + 120; s += 19) { if (nearGate(s)) continue; const t = (hh(s * 0.71) < 0.5 ? -1 : 1) * (0.45 + 0.45 * hh(s * 1.3)); P.frame(s, fr); const lat = t * (fr.w - 2.8);   // rocks and shrubs on the floor
      const boulder = hh(s * 2.9) < 0.55; put(s, boulder ? ['SM_Boulder_A', 'SM_Boulder_B', 'SM_Boulder_C'][Math.floor(hh(s * 4.4) * 3)] : (hh(s * 5.5) < 0.5 ? 'SM_Shrub_A' : 'SM_Shrub_B'), fr.x + fr.rx * lat, fr.f + floorH(s, t) - 0.12, fr.z + fr.rz * lat, hh(s * 2.1) * 6.28, boulder ? 0.7 + 0.5 * hh(s * 3.3) : 0.8 + 0.4 * hh(s * 3.7)); }
    for (let s = 60; s < L; s += 95) { if (nearGate(s) || nearGate(s + 6) || nearGate(s - 6)) continue; const side = hh(s * 0.13) < 0.5 ? -1 : 1;   // hoodoos on the first ledge
      put(s, hh(s) < 0.5 ? 'SM_Hoodoo_A' : 'SM_Hoodoo_B', ...ledgeAt(s, side, 2), hh(s * 2) * 6.28, 0.75 + 0.35 * hh(s * 3)); }
    for (const b of BRIDGES) { P.frame(b, fr); put(b, 'SM_RopeBridge', fr.x, fr.f + 21, fr.z, fr.yaw, (fr.w + 9.5) * 2 / 44, 1, 1); }   // rope bridges high across the canyon: he flies under them
    for (const [fs, side] of []) {   /* (no waterfalls since the floor is dry ground) */ P.frame(fs, fr); const lat = side * (fr.w + PROF[4][0] + wig(fs, side, 4) - 0.25), top = fr.f + PROF[4][1] + hig(fs, side, 4), low = fr.f + PROF[3][1] + hig(fs, side, 3);   // waterfalls off the second cliff
      put(fs, 'SM_Waterfall', fr.x + fr.rx * lat, top, fr.z + fr.rz * lat, Math.atan2(-side * fr.rx, -side * fr.rz), 0.75, (top - low) / 20, 0.75); }
    // (2026-12-16) the oasis (lane B's kit): ponds with reeds, lily pads, bushes and palms round them; more bushes on the floor and the banks
    if (S.oasisK) { const fr2 = {}, BU = ['SM_Bush_A', 'SM_Bush_B', 'SM_Bush_C', 'SM_BushFlower'], P2 = (s, lat, y) => { P.frame(s, fr2); return [fr2.x + fr2.rx * lat, fr2.f + y, fr2.z + fr2.rz * lat]; };
      const nearPond = (s, lat) => (S.ponds || []).some((p) => Math.abs(s - p.s) < p.hl + 2.5 && Math.abs(lat - p.lat) < p.hw + 2.2);
      for (const pd of S.ponds || []) { const { s, lat, hl, hw, side } = pd, y = -0.7; P.frame(s, fr);
        put(s, pd.big ? 'SM_Pond_B' : 'SM_Pond_A', ...P2(s, lat, y), fr.yaw + Math.PI / 2 + (hh(s) - 0.5) * 0.2, 1);
        put(s, 'SM_LilyPads', ...P2(s + hl * 0.25, lat - side * hw * 0.2, y + 0.05), hh(s * 3) * 6.28, 1);
        put(s, 'SM_Reeds', ...P2(s - hl + 0.5, lat + side * (hw - 0.7), y), hh(s * 4) * 6.28, 1); put(s, 'SM_Reeds', ...P2(s + hl - 0.9, lat + side * (hw - 0.5), y), hh(s * 5) * 6.28, 0.85);
        put(s, BU[Math.floor(hh(s * 6) * 4)], ...P2(s - hl - 1.2, lat + side * 0.8, y), hh(s * 7) * 6.28, 0.9); put(s, 'SM_BushFlower', ...P2(s + hl + 1.1, lat - side * 0.4, y), hh(s * 8) * 6.28, 0.85);
        put(s, 'SM_PalmSmall', ...ledgeAt(s - 1.5, side, 2), hh(s * 9) * 6.28, 1.15); put(s, 'SM_PalmSmall', ...ledgeAt(s + 3.5, side, 2), hh(s * 11) * 6.28, 0.9); }
      for (let s = 30; s < L + 120; s += 12) { if (nearGate(s)) continue; const t = (hh(s * 0.53) < 0.5 ? -1 : 1) * (0.55 + 0.4 * hh(s * 1.7)); P.frame(s, fr); const lat = t * (fr.w - 2.8); if (nearPond(s, lat)) continue;   // bushes on the floor
        put(s, BU[Math.floor(hh(s * 2.3) * 4)], fr.x + fr.rx * lat, fr.f + floorH(s, t) - 0.1, fr.z + fr.rz * lat, hh(s * 3.1) * 6.28, 0.75 + 0.45 * hh(s * 4.1)); }
      for (let s = 36; s < L + 120; s += 12) { if (nearGate(s)) continue; const side = hh(s * 0.77) < 0.5 ? -1 : 1;   // and on the sandy banks
        put(s, BU[Math.floor(hh(s * 5.3) * 4)], ...bankAt(s, side, -0.6 + hh(s * 6.1) * 1.2), hh(s * 7.1) * 6.28, 0.8 + 0.4 * hh(s * 8.1)); }
      for (let s = 140; s < L; s += 85) { if (nearGate(s)) continue; put(s, 'SM_PalmSmall', ...ledgeAt(s, hh(s * 0.29) < 0.5 ? -1 : 1, hh(s * 1.3) < 0.6 ? 2 : 4), hh(s * 2.7) * 6.28, 0.9 + 0.3 * hh(s)); }   // a palm on a ledge now and then
    }
    for (const k in B) { const b = B[k], g = mergeGeometries(b.gs); if (!g) continue; g.computeBoundingSphere(); const m = new THREE.Mesh(g, b.mat); if (b.mat.isMeshStandardMaterial) b.mat.vertexColors = /Rock|ShrubGreen|CactusGreen|Wood/.test(b.mat.name) || b.mat.vertexColors;
      m.receiveShadow = true; m.userData.noCast = true; E.scene.add(m); const ch = S.chunks.find((c) => c.s0 === b.c0); if (ch) ch.ms.push(m); if (b.mat.name === 'Water' && b.mat.isMeshStandardMaterial && !b.mat.map) { Object.assign(b.mat, { roughness: 0.06, metalness: 0.15, envMapIntensity: 1.4, flatShading: false }); b.mat.emissive.setHex(0x0c4a56); }
      if (b.mat.name === 'Water' && b.mat.map) { S.fallMap = b.mat.map; b.mat.map.wrapS = b.mat.map.wrapT = THREE.RepeatWrapping; } }
    // the ring (lane D: a gold ring with a star in it), the balloons, the eagles
    const ring = K.getObjectByName('SM_Ring'), star = K.getObjectByName('SM_RingStar');
    if (ring && star) { const g = new THREE.Group(), r = ring.clone(true), st = star.clone(true); r.position.set(0, 0, 0); st.position.set(0, 0, 0); st.name = 'SM_RingStar'; g.add(r, st); S.ringProto = g; }
    const bal = K.getObjectByName('SM_Balloon'); S.balloons = [];
    if (bal) for (const [bs, side] of BALLOONS) { P.frame(bs, fr); const b = bal.clone(true), lat = side * (fr.w * 0.5); b.position.set(fr.x + fr.rx * lat, fr.f + 44 + 10 * hh(bs), fr.z + fr.rz * lat); b.rotation.y = hh(bs) * 6; b.userData = { s: bs, y0: b.position.y }; b.traverse((o) => { o.userData.noCast = true; }); E.scene.add(b); S.balloons.push(b); }
    const eg = K.getObjectByName('SM_Eagle'); S.eagles = [];
    if (eg) { const clip = (K.userData.anims || []).find((a) => a.name === 'Flap') || (S.kitAnims || []).find((a) => a.name === 'Flap');
      EAGLES.forEach((es, i) => { const e = cloneSkinned(eg); e.traverse((o) => { o.userData.noCast = true; o.frustumCulled = false; }); e.scale.setScalar(1.6); E.scene.add(e);
        const mix = new THREE.AnimationMixer(e); if (clip) { const a = mix.clipAction(clip); a.time = i * 0.37; a.play(); } S.eagles.push({ e, mix, s: es, s0: es, lat: (i % 2 ? 1 : -1) * 5, y: 13 + 3 * i % 6 }); }); }
  },
  // far mesas and buttes (lane C) beyond the rims, hazed by the fog
  mesas(E, M) {
    const { THREE } = E, P = S.path, fr = {}, src = M.children.filter((o) => /^SM_(Mesa|Butte)/.test(o.name)); S.mesas = [];
    for (let i = 0, s = 30; s < L + 300; s += 115, i++) for (const side of [-1, 1]) { const o = src[(i * 2 + (side > 0 ? 1 : 0)) % src.length]; if (!o) continue; P.frame(s + side * 30, fr);
      const m = o.clone(true), lat = side * (fr.w + 75 + 60 * hh(s + side)); m.position.set(fr.x + fr.rx * lat, fr.f - 8, fr.z + fr.rz * lat); m.rotation.y = hh(s * 3 + side) * 6.28; m.scale.setScalar(0.9 + 0.5 * hh(s * 7 + side));
      m.traverse((q) => { q.userData.noCast = true; if (q.isMesh) q.receiveShadow = false; }); m.userData.s = s; E.scene.add(m); S.mesas.push(m); }
  },
  live(E, rdt, t) {
    if (S.fallMap) S.fallMap.offset.y -= rdt * 1.4;
    for (const b of S.balloons || []) b.position.y = b.userData.y0 + Math.sin(t * 0.5 + b.userData.s) * 1.2;
    const fr = {};
    for (const q of S.eagles || []) { if (S.phase === 'fly' && q.s - S.s < 120) q.s += rdt * 13; if (S.phase !== 'fly' && S.phase !== 'done') q.s = q.s0;
      const near = q.s > S.s - 40 && q.s < S.s + 220; q.e.visible = near; if (!near) continue; S.path.frame(q.s, fr);
      const lat = q.lat + 2 * Math.sin(t * 0.7 + q.s0); q.e.position.set(fr.x + fr.rx * lat, fr.f + q.y + Math.sin(t * 1.3 + q.s0) * 0.8, fr.z + fr.rz * lat); q.e.rotation.set(0, fr.yaw, Math.sin(t * 0.7 + q.s0) * 0.2); q.mix.update(rdt); }
  },
  // only the canyon near him is drawn
  cull() {
    for (const m of S.mesas || []) m.visible = m.userData.s > S.s - 120 && m.userData.s < S.s + 520;
    for (const b of S.balloons || []) b.visible = b.userData.s > S.s - 60 && b.userData.s < S.s + 420;
    for (const c of S.chunks) { const on = c.s1 > S.s - 40 && c.s0 < S.s + 300; for (const m of c.ms) m.visible = on; c.w.visible = on; }
    for (const g of S.gates) { const c = S.cam, open = c && g.xs.some((ax) => Math.abs(c.x - ax) < ARCH_W / 2 - 0.3) && c.y > ARCH_Y - ARCH_H / 2 + 0.6 && c.y < ARCH_Y + ARCH_H / 2 - 0.4;
      if (c && S.phase === 'fly' && c.s > g.s - 5 && c.s < g.s + 5 && !open) g.gone = true; g.m.visible = !g.gone && g.s > S.s - 16 && g.s < S.s + 230; }   /* (and if he still would, the wall steps aside) */   /* (passed: hidden once the camera, 8.4 m behind, is through it) */
    for (const g of S.endGates || []) g.m.visible = g.s > S.s - 40 && g.s < S.s + 300;
    for (const r of S.ringObjs) if (!r.userData.got) r.visible = r.userData.s > S.s - 10 && r.userData.s < S.s + 190;   // (2026-12-15: the frame stays under 100k triangles)
  },
  // the plane and Foxino at (s, ox, oy): heading along the canyon, banking into turns, nose up or down as he climbs or dives
  place(E, fr, rdt, t) {
    const { THREE } = E, p = S.plane;
    p.position.set(fr.x + fr.rx * S.ox, fr.f + S.oy + Math.sin(t * 1.7) * 0.08 + (S.bumpT > 0 ? Math.sin(t * 23) * 0.12 : 0), fr.z + fr.rz * S.ox);
    const k = 1 - Math.exp(-6 * rdt), wob = S.wob > 0 ? Math.sin(t * 18) * 0.25 * S.wob : 0;
    S.roll += (cl(-S.vx * 0.09, -0.8, 0.8) + wob - S.roll) * k; S.pitch += (cl(-S.vy * 0.07, -0.45, 0.45) - S.pitch) * k; S.yawOff += (cl(-S.vx * 0.018, -0.3, 0.3) - S.yawOff) * k;
    p.rotation.set(0, 0, 0, 'YXZ'); p.rotation.order = 'YXZ'; p.rotation.y = fr.yaw - S.yawOff; p.rotation.x = S.pitch; p.rotation.z = S.roll;   // (roll ≤ 0.8 rad: a bank, never upside down)
    if (S.rollT > 0) { S.rollT = Math.max(0, S.rollT - rdt / 0.95); const u = 1 - S.rollT; p.rotation.z += S.rollDir * Math.PI * 2 * u * u * (3 - 2 * u); }   // (a right arch: a happy barrel roll)
    if (S.prop) S.prop.rotation.z += rdt * (30 + S.v * 1.5);
    const J = S.jet; if (J) {   // the jet's parts: flaperons and tailplanes follow the stick, the rudder the turn, the canopy opens at the start and the finish
      const ail = cl(S.vx * 0.05, -0.45, 0.45), elev = cl(-S.vy * 0.06, -0.4, 0.4), boost = S.boostT > 0 ? 1 : 0, grounded = S.phase === 'menu' || S.phase === 'done';
      if (J.FlaperonL) J.FlaperonL.rotation.x = ail; if (J.FlaperonR) J.FlaperonR.rotation.x = -ail;
      if (J.StabL) J.StabL.rotation.x = elev + ail * 0.4; if (J.StabR) J.StabR.rotation.x = elev - ail * 0.4;
      if (J.Rudder) J.Rudder.rotation.y = cl(S.vx * 0.03, -0.35, 0.35);
      S.canopy = (S.canopy || 0) + ((grounded ? 1 : 0) - (S.canopy || 0)) * (1 - Math.exp(-3 * rdt)); if (J.Canopy) J.Canopy.rotation.x = -0.7 * S.canopy;
      S.burn = (S.burn || 0) + ((grounded ? 0.15 : 0.55 + 0.45 * boost) - (S.burn || 0)) * (1 - Math.exp(-5 * rdt));
      if (J.Flame) { const fl = 1 + 0.12 * Math.sin(t * 47) + 0.08 * Math.sin(t * 31 + 1); J.Flame.scale.set(0.75 + 0.35 * S.burn, 0.75 + 0.35 * S.burn, (0.3 + 1.1 * S.burn) * fl); }
      if (J.Nozzle) J.Nozzle.scale.setScalar(0.94 + 0.1 * S.burn);
      if (J.LightL) J.LightL.visible = Math.sin(t * 6) > -0.2; if (J.LightR) J.LightR.visible = Math.sin(t * 6 + 3) > -0.2;
      if (S.trails) { const on = !grounded && (S.boostT > 0 || Math.abs(S.vx) > 6 || S.rollT > 0) ? 1 : 0.25; for (const tr of S.trails) tr.update(rdt, on); }
      if (boost && dtOk(rdt) && J.Exhaust) { const ep = J.Exhaust.getWorldPosition(TMP); E.spray.emit(ep, 1, 0, 0.2, 0, 0.5, 0.08); }
    }
    if (S.surf) { const u = S.surf, ail = cl(S.vx * 0.05, -0.4, 0.4); if (u.AileronL) u.AileronL.rotation.x = ail; if (u.AileronR) u.AileronR.rotation.x = -ail; if (u.Rudder) u.Rudder.rotation.y = cl(S.vx * 0.03, -0.35, 0.35); if (u.Elevator) u.Elevator.rotation.x = cl(-S.vy * 0.06, -0.4, 0.4); }   // (the flaps move as he steers)
    if (S.a) { S.a.pose(this.pilotPose(t, S.roll), 10, rdt); S.a.update(); }
  },
  pilotPose(t, roll) {
    const p = { y: 0, tail: 0 }; for (const j of ['hips', 'spine', 'neck', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'ankleL', 'legR', 'kneeR', 'ankleR']) p[j] = [0, 0, 0];
    p.legL = [-1.5, 0, 0.1]; p.legR = [-1.5, 0, -0.1]; p.kneeL = [1.3, 0, 0]; p.kneeR = [1.3, 0, 0];
    p.spine = [0.05, 0, roll * 0.25]; p.head = [-0.1 + 0.03 * Math.sin(t * 2), 0, -roll * 0.4];
    p.armL = [-1.1, 0, 0.15]; p.armR = [-1.1, 0, -0.15]; p.elbowL = [-0.9, 0, 0]; p.elbowR = [-0.9, 0, 0];
    p.y = -0.45; return p;
  },
  camera(E, rdt, fr) {
    const { THREE } = E, P = S.plane.position, f = new THREE.Vector3(fr.fx, 0, fr.fz), portrait = innerHeight > innerWidth;
    let pos, look, k = 4.5, fov = portrait ? 66 : 58;
    // (the camera rides the canyon's own line behind him, never through a wall on a bend: its sideways offset stays inside the canyon)
    const inC = (ds, lat, up) => { const c = S.path.frame(S.s + ds, {}), m = Math.max(1, c.w - 3.6 + Math.max(0, S.oy + up - 5) * 0.3);   /* (narrow canyon: clear of the walls' bulges) */ lat = cl(lat, -m, m); return new THREE.Vector3(c.x + c.rx * lat, c.f + S.oy + up, c.z + c.rz * lat); };
    if (S.phase === 'done') { S.cam = null; pos = inC(11, S.ox * 0.4 + 1.5, 2.4); look = P.clone(); k = 8; fov = 50;   /* (k 8: a loose camera lags ~v/k metres and drifts onto the plane) */ }
    else { let gd = 99; for (const g of GATES) gd = Math.min(gd, Math.abs(S.s - 8.4 - g)); const up = 3.7 - 2.5 * (1 - sstep(3, 16, gd));   /* (2026-12-16: the camera dips through the arch with him: 3.7 m up it sat above the openings, inside the wall) */
      pos = inC(-8.4, S.ox * 0.9, up); S.cam = { s: S.s - 8.4, x: S.ox * 0.9, y: S.oy + up }; k = 6; look = P.clone().addScaledVector(f, 14).setY(P.y + (portrait ? 2.2 : 1.0)); fov += S.boostT > 0 ? 8 : 0; }
    E.cam(pos, look, k, fov); if (S.snapCam && E.snapCam) { S.snapCam = false; E.snapCam(); }   /* (the finish: a cut to the front view, never a slide through the plane) */ E.focusAt = P; E.focus = P.distanceTo(E.camera.position);
    if (S.lines) S.lines.update(E.camera, rdt, S.phase === 'fly' ? (S.boostT > 0 || S.ccT > 0 ? 1 : S.rollT > 0 ? 0.7 : 0.18) : 0, S.v);
  },
};
// speed lines: thin streaks rushing past the camera, stronger in a boost (one draw, 2 triangles each)
function makeSpeedLines(THREE, scene, N = 36) {
  const pos = new Float32Array(N * 4 * 3), a = new Float32Array(N * 4), idx = [], D = [];
  for (let i = 0; i < N; i++) { const th = Math.random() * Math.PI * 2, r = 2.6 + Math.random() * 4.5; D.push({ th, r, z: -Math.random() * 46, len: 2 + Math.random() * 3 });
    const b = i * 4; idx.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); a.set([0, 0, 1, 1], b); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('a', new THREE.BufferAttribute(a, 1)); g.setIndex(idx);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide, uniforms: { uOn: { value: 0 } },
    vertexShader: 'attribute float a; varying float vA; void main(){ vA = a; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform float uOn; varying float vA; void main(){ gl_FragColor = vec4(1.0, 0.98, 0.92, vA * 0.5 * uOn); }' });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 9; mesh.userData.noCast = true; scene.add(mesh);
  return { update(cam, dt, on, v) {
    m.uniforms.uOn.value += (on - m.uniforms.uOn.value) * (1 - Math.exp(-3 * dt)); mesh.visible = m.uniforms.uOn.value > 0.02; if (!mesh.visible) return;
    mesh.position.copy(cam.position); mesh.quaternion.copy(cam.quaternion);
    D.forEach((d, i) => { d.z += dt * v * 1.6; if (d.z > 1) { d.z = -46; d.th = Math.random() * Math.PI * 2; }
      const cx = Math.cos(d.th) * d.r, cy = Math.sin(d.th) * d.r, tx = -Math.sin(d.th) * 0.025, ty = Math.cos(d.th) * 0.025, b = i * 12;
      pos.set([cx - tx, cy - ty, d.z - d.len, cx + tx, cy + ty, d.z - d.len, cx - tx, cy - ty, d.z, cx + tx, cy + ty, d.z], b); });
    g.attributes.position.needsUpdate = true; } };
}
// (2026-12-16, Michal: "make there like collect particles when collecting coins"): a gold sparkle burst that keeps pace with the jet and fans out round it
function makeSparks(THREE, scene) {
  const N = 200, g = new THREE.BufferGeometry(), pos = new Float32Array(N * 3), col = new Float32Array(N * 3), life = new Float32Array(N), vel = new Float32Array(N * 3); let next = 0;
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('life', new THREE.BufferAttribute(life, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexColors: true,
    vertexShader: 'attribute float life; varying float vL; varying vec3 vC; void main(){ vL = life; vC = color; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = (0.5 + 0.5 * life) * 500.0 / max(1.0, -mv.z); }',
    fragmentShader: 'varying float vL; varying vec3 vC; void main(){ if (vL <= 0.0) discard; vec2 d = gl_PointCoord - .5; float r = length(d); float star = smoothstep(.09, .0, min(abs(d.x), abs(d.y))) * smoothstep(.5, .1, r), core = smoothstep(.22, .12, r); float a = max(core, star) * min(1.0, vL * 2.0); gl_FragColor = vec4(mix(vC, vec3(1.0), core * 0.45), a); }' });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; pts.renderOrder = 4; scene.add(pts);
  const F = new THREE.Vector3(), C = new THREE.Color();
  return {
    burst(p, plane, v, n) { F.set(0, 0, 1).applyQuaternion(plane.quaternion).multiplyScalar(v * 0.72);   // (nearly his pace: they burst out round the jet and drift back past the camera)
      for (let k = 0; k < n; k++) { const i = next, a = Math.random() * 6.283, b = Math.acos(2 * Math.random() - 1), sp = 6 + Math.random() * 6; next = (next + 1) % N;
        pos[i * 3] = p.x; pos[i * 3 + 1] = p.y; pos[i * 3 + 2] = p.z;
        vel[i * 3] = F.x + Math.sin(b) * Math.cos(a) * sp; vel[i * 3 + 1] = F.y + Math.cos(b) * sp + 3; vel[i * 3 + 2] = F.z + Math.sin(b) * Math.sin(a) * sp;
        C.setHex(Math.random() < 0.25 ? 0xffffff : Math.random() < 0.5 ? 0xffd34a : 0xffaa22); col[i * 3] = C.r; col[i * 3 + 1] = C.g; col[i * 3 + 2] = C.b; life[i] = 0.7 + Math.random() * 0.3; } },
    update(dt) { const drag = Math.exp(-2.2 * dt);
      for (let i = 0; i < N; i++) { if (life[i] <= 0) continue; life[i] -= dt * 1.5; vel[i * 3 + 1] -= 3 * dt;
        pos[i * 3] += vel[i * 3] * dt; pos[i * 3 + 1] += vel[i * 3 + 1] * dt; pos[i * 3 + 2] += vel[i * 3 + 2] * dt; }
      g.attributes.position.needsUpdate = true; g.attributes.color.needsUpdate = true; g.attributes.life.needsUpdate = true; void drag; },
  };
}
const THREE_V = (E, x, y, z) => new E.THREE.Vector3(x, y, z);
// a skinned mesh copy with its own skeleton (what SkeletonUtils.clone does), for the eagles
function cloneSkinned(src) {
  const c = src.clone(true), sl = new Map(), cl2 = new Map(), par = (a, b, f) => { f(a, b); for (let i = 0; i < a.children.length; i++) par(a.children[i], b.children[i], f); };
  par(src, c, (a, b) => { sl.set(b, a); cl2.set(a, b); });
  c.traverse((n) => { if (!n.isSkinnedMesh) return; const sm = sl.get(n); n.skeleton = sm.skeleton.clone(); n.bindMatrix.copy(sm.bindMatrix); n.skeleton.bones = sm.skeleton.bones.map((b) => cl2.get(b)); n.bind(n.skeleton, n.bindMatrix); });
  return c;
}
// the gates' banner board (4:1, lane B's UVs: u=0 on the player's left): the game's font, white on the gate's colour, a soft stripe pattern
function banner(THREE, text, bg) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, 1024, 256); g.fillStyle = 'rgba(255,255,255,.13)'; for (let x = -256; x < 1024; x += 96) { g.beginPath(); g.moveTo(x, 256); g.lineTo(x + 128, 0); g.lineTo(x + 176, 0); g.lineTo(x + 48, 256); g.fill(); }
  g.strokeStyle = '#fff6d8'; g.lineWidth = 14; g.strokeRect(14, 14, 996, 228);
  const size = Math.min(150, 1700 / Math.max(6, text.length)); g.font = `400 ${size}px "Luckiest Guy", "Lilita One", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineWidth = 20; g.strokeStyle = 'rgba(29,22,64,.85)'; g.strokeText(text, 512, 138); g.fillStyle = '#ffffff'; g.fillText(text, 512, 138);
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.MeshStandardMaterial({ map: t, roughness: 0.6, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: 0.25 });
}
let TMP = null, TMPO = null; const dtOk = (dt) => dt > 0.002;
// a wingtip contrail: a ribbon following the tip's last ~0.8 s, fading out along its length (one draw, 2×N triangles)
function makeTrail(THREE, scene, tip, N = 28) {
  TMP = TMP || new THREE.Vector3();
  const pos = new Float32Array(N * 2 * 3), alpha = new Float32Array(N * 2), idx = [], hist = [];
  for (let i = 0; i < N - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  for (let i = 0; i < N; i++) { alpha[i * 2] = alpha[i * 2 + 1] = 1 - i / (N - 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('a', new THREE.BufferAttribute(alpha, 1)); g.setIndex(idx);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uOn: { value: 0 } },
    vertexShader: 'attribute float a; varying float vA; void main(){ vA = a; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform float uOn; varying float vA; void main(){ gl_FragColor = vec4(1.0, 1.0, 1.0, vA * vA * 0.55 * uOn); }' });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.userData.noCast = true; scene.add(mesh);
  const up = new THREE.Vector3();
  return { mesh, update(dt, on) {
    m.uniforms.uOn.value += (on - m.uniforms.uOn.value) * (1 - Math.exp(-4 * dt));
    const p = tip.getWorldPosition(new THREE.Vector3()); hist.unshift(p); if (hist.length > N) hist.length = N;
    up.set(0, 1, 0).applyQuaternion(tip.getWorldQuaternion(new THREE.Quaternion())).multiplyScalar(0.09);
    for (let i = 0; i < N; i++) { const h = hist[Math.min(i, hist.length - 1)]; pos.set([h.x + up.x, h.y + up.y, h.z + up.z], i * 6); pos.set([h.x - up.x, h.y - up.y, h.z - up.z], i * 6 + 3); }
    g.attributes.position.needsUpdate = true; } };
}
function mergeGeos(THREE, gs) {
  let n = 0; for (const g of gs) n += g.attributes.position.count; const P = new Float32Array(n * 3), C = new Float32Array(n * 3); let o = 0;
  for (const g of gs) { P.set(g.attributes.position.array, o * 3); C.set(g.attributes.color.array, o * 3); o += g.attributes.position.count; }
  const m = new THREE.BufferGeometry(); m.setAttribute('position', new THREE.BufferAttribute(P, 3)); m.setAttribute('color', new THREE.BufferAttribute(C, 3)); return m;
}
// a stand-in toy plane until the Blender model is in (nose +Z): a fat orange body, purple wings and tail, a yellow cowl, a spinning propeller
function toyPlane(THREE) {
  const g = new THREE.Group(), M = (c, r = 0.5) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: 0.05 });
  const add = (geo, mat, x, y, z, rx = 0, ry = 0, rz = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); m.castShadow = true; g.add(m); return m; };
  const orange = M(0xff7d22), purple = M(0x7b3fd1), yellow = M(0xffcd2e), cream = M(0xfff1d6), dark = M(0x3a3348, 0.7);
  add(new THREE.CapsuleGeometry(0.62, 2.4, 8, 18), orange, 0, 0, 0, Math.PI / 2);
  add(new THREE.CylinderGeometry(0.66, 0.7, 0.5, 20), yellow, 0, 0, 1.75, Math.PI / 2);
  add(new THREE.TorusGeometry(0.5, 0.08, 8, 20), cream, 0, 0.45, -0.3, Math.PI / 2);
  add(new THREE.BoxGeometry(5.2, 0.12, 1.1), purple, 0, -0.25, 0.35);
  add(new THREE.BoxGeometry(1.9, 0.08, 0.6), purple, 0, 0.05, -1.75);
  add(new THREE.BoxGeometry(0.08, 0.85, 0.65), purple, 0, 0.45, -1.8);
  for (const sx of [-0.7, 0.7]) { add(new THREE.CylinderGeometry(0.06, 0.06, 0.7, 8), dark, sx, -0.75, 0.6); add(new THREE.CylinderGeometry(0.24, 0.24, 0.16, 16), dark, sx, -1.08, 0.6, 0, 0, Math.PI / 2); }
  const prop = new THREE.Group(); prop.position.set(0, 0, 2.05); g.add(prop);
  const blade = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.7, 0.05), dark); prop.add(blade); const hub = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.35, 14), yellow); hub.rotation.x = Math.PI / 2; hub.position.z = 0.12; prop.add(hub);
  return { g, prop };
}
