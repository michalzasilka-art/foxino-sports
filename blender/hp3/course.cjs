// blender/hp3/course.cjs: HALFPIPE EXTREME (the new snowboard run) as data (COURSE.json), as a grey reference model (course-grey.glb) and as a map (course-map.png).
//   node blender/hp3/course.cjs [extra out dir]      no dependencies; writes blender/hp3/*, sports/snow/models/hp3/course.json and, when given, everything the
//   Blender lanes need into the extra folder (the shared notes folder). The game (sports/snow/hp3.js) rides exactly these numbers; the maths is
//   sports/snow/hp3track.js, for Python: hp3_course.py beside this file.
// VERSION 1 (22 Dec 2026, C4): one run from the summit to the arena: helicopter, 45 degree face with an avalanche, cliffs, a ravine, a village, a moving train, a pipe with
// 7 m walls, a big air of 48 m. Michal: "comepletly redo HalfPipe"; "make it extreme make it actionate"; his older wishes for the snowboard stand in COURSE-NOTES.md.
const fs = require('fs'), path = require('path');
const VERSION = 2, HERE = __dirname, GAME = path.join(HERE, '../../sports/snow');
const r3 = (v) => Math.round(v * 1000) / 1000, r2 = (v) => Math.round(v * 100) / 100, DEG = Math.PI / 180;
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ss = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// VERSION 2 (23 Dec 2026): Michal: "make the URamps max 3 questions long": three hits in the pipe (4, 5 and 6 m), 15 questions; the pipe is 60 m shorter and everything behind it stands 60 m further up the course: k(s) = the place in version 1
const BACK = 60, k = (s) => s - BACK;

// ---------- the ride: every question at its place ----------
// lip = where he leaves the snow, landS = where he touches it again, T = seconds of the flight at full speed
const PACE = { ridge: 11, face: 15, run: 17.5, boost: 21, village: 17, inrun: 18.5, slam: 5,
  note: 'metres of s per second (seen from above; on the 45 degree face 15 are 76 km/h along the slope). ridge = the first metres, face = the powder face, run = everywhere, boost = after a right answer. In a flight he goes D / T (much slower while the question is up). In the pipe: pipe.pace metres per second along his line' };
const Q = [], J = (o) => { Q.push(o); return o; };
const cornice = { id: 'cornice', name: 'THE CORNICE', noQ: true, kind: 'jump', part: 1, lip: 14, landS: 34, right: { T: 1.65 }, cliff: { h: 3.2, run: 0.5 }, view: 'behind', room: { left: 30, right: 30 } };
J({ id: 'q1', name: 'CLIFF DROP', kind: 'jump', part: 1, lip: 120, landS: 154, right: { T: 2.0 }, cliff: { h: 9, run: 0.9 }, view: 'side', room: { left: 14, right: 20 } });
J({ id: 'q2', name: 'THE TOWERS', kind: 'jump', part: 1, lip: 200, landS: 231, right: { T: 1.8 }, ramp: { len: 6, h: 1.3, w: 5, pow: 1.6, look: 'a wind lip of snow' }, over: { what: 'two rock towers, 16 m high, left and right of his flight', at: 15, len: 9, gap: 4.2, top: 16 }, view: 'behind', room: { left: 3.6, right: 3.6 } });
J({ id: 'q3', name: 'THE CREVASSE', kind: 'jump', part: 1, lip: 276, landS: 308, right: { T: 1.9 }, ramp: { len: 7, h: 1.8, w: 5, pow: 1.6, look: 'a kicker of hard snow blocks' }, void: { id: 'crevasse', kind: 'crevasse', from: 6, to: 20, under: 18 }, view: 'side', room: { left: 14, right: 14 } });
J({ id: 'q4', name: 'THE FALLEN GIANT', kind: 'rail', part: 2, lip: 354, landS: 389, right: { T: 2.05 }, ramp: { len: 5, h: 1.5, w: 3.4, pow: 1.5, look: 'a snow kicker' }, rail: { from: 4.5, to: 28.5, y0: 0.55, y1: 1.6, on: 'wood', r: 0.75, look: 'a huge fallen trunk, snow on its sides, its top worn smooth' }, void: { id: 'river-1', kind: 'river', from: 7, to: 24, under: 9 }, view: 'side', room: { left: 9, right: 9 } });
J({ id: 'q5', name: 'RIVER GAP', kind: 'jump', part: 2, lip: 436, landS: 470, right: { T: 2.0 }, ramp: { len: 8, h: 2.4, w: 3.6, pow: 1.6, look: 'a steep kicker of packed snow on logs' }, void: { id: 'river-2', kind: 'river', from: 4, to: 20, under: 8 }, view: 'side', room: { left: 9, right: 7 } });
J({ id: 'q6', name: 'THE SNOW TUNNEL', kind: 'rail', part: 2, lip: 520, landS: 556, right: { T: 2.1 }, ramp: { len: 4, h: 0.6, w: 3, pow: 1.5, look: 'a small snow kicker' }, rail: { from: 4, to: 30, y0: 0.1, y1: 0.85, on: 'steel', r: 0.09, look: 'a long steel bar on posts, one more on each side for the others' }, view: 'behind', room: { left: 2.6, right: 2.6 } });
J({ id: 'q7', name: 'ROOF TO ROOF', kind: 'jump', part: 3, lip: 634, landS: 663, right: { T: 1.7 }, view: 'side', room: { left: 14, right: 14 } });
J({ id: 'q8', name: 'CHURCH STEPS', kind: 'rail', part: 3, lip: 722, landS: 757, right: { T: 2.05 }, ramp: { len: 4, h: 0.5, w: 3, pow: 1.5, look: 'a snow kicker at the top step' }, rail: { from: 4, to: 29, y0: -0.1, y1: 0.9, on: 'steel', r: 0.07, look: 'the long handrail down the church steps, on stone posts' }, view: 'side', room: { left: 5, right: 12 } });
J({ id: 'q9', name: 'OVER THE TRAIN', kind: 'jump', part: 3, lip: 806, landS: 841, right: { T: 2.1 }, ramp: { len: 8, h: 2.3, w: 4, pow: 1.6, look: 'a snow kicker against the wall of the railway' }, void: { id: 'railway', kind: 'railway', from: 5, to: 15, under: 4.6 }, view: 'side', room: { left: 14, right: 14 } });
J({ id: 'q10', name: 'THE LAST ROOF', kind: 'jump', part: 3, lip: 890, landS: 924, right: { T: 2.15 }, view: 'side', room: { left: 14, right: 14 } });
const PIPE = { in: 928, s0: 928, full: 950, s1: k(1120), out: k(1128), flat: 2.2, R: 6.4, H: 7, vert: 0.6, wall: 0.6, phi: 90, side: 1, swingDeg: 42, v0: 16.5, v1: 17.5, deck: 3, pace: 15.5, climb: 3.4, swing: 1.9, cross: 14 };
{ let s = 971, side = 1; [4, 5, 6].forEach((H, i) => { const T = Math.sqrt(8 * H / 9.8), D = r3(T * 7.6); J({ id: 'q' + (11 + i), name: ['FIRST WALL', 'SECOND WALL', 'THE LAST WALL'][i], kind: 'pipe', part: 4, hit: i, side, lip: r3(s), landS: r3(s + D), right: { T: r3(T), H }, view: 'side', room: side > 0 ? { left: 14, right: 2.5 } : { left: 2.5, right: 14 } }); s += D + PIPE.cross; side = -side; }); }
J({ id: 'q14', name: 'BIG AIR', kind: 'big', big: true, part: 5, lip: k(1200), landS: k(1250), right: { T: 3.0 }, ramp: { len: 16, h: 5.4, w: 6, pow: 1.5, look: 'the big kicker: snow on a tower of steel' }, qs: [{ id: 'q14', u0: 0, u1: 0.5 }, { id: 'q15', u0: 0.5, u1: 1 }], rings: [0.3, 0.68], view: 'side', room: { left: 16, right: 16 } });
const by = Object.fromEntries(Q.map((E) => [E.id, E])), L = (id) => by[id].lip, Z = (id) => by[id].landS, all = [cornice, ...Q];
PIPE.hits = Q.filter((E) => E.kind === 'pipe').map((E) => ({ id: E.id, side: E.side, lip: E.lip, landS: E.landS, H: E.right.H }));
const FIN = k(1290), STOP = k(1316), S0 = -60, S1 = k(1380);

