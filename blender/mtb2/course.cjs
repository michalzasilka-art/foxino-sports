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
const VERSION = 4, HERE = __dirname, GAME = path.join(HERE, '../../sports/snow');
const r3 = (v) => Math.round(v * 1000) / 1000, r2 = (v) => Math.round(v * 100) / 100, DEG = Math.PI / 180;
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ss = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// ---------- the ride, in its one fixed order ----------
const RUN = 62, RUNJ = 58;   // metres of run-in: RUN before a split (the question is up: at least 5 s at the reading pace), RUNJ before a lip (nothing to read: the question opens in the air)
const AFTER = 6;         // metres from a landing to the next question
const STRAIGHT = 31;     // metres without a bend before every lip and every split: the camera rides 6 m behind him, so he sees the ramp from 25 m away and more
const PACE = { start: 16, run: 11.6, quick: 14.6, boost: 16, slowPath: 7.6, bend: 10.5,
  note: 'metres per second along the line: start = down the rock at the start, run = riding up to a split while its question is up (the reading pace), quick = everywhere else, boost = after a right answer, slowPath = a wrong path. In a bend never faster than sqrt(bend x radius). In a flight he goes D / T (much slower while the question is up)' };
// a flight: T seconds, H metres (the arc over the straight line from lip to landing, H = g T^2 / 8), D metres. The question opens as he leaves the lip, in slow motion; right = he finishes the trick, wrong or late = he comes down on the same line and falls
const J = (o) => ({ kind: 'jump', ...o }), F = (o) => ({ kind: 'fork', ...o });
const SEQ = [
  { gap: 29 },   // (the start gate at s = 0, then straight down the rock)
  J({ id: 'q1', name: 'LOG PILE', part: 1, ramp: { len: 6, h: 1.5, w: 3.8, pow: 1.7, look: 'planks' }, right: { D: 15.5, T: 1.4 }, land: { h: 1.2, up: 2.4, down: 9, in: 3 }, over: { what: 'a low pile of logs', at: 7.2, len: 4.6, w: 3.8, top: 1.8 } }),
  F({ id: 'q2', name: 'EDGE FORK', part: 1, slow: ['a mud puddle (a splash)', 'heaps of dry leaves (they fly up)'] }),
  J({ id: 'q3', name: 'TABLE TOP', part: 1, ramp: { len: 7, h: 1.9, w: 4.4, pow: 1.7, look: 'grass mound, wooden lip' }, right: { D: 18.5, T: 1.6 }, table: { len: 10, down: 11 } }),
  { gap: 21, log: { in: 5, len: 14 } },
  J({ id: 'q4', name: 'STUMP JUMP', part: 2, ramp: { len: 6, h: 1.7, w: 3.8, pow: 1.7, look: 'half logs' }, right: { D: 16.5, T: 1.5 }, land: { h: 1.2, up: 1.6, down: 9, in: 3 }, over: { what: 'three fat tree stumps', at: 8, len: 7, w: 4.2, top: 1.8 } }),
  F({ id: 'q5', name: 'PINE FORK', part: 2, slow: ['a thick bush he bursts through (leaves on his helmet)', 'a pile of fir cones (they roll away)'] }),
  J({ id: 'q6', name: 'ROOT DROP', part: 2, drop: true, ramp: { len: 5, h: 0.8, w: 3.8, pow: 1.5, look: 'a small kicker of round roots, then the trail drops away' }, right: { D: 16, T: 1.35 } }),
  J({ id: 'q7', name: 'FALLEN TRUNK', part: 2, ramp: { len: 6.5, h: 1.8, w: 3.8, pow: 1.7, look: 'planks on two logs' }, right: { D: 18.5, T: 1.6 }, land: { h: 1.2, up: 1.6, down: 9, in: 3 }, over: { what: 'a huge fallen trunk lying across the trail', at: 8.8, len: 2.8, w: 12, top: 1.9 } }),
  { gap: 16 },
  J({ id: 'q8', name: 'LITTLE MOUNTAIN', part: 3, ramp: { len: 12, h: 3.2, w: 4.4, pow: 1.5, look: 'a little mountain of round mossy rock: he rides up its smooth back and jumps off the top' }, right: { D: 21, T: 1.75 }, land: { h: 1.4, up: 2.4, down: 11, in: 3 }, over: { what: 'round mossy boulders', at: 9, len: 6, w: 4.2, top: 2.0 } }),
  F({ id: 'q9', name: 'BROOK FORK', part: 3, ways: ['over flat round rocks', 'a wooden bridge', 'through the shallow water'], slow: ['a cold spring that spouts up (a big splash)', 'round wet stones (he bumps over them)'] }),
  J({ id: 'q10', name: 'OVER THE BROOK', part: 3, ramp: { len: 8, h: 2.2, w: 3.8, pow: 1.7, look: 'planks between two boulders' }, right: { D: 24.5, T: 1.9 }, land: { h: 1.3, up: 1, down: 10, in: 3.4 }, void: { id: 'brook-gap', kind: 'brook', from: 2.4, to: 19.6, under: 2.4 } }),
  { gap: 26 },
  J({ id: 'q11', name: 'WOODEN KICKER', part: 4, ramp: { len: 7, h: 2.0, w: 3.8, pow: 1.7, look: 'wooden kicker, a jump box of planks behind it' }, right: { D: 20, T: 1.7 }, table: { len: 9, down: 14 } }),
  F({ id: 'q12', name: 'BIRCH FORK', part: 4, slow: ['a sprinkler of the bike park (wet, he shakes his head)', 'a row of round hay rolls (they wobble aside)'] }),
  J({ id: 'q13', name: 'STEP-UP', part: 4, ramp: { len: 7, h: 1.9, w: 3.8, pow: 1.7, look: 'planks' }, right: { D: 20, T: 1.7 }, land: { h: 2.4, up: 0.8, flat: 5, down: 14, in: 3 }, over: { what: 'a hollow with round bushes and ferns', at: 8, len: 9, w: 4.2, top: 0.9 } }),
  J({ id: 'q14', name: 'THE BIG ONE', part: 4, big: true, ramp: { len: 16, h: 5.2, w: 6, pow: 1.8, look: 'the big wooden ramp of the bike park: planks on big round logs' }, right: { D: 48, T: 3.4 }, land: { h: 3.2, up: 1.6, down: 17, in: 5.4 }, void: { id: 'pond', kind: 'pond', from: 2, to: 41, under: 0 }, rings: [0.3, 0.55] }),
  { gap: 16, finish: true },
];
const G_AIR = { normal: 8.6, big: 5.6 };   // (a little softer than the earth's 9.8: toys float a bit)
const FORK = { offset: 6.4, out: 22, in: 66, len: 86, gate: 15, kick: { x: 24, len: 3.2, lip: 0.75, pow: 1.5, w: 2.3, D: 10.5, T: 0.85 }, bonus: { x: 45.5, len: 3.4, lip: 0.9, pow: 1.5, w: 2.4, D: 13, T: 0.95 }, slowAt: [42, 57] };   // (kick: the one jump of every path; bonus: the second one, only on the right path)
const HALF = { narrow: 1.65, wide: 2.25, path: 1.35, ease: 8 };   // (half the ridden width: between the questions, at jumps and splits, on a path of a fork)

