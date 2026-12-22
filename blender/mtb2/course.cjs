// blender/mtb2/course.cjs: TOY TRAIL (the new Mountain Bike) as data (COURSE.json) and as a grey reference model (course-grey.glb).
//   node blender/mtb2/course.cjs [extra out dir]      no dependencies; writes blender/mtb2/COURSE.json + course-grey.glb, sports/snow/models/mtb2/course.json
//   and, when given, COURSE.json + course-grey.glb + mtb_course.py into the extra folder (the shared notes folder the Blender lanes read).
// The game (sports/snow/mtb2.js) rides exactly these numbers; the maths is sports/snow/mtb2track.js, for Python: mtb_course.py beside this file.
// VERSION 1 (22 Dec 2026, C2): four worlds from the hill to the beach. VERSION 2 (the same day, Michal: "That MTB should be in normal forest"): one green
// forest in four parts, a narrow trail with the trees close beside it, 31 m straight before every lip, rollers and dips between the questions.
// VERSION 3 (the same day, Michal's older wishes for the MTB win): a jump's question opens in the air, so its run-in is for riding (linked S-bends, waves); a steep
// rock start; every path of a fork has one jump and the right one a second; a little mountain of rock to ride over; no animals.
const fs = require('fs'), path = require('path');
// VERSION 4 (the same day): only the wooden bridge of the brook fork: its back is round, 60 cm higher in the middle. Nothing else moves.
// VERSION 5 (22 Dec, evening, Michal: "do not make the MTB childish make it extreme make it actionate"; MTB-EXTREME.md): a start tower with a 40 degree roll-in, chutes,
// berms like walls, a road gap, a cliff, a high bridge over a ravine, a gorge 12 m deep, a wall ride, a ramp 9 m high; everything faster, every flight much longer.
// VERSION 6 (22 Dec, night, wishes of the Blender lanes): the high bridge is 3.3 m wide (was 4.5), the last lake begins under the monster ramp, the ground under
// the wall ride stays at the height of its foot. The wall ride begins 20 m later, after the three paths of q12 have come
// together: everything behind s 1463 moves by 20 m. Everything before it is the same as in version 5.
const VERSION = 6, HERE = __dirname, GAME = path.join(HERE, '../../sports/snow');
const r3 = (v) => Math.round(v * 1000) / 1000, r2 = (v) => Math.round(v * 100) / 100, DEG = Math.PI / 180;
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ss = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// ---------- the ride, in its one fixed order ----------
const RUN = 64, RUNJ = 52;   // metres of run-in: RUN before a split (the question is up while he rides), RUNJ before a lip (nothing to read: the question opens in the air)
const AFTER = 6;         // metres from a landing to the next question
const STRAIGHT = 31;     // metres without a bend before every lip and every split: the camera rides 6 m behind him, so he sees the ramp from 25 m away and more
const PACE = { start: 21, run: 17, quick: 17.5, boost: 23, slowPath: 10, bend: 24, chute: 22,
  note: 'metres per second along the line (17.5 = 63 km/h): start = down the roll-in, run = riding up to a split while its question is up, quick = everywhere else, boost = after a right answer, slowPath = a wrong path, chute = where the trail falls steeply. In a bend never faster than sqrt(bend x radius). In a flight he goes D / T (much slower while the question is up)' };
// a flight: T seconds, H metres (the arc over the straight line from lip to landing, H = g T^2 / 8), D metres. The question opens as he leaves the lip, in slow motion; right = he finishes the trick, wrong or late = he comes down on the same line and falls
const J = (o) => ({ kind: 'jump', ...o }), F = (o) => ({ kind: 'fork', ...o });
const SEQ = [
  { gap: 62 },   // (the start tower, the roll-in, the chute between the pines; the falling tree)
  J({ id: 'q1', name: 'ROAD GAP', part: 1, ramp: { len: 7, h: 2.1, w: 4.4, pow: 1.6, look: 'heavy planks on crossed beams' }, right: { D: 24, T: 1.37 }, land: { h: 1.6, up: 1, down: 12, in: 3.4 }, void: { id: 'road', kind: 'road', from: 3.2, to: 17.2, under: 3.8 } }),
  F({ id: 'q2', name: 'EDGE FORK', part: 1, slow: ['a deep mud hole (a splash)', 'heaps of dry leaves (they fly up)'] }),
  J({ id: 'q3', name: 'CLIFF DROP', part: 1, drop: true, cliff: 4.6, ramp: { len: 5, h: 0.5, w: 4.4, pow: 1.5, look: 'a rock lip at the edge of a cliff' }, right: { D: 28, T: 1.6 } }),
  { gap: 76, berms: 0, log: { in: 59, len: 14 } },   // (three berms like walls, then the hollow giant)
  J({ id: 'q4', name: 'BROKEN STUMPS', part: 2, ramp: { len: 7.5, h: 2.4, w: 4, pow: 1.6, look: 'half logs on crossed beams' }, right: { D: 26, T: 1.49 }, land: { h: 1.6, up: 1.6, down: 12, in: 3 }, over: { what: 'broken stumps, splintered wood', at: 12, len: 11, w: 5, top: 2.6 } }),
  F({ id: 'q5', name: 'PINE FORK', part: 2, slow: ['a thick bush he bursts through', 'loose rocks (he bumps over them)'] }),
  J({ id: 'q6', name: 'ROOT DROP', part: 2, drop: true, cliff: 3.4, ramp: { len: 5, h: 0.5, w: 4, pow: 1.5, look: 'big roots over an edge, then the trail drops away' }, right: { D: 25, T: 1.43 } }),
  J({ id: 'q7', name: 'FALLEN GIANTS', part: 2, ramp: { len: 8, h: 2.8, w: 4, pow: 1.6, look: 'heavy planks on two trunks' }, right: { D: 30, T: 1.71 }, land: { h: 1.8, up: 1.6, down: 13, in: 3 }, over: { what: 'two giant fallen trunks, one leaning on the other', at: 13, len: 9, w: 14, top: 3.4 } }),
  { gap: 68, garden: { in: 3, len: 22 }, bridge: { in: 30, len: 34 } },   // (the rock garden, then the high bridge that breaks behind him)
  J({ id: 'q8', name: 'ROCK RAMP', part: 3, ramp: { len: 13, h: 4.2, w: 4.6, pow: 1.5, look: 'a slab of rock that rises like a ramp' }, right: { D: 32, T: 1.83 }, land: { h: 1.8, up: 2.4, down: 14, in: 3 }, over: { what: 'sharp boulders', at: 14, len: 10, w: 5, top: 3.2 } }),
  F({ id: 'q9', name: 'WATER FORK', part: 3, ways: ['along a rock ledge', 'over a cable bridge', 'through the white water'], slow: ['a wave that hits him (a big splash)', 'wet stones (he bumps over them)'] }),
  J({ id: 'q10', name: 'GORGE GAP', part: 3, ramp: { len: 9, h: 3, w: 4, pow: 1.6, look: 'heavy planks on beams that stand out over the edge' }, right: { D: 33, T: 1.89 }, land: { h: 1.4, up: 1, down: 13, in: 3.4 }, void: { id: 'gorge', kind: 'gorge', from: 5, to: 23, under: 12 } }),
  { gap: 46, chute: true },   // (the steepest chute)
  J({ id: 'q11', name: 'THE DOUBLE', part: 4, ramp: { len: 8, h: 2.8, w: 4, pow: 1.6, look: 'a steep kicker of earth and planks' }, right: { D: 29, T: 1.66 }, land: { h: 2.4, up: 2.2, down: 13, in: 3 }, over: { what: 'the hollow between the two hills of the double: rocks and ferns', at: 13, len: 14, w: 5, top: 1.2 } }),
  F({ id: 'q12', name: 'BIRCH FORK', part: 4, slow: ['a deep mud hole (a splash)', 'loose rocks (he bumps over them)'] }),
  { gap: 20 },   // (the three paths of the birch fork come together here, before the wall ride: up to version 5 a side path ran through the wall's timber)
  J({ id: 'q13', name: 'WALL RIDE', part: 4, ramp: { len: 8, h: 3, w: 4, pow: 1.6, look: 'heavy planks' }, right: { D: 28, T: 1.6 }, land: { h: 3.8, up: 1, flat: 6, down: 15, in: 3 }, over: { what: 'a hollow with rocks and ferns', at: 11, len: 13, w: 5, top: 1.4 } }),
  J({ id: 'q14', name: 'THE MONSTER', part: 4, big: true, ramp: { len: 24, h: 9, w: 6, pow: 1.7, look: 'the monster ramp: heavy planks on a tower of crossed beams and steel' }, right: { D: 50, T: 2.5 }, land: { h: 4.4, up: 1.6, down: 20, in: 5.4 }, void: { id: 'pond', kind: 'pond', from: 5, to: 40, under: 0, shore: -14 }, rings: [0.3, 0.55] }),
  { gap: 22, finish: true },
];
const G_AIR = { normal: 11, big: 11 };   // (H = g T^2 / 8: high arcs, he shoots up)
const FORK = { offset: 6.4, out: 22, in: 66, len: 86, gate: 15, kick: { x: 23.6, len: 3.4, lip: 1, pow: 1.5, w: 2.3, D: 12.8, T: 0.8 }, bonus: { x: 45.5, len: 3.6, lip: 1.2, pow: 1.5, w: 2.4, D: 16, T: 0.86 }, slowAt: [42, 57] };   // (kick: the one jump of every path; bonus: the second one, only on the right path)
const HALF = { narrow: 1.65, wide: 2.25, path: 1.35, ease: 8 };   // (half the ridden width: between the questions, at jumps and splits, on a path of a fork)

