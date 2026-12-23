// HALFPIPE EXTREME, the night arena: round the pipe, the big air and the finish (22 Dec 2026, Blender H): the pipe's snow, stands full of people, floodlight masts, the two rings of light.
// The pieces are models/hp3/arena-kit.glb and arena-big.glb (made by blender/hp3-arena/kit.py and kit_big.py), their places in the .json beside them (made from course.json). One draw call per piece and detail level,
// only what the lens sees; the crowd hops and looks at him.
//   const A = await makeArena(E, T, { low, toyMaterial, parent, kit });      toyMaterial = the one from the toykit the world uses (the same ?v=, or the arena would miss the light);
//                             kit = { scene, info } when the two files are loaded already (info = the whole .json)
//   A.update(rdt, him)        every frame; him = { x, z } his place in the world      A.draw(s, camera)   every frame after the camera; s = where on the course the picture is taken
//   A.cheer(k)                the crowd jumps up, 0..1 (a landed trick 0.6, the last wall 1)
//   A.lamps                   [{ at, dir, len, r0, r1, glare }] for makeFloods (toysnow.js)
//   A.fires / A.rockets / A.searches / A.signs / A.screens    [{ name, at, dir, scale }] in the world: where fire burns, fireworks start, searchlights stand; the empty plate for FINISH and the
//                             big screens (scale = [width, height]; dir = the way they look)
//   A.podium                  the podium for makePodium({ stump }): front = +z, origin on the snow, steps as STUMPS
//   A.free(x, z, r)           false where a stand, a mast, a gate stands: no tree there
//   A.find('Ring_1')          the rings (origin in the middle, tilted along his flight)      A.solids [{ x, z, r, y0, y1 }]      A.tris   triangles of the last frame
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { load as loadU, getJson, uFile } from '/sports/ultra.js?v=2';
import { makeCrowd } from '../toy/crowd/toycrowd2.js?v=5';

const FILE = '/sports/snow/models/hp3/arena-kit', BIG = '/sports/snow/models/hp3/arena-big', V = '?v=2', cl = (v, a, b) => Math.max(a, Math.min(b, v)), TAU = Math.PI * 2;
const TINT = [];

