// blender/hp2/course.cjs: the new Halfpipe course "Sky Peaks" as data (COURSE.json) and a grey reference model (course-grey.glb).
// node course.cjs <outDir>. No dependencies. The game (halfpipe.js, new mode) lays the course out with the same rules (layout()), so
// the numbers here are the ones the rider really rides. Frame: three.js / glTF, +Y up, 1 unit = 1 m, the rider goes DOWN the hill
// towards +Z; +X = his left as he rides (the screen's right is -X). The snow plane: y = -z * tan(17 deg).
const fs = require('fs'), path = require('path');
const OUT = process.argv[2] || '.';
const SL = Math.tan(17 * Math.PI / 180), r3 = (v) => Math.round(v * 1000) / 1000, yP = (z) => -z * SL;

// ---- the sections, in the run's one fixed order (the shapes are the game's own: halfpipe.js FEAT / BIG) ----
const SEC = [
  { k: 'kick', id: 'k1', name: 'KICKER', world: 1, len: 4, lip: 1.0, w: 3.6, back: 1.4, T: 1.05, H: 1.4, table: 0, accent: '#119cff' },
  { k: 'rail', id: 'r1', name: 'RAIL', world: 1, L: 13, h: 0.5, look: 'rail', top: 0.07, accent: '#ff7032' },
  { k: 'rail', id: 'r2', name: 'BOX', world: 1, L: 13, h: 0.42, look: 'box', top: 0.02, boxW: 0.7, accent: '#ad66ff' },
  { k: 'kick', id: 'k2', name: 'TABLE TOP', world: 2, len: 4.5, lip: 1.3, w: 5, table: 6, back: 1.8, T: 1.45, H: 1.9, accent: '#ffcc1a' },
  { k: 'cave', id: 'cave', name: 'CAMPFIRE CAVE', world: 2, L: 24 },
  { k: 'kick', id: 'k4', name: 'STEP-UP', world: 2, len: 4, lip: 1.15, w: 4, back: 1.4, T: 1.15, H: 1.6, table: 0, accent: '#87ca3b' },
  { k: 'pipe', id: 'p', name: 'HALFPIPE', world: 3 },
  { k: 'rail', id: 'r3', name: 'RAINBOW RAIL', world: 4, L: 14, h: 0.45, arch: 1.0, look: 'rainbow', top: 0.07, accent: '#ff7032' },
  { k: 'rail', id: 'r4', name: 'FUN BOX', world: 4, L: 12, h: 0.5, look: 'funbox', fun: true, top: 0.02, boxW: 0.7, accent: '#ad66ff' },
  { k: 'kick', id: 'k3', name: 'GAP JUMP', world: 4, len: 5, lip: 1.5, w: 4.4, back: 1.6, T: 1.35, H: 1.9, table: 0, gap: true, accent: '#119cff' },
  { k: 'big', id: 'big', name: 'BIG AIR', world: 4, len: 12, lip: 4.6, w: 9, back: 5, T: 3.6, H: 8.5, table: 0, accent: '#ff7032' }];
const PIPE = { FLAT: 2.6, R: 4.8, WALLV: 0.3, DECK: 3.0, len: 125 };   // (the game's own: halfpipe.json flat / R / wallV, build() sets them; DECK in halfpipe.js)
// where a jump can really come down (metres past its lip, from bot runs of the live game: the slowest after a wipeout, the longest with slow-motion tricks)
const LAND = require('./landings.json');

// ---- layout: halfpipe.js layout() for the straight route, plus the cave's room ----
let z = 6; const F = {};
for (const S of SEC) { F[S.id] = S;
  if (S.k === 'kick') { S.s = z + 12; S.lipZ = S.s + S.len; z = S.s + S.len + S.table + S.back + S.T * 11 + 4; }
  else if (S.k === 'rail') { S.a = z + 6; S.b = S.a + S.L; z = S.b + 12; }
  else if (S.k === 'cave') { S.a = z + 2; S.b = S.a + S.L; z = S.b + 2; }
  else if (S.k === 'pipe') { S.a = z + 14; S.b = S.a + PIPE.len; z = S.b + 12; }
  else { S.s = z + 32; S.lipZ = S.s + S.len; z = S.s + S.len + 96 + 20; } }
