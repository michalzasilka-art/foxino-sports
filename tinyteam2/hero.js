// the heroes of models/heroes.glb (Blender A): one body, any colour, on any skeleton with the joints of sports/models/rob2. For every game: nothing here knows Tiny Team
// Who they are, with names and colours, says heroes.js
//   const h = dressHero({ THREE, look, gltf, skeleton, line: 0xff2e22, marks: 'fins' | 'halo', eyes: 'calm', low, contour: true })       look = the module future.js (its material() and kindOf())
//   parent.add(h.root)    root may hang anywhere in the scene, the skin follows the joints
//   h.form(0 | 1 | 2)     near 7 000, middle 3 000, far 900 triangles          h.pick(tall) chooses it, tall = his height / the height of the picture
//   h.eyes('happy')       calm calm_square happy surprised sad cross dizzy stars wink asleep          h.blink(0 .. 1)
//   h.shine(k)            how bright his lines are (1 = normal, 1.6 = a pulse)          h.jet(k) the light in his soles (0 = off .. 2)
//   h.colour(line)        another colour of his lines while the game runs          h.contour(on)       h.parts = every mesh (for shadows, for the place of a figure in one half of the picture)
// A third hero for another game: dressHero({ …, line: 0x18c95a, marks: 'halo' })
const NAMES = { fins: ['Fins', 'FinsLines'], halo: ['Halo', 'HaloLines'], none: [] }, GEO = new WeakMap(), kindOfName = (n) => /^[a-z]+/.exec(n)[0];

// many pieces of the file -> one drawing: the colour goes into the corners, the kind too (aK, future.js: mixed)
function together(THREE, list, look, paint) {
  let n = 0, t = 0; for (const m of list) { n += m.geometry.attributes.position.count; t += m.geometry.index.count; } const P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), K = new Float32Array(n), J = new Uint8Array(n * 4), W = new Float32Array(n * 4), I = new Uint16Array(t), v = new THREE.Vector3(); let a = 0, b = 0;
  for (const m of list) { const g = m.geometry, p = g.attributes, c = /paint/.test(m.material.name) ? paint : m.material.color, k = look.kindOf(kindOfName(m.material.name)); for (let i = 0; i < p.position.count; i++) { const j = a + i; v.fromBufferAttribute(p.position, i).toArray(P, j * 3); v.fromBufferAttribute(p.normal, i).normalize().toArray(N, j * 3); C[j * 3] = c.r * p.color.getX(i); C[j * 3 + 1] = c.g * p.color.getY(i); C[j * 3 + 2] = c.b * p.color.getZ(i); K[j] = k; J[j * 4] = p.skinIndex.getX(i); W[j * 4] = 1; } for (let i = 0; i < g.index.count; i++) I[b + i] = a + g.index.getX(i); a += p.position.count; b += g.index.count; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('aK', new THREE.BufferAttribute(K, 1)); g.setAttribute('skinIndex', new THREE.BufferAttribute(J, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4)); g.setIndex(new THREE.BufferAttribute(I, 1)); return g;
}
// the bigger skin for the contour: corners at the same place of the same joint become one, with one way out, so it has no gaps at the hard edges. list = [[a mesh, which joints of it], ...]
function hull(THREE, list) {
  const M = new Map(), P = [], N = [], J = [], I = [], v = new THREE.Vector3(), w = new THREE.Vector3(); for (const [m, take] of list) { if (/visor/.test(m.material.name)) continue; const p = m.geometry.attributes, X = m.geometry.index, id = []; for (let i = 0; i < p.position.count; i++) { v.fromBufferAttribute(p.position, i); const j = p.skinIndex.getX(i), k = [Math.round(v.x * 3000), Math.round(v.y * 3000), Math.round(v.z * 3000), j].join(); let q = M.get(k); if (q == null) { q = P.length / 3; M.set(k, q); P.push(v.x, v.y, v.z); N.push(0, 0, 0); J.push(j, 0, 0, 0); } id.push(q); }
    for (let i = 0; i < X.count; i += 3) { if (!take(p.skinIndex.getX(X.getX(i)))) continue; const [a, b, c] = [0, 1, 2].map((q) => id[X.getX(i + q)]); if (a === b || b === c || c === a) continue; I.push(a, b, c); v.fromArray(P, b * 3).sub(w.fromArray(P, a * 3)); const e = new THREE.Vector3().fromArray(P, c * 3).sub(w); v.cross(e).normalize(); for (const q of [a, b, c]) { N[q * 3] += v.x; N[q * 3 + 1] += v.y; N[q * 3 + 2] += v.z; } } }
  for (let i = 0; i < N.length; i += 3) v.fromArray(N, i).normalize().toArray(N, i); const g = new THREE.BufferGeometry(), W = new Float32Array(J.length); for (let i = 0; i < W.length; i += 4) W[i] = 1; g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(J, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4)); g.setIndex(I); return g;
}
// the thin line round the whole figure: ONE more drawing. It lies `back` metres behind him, so his own arms and legs cover it and only the line towards the world is left. Never thinner than `dots` points of the picture, whatever the lens and however many lenses share the picture (it asks the renderer by itself; CONTOUR.own = true: you set px yourself, the size of one point one metre away)
export const CONTOUR = { own: false, dots: 1.6, px: { value: 0.0016 }, wide: { value: 0.011 }, back: { value: 0.22 } };
const rim = (THREE, hex) => new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { c: { value: new THREE.Color(hex) }, px: CONTOUR.px, wide: CONTOUR.wide, back: CONTOUR.back }, vertexShader: `uniform float px, wide, back;
#include <common>
#include <skinning_pars_vertex>
void main() {
  #include <beginnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <skinning_vertex>
  vec4 p = modelViewMatrix * vec4(transformed, 1.0); p.xyz += normalize(normalMatrix * objectNormal) * clamp(-p.z * px, wide, 0.05); gl_Position = projectionMatrix * p;
  vec4 q = p; q.xyz *= 1.0 + back / max(length(p.xyz), 0.1); q = projectionMatrix * q; gl_Position.z = q.z / q.w * gl_Position.w; }`, fragmentShader: `uniform vec3 c; void main() { gl_FragColor = vec4(c, 1.0);
#include <colorspace_fragment>
}` });

