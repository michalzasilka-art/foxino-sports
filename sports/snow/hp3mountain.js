// HALFPIPE EXTREME, the mountain of parts 1 and 2 (Blender F, 22 Dec 2026): puts the finished pieces in the place of the stand-ins.
//   import { addMountain } from './hp3mountain.js?v=1';      const M = await addMountain(E, T, W, { low });   ({ low, part2: false } = without the ravine)   once, right after makeWorld(). Nothing else is needed: it looks along with W.draw(s, cam).
// One file per piece in models/hp3/ (built by blender/hp3-mountain/pieces.py and heli.py). A node X with a sister X_LOD1 gets lighter from a distance on (THREE.LOD does it by itself).
//   M.slabs  = the breaking face (s 28 .. 107): { plates: [{ s, d, k, out }], pose(i, k), front(s), auto }   k 0 = lies under the snow, 1 = burst out. By itself: dark cracks run ahead of him down the face,
//            and a plate bursts out as soon as nobody has to ride over it any more: beside the lines at once, on a line right behind the last board. M.slabs.auto = false: then nobody moves them but you.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { applyToy, toyMaterial } from '../toy/toykit.js?v=3';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';

const V = 4, DIR = 'models/hp3/';
const AT = { 'ice-fall': { s: 455.4, d: 13.2, turn: 180 } };   // (the frozen waterfall comes over the wall he flies at, where the side lens looks: at its first place on his left no lens ever sees it)
const SETS = { cornice: ['cornice', 60], 'cliff-1': ['cliff-1', 60], towers: ['towers', 62], crevasse: ['crevasse', 50], 'river-1': ['river-1', 60], 'river-2': ['river-2', 60], 'ice-fall': ['ice-fall', 55], gorge: ['gorge', 50], tunnel: ['tunnel', 0] };   // file: [the id in course.json `sets`, metres from which on it is drawn lighter]
// the crags beside the run: [piece, s, d, turn in degrees (0 = its face looks at the run), scale]
export const CRAGS = [
  ['d', 36, -14, 20, 0.9], ['c', 63, 19, 40, 1.0], ['d', 60, 14, 80, 0.9], ['a', 76, 25, 6, 1.45], ['c', 86, 15.5, 100, 0.95], ['b', 97, 24, -10, 1.35], ['a', 95, -39, 8, 1.25], ['c', 104, -33, 0, 1.2],
  ['b', 138, 19, 4, 1.2], ['a', 153, -22, -12, 1.25], ['c', 166, 13, 60, 1.05], ['d', 178, -14.5, 10, 0.9], ['a', 190, 21, 10, 1.2], ['c', 192, -15, 120, 1.2], ['a', 245, -26, 12, 1.2], ['d', 257, -13.3, 40, 0.95], ['c', 263, 25, 0, 1.1],
  ['c', 308, -20.7, 30, 1.1], ['a', 316, 30, 0, 1.2], ['c', 335, 22.9, 70, 1.1], ['c', 398, -18.2, 10, 1.1], ['a', 404, -30, -6, 1.2], ['b', 413, 27.2, 6, 1.0], ['d', 428, 22.1, 0, 1.0], ['d', 497, -17.7, 30, 1.0], ['c', 500, -26.3, 80, 1.1],   // (places without trees)
];
// what whips past him in the first 120 m: [piece, s, side (1 = his right), scale]. Each stands so that its edge is CLOSE metres beside his line: the rivals' lanes (1.3 m) stay free
const CLOSE = 1.95, NEAR = [   // (before s 14 one metre more: there the four still ride in the slots of the helicopter, 1.8 m beside the middle)
  ['fin_a', 1.5, 1, 1.15], ['fin_b', 4.2, -1, 1.1], ['tooth_b', 6.8, 1, 1.2], ['fin_a', 9.2, -1, 1.25], ['tooth_a', 11.4, 1, 1.0],
  ['tooth_b', 39, -1, 1.35], ['tooth_c', 43.5, 1, 1.5], ['tooth_a', 49, -1, 1.7], ['tooth_b', 54, 1, 1.5], ['tooth_c', 59, -1, 1.35], ['tooth_a', 64, 1, 1.6], ['tooth_b', 68.5, -1, 1.7],
  ['tooth_c', 74, 1, 1.6], ['tooth_a', 79, -1, 1.75], ['tooth_b', 83.5, 1, 1.5], ['tooth_c', 88.5, -1, 1.5], ['tooth_a', 94, 1, 1.7], ['tooth_b', 99, -1, 1.45], ['tooth_c', 104.5, 1, 1.1], ['tooth_a', 109.5, -1, 1.0],
];
// The far mountains (blender/hp3-mountain/far.py): four thin walls cut along the crests, and one small picture with their light: r = (light + rock) / 2, g = light. The colours of the hour (gold, blue, night) and the air between the walls come from here.
// Snow in the sun, snow in the shade, rock in the sun, rock in the shade, last light on the crests, air low down, air high up. The edge between sun and shade is drawn for every pixel, so it stays sharp however small the picture is.
const HOURS = [['#fff3d8', '#9a90e0', '#c79a86', '#5b4a92', '#ffe0a4', '#bfa6da', '#f8cba2'], ['#a9bdf7', '#4458b8', '#6a6bb0', '#28307c', '#ff8d8c', '#7480d0', '#8f8fdc'], ['#5f78dc', '#26307f', '#3a4798', '#171d58', '#86a2f4', '#2b3790', '#2a3486']], LAST = [0.3, 0.85, 0.3], STRIP = [[-70, 270], [-70, 380], [-40, 470], [0, 520]], AIR = [0.04, 0.14, 0.27, 0.42];
function farMaterial() {
  const L = HOURS.map((h) => h.map((c) => new THREE.Color(c))), one = new THREE.DataTexture(new Uint8Array([64, 64, 64, 255]), 1, 1); one.needsUpdate = true; const U = { c: { value: HOURS[0].map(() => new THREE.Color()) }, last: { value: 0 }, o: { value: new THREE.Vector3() }, map: { value: one } };
  const m = new THREE.ShaderMaterial({ name: 'M_Far', uniforms: U, vertexColors: false, fog: false, vertexShader: 'attribute vec4 color; varying vec3 vP; varying vec2 vC; uniform vec3 o; void main() { vC = color.rg; vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz - o; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform vec3 c[7]; uniform float last; uniform sampler2D map; varying vec3 vP; varying vec2 vC;
void main() { float w = floor(vC.x * 3.0 + 0.5), y = vP.y, a = degrees(atan(vP.x, vP.z)), u = a < -140.0 ? (a + 180.0) * 0.00325 : a < -75.0 ? 0.13 + (a + 140.0) * 0.00138462 : a < 75.0 ? 0.22 + (a + 75.0) * 0.0042 : 0.85 + (a - 75.0) * 0.00142857;
  vec2 S = w < 0.5 ? vec2(-70.0, 270.0) : w < 1.5 ? vec2(-70.0, 380.0) : w < 2.5 ? vec2(-40.0, 470.0) : vec2(0.0, 520.0); float air = w < 0.5 ? 0.04 : w < 1.5 ? 0.14 : w < 2.5 ? 0.27 : 0.42, v = clamp((y - S.x) / S.y, 0.006, 0.994);
  vec4 t = texture2D(map, vec2(u, (w + v) * 0.25)); float k = clamp(t.r * 2.0 - t.g, 0.0, 1.0), l = smoothstep(0.44, 0.58, t.g), q = clamp(t.g / 0.42, 0.0, 1.0), h = clamp(y / 420.0, 0.0, 1.0);
  k = smoothstep(0.35, 0.65, k); vec3 s = mix(mix(c[1] * (0.72 + 0.46 * q), c[0], l), mix(c[3] * (0.72 + 0.46 * q), c[2], l), k); s = mix(s, c[4], l * last * smoothstep(0.1, 0.8, h));
  float f = 1.0 - (1.0 - air) * (1.0 - 0.92 * smoothstep(230.0, -40.0, y - w * 40.0)); if (vC.y > 0.5) { f = 0.80 + 0.16 * smoothstep(0.0, 500.0, length(vP.xz)); s = c[1]; }
  gl_FragColor = vec4(mix(s, mix(c[5], c[6], h), f), 1.0);
#include <colorspace_fragment>
}` });
  m.hour = (k) => { const a = Math.min(1, Math.floor(k)), t = cl(k - a); U.c.value.forEach((c, i) => c.copy(L[a][i]).lerp(L[a + 1][i], t)); U.last.value = LAST[a] + (LAST[a + 1] - LAST[a]) * t; };
  m.picture = (url) => { if (typeof document === 'undefined' || !document.createElementNS) return; new THREE.TextureLoader().load(url, (t) => { t.colorSpace = THREE.NoColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 4; t.needsUpdate = true; U.map.value = t; }, undefined, () => console.warn('halfpipe: no picture of the far mountains')); };
  // the same sum for pictures without a graphics card (blender/hp3-mountain/gamelook.cjs): FARRAW = { w, h, d: two bytes a pixel }
  const sm = (a, b, x) => ss(cl((x - a) / (b - a))), tex = (u, v, n) => { const R = globalThis.FARRAW; if (!R) return 64; const x = u * R.w - 0.5, y = v * R.h - 0.5, i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, at = (a, b) => R.d[(cl(b, 0, R.h - 1) * R.w + ((a % R.w) + R.w) % R.w) * 2 + n]; return (at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - g) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * g; };
  m.userData.far = (R, G, B, A, x, y, z) => { const C = U.c.value, o = U.o.value, X = x - o.x, Y = y - o.y, Z = z - o.z, w = Math.round(R * 3), a = Math.atan2(X, Z) * 57.29578, u = a < -140 ? (a + 180) * 0.00325 : a < -75 ? 0.13 + (a + 140) * 0.00138462 : a < 75 ? 0.22 + (a + 75) * 0.0042 : 0.85 + (a - 75) * 0.00142857, v = (w + cl((Y - STRIP[w][0]) / STRIP[w][1], 0.006, 0.994)) / 4, g = tex(u, v, 1) / 255, k = sm(0.35, 0.65, cl(tex(u, v, 0) / 255 * 2 - g)), l = sm(0.44, 0.58, g), q = 0.72 + 0.46 * cl(g / 0.42), h = cl(Y / 420), fl = G > 0.5, f = fl ? 0.80 + 0.16 * sm(0, 500, Math.hypot(X, Z)) : 1 - (1 - AIR[w]) * (1 - 0.92 * (1 - sm(-40, 230, Y - w * 40))), e = l * U.last.value * sm(0.1, 0.8, h);
    return ['r', 'g', 'b'].map((n) => { let s = (C[1][n] * q * (1 - l) + C[0][n] * l) * (1 - k) + (C[3][n] * q * (1 - l) + C[2][n] * l) * k; s += (C[4][n] - s) * e; if (fl) s = C[1][n]; const t = C[5][n] + (C[6][n] - C[5][n]) * h; return s + (t - s) * f; }); };
  m.origin = U.o.value; m.userData.toy = 'far'; m.hour(0); return m;
}
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), ss = (x) => x * x * (3 - 2 * x), hash = (i) => { const x = Math.sin(i * 91.7 + 3.1) * 43758.5; return x - Math.floor(x); };

// The breaking face. Two draws: the cracks (only those before the lens) and the plates that are up (their triangles are put together again when that changes).
function breakingFace(g, T, W) {
  const root = new THREE.Group(), v = new THREE.Vector3(), p0 = T.pos(66, 0, {}); root.name = 'slabs'; g.position.set(p0.x, T.y(66), p0.z); g.updateMatrixWorld(true);
  const flat = (name) => { let m = null; g.getObjectByName(name).traverse((n) => { if (n.isMesh) m = n; }); const G = m.geometry, A = G.attributes, nm = new THREE.Matrix3().getNormalMatrix(m.matrixWorld), n = A.position.count, P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3); for (let i = 0; i < n; i++) { v.fromBufferAttribute(A.position, i).applyMatrix4(m.matrixWorld).toArray(P, i * 3); v.fromBufferAttribute(A.normal, i).applyMatrix3(nm).normalize().toArray(N, i * 3); C[i * 3] = A.color.getX(i); C[i * 3 + 1] = A.color.getY(i); C[i * 3 + 2] = A.color.getZ(i); } return { P, N, C, I: Array.from(G.index.array), mat: m.material, n }; };
  const mesh = (q, name) => { const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(q.P, 3)); G.setAttribute('normal', new THREE.BufferAttribute(q.N, 3)); G.setAttribute('color', new THREE.BufferAttribute(q.C, 3)); G.setIndex(new THREE.BufferAttribute(new (q.n > 65535 ? Uint32Array : Uint16Array)(q.I), 1)); G.setDrawRange(0, 0); const X = new THREE.Mesh(G, q.mat); X.name = name; X.frustumCulled = false; X.userData.noCast = true; X.userData.piece = 'slabs'; X.visible = false; root.add(X); return X; };
  // cracks: from the top of the face down
  const K = flat('Cracks'), tri = []; for (let i = 0; i < K.I.length; i += 3) { const k = K.I.slice(i, i + 3); tri.push([Math.min(...k.map((x) => K.P[x * 3 + 2])), k]); } tri.sort((a, b) => a[0] - b[0]); K.I = tri.flatMap((t) => t[1]); const kz = tri.map((t) => t[0]), KM = mesh(K, 'Cracks'), upTo = (z) => { let a = 0, b = kz.length; while (a < b) { const m = (a + b) >> 1; if (kz[m] < z) a = m + 1; else b = m; } return a; };
  // plates: what hangs together is one plate
  const A = flat('Plates_I'), B = flat('Plates_O'), cat = (k) => { const o = new Float32Array(A[k].length + B[k].length); o.set(A[k]); o.set(B[k], A[k].length); return o; }, Q = { P: cat('P'), N: cat('N'), C: cat('C'), I: [...A.I, ...B.I.map((i) => i + A.n)], n: A.n + B.n, mat: A.mat };
  const up = Array.from({ length: Q.n }, (_, i) => i), top = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, at = new Map(); for (let i = 0; i < Q.n; i++) { const k = [0, 1, 2].map((a) => Math.round(Q.P[i * 3 + a] * 50)).join(); if (at.has(k)) up[top(i)] = top(at.get(k)); else at.set(k, i); } for (let i = 0; i < Q.I.length; i += 3) { up[top(Q.I[i])] = top(Q.I[i + 1]); up[top(Q.I[i + 1])] = top(Q.I[i + 2]); }
  const bag = new Map(), b = (i) => { const k = top(i); return bag.get(k) || bag.set(k, { v: [], t: [], out: i >= A.n }).get(k); }; for (let i = 0; i < Q.n; i++) b(i).v.push(i); for (let i = 0; i < Q.I.length; i += 3) b(Q.I[i]).t.push(Q.I[i], Q.I[i + 1], Q.I[i + 2]);
  const P0 = Q.P.slice(), N0 = Q.N.slice(), plates = [...bag.values()].filter((q) => q.t.length > 20).map((q) => { const c = new THREE.Vector3(); for (const i of q.v) c.add(v.fromArray(P0, i * 3)); c.multiplyScalar(1 / q.v.length); const w = T.toSD(c.x, c.z, c.z, 30), s = w.s, h = T.heading(s), e = 1.5, a = T.y(s - e) - T.y(s + e), dn = new THREE.Vector3(Math.sin(h) * 2 * e, -a, Math.cos(h) * 2 * e).normalize(), lf = new THREE.Vector3(Math.cos(h), 0, -Math.sin(h)); let a2 = 99, b3 = -99; for (const i of q.v) { const x = P0[i * 3] - c.x, z = P0[i * 3 + 2] - c.z, u = w.d - (x * Math.cos(h) - z * Math.sin(h)); a2 = Math.min(a2, u); b3 = Math.max(b3, u); } return { ...q, c, s, d: w.d, a: a2, b: b3, k: 0, dn, lf, up: new THREE.Vector3().crossVectors(dn, lf) }; }).sort((x, y) => x.s - y.s);
  plates.forEach((q, i) => { const b = Math.min(1, Math.max(0, (Math.abs(q.d) - 3.5) / 5)), wild = b > 0.5 && hash(i + 23) > 0.72; q.tip = (wild ? 0.30 + 0.16 * hash(i) : 0.07 + 0.13 * hash(i)) * (hash(i + 7) < 0.75 ? 1 : -0.7); q.side = (hash(i + 40) - 0.5) * (wild ? 0.5 : 0.26); q.lift = 0.34 + 0.22 * hash(i + 80) + b * 0.5 * hash(i + 61); q.slip = 0.3 * hash(i + 9); });   // (the further from the run, the higher; some stand up steeply)
  const PM = mesh(Q, 'Plates'), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), GP = PM.geometry; let shown = '', edge = 0;
  const S = { root, plates, auto: true,
    pose(i, k) { const q = plates[i]; if (Math.abs(q.k - k) < 0.004 && (k > 0.01) === (q.k > 0.01)) return; q.k = k; if (k <= 0.01) return; const j = Math.sin(Math.min(1, k) * Math.PI) * 0.22, a = k * q.lift + j - 0.08 * (1 - k), b2 = k * q.slip; q1.setFromAxisAngle(q.lf, q.tip * k + j * 0.25).multiply(q2.setFromAxisAngle(q.dn, q.side * k)); for (const n of q.v) { v.fromArray(P0, n * 3).sub(q.c).applyQuaternion(q1).add(q.c).addScaledVector(q.up, a).addScaledVector(q.dn, b2).toArray(Q.P, n * 3); v.fromArray(N0, n * 3).applyQuaternion(q1).toArray(Q.N, n * 3); } S.moved = true; },
    front(s) { edge = s; },
    // all = the states of everybody who rides here (their line is T.weave(s) + off). A plate bursts out as soon as nobody has to ride over it any more: beside the lines at once, on a line right behind the last board
    ride(all, lens) { plates.forEach((q, i) => { let k = ss(cl((edge - q.s) / 7)); if (k > 0) { for (const r of all) { const e = q.s - r.s; let g = 9; for (const u of [-1.5, 0, 1.5]) { const d = T.weave(q.s + u) + (r.off || 0); g = Math.min(g, Math.max(q.a - d, d - q.b, 0)); } k = Math.min(k, Math.max(cl((g - (r === all[0] ? 0.75 : 0.5)) / 0.4), ss(cl((-e - 1.9) / 1.5)))); } if (lens && Math.abs(q.s - lens.s) < 3) k = Math.min(k, cl((Math.max(q.a - lens.d, lens.d - q.b, 0) - 0.3) / 0.4)); } S.pose(i, k); }); },
    show(cam) { const e = cam.matrixWorld.elements, z = e[14], ahead = e[10] < 0, z0 = ahead ? z - 1 : z - 30, z1 = Math.min(ahead ? z + 25 : z + 1, T.pos(edge, 0, v).z); const n0 = upTo(z0 - 3), n1 = upTo(z1); KM.visible = n1 > n0; KM.geometry.setDrawRange(n0 * 3, Math.max(0, n1 - n0) * 3);
      const L = plates.filter((q) => q.k > 0.01 && q.c.z > z0 - 2 && q.c.z < (ahead ? z + 25 : z + 1)), key = L.map((q) => q.s.toFixed(2) + q.d.toFixed(1)).join(); if (key !== shown) { shown = key; let n = 0; const I = GP.index.array; for (const q of L) { I.set(q.t, n); n += q.t.length; } GP.setDrawRange(0, n); GP.index.needsUpdate = true; PM.visible = n > 0; } if (S.moved) { S.moved = false; GP.attributes.position.needsUpdate = GP.attributes.normal.needsUpdate = true; } },
    tick(s, cam) { if (S.auto) { const H = globalThis.HP3 && globalThis.HP3.S, st = H && H.st, ok = st && st.s < 150, he = ok ? st : { s, d: 0 }; if (he.s > 150 || (!ok && s > 150)) { KM.visible = PM.visible = false; return; }
        // the break starts behind him when the face cracks, overtakes him and stays 36 m ahead
        S.front(he.s < 38 ? 0 : Math.min(he.s + 36, 26 + (he.s - 38) * 2.8)); const c = cam.matrixWorld.elements, w = Math.abs(c[14] - T.pos(he.s, 0, v).z) < 12 ? T.toSD(c[12], c[14], he.s, 8) : null; S.ride([he, ...((H && H.racers) || []).filter((r) => r && r.st && r.st.s < 150).map((r) => r.st)], w); } S.show(cam); } };
  return S;
}

// { part2: false } leaves out all of the ravine (Blender D builds it in hp3ravine.js): these files and the crags from this place on. The stand-ins stay for the one who comes after.
export const RAVINE = { files: ['river-1', 'river-2', 'ice-fall', 'gorge', 'tunnel'], from: 300 };

export async function addMountain(E, T, W, o = {}) {
  const ld = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), P2 = o.part2 !== false, crags = CRAGS.filter((c) => P2 || c[1] < RAVINE.from), want = (n) => (P2 || !RAVINE.files.includes(n)) && (!o.only || o.only.includes(n)), M = { done: [], crags: [], close: [], slabs: null, T }, ticks = [];
  // M_ToySnow gets the snow of the world: the edge, the slabs and the tunnel that of the hill, the rocks the calm one without wind ridges
  const WM = W.mats || {}, HILL = WM.ground || toyMaterial('snow', { vertexColors: true, low: !!o.low }), ROCKS = WM.roof || HILL, dress = (r) => { const SNOW = /^(cornice|slabs|tunnel)$/.test(r.userData.piece) ? HILL : ROCKS; r.traverse((n) => { if (n.isMesh && /ToySnow/.test(n.material.name)) n.material = SNOW; }); applyToy(r, { cast: false }); return r; };
  const load = async (f) => { const g = (await ld.loadAsync(`${DIR}${f}.glb?v=${V}`)).scene; g.userData.piece = f; g.updateMatrixWorld(); return g; };
  const lod = (a, b, far) => { const L = new THREE.LOD(); L.name = a.name; L.addLevel(a, 0); if (b) L.addLevel(b, o.low ? far * 0.6 : far, 0.05); return L; };
  const lods = (root, far) => { for (const n of [...root.children]) { const m = root.getObjectByName(n.name + '_LOD1'); if (!m || /_LOD1$/.test(n.name)) continue; const p = n.position.clone(); n.position.set(0, 0, 0); m.position.set(0, 0, 0); const L = lod(n, m, far); L.position.copy(p); root.add(L); } return root; };
  const hang = (g, a, b) => { W.root.add(g); W.list.push({ o: g, a, b }); return g; };
  // a piece without a stand-in: put where W.swap() would put it, and drawn like the others only when he is near
  const put = (id, obj) => { const D = T.C.sets.find((x) => x.id === id); if (!D) return false; const g = new THREE.Group(), p = T.pos(D.s, D.d, {}), l = Math.max(D.size[2], 4) / 2 + 2; g.name = id; g.position.set(p.x, D.d ? T.ground(D.s, D.d) : T.y(D.s), p.z); g.rotation.y = T.heading(D.s) + (D.face ? (D.d >= 0 ? Math.PI / 2 : -Math.PI / 2) : 0); g.add(obj); W.pieces[id] = g; hang(g, D.s - l, D.s + l); return true; };
  const job = (f, fn) => (want(f) ? load(f).then((g) => { fn(g); M.done.push(f); }).catch((e) => console.warn('MOUNTAIN no', f, e.message)) : null);

  await Promise.all([
    ...Object.entries(SETS).map(([f, [id, far]]) => job(f, (g) => { dress(g); lods(g, far); if (AT[id]) { const A = AT[id], h = new THREE.Group(), p = T.pos(A.s, A.d, {}); if (W.pieces[id]) W.swap(id, new THREE.Group()); h.name = id; h.position.set(p.x, T.ground(A.s, A.d), p.z); h.rotation.y = T.heading(A.s) + A.turn * Math.PI / 180; h.add(g); hang(h, A.s - 6, A.s + 6); M[id] = h; } else if (W.pieces[id]) W.swap(id, g); else put(id, g); })),
    job('crags', (g) => { dress(g); const box = new THREE.Box3(), v = new THREE.Vector3();
      crags.forEach(([n, s, d, a, k]) => { const A = g.getObjectByName('crag_' + n), B = g.getObjectByName('crag_' + n + '_LOD1'), L = lod(A.clone(), B && B.clone(), 48); for (const x of L.children) x.position.set(0, 0, 0); const p = T.pos(s, d, {}); L.position.set(p.x, T.ground(s, d), p.z); L.rotation.y = T.heading(s) + (d > 0 ? Math.PI : 0) + a * Math.PI / 180; L.scale.setScalar(k); L.userData.piece = 'crags'; hang(L, s - 12, s + 12); M.crags.push({ o: L, n, s, d, k }); }); }),
    job('close', (g) => { dress(g); const box = new THREE.Box3(), up = new THREE.Vector3(), dn = new THREE.Vector3(), lf = new THREE.Vector3(), B = new THREE.Matrix4(), q = {};
      NEAR.forEach(([n, s, sd, k], i) => { const A = g.getObjectByName(n), O = A.clone(); O.position.set(0, 0, 0); const stand = new THREE.Group(); stand.add(O); box.setFromObject(O); const r = Math.max(-box.min.x, box.max.x) * k * (/fin/.test(n) ? 0.8 : 0.62), e = 0.4; let d = -99; for (const u of [-1.4, -0.7, 0, 0.7, 1.4]) d = Math.max(d, sd * T.weave(s + u)); d = sd * (d + CLOSE + (s < 14 ? 1 : 0) + r);
        T.pos(s, d, q); const h = T.heading(s), a = (T.ride(s + e, d) - T.ride(s - e, d)) / (2 * e), y = Math.max(T.ride(s, d), T.ground(s, d)); dn.set(Math.sin(h), a, Math.cos(h)).normalize(); lf.set(Math.cos(h), 0, -Math.sin(h)); up.crossVectors(dn, lf); stand.position.set(q.x, y, q.z); stand.quaternion.setFromRotationMatrix(B.makeBasis(lf, up, dn)); O.rotation.y = (/fin/.test(n) ? 0.12 * (hash(i) - 0.5) : 0.7 * (hash(i) - 0.5)); O.scale.set(k, k * (0.9 + 0.25 * hash(i + 5)), k); stand.userData.piece = 'close'; stand.userData.at = { n, s, d, r }; hang(stand, s - 2, s + 2); M.close.push(stand);
        if (W.solids) W.solids.push({ x: q.x, z: q.z, r: r + 0.25, y0: y - 1, y1: y + (box.max.y + 0.2) * k }); }); }),
    job('helicopter', (g) => { const H = g.getObjectByName('helicopter'), D = T.C.moments.heli; dress(g); H.name = 'helicopter_body'; if (W.pieces.helicopter) W.swap('helicopter', g, { y: T.ride(D.s) + (D.up || 3.4) }); }),
    job('far', (g) => { const F = farMaterial(); F.picture(`models/hp3/far.webp?v=${V}`); const old = [...W.far.children]; g.traverse((n) => { if (n.isMesh) { n.material = F; n.renderOrder = -20; n.userData.noCast = true; } }); for (const x of old) W.far.remove(x); W.far.add(g); M.far = g; ticks.push(() => { F.hour(W.night || 0); F.origin.copy(W.far.position); }); }),
    job('slabs', (g) => { dress(g); M.slabs = breakingFace(g, T, W); hang(M.slabs.root, 26, 108); ticks.push(M.slabs.tick); }),
  ]);
  // few draws: rocks and big pieces melted together (hp3world.js)
  if (W.melt) { const mine = new Set([...M.crags.map((c) => c.o), ...M.close, ...Object.entries(SETS).filter(([f]) => want(f)).map(([, [id]]) => M[id] || W.pieces[id]).filter(Boolean)]); W.melt(W.list.filter((L) => mine.has(L.o)), 'Mount', o.low ? 22 : 38, 40); }
  const draw = W.draw; W.draw = (s, cam) => { for (const f of ticks) f(s, cam); draw(s, cam); };
  W.mountain = M;
  return M;
}
