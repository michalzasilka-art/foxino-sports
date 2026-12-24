// TINY TEAM 2 · planet 6 · GIANT'S WORKSHOP, THE LAMP CORD (Coder 1, 24 Dec 2026). ONE idea: GOO + AIR = JELLY.
// A brass giant sleeps on his bench. The two climb up on him, to the cord of his lamp. {a} shoots goo at a ring, {b} blows air into it: the puddle becomes a jelly that throws them up. Nobody gets one metre higher alone.
// THE WORDS (notes ENGLISH-FIRST.md): this planet has none of its own. He mumbles in his sleep, and what he mumbles is a task of the lesson: G.task('build') = the pieces of a word or a sentence in the right order, G.task('pick') on his hat = one is right.
// Only one of the two hears him, the other one has the wheels, buttons and laces: every one of them carries a piece as a label (tasktags.js). Then they change. Alone the partner says it, and the things stand before the one who is steered: nobody has to change.
// Three more questions have a place of their own (workshopwords.js): his laces, the buttons of his pocket, the lamps on his hat. And while they climb his boots every next jelly carries a word of the lesson (hop): one sees it, jumps on it and hears it.
//   'ask' { i, w, s, q } = order i: w does it, at the things of place s, q = the task (the host makes it, in update)       'do' { w, o, n } = he uses thing n       O.got = what is built so far
//   shown  both soles, order 1, order 2      used  the big jellies, the belly that rises, the pocket, the dreaming hand      surprise  he yawns: they are in his lungs (LUNGS)      mixed  two orders at the same time on his hat      over  both on the cord, click
// The place is in workshop.js, the test player in tests/bot-p6.js.
import * as THREE from '/penalty/lib/three.module.min.js';
import { place, load, COL, PLACES as P0, jellyBeat } from './workshop.js?v=3';
import { makeLost } from '../lost.js?v=15';
import { plainLight } from '/shared/future/gatekit.js?v=3';
import { makeGuide } from '/shared/future/guide.js?v=2';
import { puffTo } from '/shared/future/mate.js?v=2';
import { makeBips } from '/shared/future/bips.js?v=1';
import { makeTeacher } from '/shared/future/teach.js?v=4';
import { SAVE, store } from '../save.js?v=2';
import { says, faceKey, noNudge } from './calm.js?v=1';
import { askHtml, giveOf, showRight, sayAsk, fits, makeTags } from '/shared/future/tasktags.js?v=3';
import { show } from '/shared/future/show.js?v=3';
import { makeFilms, loadFilms } from './workshopfilm.js?v=5';
import { makeWords, LACE, BUTTON, LAMP } from './workshopwords.js?v=10';
const GOO = '<svg viewBox="0 0 24 24"><path d="M12 2.500c3.200 4.600 5.500 7.700 5.500 11a5.500 5.500 0 0 1-11 0c0-3.300 2.300-6.400 5.500-11z" fill="currentColor"/><path d="M3 21.500c2-2 4 0 6-1s3 1 5 .5 4.500-1 7 .5" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round"/></svg>', FAN = '<svg viewBox="0 0 24 24"><path d="M2 9h12a3 3 0 1 0-3-3M2 13h17a3 3 0 1 1-3 3M2 17h8a2.500 2.500 0 1 1-2.500 2.500" fill="none" stroke="currentColor" stroke-width="2.300" stroke-linecap="round"/></svg>';
const PI = Math.PI, WHO = ['a', 'b'], SIDE = { a: 1, b: -1 }, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, k) => a + (b - a) * k, NAME = { a: '{A}', b: '{B}' }, AREA = new THREE.Box3();
// the orders: which task, how many things. ALONE = the place of the things for the one who is steered (order 0 to 5)
const ASK = [['build', 3], ['build', 3], ['build', 4], ['build', 4], ['pick', 4], ['pick', 4]], ALONE = { a: [1, 1, 2, 3, 4, 4], b: [0, 0, 2, 3, 5, 5] }, SPOTS = [[], [1], [1, 2], [0, 1, 2], [0, 1, 2, 3]];
const sofar = (q, n) => q.want.slice(0, n).map((t, i) => (q.slots && q.slots[i] ? q.slots[i].sep : i ? q.join : '') + t).join('') + (n < q.want.length ? `${(q.slots && q.slots[n] ? q.slots[n].sep : q.join) || ''}____` : '');
export const LUNGS = true;                       // false = without the lungs: he sneezes them straight up to his hat
const PUMPS = 6, SPEED = 24, HAND = [[2.6, 19.5, -13], [3.1, 25.35, -11.7], [8.3, 32.25, -5]];
// what happens one after the other. on = which rings can be hit, words = which question (workshopwords.js)
export const BONES = new Set();
const STEPS = [{ sole: 1, on: ['sole-1', 'sole-2'] }, { climb: 1 }, { words: 0 }, { orders: [0] }, { orders: [1] }, { leg: 1, on: ['leg-1', 'leg-2'] }, { words: 1 }, { lift: 1, on: ['feet'] }, { orders: [2] }, { hand: 1 }, { orders: [3] }, { hand: 2 }, LUNGS ? { lung: 1 } : { up: 1 }, { orders: [4, 5] }, { words: 2 }, { cord: 1 }];
const nth = (f) => STEPS.findIndex(f), K0 = { climb: nth((s) => s.climb), lace: nth((s) => s.words === 0), leg: nth((s) => s.leg), button: nth((s) => s.words === 1), lift: nth((s) => s.lift), pocket: nth((s) => s.orders && s.orders[0] === 2), hand: nth((s) => s.hand === 1), hem: nth((s) => s.orders && s.orders[0] === 3), hand2: nth((s) => s.hand === 2), lung: nth((s) => s.lung || s.up), hat: nth((s) => s.orders && s.orders[0] === 4), lamp: nth((s) => s.words === 2), cord: nth((s) => s.cord) }, hs = (D) => D.sub + (D.k === K0.hand2 ? 2 : 0);      // hs = how far the hand is: 0 to the hem, 1 {b} comes after, 2 to the shoulder, 3 {b} comes after, 4 both on his shoulders

