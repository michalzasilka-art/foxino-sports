// blender/mtb2/course.cjs: TOY TRAIL (the new Mountain Bike) as data (COURSE.json) and as a grey reference model (course-grey.glb).
//   node blender/mtb2/course.cjs [extra out dir]      no dependencies; writes blender/mtb2/COURSE.json + course-grey.glb, sports/snow/models/mtb2/course.json
//   and, when given, COURSE.json + course-grey.glb + mtb_course.py into the extra folder (the shared notes folder the Blender lanes read).
// The game (sports/snow/mtb2.js) rides exactly these numbers; the maths is sports/snow/mtb2track.js, for Python: mtb_course.py beside this file.
// VERSION 1 (22 Dec 2026, C2): four worlds from the hill to the beach, 14 questions (10 jumps, 4 forks).
const fs = require('fs'), path = require('path');
const VERSION = 1, HERE = __dirname, GAME = path.join(HERE, '../../sports/snow');
const r3 = (v) => Math.round(v * 1000) / 1000, r2 = (v) => Math.round(v * 100) / 100, DEG = Math.PI / 180;
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ss = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// ---------- the ride, in its one fixed order ----------
const RUN = 62;          // metres from the place where a question opens to the lip (or the split): at least 5 s at the run-in pace
const AFTER = 6;         // metres from a landing to the next question
const PACE = { start: 9, run: 11.6, quick: 14.8, boost: 15.6, slowPath: 7.6, wobble: 8.6,
  note: 'metres per second along the line: run = riding up to a question (the reading pace), quick = after a right answer until the lip, boost = the right path of a fork and after it, slowPath = a wrong path, wobble = just after a wrong jump. In a flight he goes D / T' };
// a flight: T seconds, H metres (the arc over the straight line from lip to landing, H = g T^2 / 8), D metres. right = he knew the word, wrong = he did not
const J = (o) => ({ kind: 'jump', ...o }), F = (o) => ({ kind: 'fork', ...o });
const SEQ = [
  { gap: 22 },   // (the start gate at s = 0; the first question opens here)
  J({ id: 'q1', name: 'HAY CART', world: 1, ramp: { len: 6, h: 1.5, w: 3.8, pow: 1.7, look: 'planks' }, right: { D: 15, T: 1.4 }, wrong: { D: 15, T: 1.2 }, land: { h: 1.2, up: 2.4, down: 9, in: 3 }, over: { what: 'hay cart', at: 7.2, len: 4.6, w: 3.4, top: 1.9 } }),
  F({ id: 'q2', name: 'MEADOW FORK', world: 1, slow: ['mud puddle (a splash, brown spots on him)', 'sheep in the way (they hop aside)'] }),
  J({ id: 'q3', name: 'TABLE TOP', world: 1, ramp: { len: 7, h: 1.9, w: 4.4, pow: 1.7, look: 'grass mound, wooden lip' }, right: { D: 18.5, T: 1.65 }, wrong: { D: 7, T: 0.9 }, table: { len: 10, down: 11 } }),
  { gap: 21, log: { in: 5, len: 14 } },
  J({ id: 'q4', name: 'STUMP JUMP', world: 2, ramp: { len: 6, h: 1.7, w: 3.8, pow: 1.7, look: 'half logs' }, right: { D: 16, T: 1.5 }, wrong: { D: 16, T: 1.27 }, land: { h: 1.2, up: 1.6, down: 9, in: 3 }, over: { what: 'three fat tree stumps with faces', at: 8, len: 7, w: 4.4, top: 1.8 } }),
  F({ id: 'q5', name: 'FOREST FORK', world: 2, slow: ['a deep pile of leaves (he bursts out, leaves on his helmet)', 'sticky honey from a fallen beehive'] }),
  J({ id: 'q6', name: 'GIANT MUSHROOM', world: 2, ramp: { len: 6, h: 1.4, w: 4.2, pow: 1.25, look: 'a root ramp up onto a giant mushroom cap', cap: { r: 2.7 } }, right: { D: 19, T: 1.95 }, wrong: { D: 11, T: 1.15 }, land: { h: 1.0, up: 10, down: 12, in: 3.5 } }),
  J({ id: 'q7', name: 'THE BROOK', world: 2, ramp: { len: 6.5, h: 1.8, w: 3.8, pow: 1.7, look: 'planks and stones' }, right: { D: 18, T: 1.6 }, wrong: { D: 18, T: 1.36 }, land: { h: 1.2, up: 0.8, down: 9, in: 3 }, void: { id: 'brook', kind: 'brook', from: 2.6, to: 14.2, under: 1.9 } }),
  { gap: 16 },
  J({ id: 'q8', name: 'CRYSTAL RAMP', world: 3, ramp: { len: 7, h: 1.9, w: 3.8, pow: 1.7, look: 'one big flat crystal' }, right: { D: 18, T: 1.6 }, wrong: { D: 18, T: 1.36 }, land: { h: 1.2, up: 2.4, down: 9, in: 3 }, over: { what: 'a cluster of short round crystals', at: 8.5, len: 6, w: 4.4, top: 2.0 } }),
  F({ id: 'q9', name: 'CAVE FORK', world: 3, slow: ['a cold puddle (glowing splash)', 'a mine cart rolling along in front of him'] }),
  J({ id: 'q10', name: 'UNDERGROUND LAKE', world: 3, ramp: { len: 8, h: 2.2, w: 3.8, pow: 1.7, look: 'mine track bent upwards' }, right: { D: 24, T: 2.0 }, wrong: { D: 24, T: 1.7 }, land: { h: 1.3, up: 1, down: 10, in: 3.4 }, void: { id: 'lake', kind: 'lake', from: 2.4, to: 19.6, under: 2.4 } }),
  { gap: 26 },
  J({ id: 'q11', name: 'DUNE JUMP', world: 4, ramp: { len: 9, h: 2.1, w: 6, pow: 1.6, look: 'a smooth sand dune' }, right: { D: 20, T: 1.75 }, wrong: { D: 7, T: 0.9 }, table: { len: 9, down: 14 } }),
  F({ id: 'q12', name: 'BEACH FORK', world: 4, slow: ['a big sandcastle (it falls over him, a bucket on the helmet)', 'the edge of the sea (a wave, a splash)'] }),
  J({ id: 'q13', name: 'PIER JUMP', world: 4, ramp: { len: 7, h: 1.9, w: 3.8, pow: 1.7, look: 'the pier planks bent upwards' }, right: { D: 20, T: 1.75 }, wrong: { D: 20, T: 1.48 }, land: { h: 0.9, up: 1, down: 8, in: 2.4 }, void: { id: 'pier-gap', kind: 'sea', from: 1.6, to: 16.6, under: 0 }, over: { what: 'a small sailing boat, its mast folded', at: 9, len: 5, w: 2.6, top: 0.6 } }),
  J({ id: 'q14', name: 'THE BIG ONE', world: 4, big: true, ramp: { len: 16, h: 5.2, w: 6, pow: 1.8, look: 'a mega ramp: striped toy planks on big round posts' }, right: { D: 48, T: 3.5 }, wrong: { D: 48, T: 2.9 }, land: { h: 3.2, up: 1.6, down: 17, in: 5.4 }, void: { id: 'lagoon', kind: 'sea', from: 2, to: 41, under: 0 }, rings: [0.3, 0.55] }),
  { gap: 16, finish: true },
];
const G_AIR = { normal: 8.6, big: 5.6 };   // (a little softer than the earth's 9.8: toys float a bit)
const FORK = { offset: 7, out: 24, in: 50, len: 70, gate: 17, bonus: { x: 29, len: 3.4, lip: 0.85, pow: 1.5, w: 2.4, D: 13, T: 0.95 }, slowAt: [28, 44] };

