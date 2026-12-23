// TINY TEAM · level 7, PAPER PLANE (Coder 1, 23 Dec 2026): the garden. Both sit on one paper plane: Foxino steers left and right, Rob steers up and down. The power button of both = slowly.
// Words: a hedge closes the way, it has three round windows with a word over each. One reads the sentence, the other one sees the words, and only together they get through the right window. A wrong one is a net: back a little, that window closes.
// The way runs along +z: garden table with a word gate, flight (drops, big flowers, hedge, wind from the side, hedge), a stone wall to land on (contest, word gate, the second plane), flight (paper birds, wind from below, hedges), the little house.
// Where the plane is: z = one formula of G.T, changed only by events, so it is the same on both devices. x belongs to Foxino's device, y to Rob's: each one works out his own and reads the other one from the partner's place.
import { batch, puffs, drops, sections, oneMesh, ease, clamp as cl } from '../things.js?v=3';
import { ring, rng } from '../words.js?v=2';
import { part } from '../parts.js?v=2';
import { WHO } from '../ui.js?v=3';
import { LOOK, KIND } from '../tones.js?v=2';
const SLOW = '<svg viewBox="0 0 24 24"><path d="M4 11a8 7 0 0 1 16 0c-1.500-1.300-3-1.300-4 0-1.200-1.300-2.800-1.300-4 0-1.200-1.300-2.800-1.300-4 0-1-1.300-2.500-1.300-4 0zM5 12l6 8M19 12l-6 8M12 12v8" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const H = LOOK.garden, SIZE = 0.45, SEAT = { a: 0.75, b: -1.05 }, SIT = 1.42, WIN = 3, GAPX = 7.4, XX = 9.4, YY = [2.4, 11.4], ASK = 64;
// the flights: from the deck where the plane waits (z, y) to the place where it lands (z, y); the hedges with the heights of their windows, left to right
const LEGS = [{ z: 5.4, y: 6, to: 181.5, ty: 7, hedges: [[78, [6.4, 9.4, 5.4]], [150, [9.6, 5.6, 7.6]]] }, { z: 202, y: 7, to: 369, ty: 9, hedges: [[268, [5.4, 7.6, 9.6]], [340, [8.8, 5.2, 9.4]]] }];
// big flowers in the way [x, z, height of the head], paper birds [z, y, how fast, start], wind [from z, to z, x, y]
const HEADS = [[6.2, 34, 7.4], [-5.6, 47, 9.6], [-7.6, 60, 5.6], [3.4, 93, 9.8], [-6.4, 128, 7], [6.6, 234, 8.6], [-6.8, 252, 6.2], [7.4, 322, 7.6]], BIRDS = [[222, 8.4, 0.8, 0], [244, 5.6, -0.9, 2], [287, 9.4, 0.75, 4], [318, 6, -0.85, 1]], WIND = [[104, 126, 4.4, 0], [296, 314, 0, 4]];

