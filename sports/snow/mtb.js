import { isMuted } from '/penalty/sound.js';
// MOUNTAIN BIKE (2026-12-01 night, B1 of 7; the plan: Obsidian Vault/Foxino/Game Making/Mountain Bike Plan.md, Michal's OK 22:28:
// "you have all night work on the MTB game for foxino sports try to imply learning and beauty of nature make it that the answering to
// questions ties up with the game something like snowboard or the paddling").
// "Foxino's Trail Race": ONE sunny summer mountain, top to bottom in about 90 s, in four nature zones: alpine meadow → pine forest → creek and
// waterfall (a wooden bridge) → golden birch valley → the bike-park finish. Marked for the later steps: 6 forks (the trail splits into 3 lanes
// that rejoin: a smooth flow line, a rock garden, a muddy root section; each lane has its own sign for a word), 5 tabletop dirt jumps, and the
// north-shore boardwalk that ends in the big final drop.
// B1 (this file now): the trail, a code bike with Foxino on it, and riding: he rides by himself (no steering between questions), his speed comes
// from the slope, the berms bank the bike, the rollers bob the suspension, he pedals on the flats; a close chase camera plus a few camera-director
// cuts on the scenery; the golden late-afternoon summer look. Reached only with ?bike=1.
// B2 (2026-12-02 night): 12 questions steer the ride. FORKS (6): he rolls to the split and waits; the 3 signs carry the 3 words (the right one on a
// random lane; the lanes look alike until he commits); right = the flow line with a speed burst, wrong = the rock garden or the mud (slower, a
// wobble, never hurt) and the right sign glows. JUMPS (5): the question on the run-in in slow motion that waits; right = a trick that grows with the
// streak (tabletop → no-hander → superman → 360 → backflip → superman 360) with a slow-mo moment at the top; wrong = a small hop and a soft landing.
// The BIG DROP (1): the question in the air, frozen until answered; right = a big stomp and a cheer, wrong = a soft roll-out. Points like the
// Snowboard: 100 + 50 × the streak + a small bonus for a quick answer; only the total shows. While a question is up the clock stops.
// The trail is described in SPINE coordinates: s = metres along a gentle centre line (the spine), d = metres to its right. The trail itself
// wiggles round the spine (dT(s)), so the ground can be one smooth strip along the spine without folding.

const S0 = -60, STEP = 0.5;
const SC = 565;                                     // the creek crosses the trail here (the wooden bridge)
const JUMPS = [175, 330, 452, 612, 748];            // the 5 tabletops (the lip starts here)
const FORKS = [118, 262, 398, 500, 698, 800];       // the 6 forks (40 m each: split over 10 m, 20 m apart, rejoin over 10 m)
const FORK_KINDS = [['mud', 'flow', 'rocks'], ['flow', 'rocks', 'mud'], ['rocks', 'mud', 'flow'], ['flow', 'mud', 'rocks'], ['mud', 'rocks', 'flow'], ['rocks', 'flow', 'mud']];
const LANE_W = 5.2;                                 // the lanes' spacing in a fork
const BW0 = 852, DROP = 897;                        // the north-shore boardwalk, and where it ends in the big drop
const FIN = 955, STOP = 990;                        // the finish arch, and where he stops
const ROLLERS = [[45, 95], [655, 686], [915, 946]]; // roller sections (the suspension bobs)
const ZONES = [
  { id: 'meadow', name: 'ALPINE MEADOW', short: 'MEADOW', s: -1e9, grass: [0x8cc25a, 0xa9cf63], floor: 0x7fb24f },
  { id: 'forest', name: 'PINE FOREST', short: 'PINE FOREST', s: 220, grass: [0x5f8f3e, 0x77a048], floor: 0x6b6a3c },
  { id: 'creek', name: 'CREEK AND WATERFALL', short: 'WATERFALL', s: 480, grass: [0x5c9a49, 0x79b257], floor: 0x5e8f45 },
  { id: 'birch', name: 'GOLDEN BIRCH VALLEY', short: 'BIRCH VALLEY', s: 640, grass: [0xc2ad4a, 0xd8c060], floor: 0xb59a40 },
  { id: 'park', name: 'BIKE PARK', short: 'BIKE PARK', s: 850, grass: [0x7fbf52, 0x95cc60], floor: 0x7fb24f },
];
// the slope (grade = metres down per metre along) by place; the trail's height is its integral
const GRADE = [[-60, 0], [-6, 0], [12, 0.10], [215, 0.10], [235, 0.15], [470, 0.15], [500, 0.09], [538, 0.045], [590, 0.045], [612, 0.11], [640, 0.12], [838, 0.12], [852, 0.03], [905, 0.03], [915, 0.012], [1200, 0.004]];
// the mountainside: how the ground rises across the trail (SIDE: m per m to the right) and how much it curves up (RIDGE: a valley; < 0: a ridge)
const SIDE_K = [[-60, 0.07], [200, 0.08], [300, -0.12], [470, -0.2], [640, -0.14], [760, 0.07], [900, 0.03], [1200, 0.02]];
const RIDGE_K = [[-60, -0.002], [180, -0.001], [260, 0.005], [470, 0.006], [600, 0.004], [700, 0.0015], [840, 0.0008], [1200, 0.0005]];

const S = { phase: 'menu', time: 0, s: -14, v: 0, y: 0, vy: 0, air: false, lane: 1, crank: 0, wheel: 0, steer: 0, lean: 0, pitch: 0, sus: 0, susV: 0, yaw: 0,
  zone: 0, cut: null, cutsDone: new Set(), shotT: 0, chunks: [], bike: null, a: null, land: 0, hintS: 0, laneKind: 'flow', uT: { value: 0 } };
export const _S = S;