// ---------- where everything is ----------
let q = 0; const jumps = [], forks = []; let log = null, finish = 0, berms = 0, garden = null, bridge = null, chute = 0;
for (const E of SEQ) {
  if (E.gap) { if (E.log) log = { id: 'log', s0: q + E.log.in, s1: q + E.log.in + E.log.len }; if (E.berms != null) berms = q + E.berms; if (E.chute) chute = q; if (E.garden) { garden = { s0: q + E.garden.in, s1: q + E.garden.in + E.garden.len }; bridge = { s0: q + E.bridge.in, s1: q + E.bridge.in + E.bridge.len }; } q += E.gap; if (E.finish) finish = q; continue; }
  if (E.kind === 'jump') { const g = E.big ? G_AIR.big : G_AIR.normal; E.right.H = r3(g * E.right.T * E.right.T / 8);
    E.open = q; E.lip = q + RUNJ; E.foot = E.lip - E.ramp.len; E.landS = E.lip + E.right.D; jumps.push(E); q = E.landS + AFTER; }
  else { E.open = q; E.s0 = q + RUN; E.sOut = E.s0 + FORK.out; E.sIn = E.s0 + FORK.in; E.s1 = E.s0 + FORK.len; E.gate = E.s0 + FORK.gate; forks.push(E); q = E.sIn; }   // (the next question opens as the paths come together again)
}
const by = Object.fromEntries([...jumps, ...forks].map((E) => [E.id, E]));
const STOP = finish + 30, S0 = -40, S1 = Math.ceil(STOP + 45);
const W2 = by.q3.landS + 2, W3 = by.q7.landS + 4, W4 = chute + 2;   // (the borders: the trees change over 30 to 40 m round them; the hollow tree lies just inside the pine forest)
const FORD = { id: 'q9', k: 2, x0: 47.5, x1: 62.5, depth: 0.75, water: 0.62 };   // (the right-hand path of the brook fork dips through the water; the two others stay up on rocks and on the bridge)

// ---------- bends: heading (degrees, + = he turns left). Only in the first half of a run-in: straight before every lip, over every flight, through every fork ----------
// each run-in has its own bends: [metres after the question opens, length, degrees]
// (linked: one bend runs straight into the next, so he swings from side to side, up the bowl on both)
const BENDS = { q1: [[-1, 11, 26], [9, 11, -26]], q2: [[-4, 16, -38], [11, 21, 46]], q3: [[3, 18, -34]], berms: [[0, 19, 54], [18, 20, -68], [37, 18, 48]], q4: [[-1, 11, -28], [8, 13, 34]], q5: [[-4, 16, 40], [11, 21, -52]], q6: [[3, 18, 34]], q7: [[-3, 12, 28], [8, 13, -36]], garden: [[1, 20, -28]],
  q8: [[-2, 11, 26], [8, 13, -34]], q9: [[-4, 16, -40], [11, 21, 50]], q10: [[3, 18, -36]], q11: [[-1, 11, -30], [8, 13, 36]], q12: [[-4, 16, -38], [11, 21, 50]], q13: [[3, 18, 54]], q14: [[-4, 13, 28], [8, 13, -24]] };
const bends = []; for (const [id, L] of Object.entries(BENDS)) for (const [a, len, deg] of L) { const o = id === 'berms' ? berms : id === 'garden' ? garden.s0 : by[id].open; bends.push({ s0: o + a, s1: o + a + len, deg }); }
bends.sort((a, b) => a.s0 - b.s0);
const headAt = (s) => bends.reduce((h, B) => h + B.deg * ss(B.s0, B.s1, s), 0);

