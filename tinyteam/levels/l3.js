// TINY TEAM · level 3: WHERE IS IT? (Coder 3, 23 Dec 2026). The children's room at bedtime, the lamp goes out. Seven puzzle pieces are lost.
// Foxino has the torch: it shows what is hidden, and the glow stars carry you only while his light is on them. Rob has the magnet: he lifts toys, also with Foxino on top.
// One of them can read where the piece is ("It is under the red car."), the other one has the tool for it.
// The way (z): the rug 0 .. 26 (pieces 1, 2) | gate 31 | under the bed 34 .. 74: the puddle 41 .. 50, pieces 3, 4 | gate 80 | the toy chest 92 .. 114, 3.4 high (pieces 5, 6) | gate 126 | the puzzle 150 (piece 7: both carry it)
import * as THREE from '/penalty/lib/three.module.min.js';
import { makeProps, part, makeClay, COLOR, cl, sm, mix, turn } from '../props.js?v=1';
import { place } from '../words.js?v=1';
import { material, paint } from '../tone.js?v=1';
import { iconHtml } from '../icons.js?v=1';

const RAIN = ['red', 'orange', 'yellow', 'green', 'blue', 'purple', 'pink'], CHEST = 92, TOP = 3.4, BOARD = 150, N = 7;
const PUZ = [[-1, 0], [0, 0], [1, 0], [-1, 1], [0, 1], [1, 1], [0, 2]];   // (where the seven pieces belong on the board: a house, its roof comes last)

