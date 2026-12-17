// BMX (overnight 16 → 17 Dec 2026, the plan's game spec "bmx": "One long line through a city at sunset: dirt, street, bowl, rooftops and a giant
// final ramp. Answering is what makes Foxino do tricks."). Foxino pedals by himself; drag left/right to pick the line (coins). 20 jumps, the sentence
// comes ~4 s before each ramp; a right answer = the next trick of the streak ladder (tabletop, barspin, tailwhip, superman, 360, backflip, flair),
// a wrong or missed one = a plain jump, the ladder two steps lower, a wobble but never a crash.
// The jump physics (C2 brief: "work out the air time before take-off and fit the trick's speed to it"):
//  · every jump is designed from its air time T: the take-off speed (vs along the line, vy up) makes the flight reach the middle of the landing
//    ramp exactly at T, and the landing ramp's steepest point there has the flight's own slope, so the wheels meet the ramp tangentially
//  · at the lip the real flight is sampled against the ground (the true air time, whatever the speed), and the trick is fitted into it:
//    it always ends ~0.24 s before the wheels touch, also after a late answer (faster, or a smaller trick, or none)
// Grey boxes first (this file draws everything itself); the models from B2 replace the boxes as they arrive.
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { mergeGeometries } from '/penalty/lib/BufferGeometryUtils.js';
import { LOW, QL } from '/sports/perf.js?v=4';   // (Low: the -m model files, half the crowd; the particles scale with QL.fx; the engine does the rest)
import { makeFastAsk } from './fastask.js?v=2';   // (C1's shared question strip: the sentence at the top, three big word buttons at the bottom)

const G = 11.8;   // (a little more than real gravity: snappier, still floaty enough to read a trick)
const CLEAR = 0.24;   // (a trick ends this long before the wheels touch)
const ASK_SECS = 4.1, PLAY_SECS = 3.2;   // (the sentence comes ~4 s before the lip; at least 3 s of pure play between the landing and the next one)
const TRICKS = [
  { id: 'tabletop', name: 'TABLETOP', d: 1.2, pts: 100, clip: 'trick_tabletop' },   // (d: the clip's own length; read from B2's file when it loads)
  { id: 'barspin', name: 'BARSPIN', d: 1.2, pts: 150, clip: 'trick_barspin' },
  { id: 'tailwhip', name: 'TAILWHIP', d: 1.33, pts: 200, clip: 'trick_tailwhip' },
  { id: 'superman', name: 'SUPERMAN', d: 1.33, pts: 250, clip: 'trick_superman' },
  { id: 'spin360', name: '360', d: 1.2, pts: 300, clip: 'trick_360' },
  { id: 'backflip', name: 'BACKFLIP', d: 1.33, pts: 400, clip: 'trick_backflip' },
  { id: 'flair', name: 'FLAIR', d: 1.33, pts: 500, clip: 'trick_flair' },
];
const MIN_K = 0.6, MAX_K = 1.3, MUL_CAP = 5;   // (a trick may run from 1/0.6 = 1.67× faster down to 1/1.45 slower than its own pace)
// the five sections, four jumps each: v = speed (m/s), hk = kicker height, hl = landing ramp height, T = designed air time, pit = how deep the gap is
const SECTIONS = [
  { id: 'dirt', name: 'DIRT LINE', hint: 'Small jumps', dust: 0xd9a46e, ground: 0xb47a4a, ramp: 0xc98c58, side: 0x6a9a4a, base: 0, jumps: [[10.5, 1.0, 1.0, 1.2, 0.8], [10.5, 1.05, 1.0, 1.25, 0.8], [10.8, 1.1, 1.05, 1.3, 0.8], [10.8, 1.15, 1.1, 1.35, 0.8]] },
  { id: 'street', name: 'STREET PLAZA', hint: 'Pick your line', dust: 0xd8d6e0, ground: 0x8e8f99, ramp: 0xb7b9c4, side: 0xd8a35a, base: 0, jumps: [[11, 1.2, 1.1, 1.4, 0], [11, 1.2, 1.2, 1.45, 0], [11.2, 1.3, 1.2, 1.5, 0], [11.2, 1.3, 1.3, 1.55, 0]] },
  { id: 'bowl', name: 'THE BOWL', hint: 'Wall to wall', dust: 0xf0ebe0, ground: 0xc9c4b8, ramp: 0xe3ded2, side: 0x4fa8d8, base: 0, jumps: [[11.5, 1.5, 1.4, 1.6, 0.6], [11.5, 1.5, 1.5, 1.65, 0.6], [11.8, 1.6, 1.5, 1.7, 0.6], [11.8, 1.7, 1.6, 1.8, 0.6]] },
  { id: 'roofs', name: 'ROOFTOPS', hint: 'Long air!', dust: 0xcfc4d8, ground: 0x6c5f78, ramp: 0x8a7d96, side: 0xc96a4a, base: 6, jumps: [[12, 1.2, 1.0, 1.9, 9], [12, 1.3, 1.0, 2.0, 9], [12.4, 1.3, 1.1, 2.1, 9], [12.4, 1.4, 1.2, 2.2, 9]] },
  { id: 'mega', name: 'MEGA RAMP', hint: 'The biggest trick', dust: 0xffffff, ground: 0xe8e2d6, ramp: 0xffffff, side: 0xff6b4a, base: 0, jumps: [[12.8, 1.8, 1.8, 2.2, 0], [13, 2.0, 2.0, 2.4, 0], [13.2, 2.2, 2.4, 2.6, 0], [14, 4.0, 6.0, 3.1, 0]] },
];
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const ease = (t) => { t = cl(t, 0, 1); return t < 0.5 ? 2 * t * t : 1 - 2 * (1 - t) * (1 - t); };
const hh = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const BOT = (() => { const m = /[?&]bot=([a-z0-9]+)/.exec(location.search); return m ? m[1] : null; })();

const S = { s: 0, x: 0, y: 0, vx: 0, vs: 0, vy: 0, air: false, ta: 0, T: 0, pts: 0, level: 0, phase: 'menu', jumps: [], j: 0, coins: 0, input: { on: false }, trick: null, plain: false };
if (typeof window !== 'undefined') window.BMX = S;   // (tests)

// ---------- the course: 20 jumps one after another along a gently winding line ----------
// (the plan, section 2 on: "Drag left or right to pick the line: coins, rails or the bigger ramp") from the street on, every jump has a BIG LINE
// on one side: a taller kicker ending at the same lip, longer air, and its own landing built for that flight; the two blend across 1 m
const BIG_HW = 2.0, BIG_X = 5;   // (edges at ±3 and ±7: on the ground mesh's 1 m columns)
function design(v, hk, hl, T, pit, sL) {
  const vy = (hl / 2 - hk + G * T * T / 2) / T;   // (the flight reaches the landing ramp's middle, hl/2 above the base, after T)
  const slopeL = Math.abs(vy - G * T) / v, Ll = 1.5 * hl / slopeL;   // (a smoothstep ramp is steepest in its middle: 1.5·hl/Ll = the flight's slope there)
  const Lk = 2 * hk / (vy / v), sK = sL + v * T - Ll / 2;   // (the kicker: y = hk·u², its lip slope = vy/v)
  return { v, hk, hl, T, pit, vy, Lk, Ll, sL, sK, s0: sL - Lk, s1: sK + Ll, k0: sL - Lk, e1: sK + Ll };   // (k0/e1: this profile's own ends; s0/s1 grow to hold the big line too)
}
// one jump's height above the base at q (0 outside it)
function prof(p, q) {
  if (q < p.k0 || q > p.e1) return 0;
  if (q <= p.sL) { const u = (q - p.k0) / p.Lk; return p.hk * u * u; }
  const wall = 0.5;
  if (q < p.sL + wall) return p.hk + (-p.pit - p.hk) * ((q - p.sL) / wall);   // (the kicker's back)
  if (q < p.sK - wall) return -p.pit;   // (the gap: a dirt pit, the street, an alley between two roofs)
  if (q < p.sK) return -p.pit + (p.hl + p.pit) * ((q - (p.sK - wall)) / wall);   // (the landing's back wall)
  const u = (q - p.sK) / p.Ll; return p.hl * (1 - (3 * u * u - 2 * u * u * u));
}
function makeCourse() {
  const J = []; let s = 10.5 * 6;   // (the first lip: ~6 s of pedalling after GO)
  SECTIONS.forEach((sec, k) => sec.jumps.forEach(([v, hk, hl, T, pit], i) => {
    const jp = Object.assign(design(v, hk, hl, T, pit, s), { k, i, n: J.length, sec, base: sec.base });
    if (k > 0) { jp.big = design(v, hk * 1.45, hl * 1.4, T + (k === 4 && i === 3 ? 0.5 : 0.45), pit, s); jp.big.bx = (J.length % 2 ? 1 : -1) * BIG_X; jp.s0 = Math.min(jp.s0, jp.big.s0); jp.s1 = Math.max(jp.s1, jp.big.s1); }
    J.push(jp);
    s = jp.s1 + v * (PLAY_SECS + ASK_SECS) + 6;
  }));
  const L = J[J.length - 1].s1 + 70;
  // the base height: flat at each section's level, ramps between sections in the run-outs (never near a jump)
  const baseAt = (q) => { let b = SECTIONS[0].base; for (let n = 1; n < J.length; n++) { const a = J[n - 1], c = J[n]; if (a.base === c.base) continue; const m0 = a.s1 + 10, m1 = c.s0 - 14; if (q >= m1) b = c.base; else if (q > m0) b = a.base + (c.base - a.base) * sstep(m0, m1, q); else break; } return b; };
  const jumpAt = (q) => { for (const jp of J) { if (q < jp.s0 - 0.01) return null; if (q <= jp.s1 + 0.01) return jp; } return null; };
  const laneW = (jp, x) => (jp && jp.big ? 1 - sstep(BIG_HW - 0.08, BIG_HW + 0.08, Math.abs(x - jp.big.bx)) : 0);   // (1 = on the big line; a wall between, nobody rides across it: steering locks through a big jump)
  // the ground height at q along the line, x metres to the right of it
  const ground = (q, x = 0) => { const b = baseAt(q), jp = jumpAt(q); if (!jp) return b; const hN = prof(jp, q), w = laneW(jp, x); return b + hN + (w > 0 ? (prof(jp.big, q) - hN) * w : 0); };
  const slope = (q, x = 0) => (ground(q + 0.05, x) - ground(q - 0.05, x)) / 0.1;
  const lipSlope = (jp, x) => { const w = laneW(jp, x); return (jp.vy * (1 - w) + (jp.big ? jp.big.vy * w : 0)) / jp.v; };   // (the kicker's slope at its lip, × speed = the launch)
  const airOf = (jp, x) => (laneW(jp, x) > 0.5 ? jp.big : jp);
  // the line's yaw: gentle bends between the jumps, straight over each jump and its run-up
  const n = Math.ceil(L + 200), X = new Float32Array(n), Z = new Float32Array(n), YAW = new Float32Array(n);
  let x = 0, z = 0, yaw = 0;
  for (let i = 0; i < n; i++) {
    const q = i - 60; let d = 1e9; for (const jp of J) d = Math.min(d, Math.max(jp.s0 - 30 - q, q - jp.s1 - 8, 0));
    yaw += (0.006 * Math.sin(q * 0.0071) + 0.004 * Math.sin(q * 0.019 + 1.3)) * sstep(0, 25, d);
    X[i] = x; Z[i] = z; YAW[i] = yaw; x += Math.sin(yaw); z += Math.cos(yaw);
  }
  const at = (q, A) => { const u = cl(q + 60, 0, n - 1.001), i = Math.floor(u), f = u - i; return A[i] + (A[i + 1] - A[i]) * f; };
  const frame = (q, o = {}) => { o.x = at(q, X); o.z = at(q, Z); o.yaw = at(q, YAW); o.fx = Math.sin(o.yaw); o.fz = Math.cos(o.yaw); o.rx = -o.fz; o.rz = o.fx; return o; };   // (r: the rider's right)
  return { J, L, ground, slope, baseAt, frame, laneW, lipSlope, airOf, jumpAt };
}
// another rider too near the lens, or between it and him: hidden for that moment (never a wheel filling the screen)
const _c = { a: null, b: null, q: null };
function blocksView(E, p) {
  const T3 = E.THREE; if (!_c.a) { _c.a = new T3.Vector3(); _c.b = new T3.Vector3(); _c.q = new T3.Vector3(); }
  const c = E.camera.position, me = _c.a.copy(S.bike.root.position).setY(S.bike.root.position.y + 0.9), q = _c.q.copy(p).setY(p.y + 0.8);
  if (q.distanceToSquared(c) < 5 * 5) return true;
  const d = _c.b.copy(me).sub(c), L2 = d.lengthSq(), t = Math.max(0, Math.min(1, q.clone().sub(c).dot(d) / Math.max(1e-6, L2)));
  return t > 0 && t < 0.9 && q.distanceTo(c.clone().addScaledVector(d, t)) < 1.5;
}
// the real air time from a lip: the flight sampled against the ground under him (whatever the speed is today)
function airTime(C, s0, y0, vs, vy, x = 0) {
  for (let t = 0.02; t < 8; t += 1 / 240) { const y = y0 + vy * t - G * t * t / 2; if (vy - G * t < 0 && y <= C.ground(s0 + vs * t, x)) return t; }
  return 8;
}