// ---------- heights: the slope (metres down per metre), then moved so that the finish clearing lies at y = 2 and the pond at y = 0 ----------
const D3 = by.q3.lip, D6 = by.q6.lip, X9 = by.q9.s0, CT = chute;
const SLOPE = [[S0, 0], [-0.6, 0], [1.4, 0.84], [13, 0.84], [20, 0.16], [25, 0.16], [30, 0.52], [45, 0.52], [54, 0.14], [by.q1.open + 10, 0.14], [by.q1.lip - 14, 0.06], [by.q1.landS, 0.08], [by.q2.open + 4, 0.12], [by.q2.open + 14, 0.32], [by.q2.open + 28, 0.3], [by.q2.s0 - 14, 0.09], [by.q2.s1, 0.09],
  [by.q3.open + 12, 0.24], [D3 - 16, 0.07], [D3 - 0.2, 0.04], [D3 + 0.7, 2], [D3 + 2.3, 2], [D3 + 3.4, 0.08], [D3 + 14, 0.1], [D3 + 22, 0.36], [D3 + 34, 0.34], [berms + 6, 0.17], [berms + 50, 0.17], [log.s0, 0.1], [by.q4.open + 10, 0.15], [by.q4.lip - 14, 0.06], [by.q4.landS + 4, 0.1], [by.q5.open + 14, 0.24], [by.q5.s0 - 12, 0.08], [by.q5.s1, 0.09],
  [by.q6.open + 10, 0.24], [D6 - 15, 0.07], [D6 - 0.2, 0.05], [D6 + 0.7, 1.5], [D6 + 2.2, 1.5], [D6 + 3.4, 0.1], [D6 + 13, 0.12], [D6 + 20, 0.34], [D6 + 31, 0.32], [by.q7.open + 14, 0.14], [by.q7.lip - 12, 0.06], [by.q7.landS + 4, 0.14], [garden.s0 + 6, 0.24], [garden.s1 - 2, 0.2], [bridge.s0 + 2, 0.03], [bridge.s1 - 4, 0.03], [by.q8.open + 8, 0.16], [by.q8.foot - 6, 0.07], [by.q8.lip, 0.07],
  [by.q9.open + 6, 0.12], [by.q9.open + 18, 0.24], [X9 - 12, 0.08], [X9, 0.07], [X9 + 38, 0.06], [X9 + 46, 0], [X9 + 63, 0], [X9 + 72, 0.08], [by.q10.open + 10, 0.2], [by.q10.lip - 15, 0.06], [by.q10.lip, 0.05], [by.q10.landS + 4, 0.1], [CT + 3, 0.14], [CT + 9, 0.64], [CT + 35, 0.64], [CT + 45, 0.12], [by.q11.lip - 14, 0.05], [by.q11.landS + 6, 0.08],
  [by.q12.open + 14, 0.26], [by.q12.s0 - 12, 0.07], [by.q12.s1, 0.06], [by.q13.open + 4, 0.14], [by.q13.open + 20, 0.12], [by.q13.lip - 10, 0.03], [by.q13.landS + 8, 0.06], [by.q14.open + 6, 0.16], [by.q14.open + 18, 0.12], [by.q14.foot - 2, 0], [S1, 0]];
const slopeAt = (s) => { for (let i = 1; i < SLOPE.length; i++) if (s <= SLOPE[i][0]) return SLOPE[i - 1][1] + (SLOPE[i][1] - SLOPE[i - 1][1]) * ss(SLOPE[i - 1][0], SLOPE[i][0], s); return 0; };
// dips: the whole trail goes down and up again, always two alike in a row (a slow rhythm; the rollers are the quick one): [question, metres after its run-in begins, length, depth]
const DIPS = [['q5', 1, 15, 0.7], ['q5', 16, 15, 0.7], ['q12', 1, 15, 0.7], ['q12', 16, 15, 0.7]];
const dips = DIPS.map(([id, at, len, depth]) => ({ s0: r3(by[id].open + at), s1: r3(by[id].open + at + len), depth })), dipAt = (s) => dips.reduce((h, D) => h + (s > D.s0 && s < D.s1 ? D.depth * (0.5 - 0.5 * Math.cos(2 * Math.PI * (s - D.s0) / (D.s1 - D.s0))) : 0), 0);
// how wide the trail is: narrow, so the forest is close; wider at the start, at jumps and at splits
const WALL = { id: 'wall-ride', s0: by.q13.open, s1: by.q13.open + 23 }, WIDE = [[S0, 24], [berms - 2, berms + 57], [garden.s0, garden.s1 - 3], [WALL.s0, WALL.s1], ...jumps.map((E) => [E.foot - 3, E.landS + 5]), ...forks.map((E) => [E.s0 - 6, E.s0 + 26]), [finish - 14, S1]], halfAt = (s) => HALF.narrow + (HALF.wide - HALF.narrow) * Math.max(...WIDE.map(([a, b]) => ss(a - HALF.ease, a, s) * (1 - ss(b, b + HALF.ease, s))));
const rows = []; { let x = 0, y = 0, z = 0; const sub = 20; for (let s = S0; s <= S1; s++) { rows.push([x, y - dipAt(s), z, headAt(s), 0, halfAt(s)]); for (let k = 0; k < sub; k++) { const m = s + (k + 0.5) / sub, h = headAt(m) * DEG; x += Math.sin(h) / sub; z += Math.cos(h) / sub; y -= slopeAt(m) / sub; } } }
{ const base = rows[Math.round(finish - S0)][1], ox = rows[-S0][0], oz = rows[-S0][2]; for (const R of rows) { R[1] = R[1] - base + 2; R[0] -= ox; R[2] -= oz; } }   // (the start gate stands at x = 0, z = 0)
// the trail banks into its bends, like a bowl's side: at most 45 degrees, the wall ride 54; flat near lips, landings and forks. It turns round its inner edge: he rides UP the wall and down again
const flatAt = (s) => { let k = 1; for (const E of jumps) k *= 1 - ss(E.lip - 34, E.lip - 27, s) * (1 - ss(E.landS + 1, E.landS + 6, s)); for (const E of forks) k *= 1 - ss(E.s0 - 34, E.s0 - 27, s) * (1 - ss(E.sIn + 4, E.sIn + 14, s)); return k; };
rows.forEach((R, i) => { const s = S0 + i, dh = (headAt(s + 1) - headAt(s - 1)) / 2 * DEG, a = 17 * 17 * dh / 9.8, w = s > WALL.s0 && s < WALL.s1, m = (w ? 54 : 45) * DEG; R[4] = Math.tan(cl(Math.atan(a) * (w ? 1 : 0.84), -m, m)) * flatAt(s); });
for (let k = 0; k < 2; k++) { const B = rows.map((R) => R[4]); rows.forEach((R, i) => { R[4] = (B[Math.max(0, i - 1)] + 2 * B[i] + B[Math.min(rows.length - 1, i + 1)]) / 4; }); }
for (const R of rows) R[1] += Math.abs(R[4]) * R[5] * 0.7;   // (+ = the right side higher: he turns left)
const Y = (s) => { const f = cl(s - S0, 0, rows.length - 1.001), i = Math.floor(f); return rows[i][1] + (rows[i + 1][1] - rows[i][1]) * (f - i); };

// ---------- ramps, landings, tables, rollers as height profiles over the centre line ----------
const features = [], prof = (n, f, len) => Array.from({ length: n + 1 }, (_, i) => [r3(len * i / n), r3(f(len * i / n))]);
for (const E of jumps) { const R = E.ramp, up = (x) => R.h * Math.pow(x / R.len, R.pow);
  if (E.table) { const T = E.table, L = R.len + T.len + T.down;
    features.push({ id: E.id + '-table', jump: E.id, kind: 'table', s0: E.foot, s1: E.foot + L, halfWidth: R.w / 2, lip: E.lip, tableEnd: E.lip + T.len, profile: prof(Math.round(L * 2), (x) => (x <= R.len ? up(x) : x <= R.len + T.len ? R.h : R.h * (1 - ss(0, T.down, x - R.len - T.len))), L) }); }
  else { features.push({ id: E.id + '-ramp', jump: E.id, kind: 'ramp', s0: E.foot, s1: E.lip, halfWidth: R.w / 2, profile: prof(Math.round(R.len * 3), up, R.len) }); if (E.drop) continue;
    const L = E.land, fl = L.flat || 0; features.push({ id: E.id + '-landing', jump: E.id, kind: 'landing', s0: E.landS - L.in - L.up, s1: E.landS - L.in + fl + L.down, halfWidth: E.big ? 3.2 : 2.25, profile: prof(Math.round((L.up + fl + L.down) * 2), (x) => L.h * (x < L.up ? (E.void || fl ? 1 : ss(0, L.up * 0.8, x)) : 1 - ss(0, L.down, x - L.up - fl)), L.up + fl + L.down) }); } }