export default {
  id: 'l3', name: 'WHERE IS IT?', room: 'kids', time: 260, stars: [300, 540, 760], how: 'Seven puzzle pieces are lost. Find them before the lamp goes out!',
  powers: { a: { id: 'torch', name: 'TORCH', icon: iconHtml('torch') }, b: { id: 'magnet', name: 'MAGNET', icon: iconHtml('magnet') } },
  at: { a: { x: 1.3, z: -4 }, b: { x: -1.3, z: -4 }, yaw: 0 },

  build(G) {
    const D = G.data, K = D.K = makeProps(G); Object.assign(D, { n: 0, step: 0, sent: -1, torch: false, held: -1, mag: [], stars: [], search: [], piece: null, sun0: null, T: 0, bars: [] }); G.view.dist = 7; G.view.pitch = 0.3; G.view.high = 1.6;
    room(G, D, K);

    // ---------- 1, 2: the rug
    const cars = G.shuffle(['red', 'blue', 'yellow', 'green']).slice(0, 3), carAt = [[7.4, 6.5, 0.5], [-6.6, 8.5, -0.9], [2.4, 13.4, 1.9]];
    const c3 = cars.map((c, i) => magnetic(G, D, K, 'car', { color: c, size: 0.4, x: carAt[i][0], z: carAt[i][1], yaw: carAt[i][2], lim: [0, 24] })); D.search.push(lift(G, 'a', c3, 'car', cars));
    const cb = G.pick(['red', 'blue', 'green']), cd = G.pick(['orange', 'purple', 'yellow']); K.far(K.thing('ball', { color: cb, size: 0.3, x: 7, z: 20.5 })); K.far(K.thing('drum', { color: cd, size: 0.2, x: 0.6, z: 20.5 })); K.far(K.thing('teddy', { size: 0.26, x: -8, z: 20.5, yaw: Math.PI, w: 2.6, d: 2.4, h: 4.2 }));
    D.search.push(shine(G, 'b', [[place('next to', 'ball', cb), 10.4, 0, 20.5], [place('between', 'ball', cb, 'drum', cd), 3.7, 0, 20.5], [place('on', 'drum', cd), 0.6, 1.7, 20.5], [place('behind', 'teddy'), -8, 0, 23.6], [place('in front of', 'teddy'), -8, 0, 17.4]]));
    D.bars.push(K.bar({ z: 27.4, w: 29, text: '2 PIECES FIRST' })); G.gate({ x: 0, y: 0, z: 31, wall: 29, near: 3.2, wallColor: 0xffb46a });

    // ---------- 3, 4: under the bed. The puddle: only the glow stars, then the ruler for Foxino
    G.zone({ x: 0, y: -0.2, z: 45.5, w: 29, d: 8.6, h: 0.34 }, (w) => { K.snd('splash'); G.back(w); });
    for (const [x, z, y] of [[0.6, 42.3, 0.5], [-1.6, 44.4, 0.8], [0.8, 46.6, 0.8], [-0.4, 48.7, 0.5]]) star(G, D, K, x, y, z);
    D.ruler = magnetic(G, D, K, 'ruler', { color: 'yellow', size: 0.36, wide: 1.8, x: 6.5, z: 57, yaw: Math.PI / 2, lim: [41, 60], hold: 5.6, goal: { x: 4.6, y: 0.24, z: 45.5, r: 5 } });
    D.goal = K.pool(1, 0xffd94a, 0.55); D.goal.scale.set(1.5, 1, 6.4); D.goal.position.set(4.6, 0.09, 45.5); D.goal.visible = false; G.only('b', G.add(D.goal));
    const hats = G.shuffle(['pink', 'green', 'blue', 'orange', 'white']).slice(0, 4), h4 = hats.map((c, i) => magnetic(G, D, K, 'hat', { color: c, size: 0.24, x: [-9, -3.4, 2.6, 9][i], z: [60.5, 58.5, 61.5, 60][i], lim: [52, 70], r: 2, h: 1.8 })); D.search.push(lift(G, 'a', h4, 'hat', hats));
    const s1 = G.pick(['red', 'blue']), s2 = G.pick(['green', 'yellow']); K.far(K.thing('shoe', { color: s1, size: 0.34, x: 6.6, z: 68.5, yaw: 1.4 })); K.far(K.thing('shoe', { color: s2, size: 0.34, x: -5.6, z: 68.5, yaw: 1.8 }));
    D.search.push(shine(G, 'b', [[place('in', 'shoe', s1), 6.6, 2.5, 70.4], [place('in', 'shoe', s2), -5.6, 2.5, 70.4], [place('next to', 'shoe', s1), 11, 0, 68.5], [place('between', 'shoe', s1, 'shoe', s2), 0.6, 0, 68.5], [place('next to', 'shoe', s2), -10.4, 0, 68.5]]));
    D.bars.push(K.bar({ z: 76.4, w: 29, text: '4 PIECES FIRST', color: 0x8b5cf6 })); G.gate({ x: 0, y: 0, z: 80, wall: 29, near: 3.2, wallColor: 0xc98ae0, color: 0x2f7bff });

    // ---------- 5, 6: the toy chest. Rob lifts Foxino up on the block, Foxino lights the stars for Rob
    D.block = magnetic(G, D, K, 'block', { color: 'green', size: 0.3, part: { nx: 4, nz: 4 }, x: 5, z: 86.5, lim: [84, 94], up: 3.55, hold: 3, h: 1.2 });
    for (const [x, z, y] of [[-3.4, CHEST - 1.1, 0.75], [-5.6, CHEST - 1.1, 1.6], [-7.8, CHEST - 1.1, 2.45]]) star(G, D, K, x, y, z);
    const c1 = G.pick(['red', 'blue', 'purple']), c2 = G.pick(['pink', 'orange']); K.far(K.thing('cup', { color: c1, size: 0.24, x: -6, y: TOP, z: 97, yaw: 0.6, name: `${c1} cup` })); K.far(K.thing('crown', { size: 0.3, x: 1, y: TOP, z: 97 })); K.far(K.thing('book', { color: c2, size: 0.26, x: 8, y: TOP, z: 97, yaw: 0.2 }));
    D.search.push(shine(G, 'b', [[place('in', 'cup', c1), -6, TOP + 2.3, 97], [place('behind', 'cup', c1), -6, TOP, 99.4], [place('between', 'cup', c1, 'crown'), -2.6, TOP, 97], [place('on', 'book', c2), 8, TOP + 0.95, 97], [place('next to', 'book', c2), 12.2, TOP, 97]]));
    const bx = G.shuffle(['red', 'orange', 'white', 'blue', 'green']).slice(0, 4), b4 = bx.map((c, i) => magnetic(G, D, K, 'box', { color: c, size: 0.2, x: [9, 3.2, -3.2, -9][i], y: TOP, z: [106, 107.6, 106, 107.6][i], lim: [103, 111] })); D.search.push(lift(G, 'a', b4, 'box', bx));
    G.gate({ x: 0, y: 0, z: 126, wall: 29, near: 6, wallColor: 0xffb46a, color: 0x3db66b });

    // ---------- 7: the puzzle
    board(G, D, K); D.last = G.item({ id: 'last', word: 'puzzle piece', mesh: part('puzzle', { color: 'pink', size: 0.3 }), x: 1.5, y: 0, z: 133, weight: 2, r: 1.15, h: 0.5 }); D.last.lock();
    for (const [x, z, c, a] of [[-5.5, 138, 'red', 0.3], [5.2, 139.5, 'blue', 0.7], [-1.4, 142.4, 'white', 0.2]]) K.far(K.thing('dice', { color: c, size: 0.42, x, z, yaw: a }));

    // the side contest: stars on the rug
    D.spots = Array.from({ length: 60 }, () => ({ x: G.rnd(-11, 11), z: G.rnd(-6, 24) })).filter((p) => carAt.every(([x, z]) => Math.hypot(p.x - x, p.z - z) > 4.4) && Math.hypot(p.x - 11, p.z + 3) > 3 && Math.hypot(p.x - 7, p.z - 20.5) > 3 && Math.hypot(p.x - 0.6, p.z - 20.5) > 2.4 && Math.hypot(p.x + 8, p.z - 20.5) > 3); D.next = 0;
    D.catch = [0, 1, 2].map(() => { const m = part('star', { size: 0.13, glow: 1 }); m.visible = false; G.add(m); return { m, i: -1, asked: -9 }; });
    const seat = (c) => { const p = D.spots[D.next++ % D.spots.length]; c.i++; c.x = p.x; c.z = p.z; c.m.position.set(p.x, 0.5, p.z); c.m.visible = true; };
    D.duel = G.duel({ x: 11, y: 0, z: -3, name: 'CATCH THE STARS', how: 'Run and touch them. Who is faster?', secs: 20, start: () => { for (const c of D.catch) seat(c); }, end: () => { for (const c of D.catch) c.m.visible = false; },
      update: (d) => { D.catch.forEach((c, k) => { for (const w of ['a', 'b']) if (G.mine(w) && c.m.visible && G.T - c.asked > 0.3 && Math.hypot(G.P[w].pos.x - c.x, G.P[w].pos.z - c.z) < 1) { c.asked = G.T; G.emit('star', { w, k, i: c.i }); } }); } });
    G.on('star', ({ w, k, i }) => { const c = D.catch[k]; if (c.i !== i || !D.duel.on) return; G.fx.confetti(new THREE.Vector3(c.x, 1, c.z), 0.4, 8); K.snd('star'); D.duel.add(w, 1); seat(c); });

    // ---------- what happens, on both devices in the same order
    G.on('step', ({ k }) => enter(G, k));
    G.on('torch', ({ on }) => { D.torch = on; G.pose('a', on ? 'hold' : ''); G.hot('a', 'power', on); K.snd('click'); });
    G.on('lit', ({ i }) => { const s = D.stars[i]; if (s.until < G.T) K.snd('glow'); s.until = G.T + 2.6; });
    G.on('look', ({ s, i }) => { const S = D.search[s], q = S.spots[i]; if (D.step !== S.step || q.seen) return; q.seen = true; q.mark.off(); if (i === S.right) reveal(G, D, K, S, q); else nothing(G, K, q); });
    G.on('lift', ({ i }) => { const m = D.mag[i]; if (D.held >= 0 || m.locked) return; D.held = i; m.t = 0; m.y0 = m.solid.y; m.vx = 0; G.speed('b', 0.72); G.pose('b', 'hold'); G.hot('b', 'power', true); K.snd('lift'); const S = D.search.find((s) => s.step === D.step && s.kind === 'lift'), q = S && S.spots.find((s) => s.m === m && !s.seen); if (q) { q.seen = true; q.mark.off(); Object.assign(q, { x: m.solid.x, y: m.solid.y, z: m.solid.z }); if (S.spots.indexOf(q) === S.right) reveal(G, D, K, S, q); else nothing(G, K, q); } });
    G.on('put', ({ i, x, z, home, goal }) => { const m = D.mag[i]; if (D.held !== i) return; D.held = -1; m.down = { t: 0, x0: m.solid.x, y0: m.solid.y, z0: m.solid.z, x: home ? m.home.x : x, z: home ? m.home.z : z }; m.down.y = goal ? m.goal.y : home ? m.home.y : under(G, m, x, z); if (goal) { m.locked = true; D.goal.visible = false; } G.speed('b', 1); G.pose('b', ''); G.hot('b', 'power', false); });
    G.on('got', ({ n, w }) => { const p = D.piece; if (!p || p.n !== n || p.got) return; p.got = 0.001; D.n++; G.points(60, p.m.position); K.snd('found'); D.pieces[n].visible = true; G.big(`${D.n} / 7`, D.n === 6 ? 'only one more' : ''); G.act(w, 'throw'); if (D.bars[0] && D.n < 2) D.bars[0].say('1 MORE PIECE'); if (D.bars[1] && D.n === 3) D.bars[1].say('1 MORE PIECE'); });
    G.on('done', () => { if (D.fly) return; D.last.lock(); D.fly = { t: 0, from: D.last.pos.clone(), yaw: D.last.yaw }; G.tell('a', null); G.tell('b', null); G.points(100, D.last); K.snd('piece', 6); });
  },

  start(G) { enter(G, 0); },

  // the torch goes on and off with a tap, the magnet takes and puts down with a tap (so it is easy on a phone, and one player alone can do both)
  power(G, who, on) {
    const D = G.data; if (!on || !G.mine(who)) return; if (who === 'a') { G.emit('torch', { on: !D.torch }); return; }
    const p = G.P.b, K = D.K; if (D.held >= 0) { const m = D.mag[D.held], x = +m.solid.x.toFixed(2), z = +m.solid.z.toFixed(2), g = m.goal; if (g && Math.hypot(x - g.x, z - g.z) < g.r) { G.emit('put', { i: D.held, x: g.x, z: g.z, goal: 1 }); return; } if (Math.abs(z - 45.5) < 5 + (m === D.ruler ? 3 : 0) && G.P.b.pos.z < 60) { G.say('b', 'Not here!'); K.snd('no'); return; } if (Math.hypot(m.solid.x - p.pos.x, m.solid.z - p.pos.z) > 12) { G.emit('put', { i: D.held, home: 1 }); return; } G.emit('put', { i: D.held, x, z }); return; }
    let b = -1, bd = 2.6; const q = new THREE.Vector3(p.pos.x + Math.sin(p.yaw) * 1.4, p.pos.y + 0.6, p.pos.z + Math.cos(p.yaw) * 1.4); D.mag.forEach((m, i) => { if (m.locked || m.down) return; const d = G.W.near(m.solid, q.x, q.y, q.z); if (d < bd) { bd = d; b = i; } }); if (b >= 0) G.emit('lift', { i: b }); else { G.act('b', 'use'); K.snd('no'); G.say('b', 'Go to a toy and lift it!'); } },

  update(G, dt) {
    const D = G.data, K = D.K, a = G.P.a, b = G.P.b; D.T += dt;
    // the light of the torch: on the device Foxino belongs to
    if (D.torch && G.mine('a') && !a.out) {
      const lit = (x, y, z, far = 9.5) => { const dx = x - a.pos.x, dz = z - a.pos.z, d = Math.hypot(dx, dz); return d < far && Math.abs(y - a.pos.y) < 5 && (d < 1 || Math.abs(turn(a.yaw, Math.atan2(dx, dz))) < 0.46); };
      D.stars.forEach((s, i) => { if (lit(s.x, s.y, s.z, 13) && s.until < G.T + 0.9 && G.T - s.asked > 0.4) { s.asked = G.T; G.emit('lit', { i }); } });
      const k = D.search.findIndex((s) => s.step === D.step && s.kind === 'torch'), S = D.search[k]; if (S && !D.piece) S.spots.forEach((q, i) => { if (q.seen) return; q.w = lit(q.x, q.y, q.z, 7) ? (q.w || 0) + dt : 0; if (q.w > 0.55 && G.T - (q.asked || -9) > 0.6) { q.asked = G.T; G.emit('look', { s: k, i }); } });
    }
    for (const s of D.stars) { const on = s.until > G.T; if (on !== s.m.solid.solid) s.m.solid.solid = on; }
    // who takes the piece
    const p = D.piece; if (p && !p.got && p.t > 0.5) for (const w of ['a', 'b']) if (G.mine(w) && G.T - p.asked > 0.4 && Math.hypot(G.P[w].pos.x - p.x, G.P[w].pos.z - p.z) < 1.5 && Math.abs(G.P[w].pos.y - p.y) < 2.4) { p.asked = G.T; G.emit('got', { n: p.n, w }); }
    // the host watches when the next part begins
    if (G.host && D.sent < D.step) { const f = STEPS[D.step].done; if (f && f(G, D)) { D.sent = D.step; G.emit('step', { k: D.step + 1 }); } }
    if (G.host && STEPS[D.step].last && !D.fly && G.T - (D.doneAt || -9) > 1 && D.last.up && Math.hypot(D.last.pos.x, D.last.pos.z - BOARD + 3.4) < 2.6) { D.doneAt = G.T; G.emit('done', {}); }
    if (D.fly && !D.fly.won && D.fly.t > 1) { D.fly.won = true; G.after(1.4, () => G.win()); }
    if (G.left < 30 && !D.warned && !D.fly) { D.warned = true; G.big('HURRY UP!', 'The lamp is going out.'); }
  },

  fell(G, who) { const D = G.data; if (who === 'b' && D.held >= 0 && G.mine('b')) G.emit('put', { i: D.held, home: 1 }); },

  draw(G, rdt) { const D = G.data; D.K.tick(rdt); tools(G, D, rdt); looks(G, D, rdt); },

  end(G) { const D = G.data; if (D.sun0) G.E.sun.intensity = D.sun0; D.K.loop('magnet', 0); D.K.loop('torch', 0); G.pose('a', ''); G.pose('b', ''); for (const m of [D.beam, D.patch, ...D.rings]) m.visible = false; },
};

