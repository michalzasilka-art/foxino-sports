// One drawing for every node of a model from Blender (Blender D): the van goes from 58 drawings to 22, a planet from 18 to 4.
//   const van = oneMesh((await loader.loadAsync('./models/van.glb')).scene);      instead of fit(scene). Names, places and turns of the nodes stay; the glass stays its own drawing.
// The five materials become the number aK in every corner, as in forms.js, and all nodes share one material('shell', { mixed: true, vertexColors: true }).
import * as THREE from '/penalty/lib/three.module.min.js';
import { material, kindOf } from './future.js';
const bare = (o) => !o.name || /^mesh_/.test(o.name);      // (what the loader and gltfpack put between a node and its triangles)
export function oneMesh(root, { cast = true } = {}) {
  root.updateMatrixWorld(true); const todo = []; root.traverse((o) => { if (o === root || !bare(o)) todo.push(o); });
  for (const node of todo) {
    const L = [], inv = node.matrixWorld.clone().invert(); (function down(o) { for (const c of o.children) if (bare(c)) { if (c.isMesh) L.push(c); down(c); } })(node); if (node.isMesh) L.push(node); if (!L.length) continue;
    const kind = (m) => (/^F_([A-Za-z]+)/.exec(m.material.name || '') || ['', 'matt'])[1].toLowerCase(), v = new THREE.Vector3(), out = [];
    for (const [M, glass] of [[L.filter((m) => kind(m) !== 'glass'), false], [L.filter((m) => kind(m) === 'glass'), true]]) {
      if (!M.length) continue; const nv = M.reduce((a, m) => a + m.geometry.attributes.position.count, 0), P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3).fill(1), K = new Float32Array(nv), I = []; let a = 0;
      for (const m of M) { const g = m.geometry, p = g.attributes.position, n = g.attributes.normal, c = g.attributes.color, T = new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld), R = new THREE.Matrix3().getNormalMatrix(T), k = kindOf(kind(m));
        for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(T).toArray(P, (a + i) * 3); v.fromBufferAttribute(n, i).applyMatrix3(R).normalize().toArray(N, (a + i) * 3); if (c) { C[(a + i) * 3] = c.getX(i); C[(a + i) * 3 + 1] = c.getY(i); C[(a + i) * 3 + 2] = c.getZ(i); } K[a + i] = k; }
        const x = g.index; if (x) for (let i = 0; i < x.count; i++) I.push(a + x.getX(i)); else for (let i = 0; i < p.count; i++) I.push(a + i); a += p.count; }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); if (!glass) g.setAttribute('aK', new THREE.BufferAttribute(K, 1)); g.setIndex(I); g.computeBoundingSphere();
      const all = M.every((m) => kind(m) === 'glow'), q = new THREE.Mesh(g, glass ? material('glass', { color: 0xffffff }) : material('shell', { mixed: true, vertexColors: true })); q.castShadow = cast && !glass && !all; q.receiveShadow = !glass; out.push(q);
    }
    for (const m of L) { m.geometry.dispose(); if (m !== node) m.removeFromParent(); }
    if (node.isMesh) { const h = new THREE.Group(); h.name = node.name; h.position.copy(node.position); h.quaternion.copy(node.quaternion); h.scale.copy(node.scale); h.userData = node.userData; const up = node.parent; for (const c of [...node.children]) h.add(c); if (up) { up.add(h); node.removeFromParent(); } h.add(...out); } else node.add(...out);
  }
  root.traverse((o) => { for (const c of [...o.children]) if (bare(c) && !c.isMesh && !c.children.length) c.removeFromParent(); }); return root;
}
