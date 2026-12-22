// PENALTY STAR, the new look: how Foxino and Rob move (23 Dec 2026, C2).
// Every movement has a name and a time in seconds: F.do('kick', t), R.do('dive_high_L', t). Today they are made of key poses on today's joints; when a clip of the same name
// comes in a GLB (Blender A or E for Foxino, Blender C for Rob) it takes the pose's place and nothing else changes. "L" = to HIS left (his own +x).
// The body never floats and never sinks: after each pose the lowest point of him (foot, knee, hip, hand, head) is put on the grass; in the air he follows `air`.
import * as THREE from './lib/three.module.min.js';
import { blankPose, POSES } from './foxino.js';
import { RPOSES, ROB_BODY_Y } from './rob.js?v=2';
import { toyMaterial } from '/sports/toy/toykit.js?v=3';

export const HIT = { kick: 0.26, chip: 0.30, rkick: 0.24, high: 0.40, low: 0.36, mid: 0.36 };   // seconds into the movement: the foot or the hand meets the ball
const V = THREE.Vector3, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
const _q = new THREE.Quaternion(), _e = new THREE.Euler(), DOWN = new V(0, -1, 0), _d = new V();
// an arm that hangs down, turned so that it points along (x, y, z)
const aim = (x, y, z) => { _d.set(x, y, z).normalize(); _q.setFromUnitVectors(DOWN, _d); _e.setFromQuaternion(_q, 'ZXY'); return [_e.x, _e.y, _e.z]; };
const mk = (o) => { const p = blankPose(); for (const k in o) p[k] = o[k]; return p; };
const SWAP = { armL: 'armR', armR: 'armL', elbowL: 'elbowR', elbowR: 'elbowL', legL: 'legR', legR: 'legL', kneeL: 'kneeR', kneeR: 'kneeL', ankleL: 'ankleR', ankleR: 'ankleL', footL: 'footR', footR: 'footL', gloveL: 'gloveR', gloveR: 'gloveL' };
const mirror = (P) => { const o = {}; for (const k in P) { const v = P[k]; o[SWAP[k] || k] = Array.isArray(v) ? [v[0], -v[1], -v[2]] : v; } return o; };
// key poses [[seconds, pose], …], run through on a smooth curve
function keys(K, t) { const n = K.length; if (t <= K[0][0]) return K[0][1]; if (t >= K[n - 1][0]) return K[n - 1][1]; let i = 0; while (t > K[i + 1][0]) i++;
  const [t1, A] = K[i], [t2, B] = K[i + 1], [t0, P] = K[Math.max(0, i - 1)], [t3, N] = K[Math.min(n - 1, i + 2)], u = (t - t1) / (t2 - t1), h = t2 - t1, u2 = u * u, u3 = u2 * u, a = 2 * u3 - 3 * u2 + 1, b = u3 - 2 * u2 + u, c = -2 * u3 + 3 * u2, d = u3 - u2, o = {};
  const f = (p, x, y, q) => { const m1 = i ? (y - p) / (t2 - t0) * h : 0, m2 = i + 2 < n ? (q - x) / (t3 - t1) * h : 0; return a * x + b * m1 + c * y + d * m2; };
  for (const k in A) { const x = A[k], y = B[k]; o[k] = Array.isArray(x) ? [0, 1, 2].map((j) => f(P[k][j], x[j], y[j], N[k][j])) : f(P[k], x, y, N[k]); } return o; }

