// how the parts of planets 2 to 8 move (models/planets.glb, near form). Copy the table into the game, or import it: const tick = life(THREE, near); each frame tick(t), t in seconds.
// [node, 'x' | 'y' | 'z' = turn round its own axis (radians) · 'up' = lift (m) · 'size' = scale, what(t)]
const sin = Math.sin, PI2 = Math.PI * 2, ease = (k) => k * k * (3 - 2 * k), tick = (t) => Math.floor(t) + ease(Math.min(1, (t % 1) * 5)), round = (t) => { const k = (t % 16) - 13; return k > 0 ? ease(k / 3) : 0; };
export const MOVES = {
  Hot: [['Hot_fire', 'y', (t) => 0.03 * sin(t * 0.8)], ['Hot_ice', 'y', (t) => -0.03 * sin(t * 0.8)], ['Hot_heart', 'up', (t) => 0.10 * sin(t * 1.1)], ['Hot_heart', 'size', (t) => 1 + 0.03 * sin(t * 2.2)], ['Hot_smoke', 'up', (t) => 0.12 * sin(t * 1.3)], ['Hot_smoke', 'size', (t) => 1 + 0.06 * sin(t * 1.7)], ['Hot_ring', 'y', (t) => 0.10 * sin(t * 0.3)]],
  Cargo: [['Cargo_crane_1', 'y', (t) => 0.9 * sin(t * 0.35)], ['Cargo_crane_2', 'y', (t) => 0.7 * sin(t * 0.45 + 1)], ['Cargo_load_1', 'z', (t) => 0.10 * sin(t * 1.9)], ['Cargo_load_2', 'z', (t) => 0.10 * sin(t * 2.1)], ['Cargo_ring', 'y', (t) => 0.3 * sin(t * 0.25)]],
  City: [['City_train', 'y', (t) => t * 0.7]],
  Ocean: [['Ocean_orbit', 'y', (t) => t * 0.35], ['Ocean_tail', 'x', (t) => 0.30 * sin(t * 2.6)], ['Ocean_fish', 'y', (t) => t * 0.5], ['Ocean_fish', 'up', (t) => 0.15 * sin(t * 1.2)], ['Ocean_ring', 'up', (t) => 0.25 * sin(t * 0.7)]],
  Giant: [1, 2, 3, 4].map((i) => ['Giant_finger_' + i, 'x', (t) => 0.10 + 0.10 * sin(t * 0.9 - i * 0.5)]).concat([['Giant_gear', 'y', (t) => t * 0.6]]),       // asleep: the fingers breathe one after the other
  Neon: [['Neon_gliders', 'x', (t) => t * 0.55], ['Neon_ring_1', 'y', (t) => t * 0.25], ['Neon_ring_2', 'y', (t) => -t * 0.2]],
  Clock: [['Clock_minute', 'z', (t) => 0.05 * (Math.floor(t) % 2 ? 1 : -1) * ease(Math.min(1, (t % 1) * 6)) - PI2 * round(t)], ['Clock_hour', 'z', (t) => -PI2 * round(t)], ['Clock_wheel_1', 'y', (t) => tick(t) * 0.0806], ['Clock_wheel_2', 'y', (t) => -tick(t) * 0.1745], ['Clock_wheel_3', 'y', (t) => -tick(t) * 0.1745], ['Clock_key', 'y', (t) => t * 0.8], ['Clock_hammer', 'z', (t) => 0.30 * sin(t * 40) * (round(t) > 0.02 ? 1 : 0)]],       // the hands are his moustache; every 16 s they run once round and the bells ring
};
export function life(THREE, root, name = root.name) {
  const AX = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 1, 0), z: new THREE.Vector3(0, 0, 1) }, q = new THREE.Quaternion();
  const M = (MOVES[name] || []).map(([n, k, f]) => { const o = root.getObjectByName(n); return { o, k, f, q: o.quaternion.clone(), y: o.position.y, s: o.scale.x }; });
  return (t) => { for (const m of M) { const v = m.f(t); if (m.k === 'up') m.o.position.y = m.y + v; else if (m.k === 'size') m.o.scale.setScalar(m.s * v); else m.o.quaternion.copy(m.q).multiply(q.setFromAxisAngle(AX[m.k], v)); } };
}
// planet 2 after the level: shut(scene, k) k 0 = open as built, 1 = shut; then show HotDone (its smile and its rainbow) and hide Hot_heart
export const shut = (scene, k) => { const a = 36 * Math.PI / 180 * k; scene.getObjectByName('Hot_fire').rotation.set(0, a, 0); scene.getObjectByName('Hot_ice').rotation.set(0, -a, 0); };
