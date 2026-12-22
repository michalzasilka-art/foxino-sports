// blender/hp2/course.cjs: the Halfpipe course "Sky Peaks" as data (COURSE.json) and a grey reference model (course-grey.glb).
// node course.cjs <outDir>. No dependencies. The game (halfpipe.js, Sky Peaks) reads COURSE.json and rides exactly these numbers.
// Frame: three.js / glTF, +Y up, 1 unit = 1 m, the rider goes DOWN the hill towards +Z; +X = his left as he rides (the screen's right is -X).
// The snow plane: y = -z * tan(17 deg).
// VERSION 2 (2026-12-22, Michal: "make the Uramp not that icy and make the forest deeper then make the jumps crazier"): bigger lips, longer and
// higher airs on a fixed flight (he always comes down at the same place, right or wrong answer), a log cabin to fly over, a snow ring on the
// table top, a real step-up, a gap three times as wide, two giant rings on the Big Air. Worlds 2-4 slide downhill as whole blocks.
// VERSION 3 (2026-12-22, Michal: "add some interesting jumps, like jumping over a river, or going onto a normal Austrian house that is covered in
// snow and jumping on them"): a RIVER JUMP at the end of world 1, two AUSTRIAN HOUSES in place of the step-up (he jumps onto roof 1, rides it, hops
// the lane to roof 2, rides it and flies off its end), a narrower forest piste. 17 questions. Worlds 2-4 slide again as whole blocks.
const fs = require('fs'), path = require('path');
const OUT = process.argv[2] || '.';
const SL = Math.tan(17 * Math.PI / 180), r3 = (v) => Math.round(v * 1000) / 1000, r2 = (v) => Math.round(v * 100) / 100, yP = (z) => -z * SL;
const ss5 = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * t * (t * (t * 6 - 15) + 10); };

// ---- the sections, in the run's one fixed order ----
// kick: len (ramp length), lip (height), w (width), table (flat top after the lip), back (the slope back down), T (air time s), H (the arc over the
// straight line lip -> landing), D (flight: metres from the lip to where he lands), land (landing height over the plane: the step-up), runout
const SEC = [
  { k: 'kick', id: 'k1', name: 'KICKER', world: 1, len: 4.2, lip: 1.9, w: 4.2, back: 2.2, table: 0, T: 1.6, H: 3.6, D: 16, runout: 7, accent: '#119cff', over: 'cabin' },
  { k: 'rail', id: 'r1', name: 'RAIL', world: 1, L: 13, h: 0.5, look: 'rail', top: 0.07, accent: '#ff7032' },
  { k: 'rail', id: 'r2', name: 'BOX', world: 1, L: 13, h: 0.42, look: 'box', top: 0.02, boxW: 0.7, accent: '#ad66ff' },
  { k: 'kick', id: 'rv', name: 'RIVER JUMP', world: 1, len: 5.4, lip: 2.4, w: 4.8, back: 2.2, table: 0, T: 2.05, H: 3.7, D: 21, runout: 12, accent: '#19c8c0', river: { gap: 0.45, len: 15, under: 0.6, touch: 2.2 } },
  { k: 'kick', id: 'k2', name: 'TABLE TOP', world: 2, len: 5.5, lip: 2.5, w: 6, table: 10, back: 2.6, T: 2.2, H: 4.8, D: 21.4, runout: 12, accent: '#ffcc1a', rings: [{ f: 0.4, rIn: 3.6, rOut: 4.6, stand: true }] },
  { k: 'cave', id: 'cave', name: 'CAMPFIRE CAVE', world: 2, L: 24 },
  { k: 'kick', id: 'k4', name: 'ROOF JUMP', world: 2, len: 6, lip: 2.8, w: 4.6, back: 2.2, table: 0, T: 1.8, H: 3.6, D: 16.5, runout: 0, accent: '#87ca3b', onto: 0 },
  { k: 'roof', id: 'h2', name: 'ROOF HOP', world: 2, T: 1.15, H: 1.7, off: 0, onto: 1, in: 3 },
  { k: 'roof', id: 'h3', name: 'ROOF DROP', world: 2, T: 2.2, H: 4.4, D: 19, off: 1, runout: 7 },
  { k: 'pipe', id: 'p', name: 'HALFPIPE', world: 3 },
  { k: 'rail', id: 'r3', name: 'RAINBOW RAIL', world: 4, L: 14, h: 0.45, arch: 1.0, look: 'rainbow', top: 0.07, accent: '#ff7032' },
  { k: 'rail', id: 'r4', name: 'FUN BOX', world: 4, L: 12, h: 0.5, look: 'funbox', fun: true, top: 0.02, boxW: 0.7, accent: '#ad66ff' },
  { k: 'kick', id: 'k3', name: 'GAP JUMP', world: 4, len: 6.5, lip: 3.0, w: 5.2, back: 2.6, table: 0, T: 2.4, H: 5.2, D: 22.8, runout: 7, gap: true, accent: '#119cff' },
  { k: 'big', id: 'big', name: 'BIG AIR', world: 4, len: 18, lip: 7.5, w: 10, back: 7, table: 0, T: 4.6, H: 14, D: 69, accent: '#ff7032', rings: [{ f: 0.2, rIn: 4.5, rOut: 5.2 }, { f: 0.433, rIn: 4.5, rOut: 5.2 }] }];