// ================================================= FOXINO =================================================
const KREADY = { hips: [0, 0, 0], spine: [0.42, 0, 0], neck: [-0.1, 0, 0], head: [-0.32, 0, 0], armL: aim(0.75, -0.62, 0.4), armR: aim(-0.75, -0.62, 0.4), elbowL: [-0.95, 0, 0], elbowR: [-0.95, 0, 0], legL: [-0.55, 0, 0.42], legR: [-0.55, 0, -0.42], kneeL: [0.95, 0, 0], kneeR: [0.95, 0, 0], ankleL: [-0.4, 0, -0.42], ankleR: [-0.4, 0, 0.42] };
const KICK = [
  [0.00, mk({ hips: [0, -0.15, 0], spine: [0.12, 0.35, 0.12], head: [0.18, -0.1, 0], legL: [-0.75, 0, 0.06], kneeL: [0.3, 0, 0], ankleL: [0.1, 0, 0], legR: [0.55, 0, -0.06], kneeR: [1.25, 0, 0], ankleR: [0.4, 0, 0], armL: [-0.5, 0, 1.35], elbowL: [-0.5, 0, 0], armR: [0.6, 0, -0.8], elbowR: [-0.7, 0, 0] })],
  [0.13, mk({ hips: [0, -0.55, 0], spine: [-0.12, 0.6, 0.22], head: [0.32, -0.1, 0], legL: [-0.32, 0, 0.12], kneeL: [0.42, 0, 0], ankleL: [-0.1, 0, 0], legR: [1.05, 0, -0.12], kneeR: [1.85, 0, 0], ankleR: [0.6, 0, 0], armL: [-0.9, 0, 1.5], elbowL: [-0.3, 0, 0], armR: [0.95, 0, -0.75], elbowR: [-0.7, 0, 0] })],
  [0.26, mk({ hips: [0, 0.3, 0], spine: [0.32, -0.3, -0.05], head: [0.2, 0.05, 0], legL: [0.06, 0, 0.14], kneeL: [0.36, 0, 0], ankleL: [-0.32, 0, 0], legR: [-0.62, 0, -0.08], kneeR: [0.14, 0, 0], ankleR: [0.55, 0, 0], armL: [0.35, 0, 1.2], elbowL: [-0.35, 0, 0], armR: [-0.7, 0, -1.0], elbowR: [-0.6, 0, 0] })],
  [0.42, mk({ hips: [0, 0.6, 0], spine: [0.2, -0.65, -0.12], head: [-0.05, 0.15, 0], legL: [0.26, 0, 0.1], kneeL: [0.12, 0, 0], ankleL: [0.45, 0, 0], legR: [-1.95, 0, 0.05], kneeR: [0.1, 0, 0], ankleR: [0.5, 0, 0], armL: [0.8, 0, 1.5], elbowL: [-0.3, 0, 0], armR: [-1.35, 0, -0.5], elbowR: [-0.4, 0, 0] })],
  [0.66, mk({ hips: [0, 0.2, 0], spine: [0.38, -0.25, 0], head: [-0.25, 0.05, 0], legL: [-0.3, 0, 0.1], kneeL: [0.7, 0, 0], ankleL: [-0.35, 0, 0], legR: [-0.85, 0, -0.05], kneeR: [1.0, 0, 0], ankleR: [0.2, 0, 0], armL: [0.2, 0, 1.0], elbowL: [-0.7, 0, 0], armR: [-0.5, 0, -0.9], elbowR: [-0.8, 0, 0] })],
  [1.00, mk({ spine: [0.2, 0, 0], head: [-0.2, 0, 0], legL: [-0.2, 0, 0.08], kneeL: [0.4, 0, 0], ankleL: [-0.2, 0, 0], legR: [0.1, 0, -0.08], kneeR: [0.4, 0, 0], ankleR: [-0.1, 0, 0], armL: [-0.1, 0, 0.4], elbowL: [-0.8, 0, 0], armR: [-0.1, 0, -0.4], elbowR: [-0.8, 0, 0] })]];