// ---------- grey boxes ----------
function geoBuilder(THREE) {
  const P = [], Cc = [], U = [], col = new THREE.Color(), o = { uv: false, def: [0, 0] };   // (o.def: the UV of every triangle given none)
  const tri = (a, b, c, hex, uv) => { P.push(...a, ...b, ...c); col.setHex(hex); for (let k = 0; k < 3; k++) Cc.push(col.r, col.g, col.b); if (uv) { U.push(...uv); o.uv = true; } else for (let k = 0; k < 3; k++) U.push(o.def[0], o.def[1]); };
  const quad = (a, b, c, d, hex, uv) => { tri(a, b, c, hex, uv && [uv[0], uv[1], uv[2], uv[3], uv[4], uv[5]]); tri(a, c, d, hex, uv && [uv[0], uv[1], uv[4], uv[5], uv[6], uv[7]]); };
  return { P, quad, tri, o, build() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(Cc, 3)); if (o.uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.computeVertexNormals(); g.computeBoundingSphere(); return g; } };
}
// the ground's picture: one strip per section and one for the ramps, 48 m of course per repeat, drawn once at load.
// R: grain around the middle grey (x0.74..1.26), G: white paint, B: dark marks (cracks, joints, seams, ruts). The ground's shader reads the channels.
const GA = { W: 192, H: 1024, N: 6, PAD: 8, TILE: 48 }, GSTRIP = { dirt: 0, street: 1, bowl: 2, roofs: 3, mega: 4 }, GRAMP = 5;
const gu = (st, L) => (st * GA.W + GA.PAD + (cl(L, -9, 9) + 9) / 18 * (GA.W - 2 * GA.PAD)) / (GA.W * GA.N);
function groundAtlas(THREE) {
  const sc = LOW ? 0.5 : 1, W = GA.W * sc, H = GA.H * sc, PAD = GA.PAD * sc, T = GA.TILE, cv = document.createElement('canvas'); cv.width = W * GA.N; cv.height = H;
  const g = cv.getContext('2d'), kx = (W - 2 * PAD) / 18, ky = H / T; let st = 0, rs = 7;
  const rnd = () => { rs = (rs * 16807) % 2147483647; return rs / 2147483647; }, X = (L) => st * W + PAD + (L + 9) * kx, Y = (m) => H - m * ky;   // (flipY: v = 0 is the bottom row, so forward is up)
  const strip = (i, fn, inner) => { st = i; g.save(); g.beginPath(); g.rect(i * W + (inner ? PAD : 0), 0, W - (inner ? 2 * PAD : 0), H); g.clip(); fn(); g.restore(); };
  const blob = (L, m, r, style) => { g.fillStyle = style; for (const o of [-H, 0, H]) { g.beginPath(); g.ellipse(X(L), Y(m) + o, Math.max(1, r * kx), Math.max(1, r * ky), 0, 0, 6.2832); g.fill(); } };
  const dots = (n, r0, r1, v0, v1, a) => { for (let i = 0, N = Math.round(n * sc); i < N; i++) { const r = r0 + (r1 - r0) * rnd(); g.fillStyle = `rgba(${Math.round(v0 + (v1 - v0) * rnd())},0,0,${a})`; g.fillRect(X(-9.4 + 18.8 * rnd()), Y(T * rnd()), Math.max(1, r * kx), Math.max(1, r * ky)); } };
  const rect = (L0, L1, m0, m1, style) => { g.fillStyle = style; for (const o of [-H, 0, H]) g.fillRect(X(L0), Y(m1) + o, Math.max(1, (L1 - L0) * kx), Math.max(1, (m1 - m0) * ky)); };
  const path = (pts, wd, style) => { g.strokeStyle = style; g.lineWidth = wd * sc; g.lineCap = g.lineJoin = 'round'; for (const o of [-H, 0, H]) { g.beginPath(); pts.forEach(([L, m], k) => (k ? g.lineTo(X(L), Y(m) + o) : g.moveTo(X(L), Y(m) + o))); g.stroke(); } };
  const poly = (pts, style) => { g.fillStyle = style; g.beginPath(); pts.forEach(([L, m], k) => (k ? g.lineTo(X(L), Y(m)) : g.moveTo(X(L), Y(m)))); g.fill(); };
  const mott = (n, r0, r1, lo, hi, a) => { for (let i = 0; i < n; i++) blob(-9 + 18 * rnd(), T * rnd(), r0 + (r1 - r0) * rnd(), `rgba(${rnd() < 0.5 ? lo : hi},0,0,${a})`); };
  const wood = () => { for (let i = 0, N = Math.round(700 * sc); i < N; i++) { g.fillStyle = `rgba(${Math.round(90 + 80 * rnd())},0,0,0.35)`; g.fillRect(X(-9.4 + 18.8 * rnd()), Y(T * rnd()), (0.4 + 1.6 * rnd()) * kx, Math.max(1, 0.03 * ky)); } };
  const sheets = (B) => { for (let r = 0; r * 1.2 < T; r++) { rect(-9.4, 9.4, r * 1.2, r * 1.2 + 0.04, B); for (let L = -9 + (r % 2) * 1.2; L < 9; L += 2.4) { rect(L, L + 0.06, r * 1.2, r * 1.2 + 1.2, B); rect(L + 0.15, L + 0.2, r * 1.2 + 0.12, r * 1.2 + 0.16, 'rgb(0,0,190)'); } } };
  g.fillStyle = 'rgb(128,0,0)'; g.fillRect(0, 0, cv.width, H);
  // grain (R)
  strip(0, () => { mott(90, 0.6, 2.6, 70, 186, 0.4); dots(2600, 0.04, 0.12, 160, 240, 0.9); dots(1500, 0.04, 0.1, 30, 80, 0.8); });   // dirt: soft patches and pebbles
  strip(1, () => { mott(40, 0.8, 3, 96, 160, 0.3); dots(9000, 0.03, 0.06, 64, 196, 0.7); });   // asphalt: fine grit
  strip(2, () => { mott(60, 1, 3.5, 100, 156, 0.35); dots(2500, 0.03, 0.05, 104, 160, 0.5); });   // concrete: soft mottling
  strip(3, () => { mott(30, 0.8, 2.5, 100, 156, 0.3); dots(12000, 0.03, 0.07, 56, 204, 0.8); });   // roof gravel
  strip(4, wood); strip(GRAMP, wood);   // plywood: grain across the line
  // paint (G) and marks (B), added on top
  g.globalCompositeOperation = 'lighter';
  strip(0, () => { for (const [L0, k, a] of [[-0.8, 2, 80], [0.8, 3, 80], [-4.6, 1, 46], [4.6, 2, 46]]) { const pts = []; for (let m = 0; m <= T; m += 1) pts.push([L0 + 0.3 * Math.sin(m / T * 6.2832 * k + L0), m]); path(pts, 0.34 * kx / sc, `rgb(0,0,${a})`); }
    for (let i = 0; i < 7; i++) { const L0 = -6 + 12 * rnd(), k = 1 + Math.floor(rnd() * 3), ph = rnd() * 6.28, pts = []; for (let m = 0; m <= T; m += 1) pts.push([L0 + 0.5 * Math.sin(m / T * 6.2832 * k + ph), m]); path(pts, 1.2, 'rgb(0,0,60)'); } }, true);   // dirt: tyre ruts and thin tyre tracks
  strip(1, () => {   // street: edge lines, lane dashes, a double chevron, cracks, patches, a manhole
    for (const sd of [-1, 1]) { rect(sd * 8.35 - 0.1, sd * 8.35 + 0.1, -1, T + 1, 'rgb(0,228,0)'); for (let m = 0; m < T; m += 6) rect(sd * 3 - 0.08, sd * 3 + 0.08, m + 0.5, m + 3.5, 'rgb(0,214,0)');
      rect(sd > 0 ? 8.6 : -9.4, sd > 0 ? 9.4 : -8.6, -1, T + 1, 'rgb(0,96,0)'); for (let m = 0; m < T; m += 1) rect(sd > 0 ? 8.6 : -9.4, sd > 0 ? 9.4 : -8.6, m, m + 0.06, 'rgb(0,0,120)'); }
    for (const m of [21.6, 23.1]) poly([[-1.2, m], [0, m + 1.3], [1.2, m], [1.2, m + 0.55], [0, m + 1.85], [-1.2, m + 0.55]], 'rgb(0,214,0)');
    for (let i = 0; i < 4; i++) { const L = -8 + 13 * rnd(), m = T * rnd(); rect(L, L + 2.2, m, m + 3.2, 'rgb(0,0,26)'); }
    for (let i = 0; i < 12; i++) { let L = -8 + 16 * rnd(), m = T * rnd(); const pts = [[L, m]]; for (let k = 0, n = 5 + Math.floor(rnd() * 6); k < n; k++) { L += (rnd() - 0.5) * 0.8; m += 0.2 + 0.5 * rnd(); pts.push([L, m]); } path(pts, 1.3, 'rgb(0,0,150)'); }
    blob(-6, 10, 0.4, 'rgb(0,0,70)'); blob(-6, 10, 0.3, 'rgb(0,0,40)'); for (let k = -2; k <= 2; k++) rect(7.4, 8.0, 36 + k * 0.12, 36 + k * 0.12 + 0.05, 'rgb(0,0,170)'); }, true);
  strip(2, () => { for (let m = 0; m < T; m += 3) rect(-9.4, 9.4, m, m + 0.05, 'rgb(0,0,140)'); for (const L of [-6, -3, 0, 3, 6]) rect(L - 0.04, L + 0.04, -1, T + 1, 'rgb(0,0,140)');   // bowl: joints and stains
    for (let i = 0; i < 8; i++) blob(-8 + 16 * rnd(), T * rnd(), 0.5 + rnd(), 'rgb(0,0,40)'); }, true);
  strip(3, () => { for (let m = 0; m < T; m += 2.4) rect(-9.4, 9.4, m, m + 0.05, 'rgb(0,0,110)'); for (let L = -9; L < 9; L += 3) rect(L, L + 0.05, -1, T + 1, 'rgb(0,0,110)');   // roofs: panel seams, dashed safety lines
    for (const sd of [-1, 1]) for (let m = 0; m < T; m += 1.6) rect(sd * 8.3 - 0.1, sd * 8.3 + 0.1, m, m + 0.8, 'rgb(0,200,0)'); }, true);
  strip(4, () => sheets('rgb(0,0,150)'), true);   // mega deck: plywood sheets with screws
  strip(GRAMP, () => { sheets('rgb(0,0,150)'); for (const sd of [-1, 1]) { rect(sd > 0 ? 8.3 : -9.4, sd > 0 ? 9.4 : -8.3, -1, T + 1, 'rgb(0,0,90)'); rect(sd * 8.3 - 0.04, sd * 8.3 + 0.04, -1, T + 1, 'rgb(0,0,170)'); } }, true);   // ramps: sheets and dark edges
  for (let i = 0; i < 5; i++) strip(i, () => { for (const sd of [-1, 1]) { const e = i === 1 ? 8.55 : 9.4, a = X(sd * 7.4), b = X(sd * e), gr = g.createLinearGradient(a, 0, b, 0); gr.addColorStop(0, 'rgb(0,0,0)'); gr.addColorStop(1, 'rgb(0,0,78)'); g.fillStyle = gr; g.fillRect(Math.min(a, b), 0, Math.abs(b - a), H); } }, true);   // (edge darkening; the street's stops at its kerbs)
  const t = new THREE.CanvasTexture(cv); t.wrapS = THREE.ClampToEdgeWrapping; t.wrapT = THREE.RepeatWrapping; t.anisotropy = LOW ? 2 : 8; return t;
}
function groundMat(THREE) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, metalness: 0, envMapIntensity: 0.25, map: groundAtlas(THREE) });
  m.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '').replace('#include <color_fragment>', `#include <color_fragment>
    #ifdef USE_MAP
      { vec3 gx = texture2D( map, vMapUv ).rgb; diffuseColor.rgb *= ( 0.74 + 0.52 * gx.r ) * ( 1.0 - 0.55 * gx.b ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.93, 0.92, 0.88 ), 0.92 * gx.g ); }
    #endif`); };
  m.customProgramCacheKey = () => 'bmx-ground'; return m;
}
// the grey-box city's fronts: 4 bays x 4 floors of windows (3 m each), some lit at sunset (they glow a little)
function facadeMat(THREE) {
  const S = LOW ? 128 : 256, k = S / 12, mk = () => { const c = document.createElement('canvas'); c.width = c.height = S; return c; }, cv = mk(), ce = mk(), g = cv.getContext('2d'), ge = ce.getContext('2d');
  g.fillStyle = '#ffffff'; g.fillRect(0, 0, S, S); ge.fillStyle = '#000000'; ge.fillRect(0, 0, S, S);
  for (let fl = 0; fl < 4; fl++) { const yb = S - fl * 3 * k; g.fillStyle = '#e2dcd4'; g.fillRect(0, yb - 0.24 * k, S, 0.24 * k);
    for (let b = 0; b < 4; b++) { const x = (b * 3 + 0.75) * k, wW = 1.5 * k, y = yb - 2.55 * k, wH = 1.65 * k, lit = hh(fl * 4.7 + b * 1.9 + 0.3) < 0.38;
      g.fillStyle = '#bdb3a8'; g.fillRect(x - 0.12 * k, y - 0.12 * k, wW + 0.24 * k, wH + 0.34 * k);
      g.fillStyle = lit ? '#ffd28f' : '#465476'; g.fillRect(x, y, wW, wH);
      if (!lit) { g.fillStyle = 'rgba(255,255,255,0.2)'; g.beginPath(); g.moveTo(x, y + wH * 0.55); g.lineTo(x + wW * 0.5, y); g.lineTo(x + wW * 0.72, y); g.lineTo(x, y + wH * 0.85); g.fill(); }
      g.fillStyle = lit ? '#d9a868' : '#36405a'; g.fillRect(x + wW / 2 - 0.05 * k, y, 0.1 * k, wH);
      if (lit) { ge.fillStyle = '#ffcf8a'; ge.fillRect(x, y, wW, wH); } } }
  const tx = (c) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = LOW ? 2 : 4; return t; };
  return new THREE.MeshStandardMaterial({ vertexColors: true, map: tx(cv), emissive: 0xffffff, emissiveMap: tx(ce), emissiveIntensity: 0.5, roughness: 0.85, metalness: 0, envMapIntensity: 0.25 });
}
function makeBike(THREE, { frame = 0xff7a2a, rider = null } = {}) {
  const m = (c, r = 0.5, mt = 0.2) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: mt });
  const mFrame = m(frame, 0.35, 0.3), mTyre = m(0x26242c, 0.85, 0), mRim = m(0xd9dde6, 0.3, 0.8), mBar = m(0xc9ced8, 0.25, 0.85), mGrip = m(0x2c2a35, 0.9, 0);
  const bar = (a, b, r, mat) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), g = new THREE.CylinderGeometry(r, r, d.length(), 8); const o = new THREE.Mesh(g, mat); o.position.copy(A).add(B).multiplyScalar(0.5); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return o; };
  const wheel = () => { const w = new THREE.Group(); const t = new THREE.Mesh(new THREE.TorusGeometry(0.245, 0.045, 8, 22), mTyre); t.rotation.y = Math.PI / 2; w.add(t);
    const r = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.012, 4, 18), mRim); r.rotation.y = Math.PI / 2; w.add(r);
    for (let k = 0; k < 4; k++) { const sp = bar([0, -0.2, 0], [0, 0.2, 0], 0.006, mRim); sp.rotation.x = k * Math.PI / 4; w.add(sp); } return w; };
  const W = 0.27, HT = new THREE.Vector3(0, 0.66, 0.36);   // (wheel centre height; the head tube's top)
  const root = new THREE.Group(), spin = new THREE.Group(); spin.position.y = 0.5; root.add(spin);   // spin: the pivot for 360s, flips and the tabletop (about the bike's middle)
  const fpiv = new THREE.Group(); fpiv.position.set(HT.x, HT.y - 0.5, HT.z); spin.add(fpiv);   // the frame swings round the head tube (tailwhip)
  const framePart = new THREE.Group(); framePart.position.set(-HT.x, -HT.y, -HT.z); fpiv.add(framePart);   // (in bike space from here)
  const BB = [0, 0.3, -0.04], RA = [0, W, -0.5], ST = [0, 0.7, -0.16];
  framePart.add(bar(BB, [0, HT.y - 0.04, HT.z - 0.02], 0.026, mFrame), bar(ST, [0, HT.y, HT.z - 0.02], 0.024, mFrame), bar(BB, ST, 0.024, mFrame), bar(BB, RA, 0.018, mFrame), bar(ST, RA, 0.016, mFrame));
  framePart.add(bar([0, 0.72, -0.2], [0, 0.76, -0.24], 0.016, mBar));
  const seat = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.04, 0.2), mGrip); seat.position.set(0, 0.78, -0.24); framePart.add(seat);
  const rear = wheel(); rear.position.set(...RA); framePart.add(rear);
  const crank = new THREE.Group(); crank.position.set(...BB); framePart.add(crank);
  for (const sd of [-1, 1]) { const arm = bar([sd * 0.07, 0, 0], [sd * 0.07, sd * 0.15, 0], 0.014, mBar); crank.add(arm); const ped = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.02, 0.08), mGrip); ped.position.set(sd * 0.12, sd * 0.15, 0); crank.add(ped); }
  // the front: fork, wheel, stem and bars turn round the steering axis (barspin); tilted back like a real head tube
  const steer = new THREE.Group(); steer.position.set(HT.x, HT.y - 0.5, HT.z); steer.rotation.x = -0.24; spin.add(steer);
  const front = new THREE.Group(); steer.add(front);
  const FA = new THREE.Vector3(0, W - 0.5, 0.5).sub(steer.position).applyAxisAngle(new THREE.Vector3(1, 0, 0), 0.24);   // (the front axle in the steering frame)
  front.add(bar([0, 0.02, 0], [0, FA.y, FA.z], 0.02, mBar));
  const fw = wheel(); fw.position.copy(FA); front.add(fw);
  front.add(bar([0, 0, 0], [0, 0.24, -0.02], 0.02, mBar), bar([-0.3, 0.26, -0.02], [0.3, 0.26, -0.02], 0.016, mBar));
  for (const sd of [-1, 1]) front.add(bar([sd * 0.22, 0.26, -0.02], [sd * 0.31, 0.26, -0.02], 0.022, mGrip));
  const riderG = new THREE.Group(); riderG.position.y = -0.5; spin.add(riderG);   // (the rider, in bike space)
  if (rider) riderG.add(rider);
  root.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return { root, spin, fpiv, steer, front, crank, wheels: [rear, fw], riderG, BAR_Y: HT.y + 0.26, BAR_Z: HT.z + 0.04 };
}
// a rival: a grey bike with a capsule rider (until B4's riders come)
function makeRival(THREE, col) {
  const b = makeBike(THREE, { frame: col });
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.17, 0.5, 4, 8), new THREE.MeshStandardMaterial({ color: col, roughness: 0.7 })); body.position.set(0, 1.05, 0.02); body.rotation.x = 0.55;
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.15, 10, 8), new THREE.MeshStandardMaterial({ color: 0xffd7b0, roughness: 0.8 })); head.position.set(0, 1.42, 0.2);
  b.riderG.add(body, head); b.root.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.userData.noCast = true; } }); return b;
}

