// TENNIS 2 · the players (Coder 3, 23 Dec 2026): Foxino (his football body, in the poster's tennis colours), a second Foxino in orange (a friend) and Rob the robot, each with a racket.
// Every figure is used the same way, whether its moves come from this file (keys below) or from a Blender lane's clips (foxino-tennis.glb, rob-tennis.glb):
//   const f = await makeFox({ E, kit: 'violet' });   const r = await makeRobot({ E });
//   f.play('fore', { at, speed });   a move that ends by itself: then he goes back to the loop set with f.loop('side_L')
//   f.loop(name)                     what he does when nothing is played: ready, side_L, side_R, run, aim_fore, aim_back, bounce, win, sad, stand
//   f.hit(name)  -> { t, p }         when the strings meet the ball in that move, and where: metres from his root, he looks to +z
//   f.busy, f.t, f.name              the move that is playing; f.update(dt); f.root; f.head(out) f.hand(out) f.sweet(out) world places; f.racket
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadFoxino } from '/penalty/foxino-glb.js?v=3';
import { blankPose as foxPose, POSES } from '/penalty/foxino.js';
import { blankPose as robPose } from '/penalty/rob.js';
import { applyToy, toyMaterial, paint } from '../toy/toykit.js?v=3';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, PI = Math.PI;
export const KITS = { violet: { shirt: '#ffffff', trim: '#8d3df0', shorts: '#ffffff', socks: '#ffffff', boots: '#a44cf2' }, orange: { shirt: '#ff8a2c', trim: '#ffffff', shorts: '#ffffff', socks: '#ffffff', boots: '#ff7d22' } };
const FRAME = { violet: [0x7d3ff0, 0xff8a2a], orange: [0xff7d22, 0x7d3ff0], robot: [0x1fc3cf, 0xff8a1c] };

// ---------- directions -> joints. An arm hangs straight down at rest; body frame: +z = where he looks, +x = his left. limb(upper, fore) = [shoulder turn, elbow turn]
const DOWN = V(0, -1, 0), qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), e1 = new THREE.Euler(), e2 = new THREE.Euler(), d1 = V(), d2 = V();
function limb(u, f) {
  d1.set(...u).normalize(); qa.setFromUnitVectors(DOWN, d1); e1.setFromQuaternion(qa, 'ZXY'); d2.set(...f).normalize().applyQuaternion(qb.copy(qa).invert());
  qb.setFromUnitVectors(DOWN, d2); e2.setFromQuaternion(qb, 'XYZ'); return [[e1.x, e1.y, e1.z], [e2.x, e2.y, e2.z]];
}
// a key pose of Foxino in few words: R / L = [upper arm, fore arm] directions, rk = the racket's direction, turn = shoulders (+ to his left), hip = hips, bend = knees, lean = forward,
// side = to his left, air = metres off the ground, pitch / roll / yaw = the whole body, legs = [left leg, right leg] forward, open = legs apart, head = [down, to his left, tilt], sit = 1 on his seat
function key(o) {
  const p = foxPose(), [a1, b1] = limb(...(o.R || [[-0.35, -0.8, 0.45], [0.42, 0.1, 0.9]])), [a2, b2] = limb(...(o.L || [[0.35, -0.8, 0.45], [-0.42, 0.1, 0.9]])); p.armR = a1; p.elbowR = b1; p.armL = a2; p.elbowL = b2;
  const b = o.bend ?? 0.35, [l, r] = o.legs || [0, 0], op = o.open ?? 0.16, ln = o.lean ?? 0.14; p.spine = [ln, o.turn || 0, o.side || 0]; p.hips = [0, o.hip || 0, 0];
  p.legL = [-b - l, 0, op]; p.legR = [-b - r, 0, -op]; p.kneeL = [o.kneeL ?? 2 * b + Math.max(0, -l) * 0.9, 0, 0]; p.kneeR = [o.kneeR ?? 2 * b + Math.max(0, -r) * 0.9, 0, 0]; p.ankleL = [-b + (o.toeL || 0), 0, 0]; p.ankleR = [-b + (o.toeR || 0), 0, 0];
  const h = o.head || [0, 0, 0]; p.neck = [h[0] * 0.4, h[1] * 0.4, h[2] * 0.4]; p.head = [h[0] * 0.6 - ln * 0.6, h[1] * 0.6 - (o.turn || 0) * (o.look ?? 0.85), h[2] * 0.6];
  p.air = o.air || 0; p.pitch = o.pitch || 0; p.roll = o.roll || 0; p.yaw = o.yaw || 0; p.rk = o.rk || [0.1, 0.75, 0.66]; p.sit = o.sit || 0; return p;
}
const mixPose = (A, B, t) => { const o = {}; for (const k in A) o[k] = Array.isArray(A[k]) ? A[k].map((v, i) => lerp(v, B[k][i], t)) : lerp(A[k], B[k] ?? A[k], t); return o; };

