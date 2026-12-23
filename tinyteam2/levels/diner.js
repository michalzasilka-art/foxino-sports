// TINY TEAM 2 · planet 1 · SPACE DINER: the PLACE (Coder 1, 23 Dec 2026). The rules are in p1.js.
// Every floor and wall is a plain box of phys.js; what one SEES on it is Blender C's platform kit (kit.js), Blender B's giant diner (models/diner.glb) and Coder 3's light (future.js). ?grey=1 = the plain boxes.
// x to the LEFT, y up, z ahead. F0, F1, F2 = the three heights. Whoever builds something for this planet imports PLACES and follows when a number moves.
import * as THREE from '/penalty/lib/three.module.min.js';
import { floorMaterial } from '../look.js?v=5';
import { makeDay, material, dress, KIND, USE, WAY as GOLD, CARE as PINK, PEARL, SMOKE, STEEL } from '../future.js?v=1';
import { loadKit } from '../kit.js?v=1';
import { makeDrift } from '../drift.js?v=1';
import { makeClay } from '../forms.js?v=1';
import { thingLife } from '../gatelife.js?v=1';
import { loadPieces, between } from '../pieces.js?v=1';
const PI = Math.PI, GREY = /[?&]grey=1/.test(location.search), RED = 0xe8402c;
export const F0 = 0, F1 = 2.6, F2 = 5.2;
export const PLACES = {
  start: { a: { x: 1.3, y: 0, z: -16.4 }, b: { x: -1.3, y: 0, z: -16.4 }, yaw: 0 }, van: { x: 0, y: 0, z: -20.5, yaw: 0 },
  // the tray stands on a round stage in the middle of the hall, two low steps (r 4.7 and r 4)
  hall: { x: 0, z: 3, w: 18, d: 15 }, stage: { x: 0, z: 3, steps: [[4.7, 0.15], [4, 0.3]] }, tray: { x: 0, y: 0.3, z: 3 }, roof: { x: 0, y: 7.6, z: 3, r: 11 },
  // the guest whose order it is stands here and looks at the tray (Coder 5: a big Bip); the others wait at the counter
  guest: { x: -2.5, y: 0.15, z: 6.55, yaw: PI - 0.35 }, stools: [[4.2, 7.3], [5.6, 7.3], [7, 7.3], [-4.8, 7.3], [-6.2, 7.3], [-7.4, 7.3]].map(([x, z]) => ({ x, y: 0, z, yaw: PI })),
  // robot cooks (Coder 4): they stay in their box (w, d, h) and never come out of it
  cooks: [{ x: 5.6, y: 0, z: 9.75, yaw: PI, w: 4.4, d: 1.4, h: 2.6 }, { x: -5.6, y: 0, z: 9.75, yaw: PI, w: 4.4, d: 1.4, h: 2.6 }, { x: 3.6, y: F1, z: 21, yaw: PI / 2, w: 2.2, d: 2.4, h: 2.6 }],
  // belts that carry food (and whoever stands on them): from -> to, w wide, v metres a second. 0 and 1 end at a kicker that throws the food onto the tray; 2 runs over open space
  belts: [{ from: [12.6, 0, -3.3], to: [4.6, 0, -3.3], w: 1.5, v: 3 }, { from: [-12.6, 0, -3.3], to: [-4.6, 0, -3.3], w: 1.5, v: 3 }, { from: [-19.5, 0.3, -4], to: [-19.5, 0.3, 13], w: 1.7, v: 1.3 }],
  gates: { l: { x: 10.4, z: 1.8, yaw: PI / 2 }, r: { x: -10.4, z: 1.8, yaw: -PI / 2 }, b: { x: 0, z: 11.7, yaw: 0 } },
  // doors that move: 0 = the entrance (two halves, opens when somebody comes), 1 = the kitchen door (goes up and down in time)
  doors: [{ x: 0, y: 0, z: -4.4, w: 6.4, h: 3.3 }, { x: -4.9, y: F1, z: 27, w: 4, h: 2.8, yaw: PI / 2 }], sign: { x: 0, y: 4.2, z: -4.6, yaw: PI },
  carousel: { x: 0, y: F1, z: 24, r: 3 }, slide: { x: 11, z0: 9, z1: 29, w: 2.4, h: F2 }, plate: { x0: -16.3, x1: -21.7, z: -6.4 },
  // the glove catches the hoop (x, y = the floor it stands on, z) and pulls him to `to`
  handles: [{ x: 18.4, y: F1, z: 5, yaw: PI / 2, to: [19.3, F1 + 0.15, 5] }, { x: 20.4, y: F2, z: -0.6, yaw: PI / 2, to: [21.4, F2 + 0.15, -0.6] }, { x: -23.4, y: 0, z: -6.4, yaw: -PI / 2, to: [-24.6, 0.15, -6.4] }, { x: 0.4, y: F2, z: 29.4, yaw: 0, to: [0.4, F2 + 0.15, 30.4] }, { x: -2.2, y: F1, z: 19.9, yaw: 0, to: [-2.2, F1 + 0.15, 20.8] }],
  // the five lost Bips (yaw = where the Bip looks; its three plates lie 1.9 m before it)
  bips: [{ x: 2.6, y: 0, z: -13.6, yaw: -PI / 2 - 0.5 }, { x: 26, y: 0, z: 2.4, yaw: 0 }, { x: 22, y: F2, z: -5.2, yaw: 0 }, { x: -25, y: 0, z: 1.8, yaw: PI }, { x: 5, y: F2, z: 31.8, yaw: PI }],
  // where food floats at the start (metres over the floor are added): c = hall and dock, l = shelves, r = on belt 2, b = on the carousel, B = heavy, for two
  food: { c: [[6.6, 0, 0.6], [-6.6, 0, 2.4], [-2.3, 0, -14.2], [6.7, 0, 5.2], [-6.6, 0, 5.4], [5.4, 0, -1.6]], l: [[19, F1, -3.4], [21.8, F1, 5.4], [22.4, F2, -2], [22.4, F2, 0.8]], B: [[3.2, F1, 27.4], [-2.4, F1, 28]] },
};
const TONE = [0x8f97ab, 0xb3bacb, 0xd8deea], TURQ = 0x2fd8d0, WAY = 0xffc24a, CARE = 0xf04aa8;

