// TINY TEAM 2 · planet 3 · CARGO MOON, THE FOLDING BOX (Coder 1, 24 Dec 2026). ONE idea: MY FLOOR IS YOUR WALL. No words of its own: every question and every answer is a task of the lesson (G.task).
// The moon is one giant sheet of cardboard. It folds up along the tape in the middle: then each of the two walks on his own half and sees the other half as a wall, from above, with everything that lies behind and in the boxes.
// Seven puzzle pieces are lost. Every place carries an answer; one has the question, the other one the tool: {a} the SCANNER LAMP, {b} the MAGNET. ALONE the one who is steered does every job and his partner says the question.
//   shown  piece 1 flat, then the sheet folds by itself, piece 2      used  they lay it flat with the two ropes, word gate; parcels are thrown across, one for every question at the scanner, they fold it themselves, piece 4: the answers hang on the wall, the question has the one with the tool
//   mixed  pieces 5 and 6: both at the same time, each one sees the other one's piece      over  the big parcel for two while the sheet folds, the puzzle, the box shuts and all parcels fly home
// The place is in cargo.js, the test player in tests/bot-p3.js. Everything is worked out FLAT; fold.js turns the pictures, G.fold (core.js) the figures and lenses.
import * as THREE from '/penalty/lib/three.module.min.js';
import { ready } from '../words.js?v=8';
import * as FUTURE from '/shared/future/future.js?v=1';
import { place, load, COL, PLACES as P0 } from './cargo.js?v=4';
import { dress } from './cargodress.js?v=4';
import { makeFilms, loadFilms } from './cargofilm.js?v=6';
import { makeLost } from '../lost.js?v=19';
import { kitGate, plainLight } from '/shared/future/gatekit.js?v=6';
import { makeGuide } from '/shared/future/guide.js?v=4';
import { makeAlive } from '/shared/future/mate.js?v=8';
import { makeBips } from '/shared/future/bips.js?v=1';
import { makeTeacher } from '/shared/future/teach.js?v=6';
import { SAVE, store } from '../save.js?v=2';
import { says, todo, nay, frame, gatePts, faceKey, noNudge } from './calm.js?v=4';
import { askHtml, askStep, giveOf, sayAsk, showRight, rightIndex, makeTags } from '/shared/future/tasktags.js?v=6';
import { show } from '/shared/future/show.js?v=4';
const LAMP = '<svg viewBox="0 0 24 24"><path d="M3 9.500l6-3v11l-6-3zM9 7.500h3l2 4.500-2 4.500H9" fill="currentColor"/><path d="M16.500 12h5M16 7.500l4-2.500M16 16.500l4 2.500" stroke="currentColor" stroke-width="2.400" stroke-linecap="round"/></svg>', MAGNET = '<svg viewBox="0 0 24 24"><path d="M5 3v9a7 7 0 0 0 14 0V3h-4.500v9a2.500 2.500 0 0 1-5 0V3z" fill="none" stroke="currentColor" stroke-width="2.300" stroke-linejoin="round"/><path d="M5 7.500h4.500M14.500 7.500H19" stroke="currentColor" stroke-width="2.300"/></svg>';
const PI = Math.PI, WHO = ['a', 'b'], USE = 0x2fd8d0, WAY = 0xffc24a, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, k) => a + (b - a) * k, sg = (x) => (x < 0 ? -1 : 1);
const REACH = 3.4, SECS = 2.6, TOTAL = 7;
// what happens one after the other
const STEPS = [{ jobs: [0] }, { fold: 1 }, { jobs: [1] }, { rope: 0, to: 0 }, { gate: 0 }, { jobs: [2] }, { rope: 1, to: 1 }, { jobs: [3] }, { rope: 1, to: 0 }, { gate: 1 }, { rope: 2, to: 1 }, { jobs: [4, 5] }, { rope: 2, to: 0 }, { gate: 2 }, { big: 1 }];