// the wide head needs room: a hand on the head, a high five, a cheer. Every arm that would go through it swings out round it, hand, thumb and forearm.   const room = headRoom({ THREE, bones: { Head, ArmL, … } or the list of joints });
//   room.off()   before the joints get their new pose (takes the last push back)          room()   after the pose, when matrixWorld is fresh; room(0, 1) = only the right arm (the left one holds something)
// The egg of his head and the balls of his left arm, in the units of the skeleton, each seen from its joint. Another head: another egg
export const ROOM = { c: [0, 0.2026, -0.024], r: [0.369, 0.348, 0.319], arm: { Fore: [[0, -0.12, 0, 0.07], [0, -0.21, 0, 0.075]], Hand: [[0.055, -0.08, 0, 0.055], [-0.055, -0.08, 0, 0.055]], Fingers: [[0.055, -0.05, 0, 0.045], [-0.055, -0.05, 0, 0.045]], Tips: [[0.055, -0.045, 0, 0.04], [-0.055, -0.045, 0, 0.04]], Thumb: [[0, -0.01, 0, 0.045], [0.035, -0.09, 0, 0.042]] } };
export function headRoom({ THREE, bones, egg = ROOM, soft = 0.012 }) {
  const B = Array.isArray(bones) ? Object.fromEntries(bones.map((b) => [b.name, b])) : bones, V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion(), inv = new THREE.Matrix4(), c = V().fromArray(egg.c), p = V(), s = V(), n = V(), h = V(), ax = V(), dq = Q(), all = Q(), pq = Q(), keep = [Q(), Q()], did = [false, false];
  const arms = ['L', 'R'].map((e, i) => ({ arm: B['Arm' + e], balls: Object.entries(egg.arm).flatMap(([j, l]) => l.map(([x, y, z, r]) => ({ b: B[j + e], o: V().set(i ? -x : x, y, z), r, w: V() }))) }));
  const room = (l = 1, r = 1) => { const m = B.Head.matrixWorld; inv.copy(m).invert(); [l, r].forEach((k, i) => { did[i] = false; if (!(k > 0)) return; const A = arms[i]; s.setFromMatrixPosition(A.arm.matrixWorld).applyMatrix4(inv); all.identity(); for (const q of A.balls) q.w.copy(q.o).applyMatrix4(q.b.matrixWorld).applyMatrix4(inv).sub(s);
      for (let t = 0; t < 6; t++) { let far = 1e-4, at = null; for (const q of A.balls) { p.copy(q.w).add(s).sub(c); const e = Math.hypot(p.x / (egg.r[0] + q.r), p.y / (egg.r[1] + q.r), p.z / (egg.r[2] + q.r)); if (e >= 1) continue; const d = p.length() * (1 / Math.max(e, 0.15) - 1); if (d > far) { far = d; at = q; h.set(p.x / (egg.r[0] + q.r) ** 2, p.y / (egg.r[1] + q.r) ** 2, p.z / (egg.r[2] + q.r) ** 2).normalize(); } }
        if (!at) break; const L = at.w.length(); n.copy(at.w).divideScalar(L); h.addScaledVector(n, -h.dot(n)); if (h.lengthSq() < 1e-4) h.set(i ? -1 : 1, 0, 0).addScaledVector(n, -n.x * (i ? -1 : 1)); h.normalize(); ax.crossVectors(n, h).normalize(); dq.setFromAxisAngle(ax, Math.min(0.5, (far + soft) / L)); all.premultiply(dq); for (const q of A.balls) q.w.applyQuaternion(dq); }
      if (all.w > 0.99999) return; if (k < 1) all.slerp(dq.identity(), 1 - k); did[i] = true; keep[i].copy(A.arm.quaternion);
      // (the turn is written in the space of his head: head -> world -> the joint above the arm)
      B.Head.getWorldQuaternion(pq); all.premultiply(pq).multiply(dq.copy(pq).invert()); A.arm.parent.getWorldQuaternion(pq); all.premultiply(dq.copy(pq).invert()).multiply(pq); A.arm.quaternion.premultiply(all); A.arm.updateMatrixWorld(true); }); };
  room.off = () => { arms.forEach((A, i) => { if (did[i]) A.arm.quaternion.copy(keep[i]); did[i] = false; }); }; return room;
}

