// TINY TEAM · level 3: WHERE IS IT? (Coder 3, 23 Dec 2026). The children's room in the night, a tent of light at its end. Seven puzzle pieces are lost.
// Foxino has a lantern with moonlight in it: it shows what is hidden, and the stars of light carry you only while it shines on them. Rob has the magnet: he lifts toys in a violet cloud of light, also with Foxino on top.
// One of them can read where the piece is ("It is under the red car."), the other one has the tool for it.
// The way (z): the rug 0 .. 26 (pieces 1, 2) | gate 31 | under the bed 34 .. 74: the puddle 41 .. 50, pieces 3, 4 | gate 80 | the toy chest 92 .. 114, 3.4 high (pieces 5, 6) | gate 126 | the puzzle 150 (piece 7: both carry it)
import * as THREE from '/penalty/lib/three.module.min.js';
import { makeProps, dressed as part, makeClay, cl, sm, mix, turn } from '../props.js?v=6';
import { place } from '../words.js?v=7';
import { material, floorMaterial, lantern, mushroom, string } from '../look.js?v=5';
import { iconHtml } from '../icons.js?v=2';
import * as ends from '../ends.js?v=6';

const RAIN = ['red', 'orange', 'yellow', 'green', 'blue', 'purple', 'pink'], CHEST = 92, TOP = 3.4, BOARD = 150, N = 7;
const HUES = { red: 0xd8342a, orange: 0xf07a1e, yellow: 0xf0b020, green: 0x2f9a52, blue: 0x2f6fe0, purple: 0x8450e0, pink: 0xe86aa8, paper: 0xc9a878 }, MOON = 0xb4c4ff, VIOLET = 0xa678ff;
const PUZ = [[-1, 0], [0, 0], [1, 0], [-1, 1], [0, 1], [1, 1], [0, 2]];   // (where the seven pieces belong on the board: a house, its roof comes last)

