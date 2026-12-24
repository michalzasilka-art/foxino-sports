// TINY TEAM 2 · planet 3 · CARGO MOON: the PLACE (Coder 1, 24 Dec 2026). The rules are in p3.js.
// One giant sheet of cardboard, 28 m wide; the tape in its middle (x = 0) is the line between the two halves of the screen. +x = left on the screen = {a}, -x = right = {b}; both walk to +z. fold.js (Blender C) folds it:
// everything here is placed FLAT, only the pictures are turned. "Behind" is always +z: further along the way, for both.
//
//   z  -8 .. 26    the start; pieces 1 (flat, on the right half) and 2 (folded, on the left half); the ropes (24)      gate 29
//      32 .. 56    piece 3: parcels on, under, behind things on the left half, the scanner on the right one; the ropes (45); piece 4 (right half)      gate 59.5
//      64 .. 86    the bell; pieces 5 (right half) and 6 (left half) at the same time; the ropes (72)      gate 90
//      99 .. 114   the big parcel for two, the puzzle
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadKit } from '/shared/future/kit.js?v=2';
import { makeFold } from '/shared/future/fold.js?v=2';
const PI = Math.PI, here = (f) => new URL(f, import.meta.url).href;
export const CARD = 0xdc9c5f, TINTS = [0xe2a869, 0xd39355, 0xe9b87f, 0xc98a50, 0xd8a06a], COL = { green: 0x2fae62, orange: 0xff8a1e, purple: 0x7d55e0, yellow: 0xffd21c, pink: 0xff6fb0 };
export const PLACES = {
  start: { a: { x: 2.4, y: 0, z: -3.6 }, b: { x: -2.4, y: 0, z: -3.6 }, yaw: 0 }, z0: -8, z1: 120, ropes: [24, 45, 72], rope: 3.2, gates: [29, 59.5, 90], bell: { x: 3.6, y: 0, z: 64 }, scan: { x: -7.6, z: 43 }, big: { x: 0, y: 0, z: 99.5 }, puzzle: { x: 0, y: 0.9, z: 114 },
  bips: [{ x: 11.6, y: 0, z: 1, yaw: -PI / 2 }, { x: -11.6, y: 0, z: 25, yaw: PI / 2 }, { x: 11.6, y: 0, z: 52.4, yaw: -PI / 2 }, { x: -11.6, y: 0, z: 64.4, yaw: PI / 2 }, { x: 11.6, y: 0, z: 97, yaw: -PI / 2 }], van: { x: 0, y: 4, z: -13 },
};
const P0 = PLACES;
// the things that stand there. col = it comes in a strong colour, box = its solid parts [x, y, z, w, h, d], top = where a mark over it hangs. The places round it are in parcels.json (spots)
const THING = {
  big: { piece: 'parcel', col: 1, s: 1.55, box: [[0, 0, 0, 1.9, 1.72, 1.9]], top: 1.72 }, block: { col: 1, box: [[0, 0, 0, 4, 2.42, 4]], top: 2.42 }, 'block-low': { col: 1, box: [[0, 0, 0, 4, 1.22, 3.6]], top: 1.22 },
  'open-box': { col: 1, box: [[0, 0, 0, 4.1, 1.9, 3.1]], top: 2.1 }, table: { box: [[0, 1.5, 0, 4, 0.22, 2.1]], top: 1.72 }, buggy: { col: 1, box: [[0, 0, 0, 2.2, 1.12, 4], [0, 1.12, -1, 2, 1.2, 1.5]], top: 2.3 },
  shelf: { box: [[0, 1.46, 0, 4.4, 0.16, 1.7], [0, 2.96, 0, 4.4, 0.16, 1.7], [2.12, 0, 0, 0.16, 3.5, 1.7], [-2.12, 0, 0, 0.16, 3.5, 1.7]], top: 3.3 },
};
// the six jobs: who reads, who has the tool, on which half, what stands there [thing, x, z] and which places carry an answer [where, thing, so many metres further out]. The first places are far from each other: a short lesson has only two or three answers.
// how: read = the reader has the question, the answers hang at the places for the one with the tool · see = the other way round: the reader sees the answers on his wall · pass = the answers are on the parcels, the questions come one after the other at the scanner
export const JOBS = [
  { reader: 'a', doer: 'b', side: -1, how: 'read', things: [['big', 6.4, 6], ['big', 8.6, 11], ['big', 6.4, 16], ['table', 8.6, 21]], places: [['under', 0], ['under', 1], ['under', 2], ['under', 3]] },
  { reader: 'b', doer: 'a', side: 1, how: 'read', things: [['block', 7.6, 8.6], ['open-box', 7.6, 16.6], ['table', 8, 22.6]], places: [['behind', 0], ['in', 1], ['on', 2], ['next to', 0]] },
  { reader: 'b', doer: 'a', side: 1, how: 'pass', things: [['table', 7.4, 36.6], ['block-low', 7.6, 46]], places: [['under', 0], ['on', 1, -1.1], ['next to', 0], ['behind', 1], ['behind', 0]] },
  { reader: 'a', doer: 'b', side: -1, how: 'see', things: [['open-box', 7.6, 35.6], ['buggy', 7.4, 50.6]], places: [['in', 0], ['on', 1], ['behind', 0], ['in front of', 1]] },
  { reader: 'a', doer: 'b', side: -1, how: 'see', things: [['block-low', 7.4, 69], ['open-box', 7.6, 77]], places: [['on', 0], ['in', 1], ['behind', 0], ['behind', 1]] },
  { reader: 'b', doer: 'a', side: 1, how: 'see', things: [['shelf', 8, 69.6], ['block', 7.6, 76.6], ['table', 8, 83]], places: [['on', 0], ['behind', 1], ['on', 2], ['behind', 0]] },
];
const SPOT = { big: { under: [0, 0, 0] } };
export const load = (G) => Promise.all([loadKit({ url: here('../models/parcels.glb?v=1'), low: G.E.low, accent: COL.orange, ground: CARD }), loadKit({ low: G.E.low, accent: COL.yellow, ground: 0xe6d2bb }), fetch(here('../models/parcels.json?v=1')).then((r) => r.json())]).then((a) => { load.ed = a; });

