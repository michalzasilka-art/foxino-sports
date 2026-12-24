// TINY TEAM 2 · planet 2 · HOT & COLD: the PLACE (Coder 4, 23 Dec 2026). The rules are in p2.js.
// The planet has come open along one giant zip. +x = left on the screen = hot = {a}, -x = right = cold = {b}; both walk to +z. The zip (zip.js, Blender C) is the line between the two halves of the screen.
// Every floor and wall is a plain box of phys.js; what one SEES on it is the kit (hotcold.glb, kit.glb). ?grey=1 = the plain boxes.
//
//   z  -8 .. 13   the landing: the slider stands at 3, both take his handles and ride to 10            height 0
//     15 .. 34    lava before {a}, ice before {b} · the first opposites (28) · the cords (30.5)      height 0
//     38 .. 67    ramps, geysers, the bridge over the open zip with the first word gate (62)            2.6 and 5.2
//     67 .. 101   the raft: warm goes up, cold goes down, five rings; it follows the zip's two bends    3 to 8
//    101 .. 114   the top: more opposites (108), the cords (110.5)                                      5.2
//    114 .. 184   the race down the frozen waterfall, the slider runs between them                      5.2 -> 2.6 -> 0
//    184 .. 206   the second word gate (191), the slider's handles (198), the end of the zip            0
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { material } from '/shared/future/future.js?v=1';
import { loadKit, makeKit } from '/shared/future/kit.js?v=2';
import { makeZip, lowForms } from '/shared/future/zip.js?v=1';
import * as LOOK from './ziplook.js?v=4';
const PI = Math.PI, GREY = /[?&]grey=1/.test(location.search), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); };
export const F1 = 2.6, F2 = 5.2, Z0 = -8, USE = 0x2fd8d0, WAY = 0xffc24a, CARE = 0xf04aa8, HOT = 0xff7a2a, COLD = 0x8fd0ff;
export const LIST = ['start', ...Array(19).fill('closed'), 'bend-left', 'closed', 'closed', 'bend-right', ...Array(27).fill('closed'), 'end'];
export const PLACES = {
  start: { a: { x: 1.7, y: 0, z: -4.6 }, b: { x: -1.7, y: 0, z: -4.6 }, yaw: 0 }, van: { x: 0, y: 0, z: -13.9, yaw: 0 }, stops: [3, 10, 35, 112, 198, 205.6],
  pool: { x: 9.4, z: 20.5, rx: 5.5, rz: 4.5 }, walls: [{ x: -9, z: 17.8 }, { x: -9, z: 23.6 }], wall: { w: 10.4, h: 3, d: 1.3 },
  talk: [{ z: 28, y: 0, x: 9.2 }, { z: 108, y: F2, x: 9.2 }], gap: 2.45, cords: [{ z: 30.5, y: 0, x: 5.2 }, { z: 110.5, y: F2, x: 5.6 }], grip: { x: 2.24, y: 0.98, z: -0.35 },
  bell: { x: 0, y: 0, z: 29.5 }, jet: { x: -8.5, y: F1, z: 53.1, r: 1.5 }, steps: [{ x: 8.5, z: 52, h: 3.42 }, { x: 8.5, z: 53.25, h: 4.3 }, { x: 8.5, z: 54.4, h: 5.12 }],
  gates: [{ x: 0, y: F2, z: 62.4, wall: 26 }, { x: 0, y: 0, z: 191, wall: 28 }], raft: { z0: 70.2, z1: 98, w: 6, d: 5.6, y: F2, v: 2.6, low: 3.1, high: 8.3 }, rings: [75.6, 80.2, 84.8, 89.4, 94],
  lane: { x: 7.5, w: 4.4, z0: 114, z1: 184 }, blocks: [{ w: 'b', z: 129 }, { w: 'a', z: 133 }, { w: 'a', z: 139.5 }, { w: 'b', z: 143.5 }, { w: 'b', z: 150 }, { w: 'a', z: 154 }, { w: 'a', z: 176 }, { w: 'b', z: 176 }], boost: [122, 136, 147, 164], boostX: [1.1, -1.1, 1.1, -0.9],
  bips: [{ x: 11.4, y: 0, z: -1.5, yaw: -PI / 2 }, { x: -11.6, y: 0, z: 33.6, yaw: PI / 2 }, { x: -11.4, y: F2, z: 58.2, yaw: PI / 2 }, { x: 11.4, y: F2, z: 103, yaw: -PI / 2 }, { x: 11.4, y: 0, z: 186, yaw: -PI / 2 }],
};
// how high the slide is at a place: two falls of 2.6 m and a river between them
const FALL = [[114, F2], [118, F2 - 0.65], [122, F1 + 0.65], [126, F1], [158, F1], [162, F1 - 0.65], [166, 0.65], [170, 0.02], [188, 0.02]];
const P0boost = () => PLACES.boost.map((z, i) => ({ z, dx: PLACES.boostX[i] }));
export const laneY = (z) => { for (let i = 1; i < FALL.length; i++) if (z <= FALL[i][0]) { const [a, h] = FALL[i - 1], [b, k] = FALL[i]; return h + (k - h) * cl((z - a) / (b - a)); } return 0; };

