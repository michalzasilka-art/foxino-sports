// TINY TEAM · Foxino and Rob (Coder 2; how they move: Coder 5, 23 Dec 2026): the bodies of the Tennis (sports/tennis/tennis2fig.js: Foxino's new body, Rob by Blender C) without their rackets. acting.js makes the steps and
// puts hips, chest, head and hands where this file wants them; this file knows what they do: run, jump, carry, use a power, talk, listen, wait, cheer.
//   const F = await makeFigures({ E, low });   F.a = Foxino, F.b = Rob:
//   f.update(dt, { pos, yaw, vx, vz, ground, vy, carry: 0 | 1, look: place or null, cams: [lenses] })   vx, vz in the world
//   f.act('grab' | 'throw' | 'use' | 'press' | any name of SEQ)   a short move       f.pose = 'hang' | 'pull' | 'sit' | 'hold' | 'push' | 'hug' | '' (as long as it is set)      f.mood = 'win' | 'sad' | ''
//   f.act('five') on both in the same moment, face to face: their right hands meet after FIVE.t seconds, FIVE.y metres above the ground, FIVE.k of the way from Foxino to Rob
//   f.hand(o) the hand that holds the rope, f.tool(o) the right hand (lantern, magnet), f.head(o): places in the world
// Everything else is read from the game (window.TT): what he carries, which power he has, who has the sentence and who has the words, right and wrong doors. So both devices show the same without a message more.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { makeFox, makeRobot } from '/sports/tennis/tennis2fig.js?v=9';
import { makeActor, mirror, pose, wrap as turn } from './acting.js?v=1';
const cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t, frac = (x) => x - Math.floor(x), TAU = Math.PI * 2, PEOPLE = ['a', 'b'];
export const TALL = { a: 1.55, b: 1.6 }, FIVE = { t: 0.42, y: 1.05, k: 0.41, gap: 0.88 };

// ---------- poses. h, c, n = hips, chest, head: [forward, to his left side, turned to his left] in degrees; x, y, z = the hips in legs; hands [out, up, ahead] from the shoulder in arms; feet [out, up, ahead, heel up] from the hip in legs (only in the air)
const P = {
  crouch: { y: -0.3, h: [14, 0, 0], c: [30, 0, 0], n: [4, 0, 0], A: [0.42, -0.66, -0.5], g: 0.5 },
  up: { y: 0.02, h: [-3, 0, 0], c: [-8, 0, 0], n: [-10, 0, 0], L: [0.72, 0.42, 0.3], R: [0.62, 0.62, 0.16], E: [0.4, -0.9, -0.3], g: 0.15, FL: [0.14, -0.5, 0.5, 24], FR: [0.12, -0.9, -0.24, 52] },
  down: { h: [4, 0, 0], c: [12, 0, 0], n: [6, 0, 0], L: [0.86, 0.3, 0.12], R: [0.86, 0.36, 0.06], E: [0.3, -0.8, -0.5], g: 0.1, s: 8, FL: [0.22, -0.78, 0.3, -6], FR: [0.2, -0.88, 0.02, 14] },
  fall: { h: [8, 0, 0], c: [16, 0, 0], n: [-8, 0, 0], A: [0.8, 0.5, 0.1], E: [0.3, -0.8, -0.4], g: 0, s: 14, FL: [0.26, -0.7, 0.3, 10], FR: [0.24, -0.76, -0.2, 40] },
  carry: { y: -0.07, h: [-3, 0, 0], c: [-7, 0, 0], n: [4, 0, 0], A: [0.12, -0.42, 0.7], E: [0.75, -0.6, -0.3], g: 0.12, s: 3 },
  reach: { y: -0.36, h: [20, 0, 0], c: [50, 0, 0], n: [22, 0, 0], A: [0.1, -0.62, 0.72], E: [0.8, -0.2, -0.5], g: 0.05 },
  heavy: { y: -0.13, h: [-5, 0, 0], c: [-13, 0, 0], n: [6, 0, 0], A: [0.1, -0.6, 0.62], E: [0.7, -0.5, -0.5], g: 0.55, s: 7, t: 0.8 },
  strain: { y: -0.4, h: [22, 0, 0], c: [44, 0, 0], n: [-12, 0, 0], A: [0.14, -0.66, 0.66], E: [0.7, 0.1, -0.7], g: 0.4, s: 6 },
  hang: { c: [-6, 0, 0], n: [-14, 0, 0], A: [0.14, 0.96, 0.1], E: [0.7, 0, -0.5], g: 0.9, FL: [0.16, -0.8, 0.22, 30], FR: [0.14, -0.92, -0.06, 40] },
  push: { y: -0.12, h: [12, 0, 0], c: [24, 0, 0], n: [-10, 0, 0], A: [0.1, -0.06, 0.92], E: [0.9, -0.5, 0], g: 0, f: 65 },
  // the powers
  rope: { y: -0.16, h: [-6, 0, -10], c: [-20, 0, 12], n: [8, 0, 0], L: [-0.06, -0.12, 0.86], R: [-0.12, -0.3, 0.5], E: [0.9, -0.2, -0.3], g: 0.85 },
  hot: { y: -0.1, h: [5, 0, 0], c: [12, 0, 0], n: [-4, 0, 0], A: [0.06, 0.04, 0.95], E: [0.85, -0.6, 0], g: 0, f: 62, s: 5 },
  cold: { y: -0.08, h: [3, 0, 12], c: [8, 0, 24], n: [0, 0, -18], L: [0.45, -0.3, -0.35], R: [0.0, 0.1, 0.97], E: [0.6, -0.8, -0.1], g: [0.5, 0], f: [0, 48] },
  honey: { y: -0.1, h: [3, 0, 0], c: [14, 0, 0], n: [4, 0, 0], L: [-0.05, 0.12, 0.8], R: [0.0, -0.36, 0.82], E: [0.9, -0.3, 0], g: 0.3, t: [-1, 1] },
  wind: { y: -0.06, h: [6, 0, 0], c: [16, 0, 0], n: [-6, 0, 0], A: [0.42, 0.26, 0.76], E: [0.9, -0.4, -0.2], g: 0, f: 40, s: 10 },
  lamp: { c: [2, 0, 6], n: [0, 0, 0], L: [0.4, -0.72, -0.12], R: [-0.02, 0.36, 0.84], E: [0.6, -0.8, -0.1], g: [0.3, 0.95] }, lamp0: { R: [0.24, -0.62, 0.42], ER: [0.5, -0.2, -0.9], g: [0.32, 0.95] },
  magnet: { y: -0.12, h: [-3, 0, 0], c: [-9, 0, 0], n: [-6, 0, 0], A: [-0.4, -0.04, 0.72], E: [0.9, -0.5, 0], g: 0.9 }, magnet0: { R: [0.14, -0.62, 0.42], ER: [0.6, -0.2, -0.9], g: [0.32, 0.9] },
  // sitting: on a seat, feet ahead
  sit: { h: [-8, 0, 0], c: [4, 0, 0], n: [0, 0, 0], y: 0, L: [0.12, -0.5, 0.66], R: [0.12, -0.5, 0.66], E: [0.8, -0.3, -0.5], g: 0.7, FL: [0.3, -0.12, 0.8, -24], FR: [0.3, -0.12, 0.8, -24] }, whee: { h: [-14, 0, 0], c: [-10, 0, 0], n: [-6, 0, 0], A: [0.36, 0.88, 0.1], E: [0.5, -0.2, 0.3], g: 0, FL: [0.24, 0.06, 0.92, -10], FR: [0.24, 0.0, 0.92, -10] },
  hugA: { y: 0.02, h: [4, 0, 0], c: [6, 6, 0], n: [-4, 20, 30], A: [0.2, 0.02, 0.86], E: [1, -0.3, 0.2], g: 0.1 }, hugB: { y: -0.1, h: [6, 0, 0], c: [12, 6, 0], n: [6, 18, 30], A: [0.0, -0.2, 0.7], E: [1, -0.1, 0.2], g: 0.1 },
  sad: { y: -0.1, h: [4, 0, 0], c: [24, 0, 0], n: [30, 0, 0], A: [0.12, -0.96, 0.16], g: 0.1, s: -8 },
};
for (const k in P) P[k] = pose(P[k]);
const LEAN = pose({}), CALL = pose({ y: -0.2, c: [10, 0, -16], n: [-8, 0, 0], R: [0.4, 0.86, 0.16], ER: [0.9, -0.2, 0], g: [0.4, 0] });
const WINL = pose({ c: [-8, 8, 0], n: [-8, 6, 0], h: [0, -4, 10], L: [0.26, 0.95, 0.1], R: [0.5, -0.2, 0.5], ER: [0.8, -0.7, 0], g: 1 }), WINR = pose({ c: [-8, -8, 0], n: [-8, -6, 0], h: [0, 4, -10], R: [0.26, 0.95, 0.1], L: [0.5, -0.2, 0.5], EL: [0.8, -0.7, 0], g: 1 });