export default {
  id: 'l3', name: 'CARGO MOON', room: 'space', sky: ['cargo', { turn: 180 }], area: { x: -20, z: -14, w: 40, d: 140 }, time: 330, stars: [450, 800, 1050], how: 'Find seven pieces! One of you reads. The other one finds the box.',
  pics: [{ face: 'me' }, { img: '/tinyteam2/pics/l3-1.jpg', say: 'Find seven pieces!' }, { img: '/tinyteam2/pics/l3-2.jpg', say: 'Look at the wall!' }],   // (the page before the first visit: shared/future/firstpage.js)
  joke: { a: 'sticky', b: 'boxhead' },   // (what he does while he waits: shared/future/jokes.js)
  powers: { a: { id: 'scan', name: 'LAMP', icon: LAMP }, b: { id: 'magnet', name: 'MAGNET', icon: MAGNET } }, at: P0.start, steps: STEPS,
  load: (G) => Promise.all([ready(), load(G), loadFilms(G)]),
  build(G) {
    const D = G.data; Object.assign(D, { k: -1, t0: 0, sent: -9, n: 0, on: { a: false, b: false }, aim: { a: null, b: null }, next: { a: 0, b: 0 }, hold: { a: 0, b: 0 }, hand: {}, beam: { a: null, b: null }, role: { a: {}, b: {} }, act: null, up: 0, upT: -99, g: [], gk: [], links: { 'r0>r1': [[0, P0.gates[0] - 2.6], [0, P0.gates[0] + 2]], 'r1>r2': [[0, P0.gates[1] - 2.6], [0, P0.gates[1] + 2]], 'r2>r3': [[0, P0.gates[2] - 2.6], [0, P0.gates[2] + 2]] } });
    for (const w of WHO) G.P[w].held = false; G.deep = -5; G.view = { ...G.view, dist: 8.4, high: 2, pitch: 0.24, turn: 0.6, reach: 1.3 }; D.view = { ...G.view };
    const F = place(G, D), half = (o, side) => { F.group(side).add(o); return o; }, puz = (c) => { const m = D.K.thing('puzzle', { colour: c, far: false }), g = new THREE.Group(); m.position.y = -0.75; g.add(m); g.visible = false; g.traverse((x) => { x.userData.noCast = true; }); return g; };
    G.add(F.group(1)); G.add(F.group(-1));
    // ---------- the pieces: nobody sees them before the right place is found (the question says where)
    D.J.forEach((j, i) => { j.m = half(puz(Object.values(COL)[i % 4]), j.side); j.seat = () => { const q = j.P[j.right]; j.at0 = V(q.x, q.y + (q.prep === 'in' ? 0.9 : 0.95), q.z); j.road = V(j.side * 1.9, 0, cl(q.z, 2, 200)); }; j.seat(); if (j.how === 'pass') { j.at0.set(P0.scan.x, 1.6, P0.scan.z); j.road.set(-1.9, 0, P0.scan.z); D.pass = j; } });
    // the marks: a ring for the one who has the tool, over every place that can be meant
    const ring = new THREE.TorusGeometry(0.62, 0.075, 5, 26).rotateX(PI / 2), use = G.mat('glow', { color: USE }), way = G.mat('glow', { color: WAY }); D.mats = { use, way };
    for (const j of D.J) if (j.how !== 'pass') for (const q of j.P) { const m = q.mark = new THREE.Mesh(ring, use); m.userData.noCast = true; m.position.set(q.x, q.my, q.z); m.visible = false; G.only(j.doer, half(m, j.side)); }
    // the answers: a label at every place, folded or flat. Who sees it on the wall has it in the middle of the place, who stands there over it
    const TG = D.TG = makeTags(G, { min: 0.032 }); for (const j of D.J) if (j.how !== 'pass') for (const q of j.P) { const t = q.tag = TG.add({ up: 0.35, at: (v) => F.world(j.side, v.set(q.x, F.k > 0.5 && t.who && sg(G.P[t.who].pos.x) !== j.side ? q.y + 1 : q.ly, q.z)) }); }
    // the parcels one throws
    D.pass.P.forEach((q, i) => { const m = D.K.thing('parcel-m', { colour: [0xe2a869, 0xe9b87f, 0xc98a50][i % 3], far: false }), g = new THREE.Group(); g.add(m); q.it = G.item({ id: 'p' + i, mesh: g, x: q.x, y: q.y, z: q.z, yaw: PI / 2, r: 0.52, h: 0.9, data: { i } }); q.tag = TG.add({ up: 1, at: (v) => F.world(sg(q.it.pos.x), v.copy(q.it.pos)) }); });
    // ---------- the ropes: both at the same time
    const post = (x, z, side) => { const g = new THREE.Group(), p = D.K.thing('post', { far: false }), r = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.08, 6, 20), use); r.position.set(0, 1.62, 0); g.add(p, r); g.position.set(x, 0, z); half(g, side); G.cyl({ x, y: 0, z, r: 0.26, h: 1.3, mesh: false, cam: false }); return { g, r }; };
    D.ropes = P0.ropes.map((z) => ({ z, 1: post(P0.rope, z, 1), '-1': post(-P0.rope, z, -1) })); const cord = new THREE.CylinderGeometry(0.065, 0.065, 1, 6).rotateX(PI / 2).translate(0, 0, 0.5); D.cord = WHO.map(() => { const m = new THREE.Mesh(cord, way); m.visible = false; m.userData.noCast = true; m.frustumCulled = false; G.add(m); return m; });
    // ---------- the gates: they ask only when it is their turn and the sheet is flat
    P0.gates.forEach((z, i) => { const g = kitGate(G, D.K2, { x: 0, y: 0, z, near: 7, wall: 8, points: [100, 40], neutral: true, color: 0x7a86a8, wallColor: 0xd8deea }); g.T.asked = true; D.gk.push(g); D.g.push(g.T); g.T.then(() => { const x = [2.03, 0, -2.03][g.T.q ? g.T.q.correct : 1], L = D.links['r' + i + '>r' + (i + 1)]; L[0][0] = L[1][0] = x; }); });
    // ---------- the big parcel and the puzzle
    { const m = D.K.thing('parcel-l', { colour: COL.yellow, far: false }), g = new THREE.Group(); m.scale.setScalar(1.45); g.add(m); D.last = G.item({ id: 'big', mesh: g, ...P0.big, weight: 2, r: 1, h: 1.55 }); D.last.stay = true; D.last.lock(); }

    // ---------- what happens, on both devices in the same order
    G.on('step', ({ k }) => this.enter(G, k));
    G.on('task', ({ k, q }) => { STEPS[k].jobs.forEach((i, n) => this.ask(G, D.J[i], q[n])); if (D.calm) this.lead(G); this.cards(G); });
    G.on('try', ({ w, j, p }) => { const J = D.J[j], q = J.P[p]; if (J.state !== 'on' || !J.q || J.tried.has(p)) return; D.beam[w] = { q, side: J.side, t: 0.9 }; G.FIG[w].fire && G.FIG[w].fire(1); G.snd.play('lift'); if (q.prep === 'under') q.t.lift = 1.5; J.tried.add(p); if (p === J.right) { G.done(J.q, true, J.tries); showRight(J.q); this.found(G, J); return; } this.wrong(G, J, q, { x: q.x, y: q.y + 1, z: q.z }, 'off'); this.looks(G); });
    // (one question after the other: the parcel with its answer goes in. A parcel without a word is empty and costs nothing)
    G.on('scan', ({ id }) => { const J = D.pass, it = G.items.find((x) => x.id === id), q = it && J.P[it.data.i]; if (!q || !J.q || J.state !== 'on' || it.locked) return; D.scanT = G.T; const at = { ...P0.scan, y: 2 };
      if (!q.has) { it.back(); G.sfx.aww && G.sfx.aww(); G.say('ab', 'Empty!', 1300); return; } if (!G.check(J.q, [J.row, q.text])) { it.back(); this.wrong(G, J, q, at, ''); return; }
      const R = J.q.rows[J.row]; showRight(R.full || R.right); if (++J.row < J.q.rows.length) it.back(); /* (it goes back to its place: so every question has all of its answers, not only one box at the end) */ else { it.show(false); q.has = false; }
      if (J.row >= J.q.rows.length) { for (const p of J.P) if (!p.it.locked) p.it.lock(); G.done(J.q, true, J.tries); this.found(G, J); return; } G.points(20, at); G.snd.play('found', J.row); this.want(G, J); this.cards(G); });
    G.on('got', ({ j, w }) => { const J = D.J[j]; if (J.state !== 'out') return; J.state = 'got'; J.gone = G.T; D.n++; G.points(60, J.road); G.snd.play('found', 1); G.big(`${D.n} / ${TOTAL}`, D.n === TOTAL - 1 ? 'only one more' : '', 1000); G.act(w, 'throw'); D.pic[D.n - 1].show(true); this.cards(G); });
    G.on('toss', ({ id, w, to, x, y, z }) => { const it = G.items.find((q) => q.id === id); if (!it) return; const p = G.P[w].pos; G.act(w, 'toss'); G.snd.play('whistle', 3); if (to === 'scan') it.to(V(P0.scan.x, 0.3, P0.scan.z), cl(Math.hypot(p.x - P0.scan.x, p.z - P0.scan.z) / 11, 0.35, 1.3), 1.6); else { const q = G.P[to].pos, s = cl(Math.hypot(p.x - q.x, p.z - q.z) / 12, 0.35, 1.2); G.say(to, 'Catch!', 800); it.to(to, s, 1.8); G.after(Math.max(0, s - 0.15), () => G.act(to, 'catch')); } });
    G.on('hold', ({ w, s }) => { D.hold[w] = s; G.pose(w, s ? 'pull' : ''); G.snd.play(s ? 'net' : 'drop'); const o = G.other(w); if (s && !D.hold[o]) G.say(o, "Take the other rope!", 2200); });
    G.on('fold', ({ k }) => this.fold(G, k));
    G.on('done', () => { if (D.over) return; D.over = true; D.last.lock(); D.fly = { t: 0, from: D.last.pos.clone() }; G.tell('a', null); G.tell('b', null); D.n = TOTAL; G.points(100, P0.puzzle); G.snd.play('win'); D.pic[6].show(true); G.big('COMPLETE!', 'All seven pieces', 1500); G.sfx.cheer && G.sfx.cheer(); for (const x of [-3, 0, 3]) G.fx.confetti(V(x, 3, P0.puzzle.z - 2), 0.9, 22); G.after(1.6, () => G.win()); });
    G.zone({ x: P0.scan.x, y: 0, z: P0.scan.z, w: 5, d: 5, h: 3, what: 'item' }, (it) => { if (G.host && it.data.i != null && D.pass.state === 'on') G.emit('scan', { id: it.id }); });

    D.teach = makeTeacher(G, { id: 'l3', key: SAVE.taught, store, begin: (on) => this.first(G, on) });
    // ---------- the lost Bips, the side contest, the arrows
    const B = D.bips = makeBips({ scene: G.root, W: G.W, low: G.E.low });
    D.lost = makeLost(G, { places: P0.bips, points: [40, 20], secs: 5, van: P0.van, K: D.K2, when: () => G.T > 6 && !this.moving(G) && !D.over && !(D.last.held) && !D.hold.a && !D.hold.b, bip: (i) => B.figure({ size: 2, color: [0xff8f33, 0x2f9bf0, 0xff78b4, 0x47c46a, 0x8f6bff][i], top: ['lamp', 'cap', 'propeller', 'phones', 'spoon'][i], act: 'wait' }) });
    for (const q of D.lost.list) { const s = sg(q.p.x); for (const o of [q.root, ...q.plates.map((p) => p.m)]) half(o, s); }
    this.duel(G, half);
    // alone the friend is alive (mate.js). The box is folded: he stays on his half
    { const to = (m) => !!G.P[m].carry || G.items.some((i) => i.fly && i.fly.w === m); D.pal = makeAlive(G, { off: (m) => this.moving(G) || !!D.hold[m] || D.over, stay: to, puff: () => !D.up, things: (w) => { const j = !D.up && D.k >= 0 && this.role(G, w).d; return j ? j.P.filter((q, n) => q.has && !q.it && !j.tried.has(n)) : null; }, free: (x, z, m) => !D.up || x * sg(G.P[m].pos.x) > 0.7, ask: (w) => { const j = D.k >= 0 && this.role(G, w).d; return j ? (j.how === 'pass' ? { x: P0.scan.x, z: P0.scan.z } : { x: j.side * 7, z: j.mid }) : null; } }); }
    const room = (p) => 'r' + P0.gates.filter((z) => p.z > z).length; D.guide = makeGuide(G, { area: room, links: D.links, solids: true, goal: (w) => { const g = this.goal(G, w); return g && { stop: 1.4, ...g, in: room(g) }; } });
    D.life = dress(G, D); D.film = makeFilms(G, D); G.film(D.film.end); D.K.done(); D.K2.done(); G.add(D.K.root); G.add(D.K2.root); if (G.fold) G.fold(F);
  },

  // the side contest: small parcels pop up everywhere, who touches one has it
  duel(G, half) {
    const D = G.data, L = Array.from({ length: 80 }, () => ({ x: sg(G.rnd(-1, 1)) * G.rnd(1, 5), z: G.rnd(60.5 + 2, 70) })).filter((p) => Math.hypot(p.x - P0.bell.x, p.z - P0.bell.z) > 1.5), M = [0, 1, 2].map((k) => { const g = new THREE.Group(), m = D.K.thing('parcel-s', { colour: [COL.yellow, COL.orange, COL.green][k], far: false }); m.scale.setScalar(1.3); g.add(m); g.visible = false; half(g, 1); return { g, on: false, i: -1, x: 0, z: 0, from: 0 }; });
    const seat = (c, k, n, at = G.T) => { const p = L[(n * 3 + k) % L.length]; Object.assign(c, { i: n, x: p.x, z: p.z, on: true, from: at }); half(c.g, sg(p.x)); c.g.position.set(p.x, 0, p.z); }; const n0 = G.root.children.length;
    D.duel = plainLight(G, () => G.duel({ ...P0.bell, name: 'CATCH THE PARCELS', how: 'Run and touch them!', look: [0, 68], secs: 20, start: () => M.forEach((c, k) => seat(c, k, 0)), end: () => { for (const c of M) { c.on = false; c.g.visible = false; } }, update: (d) => M.forEach((c, k) => { if (c.on && G.T > c.from + 0.15) for (const w of d.near(c.x, c.z)) if (Math.hypot(G.P[w].pos.x - c.x, G.P[w].pos.z - c.z) < 1.1) d.touch(`${k}:${c.i}`, w, 'box', { k, i: c.i }); }) }));
    D.duel.got.box = ({ w, k, i, at }) => { const c = M[k]; if (c.i !== i || !D.duel.on) return; G.fx.confetti(V(c.x, 0.8, c.z), 0.4, 8); G.snd.play('star', 1); D.duel.add(w, 1); seat(c, k, i + 1, at); }; D.catch = M; for (const o of G.root.children.slice(n0)) half(o, 1); },

  start(G) { G.data.shown = !!G.data.film.first(); if (G.FIG.a.gadget) { G.FIG.a.gadget('scan'); G.FIG.b.gadget('magnet'); } G.speed('a', 1.3); G.speed('b', 1.3); G.data.teach.start(); },
  // THE FIRST VISIT (24 Dec 2026): one piece, near, led by the teacher; the clock stands, no Bips. The question comes a moment later (update: 'task'), then lead() begins
  first(G, on) {
    const D = G.data, solo = G.mode === 'solo'; D.calm = D.first = !!on;
    if (on) { const w = solo ? G.active : D.J[0].doer, r = G.other(w); G._pause(true); D.lost.show(false); G.put(w, { x: -4.4, y: 0, z: -2.4 }, 0); G.put(r, { x: -2.2, y: 0, z: solo ? 0.6 : -2.4 }, solo ? 3.6 : 0); for (const v of ['a', 'b']) { const c = window.TT.CAMS[v]; c.yaw = 0; c.y = 0; c.spin = 0; } }
    this.enter(G, 0); if (!on && !D.shown) G.big('CARGO MOON', 'Find seven pieces!', 1700); },
  // the teacher shows the first place
  lead(G) {
    const D = G.data, J = D.J[0], solo = G.mode === 'solo', w = solo ? G.active : J.doer, r = G.other(w), q = J.P[J.right], T = D.teach, Q = askStep(J.q), over = () => T.learned();
    const hit = () => J.state !== 'on', got = () => J.state === 'got', find = { at: () => ({ x: q.x, y: q.my || 0.6, z: q.z }), ready: () => !!D.aim[w] && D.aim[w].p === J.right, then: `Press ${w === 'a' ? 'LAMP' : 'MAGNET'}`, show: 'power', done: hit, skip: hit }, take = { say: 'Take it!', at: () => ({ x: J.road.x, y: 0.4, z: J.road.z }), near: 0.1, after: 0.9, done: got, skip: got }, end = { say: 'Find all seven!', secs: 2, after: 1.6 };
    if (solo) T.teach('solo', [{ ...find, from: r, ...Q }, take, end], over); else { T.teach(w, [{ ...find, say: 'Which one?', listen: true, late: 6 }, take, end], over); T.teach(r, [{ ...Q, read: true, done: hit, skip: hit }, take, end], over); }
    if (solo || G.mine(r)) this.hear(J); J.said = J.row; },
  moving: (G) => G.T - G.data.upT < SECS + 0.1,
  // the sheet: 1 = folded, 0 = flat. Both stand still until it is done
  fold(G, k) { const D = G.data; if (D.up === k) return; D.up = k; D.upT = G.T; D.pull = !!(D.hold.a || D.hold.b); if (G.fold) D.F.to(k, SECS); for (const w of WHO) { G.freeze(w, true); G.tell(w, '<b>Hold on!</b>'); } G.snd.play('roll'); for (const [t, r] of [[0.05, 0.55], [0.7, 0.7], [1.25, 0.62], [1.8, 0.8]]) G.after(t, () => G.snd.play('net', 0, { rate: r, vol: 0.8 }));   /* (cardboard) */
    G.after(SECS, () => { for (const w of WHO) { G.freeze(w, false); D.hold[w] = 0; G.pose(w, ''); G.hot(w, 'grab', false); } if (D.pull) G.points(20, { x: 0, y: 2, z: G.P.a.pos.z }); G.snd.play('slap'); }); },

  // a new step: on both devices
  enter(G, k) {
    const D = G.data, S = STEPS[k]; if (!S || D.k >= k) return; D.k = k; D.t0 = G.T; if (k && D.calm) { D.calm = false; G._pause(false); } if (D.first && k === 7) { D.lost.show(true); G.big('NEW!', 'Help the little one!', 1700); }
    if (S.jobs) for (const i of S.jobs) { const J = D.J[i]; J.state = 'on'; J.t0 = G.T; }   /* (its question comes in the next event: 'task') */
    if (S.fold != null) G.after(0.9, () => { this.fold(G, S.fold); G.big('WHOA!', '', 1600); });
    if (S.gate != null) D.g[S.gate].asked = false; if (k === 5) D.life.snail();
    if (S.big) D.last.lock(false);
    this.cards(G);
  },
  // the question of a job is there: every place (every parcel) has an answer, as many as the lesson gives. The others stay empty
  ask(G, J, q) {
    const L = giveOf(q), pass = J.how === 'pass'; J.q = q; J.n = Math.min(L.length, J.P.length); J.tries = 1; J.row = 0; J.t0 = G.T; J.tried.clear(); let z = 0; J.P.forEach((p, i) => { p.has = i < J.n; p.text = pass && p.has ? q.parts[i].t : ''; if (p.has) { p.tag.set(L[i], J.doer); z += p.z / J.n; } }); J.mid = z;
    if (pass) this.want(G, J); else { J.right = rightIndex(q); J.seat(); } },
  // which parcel is asked now (for the test player; what counts is the text: G.check)
  want(G, J) { J.right = Math.max(0, J.P.findIndex((p) => p.has && G.check(J.q, [J.row, p.text]))); },
  wrong(G, J, q, at, then) { J.tries++; q.tag.mark('wrong'); G.after(1.1, () => { if (q.has) q.tag.mark(then); }); G.lose(4, at); G.sfx.aww && G.sfx.aww(); nay(G, 'ab', 'Not this one!'); if (G.mode === 'solo' || G.mine(J.how === 'see' ? J.doer : J.reader)) this.hear(J); },
  // a question for the ear is spoken: when its card comes and after a wrong answer (at the scanner every line is a question of its own)
  hear(J) { if (J.how !== 'pass') { sayAsk(J.q); return; } const R = J.q.rows[J.row]; if (R && R.sound) show.say(R.sound); },
  // who does what now: d = his job with the tool, r = the job he helps with, out = a piece that waits on the road. ALONE the one who is steered does every job, one after the other, and his partner says the question: nobody has to change only to read
  along: (G, m) => !G.P[m].carry && !G.items.some((i) => i.fly && i.fly.w === m),   /* (who is about to catch a parcel, or holds one, stays: else it falls where he was) */ comes: 15,   /* (a parcel somebody let go on the way comes back to its place after 15 s) */
  // ALONE nothing went on for 40 s at the parcels one throws: he brings the right one
  friend(G, m, still) { const D = G.data, J = D.pass, w = G.other(m), q = J && J.state === 'on' && J.q && this.role(G, w).d === J && J.P[J.right]; if (!q || still < 40 || G.P[w].carry || G.P[w].pull || q.it.held || q.it.fly || q.it.locked || G.T - (D.gave || -99) < 12) return null; D.gave = G.T; G.act(m, 'toss'); G.say(w, `{${m}}: Here you are!`, 1800); q.it.to(w, 0.9, 1.4); return null; },   /* (alone he helps by himself: the other rope, the parcels, the big box; so the core never calls for the other face) */
  role(G, w) { const D = G.data, S = STEPS[D.k], R = D.role[w]; R.d = R.r = R.out = null; if (S && S.jobs) for (const i of S.jobs) { const j = D.J[i]; if (j.state === 'out' && !R.out) R.out = j; if (G.mode === 'solo') { if (j.state === 'got') continue; if (j.state === 'on' && j.q && w === G.active) R.d = j; return R; } if (j.state !== 'on' || !j.q) continue; if (j.doer === w) R.d = j; if (j.reader === w) R.r = j; } return R; },
  // the rings are for the one with the tool, the answers too; in a job of the wall the other one sees the answers
  looks(G) { const D = G.data, solo = G.mode === 'solo', now = solo ? this.role(G, G.active).d : null; for (const j of D.J) { const on = j.state === 'on' && !!j.q && (!solo || j === now), w = solo ? G.active : j.doer, s = solo ? w : j.how === 'see' ? j.reader : w; j.P.forEach((q, p) => { const g = on && !!q.has; if (q.mark) { q.mark.visible = g && !j.tried.has(p); G.only(w, q.mark); } q.tag.look(s); q.tag.show(g); }); } },
  // the right place: the piece jumps out to the road, for both
  found(G, J) { const D = G.data; J.state = 'out'; J.at = G.T; J.m.position.copy(J.at0); J.m.visible = true; G.snd.play('star', 2); G.fx.confetti(J.at0.clone(), 0.6, 12); this.cards(G); },

  // who has what to read
  cards(G) { this.cards0(G); noNudge(G); },
  cards0(G) {
    const D = G.data, S = STEPS[D.k] || {}; this.looks(G); if (!G.playing && D.k > 0) return; for (const w of WHO) { G.card(w, 'more', null); if (D.calm) G.tell(w, null); } if (D.calm) return; const solo = G.mode === 'solo';
    if (S.jobs) { for (const w of WHO) { const o = G.other(w), { d, r, out } = this.role(G, w), N = `{${o === 'a' ? 'A' : 'B'}}`, tool = w === 'a' ? 'LAMP' : 'MAGNET', row = (j) => (j.how === 'pass' ? j.row : null);
        for (const j of [d, r]) if (j && j.said !== j.row && (solo || (j.how === 'see' ? j === d : j === r))) { j.said = j.row; if (G.mine(w)) this.hear(j); }
        if (solo && d) G.tell(w, todo(d.how !== 'pass' ? `Run to the right word: <b>${tool}</b>` : G.P[w].carry ? 'Throw it: <b>GRAB</b>' : 'Take the right box: <b>GRAB</b>') + askHtml(d.q, { row: row(d) }));
        else if (d && d.how === 'see') { G.tell(w, askHtml(d.q, { small: `Go there: <b>${tool}</b>` }), { tag: `ASK ${N}: WHICH ONE?` }); if (r) G.card(w, 'more', `Look at the wall! {${o}} asks you.`); }
        else if (r && r.how === 'see') G.tell(w, `Look at the wall! {${o}} asks you.`, { tag: `${N} ASKS` });
        else if (r) G.tell(w, askHtml(r.q, { row: row(r) }), { tag: `READ IT TO ${N}` });
        else if (d) G.tell(w, d.how === 'pass' ? `Throw it to {${o}}: <b>GRAB</b>` : `Go there: <b>${tool}</b>`, { tag: `ASK ${N}: WHICH ONE?` });
        else if (out) G.tell(w, 'There it is! <b>Take it!</b>'); else G.tell(w, null); } return; }
    if (S.rope != null) for (const w of WHO) G.tell(w, `Take a rope: <b>GRAB</b>`, { tag: 'TOGETHER!' });
    else if (S.big) { const L = D.last; for (const w of WHO) G.tell(w, L.up ? 'Carry it together!' : L.by.includes(w) ? `Hold it! {${G.other(w)}} is coming.` : `Take the big box: <b>GRAB</b>`, { tag: 'TOGETHER!' }); }   /* (who has it does not read GRAB any more: a child who pressed it once more let go before the friend was there) */ else for (const w of WHO) G.tell(w, null); },

  // how many metres along the tape he is away from where he sees the places on the wall well (1 to 12 m before their middle)
  sees(j, p) { const d = j.mid - p.z; return d < 1.2 ? 1.2 - d : d > 12 ? d - 12 : 0; },
  // where he should go now
  goal(G, w) {
    const D = G.data, S = STEPS[D.k], p = G.P[w].pos, me = sg(p.x); if (!S || D.over || this.moving(G) || D.duel.on) return null;
    if (S.jobs) { const { d, r, out } = this.role(G, w); if (out) return { x: out.road.x, z: out.road.z, stop: 0.6 }; if (r && r.how === 'pass') return { x: P0.scan.x + 3, z: P0.scan.z }; if (r && r.how === 'see' && (!d || Math.abs(p.x) < 5)) { if (this.sees(r, p) > 0.5) return { x: -r.side * 3, z: r.mid - 5, stop: 1.4 }; if (!d) return null; } const j = d || r; if (!j) return null; /* nobody found it for 15 s: the arrow goes to the right parcel (as in planet 1) */ { const H = D.helpJ = D.helpJ || {}, h = H[w] = H[w] && H[w].d === d ? H[w] : { d, t: G.T }, q = d && G.T - h.t > 15 && d.P[d.right], it = q && d.how === 'pass' && q.it; if (it && (it.held || it.fly)) return null; if (it) return Math.hypot(it.pos.x - p.x, it.pos.z - p.z) < 1.4 ? null : { x: it.pos.x, z: it.pos.z, stop: 1 }; if (q) return Math.hypot(q.x - p.x, q.z - p.z) < 2.4 ? null : { x: q.x, z: q.z, stop: 2 }; } const zs = j.P.filter((q) => q.has).map((q) => q.z), z0 = Math.min(...zs), z1 = Math.max(...zs); if (p.z > z0 - 5 && p.z < z1 + 4 && (!d || p.x * j.side > 2)) return null; return { x: d ? j.side * 4.2 : -j.side * 4, z: cl(p.z, z0, z1) }; }
    if (S.rope != null) { const s = this.half(G, w); return D.hold[w] ? null : { x: s * P0.rope, z: P0.ropes[S.rope] }; }
    if (S.gate != null) { const g = D.g[S.gate]; return g.open ? { x: 0, z: P0.gates[S.gate] + 5 } : { x: me * 1.8, z: P0.gates[S.gate] - 3.4 }; }
    if (S.big) return D.last.up ? { x: 0, z: P0.puzzle.z - 0.6, stop: 0.2 } /* (over the line where the box counts, puzzle.z - 2.2: the arrow ended 20 cm before it, and who stopped at its end waited there for ever) */ : D.last.by.includes(w) ? null : { x: me * 1.4, z: P0.big.z, stop: 1.6 }; return null; },
  // what is far from both is not drawn: a gate, a Bip under its glass and a crane are many small drawings each
  far(G, rdt) { const D = G.data; if ((D.farT = (D.farT || 0) - rdt) > 0) return; D.farT = 0.25; const d = (z) => Math.min(Math.abs(G.P.a.pos.z - z), Math.abs(G.P.b.pos.z - z)); P0.gates.forEach((z, i) => { D.gk[i].root.visible = d(z) < 46; }); for (const q of D.lost.list) if (q.state !== 'free') { const on = d(q.p.z) < 32; q.root.visible = on; for (const p of q.plates) p.m.visible = on; } for (const q of D.pass.P) q.it.mesh.children[0].visible = q.it.held || d(q.it.pos.z) < 34; for (const [o, z, r] of D.life.far) o.visible = d(o.position.z || z) < r; for (const r of D.ropes) for (const s of [1, -1]) r[s].g.visible = d(r.z) < 34; for (const j of D.J) for (const t of j.T) if (t.h.g) t.h.g.visible = d(t.z) < 52; },
  // the box is folded: who has to look for something sees the wall (his lens turns half to it, so "behind" stays "further away"). With two jobs at once: near the tape he sees the wall, at his own boxes he sees those. Everybody else: straight along the tape (coming round behind somebody who walks away from the wall there would be no room for the lens)
  // ALL ANSWERS IN ONE PICTURE: the places on the wall, on the floor before him, the parcels behind him. With a parcel in his hands he looks to the scanner
  all(G, w) { const D = G.data, S = STEPS[D.k] || {}, F = D.F, v = G.view, P = G.P[w], p = P.pos; if (this.moving(G) || D.over || P.out || D.duel.on) return null; if (S.gate != null) { const g = D.g[S.gate], z = P0.gates[S.gate]; return (g.state === 'ask' || g.state === 'no') && p.z < z && F.k < 0.001 ? frame(w, () => gatePts({ x: 0, z }), { key: 'g' + S.gate + g.tries, pitch: v.pitch, dist: D.dist || v.dist, high: v.high }) : null; } if (!S.jobs) return null; const { d, r } = this.role(G, w), j = G.mode === 'solo' ? d : r && r.how === 'see' ? r : d && d.how !== 'see' ? d : null; if (!j || j.state !== 'on') return null;
    if (j.how === 'pass' && P.carry) return Math.hypot(P0.scan.x - p.x, P0.scan.z - p.z) > 3 ? { x: P0.scan.x, z: P0.scan.z } : null;
    return frame(w, () => j.P.filter((q) => q.has && q.tag.on).map((q) => { const u = q.tag.p.clone(); if (F.k > 0.001) F.flat(sg(p.x), u); return { x: u.x, y: u.y, z: u.z, tag: q.tag }; }), { key: `${j.i}/${j.row}`, pitch: v.pitch, dist: D.dist || v.dist, high: v.high, most: F.k > 0.001 ? 1.3 : 1.9, /* (folded: the lens stays in the room, before the rows of boxes at its edge, and above the low ones) */ ok: F.k > 0.001 ? (x, y) => Math.abs(x) < 7.6 && x * sg(p.x) > 0.5 && y > 2.8 : null }); },
  eyes(G, rdt) { const D = G.data, S = STEPS[D.k] || {}; let back = 1; for (const w of WHO) { const p = G.P[w].pos, s = sg(p.x), o = D.eye || (D.eye = {}); let to = null;
    if (D.up && !this.moving(G) && !D.over && !G.P[w].out) { to = { x: p.x, z: p.z + 10 }; if (S.jobs) { const { d, r: r0 } = this.role(G, w), r = r0 || (G.mode === 'solo' ? d : null), wall = o[w] = !!r && s !== r.side && (!d || Math.abs(p.x) < (o[w] ? 5.4 : 4.4)); if (wall) { const c = r.mid, a = cl(Math.atan2(9, c - p.z), 0.62, 1.05); to = { x: p.x - s * 10 * Math.sin(a), z: p.z + 10 * Math.cos(a), low: D.low || 0.15 };   /* (low: a phone on its side, the piece stands under the card, not behind it) */ } } }
    { const f = this.all(G, w); if (f) { to = f; if (f.back && G.mine(w)) back = Math.max(back, f.back); } } if (to || D['e' + w]) G.look(w, to); D['e' + w] = !!to; } D.back = (D.back || 1) + (back - (D.back || 1)) * (1 - Math.exp(-3 * rdt)); D.dist = G.view.dist; G.view.dist *= D.back; },
  // which rope is his: the one on the half where he stands, or the free one
  half(G, w) { const D = G.data, o = D.hold[G.other(w)]; return o ? -o : sg(G.P[w].pos.x); },

  // ---------- his hands and his tool
  power(G, w, on) { const D = G.data; D.on[w] = on; if (on && G.mine(w) && this.take(G, w)) return; if (!D.hold[w]) G.pose(w, on ? 'hold' : ''); if (!on || !G.mine(w)) return; const a = D.aim[w]; if (a && G.T > D.next[w]) { D.next[w] = G.T + 1; G.emit('try', { w, j: a.j, p: a.p }); } else G.sfx.click && G.sfx.click(); },
  grab(G, w) { return this.take(G, w) || this.toss(G, w); },
  take(G, w) { const D = G.data, S = STEPS[D.k], p = G.P[w].pos; if (!S || S.rope == null || this.moving(G) || G.P[w].carry) return false; const z = P0.ropes[S.rope], me = sg(p.x); if (D.hold[w]) { G.emit('hold', { w, s: 0 }); return true; } const near = [1, -1].map((s) => [s, Math.hypot(p.x - s * P0.rope, p.z - z)]).sort((a, b) => a[1] - b[1])[0]; if (near[1] > 3.3) return false; if (D.hold[G.other(w)] === near[0]) { G.say(w, 'Take the other rope!', 1600); return true; } G.emit('hold', { w, s: near[0] || me }); return true; },
  // GRAB with a parcel in his hands: it flies to the scanner when that is near or on his half, else to the partner
  toss(G, w) { const D = G.data, p = G.P[w], it = p.carry; if (!it || it.data.i == null) return false; const o = G.other(w), q = G.P[o], d = Math.hypot(p.pos.x - q.pos.x, p.pos.z - q.pos.z), s = Math.hypot(p.pos.x - P0.scan.x, p.pos.z - P0.scan.z); if (s < (p.pos.x * P0.scan.x > 0 ? 15 : 7)) { G.emit('toss', { id: it.id, w, to: 'scan' }); return true; } if (d < 17 && !q.carry && !q.out) { G.emit('toss', { id: it.id, w, to: o }); return true; } if (G.mode === 'solo' && D.pass.state === 'on' && s < 32) { G.emit('toss', { id: it.id, w, to: 'scan' }); return true; } return false; },
  useful(G, w, it) { return it === G.data.last; },
  took(G, w, it) { const D = G.data; if (it === D.last && it.up && G.host && !D.up) G.emit('fold', { k: 1 }); },

  update(G, dt) {
    const D = G.data, T = G.T, P = G.P, S = STEPS[D.k]; if (!S) return; if (D.pal) D.pal(); const mov = this.moving(G); if (G.mode === 'solo' && (D.act !== G.active || D.cw !== !!P[G.active].carry)) { D.act = G.active; D.cw = !!P[G.active].carry; this.cards(G); }   /* (alone: the job goes with the one who is steered) */
    // the tool finds the place by itself: the nearest one that is roughly before him
    for (const w of WHO) { const p = P[w], fx = Math.sin(p.yaw), fz = Math.cos(p.yaw); let b = null, best = 1e9; const J = S.jobs && !p.out && !D.duel.on ? this.role(G, w).d : null; if (J && J.how !== 'pass') { J.P.forEach((q, n) => { if (!q.has || J.tried.has(n)) return; const dx = q.x - p.pos.x, dz = q.z - p.pos.z, d = Math.hypot(dx, dz) || 1, dot = (dx * fx + dz * fz) / d; if (d > REACH) return; const s = d - dot * 1.5; if (s < best) { best = s; b = { j: J.i, p: n, q }; } }); } const was = D.aim[w]; D.aim[w] = b; G.hot(w, 'power', !!b); /* (said in every picture: the core puts the light out when the button is let go, so after one wrong parcel LAMP stayed dark beside the next) */ if (was && was.q.mark) was.q.mark.material = D.mats.use; if (b) b.q.mark.material = D.mats.way; const ear = b && (!was || was.q !== b.q) && b.q.tag.item.sound; if (ear && (G.mode === 'solo' || G.mine(J.how === 'see' ? J.reader : w))) show.say(ear); }   /* (an answer for the ear is heard when one stands before it) */
    // a parcel he brings to the scanner by hand
    if (S.jobs && S.jobs[0] === 2 && G.host && D.pass.state === 'on' && T - (D.scanS || -9) > 1.2) for (const w of WHO) { const it = P[w].carry; if (it && it.data.i != null && Math.hypot(P[w].pos.x - P0.scan.x, P[w].pos.z - P0.scan.z) < 2.6) { D.scanS = T; G.emit('scan', { id: it.id }); } }
    // near a rope: his hand button shines
    if (S.rope != null) for (const w of WHO) { const p = P[w].pos, on = !!D.hold[w] || !mov && Math.min(Math.hypot(p.x - P0.rope, p.z - P0.ropes[S.rope]), Math.hypot(p.x + P0.rope, p.z - P0.ropes[S.rope])) < 3.3; if (on !== !!D.hand[w]) { D.hand[w] = on; G.hot(w, 'grab', on); } } else for (const w of WHO) if (D.hand[w]) { D.hand[w] = false; G.hot(w, 'grab', false); }
    if (S.big && !mov && !D.over) { const n = D.last.by.length + (D.last.up ? 9 : 0); if (n !== D.byN) { D.byN = n; this.cards(G); } }
    if (S.big) D.last.r = 1 + 1.1 * (D.up ? sm((T - D.upT) / SECS) : 0);   /* (the box is folded: one goes on each half, further apart) */
    D.lost.tick(dt); if (!G.host) return;
    // the questions of this step, once: on the first visit two answers only, the right one is near
    if (S.jobs && S.jobs.some((i) => !D.J[i].q) && T - (D.askT ?? -9) > 1.5) { D.askT = T; const q = S.jobs.map((i) => { const J = D.J[i]; return J.how === 'pass' ? G.task('share', { n: 3, max: 30 }) : G.task('pick', { n: D.calm ? 2 : Math.min(4, J.P.length), max: 30 }); }); if (D.calm) q[0].give.sort((x, y) => !!y.ok - !!x.ok); G.emit('task', { k: D.k, q }); }
    if (S.jobs) for (const i of S.jobs) { const J = D.J[i]; if (J.state === 'out' && T - J.at > 0.9 && T - (J.sent || -9) > 1) for (const w of G.nearer(J.road.x, J.road.z)) if (Math.hypot(P[w].pos.x - J.road.x, P[w].pos.z - J.road.z) < 1.7) { J.sent = T; G.emit('got', { j: i, w }); break; } }
    // alone the partner helps by himself: he takes the other rope, and he throws the parcel he caught into the scanner
    if (G.mode === 'solo') { const o = G.other(G.active), q = P[o]; if (S.rope != null && D.hold[G.active] && !D.hold[o] && !mov && !q.out) { const s = -D.hold[G.active]; if (!D.come) { D.come = T; G.pull(o, { x: s * (P0.rope + 0.9), y: 0.05, z: P0.ropes[S.rope] - 0.3 }, { speed: 12 }); } else if (T - D.come > 0.8 && !q.pull) { D.come = 0; G.emit('hold', { w: o, s }); } } else D.come = 0; const it = q.carry; if (it && it.data.i != null && D.pass.state === 'on') { if (!D.toT) D.toT = T; else if (T - D.toT > 0.8) { D.toT = 0; G.emit('toss', { id: it.id, w: o, to: 'scan' }); } } else D.toT = 0; }
    if (S.rope != null && D.hold.a && D.hold.b && D.up !== S.to && !mov && T - (D.fs || -9) > 1) { D.fs = T; G.emit('fold', { k: S.to }); }
    if (S.big && !D.over && D.last.up && !mov && (D.last.pos.z > P0.puzzle.z - 3.6 || Math.max(P.a.pos.z, P.b.pos.z) > P0.puzzle.z - 2.2) && T - (D.ds || -9) > 1) { D.ds = T; G.emit('done', {}); }
    const over = S.jobs ? S.jobs.every((i) => D.J[i].state === 'got') && !(D.calm && T - D.J[0].gone < 3.4) : S.fold != null ? D.up === S.fold && !mov : S.rope != null ? D.up === S.to && !mov : S.gate != null ? D.g[S.gate].open : false; if (over && T - D.sent > 0.8 && T - D.t0 > 0.3) { D.sent = T; G.emit('step', { k: D.k + 1 }); }
    // nobody lies under or behind something for ever: a parcel that fell out of the world comes home
    if (D.pass.state === 'on') for (const q of D.pass.P) if (!q.it.held && !q.it.fly && (q.it.pos.y < -0.5 || Math.abs(q.it.pos.x) > 13.6)) q.it.back(); },

  draw(G, rdt) {
    G.data.film.tick(rdt);   /* (first of all: when the first film ends in this picture, everything below already chooses its near and far forms for the two lenses) */
    const D = G.data, F = D.F, T = G.T, cams = D.cams = window.TT.view().map((v) => v.cam); if (!G.fold) F.update(rdt); D.life.draw(rdt);   /* (the core moves the sheet) */
    D.teach.draw(rdt); faceKey(G, !D.first || D.k > 7); this.far(G, rdt);
    // folded: the lens stands higher and looks straight ahead, not down: the wall is the picture
    const k = F.k, v = G.view, v0 = D.view; v.pitch = mix(v0.pitch, -0.06, k); { const L = window.TT.view()[0], half = L.rh < 470 && L.rw < L.rh * 1.3, wide = !half && L.rw > L.rh * 1.1; v.dist = mix(v0.dist, wide || half ? 12 : 9, k); v.high = mix(v0.high, wide ? 3.8 : half ? 3.2 : 3.9, k); v.fov = half && k > 0 ? mix(L.rw < L.rh * 1.1 ? 58 : 50, 70, k) : v0.fov; D.low = half ? 0.19 + 1.4 * cl((L.rect.w < 1 ? 203 : 165) / L.rh - 0.42, 0, 0.08) : 0.15; }   /* (a wide picture shows less above and below: further back; half a phone is low, a card at the top, big buttons at the bottom: further back, lower and wider, so that the piece on the wall is under the card and he stands above the buttons. D.low = how far it looks up at the wall: the lower the half, the more of it the card takes, 165 px, in two rows 203) */
    this.eyes(G, rdt);
    for (const J of D.J) { if (J.state === 'idle') continue; const m = J.m; if (J.state === 'on') continue; if (J.state === 'out') { const u = sm((T - J.at) / 0.9), e = J.road; m.position.lerpVectors(J.at0, e, u); m.position.y = mix(J.at0.y, 1.05, u) + 2.4 * Math.sin(PI * u) + 0.1 * Math.sin(T * 4); m.rotation.y += rdt * 2.4; m.scale.setScalar(0.85 + 0.15 * u); } else { const u = (T - J.gone) / 0.7; m.visible = u < 1; m.position.y += rdt * 7; m.scale.setScalar(Math.max(0.01, 1 - u)); } }
    for (const J of D.J) for (const q of J.P) { const on = q.it ? G.P.a.near === q.it || G.P.b.near === q.it || q.it.held : !!D.aim.a && D.aim.a.q === q || !!D.aim.b && D.aim.b.q === q; q.tag.near = on; if (q.mark && q.mark.visible) { q.mark.scale.setScalar((on ? 1.25 : 1) * (1 + 0.06 * Math.sin(T * 4))); q.mark.position.y = q.my + 0.05 * Math.sin(T * 3); } const t = q.t; if (t.lift != null) { t.lift -= rdt; const y = 2.2 * sm(cl((1.5 - t.lift) / 0.35)) * sm(cl(t.lift / 0.35)); t.h.move(t.x, y, t.z); if (t.lift <= 0) { t.h.move(t.x, 0, t.z); t.lift = null; } } }
    const S = STEPS[D.k] || {}; D.ropes.forEach((r, i) => { const on = S.rope === i && !D.hold.a !== !D.hold.b || S.rope === i; for (const s of [1, -1]) { r[s].r.visible = on; r[s].r.scale.setScalar(1 + 0.12 * Math.sin(T * 5)); r[s].r.rotation.y = T * 1.5; } });
    D.TG.draw(rdt);
    // the ropes: from his hand over the fold to the post of the other half
    WHO.forEach((w, i) => { const s = D.hold[w], m = D.cord[i]; m.visible = !!s; if (!s) return; const p = G.P[w].pos, a = F.world(s, V(p.x, 1.1, p.z)), b = F.world(-s, V(-s * 5.5, 0.1, P0.ropes[S.rope ?? 0] || p.z)); m.position.copy(a); m.scale.set(1, 1, a.distanceTo(b)); m.lookAt(b); });
    if (D.fly) { D.fly.t += rdt; const u = sm(D.fly.t / 0.8), it = D.last; it.pos.lerpVectors(D.fly.from, V(P0.puzzle.x, P0.puzzle.y, P0.puzzle.z), u); it.mesh.scale.setScalar(Math.max(0.01, 1 - u)); }
    D.scan.getObjectByName('scan-gate-bar') && (D.scan.getObjectByName('scan-gate-bar').position.y = 1.6 + 1.2 * Math.sin(T * (T - (D.scanT || -9) < 0.8 ? 14 : 1.6)));
    for (const c of D.catch) { c.g.visible = c.on && G.T > c.from; if (c.g.visible) { c.g.rotation.y += rdt * 2; c.g.position.y = 0.25 * Math.abs(Math.sin(T * 4)); } }
    for (const w of WHO) { const g = D.guide.list.find((l) => l.w === w), s = sg(G.P[w].pos.x); if (k > 0.01 ? g.m.parent !== F.group(s) : g.m.parent !== G.root) (k > 0.01 ? F.group(s) : G.root).add(g.m); }
    D.guide.draw(rdt); D.lost.draw(rdt); for (const g of D.gk) g.tick(rdt); const at = [G.P.a.pos, G.P.b.pos]; D.K.update(rdt, at, cams); D.K2.update(rdt, at, cams); D.bips.update(rdt, { t: T, people: [G.P.a, G.P.b], cams }); },
  end(G) { G.data.teach.stop(); if (G.data.film) G.data.film.stop(); },
};