// ---------- where everything is ----------
let q = 0; const jumps = [], forks = []; let log = null, finish = 0;
for (const E of SEQ) {
  if (E.gap) { if (E.log) log = { id: 'log', s0: q + E.log.in, s1: q + E.log.in + E.log.len }; q += E.gap; if (E.finish) finish = q; continue; }
  if (E.kind === 'jump') { const g = E.big ? G_AIR.big : G_AIR.normal; for (const k of ['right', 'wrong']) E[k].H = r3(g * E[k].T * E[k].T / 8);
    E.open = q; E.lip = q + RUN; E.foot = E.lip - E.ramp.len; E.landS = E.lip + E.right.D; jumps.push(E); q = E.landS + AFTER; }
  else { E.open = q; E.s0 = q + RUN; E.sOut = E.s0 + FORK.out; E.sIn = E.s0 + FORK.in; E.s1 = E.s0 + FORK.len; E.gate = E.s0 + FORK.gate; forks.push(E); q = E.sIn; }   // (the next question opens as the paths come together again)
}
const by = Object.fromEntries([...jumps, ...forks].map((E) => [E.id, E]));
const STOP = finish + 30, S0 = -40, S1 = Math.ceil(STOP + 45);
const W2 = log.s0 + 7, W3 = by.q8.open - 10, W4 = by.q11.open - 20;   // (the borders: inside the log; the cave's mouth; the cave's end)

// ---------- bends: heading (degrees, + = he turns left). Straight for 24 m before every lip, over every flight, and through every fork ----------
// each run-in has its own bends: [metres after the question opens, length, degrees]
const BENDS = { q1: [[2, 20, 30], [22, 16, -8]], q2: [[0, 27, -52], [29, 26, 20]], q3: [[22, 16, 26]], q4: [[0, 23, -44], [21, 17, 24]], q5: [[0, 26, 50], [30, 26, -48]], q6: [[21, 17, 22]], q7: [[0, 24, -46], [20, 18, 30]],
  q8: [[0, 22, 40], [17, 21, -26]], q9: [[0, 26, -46], [30, 26, 44]], q10: [[21, 17, -26]], q11: [[-22, 24, 30], [6, 28, -40]], q12: [[0, 26, 46], [30, 26, -30]], q13: [[21, 17, 20]], q14: [[0, 22, -24]] };
