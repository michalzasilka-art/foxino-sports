// TINY TEAM 2 · the grey room of the engine (Coder 2, 24 Dec 2026): only boxes, one part for each thing the core can do. ?level=grey&split=1&part=hands | fold | ride | flip   (never on fugio.co)
let MAKE = null;
const PART = new URLSearchParams(location.search).get('part') || 'hands', PARTS = {
  // a fall, turning, the reach of the hands
  hands(G) {
    G.box({ x: 0, y: -1, z: 0, w: 24, h: 1, d: 30, color: 0xb9c0cc }); G.box({ x: 0, y: -1, z: 24, w: 10, h: 1, d: 10, color: 0xb9c0cc }); G.box({ x: 9, y: 0, z: 6, w: 3, h: 0.9, d: 3, color: 0x8f98a8 }); G.box({ x: -9, y: 0, z: 6, w: 0.4, h: 2.4, d: 5, color: 0x8f98a8 });
    const ball = (x, y, z, word, o = {}) => { const m = new G.THREE.Mesh(G.paint(new G.THREE.SphereGeometry(0.32, 16, 12).translate(0, 0.32, 0), o.color ?? 0xe8402c), G.mat('plastic', { vertexColors: true })); const it = G.item({ id: word, word, mesh: m, x, y, z, ...o }); if (o.float) it.locked = false; return it; };
    Object.assign(G.data, { near: ball(3, 0, 6, 'apple'), two: ball(3.7, 0, 6.3, 'plum', { color: 0x8b5cf6 }), shelf: ball(9, 0.9, 6, 'cheese', { color: 0xffc21f }), wall: ball(-8.5, 0, 6, 'pear', { color: 0x3db66b }), heavy: G.item({ id: 'bread', word: 'bread', mesh: new G.THREE.Mesh(G.paint(G.roundBox(2, 0.8, 0.9, 0.2).translate(0, 0.4, 0), 0xd99a55), G.mat('plastic', { vertexColors: true })), x: -3, y: 0, z: 8, weight: 2, r: 0.9, h: 0.8 }) });
  },
  // a floor that folds up along x = 0 (fold.js with grey boxes for a kit): G.data.F.to(1)
  fold(G) {
    const T = G.THREE, box = (w, h, d, c) => new T.Mesh(G.paint(new T.BoxGeometry(w, h, d).translate(0, h / 2, 0), c), G.mat('matt', { vertexColors: true })), K = { all: [], at: () => null, add(name, o = {}) { const g = name === 'panel' ? new T.BoxGeometry(14, 0.5, 7.9).translate(7, -0.25, 0) : null, h = { x: 0, y: 0, z: 0, yaw: 0, sx: 1, sz: 1, ...o, way: -1, m: new T.Matrix4(), in: [] }; if (g) { const i = new T.InstancedMesh(G.paint(g, (o.x || 0, K.all.length % 3) ? 0xd9b98c : 0xe6cba4), G.mat('matt', { vertexColors: true }), 1); i.frustumCulled = false; G.add(i); h.in.push([i, 0]); } K.all.push(h); return h; } };
    const F = G.data.F = G.data.make({ THREE: T, K, z0: -16, z1: 48, tape: false, ends: false, flaps: false }); for (const i of [1, -1]) G.add(F.group(i));
    G.box({ x: 0, y: -1, z: 16, w: 28, h: 1, d: 64, mesh: false }); const put = (x, y, z, w, h, d, c) => { G.box({ x, y, z, w, h, d, mesh: false }); const m = box(w, h, d, c); m.position.set(x, y, z); F.group(x < 0 ? -1 : 1).add(m); };
    put(6, 0, 8, 2, 1.1, 2, 0x8b5cf6); put(-6, 0, 8, 2, 1.1, 2, 0x3db66b); put(4, 0, 16, 4, 2, 1, 0xe8402c); put(-4, 0, 16, 4, 2, 1, 0x2fb8e8); put(11, 0, 4, 1, 3, 1, 0xffc21f); put(-11, 0, 4, 1, 3, 1, 0xffc21f);
    const ball = (x, z, word, c) => G.item({ id: word, word, x, y: 0, z, mesh: new T.Mesh(G.paint(new T.SphereGeometry(0.32, 16, 12).translate(0, 0.32, 0), c), G.mat('plastic', { vertexColors: true })) });
    Object.assign(G.data, { l: ball(3, 2, 'apple', 0xe8402c), r: ball(-3, 2, 'plum', 0x8b5cf6), heavy: G.item({ id: 'parcel', word: 'parcel', x: 0, y: 0, z: 5, weight: 2, r: 0.9, h: 0.8, mesh: box(1.8, 0.8, 0.9, 0xd99a55) }) }); G.fold(F); G.on('fold', ({ k }) => F.to(k));
  },
};
export default { id: 'grey', name: 'GREY ROOM', room: 'space', sky: ['diner1', { turn: 180, planet: [27, 21] }], area: { x: -20, z: -20, w: 40, d: 60 }, time: 3600, stars: [1, 2, 3], how: PART, powers: {}, at: { a: { x: 2.4, z: -6 }, b: { x: -2.4, z: -6 }, yaw: 0 },
  load: (G) => import('/shared/future/fold.js?v=1').then((m) => { MAKE = m.makeFold; }),
  build(G) { G.data.make = MAKE; G.deep = -6; G.view = { ...G.view, dist: 8, high: 1.8, pitch: 0.24 }; (PARTS[PART] || PARTS.hands)(G); }, update(G, dt) { if (G.data.update) G.data.update(dt); } };