// the stars: 6 questions x 100 (40 later) + 300 at the end + 2 for every second left. 1 = the way finished, 2 = most of it right at once, 3 = good and quick
export default {
  id: 'l7', name: 'PAPER PLANE', room: 'garden', time: 300, stars: [540, 780, 1100], how: 'Fly together: Foxino left and right, Rob up and down. Find the right window!',
  powers: { a: { id: 'slow', name: 'SLOW', icon: SLOW }, b: { id: 'slow', name: 'SLOW', icon: SLOW } },
  at: { a: { x: 1.2, y: 6, z: -8 }, b: { x: -1.2, y: 6, z: -8 }, yaw: 0 },

  build(G) {
    const D = G.data, T = G.THREE; G.deep = -4; D.on = { a: false, b: false }; D.P = puffs(G, G.E.low ? 50 : 120); D.V = G.mode === 'solo' ? 5 : 6.2; const V = D.V;
    const B = batch(G), bar = (w, h, d) => new T.BoxGeometry(w, h, d).translate(0, h / 2, 0), land = (z, d, top, w, h, color, look, name) => G.box({ x: 0, y: top - h, z, w, h, d, color, look, round: 0.3, name });

    // ----- the three places to stand on: garden table, stone wall, the deck before the little house
    land(-1.5, 20, 6, 11, 0.8, H.table, KIND.wood, 'table'); for (const x of [-3.3, -1.1, 1.1, 3.3]) B.geo(bar(0.12, 0.03, 19.4), H.groove, { x, y: 6, z: -1.5, kind: KIND.wood }); for (const x of [-4.6, 4.6]) for (const z of [-10, 7]) B.geo(bar(0.9, 5.4, 0.9), H.wood, { x, z, kind: KIND.wood });
    land(191.5, 29, 7, 12, 7, H.wall, KIND.wood, 'wall'); B.geo(G.roundBox(12.5, 0.3, 29.4, 0.12), H.wallTop, { y: 6.72, z: 191.5 }); for (let i = 0; i < 9; i++) B.geo(bar(12.2, 0.12, 0.2), H.off, { y: 0.9 + (i % 3) * 2, z: 176.9 + Math.floor(i / 3) * 14.6 });
    land(376, 22, 9, 13, 0.9, H.deck, KIND.wood, 'house'); for (const x of [-4.4, -1.5, 1.5, 4.4]) B.geo(bar(0.12, 0.03, 21.4), H.groove, { x, y: 9, z: 376, kind: KIND.wood }); for (const x of [-5, 5]) for (const z of [367, 385]) B.geo(bar(1, 8.2, 1), H.wood, { x, z, kind: KIND.wood });
    // no way back over the edge (low walls that nobody sees at the sides and behind)
    for (const [z, d, y, w] of [[-1.5, 20, 6, 11], [191.5, 29, 7, 12], [376, 22, 9, 13]]) for (const s of [-1, 1]) G.box({ x: s * (w / 2 + 0.1), y, z, w: 0.2, h: 6, d, mesh: false }); for (const [z, y] of [[-11.6, 6], [387, 9]]) G.box({ x: 0, y, z, w: 13, h: 6, d: 0.2, mesh: false });
    D.g1 = G.gate({ x: 0, y: 6, z: -1.5, near: 5.5, wall: 11, wallColor: H.door1 }); D.g2 = G.gate({ x: 0, y: 7, z: 194.5, near: 4.5, wall: 12, wallColor: H.door2 });
    const go = () => { G.tell('a', 'Sit on the <b>paper plane</b> with Rob. You steer <b>left</b> and <b>right</b>!', { tag: 'ALL ABOARD' }); G.tell('b', 'Sit on the <b>paper plane</b> with Foxino. You steer <b>up</b> and <b>down</b>!', { tag: 'ALL ABOARD' }); }; D.g1.then(go); D.g2.then(go);

    // ----- the planes (one for each flight)
    D.plane = LEGS.map((l, i) => { const g = new T.Group(), m = part('paperplane', { size: SIZE, lite: 1 }); m.rotation.y = -Math.PI / 2; g.rotation.order = 'YXZ'; g.add(m); G.shade(m, [{ t: 'box', w: 5.6, h: 0.2, d: 2.4, x: -0.4, y: 1.35 }]); G.add(g); g.position.set(0, l.y, l.z); g.userData.keep = true; g.userData.i = i; return g; });
    D.fly = null; D.x = 0; D.y = 6; D.vx = D.vy = 0; const F = D.F = { z0: LEGS[0].z, v0: 0, V: 0, K: 1.6, t0: 0 }; F.z = (t) => { const u = Math.max(0, t - F.t0); return F.z0 + F.V * u + (F.v0 - F.V) * (1 - Math.exp(-F.K * u)) / F.K; }; F.v = (t) => F.V + (F.v0 - F.V) * Math.exp(-F.K * Math.max(0, t - F.t0));

    // ----- the hedges: a green wall with three round windows, a coloured ring round each, over it the word (one player sees it) or ? (the other one)
    D.hedge = []; const bush = (ys) => { const s = new T.Shape(), n = 9, w = 32, r = w / n / 2; s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, 14); for (let i = 0; i < n; i++) s.absarc(w / 2 - r - i * 2 * r, 14, r, 0, Math.PI, false); s.lineTo(-w / 2, 0); ys.forEach((y, i) => { const h = new T.Path(); h.absarc((1 - i) * GAPX, y, WIN, 0, Math.PI * 2, true); s.holes.push(h); }); return new T.ExtrudeGeometry(s, { depth: 1.3, bevelEnabled: false, curveSegments: 11 }).translate(0, 0, -0.65); };
    LEGS.forEach((l, leg) => l.hedges.forEach(([z, ys], k) => {
      const g = new T.Group(), M = G.mat(KIND.leaf, { vertexColors: true }), wall = new T.Mesh(G.paint(bush(ys), H.hedge), M); g.add(wall); const W = ys.map((y, i) => { const x = (1 - i) * GAPX, f = new T.Mesh(new T.TorusGeometry(WIN + 0.12, 0.24, 7, 26), G.mat(KIND.button, { color: H.frame[i] })), a = G.sign({ w: 2.3, h: 0.82 }), q = G.sign({ w: 1, h: 0.82, text: '?', back: null, color: '#fff3da' }), shut = new T.Mesh(G.paint(new T.CylinderGeometry(WIN, WIN, 0.7, 18).rotateX(Math.PI / 2), H.shut), M); f.position.set(x, y, -0.7); shut.position.set(x, y, 0); shut.visible = false; for (const s of [a, q]) { s.scale.setScalar(2.15); s.position.set(x, y + WIN + 1.2, -0.95); s.rotation.y = Math.PI; g.add(s); } g.add(f, shut); return { i, x, y, f, a, q, shut, no: 0 }; });
      g.position.z = z; G.add(g); g.updateMatrixWorld(true); G.veil(g); g.traverse((m) => { m.userData.noCast = true; }); D.hedge.push({ id: D.hedge.length, leg, z, g, W, state: 'idle', q: null, reader: 'a', tries: 0, last: k === l.hedges.length - 1 }); }));
    const see = (h) => { const ask = h.state === 'ask', d = G.other(h.reader); for (const w of h.W) { w.a.visible = ask; G.only(d, w.a); w.q.visible = h.state !== 'open'; G.only(ask ? h.reader : null, w.q); } }; D.hedge.forEach(see);
    const cards = (h) => { if (!h || h.state !== 'ask') { for (const w of ['a', 'b']) G.card(w, 'gate', null); return; } const r = h.reader, d = G.other(r), X = h.q, hint = window.FSQ ? window.FSQ.hints : (t) => t; G.card(r, 'gate', `${hint(X.before)}<u></u>${hint(X.after)}`, `READ IT TO ${WHO[d].toUpperCase()}`); G.card(d, 'gate', `<div class="ways">${X.words.map((x, i) => `<span style="background:${H.css[i]}${h.W[i].shut.visible ? ';opacity:.25' : ''}">${String(x.text).replace(/</g, '&lt;')}</span>`).join('')}</div>`, `LISTEN TO ${WHO[r].toUpperCase()}: WHICH WINDOW?`); };

    // ----- golden drops: bows in the air, so both must steer
    const bow = (z, n, x0, x1, y0, y1) => Array.from({ length: n }, (_, i) => { const u = i / (n - 1); return [x0 + (x1 - x0) * ease(u), y0 + (y1 - y0) * Math.sin(u * Math.PI), z + i * 3.4]; });
    D.gold = drops(G, [...bow(18, 5, 0, 5, 7, 9.6), ...bow(39, 5, 5, -3, 7, 5), ...bow(88, 4, 0, -5, 6, 8), ...bow(106, 5, 4, -4, 7.4, 9.6), ...bow(159, 3, 2, 0, 7.6, 8.6), ...bow(212, 4, 0, 5, 8, 10), ...bow(230, 5, 3, -5, 6, 9), ...bow(276, 4, 5, 0, 7, 9.4), ...bow(299, 5, 0, 4, 5, 10), ...bow(349, 3, 3, 0, 8, 9.6)], { r: 1.9, size: 1.7, see: 75 });

    // ----- the garden: lawn, big flowers, trees, a fence, stones, mushrooms
    B.geo(new T.PlaneGeometry(230, 620).rotateX(-Math.PI / 2), H.lawn, { z: 190, far: 1 });
    { const R = rng(77), blade = () => { const g = new T.BufferGeometry(), p = []; for (let i = 0; i < 5; i++) { const a = R() * 6.28, r = 0.6 * R(), h = 1.6 + 2.6 * R(), x = Math.cos(a) * r, z = Math.sin(a) * r, l = 0.5 - R(), k = 0.5 - R(); p.push(x - 0.16, 0, z, x + 0.16, 0, z, x + l, h, z + k, x + 0.16, 0, z, x - 0.16, 0, z, x + l, h, z + k); } g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g; }; for (let i = 0; i < 150; i++) { const s = R() < 0.5 ? -1 : 1; B.geo(blade(), H.blade[R.int(3)], { x: s * (2 + 26 * R()), z: 12 + 360 * R(), kind: KIND.leaf }); }
      const bloom = (x, z, y, s, c, lean = 0) => { const o = { x, z, kind: KIND.cloth }; B.geo(new T.CylinderGeometry(0.16 * s, 0.24 * s, y, 6, 1, true).translate(0, y / 2, 0), H.stem, o); for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; B.geo(new T.SphereGeometry(0.72 * s, 7, 5).scale(0.8, 1.15, 0.36).rotateZ(-a).translate(Math.sin(a) * 1.15 * s, y + Math.cos(a) * 1.15 * s, lean), c, o); } B.geo(new T.SphereGeometry(0.68 * s, 9, 6).scale(1, 1, 0.55).translate(0, y, lean - 0.16 * s), H.heart, o); };
      HEADS.forEach(([x, z, y], i) => bloom(x, z, y, 1.15, H.petal[i % 5])); for (let i = 0; i < 26; i++) { const s = i % 2 ? -1 : 1; bloom(s * (14 + 11 * R()), 18 + i * 13.6, 7 + 7 * R(), 1.5 + 0.8 * R(), H.petal[R.int(5)]); }
      for (let i = 0; i < 12; i++) { const s = i % 2 ? -1 : 1; B.thing('tree', { x: s * (37 + 8 * R()), z: 20 + i * 32, size: 1.5 + 0.6 * R(), yaw: R() * 6 }); } for (let i = 0; i < 10; i++) { const s = i % 2 ? 1 : -1; B.thing(i % 3 ? 'mushroom' : 'stone', { x: s * (9 + 6 * R()), z: 40 + i * 33, size: 0.5 + 0.3 * R(), yaw: R() * 6 }); }
      for (let i = 0; i < 96; i++) for (const s of [-1, 1]) if (i % 24 !== 11) B.geo(bar(0.5, 19 + (i % 2), 3.6), H.fence[i % 2], { x: s * 56, z: -10 + i * 4.4, kind: KIND.wood }); for (const s of [-1, 1]) for (const y of [5, 14]) B.geo(bar(0.4, 1.2, 420), H.fence[1], { x: s * 56.4, y, z: 200, far: 1, kind: KIND.wood }); }
    B.thing('wateringcan', { x: -21, z: 104, size: 0.8, yaw: 0.5 }).thing('pot', { x: 21, z: 178, size: 0.55 }).thing('pot', { x: -16, z: -16, size: 0.5 }).thing('house', { x: 0, y: 9, z: 383.5, size: 0.62, yaw: Math.PI }).thing('mushroom', { x: 0, z: 305, size: 0.42, color: 'orange' }); G.box({ x: 0, y: 9, z: 383.5, w: 8, h: 8, d: 6.4, mesh: false, cam: true });
    B.thing('house', { x: 18, z: 470, size: 4.4, yaw: Math.PI, far: 1 });

    // ----- paper birds that fly across
    D.bird = BIRDS.map(([z, y, s, p], i) => { const g = part('paperbird', { size: 0.26, lite: 1, color: ['blue', 'pink', 'green', 'orange'][i] }); G.shade(g, []); G.add(g); g.userData.keep = true; return { g, z, y, s, p, r: 1.7, sx: 0, m: g.userData.move, at: (t) => ({ x: 9.5 * Math.sin(t * s + p), y: y + 0.8 * Math.sin(t * 1.3 + p), d: Math.cos(t * s + p) * s }) }; }); D.hit = { a: -9, b: -9 };

    // ----- lamps over the deck at the end: they go on when both are there
    { const x = new T.Object3D(), n = 12, m = new T.InstancedMesh(new T.SphereGeometry(0.26, 9, 7), D.bulbs = new T.MeshBasicMaterial({ color: H.off }), n); for (let i = 0; i < n; i++) { const u = i / (n - 1); x.position.set(6 - 12 * u, 15.6 - 1.4 * Math.sin(u * Math.PI * 2) ** 2, 377.5); x.updateMatrix(); m.setMatrixAt(i, x.matrix); } m.userData.noCast = true; m.frustumCulled = false; G.add(m); for (const s of [-1, 1]) B.geo(new T.CylinderGeometry(0.12, 0.16, 6.8, 8).translate(0, 3.4, 0), H.wood, { x: s * 6, y: 9, z: 377.5, kind: KIND.wood }); D.warm = new T.Color(H.light); }

    // ----- the side contest on the wall: who catches more lights
    { const n = 7, L = Array.from({ length: n }, () => ({ x: 0, z: 0, no: 0, sent: -9, on: 0 })), m = new T.InstancedMesh(new T.SphereGeometry(0.26, 9, 7), G.mat(KIND.sky, { color: H.bug, keep: 1 }), n), X = new T.Object3D(); m.frustumCulled = false; m.count = 0; m.userData.noCast = true; G.add(m); D.bugs = { L, m, X }; const place = (l, seed) => { const R = rng(seed); l.x = -4.6 + 9.2 * R(); l.z = 185.5 + 6 * R(); };
      D.duel = G.duel({ x: -4, y: 7, z: 184.4, name: 'CATCH THE LIGHTS', how: 'Touch a light to catch it!', secs: 20, start() { L.forEach((l, i) => { l.no = 0; l.on = G.T; place(l, 31 + i * 7); }); m.count = n; }, end() { m.count = 0; }, update() { for (const w of ['a', 'b']) { const p = G.P[w].pos; if (G.mine(w)) L.forEach((l, i) => { if (G.T - l.sent > 0.5 && G.T - l.on > 0.25 && Math.hypot(p.x - l.x, p.z - l.z) < 0.75) { l.sent = G.T; G.emit('bug', { i, w, no: l.no }); } }); } } });
      G.on('bug', ({ i, w, no }) => { const l = L[i]; if (l.no !== no || !D.duel.on) return; l.no++; l.on = G.T; D.duel.add(w); G.sfx.pick(); for (let k = 0; k < 6; k++) D.P.add(l.x, 8, l.z, Math.cos(k) * 2, 1.5, Math.sin(k) * 2, H.bug, 0.1, 0.4, { g: 4 }); place(l, 31 + i * 7 + l.no * 101); }); }

    // ----- what happens on both devices
    G.on('board', ({ leg, t }) => { if (D.fly) return; D.fly = { leg, mode: 'board', t }; const l = LEGS[leg]; D.x = 0; D.y = l.y; D.vx = D.vy = 0; Object.assign(F, { z0: l.z, v0: 0, V: 0, t0: t }); for (const w of ['a', 'b']) { G.speed(w, 0); G.pose(w, 'sit'); G.pull(w, { x: 0, y: l.y + SIT, z: l.z + SEAT[w] }, { speed: 6 }); } G.tell('a', null); G.tell('b', null); });
    G.on('off', ({ t }) => { const f = D.fly; if (!f) return; f.mode = 'fly'; f.off = t; Object.assign(F, { z0: LEGS[f.leg].z, v0: 0, V, K: 0.9, t0: t }); G.view.dist = 9.4; G.view.high = 1.9; G.view.pitch = 0.24; if (!f.leg) { G.say('a', 'You steer LEFT and RIGHT!', 2200); G.say('b', 'You steer UP and DOWN!', 2200); } G.sfx.star(0); });
    G.on('slow', ({ on, z, v, t }) => { if (!D.fly || D.fly.mode !== 'fly') return; D.fly.slow = on; Object.assign(F, { z0: z, v0: v, V: on ? 1.6 : V, K: 1.8, t0: t }); });
    G.on('land', ({ x, y, z, t }) => { const f = D.fly; if (!f || f.mode === 'land') return; Object.assign(f, { mode: 'land', t, x, y, z }); });
    G.on('ask', ({ i, q, r }) => { const h = D.hedge[i]; if (h.state !== 'idle') return; h.state = 'ask'; h.q = q; h.reader = r; h.W.forEach((w, k) => w.a.say(q.words[k].text)); see(h); cards(h); G.quiet = true; G.sfx.pop(); });
    G.on('pass', ({ i, k, z, t }) => { const h = D.hedge[i], w = h.W[k]; if (h.state !== 'ask') return; const at = { x: w ? w.x : D.x, y: w ? w.y : D.y, z: h.z };
      if (w && k === h.q.correct) { h.state = 'open'; h.at = t; G._answer(h.q, true, h.reader); G.points(h.tries ? 40 : 100, at); G.sfx.star(1); G.fx.confetti(new T.Vector3(at.x, at.y + 1.4, at.z + 2), 0.9, 22); for (const p of ['a', 'b']) G.say(p, `${h.q.right || h.q.words[k].text}!`, 1300); see(h); cards(null); G.quiet = false; return; }
      Object.assign(F, { z0: z, v0: -12, V, K: 0.45, t0: t }); D.fly.slow = false; D.fly.back = t; G.sfx.aww(); if (w) { h.tries++; if (h.tries === 1) G._answer(h.q, false, h.reader); w.shut.visible = true; w.no = 1; G.lose(5, at); for (const p of ['a', 'b']) G.say(p, `No, not "${h.q.words[k].text}".`, 1700); cards(h); } else for (const p of ['a', 'b']) G.say(p, 'Fly through a window!', 1700); });
    G.on('home', () => { D.lit = G.T; G.points(300, { x: 0, y: 12, z: 378 }); G.fx.confetti(new T.Vector3(0, 14, 377), 1.5, 44); G.big('HOME!', 'You can fly!'); G.after(2.8, () => G.win()); });
    B.done(); D.sec = sections(G, { ahead: 84, behind: 14 });
  },

  start(G) { G.tell('a', null); G.tell('b', null); },
  power(G, who, on) { G.data.on[who] = on; },

  update(G, dt) {
    const D = G.data, T = G.T, F = D.F, f = D.fly, P = G.P; D.gold.update(dt);
    if (!f) {   // on foot: both at the plane = all aboard. Who falls comes back
      const i = D.leg || 0, l = LEGS[i], free = i ? D.g2.open : D.g1.open; if (l && free && G.host && !D.sent && !D.duel.on && ['a', 'b'].every((w) => !P[w].out && Math.abs(P[w].pos.x) < 3 && Math.abs(P[w].pos.z - l.z) < 3 && P[w].pos.y > l.y - 0.4)) { D.sent = true; G.emit('board', { leg: i, t: T }); }
      for (const w of ['a', 'b']) if (G.mine(w) && !P[w].out && P[w].pos.y < (P[w].pos.z < 100 ? 6 : P[w].pos.z < 300 ? 7 : 9) - 2.5) G.back(w); return;
    }
    const L = LEGS[f.leg], pl = D.plane[f.leg]; if (f.mode === 'board') { if (G.host && !f.sent && T - f.t > 1.1) { f.sent = true; G.emit('off', { t: T }); } }
    let z = F.z(T); const k = D.V / 6.2;
    if (f.mode === 'fly') {
      // ----- the sticks: his own half is worked out here, the partner's half comes with his place
      const solo = G.mode === 'solo', sx = cl(P.a.want.x + (solo ? P.b.want.x : 0), -1, 1), sy = cl(P.b.want.z + (solo ? P.a.want.z : 0), -1, 1), h = D.hedge.find((q) => q.leg === f.leg && q.state !== 'open' && q.z > z - 2); let tx = sx * 6.6 * k, ty = sy * 5.2 * k; const near = T - f.off < 1.6 ? ease((T - f.off) / 1.6) : 1;
      if (h && h.z - z < 15) { const w = h.W.filter((q) => !q.shut.visible).sort((a, b) => Math.hypot(a.x - D.x, a.y - D.y - SIT) - Math.hypot(b.x - D.x, b.y - D.y - SIT))[0]; if (Math.hypot(w.x - D.x, w.y - D.y - SIT) < 3.6) { tx += cl((w.x - D.x) * 1.6, -2.4, 2.4) * (1 - Math.abs(sx) * 0.6); ty += cl((w.y - SIT - D.y) * 1.6, -2.4, 2.4) * (1 - Math.abs(sy) * 0.6); } }   // (near a window it helps a little)
      for (const [a, b, wx, wy] of WIND) if (z > a && z < b) { tx += wx * k; ty += wy * k; } D.vx += (tx * near - D.vx) * Math.min(1, dt * 3.2); D.vy += (ty * near - D.vy) * Math.min(1, dt * 3.2);
      // big flowers and paper birds push the plane away
      const bump = (x, y, bz, r, word) => { const dx = D.x - x, dy = D.y + SIT - y, dz = z - bz; if (Math.abs(dz) > 2.6 || Math.hypot(dx, dy) > r + 1.3 || T - (D.bumped || -9) < 1) return; D.bumped = T; const l = Math.hypot(dx, dy) || 1; D.vx += (dx / l || 1) * 9; D.vy += dy / l * 6; G.sfx.pop(); G.say('ab', word, 1100); for (let i = 0; i < 8; i++) D.P.add(x, y, bz, Math.cos(i) * 3, Math.sin(i) * 3, 2, LOOK.garden.petal[i % 5], 0.2, 0.5, { g: 3 }); };
      for (const [x, hz, y] of HEADS) bump(x, y, hz, 1.9, 'Oh! A flower!'); for (const q of D.bird) { const b = q.at(T); bump(b.x, b.y, q.z, q.r, 'Oh! A bird!'); }
      if (G.mine('a')) D.x = cl(D.x + D.vx * dt, -XX, XX); else { const x = cl(P.a.pos.x, -XX, XX); D.vx = (x - D.x) / Math.max(dt, 1e-3); D.x = x; } if (G.mine('b')) D.y = cl(D.y + D.vy * dt, ...YY); else { const y = cl(P.b.pos.y - SIT, ...YY); D.vy = (y - D.y) / Math.max(dt, 1e-3); D.y = y; }
      if (Math.abs(D.x) >= XX) D.vx = 0; if (D.y <= YY[0] || D.y >= YY[1]) D.vy = 0;
      if (G.host) {
        if (h && h.state === 'idle' && h.z - z < ASK && !h.sent) { h.sent = true; let q = h.id % 2 ? G._question() : null; if (!q) { q = ring(rng(Math.floor(Math.random() * 1e9))); q.correct = q.words.findIndex((x) => x.ok); } G.emit('ask', { i: h.id, q, r: G._turn() }); }
        const slow = (D.on.a || D.on.b) && F.v(T) > 0, back = f.back && T - f.back < 3; if (!back && slow !== !!f.slow && T - (f.told ?? -9) > 0.15) { f.told = T; G.emit('slow', { on: slow, z, v: F.v(T), t: T }); }
        if (h && h.state === 'ask' && F.v(T) > 0 && z + 1.4 > h.z - 0.6 && T - (h.asked ?? -9) > 1.2) { h.asked = T; const i = h.W.findIndex((w) => Math.hypot(w.x - D.x, w.y - D.y - SIT) < 2.45), shut = i >= 0 && h.W[i].shut.visible; G.emit('pass', { i: h.id, k: shut ? -1 : i, z, t: T }); }
        if (!h && z > L.to - 15 && !f.down) { f.down = true; G.emit('land', { x: D.x, y: D.y, z, t: T }); }
      }
    } else if (f.mode === 'land') { const u = cl((T - f.t) / (30 / D.V), 0, 1), e = ease(u / 0.42), y0 = f.y, x0 = f.x; z = f.z + (L.to - f.z) * (1 - (1 - u) ** 2); D.vx = -x0 * 0.4 * (1 - e); D.vy = 0; D.x = x0 * (1 - e); D.y = y0 + (L.ty + 0.9 * (1 - ease((u - 0.42) / 0.5)) - y0) * e;
      if (u >= 1) { pl.position.set(0, L.ty, L.to); pl.rotation.set(0, 0, 0); D.fly = null; D.leg = f.leg + 1; D.sent = false; G.view.dist = 6.4; G.view.high = 1.3; G.view.pitch = 0.36; for (const w of ['a', 'b']) { G.speed(w, 1); P[w].held = false; G.pose(w, ''); if (G.mine(w)) { P[w].pos.set(0, L.ty + SIT, L.to + SEAT[w]); P[w].vel.set(0, 0, 0); P[w].safe.set(w === 'a' ? 3.4 : -3.4, L.ty + 0.1, L.to); G.launch(w, 0.7, { x: w === 'a' ? 3.6 : -3.6, z: 0 }); } } if (D.leg > 1) G.after(1, () => { if (G.host) G.emit('home', {}); }); else G.say('ab', 'Good landing!', 1400); return; } }
    // ----- the plane, and both on it
    const vz = F.v(T), roll = cl(-D.vx * 0.035, -0.26, 0.26), tilt = cl(-D.vy * 0.04, -0.22, 0.22); D.roll = (D.roll || 0) + (roll - (D.roll || 0)) * Math.min(1, dt * 7); D.tilt = (D.tilt || 0) + (tilt - (D.tilt || 0)) * Math.min(1, dt * 7); pl.position.set(D.x, D.y + (f.mode === 'board' ? 0 : 0.06 * Math.sin(T * 2.6)), z); pl.rotation.set(D.tilt, cl(D.vx * 0.02, -0.14, 0.14), D.roll);
    if (f.mode === 'board') { for (const w of ['a', 'b']) if (G.mine(w) && !P[w].pull) sit(w); return; } for (const w of ['a', 'b']) sit(w);
    function sit(w) { const p = P[w], s = SEAT[w]; p.pos.set(D.x + Math.sin(pl.rotation.y) * s, pl.position.y + SIT - Math.sin(D.tilt) * s, z + s); if (!G.mine(w)) return; p.vel.set(D.vx, 0, Math.abs(vz)); p.yaw = pl.rotation.y; p.ground = true; p.on = null; p.held = true; p.jump = false; p.air = 0; }
  },

  draw(G, rdt) {
    const D = G.data, T = G.T, P = D.P, R = Math.random, f = D.fly, F = D.F; D.go = (D.go || 0) + rdt; D.sec.update(); const tick = D.go > 0.03; if (tick) D.go = 0;
    if (f && f.mode !== 'board' && tick) { const pl = D.plane[f.leg], c = Math.cos(D.roll), n = Math.sin(D.roll), v = F.v(T); for (const s of [-1, 1]) P.add(D.x + s * 2.6 * c, pl.position.y + 1.5 + s * 2.6 * n, pl.position.z - 3, 0, 0, v * 0.25, H.trail[R() * 3 | 0], 0.11, 0.9, { grow: 0.3 }); if (f.slow) P.add(D.x + (R() - 0.5) * 4, pl.position.y + 1.4, pl.position.z + 3.4, 0, 0, -3, H.gust[1], 0.14, 0.4, { grow: 2 }); }
    // the wind, so that one sees where it blows
    if (f && tick) { const z = F.z(T); for (const [a, b, wx, wy] of WIND) if (z > a - 40 && z < b) for (let i = 0; i < 2; i++) { const zz = a + (b - a) * R(); if (wx) P.add(-13 + 14 * R(), 3 + 9 * R(), zz, 13, 0, 0, H.gust[R() * 3 | 0], 0.13, 1, { grow: 1.8 }); else P.add((R() - 0.5) * 14, 0.5 + 5 * R(), zz, 0, 9, 0, H.gust[R() * 3 | 0], 0.14, 1, { grow: 1.8 }); } }
    for (const b of D.bird) { const q = b.at(T); b.g.position.set(q.x, q.y - 1, b.z); b.g.rotation.y = q.d > 0 ? 0 : Math.PI; const w = 0.7 * Math.sin(T * 9 + b.p); b.m.wingL.rotation.x = w; b.m.wingR.rotation.x = -w; b.g.visible = Math.abs(b.z - F.z(T)) < 90; }
    for (const h of D.hedge) for (const w of h.W) { w.no = Math.max(0, w.no - rdt / 0.8); w.f.scale.setScalar(1 + (h.state === 'ask' && !w.shut.visible ? 0.03 * Math.sin(T * 4 + w.i) : 0) + 0.12 * Math.sin(w.no * 24) * w.no); if (w.shut.visible) w.shut.scale.setScalar(1 + 0.1 * w.no); }
    if (D.duel.on && D.duel.left > 0) { const { L, m, X } = D.bugs; L.forEach((l, i) => { X.position.set(l.x + 0.12 * Math.sin(T * 3 + i), 8 + 0.18 * Math.sin(T * 4 + i * 2), l.z); X.scale.setScalar(ease((T - l.on) / 0.25) * (1 + 0.15 * Math.sin(T * 9 + i))); X.updateMatrix(); m.setMatrixAt(i, X.matrix); }); m.instanceMatrix.needsUpdate = true; }
    if (D.lit) D.bulbs.color.set(H.off).lerp(D.warm, ease((T - D.lit) / 0.5)); P.update(rdt);
  },
};