const bends = []; for (const [id, L] of Object.entries(BENDS)) for (const [a, len, deg] of L) bends.push({ s0: by[id].open + a, s1: by[id].open + a + len, deg });
bends.sort((a, b) => a.s0 - b.s0);
const headAt = (s) => bends.reduce((h, B) => h + B.deg * ss(B.s0, B.s1, s), 0);

// ---------- heights: the slope (metres down per metre), then moved so that the finish island lies at y = 2 and the sea at y = 0 ----------
const SLOPE = [[S0, 0], [-1, 0], [3, 0.17], [14, 0.17], [26, 0.07], [by.q2.s0, 0.075], [by.q3.lip, 0.07], [W2, 0.085], [by.q5.s1, 0.095], [by.q7.lip - 10, 0.07], [W3, 0.075], [by.q9.s1, 0.07], [by.q10.lip, 0.055], [W4 - 4, 0.05], [W4 + 16, 0.105], [by.q11.open + 30, 0.085],
  [by.q11.lip + 10, 0.05], [by.q12.s0, 0.03], [by.q12.s1, 0.01], [by.q13.foot - 6, 0], [S1, 0]];
const slopeAt = (s) => { for (let i = 1; i < SLOPE.length; i++) if (s <= SLOPE[i][0]) return SLOPE[i - 1][1] + (SLOPE[i][1] - SLOPE[i - 1][1]) * ss(SLOPE[i - 1][0], SLOPE[i][0], s); return 0; };
const rows = []; { let x = 0, y = 0, z = 0; const sub = 20; for (let s = S0; s <= S1; s++) { rows.push([x, y, z, headAt(s), 0]); for (let k = 0; k < sub; k++) { const m = s + (k + 0.5) / sub, h = headAt(m) * DEG; x += Math.sin(h) / sub; z += Math.cos(h) / sub; y -= slopeAt(m) / sub; } } }
{ const base = rows[Math.round(finish - S0)][1], ox = rows[-S0][0], oz = rows[-S0][2]; for (const R of rows) { R[1] = R[1] - base + 2; R[0] -= ox; R[2] -= oz; } }   // (the start gate stands at x = 0, z = 0)
// the trail banks into its bends, like a bowl's side: at most 12 degrees; flat near lips, landings and forks
const flatAt = (s) => { let k = 1; for (const E of jumps) k *= 1 - ss(E.lip - 26, E.lip - 18, s) * (1 - ss(E.landS + 2, E.landS + 8, s)); for (const E of forks) k *= 1 - ss(E.s0 - 8, E.s0 - 2, s) * (1 - ss(E.s1, E.s1 + 6, s)); return k; };
rows.forEach((R, i) => { const s = S0 + i, dh = (headAt(s + 1) - headAt(s - 1)) / 2 * DEG, a = 11.6 * 11.6 * dh / 9.8; R[4] = Math.tan(cl(Math.atan(a) * 0.55, -12 * DEG, 12 * DEG)) * flatAt(s); });   // (+ = the right side higher: he turns left)
const Y = (s) => { const f = cl(s - S0, 0, rows.length - 1.001), i = Math.floor(f); return rows[i][1] + (rows[i + 1][1] - rows[i][1]) * (f - i); };

// ---------- ramps, landings, tables, rollers as height profiles over the centre line ----------
const features = [], prof = (n, f, len) => Array.from({ length: n + 1 }, (_, i) => [r3(len * i / n), r3(f(len * i / n))]);
for (const E of jumps) { const R = E.ramp, up = (x) => R.h * Math.pow(x / R.len, R.pow);
  if (E.table) { const T = E.table, L = R.len + T.len + T.down;
    features.push({ id: E.id + '-table', jump: E.id, kind: 'table', s0: E.foot, s1: E.foot + L, halfWidth: R.w / 2, lip: E.lip, tableEnd: E.lip + T.len, profile: prof(Math.round(L * 2), (x) => (x <= R.len ? up(x) : x <= R.len + T.len ? R.h : R.h * (1 - ss(0, T.down, x - R.len - T.len))), L) }); }
  else { features.push({ id: E.id + '-ramp', jump: E.id, kind: 'ramp', s0: E.foot, s1: E.lip, halfWidth: R.w / 2, profile: prof(Math.round(R.len * 3), up, R.len) });
    const L = E.land; features.push({ id: E.id + '-landing', jump: E.id, kind: 'landing', s0: E.landS - L.in - L.up, s1: E.landS - L.in + L.down, halfWidth: E.big ? 4 : 2.6, profile: prof(Math.round((L.up + L.down) * 2), (x) => L.h * (x < L.up ? (E.void ? 1 : ss(0, L.up * 0.8, x)) : 1 - ss(0, L.down, x - L.up)), L.up + L.down) }); } }
