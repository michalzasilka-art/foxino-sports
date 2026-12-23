// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): the fjord round the water: banks, forest, waterfalls, glacier, gates, ropes with floats, and the people on the banks.
//   const LAND = await makeWorld(E, { C, GL, low });   LAND.find(name) = one of Blender D's pieces;   LAND.update(dt, him, S);   LAND.crowd = Blender H's people
import { toyMaterial, roundBox, paint } from '../toy/toykit.js?v=3';
import { makeFjord } from './pd2fjord.js?v=1';
import { makeCrowd, rows, bank, steps } from '../toy/crowd/toycrowd.js?v=1';

const cl = (v, a, b) => Math.max(a, Math.min(b, v));

export async function makeWorld(E, { C, GL, low = false, winter = false, det = null }) {
  const { THREE } = E, P = {}, LAND = { P, find: (n) => P[n] || null, grey: null, crowd: null };
  const FJ = LAND.fjord = await makeFjord(E, { C, GL, low, det }); LAND.heightAt = FJ.heightAt;
  LAND.grey = grey(E, C); (LAND.grey.userData.calf || []).forEach((o) => { P[o.name] = o; });
  // ---- the people: two stands at the start, two at the finish, and all along the last fifty metres. They look at the water
  const edge = (s0, s1, sd, off, y, n = 5) => Array.from({ length: n }, (_, i) => { const s = s0 + (s1 - s0) * i / (n - 1), q = C.at(s, sd * ((sd > 0 ? C.shoreL(s) : C.shoreR(s)) + off), {}); return [q.x, y, q.z]; }), seats = [], how = (sd, o) => ({ side: sd > 0 ? -1 : 1, rise: 0.55, depth: 0.9, ...o }), wood = toyMaterial('plastic', { vertexColors: true });
  for (const [s0, s1, r] of [[-4, 44, 5], [404, 456, 5]]) for (const sd of [1, -1]) { const p = edge(s0, s1, sd, 1.6, 0.9), h = how(sd, { rows: low ? r - 1 : r, team: (u) => Math.floor(u * 8 + (sd > 0 ? 0 : 2)) % 4, seed: sd + 3 + s0, aisle: [12, 1.2] }); seats.push(...rows(p, h)); const m = new THREE.Mesh(steps(p, h), wood); m.userData.noCast = true; m.frustumCulled = false; E.scene.add(m); LAND.grey.add(m); }
  const CR = LAND.crowd = makeCrowd(E, seats, { toyMaterial, season: winter ? 'winter' : 'summer', colors: 'paddling', low, dist: { near: 8 } }); LAND.seats = seats;
  let lastC = 0; LAND.update = (dt, camera, S) => { CR.update(dt, camera, S.me); FJ.update(camera, LAND.wave); const near = Math.max(cl(1 - Math.abs(S.me.s - 20) / 60, 0, 1) * 0.35, cl((S.me.s - 385) / 60, 0, 1)); if (Math.abs(near - lastC) > 0.02) { lastC = near; CR.mood(0.14 + 0.8 * near); } LAND.loud = S.phase === 'menu' ? 0.12 : 0.1 + 0.85 * near; };
  void bank; return LAND;
}

// ---- the fjord in grey boxes: banks, slopes, pines, the glacier, waterfalls, ropes with floats, the gates. Blender D's models take its place one by one
function grey(E, C) {
  const { THREE } = E, { L } = C;
  const G = new THREE.Group(), m = new THREE.Matrix4(), mat = (k, o) => toyMaterial(k, o), V = []; G.name = 'grey'; const hsh = (a, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
  const box = (w, h, d, c, s, dd, y, ry = 0, k = 'plastic') => { const q = C.at(s, dd, {}), o = new THREE.Mesh(paint(roundBox(w, h, d, Math.min(w, h, d) * 0.12), c), mat(k, { vertexColors: true })); o.position.set(q.x, y, q.z); o.rotation.y = q.a + ry; G.add(o); return o; };
  for (let i = 0; i < 11; i++) { const s = 246 + i * 7; if (Math.abs(s - C.CALVE.s) > 4) box(8.4, 21 + 6 * hsh(i, 7), 9, i % 2 ? 0xa9e0ff : 0xcfefff, s, -(C.shoreR(s) + 2.6 + 1.6 * hsh(i, 8)), -1, 0.12 * (hsh(i, 3) - 0.5)); }   // (the glacier's front)
  box(8.4, 22, 5, 0x7cc4f2, C.CALVE.s, C.CALVE.d - 7, -1); G.userData.calf = [[8, 9, 6.4, 0, 0xbfeaff], [7, 9, 5.8, 8.4, 0xd6f3ff], [6, 8, 5, 16.8, 0xeefaff]].map(([w, h, d, y, c], i) => { const o = box(d, h, w, c, C.CALVE.s, C.CALVE.d, y); o.name = 'Calf_' + (i + 1); return o; });
  for (const [s, sd] of [[96, 1], [132, -1], [236, 1], [372, 1]]) box(4, 26, 1.2, 0xeafcff, s, sd * ((sd > 0 ? C.shoreL(s) : C.shoreR(s)) + 9), -1);
  for (const s of [0, L]) { for (const x of [-13, 13]) box(1.3, 9, 1.3, 0x7a3fe0, s, x, -1); box(27.4, 1.6, 0.8, s ? 0xffc22e : 0xff6b5e, s, 0, 7.4); }
  const rope = [[-14, 134], [402, L]], fl = []; for (const [a, z] of rope) for (const x of [-10.5, -6.3, -2.1, 2.1, 6.3, 10.5]) for (let s = a; s <= z; s += 2.2) { const q = C.at(s, x, {}); fl.push([q.x, q.z, Math.round(s / 2.2) % 5 === 0 ? 1 : 0, s]); }
  const fg = new THREE.SphereGeometry(0.15, 8, 6), fm = new THREE.InstancedMesh(fg, mat('shiny', {}), fl.length), cc = new THREE.Color(); fl.forEach(([x, z, k], i) => { const r = k ? 1.5 : 1; fm.setMatrixAt(i, m.makeScale(r, r, r).setPosition(x, 0.04, z)); fm.setColorAt(i, cc.set(k ? 0xffc22e : i % 2 ? 0xff5f57 : 0xffffff)); }); fm.frustumCulled = false; fm.name = 'pdRopes'; G.add(fm);
  E.scene.add(G); void V; return G;
}