// ---------- small maths ----------
const cl = (v, a, b) => Math.max(a, Math.min(b, v));
const sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const pw = (K, s) => { if (s <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (s <= K[i][0]) { const [a, va] = K[i - 1], [b, vb] = K[i], t = (s - a) / (b - a), u = t * t * (3 - 2 * t); return va + (vb - va) * u; } return K[K.length - 1][1]; };
const hh = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
function vn(x, y) { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf), a = hh(xi, yi), b = hh(xi + 1, yi), c = hh(xi, yi + 1), d = hh(xi + 1, yi + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; }
const fbm = (x, y) => vn(x, y) * 0.55 + vn(x * 2.1 + 5.3, y * 2.1 + 9.1) * 0.3 + vn(x * 4.3 + 11.7, y * 4.3 + 3.2) * 0.15;
let rs = 12345; const rnd = () => { rs = (rs * 16807) % 2147483647; return (rs - 1) / 2147483646; };
const win = (s, a, b, ramp) => sstep(a - ramp, a, s) * (1 - sstep(b, b + ramp, s));   // (1 inside [a, b], easing out over ramp metres)

// ---------- the trail: features along s ----------
function forkW(s) { for (const f of FORKS) { const x = s - f; if (x > -0.01 && x < 40.01) return x < 10 ? sstep(0, 10, x) : x < 30 ? 1 : 1 - sstep(30, 40, x); } return 0; }
function forkAt(s) { for (let i = 0; i < FORKS.length; i++) { const x = s - FORKS[i]; if (x > -0.01 && x < 40.01) return i; } return -1; }
function tabletop(x) { if (x <= 0 || x >= 28) return 0; if (x < 5) return 1.5 * Math.pow(x / 5, 1.7); if (x < 10) return 1.5; return 0.75 * (1 + Math.cos(Math.PI * (x - 10) / 18)); }
function feat(s) {
  let y = 0; for (const j of JUMPS) y += tabletop(s - j);
  for (const [a, b] of ROLLERS) if (s > a - 3 && s < b + 3) y += 0.32 * Math.pow(Math.sin(Math.PI * (s - a) / 5), 2) * win(s, a, b, 3);
  y -= 3.4 * sstep(DROP - 0.3, DROP + 2.2, s);   // (the big drop: the ground falls away at the end of the boardwalk)
  return y;
}
const wigMask = (s) => { let m = 1; for (const j of JUMPS) m *= 1 - 0.88 * win(s, j - 8, j + 26, 12); m *= 1 - 0.92 * win(s, SC - 14, SC + 14, 12); m *= 1 - 0.9 * win(s, BW0 - 6, DROP + 14, 14); m *= 1 - 0.95 * win(s, -100, 8, 14); m *= 1 - 0.85 * win(s, 925, 1300, 14); return m; };
const wig = (s) => wigMask(s) * (5.0 * Math.sin(2 * Math.PI * s / 96 + 0.3) + 2.2 * Math.sin(2 * Math.PI * s / 43 + 1.1));

// ---------- sampled arrays along the spine ----------
let N = 0, S1 = 0;
const A_ = {};   // CX, CZ, NX, NZ (right), YS (height of the spine line), SIDE, RIDGE, DT (trail's centre), BANK (tan of the berm's angle)
const ix = (s) => cl((s - S0) / STEP, 0, N - 1.001);
function at(arr, s) { const f = ix(s), i = Math.floor(f), t = f - i; return arr[i] + (arr[i + 1] - arr[i]) * t; }
function buildSpine(THREE) {
  const pts = [[0, -80], [5, 60], [-6, 200], [5, 340], [-5, 480], [6, 620], [-4, 760], [4, 900], [0, 1040], [-2, 1140], [0, 1220]].map(([x, z]) => new THREE.Vector3(x, 0, z));
  const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal'); const Lc = curve.getLength();
  S1 = S0 + Lc - 2; N = Math.floor((S1 - S0) / STEP) + 1;
  for (const k of ['CX', 'CZ', 'NX', 'NZ', 'YS', 'SIDE', 'RIDGE', 'DT', 'BANK', 'G']) A_[k] = new Float32Array(N);
  const p = new THREE.Vector3(), t = new THREE.Vector3(); let y = 230;
  for (let i = 0; i < N; i++) {
    const s = S0 + i * STEP, u = (s - S0) / Lc; curve.getPointAt(Math.min(1, u), p); curve.getTangentAt(Math.min(1, u), t);
    A_.CX[i] = p.x; A_.CZ[i] = p.z; const l = Math.hypot(t.x, t.z) || 1; A_.NX[i] = -t.z / l; A_.NZ[i] = t.x / l;
    const g = pw(GRADE, s); A_.G[i] = g; if (i) y -= g * STEP; A_.YS[i] = y; A_.SIDE[i] = pw(SIDE_K, s); A_.RIDGE[i] = pw(RIDGE_K, s); A_.DT[i] = wig(s);
  }
  // the berms: from the trail line's own curvature (the outside of each turn is raised), at a design speed of 11 m/s; flat in forks, on jumps, the bridge
  const hd = new Float32Array(N); for (let i = 0; i < N; i++) { const a = Math.max(0, i - 1), b = Math.min(N - 1, i + 1); const xa = A_.CX[a] + A_.NX[a] * A_.DT[a], za = A_.CZ[a] + A_.NZ[a] * A_.DT[a], xb = A_.CX[b] + A_.NX[b] * A_.DT[b], zb = A_.CZ[b] + A_.NZ[b] * A_.DT[b]; hd[i] = Math.atan2(xb - xa, zb - za); }
  const raw = new Float32Array(N); for (let i = 1; i < N - 1; i++) { let dh = hd[i + 1] - hd[i - 1]; if (dh > Math.PI) dh -= 2 * Math.PI; if (dh < -Math.PI) dh += 2 * Math.PI; const s = S0 + i * STEP; raw[i] = cl(121 * (dh / (2 * STEP)) / 9.8, -0.5, 0.5) * (1 - forkW(s)) * wigMask(s); }
  const K = 8; for (let i = 0; i < N; i++) { let sum = 0, n = 0; for (let k = -K; k <= K; k++) { const j = i + k; if (j < 0 || j >= N) continue; sum += raw[j]; n++; } A_.BANK[i] = sum / n; }
}
// the riding lines at s (1, or 3 in a fork) as lateral offsets d
function lines(s, out) { const w = forkW(s), dt = at(A_.DT, s); if (w <= 0.0005) { out.length = 1; out[0] = dt; return out; } out.length = 3; for (let k = 0; k < 3; k++) out[k] = dt + (k - 1) * LANE_W * w; return out; }
const _L = [];
function lineY(s, dl) { return at(A_.YS, s) + at(A_.SIDE, s) * dl + at(A_.RIDGE, s) * soft(dl) + feat(s); }
const soft = (d) => d * d / (1 + Math.abs(d) / 60);
function nearestLine(s, d) { lines(s, _L); let best = _L[0], bd = Math.abs(d - best); for (let k = 1; k < _L.length; k++) { const e = Math.abs(d - _L[k]); if (e < bd) { bd = e; best = _L[k]; } } return best; }
// the riding surface (a line's height, plus the berm's tilt near it)
function surf(s, d) { const dl = nearestLine(s, d), e = cl(d - dl, -3.6, 3.6); return lineY(s, dl) + at(A_.BANK, s) * e; }
// the ground everywhere: the trail's surface near the lines, the wild mountainside further out
function base(s, d) { const dt = at(A_.DT, s), amp = Math.min(3.2, 0.35 + 0.03 * Math.abs(d - dt)); return at(A_.YS, s) + at(A_.SIDE, s) * d + at(A_.RIDGE, s) * soft(d) + (fbm(s * 0.035, d * 0.035) - 0.5) * 2 * amp + (fbm(s * 0.12 + 40, d * 0.12) - 0.5) * 0.35; }
function creekS(d) { return SC + 2.5 * Math.sin(d / 9); }
function ground(s, d) {
  const dl = nearestLine(s, d), e = Math.abs(d - dl), sr = surf(s, d) - 0.07, b = base(s, d);
  let y = sr + (b - sr) * sstep(2.6, 9.5, e);
  const fw = forkW(s); if (fw > 0.02 && e > 1.4) { lines(s, _L); if (d > _L[0] && d < _L[_L.length - 1]) y += 0.28 * fw * sstep(1.4, 2.6, e); }   // (the little islands between the lanes)
  // the creek: a channel across the whole slope; uphill of the trail it falls over a rock step (the waterfall)
  const cw = win(s, SC - 30, SC + 30, 16), wf = sstep(-24.6, -27.4, d) * cw; y += 4.6 * wf;
  const ce = Math.abs(s - creekS(d)); y -= 2.7 * (1 - sstep(3.0, 8.5, ce));
  // the boardwalk's gully: the ground falls away under the north-shore bridge
  y -= 2.6 * win(s, BW0 + 5, DROP - 3, 6) * (1 - sstep(4, 13, e));
  // the start and the finish: wide, flat ground
  const st = win(s, -100, -2, 10), fi = win(s, 935, 1300, 12); if (st > 0 || fi > 0) { const flat = surf(s, d) - 0.07; y += (flat - y) * Math.max(st * (1 - sstep(9, 30, e)), fi * (1 - sstep(14, 46, e))); }
  return y;
}
function zoneAt(s) { let z = 0; for (let i = 0; i < ZONES.length; i++) if (s >= ZONES[i].s) z = i; return z; }
function zoneMix(s) { const z = zoneAt(s), n = ZONES[z + 1]; const t = n ? sstep(n.s - 16, n.s + 16, s) : 0, p = ZONES[z - 1], tp = p ? 1 - sstep(ZONES[z].s - 16, ZONES[z].s + 16, s) : 0; return tp > 0 ? [z - 1, z, 1 - tp] : t > 0 ? [z, z + 1, t] : [z, z, 0]; }
// world position of (s, d), and back
function wpos(s, d, out) { out.x = at(A_.CX, s) + at(A_.NX, s) * d; out.z = at(A_.CZ, s) + at(A_.NZ, s) * d; return out; }
function toSD(x, z, hint) {
  const i0 = Math.round(ix(hint)); let bi = i0, bd = 1e18;
  for (let i = Math.max(0, i0 - 220); i <= Math.min(N - 1, i0 + 220); i += 2) { const dx = x - A_.CX[i], dz = z - A_.CZ[i], q = dx * dx + dz * dz; if (q < bd) { bd = q; bi = i; } }
  for (let i = Math.max(0, bi - 2); i <= Math.min(N - 1, bi + 2); i++) { const dx = x - A_.CX[i], dz = z - A_.CZ[i], q = dx * dx + dz * dz; if (q < bd) { bd = q; bi = i; } }
  return { s: S0 + bi * STEP, d: (x - A_.CX[bi]) * A_.NX[bi] + (z - A_.CZ[bi]) * A_.NZ[bi] };
}

// ---------- geometry helpers ----------
let THREE = null;
// bake simple parts into one geometry with vertex colours: parts = [[geometry, matrix, colour]]
function bake(parts) {
  let n = 0; const gs = parts.map(([g, m, c]) => { const q = (g.index ? g.toNonIndexed() : g.clone()); q.applyMatrix4(m); if (!q.attributes.normal) q.computeVertexNormals(); n += q.attributes.position.count; return [q, c]; });
  const P = new Float32Array(n * 3), Nn = new Float32Array(n * 3), C = new Float32Array(n * 3); let o = 0; const col = new THREE.Color();
  for (const [q, c] of gs) { const k = q.attributes.position.count; P.set(q.attributes.position.array, o * 3); Nn.set(q.attributes.normal.array, o * 3); const cc = q.attributes.color; col.set(c);
    for (let i = 0; i < k; i++) { if (cc) { C[(o + i) * 3] = cc.getX(i); C[(o + i) * 3 + 1] = cc.getY(i); C[(o + i) * 3 + 2] = cc.getZ(i); } else { C[(o + i) * 3] = col.r; C[(o + i) * 3 + 1] = col.g; C[(o + i) * 3 + 2] = col.b; } } o += k; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Nn, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.computeBoundingSphere(); return g;
}
const M4 = () => new THREE.Matrix4();
function tube(a, b, r, seg = 8) { const d = new THREE.Vector3().subVectors(b, a), len = d.length(), g = new THREE.CylinderGeometry(r, r, len, seg, 1, true); const m = M4().compose(new THREE.Vector3().addVectors(a, b).multiplyScalar(0.5), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), new THREE.Vector3(1, 1, 1)); return [g, m]; }
function vcolGrad(g, c0, c1, y0, y1) { const P = g.attributes.position, C = new Float32Array(P.count * 3), a = new THREE.Color(c0), b = new THREE.Color(c1), t = new THREE.Color(); for (let i = 0; i < P.count; i++) { t.copy(a).lerp(b, cl((P.getY(i) - y0) / (y1 - y0), 0, 1)); C[i * 3] = t.r; C[i * 3 + 1] = t.g; C[i * 3 + 2] = t.b; } g.setAttribute('color', new THREE.BufferAttribute(C, 3)); return g; }

// ---------- the ground: one strip along the spine, cut into 40 m chunks ----------
const DCOL = (() => { const o = [0, 1.4, 2.8, 4.3, 5.8, 7.4, 9.1, 11, 13.2, 15.6, 18.3, 21.3, 24.5, 26, 27.5, 30.5, 36, 45, 58, 76, 100, 140, 210]; return [...o.slice(1).map((v) => -v).reverse(), ...o]; })();
const CH = 40;
function makeGround(E) {
  const rowS = []; for (let s = S0; s <= S1 - 0.01; s += 2) rowS.push(s); rowS.push(S1 - 0.01);
  const R = rowS.length, C = DCOL.length, P = new Float32Array(R * C * 3), COL = new Float32Array(R * C * 3), w = { x: 0, z: 0 }, c = new THREE.Color(), c2 = new THREE.Color(), dirt = new THREE.Color(0xa47a4e), rock = new THREE.Color(0x8b8274), sand = new THREE.Color(0xb7a582);
  for (let r = 0; r < R; r++) for (let k = 0; k < C; k++) { const s = rowS[r], d = DCOL[k], o = (r * C + k) * 3; wpos(s, d, w); P[o] = w.x; P[o + 1] = ground(s, d); P[o + 2] = w.z; }
  // normals over the whole strip (no seams between chunks)
  const NR = new Float32Array(R * C * 3), va = new THREE.Vector3(), vb = new THREE.Vector3(), n = new THREE.Vector3();
  const V = (r, k, out) => { r = cl(r, 0, R - 1); k = cl(k, 0, C - 1); const o = (r * C + k) * 3; return out.set(P[o], P[o + 1], P[o + 2]); };
  const t1 = new THREE.Vector3(), t2 = new THREE.Vector3();
  for (let r = 0; r < R; r++) for (let k = 0; k < C; k++) { V(r + 1, k, va); V(r - 1, k, vb); t1.subVectors(va, vb); V(r, k + 1, va); V(r, k - 1, vb); t2.subVectors(va, vb); n.crossVectors(t1, t2).normalize(); if (n.y < 0) n.negate(); const o = (r * C + k) * 3; NR[o] = n.x; NR[o + 1] = n.y; NR[o + 2] = n.z; }
  // colours: the zone's grass (patchy), dirt near the riding lines, rock on steep ground, sand and pebbles in the creek
  for (let r = 0; r < R; r++) for (let k = 0; k < C; k++) {
    const s = rowS[r], d = DCOL[k], o = (r * C + k) * 3, [za, zb, t] = zoneMix(s), A = ZONES[za], B = ZONES[zb], pn = fbm(s * 0.08, d * 0.08);
    c.set(A.grass[0]).lerp(c2.set(A.grass[1]), pn); if (t > 0) c.lerp(c2.set(B.grass[0]).lerp(new THREE.Color(B.grass[1]), pn), t);
    c.multiplyScalar(0.92 + 0.16 * vn(s * 0.5, d * 0.5));
    const e = Math.abs(d - nearestLine(s, d)); c.lerp(dirt, (1 - sstep(0.5, 1.4, e)) * 0.8);
    c.lerp(rock, sstep(0.86, 0.7, NR[o + 1]));
    const ce = Math.abs(s - creekS(d)); c.lerp(sand, (1 - sstep(2.5, 5.5, ce)) * win(s, SC - 20, SC + 20, 1));
    COL[o] = c.r; COL[o + 1] = c.g; COL[o + 2] = c.b;
  }
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0, envMapIntensity: 0.25 });
  mat.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;\nfloat mh(vec2 p){ p = fract(p * vec2(0.1031, 0.103)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }')
      .replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb *= 0.93 + 0.1 * mh(floor(vWp.xz * 1.7)) + 0.05 * mh(floor(vWp.xz * 0.37));'); };
  mat.customProgramCacheKey = () => 'mtbground';
  const rowsPer = Math.round(CH / 2);
  for (let r0 = 0; r0 < R - 1; r0 += rowsPer) {
    const r1 = Math.min(R - 1, r0 + rowsPer), nr = r1 - r0 + 1, kA = DCOL.indexOf(-27.5), kB = DCOL.indexOf(27.5), C0 = chunk((rowS[r0] + rowS[r1]) / 2); C0.ground = [];
    for (const [k0, k1, band] of [[0, kA, 'out'], [kA, kB, 'mid'], [kB, C - 1, 'out']]) {
      const nc = k1 - k0 + 1, pos = new Float32Array(nr * nc * 3), nor = new Float32Array(nr * nc * 3), col = new Float32Array(nr * nc * 3), idx = [];
      for (let r = 0; r < nr; r++) for (let k = 0; k < nc; k++) { const src = ((r0 + r) * C + k0 + k) * 3, dst = (r * nc + k) * 3; for (let q = 0; q < 3; q++) { pos[dst + q] = P[src + q]; nor[dst + q] = NR[src + q]; col[dst + q] = COL[src + q]; } }
      for (let r = 0; r < nr - 1; r++) for (let k = 0; k < nc - 1; k++) { const a = r * nc + k, b = a + 1, c3 = a + nc, d3 = c3 + 1; idx.push(a, b, c3, b, d3, c3); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(idx); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, mat); m.receiveShadow = band === 'mid'; m.castShadow = false; m.userData.noCast = true; m.userData.band = band; E.scene.add(m); C0.ground.push(m);
    }
  }
}
// a chunk: everything in 40 m of trail, shown or hidden (and its trees' detail picked) by the camera's distance
function chunk(s) { const i = cl(Math.floor((s - S0) / CH), 0, 99); if (!S.chunks[i]) S.chunks[i] = { s: S0 + (i + 0.5) * CH, ground: null, ribbon: [], near: [], far: [], band: [], grass: [], rocks: [] }; return S.chunks[i]; }

// ---------- the trail's dirt ribbons: smooth, finer than the ground (the jumps' shape, the rollers, the ruts) ----------
const RCOL = [-3.4, -2.3, -1.5, -0.75, 0, 0.75, 1.5, 2.3, 3.4];
function makeRibbons(E) {
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, metalness: 0, envMapIntensity: 0.2, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
  mat.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aCx; varying float vCx; varying vec3 vWp;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.0)).xyz; vCx = aCx;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vCx; varying vec3 vWp;\nfloat rh(vec2 p){ p = fract(p * vec2(0.1031, 0.103)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }')
      .replace('#include <color_fragment>', `#include <color_fragment>
        float rut = smoothstep(0.2, 0.06, abs(abs(vCx) - 0.3));
        diffuseColor.rgb *= (1.0 - 0.12 * rut) * (0.9 + 0.16 * rh(floor(vWp.xz * 6.0))) * (0.95 + 0.08 * rh(floor(vWp.xz * 1.3)));
        diffuseColor.rgb += vec3(0.05, 0.04, 0.02) * step(0.985, rh(floor(vWp.xz * 9.0)));`); };
  mat.customProgramCacheKey = () => 'mtbribbon';
  const dirt = new THREE.Color(0xa87b4f), wet = new THREE.Color(0x5e4330), c = new THREE.Color(), g2 = new THREE.Color(), w = { x: 0, z: 0 };
  // segments: [s0, s1, which lane (-1 = the main line) or the fork]; the bridge and the boardwalk have wooden decks instead
  const segs = []; let s = S0 + 1;
  const cuts = [...FORKS.map((f) => [f, f + 40, 'fork']), [SC - 6.6, SC + 6.6, 'deck'], [BW0, DROP + 0.2, 'deck']].sort((a, b) => a[0] - b[0]);
  for (const [a, b, k] of cuts) { if (a > s) segs.push([s, a, -1]); if (k === 'fork') for (let l = 0; l < 3; l++) segs.push([a, b, l, FORKS.indexOf(a)]); s = b; }
  segs.push([s, S1 - 1, -1]);
  for (const [a, b, lane, fi] of segs) {
    for (let c0 = a; c0 < b - 0.01; c0 += CH) {
      const c1 = Math.min(b, c0 + CH), rows = []; for (let q = c0; q < c1 - 0.01; q += 0.8) rows.push(q); rows.push(c1);
      const R = rows.length, C = RCOL.length, P = new Float32Array(R * C * 3), COL = new Float32Array(R * C * 3), CX = new Float32Array(R * C), idx = [];
      const kind = lane >= 0 ? FORK_KINDS[fi][lane] : 'main';
      for (let r = 0; r < R; r++) { const q = rows[r], dl = lane < 0 ? at(A_.DT, q) : at(A_.DT, q) + (lane - 1) * LANE_W * forkW(q), [za, zb, t] = zoneMix(q);
        g2.set(ZONES[za].grass[0]).lerp(c.set(ZONES[zb].grass[0]), t);
        for (let k = 0; k < C; k++) { const o = (r * C + k), e = RCOL[k], edge = Math.abs(e) > 3; wpos(q, dl + e, w);
          let y = lineY(q, dl) + at(A_.BANK, q) * e + 0.03 - (edge ? 0.3 : 0) - (Math.abs(e) > 2 ? 0.04 : 0);
          P[o * 3] = w.x; P[o * 3 + 1] = y; P[o * 3 + 2] = w.z; CX[o] = e;
          c.copy(dirt); void wet; void kind; c.lerp(g2, sstep(0.62, 1.5, Math.abs(e)) * 0.94);
          COL[o * 3] = c.r; COL[o * 3 + 1] = c.g; COL[o * 3 + 2] = c.b; } }
      for (let r = 0; r < R - 1; r++) for (let k = 0; k < C - 1; k++) { const a1 = r * C + k, b1 = a1 + 1, c1_ = a1 + C, d1 = c1_ + 1; idx.push(a1, b1, c1_, b1, d1, c1_); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(COL, 3)); g.setAttribute('aCx', new THREE.BufferAttribute(CX, 1)); g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.userData.noCast = true; m.renderOrder = 1; E.scene.add(m); chunk((c0 + c1) / 2).ribbon.push(m);
    }
  }
}

