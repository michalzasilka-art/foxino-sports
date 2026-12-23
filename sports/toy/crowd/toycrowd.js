// THE CROWD for every game: people in summer or winter clothes, seated on stands of any shape, at tables or along a river, in the game's colours. The page: CROWD-USE.md
//   import { makeCrowd, rows, table, bank, group, steps } from '/sports/toy/crowd/toycrowd.js?v=1';
//   const seats = rows([[-20, 0, -30], [20, 0, -30]], { rows: 8, side: -1 });
//   const CR = makeCrowd(E, seats, { toyMaterial, season: 'summer', colors: 'tennis', low });
//   every frame: CR.update(dt, camera, him);      CR.cheer(1);  CR.wave();  CR.sing(true);  CR.hush(true);
// No model file, no loader: the people are numbers in crowddata.js. One material and one program for all of them; everything that moves, moves in the vertex shader.
import * as THREE from '/penalty/lib/three.module.min.js';
import { PEOPLE, BYTES } from './crowddata.js?v=1';

const TAU = Math.PI * 2, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), dice = (a) => () => { a = (a * 16807) % 2147483647; return a / 2147483647; };

// ---------- colours. teams: who belongs together (seat.team, or by chance); share = how many of them wear the team's colours, the others wear `plain`
const SKIN = [0xffe0c4, 0xf6cba6, 0xe8b48c, 0xc98e66, 0x9c6544, 0x74462f], HAIR = [0x3a2a3c, 0x5a3626, 0x8a5430, 0xd9a24e, 0xf0cf86, 0xb8503a, 0x2a2433], LEGS = [0x2f3a78, 0x3d3566, 0x27305c, 0x4b5478, 0x5a4a6e];
const PLAIN = { coat: [0x33448c, 0x5a4a94, 0xf1e6d6, 0x2f6f7c, 0xc9506a], hat: [0xf4ead8, 0x3b4c9c, 0xe8743c], accent: [0xf4ead8, 0xff7a5c, 0xffc857] };
export const COLORS = {
  penalties: { share: 0.8, teams: [{ coat: [0xff8a2a, 0xff6f1f, 0xffa648], hat: [0xff7a22, 0xfff0dc, 0x6a3fc0], accent: [0xfff0dc, 0x7a48d6] }, { coat: [0x1fb8b4, 0x129aa6, 0x45d0c4], hat: [0x14a3ac, 0xf2fbf6, 0x2b4c8c], accent: [0xf2fbf6, 0xffc24a] }] },
  tennis: { share: 0.72, teams: [{ coat: [0x7a4fd0, 0x9a6ae6, 0x5b3cae], hat: [0xffd23c, 0xf6eefc, 0x6a44c4], accent: [0xffd23c, 0xf6eefc] }, { coat: [0xffd23c, 0xffbf2a, 0xffe27a], hat: [0x7a4fd0, 0xfff6da, 0xffc52e], accent: [0x7a4fd0, 0xffffff] }] },
  paddling: { share: 0.78, teams: [{ coat: [0x7b46d8, 0x9560ea], hat: [0xffc23e, 0x6a3cc4], accent: [0xffc23e] }, { coat: [0xff6b5e, 0xf5503f], hat: [0xffe9d2, 0xe8483c], accent: [0xffe9d2] }, { coat: [0x3fae62, 0x2f9654], hat: [0xf3e27a, 0x2b8a50], accent: [0xf3e27a] }, { coat: [0x7cc8f0, 0x58b0e6], hat: [0xffffff, 0x3c86c8], accent: [0xffffff] }] },
  darts: { share: 0.9, teams: [{ coat: [0x7b46d8, 0xff8a2a, 0x24a8b0, 0xe8486a, 0xffc23e, 0x3f6be0, 0xf1e6d6], hat: [0xffc23e, 0x7b46d8, 0xf4ead8, 0xff6b5e, 0x2fb0c0], accent: [0xfff0dc, 0xffc23e, 0xff6b5e, 0x46c8d8] }] },
  halfpipe: { share: 1, teams: [{ coat: [0x3a54c0, 0x6e4ec0, 0x2f7f8c, 0xde5a68], hat: [0xf07a34, 0xf4ead8, 0xf2b63c, 0x4fa3d4], accent: [0xf07a34, 0xff6a55, 0xf2b63c, 0x4fa3d4] }] },
};