const STOP_Z = z, END = STOP_Z + 12;
const BIG = F.big, FIN_Z = r3(BIG.lipZ + LAND.big.max + 14), STOP = r3(FIN_Z + 10);   // the finish gate just past the longest big-air landing; he rides through it and stops 10 m on

// ---- worlds (z ranges along the run) ----
const WORLDS = [
  { id: 1, name: 'Pine Village', z0: -70, z1: r3(F.r2.b + 12) },
  { id: 2, name: 'Snowy Canyon', z0: r3(F.r2.b + 12), z1: r3(F.p.a - 14) },
  { id: 3, name: 'Frozen Halfpipe', z0: r3(F.p.a - 14), z1: r3(F.p.b + 12) },
  { id: 4, name: 'Sky Islands', z0: r3(F.p.b + 12), z1: r3(STOP + 40) }];

// ---- shapes ----
const kickProf = (K) => { const P = []; for (let i = 0; i <= 12; i++) P.push([K.len * i / 12, K.lip * Math.pow(i / 12, 1.7)]); P.push([K.len + 0.35 + K.table, K.lip]); P.push([K.len + 0.35 + K.table + K.back, 0]); return P.map(([u, h]) => [r3(u), r3(h)]); };
const funHump = (u) => u < 1 || u > 11 ? 0 : u < 3 ? 0.05 * (1 - Math.cos(Math.PI * (u - 1) / 2)) : u <= 9 ? 0.1 : 0.05 * (1 + Math.cos(Math.PI * (u - 9) / 2));
const railH = (R, zz) => { const u = Math.max(0, Math.min(1, (zz - R.a) / (R.b - R.a))); return R.h + (R.arch ? R.arch * Math.sin(Math.PI * u) : 0) + (R.fun ? funHump(u * 12) : 0); };
const pipeY = (ad) => { const P = PIPE; if (ad <= P.FLAT) return 0; if (ad <= P.FLAT + P.R) { const x = ad - P.FLAT; return P.R - Math.sqrt(Math.max(0, P.R * P.R - x * x)); } return P.R + P.WALLV; };
const pipeProf = () => { const P = PIPE, o = [[0, 0], [P.FLAT, 0]]; for (let i = 1; i <= 10; i++) { const x = P.FLAT + P.R * i / 10; o.push([x, pipeY(x)]); } const top = P.R + P.WALLV; o.push([P.FLAT + P.R, top], [P.FLAT + P.R + P.DECK, top]); return o.map(([x, y]) => [r3(x), r3(y)]); };
const PIPE_HW = PIPE.FLAT + PIPE.R + PIPE.DECK, PIPE_TOP = PIPE.R + PIPE.WALLV;

// ---- the gaps (no ground: clouds far below) ----
const K3 = F.k3, R3 = F.r3, VOIDS = [
  { id: 'void_rainbow', why: 'the rainbow rail is a bridge between two islands: nothing under it', z0: r3(R3.a + 2.5), z1: r3(R3.b - 2.5), hw: 40 },
  { id: 'void_gap', why: 'the gap jump: clouds in the gap', z0: r3(K3.lipZ + 0.35 + K3.back + 0.4), z1: r3(K3.lipZ + LAND.k3.min - 1.0), hw: 40 },
  { id: 'void_big', why: 'the big air flies from the canyon island onto the last island', z0: r3(BIG.lipZ + 0.35 + BIG.back + 1), z1: r3(BIG.lipZ + LAND.big.min - 2.0), hw: 60 }];