// ---------- wooden decks: the creek bridge and the north-shore boardwalk; the start ramp, the arches, the fork signs ----------
const WOOD = [0xb07a48, 0x9b6a3e, 0xc08a55];
function deck(E, s0, s1, width, { rails = true, posts = 3 } = {}) {
  const parts = [], w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }, plank = new THREE.BoxGeometry(width, 0.1, 0.44), post = new THREE.CylinderGeometry(0.09, 0.11, 1, 6), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);
  for (let s = s0; s < s1; s += 0.5) { const dl = at(A_.DT, s), y = lineY(s, dl); wpos(s, dl, w); wpos(s + 0.5, dl, w2); const yaw = Math.atan2(w2.x - w.x, w2.z - w.z), y2 = lineY(s + 0.5, at(A_.DT, s + 0.5)), pitch = Math.atan2(y2 - y, 0.5);
    parts.push([plank, M4().compose(new THREE.Vector3(w.x, y - 0.03, w.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(-pitch, yaw, 0, 'YXZ')), new THREE.Vector3(1, 1, 1)), WOOD[Math.floor(hh(s, 3) * 3)]]); }
  for (let s = s0; s <= s1 + 0.01; s += posts) { const dl = at(A_.DT, s), y = lineY(s, dl);
    for (const sd of [-1, 1]) { wpos(s, dl + sd * (width / 2 - 0.08), w); const gy = ground(s, dl + sd * (width / 2 - 0.08)) - 0.3, top = y + (rails ? 0.95 : -0.05), h = top - gy; if (h < 0.1) continue;
      parts.push([post, M4().compose(new THREE.Vector3(w.x, gy + h / 2, w.z), q.identity(), new THREE.Vector3(1, h, 1)), 0x8a5a32]); } }
  if (rails) for (let s = s0; s < s1 - 0.01; s += posts) { const s2 = Math.min(s1, s + posts); for (const sd of [-1, 1]) { const a = new THREE.Vector3(), b = new THREE.Vector3(); wpos(s, at(A_.DT, s) + sd * (width / 2 - 0.08), w); a.set(w.x, lineY(s, at(A_.DT, s)) + 0.95, w.z); wpos(s2, at(A_.DT, s2) + sd * (width / 2 - 0.08), w); b.set(w.x, lineY(s2, at(A_.DT, s2)) + 0.95, w.z); const [g, m] = tube(a, b, 0.055, 6); parts.push([g, m, 0xc59358]); } }
  void Y; const mesh = new THREE.Mesh(bake(parts), S.woodMat); mesh.castShadow = true; mesh.receiveShadow = true; E.scene.add(mesh); chunk((s0 + s1) / 2).rocks.push(mesh); return mesh;
}
function signTex(text, bg = '#c58a52') {
  const c = document.createElement('canvas'); c.width = 256; c.height = 96; const g = c.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, 256, 96);
  g.fillStyle = 'rgba(80,45,20,.25)'; for (let y = 10; y < 96; y += 22) g.fillRect(0, y, 256, 3);
  g.strokeStyle = '#6b4024'; g.lineWidth = 8; g.strokeRect(4, 4, 248, 88);
  g.textAlign = 'center'; g.textBaseline = 'middle'; let fs = 54, rows = [text];
  for (; fs >= 16; fs -= 2) { g.font = `400 ${fs}px "Lilita One", sans-serif`; if (g.measureText(text).width <= 230) { rows = [text]; break; }
    const ws = text.split(' '); if (ws.length > 1 && fs <= 40) { let best = null; for (let i = 1; i < ws.length; i++) { const a = ws.slice(0, i).join(' '), b = ws.slice(i).join(' '), w = Math.max(g.measureText(a).width, g.measureText(b).width); if (!best || w < best[0]) best = [w, a, b]; } if (best[0] <= 230) { rows = [best[1], best[2]]; break; } } }
  g.font = `400 ${fs}px "Lilita One", sans-serif`; g.fillStyle = '#fff7e6'; g.lineWidth = Math.max(4, fs / 7); g.strokeStyle = '#5a3418';
  rows.forEach((r, i) => { const y = 51 + (i - (rows.length - 1) / 2) * fs * 1.02; g.strokeText(r, 128, y); g.fillText(r, 128, y); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function makeSigns(E) {
  S.signs = [];
  FORKS.forEach((f, fi) => { const s = f + 11, row = [];
    for (let k = 0; k < 3; k++) { lines(s, _L); const dl = _L[k], w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; wpos(s, dl + 1.75, w); wpos(s + 1, dl + 1.75, w2); const yaw = Math.atan2(w2.x - w.x, w2.z - w.z), gy = ground(s, dl + 1.75);
      const g = new THREE.Group(); g.position.set(w.x, gy, w.z); g.rotation.y = yaw + Math.PI;
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.14, 2.3, 0.14), S.woodMat2); post.position.y = 1.15; post.castShadow = true;
      const board = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.62, 0.08), [S.woodMat2, S.woodMat2, S.woodMat2, S.woodMat2, new THREE.MeshStandardMaterial({ map: signTex('?'), roughness: 0.8 }), S.woodMat2]);
      board.position.set(-0.8, 2.05, 0); board.castShadow = true; g.add(post, board); E.scene.add(g); chunk(s).rocks.push(g);
      row.push({ g, board, k }); }
    S.signs.push(row); });
}
function makeForkDress(E) {
  const rockG = new THREE.IcosahedronGeometry(1, 0), rmat = new THREE.MeshStandardMaterial({ color: 0x9a968c, roughness: 0.9, envMapIntensity: 0.3 }), mmat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.22, metalness: 0.05, envMapIntensity: 1.0, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
  const w = { x: 0, z: 0 }, m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), sc = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0); rs = 4242; S.forkDress = [];
  FORKS.forEach((f, fi) => { const row = [];
    for (let k = 0; k < 3; k++) {
      const items = []; for (let s = f + 10; s < f + 31; s += 0.9) { lines(s, _L); items.push([s, _L[k] + (rnd() - 0.5) * 2.2, rnd() * 6.28, 0.14 + rnd() * 0.2]); }
      const im = new THREE.InstancedMesh(rockG, rmat, items.length); items.forEach(([s2, d, yaw, scl], i) => { wpos(s2, d, w); q.setFromAxisAngle(Y, yaw); sc.set(scl * 1.2, scl * 0.7, scl); m4.compose(v.set(w.x, surf(s2, d) - 0.03, w.z), q, sc); im.setMatrixAt(i, m4); });
      im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true; im.receiveShadow = true; im.visible = false; E.scene.add(im);
      // the mud: wet dark puddles and a few roots across the lane
      const parts = []; for (let s2 = f + 10; s2 < f + 31; s2 += 1.7 + rnd()) { lines(s2, _L); const d = _L[k] + (rnd() - 0.5) * 0.8; wpos(s2, d, w); const c = new THREE.CircleGeometry(1, 12); c.rotateX(-Math.PI / 2);
        parts.push([c, m4.clone().compose(v.set(w.x, surf(s2, d) + 0.035, w.z), q.setFromAxisAngle(Y, rnd() * 6.28), sc.set(0.7 + rnd() * 0.5, 1, 0.45 + rnd() * 0.3)), rnd() < 0.5 ? 0x4a3322 : 0x5a3e28]); }
      for (let s2 = f + 13; s2 < f + 30; s2 += 5.5) { lines(s2, _L); const a = new THREE.Vector3(), b = new THREE.Vector3(); wpos(s2, _L[k] - 1.3, w); a.set(w.x, surf(s2, _L[k] - 1.3) + 0.03, w.z); wpos(s2 + 0.6, _L[k] + 1.3, w); b.set(w.x, surf(s2 + 0.6, _L[k] + 1.3) + 0.03, w.z); const [g, mm] = tube(a, b, 0.055, 5); parts.push([g, mm, 0x6b4a2c]); }
      const mud = new THREE.Mesh(bake(parts), mmat); mud.receiveShadow = true; mud.visible = false; E.scene.add(mud);
      row.push({ rocks: im, mud }); }
    S.forkDress.push(row); });
}
function makeArch(E, s, text, bg) {
  const dl = at(A_.DT, s), w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; wpos(s, dl, w); wpos(s + 1, at(A_.DT, s + 1), w2); const yaw = Math.atan2(w2.x - w.x, w2.z - w.z), y = lineY(s, dl);
  const g = new THREE.Group(); g.position.set(w.x, y, w.z); g.rotation.y = yaw;
  for (const sd of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.22, 4.6, 8), S.woodMat2); p.position.set(sd * 3.4, 2.3, 0); p.castShadow = true; g.add(p); }
  const ban = new THREE.Mesh(new THREE.BoxGeometry(7.4, 1.1, 0.18), [S.woodMat2, S.woodMat2, S.woodMat2, S.woodMat2, E.bannerMaterial(text, bg), E.bannerMaterial(text, bg)]);
  ban.position.y = 4.5; ban.castShadow = true; g.add(ban);
  E.scene.add(g); chunk(s).rocks.push(g); return g;
}
function makeStart(E) {
  // the lift station at the top: a wooden start platform, a hut with a red roof, a little lift pylon with a chair; then the START arch
  const parts = [], w = { x: 0, z: 0 }, s0 = -24, s1 = -3; const dl0 = at(A_.DT, s0);
  for (let s = s0; s < s1; s += 0.5) { const dl = at(A_.DT, s), y = lineY(s, dl); wpos(s, dl, w); parts.push([new THREE.BoxGeometry(4.2, 0.4, 0.46), M4().makeTranslation(w.x, y - 0.17, w.z), WOOD[Math.floor(hh(s, 7) * 3)]]); }
  const hs = -16, hd = dl0 - 7.5; wpos(hs, hd, w); const hy = ground(hs, hd);
  const hut = new THREE.BoxGeometry(5, 3.2, 4.2), roof = new THREE.ConeGeometry(3.9, 1.8, 4); roof.rotateY(Math.PI / 4);
  parts.push([hut, M4().makeTranslation(w.x, hy + 1.6, w.z), 0xe9d6b4], [roof, M4().compose(new THREE.Vector3(w.x, hy + 4.1, w.z), new THREE.Quaternion(), new THREE.Vector3(1, 1, 1.1)), 0xd6493c]);
  parts.push([new THREE.BoxGeometry(1.1, 2.0, 0.1), M4().makeTranslation(w.x + 0.4, hy + 1.0, w.z + 2.12), 0x7a4a2a]);   /* (the door) */
  const py = new THREE.Vector3(); wpos(-30, dl0 + 7, w); py.set(w.x, ground(-30, dl0 + 7), w.z);
  const [pg, pm] = tube(py, py.clone().add(new THREE.Vector3(0, 9, 0)), 0.25, 8); parts.push([pg, pm, 0x9aa4b4]);
  parts.push([new THREE.BoxGeometry(3.2, 0.3, 0.3), M4().makeTranslation(py.x, py.y + 9, py.z), 0x7b3fd1]);
  const mesh = new THREE.Mesh(bake(parts), S.vcolMat); mesh.castShadow = true; mesh.receiveShadow = true; E.scene.add(mesh); chunk(-10).rocks.push(mesh);
  makeArch(E, -2, 'START', '#2f9e5a');
}
function makeFinish(E) {
  makeArch(E, FIN, 'FINISH', '#7b3fd1');
  // flags and a fence along the bike park
  const parts = [], w = { x: 0, z: 0 }, cols = [0xff4d6d, 0xffc23a, 0x36d6e0, 0x7b3fd1, 0x2fbf6a];
  for (let s = FIN - 34; s < FIN + 30; s += 4) for (const sd of [-1, 1]) { const dl = at(A_.DT, s) + sd * 5.2; wpos(s, dl, w); const y = ground(s, dl);
    parts.push([new THREE.CylinderGeometry(0.05, 0.05, 3.2, 5), M4().makeTranslation(w.x, y + 1.6, w.z), 0xeeeeee]);
    const f = new THREE.BufferGeometry(); f.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 0, -0.8, 0, 0, -0.4, 0.9 * sd * -1], 3)); f.computeVertexNormals();
    parts.push([f, M4().makeTranslation(w.x, y + 3.15, w.z), cols[Math.floor(hh(s, sd) * cols.length)]]);
    parts.push([new THREE.BoxGeometry(0.08, 0.9, 0.08), M4().makeTranslation(w.x, y + 0.45, w.z), 0xf2f2f2]); }
  const mesh = new THREE.Mesh(bake(parts), S.vcolMat2); mesh.castShadow = true; E.scene.add(mesh); chunk(FIN).rocks.push(mesh);
}