// rollers: soft waves he pumps over (never in the last 24 m before a lip, never at a split)
const ROLL = [['q2', 30, 3], ['q5', 14, 3], ['q8', 18, 3], ['q12', 16, 3], ['q14', 20, 3]], WAVE = 5.5, RH = 0.34;
for (const [id, at, n] of ROLL) { const a = by[id].open + at; features.push({ id: id + '-rollers', kind: 'rollers', s0: a, s1: a + n * WAVE, halfWidth: 2.3, profile: prof(n * 11, (x) => RH * (0.5 - 0.5 * Math.cos(2 * Math.PI * x / WAVE)), n * WAVE) }); }
features.sort((a, b) => a.s0 - b.s0); for (const f of features) for (const k of ['s0', 's1', 'lip', 'tableEnd']) if (f[k] != null) f[k] = r3(f[k]);

// ---------- voids (no ground under the flight), decks (planks instead of ground), cuts (where the ground goes down to a brook, a lake, the sea) ----------
const voids = [], cuts = [], decks = [];
for (const E of jumps) if (E.void) { const V = E.void, a = E.lip + V.from, b = E.lip + V.to, sea = V.kind === 'sea', wy = sea ? 0 : r3(Y(b) - V.under);   // (water level)
  voids.push({ id: V.id, kind: V.kind, jump: E.id, s0: r3(a), s1: r3(b), water: wy, bottom: r3(wy - 1.2) });
  if (!sea) cuts.push({ id: V.id, s0: r3(a + 1.2), s1: r3(b - 1.2), bank: 1.4, y: r3(wy - 1.2), ...(V.kind === 'lake' ? { half: 22 } : {}) }); }
const PIER = { s0: r3(by.q12.s1 + 14), s1: r3(by.q13.landS + 24) };   // (pier, then a sand bank, then the mega ramp)
decks.push({ id: 'pier', s0: PIER.s0, s1: PIER.s1, halfWidth: 2.9, note: 'wooden pier on round posts over shallow sea, broken by the gap of q13' });
decks.push({ id: 'mine-track', s0: r3(by.q9.s1 + 2), s1: r3(by.q10.lip), halfWidth: 2.5, note: 'mine track planks on low trestles, up to the lip of q10' });
cuts.push({ id: 'under-pier', s0: r3(PIER.s0 + 7), s1: r3(PIER.s1 - 7), bank: 7, y: -1.6 });
cuts.push({ id: 'lagoon', s0: r3(by.q14.lip + 3), s1: r3(by.q14.lip + 39), bank: 4, y: -3 });
cuts.push({ id: 'behind-island', s0: r3(STOP + 26), s1: S1 + 60, bank: 12, y: -3 });

// ---------- the ground beside the trail: height over the trail at these distances from its edge ----------
const stations = [0, 3, 7, 12, 20, 35, 60, 110], K = (s, left, right) => ({ s: r3(s), left, right }), HOLLOW = [0, 0.6, 2.4, 6, 11, 18, 24, 28], SHOAL = [0, 0, -0.4, -1.4, -3.4, -5, -5.5, -5.5], ISLE = [0, 0, 0, 0, -0.2, -3.6, -5, -5];
const keys = [
  K(S0, [0, 0, 0.3, 1.2, 3, 6, 11, 18], [0, 0, 0.2, 0.8, 2, 4, 7, 12]), K(20, [0, 0.1, 0.6, 1.8, 4, 7, 11, 16], [0, 0, -0.3, -1, -2.6, -5, -8, -10]), K(by.q2.s1, [0, 0.1, 0.6, 1.6, 3.4, 6, 9, 13], [0, -0.1, -0.5, -1.4, -3, -5.5, -8, -9]),
  K(by.q3.landS, [0, 0.2, 1.2, 3, 5.5, 9, 13, 18], [0, 0.2, 1, 2.4, 4, 5, 5, 4]), K(W2 + 20, [0, 0.4, 1.5, 3, 5, 8, 11, 14], [0, 0.3, 1, 1.8, 2.6, 3, 2, 0]), K(by.q6.open, [0, 0.3, 1.2, 2.4, 4, 6.5, 10, 14], [0, 0.2, 0.7, 1.2, 1.6, 1, -1, -4]),
  K(by.q7.landS, [0, 0.3, 1.4, 3, 6, 12, 18, 22], [0, 0.3, 1.2, 2.4, 5, 10, 14, 16]), K(W3 - 6, HOLLOW, HOLLOW), K(W4 - 2, HOLLOW, HOLLOW), K(W4 + 18, [0, 0.3, 1.4, 3.4, 7, 13, 20, 26], [0, -0.2, -1, -2.4, -5, -9, -12, -14]),
  K(by.q11.landS, [0, 0.2, 1, 2.2, 4, 7, 10, 13], [0, -0.1, -0.5, -1.4, -3.2, -7, -9, -10]), K(by.q12.s1, [0, 0.1, 0.5, 1, 1.6, 2.2, 2, 1], [0, -0.2, -1, -2.2, -4, -5.5, -6, -6]), K(PIER.s0 + 8, SHOAL, [0, -0.2, -1.2, -2.8, -4.4, -5.5, -6, -6]), K(PIER.s1 + 10, SHOAL, SHOAL), K(by.q14.landS + 2, ISLE, ISLE), K(STOP + 14, ISLE, ISLE)];