// rollers: soft waves he pumps over (always in the first half of a run-in: the last 27 m before a lip or a split are calm)
const ROLL = [['q2', 3, 5], ['q9', 4, 5], ['q12', 33 - 28, 0], ['q4', 1, 3], ['q7', 0, 3], ['q11', 0, 4], ['q14', 0, 3]].filter((r) => r[2]), WAVE = 6, RH = 0.5;
for (const [id, at, n] of ROLL) { const a = by[id].open + at; features.push({ id: id + '-rollers', kind: 'rollers', s0: a, s1: a + n * WAVE, halfWidth: HALF.narrow, profile: prof(n * 12, (x) => RH * (0.5 - 0.5 * Math.cos(2 * Math.PI * x / WAVE)), n * WAVE) }); }
features.push({ id: 'rock-garden', kind: 'rocks', s0: garden.s0, s1: garden.s1, halfWidth: HALF.wide, profile: prof(66, (x) => { const L = garden.s1 - garden.s0, e = ss(0, 2, x) * (1 - ss(L - 2, L, x)); return e * (0.13 + 0.09 * Math.sin(x * 2.1) + 0.06 * Math.sin(x * 3.7 + 1)); }, garden.s1 - garden.s0) });
features.sort((a, b) => a.s0 - b.s0); for (const f of features) for (const k of ['s0', 's1', 'lip', 'tableEnd']) if (f[k] != null) f[k] = r3(f[k]);

// ---------- voids (no ground under the flight), decks (planks or rock instead of sand), cuts (where the ground goes down to the gap or the pond) ----------
const voids = [], cuts = [], decks = [];
decks.push({ id: 'tower', kind: 'wood', open: true, s0: S0, s1: 16, halfWidth: HALF.wide, note: 'the platform of the start tower (13 m over the forest floor) and the roll-in, 40 degrees steep: heavy planks on crossed beams' });
decks.push({ id: 'rock-garden', kind: 'stone', s0: garden.s0, s1: garden.s1, halfWidth: HALF.wide, note: 'the rock garden: broken slabs, 10 to 25 cm of steps' });
decks.push({ id: 'high-bridge', kind: 'wood', open: true, s0: bridge.s0, s1: bridge.s1, halfWidth: HALF.narrow, note: 'the high bridge over the ravine: narrow planks on tall crossed beams, 7.5 m over the ground; it breaks apart behind him' });
decks.push({ id: 'wall-ride', kind: 'wood', open: true, s0: WALL.s0, s1: WALL.s1, halfWidth: HALF.wide, note: 'the wall ride: a curved wall of planks, up to 54 degrees' });
cuts.push({ id: 'tower', s0: -60, s1: 10, bank: 5, y: r3(Y(17) - 0.3), half: 60 }, { id: 'ravine', s0: r3(bridge.s0 + 5), s1: r3(bridge.s1 - 5), bank: 5, y: r3(Y((bridge.s0 + bridge.s1) / 2) - 7.5), half: 34 });
for (const E of jumps) if (E.void) { const V = E.void, a = E.lip + V.from, b = E.lip + V.to, pond = V.kind === 'pond', wy = pond ? 0 : r3(Y(b) - V.under);   // (water level)
  voids.push({ id: V.id, kind: V.kind, jump: E.id, s0: r3(a), s1: r3(b), water: wy, bottom: r3(wy - 1.2), ...(V.shore != null ? { shore: r3(E.lip + V.shore) } : {}) });   // (shore: the lake begins here already, under the ramp; the trail ends here, the ramp carries on)
  cuts.push(pond ? { id: V.id, s0: r3((V.shore != null ? E.lip + V.shore : a) + 1), s1: r3(b - 1), bank: 4, y: -1.4, half: 24 } : V.kind === 'road' ? { id: V.id, s0: r3(a + 1.6), s1: r3(b - 1.6), bank: 1.8, y: r3(wy - 0.05), half: 80 } : { id: V.id, s0: r3(a + 1.2), s1: r3(b - 1.2), bank: 1.2, y: r3(wy - 1), half: 60 }); }
decks.push({ id: 'brook-rocks', kind: 'stone', k: 0, s0: r3(X9 + FORD.x0), s1: r3(X9 + FORD.x1), halfWidth: HALF.path, note: 'left path: a narrow ledge of flat rock, the water shoots along beside it' });
decks.push({ id: 'brook-bridge', kind: 'wood', k: 1, s0: r3(X9 + FORD.x0), s1: r3(X9 + FORD.x1), halfWidth: HALF.path, note: 'middle path: a cable bridge, planks between two steel cables; its back is 0.6 m higher in the middle' });
decks.push({ id: 'brook-ford', kind: 'water', k: 2, s0: r3(X9 + FORD.x0 + 3), s1: r3(X9 + FORD.x1 - 3), halfWidth: HALF.path, note: 'right path: it dips through the shallow water (13 cm deep)' });

// ---------- the brook: from its waterfall down the left side of the trail, under the three paths of the fork, along the right side and through the gap of q10 ----------
// [s, d, half width]: a smooth curve through these points; the water runs downhill all the way
const BR = [[by.q8.open + 10, -21, 1.6], [by.q8.open + 20, -13, 1.6], [by.q8.lip - 16, -9.4, 1.6], [by.q8.lip + 2, -8.6, 1.6], [by.q8.landS, -8.8, 1.7], [by.q9.open + 12, -11, 1.8], [by.q9.open + 34, -11, 1.8], [X9 + 4, -13, 1.9], [X9 + 22, -16.5, 2], [X9 + 38, -17, 2.2], [X9 + 50.5, -15, 3.2], [X9 + 55, -9.5, 5.2], [X9 + 55, 0, 5.6], [X9 + 55, 9.5, 5.2],
  [X9 + 61.5, 14.5, 3], [X9 + 74, 13.5, 2.1], [X9 + 88, 11, 1.8], [by.q10.lip - 26, 9.4, 1.7], [by.q10.lip - 8, 8.4, 1.8], [by.q10.lip + 5.4, 8.2, 2]];   // (its end: over the edge of the gorge)
const brook = { rows: [], depth: 0.55, bank: 1.7, note: 'rows: s, d, water level y, half the width of the water. At its last row it falls over the edge of the gorge, 11 m down' };
{ const cr = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t), pts = []; for (let i = 0; i < BR.length - 1; i++) { const P = [BR[Math.max(0, i - 1)], BR[i], BR[i + 1], BR[Math.min(BR.length - 1, i + 2)]], n = Math.max(2, Math.round(Math.hypot(P[2][0] - P[1][0], P[2][1] - P[1][1]) / 2)); for (let k = 0; k < n; k++) pts.push([0, 1, 2].map((c) => cr(P[0][c], P[1][c], P[2][c], P[3][c], k / n))); } pts.push(BR[BR.length - 1].slice());
  const cross = Y(X9 + 55) - FORD.water; let y = 1e9; for (const p of pts) { const inFork = p[0] > X9 + 42 && p[0] < X9 + 67; let want = inFork ? cross : Y(p[0]) - 0.75; if (p[0] < X9 + 43) want = Math.max(want, cross); y = Math.min(y, want); brook.rows.push([r3(p[0]), r3(p[1]), r3(y), r3(p[2])]); } }

