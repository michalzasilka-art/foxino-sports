// TINY TEAM · level 6, GLUE AND WIND (Coder 1, 23 Dec 2026): the garage. Foxino has the glue: sticky steps on walls, he mends what is broken. Rob is the wind: he blows leaves away, fills the pipe that lifts Foxino, drives the wagon.
// Words: what to do with the machines ("Turn the red wheel."). The way runs along +z and goes up: workbench with leaves, four glue steps, red toolbox with a gate and four machines, wind from the pipe up (Foxino),
// glue from the bottle down (steps for Rob), cabinet with the painted floor, machines and a gate, a ride on the wagon over broken rails, the shelf with a gate and the machine for the lamp.
import { batch, puffs, drops, machines, sections, oneMesh, ease, clamp as cl } from '../things.js?v=1';
import { LOOK, KIND } from '../tones.js?v=1';
const GLUE = '<svg viewBox="0 0 24 24"><path d="M10 2h4v4l3 4v10a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V10l3-4zM19.500 13c1.500 2 2 3 2 4a2 2 0 0 1-4 0c0-1 .5-2 2-4z" fill="currentColor"/></svg>', WIND = '<svg viewBox="0 0 24 24"><path d="M2 9h12a3 3 0 1 0-3-3M2 13h17a3 3 0 1 1-3 3M2 17h8a2.500 2.500 0 1 1-2.500 2.500" fill="none" stroke="currentColor" stroke-width="2.300" stroke-linecap="round"/></svg>';
const H = LOOK.garage, UP = 4, TOP = 9, END = 91.6, GO = 54.5, V = 4.2, K = 2.2;   // heights of the toolbox and of the cabinet, the wagon's last and first place, its speed
const SPOTS = [[3, 0.8], [1.2, 1.6], [-0.6, 2.4], [-2.4, 3.2]], FLOW = [[4.1, 8.2], [2.7, 7.4], [1.3, 6.5], [-0.1, 5.65], [-1.45, 4.85]], GAPS = [62, 72, 82];