// ---------- the parts of the way, one after the other. enter = on both devices, done = only the host asks
const all = (G, f) => ['a', 'b'].every((w) => !G.P[w].out && f(G.P[w]));
const STEPS = [
  { s: 0, done: (G, D) => D.n > 0 }, { s: 1, done: (G, D) => D.n > 1 },
  { on(G, D) { D.bars[0].open(); G.big('WELL DONE!', 'The way is open.'); tip(G, null, null); }, done: (G) => all(G, (p) => p.pos.z > 32.4) },
  { on(G, D) { tip(G, 'Shine your <b>torch</b> on the <b>stars</b>. Rob can walk on them.', 'Jump on the <b>stars</b> when Foxino shines on them.'); D.goal.visible = true; }, done: (G) => G.P.b.pos.z > 50.4 && G.P.b.ground },
  { on(G, D) { tip(G, 'Wait for Rob. He is making a <b>bridge</b>.', 'Lift the <b>yellow ruler</b>. Put it over the water for Foxino.'); }, done: (G) => all(G, (p) => p.pos.z > 50.4 && p.ground) },
  { s: 2, done: (G, D) => D.n > 2 }, { s: 3, done: (G, D) => D.n > 3 },
  { on(G, D) { D.bars[1].open(); G.big('WELL DONE!', 'The way is open.'); tip(G, null, null); }, done: (G) => all(G, (p) => p.pos.z > 81.4) },
  { on(G) { tip(G, 'Climb on the <b>green block</b> and wait.', 'Lift the <b>green block</b> with Foxino on it. Take him to the <b>top</b>.'); }, done: (G) => G.P.a.pos.z > CHEST && G.P.a.pos.y > TOP - 0.2 && G.P.a.ground },
  { s: 4, done: (G, D) => D.n > 4 },
  { on(G) { tip(G, 'Go to the edge. Shine on the <b>stars</b> for Rob.', 'Jump up on the <b>stars</b>. Foxino has the light.'); }, done: (G) => all(G, (p) => p.pos.z > CHEST && p.pos.y > TOP - 0.2 && p.ground) },
  { s: 5, done: (G, D) => D.n > 5 },
  { on(G) { G.big('SIX PIECES!', 'Go down and through the last doors.'); tip(G, null, null); }, done: (G) => all(G, (p) => p.pos.z > 127.4) },
  { last: true, on(G, D) { D.last.lock(false); tip(G, 'The last piece is <b>heavy</b>. Take it <b>together</b>!', 'The last piece is <b>heavy</b>. Take it <b>together</b>!'); G.big('THE LAST PIECE', 'Carry it to the puzzle.'); }, done: null },
];
const tip = (G, a, b) => { G.tell('a', a); G.tell('b', b); };
function enter(G, k) {
  const D = G.data, S = STEPS[k]; D.step = k; if (S.on) S.on(G, D);
  if (S.s != null) { const q = D.search[S.s], w = G.other(q.r), n = { a: 'FOXINO', b: 'ROB' }; q.step = k; G.tell(q.r, `“${q.spots[q.right].text}”`, { tag: `READ IT TO ${n[w]}` }); G.tell(w, q.kind === 'lift' ? 'Listen to Foxino. Lift the right toy with your <b>magnet</b>.' : 'Listen to Rob. Shine your <b>torch</b> on the right place.', { tag: `LISTEN TO ${n[q.r]}` }); for (const s of q.spots) { if (!s.mark) s.mark = D.K.mark(w); const y = q.kind === 'lift' ? s.m.solid.y + s.m.solid.h + 1.1 : s.y + 1.2; s.mark.at(q.kind === 'lift' ? s.m.solid.x : s.x, y, q.kind === 'lift' ? s.m.solid.z : s.z); } }
}