// ---------- the moves. [seconds, pose]; hit = the key where the strings meet the ball; loops are functions of the time
const RDY = key({ bend: 0.45, lean: 0.22, open: 0.28, R: [[-0.62, -0.66, 0.42], [-0.12, 0.28, 0.95]], L: [[0.6, -0.7, 0.4], [-0.5, 0.2, 0.85]], rk: [-0.5, 0.8, 0.34] });
const CF = key({ turn: -0.95, hip: -0.3, bend: 0.5, lean: 0.12, open: 0.3, legs: [0.25, -0.1], R: [[-0.75, -0.25, -0.6], [-0.45, 0.35, -0.85]], L: [[0.25, -0.25, 0.9], [-0.55, 0.05, 0.85]], rk: [-0.35, 0.75, -0.62], head: [0.02, 0.1, 0] });
const CB = key({ turn: 1.05, hip: 0.35, bend: 0.5, lean: 0.14, open: 0.3, legs: [-0.1, 0.3], R: [[0.55, -0.6, 0.6], [0.8, -0.05, -0.25]], L: [[0.75, -0.55, -0.1], [0.45, 0.05, -0.6]], rk: [0.55, 0.6, -0.62], head: [0.02, -0.1, 0] });
const SIT = { yaw: 6.28, sit: 1, bend: 1.35, open: 0.34, kneeL: 0.5, kneeR: 0.45, R: [[-0.6, -0.7, -0.3], [-0.2, -0.9, 0.1]], rk: [-0.3, 0.1, 0.95] }, SCR = [[0.55, 0.45, 0.6], [-0.75, 0.62, -0.1]];
const FOX = {
  ready: { loop: 0.86, f: (t) => { const s = t / 0.86 * PI, b = Math.abs(Math.sin(s)), p = key({ bend: 0.52 - 0.14 * b, lean: 0.24, open: 0.3, side: 0.04 * Math.sin(s * 2), R: [[-0.62, -0.66, 0.42], [-0.12, 0.28, 0.95]], L: [[0.6, -0.7, 0.4], [-0.5, 0.2, 0.85]], rk: [-0.5, 0.8, 0.34] }); p.air = 0.04 * b; return p; } },
  side: { loop: 0.46, f: (t, d) => { const s = Math.sin(t / 0.46 * PI * 2), b = Math.abs(Math.cos(t / 0.46 * PI)), p = key({ bend: 0.5 - 0.12 * b, lean: 0.22, side: -0.12 * d, open: 0.3 + 0.24 * s, R: [[-0.66, -0.62, 0.4], [-0.15, 0.25, 0.95]], L: [[0.66, -0.62, 0.4], [-0.3, 0.2, 0.92]], rk: [-0.5, 0.78, 0.38] }); p.legL[2] += 0.1 * d; p.legR[2] += 0.1 * d; p.air = 0.06 * b; return p; } },
  run: { loop: 0.5, f: (t) => { const ph = t / 0.5 * PI * 2, q = POSES.run(ph, 1), p = key({ lean: 0.32 }); for (const j of ['legL', 'legR', 'kneeL', 'kneeR', 'ankleL', 'ankleR', 'armL', 'elbowL', 'hips']) p[j] = q[j];
    const [a, b] = limb([-0.6, -0.75, 0.1 - 0.4 * Math.sin(ph)], [-0.2, -0.1, 0.95]); p.armR = a; p.elbowR = b; p.spine[1] = 0.18 * Math.sin(ph); p.rk = [-0.35, 0.35, 0.85]; p.air = 0.05 * Math.abs(Math.cos(ph)); return p; } },
  aim_fore: { hold: 1, keys: [[0, RDY], [0.32, key({ turn: -0.5, hip: -0.15, bend: 0.4, R: [[-0.7, -0.55, -0.1], [-0.4, 0.5, 0.3]], L: [[0.3, -0.45, 0.8], [-0.5, 0.1, 0.85]], rk: [-0.2, 0.95, 0.1] })], [1.2, CF]] },
  aim_back: { hold: 1, keys: [[0, RDY], [0.32, key({ turn: 0.55, hip: 0.18, bend: 0.4, R: [[0.2, -0.75, 0.6], [0.85, 0.05, 0.4]], L: [[0.6, -0.7, 0.35], [0.1, 0.15, 0.8]], rk: [0.4, 0.85, 0.2] })], [1.2, CB]] },
  fore: { hit: 1, keys: [[0, CF],
    [0.16, key({ turn: 0.12, hip: 0.1, bend: 0.36, lean: 0.12, open: 0.3, legs: [0.3, -0.25], R: [[-0.8, -0.35, 0.55], [-0.62, 0.0, 0.8]], L: [[0.7, -0.5, 0.1], [0.4, 0.2, 0.8]], rk: [-0.78, 0.28, 0.5], head: [0, -0.25, 0] })],
    [0.3, key({ turn: 0.75, hip: 0.35, bend: 0.28, legs: [0.28, -0.35], open: 0.24, R: [[-0.1, 0.12, 1], [0.7, 0.62, 0.35]], L: [[0.8, -0.5, -0.2], [0.3, 0.1, 0.8]], rk: [0.45, 0.85, 0.05] })],
    [0.5, key({ turn: 0.95, hip: 0.4, bend: 0.26, legs: [0.2, -0.35], open: 0.22, R: [[0.35, 0.05, 0.95], [0.85, 0.4, -0.35]], L: [[0.75, -0.6, -0.2], [0.2, 0.0, 0.9]], rk: [0.5, 0.25, -0.83] })], [0.9, RDY]] },
  back: { hit: 1, keys: [[0, CB],
    [0.16, key({ turn: -0.05, hip: -0.05, bend: 0.36, lean: 0.12, open: 0.3, legs: [-0.25, 0.32], R: [[0.35, -0.4, 0.85], [0.62, 0.0, 0.78]], L: [[0.75, -0.45, 0.5], [0.3, 0.0, 0.95]], rk: [0.8, 0.25, 0.5], head: [0, 0.25, 0] })],
    [0.3, key({ turn: -0.7, hip: -0.3, bend: 0.28, legs: [-0.3, 0.3], open: 0.24, R: [[-0.55, 0.1, 0.8], [-0.35, 0.75, 0.5]], L: [[0.1, 0.05, 1], [-0.6, 0.6, 0.5]], rk: [-0.45, 0.88, 0.1] })],
    [0.5, key({ turn: -0.9, hip: -0.35, bend: 0.26, legs: [-0.3, 0.2], open: 0.22, R: [[-0.85, 0.2, 0.35], [-0.5, 0.7, -0.4]], L: [[-0.1, 0.0, 1], [-0.8, 0.5, 0.2]], rk: [-0.35, 0.4, -0.85] })], [0.9, RDY]] },
  bounce: { loop: 1, f: (t) => { const s = 0.5 + 0.5 * Math.cos(t * PI * 2); return key({ turn: -0.35, hip: -0.45, bend: 0.2, lean: 0.24, open: 0.22, legs: [0.25, -0.2], R: [[-0.45, -0.85, 0.1], [-0.1, -0.35, 0.9]], L: [[0.35, -0.75, 0.55], [-0.05, -0.55 + 0.5 * s, 0.85]], rk: [0.1, 0.05, 1], head: [0.3, 0.15, 0] }); } },
  serve: { hit: 3, keys: [[0, key({ turn: -0.45, hip: -0.6, bend: 0.2, open: 0.22, legs: [0.28, -0.25], R: [[-0.4, -0.85, 0.3], [0.2, -0.1, 0.95]], L: [[0.25, -0.75, 0.6], [-0.25, 0.0, 0.95]], rk: [0.1, 0.35, 0.93] })],
    [0.5, key({ turn: -0.75, hip: -0.7, bend: 0.36, lean: -0.08, open: 0.2, legs: [0.25, -0.25], R: [[-0.6, -0.75, -0.45], [-0.55, -0.4, -0.7]], L: [[0.3, 0.75, 0.6], [0.15, 0.95, 0.25]], rk: [-0.4, -0.5, -0.75], head: [-0.55, 0.3, 0] })],
    [0.85, key({ turn: -0.95, hip: -0.6, bend: 0.62, lean: -0.24, side: 0.08, open: 0.2, legs: [0.2, -0.2], R: [[-0.85, 0.15, -0.45], [-0.15, 0.95, -0.1]], L: [[0.2, 0.95, 0.3], [0.05, 1, 0.1]], rk: [0.45, 0.35, -0.8], head: [-0.75, 0.3, 0] })],
    [1.15, key({ turn: 0.3, hip: 0.1, bend: 0.06, lean: 0.1, side: 0.16, air: 0.2, open: 0.14, legs: [0.1, -0.25], toeL: 0.5, toeR: 0.6, R: [[-0.22, 0.97, 0.16], [-0.08, 0.98, 0.2]], L: [[0.45, -0.5, 0.65], [-0.5, -0.1, 0.6]], rk: [-0.05, 0.97, 0.24], head: [-0.6, 0.0, 0.05] })],
    [1.36, key({ turn: 0.9, hip: 0.45, bend: 0.42, lean: 0.42, open: 0.2, legs: [0.4, -0.75], R: [[0.3, -0.45, 0.85], [0.75, -0.6, 0.3]], L: [[0.45, -0.75, -0.2], [-0.4, -0.2, 0.7]], rk: [0.6, -0.65, -0.35], head: [-0.2, 0, 0] })], [1.8, RDY]] },
  smash: { hit: 2, keys: [[0, RDY],
    [0.36, key({ turn: -0.95, hip: -0.55, bend: 0.62, lean: -0.2, open: 0.26, legs: [0.2, -0.25], R: [[-0.85, 0.2, -0.4], [-0.1, 0.95, -0.1]], L: [[0.3, 0.9, 0.35], [0.1, 1, 0.1]], rk: [0.4, 0.3, -0.85], head: [-0.8, 0.25, 0] })],
    [0.62, key({ turn: 0.25, hip: 0.2, lean: -0.1, side: 0.14, air: 0.72, bend: 0.35, open: 0.22, legs: [0.55, -0.9], kneeL: 0.7, kneeR: 1.5, toeL: 0.6, toeR: 0.6, R: [[-0.22, 0.97, 0.18], [-0.06, 0.98, 0.22]], L: [[0.7, -0.2, 0.55], [-0.3, 0.2, 0.7]], rk: [-0.05, 0.96, 0.28], head: [-0.6, 0, 0.05] })],
    [0.78, key({ turn: 0.95, hip: 0.4, lean: 0.5, air: 0.5, bend: 0.45, open: 0.24, legs: [-0.35, 0.45], R: [[0.3, -0.3, 0.9], [0.7, -0.65, 0.25]], L: [[0.6, -0.4, -0.5], [0.2, 0.1, 0.9]], rk: [0.55, -0.8, -0.1] })],
    [0.98, key({ turn: 0.6, bend: 0.75, lean: 0.4, open: 0.3, R: [[0.2, -0.7, 0.6], [0.6, -0.5, 0.5]], rk: [0.5, -0.6, 0.5] })], [1.5, RDY]] },
  dive: { hit: 2, keys: [[0, RDY],
    [0.15, key({ bend: 0.75, lean: 0.5, turn: -0.3, legs: [-0.2, 0.5], open: 0.3, R: [[-0.7, -0.3, 0.6], [-0.5, 0.1, 0.85]], rk: [-0.6, 0.2, 0.75] })],
    [0.45, key({ pitch: 1.22, air: 0.5, bend: 0.06, lean: -0.3, turn: 0.35, open: 0.2, legs: [-0.15, -0.35], kneeR: 0.7, toeL: 0.8, toeR: 0.8, R: [[-0.32, 0.93, 0.3], [-0.2, 0.96, 0.25]], L: [[0.75, 0.1, 0.6], [0.6, 0.6, 0.4]], rk: [-0.3, 0.9, 0.3], head: [-0.7, -0.2, 0] })],
    [0.75, key({ pitch: 1.5, air: 0.13, bend: 0.03, lean: -0.32, open: 0.24, legs: [-0.1, -0.2], kneeL: 0.5, kneeR: 0.3, toeL: 0.8, toeR: 0.8, R: [[-0.45, 0.85, 0.2], [-0.2, 0.95, 0.2]], L: [[0.65, 0.65, 0.3], [0.1, 0.95, 0.25]], rk: [-0.2, 0.95, 0.2], head: [-0.8, 0, 0] })],
    [1.05, key({ pitch: 1.5, air: 0.13, bend: 0.03, lean: -0.4, open: 0.24, legs: [-0.1, -0.1], kneeL: 0.9, kneeR: 1.1, toeL: 0.5, toeR: 0.5, R: [[-0.45, 0.85, 0.2], [-0.2, 0.95, 0.2]], L: [[0.65, 0.65, 0.3], [0.1, 0.95, 0.25]], rk: [-0.2, 0.95, 0.2], head: [-0.9, 0.2, 0] })],
    [1.35, key({ pitch: 0.25, bend: 1.15, lean: 0.5, open: 0.3, kneeR: 2.5, legs: [0.2, -0.3], R: [[-0.5, -0.75, 0.5], [-0.1, -0.3, 0.95]], L: [[0.5, -0.8, 0.4], [0.1, -0.9, 0.3]], rk: [0, 0.2, 0.98] })], [1.75, RDY]] },
  miss: { keys: [[0, CF], [0.16, key({ turn: 0.5, hip: 0.2, bend: 0.3, open: 0.3, R: [[-0.75, 0.05, 0.75], [-0.4, 0.2, 0.9]], L: [[0.8, -0.2, 0.1], [0.7, 0.3, 0.3]], rk: [-0.6, 0.5, 0.6] })],
    [0.38, key({ turn: 0.9, yaw: 1.6, bend: 0.2, legs: [0.1, -0.5], open: 0.2, R: [[0.2, 0.3, 0.95], [0.9, 0.3, -0.1]], L: [[0.9, 0.1, -0.2], [0.9, 0.3, 0.1]], rk: [0.6, 0.7, -0.3], head: [0, 0.2, 0.2] })],
    [0.66, key({ turn: 0.6, yaw: 4.4, bend: 0.16, open: 0.1, R: [[-0.7, 0.1, 0.4], [-0.6, 0.6, 0.3]], L: [[0.9, 0.2, 0.2], [0.8, 0.5, 0.2]], rk: [-0.5, 0.8, 0.2], head: [-0.1, 0.1, -0.25] })],
    [0.95, key({ ...SIT, lean: -0.25, L: [[0.6, -0.7, -0.3], [0.2, -0.9, 0.1]], head: [0.1, 0.2, 0.3] })], [1.2, key({ ...SIT, lean: -0.18, L: SCR, head: [0.05, -0.2, -0.3] })], [1.45, key({ ...SIT, lean: -0.1, L: SCR, head: [0.1, 0.25, 0.2] })], [1.95, key({ yaw: 6.28 })]] },
  late: { keys: [[0, CF], [0.3, key({ turn: -0.7, bend: 0.3, R: [[-0.6, -0.75, 0.1], [-0.3, -0.4, 0.8]], rk: [-0.2, -0.2, 0.95], head: [-0.05, -0.9, 0] })],
    [0.62, key({ turn: -0.35, bend: 0.12, lean: 0, R: [[-0.4, -0.9, 0], [-0.1, -0.9, 0.3]], L: SCR, rk: [0, -0.7, 0.7], head: [0.05, -0.8, 0.15] })], [0.9, key({ turn: -0.2, bend: 0.12, lean: 0, R: [[-0.4, -0.9, 0], [-0.1, -0.9, 0.3]], L: [[0.6, 0.5, 0.55], [-0.7, 0.68, -0.05]], rk: [0, -0.7, 0.7], head: [0.1, -0.3, -0.15] })],
    [1.15, key({ turn: -0.1, bend: 0.12, lean: 0.05, R: [[-0.4, -0.9, 0], [-0.1, -0.9, 0.3]], L: SCR, rk: [0, -0.7, 0.7], head: [0.15, 0.1, 0.15] })], [1.5, RDY]] },
  fist: { keys: [[0, RDY], [0.18, key({ bend: 0.62, lean: 0.35, turn: -0.3, L: [[0.6, -0.7, -0.2], [0.1, 0.3, 0.9]], rk: [-0.3, 0.6, 0.7] })],
    ...[[0.38, 0.3, 0.05], [0.6, 0.45, 0], [0.8, 0.3, 0.03]].map(([t, b, a]) => [t, key({ bend: b, lean: b > 0.4 ? 0.12 : -0.05, turn: 0.35, hip: 0.1, air: a, L: b > 0.4 ? [[0.6, -0.6, 0.45], [-0.2, 0.85, 0.4]] : [[0.55, -0.35, 0.6], [-0.25, 0.95, 0.15]], R: [[-0.5, -0.8, 0.1], [-0.3, -0.2, 0.9]], rk: [-0.2, 0.4, 0.88], head: [-0.15, 0, 0] })]), [1.1, RDY]] },
  win: { loop: 0.9, f: (t) => { const w = Math.sin(t / 0.9 * PI * 2), j = Math.max(0, w); return key({ air: 0.34 * j, bend: 0.5 - 0.36 * j + 0.1 * (1 - j), lean: -0.08, side: 0.06 * w, open: 0.2 + 0.1 * j, toeL: 0.5 * j, toeR: 0.5 * j, R: [[-0.5, 0.85, 0.2], [-0.1 - 0.12 * w, 0.98, 0.1]], L: [[0.6, 0.7, 0.25], [0.1, 0.9, 0.35 + 0.2 * w]], rk: [0.1 + 0.25 * w, 0.95, 0.15], head: [-0.3, 0, 0.1 * w] }); } },
  sad: { loop: 2.4, f: (t) => { const s = Math.sin(t / 2.4 * PI * 2); return key({ bend: 0.12, lean: 0.34 + 0.02 * s, open: 0.1, R: [[-0.25, -0.95, 0.08], [-0.05, -0.97, 0.2]], L: [[0.25, -0.95, 0.08], [0.05, -0.97, 0.2]], rk: [0, -0.8, 0.6], head: [0.6, 0.22 * s, 0] }); } },
  stand: { loop: 2.8, f: (t) => { const s = Math.sin(t / 2.8 * PI * 2); return key({ bend: 0.06, lean: 0.02 + 0.015 * s, open: 0.12, hip: 0.12, side: 0.03, R: [[-0.62, -0.76, 0.08], [-0.22, 0.72, 0.62]], L: [[0.6, -0.75, -0.15], [-0.75, -0.25, 0.45]], rk: [-0.2, 0.72, -0.66], head: [-0.05, 0.12 * s, 0.05] }); } },
};
const bare = (n) => n.replace(/_[LR]$/, ''), FAST = /^(fore|back|serve|smash)$/;
const durOf = (n) => { const m = FOX[n] || FOX[bare(n)] || FOX.ready; return m.loop || m.keys[m.keys.length - 1][0]; }, hitOf = (n) => { const m = FOX[n] || FOX[bare(n)]; return m && m.hit ? m.keys[m.hit][0] : 0; };
// the same move to the other side, the racket stays in the right hand (a dive to his left is a backhand dive)
function mirror(p) { const q = { ...p }; for (const j of ['spine', 'hips', 'head', 'neck']) q[j] = [p[j][0], -p[j][1], -p[j][2]]; q.legL = [p.legR[0], 0, -p.legR[2]]; q.legR = [p.legL[0], 0, -p.legL[2]]; q.kneeL = p.kneeR; q.kneeR = p.kneeL; q.roll = -p.roll; return q; }
export function foxAt(name, t) {
  if (name === 'side_L' || name === 'side_R') return FOX.side.f(t % 0.46, name === 'side_L' ? 1 : -1); if (name === 'dive_L') return mirror(foxAt('dive', t)); const m = FOX[name] || FOX[bare(name)] || FOX.ready; if (m.f) return m.f(t % m.loop);
  const K = m.keys; let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++; const u = cl((t - K[i][0]) / (K[i + 1][0] - K[i][0]), 0, 1); return mixPose(K[i][1], K[i + 1][1], FAST.test(name) && i + 1 === m.hit ? u * u * (1.6 - 0.6 * u) : sm(u));   // (into the hit he speeds up, he does not brake)
}

