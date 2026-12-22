// HALFPIPE EXTREME, the night arena round the pipe (22 Dec 2026, Blender H): the pipe's snow, stands full of people, floodlight masts, the two rings of light.
// The pieces are models/hp3/arena-kit.glb (made by blender/hp3-arena/kit.py), their places arena-kit.json (made from course.json). One draw call per piece and detail level,
// only what the lens sees; the crowd hops and looks at him.
//   const A = await makeArena(E, T, { low, toyMaterial, parent, kit });      toyMaterial = the one from the toykit the world uses (the same ?v=, or the arena would miss the light);
//                             kit = { scene, info } when the two files are loaded already (info = the whole .json)
//   A.update(rdt, him)        every frame; him = { x, z } his place in the world      A.draw(s, camera)   every frame after the camera; s = where on the course the picture is taken
//   A.cheer(k)                the crowd jumps up, 0..1 (a landed trick 0.6, the last wall 1)
//   A.lamps                   [{ at, dir, len, r0, r1, glare }] for makeFloods (toysnow.js)
//   A.find('Ring_1')          the rings (origin in the middle, tilted along his flight)      A.solids [{ x, z, r, y0, y1 }]      A.tris   triangles of the last frame
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';

const FILE = '/sports/snow/models/hp3/arena-kit', V = '?v=1', cl = (v, a, b) => Math.max(a, Math.min(b, v)), TAU = Math.PI * 2;
const TINT = [0xffffff, 0xffd8cf, 0xcfdcff, 0xdcffea, 0xb8b8d2].map((c) => new THREE.Color(c));