// ---------- the ground beside the trail: height over the trail at these distances from its edge ----------
const stations = [0, 3, 7, 12, 20, 35, 60, 110], K = (s, left, right) => ({ s: r3(s), left, right }), WOOD = [0, 0.25, 0.8, 1.7, 3.2, 6, 10, 14], FLAT = [0, 0, 0.1, 0.3, 0.8, 2.4, 6, 11];
const keys = [
  K(S0, FLAT, FLAT), K(10, FLAT, FLAT), K(24, [0, 0.3, 1, 2, 3.6, 7, 11, 15], [0, 0.2, 0.8, 1.7, 3, 6, 9, 12]), K(44, [0, 0.5, 1.6, 3, 5.5, 9, 13, 17], [0, 0.3, 1.1, 2, 3.4, 5, 7, 9]), K(by.q1.lip, WOOD, WOOD), K(by.q2.open + 20, [0, 0.4, 1.4, 2.8, 5, 8, 12, 16], [0, 0, -0.4, -1.4, -3.4, -7, -10, -11]), K(by.q2.s1, [0, 0.1, 0.5, 1.2, 2.4, 5, 8, 12], [0, 0.1, 0.3, 0.6, 1, 1.6, 2, 3]),
  K(by.q3.lip, WOOD, [0, 0.1, 0.3, 0.6, 0.8, 0, -3, -5]), K(berms + 26, [0, 0.4, 1.4, 2.6, 4.4, 8, 12, 16], [0, 0.4, 1.4, 2.6, 4.4, 8, 12, 16]), K(log.s0 + 7, [0, 0.5, 1.6, 2.8, 4.6, 8, 12, 16], [0, 0.4, 1.3, 2.2, 3.6, 6, 9, 12]), K(by.q5.s0, WOOD, [0, 0.2, 0.6, 1.2, 2.2, 4, 7, 10]), K(by.q6.landS, [0, 0.5, 1.6, 3, 5.4, 9, 13, 17], [0, 0.1, 0.2, 0.2, -0.4, -2, -4, -4]), K(by.q7.lip, WOOD, WOOD),
  K(garden.s0 + 8, [0, 0.8, 2.4, 4.4, 7.5, 12, 16, 20], [0, 0.5, 1.6, 3, 5, 8, 11, 14]), K(bridge.s0 + 17, FLAT, [0, 0, 0, 0, 0, -1, -2, -2]), K(by.q8.lip, [0, 0, 0, 0.6, 3, 8, 13, 17], [0, 0.6, 2, 4, 7, 11, 15, 19]), K(by.q8.landS, [0, 0, 0, 0.6, 2.4, 6, 10, 14], [0, 0.5, 1.8, 3.4, 6, 10, 14, 18]), K(X9 + 55, [0, 0, 0.1, 0.8, 2.4, 5, 8, 12], [0, 0, 0.1, 0.6, 1.8, 4, 7, 11]), K(by.q10.lip, [0, 0.3, 1.2, 2.4, 4.4, 8, 12, 16], [0, 0, 0, 0.4, 1.6, 4, 7, 11]),
  K(chute + 22, [0, 0.9, 2.6, 4.4, 7, 11, 15, 19], [0, 0.8, 2.4, 4, 6, 9, 12, 15]), K(by.q11.lip, WOOD, WOOD), K(by.q12.s0, [0, 0.1, 0.5, 1.1, 2, 4, 7, 11], [0, 0, -0.2, -0.6, -1.4, -2.4, -2, 1]), K(by.q13.open + 10, WOOD, [0, 0.1, 0.4, 0.9, 1.8, 4, 7, 11]), K(by.q13.landS, FLAT, FLAT), K(by.q14.foot, [0, 0, 0, 0.2, 0.7, 2.6, 7, 13], [0, 0, 0, 0.2, 0.7, 2.6, 7, 13]), K(STOP + 14, [0, 0, 0, 0, 0.3, 2.4, 7, 13], [0, 0, 0, 0, 0.3, 2.4, 7, 13])];
Object.assign(log, { s0: r3(log.s0), s1: r3(log.s1), inner: 3.05, axis: 1.75, outer: 3.95, note: 'a huge hollow tree that has fallen along the trail: he rides through it. A round tube, inner radius clear, its middle line this high over the trail; the trail runs on inside it (the camera flies through at about 2.8 m)' });

// ---------- keep-out ----------
const boxes = []; for (const E of jumps) { const top = Math.max(...[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6].map((u) => (1 - u) * (Y(E.lip) + E.ramp.h) + u * Y(E.landS) + 4 * E.right.H * u * (1 - u) - Y(E.lip + u * E.right.D)));
  boxes.push({ id: E.id + '-air', s0: r3(E.foot - 9), s1: r3(E.landS + 8), half: E.big ? 6.5 : 3.9, bottom: 2.2, top: r2(top + (E.big ? 7 : 5)), note: 'his flight and the camera behind him' }); }
const keepOut = { small: 0.2, trunk: 0.7, crown: 0.5, outer: 1, inside: 2.6, height: 5.8, sightTop: 1.4, boxes, bends: bends.filter((B) => Math.abs(B.deg) >= 20).map((B) => ({ s0: r3(B.s0 - 4), s1: r3(B.s1 + 3), side: B.deg > 0 ? -1 : 1, deg: B.deg })),
  note: 'metres from the outer edge of the trail border (T.edge(s) = half width + border; in a fork from the nearest path) to the nearest part of a piece. Under 1 m high: small. Anything higher that stands on the ground (a trunk, a rock, a post): trunk. A crown or a branch between 1.6 m and height: crown. bends: on the inner side (side -1 = left, 1 = right) anything higher than sightTop stays inside metres away, so he sees where the trail goes; on the outer side crowns stay outer metres away (the camera swings out there). boxes: along s, |d| under half, between bottom and top over the trail: nothing at all, except the piece the jump goes over (jumps[].over, under bottom) and the rings. blocked(s, d, r, top, bottom) in mtb_course.py and mtb2track.js answers all of this; ask it twice for a tree: the trunk, and the crown with its own radius and bottom' };