// full stretch to his left: for a high ball the upper hand leads (his right one), for a low one the lower
const CROUCH = mk({ spine: [0.5, 0, 0.35], head: [-0.4, 0, 0.1], armL: aim(0.8, 0.2, 0.6), armR: aim(0.1, -0.6, 0.8), elbowL: [-0.6, 0, 0], elbowR: [-0.8, 0, 0], legL: [-0.8, 0, 0.5], kneeL: [1.35, 0, 0], ankleL: [-0.5, 0, -0.3], legR: [-0.3, 0, -0.6], kneeR: [0.7, 0, 0], ankleR: [-0.4, 0, 0.5] });
const FLYH = mk({ spine: [-0.14, 0, -0.1], head: [-0.15, -0.2, 0.12], armR: aim(-0.42, 0.9, 0.16), elbowR: [0, 0, 0], armL: aim(0.6, 0.55, 0.5), elbowL: [-0.35, 0, 0], legL: [-0.75, 0, 0.12], kneeL: [1.25, 0, 0], ankleL: [0.5, 0, 0], legR: [0.18, 0, -0.16], kneeR: [0.1, 0, 0], ankleR: [0.7, 0, 0] });
const FLYL = mk({ spine: [-0.05, 0, 0.1], head: [-0.15, 0.1, -0.1], armL: aim(0.42, 0.9, 0.2), elbowL: [0, 0, 0], armR: aim(-0.3, 0.6, 0.75), elbowR: [-0.3, 0, 0], legL: [0.1, 0, 0.12], kneeL: [0.25, 0, 0], ankleL: [0.7, 0, 0], legR: [-0.35, 0, -0.3], kneeR: [0.75, 0, 0], ankleR: [0.5, 0, 0] });
const LIEW = mk({ spine: [0.2, 0, 0], head: [-0.1, -0.3, 0.1], armL: aim(0.3, 0.75, 0.6), armR: aim(-0.25, 0.6, 0.8), elbowL: [-0.5, 0, 0], elbowR: [-0.5, 0, 0], legL: [-0.5, 0, 0.1], kneeL: [0.9, 0, 0], ankleL: [0.4, 0, 0], legR: [-0.1, 0, -0.1], kneeR: [0.4, 0, 0], ankleR: [0.4, 0, 0] });
const LIEB = mk({ spine: [0.15, 0, 0], head: [0.1, -0.7, 0.2], armL: aim(0.5, 0.75, 0.3), armR: aim(-0.35, -0.5, 0.8), elbowL: [-0.3, 0, 0], elbowR: [-0.9, 0, 0], legL: [-0.2, 0, 0.1], kneeL: [0.5, 0, 0], ankleL: [0.4, 0, 0], legR: [0.1, 0, -0.15], kneeR: [0.5, 0, 0], ankleR: [0.4, 0, 0] });
const KNEEL = mk({ spine: [0.35, 0, 0], head: [-0.4, 0, 0], armL: aim(0.35, -0.3, 0.9), armR: aim(-0.35, -0.3, 0.9), elbowL: [-1.1, 0, 0.2], elbowR: [-1.1, 0, -0.2], legL: [-1.35, 0, 0.2], kneeL: [1.5, 0, 0], ankleL: [-0.15, 0, 0], legR: [0.05, 0, -0.16], kneeR: [1.65, 0, 0], ankleR: [0.7, 0, 0] });
// the ball held high in both gloves
const HOLD = (t) => { const b = Math.sin(t * 8.5); return mk({ spine: [-0.16, 0.12 * Math.sin(t * 3), 0], head: [-0.3, 0, 0.05 * b], armL: aim(0.66, 0.86, 0.4), armR: aim(-0.66, 0.86, 0.4), elbowL: [-0.25 - 0.12 * b, 0, 0], elbowR: [-0.25 - 0.12 * b, 0, 0], legL: [-0.12, 0, 0.16], kneeL: [0.3 + 0.15 * b, 0, 0], ankleL: [-0.15, 0, -0.1], legR: [-0.12, 0, -0.16], kneeR: [0.3 + 0.15 * b, 0, 0], ankleR: [-0.15, 0, 0.1] }); };
const SLIDE = (t) => { const w = Math.sin(t * 7); return mk({ spine: [-0.36, 0, 0.04 * w], neck: [0, 0, 0], head: [-0.1, 0.1 * Math.sin(t * 3), 0], armL: aim(0.92, 0.45 + 0.1 * w, -0.15), armR: aim(-0.92, 0.45 - 0.1 * w, -0.15), elbowL: [-0.35, 0, 0], elbowR: [-0.35, 0, 0], legL: [-0.12, 0, 0.32], legR: [-0.12, 0, -0.32], kneeL: [1.72, 0, 0], kneeR: [1.72, 0, 0], ankleL: [0.85, 0, 0], ankleR: [0.85, 0, 0] }); };
const SIT = (t) => mk({ spine: [0.3, 0.1 * Math.sin(t * 1.3), 0], head: [-0.05 + 0.1 * Math.sin(t * 2), 0.35 * Math.sin(t * 6) * Math.exp(-t * 1.1), 0], armL: aim(0.55, -0.8, -0.35), armR: aim(-0.55, -0.8, -0.35), elbowL: [-0.15, 0, 0], elbowR: [-0.15, 0, 0], legL: [-1.5, 0, 0.3], legR: [-1.42, 0, -0.32], kneeL: [0.35, 0, 0], kneeR: [0.2, 0, 0], ankleL: [-0.3, 0, 0], ankleR: [-0.3, 0, 0] });
const FXP = {
  idle: (t) => { const p = POSES.stand(t), w = Math.sin(t * 0.9); p.hips = [0, 0, 0.05 * w]; p.spine = [0.05, 0.05 * w, -0.05 * w]; p.legL[2] = 0.1; p.legR[2] = -0.1; return p; },
  // he waits for the whistle: small steps on his toes, shakes his arms loose, looks up at the goal
  ready: (t) => { const s = Math.sin(t * 6.2), c = Math.abs(s); return mk({ spine: [0.2, 0.05 * s, 0], head: [-0.2, 0.12 * Math.sin(t * 1.1), 0], armL: [-0.1 + 0.12 * s, 0, 0.3 + 0.08 * c], armR: [-0.1 - 0.12 * s, 0, -0.3 - 0.08 * c], elbowL: [-1.05 + 0.2 * s, 0, 0], elbowR: [-1.05 - 0.2 * s, 0, 0], legL: [-0.18 - 0.22 * Math.max(0, s), 0, 0.1], kneeL: [0.3 + 0.5 * Math.max(0, s), 0, 0], ankleL: [-0.1 + 0.3 * Math.max(0, s), 0, 0], legR: [-0.18 - 0.22 * Math.max(0, -s), 0, -0.1], kneeR: [0.3 + 0.5 * Math.max(0, -s), 0, 0], ankleR: [-0.1 + 0.3 * Math.max(0, -s), 0, 0] }); },
  // t = the phase of the stride in radians
  run: (ph) => { const s = Math.sin(ph), L = Math.max(0, -Math.sin(ph - 0.9)), R = Math.max(0, Math.sin(ph - 0.9)); return mk({ hips: [0, -0.2 * s, 0], spine: [0.34, 0.3 * s, 0], head: [-0.26, -0.12 * s, 0], legL: [-0.15 - 0.95 * s, 0, 0.03], legR: [-0.15 + 0.95 * s, 0, -0.03], kneeL: [0.3 + 1.35 * L, 0, 0], kneeR: [0.3 + 1.35 * R, 0, 0], ankleL: [0.15 + 0.35 * L, 0, 0], ankleR: [0.15 + 0.35 * R, 0, 0], armL: [0.95 * s, 0, 0.26], armR: [-0.95 * s, 0, -0.26], elbowL: [-1.45, 0, 0], elbowR: [-1.45, 0, 0] }); },
  kick: (t) => keys(KICK, t), chip: (t) => keys(KICK, t < 0.3 ? t * 0.26 / 0.3 : 0.26 + (t - 0.3) * 0.5),
  k_ready: (t) => { const b = Math.abs(Math.sin(t * 5)); const p = mk(KREADY); p.kneeL = [0.95 - 0.25 * b, 0, 0]; p.kneeR = [0.95 - 0.25 * b, 0, 0]; p.ankleL = [-0.4 + 0.3 * b, 0, -0.42]; p.ankleR = [-0.4 + 0.3 * b, 0, 0.42]; p.armL = aim(0.75, -0.5 + 0.12 * b, 0.45); p.armR = aim(-0.75, -0.5 + 0.12 * b, 0.45); return p; },
  k_dive_high_L: (t) => keys([[0, mk(KREADY)], [0.14, CROUCH], [0.36, FLYH], [0.62, FLYH], [0.86, LIEW], [1.3, LIEW]], t), k_dive_low_L: (t) => keys([[0, mk(KREADY)], [0.12, CROUCH], [0.32, FLYL], [0.52, FLYL], [0.72, LIEW], [1.3, LIEW]], t),
  k_miss_L: (t) => keys([[0, mk(KREADY)], [0.14, CROUCH], [0.36, FLYH], [0.62, FLYH], [0.9, LIEB], [2.2, LIEB]], t),
  k_up: (t) => keys([[0, LIEW], [0.22, KNEEL], [0.46, mk(KREADY)], [0.62, HOLD(0)]], t), hold: HOLD,
  c_slide: SLIDE, c_jump: (t) => { const u = (t % 0.72) / 0.72, h = u < 0.72 ? Math.sin(Math.PI * u / 0.72) : 0, l = 1 - h, n = Math.floor(t / 0.72) % 2 ? -1 : 1, a = aim(-0.62, 0.8, 0.1), b = aim(0.8, -0.35, 0.35); const p = mk({ spine: [-0.12 * h, 0.35 * n * h, 0], head: [-0.25, 0, 0], armR: a, elbowR: [-0.15 - 0.45 * l, 0, 0], armL: b, elbowL: [-1.35, 0, 0], legL: [-0.55 * h - 0.2 * l, 0, 0.12], kneeL: [1.3 * h + 0.45 * l, 0, 0], ankleL: [0.5 * h - 0.2 * l, 0, 0], legR: [0.25 * h - 0.2 * l, 0, -0.12], kneeR: [0.5 * h + 0.45 * l, 0, 0], ankleR: [0.6 * h - 0.2 * l, 0, 0] }); return n > 0 ? p : mirror(p); },
  // arms out like a plane, leaning into the curve: t = the phase of the stride
  c_plane: (ph) => { const p = FXP.run(ph); p.spine = [0.3, 0, 0.18 * Math.sin(ph * 0.3)]; p.armL = aim(1, 0.12 + 0.12 * Math.sin(ph * 0.5), 0); p.armR = aim(-1, 0.12 - 0.12 * Math.sin(ph * 0.5), 0); p.elbowL = p.elbowR = [0, 0, 0]; return p; },
  c_dance: (t) => { const s = Math.sin(t * 7.6), c = Math.cos(t * 7.6); return mk({ hips: [0, 0.2 * s, 0.16 * s], spine: [0.08, -0.3 * s, -0.2 * s], head: [-0.12, 0.2 * s, 0.12 * s], armL: aim(0.75 * s + 0.1, -0.75, 0.45 * c + 0.15), armR: aim(0.75 * s - 0.1, -0.75, 0.45 * c + 0.15), elbowL: [-0.3, 0, 0], elbowR: [-0.3, 0, 0], legL: [-0.3 - 0.12 * s, 0, 0.2], legR: [-0.3 + 0.12 * s, 0, -0.2], kneeL: [0.6 + 0.2 * s, 0, 0], kneeR: [0.6 - 0.2 * s, 0, 0], ankleL: [-0.3, 0, -0.15], ankleR: [-0.3, 0, 0.15] }); },
  s_head: (t) => { const p = POSES.sad(t); p.legL[2] = 0.12; p.legR[2] = -0.12; return p; }, s_sit: SIT, wave: (t) => POSES.wave(t),
  // the kick that hits nothing: the leg flies up, both feet leave the grass, he sits down
  whiff: (t) => { const K = KICK.slice(0, 3).map(([a, p]) => [a, p]); return keys([...K, [0.42, mk({ spine: [-0.5, 0, 0], head: [0.2, 0, 0], armL: aim(0.9, 0.6, 0.1), armR: aim(-0.9, 0.6, 0.1), elbowL: [-0.2, 0, 0], elbowR: [-0.2, 0, 0], legL: [-1.2, 0, 0.2], kneeL: [0.3, 0, 0], legR: [-2.0, 0, -0.1], kneeR: [0.1, 0, 0] })], [0.72, SIT(0)], [3, SIT(2.3)]], t); },
  juggle: (t) => POSES.juggle((t / 0.66) % 1, Math.floor(t / 0.66) % 2 ? 1 : -1, t),
};
for (const k of ['k_dive_high', 'k_dive_low', 'k_miss']) FXP[k + '_R'] = (t) => mirror(FXP[k + '_L'](t));