// ---------- bends: heading (degrees, + = he turns left). Straight for 18 m before every lip and over every flight ----------
const BENDS = [[42, 22, 10], [66, 24, -16], [162, 18, 22], [237, 15, -26], [313, 13, 34], [322, 14, -30], [394, 14, -36], [404, 14, 40], [474, 14, 30], [485, 13, -34], [562, 18, 30], [579, 17, -22], [668, 14, -26], [682, 16, 30], [762, 13, 28], [773, 13, -34], [843, 13, -24], [853, 14, 26], [k(1132), 20, -14], [k(1262), 20, 14]].map(([s, len, deg]) => ({ s0: s, s1: s + len, deg }));
const headAt = (s) => BENDS.reduce((h, B) => h + B.deg * ss(B.s0, B.s1, s), 0);

// ---------- heights: the slope (metres down per metre of s); cliffs come on top ----------
const SLOPE = [[S0, -0.3], [-24, -0.12], [-14, 0.02], [0, 0.08], [13, 0.16], [15, 0.9], [19, 1], [94, 1], [107, 0.24], [120, 0.16], [123, 0.12], [136, 0.2], [143, 0.92], [166, 0.92], [178, 0.42], [190, 0.3], [200, 0.2], [214, 0.2], [224, 0.84], [240, 0.84], [253, 0.4], [268, 0.22], [276, 0.16], [294, 0.14], [302, 0.76], [316, 0.74], [330, 0.42], [344, 0.24],
  [354, 0.2], [378, 0.3], [386, 0.5], [402, 0.5], [418, 0.3], [430, 0.16], [454, 0.14], [463, 0.7], [478, 0.66], [494, 0.34], [510, 0.14], [526, 0.14], [534, 0.26], [562, 0.4], [580, 0.36], [598, 0.2], [676, 0.2], [690, 0.34], [706, 0.2], [720, 0.12], [724, 0.42], [752, 0.44], [768, 0.34], [784, 0.18], [806, 0.14], [822, 0.14], [831, 0.66], [846, 0.62], [858, 0.22], [890, 0.2], [904, 0.2], [913, 0.78], [926, 0.72], [940, 0.3], [k(1112), 0.3],
  ...[[1130, 0.3], [1140, 0.62], [1172, 0.62], [1184, 0.1], [1200, 0], [1228, 0.12], [1239, 0.92], [1260, 0.88], [1277, 0.16], [1290, 0.04], [1300, 0]].map(([s, h]) => [k(s), h]), [S1, 0]];
const slopeAt = (s) => { for (let i = 1; i < SLOPE.length; i++) if (s <= SLOPE[i][0]) return SLOPE[i - 1][1] + (SLOPE[i][1] - SLOPE[i - 1][1]) * ss(SLOPE[i - 1][0], SLOPE[i][0], s); return 0; };
const cliffs = all.filter((E) => E.cliff).map((E) => ({ id: E.id, s: E.lip, run: E.cliff.run, h: E.cliff.h }));
const stepAt = (s) => cliffs.reduce((h, K) => h + K.h * cl((s - K.s) / K.run, 0, 1), 0);

// ---------- half the ridden width ----------
const WIDTH = [[S0, 4], [0, 3.4], [16, 4.5], [30, 7.5], [96, 7.5], [116, 4.4], [150, 5.5], [190, 3.6], [235, 4], [262, 3], [306, 3.6], [318, 2.5], [352, 2.4], [392, 2.6], [430, 2.3], [472, 2.7], [508, 2.7], [560, 2.7], [600, 3], [622, 3], [676, 3.2], [700, 2.5], [790, 2.5], [842, 3], [868, 2.8], [920, 3.4], [930, 4], [k(1126), 4], [k(1140), 3.4], [k(1236), 3.4], [k(1250), 5.5], [k(1290), 7], [S1, 7]];
const halfAt = (s) => { for (let i = 1; i < WIDTH.length; i++) if (s <= WIDTH[i][0]) return WIDTH[i - 1][1] + (WIDTH[i][1] - WIDTH[i - 1][1]) * ss(WIDTH[i - 1][0], WIDTH[i][0], s); return WIDTH.at(-1)[1]; };