// ---------- where everything is ----------
let q = 0; const jumps = [], forks = []; let log = null, finish = 0;
for (const E of SEQ) {
  if (E.gap) { if (E.log) log = { id: 'log', s0: q + E.log.in, s1: q + E.log.in + E.log.len }; q += E.gap; if (E.finish) finish = q; continue; }
  if (E.kind === 'jump') { const g = E.big ? G_AIR.big : G_AIR.normal; E.right.H = r3(g * E.right.T * E.right.T / 8);
    E.open = q; E.lip = q + RUNJ; E.foot = E.lip - E.ramp.len; E.landS = E.lip + E.right.D; jumps.push(E); q = E.landS + AFTER; }
  else { E.open = q; E.s0 = q + RUN; E.sOut = E.s0 + FORK.out; E.sIn = E.s0 + FORK.in; E.s1 = E.s0 + FORK.len; E.gate = E.s0 + FORK.gate; forks.push(E); q = E.sIn; }   // (the next question opens as the paths come together again)
}
const by = Object.fromEntries([...jumps, ...forks].map((E) => [E.id, E]));
const STOP = finish + 30, S0 = -40, S1 = Math.ceil(STOP + 45);
const W2 = by.q3.landS + 2, W3 = by.q7.landS + 6, W4 = by.q10.landS + 12;   // (the borders: the trees change over 30 to 40 m round them; the hollow tree lies just inside the pine forest)
const FORD = { id: 'q9', k: 2, x0: 47.5, x1: 62.5, depth: 0.75, water: 0.62 };   // (the right-hand path of the brook fork dips through the water; the two others stay up on rocks and on the bridge)

// ---------- bends: heading (degrees, + = he turns left). Only in the first half of a run-in: straight before every lip, over every flight, through every fork ----------
// each run-in has its own bends: [metres after the question opens, length, degrees]
// (linked: one bend runs straight into the next, so he swings from side to side, up the bowl on both)
const BENDS = { q1: [[-2, 15, 32], [12, 15, -36]], q2: [[0, 12, -15], [10, 21, 59]], q3: [[4, 23, -40]], q4: [[-4, 16, -34], [11, 16, 32]], q5: [[0, 12, 15], [10, 21, -59]], q6: [[4, 23, 42]], q7: [[-3, 15, 34], [11, 16, -34]],
  q8: [[-18, 15, 32], [-4, 16, -40], [11, 16, 32]], q9: [[0, 12, -15], [10, 21, 57]], q10: [[4, 23, -42]], q11: [[-23, 17, -34], [-7, 18, 42], [10, 17, -34]], q12: [[0, 12, -15], [10, 21, 61]], q13: [[4, 23, -42]], q14: [[-3, 14, 26], [10, 16, -24]] };
const bends = []; for (const [id, L] of Object.entries(BENDS)) for (const [a, len, deg] of L) bends.push({ s0: by[id].open + a, s1: by[id].open + a + len, deg });
bends.sort((a, b) => a.s0 - b.s0);
const headAt = (s) => bends.reduce((h, B) => h + B.deg * ss(B.s0, B.s1, s), 0);

// ---------- heights: the slope (metres down per metre), then moved so that the finish clearing lies at y = 2 and the pond at y = 0 ----------
const D6 = by.q6.lip, X9 = by.q9.s0;
const SLOPE = [[S0, 0], [-1, 0], [2.5, 0.6], [15, 0.6], [27, 0.09], [40, 0.07], [by.q2.s0, 0.075], [by.q3.lip, 0.07], [log.s0, 0.085], [by.q4.open + 20, 0.09], [by.q5.s0, 0.08], [by.q5.s1, 0.09], [D6 - 12, 0.06], [D6 - 0.2, 0.05], [D6 + 1.2, 0.45], [D6 + 6, 0.45], [D6 + 8.5, 0.22], [D6 + 17, 0.2], [D6 + 26, 0.06],
  [by.q7.lip, 0.07], [by.q8.open, 0.09], [by.q8.lip, 0.075], [X9, 0.07], [X9 + 38, 0.06], [X9 + 46, 0], [X9 + 63, 0], [X9 + 72, 0.08], [by.q10.lip, 0.055], [by.q10.landS + 8, 0.08], [by.q11.open, 0.05], [by.q11.lip, 0.045], [by.q12.open + 12, 0.1], [by.q12.s0, 0.06], [by.q12.s1, 0.055], [by.q13.lip - 8, 0.03], [by.q13.landS + 6, 0.05], [by.q14.open + 20, 0.05], [by.q14.foot - 4, 0], [S1, 0]];