// the stars: 6 questions x 100 (40 later) + 300 at the end + 2 for every second left. 1 = the way finished, 2 = most of it right at once, 3 = good and quick
export default {
  id: 'l6', name: 'GLUE AND WIND', room: 'garage', time: 300, stars: [540, 780, 1100], how: 'Build the way up to the shelf. Switch on the lamp!',
  powers: { a: { id: 'glue', name: 'GLUE', icon: GLUE }, b: { id: 'wind', name: 'WIND', icon: WIND } },
  at: { a: { x: 1.2, z: -6.5 }, b: { x: -1.2, z: -6.5 }, yaw: 0 },

  build(G) {
    const D = G.data, T = G.THREE; D.long = G.mode === 'solo' ? 2 : 1; G.deep = -4; G.view.pitch = 0.33; D.on = { a: false, b: false }; D.P = puffs(G, G.E.low ? 60 : 130);
    const B = batch(G), land = (z, d, y0, top, w, color, o = {}) => G.box({ x: 0, y: y0, z, w, h: top - y0, d, color, look: o.look, round: o.round ?? 0.4, name: o.name }), bar = (w, h, d) => new T.BoxGeometry(w, h, d).translate(0, h / 2, 0), glow = (geo, color) => G.add(new T.Mesh(geo, G.mat(KIND.sky, { color })));

    // ----- the ground pieces: workbench, toolbox, cabinet, shelf
    land(0.5, 21, -2, 0, 12, H.bench, { look: KIND.wood, name: 'table' }); land(19.5, 19, -2, UP, 10, H.tool, { look: KIND.box, name: 'toolbox', round: 0.5 }); land(40.5, 23, -2, TOP, 10, H.cab, { look: KIND.wood, round: 0.3 }); land(106, 24, TOP - 1.2, TOP, 12, H.shelf, { look: KIND.wood, name: 'shelf' });
    for (const x of [-4, -1.4, 1.4, 4]) B.geo(G.roundBox(0.12, 0.03, 20, 0.01), H.groove, { x, y: 0, z: 0.5, kind: KIND.wood });
    for (const [z, d, y, c] of [[19.5, 19, UP - 0.9, H.toolLid], [40.5, 23, TOP - 0.7, H.cabLid]]) B.geo(G.roundBox(10.3, 0.35, d + 0.3, 0.12), c, { y, z, kind: KIND.brass });
    for (const x of [-4.6, 4.6]) for (const z of [97, 115]) B.geo(G.roundBox(0.7, 5, 0.7, 0.1), H.shelfLid, { x, y: TOP - 6, z, kind: KIND.wood });

    // ----- three heaps of leaves close the way: Rob blows them away
    { D.heap = []; const n = 34, g = new T.BufferGeometry(), a = 0.34, b = 0.2, q = [[-a, 0, 0], [0, 0.05, b], [a, 0, 0], [0, 0.05, -b], [0, -0.03, 0]], pos = [], tint = new T.Color(); for (const [i, j, k] of [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]) pos.push(...q[i], ...q[j], ...q[k], ...q[k], ...q[j], ...q[i]); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); G.paint(g, 0xffffff);
      for (const x of [3.9, 0, -3.9]) { const m = new T.InstancedMesh(g, G.mat(KIND.leaf, { vertexColors: true, keep: 1 }), n), L = []; for (let i = 0; i < n; i++) { const u = i / n, r = 1.75 * Math.sqrt(1 - u * 0.86), w = i * 2.4; L.push({ x: Math.cos(w) * r, y: 0.1 + 1.95 * u, z: Math.sin(w) * r * 0.55, a: i * 1.7, b: Math.sin(i * 5.1) * 0.9, v: 6 + 5 * Math.abs(Math.sin(i * 3.3)), u: 2 + 4 * Math.abs(Math.cos(i * 7.7)), s: 1.15 + 0.35 * Math.sin(i) }); m.setColorAt(i, tint.set(H.leaf[i % 4])); } m.frustumCulled = false; m.castShadow = true; G.add(m); m.position.set(x, 0, 1.8);
        const s = G.box({ x, y: 0, z: 1.8, w: 3.9, h: 2.6, d: 1.5, mesh: false, cam: false, name: 'leaves' }); D.heap.push({ id: D.heap.length, m, L, X: new T.Object3D(), s, x, y: 1, z: 1.8, r: 1.4, t: 0, gone: 0 }); } }

    // ----- Foxino's steps on the front of the toolbox, and later the glue that runs down the cabinet
    { const drip = (x, y, z, r, h) => new T.SphereGeometry(r, 9, 7).scale(1, h / r, 1).translate(x, y, z), step = oneMesh(G, [G.roundBox(1.72, 0.34, 1.45, 0.15), drip(-0.5, 0.02, -0.6, 0.16, 0.34), drip(0.1, 0, -0.62, 0.13, 0.24), drip(0.55, 0.02, -0.5, 0.17, 0.44)], LOOK.honey);
      const make = (x, y, z) => { const m = new T.Mesh(step, G.mat(KIND.honey, { vertexColors: true })); m.castShadow = m.receiveShadow = true; G.box({ x, y: y - 0.34, z, w: 1.72, h: 0.34, d: 1.45, mesh: m, solid: false, safe: false, name: 'glue' }); m.visible = false; return m; }, ring = (x, y, z) => { const m = glow(new T.TorusGeometry(0.42, 0.07, 6, 22), LOOK.honey); m.position.set(x, y - 0.17, z); return m; };
      D.spot = SPOTS.map(([x, y], i) => ({ id: i, x, y: y - 0.2, z: 9.6, r: 0.6, t: 0, at: 0, m: make(x, y, 9.25), o: ring(x, y, 9.93) })); D.flow = { at: 0, L: FLOW.map(([x, y]) => make(x, y, 28.25)) };
      B.thing('glue', { x: 4.1, y: TOP + 0.85, z: 32.5, size: 0.2, rx: -Math.PI / 2 }); G.box({ x: 4.1, y: TOP, z: 31, w: 1.7, h: 1.7, d: 3.6, mesh: false, cam: false, name: 'glue' }); D.tube = { x: 4.1, y: TOP + 0.6, z: 31, r: 1.2, t: 0 }; }

    // ----- the wind pipe: Rob blows into the funnel, the air comes out of the grate and lifts Foxino
    { const x = 3.3, z = 24.4, y = UP + 1.05, brass = { kind: KIND.brass }; B.geo(new T.LatheGeometry([[0.2, 0], [0.24, 0.5], [0.95, 1.25], [1.02, 1.25], [1.02, 1.18], [0.32, 0.45], [0.3, 0]].map(([a, b]) => new T.Vector2(a, b)), 24).rotateX(-Math.PI / 2), H.brass, { x, y, z, ...brass }); B.geo(new T.CylinderGeometry(0.28, 0.28, 1.2, 14).translate(0, 0.5, 0), H.pipe, { x, y: UP, z: z + 0.1, ...brass }); B.geo(new T.CylinderGeometry(0.45, 0.5, 0.2, 18).translate(0, 0.1, 0), H.brass, { x, y: UP, z: z + 0.1, ...brass }); G.cyl({ x, y: UP, z: z - 0.4, r: 0.8, h: 2, mesh: false, cam: false, name: 'pipe' });
      const c = D.col = { x: -3.1, z: 26.8, r: 1.5, until: -9, open: 0 }; for (let i = 0; i < 4; i++) B.geo(new T.TorusGeometry(0.35 + i * 0.36, 0.06, 5, 20).rotateX(Math.PI / 2), H.brass, { x: c.x, y: UP + 0.05, z: c.z, ...brass }); B.geo(new T.CircleGeometry(1.45, 26).rotateX(-Math.PI / 2), H.dark, { x: c.x, y: UP + 0.02, z: c.z });
      D.dots = []; for (let i = 0; i < 9; i++) { const u = (i + 1) / 10, m = glow(new T.CircleGeometry(0.16, 12).rotateX(-Math.PI / 2), LOOK.arrow); m.position.set(x + (c.x - x) * u, UP + 0.03, z + 0.7 + (c.z - z - 0.7) * u); D.dots.push(m); } D.fun = { x, y: UP + 0.6, z, r: 0.9, t: 0 }; }

    // ----- the word gates and the machines
    D.g1 = G.gate({ x: 0, y: UP, z: 14, near: 4.6, wall: 10, wallColor: H.door1 }); D.g2 = G.gate({ x: 0, y: TOP, z: 48, near: 4.5, wall: 10, wallColor: H.door2 }); D.g3 = G.gate({ x: 0, y: TOP, z: 99.5, near: 5.5, wall: 12, wallColor: H.door3 });
    D.g2.then(() => { G.tell('a', 'Go to the wagon with Rob. The rails are <b>broken</b>: use your <b>glue</b>!', { tag: 'ALL ABOARD' }); G.tell('b', 'Go to the wagon with Foxino. <b>Blow</b> into the sail!', { tag: 'ALL ABOARD' }); });
    D.st = [machines(G, { away: 1, x: 0, y: UP, z: 20.2, near: 5.5, goal: 'OPEN THE PIPE: FIND THE MACHINE', list: [['wheel', 'red'], ['wheel', 'blue'], ['button', 'red'], ['button', 'blue']], done: () => { D.col.open = G.T; G.after(1.7, () => { G.tell('b', '<b>Blow</b> into the pipe. Don\'t stop!', { tag: 'YOU ARE THE WIND' }); G.tell('a', 'Stand on the round thing. The wind takes you <b>up</b>!', { tag: 'ROB IS THE WIND' }); }); } }),
      machines(G, { away: 1, x: 0, y: TOP, z: 42, near: 5.5, goal: 'OPEN THE DOOR: FIND THE MACHINE', list: [['rope', 'yellow'], ['rope', 'green'], ['box', 'green'], ['wheel', 'yellow']], done: () => { D.door.up = G.T; G.after(0.5, () => G.free(D.door.s)); } }),
      machines(G, { x: 0, y: TOP, z: 107, near: 6, goal: 'LIGHT THE LAMP: FIND THE MACHINE', list: [['fan', 'blue'], ['switch', 'red'], ['switch', 'yellow'], ['box', 'red']], done: () => { D.lit = G.T; G.points(300, { x: 0, y: TOP + 3.4, z: 109 }); G.fx.confetti(new T.Vector3(0, TOP + 4, 111), 1.4, 40); G.after(2.8, () => G.win()); } })];
    // a shutter behind the second machines
    { const m = G.add(new T.Mesh(oneMesh(G, Array.from({ length: 6 }, (_, i) => G.roundBox(10, 0.58, 0.24, 0.1).translate(0, i * 0.6, 0)), H.shutter), G.mat(KIND.brass, { vertexColors: true }))); m.position.set(0, TOP, 44.4); m.castShadow = true; for (const s of [-1, 1]) G.box({ x: s * 5.1, y: TOP, z: 44.4, w: 0.5, h: 4.3, d: 0.6, color: H.posts, look: KIND.wood }); G.box({ x: 0, y: TOP + 3.7, z: 44.4, w: 10.7, h: 0.8, d: 0.9, color: H.posts, look: KIND.wood }); D.door = { m, up: 0, s: G.box({ x: 0, y: TOP, z: 44.4, w: 10, h: 6, d: 0.4, mesh: false }) }; }

    // ----- the rails with three broken places
    for (const x of [-1.3, 1.3]) for (const [a, b] of [[52, 61], [63, 71], [73, 81], [83, 94]]) B.geo(bar(0.26, 0.26, b - a), H.rail, { x, y: TOP - 1.36, z: (a + b) / 2, kind: KIND.brass });
    for (let z = 53; z < 94; z += 1.6) if (!GAPS.some((g) => Math.abs(g - z) < 1.2)) B.geo(bar(3.5, 0.16, 0.5), H.sleeper, { y: TOP - 1.5, z, kind: KIND.wood });
    D.gap = GAPS.map((z, i) => { const L = [-1.3, 1.3].map((x) => { const m = G.add(new T.Mesh(G.paint(G.roundBox(0.34, 0.34, 2.3, 0.14), LOOK.honey), G.mat(KIND.honey, { vertexColors: true }))); m.position.set(x, TOP - 1.4, z); m.visible = false; return m; }), o = glow(new T.TorusGeometry(0.9, 0.09, 6, 24).rotateX(Math.PI / 2), LOOK.honey); o.position.set(0, TOP - 1.1, z);
      for (const x of [-1.3, 1.3]) for (const s of [-1, 1]) B.geo(bar(0.24, 0.24, 0.9), H.rail, { x: x + 0.12 * s, y: TOP - 1.62, z: z + s * 0.72, rx: s * 0.5, kind: KIND.brass }); return { id: i, x: 0, y: TOP - 0.6, z, r: 1.2, t: 0, at: 0, L, o }; });
    // ----- the wagon with the sail. Its place is one formula of G.T, so it is the same on both devices: C.z(t). Four walls that nobody sees go with it
    { const deck = G.box({ x: 0, y: TOP - 0.4, z: GO, w: 4.2, h: 0.4, d: 4.6, color: H.car, look: KIND.wood, round: 0.14, safe: false, name: 'wagon' }), M = G.mat(KIND.box, { vertexColors: true }), bits = [-1, 1].map((x) => G.paint(G.roundBox(0.16, 0.36, 4.6, 0.06).translate(x * 2.02, 0.4, 0), H.brass)); deck.userData.keep = true;
      bits.push(G.paint(new T.CylinderGeometry(0.08, 0.1, 4.1, 10).translate(0, 2.4, 2), H.mast), G.paint(new T.CylinderGeometry(0.06, 0.06, 2.8, 8).rotateZ(Math.PI / 2).translate(0, 4.35, 2), H.mast)); const rig = new T.Mesh(oneMesh(G, bits), M); rig.castShadow = true; deck.add(rig);
      const wh = new T.CylinderGeometry(0.5, 0.5, 0.3, 16).rotateZ(Math.PI / 2), wheels = []; for (const x of [-1.3, 1.3]) for (const z of [-1.5, 1.5]) { const w = new T.Mesh(G.paint(wh.clone(), H.wheel), M); w.position.set(x, -0.2, z); deck.add(w); wheels.push(w); }
      const cloth = new T.PlaneGeometry(2.6, 1.7, 8, 5), p = cloth.getAttribute('position'); for (let i = 0; i < p.count; i++) p.setZ(i, 0.45 * (1 - (p.getX(i) / 1.3) ** 2) * (1 - (p.getY(i) / 0.95) ** 2 * 0.6)); cloth.computeVertexNormals();
      const sail = new T.Mesh(G.paint(cloth, H.sail), G.mat(KIND.cloth, { vertexColors: true, side: T.DoubleSide, own: true })); sail.position.set(0, 3.5, 2.05); sail.castShadow = true; deck.add(sail); const sh = new T.Shape(); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 + Math.PI / 2, r = i % 2 ? 0.2 : 0.46; if (i) sh.lineTo(Math.cos(a) * r, Math.sin(a) * r); else sh.moveTo(Math.cos(a) * r, Math.sin(a) * r); } sh.closePath();
      for (const s of [1, -1]) { const st = new T.Mesh(new T.ShapeGeometry(sh), G.mat(KIND.sky, { color: H.star })); st.position.set(0, 0, s > 0 ? 0.47 : 0.4); if (s < 0) st.rotation.y = Math.PI; sail.add(st); }
      const C = D.car = { deck, wheels, sail, z0: GO, v0: 0, V: 0, t0: 0, max: GAPS[0] - 3.4, on: false, sent: -9, puff: 0 }; C.z = (t) => { const u = Math.max(0, t - C.t0); return Math.min(C.max, C.z0 + C.V * u + (C.v0 - C.V) * (1 - Math.exp(-K * u)) / K); }; C.v = (t) => (C.z(t) >= C.max - 1e-3 ? 0 : C.V + (C.v0 - C.V) * Math.exp(-K * Math.max(0, t - C.t0)));
      G.mover(deck, (t) => ({ z: C.z(t) })); C.side = [[-2.25, 0, 0.3, 4.9], [2.25, 0, 0.3, 4.9], [0, 2.45, 4.8, 0.3], [0, -2.45, 4.8, 0.3]].map(([x, dz, w, d]) => { const m = G.box({ x, y: TOP, z: GO + dz, w, h: 5, d, mesh: false, cam: false, safe: false }); G.mover(m, (t) => ({ z: C.z(t) + dz })); return m.solid; }); C.side[3].solid = false; }

    // ----- golden drops
    D.gold = drops(G, [[-4.5, 0.6, -2], [4.5, 0.6, 4.6], [-4.4, 0.6, 7], [3, 1.3, 9.2], [-2.4, 3.7, 9.2], [4.2, UP + 0.6, 12], [-4.2, UP + 0.6, 17], [-3.1, UP + 3.6, 26.8], [1.3, 7, 28.2], [4, TOP + 0.6, 40], [-4.2, TOP + 0.6, 50], ...[[1.4, 57.4], [-1.4, 66.5], [1.4, 69], [-1.4, 76.5], [1.4, 79], [-1.4, 87], [1.4, 89.5]].map(([x, z]) => [x, TOP + 0.7, z]), [4.8, TOP + 0.6, 97], [-4.8, TOP + 0.6, 104]]);

    // ----- the side contest: who paints more of the floor
    { const N = 5, S = 1.5, L = [], m = new T.InstancedMesh(G.paint(new T.PlaneGeometry(S - 0.08, S - 0.08).rotateX(-Math.PI / 2), 0xffffff), G.mat(KIND.dot, { vertexColors: true, keep: 1 }), N * N), X = new T.Object3D(), c = new T.Color(), pale = (i) => H.tile[(i % N + Math.floor(i / N)) % 2], col = { a: H.paintA, b: H.paintB };
      for (let i = 0; i < N * N; i++) { const x = (2 - i % N) * S, z = 33.6 + Math.floor(i / N) * S; X.position.set(x, TOP + 0.02, z); X.updateMatrix(); m.setMatrixAt(i, X.matrix); m.setColorAt(i, c.set(pale(i))); L.push({ x, z, by: null, sent: -9 }); } m.receiveShadow = true; m.userData.noCast = true; m.frustumCulled = false; G.add(m);
      D.duel = G.duel({ x: -3.9, y: TOP, z: 31.2, name: 'PAINT THE FLOOR', how: 'Run! The floor gets your colour.', secs: 20, start() { L.forEach((t, i) => { t.by = null; t.sent = -9; m.setColorAt(i, c.set(pale(i))); }); m.instanceColor.needsUpdate = true; },
        update() { for (const w of ['a', 'b']) { const p = G.P[w]; if (!G.mine(w) || !p.ground) continue; const i = L.findIndex((t) => Math.abs(p.pos.x - t.x) < S / 2 && Math.abs(p.pos.z - t.z) < S / 2); if (i >= 0 && L[i].by !== w && G.T - L[i].sent > 0.4) { L[i].sent = G.T; G.emit('tile', { i, w }); } } } });
      G.on('tile', ({ i, w }) => { const t = L[i]; if (t.by === w || !D.duel.on) return; if (t.by) D.duel.add(t.by, -1); t.by = w; D.duel.add(w); m.setColorAt(i, c.set(col[w])); m.instanceColor.needsUpdate = true; G.sfx.click(); for (let k = 0; k < 4; k++) D.P.add(t.x, TOP + 0.1, t.z, Math.cos(k * 1.6) * 1.6, 1.8, Math.sin(k * 1.6) * 1.6, col[w], 0.09, 0.35, { g: 7 }); }); }

    // ----- what happens on both devices
    G.on('blow', ({ i }) => { const h = D.heap[i]; if (h.gone) return; h.gone = G.T; G.free(h.s); G.sfx.pop(); if (!D.first) { D.first = true; G.tell('b', null); G.say('b', 'You blow the leaves away!', 1400); } });
    G.on('glue', ({ i }) => { const s = D.spot[i]; if (s.at) return; s.at = G.T; s.m.visible = true; s.m.solid.solid = true; s.o.visible = false; G.sfx.pick(); if (D.spot.every((q) => q.at)) { G.tell('a', null); G.say('ab', 'Climb the glue!', 1400); } });
    G.on('col', () => { D.col.until = G.T + (D.long > 1 ? 10 : 1.7); if (!D.col.first) { D.col.first = true; G.tell('b', null); G.say('a', 'Go into the wind!', 1400); G.say('b', "Don't stop!", 1400); } });
    G.on('up', () => { G.tell('a', 'Press the <b>glue</b>. Make steps for Rob!', { tag: 'ROB IS DOWN THERE' }); });
    G.on('flow', () => { if (D.flow.at) return; D.flow.at = G.T; G.tell('a', null); G.tell('b', null); G.say('b', 'Climb the glue!', 1500); G.sfx.star(0); });
    G.on('sail', ({ on, z, v, t }) => { const C = D.car; C.z0 = z; C.v0 = v; C.t0 = t; C.V = on ? V : 0; C.on = on; C.side[3].solid = true; if (!C.first) { C.first = true; G.tell('a', null); G.tell('b', null); } });
    G.on('mend', ({ i }) => { const g = D.gap[i], C = D.car; if (g.at) return; C.z0 = C.z(G.T); C.v0 = 0; C.t0 = G.T; C.max = i < 2 ? GAPS[i + 1] - 3.4 : END; g.at = G.T; g.o.visible = false; for (const m of g.L) m.visible = true; G.sfx.star(0); G.say('ab', ['The rail is good again!', 'Good! Go on!', 'The last one! Go!'][i], 1400); });

    // ----- the garage round it
    for (const s of [-1, 1]) for (const [y, z, d] of [[-3, 40, 130], [17, 60, 90]]) B.geo(G.roundBox(16, 1.2, d, 0.2), H.plank, { x: s * 26, y, z, far: 1, kind: KIND.wood });
    B.thing('paint', { x: 23, y: -1.8, z: 8, color: 'red' }).thing('paint', { x: 27, y: -1.8, z: 22, color: 'blue' }).thing('box', { x: -25, y: -1.8, z: 42 }).thing('battery', { x: 22, y: -1.8, z: 40 }).thing('battery', { x: 27, y: -1.8, z: 45, color: 'red' }).thing('paint', { x: -23, y: -1.8, z: 66, color: 'yellow' }).thing('bulb', { x: 23, y: -1.8, z: 62 }).thing('box', { x: 26, y: -1.8, z: 84 }).thing('cog', { x: -23, y: 4.2, z: 88, rz: Math.PI / 2, size: 1.2 }).thing('paint', { x: 25, y: 18.2, z: 70, color: 'green' }).thing('box', { x: -26, y: 18.2, z: 92 });
    B.thing('hammer', { x: 32.6, y: 34, z: 34, rz: Math.PI / 2, size: 1.3 }).thing('spanner', { x: -32.6, y: 34, z: 40, rz: Math.PI / 2, size: 1.3 }).thing('paintbrush', { x: -32.6, y: 34, z: 74, rz: -Math.PI / 2, size: 1.3 }).thing('ladder', { x: 20, y: -30, z: 122, size: 1.5, rx: 0.12 }).thing('rope', { x: 31, y: 30, z: 84, rz: Math.PI / 2, size: 1.2 });
    for (const [x, y, z, r] of [[-24, 5.9, 16, 1], [-25, 25.9, 60, 1]]) B.geo(new T.TorusGeometry(5.6, 2.1, 9, 26).rotateY(Math.PI / 2).scale(1.1, 1, 1), H.tyre, { x, y, z, size: r }).geo(new T.CylinderGeometry(3.6, 3.6, 2.6, 18).rotateZ(Math.PI / 2), H.rim, { x, y, z, size: r });
    { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.fillStyle = H.wall[0]; g.fillRect(0, 0, 128, 128); g.fillStyle = H.wall[1]; for (const [x, y] of [[32, 32], [96, 32], [32, 96], [96, 96]]) { g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); } const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4;
      const M = G.mat(KIND.peg, { map: t, own: true }), wall = (w, x, z, yaw) => { const q = new T.PlaneGeometry(w, 90), u = q.getAttribute('uv'); for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * w / 8, u.getY(i) * 90 / 8); const m = G.add(new T.Mesh(q, M)); m.position.set(x, 15, z); m.rotation.y = yaw; m.userData.noCast = m.userData.keep = true; }; wall(80, 0, 130, Math.PI); wall(180, 34, 50, -Math.PI / 2); wall(180, -34, 50, Math.PI / 2); }
    B.geo(new T.PlaneGeometry(90, 190).rotateX(-Math.PI / 2), H.floor, { y: -30, z: 45, far: 1 });
    // ----- the lamp on the shelf, a line of small lamps over it, its light
    B.thing('lamp', { x: 0, y: TOP, z: 114.6, size: 0.42, yaw: Math.PI / 2 }); G.cyl({ x: 0, y: TOP, z: 114.6, r: 2.7, h: 0.7, mesh: false });
    { const x = new T.Object3D(), n = 14, m = new T.InstancedMesh(new T.SphereGeometry(0.24, 10, 8), D.bulbs = new T.MeshBasicMaterial({ color: H.dark }), n); for (let i = 0; i < n; i++) { const u = i / (n - 1); x.position.set(5.7 - 11.4 * u, TOP + 6.4 - 1.5 * Math.sin(u * Math.PI * 2) ** 2, 112); x.updateMatrix(); m.setMatrixAt(i, x.matrix); } m.userData.noCast = true; m.frustumCulled = false; G.add(m); for (const s of [-1, 1]) B.geo(new T.CylinderGeometry(0.12, 0.16, 6.6, 10).translate(0, 3.3, 0), H.mast, { x: s * 5.7, y: TOP, z: 112, kind: KIND.wood });
      const g = new T.CylinderGeometry(1, 4.6, 8, 24, 1, true).translate(0, -4, 0), beam = D.beam = G.add(new T.Mesh(g, new T.MeshBasicMaterial({ color: H.light, transparent: true, opacity: 0, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending }))); beam.position.set(0, TOP + 8.6, 110.6); beam.userData.noCast = true; D.warm = new T.Color(H.light); }
    B.done(); D.sec = sections(G, { ahead: (z) => (z < 29 ? 40 : z < 48 ? 52 : 64), behind: 15 });
  },

  start(G) { G.tell('b', 'Hold the power button: you are the <b>wind</b>. Blow the <b>leaves</b> away!', { tag: 'ROB' }); G.tell('a', 'You have <b>glue</b>. Make steps on the red wall!', { tag: 'FOXINO' }); },
  power(G, who, on) { G.data.on[who] = on; G.pose(who, on ? 'hold' : ''); if (on) G.sfx.click(); },
  grab(G, who) { return G.data.st.some((s) => s.grab(who)); },

  update(G, dt) {
    const D = G.data, T = G.T, C = D.car, cz = C.z(T); for (const s of D.st) s.update(dt); D.gold.update(dt);
    // ----- the powers: what is in front of him
    for (const w of ['a', 'b']) {
      const p = G.P[w], mine = G.mine(w); if (!D.on[w] || p.out || p.pull) continue; const fx = Math.sin(p.yaw), fz = Math.cos(p.yaw), aim = (t, far = 3.4, high = 2.8) => { const dx = t.x - p.pos.x, dz = t.z - p.pos.z, d = Math.hypot(dx, dz); return Math.abs(t.y - p.pos.y - 0.5) < high && d - t.r < far && (d < t.r + 0.2 || (dx * fx + dz * fz) / d > 0.55); }, send = (t, n, d, every = 1) => { if (mine && T - (t.sent ?? -9) > every) { t.sent = T; G.emit(n, d); } };
      if (w === 'a') {
        const s = D.spot.find((q) => !q.at && aim(q, 3.6)); if (s) { s.t += dt; if (s.t > 0.4) send(s, 'glue', { i: s.id }); } if (!D.flow.at && aim(D.tube, 2.6)) { D.tube.t += dt; if (D.tube.t > 0.6) send(D.tube, 'flow', {}); }
        const g = D.gap.find((q) => !q.at); if (g && aim(g, 5.5)) { g.t += dt; if (g.t > 0.7) send(g, 'mend', { i: g.id }); }
      } else { for (const h of D.heap) if (!h.gone && aim(h)) { h.t += dt; if (h.t > 0.9) send(h, 'blow', { i: h.id }); } if (D.col.open && aim(D.fun, 2.6)) { D.fun.t += dt; if (D.fun.t > 0.35) send(D.fun, 'col', {}, 0.7); } else D.fun.t = 0; }
    }
    // ----- the wagon: only with both on it. Rob's device decides when the sail is full
    if (G.mine('b')) {
      const p = G.P.b, here = (q) => !q.out && Math.abs(q.pos.x) < 2.3 && Math.abs(q.pos.z - cz) < 2.45 && q.pos.y > TOP - 0.3, blow = D.on.b && here(p) && Math.cos(p.yaw) > 0.2 && cz < END - 0.02, go = blow && here(G.P.a); if (blow && !go && T - (D.told || -9) > 2.5) { D.told = T; G.say('b', 'Wait for Foxino!', 1500); }
      if (go !== C.on && T - C.sent > 0.12) { C.sent = T; C.on = go; G.emit('sail', { on: go, z: cz, v: C.v(T), t: T }); }
    }
    C.side[2].solid = cz < END - 0.05; if (D.gap.some((q) => !q.at) && C.on && cz > C.max - 0.05 && T - (D.told2 || -9) > 3) { D.told2 = T; G.say('a', 'Broken! Use your glue!', 1700); G.say('b', 'Stop! The rail is broken.', 1700); }
    // ----- the wind lifts, the glue runs down, who falls comes back quickly
    if (D.flow.at) D.flow.L.forEach((m, i) => { if (!m.visible && T > D.flow.at + 0.25 + i * 0.3) { m.visible = true; m.solid.solid = true; D['f' + i] = T; } });
    const c = D.col, st = T < c.until; for (const w of ['a', 'b']) {
      const p = G.P[w], z = p.pos.z; if (p.out && cz > GO + 0.3 && p.safe.z > 48 && p.safe.z < 94) p.safe.set(0, TOP + 0.2, cz); if (!G.mine(w)) continue;
      const in_ = st && !p.out && Math.hypot(p.pos.x - c.x, z - c.z) < c.r + 0.2 && p.pos.y < TOP + 2 && p.pos.y > UP - 1; p.lift = in_ ? 2.5 + cl((TOP + 1.1 - p.pos.y) * 2.5, -2, 3.8) : 0;
      if (w === 'a' && !D.up && p.ground && z > 29 && z < 40 && p.pos.y > TOP - 0.2) { D.up = true; if (!D.flow.at) G.emit('up', {}); } if (!p.out && p.pos.y < (z < 10 ? 0 : z < 29 ? UP : TOP) - 3) G.back(w); }
  },

  draw(G, rdt) {
    const D = G.data, T = G.T, P = D.P, dt = rdt, R = Math.random, C = D.car; D.go = (D.go || 0) + dt; D.sec.update(); const tick = D.go > 0.03; if (tick) D.go = 0;
    for (const w of ['a', 'b']) { const p = G.P[w]; if (!D.on[w] || p.out || !tick) continue; const s = Math.sin(p.yaw), c = Math.cos(p.yaw), a = (R() - 0.5) * (w === 'a' ? 0.35 : 0.8), v = 7.5 + 2 * R(), dx = s * Math.cos(a) + c * Math.sin(a), dz = c * Math.cos(a) - s * Math.sin(a), x = p.pos.x + s * 0.55, y = p.pos.y + 0.95, z = p.pos.z + c * 0.55;
      if (w === 'a') P.add(x, y, z, dx * v * 0.8, 1.6 + R(), dz * v * 0.8, LOOK.honey, 0.12, 0.5, { g: 9, grow: 0.8 }); else P.add(x, y + 0.3 * Math.sin(T * 9), z, dx * v, -0.4 + 0.8 * R(), dz * v, LOOK.wind[R() * 3 | 0], 0.08, 0.55, { grow: 2.2, drag: 1 }); }
    for (const h of D.heap) { if (h.gone && T - h.gone > 2) { h.m.visible = false; continue; } const u = h.gone ? T - h.gone : 0, X = h.X, sh = h.gone ? 0 : Math.min(1, h.t) * 0.06; if (!h.gone && !h.t && h.set) continue; h.set = true; h.L.forEach((l, i) => { X.position.set(l.x * (1 + u * 0.8) + sh * Math.sin(T * 30 + i), l.y + l.u * u - 3 * u * u + 0.4 * Math.sin(u * 6 + i) * u, l.z + l.v * u); X.rotation.set(l.b + u * 5, l.a + u * 7, 0.4 * Math.sin(l.a)); X.scale.setScalar(l.s * cl(2 - u, 0, 1)); X.updateMatrix(); h.m.setMatrixAt(i, X.matrix); }); h.m.instanceMatrix.needsUpdate = true; }
    const pop = (m, t) => { const u = cl(t / 0.35, 0, 1), k = ease(u) + 0.18 * Math.sin(u * Math.PI); m.scale.set(0.2 + 0.8 * k, Math.max(0.05, 0.3 + 0.7 * k), 0.2 + 0.8 * k); };
    let next = true; for (const s of D.spot) { if (s.at) pop(s.m, T - s.at); else { s.o.scale.setScalar(next ? 1 + 0.16 * Math.sin(T * 5) : 0.6); next = false; } } if (D.flow.at) D.flow.L.forEach((m, i) => { if (m.visible) pop(m, T - D['f' + i]); });
    for (const g of D.gap) if (g.at) for (const m of g.L) pop(m, T - g.at); else g.o.scale.setScalar(1 + 0.12 * Math.sin(T * 5));
    const c = D.col, st = T < c.until, open = !!c.open; D.dots.forEach((m, i) => { m.visible = open && (st ? true : Math.floor(T * 5) % 9 >= i); m.scale.setScalar(st ? 1 + 0.4 * Math.sin(T * 12 - i) : 1); }); if (st && tick) for (let i = 0; i < 2; i++) { const a = R() * 6.28 + T * 3, r = 0.3 + 1.1 * R(); P.add(c.x + Math.cos(a) * r, UP + 0.1, c.z + Math.sin(a) * r, -Math.sin(a) * 1.5, 6 + R(), Math.cos(a) * 1.5, LOOK.wind[R() * 3 | 0], 0.1, 0.9, { grow: 1.6 }); }
    const d = D.door; if (d.up) { const u = ease((T - d.up) / 1.1); d.m.position.y = TOP + 3.6 * u; d.m.scale.y = Math.max(0.02, 1 - u); if (u >= 1) d.m.visible = false; }
    const v = C.v(T), z = C.z(T); for (const w of C.wheels) w.rotation.x = z / 0.5; C.puff += ((C.on ? 1 : 0.35) - C.puff) * Math.min(1, dt * 5); C.sail.scale.z = C.puff * (1 + (C.on ? 0.12 * Math.sin(T * 14) : 0.1 * Math.sin(T * 2))); if (tick && v > 1 && R() < 0.5) P.add(R() < 0.5 ? 1.3 : -1.3, TOP - 1, z - 2, (R() - 0.5) * 2, 1.4, -2, LOOK.wind[1], 0.07, 0.4, { g: 5 });
    if (D.lit) { const u = ease((T - D.lit - 0.35) / 0.5), f = T - D.lit < 0.9 ? 0.6 + 0.4 * Math.sin(T * 40) : 1; D.beam.material.opacity = 0.42 * u * f; D.bulbs.color.set(H.dark).lerp(D.warm, u); }
    P.update(dt);
  },
};