// ---------- seats: plain lists of { x, y, z, face, u, team }. y = where the feet are, face = the way they look (0 = towards +z, PI / 2 = towards +x), u = 0 .. 1 along the stand (for the wave)
const line = (path, off, side) => {   // the path moved sideways by `off`; side 1 = to the right of the way you walk along it, -1 = to the left
  const n = path.length, out = []; for (let i = 0; i < n; i++) { let nx = 0, nz = 0, a = 0; const add = (p, q) => { const dx = q[0] - p[0], dz = q[2] - p[2], l = Math.hypot(dx, dz) || 1; nx += -dz / l; nz += dx / l; a++; }; if (i) add(path[i - 1], path[i]); if (i < n - 1) add(path[i], path[i + 1]); nx /= a; nz /= a; const k = 1 / Math.max(0.35, nx * nx + nz * nz); out.push([path[i][0] + nx * k * off * side, path[i][1], path[i][2] + nz * k * off * side, -nx * side, -nz * side]); } return out; };
const len = (L) => { const c = [0]; for (let i = 1; i < L.length; i++) c.push(c[i - 1] + Math.hypot(L[i][0] - L[i - 1][0], L[i][2] - L[i - 1][2])); return c; };
// a stand of any shape: the path is the line along its FRONT edge (2 points = straight, many = a bend). They look at the path. ground(x, z) = the hill they stand on (then no steps)
export function rows(path, o = {}) {
  const { rows: R = 6, side = 1, gap = 0.95, depth = 0.86, rise = 0.5, first = 0.5, base = 0, full = 0.94, aisle = null, look = null, ground = null, team = null, seed = 5, loose = 0.09 } = o, rnd = dice(seed * 97 + 13), S = [];
  for (let r = 0; r < R; r++) { const L = line(path, first + r * depth, side), c = len(L), all = c[c.length - 1], n = Math.floor(all / gap); let k = 1;
    for (let i = 0; i < n; i++) { const t = (i + 0.3 + 0.4 * (r % 2)) * (all / n) + (rnd() - 0.5) * 2 * loose; if (rnd() > full) continue; if (aisle && (t % aisle[0]) < aisle[1]) continue; while (k < c.length - 1 && c[k] < t) k++; const f = cl((t - c[k - 1]) / (c[k] - c[k - 1] || 1)), p = L[k - 1], q = L[k], g = (j) => p[j] + (q[j] - p[j]) * f, x = g(0) + (rnd() - 0.5) * loose, z = g(2) + (rnd() - 0.5) * loose;
      S.push({ x, y: ground ? ground(x, z) + base : g(1) + base + r * rise, z, face: look ? Math.atan2(look[0] - x, look[1] - z) : Math.atan2(g(3), g(4)), u: t / all, team: typeof team === 'function' ? team(t / all, r) : team }); } }
  return S;
}
// a river bank, a hillside, the side of a trail: loose rows on the ground
export const bank = (path, ground, o = {}) => rows(path, { rows: 3, gap: 1.25, depth: 1.15, full: 0.8, loose: 0.3, first: 0.6, ...o, ground });
// a loose group round a point
export function group(x, z, n, r, o = {}) { const rnd = dice(Math.round(Math.abs(x * 31 + z * 17)) + 7), S = [], g = o.ground || (() => o.y || 0); for (let i = 0, t = 0; i < n && t < n * 30; t++) { const a = rnd() * TAU, d = r * Math.sqrt(rnd()), px = x + Math.sin(a) * d, pz = z + Math.cos(a) * d; if (S.some((s) => Math.hypot(s.x - px, s.z - pz) < 0.8)) continue; S.push({ x: px, y: g(px, pz), z: pz, face: o.look ? Math.atan2(o.look[0] - px, o.look[1] - pz) : o.face || 0, u: rnd(), team: o.team ?? null }); i++; } return S; }
// people at a long table: at = its middle on the floor, turn = the way its long side runs (0 = along x), look = [x, z] everybody looks there (else across the table). They sit: `sit` metres lower
export function table(x, y, z, o = {}) { const { length = 6, turn = 0, width = 1, sides = [1, -1], look = null, gap = 0.95, sit = 0.34, full = 0.92, team = null } = o, rnd = dice(Math.round(Math.abs(x * 53 + z * 29)) + 11), S = [], n = Math.floor(length / gap), c = Math.cos(turn), s = Math.sin(turn);
  for (const w of sides) for (let i = 0; i < n; i++) { if (rnd() > full) continue; const a = (i + 0.5) * (length / n) - length / 2 + (rnd() - 0.5) * 0.1, b = w * (width / 2 + 0.34), px = x + a * c + b * s, pz = z - a * s + b * c; S.push({ x: px, y: y - sit, z: pz, face: look ? Math.atan2(look[0] - px, look[1] - pz) : Math.atan2(-w * s, -w * c), u: i / n, team }); } return S; }
