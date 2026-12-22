// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): the fjord round the water: banks, forest, waterfalls, glacier, gates, ropes with floats, and the people on the banks.
//   const LAND = await makeWorld(E, { C, GL, low });   LAND.find(name) = one of Blender D's pieces;   LAND.update(dt, him, S);   LAND.crowd = Blender H's people
import { toyMaterial, roundBox, paint } from '../toy/toykit.js?v=3';
import { makeCrowd, rows, bank, steps } from '../toy/crowd/toycrowd.js?v=1';

const cl = (v, a, b) => Math.max(a, Math.min(b, v));

export async function makeWorld(E, { C, GL, low = false, winter = false }) {
  const { THREE } = E, P = {}, LAND = { P, find: (n) => P[n] || null, grey: null, crowd: null }; void GL;
  LAND.grey = grey(E, C);
  // ---- the people: two stands at the start, two at the finish, and all along the last fifty metres. They look at the water
  const edge = (s0, s1, sd, off, y, n = 5) => Array.from({ length: n }, (_, i) => { const s = s0 + (s1 - s0) * i / (n - 1), q = C.at(s, sd * ((sd > 0 ? C.shoreL(s) : C.shoreR(s)) + off), {}); return [q.x, y, q.z]; }), seats = [], how = (sd, o) => ({ side: sd > 0 ? -1 : 1, rise: 0.55, depth: 0.9, ...o }), wood = toyMaterial('plastic', { vertexColors: true });
  for (const [s0, s1, r] of [[-4, 44, 5], [404, 456, 5]]) for (const sd of [1, -1]) { const p = edge(s0, s1, sd, 1.6, 0.9), h = how(sd, { rows: low ? r - 1 : r, team: (u) => Math.floor(u * 8 + (sd > 0 ? 0 : 2)) % 4, seed: sd + 3 + s0, aisle: [12, 1.2] }); seats.push(...rows(p, h)); const m = new THREE.Mesh(steps(p, h), wood); m.userData.noCast = true; m.frustumCulled = false; E.scene.add(m); LAND.grey.add(m); }
  const CR = LAND.crowd = makeCrowd(E, seats, { toyMaterial, season: winter ? 'winter' : 'summer', colors: 'paddling', low, dist: { near: 8 } }); LAND.seats = seats;
  let lastC = 0; LAND.update = (dt, camera, S) => { CR.update(dt, camera, S.me); const near = Math.max(cl(1 - Math.abs(S.me.s - 20) / 60, 0, 1) * 0.35, cl((S.me.s - 385) / 60, 0, 1)); if (Math.abs(near - lastC) > 0.02) { lastC = near; CR.mood(0.14 + 0.8 * near); } LAND.loud = S.phase === 'menu' ? 0.12 : 0.1 + 0.85 * near; };
  // how high the ground is at a place (the grey slope's own profile; Blender D's banks: a look from above)
  const PROF = [[-3, -1.4], [0, 0], [1.2, 0.5], [5, 1.3], [13, 5], [26, 16], [44, 34], [70, 52]]; LAND.heightAt = (x, z) => { const q = C.find(x, z), a = q.d > 0 ? q.d - C.shoreL(q.s) : -q.d - C.shoreR(q.s); for (let i = 1; i < PROF.length; i++) if (a < PROF[i][0]) { const [a0, y0] = PROF[i - 1], [a1, y1] = PROF[i]; return y0 + (y1 - y0) * cl((a - a0) / (a1 - a0), 0, 1); } return 52; };
  void bank; return LAND;
}

