// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): the fjord round the water: banks, forest, waterfalls, glacier, gates, ropes with floats, and the people on the banks.
//   const LAND = await makeWorld(E, { C, GL, low });   LAND.find(name) = one of Blender D's pieces;   LAND.update(dt, him, S);   LAND.crowd = Blender H's people
import { toyMaterial, applyToy, roundBox, paint } from '../toy/toykit.js?v=4';
import { makeFjord } from './pd2fjord.js?v=1';
import { makeRopes, makeFalls } from './pd2shore.js?v=1';
import { makeCrowd, rows, bank, steps } from '../toy/crowd/toycrowd.js?v=1';

const cl = (v, a, b) => Math.max(a, Math.min(b, v));

export async function makeWorld(E, { C, GL, low = false, winter = false, W = null }) {
  const { THREE } = E, P = {}, LAND = { P, find: (n) => P[n] || null, grey: null, crowd: null };
  const FJ = LAND.fjord = await makeFjord(E, { C, GL, low, det: W.U.tDet.value }); LAND.heightAt = FJ.heightAt;
  const RP = makeRopes(E, { C, W, low }), WF = makeFalls(E, { C, W, FJ, low, falls: C.FALLS }); LAND.ropes = RP; LAND.falls = WF;
  // the glacier (Blender C): its front in three stretches, the tower that breaks off in three pieces, and the scar it leaves
  const ice = await GL.loadAsync('models/paddling2/ice.glb?v=1').then((g) => g.scene).catch((e) => { console.warn('ice', e); return null; }); if (ice) { applyToy(ice, {}); const no = []; ice.traverse((o) => { const l = /^(Ice_\d|Scar|Calf_\d)(_LOD1)?$/.exec(o.name); if (!l) return; if (!!l[2] === !!low) P[l[1]] = o; else if (!low && /Ice/.test(l[1])) P[l[1] + '_far'] = o; else no.push(o); }); no.forEach((o) => o.removeFromParent()); ice.name = 'pdIce'; ice.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.receiveShadow = true; m.userData.noCast = true; } }); E.scene.add(ice); ice.updateMatrixWorld(true); }
  // the two gates (Blender C): dragons round a lantern at the start, golden ones round a star at the finish
  const gates = await GL.loadAsync('models/paddling2/gates.glb?v=1').then((g) => g.scene).catch((e) => { console.warn('gates', e); return null; }); if (gates) { applyToy(gates, {}); const no = []; gates.traverse((o) => { const l = /^(Gate_start|Gate_finish|Pontoon_start)(_LOD1)?$/.exec(o.name); if (!l) return; if (!!l[2] === !!low) P[l[1]] = o; else no.push(o); }); no.forEach((o) => o.removeFromParent()); gates.name = 'pdGates'; gates.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.receiveShadow = true; m.userData.noCast = true; } }); E.scene.add(gates); LAND.gates = true; }
  LAND.grey = grey(E, C, !!ice, !!gates); (LAND.grey.userData.calf || []).forEach((o) => { P[o.name] = o; });
  // ---- the people: two stands at the start, two at the finish, and all along the last fifty metres. They look at the water
  const edge = (s0, s1, sd, off, y, n = 5) => Array.from({ length: n }, (_, i) => { const s = s0 + (s1 - s0) * i / (n - 1), q = C.at(s, sd * ((sd > 0 ? C.shoreL(s) : C.shoreR(s)) + off), {}); return [q.x, y, q.z]; }), seats = [], how = (sd, o) => ({ side: sd > 0 ? -1 : 1, rise: 0.55, depth: 0.9, ...o }), wood = toyMaterial('plastic', { vertexColors: true });
  for (const [s0, s1, r] of [[-4, 44, 5], [404, 456, 5]]) for (const sd of [1, -1]) { const p = edge(s0, s1, sd, 1.6, 0.9), h = how(sd, { rows: low ? r - 2 : r, team: (u) => Math.floor(u * 8 + (sd > 0 ? 0 : 2)) % 4, seed: sd + 3 + s0, aisle: [12, 1.2] }); seats.push(...rows(p, h)); const m = new THREE.Mesh(steps(p, h), wood); m.userData.noCast = true; m.frustumCulled = false; E.scene.add(m); LAND.grey.add(m); }
  const CR = LAND.crowd = makeCrowd(E, seats, { toyMaterial, season: winter ? 'winter' : 'summer', colors: 'paddling', low, dist: { near: 8 } }); LAND.seats = seats;
  const Y0 = P.Pontoon_start ? P.Pontoon_start.position.y : 0; let lastC = 0; const iceS = C.at(284, 0, {}); LAND.update = (dt, camera, S) => { if (P.Ice_1_far) { const cd = Math.hypot(camera.position.x - iceS.x, camera.position.z - iceS.z), nr = cd < 95; for (const k of ['Ice_1', 'Ice_2', 'Ice_3']) { P[k].visible = nr; P[k + '_far'].visible = !nr && cd < 185; } } else if (P.Ice_1) { const v = Math.hypot(camera.position.x - iceS.x, camera.position.z - iceS.z) < 175; for (const k of ['Ice_1', 'Ice_2', 'Ice_3']) P[k].visible = v; } for (const o of LAND.xmas || []) o.visible = Math.hypot(camera.position.x - o.position.x, camera.position.z - o.position.z) < 130; if (P.Gate_start) { const s = S.me.s, end = S.phase === 'done'; P.Gate_start.visible = s < 24; P.Gate_finish.visible = s > 160 || end; }   /* (the finish shows as soon as the bend opens the view to it) */ if (P.Pontoon_start) { const o = P.Pontoon_start; o.visible = S.me.s < 20; if (o.visible) { o.position.y = Y0 + 0.05 * Math.sin(E.T * 1.3) + 0.02 * Math.sin(E.T * 2.9); o.rotation.x = 0.014 * Math.sin(E.T * 1.1 + 1); } } CR.update(dt, camera, S.me); FJ.update(camera, LAND.wave); RP.update(camera); WF.update(dt, camera, LAND.SP); const near = Math.max(cl(1 - Math.abs(S.me.s - 20) / 60, 0, 1) * 0.35, cl((S.me.s - 385) / 60, 0, 1)); if (Math.abs(near - lastC) > 0.02) { lastC = near; CR.mood(0.14 + 0.8 * near); } LAND.loud = S.phase === 'menu' ? 0.12 : 0.1 + 0.85 * near; };
  void bank; return LAND;
}