const slopeAt = (s) => { for (let i = 1; i < SLOPE.length; i++) if (s <= SLOPE[i][0]) return SLOPE[i - 1][1] + (SLOPE[i][1] - SLOPE[i - 1][1]) * ss(SLOPE[i - 1][0], SLOPE[i][0], s); return 0; };
// dips: the whole trail goes down and up again, always two alike in a row (a slow rhythm; the rollers are the quick one): [question, metres after its run-in begins, length, depth]
const DIPS = [['q3', 3, 14, 0.6], ['q3', 17, 14, 0.6], ['q5', 1, 15, 0.65], ['q5', 16, 15, 0.65], ['q7', 0, 15, 0.6], ['q7', 15, 15, 0.6], ['q10', 3, 14, 0.6], ['q10', 17, 14, 0.6], ['q13', 3, 14, 0.65], ['q13', 17, 14, 0.65]];
const dips = DIPS.map(([id, at, len, depth]) => ({ s0: r3(by[id].open + at), s1: r3(by[id].open + at + len), depth })), dipAt = (s) => dips.reduce((h, D) => h + (s > D.s0 && s < D.s1 ? D.depth * (0.5 - 0.5 * Math.cos(2 * Math.PI * (s - D.s0) / (D.s1 - D.s0))) : 0), 0);
// how wide the trail is: narrow, so the forest is close; wider at the start, at jumps and at splits
const WIDE = [[S0, 24], ...jumps.map((E) => [E.foot - 3, E.landS + 5]), ...forks.map((E) => [E.s0 - 6, E.s0 + 26]), [finish - 14, S1]], halfAt = (s) => HALF.narrow + (HALF.wide - HALF.narrow) * Math.max(...WIDE.map(([a, b]) => ss(a - HALF.ease, a, s) * (1 - ss(b, b + HALF.ease, s))));
const rows = []; { let x = 0, y = 0, z = 0; const sub = 20; for (let s = S0; s <= S1; s++) { rows.push([x, y - dipAt(s), z, headAt(s), 0, halfAt(s)]); for (let k = 0; k < sub; k++) { const m = s + (k + 0.5) / sub, h = headAt(m) * DEG; x += Math.sin(h) / sub; z += Math.cos(h) / sub; y -= slopeAt(m) / sub; } } }
{ const base = rows[Math.round(finish - S0)][1], ox = rows[-S0][0], oz = rows[-S0][2]; for (const R of rows) { R[1] = R[1] - base + 2; R[0] -= ox; R[2] -= oz; } }   // (the start gate stands at x = 0, z = 0)
// the trail banks into its bends, like a bowl's side: at most 22 degrees; flat near lips, landings and forks
const flatAt = (s) => { let k = 1; for (const E of jumps) k *= 1 - ss(E.lip - 38, E.lip - 29, s) * (1 - ss(E.landS + 2, E.landS + 9, s)); for (const E of forks) k *= 1 - ss(E.s0 - 38, E.s0 - 29, s) * (1 - ss(E.sIn + 4, E.sIn + 14, s)); return k; };
rows.forEach((R, i) => { const s = S0 + i, dh = (headAt(s + 1) - headAt(s - 1)) / 2 * DEG, a = 12.5 * 12.5 * dh / 9.8; R[4] = Math.tan(cl(Math.atan(a) * 0.62, -22 * DEG, 22 * DEG)) * flatAt(s); });   // (+ = the right side higher: he turns left)
const Y = (s) => { const f = cl(s - S0, 0, rows.length - 1.001), i = Math.floor(f); return rows[i][1] + (rows[i + 1][1] - rows[i][1]) * (f - i); };

// ---------- ramps, landings, tables, rollers as height profiles over the centre line ----------
const features = [], prof = (n, f, len) => Array.from({ length: n + 1 }, (_, i) => [r3(len * i / n), r3(f(len * i / n))]);
for (const E of jumps) { const R = E.ramp, up = (x) => R.h * Math.pow(x / R.len, R.pow);
  if (E.table) { const T = E.table, L = R.len + T.len + T.down;
    features.push({ id: E.id + '-table', jump: E.id, kind: 'table', s0: E.foot, s1: E.foot + L, halfWidth: R.w / 2, lip: E.lip, tableEnd: E.lip + T.len, profile: prof(Math.round(L * 2), (x) => (x <= R.len ? up(x) : x <= R.len + T.len ? R.h : R.h * (1 - ss(0, T.down, x - R.len - T.len))), L) }); }
  else { features.push({ id: E.id + '-ramp', jump: E.id, kind: 'ramp', s0: E.foot, s1: E.lip, halfWidth: R.w / 2, profile: prof(Math.round(R.len * 3), up, R.len) }); if (E.drop) continue;
    const L = E.land, fl = L.flat || 0; features.push({ id: E.id + '-landing', jump: E.id, kind: 'landing', s0: E.landS - L.in - L.up, s1: E.landS - L.in + fl + L.down, halfWidth: E.big ? 3.2 : 2.25, profile: prof(Math.round((L.up + fl + L.down) * 2), (x) => L.h * (x < L.up ? (E.void || fl ? 1 : ss(0, L.up * 0.8, x)) : 1 - ss(0, L.down, x - L.up - fl)), L.up + fl + L.down) }); } }
