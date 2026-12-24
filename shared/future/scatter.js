// FUTURE KIT · the picture of the small things that roll and scatter (Coder 2, 23 Dec 2026). The movement is crumbs.js
//   const S = G.scatter({ shapes: ['ball', 'gem'], colors: [0xff5a4a, 0xffc21f, 0x3aa0ff], r: 0.1 });        (a game that has no G.scatter: makeScatter(G, o), G needs only root, W, E). shapes: 'ball' | 'gem' | 'nut' | 'star' | 'chip' or your own BufferGeometry of radius 1 ([near, far] if it has more than 40 triangles)
//   S.fill({ x, y, z, w, d, n: 120, h: 0.4 });      n things over a field, x z = its middle, y = the floor, h = how high they lie at first (weight 0: how high they hang). On Low there are only 60 % of them
//   S.put(x, y, z, { r, color, shape })             one alone (a heap: put them above each other, they fall)
//   that is all: they roll away from feet, fly from a twirl and a hard landing, ride on moving floors, fall off edges and come back when nobody looks
//   S.blast({ x, y, z }, radius, speed)             your own push (a bell, a door, wind)      S.pull({ x, y, z }, radius, speed, dt)   they come nearer, in every picture
//   S.weight = 1 | 0        0 = they hang in the air and drift home (S.rise = metres higher), anything between = the moon. It can change while playing
// They are only a picture: every device moves its own ones and nothing in the game may depend on where they are.
import * as THREE from '/penalty/lib/three.module.min.js';
import { material } from './future.js?v=1';
import { makeCrumbs } from './crumbs.js?v=1';
const star = (n, k) => { const s = new THREE.Shape(); for (let i = 0; i < n * 2; i++) { const a = i * Math.PI / n, r = i % 2 ? k : 1; s[i ? 'lineTo' : 'moveTo'](Math.sin(a) * r, Math.cos(a) * r); } s.closePath(); return s; };
const thick = (s, d) => { const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false, curveSegments: 1 }); g.translate(0, 0, -d / 2); return g; };
const round = (n) => { const g = new THREE.IcosahedronGeometry(1, n), p = g.attributes.position, q = g.attributes.normal; for (let i = 0; i < p.count; i++) q.setXYZ(i, p.getX(i), p.getY(i), p.getZ(i)); return g; };
const SHAPE = { ball: () => [round(1), round(0)], gem: () => [new THREE.OctahedronGeometry(1, 0)], star: () => [thick(star(5, 0.55), 0.55)], chip: () => [new THREE.CylinderGeometry(1, 1, 0.5, 7)],
  nut: () => { const s = new THREE.Shape(); for (let i = 0; i < 6; i++) s[i ? 'lineTo' : 'moveTo'](Math.sin(i * Math.PI / 3), Math.cos(i * Math.PI / 3)); s.closePath(); const h = new THREE.Path(); for (let i = 0; i < 6; i++) h[i ? 'lineTo' : 'moveTo'](Math.sin(-i * Math.PI / 3) * 0.5, Math.cos(-i * Math.PI / 3) * 0.5); h.closePath(); s.holes.push(h); return [thick(s, 0.7), thick(star(3, 0.86), 0.7)]; } };