// ---------- the cave, the log ----------
const cave = { s0: r3(W3), s1: r3(W4), halfWidth: [[W3, 6.5], [W3 + 14, 8], [by.q9.s0 - 12, 8.5], [by.q9.s0 + 14, 13.5], [by.q9.s1 - 10, 13.5], [by.q9.s1 + 6, 9], [by.q10.lip - 12, 9.5], [by.q10.lip + 2, 17], [by.q10.landS - 4, 17], [by.q10.landS + 10, 9], [W4 - 10, 7.5], [W4, 6.5]].map(([a, b]) => [r3(a), b]),
  ceiling: [[W3, 7], [W3 + 14, 8.5], [by.q8.lip - 6, 9.5], [by.q8.landS, 9.5], [by.q9.s0, 10], [by.q9.s1, 9], [by.q10.lip - 6, 11], [by.q10.lip + 4, 15], [by.q10.landS, 15], [by.q10.landS + 14, 9], [W4, 7]].map(([a, b]) => [r3(a), b]),
  note: 'the inside of the tunnel: halfWidth and ceiling are the CLEAR room (metres from the centre line, metres over the trail); rock goes outside of it. Smooth between the points. Mouth and end are openings of exactly halfWidth x ceiling, rounded at the top' };
Object.assign(log, { s0: r3(log.s0), s1: r3(log.s1), inner: 3.05, axis: 1.75, outer: 3.95, note: 'a giant hollow log he rides through: a round tube along the trail, inner radius clear, its middle line this high over the trail; the trail runs on inside it (the camera flies through at about 2.8 m)' });

// ---------- keep-out ----------
const boxes = []; for (const E of jumps) { const top = Math.max(...[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6].map((u) => (1 - u) * (Y(E.lip) + E.ramp.h) + u * Y(E.landS) + 4 * E.right.H * u * (1 - u) - Y(E.lip + u * E.right.D)));
  boxes.push({ id: E.id + '-air', s0: r3(E.foot - 9), s1: r3(E.landS + 8), half: E.big ? 6.5 : 4.4, bottom: 2.2, top: r2(top + (E.big ? 7 : 5)), note: 'his flight and the camera behind him' }); }
const keepOut = { trail: 3.3, path: 2.1, camera: 4.4, pathCamera: 2.7, height: 5.6, inside: 7.5, sightTop: 1.4, boxes, bends: bends.filter((B) => Math.abs(B.deg) >= 20).map((B) => ({ s0: r3(B.s0 - 4), s1: r3(B.s1 + 2), side: B.deg > 0 ? -1 : 1, deg: B.deg })),
  note: 'distances from the centre line (or from the nearest path of a fork) to the nearest part of a piece. Under 1 m high (grass, flowers, stones, small mushrooms): outside trail / path. Higher: outside camera / pathCamera, up to height. boxes: along s, |d| under half, between bottom and top over the trail: nothing at all, except the piece the jump goes over (jumps[].over, under bottom) and the rings. bends: on the inner side (side -1 = left, 1 = right) anything higher than sightTop stays inside metres away, so he sees where the trail goes. blocked(s, d, r, top) in mtb_course.py and mtb2track.js answers all of this' };