// ---------- a racket: origin in the grip, head along +Y, strings facing z, its frame in the player's two colours. Blender G's racket.glb takes its place when it is there
const SWEET = 0.44; let RACKET = null;   // (metres from the grip to the middle of the strings; the loaded racket)
export function useRacket(gltf, low) { RACKET = gltf ? gltf.getObjectByName(low ? 'Racket_LOD1' : 'Racket') : null; }
export function makeRacket(kind) {
  if (RACKET) { const R = RACKET.clone(true), G = new THREE.Group(), c = FRAME[kind] || FRAME.violet; R.position.set(0, 0, 0); R.traverse((o) => { if (o.isMesh) o.material = Array.isArray(o.material) ? o.material.map((m) => m.clone()) : o.material.clone(); }); applyToy(R); R.traverse((o) => { if (!o.isMesh) return; o.castShadow = true; for (const m of [].concat(o.material)) { if (/Shiny_A/.test(m.name)) m.color.setHex(c[0]); if (/Shiny_B/.test(m.name)) m.color.setHex(c[1]); } }); G.add(R); G.name = 'racket'; G.userData = { sweet: 0.367, k: 1.22 }; return G; }
  const [a, b] = FRAME[kind] || FRAME.violet, G = new THREE.Group(), add = (g, c) => { const m = new THREE.Mesh(paint(g, c), toyMaterial('plastic', { vertexColors: true })); m.castShadow = true; G.add(m); }, at = (t) => V(Math.sin(t) * 0.125, SWEET - Math.cos(t) * 0.155, 0);
  const grip = new THREE.CylinderGeometry(0.02, 0.023, 0.2, 9); grip.translate(0, 0.02, 0); add(grip, 0x2a2350); add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 16 }, (_, i) => at(i / 16 * PI * 2)), true), 34, 0.0125, 7, true), a);
  for (const s of [-1, 1]) add(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(V(0, 0.11, 0), V(s * 0.02, 0.2, 0), V(s * 0.062, 0.305, 0)), 5, 0.0105, 6), b);
  add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 7 }, (_, i) => at(PI + (i - 3) * 0.2))), 10, 0.0145, 7), b);
  const P = [], I = [], strip = (x0, y0, x1, y1, w) => { const n = P.length / 3, dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy), nx = -dy / l * w, ny = dx / l * w; P.push(x0 + nx, y0 + ny, 0, x0 - nx, y0 - ny, 0, x1 - nx, y1 - ny, 0, x1 + nx, y1 + ny, 0); I.push(n, n + 1, n + 2, n, n + 2, n + 3); };
  for (let i = -4; i <= 4; i++) { const x = i * 0.026, h = 0.15 * Math.sqrt(Math.max(0, 1 - (x / 0.12) ** 2)); if (h > 0.02) strip(x, SWEET - h, x, SWEET + h, 0.0024); } for (let i = -5; i <= 5; i++) { const y = i * 0.027, w = 0.12 * Math.sqrt(Math.max(0, 1 - (y / 0.15) ** 2)); if (w > 0.02) strip(-w, SWEET + y, w, SWEET + y, 0.0024); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); sg.setIndex(I); const st = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ color: 0xfff6e0, side: THREE.DoubleSide })); st.userData.noCast = true; G.add(st); G.name = 'racket'; G.userData = { sweet: SWEET, k: 1 }; return G;
}
// the racket in a hand: grip at h, head along rk (body frame q), strings facing where he looks
const _r = V(), _n = V(), _x = V(), _M = new THREE.Matrix4();
function hold(racket, h, rk, inner, root, s) {
  _r.copy(rk).applyEuler(inner.rotation).transformDirection(root.matrixWorld); _n.set(0, 0, 1).transformDirection(root.matrixWorld); _n.addScaledVector(_r, -_n.dot(_r)); if (_n.lengthSq() < 0.02) _n.set(0, 1, 0).addScaledVector(_r, -_r.y); _n.normalize(); _x.crossVectors(_r, _n);
  _M.makeBasis(_x, _r, _n); racket.quaternion.setFromRotationMatrix(_M); racket.position.copy(h).addScaledVector(_r, 0.02); racket.scale.setScalar(s * racket.userData.k); racket.visible = root.visible;
}
// what both kinds of players share: play, loop, the clock
function common(F, dur) {
  return Object.assign(F, { name: '', t: 0, base: 'ready', bt: Math.random(), speed: 1, rk: V(0, 1, 0), air: 0, sit: 0, hits: {}, dur, get busy() { return !!F.name; },
    play(n, o = {}) { F.name = n; F.t = o.at || 0; F.speed = o.speed || 1; F.k = o.k || (/fore|back|serve|smash|dive|reach|miss/.test(n) ? 34 : 14); F.end = dur(n); return F.end; },
    loop(n) { if (F.base !== n) { F.base = n; if (!/ready|side/.test(n)) F.bt = 0; } }, stop() { F.name = ''; }, hit(n) { return F.hits[n] || F.hits.fore; },
    sweet(o) { return o.set(0, F.racket.userData.sweet * F.racket.scale.x, 0).applyQuaternion(F.racket.quaternion).add(F.racket.position); },
    tick(dt) { F.bt += dt; if (F.name) { F.t += dt * F.speed; if (F.t >= F.end) { F.name = ''; F.bt = 0; } } } });
}