// the stand itself for the same path and the same numbers: steps, a front wall with a rail, a back wall. -> BufferGeometry with colours; material: toyMaterial('plastic', { vertexColors: true })
export function steps(path, o = {}) {
  const { rows: R = 6, side = 1, depth = 0.86, rise = 0.5, first = 0.5, base = 0, front = 1.0, down = 0.6, back = 1.1, color = 0x3c4690, wall = 0x2c3a80, rail = 0xff7a5c } = o, P = [], N = [], C = [], c1 = new THREE.Color(color), c2 = new THREE.Color(wall), c3 = new THREE.Color(rail), t = new THREE.Color(), at = (d) => line(path, d, side), edge = first - depth / 2;
  const band = (A, ya, B, yb, c, ka, kb, up) => { for (let i = 1; i < A.length; i++) { const p = [A[i - 1], A[i], B[i], B[i - 1]], y = [ya, ya, yb, yb], k = [ka, ka, kb, kb], n = up ? [0, 1, 0] : null, tri = side > 0 ? [0, 2, 1, 0, 3, 2] : [0, 1, 2, 0, 2, 3]; for (const j of tri) { P.push(p[j][0], p[j][1] + base + y[j], p[j][2]); if (n) N.push(0, 1, 0); else N.push(p[j][3], 0, p[j][4]); t.copy(c).multiplyScalar(k[j]); C.push(t.r, t.g, t.b); } } };
  const F = at(edge - 0.12), F2 = at(edge); band(F, -down, F, front - 0.12, c2, 0.62, 1.05); band(F, front - 0.12, F, front, c3, 0.9, 1); band(F, front, F2, front, c3, 1.15, 1.15, true);
  for (let r = 0; r < R; r++) { const A = at(edge + r * depth), B = at(edge + (r + 1) * depth); if (r) band(A, (r - 1) * rise, A, r * rise, c1, 0.5, 0.95); band(A, r * rise, B, r * rise, c1, 1.0, 0.62, true); }
  const K = at(edge + R * depth); band(K, (R - 1) * rise, K, (R - 1) * rise + back, c2, 0.6, 1.0);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); return g;
}

