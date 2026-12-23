// TINY TEAM 2 · planet 2 · HOT & COLD: what one SEES on the plain boxes of zipland.js (Coder 4, 23 Dec 2026). H = hotcold.glb (the land, always as a pair: the same outline left and right), K = kit.glb (floors, ramps, slides, rails, buttons).
// Everything stands beside the way or under it: nothing on the land is turquoise (that means: use me), lava is the only extra light.
import * as THREE from '/penalty/lib/three.module.min.js';
import { material, USE, WAY, CARE, PEARL, SMOKE, STEEL } from '../future.js?v=1';
import { makeClay } from '../forms.js?v=1';
const PI = Math.PI;
export const TINT = { a: 0xff7a2a, b: 0x3f8fe8, c: 0xf4f0ee };
const S = (w) => (w === 'a' ? 1 : -1), N = (w) => (w === 'a' ? 'hot-' : 'cold-');
// the land of both sides: [piece, x, y, z, turn, size]; -x is made from it by itself
const LAND = [
  // the landing and the lava lake
  ['stones-2', 13.6, 0, -5.6, 0.4], ['mesa-1', 20, 0, -3, 2.9], ['volcano-small', 17.6, 0, 8.4, 0.3], ['dune-2', 24.5, 0, 4, 1.3], ['dune-1', 17.6, 0, 14.6, 1.2], ['stones-1', 13.4, 0, 11.4, 0.4], ['mesa-2', 22, 0, 25, 0.1], ['fall', 20.4, 0, 19.9, 0.12], ['stones-2', 15.8, 0, 21.6, 2], ['dune-1', 17.4, 0, 33, 0.3], ['mesa-3', 36, 0, 14, 0.4], ['stones-1', 14.6, 0, 37, 2.2],
  // the terraces and the bridge
  ['mesa-1', 9.5, -0.42, 48.5, 0, 1.22], ['mesa-2', 10.6, -0.4, 62.1, 0], ['mesa-2', 21.5, 0, 45, 1.7], ['volcano', 34, 0, 58, 0.15], ['pool-small', 16.6, 0, 53.4, 0.2], ['stones-1', 17, 0, 57.6, 1],
  // under the raft
  ['pool', 17, 0, 78, 0.4], ['mesa-3', 26, 0, 92, 0.4], ['fall', 22.2, 5.0, 85.4, 0.1], ['volcano-small', 12.6, 0, 88, 0.2], ['stones-1', 13.6, 0, 71, 2.6], ['dune-2', 25, 0, 70.5, 0.2], ['stones-2', 10.6, 0, 81, 1],
  // the top and the race
  ['mesa-2', 10.6, -0.4, 109, 0], ['mesa-2', 23, 0, 107, 1.8], ['fall', 14.2, 0, 114.1, PI], ['mesa-1', 7.5, -0.78, 128.4, 0], ['mesa-1', 7.5, -0.78, 142, PI], ['mesa-1', 7.5, -0.78, 155.6, 0], ['volcano', 29, 0, 131, 0.15], ['mesa-2', 18, 0, 147, 1.6], ['fall', 16.4, 0, 141.6, 0.2], ['pool-small', 15.4, 0, 129, 0.3], ['stones-1', 13.2, 0, 137, 0.6], ['stones-1', 13, 0, 158, 2.4], ['dune-2', 21, 0, 163, 0.2], ['mesa-3', 34, 0, 160, 0.4], ['drips', 31.4, 9.4, 153.6, 0.1],
  // the last field
  ['stones-2', 13.4, 0, 170, 1], ['volcano-small', 17.4, 0, 180, 0.4], ['mesa-2', 22, 0, 192, 0.3], ['dune-1', 17.8, 0, 185, 0.5], ['stones-1', 16.2, 0, 199.6, 0.7], ['mesa-3', 30, 0, 214, 0.2], ['dune-2', 19, 0, 206.4, 0.1], ['mesa-1', 9, 0, 213, 0.4],
];
// three forms of one piece: the fine ones up to 46 m (the kit picks near or far itself), then its very light form, and nothing at all where the haze has eaten it. sort() is called three times a second
export function forms(H, low) { const L = [], F = { list: L,
  add(n, o = {}, far = 46, gone = 128) { const h = H.add(n, o); let l = null; if (!low && H.scene.getObjectByName(n + '-low')) l = H.add(n + '-low', o).show(false); const q = { x: o.x, z: o.z, h, l, on: true, st: 0, far, gone, set() { h.show(q.on && (q.st === 0 || (q.st === 1 && !l))); if (l) l.show(q.on && q.st === 1); }, move(x, y, z, a) { h.move(x, y, z, a); if (l) l.move(x, y, z, a); return q; }, show(v = true) { if (q.on !== v) { q.on = v; q.set(); } return q; } }; L.push(q); return q; },
  sort(P) { for (const q of L) { let d = 1e9; for (const p of P) d = Math.min(d, Math.hypot(q.x - p.x, q.z - p.z)); const s = d > q.gone * (low ? 0.75 : 1) - (q.st === 2 ? 3 : 0) ? 2 : d > q.far - (q.st === 1 ? 3 : 0) ? 1 : 0; if (s !== q.st) { q.st = s; q.set(); } } } }; return F; }