// ---------- Foxino
// his magenta fur turned to the poster's purple (hue about 308 to 270); orange, cream, mouth and kit keep their colours (Coder 2's, the same as in Penalties: penalty/pk2fox.js)
const st = (a, b, v) => sm((v - a) / (b - a));
function purple(img) {
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0); const I = g.getImageData(0, 0, c.width, c.height), d = I.data;
  for (let i = 0; i < d.length; i += 4) { const r = d[i], gr = d[i + 1], b = d[i + 2], mx = Math.max(r, gr, b), mn = Math.min(r, gr, b), D = mx - mn; if (D < 36 || gr !== mn) continue;
    const h = mx === r ? 360 + 60 * (gr - b) / D : 240 + 60 * (r - gr) / D, w = st(276, 290, h) * (1 - st(328, 344, h)); if (w <= 0) continue; const H = 268 + (h - 308) * 0.35, V2 = Math.min(255, mx * 1.16), S = Math.min(1, D / mx * 0.98), lo = V2 * (1 - S), R = lo + (V2 - lo) * Math.max(0, (H - 240) / 60);
    d[i] = r + (R - r) * w; d[i + 1] = gr + (lo - gr) * w; d[i + 2] = b + (V2 - b) * w; }
  g.putImageData(I, 0, 0); return c;
}
export async function makeFox({ E, kit = 'violet', size = 1.55 } = {}) {
  const fox = await loadFoxino(), root = new THREE.Group(), S = size / 1.3; root.name = 'fox-' + kit; root.add(fox.root); fox.root.scale.setScalar(S); smoothSkin(fox.root);
  fox.root.traverse((o) => { if (!o.isMesh) return; const a = o.material.map, t = new THREE.CanvasTexture(purple(a.image)); t.flipY = a.flipY; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapS = a.wrapS; t.wrapT = a.wrapT; o.material = toyMaterial('plastic', { map: t, own: true, kick: 0.5, cap: 0.07, rim: 0.2 }); o.castShadow = true; o.receiveShadow = false; });
  fox.setKit(KITS[kit]); E.scene.add(root); const racket = makeRacket(kit); E.scene.add(racket); const B = fox.bones, feet = ['LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot'].map((n) => B[n]).filter(Boolean), v = V(), h = V();
  root.updateMatrixWorld(true); const foot0 = Math.min(...feet.map((b) => b.getWorldPosition(v).y));
  const F = common({ root, racket, kind: 'fox', kit, bones: B, fox }, durOf); Object.assign(F, {
    setKit(k) { F.kit = k; fox.setKit(KITS[k] || k); },
    pose(p, k, dt) {
      const a = k === Infinity ? 1 : 1 - Math.exp(-k * dt), R = fox.body.rotation; fox.apply(p, k, dt); for (const [q, ax] of [['pitch', 'x'], ['yaw', 'y'], ['roll', 'z']]) { let d = (p[q] || 0) - R[ax]; if (q === 'yaw') d = Math.atan2(Math.sin(d), Math.cos(d)); R[ax] += d * a; }
      // his feet stand on the ground: the body sinks as far as the knees bend; 'air' lifts it; lying or sitting he rests on his belly or his seat
      F.air += ((p.air || 0) - F.air) * a; F.sit += ((p.sit || 0) - F.sit) * a; fox.body.position.y = 0; root.updateMatrixWorld(true); const lie = sm((Math.abs(R.x) - 0.5) / 0.6), low = Math.min(...feet.map((b) => b.getWorldPosition(v).y)) - root.position.y, seat = lerp(0.19, 0.06, lie) - (B.Hips.getWorldPosition(v).y - root.position.y);
      fox.body.position.y = (lerp(foot0 - low, seat, Math.max(lie, F.sit)) + F.air) / S; fox.body.position.z = -lie * 0.45 / S; root.updateMatrixWorld(true);
      F.rk.lerp(v.set(...p.rk).normalize(), a).normalize(); B.RightHand.getWorldPosition(h); if (B.RightHandMiddle1) h.lerp(B.RightHandMiddle1.getWorldPosition(v), 0.6); hold(racket, h, F.rk, fox.body, root, size / 1.45); },
    update(dt) { F.tick(dt); const m = FOX[F.base], p = F.name ? foxAt(F.name, F.t) : foxAt(F.base, m && m.hold ? Math.min(F.bt, durOf(F.base)) : F.bt); if (F.tweak) F.tweak(p); F.pose(p, F.name ? F.k : 13, dt); },
    head(o) { return B.Head.getWorldPosition(o); }, hand(o) { return B.LeftHand.getWorldPosition(o); } });
  // where the strings are at the moment of each hit (root at the origin, looking to +z), measured once
  for (const n of ['fore', 'back', 'serve', 'smash', 'dive_R', 'dive_L']) { F.pose(foxAt(n, hitOf(n)), Infinity, 0); F.hits[n] = { t: hitOf(n), p: F.sweet(V()).sub(root.position) }; }
  F.pose(foxAt('ready', 0), Infinity, 0); return F;
}
// his football body has few triangles: one smooth normal wherever two faces meet at less than 75 degrees. The shape is not touched
function smoothSkin(root) {
  root.traverse((o) => { if (!o.isMesh || !o.geometry.index || o.userData.smooth) return; o.userData.smooth = 1; const g = o.geometry, P = g.attributes.position, I = g.index.array, at = new Map(), own = new Map(), fn = [], a = V(), b = V(), c = V(), id = (i) => `${Math.round(P.getX(i) * 4000)},${Math.round(P.getY(i) * 4000)},${Math.round(P.getZ(i) * 4000)}`;
    for (let t = 0; t < I.length; t += 3) { a.fromBufferAttribute(P, I[t]); b.fromBufferAttribute(P, I[t + 1]).sub(a); c.fromBufferAttribute(P, I[t + 2]).sub(a); const f = b.clone().cross(c); fn.push(f); for (let k = 0; k < 3; k++) { const q = id(I[t + k]); if (!at.has(q)) at.set(q, []); at.get(q).push(f); if (!own.has(I[t + k])) own.set(I[t + k], V()); own.get(I[t + k]).add(f); } }
    const N = new Float32Array(P.count * 3); for (const [i, f0] of own) { f0.normalize(); const s = V(); for (const f of at.get(id(i))) { const l = f.length(); if (l > 0 && f.dot(f0) / l > 0.26) s.add(f); } if (s.lengthSq() === 0) s.copy(f0); s.normalize(); N.set([s.x, s.y, s.z], i * 3); } g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); });
}

