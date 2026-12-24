// TINY TEAM 2 · its eight planets and the food that got lost in space (Coder 3, 23 Dec 2026; models: Blender D planets.glb, Blender B food.glb). The van, the Nest, rings, stars, lines of light: shared/future/space.js
//   const SP = await loadPlanets({ low });               everything of space.js, and on top of it:
//   const p = SP.planet('l1');                           the planet of that level. One whose model is missing is painted here, small and simple.      p.solve(true) (only l2) = it is whole again, it smiles and has its rainbow
//   const f = SP.food('Tomato', 0.7);                    a piece of the Space Diner that got lost: 0.7 = its radius
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadSpace, loadModel } from '/shared/future/space.js?v=2';
import { makeClay } from '/shared/future/forms.js?v=1';
import { PEARL, SMOKE, STEEL } from '/shared/future/future.js?v=1';

const PI = Math.PI, Y = new THREE.Vector3(0, 1, 0), BALL = 4.5;
// a ball, a ring or a cap that tells what waits there, painted in one drawing (about 700 triangles)
const SMALL = {
    l2: (C) => { C.ball({ r: BALL, y: -BALL, n: 20, color: 0xff7a3a, k: 'colour' }); C.dome({ r: BALL + 0.06, h: BALL + 0.06, n: 20, color: 0xbfe9ff, k: 'shell' }); C.add(new THREE.TorusGeometry(BALL + 0.05, 0.16, 6, 28).rotateX(PI / 2), { color: PEARL, k: 'shell', grad: 0 }); for (let i = 0; i < 6; i++) { const a = i * 1.047; C.turn({ x: Math.sin(a) * 1.9, z: Math.cos(a) * 1.9, y: 3.7, pts: [[0.42, 0], [0.5, 0.5], [0, 1.5]], n: 6, color: 0xe9f8ff, k: 'shell' }); } },
    l3: (C) => { C.ball({ r: BALL, y: -BALL, n: 18, color: 0xf1dfae, k: 'matt' }); for (let i = 0; i < 16; i++) { const a = i * 2.4, e = (i / 15 - 0.3) * 1.7, r = BALL + 0.1; C.box({ x: Math.cos(e) * Math.sin(a) * r, y: Math.sin(e) * r - 0.6, z: Math.cos(e) * Math.cos(a) * r, w: 1.3, h: 1.2, d: 1.3, yaw: a, r: 0.12, color: i % 3 ? 0xffd23c : PEARL, k: i % 3 ? 'colour' : 'shell' }); } },
    l4: (C) => { C.ball({ r: BALL * 0.8, y: -BALL * 0.8, n: 18, color: 0xdfeee0, k: 'shell' }); for (let i = 0; i < 11; i++) { const a = i * 2.4, r = 0.4 + (i / 11) * 2.7, h = 3.6 - i * 0.18; C.cyl({ x: Math.sin(a) * r, z: Math.cos(a) * r, y: 1.6, r: 0.42, r2: 0.34, h, n: 9, color: i % 3 ? PEARL : 0x43c06a, k: i % 3 ? 'shell' : 'colour' }); } C.add(new THREE.TorusGeometry(BALL * 1.18, 0.17, 6, 34).rotateX(PI / 2 - 0.3), { color: 0x43c06a, k: 'colour', grad: 0 }); },
    l5: (C) => { C.ball({ r: BALL, y: -BALL, n: 20, color: 0x3aa6e8, k: 'colour' }); for (let i = 0; i < 12; i++) { const a = i * 2.4, e = 0.5 - i / 11, r = BALL * 0.96; C.ball({ x: Math.cos(e) * Math.sin(a) * r, y: Math.sin(e) * r - 0.6, z: Math.cos(e) * Math.cos(a) * r, r: 0.5 + (i % 3) * 0.22, n: 9, color: i % 2 ? 0xff8d86 : 0xe6f7ff, k: i % 2 ? 'colour' : 'shell' }); } },
    l6: (C) => { C.ball({ r: BALL, y: -BALL, n: 18, color: 0xf3c94a, k: 'colour' }); for (let i = 0; i < 10; i++) { const a = i * PI / 5; C.box({ x: Math.sin(a) * (BALL + 0.1), z: Math.cos(a) * (BALL + 0.1), y: -0.7, w: 1.3, h: 1.4, d: 1.2, yaw: a, r: 0.15, color: STEEL, k: 'metal' }); } C.cyl({ y: 3.6, r: 1.7, r2: 1.3, h: 1.6, n: 14, color: PEARL, k: 'shell' }); },
    l7: (C) => { C.ball({ r: BALL * 0.92, y: -BALL * 0.92, n: 18, color: 0xb23668, k: 'colour' }); for (const [t, c] of [[0.5, 0x7ff0c8], [-0.45, 0xffa6cf]]) C.add(new THREE.TorusGeometry(BALL * 1.28, 0.15, 6, 34).rotateX(PI / 2 + t), { color: c, k: 'shell', grad: 0 }); C.turn({ y: 2.6, pts: [[1.9, 0], [1.2, 1.4], [0.5, 2.7], [0, 2.8]], n: 9, color: 0x8f2a5a, k: 'matt' }); },
    l8: (C) => { C.ball({ r: BALL, y: -BALL, n: 20, color: 0x3552c8, k: 'colour' }); C.add(new THREE.CylinderGeometry(3.1, 3.1, 0.5, 26).rotateX(PI / 2), { z: BALL * 0.86, color: PEARL, k: 'shell', grad: 0 }); C.add(new THREE.TorusGeometry(3.1, 0.26, 7, 28), { z: BALL * 0.92, color: 0xf0bf4a, k: 'colour', grad: 0 }); C.box({ z: BALL * 0.95 + 0.1, y: -0.1, w: 0.26, h: 2.3, d: 0.12, hard: 1, color: SMOKE, k: 'dark' }); C.box({ x: 0.75, z: BALL * 0.95 + 0.1, y: -0.12, w: 1.6, h: 0.26, d: 0.12, hard: 1, color: SMOKE, k: 'dark' }); for (const s of [-1, 1]) C.dome({ x: s * 2.2, y: 3.5, r: 1.1, h: 0.9, roll: -s * 0.6, n: 12, color: 0xf0bf4a, k: 'colour' }); } };