// ---------- the set pieces: where the big things stand ----------
const P = (id, part, lane, s, d, size, note, o = {}) => ({ id, part, lane, s: r3(s), d, size, note, ...o });   // (size: width, height, length in metres; the front faces the trail unless face says so)
const at = (id, k = 'open') => by[id][k], mid = (D) => (D.s0 + D.s1) / 2, len = (D) => r3(D.s1 - D.s0), deckOf = (id) => decks.find((x) => x.id === id);
const sets = [
  P('start-tower', 1, 'B', -6, 0, [9, 5.5, 34], 'the start tower: heavy timber on crossed beams, 13 m over the forest floor; platform s -14..0 (the riders stand at s -4, d -1.65, -0.55, 0.55, 1.65), then the roll-in, 40 degrees, down to s 16. Origin: s 0, the middle, on the ridden surface (y = 0 there, the legs go down to -13.5). A start gate over the riders at s 0: posts outside |d| 3.0, free height 3.6 m, no text; its boards fall forward at GO (own node: GateBoards). The ridden planks themselves come from the code'),
  P('falling-tree', 1, 'C', 56, 0, [30, 3, 3], 'the huge tree that cracks and falls across the trail while he comes (moments.tree): it comes to rest on a boulder or a root plate on both sides, its lower edge 3.6 m over the trail; he shoots under it. Origin: the foot of the trunk (the hinge), standing upright; the code turns it down'),
  P('road', 1, 'D', at('q1', 'lip') + 10.2, 0, [80, 1, 13], 'the forest road he jumps over, 3.8 m below the lip: an earth road with wheel ruts across the whole forest (the surface by the code), stacks of logs beside it outside |d| 6'),
  P('cliff-3', 1, 'D', at('q3', 'lip') + 1.6, 0, [26, 4.8, 3], 'the cliff under the drop: broken rock over the whole width, |d| 0..13, top edge level with the trail at the lip, 4.6 m high'),
  P('berms', 2, 'C', berms + 28, 0, [6, 2.4, 57], 'the three berms: walls of logs and earth on the outer side (bends: ' + 'left, right, left), up to 45 degrees; the earth by the code'),
  P('log', 2, 'C', log.s0 + 7, 0, [7.9, 5.7, 14], 'the huge hollow fallen tree he rides through: see log. Torn roots at the front end, moss on top, light through broken holes'),
  P('stumps', 2, 'C', at('q4', 'lip') + 12, 0, [5, 2.6, 11], 'broken stumps with splintered tops he jumps over'),
  P('root-drop', 2, 'C', at('q6', 'lip') + 1.6, 0, [14, 3.6, 3], 'the edge of the root drop: thick roots hang down a steep earth face 3.4 m high, over the whole width |d| 0..7; nothing higher than the trail at the lip'),
  P('giants', 2, 'C', at('q7', 'lip') + 13, 0, [16, 3.4, 9], 'two giant fallen trunks, one leaning on the other, a torn root plate outside |d| 5'),
  P('rock-garden', 3, 'D', (garden.s0 + garden.s1) / 2, 0, [14, 3, 22], 'the rock garden: sharp boulders left and right (|d| over 2.6), loose stones; the slabs he rides on by the code. Two or three round-edged stones as own nodes: they roll down beside him, never on the trail'),
  P('high-bridge', 3, 'D', (bridge.s0 + bridge.s1) / 2, 0, [6, 9, 34], 'the high bridge: 34 m long, straight, 3.3 m wide, level, 7.5 m over the ravine. 6 pieces of 5.67 m, each its own node (Bridge_0..5, origin in its middle on the ridden surface) with its trestle: they break off and fall one by one behind him'),
  P('waterfall', 3, 'D', at('q8') + 8, -23, [11, 8, 6], 'the waterfall where the brook begins, 5 m high', { face: '+d' }),
  P('q8-rock', 3, 'D', at('q8', 'lip') - 6.5, 0, [11, 4.6, 14], 'the rock ramp: sharp rock left and right of the ridden slab (4.6 m wide, by the code), nothing over 0.4 m above the slab within |d| 3.4'),
  P('q8-boulders', 3, 'D', at('q8', 'lip') + 14, 0, [5, 3.2, 10], 'sharp boulders he jumps over'),
  P('ledge', 3, 'D', mid(deckOf('brook-rocks')), -FORK.offset, [3.4, 1.2, len(deckOf('brook-rocks'))], 'left path of the water fork: a rock ledge (the ridden top is flat, level with the trail)'),
  P('cable-bridge', 3, 'D', mid(deckOf('brook-bridge')), 0, [3.8, 3, len(deckOf('brook-bridge'))], 'middle path: planks between two steel cables, steel posts at both ends (at most 1.4 m over the planks)'),
  P('white-water', 3, 'D', X9 + 55, FORK.offset, [6, 0.6, 14], 'right path: stones and white water left and right of the ford'),
  P('gorge', 3, 'D', at('q10', 'lip') + 14, 0, [120, 13, 18], 'the gorge: rock walls 12 m high on both sides, |d| 0..60, water at the bottom, a waterfall on the right (the brook falls over the edge at d 8.2, 11 m), mist by the code'),
  P('fork-kick', 1, 'D', by.q2.s0 + FORK.kick.x, 0, [2.6, 1, 3.4], 'the small steep kicker of heavy planks: one on every path of every fork (fork.kick), and a bigger one (1.2 m high, 3.6 m long) as the second jump of a right path (fork.bonus)'),
  P('fork-gate', 1, 'D', by.q2.gate, 0, [4, 5, 0.8], 'fork gates of heavy timber or steel, one per path, 3.4 m wide inside, 4.2 m high inside, the shape on top (magenta triangle, gold circle, royal blue square)'),
  P('wall-ride', 4, 'D', (WALL.s0 + WALL.s1) / 2, 0, [6, 4.5, 21], 'the wall ride: a curved wall of planks on crossed beams, up to 54 degrees, on the outer side of the bend (his right, d > 0). The lane models the ridden planks too, exactly on T.ride; the ground under it stays at the height of the foot'),
  P('step-up', 4, 'D', at('q13', 'landS') - 3.4, 0, [5, 3.8, 1.6], 'the front of the raised landing: a wall of logs and rock, 3.8 m high'),
  P('monster-ramp', 4, 'B', at('q14', 'lip') - 12, 0, [11, 9.5, 24], 'the monster ramp: ridden surface 6 m wide, 24 m long, 9 m high (h = 9 (x / 24)^1.7), on a tower of crossed beams with steel bolts and cables, coral hazard edge at the lip; nothing over 1 m above the ridden surface within |d| 4.4'),
  P('light-rings', 4, 'B', at('q14', 'lip') + 21, 0, [11, 11, 14], 'Ring_1 and Ring_2: two rings of light (steel hoops, glowing), inner radius 4.2, see jumps q14 rings, each with its origin in the middle'),
  P('lake', 4, 'D', at('q14', 'lip') + 22, 0, [50, 1.5, 36], 'the lake under the monster jump: water by the code, rocks and reeds on the banks'),
  P('finish', 4, 'B', finish + 6, 0, [44, 9, 60], 'the finish: a gate of heavy timber and steel at finish.s (posts outside |d| 3.4, at most 9 m high, node FinishPlate: the code draws a chequered plate on it, no words), big stands left and right (|d| 8..15), flares and smoke in the riders\' colours (places only, the smoke by the code), the podium of rock and timber at finish.podium'),
  P('far', 4, 'B', 0, 0, [0, 0, 0], 'the far forest: steep wooded mountains near the haze colour, 160 to 320 m out, all round')];

// ---------- the four parts of the one forest ----------
const parts = [
  { id: 1, name: 'The Drop-In', s0: S0, s1: W2, trees: 'tall leafy trees and pines close on both sides of the chute, ferns, broken stumps', wall: 'a chute between trunks, then a view down to the right' }, { id: 2, name: 'The Pine Walls', s0: W2, s1: W3, trees: 'giant pines, fallen trees, root plates, ferns', wall: 'both sides are walls of trunks' },
  { id: 3, name: 'The Gorge', s0: W3, s1: W4, trees: 'pines and leafy trees on rock, boulders, ferns, mist', wall: 'rock closes one side, the water opens the other' }, { id: 4, name: 'The Final Descent', s0: W4, s1: S1, trees: 'tall trees, birches, then the open arena round the lake', wall: 'a chute, then open' }].map((w) => ({ ...w, s0: r3(w.s0), s1: r3(w.s1) }));