export function place(G, D) {
  const [K, K2, J] = load.ed, F = D.F = makeFold({ THREE, K, z0: P0.z0, z1: P0.z1 }); D.K = K; D.K2 = K2; D.JS = J; let n = 0; const tint = () => TINTS[(n += 7) % 5], len = P0.z1 - P0.z0, mid = (P0.z1 + P0.z0) / 2, no = { mesh: false, cam: false };
  G.box({ x: 0, y: -1, z: mid, w: 29, h: 1, d: len + 1, ...no }); for (const s of [1, -1]) G.box({ x: s * 14.3, y: 0, z: mid, w: 0.8, h: 7, d: len, ...no }); G.box({ x: 0, y: 0, z: P0.z0 - 0.2, w: 29, h: 7, d: 0.8, ...no }); G.box({ x: 0, y: 0, z: P0.z1 + 0.2, w: 29, h: 7, d: 0.8, ...no });
  // a big thing is a tree of its own: when it stands between a lens and its player it becomes see-through for this lens (G.veil)
  const tree = (name, x, z, colour) => { const g = K.thing(name, { colour, ground: colour }); g.position.set(x, 0, z); F.group(x < 0 ? -1 : 1).add(g); G.veil(g); return { g, move(a, y, b) { g.position.set(a, y, b); return this; } }; };
  // the things of the jobs, each job with its own colours
  let cols = []; D.J = JOBS.map((q, i) => { if (i % 2 === 0) cols = G.shuffle(Object.keys(COL));   /* (two jobs are seen at the same time: no colour twice) */ const T = q.things.map(([name, x, z]) => { const t = THING[name], piece = t.piece || name, c = t.col ? cols.shift() : null, s = t.s || 1, h = t.s ? F.add(piece, { x: q.side * x, z, side: q.side, color: c ? COL[c] : tint(), s, sy: s }) : tree(piece, q.side * x, z, c ? COL[c] : tint()); for (const [bx, by, bz, w, hh, d] of t.box) G.box({ x: q.side * x + bx, y: by, z: z + bz, w, h: hh, d, ...no }); return { name, x: q.side * x, z, h, top: t.top, up: 0 }; });
    const P = q.places.map(([prep, k, dx = 0]) => { const t = T[k], a = (SPOT[t.name] || (J[t.name] && J[t.name].spots) || {})[prep] || (prep === 'in front of' ? [0, 0, -2.9] : [0, 0, 0]), out = prep === 'next to' ? q.side : 1; return { prep, t, x: t.x + a[0] * out + dx * q.side, y: a[1], z: t.z + a[2], my: prep === 'under' || prep === 'in' ? t.top + 0.15 : a[1] + 0.05, ly: prep === 'behind' ? t.top + 0.8 : prep === 'next to' || prep === 'in front of' ? 0.9 : t.top + 0.15 }; });   /* (my = the ring, ly = the label with the answer: what is behind something hangs above it, so no label stands before another one) */
    return { ...q, i, T, P, right: 0, n: 0, q: null, row: 0, tries: 1, mid: P[0].z, state: 'idle', tried: new Set(), t0: 0, at: 0 }; });
  // the walls beside the gates, the scanner
  for (const z of P0.gates) for (const s of [1, -1]) { F.add('block', { x: s * 6.3, z, side: s, color: tint() }); F.add('block', { x: s * 10.4, z, side: s, color: tint() }); F.add('parcel-tall', { x: s * 13.1, z, side: s, color: tint(), s: 1.25, sy: 1.2 }); G.box({ x: s * 9.1, y: 0, z, w: 10, h: 6, d: 3.6, ...no }); }
  { const g = D.scan = K.thing('scan-gate', {}); g.position.set(P0.scan.x, 0, P0.scan.z); g.rotation.y = PI / 2; F.group(-1).add(g); for (const e of [-1, 1]) G.box({ x: P0.scan.x, y: 0, z: P0.scan.z + e * 2.55, w: 1.1, h: 3.9, d: 0.6, ...no }); }
  // the puzzle: seven pieces, the last one is the big one
  D.pic = [[-1, 2], [0, 2], [1, 2], [-1, 1], [0, 1], [1, 1], [0, 0]].map(([x, y], i) => F.put(K.add('puzzle', { x: x * 1.3 * -1, y: P0.puzzle.y + y * 1.3, z: P0.puzzle.z, s: 1.24, color: [COL.green, COL.orange, COL.purple, COL.yellow, COL.green, COL.orange, COL.purple][i] }), { side: 0, sy: 1.24 }).show(false));
  return F;
}
