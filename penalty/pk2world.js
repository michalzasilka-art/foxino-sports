// PENALTY STAR, the new look: the stadium, the pitch, the goal, the crowd and the net that really bulges (22-23 Dec 2026, C2).
// The pieces come from models/pk2/arena.glb and stand where arena.json says (Blender B); the people are the crowd of all games (sports/toy/crowd, Blender H).
import * as THREE from './lib/three.module.min.js';
import { GLTFLoader } from './lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { toyMaterial, applyToy } from '/sports/toy/toykit.js?v=3';
import { makeCrowd } from '/sports/toy/crowd/toycrowd.js?v=1';
import { G } from './pk2cam.js?v=1';

const MODEL_V = 1, V3 = THREE.Vector3;
export async function makeWorld(E, o = {}) {
  const root = new THREE.Group(); root.name = 'pk2world'; E.scene.add(root); const W = { root, hidden: {}, tris: 0 }, low = !!E.low;
  const [info, kit] = await Promise.all([fetch(`/penalty/models/pk2/arena.json?v=${MODEL_V}`).then((r) => r.json()), new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(`/penalty/models/pk2/arena.glb?v=${MODEL_V}`).then((g) => g.scene)]);
  kit.updateMatrixWorld(true); applyToy(kit); const nodes = {}; kit.traverse((n) => { if (n.name && !nodes[n.name]) nodes[n.name] = n; }); W.info = info; W.nodes = nodes;
  // a mesh of the kit in plain metres
  const metres = (m) => { const a = m.geometry, b = new THREE.BufferGeometry(), nm = new THREE.Matrix3().getNormalMatrix(m.matrixWorld), v = new V3(); for (const k in a.attributes) { const q = a.attributes[k]; if (k !== 'position' && k !== 'normal') { b.setAttribute(k, q); continue; } const f = new Float32Array(q.count * 3); for (let i = 0; i < q.count; i++) { v.fromBufferAttribute(q, i); if (k === 'position') v.applyMatrix4(m.matrixWorld); else v.applyMatrix3(nm).normalize(); v.toArray(f, i * 3); } b.setAttribute(k, new THREE.BufferAttribute(f, 3)); } b.setIndex(a.index); return b; };
  const parts = (name) => { const L = [], n = nodes[name]; if (n) n.traverse((m) => { if (m.isMesh) L.push({ g: metres(m), mat: m.material, glow: m.material.userData.toy === 'glow' }); }); return L; };
  // behind the goal = the pieces that step aside when the lens stands there
  const sideOf = (p) => (p.z > -2.2 && p.z < 3 && Math.abs(p.x) < 14.9 || p.x === 0 && p.z === 45 ? '' : p.z < 4 && Math.abs(p.x) < 14.9 ? 'back' : p.z > 45 ? 'far' : p.z > 4 && p.z < 45 && Math.abs(p.x) > 20 ? (p.x < 0 ? 'left' : 'right') : p.z < 4 ? 'backcorner' : 'farcorner');

  // ---------- every piece with its places: one instanced mesh per shape and distance. The lens moves: near ones get the full shape, far ones the small one, those outside the picture none
  const sets = [], M4 = new THREE.Matrix4(), Q4 = new THREE.Quaternion(), UP = new V3(0, 1, 0), ONE = new V3(1, 1, 1), CAST = /^(Goal|BallRack|Bench|Tree|Snowman|CornerPole)/, REC = /^(Pitch)/;
  for (const [name, P] of Object.entries(info.pieces)) { if (!P.places || !P.places.length || !nodes[name]) continue; const mid = new V3((P.min[0] + P.max[0]) / 2, (P.min[1] + P.max[1]) / 2, (P.min[2] + P.max[2]) / 2), r = Math.hypot(P.max[0] - P.min[0], P.max[1] - P.min[1], P.max[2] - P.min[2]) / 2;
    const at = P.places.map((p) => { const m = M4.clone().compose(new V3(p.x, p.y || 0, p.z), Q4.setFromAxisAngle(UP, p.turn || 0), p.s ? new V3(p.s, p.s, p.s) : ONE); return { m, c: mid.clone().applyMatrix4(m), side: sideOf(p), lv: -2 }; });
    const levels = ['', '_LOD1', '_LOD2'].map((s) => parts(name + s)).filter((L) => L.length).map((L) => L.map(({ g, mat, glow }) => { if (/^Pitch/.test(name)) mat = toyMaterial('cloth', { vertexColors: true, ground: 1, rim: 0, cap: 0 }); const im = new THREE.InstancedMesh(g, mat, at.length); im.name = name; im.count = 0; im.frustumCulled = false; im.castShadow = CAST.test(name) && !glow; im.receiveShadow = REC.test(name) || /^Goal/.test(name); if (!im.castShadow) im.userData.noCast = true; im.userData.tri = g.index.count / 3; if (glow) im.userData.glow = true; root.add(im); return im; }));
    sets.push({ name, at, levels, r, big: r > 20 }); }
  W.sets = sets; const fr = new THREE.Frustum(), sp = new THREE.Sphere(), eye = new V3(), D = info.detail || [25, 45], dk = low ? 0.6 : 1;
  W.lod = (cam, all = false) => { cam.updateMatrixWorld(); eye.setFromMatrixPosition(cam.matrixWorld); fr.setFromProjectionMatrix(M4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); W.tris = 0;
    for (const s of sets) { let ch = false; for (const p of s.at) { const d = Math.max(0, eye.distanceTo(p.c) - (s.big ? 1e3 : s.r * 0.5)), k = p.lv === -2 ? 1 : 1.05; let lv = all ? 0 : W.hidden[p.side] || !fr.intersectsSphere(sp.set(p.c, s.r + 0.3)) ? -1 : d < D[0] * dk * (p.lv === 0 ? k : 1) ? 0 : d < D[1] * dk * (p.lv === 1 ? k : 1) ? 1 : 2; if (lv >= s.levels.length) lv = s.levels.length - 1; if (lv !== p.lv) { p.lv = lv; ch = true; } }
      if (ch) s.levels.forEach((L, i) => { let n = 0; for (const p of s.at) if (p.lv === i) { for (const im of L) im.setMatrixAt(n, p.m); n++; } for (const im of L) { im.count = n; im.visible = n > 0; im.instanceMatrix.needsUpdate = true; } });
      s.levels.forEach((L) => { for (const im of L) W.tris += im.count * im.userData.tri; }); } };

  // ---------- tufts of grass where the lens lies on the ground: round the ball, along the line, at the posts
  { const rnd = ((a) => () => { a = (a * 16807) % 2147483647; return a / 2147483647; })(77), n = low ? 70 : 150, L = [...parts('Tuft_A'), ...parts('Tuft_B')], half = L.map((p) => { const im = new THREE.InstancedMesh(p.g, p.mat, n); im.count = 0; im.name = 'Tufts'; im.userData.noCast = true; im.receiveShadow = false; im.frustumCulled = false; root.add(im); return im; });
    if (half.length) for (let i = 0; i < n * 1.6; i++) { const im = half[i % half.length], near = rnd() < 0.7, x = near ? (rnd() - 0.5) * 7 : (rnd() < 0.5 ? -1 : 1) * (3.1 + rnd() * 0.6), z = near ? 3.5 + rnd() * 9 : -0.1 + rnd() * 0.7; if (im.count >= n || Math.hypot(x, z - G.spot) < 0.42) continue; const s = 0.62 + 0.55 * rnd(); im.setMatrixAt(im.count++, M4.compose(new V3(x, 0, z), Q4.setFromAxisAngle(UP, rnd() * 6.28), new V3(s, s, s))); } }

  // ---------- the people: Foxino's side of the ground in orange and purple, Rob's in turquoise
  const seatsOf = (test) => { const rnd = ((a) => () => { a = (a * 16807) % 2147483647; return a / 2147483647; })(7), S = []; for (const R of info.rows) for (const at of (info.pieces[R.piece] || { places: [] }).places) { const side = sideOf(at), w = R.r ? R.r * (R.a1 - R.a0) : R.x1 - R.x0, gap = (R.step || 0.62) * (R.piece[0] === 'U' ? 1.42 : 1.3), n = Math.floor(w / gap), c = Math.cos(at.turn), s = Math.sin(at.turn); for (let i = 0; i < n; i++) { const t = (i + 0.5 + (rnd() - 0.5) * 0.3) / n, skip = rnd() < 0.05; let x, z, f = at.turn; if (R.r) { const b = R.a0 + (R.a1 - R.a0) * t; x = R.r * Math.sin(b); z = -R.r * Math.cos(b); f -= b; } else { x = R.x0 + (R.x1 - R.x0) * t; z = R.z; } if (skip || !test(side)) continue; const X = at.x + x * c + z * s, Z = at.z - x * s + z * c;
        S.push({ x: X, y: R.y, z: Z, face: f, u: (Math.atan2(X, Z - 24.5) / (Math.PI * 2) + 1) % 1, team: rnd() < 0.86 ? (X < 0 ? 0 : 1) : X < 0 ? 1 : 0 }); } } return S; };
  const crowd = (test, seed) => makeCrowd(E, seatsOf(test), { toyMaterial, season: 'summer', colors: 'penalties', low, seed, block: 14 }), CR = [crowd((s) => s === 'back', 1), crowd((s) => s !== 'back', 2)]; W.crowds = CR; W.seats = CR[0].seats.length + CR[1].seats.length;
  for (const k of ['cheer', 'mood', 'wave', 'sing', 'hush']) W[k] = (...a) => { for (const c of CR) c[k](...a); };

  W.net = makeNet(E, root);
  W.show = (side, on) => { W.hidden[side] = !on; if (side === 'back') CR[0].root.visible = !!on; };
  W.update = (dt, cam, him = null) => { W.net.update(dt); W.lod(cam); CR[1].update(dt, cam, him); if (CR[0].root.visible) CR[0].update(dt, cam, him); };
  return W;
}