// the four moments (Coder 1 plays them, the pieces come from the lanes)
const moments = { drop: { s0: 0, s1: 16, note: 'the boards fall, four riders drop in side by side' }, tree: { s: 56, side: -1, from: 14, down: 47, clear: 3.6, note: 'the tree on his left (d -11) begins to fall when he is at from, it lies across the trail when he is at down; its lower edge stays clear metres over the trail' },
  bridge: { s0: r3(bridge.s0), s1: r3(bridge.s1), pieces: 6, behind: 7, height: 7.5, note: 'a piece breaks off when he is behind metres past its end' }, monster: { lip: r3(by.q14.lip), landS: r3(by.q14.landS), rings: 2 } };

const doc = { name: 'Mountain Bike', version: VERSION, made: '2026-12-22 by C2 (blender/mtb2/course.cjs)', changes: "v6: only the high bridge (3.3 m wide), the lake under the monster ramp (voids pond.shore) and the ground under the wall ride; everything behind s 1463 moves 20 m on (the wall ride begins after the join of fork q12). v5 (EXTREME): a new course, every number moved. Start tower 13 m high with a 40 degree roll-in, two chutes of 27 and 33 degrees, berms of 45 degrees, road gap, cliff drop 4.6 m, rock garden, high bridge over a ravine, gorge 18 m wide and 12 m deep, wall ride, monster ramp 9 m high with 50 m of flight; riding 17.5 m/s, 23 after a right answer. v4: the wooden bridge of the brook fork has a round back, 0.6 m higher in the middle (see bridge); nothing else moved. v3 (Michal's older wishes): the question of a jump opens in the air; steep rock start (s 0..27, he starts 11 m higher); linked S-bends with rollers; q8 is a little mountain of rock; every path of a fork has one jump, the right one a second (forks are 16 m longer, the brook crosses 16 m later); no animals; one flight per jump" + '. v2: one green forest in four parts instead of four worlds (no meadow village, no cave, no beach); trail 3.3 m wide (4.5 m at jumps and splits); 31 m straight before every lip and split; rollers, dips, a brook. v1: the first course',
  frame: { up: '+Y', units: 'metres', start: 'the start gate stands at (0, y, 0); the ride goes towards +Z', pond: 'y = 0', s: 'metres along the centre line, 0 at the start gate', d: 'metres to the RIGHT of the centre line as he rides (left is negative)', heading: 'degrees, 0 = +Z, + = he turns left (towards +X)',
    place: 'x = X(s) - cos(heading) d, z = Z(s) + sin(heading) d; X, Y, Z from line, straight between its rows', blender: 'game (x, y, z) = Blender (x, -z, y); use the standard glTF exporter with +Y up. Pieces are modelled at the origin (bottom centre) and placed by the code; only a piece made for one place (hollow tree, bridge, big ramp) may be exported in world position, and then says so' },
  layout: 'layout-<part>.json: a list of { piece, s, d, up, turn, scale, colour }. s, d as above; up = metres over the ground (leave out: it stands on the ground, the code finds the height); turn = degrees, 0 = its front looks at the trail; scale = one number; colour = which colour variant. s and d instead of x and z on purpose: when the course gets a new version, everything slides along with it. The rows of trees and plants are placed by the code (it knows the camera and the triangle limit): the lanes only deliver the pieces, a layout is for the special places',
  ride: { run: RUN, runJump: RUNJ, straight: STRAIGHT, pace: PACE, answer: { total: 9, note: 'forks: the question opens at forks[].open, on the run-in, about 5.3 s before the split; the last metres go in slow motion until his 9 s are over. Jumps: the question opens as he leaves the lip; the flight goes in slow motion, so slowly that he lands when the 9 s are over' } },
  trail: { halfWidth: HALF.narrow, wide: HALF.wide, pathHalfWidth: HALF.path, border: { width: 0.75, height: 0.36 }, note: 'the ridden strip, then a low bank of earth on both sides (code builds both). In a bend the outer side stands up to 45 degrees higher, the inner edge stays down (the line itself rises with it). Half the ridden width at s is the last column of line.rows. Ride surface height = Y(s) + bank(s) * d + the features over it' },
  start: { from: -14, gate: 0, tower: 13, riders: -4, slots: [-1.65, -0.55, 0.55, 1.65], platform: [-12, -1], note: "the platform of the tower begins at from; behind it there is only air, tree tops and the sky" }, finish: { s: r3(finish), stop: r3(STOP), podium: r3(STOP + 8) },
  parts, moments, garden: { s0: r3(garden.s0), s1: r3(garden.s1) }, chute: { s0: r3(chute + 6), s1: r3(chute + 40) }, wall: { id: WALL.id, s0: r3(WALL.s0), s1: r3(WALL.s1) }, dips, ford: { ...FORD, note: 'in fork id, on path k, from s0 + x0 to s0 + x1 the path goes down by depth; the brook there stands water metres under the trail' },
  bridge: { id: FORD.id, k: 1, x0: FORD.x0, x1: FORD.x1, rise: 0.6, note: 'in fork id, on path k, x = s - s0 from x0 to x1: the path goes up by rise * sin(pi * (x - x0) / (x1 - x0)) squared, so it begins and ends flat' },
  jumps: jumps.map((E) => ({ id: E.id, q: +E.id.slice(1), name: E.name, part: E.part, from: r3(E.open), open: r3(E.lip), foot: r3(E.foot), lip: r3(E.lip), landS: r3(E.landS), ramp: E.ramp, right: E.right, ...(E.drop ? { drop: true, cliff: E.cliff } : E.table ? { table: E.table } : { land: E.land }), ...(E.over ? { over: { ...E.over, s: r3(E.lip + E.over.at) } } : {}), ...(E.void ? { void: E.void.id } : {}),
    ...(E.big ? { big: true } : {}), stars: E.rings ? [] : [0.3, 0.5, 0.7], ...(E.rings ? { rings: E.rings.map((u) => ({ u, inner: 4.2, outer: 5.2 })) } : {}) })),
  forks: forks.map((E) => ({ id: E.id, q: +E.id.slice(1), name: E.name, part: E.part, open: r3(E.open), s0: r3(E.s0), sOut: r3(E.sOut), sIn: r3(E.sIn), s1: r3(E.s1), gate: r3(E.gate), slow: E.slow, ...(E.ways ? { ways: E.ways } : {}) })),
  fork: { ...FORK, kick: { ...FORK.kick, H: r3(G_AIR.normal * FORK.kick.T ** 2 / 8) }, bonus: { ...FORK.bonus, H: r3(G_AIR.normal * FORK.bonus.T ** 2 / 8) }, paths: 'k 0 = left = magenta triangle, 1 = middle = gold circle, 2 = right = royal blue square',
    note: 'distances from s0. The three paths run straight, offset metres apart, between out and in; the gates (one per path, 3.4 m wide inside, 4.4 m high, the shape on top) stand at gate. All three are equally long and each has one jump at kick.x. Until he has chosen, the paths look the same (at the brook fork each has its own way over the water, always the same); then the right one gets a second jump (bonus.x) and stars, each of the two others the two funny things in slow, at slowAt' },
  features, voids, decks, log, brook, ground: { stations, keys, cuts, island: 0.4, note: 'height of the ground over the trail at these distances from the trail edge, per place s (soft between the keys); cuts pull it down to y; the brook digs its own bed' },
  keepOut, sets, bends: bends.map((B) => ({ s0: r3(B.s0), s1: r3(B.s1), deg: B.deg })), line: { s0: S0, step: 1, columns: ['x', 'y', 'z', 'heading', 'bank', 'half'], rows: rows.map((R) => R.map((v, i) => Math.round(v * (i === 4 ? 1e4 : 1e3)) / (i === 4 ? 1e4 : 1e3))) } };