// ---------- the riders: B2's Foxino and B4's Rob, Bruno and Holly, each on a BMX: ride_root > trick > (Armature, bmx_bike), 20 clips ----------
// ride_root sits on the ground midway between the wheels, facing +Z; the clips drive the body, the trick pivot, the bars (barspin), the frame
// (tailwhip), the crank and pedals; the code moves and pitches the rider and turns the wheels. (A file that fails to load: a grey bike instead.)
const RIDER_K = 1.3, WR = 0.112 * RIDER_K, MOB = LOW ? '-m' : '';   // (B2: wheel radius 0.112 before the ×1.3; the Low level gets the -m files)
const ONCE = new Set(['takeoff', 'land', 'land_wobble', 'bunny_hop', 'cheer', ...TRICKS.map((t) => t.clip)]);
const GLB = new Map();
function rideGLB(file) { if (!GLB.has(file)) { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); GLB.set(file, L.loadAsync(`models/bmx/${file}${MOB}.glb?v=1`)); } return GLB.get(file); }
function cloneSkinned(src) {
  const out = src.clone(true), from = new Map(), to = new Map();
  (function par(a, b) { from.set(b, a); to.set(a, b); for (let i = 0; i < a.children.length; i++) par(a.children[i], b.children[i]); })(src, out);
  out.traverse((n) => { if (!n.isSkinnedMesh) return; const o = from.get(n); n.skeleton = o.skeleton.clone(); n.bindMatrix.copy(o.bindMatrix); n.skeleton.bones = o.skeleton.bones.map((b) => to.get(b)); n.bind(n.skeleton, n.bindMatrix); });
  return out;
}
async function makeRider(E, file, { cast = false } = {}) {
  const { THREE } = E, g = await rideGLB(file), sc = cloneSkinned(g.scene); sc.scale.setScalar(RIDER_K);
  sc.traverse((o) => { if (!o.isMesh) return; o.castShadow = cast && o.isSkinnedMesh; if (!o.castShadow) o.userData.noCast = true; o.receiveShadow = true; if (o.isSkinnedMesh) o.frustumCulled = false; const m = o.material; if (m) { m.envMapIntensity = 0.7; if (m.map) m.map.colorSpace = THREE.SRGBColorSpace; } });
  const root = new THREE.Group(); root.add(sc); E.scene.add(root);
  const n = (nm) => sc.getObjectByName(nm), mixer = new THREE.AnimationMixer(sc), acts = {};
  for (const c of g.animations) { const a = mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } acts[c.name] = a; }
  const R = { glb: true, file, root, sc, mixer, acts, cur: '', wheelF: n('wheel_front'), wheelR: n('wheel_rear'),
    // one clip at a time, cross-faded (0.06–0.2 s); the one-shot clips start from the top and hold their last frame
    play(name, fade = 0.2, speed = 1) { const a = acts[name]; if (!a) return null; a.timeScale = speed; if (name === R.cur) return a; const old = acts[R.cur]; a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play(); if (old && old !== a) a.crossFadeFrom(old, fade, false); R.cur = name; return a; },
    done() { const a = acts[R.cur]; return !a || !ONCE.has(R.cur) || a.time >= a.getClip().duration - 0.03; } };
  R.face = E.faceRig ? E.faceRig(sc) : null;   // (Foxino's face: the snowboard's rig, as in MTB; a file with no face keys gets none)
  if (R.face && R.face.ok) { const mu = mixer.update.bind(mixer); mixer.update = (dt) => { mu(dt); R.face.auto(R.cur); R.face.update(Math.min(0.1, dt)); return mixer; }; } else R.face = null;
  R.smile = (secs) => { if (R.face) R.face.smile(secs); };
  R.play('idle_start', 0); return R;
}
// a rider's clip from where it is. st: { phase, air, ta, trick {id, t0, d}, toLip (s to the next lip on the ground), landT (s since the wheels
// touched), wob, vs, want (the speed it pedals to), vx (sideways), cheer }. A trick clip is not played but SET to its place in the trick, so it
// always ends exactly when the trick must (CLEAR s before the landing), whatever the air time was.
function animRider(R, st, dt) {
  const tr = st.air && st.trick && st.ta >= st.trick.t0 && st.ta < st.trick.t0 + st.trick.d ? st.trick : null;
  if (!R.glb) { trickRig(R, tr ? tr.id : '', tr ? (st.ta - tr.t0) / tr.d : 0); R.wheels.forEach((w) => { w.rotation.x -= dt * st.vs / 0.27; }); return; }
  let name = 'pedal', fade = 0.2, speed = 1;
  if (st.phase === 'menu' || st.phase === 'start') name = 'idle_start';
  else if (st.cheer) name = 'cheer';
  else if (tr) { name = TRICKS.find((q) => q.id === tr.id).clip; fade = 0.1; speed = 0; }
  else if (st.air) { if (R.cur === 'takeoff' && !R.done()) name = 'takeoff'; else { name = 'air'; fade = R.cur.startsWith('trick_') ? 0.12 : 0.2; } }
  else if (st.landT < 0.06) { name = st.wob ? 'land_wobble' : 'land'; fade = 0.06; }
  else if ((R.cur === 'land' || R.cur === 'land_wobble') && !R.done()) name = R.cur;
  else if (st.toLip > 0 && st.toLip < 0.3) { name = 'takeoff'; fade = 0.1; }
  else if (st.toLip > 0 && st.toLip < 1.0) name = 'coast';
  else if (Math.abs(st.vx) > 2.2) name = st.vx > 0 ? 'lean_right' : 'lean_left';
  else if (st.want - st.vs > 1.2) name = 'pedal_sprint';
  else speed = cl(st.vs / 9, 0.6, 1.6);
  const a = R.play(name, fade, speed);
  if (tr && a) a.time = cl((st.ta - tr.t0) / tr.d, 0, 1) * a.getClip().duration * 0.999;
  R.mixer.update(dt);
  const w = (st.vs || 0) / WR * dt; if (R.wheelF) R.wheelF.rotation.x -= w; if (R.wheelR) R.wheelR.rotation.x -= w;
}
// the trick's rotations on the bike parts (u: 0..1 through the trick)
function trickRig(B, id, u) {
  const e = ease(u), k = Math.sin(Math.PI * cl(u, 0, 1)), T2 = Math.PI * 2;
  B.spin.rotation.set(0, 0, 0); B.fpiv.rotation.set(0, 0, 0); B.front.rotation.set(0, 0, 0); B.riderG.position.set(0, -0.5, 0);
  if (id === 'tabletop') { B.spin.rotation.set(-0.15 * k, 0.35 * k, 1.25 * k); B.riderG.position.x = -0.12 * k; }
  else if (id === 'barspin') { B.front.rotation.y = T2 * e; }
  else if (id === 'tailwhip') { B.fpiv.rotation.y = -T2 * e; B.riderG.position.y = -0.5 + 0.14 * k; }
  else if (id === 'superman') { B.spin.rotation.x = -0.18 * k; B.riderG.position.set(0, -0.5 + 0.18 * k, -0.42 * k); }
  else if (id === 'spin360') { B.spin.rotation.y = T2 * e; }
  else if (id === 'backflip') { B.spin.rotation.x = -T2 * e; }
  else if (id === 'flair') { B.spin.rotation.order = 'YXZ'; B.spin.rotation.x = -T2 * e; B.spin.rotation.y = Math.PI * 2 * ease(cl(u * 1.15 - 0.08, 0, 1)); }
}

// landing dust: soft puffs that spread low and sideways, in the ground's colour (one draw)
function makeDust(THREE, scene) {
  const N = 220, g = new THREE.BufferGeometry(), pos = new Float32Array(N * 3), col = new Float32Array(N * 3), life = new Float32Array(N), size = new Float32Array(N), vel = new Float32Array(N * 3); let next = 0;
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('life', new THREE.BufferAttribute(life, 1)); g.setAttribute('size', new THREE.BufferAttribute(size, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false,
    vertexShader: 'attribute float life; attribute float size; attribute vec3 color; varying float vL; varying vec3 vC; void main(){ vL = life; vC = color; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = size * (0.6 + (1.0 - life) * 1.8) * 300.0 / -mv.z; }',
    fragmentShader: 'varying float vL; varying vec3 vC; void main(){ if (vL <= 0.0) discard; vec2 d = gl_PointCoord - .5; float a = smoothstep(.5, .05, length(d)) * min(1.0, vL * 1.6) * 0.7; gl_FragColor = vec4(vC, a); }' });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; pts.renderOrder = 2; scene.add(pts); const c = new THREE.Color();
  return {
    emit(p, n, fr, hex, v) { c.setHex(hex); for (let k = 0; k < n; k++) { const i = next; next = (next + 1) % N; const sd = Math.random() < 0.5 ? -1 : 1, out = 0.6 + Math.random() * 2.4, fw = v * (0.15 + Math.random() * 0.35);
      pos[i * 3] = p.x + fr.rx * sd * 0.2; pos[i * 3 + 1] = p.y + 0.08; pos[i * 3 + 2] = p.z + fr.rz * sd * 0.2;
      vel[i * 3] = fr.rx * sd * out + fr.fx * fw; vel[i * 3 + 1] = 0.4 + Math.random() * 1.4; vel[i * 3 + 2] = fr.rz * sd * out + fr.fz * fw;
      const sh = 0.88 + Math.random() * 0.2; col[i * 3] = c.r * sh; col[i * 3 + 1] = c.g * sh; col[i * 3 + 2] = c.b * sh; life[i] = 1; size[i] = 0.16 + Math.random() * 0.2; } },
    update(dt) { for (let i = 0; i < N; i++) { if (life[i] <= 0) continue; life[i] -= dt * 1.1; const k = Math.exp(-dt * 2.6); vel[i * 3] *= k; vel[i * 3 + 2] *= k; vel[i * 3 + 1] = vel[i * 3 + 1] * k - dt * 0.6;
      pos[i * 3] += vel[i * 3] * dt; pos[i * 3 + 1] += vel[i * 3 + 1] * dt; pos[i * 3 + 2] += vel[i * 3 + 2] * dt; }
      g.attributes.position.needsUpdate = true; g.attributes.life.needsUpdate = true; g.attributes.size.needsUpdate = true; g.attributes.color.needsUpdate = true; },
  };
}