// ---- the fjord in grey boxes: banks, slopes, pines, the glacier, waterfalls, ropes with floats, the gates. Blender D's models take its place one by one
function grey(E, C, ice, gates) {
  const { THREE } = E, { L } = C;
  const G = new THREE.Group(), m = new THREE.Matrix4(), mat = (k, o) => toyMaterial(k, o), V = []; G.name = 'grey'; const hsh = (a, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
  const box = (w, h, d, c, s, dd, y, ry = 0, k = 'plastic') => { const q = C.at(s, dd, {}), o = new THREE.Mesh(paint(roundBox(w, h, d, Math.min(w, h, d) * 0.12), c), mat(k, { vertexColors: true })); o.position.set(q.x, y, q.z); o.rotation.y = q.a + ry; G.add(o); return o; };
  if (!ice) for (let i = 0; i < 11; i++) { const s = 246 + i * 7; if (Math.abs(s - C.CALVE.s) > 4) box(8.4, 21 + 6 * hsh(i, 7), 9, i % 2 ? 0xa9e0ff : 0xcfefff, s, -(C.shoreR(s) + 2.6 + 1.6 * hsh(i, 8)), -1, 0.12 * (hsh(i, 3) - 0.5)); }   // (the glacier's front)
  if (!ice) box(8.4, 22, 5, 0x7cc4f2, C.CALVE.s, C.CALVE.d - 7, -1); if (!ice) G.userData.calf = [[8, 9, 6.4, 0, 0xbfeaff], [7, 9, 5.8, 8.4, 0xd6f3ff], [6, 8, 5, 16.8, 0xeefaff]].map(([w, h, d, y, c], i) => { const o = box(d, h, w, c, C.CALVE.s, C.CALVE.d, y); o.name = 'Calf_' + (i + 1); return o; });
  if (!gates) for (const s of [0, L]) { for (const x of [-13, 13]) box(1.3, 9, 1.3, 0x7a3fe0, s, x, -1); box(27.4, 1.6, 0.8, s ? 0xffc22e : 0xff6b5e, s, 0, 7.4); }
  E.scene.add(G); void V; return G;
}

