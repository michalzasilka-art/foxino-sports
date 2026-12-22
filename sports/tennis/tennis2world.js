// TENNIS 2 · the centre court (Coder 3, 23 Dec 2026). Blender G's arena.glb when it is there, else a stand-in from code with the same names and measures (allgames/tennis/SIZES.md).
//   const W = await makeCourt(E, { low, gltf });     // gltf = a GLTFLoader with meshopt
//   W.update(dt, camera, ball)   W.cheer(k, side) W.mood(k) W.hush(on) W.wave()   W.near(on) = the stand behind Foxino: only for lenses that look back
//   W.gates.show(k3) .hit(k) .right(k) .hide()   W.mark(x, z)   W.trail(p, on)   W.tape(x, k) the net shakes
import * as THREE from '/penalty/lib/three.module.min.js';
import { mergeGeometries } from '/penalty/lib/BufferGeometryUtils.js';
import { toyMaterial, applyToy, paint, makeBlobs } from '../toy/toykit.js?v=3';
import { laneShape, COLORS } from '../toy/toyask.js?v=3';
import { makeCrowd, rows, steps } from '../toy/crowd/toycrowd.js?v=1';

export const C = { L: 8.6, W: 4.0, SW: 3.0, SV: 4.6, NET: 0.7, BASE: 9, BALL: 0.11, GX: [-1.75, 0, 1.75], GY: 1.72 };   // the court: half length, half width, singles line, service line, height of the net, where they stand, the gates
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, PI = Math.PI;
const back = (t) => { t = cl(t, 0, 1) - 1; return t * t * (2.7 * t + 1.7) + 1; };   // (out of nothing, a little too far, back)