export default {
  id: 'l3', name: 'WHERE IS IT?', room: 'kids', area: { x: -21, z: -14, w: 42, d: 194 }, light: { moon: [0.13, 0.3, 0.94] }, time: 330, stars: [300, 540, 760], how: 'Seven puzzle pieces are lost. Find them before the lights go out!',
  powers: { a: { id: 'torch', name: 'LANTERN', icon: iconHtml('lantern') }, b: { id: 'magnet', name: 'MAGNET', icon: iconHtml('magnet') } },
  at: { a: { x: 1.3, z: -4 }, b: { x: -1.3, z: -4 }, yaw: 0 },

  build(G) {
    const D = G.data, K = D.K = makeProps(G); Object.assign(D, { n: 0, step: 0, sent: -1, torch: false, held: -1, mag: [], stars: [], search: [], piece: null, T: 0, bars: [] }); G.view.dist = 7; G.view.pitch = 0.3; G.view.high = 1.6;
    room(G, D, K);

    // ---------- 1, 2: the rug
    const cars = G.shuffle(['red', 'blue', 'yellow', 'green']).slice(0, 3), carAt = [[7.4, 6.5, 0.5], [-6.6, 8.5, -0.9], [2.4, 13.4, 1.9]];
    const c3 = cars.map((c, i) => magnetic(G, D, K, 'car', { color: c, size: 0.4, x: carAt[i][0], z: carAt[i][1], yaw: carAt[i][2], lim: [0, 24] })); D.search.push(lift(G, 'a', c3, 'car', cars));
    const cb = G.pick(['red', 'blue', 'green']), cd = G.pick(['orange', 'purple', 'yellow']); K.far(K.thing('ball', { color: cb, size: 0.3, x: 7, z: 20.5 })); K.far(K.thing('drum', { color: cd, size: 0.2, x: 0.6, z: 20.5 })); K.far(K.thing('teddy', { size: 0.26, x: -8, z: 20.5, yaw: Math.PI, w: 2.6, d: 2.4, h: 4.2 }));
    D.search.push(shine(G, 'b', [[place('next to', 'ball', cb), 10.4, 0, 20.5], [place('between', 'ball', cb, 'drum', cd), 3.7, 0, 20.5], [place('on', 'drum', cd), 0.6, 1.7, 20.5], [place('behind', 'teddy'), -8, 0, 23.6, 1], [place('in front of', 'teddy'), -8, 0, 17.4]]));
    D.bars.push(K.bar({ z: 27.4, w: 29, text: '2 PIECES FIRST', far: 45 })); G.gate({ x: 0, y: 0, z: 31, wall: 29, near: 3.2, wallColor: 0x6a3a22, color: 0x7a4626 });

    // ---------- 3, 4: under the bed. The puddle: only the glow stars, then the ruler for Foxino
    G.zone({ x: 0, y: -0.2, z: 45.5, w: 29, d: 8.6, h: 0.31 }, (w) => { K.snd('splash'); if (D.dry && D.dry[w] && G.mine(w)) G.P[w].safe.copy(D.dry[w]); G.back(w); });
    for (const [x, z, y] of [[0.6, 42.3, 0.5], [-1.6, 44.4, 0.8], [0.8, 46.6, 0.8], [-0.4, 48.7, 0.5]]) star(G, D, K, x, y, z);
    D.ruler = magnetic(G, D, K, 'ruler', { color: 'yellow', size: 0.36, wide: 1.8, x: 6.5, z: 57, yaw: Math.PI / 2, lim: [41, 60], hold: 5.6, goal: { x: 4.6, y: -0.04, z: 45.5, r: 5 } });
    D.goal = K.pool(1, 0xffd94a, 0.55); D.goal.scale.set(1.5, 1, 6.4); D.goal.position.set(4.6, 0.09, 45.5); D.goal.visible = false; G.only('b', G.add(D.goal));
    const hats = G.shuffle(['pink', 'green', 'blue', 'orange', 'white']).slice(0, 4), h4 = hats.map((c, i) => magnetic(G, D, K, 'hat', { color: c, size: 0.24, x: [-10, -4.3, 3.5, 9.8][i], z: [60.5, 58.8, 61.2, 60][i], lim: [52, 70], r: 2, h: 1.8 })); D.search.push(lift(G, 'a', h4, 'hat', hats));
    const s1 = G.pick(['red', 'blue']), s2 = G.pick(['green', 'yellow']); K.far(K.thing('shoe', { color: s1, size: 0.34, x: 6.6, z: 68.5, yaw: 1.4 })); K.far(K.thing('shoe', { color: s2, size: 0.34, x: -5.6, z: 68.5, yaw: 1.8 }));
    D.search.push(shine(G, 'b', [[place('in', 'shoe', s1), 6.6, 2.5, 70.4], [place('in', 'shoe', s2), -5.6, 2.5, 70.4], [place('next to', 'shoe', s1), 11, 0, 68.5], [place('between', 'shoe', s1, 'shoe', s2), 0.6, 0, 68.5], [place('next to', 'shoe', s2), -10.4, 0, 68.5]]));
    D.bars.push(K.bar({ z: 76.4, w: 29, text: '4 PIECES FIRST', color: 0x4c2c58, far: 45 })); G.gate({ x: 0, y: 0, z: 80, wall: 29, near: 3.2, wallColor: 0x4a2a52, color: 0x5a3a7a });

    // ---------- 5, 6: the toy chest. Rob lifts Foxino up on the block, Foxino lights the stars for Rob
    D.block = magnetic(G, D, K, 'block', { color: 'green', size: 0.3, part: { nx: 4, nz: 4 }, x: 5, z: 86.5, lim: [84, 94], up: 3.55, hold: 3, h: 1.2 });
    for (const [x, z, y] of [[-3.4, CHEST - 1.1, 0.75], [-5.6, CHEST - 1.1, 1.6], [-7.8, CHEST - 1.1, 2.45]]) star(G, D, K, x, y, z);
    const c1 = G.pick(['red', 'blue', 'purple']), c2 = G.pick(['pink', 'orange']); K.far(K.thing('cup', { color: c1, size: 0.24, x: -6, y: TOP, z: 97, yaw: 0.6, name: `${c1} cup` })); K.far(K.thing('crown', { size: 0.3, x: 1, y: TOP, z: 97 })); K.far(K.thing('book', { color: c2, size: 0.26, x: 8, y: TOP, z: 97, yaw: 0.2 }));
    D.search.push(shine(G, 'b', [[place('in', 'cup', c1), -6, TOP + 2.3, 97], [place('behind', 'cup', c1), -6, TOP, 99.4, 1], [place('between', 'cup', c1, 'crown'), -2.6, TOP, 97], [place('on', 'book', c2), 8, TOP + 0.95, 97], [place('next to', 'book', c2), 12.2, TOP, 97]]));
    const bx = G.shuffle(['red', 'orange', 'white', 'blue', 'green']).slice(0, 4), b4 = bx.map((c, i) => magnetic(G, D, K, 'box', { color: c, size: 0.2, x: [9, 3.2, -3.2, -9][i], y: TOP, z: [106, 107.6, 106, 107.6][i], lim: [103, 111] })); D.search.push(lift(G, 'a', b4, 'box', bx));
    G.gate({ x: 0, y: 0, z: 126, wall: 29, near: 6, wallColor: 0x6a3a22, color: 0x7a4626 }); for (const m of G.root.children) if (m.name === 'gate' && m.position.z > 100) K.far(m, 52);

    // ---------- 7: the puzzle
    board(G, D, K); D.last = G.item({ id: 'last', word: 'puzzle piece', mesh: jig('pink', 0.3), x: 1.5, y: 0, z: 133, weight: 2, r: 1.15, h: 0.5 }); D.last.lock();
    for (const [x, z, c, a] of [[-5.5, 138, 'red', 0.3], [5.2, 139.5, 'blue', 0.7], [-1.4, 142.4, 'white', 0.2]]) (D.dice = D.dice || []).push(K.far(K.thing('dice', { color: c, size: 0.42, x, z, yaw: a })));

    // the side contest: stars on the rug
    D.spots = Array.from({ length: 90 }, () => ({ x: G.rnd(-10, 10.5), z: G.rnd(-6.5, 10) })).filter((p) => carAt.every(([x, z]) => Math.hypot(p.x - x, p.z - z) > 4.4) && Math.hypot(p.x - 11, p.z + 3) > 3 && Math.hypot(p.x - 7, p.z - 20.5) > 3 && Math.hypot(p.x - 0.6, p.z - 20.5) > 2.4 && Math.hypot(p.x + 8, p.z - 20.5) > 3); D.next = 0;
    D.catch = [0, 1, 2].map(() => { const g = [K.mag.glow({ kind: 'star', size: 1.7, y: -99, color: 0xffd36a, k: 0 }), K.mag.glow({ size: 4.4, y: -99, color: 0xffa040, k: 0, pull: 1 })]; return { g, on: false, x: 0, z: 0, i: -1, asked: -9 }; });
    const seat = (c, n, at = G.T) => { const p = D.spots[(n * 3 + D.catch.indexOf(c)) % D.spots.length]; c.i = n; c.x = p.x; c.z = p.z; c.on = true; c.from = at; };   // (the place comes from the number alone: the same on both devices)
    D.duel = G.duel({ x: 11, y: 0, z: -3, name: 'CATCH THE STARS', how: 'Run and touch them. Who is faster?', look: [0, 3], secs: 20, start: () => { for (const c of D.catch) seat(c, 0); }, end: () => { for (const c of D.catch) c.on = false; },
      update: (d) => { D.catch.forEach((c, k) => { for (const w of d.near(c.x, c.z)) if (c.on && G.T > c.from + 0.15 && Math.hypot(G.P[w].pos.x - c.x, G.P[w].pos.z - c.z) < 1) d.touch(`${k}:${c.i}`, w, 'star', { k, i: c.i }); }); } });
    D.duel.got.star = ({ w, k, i, at }) => { const c = D.catch[k]; if (c.i !== i || !D.duel.on) return; G.fx.confetti(new THREE.Vector3(c.x, 1, c.z), 0.4, 8); K.snd('star'); D.duel.add(w, 1); seat(c, i + 1, at); };

    // ---------- what happens, on both devices in the same order
    G.on('step', ({ k }) => enter(G, k));
    G.on('torch', ({ on }) => { D.torch = on; G.pose('a', on ? 'hold' : ''); G.hot('a', 'power', on); K.snd('click'); });
    G.on('lit', ({ i }) => { const s = D.stars[i]; if (s.until < G.T) K.snd('glow'); s.until = G.T + 2.6; });
    G.on('look', ({ s, i, out }) => { const S = D.search[s], q = S.spots[i]; if (D.step !== S.step || q.seen) return; q.seen = true; q.mark.off(); if (i === S.right) reveal(G, D, K, S, q, out); else nothing(G, K, q); });
    G.on('lift', ({ i }) => { const m = D.mag[i]; if (D.held >= 0 || m.locked) return; D.held = i; m.t = 0; m.y0 = m.solid.y; m.vx = 0; G.speed('b', 0.72); G.pose('b', 'hold'); G.hot('b', 'power', true); K.snd('lift'); const S = D.search.find((s) => s.step === D.step && s.kind === 'lift'), q = S && S.spots.find((s) => s.m === m && !s.seen); if (q) { q.seen = true; q.mark.off(); Object.assign(q, { x: m.solid.x, y: m.solid.y, z: m.solid.z }); if (S.spots.indexOf(q) === S.right) reveal(G, D, K, S, q); else nothing(G, K, q); } });
    G.on('put', ({ i, x, z, home, goal }) => { const m = D.mag[i]; if (D.held !== i) return; D.held = -1; m.down = { t: 0, x0: m.solid.x, y0: m.solid.y, z0: m.solid.z, x: home ? m.home.x : x, z: home ? m.home.z : z }; m.down.y = goal ? m.goal.y : home ? m.home.y : under(G, m, x, z); if (goal) { m.locked = true; D.goal.visible = false; } if (D.piece && !D.piece.got) hop(D, D.piece); G.speed('b', 1); G.pose('b', ''); G.hot('b', 'power', false); });
    G.on('got', ({ n, w }) => { const p = D.piece; if (!p || p.n !== n || p.got) return; p.got = 0.001; D.n++; G.points(60, p.m.position); K.snd('found'); D.pieces[n].visible = true; G.big(`${D.n} / 7`, D.n === 6 ? 'only one more' : ''); G.act(w, 'throw'); if (D.bars[0] && D.n < 2) D.bars[0].say('1 MORE PIECE'); if (D.bars[1] && D.n === 3) D.bars[1].say('1 MORE PIECE'); });
    G.on('done', () => { if (D.fly) return; D.last.lock(); D.fly = { t: 0, from: D.last.pos.clone(), yaw: D.last.yaw }; G.tell('a', null); G.tell('b', null); G.points(100, D.last); K.snd('piece', 6); });
    ends.l3(G, { pieces: D.pieces, board: D.boardM, z: BOARD, hues: RAIN.map((n) => HUES[n]), clear: () => { const m = D.dice[2]; m.visible = false; m.userData.gone = true; } });   // (the film at the end: ends.js)
  },

  start(G) { enter(G, 0); },

  // the torch goes on and off with a tap, the magnet takes and puts down with a tap (so it is easy on a phone, and one player alone can do both)
  power(G, who, on) {
    const D = G.data; if (!on || !G.mine(who)) return; if (who === 'a') { G.emit('torch', { on: !D.torch }); return; }
    const p = G.P.b, K = D.K; if (D.held >= 0) { const m = D.mag[D.held], x = +m.solid.x.toFixed(2), z = +m.solid.z.toFixed(2), g = m.goal; if (g && Math.hypot(x - g.x, z - g.z) < g.r) { G.emit('put', { i: D.held, x: g.x, z: g.z, goal: 1 }); return; } if (Math.abs(z - 45.5) < 5 + (m === D.ruler ? 3 : 0) && G.P.b.pos.z < 60) { G.say('b', 'Not here!'); K.snd('no'); return; } if (Math.hypot(m.solid.x - p.pos.x, m.solid.z - p.pos.z) > 12) { G.emit('put', { i: D.held, home: 1 }); return; } G.emit('put', { i: D.held, x, z }); return; }
    let b = -1, bd = 2.6; const q = new THREE.Vector3(p.pos.x + Math.sin(p.yaw) * 1.4, p.pos.y + 0.6, p.pos.z + Math.cos(p.yaw) * 1.4); D.mag.forEach((m, i) => { if (m.locked || m.down) return; const d = G.W.near(m.solid, q.x, q.y, q.z); if (d < bd) { bd = d; b = i; } }); if (b >= 0) G.emit('lift', { i: b }); else { G.act('b', 'use'); K.snd('no'); G.say('b', 'Go to a toy and lift it!'); } },

  update(G, dt) {
    const D = G.data, K = D.K, a = G.P.a, b = G.P.b; D.T += dt; D.dry = D.dry || {}; for (const w of ['a', 'b']) { const p = G.P[w]; if (p.ground && !p.out && Math.abs(p.pos.z - 45.5) > 5.2) (D.dry[w] = D.dry[w] || new THREE.Vector3()).copy(p.pos); }   // (the last dry place: the water brings him back to it)
    // the light of the torch: on the device Foxino belongs to
    if (D.torch && G.mine('a') && !a.out) {
      const lit = (x, y, z, far = 9.5) => { const dx = x - a.pos.x, dz = z - a.pos.z, d = Math.hypot(dx, dz); return d < far && Math.abs(y - a.pos.y) < 5 && (d < 1 || Math.abs(turn(a.yaw, Math.atan2(dx, dz))) < 0.46); };
      D.stars.forEach((s, i) => { if (lit(s.x, s.y, s.z, 13) && s.until < G.T + 0.9 && G.T - s.asked > 0.4) { s.asked = G.T; G.emit('lit', { i }); } });
      const k = D.search.findIndex((s) => s.step === D.step && s.kind === 'torch'), S = D.search[k]; if (S && !D.piece) { let best = null, bd = 1e9; for (const q of S.spots) if (!q.seen && lit(q.x, q.y, q.z, 7)) { const dx = q.x - a.pos.x, dz = q.z - a.pos.z, d = Math.hypot(dx, dz), off = d * Math.abs(turn(a.yaw, Math.atan2(dx, dz))) + d * 0.12; if (off >= bd) continue; if (q.back) { D.ry = (D.ry || new THREE.Vector3()).set(a.pos.x, a.pos.y + 0.8, a.pos.z); if (G.W.ray(D.ry, new THREE.Vector3(dx / d, 0, dz / d), d, 0.1) < d - 1.2) continue; } best = q; bd = off; }   // (only the place in the middle of the light counts; behind a thing he has to go round it)
        S.spots.forEach((q, i) => { if (q.seen) return; q.w = q === best ? (q.w || 0) + dt : 0; if (q.w > 0.55 && G.T - (q.asked || -9) > 0.6) { q.asked = G.T; const dx = q.x - a.pos.x, dz = q.z - a.pos.z, d = Math.hypot(dx, dz) || 1, free = G.W.ray((D.ry = D.ry || new THREE.Vector3()).set(a.pos.x, a.pos.y + 0.6, a.pos.z), new THREE.Vector3(dx / d, 0, dz / d), 2.2, 0.1), t = Math.max(0.2, Math.min(1.7, d, free - 0.5)) / d, ox = a.pos.x + dx * t, oz = a.pos.z + dz * t, f = G.W.floor(ox, a.pos.y + 1.4, oz, 0); G.emit('look', { s: k, i, out: [+ox.toFixed(2), +(f ? f.y : a.pos.y).toFixed(2), +oz.toFixed(2)] }); } }); }
    }
    for (const s of D.stars) { for (const w of ['a', 'b']) { const p = G.P[w].pos; if (s.until > G.T && s.until < G.T + 0.95 && Math.abs(p.y - s.y - 0.3) < 0.3 && Math.hypot(p.x - s.x, p.z - s.z) < 1.3) s.until = G.T + 0.95; }   // (a star that carries somebody stays on)
      const on = s.until > G.T; if (on !== s.m.solid.solid) s.m.solid.solid = on; }
    // who takes the piece
    const p = D.piece; if (p && !p.got && p.t > 0.8) for (const w of ['a', 'b']) if (G.mine(w) && G.T - p.asked > 0.4 && Math.hypot(G.P[w].pos.x - p.x, G.P[w].pos.z - p.z) < 1.5 && Math.abs(G.P[w].pos.y - p.y) < 2.4) { p.asked = G.T; G.emit('got', { n: p.n, w }); }
    // the host watches when the next part begins
    if (G.host && D.sent < D.step) { const f = STEPS[D.step].done; if (f && f(G, D)) { D.sent = D.step; G.emit('step', { k: D.step + 1 }); } }
    if (G.host && STEPS[D.step].last && !D.fly && G.T - (D.doneAt || -9) > 1 && D.last.up && Math.hypot(D.last.pos.x, D.last.pos.z - BOARD + 3.4) < 2.6) { D.doneAt = G.T; G.emit('done', {}); }
    if (D.fly && !D.fly.won && D.fly.t > 1) { D.fly.won = true; G.after(0.9, () => G.win()); }
    if (G.left < 30 && !D.warned && !D.fly) { D.warned = true; G.big('HURRY UP!', 'The lights are going out.'); }
  },

  fell(G, who) { const D = G.data; if (who === 'b' && D.held >= 0 && G.mine('b')) G.emit('put', { i: D.held, home: 1 }); },

  draw(G, rdt) { const D = G.data; D.K.tick(rdt); tools(G, D, rdt); looks(G, D, rdt); },

  end(G) { const D = G.data; D.K.loop('magnet', 0); D.K.loop('torch', 0); G.pose('a', ''); G.pose('b', ''); for (const m of [D.beam, D.patch]) if (m) m.visible = false; },
};