// rollers: soft waves he pumps over (always in the first half of a run-in: the last 27 m before a lip or a split are calm)
const ROLL = [['q2', 3, 5], ['q4', 2, 5], ['q6', 5, 4], ['q8', -14, 4], ['q8', 9, 3], ['q9', 4, 5], ['q11', -17, 5], ['q12', 4, 5], ['q14', 2, 5]], WAVE = 5.5, RH = 0.4;
for (const [id, at, n] of ROLL) { const a = by[id].open + at; features.push({ id: id + '-rollers', kind: 'rollers', s0: a, s1: a + n * WAVE, halfWidth: HALF.narrow, profile: prof(n * 11, (x) => RH * (0.5 - 0.5 * Math.cos(2 * Math.PI * x / WAVE)), n * WAVE) }); }
features.sort((a, b) => a.s0 - b.s0); for (const f of features) for (const k of ['s0', 's1', 'lip', 'tableEnd']) if (f[k] != null) f[k] = r3(f[k]);

// ---------- voids (no ground under the flight), decks (planks or rock instead of sand), cuts (where the ground goes down to the gap or the pond) ----------
const voids = [], cuts = [], decks = [];
decks.push({ id: 'rock-start', kind: 'stone', s0: 0.6, s1: 25, halfWidth: HALF.wide, note: 'the start: a smooth steep slab of rock (31 degrees) between boulders; it brings him to 16 m/s' });
for (const E of jumps) if (E.void) { const V = E.void, a = E.lip + V.from, b = E.lip + V.to, pond = V.kind === 'pond', wy = pond ? 0 : r3(Y(b) - V.under);   // (water level)
  voids.push({ id: V.id, kind: V.kind, jump: E.id, s0: r3(a), s1: r3(b), water: wy, bottom: r3(wy - 1.2) });
  cuts.push(pond ? { id: V.id, s0: r3(a + 1), s1: r3(b - 1), bank: 4, y: -1.4, half: 22 } : { id: V.id, s0: r3(a + 1.2), s1: r3(b - 1.2), bank: 1.4, y: r3(wy - 1), half: 13 }); }
decks.push({ id: 'boardwalk', kind: 'wood', s0: r3(by.q10.landS + 13), s1: r3(by.q11.foot - 1), halfWidth: HALF.narrow, note: 'the winding boardwalk between the birches: planks across, round log edges, low posts' });
decks.push({ id: 'brook-rocks', kind: 'stone', k: 0, s0: r3(X9 + FORD.x0), s1: r3(X9 + FORD.x1), halfWidth: HALF.path, note: 'left path: flat round rocks that lie close together, the water runs round them' });
decks.push({ id: 'brook-bridge', kind: 'wood', k: 1, s0: r3(X9 + FORD.x0), s1: r3(X9 + FORD.x1), halfWidth: HALF.path, note: 'middle path: a low wooden bridge with a round back (0.6 m higher in the middle) on round posts, no railing higher than 0.5 m' });
decks.push({ id: 'brook-ford', kind: 'water', k: 2, s0: r3(X9 + FORD.x0 + 3), s1: r3(X9 + FORD.x1 - 3), halfWidth: HALF.path, note: 'right path: it dips through the shallow water (13 cm deep)' });

// ---------- the brook: from its waterfall down the left side of the trail, under the three paths of the fork, along the right side and through the gap of q10 ----------
// [s, d, half width]: a smooth curve through these points; the water runs downhill all the way
const g10 = voids.find((v) => v.id === 'brook-gap'), BR = [[by.q8.open - 6, -19, 1.6], [by.q8.open + 6, -11, 1.5], [by.q8.open + 24, -8.6, 1.5], [by.q8.lip - 14, -7.6, 1.5], [by.q8.lip + 10, -7.2, 1.6], [by.q8.landS + 14, -8.4, 1.6], [by.q9.open + 34, -9.4, 1.7], [X9 + 4, -12, 1.8], [X9 + 22, -16, 2], [X9 + 38, -17, 2.2], [X9 + 50.5, -15, 3.2], [X9 + 55, -9.5, 5.2], [X9 + 55, 0, 5.6], [X9 + 55, 9.5, 5.2],
  [X9 + 61.5, 14.5, 3], [X9 + 74, 13, 2], [X9 + 88, 9.4, 1.7], [by.q10.lip - 30, 7.6, 1.6], [by.q10.lip - 8, 7.4, 1.7], [by.q10.lip + 5, 7.2, 2.4], [by.q10.lip + 11, 2, 5]];
const brook = { rows: [], depth: 0.55, bank: 1.7, note: 'rows: s, d, water level y, half the width of the water. Up to its last row it is a stream beside the trail, then it is the water of the gap (voids: brook-gap)' };
{ const cr = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t), pts = []; for (let i = 0; i < BR.length - 1; i++) { const P = [BR[Math.max(0, i - 1)], BR[i], BR[i + 1], BR[Math.min(BR.length - 1, i + 2)]], n = Math.max(2, Math.round(Math.hypot(P[2][0] - P[1][0], P[2][1] - P[1][1]) / 2)); for (let k = 0; k < n; k++) pts.push([0, 1, 2].map((c) => cr(P[0][c], P[1][c], P[2][c], P[3][c], k / n))); } pts.push(BR[BR.length - 1].slice());
  const cross = Y(X9 + 55) - FORD.water; let y = 1e9; for (const p of pts) { const inFork = p[0] > X9 + 42 && p[0] < X9 + 67; let want = inFork ? cross : Y(p[0]) - 0.75; if (p[0] < X9 + 43) want = Math.max(want, cross); if (p[0] > by.q10.lip + 1) want = g10.water; y = Math.min(y, Math.max(want, g10.water)); brook.rows.push([r3(p[0]), r3(p[1]), r3(y), r3(p[2])]); } }

