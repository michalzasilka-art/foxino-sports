// THE CROWD for every game, second edition (Blender H, 23 Dec 2026): people like good vinyl toys. The page: CROWD-USE.md. The calls are those of toycrowd.js
//   import { makeCrowd, rows, table, bank, group, steps } from '/sports/toy/crowd/toycrowd2.js?v=3';
//   const CR = makeCrowd(E, seats, { toyMaterial, season: 'summer', colors: 'tennis', low });   await CR.ready;
//   every frame: CR.update(dt, camera, him);      CR.cheer(1);  CR.wave();  CR.sing(true);  CR.hush(true);
// How they are made: every person has real joints (hip, spine, shoulders, elbows, hands, knees), worked out in the vertex shader. On each limb lies a picture of a finely modelled piece (Blender, blender/fans),
// with the direction of its surface in it, so the game's own light, highlight and rim fall on round shapes. 11 pictures = 22 triangles for a person, no corner anywhere.
import * as THREE from '/penalty/lib/three.module.min.js';
import { FANS } from './fansdata.js?v=3';

const TAU = Math.PI * 2, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), dice = (a) => () => { a = (a * 16807) % 2147483647; return a / 2147483647; };

// ---------- colours. teams: who belongs together (seat.team, or by chance); share = how many of them wear the team's colours, the others wear `plain`
const LEGS = [0x2f3a78, 0x3d3566, 0x27305c, 0x4b5478, 0x5a4a6e];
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
      S.push({ x, y: ground ? ground(x, z) + base : g(1) + base + r * rise, z, face: look ? Math.atan2(look[0] - x, look[1] - z) : Math.atan2(g(3), g(4)), u: t / all, row: r, team: typeof team === 'function' ? team(t / all, r) : team }); } }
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