// ---------- the parts of the way, one after the other. enter = on both devices, done = only the host asks
const all = (G, f) => ['a', 'b'].every((w) => !G.P[w].out && f(G.P[w]));
const STEPS = [
  { s: 0, done: (G, D) => D.n > 0 }, { s: 1, done: (G, D) => D.n > 1 },
  { on(G, D) { D.bars[0].open(); G.big('WELL DONE!', 'The way is open.'); tip(G, null, null); }, done: (G) => all(G, (p) => p.pos.z > 32.4) },
  { on(G, D) { tip(G, 'Shine your <b>lantern</b> on the <b>stars</b>. Rob can walk on them.', 'Jump on the <b>stars</b> when Foxino shines on them.'); D.goal.visible = true; }, done: (G) => G.P.b.pos.z > 50.4 && G.P.b.ground },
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
  if (S.s != null) { const q = D.search[S.s], w = G.other(q.r), n = { a: 'FOXINO', b: 'ROB' }; q.step = k; G.tell(q.r, `“${q.spots[q.right].text}”`, { tag: `READ IT TO ${n[w]}` }); G.tell(w, q.kind === 'lift' ? 'Listen to Foxino. Lift the right toy with your <b>magnet</b>.' : 'Listen to Rob. Shine your <b>lantern</b> on the right place.', { tag: `LISTEN TO ${n[q.r]}` }); for (const s of q.spots) { if (!s.mark) s.mark = D.K.mark(w); const y = q.kind === 'lift' ? s.m.solid.y + s.m.solid.h + 1.1 : s.y + 1.2; s.mark.at(q.kind === 'lift' ? s.m.solid.x : s.x, y, q.kind === 'lift' ? s.m.solid.z : s.z); } }
}

