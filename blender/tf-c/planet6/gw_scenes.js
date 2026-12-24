// An example layout of planet 6 (to copy from, not a finished level) and the pictures of the sheet. Blender C, 24 Dec 2026
export function layout({ K, K0, G, J, S, THREE, makeCord }) {
  const C1 = 0xffd23a, C2 = 0x5fc27a, C3 = 0xff8fc0, L = { things: [], jelly: {} }, nd = (g, n, f) => g.traverse((q) => { if (q.name === n) f(q); });
  const thing = (n, x, y, z, o = {}) => { const g = K.thing(n, { colour: o.color }); g.position.set(x, y, z); g.rotation.y = o.yaw || 0; K.root.add(g); L.things.push(g); return g; };
  for (let x = -30; x <= 30; x += 12) for (let z = -78; z <= 18; z += 12) K.add('bench-12', { x, y: 0, z }); for (let x = -30; x <= 30; x += 12) K.add('bench-edge-12', { x, y: 0, z: -84 });
  K.add('toolbox', { x: 30, y: 0, z: 44, yaw: 0.25 }); K.add('pencil', { x: -21, y: 0, z: -52, yaw: 0.9, color: C1 }); K.add('screw', { x: 24, y: 0, z: -40 }); K.add('screw', { x: -26, y: 0, z: -30 }); K.add('nut-2', { x: 4.5, y: 0, z: -62 }); K.add('nut-1', { x: 1.6, y: 0, z: -66 }); K.add('nut-1', { x: -7, y: 0, z: -44, yaw: 0.4 }); K.add('shaving', { x: -12, y: 0, z: -61, yaw: 0.5 }); K.add('spanner', { x: 19, y: 0, z: -58, yaw: -0.6 }); K.add('spool', { x: -2.8, y: 0, z: -50, color: C3 }); K.add('coat-button-2', { x: 8, y: 0, z: -48, color: C2 });
  for (const s of J.spots) if (/jelly/.test(s.id)) { const g = thing('jelly-1', 0, 0, 0); L.jelly[s.id] = [g, s]; } L.big = thing('jelly-3', 8, 10.1, -14.6); L.big2 = thing('jelly-3', -8, 10.1, -14.6);
  L.cord = makeCord({ THREE, K, J, length: 21 }); S.add(L.cord.root); L.lamp = thing('bulb-lamp', 14, 0, -46); nd(L.lamp, 'bulb-lamp-on', (q) => q.scale.setScalar(0.001)); const top = J.spots.find((s) => s.id === 'cord'), e = new THREE.Vector3();
  L.update = (dt) => { for (const [g, s] of Object.values(L.jelly)) g.position.copy(G.at(s.node, s.at)); L.cord.update(dt, G.at(top.node, top.at)); }; L.update(0); return L;
}