// ---------- Rob's moves in a few keys: body = lean, turn, side; R / L = the upper arms' directions, eR / eL = the elbows
const aim = (x, y, z) => { d1.set(x, y, z).normalize(); qa.setFromUnitVectors(DOWN, d1); e1.setFromQuaternion(qa, 'ZXY'); return [e1.x, e1.y, e1.z]; };
function rk(o = {}) {
  const p = robPose(), ln = o.lean ?? 0.12, op = o.open ?? 0.2; p.body = [ln, o.turn || 0, o.side || 0]; p.head = [-ln * 0.6 + (o.nod || 0), -(o.turn || 0) * 0.7 + (o.look || 0), 0]; p.armR = aim(...(o.R || [-0.6, -0.4, 0.65])); p.elbowR = [o.eR ?? -0.7, 0, 0]; p.armL = aim(...(o.L || [0.6, -0.4, 0.65])); p.elbowL = [o.eL ?? -0.8, 0, 0];
  p.legL = [o.lL ?? -0.15, 0, op]; p.legR = [o.lR ?? -0.15, 0, -op]; p.footL = [0.15, 0, -op]; p.footR = [0.15, 0, op]; p.air = o.air || 0; p.yaw = o.yaw || 0; p.rk = o.rk || [0.15, 0.8, 0.55]; p.roll = o.roll || 0; return p;
}
const rRDY = rk(), rCF = rk({ turn: -0.7, R: [-0.85, -0.05, -0.45], eR: -0.3, L: [0.4, -0.1, 0.9], rk: [-0.5, 0.7, -0.5] }), rCB = rk({ turn: 0.8, R: [0.6, -0.3, 0.5], eR: -0.5, L: [0.7, -0.3, -0.2], rk: [0.6, 0.65, -0.45] });
const ROB = {
  ready: { loop: 0.9, f: (t) => { const s = Math.sin(t / 0.9 * PI * 2); return rk({ side: 0.05 * s, air: 0.03 * Math.abs(s) }); } }, side: { loop: 0.5, f: (t, d) => { const s = Math.sin(t / 0.5 * PI * 2); return rk({ side: -0.12 * d + 0.04 * s, open: 0.24 + 0.16 * s, air: 0.05 * Math.abs(s) }); } },
  aim_fore: { hold: 1, keys: [[0, rRDY], [0.5, rCF]] }, aim_back: { hold: 1, keys: [[0, rRDY], [0.5, rCB]] },
  fore: { hit: 2, keys: [[0, rRDY], [0.22, rCF], [0.42, rk({ turn: 0.1, R: [-0.9, -0.05, 0.45], eR: -0.1, rk: [-0.8, 0.3, 0.5] })], [0.6, rk({ turn: 0.7, R: [0.4, 0.2, 0.9], eR: -0.6, rk: [0.6, 0.7, -0.2] })], [0.95, rRDY]] },
  back: { hit: 2, keys: [[0, rRDY], [0.22, rCB], [0.42, rk({ turn: 0.0, R: [0.6, -0.1, 0.8], eR: -0.1, rk: [0.85, 0.25, 0.45] })], [0.6, rk({ turn: -0.7, R: [-0.7, 0.3, 0.6], eR: -0.5, rk: [-0.5, 0.8, 0.1] })], [0.95, rRDY]] },
  serve: { hit: 3, keys: [[0, rRDY], [0.55, rk({ turn: -0.5, lean: -0.05, L: [0.3, 0.9, 0.4], eL: 0, R: [-0.8, -0.4, -0.5], rk: [-0.4, -0.4, -0.8], nod: -0.3 })], [0.9, rk({ turn: -0.7, lean: -0.15, L: [0.2, 0.95, 0.2], eL: 0, R: [-0.85, 0.35, -0.3], eR: -1.4, rk: [0.3, 0.4, -0.85], nod: -0.35 })],
    [1.2, rk({ turn: 0.2, air: 0.15, L: [0.5, -0.5, 0.6], R: [-0.25, 0.96, 0.15], eR: 0, rk: [0, 0.96, 0.25], nod: -0.3 })], [1.4, rk({ turn: 0.7, lean: 0.3, R: [0.4, -0.4, 0.8], eR: -0.4, rk: [0.5, -0.7, 0.2] })], [1.9, rRDY]] },
  reach: { hit: 2, keys: [[0, rRDY], [0.2, rk({ side: 0.2, lL: -0.4, lR: -0.6, R: [-0.8, -0.2, 0.3], rk: [-0.8, 0.3, 0.3] })], [0.5, rk({ roll: 0.62, side: -0.1, air: 0.1, open: 0.4, R: [-0.95, 0.25, 0.15], eR: 0, L: [0.8, 0.2, 0.2], rk: [-0.95, 0.25, 0.1] })], [0.9, rk({ roll: 0.7, open: 0.4, R: [-0.95, 0.1, 0.2], eR: 0, L: [0.8, -0.2, 0.2], rk: [-0.95, 0.1, 0.1] })], [1.4, rRDY]] },
  miss: { keys: [[0, rCF], [0.2, rk({ turn: 0.6, R: [-0.5, 0.1, 0.9], rk: [-0.4, 0.5, 0.75] })], [0.45, rk({ turn: 0.6, yaw: 2.4, R: [0.4, 0.2, 0.9], L: [0.9, 0.2, 0], rk: [0.6, 0.7, 0] })], [0.8, rk({ yaw: 5.2, R: [-0.9, 0.2, 0.2], L: [0.9, 0.2, 0.2], rk: [-0.6, 0.7, 0.2] })], [1.05, rk({ yaw: 6.28, lean: 0.3, nod: 0.3 })], [1.6, rk({ yaw: 6.28 })]] },
  oops: { loop: 2, f: (t) => rk({ lean: 0.16, turn: 0.1 * Math.sin(t * PI), L: [0.3, 1, 0.25], eL: -2.1, R: [-0.25, -1, 0.1], eR: -0.25, rk: [0, -0.7, 0.7], look: 0.3 * Math.sin(t * PI * 2), nod: 0.3 }) },
  fist: { keys: [[0, rRDY], [0.3, rk({ L: [0.5, 0.2, 0.8], eL: -1.6, air: 0.08 })], [0.55, rk({ L: [0.6, -0.2, 0.7], eL: -1.6 })], [0.8, rk({ L: [0.5, 0.2, 0.8], eL: -1.6, air: 0.05 })], [1.2, rRDY]] },
  win: { loop: 1.2, f: (t) => { const s = Math.sin(t / 1.2 * PI * 2); return rk({ lean: -0.04, turn: 0.35 * s, side: 0.08 * s, air: 0.12 * Math.abs(s), R: [-0.3, 1, 0.1], eR: 0, L: [0.85, 0.3 + 0.4 * s, 0.2], eL: -1, rk: [0.2 * s, 0.95, 0.2] }); } },
  sad: { loop: 2.4, f: (t) => rk({ lean: 0.3, nod: 0.35, R: [-0.25, -1, 0.1], L: [0.25, -1, 0.1], eR: -0.1, eL: -0.1, rk: [0, -0.8, 0.6], look: 0.2 * Math.sin(t / 2.4 * PI * 2) }) },
  stand: { loop: 2.8, f: (t) => rk({ lean: 0.02, L: [0.6, -0.8, 0.1], eL: -0.2, R: [-0.5, -0.8, 0.2], eR: -1, turn: 0.06 * Math.sin(t / 2.8 * PI * 2), rk: [0.2, 0.95, 0.1] }) },
};
export function robAt(name, t) {
  let d = 0; if (/_[LR]$/.test(name)) { d = name.endsWith('L') ? 1 : -1; } const m = ROB[name] || ROB[bare(name)] || ROB.ready; if (m.f) return m.f(t % m.loop, d); const K = m.keys; let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++;
  const p = mixPose(K[i][1], K[i + 1][1], sm((t - K[i][0]) / (K[i + 1][0] - K[i][0]))); if (d > 0 && /reach/.test(name)) { p.roll = -p.roll; [p.armL, p.armR] = [[p.armR[0], -p.armR[1], -p.armR[2]], [p.armL[0], -p.armL[1], -p.armL[2]]]; p.rk = [p.rk[0] * -0.5, 0.5, 0.6]; } return p;
}
const rDur = (n) => { const m = ROB[n] || ROB[bare(n)] || ROB.ready; return m.loop || m.keys[m.keys.length - 1][0]; }, rHit = (n) => { const m = ROB[n] || ROB[bare(n)]; return m && m.hit ? m.keys[m.hit][0] : 0; };