let SET = null;   // the real pieces, new for every start of the level (the files are read once)
export async function load(G) { if (GREY) return; const low = G.E.low, [K, P, F] = await Promise.all([loadKit({ low, accent: RED }), loadPieces(new URL('../models/diner.glb?v=1', import.meta.url).href, { low, colour: RED }), loadPieces(new URL('../models/food.glb?v=1', import.meta.url).href, { low, near: 9, flat: true })]); SET = { K, P, F }; }
// the food of Blender B by the names of the words; null = the word has no fine model yet
const FOOD = { egg: 'Egg', cup: 'Cup', spoon: 'Spoon', fork: 'Fork', apple: 'Apple', bread: 'Bread', milk: 'Milk', biscuit: 'Biscuit', glass: 'Glass', plate: 'Plate', cheese: 'Cheese', banana: 'Banana', tomato: 'Tomato' };
export const food = (n) => (SET && FOOD[n] && SET.F.has(FOOD[n]) ? SET.F.make(FOOD[n]) : null);

export function place(G, D) {
  const P = PLACES, V = (x, y, z) => new THREE.Vector3(x, y, z), drift = D.drift = [], S = SET, K = S && S.K, see = !K, LINK = D.links = []; D.kit = !!K; D.K = K; D.PP = S && S.P; D.FF = S && S.F;
  if (K) { const low = G.E.low; D.day = makeDay(G.E, { low }); D.back = { sky: G.E.scene.getObjectByName('toySky'), mood: G.E.moodc, magic: G.E.scene.getObjectByName('magicSky') }; if (D.back.magic) D.back.magic.visible = false; D.day.open('diner1', { turn: 180, planet: [27, 23] }); const g = new THREE.BufferGeometry(), m = new THREE.Mesh(g); m.visible = false; m.userData.noWarm = true; g.addEventListener('dispose', () => close(G.E, D)); G.root.add(m); }   // (the core throws away all shapes when a level is left, also in the middle of it: then the old sky and the old clothes come back)
  // a solid; with the kit on it has no mesh of its own (the kit's pieces are linked to it and follow when it moves)
  const box = (o) => G.box(see ? o : { ...o, mesh: false, cam: o.cam ?? true }), ramp = (o) => G.ramp(see ? o : { ...o, mesh: false, cam: true }), cyl = (o) => G.cyl(see ? o : { ...o, mesh: false, cam: o.cam ?? true }), link = (m, f) => { LINK.push({ m, f, x: m.position.x, y: m.position.y, z: m.position.z, w: m.rotation.y }); return m; };
  const top = (x, y, z, w, d, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.24, d - 0.24).rotateX(-PI / 2), floorMaterial({ kind: 'slabs', size: [1, 1], color: TONE[k], color2: TONE[k], line: 0x5f6780 })); m.position.set(x, y + 0.012, z); m.receiveShadow = true; m.userData.noCast = true; return m; };
  // a floor: its top is at y; from = where the block begins (else it is a slab with a hull under it); way = its number on the yellow line of light (only from the dock to the hall; from there guide.js shows each of them his own way), kit: false = Blender B's model is the floor
  const deck = (x0, x1, z0, z1, y, k, o = {}) => { const x = (x0 + x1) / 2, z = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0, h = o.from != null ? y - o.from : 0.5, m = box({ x, y: y - h, z, w, h, d, color: TONE[k], look: 'matt', round: 0.12, ...o }); if (o.go) drift.push({ m, k: o.go });
    if (K) { const way = o.way ?? -1; if (o.kit === false) K.rects.push({ x, y, z, w, d, way, yaw: 0, floor: true }); else if (o.tile) { const t = K.add('tile-2', { x, y, z, s: w / 2, way }); link(m, (q) => t.move(q.x, q.y + h, q.z)); } else { const f = K.floor({ x, y, z, w, d, way, engine: o.from == null }); link(m, (q) => f.move(q.x, q.y + h, q.z)); if (o.from != null) body(x, o.from, z, w, h - 0.55, d, o); } return m; }
    m.add(top(0, h, 0, w, d, k)); if (o.from == null && w > 2.9 && d > 2.9) { const u = new THREE.Mesh(G.paint(G.roundBox(w * 0.72, 1.3, d * 0.72, 0.4).translate(0, -1.28, 0), 0x59607a), G.mat('matt', { vertexColors: true })); u.userData.noCast = true; m.add(u); } return m; };
  const wall = (x, y, z, w, h, d, o = {}) => box({ x, y, z, w, h, d, color: o.color ?? TONE[1], look: 'matt', round: 0.08, ...o }), air = (x, y, z, w, h, d) => G.box({ x, y, z, w, h, d, mesh: false });
  // a railing from (x0, z0) to (x1, z1), along x or along z
  const rail = (x0, z0, x1, z1, y = 0) => { const dx = x1 - x0, dz = z1 - z0, L = Math.hypot(dx, dz), m = wall((x0 + x1) / 2, y, (z0 + z1) / 2, dx ? L : 0.26, K ? 0.95 : 0.55, dx ? 0.26 : L, { color: 0xc9d0de, safe: false, cam: false }); if (K) { let u = 0; const yaw = dx ? 0 : PI / 2; while (L - u > 0.6) { const n = [4, 2, 1].find((q) => q <= L - u + 0.3) || 1, c = Math.min(L - n / 2, u + n / 2), h = K.add('rail-' + n, { x: x0 + dx / L * c, y, z: z0 + dz / L * c, yaw }), ox = h.x - m.position.x, oz = h.z - m.position.z; link(m, (q) => h.move(q.x + ox, q.y, q.z + oz)); u += n; } } return m; };
  const B = (n, o) => (S.P.has(n) ? S.P.make(n, { ...o, root: G.root }) : null), thing = (n, o) => { const g = K.thing(n, o); if (o.s) g.scale.setScalar(o.s); G.add(g); return g; };
  // the bodies under the higher floors: giant kitchen drawers (Blender B's Drawers2 when it is there)
  const clay = K && makeClay({ thin: G.E.low ? 0.6 : 0.85 }), body = (x, y, z, w, h, d) => { const own = !S.P.has('Drawers2'); clay.box({ x, y, z, w: w - 0.5, h, d: d - 0.5, r: 0.2, color: PEARL, k: 'shell' });
    for (const [n, yaw] of [[w, 0], [w, PI], [d, PI / 2], [d, -PI / 2]]) { const deep = (yaw === 0 || yaw === PI ? d : w) / 2 - 0.25, N = Math.max(1, Math.round((n - 0.6) / 2)), u = (n - 0.6) / N; for (let i = 0; i < N; i++) { const a = (i + 0.5 - N / 2) * u, s = Math.sin(yaw), c = Math.cos(yaw), px = x + a * c - deep * s, pz = z - a * s - deep * c; if (px < -4.8 && px > -5) continue;
      if (!own) { S.P.make('Drawers2', { x: px, y, z: pz, yaw, s: u / 2, root: G.root, near: 6, cast: false }); continue; } clay.in({ x: px, y, z: pz, yaw }, () => { for (let j = 0; j < 2; j++) { const hh = h / 2 - 0.12, y0 = 0.08 + j * h / 2; clay.box({ y: y0, z: -0.03, w: u - 0.14, h: hh, d: 0.16, r: 0.07, color: j ? PEARL : RED, k: j ? 'shell' : 'colour' }); clay.box({ y: y0 + hh * 0.62, z: -0.16, w: u * 0.42, h: 0.1, d: 0.14, r: 0.05, color: STEEL, k: 'metal' }); } }); } } };

  // ---------- the dock and the way to the hall: two tiles, the second one moves
  deck(-3.5, 3.5, -18.5, -12.5, 0, 0, { way: 0 }); deck(-1.2, 1.2, -11.9, -9.5, 0, 1, { tile: 1, way: 1 }); G.mover(deck(-1.2, 1.2, -8.4, -6, 0, 1, { tile: 1, way: 2, safe: false }), (t) => ({ x: 1.1 * Math.sin(t * 0.9) })); rail(-3.1, -18.25, 3.1, -18.25); rail(3.25, -17.9, 3.25, -14.9); rail(-3.25, -17.9, -3.25, -12.9);
  // ---------- the hall with its round stage
  deck(-9, 9, -4.5, 10.5, 0, 0, { kit: false, way: 3 }); for (const [r, y] of P.stage.steps) G.cyl({ x: P.stage.x, y: 0, z: P.stage.z, r, h: y, mesh: false });
  for (const s of [-1, 1]) { rail(s * 6.7, -4.05, s * 8.7, -4.05); wall(s * 5.6, 0, 8.4, 4.8, 1.1, 1, { color: 0xe4e8f2, name: 'counter' }); for (const z of [-3.9, 9.9]) drift.push({ m: cyl({ x: s * 8.4, y: 0, z, r: 0.42, h: 7.6, color: 0xc9d0de, look: 'matt', cam: false }), k: 9 }); } rail(-8.75, 5.9, -8.75, 10.3); rail(8.75, 5.9, 8.75, 7.3); rail(-8.5, 10.25, -4.3, 10.25); rail(4.3, 10.25, 8, 10.25);
  // the entrance: two halves that go to the side when somebody comes; the frame with the place for the big sign
  D.door = [-1, 1].map((s) => wall(s * 1.6, 0, -4.4, 3.2, 3.3, 0.3, { color: 0xe6eaf4, cam: false })); D.doorK = 0; D.front = []; for (const s of [-1, 1]) D.front.push(wall(s * 3.5, 0, -4.4, 0.6, 4, 0.8, { cam: false })); D.front.push(wall(0, 3.4, -4.4, 7.6, 0.7, 0.8, { cam: false }));
  if (K) { D.gateB = B('Door', { x: 0, y: 0, z: -4.4 }); D.signB = B('SignBurger', { x: 0, y: 4.05, z: -4.5, yaw: PI, s: 0.3, near: 9, cast: false }); D.roof = [0, 1, 2, 3].map((i) => { const a = i * PI / 2, g = B('RoofPetal', { x: P.roof.x + Math.sin(a) * P.roof.r, y: 8.02, z: P.roof.z + Math.cos(a) * P.roof.r, yaw: a, cast: false, near: -4 }); g.g.rotation.order = 'YXZ'; return g.g; }); B('RoofFrame', { x: 0, y: 0, z: 3, cast: false, near: 9, from: 0 }); B('Hall', { x: 0, y: 0, z: 3, cast: false, near: 7, from: -2 }).each('Hall_Way', (n) => { n.visible = false; }); B('HallStage', { x: 0, y: 0, z: 3, cast: false, near: 1 }); for (const s of [-1, 1]) B('Bar', { x: s * 5.6, y: 0, z: 8.4, yaw: PI, near: 7 }); }
  else { const m = new THREE.Mesh(G.paint(G.roundBox(4.6, 1.6, 0.3, 0.2), 0xf0594a), G.mat('matt', { vertexColors: true })); m.position.set(P.sign.x, 4.9, P.sign.z); m.userData.noCast = true; G.add(m); D.front.push(m);
    for (const [x, z, w, d] of [[0, -0.8, 0.5, 6], [6.2, 1, 6, 0.5], [-6.2, 1, 6, 0.5], [0, 7.8, 0.5, 4]]) { const y = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-PI / 2), G.mat('glow', { color: WAY })); y.position.set(x, 0.03, z); y.userData.noCast = true; G.add(y); }
    D.roof = Array.from({ length: 8 }, (_, i) => { const a = i / 8 * 2 * PI, g = new THREE.Group(), s = new THREE.Shape(); s.moveTo(-4.4, 0); s.lineTo(4.4, 0); s.lineTo(0.35, 10.6); s.lineTo(-0.35, 10.6); const q = new THREE.Mesh(G.paint(new THREE.ExtrudeGeometry(s, { depth: 0.25, bevelEnabled: false }).rotateX(-PI / 2), 0xe6eaf4), G.mat('matt', { vertexColors: true })); q.userData.noCast = true; g.position.set(P.roof.x + Math.sin(a) * P.roof.r, P.roof.y, P.roof.z + Math.cos(a) * P.roof.r); g.rotation.order = 'YXZ'; g.rotation.y = a; g.add(q); G.add(g); return g; }); }

  // ---------- the three bridges with their word gates (8 m wide); beside each gate an invisible wall, so nobody jumps round it
  deck(9, 12, -2.2, 5.8, 0, 1, {}); deck(-12, -9, -2.2, 5.8, 0, 1); deck(-4, 4, 10.5, 13, 0, 1);
  for (const s of [-1, 1]) { air(s * 10.4, -6, 6.1, 0.4, 16, 0.6); air(s * 10.4, -6, -8, 0.4, 16, 7.6); air(s * 10.4, 1.3, -3.3, 0.4, 9, 2.2); wall(s * 10.4, 1.35, -3.3, 0.5, 1.6, 2.1, { cam: false }); const f = see ? wall(s * 10.4, 0.05, -3.3, 0.12, 1.2, 1.5, { color: CARE, cam: false }) : new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.15, 1.4).translate(0, 0.6, 0), material('glow', { color: PINK, transparent: true, opacity: 0.55, self: 1 }));
    if (!see) { f.position.set(s * 10.4, 0.1, -3.3); f.userData.noCast = true; G.add(f); clay.in({ x: s * 10.4, z: -3.3 }, () => { for (const z of [-1.02, 1.02]) clay.box({ y: -0.3, z, w: 0.6, h: 1.75, d: 0.34, r: 0.12, color: PEARL, k: 'shell' }); clay.box({ y: 1.35, w: 0.72, h: 0.5, d: 2.5, r: 0.16, color: RED, k: 'colour' }); clay.box({ y: 1.85, w: 0.6, h: 0.12, d: 2.3, r: 0.05, color: PEARL, k: 'shell' }); for (const a of [-1, 1]) clay.box({ x: a * 0.37, y: 1.52, w: 0.05, h: 0.14, d: 1.5, r: 0.02, color: PINK, k: 'glow', grad: 0 }); }); } (D.flaps = D.flaps || []).push(f); air(s * 6.5, -6, 11.7, 5, 16, 0.4); }
  air(-10.4, -6, 9.6, 0.4, 16, 6.6); air(11.2, -6, 6, 1.8, 16, 0.4); air(12.2, -6, 7.6, 0.3, 16, 3.4);
  // the two belts to the tray, with a kicker at the end
  D.belts = P.belts.map((b, i) => { const dx = b.to[0] - b.from[0], dz = b.to[2] - b.from[2], L = Math.hypot(dx, dz), m = box({ x: (b.from[0] + b.to[0]) / 2, y: b.from[1] - 0.24, z: (b.from[2] + b.to[2]) / 2, w: dx ? L : b.w, h: 0.3, d: dx ? b.w : L, color: 0x4a5168, look: 'matt', round: 0.08, safe: false }), n = Math.round(L / 1.1), I = new THREE.InstancedMesh(new THREE.BoxGeometry(dx ? 0.16 : b.w * 0.8, 0.03, dx ? b.w * 0.8 : 0.16), G.mat('glow', { color: i < 2 ? WAY : TURQ }), n); I.userData.noCast = true; I.frustumCulled = false; I.visible = see; G.add(I); return { ...b, i, m, I, n, L, ux: dx / L, uz: dz / L }; });
  D.kick = [0, 1].map((i) => wall(P.belts[i].to[0] - Math.sign(P.belts[i].to[0]) * 0.5, 0, -3.3, 1, 0.14, 1.5, { color: TURQ, safe: false }));

  // ---------- left: the shelves
  deck(12, 24, -6, 8, 0, 0); deck(16, 28, 8, 12, 0, 0); deck(24, 28, 0, 8, 0, 0); deck(18, 24, -6, 8, F1, 1, { from: 0, go: 1 }); deck(20, 24, -6, 2, F2, 2, { from: F1, go: 2 }); rail(12.4, -5.75, 17.4, -5.75); rail(12.4, 7.75, 15.4, 7.75); rail(27.75, 0.5, 27.75, 11.5); rail(16.6, 11.75, 27.4, 11.75);
  // ---------- right: the bank, the belt over open space, the plate that drives, the far island
  deck(-15, -12, -8, 6, 0, 0); G.mover(deck(P.plate.x1 - 1.1, P.plate.x1 + 1.1, P.plate.z - 1.1, P.plate.z + 1.1, 0, 1, { tile: 1, safe: false }), (t) => { const u = (t / 9.5) % 1, k = u < 0.12 ? 0 : u < 0.5 ? (u - 0.12) / 0.38 : u < 0.62 ? 1 : 1 - (u - 0.62) / 0.38; return { x: P.plate.x0 + (P.plate.x1 - P.plate.x0) * k * k * (3 - 2 * k) }; }); deck(-27, -23, -8, 4, 0, 0); rail(-26.75, -7.6, -26.75, 3.6); rail(-14.6, 5.75, -12.4, 5.75);
  // ---------- behind: the kitchen. Its upper floor is the hob of a giant cooker
  deck(-8.5, 5, 13, 19.5, 0, 0, { kit: false }); deck(-4.9, 5, 19.5, 29, F1, 1, { from: 0, kit: false, go: 3 }); ramp({ x: -6.9, y: 0, z: 21, w: 4, h: F1, d: 8, color: TONE[1], look: 'matt' }); deck(-8.9, -4.9, 25, 29, F1, 1, { from: 0 }); rail(-4.75, 20.2, -4.75, 24.6, F1); rail(-8.3, 13.4, -8.3, 16.6); rail(-8.6, 28.75, -5.4, 28.75, F1); rail(4.8, 13.4, 4.8, 19.2);
  D.kdoor = G.mover(wall(-4.9, F1, 27, 0.35, 2.8, 4, { color: CARE, cam: false }), (t) => { const u = (t / 6.4) % 1, k = Math.max(D.kopen || 0, u < 0.1 ? u / 0.1 : u < 0.62 ? 1 : u < 0.72 ? 1 - (u - 0.62) / 0.1 : 0); return { y: F1 + 2.7 * k * k * (3 - 2 * k) }; }); for (const z of [24.8, 29.2]) wall(-4.9, F1, z, 0.6, 3.2, 0.4, { cam: false });
  D.stand = cyl({ x: P.carousel.x, y: F1, z: P.carousel.z, r: P.carousel.r, h: 0.4, color: 0xe4e8f2, look: 'matt', name: '' }); G.mover(D.stand, (t) => ({ yaw: t * 0.45 })); if (see) { const a = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.06, 5.4).translate(0, 0.42, 0), G.mat('glow', { color: TURQ })); a.userData.noCast = true; D.stand.add(a); }
  deck(-4, 13, 29, 33, F2, 2, { go: 4 }); wall(0.05, F1, 29.2, 9.9, 2.1, 0.4, { cam: true }); deck(9, 12, 6.2, 9, 0, 1); rail(-3.7, 32.75, 12.7, 32.75, F2);
  // the slide is a real curve: soft at both ends, straight in the middle
  { const x = P.slide.x, z0 = P.slide.z0, q = [[0, 2, 0, 0.1625], [2, 4, 0.1625, 0.65], [4, 16, 0.65, 4.55], [16, 18, 4.55, 5.0375], [18, 20, 5.0375, 5.2]]; D.slides = new Set(q.map(([a, b, y0, y1]) => ramp({ x, y: y0, z: z0 + (a + b) / 2, w: P.slide.w, h: y1 - y0, d: b - a, color: 0x9fd8e8, look: 'matt' }).solid)); for (const s of [-1, 1]) air(x + s * (P.slide.w / 2 + 0.1), -1, z0 + 10, 0.2, 9, 20); }

  if (K) {
    B('HallKitchen', { x: -1.75, y: 0, z: 16.25, cast: false, near: 5, from: -1 }); D.cooker = B('Cooker', { x: 0.05, y: F1 - 8, z: 24.25, yaw: PI, near: 6, cast: false }); D.kdoorB = B('DoorUp', { x: -4.9, y: F1, z: 27, yaw: PI / 2, near: 7, cast: false }); if (S.P.has('BackWall')) B('BackWall', { x: 0.05, y: F1, z: 29, yaw: 0, near: 4, cast: false });
    K.add('ramp-4', { x: -6.9, y: 0, z: 19 }); K.add('ramp-4', { x: -6.9, y: 1.3, z: 23 }); { let y = F2; const yaw = PI; for (const [i, n] of ['slide-top', 'slide-slope', 'slide-slope', 'slide-slope', 'slide-bottom'].entries()) { K.add(n, { x: P.slide.x, y, z: 27 - i * 4, yaw }); y -= i === 0 ? 0.65 : 1.3; } }
    // the plate with the food that goes round, on the hob
    { const c = makeClay({ thin: G.E.low ? 0.6 : 1 }); c.turn({ pts: [[2.7, 0], [2.95, 0.06], [3, 0.16], [2.96, 0.3], [2.84, 0.38], [2.6, 0.4], [0, 0.4]], n: 26, color: PEARL, k: 'shell' }); c.turn({ y: 0.4, pts: [[2.62, 0], [2.62, 0.025], [2.5, 0.025], [2.5, 0]], n: 26, color: USE, k: 'glow', grad: 0 }); c.turn({ y: 0.4, pts: [[0.62, 0], [0.55, 0.12], [0.3, 0.2], [0, 0.22]], n: 24, color: RED, k: 'colour' }); for (let i = 0; i < 6; i++) c.in({ yaw: i * PI / 3 }, () => c.box({ y: 0.4, z: 1.5, w: 0.07, h: 0.02, d: 1.5, r: 0.01, color: 0xc4cad8, k: 'metal' })); D.stand.add(c.mesh({ name: 'plate', cast: false })); }
    // round about: giant stools, a shaker, an arrow, clouds and stones
    for (const [x, y, z] of [[8.2, -7.7, -11.5], [-8.6, -8.3, -10], [-6.6, -6.9, -21.5], [15.6, -8.8, 15.5], [-16.5, -8.2, 10.5]]) B('Stool', { x, y, z, cast: false, near: 9 }); B('Shaker', { x: 19.5, y: -7.5, z: 19, yaw: PI + 0.5, cast: false, near: 12 }); D.arrow = B('SignArrow', { x: 6.4, y: 1.9, z: -5.4, yaw: 0, s: 0.3, cast: false });
    D.cloud = makeDrift({ low: true, clouds: G.E.low ? 4 : 8, stones: G.E.low ? 5 : 10, area: [-40, -34, 40, 52], free: K.rects.map((r) => [r.x - r.w / 2 - 0.5, r.z - r.d / 2 - 0.5, r.x + r.w / 2 + 0.5, r.z + r.d / 2 + 0.5]).concat([[-3, -13, 3, -4], [-23, -9, -14, 14], [8.6, 5, 13.4, 30], [-9.4, 16, -4, 30]]) }); G.add(D.cloud.root);
    G.add(clay.mesh({ name: 'blocks', cast: false })); G.add(K.done());
  } else { const g = new THREE.Group(), a = new THREE.Mesh(G.paint(new THREE.SphereGeometry(26, 40, 28), 0xe8825a), G.mat('matt', { vertexColors: true })), r = new THREE.Mesh(new THREE.RingGeometry(34, 50, 72, 1).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ color: 0xffd9a8, side: THREE.DoubleSide, transparent: true, opacity: 0.55, fog: false })); for (const m of [a, r]) { m.userData.noCast = true; m.castShadow = false; g.add(m); } g.rotation.set(0.34, 0, 0.3); g.position.set(46, 34, 150); G.add(g); D.planet = g; }
  // handles: Foxino's glove pulls him there
  D.handles = P.handles.map((h) => { let m; if (K) m = thing('handle', { x: h.x, y: h.y, z: h.z, yaw: h.yaw, s: 1.5 }); else { m = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.1, 8, 24), G.mat('glow', { color: TURQ })); m.position.set(h.x, h.y + 0.6, h.z); m.userData.noCast = true; G.add(m); } return { ...h, m, pos: V(h.x, h.y + 0.05, h.z) }; });
  return D;
}