// ---- the space the rider and the camera need (nothing solid inside): boxes in the slope frame ----
// each: z0..z1 along the run, x0..x1 across, h0..h1 above the snow plane y = -z*tan17 (so the box leans with the hill)
const KO = [];
const ko = (id, z0, z1, x0, x1, h0, h1, why) => KO.push({ id, z0: r3(z0), z1: r3(z1), x0: r3(x0), x1: r3(x1), h0: r3(h0), h1: r3(h1), why });
ko('ko_run', -6, STOP + 6, -5, 5, 0, 6.5, 'the ride line (he carves up to 1.45 m either side) and the follow camera (6-8.5 m behind him, 2.6-3.4 m over him)');
ko('ko_menu', -4, 6, -5, 5, 0, 3.5, 'the menu camera circles him at 3.6 m, 1.5 m up, at z = 1');
ko('ko_classline', -62, 12, -3.5, 8.5, 0, 5, 'class mode: up to 20 riders wait in one file behind the start (to z -56); the teacher board camera stands at x 6, 3.4 m up, z 10, looking back up the line');
for (const K of [F.k1, F.k2, F.k4, F.k3]) ko('ko_air_' + K.id, K.s - 2, K.lipZ + LAND[K.id].max + 4, -4.5, 4.5, 0, K.lip + K.H + 4, K.name + ': the air and the camera over the kicker');
ko('ko_pipe', F.p.a - 30, F.p.b + 6, -(PIPE_HW + 0.5), PIPE_HW + 0.5, -0.1, PIPE_TOP + 8, 'the halfpipe: airs up to 5 m over the lips, the camera up to 5.2 m across; only the pipe itself inside');
ko('ko_big', BIG.s - 42, BIG.lipZ + LAND.big.max + 6, -7, 7, 0, BIG.lip + BIG.H + 6, 'BIG AIR: run-in (camera higher and 8.5 m back), the flight 8.5 m up, the landing');
ko('ko_cave', F.cave.a - 4, F.cave.b + 4, -6, 6, 0, 6.5, 'inside the cave: the camera rides at most 5.1 m over the snow; the roof at least 6.5 m up, walls at least 6 m out');
ko('ko_finish', FIN_Z - 6, STOP + 16, -9, 9, 0, 7, 'the finish and the podium scene (built in code where he stops, about 8 m wide)');

// ---- the doc ----
const kick = (K) => ({ id: K.id, kind: K.k === 'big' ? 'bigair' : 'kicker', name: K.name, world: K.world, accent: K.accent, x: 0, s: r3(K.s), lipZ: r3(K.lipZ), len: K.len, lip: K.lip, width: K.w, table: K.table, back: K.back, airTime: K.T, airHeight: K.H,
  lipBar: { z0: r3(K.lipZ), z1: r3(K.lipZ + 0.36), h: r3(K.lip + 0.06), note: 'the lip edge; the accent colour, white chevrons on the run-in' },
  profile: kickProf(K), profileNote: '[u, h]: u metres down the run from s, h metres over the snow plane; the ride surface; sides straight down to 0.3 m under the snow',
  landing: { min: LAND[K.id].min, max: LAND[K.id].max, note: 'metres past the lip where he can come down' } });
const rail = (R) => ({ id: R.id, kind: R.look, name: R.name, world: R.world, accent: R.accent, x: 0, a: r3(R.a), b: r3(R.b), h: R.h, arch: R.arch || 0, funHump: !!R.fun, boxWidth: R.boxW || null, riderTop: R.top,
  topLine: Array.from({ length: 29 }, (_, i) => { const zz = R.a + (R.b - R.a) * i / 28; return [r3(zz), r3(railH(R, zz))]; }), topNote: '[z, h]: the top of the bar or box over the snow plane (he stands riderTop higher); he hops on 1.4 m before a and off over the last metre to b + 2' });