const PIPE = { FLAT: 2.6, R: 4.8, WALLV: 0.3, DECK: 3.0, len: 125 };   // (the game's own: halfpipe.json flat / R / wallV; DECK in halfpipe.js)
const PIPE_AIR = { H0: 4.48, Hs: 0.224, T0: 1.36, Ts: 0.071, lvMax: 11 };   // (v2: the pipe airs 40 % higher: H = H0 + Hs * level, T = T0 + Ts * level, level = the streak, 0..11)
// the two houses he rides over: his strip on the pressed ridge snow. h0: the strip over the snow plane at the uphill end; it falls 9 degrees while the
// hill falls 17, so it stands higher and higher over the snow; house 2 ends in a small snow lip
const HOUSE = { L: 15, h0: 4.4, slope: 9, lane: 6.5, strip: 3.4, hw: 4.5, eave: 5.6, in: 4, lip: 0.6, lipLen: 3 };
const HOUSES = [{ id: 'house_1', lip: 0 }, { id: 'house_2', lip: HOUSE.lip }];
const stripH = (B, zz) => HOUSE.h0 + (SL - Math.tan(HOUSE.slope * Math.PI / 180)) * (zz - B.z0) + (B.lip ? B.lip * Math.pow(Math.max(0, (zz - (B.z1 - HOUSE.lipLen)) / HOUSE.lipLen), 1.7) : 0);
const BODY = 1.3, CLEAR = 1.7;   // (Foxino 1.3 m tall; his board's point is the pivot of every flip, so upside down his head is 1.3 m under it)

// the flight: f = 0..1 over the air; z = lip + D f; h over the plane (board) = lip (1-f) + land f + 4 H f (1-f) m(f); a wrong answer lowers only the
// second half (m = 1 - 0.2 ss5((f - 0.5) / 0.3)), so the cabin, the rings and the gap are cleared the same way, and he still lands at D
// the river's wrong answer is its own: he drops to the water near the far bank (dip.f, dip.h), skips off it like a stone and lands at D all the same
const fH = (K, f, wrong) => { const r = K.lip * (1 - f) + (K.land || 0) * f + 4 * K.H * f * (1 - f); if (!wrong) return r;
  if (K.dip) return r - K.dip.d * (f < K.dip.f ? ss5((f - K.dip.f0) / (K.dip.f - K.dip.f0)) : Math.pow(1 - (f - K.dip.f) / (1 - K.dip.f), 2));
  return r - 4 * K.H * f * (1 - f) * 0.2 * ss5((f - 0.5) / 0.3); };
const apexF = (K) => { let b = 0, bf = 0; for (let i = 0; i <= 1000; i++) { const h = fH(K, i / 1000); if (h > b) { b = h; bf = i / 1000; } } return bf; };
const minH = (K, z0, z1) => { let m = 1e9; for (let i = 0; i <= 100; i++) { const z = z0 + (z1 - z0) * i / 100, f = (z - K.lipZ) / K.D; if (f >= 0 && f <= 1) m = Math.min(m, fH(K, f, true), fH(K, f)); } return m; };

// ---- layout (the game rides these numbers: halfpipe.js reads them from course.json) ----
let z = 6; const F = {};
for (const S of SEC) { F[S.id] = S;
  if (S.k === 'kick') { S.s = z + 12; S.lipZ = S.s + S.len; S.landZ = S.lipZ + S.D; let e = Math.max(S.lipZ + 0.35 + S.table + S.back, S.landZ);
    if (S.river) { const V = S.river; V.z0 = S.lipZ + 0.35 + S.back + V.gap; V.z1 = V.z0 + V.len; V.y = yP(V.z1) - V.under; const f = (V.z1 - V.touch - S.lipZ) / S.D, h = V.y - yP(V.z1 - V.touch) + 0.1; S.dip = { f0: 0.45, f, h, d: 0 }; S.dip.d = fH(S, f) - h; }
    if (S.onto != null) { const B = HOUSES[S.onto]; B.z0 = S.landZ - HOUSE.in; B.z1 = B.z0 + HOUSE.L; S.land = stripH(B, S.landZ); e = B.z1; }
    if (S.step) { const P = S.step; S.land = P.h; P.z0 = S.lipZ + P.face * S.D; P.z1 = S.landZ + P.top; P.z2 = P.z1 + P.back; e = P.z2; }
    z = e + S.runout; }
  else if (S.k === 'roof') { const A = HOUSES[S.off]; S.lipZ = A.z1; S.s = S.lipZ; S.lip = stripH(A, A.z1); if (S.onto != null) { const B = HOUSES[S.onto]; B.z0 = A.z1 + HOUSE.lane; B.z1 = B.z0 + HOUSE.L; S.D = HOUSE.lane + S.in; S.landZ = S.lipZ + S.D; S.land = stripH(B, S.landZ); z = B.z1; } else { S.landZ = S.lipZ + S.D; z = S.landZ + S.runout; } }
  else if (S.k === 'rail') { S.a = z + 6; S.b = S.a + S.L; z = S.b + 12; }
  else if (S.k === 'cave') { S.a = z + 2; S.b = S.a + S.L; z = S.b + 2; }
  else if (S.k === 'pipe') { S.a = z + 14; S.b = S.a + PIPE.len; z = S.b + 12; }
  else { S.s = z + 32; S.lipZ = S.s + S.len; S.landZ = S.lipZ + S.D; } }