// ---------- the section looks: street lamps and planters, the bowl's walls, rooftop parapets, AC units and water towers; at the mega ramp
// flags, light towers, two crowd stands with a cheering crowd, the finish arch and fireworks. Merged per 120 m (culled past the draw distance)
// or instanced: a few more draws in all.
function boxQ(B, fr, lat, fw, y0, wl, wf, h, col, top = true) {
  const P = (l, f, y) => [fr.x + fr.rx * l + fr.fx * f, y, fr.z + fr.rz * l + fr.fz * f], L0 = lat - wl / 2, L1 = lat + wl / 2, F0 = fw - wf / 2, F1 = fw + wf / 2, y1 = y0 + h;
  B.quad(P(L1, F0, y0), P(L1, F1, y0), P(L1, F1, y1), P(L1, F0, y1), col); B.quad(P(L0, F1, y0), P(L0, F0, y0), P(L0, F0, y1), P(L0, F1, y1), col);
  B.quad(P(L1, F1, y0), P(L0, F1, y0), P(L0, F1, y1), P(L1, F1, y1), col); B.quad(P(L0, F0, y0), P(L1, F0, y0), P(L1, F0, y1), P(L0, F0, y1), col);
  if (top) B.quad(P(L0, F0, y1), P(L1, F0, y1), P(L1, F1, y1), P(L0, F1, y1), col);
}
function cylQ(B, x, y0, z, r, h, n, col, r2 = r) {
  for (let k = 0; k < n; k++) { const a0 = k / n * Math.PI * 2, a1 = (k + 1) / n * Math.PI * 2, p = (a, rr, y) => [x + Math.cos(a) * rr, y, z + Math.sin(a) * rr];
    B.quad(p(a1, r, y0), p(a0, r, y0), p(a0, r2, y0 + h), p(a1, r2, y0 + h), col); if (r2 > 0.001) B.tri([x, y0 + h, z], p(a1, r2, y0 + h), p(a0, r2, y0 + h), col); }
}
// ---------- B2's world kit (bmx-world.glb, night/b2-bmx-models 80e6822): 34 pieces, each at the origin, metres, +Y up, front +Z. Loaded once;
// placed pieces are merged per 120 m of course (culled past the draw distance like the rest); lamp glass glows; skyline strips stand far out.
const KIT = { parts: null, segs: new Map(), lamps: [], far: [], cull: [] };   // (cull: [mesh, metres]: drawn only that close, x the graphics level's draw distance)
function kitLoad(E) {
  const { THREE } = E, L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder);
  return L.loadAsync('models/bmx/bmx-world.glb?v=1').then((gl) => {
    const parts = {}, inv = new THREE.Matrix4(), M = new THREE.Matrix4();
    const plain = (geo, m) => {   // (gltfpack's quantised attributes to plain floats, the node's dequantising transform baked in)
      const pa = geo.attributes.position, na = geo.attributes.normal, ca = geo.attributes.color, n = pa.count, P = new Float32Array(n * 3), N = new Float32Array(n * 3), Cc = new Float32Array(n * 3).fill(1);
      for (let i = 0; i < n; i++) { const j = i * 3; P[j] = pa.getX(i); P[j + 1] = pa.getY(i); P[j + 2] = pa.getZ(i); if (na) { N[j] = na.getX(i); N[j + 1] = na.getY(i); N[j + 2] = na.getZ(i); } if (ca) { Cc[j] = ca.getX(i); Cc[j + 1] = ca.getY(i); Cc[j + 2] = ca.getZ(i); } }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(Cc, 3));
      g.setIndex(geo.index ? Array.from(geo.index.array) : [...Array(n).keys()]); g.applyMatrix4(m); if (!na) g.computeVertexNormals(); return g; };
    const mg = (a) => { if (!a.length) return null; const g = a.length === 1 ? a[0] : mergeGeometries(a); g.computeBoundingSphere(); return g; };
    for (const root of gl.scene.children) { root.updateMatrixWorld(true); inv.copy(root.matrixWorld).invert(); const w = [], lamp = [], sub = {};
      root.traverse((o) => { if (!o.isMesh) return; M.multiplyMatrices(inv, o.matrixWorld); const g = plain(o.geometry, M); let k = null; for (let q = o; q && q !== root; q = q.parent) if (/^crowd_[ab]$/.test(q.name)) k = q.name;
        if (k) (sub[k] = sub[k] || []).push(g); else (o.material && o.material.name === 'Lamp' ? lamp : w).push(g); });
      parts[root.name] = { world: mg(w), lamp: mg(lamp), sub: Object.fromEntries(Object.entries(sub).map(([k, v]) => [k, mg(v)])) }; }
    KIT.parts = parts; return parts; });
}
// put a piece at world x,y,z turned by yaw (scale sx, sy, sz); q = course distance, for the 120 m merge (far: its own mesh, never distance-culled)
function kitPut(THREE, q, name, x, y, z, yaw, sx = 1, sy = sx, sz = sx, far = false, kind = 'p') {
  const p = KIT.parts && KIT.parts[name]; if (!p || !p.world) return false;
  const m = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw), new THREE.Vector3(sx, sy, sz));
  if (far) KIT.far.push([p.world, m]); else { const k = Math.floor(q / (kind === 'b' ? 120 : 60)) + kind; if (!KIT.segs.has(k)) KIT.segs.set(k, []); KIT.segs.get(k).push([p.world, m]); }   // (props per 60 m, buildings per 120 m)
  if (p.lamp) KIT.lamps.push([p.lamp, m]); return true;
}
// on the course: at distance q, lat metres to his right; the piece's front (+Z) faces the line, or with across its X runs across the line
function kitAt(THREE, C, q, lat, name, { y = null, across = false, s = 1, sx = s, sy = s, turn = 0, far = false, kind = 'p' } = {}) {
  const fr = C.frame(q, {}), sd = lat >= 0 ? 1 : -1;
  return kitPut(THREE, q, name, fr.x + fr.rx * lat, y == null ? C.baseAt(q) : y, fr.z + fr.rz * lat, fr.yaw + (across ? 0 : sd * Math.PI / 2) + turn, sx, sy, s, far, kind);
}
function kitCull(E) {   // (the kit's own distance culling, every frame: a few dozen distance checks)
  if (!KIT.cull.length) return; const cp = E.camera.position, v = KIT._v || (KIT._v = new E.THREE.Vector3()), kd = QL.dist || 1;
  for (const [me, d] of KIT.cull) { const bs = me.geometry.boundingSphere; me.visible = v.copy(bs.center).applyMatrix4(me.matrixWorld).distanceTo(cp) - bs.radius < d * kd; }
}
function kitFlush(E, mat) {
  const { THREE } = E, add = (list, m2, cull) => { const g = mergeGeometries(list.map(([g0, m]) => g0.clone().applyMatrix4(m))); if (!g) return; g.computeBoundingSphere(); const me = new THREE.Mesh(g, m2); me.receiveShadow = m2 === mat; me.userData.noCast = true; E.scene.add(me); if (cull) KIT.cull.push([me, cull]); };
  for (const [k, list] of KIT.segs) add(list, mat, String(k).endsWith('b') ? 160 : 130);   // (buildings drawn to 160 m, props to 130 m: the plan's 14k city + 8k props on screen; no kit buildings at the mega ramp, where the finish shot looks back)
  for (const it of KIT.far) add([it], mat, 300);   // (skyline strips: one mesh each, so the view culls them; none past the fog's 300 m)
  if (KIT.lamps.length) add(KIT.lamps, new THREE.MeshBasicMaterial({ color: 0xffe6b0 }), false);
  KIT.segs.clear(); KIT.lamps.length = 0; KIT.far.length = 0;
}
// a piece as its own object (the crowd stand: its crowd_a and crowd_b bob in turn)
function kitObj(E, mat, name) {
  const p = KIT.parts && KIT.parts[name]; if (!p) return null; const g = new E.THREE.Group(), sub = {};
  const add = (geo) => { const m = new E.THREE.Mesh(geo, mat); m.userData.noCast = true; g.add(m); KIT.cull.push([m, 150]); return m; };
  add(p.world); for (const [k, v] of Object.entries(p.sub)) if (v) sub[k] = add(v); g.userData.sub = sub; return g;
}