// ---------- the creek: water down the channel (it falls over the rock step: the waterfall), mist at its foot ----------
function makeCreek(E) {
  const rows = []; for (let d = -120; d <= 120; d += 0.8) rows.push(d);
  const P = [], UV = [], ST = [], idx = [], w = { x: 0, z: 0 };
  rows.forEach((d, r) => { const sc = creekS(d), hw = 3.1 + (d < -19 && d > -24.5 ? 1.8 : 0), bed = ground(sc, d) + 0.42, bedU = ground(creekS(d - 0.8), d - 0.8) + 0.42;
    const steep = cl((bedU - bed) / 0.8 / 1.2, 0, 1);
    for (const e of [-hw, 0, hw]) { wpos(sc + e, d, w); P.push(w.x, Math.max(bed, ground(sc + e, d) - 0.25 + (e ? 0 : 0)), w.z); UV.push(e / hw, d * 0.12); ST.push(steep); } });
  for (let r = 0; r < rows.length - 1; r++) for (let k = 0; k < 2; k++) { const a = r * 3 + k, b = a + 1, c = a + 3, d = c + 1; idx.push(a, c, b, b, c, d); }
  // the water's surface is flat across: each row at its bed height
  for (let r = 0; r < rows.length; r++) { const y = P[(r * 3 + 1) * 3 + 1]; for (let k = 0; k < 3; k++) P[(r * 3 + k) * 3 + 1] = y; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2)); g.setAttribute('aSteep', new THREE.Float32BufferAttribute(ST, 1)); g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
  const m = new THREE.MeshStandardMaterial({ color: 0x5fb6cf, roughness: 0.12, metalness: 0.0, transparent: true, opacity: 0.88, envMapIntensity: 1.3 });
  m.onBeforeCompile = (sh) => { sh.uniforms.uT = S.uT;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aSteep; varying float vSt; varying vec2 vU;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvSt = aSteep; vU = uv;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uT; varying float vSt; varying vec2 vU;\nfloat wh(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }\nfloat wn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(wh(i), wh(i+vec2(1,0)), f.x), mix(wh(i+vec2(0,1)), wh(i+vec2(1,1)), f.x), f.y); }')
      .replace('#include <color_fragment>', `#include <color_fragment>
        float sp = 1.0 + vSt * 5.0; vec2 q = vec2(vU.x * 3.0, vU.y * 2.0 + uT * 0.9 * sp);
        float streak = smoothstep(0.62, 0.9, wn(q * vec2(1.0, 0.6)) * 0.7 + wn(q * 2.3) * 0.4);
        float edge = smoothstep(0.7, 1.0, abs(vU.x));
        float foam = clamp(streak * (0.35 + vSt) + edge * 0.5 + vSt * 0.75, 0.0, 1.0);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.93, 0.97, 1.0), foam); diffuseColor.a = mix(diffuseColor.a, 0.96, vSt);`); };
  m.customProgramCacheKey = () => 'mtbwater';
  const mesh = new THREE.Mesh(g, m); mesh.receiveShadow = true; mesh.renderOrder = 2; E.scene.add(mesh); chunk(SC).rocks.push(mesh); S.water = mesh;
  // the waterfall's foot (for the mist)
  wpos(creekS(-23), -23, w); S.fallFoot = new THREE.Vector3(w.x, ground(creekS(-23), -23) + 0.6, w.z);
}

// ---------- nature: trees (detailed near the trail, simpler far away), rocks, grass, flowers ----------
function treeGeos() {
  // pine: three stacked cones on a trunk (detailed) / one cone (far); birch: a white trunk with dark marks and golden blobs; a round leafy tree
  const pine = bake([[vcolGrad(new THREE.CylinderGeometry(0.14, 0.2, 1.6, 6, 1, true), 0x5a3a24, 0x6e4a2c, 0, 1.6), M4().makeTranslation(0, 0.8, 0)],
    [vcolGrad(new THREE.ConeGeometry(1.7, 2.6, 9, 1, true), 0x2e5a2c, 0x4f8a3f, -1.3, 1.3), M4().makeTranslation(0, 2.6, 0)],
    [vcolGrad(new THREE.ConeGeometry(1.3, 2.3, 9, 1, true), 0x356634, 0x5a9846, -1.15, 1.15), M4().makeTranslation(0, 3.9, 0)],
    [vcolGrad(new THREE.ConeGeometry(0.85, 2.0, 9, 1, true), 0x3d7038, 0x67a44e, -1, 1), M4().makeTranslation(0, 5.1, 0)]]);
  const pineFar = bake([[vcolGrad(new THREE.ConeGeometry(1.55, 5.6, 6, 1, true), 0x2c5530, 0x5a9446, -2.8, 2.8), M4().makeTranslation(0, 3.3, 0)]]);
  const bt = vcolGrad(new THREE.CylinderGeometry(0.11, 0.15, 3.4, 5, 2, true), 0xf2efe6, 0xffffff, 0, 3.4); { const P = bt.attributes.position, C = bt.attributes.color; for (let i = 0; i < P.count; i++) if (hh(Math.round(P.getY(i) * 3), Math.round(Math.atan2(P.getX(i), P.getZ(i)) * 2)) > 0.62) C.setXYZ(i, 0.25, 0.24, 0.22); }
  const blob = (r, x, y, z, c0, c1) => [vcolGrad(new THREE.IcosahedronGeometry(r, 0), c0, c1, -r, r), M4().makeTranslation(x, y, z)];
  const birch = bake([[bt, M4().makeTranslation(0, 1.7, 0)], blob(1.2, 0, 3.75, 0, 0xc78a1f, 0xf5c542), blob(0.9, 0.7, 3.2, 0.3, 0xc98c22, 0xf7cd52), blob(0.85, -0.55, 3.4, -0.4, 0xbf8420, 0xf0bc3c)]);
  const birchFar = bake([[vcolGrad(new THREE.CylinderGeometry(0.12, 0.15, 3, 3, 1, true), 0xf0ede4, 0xffffff, 0, 3), M4().makeTranslation(0, 1.5, 0)], [vcolGrad(new THREE.OctahedronGeometry(1.45, 0), 0xc78a1f, 0xf5c542, -1.4, 1.4), M4().compose(new THREE.Vector3(0, 3.8, 0), new THREE.Quaternion(), new THREE.Vector3(1, 1.15, 1))]]);
  const leafy = bake([[vcolGrad(new THREE.CylinderGeometry(0.16, 0.24, 2.2, 6, 1, true), 0x5a3a24, 0x6e4a2c, 0, 2.2), M4().makeTranslation(0, 1.1, 0)], blob(1.5, 0, 3.0, 0, 0x3f7a35, 0x7fb850), blob(1.05, 0.95, 2.6, 0.4, 0x447f38, 0x86bf55), blob(1.0, -0.85, 2.75, -0.3, 0x3a7232, 0x7ab24c)]);
  const leafyFar = bake([[vcolGrad(new THREE.OctahedronGeometry(1.8, 0), 0x3f7a35, 0x7fb850, -1.8, 1.8), M4().makeTranslation(0, 2.9, 0)]]);
  return { pine: [pine, pineFar], birch: [birch, birchFar], leafy: [leafy, leafyFar] };
}
function grassGeo() {
  const P = [], C = [], c0 = new THREE.Color(0x4d7a2e), c1 = new THREE.Color(0xc7e07a), t = new THREE.Color();
  for (let b = 0; b < 5; b++) { const a = b / 5 * Math.PI * 2 + 0.4, r = 0.06, h = 0.32 + 0.1 * (b % 2), lx = Math.cos(a), lz = Math.sin(a), tx = lx * 0.12, tz = lz * 0.12;
    P.push(lx * r - lz * 0.035, 0, lz * r + lx * 0.035, lx * r + lz * 0.035, 0, lz * r - lx * 0.035, lx * r + tx, h, lz * r + tz);
    for (const k of [0, 0, 1]) { t.copy(c0).lerp(c1, k); C.push(t.r, t.g, t.b); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.computeVertexNormals();
  const n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0);   // (lit like the ground under it: no dark backsides)
  return g;
}
function flowerGeo() { return bake([[new THREE.CylinderGeometry(0.012, 0.012, 0.34, 3, 1, true), M4().makeTranslation(0, 0.17, 0), 0x4f8a35], [new THREE.OctahedronGeometry(0.07, 0), M4().compose(new THREE.Vector3(0, 0.36, 0), new THREE.Quaternion(), new THREE.Vector3(1, 0.55, 1)), 0xffffff]]); }
function makeNature(E) {
  const G = treeGeos(), gg = grassGeo(), fg = flowerGeo(), rockG = new THREE.IcosahedronGeometry(1, 0);
  { const P = rockG.attributes.position; for (let i = 0; i < P.count; i++) { const k = 0.82 + 0.3 * hh(Math.round(P.getX(i) * 9), Math.round(P.getZ(i) * 9 + P.getY(i) * 5)); P.setXYZ(i, P.getX(i) * k, P.getY(i) * k * 0.7, P.getZ(i) * k); } rockG.computeVertexNormals(); }
  const treeMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, metalness: 0, envMapIntensity: 0.3 });
  treeMat.onBeforeCompile = (sh) => { sh.uniforms.uT = S.uT; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace('#include <begin_vertex>', `#include <begin_vertex>
    #ifdef USE_INSTANCING
    { float ph = instanceMatrix[3][0] * 0.21 + instanceMatrix[3][2] * 0.17; float sw = max(0.0, transformed.y - 1.2) * 0.022; transformed.x += sin(uT * 1.3 + ph) * sw; transformed.z += cos(uT * 1.1 + ph) * sw * 0.6; }
    #endif`); };
  treeMat.customProgramCacheKey = () => 'mtbtree';
  const grassMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide, envMapIntensity: 0.2 });
  grassMat.onBeforeCompile = (sh) => { sh.uniforms.uT = S.uT; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace('#include <begin_vertex>', `#include <begin_vertex>
    #ifdef USE_INSTANCING
    { float ph = instanceMatrix[3][0] * 0.5 + instanceMatrix[3][2] * 0.43; float k = transformed.y * 0.35; transformed.x += sin(uT * 2.1 + ph) * k; transformed.z += cos(uT * 1.7 + ph) * k * 0.5; }
    #endif`); };
  grassMat.customProgramCacheKey = () => 'mtbgrass';
  const flowerMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7, envMapIntensity: 0.2 }); flowerMat.onBeforeCompile = grassMat.onBeforeCompile; flowerMat.customProgramCacheKey = () => 'mtbflower';
  const rockMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, envMapIntensity: 0.3 });
  S.natMats = [treeMat, grassMat, flowerMat, rockMat];
  // what grows where (per 3 m × 3 m cell), by zone: [pine, birch, leafy] near the trail (|d| < 34) and far
  const DENS = { meadow: { near: [0.02, 0, 0.012], far: [0.035, 0, 0.008], grass: 0.75, flowers: 0.34, rocks: 0.02 }, forest: { near: [0.27, 0, 0], far: [0.11, 0, 0], grass: 0.3, flowers: 0.04, rocks: 0.03 },
    creek: { near: [0.17, 0.05, 0.02], far: [0.09, 0.025, 0.01], grass: 0.55, flowers: 0.12, rocks: 0.05 }, birch: { near: [0.03, 0.15, 0], far: [0.025, 0.045, 0], grass: 0.6, flowers: 0.18, rocks: 0.02 },
    park: { near: [0.01, 0.02, 0.03], far: [0.04, 0.01, 0.03], grass: 0.45, flowers: 0.1, rocks: 0.01 } };
  const keep = (S.cutSpots || []).concat(S.keepClear || []), w = { x: 0, z: 0 }, Y = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), m4 = new THREE.Matrix4(), v = new THREE.Vector3(), sc = new THREE.Vector3();
  const L = { trees: {}, grass: {}, flowers: {}, rocks: {} };
  const push = (bag, key, ci, item) => { const k = key + '|' + ci; (bag[k] || (bag[k] = [])).push(item); };
  const clearOf = (s, d) => { const dl = nearestLine(s, d), e = Math.abs(d - dl); if (Math.abs(s - creekS(d)) < 7.5) return false; if (win(s, BW0 - 4, DROP + 6, 1) > 0.5 && Math.abs(d - at(A_.DT, s)) < 7) return false;
    wpos(s, d, w); for (const k of keep) if ((w.x - k.x) ** 2 + (w.z - k.z) ** 2 < k.r * k.r) return false; return e; };
  rs = 777;
  const DS = []; for (let d = -200; d <= 200; d += 3) DS.push(d);
  for (let s = S0 + 2; s < S1 - 2; s += 3) for (const d0 of DS) {
    const d = d0 + (rnd() - 0.5) * 2.6, ss = s + (rnd() - 0.5) * 2.6, z = ZONES[zoneAt(ss)], D = DENS[z.id], e = clearOf(ss, d); if (e === false) continue;
    const nearB = Math.abs(d - at(A_.DT, ss)) < 34, dens = nearB ? D.near : D.far, ci = Math.floor((ss - S0) / CH);
    if (e > (nearB ? 4.6 : 4)) { const roll = rnd(); let acc = 0; for (let t = 0; t < 3; t++) { acc += dens[t]; if (roll < acc) { const sp = ['pine', 'birch', 'leafy'][t], scl = (t === 0 ? 1.0 : 0.95) * (0.75 + rnd() * 0.6) * (z.id === 'meadow' && t === 0 ? 0.85 : 1);
      push(L.trees, sp + (nearB ? 'N' : 'F'), ci, [ss, d, rnd() * 6.28, scl, rnd()]); break; } } }
    // the floor: grass, flowers, rocks (only near the trail, where they are seen)
    if (Math.abs(d - at(A_.DT, ss)) < 24 && e > 2.1) {
      const ng = Math.floor(D.grass * 4 + rnd()); for (let k = 0; k < ng; k++) { const s2 = ss + (rnd() - 0.5) * 3, d2 = d + (rnd() - 0.5) * 3, e2 = Math.abs(d2 - nearestLine(s2, d2)); if (e2 > 2.0) push(L.grass, 'g', ci, [s2, d2, rnd() * 6.28, 0.8 + rnd() * 0.7, rnd()]); }
      if (rnd() < D.flowers) for (let k = 0; k < 3; k++) { const s2 = ss + (rnd() - 0.5) * 2, d2 = d + (rnd() - 0.5) * 2; if (Math.abs(d2 - nearestLine(s2, d2)) > 2.2) push(L.flowers, 'f', ci, [s2, d2, rnd() * 6.28, 0.8 + rnd() * 0.5, rnd()]); }
    }
    if (Math.abs(d - at(A_.DT, ss)) < 40 && rnd() < D.rocks * 1.5 && e > 3.2) push(L.rocks, 'r', ci, [ss, d, rnd() * 6.28, 0.35 + rnd() * 0.9, rnd()]);
  }
  // the rock garden lanes and the cliff of the waterfall
  for (let s = SC - 24; s < SC + 24; s += 1.6) { const d = -26 + (rnd() - 0.5) * 2.5; if (Math.abs(s - creekS(d)) > 3.2) push(L.rocks, 'r', Math.floor((s - S0) / CH), [s, d, rnd() * 6.28, 0.7 + rnd() * 1.1, rnd()]); }
  const flowerCols = [0xffffff, 0xffd84a, 0xb98cff, 0xff8fc4, 0x6fb4ff, 0xff6f4d].map((c) => new THREE.Color(c)), col = new THREE.Color();
  const mk = (geo, mat, items, opts) => { const im = new THREE.InstancedMesh(geo, mat, items.length);
    items.forEach(([s, d, yaw, scl, r, sink = 0], i) => { wpos(s, d, w); const y = ground(s, d); q.setFromAxisAngle(Y, yaw); sc.setScalar(scl); if (opts.squash) sc.y *= 0.6 + r * 0.5; m4.compose(v.set(w.x, y - (opts.sink || 0) * scl - sink * scl, w.z), q, sc); im.setMatrixAt(i, m4);
      if (opts.tint) { col.copy(opts.tint(r, s, d)); im.setColorAt(i, col); } });
    im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = !!opts.cast; im.receiveShadow = true; if (!opts.cast) im.userData.noCast = true; E.scene.add(im); return im; };
  const tintTree = (r) => col.setHSL(0, 0, 0.88 + r * 0.24), tintRock = (r, s) => col.set(zoneAt(s) === 3 ? 0xa89a86 : 0x9a968c).multiplyScalar(0.85 + r * 0.3);
  let tris = 0;
  for (const key in L.trees) { const [sp, ci] = key.split('|'), kind = sp.slice(0, -1), near = sp.endsWith('N'), C = S.chunks[+ci] || chunk(S0 + (+ci + 0.5) * CH), it = L.trees[key];
    if (near) { const a = mk(G[kind][0], treeMat, it, { sink: 0.15, tint: tintTree, cast: true }), b = mk(G[kind][1], treeMat, it, { sink: 0.15, tint: tintTree }); C.near.push(a); C.far.push(b); }
    else C.band.push(mk(G[kind][1], treeMat, it, { sink: 0.15, tint: tintTree }));
    tris += it.length; }
  for (const key in L.grass) { const ci = +key.split('|')[1]; (S.chunks[ci] || chunk(S0 + (ci + 0.5) * CH)).grass.push(mk(gg, grassMat, L.grass[key], { tint: (r, s) => { const [za] = zoneMix(s); return col.set(ZONES[za].grass[1]).multiplyScalar(0.85 + r * 0.35); } })); }
  for (const key in L.flowers) { const ci = +key.split('|')[1]; (S.chunks[ci] || chunk(S0 + (ci + 0.5) * CH)).grass.push(mk(fg, flowerMat, L.flowers[key], { tint: (r) => flowerCols[Math.floor(r * flowerCols.length)] })); }
  for (const key in L.rocks) { const ci = +key.split('|')[1]; (S.chunks[ci] || chunk(S0 + (ci + 0.5) * CH)).rocks.push(mk(rockG, rockMat, L.rocks[key], { sink: 0.3, squash: true, tint: tintRock, cast: true })); }
  S.treeCount = tris;
}