// the dark capsule for the one who only reads: smoked glass between two pearl caps, a line of light round its middle. Its middle is at y 0.62, r 0.5
export function capsule(low) { const c = makeClay({ thin: low ? 0.6 : 1 }), n = 14; c.turn({ pts: [[0.37, 0.2], [0.5, 0.44], [0.5, 0.8], [0.37, 1.04]], n, color: 0x2c3352, k: 'dark', grad: 0.4 }); c.turn({ pts: [[0, 0.06], [0.22, 0.09], [0.39, 0.21]], n, color: PEARL, k: 'shell' }); c.turn({ pts: [[0.39, 1.03], [0.22, 1.15], [0, 1.18]], n, color: PEARL, k: 'shell' }); c.turn({ pts: [[0.515, 0.58], [0.515, 0.66]], n, color: USE, k: 'glow', grad: 0 }); return c.geo(); }
// Rob's pad: the kit's spring, it lies flat until somebody jumps on it
export function pad(G, D) { const g = D.K.thing('spring', {}), L = thingLife(g); g.scale.setScalar(1.12); L.set(0.42); D.padL = L; return g; }
// the figures in the look of the planet; the old one comes back when the level is closed
export function suit(G, D) { const L = D.back.suit = []; for (const w of ['a', 'b']) { G.FIG[w].root.traverse((m) => { if (m.isMesh) L.push([m, m.material]); }); dress(G.FIG[w].root, { keep: 1 }); } }