function gloves(bones) {   // his keeper gloves: only while he stands in goal
  const L = []; for (const side of ['Left', 'Right']) { const g = new THREE.Group(), M = toyMaterial('plastic', { color: 0xff8a1c, keep: 1 }), W = toyMaterial('plastic', { color: 0xfff6e6, keep: 1 }), T = toyMaterial('plastic', { color: 0x19c9be, keep: 1 }), add = (geo, m, x, y, z, sx = 1, sy = 1, sz = 1, rz = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.scale.set(sx, sy, sz); o.rotation.z = rz; o.castShadow = true; g.add(o); };
    const S = new THREE.SphereGeometry(1, 14, 10), C = new THREE.CapsuleGeometry(0.024, 0.055, 3, 8), s = side === 'Left' ? 1 : -1; add(S, M, 0, 0.075, 0, 0.082, 0.088, 0.05); add(S, W, 0, 0.075, 0.018, 0.062, 0.068, 0.036); for (let i = 0; i < 4; i++) add(C, M, -0.054 + i * 0.036, 0.165 + (i === 1 || i === 2 ? 0.012 : 0), 0); add(C, M, -0.085 * s, 0.075, 0.02, 1, 1, 1, 0.7 * s); add(new THREE.CylinderGeometry(0.056, 0.062, 0.06, 16), W, 0, 0, 0); add(new THREE.TorusGeometry(0.06, 0.013, 6, 18).rotateX(Math.PI / 2), T, 0, 0.012, 0);
    g.visible = false; bones[side + 'Hand'].add(g); L.push(g); } return L; }