// ---------- the searches
const lift = (G, r, ms, name, colors) => ({ r, kind: 'lift', step: -1, right: Math.floor(G.rnd(0, ms.length)), spots: ms.map((m, i) => ({ m, text: place('under', name, colors[i]) })) });
const shine = (G, r, l) => ({ r, kind: 'torch', step: -1, right: Math.floor(G.rnd(0, l.length)), spots: l.map(([text, x, y, z, back]) => ({ text, x, y, z, back })) });
function reveal(G, D, K, S, q, out) {
  const n = D.n, m = jig(RAIN[n], 0.15); m.rotation.x = -Math.PI / 2; m.rotation.order = 'YXZ'; G.add(m); const y = S.kind === 'lift' ? q.y : q.y; const o = out || [q.x, y, q.z]; D.piece = { n, m, x: o[0], y: o[1], z: o[2], from: { x: q.x, y, z: q.z }, t: 0, got: 0, asked: -9 }; for (const s of S.spots) if (s.mark) s.mark.off(); K.snd('piece', n); G.fx.confetti(new THREE.Vector3(q.x, y + 1, q.z), 0.5, 12); if (S.kind === 'lift') hop(D, D.piece); tip(G, 'There it is! <b>Take it!</b>', 'There it is! <b>Take it!</b>'); }
// a piece never lies inside a toy: when Rob puts one down on it, it hops to a free place in front (every device works out the same place)
function hop(D, p) {
  const free = (x, z) => Math.abs(x) < 12.4 && !D.mag.some((m, i) => { if (i === D.held) return false; const s = m.solid, q = m.down || s; return Math.hypot(x - q.x, z - q.z) < Math.max(s.w, s.d) / 2 + 0.7; });
  if (free(p.x, p.z)) return; const x0 = p.x, z0 = p.z; for (let r = 1; r < 8; r += 0.7) for (let k = 0; k < 9; k++) { const a = Math.PI + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 0.35, x = x0 + Math.sin(a) * r, z = z0 + Math.cos(a) * r; if (!free(x, z)) continue; const m = p.m.position; p.from = p.t > 0.3 ? { x: m.x, y: m.y - 1.05, z: m.z } : p.from; if (p.t > 0.3) p.t = 0.12; p.x = x; p.z = z; return; }
}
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
function star(G, D, K, x, y, z) {
  const holder = new THREE.Group(), C = makeClay(), P = Array.from({ length: 10 }, (_, i) => { const a = i * Math.PI / 5, q = i % 2 ? 0.62 : 1.24; return [Math.sin(a) * q, Math.cos(a) * q]; }); for (let i = 0; i < 10; i += 2) C.flat({ pts: [[0, 0], P[(i + 9) % 10], P[i], P[i + 1]], color: 0xffffff }); const top = C.geo(), mats = [];
  for (const [k, yy, o] of [[1, 0.29, 1], [0.8, 0.31, 0.5]]) { const m = new THREE.Mesh(top, new THREE.MeshBasicMaterial({ color: 0xffd36a, transparent: true, opacity: 0.1, depthWrite: false, fog: false })); m.scale.setScalar(k); m.position.y = yy; m.userData = { noCast: true, o }; m.renderOrder = 4; holder.add(m); mats.push(m.material); m.material.userData.o = o; }
  const c = G.cyl({ x, y, z, r: 1.05, h: 0.3, mesh: holder, solid: false, safe: false, cam: false }), g = K.mag.glow({ x, y: y + 0.1, z, size: 4.2, color: 0xffb648, k: 0.12, pull: 2.8 }), L = K.mag.lamp({ x, z, r: 3.4, color: 0xffb648, k: 0 }); D.stars.push({ m: c, x, y, z, g, L, until: -9, asked: -9, mats, k: 0 }); return c; }
// a puzzle piece: the same shape as the one in parts.js, for a tenth of its triangles. It lies flat, its middle in 0, 0, eight wide before size
let JIG = null; function jigShape() { const s = new THREE.Shape(), a = 4, k = 1.35, P = Math.PI; s.moveTo(-a, -a); s.lineTo(-k * 0.7, -a); s.absarc(0, -a + k * 0.75, k, -P * 0.75, P * 1.75, true); s.lineTo(a, -a); s.lineTo(a, -k * 0.7); s.absarc(a + k * 0.75, 0, k, -P * 0.75, P * 0.75, false); s.lineTo(a, a); s.lineTo(k * 0.7, a); s.absarc(0, a + k * 0.75, k, -P * 0.25, P * 1.25, false); s.lineTo(-a, a); s.lineTo(-a, k * 0.7); s.absarc(-a + k * 0.75, 0, k, P * 0.75, -P * 0.75, true); s.lineTo(-a, -a); return s; }
function jig(color, size, o = {}) { if (!JIG) { JIG = new THREE.ExtrudeGeometry(jigShape(), { depth: 1, bevelEnabled: true, bevelThickness: 0.28, bevelSize: 0.28, bevelOffset: -0.28, bevelSegments: 1, curveSegments: 5 }).rotateX(-Math.PI / 2).translate(0, 0.28, 0); } const C = makeClay(); C.add(JIG, { color: HUES[color], grad: 0.4, k: 'wax' }); const m = C.mesh({ name: 'piece', mat: { self: o.self ?? 1.25 } }); m.scale.setScalar(size); return m; }