let RAW = null, KIT = null;
export async function load(G) { const low = G.E.low; const [g, k] = await Promise.all([RAW || new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(new URL('../models/hotcold.glb?v=2', import.meta.url).href), GREY ? null : loadKit({ low, accent: HOT })]); if (!RAW) { RAW = g; if (low) lowForms(g.scene); LOOK.cutHills(g.scene); } KIT = k; }

export function place(G, D) {
  const low = G.E.low, H = D.H = makeKit(RAW.scene.clone(true), { low }), FM = D.forms = LOOK.forms(H, low), K = D.K = KIT, see = !K; D.kit = !!K;
  const box = (o) => G.box(see || o.see ? o : { ...o, mesh: false, cam: o.cam ?? true }), ramp = (o) => G.ramp(see ? o : { ...o, mesh: false, cam: true }), cyl = (o) => G.cyl(see || o.see ? o : { ...o, mesh: false, cam: o.cam ?? true }), air = (x, y, z, w, h, d) => G.box({ x, y, z, w, h, d, mesh: false, safe: false });
  const TONE = { a: [0xf6c49c, 0xe9a679, 0xd98a5c], b: [0xf4f8ff, 0xc9dcfb, 0xa6c4f2] }, side = (w) => (w === 'a' ? 1 : -1);
  const slab = (x0, x1, z0, z1, y, h, color, o = {}) => box({ x: (x0 + x1) / 2, y: y - h, z: (z0 + z1) / 2, w: x1 - x0, h, d: z1 - z0, color, look: 'matt', round: 0.12, ...o });

  // ---------- the zip and what lies on both sides of it
  const zip = D.zip = makeZip(H, LIST, { z: Z0, low }); G.add(zip.root); zip.set(PLACES.stops[0] - Z0);
  for (const w of ['a', 'b']) { const s = side(w); for (const [z0, z1] of [[-8, 48], [166, 208]]) { slab(Math.min(s * 4, s * 14.4), Math.max(s * 4, s * 14.4), z0, z1, 0, 1, TONE[w][0], { round: 0.02 }); air(s * 14.6, 0, (z0 + z1) / 2, 0.6, 8, z1 - z0); } }
  air(0, 0, -8, 30, 8, 0.6); air(0, 0, 205.5, 30, 8, 0.6);
  // the middle: a floor in pieces of 2 m, as wide as the zip is closed there
  D.strips = []; for (const [z0, z1] of [[-8, 48], [166, 206]]) for (let z = z0; z < z1; z += 2) for (const s of [1, -1]) D.strips.push({ s: G.box({ x: s * 2, y: -1, z: z + 1, w: 4, h: 1, d: 2, mesh: false }).solid, z: z + 1, e: s });
  D.shut = () => { for (const q of D.strips) { const g = zip.gap(q.z); q.s.solid = g < 3.8; q.s.w = 4 - g; q.s.x = q.e * (4 + g) / 2; } }; D.shut();   // (they grow out from both sides, as the ground does)

  // ---------- heights: terraces beside the zip, the bridge over it, the top
  const wall = (x, y, z, w, h, d, c = 0xb3bacb) => box({ x, y, z, w, h, d, color: c, look: 'matt', round: 0.08, safe: false }), rail = (x, y, z, w, d) => { if (K) (D.railK = D.railK || []).push(...LOOK.rails(K, x, y, z, w, d).map((q) => ({ h: q.h, x: x + q.dx, z: z + q.dz, off: false }))); return box({ x, y, z, w, h: see ? 0.5 : 0.95, d, color: 0xdfe4ee, look: 'matt', round: 0.1, safe: false, cam: false }); };
  D.floors = [];
  const deck = (x0, x1, z0, z1, y, tone, o = {}) => { const m = slab(x0, x1, z0, z1, y, o.from != null ? y - o.from : 0.5, tone, o); if (K) K.floor({ x: (x0 + x1) / 2, y, z: (z0 + z1) / 2, w: x1 - x0, d: z1 - z0, way: D.floors.length, color: LOOK.TINT[o.side || 'c'], engine: false }); D.floors.push({ x: (x0 + x1) / 2, z: (z0 + z1) / 2, w: x1 - x0, d: z1 - z0, y, m, ...o }); return m; };
  for (const w of ['a', 'b']) { const s = side(w), T = TONE[w], X = (a, b) => [Math.min(s * a, s * b), Math.max(s * a, s * b)];
    for (const i of [0, 1]) ramp({ x: s * 7.5, y: i * 1.3, z: 40 + i * 4, w: 4, h: 1.3, d: 4, color: T[2], look: 'matt' }); box({ x: s * 7.5, y: 0, z: 44, w: 4, h: 1.29, d: 4, color: T[2], look: 'matt', safe: false }); if (K) for (const i of [0, 1]) K.add('ramp-4', { x: s * 7.5, y: i * 1.3, z: 40 + i * 4, color: LOOK.TINT[w] });
    deck(...X(4.6, 13.4), 46, 51, F1, T[1], { from: 0, side: w, land: 1 }); deck(...X(4.6, 13.4), 55.2, 57.8, F2, T[1], { from: 0, side: w, land: 1 }); air(s * 13.6, F1, 50.5, 0.4, 9, 9); air(s * 13.6, F2, 61, 0.4, 7, 12.4);
    deck(...X(4.6, 13.4), 104.2, 114, F2, T[1], { from: 0, side: w, land: 1 }); air(s * 13.6, F2, 107.6, 0.4, 7, 13);
    rail(s * 4.75, F2, 56.6, 0.26, 2.4); rail(s * 4.75, F2, 107, 0.26, 5); rail(s * 4.75, F2, 113, 0.26, 2); rail(s * 4.75, F1, 48.5, 0.26, 5); rail(s * 11.6, F2, 113.9, 3.7, 0.26); rail(s * 4.95, F2, 113.9, 0.6, 0.26); }
  deck(-13.4, 13.4, 57.8, 67, F2, 0xd8deea, {}); deck(-13.4, 13.4, 101.2, 104.2, F2, 0xd8deea, {}); for (const s of [1, -1]) { rail(s * 8.3, F2, 66.87, 10, 0.26); rail(s * 8.3, F2, 101.33, 10, 0.26); }

  // ---------- the lava lake and the walls of ice
  const P = PLACES.pool; for (const [x, z, w, d] of [[4.3, 20.5, 1, 6.4], [13.9, 16.8, 1.4, 1.6], [13.9, 24.2, 1.4, 1.6]]) air(x, 0, z, w, 3, d); D.pool = {}; if (see) { const E = (c, y) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.12, 36), G.mat('matt', { color: c })); m.scale.set(P.rx, 1, P.rz); m.position.set(P.x, y, P.z); G.add(m); return m; }; D.pool.hot = E(0xff5a1c, 0.06); D.pool.cold = E(0xbfe0ff, 0.08); } else { D.pool.hotH = FM.add('hot-pool', { x: P.x - 0.15, z: P.z }); D.pool.coldH = FM.add('cold-pool', { x: P.x - 0.15, y: 0.01, z: P.z }).show(false); D.pool.floor = G.box({ x: P.x, y: 0, z: P.z, w: P.rx * 1.7, h: 0.13, d: P.rz * 1.75, mesh: false, cam: false, safe: false }).solid; D.pool.floor.solid = false; }
  D.walls = PLACES.walls.map((q) => { const W = PLACES.wall, m = box({ ...q, y: 0, ...W, color: 0x9ccbff, look: 'jelly', safe: false }), C = []; if (K) for (let i = 0; i < 6; i++) { const big = i < 4, x = q.x + (big ? (i - 1.5) * 2.7 : (i - 4.5) * 5), z = q.z + (big ? 0 : -0.7), a = i * 1.9 + q.z; C.push({ h: FM.add(big ? 'cold-stones-1' : 'cold-stones-2', { x, y: 0, z, yaw: a, s: big ? 1.12 : 1.2 }), x, z, a, big }); } return { m, k: 0, C }; });

  // ---------- two geysers: the frozen one lifts {b} when {a} melts it, the hot one becomes stairs of ice for {a} when {b} freezes it
  const J = PLACES.jet; cyl({ x: J.x, y: F1 - 0.3, z: J.z, r: J.r, h: 0.3, color: 0xc9d0de, look: 'matt' });
  if (K) { const T3 = (n, x, y, z, o = {}) => { const g = H.thing(n, { colours: {}, ...o }); g.position.set(x, y, z); G.add(g); return g; }; D.gey = { cold: T3('cold-geyser', J.x, F1 - 0.12, J.z), hot: T3('hot-geyser', J.x, F1 - 0.12, J.z), a: T3('hot-geyser', 8.5, F1 - 0.12, 53.1), b: T3('cold-geyser', 8.5, F1 - 0.12, 53.1) }; for (const k in D.gey) D.gey[k + 'J'] = D.gey[k].getObjectByName((k === 'hot' || k === 'a' ? 'hot' : 'cold') + '-geyser-jet'); for (const s of [1, -1]) K.floor({ x: s * 8.5, y: F1 - 0.16, z: 53.1, w: 5, d: 4.2, color: LOOK.TINT[s > 0 ? 'a' : 'b'], engine: false }); } D.steps = PLACES.steps.map((q) => { const m = cyl({ x: q.x, y: 0, z: q.z, r: 0.78, h: q.h, color: 0xbfe0ff, look: 'jelly', ...(K ? { mesh: LOOK.iceStep(q.h, 0.78) } : {}), safe: false, see: 1 }); m.solid.solid = false; m.visible = false; return m; });

  // ---------- the raft between the bridge and the top
  const R = PLACES.raft; D.raft = { z: R.z0, y: R.y, v: 0, on: false, done: false, x: 0 }; const at = (dx, dy, dz) => () => ({ x: D.raft.x + dx, y: D.raft.y + dy, z: D.raft.z + dz });
  D.raftM = G.mover(box({ x: 0, y: R.y - 0.5, z: R.z0, w: R.w, h: 0.5, d: R.d, color: 0xe4e8f2, look: 'matt', round: 0.16, safe: false }), at(0, -0.5, 0)); D.raftR = [1, -1].map((s) => G.mover(box({ x: s * 2.87, y: R.y, z: R.z0, w: 0.26, h: 0.6, d: R.d, color: 0xc9d0de, look: 'matt', safe: false, cam: false }), at(s * 2.87, 0, 0)));
  if (K) { D.raftK = [{ h: K.floor({ x: 0, y: R.y, z: R.z0, w: R.w, d: R.d, way: 8, color: LOOK.TINT.c }), dx: 0, dz: 0 }]; for (const s of [1, -1]) for (const q of LOOK.rails(K, s * 2.87, R.y, R.z0, 0.26, R.d)) D.raftK.push({ ...q, dx: s * 2.87 }); }

  // ---------- the slide
  const L = PLACES.lane; for (const w of ['a', 'b']) { const s = side(w), c = w === 'a' ? 0xffd9b8 : 0xd6e8ff; for (let i = 1; i < FALL.length; i++) { const [a, h] = FALL[i - 1], [b, k] = FALL[i]; if (h - k < 0.05) { if (a < 170) slab(s * L.x - L.w / 2, s * L.x + L.w / 2, a, b, h, 0.4, c, { safe: false }); } else ramp({ x: s * L.x, y: k, z: (a + b) / 2, w: L.w, h: h - k, d: b - a, yaw: PI, color: c, look: 'matt', safe: false }); }
    if (K) LOOK.slide(K, s * L.x, LOOK.TINT[w]); else for (const e of [1, -1]) box({ x: s * L.x + e * (L.w / 2 + 0.15), y: 0, z: 142, w: 0.3, h: F1 + 0.4, d: 32, color: 0xb3bacb, look: 'matt', solid: false }); }
  D.bars = ['a', 'b'].map((w) => box({ x: side(w) * L.x, y: F2, z: 114.2, w: L.w, h: 0.9, d: 0.22, color: LOOK.CARE, look: K ? 'glow' : 'matt', safe: false, cam: false, see: 1 }));
  D.blocks = PLACES.blocks.map((q) => { const y = laneY(q.z), s = side(q.w), ice = q.w === 'b', m = new THREE.Mesh(ice ? G.roundBox(L.w - 0.2, 1.7, 0.9, 0.2).translate(0, y < 1 ? 0 : 0, 0) : new THREE.CylinderGeometry(2, 2.1, 0.14, 24).scale(1, 1, 0.8).translate(0, 0.07, 0), G.mat(ice ? 'jelly' : 'glow', { color: ice ? 0x9ccbff : 0xff5a1c })); m.position.set(s * L.x, y, q.z); if (!K) G.add(m); const C = K ? [-0.95, 0.95].map((e, i) => { const x = s * L.x + e, h = FM.add((ice ? 'cold' : 'hot') + '-stones-1', { x, y: y - 0.1, z: q.z, yaw: i * 2.4 + q.z, s: 0.78 }, 30); return { h, x, y: y - 0.1, z: q.z, a: i * 2.4 + q.z }; }) : []; return { C, ...q, m, x: s * L.x, y, k: 0, open: false, hit: false }; });

  D.boost = LOOK.arrows(G, P0boost().flatMap((q) => ['a', 'b'].map((w) => ({ x: side(w) * L.x + q.dx, dx: q.dx, y: laneY(q.z), z: q.z, pitch: Math.atan((laneY(q.z - 0.5) - laneY(q.z + 0.5))) }))));
  if (K) { LOOK.land(H, low, FM); K.floor({ x: 0, y: 0.1, z: -12, w: 9, d: 8, way: -1, color: LOOK.TINT.c }); }

  // ---------- the slider himself
  const sl = D.slider = H.thing('slider', { colours: {} }); G.add(sl); D.sl = Object.fromEntries(['body', 'ring', 'stalk-1', 'stalk-2', 'eye-1', 'eye-2', 'eye-1-upper', 'eye-1-lower', 'eye-2-upper', 'eye-2-lower', 'grip-1', 'grip-2'].map((n) => [n, sl.getObjectByName('slider-' + n)]));
  D.body = G.box({ x: 0, y: 0, z: 3, w: 4.2, h: 3, d: 4, mesh: false, safe: false }); D.sit = () => { const p = zip.p, q = zip.place(p); sl.position.set(q.x, q.y, q.z); sl.rotation.y = q.turn; G.place(D.body, { x: q.x, y: 0, z: q.z + 0.3 }); }; D.sit();
  D.farP = LOOK.farParts(H, K, zip, Z0, (F) => !(D.raftK || []).some((q) => q.h === F)); LOOK.lightShade(H, 1.06, 0, /(hot|cold)-stones/); if (K) LOOK.lightShade(K, 1, 0.015); LOOK.thingShade(H); LOOK.trueSight(H);
  H.done(); G.add(H.root); return D;   // (K.done() comes in p2.js, when the gates, cages and buttons are there)
}
export { material, LOOK };