export function makeFoxActor(fox, s) {
  const B = fox.bones, w = new V(), a = new V(), b = new V(), head = new V(0, 0.27, 0.02), PT = [['LeftToeBase', 0.05], ['RightToeBase', 0.05], ['LeftFoot', 0.075], ['RightFoot', 0.075], ['LeftLeg', 0.065], ['RightLeg', 0.065], ['Hips', 0.15], ['LeftHand', 0.06], ['RightHand', 0.06], ['LeftForeArm', 0.05], ['RightForeArm', 0.05], ['Spine2', 0.16]];
  const G = gloves(B); // the bones are scaled: the gloves are built in metres
  fox.root.position.set(0, 0, 0); fox.root.rotation.set(0, 0, 0); fox.apply(blankPose(), Infinity, 0); fox.root.updateMatrixWorld(true);
  for (const [i, side] of ['Left', 'Right'].entries()) { const h = B[side + 'Hand'], k = 1 / h.getWorldScale(w).x; h.getWorldPosition(a); B[side + 'ForeArm'].getWorldPosition(b); G[i].scale.setScalar(k); const dir = a.clone().sub(b).normalize(), q = new THREE.Quaternion().setFromUnitVectors(new V(0, 1, 0), dir); G[i].quaternion.copy(h.getWorldQuaternion(new THREE.Quaternion()).invert()).multiply(q); }
  const F = { root: fox.root, fox, s, name: '', t: 0, ground: 0, keeper(on) { for (const g of G) g.visible = !!on; F.gk = !!on; },
    // name, seconds, how fast he takes the pose (Infinity = at once), dt; air = how high the feet are when he flies (null = he stands on whatever is lowest)
    do(name, t, k, dt, air = null) { const f = FXP[name] || FXP.idle; F.name = name; F.t = t; fox.apply(f(t), k, dt); F.settle(air); },
    settle(air = null) { const r = fox.root; r.position.y = 0; r.updateMatrixWorld(true); let need = -9; for (const [n, rad] of PT) { const p = B[n].getWorldPosition(w); need = Math.max(need, rad - p.y); } B.Head.getWorldPosition(a); B.HeadTop_End.getWorldPosition(b); need = Math.max(need, 0.27 - mix(a.y, b.y, 1.15)); F.ground = need; r.position.y = air == null ? need : Math.max(air, need); r.updateMatrixWorld(true); },
    // where a ball sits in his hand: 'L', 'R' or 'both'
    hand(side, out = new V()) { const one = (n, o) => { B[n + 'Hand'].getWorldPosition(o); B[n + 'ForeArm'].getWorldPosition(w); w.subVectors(o, w).normalize(); return o.addScaledVector(w, 0.27); }; if (side === 'both') { one('Left', a); one('Right', b); return out.copy(a).add(b).multiplyScalar(0.5); } return one(side === 'L' ? 'Left' : 'Right', out); },
    foot(side, out = new V()) { return B[(side === 'L' ? 'Left' : 'Right') + 'ToeBase'].getWorldPosition(out); }, headAt(out = new V()) { B.Head.getWorldPosition(a); B.HeadTop_End.getWorldPosition(b); return out.lerpVectors(a, b, 1.1); } };
  return F;
}