// ---------- the line ----------
const rows = []; { let x = 0, y = 0, z = 0; const sub = 20; for (let s = S0; s <= S1; s++) { rows.push([x, y, z, headAt(s), 0, halfAt(s)]); for (let k = 0; k < sub; k++) { const m = s + (k + 0.5) / sub, h = headAt(m) * DEG; x += Math.sin(h) / sub; z += Math.cos(h) / sub; y -= slopeAt(m) / sub; } } }
{ const base = rows[FIN - S0][1] - stepAt(FIN), ox = rows[-S0][0], oz = rows[-S0][2]; for (const R of rows) { R[1] -= base; R[0] -= ox; R[2] -= oz; } }   // (the ridge at s 0 stands at x = 0, z = 0; the finish lies at y = 0)
// banks: in the ravine and the village he rides up the walls of the bends, at most 40 degrees; flat near lips, landings, on roofs, in the pipe
const flatAt = (s) => { let k = 1; for (const E of all) k *= 1 - ss(E.lip - 24, E.lip - 16, s) * (1 - ss(E.landS + 4, E.landS + 10, s)); return k; };
rows.forEach((R, i) => { const s = S0 + i, dh = (headAt(s + 1) - headAt(s - 1)) / 2 * DEG, a = Math.atan(17 * 17 * dh / 9.8) * 0.8, m = (s < 310 ? 16 : s > 920 ? 10 : 40) * DEG; R[4] = Math.tan(cl(a, -m, m)) * flatAt(s); });
for (let k = 0; k < 2; k++) { const B = rows.map((R) => R[4]); rows.forEach((R, i) => { R[4] = (B[Math.max(0, i - 1)] + 2 * B[i] + B[Math.min(rows.length - 1, i + 1)]) / 4; }); }
{ let up = rows.map((R) => Math.abs(R[4]) * R[5] * 0.7); for (let k = 0; k < 16; k++) up = up.map((u, i) => (up[Math.max(0, i - 1)] + 2 * u + up[Math.min(up.length - 1, i + 1)]) / 4); rows.forEach((R, i) => { R[1] += up[i]; }); }   // (it turns round its inner edge: he rides UP the wall and down again; made soft, or where the bank changes its side there would be a sharp valley)
// rolls: long soft waves of wind-blown snow across the course, between the pieces: he pumps over them, and the low sun draws every one. [s0, s1, waves, half the height]
const ROLLS = [[40, 94, 3, 0.34], [160, 190, 2, 0.2], [238, 264, 2, 0.18], [318, 346, 2, 0.2], [396, 426, 2, 0.2], [480, 502, 2, 0.14], [572, 610, 3, 0.18], [682, 714, 2, 0.2], [764, 794, 2, 0.2], [848, 866, 1, 0.16]];
rows.forEach((R, i) => { const s = S0 + i; for (const [a, b, n, h] of ROLLS) if (s > a && s < b) { const u = (s - a) / (b - a); R[1] += h * (1 - Math.cos(2 * Math.PI * n * u)) * ss(0, 0.5 / n, u) * (1 - ss(1 - 0.5 / n, 1, u)); } });
const Yl = (s) => { const f = cl(s - S0, 0, rows.length - 1.001), i = Math.floor(f); return rows[i][1] + (rows[i + 1][1] - rows[i][1]) * (f - i); }, Y = (s) => Yl(s) - stepAt(s);
// the carving line between the questions
const weave = [{ s0: 40, s1: 112, n: 2.5, amp: 2.6, side: 1 }, { s0: k(1264), s1: k(1300), n: 1, amp: 2, side: 1 }];

// ---------- ramps, roofs, banks as height profiles over the line ----------
const features = [], prof = (n, f, len) => Array.from({ length: n + 1 }, (_, i) => [r3(len * i / n), r3(f(len * i / n))]);
for (const E of Q) if (E.ramp) { const M = E.ramp; features.push({ id: E.id + '-ramp', q: E.id, kind: 'ramp', s0: E.lip - M.len, s1: E.lip, halfWidth: M.w / 2, profile: prof(Math.round(M.len * 3), (x) => M.h * (x / M.len) ** M.pow, M.len) }); }
// a house: he rides up a snow bank onto the uphill side of the roof and over it. bank, eave, ridge, eave2 = s; up = the uphill eave over the snow there; rise = ridge over eave
const roofs = [
  { id: 'house-a', q: 'q7', bank: 614, eave: 624, ridge: 634, eave2: 644, up: 1.7, rise: 3.7, half: 7, note: 'he rides up the snow bank and the uphill side of the roof and shoots off its RIDGE, over the other half of the roof and the street' },
  { id: 'house-b', from: 'q7', eave: 653, ridge: 660, eave2: 672, bank2: 692, rise: 3.4, fall: 0.42, half: 7.5, note: 'he lands on the downhill side of this roof and rides off it over a snow bank that leans against the house' },
  { id: 'house-c', q: 'q10', bank: 868, eave: 877, ridge: 884, eave2: 890, up: 1.5, rise: 1.3, kick: 0.6, half: 7, note: 'a broad low roof with a snow kicker at its downhill edge; behind it the hill falls away, he drops about 7 m' }];
