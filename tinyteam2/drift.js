// TINY TEAM 2 · small things that float round the way (Coder 3, 23 Dec 2026): a few very small clouds and round stones near the tiles, so one feels how deep and wide space is.
//   const D = makeDrift({ low, free: [[x0, z0, x1, z1], …], area: [x0, z0, x1, z1], y: [-5, 6], clouds: 9, stones: 12, seed: 3 });  scene.add(D.root);  D.update(dt);
//   free = the places where people walk: nothing floats over them, only under and beside them. Two drawings, about 2,400 triangles High and 900 Low.
import * as THREE from '/penalty/lib/three.module.min.js';
import { material, kindOf } from './future.js?v=1';

const PI = Math.PI;
function lumps(L, segs, k, flat) {   // round lumps grown together: [x, y, z, radius, colour]; flat = the belly of a cloud is cut off softly
  const P = [], N = [], C = [], K = [], I = [], c = new THREE.Color(), v = new THREE.Vector3();
  for (const [x, y, z, r, col] of L) { const seg = r < 0.45 ? Math.min(segs, segs === 1 ? 0 : 1) : segs, g = new THREE.IcosahedronGeometry(1, seg), p = g.attributes.position, a = P.length / 3; c.set(col); const M = new Map(), J = [];
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const key = v.toArray().map((q) => Math.round(q * 1e3)).join(); let j = M.get(key); if (j == null) { j = M.size; M.set(key, j); let py = y + v.y * r, ny = v.y; if (flat != null && py < flat) { py = flat + (py - flat) * 0.22; ny = Math.min(-0.5, v.y); } P.push(x + v.x * r, py, z + v.z * r); const l = Math.hypot(v.x, ny, v.z); N.push(v.x / l, ny / l, v.z / l); const s = 0.90 + 0.10 * Math.max(0, v.y); C.push(c.r * s, c.g * s, c.b * Math.min(1, s * 1.03)); K.push(k); } J.push(a + j); }
    // (what lies inside another lump is never seen: left out)
    const inside = (j) => L.some(([X, Y, Z, R]) => !(X === x && Y === y && Z === z) && Math.hypot(P[j * 3] - X, P[j * 3 + 1] - Y, P[j * 3 + 2] - Z) < R * 0.97);
    for (let i = 0; i < J.length; i += 3) if (!(inside(J[i]) && inside(J[i + 1]) && inside(J[i + 2]))) I.push(J[i], J[i + 1], J[i + 2]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aK', new THREE.Float32BufferAttribute(K, 1)); g.setIndex(I); g.computeBoundingSphere(); return g;
}
export const cloudGeo = (low) => lumps([[0, 0.16, 0, 0.62, 0xffffff], [0.72, 0, 0.06, 0.44, 0xffffff], [-0.70, 0.02, 0.10, 0.48, 0xffffff], [0.18, 0.02, 0.42, 0.40, 0xffffff], [-1.18, -0.08, 0, 0.27, 0xffffff]], low ? 1 : 2, kindOf('soft'), -0.22);
export const stoneGeo = (low, a = 0x9aa3cf, b = 0xb9c0e4) => lumps([[0, 0, 0, 0.5, a], [0.30, 0.20, 0.10, 0.30, b], [-0.26, -0.14, 0.18, 0.32, a], [0.02, 0.28, -0.22, 0.28, b]], low ? 0 : 1, kindOf('matt'), null);

export function makeDrift({ low = false, area = [-24, -24, 24, 48], free = [], y = [-5, 6], clouds = low ? 5 : 9, stones = low ? 6 : 14, seed = 7, tint = [0xc6b8a6, 0xe4d9c8] } = {}) {
  let s = seed * 9301 + 49297; const rnd = () => { s = (s * 16807) % 2147483647; return (s & 0xfffffff) / 0x10000000; }; const root = new THREE.Group(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), k = new THREE.Vector3(); root.name = 'drift'; let T = 0;
  const over = (x, z, r) => free.some(([a, b, c, d]) => x > a - r && x < c + r && z > b - r && z < d + r);
  const place = (n, size, below) => { const L = []; for (let t = 0; t < 900 && L.length < n; t++) { const x = area[0] + rnd() * (area[2] - area[0]), z = area[1] + rnd() * (area[3] - area[1]), r = size[0] + rnd() * rnd() * (size[1] - size[0]), h = y[0] + rnd() * (y[1] - y[0]); if (over(x, z, r * 2.2 + 0.8) && h > -2.2 - r) continue; if (below && h > 2.5 && rnd() < 0.6) continue; if (L.some((o) => Math.hypot(o.x - x, o.z - z, o.h - h) < (o.r + r) * 2.4 + 1.5)) continue; L.push({ x, z, h, r, a: rnd() * 2 * PI, w: 0.1 + rnd() * 0.16, v: (rnd() - 0.5) * 0.5, u: rnd() * 2 * PI }); } return L; };
  const kinds = [[cloudGeo(low), place(clouds, [0.45, 1.5], true), 'soft', 1], [stoneGeo(low, ...tint), place(stones, [0.22, 0.85], false), 'matt', 0]].map(([g, L, kind, cloud]) => { const m = new THREE.InstancedMesh(g, material(kind, { mixed: true, vertexColors: true, self: cloud ? 1.10 : 1 }), L.length); m.name = cloud ? 'driftClouds' : 'driftStones'; m.castShadow = false; m.receiveShadow = !cloud; m.userData.noCast = true; m.frustumCulled = false; root.add(m); return { m, L, cloud }; });
  const D = { root, kinds, update(dt) { T += dt; for (const { m, L, cloud } of kinds) { for (let i = 0; i < L.length; i++) { const o = L[i], b = Math.sin(T * o.w * 2 + o.u); if (cloud) { q.setFromEuler(e.set(0, o.a + Math.sin(T * 0.05 + o.u) * 0.2, 0)); p.set(o.x + Math.sin(T * 0.07 * (1 + o.w) + o.u) * 1.4, o.h + b * 0.14, o.z); k.set(o.r, o.r * (0.92 + 0.03 * b), o.r); } else { q.setFromEuler(e.set(o.a + T * o.v * 0.5, o.u + T * o.v, 0)); p.set(o.x, o.h + b * 0.25, o.z); k.setScalar(o.r); } m.setMatrixAt(i, m4.compose(p, q, k)); } m.instanceMatrix.needsUpdate = true; } }, dispose() { for (const { m } of kinds) { m.geometry.dispose(); m.dispose(); } root.removeFromParent(); } };
  D.update(0); return D;
}