// ---------- the set pieces: where the big things stand ----------
const P = (id, world, lane, s, d, size, note, o = {}) => ({ id, world, lane, s: r3(s), d, size, note, ...o });   // (size: width, height, length in metres; the front faces the trail unless face says so)
const at = (id, k = 'open') => by[id][k], mid = (D) => (D.s0 + D.s1) / 2, len = (D) => r3(D.s1 - D.s0);
const sets = [
  P('start-gate', 1, 'C', 0, 0, [9.6, 5.6, 1.2], 'the start arch: posts outside |d| 4, no text (the code draws START on a cloth)'),
  P('village', 1, 'C', -21, 0, [44, 8, 26], 'the toy village behind the start: 5-7 houses in a half circle: the middle ones right across the line at s -34..-22, |d| 0..7 (the menu looks back at them past the riders; on a phone it sees only about |d| 6 there), the others at s -20..-8, |d| 7..22'),
  P('windmill', 1, 'C', -27, 3.4, [7, 13, 6], 'the big windmill, right behind the riders in the menu; its sails turn (own node Sails, axis through its origin)', { face: '+s' }),
  P('windmill-far', 1, 'C', at('q2') + 40, -21, [7, 13, 6], 'the same windmill again on the left hill, seen from the start', { face: '-s' }),
  P('hay-cart', 1, 'C', at('q1', 'lip') + 7.2, 0, [3.4, 1.9, 4.6], 'he jumps over it: nothing higher than 1.9 m'),
  P('sheep-field', 1, 'C', at('q2') + 30, 9, [16, 1.5, 30], 'fence and 5-7 sheep on the right, all outside |d| 4.4'),
  P('log', 2, 'C', log.s0 + 7, 0, [7.9, 5.7, 14], 'the way into the forest: see log'),
  P('stumps', 2, 'C', at('q4', 'lip') + 8, 0, [4.4, 1.8, 7], 'he jumps over them'),
  P('mushroom-launch', 2, 'C', at('q6', 'lip') - 1.2, 0, [5.4, 1.4, 5.4], 'the giant mushroom he bounces off: the cap top level with the lip (1.4 m), it squashes in code (own node Cap)'),
  P('mushroom-ring', 2, 'C', at('q6', 'landS') + 2, 0, [22, 7, 30], '6-9 giant mushrooms 3-7 m high round the landing, |d| 6..12'),
  P('brook', 2, 'C', at('q7', 'lip') + 8.4, 0, [60, 2, 11.6], 'stones, reeds, a small water wheel on the left bank (water by code)'),
  P('tree-house', 2, 'C', at('q7') + 34, -11, [6, 9, 6], 'a tree house with a round door and a rope ladder'),
  P('cave-mouth', 3, 'D', W3, 0, [46, 26, 14], 'a round friendly rock face with the mouth in the middle (13 m wide, 7 m high, see cave), crystals glowing round the rim: seen from 80 m away'),
  P('crystal-hall', 3, 'D', at('q8', 'lip') + 9, 0, [17, 9, 40], 'the first big hall: tall clusters left and right'),
  P('mine-track', 3, 'D', mid(decks[1]), 0, [5, 2.2, len(decks[1])], 'planks and rails on trestles up to the lip of q10'),
  P('lake-hall', 3, 'D', at('q10', 'lip') + 12, 0, [34, 15, 26], 'the underground lake: glowing water, islands with crystals, a little waterfall at the back wall'),
  P('cave-end', 3, 'D', W4, 0, [30, 16, 10], 'the way out: a round opening full of light, leaves and flowers hanging in'),
  P('look-out', 4, 'B', W4 + 16, 9, [10, 4, 12], 'the first look at the sea: keep the right side low here, palms only on the left'),
  P('sandcastle-field', 4, 'B', at('q11', 'landS') + 16, 11, [12, 3, 20], 'towels, umbrellas, buckets'),
  P('beach-huts', 4, 'B', at('q12') + 22, -13, [10, 6, 34], '4 beach huts in a row, one colour each'),
  P('pier', 4, 'B', (PIER.s0 + PIER.s1) / 2, 0, [5.8, 2.6, len(PIER)], 'planks, round posts, rope rails lower than 0.9 m; open at the gap of q13'),
  P('boats', 4, 'B', at('q13', 'lip') + 9, 0, [30, 8, 30], 'one small boat in the gap (under 0.6 m over the pier), 3 sailing boats further out, |d| over 12'),
  P('lighthouse', 4, 'B', at('q13', 'landS') + 20, 26, [8, 20, 8], 'striped lighthouse on a rock in the sea, right ahead when he rides the pier'),
  P('mega-ramp', 4, 'D', at('q14', 'lip') - 8, 0, [7.5, 5.2, 16], 'ramp q14 on big round posts, flags without signs'),
  P('big-rings', 4, 'D', at('q14', 'lip') + 20, 0, [11, 11, 14], 'two big rings to fly through, see jumps q14 rings'),
  P('finish-island', 4, 'B', finish + 6, 0, [44, 9, 66], 'round island: two small stands left and right (|d| 9..17), balloons, palms, the finish arch at finish.s, the podium at finish.podium'),
  P('far', 4, 'B', 0, 0, [0, 0, 0], 'far background of all worlds: rounded hills (1, 2), islands and clouds (4): flat shapes near the sky colour, 160-320 m out')];

// ---------- the worlds ----------
const worlds = [
  { id: 1, name: 'Sunny Meadow', palette: 'Sunny meadow', s0: S0, s1: W2, lane: 'C', exit: 'the hollow log' }, { id: 2, name: 'Autumn Forest', palette: 'Autumn forest', s0: W2, s1: W3, lane: 'C', exit: 'the cave mouth in the rock' },
  { id: 3, name: 'Crystal Cave', palette: 'Crystal cave', s0: W3, s1: W4, lane: 'D', exit: 'the light at the end, then the first look at the sea' }, { id: 4, name: 'Tropical Beach', palette: 'Tropical beach', s0: W4, s1: S1, lane: 'B', exit: 'the finish island' }].map((w) => ({ ...w, s0: r3(w.s0), s1: r3(w.s1) }));