export async function makeArena(E, T, o = {}) {
  // (Ultra: the pieces from <file>-u.glb; its .json only if there is a <file>-u.json: other places, or detail.ultra = the distances of the steps)
  const get = async (f) => { const j = f + '.json' + V, [g, i] = await Promise.all([loadU((n) => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(n), f + '.glb' + V), getJson(j)]); return [g, g.ultra ? await getJson(uFile(j)).catch(() => i) : i]; };
  const low = !!o.low, [[g, K0], big] = await Promise.all([o.kit && o.kit.info.seats ? [o.kit, o.kit.info] : get(FILE), o.big === false ? null : get(BIG).catch((e) => { console.warn('halfpipe: no big-air pieces', String(e).slice(0, 120)); return null; })]);
  TINT.length = 0; TINT.push(...K0.seats.tint.map((c) => new THREE.Color(c)));
  // both kits as one: the second also has more places for pieces of the first
  const K = big ? { ...K0, pieces: { ...K0.pieces, ...big[1].pieces }, detail: Object.fromEntries(['high', 'low', 'ultra'].map((k) => [k, { ...(K0.detail[k] || (k === 'ultra' && K0.detail.high)), ...(big[1].detail[k] || (k === 'ultra' && big[1].detail.high)), fine: { ...(K0.detail[k] || {}).fine, ...(big[1].detail[k] || {}).fine } }])) } : K0; for (const [n, L] of Object.entries(big ? big[1].more : {})) if (K.pieces[n]) K.pieces[n] = { ...K.pieces[n], place: [...K.pieces[n].place, ...L] };
  const D = K.detail[low ? 'low' : o.ultra && K.detail.ultra ? 'ultra' : 'high'], FAR = o.far || (low ? 210 : o.ultra ? 400 : 280), root = new THREE.Group(); root.name = 'hp3arena'; (o.parent || E.scene).add(root); const scenes = [g.scene, ...(big ? [big[0].scene] : [])]; for (const x of scenes) x.updateMatrixWorld(true);
  const pt = {}, v = new THREE.Vector3(), eye = new THREE.Vector3(), q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), M = new THREE.Matrix4(), fr = new THREE.Frustum(), ball = new THREE.Sphere();
  // (a piece that is white all over has no colours in the packed file: read all the same, they would be black)
  const MATS = new Map(), mat = (m, geo) => { const c = !!geo.getAttribute('color'), k = m.name + (m.map ? m.map.uuid : '') + c; if (!MATS.has(k)) MATS.set(k, make(m, c)); return MATS.get(k); }, make = (m, vertexColors) => { if (m.map) { m.map.anisotropy = low ? 2 : 4; m.map.colorSpace = THREE.SRGBColorSpace; } return /ToySnow/.test(m.name) ? o.toyMaterial('snow', { map: m.map, vertexColors, low }) : /Glow/.test(m.name) ? o.toyMaterial('glow', { vertexColors, keep: 1 }) : o.toyMaterial('plastic', { vertexColors, cap: 0.05, rim: 0.14 }); };

  // the packed file keeps its points as small whole numbers with a scale on the node: made into metres here, or the instances could not be placed
  const metres = (m) => { const a = m.geometry, b = new THREE.BufferGeometry(), nm = new THREE.Matrix3().getNormalMatrix(m.matrixWorld); for (const k in a.attributes) { const q = a.attributes[k]; if (k !== 'position' && k !== 'normal') { b.setAttribute(k, q); continue; } const f = new Float32Array(q.count * 3); for (let i = 0; i < q.count; i++) { v.fromBufferAttribute(q, i); if (k === 'position') v.applyMatrix4(m.matrixWorld); else v.applyMatrix3(nm).normalize(); v.toArray(f, i * 3); } b.setAttribute(k, new THREE.BufferAttribute(f, 3)); } b.setIndex(a.index); return b; };

  // ---------- a bucket for every piece and detail level: its shapes, and how many of them this frame shows
  // (23 Dec 2026: the toy people of all games in winter clothes, sports/toy/crowd/CROWD-USE.md; o.people = 'old' or ?people=old: the small cardboard ones of the kit)
  const NEW = (o.people || (typeof location !== 'undefined' && new URLSearchParams(location.search).get('people'))) !== 'old'; let CR = null;
  const B = {}, many = (n) => (/^fan/.test(n) ? K.seats.at.length * 16 : Math.max(1, ((K.pieces[n.replace(/_(LOD\d|M|H)$/, '').replace(/_back_/, '_').replace(/^(level)?crowd_([RL])_[ab]$/, (x, l, w) => (l || 'stand') + '_' + w)] || {}).place || []).length));
  const nodes = {}; for (const x of scenes) x.traverse((n) => { if (n.name && (K.pieces[n.name.replace(/_(LOD\d|M|H)$/, '')])) nodes[n.name] = n; });
  for (const [name, n] of Object.entries(nodes)) {
    if (/^(ring|podium)(_LOD\d|_M|_H)?$/.test(name) || (NEW && /^(fan|crowd_|levelcrowd)/.test(name))) continue; const cap = many(name), parts = [], fan = /^fan/.test(name); let tri = 0;
    n.traverse((m) => { if (!m.isMesh) return; const geo = metres(m);
      const im = new THREE.InstancedMesh(geo, mat(m.material, geo), cap); im.name = 'A_' + name; im.frustumCulled = false; im.castShadow = false; im.userData.noCast = true; im.receiveShadow = /^pipe/.test(name); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.count = 0; im.visible = false;
      if (fan) { im.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3).fill(1), 3); im.instanceColor.setUsage(THREE.DynamicDrawUsage); } root.add(im); parts.push(im); tri += geo.index.count / 3; });
    B[name] = { parts, tri, cap, n: 0 }; }
  // Ultra: up to fine[0] metres the finest model, up to fine[1] the middle one (if there is one), then the model of High
  const fine = (n, d) => { const u = D.fine && D.fine[n]; return !u || !B[n + '_H'] || d < u[0] ? n : d < u[1] && B[n + '_M'] ? n + '_M' : n + '_H'; };
  const put = (name, m, c = null) => { const b = B[name]; if (!b || b.n >= b.cap) return; for (const im of b.parts) { m.toArray(im.instanceMatrix.array, b.n * 16); if (c) c.toArray(im.instanceColor.array, b.n * 3); } b.n++; };

  // ---------- the places
  const at = (s, d, up, turn = 0) => { T.pos(s, d, pt); return new THREE.Matrix4().compose(v.set(pt.x, T.y(s) + up, pt.z), q.setFromAxisAngle(UP, T.heading(s) + turn), new THREE.Vector3(1, 1, 1)); };
  const items = [], rings = [], solids = [], lamps = [], foot = [], PTS = { Fire: [], Rocket: [], Search: [], Sign: [], Screen: [] }, rnd = ((a) => () => { a = (a * 16807) % 2147483647; return a / 2147483647; })(77);
  for (const [name, P] of Object.entries(K.pieces)) for (const p of P.place || []) {
    const turn = p.turn || 0, m = at(p.s, p.d, p.up, turn), c = new THREE.Vector3(...P.min).add(new THREE.Vector3(...P.max)).multiplyScalar(0.5).applyMatrix4(m), r = new THREE.Vector3(...P.max).sub(new THREE.Vector3(...P.min)).length() / 2, it = { name, s: p.s, h: T.heading(p.s) + turn, m, c, r, o: new THREE.Vector3().setFromMatrixPosition(m) };
    if (name === 'ring') { const G = new THREE.Group(); G.name = p.name; G.position.copy(it.o); G.rotation.set(-p.tilt, T.heading(p.s), 0, 'YXZ'); it.lv = ['ring', ...(nodes.ring_H ? ['ring_H'] : []), 'ring_LOD1'].map((n) => { const L = new THREE.Group(); nodes[n].traverse((x) => { if (x.isMesh) { const w = new THREE.Mesh(metres(x), mat(x.material, x.geometry)); w.name = p.name + '_' + n; w.userData.noCast = true; L.add(w); L.userData.tri = (L.userData.tri || 0) + w.geometry.index.count / 3; } }); G.add(L); return L; }); root.add(G); it.G = G; rings.push(it); continue; }
    if (name === 'mast') { const L = P.points.Lamp_1, a = new THREE.Vector3(...L.at).applyMatrix4(m), dir = new THREE.Vector3(...L.up).transformDirection(m); lamps.push({ at: a.toArray(), dir: dir.toArray(), len: 34, r0: 0.9, r1: 5.5, glare: 1.2 }); solids.push({ x: it.o.x, z: it.o.z, r: 1.1, y0: it.o.y - 1, y1: it.o.y + P.max[1] }); }
    // who sits there (which person, size, tint) comes from the kit, so that the painted crowd further away shows the same people
    const person = (x, y, z, face, w = K.seats.at[Math.floor(rnd() * K.seats.at.length)].slice(4)) => { v.set(x, y, z).applyMatrix4(m); return { x: v.x, y: v.y, z: v.z, face, k: w[1], ph: rnd() * TAU, w: 5 + 3 * rnd(), n: 'fan_' + 'abcd'[w[0]], c: TINT[w[2]] }; };
    if (/^(stand|level)_[RL]$/.test(name)) { const sd = name.endsWith('R') ? 1 : -1, fall = name[0] === 's' ? K.fall : 0; it.side = name.slice(-1); it.kind = name.slice(0, 5); it.ph = rnd() * TAU; it.fans = K.seats.at.map(([, x, a, z, ...w]) => person(-sd * x, z - fall * a, a, it.h + sd * Math.PI / 2, w)); }
    if (name === 'finish') for (const x of [-8.8, 8.8]) { v.set(x, 0, 0).applyMatrix4(m); solids.push({ x: v.x, z: v.z, r: 1, y0: v.y - 1, y1: v.y + 12 }); }
    if (!/^pipe|^ring$/.test(name)) { const e = m.elements; foot.push({ x: c.x, z: c.z, ux: e[8], uz: e[10], a: (P.max[2] - P.min[2]) / 2, b: (P.max[0] - P.min[0]) / 2 }); }   // (its rectangle on the ground)
    if (P.people) it.ppl = P.people.map(([x, y, z, w]) => person(x, y, z, it.h + w));
    for (const [n, L] of Object.entries(P.points || {})) { const K2 = PTS[n.split('_')[0]]; if (K2) K2.push({ name: n, at: new THREE.Vector3(...L.at).applyMatrix4(m).toArray(), dir: new THREE.Vector3(...L.up).transformDirection(m).toArray(), scale: L.scale }); }
    items.push(it); }
  let podium = null; if (nodes.podium) { podium = new THREE.Group(); podium.name = 'Podium'; nodes.podium.traverse((x) => { if (x.isMesh) { const w = new THREE.Mesh(metres(x), mat(x.material, x.geometry)); w.userData.noCast = true; podium.add(w); } }); }

  if (NEW) { const FRONT = { 0: 9, 1: 9, 2: 11, 3: 8, 4: 15, 5: 13, 6: 15, 7: 9, 8: 7, 9: 4 };   // (Ultra: the first two rows hold something more often)
    const seats = [], rows = []; for (const [r, x, , z] of K.seats.at) if (!rows[r]) rows[r] = [x, z]; const N = low ? 6 : 8, L = 8;   // (a stand is 8 m long; eight people in a row, on Low six)
    for (const it of items) { if (it.ppl) { for (const p of it.ppl) seats.push({ x: p.x, y: p.y, z: p.z, face: p.face, row: 0, u: (it.s % 60) / 60, it }); continue; } if (!it.fans) continue;
      const sd = it.side === 'R' ? 1 : -1, fall = it.kind === 'stand' ? K.fall : 0; const sit = (r, x, a, z) => { v.set(-sd * x, z - fall * a, a).applyMatrix4(it.m); seats.push({ x: v.x, y: v.y, z: v.z, face: it.h + sd * Math.PI / 2, row: r, u: ((it.s + a) % 60) / 60, it, ...(o.ultra && r < 2 ? { kinds: FRONT } : null) }); }; if (o.ultra && K.seats.ultra) { for (const [r, x, a, z] of K.seats.ultra) sit(r, x, a, z); continue; }
      rows.forEach(([x, z], r) => { for (let i = 0; i < N; i++) { const a = (i + 0.5 + (r % 2 ? 0.22 : -0.22) + (rnd() - 0.5) * 0.3) * L / N - L / 2; sit(r, x + (rnd() - 0.5) * 0.12, a, z); } }); }
    CR = makeCrowd(E, seats, { toyMaterial: o.toyMaterial, season: 'winter', colors: 'halfpipe', low, parent: root, size: 1.16, calm: 0.22, far: 74, tiny: 42, show: (p) => p.it.open, ...(o.crowdOptions || {}) }); await CR.ready; }

  // ---------- every frame
  let t = 0, joy = 0, on = true, him = null; const hop = new THREE.Matrix4(), lift = (m, y) => { hop.copy(m); hop.elements[13] += y; return hop; }, S1 = new THREE.Vector3();
  const free = (x, z, r = 1) => !foot.some((F) => { const dx = x - F.x, dz = z - F.z; return Math.abs(dx * F.ux + dz * F.uz) < F.a + r && Math.abs(dx * F.uz - dz * F.ux) < F.b + r; });
  const A = { root, free, lamps, solids, podium, fires: PTS.Fire, rockets: PTS.Rocket, searches: PTS.Search, signs: PTS.Sign, screens: PTS.Screen, tris: 0, kit: K, find: (n) => root.getObjectByName(n) || null, cheer(k = 1) { joy = Math.max(joy, k); if (CR) CR.cheer(k); }, crowd: CR,
    update(rdt, h = null) { t += rdt; joy = Math.max(0, joy - rdt / 2.6); him = h; if (CR && on) CR.update(rdt, E.camera, h); },
    draw(s, cam = E.camera) { const near = s > K.pieces.pipe_in.place[0].s - FAR; if (!near && !on) return; on = near; for (const n in B) B[n].n = 0; A.tris = 0; if (CR) { CR.root.visible = near; for (const it of items) it.open = false; }
      cam.updateMatrixWorld(); eye.setFromMatrixPosition(cam.matrixWorld); fr.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
      const sees = (it) => near && it.s < s + FAR && fr.intersectsSphere(ball.set(it.c, it.r)), amp = 0.10 + 0.42 * joy;
      // people one by one: they hop, and turn towards him, but never further than 50 degrees (their backs are open)
      const crowd = (L) => { for (const f of L) { let a = 0; if (him) { a = Math.atan2(him.x - f.x, him.z - f.z) - f.face; a = cl(Math.atan2(Math.sin(a), Math.cos(a)), -0.9, 0.9); }
        const e = Math.hypot(eye.x - f.x, eye.y - f.y, eye.z - f.z); M.compose(v.set(f.x, f.y + amp * Math.abs(Math.sin(t * f.w + f.ph)), f.z), q.setFromAxisAngle(UP, f.face + a), S1.setScalar(f.k)); put(e < D.fan ? f.n : f.n + '_LOD1', M, f.c); } };
      for (const it of items) { if (!sees(it)) continue; const d = eye.distanceTo(it.o), n = it.name;
        if (it.fans) { const h = it.h, F = it.kind, C = F === 'stand' ? 'crowd' : 'levelcrowd', back = (eye.x - it.o.x) * Math.sin(h) + (eye.z - it.o.z) * Math.cos(h) > 0, w = it.side, [d1, d2, d3] = D.stand; if (CR && d < d3) { it.open = true; put(fine(n, d), it.m); continue; }   // (back: the lens is further down the hill, so it needs the people who look that way)
          if (d >= d2) { put(back ? `${F}_back_${w}${d > d3 ? '_LOD1' : ''}` : `${F}_${w}_LOD${d > d3 ? 2 : 1}`, it.m); continue; }
          put(n, it.m); if (d >= d1) { const b = back ? 'back_' : ''; put(`${C}_${b}${w}_a`, lift(it.m, amp * Math.abs(Math.sin(t * 5.2 + it.ph)))); put(`${C}_${b}${w}_b`, lift(it.m, amp * Math.abs(Math.cos(t * 4.6 + it.ph)))); continue; }
          crowd(it.fans); continue; }
        if (/^pipe_track/.test(n)) { if (d < D.pipe_track) put(n, it.m); } else if (n === 'mast') put(d < D.mast[0] ? fine(n, d) : d < D.mast[1] ? 'mast_LOD1' : 'mast_LOD2', it.m); else if (CR && it.ppl) { it.open = true; put(fine(n, d), it.m); } else if (D[n]) { const near2 = d < D[n]; put(near2 ? fine(n, d) : n + '_LOD1', it.m); if (near2 && it.ppl) crowd(it.ppl); } else put(fine(n, d), it.m); }
      for (const it of rings) { it.G.visible = near && it.s < s + FAR; if (!it.G.visible) continue; const d = eye.distanceTo(it.o), l = it.lv.length > 2 ? (d < (((D.fine || {}).ring || [40])[0]) ? 0 : d < D.ring ? 1 : 2) : d < D.ring ? 0 : 1; it.lv.forEach((L, i) => { L.visible = i === l; }); if (sees(it)) A.tris += it.lv[l].userData.tri; }
      if (CR && near) A.tris += CR.tris;
      for (const n in B) { const b = B[n]; for (const im of b.parts) { im.visible = b.n > 0; im.count = b.n; if (b.n) { im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; } } A.tris += b.n * b.tri; } } };
  return A;
}