// ---------- the searches
const lift = (G, r, ms, name, colors) => ({ r, kind: 'lift', step: -1, right: Math.floor(G.rnd(0, ms.length)), spots: ms.map((m, i) => ({ m, text: place('under', name, colors[i]) })) });
const shine = (G, r, l) => ({ r, kind: 'torch', step: -1, right: Math.floor(G.rnd(0, l.length)), spots: l.map(([text, x, y, z]) => ({ text, x, y, z })) });
function reveal(G, D, K, S, q) {
  const n = D.n, m = part('puzzle', { color: RAIN[n], size: 0.15 }); m.rotation.x = -Math.PI / 2; m.rotation.order = 'YXZ'; G.add(m); const y = S.kind === 'lift' ? q.y : q.y; D.piece = { n, m, x: q.x, y, z: q.z, t: 0, got: 0, asked: -9 }; for (const s of S.spots) if (s.mark) s.mark.off(); K.snd('piece', n); G.fx.confetti(new THREE.Vector3(q.x, y + 1, q.z), 0.5, 12); tip(G, 'There it is! <b>Take it!</b>', 'There it is! <b>Take it!</b>'); }
function nothing(G, K, q) { G.lose(4, { x: q.x, y: q.y, z: q.z }); K.snd('wrong'); G.fx.dust(new THREE.Vector3(q.x, q.y + 0.3, q.z), 0.9); G.big('NOT HERE!', '', 800); }