const H = Object.fromEntries(roofs.map((R) => [R.id, R]));
for (const R of [H['house-a'], H['house-c']]) {   // up over a bank, over the roof, off its end
  const e = Y(R.eave) + R.up, end = R.id === 'house-a' ? R.ridge : R.eave2; R.yEave = r3(e); R.yRidge = r3(e + R.rise); R.yLip = r3(e + R.rise + (R.kick || 0));
  features.push({ id: R.id + '-bank', kind: 'bank', house: R.id, s0: R.bank, s1: R.eave, halfWidth: 3.4, profile: prof(20, (x) => { const u = x / (R.eave - R.bank), s = R.bank + x; return (Y(R.bank) + (e - Y(R.bank)) * ss(0, 1.35, u) / ss(0, 1.35, 1)) - Y(s); }, R.eave - R.bank) });
  features.push({ id: R.id + '-roof', kind: 'roof', house: R.id, s0: R.eave, s1: end, halfWidth: 3.2, profile: prof((end - R.eave) * 2, (x) => { const s = R.eave + x; return (s < R.ridge ? e + R.rise * x / (R.ridge - R.eave) : e + R.rise + (R.kick || 0) * ((s - R.ridge) / (R.eave2 - R.ridge)) ** 1.8) - Y(s); }, end - R.eave) }); }
{ const A = H['house-a'], B = H['house-b'], T = by.q7.right.T, v = (by.q7.landS - by.q7.lip) / T, vy = 0.34 * v, yl = A.yRidge + vy * T - 4.9 * T * T; B.yRidge = r3(yl + B.fall * (by.q7.landS - B.ridge)); B.yEave = r3(B.yRidge - B.rise); B.yEave2 = r3(B.yRidge - B.fall * (B.eave2 - B.ridge));
  features.push({ id: 'house-b-roof', kind: 'roof', house: B.id, s0: B.eave, s1: B.eave2, halfWidth: 3.4, profile: prof((B.eave2 - B.eave) * 2, (x) => (B.eave + x < B.ridge ? B.yEave + B.rise * x / (B.ridge - B.eave) : B.yRidge - B.fall * (B.eave + x - B.ridge)) - Y(B.eave + x), B.eave2 - B.eave) });
  const h2 = B.yEave2 - Y(B.eave2); features.push({ id: 'house-b-bank', kind: 'bank', house: B.id, s0: B.eave2, s1: B.bank2, halfWidth: 3.4, profile: prof(24, (x) => h2 * (1 - ss(-0.4, 1, x / (B.bank2 - B.eave2))) / (1 - ss(-0.4, 1, 0)), B.bank2 - B.eave2) }); }
features.sort((a, b) => a.s0 - b.s0); for (const f of features) for (const k of ['s0', 's1']) f[k] = r3(f[k]);
const feat = (s) => { let h = 0; for (const F of features) if (s > F.s0 && s <= F.s1) { const x = s - F.s0, P = F.profile; let i = 1; while (i < P.length - 1 && P[i][0] < x) i++; const [a, u] = P[i - 1], [b, v] = P[i]; h += u + (v - u) * (x - a) / (b - a || 1); } return h; };
// the rails in the world's heights: y0 above = metres over the lip, y1 = over the snow
for (const E of Q) if (E.rail) { const M = E.rail; M.s0 = r3(E.lip + M.from); M.s1 = r3(E.lip + M.to); M.y0 = r3(Y(E.lip) + E.ramp.h + M.y0); M.y1 = r3(Y(M.s1) + M.y1); M.len = r3(M.s1 - M.s0); }

// ---------- voids (no snow under the flight), decks, cuts (where the hill is dug out) ----------
const voids = [], cuts = [], decks = [], A = H['house-a'], B = H['house-b'], CC = H['house-c'];
for (const E of Q) if (E.void) { const V = E.void, a = E.lip + V.from, b = E.lip + V.to, wy = r3(Y(b) - V.under); voids.push({ id: V.id, kind: V.kind, q: E.id, s0: r3(a), s1: r3(b), floor: wy, half: V.kind === 'crevasse' ? 70 : 90 });
  cuts.push({ id: V.id, s0: r3(a + 1.2), s1: r3(b - 1.2), bank: 1.2, y: r3(wy - (V.kind === 'river' ? 0.8 : 0)), half: V.kind === 'crevasse' ? 60 : 90 }); }
voids.push({ id: 'street', kind: 'street', q: 'q7', s0: A.ridge + 0.01, s1: B.eave, floor: r3(Y(648)), half: 80 }, { id: 'yard', kind: 'street', q: 'q10', s0: CC.eave2 + 0.01, s1: CC.eave2 + 8, floor: r3(Y(CC.eave2 + 4)), half: 40 });
const SC = { id: 'scaffold', s0: k(1136), s1: k(1200), under: 14 };
decks.push({ ...SC, kind: 'steel', halfWidth: 4, note: 'the in-run: snow on a scaffold of steel pipes; the hill falls away under it, at the lip it stands 14 m and the kicker over the ground' });
voids.push({ id: 'arena', kind: 'arena', q: 'q14', s0: k(1200) + 0.01, s1: k(1232), floor: r3(Y(k(1200)) - SC.under), half: 60 });
cuts.push({ id: 'scaffold', s0: k(1158), s1: k(1228), bank: 16, y: r3(Y(k(1200)) - SC.under), half: 46 });
const TUN = { id: 'tunnel', s0: 506, s1: 566, inner: 4.3, axis: 1.9, outer: 6.4, bars: [-2.3, 0, 2.3], note: 'a tunnel of snow and ice: a round tube, inner radius clear, its middle line this high over the snow; light falls in through holes. Three steel bars side by side. The avalanche rolls over it' };

