// HALFPIPE EXTREME, the mountain of parts 1 and 2 (Blender F, 22 Dec 2026): puts the finished pieces in the place of the stand-ins.
//   import { addMountain } from './hp3mountain.js?v=1';      const M = await addMountain(E, T, W, { low });   ({ low, part2: false } = without the ravine)   once, right after makeWorld(). Nothing else is needed: it looks along with W.draw(s, cam).
// One file per piece in models/hp3/ (built by blender/hp3-mountain/pieces.py and heli.py). A node X with a sister X_LOD1 gets lighter from a distance on (THREE.LOD does it by itself).
//   M.slabs  { plates: [{ o: node, s, d, k }], pose(i, k), front(s) }   the plates of the breaking face: k 0 = lies in the snow and cannot be seen, 1 = broken out. By itself: the break runs ahead of him down the face.
//            M.slabs.auto = false: then nobody moves them but you.   M.slabs.cracks(s) shows the cracks of the face down to s.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { applyToy, toyMaterial } from '../toy/toykit.js?v=3';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';

const V = 2, DIR = 'models/hp3/';
const AT = { 'ice-fall': { s: 455.4, d: 13.2, turn: 180 } };   // (the frozen waterfall comes over the wall he flies at, where the side lens looks: at its first place on his left no lens ever sees it)
const SETS = { cornice: ['cornice', 60], 'cliff-1': ['cliff-1', 60], towers: ['towers', 62], crevasse: ['crevasse', 50], 'river-1': ['river-1', 60], 'river-2': ['river-2', 60], 'ice-fall': ['ice-fall', 55], gorge: ['gorge', 50], tunnel: ['tunnel', 0] };   // file: [the id in course.json `sets`, metres from which on it is drawn lighter]
// the crags beside the run: [piece, s, d, turn in degrees (0 = its face looks at the run), scale]
export const CRAGS = [
  ['d', 36, -14, 20, 0.9], ['c', 63, 19, 40, 1.0], ['d', 60, 14, 80, 0.9], ['a', 76, 25, 6, 1.45], ['c', 86, 15.5, 100, 0.95], ['b', 97, 24, -10, 1.35], ['a', 95, -39, 8, 1.25], ['c', 104, -33, 0, 1.2],
  ['b', 138, 19, 4, 1.2], ['a', 153, -22, -12, 1.25], ['c', 166, 13, 60, 1.05], ['d', 178, -14.5, 10, 0.9], ['a', 190, 21, 10, 1.2], ['c', 192, -15, 120, 1.2], ['a', 245, -26, 12, 1.2], ['d', 257, -13.3, 40, 0.95], ['c', 263, 25, 0, 1.1],
  ['c', 308, -20.7, 30, 1.1], ['a', 316, 30, 0, 1.2], ['c', 335, 22.9, 70, 1.1], ['c', 398, -18.2, 10, 1.1], ['a', 404, -30, -6, 1.2], ['b', 413, 27.2, 6, 1.0], ['d', 428, 22.1, 0, 1.0], ['d', 497, -17.7, 30, 1.0], ['c', 500, -26.3, 80, 1.1],   // (places without trees)
];
// the far mountains: what the points carry (r in the sun, g rock, b haze, a forest) gets the colours of the hour: gold, blue, night. The haze is the colour of the sky at the horizon
const HOURS = [['#fff0cf', '#a893cf', '#b98f86', '#5d4c86', '#5a5a86'], ['#dbe6ff', '#8298dc', '#8b9ad2', '#4a5aa6', '#3f5597'], ['#7886cc', '#3a4488', '#49539a', '#2a3268', '#27305f']], HAZE = ['#ffcf9c', '#8b9ce0', '#2f3b8c'];   // snow in the sun, snow in the shade, rock in the sun, rock in the shade, forest
function farMaterial(E) {
  const L = HOURS.map((h) => h.map((c) => new THREE.Color(c))), HZ = HAZE.map((c) => new THREE.Color(c)), U = { c: { value: [0, 1, 2, 3, 4].map(() => new THREE.Color()) }, hz: { value: new THREE.Color() } };
  const m = new THREE.ShaderMaterial({ name: 'M_Far', uniforms: U, vertexColors: false, fog: false, vertexShader: 'attribute vec4 color; varying vec4 vC; void main() { vC = color; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform vec3 c[5]; uniform vec3 hz; varying vec4 vC; void main() { float l = vC.r; vec3 s = mix(mix(c[1], c[0], l), mix(c[3], c[2], l), vC.g); s = mix(s, c[4] * (0.75 + 0.5 * l), vC.a * 0.85); gl_FragColor = vec4(mix(s, hz, vC.b), 1.0);\n#include <colorspace_fragment>\n }' });
  m.hour = (k) => { const a = Math.min(1, Math.floor(k)), t = cl(k - a); U.c.value.forEach((c, i) => c.copy(L[a][i]).lerp(L[a + 1][i], t)); U.hz.value.copy(HZ[a]).lerp(HZ[a + 1], t); };
  m.userData.far = (r, g, b, a) => { const C = U.c.value, k = ['r', 'g', 'b']; return k.map((q) => { let s = (C[1][q] + (C[0][q] - C[1][q]) * r) * (1 - g) + (C[3][q] + (C[2][q] - C[3][q]) * r) * g; s += (C[4][q] * (0.75 + 0.5 * r) - s) * a * 0.85; return s + (U.hz.value[q] - s) * b; }); };   // (the same sum for pictures without a graphics card)
  m.userData.toy = 'far'; m.hour(0); return m;
}
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), ss = (x) => x * x * (3 - 2 * x), hash = (i) => { const x = Math.sin(i * 91.7 + 3.1) * 43758.5; return x - Math.floor(x); };