// ---------- toys the magnet can lift. They ride in front of Rob; whoever stands on one rides along
function magnetic(G, D, K, name, o) {
  const m = K.thing(name, { ...o, safe: false }), s = m.solid; Object.assign(m, { home: { x: s.x, y: s.y, z: s.z }, lim: o.lim, up: o.up || 2.3, hold: o.hold || 1.5 + Math.max(s.w, s.d) / 2, goal: o.goal || null, locked: false, t: 0, down: null }); D.mag.push(m); const i = D.mag.length - 1; let last = 0;
  G.mover(m, (T) => { const dt = cl(T - last, 0, 0.1), p = G.P.b; last = T;
    if (D.held === i) { m.t += dt; const k = 1 - Math.exp(-dt * 5), tx = p.pos.x + Math.sin(p.yaw) * m.hold, tz = cl(p.pos.z + Math.cos(p.yaw) * m.hold, m.lim[0], m.lim[1]); return { x: s.x + (cl(tx, -12.5, 12.5) - s.x) * k * cl(m.t * 2 - 0.4), z: s.z + (tz - s.z) * k * cl(m.t * 2 - 0.4), y: mix(m.y0, p.pos.y + m.up, sm(m.t / 0.8)) + 0.06 * Math.sin(T * 5) * cl(m.t - 0.8) }; }
    if (m.down) { const d = m.down; d.t += dt / 0.42; const k = sm(d.t), r = { x: mix(d.x0, d.x, sm(d.t * 1.6)), z: mix(d.z0, d.z, sm(d.t * 1.6)), y: mix(d.y0, d.y, k * k) }; if (d.t >= 1) { m.down = null; K.snd('drop'); G.fx.dust(new THREE.Vector3(d.x, d.y + 0.1, d.z), 0.8); return { x: d.x, y: d.y, z: d.z }; } return r; }
    return {}; });
  K.far(m, 46); return m;
}
function under(G, m, x, z) { const s = m.solid, y = G.P.b.pos.y + 1.6; s.solid = false; let h = 0; for (const [a, b] of [[0, 0], [1, 1], [-1, 1], [1, -1], [-1, -1]]) { const f = G.W.floor(x + a * s.w * 0.4, y, z + b * s.d * 0.4, 0); if (f && f.y > h) h = f.y; } s.solid = true; return h; }

// ---------- glow stars: they carry only while the torch is on them (and a moment longer)
function star(G, D, K, x, y, z) { const m = part('star', { size: 0.32, glow: 1, color: 0xfff0a0 }), holder = new THREE.Group(); m.rotation.x = -Math.PI / 2; m.position.set(0, 0.1, 0.95); holder.add(m); const mats = []; m.traverse((o) => { if (o.isMesh) { o.material = new THREE.MeshBasicMaterial({ color: 0xffe27a, transparent: true, opacity: 0.1, depthWrite: false }); mats.push(o.material); o.castShadow = false; o.userData.noCast = true; } }); const c = G.cyl({ x, y, z, r: 1.05, h: 0.3, mesh: holder, solid: false, safe: false, cam: false }); D.stars.push({ m: c, x, y, z, until: -9, asked: -9, mats, k: 0 }); return c; }