// their names in planets.glb and how their parts move (what the letters mean: space.js, planet)
const NAME = { l1: 'Diner', l2: 'Hot', l3: 'Cargo', l4: 'City', l5: 'Ocean', l6: 'Giant', l7: 'Neon', l8: 'Clock' }, sin = Math.sin, ease = (k) => k * k * (3 - 2 * k), tick = (t) => Math.floor(t) + ease(Math.min(1, (t % 1) * 5)), round = (t) => { const k = (t % 16) - 13; return k > 0 ? ease(k / 3) : 0; };
const swim = (t) => { const u = t / 21, w = 2 * PI; return w * u - 0.82 * (sin(w * (u - 0.09)) + sin(w * 0.09)); };   // (the whale of planet 5: once round in 21 seconds, slowly past in front of us, quickly behind)
const MOVES = {
  Diner: [['Diner_ring', 'y', (t) => t * 0.16], ['Diner_tray', 'up', (t) => Math.sin(t * 0.9) * 0.10]],
  Hot: [['Hot_fire', 'y', (t) => 0.03 * sin(t * 0.8)], ['Hot_ice', 'y', (t) => -0.03 * sin(t * 0.8)], ['Hot_heart', 'up', (t) => 0.10 * sin(t * 1.1)], ['Hot_heart', 'size', (t) => 1 + 0.03 * sin(t * 2.2)], ['Hot_smoke', 'up', (t) => 0.12 * sin(t * 1.3)], ['Hot_smoke', 'size', (t) => 1 + 0.06 * sin(t * 1.7)], ['Hot_ring', 'y', (t) => 0.10 * sin(t * 0.3)]],
  Cargo: [['Cargo_crane_1', 'y', (t) => 0.9 * sin(t * 0.35)], ['Cargo_crane_2', 'y', (t) => 0.7 * sin(t * 0.45 + 1)], ['Cargo_load_1', 'z', (t) => 0.10 * sin(t * 1.9)], ['Cargo_load_2', 'z', (t) => 0.10 * sin(t * 2.1)], ['Cargo_ring', 'y', (t) => 0.3 * sin(t * 0.25)]],
  City: [['City_train', 'y', (t) => t * 0.7]],
  Ocean: [['Ocean_orbit', 'y', swim], ['Ocean_tail', 'x', (t) => 0.30 * sin(t * 2.6)], ['Ocean_fish', 'y', (t) => t * 0.5], ['Ocean_fish', 'up', (t) => 0.15 * sin(t * 1.2)], ['Ocean_ring', 'up', (t) => 0.25 * sin(t * 0.7)]],
  Giant: [1, 2, 3, 4].map((i) => ['Giant_finger_' + i, 'x', (t) => 0.10 + 0.10 * sin(t * 0.9 - i * 0.5)]).concat([['Giant_gear', 'y', (t) => t * 0.6]]),
  Neon: [['Neon_gliders', 'x', (t) => t * 0.55], ['Neon_ring_1', 'y', (t) => t * 0.25], ['Neon_ring_2', 'y', (t) => -t * 0.2]],
  Clock: [['Clock_minute', 'z', (t) => 0.05 * (Math.floor(t) % 2 ? 1 : -1) * ease(Math.min(1, (t % 1) * 6)) - 2 * PI * round(t)], ['Clock_hour', 'z', (t) => -2 * PI * round(t)], ['Clock_wheel_1', 'y', (t) => tick(t) * 0.0806], ['Clock_wheel_2', 'y', (t) => -tick(t) * 0.1745], ['Clock_wheel_3', 'y', (t) => -tick(t) * 0.1745], ['Clock_key', 'y', (t) => t * 0.8], ['Clock_hammer', 'z', (t) => 0.30 * sin(t * 40) * (round(t) > 0.02 ? 1 : 0)]] };