(async () => {
  const src = fs.readFileSync(path.join(GAME, 'mtb2track.js'), 'utf8'), { makeTrack } = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64')), T = makeTrack(doc);
  // points for the Python twin (and for anybody who writes his own reader) to check against
  doc.check = [[0, 0], [37.3, 1.5], [by.q1.lip - 1, 0], [by.q2.s0 + 26, -6.4], [by.q2.s0 + 12.5, 3], [W2 + 40, -20], [by.q6.lip + 4, 4], [by.q8.lip - 14, -9.4], [berms + 9, -2], [bridge.s0 + 17, 9], [-5, 14], [X9 + 55, 6.4], [X9 + 55, 3.1], [12, 4], [by.q10.lip + 10, 0], [W4 + 30, 25], [by.q13.lip + 8, 0], [by.q14.landS, -3], [finish, 12]].map(([s, d]) => { const p = T.pos(s, d); return { s: r3(s), d, x: r3(p.x), z: r3(p.z), ride: r3(T.ride(s, d)), ground: r3(T.ground(s, d)) }; });
  const grey = require('./grey.cjs')(doc, T, path.join(HERE, 'course-grey.glb'));
  const js = JSON.stringify(doc, null, 1).replace(/\[\s+(-?[\d.e-]+(?:,\s+-?[\d.e-]+)*)\s+\]/g, (m, a) => '[' + a.replace(/\s+/g, ' ') + ']');
  fs.writeFileSync(path.join(HERE, 'COURSE.json'), js); fs.writeFileSync(path.join(GAME, 'models/mtb2/course.json'), JSON.stringify(doc));
  if (process.argv[2]) { fs.mkdirSync(process.argv[2], { recursive: true }); fs.writeFileSync(path.join(process.argv[2], 'COURSE.json'), js); for (const f of ['course-grey.glb', 'mtb_course.py']) fs.copyFileSync(path.join(HERE, f), path.join(process.argv[2], f)); }

  // ---------- checks ----------
  const bad = [], out = [], ang = (a, b) => Math.round(Math.atan2(a, b) / DEG);
  for (const E of doc.jumps) { const f = T.flight(E), n = ''; let clear = 1e9;
    for (let u = 0.02; u < 0.985; u += 0.01) { const s = f.s0 + f.D * u; if (!T.inVoid(s)) clear = Math.min(clear, f.y(u) - T.ride(s)); if (E.over && Math.abs(s - E.over.s) < E.over.len / 2 + 0.6) { const c = f.y(u) - T.y(s) - E.over.top; if (c < 0.2) bad.push(`${E.id} ${n}: only ${r2(c)} m over the ${E.over.what}`); } }
    if (clear < -0.02) bad.push(`${E.id} ${n}: ${r2(clear)} m into the ground`); if (T.inVoid(f.s1)) bad.push(`${E.id} ${n}: lands in the ${T.inVoid(f.s1).id}`);
    out.push(`${E.id.padEnd(4)}${n} v ${r2(f.v)} T ${f.T} H ${f.H} lip ${ang(T.ride(E.lip - 0.01) - T.ride(E.lip - 0.5), 0.49)} deg, leaves at ${ang(f.dy(0), f.v)}, lands at ${ang(f.dy(1), f.v)} (ground ${ang(T.ride(f.s1 + 0.6) - T.ride(f.s1 - 0.1), 0.7)})`); }
  for (const B of doc.bends) for (const E of doc.jumps) if (B.s1 > E.lip - STRAIGHT + 0.01 && B.s0 < E.landS) bad.push(`bend ${B.s0}..${B.s1} in the straight of ${E.id}`);
  for (const E of doc.forks) if (WALL.s1 > E.s0 && WALL.s0 < E.s1) bad.push(`the wall ride stands in fork ${E.id}`);
  for (const B of doc.bends) for (const E of doc.forks) if (B.s1 > E.s0 - STRAIGHT + 0.01 && B.s0 < E.sIn + 3) bad.push(`bend ${B.s0}..${B.s1} in fork ${E.id}`);
  for (const [what, L] of [['rollers', doc.features.filter((f) => f.kind === 'rollers')], ['dip', doc.dips]]) for (const f of L) for (const E of [...doc.jumps, ...doc.forks]) { const e = E.lip ?? E.s0; if (f.s1 > e - 27 && f.s0 < (E.landS ?? E.sIn)) bad.push(`${what} ${f.s0}..${f.s1} too late before ${E.id}`); }
  let minR = 1e9, hMin = 0, hMax = 0; for (let s = S0; s < S1; s += 0.5) { const c = Math.abs(headAt(s + 0.5) - headAt(s - 0.5)) * DEG; if (c > 1e-6) minR = Math.min(minR, 1 / c); hMin = Math.min(hMin, headAt(s)); hMax = Math.max(hMax, headAt(s)); }
  for (const S2 of sets) if (S2.d && !/waterfall|ledge|white/.test(S2.id)) { const why = T.blocked(S2.s, S2.d, Math.min(S2.size[0], S2.size[2]) / 2, S2.size[1]); if (why) bad.push(`set ${S2.id}: ${why}`); }
  for (const [n, K] of [['kick', FORK.kick], ['bonus', FORK.bonus]]) { const lip = K.x + K.len; if (lip + K.D > (n === 'kick' ? FORK.slowAt[0] - 2 : FORK.in)) bad.push(`fork ${n}: lands too late`); if (K.x < FORK.out) bad.push(`fork ${n}: before the paths are apart`); }
  { let last = 1e9; for (const [s, d, y, w] of doc.brook.rows) { if (y > last + 1e-6) bad.push('the brook runs uphill at ' + s); last = y; const e = Math.abs(d) - T.halfAll(s) - w; if (e < 0.7 && !(s > X9 + 42 && s < X9 + 67) && s < by.q10.lip - 2) bad.push(`the brook touches the trail at s ${s}: ${r2(e)}`); if (y > T.y(s) - 0.4) bad.push(`the brook stands too high at s ${s}: ${r2(y - T.y(s))}`); } }
  console.log(out.join('\n')); console.log('parts', parts.map((w) => `${w.name} ${w.s0}..${w.s1}`).join(' | ')); console.log('questions', [...doc.jumps, ...doc.forks].sort((a, b) => a.q - b.q).map((E) => `${E.id} ${E.from ?? E.open}>${r2(E.lip ?? E.s0)}`).join('  '));
  console.log('finish', finish, 'stop', STOP, 'start height', r2(Y(0)), 'tightest bend R', r2(minR), 'heading', r2(hMin), r2(hMax), 'brook', doc.brook.rows.length, 'rows', doc.brook.rows[0][2], '>', doc.brook.rows.at(-1)[2], 'json KB', Math.round(js.length / 1024), 'grey', JSON.stringify(grey));
  console.log(bad.length ? 'BAD\n' + [...new Set(bad)].join('\n') : 'all checks fine');
})();