const BIG = F.big, FIN_Z = r3(BIG.lipZ + 109), STOP = r3(FIN_Z + 10), END = r3(FIN_Z + 19);   // (the finish as far past the lip as in v1: he lands at 69 m and rides 40 m on through the gate)

// ---- worlds (z ranges along the run) and how far each slid since v1 ----
const V2 = { 1: 0, 2: 107.2, 3: 242.7, 4: 393.7 };   // (where each world began in version 2)
const V1 = { 1: [-70, 100.95], 2: [100.95, 207.25], 3: [207.25, 358.25], 4: [358.25, 660.7] };
const WORLDS = [
  { id: 1, name: 'Pine Village', z0: -70, z1: r3(F.rv.landZ + 12) },
  { id: 2, name: 'Snowy Canyon', z0: r3(F.rv.landZ + 12), z1: r3(F.p.a - 14) },
  { id: 3, name: 'Frozen Halfpipe', z0: r3(F.p.a - 14), z1: r3(F.p.b + 12) },
  { id: 4, name: 'Sky Islands', z0: r3(F.p.b + 12), z1: r3(STOP + 40) }];
for (const W of WORLDS) { const dz = r3(W.z0 - V1[W.id][0]); W.shiftFromV1 = { dz, dy: r3(-dz * SL), note: W.id === 1 ? 'world 1 stays (the start is fixed); its inside grows after the kicker' : `the whole world ${W.id} block moves by (0, ${r3(-dz * SL)}, ${dz}) from v1, then its own changes` };
  const d2 = W.id === 1 ? 0 : r3(W.z0 - V2[W.id]); W.shiftFromV2 = { dz: d2, dy: r3(-d2 * SL), note: W.id === 1 ? 'stays; new after the box: the river jump (z ' + r3(F.rv.s - 6) + ' on)' : W.id === 2 ? 'the canyon, the table top, its ring and the cave slide as one block; after the cave the step-up is gone, the two houses are new' : 'the whole block slides, its inside is the same as version 2' }; }

const PEDGE = [[-70, 9], [12, 9], [20, 6], [F.rv.landZ + 2, 6], [F.rv.landZ + 12, 9], [F.cave.b + 2, 9], [F.cave.b + 10, 6], [H2_Z1(), 6], [H2_Z1() + 12, 9], [STOP + 40, 9]];
function H2_Z1() { return HOUSES[1].z1; }
const edgeAt = (zz) => { for (let i = 1; i < PEDGE.length; i++) if (zz <= PEDGE[i][0]) { const [a, p] = PEDGE[i - 1], [b, q] = PEDGE[i]; return p + (q - p) * Math.max(0, (zz - a) / (b - a)); } return 9; };
// ---- shapes ----
const kickProf = (K) => { const P = []; for (let i = 0; i <= 12; i++) P.push([K.len * i / 12, K.lip * Math.pow(i / 12, 1.7)]); P.push([K.len + 0.35 + K.table, K.lip]); P.push([K.len + 0.35 + K.table + K.back, 0]); return P.map(([u, h]) => [r3(u), r3(h)]); };
const funHump = (u) => u < 1 || u > 11 ? 0 : u < 3 ? 0.05 * (1 - Math.cos(Math.PI * (u - 1) / 2)) : u <= 9 ? 0.1 : 0.05 * (1 + Math.cos(Math.PI * (u - 9) / 2));
const railH = (R, zz) => { const u = Math.max(0, Math.min(1, (zz - R.a) / (R.b - R.a))); return R.h + (R.arch ? R.arch * Math.sin(Math.PI * u) : 0) + (R.fun ? funHump(u * 12) : 0); };
const pipeY = (ad) => { const P = PIPE; if (ad <= P.FLAT) return 0; if (ad <= P.FLAT + P.R) { const x = ad - P.FLAT; return P.R - Math.sqrt(Math.max(0, P.R * P.R - x * x)); } return P.R + P.WALLV; };
const pipeProf = () => { const P = PIPE, o = [[0, 0], [P.FLAT, 0]]; for (let i = 1; i <= 10; i++) { const x = P.FLAT + P.R * i / 10; o.push([x, pipeY(x)]); } const top = P.R + P.WALLV; o.push([P.FLAT + P.R, top], [P.FLAT + P.R + P.DECK, top]); return o.map(([x, y]) => [r3(x), r3(y)]); };
const PIPE_HW = PIPE.FLAT + PIPE.R + PIPE.DECK, PIPE_TOP = PIPE.R + PIPE.WALLV;

// ---- the things he flies over and through ----
const JUMPS = [F.k1, F.rv, F.k2, F.k4, F.h2, F.h3, F.k3, BIG], RAMPS = [F.k1, F.rv, F.k2, F.k4, F.k3, BIG];
for (const K of JUMPS) { K.apexF = apexF(K); K.apexH = fH(K, K.apexF);
  K.ringsAt = (K.rings || []).map((R, i) => { const f = R.f, h = fH(K, f), dh = (fH(K, f + 1e-3) - fH(K, f - 1e-3)) / (2e-3 * K.D), dy = dh - SL, l = Math.hypot(dy, 1);
    return { id: `ring_${K.id}${K.rings.length > 1 ? '_' + (i + 1) : ''}`, z: r3(K.lipZ + K.D * f), x: 0, h: r3(h + 0.3), y: r3(yP(K.lipZ + K.D * f) + h + 0.3), axis: [0, r3(dy / l), r3(1 / l)], rIn: R.rIn, rOut: R.rOut,
      ...(R.stand ? { tableH: K.lip, centreOverTable: r3(h + 0.3 - K.lip) } : {}), stand: !!R.stand }; }); }