// everything that was made with the old look (parts.js, G.mat) gets the new one; what is a word keeps its pure colour
const NEW = { matt: 'soft', wood: 'colour', cloth: 'cloth', paper: 'shell', stone: 'shell', brass: 'metal', wax: 'colour', glow: 'glow', lampglass: 'glow', glass: 'glass', boards: 'colour', tiles: 'shell', slabs: 'shell', grass: 'soft' }, OLD = ['matt', 'wood', 'cloth', 'paper', 'stone', 'brass', 'wax', 'glow', 'lampglass', 'glass', 'boards', 'tiles', 'slabs', 'grass'];
export function redress(root) {
  const M = new Map(); root.traverse((q) => { if (!q.isMesh || !q.material || !/^Magic/.test(q.material.name)) return; const m = q.material, k = m.userData.toy;
    if (m.defines && 'MG_MIX' in m.defines && q.geometry.attributes.aK && !q.geometry.userData.future) { const a = q.geometry.attributes.aK; for (let i = 0; i < a.count; i++) a.setX(i, KIND[NEW[OLD[Math.round(a.getX(i))] || 'matt']]); a.needsUpdate = true; q.geometry.userData.future = true; }
    if (!M.has(m)) M.set(m, material(NEW[k] || 'soft', { color: m.color.getHex(), map: m.map, vertexColors: m.vertexColors, mixed: m.defines && 'MG_MIX' in m.defines, side: m.side, transparent: m.transparent, opacity: m.opacity, alphaTest: m.alphaTest, keep: 1, own: true })); q.material = M.get(m); }); }

