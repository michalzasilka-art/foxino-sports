// scenes.cjs - what stands where in the pictures of trace.cjs. diner() = the whole planet on the numbers of tinyteam2/levels/diner.js (PLACES, Coder 1): x to the LEFT, y up, z ahead, walking height 0.
const put = (node, x, y, z, yaw = 0, more = {}) => ({ node, at: [x, y, z], yaw, ...more }), D = Math.PI / 180;
const RIGHT = 27 * D, HIGH = 23 * D, PLANET = { dir: [-Math.sin(RIGHT) * Math.cos(HIGH), Math.sin(HIGH), Math.cos(RIGHT) * Math.cos(HIGH)], r: 13, tilt: [0.36, 1, -0.2], light: [0.72, 0.45, -0.52] }, SKY = { planet: PLANET, sun: [0.62, 0.72, -0.5] };

function diner({ open = 0.0, roof = true, stand = true, fly = false } = {}) {
  const L = [], F = (n, x, y, z, m = {}) => L.push(put(n, x, y, z, m.yaw || 0, m));
  // the hall is a giant counter that floats in space; the roof stands on it
  F('Hall', 0, 0, 3); F('HallStage', 0, 0, 3); if (roof) { F('RoofFrame', 0, 0, 3); for (const a of [0, 90, 180, 270]) L.push(put('RoofPetal', Math.sin(a * D) * 11, 8.02, 3 + Math.cos(a * D) * 11, a, { pitch: 108 * open })); }
  F('Door', 0, 0, -4.4, { yaw: 180, pose: { Door_L: { at: [2.7, 0, 0] }, Door_R: { at: [-2.7, 0, 0] } } }); F('SignBurger', 0, 4.25, -4.4, { yaw: 180, scale: 0.36 });
  F('Tray', 0, 0.3, 3); F('Bell', -7.4, 0, 1.6, { scale: 0.5 }); for (const s of [-1, 1]) { F('Bar', s * 5.6, 0, 8.4); for (const x of [4.2, 5.6, 7]) { F('Stool', s * x, 0, 7.3, { scale: 0.13, far: true, yaw: 180 }); } }
  F('Arm', 5.6, 0, 9.75, { scale: 0.26, yaw: 180, pose: { Arm_Upper: { pitch: 20 }, Arm_Fore: { pitch: 70 }, Arm_Hand: { pitch: 50 } } }); F('Menu', -5.6, 1.1, 8.6, { scale: 0.34, yaw: 180 }); F('SignArrow', 9.2, 3.0, -4.6, { scale: 0.3, yaw: 180 });
  // giant stools round it; they float and turn
  for (const [x, z, y] of [[-7.4, -8.8, -7.7], [7.4, -8.8, -7.4], [13.4, -10.6, -8.2], [-13.6, -11.6, -7.0], [14.2, 14.6, -7.0], [-13.2, 12.4, -7.6]]) F('Stool', x, y, z, { far: z > 0 });
  // the kitchen behind: a counter, the giant cooker whose hob is the upper floor, the robot cook on its rail, the shaker
  F('HallKitchen', -1.75, 0, 16.25); F('Cooker', 0.05, -5.4, 24.25, { yaw: 180 }); F('Shaker', 14.6, -6.4, 21.5, { yaw: 200, scale: 1.15 }); for (let i = 0; i < 3; i++) F('ArmRail4', -1.4 + i * 4, 5.2, 31.6);
  F('Arm', 0.4, 5.2, 31.6, { yaw: 180, pose: { Arm_Turn: { yaw: 24 }, Arm_Upper: { pitch: 18 }, Arm_Fore: { pitch: 62 }, Arm_Hand: { pitch: 70 } } }); F('DoorUp', -4.9, 2.6, 27, { yaw: 90 });
  F('WindowRing', -11, -5.5, 38, { yaw: 180 });
  // belts: two to the tray, one over open space
  for (const s of [-1, 1]) { F('Belt4', s * 10.4, -0.44, -3.3, { yaw: -s * 90 }); F('Belt4', s * 6.4, -0.44, -3.3, { yaw: -s * 90 }); F('BeltEnd', s * 4.4, -0.44, -3.3, { yaw: -s * 90 }); F('BeltEnd', s * 12.4, -0.44, -3.3, { yaw: s * 90 }); }
  for (let i = 0; i < 4; i++) F('Belt4', -19.5, -0.14, -2 + i * 4); F('BeltEnd', -19.5, -0.14, -4, { yaw: 180 }); F('BeltEnd', -19.5, -0.14, 12);
  // food: in capsules, on belts, floating
  F('Capsule', 21.6, 5.2, -3.6); F('Capsule', 18.8, 2.6, 4.6); F('Capsule', -13.5, 0, 4.4); F('Capsule', 13.6, 0, -4.6);
  for (const [n, x, y, z, yaw, pitch, roll, scale = 1] of [['Egg', 6.4, 0.6, -0.6, 0, 20, 14], ['Cup', -6.4, 0.9, 0.4, 200, 14, 10], ['Tomato', 3.8, 1.2, -1.4, 0, 20, -14], ['Banana', -3.4, 1.5, -1.6, 160, 0, 20], ['Apple', 1.7, 1.9, 0.6, 20, 0, 12], ['Milk', -1.9, 0.52, 3, 200, 0, 0], ['Bread', 0.4, 0.52, 3.4, 170, 0, 0], ['Cheese', 9.6, 0.08, -3.3, 190, 0, 0], ['Spoon', -4.4, 1.4, 4.4, 180, 0, -28], ['Fork', 4.0, 1.7, 4.8, 180, 0, 24], ['Plate', -2.6, 3.6, 5.6, 200, 10, 0], ['Biscuit', 1.6, 3.9, 4.8, 170, 0, 0], ['Glass', 7.4, 1.0, 4.2, 0, 8, -12],
    ['Apple', -19.5, 0.36, 1.4, 0, 0, 0], ['Milk', -19.5, 0.36, 4.6, 200, 0, 0], ['Tomato', -19.5, 0.36, 7.6, 0, 0, 0], ['Biscuit', 21.6, 6.1, -3.6, 200, 0, 0, 0.9], ['Egg', 18.8, 3.5, 4.6, 0, 0, 0], ['Bread', 3.2, 3.6, 22, 160, 12, 8], ['Tomato', -2.4, 7.6, 27.6, 0, 0, 0, 1.6], ['Cheese', -9, 2.8, -9.6, 210, 16, 20], ['Cup', 9.4, 2.4, -11.4, 160, 18, -16], ['Banana', -15.8, 3.4, -4, 160, 0, 30], ['Egg', 11.4, 3.6, 13.6, 0, 20, 30], ['Biscuit', -9.4, 4.2, 14, 190, 0, 0]]) L.push({ node: n, at: [x, y, z], yaw, pitch, roll, scale });
  if (stand) { F('X_Dock', 0, 0, -15.5); F('X_Tile', 0, 0, -10.7); F('X_Tile', 0.7, 0, -7.2); for (const s of [-1, 1]) F('X_BridgeSide', s * 10.5, 0, 1); F('X_BridgeBack', 0, 0, 11.75); F('X_Shelf0', 17.5, 0, 1); F('X_Shelf1', 20.25, 2.6, 0.6); F('X_Shelf2', 21.6, 5.2, -2.1); F('X_Bank', -13.5, 0, -1); F('X_Far', -25.05, 0, -1.8); F('X_Top', 2.65, 5.2, 30.9); F('X_Plate', -18.6, 0, -6.4); F('X_Slide', 9, 0, 12); if (fly) { F('X_Fox', 1.5, 3.0, 3.6, { yaw: 215, roll: 14 }); F('X_Rob', -2.6, 4.4, 4.4, { yaw: 160, roll: -16 }); } else { F('X_Fox', 1.9, 0, -13.6, { yaw: -12 }); F('X_Rob', -0.6, 0, -6.9, { yaw: 14 }); } [[4.2, 1], [5.6, 2], [7, 3], [-5.6, 1], [-7, 2]].forEach(([x, k]) => F('X_Guest' + k, x, 0.74, 7.3, { yaw: 180 })); F('X_Guest3', -2.4, 0, 6.4, { yaw: 160, scale: 2 }); }
  return L;
}
// the robot cook of models/alive.glb, put together as alive.js does it (root on the rail, body leans round 0.44, two bones for each arm)
function cook(X, Y, Z, job = 'stir', low = '') {
  const L = [], P = (n, x, y, z, m = {}) => L.push(put(n + low, X + x, Y + y, Z + z, m.yaw || 0, m)), sub = (a, b) => a.map((v, i) => v - b[i]), len = (a) => Math.hypot(...a), dir = (d) => { const l = len(d); return { pitch: Math.acos(d[1] / l) / D, yaw: Math.atan2(d[0], d[2]) / D }; };
  P('rail', 0, 0, 0, {}); P('cbase', 0, 0, 0); P('ctorso', 0, 0, 0); const h = [0, 1.22, 0], side = job === 'flip' ? -14 : 12; P('chead', ...h, { yaw: side });
  const on = (x, y, z) => { const a = side * D; return [h[0] + x * Math.cos(a) + z * Math.sin(a), h[1] + y, h[2] - x * Math.sin(a) + z * Math.cos(a)]; }; P('ceye', ...on(0, 0.4, 0.305), { yaw: side }); P('cpupil', ...on(0.015, 0.385, 0.31), { yaw: side }); P('cstache', ...on(0, 0.185, 0.345), { yaw: side }); P('chat', ...on(0, 0.56, -0.02), { yaw: side });
  const HANDS = { stir: [[-0.18, 1.06, 0.62], [0.5, 0.8, 0.5]], flip: [[-0.1, 0.92, 0.45], [0.55, 1.35, 0.35]], wave: [[-0.52, 0.72, 0.3], [0.72, 1.62, 0.25]] }[job];
  HANDS.forEach((H, i) => { const s = i ? 1 : -1, S = [s * 0.43, 0.98, 0]; let d = sub(H, S), l = len(d); if (l > 1) { H = S.map((v, k) => v + d[k] / l); d = sub(H, S); l = 1; } const u = d.map((v) => v / l), a = (0.52 * 0.52 - 0.25 + l * l) / (2 * l), e = Math.sqrt(Math.max(0, 0.52 * 0.52 - a * a)), pole = [s * 0.9, -0.55, -0.25], k = pole.reduce((t, v, j) => t + v * u[j], 0), p = pole.map((v, j) => v - u[j] * k), pl = len(p), E = S.map((v, j) => v + u[j] * a + p[j] / pl * e);
    P('cupper', ...S, dir(sub(E, S))); P('cfore', ...E, dir(sub(H, E))); P('cmitt', ...H, dir(sub(H, E))); });
  if (job === 'stir') { P('pot', 0, 0.32, 0.78); P('ladle', -0.1, 0.92, 0.72, { pitch: 8, roll: 16 }); } if (job === 'flip') { P('pan', HANDS[0][0], HANDS[0][1] - 0.07, HANDS[0][2] + 0.7); P('cake', HANDS[0][0], 1.75, HANDS[0][2] + 0.7, { pitch: 35, roll: 20 }); }
  return L;
}
// which distance each piece shows: near up to so many metres from the lens (High); Low: a quarter of it
const NEAR = { Hall: 45, HallStage: 30, HallKitchen: 26, RoofFrame: 26, RoofPetal: 26, Cooker: 24, Shaker: 26, WindowRing: 30, Stool: 18, Arm: 20, Door: 20, DoorUp: 16, SignBurger: 26, Capsule: 14, Bar: 16 }, LOW = +(process.env.LOW || 0);
const seen = (o, cam) => o.list.map((e) => /^X_/.test(e.node) ? e : { ...e, far: Math.hypot(...e.at.map((v, i) => v - cam.at[i])) > (NEAR[e.node] || 12) * (e.scale ? Math.max(0.6, Math.min(1, e.scale)) : 1) * (LOW ? (e.node === "Hall" ? 0 : 0.25) : 1) }), shot = (o) => ({ ...o, list: seen(o, o.cam) });
module.exports = {
  whole: () => shot({ list: diner(), cam: { at: [15.5, 5.6, -25], to: [-0.6, 3.6, 5], fov: 52 }, sky: SKY, exposure: 0.92 }),
  hall: () => shot({ list: diner(), cam: { at: [3.4, 3.4, -3.9], to: [-0.8, 0.9, 5], fov: 70 }, sky: SKY, exposure: 0.92 }),
  kitchen: () => shot({ list: diner(), cam: { at: [-6.5, 6.2, 12], to: [1.5, 3.6, 25], fov: 66 }, sky: SKY, exposure: 0.92 }),
  dock: () => shot({ list: diner(), cam: { at: [1.2, 3.0, -20.5], to: [0, 2.9, 0], fov: 60 }, sky: SKY, exposure: 0.92 }),
  open: () => shot({ list: diner({ open: 1, fly: true }), cam: { at: [3.6, 3.5, -3.4], to: [-2.2, 4.4, 8], fov: 74 }, sky: SKY, exposure: 0.92 }),
  above: () => shot({ list: diner({ roof: false }), cam: { at: [0, 62, -34], to: [0, 0, 6], fov: 46 }, sky: SKY, exposure: 0.92 }),
  cook: () => shot({ list: [...cook(-1.05, 0, 0, 'stir'), ...cook(1.05, 0, 0, 'flip')], cam: { at: [0.3, 2.3, 7.4], to: [0, 1.2, 0], fov: +(process.env.FOV || 27) }, sky: SKY, exposure: 0.92 }),
  cooklow: () => shot({ list: [...cook(-1.05, 0, 0, 'wave', '_low'), ...cook(1.05, 0, 0, 'flip', '_low')], cam: { at: [0.3, 2.3, 7.4], to: [0, 1.2, 0], fov: +(process.env.FOV || 27) }, sky: SKY, exposure: 0.92 }),
  // every piece alone in rows: near in front, far behind it
  sheet: (kit) => { const E = process.env, n = (E.NAMES || Object.keys(kit).filter((k) => !/_LOD1|^X_/.test(k)).join(',')).split(','), sz = +(E.SIZE || 6), yaw = +(E.YAW || 25), up = +(E.UP || 1), L = [], c = Math.ceil(n.length / +(E.ROWS || 1)), far = E.FAR ? 2 : 1, rows = Math.ceil(n.length / c) * far; n.forEach((k, i) => { const x = (i % c - (c - 1) / 2) * sz, y = -Math.floor(i / c) * far * sz * up; L.push(put(k, x, y, 0, yaw)); if (E.FAR) L.push(put(k, x, y - sz * up, 0, yaw, { far: true })); });
    const w = c * sz, h = rows * sz * up, as = +(E.ASPECT || 2), mid = sz * up * 0.92 - h / 2, d = Math.max(h, w / as) / 2 / Math.tan(14 * D) * 1.02, t = +(E.TILT || 14) * D; return { list: L, cam: { at: [0, mid + d * Math.sin(t), d * Math.cos(t) + 1], to: [0, mid, 0], fov: 28 }, sky: { sun: [0.5, 0.75, 0.6], backs: +(E.BACKS || 0) }, exposure: 0.92 }; },
};