// ---------- the net: one thick white mesh over top, back and sides. hit(x, y, k) = the ball flies in at (x, y) with force k: the net goes out like a cone round the ball, comes back and shivers.
// at(x, y) = how deep the net is there right now (z), so the ball can stay in it.
export function makeNet(E, parent) {
  const w = G.hw + G.post, H = G.h, CELL = 0.2, S = 64, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); g.clearRect(0, 0, S, S); g.strokeStyle = '#fff'; g.lineWidth = 9; g.strokeRect(0, 0, S, S); g.fillStyle = '#fff'; for (const [x, y] of [[0, 0], [S, 0], [0, S], [S, S]]) { g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); }
  const tex = new THREE.CanvasTexture(c); tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.anisotropy = 8; tex.colorSpace = THREE.SRGBColorSpace; const mat = toyMaterial('glow', { map: tex, transparent: true, opacity: 0.92, side: THREE.DoubleSide, depthWrite: false, own: true });
  const NX = 32, prof = [[H + 0.02, 0], [H - 0.12, G.topZ]], tl = Math.hypot(0.14, G.topZ), bl = Math.hypot(H - 0.12, G.botZ - G.topZ), nt = 5, nb = 14, pos = [], uv = [], idx = [], rows = [];
  for (let j = 0; j <= nt; j++) { const t = j / nt; rows.push([prof[0][0] + (prof[1][0] - prof[0][0]) * t - 0.10 * Math.sin(Math.PI * t), G.topZ * t, tl * t]); }
  for (let j = 1; j <= nb; j++) { const t = j / nb; rows.push([(H - 0.12) * (1 - t), G.topZ + (G.botZ - G.topZ) * t + 0.12 * Math.sin(Math.PI * t), tl + bl * t]); }
  rows.forEach(([y, z, l]) => { for (let i = 0; i <= NX; i++) { const x = -w + 2 * w * i / NX; pos.push(x, y, z); uv.push(x / CELL, l / CELL); } });
  for (let j = 0; j < rows.length - 1; j++) for (let i = 0; i < NX; i++) { const a = j * (NX + 1) + i, b = a + 1, d = a + NX + 1, e = d + 1; idx.push(a, d, b, b, d, e); }
  const nMain = pos.length / 3; for (const s of [-1, 1]) { const b = pos.length / 3, NZ = 6, NY = 12; for (let j = 0; j <= NY; j++) for (let i = 0; i <= NZ; i++) { const y = (H - 0.02) * (1 - j / NY), zb = G.botZ + (G.topZ - G.botZ) * Math.min(1, y / (H - 0.12)), z = zb * i / NZ; pos.push(s * (w + 0.05 * Math.sin(Math.PI * i / NZ) * Math.sin(Math.PI * j / NY)), y, z); uv.push(z / CELL, y / CELL); } for (let j = 0; j < NY; j++) for (let i = 0; i < NZ; i++) { const a = b + j * (NZ + 1) + i, q = a + 1, d = a + NZ + 1, e = d + 1; idx.push(a, d, q, q, d, e); } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(pos.length).map((v, i) => (i % 3 === 2 ? 1 : 0)), 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
  const mesh = new THREE.Mesh(geo, mat); mesh.name = 'Net'; mesh.frustumCulled = false; mesh.renderOrder = 3; mesh.castShadow = false; mesh.userData.noCast = true; parent.add(mesh); const rest = Float32Array.from(pos), P = geo.attributes.position; let h = null, t = 9, idle = 0;
  const amp = (s) => { if (s < 0) return 0; const out = Math.min(1, s / 0.11), o = 1 - (1 - out) * (1 - out); return s < 0.34 ? o : Math.exp(-(s - 0.34) * 2.6) * (0.55 + 0.45 * Math.cos((s - 0.34) * 9)); };
  const base = (y) => G.botZ + (G.topZ - G.botZ) * Math.min(1, Math.max(0, y / (H - 0.12)));
  const push = (x, y, s) => { if (!h) return 0; const dx = x - h.x, dy = y - h.y, r2 = dx * dx + dy * dy, d = Math.sqrt(r2); return h.k * (amp(s - d * 0.028) * 0.95 / (1 + r2 * 2.1) + 0.05 * Math.sin(d * 5.5 - s * 24) * Math.exp(-s * 2.4) * Math.min(1, s * 6)); };
  const N = { mesh, hit(x, y, k = 1) { h = { x, y: Math.max(0.15, y), k }; t = 0; }, at: (x, y) => base(y) - push(x, y, t), reset() { h = null; t = 9; },
    update(dt) { t += dt; idle += dt; if (t > 4 && !N.dirty) return; N.dirty = t <= 4; for (let i = 0; i < nMain; i++) { const x = rest[i * 3], y = rest[i * 3 + 1], z = rest[i * 3 + 2]; if (t > 4) { P.array[i * 3 + 1] = y; P.array[i * 3 + 2] = z; continue; }
        const ex = Math.min(1, (w - Math.abs(x)) * 1.6), ey = Math.min(1, y * 2.2 + 0.12), top = y > H - 0.3 ? Math.min(1, Math.max(0, z / G.topZ)) : 1, d = push(x, y, t) * ex * ey * top; P.array[i * 3 + 2] = z - d; P.array[i * 3 + 1] = y + (y > H - 0.3 ? -d * 0.12 : d * 0.05); } P.needsUpdate = true; } };
  return N;
}