// what moves in the place, in every picture (only looks, but for the entrance: its two halves are solid)
const FRONT = { x: 0, z: -4.4, yaw: 0, w: 9, hi: 6 }, ARROW = { x: 6.4, z: -5.4, yaw: 0, w: 3.4, lo: 1.9, hi: 4 }, BALL = new THREE.Sphere(), FR = new THREE.Frustum(), MF = new THREE.Matrix4();
// each half of the picture draws only the figures its lens sees (a figure with bones is never left out by itself)
function figures(G, D, W) { if (!D.figM) D.figM = ['a', 'b'].map((w) => { const L = []; G.FIG[w].root.traverse((m) => { if (m.isMesh) L.push(m); }); return { w, L, k: 1 }; }); const two = W.length > 1 && !G.S.film;
  for (const f of D.figM) { const p = G.P[f.w].pos; let k = 1; if (two) { BALL.center.set(p.x, p.y + 0.9, p.z); BALL.radius = 2; k = 0; W.forEach((v, i) => { FR.setFromProjectionMatrix(MF.multiplyMatrices(v.cam.projectionMatrix, v.cam.matrixWorldInverse)); if (v.who === f.w || FR.intersectsSphere(BALL)) k |= 2 << i; }); if (k === 6) k = 1; } if (k !== f.k) { f.k = k; for (const m of f.L) m.layers.mask = k; } } }