// (what lies flat or is a whole mountain needs no shadow)
export function shade(H, zip) { if (H.nShade !== H.root.children.length) { H.nShade = H.root.children.length; for (const m of H.root.children) if (m.castShadow && (/-low/.test(m.name) || !/kit_(hot|cold)-(stones|mesa-1|mesa-2)/.test(m.name))) m.castShadow = false; }
  if (zip.nShade !== zip.root.children.length) { zip.nShade = zip.root.children.length; zip.root.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.userData.sh = 1; } }); } }
export function land(H, low, F) {
  for (const w of ['a', 'b']) { const s = S(w), n = N(w);
    for (const x of [16, 32]) { for (let z = 0; z <= 192; z += 16) H.add(n + 'ground', { x: s * x, z }); H.add(n + 'ground', { x: s * x, z: 204, sz: 0.5 }); }
    for (let z = 0; z <= 192; z += 16) H.add(n + 'shore', { x: s * 40, z }); H.add(n + 'shore', { x: s * 40, z: 204, sz: 0.5 });
    for (const x of [8, 24]) { H.add(n + 'shore', { x: s * x, z: -8, yaw: s * PI / 2 }); H.add(n + 'shore', { x: s * x, z: 208, yaw: -s * PI / 2 }); }
    for (const z of [30, 112, 194]) F.add(n + 'hills', { x: s * 40, z }, 999, 118);
    for (const [k, x, y, z, a = 0, z1 = 1] of LAND) F.add(n + k, { x: s * x, y, z, yaw: s * a, s: z1 }, /mesa-3|volcano$/.test(k) ? 34 : 46, /mesa-[23]|volcano$/.test(k) ? 150 : 100); }
  H.add('cold-ground', { x: -6, z: 84, sx: 0.25, sz: 0.75 });   // (beside the two bends)
}
// a railing along x or z
export function rails(K, x, y, z, w, d) { const L = Math.max(w, d), k = L > 3 ? 4 : L > 1.4 ? 2 : 1, n = Math.max(1, Math.round(L / k)), e = L / n, q = []; for (let i = 0; i < n; i++) { const u = (i + 0.5) * e - L / 2, dx = w > d ? u : 0, dz = w > d ? 0 : u; q.push({ h: K.add('rail-' + k, { x: x + dx, y, z: z + dz, yaw: w > d ? 0 : PI / 2, sx: e / k }), dx, dz }); } return q; }
// the slide of one lane: two falls and a river
export function slide(K, x, color) { let y = 5.2; for (const [n, z, d] of [['slide-top', 116, 0.65], ['slide-slope', 120, 1.3], ['slide-bottom', 124, 0.65], ...Array.from({ length: 8 }, (_, i) => ['slide', 128 + i * 4, 0]), ['slide-top', 160, 0.65], ['slide-slope', 164, 1.3], ['slide-bottom', 168, 0.65], ...Array.from({ length: 3 }, (_, i) => ['slide', 172 + i * 4, 0])]) { K.add(n, { x, y: y + 0.02, z, color }); y -= d; } }
// the height of the channel beside its middle
export const bowl = (x) => { const u = Math.min(1.05, Math.max(0, Math.abs(x) - 0.6)); return 1.1 - Math.sqrt(1.21 - u * u); };
// arrows of light on the slide: who runs over them gets faster
export function arrows(G, list) { const s = new THREE.Shape(); s.moveTo(-0.62, -0.1); s.lineTo(0, 0.5); s.lineTo(0.62, -0.1); s.lineTo(0.62, -0.42); s.lineTo(0, 0.16); s.lineTo(-0.62, -0.42); s.closePath(); const g = new THREE.ShapeGeometry(s).rotateX(PI / 2).translate(0, 0, 0), m = new THREE.InstancedMesh(g, material('glow', { color: WAY, self: 1.25, side: THREE.DoubleSide }), list.length * 3), X = new THREE.Object3D(); m.userData.noCast = true; m.castShadow = false; m.name = 'boost'; m.frustumCulled = false;
  const set = (t) => { list.forEach((q, i) => { for (let j = 0; j < 3; j++) { const k = 0.8 + 0.35 * Math.max(0, Math.sin(t * 7 - j * 1.1)); X.position.set(q.x, q.y + 0.05 + bowl(q.dx), q.z + (j - 1) * 0.8); X.rotation.set(q.pitch || 0, 0, Math.sign(q.dx) * 0.42); X.scale.set(0.85 * k, 1, k); X.updateMatrix(); m.setMatrixAt(i * 3 + j, X.matrix); } }); m.instanceMatrix.needsUpdate = true; }; set(0); G.add(m); return { m, set }; }