// ---------- Rob: Blender C's model and clips (sports/models/rob2/, the same as in Penalties). His tennis moves are the keys above laid over his own ready stance, until rob-tennis.glb brings better
// ones (clips named tn_fore, tn_serve …: each one that is there takes the place of its keys)
const RKIND = { M_ToyShiny: 'shiny', M_ToyMetal: 'metal', M_Toy: 'plastic', M_ToyCloth: 'cloth', M_ToyGlow: 'glow' }, LOOP = { stand: 'idle', win: 'win', sad: 'sad', oops: 'oops' };
export async function makeRobot({ E, size = 1.72, low = false, gltf } = {}) {
  const DIR = '/sports/models/rob2/', [J, g, T] = await Promise.all([fetch(`${DIR}rob.json?v=1`).then((r) => r.json()), gltf.loadAsync(`${DIR}rob.glb?v=1`), ROBCLIPS ? gltf.loadAsync(`${DIR}rob-tennis.glb?v=1`).catch(() => null) : null]), root = new THREE.Group(), body = new THREE.Group(), S = size / J.size.head_top; root.name = 'robot'; root.add(body); body.add(g.scene); body.scale.setScalar(S); E.scene.add(root); const racket = makeRacket('robot'); E.scene.add(racket);
  // parts: three levels of detail and the faces
  const N = {}, L = [[], [], []], FACE = {}, mats = {}; g.scene.traverse((o) => { if (o.name) N[o.name] = o; }); const part = (o) => { for (let p = o; p && p !== root; p = p.parent) if (/^(Body|Screen|Hatch|Heart|Face)/.test(p.name)) return p.name; return ''; };
  g.scene.traverse((o) => { if (!o.isMesh) return; const n = part(o), f = /^Face_([a-z]+)/.exec(n), l = +(/_LOD(\d)/.exec(n) || [0, 0])[1], k = RKIND[o.material.name] || 'plastic'; o.material = mats[k] || (mats[k] = toyMaterial(k, { vertexColors: true, keep: 1, kick: 0.4 })); o.frustumCulled = false; o.receiveShadow = false; o.castShadow = /^Body/.test(n); if (f) { o.visible = false; (FACE[f[1]] = FACE[f[1]] || []).push(o); } else L[l].push(o); });
  let lod = -1, face = '', want = 'happy', blink = 2; const setLod = (k) => { if (k !== lod) { lod = k; L.forEach((a, i) => { for (const o of a) o.visible = i === k; }); } }, setFace = (f) => { if (f !== face && FACE[f]) { for (const k in FACE) for (const o of FACE[k]) o.visible = k === f; face = f; } }; setLod(0); setFace('happy');
  // the clips, read by hand
  const clips = {}; for (const [src, info] of [[g, J.clips], [T, null]]) if (src) for (const c of src.animations) clips[c.name] = { len: (info && info[c.name] && info[c.name].length) || c.duration, loop: !info || !info[c.name] || info[c.name].loop, tr: c.tracks.map((t) => { const [n, p] = t.name.split('.'); return { o: N[n], q: p === 'quaternion', p, f: t.createInterpolant() }; }).filter((t) => t.o && t.p !== 'scale') };
  const set = (n, t) => { const c = clips[n]; t = c.loop ? ((t % c.len) + c.len) % c.len : cl(t, 0, c.len - 1e-3); for (const r of c.tr) { const v = r.f.evaluate(t); if (r.q) r.o.quaternion.fromArray(v).normalize(); else r.o.position.fromArray(v); } };
  const bones = J.bones.map((n) => N[n]), was = bones.map((b) => ({ q: b.quaternion.clone(), p: b.position.clone() })), v = V(), h = V(), R = body.rotation, eu = new THREE.Euler(), q = new THREE.Quaternion(), turn = (b, x, y, z, o = 'XYZ') => { if (N[b]) N[b].quaternion.multiply(q.setFromEuler(eu.set(x, y, z, o))); }, put = (b, x, y, z, o = 'XYZ') => { if (N[b]) N[b].quaternion.setFromEuler(eu.set(x, y, z, o)); };
  const F = common({ root, racket, kind: 'rob', bones: N }, (n) => (clips['tn_' + n] ? clips['tn_' + n].len : rDur(n))); const clipOf = (n) => (clips['tn_' + n] ? 'tn_' + n : LOOP[n] && clips[LOOP[n]] ? LOOP[n] : '');
  Object.assign(F, { setKit() {}, face(k) { want = k; },
    // name at second t: a whole clip, or his ready stance with the key pose laid over it; everything glides there with speed k
    pose(name, t, k, dt) {
      const a = k === Infinity ? 1 : 1 - Math.exp(-k * dt), c = clipOf(name); let p = null; if (c) set(c, t); else { p = robAt(name, t); set('ready', E.T || 0); const [ln, tw, sd] = p.body, step = /side|run/.test(name) ? Math.sin(t / 0.5 * PI * 2) : 0; turn('Spine', (ln - 0.12) * 0.5, tw * 0.45, sd * 0.5); turn('Chest', (ln - 0.12) * 0.5, tw * 0.55, sd * 0.5); turn('Head', p.head[0] + 0.07, p.head[1], p.head[2]);
        put('ArmR', ...p.armR, 'ZXY'); put('ForeR', ...p.elbowR); put('ArmL', ...p.armL, 'ZXY'); put('ForeL', ...p.elbowL); put('HandR', 0, 0, 0); put('FingersR', -1.35, 0, 0); put('TipsR', -1.2, 0, 0); put('HandL', 0, 0.5, 0); put('FingersL', -0.5, 0, 0); if (step) { turn('ThighL', -0.25 * Math.max(0, step), 0, 0.2 * step); turn('ThighR', -0.25 * Math.max(0, -step), 0, 0.2 * step); turn('ShinL', 0.4 * Math.max(0, step), 0, 0); turn('ShinR', 0.4 * Math.max(0, -step), 0, 0); } const op = p.legL[2] - 0.2; if (op > 0.05) { turn('ThighL', 0, 0, op); turn('ThighR', 0, 0, -op); } }
      bones.forEach((b, i) => { const w = was[i]; if (a < 1) { b.quaternion.copy(w.q.slerp(b.quaternion, a)); b.position.copy(w.p.lerp(b.position, a)); } w.q.copy(b.quaternion); w.p.copy(b.position); });
      const o = p || { air: 0, yaw: 0, roll: 0, rk: /win/.test(name) ? [0.1, 0.95, 0.2] : /idle|stand/.test(name) ? [-0.25, 0.6, 0.75] : [0, -0.6, 0.8] }; F.air += ((o.air || 0) - F.air) * a; body.position.y = F.air; let d = (o.yaw || 0) - R.y; d = Math.atan2(Math.sin(d), Math.cos(d)); R.y += d * a; R.z += ((o.roll || 0) - R.z) * a; root.updateMatrixWorld(true);
      const rr = N.RacketR; if (c && rr && /^tn_/.test(c)) { rr.getWorldPosition(racket.position); rr.getWorldQuaternion(racket.quaternion); racket.scale.setScalar(1.12 * racket.userData.k); racket.visible = root.visible; } else { F.rk.lerp(v.set(...o.rk).normalize(), a).normalize(); N.HandR.localToWorld(h.set(...J.hand.palm)); hold(racket, h, F.rk, body, root, 1.12); } },
    update(dt) { F.tick(dt); const n = F.name || F.base, m = ROB[n]; F.pose(n, F.name ? F.t : m && m.hold ? Math.min(F.bt, rDur(n)) : F.bt, F.name ? 26 : 11, dt); const f = /oops|sad|miss/.test(n) ? (/miss/.test(n) ? 'surprise' : 'sad') : /win|fist/.test(n) ? 'laugh' : /ready|side|aim|fore|back|serve|reach/.test(n) ? 'focus' : want; blink -= dt; if (blink < -0.12) blink = 2 + 2.4 * Math.random(); setFace(blink < 0 && (f === 'happy' || f === 'focus') ? 'blink' : f);
      root.getWorldPosition(v); const tall = size / (2 * v.distanceTo(E.camera.position) * Math.tan(E.camera.fov * PI / 360)); setLod(tall > (low ? 0.34 : 0.24) ? 0 : tall > 0.05 ? 1 : 2); }, aimAt() {},
    head(o) { return N.Head.getWorldPosition(o); }, hand(o) { return N.HandL.localToWorld(o.set(...J.hand.palm)); } });
  for (const n of ['fore', 'back', 'serve', 'reach_R', 'reach_L']) { const t = clips['tn_' + n] && T && T.userData && T.userData.hits ? T.userData.hits[n] : rHit(n); F.pose(n, t, Infinity, 0); F.hits[n] = { t, p: F.sweet(V()).sub(root.position) }; } F.pose('ready', 0, Infinity, 0); return F;
}
const ROBCLIPS = false;   // (true as soon as Blender C's rob-tennis.glb is in sports/models/rob2/)