// { part2: false } leaves out all of the ravine (Blender D builds it in hp3ravine.js): these files and the crags from this place on. The stand-ins stay for the one who comes after.
export const RAVINE = { files: ['river-1', 'river-2', 'ice-fall', 'gorge', 'tunnel'], from: 300 };

export async function addMountain(E, T, W, o = {}) {
  const ld = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), P2 = o.part2 !== false, crags = CRAGS.filter((c) => P2 || c[1] < RAVINE.from), want = (n) => (P2 || !RAVINE.files.includes(n)) && (!o.only || o.only.includes(n)), M = { done: [], crags: [], slabs: null, T }, ticks = [];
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
    job('helicopter', (g) => { const H = g.getObjectByName('helicopter'), D = T.C.moments.heli; dress(g); H.name = 'helicopter_body'; if (W.pieces.helicopter) W.swap('helicopter', g, { y: T.ride(D.s) + (D.up || 3.4) }); }),
    job('far', (g) => { const F = farMaterial(E), old = [...W.far.children]; g.traverse((n) => { if (n.isMesh) { n.material = F; n.renderOrder = -20; n.userData.noCast = true; } }); for (const x of old) W.far.remove(x); W.far.add(g); M.far = g; ticks.push(() => F.hour(W.night || 0)); }),
    job('slabs', (g) => { dress(g); const p = T.pos(66, 0, {}); g.position.set(p.x, T.y(66), p.z); g.name = 'slabs'; hang(g, 26, 108); g.updateMatrixWorld();
      let C = null; g.getObjectByName('Cracks').traverse((n) => { if (n.isMesh) C = n; }); const ix = C.geometry.index, pos = C.geometry.attributes.position, v = new THREE.Vector3(), tri = [];
      for (let i = 0; i < ix.count; i += 3) { const k = [ix.getX(i), ix.getX(i + 1), ix.getX(i + 2)]; let z = 1e9; for (const q of k) z = Math.min(z, v.fromBufferAttribute(pos, q).applyMatrix4(C.matrixWorld).z); tri.push({ z, k }); }
      tri.sort((p, q) => p.z - q.z); C.geometry.setIndex(tri.flatMap((q) => q.k)); const sOf = tri.map((q) => q.z);            // (gltfpack mixes the triangles; the cracks open from the top down)
      const plates = g.children.filter((n) => /^Slab_/.test(n.name)).map((n, i) => { const s = +n.name.split('_')[1], R = n.name.includes('_R'), at = n.position.clone(), h = T.heading(s), e = 1.5, q = T.pos(s, 0, {}), a = T.y(s - e) - T.y(s + e), dn = new THREE.Vector3(Math.sin(h) * 2 * e, -a, Math.cos(h) * 2 * e).normalize(), lf = new THREE.Vector3(Math.cos(h), 0, -Math.sin(h)), up = new THREE.Vector3().crossVectors(dn, lf); n.visible = false; return { o: n, s, d: R ? 1 : -1, k: 0, at, dn, lf, up, tip: (0.16 + 0.24 * hash(i)), side: (hash(i + 40) - 0.5) * 0.3 + (R ? 0.08 : -0.08), lift: 0.12 + 0.30 * hash(i + 80), slip: 0.25 + 0.5 * hash(i + 9) }; });
      const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), S = M.slabs = { plates, root: g, auto: true,
        pose(i, k) { const P = plates[i]; if (P.k === k) return; P.k = k; const o2 = P.o; o2.visible = k > 0.01; const j = Math.sin(Math.min(1, k) * Math.PI) * 0.25; o2.position.copy(P.at).addScaledVector(P.up, k * P.lift + j - 0.06 * (1 - k)).addScaledVector(P.dn, k * P.slip); o2.quaternion.copy(q1.setFromAxisAngle(P.lf, P.tip * k + j * 0.2)).multiply(q2.setFromAxisAngle(P.dn, P.side * k)); },
        cracks(s) { const z = T.pos(s, 0, v).z; let n = 0; while (n < sOf.length && sOf[n] < z) n += 1; C.visible = n > 0; C.geometry.setDrawRange(0, n * 3); },
        front(s) { S.cracks(s); plates.forEach((P, i) => S.pose(i, ss(cl((s - P.s) / 9)))); } };
      // the break starts behind him when the face cracks, overtakes him and stays 36 m ahead
      ticks.push((s) => { if (S.auto && s < 150) S.front(s < 38 ? 0 : Math.min(s + 36, 26 + (s - 38) * 2.8)); }); }),
  ]);
  // few draws: rocks and big pieces melted together (hp3world.js), the plates of the breaking face in one mesh that follows its nodes
  if (W.melt) { const mine = new Set([...M.crags.map((c) => c.o), ...Object.entries(SETS).filter(([f]) => want(f)).map(([, [id]]) => M[id] || W.pieces[id]).filter(Boolean)]); W.melt(W.list.filter((L) => mine.has(L.o)), 'Mount', o.low ? 22 : 38, 40); }
  if (M.slabs) { const S = M.slabs, P = S.plates, at = [], ps = [], ns = [], cs = [], ix = []; let mat = null; for (const q of P) { const A = { from: ps.length / 3, src: [], nor: [], k: -1 }; q.o.updateWorldMatrix(true, true); const inv = new THREE.Matrix4().copy(q.o.matrixWorld).invert(), m4 = new THREE.Matrix4(), v = new THREE.Vector3(); q.o.traverse((n) => { if (!n.isMesh) return; mat = n.material; const G = n.geometry, N = G.attributes.normal, X = G.attributes.color, b = ps.length / 3; m4.multiplyMatrices(inv, n.matrixWorld); for (let i = 0; i < G.attributes.position.count; i++) { A.src.push(v.fromBufferAttribute(G.attributes.position, i).applyMatrix4(m4).clone()); A.nor.push(v.fromBufferAttribute(N, i).transformDirection(m4).clone()); ps.push(0, 0, 0); ns.push(0, 1, 0); cs.push(X ? X.getX(i) : 1, X ? X.getY(i) : 1, X ? X.getZ(i) : 1); } for (let i = 0; i < G.index.count; i++) ix.push(b + G.index.getX(i)); n.visible = false; }); at.push(A); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(ps, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(ns, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cs, 3)); g.setIndex(ix); const X = new THREE.Mesh(g, mat), v = new THREE.Vector3(), PA = g.attributes.position, NA = g.attributes.normal; X.name = 'Plates'; X.userData.noCast = true; X.frustumCulled = false; X.visible = false; S.root.add(X);
    ticks.push(() => { let ch = false, any = false; P.forEach((q, i) => { const A = at[i]; if (q.o.visible) any = true; if (A.k === q.k) return; A.k = q.k; ch = true; q.o.updateMatrix(); A.src.forEach((p, j) => { if (q.o.visible) { v.copy(p).applyMatrix4(q.o.matrix); PA.setXYZ(A.from + j, v.x, v.y, v.z); v.copy(A.nor[j]).transformDirection(q.o.matrix); NA.setXYZ(A.from + j, v.x, v.y, v.z); } else PA.setXYZ(A.from + j, 0, 0, 0); }); }); if (ch) PA.needsUpdate = NA.needsUpdate = true; X.visible = any; }); }
  const draw = W.draw; W.draw = (s, cam) => { for (const f of ticks) f(s); draw(s, cam); };
  return M;
}