// the post with the cord's ring · the frame round a picture · a dock for the van
export function post(tint) { const c = makeClay(); c.cyl({ r: 0.42, r2: 0.34, h: 0.16, n: 16, color: PEARL, k: 'shell' }); c.cyl({ y: 0.16, r: 0.13, r2: 0.11, h: 1.0, n: 12, color: STEEL, k: 'metal' }); c.cyl({ y: 0.42, r: 0.17, h: 0.12, n: 12, color: tint, k: 'colour' }); c.box({ y: 1.12, z: -0.06, w: 0.34, h: 0.36, d: 0.42, r: 0.12, color: PEARL, k: 'shell' }); c.cyl({ y: 1.24, z: -0.2, r: 0.08, h: 0.12, n: 10, pitch: -PI / 2, color: SMOKE, k: 'dark' }); return c.mesh({ name: 'cordpost' }); }
export function frame(size) { const c = makeClay(), h = size, t = 0.13; for (const s of [-1, 1]) { c.box({ x: s * (size / 2 + t / 2), w: t, h: h + 2 * t, d: 0.2, r: 0.06, color: PEARL, k: 'shell' }); } for (const y of [0, h + t]) c.box({ y, w: size + 0.04, h: t, d: 0.2, r: 0.05, color: PEARL, k: 'shell' }); for (const s of [-1, 1]) c.cyl({ x: s * size * 0.32, y: -1.02, z: 0.02, r: 0.07, h: 1.05, n: 8, color: STEEL, k: 'metal' }); const m = c.mesh({ name: 'frame' }); return m; }
// a step of ice: a clear pillar with a cap of snow
export function iceStep(h, r) { const c = makeClay({ hard: 0.2 }); c.add(new THREE.CylinderGeometry(r * 0.94, r * 1.04, h - 0.2, 7).translate(0, (h - 0.2) / 2, 0), { color: 0x9fd0ff, k: 'colour' }); for (let i = 0; i < 3; i++) { const a = i * 2.1 + h; c.add(new THREE.CylinderGeometry(r * 0.3, r * 0.42, h * (0.62 + 0.08 * i), 5).translate(0, h * 0.31, 0), { x: Math.cos(a) * r * 0.82, z: Math.sin(a) * r * 0.82, color: 0x7fbcf6, k: 'colour' }); } c.cyl({ y: h - 0.22, r: r * 1.02, r2: r * 0.96, h: 0.22, n: 14, color: 0xf4f9ff, k: 'soft' }); const m = c.mesh({ name: 'icestep' }); m.castShadow = true; return m; }
// the bell of the side contest in the look of the ship: a pearl bell with a warm rim on a steel arm (the old one was brass on a wooden post)
export function newBell(root) { const old = (n) => { let q = null; root.traverse((o) => { if (o.name === n && !q) q = o; }); return q; }, swap = (n, c) => { const o = old(n); if (!o) return; const m = c.mesh({ name: n }); m.position.copy(o.position); o.parent.add(m); o.removeFromParent(); }; const b = makeClay(), p = makeClay();
  b.add(new THREE.LatheGeometry([[0.001, 0], [0.3, 0], [0.4, -0.02], [0.43, 0.03], [0.4, 0.09]].map(([a, y]) => new THREE.Vector2(a, y)), 18), { y: -0.62, color: WAY, k: 'colour' }); b.add(new THREE.LatheGeometry([[0.4, 0.09], [0.3, 0.2], [0.26, 0.44], [0.19, 0.58], [0.001, 0.64]].map(([a, y]) => new THREE.Vector2(a, y)), 18), { y: -0.62, color: PEARL, k: 'shell' }); b.add(new THREE.SphereGeometry(0.1, 10, 8), { y: -0.67, color: SMOKE, k: 'dark' }); b.add(new THREE.TorusGeometry(0.07, 0.025, 5, 10), { y: 0.05, color: STEEL, k: 'metal' }); swap('bell', b);
  p.cyl({ r: 0.36, r2: 0.28, h: 0.16, n: 16, color: PEARL, k: 'shell' }); p.cyl({ y: 0.14, r: 0.085, r2: 0.075, h: 2.0, n: 10, color: STEEL, k: 'metal' }); p.cyl({ y: 0.7, r: 0.13, h: 0.1, n: 12, color: WAY, k: 'colour' }); p.box({ x: 0.2, y: 2.02, w: 0.78, h: 0.12, d: 0.14, r: 0.05, color: PEARL, k: 'shell' }); swap('post', p); }