// ---------- the people
let RAW = null; const raw = () => { if (RAW) return RAW; const s = atob(BYTES), b = new DataView(new ArrayBuffer(s.length)); for (let i = 0; i < s.length; i++) b.setUint8(i, s.charCodeAt(i));
  const get = ([o, n, f, nf]) => { const P = new Float32Array(n * 3), W = new Float32Array(n * 3), N = new Float32Array(n * 3), Z = new Uint8Array(n), H = new Float32Array(n); for (let i = 0; i < n; i++) { const q = o + i * 18; for (let j = 0; j < 3; j++) { P[i * 3 + j] = b.getInt16(q + j * 2, true) / 1000; W[i * 3 + j] = b.getInt16(q + 6 + j * 2, true) / 1000; N[i * 3 + j] = b.getInt8(q + 12 + j) / 127; } Z[i] = b.getUint8(q + 15); H[i] = b.getUint8(q + 16) / 255; } return { n, P, W, N, Z, H, F: new Uint8Array(b.buffer, o + n * 18, f * 3), f, nf }; };
  // far: a jacket and a head, 4 triangles; dot: one. Drawn by hand here, in the same numbers
  const own = (V, F) => { const n = V.length; return { n, P: Float32Array.from(V.flatMap((v) => [v[0], v[1], v[2]])), W: Float32Array.from(V.flatMap((v) => v[5] || [0, 0, 0])), N: Float32Array.from(V.flatMap((v) => { const x = v[0] * 0.8, l = Math.hypot(x, 0.3, 1); return [x / l, 0.3 / l, 1 / l]; })), Z: Uint8Array.from(V.map((v) => v[3])), H: Float32Array.from(V.map((v) => v[4])), F: Uint8Array.from(F), f: F.length / 3, nf: F.length / 3 }; };
  const far = (hat) => own([[-0.27, 0.2, 0, 1, 0.4], [0.27, 0.2, 0, 1, 0.4], [0.44, 1.34, 0, 1, 0.72, [-0.08, -0.16, 0]], [-0.44, 1.34, 0, 1, 0.72, [0.08, -0.16, 0]], [-0.18, 1.2, 0.05, 0, 0.6], [0.18, 1.2, 0.05, 0, 0.6], [0.21, 1.72, 0.05, hat, 0.66], [-0.21, 1.72, 0.05, hat, 0.66]], [0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]), dot = (hat) => own([[-0.4, 1.64, 0, hat, 0.6], [0, 0.1, 0, 1, 0.45], [0.4, 1.64, 0, hat, 0.6]], [0, 1, 2]);
  RAW = PEOPLE.map((p) => { const hair = /s-(wave|clap|scarf|fists)|w-cup/.test(p.name) ? 5 : 2; return { ...p, near: get(p.near), mid: get(p.mid), far: far(hair), dot: dot(hair) }; }); return RAW; };

const HEAD = `attribute vec3 aCalm; attribute vec4 aO, aA; uniform float uCT, uIdle, uSync, uLook; uniform vec4 uJoy, uWave; uniform vec3 uHim;
`, BODY = `vec3 transformed = position; {
  // aO = place x, z, the way he looks, his size (below 0 = a flat one); aA = his own beat, when he jumps up, place along the stand, team
  float joy = aA.w < 0.5 ? uJoy.x : aA.w < 1.5 ? uJoy.y : aA.w < 2.5 ? uJoy.z : uJoy.w, th = aA.y * 0.75, up = smoothstep(th, th + 0.25, joy), w = abs(aA.z - uWave.x);
  up = max(up, uWave.y * (1.0 - smoothstep(uWave.z * 0.35, uWave.z, w))); float ph = aA.x * 6.2832 * (1.0 - uSync), sp = mix(4.4 + 2.6 * fract(aA.x * 7.3), 5.2, uSync), pump = 0.5 + 0.5 * sin(uCT * sp * 1.6 + ph * 3.0);
  transformed += aCalm * (1.0 - up * (1.0 - 0.24 * pump) - (1.0 - up) * 0.09 * pump * uIdle);
  float a = 0.0; if (uLook > 0.0) { a = atan(uHim.x - aO.x, uHim.z - aO.y) - aO.z; a = clamp(atan(sin(a), cos(a)), -0.85, 0.85) * uLook; } a += 0.10 * sin(uCT * 0.9 + ph) * uIdle;
  if (aO.w < 0.0) { float e = atan(cameraPosition.x - aO.x, cameraPosition.z - aO.y) - aO.z; e = atan(sin(e), cos(e)); if (abs(e) > 1.5708) e -= sign(e) * 3.14159; a += e - clamp(e, -0.85, 0.85); }   // the flat people (aO.w below 0) turn a little, so nobody is ever a thin line
  float c = cos(a), s = sin(a); vec2 q = transformed.xz - aO.xy; transformed.xz = aO.xy + vec2(q.x * c + q.y * s, q.y * c - q.x * s);
  transformed.y += (0.025 * uIdle + (0.36 + 0.10 * aA.y) * up) * abs(aO.w) * abs(sin(uCT * sp + ph)); }`;