// ---------- the hill beside the course: height over the edge of the course at these distances from it ----------
const stations = [0, 3, 7, 12, 20, 35, 60, 110], K = (s, left, right) => ({ s: r3(s), left, right });
const keys = [
  K(S0, [0, -2, -7, -15, -28, -50, -80, -120], [0, -2, -7, -15, -28, -50, -80, -120]), K(6, [0, -1.6, -6, -14, -26, -46, -76, -110], [0, -1, -4, -10, -22, -42, -72, -108]),
  K(40, [0, 0.2, 0.8, 2.4, 6, 14, 26, 40], [0, 0, 0.2, 0.6, 1.6, 4, 10, 20]), K(96, [0, 0.4, 1.8, 5, 11, 22, 36, 52], [0, 0, 0, 0.2, -1, -6, -20, -50]), K(124, [0, 0.5, 2, 6, 14, 26, 42, 60], [0, 0, 0, 0, -1, -6, -20, -50]),
  K(160, [0, 0.4, 1.6, 4, 10, 20, 34, 50], [0, 0, 0, 0, -2, -9, -26, -60]), K(215, [0, 0.4, 2, 5, 11, 22, 38, 56], [0, 0.3, 1.2, 2.6, 4, 2, -8, -30]), K(290, [0, 0.2, 0.8, 2, 6, 16, 32, 50], [0, 0.2, 0.8, 2, 5, 9, 12, 14]),
  K(330, [0, 1.6, 6, 12, 21, 34, 50, 70], [0, 1.4, 5, 10, 18, 30, 44, 60]), K(366, [0, 0.8, 4, 10, 20, 34, 52, 72], [0, 0.8, 4, 9, 17, 29, 44, 60]), K(410, [0, 1.8, 7, 14, 24, 38, 56, 76], [0, 1.6, 6, 12, 20, 32, 46, 62]),
  K(452, [0, 1.2, 6, 14, 26, 42, 60, 80], [0, 0.8, 3.6, 8, 15, 26, 40, 56]), K(492, [0, 1.8, 7, 13, 22, 35, 52, 72], [0, 1.2, 4, 8, 14, 22, 32, 44]), K(536, [0, 3.4, 6.2, 9, 15, 26, 42, 62], [0, 3.4, 6, 6, 2, -12, -34, -60]),
  K(572, [0, 1, 3.4, 7, 13, 24, 40, 60], [0, 0, -1, -5, -16, -34, -56, -78]), K(604, [0, 0.4, 1.4, 3, 6, 12, 24, 42], [0, 0, -0.4, -1.6, -5, -14, -30, -50]), K(690, [0, 0.3, 1, 2.2, 4.4, 10, 20, 38], [0, 0, -0.2, -0.8, -2.4, -7, -16, -32]),
  K(740, [0, 0.2, 0.8, 1.8, 4, 9, 18, 36], [0, 0, -0.2, -0.8, -2.2, -6, -14, -28]), K(880, [0, 0.2, 0.8, 2, 4.4, 9, 18, 34], [0, 0, -0.2, -0.8, -2, -6, -13, -26]), K(PIPE.full, [0, 0, 0.4, 1, 2, 5, 12, 26], [0, 0, 0.4, 1, 2, 3, 4, 4]),
  K(1010, [0, 0, 0.2, 0.6, 1.2, 3, 9, 22], [0, 0, 0.2, 0.6, 1.2, 2, 3, 6]), K(k(1134), [0, 0, 0.2, 0.6, 1.4, 4, 10, 24], [0, 0, 0.2, 0.6, 1.4, 3, 6, 14]), K(k(1250), [0, 0, 0.3, 1, 2.4, 7, 16, 34], [0, 0, 0.3, 1, 2.4, 6, 13, 26]), K(STOP, [0, 0, 0, 0.2, 1, 6, 16, 34], [0, 0, 0, 0.2, 1, 5, 13, 26])];

// ---------- keep-out ----------
const boxes = Q.filter((E) => E.kind !== 'pipe').map((E) => { const D = E.landS - E.lip; let top = 0; const h = 9.8 * E.right.T ** 2 / 8, y0 = Y(E.lip - 0.01) + feat(E.lip - 0.01), y1 = Y(E.landS) + feat(E.landS); for (let u = 0; u <= 1; u += 0.05) top = Math.max(top, y0 + (y1 - y0) * u + 4 * h * u * (1 - u) - Y(E.lip + D * u)); const rm = E.room;
  return { id: E.id + '-air', s0: r3(E.lip - 12), s1: r3(E.landS + 8), left: Math.min(rm.left, 9), right: Math.min(rm.right, 9), bottom: E.kind === 'rail' ? 2.4 : 2.6, top: r2(top + (E.big ? 8 : 4.5)), note: 'his flight, the others beside him, and the camera: free from d -left to d right, except the pieces of that jump' }; });
boxes.push({ id: 'pipe-air', s0: PIPE.s0, s1: PIPE.s1, left: 10.5, right: 10.5, bottom: 0, top: 18, note: 'the pipe, its lips and 2 m of deck on each side: nothing stands there' });
const keepOut = { small: 0.15, trunk: 0.6, crown: 0.3, inside: 2.2, height: 5, sightTop: 1.4, boxes, bends: BENDS.filter((b) => Math.abs(b.deg) >= 20).map((b) => ({ s0: r3(b.s0 - 4), s1: r3(b.s1 + 3), side: b.deg > 0 ? -1 : 1, deg: b.deg })),
  note: 'metres from the edge of the course (T.halfAll) to the nearest part of a piece. Under 1 m high: small. Anything higher that stands on the snow: trunk. A crown or a branch between 1.6 m and height: crown. bends: on the inner side anything higher than sightTop stays inside metres away, so he sees where the course goes. boxes: along s, from d -left to d right, between bottom and top over the line: nothing at all, except the piece the jump goes over. blocked(s, d, r, top, bottom) in hp3_course.py and hp3track.js answers all of this; ask it twice for a tree: trunk and crown' };

// ---------- the moments, the train, the lights ----------
const tMid = L('q9') + 10, train = { s: tMid, rail: r3(voids.find((V) => V.id === 'railway').floor + 0.35), cars: 4, carLen: 13, gap: 1, height: 3.7, width: 2.9, from: 80, to: 90, k: 1.15, note: 'the red mountain train goes across the course under his flight, from his left to his right. Its middle stands at d = k (s - s of the track) metres when he is at s: so it always runs under him, however long he thinks, and never meets him' };
const moments = { heli: { s: -9, up: 3.4, d: 0, land: -1.5, T: 0.95, note: 'the helicopter hangs across the ridge, its open door to him; the four stand on its skid (start.slots) and jump down onto the ridge at GO; then it banks away to the left' },
  avalanche: { from: 40, crack: 21, behind: [26, 15], tunnel: r3(TUN.s0 + 20), end: 600, side: 1, note: 'the face cracks at s = crack when he is at from; the wall of snow follows him behind metres away (first, nearest), never nearer; it rolls over the tunnel while he slides inside and falls into the gorge on his right between the tunnel and end' },
  train, big: { lip: L('q14'), landS: Z('q14'), rings: 2, bridge: { s: k(1222), up: 2.2, note: 'the bridge for the crowd across the gap, its top far below his flight' } } };