const doc = {
  name: 'Sky Peaks', version: 1, made: '2026-12-21 by C1 (blender/hp2/course.cjs)',
  frame: { up: '+Y', units: 'metres', downhill: '+Z', riderLeft: '+X', blender: 'Blender glTF import maps game (x, y, z) to Blender (x, -z, y): downhill is Blender -Y, up is +Z. Use the default glTF importer and exporter (+Y up), never move the grey reference, and export each world GLB in place (its world position, no root transform)',
    snowPlane: 'y = -z * 0.305731 (17 degrees); the piste is this plane, flat across, no rolls, no banking', slope: r3(SL) },
  piste: { halfWidth: 9, note: 'the groomed piste |x| <= 9 m everywhere on the islands (the pipe world: the pipe and its decks); match the plane to 2 cm where he rides', islandTopMinHalfWidth: 16, islandNote: 'snowy island top at least 16 m out from the line (pipe world: decks to |x| 10.4, island top from there to at least |x| 14.4), then the rocky edge and underside; outside the keep-out boxes everything is free' },
  start: { z: 1, gateZ: 4, note: 'he waits at z = 1 (menu); start gate at z = 4: posts outside |x| 7.5 (the class board camera stands at x 6 just below it), top at least 4.8 m; the start hut beside, outside |x| 9; the piste and island run uphill to z -70 (the class line waits there)' },
  finish: { gateZ: FIN_Z, stopZ: STOP, note: 'finish gate at gateZ (inner width at least 12 m, top at least 6 m); he slows to a stop about stopZ; the podium scene (code) is built where he stops' },
  worlds: WORLDS,
  sections: SEC.map((S) => S.k === 'kick' || S.k === 'big' ? kick(S) : S.k === 'rail' ? rail(S) : S.k === 'cave' ? { id: 'cave', kind: 'cave', name: S.name, world: 2, a: r3(S.a), b: r3(S.b), inner: { halfWidth: 6.5, height: 6.8 }, note: 'a short ride through the campfire cave: mouth at a, out at b; the piste runs straight through; the campfire in a side bay at x -7.5 .. -10 (outside the keep-out), warm light' }
    : { id: 'p', kind: 'pipe', name: S.name, world: 3, a: r3(S.a), b: r3(S.b), x: 0, flat: PIPE.FLAT, radius: PIPE.R, vert: PIPE.WALLV, deck: PIPE.DECK, top: r3(PIPE_TOP), halfWidth: PIPE_HW, profile: pipeProf(),
      profileNote: '[x, y] for x >= 0 (mirror for x < 0), y over the snow plane, the same along a..b; he enters the flat bottom at a from the piste (the bottom is the plane itself); the lips at |x| = 7.4, 5.1 m up; decks 3 m wide (to |x| = 10.4); both ends open to the piste at the bottom, the walls ending in ramps down to the snow' }),
  voids: VOIDS, keepOut: KO,
  questions: 15, timing: 'as the live game: 4 kickers, 4 rails, 5 pipe airs, the big air (2) = 15',
  end: r3(END) };
fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(path.join(OUT, 'COURSE.json'), JSON.stringify(doc, null, 1));

// ---- course-grey.glb ----
const MATS = [['snow', [0.86, 0.88, 0.92, 1]], ['piste', [0.72, 0.75, 0.8, 1]], ['feature', [0.45, 0.48, 0.55, 1]], ['accent', [1, 0.44, 0.2, 1]], ['rail', [0.25, 0.27, 0.32, 1]], ['pipe', [0.6, 0.72, 0.82, 1]], ['void', [1, 0.15, 0.15, 0.35]], ['keepout', [1, 0.85, 0.1, 0.18]], ['line', [1, 0.8, 0.1, 1]], ['marker', [0.07, 0.6, 1, 1]]];
const MI = Object.fromEntries(MATS.map(([n], i) => [n, i]));
const nodes = [];
const mesh = (name, mat, tris) => { if (tris.length) nodes.push({ name, mat: MI[mat], tris }); };   // tris: flat list of [x,y,z] triples
const quad = (o, a, b, c, d) => o.push(a, b, c, a, c, d);
const P = (x, h, zz) => [x, yP(zz) + h, zz];
// piste strips per world, minus the voids; island top band to 16 m (lighter)
const cuts = VOIDS.map((v) => [v.z0, v.z1]);
const spans = (z0, z1) => { let L = [[z0, z1]]; for (const [a, b] of cuts) L = L.flatMap(([p, q]) => b <= p || a >= q ? [[p, q]] : [[p, Math.min(q, a)], [Math.max(p, b), q]].filter(([u, w]) => w - u > 0.01)); return L; };
for (const W of WORLDS) { const pi = [], is = []; for (const [z0, z1] of spans(W.z0, W.z1)) for (let zz = z0; zz < z1 - 1e-6; zz += 5) { const zb = Math.min(z1, zz + 5);
  const inPipe = (q) => q > F.p.a - 1e-6 && q < F.p.b + 1e-6, pa = zz >= F.p.a - 1e-6 && zb <= F.p.b + 1e-6;
  if (!pa) quad(pi, P(-9, 0, zz), P(-9, 0, zb), P(9, 0, zb), P(9, 0, zz));
  for (const sd of [-1, 1]) { const x0 = pa ? sd * PIPE_HW : sd * 9, x1 = pa ? sd * (PIPE_HW + 4) : sd * 16, h = pa ? PIPE_TOP : 0; const A = P(x0, h, zz), B = P(x0, h, zb), C = P(x1, h, zb), D = P(x1, h, zz); sd > 0 ? quad(is, A, D, C, B) : quad(is, A, B, C, D); } }
  // fix the winding of the piste quads (+Y faces): (-9,zz) (-9,zb) (9,zb) -> normal up? cross((0,dy,5),(18,dy2,5)) -> computed below by flipping if needed
  mesh('Piste_W' + W.id, 'piste', pi); mesh('IslandTopMin_W' + W.id, 'snow', is); }