// ---------- the code bike (built round Foxino's riding pose: the saddle under his hips, the grips in his hands, the pedals under his feet) ----------
const WR = 0.29;   // the wheels' radius (a 24" kids' trail bike)
function ridePose(t = 0) { const p = { y: 0, tail: 0 }; for (const j of ['hips', 'spine', 'neck', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'ankleL', 'legR', 'kneeR', 'ankleR']) p[j] = [0, 0, 0];
  p.spine = [0.62, 0, 0]; p.neck = [-0.25, 0, 0]; p.head = [-0.3 + 0.02 * Math.sin(t * 2), 0, 0];
  p.armL = [-1.0, 0, 0.24]; p.armR = [-1.0, 0, -0.24]; p.elbowL = [-0.3, 0, 0]; p.elbowR = [-0.3, 0, 0]; p.legL = [-1.2, 0, 0.04]; p.legR = [-1.2, 0, -0.04]; p.kneeL = [1.4, 0, 0]; p.kneeR = [1.4, 0, 0]; return p; }
async function makeBike(E) {
  const kit = { shirt: '#ff8a1a', trim: '#7b3fd1', shorts: '#2b3a7a', socks: '#ffffff', boots: '#7b3fd1' };
  const A = await E.makeActor({ kit, gear: 'none' }); S.a = A;
  A.g.traverse((o) => { if (o.isMesh && o.parent && o.parent.isBone) o.visible = false; });   // (no winter goggles or scarf in summer)
  const fox = A.fox, B = fox.bones; A.pose(ridePose(), Infinity, 0); A.g.updateMatrixWorld(true);
  const loc = (b) => A.g.worldToLocal(b.getWorldPosition(new THREE.Vector3()));
  const hipL = loc(B.LeftUpLeg), hipR = loc(B.RightUpLeg), knL = loc(B.LeftLeg), ftL = loc(B.LeftFoot), hdL = loc(B.LeftHand), hdR = loc(B.RightHand);
  const a = hipL.distanceTo(knL), b = knL.distanceTo(ftL), Lg = a + b, H = hipL.clone().add(hipR).multiplyScalar(0.5);
  // the bike's frame round him: the bottom bracket below and a little ahead of his hips, the crank radius from his leg length
  const BBg = H.clone().add(new THREE.Vector3(0, -0.8 * Lg, 0.15 * Lg)), crank = 0.16 * Lg;
  const root = new THREE.Group(), O = new THREE.Vector3(0, WR + 0.03, 0).sub(BBg); root.add(A.g); A.g.position.copy(O);
  const T = (v) => v.clone().add(O), BB = T(BBg), Hs = T(H), HM = T(hdL.clone().add(hdR).multiplyScalar(0.5));
  const saddle = Hs.clone().add(new THREE.Vector3(0, -0.075, -0.05)), htTop = HM.clone().add(new THREE.Vector3(0, -0.07, -0.08));
  const RA = new THREE.Vector3(0, WR, BB.z - 1.55 * WR), FA = new THREE.Vector3(0, WR, Math.max(htTop.z + (htTop.y - WR) * 0.47, BB.z + crank + WR + 0.16));   // (a slack, long front: no toe overlap with the front wheel)
  const axis = FA.clone().sub(htTop).normalize(), htBot = htTop.clone().addScaledVector(axis, 0.14), stTop = BB.clone().lerp(saddle, 0.7);
  const frameC = 0x7b3fd1, accent = 0xffa21f, dark = 0x24242c, metal = 0xb9bfcc;
  const fp = [];
  const tb = (p, q, r, c) => { const [g, m] = tube(p, q, r, 8); fp.push([g, m, c]); };
  for (const sd of [-1, 1]) { tb(BB.clone().setX(sd * 0.035), RA.clone().setX(sd * 0.065), 0.016, frameC); tb(stTop.clone().setX(sd * 0.02), RA.clone().setX(sd * 0.065), 0.014, frameC); }
  tb(BB, htBot, 0.03, frameC); tb(stTop.clone().add(new THREE.Vector3(0, 0.02, 0)), htTop.clone().addScaledVector(axis, 0.03), 0.024, frameC); tb(BB, stTop, 0.026, frameC);
  tb(stTop, saddle.clone().add(new THREE.Vector3(0, -0.03, 0)), 0.016, dark);   // (the seat post)
  tb(stTop.clone().lerp(BB, 0.35), stTop.clone().lerp(RA, 0.45), 0.022, accent);   // (the rear shock)
  { const sad = new THREE.BoxGeometry(0.1, 0.045, 0.26); fp.push([sad, M4().compose(saddle, new THREE.Quaternion().setFromEuler(new THREE.Euler(0.05, 0, 0)), new THREE.Vector3(1, 1, 1)), dark]); }
  { const cg = new THREE.TorusGeometry(0.085, 0.01, 4, 18); cg.rotateY(Math.PI / 2); fp.push([cg, M4().makeTranslation(BB.x + 0.06, BB.y, BB.z), metal]); }
  const frame = new THREE.Mesh(bake(fp), S.bikeMat); frame.castShadow = true; root.add(frame);
  // the front: the head tube, the suspension fork, the stem and the handlebar turn together round the steering axis
  const front = new THREE.Group(); front.position.copy(htTop); root.add(front); const fq = [], loc2 = (v) => v.clone().sub(htTop);
  const ft = (p, q, r, c) => { const [g, m] = tube(loc2(p), loc2(q), r, 8); fq.push([g, m, c]); };
  ft(htTop.clone().addScaledVector(axis, -0.03), htBot, 0.034, frameC);
  const crown = htBot.clone().addScaledVector(axis, 0.03);
  for (const sd of [-1, 1]) { const top = crown.clone().setX(sd * 0.07), mid = top.clone().lerp(FA.clone().setX(sd * 0.07), 0.45); ft(top, mid, 0.021, metal); ft(mid.clone().addScaledVector(axis, -0.04), FA.clone().setX(sd * 0.07), 0.026, accent); }
  { const [g, m] = tube(loc2(crown.clone().setX(-0.08)), loc2(crown.clone().setX(0.08)), 0.025, 6); fq.push([g, m, frameC]); }
  const barMid = HM.clone().add(new THREE.Vector3(0, -0.01, 0)), barW = Math.max(0.5, hdL.distanceTo(hdR) + 0.16);
  ft(htTop, barMid, 0.02, dark); ft(barMid.clone().setX(-barW / 2), barMid.clone().setX(barW / 2), 0.014, dark);
  for (const h of [hdL, hdR]) { const g = T(h); ft(g.clone().setX(g.x - 0.05 * Math.sign(g.x)), g.clone().setX(g.x + 0.05 * Math.sign(g.x)), 0.021, 0x111114); }
  const fork = new THREE.Mesh(bake(fq), S.bikeMat); fork.castShadow = true; front.add(fork);
  // the wheels: tyre, rim, spokes, hub, a disc
  const wheelGeo = (() => { const wp = []; const ty = new THREE.TorusGeometry(WR - 0.034, 0.036, 8, 30); ty.rotateY(Math.PI / 2); wp.push([ty, M4(), dark]);
    const rim = new THREE.TorusGeometry(WR - 0.072, 0.011, 4, 30); rim.rotateY(Math.PI / 2); wp.push([rim, M4(), metal]);
    for (let k = 0; k < 10; k++) { const an = k / 10 * Math.PI * 2, p = new THREE.Vector3(0, Math.cos(an) * (WR - 0.075), Math.sin(an) * (WR - 0.075)), [g, m] = tube(new THREE.Vector3((k % 2 ? 1 : -1) * 0.03, 0, 0), p, 0.0035, 3); wp.push([g, m, 0xdfe3ea]); }
    const hub = new THREE.CylinderGeometry(0.03, 0.03, 0.1, 8); hub.rotateZ(Math.PI / 2); wp.push([hub, M4(), metal]);
    const disc = new THREE.CylinderGeometry(0.075, 0.075, 0.006, 14); disc.rotateZ(Math.PI / 2); wp.push([disc, M4().makeTranslation(-0.045, 0, 0), 0xcfd4dc]); return bake(wp); })();
  const wheelR = new THREE.Mesh(wheelGeo, S.bikeMat), wheelF = new THREE.Mesh(wheelGeo, S.bikeMat); wheelR.position.copy(RA); wheelF.position.copy(loc2(FA)); wheelR.castShadow = wheelF.castShadow = true; root.add(wheelR); front.add(wheelF);
  // the cranks and pedals
  const cranks = new THREE.Group(); cranks.position.copy(BB); root.add(cranks); const cp = [];
  for (const sd of [-1, 1]) { const end = new THREE.Vector3(sd * 0.095, 0, sd * crank); const [g, m] = tube(new THREE.Vector3(sd * 0.075, 0, 0), end, 0.013, 5); cp.push([g, m, 0x2d2d36]); }
  const crankMesh = new THREE.Mesh(bake(cp), S.bikeMat); crankMesh.castShadow = true; cranks.add(crankMesh);
  const pedals = [-1, 1].map((sd) => { const p = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.022, 0.085), S.pedalMat); p.castShadow = true; root.add(p); p.userData.sd = sd; return p; });
  A.g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  const bk = { root, front, wheelR, wheelF, cranks, pedals, BB, crank, RA, FA, axis, a, b, O, hip: { L: hipL, R: hipR }, wb: FA.z - RA.z, tris: 0 };
  root.traverse((o) => { if (o.isMesh && o.geometry && !o.isSkinnedMesh) bk.tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; });
  E.scene.add(root); S.bike = bk; return bk;
}
let _tc = null, _tq = null, _tq2 = null, _te = null;
const TRICKS = ['TABLETOP', 'NO-HANDER', 'SUPERMAN', '360', 'BACKFLIP', 'SUPERMAN 360'];
// a quick whoosh (filtered noise sweeping up) for the flow line's speed burst
let AC = null;
function whoosh(vol = 0.5) { if (isMuted()) return; try { const A = AC || (AC = new (window.AudioContext || window.webkitAudioContext)()); if (A.state === 'suspended') A.resume(); const n = Math.floor(A.sampleRate * 0.6), b = A.createBuffer(1, n, A.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * i / n);
  const src = A.createBufferSource(); src.buffer = b; const f = A.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = 1.3; const t = A.currentTime; f.frequency.setValueAtTime(320, t); f.frequency.exponentialRampToValueAtTime(2600, t + 0.45); const g = A.createGain(); g.gain.value = vol; src.connect(f).connect(g).connect(A.destination); src.start(t); } catch (e) {} }