// ---------- the ground beside the trail: height over the trail at these distances from its edge ----------
const stations = [0, 3, 7, 12, 20, 35, 60, 110], K = (s, left, right) => ({ s: r3(s), left, right }), WOOD = [0, 0.25, 0.8, 1.7, 3.2, 6, 10, 14], FLAT = [0, 0, 0.1, 0.3, 0.8, 2.4, 6, 11];
const keys = [
  K(S0, FLAT, FLAT), K(-3, FLAT, FLAT), K(6, [0, 1.3, 2.6, 3.4, 4.2, 6, 9, 12], [0, 1.2, 2.3, 2.6, 2.4, 1, -1, -2]), K(18, [0, 1.1, 2.4, 3.6, 5, 7.5, 11, 15], [0, 0.9, 1.6, 1.6, 0.6, -2, -4, -4]), K(34, [0, 0.1, 0.5, 1.4, 3, 6, 10, 15], [0, 0, -0.3, -0.8, -2, -4, -5, -4]), K(by.q2.open, [0, 0.2, 0.7, 1.6, 3.2, 6, 10, 14], [0, 0, -0.3, -0.9, -2.2, -4.5, -6, -5]), K(by.q2.s1, [0, 0.1, 0.5, 1.2, 2.4, 5, 8, 12], [0, 0.1, 0.3, 0.6, 1, 1.6, 2, 3]),
  K(log.s0 + 7, [0, 0.5, 1.6, 2.8, 4.6, 8, 12, 16], [0, 0.4, 1.3, 2.2, 3.6, 6, 9, 12]), K(by.q5.s0, WOOD, [0, 0.2, 0.6, 1.2, 2.2, 4, 7, 10]), K(by.q6.landS, [0, 0.5, 1.6, 3, 5.4, 9, 13, 17], [0, 0.1, 0.2, 0.2, -0.4, -2, -4, -4]), K(by.q7.lip, WOOD, WOOD),
  K(by.q8.open - 4, [0, 0, -0.1, 0.6, 3.4, 9, 14, 18], [0, 0.4, 1.4, 2.8, 5, 8, 11, 14]), K(by.q8.landS, [0, 0, 0, 0.6, 2.4, 6, 10, 14], [0, 0.4, 1.5, 3, 5.4, 9, 12, 15]), K(X9 + 55, [0, 0, 0.1, 0.8, 2.4, 5, 8, 12], [0, 0, 0.1, 0.6, 1.8, 4, 7, 11]), K(by.q10.lip, [0, 0.3, 1.2, 2.4, 4.4, 8, 12, 16], [0, 0, 0, 0.4, 1.6, 4, 7, 11]),
  K(by.q11.open, [0, -0.15, -0.2, 0, 0.6, 2.4, 6, 10], [0, -0.15, -0.3, -0.4, -0.2, 1, 3, 6]), K(by.q12.s0, [0, 0.1, 0.5, 1.1, 2, 4, 7, 11], [0, 0, -0.2, -0.6, -1.4, -2.4, -2, 1]), K(by.q13.landS, FLAT, FLAT), K(by.q14.foot, [0, 0, 0, 0.2, 0.7, 2.6, 7, 13], [0, 0, 0, 0.2, 0.7, 2.6, 7, 13]), K(STOP + 14, [0, 0, 0, 0, 0.3, 2.4, 7, 13], [0, 0, 0, 0, 0.3, 2.4, 7, 13])];
Object.assign(log, { s0: r3(log.s0), s1: r3(log.s1), inner: 3.05, axis: 1.75, outer: 3.95, note: 'a huge hollow tree that has fallen along the trail: he rides through it. A round tube, inner radius clear, its middle line this high over the trail; the trail runs on inside it (the camera flies through at about 2.8 m)' });

// ---------- keep-out ----------
const boxes = []; for (const E of jumps) { const top = Math.max(...[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6].map((u) => (1 - u) * (Y(E.lip) + E.ramp.h) + u * Y(E.landS) + 4 * E.right.H * u * (1 - u) - Y(E.lip + u * E.right.D)));
  boxes.push({ id: E.id + '-air', s0: r3(E.foot - 9), s1: r3(E.landS + 8), half: E.big ? 6.5 : 3.9, bottom: 2.2, top: r2(top + (E.big ? 7 : 5)), note: 'his flight and the camera behind him' }); }
const keepOut = { small: 0.2, trunk: 1.2, crown: 0.6, outer: 1.5, inside: 3.4, height: 5.8, sightTop: 1.4, boxes, bends: bends.filter((B) => Math.abs(B.deg) >= 20).map((B) => ({ s0: r3(B.s0 - 4), s1: r3(B.s1 + 3), side: B.deg > 0 ? -1 : 1, deg: B.deg })),
  note: 'metres from the outer edge of the trail border (T.edge(s) = half width + border; in a fork from the nearest path) to the nearest part of a piece. Under 1 m high: small. Anything higher that stands on the ground (a trunk, a rock, a post): trunk. A crown or a branch between 1.6 m and height: crown. bends: on the inner side (side -1 = left, 1 = right) anything higher than sightTop stays inside metres away, so he sees where the trail goes; on the outer side crowns stay outer metres away (the camera swings out there). boxes: along s, |d| under half, between bottom and top over the trail: nothing at all, except the piece the jump goes over (jumps[].over, under bottom) and the rings. blocked(s, d, r, top, bottom) in mtb_course.py and mtb2track.js answers all of this; ask it twice for a tree: the trunk, and the crown with its own radius and bottom' };