// a dark hall: everybody is dimmed to uHall, and the light cones brighten those they touch (uSpot = x, z, radius, strength; uSpotC = colour). o.hall = the shared numbers, see makeHallLight()
const HALL = { head: 'uniform vec3 uHall; uniform vec4 uSpot[7]; uniform vec3 uSpotC[7];\n', at: (p) => ` { vec3 hl = uHall; for (int i = 0; i < 7; i++) hl += uSpotC[i] * uSpot[i].w * (1.0 - smoothstep(0.45, 1.0, distance(${p}, uSpot[i].xy) / uSpot[i].z)); vColor.rgb *= hl; }` };
export function makeHallLight(color = 0x8478c8) { return { uHall: { value: new THREE.Color(color) }, uSpot: { value: Array.from({ length: 7 }, () => new THREE.Vector4(0, 0, 1, 0)) }, uSpotC: { value: Array.from({ length: 7 }, () => new THREE.Color(1, 1, 1)) } }; }
// the same light for things that stand in the hall (tables, stands): inHall(toyMaterial('wood', { vertexColors: true, own: true }), light)
export function inHall(mat, H) { const f = mat.onBeforeCompile, k = mat.customProgramCacheKey ? mat.customProgramCacheKey() : ''; mat.onBeforeCompile = (sh, r) => { if (f) f.call(mat, sh, r); Object.assign(sh.uniforms, H); sh.vertexShader = HALL.head + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n#ifdef USE_INSTANCING\n vec4 hw = modelMatrix * instanceMatrix * vec4(transformed, 1.0);\n#else\n vec4 hw = modelMatrix * vec4(transformed, 1.0);\n#endif\n' + HALL.at('hw.xz')); }; mat.customProgramCacheKey = () => k + 'hall2'; return mat; }

export function makeCrowd(E, seats, o = {}) {
  const low = !!o.low, D = { near: low ? 0 : 12, mid: low ? 26 : 42, far: low ? 75 : 130, ...(o.dist || {}) }, SIDE = o.dist?.side ?? (low ? 8 : Math.max(16, D.near)), CELL = o.cell || 5, BLOCK = o.block || 18, W = raw(), winter = o.season === 'winter' ? 1 : 0, pal = typeof o.colors === 'object' ? o.colors : COLORS[o.colors || 'darts'];
  const plain = { ...PLAIN, ...(pal.plain || {}) }, skin = pal.skin || SKIN, hair = pal.hair || HAIR, legs = pal.legs || LEGS, share = pal.share ?? 0.8, T = pal.teams;
  const mine = W.map((p, i) => [p, i]).filter(([p]) => !!p.winter === !!winter), weight = { up: 24, wave: 20, clap: 22, scarf: 7, cup: 12, fists: 15, ...(o.poses || {}) }, sum = mine.reduce((a, [p]) => a + weight[p.pose], 0);
  const lin = new Map(), col = (h) => { if (!lin.has(h)) lin.set(h, new THREE.Color(h)); return lin.get(h); }, rnd = dice((o.seed || 1) * 7919 + 3), of = (L) => L[Math.floor(rnd() * L.length)];
  const FIX = [null, null, null, null, null, null, col(0xfff6e6), col(0x241c40), col(0x8a2140)];
  // who sits where: decided once, the same person near and far
  const P = seats.map((s) => { let r = rnd() * sum, k = mine[0][1]; for (const [p, i] of mine) { r -= weight[p.pose]; if (r <= 0) { k = i; break; } } const team = s.team ?? Math.floor(rnd() * T.length), t = rnd() < share ? { ...plain, ...T[team] } : plain, child = rnd() < (o.children ?? 0.16), sk = Math.pow(rnd(), 1.5);
    return { ...s, k, team, size: (child ? 0.70 + 0.12 * rnd() : 0.92 + 0.2 * rnd()) * (o.size || 1), ph: rnd(), th: rnd(), c: [col(skin[Math.floor(sk * skin.length)]), col(of(t.coat)), col(of(t.hat)), col(of(t.accent)), col(of(legs)), col(of(hair)), FIX[6], FIX[7], FIX[8]] }; });

  // ---------- the material: the toy plastic of the kit, plus the movement
  const U = { uCT: { value: 0 }, uIdle: { value: 1 }, uSync: { value: 0 }, uLook: { value: 0 }, uJoy: { value: new THREE.Vector4() }, uWave: { value: new THREE.Vector4(0, 0, 0.06, 0) }, uHim: { value: new THREE.Vector3() } };
  const mat = o.material || (o.toyMaterial ? o.toyMaterial('plastic', { vertexColors: true, cap: 0.05, rim: 0.14, own: true, keep: o.keep || 0 }) : new THREE.MeshLambertMaterial({ vertexColors: true })); mat.name = 'Crowd'; const f0 = mat.onBeforeCompile, k0 = mat.customProgramCacheKey ? mat.customProgramCacheKey() : '';
  mat.onBeforeCompile = (sh, r) => { if (f0) f0.call(mat, sh, r); Object.assign(sh.uniforms, U, o.hall || {}); sh.vertexShader = HEAD + (o.hall ? HALL.head : '') + sh.vertexShader.replace('#include <begin_vertex>', BODY + (o.hall ? HALL.at('aO.xy') : '')); }; mat.customProgramCacheKey = () => k0 + 'crowd1' + (o.hall ? 'h' : '');

  // ---------- one piece: the people of a cell or a block in one shape
  const build = (L, lod) => { let nv = 0, nt = 0, nf = 0; for (const p of L) { const g = W[p.k][lod]; nv += g.n; nt += g.f === g.nf ? g.f * 2 : g.f; nf += g.nf; } const A = { position: new Float32Array(nv * 3), normal: new Float32Array(nv * 3), color: new Float32Array(nv * 3), aCalm: new Float32Array(nv * 3), aO: new Float32Array(nv * 4), aA: new Float32Array(nv * 4) }, I = nv > 65535 ? new Uint32Array(nt * 3) : new Uint16Array(nt * 3); let v = 0, i = 0, b2 = nf * 3;   // (first everything seen from the front, then the backs: they are only drawn when the lens can see them)
    for (const p of L) { const g = W[p.k][lod], c = Math.cos(p.face), s = Math.sin(p.face), z = p.size;
      for (let j = 0; j < g.n; j++) { const a = j * 3, b = (v + j) * 3, d = (v + j) * 4, X = g.P[a] * z, Y = g.P[a + 1] * z, Q = g.P[a + 2] * z; A.position[b] = p.x + X * c + Q * s; A.position[b + 1] = p.y + Y; A.position[b + 2] = p.z - X * s + Q * c; const nx = g.N[a], nz = g.N[a + 2]; A.normal[b] = nx * c + nz * s; A.normal[b + 1] = g.N[a + 1]; A.normal[b + 2] = -nx * s + nz * c; const wx = g.W[a] * z, wz = g.W[a + 2] * z; A.aCalm[b] = wx * c + wz * s; A.aCalm[b + 1] = g.W[a + 1] * z; A.aCalm[b + 2] = -wx * s + wz * c;
        // light 0 .. 1 -> from the violet shadow over the colour itself to its light side
        const C = p.c[g.Z[j]], h = g.H[j], m = cl(h / 0.62), l = cl((h - 0.62) / 0.38) * 0.24; A.color[b] = C.r * (0.40 + 0.60 * m) * (1 - l) + l; A.color[b + 1] = C.g * (0.33 + 0.67 * m) * (1 - l) + l; A.color[b + 2] = C.b * (0.52 + 0.48 * m) * (1 - l) + l;
        A.aO[d] = p.x; A.aO[d + 1] = p.z; A.aO[d + 2] = p.face; A.aO[d + 3] = lod === 'near' ? z : -z; A.aA[d] = p.ph; A.aA[d + 1] = p.th; A.aA[d + 2] = p.u || 0; A.aA[d + 3] = p.team; }
      const n = g.nf * 3; for (let j = 0; j < n; j++) I[i++] = v + g.F[j]; if (g.f === g.nf) for (let j = 0; j < n; j += 3) { I[b2++] = v + g.F[j]; I[b2++] = v + g.F[j + 2]; I[b2++] = v + g.F[j + 1]; } else for (let j = n; j < g.f * 3; j++) I[b2++] = v + g.F[j]; v += g.n; }
    const G = new THREE.BufferGeometry(); for (const k in A) G.setAttribute(k, new THREE.BufferAttribute(A[k], k[1] === 'O' || k[1] === 'A' ? 4 : 3)); G.setIndex(new THREE.BufferAttribute(I, 1)); G.computeBoundingSphere(); G.boundingSphere.radius += 0.7;
    const M = new THREE.Mesh(G, mat); M.name = 'crowd_' + lod; M.castShadow = M.receiveShadow = false; M.userData.noCast = true; M.matrixAutoUpdate = false; M.visible = false; M.userData.tris = nt; M.userData.front = nf; root.add(M); return M; };
  const root = new THREE.Group(); root.name = 'crowd'; (o.parent || E.scene).add(root);
  const cut = (L, s) => { const m = new Map(); for (const p of L) { const k = Math.floor(p.x / s) + ',' + Math.floor(p.z / s); if (!m.has(k)) m.set(k, []); m.get(k).push(p); } return [...m.values()].map((L) => { const c = new THREE.Vector3(); for (const p of L) c.add(new THREE.Vector3(p.x, p.y + 0.9, p.z)); c.multiplyScalar(1 / L.length); let r = 0; for (const p of L) r = Math.max(r, Math.hypot(p.x - c.x, p.y + 0.9 - c.y, p.z - c.z)); let fx = 0, fz = 0; for (const p of L) { fx += Math.sin(p.face) / L.length; fz += Math.cos(p.face) / L.length; } const one = Math.hypot(fx, fz); return { L, c, r: r + 0.8, lv: {}, at: '', fx: fx / (one || 1), fz: fz / (one || 1), one: one > 0.95 }; }); };
  const blocks = cut(P, BLOCK); for (const b of blocks) b.cells = cut(b.L, CELL);
  // front: everybody in this piece looks more or less at the lens, so the backs can stay away
  const side = (b, e) => { if (!b.at) return; const m = b.lv[b.at], x = e.x - b.c.x, z = e.z - b.c.z, l = Math.hypot(x, z), f = b.one && l > b.r * 1.2 && (x * b.fx + z * b.fz) / l > 0.42 + 0.36 * U.uLook.value; b.n = f ? m.userData.front : m.userData.tris; m.geometry.setDrawRange(0, b.n * 3); };
  const show = (b, lod) => { if (b.at === lod) return; if (b.at) b.lv[b.at].visible = false; b.at = lod; if (lod) { b.lv[lod] ||= build(b.L, lod); b.lv[lod].visible = true; } };

  // ---------- every frame
  const eye = new THREE.Vector3(), joy = [0, 0, 0, 0], base = [0.14, 0.14, 0.14, 0.14], fr = new THREE.Frustum(), M4 = new THREE.Matrix4(), ball = new THREE.Sphere(); let wv = null, sing = 0, still = 0, held = 2.4; if (o.mood != null) base.fill(o.mood);
  const step = (v, to, dt) => v + (to - v) * Math.min(1, dt * 5), CR = { root, seats: P, material: mat, tris: 0, draws: 0, dist: D,   // (dist: may be changed while it runs, for a lens that looks at the people from close by)
    // the whole stand (or one team) jumps up: k 0 .. 1, it lasts `sec` and then calms down
    cheer(k = 1, team = null, sec = 2.4) { held = sec; for (let i = 0; i < 4; i++) if (team == null || team === i) joy[i] = Math.max(joy[i], k * (1 + 0.35)); },
    mood(k, team = null) { for (let i = 0; i < 4; i++) if (team == null || team === i) base[i] = k; },          // how lively they are all the time: 0 = all sit still, 0.14 = a few wave, 0.5 = half of them, 1 = all
    wave(sec = 5, times = 1) { wv = { t: 0, sec, times }; }, sing(on = true) { sing = on ? 1 : 0; }, hush(on = true) { still = on ? 1 : 0; if (on) joy.fill(0); },
    build(places = []) { for (const p of places) CR.pick(new THREE.Vector3(...p)); },          // builds the near people for these places of the lens while it loads (else each piece is built when it is first needed, about 1 ms)
    pick(e, frustum = null) { CR.tris = CR.draws = 0; for (const b of blocks) { const d = Math.max(0, e.distanceTo(b.c) - b.r), w = b.at || b.split ? 1.06 : 1; if (d > D.mid * w) { if (b.split) for (const c of b.cells) show(c, ''); b.split = false; show(b, d > D.far ? 'dot' : 'far'); side(b, e); } else { show(b, ''); b.split = true; for (const c of b.cells) { const dc = e.distanceTo(c.c) - c.r * 0.5, sx = e.x - c.c.x, sz = e.z - c.c.z, edge = Math.abs(sx * c.fx + sz * c.fz) < 0.55 * Math.hypot(sx, sz), R = edge ? SIDE : D.near; show(c, dc < R * (c.at === 'near' ? 1.08 : 1) ? 'near' : 'mid');   // (the middle people are flat: whoever is seen from the side gets the full shape sooner)
        side(c, e); } }
        if (frustum) for (const c of b.split ? b.cells : [b]) if (frustum.intersectsSphere(ball.set(c.c, c.r + 0.5))) { CR.tris += c.n; CR.draws++; } } },
    update(dt, camera, him = null) { U.uCT.value = (U.uCT.value + dt) % 3600; for (let i = 0; i < 4; i++) { joy[i] = Math.max(0, joy[i] - dt * 1.35 / held); U.uJoy.value.setComponent(i, step(U.uJoy.value.getComponent(i), still ? 0 : Math.max(base[i], Math.min(1, joy[i] * 1.6)), dt)); }
      U.uIdle.value = step(U.uIdle.value, still ? 0.12 : 1, dt); U.uSync.value = step(U.uSync.value, sing, dt); if (sing) for (let i = 0; i < 4; i++) U.uJoy.value.setComponent(i, Math.max(U.uJoy.value.getComponent(i), 0.6));
      if (wv) { wv.t += dt; const k = wv.t / wv.sec; if (k >= wv.times) { wv = null; U.uWave.value.y = 0; } else { U.uWave.value.x = (k * 1.16) % 1.16 - 0.08; U.uWave.value.y = 1; } }
      if (him) { U.uHim.value.copy(him); U.uLook.value = step(U.uLook.value, 1, dt); } else U.uLook.value = step(U.uLook.value, 0, dt);
      camera.updateMatrixWorld(); eye.setFromMatrixPosition(camera.matrixWorld); CR.pick(eye, fr.setFromProjectionMatrix(M4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse))); },
    dispose() { root.traverse((m) => { if (m.geometry) m.geometry.dispose(); }); root.removeFromParent(); mat.dispose(); } };
  return CR;
}
