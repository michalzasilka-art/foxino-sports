// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): the course as numbers. No three.js in here, so Node can play it too (blender/paddling2/sim.cjs) and Blender D
// places everything by the same sums (course.json is written from this file).
// s = metres along the course (0 = start line, L = finish line), d = metres to the side: d > 0 is LEFT as he sees it (the world's +x), d < 0 right.
export const L = 450, LANE = 4.2, LANES = [0, 4.2, -4.2, 8.4, -8.4];   // (five boats, his in the middle as in the first version; two players: the friend has LANES[1], right beside him)
export const QN = 10, T_ANS = 6;                                     // (10 questions, 6 real seconds each: as before)
export const MARKS = [27, 67, 108, 144, 198, 233, 284, 320, 362, 397];   // (where each question opens; between them there is room for the big moments)
export const ZONES = [['redE', 0.15], ['yelE', 0.35], ['green', 0.65], ['yelL', 0.85], ['redL', 1]];   // (red 15 | yellow 20 | green 30 | yellow 20 | red 15)
export const zoneOf = (u) => ZONES.find(([, e]) => u <= e)[0];
export const PARTS = [[0, 'Start bay'], [84, 'Pine fjord'], [150, 'The rapids'], [214, 'Glacier bay'], [316, 'The narrows'], [398, 'Final sprint']];

const cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); };
export const keys = (K) => (s) => { if (s <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (s <= K[i][0]) { const [a, x] = K[i - 1], [b, y] = K[i]; return x + (y - x) * sm((s - a) / (b - a)); } return K[K.length - 1][1]; };
// the way the course points (radians; > 0 = to the left): straight at the start, left past the pines, right through the rapids towards the glacier, left again, straight to the finish
export const heading = keys([[-80, 0], [44, 0], [104, 0.25], [146, 0.08], [206, -0.27], [258, -0.3], [312, 0.06], [346, 0.2], [402, 0], [700, 0]]);
// where the water ends: metres from the middle of the course to the shore, left and right
export const shoreL = keys([[-80, 26], [0, 23], [60, 19], [112, 17.5], [150, 15], [180, 12.8], [212, 16], [256, 19], [300, 17], [336, 13], [368, 13.5], [404, 18], [450, 20], [520, 26]]);
export const shoreR = keys([[-80, 26], [0, 22], [60, 20], [112, 18.5], [150, 15], [180, 12.8], [212, 18.5], [246, 23], [304, 22], [336, 13], [368, 13], [404, 17], [450, 20], [520, 26]]);
// how rough the water is: 1 = the calm fjord, the rapids up to 5
export const rough = keys([[-80, 0.7], [60, 0.9], [138, 1.1], [160, 2.2], [174, 5], [190, 4.6], [206, 1.6], [226, 1], [320, 1], [340, 1.5], [372, 1.4], [410, 0.9], [700, 0.7]]);
export const foamy = keys([[-80, 0], [140, 0], [168, 0.75], [192, 0.8], [212, 0], [326, 0], [342, 0.25], [366, 0.25], [384, 0], [700, 0]]);
export const RAPID = { s0: 168, s1: 196, hops: [[171, 181.5, 1], [184, 192.5, 0.7]] }, CALVE = { s: 278, d: -20.5, s0: 246 }, DUEL = { s0: 328, s1: 360 }, SPRINT = { s0: 410 };
export const FALLS = [[188, 1, 40, 5.4], [132, -1, 30, 3.8], [236, 1, 34, 4.6], [350, -1, 30, 3.6]];   // (waterfalls: s, side (1 = left), metres up the slope, width at the water; each stands where the course points at it for 20 m or more)
// the two big steps in the rapids: the bow climbs, hangs in the air, comes down. s = the boat's middle → { y, pitch } (metres; radians, < 0 = bow up)
const _h = {}; export function hop(s, out = _h) { out.y = out.pitch = 0; for (const [a, b, k] of RAPID.hops) if (s > a && s < b) { const u = (s - a) / (b - a); out.y = 0.5 * k * Math.sin(Math.PI * u) ** 1.2; out.pitch = u < 0.62 ? -0.2 * k * Math.sin(Math.PI * u / 0.62) : 0.12 * k * Math.sin(Math.PI * (u - 0.62) / 0.38); } return out; }

// the middle line, worked out once in half metres
const S0 = -120, S1 = 700, H = 0.5, N = Math.round((S1 - S0) / H) + 1, PX = new Float64Array(N), PZ = new Float64Array(N);
{ let x = 0, z = S0; for (let i = 0; i < N; i++) { PX[i] = x; PZ[i] = z; const a = heading(S0 + (i + 0.5) * H); x += Math.sin(a) * H; z += Math.cos(a) * H; } const k = Math.round((0 - S0) / H), x0 = PX[k], z0 = PZ[k]; for (let i = 0; i < N; i++) { PX[i] -= x0; PZ[i] -= z0; } }
export function at(s, d = 0, out = {}) {   // → { x, z, a }: a = the way the course points there
  const f = cl((s - S0) / H, 0, N - 1.001), i = Math.floor(f), t = f - i, a = heading(s); out.a = a;
  out.x = PX[i] + (PX[i + 1] - PX[i]) * t + d * Math.cos(a); out.z = PZ[i] + (PZ[i + 1] - PZ[i]) * t - d * Math.sin(a); return out;
}
const _o = {};
export function find(x, z, s = z) {   // the other way round: (x, z) → { s, d }
  for (let i = 0; i < 6; i++) { at(s, 0, _o); s += (x - _o.x) * Math.sin(_o.a) + (z - _o.z) * Math.cos(_o.a); } at(s, 0, _o); return { s, d: (x - _o.x) * Math.cos(_o.a) - (z - _o.z) * Math.sin(_o.a) };
}

// ---- how a crew paddles. c = how well they are together (0 .. 1) = how fast the boat goes; everything as in the first version, half as much again in metres (450 instead of 300 m)
export const K = 1.5, C0 = 0.45, speedOf = (c) => K * (2.6 + 3.8 * c), rateOf = (c) => 0.55 + 0.9 * c;   // (m/s; strokes a second)
export const GAIN = { green: 0.16, yelE: 0.07, yelL: 0.07, redE: -0.07, redL: -0.07, wrong: -0.14, timeout: -0.12 }, KICK = { green: 0.7, yelE: 0.3, yelL: 0.3, redE: -0.8, redL: -0.8, wrong: -0.6, timeout: -0.6 };
const ss = (a, b, u) => sm((u - a) / (b - a));
export const RIVALS = {   // (c by the boat's own way u = 0 .. 1: the bears start strong and tire, the owls start slowly and come late, the robots never change)
  bear: (u) => 0.95 - 0.42 * ss(0.2, 0.65, u),
  hare: (u) => 0.72 + 0.03 * Math.sin(u * 7),
  owl: (u) => 0.5 + 0.42 * ss(0.4, 0.8, u),
  rob: (u) => 0.80 + 0.03 * Math.sin(u * 9),
};
