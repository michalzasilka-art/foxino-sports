// TINY TEAM 2 · planet 1 · SPACE DINER: the PLACE (Coder 1, 23 Dec 2026). GREY step: plain boxes in three heights; the kit of Blender B and C goes on top of the same numbers, the rules are in p1.js.
// x to the LEFT, y up, z ahead. F0, F1, F2 = the three heights. Whoever builds something for this planet imports PLACES and follows when a number moves.
import * as THREE from '/penalty/lib/three.module.min.js';
import { floorMaterial } from '../look.js?v=5';
const PI = Math.PI;
export const F0 = 0, F1 = 2.6, F2 = 5.2;
export const PLACES = {
  start: { a: { x: 1.3, y: 0, z: -16.4 }, b: { x: -1.3, y: 0, z: -16.4 }, yaw: 0 }, van: { x: 0, y: 0, z: -20.5, yaw: 0 },
  hall: { x: 0, z: 3, w: 18, d: 15 }, tray: { x: 0, y: 0, z: 3 }, roof: { x: 0, y: 7.6, z: 3, r: 11 },
  // the guest whose order it is stands here and looks at the tray (Coder 5: a big Bip); the others wait at the counter
  guest: { x: -2.4, y: 0, z: 6.4, yaw: PI - 0.35 }, stools: [[4.2, 7.3], [5.6, 7.3], [7, 7.3], [-4.8, 7.3], [-6.2, 7.3], [-7.4, 7.3]].map(([x, z]) => ({ x, y: 0, z, yaw: PI })),
  // robot cooks (Coder 4): they stay in their box (w, d, h) and never come out of it
  cooks: [{ x: 5.6, y: 0, z: 9.75, yaw: PI, w: 4.4, d: 1.4, h: 2.6 }, { x: -5.6, y: 0, z: 9.75, yaw: PI, w: 4.4, d: 1.4, h: 2.6 }, { x: 3.6, y: F1, z: 21, yaw: PI / 2, w: 2.2, d: 2.4, h: 2.6 }],
  // belts that carry food (and whoever stands on them): from -> to, w wide, v metres a second. 0 and 1 end at a kicker that throws the food onto the tray; 2 runs over open space
  belts: [{ from: [12.6, 0, -3.3], to: [3.3, 0, -3.3], w: 1.5, v: 3 }, { from: [-12.6, 0, -3.3], to: [-3.3, 0, -3.3], w: 1.5, v: 3 }, { from: [-19.5, 0.3, -4], to: [-19.5, 0.3, 13], w: 1.7, v: 1.3 }],
  gates: { l: { x: 10.4, z: 1, yaw: PI / 2 }, r: { x: -10.4, z: 1, yaw: -PI / 2 }, b: { x: 0, z: 11.7, yaw: 0 } },
  // doors that move: 0 = the entrance (two halves, opens when somebody comes), 1 = the kitchen door (goes up and down in time)
  doors: [{ x: 0, y: 0, z: -4.4, w: 6.4, h: 3.3 }, { x: -4.9, y: F1, z: 27, w: 4, h: 2.8, yaw: PI / 2 }], sign: { x: 0, y: 4.9, z: -4.6, yaw: PI },
  carousel: { x: 0, y: F1, z: 24, r: 3 }, slide: { x: 9, z0: 12, z1: 29, w: 2.2, h: F2 }, plate: { x0: -16.3, x1: -21.9, z: -6.4 },
  handles: [{ x: 17.6, y: 4.3, z: 5, to: [18.8, F1 + 0.15, 5] }, { x: 20.2, y: 6.9, z: -0.6, to: [21.3, F2 + 0.15, -0.6] }, { x: -23.6, y: 2.4, z: -6.4, to: [-24.6, 0.15, -6.4] }, { x: 0.4, y: 6.8, z: 28.8, to: [0.4, F2 + 0.15, 30] }, { x: -2.2, y: 4.3, z: 19.4, to: [-2.2, F1 + 0.15, 20.6] }],
  // the five lost Bips (yaw = where the Bip looks; its three plates lie 1.9 m before it)
  bips: [{ x: 2.6, y: 0, z: -13.6, yaw: -PI / 2 - 0.5 }, { x: 25, y: 0, z: 2.4, yaw: 0 }, { x: 21.6, y: F2, z: -5.3, yaw: 0 }, { x: -25.2, y: 0, z: 1.8, yaw: PI }, { x: 5, y: F2, z: 31.8, yaw: PI }],
  // where food floats at the start (metres over the floor are added): c = hall and dock, l = shelves, r = on belt 2, b = on the carousel, B = heavy, for two
  food: { c: [[6.6, 0, 0.6], [-6.6, 0, 2.4], [-2.3, 0, -14.2], [6.4, 0, 5.2], [-6.6, 0, 5.4], [4.6, 0, -0.9]], l: [[19, F1, -3.4], [21.8, F1, 5.4], [22.4, F2, -2], [22.4, F2, 0.8]], B: [[3.2, F1, 27.4], [-2.4, F1, 28]] },
};
const TONE = [0x8f97ab, 0xb3bacb, 0xd8deea], USE = 0x2fd8d0, WAY = 0xffc24a, CARE = 0xf04aa8;

