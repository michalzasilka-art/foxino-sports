// TINY TEAM 2 · planet 8 · THE GRUMPY CLOCKWORK (Coder 1, 24 Dec 2026), the last one. The words and rules of today's level 8 (WHAT TIME IS IT?) round a clock robot as high as a house. ONE idea: his moustache is the two hands of the clock, {a} has the red short one, {b} the blue long one. Set him right three times and time runs forward again.
//   round 1 GRUMPY    he throws cushions and stamps: each knows which colour the OTHER one has to throw back. TICK … no weight (planet 1): each sees where the OTHER one's wheel floats. Two times: one reads, one turns
//   round 2 PUZZLED   he shakes them off, the book folds (planet 3), wheels roll down the pages, three cuckoo boxes. Two times: each knows one half of the time and turns the hand of his own colour
//   round 3 GIGGLING  he hops: goo on his feet when they are down, the cuckoo asks, the fan tickles him, goo + air = jelly (planet 6). A quarter to …, then TWELVE O'CLOCK, both together
//   the bells         twelve strikes, a jump on a strike sends up a firework, he dances with everybody
// Nothing hurts here: a cushion, a wheel, a stamp = dizzy for a moment. The place and he: clockwork.js · the questions: clockwords.js · the test player: tests/bot-p8.js
import * as THREE from '/penalty/lib/three.module.min.js';
import * as FUTURE from '/shared/future/future.js?v=1';
import { timeText, clockPic, ready } from '../words.js?v=8';
import { place, load, COL, PLACES as P0 } from './clockwork.js?v=1';
import { makeLost, freed } from '../lost.js?v=8';
import { kitGate, plainLight } from '/shared/future/gatekit.js?v=2';
import { makeGuide } from '/shared/future/guide.js?v=1';
import { makeBips } from '/shared/future/bips.js?v=1';
import { makeWords } from './clockwords.js?v=1';
import { makeFilms, loadFilms } from './clockfilm.js?v=1';
import { makeLight } from './clocklight.js?v=1';
const GOO = '<svg viewBox="0 0 24 24"><path d="M12 2.500c3.200 4.600 5.500 7.700 5.500 11a5.500 5.500 0 0 1-11 0c0-3.300 2.300-6.400 5.500-11z" fill="currentColor"/><path d="M3 21.500c2-2 4 0 6-1s3 1 5 .5 4.500-1 7 .5" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round"/></svg>', FAN = '<svg viewBox="0 0 24 24"><path d="M2 9h12a3 3 0 1 0-3-3M2 13h17a3 3 0 1 1-3 3M2 17h8a2.500 2.500 0 1 1-2.500 2.500" fill="none" stroke="currentColor" stroke-width="2.300" stroke-linecap="round"/></svg>';
const POW = { a: { id: 'glue', name: 'GOO', icon: GOO }, b: { id: 'wind', name: 'FAN', icon: FAN } };
const PI = Math.PI, WHO = ['a', 'b'], SIDE = { a: 1, b: -1 }, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, k) => a + (b - a) * k, NAME = { a: '{A}', b: '{B}' };
const SHORT = '<b style="color:#b3261c">short hand</b>', LONG = '<b style="color:#1f4fc4">long hand</b>', NEED = 3, FLY = 1.35, RING = 8.5, SECS = 2.6, TICKLE = 2.6, HUES = Object.keys(COL);
const NUM = ['ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN', 'ELEVEN', 'TWELVE'];
// the hour one SAYS: for "quarter to four" the red hand is set to four and then stands a little before it, as on a real clock
const real = (h, m) => (m > 30 ? (h + 10) % 12 + 1 : h), says = (h, m) => (m > 30 ? h % 12 + 1 : h);
const TIMES = [{ at: 'deck', how: 'read', r: 'a', m: [0, 30] }, { at: 'deck', how: 'read', r: 'b', m: [30, 0] }, { at: 'page', how: 'half', m: [15, 30] }, { at: 'page', how: 'half', m: [45, 15] }, { at: 'deck', how: 'half', m: [45] }, { at: 'deck', how: 'both', m: [0], h: 12 }];
// where a lost wheel floats (his front is -z)
export const LOST = [{ say: 'behind him', at: [1.2, 7.4, 14.6] }, { say: 'above his head', at: [0.4, 16.6, 4.6] }, { say: 'between his feet', at: [0, 1.0, 1.3] }, { say: 'next to his hand', at: [8.4, 4.6, 4.6] }];
const STEPS = [{ way: 1 }, { words: 0 }, { wake: 1 }, { pillow: 1 }, { float: 1 }, { time: 0 }, { time: 1 }, { shake: 1 }, { roll: 1 }, { words: 1 }, { time: 2 }, { time: 3 }, { flat: 1 }, { hop: 1 }, { words: 2 }, { tickle: 1 }, { jelly: 1 }, { time: 4 }, { time: 5 }, { bells: 1 }], nth = (f) => STEPS.findIndex(f);
const K0 = { gate: nth((s) => s.words === 0), wake: nth((s) => s.wake), pillow: nth((s) => s.pillow), float: nth((s) => s.float), t0: nth((s) => s.time === 0), shake: nth((s) => s.shake), roll: nth((s) => s.roll), box: nth((s) => s.words === 1), t2: nth((s) => s.time === 2), flat: nth((s) => s.flat), hop: nth((s) => s.hop), bird: nth((s) => s.words === 2), tickle: nth((s) => s.tickle), jelly: nth((s) => s.jelly), t4: nth((s) => s.time === 4), t5: nth((s) => s.time === 5), bells: nth((s) => s.bells) };