export async function makeCourt(E, { low = false, gltf = null } = {}) {
  const S = E.scene, G = new THREE.Group(); G.name = 'court'; S.add(G); let arena = null, info = null;
  if (gltf) try { [arena, info] = await Promise.all([gltf.loadAsync(new URL('./models2/arena.glb?v=1', import.meta.url).href).then((g) => g.scene), fetch(new URL('./models2/arena.json?v=1', import.meta.url).href).then((r) => (r.ok ? r.json() : null))]); } catch (e) { arena = null; }
  const box = (w, h, d, c, x, y, z, ry = 0) => { const g = new THREE.BoxGeometry(w, h, d); if (ry) g.rotateY(ry); g.translate(x, y, z); return paint(g, c); }, mesh = (list, o = {}, kind = 'plastic') => { const m = new THREE.Mesh(mergeGeometries(list), toyMaterial(kind, { vertexColors: true, ...o })); m.receiveShadow = true; m.userData.noCast = true; return m; };
  let nearG = new THREE.Group(), tape = null, net = null; G.add(nearG);
  // the front edges of the stands: the two sides, the bend behind Rob, the bend behind Foxino. [x, y, z] of the first row's feet
  const R0 = 6.75, bend = (s, n = 15) => Array.from({ length: n }, (_, i) => { const a = -PI / 2 + PI * i / (n - 1); return [Math.sin(a) * R0 * s, 0.95, s * (-5.8 - Math.cos(a) * R0)]; }), how = { rows: low ? 7 : 9, side: -1, rise: 0.48, depth: 0.82, gap: 0.92, full: 0.96 };
  const SIDES = [[[-R0, 0.95, 5.8], [-R0, 0.95, -5.8]], [[R0, 0.95, -5.8], [R0, 0.95, 5.8]]], FAR = bend(1), NEAR = bend(-1);
  if (arena) {   // (High: the full pieces; Low: their light twins)
    applyToy(arena, { cast: false }); const pick = (n) => { const a = arena.getObjectByName(n), b = arena.getObjectByName(n + '_LOD1'), use = low && b ? b : a, no = use === a ? b : a; if (no) no.removeFromParent(); return use; }; for (const n of [...new Set(arena.children.map((c) => c.name.replace(/_LOD1$/, '')))]) pick(n);
    G.add(arena); for (const n of ['Stand_Near', 'Wall_Near', 'Stand_Near_LOD1', 'Wall_Near_LOD1']) { const o = arena.getObjectByName(n); if (o) nearG.add(o); } arena.traverse((o) => { if (o.isMesh) { o.receiveShadow = true; o.castShadow = false; o.userData.noCast = true; } }); const any = (n) => arena.getObjectByName(n) || arena.getObjectByName(n + '_LOD1'); tape = any('NetTape'); net = any('Net'); for (const o of [net, tape]) if (o) { o.userData.noCast = false; o.castShadow = true; }
    if (!any('Trees')) { const gr = new THREE.Mesh(paint(new THREE.CircleGeometry(70, 40).rotateX(-PI / 2), 0x5cb84a), toyMaterial('plastic', { vertexColors: true, rim: 0, cap: 0 })); gr.position.y = -0.12; gr.userData.noCast = true; G.add(gr); }
  } else {
    const L = [], W2 = C.W, ln = (x0, z0, x1, z1, w = 0.08) => L.push(box(Math.abs(x1 - x0) + w, 0.02, Math.abs(z1 - z0) + w, 0xffffff, (x0 + x1) / 2, 0.012, (z0 + z1) / 2));
    const ground = [box(90, 0.1, 90, 0x5cb84a, 0, -0.13, 0), box(12.4, 0.06, 25.4, 0x2a5fd0, 0, -0.05, 0), box(W2 * 2, 0.02, C.L * 2, 0x2f8be8, 0, 0, 0)]; { const g = new THREE.CircleGeometry(6.2, 30, 0, PI); g.rotateX(-PI / 2); g.translate(0, -0.03, -5.8); ground.push(paint(g.toNonIndexed().index ? g : g, 0x2a5fd0)); }
    for (const s of [-1, 1]) { ln(s * W2, -C.L, s * W2, C.L); ln(s * C.SW, -C.L, s * C.SW, C.L); ln(-W2, s * C.L, W2, s * C.L); ln(-C.SW, s * C.SV, C.SW, s * C.SV); ln(0, s * C.L, 0, s * (C.L - 0.2)); } ln(0, -C.SV, 0, C.SV);
    const court = mesh([...ground, ...L], { rim: 0, cap: 0 }); court.name = 'Court'; G.add(court);
    // the wall round the run-off with the poster's waves, and the steps of the stands
    const wall = (path, g) => { const l = []; for (let i = 0; i < path.length - 1; i++) { const [x0, , z0] = path[i], [x1, , z1] = path[i + 1], k = (R0 - 0.55) / R0, a = V(x0 * k, 0, z0 < -5.8 ? -5.8 + (z0 + 5.8) * k : z0 > 5.8 ? 5.8 + (z0 - 5.8) * k : z0), b = V(x1 * k, 0, z1 < -5.8 ? -5.8 + (z1 + 5.8) * k : z1 > 5.8 ? 5.8 + (z1 - 5.8) * k : z1), d = a.distanceTo(b), ry = -Math.atan2(b.z - a.z, b.x - a.x), m = a.clone().lerp(b, 0.5); l.push(box(d + 0.04, 1.15, 0.16, 0x5a2fb8, m.x, 0.57, m.z, ry), box(d + 0.05, 0.1, 0.22, 0xffffff, m.x, 1.18, m.z, ry), box(d + 0.045, 0.16 + 0.1 * Math.sin(i * 1.3), 0.19, 0xff8a2a, m.x, 0.5 + 0.18 * Math.sin(i * 0.9), m.z, ry)); } g.add(mesh(l)); };
    wall(SIDES[0], G); wall(SIDES[1], G); wall(FAR, G); wall(NEAR, nearG); for (const [p, g] of [[SIDES[0], G], [SIDES[1], G], [FAR, G], [NEAR, nearG]]) { const st = new THREE.Mesh(steps(p, how), toyMaterial('plastic', { vertexColors: true })); st.receiveShadow = true; st.userData.noCast = true; g.add(st); }
    // the net: posts, white tape, thin strips
    const N = []; for (const s of [-1, 1]) N.push(box(0.14, 0.86, 0.14, 0x6a35d0, s * 4.6, 0.43, 0)); const w = 9.2; for (let i = 1; i < 30; i++) N.push(box(0.014, C.NET - 0.06, 0.012, 0x2b2670, -w / 2 + i * w / 30, C.NET / 2, 0)); for (let j = 0; j < 5; j++) N.push(box(w, 0.014, 0.012, 0x2b2670, 0, 0.06 + j * 0.125, 0)); net = mesh(N); net.name = 'Net'; G.add(net); tape = mesh([box(w, 0.075, 0.045, 0xffffff, 0, C.NET, 0), box(0.07, C.NET, 0.03, 0xffffff, 0, C.NET / 2, 0)]); tape.name = 'NetTape'; G.add(tape);
  }
  if (!arena || !(arena.getObjectByName('Trees') || arena.getObjectByName('Flood'))) {   // (what the arena does not have yet)
    // four masts, trees behind the far end, the umpire's chair
    const T = []; for (const [x, z] of [[-9.5, -17], [9.5, -17], [-14, 15], [14, 15]]) { const ry = Math.atan2(-x, -z); T.push(box(0.32, 11.5, 0.32, 0xe9e4f8, x, 5.75, z), box(3.4, 2.1, 0.4, 0x3b2f7a, x, 12, z, ry)); } G.add(mesh(T)); const glow = []; for (const [x, z] of [[-9.5, -17], [9.5, -17], [-14, 15], [14, 15]]) for (let i = 0; i < 12; i++) { const g = new THREE.CircleGeometry(0.33, 12); g.translate(((i % 4) - 1.5) * 0.78, (Math.floor(i / 4) - 1) * 0.66, 0.22); g.rotateY(Math.atan2(-x, -z)); g.translate(x, 12, z); glow.push(g); } const gl = new THREE.Mesh(mergeGeometries(glow), new THREE.MeshBasicMaterial({ color: 0xfff6d8, fog: false })); gl.userData.noCast = true; G.add(gl);
    const tr = []; for (let i = 0; i < 24; i++) { const a = -1.35 + i * 0.118, r = 25 + (i % 3) * 2.2, g = new THREE.IcosahedronGeometry(2.7 + (i % 4) * 0.45, 2); g.scale(1, 0.92, 1); g.translate(Math.sin(a) * r, 3.6 + (i % 2) * 0.8, -4 - Math.cos(a) * r); tr.push(paint(g, i % 2 ? 0x3fa552 : 0x56b84e)); } G.add(mesh(tr, {}, 'leaf'));
    const ch = [box(0.7, 0.09, 0.7, 0x5a2fb8, -5.15, 1.65, 0), box(0.09, 0.75, 0.7, 0x5a2fb8, -5.47, 2.05, 0)]; for (const x of [-0.3, 0.3]) for (const z of [-0.3, 0.3]) ch.push(box(0.07, 1.65, 0.07, 0xffffff, -5.15 + x, 0.82, z)); const cm = mesh(ch); cm.castShadow = true; cm.userData.noCast = false; G.add(cm);
  }

  // ---------- the people
  const team = (u) => (u < 0.5 ? 0 : 1), seatsOf = (p) => rows(p, { ...how, team }), place = (l, a, b) => l.map((s) => ({ ...s, u: a + (b - a) * (s.u || 0) })), CS = [];
  const mk = (seats, parent) => { const c = makeCrowd(E, seats, { toyMaterial, season: 'summer', colors: 'tennis', low, ...(low ? { dist: { near: 0, mid: 38, far: 80 } } : {}) }); if (parent && c.root) parent.add(c.root); CS.push(c); return c; };
  // purple and yellow in blocks, as the two halves of the crowd (Blender G's arena.json has every seat: [x, y, z, face, u])
  const own = (n) => ((info && info.seats && info.seats[n]) || []).map(([x, y, z, face, u]) => ({ x, y, z, face, u, team: Math.sin(u * 40) > -0.15 ? 0 : 1 })).filter((s, i) => !low || i % 4);
  if (info && info.seats) mk([...own('Stand_Far'), ...own('Stand_SideL'), ...own('Stand_SideR')]); else mk([...place(seatsOf(SIDES[0]), 0.75, 1), ...place(seatsOf(FAR), 0, 0.5), ...place(seatsOf(SIDES[1]), 0.5, 0.75)]); const CN = mk(info && info.seats ? own('Stand_Near') : seatsOf(NEAR), nearG); nearG.visible = false;
  try { CS[0].build([[0, 3, 16.6], [2, 2.6, 18.4], [0.6, 1.2, 0.8]]); CN.build([[0.6, 1.2, 0.8]]); } catch (e) { console.warn('crowd', e); }

  // ---------- the three gates over the net: he plays the ball through the one with the right word
  const gates = [0, 1, 2].map((k) => {
    const s = laneShape(THREE, k, 0.5); s.holes.push(new THREE.Path(laneShape(THREE, k, 0.335).getPoints(22).reverse())); const g = new THREE.ExtrudeGeometry(s, { depth: 0.09, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 2, curveSegments: 18 }); g.translate(0, 0, -0.045);
    const m = new THREE.Mesh(paint(g, COLORS[k]), new THREE.MeshLambertMaterial({ vertexColors: true, emissive: new THREE.Color(COLORS[k]), emissiveIntensity: 0.5 })); m.userData.noCast = true; m.position.set(C.GX[k], C.GY, 0); m.visible = false; m.scale.setScalar(0.001); G.add(m); return { m, k, st: 'off', t: 0 }; });
  const GT = { on: false, list: gates,
    show() { GT.on = true; gates.forEach((g) => { g.st = 'in'; g.t = -g.k * 0.05; g.m.visible = true; }); }, hide() { GT.on = false; gates.forEach((g) => { if (g.st !== 'off') { g.st = 'out'; g.t = 0; } }); },
    hit(k) { gates.forEach((g) => { if (g.st === 'off') return; g.st = g.k === k ? 'pop' : 'out'; g.t = 0; }); GT.on = false; }, right(k) { gates.forEach((g) => { if (g.st === 'off') return; g.st = g.k === k ? 'right' : 'out'; g.t = 0; }); GT.on = false; },
    at: (k) => gates[k].m.position, update(dt, T) { for (const g of gates) { if (g.st === 'off') continue; g.t += dt; const m = g.m; let s = 1; if (g.st === 'in') s = back(g.t / 0.3); else if (g.st === 'out') s = 1 - sm(g.t / 0.16); else if (g.st === 'pop') s = (1 + 0.5 * sm(g.t / 0.1)) * (1 - sm((g.t - 0.09) / 0.12)); else if (g.st === 'right') { s = 1 + 0.14 * Math.abs(Math.sin(g.t * 7)); if (g.t > 1.3) { g.st = 'out'; g.t = 0; } } m.scale.setScalar(Math.max(0.001, s)); m.position.y = C.GY + 0.05 * Math.sin(T * 2.4 + g.k); m.rotation.y = 0.16 * Math.sin(T * 1.5 + g.k * 2); if ((g.st === 'out' && g.t > 0.16) || (g.st === 'pop' && g.t > 0.22)) { g.st = 'off'; m.visible = false; } } } };

  // ---------- bounce marks (a pale oval that fades by shrinking), the ball's fine solid trail, the soft shadows under players and ball
  const mk0 = new THREE.CircleGeometry(0.13, 18); mk0.rotateX(-PI / 2); mk0.scale(1, 1, 1.5); const marks = Array.from({ length: 8 }, () => { const m = new THREE.Mesh(mk0, new THREE.MeshBasicMaterial({ color: 0xd9efff, transparent: true, opacity: 0.7, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 })); m.visible = false; m.userData.noCast = true; m.renderOrder = 2; G.add(m); return { m, t: 9 }; }); let mi = 0;
  const TN = 12, tp = new Float32Array(TN * 6), tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.BufferAttribute(tp, 3)); { const I = []; for (let i = 0; i < TN - 1; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); tg.setIndex(I); } const trail = new THREE.Mesh(tg, new THREE.MeshBasicMaterial({ color: 0xf4ffc2, side: THREE.DoubleSide, fog: false })); trail.frustumCulled = false; trail.userData.noCast = true; trail.visible = false; S.add(trail); let hist = [], thick = 0; const a = V(), b = V(), c = V();
  const blobs = makeBlobs(S, 3, { opacity: 0.42 }); let shake = 0, shX = 0, T = 0;

  const W = { group: G, C, gates: GT, crowd: CS, info, arena: !!arena, blobs, tape: (x, k = 1) => { shake = k; shX = x; },
    near(on) { nearG.visible = on; }, net(on) { for (const o of [net, tape]) if (o) o.visible = on; }, cheer(k = 1, team = null, s) { CS.forEach((c2) => c2.cheer(k, team, s)); }, mood(k) { CS.forEach((c2) => c2.mood(k)); }, hush(on) { CS.forEach((c2) => c2.hush(on)); }, wave(s = 4) { CS[0].wave(s); }, sing(on) { CS.forEach((c2) => c2.sing(on)); },
    mark(x, z, k = 1) { const q = marks[mi = (mi + 1) % marks.length]; q.t = 0; q.k = k; q.m.position.set(x, 0.026, z); q.m.visible = true; },
    trail(p, k) { if (k <= 0.02) { hist.length = 0; trail.visible = false; return; } hist.unshift(p.clone()); if (hist.length > TN) hist.length = TN; thick = k; },
    update(dt, cam, ball) {
      T += dt; GT.update(dt, T); for (const q of marks) { if (!q.m.visible) continue; q.t += dt; const s = q.t < 3 ? 1 : 1 - (q.t - 3) / 0.6; if (s <= 0) q.m.visible = false; else q.m.scale.setScalar(Math.max(0.01, s * q.k)); }
      if (hist.length > 2) { trail.visible = true; for (let i = 0; i < TN; i++) { const p = hist[Math.min(i, hist.length - 1)], n = hist[Math.min(i + 1, hist.length - 1)]; a.subVectors(p, n); b.subVectors(cam.position, p); c.crossVectors(a, b); if (c.lengthSq() < 1e-9) c.set(0, 1, 0); c.normalize().multiplyScalar(0.055 * thick * (1 - i / (TN - 1))); tp.set([p.x + c.x, p.y + c.y, p.z + c.z, p.x - c.x, p.y - c.y, p.z - c.z], i * 6); } tg.attributes.position.needsUpdate = true; }
      if (shake > 0.01 && tape) { shake *= Math.exp(-dt * 4); tape.position.z = 0.06 * shake * Math.sin(T * 42); tape.rotation.z = 0.004 * shake * Math.sin(T * 37 + shX); if (net) net.position.z = tape.position.z * 0.7; }
      for (const c2 of CS) if (c2 !== CN || nearG.visible) c2.update(dt, cam, ball || null); } };
  return W;
}