// ---------- short moves: [when, pose]; the springs of acting.js make the way between two of them. idle = only while he waits; mate = he turns to his friend (2: all the way); hops: [from, how long, how high]; add = more, written by hand: (A, time, f, 0 Foxino | 1 Rob)
const seq = (T, k, o = {}) => ({ T, k: k.map(([t, p]) => [t, typeof p === 'string' ? P[p] : pose(p)]), ...o });
const SEQ = {
  grab: seq(0.34, [[0, { y: -0.12, c: [22, 0, 0], A: [0.12, -0.25, 0.85], E: [0.8, -0.3, -0.3], g: 0 }], [0.13, { c: [12, 0, 0], A: [0.1, -0.3, 0.6], g: 1 }]]),
  throw: seq(0.55, [[0, { c: [-14, 0, -12], h: [-4, 0, 0], R: [0.3, 0.8, -0.3], L: [0.3, 0.1, 0.7], g: 0.6 }], [0.12, { c: [20, 0, 16], h: [6, 0, 0], R: [0, 0.3, 0.94], L: [0.5, -0.5, -0.3], g: 0 }], [0.34, { c: [10, 0, 8], R: [0, -0.3, 0.8], g: 0 }]]),
  cast: seq(0.32, [[0, { y: -0.1, c: [22, 0, -26], h: [6, 0, -10], L: [-0.1, 0.24, 0.96], R: [0.5, -0.4, -0.4], g: [0, 0.6] }], [0.14, 'rope']]),
  use: seq(0.5, [[0, { c: [10, 0, 14], R: [0, 0.1, 0.97], L: [0.36, -0.7, -0.2], g: [0.3, 0], i: [0, 1] }], [0.24, { c: [4, 0, 4], R: [0.1, -0.2, 0.7], g: 0.3 }]]),
  press: seq(0.42, [[0, { y: -0.12, h: [8, 0, 0], c: [24, 0, 10], R: [-0.05, -0.1, 0.95], L: [0.4, -0.6, -0.4], g: 0, f: [0, 60] }], [0.2, { c: [6, 0, 0], R: [0.1, -0.4, 0.6] }]]),
  spring: seq(0.62, [[0, { y: -0.38, h: [16, 0, 0], c: [46, 0, 0], n: [10, 0, 0], A: [0.02, -0.66, 0.68], E: [0.9, -0.1, -0.3], g: 0.6 }], [0.2, { y: -0.3, h: [14, 0, 0], c: [36, 0, 0], A: [0.2, -0.6, 0.7], g: 0 }], [0.36, { y: 0, c: [-6, 0, 0], L: [0.6, -0.2, 0.55], R: [0.6, -0.2, 0.55], t: 1, g: 0 }]]),
  found: seq(0.9, [[0, { y: -0.2, c: [16, 0, 0], A: [0.4, -0.6, 0.4], g: 1 }], [0.14, { y: 0.04, c: [-10, 0, 0], n: [-14, 0, 0], R: [0.12, 0.96, 0.12], L: [0.4, -0.3, 0.4], g: 1 }], [0.6, { R: [0.2, 0.6, 0.4], g: 1 }]], { face: 'laugh', tool: 1 }),
  pull: seq(0.75, [[0, { y: 0.02, c: [-8, 0, 0], n: [-16, 0, 0], R: [0.0, 0.92, 0.36], ER: [0.8, -0.3, 0.2], L: [0.36, -0.7, 0.1], g: [0.3, 0.2] }], [0.2, { y: -0.2, h: [10, 0, 0], c: [20, 0, 8], n: [-10, 0, 0], R: [0.0, 0.1, 0.62], ER: [0.8, -0.3, 0.2], g: [0.3, 1] }], [0.48, { y: -0.04, R: [0.1, 0.3, 0.5], g: 0.4 }]]),
  freeze: seq(0.9, [[0, { y: -0.12, c: [4, 0, -26], h: [0, 0, -10], R: [0.6, -0.1, -0.2], L: [0.4, -0.5, 0.1], g: 0.4 }], [0.14, { y: -0.08, h: [4, 0, 10], c: [12, 0, 26], n: [0, 0, -18], R: [-0.1, 0.06, 0.97], L: [0.5, -0.4, -0.3], g: [0.4, 0], f: [0, 48] }], [0.62, { c: [6, 0, 6], R: [0.2, -0.3, 0.6] }]]),
  draw: seq(1.05, [[0, { y: -0.12, h: [6, 0, 0], c: [14, 0, 0], L: [-0.2, 0.2, 0.92], R: [-0.18, 0.12, 0.94], E: [0.9, -0.5, 0], g: 0.9 }], [0.22, { y: -0.18, h: [-8, 0, 0], c: [-18, 0, 0], n: [6, 0, 0], L: [-0.14, 0, 0.6], R: [-0.12, -0.06, 0.62], E: [0.9, -0.5, 0], g: 0.9 }], [0.8, { R: [0.2, -0.7, 0.3], g: [0.3, 0.9] }]], { tool: 1, add(A, t) { const k = sm(t / 0.1) * sm((0.9 - t) / 0.2); A.add('l1', 0.04 * k * Math.sin(t * 31)); A.add('r1', 0.04 * k * Math.sin(t * 31)); } }),
  // together
  right: seq(1.9, [[0, { y: -0.26, c: [20, 0, 0], A: [0.4, -0.6, -0.3], g: 1 }], [0.13, { y: 0.03, c: [-9, 0, 0], n: [-12, 0, 0], A: [0.42, 0.88, 0.14], E: [0.7, 0, -0.4], g: 1 }], [0.5, { y: -0.16, c: [6, 0, 0], A: [0.45, 0.1, 0.5], E: [0.7, -0.7, 0], g: 1 }], [0.66, { y: 0.03, c: [-9, 0, 8], n: [-10, 0, 0], R: [0.3, 0.93, 0.14], L: [0.5, -0.1, 0.4], g: 1 }], [1.05, { y: -0.12, A: [0.45, 0.1, 0.5], E: [0.7, -0.7, 0], g: 1 }], [1.2, { y: 0.02, c: [-6, 0, -8], L: [0.3, 0.93, 0.14], R: [0.5, -0.1, 0.4], g: 1 }]], { face: 'laugh', mate: 1, hops: [[0.13, 0.42, 0.2], [0.66, 0.36, 0.15], [1.2, 0.34, 0.12]] }),
  five: seq(1.0, [[0, { y: -0.13, c: [4, 0, -22], n: [-6, 0, 14], R: [0.5, 0.45, -0.45], L: [0.5, -0.45, 0.3], g: 0.1 }], [0.24, { y: 0.02, c: [8, 0, 16], n: [-10, 0, -8], R: [0, 0.7, 0.66], ER: [0.9, -0.5, 0], L: [0.45, -0.6, -0.2], g: 0, f: [0, 30] }], [0.5, { y: -0.08, c: [0, 0, -6], n: [-4, 0, 0], R: [0.45, 0.35, 0.3], L: [0.45, -0.5, 0.2], g: 0.2 }], [0.74, {}]], { face: 'laugh', mate: 2 }),
  bump: seq(2.0, [[0, { y: -0.1, h: [-6, 0, 0], c: [-24, 0, 0], n: [-14, 0, 0], A: [0.7, 0.44, 0.4], E: [0.4, -0.8, 0], g: 0, s: 14 }], [0.34, { y: -0.14, c: [8, 0, 0], n: [10, 0, 0], A: [0.4, -0.86, 0.1], g: 0.1 }], [1.45, { y: -0.04, c: [2, 0, 0], n: [-2, 0, 0], L: [0.4, -0.7, 0.2], R: [-0.06, 0.62, 0.5], ER: [0.8, -0.2, 0.2], g: 0.3 }]], { face: 'surprise', add(A, t) { const k = sm((t - 0.3) / 0.2) * sm((1.5 - t) / 0.35), a = t * 9; A.add('cr', 9 * k * Math.sin(a)); A.add('cp', 7 * k * Math.cos(a)); A.add('nr', 17 * k * Math.sin(a - 0.7)); A.add('np', 13 * k * Math.cos(a - 0.7)); A.add('hx', 0.07 * k * Math.sin(a + 0.6)); } }),
  palm: seq(2.0, [[0, { y: -0.06, c: [-10, 0, 0], n: [-10, 0, 0], A: [0.55, 0.3, 0.55], g: 0, s: 12 }], [0.36, { y: -0.08, c: [14, 0, 0], n: [24, 0, 0], R: [-0.32, 0.5, 0.56], ER: [0.7, -0.7, 0.2], L: [0.3, -0.7, 0.3], g: [0.3, 0.05], s: [0, 6] }], [1.3, { y: -0.04, c: [-4, 0, 0], n: [-4, 10, 0], A: [0.62, -0.32, 0.4], E: [0.2, -0.9, -0.3], t: 1.3, g: 0, s: 20 }]], { face: 'sad', mate: 1, add(A, t) { const k = sm((t - 0.5) / 0.15) * sm((1.3 - t) / 0.15); A.add('nw', 13 * k * Math.sin(t * 15)); } }),
  wet: seq(0.95, [[0, { y: -0.2, h: [6, 0, 0], c: [20, 0, 0], n: [12, 0, 0], A: [0.5, -0.7, 0.2], g: 0 }], [0.62, { y: 0, c: [-4, 0, 0], n: [-6, 0, 0], A: [0.4, -0.8, 0.2] }]], { face: 'surprise', add(A, t) { const k = sm(t / 0.1) * sm((0.72 - t) / 0.25), a = t * 40; A.add('cw', 17 * k * Math.sin(a)); A.add('hw', -8 * k * Math.sin(a)); A.add('nw', 24 * k * Math.sin(a - 1)); A.add('nr', 9 * k * Math.sin(a - 0.4)); } }),
  shrug: seq(0.9, [[0, { c: [-4, 0, 0], n: [0, 12, 0], A: [0.6, -0.36, 0.4], E: [0.2, -0.9, -0.3], t: 1.3, g: 0, s: 20 }], [0.55, {}]]),
  // waiting: small things to do
  look: seq(2.4, [[0, { h: [0, 3, 8], x: 0.06, c: [0, 0, 22], n: [-4, 0, 46], g: 0.3 }], [1.0, { h: [0, -3, -8], x: -0.06, c: [0, 0, -20], n: [-6, 0, -46] }], [2.0, {}]], { idle: 1 }),
  stretch: seq(2.3, [[0, { y: -0.08, c: [10, 0, 0], A: [0.2, -0.4, 0.5], g: 1 }], [0.3, { y: 0.04, h: [-6, 0, 0], c: [-16, 0, 0], n: [-20, 0, 0], A: [0.3, 0.95, -0.08], E: [0.9, 0, 0], g: 0.9, s: 14 }], [1.0, { y: 0.04, c: [-12, 13, 0], n: [-14, 8, 0], A: [0.3, 0.95, -0.08], g: 0.9, s: 14 }], [1.55, { y: -0.08, c: [12, 0, 0], n: [6, 0, 0], A: [0.45, -0.8, 0.1] }]], { idle: 1 }),
  scratch: seq(2.1, [[0, { x: 0.08, h: [0, 4, 0], c: [2, -4, 0], n: [8, 12, -8], R: [0.12, 0.92, 0.1], ER: [1, 0.2, 0.2], L: [0.36, -0.55, 0.1], EL: [0.9, 0, -0.7], g: [0.6, 0.45] }], [1.6, {}]], { idle: 1, add(A, t) { const k = sm((t - 0.3) / 0.1) * sm((1.5 - t) / 0.1); A.add('r2', 0.12 * k * Math.sin(t * 26)); A.add('nr', 3 * k * Math.sin(t * 26)); } }),
  hips: seq(2.8, [[0, { x: -0.1, y: -0.03, h: [0, -6, 0], c: [-3, 5, 0], n: [-2, 0, 0], A: [0.36, -0.66, 0.06], E: [1, 0.1, -0.5], g: 0.7, s: 4 }], [1.4, { x: 0.1, y: -0.03, h: [0, 6, 0], c: [-3, -5, 0], n: [-2, 0, 14], A: [0.36, -0.66, 0.06], E: [1, 0.1, -0.5], g: 0.7, s: 4 }], [2.5, {}]], { idle: 1 }),
  dance: seq(2.6, [[0, {}]], { idle: 1, face: 'laugh', add(A, t) { const k = sm(t / 0.3) * sm((2.6 - t) / 0.4), a = t * 7.2; A.add('hx', 0.13 * k * Math.sin(a)); A.add('hy', -0.07 * k * (0.5 + 0.5 * Math.cos(2 * a))); A.add('hr', 7 * k * Math.sin(a)); A.add('cr', -8 * k * Math.sin(a)); A.add('nr', 9 * k * Math.sin(a)); for (const [n, q] of [['l', 1], ['r', -1]]) { A.add(n + '0', 0.12 * k); A.add(n + '1', k * (0.5 + 0.2 * q * Math.sin(a))); A.add(n + '2', k * (0.45 + 0.24 * q * Math.sin(a))); } A.add('gL', 0.6 * k); A.add('gR', 0.6 * k); } }),
  hop: seq(1.2, [[0, { y: -0.12, A: [0.4, -0.7, 0.1], g: 0.8 }], [0.12, { A: [0.5, -0.5, 0.2] }], [0.5, { y: -0.1 }], [0.62, { A: [0.5, -0.5, 0.2] }]], { idle: 1, hops: [[0.12, 0.26, 0.08], [0.62, 0.26, 0.08]] }),
  come: seq(2.0, [[0, { x: 0.05, c: [-4, 0, 8], n: [-6, 0, 0], R: [0.46, 0.86, 0.16], ER: [0.9, -0.2, 0], L: [0.34, -0.8, 0.1], g: 0 }], [1.7, {}]], { idle: 1, mate: 1, face: 'laugh', add(A, t) { const k = sm((t - 0.2) / 0.15) * sm((1.7 - t) / 0.2); A.add('r0', 0.3 * k * Math.sin(t * 13)); A.add('cr', 4 * k * Math.sin(t * 13 + 0.6)); } }),
};
const FUN = { a: ['look', 'stretch', 'hop', 'scratch', 'hips', 'dance'], b: ['look', 'dance', 'scratch', 'hips', 'stretch', 'hop'] }, HOLD = { hot: 'hot', cold: 'cold', glue: 'honey', wind: 'wind', torch: 'lamp', lantern: 'lamp', magnet: 'magnet' };
// talking: one beat after the other. say = he has the sentence, hear = he listens and thinks
const SAY = [{ c: [6, 0, 0], n: [0, 0, 0], A: [0.3, -0.42, 0.66], E: [0.6, -0.8, -0.2], t: 1, g: 0.05 }, { c: [9, 0, 8], n: [2, 4, 0], R: [0.0, 0.02, 0.9], L: [0.4, -0.72, 0.2], g: [0.4, 0.8], i: [0, 1] }, { c: [2, 0, -6], n: [-2, -6, 0], L: [0.5, -0.05, 0.62], R: [0.3, -0.5, 0.5], E: [0.7, -0.8, 0], t: [1.2, 0.8], g: 0 }, { c: [10, 0, 0], n: [4, 0, 0], L: [-0.28, 0.42, 0.62], R: [-0.28, 0.42, 0.62], E: [1, -0.3, 0.1], g: 0.1 }, { c: [4, 0, -8], n: [0, 5, 0], R: [0.2, 0.3, 0.7], L: [0.26, -0.5, 0.5], ER: [0.8, -0.7, 0], g: [0.4, 0.8], i: [0, 1] }].map(pose);
const HEAR = [{ x: 0.07, h: [0, 4, 0], c: [7, -3, 0], n: [2, 14, 0], R: [-0.36, 0.3, 0.52], ER: [0.6, -0.9, 0.1], L: [-0.3, -0.42, 0.42], EL: [0.8, -0.5, 0], g: [0.6, 0.55], i: [0, 0.6] }, { c: [10, 0, -10], n: [4, -10, -8], L: [0.16, 0.62, 0.2], EL: [1, -0.4, 0.2], R: [0.36, -0.72, 0.2], g: [0.05, 0.4] }, { x: -0.07, h: [0, -4, 0], c: [4, 3, 0], n: [6, -8, 0], A: [0.36, -0.66, 0.06], E: [1, 0.1, -0.5], g: 0.7 }, { c: [8, 0, 0], n: [4, 8, 0], A: [-0.1, -0.4, 0.52], E: [0.9, -0.6, 0], g: 0.6 }].map(pose);

