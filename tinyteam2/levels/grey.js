// TINY TEAM 2 · the grey room of the engine (Coder 2, 24 Dec 2026): only boxes, one part for each thing the core can do. ?level=grey&split=1&part=hands | fold | small | flip | ride   (never on fugio.co)
let MAKE = null, FLIP = null;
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
  // hundreds of small things that roll away from feet, down a slope and round a block (scatter.js)
  small(G) {
    G.box({ x: 0, y: -1, z: 8, w: 18, h: 1, d: 34, color: 0xb9c0cc }); G.ramp({ x: 5.5, y: 0, z: 9, w: 4, h: 1.4, d: 6, color: 0x8f98a8 }); G.box({ x: 5.5, y: 0, z: 13.5, w: 4, h: 1.4, d: 3, color: 0x8f98a8 }); G.cyl({ x: -4, y: 0, z: 9, r: 1.2, h: 1.2, color: 0x8f98a8 });
    const S = G.data.S = G.scatter({ shapes: ['ball', 'star'], r: 0.12 }); S.fill({ x: 0, y: 0, z: 4, w: 9, d: 7, n: 170 }); S.fill({ x: 5.5, y: 1.4, z: 13.5, w: 3, d: 2, n: 40 });
  },
  // a floor with two sides (flip.js): VOLT on top, PIX on the underside. Windows, pins that go through, a step only the partner can make, a ring where one goes over to the other side. emit('head', { w: 'b', on: true }) = the other way
  flip(G) {
    const T = G.THREE, D = G.data, m = (w, h, d, c, o = {}) => { const x = new T.Mesh(G.paint(new T.BoxGeometry(w, h, d), c), G.mat(o.look || 'matt', { vertexColors: true })); return x; }, F = D.F = FLIP({ THREE: T, thick: 0.7 }), top = F.group(1); G.fold(F);
    const at = (o, x, y, z, g = top) => { o.position.set(x, y, z); g.add(o); return o; };
    // the floor: mint on top, sand under it, three windows of glass
    const WIN = [6, 18, 30], glass = new T.MeshBasicMaterial({ color: 0xbfe9ff, transparent: true, opacity: 0.16, depthWrite: false }); const slab = (x, z, w, d) => { at(m(w, 0.35, d, 0x8fe0c4), x, -0.175, z); at(m(w, 0.35, d, 0xf0c98c), x, -0.525, z); };
    for (const z of WIN) F.window(0, z, 8, 4);
    let z0 = -12; for (const z of [...WIN, null]) { const z1 = z == null ? 50 : z - 2; slab(0, (z0 + z1) / 2, 14, z1 - z0); if (z != null) { slab(5.5, z, 3, 4); slab(-5.5, z, 3, 4); at(new T.Mesh(new T.BoxGeometry(8, 0.1, 4), glass), 0, -0.35, z); z0 = z + 2; } }
    G.box({ x: 0, y: -1, z: 19, w: 14, h: 1, d: 62, mesh: false }); G.box({ ...F.under(0, 19), y: -1, w: 14, h: 1, d: 62, mesh: false });
    // different things on both sides
    G.box({ x: -4, y: 0, z: 2, w: 1.6, h: 1, d: 1.6, color: 0xe8402c }); G.cyl({ x: 5, y: 0, z: 12, r: 0.8, h: 1.6, color: 0xffc21f }); G.box({ x: 0, y: 0, z: 24, w: 5, h: 0.7, d: 1, color: 0x8b5cf6 }); G.box({ ...F.under(4, 2), w: 1.6, h: 1, d: 1.6, color: 0x2fb8e8 }); G.cyl({ ...F.under(-5, 12), r: 0.8, h: 1.6, color: 0x3db66b }); G.box({ ...F.under(-3, 25), w: 6, h: 1.6, d: 3, color: 0xe8743c });
    const ball = (p, word, c) => G.item({ id: word, word, ...p, mesh: new T.Mesh(G.paint(new T.SphereGeometry(0.32, 16, 12).translate(0, 0.32, 0), c), G.mat('plastic', { vertexColors: true })) }); D.l = ball({ x: 1, y: 0, z: -2 }, 'apple', 0xe8402c); D.r = ball(F.under(1, -2), 'plum', 0x8b5cf6);
    // pins: who stands on one presses it through the floor, on the other side it is a step
    D.pins = [[3, 12, 0], [-3, 21.5, 0], [2, 36, 1]].map(([x, z, k], i) => { const p = { x, z, k, to: k, i }; for (const s of [1, -1]) { const q = s > 0 ? { x, z } : F.under(x, z), o = G.cyl({ x: q.x, y: -1.1, z: q.z, r: 0.75, h: 1.1, color: 0x1fd6c1 }); G.mover(o, () => ({ y: -1.1 + 0.55 * (s > 0 ? 1 - p.k : p.k) })); G.zone({ x: q.x, z: q.z, y: 0.2, r: 0.6, h: 1 }, () => { p.to = s > 0 ? 1 : 0; }); } return p; });
    D.update = (dt) => { for (const p of D.pins) p.k += Math.max(-dt * 1.4, Math.min(dt * 1.4, p.to - p.k)); };
    // the ring: over to the other side
    for (const s of [1, -1]) { const q = s > 0 ? { x: 0, z: 42 } : F.under(0, 42), r = new T.Mesh(G.paint(new T.TorusGeometry(1.5, 0.16, 10, 36), 0xffc21f), G.mat('glow', { vertexColors: true })); r.position.set(q.x, 1.5, q.z); F.group(s).add(r); G.zone({ ...q, y: 0, w: 2.4, d: 0.8, h: 3 }, (w) => { if (G.mine(w)) G.emit('over', { w }); }); }
    G.on('over', ({ w }) => { const p = G.P[w].pos, un = F.side(p) < 0, x = un ? F.apart - p.x : p.x; G.put(w, un ? { x, y: 0.05, z: 44.5, turn: true } : { ...F.under(x, 44.5, 0.05), turn: true }); }); G.on('head', ({ w, on }) => G.headdown(w, on));
    // a city under each: the other one hangs over his head
    for (let i = 0; i < 34; i++) { const a = i * 2.4, r = 16 + (i * 7) % 40, h = 10 + (i * 5) % 14, c = [0x7f9dff, 0xb98cf0, 0xf5a65b, 0x5fc7b8][i % 4]; for (const s of [1, -1]) { const t = m(5 + i % 3, h, 5 + i % 2, c); t.userData.noCast = true; t.castShadow = false; at(t, Math.sin(a + (s > 0 ? 0 : 1)) * r, -34 + h / 2, 19 + Math.cos(a + (s > 0 ? 0 : 1)) * r, F.group(s)); if (s < 0) t.position.x = F.apart - t.position.x; } }
  },
  // a moving ground: a whale that breathes and swims in curves, with a box, a ball, a parcel and a zone on his back; a boat both steer (share); a quiet island
  ride(G) {
    const T = G.THREE, m = (g, c) => new T.Mesh(G.paint(g, c), G.mat('plastic', { vertexColors: true })), D = G.data, A = 4, H = 3.6, L = 13, round = (x, z) => H * (Math.sqrt(Math.max(0.05, 1 - (x / A) ** 2 - (z / L) ** 2)) - 1), q = new URLSearchParams(location.search), v = +(q.get('v') || 3), way = +(q.get('r') || 26);
    G.box({ x: 0, y: -1, z: 0, w: 14, h: 1, d: 14, color: 0xb9c0cc }); for (let i = 0; i < 40; i++) { const a = i * 0.7, r = i % 2 ? 15 : 38, p = m(new T.BoxGeometry(1.4, 5, 1.4), [0xe8a13c, 0x3db66b, 0xb98cf0][i % 3]); p.position.set(Math.sin(a) * r, -3, Math.cos(a) * r); G.add(p); }
    const whale = D.whale = new T.Group(), body = m(new T.SphereGeometry(1, 40, 26).scale(A, H, L), 0x3c63dc); whale.add(body); for (const x of [-1.15, 1.15]) { const h = m(new T.TorusGeometry(0.3, 0.07, 8, 18), 0x1fd6c1); h.position.set(x, H + round(x, 5) + 0.25, 5); whale.add(h); }
    const crate = m(new T.BoxGeometry(1, 0.8, 1).translate(0, 0.4, 0), 0x8b5cf6); crate.position.set(1.2, H + round(1.2, -4), -4); whale.add(crate);
    D.W = G.ride(whale, { w: 5.4, d: 14, y: H, top: round, move(t) { const a = t * v / way, s = 0.12 * Math.sin(t * 1.9); whale.position.set(Math.sin(a) * way, 0.5 * Math.sin(t * 0.7), Math.cos(a) * way); whale.rotation.set(0.05 * Math.sin(t * 0.8), a + Math.PI / 2 + 0.25 * Math.sin(t * 0.6), 0.05 * Math.sin(t * 1.1), 'YXZ'); body.scale.y = 1; whale.scale.set(1, 1 + 0.35 * s, 1); } }); D.W.box({ x: 1.2, z: -4, w: 1, h: 0.8, d: 1 });
    D.ball = G.item({ id: 'pearl', word: 'pearl', on: D.W, x: -1, y: 0.1, z: 2, mesh: m(new T.SphereGeometry(0.32, 16, 12).translate(0, 0.32, 0), 0xffe9c8) }); D.heavy = G.item({ id: 'parcel', word: 'parcel', on: D.W, x: 0, y: 0.1, z: -1.5, weight: 2, r: 0.9, h: 0.8, mesh: m(new T.BoxGeometry(1.8, 0.8, 0.9).translate(0, 0.4, 0), 0xd99a55) });
    D.seen = []; G.zone({ on: D.W, x: 0, y: -0.5, z: 5, w: 3, d: 1.6 }, (w) => D.seen.push(w));
    const boat = D.boat = new T.Group(); { const b = m(new T.BoxGeometry(3.5, 1, 5).translate(0, 0.5, 0), 0xe8402c), k = m(new T.BoxGeometry(1, 0.5, 0.6).translate(0, 1.25, 2), 0xffc21f); boat.add(b, k); } boat.position.set(0, -0.6, 11); let sp = 0;
    D.B = G.ride(boat, { w: 3.5, d: 5, y: 1, share: true, move(t, dt) { sp += ((G.P.a.held ? G.stick('a').y * 4 : 0) - sp) * Math.min(1, dt * 2); boat.rotation.y -= (G.P.b.held ? G.stick('b').x : 0) * 0.8 * dt; boat.position.x += Math.sin(boat.rotation.y) * sp * dt; boat.position.z += Math.cos(boat.rotation.y) * sp * dt; boat.position.y = -0.6 + 0.06 * Math.sin(t * 1.6); } });
    G.on('sit', ({ on }) => { for (const w of ['a', 'b']) { G.P[w].held = on; G.speed(w, on ? 0 : 1); if (on && G.mine(w)) G.put(w, { on: D.B, x: w === 'a' ? 0.7 : -0.7, z: 0, y: 0.05 }, 0); } });
    G.on('whale', () => { for (const w of ['a', 'b']) if (G.mine(w)) G.put(w, { on: D.W, x: w === 'a' ? 1 : -1, z: 1, y: 0.05 }, 0); });
  },
};
export default { id: 'grey', name: 'GREY ROOM', room: 'space', sky: ['diner1', { turn: 180, planet: [27, 21] }], area: { x: -20, z: -20, w: 40, d: 60 }, time: 3600, stars: [1, 2, 3], how: PART, powers: {}, at: PART === 'flip' ? { a: { x: 2, z: -6 }, b: { x: 198, z: -6 }, yaw: 0 } : { a: { x: 2.4, z: -6 }, b: { x: -2.4, z: -6 }, yaw: 0 },
  load: (G) => Promise.all([import('/shared/future/fold.js?v=1').then((m) => { MAKE = m.makeFold; }), import('/shared/future/flip.js?v=1').then((m) => { FLIP = m.makeFlip; })]),
  build(G) { G.data.make = MAKE; G.deep = -6; G.view = { ...G.view, dist: 8, high: 1.8, pitch: 0.24 }; (PARTS[PART] || PARTS.hands)(G); }, update(G, dt) { if (G.data.update) G.data.update(dt); } };