// clear ice round Rob's handle, glowing crust round Foxino's
export function lumps(kind) { const L = kind === 'ice' ? [[0, 0, 0, 0.5], [0.34, 0.16, 0.1, 0.34], [-0.3, 0.2, -0.12, 0.36], [0.05, 0.36, 0.14, 0.3], [-0.08, -0.3, 0.1, 0.34]] : [[0, 0, 0, 0.36], [0.26, 0.12, 0.05, 0.22], [-0.2, 0.2, -0.05, 0.24], [0.04, -0.24, 0.06, 0.24]], c = makeClay(); for (const [x, y, z, r] of L) c.add(new THREE.IcosahedronGeometry(r, kind === 'ice' ? 0 : 1), { x, y, z, yaw: x * 9, roll: y * 7, color: kind === 'ice' ? 0xbfe4ff : 0xff6a1c, k: kind === 'ice' ? 'glass' : 'glow', grad: 0 }); const m = new THREE.Mesh(c.geo(), kind === 'ice' ? material('glass', { color: 0xbfe4ff, transparent: true, opacity: 0.72 }) : material('glow', { color: 0xff5a14, self: 1.3 })); m.userData.noCast = true; m.name = kind; return m; }
export { USE, WAY, CARE, PEARL, SMOKE, STEEL, material };