let once = null; export const loadPlanets = (o = {}) => once || (once = load(o));
async function load({ low = false } = {}) {
  const at = (f) => loadModel(new URL(f, import.meta.url).href), [SP, plaS, foodS] = await Promise.all([loadSpace({ low }), at('./models/planets.glb?v=2'), at('./models/food.glb?v=3').catch(() => null)]);
  function planet(id) {
    const N = NAME[id], p = SP.planet(plaS, N, { id, r: BALL, moves: MOVES[N] });
    if (p) { if (low) { const w = p.near.getObjectByName('Ocean_water'); if (w) w.visible = false; } if (id !== 'l2') return p;
      // planet 2 after the level: the two halves are shut, it smiles and has its rainbow
      let shut = null; const joy = plaS.getObjectByName('HotDone'), smile = joy && p.keep(joy.clone(true)); if (smile) { smile.position.set(0, 0, 0); smile.visible = false; p.near.add(smile); }
      p.solve = (on) => { if (!smile || on === shut) return; shut = on; p.close = !!on; smile.visible = on; const h = p.near.getObjectByName('Hot_heart'); if (h) h.visible = !on; for (const [n, a] of [['Hot_fire', 1], ['Hot_ice', -1]]) { const o = p.near.getObjectByName(n), q = new THREE.Quaternion().setFromAxisAngle(Y, on ? a * PI / 5 : 0); if (o) o.quaternion.copy(q); for (const m of p.moves) if (m.o === o) m.q.copy(q); } }; return p; }
    const C = makeClay({ thin: low ? 0.6 : 0.8 }), root = new THREE.Group(); root.name = 'planet_' + id; SMALL[id](C); const m = C.mesh({ name: 'planet_' + id, cast: false }); root.add(m); const a0 = id.charCodeAt(1); return { id, root, r: BALL, model: false, update(dt, t) { if (id !== 'l8') m.rotation.y = a0 + t * 0.05; m.rotation.z = Math.sin(t * 0.3 + a0) * 0.05; }, look() {} }; }
  return { ...SP, planet, food: (name, r) => SP.loose(foodS, name, r) };
}