const doc = { name: 'Toy Trail', version: VERSION, made: '2026-12-22 by C2 (blender/mtb2/course.cjs)', changes: 'v1: the first course',
  frame: { up: '+Y', units: 'metres', start: 'the start gate stands at (0, y, 0); the ride goes towards +Z', sea: 'y = 0', s: 'metres along the centre line, 0 at the start gate', d: 'metres to the RIGHT of the centre line as he rides (left is negative)', heading: 'degrees, 0 = +Z, + = he turns left (towards +X)',
    place: 'x = X(s) - cos(heading) d, z = Z(s) + sin(heading) d; X, Y, Z from line, straight between its rows', blender: 'game (x, y, z) = Blender (x, -z, y); use the standard glTF exporter with +Y up. Pieces are modelled at the origin (bottom centre) and placed by the code; only a piece made for one place (log, cave, pier, island) may be exported in world position, and then says so' },
  layout: 'layout-<world>.json: a list of { piece, s, d, up, turn, scale, colour }. s, d as above; up = metres over the ground (leave out: it stands on the ground, the code finds the height); turn = degrees, 0 = its front looks at the trail; scale = one number; colour = which colour variant. s and d instead of x and z on purpose: when the course gets a new version, everything slides along with it',
  ride: { run: RUN, pace: PACE, answer: { total: 9, note: 'the question opens at jumps[].open / forks[].open. He always has 9 s: about 5.3 s at full speed; if he has not answered by then, the last metres before a split, or the flight, go in slow motion until the 9 s are over' } },
  trail: { halfWidth: 2.3, pathHalfWidth: 1.5, border: { width: 0.55, height: 0.24 }, note: 'the ridden strip, then a raised round border on both sides (code builds both). Ride surface height = Y(s) + bank(s) * d + the features over it' },
  start: { from: -14, gate: 0, riders: -4, slots: [-1.65, -0.55, 0.55, 1.65], platform: [-12, -1], note: 'the trail begins at from: behind it is the village green, houses may stand right across the line there' }, finish: { s: r3(finish), stop: r3(STOP), podium: r3(STOP + 8) },
  worlds,
  jumps: jumps.map((E) => ({ id: E.id, q: +E.id.slice(1), name: E.name, world: E.world, open: r3(E.open), foot: r3(E.foot), lip: r3(E.lip), landS: r3(E.landS), ramp: E.ramp, right: E.right, wrong: E.wrong, ...(E.table ? { table: E.table } : { land: E.land }), ...(E.over ? { over: { ...E.over, s: r3(E.lip + E.over.at) } } : {}), ...(E.void ? { void: E.void.id } : {}),
    ...(E.big ? { big: true } : {}), stars: E.rings ? [] : [0.3, 0.5, 0.7], ...(E.rings ? { rings: E.rings.map((u) => ({ u, inner: 4.2, outer: 5.2 })) } : {}) })),
  forks: forks.map((E) => ({ id: E.id, q: +E.id.slice(1), name: E.name, world: E.world, open: r3(E.open), s0: r3(E.s0), sOut: r3(E.sOut), sIn: r3(E.sIn), s1: r3(E.s1), gate: r3(E.gate), slow: E.slow })),
  fork: { ...FORK, bonus: { ...FORK.bonus, H: r3(G_AIR.normal * FORK.bonus.T ** 2 / 8) }, paths: 'k 0 = left = magenta triangle, 1 = middle = gold circle, 2 = right = royal blue square',
    note: 'distances from s0. The three paths run straight, 7 m apart, between out and in; the gates (one per path, 4 m wide inside, 4.6 m high, the shape on top) stand at gate. Until he has chosen, the paths look the same; then the right one gets the bonus ramp (bonus.x) and an arch of stars, the two others the two funny things in slow, between slowAt' },
  features, voids, decks, cave, log, ground: { stations, keys, cuts, island: 0.55, note: 'height of the ground over the trail at these distances from the trail edge, per place s (soft between the keys); inside the cave the rock replaces it; cuts pull it down to y' },
  keepOut, sets, bends: bends.map((B) => ({ s0: r3(B.s0), s1: r3(B.s1), deg: B.deg })), line: { s0: S0, step: 1, columns: ['x', 'y', 'z', 'heading', 'bank'], rows: rows.map((R) => R.map((v, i) => Math.round(v * (i === 4 ? 1e4 : 1e3)) / (i === 4 ? 1e4 : 1e3))) } };