function buildLooks(E, C, mat) {
  const { THREE } = E, segs = new Map(), seg = (q) => { const k = Math.floor(q / 120); if (!segs.has(k)) segs.set(k, geoBuilder(THREE)); return segs.get(k); };
  const range = (id) => { const js = C.J.filter((jp) => jp.sec.id === id); return [js[0].s0 - 30, js[js.length - 1].s1 + 30]; };
  const nearJump = (q, m = 3) => C.J.some((jp) => q > jp.s0 - m && q < jp.s1 + m), fr = {};
  const heads = [];   // (lamp heads, light-tower lamps: one instanced glow)
  // the street plaza (and the mega ramp's run-up): lamp posts both sides, planters between
  for (const id of ['street', 'mega']) { const [a, b] = range(id);
    for (let q = a; q < b; q += 16) { if (nearJump(q, 4)) continue; C.frame(q, fr); const B = seg(q);
      for (const sd of [-1, 1]) { if (KIT.parts) { if ((Math.round(q / 16) + (sd > 0 ? 1 : 0)) % 2 === 0) kitAt(THREE, C, q, sd * 9.05, 'lamp_post', { y: C.ground(q, sd * 8.8) }); continue; }
        const lat = sd * 8.8, y = C.ground(q, lat); boxQ(B, fr, lat, 0, y, 0.16, 0.16, 4.3, 0x3a3848); boxQ(B, fr, sd * 8.35, 0, y + 4.2, 0.9, 0.12, 0.1, 0x3a3848); heads.push({ fr: { ...fr }, lat: sd * 7.95, y: y + 4.05, s: 1 });
        if (id === 'street' && !nearJump(q + 8, 4)) { const C2 = {}; C.frame(q + 8, C2); const y2 = C.ground(q + 8, sd * 8.4); boxQ(B, C2, sd * 8.4, 0, y2, 1.1, 1.1, 0.55, 0xb9b3c4); boxQ(B, C2, sd * 8.4, 0, y2 + 0.55, 0.8, 0.8, 0.45, 0x4f9a52); } } } }
  if (KIT.parts) { const [a, b] = range('street');
    for (let q = a + 12, k = 0; q < b; q += 23, k++) { if (nearJump(q, 6)) continue; const sd = k % 2 ? 1 : -1, pick = k % 5;
      if (pick === 0) kitAt(THREE, C, q, sd * 12.4, k % 10 === 0 ? 'food_truck_a' : 'food_truck_b');
      else if (pick === 1) kitAt(THREE, C, q, sd * 8.75, 'bench', { y: C.ground(q, sd * 8.75) });
      else if (pick === 2) kitAt(THREE, C, q, sd * 8.0, 'planter_tree', { y: C.ground(q, sd * 8.0) });
      else if (pick === 3) { for (let c = 0; c < 3; c++) kitAt(THREE, C, q + c * 1.4, sd * (8.2 + 0.25 * c), 'traffic_cone', { y: C.ground(q + c * 1.4, sd * 8.2) }); }
      else kitAt(THREE, C, q, sd * 8.6, 'street_rail', { y: C.ground(q, sd * 8.6) }); } }
  // the dirt line (kit only): bunting across the line between the jumps, hay bales by the landings
  if (KIT.parts) { const [a, b] = range('dirt');
    for (let q = a + 26; q < b; q += 38) if (!nearJump(q, 7)) kitAt(THREE, C, q, 0, 'bunting', { across: true, sx: 1.95, y: C.baseAt(q) });
    for (const jp of C.J.filter((x) => x.sec.id === 'dirt')) for (const sd of [-1, 1]) kitAt(THREE, C, jp.s1 + 2, sd * 8.6, 'hay_bale', { y: C.ground(jp.s1 + 2, sd * 8.6), turn: 0.3 * sd }); }
  // the bowl: concrete quarter-pipes both sides (2.4 m transition, blue tile under the coping, a deck), the whole section long
  { const [a, b] = range('bowl'), R = 2.4, N = 4;
    for (let q = a; q < b; q += 2) { C.frame(q, fr); const f2 = {}; C.frame(q + 2, f2); const B = seg(q), y0 = C.baseAt(q), y1 = C.baseAt(q + 2);
      const P = (F, l, y) => [F.x + F.rx * l, y, F.z + F.rz * l];
      for (const sd of [-1, 1]) {
        const pts = []; for (let i = 0; i <= N; i++) { const th = i / N * Math.PI / 2; pts.push([sd * (9 + R * Math.sin(th)), R * (1 - Math.cos(th))]); }
        pts.push([sd * (9 + R + 1.8), R]);
        for (let i = 0; i < pts.length - 1; i++) { const [la, ha] = sd > 0 ? pts[i] : pts[i + 1], [lb, hb] = sd > 0 ? pts[i + 1] : pts[i], col = i === N - 1 ? 0x3fa0d8 : i === N ? 0xd9d4c8 : 0xc4bfb3;
          B.quad(P(fr, la, y0 + ha), P(fr, lb, y0 + hb), P(f2, lb, y1 + hb), P(f2, la, y1 + ha), col); }
        const lc = sd * (9 + R); boxQ(B, fr, lc + sd * 0.06, 1, y0 + R - 0.02, 0.14, 2.02, 0.12, 0xe8ecf2, true);   // (the coping)
        const lo = sd * (9 + R + 1.8); if (sd > 0) B.quad(P(fr, lo, y0 - 3), P(f2, lo, y1 - 3), P(f2, lo, y1 + R), P(fr, lo, y0 + R), 0xa8a296); else B.quad(P(f2, lo, y1 - 3), P(fr, lo, y0 - 3), P(fr, lo, y0 + R), P(f2, lo, y1 + R), 0xa8a296);
      } } }
  // the rooftops: parapets along both edges (open over the gaps), AC units and vents, a water tower now and then
  { const [a, b] = range('roofs');
    for (let q = a; q < b; q += 4) { if (nearJump(q, 1)) continue; C.frame(q + 2, fr); const B = seg(q); for (const sd of [-1, 1]) boxQ(B, fr, sd * 8.85, 0, C.baseAt(q), 0.3, 4.02, 0.55, 0xa8889a); }
    for (let q = a + 8, k = 0; q < b; q += 21, k++) { if (nearJump(q, 3)) continue; C.frame(q, fr); const B = seg(q), sd = k % 2 ? 1 : -1, y = C.baseAt(q);
      if (KIT.parts) { if (k % 5 === 2) kitAt(THREE, C, q, sd * 8.05, 'water_tower', { y, s: 0.6 }); else { kitAt(THREE, C, q, sd * 8.0, 'roof_ac', { y }); kitAt(THREE, C, q + 3.5, sd * 8.25, k % 2 ? 'roof_vent' : 'roof_dish', { y: C.baseAt(q + 3.5) }); } continue; }
      if (k % 5 === 2) { const lat = sd * 8.2, cx = fr.x + fr.rx * lat, cz = fr.z + fr.rz * lat; for (const [u, v] of [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]]) boxQ(B, fr, lat + u, v, y, 0.12, 0.12, 2.2, 0x5a4a50);
        cylQ(B, cx, y + 2.2, cz, 0.78, 1.5, 8, 0x9a6a4a); cylQ(B, cx, y + 3.7, cz, 0.82, 0.6, 8, 0x6a4a42, 0); }
      else { boxQ(B, fr, sd * 8.0, 0, y, 1.3, 1.1, 0.95, 0xc8c4cc); boxQ(B, fr, sd * 8.0, 0.2, y + 0.95, 0.7, 0.5, 0.18, 0x8a8690); boxQ(B, fr, sd * 8.2, 3.5, y, 0.4, 0.4, 0.7, 0xb0aab6); } } }
  // the mega ramp: flags, four light towers, two stands with the crowd, the finish arch
  { const [a, b] = range('mega'), cols = [0xff4a6a, 0xffd84a, 0x4ac8ff, 0x7ae05a];
    for (let q = a, k = 0; q < b; q += 20, k++) { if (nearJump(q, 2)) continue; C.frame(q, fr); const B = seg(q);
      for (const sd of [-1, 1]) { if (KIT.parts && kitAt(THREE, C, q, sd * 9.1, 'flag_pole', { y: C.ground(q, sd * 8.95) })) continue;
        const lat = sd * 8.95, y = C.ground(q, lat), P = (l, fw, yy) => [fr.x + fr.rx * l + fr.fx * fw, yy, fr.z + fr.rz * l + fr.fz * fw], c = cols[(k + (sd > 0 ? 1 : 0)) % 4];
        boxQ(B, fr, lat, 0, y, 0.1, 0.1, 5.2, 0xe8e8f0); const t0 = P(lat, 0, y + 5.1), t1 = P(lat, 0, y + 3.9), t2 = P(lat, 1.6, y + 4.5); B.tri(t0, t1, t2, c); B.tri(t0, t2, t1, c); } }
    const last = C.J[C.J.length - 1], s0 = last.s1 + 4, s1 = C.L - 2;   // (the stands line the finish straight, where the finish shot looks at them: ~330 people, ~6.6k triangles)
    for (const [q, sd] of [[s0 + 10, -1], [s0 + 10, 1], [s1 - 5, -1], [s1 - 5, 1]]) { C.frame(q, fr); const B = seg(q), y = C.baseAt(q), lat = sd * 22; if (KIT.parts && kitAt(THREE, C, q, lat, 'light_tower', { y })) continue; boxQ(B, fr, lat, 0, y, 0.6, 0.6, 15, 0x5a5868); boxQ(B, fr, lat - sd * 0.5, 0, y + 15, 2.6, 0.5, 1.1, 0x3a3848); heads.push({ fr: { ...fr }, lat: lat - sd * 0.5, y: y + 15.25, s: 4.2, f: 0.28 }); }
    // the stands: three tiers each side, the crowd on them (instanced: one body + one head per person)
    const spots = [];
    for (let q = s0; q < s1; q += 2) { C.frame(q, fr); const f2 = {}; C.frame(q + 2, f2); const B = seg(q), y = C.baseAt(q), P = (F, l, yy) => [F.x + F.rx * l, yy, F.z + F.rz * l];
      for (const sd of [-1, 1]) for (let t = 0; t < 3; t++) { const l0 = sd * (12.5 + t * 1.7), l1 = sd * (12.5 + (t + 1) * 1.7), h = 0.7 + t * 0.75, c = t % 2 ? 0x4fb0c8 : 0x66c4d8;
        const [la, lb] = sd > 0 ? [l0, l1] : [l1, l0]; B.quad(P(fr, la, y + h), P(fr, lb, y + h), P(f2, lb, y + h), P(f2, la, y + h), c);
        const ln = sd * (12.5 + t * 1.7); if (sd > 0) B.quad(P(f2, ln, y + h - 0.75), P(fr, ln, y + h - 0.75), P(fr, ln, y + h), P(f2, ln, y + h), 0xeae4d8); else B.quad(P(fr, ln, y + h - 0.75), P(f2, ln, y + h - 0.75), P(f2, ln, y + h), P(fr, ln, y + h), 0xeae4d8);
        for (let m = 0; m < 2; m++) { const qq = q + 0.5 + m, ff = {}; C.frame(qq, ff); if (hh(qq * 3.3 + t + sd) < (LOW ? 0.55 : 0.2)) continue; const ll = sd * (12.5 + t * 1.7 + 0.85 + (hh(qq + t) - 0.5) * 0.4); spots.push({ x: ff.x + ff.rx * ll, y: y + h, z: ff.z + ff.rz * ll, yaw: ff.yaw + (sd > 0 ? Math.PI / 2 : -Math.PI / 2), k: spots.length }); } } }
    S.crowd = makeCrowd(THREE, E.scene, spots, s0);
    // the finish arch at the line (checkered beam, no words)
    if (KIT.parts && kitAt(THREE, C, C.L - 30, 0, 'arch_inflatable', { across: true, s: 1.55 })) { /* (the inflatable arch: 21 m span, over the whole line) */ }
    else { const q = C.L - 30; C.frame(q, fr); const B = seg(q), y = C.baseAt(q); for (const sd of [-1, 1]) boxQ(B, fr, sd * 9.6, 0, y, 1, 1, 6.2, 0xf2f0f6); for (let k = 0; k < 10; k++) boxQ(B, fr, -9.6 + 1.92 * k + 0.96, 0, y + 6.2, 1.92, 1, 1.2, k % 2 ? 0x2a2838 : 0xf2f0f6); } }
  S.kitStands = [];
  if (KIT.parts) { kitAt(THREE, C, 52, 0, 'arch_inflatable', { across: true, s: 1.55 });   // (52 m out: the whole arch frames the line in the menu shot)
    for (const sd of [-1, 1]) { const g = kitObj(E, mat, 'crowd_stand'); if (!g) break; const f0 = C.frame(40, {}); g.position.set(f0.x + f0.rx * sd * 14.2, C.baseAt(40), f0.z + f0.rz * sd * 14.2); g.rotation.y = f0.yaw + sd * Math.PI / 2; E.scene.add(g); S.kitStands.push(g); }
    for (let q = 0, k = 0; q < C.L; q += 240, k++) for (const sd of [-1, 1]) kitAt(THREE, C, q + (sd > 0 ? 120 : 0), sd * (175 + 45 * hh(k * 2 + sd)), (k + (sd > 0 ? 1 : 0)) % 2 ? 'skyline_a' : 'skyline_b', { y: C.baseAt(q) - 3, far: true, turn: (hh(k + 5 * sd) - 0.5) * 0.3 });
    kitFlush(E, mat); }
  for (const B of segs.values()) { const me = new THREE.Mesh(B.build(), mat); me.receiveShadow = true; me.userData.noCast = true; E.scene.add(me); E.far(me); }
  // the glowing lamps
  if (heads.length) { const g = new THREE.BoxGeometry(0.5, 0.22, 0.5), m = new THREE.MeshBasicMaterial({ color: 0xffe2a6 }), im = new THREE.InstancedMesh(g, m, heads.length), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), SC = new THREE.Vector3();
    heads.forEach((h, i) => { const F = h.fr; V.set(F.x + F.rx * h.lat, h.y, F.z + F.rz * h.lat); Q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), F.yaw); SC.set(h.s, h.f ? 2.6 : 1, h.s); M.compose(V, Q, SC); im.setMatrixAt(i, M); });
    im.userData.noCast = true; im.computeBoundingSphere(); E.scene.add(im); }
  S.fw = makeFireworks(THREE, E.scene);
}
// the crowd: a body and a head per person (about 20 triangles), bouncing a little; a big trick makes them jump
function makeCrowd(THREE, scene, spots, sFrom) {
  const N = spots.length, shirts = [0xff5a6a, 0xffc94a, 0x4ab8ff, 0x7ad85a, 0xc77aff, 0xff9a4a, 0xf2f0f6], furs = [0xffb36a, 0xc98a5a, 0xf2e6d8, 0x8a6a5a, 0xe8c49a];
  const ni = (g) => (g.index ? g.toNonIndexed() : g), cone = (r, h, rx, rz, x, y, z) => { const g = new THREE.ConeGeometry(r, h, 3, 1, true); g.rotateX(rx); g.rotateZ(rz); g.translate(x, y, z); return ni(g); };
  const headGeo = mergeGeometries([ni(new THREE.IcosahedronGeometry(0.19, 0)), cone(0.07, 0.17, 0, -0.38, 0.12, 0.17, 0), cone(0.07, 0.17, 0, 0.38, -0.12, 0.17, 0), cone(0.075, 0.13, Math.PI / 2, 0, 0, -0.03, 0.19)], false);   // (head, two ears, a snout toward +Z)
  const body = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.15, 0.22, 0.68, 5, 1, true), new THREE.MeshStandardMaterial({ roughness: 0.8 }), N);
  const head = new THREE.InstancedMesh(headGeo || new THREE.OctahedronGeometry(0.19, 0), new THREE.MeshStandardMaterial({ roughness: 0.85, flatShading: true }), N);
  const col = new THREE.Color(), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1), up = new THREE.Vector3(0, 1, 0);
  spots.forEach((p, i) => { p.ph = hh(i * 1.31) * 6.28; p.w = 7 + hh(i * 2.7) * 4; body.setColorAt(i, col.setHex(shirts[i % shirts.length])); head.setColorAt(i, col.setHex(furs[Math.floor(hh(i * 4.1) * furs.length)])); });
  { const M0 = new THREE.Matrix4(), Q0 = new THREE.Quaternion(), V0 = new THREE.Vector3(), O = new THREE.Vector3(1, 1, 1), U = new THREE.Vector3(0, 1, 0);   // (resting matrices, so the view can cull them: bounding spheres with room for the jumps)
    spots.forEach((p, i) => { Q0.setFromAxisAngle(U, p.yaw); V0.set(p.x, p.y + 0.35, p.z); M0.compose(V0, Q0, O); body.setMatrixAt(i, M0); V0.y += 0.52; M0.compose(V0, Q0, O); head.setMatrixAt(i, M0); }); }
  for (const m of [body, head]) { m.userData.noCast = true; m.castShadow = false; m.computeBoundingSphere(); if (m.boundingSphere) m.boundingSphere.radius += 1; scene.add(m); }
  const C = { body, head, ch: 0, cheer(k) { C.ch = Math.max(C.ch, k); },
    update(t, dt, s) { const on = s > sFrom - 260; body.visible = head.visible = on; if (!on) return; C.ch = Math.max(0, C.ch - dt * 0.45);
      for (let i = 0; i < N; i++) { const p = spots[i], amp = 0.03 + 0.42 * Math.min(1, C.ch) * (0.6 + 0.4 * hh(i)), b = Math.abs(Math.sin(t * (C.ch > 0.05 ? p.w : 2) + p.ph)) * amp;
        Q.setFromAxisAngle(up, p.yaw); V.set(p.x, p.y + 0.35 + b, p.z); M.compose(V, Q, ONE); body.setMatrixAt(i, M); V.y += 0.52; M.compose(V, Q, ONE); head.setMatrixAt(i, M); }
      body.instanceMatrix.needsUpdate = true; head.instanceMatrix.needsUpdate = true; } };
  return C;
}
// fireworks: bursts of bright sparks that fall and fade (one additive draw)
function makeFireworks(THREE, scene) {
  const N = 480, g = new THREE.BufferGeometry(), pos = new Float32Array(N * 3), col = new Float32Array(N * 3), life = new Float32Array(N), vel = new Float32Array(N * 3); let next = 0;
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('life', new THREE.BufferAttribute(life, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'attribute float life; attribute vec3 color; varying float vL; varying vec3 vC; void main(){ vL = life; vC = color; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = (0.35 + 0.25 * life) * 420.0 / -mv.z; }',
    fragmentShader: 'varying float vL; varying vec3 vC; void main(){ if (vL <= 0.0) discard; float d = length(gl_PointCoord - .5); float a = smoothstep(.5, .0, d) * min(1.0, vL * 1.8); gl_FragColor = vec4(vC * a, a); }' });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; pts.renderOrder = 3; scene.add(pts); const c = new THREE.Color(), PAL = [0xff5a7a, 0xffd84a, 0x5ac8ff, 0x8aff7a, 0xd08aff, 0xffffff];
  return {
    burst(x, y, z) { c.setHex(PAL[Math.floor(Math.random() * PAL.length)]); for (let k = 0, n = Math.round(80 * (QL.fx || 1)); k < n; k++) { const i = next; next = (next + 1) % N; const u = Math.random() * 2 - 1, a = Math.random() * 6.283, r = Math.sqrt(1 - u * u), sp = 5 + Math.random() * 3;
      pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z; vel[i * 3] = r * Math.cos(a) * sp; vel[i * 3 + 1] = u * sp + 1; vel[i * 3 + 2] = r * Math.sin(a) * sp; col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; life[i] = 1; } },
    update(dt) { for (let i = 0; i < N; i++) { if (life[i] <= 0) continue; life[i] -= dt * 0.6; const k = Math.exp(-dt * 1.4); vel[i * 3] *= k; vel[i * 3 + 2] *= k; vel[i * 3 + 1] = vel[i * 3 + 1] * k - dt * 3.2;
      pos[i * 3] += vel[i * 3] * dt; pos[i * 3 + 1] += vel[i * 3 + 1] * dt; pos[i * 3 + 2] += vel[i * 3 + 2] * dt; }
      g.attributes.position.needsUpdate = true; g.attributes.life.needsUpdate = true; g.attributes.color.needsUpdate = true; },
  };
}

const CSS = `
body.bmx #combo{display:none}
#bmxLvl{position:fixed;left:50%;top:calc(80px + var(--safe-t,0px));align-items:center;transform:translateX(-50%);z-index:2;display:flex;gap:4px;pointer-events:none;transition:opacity .2s}
#bmxLvl i{width:22px;height:8px;border-radius:4px;background:rgba(255,255,255,.35);box-shadow:0 1px 0 rgba(0,0,0,.25)}#bmxLvl i.on{background:#ffd84a}#bmxLvl b{margin-left:6px;font:400 18px/1 'Lilita One',sans-serif;color:#ffd84a;text-shadow:0 2px 0 rgba(0,0,0,.35)}#bmxLvl i.next{background:#fff;animation:bmxp 0.9s infinite alternate}
@keyframes bmxp{to{opacity:.4}}
body.fa-open #bmxLvl,#bmxLvl.off{opacity:0}
`;