// ---- the fjord in grey boxes: banks, slopes, pines, the glacier, waterfalls, ropes with floats, the gates. Blender D's models take its place one by one
function grey(E, C) {
  const { THREE } = E, { L } = C;
  const G = new THREE.Group(), O = {}, mat = (k, o) => toyMaterial(k, o), V = []; G.name = 'grey'; const hsh = (a, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
  const slope = (sd) => { const P = [], K = [], I = [], c = new THREE.Color(), prof = [[-3, -1.4], [0, 0], [1.2, 0.5], [5, 1.3], [13, 5], [26, 16], [44, 34], [70, 52]], n = prof.length; let r = 0; for (let s = -80; s <= 640; s += 8, r++) { const w = sd > 0 ? C.shoreL(s) : C.shoreR(s); prof.forEach(([a, y], i) => { const j = i > 2 ? (hsh(s, i * sd) - 0.5) : 0, q = C.at(s, sd * (w + a + j * a * 0.3), O); P.push(q.x, y * (1 + j * 0.5), q.z); c.set(i < 2 ? 0x8d8a92 : i < 4 ? 0x8fbf62 : i < 6 ? 0x5f9e5e : 0x7f86a8); K.push(c.r, c.g, c.b); }); if (r) for (let i = 0; i < n - 1; i++) { const a = (r - 1) * n + i, b = a + n; if (sd > 0) I.push(a, b, a + 1, a + 1, b, b + 1); else I.push(a, a + 1, b, a + 1, b + 1, b); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat('plastic', { vertexColors: true, side: THREE.DoubleSide, cap: 0.03 })); G.add(m); };
  slope(1); slope(-1);
  const cone = paint(new THREE.ConeGeometry(1.5, 5.4, 7).translate(0, 3.2, 0), 0x2f8f50), L2 = []; for (let i = 0; i < 520; i++) { const s = -60 + 640 * hsh(i, 1), sd = hsh(i, 2) > 0.5 ? 1 : -1, a = 4 + 32 * hsh(i, 3) ** 1.5; if (sd < 0 && s > 250 && s < 322) continue; const w = sd > 0 ? C.shoreL(s) : C.shoreR(s), q = C.at(s, sd * (w + a), {}), y = a < 5 ? 1.2 : a < 13 ? 1.3 + (a - 5) * 0.46 : a < 26 ? 5 + (a - 13) * 0.85 : 16 + (a - 26); L2.push([q.x, y - 0.4, q.z, 0.8 + 0.7 * hsh(i, 4)]); }
  const im = new THREE.InstancedMesh(cone, mat('plastic', { vertexColors: true, cap: 0.05 }), L2.length), m = new THREE.Matrix4(); L2.forEach(([x, y, z, k], i) => im.setMatrixAt(i, m.makeScale(k, k, k).setPosition(x, y, z))); im.frustumCulled = false; G.add(im);
  const box = (w, h, d, c, s, dd, y, ry = 0, k = 'plastic') => { const q = C.at(s, dd, {}), o = new THREE.Mesh(paint(roundBox(w, h, d, Math.min(w, h, d) * 0.12), c), mat(k, { vertexColors: true })); o.position.set(q.x, y, q.z); o.rotation.y = q.a + ry; G.add(o); return o; };
  for (let i = 0; i < 9; i++) box(8, 13 + 6 * hsh(i, 7), 8, i % 2 ? 0xbfe9ff : 0xd9f4ff, 258 + i * 7, -(C.shoreR(258 + i * 7) + 1 + 2 * hsh(i, 8)), -1, 0.2 * i);   // (the glacier's front)
  for (const [s, sd] of [[96, 1], [132, -1], [236, 1], [372, 1]]) box(4, 26, 1.2, 0xeafcff, s, sd * ((sd > 0 ? C.shoreL(s) : C.shoreR(s)) + 9), -1);
  for (const s of [0, L]) { for (const x of [-13, 13]) box(1.3, 9, 1.3, 0x7a3fe0, s, x, -1); box(27.4, 1.6, 0.8, s ? 0xffc22e : 0xff6b5e, s, 0, 7.4); }
  const rope = [[-14, 134], [402, L]], fl = []; for (const [a, z] of rope) for (const x of [-8.4, -4.2, 0, 4.2, 8.4]) for (let s = a; s <= z; s += 2.2) { const q = C.at(s, x, {}); fl.push([q.x, q.z, Math.round(s / 2.2) % 5 === 0 ? 1 : 0, s]); }
  const fg = new THREE.SphereGeometry(0.15, 8, 6), fm = new THREE.InstancedMesh(fg, mat('shiny', {}), fl.length), cc = new THREE.Color(); fl.forEach(([x, z, k], i) => { const r = k ? 1.5 : 1; fm.setMatrixAt(i, m.makeScale(r, r, r).setPosition(x, 0.04, z)); fm.setColorAt(i, cc.set(k ? 0xffc22e : i % 2 ? 0xff5f57 : 0xffffff)); }); fm.frustumCulled = false; G.add(fm);
  for (let i = 0; i < 16; i++) { const a = -0.9 + 1.8 * i / 15, r = 520; const o = new THREE.Mesh(paint(new THREE.ConeGeometry(90 + 40 * hsh(i, 1), 150 + 90 * hsh(i, 2), 7), 0x9fb6e0), mat('plastic', { vertexColors: true, cap: 0.02 })); o.position.set(Math.sin(a) * r, 20, 240 + Math.cos(a) * r * 0.9); G.add(o); }
  E.scene.add(G); void V; return G;
}