// kickers
for (const K of [F.k1, F.k2, F.k4, F.k3, BIG]) { const pr = kickProf(K), hw = K.w / 2, t = [], sd2 = [];
  for (let i = 0; i < pr.length - 1; i++) { const [u0, h0] = pr[i], [u1, h1] = pr[i + 1]; quad(t, P(-hw, h0, K.s + u0), P(-hw, h1, K.s + u1), P(hw, h1, K.s + u1), P(hw, h0, K.s + u0));
    for (const x of [-hw, hw]) quad(sd2, P(x, -0.3, K.s + u0), P(x, h0, K.s + u0), P(x, h1, K.s + u1), P(x, -0.3, K.s + u1)); }
  mesh((K === BIG ? 'BigAir' : 'Kicker_' + K.id), 'feature', t.concat(sd2));
  const lb = []; box(lb, 0, K.lip + 0.06, K.lipZ + 0.18, K.w + 0.04, 0.09, 0.36); mesh('Lip_' + K.id, 'accent', lb); }
function box(o, x, h, zc, wx, wy, wz) {   // a box in the slope frame (its bottom follows the plane), centred (x, h over the plane, zc)
  const xs = [x - wx / 2, x + wx / 2], hs = [h - wy / 2, h + wy / 2], zs = [zc - wz / 2, zc + wz / 2], v = (i, j, k) => P(xs[i], hs[j], zs[k]);
  quad(o, v(0, 1, 0), v(0, 1, 1), v(1, 1, 1), v(1, 1, 0)); quad(o, v(0, 0, 0), v(1, 0, 0), v(1, 0, 1), v(0, 0, 1));
  quad(o, v(0, 0, 0), v(0, 0, 1), v(0, 1, 1), v(0, 1, 0)); quad(o, v(1, 0, 0), v(1, 1, 0), v(1, 1, 1), v(1, 0, 1));
  quad(o, v(0, 0, 0), v(0, 1, 0), v(1, 1, 0), v(1, 0, 0)); quad(o, v(0, 0, 1), v(1, 0, 1), v(1, 1, 1), v(0, 1, 1)); }
// rails and boxes: the top line as a chain of thin boxes (a rail 0.08 m round, a box its width), posts to the snow (none over a void)
for (const R of [F.r1, F.r2, F.r3, F.r4]) { const t = [], wx = R.boxW || 0.1, N = 28;
  for (let i = 0; i < N; i++) { const za = R.a + (R.b - R.a) * i / N, zb = R.a + (R.b - R.a) * (i + 1) / N, ha = railH(R, za), hb = railH(R, zb), th = R.boxW ? 0.16 : 0.08;
    for (const [x0, x1] of [[-wx / 2, wx / 2]]) { quad(t, P(x0, ha, za), P(x0, hb, zb), P(x1, hb, zb), P(x1, ha, za)); quad(t, P(x0, ha - th, za), P(x1, ha - th, za), P(x1, hb - th, zb), P(x0, hb - th, zb)); for (const x of [x0, x1]) quad(t, P(x, ha - th, za), P(x, ha, za), P(x, hb, zb), P(x, hb - th, zb)); } }
  for (const f of [0.08, 0.5, 0.92]) { const zz = R.a + (R.b - R.a) * f; if (VOIDS.some((v) => zz > v.z0 && zz < v.z1)) continue; const h = railH(R, zz); box(t, 0, h / 2 - 0.05, zz, 0.12, h - 0.1, 0.12); }
  mesh('Rail_' + R.id + '_' + R.look, 'rail', t); }