let BLOB = null, SOFT = null;
export function makeScatter(G, o = {}) {
  const low = G.E.low, max = Math.round((o.max || 400) * (low ? 0.6 : 1)), C = makeCrumbs(G.W, { max, awake: low ? 140 : 300, weight: o.weight, deep: o.deep }), root = new THREE.Group(), kinds = [].concat(o.shapes || 'ball').map((s) => (typeof s === 'string' ? SHAPE[s]() : [].concat(s))), M = new Float32Array(max * 16), COL = new Float32Array(max * 3), K = new Uint8Array(max), colors = (o.colors || [0xff5a4a, 0xffc21f, 0x3aa0ff, 0x4fc46a]).map((c) => new THREE.Color(c)); root.name = 'scatter';
  if (!SOFT) { SOFT = new THREE.CircleGeometry(1, 8); SOFT.rotateX(-Math.PI / 2); const n = SOFT.attributes.position.count, c = new Float32Array(n * 4); for (let i = 0; i < n; i++) c.set([0.13, 0.12, 0.3, i ? 0 : 0.5], i * 4); SOFT.setAttribute('color', new THREE.BufferAttribute(c, 4)); BLOB = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, toneMapped: false }); BLOB.name = 'Tiny_blob'; }
  const mat = o.mat || material(o.kind || 'colour', { pure: 1 }), all = [], drawing = (g, m, bit, colour) => { const I = new THREE.InstancedMesh(g, m, max); I.instanceMatrix.setUsage(THREE.DynamicDrawUsage); if (colour) { I.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(max * 3).fill(1), 3); I.instanceColor.setUsage(THREE.DynamicDrawUsage); } I.count = 0; I.frustumCulled = false; I.castShadow = false; I.receiveShadow = !!colour; I.userData.noCast = true; I.userData.shared = g === SOFT; I.layers.set(bit); I.name = 'crumbs'; root.add(I); all.push(I); return I; };
  // one lens: one set. Two halves: one set for each of them, only what it sees (layers 1 and 2 of the core)
  const sets = []; const make = (i) => (sets[i] ||= { kinds: kinds.map((k) => k.map((g) => drawing(g, mat, 0, true))), blob: drawing(SOFT, BLOB, 0, false) }); make(0); if (G.mode === 'split') make(1);
  const fr = new THREE.Frustum(), m4 = new THREE.Matrix4(), ball = new THREE.Sphere(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3(); let hush = 0;
  const S = { root, C, get weight() { return C.weight; }, set weight(w) { if (w !== C.weight) { C.weight = w; C.stir(); } }, get rise() { return C.rise; }, set rise(h) { C.rise = h; }, blast: C.blast, pull: C.pull,
    put(x, y, z, a = {}) { const r = a.r || (o.r || 0.1) * (0.8 + 0.4 * Math.random()), i = C.put(x, y, z, r); if (i < 0) return i; const c = a.color != null ? new THREE.Color(a.color) : colors[i % colors.length]; COL.set([c.r, c.g, c.b], i * 3); K[i] = Math.min(kinds.length - 1, a.shape ?? i % kinds.length); return i; },
    fill({ x = 0, y = 0, z = 0, w = 4, d = 4, n = 60, h = 0.3, ...a }) { n = Math.round(n * (low ? 0.6 : 1)); for (let i = 0; i < n; i++) S.put(x + (Math.random() - 0.5) * w, y + 0.12 + Math.random() * h, z + (Math.random() - 0.5) * d, a); return S; },
    // by the core, in every picture, after the lenses are set
    update(dt, people, lenses) {
      C.step(dt, people); hush -= dt; if (C.hits && hush <= 0 && o.sound !== false) { hush = 0.09; const k = Math.min(1, C.hits / 8); if (typeof o.sound === 'function') o.sound(k); else G.snd.play(o.sound || 'tock', Math.floor(Math.random() * 6), { vol: 0.1 + 0.25 * k, rate: 1.5 + Math.random() * 0.6 }); }
      for (let i = 0; i < C.n; i++) if (C.UP[i] || !M[i * 16 + 15]) m4.compose(v.set(C.X[i], C.Y[i], C.Z[i]), q.fromArray(C.Q, i * 4), s.setScalar(C.R[i])).toArray(M, i * 16);
      const two = lenses.length > 1; if (two) make(1);
      sets.forEach((set, k) => { const cam = lenses[k], L = [].concat(...set.kinds, set.blob); for (const I of L) { I.count = 0; I.layers.set(two ? k + 1 : 0); } if (cam) { cam.updateMatrixWorld(); fr.setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const p = cam.position, near = low ? 4.5 : 8, B = set.blob.instanceMatrix.array;
        for (let i = 0; i < C.n; i++) { if (C.GONE[i]) continue; ball.center.set(C.X[i], C.Y[i], C.Z[i]); ball.radius = C.R[i] * 1.3; const d = ball.center.distanceTo(p); if (d > (o.far || 42) || !fr.intersectsSphere(ball)) continue; const g = set.kinds[K[i]], I = g[g.length > 1 && d > near ? 1 : 0], n = I.count++; for (let j = 0, a = i * 16, b = n * 16, A = I.instanceMatrix.array; j < 16; j++) A[b + j] = M[a + j]; I.instanceColor.array.set(COL.subarray(i * 3, i * 3 + 3), n * 3);
          const h = C.Y[i] - C.R[i] - C.FY[i]; if (d < 20 && h < 0.1 && h > -0.1) { const b = set.blob.count++ * 16, w = C.R[i] * 1.55; B.fill(0, b, b + 16); B[b] = B[b + 10] = w; B[b + 5] = B[b + 15] = 1; B[b + 12] = C.X[i]; B[b + 13] = C.FY[i] + 0.012; B[b + 14] = C.Z[i]; } } }
        for (const I of L) { I.visible = I.count > 0; if (!I.count) continue; for (const a of [I.instanceMatrix, I.instanceColor]) if (a) { a.clearUpdateRanges(); a.addUpdateRange(0, I.count * a.itemSize); a.needsUpdate = true; } } }); },
    close() { for (const I of all) I.dispose(); root.removeFromParent(); } };
  G.add(root); return S;
}