export default {
  id: 'bmx', blurb: 'Ride the BMX line through the city! Drag to pick your line and grab the coins. Tap the right word before each ramp: every right answer in a row unlocks a bigger trick.',
  look2: true, mood: 'city', moodSeed: 2.4,   // (the city mood: sports/mood.js, merged by the lead)
  light: { sunDir: [-0.5, 0.55, 0.65], fog: [70, 300], env: 0.5, flakes: 0 },
  bestShown: (s) => `${s} points`, bestKey: 'bmx2',   // (bmx2: the kinder scoring of 17 Dec; old bests were on the steeper scale)
  async build(E, prog) {
    const kitP = kitLoad(E).catch((e) => { console.warn('bmx world kit', e); return null; });   // (if it fails: the grey boxes stay)
    const { THREE } = E; const C = S.C = makeCourse(); document.body.classList.add('bmx');
    { const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st); }
    { const k = document.querySelector('#start .kicker'); if (k) k.textContent = 'FOXINO SPORTS'; }
    prog(10, 'Building the line…');
    // ---- the ground: a ribbon 18 m wide, cut in 60 m chunks (hidden past the draw distance); fine rows on the ramps, coarse ones between
    await kitP;
    const HW = 9, COLS = 18, mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, metalness: 0, envMapIntensity: 0.25 }), gmat = groundMat(THREE), fmat = facadeMat(THREE);
    const rows = []; { let q = -60; while (q < C.L + 120) { rows.push(q); const near = C.J.some((jp) => [jp, jp.big].some((p) => p && ((q > p.k0 - 1 && q < p.sL + 0.75) || (q > p.sK - 0.75 && q < p.e1 + 1)))); q += near ? 0.25 : 2; } }
    const secAt = (q) => { let k = 0; for (const jp of C.J) if (q >= jp.s0 - 40) k = jp.k; return SECTIONS[k]; };
    const fr = {}, fr2 = {}, CH = 60; let r0 = 0;
    for (let c0 = -60; c0 < C.L + 120; c0 += CH) {
      const B = geoBuilder(THREE), BF = geoBuilder(THREE); B.o.def = [GA.PAD / 2 / (GA.W * GA.N), 0.5]; let r1 = r0; while (r1 < rows.length - 1 && rows[r1] < c0 + CH) r1++;
      for (let r = r0; r < r1; r++) {
        const qa = rows[r], qb = rows[r + 1]; C.frame(qa, fr); C.frame(qb, fr2); const sec = secAt(qa), jx = C.jumpAt(qa) || C.jumpAt(qb), ba = C.baseAt(qa), bb = C.baseAt(qb), P = (f, lat, y) => [f.x + f.rx * lat, y, f.z + f.rz * lat];
        const H = (q, b, big) => { const jq = C.jumpAt(q); return b + (jq ? prof(big && jq.big ? jq.big : jq, q) : 0); }, hasBig = !!(jx && jx.big);
        const nA = H(qa, ba, false), nB = H(qb, bb, false), gA = hasBig ? H(qa, ba, true) : nA, gB = hasBig ? H(qb, bb, true) : nB, inBig = (x) => hasBig && Math.abs(x - jx.big.bx) < BIG_HW;
        for (let j = 0; j < COLS; j++) {
          const xa = -HW + 2 * HW * j / COLS, xb = xa + 2 * HW / COLS, big = inBig((xa + xb) / 2), ya = big ? gA : nA, yb = big ? gB : nB;
          const onRamp = Math.abs(ya - ba) > 0.05 || Math.abs(yb - bb) > 0.05;
          const c = new THREE.Color(big && onRamp ? 0xff9a4a : onRamp ? sec.ramp : sec.ground).getHex(), gs = onRamp ? GRAMP : GSTRIP[sec.id] ?? 1, u0 = gu(gs, xa), u1 = gu(gs, xb), v0 = qa / GA.TILE, v1 = qb / GA.TILE;
          B.quad(P(fr, xa, ya), P(fr, xb, ya), P(fr2, xb, yb), P(fr2, xa, yb), c, [u0, v0, u1, v0, u1, v1, u0, v1]);
        }
        if (hasBig && (Math.abs(gA - nA) > 0.01 || Math.abs(gB - nB) > 0.01)) for (const se of [-1, 1]) {   // (the big line's side walls, facing the lower side)
          const e = jx.big.bx + se * BIG_HW, la = Math.min(gA, nA), ua = Math.max(gA, nA), lb = Math.min(gB, nB), ub = Math.max(gB, nB), wc = new THREE.Color(0xff9a4a).multiplyScalar(0.62).getHex();
          if ((gA + gB > nA + nB ? se : -se) > 0) B.quad(P(fr, e, la), P(fr2, e, lb), P(fr2, e, ub), P(fr, e, ua), wc); else B.quad(P(fr2, e, lb), P(fr, e, la), P(fr, e, ua), P(fr2, e, ub), wc);
        }
        const ya = inBig(-HW + 0.5) ? gA : nA, yb = inBig(-HW + 0.5) ? gB : nB, yaR = inBig(HW - 0.5) ? gA : nA, ybR = inBig(HW - 0.5) ? gB : nB;
        // the ribbon's sides: a skirt down to the street (the rooftops stand 6 m up) and, on a ramp, its side walls
        for (const sd of [-1, 1]) { const lat = sd * HW, lo = Math.min(-0.2, C.baseAt(qa) - 9), c = new THREE.Color(sec.side).multiplyScalar(0.8).getHex(), P = (f, y) => [f.x + f.rx * lat, y, f.z + f.rz * lat];
          if (sd < 0) B.quad(P(fr, lo), P(fr, ya), P(fr2, yb), P(fr2, lo), c); else B.quad(P(fr, yaR), P(fr, lo), P(fr2, lo), P(fr2, ybR), c); }
      }
      // grey-box city: blocks either side, taller further out; trees in the dirt section, a crowd stand at the mega ramp
      for (let q = c0; q < c0 + CH; q += 9) {
        const sec = secAt(q); C.frame(q, fr);
        for (const sd of [-1, 1]) {
          const h0 = hh(q * 0.31 + sd * 7), far = (sec.id === 'mega' ? 24 : 14) + 10 * hh(q * 0.17 + sd), w = 5 + 4 * hh(q * 0.7 + sd), h = sec.id === 'dirt' ? 0 : 6 + 22 * h0 + (sec.id === 'roofs' ? 8 : 0), d = 6 + 3 * h0, lat = sd * (far + w / 2);
          const base = C.baseAt(q) - (sec.id === 'roofs' ? 6 : 0), cx = fr.x + fr.rx * lat, cz = fr.z + fr.rz * lat, a = fr.yaw;
          const pt = (u, v, y) => [cx + Math.cos(a) * u + Math.sin(a) * v, y, cz - Math.sin(a) * u + Math.cos(a) * v];
          if (h > 0 && KIT.parts && sec.id !== 'roofs' && sec.id !== 'mega' && (Math.round(q / 9) + (sd > 0 ? 1 : 0)) % 2 === 0 && hh(q * 0.53 + sd * 2.1) < 0.8 && kitAt(THREE, C, q, sd * (far + 4), h0 > 0.66 ? 'building_b' : h0 > 0.3 ? 'building_a' : 'building_c', { y: base, kind: 'b' })) continue;
          if (h === 0 && KIT.parts && kitAt(THREE, C, q, sd * (11 + 6 * h0), h0 < 0.5 ? 'tree_pine' : h0 < 0.8 ? 'tree_round' : 'bush', { y: C.baseAt(q) + 0.8, turn: h0 * 6.28, s: 0.9 + 0.4 * hh(q + sd) })) continue;
          if (h > 0) { const cc = new THREE.Color(sec.side).lerp(new THREE.Color(0xf4e6d8), 0.35 + 0.4 * hh(q + sd * 3)).getHex(), top = base + h, hw = w / 2, hd = d / 2, fv = (y) => (y - base - 3.3) / 12, ou = Math.floor(hh(q * 0.9 + sd) * 4) / 4;
            const F = (a, b, c2, d2, wd) => { const nb = Math.max(1, Math.round(wd / 3)) / 4; BF.quad(a, b, c2, d2, cc, [ou, fv(a[1]), ou + nb, fv(b[1]), ou + nb, fv(c2[1]), ou, fv(d2[1])]); };   // (whole 3 m bays of the windows picture per wall)
            F(pt(-hw, -hd, base), pt(hw, -hd, base), pt(hw, -hd, top), pt(-hw, -hd, top), w); F(pt(hw, hd, base), pt(-hw, hd, base), pt(-hw, hd, top), pt(hw, hd, top), w);
            F(pt(-hw, hd, base), pt(-hw, -hd, base), pt(-hw, -hd, top), pt(-hw, hd, top), d); F(pt(hw, -hd, base), pt(hw, hd, base), pt(hw, hd, top), pt(hw, -hd, top), d);
            B.quad(pt(-hw, -hd, top), pt(hw, -hd, top), pt(hw, hd, top), pt(-hw, hd, top), new THREE.Color(cc).multiplyScalar(0.85).getHex());
            if (sec.id !== 'roofs') {   // a shop front at street level on the side toward the line: dark glass, a door and an awning (seen from both sides)
              const m = 0.5, y0 = base + 0.15, y1 = base + 2.9, dv = -hd + m + 0.4 + Math.max(0, d - 2 * m - 1.9) * hh(q + sd * 5), aw = [0xe85a5a, 0x3fb6a8, 0xf2b84a, 0x5a8ae8, 0xff8a3a][Math.floor(hh(q * 1.3 + sd) * 5)];
              const face = (va, vb, ya, yb, uu, c) => { if (sd > 0) B.quad(pt(uu, va, ya), pt(uu, vb, ya), pt(uu, vb, yb), pt(uu, va, yb), c); else B.quad(pt(uu, vb, ya), pt(uu, va, ya), pt(uu, va, yb), pt(uu, vb, yb), c); };
              face(-hd + m, hd - m, y0, y1, sd * (hw + 0.05), 0x3a4766); face(dv, dv + 1.1, y0, base + 2.3, sd * (hw + 0.09), 0x9a6a44);
              const a0 = pt(sd * (hw + 0.05), -hd + m - 0.2, base + 3.3), a1 = pt(sd * (hw + 0.05), hd - m + 0.2, base + 3.3), a2 = pt(sd * (hw + 1.0), hd - m + 0.2, base + 2.85), a3 = pt(sd * (hw + 1.0), -hd + m - 0.2, base + 2.85);
              B.quad(a0, a1, a2, a3, aw); B.quad(a0, a3, a2, a1, aw); }
            }
          else { const tr = sd * (11 + 6 * h0), tx = fr.x + fr.rx * tr, tz = fr.z + fr.rz * tr, th = 3 + 2 * h0, R = 1.3 + 0.6 * h0, by = C.baseAt(q);   // a cone tree
            for (let k = 0; k < 6; k++) { const a0 = k / 6 * Math.PI * 2, a1 = (k + 1) / 6 * Math.PI * 2; B.tri([tx + Math.cos(a0) * R, by + 0.8, tz + Math.sin(a0) * R], [tx, by + 0.8 + th, tz], [tx + Math.cos(a1) * R, by + 0.8, tz + Math.sin(a1) * R], 0x3f8a4a); } }
        }
      }
      const geo = B.build(), me = new THREE.Mesh(geo, gmat); me.receiveShadow = true; me.userData.noCast = true; E.scene.add(me); E.far(me); r0 = r1;
      if (BF.P.length) { const mf = new THREE.Mesh(BF.build(), fmat); mf.receiveShadow = true; mf.userData.noCast = true; E.scene.add(mf); E.far(mf); }
    }
    // the kickers and landings get a bright lip line so the take-off reads from far
    { const B = geoBuilder(THREE); for (const jp of C.J) { C.frame(jp.sL, fr); C.frame(jp.sL - 0.35, fr2); const P = (f, lat, yy) => [f.x + f.rx * lat, yy, f.z + f.rz * lat];
      for (let j = 0; j < COLS; j++) { const xa = -HW + 2 * HW * j / COLS, xb = xa + 2 * HW / COLS, big = jp.big && Math.abs((xa + xb) / 2 - jp.big.bx) < BIG_HW, pp = big ? jp.big : jp, g = (q) => C.baseAt(q) + prof(pp, q) + 0.012;
        B.quad(P(fr2, xa, g(jp.sL - 0.35)), P(fr2, xb, g(jp.sL - 0.35)), P(fr, xb, g(jp.sL - 0.001)), P(fr, xa, g(jp.sL - 0.001)), big ? 0xffffff : 0xffd84a); } }
      const lip = new THREE.Mesh(B.build(), new THREE.MeshBasicMaterial({ vertexColors: true })); E.scene.add(lip); }
    buildLooks(E, C, mat);
    prog(40, 'Coins on the line…');
    // ---- coins: a row of five in one lane in every run-out (drag to grab them), one instanced mesh per row
    const coinG = new THREE.CylinderGeometry(0.28, 0.28, 0.06, 12).rotateZ(Math.PI / 2), coinM = new THREE.MeshStandardMaterial({ color: 0xffc928, roughness: 0.3, metalness: 0.7, emissive: 0x6a4a00 });
    S.coinRows = [];
    C.J.forEach((jp, n) => { const s0 = jp.s1 + 8, lane = [-4, 0, 4][Math.floor(hh(n * 3.7) * 3)], m = new THREE.InstancedMesh(coinG, coinM, 5), M = new THREE.Matrix4(), list = [];
      for (let k = 0; k < 5; k++) { const q = s0 + k * 3.2; C.frame(q, fr); const p = new THREE.Vector3(fr.x + fr.rx * lane, C.ground(q, lane) + 0.8, fr.z + fr.rz * lane); list.push({ s: q, x: lane, p, got: false }); M.makeRotationY(fr.yaw).setPosition(p); m.setMatrixAt(k, M); }
      m.computeBoundingSphere(); m.castShadow = false; m.userData.noCast = true; E.scene.add(m); E.far(m); S.coinRows.push({ m, list }); });
    prog(55, 'Foxino gets on the bike…');
    // ---- Foxino (B2) and the computer riders Rob, Bruno and Holly (B4); with a friend: the friend's Foxino and two computer riders
    const MPON = !!(E.MP && E.MP.on), RIV = MPON ? 2 : 3, grey = (c) => { const b = makeRival(THREE, c); E.scene.add(b.root); return b; };
    const load = (file, col, o) => makeRider(E, file, o).catch((e) => { console.warn('bmx rider', file, e); return grey(col); });
    const got = await Promise.all([load('foxino-bmx', 0xff7a2a, { cast: true }), ...['rob-bmx', 'bear-bmx', 'hare-bmx'].slice(0, RIV).map((fl, i) => load(fl, [0xff4a4a, 0x3fbf5a, 0x4fa8ff][i])), ...(MPON ? [load('foxino-bmx-friend', 0xff7d22)] : [])]);
    S.bike = got[0]; S.models = got.map((r) => (r.glb ? r.file : 'grey'));
    if (S.bike.glb) for (const tr of TRICKS) { const a = S.bike.acts[tr.clip]; if (a) tr.d = a.getClip().duration; }   // (the trick lengths: B2's clips)
    if (MPON) { S.friend = got[1 + RIV]; S.friend.root.visible = false; S.fd = { s: 0, x: 0, key: '' }; }
    S.rivals = got.slice(1, 1 + RIV).map((b, i) => { return { b, lane: [-6, 3.2, 6.4][i], s: -4 - 3 * i, x: 0, y: 0, air: false, ta: 0, T: 0, vy: 0, trick: null, pts: 0, skill: [0.85, 0.7, 0.55][i], name: ['ROB', 'BRUNO', 'HOLLY'][i] }; });
    // ---- steering: drag anywhere left/right, or the arrow keys
    const I = S.input, onBtn = (e) => e.target && e.target.closest && e.target.closest('button,.blabel,#card,a,input');
    addEventListener('pointerdown', (e) => { if (onBtn(e)) return; I.on = true; I.px = e.clientX; I.x0 = I.tx != null ? I.tx : S.x; I.tx = I.x0; });
    addEventListener('pointermove', (e) => { if (!I.on) return; I.tx = cl(I.x0 + (e.clientX - I.px) * 13 / Math.max(260, innerWidth * 0.7), -6.5, 6.5); });
    addEventListener('pointerup', () => { I.on = false; }); addEventListener('pointercancel', () => { I.on = false; });
    const keys = I.keys = {}; addEventListener('keydown', (e) => { keys[e.key] = 1; }); addEventListener('keyup', (e) => { keys[e.key] = 0; });
    // the streak ladder: seven pips, the next trick blinks
    { const d = document.createElement('div'); d.id = 'bmxLvl'; d.innerHTML = TRICKS.map(() => '<i></i>').join('') + '<b></b>'; document.body.appendChild(d); S.lvlEl = d; }
    S.dust = makeDust(THREE, E.scene);
    S.FA = makeFastAsk(E, { total: SECTIONS.reduce((n, sc) => n + sc.jumps.length, 0), burst: 'snow' });
    E.drawDist = 200; E.groundAt = null;
    this.reset(E);
  },
  reset(E) {
    Object.assign(S, { s: 0, x: 0, vx: 0, vs: 0, vy: 0, y: 0, air: false, ta: 0, T: 0, pts: 0, level: 0, phase: 'menu', mul: 0, finT: 0, fwN: 0, fcs: 1, j: 0, coins: 0, trick: null, pend: null, land: 0, wob: 0, squash: 0, sqV: 0, lastTrick: null, camJ: 0, tricks: 0, best: '', jumpCam: null, landT: 9, want: 0 });
    S.input.tx = null; if (S.FA) S.FA.reset();
    for (const r of S.coinRows || []) { r.list.forEach((c, k) => { c.got = false; }); this.coinShow(r); }
    (S.rivals || []).forEach((R, i) => Object.assign(R, { s: -4 - 3 * i, x: R.lane, y: 0, air: false, trick: null, pts: 0, vs: 0, landT: 9, want: 0 }));
    this.lvl(E); E.snapCam && E.snapCam();
  },
  coinShow(r, k = -1) {
    const m4 = r.m.userData.m4 || (r.m.userData.m4 = r.list.map((c, i) => { const a = new r.m.instanceMatrix.array.constructor(16); for (let j = 0; j < 16; j++) a[j] = r.m.instanceMatrix.array[i * 16 + j]; return a; }));
    r.list.forEach((c, i) => { if (k >= 0 && i !== k) return; for (let j = 0; j < 16; j++) r.m.instanceMatrix.array[i * 16 + j] = c.got ? 0 : m4[i][j]; }); r.m.instanceMatrix.needsUpdate = true; },
  lvl(E) { if (!S.lvlEl) return; [...S.lvlEl.querySelectorAll('i')].forEach((el, i) => { el.className = i < S.level ? 'on' : i === S.level ? 'next' : ''; }); const c = S.mul || 0; S.lvlEl.querySelector('b').textContent = c >= 2 ? 'x' + c : ''; },
  menu() { S.phase = 'menu'; },
  async run(E) {
    this.reset(E); S.phase = 'start';
    const sx = E.sfx; for (const n of ['3', '2', '1']) { E.banner(n, '', 700); sx.click && sx.click(); await E.wait(0.8); }
    E.banner('GO!', 'BMX', 900); S.standCh = 1.4; sx.whistle && sx.whistle(false); S.phase = 'ride';
    const C = S.C;
    for (let n = 0; n < C.J.length; n++) {
      const jp = C.J[n]; S.j = n;
      if (jp.i === 0) { await E.until(() => S.s >= jp.s0 - jp.v * (ASK_SECS + 1.6)); E.banner(jp.sec.name, jp.sec.hint, 1500); }
      await E.until(() => S.s >= jp.sL - jp.v * ASK_SECS);
      // the question: answer on the way to the ramp or in the air; it closes when there is no time left for a trick
      await E.until(() => S.FA.ready() || S.s >= jp.sL - jp.v * 1.5);   // (C1's rule: 3 s of pure play after the last strip closed)
      let r = null; S.asking = n; S.pend = null; const t0 = E.T, est = Math.max(1, (jp.sL - S.s) / Math.max(1, S.vs) + jp.T - CLEAR - 0.3);
      S.FA.ask({ how: 'tap', tag: `JUMP ${n + 1}`, left: () => 1 - (E.T - t0) / est }).then((x) => { r = x; });
      await E.until(() => r || (S.air && S.T - S.ta < CLEAR + 0.3) || (!S.air && S.s > jp.sK));
      if (!r) { S.FA.pass(-1); await E.until(() => r); }   // (no answer while a trick still fits: a plain jump, the right word glows)
      S.asking = -1;
      if (r.ok) this.onRight(E, jp, r); else this.onWrong(E, jp, r);
      await E.until(() => !S.air && S.s > jp.sK);
    }
    await E.until(() => S.s >= C.L - 30);
    S.FA.cancel(); S.phase = 'done'; S.finT = 0; S.fwN = 0; S.fcs = S.x > 0.5 ? -1 : 1; E.banner('FINISH!', `${S.pts} points`, 1800); if (S.crowd) S.crowd.cheer(1.4);
    await E.wait(3.2); E.cine(false);
    await E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${S.tricks} tricks · best ${S.best || '–'} · ${S.coins} coins` });
    const k = document.getElementById('endKick'); if (k) k.textContent = 'BMX';
  },
  // a right answer: the next trick of the ladder, fitted into the air time (now, or from the take-off)
  onRight(E, jp, r) {
    // (the kinder scoring, for kids: the multiplier goes up one step per right answer to at most x5, and a miss takes off two steps;
    //  a miss keeps the trick ladder. 75% right ends at ~57% of a perfect score on average, 48-64% for most orders of the misses)
    S.mul = Math.min(MUL_CAP, (S.mul || 0) + 1);
    const tr = TRICKS[S.level], streak = Math.max(1, S.mul), add = tr.pts * streak;
    S.pts += add; S.tricks++; S.level = Math.min(TRICKS.length - 1, S.level + 1); this.lvl(E);
    const want = TRICKS.indexOf(tr);
    if (S.air) this.startTrick(E, want); else S.pend = { k: want };
    S.bike.smile && S.bike.smile(1.6);
    E.pop(tr.name + '!', S.bike.root.position.clone().add(new E.THREE.Vector3(0, 1.8, 0)), 'perfect', `+${add}${streak > 1 ? ` · x${streak}` : ''}`);
    E.flash('rgba(120,255,170,.5)'); E.sfx.star && E.sfx.star(Math.min(3, streak)); if (!S.best || TRICKS.findIndex((t) => t.name === S.best) < want) S.best = tr.name;
  },
  onWrong(E, jp, r) {
    S.mul = Math.max(0, (S.mul || 0) - 2); this.lvl(E); S.pend = { plain: true }; S.wobNext = true;   // (the trick ladder stays where it was)
    if (!r.timedOut && !r.skipped) { E.pop('OOPS!', S.bike.root.position.clone().add(new E.THREE.Vector3(0, 1.8, 0)), 'bad', 'plain jump'); E.flash('rgba(255,80,100,.45)'); E.sfx.thud && E.sfx.thud(); }
    else E.banner('TOO LATE', 'plain jump', 1100);
  },
  // fit trick k into what is left of the air: never after CLEAR s before the landing; faster when late, a smaller trick if even that is too slow
  startTrick(E, k) {
    const left = S.T - S.ta - CLEAR - 0.04; let i = k;
    while (i >= 0 && left < TRICKS[i].d * MIN_K) i--;
    if (i < 0) { S.trick = null; return; }
    const tr = TRICKS[i], d = Math.min(left, tr.d * MAX_K), delay = S.ta < 0.12 ? Math.max(0, (left - d) * 0.3) : 0;
    S.trick = { id: tr.id, t0: S.ta + delay, d };
  },
  takeoff(E, jp) {
    S.air = true; S.ta = 0; S.y0 = S.y; S.s0 = S.s; S.vy = S.vs * S.C.lipSlope(jp, S.x);   // (the lip's slope × the speed: exactly the kicker's own launch)
    S.T = airTime(S.C, S.s, S.y, S.vs, S.vy, S.x);   // the air time, worked out now
    S.bigLine = S.C.laneW(jp, S.x) > 0.5;
    S.trick = null; if (S.pend && S.pend.k != null) this.startTrick(E, S.pend.k); S.pend = null;
    S.jumpInfo = { s: S.s, T: S.T, n: jp.n, design: jp.T }; (S.log || (S.log = [])).push({ n: jp.n, T: +S.T.toFixed(3), design: jp.T, vs: +S.vs.toFixed(2), x: +S.x.toFixed(2), w: +S.C.laneW(jp, S.x).toFixed(2), big: !!S.bigLine, dT: jp.big ? jp.big.T : 0, trick: S.trick && S.trick.id });
    E.sfx.step && E.sfx.step();
  },
  landing(E) {
    S.air = false; const sl = S.C.slope(S.s, S.x), vyNow = S.vy0n, hit = Math.max(0, (sl * S.vs) - vyNow);   // (the vertical speed into the ramp)
    S.sqV = 4.2 + Math.min(4, hit * 0.6) + S.T * 0.9; S.land = 1; S.trick = null; S.landT = 0;   // (a tangent landing has little impact, but a landing must still have weight: the legs soak it up)
    if (S.wobNext) { S.wob = 1; S.wobNext = false; if (SECTIONS[S.C.J[S.j].k].id === 'mega' && E.sfx.aww) E.sfx.aww(); }
    if (S.bigLine) { S.pts += 100; S.bigs = (S.bigs || 0) + 1; E.pop('BIG AIR!', S.bike.root.position.clone().add(new E.THREE.Vector3(0, 1.6, 0)), 'good', '+100'); }
    const p = S.bike.root.position, fr = S.C.frame(S.s), sec = SECTIONS[S.C.J[S.j].k]; S.dust.emit(p, Math.round((26 + S.T * 10) * (QL.fx || 1)), fr, sec.dust, S.vs);
    E.shake(0.22 + 0.12 * S.T); E.sfx.thud && E.sfx.thud(); E.sfx.step && E.sfx.step();
    const bigT = S.lastTrick && TRICKS.findIndex((x) => x.id === S.lastTrick) >= 3, mega = SECTIONS[S.C.J[S.j].k].id === 'mega';
    if (S.crowd && (bigT || S.bigLine || (mega && S.lastTrick))) S.crowd.cheer(bigT ? 1 : 0.6);
    if (S.s < 140 || bigT) S.standCh = Math.max(S.standCh || 0, bigT ? 1 : 0.7);   // (the start stands cheer the first landings, and any big trick)
    if (S.fw && mega && S.lastTrick) { const p2 = S.bike.root.position; S.fw.burst(p2.x + fr.fx * 25 - fr.rx * 14, p2.y + 18, p2.z + fr.fz * 25 - fr.rz * 14); S.fw.burst(p2.x + fr.fx * 30 + fr.rx * 14, p2.y + 21, p2.z + fr.fz * 30 + fr.rz * 14); }
    if (S.lastTrick) { if (bigT && E.sfx.cheer) E.sfx.cheer(); S.lastTrick = null; }
  },
  update(E, dt, rdt) {
    if (!S.bike || !S.C) return; const { THREE } = E, C = S.C, t = E.T; kitCull(E);   // (first: the menu returns early below)
    const jp = C.J[Math.min(S.j, C.J.length - 1)];
    if (S.phase === 'menu' || S.phase === 'start') {
      S.s = 0; S.x = 0; S.y = C.ground(0, 0); S.vs = 0; this.place(E, rdt, t);
      const p = S.bike.root.position, fr = C.frame(0), ang = t * 0.25 + 2.4; E.cam(new THREE.Vector3(p.x + Math.sin(ang) * 4.2, p.y + 1.6, p.z + Math.cos(ang) * 4.2), p.clone().setY(p.y + 0.8), 3, 50); E.focusAt = p; E.focus = 4; void fr;
      this.rivals(E, 0, t); E.hud('0', 'BMX'); if (S.lvlEl) S.lvlEl.classList.add('off'); return;
    }
    // speed: pedalling to the next jump's speed (reached well before its question); a slow roll after the finish
    const want = S.phase === 'done' ? (S.s > C.L + 12 ? 0 : 4) : jp.v;   // (after the finish: a slow roll, then he stops)
    S.want = want; if (!S.air) S.vs += (want - S.vs) * (1 - Math.exp(-(S.phase === 'done' ? 0.8 : 1.4) * dt));
    // sideways: drag / keys / the bot towards the next coin row (not in the air)
    const I = S.input, K = I.keys || {}; let tx = I.tx != null ? I.tx : S.x; const kx = (K.ArrowRight || K.d ? 1 : 0) - (K.ArrowLeft || K.a ? 1 : 0); if (kx) { tx = cl(S.x + kx * 6, -6.5, 6.5); I.tx = tx; }
    if (BOT && S.phase === 'ride') { const row = S.coinRows.find((rw) => rw.list[4].s > S.s); tx = row && row.list[0].s - S.s < 40 ? row.list[0].x : 0; }
    const jn = C.J.find((q) => q.sL > S.s), jh = C.jumpAt(S.s), toLip = jn ? (jn.sL - S.s) / Math.max(1, S.vs) : 99;
    if (BOT && S.phase === 'ride' && jn && jn.big && toLip < 2.5) tx = jn.n % 2 === 0 ? jn.big.bx : Math.abs(tx - jn.big.bx) < BIG_HW + 1.5 ? 0 : tx;   // (the bot holds its line until the lip: coins come after)
    const commit = jn && jn.big && !S.air && toLip < 1.1, locked = (commit && toLip < 0.25) || (jh && jh.big && S.s >= jh.sL - 0.5 && S.s < jh.s1);
    if (commit) { const d = tx - jn.big.bx, a = Math.abs(d); if (a < BIG_HW + 0.4) tx = jn.big.bx; else if (a < BIG_HW + 1.2) tx = jn.big.bx + Math.sign(d) * (BIG_HW + 1.2); }
    if (locked) S.vx = 0; else if (!S.air) { const w = commit ? 9 : 5; S.vx += (w * w * (tx - S.x) - 2 * w * S.vx) * dt; S.x = cl(S.x + S.vx * dt, -7, 7); }
    // along the line: on the ground the wheels follow it; in the air the flight is exact (from the lip, not stepped)
    const s0 = S.s; S.s += S.vs * dt;
    if (!S.air) {
      const nj = C.J.find((q) => s0 < q.sL && S.s >= q.sL);
      if (nj && S.phase === 'ride') { S.s = nj.sL; S.y = C.ground(nj.sL - 0.001, S.x); this.takeoff(E, nj); const rest = dt - (nj.sL - s0) / Math.max(0.1, S.vs); S.s += S.vs * rest; S.ta = rest; S._fresh = true; }
      else S.y = C.ground(S.s, S.x);
    }
    if (S.air) {
      if (!S._fresh) S.ta = Math.min(S.ta + dt, 9); S._fresh = false;
      const ta = S.ta; S.y = S.y0 + S.vy * ta - G * ta * ta / 2; S.vy0n = S.vy - G * ta;
      if (S.vy0n < 0 && S.y <= C.ground(S.s, S.x)) { S.y = C.ground(S.s, S.x); this.landing(E); }
    }
    // the trick clock
    if (S.trick) { const u = (S.ta - S.trick.t0) / S.trick.d; if (u >= 1) { S.lastTrick = S.trick.id; S.trick = null; } else S.trick.u = u; }
    // the coins
    for (const rw of S.coinRows) for (let k = 0; k < 5; k++) { const c = rw.list[k]; if (c.got || S.s < c.s - 0.4 || S.s > c.s + 0.6) continue; if (Math.abs(S.x - c.x) < 0.9 && Math.abs(S.y + 0.8 - c.p.y) < 1.2) { c.got = true; S.coins++; S.pts += 10; this.coinShow(rw, k); E.sfx.star && E.sfx.star(0); } }
    { const acc = -70 * S.squash - 10 * S.sqV; S.sqV += acc * rdt; S.squash = cl(S.squash + S.sqV * rdt, -0.3, 1); }   // (a damped spring: down, a little up, settled in ~0.6 s)
    S.dust.update(rdt); if (S.fw) S.fw.update(rdt); if (S.crowd) S.crowd.update(t, rdt, S.s); if (S.kitStands && S.kitStands.length) { S.standCh = Math.max(0, (S.standCh || 0) - rdt * 0.5); const k2 = Math.min(1, S.standCh) * 0.26 + 0.015; for (const g of S.kitStands) { const sb = g.userData.sub; if (sb.crowd_a) sb.crowd_a.position.y = Math.abs(Math.sin(t * 8.5)) * k2; if (sb.crowd_b) sb.crowd_b.position.y = Math.abs(Math.cos(t * 8.5)) * k2; } } S.landT += dt; S.land = Math.max(0, S.land - rdt * 0.9); S.wob = Math.max(0, S.wob - rdt * 1.1);
    this.place(E, rdt, t);
    this.rivals(E, dt, t);
    if (E.MP && E.MP.on) { E.mpSend({ s: +S.s.toFixed(2), x: +S.x.toFixed(2), vs: +S.vs.toFixed(2), air: S.air ? 1 : 0, s0: S.s0, y0: S.y0, vy: S.vy, tr: S.trick ? [S.trick.id, +S.trick.t0.toFixed(3), +S.trick.d.toFixed(3)] : null, pts: S.pts, done: S.phase === 'done' ? 1 : 0 }); this.friendDraw(E, dt, t); }
    if (S.phase === 'ride') { E.hud(String(S.pts), `${S.coins} coins · BMX`); E.progress(S.s / C.L); }
    if (S.phase !== 'menu') E.send({ p: S.s / C.L, v: String(S.pts), done: S.phase === 'done' });   // (in a party the lobby relays it: the friend chip shows their score, the bar their progress, all the time)
    { let jc = null; for (const q of C.J) { if (q.sL <= S.s) jc = q; else break; } if (!jc || S.s > jc.s1 + 20) jc = C.J.find((q) => q.sL > S.s) || jc; this.camera(E, rdt, jc); }
    S.FA.update(rdt); if (S.lvlEl) S.lvlEl.classList.toggle('off', S.phase !== 'ride');
  },
  // the bike and Foxino on the line: pitch from the two wheels' ground, the flight's own angle in the air, the trick on top
  place(E, rdt, t) {
    const C = S.C, B = S.bike, fr = C.frame(S.s), WB = 0.28;   // (half the wheelbase: 0.424 × 1.3 / 2)
    let pitch;
    if (!S.air) { const yr = C.ground(S.s - WB, S.x), yf = C.ground(S.s + WB, S.x); pitch = Math.atan2(yf - yr, 2 * WB); S.y = (yr + yf) / 2 + Math.min(0, C.ground(S.s, S.x) - (yr + yf) / 2); }
    else { const vyn = S.vy - G * S.ta, fly = Math.atan2(vyn, S.vs), left = S.T - S.ta, land = Math.atan(C.slope(S.s + S.vs * Math.max(0, left), S.x)); pitch = fly * 0.75 + (land - fly * 0.75) * sstep(0.35, 0.05, left); }
    S.pitch = pitch;
    B.root.position.set(fr.x + fr.rx * S.x, S.y, fr.z + fr.rz * S.x);
    const lean = cl(-S.vx * 0.06, -0.35, 0.35) + (S.wob > 0 ? 0.22 * S.wob * Math.sin(t * 15) : 0);
    B.root.rotation.set(-pitch, fr.yaw, lean, 'YXZ');
    // the clips: riding, the take-off, the trick (set to its place in the air), the landing
    const jn = C.J.find((q) => q.sL > S.s), toLip = jn && !S.air ? (jn.sL - S.s) / Math.max(1, S.vs) : 9;
    animRider(B, { phase: S.phase, air: S.air, ta: S.ta, trick: S.trick, toLip, landT: S.landT, wob: S.wob > 0, vs: S.vs, want: S.want, vx: S.vx, cheer: S.phase === 'done' && S.vs < 1.5 }, rdt);
    E.focusAt = B.root.position;
  },
  // the three computer riders: their own lanes, the same jumps, a random trick from their skill
  rivals(E, dt, t) {
    const C = S.C, fr = {};
    for (const R of S.rivals) {
      const B = R.b;
      if (S.phase === 'menu' || S.phase === 'start') { R.s = -4 - 3 * S.rivals.indexOf(R); R.x = R.lane; }
      else {
        const jp = C.J.find((q) => q.s1 > R.s) || C.J[C.J.length - 1]; const want = S.phase === 'done' && R.s > C.L - 40 ? 3 : jp.v * (1 + 0.02 * Math.sin(t * 0.3 + R.lane));
        R.want = want; R.landT = (R.landT || 0) + dt;
        if (!R.air) { R.vs = (R.vs || 0) + (want - (R.vs || 0)) * (1 - Math.exp(-1.2 * dt)); const s0 = R.s; R.s += R.vs * dt; const nj = C.J.find((q) => s0 < q.sL && R.s >= q.sL);
          if (nj) { R.s = nj.sL; R.y0 = C.ground(nj.sL - 0.001, R.x); R.vy = R.vs * C.lipSlope(nj, R.x); R.T = airTime(C, R.s, R.y0, R.vs, R.vy, R.x); R.ta = 0; R.air = true;
            const ok = hh(nj.n * 9.1 + R.lane) < R.skill, k = ok ? Math.min(TRICKS.length - 1, Math.floor(nj.n / 3 + hh(nj.n + R.lane) * 2)) : -1; R.trick = null;
            if (ok) { let i = k; const left = R.T - CLEAR - 0.04; while (i >= 0 && left < TRICKS[i].d * MIN_K) i--; if (i >= 0) { const d = Math.min(left, TRICKS[i].d * MAX_K); R.trick = { id: TRICKS[i].id, t0: (left - d) * 0.3, d }; R.pts += TRICKS[i].pts; } } }
          else R.y = C.ground(R.s, R.x); }
        if (R.air) { R.ta += dt; R.y = R.y0 + R.vy * R.ta - G * R.ta * R.ta / 2; if (R.vy - G * R.ta < 0 && R.y <= C.ground(R.s, R.x)) { R.air = false; R.trick = null; R.landT = 0; } R.s += R.vs * dt; }
      }
      C.frame(R.s, fr); const y = R.air ? R.y : (C.ground(R.s - 0.28, R.x) + C.ground(R.s + 0.28, R.x)) / 2, pitch = R.air ? Math.atan2(R.vy - G * R.ta, R.vs || 1) * 0.7 : Math.atan2(C.ground(R.s + 0.28, R.x) - C.ground(R.s - 0.28, R.x), 0.56);
      B.root.position.set(fr.x + fr.rx * R.x, R.air ? R.y : y, fr.z + fr.rz * R.x); B.root.rotation.set(-pitch, fr.yaw, 0, 'YXZ'); B.root.visible = !blocksView(E, B.root.position);
      const nj = C.J.find((q) => q.sL > R.s), still = S.phase === 'menu' || S.phase === 'start';
      animRider(B, { phase: S.phase, air: R.air, ta: R.ta, trick: R.trick, toLip: nj && !R.air ? (nj.sL - R.s) / Math.max(1, R.vs || 1) : 9, landT: R.landT == null ? 9 : R.landT, wob: false, vs: still ? 0 : R.vs || 0, want: R.want || 0, vx: 0, cheer: S.phase === 'done' && R.s > C.L - 40 }, still ? dt || 1 / 60 : dt);
    }
  },
  friendDraw(E, dt, t) {
    const B = S.friend, F = E.mpFriend, C = S.C; if (!B) return;
    if (!F || !E.MP.alive || F.s == null) { B.root.visible = false; return; }
    const age = Math.min(0.35, (performance.now() - F.at) / 1000), want = F.s + (F.vs || 0) * age, D = S.fd;
    D.s = Math.abs(want - D.s) > 6 ? want : D.s + (want - D.s) * (1 - Math.exp(-10 * dt)); D.x += ((F.x || 0) - D.x) * (1 - Math.exp(-6 * dt));
    let x = D.x; if (Math.abs(x - S.x) < 1.6) x = S.x + (x >= S.x ? 1.6 : -1.6);   // (never inside me: a lane beside)
    const fr = C.frame(D.s); let y, pitch, ta = 0;
    if (F.air && F.s0 != null && F.vs > 0) { ta = Math.max(0, (D.s - F.s0) / F.vs); y = Math.max(C.ground(D.s, x), F.y0 + F.vy * ta - G * ta * ta / 2); pitch = Math.atan2(F.vy - G * ta, F.vs) * 0.7; }
    else { y = (C.ground(D.s - 0.28, x) + C.ground(D.s + 0.28, x)) / 2; pitch = Math.atan2(C.ground(D.s + 0.28, x) - C.ground(D.s - 0.28, x), 0.56); }
    if (D.air && !F.air) D.landT = 0; D.air = !!F.air; D.landT = (D.landT == null ? 9 : D.landT) + dt;
    B.root.position.set(fr.x + fr.rx * x, y, fr.z + fr.rz * x); B.root.rotation.set(-pitch, fr.yaw, 0, 'YXZ'); B.root.visible = !blocksView(E, B.root.position);
    const tr = F.air && F.tr, nj = C.J.find((q) => q.sL > D.s);
    animRider(B, { phase: 'ride', air: !!F.air, ta, trick: tr ? { id: tr[0], t0: tr[1], d: tr[2] } : null, toLip: nj && !F.air ? (nj.sL - D.s) / Math.max(1, F.vs || 1) : 9, landT: D.landT, wob: false, vs: F.vs || 0, want: F.vs || 0, vx: 0, cheer: !!F.done && (F.vs || 0) < 1.5 }, dt);
    // their trick's name over them, when they are on screen and no question is up
    const key = tr ? tr[0] + '@' + Math.round(F.s0) : ''; if (key && key !== D.key) { D.key = key; const p = B.root.position.clone(), v = p.clone().project(E.camera);
      if (B.root.visible && v.z < 1 && Math.abs(v.x) < 0.9 && Math.abs(v.y) < 0.9 && !(S.FA && S.FA.open)) { const T = TRICKS.find((q) => q.id === tr[0]); E.pop(`${E.MP.fname}: ${T ? T.name : ''}`, p.setY(p.y + 1.9), 'good'); } }
  },
  // the camera: behind him while riding; for each jump it drops low and swings out to the side, then comes back behind him (no cut)
  camera(E, rdt, jp) {
    const { THREE } = E, C = S.C, P = S.bike.root.position, fr = C.frame(S.s), portrait = innerHeight > innerWidth;
    const toLip = (jp.sL - S.s) / Math.max(1, S.vs), after = S.s > jp.sK ? (S.s - (jp.sK + jp.Ll / 2)) / Math.max(1, S.vs) : -1;
    let J = S.air ? 1 : toLip > 0 && toLip < 1.3 ? sstep(1.3, 0.25, toLip) : after >= 0 ? sstep(1.4, 0.1, after) : 0;
    if (S.phase !== 'ride') J = 0;
    S.camJ = J;
    const back = new THREE.Vector3(fr.x - fr.fx * 4.4 + fr.rx * S.x * 0.6, 0, fr.z - fr.fz * 4.4 + fr.rz * S.x * 0.6); back.y = Math.max(C.ground(S.s - 4.4, S.x), S.y - 1) + 1.95;
    if (toLip > 0 && toLip < 2.6) back.y = Math.max(back.y, C.ground(jp.sL - 0.001, S.x) + 1.1 * sstep(2.6, 1.2, toLip));   // (rise to see over the kicker's lip)
    const chaseLook = new THREE.Vector3(fr.x + fr.fx * 6 + fr.rx * S.x, S.y + (portrait ? 1.25 : 0.8), fr.z + fr.fz * 6 + fr.rz * S.x);
    // the side shot: beside the jump's middle, low, on the side away from him
    const ja = C.airOf(jp, S.x), mid = jp.sL + jp.v * ja.T * 0.42, fm = C.frame(mid), sd = S.x > 1.5 ? 1 : -1, off = 5.2 + ja.T * 1.5, sx = sd * Math.max(cl(Math.abs(S.x + sd * off), 0, 11.5), Math.abs(S.x) + 5.5),   /* (on his outer side: the big line is out there, and the rivals ride inside) */ side = new THREE.Vector3(fm.x + fm.rx * sx, C.baseAt(mid) + Math.max(ja.hk, ja.hl) + 1.4 + ja.T * 0.5, fm.z + fm.rz * sx);
    if (S.air && S.j === C.J.indexOf(jp)) side.y = Math.max(side.y, P.y - 1.2);   // (a big jump goes up to ~20 m: the camera rises with him, so the city shows below the horizon, not only sky)
    // (the swing is an arc round him: out to the side first, then along; never straight over his head)
    const dl = (v) => (v.x - fr.x) * fr.rx + (v.z - fr.z) * fr.rz, df = (v) => (v.x - fr.x) * fr.fx + (v.z - fr.z) * fr.fz, Jl = 1 - Math.pow(1 - J, 2.5), Jf = Math.pow(J, 1.5);
    const lat = dl(back) + (dl(side) - dl(back)) * Jl, fw = df(back) + (df(side) - df(back)) * Jf;
    const pos = new THREE.Vector3(fr.x + fr.rx * lat + fr.fx * fw, back.y + (side.y - back.y) * J + 1.8 * Math.sin(Math.PI * J), fr.z + fr.rz * lat + fr.fz * fw), look = chaseLook.clone().lerp(P.clone().setY(P.y + 0.7), Jl);
    if (S.phase === 'done') { S.finT += rdt; const K = sstep(0.15, 1.7, S.finT), Kl = 1 - Math.pow(1 - K, 2.5), Kf = Math.pow(K, 1.5), cs = S.fcs || 1, la = S.x + cs * 4.2, fa = 6.5;
      const bl = dl(pos), bf = df(pos), L2 = bl + (la - bl) * Kl, F2 = bf + (fa - bf) * Kf, gy = C.ground(S.s + fa, la) + 1.6;
      pos.set(fr.x + fr.rx * L2 + fr.fx * F2, pos.y + (gy - pos.y) * K + 1.2 * Math.sin(Math.PI * K), fr.z + fr.rz * L2 + fr.fz * F2); look.lerp(P.clone().setY(P.y + 1.3), K);
      // fireworks in the finish shot: placed from its final pose (ahead of him, looking back): 32-46 m out along the view, 15-21° up, within ±10°
      if (S.fw && S.fwN < 7 && S.finT > 0.8 + S.fwN * 0.3) { const k = S.fwN++, cx = P.x + fr.fx * fa + fr.rx * (la - S.x), cz = P.z + fr.fz * fa + fr.rz * (la - S.x), dn = Math.hypot(P.x - cx, P.z - cz) || 1, dx = (P.x - cx) / dn, dz = (P.z - cz) / dn;
        const D = 32 + 14 * hh(k), lx = (hh(k + 3) - 0.5) * 0.36 * D, h = (0.26 + 0.12 * hh(k + 7)) * D; S.fw.burst(cx + dx * D - dz * lx, gy + h, cz + dz * D + dx * lx); } }
    E.cam(pos, look, after >= 0 && after < 1.6 ? 5.5 : 4 + J * 1.2, (portrait ? 64 : 56) + J * (portrait ? -6 : -4));
    E.focus = P.distanceTo(E.camera.position);
  },
};