// a dark hall: everybody is dimmed to uHall, and the light cones brighten those they touch (uSpot = x, z, radius, strength; uSpotC = colour). o.hall = the shared numbers, see makeHallLight()
const HALL = { head: 'uniform vec3 uHall; uniform vec4 uSpot[7]; uniform vec3 uSpotC[7];\n', at: (p) => ` { vec3 hl = uHall; for (int i = 0; i < 7; i++) hl += uSpotC[i] * uSpot[i].w * (1.0 - smoothstep(0.45, 1.0, distance(${p}, uSpot[i].xy) / uSpot[i].z)); vColor.rgb *= hl; }` };
export function makeHallLight(color = 0x8478c8) { return { uHall: { value: new THREE.Color(color) }, uSpot: { value: Array.from({ length: 7 }, () => new THREE.Vector4(0, 0, 1, 0)) }, uSpotC: { value: Array.from({ length: 7 }, () => new THREE.Color(1, 1, 1)) } }; }
// the same light for things that stand in the hall (tables, stands): inHall(toyMaterial('wood', { vertexColors: true, own: true }), light)
export function inHall(mat, H) { const f = mat.onBeforeCompile, k = mat.customProgramCacheKey ? mat.customProgramCacheKey() : ''; mat.onBeforeCompile = (sh, r) => { if (f) f.call(mat, sh, r); Object.assign(sh.uniforms, H); sh.vertexShader = HALL.head + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n#ifdef USE_INSTANCING\n vec4 hw = modelMatrix * instanceMatrix * vec4(transformed, 1.0);\n#else\n vec4 hw = modelMatrix * vec4(transformed, 1.0);\n#endif\n' + HALL.at('hw.xz')); }; mat.customProgramCacheKey = () => k + 'hall2'; return mat; }

// ---------- the people's pictures: two sheets for each season (colour + cover; direction + where the game's colour goes), and a small table that says where each piece lies on them
// phones (and Low) take sheets of half the size: 7.9 MB on the graphics chip instead of 38
const SMALL = typeof screen !== 'undefined' && Math.min(screen.width, screen.height) < 600, SHEETS = {}, HV = [0, 30, 60, 90, 135, 180], TV = [0, 45, 90, 135, 180];
function sheet(season, low) {
  season = season === 'winter' && FANS.winter ? 'winter' : 'summer'; low = (low || SMALL) && FANS.low;
  const key = season + (low ? '-low' : ''); if (SHEETS[key]) return SHEETS[key];
  const D = FANS[season], S = (SHEETS[key] = { D, row: {}, cold: season === 'winter' }), url = (n) => new URL(`./${season}-${n}${low ? '-low' : ''}.webp?v=${FANS.v}`, import.meta.url).href;
  const rows = [], put = (name, cells, c) => { S.row[name] = rows.length; rows.push([...cells, ...Array(9 - cells.length).fill(cells[0]), [c[0], c[1], 0, 0], [...D.box[name[0] === 'h' ? name.slice(2) : name], 0]]); };
  for (const n in D.heads) put('h:' + n, [...HV.map((v) => D.cells[`h:${n}:${v}`]), ...[0, 30, 60].map((v) => D.cells[`j:${n}:${v}`])], [0, 0.045]);
  for (const n in D.torsos) { put('t:' + n, TV.map((v) => D.cells[`t:${n}:${v}`]), [0, 0.83]); rows[rows.length - 1][9] = D.torsos[n].slice(2, 6); }
  for (const k in D.cells) { const [a, n, v] = k.split(':'); if ((a === 'l' || a === 'p') && v === '0') put(a + ':' + n, D.cells[`l:${n}:90`] ? [0, 90, 180].map((q) => D.cells[`l:${n}:${q}`]) : [D.cells[k]], D.mid[a + ':' + n]); }
  for (const n in D.heads) if (D.mid['m:' + n]) put('m:' + n, [0, 45, 200, 245].map((v) => D.cells[`m:${n}:${v}`]), D.mid['m:' + n]);
  const A = new Float32Array(rows.length * 44); rows.forEach((r, i) => r.forEach((c, j) => A.set(c, i * 44 + j * 4)));
  S.cells = new THREE.DataTexture(A, 11, rows.length, THREE.RGBAFormat, THREE.FloatType); S.cells.needsUpdate = true;
  const load = (n) => new Promise((ok, no) => { const t = new THREE.TextureLoader().load(url(n), ok, undefined, no); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.anisotropy = low ? 1 : 4; if (low && n === 'b') { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; } S[n] = t; });
  S.ready = Promise.all([load('a'), load('b')]); return S;
}

// the order in which the pieces of one person are laid over each other: seen from the front, from the side, from behind. 0-3 legs (far shin, far thigh, near ...), 4-7 arms (far upper, far lower, near ...), 8 body, 9 head, 10 what he holds
// loadFans('summer', low): the sheets can already come while the game loads other things. makeCrowd() waits for the same ones: await CR.ready
export const loadFans = (season = 'summer', low = false) => sheet(season, low).ready;

const N = 11, HEAD = `uniform highp sampler2D uPeople, uCells; uniform float uCT, uIdle, uSync, uLook, uPPM, uCalm; uniform vec4 uJoy, uWave; uniform vec3 uHim, uKinds[9]; attribute float iId;
flat varying vec4 vCa, vCb; flat varying vec4 vC1; flat varying vec3 vC2, vC3, vR, vU; flat varying vec4 vPar, vWd; varying vec2 vLoc;
const float LU = 0.26, LF = 0.28, LT = 0.28, LS = 0.30, PI9 = 3.14159265;
const int FRONT[11] = int[11](0, 1, 2, 3, 9, 8, 4, 5, 6, 7, 10), SIDE[11] = int[11](0, 1, 2, 3, 4, 5, 9, 8, 6, 7, 10), BACK[11] = int[11](0, 1, 2, 3, 10, 5, 4, 7, 6, 8, 9);
const int FF[6] = int[6](11, 9, 8, 5, 7, 10), FS[6] = int[6](11, 5, 9, 8, 7, 10), FB[6] = int[6](11, 10, 5, 7, 8, 9);      // (people far away: both legs in one picture, straight arms)
vec4 who(int k) { int i = int(iId + 0.5); return texelFetch(uPeople, ivec2((i % 56) * 9 + k, i / 56), 0); }
vec3 bend(vec3 S, vec3 T, vec3 pole, float a, float b) {   // where the elbow (the knee) is
  vec3 d = T - S; float l = clamp(length(d), 0.05, a + b - 0.004), h = (a * a - b * b + l * l) / (2.0 * l); d = normalize(d); vec3 p = normalize(pole - d * dot(pole, d)); return S + d * h + p * sqrt(max(0.0, a * a - h * h)); }
float wid(float a, float r) { float c = cos(a); return sqrt(mix(r * r, 1.0, c * c)); }      // how wide a body looks from the side a, r = its depth : its width
float win(float w, float a, float b, float s) { return smoothstep(a, a + s, w) * (1.0 - smoothstep(b - s, b, w)); }
`, BODY = `vec3 transformed; {
  // place + face | size, beat, when he jumps up, place along the stand | team, head, body, what he does | size of the head, sleeve, legs, sits | colours: coat, hat, legs, skin (their 4th: shoes)
  vec4 p0 = who(0), p1 = who(1), p2 = who(2), p3 = who(3), p4 = who(4), p5 = who(5), p6 = who(6), p7 = who(7), p8 = who(8);        // p8: his hair, his row (0 = the first)
  float ph = p1.y, th = p1.z, PH = ph * 6.2832 * (1.0 - uSync), hs = p3.x, joy = p2.x < 0.5 ? uJoy.x : p2.x < 1.5 ? uJoy.y : p2.x < 2.5 ? uJoy.z : uJoy.w, wv = abs(p1.w - uWave.x); int k = int(p2.w + 0.5);
  float up = smoothstep(th * 0.75, th * 0.75 + 0.25, joy); up = max(up, uWave.y * (1.0 - smoothstep(uWave.z * 0.35, uWave.z, wv)));
  float sp = mix(0.88 + 0.3 * fract(ph * 7.3), 1.0, uSync), beat = uCT * sp * 5.2 + PH, s1 = sin(beat), c1 = cos(beat), slow = sin(uCT * 0.9 + PH), slow2 = sin(uCT * 0.63 + PH * 1.7);
  // each has a time of his own for a small thing: a wave, some clapping, a handful of popcorn
  float w = fract(uCT / (6.5 + 5.0 * fract(ph * 5.3)) + ph), g = win(w, 0.02, 0.52, 0.07) * uIdle * (1.0 - up), q = fract(uCT * 1.32 * sp + ph * (1.0 - uSync)), air = clamp(q / 0.66, 0.0, 1.0), leap = up * (fract(th * 7.7) < 0.55 ? 1.0 : 0.25);
  float hop = 4.0 * air * (1.0 - air) * leap * (0.13 + 0.13 * th), land = sin(PI9 * clamp((q - 0.58) / 0.42, 0.0, 1.0)) * 0.075 * up, sit = p3.w * (1.0 - smoothstep(0.05, 0.45, up));
  float lean = 0.035 * slow * uIdle + 0.14 * uSync * sin(uCT * 2.6), look = 0.0; if (uLook > 0.0) { look = atan(uHim.x - p0.x, uHim.z - p0.z) - p0.w; look = clamp(atan(sin(look), cos(look)), -1.1, 1.1) * uLook; }
  float yaw = p0.w + look * 0.45 + 0.07 * slow2 * uIdle, turn = look * 0.55 + 0.16 * slow * uIdle * (1.0 - up), cy = cos(yaw), sy = sin(yaw);
  vec3 eye = (cameraPosition - p0.xyz) / p1.x; eye = vec3(eye.x * cy - eye.z * sy, eye.y, eye.x * sy + eye.z * cy);          // the lens, in his own space: x = his left, z = ahead
  // ---- the joints
  vec3 hip = vec3(0.025 * slow * uIdle + 0.05 * uSync * sin(uCT * 2.6), 0.66 - land - 0.10 * sit + hop, -0.27 * sit), ax = normalize(vec3(-lean, 1.0, 0.10 * sit - 0.05 * up + 0.03 * slow2 * uIdle)), sd = normalize(vec3(1.0, lean, 0.0));
  vec3 neck = hip + ax * 0.44, sL = hip + ax * 0.355 + sd * 0.200, sR = hip + ax * 0.355 - sd * 0.200, X = vec3(-1, 1, 1);
  float clap = 0.5 + 0.5 * sin(uCT * (8.5 + 2.0 * fract(ph * 3.1)) + PH);
  vec3 rest = vec3(0.075, -0.50 + 0.19 * sit, 0.06 + 0.22 * sit), hL = sL + rest + vec3(0.0, 0.0, 0.03 * slow), hR = sR + rest * X - vec3(0.0, 0.0, 0.03 * slow), pL = vec3(0.75, -0.6, -0.5), pR = pL * X;
  vec3 cl0 = neck + vec3(0.030 + 0.10 * clap, -0.10 + 0.02 * slow, 0.27), cl1 = cl0 * X + vec3(2.0 * neck.x, 0, 0), upL = sL + vec3(0.16 + 0.05 * s1, 0.50 + 0.03 * c1, 0.05), upR = sR + vec3(-0.16 + 0.05 * s1, 0.50 - 0.03 * c1, 0.05), aL = hL, aR = hR, bL = upL, bR = upR, hipL = vec3(0.235, -0.355, 0.06);
  if (k == 0) { aL = mix(hL, cl0, g); aR = mix(hR, cl1, g); }                                                                    // claps, then both arms high
  else if (k == 1) { aL = mix(hL, cl0, g); aR = mix(hR, cl1, g); bL = neck + vec3(0.03 + 0.15 * clap, 0.53, 0.07); bR = neck + vec3(-0.03 - 0.15 * clap, 0.53, 0.07); }   // claps over the head
  else if (k == 2) { aR = mix(hR, sR + vec3(-0.17 + 0.09 * s1, 0.42, 0.08), g); bL = sL + hipL; }                                 // waves, the other hand on the hip
  else if (k == 3) { aL = mix(hL, cl0 + vec3(0.02, -0.06, 0.0), g); aR = mix(hR, cl1 + vec3(-0.02, -0.06, 0.0), g); bL = sL + vec3(0.12, mix(0.24, 0.55, 0.5 + 0.5 * s1), 0.12); bR = sR + vec3(-0.12, mix(0.24, 0.55, 0.5 - 0.5 * s1), 0.12); }   // fists, one after the other
  else if (k == 4) { aR = mix(sR + vec3(-0.10, -0.16, 0.30), sR + vec3(-0.13 + 0.07 * s1, 0.40, 0.10), g); bR = sR + vec3(-0.10 + 0.11 * s1, 0.46, 0.08); }   // the foam hand
  else if (k == 5) { aR = sR + vec3(-0.10, -0.10 + 0.02 * slow, 0.30); bR = sR + vec3(-0.15 + 0.06 * s1, 0.38, 0.14); bL = mix(hL, upL, 0.8); }               // the flag
  else if (k == 6) { aL = neck + vec3(0.285, -0.17 + 0.10 * g, 0.22); aR = neck + vec3(-0.285, -0.17 + 0.10 * g, 0.22); bL = neck + vec3(0.32, 0.50 + 0.03 * s1, 0.05); bR = neck + vec3(-0.32, 0.50 - 0.03 * s1, 0.05); }   // the scarf
  else if (k == 7) { float e = win(fract(uCT / 2.6 + ph), 0.15, 0.62, 0.16) * uIdle; aL = neck + vec3(0.075, -0.24, 0.235); aR = neck + mix(vec3(-0.03, -0.10, 0.25), vec3(-0.045, 0.135, 0.255), e); bL = aL + vec3(0.05, 0.05, 0.0);
    #ifdef FAN_COLD
      aL = neck + mix(vec3(0.075, -0.22, 0.235), vec3(0.075, 0.075, 0.275), e); aR = aL * X + vec3(2.0 * neck.x, 0.0, 0.0);
    #endif
    }   // popcorn, or a mug of cocoa
  else if (k == 8) { float e = 1.0 - g * 0.9; aL = neck + mix(vec3(0.07, -0.12, 0.25), vec3(0.062, 0.262 * hs, 0.30), e); aR = neck + mix(vec3(-0.07, -0.12, 0.25), vec3(-0.062, 0.262 * hs, 0.30), e); }   // binoculars
  else { aL = mix(hL, sL + hipL, 0.8); aR = mix(hR, sR + vec3(-0.02, 0.05, 0.50), g); }                                           // points at the ball
  hL = mix(aL, bL, up); hR = mix(aR, bR, up); float rl = smoothstep(-0.1, 0.3, hL.y - sL.y), rr9 = smoothstep(-0.1, 0.3, hR.y - sR.y); sL.y += 0.05 * rl; sR.y += 0.05 * rr9;      // (a raised arm lifts its shoulder, the elbow goes out)
  pL = mix(pL, vec3(1.0, 0.1, -0.25), rl); pR = mix(pR, vec3(-1.0, 0.1, -0.25), rr9); float sL9 = 1.0 + rl * (0.13 + 0.7 * (hs - 1.0)), sR9 = 1.0 + rr9 * (0.13 + 0.7 * (hs - 1.0));      // (a raised arm is a little longer: a toy's big head is in the way)
  vec3 eL = bend(sL, hL, pL, LU * sL9, LF * sL9), eR = bend(sR, hR, pR, LU * sR9, LF * sR9); hL = eL + normalize(hL - eL) * LF * sL9; hR = eR + normalize(hR - eR) * LF * sR9;
  // ---- which piece is this corner on
  vec3 E0 = normalize(eye - vec3(hip.x, 1.0, hip.z)); float lens = atan(E0.x, E0.z), al = abs(lens), nr = lens >= 0.0 ? 1.0 : -1.0;   // (nr: the lens stands at his left = 1)
  int slot = int(position.z + 0.5), row = 0, ca = 0, cb = 0; bool away = slot > 19; if (away) slot -= 20; int part = slot > 19 ? 12 : away ? (al < 0.85 ? FF[slot] : al < 1.95 ? FS[slot] : FB[slot]) : al < 0.85 ? FRONT[slot] : al < 1.95 ? SIDE[slot] : BACK[slot]; vec2 cn = position.xy;
  float bias = 0.012 * float(slot), my = 1.0, L = 0.0, mx = 0.0, big = 1.0; vec3 O = vec3(0), U = vec3(0, 1, 0), Wx = vec3(0), A = vec3(0), B = vec3(0), P, W, Fd; bool show = true, wide = true; vec4 par = vec4(0), G = vec4(0); vec2 iw = vec2(0); vWd = vec4(0.225); vec3 C1 = p4.rgb, C2 = vec3(1.0), C3 = vec3(-1.0);
  if (part < 4) { float s = part < 2 ? -nr : nr; bool thigh = part == 1 || part == 3; wide = false;
    vec3 H = hip + vec3(0.088 * s, 0.0, 0.0), F = vec3((0.105 + 0.03 * fract(ph * 9.0)) * s, 0.08 + hop, 0.02 * s * slow2), K = bend(H, F, vec3(0.25 * s, 0.0, 1.0), LT, LS); F = K + normalize(F - K) * LS;
    A = thigh ? H : K; B = thigh ? K : F; L = thigh ? LT : LS; if (thigh) bias -= 0.17 * (1.0 - sit); vec3 kd = uKinds[int(p3.z + 0.5)]; row = int((thigh ? kd.x : kd.y) + 0.5); my = s; C1 = p6.rgb; C2 = p7.rgb;
    if (!thigh) { ca = cb = al < 0.8 ? 0 : al < 2.35 ? 1 : 2; if (ca == 1) my = nr; if (p3.z > 0.5) C1 = vec3(p4.w, p5.w, p6.w); else C2 = vec3(1.0);
    #ifdef FAN_COLD
      C3 = vec3(1.0); if (p3.z > 0.5) { C2 = C1; C1 = p6.rgb; }
    #endif
    } }
  else if (part < 8) { float s = part < 6 ? -nr : nr; bool ua = part == 4 || part == 6; wide = false; vec3 S = s > 0.0 ? sL : sR, El = s > 0.0 ? eL : eR, H = s > 0.0 ? hL : hR; A = ua || away ? S : El; B = ua ? El : H; L = ua ? LU : LF; C2 = p7.rgb; my = al < 1.6 ? s : -s;
    bool fist = k == 3 || k == 6 || k == 8 || ((k == 4 || k == 5) && s < 0.0); vec3 kd = ua ? uKinds[3] : fist ? uKinds[5] : uKinds[4]; row = int((p3.y > 0.5 ? kd.y : kd.x) + 0.5); }
  else if (part == 8) { row = int(p2.z + 0.5); G = texelFetch(uCells, ivec2(9, row), 0); O = hip - ax * 0.66; U = ax; float a = al * 4.0 / PI9; ca = int(min(floor(a), 3.0)); cb = ca + 1; mx = a - float(ca); par = vec4((a - float(ca)) * PI9 / 4.0, (a - float(cb)) * PI9 / 4.0, 0.0, 1.0); my = nr; bias += 0.10 * sin(al);
    vec2 rr = G.zw; vWd = vec4(vec2(wid(float(ca) * PI9 / 4.0, rr.x), wid(float(ca) * PI9 / 4.0, rr.y)) * G.xy, vec2(wid(float(cb) * PI9 / 4.0, rr.x), wid(float(cb) * PI9 / 4.0, rr.y)) * G.xy); iw = 1.0 / (G.xy * vec2(wid(al, rr.x), wid(al, rr.y))); G = vec4(0.0, 0.83, 0.0, 0.0); }
  else if (part == 9) { row = int(p2.y + 0.5); C1 = p5.rgb; big = hs; U = normalize(ax - vec3(lean * 1.2 + 0.05 * slow2 * uIdle + 0.07 * up * s1, 0.0, 0.0)); O = neck + ax * 0.02 + U * 0.245 * hs;
    vec3 e = normalize(eye - O); float a = atan(e.x, e.z) - turn; a = atan(sin(a), cos(a)); my = a >= 0.0 ? 1.0 : -1.0; a = abs(a) * 180.0 / PI9; float f = a < 90.0 ? a / 30.0 : 3.0 + (a - 90.0) / 45.0; ca = int(min(floor(f), 4.0)); cb = ca + 1; mx = f - float(ca);
    float ga = ca < 3 ? 30.0 * float(ca) : 90.0 + 45.0 * float(ca - 3), gb = cb < 3 ? 30.0 * float(cb) : 90.0 + 45.0 * float(cb - 3); par = vec4(radians(a - ga), radians(a - gb), 1.0, 1.0); iw = vec2(1.0 / 0.225);
    if (up > 0.35 || (g > 0.5 && k != 7 && k != 8)) { if (ca < 3) ca += 6; if (cb < 3) cb += 6; } }                                  // (a big laugh when he cheers)
  else if (part == 12) { row = int(abs(p7.w) + 0.5); ca = cb = (al < 0.4 ? 0 : 1) + (up > 0.45 ? 2 : 0); my = nr; big = 6.0; bias = 0.0; O = vec3(0.0, hop - land * 0.6, 0.0); U = normalize(vec3(-lean - 0.05 * up * s1, 1.0, 0.0)); C3 = p7.w < 0.0 ? p5.rgb : p8.rgb; }      // the mini: a whole person, two triangles
  else if (part == 11) { row = int(uKinds[8][int(p3.z + 0.5)] + 0.5); ca = cb = al < 0.8 ? 0 : al < 2.35 ? 1 : 2; if (ca == 1) my = nr; bias -= 0.04 * (1.0 - sit); O = hip; U = vec3(0.0, (hip.y - hop) / 0.66, 0.0); C1 = p6.rgb; C3 = vec3(1.0); vec3 shoe = vec3(p4.w, p5.w, p6.w);
    #ifdef FAN_COLD
      if (p3.z > 0.5) C2 = shoe;
    #else
      if (p3.z > 0.5) { C2 = p7.rgb; C3 = shoe; }
    #endif
  }
  else if (k < 4 || k > 8) show = false;
  else { vec3 kd = k < 7 ? uKinds[6] : uKinds[7]; row = int((k == 4 || k == 7 ? kd.x : k == 5 || k == 8 ? kd.y : kd.z) + 0.5); if (k == 4) C1 = p5.rgb; vec3 fd = normalize(hR - eR); bias += 0.05;
    if (k == 4) { O = hR - fd * 0.03; U = normalize(fd + vec3(0.0, 0.35, 0.0)); } else if (k == 5) { O = hR; U = normalize(vec3(0.34 * c1 * (0.35 + 0.65 * up) - 0.07, 1.0, 0.12)); my = -1.0; } else if (k == 7) { O = hL + vec3(-0.075, 0.02, 0.05); U = ax; } else if (k == 8) { O = (hL + hR) * 0.5 + vec3(0.0, 0.02, 0.02); U = ax; } else { O = (hL + hR) * 0.5; Wx = hL - hR; } }
  vec4 Ca = texelFetch(uCells, ivec2(ca, row), 0), Cb = texelFetch(uCells, ivec2(cb, row), 0); if (part != 8) G = texelFetch(uCells, ivec2(9, row), 0); vec3 bx = texelFetch(uCells, ivec2(10, row), 0).xyz; float zz = mix(bx.y, bx.z, cn.y), z = G.y + zz, x = cn.x * 2.0 * bx.x; vLoc = vec2(x * my, zz);   // cn.x: -0.5 .. 0.5, cn.y: 0 (foot of the picture) .. 1
  if (wide) { vec3 e = normalize(eye - O - (part == 8 ? ax * 0.85 : vec3(0.0))); if (dot(Wx, Wx) > 0.0) { W = normalize(Wx - e * dot(Wx, e)); if (e.z < 0.0) W = -W; U = cross(e, W); x *= length(Wx) / 0.80; } else W = normalize(cross(U, e)); Fd = cross(W, U); P = O + (U * z + W * (x + G.x * my)) * big; }
  else { vec3 D = B - A, e = normalize(eye - (A + B) * 0.5), Dp = D - e * dot(D, e); float lp = length(Dp), s = -z; Dp = lp > 1e-4 ? Dp / lp : vec3(0, -1, 0); W = cross(e, Dp); P = (s < 0.0 ? A + Dp * s : s > L ? B + Dp * (s - L) : A + D * (s / L)) + W * (x + G.x * my); U = -normalize(D); Fd = cross(W, U); if (dot(Fd, e) < 0.3) { U = -Dp; Fd = e; } }
  vCa = Ca; vCb = vec4(Cb.xy, iw); vPar = par; vPar.z += 10.0 * floor(smoothstep(0.22, 0.78, mx) * 100.0);
  float gl = mix(0.62, 1.0, smoothstep(-0.1, 0.95, P.y)); vec3 dim = vec3(gl, gl * 0.97, mix(gl, 1.0, 0.25));      // (less light down between the rows)
  #ifdef FAN_HALL
    { vec3 hl = uHall; for (int i = 0; i < 7; i++) hl += uSpotC[i] * uSpot[i].w * (1.0 - smoothstep(0.45, 1.0, distance(p0.xz, uSpot[i].xy) / uSpot[i].z)); dim *= hl; }
  #endif
  vC1 = vec4(C1 * dim, uCalm * smoothstep(1.4, 4.4, p8.w)); vC2 = C2 * dim; vC3 = part == 9 ? p8.rgb * dim : C3.x < 0.0 ? (vC1.rgb + vC2) * 0.5 : C3 * dim; P += normalize(eye - P) * bias; if (!show) P = vec3(0.0); P *= p1.x; transformed = vec3(P.x * cy + P.z * sy, P.y, P.z * cy - P.x * sy) + p0.xyz;
  mat3 Y = mat3(cy, 0.0, -sy, 0.0, 1.0, 0.0, sy, 0.0, cy), VM = mat3(viewMatrix); vR = VM * (Y * (W * my)); vU = VM * (Y * U); }`,
FHEAD = `#ifdef FAN_HALF
#define EDGE 2.0
#else
#define EDGE 1.0
#endif
uniform sampler2D uSheetA, uSheetB; uniform float uPPM; uniform vec2 uSheet; uniform vec3 uHaze; flat varying vec4 vCa, vCb; flat varying vec4 vC1; flat varying vec3 vC2, vC3, vR, vU; flat varying vec4 vPar, vWd; varying vec2 vLoc; vec3 fanN;
// a picture taken from 30 degrees away still fits: every point is moved as far as it would travel on a ball (the head) or a barrel (the body); the outline stays the outline
vec2 fanAt(vec2 c, float d, float kd, vec2 l, vec2 w) {
  float x = l.x; if (vPar.w > 0.0) { float m = kd > 0.5 ? 0.0 : 1.0 - smoothstep(-0.13, 0.01, l.y), q = x * mix(vCb.z, vCb.w, m), y = kd > 0.5 ? (l.y + 0.025) / 0.235 : 0.0; x = mix(w.x, w.y, m) * (q + sin(d) * max(0.0, 1.0 - q * q - y * y)); }
  return (c + clamp(vec2(vCa.z * 0.5 + x * uPPM, vCa.w * 0.5 - l.y * uPPM), vec2(EDGE), vCa.zw - EDGE)) / uSheet; }
`, FBODY = `{ float mm = floor(vPar.z / 10.0) / 100.0, kd = mod(vPar.z, 10.0); vec2 ua = fanAt(vCa.xy, vPar.x, kd, vLoc, vWd.xy), ub = fanAt(vCb.xy, vPar.y, kd, vLoc, vWd.zw);
  #ifndef FAN_LOW
    vec4 a = texture2D(uSheetA, ua); vec3 b = vec3(texture2D(uSheetB, ua, 1.6).rg, texture2D(uSheetB, ua).b); if (vPar.w > 0.0) { a = mix(a, texture2D(uSheetA, ub), mm); b = mix(b, vec3(texture2D(uSheetB, ub, 1.6).rg, texture2D(uSheetB, ub).b), mm); }   // (the direction a little blurred: a head has no grid of picture blocks on it)
  #else
    if (vPar.w > 0.0 && mm > 0.5) ua = ub; vec4 a = texture2D(uSheetA, ua); vec3 b = texture2D(uSheetB, ua).rgb;
  #endif
  float cover = clamp((a.a - 0.5) / max(fwidth(a.a), 0.02) + 0.5, 0.0, 1.0); if (cover < 0.04) discard;            // (a tight edge, one pixel wide at any distance: what lies behind is never drawn)
  vec3 c = a.rgb / max(a.a, 0.05); c = c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878); float k9 = b.z * 2.0 - 1.0; c *= vC2 * max(0.0, -k9) + vC3 * (1.0 - abs(k9)) + vC1.rgb * max(0.0, k9);     // mask 0: its own colour, 1/2: the hair, 1: the game's colour
  diffuseColor.rgb = mix(c, uHaze, 0.34 * vC1.w) * (1.0 - 0.26 * vC1.w); diffuseColor.a = cover; vec2 n = (b.xy * 2.0 - 1.0) * (1.0 - 0.35 * vC1.w); fanN = vec3(n, sqrt(max(0.02, 1.0 - dot(n, n)))); }`;

export function makeCrowd(E, seats, o = {}) {
  const low = !!o.low, S = sheet(o.season, low), D = S.D, pal = typeof o.colors === 'object' ? o.colors : COLORS[o.colors || 'darts'], plain = { ...PLAIN, ...(pal.plain || {}) }, legs = pal.legs || LEGS, share = pal.share ?? 0.8, T = pal.teams;
  const rnd = dice((o.seed || 1) * 7919 + 3), of = (L) => L[Math.floor(rnd() * L.length)], lin = new Map(), col = (h) => { if (!lin.has(h)) lin.set(h, new THREE.Color(h)); return lin.get(h); };
  const HN = Object.keys(D.heads), kids = HN.filter((n) => D.heads[n][1]), grown = HN.filter((n) => !D.heads[n][1]), TN = Object.keys(D.torsos), oldies = ['cardigan', 'polo', 'shirt', 'wrap', 'toggle', 'parka', 'jumper'].filter((n) => D.torsos[n]);
  const KINDS = { 0: 24, 1: 16, 2: 14, 3: 12, 4: 5, 5: 5, 6: 7, 7: 6, 8: 4, 9: 7, ...(o.kinds || {}) }, sum = Object.values(KINDS).reduce((a, b) => a + b, 0), near = new Map(), CS = 4.5, key = (x, z) => Math.floor(x / CS) + ',' + Math.floor(z / CS);
  const levels = [...new Set(seats.map((s) => Math.round(s.y * 10)))].sort((a, b) => a - b), rowOf = (s) => s.row ?? (levels.length < 40 && levels.length < seats.length / 4 ? levels.indexOf(Math.round(s.y * 10)) : 0);
  // of all the faces (hair colours, shirts) the one whose twin sits farthest away; a little chance on top
  const far = (L, N, same) => { let best = L[0], top = -1; for (const c of L) { let d = 4.5; for (const q of N) if (same(q.p, c)) d = Math.min(d, q.d); d += rnd() * 1.1; if (d > top) { top = d; best = c; } } return best; };
  // who sits where: decided once
  const P = seats.map((s, i) => {
    const KD = s.kinds || KINDS; let r = rnd() * (s.kinds ? Object.values(KD).reduce((a, b) => a + b, 0) : sum), k = 0; for (const q in KD) { r -= KD[q]; if (r <= 0) { k = +q; break; } }   // (a seat may bring its own shares)
    const team = s.team ?? Math.floor(rnd() * T.length), t = rnd() < share ? { ...plain, ...T[team] } : plain, child = kids.length > 0 && rnd() < (o.children ?? 0.2), B = []; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const p of near.get(key(s.x + a * CS, s.z + b * CS)) || []) B.push({ p, d: Math.hypot(p.x - s.x, p.z - s.z) });
    const head = far(child ? kids : grown, B, (p, h) => p.head === h), hair = far(D.heads[head][3], B, (p, h) => p.head === head && p.hair === h), body = far(D.heads[head][2] && oldies.length ? oldies : TN, B, (p, b) => p.body === b), hats = rnd() < 0.4 ? [...plain.hat, ...plain.accent, ...t.accent] : t.hat;
    const c = { coat: far(t.coat, B, (p, h) => p.c.coat === h && p.body === body), accent: of(t.accent), legs: of(legs) }; c.mitt = far([...t.accent, ...plain.accent, ...t.hat].filter((h) => h !== c.coat), B, (p, h) => p.c.mitt === h); c.hat = far(hats.length > 1 ? hats.filter((h) => h !== c.coat) : hats, B, (p, h) => p.head === head && p.c.hat === h);
    const p = { ...s, fx: Math.sin(s.face), fz: Math.cos(s.face), i, k, team, head, hair, body, child, row: rowOf(s), size: (child ? 0.72 + 0.1 * rnd() : 0.98 + 0.16 * rnd()) * (o.size || 1), hs: child ? 1.2 : 1, ph: rnd(), th: rnd(), sit: s.sit ? (rnd() < (o.sit ?? 0.5) ? 1 : 0) : 0, c }, at = key(s.x, s.z); if (!near.has(at)) near.set(at, []); near.get(at).push(p); return p; });
  const NP = P.length, TW = 504, TH = Math.max(1, Math.ceil(NP / 56)), W = new Float32Array(TW * TH * 4), white = new THREE.Color(0xf6f2ff), V3 = (...a) => new THREE.Vector3(...a), R = (n) => S.row[n] ?? 0;
  P.forEach((p, i) => { const [sl, lg] = D.torsos[p.body], C = col(p.c.coat), H = col(p.c.hat), L = lg === 'denim' ? col(0x3f62b4) : col(p.c.legs), K = col(S.cold ? p.c.mitt : D.heads[p.head][0]), I = col(p.hair ?? p.c.hat), sh = rnd() < 0.5 ? white : col(p.c.accent);
    W.set([p.x, p.y, p.z, p.face, p.size, p.ph, p.th, p.u || 0, p.team, R('h:' + p.head), R('t:' + p.body), p.k, p.hs, sl === 'long' ? 1 : 0, lg === 'shorts' ? 1 : lg === 'bare' ? 2 : 0, p.sit, C.r, C.g, C.b, sh.r, H.r, H.g, H.b, sh.g, L.r, L.g, L.b, sh.b, K.r, K.g, K.b, R('m:' + p.head) * (D.heads[p.head][4] ? -1 : 1), I.r, I.g, I.b, p.row], (Math.floor(i / 56) * TW + (i % 56) * 9) * 4); });
  const people = new THREE.DataTexture(W, TW, TH, THREE.RGBAFormat, THREE.FloatType); people.needsUpdate = true;
  // ---------- the material: the toy plastic of the kit; its colour, cover and roundness come from the pictures, the movement from the vertex shader
  const U = { uCT: { value: 0 }, uCalm: { value: o.calm ?? 0.5 }, uHaze: { value: new THREE.Color(o.haze ?? 0x7a68c4) }, uIdle: { value: 1 }, uSync: { value: 0 }, uLook: { value: 0 }, uJoy: { value: new THREE.Vector4() }, uWave: { value: new THREE.Vector4(0, 0, 0.06, 0) }, uHim: { value: V3() }, uPeople: { value: people }, uCells: { value: S.cells }, uSheetA: { value: S.a }, uSheetB: { value: S.b }, uPPM: { value: D.ppm }, uSheet: { value: new THREE.Vector2(D.w, D.h) },
    uKinds: { value: [V3(R('l:th_long'), R('l:sh_long')), V3(R('l:th_shorts'), R('l:sh_bare')), V3(R('l:th_bare'), R('l:sh_bare')), V3(R('l:ua_short'), R('l:ua_long')), V3(R('l:fa_bare'), R('l:fa_long')), V3(R('l:fa_bare_fist'), R('l:fa_long_fist')), V3(R('p:foam'), R('p:flag'), R('p:scarf')), V3(R('p:popcorn'), R('p:binoculars')), V3(R('l:pair_long'), R('l:pair_shorts'), R('l:pair_bare'))] } };
  const mat = o.material || (o.toyMaterial ? o.toyMaterial('plastic', { cap: 0.16, rim: 0.2, own: true, keep: o.keep || 0 }) : new THREE.MeshLambertMaterial()); mat.name = 'Crowd'; mat.transparent = false; mat.alphaToCoverage = true; mat.side = THREE.DoubleSide; mat.forceSinglePass = true;
  mat.blending = THREE.CustomBlending; mat.blendSrc = THREE.OneFactor; mat.blendDst = THREE.ZeroFactor; mat.blendSrcAlpha = THREE.ZeroFactor; mat.blendDstAlpha = THREE.OneFactor;      // (the page behind the canvas never shines through)
 
  mat.defines = { ...(mat.defines || {}), ...(low ? { FAN_LOW: '' } : {}), ...(low || SMALL ? { FAN_HALF: '' } : {}), ...(S.cold ? { FAN_COLD: '' } : {}), ...(o.hall ? { FAN_HALL: '' } : {}) }; const f0 = mat.onBeforeCompile, k0 = mat.customProgramCacheKey ? mat.customProgramCacheKey() : '';
  mat.onBeforeCompile = (sh, r) => { if (f0) f0.call(mat, sh, r); Object.assign(sh.uniforms, U, o.hall || {}); sh.vertexShader = (o.hall ? HALL.head : '') + HEAD + sh.vertexShader.replace('#include <begin_vertex>', BODY); sh.fragmentShader = FHEAD + sh.fragmentShader.replace('#include <color_fragment>', FBODY).replace('#include <normal_fragment_begin>', 'vec3 vF9 = cross(vR, vU); if (dot(vF9, vViewPosition) < 0.0) vF9 = -vF9; vec3 normal = normalize(vR * fanN.x + vU * fanN.y + vF9 * fanN.z), nonPerturbedNormal = normal;'); }; mat.customProgramCacheKey = () => k0 + 'fans1' + (o.hall ? 'h' : '');

  // ---------- one shape for everybody, drawn once with a list of who is in the picture, the nearest first (after all other solid things, so nobody is painted who stands behind something)
  const root = new THREE.Group(); root.name = 'crowd'; (o.parent || E.scene).add(root); const shape = (n, z0) => { const pos = [], idx = [], G = new THREE.InstancedBufferGeometry(); for (let s = n - 1; s >= 0; s--) { pos.push(-0.5, 0, z0 + s, 0.5, 0, z0 + s, 0.5, 1, z0 + s, -0.5, 1, z0 + s); const v = (n - 1 - s) * 4; idx.push(v, v + 1, v + 2, v, v + 2, v + 3); }
    G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => (i % 3 === 2 ? 1 : 0)), 3)); G.setIndex(idx); const ids = new THREE.InstancedBufferAttribute(new Float32Array(Math.max(1, NP)), 1); ids.setUsage(THREE.DynamicDrawUsage); G.setAttribute('iId', ids); G.instanceCount = 0;
    const M = new THREE.Mesh(G, mat); M.name = z0 > 39 ? 'crowd_mini' : z0 ? 'crowd_far' : 'crowd_people'; M.frustumCulled = false; M.castShadow = M.receiveShadow = false; M.userData.noCast = true; M.matrixAutoUpdate = false; M.renderOrder = 1 + z0 / 2000; root.add(M); return { G, M, ids, n: 0, set() { ids.clearUpdateRanges(); ids.addUpdateRange(0, this.n); ids.needsUpdate = this.n > 0; G.instanceCount = this.n; M.visible = this.n > 0; } }; }, NEAR = shape(N, 0), AWAY = shape(6, 20), MINI = shape(1, 40);
  const ready = S.ready.then(() => { if (E.renderer) { E.renderer.initTexture(S.a); E.renderer.initTexture(S.b); } }, (e) => console.warn('crowd pictures', e));
  const cells = new Map(); for (const p of P) { const k = Math.floor(p.x / 4) + ',' + Math.floor(p.z / 4); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(p); }
  const CL = [...cells.values()].map((L) => { const b = new THREE.Box3(); for (const p of L) b.expandByPoint(V3(p.x, p.y, p.z)).expandByPoint(V3(p.x, p.y + 1.9 * p.size, p.z)); const s = b.getBoundingSphere(new THREE.Sphere()); s.radius += 0.45; return { L, s }; });

  // ---------- every frame
  const eye = V3(), joy = [0, 0, 0, 0], base = [0.14, 0.14, 0.14, 0.14], fr = new THREE.Frustum(), M4 = new THREE.Matrix4(), old = new THREE.Matrix4(); let wv = null, sing = 0, still = 0, held = 2.4; if (o.mood != null) base.fill(o.mood);
  let sc = null; const hook = () => { sc = root; while (sc.parent) sc = sc.parent; if (!sc.isScene) { sc = null; return; } let L = sc.userData.fans; if (!L) { L = sc.userData.fans = new Set(); const f = sc.onBeforeRender; sc.onBeforeRender = function (r, s, cam, ...a) { f.call(this, r, s, cam, ...a); for (const c of L) c.see(cam); }; } L.add(CR); };
  const step = (v, to, dt) => v + (to - v) * Math.min(1, dt * 5), CR = { root, seats: P, material: mat, tris: 0, draws: 0, dist: { near: 0, mid: 0, far: 0, ...(o.dist || {}) }, ready, sheet: S, uniforms: U,
    // the whole stand (or one team) jumps up: k 0 .. 1, it lasts `sec` and then calms down
    cheer(k = 1, team = null, sec = 2.4) { held = sec; for (let i = 0; i < 4; i++) if (team == null || team === i) joy[i] = Math.max(joy[i], k * (1 + 0.35)); },
    mood(k, team = null) { for (let i = 0; i < 4; i++) if (team == null || team === i) base[i] = k; },          // how lively they are all the time: 0 = all sit still, 0.14 = a few wave, 0.5 = half of them, 1 = all
    wave(sec = 5, times = 1) { wv = { t: 0, sec, times }; }, sing(on = true) { sing = on ? 1 : 0; }, hush(on = true) { still = on ? 1 : 0; if (on) joy.fill(0); },
    calm(k) { U.uCalm.value = k; },          // 0 = the whole stand in full light, 1 = the rows from the fourth upwards darker and softer, so that ball and hero stand out (0.5 as it starts)
    build() {},          // (nothing to build any more: kept for the old calls)
    // reach, tiny: beyond them (metres, for a grown-up) a person is smaller than 44 / 24 points on the screen and gets 12 / 2 triangles instead of 22. Who is seen from behind never becomes a mini
    pick(e, frustum = null, reach = Infinity, tiny = Infinity) { const L = []; for (const c of CL) if (!frustum || frustum.intersectsSphere(c.s)) for (const p of c.L) { if (o.show && !o.show(p)) continue; p.d = (p.x - e.x) ** 2 + (p.z - e.z) ** 2; L.push(p); }
      L.sort((a, b) => a.d - b.d); NEAR.n = AWAY.n = MINI.n = 0; for (const p of L) { const q = p.d < (reach * p.size) ** 2 ? NEAR : p.d < (tiny * p.size) ** 2 || (e.x - p.x) * p.fx + (e.z - p.z) * p.fz < -0.5 * Math.sqrt(p.d) ? AWAY : MINI; q.ids.array[q.n++] = p.i; } NEAR.set(); AWAY.set(); MINI.set(); CR.tris = NEAR.n * N * 2 + AWAY.n * 12 + MINI.n * 2; CR.draws = (NEAR.n > 0) + (AWAY.n > 0) + (MINI.n > 0); },
    update(dt, camera, him = null) {
      U.uCT.value = (U.uCT.value + dt) % 3600; for (let i = 0; i < 4; i++) { joy[i] = Math.max(0, joy[i] - dt * 1.35 / held); U.uJoy.value.setComponent(i, step(U.uJoy.value.getComponent(i), still ? 0 : Math.max(base[i], Math.min(1, joy[i] * 1.6)), dt)); }
      U.uIdle.value = step(U.uIdle.value, still ? 0.12 : 1, dt); U.uSync.value = step(U.uSync.value, sing, dt); if (sing) for (let i = 0; i < 4; i++) U.uJoy.value.setComponent(i, Math.max(U.uJoy.value.getComponent(i), 0.6));
      if (wv) { wv.t += dt; const k = wv.t / wv.sec; if (k >= wv.times) { wv = null; U.uWave.value.y = 0; } else { U.uWave.value.x = (k * 1.16) % 1.16 - 0.08; U.uWave.value.y = 1; } }
      if (him) { U.uHim.value.copy(him); U.uLook.value = step(U.uLook.value, 1, dt); } else U.uLook.value = step(U.uLook.value, 0, dt);
      if (!sc) hook(); camera.updateMatrixWorld(); CR.see(camera); },
    // who is in this lens's picture. It comes by itself before every picture of the scene, also right after a cut (nothing to call)
    see(camera) { M4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); if (!M4.equals(old)) { old.copy(M4); eye.setFromMatrixPosition(camera.matrixWorld); const h = camera.projectionMatrix.elements[5] * (E.renderer?.domElement?.clientHeight || innerHeight) * 0.9; CR.pick(eye, fr.setFromProjectionMatrix(M4), h / (o.far || 44), h / (o.tiny || 24)); } },
    dispose() { sc?.userData.fans?.delete(CR); NEAR.G.dispose(); AWAY.G.dispose(); MINI.G.dispose(); people.dispose(); root.removeFromParent(); mat.dispose(); } };
  return CR;
}