const K1 = F.k1, cabZ = K1.lipZ + K1.D * K1.apexF, CAB = { z0: r3(cabZ - 1.7), z1: r3(cabZ + 1.7), x0: -2.3, x1: 2.3, top: 0 }; CAB.top = r2(minH(K1, CAB.z0, CAB.z1) - CLEAR);
const RIV = F.rv.river, H1 = HOUSES[0], H2 = HOUSES[1];
const lineOf = (B) => Array.from({ length: 31 }, (_, i) => { const zz = B.z0 + (B.z1 - B.z0) * i / 30, h = stripH(B, zz); return [r3(zz), r3(h), r3(yP(zz) + h)]; });
const flightOf = (K) => ({ D: K.D, landZ: r3(K.landZ), landH: K.land || 0, speed: r2(K.D / K.T), apex: { z: r3(K.lipZ + K.D * K.apexF), h: r2(K.apexH) },
  path: Array.from({ length: 21 }, (_, i) => { const f = i / 20; return [r3(K.lipZ + K.D * f), r3(fH(K, f)), r3(fH(K, f, true))]; }),
  note: 'f = 0..1 through the air: z = lipZ + D f; h over the snow plane (his board) = lip (1-f) + landH f + 4 airHeight f (1-f), times (1 - 0.2 smootherstep((f - 0.5) / 0.3)) after a wrong answer (only the second half is lower). path: [z, h right, h wrong]. He spins and flips about his board, so his head can be 1.3 m under that line: keep 1.7 m clear under it' });

// ---- the gaps (no ground: clouds far below) ----
const K3 = F.k3, R3 = F.r3, VOIDS = [
  { id: 'river', kind: 'river', why: 'the river: the snow is open from z0 to z1 across its whole width; Blender C builds banks, water and waterfall there (no island end wall)', z0: r3(RIV.z0), z1: r3(RIV.z1), hw: 60, waterY: r3(RIV.y) },
  { kind: 'sky', id: 'void_rainbow', why: 'the rainbow rail is a bridge between two islands: nothing under it', z0: r3(R3.a + 2.5), z1: r3(R3.b - 2.5), hw: 40 },
  { kind: 'sky', id: 'void_gap', why: 'the gap jump: clouds in the gap (v2: about three times as wide)', z0: r3(K3.lipZ + 0.35 + K3.back + 0.4), z1: r3(K3.landZ - 3), hw: 40 },
  { kind: 'sky', id: 'void_big', why: 'the big air flies from the canyon island onto the last island, through two giant rings', z0: r3(BIG.lipZ + 0.35 + BIG.back + 1), z1: r3(BIG.landZ - 5), hw: 60 }];

// ---- the space the rider and the camera need (nothing solid inside unless named): boxes in the slope frame ----
// each: z0..z1 along the run, x0..x1 across, h0..h1 above the snow plane y = -z*tan17 (so the box leans with the hill)
const KO = [];
const ko = (id, z0, z1, x0, x1, h0, h1, why, allow) => KO.push(Object.assign({ id, z0: r3(z0), z1: r3(z1), x0: r3(x0), x1: r3(x1), h0: r3(h0), h1: r3(h1), why }, allow ? { allow } : {}));
const RUNWHY = 'the ride line (he carves up to 1.45 m either side) and the follow camera (6-8.5 m behind him, 2.6-3.4 m over him)';
ko('ko_run', -6, F.k4.lipZ + 2.55, -5, 5, 0, 6.5, RUNWHY); ko('ko_run_2', H2.z1 + 0.5, STOP + 6, -5, 5, 0, 6.5, RUNWHY);
ko('ko_menu', -4, 6, -5, 5, 0, 3.5, 'the menu camera circles him at 3.6 m, 1.5 m up, at z = 1');
ko('ko_classline', -62, 12, -3.5, 8.5, 0, 5, 'class mode: up to 20 riders wait in one file behind the start (to z -56); the teacher board camera stands at x 6, 3.4 m up, z 10, looking back up the line');
const ALLOW = { rv: 'the kicker; the river lies under the plane', k1: 'the kicker and the log cabin (its roof under the cabin box top)', k2: 'the table top and its snow ring', k4: 'the kicker', k3: 'the kicker; the gap itself is a void' };
for (const K of [F.k1, F.rv, F.k2, F.k4, F.k3]) ko('ko_air_' + K.id, K.s - 4, K === F.k4 ? H1.z0 - 0.2 : K.landZ + 8, -5, 5, 0, K.apexH + 5, K.name + ': the run-in, the air and the jump camera (v3: it always stays straight behind him, so 5 m either side is enough)', ALLOW[K.id]);
for (const B of HOUSES) for (let i = 0; i < 3; i++) { const za = B.z0 + 5 * i, zb = za + 5; ko('ko_' + B.id + '_' + (i + 1), za, zb, -2.6, 2.6, stripH(B, zb) + 0.05, stripH(B, zb) + 8, 'over the roof strip of ' + B.id + ': he rides it, the camera follows 2-3 m over it; chimney, icicles, snow lumps stay outside |x| 2.6'); }
ko('ko_lane', H1.z1, H2.z0, -5, 5, stripH(H2, H2.z0) + 0.5, stripH(H1, H1.z1) + 8, 'the hop over the lane between the houses');
ko('ko_drop', H2.z1, F.h3.landZ + 8, -5, 5, 0, F.h3.apexH + 5, 'ROOF DROP: off the end of roof 2 down to the snow');
ko('ko_pipe', F.p.a - 30, F.p.b + 6, -(PIPE_HW + 0.5), PIPE_HW + 0.5, -0.1, PIPE_TOP + 11, 'the halfpipe: v2 airs up to 7 m over the lips, the camera over them; only the pipe itself inside');
ko('ko_big', BIG.s - 42, BIG.landZ + 12, -8, 8, 0, BIG.apexH + 8, 'BIG AIR: the run-in (camera higher and 8.5 m back), the flight 18 m up, the camera straight behind him, the landing', 'the ramp and the two rings');
ko('ko_cave', F.cave.a - 4, F.cave.b + 4, -6, 6, 0, 6.5, 'inside the cave: the camera rides at most 5.1 m over the snow; the roof at least 6.5 m up, walls at least 6 m out');
ko('ko_finish', FIN_Z - 6, STOP + 16, -9, 9, 0, 7, 'the finish and the podium scene (built in code where he stops, about 8 m wide)');