export function dressHero({ THREE, look, gltf, skeleton, line = 0xff2e22, paint, marks = 'fins', eyes = 'calm', low = false, contour = true, bright = 1.36 }) {
  const view = new THREE.Vector4(), root = new THREE.Group(), src = {}, own = NAMES[marks] || [], order = skeleton.bones.map((b) => b.name), F = [], parts = []; root.name = 'Hero'; const pc = new THREE.Color(paint ?? line);
  gltf.scene.traverse((o) => { if (o.isMesh) { let n = o; while (n && !/^(Body|Lines|Jets|Fins|Halo|Face_)/.test(n.name)) n = n.parent; if (n) (src[n.name] = src[n.name] || []).push(o); } });
  // the joints may stand in another order in the other file
  const from = (() => { for (const k in src) for (const m of src[k]) if (m.isSkinnedMesh) return m.skeleton.bones.map((b) => order.indexOf(b.name)); })(); if (from.some((i) => i < 0)) throw Error('hero: a joint is missing in this skeleton');
  const skin = (g, m, o = {}) => { const s = new THREE.SkinnedMesh(g, m); s.bind(skeleton, new THREE.Matrix4()); s.frustumCulled = false; s.castShadow = !!o.cast; s.receiveShadow = !!o.get; root.add(s); parts.push(s); return s; };
  const inOrder = (g) => { const q = g.attributes.skinIndex; for (let i = 0; i < q.count; i++) q.setX(i, from[q.getX(i)]); return g; }, solid = look.material('shell', { mixed: true, vertexColors: true, self: bright, glow: 1.45, own: true }), glow = look.material('glow', { color: line, self: 1.45, own: true }), jets = look.material('glow', { color: 0xffd9a0, self: 1.3, own: true }), rm = contour ? rim(THREE, line) : null;
  for (const e of ['', '_LOD1', '_LOD2']) { const L = (n) => src[n + e] || [], bare = (l) => together(THREE, l, look, pc), B = [...L('Body'), ...(own[0] ? L(own[0]) : [])], G = [...L('Lines'), ...(own[1] ? L(own[1]) : [])], f = [skin(inOrder(bare(B)), solid, { get: true }), skin(inOrder(bare(G)), glow)]; if (L('Jets').length) f.push(skin(inOrder(bare(L('Jets'))), jets)); if (rm) { const all = ['Body', 'Lines', 'Jets', ...own], names = src.Body[0].skeleton.bones.map((b) => b.name), fine = (j) => /^(Head|Hand|Fingers|Tips|Thumb)/.test(names[j]), next = { '': '_LOD1', _LOD1: '_LOD2' }[e], of = (x) => all.flatMap((n) => src[n + x] || []);   // (head and hands of the same form, there one sees the line; the rest from the next lighter one)
      const list = !next ? of(e).map((m) => [m, () => true]) : [...of(e).map((m) => [m, fine]), ...of(next).map((m) => [m, (j) => !fine(j)])], h = skin(inOrder(hull(THREE, list)), rm); h.renderOrder = 2; h.userData.contour = true; h.onBeforeRender = (R, _, cam) => { if (CONTOUR.own) return; CONTOUR.px.value = CONTOUR.dots * 2 * R.getPixelRatio() / (cam.projectionMatrix.elements[5] * R.getCurrentViewport(view).w); rm.uniformsNeedUpdate = true; }; f.push(h); } F.push(f); }
  // his shadow: always thrown by the light form (600 triangles instead of 5 000), which is not drawn in the picture itself
  { const a = F[F.length - 1][0].geometry, g = new THREE.BufferGeometry(); for (const k in a.attributes) g.setAttribute(k, a.attributes[k]); g.setIndex(a.index); g.setDrawRange(0, 0); const s = skin(g, solid, { cast: true }); s.name = 'HeroShade'; s.onBeforeShadow = () => { g.drawRange.count = Infinity; }; s.onAfterShadow = () => { g.drawRange.count = 0; }; }
  // the eyes hang on the joint of his head
  const head = skeleton.bones[order.indexOf('Head')], light = look.material('glow', { vertexColors: true, color: 0xfff4dc, self: 1.35, own: true }), E = {}, eye = new THREE.Group(); eye.name = 'HeroEyes'; head.add(eye); for (const k in src) if (/^Face_/.test(k)) { const m = src[k][0], q = new THREE.Mesh(m.geometry, light); let n = m; while (n.name !== k) n = n.parent; q.position.copy(n.position); q.name = 'Hero' + k; q.visible = false; eye.add(q); E[k.slice(5)] = q; parts.push(q); }
  let k0 = -1, e0 = '', on = contour; const h = { root, parts, eye, names: Object.keys(E), form(k) { if (k === k0) return; k0 = k; F.forEach((L, i) => { for (const m of L) m.visible = i === k && (on || !m.userData.contour); }); }, pick(t) { h.form(t > (low ? .34 : .24) ? 0 : t > (low ? .062 : .05) ? 1 : 2); },
    eyes(n) { if (n === e0 || !E[n]) return; for (const i in E) E[i].visible = i === n; e0 = n; }, blink(x) { eye.children.forEach((q) => { q.scale.y = 1 - .88 * Math.min(1, Math.max(0, x)); }); }, shine(x) { glow.userData.U.uSelf.value = glow.userData.U.uGlow.value = 1.45 * x; }, jet(x) { jets.userData.U.uSelf.value = jets.userData.U.uGlow.value = Math.max(.35, 1.3 * x); },
    colour(c) { glow.color.set(c); if (rm) rm.uniforms.c.value.set(c); }, contour(x) { on = x && !!rm; const k = k0; k0 = -1; h.form(k); }, drop() { eye.removeFromParent(); root.removeFromParent(); for (const p of parts) p.geometry.dispose(); }, get now() { return { form: k0, eyes: e0 }; } };
  h.form(0); h.eyes(eyes); return h;
}