// ================================================= ROB, today's body =================================================
const RK = (o) => { const p = RPOSES.ready(0); for (const k in p) if (Array.isArray(p[k])) p[k] = [0, 0, 0]; for (const k in o) p[k] = o[k]; return p; };
const RSET = RK({ body: [0.16, 0, 0], head: [-0.16, 0, 0], armL: aim(0.8, -0.5, 0.45), armR: aim(-0.8, -0.5, 0.45), elbowL: [-0.75, 0, 0], elbowR: [-0.75, 0, 0], gloveL: [0.5, 0, -0.3], gloveR: [0.5, 0, 0.3], legL: [-0.2, 0, 0.26], legR: [-0.2, 0, -0.26], footL: [0.2, 0, -0.26], footR: [0.2, 0, 0.26] });
const RFLYH = RK({ body: [-0.1, 0, 0], head: [-0.15, 0, 0.1], armR: aim(-0.3, 1, 0.12), elbowR: [0, 0, 0], armL: aim(0.85, 0.35, 0.4), elbowL: [-0.4, 0, 0], legL: [-0.5, 0, 0.3], legR: [0.3, 0, -0.2], footL: [0.5, 0, 0], footR: [0.6, 0, 0] }), RFLYL = RK({ body: [0, 0, 0], head: [-0.1, 0, -0.1], armL: aim(0.3, 1, 0.2), elbowL: [0, 0, 0], armR: aim(-0.5, 0.7, 0.6), elbowR: [-0.3, 0, 0], legL: [0.15, 0, 0.2], legR: [-0.35, 0, -0.4], footL: [0.5, 0, 0], footR: [0.4, 0, 0] });
const RLIE = RK({ head: [-0.1, -0.3, 0], armL: aim(0.4, 0.8, 0.5), armR: aim(-0.4, 0.4, 0.8), legL: [-0.2, 0, 0.25], legR: [0.1, 0, -0.15], footL: [0.3, 0, 0], footR: [0.3, 0, 0] });
const ROBP = {
  idle: [(t) => RPOSES.ready(t * 0.7)], ready: [(t) => { const b = Math.abs(Math.sin(t * 5)), p = RK(RSET); p.body = [0.16 + 0.05 * b, 0, 0]; p.armL = aim(0.8, -0.5 + 0.2 * b, 0.45); p.armR = aim(-0.8, -0.5 + 0.2 * b, 0.45); return p; }, (t) => ({ y: 0.05 * Math.abs(Math.sin(t * 5)) })],
  dive_high_L: [(t) => keys([[0, RSET], [0.13, RSET], [0.36, RFLYH], [0.7, RFLYH], [0.95, RLIE], [1.4, RLIE], [1.9, RSET]], t), (t) => roll(t, 0.40, 1.02, 0.3)], dive_low_L: [(t) => keys([[0, RSET], [0.1, RSET], [0.32, RFLYL], [0.6, RFLYL], [0.85, RLIE], [1.3, RLIE], [1.7, RSET]], t), (t) => roll(t, 0.36, 1.32, 0)],
  miss_L: [(t) => keys([[0, RSET], [0.13, RSET], [0.36, RFLYH], [0.7, RFLYH], [0.95, RLIE], [2, RLIE]], t), (t) => roll(t, 0.40, 1.2, 0.2, 9)], jump_mid: [() => RFLYH, (t) => ({ y: Math.sin(cl(t / 0.8) * Math.PI) * 0.5 })], catch_mid: [() => RPOSES.scoop(), () => ({ y: -0.05 })],
  hold: [(t) => RPOSES.hold(t), (t) => ({ y: 0.07 * Math.abs(Math.sin(t * 8)) })], oops: [(t) => RPOSES.oops(t)], wave: [(t) => RPOSES.wave(t)], sad: [(t) => RPOSES.oops(t + 1)], tease: [(t) => RPOSES.wave(t)],
  run: [(ph) => { const s = Math.sin(ph), p = RK({ body: [0.2, 0.2 * s, 0], head: [-0.15, -0.15 * s, 0], legL: [-0.85 * s, 0, 0.06], legR: [0.85 * s, 0, -0.06], footL: [0.3 * Math.max(0, -s), 0, 0], footR: [0.3 * Math.max(0, s), 0, 0], armL: [0.9 * s, 0, 0.35], armR: [-0.9 * s, 0, -0.35], elbowL: [-1.1, 0, 0], elbowR: [-1.1, 0, 0] }); return p; }, (ph) => ({ y: 0.09 * Math.abs(Math.cos(ph)) })],
  kick_R: [(t) => keys([[0, RK({ body: [0.05, 0.4, 0.1], legL: [-0.6, 0, 0.06], legR: [0.6, 0, -0.06], armL: [-0.5, 0, 1.3], armR: [0.7, 0, -0.8] })], [0.12, RK({ body: [-0.1, 0.6, 0.15], legL: [-0.2, 0, 0.1], legR: [1.15, 0, -0.1], footR: [0.5, 0, 0], armL: [-0.9, 0, 1.5], armR: [0.9, 0, -0.8] })], [0.24, RK({ body: [0.25, -0.2, 0], legL: [0.05, 0, 0.1], legR: [-0.7, 0, -0.08], footR: [0.3, 0, 0], armL: [0.3, 0, 1.2], armR: [-0.6, 0, -1] })], [0.42, RK({ body: [0.1, -0.6, -0.1], legL: [0.2, 0, 0.1], legR: [-1.5, 0, 0], footR: [0.3, 0, 0], armL: [0.8, 0, 1.4], armR: [-1.2, 0, -0.6] })], [0.8, RSET]], t), (t) => ({ y: t > 0.3 && t < 0.62 ? 0.08 * Math.sin((t - 0.3) / 0.32 * Math.PI) : 0 })],
  win: [(t) => { const s = Math.sin(t * 7.4), c = Math.sin(t * 3.7); return RK({ body: [0, 0.35 * c, 0.14 * s], head: [-0.1, -0.35 * c, -0.14 * s], armL: aim(0.9, 0.55 * s, 0.25), armR: aim(-0.9, -0.55 * s, 0.25), elbowL: [0, 0, 0.9 * Math.max(0, s)], elbowR: [0, 0, 0.9 * Math.min(0, s)], legL: [0, 0, 0.16 - 0.14 * s], legR: [0, 0, -0.16 - 0.14 * s] }); }, (t) => ({ y: 0.06 * Math.abs(Math.sin(t * 7.4)) })],
};
function roll(t, hit, th, up, back = 1.35) { const e = sm(t / hit), d = sm((t - hit) / 0.42), u = sm((t - back) / 0.45), r = mix(mix(0, th, e), 1.62, d) * (1 - u); return { roll: -r, y: up * Math.sin(Math.PI * cl(t / (hit * 2.1))) }; }
for (const k of ['dive_high', 'dive_low', 'miss']) { const [p, m] = ROBP[k + '_L']; ROBP[k + '_R'] = [(t) => mirror(p(t)), (t) => { const o = m(t); return { ...o, roll: -(o.roll || 0) }; }]; }