export default {
  id: 'l6', name: "GIANT'S WORKSHOP", room: 'space', sky: ['giant', { turn: 180 }], area: { x: -24, z: -92, w: 48, d: 200 }, time: 430, stars: [600, 1000, 1300], how: 'The giant sleeps. Go up and wake him! He wants things: find them.',
  pics: [{ face: 'me' }, { img: '/tinyteam2/pics/l6-1.jpg', say: 'Wake the giant up!' }, { img: '/tinyteam2/pics/l6-2.jpg', say: 'Goo + air = jump!' }],   // (the page before the first visit: shared/future/firstpage.js)
  joke: { a: 'yawn', b: 'psst' },   // (what he does while he waits: shared/future/jokes.js)
  powers: { a: { id: 'glue', name: 'GOO', icon: GOO }, b: { id: 'wind', name: 'FAN', icon: FAN } }, at: P0.start, steps: STEPS,
  load: (G) => Promise.all([load(G), loadFilms(G)]),
  build(G) {
    const D = G.data; Object.assign(D, { k: -1, t0: 0, sent: -9, on: { a: false, b: false }, aim: { a: null, b: null }, next: { a: 0, b: 0 }, hot: { a: '', b: '' }, near: { a: null, b: null }, fl: { a: null, b: null }, low: { a: -9, b: -9 }, fall: { a: { t: 0 }, b: { t: 0 } }, up: 0, jt: { a: -9, b: -9 }, eye: { a: false, b: false }, shots: [], deep: 0, hs: 0, sub: 0, pump: 0, ball: { a: false, b: false }, slide: { a: 0, b: 0 } });
    for (const w of WHO) G.P[w].held = false; G.deep = -5; G.view = { ...G.view, dist: 9.8, high: 2, pitch: 0.2, turn: 0.6, reach: 1.3 }; D.mats = { use: G.mat('glow', { color: 0x2fd8d0 }), way: G.mat('glow', { color: 0xffc24a }) };
    place(G, D); this.labels(G); makeWords(G, D, (n, seen) => { const k = [K0.lace, K0.button, K0.lamp][n]; return D.k === k || !!seen && (n === 2 ? D.k > k : D.k === k + 1); });
    // goo and air on their way
    { const goo = new THREE.SphereGeometry(0.26, 10, 8), air = new THREE.TorusGeometry(0.34, 0.07, 6, 18), some = (n, g, mat) => Array.from({ length: n }, () => { const m = new THREE.Mesh(g, mat); m.visible = false; m.userData.noCast = true; return G.add(m); }); D.ammo = { a: some(4, goo, G.mat('gloss', { color: D.goo })), b: some(6, air, G.mat('glow', { color: 0xdff8ff })) }; }

    // ---------- what happens, on both devices in the same order
    G.on('step', ({ k }) => this.enter(G, k));
    G.on('shot', ({ w, i }) => { const t = D.T[i]; if (!t.on || t.state !== (w === 'a' ? 0 : 1) || t.busy > G.T) return; const p = G.P[w], q = t.at(), d = Math.hypot(q.x - p.pos.x, q.y - p.pos.y, q.z - p.pos.z), secs = cl(d / SPEED, 0.18, 1.1); t.busy = G.T + secs; D.shots.push({ w, t, from: V(p.pos.x, p.pos.y + 1.1, p.pos.z), t0: G.T, secs }); if (G.FIG[w].fire) G.FIG[w].fire(1); G.snd.play(w === 'a' ? 'pop' : 'whistle', 2); });
    G.on('boing', ({ w, j, up }) => { D.jelly[j].t = 0; G.snd.play('boing'); if (up) G.say(w, 'SUPER JUMP!', 700); const x = this.word(G, D.jelly[j]); if (x && G.mine(w) && G.T > (D.said || 0)) { D.said = G.T + 1.2; show.say(x.t); } });
    // an order comes: the pieces hang at the things
    G.on('ask', ({ i, w, s, q }) => { const O = D.O[i], L = giveOf(q), at = SPOTS[Math.min(4, L.length)]; if (O.q && O.doer !== w && O.S) { for (const t of O.S) if (t.tag) t.tag.hide(); D.row[O.doer].hide(); } for (const x of D.O) if (x.doer === w) x.gone = true; Object.assign(O, { q, S: D.sets[s], doer: w, reader: G.other(w), got: [], tries: 0, t0: G.T, gone: false });
      for (const t of O.S) { const j = at.indexOf(t.n); Object.assign(t, { j, item: j < 0 ? null : L[j], text: j < 0 ? '' : (q.give || q.parts)[j].t, off: j < 0, used: false, tried: false, at: -9, no: -9, tag: j < 0 ? null : D.tg[w][t.n] }); const g = D.tg[w][t.n]; if (j < 0) g.hide(); else { g.at = t.over; g.up = t.up; g.k = 1; g.set(L[j], G.mode === 'solo' ? null : w); } }
      D.row[w].hide(); this.cards(G); if (G.mine(O.reader)) sayAsk(q); });
    G.on('do', ({ w, o, n }) => { const O = D.O[o], t = O.S[n], q = O.q, u = G.other(w), build = !!q && q.shape === 'build', at = O.got ? O.got.length : 0; if (O.state !== 'on' || !q || !t.item || t.used || t.tried) return; t.at = G.T; G.act(w, 'push');
      if (build ? fits(q, at, t.text) : q.give[t.j].ok) { t.used = true; O.got.push(t.text); t.tag.mark('right'); if (build) this.row(G, O); if (build && at + 1 < q.want.length) { G.snd.play('found', at + 1); this.cards(G); return; }   /* (a piece that fits flies up to the row) */
        O.state = 'done'; O.end = G.T; for (const x of O.S) if (x.tag && !x.used) x.tag.hide(); G.done(q, true, O.tries + 1); showRight(q); G.points(O.tries ? 40 : 100, t.at3()); G.snd.play('found', 1); G.sfx.cheer && G.sfx.cheer(); G.fx.confetti(t.at3().clone().add(V(0, 1.6, 0)), 0.6, 14); if (o < 2) this.cog(G, o); }
      else { const later = build && q.want.slice(at + 1).includes(t.text); t.tried = !build; O.tries++; t.no = G.T; t.tag.mark('wrong'); if (O.tries % 2) D.GI.scratch(o % 2 ? 1 : 2); else D.GI.sneeze(); G.E.shakeA = Math.max(G.E.shakeA || 0, 0.55); G.sfx.aww && G.sfx.aww(); G.snd.play('no'); G.say(w, later ? 'Not yet!' : 'Not this one!', 1300); G.say(u, 'Ha ha!', 1300); if (G.mine(O.reader)) sayAsk(q); }
      this.cards(G); });
    G.on('sub', ({ k }) => { D.sub = k; this.still(G); const S = STEPS[D.k]; if (S.hand) this.ring(G, hs(D) === 1 ? 'pocket' : hs(D) === 3 ? 'hem' : null); if (S.lift) this.ring(G, 'belly'); G.snd.play('found', 1); this.cards(G); });
    G.on('pump', ({ i }) => { if (D.up !== i || D.outT) return; const n = D.pump += G.mode === 'solo' ? 2 : 1; D.up = 1 - i; G.snd.play('boing'); G.points(5, { x: D.bel[i].R.solid.x, y: 2, z: P0.lung.z }); G.big(`${Math.min(n, PUMPS)} / ${PUMPS}`, '', 600); if (n >= PUMPS) this.out(G); });
    G.on('slide', ({ w }) => { if (D.slide[w]) return; D.slide[w] = G.T; G.pose(w, 'hang'); G.snd.play('whistle', 3); D.low[w] = -9; D.fl[w] = null; const c = D.cord.along(0.4); G.pull(w, { x: c.x + SIDE[w] * 0.3, y: c.y + 0.4, z: c.z }, { speed: 6 }); });
    G.on('ball', ({ w }) => { D.ball[w] = true; G.pose(w, ''); G.snd.play('click'); if (!D.ball[G.other(w)]) { G.say(w, 'I am too light!', 1800); G.say(G.other(w), 'Come here!', 2200); } this.cards(G); });
    G.on('sync', ({ d, h }) => { if (!G.host) { if (Math.abs(D.deep - d) > 0.12) D.deep = d; if (Math.abs(D.hs - h) > 0.08) D.hs = h; } });
    G.on('done', () => { if (D.over) return; D.over = true; for (const w of WHO) G.tell(w, null); G.points(300, { x: 0, y: 22, z: -19 }); G.snd.play('click'); G.after(0.5, () => { D.film.stand(); G.win(); }); });

    D.teach = makeTeacher(G, { id: 'l6', key: SAVE.taught, store, begin: (on) => this.first(G, on) });
    // ---------- the lost Bips, the side contest, the arrows
    D.fly = { ...P0.van };       // where a free Bip flies to: the van, out of his lungs: up his throat
    const B = D.bips = makeBips({ scene: G.root, W: G.W, low: G.E.low });
    D.lost = makeLost(G, { places: P0.bips, points: [40, 20], secs: 5, van: D.fly, K: D.K2, when: () => G.T > 6 && !D.over && (D.k < K0.lift || D.inside && !D.outT), bip: (i) => B.figure({ size: 2, color: [0xff8f33, 0x2f9bf0, 0xff78b4, 0x47c46a, 0x8f6bff][i], top: ['lamp', 'cap', 'propeller', 'phones', 'spoon'][i], act: 'wait' }) });
    D.GI.on.snore = () => { if (!D.over && D.k < K0.cord) G.snd.play('roll', 0, { rate: 0.42, vol: D.inside ? 0.3 : 0.16 }); };
    this.duel(G); D.guide = makeGuide(G, { area: () => 'r', links: {}, goal: (w) => { const g = this.goal(G, w); return g && { stop: 1.4, ...g, in: 'r' }; } });
    D.film = makeFilms(G, D); G.film(D.film.end); D.K.done(); D.K2.done(); G.add(D.K2.root);
  },
  // the side contest on the bench: big buttons pop up everywhere
  duel(G) {
    const D = G.data, L = Array.from({ length: 80 }, () => ({ x: G.rnd(-9, 9), z: G.rnd(-54, -43) })).filter((p) => Math.hypot(p.x - P0.bell.x, p.z - P0.bell.z) > 1.5), M = [0, 1, 2].map((k) => { const g = new THREE.Group(), m = D.K.thing('coat-button-2', { colour: [COL.yellow, COL.orange, COL.green][k], far: false }); m.scale.setScalar(0.8); m.rotation.x = 0.7; g.add(m); g.visible = false; G.add(g); return { g, on: false, i: -1, x: 0, z: 0, from: 0 }; });
    const seat = (c, k, n, at = G.T) => { const p = L[(n * 3 + k) % L.length]; Object.assign(c, { i: n, x: p.x, z: p.z, on: true, from: at }); c.g.position.set(p.x, 0, p.z); };
    D.duel = plainLight(G, () => G.duel({ ...P0.bell, when: () => !D.first, name: 'CATCH THE BUTTONS', how: 'Run and touch them!', look: [0, -48], secs: 20, start: () => M.forEach((c, k) => seat(c, k, 0)), end: () => { for (const c of M) { c.on = false; c.g.visible = false; } }, update: (d) => M.forEach((c, k) => { if (c.on && G.T > c.from + 0.15) for (const w of d.near(c.x, c.z)) if (Math.hypot(G.P[w].pos.x - c.x, G.P[w].pos.z - c.z) < 1.1) d.touch(`${k}:${c.i}`, w, 'box', { k, i: c.i }); }) }));
    D.duel.got.box = ({ w, k, i, at }) => { const c = M[k]; if (c.i !== i || !D.duel.on) return; G.fx.confetti(V(c.x, 0.8, c.z), 0.4, 8); G.snd.play('star', 1); D.duel.add(w, 1); seat(c, k, i + 1, at); }; D.catch = M; },

  start(G) { for (const s of BONES) s.dispose(); BONES.clear(); G.root.traverse((o) => { if (o.skeleton) BONES.add(o.skeleton); });   /* (the bones of the giant of the last game leave the graphics chip: 8 small pictures) */ G.data.shown = !!G.data.film.first(); if (G.FIG.a.gadget) { G.FIG.a.gadget('goo'); G.FIG.b.gadget('fan'); } G.speed('a', 1.3); G.speed('b', 1.3); G.data.teach.start(); },
  // THE FIRST VISIT (24 Dec 2026): right before the first ring, one button, the clock stands, no Bips, no bell. The teacher shows: goo, air, up
  first(G, on) {
    const D = G.data, solo = G.mode === 'solo', T = D.teach; D.calm = D.first = !!on;
    if (on) { const [r1, r2] = D.T, x1 = r1.at().x, x2 = r2.at().x, up = (w) => D.jt[w] > 0 || D.k > 1, air = (r) => r.state === 2, goo = (r) => r.state > 0 || r.busy > G.T, end = { say: 'Go up! Wake him!', secs: 2, after: 0.6 }, over = () => T.learned(); G._pause(true); D.lost.show(false);
      G.put('a', { x: x1, y: 0, z: -48 }, 0); G.put('b', solo ? { x: x1 - 2.7, y: 0, z: -45.6 } : { x: x2, y: 0, z: -48 }, solo ? 0.5 : 0); for (const w of WHO) { const c = window.TT.CAMS[w]; c.yaw = 0; c.y = 0; c.spin = 0; }
      const shoot = { say: 'Go to the ring', at: () => r1.at(), ready: () => D.aim.a === r1, then: 'Press GOO', show: 'power', done: () => goo(r1), skip: () => air(r1) }, on1 = (r) => ({ say: 'Go on the jelly!', at: () => r.L[0].at(), near: 0.1, after: 0.4 });
      if (solo) T.teach('solo', [shoot, { from: 'b', say: 'Now my air!', done: () => air(r1), skip: () => air(r1) }, { ...on1(r1), done: () => up('a'), skip: () => up('a') }, end], over);
      else { T.teach('a', [shoot, { ...shoot, at: () => r2.at(), ready: () => D.aim.a === r2, done: () => goo(r2), skip: () => air(r2) }, { ...on1(r1), done: () => up('a'), skip: () => up('a') }, end], over);
        const blow = (r) => ({ say: 'Wait for the goo', at: () => r.at(), ready: () => D.aim.b === r, then: 'Press FAN', show: 'power', late: 1e9, done: () => air(r), skip: () => air(r) }); T.teach('b', [blow(r1), blow(r2), { ...on1(r2), done: () => up('b'), skip: () => up('b') }, end], over); } }
    this.enter(G, 0); if (!on && !D.shown) G.big("GIANT'S WORKSHOP", 'Go up and wake him!', 1900); },
  // ALONE the partner does his half by himself as soon as it is his turn (goo and air belong together: nobody has to change only to press the other button) and comes along. Only for the orders one has to be the one who stands at the things
  alone(G, S) {
    const D = G.data, T = G.T, w = G.active, o = G.other(w), p = G.P[w], q = G.P[o], al = D.al || (D.al = {}); if (D.over || q.far || q.out || S.orders || S.words != null) { D.al = {}; return; }
    const after = (id, ok, secs, f) => { if (!ok) { al[id] = 0; return; } if (!al[id]) al[id] = T; if (T - al[id] > secs) { al[id] = 0; f(); } }, is = (x, id) => this.is(G, x, id), come = (id, ok, secs, to) => after(id, ok && !q.pull && !q.held, secs, () => { const t = to(), c = D.cm = D.cm && D.cm.id === id && T - D.cm.t < 3 ? D.cm : { id, n: 0 }; c.t = T; D.fl[o] = null; if (++c.n % 2) G.pull(o, { x: t.x, y: t.y + 0.15, z: t.z }, { speed: 16 }); else puffTo(G, o, { x: t.x, y: t.y, z: t.z }); /* (something in the way: then a puff brings him) */ }), fan = (ok) => after('fan', ok && !D.on.b, 0.3, () => { D.on.b = true; G.pose('b', 'hold'); }), ledge = (r) => ({ x: SIDE[o] * 1.6, y: r.y, z: r.z });
    for (const t of D.T) if (t.on && !(t.busy > T)) after('r' + t.i, t.state === (o === 'a' ? 0 : 1) && t.at().distanceTo(p.pos) < t.far, o === 'a' ? 1.1 : 0.7, () => G.emit('shot', { w: o, i: t.i }));
    if (S.sole || S.leg) { const k = S.sole ? 0 : 2, mine = D.T[k + (w === 'a' ? 0 : 1)], his = D.T[k + (w === 'a' ? 1 : 0)]; after('his', mine.state === 2 && his.state !== 2, 1.2, () => { his.L.forEach((j, n) => { j.state = 2; j.t = 9; j.born = T + n * 0.09; }); G.snd.play('boing'); this.cards(G); }); }
    if (S.climb) come('c', is(w, 'leg') && !is(o, 'leg'), 0.7, () => ({ x: SIDE[o] * 8.9, y: 10.15, z: -23.7 })); if (S.leg) come('l', is(w, 'belly') && !is(o, 'belly'), 0.7, () => { const b = D.R.belly.solid; return { x: SIDE[o] * 2, y: b.y, z: b.z }; });
    if (S.lift) { const f = D.feet.at(), far = Math.hypot(q.pos.x - f.x, q.pos.z - f.z) > 0.9; if (w === 'a') { come('f', !D.sub && D.feet.state === 1 && far, 0.4, () => f); fan(!D.sub && D.feet.state === 1 && !far && !q.pull); come('j', D.sub && D.jb.state === 2 && !is('b', 'pocket'), 0.8, () => ledge(D.pocket)); } else come('p', D.blow && D.deep > 0.85 && !is('a', 'pocket'), 0.3, () => ledge(D.pocket)); }
    if (S.hand) { const s = hs(D), even = s % 2 === 0 && s < 4, r = s < 2 ? D.pocket : D.hem, x = D.feather.position.x, near = Math.abs(q.pos.x - x) < 2; if (w === 'a') { come('h', even && is('a', 'palm') && !near, 0.3, () => ({ x, y: r.y, z: r.z })); fan(even && is('a', 'palm') && near && !q.pull); const j = s === 1 ? D.jp : D.jh; come('u', (s === 1 || s === 3) && j.state === 2 && !is('b', s === 1 ? 'hem' : 'shoulder'), 0.8, () => j.to()); } else { come('k', even && !is('a', 'palm'), D.on.b ? 0.5 : 1.5, () => D.R.palm.solid);   /* (he is on the hand before she blows, so one sees whom the fan helps) */ come('s', s === 4 && is('b', 'shoulder') && !is('a', 'shoulder'), 0.8, () => ({ x: 6.86, y: D.sh[1].y, z: -1.6 })); } }
    if (S.lung && D.inside && !D.outT && T - D.t0 > 2.5) { const i = o === 'a' ? 0 : 1, b = D.bel[i], s = b.R.solid, on = q.pos.y > P0.lung.y + 0.6 && Math.abs(q.pos.x - s.x) < 1.8 && Math.abs(q.pos.z - s.z) < 1.5; come('m', !on && q.ground, 0.6, () => ({ x: s.x, y: s.y, z: s.z })); after('n', on && q.ground && D.up === i && b.h > 2, 0.35, () => { D.fl[o] = null; G.bot(o, [{ jump: true, wait: 0.2 }]); }); }   /* (his bellows: he hops on them when they have come up) */
    if (S.cord) after('d', D.slide[w] && !D.slide[o], 1.2, () => G.emit('slide', { w: o })); },
  // (alone the FAN blows on by itself after one press: a new part of the way switches it off)
  along(G) { const S = STEPS[G.data.k] || {}; return !!(S.orders || S.words != null || S.climb); },
  friend: () => null,   /* (his half is alone() above; so the core never calls for the other face) */
  still(G) { if (G.mode === 'solo' && G.data.on.b) { G.data.on.b = false; G.pose('b', ''); } },
  ring(G, ...ids) { for (const t of G.data.T) t.on = ids.includes(t.id); },
  // ---------- the labels of the lesson: four things for each of them, one row with what is built, one for the next jelly on his way up
  labels(G) {
    const D = G.data, TG = D.tags = makeTags(G, { wide: 0.4 }), both = (f) => ({ a: f(), b: f() }); D.tg = both(() => [0, 1, 2, 3].map(() => TG.add())); D.row = both(() => TG.add({ k: 1.1 })); D.hop = both(() => TG.add({ up: 0.2 })); D.hopJ = {}; D.ear = {};
    D.sets = D.O.map((o, i) => { const S = o.S; S.leg = i < 2; for (const t of S) { t.g.updateWorldMatrix(true, true); Object.assign(t, { k: 1, off: false, used: false, item: null, tag: null, no: -9, top: cl(AREA.setFromObject(t.g).max.y - t.g.matrixWorld.elements[13], 0.4, 2.6), up: 0.12 + (S.leg ? 0 : (t.n % 2) * 0.95) }); t.over = (v) => { const p = t.at3(); return v.set(p.x, p.y + t.top, p.z); }; } Object.assign(o, { who: o.doer, q: null, got: [], gone: true }); return S; });   /* (those that stand in one line hang by turns low and high: two long words side by side have room) */
  },
  // the word of the lesson that belongs to a jelly of his boots: the first eight words (a lesson without words: its shortest sentences)
  word(G, j) {
    const D = G.data; if (!j || !j.sole) return null; if (!D.W) { const L = G.lesson || {}, W = (L.words || []).filter((w) => w.en.length <= 24), Q = W.length ? [] : (L.sentences || []).map((s) => s.text || '').filter((t) => t && t.length <= 40 && !/_{2,}/.test(t)); D.W = [...W.map((w) => ({ t: w.en, pic: (w.pic && show.pic(w.pic)) || show.pic(w.en) || undefined })), ...Q.sort((a, b) => a.length - b.length).map((t) => ({ t }))].slice(0, 8); }
    return D.W.length ? D.W[(j.step + 1) % D.W.length] : null; },
  // what is built already, over the middle of the four things
  row(G, O) { const g = G.data.row[O.doer], A = O.S[1], B = O.S[2]; g.at = (v) => { const p = A.at3(), q = B.at3(); return v.set((p.x + q.x) / 2, Math.max(p.y, q.y) + 2.1, q.z); }; g.up = O.S.leg ? 1.25 : 2.1; g.set(sofar(O.q, O.got.length), G.mode === 'solo' ? null : O.doer); if (O.got.length === O.q.want.length) g.mark('right'); },
  // in every picture: who sees what, a piece that fits flies up, a wrong one shakes (with its thing) and stays
  tag(G, rdt) {
    const D = G.data, T = G.T, S = STEPS[D.k] || {}, solo = G.mode === 'solo';
    for (const O of D.O) { if (!O.q || O.gone) continue; const w = O.doer, who = solo ? null : w, build = O.q.shape === 'build', R = D.row[w], c = window.TT.CAMS[w]; if (O.state === 'done' && T - O.end > 1.6) { O.gone = true; for (const t of O.S) if (t.tag) t.tag.hide(); R.hide(); continue; }
      for (const t of O.S) { const g = t.tag; if (!g || !g.on) continue; if (g.state === 'wrong' && T - t.no > 0.9) { if (t.tried) { g.hide(); continue; } g.mark(''); } const u = t.used && build ? cl((T - t.at) / 0.6) : 0; if (u >= 1) { g.hide(); continue; } g.up = t.up + 2 * sm(u); g.k = 1 - 0.4 * sm(u); g.near = !t.used && (!!D.near[w] && D.near[w].t === t || build && O.tries > 2 && fits(O.q, O.got.length, t.text));   /* (three times wrong: the right one grows) */ if (g.who !== who) g.look(who); }
      if (R.on) { R.m.visible = c.rh >= 480 && c.rw > c.rh * 0.75; if (R.who !== who) R.look(who); } }   /* (on an upright phone the row would lie under the card, and the card has it too) */
    // the next jelly on his way up his boot carries a word: he sees it, jumps on it and hears it
    for (const w of WHO) { const g = D.hop[w], p = G.P[w], y = p.pos.y; let j = null; if ((S.sole || S.climb) && p.ground && !p.out && !(solo && w !== G.active)) j = D.jelly.find((x) => x.sole === SIDE[w] && x.state === 2 && (y < 1 ? x.step < 0 : x.step >= 0 && Math.abs(x.y - y) < 0.6)) || null; const x = this.word(G, j); if (!x) j = null; if (j === (D.hopJ[w] || null)) continue; D.hopJ[w] = j; if (!j) { g.hide(); continue; } g.at = (v) => { const q = j.at(); return v.set(q.x, q.y + (j.step < 0 ? 1.5 : 1), q.z); }; g.set(x, solo ? null : w); }
    D.tags.draw(rdt); },
  // the partner's way is free: the big cog rolls away
  cog(G, i) { const D = G.data, c = D.cog[i]; if (c.open != null) return; c.open = G.T; G.W.remove(c.b.solid); G.snd.play('roll'); },

  // a new step: on both devices
  enter(G, k) {
    const D = G.data, S = STEPS[k]; if (!S || D.k >= k) return; D.k = k; D.t0 = G.T; D.sub = 0; if (k && D.calm) { D.calm = false; G._pause(false); } if (D.first && k === K0.lung) D.lost.show(true); this.still(G); this.ring(G, ...(S.on || []));
    if (S.orders) for (const i of S.orders) { D.O[i].state = 'on'; D.O[i].t0 = G.T; }
    if (S.hand) { D.GI.dream(1); D.feather.visible = true; if (S.hand === 1) D.hs = 0; } else { D.GI.dream(0); D.feather.visible = false; }
    G.view.dist = S.words === 0 ? 8.6 : S.words === 1 ? 11.2 : S.words === 2 ? 10.6 : 9.8; if (S.words === 2) D.GI.dream(1);   /* (all three words in the picture) */
    if (S.lung) { D.up = 0; G.big('AAAAH!', '', 1500); G.snd.play('roll'); for (const w of WHO) { G.freeze(w, true); G.after(0.7, () => { if (!G.P[w].far) G.pull(w, D.GI.at('mouth', [0, 0, -1]), { speed: 13 }); }); }
      G.after(2.1, () => { D.inside = true; Object.assign(D.fly, { x: 0, y: 34, z: P0.lung.z + 2 }); G.DAY.open('within', { turn: 180 }); D.lung.visible = true; for (const b of D.bel) b.g.visible = true; for (const w of WHO) { G.freeze(w, false); G.put(w, { x: SIDE[w] * 2.7, y: 0.2, z: P0.lung.z - 2.6 }, 0); } this.cards(G); G.big('WHOA!', 'We are in the giant!', 1500); }); }
    if (k === K0.lace) D.film.look('leg'); else if (k === K0.button) D.film.look('belly'); else if (k === K0.hat) D.film.look('hat');   /* (one short look down: how high they are, the tiny van) */
    if (S.up) { G.big('AAAH...', '', 900); const front = (w, z, y) => ({ x: SIDE[w] * 2.2, y, z }); for (const w of WHO) { G.freeze(w, true); G.after(0.4, () => { if (!G.P[w].far) G.pull(w, front(w, -9, 33.6), { speed: 13 }); }); }   /* (he breathes in: they come in front of his chin; he sneezes: out under the edge of his hat, and then up on to it) */
      G.after(0.9, () => D.GI.sneeze()); G.after(1.9, () => { G.big('ATCHOO!', '', 1300); G.snd.play('splash'); for (const w of WHO) { G.freeze(w, false); if (!G.P[w].far) { G.put(w, front(w, -9, 33.6), 0); G.pull(w, front(w, -20.5, 35), { speed: 26 }); } } G.after(0.5, () => this.hat(G)); }); }
    this.cards(G);
  },
  // out of the lungs: he sneezes, both fly out of his mouth on to his hat
  out(G) { const D = G.data; if (D.outT) return; D.outT = G.T; for (const w of WHO) { G.tell(w, null); G.freeze(w, true); } D.GI.sneeze(); G.big('ATCHOO!', '', 1300); G.snd.play('splash');
    G.after(0.9, () => { D.inside = false; Object.assign(D.fly, P0.van); G.DAY.open('giant', { turn: 180 }); D.lung.visible = false; for (const b of D.bel) b.g.visible = false; for (const w of WHO) { const m = D.GI.at('mouth', [SIDE[w] * 0.8, 0, -4]); G.freeze(w, false); if (!G.P[w].far) G.put(w, { x: m.x, y: m.y, z: m.z - 2 }, 0); } this.hat(G); D.film.look('sneeze'); }); },
  hat(G) { const D = G.data; D.hatT = G.T; for (const w of WHO) { const R = D.R[w === 'a' ? 'brim-2' : 'brim-8']; if (!G.P[w].far) this.fly(G, w, Math.max(3, R.at(0, 0).y - G.P[w].pos.y + 2.4), () => R.at(0, -0.35), 5); } },

  // ---------- a jelly (or a sneeze) throws him: he flies to the place by himself, the stick only helps a little
  // bow = how far he swings out to the front on his way (round the edge over him)
  fly(G, w, high, to, bow = 0) { const p = G.P[w], q = to(), g = G.MOVE.g, secs = Math.sqrt(2 * high / g) + Math.sqrt(2 * Math.max(0.2, high - (q.y - p.pos.y)) / (g * 1.3)); G.launch(w, high, { x: (q.x - p.pos.x) / secs, z: (q.z - p.pos.z) / secs }, 0); G.data.fl[w] = { to, t: G.T, secs, bow }; },
  // down the cord: he hangs on it and swings with it, then he stands on the ball
  down(G, w) { const D = G.data, p = G.P[w], u = (G.T - D.slide[w] - 0.55) / 2.7; if (u < 0 || p.out) return; if (u < 1) { const m = 0.5 + (D.cord.length - 2.2) * (u < 0.15 ? u * u / 0.3 : u - 0.075) / 0.925, q = D.cord.along(m); p.held = true; p.pull = null; p.on = null; p.ground = false; p.air = 1; p.vel.set(0, 0, 0); p.pos.set(q.x + SIDE[w] * 0.32, q.y - 1.5, q.z); p.yaw = 0; } else if (p.held) { p.held = false; G.put(w, { on: D.R.ball, x: SIDE[w] * 1.0, z: 0, y: 0.1 }, 0); G.pose(w, ''); } },
  glide(G, w) { const D = G.data, p = G.P[w], f = D.fl[w]; if (!f) return; const t = G.T - f.t, half = f.bow && t < f.secs * 0.45, r = Math.max(0.12, (half ? f.secs * 0.45 : f.secs) - t); if (p.out || p.pull || t > 0.25 && p.ground || t > f.secs + 0.8) { D.fl[w] = null; return; } const q = f.to(), vx = (q.x - p.pos.x) / (f.secs - t > 0.12 ? f.secs - t : 0.12), vz = (q.z - (half ? f.bow : 0) - p.pos.z) / r, v = Math.hypot(vx, vz), m = v > 11 ? 11 / v : 1; p.vel.x = vx * m + (p.want.x || 0) * 0.3; p.vel.z = vz * m + (p.want.z || 0) * 0.3; },

  // who has what to read
  cards(G) { G.data.shine = false; this.cards0(G); if (!G.data.shine) noNudge(G); },
  cards0(G) {
    const D = G.data, S = STEPS[D.k] || {}, hold = G.mode === 'solo' ? 'Press' : 'Hold', two = (a, b) => { G.tell('a', ...(a || [null])); G.tell('b', ...(b || [null])); }, both = (h, tag = '') => two([h, { tag }], [h, { tag }]); for (const w of WHO) G.card(w, 'more', null); if (D.over || D.calm) { two(); return; }
    if (S.orders) { const L = S.orders.map((i) => D.O[i]).filter((o) => o.state === 'on' && o.q); for (const w of WHO) { const r = L.find((o) => o.reader === w), d = L.find((o) => o.doer === w), o = G.other(w);
      const card = (x, how) => askHtml(x.q, { done: x.q.shape === 'build' ? x.got : null, small: how || (x.q.ask.sound ? 'Again: <b>GRAB</b>' : '') });
      // alone: the partner hears him and SAYS it, the things stand before the one who is steered. (Only when he changed over in the middle of it the face shines: the things belong to the other one)
      if (G.mode === 'solo') { const x = d || r; if (!x) { G.tell(w, null); continue; } G.tell(w, card(x, 'Go to it: <b>GRAB</b>'), { tag: says(o, `${NAME[o]} SAYS`) }); continue; }   /* (the things follow whoever is played: update) */
      if (r) { G.tell(w, card(r), { tag: `READ IT TO ${NAME[o]}` }); if (d) G.card(w, 'more', `Ask {${o}}! Then <b>GRAB</b>`); }
      else if (d) G.tell(w, d.q.shape === 'build' ? askHtml({ shape: 'build', ask: { text: 'What is next?' }, want: d.q.want, full: d.q.full }, { done: d.got, small: 'Go to it: <b>GRAB</b>' }) : 'Go to it: <b>GRAB</b>', { tag: `ASK ${NAME[o]}` }); else G.tell(w, null); } return; }
    if (S.sole || S.leg) two(['To the ring: <b>GOO</b>', { tag: 'GOO + AIR = JELLY' }], ['Now air: <b>FAN</b>', { tag: 'GOO + AIR = JELLY' }]);
    else if (S.climb) both('Go on the jelly! Hold <b>JUMP</b>', 'GO UP');
    else if (S.lift && D.sub || S.hand && hs(D) % 2) two(['Goo for {b}: <b>GOO</b>', { tag: 'HELP {B} UP' }], ['Now air: <b>FAN</b>', { tag: 'JUMP ON IT' }]);
    else if (S.lift) D.feet.state ? two(['<b>Go up!</b>', { tag: 'HE IS BIG NOW' }], [`${hold} <b>FAN</b>`, { tag: 'MAKE HIM BIG' }]) : two(['To the ring: <b>GOO</b>', { tag: 'HELP {B}' }], ['Go in the ring!', { tag: 'MAKE HIM BIG' }]);
    else if (S.hand) hs(D) < 4 ? two(['Go on his hand!', { tag: 'IT GOES UP' }], [`Go there! ${hold} <b>FAN</b>`, { tag: 'HELP {A} UP' }]) : both('Go up!');
    else if (S.lung && D.inside) both('It goes up? <b>JUMP!</b>', 'GO ON IT');
    else if (S.cord) for (const w of WHO) G.tell(w, D.ball[w] ? 'Wait for {' + G.other(w) + '}!' : 'Take it: <b>GRAB</b>', { tag: 'TOGETHER!' }); else two(); },

  // where they are: on his leg, his belly, at his pocket …
  is(G, w, id) { const D = G.data, p = G.P[w], { x, y, z } = p.pos, on = (h, e = 0.4) => p.ground && Math.abs(y - h) < e; switch (id) { case 'leg': return p.ground && y > 9.5 && y < 11 && z > -24; case 'belly': return p.ground && y > 14.4 && z > -13.4 && z < -8.2 && y - D.R.belly.solid.y < 0.9; case 'pocket': return on(D.pocket.y) && z > -10.8 && (y - D.R.belly.solid.y > 0.4 || y > D.pocket.y - 0.03); case 'palm': { const s = D.R.palm.solid; return p.on === s || on(s.y, 0.7) && Math.hypot(x - s.x, z - s.z) < 2.5 && z < -9.3; } case 'hem': return on(D.hem.y) && z > -9.7; case 'shoulder': return p.ground && y > 31.5 && z > -5; case 'hat': return p.ground && y > 40 && y < 45; } return false; },
  // where he should go now
  goal(G, w) {
    const D = G.data, S = STEPS[D.k], p = G.P[w].pos, s = SIDE[w]; if (!S || D.over || D.duel.on) return null; const need = D.T.filter((t) => t.on && t.state === (w === 'a' ? 0 : 1)).sort((a, b) => a.at().distanceTo(p) - b.at().distanceTo(p))[0], to = (q, stop) => ({ x: q.x, z: q.z, stop });
    if (S.sole || S.climb) { if (this.is(G, w, 'leg')) return null; if (S.sole && need) return this.reach(G, w, need) ? null : { x: need.at().x, z: -44 }; if (p.y < 1) return D.T[s > 0 ? 0 : 1].state === 2 ? { x: D.sole[s][0].x, z: -36 } : null; const L = D.jelly.find((j) => j.sole === s && j.state === 2 && j.y > p.y - 0.4 && j.y < p.y + 0.6); return L ? to(L, 0.6) : p.y > 19 ? { x: s * 10.6, z: -27 } : p.y > 11.2 ? { x: s * 8.9, z: -22.4, stop: 0.6 } : null; }   /* (over the heel and down on the leg) */
    if (S.orders) { const o = S.orders.map((i) => D.O[i]).find((q) => q.state === 'on' && q.q && q.doer === w); if (!o) return null; /* nobody found it for 15 s, or two wrong ones: the arrow goes to the right thing */ { const n = o.got.length, H = o.hp && o.hp.q === o.q && o.hp.n === n ? o.hp : o.hp = { q: o.q, n, t: G.T, tries: o.tries }, t = (G.T - H.t > 15 || o.tries - H.tries > 1) && o.S.find((t) => t.item && !t.used && !t.tried && (o.q.shape === 'build' ? fits(o.q, n, t.text) : o.q.give[t.j].ok)); if (t) { const a = t.at3(); return Math.hypot(a.x - p.x, a.z - p.z) < 1.3 ? null : { x: a.x, z: a.z, stop: 1 }; } } const q = o.S[1].at3().clone().add(o.S[2].at3()).multiplyScalar(0.5); return Math.hypot(p.x - q.x, p.z - q.z) < 4 ? null : { x: q.x, z: q.z - (D.k === K0.hem ? 0.4 : 1.5) }; }
    if (S.words != null) { const T = D.words[S.words]; if (T.state !== 'ask' || T.reader === w) return null; { const h = T.help(w); if (h) return Math.hypot(h.x - p.x, h.z - p.z) < 0.9 ? null : to(h, 0.6); } if (T.near(w) >= 0) return null; const q = S.words === 0 ? { x: s * LACE.x, z: LACE.z - 2 } : S.words === 1 ? { x: 0, z: BUTTON.z - 1.2 } : D.R['brim-1'].at(0, LAMP.z - 1.2); return to(q, 1); }
    if (S.leg) { if (this.is(G, w, 'belly')) return null; const j = D['thigh' + s]; return j.state === 2 ? to(j, 0.8) : need && !this.reach(G, w, need) ? { x: s * 8, z: -15 } : null; }
    if (S.lift) { if (this.is(G, w, 'pocket')) return null; if (w === 'a') return D.feet.state && !D.sub ? { x: 2, z: -9.4 } : null; return !D.sub ? to(D.feet.at(), 1) : D.jb.state === 2 ? to(D.jb.at(), 0.6) : null; }
    if (S.hand) { const h = hs(D); if (w === 'a') return h % 2 === 0 && h < 4 && !this.is(G, w, 'palm') ? to(D.R.palm.solid, 1) : h === 4 && !this.is(G, w, 'shoulder') ? { x: 6.86, z: -1 } : null; if (h % 2 === 0) return h < 4 && Math.abs(p.x - D.feather.position.x) > 2 ? { x: D.feather.position.x, z: p.z, stop: 1 } : null; const j = h === 1 ? D.jp : D.jh; return j.state === 2 ? to(j, 0.6) : null; }
    if (S.lung) { const b = D.bel[w === 'a' ? 0 : 1]; return D.inside && !D.outT ? to(b.R.solid, 1.4) : null; }
    return S.cord && !D.ball[w] && !D.slide[w] ? { x: D.cord.along(0).x, z: -18 } : null; },
  reach(G, w, t) { const p = G.P[w].pos, q = t.at(); return Math.hypot(q.x - p.x, q.y - p.y, q.z - p.z) < t.far; },

  // how deep he may fall: below this nothing helps him up again
  low(G, w) { const D = G.data, k = D.k; return k < K0.climb ? -9 : k === K0.climb ? 1 : k <= K0.leg ? 9 : k <= K0.lift ? 13 : k === K0.pocket ? 18 : k === K0.hand ? w === 'a' && D.hs >= 1 ? 23.5 : 18 : k === K0.hem || k === K0.hand2 ? 23.5 : D.inside ? -9 : k >= K0.hat && !D.slide[w] ? 39 : -9; },

  // where he comes back when his last safe place is too deep by now
  home(G, w) { const D = G.data, k = D.k, s = SIDE[w], b = D.R.belly.solid, R = D.R[w === 'a' ? 'brim-2' : 'brim-8']; return k <= K0.climb ? null : k <= K0.leg ? { x: s * 8.9, y: 10.15, z: k === K0.lace ? -23.7 : -18.8 } : k <= K0.lift ? { x: s * 2, y: b.y + 0.2, z: b.z } : k <= K0.hand ? { x: s * 1.6, y: D.pocket.y + 0.05, z: D.pocket.z } : k <= K0.hand2 ? { x: s * 1.6, y: D.hem.y + 0.05, z: D.hem.z } : k >= K0.hat || D.hatT ? R.at(0, 0, 0.2) : null; },

  // ---------- his hands and his tool
  // {b} holds his FAN here (alone: one press is enough, so he can change over)
  blows: (G) => { const S = STEPS[G.data.k] || {}; return !!(S.lift && !G.data.sub || S.hand && hs(G.data) % 2 === 0 && hs(G.data) < 4); },
  power(G, w, on) { const D = G.data, blow = w === 'b' && this.blows(G); if (G.mode === 'solo' && blow) { if (on) D.on.b = !D.on.b; } else D.on[w] = on; G.pose(w, D.on[w] ? 'hold' : ''); if (!on || !G.mine(w)) return; const a = D.aim[w]; if (a && G.T > D.next[w]) { D.next[w] = G.T + 0.35; G.emit('shot', { w, i: a.i }); } else if (!blow) { G.sfx.click && G.sfx.click(); if (w === 'b' && D.T.some((t) => t.on && t.state === 0)) G.say('b', 'First the goo!', 900); } },
  // the thing he stands at
  thing(G, w) { const D = G.data, S = STEPS[D.k]; if (!S || !S.orders) return null; const p = G.P[w].pos; let b = null, best = 2.1; for (const i of S.orders) { const o = D.O[i]; if (o.state === 'on' && o.q && o.doer === w) for (const t of o.S) { if (!t.item || t.used || t.tried) continue; const q = t.at3(), d = Math.hypot(q.x - p.x, q.z - p.z); if (Math.abs(q.y - p.y) < 1.6 && d < best) { best = d; b = { o: i, n: t.n, t }; } } } return b; },
  cordNear(G, w) { const D = G.data, p = G.P[w].pos, c = D.cord.along(2); return !!STEPS[D.k].cord && !D.over && !D.slide[w] && Math.hypot(c.x - p.x, c.z - p.z) < 3.6; },
  grab(G, w) { const D = G.data; if (!STEPS[D.k] || D.over) return false; { const n = STEPS[D.k].words; if (n != null && D.words[n].grab(w)) return true; } const t = this.thing(G, w); if (t) { if (G.T > D.next[w]) { D.next[w] = G.T + 0.8; G.emit('do', { w, o: t.o, n: t.n }); } return true; } { const o = (STEPS[D.k].orders || []).map((i) => D.O[i]).find((x) => x.state === 'on' && x.q && x.q.ask.sound && (x.reader === w || G.mode === 'solo')); if (o) { sayAsk(o.q, { tap: true }); return true; } }   /* (a task for the ear: once more) */ if (this.cordNear(G, w)) { G.emit('slide', { w }); return true; } return false; },

  update(G, dt) {
    const D = G.data, T = G.T, P = G.P, S = STEPS[D.k], GI = D.GI; if (!S) return;
    // the shots arrive: goo makes puddles, air makes jellies
    D.shots = D.shots.filter((s) => { if (T < s.t0 + s.secs) return true; const st = s.w === 'a' ? 1 : 2; s.t.L.forEach((j, n) => { j.state = st; j.t = 9; j.born = T + n * 0.09; }); G.snd.play(st === 1 ? 'splash' : 'boing'); if (st === 2) G.points(10 * Math.min(3, s.t.L.length), s.t.at()); this.cards(G); return false; });
    for (const w of WHO) { const p = P[w];
      // the ring he can hit: the nearest one that needs his tool
      let b = null, best = 1e9; if (!p.out && !D.duel.on) for (const t of D.T) if (t.on && t.state === (w === 'a' ? 0 : 1) && !(t.busy > T)) { const q = t.at(), d = Math.hypot(q.x - p.pos.x, q.y - p.pos.y, q.z - p.pos.z); if (d < t.far && d < best) { best = d; b = t; } } D.aim[w] = b;
      const g = D.near[w] = this.thing(G, w); if ((g && g.t) !== D.ear[w]) { D.ear[w] = g && g.t; if (g && g.t.item.sound && G.mine(w)) show.say(g.t.item.sound); }   /* (a loudspeaker says its word as soon as he stands there) */ const h = (b || w === 'b' && this.blows(G) ? 'p' : '') + (g || this.cordNear(G, w) || S.words != null && D.words[S.words].state === 'ask' && D.words[S.words].reader !== w && D.words[S.words].near(w) >= 0 ? 'g' : ''); D.hot[w] = h; G.hot(w, 'power', h.includes('p')); G.hot(w, 'grab', h.includes('g'));
      if (!G.mine(w) || p.far) continue; this.glide(G, w); if (D.slide[w] && !D.ball[w]) this.down(G, w); if (p.out || p.held) continue;
      // his last safe place on the narrow ledges, and how deep he may fall
      if (p.ground && p.on && p.on.kind === 'field' && !p.on.frame) { const s = p.on, c = Math.cos(s.yaw), n = Math.sin(s.yaw), dx = p.pos.x - s.x, dz = p.pos.z - s.z, u = dx * c - dz * n, v = dx * n + dz * c, at = (u, v, o) => o.set(s.x + u * c + v * n, p.pos.y, s.z - u * n + v * c), a = Math.max(0, s.w / 2 - 0.6), b = Math.max(0, s.d / 2 - 0.7); at(cl(u, -a, a), cl(v, -b, b), p.safe); p.safe.y = s.y; p.so = null; if (s.rim) { const e = s.w / 2 - 0.1, f = s.d / 2 - 0.1; if (Math.abs(u) > e || v < -f) at(cl(u, -e, e), Math.max(v, -f), p.pos); } }   /* (a rim: nobody walks off a narrow ledge, he has to jump) */ if (p.ground) { const y = this.low(G, w); if (p.pos.y > y || y > 38) D.low[w] = Math.max(y, p.pos.y - 3.2); else D.low[w] = -9; } if (!p.ground && !p.pull && !D.fl[w] && D.low[w] > 0 && p.pos.y < D.low[w]) { const f = G.W.floor(p.pos.x, p.pos.y, p.pos.z); if (!f || f.y < this.low(G, w)) { if (p.safe.y < this.low(G, w)) { const h = this.home(G, w); if (h) { p.so = null; p.safe.set(h.x, h.y, h.z); } } G.back(w); } }
      // a jelly under him
      if (T - D.jt[w] > 0.45 && p.vel.y <= 0.6) for (const j of D.jelly) { if (j.state !== 2 || !j.high || T < (j.born || 0) + 0.3) continue; const q = j.at(), dy = p.pos.y - q.y; if (dy < -0.3 || dy > 1 || Math.hypot(q.x - p.pos.x, q.z - p.pos.z) > j.r) continue; const u = j.up && p.hold ? j.up : j; D.jt[w] = T; this.fly(G, w, u.high, u.to, j.bow); G.emit('boing', { w, j: j.i, up: u !== j ? 1 : 0 }); break; }
    }
    // the belly: his feet are glued, he blows, it goes up
    if (S.lift) { const q = D.feet.at(), me = P.b, in_ = Math.hypot(me.pos.x - q.x, me.pos.z - q.z) < 1.6 && me.pos.y > 14, own = G.mine('b') && !me.far; D.blow = !D.sub && D.on.b && in_ && D.feet.state === 1; if (own && D.blow) me.vel.x = me.vel.z = 0; if (own && D.on.b && !D.sub && !D.feet.state && me.ground) { me.vel.z -= 14 * dt; if (T > (D.slip || 0)) { D.slip = T + 2.5; G.say('b', 'Help! I need GOO!', 1600); } } D.deep = cl(D.deep + dt * (D.blow ? 0.5 : -0.22)); } else { D.blow = false; D.deep = cl(D.deep - dt * 0.4); } GI.deep = D.deep;
    // the hand: it follows the feather
    D.fan = false; if (S.hand) { const s = hs(D), near = Math.abs(P.b.pos.x - D.feather.position.x) < 2.7 && P.b.pos.y > 18, up = this.is(G, 'a', 'palm'); D.fy = (s < 2 ? D.pocket.y : D.hem.y) + 3.4; D.fan = D.on.b && near && up && (s === 0 || s === 2); if (D.fan) D.hs = Math.min(s === 0 ? 1 : 2, D.hs + dt * 0.42); if (D.on.b && near && s % 2 === 0 && s < 4 && !up && T > (D.slip || 0)) { D.slip = T + 2.5; G.say('b', 'Wait for {a}!', 1300); } }
    if (D.k >= K0.pocket && D.k <= K0.hand2) { const u = D.hs < 1 ? sm(D.hs) : 1 + sm(D.hs - 1), i = Math.min(1, Math.floor(u)), f = u - i, a = HAND[i], b = HAND[i + 1], o = 1.4 * Math.sin(PI * f); GI.hand(1, [mix(a[0], b[0], f) + o * 0.6, mix(a[1], b[1], f), mix(a[2], b[2], f) - o], { palm: 'up', open: 1, secs: D.hs > 0 ? 0.35 : 1.4 }); D.handOn = true; } else if (D.handOn && T - D.t0 > 2.5) { GI.hand(1, null); D.handOn = false; }
    // the lungs: one of the two bellows rises under whoever stands on it. He jumps: it goes down, the other one rises
    if (S.lung && D.inside) { D.bel.forEach((b, i) => { const s = b.R.solid, on = (w) => Math.abs(P[w].pos.x - s.x) < 1.9 && Math.abs(P[w].pos.z - s.z) < 1.6 && P[w].pos.y > P0.lung.y + 0.7; if (WHO.some((w) => on(w) && P[w].ground)) b.till = T + 0.8; b.to = D.up === i && !D.outT && T < (b.till || 0) ? 2.2 : 0.5;   /* (only under feet that stand on it: it never rises through somebody who is still in the air) */ for (const w of WHO) { if (!G.mine(w) || P[w].far) continue; const p = P[w], q = D.fall[w]; if (!p.ground) { if (on(w)) q.t += dt; } else { if (on(w) && q.t > 0.25 && b.h > 1.7 && D.up === i && !D.outT && T > (q.n || 0)) { q.n = T + 0.5; G.emit('pump', { i }); } } } }); for (const w of WHO) if (P[w].ground) D.fall[w].t = 0; }
    // he sleeps: every nine seconds a finger, a lid or a foot (not while they climb the foot) twitches
    { const n = Math.floor(T / 9.1); if (n !== D.tw) { if (D.tw != null && D.k > K0.climb && !D.over) GI.twitch(); D.tw = n; } }
    // he mumbles the order, deep and slow: now, and again every six seconds
    if (S.orders) for (const i of S.orders) { const o = D.O[i], u = (T - o.t0 - 0.5) % 6, n = Math.floor(u / 0.17); if (o.state === 'on' && o.q && u >= 0 && n < 7 && n !== o.mu) { o.mu = n; G.snd.play('letter', [2, 4, 1, 3, 0, 2, 0][n], { rate: 0.36, vol: 0.6 }); } }
    if (S.words === 2 && !D.words[2].open) { const q = D.words[2], u = (T - (q.state === 'ask' ? q.t0 : D.t0) - 0.3) % 6, n = Math.floor(u / 0.17); if (u >= 0 && n < 7 && n !== D.mu) { D.mu = n; G.snd.play('letter', [1, 3, 2, 4, 0, 3, 1][n], { rate: 0.36, vol: 0.6 }); } }   // (his dream)
    // the cord
    D.cord.pull += ((D.over || D.ball.a && D.ball.b ? 1 : D.ball.a || D.ball.b ? 0.3 + 0.08 * Math.sin(T * 6) : 0) - D.cord.pull) * (1 - Math.exp(-6 * dt));
    // the sneeze threw him past the hat: nobody stays behind on the legs
    if (D.k === K0.lung && D.hatT && T - D.hatT > 3) for (const w of WHO) if (G.mine(w) && !P[w].far && !P[w].held && P[w].ground && !this.is(G, w, 'hat')) { D.missed = (D.missed || 0) + 1; G.put(w, this.home(G, w), 0); }
    D.lost.tick(dt); if (!G.host) return; if (G.mode === 'solo') this.alone(G, S);
    // ---------- only the host: is the step done?
    // the next order: the task is made here and goes whole into the event. Alone the one who is steered does it at his own place, one order after the other
    if (S.orders && G.mode === 'solo') for (const i of S.orders) { const o = D.O[i]; if (o.state !== 'on' || !o.q || o.doer === G.active) { o.wr = 0; continue; } if ((o.wr = (o.wr || 0) + dt) > 0.4 && T - (o.sent ?? -9) > 1) { o.wr = 0; o.sent = T; G.emit('ask', { i, w: G.active, s: ALONE[G.active][i], q: o.q }); } }
    if (S.orders) for (const i of S.orders) { const o = D.O[i], solo = G.mode === 'solo'; if (o.q || T - (o.sent ?? -9) < 2 || solo && S.orders.some((j) => j < i && !(D.O[j].state === 'done' && T - D.O[j].end > 1.7))) continue; o.sent = T; const w = solo ? G.active : o.who; G.emit('ask', { i, w, s: solo ? ALONE[w][i] : i, q: G.task(ASK[i][0], { n: ASK[i][1], max: 24 }) }); }
    const go = (ok) => { if (ok && T - D.sent > 0.8 && T - D.t0 > 0.3) { D.sent = T; G.emit('step', { k: D.k + 1 }); } }, sub = (ok, k) => { if (ok && D.sub === k - 1 && T - (D.ss || -9) > 0.6) { D.ss = T; G.emit('sub', { k }); } }, all = (id) => WHO.every((w) => this.is(G, w, id));
    if ((S.lift || S.hand) && T > (D.sy || 0)) { D.sy = T + 1; G.emit('sync', { d: +D.deep.toFixed(3), h: +D.hs.toFixed(3) }); }
    if (S.sole) go(D.T[0].state === 2 && D.T[1].state === 2); else if (S.climb) go(all('leg')); else if (S.orders) go(S.orders.every((i) => D.O[i].state === 'done' && T - D.O[i].end > 1.1)); else if (S.words != null) { const q = D.words[S.words]; go(q.open && T - q.end > (S.words === 1 ? 1.5 : 1.2)); } else if (S.leg) go(all('belly'));
    else if (S.lift) { sub(this.is(G, 'a', 'pocket') && P.a.pos.z > -10.2 && Math.abs(P.a.pos.x) < 5.2, 1); go(D.sub && all('pocket')); }
    else if (S.hand === 1) { sub(D.hs >= 1, 1); go(D.sub === 1 && this.is(G, 'b', 'hem')); }
    else if (S.hand) { sub(D.hs >= 2, 1); sub(this.is(G, 'b', 'shoulder'), 2); go(D.sub === 2 && all('shoulder')); }
    else if (S.lung || S.up) go(D.hatT && all('hat'));
    else if (S.cord) { for (const w of WHO) if (D.slide[w] && !D.ball[w] && P[w].ground && Math.abs(P[w].pos.y - D.R.ball.solid.y) < 0.8 && T - (D.bt || -9) > 0.4) { D.bt = T; D.two = T; G.emit('ball', { w }); } if (D.ball.a && D.ball.b && !D.over && T - D.two > 0.7) { D.two = T + 1; G.emit('done', {}); } }
  },

  draw(G, rdt) {
    G.data.film.tick(rdt);   /* (first of all: when the first film ends in this picture, everything below already chooses its near and far forms for the two lenses) */
    const D = G.data, T = G.T, cams = D.cams = window.TT.view().map((v) => v.cam); D.GI.sort(cams); D.teach.draw(rdt); faceKey(G, !D.first || !!D.needed || D.k > K0.leg);
    // the lens: on the bench as always, on him it looks straight at him
    for (const w of WHO) { const to = this.eye(G, w); if (to || D.eye[w]) G.look(w, to); D.eye[w] = !!to; }
    // jellies and rings
    for (const j of D.jelly) { const g = j.g, age = T - (j.born || 0), on = j.state > 0 && age > 0; if (g.visible !== on) g.visible = on; if (!on) continue; j.t += rdt; if (j.state === 1) { const s = sm(age / 0.25); g.scale.set(s * 1.05, 0.1 * s + 0.02, s * 1.05); } else { const u = cl(age / 0.45), k = 1 - Math.pow(1 - u, 3), b = jellyBeat(cl(j.t / 0.7)), w = 1 + 0.025 * Math.sin(T * 3 + j.i), o = u < 1 ? 1 + 0.25 * Math.sin(PI * u) : 1; g.scale.set(b[0] * (0.95 + 0.05 * k) / w, Math.max(0.1, k) * b[1] * w * o, b[2] * (0.95 + 0.05 * k) / w); } }
    for (const t of D.T) { const m = t.m, on = t.on && t.state < 2 && !(t.busy > T); m.visible = on; if (!on) continue; const q = t.at(); m.material = D.aim[t.state ? 'b' : 'a'] === t ? D.mats.way : D.mats.use; m.position.set(q.x, q.y + (t.s > 1.4 ? 0.5 : 0.35), q.z); m.scale.setScalar(t.s * (1 + 0.08 * Math.sin(T * 5))); }
    // goo and air on their way
    { const n = { a: 0, b: 0 }, next = (w) => D.ammo[w][n[w]] && D.ammo[w][n[w]++]; for (const s of D.shots) { const u = cl((T - s.t0) / s.secs), q = s.t.at(), k = s.w === 'a' ? 1 : 3; for (let i = 0; i < k; i++) { const m = next(s.w); if (!m) break; const v = cl(u - i * 0.09); m.visible = v > 0; m.position.lerpVectors(s.from, q, v); m.position.y += Math.sin(PI * v) * (s.w === 'a' ? 1.6 : 0.4); m.scale.setScalar(s.w === 'a' ? 1 + 0.2 * Math.sin(T * 30) : 0.5 + v * 1.4); if (s.w === 'b') m.lookAt(q); } }
      if (D.blow || D.fan) { const p = G.P.b.pos, e = D.blow ? D.GI.at('mouth', [0, 0, -0.5]) : D.feather.position; for (let i = 0; i < 4; i++) { const m = next('b'); if (!m) break; const v = (T * 1.6 + i / 4) % 1; m.visible = true; m.position.set(mix(p.x, e.x, v), mix(p.y + 1.2, e.y, v), mix(p.z, e.z, v)); m.scale.setScalar(0.5 + v * 1.5); m.lookAt(e); } } for (const w of WHO) for (let i = n[w]; i < D.ammo[w].length; i++) D.ammo[w][i].visible = false; }
    // the things of the orders
    for (const S of D.sets) for (const t of S) { t.k += ((t.off || t.tried && T - t.no > 0.9 ? 0 : 1) - t.k) * (1 - Math.exp(-9 * rdt)); if (!t.g.visible) continue; const u = T - t.at, on = t.used, near = WHO.some((w) => D.near[w] && D.near[w].t === t), h = t.m.parent; t.big += ((near ? 1 : 0) - t.big) * (1 - Math.exp(-10 * rdt)); h.scale.setScalar(Math.max(0.001, (1 + 0.12 * t.big) * t.k)); h.rotation.z = T - t.no < 0.6 ? 0.14 * Math.sin((T - t.no) * 34) * (1 - (T - t.no) / 0.6) : 0;
      if (t.kind === 'wheel') t.m.rotation.z = on ? u * 3 : u < 0.5 ? 0.6 * Math.sin(u * 12) : 0; else if (t.kind === 'button') t.m.scale.y = 1 - 0.5 * (u < 0.35 ? Math.sin(PI * u / 0.35) : on ? 0.6 : 0); else if (t.kind === 'rope') for (const q of t.parts[0]) q.scale.y = 1 + (u < 0.6 ? 0.35 * Math.sin(PI * u / 0.6) : on ? 0.2 : 0); else for (const q of t.parts[0]) q.scale.setScalar(on ? 1 : 0.001); }
    for (const c of D.cog) if (c.open != null) { const u = sm((T - c.open) / 1.4); c.g.rotation.z = u * 5 * c.s; c.g.position.x = c.s * (8.2 + 9 * u); c.g.position.y = 13.5 - 6 * u * u; c.g.visible = u < 1; }
    if (D.feather.visible) { const f = D.feather, y = (D.fy || D.pocket.y + 3.4) + (D.fan ? 0.9 : 0); f.position.x += (D.feX(T) - f.position.x) * (1 - Math.exp(-6 * rdt)); f.position.y += (y + 0.25 * Math.sin(T * 1.9) - f.position.y) * (1 - Math.exp(-3 * rdt)); f.position.z = D.pocket.z - 1.5; f.rotation.set(0.3 * Math.sin(T * 1.3), 0.4 * Math.sin(T * 0.7), 0.5 + 0.35 * Math.sin(T * 1.5)); }
    for (const c of D.catch) { c.g.visible = c.on && T > c.from; if (c.g.visible) { c.g.rotation.y += rdt * 2; c.g.position.y = 0.4 + 0.25 * Math.abs(Math.sin(T * 4)); } }
    D.wordDraw(rdt); this.tag(G, rdt); this.cordHide(G); this.far(G); this.line(G); D.guide.draw(rdt); D.lost.draw(rdt); const at = [G.P.a.pos, G.P.b.pos]; D.K.update(rdt, at, cams); D.K2.update(rdt, at, cams); D.bips.update(rdt, { t: T, people: [G.P.a, G.P.b], cams }); },
  // the lens on him: always a little over what stands behind (toe, belly, fingers), and it looks along the way
  eye(G, w) { const D = G.data, p = G.P[w].pos, y = p.y, z = p.z, low = STEPS[D.k] && STEPS[D.k].words != null ? (D.k === K0.lace ? 0.31 : 0.18) : 0, to = (pitch, x = 0, d = 10) => ({ x: p.x + x, z: z + d, pitch, low });   /* (low: on a small picture the words hang lower, under the card) */ if (D.inside) return to(0.32); if (D.slide[w]) return to(0.06); if (y < 1.8 && z < -30) return null; if (y > 39) return to(0.4); if (z < -31.4) return to(mix(0.04, 0.5, sm((y - 15) / 4))); if (y > 31) return D.k <= K0.lung && !D.outT ? to(0.1, -SIDE[w] * 12, 8) : to(0.4); if (y > 14.2 && z > -21) return D.k === K0.button ? to(0.42, -p.x * 0.42) : to(0.86); if (z < -21.4 && D.k === K0.lace) return to(1.2); if (z < -22) return to(1.04); return to(mix(1.02, 0.66, sm((z + 22) / 7))); },
  // the cord hangs between a lens and its player: it is not drawn until the way is free
  cordHide(G) { const D = G.data, R = D.cord.root; let hit = false; if (D.k >= K0.leg && D.k < K0.hat && !G.S.wide && !G.S.film && !D.inside) { const y = D.R.ball.solid.y, more = R.visible ? 0 : 0.9, q = this.dir = this.dir || V(); for (const v of window.TT.view()) { const a = v.cam.position, p = G.P[v.who].pos, c = D.cord.along(a.y > y ? cl(D.cord.last.y - a.y, 0, 20) : 20), dx = p.x - a.x, dz = p.z - a.z, u = cl(((c.x - a.x) * dx + (c.z - a.z) * dz) / (dx * dx + dz * dz || 1)), h = a.y + (p.y + 1 - a.y) * u; if (Math.hypot(a.x + dx * u - c.x, a.z + dz * u - c.z) < (h < y + 2.2 && h > y - 1.4 ? 2.3 : 0.8) + more && h > y - 1.4) hit = true; if (a.y > y - 2.5 && Math.hypot(c.x - a.x, c.z - a.z) < 5.4 + more) { v.cam.getWorldDirection(q); if ((c.x - a.x) * q.x + (c.z - a.z) * q.z > -0.5) hit = true; } } } if (R.visible === hit) R.visible = !hit; },
  // the line between the two pictures is the cord of his lamp: it swings slowly, a little more than 1 % to each side. In the lungs it is his skin
  line(G) { const D = G.data, c = D.cut = D.cut || document.getElementById('ttCut'); if (G.mode !== 'split' || !c || G.S.film) return; const k = D.inside ? 'skin' : 'cord', s = c.style; if (s.getPropertyValue('--w') !== k) { s.setProperty('--w', k); s.background = k === 'skin' ? 'linear-gradient(90deg, #a8475c, #ff9aa6 45%, #ffb9b4 55%, #a8475c)' : 'repeating-linear-gradient(160deg, #2f7a66 0 15px, #f7e6c2 15px 30px)'; s.boxShadow = k === 'skin' ? '0 0 16px rgba(150,50,70,.75)' : '0 0 10px rgba(40,30,20,.45)'; s.borderRadius = '3px'; } G.split({ k: 0.5 + 0.0115 * Math.sin(G.T * 2 * PI / 4.2), secs: 0.4 }); },
  // what belongs to another part of the way is not drawn
  far(G) { const D = G.data, k = D.k, lo = Math.min(G.P.a.pos.y, G.P.b.pos.y); D.sets.forEach((S, i) => { const on = i < 2 ? k > K0.lace && k <= K0.lift : i === 2 ? k >= K0.lift && k <= K0.hand : i === 3 ? k >= K0.pocket && k <= K0.hem : k >= K0.lung; for (const t of S) t.g.visible = on && t.k > 0.02; }); for (const q of D.lost.list) { const on = !D.lost.off && (q.p.z > 50 ? !!D.inside : lo < 9 && k < K0.lift); if (q.state !== 'free') { q.root.visible = on; for (const m of q.plates) m.m.visible = on; } else if (!on) q.root.visible = false; } },
  end(G) { const D = G.data; D.teach.stop(); if (D.film) D.film.stop(); if (D.cut) for (const n of ['--w', 'background', 'box-shadow', 'border-radius']) D.cut.style.removeProperty(n); },
};