// ---------- what they hold, and what is seen of it
function tools(G, D, rdt) {
  const K = D.K; if (!D.beam) {
    const T = new THREE.Group(), b = new THREE.Mesh(paint(new THREE.CylinderGeometry(0.075, 0.085, 0.46, 12).rotateX(Math.PI / 2), 0x3a6df0), material('shiny', { vertexColors: true })), h = new THREE.Mesh(paint(new THREE.CylinderGeometry(0.17, 0.09, 0.2, 14).rotateX(Math.PI / 2).translate(0, 0, 0.3), 0xffc928), material('shiny', { vertexColors: true })), l = new THREE.Mesh(new THREE.CircleGeometry(0.15, 16).translate(0, 0, 0.41), new THREE.MeshBasicMaterial({ color: 0x6a5a3a })); T.add(b, h, l); G.add(T); D.lampGlass = l; D.torchM = T;
    D.beam = G.add(K.cone({ len: 9, r: 3.1 })); D.patch = G.add(K.pool(3.2, 0xffdf8a, 0.7)); D.magM = G.add(part('magnet', { size: 0.062 })); D.rings = [0, 1, 2].map(() => { const r = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.05, 6, 24).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x8fd8ff, transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false })); r.userData.noCast = true; r.visible = false; return G.add(r); }); D.beam.visible = D.patch.visible = false; }
  const a = G.P.a, b = G.P.b, ya = G.FIG.a.y ?? a.pos.y, yb = G.FIG.b.y ?? b.pos.y, on = D.torch && !a.out; D.tk = (D.tk ?? 0) + ((on ? 1 : 0) - (D.tk ?? 0)) * (1 - Math.exp(-14 * rdt));
  D.torchM.visible = !a.out && !a.carry; const up = mix(0.62, 1.02, D.tk), fo = mix(0.3, 0.62, D.tk), sd = mix(-0.34, 0, D.tk); D.torchM.position.set(a.pos.x + Math.sin(a.yaw) * fo + Math.cos(a.yaw) * sd, ya + up, a.pos.z + Math.cos(a.yaw) * fo - Math.sin(a.yaw) * sd); D.torchM.rotation.set(mix(0.9, 0.09, D.tk), a.yaw, 0, 'YXZ'); D.lampGlass.material.color.setHex(on ? 0xfffbe0 : 0x6a5a3a);
  D.beam.visible = D.patch.visible = D.tk > 0.05; if (D.beam.visible) { D.beam.position.copy(D.torchM.position); D.beam.rotation.set(0.07, a.yaw, 0, 'YXZ'); D.beam.scale.set(1, 1, D.tk); const x = a.pos.x + Math.sin(a.yaw) * 5.2, z = a.pos.z + Math.cos(a.yaw) * 5.2, f = G.W.floor(x, a.pos.y + 0.6, z, 0); D.patch.position.set(x, (f ? f.y : a.pos.y) + 0.1, z); D.patch.rotation.y = a.yaw; D.patch.scale.set(1, 1, 1.45); D.patch.visible = !!f; }
  const h = D.held >= 0 ? D.mag[D.held] : null; D.magM.visible = !b.out && !b.carry; const u = h ? 1 : 0; D.mk = (D.mk ?? 0) + (u - (D.mk ?? 0)) * (1 - Math.exp(-12 * rdt)); D.magM.position.set(b.pos.x + Math.sin(b.yaw) * mix(0.1, 0.66, D.mk) - Math.cos(b.yaw) * mix(0.42, 0, D.mk), yb + mix(0.5, 1.0, D.mk), b.pos.z + Math.cos(b.yaw) * mix(0.1, 0.66, D.mk) + Math.sin(b.yaw) * mix(0.42, 0, D.mk)); D.magM.rotation.set(mix(0, -1.2, D.mk), b.yaw + Math.PI, 0, 'YXZ');
  D.rings.forEach((r, i) => { r.visible = !!h; if (!h) return; const t = (K.t * 1.3 + i / 3) % 1, q = D.magM.position, x = h.position.x, y = h.position.y, z = h.position.z; r.position.set(mix(q.x, x, t), mix(q.y + 0.2, y, t), mix(q.z, z, t)); r.scale.setScalar(mix(0.4, 2.2, t)); r.material.opacity = 0.7 * Math.sin(Math.PI * t); }); K.loop('magnet', h ? 1 : 0, { vol: 0.35 }); K.loop('torch', on ? 1 : 0, { vol: 0.35 });
}
function looks(G, D, rdt) {
  const K = D.K; for (const s of D.stars) { const left = s.until - G.T, on = left > 0; s.k += ((on ? 1 : 0) - s.k) * (1 - Math.exp(-10 * rdt)); const blink = on && left < 0.9 ? 0.55 + 0.45 * Math.sin(K.t * 24) : 1; for (const m of s.mats) { m.opacity = 0.13 + 0.82 * s.k * blink; m.color.setHex(on ? 0xffee9a : 0xb9a8ff); } }
  if (D.goal && D.goal.visible) D.goal.material.color.set(0xffd94a).multiplyScalar(0.4 + 0.2 * Math.sin(K.t * 4));
  const p = D.piece; if (p) { p.t += rdt; const m = p.m; m.rotation.y += rdt * 1.6; if (!p.got) { m.position.set(p.x, p.y + 1.05 + 0.12 * Math.sin(K.t * 3) - 0.8 * (1 - sm(p.t / 0.4)), p.z); m.scale.setScalar(0.15 * sm(p.t / 0.35)); } else { p.got += rdt / 0.7; m.position.y += rdt * 7 * p.got; m.scale.setScalar(0.15 * (1 - sm(p.got))); m.rotation.y += rdt * 14; if (p.got >= 1) { m.removeFromParent(); D.piece = null; } } }
  for (const s of D.search) if (s.step === D.step && s.kind === 'lift') for (const q of s.spots) if (q.mark && q.mark.on) { q.mark.x = q.m.position.x; q.mark.z = q.m.position.z; q.mark.m.position.x = q.mark.x; q.mark.m.position.z = q.mark.z; }
  if (D.fly) { const f = D.fly, m = D.last.mesh; f.t += rdt / 1.1; const k = sm(f.t), g = D.pieces[6]; g.getWorldPosition(D.v || (D.v = new THREE.Vector3())); m.position.lerpVectors(f.from, D.v, k); m.position.y += 1.6 * Math.sin(Math.PI * k); m.rotation.set(mix(0, Math.PI / 2, k), mix(f.yaw, Math.PI, k), 0, 'YXZ'); m.scale.setScalar(0.3); if (f.t >= 1 && !f.in) { f.in = true; m.visible = false; g.visible = true; K.snd('found'); G.big('THE PUZZLE IS READY!', ''); for (const x of [-4, 0, 4]) G.fx.confetti(new THREE.Vector3(x, 6, BOARD - 1), 1, 22); } if (f.in) D.boardM.rotation.z = 0.02 * Math.sin(K.t * 9) * Math.max(0, 1 - (f.t - 1)); }
  for (const c of D.catch) if (c.m.visible) { c.m.rotation.y = K.t * 2.4; c.m.position.y = 0.4 + 0.12 * Math.sin(K.t * 4 + c.x); }
  // the lamp goes out: the last minute gets darker
  const E = G.E; if (!D.sun0) D.sun0 = E.sun.intensity; const t = G.left / 60; E.sun.intensity = D.sun0 * (0.42 + 0.58 * sm(cl(t)));
}