// ---- the doc ----
const kick = (K) => Object.assign({ id: K.id, kind: K.k === 'big' ? 'bigair' : 'kicker', name: K.name, world: K.world, accent: K.accent, x: 0, s: r3(K.s), lipZ: r3(K.lipZ), len: K.len, lip: K.lip, width: K.w, table: K.table, back: K.back, airTime: K.T, airHeight: K.H,
  lipBar: { z0: r3(K.lipZ), z1: r3(K.lipZ + 0.36), h: r3(K.lip + 0.06), note: 'the lip edge: a slim bar in the accent colour; white chevrons on the run-in' },
  profile: kickProf(K), profileNote: '[u, h]: u metres down the run from s, h metres over the snow plane; the ride surface; sides straight down to 0.3 m under the snow',
  flight: flightOf(K), landing: { min: r3(K.D - 1.5), max: r3(K.D + 1.5), note: 'metres past the lip: v2 always lands at flight.D (fixed flight), give the landing 3 m round it' } },
  K.rings ? { rings: K.ringsAt.map((R) => Object.assign(R, { note: `centre (x, y, z) on his flight, its opening facing along axis (his direction there); clear inner radius rIn, nothing past rOut from the centre; chunky faceted snow, an accent stripe; lights up when he flies through after a right answer (code)${R.stand ? '; this ring stands on the table top: its lower rim goes into the table (cut at the table surface)' : '; floats in the sky, nothing holds it'}` })) } : {},
  K.id === 'k1' ? { cabin: Object.assign(CAB, { note: 'a small snowy log cabin standing on the piste under his flight: everything of it (roof, snow on it, chimney) inside x0..x1, z0..z1 and under top (metres over the plane); he flies over its roof' }) } : {},
  K.dip ? { dip: { f0: K.dip.f0, f: r3(K.dip.f), z: r3(K.lipZ + K.D * K.dip.f), h: r3(K.dip.h), d: r3(K.dip.d), note: 'a wrong answer: he drops to the water at z (h under the plane), skips off it with a big splash and still lands at flight.D: nothing stands in the river at |x| < 4 from z - 4 to the far bank' } } : {},
  K.onto != null ? { onto: HOUSES[K.onto].id } : {});
const roof = (K) => ({ id: K.id, kind: 'roof', name: K.name, world: K.world, x: 0, question: K.id === 'h3', off: HOUSES[K.off].id, onto: K.onto != null ? HOUSES[K.onto].id : null, s: r3(K.lipZ), lipZ: r3(K.lipZ), lip: r3(K.lip), airTime: K.T, airHeight: K.H, flight: flightOf(K), note: 'no ramp to build: he takes off from the end of the roof strip' });
const rail = (R) => ({ id: R.id, kind: R.look, name: R.name, world: R.world, accent: R.accent, x: 0, a: r3(R.a), b: r3(R.b), h: R.h, arch: R.arch || 0, funHump: !!R.fun, boxWidth: R.boxW || null, riderTop: R.top,
  topLine: Array.from({ length: 29 }, (_, i) => { const zz = R.a + (R.b - R.a) * i / 28; return [r3(zz), r3(railH(R, zz))]; }), topNote: '[z, h]: the top of the bar or box over the snow plane (he stands riderTop higher); he hops on 1.4 m before a and off over the last metre to b + 2' });