// ---------- what they hold, and what is seen of it
function tools(G, D, rdt) {
  const K = D.K, M = K.mag; if (!D.beam) {
    const C = makeClay(), brass = 0xb4813a, h = (o) => C.cyl({ n: 8, color: brass, k: 'brass', ...o }); h({ r: 0.13, r2: 0.11, h: 0.05 }); C.cyl({ y: 0.05, r: 0.092, h: 0.2, n: 8, b: 0.02, color: MOON, grad: 0, k: 'lampglass' }); for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.78; C.box({ x: Math.cos(a) * 0.11, y: 0.04, z: Math.sin(a) * 0.11, w: 0.022, h: 0.22, d: 0.022, hard: 1, color: brass, k: 'brass' }); } C.turn({ y: 0.25, pts: [[0.14, 0], [0.12, 0.025], [0.05, 0.09], [0.03, 0.12], [0, 0.125]], n: 8, color: brass, k: 'brass' }); C.add(new THREE.TorusGeometry(0.055, 0.012, 4, 10), { y: 0.42, color: brass, k: 'brass' }); const T = C.mesh({ name: 'lantern', mat: { self: 1.15 } }); T.geometry.translate(0, -0.46, 0); G.add(T); D.torchM = T; D.tg = [M.glow({ size: 1.1, color: MOON, k: 0.6, pull: 0.12 }), M.glow({ kind: 'spark', size: 1.6, color: MOON, k: 0, pull: 0.2 })];   // (its foot hangs under the hand)
    D.beam = G.add(K.cone({ len: 9, r: 3.1, color: 0x9fb2ff })); D.patch = G.add(K.pool(3.2, 0xaebcff, 0.5)); D.magM = G.add(part('magnet', { size: 0.062, lite: 1 })); D.cloud = Array.from({ length: 15 }, (_, i) => M.glow({ size: 1.6, color: i % 3 ? VIOLET : 0xff9adf, k: 0, y: -99, pull: 1.6 })); D.stream = Array.from({ length: 7 }, () => M.glow({ kind: 'spark', size: 0.8, color: 0xd0b0ff, k: 0, y: -99 })); D.beam.visible = D.patch.visible = false; }
  const a = G.P.a, b = G.P.b, ya = G.FIG.a.y ?? a.pos.y, yb = G.FIG.b.y ?? b.pos.y, on = D.torch && !a.out; D.tk = (D.tk ?? 0) + ((on ? 1 : 0) - (D.tk ?? 0)) * (1 - Math.exp(-14 * rdt));
  D.torchM.visible = !a.out && !a.carry; const up = mix(0.72, 1.16, D.tk), fo = mix(0.22, 0.62, D.tk), sd = mix(-0.4, 0, D.tk), q = D.torchM.position; if (G.FIG.a.tool) G.FIG.a.tool(q); else q.set(a.pos.x + Math.sin(a.yaw) * fo + Math.cos(a.yaw) * sd, ya + up, a.pos.z + Math.cos(a.yaw) * fo - Math.sin(a.yaw) * sd); D.torchM.rotation.set(0.1 * Math.sin(K.t * 2.6) + 0.12 * Math.sin(K.t * 9) * Math.min(1, Math.hypot(a.vel.x, a.vel.z) / 3), a.yaw, 0.08 * Math.sin(K.t * 2.1), 'YXZ');
  const seen = D.torchM.visible ? 1 : 0; D.tg.forEach((g, i) => { g.move(q.x, q.y - 0.3, q.z, i ? 2.2 * D.tk : mix(1.1, 2.6, D.tk)); g.set(seen * (i ? 0.7 * D.tk : mix(0.5, 1, D.tk))); });
  D.beam.visible = D.patch.visible = D.tk > 0.05; if (D.beam.visible) { D.beam.position.set(q.x, q.y - 0.28, q.z); D.beam.rotation.set(0.05, a.yaw, 0, 'YXZ'); D.beam.scale.set(1, 1, D.tk); const x = a.pos.x + Math.sin(a.yaw) * 5.2, z = a.pos.z + Math.cos(a.yaw) * 5.2, f = G.W.floor(x, a.pos.y + 0.6, z, 0); D.patch.position.set(x, (f ? f.y : a.pos.y) + 0.1, z); D.patch.rotation.y = a.yaw; D.patch.scale.set(1, 1, 1.45); D.patch.visible = !!f; }
  M.carry(2, a.out ? null : { x: a.pos.x + Math.sin(a.yaw) * 4.6 * D.tk, y: ya + 1.8, z: a.pos.z + Math.cos(a.yaw) * 4.6 * D.tk, r: mix(3, 8.5, D.tk), color: MOON, k: mix(0.35, 1.7, D.tk) });
  const h = D.held >= 0 ? D.mag[D.held] : null; D.magM.visible = !b.out && !b.carry; const u = h ? 1 : 0; D.mk = (D.mk ?? 0) + (u - (D.mk ?? 0)) * (1 - Math.exp(-12 * rdt)); D.magM.position.set(b.pos.x + Math.sin(b.yaw) * mix(0.1, 0.66, D.mk) - Math.cos(b.yaw) * mix(0.42, 0, D.mk), yb + mix(0.5, 1.0, D.mk), b.pos.z + Math.cos(b.yaw) * mix(0.1, 0.66, D.mk) + Math.sin(b.yaw) * mix(0.42, 0, D.mk)); D.magM.rotation.set(mix(0.7, 1.4, D.mk), b.yaw + Math.PI, 0, 'YXZ'); if (G.FIG.b.tool) { G.FIG.b.tool(D.magM.position, D.mk); D.magM.translateY(-0.52); }
  // the violet cloud that carries the toy, and the sparks that run to it from the magnet
  if (h) D.last_ = { x: h.position.x, y: h.position.y, z: h.position.z, w: h.solid.w, d: h.solid.d, h: h.solid.h }; const o = D.last_; if (o && D.mk > 0.01) { const m = D.magM.position; D.cloud.forEach((g, i) => { const t = K.t * (0.7 + (i % 4) * 0.16) * (i % 2 ? 1 : -1) + i * 2.4, k = 0.42 + 0.16 * Math.sin(K.t * 1.7 + i), low = i < 10; g.move(o.x + Math.cos(t) * (o.w || 2) * k, o.y + (low ? -0.05 : o.h * (0.3 + 0.12 * (i % 5))) + 0.16 * Math.sin(K.t * 2 + i * 1.7), o.z + Math.sin(t) * (o.d || 2) * k, (low ? 0.75 : 0.5) * Math.min(3.4, 1 + 0.45 * Math.max(o.w || 2, o.d || 2))); g.set(D.mk * (low ? 0.42 : 0.26)); }); D.stream.forEach((g, i) => { const t = (K.t * 1.1 + i / 7) % 1; g.move(mix(m.x, o.x, t) + 0.25 * Math.sin(i * 2.3 + K.t * 5), mix(m.y + 0.2, o.y + 0.2, t) + 0.35 * Math.sin(Math.PI * t), mix(m.z, o.z, t)); g.set(D.mk * 1.1 * Math.sin(Math.PI * t)); }); M.carry(3, { x: o.x, y: o.y - 0.4, z: o.z, r: 5.5, color: VIOLET, k: 1.5 * D.mk }); D.clOn = true; } else if (D.clOn) { D.clOn = false; for (const g of [...D.cloud, ...D.stream]) { g.move(0, -99, 0); g.set(0); } M.carry(3, null); }
  K.loop('magnet', h ? 1 : 0, { vol: 0.35 }); K.loop('torch', on ? 1 : 0, { vol: 0.35 });
}
function looks(G, D, rdt) {
  const K = D.K; for (const s of D.stars) { const left = s.until - G.T, on = left > 0; s.k += ((on ? 1 : 0) - s.k) * (1 - Math.exp(-10 * rdt)); const blink = on && left < 0.9 ? 0.55 + 0.45 * Math.sin(K.t * 24) : 1; for (const m of s.mats) { m.opacity = (0.16 + 0.8 * s.k * blink) * m.userData.o; m.color.setHex(on ? 0xf2a93c : 0xa898ff); } s.g.set((0.12 + 0.75 * s.k * blink)); const l = Math.round(s.k * 12) / 12; if (l !== s.lk && s.L.c) { s.lk = l; s.L.k = 1.3 * l; K.mag.dirty(); } }
  if (D.goal && D.goal.visible) D.goal.material.color.set(0xffd94a).multiplyScalar(0.4 + 0.2 * Math.sin(K.t * 4));
  const p = D.piece, pg = D.pg || (D.pg = [K.mag.glow({ size: 3.6, y: -99, k: 0, pull: 1 }), K.mag.glow({ kind: 'spark', size: 3, y: -99, k: 0 })]); if (p) { p.t += rdt; const m = p.m; if (p.col !== p.n) { p.col = p.n; pg[0].tone(HUES[RAIN[p.n]]); pg[1].tone(0xffe6b0); } const gk = sm(p.t / 0.4) * (p.got ? Math.max(0, 1 - p.got) : 1); pg.forEach((g, i) => { g.move(m.position.x, m.position.y, m.position.z); g.set(gk * (i ? 0.8 + 0.4 * Math.sin(K.t * 5) : 0.9)); }); m.rotation.y += rdt * 1.6; if (!p.got) { const f = p.from, k = sm(p.t / 0.9 - 0.12); m.position.set(mix(f.x, p.x, k), mix(f.y, p.y, k) + 1.05 + 0.12 * Math.sin(K.t * 3) - 0.8 * (1 - sm(p.t / 0.4)) + 1.6 * Math.sin(Math.PI * k), mix(f.z, p.z, k)); m.scale.setScalar(0.15 * sm(p.t / 0.35)); } else { p.got += rdt / 0.7; m.position.y += rdt * 7 * p.got; m.scale.setScalar(0.15 * (1 - sm(p.got))); m.rotation.y += rdt * 14; if (p.got >= 1) { m.removeFromParent(); D.piece = null; for (const g of pg) { g.move(0, -99, 0); g.set(0); } } } }
  for (const s of D.search) if (s.step === D.step && s.kind === 'lift') for (const q of s.spots) if (q.mark && q.mark.on) { q.mark.x = q.m.position.x; q.mark.z = q.m.position.z; q.mark.m.position.x = q.mark.x; q.mark.m.position.z = q.mark.z; }
  if (D.fly) { const f = D.fly, m = D.last.mesh; f.t += rdt / 1.1; const k = sm(f.t), g = D.pieces[6]; g.getWorldPosition(D.v || (D.v = new THREE.Vector3())); m.position.lerpVectors(f.from, D.v, k); m.position.y += 1.6 * Math.sin(Math.PI * k); m.rotation.set(mix(0, Math.PI / 2, k), mix(f.yaw, Math.PI, k), 0, 'YXZ'); m.scale.setScalar(0.3); if (f.t >= 1 && !f.in) { f.in = true; m.visible = false; g.visible = true; K.snd('found'); G.big('THE PUZZLE IS READY!', ''); for (const x of [-4, 0, 4]) G.fx.confetti(new THREE.Vector3(x, 6, BOARD - 1), 1, 22); } if (f.in) D.boardM.rotation.z = 0.02 * Math.sin(K.t * 9) * Math.max(0, 1 - (f.t - 1)); }
  for (const c of D.catch) { const k = c.on && G.T > c.from ? Math.min(1, (G.T - c.from) * 6) : 0; if (!k && !c.was) continue; c.was = k; for (const [i, g] of c.g.entries()) { g.move(c.x, k ? 1.15 + 0.16 * Math.sin(K.t * 4 + c.x) : -99, c.z); g.set(k * (i ? 0.7 : 1.4)); } }
  // the lights go out: the last minute gets darker
  K.mag.dim = 0.45 + 0.55 * sm(cl(G.left / 60));
}