// ---------- the room
function room(G, D, K) {
  G.box({ x: 0, y: -1, z: 68, w: 60, h: 1, d: 190, color: 0xd8925c, look: 'wood', round: 0.1 }); for (const s of [-1, 1]) G.box({ x: s * 14.8, y: 0, z: 68, w: 0.6, h: 16, d: 170, mesh: false, cam: false }); for (const z of [-9.5, 157]) G.box({ x: 0, y: 0, z, w: 30, h: 16, d: 0.6, mesh: false, cam: false });
  const C = makeClay(), flat = (o) => C.rect({ y: 0.02, ...o }); for (let z = -24; z < 160; z += 5.2) flat({ x: 0, z, w: 58, d: 0.13, color: 0xa9663c }); let k = 0; for (let z = -24; z < 155; z += 5.2, k++) for (const x of [-22, -8, 9, 23]) flat({ x: x + (k % 2) * 6, y: 0.021, z: z + 2.6, w: 0.13, d: 5.1, color: 0xb06c40 });
  // the rug with rings, dark boards under the bed, the puddle
  C.slab({ x: 0, y: 0.03, z: 9, w: 28, d: 33, h: 0.09, r: 5, color: 0xff8f4a, grad: 0 }); C.slab({ x: 0, y: 0.06, z: 9, w: 25.6, d: 30.6, h: 0.09, r: 4.4, color: 0xffe0b0, grad: 0 }); C.slab({ x: 0, y: 0.09, z: 9, w: 24.4, d: 29.4, h: 0.09, r: 4, color: 0xf0673a, grad: 0 }); for (const [x, z, r, c] of [[-6.6, 8.5, 5, 0xffb84d], [7.4, 6.5, 4.6, 0xffb84d], [2.4, 13.4, 4.4, 0xffcf70], [0, -2, 3.4, 0xffcf70]]) { C.spot({ x, y: 0.2, z, r, n: 52, color: c }); C.spot({ x, y: 0.215, z, r: r * 0.72, n: 44, color: 0xff8f4a }); C.spot({ x, y: 0.23, z, r: r * 0.42, n: 32, color: 0xffe0b0 }); }
  C.rect({ x: 0, y: 0.03, z: 56, w: 60, d: 44, color: 0x6a4a80 }); for (let z = 36; z < 78; z += 5.2) C.rect({ x: 0, y: 0.04, z, w: 58, d: 0.13, color: 0x4d3568 });
  const pud = (g, y, color, z0 = 45.5) => C.flat({ pts: Array.from({ length: 40 }, (_, i) => { const a = i / 40 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); return [Math.sign(c) * Math.abs(c) ** 0.5 * (17 + g), z0 + Math.sign(s) * Math.abs(s) ** 0.6 * (4.5 + g) + 0.35 * Math.sin(i * 1.7)]; }), y, color }); pud(0.25, 0.045, 0x3f2a5c); G.add(C.mesh({ name: 'floor', cast: false }));
  pud(0, 0.07, 0x3f8cff); pud(-0.7, 0.085, 0x6bb0ff); G.add(C.mesh({ name: 'puddle', kind: 'shiny', cast: false }));
  // the bed over them
  C.box({ x: 0, y: 11, z: 55, w: 36, h: 2, d: 46, r: 0.6, color: 0xb06a3c }); C.box({ x: 0, y: 13, z: 55, w: 34, h: 3.4, d: 45, r: 1.4, seg: 2, color: 0xfff0dc }); C.box({ x: 0, y: 14.4, z: 60, w: 36.4, h: 3, d: 36, r: 1.3, seg: 2, color: 0x7a5ae0 }); for (const x of [-15.6, 15.6]) for (const z of [34.5, 75]) C.cyl({ x, y: 0, z, r: 1.5, r2: 1.7, h: 11.4, n: 18, color: 0xc27a44 }); G.add(C.mesh({ name: 'bed', kind: 'wood' }));
  for (const s of [-1, 1]) { const pts = []; for (let i = 0; i <= 12; i++) pts.push([s * (18.1 + 0.3 * Math.sin(i * 2.1)), 8.4 + 0.5 * Math.sin(i * 1.3), 43 + i * 2.8]); C.tube({ pts, r: 1, n: 8, seg: 26, color: 0x7a5ae0 }); }
  // the toy chest one climbs on, with its lid flat, and the way down
  G.box({ x: 0, y: 0, z: CHEST + 11, w: 29.2, h: TOP, d: 22, color: 0xff7d22, round: 0.35, name: 'toy chest' }); C.box({ x: 0, y: TOP - 0.55, z: CHEST + 11, w: 29.6, h: 0.5, d: 22.4, r: 0.2, color: 0xfff0d2 }); for (const x of [-10, 0, 10]) { C.box({ x, y: 0.1, z: CHEST - 0.05, w: 1.5, h: TOP - 0.6, d: 0.3, r: 0.1, color: 0xffc53a }); C.ball({ x, y: 1.2, z: CHEST - 0.25, r: 0.32, color: 0xfff0d2 }); } C.slab({ x: 0, y: TOP + 0.005, z: CHEST + 11, w: 26, d: 19, h: 0.03, r: 3, color: 0xffa35c, grad: 0 }); C.slab({ x: 0, y: TOP + 0.02, z: CHEST + 11, w: 24.6, d: 17.6, h: 0.03, r: 2.6, color: 0xff8f4a, grad: 0 });
  G.ramp({ x: 0, y: 0, z: CHEST + 22 + 4, w: 7, h: TOP, d: 8, yaw: Math.PI, color: 0x2fb8e8 });
  // books and blocks along both sides
  const COL = [0xf4483f, 0x2f7bff, 0x3db66b, 0xffc928, 0x8b5cf6, 0xff7ab8, 0x22b8b0, 0xff9130]; let i = 0; const wallOf = (z0, z1, name) => { for (const s of [-1, 1]) for (let z = z0; z < z1;) { const d = 1.6 + ((i * 7) % 5) * 0.5, h = 8 + ((i * 5) % 7) * 1.3, c = COL[(i * 3 + (s > 0 ? 1 : 0)) % 8]; if (i % 9 === 4) { C.box({ x: s * 18.6, y: 0, z: z + 2.4, w: 5, h: 5, d: 4.6, r: 0.5, color: c }); C.box({ x: s * 18.4, y: 5, z: z + 2.4, w: 3.8, h: 3.8, d: 3.6, r: 0.4, color: COL[(i + 3) % 8] }); z += 5.2; } else { C.box({ x: s * 20, y: 0, z: z + d / 2, w: 8, h, d: d * 0.96, r: 0.24, color: c }); C.add(new THREE.BoxGeometry(0.14, 0.7, d * 0.84), { x: s * 15.98, y: h * 0.76, z: z + d / 2, color: 0xffe9b8, grad: 0 }); z += d; } i++; } K.far(G.add(center(C.mesh({ name })))  , 74); };
  wallOf(-10, 31, 'books1'); wallOf(80, 126, 'books2'); wallOf(126, 158, 'books3');
  // the bedside lamp beside the puzzle
  const L = part('lamp', { color: 'orange', size: 0.62 }); L.position.set(10.5, 0, BOARD + 5); L.rotation.y = 2.5; G.add(K.far(L, 80));
}
const center = (m) => { m.geometry.computeBoundingBox(); const c = m.geometry.boundingBox.getCenter(new THREE.Vector3()); m.geometry.translate(-c.x, 0, -c.z); m.position.set(c.x, 0, c.z); return m; };
function board(G, D, K) {
  const B = D.boardM = new THREE.Group(), C = makeClay(), s = 0.3, u = 2.4; B.position.set(0, 0, BOARD); C.box({ x: 0, y: 0.6, z: 0.5, w: 11.4, h: 10, d: 0.5, r: 0.3, color: 0x7a4ad0 }); C.box({ x: 0, y: 1.1, z: 0.3, w: 10.4, h: 9, d: 0.3, r: 0.2, color: 0xfff0d2 }); for (const x of [-4.6, 4.6]) C.box({ x, y: 0, z: 1.4, w: 0.7, h: 9, d: 0.7, pitch: 0.12, r: 0.15, color: 0xb8743f }); C.box({ x: 0, y: 0.1, z: 0.1, w: 11.8, h: 0.6, d: 1.6, r: 0.2, color: 0xb8743f }); B.add(C.mesh({ name: 'board' }));
  D.pieces = PUZ.map(([x, y], i) => { const at = [-x * u, 2.5 + y * u, 0]; for (const [c, z] of [['grey', 0.13], [RAIN[i], -0.06]]) { const p = part('puzzle', { color: c === 'grey' ? 0xe0cdb0 : c, size: s, shadow: false }); p.rotation.set(Math.PI / 2, Math.PI, 0, 'YXZ'); p.position.set(at[0], at[1], z); if (c === 'grey') p.scale.y *= 0.3; B.add(p); if (c !== 'grey') { p.visible = false; at.p = p; } } return at.p; });
  G.add(K.far(B, 70)); G.box({ x: 0, y: 0, z: BOARD + 0.6, w: 11.6, h: 10, d: 1.4, mesh: false, name: 'puzzle' }); const ring = G.add(K.pool(3.2, 0xffd94a, 0.5)); ring.position.set(0, 0.06, BOARD - 3.4);
}