export default {
  id: 'l8', name: 'THE GRUMPY CLOCKWORK', room: 'space', sky: ['clock', { turn: 180 }], area: { x: -30, z: -84, w: 60, d: 162 }, time: 480, stars: [700, 1200, 1700], how: 'The big clock is grumpy: time runs the wrong way round! One of you knows the time, the other one turns the hands.', get last() { const n = freed(); return `${n ? `You freed ${n} ${n > 1 ? 'Bips' : 'Bip'}. ` : ''}Thank you for playing together!`; },
  powers: POW, at: P0.start, steps: STEPS, times: TIMES, K0,
  load: (G) => Promise.all([ready(), load(G), loadFilms(G)]),
  build(G) {
    const D = G.data; Object.assign(D, { k: -1, t0: 0, sent: -9, on: { a: false, b: false }, next: { a: 0, b: 0 }, hot: { a: '', b: '' }, bumped: { a: -9, b: -9 }, fl: { a: null, b: null }, jt: { a: -9, b: -9 }, eye: { a: false, b: false }, rings: [], C: [], want: {}, hits: { a: 0, b: 0 }, got: { a: 0, b: 0 }, spot: {}, t: null, ph: '', h: 8, m: 30, tries: 0, up: 0, upT: -99, foot: [false, false], tick: 0, shots: [], fires: {}, aid: { a: false, b: false }, miss: { a: 0, b: 0 }, knock: { a: 0, b: 0 }, hitT: { a: 0, b: 0 } });
    for (const w of WHO) { G.P[w].held = false; G.P[w].lift = 0; } G.deep = -5; G.view = { ...G.view, dist: 9.2, high: 2.2, pitch: 0.16, turn: 0.6, reach: 1.3 }; D.view = { ...G.view };
    const F = place(G, D), half = (o, s) => { F.group(s).add(o); return o; }, him = D.him; him.mood = 'sleepy'; D.half = half; D.light = makeLight(G); D.near = 0; const m3 = (c, k = 'colour') => FUTURE.material(k, { color: c });
    // the word gate
    { const g = D.gate = kitGate(G, D.K2, { x: 0, y: 0, z: P0.gate, near: 7, wall: 8, points: [100, 40], neutral: true, color: 0x6a76c8, wallColor: 0xdcd6ee }); g.T.asked = true; for (const s of [1, -1]) G.box({ x: s * 5.6, y: 0, z: P0.gate, w: 3.4, h: 6, d: 1.2, mesh: false, cam: false }); }
    makeWords(G, D, (n) => D.k === [K0.gate, K0.box, K0.bird][n]);
    // cushions, their shadows, the rings of his stamp, the rolling wheels
    { const s = new THREE.CircleGeometry(1, 24).rotateX(-PI / 2), r = new THREE.TorusGeometry(1, 0.05, 5, 56).rotateX(PI / 2), dark = new THREE.MeshBasicMaterial({ color: 0x1c2360, transparent: true, opacity: 0.34, depthWrite: false });
      for (let i = 0; i < 16; i++) { const m = D.K.thing('cushion', { colour: COL[HUES[i % 4]] }), q = new THREE.Mesh(s, dark); m.visible = q.visible = false; q.userData.noCast = true; G.add(m); G.add(q); D.C.push({ m, q, c: i % 4, on: false, t0: -99 }); }
      D.rm = Array.from({ length: 3 }, () => { const m = new THREE.Mesh(r, m3(0xffc24a, 'glow')); m.visible = false; m.userData.noCast = true; m.frustumCulled = false; G.add(m); return m; });
      D.wm = Array.from({ length: 10 }, (_, i) => { const h = D.K.thing('roller', { colour: COL[HUES[i % 4]] }); h.visible = false; half(h, i < 5 ? 1 : -1); return { h, t: h.getObjectByName('roller-wheel'), on: false, x: 0, z: 0, t0: 0 }; }); }
    // help for a small child: a golden ring round the right cushion, in the own picture only
    D.aidR = {}; for (const w of WHO) { const m = new THREE.Mesh(new THREE.TorusGeometry(1.3, 0.1, 6, 36).rotateX(PI / 2), m3(0xffc24a, 'glow')); m.visible = false; m.userData.noCast = true; G.add(m); G.only(w, m); D.aidR[w] = m; }
    // the two lost wheels of his hands: only the PARTNER sees where one floats
    D.lw = {}; for (const w of WHO) { const g = new THREE.Group(), q = D.deck[w === 'a' ? 'h' : 'm'].w.clone(); q.position.set(0, 0, 0); q.scale.setScalar(1.7); g.add(q); g.visible = false; G.add(g); D.lw[w] = g; }
    // his two hands on the wheel he turns: the hands of touch.js round our wheel (its own picture stays away)
    D.touch = {}; D.hold = { a: null, b: null }; for (const w of WHO) { const t = G.FIG.thing('wheel', w); t.mesh.visible = false; G.add(t.mesh); D.touch[w] = t; }
    // goo and air: his feet, the two jellies
    { const goo = 0x8b45f0, pud = new THREE.SphereGeometry(1, 20, 10).scale(1, 0.16, 1), jel = new THREE.SphereGeometry(1, 22, 14).translate(0, 0.9, 0).scale(1.25, 0.6, 1.25), ring = new THREE.TorusGeometry(1.15, 0.08, 6, 30).rotateX(PI / 2); D.gooF = [0, 1].map((i) => { const m = new THREE.Mesh(pud, m3(goo)); m.scale.set(1.5, 1, 1.9); m.position.set(i ? 1.72 : -1.72, 0, 5.5); m.visible = false; m.userData.noCast = true; return G.add(m); });
      D.J = WHO.map((w) => { const x = SIDE[w] * P0.jelly.x, z = P0.jelly.z, a = new THREE.Mesh(pud, m3(goo)), b = new THREE.Mesh(jel, m3(goo)), r = new THREE.Mesh(ring, m3(0x2fd8d0, 'glow')); for (const o of [a, b, r]) { o.position.set(x, 0.02, z); o.visible = false; o.userData.noCast = true; G.add(o); } r.position.y = 0.3; return { x, z, a, b, r, state: 0, t: 9, busy: 0 }; }); D.aimR = new THREE.Mesh(ring, m3(0xffc24a, 'glow')); D.aimR.visible = false; D.aimR.userData.noCast = true; G.add(D.aimR);
      D.shot = Array.from({ length: 5 }, (_, i) => { const m = new THREE.Mesh(i < 2 ? new THREE.SphereGeometry(0.26, 10, 8) : new THREE.TorusGeometry(0.34, 0.07, 6, 18), i < 2 ? m3(goo) : m3(0xdff8ff, 'glow')); m.visible = false; m.userData.noCast = true; return G.add(m); }); }

    // ---------- what happens, on both devices in the same order
    G.on('step', ({ k }) => this.enter(G, k));
    G.on('bump', ({ w }) => { D.bumped[w] = G.T; D.knock[w]++; G.launch(w, 0.7, { x: 0, z: (STEPS[D.k] || {}).pillow && G.P[w].pos.z < -11.5 ? 1 : -4 }, 0);   /* (in the pillow fight nobody is driven away from the cushions) */ G.act(w, 'bump'); G.snd.play('boing'); G.lose(2, G.P[w]); G.say(w, ['Whoops!', 'Oh, my head!'][(D.bn8 = (D.bn8 || 0) + 1) % 2], 900); });
    G.on('toss', (c) => { const L = D.C.filter((x) => x.c === c.c && !(x.on && x.back)), q = L.find((x) => !x.on) || L.sort((x, y) => x.t0 - y.t0)[0]; if (!q) return; Object.assign(q, { on: true, i: c.i, x: c.x, z: c.z, t0: G.T, back: null, sent: false, down: false, from: null }); him.act('throw'); G.snd.play('whistle', 1, { vol: 0.5 }); });
    G.on('back', ({ w, i }) => { const q = D.C.find((x) => x.on && x.i === i); if (!q || q.back) return; q.back = { w, t: G.T, x: q.m.position.x, y: q.m.position.y, z: q.m.position.z }; G.act(w, 'toss'); G.snd.play('whistle', 3); });
    G.on('hit', ({ w, i, n = 1 }) => { /* (n = 2: for a small child who has thrown for 55 s, one counts for two) */ const q = D.C.find((x) => x.on && x.i === i); if (q) { q.on = false; q.back = null; q.m.visible = q.q.visible = false; } const ok = q && q.c === D.want[w]; G.fx.confetti(him.spot('throw'), 0.5, 10); if (!ok) D.miss[w]++; if (ok) { D.hitT[w] = G.T; D.hits[w] = Math.min(NEED, D.hits[w] + n); him.act('hit'); G.snd.play('slap'); G.points(15, { x: 0, y: 5, z: 2 }); G.big(`${D.hits.a + D.hits.b} / ${NEED * 2}`, '', 600); } else { G.snd.play('no'); him.act('no'); G.say(w, `Not ${HUES[q ? q.c : 0]}! Ask {${G.other(w)}}.`, 1600); } this.cards(G); });
    G.on('stamp', ({ s }) => { him.act('stamp', { side: s ? 'L' : 'R' }); G.after(0.66, () => { D.rings.push({ t0: G.T }); G.E.shakeA = Math.max(G.E.shakeA || 0, 0.7); G.snd.play('slap', 0, { rate: 0.45 }); }); });
    G.on('wheel', ({ f, l }) => { f.forEach((i, h) => { const r = D.wm[i]; if (!r) return; Object.assign(r, { on: true, t0: G.T, x: (h ? -1 : 1) * [3, 7, 11][l[h]], z: 0 }); }); G.snd.play('roll', 0, { vol: 0.4 }); });
    G.on('found', ({ w }) => { if (D.got[w]) return; D.got[w] = 1; G.snd.play('found', 1); G.points(40, G.P[w]); G.say(w, 'I have my wheel!', 1300); G.only(null, D.lw[w]); this.cards(G); });
    G.on('fix', ({ w }) => { if (D.got[w] === 2) return; D.got[w] = 2; const q = D.deck[w === 'a' ? 'h' : 'm']; D.lw[w].visible = false; q.w.visible = true; q.spin -= 2 * PI; G.snd.play('switch'); G.fx.confetti(V(q.x, q.y + 1.2, q.z), 0.5, 10); this.cards(G); });
    G.on('ask', (d) => { Object.assign(D, { ph: 'ask', t: { h: d.h, m: d.m }, h: d.h0, m: d.m0, tries: 0, tq: G.T }); him.set(real(d.h0, d.m0), d.m0, true); him.mood = 'ask'; G.snd.play('tock'); this.cards(G); });
    G.on('turn', ({ k, w }) => { if (D.ph !== 'ask') return; if (k === 'h') D.h = D.h % 12 + 1; else D.m = (D.m + 15) % 60; him.set(real(D.h, D.m), D.m); const q = D[TIMES[STEPS[D.k].time].at][k]; q.spin -= PI / 3; D.hold[w] = { k, q, t: G.T }; G.snd.play('tock', k === 'h' ? 1 : 3); });
    G.on('ring', ({ w }) => this.ring(G, w));
    G.on('foot', ({ i, x, z }) => { this.shoot(G, 'a', V(x, 0.4, z), () => { G.snd.play('splash'); if (i >= 0) { D.foot[i] = him.glued[i] = true; D.gooF[i].visible = true; G.points(30, { x, y: 1, z }); G.big(`${D.foot.filter(Boolean).length} / 2`, 'feet', 700); } else G.say('a', 'Too early! Wait for his foot.', 1300); this.cards(G); }); });
    G.on('puff', ({ j, s }) => { const J = D.J[j]; if (J.state !== s) return; J.busy = G.T + 0.9; this.shoot(G, s ? 'b' : 'a', V(J.x, 0.4, J.z), () => { J.state = s + 1; J.t = 0; J.busy = 0; G.snd.play(s ? 'boing' : 'splash'); G.points(10, { x: J.x, y: 1, z: J.z }); this.cards(G); }); });
    G.on('boing', ({ j }) => { D.J[j].t = 0; G.snd.play('boing'); });
    G.on('fire', ({ w, n }) => { const f = D.fires[n] = D.fires[n] || {}; if (f[w]) return; f[w] = 1; const two = f.a && f.b; G.points(two ? 20 : 10, G.P[w]); this.rocket(G, w, n, two); });
    G.on('done', () => { if (D.over) return; D.over = true; for (const w of WHO) G.tell(w, null); G.points(200, { x: 0, y: 6, z: 0 }); G.wide(null); G.win(); });

    // ---------- the lost Bips, the side contest, the arrows
    const B = D.bips = makeBips({ scene: G.root, W: G.W, low: G.E.low });
    const bipOK = () => D.k <= K0.gate || D.k === K0.pillow || D.k === K0.hop || D.k === K0.tickle || D.k === K0.jelly;   /* (never while the book is folded: the friend could not come) */
    D.lost = makeLost(G, { places: P0.bips, words: ['key', 'cup', 'book', 'shoe', 'ball', 'lamp', 'umbrella'], points: [40, 20], secs: 5, van: P0.van, K: D.K2, when: () => G.T > 4 && !this.moving(G) && !D.over && !D.up && bipOK(), off: () => !bipOK(), bip: (i) => B.figure({ size: 2, color: [0xff8f33, 0x2f9bf0, 0xff78b4, 0x47c46a, 0x8f6bff][i], top: ['lamp', 'cap', 'propeller', 'phones', 'spoon'][i], act: 'wait' }) });
    for (const q of D.lost.list) if (q.p.z > P0.z0) { const s = q.p.x < 0 ? -1 : 1; for (const o of [q.root, ...q.plates.flatMap((p) => [p.m, p.S])]) half(o, s); if (q.ask.parent === G.root) half(q.ask, s); }
    this.duel(G); D.guide = makeGuide(G, { area: () => 'r', links: {}, goal: (w) => { const g = this.goal(G, w); return g && { stop: 1.4, ...g, in: 'r' }; } });
    D.film = makeFilms(G, D); G.film(D.film.end); D.K.done(); D.K2.done(); G.add(D.K.root); G.add(D.K2.root); G.fold(F); F.calm(D.sky);
  },
  // the side contest on the platform: golden nuts pop up everywhere
  duel(G) {
    const D = G.data, L = Array.from({ length: 80 }, () => ({ x: G.rnd(-5.6, 5.6), z: G.rnd(-39.6, -33.2) })).filter((p) => Math.hypot(p.x - P0.bell.x, p.z - P0.bell.z) > 1.4), M = [0, 1, 2].map((k) => { const g = new THREE.Group(), m = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.17, 8, 6), FUTURE.material('colour', { color: [0xffd21c, 0xff8a1e, 0x47c46a][k] })); m.position.y = 0.5; g.add(m); g.visible = false; G.add(g); return { g, on: false, i: -1, x: 0, z: 0, from: 0 }; });
    const seat = (c, k, n, at = G.T) => { const p = L[(n * 3 + k) % L.length]; Object.assign(c, { i: n, x: p.x, z: p.z, on: true, from: at }); c.g.position.set(p.x, 0, p.z); };
    D.duel = plainLight(G, () => G.duel({ ...P0.bell, name: 'CATCH THE NUTS', how: 'Run and touch them. Who is faster?', look: [0, -36], secs: 20, start: () => M.forEach((c, k) => seat(c, k, 0)), end: () => { for (const c of M) { c.on = false; c.g.visible = false; } }, update: (d) => M.forEach((c, k) => { if (c.on && G.T > c.from + 0.15) for (const w of d.near(c.x, c.z)) if (Math.hypot(G.P[w].pos.x - c.x, G.P[w].pos.z - c.z) < 1.1) d.touch(`${k}:${c.i}`, w, 'box', { k, i: c.i }); }) }));
    D.duel.got.box = ({ w, k, i, at }) => { const c = M[k]; if (c.i !== i || !D.duel.on) return; G.fx.confetti(V(c.x, 0.8, c.z), 0.4, 8); G.snd.play('star', 1); D.duel.add(w, 1); seat(c, k, i + 1, at); }; D.catch = M; },

  start(G) { const film = G.data.film.first(); G.HUD.powers(null); G.speed('a', 1.3); G.speed('b', 1.3); this.enter(G, 0); if (!film) G.big('THE GRUMPY CLOCKWORK', 'Time runs the wrong way round!', 1900); },
  moving: (G) => G.T - G.data.upT < SECS + 0.1,
  still(G) { if (G.mode === 'solo' && G.data.on.b) { G.data.on.b = false; G.pose('b', ''); } },
  // the book folds or lies flat: both stand still until it is done
  fold(G, k) { const D = G.data; if (D.up === k) return; D.up = k; D.upT = G.T; D.F.to(k, SECS); for (const w of WHO) { G.freeze(w, true); G.tell(w, null); } G.snd.play('roll'); for (const [t, r] of [[0.05, 0.5], [0.8, 0.62], [1.6, 0.74]]) G.after(t, () => G.snd.play('tock', 0, { rate: r, vol: 0.9 })); G.after(SECS, () => { for (const w of WHO) G.freeze(w, false); G.snd.play('slap'); this.cards(G); }); },
  // goo or air flies to a place, then f
  shoot(G, w, to, f) { const D = G.data, p = G.P[w].pos, s = { w, to, from: V(p.x, p.y + 1.1, p.z), t0: G.T, secs: cl(p.distanceTo(to) / 24, 0.18, 0.8) }; D.shots.push(s); if (G.FIG[w].fire) G.FIG[w].fire(1); G.snd.play(w === 'a' ? 'pop' : 'whistle', 2); G.after(s.secs, f); },
  rocket(G, w, n, two) { const D = G.data, x = two ? SIDE[w] * 5 : SIDE[w] * (9 + (n * 3.7) % 7), at = V(x, two ? 24 : 15 + (n * 2.3) % 6, 20), C = [0xffc24a, 0xff6fb0, 0x5ad1ff, 0x7be36a, 0xff8a1e, 0xb18cff]; G.snd.play('whistle', 2, { vol: 0.5 }); const r = D.fw.fire(V(x * 0.8 + SIDE[w], 0, 17), at, { color: w === 'a' ? 0xff5a4a : 0x4f9bff, color2: C[n % 6], size: two ? 10 : 6, kind: two ? ['star', 'ring', 'ball', 'willow'][n % 4] : 'ball', rise: 0.55 }); G.after(r, () => { G.snd.play('pop', 1, { rate: two ? 0.45 : 0.6 }); if (two && G.sfx.cheer) G.sfx.cheer(); }); },
  // a right time: three rockets behind him
  salute(G, n) { const D = G.data; if (D.up) return; [-1, 1, 0].slice(0, n).forEach((s, i) => G.after(i * 0.28, () => { const r = D.fw.fire(V(s * 8, 0, 18), V(s * 12, 19 + (s ? 0 : 5), 20), { color: [0xff5a4a, 0x4f9bff, 0xffd86a][i], color2: 0xffffff, size: 7, kind: i === 2 ? 'star' : 'ball', rise: 0.6 }); G.after(r, () => G.snd.play('pop', 1, { rate: 0.6 })); })); },

  // a new step: on both devices
  enter(G, k) {
    const D = G.data, S = STEPS[k], him = D.him, R4 = () => Math.floor(G.rnd(0, 3.999)), R3 = () => 1 + Math.floor(G.rnd(0, 2.999)); if (!S || D.k >= k) return; D.k = k; D.t0 = G.T; D.ph = ''; for (const w of WHO) { D.aid[w] = false; D.miss[w] = D.knock[w] = 0; D.hitT[w] = G.T; } this.still(G);
    if (S.words === 0) D.gate.T.asked = false;
    if (S.wake) { him.mood = 'sleepy'; for (const w of WHO) if (!G.P[w].far) G.pull(w, { x: SIDE[w] * 1.3, y: 0.05, z: -6.4 }, { speed: 11 }); G.after(0.5, () => him.act('stamp')); G.after(1.2, () => { G.E.shakeA = 0.9; G.snd.play('slap', 0, { rate: 0.4 }); him.mood = 'scary'; him.rate = 9; him.bow = 1; D.light.dim(1); G.big('WHO IS THERE?', '', 2000); G.snd.play('horn', 0, { rate: 0.5 }); for (const w of WHO) G.act(w, 'bump'); }); G.after(5.1, () => { him.mood = 'silly'; him.bow = 0; D.light.dim(0); G.big('HIC!', '', 900); G.snd.play('boing'); }); G.after(6.9, () => { him.mood = 'grumpy'; him.rate = 6; }); D.film.look('wake'); }
    if (S.pillow) { const n = R4(); D.want = { a: n, b: (n + R3()) % 4 }; D.nx = G.T + 1; D.sx = G.T + 5; him.mood = 'grumpy'; G.big('PILLOW FIGHT!', 'Throw them back!', 1500); }
    if (S.float) { for (const c of D.C) if (c.on) { c.on = false; c.m.visible = c.q.visible = false; } him.mood = 'dizzy'; G.big('TICK …', '', 1400); G.snd.play('tock'); const n = R4(); D.spot = { a: n, b: (n + R3()) % 4 }; for (const [w, q] of [['a', D.deck.h], ['b', D.deck.m]]) { q.w.visible = false; const g = D.lw[w]; g.visible = true; G.only(G.other(w), g); D.got[w] = 0; } G.after(1.5, () => { G.big('NO TOCK!', 'Time stands still. Swim!', 1700); for (const w of WHO) G.pose(w, 'float'); D.lift = true; D.lt = G.T; }); }
    if (S.time != null) { const q = TIMES[S.time]; if (S.time === 0) { D.lift = false; for (const w of WHO) { G.P[w].lift = 0; G.pose(w, ''); } G.big('TOCK!', '', 1000); G.snd.play('tock'); } him.mood = S.time < 2 ? 'grumpy' : 'ask'; if (q.at === 'deck') this.onDeck(G); }
    if (S.shake) { G.after(3.2, () => D.light.to('violet', 2.6)); him.mood = 'silly'; him.laugh = 0.7; G.big('HM?', 'He is puzzled!', 1300); for (const w of WHO) { G.freeze(w, true); G.after(0.9, () => { G.freeze(w, false); if (!G.P[w].far) G.pull(w, { x: SIDE[w] * 6, y: 0.3, z: -24.2 }, { speed: 17 }); }); } G.after(1.2, () => { him.laugh = 0; him.act('stamp'); }); G.after(3.2, () => { this.fold(G, 1); G.big('WHOA!', 'The book folds up!', 1500); }); }
    if (S.roll) { him.mood = 'dizzy'; D.nx = G.T + 0.6; }
    if (S.roll) for (const f of D.fence) f.to = 1; if (D.k > K0.box) for (const f of D.fence) f.to = 0;
    if (S.flat) { him.mood = 'happy'; G.after(0.6, () => { this.fold(G, 0); D.light.to('morning', 2.8); G.big('HA HA!', 'Now he giggles!', 1500); }); }
    if (S.hop) { him.mood = 'silly'; him.hop = 1; G.HUD.powers(POW); if (G.FIG.a.gadget) { G.FIG.a.gadget('goo'); G.FIG.b.gadget('fan'); } G.big('GOO AND FAN', 'new powers!', 1500); }
    if (S.words === 2) { him.hop = 0; him.mood = 'silly'; }
    if (S.tickle) D.tick = 0;
    if (S.jelly) { him.laugh = 0; him.mood = 'happy'; for (const j of D.J) j.state = 0; }
    if (S.time === 4) { G.HUD.powers(null); for (const w of WHO) { D.on[w] = false; G.pose(w, ''); if (G.FIG[w].gadget) G.FIG[w].gadget(null); } }
    if (S.bells) this.bells(G);
    this.cards(G);
  },
  // both on the wheel round his waist (whoever is not there is pulled there)
  onDeck(G) { for (const w of WHO) { const p = G.P[w]; if (!p.far && !p.pull && !(p.pos.y > 3.9 && Math.hypot(p.pos.x, p.pos.z - 6) < 4.4 && p.pos.z < 4.4)) G.pull(w, { x: SIDE[w] * P0.deck.wheel, y: P0.deck.y + 0.3, z: P0.deck.stand }, { speed: 12 }); } },

  // ---------- the clock
  newTime(G, n) { const D = G.data, R = (x) => Math.floor(Math.random() * x), q = TIMES[n]; let m = q.m[R(q.m.length)], h; if (n === 1 && D.t) m = D.t.m ? 0 : 30; do h = q.h || 1 + R(12); while (!q.h && D.t && h === says(D.t.h, D.t.m)); let m0; do m0 = R(4) * 15; while (m0 === m); G.emit('ask', { h: real(h, m), m, h0: (h + 9 - R(3)) % 12 + 1, m0 }); },
  may(n, w, k) { const q = TIMES[n]; return q.how === 'read' ? (k === 'bell' ? w === q.r : w !== q.r) : k === 'bell' ? q.how === 'half' : k === (w === 'a' ? 'h' : 'm'); },
  // which of them he stands at: 'h', 'm' or 'bell'
  at_(G, w) { const D = G.data, S = STEPS[D.k] || {}; if (S.time == null || D.ph !== 'ask') return null; const T = D[TIMES[S.time].at], p = G.P[w].pos; if (Math.abs(p.y - T.y) > 0.9) return null; let b = null, best = 1.7; for (const k of ['h', 'm']) { const d = Math.hypot(p.x - T[k].x, p.z - T[k].z + 0.8); if (d < best) { best = d; b = k; } } for (const q of T.bells) { const d = Math.hypot(p.x - q.x, p.z - q.z + 0.3); if (d < best) { best = d; b = 'bell'; } } return b; },
  use(G, w) { const D = G.data, S = STEPS[D.k] || {}, k = this.at_(G, w); if (!k) return false; const o = G.other(w); if (!this.may(S.time, w, k)) { G.say(w, TIMES[S.time].how === 'read' ? (k === 'bell' ? `{${o}} rings the bell!` : `You know the time. {${o}} turns the hands!`) : k === 'bell' ? 'No bell now: both turn!' : `This is the wheel of {${o}}!`, 1500); return true; } if (k === 'bell') G.emit('ring', { w }); else G.emit('turn', { k, w }); return true; },
  ring(G) {
    const D = G.data, S = STEPS[D.k]; if (D.ph !== 'ask' || S.time == null) return; const n = S.time, T = D[TIMES[n].at], him = D.him; for (const b of T.bells) b.t = 0; G.snd.play('bell'); him.act('ring');
    if (D.h === says(D.t.h, D.t.m) && D.m === D.t.m) { D.ph = 'right'; D.rt = G.T; G.points((D.tries ? 40 : 70) + (D.tries ? 0 : Math.round(30 * cl((50 - (G.T - D.tq)) / 40))), { x: 0, y: 9, z: 3 }); him.act('yes'); him.mood = n < 2 ? 'silly' : 'happy'; D.skyT = G.T; G.snd.play('win'); if (G.sfx.cheer) G.sfx.cheer(); G.big(timeText(D.t.h, D.t.m).toUpperCase() + '!', n === 5 ? '' : 'Right!', 1500); G.fx.confetti(V(0, 9, 2), 1.2, 26); this.salute(G, 3); }
    else { D.tries++; him.act('no'); G.lose(5, { x: 0, y: 9, z: 3 }); G.snd.play('no'); G.say('ab', `No, that is ${timeText(real(D.h, D.m), D.m)}.`, 2000); } this.cards(G); },
  // the twelve bells: one wide picture, everybody dances
  bells(G) { const D = G.data, him = D.him; him.mood = 'happy'; D.light.to('feast', 1.8); D.bt = G.T + 1.6; for (const w of WHO) { G.tell(w, null); if (!G.P[w].far) G.pull(w, { x: SIDE[w] * 1.7, y: 0.3, z: -6 }, { speed: 13 }); } D.film.bells(D.bt); G.say('ab', 'Jump on every strike!', 2600); },

  // who has what to read
  cards(G) {
    const D = G.data, S = STEPS[D.k] || {}, both = (h, tag = '') => { for (const w of WHO) G.tell(w, h, { tag }); }; for (const w of WHO) G.card(w, 'more', null); if (D.over) { for (const w of WHO) G.tell(w, null); return; }
    if (S.way) both('Go over the loose wheels to the gate!', 'SHH, HE IS SLEEPING');
    else if (S.pillow) for (const w of WHO) { const o = G.other(w); if (D.hits[o] < NEED) { G.tell(w, `Throw back the <b>${HUES[D.want[o]]}</b> cushions!`, { tag: `TELL ${NAME[o]}` }); if (D.hits[w] < NEED) G.card(w, 'more', D.aid[w] ? 'Yours has a <b>golden ring</b>: <b>GRAB</b>' : `Your colour? Ask {${o}}, then <b>GRAB</b>`); } else G.tell(w, D.hits[w] >= NEED ? 'Good! Watch out!' : D.aid[w] ? 'Take the cushion with the <b>golden ring</b>: <b>GRAB</b>' : 'Go to a cushion: <b>GRAB</b>', { tag: D.hits[w] < NEED ? `ASK ${NAME[o]}: WHICH COLOUR?` : '' }); }
    else if (S.float) for (const w of WHO) { const o = G.other(w); if (D.got[o] === 0) { G.tell(w, `Your wheel is <b>${LOST[D.spot[o]].say}</b>!`, { tag: `TELL ${NAME[o]}` }); G.card(w, 'more', D.got[w] === 2 ? '' || null : D.got[w] ? 'Bring your wheel to his golden ring!' : `Where is yours? Ask {${o}}! Up: <b>JUMP</b>`); } else G.tell(w, D.got[w] === 2 ? `Good! Help {${o}}!` : D.got[w] ? 'Put your wheel on his big golden ring!' : `Ask {${o}}: “Where is my wheel?”`, { tag: D.got[w] === 1 ? 'BRING IT BACK' : D.got[w] ? '' : 'UP: HOLD JUMP' }); }
    else if (S.time != null) { if (D.ph !== 'ask') { both(S.time === 2 && !D.ph ? 'Go to the wheels!' : null, 'THE FENCE IS OPEN'); return; } const q = TIMES[S.time], s = timeText(D.t.h, D.t.m), help = D.tries ? ` ${clockPic(D.t.h, D.t.m, { s: 58 })}` : '';
      if (q.how === 'read') { const r = q.r, o = G.other(r); G.tell(r, `It's <b>${s}</b>.${help}`, { tag: `READ IT TO ${NAME[o]}. ALL RIGHT? RING THE BELL!` }); G.tell(o, `Turn the ${SHORT} and the ${LONG}.`, { tag: `ASK ${NAME[r]}: WHAT TIME IS IT?` }); }
      else if (q.how === 'half') { const i = s.lastIndexOf(' '); G.tell('a', `<b>${s.slice(0, i)}</b> …${help}`, { tag: 'TELL {B} YOUR HALF. TURN THE SHORT HAND!' }); G.tell('b', `… <b>${s.slice(i + 1)}</b>${help}`, { tag: 'TELL {A} YOUR HALF. TURN THE LONG HAND!' }); }
      else { G.tell('a', `Turn the ${SHORT} up to the <b>twelve</b>!`, { tag: "TWELVE O'CLOCK, BOTH TOGETHER" }); G.tell('b', `Turn the ${LONG} up to the <b>twelve</b>!`, { tag: "TWELVE O'CLOCK, BOTH TOGETHER" }); } }
    else if (S.roll) { if (!this.moving(G)) both('Run up to the golden fence!', 'WATCH OUT, WHEELS!'); }
    else if (S.hop) { G.tell('a', 'Is his foot on the floor? <b>GOO!</b>', { tag: 'GLUE BOTH FEET' }); G.tell('b', 'Look at his feet and call: <b>“Now!”</b>', { tag: 'HELP {A}' }); }
    else if (S.tickle) { G.tell('b', 'Go near and hold <b>FAN</b>: tickle him!', { tag: 'HE IS TICKLISH' }); G.tell('a', 'Tell {b}: <b>“More! More!”</b>', { tag: 'HE IS TICKLISH' }); }
    else if (S.jelly) { const g = D.J.some((j) => !j.state), f = D.J.some((j) => j.state < 2); G.tell('a', g ? 'Shoot at the two rings: <b>GOO</b>' : 'Jump on the jelly!', { tag: 'UP TO HIS FACE' }); G.tell('b', f ? 'Blow air into the goo: <b>FAN</b>' : 'Jump on the jelly!', { tag: 'UP TO HIS FACE' }); }
    else both(null); },

  // where he should go now
  goal(G, w) {
    const D = G.data, S = STEPS[D.k], p = G.P[w].pos, s = SIDE[w]; if (!S || D.over || D.duel.on || this.moving(G)) return null;
    if (S.way) return { x: s * 2, z: -37 }; if (S.pillow) return p.z < -18 ? { x: s * 4, z: -12 } : null;
    if (S.words === 0) return D.gate.T.open ? { x: s * 2, z: -12 } : null; if (S.wake) return null;
    if (S.time === 2 && !D.ph) return { x: s * P0.page.x, z: P0.page.z - 1, stop: 1.8 };
    if (S.time != null && D.ph === 'ask') { const q = TIMES[S.time], T = D[q.at], k = q.how === 'read' ? (w === q.r ? 'bell' : null) : w === 'a' ? 'h' : 'm'; if (!k || q.at === 'deck') return null; const t = k === 'bell' ? T.bells[0] : T[k]; return { x: t.x, z: t.z - 0.8, stop: 1.8 }; }
    if (S.roll) return { x: s * 7, z: P0.box - 3 }; if (S.hop || S.tickle) return p.z < -9 ? { x: s * 3, z: -6 } : null;
    if (S.jelly) { const j = D.J[w === 'a' ? 0 : 1]; return j.state === 2 ? { x: j.x, z: j.z, stop: 0.6 } : null; } return null; },

  // whoever turns a wheel keeps it in both hands until he walks away
  hands(G, dt) { const D = G.data; for (const w of WHO) { const h = D.hold[w], p = G.P[w], t = D.touch[w]; if (!h) continue; const st = p.far ? 0 : Math.hypot(p.want.x, p.want.z), d = ((G.FIG[w].F || {}).hands || w) === 'a' ? 0.24 : 0.54, x = h.q.x, z = h.q.z - d, off = Math.hypot(p.pos.x - x, p.pos.z - z); if (p.out || p.pull || D.ph !== 'ask' && G.T - h.t > 0.9 || G.T - h.t > 0.35 && st > 0.3 || off > 2 || G.T - h.t > 9) { D.hold[w] = null; G.FIG[w].both(null); continue; } t.mesh.position.set(x, h.q.y + 0.8, h.q.z); t.mesh.rotation.y = 0; t.set(h.q.a); G.FIG[w].both(t); if (!p.far && p.ground) { const e = 1 - Math.exp(-14 * dt); p.pos.x += (x - p.pos.x) * e; p.pos.z += (z - p.pos.z) * e; } } },

  // a jelly throws him up: he flies to the place by himself (planet 6)
  fly(G, w, high, to) { const p = G.P[w], q = to(), g = G.MOVE.g, secs = Math.sqrt(2 * high / g) + Math.sqrt(2 * Math.max(0.2, high - (q.y - p.pos.y)) / (g * 1.3)); G.launch(w, high, { x: (q.x - p.pos.x) / secs, z: (q.z - p.pos.z) / secs }, 0); G.data.fl[w] = { to, t: G.T, secs }; },
  glide(G, w) { const D = G.data, p = G.P[w], f = D.fl[w]; if (!f) return; const t = G.T - f.t, r = Math.max(0.12, f.secs - t); if (p.out || p.pull || t > 0.25 && p.ground || t > f.secs + 0.8) { D.fl[w] = null; return; } const q = f.to(), vx = (q.x - p.pos.x) / r, vz = (q.z - p.pos.z) / r, v = Math.hypot(vx, vz), m = v > 11 ? 11 / v : 1; p.vel.x = vx * m; p.vel.z = vz * m; },

  // ---------- his hands and his tool
  target(G) { const D = G.data, S = STEPS[D.k] || {}, p = G.P.a.pos; if (!S.hop) return null; const u = D.him.feet(G.T); let b = null; for (const i of [0, 1]) if (!D.foot[i]) { const q = D.gooF[i].position; if (!b || u[i] < u[b.i]) b = { i, x: q.x, z: q.z, up: u[i] > 0.12 }; } return b && Math.hypot(b.x - p.x, b.z - p.z) < 19 ? b : null; },
  pool(G, w) { const D = G.data, p = G.P[w].pos; if (!(STEPS[D.k] || {}).jelly) return -1; let b = -1, best = 17; D.J.forEach((j, i) => { if (j.state !== (w === 'a' ? 0 : 1) || j.busy > G.T) return; const d = Math.hypot(j.x - p.x, j.z - p.z); if (d < best) { best = d; b = i; } }); return b; },
  tickles(G) { const p = G.P.b.pos; return !!(STEPS[G.data.k] || {}).tickle && Math.hypot(p.x, p.z - 6) < 14; },
  power(G, w, on) {
    const D = G.data, S = STEPS[D.k] || {}; if (D.k < K0.hop || D.k > K0.jelly) return; const blow = w === 'b' && S.tickle; if (G.mode === 'solo' && blow) { if (on) D.on.b = !D.on.b; } else D.on[w] = on; G.pose(w, D.on[w] ? 'hold' : ''); if (!on || !G.mine(w) || G.T < D.next[w]) return;
    if (w === 'a' && S.hop) { const t = this.target(G); if (t) { D.next.a = G.T + 0.8; G.emit('foot', { i: t.up ? -1 : t.i, x: t.x, z: t.z }); return; } } const i = this.pool(G, w); if (i >= 0) { D.next[w] = G.T + 0.4; G.emit('puff', { j: i, s: w === 'a' ? 0 : 1 }); return; } if (!blow && G.sfx.click) G.sfx.click(); },
  cushion(G, w) { const D = G.data; if (!(STEPS[D.k] || {}).pillow) return null; const p = G.P[w].pos; let b = null, best = 2; for (const c of D.C) if (c.on && c.down && !c.back) { const d = Math.hypot(c.x - p.x, c.z - p.z); if (d < best) { best = d; b = c; } } return b; },
  grab(G, w) { const D = G.data, S = STEPS[D.k]; if (!S || D.over) return false; if (S.words > 0 && D.words[S.words].grab(w)) return true; if (this.use(G, w)) return true; const c = this.cushion(G, w); if (c) { if (G.T > D.next[w]) { D.next[w] = G.T + 0.4; G.emit('back', { w, i: c.i }); } return true; } return !!(S.float || S.bells); },

  update(G, dt) {
    const D = G.data, T = G.T, P = G.P, S = STEPS[D.k], him = D.him; if (!S) return; const mov = this.moving(G), bump = (w) => { if (T - D.bumped[w] < 1.6 || P[w].out) return; D.bumped[w] = T; G.emit('bump', { w }); }, deck = S.time != null && TIMES[S.time].at === 'deck';
    // cushions in the air and on the floor
    for (const c of D.C) { if (!c.on) continue; const t = T - c.t0; if (c.back) { if (G.host && T - c.back.t > 0.7 && !c.sent) { c.sent = true; G.emit('hit', { w: c.back.w, i: c.i, n: D.aid[c.back.w] && T - D.t0 > 55 ? 2 : 1 }); } continue; } c.sent = false; if (!c.down && t > FLY) { c.down = true; G.snd.play('drop', 0, { vol: 0.5 }); for (const w of WHO) if (G.mine(w) && !P[w].far && P[w].pos.y < 1.1 && Math.hypot(P[w].pos.x - c.x, P[w].pos.z - c.z) < 1.05) bump(w); } if (t > 11) { c.on = false; c.m.visible = c.q.visible = false; } }
    // whoever has a hard time gets help: the right cushions fall near him and have a golden ring, he stops stamping; fewer wheels on his page
    for (const w of WHO) if (!D.aid[w] && (S.pillow ? D.hits[w] < NEED && (D.miss[w] > 1 || D.knock[w] > 2 || T - D.hitT[w] > 22) : S.roll && D.knock[w] > 2)) { D.aid[w] = true; if (S.pillow) this.cards(G); }
    // the ring of his stamp runs over the floor: jump
    D.rings = D.rings.filter((r) => { const R = 3 + (T - r.t0) * RING; for (const w of WHO) { if (!G.mine(w) || P[w].far || !P[w].ground || P[w].pos.y > 1) continue; if (Math.abs(Math.hypot(P[w].pos.x, P[w].pos.z - 6) - R) < 0.38) bump(w); } return R < 42; });
    // wheels roll down the pages
    for (const r of D.wm) { if (!r.on) continue; r.z = 0 - (T - r.t0) * 6.4; if (r.z < -27 || D.k > K0.roll) { r.on = false; continue; } for (const w of WHO) if (G.mine(w) && !P[w].far && P[w].pos.y < 1 && Math.hypot(P[w].pos.x - r.x, P[w].pos.z - r.z) < 0.95) bump(w); }
    for (const w of WHO) { const p = P[w], c = this.cushion(G, w), k = this.at_(G, w), tg = w === 'a' ? this.target(G) : null, W = S.words > 0 ? D.words[S.words] : null, q = W && W.state === 'ask' && W.reader !== w && W.near(w) >= 0, pow = w === 'a' ? !!tg && !tg.up || this.pool(G, 'a') >= 0 : this.tickles(G) || this.pool(G, 'b') >= 0, h = (pow ? 'p' : '') + (c || k && this.may(S.time, w, k) || q ? 'g' : ''); if (h !== D.hot[w]) { D.hot[w] = h; G.hot(w, 'power', h.includes('p')); G.hot(w, 'grab', h.includes('g')); }
      if (!G.mine(w) || p.far) continue; this.glide(G, w); if (p.out) continue;
      // no weight: up while he holds JUMP. They stay round him
      if (S.float && D.lift) { const y = p.pos.y; p.lift = { up: y < 17.5 ? 4.4 : 0, down: y > 0.6 && (G.mode !== 'solo' || G.moves(w)) ? 2.4 : 0 }; if (T - D.lt < 1.1) p.lift = { up: 3, down: -3 }; if ((p.hold || T - D.lt < 1.1) && p.ground) { p.ground = false; p.on = null; p.vel.y = 1; } const dx = p.pos.x, dz = p.pos.z - 6, d = Math.hypot(dx, dz) || 1, M = 12.4; if (p.hold && y > 1.6 && y < 4.5 && d < 4.9) { p.pos.x += dx / d * dt * 4; p.pos.z += dz / d * dt * 4; } /* (under the wheel of his waist: out from under it) */ if (d > M && !p.pull) { const e = Math.max(M, d - dt * 9); p.pos.x = dx / d * e; p.pos.z = 6 + dz / d * e; } if (p.pos.y < 0.2) p.pos.y = 0.2;
        if (!D.got[w] && T - D.lt > 1.1 && T > D.next[w]) { const q = this.lostAt(D, w, T); if (Math.hypot(q[0] - p.pos.x, q[1] - p.pos.y - 0.8, q[2] - p.pos.z) < 2.1) { D.next[w] = T + 0.8; G.emit('found', { w }); } } else if (D.got[w] === 1 && T > D.next[w]) { const q = D.deck[w === 'a' ? 'h' : 'm']; if (Math.hypot(q.x - p.pos.x, q.y - p.pos.y, q.z - 0.8 - p.pos.z) < 2.2) { D.next[w] = T + 0.8; G.emit('fix', { w }); } } }
      // on his waist nobody falls down
      if (deck && !p.pull && !D.fl[w]) { if (p.pos.y > 4) { const dx = p.pos.x, dz = p.pos.z - 6, d = Math.hypot(dx, dz); if (d > P0.deck.r) { p.pos.x = dx / d * P0.deck.r; p.pos.z = 6 + dz / d * P0.deck.r; } if (p.pos.z > 4.1) p.pos.z = 4.1; } else if (p.ground && T - D.t0 > 1.5) this.onDeck(G); }
      // the jelly
      if (S.jelly && T - D.jt[w] > 0.6 && p.vel.y <= 0.6 && p.pos.y < 1.2) D.J.forEach((j, i) => { if (j.state === 2 && j.t > 0.3 && Math.hypot(j.x - p.pos.x, j.z - p.pos.z) < 1.25) { D.jt[w] = T; this.fly(G, w, 7.4, () => V(SIDE[w] * P0.deck.wheel, P0.deck.y, P0.deck.stand)); G.emit('boing', { j: i }); } });
      // a jump on a strike of the bells (everybody stays in the picture)
      if (S.bells && !p.pull) { p.pos.x = cl(p.pos.x, -3.4, 3.4); p.pos.z = cl(p.pos.z, -7.6, -3.6); }
      if (S.bells && D.bt) { const n = Math.round(T - D.bt) + 1; if (n >= 1 && n <= 12 && !p.ground && p.vel.y > 2 && !p.pull && Math.abs(T - D.bt + 1 - n) < 0.42 && D.fired !== w + n && !(D.fires[n] || {})[w]) { D.fired = w + n; G.emit('fire', { w, n }); const o = G.other(w); if (G.mode === 'solo' && P[o].ground && !(D.fires[n] || {})[o]) G.launch(o, 1.1, { x: 0, z: 0 }, 0); } } }
    // the fences
    for (const f of D.fence) { f.up += cl(f.to - f.up, -dt / 0.8, dt / 0.8); f.m.position.y = -3 + 3 * sm(f.up); f.m.visible = f.up > 0.01; const on = f.up > 0.3; if (on !== !!f.on) { f.on = on; G.W.place(f.b.solid, f.b.solid.x, on ? 0 : -9, f.b.solid.z, 0); } }
    // the book is folded: everybody on his own page
    if (D.up) for (const w of WHO) { const p = P[w]; if (!p.far && !p.pull && p.pos.x * SIDE[w] < 1) p.pos.x = SIDE[w]; }
    // the tickling
    if (S.tickle) { D.blow = D.on.b && this.tickles(G); him.laugh = cl(him.laugh + dt * (D.blow ? 0.7 : -0.5)); D.tick = Math.max(0, D.tick + dt * (D.blow ? 1 : -0.3)); } else D.blow = false;
    if (S.bells) { him.dance = cl(him.dance + dt); const n = Math.floor(T - D.bt) + 1; if (n >= 1 && n <= 12 && n !== D.bn) { D.bn = n; him.act('ring'); G.snd.play('bell'); G.big(NUM[n - 1], '', 780); D.film.strike(n); } }
    D.lost.tick(dt); if (S.words === 0 && D.gate.T.state === 'idle') D.gate.T.asked = !!(D.lost.at && !D.lost.at.away) && !WHO.some((w) => P[w].pos.z > P0.gate - 4.4); /* (the gate waits while a lost Bip asks, until somebody stands right in front of it) */ if (!G.host) return;
    // ---------- only the host
    const go = (ok) => { if (ok && T - D.sent > 0.8 && T - D.t0 > 0.3) { D.sent = T; G.emit('step', { k: D.k + 1 }); } }, t = T - D.t0, all = (f) => WHO.every((w) => f(P[w].pos, P[w]));
    if (S.pillow) { if (T > D.nx) { D.ci = (D.ci || 0) + 1; const w = WHO[D.ci % 2], p = P[w].pos, lie = D.C.some((c) => c.on && !c.back && c.c === D.want[w]), aid = D.aid[w] && D.hits[w] < NEED, c = D.hits[w] < NEED && (!lie || Math.random() < (aid ? (T - D.t0 > 55 ? 1 : 0.5) : 0.3)) ? D.want[w] : Math.floor(Math.random() * 4), sp = aid ? 4 : 5; let x = 0, z = 0, far = -1; /* (a free place: no cushion lies on another one) */ for (let i = 0; i < 9 && far < 2.3; i++) { const s = sp + i * 0.5, u = cl(p.x + (Math.random() - 0.5) * s, -12, 12), v = cl(p.z + (Math.random() - 0.4) * s, -15.5, -4), e = D.C.reduce((m, q) => (q.on && !q.back ? Math.min(m, Math.hypot(q.x - u, q.z - v)) : m), 9); if (e > far) { far = e; x = u; z = v; } } D.nx = T + 1.05; G.emit('toss', { i: D.ci, c, x: +x.toFixed(2), z: +z.toFixed(2) }); } if (T > D.sx && !D.aid.a && !D.aid.b) { D.sx = T + 7; G.emit('stamp', { s: D.ci % 2 }); } go(D.hits.a >= NEED && D.hits.b >= NEED); }
    if (S.roll && T > D.nx && !mov) { D.nx = T + 1.3; D.wn = (D.wn || 0) + 1; G.emit('wheel', { f: [0, 1].map((h) => (D.aid[WHO[h]] && D.wn % 3 ? -1 : D.wm.findIndex((r, i) => !r.on && (i < 5) === (h === 0)))), l: [0, 1].map(() => Math.floor(Math.random() * 3)) }); }
    if (S.time != null) { const n = S.time, q = TIMES[n], on = all((p) => (q.at === 'deck' ? p.y > 4 : p.z > P0.fence - 1)); if (!D.ph && (on && t > (n === 2 ? 0.8 : 1.2) || t > 14) && T - (D.as || -9) > 2) { D.as = T; this.newTime(G, n); } if (q.how === 'both' && D.ph === 'ask' && D.h === 12 && D.m === 0 && T - (D.rs || -9) > 1.5) { D.rs = T; G.emit('ring', { w: 'a' }); } go(D.ph === 'right' && T - D.rt > (n === 5 ? 0.9 : 1.5)); }
    if (S.way) go(all((p) => p.z > -40.6)); else if (S.words === 0) go(D.gate.T.open && all((p) => p.z > -14.5)); else if (S.wake) go(t > 7.3); else if (S.float) go(D.got.a === 2 && D.got.b === 2 && all((p) => Math.hypot(p.x, p.z - 6) < 6.5)); else if (S.shake) go(D.up === 1 && !mov && t > 4); else if (S.roll) go(all((p) => p.z > P0.box - 5) && t > 4);
    else if (S.words != null) go(D.words[S.words].open && T - D.words[S.words].end > 1.2); else if (S.flat) go(D.up === 0 && !mov && t > 3.4); else if (S.hop) go(D.foot[0] && D.foot[1] && t > 2); else if (S.tickle) go(D.tick > TICKLE); else if (S.jelly) go(all((p, q) => p.y > 4.2 && q.ground)); else if (S.bells) { if (T > D.bt + 12.4 && !D.over && T - (D.ds || -9) > 1) { D.ds = T; G.emit('done', {}); } }
  },
  lostAt: (D, w, T) => { const a = LOST[D.spot[w]].at; return [a[0] + 0.4 * Math.sin(T * 0.8), a[1] + 0.35 * Math.sin(T * 1.1), a[2] + 0.3 * Math.cos(T * 0.7)]; },

  draw(G, rdt) {
    const D = G.data, T = G.T, him = D.him, S = STEPS[D.k] || {}, cams = D.cams = window.TT.view().map((v) => v.cam); him.far(cams); /* two wrong times, or nobody finds it for a long while: the figures glow on his face */ { const on = S.time != null && D.ph === 'ask' && (D.tries > 1 || T - D.tq > 50); if (on && !him.hinted) { him.hint([says(D.t.h, D.t.m), D.t.m]); G.snd.play('glow'); G.say('ab', 'Look at his face!', 1700); } else if (!on && him.hinted) him.hint(null); him.glow(rdt, T); } him.update(rdt, T); D.light.update(rdt);
    for (const w of WHO) { const to = this.eye(G, w); if (to || D.eye[w]) G.look(w, to); D.eye[w] = !!to; } const k = D.F.k, v = G.view, v0 = D.view, d = S.time != null && TIMES[S.time].at === 'deck'; /* before him the lens is low and near: he towers over them */ D.near += cl((D.k > K0.gate || D.k === K0.gate && D.gate.T.open ? 1 : 0) - D.near, -rdt / 1.2, rdt / 1.2); const nr = sm(D.near), sw = S.float ? 1 : 0; v.dist = mix(d ? 12 : mix(v0.dist, sw ? 9 : 7, nr), S.time != null ? 12.6 : 8.6, k); v.high = mix(d ? 3.2 : mix(v0.high, sw ? 2.2 : 3, nr), S.time != null ? 3.6 : 3.1, k);
    // cushions, rings, wheels
    for (const c of D.C) { if (!c.on) continue; const t = T - c.t0, m = c.m, q = c.q; m.visible = true; if (c.back) { const u = cl((T - c.back.t) / 0.7), e = him.spot('throw'); m.position.set(mix(c.back.x, e.x, u), mix(c.back.y, e.y, u) + 2.6 * Math.sin(PI * u), mix(c.back.z, e.z, u)); m.rotation.x += rdt * 14; m.scale.setScalar(1); q.visible = false; continue; } if (t < FLY) { const u = t / FLY; if (!c.from) c.from = him.spot('throw'); const a = c.from; m.position.set(mix(a.x, c.x, u), mix(a.y, 0.28, u) + 5 * Math.sin(PI * u), mix(a.z, c.z, u)); m.rotation.x += rdt * 9; m.scale.setScalar(1); q.visible = true; q.position.set(c.x, 0.04, c.z); q.scale.setScalar(0.35 + 0.65 * u); } else { const u = cl((t - FLY) / 0.4), s = 1 + 0.35 * Math.sin(PI * u) * (1 - u), e = Math.max(0.001, 1 - sm((t - 10.4) / 0.6)); m.rotation.set(0, c.i, 0); m.position.set(c.x, 0, c.z); m.scale.set(s * e, e * (2 - s), s * e); q.visible = false; } }
    D.rm.forEach((m, i) => { const r = D.rings[i]; m.visible = !!r; if (r) { const R = 3 + (T - r.t0) * RING; m.position.set(0, 0.12, 6); m.scale.set(R, 2.4, R); } });
    for (const w of WHO) { const p = G.P[w].pos, m = D.aidR[w]; let b = null, best = 1e9; if (S.pillow && D.aid[w] && D.hits[w] < NEED) for (const c of D.C) if (c.on && c.c === D.want[w] && !c.back) { const e = Math.hypot(c.x - p.x, c.z - p.z) + (c.down ? 0 : 6); if (e < best) { best = e; b = c; } } m.visible = !!b; if (b) { m.position.set(b.x, 0.16, b.z); m.scale.setScalar(1 + 0.1 * Math.sin(T * 5)); } }
    for (const r of D.wm) { r.h.visible = r.on; if (r.on) { r.h.position.set(r.x, 0, r.z); r.t.rotation.x = -(T - r.t0) * 6.4 / 0.9; } }
    // the lost wheels of his hands
    if (S.float) for (const w of WHO) { const g = D.lw[w]; if (D.got[w] === 1) { const p = G.P[w].pos; g.position.set(p.x, p.y + 2.3, p.z); } else { const q = this.lostAt(D, w, T); g.position.set(q[0], q[1], q[2]); } g.rotation.y += rdt * 1.4; g.rotation.x = 0.4 * Math.sin(T); }
    for (const q of [D.deck, D.page]) { for (const k of ['h', 'm']) { const o = q[k]; o.a += (o.spin - o.a) * (1 - Math.exp(-12 * rdt)); o.w.rotation.z = o.a; } for (const b of q.bells) { b.t += rdt; b.top.rotation.x = 0.4 * Math.exp(-b.t * 2.2) * Math.sin(b.t * 13); } }
    this.hands(G, rdt); D.fw.mesh.visible = D.F.k < 0.02; D.fw.update(rdt);
    { const on = D.k >= K0.float && D.F.k < 0.001, a = D.k >= K0.box && D.k < K0.jelly; for (const k of ['h', 'm']) { D.deck[k].g.visible = on; D.page[k].g.visible = a; } for (const b of D.deck.bells) b.g.visible = on; for (const b of D.page.bells) b.g.visible = a; }
    // goo and air
    D.J.forEach((j) => { const on = !!S.jelly || D.k === K0.t4 && T - D.t0 < 2; j.t += rdt; j.a.visible = on && j.state === 1; j.b.visible = on && j.state === 2; j.r.visible = on && j.state < 2; if (j.b.visible) { const e = Math.exp(-4 * j.t) * Math.cos(j.t * 20); j.b.scale.set(1 - 0.2 * e, 1 + 0.5 * e, 1 - 0.2 * e); } j.r.scale.setScalar(1 + 0.07 * Math.sin(T * 5)); }); { const t = this.target(G); D.aimR.visible = !!t; if (t) { D.aimR.position.set(t.x, 0.3, t.z); D.aimR.scale.setScalar(t.up ? 1.5 : 1.15); } if (D.k > K0.jelly) for (const m of D.gooF) m.visible = false; }
    { let a = 0, b = 2; D.shots = D.shots.filter((s) => T < s.t0 + s.secs); for (const s of D.shots) { const u = cl((T - s.t0) / s.secs), m = s.w === 'a' ? D.shot[a++ % 2] : D.shot[2 + (b++ - 2) % 3]; m.visible = true; m.scale.setScalar(1); m.position.lerpVectors(s.from, s.to, u); m.position.y += Math.sin(PI * u) * 1.4; } if (D.blow) { const p = G.P.b.pos, e = him.spot('throw'); for (let i = 0; i < 3; i++) { const m = D.shot[2 + i], u = (T * 1.6 + i / 3) % 1; m.visible = true; m.position.set(mix(p.x, e.x, u), mix(p.y + 1.1, e.y, u), mix(p.z, e.z, u)); m.scale.setScalar(0.5 + u * 1.5); m.lookAt(e); } b = 5; } for (let i = 0; i < 5; i++) if (i < 2 ? i >= a : i >= b) D.shot[i].visible = false; }
    for (const c of D.catch) { c.g.visible = c.on && T > c.from; if (c.g.visible) c.g.rotation.y += rdt * 3; }
    // the sky: backwards, and forward for one turn after a right time
    { const f = D.skyT != null && T - D.skyT < 2.2 || S.bells || D.over; D.skyV += ((f ? 2.4 : -0.1 - 0.05 * Math.max(0, 3 - (S.time || 0))) - D.skyV) * (1 - Math.exp(-3 * rdt)); D.skyA -= D.skyV * rdt; D.skyRun.rotation.z = D.skyA; }
    D.gate.root.visible = D.k <= K0.wake; D.K2.root.visible = D.F.k < 0.02; D.wordDraw(rdt); this.line(G); D.film.tick(rdt); D.guide.draw(rdt); D.lost.draw(rdt); D.gate.tick(rdt); const at = [G.P.a.pos, G.P.b.pos]; D.side.draw(rdt, T, cams, { way: D.k <= K0.wake, far: D.k < K0.gate || D.k === K0.gate && cams.every((c) => c.position.z < -50) }); D.K.update(rdt, at, cams); D.K2.update(rdt, at, cams); D.bips.update(rdt, { t: T, people: [G.P.a, G.P.b], cams }); },
  // the lens: him in the picture whenever he plays
  eye(G, w) { const D = G.data, S = STEPS[D.k] || {}, p = G.P[w].pos; if (D.k < K0.gate || D.k === K0.gate && !(D.gate.T.open && p.z > P0.gate + 0.6)) return null; if (S.float) return { x: 0, z: 6, pitch: 0.04, low: 0.1 }; if (S.time != null && TIMES[S.time].at === 'deck') return { x: -p.x * 0.3, z: 12, pitch: -0.07, low: 0.12 }; if (D.F.k > 0.001 || D.up) return { x: p.x, z: p.z + 10, pitch: S.time != null ? -0.07 : -0.09, low: S.time != null ? 0.17 : 0.1 }; return { x: p.x * 0.4, z: 7, pitch: mix(-0.13, -0.24, sm((p.z + 17) / 13)), low: 0.1 }; },
  // the line between the two pictures is his pendulum: 2.4 % to each side
  line(G) { const D = G.data, c = D.cut = D.cut || document.getElementById('ttCut'); if (G.mode !== 'split' || !c || G.S.film) return; const s = c.style; if (s.getPropertyValue('--w') !== 'pendulum') { s.setProperty('--w', 'pendulum'); s.background = 'linear-gradient(90deg, #a8781c, #ffe08a 45%, #f2b632 55%, #a8781c)'; s.boxShadow = '0 0 12px rgba(30,30,90,.5)'; s.borderRadius = '3px'; } G.split({ k: 0.5 + 0.024 * Math.sin(G.T * 2 * PI / 4), secs: 0.4 }); },
  end(G) { const D = G.data; if (D.film) D.film.stop(); for (const w of WHO) { G.FIG[w].both(null); D.hold[w] = null; G.P[w].lift = 0; G.pose(w, ''); if (G.FIG[w].gadget) G.FIG[w].gadget(null); } if (D.cut) for (const n of ['--w', 'background', 'box-shadow', 'border-radius']) D.cut.style.removeProperty(n); },
};