// ---------- the room
function room(G, D, K) {
  const M = K.mag, MAG = M.quiet ? null : M, wood = 0x5e2f1a, brass = 0xb4813a;
  G.box({ x: 0, y: -1, z: 78, w: 60, h: 1, d: 210, mesh: false }); for (const s of [-1, 1]) G.box({ x: s * 14.8, y: 0, z: 68, w: 0.6, h: 16, d: 170, mesh: false, cam: false }); for (const z of [-9.5, 157]) G.box({ x: 0, y: 0, z, w: 30, h: 16, d: 0.6, mesh: false, cam: false });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(52, 206).rotateX(-Math.PI / 2), floorMaterial({ kind: 'boards', size: [4.2, 24], color: 0x84451f, color2: 0x54281a, line: 0x1c0c0a })); floor.position.set(0, 0, 78); floor.receiveShadow = true; floor.userData.noCast = true; floor.name = 'floor'; G.add(floor);
  const C = makeClay({ hard: 0.3, thin: 0.75 }), P = makeClay({ hard: 0.3 }), U = [makeClay({ thin: 0.6 }), makeClay({ thin: 0.6 })];
  // the walls: dark red paper, high windows, the night behind them
  const wins = (z) => z.map((q) => ({ z: q, w: 13, y0: 8, y1: 29 })); for (const s of [-1, 1]) K.wall(C, { x: s * 25, z0: -24, z1: 180, color: 0x54202c, wood, wins: wins(s < 0 ? [2, 90, 134] : [18, 88, 136]) });
  { const S = new THREE.Shape(); S.moveTo(-26, 0); S.lineTo(26, 0); S.lineTo(26, 60); S.lineTo(-26, 60); S.lineTo(-26, 0); const H = new THREE.Path(); H.moveTo(-8, 20); H.lineTo(-8, 32); H.absarc(5, 32, 13, Math.PI, 0, true); H.lineTo(18, 20); H.lineTo(-8, 20); S.holes.push(H); C.add(new THREE.ShapeGeometry(S, 9), { z: 180, yaw: Math.PI, x: 0, color: 0x54202c, grad: 0, k: 'cloth' }); for (const [x, y, w, h] of [[-5, 19.2, 28, 0.9], [-5, 20, 0.5, 25], [-5, 32, 26, 0.5]]) C.box({ x, y, z: 179.7, w, h, d: 0.6, hard: 1, color: wood, k: 'wood' }); }
  G.add(C.mesh({ name: 'walls', cast: false }));
  for (const [x, z, s] of [[-7, 4, -1], [7, 20, 1], [-6, 98, -1], [6, 104, 1], [-6, 138, -1], [7, 142, 1]]) { if (Math.abs(z - 101) > 6) M.window({ x, z, w: 9, d: 20, yaw: Math.PI / 2, k: 0.8 }); if (z < 30 || z > 130) M.beam({ x, z, w: 13, d: 9, h: 22, yaw: Math.PI / 2, lean: [s * 1.1, 0], k: 0.09, color: 0x8f8ce8 }); }
  // small stars of light on the walls, as from a night lamp
  { let a = 5; const R = () => { a = (a * 16807) % 2147483647; return (a & 0xffffff) / 0x1000000; }; for (let i = 0; i < 54; i++) { const s = i % 2 ? 1 : -1, z = -6 + R() * 180, y = 5 + R() * 20; if ([2, 90, 134, 18, 88, 136].some((q) => Math.abs(q - z) < 8 && y > 7)) continue; M.glow({ kind: 'star', x: s * 24.7, y, z, size: 1 + R() * 1.6, color: [0xffc46a, 0xff9ab8, 0xb8a4ff][i % 3], k: 0.55, speed: 0.4 }); } }
  // the carpet with the golden star, and the bank of the puddle
  K.rug({ x: 0, z: 9, w: 27, d: 33, dark: 0x4c1410, mid: 0x9c4014, gold: 0xffcb6a, pale: 0xfff0c8, motif: 'star', seed: 3 });
  const pud = (g, y, color, k, z0 = 45.5) => P.flat({ pts: Array.from({ length: 40 }, (_, i) => { const a = i / 40 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); return [Math.sign(c) * Math.abs(c) ** 0.5 * (17 + g), z0 + Math.sign(s) * Math.abs(s) ** 0.6 * (4.5 + g) + 0.35 * Math.sin(i * 1.7)]; }), y, color, k }); pud(0.3, 0.03, 0x1e0e18, 'matt'); pud(0.05, 0.045, 0x5a78c8, 'glow'); pud(-0.12, 0.055, 0x122a66, 'glow'); pud(-1, 0.065, 0x1a3c88, 'glow'); pud(-2.4, 0.075, 0x2450a4, 'glow'); G.add(P.mesh({ name: 'puddle', cast: false }));
  for (let i = 0; i < 26; i++) M.glow({ kind: 'spark', x: ((i * 7.3) % 29) - 14.5, y: 0.2, z: 42 + ((i * 3.7) % 7), size: 0.5 + (i % 4) * 0.28, color: i % 3 ? 0xbcd0ff : 0xffd8a0, k: 0.8, speed: 0.5 });
  // the bed over them
  C.box({ x: 0, y: 11, z: 55, w: 36, h: 2, d: 46, r: 0.6, color: wood, k: 'wood' }); C.box({ x: 0, y: 13, z: 55, w: 34, h: 3.4, d: 45, r: 1.4, color: 0xb89c80, k: 'cloth' }); C.box({ x: 0, y: 14.4, z: 60, w: 36.4, h: 3, d: 36, r: 1.3, color: 0x3c2c86, k: 'cloth' }); for (const x of [-15.6, 15.6]) for (const z of [34.5, 75]) { C.cyl({ x, y: 0, z, r: 1.5, r2: 1.7, h: 11.4, n: 12, color: wood, k: 'wood' }); C.ring({ x, y: 0.03, z, r: 1.7, r2: 2.4, n: 14, color: 0x1a0a10 }); }
  G.add(C.mesh({ name: 'bed' }));
  for (const s of [-1, 1]) { const g = new THREE.BufferGeometry(), V = [], I = []; for (let i = 0; i <= 22; i++) { const z = 42.4 + i * 1.62, y = 6.4 + 0.9 * Math.sin(i * 1.25) + 0.4 * Math.sin(i * 2.9); V.push(s * 18.3, 14.8, z, s * (18.6 + 0.35 * Math.sin(i * 1.9)), y, z); if (i < 22) { const k = i * 2; I.push(k, k + 1, k + 2, k + 2, k + 1, k + 3, k, k + 2, k + 1, k + 2, k + 3, k + 1); } } g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setIndex(I); const q = g.toNonIndexed(); q.computeVertexNormals(); P.add(q, { color: 0x3c2c86, k: 'cloth' }); }
  // the light under it: mushrooms and small lights along its edge
  [[-12.6, 36.2, 0.9, 0x6ff0d8], [12.4, 38.4, 0.7, 0xb49aff], [-13.2, 51.8, 0.8, 0xb49aff], [12.6, 52.6, 1, 0x6ff0d8], [-13, 64.6, 0.9, 0x6ff0d8], [13, 65.6, 0.8, 0xb49aff], [13.2, 73.6, 0.9, 0x6ff0d8], [-13.2, 73.8, 0.8, 0xb49aff]].forEach(([x, z, k, c], i) => { const Q = U[z < 58 ? 0 : 1]; mushroom(Q, { x, z, s: k, yaw: i, glow: c, color: c === 0x6ff0d8 ? 0x3a3a9c : 0x5a2f86, MAG, r: 10, k: 1.15, wake: 15 }); if (i % 2 === 0) mushroom(Q, { x: x + (x > 0 ? -1.7 : 1.7) * k, z: z + 0.9, s: k * 0.5, yaw: i * 2, glow: c, color: 0x4a3090, roll: 0.12 }); });
  string(P, [[-17.6, 11, 31.6], [-6, 11, 31.6], [6, 11, 31.6], [17.6, 11, 31.6]], { MAG, sag: 0.1, gap: 1.5, colors: [0xffc46a, 0xff9ab8, 0xb8a4ff] }); string(P, [[-24, 13, 13], [-8, 11, 14.5], [8, 11, 12.5], [24, 13, 14]], { MAG, sag: 0.1, gap: 1.9 });
  G.add(P.mesh({ name: 'under', cast: false })); U.forEach((q, i) => K.far(G.add(center(q.mesh({ name: 'mushrooms' + i, cast: false }))), i ? 34 : 25));
  // the toy chest one climbs on, with its lid flat, and the way down
  C.box({ w: 29.2, h: TOP - 0.02, d: 22, r: 0.35, color: 0x74381c, k: 'wood' }); C.box({ y: TOP - 0.55, w: 29.6, h: 0.52, d: 22.4, r: 0.2, color: 0x4c2212, k: 'wood' }); for (const x of [-13.4, -5, 5, 13.4]) { C.box({ x, y: 0.05, z: -11.03, w: 1.1, h: TOP - 0.6, d: 0.14, hard: 1, color: brass, k: 'brass' }); C.ball({ x, y: 1.3, z: -11.14, r: 0.24, n: 7, color: brass, k: 'brass' }); } C.turn({ y: 1, z: -11, pts: [[0.9, -0.1], [0.9, 0.1], [0, 0.1]], pitch: -Math.PI / 2, n: 14, color: brass, k: 'brass' });
  G.box({ x: 0, y: 0, z: CHEST + 11, w: 29.2, h: TOP, d: 22, mesh: C.mesh({ name: 'chest' }), name: 'toy chest' }); K.rug({ x: 0, y: TOP - 0.02, z: CHEST + 11, w: 27, d: 19.4, dark: 0x1a1250, mid: 0x44308e, gold: 0xffd88a, pale: 0xe4e0ff, motif: 'moon', seed: 8 });
  G.ramp({ x: 0, y: 0, z: CHEST + 22 + 4, w: 7, h: TOP, d: 8, yaw: Math.PI, color: 0x7a4524, look: 'wood' });
  // old books along both sides, now and then a stack with a candle on it
  const COL = [0x6a1f2c, 0x2a3a72, 0x1f5048, 0x7a3a1a, 0x43266a, 0x6a2f4c, 0x2f5a34, 0x5a2412]; let i = 0; const wallOf = (z0, z1, name, R) => { for (const s of [-1, 1]) G.box({ x: s * 20, y: 0, z: (z0 + z1) / 2, w: 7.6, h: 4.4, d: z1 - z0, mesh: false, cam: true });   /* (the lens stops at the books: it was inside one of them at the golden bell) */ for (const s of [-1, 1]) for (let z = z0; z < z1;) { const d = 1.5 + ((i * 7) % 5) * 0.42, h = 4.4 + ((i * 5) % 7) * 0.72, c = COL[(i * 3 + (s > 0 ? 1 : 0)) % 8]; if (i % 8 === 4) { let y = 0; for (let k = 0; k < 3; k++) { const hh = 1.15 + (k % 2) * 0.3; C.in({ x: s * 19, y, z: z + 2.7, yaw: (k - 1) * 0.12 }, () => { C.box({ w: 6.4, h: hh, d: 5, r: 0.2, color: COL[(i + k * 3) % 8], k: 'cloth' }); C.box({ x: -s * 0.1, y: 0.18, w: 6.36, h: hh - 0.36, d: 5.08, r: 0.1, color: 0xc8a468, k: 'paper' }); }); y += hh; } K.stand(C, { x: s * 17.2, y, z: z + 2.7, h: 1.2, ch: 1.9, wake: 17, r: 11, k: 1.15 }); z += 5.6; } else { C.box({ x: s * 20, y: 0, z: z + d / 2, w: 7.6, h, d: d * 0.96, r: 0.24, color: c, k: 'cloth' }); for (const q of [0.14, 0.8]) C.box({ x: s * 16.18, y: h * q, z: z + d / 2, w: 0.16, h: 0.26, d: d * 0.97, hard: 1, color: brass, k: 'brass' }); z += d; } i++; } K.far(G.add(center(C.mesh({ name, cast: false }))), R); };
  wallOf(-10, 31, 'books1', 42); wallOf(80, 126, 'books2', 52); wallOf(126, 158, 'books3', 48);
  // lanterns where the way goes on
  const N = (z0, L) => { for (const [x, y, z, k] of L) lantern(C, { x, y, z, s: k || 0.8, MAG, wake: 16, r: 10, k: 1 }); K.far(G.add(center(C.mesh({ name: 'lanterns' + z0, cast: false }))), 40); };
  N(28, [[-7.4, 0, 29], [7.4, 0, 29], [-13.4, 0, 16.5, 0.9], [13.4, 0, 3.5, 0.9]]); N(78, [[-7.4, 0, 78], [7.4, 0, 78], [-11, 0, 88.6, 0.9], [12.6, 0, 89.4, 0.9]]); N(94, [[-13.2, TOP, 94.4], [13.2, TOP, 94.4], [-13.2, TOP, 112], [13.2, TOP, 112]]); N(126, [[-6, 0, 123.6], [6, 0, 123.6], [-11.6, 0, 131, 0.9], [11.8, 0, 136, 0.9], [-8, 0, 148.4, 1.1], [8, 0, 148.4, 1.1]]);
  // soft pools on the way itself: the floor where one plays is never lost in the dark
  for (const [x, z, rad, k] of [[0, -3, 10, 1.3], [7.4, 6.5, 8, 1.2], [-6.6, 8.5, 8, 1.2], [2.4, 13.4, 7, 1.1], [0, 20.5, 13, 0.7], [0, 27, 8, 0.6], [0, 34.5, 9, 0.5], [0, 97, 13, 0.6], [0, 106.5, 14, 0.75], [0, 118, 8, 0.7], [0, 133, 11, 0.8], [0, 145, 9, 0.9]]) M.lamp({ x, z, r: rad, k, color: 0xffa552 }); for (const [x, z, rad, k] of [[-0.6, 56, 14, 0.85], [0, 67.5, 14, 0.65], [0.4, 40, 7, 0.6]]) M.lamp({ x, z, r: rad, k, color: 0xa48cff });
  M.flies(14, { x: 0, y: 0.6, z: 10, w: 26, h: 4, d: 30 }, 0xffcf70); M.flies(16, { x: 0, y: 0.5, z: 55, w: 26, h: 5, d: 38 }, 0x9af0e0); M.flies(12, { x: 0, y: TOP + 0.5, z: 103, w: 26, h: 4, d: 20 }, 0xffcf70); M.flies(12, { x: 0, y: 0.6, z: 140, w: 24, h: 6, d: 26 }, 0xffcf70); M.dust(18, { x: 0, y: 0, z: 10, w: 26, h: 9, d: 30 }); M.dust(14, { x: 0, y: 0, z: 138, w: 26, h: 9, d: 30 });
  // the tent of light behind the puzzle
  const pi = Math.PI; C.in({ x: 0, z: 170, yaw: pi }, () => { const n = 9, R = 12, h = 19; for (let j = 0; j < n; j++) { const a0 = pi / 2 + 0.36 + j / n * (2 * pi - 0.72), a1 = pi / 2 + 0.36 + (j + 1) / n * (2 * pi - 0.72), c0 = Math.cos(a0) * R, s0 = Math.sin(a0) * R, c1 = Math.cos(a1) * R, s1 = Math.sin(a1) * R, q = 0.42, m = h * 0.56, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([c1, 0, s1, c0, 0, s0, c0 * q, m, s0 * q, c1, 0, s1, c0 * q, m, s0 * q, c1 * q, m, s1 * q, c1 * q, m, s1 * q, c0 * q, m, s0 * q, 0, h, 0, c1, 0, s1, c0 * q, m, s0 * q, c0, 0, s0, c1, 0, s1, c1 * q, m, s1 * q, c0 * q, m, s0 * q], 3)); g.computeVertexNormals(); C.add(g, { color: j % 2 ? 0xd9601c : 0xe88a34, grad: 0.7, k: 'lampglass' }); } for (const a of [0.4, 2, 3.4, 4.7]) C.in({ yaw: a, pitch: 0.12, y: h - 1 }, () => C.cyl({ r: 0.26, r2: 0.16, h: 4, n: 5, color: wood, k: 'wood' })); });
  C.box({ x: -4, y: 0, z: 171, w: 8, h: 1.2, d: 6, r: 0.5, yaw: 0.3, color: 0x7a2f3c, k: 'cloth' }); C.box({ x: 4, y: 0, z: 172, w: 7, h: 1.4, d: 6, r: 0.5, yaw: -0.4, color: 0x3c2c86, k: 'cloth' }); K.far(G.add(center(C.mesh({ name: 'tent', cast: false }))), 90); M.lamp({ x: 0, z: 164, r: 26, color: 0xff8a34, k: 1.9 }); M.glow({ x: 0, y: 6, z: 162, size: 30, color: 0xff7a24, k: 0.34, pull: 4 });
}
const center = (m) => { m.geometry.computeBoundingBox(); const c = m.geometry.boundingBox.getCenter(new THREE.Vector3()); m.geometry.translate(-c.x, 0, -c.z); m.position.set(c.x, 0, c.z); return m; };
function board(G, D, K) {
  const B = D.boardM = new THREE.Group(), C = makeClay({ hard: 0.3 }), s = 0.3, u = 2.4, wood = 0x6a3a1e; B.position.set(0, 0, BOARD); C.box({ x: 0, y: 0.6, z: 0.5, w: 11.4, h: 10, d: 0.5, r: 0.3, color: wood, k: 'wood' }); C.box({ x: 0, y: 1.1, z: 0.3, w: 10.4, h: 9, d: 0.3, r: 0.2, color: 0xe4c894, k: 'paper' }); for (const x of [-4.6, 4.6]) C.box({ x, y: 0, z: 1.4, w: 0.7, h: 9, d: 0.7, pitch: 0.12, r: 0.15, color: 0x4a2616, k: 'wood' }); C.box({ x: 0, y: 0.1, z: 0.1, w: 11.8, h: 0.6, d: 1.6, r: 0.2, color: 0x4a2616, k: 'wood' }); for (const x of [-5.45, 5.45]) for (const y of [0.85, 10.05]) C.ball({ x, y, z: 0.2, r: 0.26, n: 8, color: 0xc8923c, k: 'brass' });
  const flat = new THREE.ShapeGeometry(jigShape(), 4); PUZ.forEach(([x, y]) => C.add(flat, { x: -x * u, y: 2.5 + y * u, z: 0.13, yaw: Math.PI, s, color: HUES.paper, grad: 0, k: 'paper' })); B.add(C.mesh({ name: 'board', mat: { self: 1.12 } }));
  D.pieces = PUZ.map(([x, y], i) => { const p = jig(RAIN[i], s, { self: 1.35 }); p.castShadow = false; p.userData.noCast = true; p.rotation.set(Math.PI / 2, Math.PI, 0, 'YXZ'); p.position.set(-x * u, 2.5 + y * u, -0.06); p.scale.y *= 0.4; B.add(p); p.visible = false; return p; });
  G.add(K.far(B, 70)); G.box({ x: 0, y: 0, z: BOARD + 0.6, w: 11.6, h: 10, d: 1.4, mesh: false, name: 'puzzle' }); const ring = G.add(K.pool(3.2, 0xffc46a, 0.4)); ring.position.set(0, 0.06, BOARD - 3.4); K.mag.lamp({ x: 0, z: BOARD - 3, r: 9, k: 1.1, color: 0xffb45c });
}
