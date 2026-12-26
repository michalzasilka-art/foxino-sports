// TINY TEAM 2 · planet 5 · BUBBLE OCEAN, THE SINGING REEF (Coder 4, 24 Dec 2026). The words and the learning of today's level 5 (spelling) in a new place with ONE idea: A WORD IS A MELODY, AND NOBODY CAN PLAY IT ALONE.
// Letters hang under shy jellyfish: shut for the one who has the word, open for the other one, so one must spell and the other must find. {b}'s bubble lifts the jellyfish, {a}'s net of light brings the letter home into a pipe of coral.
//   shown  three letters, all in reach        used  letters high up: jump and swim to them       turned  pearls in shells that want to shut ("Now!")       mixed  columns of bubbles, five letters
//   after every word the whale comes nearer and does something new (seawhale.js): five words, five acts
//   between them the ride in PUFF, the boat for two: {a} steers left and right, {b} blows it up (round = up, slim = down)       over  the whale has come nearer with every word; he carries both out through the roof of the water
// A wrong letter sounds funny and swims home: nothing is lost. The line between the halves is water, with one bubble that both share: it holds the letters and climbs to the roof, word by word (sealine.js).
// The place: sealand.js. How things look and move: sealook.js. The ride and the whale: searide.js. The test player: tests/bot-p5.js.
import * as THREE from '/penalty/lib/three.module.min.js';
import { rng, ready } from '../words.js?v=8';
import { sign, askHtml, pieces, told, hear, esc, gateEyes, makeLit, makeBlocked } from './taskview.js?v=5';
import { WHO as NAMES } from '../ui.js?v=20';
import { place, load, P5, TINT, LOOK } from './sealand.js?v=3';
import { shade } from './seareef.js?v=1';
import { makeRide } from './searide.js?v=14';
import { ACT } from './seawhale.js?v=3';
import { makeLife } from './sealife.js?v=1';
import { makeFilms } from './seafilm.js?v=6';
import { loadPlanets } from '../planets.js?v=4';
import { makeLine } from './sealine.js?v=4';
import { makeSong, tune } from '/shared/future/song.js?v=1';
import { makeBubbles } from '/shared/future/bubbles.js?v=1';
import { kitGate, plainLight } from '/shared/future/gatekit.js?v=6';
import { makeGuide } from '/shared/future/guide.js?v=5';
import { seeThrough } from '/shared/future/seethrough.js?v=2';
import { makeBips } from '/shared/future/bips.js?v=1';
import * as FUTURE from '/shared/future/future.js?v=1';
import { makeLost } from '../lost.js?v=20';
import { makeAlive, makeLazy, tipGate } from '/shared/future/mate.js?v=8';
import { teach5 } from './p5teach.js?v=7';
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, back = (t) => { t = cl(t); return 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2; }, WHO = ['a', 'b'], SIDE = { a: 1, b: -1 }, svg = (d) => `<svg viewBox="0 0 24 24"><path d="${d}" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const NET = svg('M4 6c5-3 11-3 16 0-1 8-4 12-8 14-4-2-7-6-8-14zM8 5l5 14M16 5l-5 14M5 10h14M7 14h10'), BUB = svg('M10 21a6 6 0 1 0 0-12 6 6 0 0 0 0 12zM7.500 14a3 3 0 0 1 2-2M18 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM19 15.500a1.500 1.500 0 1 0 0-3 1.500 1.500 0 0 0 0 3z');
// under water: soft long jumps, two strokes with the arms in the water, he sinks slowly
let SPACE = null;
const SEA = { weight: 0.42, high: 0.85, speed: 1.24, sink: 2.5, stroke: 3.3, strokes: 2 }, REACH = { b: 8.5, a: 12 }, HOLD = 9, STEP = 1.62, PIPE = 1.2, FLY = 0.85;
// letters one mixes up: they hang between the right ones
const NEAR = { A: 'E', E: 'I', I: 'E', O: 'U', U: 'O', B: 'P', P: 'B', C: 'K', K: 'C', G: 'J', J: 'G', S: 'C', M: 'N', N: 'M', T: 'D', D: 'T', F: 'V', V: 'F', W: 'V', L: 'R', R: 'L', H: 'N', Y: 'J' }, ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', WORDS = [0, 4, 6];   // (the steps in which there are words)

// he stands before a gate that is open already: which one (0, 1), else -1. Only ONE of its three doors is open: the arrow leads through that one, wherever he stands. (It went straight on: into a door that stayed shut, and there he leaned for two minutes)
const before = (D, p) => D.g.findIndex((g, i) => g.open && g.q && p.z < P5.gates[i].z + 0.6 && p.z > P5.gates[i].z - 16);
const DOORS = (D) => { const L = {}; P5.gates.forEach((q, i) => Object.defineProperty(L, `n${i}>c`, { enumerable: true, get: () => { const x = q.x + [2.03, 0, -2.03][D.g[i].q ? D.g[i].q.correct : 1]; return [[x, q.z - 1.9], [x, q.z + 2]]; } })); return L; };
// planet 5, before the whale: who is there while the other one is not ('a', 'b' or null)
const early = (G, D) => { if (D.step !== 7) return null; const at = (w) => G.P[w].pos.z > P5.quay[1] - 5.4, w = at('a') === at('b') ? null : at('a') ? 'a' : 'b'; return G.mode === 'solo' && w !== G.active ? null : w; };   /* (alone: only the player himself counts) */
export default {
  oneDoes: (G) => !!(G.data.q || G.data.on),   // (alone: the pieces and the boat need no change of the figure)
  id: 'l5', name: 'BUBBLE OCEAN', room: 'space', sky: ['sea', { turn: 180 }], area: { x: -40, z: -26, w: 80, d: 300 }, time: 540, stars: [650, 1100, 1450], how: 'The reef has lost its song! Build what you hear: {b} blows bubbles, {a} throws the net of light.',
  // the first visit: who you are, what you do (shared/future/firstpage.js)
  pics: [{ face: 'me' }, { img: '/tinyteam2/pics/l5-1.jpg', say: 'Catch the word!' }, { img: '/tinyteam2/pics/l5-2.jpg', say: 'Wake the whale!' }],
  joke: { a: 'bubble', b: 'fish' },   // (what he does while he waits: shared/future/jokes.js)
  powers: { a: { id: 'net', name: 'NET OF LIGHT', icon: NET }, b: { id: 'bubble', name: 'BUBBLES', icon: BUB } }, at: P5.start,
  load: (G) => Promise.all([ready(), load(G), /[?&]grey=1/.test(location.search) ? null : loadPlanets({ low: G.E.low }).then((s) => { SPACE = s; }).catch(() => null)]),
  build(G) {
    const D = G.data; Object.assign(D, { step: 0, r: 0, used: [], count: 0, words: 0, L: [], q: null, last: null, nextAt: 1.2, sent: {}, aim: { a: -1, b: -1 }, cool: { a: 0, b: 0 }, air: { a: 0, b: 0 }, was: { a: false, b: false }, swam: { a: 0, b: 0 }, said: {}, g: [], organ: { r: 0, n: 0, k: 0, up: false }, whaleT: -9, singT: 1, calm: !!G.S.fresh, calmT: 0 });
    for (const w of WHO) { G.P[w].held = false; G.P[w].lift = 0; }   // (what an ending leaves on the player)
    G.deep = -7; G.view = { ...G.view, dist: 9.2, high: 1.9, pitch: 0.2 }; place(G, D); const H = D.H, low = G.E.low;
    D.B = makeBubbles({ low }); G.add(D.B.root); D.song = makeSong(() => G.snd.context, () => G.snd.fx); D.line = makeLine(G);
    // six jellyfish and three shells, each of them twice (one for each lens), one pearl on its way, five pipes
    D.J = Array.from({ length: 6 }, (_, i) => ({ a: LOOK.jelly(H, G, 'a', LOOK.HUES[i % 4]), b: LOOK.jelly(H, G, 'b', LOOK.HUES[i % 4]), bub: D.B.big() })); D.C = [TINT.violet, TINT.rose, TINT.coral].map((c) => ({ a: LOOK.clam(H, G, 'a', c), b: LOOK.clam(H, G, 'b', c), bub: D.B.big() })); for (const q of [...D.J, ...D.C]) q.a.p = q.b.p = Math.random() * 6;
    D.pearl = LOOK.pearl(H, G); D.P = Array.from({ length: 5 }, (_, i) => LOOK.pipe(H, G, i)); D.shot = D.B.big();
    D.net = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshBasicMaterial({ color: 0xffe9a0, wireframe: true, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false })); D.net.visible = false; D.net.userData.noCast = true; G.add(D.net);
    D.mark = Object.fromEntries(WHO.map((w) => { const m = new THREE.Mesh(new THREE.RingGeometry(1.5, 1.66, 32), new THREE.MeshBasicMaterial({ color: 0x2ff0e6, transparent: true, opacity: 0.95, side: THREE.DoubleSide, depthWrite: false })); m.visible = false; m.userData.noCast = true; m.renderOrder = 5; G.add(m); G.only(w, m); return [w, m]; }));
    D.air0 = D.B.air({ z: 20, w: 30, d: 44, y1: 18, n: 42 }); D.cols = P5.reefs.flatMap((r) => r.lifts).map(([x, z, h]) => ({ x, z, h, air: D.B.air({ x, z, w: 1.9, d: 1.9, y0: 0, y1: h + 1.6, n: 34, up: 4.2, r: 0.17 }) }));

    // ----- the letters: what happens, on both devices in the same order
    D.signs = Array.from({ length: 9 }, () => { const s = sign(2.5, 0.95, { rim: '#3c63dc', px: 96 }); s.visible = false; G.add(s); return s; });   /* (pieces longer than two letters stand on a sign over the jellyfish) */
    G.on('word', ({ no, seed, q, use }) => { if (!D.q) newWord(G, D, no, seed, q, use); });
    G.on('nil', ({ w }) => { G.act(w, 'throw'); G.snd.play(w === 'a' ? 'net' : 'bubble'); const p = G.P[w].pos, y = G.P[w].yaw; if (w === 'b') D.B.puff(p.x + Math.sin(y), p.y + 1.1, p.z + Math.cos(y), { n: 8, r: 0.16, up: 0.9, push: { x: Math.sin(y) * 6, z: Math.cos(y) * 6 } }); else D.cast = { t: G.T, x: p.x + Math.sin(y) * 4, y: p.y + 1.6, z: p.z + Math.cos(y) * 4, r: 0.8 }; });
    G.on('bub', ({ i }) => { const f = D.L[i], p = G.P.b.pos; G.act('b', 'throw'); G.snd.play('bubble'); D.fly = { t: G.T, i, x: p.x, y: p.y + 1.1, z: p.z }; if (!f || f.st !== 'swim') return; f.st = 'bub'; f.t = G.T + 0.22; });
    G.on('free', ({ i }) => { const f = D.L[i]; if (!f || f.st !== 'bub') return; f.st = 'swim'; f.t = G.T; f.y1 = 1.3; G.snd.play('pop'); const q = spot(f, G.T); D.B.puff(q.x, q.y, q.z, { n: 14, r: 0.18, wide: 1.2 }); });
    G.on('net', ({ i }) => { const f = D.L[i], q = D.q; G.act('a', 'throw'); G.snd.play('net'); if (!f || !q || f.st !== 'bub') return; const next = q.got.indexOf(false), k = q.need[next] === f.ch ? next : -1, s = spot(f, G.T); D.cast = { t: G.T, ...s, r: 1.9 }; f.from = s; f.t = G.T; D.B.puff(s.x, s.y, s.z, { n: 12, r: 0.2, wide: 1.3 });
      if (k < 0) { q.bad++; q.miss++; f.st = 'wrong'; D.shake = G.T + FLY; const m = f.k = Math.max(0, next), later = q.need.some((c, j) => c === f.ch && !q.got[j]); G.after(FLY, () => { D.P[m].bad = G.T; D.song.oops(q.tune[m]); D.line.no(); G.say('ab', later ? `"${f.ch}" comes later!` : `No, not "${f.ch}".`, 2000); if (D.q === q) cards(G, D); }); G.after(2.2, () => { if (f.st === 'wrong') { f.st = 'swim'; f.t = G.T; f.y1 = 0; } }); return; }
      q.got[k] = true; q.miss = 0; f.st = 'home'; f.k = k; D.nod = G.T + FLY; G.after(FLY, () => { tone(G, D, q, k, 0.5); LOOK.write(D.P[k], f.ch); D.P[k].full = true; const p = pipeAt(D, k); G.points(10, { x: p.x, y: 3, z: p.z }); D.line.got(k, f.ch); D.B.puff(p.x, 3.4, p.z, { n: 9, r: 0.14 }); cards(G, D); if (D.q === q) for (const w of WHO) show5(G, D, w, 1.5, true); });
      if (q.got.every(Boolean)) sung(G, D, q); });
    G.on('board', () => D.ride.board()); D.ride = makeRide(G, D, () => cards(G, D));
    if (!D.grey) { D.alive = makeLife(G, D); D.film = makeFilms(G, D, SPACE); G.film(D.film.end); } D.H.done();

    P5.gates.forEach((q, i) => { const g = kitGate(G, D.K, { ...q, near: 7.5, points: [100, 40], color: 0xa080f2, wallColor: 0xb9a2e6 }); D['k' + i] = g; g.T.asked = true; D.g.push(g.T); });   // (it asks only when the words of its reef are done)
    const B = D.bips = makeBips({ scene: G.root, W: G.W, low, material: (k) => FUTURE.material(k === 'matt' ? 'soft' : k, { vertexColors: true, own: 1, keep: 1 }) });
    D.lost = makeLost(G, { places: P5.bips, points: [40, 20], secs: 5, van: P5.van, K: D.K, when: () => !D.on && D.step < 8 && !D.g.some((g) => g.state === 'ask') && !D.calm && G.T > D.calmT + 6, bip: (i) => B.figure({ size: 2, color: [0xff8f33, 0x2f9bf0, 0xff78b4, 0x47c46a, 0x8f6bff][i], top: ['phones', 'cap', 'propeller', 'lamp', 'spoon'][i], act: 'wait' }) });
    if (D.lost.show && D.calm) D.lost.show(false); D.teach = teach5(G, D, spot); D.pal = makeAlive(G, { things: () => (D.q ? D.L.filter((f) => f.st !== 'home').map((f) => spot(f, G.T)) : null), home: (m) => { const v = (D.step === 2 || D.step === 7) && this.goal(G, m), far = (w) => Math.hypot(G.P[w].pos.x - v.x, G.P[w].pos.z - v.z); return v && far(m) < 7 && far(G.active) < 6 ? { x: v.x, z: v.z, r: 1 } : null; }, off: () => D.on || D.step > 7 }); D.lazy = lazy(G, D);
    this.duel(G); D.eyes = gateEyes(G, D.g); D.guide = makeGuide(G, { area: (p) => { const i = before(D, p); return i < 0 ? 'c' : 'n' + i; }, links: DOORS(D), wide: (p) => (before(D, p) < 0 ? 1.3 : 0.45), goal: (w) => this.goal(G, w) }); D.K.done(); D.line.set(0, null); D.clear = seeThrough(H, /^(coral|kelp|flower|lampweed|terrace)/);
  },

  // the side contest: big bubbles rise from the sand, who swims into one has it
  duel(G) {
    const D = G.data, N = 20, R = rng(1 + Math.floor(G.rnd(0, 1e6))), L = Array.from({ length: N }, (_, i) => ({ x: (R() - 0.5) * 17, z: 164 + 17 * R(), t: i < 7 ? 0.1 * i : (i - 6) * 0.85, r: 0.5 + 0.2 * R(), v: 0.42 + 0.3 * R(), pop: false, b: D.B.big() })), at = G.root.children.length;
    const q = plainLight(G, () => G.duel({ ...P5.bell, name: 'CATCH THE BUBBLES', how: 'Swim into them!', look: [0, 172], secs: 15, start() { }, end() { for (const c of L) c.b.hide(); },
      update(d) { const t = 15 - d.left; L.forEach((c, i) => { const u = t - c.t; c.on = u > 0 && !c.pop; c.y = Math.min(4.6, 0.4 + u * c.v); if (!c.on) { c.b.hide(); return; } c.b.set(c.x, c.y, c.z, c.r * Math.min(1, u * 2), 0.6); for (const w of d.near(c.x, c.z)) { const p = G.P[w].pos; if (!c.pop && Math.hypot(p.x - c.x, p.z - c.z) < 0.95 && Math.abs(p.y + 0.8 - c.y) < 1.5) q.touch('c' + i, w, 'pop', { i, w }); } }); } }));
    q.got.pop = ({ i, w }) => { const c = L[i]; if (c.pop) return; c.pop = true; D.song.drip(i); D.B.puff(c.x, c.y, c.z, { n: 10, r: 0.15, wide: 0.5 }); q.add(w); }; D.duel = q; D.bubbles = L; D.bell = G.root.children[at]; },

  start(G) { const D = G.data; if (G.FIG.a.gadget) { G.FIG.a.gadget('net'); G.FIG.b.gadget('bubble'); } for (const w of WHO) { const p = G.P[w]; G.speed(w, SEA.speed); p.weight = SEA.weight; p.high = SEA.high; } if (D.film && !G.S.fresh) D.film.first(); D.teach.start(); },
  // {b}: a bubble round the jellyfish before him. {a}: the net over one that floats in a bubble. Alone: the button does what is next
  power(G, who, on) {
    const D = G.data, T = G.T; if (!on || !G.mine(who) || D.on || D.step > 6 || D.duel.on) return; const w = G.mode === 'solo' ? (D.aim.a >= 0 ? 'a' : 'b') : who; if (T < D.cool[w]) return; D.cool[w] = T + 0.6; const i = D.aim[w];
    if (i >= 0) { if (w === 'a') { const s = spot(D.L[i], T), p = G.P[who]; p.yaw = Math.atan2(s.x - p.pos.x, s.z - p.pos.z); }   /* (he turns to it) */ G.emit(w === 'a' ? 'net' : 'bub', { i }); return; } G.emit('nil', { w }); if (!D.q) return; if (w === 'a') G.say(who, D.L.some((f) => f.st === 'bub') ? 'Too far! Go to the bubble.' : `First ${NAMES.b} blows a bubble!`, 1600); else if (D.shutNear) G.say(who, 'It is shut! Wait until it opens.', 1600); },
  grab(G) { return !!G.data.on || G.data.step >= 8; },
  fell(G, w) { const p = G.P[w].pos; G.data.B.puff(p.x, p.y + 1, p.z, { n: 14, r: 0.16 }); },

  update(G, dt) {
    const D = G.data, T = G.T, P = G.P, S = D.sent;
    // the first visit: calm until the first word is sung. Alone the friend always has the word and says it
    if (D.calm) { G.S.left += dt; if (D.words > 0 || T > 240) { D.calm = false; D.calmT = T; if (D.lost.show) D.lost.show(true); } } else if (D.lost.off && D.lost.show) D.lost.show(true);
    if (G.mode === 'solo' && D.q && D.q.r === G.active) { D.q.r = G.other(G.active); for (const s of D.signs) G.only(G.active, s); cards(G, D); } if (D.q && D.q.show === 'fade' && !D.q.faded && T - D.q.t0 > 7) { D.q.faded = true; cards(G, D); }
    for (const w of WHO) swim(G, D, w, dt); D.ride.update(dt); aims(G, D); { const lit = D.lit = D.lit || makeLit(G), solo = G.mode === 'solo'; for (const w of WHO) lit(w, 'power', !D.teach.on && G.playing && (solo ? w === G.active && (D.aim.a >= 0 || (D.aim.b >= 0 && !D.L.some((f) => f.st === 'bub'))) : D.aim[w] >= 0)); const up = D.up && D.aim.b < 0 && !D.teach.on && !D.L.some((f) => f.st === 'bub'); if (up) D.upT = T; const wall = D.wall = D.wall || makeBlocked(G); for (const w of WHO) { const b = wall(w, dt) && !P5.gates.some((q) => Math.abs(P[w].pos.z - q.z) < 1.6); /* (no JUMP before a door: it opens nothing) */ lit(w, 'jump', G.playing && !D.teach.on && !D.on && (b || up) && (solo ? w === G.active : b || w === 'b')); } D.high = T - (D.upT ?? -9) < 1.5; if (D.far && D.aim.b < 0) { D.farT = T; D.col = D.far; } D.high2 = !!D.q && T - (D.farT ?? -9) < 4 && G.P[solo ? G.active : 'b'].pos.y < 2.6 ? D.col : null; }   /* (his button shines while a word is in reach. One hangs too high right before him: JUMP shines) */
    if (G.host) {
      const R = P5.reefs[D.r]; if (!D.q && WORDS.includes(D.step) && D.count < R.lens.length && T > D.nextAt && S.word !== D.words && !D.duel.on && (G.mode === 'solo' ? [G.active] : WHO).some((w) => P[w].pos.z > R.z0 - 1)) {   /* (alone: when the player himself is through the door, not when the friend has run ahead) */ S.word = D.words; const q = G.task('build', { n: D.words < 1 ? 3 : D.words < 2 ? 4 : 5, max: 60 }); G.emit('word', { no: D.words, seed: Math.floor(Math.random() * 1e9), q, ...choose(G, D, q) }); }
      D.L.forEach((f, i) => { if (f.st !== 'bub') { f.sent = false; return; } if (T - f.t > HOLD && !f.sent) { f.sent = true; G.emit('free', { i }); } });
      if (D.step === 1 || D.step === 5) { const g = D.g[D.step >> 2]; if (g.state === 'idle' && !S['g' + g.id]) { S['g' + g.id] = true; g.asked = false; } } }
    if (D.step === 1 && D.g[0].open) D.step = 2; if (D.step === 5 && D.g[1].open) { D.step = 6; D.r = 2; D.count = 0; D.nextAt = T + 1.4; }
    D.lazy();
    D.lost.tick(dt); this.words(G); D.eyes(); G.view.dist = D.q && slim() ? 11.4 : 9.2; if (D.eye) for (const w of WHO) if (D.eye[w] && G.T > D.eye[w][1]) { D.eye[w] = null; G.look(w, null); } D.pal();
  },

  // one line for each of them: what to do now
  words(G) {
    const D = G.data, q = D.q, A = D.ride.ask, bub = D.L.some((f) => f.st === 'bub'), key = [D.step, q ? q.no : '-', bub ? 1 : 0, D.on ? 1 : 0, A.state, D.duel.on ? 1 : 0, D.words, D.high2 ? 2 : q && D.high ? 1 : 0, D.ride.quiet() ? 1 : 0, early(G, D) || ''].join('|'); if (key === D.said.key) return; D.said.key = key; const say = (a, b, tag = '') => { const o = { tag, with: !!q || A.state === 'ask' }; G.tell('a', a, o); G.tell('b', b, o); };   /* (with = while the letters or words are asked, this line says how: it stays beside the question, ui.js) */
    if (D.step === 8 && !D.duel.on) return say('Hold on to the <b>whale</b>!', 'Hold on to the <b>whale</b>!', 'BOTH TOGETHER'); if (D.duel.on || D.step >= 8) return say(null, null);
    if (q && (D.high || D.high2) && !bub) { const t = D.high2 ? 'It is high. Go into the <b>bubbles</b>!' : 'It is high. <b>JUMP!</b>'; return G.mode === 'solo' ? say(t, t) : say(null, t); } if (q) { const all = G.mode === 'solo'; if (D.words < 1 || (D.words < 2 && !q.got.some(Boolean))) return all ? (bub ? say('Throw the <b>net</b>! {power}', 'Throw the <b>net</b>! {power}') : say('Blow a <b>bubble</b> {power} at it!', 'Blow a <b>bubble</b> {power} at it!')) : bub ? say('Throw the <b>net</b>! {power}', null) : say(null, 'Blow a <b>bubble</b> {power} at it!'); return say(null, null);   /* (only the one whose turn it is gets a hint: on a phone two cards beside each other are too much) */ }
    if (D.step === 2) return D.on ? say(null, null) : say('Go to <b>PUFF</b>, the boat!', 'Go to <b>PUFF</b>, the boat!', 'BOTH TOGETHER'); if (D.step === 3) return A.state === 'ask' ? (D.ride.quiet() ? say('Steer to the <b>word</b>: ◀ ▼ ▶', 'Steer to the <b>word</b>: ◀ ▼ ▶') : say(null, null)) : say('You steer: ◀ ▶', G.mode === 'solo' ? 'You steer: ◀ ▶' : 'You blow: ▲ ▼', 'THROUGH THE RINGS');
    if (D.step === 7 && early(G, D)) { const o = G.other(early(G, D)), t = `Wait for <b>{${o}}</b>!`; const go = 'Go to the <b>whale</b>!'; return G.mode === 'solo' ? say(t, t) : o === 'b' ? say(t, go) : say(go, t); }   /* (he stands before the whale already and the other one is still on his way) */
    if (D.step === 7) return say('Go to the <b>whale</b>!', 'Go to the <b>whale</b>!', 'BOTH TOGETHER'); return say(null, null);
  },
  goal(G, w) { const D = G.data; if (D.teach.on && w === G.active) return null; const p = G.P[w].pos, to = (x, z, stop = 0.8) => ({ x, z, in: 'c', stop }); if (D.high2 && !D.on && !D.duel.on && w === (G.mode === 'solo' ? G.active : 'b')) return to(D.high2.x, D.high2.z, 0.2); const n = before(D, p); if (n >= 0 && !D.on && !D.duel.on) return to(SIDE[w] * 1.6, P5.gates[n].z + 8);   /* (also while the next word is asked already: the other one may have gone ahead) */ if (D.on || D.duel.on || D.q || D.g.some((g) => g.state === 'ask')) return null; const s = SIDE[w] * 1.6, R = P5.reefs[D.r]; if (WORDS.includes(D.step)) return p.z < R.z0 + 6 ? to(s, R.z0 + 9) : null; if (D.step === 1) return to(s, P5.gates[0].z - 4); if (D.step === 5) return to(s, P5.gates[1].z - 4); if (D.step === 2) return to(s * 0.8, P5.dock[1] - 1.6, 0.4); if (D.step === 7) return to(s, P5.quay[1] - 3.4, 0.4); return null; },

  draw(G, rdt) {
    const D = G.data; if (!D.H || !D.ride) return; D.t = (D.t || 0) + rdt; reef(G, D, rdt); D.ride.draw(rdt, D.t); if (D.alive) D.alive.draw(rdt); if (D.film) D.film.tick(rdt); D.line.tick(rdt); D.B.update(rdt);
    const V = window.TT.view(), cams = V.map((v) => v.cam); D.clear.update(rdt, D.on || D.duel.on || window.TT.S.film ? [] : V.map((v) => ({ cam: v.cam, at: G.P[v.who].pos }))); D.H.update(rdt, [], cams); shade(D.H); D.K.update(rdt, [G.P.a.pos, G.P.b.pos], cams); LOOK.privates(D.H); D.k0.tick(rdt); D.k1.tick(rdt); if (!D.lost.off) D.lost.draw(rdt); D.teach.draw(rdt); D.bips.update(rdt, { t: G.T, people: [G.P.a, G.P.b], cams }); D.guide.draw(rdt); if (D.sea) { D.sea.update(D.t); D.sea.follow(Math.min(G.P.a.pos.z, G.P.b.pos.z)); } },
  end(G) { const D = G.data; D.teach.stop(); G.quiet = false; D.line.close(); LOOK.forget(); for (const w of WHO) { const p = G.P[w]; G.pose(w, ''); G.speed(w, 1); p.weight = 1; p.high = 1; p.lift = 0; p.held = false; if (G.FIG[w].gadget) G.FIG[w].gadget(null); G.card(w, 'gate', null); G.look(w, null); } },
};

// ---------- under water: he sinks softly; a new press of JUMP in the water is a stroke with both arms (two, until he stands again); a column of bubbles carries him up
function swim(G, D, w, dt) {
  const p = G.P[w], free = !D.on && D.step < 8; if (!p.ground && !p.far && !p.pull && free) p.vel.y = Math.max(p.vel.y, -SEA.sink);
  if (p.ground) D.air[w] = 0; if (!G.mine(w)) { if (!p.ground && Math.random() < dt * 3) D.B.puff(p.pos.x, p.pos.y + 0.2, p.pos.z, { n: 1, r: 0.08 }); return; }
  const j = p.press.jump, edge = j && !D.was[w]; D.was[w] = j; if (edge && free && !p.ground && !p.pull && !p.held && !p.out && p.air > 0.16 && D.air[w] < SEA.strokes) { D.air[w]++; p.vel.y = Math.max(p.vel.y, 0) * 0.3 + SEA.stroke; p.hov = 0; p.early = 0; D.B.puff(p.pos.x, p.pos.y + 0.1, p.pos.z, { n: 9, r: 0.12, wide: 0.3, up: 0.7, push: { x: 0, y: -2.2, z: 0 } }); G.snd.play('bubble', 2, { vol: 0.5 }); G.act(w, 'throw'); }
  if (Math.hypot(p.vel.x, p.vel.z) > 2 && p.ground && (D.swam[w] += dt) > 0.32) { D.swam[w] = 0; D.B.puff(p.pos.x, p.pos.y + 0.12, p.pos.z, { n: 2, r: 0.07, wide: 0.2, up: 0.9, secs: 0.9 }); }
  if (free) { let l = 0; for (const c of D.cols) if (Math.hypot(p.pos.x - c.x, p.pos.z - c.z) < 1.35 && p.pos.y < c.h + 0.6) l = 2.4 + cl((c.h - p.pos.y) * 2.2, -2.6, 2.4); const up = G.T - (D.blown ?? -9); if (up > 0 && up < 1.7 && !p.pull) l = Math.max(l, cl((3 - p.pos.y) * 3, 0, 3.4));   /* (the whale's bubbles: both float up) */ p.lift = l; }
}

// ---------- a word of the lesson (ENGLISH-FIRST: shape build): its letters and up to three wrong ones that look or sound like them; a long word comes in pieces, a sentence in words. They are caught in the right order: the next place in the bubble glows
const odds = (R, need, room) => { if (need.some((c) => c.length > 1)) return []; const up = need.every((c) => c === c.toUpperCase()), c0 = (c) => (up ? c : c.toLowerCase()), has = need.map((c) => c.toUpperCase()), odd = R.shuffle(has.map((c) => NEAR[c]).filter((c, i, A) => c && !has.includes(c) && A.indexOf(c) === i)).slice(0, 2); for (let i = 0; odd.length < 3 && i < 60; i++) { const c = ABC[R.int(26)]; if (!has.includes(c) && !odd.includes(c) && !'QXZ'.includes(c)) odd.push(c); } return odd.slice(0, Math.max(0, Math.min(3, room))).map(c0); };
// THE ANSWERS ARE IN THE PICTURE (CLEAR-AND-ALIVE, rule 1; only the host): of all places of this reef those that the lens sees at once when it turns to them, for an upright phone, too: it stands 9 to 11 m behind him (3 m less here: he runs on while he reads) and sees a third of the way to each side.   use = the places, 0… = jellyfish, then the shells
const slim = () => innerWidth < innerHeight * 0.8;
const places = (F) => [...F.jelly.map(([x, y, z]) => ({ x, y, z })), ...F.clam.map(([x, z]) => ({ x, y: 1, z }))];
function choose(G, D, task) {
  const F = P5.reefs[D.r], L = places(F), n = L.length, solo = G.mode === 'solo', a = G.P[G.active].pos, b = G.P[G.other(G.active)].pos, px = solo ? a.x : (a.x + b.x) / 2, pz = solo ? a.z : (a.z + b.z) / 2, v = window.TT.view().find((q) => q.who === G.active) || window.TT.view()[0], half = Math.min(0.55, Math.tan(v.cam.fov * PI / 360) * v.cam.aspect) * (G.mode === 'room' ? 0.7 : 1), want = Math.min(n, pieces(task, 5).need.length + (pieces(task, 5).need.some((c) => c.length > 1) ? 0 : 3)), late = D.words > 0, back0 = slim() ? 7.5 : 6; let best = null;
  for (let k = 0; k < 36; k++) { const y = k * PI / 18, s = Math.sin(y), c = Math.cos(y), ex = px - s * back0, ez = pz - c * back0, out = L.map((q, i) => { const dx = q.x - ex, dz = q.z - ez, d = dx * s + dz * c, u = (dx * c - dz * s) / Math.max(1, d), off = Math.abs(u) * d + 1.4 - d * half; return { i, u, r: 1.4 / Math.max(6, d), v: q.y / Math.max(1, d), bad: (d < back0 + 2.5 ? back0 + 5.5 - d : 0) + Math.max(0, off) + Math.max(0, d - 34) * 0.3 + (late || q.y < 3 ? 0 : 6) + ((q.y - 3.2) / Math.max(4, d) > (slim() ? 0.17 : 0.06) && (slim() || Math.abs(dx * c - dz * s) < 0.3 * d) ? 4 : 0) /* (so high it would hang behind the card) */ }; }), S = []; while (S.length < want) { let b = null; for (const q of out) { if (S.includes(q)) continue; const c = q.bad + (S.some((p) => Math.abs(p.u - q.u) < p.r + q.r && Math.abs(p.v - q.v) < 0.09) ? 2.5 : 0); if (!b || c < b.c) b = { q, c }; } b.q.bad = b.c; S.push(b.q); } const bad = S.reduce((t, q) => t + q.bad, 0) + 0.4 * (1 - Math.cos(turn(y, v.cam))); if (!best || bad < best.bad) best = { bad, S }; }
  return { use: best.S.map((q) => q.i) };
}
const turn = (y, cam) => { const d = cam.getWorldDirection(new THREE.Vector3()); return y - Math.atan2(d.x, d.z); };
// the lens turns to all words that are left (never to the right one alone)
const show5 = (G, D, w, secs, ifNot) => { const S = D.L.filter((f) => f.st === 'swim' || f.st === 'bub').map((f) => spot(f, G.T)), v = window.TT.view().find((q) => q.who === w); if (!S.length || G.P[w].out || !v) return; if (ifNot && S.every((s) => { const q = new THREE.Vector3(s.x, s.y, s.z).project(v.cam); return q.z < 1 && Math.abs(q.x) < 0.9; })) return;   /* (they are all in his picture already) */ const p = G.P[w].pos, y = S.map((s) => Math.atan2(s.x - p.x, s.z - p.z)), m = Math.atan2(y.reduce((t, q) => t + Math.sin(q), 0), y.reduce((t, q) => t + Math.cos(q), 0)), o = { x: p.x + 14 * Math.sin(m), z: p.z + 14 * Math.cos(m) }; G.look(w, o); D.eye = { ...(D.eye || {}), [w]: [o, G.T + secs] }; };
function newWord(G, D, no, seed, task, use) {
  const R = rng(seed), F = P5.reefs[D.r], P = pieces(task, 5), need = P.need, room = F.clam.length + F.jelly.length;
  D.q = { task, show: P.show, bare: P.copy && P.show !== 'none', seps: P.seps, full: P.full, need, got: need.map(() => false), r: G.mode === 'solo' ? G.other(G.active) : no % 2 ? 'b' : 'a', bad: 0, miss: 0, no, t0: G.T, tune: tune(R, need.length) }; const all = R.shuffle([...need, ...odds(R, need, room - need.length)]), at = places(F), S = R.shuffle(use || []); for (const i of R.shuffle(at.map((_, i) => i))) if (!S.includes(i)) S.push(i); const now = S.slice(0, all.length); if (no < 2) { now.sort((a, b) => (at[a].y > 3) - (at[b].y > 3)); all.sort((a, b) => !need.includes(a) - !need.includes(b)); }   /* (the word of the teacher and the first one of his own: all their pieces hang low, nobody has to jump yet) */ const nth = [0, 0];
  D.L = all.map((ch, i) => { const s = at[now[i]], c = now[i] >= F.jelly.length; return { ch, i, clam: c, n: nth[c ? 1 : 0]++, x: s.x, y: s.y, z: s.z, st: 'swim', t: -9, y1: 0, born: G.T + 0.3 + i * 0.16, p: R() * 5, long: ch.length > 2 }; });
  D.L.forEach((f, i) => { for (const w of WHO) LOOK.write((f.clam ? D.C : D.J)[f.n][w], f.long ? ' ' : f.ch); const s = D.signs[i]; if (f.long) { s.show(f.ch); G.only(G.other(D.q.r), s); } }); Object.assign(D.organ, { r: D.r, n: need.length, up: true }); D.P.forEach((p, i) => { LOOK.write(p, ' '); p.full = false; if (i < need.length) p.len = 2.5 - D.q.tune[i] * 0.082; }); cards(G, D); D.line.set(D.words, D.q); G.snd.play('piece', 1); need.forEach((c, i) => G.after(0.5 + i * 0.12, () => D.song.drip(i))); hear(G, task, D.q.r); for (const w of WHO) show5(G, D, w, 2.6);
}
// all letters are home: the pipes play the word, the whale answers and comes nearer
function sung(G, D, q) {
  D.eye = null; D.words++; D.count++; D.q = null; D.last = q; G.done(q.task, true, 1 + q.bad); const n = q.need.length, t0 = FLY + 0.6, t1 = t0 + n * 0.4, ta = t1 + 0.4; D.nextAt = G.T + ta + ACT + 0.1; D.ride.acts.start(D.words, ta); for (const g of D.L) if (g.st === 'swim' || g.st === 'bub') { g.from = spot(g, G.T); g.st = 'off'; g.t = G.T + 0.5; }
  const turn = (o) => { for (const w of WHO) if (!G.P[w].out) G.look(w, o); };   // (everybody looks: first at the pipes, then at the whale)
  G.after(0.45, () => turn({ x: 0, z: P5.reefs[D.r].organ, pitch: 0.12 }));
  G.after(t0 - 0.1, () => { G.points(q.bad ? 30 : 60, { x: 0, y: 4, z: P5.reefs[D.r].organ }); told(q.task); D.line.full(D.words); }); for (let j = 0; j < n; j++) G.after(t0 + j * 0.4, () => tone(G, D, q, j, j === n - 1 ? 0.8 : 0.36));
  G.after(ta, () => { turn(null); D.whaleT = G.T; D.singT = D.song.deep(q.tune.map((s, j) => [s, j === n - 1 ? 0.8 : 0.34])); }); G.after(ta + ACT - 0.35, () => { turn(null); D.organ.up = false; cards(G, D); D.line.clear(); if (D.count >= P5.reefs[D.r].lens.length) D.step++; });
}
// where a letter is now: in a bubble it rises and drifts to the middle of the way, towards {a}
function spot(f, T) {
  if (f.clam) return { x: f.x, y: 1.05 + (f.st === 'bub' ? 0.12 * Math.sin(T * 2) : 0), z: f.z }; const b = 0.13 * Math.sin(T * 1.2 + f.p), up = f.st === 'bub' ? 1.3 * sm((T - f.t) / 0.9) : f.y1 ? f.y1 * (1 - sm((T - f.t) / 1.2)) : 0; const e = f.st === 'bub' ? sm((T - f.t) / 1.5) : f.y1 ? 1 - sm((T - f.t) / 1.2) : 0; return { x: f.x * (1 - 0.55 * e) + 0.22 * Math.sin(T * 0.6 + f.p), y: f.y + b + up, z: f.z };
}
// ALONE, nothing new: after 20 s the teacher shows the next piece again (the arrow, the hand on the button), after 40 s the friend blows the bubble round it, or says what he thinks at a word gate
const lazy = (G, D) => makeLazy(G, () => { const q = D.q, g = D.g.find((x) => x.state === 'ask' && !x.away); return D.duel.on ? null : q ? [q.no, q.bad, q.got.filter(Boolean).length, D.L.some((f) => f.st === 'bub')].join() : g ? 'gate' + g.id + g.tries : null; },
  [[20, () => { if (D.q && !D.teach.on) D.teach.again(); else if (!D.q) G.say(G.active, 'Swim through the right door!', 2400); }], [40, () => { const q = D.q; if (!q) return tipGate(G, D.g); const t = q.need[q.got.indexOf(false)], i = D.L.findIndex((f) => f.st === 'swim' && f.ch === t); if (i >= 0 && !D.L.some((f) => f.st === 'bub')) { G.say(G.active, 'Let me help you! Throw the net!', 2400, { now: true }); G.emit('bub', { i }); } }]]);
const shellOpen = (f, T) => f.st === 'bub' || T < f.born + 5 || (T + f.p) % 5 < 3.6, pipeAt = (D, k) => ({ x: ((D.organ.n - 1) / 2 - k) * STEP * PIPE, z: P5.reefs[D.organ.r].organ });
function tone(G, D, q, k, secs) { const p = D.P[k]; if (D.alive) D.alive.heard(); p.on = G.T; p.secs = secs; D.song.pipe(q.tune[k] ?? 0, { secs }); const s = pipeAt(D, k); D.B.puff(s.x, 0.6 + p.len * PIPE + 0.8, s.z, { n: 4, r: 0.13, up: 1.8 }); }
// which jellyfish {b}'s bubble would take, which bubble {a}'s net reaches: roughly before him, the nearest one
function aims(G, D) {
  const T = G.T, solo = G.mode === 'solo'; D.shutNear = false; D.up = false; D.far = null; for (const w of WHO) { D.aim[w] = -1; const p = G.P[solo ? G.active : w]; if (!D.q || p.out || D.on || D.duel.on) continue; const fx = Math.sin(p.yaw), fz = Math.cos(p.yaw); let best = 1e9;
    D.L.forEach((f, i) => { if (f.st !== (w === 'a' ? 'bub' : 'swim') || T < f.born + 0.4) return; const s = spot(f, T), dx = s.x - p.pos.x, dz = s.z - p.pos.z, d = Math.hypot(dx, dz) || 1, dy = Math.abs(s.y - p.pos.y - 1.1), dot = (dx * fx + dz * fz) / d; if (d > REACH[w] || dy > (w === 'a' ? 8 : 3.2 + (d < 5.5 ? 99 : 0)) || (w === 'b' && d > 1.6 && dot < 0.25)) return;   /* (the net reaches all round him: a bubble goes to the middle, often behind the one who has just blown it, and then no button shone until it burst, again and again) */ if (w === 'b' && dy > 3.2) { if (s.y > 6 && p.pos.y < 2.4) D.far = D.cols.reduce((b, c) => (!b || Math.hypot(c.x - s.x, c.z - s.z) < Math.hypot(b.x - s.x, b.z - s.z) ? c : b), null); else if (s.y > p.pos.y + 1) D.up = true; return; }   /* (two hang so high that only the column of bubbles gets him there) */ if (w === 'b' && f.clam && !shellOpen(f, T)) { if (d < 5) D.shutNear = true; return; } const v = d + (1 - dot) * 7 + dy; if (v < best) { best = v; D.aim[w] = i; } }); }
}
// the cards: what is asked, and the places of the word. see = the letters stand there · ghost = faint · fade = faint for a few seconds · none = from memory (after two wrong ones the next letter shows itself)
function cards(G, D) {
  const q = D.q; if (!q) { if (!D.ride.cards()) for (const w of WHO) G.card(w, 'gate', null); return; } const r = q.r, d = G.other(r), next = q.got.indexOf(false), long = q.need.join('').length + q.need.length, faint = q.show === 'ghost' || (q.show === 'fade' && G.T - q.t0 < 7);
  const tile = (c, i) => { const on = q.got[i], see = on || q.show === 'see' || faint || (i === next && q.miss > 1), o = on || q.show === 'see' ? 1 : 0.42; return `<span style="display:inline-block;min-width:1.1em;text-align:center;border-radius:.3em;padding:.04em .2em;${q.seps[i] ? 'margin-left:.32em;' : ''}white-space:nowrap;background:${i === next ? '#ffd84a' : on ? 'rgba(40,60,140,.12)' : 'rgba(60,99,220,.16)'};color:#1a2150;font-weight:900"><span style="opacity:${see ? o : 0}">${see ? esc(c) : '_'}</span></span>`; };
  const row = `<span style="display:inline-flex;flex-wrap:wrap;justify-content:center;gap:.2em;vertical-align:middle;font-size:${long > 34 ? 0.62 : long > 18 ? 0.8 : 1}em">${q.need.map(tile).join('')}</span>`, ask = `<span style="display:inline-flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:.15em .5em"><span>${askHtml(q.task, { bare: q.bare })}</span>${row}</span>`, one = q.need.some((c) => c.length > 1) ? 'WHAT COMES NEXT?' : 'WHICH LETTER COMES NEXT?';
  if (G.mode === 'solo') { G.card(r, 'gate', null); G.card(d, 'gate', ask, one); return; }
  G.card(r, 'gate', ask, `SAY THE NEXT ONE TO ${NAMES[d].toUpperCase()}`); G.card(d, 'gate', `What comes next? <b>Ask ${NAMES[r]}!</b>`, q.need.some((c) => c.length > 1) ? 'YOU SEE THE PIECES' : 'YOU SEE THE LETTERS');
}

// ---------- the reef in every picture: letters, pipes, the bubble and the net on their way
const EMPTY = { J: new Set(), C: new Set() };
function reef(G, D, dt) {
  const T = G.T, t = D.t, q = D.q, O = D.organ, reader = q ? q.r : null, used = EMPTY; used.J.clear(); used.C.clear(); D.pearl.g.visible = false; const aside = D.aside = (D.aside || 0) + ((D.duel.on ? 1 : 0) - (D.aside || 0)) * (1 - Math.exp(-6 * dt));   // (while they catch bubbles the letters are away)
  // shy = the hat is down: for the one who has the word, always; for the other one only a little when somebody stands right beside it
  for (const f of D.L) { const S = (f.clam ? D.C : D.J)[f.n], s = spot(f, T), age = T - f.born, big = f.st === 'bub' ? sm((T - f.t) / 0.4) : 0, away = f.st === 'home' || f.st === 'wrong'; let k = (age < 0 ? 0 : back(age / 0.6)) * (aside > 0.02 ? 1 - aside : 1), gone = false, x = s.x, y = s.y, z = s.z;
    if (away) { const u = (T - f.t) / FLY, p = pipeAt(D, f.k), hy = 0.9 + D.P[f.k].len * PIPE + 0.7; if (u < 1) { const e = sm(u); x = f.from.x + (p.x - f.from.x) * e; z = f.from.z + (p.z - f.from.z) * e; y = f.from.y + (hy - f.from.y) * e + Math.sin(PI * e) * 2.6; k = 1 - 0.55 * e; } else if (f.st === 'wrong') { const e = sm((u - 1.35) / 0.95); x = p.x + (f.x - p.x) * e; z = p.z + (f.z - p.z) * e; y = hy + (f.y - hy) * e + Math.sin(PI * e) * 3; k = u < 1.35 ? 0.3 : 0.45 + 0.55 * e; } else { const v = cl((u - 1) / 1.6); x = p.x; z = p.z - 0.4; y = hy + 7 * v * v; k = 0.45 * (1 - v); gone = v >= 1; } }
    if (f.st === 'off') { const v = cl((T - f.t) / 1.7); x = f.from.x; z = f.from.z; y = f.from.y + 8 * v * v; k = 1 - v; gone = v >= 1; }
    { const m = D.signs[f.i], see = !!f.long && !away && f.st !== 'off' && k > 0.3 && (!f.clam || shellOpen(f, T)); m.visible = see; if (see) { const v = window.TT.view().find((q) => q.who !== reader) || window.TT.view()[0], cx = v.cam.position.x - x, cz = v.cam.position.z - z, d = Math.hypot(cx, cz) || 1; m.position.set(x + cx / d * 1.15, y + (f.clam ? 0.75 : 0.5), z + cz / d * 1.15); m.rotation.y = Math.atan2(-cx, -cz); m.scale.setScalar(k * cl(d / 9, innerHeight < 520 ? 0.85 : 0.55, 1.7));   /* (held before its face; bigger when it is far away, so it can be read) */ } } (f.clam ? used.C : used.J).add(f.n); if (age < 0.05) for (const w of WHO) S[w].k = !f.clam && w === reader ? 1 : 0;   /* (they come already shut: no peek for the one who has the word) */
    if (f.clam) { const c = f.st === 'off' || f.st === 'home' ? 1 - sm((T - f.t - (f.st === 'home' ? 1 : 0)) / 0.8) : k; for (const w of WHO) { const o = S[w]; o.g.visible = c > 0.01; if (!o.g.visible) continue; o.g.position.set(f.x, 0, f.z); o.g.scale.setScalar(Math.max(0.01, c)); LOOK.face(G, o, w, f.x, f.z, dt); LOOK.clamPose(o, dt, away ? 0 : w === reader ? (f.st === 'bub' ? 0.09 : 0) : shellOpen(f, T) ? 0.63 : 0.05, t); o.pearl.visible = !away; }
      if (away && !gone && k > 0.02) { D.pearl.g.visible = true; D.pearl.g.position.set(x, y, z); D.pearl.g.scale.setScalar(k * 1.1); LOOK.write(D.pearl, f.ch); } if (f.st === 'bub') S.bub.set(f.x, 1.2, f.z, 1.75 * big, 0.6); else S.bub.hide(); continue; }
    for (const w of WHO) { const o = S[w], p = G.P[w].pos; o.g.visible = !gone && k > 0.01; if (!o.g.visible) continue; o.g.position.set(x, y, z); o.g.scale.setScalar(Math.max(0.01, k)); LOOK.face(G, o, w, x, z, dt); LOOK.jellyPose(o, dt, t, { shy: away ? 0 : w === reader ? 1 : f.st === 'swim' && Math.hypot(p.x - x, p.y + 1 - y, p.z - z) < 1.7 ? 0.45 : 0, fly: away ? 1 : w !== reader ? big : 0, glad: away ? 1 : 0 }); }
    if (f.st === 'bub') S.bub.set(x, y + 0.5, z, 2.05 * big, 0.6); else if (away && T - f.t < FLY) S.bub.set(x, y + 0.2, z, 1.2 * k + 0.6, 1); else S.bub.hide(); }
  for (const [L, U] of [[D.J, used.J], [D.C, used.C]]) L.forEach((S, i) => { if (!U.has(i)) { S.a.g.visible = S.b.g.visible = false; S.bub.hide(); } });
  // the pipes come up out of the sand for a word and go down again after it
  O.k = cl(O.k + (O.up ? dt / 0.8 : -dt / 0.8)); const e = O.up ? back(O.k) : sm(O.k); D.P.forEach((p, i) => { p.g.visible = O.k > 0.01 && i < O.n; if (!p.g.visible) return; const s = pipeAt(D, i); p.g.position.set(s.x, 0.12 - 4.4 * (1 - e), s.z); p.g.scale.setScalar(PIPE); LOOK.pipePose(p, dt, T, { secs: p.secs || 0.4, ready: !p.full && !!q }); });
  // {b}'s bubble on its way, {a}'s net of light
  const F = D.fly; if (F && T - F.t < 0.26 && D.L[F.i]) { const u = (T - F.t) / 0.26, s = spot(D.L[F.i], T); D.shot.set(F.x + (s.x - F.x) * u, F.y + (s.y - F.y) * u, F.z + (s.z - F.z) * u, 0.35 + 1.1 * u, 1); } else D.shot.hide();
  const C = D.cast; D.net.visible = !!C && T - C.t < 0.55; if (D.net.visible) { const u = (T - C.t) / 0.55, p = G.P.a.pos, v = sm(u / 0.35); D.net.position.set(p.x + (C.x - p.x) * v, p.y + 1.2 + (C.y - p.y - 1.2) * v, p.z + (C.z - p.z) * v); D.net.scale.setScalar(C.r * (0.3 + 0.7 * v) * (1 - 0.6 * sm((u - 0.5) / 0.5))); D.net.rotation.set(t * 3, t * 4, 0); D.net.material.opacity = 0.9 * (1 - sm((u - 0.6) / 0.4)); }
  // the ring round what his button would take now
  const views = window.TT.view(); for (const w of WHO) { const m = D.mark[w], f = D.aim[w] >= 0 ? D.L[D.aim[w]] : null, solo = G.mode === 'solo'; m.visible = !!f && G.playing && (!solo || w === (D.aim.a >= 0 ? 'a' : 'b')); if (!m.visible) continue; const s = spot(f, T), v = views.find((q) => q.who === w) || views[0]; m.position.set(s.x, s.y + (f.clam ? 0.1 : 0.45), s.z); if (v) m.quaternion.copy(v.cam.quaternion); m.scale.setScalar((w === 'a' ? 1.28 : 1) * (1 + 0.05 * Math.sin(t * 6))); if (solo) m.layers.set(0); }
  D.air0.z = (G.P.a.pos.z + G.P.b.pos.z) / 2 + 8;
}
export { cards };