export async function makeArena(E, T, o = {}) {
  const low = !!o.low, [g, K] = o.kit && o.kit.info.seats ? [o.kit, o.kit.info] : await Promise.all([new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync((o.file || FILE) + '.glb' + V), fetch((o.file || FILE) + '.json' + V).then((r) => r.json())]);
  const D = K.detail[low ? 'low' : 'high'], FAR = o.far || (low ? 210 : 280), root = new THREE.Group(); root.name = 'hp3arena'; (o.parent || E.scene).add(root); g.scene.updateMatrixWorld(true);
  const pt = {}, v = new THREE.Vector3(), eye = new THREE.Vector3(), q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), M = new THREE.Matrix4(), fr = new THREE.Frustum(), ball = new THREE.Sphere();
  const mat = (m) => { if (m.map) { m.map.anisotropy = low ? 2 : 4; m.map.colorSpace = THREE.SRGBColorSpace; } return /ToySnow/.test(m.name) ? o.toyMaterial('snow', { map: m.map, vertexColors: true, low }) : /Glow/.test(m.name) ? o.toyMaterial('glow', { vertexColors: true, keep: 1 }) : o.toyMaterial('plastic', { vertexColors: true, cap: 0.05, rim: 0.14 }); };

  // the packed file keeps its points as small whole numbers with a scale on the node: made into metres here, or the instances could not be placed
  const metres = (m) => { const a = m.geometry, b = new THREE.BufferGeometry(), nm = new THREE.Matrix3().getNormalMatrix(m.matrixWorld); for (const k in a.attributes) { const q = a.attributes[k]; if (k !== 'position' && k !== 'normal') { b.setAttribute(k, q); continue; } const f = new Float32Array(q.count * 3); for (let i = 0; i < q.count; i++) { v.fromBufferAttribute(q, i); if (k === 'position') v.applyMatrix4(m.matrixWorld); else v.applyMatrix3(nm).normalize(); v.toArray(f, i * 3); } b.setAttribute(k, new THREE.BufferAttribute(f, 3)); } b.setIndex(a.index); return b; };

  // ---------- a bucket for every piece and detail level: its shapes, and how many of them this frame shows
  const B = {}, many = (n) => (/^fan/.test(n) ? K.seats.at.length * 16 : Math.max(1, ((K.pieces[n.replace(/_LOD\d$/, '').replace(/^(stand|crowd)_back_/, '$1_').replace(/^crowd_([RL])_[ab]$/, 'stand_$1')] || {}).place || []).length));
  const nodes = {}; g.scene.traverse((n) => { if (n.name && (K.pieces[n.name.replace(/_LOD\d$/, '')])) nodes[n.name] = n; });
  for (const [name, n] of Object.entries(nodes)) {
    if (/^ring(_LOD\d)?$/.test(name)) continue; const cap = many(name), parts = [], fan = /^fan/.test(name); let tri = 0;
    n.traverse((m) => { if (!m.isMesh) return; const geo = metres(m);
      const im = new THREE.InstancedMesh(geo, mat(m.material), cap); im.name = 'A_' + name; im.frustumCulled = false; im.castShadow = false; im.userData.noCast = true; im.receiveShadow = /^pipe/.test(name); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.count = 0; im.visible = false;
      if (fan) { im.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3).fill(1), 3); im.instanceColor.setUsage(THREE.DynamicDrawUsage); } root.add(im); parts.push(im); tri += geo.index.count / 3; });
    B[name] = { parts, tri, cap, n: 0 }; }
  const put = (name, m, c = null) => { const b = B[name]; if (!b || b.n >= b.cap) return; for (const im of b.parts) { m.toArray(im.instanceMatrix.array, b.n * 16); if (c) c.toArray(im.instanceColor.array, b.n * 3); } b.n++; };

  // ---------- the places
  const at = (s, d, up, turn = 0) => { T.pos(s, d, pt); return new THREE.Matrix4().compose(v.set(pt.x, T.y(s) + up, pt.z), q.setFromAxisAngle(UP, T.heading(s) + turn), new THREE.Vector3(1, 1, 1)); };
  const items = [], rings = [], solids = [], lamps = [], rnd = ((a) => () => { a = (a * 16807) % 2147483647; return a / 2147483647; })(77);
  for (const [name, P] of Object.entries(K.pieces)) for (const p of P.place || []) {
    const m = at(p.s, p.d, p.up, p.turn), c = new THREE.Vector3(...P.min).add(new THREE.Vector3(...P.max)).multiplyScalar(0.5).applyMatrix4(m), r = new THREE.Vector3(...P.max).sub(new THREE.Vector3(...P.min)).length() / 2, it = { name, s: p.s, m, c, r, o: new THREE.Vector3().setFromMatrixPosition(m) };
    if (name === 'ring') { const G = new THREE.Group(); G.name = p.name; G.position.copy(it.o); G.rotation.set(-p.tilt, T.heading(p.s), 0, 'YXZ'); it.lv = ['ring', 'ring_LOD1'].map((n) => { const L = new THREE.Group(); nodes[n].traverse((x) => { if (x.isMesh) { const w = new THREE.Mesh(metres(x), mat(x.material)); w.name = p.name + '_' + n; w.userData.noCast = true; L.add(w); } }); G.add(L); return L; }); root.add(G); it.G = G; rings.push(it); continue; }
    if (name === 'mast') { const L = P.points.Lamp_1, a = new THREE.Vector3(...L.at).applyMatrix4(m), dir = new THREE.Vector3(...L.up).transformDirection(m); lamps.push({ at: a.toArray(), dir: dir.toArray(), len: 34, r0: 0.9, r1: 5.5, glare: 1.2 }); solids.push({ x: it.o.x, z: it.o.z, r: 1.1, y0: it.o.y - 1, y1: it.o.y + P.max[1] }); }
    if (/^stand_[RL]$/.test(name)) { const sd = name === 'stand_R' ? 1 : -1; it.side = name.slice(-1); it.ph = rnd() * TAU; it.face = T.heading(p.s) + sd * Math.PI / 2;
      it.fans = K.seats.at.map(([, x, a, z]) => { const f = at(p.s, p.d + sd * x, p.up + z); T.pos(p.s + a, p.d + sd * x, pt); return { x: pt.x, y: f.elements[13] - K.fall * a, z: pt.z, k: 0.94 + 0.16 * rnd(), ph: rnd() * TAU, w: 5 + 3 * rnd(), n: 'fan_' + 'abc'[Math.floor(rnd() * 3)], c: TINT[Math.floor(rnd() * TINT.length)] }; }); }
    items.push(it); }

  // ---------- every frame
  let t = 0, joy = 0, on = true, him = null; const hop = new THREE.Matrix4(), lift = (m, y) => { hop.copy(m); hop.elements[13] += y; return hop; }, S1 = new THREE.Vector3();
  const A = { root, lamps, solids, tris: 0, kit: K, find: (n) => root.getObjectByName(n) || null, cheer(k = 1) { joy = Math.max(joy, k); },
    update(rdt, h = null) { t += rdt; joy = Math.max(0, joy - rdt / 2.6); him = h; },
    draw(s, cam = E.camera) { const near = s > K.pieces.pipe_in.place[0].s - FAR; if (!near && !on) return; on = near; for (const n in B) B[n].n = 0; A.tris = 0;
      cam.updateMatrixWorld(); eye.setFromMatrixPosition(cam.matrixWorld); fr.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
      const sees = (it) => near && it.s < s + FAR && fr.intersectsSphere(ball.set(it.c, it.r)), amp = 0.10 + 0.42 * joy;
      for (const it of items) { if (!sees(it)) continue; const d = eye.distanceTo(it.o), n = it.name;
        if (it.fans) { const h = T.heading(it.s), back = (eye.x - it.o.x) * Math.sin(h) + (eye.z - it.o.z) * Math.cos(h) > 0, w = it.side, [d1, d2, d3] = D.stand;   // (back: the lens is further down the hill, so it needs the people who look that way)
          if (d >= d2) { put(back ? `stand_back_${w}${d > d3 ? '_LOD1' : ''}` : `stand_${w}_LOD${d > d3 ? 2 : 1}`, it.m); continue; }
          put(n, it.m); if (d >= d1) { const b = back ? 'back_' : ''; put(`crowd_${b}${w}_a`, lift(it.m, amp * Math.abs(Math.sin(t * 5.2 + it.ph)))); put(`crowd_${b}${w}_b`, lift(it.m, amp * Math.abs(Math.cos(t * 4.6 + it.ph)))); continue; }
          for (const f of it.fans) { let a = 0; if (him) { a = Math.atan2(him.x - f.x, him.z - f.z) - it.face; a = cl(Math.atan2(Math.sin(a), Math.cos(a)), -0.9, 0.9); }   // (never further: their backs are open)
            const e = Math.hypot(eye.x - f.x, eye.y - f.y, eye.z - f.z); M.compose(v.set(f.x, f.y + amp * Math.abs(Math.sin(t * f.w + f.ph)), f.z), q.setFromAxisAngle(UP, it.face + a), S1.setScalar(f.k)); put(e < D.fan ? f.n : f.n + '_LOD1', M, f.c); }
          continue; }
        if (/^pipe_track/.test(n)) { if (d < D.pipe_track) put(n, it.m); } else if (n === 'mast') put(d < D.mast[0] ? n : d < D.mast[1] ? 'mast_LOD1' : 'mast_LOD2', it.m); else if (D[n]) put(d < D[n] ? n : n + '_LOD1', it.m); else put(n, it.m); }
      for (const it of rings) { it.G.visible = near && it.s < s + FAR; if (!it.G.visible) continue; const l = eye.distanceTo(it.o) < D.ring ? 0 : 1; it.lv.forEach((L, i) => { L.visible = i === l; }); if (sees(it)) A.tris += K.pieces.ring.tris[l]; }
      for (const n in B) { const b = B[n]; for (const im of b.parts) { im.visible = b.n > 0; im.count = b.n; if (b.n) { im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; } } A.tris += b.n * b.tri; } } };
  return A;
}