// ---------- what happens in the game, once for both of them
let HOOK = -1, BOTH = {}, TOLD = false; const role = { a: '', b: '' }, PW = { a: '', b: '' }, last = { a: '', b: '', t: -9 };
const kind = (h) => (/^\W*Say to|READ (IT|THE)|Read (it|this)/.test(h) ? 'say' : /Listen to|LISTEN|ASK /.test(h) ? 'hear' : '');
function hook(T) {
  const { G, S } = T; HOOK = S.n; role.a = role.b = last.a = last.b = ''; last.t = -9; hook.card = { a: {}, b: {} }; for (const w of PEOPLE) BOTH[w].fresh();
  const was = (w) => role[w] || (S.T - last.t < 3 ? last[w] : ''), cheer = () => { const a = T.P.a.pos, b = T.P.b.pos, near = Math.hypot(a.x - b.x, a.z - b.z) < 1.5 && Math.abs(a.y - b.y) < 0.3 && BOTH.a.still > 0.05 && BOTH.b.still > 0.05; for (const w of PEOPLE) BOTH[w].act(near ? 'five' : 'right', near || w === 'a' ? 0 : 0.05); }, no = () => { for (const w of PEOPLE) BOTH[w].act(was(w) === 'say' ? 'palm' : 'bump'); };
  G.on('_pt', (d) => { if (d.n >= 40) cheer(); }); G.on('_ls', (d) => { if (d.s >= 3) no(); }); G.on('_gr', ({ w, id }) => { const it = G.items.find((x) => x.id === id); if (it && T.P[w].carry === it) BOTH[w].took(it); });
}
// (the cards say who talks and who listens)
function listen(T) {
  const { G, S } = T, t0 = G.tell, c0 = G.card, note = (w, slot, h, tag) => { for (const x of PEOPLE) if (String(w).includes(x)) { const c = hook.card[x]; c[slot] = h ? kind(String(h)) || kind(String(tag || '')) : ''; const r = c.gate || c.tell || ''; if (r !== role[x]) { if (role[x]) { last[x] = role[x]; last.t = S.T; } role[x] = r; } } };
  const p0 = T.HUD.powers; T.HUD.powers = (p) => { for (const w of PEOPLE) PW[w] = (p && p[w] && p[w].id) || ''; return p0.call(T.HUD, p); };   // (level 8 changes them from room to room)
  hook.card = { a: {}, b: {} }; G.tell = (w, h, o = {}) => { note(w, 'tell', h, o.tag); return t0(w, h, o); }; G.card = (w, slot, h, tag, ...r) => { note(w, slot, h, tag); return c0(w, slot, h, tag, ...r); };
}