const lights = { gold: [S0, 318], blueFrom: 560, blue: 606, nightFrom: 896, night: 926 };

// ---------- the five parts ----------
const W2 = 312, W3 = 590, W4 = 926, W5 = k(1130), parts = [
  { id: 1, name: 'The Summit', s0: S0, s1: W2, light: 'gold', world: 'open: a ridge with a cornice, a 45 degree face of deep powder, black rock breaking through, far peaks all round, the valley far below on his right' },
  { id: 2, name: 'The Ravine', s0: W2, s1: W3, light: 'gold', world: 'closed: rock and dark spruces heavy with snow on both sides, 0.6 m from the course; the river, a frozen waterfall, the tunnel; then the gorge opens on his right' },
  { id: 3, name: 'The Village', s0: W3, s1: W4, light: 'blue', world: 'a steep old Tirol village: farmhouses of dark timber left and right, warm windows, lanterns, the church on his left, the railway' },
  { id: 4, name: 'The Pipe', s0: W4, s1: W5, light: 'night', world: 'floodlights, stands left and right on the decks, the pipe with 7 m walls' },
  { id: 5, name: 'Big Air', s0: W5, s1: S1, light: 'night', world: 'the scaffold, the big kicker, the landing hill, the arena with the finish' }];

// ---------- the set pieces: where the big things stand ----------
const P = (id, part, lane, s, d, size, note, o = {}) => ({ id, part, lane, s: r3(s), d, size: size.map(r2), note, ...o }), mid = (E) => (E.lip + E.landS) / 2;   // (size: width across the course, height, length along it, in metres)
const sets = [
  P('helicopter', 1, 'F', -9, 0, [12, 3.6, 3], 'a red and dark mountain rescue helicopter, no words on it; it hangs across the ridge (nose to his left), the open door looks down the course. Origin: the middle of the top of the skid on the door side (they stand on it, 3.4 m over the snow). Nodes: Rotor (turns about its own Y), TailRotor'),
  P('cornice', 1, 'F', 14, 0, [26, 4, 5], 'the cornice: a lip of wind-packed snow that hangs over the face, 3.2 m high, over |d| 0..13. The ridden top comes from the code'),
  P('cliff-1', 1, 'F', L('q1') + 0.5, 0, [40, 9.5, 4], 'the 9 m cliff: dark broken rock with snow ledges and icicles over |d| 0..20, top edge level with the snow at the lip'),
  P('towers', 1, 'F', L('q2') + 15, 0, [30, 18, 9], 'two rock towers, 16 m over the line, leaning a little towards each other; the free gap between them |d| 4.2 all the way up. Nodes Tower_L, Tower_R'),
  P('crevasse', 1, 'F', L('q3') + 13, 0, [120, 18, 14], 'the crevasse: walls of blue ice 14 m apart, 18 m deep, darker below; snow bridges outside |d| 12'),
  P('trunk', 2, 'G', (by.q4.rail.s0 + by.q4.rail.s1) / 2, 0, [2.4, 2.4, by.q4.rail.len + 5], 'the fallen giant over the river: he slides on its top (jumps q4 rail: s0, s1, y0, y1 = the ridden top), torn roots at the far end: nothing further than 1.5 m behind s 382.5 and nothing there higher than 0.5 m under the ridden top (he and the lens drop off that end), broken branches only on the sides below it'),
  P('river-1', 2, 'F', L('q4') + 15.5, 0, [120, 9, 17], 'the gorge of the river under the trunk: rock walls 9 m high, dark water with ice at the edges'),
  P('river-2', 2, 'F', L('q5') + 12, 0, [120, 8, 16], 'the second gorge: 16 m wide, 8 m deep, black water with broken ice'),
  P('ice-fall', 2, 'F', L('q5') + 12, -17, [14, 16, 6], 'the frozen waterfall on his left: a wall of ice columns 16 m high, it falls into the second gorge', { face: '+d' }),
  P('tunnel', 2, 'F', (TUN.s0 + TUN.s1) / 2, 0, [13, 8.4, TUN.s1 - TUN.s0], 'the snow tunnel: see tunnel. Two mouths of blue ice, three holes in the roof where light falls in, the tube open at both ends. The three bars belong to it (Rail_L, Rail_M, Rail_R: 26 m long, top 0.85 m over the snow)'),
  P('gorge', 2, 'F', 584, 38, [70, 60, 60], 'the gorge on his right behind the tunnel: the avalanche pours over its edge', { face: '-d' }),
  P('house-a', 3, 'G', A.ridge, 0, [15, 9, 20], 'the first farmhouse: the ridge of its roof runs across the course. s 624 uphill eave, 634 ridge, 644 downhill eave; heights in roofs (yEave, yRidge); 60 cm of snow on the roof belongs to the ridden height; a chimney at |d| over 4.5'),
  P('house-b', 3, 'G', B.ridge, 0, [16, 10, 19], 'the second farmhouse, on the other side of the street: s 653, 660, 672; he lands on its downhill side'),
  P('street', 3, 'G', 648.5, 0, [90, 7, 9], 'the street between them: lanterns, a sledge, doors and warm windows left and right'),
  P('church', 3, 'G', 742, -13, [12, 26, 20], 'the church on his left beside the steps: white walls, a pointed tower, warm windows', { face: '+d' }),
  P('steps', 3, 'G', L('q8') + 17, 0, [6.5, 12, 28], 'the church steps: 28 m long, stone steps deep in snow, a handrail in the middle (jumps q8 rail) and one on each side at d -2.6 and 2.6'),
  P('railway', 3, 'G', tMid, 0, [180, 6.2, 10], 'the cutting of the railway: stone walls 6 m high, one track on sleepers, posts with a wire outside |d| 9'),
  P('train', 3, 'G', tMid, 0, [55, 3.7, 2.9], 'the red mountain train: an engine and three cars, each 13 m long with 1 m between them (nodes Car_0..3, Car_0 = the engine in front; origin on the rail in the middle of the car, it drives towards its own +X), warm windows, a headlight, snow on the roofs'),
  P('house-c', 3, 'G', CC.ridge, 0, [15, 9, 14], 'the last house: a broad low roof, s 877, 884, 890 with a snow kicker at its downhill edge; 7 m of air behind it'),
  P('pipe', 4, 'H', (PIPE.s0 + PIPE.s1) / 2, 0, [23, 7, PIPE.s1 - PIPE.s0], 'the pipe: the code draws the snow (flat 2.2, curve 6.4, straight 0.6, lip 8.6 from the middle, 7 m high); the lane gives the lip (a thin blue edge of ice), its two mouths and the deck edges'),
  P('stands', 4, 'H', 1004, 0, [54, 12, 90], 'stands and fences on both decks: from |d| 12.5 to 21, s 959..1050, steep (first row 2.1 m over the deck, 1.15 m up per row, 8 rows); the crowd'), P('masts', 4, 'H', 1004, 0, [50, 29, 110], 'floodlight masts 29 m high at |d| 23, BEHIND the stands, at the places in masts (left and right in turns); nodes Lamp: the code gives them light'),
  P('scaffold', 5, 'H', k(1168), 0, [10, 16, 64], 'the in-run: a scaffold of steel pipes and boards under the snow, 8 m wide, from s ' + SC.s0 + ' to the lip at ' + SC.s1 + '; at the lip its feet stand 14 m under the line'),
  P('big-kicker', 5, 'H', L('q14') - 8, 0, [8, 6, 16], 'the big kicker: ridden top 6 m wide, h = 5.4 (x / 16)^1.5, coral edge on the last 0.5 m, fire points left and right (Fire_L, Fire_R)'),
  P('rings', 5, 'H', mid(by.q14), 0, [13, 13, 22], 'Ring_1, Ring_2: two rings of light, inner radius 5, see jumps q14 rings, origin in the middle'), P('crowd-bridge', 5, 'H', k(1222), 0, [40, 5, 4], 'the bridge for the crowd over the gap, its top at most 2.2 m over the line (moments.big.bridge)'),
  P('landing', 5, 'H', k(1248), 0, [14, 14, 40], 'the front of the landing hill: snow on steel, its edge at s ' + k(1232)), P('finish', 5, 'H', FIN, 0, [40, 10, 60], 'the finish: a gate of steel at finish.s (posts outside |d| 7.6), stands on both sides, big screens without words, flares; the podium at finish.podium'),
  P('far', 1, 'F', 0, 0, [0, 0, 0], 'the far high Alps all round: big wedges with rock faces near the haze colour, 400 to 900 m out')];