// his legs on the pedals (two-bone IK in the side plane) for the crank angle th; his body stays as the riding pose
const _pv = { L: null, R: null };
function rideLegs(P, th) {
  const bk = S.bike, r = bk.crank; if (!_pv.L) { _pv.L = new THREE.Vector3(); _pv.R = new THREE.Vector3(); }
  for (const sd of [1, -1]) { const side = sd > 0 ? 'R' : 'L', tgt = _pv[side], c = Math.cos(th), s = Math.sin(th);
    // the pedal: the right arm points forward at th = 0; the left is opposite
    tgt.set(sd * 0.1, -sd * r * s, sd * r * c).add(bk.BB);
    const pd = bk.pedals[sd > 0 ? 1 : 0]; pd.position.copy(tgt);
    const hip = bk.hip[side], ax = tgt.x - bk.O.x; void ax;
    const dz = tgt.z + 0.03 - bk.O.z - hip.z, dy = tgt.y + 0.06 - bk.O.y - hip.y, a = bk.a, b = bk.b, D = Math.min(Math.hypot(dz, dy), 0.995 * (a + b));
    const phi = Math.atan2(dz, -dy), beta = Math.PI - Math.acos(cl((a * a + b * b - D * D) / (2 * a * b), -1, 1)), gam = Math.acos(cl((a * a + D * D - b * b) / (2 * a * D), -1, 1)), al = phi + gam;
    const leg = side === 'L' ? 'legL' : 'legR', knee = side === 'L' ? 'kneeL' : 'kneeR', ank = side === 'L' ? 'ankleL' : 'ankleR';
    P[leg] = [-al, 0, side === 'L' ? 0.05 : -0.05]; P[knee] = [beta, 0, 0]; P[ank] = [al - beta + 0.12, 0, 0];
  }
  return P;
}

// ---------- dust (dirt puffs on landings and in the rock garden) and mist at the waterfall ----------
function makeDust(E) {
  const Np = 220, g = new THREE.BufferGeometry(), pos = new Float32Array(Np * 3), life = new Float32Array(Np), size = new Float32Array(Np), tint = new Float32Array(Np), vel = new Float32Array(Np * 3); let next = 0;
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('life', new THREE.BufferAttribute(life, 1)); g.setAttribute('size', new THREE.BufferAttribute(size, 1)); g.setAttribute('tint', new THREE.BufferAttribute(tint, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: 'attribute float life; attribute float size; attribute float tint; varying float vL; varying float vT; void main(){ vL = life; vT = tint; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = size * (1.0 + (1.0 - life) * 2.0) * 300.0 / -mv.z; }',
    fragmentShader: 'varying float vL; varying float vT; void main(){ if (vL <= 0.0) discard; vec2 d = gl_PointCoord - .5; float a = smoothstep(.5, .05, length(d)) * vL * mix(0.55, 0.45, vT); gl_FragColor = vec4(mix(vec3(0.78, 0.64, 0.47), vec3(0.96, 0.98, 1.0), vT), a); }' });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; pts.renderOrder = 3; E.scene.add(pts);
  S.dust = { emit(p, n, vx, vy, vz, spread, sz, white = 0) { for (let k = 0; k < n; k++) { const i = next; next = (next + 1) % Np; pos[i * 3] = p.x + (Math.random() - 0.5) * 0.4; pos[i * 3 + 1] = p.y + Math.random() * 0.1; pos[i * 3 + 2] = p.z + (Math.random() - 0.5) * 0.4;
      vel[i * 3] = vx + (Math.random() - 0.5) * spread; vel[i * 3 + 1] = vy * (0.5 + Math.random()); vel[i * 3 + 2] = vz + (Math.random() - 0.5) * spread; life[i] = 1; size[i] = sz * (0.6 + Math.random() * 0.8); tint[i] = white; } },
    update(dt) { for (let i = 0; i < Np; i++) { if (life[i] <= 0) continue; life[i] -= dt * (tint[i] > 0.5 ? 0.5 : 1.1); vel[i * 3 + 1] -= (tint[i] > 0.5 ? -0.3 : 3) * dt; vel[i * 3] *= 0.97; vel[i * 3 + 2] *= 0.97; pos[i * 3] += vel[i * 3] * dt; pos[i * 3 + 1] += vel[i * 3 + 1] * dt; pos[i * 3 + 2] += vel[i * 3 + 2] * dt; }
      g.attributes.position.needsUpdate = true; g.attributes.life.needsUpdate = true; g.attributes.size.needsUpdate = true; g.attributes.tint.needsUpdate = true; } };
}

// ---------- the camera director: a few cuts on the scenery (fixed trackside cameras that follow him for ~2.5 s) ----------
function cutSpots() {
  const sp = [], w = { x: 0, z: 0 };
  const add = (id, s, d, h, sFrom, sTo, opts = {}) => { const dl = at(A_.DT, s) + d; wpos(s, dl, w); const y = Math.max(ground(s, dl), surf(s, dl)) + h; sp.push({ id, x: w.x, y, z: w.z, r: 4.5, from: sFrom, to: sTo, ...opts }); };
  add('meadow', 62, -5.5, 1.5, 34, 66, { name: 'ALPINE MEADOW' });
  add('forest', 252, 4.8, 1.7, 226, 256);
  add('jump1', JUMPS[0] + 10, 7.5, 1.4, JUMPS[0] - 4, JUMPS[0] + 30, { jump: true });
  add('jump3', JUMPS[2] + 10, -7.5, 1.4, JUMPS[2] - 4, JUMPS[2] + 30, { jump: true });
  add('falls', SC + 11, 6.5, 2.2, SC - 22, SC + 9);
  add('birch', 672, -5, 1.2, 646, 676);
  add('jump5', JUMPS[4] + 10, 7.5, 1.4, JUMPS[4] - 4, JUMPS[4] + 30, { jump: true });
  add('drop', DROP + 7, 7.5, 0.9, DROP - 16, DROP + 10, { jump: true });
  return sp;
}