export function live(G, D, rdt) {
  const t = G.T, M4 = D.M4 = D.M4 || new THREE.Matrix4(), K = D.K; if (!K) for (const b of D.belts) { for (let i = 0; i < b.n; i++) { const u = ((i / b.n) * b.L + t * b.v) % b.L; b.I.setMatrixAt(i, M4.makeTranslation(b.from[0] + b.ux * u, b.from[1] + 0.075, b.from[2] + b.uz * u)); } b.I.instanceMatrix.needsUpdate = true; }
  if (!K) for (const h of D.handles) { h.m.rotation.y = t * 0.8; h.m.scale.setScalar(1 + 0.08 * Math.sin(t * 3 + h.x)); } else for (const h of D.handles) h.m.position.y = h.y + 0.04 * Math.sin(t * 2 + h.x);
  const near = ['a', 'b'].some((w) => { const p = G.P[w].pos; return Math.abs(p.x) < 5 && p.z > -9.5 && p.z < -1.2; }); D.doorK += ((near || D.fin ? 1 : 0) - D.doorK) * (1 - Math.exp(-7 * rdt)); D.door.forEach((m, i) => G.place(m, { x: (i ? 1 : -1) * (1.6 + 2.9 * D.doorK) }));
  const away = D.away || 0, e = away * away * (3 - 2 * away);
  if (away > 0) for (const m of D.front.concat(D.door)) { m.userData.y0 = m.userData.y0 ?? m.position.y; m.userData.z0 = m.userData.z0 ?? m.position.z; m.position.y = m.userData.y0 + 13 * e; m.position.z = m.userData.z0 - 9 * e * e; m.rotation.x = 0.5 * e; }   // (the great moment: the whole front flies up and away, so nothing stands before the lens)
  { const near = G.items.some((it) => it.weight > 1 && it.held && Math.hypot(it.pos.x + 4.9, it.pos.z - 27) < 4.5 && it.pos.y > 1.5); D.kopen = Math.max(0, Math.min(1, (D.kopen || 0) + (near ? rdt * 2.5 : -rdt * 0.8))); }   // (the kitchen door waits for two who bring something big)
  const o = D.open || 0; if (K) D.roof.forEach((g, i) => { const u = Math.max(0, Math.min(1, o * 1.45 - i * 0.15)); g.rotation.x = 1.9 * u + 0.03 * Math.sin(t * 1.7 + i) * o; }); else { D.roof.forEach((g, i) => { g.rotation.x = 0.2 - 0.12 + 2.1 * o + 0.03 * Math.sin(t * 1.7 + i) * o; }); D.planet.rotation.y = t * 0.01; }
  for (const d of D.drift) if (D.fly > 0 || d.y != null) { if (d.y == null) { d.y = d.m.position.y; d.x = d.m.position.x; d.z = d.m.position.z; } const f = D.fly, a = d.k * 2.4; d.m.position.set(d.x + d.x * 0.05 * f, d.y + (0.7 + 0.3 * Math.sin(a)) * f, d.z + Math.max(0, d.z - 3) * 0.06 * f); d.m.rotation.set(0.02 * f * Math.sin(a), 0.015 * f * Math.cos(a), 0.022 * f * Math.sin(a * 1.7)); }
  if (!K) return;
  // the pieces follow their boxes
  for (const l of D.links) { const p = l.m.position; if (p.x !== l.x || p.y !== l.y || p.z !== l.z) { l.x = p.x; l.y = p.y; l.z = p.z; l.f(p); } }
  if (D.gateB) { const q = D.gateB; q.each('Door_L', (n) => { n.position.x = 3.2 * D.doorK * 0.98; }); q.each('Door_R', (n) => { n.position.x = -3.2 * D.doorK * 0.98; }); q.g.position.set(0, 13 * e, -4.4 - 9 * e * e); q.g.rotation.x = 0.5 * e; const s = D.signB; if (s) { s.g.position.set(0, 4.05 + 13 * e, -4.5 - 9 * e * e); s.g.rotation.x = 0.5 * e; } }
  if (D.kdoorB) D.kdoorB.each('DoorUp_Leaf', (n) => { n.position.y = D.kdoor.position.y - F1; }); if (D.arrow) D.arrow.g.position.y = 1.9 + 0.12 * Math.sin(t * 1.3); if (D.cooker) for (let i = 1; i < 5; i++) D.cooker.each('Cooker_Knob' + i, (n) => { n.rotation.z = 0.5 * Math.sin(t * 0.5 + i * 1.7); });
  const L = D.lens2 = D.lens2 || []; L.length = 0; const W = window.TT.view(), two = W.length > 1; for (const v of W) L.push(v.cam);
  // the entrance and its sign are not drawn for a lens that would look at their back instead of at its player; nor is a figure which that lens does not see
  const veil = (p, o) => { if (!p) return; let h = 0; W.forEach((v, i) => { if (between(v.cam.position, G.P[v.who].pos, o)) h |= 1 << i; }); D.PP.veil(p, h, two); }; veil(D.gateB, FRONT); veil(D.signB, FRONT); veil(D.arrow, ARROW); figures(G, D, W); K.update(rdt, [G.P.a.pos, G.P.b.pos], L); D.PP.update(rdt, L); D.FF.update(rdt, L); D.cloud.update(rdt); D.day.update(rdt, [G.P.a.pos, G.P.b.pos]);
}
function close(E, D) { if (!D.day) return; D.day.close(); D.day = null; const b = D.back; if (b.sky) b.sky.visible = true; if (b.magic) b.magic.visible = true; if (b.mood && !b.mood.future) { if (b.mood.mesh) E.scene.add(b.mood.mesh); E.moodc = b.mood; b.mood.name = ''; } for (const [m, old] of b.suit || []) { if (m.material !== old && m.material.dispose) m.material.dispose(); m.material = old; } }