export function place(G, D) {
  const P = PLACES, V = (x, y, z) => new THREE.Vector3(x, y, z), drift = D.drift = [];
  const top = (x, y, z, w, d, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.24, d - 0.24).rotateX(-PI / 2), floorMaterial({ kind: 'slabs', size: [1, 1], color: TONE[k], color2: TONE[k], line: 0x5f6780 })); m.position.y = y + 0.012; m.position.x = x; m.position.z = z; m.receiveShadow = true; m.userData.noCast = true; return m; };
  // a floor: its top is at y; from = where the block begins (else it is a slab with a hull under it)
  const deck = (x0, x1, z0, z1, y, k, o = {}) => { const x = (x0 + x1) / 2, z = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0, h = o.from != null ? y - o.from : 0.5, m = G.box({ x, y: y - h, z, w, h, d, color: TONE[k], look: 'matt', round: 0.12, ...o }); if (o.grid !== false) { const t = top(0, h, 0, w, d, k); m.add(t); } if (o.from == null && w > 2.9 && d > 2.9 && !o.thin) { const u = new THREE.Mesh(G.paint(G.roundBox(w * 0.72, 1.3, d * 0.72, 0.4).translate(0, -1.28, 0), 0x59607a), G.mat('matt', { vertexColors: true })); u.userData.noCast = true; m.add(u); } if (o.go) drift.push({ m, k: drift.length }); return m; };
  const wall = (x, y, z, w, h, d, o = {}) => G.box({ x, y, z, w, h, d, color: o.color ?? TONE[1], look: 'matt', round: 0.08, ...o }), air = (x, y, z, w, h, d) => G.box({ x, y, z, w, h, d, mesh: false }), rail = (x, z, w, d, y = 0) => wall(x, y, z, w, 0.55, d, { color: 0xc9d0de, safe: false });

  // ---------- the dock and the way to the hall: two tiles, the second one moves
  deck(-3.5, 3.5, -18.5, -12.5, 0, 0); deck(-1.3, 1.3, -11.7, -9.7, 0, 1, { thin: 1 }); G.mover(deck(-1.4, 1.4, -8.2, -6.2, 0, 1, { thin: 1, safe: false }), (t) => ({ x: 1.1 * Math.sin(t * 0.9) })); rail(0, -18.3, 7, 0.3); rail(3.35, -16.4, 0.3, 3.4); rail(-3.35, -15.5, 0.3, 5.6);
  // ---------- the hall
  deck(-9, 9, -4.5, 10.5, 0, 0); for (const s of [-1, 1]) { rail(s * 6.1, -4.35, 5.6, 0.3); rail(s * 8.85, 7.4, 0.3, 6.2); wall(s * 5.6, 0, 8.4, 4.8, 1.1, 1, { color: 0xe4e8f2, name: 'counter' }); for (const z of [-3.9, 9.9]) drift.push({ m: G.cyl({ x: s * 8.4, y: 0, z, r: 0.42, h: 7.6, color: 0xc9d0de, look: 'matt', cam: false }), k: 9 }); } rail(-6.1, 10.35, 5.6, 0.3); rail(5.5, 10.35, 4.4, 0.3);
  // the way to the tray: a line of warm yellow
  for (const [x, z, w, d] of [[0, -0.8, 0.5, 6], [6.2, 1, 6, 0.5], [-6.2, 1, 6, 0.5], [0, 7.8, 0.5, 4]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-PI / 2), G.mat('glow', { color: WAY })); m.position.set(x, 0.03, z); m.userData.noCast = true; G.add(m); }
  // the entrance: two halves that go to the side when somebody comes; the frame with the place for the big sign
  D.door = [-1, 1].map((s) => wall(s * 1.6, 0, -4.4, 3.2, 3.3, 0.3, { color: 0xe6eaf4, cam: false })); D.doorK = 0; D.front = []; for (const s of [-1, 1]) D.front.push(wall(s * 3.5, 0, -4.4, 0.6, 4, 0.8, { cam: false })); D.front.push(wall(0, 3.4, -4.4, 7.6, 0.7, 0.8, { cam: false })); { const m = new THREE.Mesh(G.paint(G.roundBox(4.6, 1.6, 0.3, 0.2), 0xf0594a), G.mat('matt', { vertexColors: true })); m.position.set(P.sign.x, P.sign.y, P.sign.z); m.userData.noCast = true; G.add(m); D.front.push(m); }
  // the roof: eight wings that lie over the hall and open like a flower (D.open 0 .. 1)
  D.roof = Array.from({ length: 8 }, (_, i) => { const a = i / 8 * 2 * PI, g = new THREE.Group(), s = new THREE.Shape(); s.moveTo(-4.4, 0); s.lineTo(4.4, 0); s.lineTo(0.35, 10.6); s.lineTo(-0.35, 10.6); const m = new THREE.Mesh(G.paint(new THREE.ExtrudeGeometry(s, { depth: 0.25, bevelEnabled: false }).rotateX(-PI / 2), 0xe6eaf4), G.mat('matt', { vertexColors: true })); m.userData.noCast = true; g.position.set(P.roof.x + Math.sin(a) * P.roof.r, P.roof.y, P.roof.z + Math.cos(a) * P.roof.r); g.rotation.order = 'YXZ'; g.rotation.y = a; g.add(m); G.add(g); return g; });

  // ---------- the three bridges with their word gates; beside each gate an invisible wall, so nobody jumps round it
  deck(9, 12, -2.2, 4.2, 0, 1, { thin: 1 }); deck(-12, -9, -2.2, 4.2, 0, 1, { thin: 1 }); deck(-3.2, 3.2, 10.5, 13, 0, 1, { thin: 1 }); for (const s of [-1, 1]) { air(s * 10.4, -6, 8.4, 0.4, 16, 8.4); air(s * 10.4, -6, -8, 0.4, 16, 7.6); air(s * 10.4, 1.3, -3.3, 0.4, 9, 2.2); wall(s * 10.4, 1.3, -3.3, 0.5, 1.9, 2.2, { cam: false }); const f = wall(s * 10.4, 0.05, -3.3, 0.12, 1.2, 1.5, { color: CARE, cam: false }); (D.flaps = D.flaps || []).push(f); air(s * 6, -6, 11.7, 5.6, 16, 0.4); }
  // the two belts to the tray, with a kicker at the end
  D.belts = P.belts.map((b, i) => { const dx = b.to[0] - b.from[0], dz = b.to[2] - b.from[2], L = Math.hypot(dx, dz), m = wall((b.from[0] + b.to[0]) / 2, b.from[1] - 0.24, (b.from[2] + b.to[2]) / 2, dx ? L : b.w, 0.3, dx ? b.w : L, { color: 0x4a5168, safe: false }), n = Math.round(L / 1.1), I = new THREE.InstancedMesh(new THREE.BoxGeometry(dx ? 0.16 : b.w * 0.8, 0.03, dx ? b.w * 0.8 : 0.16), G.mat('glow', { color: i < 2 ? WAY : USE }), n); I.userData.noCast = true; I.frustumCulled = false; G.add(I); return { ...b, i, m, I, n, L, ux: dx / L, uz: dz / L }; });
  D.kick = [0, 1].map((i) => { const m = wall(P.belts[i].to[0] - Math.sign(P.belts[i].to[0]) * 0.5, 0, -3.3, 1, 0.14, 1.5, { color: USE, safe: false }); return m; });

  // ---------- left: the shelves
  deck(12, 23, -6, 8, 0, 0); deck(17, 27, 8, 11, 0, 0, { thin: 1 }); deck(23, 27, 0.6, 8, 0, 0, { thin: 1 }); drift.push({ m: deck(17.5, 23, -6, 7.2, F1, 1, { from: 0 }), k: 1 }); drift.push({ m: deck(20.2, 23, -6, 1.8, F2, 2, { from: F1 }), k: 2 }); rail(14.6, -5.85, 5, 0.3); rail(14.4, 7.85, 4.8, 0.3); rail(26.85, 5.8, 0.3, 10.4);
  // ---------- right: the bank, the belt over open space, the plate that drives, the far island
  deck(-15, -12, -8, 6, 0, 0); G.mover(deck(P.plate.x1 - 1.1, P.plate.x1 + 1.1, P.plate.z - 1.1, P.plate.z + 1.1, 0, 1, { thin: 1, safe: false }), (t) => { const u = (t / 9.5) % 1, k = u < 0.12 ? 0 : u < 0.5 ? (u - 0.12) / 0.38 : u < 0.62 ? 1 : 1 - (u - 0.62) / 0.38; return { x: P.plate.x0 + (P.plate.x1 - P.plate.x0) * k * k * (3 - 2 * k) }; }); deck(-27, -23.1, -8, 4.4, 0, 0); rail(-26.85, -1.8, 0.3, 12);
  // ---------- behind: the kitchen
  deck(-8.5, 5, 13, 19.5, 0, 0); drift.push({ m: deck(-4.9, 5, 19.5, 29, F1, 1, { from: 0 }), k: 3 }); G.ramp({ x: -6.7, y: 0, z: 22.25, w: 3.6, h: F1, d: 5.5, color: TONE[1], look: 'matt' }); deck(-8.5, -4.9, 25, 29, F1, 1, { from: 0 }); wall(-4.9, F1, 23, 0.3, 1.1, 4); rail(-8.35, 16.2, 0.3, 6.2); wall(-8.45, -0.5, 24.3, 0.3, 4, 9.6); wall(-6.7, F1, 28.9, 3.4, 0.9, 0.3);
  D.kdoor = G.mover(wall(-4.9, F1, 27, 0.35, 2.8, 4, { color: CARE, cam: false }), (t) => { const u = (t / 6.4) % 1, k = Math.max(D.kopen || 0, u < 0.1 ? u / 0.1 : u < 0.62 ? 1 : u < 0.72 ? 1 - (u - 0.62) / 0.1 : 0); return { y: F1 + 2.7 * k * k * (3 - 2 * k) }; }); for (const z of [24.8, 29.2]) wall(-4.9, F1, z, 0.6, 3.2, 0.4, { cam: false });
  D.stand = G.cyl({ x: P.carousel.x, y: F1, z: P.carousel.z, r: P.carousel.r, h: 0.4, color: 0xe4e8f2, look: 'matt', name: '' }); G.mover(D.stand, (t) => ({ yaw: t * 0.45 })); { const a = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.06, 5.4).translate(0, 0.42, 0), G.mat('glow', { color: USE })); a.userData.noCast = true; D.stand.add(a); }
  drift.push({ m: deck(-4.9, 10.2, 29, 32.8, F2, 2, { from: 0 }), k: 4 }); deck(7.8, 10.2, 10.5, 12, 0, 1, { thin: 1 }); D.slide = G.ramp({ x: P.slide.x, y: 0, z: (P.slide.z0 + P.slide.z1) / 2, w: P.slide.w, h: F2, d: P.slide.z1 - P.slide.z0, color: 0x9fd8e8, look: 'matt' }); for (const s of [-1, 1]) air(9 + s * 1.25, -1, 20.5, 0.2, 9, 17);

  // ---------- the giant thing in the sky: a planet with a ring; and far islands
  { const g = new THREE.Group(), a = new THREE.Mesh(G.paint(new THREE.SphereGeometry(26, 40, 28), 0xe8825a), G.mat('matt', { vertexColors: true })), r = new THREE.Mesh(new THREE.RingGeometry(34, 50, 72, 1).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ color: 0xffd9a8, side: THREE.DoubleSide, transparent: true, opacity: 0.55, fog: false })); for (const m of [a, r]) { m.userData.noCast = true; m.castShadow = false; g.add(m); } g.rotation.set(0.34, 0, 0.3); g.position.set(46, 34, 150); G.add(g); D.planet = g; }
  // handles: Foxino's glove pulls him there
  D.handles = P.handles.map((h) => { const m = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.1, 8, 24), G.mat('glow', { color: USE })); m.position.set(h.x, h.y, h.z); m.userData.noCast = true; G.add(m); return { ...h, m, pos: V(h.x, h.y - 0.6, h.z) }; });
  return D;
}
// what moves in the place, in every picture (only looks, but for the entrance: its two halves are solid)
export function live(G, D, rdt) {
  const t = G.T, M4 = D.M4 = D.M4 || new THREE.Matrix4(); for (const b of D.belts) { for (let i = 0; i < b.n; i++) { const u = ((i / b.n) * b.L + t * b.v) % b.L; b.I.setMatrixAt(i, M4.makeTranslation(b.from[0] + b.ux * u, b.from[1] + 0.075, b.from[2] + b.uz * u)); } b.I.instanceMatrix.needsUpdate = true; }
  for (const h of D.handles) { h.m.rotation.y = Math.PI / 2 * 0 + t * 0.8; h.m.scale.setScalar(1 + 0.08 * Math.sin(t * 3 + h.x)); }
  const near = ['a', 'b'].some((w) => { const p = G.P[w].pos; return Math.abs(p.x) < 5 && p.z > -9.5 && p.z < -1.2; }); D.doorK += ((near || D.fin ? 1 : 0) - D.doorK) * (1 - Math.exp(-7 * rdt)); D.door.forEach((m, i) => G.place(m, { x: (i ? 1 : -1) * (1.6 + 2.9 * D.doorK) }));
  if (D.fly > 0) { const k = Math.min(1, D.fly / 2.2), e = k * k * (3 - 2 * k); D.front.concat(D.door).forEach((m, i) => { m.userData.y0 = m.userData.y0 ?? m.position.y; m.userData.z0 = m.userData.z0 ?? m.position.z; m.position.y = m.userData.y0 + 13 * e; m.position.z = m.userData.z0 - 9 * e * e; m.rotation.x = 0.5 * e; }); }   // (the great moment: the whole front flies up and away, so nothing stands before the lens)
  { const near = G.items.some((it) => it.weight > 1 && it.held && Math.hypot(it.pos.x + 4.9, it.pos.z - 27) < 4.5 && it.pos.y > 1.5); D.kopen = Math.max(0, Math.min(1, (D.kopen || 0) + (near ? rdt * 2.5 : -rdt * 0.8))); }   // (the kitchen door waits for two who bring something big)
  const o = D.open || 0; D.roof.forEach((g, i) => { g.rotation.x = 0.2 - 0.12 + 2.1 * o + 0.03 * Math.sin(t * 1.7 + i) * o; }); D.planet.rotation.y = t * 0.01;
  for (const d of D.drift) if (D.fly > 0) { if (d.y == null) { d.y = d.m.position.y; d.x = d.m.position.x; d.z = d.m.position.z; } const f = D.fly, a = d.k * 2.4; d.m.position.set(d.x + d.x * 0.05 * f, d.y + (0.7 + 0.3 * Math.sin(a)) * f, d.z + Math.max(0, d.z - 3) * 0.06 * f); d.m.rotation.set(0.02 * f * Math.sin(a), 0.015 * f * Math.cos(a), 0.022 * f * Math.sin(a * 1.7)); }
}