// ---------- the module ----------
export default {
  id: 'mtb', blurb: 'Ride Foxino down the mountain: through the meadow, the pine forest, over the creek and the golden birch valley!',
  light: { sky: 'summer-forest', skyYaw: 0.25, skyBase: 0.2, skySpan: 1.25, sunDir: [-0.5, 0.36, 0.62], sun: 0xffd9a8, sunI: 2.7, hemiSky: 0xcfe0ff, hemiGround: 0x9a9560, hemi: 0.85, rim: 0xffc890, rimI: 0.9, exposure: 1.0,
    fog: [60, 400], fogColor: 0xf1e4bd, env: 0.55, flakes: 0, flakeA: 0 },
  bestKey: 'mtb2', bestShown: (s) => `${s} points`,
  async build(E, prog) {
    THREE = E.THREE; rs = 12345; _tc = new THREE.Vector3(); _tq = new THREE.Quaternion(); _tq2 = new THREE.Quaternion(); _te = new THREE.Euler();
    S.vcolMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, envMapIntensity: 0.35 }); S.vcolMat2 = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.75, side: THREE.DoubleSide, envMapIntensity: 0.35 });
    S.woodMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, envMapIntensity: 0.3 }); S.woodMat2 = new THREE.MeshStandardMaterial({ color: 0xb98450, roughness: 0.85, envMapIntensity: 0.3 });
    S.bikeMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.45, metalness: 0.25, envMapIntensity: 0.9 }); S.pedalMat = new THREE.MeshStandardMaterial({ color: 0x2a2a32, roughness: 0.6, metalness: 0.4 });
    buildSpine(THREE); S.cutSpots = cutSpots();
    S.keepClear = [];
    { const w = { x: 0, z: 0 }; wpos(-16, at(A_.DT, -16) - 7.5, w); S.keepClear.push({ x: w.x, z: w.z, r: 7 }); wpos(-30, at(A_.DT, -30) + 7, w); S.keepClear.push({ x: w.x, z: w.z, r: 3 }); }
    prog(10, 'Shaping the mountain…'); makeGround(E);
    prog(30, 'Raking the trail…'); makeRibbons(E);
    prog(45, 'Planting the forest…'); makeNature(E);
    prog(62, 'Building the bridges…'); deck(E, SC - 7, SC + 7, 2.7, { rails: true, posts: 2.33 }); deck(E, BW0, DROP, 2.3, { rails: false, posts: 3 }); makeCreek(E); makeSigns(E); makeForkDress(E); makeStart(E); makeFinish(E); makeDust(E);
    prog(75, 'Pumping up the tyres…'); await makeBike(E);
    E.groundAt = (x, z) => { const q = toSD(x, z, S.hintS); return Math.max(ground(q.s, q.d), Math.abs(q.d - nearestLine(q.s, q.d)) < 3 ? surf(q.s, q.d) : -1e9); };
    E.drawDist = 460;
    this.reset(E);
    window.MTB = { S, A: A_, ground, surf, toSD, lineY, wpos, feat, at };
    prog(95, 'Ready to ride!');
  },
  reset(E) { Object.assign(S, { phase: 'menu', time: 0, s: -14, v: 0, air: false, vy: 0, lane: 1, crank: 0, sus: 0, susV: 0, cut: null, shotT: 0, zone: 0, fin: false, finT: 0, lean: 0, steer: 0,
      pts: 0, qn: 0, right: 0, asking: false, qMode: null, holdAt: null, freezeAt: null, airFreeze: false, jumpPlan: null, trick: null, hop: false, dropOk: null, wob: 0, boostT: 0, slowT: 0, poseSoft: 0, glow: null, prevKind: 'main' });
    S.plan = []; S.cutsDone = new Set(); S.y = lineY(S.s, at(A_.DT, S.s)); S.hintS = S.s;
    if (S.signs) S.signs.forEach((row) => row.forEach((sg) => this.paintSign(sg, '?')));
    if (S.forkDress) S.forkDress.forEach((row) => row.forEach((d) => { d.rocks.visible = false; d.mud.visible = false; }));
    if (E.slow != null) E.slow = 1; this.place(E, 0); if (E.cine) E.cine(false); E.snapCam(); },
  menu() { S.phase = 'menu'; },
  async run(E) {
    this.reset(E); S.phase = 'start'; E.snapCam();
    E.banner('3', '', 700); await E.wait(0.8); E.banner('2', '', 700); await E.wait(0.8); E.banner('1', '', 700); await E.wait(0.8);
    E.banner('GO!', 'TAP THE RIGHT WORDS!', 1100); S.phase = 'ride'; S.shotT = 0; E.snapCam();
    // the questions in the order he meets them: 6 forks, 5 jumps, then the big drop
    const EV = [...FORKS.map((f, i) => ({ s: f - 17, kind: 'fork', i })), ...JUMPS.map((j, i) => ({ s: j - 19, kind: 'jump', i }))].sort((a, b) => a.s - b.s);
    for (const ev of EV) { await E.until(() => S.s >= ev.s); if (ev.kind === 'fork') await this.askFork(E, ev.i); else await this.askJump(E, ev.i); }
    await E.until(() => S.air && S.flight === 'drop'); await this.askDrop(E);
    await E.until(() => S.fin);
    E.banner('FINISH!', `${S.pts} points`, 2000); E.cine(true); try { E.sfx.cheer && E.sfx.cheer(); } catch (e) {}
    await E.until(() => S.v < 0.2); await E.wait(1.4); E.cine(false);
    E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `Time ${E.fmtTime(S.finT)} s` });
  },
  // the points (the Snowboard's rule): 100 for a right word, + 50 for every right word before it in a row (up to 9), + up to 40 for a quick answer
  score(E, r) { if (!r.ok || r.skipped) return 0; const streak = Math.min(9, Math.max(0, E.combo - 1)), fast = Math.round(40 * Math.max(0, 1 - (r.secs || 12) / 12)), pts = 100 + 50 * streak + fast;
    S.pts += pts; S.right++; const hb = document.getElementById('hudBig'); if (hb) { hb.classList.remove('bump'); void hb.offsetWidth; hb.classList.add('bump'); } return pts; },
  feedback(E, r) { const at = S.bike.root.position.clone().add(new THREE.Vector3(0, 1.7, 0)); if (r.skipped) return; E.juice(r, at); if (!r.ok) { try { navigator.vibrate && navigator.vibrate([40, 40, 60]); } catch (e) {} } this.score(E, r); E.send({ p: cl(S.s / FIN, 0, 1), v: `${S.pts}` }); },
  paintSign(sg, text) { const m = sg.board.material[4]; const old = m.map; m.map = signTex(text); m.emissive = m.emissive || new THREE.Color(); m.emissive.setHex(0x000000); m.emissiveMap = null; m.needsUpdate = true; if (old) old.dispose(); },
  endCut(E) { if (S.cut) { S.cut = null; E.cine(false); E.snapCam(); } },
  // a fork: he rolls to the split and waits; the words on the three signs (the right one on a random lane); the pick takes that lane
  async askFork(E, i) {
    const f = FORKS[i]; S.asking = true; S.qMode = { kind: 'fork', i, t: 0 }; S.holdAt = f - 1.6; this.endCut(E); let plan = null;
    const mk = (q) => { const perm = [0, 1, 2].sort(() => Math.random() - 0.5), laneOf = q ? q.words.map((w, k) => perm[k]) : [0, 1, 2], right = q ? laneOf[q.correct] : 1, others = [0, 1, 2].filter((l) => l !== right), bad = Math.random() < 0.5 ? ['rocks', 'mud'] : ['mud', 'rocks'], kinds = [];
      kinds[right] = 'flow'; kinds[others[0]] = bad[0]; kinds[others[1]] = bad[1]; if (q) q.words.forEach((w, k) => this.paintSign(S.signs[i][laneOf[k]], w.text)); return { laneOf, right, kinds }; };
    const r = await E.ask({ who: `FORK ${i + 1} OF ${FORKS.length}`, num: `${++S.qn}/12`, note: 'Tap the sign with the right word', size: 1.5, slow: 1, onQ: (q) => { plan = mk(q); },
      anchors: (out) => { for (let k = 0; k < 3; k++) { const b = S.signs[i][plan ? plan.laneOf[k] ?? k : k].board; b.getWorldPosition(out[k]); out[k].y += 0.8; } } });
    if (!plan) plan = mk(null); S.plan[i] = plan;
    const lane = r.skipped || r.k == null ? plan.right : plan.laneOf[r.k]; S.lane = lane;
    S.forkDress[i].forEach((d, k) => { d.rocks.visible = plan.kinds[k] === 'rocks'; d.mud.visible = plan.kinds[k] === 'mud'; });
    this.feedback(E, r);
    const sg = S.signs[i][plan.right]; sg.board.material[4].emissive.setHex(0x3cff8a); sg.board.material[4].emissiveMap = sg.board.material[4].map; sg.board.material[4].needsUpdate = true; S.glow = { m: sg.board.material[4], t: r.ok ? 1.2 : 3.2 };
    if (r.ok) { S.v = Math.max(S.v, 6.5); S.boostT = 1.8; whoosh(0.55); const p = S.bike.root.position; for (let k = 0; k < 3; k++) S.dust.emit(new THREE.Vector3(p.x, p.y + 0.6, p.z), 10, 0, 1.2, 0, 2.2, 0.09, 1); }
    else { S.v = Math.max(S.v, 3.5); E.pop(plan.kinds[lane] === 'mud' ? 'MUDDY!' : 'BUMPY!', S.bike.root.position.clone().add(new THREE.Vector3(0, 2.4, 0)), 'bad'); }
    if (!r.ok) await E.until(() => !document.body.classList.contains('asking'));   // (a wrong pick: he waits while the right word shows on its glowing sign)
    S.holdAt = null; S.asking = false; await E.wait(r.ok ? 0.5 : 0.9); S.qMode = null;
  },
  // a jump: the question on the run-in, in slow motion that waits (he holds just before the lip)
  async askJump(E, i) {
    const j = JUMPS[i]; S.asking = true; S.qMode = { kind: 'jump', i }; S.freezeAt = j - 3; this.endCut(E);
    const r = await E.ask({ who: `JUMP ${i + 1} OF ${JUMPS.length}`, num: `${++S.qn}/12`, note: 'Right word = a bigger trick!', size: 0.78, slow: 0.08, anchors: (out) => E.around(S.bike.root.position.clone().add(new THREE.Vector3(0, 1.6, 0)), out, 1.7, 1.2) });
    S.freezeAt = null; S.asking = false; S.qMode = null; E.slow = 1; this.feedback(E, r);
    S.jumpPlan = { ok: !!r.ok, idx: Math.min(TRICKS.length - 1, Math.max(0, E.combo - 1)) };
  },
  // the big drop: the question in the air, frozen at the top until answered
  async askDrop(E) {
    S.asking = true; S.qMode = { kind: 'drop' }; S.airFreeze = true; this.endCut(E);
    const r = await E.ask({ who: 'THE BIG DROP', num: `${++S.qn}/12`, note: 'Last one: land it!', size: 0.8, slow: 0.15, anchors: (out) => E.around(S.bike.root.position.clone().add(new THREE.Vector3(0, 1.4, 0)), out, 1.8, 1.3) });
    S.airFreeze = false; S.asking = false; S.qMode = null; E.slow = 1; S.dropOk = !!r.ok; this.feedback(E, r);
  },
  // how long a flight from here will last (for the tricks: they finish just before the landing)
  airtime(s, y, v, vy) { let t = 0, ss = s, yy = y, vv = vy; const w1 = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; for (let k = 0; k < 600; k++) { const dt = 1 / 120; wpos(ss, this.lineD(ss), w1); wpos(ss + 0.5, this.lineD(ss + 0.5), w2); const st = Math.max(0.5, Math.hypot(w2.x - w1.x, w2.z - w1.z) / 0.5); ss += v * dt / st; vv -= 9.8 * dt; yy += vv * dt; t += dt; if (yy <= this.rideY(ss) && vv < 0) break; } return t; },
  // the bike and Foxino at the trail position s
  place(E, rdt) {
    const bk = S.bike; if (!bk) return; const s = S.s, w = { x: 0, z: 0 }, w2 = { x: 0, z: 0 };
    const dl = this.lineD(s); wpos(s, dl, w); wpos(s + 0.6, this.lineD(s + 0.6), w2); const yaw = Math.atan2(w2.x - w.x, w2.z - w.z);
    let dy = yaw - S.yaw; while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI; S.yaw += dy * (rdt ? 1 - Math.exp(-12 * rdt) : 1);
    // the wheels' contact: the front and back wheel heights give the pitch; in the air the bike follows its flight
    const half = bk.wb / 2, sf = s + half, sb = s - half, yf = this.rideY(sf), yb = this.rideY(sb);
    const gp = Math.atan2(yf - yb, bk.wb), ap = Math.atan2(S.vy, Math.max(4, S.v)) * 0.8;
    S.pitch = S.air ? S.pitch + (ap - S.pitch) * (rdt ? 1 - Math.exp(-4 * rdt) : 1) : gp;
    const y = S.air ? S.y : (yf + yb) / 2;
    const wob = S.wob > 0 ? 0.16 * Math.sin(S.uT.value * 13) * Math.min(1, S.wob) : 0;
    bk.root.position.set(w.x, y + S.sus, w.z); bk.root.rotation.set(-S.pitch, S.yaw, S.lean + wob, 'YXZ');
    bk.root.position.x -= Math.sin(S.yaw) * (bk.RA.z + bk.FA.z) / 2; bk.root.position.z -= Math.cos(S.yaw) * (bk.RA.z + bk.FA.z) / 2;   // (the wheels' midpoint over the trail position)
    if (S.trick && S.air) { const T = S.trick, u = cl(T.t / Math.max(0.3, T.T), 0, 1), e = sstep(0.06, 0.86, u), sn = Math.sin(Math.PI * cl(u / 0.9, 0, 1)); let rx = 0, ry = 0, rz = 0;
      if (T.idx === 0) { rz = -1.0 * sn; ry = 0.35 * sn; } else if (T.idx === 1) { rx = 0.12 * sn; } else if (T.idx === 2) { rx = -0.1 * sn; } else if (T.idx === 3) { ry = 2 * Math.PI * e; } else if (T.idx === 4) { rx = -2 * Math.PI * e; } else { ry = 2 * Math.PI * e; }
      const C = _tc.set(0, 0.75, (bk.RA.z + bk.FA.z) / 2), qB = _tq.copy(bk.root.quaternion), qT = _tq2.setFromEuler(_te.set(rx, ry, rz, 'YXZ')); const a = C.clone().applyQuaternion(qB); bk.root.quaternion.multiply(qT); const b2 = C.clone().applyQuaternion(bk.root.quaternion); bk.root.position.add(a).sub(b2); }
    bk.front.quaternion.setFromAxisAngle(bk.axis, S.steer);
  },
  lineD(s) { const fw = forkW(s), dt = at(A_.DT, s); return fw > 0.0005 ? dt + (S.lane - 1) * LANE_W * fw : dt; },
  rideY(s) { if (s > BW0 && s < DROP) return lineY(s, this.lineD(s)); return lineY(s, this.lineD(s)); },
  update(E, dt, rdt) {
    if (!S.bike) return; const bk = S.bike, t = E.T; S.uT.value = t;
    // riding: the speed from the slope (faster on steep parts, pedalling on the flats); the lane's surface slows him (rocks, mud)
    if (S.phase === 'ride' || S.phase === 'done') {
      if (S.phase === 'ride' && !S.asking) S.time += dt;
      const fi = forkAt(S.s), plan = fi >= 0 ? S.plan[fi] : null;
      const kind = plan && forkW(S.s) > 0.6 ? plan.kinds[S.lane] : 'main'; S.laneKind = kind;
      if (kind !== S.prevKind && (kind === 'rocks' || kind === 'mud')) S.wob = 1.6; S.prevKind = kind;
      S.boostT = Math.max(0, S.boostT - dt); S.wob = Math.max(0, S.wob - dt);
      const g = -(this.rideY(S.s + 1.5) - this.rideY(S.s - 1.5)) / 3 - feat(S.s + 1.5) / 3 + feat(S.s - 1.5) / 3, grade = cl(at(A_.G, S.s) * 0.7 + g * 0.3, -0.1, 0.25);
      let vt = cl(8.0 + 36 * grade, 7.4, 15) * (kind === 'rocks' ? 0.62 : kind === 'mud' ? 0.58 : 1);
      if (S.boostT > 0 && kind !== 'rocks' && kind !== 'mud') vt += 4;
      if (S.phase === 'done') vt = S.s > STOP - 4 ? 0 : Math.max(0, (STOP - S.s) * 0.5);
      if (!S.air) S.v += (vt - S.v) * (1 - Math.exp(-(vt < S.v ? 1.1 : S.boostT > 0 ? 2.2 : 0.7) * dt));
      if (S.holdAt != null && !S.air) { const room = Math.max(0, S.holdAt - S.s); S.v = Math.min(S.v, Math.sqrt(2 * 4.5 * room)); }   // (a fork: he rolls to the split and waits there)
      const frozen = (S.freezeAt != null && S.s >= S.freezeAt) || (S.air && S.airFreeze && S.vy <= 0);   // (a jump's run-in and the drop's top: held until the answer)
      // advance along the spine: the line is longer than the spine where it wiggles
      const w1 = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; wpos(S.s, this.lineD(S.s), w1); wpos(S.s + 0.5, this.lineD(S.s + 0.5), w2); const stretch = Math.max(0.5, Math.hypot(w2.x - w1.x, w2.z - w1.z) / 0.5);
      const s0 = S.s; if (!frozen) S.s += S.v * dt / stretch;
      // flights: off each tabletop's lip and off the end of the boardwalk (the big drop); landing where the ground comes up to meet him
      const gy = this.rideY(S.s);
      if (!S.air) {
        let lip = null; for (const j of JUMPS) if (s0 < j + 5 && S.s >= j + 5) lip = j; const dropOff = s0 < DROP && S.s >= DROP;
        if (lip != null || dropOff) { S.air = true; S.y = this.rideY(s0); const slope = (this.rideY(s0) - this.rideY(s0 - 0.8)) / 0.8; S.vy = dropOff ? 2.6 : S.v * cl(slope, -0.2, 0.62) + 0.6; S.flight = dropOff ? 'drop' : 'jump'; S.trick = null; S.hop = false;
          if (lip != null && S.jumpPlan) { const P2 = S.jumpPlan; S.jumpPlan = null;
            if (P2.ok) { S.vy += 0.9; S.trick = { idx: P2.idx, t: 0, T: this.airtime(s0, S.y, S.v, S.vy), slowDone: false }; E.pop(`${TRICKS[P2.idx]}!`, S.bike.root.position.clone().add(new THREE.Vector3(0, 2.2, 0)), 'perfect'); }
            else { S.vy = 1.7; S.hop = true; S.v *= 0.8; } } }
        else S.y = gy;
      }
      if (S.air && !frozen) { S.vy -= 9.8 * dt; S.y += S.vy * dt; if (S.trick) { S.trick.t += dt; if (!S.trick.slowDone && S.vy <= 0) { S.trick.slowDone = true; E.slow = 0.3; S.slowT = 0.45; } }
        if (S.y <= gy && S.vy < 0) { S.air = false; const hit = Math.min(1, -S.vy / 8); S.susV -= 2.2 * hit; S.land = 0.5; S.y = gy; E.shake(0.12 + 0.25 * hit); const p = bk.root.position, at = new THREE.Vector3(p.x, gy + 0.05, p.z);
          if (S.dust) for (let k = 0; k < 2; k++) S.dust.emit(at, 14, 0, 1.4, 0, 2.4, 0.16);
          if (S.trick) { S.poseSoft = 0.35; S.trick = null; }
          if (S.hop) { S.hop = false; S.wob = 1.5; for (let k = 0; k < 3; k++) S.dust.emit(at, 12, 0, 2.4, 0, 2.6, 0.13); E.pop('WOBBLE!', p.clone().add(new THREE.Vector3(0, 2.2, 0)), 'bad'); }
          if (S.flight === 'drop') { if (S.dropOk) { E.shake(0.65); for (let k = 0; k < 5; k++) S.dust.emit(at, 16, 0, 2.2, 0, 3.4, 0.2); E.pop('STOMPED IT!', p.clone().add(new THREE.Vector3(0, 2.4, 0)), 'perfect'); try { E.sfx.cheer && E.sfx.cheer(); } catch (e) {} }
            else { S.wob = 1.8; S.v *= 0.6; E.pop('ROLL-OUT', p.clone().add(new THREE.Vector3(0, 2.4, 0)), 'good'); } S.flight = null; } } }
      // the finish line
      if (!S.fin && S.s >= FIN) { S.fin = true; S.finT = S.time; S.phase = 'done'; }
      // zones: a small call-out as he rides into each one
      const z = zoneAt(S.s); if (z !== S.zone && S.phase === 'ride') { S.zone = z; E.banner(ZONES[z].short, '', 1500); }
      // the cranks: pedalling when it is flat or he is slow; coasting with level pedals when it is steep or in the air
      const pedal = !S.air && (grade < 0.085 || S.v < vt - 0.6) && S.v > 0.3;
      if (pedal) S.crank += (S.v / WR) / 2.4 * dt; else { const tgt = Math.round(S.crank / Math.PI) * Math.PI; S.crank += (tgt - S.crank) * (1 - Math.exp(-5 * dt)); }
      // the rock garden rattles him; the mud throws up brown spray
      if (!S.air && kind === 'rocks') { S.susV += (Math.random() - 0.5) * 18 * dt * S.v; if (Math.random() < dt * 6) S.dust.emit(bk.root.position.clone().setY(gy + 0.1), 3, 0, 1, 0, 1.2, 0.1); }
      if (!S.air && kind === 'mud' && Math.random() < dt * 14) { const p = bk.root.position; S.dust.emit(new THREE.Vector3(p.x, gy + 0.15, p.z), 3, 0, 2.2, 0, 1.4, 0.09); }
      if (!S.air && kind === 'main' && S.v > 9 && Math.random() < dt * 5) { const p = bk.root.position; S.dust.emit(new THREE.Vector3(p.x - Math.sin(S.yaw) * 0.5, gy + 0.05, p.z - Math.cos(S.yaw) * 0.5), 1, 0, 0.4, 0, 0.5, 0.12); }
    } else { S.v = 0; const tgt = 0; S.crank += (tgt - S.crank) * (1 - Math.exp(-5 * rdt)); S.y = this.rideY(S.s); }
    if (S.slowT > 0) { S.slowT -= rdt; if (S.slowT <= 0 && !S.asking) E.slow = 1; }
    if (S.glow) { S.glow.t -= rdt; const g = S.glow; g.m.emissiveIntensity = 0.55 + 0.45 * Math.sin(t * 9); if (g.t <= 0) { g.m.emissive.setHex(0); g.m.emissiveMap = null; g.m.needsUpdate = true; S.glow = null; } }
    // the suspension: a spring that the rollers and landings push
    const sTarget = 0; S.susV += (-(S.sus - sTarget) * 160 - S.susV * 14) * dt; S.sus += S.susV * dt; S.sus = cl(S.sus, -0.14, 0.08);
    if (!S.air) { const y0 = this.rideY(S.s - 0.4), y1 = this.rideY(S.s), y2 = this.rideY(S.s + 0.4), curv = (y0 - 2 * y1 + y2) / 0.16; S.susV -= curv * S.v * S.v * 0.0025; }
    // lean into the berms, the bars turned a little into the turn
    { const h0 = this.headAt(S.s - 1), h1 = this.headAt(S.s + 1); let dh = h1 - h0; if (dh > Math.PI) dh -= 2 * Math.PI; if (dh < -Math.PI) dh += 2 * Math.PI; const k = dh / 2;
      const want = S.air ? 0 : -cl(Math.atan(S.v * S.v * k / 9.8), -0.42, 0.42); S.lean += (want - S.lean) * (1 - Math.exp(-6 * dt)); S.steer += (cl(k * bk.wb * 2.2, -0.3, 0.3) - S.steer) * (1 - Math.exp(-8 * dt)); }
    S.hintS = S.s; this.place(E, rdt);
    bk.wheelR.rotation.x += S.v / WR * dt; bk.wheelF.rotation.x += S.v / WR * dt; bk.cranks.rotation.x = S.crank;
    for (const p of bk.pedals) p.rotation.x = 0;
    // Foxino: the riding pose, his feet on the pedals; arms soften on landings
    const P = ridePose(t); if (S.land > 0) { S.land = Math.max(0, S.land - rdt); const k = Math.sin(S.land / 0.5 * Math.PI) * 0.25; P.spine[0] += k; P.elbowL[0] -= k; P.elbowR[0] -= k; }
    if (S.fin && S.v < 0.5) { P.armR = [-2.5 + 0.12 * Math.sin(t * 7), 0, -0.3]; P.elbowR = [-0.25, 0, 0]; }
    rideLegs(P, S.crank);
    if (S.trick && S.air) { const u = cl(S.trick.t / Math.max(0.3, S.trick.T), 0, 1), w = Math.sin(Math.PI * cl(u / 0.85, 0, 1)), id = S.trick.idx;
      if (id === 1) { P.armL = [-0.5 - 0.6 * w, 0, 0.24 + 1.35 * w]; P.armR = [-0.5 - 0.6 * w, 0, -0.24 - 1.35 * w]; P.elbowL = [-0.3 * (1 - w), 0, 0]; P.elbowR = [-0.3 * (1 - w), 0, 0]; P.head[0] -= 0.25 * w; }
      if (id === 2 || id === 5) { P.legL = [P.legL[0] * (1 - w) + 0.9 * w, 0, 0.1]; P.legR = [P.legR[0] * (1 - w) + 0.75 * w, 0, -0.1]; P.kneeL = [P.kneeL[0] * (1 - w) + 0.15 * w, 0, 0]; P.kneeR = [P.kneeR[0] * (1 - w) + 0.25 * w, 0, 0]; P.spine[0] += 0.35 * w; P.head[0] -= 0.35 * w; }
      if (id === 3 || id === 4) { P.spine[0] += 0.15; P.elbowL[0] -= 0.3; P.elbowR[0] -= 0.3; } }
    if (S.wob > 0) { const k = Math.min(1, S.wob); P.armL[2] += 0.7 * k * Math.max(0, Math.sin(t * 11)); P.armR[2] -= 0.7 * k * Math.max(0, Math.sin(t * 9 + 1)); P.head[1] += 0.3 * k * Math.sin(t * 7); }
    const soft = (S.trick && S.air) || S.poseSoft > 0 || S.wob > 0; S.poseSoft = Math.max(0, S.poseSoft - rdt); S.a.pose(P, soft ? 16 : Infinity, rdt); S.a.update();
    S.dust && S.dust.update(rdt);
    if (S.fallFoot && Math.random() < rdt * 22 && E.camera.position.distanceTo(S.fallFoot) < 140) S.dust.emit(S.fallFoot, 1, (Math.random() - 0.5) * 1.5, 0.9, (Math.random() - 0.5) * 1.5, 1.6, 0.55, 1);
    this.lod(E);
    E.hud(String(S.pts), S.phase === 'menu' || S.phase === 'start' ? 'MOUNTAIN BIKE' : `${ZONES[zoneAt(S.s)].name} · ${E.fmtTime(S.phase === 'done' ? S.finT : S.time)}`);
    E.progress(cl((S.s + 2) / (FIN + 2), 0, 1));
    this.camera(E, rdt);
  },
  headAt(s) { const w1 = { x: 0, z: 0 }, w2 = { x: 0, z: 0 }; wpos(s - 0.3, this.lineD(s - 0.3), w1); wpos(s + 0.3, this.lineD(s + 0.3), w2); return Math.atan2(w2.x - w1.x, w2.z - w1.z); },
  // what is drawn: by each 40 m chunk's distance from the camera; trees near the camera in detail, the rest as simple shapes
  lod(E) {
    const cp = E.camera.position, w = { x: 0, z: 0 }; S.lodT = (S.lodT || 0) + 1; if (S.lodT % 3 && S.lodInit) return; S.lodInit = true;
    // (the triangle guard: a view that goes over ~90k draws the far trees and hills a little nearer until it is back under; max 100k per frame)
    S.lodK = S.lodK || 1; if (E.tris > 82000) S.lodK = Math.max(0.5, S.lodK - 0.1); else if (E.tris < 70000) S.lodK = Math.min(1, S.lodK + 0.02);
    for (const C of S.chunks) { if (!C) continue; wpos(C.s, at(A_.DT, C.s), w); const d = Math.max(0, Math.hypot(w.x - cp.x, (lineY(C.s, 0) - cp.y) * 0.5, w.z - cp.z) - CH * 0.6) / S.lodK, q = /[?&]mtblod=all/.test(location.search);
      if (C.ground) for (const m of C.ground) m.visible = d < (m.userData.band === 'mid' ? 300 : 380) || q; for (const m of C.ribbon) m.visible = d < 190 || q;
      for (const m of C.near) m.visible = d < 36 || q; for (const m of C.far) m.visible = (d >= 36 && d < 260) && !q; for (const m of C.band) m.visible = d < 235 || q;
      for (const m of C.grass) m.visible = d < 56 || q; for (const m of C.rocks) m.visible = d < 170 || q; }
  },
  camera(E, rdt) {
    const bk = S.bike, P = bk.root.position.clone(), yaw = S.yaw, fw = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)), pr = innerWidth < innerHeight; S.shotT += rdt;
    let pos, look, k = 5, fov = 60;
    const test = /[?&]mtbcam=(\w+)/.exec(location.search);
    if (S.phase === 'menu' || S.phase === 'start') {   // the start: in front of him on the platform, the lift hut behind, looking back up the ramp
      const d = pr ? 1.3 : 1; pos = P.clone().addScaledVector(fw, 4.6 * d).add(new THREE.Vector3(0, 1.5 * d, 0)).add(new THREE.Vector3(fw.z, 0, -fw.x).multiplyScalar(-1.8 * d)); look = P.clone().add(new THREE.Vector3(0, 0.9, 0)).addScaledVector(fw, -1.2); k = 3; fov = 56;
    } else {
      // the director's cuts (one each, fixed trackside cameras); the rest of the time the close chase camera
      if (!S.cut && S.phase === 'ride' && !test && !S.asking && !S.qMode) for (const c of S.cutSpots) if (!S.cutsDone.has(c.id) && S.s >= c.from && S.s < c.from + 6) { S.cut = c; S.cutsDone.add(c.id); E.snapCam(); E.cine(true); break; }
      if (S.cut && (S.s > S.cut.to || (S.cut.jump && !S.air && S.s > S.cut.to - 18 && S.s > S.cut.from + 22))) { S.cut = null; E.snapCam(); E.cine(false); }
      if (S.qMode && S.qMode.kind === 'fork') { const f = FORKS[S.qMode.i], w = { x: 0, z: 0 }, pr2 = innerWidth < innerHeight, a = f - (pr2 ? 7.5 : 6.5), b = f + 10; wpos(a, at(A_.DT, a) + 1.2, w); pos = new THREE.Vector3(w.x, lineY(a, at(A_.DT, a)) + (pr2 ? 2.9 : 2.4), w.z); wpos(b, at(A_.DT, b) + 1.75, w); look = new THREE.Vector3(w.x, lineY(b, at(A_.DT, b)) + (pr2 ? 0.7 : 1.2), w.z); k = 3.2; fov = pr2 ? 68 : 60; }
      else if (S.qMode && S.qMode.kind === 'drop') { const rt = new THREE.Vector3(fw.z, 0, -fw.x); pos = P.clone().addScaledVector(rt, -4.6).addScaledVector(fw, 3.2).add(new THREE.Vector3(0, 0.6, 0)); look = P.clone().add(new THREE.Vector3(0, 1.0, 0)).addScaledVector(fw, 0.6); k = 3; fov = pr ? 62 : 54; }
      else if (S.cut) { pos = new THREE.Vector3(S.cut.x, S.cut.y, S.cut.z); look = P.clone().add(new THREE.Vector3(0, 0.8, 0)); k = 40; fov = S.cut.jump ? 50 : 54; }
      else { const back = pr ? 4.4 : 4.1, up = pr ? 2.25 : 1.9; pos = P.clone().addScaledVector(fw, -back).add(new THREE.Vector3(0, up, 0)); look = P.clone().addScaledVector(fw, pr ? 5.5 : 7).add(new THREE.Vector3(0, 0.75, 0)); k = 6; fov = pr ? 64 : 60;
        if (S.phase === 'done' && S.v < 3) { pos = P.clone().addScaledVector(fw, 4.2).add(new THREE.Vector3(0, 1.4, 0)).add(new THREE.Vector3(fw.z, 0, -fw.x).multiplyScalar(1.6)); look = P.clone().add(new THREE.Vector3(0, 0.9, 0)); k = 3; fov = 52; } }
    }
    if (test) { const m = test[1]; if (m === 'side') { pos = P.clone().add(new THREE.Vector3(fw.z, 0, -fw.x).multiplyScalar(-3.6)).add(new THREE.Vector3(0, 0.75, 0)); look = P.clone().add(new THREE.Vector3(0, 0.65, 0)); k = 40; fov = 40; }
      else if (m === 'front') { pos = P.clone().addScaledVector(fw, 3).add(new THREE.Vector3(0, 1.2, 0)); look = P.clone().add(new THREE.Vector3(0, 0.8, 0)); k = 40; fov = 48; }
      else if (m === 'high') { pos = P.clone().addScaledVector(fw, -14).add(new THREE.Vector3(0, 9, 0)); look = P.clone().addScaledVector(fw, 6); k = 40; fov = 60; } }
    // (line of sight) the camera rises over any hump of ground between it and Foxino; it never goes through a fork's sign
    if (!test && S.phase !== 'menu' && E.groundAt) { const tgt = P.clone().add(new THREE.Vector3(0, 0.9, 0)); let up = 0; for (const u of [0.2, 0.4, 0.6, 0.8]) { const x = pos.x + (tgt.x - pos.x) * u, z = pos.z + (tgt.z - pos.z) * u, y = pos.y + (tgt.y - pos.y) * u, g = E.groundAt(x, z); if (g + 0.45 > y) up = Math.max(up, (g + 0.45 - y) / (1 - u)); } pos.y += Math.min(3, up); }
    if (S.signs) { const c = E.camera.position; S.signs.forEach((row, fi) => { const gone = S.phase !== 'menu' && S.s > FORKS[fi] + 3; for (const sg of row) { const dx = sg.g.position.x - c.x, dz = sg.g.position.z - c.z; sg.g.visible = !gone && dx * dx + dz * dz > 30; } }); }   /* (a fork's signs go once he has ridden past the split: the chase camera never runs into them) */
    E.cam(pos, look, k, fov); E.focusAt = P; E.focus = P.distanceTo(E.camera.position);
  },
};