const doc = {
  name: 'Sky Peaks', version: 3, made: '2026-12-22 by C1 (blender/hp2/course.cjs)',
  changes: 'v3: the river jump at the end of world 1 (section rv, river), the two Austrian houses in place of the step-up (section k4 now jumps onto roof 1; h2, h3 leave the roofs; houses, sideHouses), a narrower forest piste (piste.edge), the table-top ring rOut 4.6, narrower jump keep-outs (the camera stays behind him), 17 questions. worlds[].shiftFromV2: how far each world slid. v2: crazy jumps (bigger lips, longer and higher airs on a fixed flight, a cabin to fly over, a snow ring on the table top, a real step-up, a gap three times as wide, two giant rings on the Big Air, pipe airs 40 % higher). worlds[].shiftFromV1: how far each world slid downhill as a block. Everything inside a world keeps its distance except right after the bigger jumps',
  frame: { up: '+Y', units: 'metres', downhill: '+Z', riderLeft: '+X', blender: 'Blender glTF import maps game (x, y, z) to Blender (x, -z, y): downhill is Blender -Y, up is +Z. Use the default glTF importer and exporter (+Y up), never move the grey reference, and export each world GLB in place (its world position, no root transform)',
    snowPlane: 'y = -z * 0.305731 (17 degrees); the piste is this plane, flat across, no rolls, no banking', slope: r3(SL) },
  piste: { halfWidth: 9, edge: PEDGE.map(([a, b]) => [r3(a), b]), note: 'edge: [z, half width] of the groomed piste, straight lines between the points: 9 m at the start, 6 m through the forest, 9 m through the canyon and the cave, 6 m in the village, 9 m from the last landing on (the pipe world: the pipe and its decks); match the plane to 2 cm where he rides. The ride mesh may stop at edge + 0.3', islandTopMinHalfWidth: 16, islandNote: 'snowy island top at least 16 m out from the line (pipe world: decks to |x| 10.4, island top from there to at least |x| 14.4), then the rocky edge and underside; outside the keep-out boxes everything is free' },
  start: { z: 1, gateZ: 4, note: 'he waits at z = 1 (menu); start gate at z = 4: posts outside |x| 7.5 (the class board camera stands at x 6 just below it), top at least 4.8 m; the start hut beside, outside |x| 9; the piste and island run uphill to z -70 (the class line waits there)' },
  finish: { gateZ: FIN_Z, stopZ: STOP, note: 'finish gate at gateZ (inner width at least 12 m, top at least 6 m); he slows to a stop about stopZ; the podium scene (code) is built where he stops' },
  worlds: WORLDS,
  river: { z0: r3(RIV.z0), z1: r3(RIV.z1), y: r3(RIV.y), waterZ0: r3(RIV.z0 + 1), waterZ1: r3(RIV.z1 - 1), note: 'one flat water level y; the snow is open from z0 to z1 across the whole island; banks from the plane at z0 and z1 down to the water; the bridge at x -9.2..-7.4 is fine (piste edge 6 there)' },
  houses: HOUSES.map((B, i) => ({ id: B.id, z0: r3(B.z0), z1: r3(B.z1), length: HOUSE.L, wallHalfWidth: HOUSE.hw, eaveHalfWidth: HOUSE.eave, strip: { width: HOUSE.strip, slopeDegrees: HOUSE.slope, line: lineOf(B), lineNote: '[z, h over the snow plane, world y] of the pressed ridge snow he rides, flat across its width, exact to 2 cm' + (B.lip ? '; the last 3 m rise into a small snow lip of 0.6 m, his take-off' : '') },
    groundY: { front: r3(yP(B.z0)), back: r3(yP(B.z1)) }, land: r3(i ? F.h2.landZ : F.k4.landZ), note: 'z0..z1 is the snow strip on the roof, end to end (the roof with its overhang; the walls stand about 1.2 m further in). The gable with the balcony faces him (uphill, -Z). The house stands upright, sunk at least 0.4 m into the slope. Roof and eaves inside |x| eaveHalfWidth; a gentle Tirol pitch (about 22-25 degrees) keeps the front wall under the eaves about 2.5 m high, so the balcony side can be seen. Chimney outside |x| 2.8, its top at most 1.2 m over the strip beside it. Nothing over the strip' })),
  sideHouses: [{ id: 'side_1', x: 13.5, z: r3(H1.z0 + 3), faceX: -1 }, { id: 'side_2', x: -13.5, z: r3(H2.z0 + 4), faceX: 1 }].map((B) => Object.assign(B, { y: r3(yP(B.z)), box: { x0: B.x - 4.5, x1: B.x + 4.5, z0: r3(B.z - 5), z1: r3(B.z + 5) }, note: 'centre on the snow plane; the balcony side towards the piste (faceX); all of it inside box' })),
  sections: SEC.map((S) => S.k === 'kick' || S.k === 'big' ? kick(S) : S.k === 'roof' ? roof(S) : S.k === 'rail' ? rail(S) : S.k === 'cave' ? { id: 'cave', kind: 'cave', name: S.name, world: 2, a: r3(S.a), b: r3(S.b), inner: { halfWidth: 6.5, height: 6.8 }, note: 'a short ride through the campfire cave: mouth at a, out at b; the piste runs straight through; the campfire in a side bay at x -7.5 .. -10 (outside the keep-out), warm light' }
    : { id: 'p', kind: 'pipe', name: S.name, world: 3, a: r3(S.a), b: r3(S.b), x: 0, flat: PIPE.FLAT, radius: PIPE.R, vert: PIPE.WALLV, deck: PIPE.DECK, top: r3(PIPE_TOP), halfWidth: PIPE_HW, profile: pipeProf(),
      airs: { height: [PIPE_AIR.H0, r2(PIPE_AIR.H0 + PIPE_AIR.Hs * PIPE_AIR.lvMax)], time: [PIPE_AIR.T0, r2(PIPE_AIR.T0 + PIPE_AIR.Ts * PIPE_AIR.lvMax)], note: 'v2: each air rises this high over the lip (metres; more with the streak), up to 7 m: deck pines stay under 5 m so he rises well above them' },
      profileNote: '[x, y] for x >= 0 (mirror for x < 0), y over the snow plane, the same along a..b; he enters the flat bottom at a from the piste (the bottom is the plane itself); the lips at |x| = 7.4, 5.1 m up; decks 3 m wide (to |x| = 10.4); both ends open to the piste at the bottom, the walls ending in ramps down to the snow' }),
  voids: VOIDS, keepOut: KO,
  questions: 17, timing: 'kicker, 2 rails, river, table top, roof jump, roof drop, 5 pipe airs, 2 rails, gap, big air (2) = 17 (the hop over the lane has none); every question 4.7 s as live',
  end: END };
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
  const ea = edgeAt(zz), eb = edgeAt(zb); if (!pa) quad(pi, P(-ea, 0, zz), P(-eb, 0, zb), P(eb, 0, zb), P(ea, 0, zz));
  for (const sd of [-1, 1]) { const x0 = pa ? sd * PIPE_HW : sd * ea, x0b = pa ? x0 : sd * eb, x1 = pa ? sd * (PIPE_HW + 4) : sd * 16, h = pa ? PIPE_TOP : 0; const A = P(x0, h, zz), B = P(x0b, h, zb), C = P(x1, h, zb), D = P(x1, h, zz); sd > 0 ? quad(is, A, D, C, B) : quad(is, A, B, C, D); } }
  // fix the winding of the piste quads (+Y faces): (-9,zz) (-9,zb) (9,zb) -> normal up? cross((0,dy,5),(18,dy2,5)) -> computed below by flipping if needed
  mesh('Piste_W' + W.id, 'piste', pi); mesh('IslandTopMin_W' + W.id, 'snow', is); }