// ---------- the set pieces: where the big things stand ----------
const P = (id, part, lane, s, d, size, note, o = {}) => ({ id, part, lane, s: r3(s), d, size, note, ...o });   // (size: width, height, length in metres; the front faces the trail unless face says so)
const at = (id, k = 'open') => by[id][k], mid = (D) => (D.s0 + D.s1) / 2, len = (D) => r3(D.s1 - D.s0), deckOf = (id) => decks.find((x) => x.id === id);
const sets = [
  P('start-gate', 1, 'B', 0, 0, [8.6, 5.2, 1.2], 'log start gate: posts outside |d| 3.2, free height 4 m, no text (the code draws START on a cloth)'),
  P('hut', 1, 'B', -25, -2.6, [6, 5.6, 5], "the forester's hut, right behind the riders in the menu (the menu looks back at them; a phone sees only about |d| 6 there)", { face: '+s' }),
  P('start-clearing', 1, 'B', -18, 0, [34, 6, 30], 'round the hut: a pile of firewood, a chopping block, a bench, a lantern, bikes leaning on a rack; all behind s -8 or outside |d| 4'),
  P('q1-logs', 1, 'D', at('q1', 'lip') + 7.2, 0, [3.8, 1.8, 4.6], 'the low pile of logs he jumps over: nothing higher than 1.8 m'),
  P('rock-start', 1, 'D', 13, 0, [16, 7, 26], 'the rock start: big round boulders with moss caps left and right of the steep slab (|d| over 3.2), a chute he shoots down; the slab itself is built by the code'),
  P('fence', 1, 'C', at('q2') + 34, 5.4, [0.4, 1, 30], 'a wooden fence along the right side, wild flowers, a view over the valley behind it'),
  P('log', 2, 'C', log.s0 + 7, 0, [7.9, 5.7, 14], 'the huge hollow fallen tree he rides through: see log. Roots at the front end, moss on top, small mushrooms, light through two knot holes'),
  P('stumps', 2, 'C', at('q4', 'lip') + 8, 0, [4.2, 1.8, 7], 'he jumps over them'),
  P('old-tree', 2, 'C', at('q5') + 40, -7.2, [4, 9, 4], 'an old fat tree with a knot hole and big roots'),
  P('root-drop', 2, 'C', at('q6', 'lip') + 3.4, 0, [6.5, 3.4, 8], 'thick round roots down the steep bank under the drop, left and right of the ridden strip and in it: under the flight nothing higher than 0.4 m over the ground'),
  P('trunk', 2, 'C', at('q7', 'lip') + 8.8, 0, [12, 1.9, 2.8], 'the fallen trunk lying across the trail, moss, one branch stump pointing up outside |d| 4'),
  P('waterfall', 3, 'D', at('q8') - 8, -20.5, [11, 6.5, 6], 'the small waterfall where the brook begins: round rocks, the water falls 4 m into a pool; seen from the end of the pine forest', { face: '+d' }),
  P('boulders', 3, 'D', at('q8') + 40, 6.6, [6, 3.6, 60], 'big round mossy boulders left and right, from q8 to q10 (the exact places come from the layout)'),
  P('q8-mountain', 3, 'D', at('q8', 'lip') - 6, 0, [9, 3.6, 12], 'the little mountain: round rock left and right of the ridden back (the code builds the ridden strip, 4.4 m wide), moss on its shoulders, a small pine on one side; nothing over 0.5 m above the ridden strip within |d| 3.4'),
  P('q8-rocks', 3, 'D', at('q8', 'lip') + 8.5, 0, [4.2, 2, 6], 'round boulders he jumps over'),
  P('brook-rocks', 3, 'D', mid(deckOf('brook-rocks')), -FORK.offset, [3.6, 0.8, len(deckOf('brook-rocks'))], 'left path of the brook fork: flat rocks (the ridden top is flat and level with the trail)'),
  P('brook-bridge', 3, 'D', mid(deckOf('brook-bridge')), 0, [3.8, 1.1, len(deckOf('brook-bridge'))], 'middle path: the wooden bridge'),
  P('brook-ford', 3, 'D', X9 + 55, FORK.offset, [6, 0.6, 14], 'right path: pebbles and reeds left and right of the shallow water'),
  P('brook-gap', 3, 'D', at('q10', 'lip') + 11, 0, [30, 4, 18], 'the little valley he flies over: rocks on both banks, reeds, a second tiny waterfall on the right'),
  P('boardwalk', 4, 'D', mid(decks[0]), 0, [4.4, 0.9, len(decks[0])], 'planks by the code; edge logs, posts, reeds beside it'),
  P('jump-box', 4, 'D', at('q11', 'lip') + 4.5, 0, [4, 2, 23], 'kicker, box and down ramp of q11 (see features q11-table)'),
  P('step-up', 4, 'D', at('q13', 'landS') - 3.4, 0, [4.8, 2.4, 1.6], 'the log wall at the front of the raised landing'),
  P('fork-kick', 1, 'D', by.q2.s0 + FORK.kick.x, 0, [2.6, 0.75, 3.2], 'the small wooden kicker: one on every path of every fork (12 of them, see fork.kick), and the same one again as the second jump of a right path (fork.bonus)'),
  P('big-ramp', 4, 'B', at('q14', 'lip') - 8, 0, [10, 5.2, 16], 'the big wooden ramp: ridden surface 6 m wide, 2 m more on each side for logs, ladders and bunting; nothing over 1 m above the ridden surface within |d| 4.4'),
  P('big-rings', 4, 'B', at('q14', 'lip') + 20, 0, [11, 11, 14], 'Ring_big_1 and Ring_big_2: hoops of bent branches with leaves that light up, see jumps q14 rings (each with its origin in the middle of the ring)'),
  P('pond', 4, 'D', at('q14', 'lip') + 21, 0, [46, 1.5, 40], 'the forest pond: water by the code; water lilies, reeds, a small jetty'),
  P('finish-clearing', 4, 'B', finish + 6, 0, [44, 8, 60], 'log finish gate at finish.s (posts outside |d| 3.4, at most 8 m high, node FinishPlate: the code draws FINISH on it), two log stands left and right (|d| 8..15), bunting without signs, the stump podium at finish.podium'),
  P('far', 4, 'B', 0, 0, [0, 0, 0], 'the far forest: rounded hills with treetops, flat shapes near the haze colour, 160 to 320 m out, all round')];

