// TINY TEAM 2 · the platform kit of Blender C (models/kit.glb, guide: blender/tf-c/KIT.md) in the light of future.js (Coder 3, 23 Dec 2026)
//   const K = await loadKit({ low, accent: DAY.def.strong });
//   K.floor({ x, y, z, w: 16, d: 24, way: 3 })          a platform of any size (metres, multiples of 2; x, z = its middle, y = the TOP): corners, edges, middle, engines. One line of light runs round it
//   K.add('tile-2', { x, y, z, yaw, way, color })        one piece: tiles, ramps, paths, slides, rails, pipes, engines, studs … -> a handle: .move(x, y, z, yaw)  .show(true | false)  .tint(colour)
//   scene.add(K.done());                                 every kind of piece = ONE drawing, however many there are (and one for its far form)
//   K.update(dt, [whoA, whoB], cameras);                 in every picture. The line of light wakes near their feet and the light runs ahead to the next numbers of way; far pieces get their light form, what no lens sees is left out
//   const gate = K.thing('gate', { colours: { 1: RED, 2: YELLOW, 3: BLUE } });   a thing with parts that move (button, lever, gate …): its own tree with the names of KIT.md. scene.add(gate)
//   shape(gate, 'gate-door-1', 'open', 0.5);             the eyelids of a door: 'open' or 'squeeze', both lids together
// Words and pictures: the meshes in gate-word-N, sign-face keep their uv (0..1); give them your own MeshBasicMaterial({ map }).
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { material, fit, join, LIGHT, PEARL } from './future.js?v=1';

const FLOOR = /^(tile|round|long|floor|path|ramp|slide)-?/, PLAIN = /word|face/, PI = Math.PI;
let file = null;   // (one file for all levels)
export function loadKit(o = {}) { if (!file) file = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(o.url || new URL('./models/kit.glb?v=1', import.meta.url).href); return file.then((g) => makeKit(g.scene, o)); }

// the words and pictures of a piece: their uv go from 0 to 1 whatever the packing made of them
const flat = (g) => { const u = g.attributes.uv; if (!u) return; let w = 0, h = 0; for (let i = 0; i < u.count; i++) { w = Math.max(w, u.getX(i)); h = Math.max(h, u.getY(i)); } if (w > 0.97 && w < 1.03) return; const a = new Float32Array(u.count * 2); for (let i = 0; i < u.count; i++) { a[i * 2] = u.getX(i) / (w || 1); a[i * 2 + 1] = u.getY(i) / (h || 1); } g.setAttribute('uv', new THREE.BufferAttribute(a, 2)); };
export function shape(root, start, name, v) { root.traverse((m) => { if (!m.isMesh || !m.morphTargetDictionary || m.morphTargetDictionary[name] == null) return; for (let q = m; q && q !== root.parent; q = q.parent) if (q.name && q.name.startsWith(start)) { m.morphTargetInfluences[m.morphTargetDictionary[name]] = v; return; } }); }