// kickers
for (const K of RAMPS) { const pr = kickProf(K), hw = K.w / 2, t = [], sd2 = [];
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

// v2: the step-up block, the cabin (a box at its limits), the rings (square-tube rings at rIn..rOut), the flight lines
for (const B of HOUSES) { const t = [], L = lineOf(B), w = HOUSE.strip / 2, W = HOUSE.hw, V = HOUSE.eave, wd = 1.75, v = (x, y, zz) => [x, y, zz];   // (a grey house: walls, a wide gable roof under the strip)
  for (let i = 0; i < 30; i++) { const [za, , ya] = L[i], [zb, , yb] = L[i + 1]; quad(t, v(-w, ya, za), v(-w, yb, zb), v(w, yb, zb), v(w, ya, za));
    for (const s of [-1, 1]) { const a = v(s * w, ya, za), b = v(s * w, yb, zb), c = v(s * V, yb - wd, zb), d = v(s * V, ya - wd, za); s > 0 ? quad(t, a, b, c, d) : quad(t, a, d, c, b); const e = v(s * V, yb - wd - 0.4, zb), g = v(s * V, ya - wd - 0.4, za); s > 0 ? quad(t, d, c, e, g) : quad(t, d, g, e, c); } }
  for (const [i, s] of [[0, -1], [30, 1]]) { const [zz, , y] = L[i], q = [v(-w, y, zz), v(w, y, zz), v(V, y - wd, zz), v(V, y - wd - 0.4, zz), v(-V, y - wd - 0.4, zz), v(-V, y - wd, zz)]; for (let k = 1; k < 5; k++) s < 0 ? t.push(q[0], q[k], q[k + 1]) : t.push(q[0], q[k + 1], q[k]); }
  mesh('Roof_' + B.id, 'snow', t);
  const u = [], za = B.z0 + 1.2, zb = B.z1 - 1.2, top = (zz) => yP(zz) + stripH(Object.assign({}, B, { lip: 0 }), zz) - wd - 0.2, bot = (zz) => yP(zz) - 0.5;
  for (const s of [-1, 1]) { const a = v(s * W, bot(za), za), b = v(s * W, top(za), za), c = v(s * W, top(zb), zb), d = v(s * W, bot(zb), zb); s > 0 ? quad(u, a, b, c, d) : quad(u, a, d, c, b); }
  for (const [zz, s] of [[za, -1], [zb, 1]]) { const y = top(zz), p = [v(-W, bot(zz), zz), v(-W, y, zz), v(-1.6, y + 1.45, zz), v(1.6, y + 1.45, zz), v(W, y, zz), v(W, bot(zz), zz)]; for (let k = 1; k < 5; k++) s < 0 ? u.push(p[0], p[k], p[k + 1]) : u.push(p[0], p[k + 1], p[k]); }
  mesh('Walls_' + B.id, 'feature', u); }
for (const B of doc.sideHouses) { const t = []; box(t, B.x, 2.2, B.z, 8, 4.4, 9); mesh('SideHouse_' + B.id, 'marker', t); }
{ const t = []; quad(t, [-16, RIV.y, RIV.z0], [-16, RIV.y, RIV.z1], [16, RIV.y, RIV.z1], [16, RIV.y, RIV.z0]); mesh('RiverWater', 'pipe', t); }
{ const t = []; box(t, (CAB.x0 + CAB.x1) / 2, CAB.top / 2, (CAB.z0 + CAB.z1) / 2, CAB.x1 - CAB.x0, CAB.top, CAB.z1 - CAB.z0); mesh('CabinLimit_k1', 'marker', t); }
for (const K of [F.k2, BIG]) for (const R of K.ringsAt) { const t = [], a = R.axis, u = [1, 0, 0], v = [0, a[2], -a[1]], N = 24, w = 0.35;
  const pt = (ang, r, s) => [R.x + u[0] * Math.cos(ang) * r + v[0] * Math.sin(ang) * r + a[0] * s, R.y + u[1] * Math.cos(ang) * r + v[1] * Math.sin(ang) * r + a[1] * s, R.z + u[2] * Math.cos(ang) * r + v[2] * Math.sin(ang) * r + a[2] * s];
  for (let i = 0; i < N; i++) { const p = 2 * Math.PI * i / N, q = 2 * Math.PI * (i + 1) / N;
    quad(t, pt(p, R.rIn, -w), pt(q, R.rIn, -w), pt(q, R.rIn, w), pt(p, R.rIn, w)); quad(t, pt(p, R.rOut, -w), pt(p, R.rOut, w), pt(q, R.rOut, w), pt(q, R.rOut, -w));
    quad(t, pt(p, R.rIn, w), pt(q, R.rIn, w), pt(q, R.rOut, w), pt(p, R.rOut, w)); quad(t, pt(p, R.rIn, -w), pt(p, R.rOut, -w), pt(q, R.rOut, -w), pt(q, R.rIn, -w)); }
  mesh('Ring_' + R.id.replace('ring_', ''), 'accent', t); }
for (const K of JUMPS) { const t = []; for (let i = 0; i < 40; i++) { const f0 = i / 40, f1 = (i + 1) / 40, z0 = K.lipZ + K.D * f0, z1 = K.lipZ + K.D * f1, h0 = fH(K, f0), h1 = fH(K, f1);
  quad(t, P(-0.06, h0, z0), P(-0.06, h1, z1), P(0.06, h1, z1), P(0.06, h0, z0)); } mesh('Flight_' + K.id, 'line', t); }
// the ride line, voids, keep-out
{ const t = []; for (let zz = -4; zz < STOP; zz += 2) { if (VOIDS.some((v) => zz + 1 > v.z0 && zz + 1 < v.z1) || (zz + 1 > H1.z0 && zz + 1 < H2.z1)) continue; quad(t, P(-0.12, 0.03, zz), P(-0.12, 0.03, zz + 2), P(0.12, 0.03, zz + 2), P(0.12, 0.03, zz)); } mesh('RideLine', 'line', t); }
for (const v of VOIDS) { if (v.kind === 'river') continue; const t = []; quad(t, P(-v.hw / 4, -0.5, v.z0), P(-v.hw / 4, -0.5, v.z1), P(v.hw / 4, -0.5, v.z1), P(v.hw / 4, -0.5, v.z0)); mesh(v.id.replace('void', 'Void'), 'void', t); }
for (const k of KO) { const t = []; const xs = [k.x0, k.x1], hs = [k.h0, k.h1], zs = [k.z0, k.z1], v = (i, j, q) => P(xs[i], hs[j], zs[q]);
  quad(t, v(0, 1, 0), v(0, 1, 1), v(1, 1, 1), v(1, 1, 0)); quad(t, v(0, 0, 0), v(0, 0, 1), v(0, 1, 1), v(0, 1, 0)); quad(t, v(1, 0, 0), v(1, 1, 0), v(1, 1, 1), v(1, 0, 1)); quad(t, v(0, 0, 0), v(0, 1, 0), v(1, 1, 0), v(1, 0, 0)); quad(t, v(0, 0, 1), v(1, 0, 1), v(1, 1, 1), v(0, 1, 1));
  mesh('KeepOut_' + k.id.replace('ko_', ''), 'keepout', t); }

// make every triangle face its outward side up / out: flip any face whose normal points down (open sheets: piste, tops, lip boxes are closed)
function norm(a, b, c) { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1; return n.map((q) => q / l); }
for (const N of nodes) if (/^(Piste|IslandTopMin|Void|River|RideLine)/.test(N.name)) for (let i = 0; i < N.tris.length; i += 3) { const n = norm(N.tris[i], N.tris[i + 1], N.tris[i + 2]); if (n[1] < 0) [N.tris[i + 1], N.tris[i + 2]] = [N.tris[i + 2], N.tris[i + 1]]; }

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
console.log(JSON.stringify({ shifts: WORLDS.map((w) => [w.id, w.z0, w.z1, w.shiftFromV1.dz]), shifts2: WORLDS.map((w) => [w.id, w.shiftFromV2.dz, w.shiftFromV2.dy]), cabin: CAB, river: RIV, dip: F.rv.dip, houses: HOUSES.map((B) => [B.id, r3(B.z0), r3(B.z1), r3(stripH(B, B.z0)), r3(stripH(B, B.z1))]), rings: [...F.k2.ringsAt, ...BIG.ringsAt].map((R) => [R.id, R.z, R.h, R.y, R.axis]), apex: JUMPS.map((K) => [K.id, r2(K.apexH), r3(K.landZ), r2(K.D / K.T)]) }));
console.log(JSON.stringify({ nodes: nodes.length, tris, stop: STOP, finish: FIN_Z, end: END, worlds: WORLDS.map((w) => [w.z0, w.z1]), secs: SEC.map((S) => [S.id, r3(S.s ?? S.a), r3(S.lipZ ?? S.b)]), voids: VOIDS.map((v) => [v.id, v.z0, v.z1]) }));