// ---------- the four parts of the one forest ----------
const parts = [
  { id: 1, name: 'Forest Edge', s0: S0, s1: W2, trees: 'round leafy trees, bushes, flowers, a fence', wall: 'open: trees stand in groups, long views to the right' }, { id: 2, name: 'Pine Forest', s0: W2, s1: W3, trees: 'tall pines close on both sides, ferns, small mushrooms, stumps', wall: 'both sides are walls of trunks and branches' },
  { id: 3, name: 'Brook and Rocks', s0: W3, s1: W4, trees: 'pines and round trees mixed, mossy boulders, reeds', wall: 'the brook opens one side, rocks close the other' }, { id: 4, name: 'Birch Park', s0: W4, s1: S1, trees: 'light birches, tall grass, then the open clearing of the bike park', wall: 'light and airy, then open' }].map((w) => ({ ...w, s0: r3(w.s0), s1: r3(w.s1) }));

const doc = { name: 'Toy Trail', version: VERSION, made: '2026-12-22 by C2 (blender/mtb2/course.cjs)', changes: "v4: the wooden bridge of the brook fork has a round back, 0.6 m higher in the middle (see bridge); nothing else moved. v3 (Michal's older wishes): the question of a jump opens in the air; steep rock start (s 0..27, he starts 11 m higher); linked S-bends with rollers; q8 is a little mountain of rock; every path of a fork has one jump, the right one a second (forks are 16 m longer, the brook crosses 16 m later); no animals; one flight per jump" + '. v2: one green forest in four parts instead of four worlds (no meadow village, no cave, no beach); trail 3.3 m wide (4.5 m at jumps and splits); 31 m straight before every lip and split; rollers, dips, a brook. v1: the first course',
  frame: { up: '+Y', units: 'metres', start: 'the start gate stands at (0, y, 0); the ride goes towards +Z', pond: 'y = 0', s: 'metres along the centre line, 0 at the start gate', d: 'metres to the RIGHT of the centre line as he rides (left is negative)', heading: 'degrees, 0 = +Z, + = he turns left (towards +X)',
    place: 'x = X(s) - cos(heading) d, z = Z(s) + sin(heading) d; X, Y, Z from line, straight between its rows', blender: 'game (x, y, z) = Blender (x, -z, y); use the standard glTF exporter with +Y up. Pieces are modelled at the origin (bottom centre) and placed by the code; only a piece made for one place (hollow tree, bridge, big ramp) may be exported in world position, and then says so' },
  layout: 'layout-<part>.json: a list of { piece, s, d, up, turn, scale, colour }. s, d as above; up = metres over the ground (leave out: it stands on the ground, the code finds the height); turn = degrees, 0 = its front looks at the trail; scale = one number; colour = which colour variant. s and d instead of x and z on purpose: when the course gets a new version, everything slides along with it. The rows of trees and plants are placed by the code (it knows the camera and the triangle limit): the lanes only deliver the pieces, a layout is for the special places',
  ride: { run: RUN, runJump: RUNJ, straight: STRAIGHT, pace: PACE, answer: { total: 9, note: 'forks: the question opens at forks[].open, on the run-in, about 5.3 s before the split; the last metres go in slow motion until his 9 s are over. Jumps: the question opens as he leaves the lip; the flight goes in slow motion, so slowly that he lands when the 9 s are over' } },
  trail: { halfWidth: HALF.narrow, wide: HALF.wide, pathHalfWidth: HALF.path, border: { width: 0.5, height: 0.24 }, note: 'the ridden strip, then a raised round border on both sides (code builds both). In a bend the outer side stands up to 22 degrees higher, like a bowl. Half the ridden width at s is the last column of line.rows. Ride surface height = Y(s) + bank(s) * d + the features over it' },
  start: { from: -14, gate: 0, riders: -4, slots: [-1.65, -0.55, 0.55, 1.65], platform: [-12, -1], note: "the trail begins at from: behind it is the forester's clearing, things may stand right across the line there" }, finish: { s: r3(finish), stop: r3(STOP), podium: r3(STOP + 8) },
  parts, dips, ford: { ...FORD, note: 'in fork id, on path k, from s0 + x0 to s0 + x1 the path goes down by depth; the brook there stands water metres under the trail' },
  bridge: { id: FORD.id, k: 1, x0: FORD.x0, x1: FORD.x1, rise: 0.6, note: 'in fork id, on path k, x = s - s0 from x0 to x1: the path goes up by rise * sin(pi * (x - x0) / (x1 - x0)) squared, so it begins and ends flat' },
  jumps: jumps.map((E) => ({ id: E.id, q: +E.id.slice(1), name: E.name, part: E.part, from: r3(E.open), open: r3(E.lip), foot: r3(E.foot), lip: r3(E.lip), landS: r3(E.landS), ramp: E.ramp, right: E.right, ...(E.drop ? { drop: true } : E.table ? { table: E.table } : { land: E.land }), ...(E.over ? { over: { ...E.over, s: r3(E.lip + E.over.at) } } : {}), ...(E.void ? { void: E.void.id } : {}),
    ...(E.big ? { big: true } : {}), stars: E.rings ? [] : [0.3, 0.5, 0.7], ...(E.rings ? { rings: E.rings.map((u) => ({ u, inner: 4.2, outer: 5.2 })) } : {}) })),
  forks: forks.map((E) => ({ id: E.id, q: +E.id.slice(1), name: E.name, part: E.part, open: r3(E.open), s0: r3(E.s0), sOut: r3(E.sOut), sIn: r3(E.sIn), s1: r3(E.s1), gate: r3(E.gate), slow: E.slow, ...(E.ways ? { ways: E.ways } : {}) })),
  fork: { ...FORK, kick: { ...FORK.kick, H: r3(G_AIR.normal * FORK.kick.T ** 2 / 8) }, bonus: { ...FORK.bonus, H: r3(G_AIR.normal * FORK.bonus.T ** 2 / 8) }, paths: 'k 0 = left = magenta triangle, 1 = middle = gold circle, 2 = right = royal blue square',
    note: 'distances from s0. The three paths run straight, offset metres apart, between out and in; the gates (one per path, 3.4 m wide inside, 4.4 m high, the shape on top) stand at gate. All three are equally long and each has one jump at kick.x. Until he has chosen, the paths look the same (at the brook fork each has its own way over the water, always the same); then the right one gets a second jump (bonus.x) and stars, each of the two others the two funny things in slow, at slowAt' },
  features, voids, decks, log, brook, ground: { stations, keys, cuts, island: 0.4, note: 'height of the ground over the trail at these distances from the trail edge, per place s (soft between the keys); cuts pull it down to y; the brook digs its own bed' },
  keepOut, sets, bends: bends.map((B) => ({ s0: r3(B.s0), s1: r3(B.s1), deg: B.deg })), line: { s0: S0, step: 1, columns: ['x', 'y', 'z', 'heading', 'bank', 'half'], rows: rows.map((R) => R.map((v, i) => Math.round(v * (i === 4 ? 1e4 : 1e3)) / (i === 4 ? 1e4 : 1e3))) } };