export function makeRobActor(rob, s) {
  const w = new V(), a = new V(), b = new V(), J = rob.J, k0 = s * rob.body.scale.x, PT = [[J.body, 0, 0, 0, 0.42], [J.head, 0, 0, 0, 0.29], [J.gloveL, 0, -0.1, 0, 0.1], [J.gloveR, 0, -0.1, 0, 0.1], [J.footL, 0, -0.02, 0.05, 0.08], [J.footR, 0, -0.02, 0.05, 0.08], [J.footL, 0, -0.02, 0.17, 0.05], [J.footR, 0, -0.02, 0.17, 0.05]];
  const R = { root: rob.root, rob, s, name: '', t: 0, face: (f) => rob.face(f),
    do(name, t, k, dt, air = null) { const [f, m] = ROBP[name] || ROBP.idle, o = m ? m(t) : {}; R.name = name; R.t = t; rob.apply(f(t), k, dt); rob.dive.position.set(0, ROB_BODY_Y, 0); const z = o.roll || 0, a1 = k === Infinity ? 1 : 1 - Math.exp(-k * dt); rob.dive.rotation.z += (z - rob.dive.rotation.z) * a1; R.settle(air == null && !o.roll ? null : air || 0, air == null ? o.y || 0 : 0); },
    settle(air = null, hop = 0) { const r = rob.root; r.position.y = 0; r.updateMatrixWorld(true); let need = -9; for (const [g, x, y, z, rad] of PT) { g.localToWorld(w.set(x, y, z)); need = Math.max(need, rad * k0 - w.y); } r.position.y = air == null ? need + hop : Math.max(air + hop, need); r.updateMatrixWorld(true); },
    hand(side, out = new V()) { const one = (g, o) => g.localToWorld(o.set(0, -0.2, 0.05)); if (side === 'both') { one(J.gloveL, a); one(J.gloveR, b); return out.copy(a).add(b).multiplyScalar(0.5); } return one(side === 'L' ? J.gloveL : J.gloveR, out); },
    top(out = new V()) { return J.gloveR.localToWorld(out.set(0, -0.36, 0)); }, update(dt, t) { rob.update(dt, t); } };
  return R;
}

// where the leading hand is at the moment of contact, measured once on the body that stands at the origin and looks along +z: { t, side, p }
export function reachOf(A, name, side, t, turn = 0) { const r = A.root, sp = r.position.clone(), sr = r.rotation.clone(); r.position.set(0, 0, 0); r.rotation.set(0, 0, turn); A.do(name, t, Infinity, 0, 0); const p = A.hand(side); p.y -= r.position.y; r.position.copy(sp); r.rotation.copy(sr); return { t, side, p }; }