const masts = []; for (let n = 0, s = 950; s < k(1118); s += 16, n++) masts.push([s, (n % 4 === 1 || n % 4 === 2 ? -1 : 1) * 23, 29]);
const doc = { name: 'Halfpipe', version: VERSION, made: '2026-12-22 by C4 (blender/hp3/course.cjs)', changes: 'v1: the first course · v1.1: the valleys between two banks are soft (the snow there moved up or down by 0.9 m at most, no piece moved sideways), the banks begin 3 m later behind a landing, the rail and the train 1.6 m higher · v1.2: a longer way into the pipe (its five lips 16 m later, the pipe itself does not move), masts behind the stands, long soft rolls of snow between the pieces · v2: three hits in the pipe instead of five (4, 5, 6 m over the lip), so 15 questions: the pipe is Q11 to Q13, the big air Q14 and Q15; the pipe is 60 m shorter and everything behind it stands 60 m further up; nothing before s 928 changes',
  masts: masts.map(([s, d, h]) => ({ s, d, h })), rolls: ROLLS.map(([s0, s1, n, h]) => ({ s0, s1, n, h })),
  frame: { up: '+Y', units: 'metres', start: 'the ridge at s 0 stands at (0, y, 0); the ride goes towards +Z', finish: 'y = 0', s: 'metres along the middle line seen from above', d: 'metres to the RIGHT of the middle line as he rides (left is negative)', heading: 'degrees, 0 = +Z, + = he turns left (towards +X)', place: 'x = X(s) - cos(heading) d, z = Z(s) + sin(heading) d', blender: 'game (x, y, z) = Blender (x, -z, y); standard glTF exporter with +Y up. A piece is modelled at the origin with the riding direction towards game +Z = Blender -Y, his right = -X; the code puts it at (s, d) and turns it by the heading' },
  ride: { pace: PACE, answer: { total: 5.5, right: 1.15, wrong: 0.8, note: 'the question opens as he leaves the lip; the flight goes in slow motion, so slowly that he lands when the time is over; right = that many real seconds are left for the trick, wrong = for the tumble' }, slam: 2 }, powderTo: 118,
  trail: { border: { width: 0.5, height: 0.25 }, note: 'the ridden snow: half its width at s is the last column of line.rows. Ride surface = line - cliffs + bank * d + features, or the pipe' },
  start: { s: -9, up: 3.4, slots: [-1.8, -0.6, 0.6, 1.8], land: -1.5 }, finish: { s: FIN, stop: STOP, podium: STOP + 10 }, parts, lights, moments, tunnel: TUN, scaffold: SC, roofs, pipe: PIPE, cliffs, jumps: all.map((E) => ({ ...E, q: E.noQ ? 0 : +E.id.slice(1), foot: r3(E.lip - (E.ramp ? E.ramp.len : 0)) })), features, voids, decks, weave,
  ground: { stations, keys, cuts, note: 'height of the hill over the edge of the course at these distances from it, per place s (soft between the keys); cuts dig it down to y' }, keepOut, sets, bends: BENDS,
  line: { s0: S0, step: 1, columns: ['x', 'y (without the cliffs)', 'z', 'heading', 'bank', 'half'], rows: rows.map((R) => R.map((v, i) => Math.round(v * (i === 4 ? 1e4 : 1e3)) / (i === 4 ? 1e4 : 1e3))) } };