(async () => {
  const src = fs.readFileSync(path.join(GAME, 'mtb2track.js'), 'utf8'), { makeTrack } = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64')), T = makeTrack(doc);
  // points for the Python twin (and for anybody who writes his own reader) to check against
  doc.check = [[0, 0], [37.3, 1.5], [by.q1.lip - 1, 0], [by.q2.s0 + 26, -6.4], [by.q2.s0 + 12.5, 3], [W2 + 40, -20], [by.q6.lip + 4, 4], [by.q8.lip - 14, -7.6], [X9 + 55, 6.4], [X9 + 55, 3.1], [12, 4], [by.q10.lip + 10, 0], [W4 + 30, 25], [by.q13.lip + 8, 0], [by.q14.landS, -3], [finish, 12]].map(([s, d]) => { const p = T.pos(s, d); return { s: r3(s), d, x: r3(p.x), z: r3(p.z), ride: r3(T.ride(s, d)), ground: r3(T.ground(s, d)) }; });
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
  for (const B of doc.bends) for (const E of doc.forks) if (B.s1 > E.s0 - STRAIGHT + 0.01 && B.s0 < E.sIn + 3) bad.push(`bend ${B.s0}..${B.s1} in fork ${E.id}`);
  for (const [what, L] of [['rollers', doc.features.filter((f) => f.kind === 'rollers')], ['dip', doc.dips]]) for (const f of L) for (const E of [...doc.jumps, ...doc.forks]) { const e = E.lip ?? E.s0; if (f.s1 > e - 27 && f.s0 < (E.landS ?? E.sIn)) bad.push(`${what} ${f.s0}..${f.s1} too late before ${E.id}`); }
  let minR = 1e9, hMin = 0, hMax = 0; for (let s = S0; s < S1; s += 0.5) { const c = Math.abs(headAt(s + 0.5) - headAt(s - 0.5)) * DEG; if (c > 1e-6) minR = Math.min(minR, 1 / c); hMin = Math.min(hMin, headAt(s)); hMax = Math.max(hMax, headAt(s)); }
  for (const S2 of sets) if (S2.d && !/clearing|fence|boulders|brook|waterfall/.test(S2.id)) { const why = T.blocked(S2.s, S2.d, Math.min(S2.size[0], S2.size[2]) / 2, S2.size[1]); if (why) bad.push(`set ${S2.id}: ${why}`); }
  for (const [n, K] of [['kick', FORK.kick], ['bonus', FORK.bonus]]) { const lip = K.x + K.len; if (lip + K.D > (n === 'kick' ? FORK.slowAt[0] - 2 : FORK.in)) bad.push(`fork ${n}: lands too late`); if (K.x < FORK.out) bad.push(`fork ${n}: before the paths are apart`); }
  { let last = 1e9; for (const [s, d, y, w] of doc.brook.rows) { if (y > last + 1e-6) bad.push('the brook runs uphill at ' + s); last = y; const e = Math.abs(d) - T.halfAll(s) - w; if (e < 0.7 && !(s > X9 + 42 && s < X9 + 67) && s < by.q10.lip - 2) bad.push(`the brook touches the trail at s ${s}: ${r2(e)}`); if (y > T.y(s) - 0.4) bad.push(`the brook stands too high at s ${s}: ${r2(y - T.y(s))}`); } }
  console.log(out.join('\n')); console.log('parts', parts.map((w) => `${w.name} ${w.s0}..${w.s1}`).join(' | ')); console.log('questions', [...doc.jumps, ...doc.forks].sort((a, b) => a.q - b.q).map((E) => `${E.id} ${E.from ?? E.open}>${r2(E.lip ?? E.s0)}`).join('  '));
  console.log('finish', finish, 'stop', STOP, 'start height', r2(Y(0)), 'tightest bend R', r2(minR), 'heading', r2(hMin), r2(hMax), 'brook', doc.brook.rows.length, 'rows', doc.brook.rows[0][2], '>', doc.brook.rows.at(-1)[2], 'json KB', Math.round(js.length / 1024), 'grey', JSON.stringify(grey));
  console.log(bad.length ? 'BAD\n' + [...new Set(bad)].join('\n') : 'all checks fine');
})();