// the pipe: the profile extruded a..b, both sides
{ const pr = pipeProf(), t = []; for (let zz = F.p.a; zz < F.p.b - 1e-6; zz += 5) { const zb = Math.min(F.p.b, zz + 5);
  for (const sd of [1, -1]) for (let i = 0; i < pr.length - 1; i++) { const [x0, h0] = pr[i], [x1, h1] = pr[i + 1]; const A = P(sd * x0, h0, zz), B = P(sd * x0, h0, zb), C = P(sd * x1, h1, zb), D = P(sd * x1, h1, zz); sd > 0 ? quad(t, A, B, C, D) : quad(t, A, D, C, B); } }
  mesh('Pipe', 'pipe', t); }
// the cave as a grey arch frame (a placeholder: Blender C builds it)
{ const C = F.cave, t = []; for (const zz of [C.a, C.b]) { box(t, -7.2, 3.6, zz, 1.2, 7.2, 1.0); box(t, 7.2, 3.6, zz, 1.2, 7.2, 1.0); box(t, 0, 7.4, zz, 15.6, 1.0, 1.0); } mesh('Cave_MouthFrames', 'feature', t); }
// start and finish gates (frames), the podium spot
{ const t = []; for (const [zz, w, h] of [[4, 15.2, 4.8], [FIN_Z, 12.5, 6.2]]) { box(t, -w / 2 - 0.3, h / 2, zz, 0.6, h, 0.6); box(t, w / 2 + 0.3, h / 2, zz, 0.6, h, 0.6); box(t, 0, h + 0.3, zz, w + 1.2, 0.6, 0.6); } mesh('Gates_StartFinish', 'marker', t);
  const p = []; box(p, 0, 0.05, STOP, 8, 0.1, 4); mesh('PodiumSpot', 'marker', p); }
// the ride line, voids, keep-out
{ const t = []; for (let zz = -4; zz < STOP; zz += 2) { if (VOIDS.some((v) => zz + 1 > v.z0 && zz + 1 < v.z1)) continue; quad(t, P(-0.12, 0.03, zz), P(-0.12, 0.03, zz + 2), P(0.12, 0.03, zz + 2), P(0.12, 0.03, zz)); } mesh('RideLine', 'line', t); }
for (const v of VOIDS) { const t = []; quad(t, P(-v.hw / 4, -0.5, v.z0), P(-v.hw / 4, -0.5, v.z1), P(v.hw / 4, -0.5, v.z1), P(v.hw / 4, -0.5, v.z0)); mesh(v.id.replace('void', 'Void'), 'void', t); }
for (const k of KO) { const t = []; const xs = [k.x0, k.x1], hs = [k.h0, k.h1], zs = [k.z0, k.z1], v = (i, j, q) => P(xs[i], hs[j], zs[q]);
  quad(t, v(0, 1, 0), v(0, 1, 1), v(1, 1, 1), v(1, 1, 0)); quad(t, v(0, 0, 0), v(0, 0, 1), v(0, 1, 1), v(0, 1, 0)); quad(t, v(1, 0, 0), v(1, 1, 0), v(1, 1, 1), v(1, 0, 1)); quad(t, v(0, 0, 0), v(0, 1, 0), v(1, 1, 0), v(1, 0, 0)); quad(t, v(0, 0, 1), v(1, 0, 1), v(1, 1, 1), v(0, 1, 1));
  mesh('KeepOut_' + k.id.replace('ko_', ''), 'keepout', t); }