export async function makeFigures({ E, low = false, half = () => 0 }) {
  const GL = new GLTFLoader(); GL.setMeshoptDecoder(MeshoptDecoder);
  const [fox, rob] = await Promise.all([makeFox({ E, low, kit: 'violet', size: TALL.a, far: true }), makeRobot({ E, low, gltf: GL, size: TALL.b })]);
  BOTH = { a: figure(fox, E, 'a'), b: figure(rob, E, 'b') }; HOOK = -1; if (window.TT && !TOLD) { TOLD = true; listen(window.TT); } return { a: BOTH.a, b: BOTH.b };
}

const V = () => new THREE.Vector3(), v1 = V(), v2 = V(), v3 = V(), hl = [V(), V()];
function figure(F, E, who) {
  F.racket.removeFromParent(); F.racket.visible = false; F.grip = () => {}; F.root.rotation.order = 'YXZ'; const o = who === 'a' ? 'b' : 'a', R = F.root, L = F.life, fox = who === 'a', A = makeActor(F, who), me = fox ? 0 : 1, size0 = R.scale.x, game = () => { const T = window.TT; return T && T.S && T.P && T.P[who] ? T : null; }, power = (S) => (S.level ? PW[who] || (S.level.powers && S.level.powers[who] ? S.level.powers[who].id : '') : '');
  const f = { who, root: R, F, A, pose: '', mood: '', y: null, air: 0, still: 0, fun: 3, q: null, it: null, rel: null, sink: 0, pop: 0, lost: false, bob: 0, talk: 0, got: null,
    // out of the picture: he goes down first; back: he hops in and shakes off the water
    visible(v) { const T = game(); if (!v && T && T.P[who].out > 0.3 && T.S.phase === 'play' && R.visible) { f.sink = 1e-3; return; } if (v && f.lost) { f.lost = false; f.pop = 1e-3; f.act('wet'); } f.sink = 0; R.visible = v; },
    ghost(on) { if (on === !!f.gh) return; f.gh = on; R.traverse((m) => { if (m.isMesh) for (const a of [].concat(m.material)) a.colorWrite = a.depthWrite = !on; }); },
    act(n, late = 0) { const T = game(), p = T && T.P[who], pw = T ? power(T.S) : ''; if (n === 'grab' && p && p.carry) return; if (n === 'throw') { if (f.it) return; n = pw === 'rope' ? 'cast' : pw === 'magnet' && T.G.data.magT === 0 ? 'draw' : HOLD[pw] === 'lamp' || pw === 'magnet' ? 'found' : pw === 'cold' ? 'freeze' : n; } if (n === 'use' && pw === 'spring' && T.G.data.spT === 0) n = 'spring'; if (SEQ[n]) f.q = { n, s: SEQ[n], t: -late }; } };
  // Rob's face goes by the name of the move that is playing: here every face gets a name of its own
  if (F.clips) for (const n of ['happy', 'focus', 'sad', 'surprise', 'laugh']) F.clips['tn_f_' + n] = { len: 1, loop: true, i: { face: n }, tr: [], row: [] };
  const cam0 = V(), aim = new THREE.PerspectiveCamera(), light = { position: V(), fov: 50 };
  f.fresh = () => { f.q = f.it = f.rel = f.got = null; f.sink = f.pop = f.still = f.talk = 0; f.lost = false; f.fun = 3; R.scale.setScalar(size0); };
  // right before a picture is drawn through this lens: the light body while he is smaller than a third of its height (they are seen from behind and small nearly all the time)
  // (a heavy picture: above 82,000 triangles he keeps his light body until the picture is below 60,000 again. His fine one costs 17,000, in split screen twice)
  f.choose = (cam) => { if (!F.fox || !F.fox.choose) return; f.save = E.tris > 82000 ? true : E.tris < 60000 ? false : f.save; light.position.copy(cam.position); light.fov = 2 * Math.atan(Math.tan(cam.fov * Math.PI / 360) * (f.save ? 9 : 2.1)) * 180 / Math.PI; F.fox.choose(light); };

  const s = { vx: 0, vz: 0, turn: 0, ground: true, go: false, yaw: 0, x: 0, y: 0, z: 0, legs: '', sync: null, ride: null, floor(x, y, z) { const T = game(), g = T && T.S.phase !== 'menu' ? T.W.floor(x, y + 0.3, z, 0) : null; return g ? g.y : y; } }, ride = { x: 0, y: 0, z: 0, a: 0, x0: 0, z0: 0 }, plat = { s: null, x: 0, y: 0, z: 0, a: 0 }, off = V(), offT = V(), vel = V(), acc = V(), from = V(), lookAt = V(), was0 = V();
  let arg = null, yaw = null, cutted = true, hopH = 0, leap = -1, h0 = 0, vyL = 0, wPow = 0, wSit = 0, wCar = 0, wHeavy = 0, wHug = 0, px = 0, pz = 0, offV = 0;
  const hopNow = (h) => { hopH = Math.max(hopH, h); };
  f.took = (it) => { from.copy(it.mesh.position); f.got = 0; };
  // how far a thing reaches from its middle towards a place (its real size, measured once)
  function edge(it, x, z) { if (!it.bb) { const m = it.mesh, a = m.rotation.y; v3.copy(m.position); m.position.set(0, 0, 0); m.rotation.y = 0; m.updateMatrixWorld(true); it.bb = new THREE.Box3().setFromObject(m); m.position.copy(v3); m.rotation.y = a; m.updateMatrixWorld(true); if (it.bb.isEmpty()) it.bb.set(v3.set(-it.r, 0, -it.r), new THREE.Vector3(it.r, it.h, it.r)); } const c = Math.cos(it.mesh.rotation.y), n = Math.sin(it.mesh.rotation.y), lx = x * c - z * n, lz = x * n + z * c, B = it.bb; return cl(Math.min(lx > 0.01 ? B.max.x / lx : lx < -0.01 ? B.min.x / lx : 9, lz > 0.01 ? B.max.z / lz : lz < -0.01 ? B.min.z / lz : 9), 0.1, it.r * 1.5); }
  // both hands on the sides of a thing (its middle x, z and its foot y are at c)
  function grip(it, c, w) { v2.set(c.x - s.x, 0, c.z - s.z); const d = v2.length() || 1; v2.divideScalar(d); const r = it.r, wide = Math.min(r + 0.01, fox ? 0.3 : 0.42), dep = r > wide ? Math.sqrt(Math.max(0, r * r - wide * wide)) : r * 0.25, y = c.y + Math.min(it.h * 0.35, 0.2), e = d - dep - 0.05; for (const j of [0, 1]) { const x = (j ? -1 : 1) * (wide + 0.03); hl[j].set(s.x + v2.x * e + v2.z * x, y, s.z + v2.z * e - v2.x * x); A.hand(j, hl[j], w, 0.35, 0); } }

  // room for two: their ways cross = each goes a little to his own side before they meet; they stand too close = a step apart. (The side is where his body is already, so nobody changes his mind in the middle)
  function aside(p, q, g, S0) {
    v1.subVectors(p.pos, q.pos); const dy = Math.abs(v1.y); v1.y = 0; if (dy > 1.2) return; const d = v1.length(), five = f.q && f.q.n === 'five', gap = five ? FIVE.gap : 0.72, ux = S0.vx - q.vel.x, uz = S0.vz - q.vel.z, u = Math.hypot(ux, uz), run = five ? 0 : sm((u - 1) / 1.2), bx = g ? R.position.x - g.root.position.x : v1.x, bz = g ? R.position.z - g.root.position.z : v1.z;
    if (run > 0) { const nx = -uz / u, nz = ux / u, t = -(v1.x * ux + v1.z * uz) / (u * u), near = sm((0.5 - t) / 0.14) * sm((t + 0.3) / 0.12); if (near > 0) { const b = bx * nx + bz * nz, sd = Math.abs(b) < 0.02 ? 1 : Math.sign(b), x = gap - sd * (v1.x * nx + v1.z * nz); if (x > 0) { offT.x += nx * sd * x * 0.5 * near * run; offT.z += nz * sd * x * 0.5 * near * run; } } }
    if (run < 1 && (d < gap || (five && d < 1.85))) { v2.set(v1.x + bx * 0.7, 0, v1.z + bz * 0.7); const l = v2.length(); if (l < 0.02) v2.set(who === 'a' ? 1 : -1, 0, 0); else v2.divideScalar(l); offT.addScaledVector(v2, Math.max(five ? -1 : 0, gap - v1.dot(v2)) * 0.5 * (1 - run)); }
  }

  F.live = (dt) => {
    L.undo(); if (!arg) { A.begin(); A.step(dt, s); R.updateMatrixWorld(true); return; }
    const S0 = arg, T = window.TT, S = T.S, G = T.G, p = T.P[who], q = T.P[o], g = T.FIG && T.FIG[o], menu = S.phase === 'menu', play = S.phase === 'play', D = G.data || {}, sp = Math.hypot(S0.vx, S0.vz), pow = menu ? '' : power(S), clock = S.T || 0;
    A.begin(); const moving = sp > 0.35, up = f.up, flying = f.flying, top = moving || flying || f.pose === 'sit', want = top ? A.wantTop : A.want; f.still = moving || up ? 0 : f.still + dt;
    // ----- running: lean, swing of the arms, up and down with every step
    const c = Math.cos(yaw), n = Math.sin(yaw), ax = acc.x * c - acc.z * n, az = acc.x * n + acc.z * c, run = A.run || 0, gw = A.gw, ph = A.ph * TAU, c0 = Math.cos(ph), arms = 1 - Math.max(wCar, wHeavy, wPow, wSit), fw = cl(s.vz / 2, -1, 1);
    if (!flying) {
      const lean = cl(az * 0.62, -17, 15), side = cl(-ax * 0.5 + s.turn * sp * 1.5, -15, 15), w = Math.cos(2 * ph - TAU * (A.duty || 0.4)), h = Math.cos(ph - TAU * 0.2); A.add('cp', gw * (4 + (fox ? 16 : 11) * run) * fw); A.add('hp', gw * (fox ? 8 : 5) * run * fw); A.to('cp', lean); A.to('hp', lean * 0.45); A.to('hz', -lean * 0.004); A.to('cr', side); A.to('hr', side * 0.5); A.to('np', -lean * 0.5 - gw * 5 * run * fw); if (lean < -5) A.to('hy', lean * 0.011); A.wide = lean < -5 ? 0.3 : 0;
      A.add('hy', gw * (fox ? 1 : 0.85) * mix(0.018 * w, -0.045 * w - 0.05, run)); A.add('hw', -gw * mix(6, 9, run) * c0 * fw); A.add('cw', gw * mix(6, 13, run) * c0 * fw * (0.35 + 0.65 * arms)); A.add('hr', gw * (fox ? 3 : 6) * h); A.add('cr', -gw * (fox ? 2 : 1) * h); A.add('hx', gw * (fox ? 0.02 : 0.045) * h); A.add('nw', -gw * 3 * c0 * fw); A.add('np', gw * run * 2.5 * w);
      if (gw > 0.01 && arms > 0.01) { const k = gw * arms, q2 = mix(0.3, fox ? 0.52 : 0.42, run); for (const [nm, sg] of SIDES) { const w2 = sg * c0 * fw; A.to(nm + '0', k * run * 0.05); A.to(nm + '1', k * run * (fox ? 0.58 : 0.44)); A.to(nm + '2', k * run * 0.3); A.add(nm + '2', k * q2 * w2); A.add(nm + '1', k * (mix(0.03, 0.14, run) * w2 + 0.05 * run * Math.abs(w2))); A.add(nm + '0', -k * run * 0.12 * w2); } A.to('gL', k * run * 0.4); A.to('gR', k * run * 0.4); }
    }
    // ----- in the air
    if (flying) { const kUp = cl((S0.vy + 1.5) / 3), long = sm((f.air - 0.8) / 0.35) * cl(-S0.vy / 5); A.want(P.down, 1); A.want(P.up, kUp); if (long > 0) { A.want(P.fall, long); const a = f.air * 15; A.add('l1', long * 0.45 * Math.sin(a)); A.add('l2', long * 0.45 * Math.cos(a)); A.add('r1', long * 0.45 * Math.sin(a + 2.4)); A.add('r2', long * 0.45 * Math.cos(a + 2.4)); A.add('p2', long * 0.3 * Math.sin(a * 1.1)); A.add('q2', -long * 0.3 * Math.sin(a * 1.1)); } }
    if (leap >= 0) { leap += dt; const k = sm(leap / 0.03) * (1 - sm((leap - 0.05) / 0.07)); A.want(P.crouch, k); A.add('hy', -0.2 * k); if (leap > 0.3) leap = -1; }
    // ----- a thing in his hands
    const it = menu ? null : p.carry; if (it !== f.it) { if (f.it && !p.out && f.it.mesh.visible && f.it.weight === 1 && f.vis) f.rel = { it: f.it, t: 0, d: V().subVectors(f.vis, f.it.pos) }; if (it) { if (f.got == null) { from.copy(it.mesh.position); f.got = 0; } f.vis = (f.vis || V()).copy(from); f.rel = null; } f.it = it; } if (!it) f.got = null;
    const one = it && it.weight === 1, two = it && it.weight > 1; wCar += cl((one ? 1 : 0) - wCar, -dt / 0.18, dt / 0.14); wHeavy += cl((two ? 1 : 0) - wHeavy, -dt / 0.2, dt / 0.16);
    if (wCar > 0) { want(P.carry, sm(wCar)); if (one) { f.got += dt; const u = sm(f.got / 0.3), low = cl((0.62 - (from.y - f.y)) / 0.55) * (1 - sm((f.got - 0.08) / 0.24)); if (low > 0) want(P.reach, low); const d = (fox ? 0.2 : 0.25) + it.r * 0.94; v1.set(s.x + Math.sin(yaw) * d, f.y + (fox ? 0.52 : 0.6) + f.bob - Math.max(0, it.h - 0.5) * 0.3 - cl(it.r - 0.2, 0, 0.3) * 0.7, s.z + Math.cos(yaw) * d); f.vis.lerpVectors(from, v1, u); f.vis.y += 0.12 * Math.sin(Math.PI * u); it.mesh.position.copy(f.vis); grip(it, f.vis, 1); } }
    if (f.rel) { const r = f.rel; r.t += dt; const u = sm(r.t / 0.22); if (r.t > 0.3 || r.d.length() > 1.6 || r.it.held || r.it.fly || !r.it.mesh.visible) f.rel = null; else { want(P.reach, 0.8 * (1 - sm((r.t - 0.12) / 0.18))); v1.copy(r.it.pos).addScaledVector(r.d, 1 - u); r.it.mesh.position.copy(v1); if (r.t < 0.17) grip(r.it, v1, 1); } }
    s.sync = null; if (wHeavy > 0) {
      if (two) { v2.set(it.pos.x - s.x, 0, it.pos.z - s.z); const d = v2.length() || 1; v2.divideScalar(d); const ux = v2.x, uz = v2.z;
        if (it.up) { want(P.heavy, sm(wHeavy)); if (!fox && g && g.A && moving) s.sync = frac(g.A.ph + 0.5); const y = it.pos.y + 0.03; for (const j of [0, 1]) { const e = (j ? -1 : 1) * 0.13, h = fox ? 0.21 + (it.h > 1 ? 0.12 : 0) : 0.3; hl[j].set(s.x + ux * h + uz * e, y, s.z + uz * h - ux * e); A.hand(j, hl[j], 1, 0.9, 0); } if (moving) { A.add('cr', 5 * Math.sin(ph)); A.add('hx', 0.05 * Math.sin(ph)); } if (!fox) it.mesh.position.y = it.pos.y + 0.5 * (f.bob + ((g && g.bob) || 0)); }
        else { const t = f.still, k = 0.5 + 0.5 * Math.sin(t * 3.1), wave = t > 1.4 && frac(t / 3.2) > 0.55; A.want(P.strain, sm(wHeavy)); if (!wave) { A.add('hy', 0.09 * k * k); A.add('cp', -13 * k * k + 1.6 * k * Math.sin(t * 47)); A.add('cr', 1.8 * k * Math.sin(t * 39)); } else { A.want(CALL, 1); A.add('r0', 0.28 * Math.sin(t * 13)); } const e = Math.max(0.16, d - edge(it, -ux, -uz) + 0.02), y = Math.max(it.pos.y + Math.min(0.24, it.h * 0.5), f.y + 0.2); for (const j of wave ? [0] : [0, 1]) { const x = (j ? -1 : 1) * Math.min(0.2, it.r * 0.7); hl[j].set(s.x + ux * e + uz * x, y, s.z + uz * e - ux * x); A.hand(j, hl[j], 1, 0, 0); } } }
      else want(P.heavy, sm(wHeavy) * 0.6); }
    // ----- his power
    const ps = f.pose, using = ps && ps !== 'sit' && ps !== 'hug' && !it, TOOL = !it && (HOLD[pow] === 'lamp' || pow === 'magnet') ? HOLD[pow] : ''; wPow += cl((using || TOOL ? 1 : 0) - wPow, -dt / 0.18, dt / 0.12); if (TOOL) want(P[TOOL + '0'], 1); f.tl = !!TOOL; const lefty = f.tl || !!(f.q && f.q.n === 'five' && g && g.tl), way = lefty ? mirror : same;
    if (using) { f.pt = (f.pt || 0) + dt; const t = f.pt, a = t * TAU, name = ps === 'pull' ? 'rope' : ps === 'hold' ? HOLD[pow] || 'push' : P[ps] ? ps : 'push'; want(P[name], sm(t / 0.08));
      if (name === 'rope') { const k = Math.sin(Math.PI * frac(t * 2.6)) * (Math.floor(t * 2.6) % 2 ? -1 : 1); A.add('l2', 0.2 * k); A.add('r2', -0.2 * k); A.add('cw', -10 * k); A.add('cp', -4 * Math.abs(k)); }
      else if (name === 'hot') { A.add('l1', 0.05 * Math.sin(a * 1.6)); A.add('r1', -0.05 * Math.sin(a * 1.6)); A.add('l2', 0.02 * Math.sin(t * 50)); A.add('r2', 0.02 * Math.sin(t * 50 + 1)); A.add('hy', -0.03 * Math.sin(a * 0.8)); }
      else if (name === 'cold') { const k = Math.sin(a * 0.7); A.add('r0', -0.34 * k); A.add('cw', 12 * k); A.add('hw', 5 * k); A.add('r1', 0.08 * Math.sin(a * 1.4)); }
      else if (name === 'honey') { const k = Math.sin(a * 0.9), m = Math.cos(a * 0.9); A.add('l1', 0.12 * k); A.add('r1', -0.1 * k); A.add('l0', -0.12 * m); A.add('r0', -0.12 * m); }
      else if (name === 'wind') { const k = Math.sin(a * 1.1); A.add('l0', -0.26 * k); A.add('r0', -0.26 * k); A.add('l2', 0.1 * k); A.add('r2', 0.1 * k); A.add('cp', 6 * k); A.add('hz', 0.05 * k); }
      else if (name === 'magnet') { A.add('l1', 0.04 * Math.sin(t * 31)); A.add('r1', 0.04 * Math.sin(t * 31)); A.add('cr', 2 * Math.sin(t * 5)); }
      else if (name === 'lamp') { A.add('r0', -0.12 * Math.sin(a * 0.35)); A.add('cw', 5 * Math.sin(a * 0.35)); }
    } else f.pt = 0;
    // ----- sitting: on the plane, on the train, down a slide
    wSit += cl((ps === 'sit' ? 1 : 0) - wSit, -dt / 0.14, dt / 0.16); if (wSit > 0) { const w = sm(wSit), fast = !!p.pull || (S0.vy < -3 && f.air > 0.1), arm = fast || (p.held && frac(clock / 9 + me * 0.13) < 0.16); A.want(P.sit, w); if (arm) A.want(P.whee, w); A.to('cr', w * cl(s.vx * 2.2, -14, 14)); A.to('cw', w * cl(s.vx * 1.6, -12, 12)); A.to('cp', w * cl(-p.want.z * 7 * me, -9, 9)); A.add('hy', w * 0.012 * Math.sin(clock * 5 + me)); if (q.held && !arm && frac(clock / 6 + 0.5 * me) < 0.3) { A.to('nw', (fox ? 1 : -1) * 34 * w); A.to('cw', (fox ? 1 : -1) * 16 * w); } }
    // ----- arms round his friend
    wHug += cl((ps === 'hug' ? 1 : 0) - wHug, -dt / 0.25, dt / 0.25); if (wHug > 0) { const w = sm(wHug); A.want(fox ? P.hugA : P.hugB, w); A.add('hx', w * 0.05 * Math.sin(clock * 3.2)); A.add('hr', w * 3 * Math.sin(clock * 3.2)); A.add('cr', w * 3 * Math.sin(clock * 3.2)); }
    // ----- talking to each other
    const d2 = menu ? 9 : Math.hypot(q.pos.x - p.pos.x, q.pos.z - p.pos.z), near = d2 < 6.5 && d2 > 0.3 && !q.out && Math.abs(q.pos.y - p.pos.y) < 2.5, calm = f.still > 0.3 && !it && !using && ps !== 'sit' && ps !== 'hug' && !flying; let r = play && near ? role[who] : ''; if (!r && play && calm && near && d2 < 4 && !f.q && g && Math.min(g.still, f.still) > 1.6) r = Math.floor(clock / 3.4) % 2 === me ? 'say' : 'hear'; if (!calm || (f.q && !f.q.s.idle)) r = '';
    f.talk += cl((r ? 1 : 0) - f.talk, -dt / 0.2, dt / 0.25); if (r) { f.tr = r; if (f.q) f.q = null; }
    if (f.talk > 0) { const t = clock + me * 0.4, w = sm(f.talk); if (f.tr === 'say') { const i = Math.floor(t / 0.85); A.want(way(SAY[(i * 3 + Math.floor(i / 5)) % 5]), w); A.add('np', w * 5 * Math.sin(t * 9) * (0.6 + 0.4 * Math.sin(t * 2.3))); A.add('hy', -w * 0.02 * Math.abs(Math.sin(t * 3.7))); A.add('cp', w * 2 * Math.sin(t * 7.4)); } else { const u = frac(t / 2.7) * 2.7; A.want(way(HEAR[(Math.floor(t / 2.7) * 3) % 4]), w); A.add('np', w * 11 * sm((u - 1.1) / 0.1) * sm((2.0 - u) / 0.15) * Math.sin((u - 1.1) * 14)); } }
    // ----- waiting is not standing still
    if (menu || (play && calm && !f.talk && !f.q)) { f.fun -= dt; if (f.fun < 0) { const i = Math.floor(clock / 2 + 7 * me + (menu ? performance.now() / 4000 : 0)); f.fun = 2.6 + 1.7 * frac(i * 0.618); const n = !menu && d2 > 8 && i % 3 === 0 ? 'come' : FUN[who][i % 6]; f.act(f.tl && (n === 'come' || n === 'scratch') ? 'look' : n); } } else if (!calm) f.fun = 1.6 + 0.9 * me;
    if (S.phase === 'end' && f.mood && !f.q && ps !== 'hug') { const t = f.et = (f.et || 0) + dt; if (f.mood === 'win') { const b = t * 2.1 + 0.02 * me, u = frac(b), w = sm(t / 0.2); A.want(Math.floor(b) % 2 ? WINL : WINR, w); A.add('hy', -w * 0.16 * (1 - sm(u / 0.25)) - w * 0.08 * sm((u - 0.75) / 0.25)); if (u < 0.62) hopNow(0.17 * Math.sin(Math.PI * u / 0.62) * w); } else { A.want(P.sad, sm(t / 0.5)); A.add('nw', 9 * Math.sin(t * 2.2)); } } else f.et = 0;
    // ----- a short move
    if (f.q) { const Q = f.q; Q.t += dt; const t = Q.t, K = Q.s.k; if (t >= Q.s.T || (Q.s.idle && !calm && !menu)) f.q = null; else if (t >= 0) { let i = 0; while (i + 1 < K.length && K[i + 1][0] <= t) i++; const w = sm(t / 0.05) * sm((Q.s.T - t) / 0.16); if (!it && !(using && Q.s.T < 0.8 && Q.n !== 'cast')) want(Q.s.tool ? K[i][1] : way(K[i][1]), w); if (Q.s.add) Q.s.add(A, t, f, me); if (Q.s.hops && !top) for (const [a, l, h] of Q.s.hops) if (t >= a && t < a + l) hopNow(h * Math.sin(Math.PI * (t - a) / l)); if (Q.n === 'five' && t > 0.25 && t < FIVE.t + 0.06 && !it && g) { const a = fox ? f : g, b = fox ? g : f; v1.copy(a.root.position).lerp(b.root.position, FIVE.k); v1.y = Math.max(a.y ?? 0, b.y ?? 0) + FIVE.y; v1.x += Math.sin(yaw) * (fox ? -0.035 : -0.035); v1.z += Math.cos(yaw) * -0.035; A.hand(lefty ? 0 : 1, v1, 1, 0, 30); } } }
    if (TOOL && !using && !(f.q && f.q.s.tool)) A.armR(P[TOOL + '0']);
    if (f.sink > 0) { A.want(P.fall, 1); const a = f.sink * 24; A.add('l0', 0.3 * Math.sin(a)); A.add('r0', -0.3 * Math.sin(a)); A.add('l1', 0.35); A.add('r1', 0.35); }
    // ----- his face, and where he looks
    if (F.clips) F.base = 'f_' + (f.q && f.q.t >= 0 && f.q.s.face ? f.q.s.face : f.mood === 'sad' ? 'sad' : f.mood === 'win' || ps === 'hug' ? 'laugh' : f.sink > 0 || (flying && f.air > 1) ? 'surprise' : two || using ? 'focus' : 'happy');
    let look = S0.look; const tg = D.tg && D.tg[who]; if (using && tg && tg.x != null) look = lookAt.set(tg.x, tg.y + 0.3, tg.z); else if (two && !it.up && frac(f.still / 3.2) > 0.5) look = lookAt.copy(q.pos).setY(q.pos.y + 1.2); else if (f.talk > 0.2 || (f.q && f.q.s.mate)) look = lookAt.copy(q.pos).setY((g && g.y != null ? g.y : q.pos.y) + 1.2); else if (ps === 'hug' || (f.q && f.q.s.idle) || (moving && !flying)) look = null;
    A.stiff = f.q && !f.q.s.idle ? 1.25 : 1; A.step(dt, s); f.bob = A.get('hy') * A.L * 0.8;
    L.pin.handL = A.pins[0]; L.pin.handR = A.pins[1]; L.pin.footL = L.pin.footR = flying || s.legs ? 0 : 1; R.updateMatrixWorld(true);
    L.update(Math.min(0.05, dt), { wdt: dt, hold: calm ? 0.8 : 0, look, body: moving ? 0.25 : flying ? 0.4 : 0.8 }); R.updateMatrixWorld(true);
  };

  f.update = (dt, S0) => {
    const T = game(), S = T && T.S, p = T && T.P[who], q = T && T.P[o], g = T && T.FIG && T.FIG[o], play = S && (S.phase === 'play' || S.phase === 'end'); if (play && HOOK !== S.n) hook(T); arg = T ? S0 : null; dt = Math.max(1e-4, Math.min(dt, 0.1)); hopH = 0;
    // (the friend on the other device: his height comes a little late. He lands when he is really down, and on a thing that lifts him he stands on the thing)
    const far = play && p.far && !p.out, on1 = far && S0.ground && p.on && p.on.path ? p.on : null, fl = far && S0.ground && (on1 || f.air > 0) ? T.W.floor(S0.pos.x, S0.pos.y + (on1 ? 0.7 : 0.2), S0.pos.z, 0.2) : null, late = !!fl && f.air > 0 && f.air < 1.5 && (f.wait = (f.wait || 0) + dt) < 0.2 && S0.pos.y - fl.y > 0.1; if (!late) f.wait = 0; const py = on1 && fl && fl.s === on1 && !late ? fl.y : S0.pos.y;
    const up = f.up = !S0.ground || late, was = f.air, sit = f.pose === 'sit'; f.air = up ? f.air + dt : 0; if (up && was === 0) { h0 = f.y ?? S0.pos.y; if (S0.vy > 2.5 && !sit && f.y != null) leap = 0; } if (!S0.ground) vyL = S0.vy; f.flying = leap >= 0 && leap < 0.05 ? false : f.air > 0.05 || (up && S0.vy > 1);
    if (!up && was > 0.12 && f.y != null) { const v = cl(-vyL, 0, 14); A.push('hy', -0.34 * v); A.push('cp', 24 * v); A.push('hp', 9 * v); A.push('l1', -0.7 * v); A.push('r1', -0.7 * v); A.push('np', 14 * v); }   // (down on the ground: it goes through his whole body)
    if (!up && f.y != null && p && p.on && p.on.path && plat.s === p.on) f.y += p.on.y - plat.y;   // (up and down with the thing he stands on)
    const jump = f.y == null || Math.abs(py - f.y) > 0.4; if (jump || up) f.y = S0.pos.y; else f.y += (py - f.y) * (1 - Math.exp(-22 * dt));   // (small steps: he does not jump up them in one picture)
    if (up && leap >= 0) f.y = mix(Math.min(h0, S0.pos.y), S0.pos.y, sm((leap - 0.03) / 0.11));   // (first he bends his knees on the ground, then he is off)
    // where his body turns: where he runs; to the thing they carry together; to his friend when they talk
    let y1 = S0.yaw; const it = p && p.carry, mate = f.q && f.q.s.mate; if (play && it && it.weight > 1) y1 = Math.atan2(it.pos.x - p.pos.x, it.pos.z - p.pos.z); else if (play && !q.out && ((f.talk > 0 && f.still > 0.25) || (mate && f.still > 0.05))) { const m = mate === 2 ? 3.2 : 1.15; y1 += cl(turn(Math.atan2(q.pos.x - p.pos.x, q.pos.z - p.pos.z) - y1), -m, m); } const y0 = yaw; if (yaw == null) yaw = y1; { const m = (f.still > 0.02 || (it && it.weight > 1) ? 11 : 20) * dt; yaw += cl(turn(y1 - yaw) * (1 - Math.exp(-(f.still > 0.25 ? 9 : 24) * dt)), -m, m); } s.turn = y0 == null ? 0 : turn(yaw - y0) / dt;
    // a step aside, so nobody stands inside the other one; up to the thing that is too heavy for one; up to the hand of his friend
    offT.set(0, 0, 0); if (play && !p.out) { const lift = it && it.weight > 1; if (!q.out && !sit && f.pose !== 'hug' && !lift) aside(p, q, g, S0); if (lift) { v1.subVectors(it.pos, p.pos).setY(0); const d = v1.length() || 1; v1.divideScalar(d); offT.addScaledVector(v1, cl(d - edge(it, -v1.x, -v1.z) - (it.up ? (fox ? 0.15 + (it.h > 1 ? 0.04 : 0) : 0.24) : 0.3), -0.3, 1.2)); } }
    if (!cutted && !up && !sit && play && !(p.on && p.on.path)) { v1.set(S0.pos.x - was0.x - S0.vx * dt, 0, S0.pos.z - was0.z - S0.vz * dt); const l = v1.length(); f.upT = it && it.weight > 1 && it.up ? (f.upT || 0) + dt : 0; if (l > (f.upT > 0 && f.upT < 0.3 ? 0.01 : 0.12) && l < 1.6) off.sub(v1); } was0.copy(S0.pos);   // (moved by the engine in one picture: his body walks there. Who sits stays on his seat)
    v2.copy(off); if (cutted) off.copy(offT); else { v1.subVectors(offT, off); const d = v1.length(); offV = Math.min(2.2, offV + 11 * dt, Math.sqrt(12 * d) + 0.05); const m = offV * dt; off.add(v1.multiplyScalar(d > m ? m / d : 1)); if (d < 1e-3) offV = 0; } vel.subVectors(off, v2).divideScalar(dt); if (cutted || vel.length() < 0.1) vel.set(0, 0, 0);
    R.position.set(S0.pos.x + off.x, f.y - TALL[who] * 0.3 * sm(wSit), S0.pos.z + off.z);   // (sitting: his place is the seat)
    // falling into the water and coming back: up go the arms, down he goes; then he is there again with a hop
    if (f.sink > 0) { f.sink += dt; const u = f.sink / 0.4; R.position.y -= 0.9 * u * u; R.scale.setScalar(size0 * (1 - 0.55 * sm((u - 0.35) / 0.65))); if (u >= 1) { f.sink = 0; f.lost = true; R.visible = false; } } else if (f.pop > 0) { f.pop += dt; const u = f.pop / 0.4; R.scale.setScalar(u >= 1 ? size0 : size0 * (0.3 + 0.7 * sm(u * 1.5) + 0.12 * Math.sin(Math.PI * cl(u * 1.5 - 0.5)))); if (u >= 1) f.pop = 0; }
    const vx = S0.vx + vel.x, vz = S0.vz + vel.z, c = Math.cos(yaw), n = Math.sin(yaw); if (cutted) { px = vx; pz = vz; } v1.set((vx - px) / dt, 0, (vz - pz) / dt); acc.lerp(v1, 1 - Math.exp(-14 * dt)); px = vx; pz = vz; s.vx = vx * c - vz * n; s.vz = vx * n + vz * c; s.go = !up || (leap >= 0 && leap < 0.05); s.ground = !f.flying; s.legs = wSit > 0.3 ? 'free' : ''; s.yaw = R.rotation.y = yaw;
    // what he stands on moves: his feet go with it
    const on = p && !up && S.phase !== 'menu' ? p.on : null; s.ride = null; if (on && on.path) { if (plat.s === on) { ride.x = on.x - plat.x; ride.y = on.y - plat.y; ride.z = on.z - plat.z; ride.a = turn(on.yaw - plat.a); ride.x0 = plat.x; ride.z0 = plat.z; s.ride = ride; } plat.s = on; plat.x = on.x; plat.y = on.y; plat.z = on.z; plat.a = on.yaw; } else plat.s = null;
    s.x = R.position.x; s.y = R.position.y; s.z = R.position.z; cutted = false;
    // (Rob picks his level of detail by the page's lens: in split screen the nearer one counts)
    const cams = S0.cams, main = E.camera; if (cams && cams.length > 1) { let b = cams[0], d = 1e9; for (const k of cams) { const x = k.getWorldPosition(cam0).distanceTo(R.position); if (x < d) { d = x; b = k; } } E.camera = b; } if (main !== E.camera || (cams && cams.length)) { const k = E.camera; aim.position.copy(k.getWorldPosition(cam0)); const two = cams && cams.length > 1; aim.fov = Math.min(two ? 165 : 150, k.fov * (two ? 2 : 1.5)); /* (two halves: his fine body would be drawn four times a picture) */ E.camera = aim; } F.update(dt); E.camera = main;
    if (hopH > 0) { R.position.y += hopH; R.updateMatrixWorld(true); }
  };
  f.cut = () => { f.y = null; f.air = 0; yaw = null; leap = -1; off.set(0, 0, 0); acc.set(0, 0, 0); plat.s = null; cutted = true; A.cut(); if (L.cut) L.cut(); };
  f.head = (o) => F.head(o); f.hand = (o) => A.palm(0, o); f.tool = (o, both = 0) => { A.palm(1, o); if (both > 0) o.lerp(A.palm(0, v3), both / 2); return o; }; return f;
}
const same = (p) => p, SIDES = [['l', -1], ['r', 1]];