export function makeKit(scene, { low = false, accent = 0xe8402c, ground = 0xe9e4ee, cast = true } = {}) {
  const root = new THREE.Group(), P = new Map(), all = [], m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), s3 = new THREE.Vector3(), c = new THREE.Color(); root.name = 'kit'; scene.updateMatrixWorld(true); scene.traverse((m) => { if (m.isMesh && PLAIN.test(m.name)) flat(m.geometry); });
  const bake = (name) => { const n = scene.getObjectByName(name); if (!n) return null; const L = []; n.traverse((m) => { if (m.isMesh && !PLAIN.test(m.name)) L.push(m); }); const fl = FLOOR.test(name);
    return join(L, n.matrixWorld.clone().invert(), { ground, white: 'colour', kind: (k, y, up) => k === 'colour' ? 'accent' : fl && k === 'matt' ? 'floor' : fl && k === 'glow' && up > 0.7 ? 'line' : k }); };
  const kindOfPiece = (name) => { if (P.has(name)) return P.get(name); const g = bake(name); if (!g) throw new Error('kit: no piece ' + name); const p = { name, near: g, far: bake(name + '-far'), box: g.boundingBox, r: g.boundingSphere.center.length() + g.boundingSphere.radius, L: [], M: [] }; P.set(name, p); return p; };
  const mat = material('shell', { mixed: true, tile: 'kit', vertexColors: true, glow: 1.45 }), fr = [new THREE.Frustum(), new THREE.Frustum()], ball = new THREE.Sphere(); let wait = 0, ready = false;
  const put = (h) => { h.m.compose(v.set(h.x, h.y, h.z), q4.setFromAxisAngle(Y, h.yaw), s3.setScalar(h.s)); if (h.mesh) { h.mesh.setMatrixAt(h.i, h.m); h.mesh.instanceMatrix.needsUpdate = true; } };
  const fill = (mesh, L) => { const T = mesh.geometry.attributes.aT, A = mesh.geometry.attributes.aAcc; L.forEach((h, i) => { h.mesh = mesh; h.i = i; mesh.setMatrixAt(i, h.m); T.setXYZW(i, h.ox, h.oz, h.way, h.seam); c.set(h.color ?? accent).toArray(A.array, i * 3); }); mesh.count = L.length; mesh.visible = L.length > 0; mesh.instanceMatrix.needsUpdate = T.needsUpdate = A.needsUpdate = true; };
  const K = { root, all, front: -99, scene,
    add(name, o = {}) { const p = kindOfPiece(name), w = p.box.max.x - p.box.min.x, d = p.box.max.z - p.box.min.z, odd = (a) => (Math.round(a) % 4 === 0 ? 0 : 1);
      const h = { name, p, x: o.x || 0, y: o.y || 0, z: o.z || 0, yaw: o.yaw || 0, s: o.s || 1, way: o.way ?? -1, color: o.color, on: true, m: new THREE.Matrix4(), mesh: null, i: 0, ox: odd(w), oz: odd(d), seam: Math.max(w, d) < 1.5 || /^(slide|round)/.test(name) ? 0 : /^tile|^long/.test(name) ? 1 : 2,
        move(x, y, z, yaw = h.yaw) { h.x = x; h.y = y; h.z = z; h.yaw = yaw; put(h); return h; }, show(on = true) { if (h.on !== on) { h.on = on; wait = 0; } return h; }, tint(col) { h.color = col; p.key = ''; wait = 0; return h; } };
      put(h); p.L.push(h); all.push(h); if (ready) build(p); return h; },
    floor(o) { const { x = 0, y = 0, z = 0, w = 8, d = 8, way = -1, color } = o, out = [], q = (n, a, b, yaw = 0) => out.push(K.add(n, { x: x + a, y, z: z + b, yaw, way, color }));
      if (w <= 4 && d <= 4 && (w === d || w + d === 6)) q(w === d ? 'tile-' + w : 'long-2x4', 0, 0, w > d ? PI / 2 : 0);
      else { const u = w >= 8 && d >= 8 && w % 4 === 0 && d % 4 === 0 ? 4 : 2, X = w / 2 - u / 2, Z = d / 2 - u / 2;   // (a corner's outer sides look to -z and -x, an edge's to -z)
        for (const [a, b, t] of [[-X, -Z, 0], [-X, Z, PI / 2], [X, Z, PI], [X, -Z, -PI / 2]]) q('floor-corner-' + u, a, b, t);
        for (let a = -X + u; a < X - 0.1; a += u) { q('floor-edge-' + u, a, -Z, 0); q('floor-edge-' + u, a, Z, PI); } for (let b = -Z + u; b < Z - 0.1; b += u) { q('floor-edge-' + u, -X, b, PI / 2); q('floor-edge-' + u, X, b, -PI / 2); }
        for (let a = -X + u; a < X - 0.1; a += u) for (let b = -Z + u; b < Z - 0.1; b += u) if (!(o.holes || []).some(([i, j]) => Math.abs(i - a) < u / 2 && Math.abs(j - b) < u / 2)) q('floor-mid-' + u, a, b);
        if (o.engine !== false) { const n = Math.max(1, Math.round(w / 12)), k = Math.max(1, Math.round(d / 12)); for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) out.push(K.add('engine', { x: x + ((i + 0.5) / n - 0.5) * w, y, z: z + ((j + 0.5) / k - 0.5) * d, color })); } }
      const rect = { x, y, z, w, d, way, yaw: 0, floor: true }; K.rects.push(rect); return { pieces: out, rect, move(a, b, e) { for (const h of out) h.move(h.x + a - rect.x, h.y + b - rect.y, h.z + e - rect.z); rect.x = a; rect.y = b; rect.z = e; } }; },
    rects: [],
    // (its far form is inside: it follows the near one by itself, part for part; K.update shows the right one)
    thing(name, o = {}) { const one = (nm) => { const n = scene.getObjectByName(nm); if (!n) return null; const g = n.clone(true); g.position.set(0, 0, 0); return fit(g, { one: true, plain: PLAIN, colour: accent, ground, ...o }); }, near = one(name), far = o.far === false ? null : one(name + '-far'); if (!near) throw new Error('kit: no piece ' + name);
      const g = new THREE.Group(), pairs = []; g.name = name; g.position.set(o.x || 0, o.y || 0, o.z || 0); g.rotation.y = o.yaw || 0; g.add(near); if (far) { g.add(far); far.visible = false; far.traverse((q) => { if (q.isMesh) q.castShadow = false; if (q === far || !q.name.startsWith(name + '-far-')) return; const a = near.getObjectByName(name + q.name.slice(name.length + 4)); if (a) pairs.push([a, q, a.children.find((c) => c.morphTargetInfluences), q.children.find((c) => c.morphTargetInfluences)]); }); }
      K.things.push({ g, near, far, pairs, r: scene.getObjectByName(name) ? new THREE.Box3().setFromObject(scene.getObjectByName(name)).getSize(new THREE.Vector3()).length() / 2 : 1 }); return g; },
    things: [],
    done() { ready = true; for (const p of P.values()) build(p); return root; },
    // on which numbered floor is this place?
    at(x, y, z) { let best = null; const see = (h, w, d, y0, y1) => { const dx = x - h.x, dz = z - h.z, cs = Math.cos(h.yaw), sn = Math.sin(h.yaw), a = dx * cs - dz * sn, b = dx * sn + dz * cs; if (h.way >= 0 && Math.abs(a) <= w / 2 && Math.abs(b) <= d / 2 && y > h.y + y0 - 0.6 && y < h.y + y1 + 0.8 && (!best || h.way > best.way)) best = h; };
      for (const r of K.rects) see(r, r.w, r.d, 0, 0); for (const h of all) if (h.on && FLOOR.test(h.name)) see(h, h.p.box.max.x - h.p.box.min.x, h.p.box.max.z - h.p.box.min.z, 0, Math.max(0, h.p.box.max.y)); return best; },
    update(dt, who = [], cams = []) { let best = -99; for (const w of who) { const h = w && K.at(w.x, w.y, w.z); if (h && h.way > best) best = h.way; } if (best > -90) LIGHT.uCur.value = K.front = best; if ((wait -= dt) <= 0) { wait = 0.15; K.sort(cams); }
      for (const t of K.things) if (t.far && t.far.visible && t.g.visible) for (const [a, b, m, n] of t.pairs) { b.position.copy(a.position); b.quaternion.copy(a.quaternion); b.scale.copy(a.scale); b.visible = a.visible; if (a.isMesh && b.isMesh && PLAIN.test(a.name)) b.material = a.material; if (m && n) for (let i = 0; i < n.morphTargetInfluences.length; i++) n.morphTargetInfluences[i] = m.morphTargetInfluences[i] || 0; } },
    // near or far form, seen or not: worked out seven times a second, with room to spare at the sides
    sort(cams) { const N = Math.min(2, cams.length), D = low ? 9 : 17; for (let i = 0; i < N; i++) { const k = cams[i]; k.updateMatrixWorld(); fr[i].setFromProjectionMatrix(m4.multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse)); }
      for (const t of K.things) if (t.far) { t.g.getWorldPosition(v); let d = N ? 1e9 : 0; for (let i = 0; i < N; i++) d = Math.min(d, v.distanceTo(cams[i].position)); const far = d > (low ? 9 : 20) + t.r * (low ? 2.5 : 6) + (t.near.visible ? 0 : -1.5); t.near.visible = !far; t.far.visible = far; }
      for (const p of P.values()) { const A = [], B = []; let key = ''; for (let j = 0; j < p.L.length; j++) { const h = p.L[j]; h.mesh = null; if (!h.on) continue; let see = !N, d = N ? 1e9 : 0; for (let i = 0; i < N; i++) { const e = cams[i].position, a = Math.hypot(h.x - e.x, h.y - e.y, h.z - e.z); ball.center.set(h.x, h.y, h.z); ball.radius = p.r * h.s + 2.5; if (a < 7 + p.r || fr[i].intersectsSphere(ball)) { see = true; d = Math.min(d, a - p.r * 0.5); } }
          if (!see) continue; const far = !!p.far && d > D + (h.far ? -1.5 : 0); h.far = far; (far ? B : A).push(h); key += (far ? 'f' : 'n') + j; }
        for (const h of A) h.mesh = p.M[0]; for (const h of B) h.mesh = p.M[1]; if (key !== p.key && p.M.length) { p.key = key; fill(p.M[0], A); if (p.M[1]) fill(p.M[1], B); } } },
    dispose() { for (const p of P.values()) for (const m of p.M) { m.geometry.dispose(); m.dispose(); } root.removeFromParent(); } };
  function build(p) { for (const m of p.M) { m.geometry.dispose(); m.dispose(); m.removeFromParent(); } p.key = ''; const n = p.L.length; p.M = [p.near, p.far].filter(Boolean).map((g0, i) => { const g = g0.clone(), m = new THREE.InstancedMesh(g, mat, n); g.setAttribute('aT', new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4)); g.setAttribute('aAcc', new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3)); m.castShadow = cast && !i; m.receiveShadow = true; m.frustumCulled = false; m.name = 'kit_' + p.name + (i ? '-far' : ''); m.count = 0; m.visible = false; root.add(m); return m; }); fill(p.M[0], p.L.filter((h) => h.on)); wait = 0; }
  return K;
}