// make every triangle face its outward side up / out: flip any face whose normal points down (open sheets: piste, tops, lip boxes are closed)
function norm(a, b, c) { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1; return n.map((q) => q / l); }
for (const N of nodes) if (/^(Piste|IslandTopMin|Void|RideLine)/.test(N.name)) for (let i = 0; i < N.tris.length; i += 3) { const n = norm(N.tris[i], N.tris[i + 1], N.tris[i + 2]); if (n[1] < 0) [N.tris[i + 1], N.tris[i + 2]] = [N.tris[i + 2], N.tris[i + 1]]; }

// GLB writer: one mesh per node, flat normals, no indices
const bufs = [], views = [], accs = [], meshes = [], gnodes = []; let off = 0;
const addView = (arr) => { const b = Buffer.from(arr.buffer); views.push({ buffer: 0, byteOffset: off, byteLength: b.length, target: 34962 }); bufs.push(b); off += b.length; const pad = (4 - (off % 4)) % 4; if (pad) { bufs.push(Buffer.alloc(pad)); off += pad; } return views.length - 1; };
let tris = 0;
for (const N of nodes) { const n = N.tris.length, pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  for (let i = 0; i < n; i += 3) { const nn = norm(N.tris[i], N.tris[i + 1], N.tris[i + 2]); for (let j = 0; j < 3; j++) { const p = N.tris[i + j]; for (let k = 0; k < 3; k++) { pos[(i + j) * 3 + k] = p[k]; nor[(i + j) * 3 + k] = nn[k]; mn[k] = Math.min(mn[k], p[k]); mx[k] = Math.max(mx[k], p[k]); } } }
  const pv = addView(pos), nv = addView(nor); accs.push({ bufferView: pv, componentType: 5126, count: n, type: 'VEC3', min: mn, max: mx }, { bufferView: nv, componentType: 5126, count: n, type: 'VEC3' });
  meshes.push({ name: N.name, primitives: [{ attributes: { POSITION: accs.length - 2, NORMAL: accs.length - 1 }, material: N.mat }] }); gnodes.push({ name: N.name, mesh: meshes.length - 1 }); tris += n / 3; }
const gl = { asset: { version: '2.0', generator: 'C1 blender/hp2/course.cjs' }, scene: 0, scenes: [{ name: 'SkyPeaks_CourseGrey', nodes: gnodes.map((_, i) => i) }], nodes: gnodes, meshes, accessors: accs, bufferViews: views, buffers: [{ byteLength: off }],
  materials: MATS.map(([name, c]) => ({ name: 'Grey_' + name, pbrMetallicRoughness: { baseColorFactor: c, metallicFactor: 0, roughnessFactor: 0.9 }, alphaMode: c[3] < 1 ? 'BLEND' : 'OPAQUE', doubleSided: c[3] < 1 })) };
let js = Buffer.from(JSON.stringify(gl)); js = Buffer.concat([js, Buffer.alloc((4 - js.length % 4) % 4, 0x20)]); const bin = Buffer.concat(bufs);
const hdr = Buffer.alloc(12); hdr.writeUInt32LE(0x46546C67, 0); hdr.writeUInt32LE(2, 4); hdr.writeUInt32LE(12 + 8 + js.length + 8 + bin.length, 8);
const ch = (t, b) => { const h = Buffer.alloc(8); h.writeUInt32LE(b.length, 0); h.writeUInt32LE(t, 4); return Buffer.concat([h, b]); };
fs.writeFileSync(path.join(OUT, 'course-grey.glb'), Buffer.concat([hdr, ch(0x4E4F534A, js), ch(0x004E4942, bin)]));
console.log(JSON.stringify({ nodes: nodes.length, tris, stop: STOP, finish: FIN_Z, end: END, worlds: WORLDS.map((w) => [w.z0, w.z1]), secs: SEC.map((S) => [S.id, r3(S.s ?? S.a), r3(S.lipZ ?? S.b)]), voids: VOIDS.map((v) => [v.id, v.z0, v.z1]) }));
