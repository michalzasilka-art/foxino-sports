// TINY TEAM · the test room (Coder 2, 23 Dec 2026): every call of G once, so a new level can be copied from here. ?split=1&level=test
const ROPE = '<svg viewBox="0 0 24 24"><path d="M4 19c6 1 3-9 9-8s2 7 7 2V5M17 7l3-3 2 4" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>', SPRING = '<svg viewBox="0 0 24 24"><path d="M5 20h14M6 16l12-2M6 12l12-2M6 8l12-2M8 4h8" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>';
export default {
  id: 'test', name: 'TEST ROOM', room: 'kitchen', time: 180, stars: [150, 300, 450], how: 'Bring the red apple to the green field.',
  powers: { a: { id: 'rope', name: 'ROPE', icon: ROPE }, b: { id: 'spring', name: 'SPRING', icon: SPRING } },
  at: { a: { x: 1.2, z: -6 }, b: { x: -1.2, z: -6 }, yaw: 0 },
  // both devices build the same room: only G.rnd, G.pick, G.shuffle for chance
  build(G) {
    const D = G.data; G.box({ x: 0, y: -1, z: 6, w: 22, h: 1, d: 34, color: 0xe3a466, look: 'wood', round: 0.3 });
    G.box({ x: -6, y: 0, z: -2, w: 2, h: 1.1, d: 2, color: 0x8b5cf6, name: 'box' }); G.box({ x: -6, y: 0, z: 1, w: 2, h: 2.2, d: 2, color: 0xff6b5e, name: 'tower' }); G.cyl({ x: 6, y: 0, z: -1, r: 1.3, h: 3, color: 0x2fb8e8, name: 'cup' }); G.ramp({ x: 7.5, y: 0, z: 4.5, w: 2.4, h: 1.5, d: 4, color: 0xffc928, name: 'ramp' }); G.box({ x: 7.5, y: 0, z: 7.7, w: 2.4, h: 1.5, d: 2.4, color: 0xffc928 });
    G.mover(G.box({ x: -7, y: 0, z: 6, w: 2.4, h: 0.4, d: 2.4, color: 0x3db66b, name: 'lift' }), (t) => ({ y: 1.2 + 1.2 * Math.sin(t * 0.8) }));
    D.gate = G.gate({ x: 0, y: 0, z: 9, wall: 22 }); D.gate.then((first) => { D.opened = first ? 'first' : 'later'; });
    D.apple = G.item({ id: 'apple', word: 'apple', mesh: apple(G), x: 2, y: 0, z: -3 }); D.big = G.item({ id: 'pencil', word: 'pencil', mesh: pencil(G), x: -2, y: 0, z: 2, weight: 2, r: 0.9 });
    G.cyl({ x: 4, y: 0, z: 15, r: 1.6, h: 0.1, color: 0x3db66b, name: 'tray' }); G.zone({ x: 4, y: 0, z: 15, r: 1.6, h: 2, what: 'item' }, (it) => { if (it !== D.apple || D.done) return; D.done = true; G.points(150, it); G.big('WELL DONE!'); G.after(1.5, () => G.win()); });
    D.duel = G.duel({ x: 7, y: 0, z: -7, name: 'JUMP!', how: 'Who jumps more often?', secs: 8, start(d) { d.n = { a: G.P.a.leapt, b: G.P.b.leapt }; }, update(d) { for (const w of ['a', 'b']) if (G.mine(w) && G.P[w].leapt > d.n[w]) { d.n[w] = G.P[w].leapt; G.emit('hop', { w }); } } });
    G.on('hop', ({ w }) => D.duel.add(w)); G.on('spring', ({ w, x, z }) => { if (D.spring) G.remove(D.spring); D.spring = G.cyl({ x, y: 0, z, r: 0.55, h: 0.12, color: 0xff3f78, solid: false }); });
    D.sign = G.only('b', G.add(G.sign({ text: 'Only Rob sees this', w: 3, h: 1 }))); D.sign.position.set(0, 3.9, 8.5); D.sign.rotation.y = Math.PI;   // (a sign looks to +z)
  },
  start(G) { G.tell('a', 'Take the <b>red apple</b>.', { tag: 'ONLY FOR FOXINO' }); G.tell('b', 'Bring it to the <b>green tray</b> behind the doors.', { tag: 'ONLY FOR ROB' }); },
  // power and grab run on both devices. What was meant is decided by the device of the one who pressed, then G.emit
  power(G, who, on) { if (!on || !G.mine(who)) return; if (who === 'b') { const p = G.P.b; G.emit('spring', { w: who, x: p.pos.x + Math.sin(p.yaw), z: p.pos.z + Math.cos(p.yaw) }); } else G.pull('a', { x: G.P.a.pos.x + Math.sin(G.P.a.yaw) * 4, y: G.P.a.pos.y + 1, z: G.P.a.pos.z + Math.cos(G.P.a.yaw) * 4 }); },
  update(G) { const s = G.data.spring; if (s) for (const w of ['a', 'b']) if (G.mine(w) && G.P[w].ground && Math.hypot(G.P[w].pos.x - s.position.x, G.P[w].pos.z - s.position.z) < 0.6) G.launch(w, 3.2); },
};
function apple(G) { const g = new G.THREE.Group(), m = new G.THREE.Mesh(G.paint(new G.THREE.SphereGeometry(0.36, 16, 12).translate(0, 0.36, 0), 0xf0453a), G.mat('shiny', { vertexColors: true })), l = new G.THREE.Mesh(G.paint(new G.THREE.SphereGeometry(0.14, 8, 6).scale(1.5, 0.35, 0.8).translate(0.14, 0.78, 0), 0x3db66b), G.mat('plastic', { vertexColors: true })); g.add(m, l); return g; }
function pencil(G) { const g = new G.THREE.Group(), T = G.THREE, M = G.mat('plastic', { vertexColors: true }), a = new T.CylinderGeometry(0.16, 0.16, 1.5, 6).rotateX(Math.PI / 2), b = new T.CylinderGeometry(0.02, 0.16, 0.3, 6).rotateX(Math.PI / 2); a.translate(0, 0.16, -0.1); b.translate(0, 0.16, 0.8); g.add(new T.Mesh(G.paint(a, 0xffc928), M), new T.Mesh(G.paint(b, 0xf2ce8b), M)); return g; }