(async () => {
  const src = fs.readFileSync(path.join(GAME, 'hp3track.js'), 'utf8'), { makeTrack } = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64')), T = makeTrack(doc);
  // points for the Python twin (and for anybody who writes his own reader) to check against
  doc.check = [[-9, 0], [5, 3], [14.2, 0], [60, -4], [90, 12], [120.5, 2], [170, -9], [215, 5], [289, 0], [330, -7], [366, 30], [400, 2], [446, 0], [540, -5], [590, 24], [629, 1], [640, 0], [656, -2], [665, 2], [680, 1], [740, -9], [816, 0], [880, 2], [940, 5], [960, 8.2], [1010, -7], [1050, 16], [k(1160), 3], [k(1199), 0], [k(1215), 10], [k(1250), -3], [k(1300), 12]].map(([s, d]) => { const p = T.pos(s, d); return { s, d, x: r3(p.x), z: r3(p.z), ride: r3(T.ride(s, d)), ground: r3(T.ground(s, d)) }; });
  let grey = null; if (fs.existsSync(path.join(HERE, 'grey.cjs'))) grey = require('./grey.cjs')(doc, T, path.join(HERE, 'course-grey.glb')); if (fs.existsSync(path.join(HERE, 'map.cjs'))) require('./map.cjs')(doc, T, path.join(HERE, 'course-map.png'));
  const js = JSON.stringify(doc, null, 1).replace(/\[\s+(-?[\d.e-]+(?:,\s+-?[\d.e-]+)*)\s+\]/g, (m, a) => '[' + a.replace(/\s+/g, ' ') + ']');
  fs.writeFileSync(path.join(HERE, 'COURSE.json'), js); fs.writeFileSync(path.join(GAME, 'models/hp3/course.json'), JSON.stringify(doc));
  if (process.argv[2]) { fs.mkdirSync(process.argv[2], { recursive: true }); for (const f of ['COURSE.json', 'COURSE-NOTES.md', 'course-grey.glb', 'hp3_course.py', 'course-map.png']) if (fs.existsSync(path.join(HERE, f))) fs.copyFileSync(path.join(HERE, f), path.join(process.argv[2], f)); }

  // ---------- checks ----------
  const bad = [], ang = (a, b) => Math.round(Math.atan2(a, b) / DEG);
  for (const E of doc.jumps) { const f = T.flight(E); if (E.kind === 'pipe') { console.log(`${E.id.padEnd(8)} pipe side ${E.side} lip ${E.lip} land ${E.landS} T ${f.T} H ${f.H} along s ${r2(f.v)} m/s`); continue; }
    let clear = 1e9, at = 0; for (let u = 0.03; u < 0.985; u += 0.01) { const s = f.s0 + f.D * u; if (f.mode(u) === 'rail' || T.inVoid(s)) continue; const c = f.y(u) - T.ride(s, 0); if (c < clear) { clear = c; at = s; } }
    if (clear < -0.02) bad.push(`${E.id}: ${r2(clear)} m into the snow at ${r2(at)}`); if (T.inVoid(f.s1)) bad.push(`${E.id}: lands in ${T.inVoid(f.s1).id}`);
    const lip = ang(T.ride(E.lip - 0.01) - T.ride(E.lip - 0.5), 0.49), out = ang(f.dy(0.001), f.v), dn = ang(f.dy(0.999), f.v), gr = ang(T.ride(f.s1 + 1) - T.ride(f.s1 - 0.2), 1.2); if (Math.abs(lip - out) > 9) bad.push(`${E.id}: leaves the lip at ${out} degrees, the lip points to ${lip}`); if (gr - dn > 17 || dn > gr + 3) bad.push(`${E.id}: lands at ${dn} on snow of ${gr} degrees`);
    console.log(`${E.id.padEnd(8)} ${E.kind.padEnd(5)} v ${r2(f.v)} T ${f.T} D ${r2(f.D)} H ${r2(f.H)} falls ${r2(f.y0 - f.y1)} | lip ${lip} leaves ${out} | lands ${dn} snow ${gr} | clear ${r2(clear)}${E.rail ? ` | rail ${E.rail.s0}..${E.rail.s1} slope ${ang(E.rail.y1 - E.rail.y0, E.rail.len)}` : ''}`); }
  for (const b of doc.bends) for (const E of doc.jumps) if (b.s1 > E.lip - 17.99 && b.s0 < E.landS + 1.5) bad.push(`bend ${b.s0}..${b.s1} in the straight of ${E.id}`);
  let steep = 0, minR = 1e9; for (let s = 0; s < FIN; s += 0.5) { steep = Math.max(steep, Yl(s) - Yl(s + 1)); const c = Math.abs(headAt(s + 0.5) - headAt(s - 0.5)) * DEG; if (c > 1e-6) minR = Math.min(minR, 1 / c); }
  { const f = T.flight(by.q9), under = f.y((tMid - f.s0) / f.D) - (train.rail + train.height); console.log('over the train', r2(under)); if (under < 1.2) bad.push('train too high: ' + r2(under)); }
  for (const S of sets) if (S.d && !/ice-fall|gorge|church/.test(S.id)) { const w = T.blocked(S.s, S.d, Math.min(S.size[0], S.size[2]) / 2, S.size[1]); if (w) bad.push(`set ${S.id}: ${w}`); }
  console.log('roofs', roofs.map((R) => `${R.id} eave ${r2(R.yEave - Y(R.eave))} ridge ${r2(R.yRidge - Y(R.ridge))} over the snow, downhill eave ${r2((R.yEave2 ?? (R.yLip > R.yRidge ? R.yLip : R.yEave)) - Y(R.eave2))}`).join(' | '));
  console.log('start height', r2(Y(0)), 'steepest', ang(steep, 1), 'tightest bend R', r2(minR), 'pipe line', r2(T.pipeLine.length), 'm, lips', T.pipeLine.lips.map(r2).join(' '), 'json KB', Math.round(js.length / 1024), 'grey', JSON.stringify(grey));
  console.log(bad.length ? 'BAD\n' + [...new Set(bad)].join('\n') : 'all checks fine');
})();