(async () => {
  const src = fs.readFileSync(path.join(GAME, 'mtb2track.js'), 'utf8'), { makeTrack } = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64')), T = makeTrack(doc);
  // points for the Python twin (and for anybody who writes his own reader) to check against
  doc.check = [[0, 0], [37.3, 1.5], [by.q1.lip - 1, 0], [by.q2.s0 + 30, -7], [by.q2.s0 + 12.5, 3], [W2 + 40, -20], [by.q7.lip + 8, 4], [by.q9.s0 + 40, 9], [by.q10.lip + 10, 0], [W4 + 30, 25], [by.q13.lip + 8, 0], [by.q14.landS, -3], [finish, 12]].map(([s, d]) => { const p = T.pos(s, d); return { s: r3(s), d, x: r3(p.x), z: r3(p.z), ride: r3(T.ride(s, d)), ground: r3(T.ground(s, d)) }; });
  const grey = require('./grey.cjs')(doc, T, path.join(HERE, 'course-grey.glb'));
  const js = JSON.stringify(doc, null, 1).replace(/\[\s+(-?[\d.e-]+(?:,\s+-?[\d.e-]+)*)\s+\]/g, (m, a) => '[' + a.replace(/\s+/g, ' ') + ']');
  fs.writeFileSync(path.join(HERE, 'COURSE.json'), js); fs.writeFileSync(path.join(GAME, 'models/mtb2/course.json'), JSON.stringify(doc));
  if (process.argv[2]) { fs.mkdirSync(process.argv[2], { recursive: true }); fs.writeFileSync(path.join(process.argv[2], 'COURSE.json'), js); for (const f of ['course-grey.glb', 'mtb_course.py']) fs.copyFileSync(path.join(HERE, f), path.join(process.argv[2], f)); }

  // ---------- checks ----------
  const bad = [], out = [], ang = (a, b) => Math.round(Math.atan2(a, b) / DEG);
  for (const E of doc.jumps) for (const ok of [true, false]) { const f = T.flight(E, ok), n = ok ? 'right' : 'wrong'; let clear = 1e9;
    for (let u = 0.02; u < 0.985; u += 0.01) { const s = f.s0 + f.D * u; if (!T.inVoid(s)) clear = Math.min(clear, f.y(u) - T.ride(s)); if (E.over && Math.abs(s - E.over.s) < E.over.len / 2 + 0.6) { const c = f.y(u) - T.y(s) - E.over.top; if (c < 0.2) bad.push(`${E.id} ${n}: only ${r2(c)} m over the ${E.over.what}`); } }
    if (clear < -0.02) bad.push(`${E.id} ${n}: ${r2(clear)} m into the ground`); if (T.inVoid(f.s1)) bad.push(`${E.id} ${n}: lands in the ${T.inVoid(f.s1).id}`);
    out.push(`${E.id.padEnd(4)}${n} v ${r2(f.v)} T ${f.T} H ${f.H} lip ${ang(T.ride(E.lip - 0.01) - T.ride(E.lip - 0.5), 0.49)} deg, leaves at ${ang(f.dy(0), f.v)}, lands at ${ang(f.dy(1), f.v)} (ground ${ang(T.ride(f.s1 + 0.6) - T.ride(f.s1 - 0.1), 0.7)})`); }
  for (const B of doc.bends) for (const E of doc.jumps) if (B.s1 > E.lip - 22.9 && B.s0 < E.landS) bad.push(`bend ${B.s0}..${B.s1} in the straight of ${E.id}`);
  for (const B of doc.bends) for (const E of doc.forks) if (B.s1 > E.s0 - 5 && B.s0 < E.s1) bad.push(`bend ${B.s0}..${B.s1} in fork ${E.id}`);
  let minR = 1e9, hMin = 0, hMax = 0; for (let s = S0; s < S1; s += 0.5) { const c = Math.abs(headAt(s + 0.5) - headAt(s - 0.5)) * DEG; if (c > 1e-6) minR = Math.min(minR, 1 / c); hMin = Math.min(hMin, headAt(s)); hMax = Math.max(hMax, headAt(s)); }
  for (const S2 of sets) if (S2.d && !/village|look-out|sheep/.test(S2.id)) { const why = T.blocked(S2.s, S2.d, Math.min(S2.size[0], S2.size[2]) / 2, S2.size[1]); if (why) bad.push(`set ${S2.id}: ${why}`); }
  console.log(out.join('\n')); console.log('worlds', worlds.map((w) => `${w.name} ${w.s0}..${w.s1}`).join(' | ')); console.log('questions', [...doc.jumps, ...doc.forks].sort((a, b) => a.q - b.q).map((E) => `${E.id} ${E.open}>${r2(E.lip ?? E.s0)}`).join('  '));
  console.log('finish', finish, 'stop', STOP, 'start height', r2(Y(0)), 'cave end height', r2(Y(W4)), 'tightest bend R', r2(minR), 'heading', r2(hMin), r2(hMax), 'json KB', Math.round(js.length / 1024), 'grey', JSON.stringify(grey));
  console.log(bad.length ? 'BAD\n' + bad.join('\n') : 'all checks fine');
})();
