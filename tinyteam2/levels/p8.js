// TINY TEAM 2 · planet 8 · THE GRUMPY CLOCKWORK (Coder 1, 24 Dec 2026), the last one: a clock robot as high as a house, his moustache is the two hands of the clock. ONE idea: his face is the counter. Every right answer moves his hands one hour on, TWELVE RIGHT ANSWERS = TWELVE O'CLOCK and time runs forward again.
// It has no words of its own: all four shapes come from the lesson (G.task: build, match, pick, share; lesson.js), what was wrong on the way comes back here (again: 1). The figures on his face are only the counter.
//   round 1 GRUMPY    the gate (1) · he throws cushions, they carry the pieces: throw them back in the right order (2) · TICK … no weight (planet 1): two lost wheels float about, each fits to one golden ring (3, 4) · on his waist: one has the question, the other one turns the answers with a wheel, the bell = this one (5, 6)
//   round 2 PUZZLED   he shakes them off, the book folds (planet 3), wheels roll down the pages, three cuckoo boxes (7) · the pages: a line for each of them, the other one turns the words (8, 9)
//   round 3 GIGGLING  he hops: goo on his feet when they are down, the cuckoo asks (10), the fan tickles him, goo + air = jelly (planet 6) · on his waist again (11, 12)
//   the bells         twelve strikes, a jump on a strike sends up a firework, he dances with everybody. Whoever is late sees them too: when the time runs out his hands run to twelve by themselves
// Nothing hurts here: a cushion, a wheel, a stamp = dizzy for a moment. The place and he: clockwork.js · gate, boxes, springs: clockwords.js · how a task looks: shared/future/tasktags.js · the test player: tests/bot-p8.js
import * as THREE from '/penalty/lib/three.module.min.js';
import * as FUTURE from '/shared/future/future.js?v=1';
import { ready } from '../words.js?v=8';
import { askHtml, itemOf, fits, showRight, makeTags } from '/shared/future/tasktags.js?v=3';
import { show } from '/shared/future/show.js?v=3';
import { check } from '/shared/future/lesson.js?v=3';
import { place, load, COL, PLACES as P0 } from './clockwork.js?v=4';
import { makeLost, freed } from '../lost.js?v=14';
import { kitGate, plainLight } from '/shared/future/gatekit.js?v=3';
import { makeGuide } from '/shared/future/guide.js?v=2';
import { puffTo } from '/shared/future/mate.js?v=2';
import { makeBips } from '/shared/future/bips.js?v=1';
import { makeWords, tint } from './clockwords.js?v=8';
import { makeFilms, loadFilms } from './clockfilm.js?v=7';
import { makeLight } from './clocklight.js?v=1';
import { makeTeacher } from '/shared/future/teach.js?v=3';
import { SAVE, store } from '../save.js?v=2';
import { says as tells, small, faceKey, noNudge } from './calm.js?v=1';
const GOO = '<svg viewBox="0 0 24 24"><path d="M12 2.500c3.200 4.600 5.500 7.700 5.500 11a5.500 5.500 0 0 1-11 0c0-3.300 2.300-6.400 5.500-11z" fill="currentColor"/><path d="M3 21.500c2-2 4 0 6-1s3 1 5 .5 4.500-1 7 .5" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round"/></svg>', FAN = '<svg viewBox="0 0 24 24"><path d="M2 9h12a3 3 0 1 0-3-3M2 13h17a3 3 0 1 1-3 3M2 17h8a2.500 2.500 0 1 1-2.500 2.500" fill="none" stroke="currentColor" stroke-width="2.300" stroke-linecap="round"/></svg>';
const POW = { a: { id: 'glue', name: 'GOO', icon: GOO }, b: { id: 'wind', name: 'FAN', icon: FAN } };
const PI = Math.PI, WHO = ['a', 'b'], SIDE = { a: 1, b: -1 }, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, k) => a + (b - a) * k, NAME = { a: '{A}', b: '{B}' };
const FLY = 1.35, LIE = 20, RING = 8.5, SECS = 2.6, TICKLE = 2.6, HUES = Object.keys(COL);
const NUM = ['ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN', 'ELEVEN', 'TWELVE'];
// where the two wheels turn the answers: his waist or the pages of the folded book
const TIMES = [{ at: 'deck' }, { at: 'deck' }, { at: 'page' }, { at: 'deck' }, { at: 'deck' }];
// what a step asks for (a text of any length has room here; the pieces on the cushions are short)
const TASK = (S) => (S.pillow ? ['build', { n: 5, max: 18, again: 1 }] : S.float ? ['match', { n: 2, max: 90, again: 1 }] : S.time === 2 ? ['share', { n: 2, max: 90, again: 1 }] : ['pick', { n: 4, max: 90, again: 1 }]);
// where the cushions come down: before the one who plays (with two in turn before the one and the other), near and far, so that no label covers another one. Not nine metres to the side: on an upright phone nobody saw them, the card said "Throw it back" and there was nothing to throw
const CLOSE = [[-1.7, 0], [3.4, 2.9], [0, 2.9], [1.7, 0], [-3.4, 2.9]], seats = (G, w) => { const p = G.P[w].pos, x = cl(p.x, -5.5, 5.5), z = cl(p.z + 2.6, -11, -8.2); return CLOSE.map(([a, b]) => ({ x: x + a, z: z + b })); };
// the answers one can turn to · which one stands there first (a wrong one, if there is one: the bell alone is no answer) · one side of a pair as an item for show.js
const answers = (q) => (q.rows ? q.parts : q.give) || [], begin = (q) => { const W = answers(q).flatMap((x, i) => ((q.rows ? check(q, [0, x.t]) : x.ok) ? [] : [i])); return W.length ? W[Math.floor(Math.random() * W.length)] : 0; }, side = (x) => (x.pic ? (show.pic(x.pic) ? { pic: show.pic(x.pic), t: '' } : { t: x.pic }) : x.sound ? { sound: x.sound } : { t: x.t });
const live = () => !(window.TT && window.TT.S && window.TT.S.redo);   // (after a reload the old events run once more: nothing is said or shown for them)
// where a lost wheel floats (his front is -z)
export const LOST = [{ at: [1.2, 7.4, 14.6] }, { at: [0.4, 16.6, 4.6] }, { at: [0, 1.0, 1.3] }, { at: [8.4, 4.6, 4.6] }, { at: [3.2, 3.4, -1.4] }, { at: [-2.6, 1.6, -0.6] }];   // (the last two: the first visit, before him where one sees them on an upright phone, not above his head and not behind him)
// (to = the hour on his face when the step is done)
const STEPS = [{ way: 1 }, { words: 0, to: 1 }, { wake: 1 }, { pillow: 1, to: 2 }, { float: 1, to: 4 }, { time: 0, to: 5 }, { time: 1, to: 6 }, { shake: 1 }, { roll: 1 }, { words: 1, to: 7 }, { time: 2, to: 9 }, { flat: 1 }, { hop: 1 }, { words: 2, to: 10 }, { tickle: 1 }, { jelly: 1 }, { time: 3, to: 11 }, { time: 4, to: 12 }, { bells: 1 }], nth = (f) => STEPS.findIndex(f);
const K0 = { gate: nth((s) => s.words === 0), wake: nth((s) => s.wake), pillow: nth((s) => s.pillow), float: nth((s) => s.float), t0: nth((s) => s.time === 0), shake: nth((s) => s.shake), roll: nth((s) => s.roll), box: nth((s) => s.words === 1), t2: nth((s) => s.time === 2), flat: nth((s) => s.flat), hop: nth((s) => s.hop), bird: nth((s) => s.words === 2), tickle: nth((s) => s.tickle), jelly: nth((s) => s.jelly), t4: nth((s) => s.time === 3), t5: nth((s) => s.time === 4), bells: nth((s) => s.bells) };

let G0 = null;
export default {
  id: 'l8', name: 'THE GRUMPY CLOCKWORK', room: 'space', sky: ['clock', { turn: 180 }], area: { x: -30, z: -84, w: 60, d: 162 }, time: 480, stars: [700, 1200, 1700], how: 'The big clock is not happy. Twelve right answers make him happy!', get last() { const n = freed(); return `${n ? `You freed ${n} ${n > 1 ? 'Bips' : 'Bip'}. ` : ''}Thank you for playing together!`; },
  pics: [{ face: 'me' }, { img: '/tinyteam2/pics/l8-1.jpg', say: 'He is so grumpy!' }, { img: '/tinyteam2/pics/l8-2.jpg', say: 'Make it twelve!' }],   // (the page before the first visit: shared/future/firstpage.js)
  powers: POW, at: P0.start, steps: STEPS, times: TIMES, K0,
  load: (G) => Promise.all([ready(), load(G), loadFilms(G)]),
  build(G) {
    G0 = G; const D = G.data; Object.assign(D, { k: -1, t0: 0, sent: -9, on: { a: false, b: false }, next: { a: 0, b: 0 }, hot: { a: '', b: '' }, bumped: { a: -9, b: -9 }, fl: { a: null, b: null }, jt: { a: -9, b: -9 }, eye: { a: false, b: false }, rings: [], C: [], q: null, r: 'a', ph: '', row: 0, cur: 0, out: [], used: [], done: [], tries: 0, tq: 0, rt: -99, hour: 0, hourT: -99, wst: [0, 0], by: [null, null], car: { a: null, b: null }, ring: [null, null], ringT: [-9, -9], order: [0, 1], spot: [0, 1], stay: { a: [-1, 0], b: [-1, 0] }, up: 0, upT: -99, foot: [false, false], tick: 0, shots: [], fires: {}, aid: { a: false, b: false }, miss: { a: 0, b: 0 }, knock: { a: 0, b: 0 }, hitT: { a: 0, b: 0 } });
    for (const w of WHO) { G.P[w].held = false; G.P[w].lift = 0; } G.deep = -5; G.view = { ...G.view, dist: 9.2, high: 2.2, pitch: 0.16, turn: 0.6, reach: 1.3 }; D.view = { ...G.view };
    const F = place(G, D), half = (o, s) => { F.group(s).add(o); return o; }, him = D.him; him.mood = 'sleepy'; D.half = half; D.light = makeLight(G); D.near = 0; const m3 = (c, k = 'colour') => FUTURE.material(k, { color: c });
    // the word gate
    { const g = D.gate = kitGate(G, D.K2, { x: 0, y: 0, z: P0.gate, near: 7, wall: 8, points: [100, 40], neutral: true, color: 0x6a76c8, wallColor: 0xdcd6ee }); g.T.asked = true; for (const s of [1, -1]) G.box({ x: s * 5.6, y: 0, z: P0.gate, w: 3.4, h: 6, d: 1.2, mesh: false, cam: false }); }
    D.strike = (text) => this.strike(G, (STEPS[D.k] || {}).to, text); makeWords(G, D, (n) => D.k === [K0.gate, K0.box, K0.bird][n]);
    // cushions, their shadows, the rings of his stamp, the rolling wheels
    { const s = new THREE.CircleGeometry(1, 24).rotateX(-PI / 2), r = new THREE.TorusGeometry(1, 0.05, 5, 56).rotateX(PI / 2), dark = new THREE.MeshBasicMaterial({ color: 0x1c2360, transparent: true, opacity: 0.34, depthWrite: false });
      for (let i = 0; i < 8; i++) { const m = D.K.thing('cushion', { colour: COL[HUES[i % 4]] }), q = new THREE.Mesh(s, dark); m.visible = q.visible = false; q.userData.noCast = true; G.add(m); G.add(q); D.C.push({ m, q, j: -1, on: false, t0: -99 }); }
      D.rm = Array.from({ length: 3 }, () => { const m = new THREE.Mesh(r, m3(0xffc24a, 'glow')); m.visible = false; m.userData.noCast = true; m.frustumCulled = false; G.add(m); return m; });
      D.wm = Array.from({ length: 10 }, (_, i) => { const h = D.K.thing('roller', { colour: COL[HUES[i % 4]] }); h.visible = false; half(h, i < 5 ? 1 : -1); return { h, t: h.getObjectByName('roller-wheel'), on: false, x: 0, z: 0, t0: 0 }; }); }
    // help for a small child: a golden ring round the right cushion, in the own picture only
    D.aidR = {}; for (const w of WHO) { const m = new THREE.Mesh(new THREE.TorusGeometry(1.3, 0.1, 6, 36).rotateX(PI / 2), m3(0xffc24a, 'glow')); m.visible = false; m.userData.noCast = true; G.add(m); G.only(w, m); D.aidR[w] = m; }
    // the two lost wheels of his hands, both golden: only the words say which one fits to which ring
    D.lw = [0, 1].map(() => { const g = new THREE.Group(), q = D.deck.h.w.clone(); q.position.set(0, 0, 0); q.scale.setScalar(1.7); tint(q)(0xffc24a); g.add(q); g.visible = false; G.add(g); return g; });
    // the words: at the cushions (one for each piece), at the lost wheels, at the golden rings, and the answer that stands at the wheels now
    { const TG = D.TG = makeTags(G), put = (s, v) => (D.F.k > 0.001 ? v.applyMatrix4(D.F.mat(s)) : v); D.cT = Array.from({ length: 6 }, (_, j) => TG.add({ clamp: false, up: j % 2 ? 1.5 : 0.8, at: (v) => { const c = D.C.find((c) => c.on && !c.back && c.j === j); if (c) v.copy(c.m.position); } }));
      D.wT = [0, 1].map((i) => TG.add({ up: 1.1, at: (v) => v.copy(D.lw[i].position) })); D.gT = ['h', 'm'].map((k) => TG.add({ up: 0.7, at: (v) => v.set(D.deck[k].x, D.deck[k].y + 1.3, D.deck[k].z) })); D.tag = TG.add({ up: 0.5, at: (v) => { if ((TIMES[(STEPS[D.k] || {}).time] || TIMES[0]).at === 'deck') return v.set(0, P0.deck.y + 1.7, P0.deck.z - 0.35); const s = SIDE[this.turner(G)]; return put(s, v.set(s * P0.page.x, 1.9, P0.page.z)); } }); }
    // his two hands on the wheel he turns: the hands of touch.js round our wheel (its own picture stays away)
    D.touch = {}; D.hold = { a: null, b: null }; for (const w of WHO) { const t = G.FIG.thing('wheel', w); t.mesh.visible = false; G.add(t.mesh); D.touch[w] = t; }
    // goo and air: his feet, the two jellies
    { const goo = 0x8b45f0, pud = new THREE.SphereGeometry(1, 20, 10).scale(1, 0.16, 1), jel = new THREE.SphereGeometry(1, 22, 14).translate(0, 0.9, 0).scale(1.25, 0.6, 1.25), ring = new THREE.TorusGeometry(1.15, 0.08, 6, 30).rotateX(PI / 2); D.gooF = [0, 1].map((i) => { const m = new THREE.Mesh(pud, m3(goo)); m.scale.set(1.5, 1, 1.9); m.position.set(i ? 1.72 : -1.72, 0, 5.5); m.visible = false; m.userData.noCast = true; return G.add(m); });
      D.J = WHO.map((w) => { const x = SIDE[w] * P0.jelly.x, z = P0.jelly.z, a = new THREE.Mesh(pud, m3(goo)), b = new THREE.Mesh(jel, m3(goo)), r = new THREE.Mesh(ring, m3(0x2fd8d0, 'glow')); for (const o of [a, b, r]) { o.position.set(x, 0.02, z); o.visible = false; o.userData.noCast = true; G.add(o); } r.position.y = 0.3; return { x, z, a, b, r, state: 0, t: 9, busy: 0 }; }); D.aimR = new THREE.Mesh(ring, m3(0xffc24a, 'glow')); D.aimR.visible = false; D.aimR.userData.noCast = true; G.add(D.aimR);
      D.shot = Array.from({ length: 5 }, (_, i) => { const m = new THREE.Mesh(i < 2 ? new THREE.SphereGeometry(0.26, 10, 8) : new THREE.TorusGeometry(0.34, 0.07, 6, 18), i < 2 ? m3(goo) : m3(0xdff8ff, 'glow')); m.visible = false; m.userData.noCast = true; return G.add(m); }); }

    // ---------- what happens, on both devices in the same order
    G.on('step', ({ k }) => this.enter(G, k));
    G.on('bump', ({ w }) => { D.bumped[w] = G.T; D.knock[w]++; G.launch(w, 0.7, { x: 0, z: (STEPS[D.k] || {}).pillow && G.P[w].pos.z < -11.5 ? 1 : -4 }, 0);   /* (in the pillow fight nobody is driven away from the cushions) */ G.act(w, 'bump'); G.snd.play('boing'); G.lose(2, G.P[w]); G.say(w, ['Whoops!', 'Oh, my head!'][(D.bn8 = (D.bn8 || 0) + 1) % 2], 900); });
    G.on('toss', (c) => { const q = D.C.find((x, i) => !x.on && i % 4 === c.i % 4) || D.C.find((x) => !x.on) || [...D.C].sort((x, y) => x.t0 - y.t0)[0]; Object.assign(q, { on: true, i: c.i, j: c.j, s: c.s, x: c.x, z: c.z, t0: G.T, back: null, sent: false, down: false, from: null }); him.act('throw'); G.snd.play('whistle', 1, { vol: 0.5 }); });
    G.on('back', ({ w, i }) => { const q = D.C.find((x) => x.on && x.i === i); if (!q || q.back) return; q.back = { w, t: G.T, x: q.m.position.x, y: q.m.position.y, z: q.m.position.z }; G.act(w, 'toss'); G.snd.play('whistle', 3); });
    // a piece flies back to him: is it the next one? (texts are compared, not cushions: the same word can lie there twice)
    G.on('hit', ({ w, i }) => { const c = D.C.find((x) => x.on && x.i === i), q = D.q; if (!c) return; c.on = false; c.back = null; c.m.visible = c.q.visible = false; if (D.ph !== 'ask' || !(STEPS[D.k] || {}).pillow || D.used.includes(c.j)) return; G.fx.confetti(him.spot('throw'), 0.5, 10);
      if (!fits(q, D.done.length, q.parts[c.j].t)) { D.miss[w]++; D.tries++; G.snd.play('no'); him.act('no'); G.say(w, 'Not this one!', 1500); this.cards(G); return; }
      D.used.push(c.j); D.done.push(q.want[D.done.length]); D.hitT.a = D.hitT.b = G.T; him.act('hit'); G.snd.play('slap'); G.points(15, { x: 0, y: 5, z: 2 }); if (D.done.length < q.want.length) { this.cards(G); return; } G.points(D.tries ? 40 : 70, { x: 0, y: 9, z: 3 }); this.right(G); });
    G.on('stamp', ({ s }) => { him.act('stamp', { side: s ? 'L' : 'R' }); G.after(0.66, () => { D.rings.push({ t0: G.T }); G.E.shakeA = Math.max(G.E.shakeA || 0, 0.7); G.snd.play('slap', 0, { rate: 0.45 }); }); });
    G.on('wheel', ({ f, l }) => { f.forEach((i, h) => { const r = D.wm[i]; if (!r) return; Object.assign(r, { on: true, t0: G.T, x: (h ? -1 : 1) * [3, 7, 11][l[h]], z: 0 }); }); G.snd.play('roll', 0, { vol: 0.4 }); });
    // the lost wheels: whoever swims to one has it; brought to a golden ring it stays there if both words belong together, if not it floats away again
    G.on('found', ({ w, i }) => { if (D.ph !== 'ask' || D.wst[i] || D.car[w] != null) return; D.wst[i] = 1; D.by[i] = w; D.car[w] = i; D.stay[w] = [-1, 0]; G.snd.play('found', 1); G.points(20, G.P[w]); G.say(w, 'I have a wheel!', 1100); const s = D.q.pairs[i].a.sound; if (s && live()) show.say(s); this.cards(G); });
    G.on('fix', ({ w, j }) => { const i = D.car[w], q = D.q; if (D.ph !== 'ask' || i == null || D.ring[j] != null) return; const p = q.pairs[i], ok = check(q, [i, D.order[j]]) || D.wst.every((s, n) => n === i || s === 2) /* (the last one always fits) */, r = D.deck[j ? 'm' : 'h']; D.car[w] = D.by[i] = null;
      if (!ok) { D.tries++; D.wst[i] = 0; const o = D.spot[1 - i]; if (!D.first) do D.spot[i] = (D.spot[i] + 1) % 4; while (D.spot[i] === o); D.gT[j].mark('wrong'); G.after(1.3, () => { if (D.ring[j] == null) D.gT[j].mark(''); }); him.act('no'); G.snd.play('no'); G.lose(5, G.P[w]); G.say(w, 'Not this ring!', 1400); this.cards(G); return; }
      D.wst[i] = 2; D.ring[j] = i; D.ringT[j] = G.T; D.gT[j].mark('right'); D.lw[i].visible = false; r.w.visible = true; r.spin -= 2 * PI; G.snd.play('switch'); G.fx.confetti(V(r.x, r.y + 1.2, r.z), 0.5, 10); G.points(D.tries ? 40 : 70, { x: r.x, y: r.y + 2, z: r.z }); if (D.wst.every((s) => s === 2)) this.right(G, p.full); else { if (live()) showRight(p.full); this.strike(G); this.cards(G); } });
    // a new task (made by the host, all of it is in the event)
    G.on('ask', ({ q, r, c = 0 }) => { const S = STEPS[D.k] || {}; if (D.ph) return; Object.assign(D, { q, r, cur: c, row: 0, out: [], used: [], done: [], tries: 0, tq: G.T, ph: 'ask' }); D.hitT.a = D.hitT.b = G.T; G.snd.play('tock');
      if (S.pillow) D.cT.forEach((t, j) => { if (q.parts[j]) t.set({ t: q.parts[j].t }); t.show(false); });
      if (S.float) { D.order = (q.order || [0, 1]).filter((j) => j < 2 && q.pairs[j]); [0, 1].forEach((i) => { if (q.pairs[i]) D.wT[i].set(side(q.pairs[i].a)); else { D.wst[i] = 2; D.lw[i].visible = false; } if (D.order[i] != null) D.gT[i].set(side(q.pairs[D.order[i]].b)); else D.ring[i] = i; }); }
      if (S.time != null) { him.mood = 'ask'; this.dial(G); } if (q.ghost === 2) G.after(7, () => { if (D.q === q && D.ph === 'ask') this.cards(G); }); this.hear(G); this.cards(G); });
    // a wheel turns: the next answer (on his waist the red one goes on, the blue one goes back)
    G.on('turn', ({ k, w }) => { const S = STEPS[D.k] || {}; if (D.ph !== 'ask' || S.time == null) return; const at = TIMES[S.time].at, q = D[at][k], d = k === 'm' && at === 'deck' ? -1 : 1; this.next(G, d); q.spin -= d * PI / 3; D.hold[w] = { k, q, t: G.T }; G.snd.play('tock', k === 'h' ? 1 : 3); if (D.q.as === 'sound' && G.mine(w) && live()) show.say(D.q.give[D.cur].t); });
    G.on('ring', ({ w }) => this.ring(G, w));
    G.on('foot', ({ i, x, z }) => { this.shoot(G, 'a', V(x, 0.4, z), () => { G.snd.play('splash'); if (i >= 0) { D.foot[i] = him.glued[i] = true; D.gooF[i].visible = true; G.points(30, { x, y: 1, z }); G.big(`${D.foot.filter(Boolean).length} / 2`, 'feet', 700); } else G.say('a', 'Wait!', 1300); this.cards(G); }); });
    G.on('puff', ({ j, s }) => { const J = D.J[j]; if (J.state !== s) return; J.busy = G.T + 0.9; this.shoot(G, s ? 'b' : 'a', V(J.x, 0.4, J.z), () => { J.state = s + 1; J.t = 0; J.busy = 0; G.snd.play(s ? 'boing' : 'splash'); G.points(10, { x: J.x, y: 1, z: J.z }); this.cards(G); }); });
    G.on('boing', ({ j }) => { D.J[j].t = 0; G.snd.play('boing'); });
    G.on('fire', ({ w, n }) => { const f = D.fires[n] = D.fires[n] || {}; if (f[w]) return; f[w] = 1; const two = f.a && f.b; G.points(two ? 20 : 10, G.P[w]); this.rocket(G, w, n, two); });
    G.on('done', () => { if (D.over) return; D.over = true; for (const w of WHO) G.tell(w, null); G.points(200, { x: 0, y: 6, z: 0 }); G.wide(null); G.win(); });

    D.teach = makeTeacher(G, { id: 'l8', key: SAVE.taught, store, begin: (on) => this.first(G, on), again: (w, n) => this.again(G, w, n) });
    // ---------- the lost Bips, the side contest, the arrows
    const B = D.bips = makeBips({ scene: G.root, W: G.W, low: G.E.low });
    const bipOK = () => D.k <= K0.gate || D.k === K0.pillow || D.k === K0.hop || D.k === K0.tickle || D.k === K0.jelly;   /* (never while the book is folded: the friend could not come) */
    D.lost = makeLost(G, { places: P0.bips, points: [40, 20], secs: 5, van: P0.van, K: D.K2, when: () => G.T > 4 && !this.moving(G) && !D.over && !D.up && bipOK(), off: () => !bipOK(), bip: (i) => B.figure({ size: 2, color: [0xff8f33, 0x2f9bf0, 0xff78b4, 0x47c46a, 0x8f6bff][i], top: ['lamp', 'cap', 'propeller', 'phones', 'spoon'][i], act: 'wait' }) });
    for (const q of D.lost.list) if (q.p.z > P0.z0) { const s = q.p.x < 0 ? -1 : 1; for (const o of [q.root, ...q.plates.map((p) => p.m)]) half(o, s); if (q.ask.parent === G.root) half(q.ask, s); }
    this.duel(G); D.guide = makeGuide(G, { area: () => 'r', links: {}, goal: (w) => { const g = this.goal(G, w); return g && { stop: 1.4, ...g, in: 'r' }; } });
    D.film = makeFilms(G, D); G.film(D.film.end); D.K.done(); D.K2.done(); G.add(D.K.root); G.add(D.K2.root); G.fold(F); F.calm(D.sky); D.bips.update(1 / 60, { t: 0, people: [G.P.a, G.P.b], cams: window.TT.view().map((v) => v.cam) });   /* (the shapes of the Bips go to the graphics chip behind the card, not with the first picture of the game) */
  },
  // the side contest on the platform: golden nuts pop up everywhere
  duel(G) {
    const D = G.data, L = Array.from({ length: 80 }, () => ({ x: G.rnd(-5.6, 5.6), z: G.rnd(-39.6, -33.2) })).filter((p) => Math.hypot(p.x - P0.bell.x, p.z - P0.bell.z) > 1.4), M = [0, 1, 2].map((k) => { const g = new THREE.Group(), m = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.17, 8, 6), FUTURE.material('colour', { color: [0xffd21c, 0xff8a1e, 0x47c46a][k] })); m.position.y = 0.5; g.add(m); g.visible = false; G.add(g); return { g, on: false, i: -1, x: 0, z: 0, from: 0 }; });
    const seat = (c, k, n, at = G.T) => { const p = L[(n * 3 + k) % L.length]; Object.assign(c, { i: n, x: p.x, z: p.z, on: true, from: at }); c.g.position.set(p.x, 0, p.z); };
    D.duel = plainLight(G, () => G.duel({ ...P0.bell, when: () => !D.first, name: 'CATCH THE NUTS', how: 'Run and touch them!', look: [0, -36], secs: 20, start: () => M.forEach((c, k) => seat(c, k, 0)), end: () => { for (const c of M) { c.on = false; c.g.visible = false; } }, update: (d) => M.forEach((c, k) => { if (c.on && G.T > c.from + 0.15) for (const w of d.near(c.x, c.z)) if (Math.hypot(G.P[w].pos.x - c.x, G.P[w].pos.z - c.z) < 1.1) d.touch(`${k}:${c.i}`, w, 'box', { k, i: c.i }); }) }));
    D.duel.got.box = ({ w, k, i, at }) => { const c = M[k]; if (c.i !== i || !D.duel.on) return; G.fx.confetti(V(c.x, 0.8, c.z), 0.4, 8); G.snd.play('star', 1); D.duel.add(w, 1); seat(c, k, i + 1, at); }; D.catch = M; },

  start(G) { G.data.shown = !!G.data.film.first(); G.HUD.powers(null); G.speed('a', 1.3); G.speed('b', 1.3); G.data.teach.start(); },
  // THE FIRST VISIT (24 Dec 2026): only the way to the gate and its question. The clock stands until the gate is open; no Bips, no bell
  first(G, on) {
    const D = G.data, T = D.teach; D.calm = D.first = !!on;
    if (on) { G._pause(true); D.lost.show(false); /* over the loose wheels: the arrow stands on the next one, and at every edge JUMP is lit (whoever falls is shown the same edge again) */ const E = P0.loose, over1 = (w) => { const p = G.P[G.mode === 'solo' ? G.active : w], edge = [-64, -56.9, -49.6, -42.25], i = () => { const n = edge.findIndex((z) => p.pos.z < z + 0.3); return n < 0 ? 3 : n; }; return { say: 'Shh! Go to the gate', at: () => { const n = i(), q = E[n]; return q ? { x: q[0] + SIDE[w] * 1.1, y: 0, z: q[1] } : { x: SIDE[w] * 1.3, y: 0, z: -39.2 }; }, ready: () => p.pos.z > edge[i()] - 1.7, then: 'Jump over!', show: 'jump', mark: true, done: () => p.pos.z > -40.8 && p.ground, skip: () => p.pos.z > -40.8 || D.k > 1 }; };
      const way = (w) => ({ say: 'Shh! Go to the gate', at: { x: SIDE[w] * 0.8, y: 0, z: P0.gate - 4.2 }, spot: true, near: 2.4, skip: () => D.k > 1 || D.gate.T.state === 'ask' }), over = () => T.learned(); if (G.mode === 'solo') T.teach('solo', [over1('a'), way('a')], over); else for (const w of WHO) T.teach(w, [over1(w), way(w)], over); }
    this.enter(G, 0); if (!on && !D.shown) G.big('THE GRUMPY CLOCKWORK', 'Make him happy!', 1900); },
  // ALONE the partner does his half by himself (he says the question, he brings the second wheel, he blows, he comes along): one listens to him and plays on, nobody has to change only to press the other button
  alone(G, S) {
    const D = G.data, T = G.T, w = G.active, o = G.other(w), p = G.P[w], q = G.P[o], al = D.al || (D.al = {}), s = SIDE[o]; if (D.over || q.far || q.out || p.out || this.moving(G)) return;
    const after = (id, ok, secs, f) => { if (!ok) { al[id] = 0; return; } if (!al[id]) al[id] = T; if (T - al[id] > secs) { al[id] = 0; f(); } }, come = (id, ok, secs, x, y, z) => after(id, ok && !q.pull && !q.held, secs, () => { D.fl[o] = null; const c = D.cm = D.cm && D.cm.id === id && T - D.cm.t < 3 ? D.cm : { id, n: 0 }; c.t = T; if (++c.n % 2) G.pull(o, { x, y: y + 0.15, z }, { speed: 15 }); else puffTo(G, o, { x, y, z }); /* (a closed door in the way: then a puff brings him) */ }), behind = (z) => p.pos.z > z && q.pos.z <= z;
    if (S.way) come('w', behind(-40.6), 0.5, s * 2, 0, -38.4); if (S.words === 0) { const x = [2.03, 0, -2.03][D.gate.T.q ? D.gate.T.q.correct : 1]; come('g', D.gate.T.open && p.pos.z > P0.gate + 1 && q.pos.z <= P0.gate, 0.5, x, 0, P0.gate + 2.4); come('h', D.gate.T.open && behind(-14.5) && q.pos.z > P0.gate, 0.5, s * 3, 0, -13); } if (S.roll) come('r', behind(P0.box - 5), 0.5, s * 7, 0, P0.box - 4);
    if (S.pillow) after('c', D.ph === 'ask' && T - D.hitT[w] > 24, 0.5, () => { const c = D.C.find((c) => c.on && c.down && !c.back && fits(D.q, D.done.length, D.q.parts[c.j].t)); if (c) G.emit('back', { w: o, i: c.i }); });   /* (he throws one only when nothing has happened for a long while) */
    if (S.float) { const n = D.wst.indexOf(0), ask = D.ph === 'ask'; const slow = G.still > 40; after('f', ask && (D.hour > 2 && !D.lent || slow) && D.car[w] == null && D.car[o] == null && n >= 0, 0.8, () => { D.lent = D.hour <= 2; G.emit('found', { w: o, i: n }); }); after('x', ask && D.car[o] != null, 1.1, () => G.emit('fix', { w: o, j: this.ringOf(D, D.car[o]) })); after('y', ask && D.car[w] != null && G.still > 60 && !p.pull, 0.4, () => { const r = D.deck[this.ringOf(D, D.car[w]) ? 'm' : 'h']; G.say(w, `${NAME[o]}: Come with me!`, 1500); G.pull(w, { x: r.x, y: r.y, z: r.z - 0.8 }, { speed: 6 }); }); come('d', D.ph === 'right' && Math.hypot(q.pos.x, q.pos.z - 6) > 6, 0.3, s * P0.deck.wheel, P0.deck.y, P0.deck.stand); }
    if (S.time != null && TIMES[S.time].at === 'page') come('p', !D.ph ? behind(P0.fence - 1) : Math.hypot(q.pos.x - s * P0.page.x, q.pos.z - P0.page.z + 0.8) > 1.4, 0.4, s * P0.page.x, 0, P0.page.z - 0.8);
    if (S.hop && o === 'a') { const t = this.target(G); after('h', !!t && !t.up, 0.25, () => G.emit('foot', { i: t.i, x: t.x, z: t.z })); }
    if (S.tickle && o === 'b') { come('n', !this.tickles(G), 0.3, s * 3, 0, -5); after('b', this.tickles(G) && !D.on.b, 1.4, () => { D.on.b = true; G.pose('b', 'hold'); }); }
    if (S.jelly) { D.J.forEach((j, i) => after('j' + i, j.state === (o === 'a' ? 0 : 1) && !(j.busy > T) && Math.hypot(j.x - p.pos.x, j.z - p.pos.z) < 17, 0.7, () => G.emit('puff', { j: i, s: o === 'a' ? 0 : 1 }))); come('u', p.pos.y > 4.2 && p.ground && q.pos.y < 4.2, 0.6, s * P0.deck.wheel, P0.deck.y, P0.deck.stand); } },
  along(G) { const S = STEPS[G.data.k] || {}; return !!(S.way || S.words != null || S.roll); },
  // his half is alone() above; here only what he does when nothing went on for a long while: at the wheels he takes the wrong answers away, one after the other
  friend(G, m, still) { const D = G.data, S = STEPS[D.k] || {}, q = D.q; if (still > 40 && S.time != null && D.ph === 'ask' && q && G.T > (D.helpT || 0)) { D.helpT = G.T + 5; const n = answers(q).findIndex((x, i) => !D.out.includes(i) && !check(q, q.rows ? [D.row, x.t] : i)); if (n >= 0) { D.out.push(n); if (D.cur === n) this.next(G, 1); G.say(G.active, `{${m}}: Not that one!`, 1500); } } return null; },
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
    const D = G.data, S = STEPS[k], him = D.him, R4 = () => Math.floor(G.rnd(0, 3.999)), R3 = () => 1 + Math.floor(G.rnd(0, 2.999)); if (!S || D.k >= k) return; if (S.bells && D.ph !== 'right') this.late(G); if (k) { G.E.soon = 0.6; G.E.full = true; }   /* (with every step new things come while the old ones are still there: the first picture is a light one) */ if (k > 1 && D.calm) { D.calm = false; G._pause(false); } if (D.first && k === K0.hop) D.lost.show(true); D.k = k; D.t0 = G.T; D.ph = ''; D.q = null; D.TG.clear(); for (const w of WHO) { D.aid[w] = false; D.miss[w] = D.knock[w] = 0; D.hitT[w] = G.T; } this.still(G);
    if (S.words === 0) D.gate.T.asked = false;
    if (S.wake) { him.mood = 'sleepy'; for (const w of WHO) if (!G.P[w].far) G.pull(w, { x: SIDE[w] * 1.3, y: 0.05, z: -6.4 }, { speed: 11 }); G.after(0.5, () => him.act('stamp')); G.after(1.2, () => { G.E.shakeA = 0.9; G.snd.play('slap', 0, { rate: 0.4 }); him.mood = 'scary'; him.rate = 9; him.bow = 1; D.light.dim(1); G.big('WHO IS THERE?', '', 2000); G.snd.play('horn', 0, { rate: 0.5 }); for (const w of WHO) G.act(w, 'bump'); }); G.after(5.1, () => { him.mood = 'silly'; him.bow = 0; D.light.dim(0); G.big('HIC!', '', 900); G.snd.play('boing'); }); G.after(6.9, () => { him.mood = 'grumpy'; him.rate = 6; }); D.film.look('wake'); }
    if (S.pillow) { D.nx = G.T + 1; D.sx = G.T + (D.first ? 16 : 5); him.mood = 'grumpy'; G.big('PILLOW FIGHT!', 'Throw them back!', 1500); }
    if (S.float) { for (const c of D.C) if (c.on) { c.on = false; c.m.visible = c.q.visible = false; } him.mood = 'dizzy'; G.big('TICK …', '', 1400); G.snd.play('tock'); const n = R4(); D.spot = [n, (n + R3()) % 4]; if (D.first) D.spot = n % 2 ? [4, 5] : [5, 4]; D.lent = false; D.wst = [0, 0]; D.by = [null, null]; D.car = { a: null, b: null }; D.ring = [null, null]; for (const i of [0, 1]) { D.deck[i ? 'm' : 'h'].w.visible = false; D.lw[i].visible = true; } G.after(1.5, () => { G.big('NO TOCK!', 'Swim!', 1700); for (const w of WHO) G.pose(w, 'float'); D.lift = true; D.lt = G.T; if (D.first) { if (G.mode === 'solo') D.teach.teach('solo', [this.swim(G)]); else for (const w of WHO) D.teach.teach(w, [this.swim(G, w)]); } }); }
    if (S.time != null) { const q = TIMES[S.time]; if (S.time === 0) { D.lift = false; for (const w of WHO) { G.P[w].lift = 0; G.pose(w, ''); } G.big('TOCK!', '', 1000); G.snd.play('tock'); } him.mood = S.time < 2 ? 'grumpy' : 'ask'; if (q.at === 'deck') this.onDeck(G); }
    if (S.shake) { G.after(3.2, () => D.light.to('violet', 2.6)); him.mood = 'silly'; him.laugh = 0.7; G.big('HM?', '', 1300); for (const w of WHO) { G.freeze(w, true); G.after(0.9, () => { G.freeze(w, false); if (!G.P[w].far) G.pull(w, { x: SIDE[w] * 6, y: 0.3, z: -24.2 }, { speed: 17 }); }); } G.after(1.2, () => { him.laugh = 0; him.act('stamp'); }); G.after(3.2, () => { this.fold(G, 1); G.big('WHOA!', '', 1500); }); }
    if (S.roll) { him.mood = 'dizzy'; D.nx = G.T + 0.6; }
    if (S.roll) for (const f of D.fence) f.to = 1; if (D.k > K0.box) for (const f of D.fence) f.to = 0;
    if (S.flat) { him.mood = 'happy'; G.after(0.6, () => { this.fold(G, 0); D.light.to('morning', 2.8); G.big('HA HA!', 'He is happy!', 1500); }); }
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

  // ---------- the tasks and the clock
  // who has the question (on the pages each of them has one line), who turns the answers. Alone the partner says it
  reader(G) { const D = G.data; return G.mode === 'solo' ? G.other(G.active) : D.q && D.q.rows && D.row % 2 ? G.other(D.r) : D.r; },
  turner(G) { return G.other(this.reader(G)); },
  may(n, w, k) { const own = TIMES[n].at !== 'page' || k === (w === 'a' ? 'h' : 'm'), r = this.reader(G0); return G0.mode === 'solo' ? k === 'bell' || own : k === 'bell' ? w === r : w !== r && own; },
  // the answer that stands at the wheels now; next: on or back, the wrong ones and the used ones are gone
  dial(G) { const D = G.data, q = D.q, x = answers(q)[D.cur]; if (x) D.tag.set(q.rows ? { t: x.t } : itemOf(q, x), G.mode === 'solo' ? null : this.turner(G)); },
  next(G, d) { const D = G.data, n = answers(D.q).length; for (let k = 0, i = D.cur; k < n; k++) { i = (i + d + n) % n; if (!D.out.includes(i)) { D.cur = i; break; } } this.dial(G); },
  // a task for the ear is spoken where the question is (again with GRAB)
  hear(G, tap) { const D = G.data, q = D.q, S = STEPS[D.k] || {}, s = q && (q.rows ? q.rows[D.row].sound : (q.ask || {}).sound); if (!s || S.float) return false; if (live() && (S.pillow || G.mine(this.reader(G)))) show.say(s, { tap }); return true; },
  // one hour more on his face
  strike(G, h = G.data.hour + 1, text = '') { const D = G.data; if (h <= D.hour) return; D.hour = h; D.hourT = D.skyT = G.T; D.him.set(h, 0); G.snd.play('bell'); G.big(text || `${h} / 12`, text ? `${h} / 12` : '', 1200); },
  // the whole task is right
  right(G, text) { const D = G.data, him = D.him, S = STEPS[D.k]; D.ph = 'right'; D.rt = G.T; G.done(D.q, true, D.tries + 1); if (live()) showRight(text || D.q); this.strike(G, S.to); him.act('yes'); him.mood = S.to > 6 ? 'happy' : 'silly'; G.snd.play('win'); if (G.sfx.cheer) G.sfx.cheer(); G.fx.confetti(V(0, 9, 2), 1.2, 26); this.salute(G, 3); this.cards(G); },
  // the time is nearly over: his hands run to twelve by themselves, everything of the other steps goes away, the bells come
  late(G) { const D = G.data, him = D.him; if (D.q) G.done(D.q, false, D.tries + 1); for (const c of D.C) { c.on = false; c.m.visible = c.q.visible = false; } D.rings.length = 0; D.lift = false; him.hop = him.laugh = 0; G.HUD.powers(null); for (const w of WHO) { G.P[w].lift = 0; D.on[w] = false; D.fl[w] = null; G.pose(w, ''); if (G.FIG[w].gadget) G.FIG[w].gadget(null); } for (const i of [0, 1]) { D.lw[i].visible = false; D.deck[i ? 'm' : 'h'].w.visible = true; } for (const f of D.fence) f.to = 0; for (const t of D.words) if (t && !t.open) { t.state = 'open'; t.open = true; t.end = G.T - 9; t.q = null; t._again(); } this.fold(G, 0); this.strike(G, 12); },
  // which of them he stands at: 'h', 'm' or 'bell'
  at_(G, w) { const D = G.data, S = STEPS[D.k] || {}; if (S.time == null || D.ph !== 'ask') return null; const T = D[TIMES[S.time].at], p = G.P[w].pos; if (Math.abs(p.y - T.y) > 0.9) return null; let b = null, best = 1.7; for (const k of ['h', 'm']) { const d = Math.hypot(p.x - T[k].x, p.z - T[k].z + 0.8); if (d < best) { best = d; b = k; } } for (const q of T.bells) { const d = Math.hypot(p.x - q.x, p.z - q.z + 0.3); if (d < best) { best = d; b = 'bell'; } } return b; },
  use(G, w) { const D = G.data, S = STEPS[D.k] || {}, k = this.at_(G, w); if (!k) return false; const o = G.other(w); if (!this.may(S.time, w, k)) { G.say(w, k === 'bell' ? `{${o}} has the bell!` : G.mode !== 'solo' && w === this.reader(G) ? `Read it! {${o}} turns.` : `{${o}} takes this one!`, 1500); return true; } if (k === 'bell') G.emit('ring', { w }); else G.emit('turn', { k, w }); return true; },
  // the bell = this one!
  ring(G) {
    const D = G.data, S = STEPS[D.k], q = D.q; if (D.ph !== 'ask' || !q || S.time == null) return; const T = D[TIMES[S.time].at], him = D.him, R = q.rows ? q.rows[D.row] : null, ok = check(q, R ? [D.row, answers(q)[D.cur].t] : D.cur); for (const b of T.bells) b.t = 0; G.snd.play('bell'); him.act('ring');
    if (!ok) { D.tries++; D.ph = 'no'; D.out.push(D.cur); D.tag.mark('wrong'); him.act('no'); G.lose(5, { x: 0, y: 9, z: 3 }); G.snd.play('no'); G.say('ab', 'Not that one!', 1400); G.after(1.2, () => { if (D.ph !== 'no') return; D.ph = 'ask'; this.next(G, 1); this.hear(G); this.cards(G); }); return; }
    D.tag.mark('right'); D.rt = G.T; G.points((D.tries ? 40 : 70) + (D.tries ? 0 : Math.round(30 * cl((50 - (G.T - D.tq)) / 40))), { x: 0, y: 9, z: 3 });
    if (!R || D.row > 0 || q.rows.length < 2) { this.right(G, R && R.full); return; }   /* (never more than two lines: his face has no more hours for them) */
    // the first line of the page is right: now the other one has the question
    D.ph = 'next'; D.used.push(D.cur); if (live()) showRight(R.full); this.strike(G); him.act('yes'); him.mood = 'happy'; this.cards(G); G.after(1.8, () => { if (D.ph !== 'next') return; D.ph = 'ask'; D.row++; D.tq = G.T; D.out = [...D.used]; this.next(G, 1); him.mood = 'ask'; this.hear(G); this.cards(G); }); },
  // the twelve bells: one wide picture, everybody dances
  bells(G) { const D = G.data, him = D.him; him.mood = 'happy'; D.light.to('feast', 1.8); const wait = this.moving(G) ? SECS + 0.1 : 0; D.bt = G.T + 1.6 + wait; for (const w of WHO) { G.tell(w, null); G.after(wait, () => { if (!G.P[w].far) G.pull(w, { x: SIDE[w] * 1.7, y: 0.3, z: -6 }, { speed: 13 }); }); } D.film.bells(D.bt); G.say('ab', 'Jump! Jump!', 2600); },

  // who has what to read
  cards(G) { this.cards0(G); noNudge(G); },
  cards0(G) {
    const D = G.data, S = STEPS[D.k] || {}, both = (h, tag = '') => { for (const w of WHO) G.tell(w, h, { tag }); }; for (const w of WHO) G.card(w, 'more', null); if (D.over) { for (const w of WHO) G.tell(w, null); return; }
    const q = D.q, ask = D.ph === 'ask' || D.ph === 'no', solo = G.mode === 'solo', Q = q && q.ghost === 2 && G.T - D.tq > 6.5 ? { ...q, ask: { ...q.ask, text: '' } } : q;   /* (ghost 2: the word is there to be read only for a moment) */
    // alone: the partner says it, on one card
    if (solo && ask && (S.pillow || S.float || S.time != null)) { for (const w of WHO) { const o = G.other(w), tag = tells(o, `${NAME[o]} SAYS`);
        if (S.pillow) G.tell(w, askHtml(Q, { done: D.done, small: D.aid[w] ? 'The gold ring: <b>GRAB</b>' : 'Throw it back: <b>GRAB</b>' }), { tag });
        else if (S.float) G.tell(w, `${D.car[w] == null ? 'Take a wheel!' : 'Which ring?'}${small('Up: hold <b>JUMP</b>')}`, { tag });
        else G.tell(w, askHtml(Q, { row: q.rows ? D.row : null, small: 'Turn: <b>GRAB</b>. Right? The bell!' }), { tag }); } return; }
    if (S.way) both('Go to the gate!', 'SHH! HE SLEEPS');
    else if (S.pillow) for (const w of WHO) G.tell(w, ask ? askHtml(Q, { done: D.done, small: D.aid[w] ? 'The gold ring: <b>GRAB</b>' : 'Throw it back: <b>GRAB</b>' }) : null, { tag: 'WHAT IS NEXT?' });
    else if (S.float) for (const w of WHO) { const o = G.other(w); G.tell(w, ask ? `${D.car[w] == null ? 'Take a wheel!' : 'Which ring?'}${small(`Read your words to {${o}}!`)}` : null, { tag: 'UP: HOLD JUMP' }); }
    else if (S.time != null) { if (!ask) { both(S.time === 2 && !D.ph ? 'Go to the wheels!' : null, 'IT IS OPEN'); return; } const r = this.reader(G), o = G.other(r); G.tell(r, askHtml(Q, { row: q.rows ? D.row : null, small: 'Right? Ring the <b>bell</b>!' }), { tag: `READ IT TO ${NAME[o]}` }); G.tell(o, `Turn: <b>GRAB</b>${small(`Read it to {${r}}!`)}`, { tag: `LISTEN TO ${NAME[r]}` }); }
    else if (S.roll) { if (!this.moving(G)) both('Run!', 'LOOK OUT!'); }
    else if (S.hop) { G.tell('a', 'His foot is down? <b>GOO!</b>', { tag: 'HIS TWO FEET' }); G.tell('b', 'His foot is down? Say <b>“Now!”</b>', { tag: 'HELP {A}' }); }
    else if (S.tickle) { G.tell('b', 'Go to him! Hold <b>FAN</b>', { tag: 'MAKE HIM LAUGH' }); G.tell('a', 'Say <b>“More! More!”</b>', { tag: 'MAKE HIM LAUGH' }); }
    else if (S.jelly) { const g = D.J.some((j) => !j.state), f = D.J.some((j) => j.state < 2); G.tell('a', g ? 'The two rings: <b>GOO</b>' : 'Jump on the jelly!', { tag: 'GO UP' }); G.tell('b', f ? 'Now air: <b>FAN</b>' : 'Jump on the jelly!', { tag: 'GO UP' }); }
    else both(null); },

  // where he should go now
  goal(G, w) {
    const D = G.data, S = STEPS[D.k], p = G.P[w].pos, s = SIDE[w]; if (!S || D.over || D.duel.on || this.moving(G)) return null;
    if (S.way) return { x: s * 2, z: -37 }; if (S.pillow) { if (p.z < -18) return { x: s * 4, z: -12 }; const c = D.ph === 'ask' && (D.first && !D.done.length || D.aid[w]) && D.C.filter((c) => c.on && c.down && !c.back && fits(D.q, D.done.length, D.q.parts[c.j].t)).sort((a, b) => Math.hypot(a.x - p.x, a.z - p.z) - Math.hypot(b.x - p.x, b.z - p.z))[0]; return c && Math.hypot(c.x - p.x, c.z - p.z) > 1.7 ? { x: c.x, z: c.z, stop: 0.9 } : null; }
    if (S.words === 0) return D.gate.T.open ? { x: s * 2, z: -12 } : null; if (S.wake) return null;
    if (S.time === 2 && !D.ph) return { x: s * P0.page.x, z: P0.page.z - 1, stop: 1.8 };
    if (S.time != null && D.ph === 'ask') { const q = TIMES[S.time], T = D[q.at]; if (q.at === 'deck') return null; const t = G.mode !== 'solo' && w === this.reader(G) ? T.bells[w === 'a' ? 0 : 1] : T[w === 'a' ? 'h' : 'm']; return { x: t.x, z: t.z - 0.8, stop: 1.8 }; }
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
  cushion(G, w) { const D = G.data; if (!(STEPS[D.k] || {}).pillow || D.ph !== 'ask') return null; const p = G.P[w].pos; let b = null, best = 2; for (const c of D.C) if (c.on && c.down && !c.back) { const d = Math.hypot(c.x - p.x, c.z - p.z); if (d < best) { best = d; b = c; } } return b; },
  grab(G, w) { const D = G.data, S = STEPS[D.k]; if (!S || D.over) return false; if (S.words > 0 && D.words[S.words].grab(w)) return true; if (this.use(G, w)) return true; const c = this.cushion(G, w); if (c) { if (G.T > D.next[w]) { D.next[w] = G.T + 0.4; G.emit('back', { w, i: c.i }); } return true; } if (S.time != null && D.ph === 'ask' && (G.mode === 'solo' || w === this.reader(G)) && this.hear(G, true)) return true; return !!(S.float || S.bells); },

  update(G, dt) {
    const D = G.data, T = G.T, P = G.P, S = STEPS[D.k], him = D.him; if (!S) return; const mov = this.moving(G), bump = (w) => { if (T - D.bumped[w] < 1.6 || P[w].out) return; D.bumped[w] = T; G.emit('bump', { w }); }, deck = S.time != null && TIMES[S.time].at === 'deck';
    if (D.hour < 1 && D.gate.T.open) this.strike(G, 1);   /* (the gate was the first right answer) */
    // cushions in the air and on the floor
    for (const c of D.C) { if (!c.on) continue; const t = T - c.t0; if (c.back) { if (G.host && T - c.back.t > 0.7 && !c.sent) { c.sent = true; G.emit('hit', { w: c.back.w, i: c.i }); } continue; } c.sent = false; if (!c.down && t > FLY) { c.down = true; G.snd.play('drop', 0, { vol: 0.5 }); for (const w of WHO) if (G.mine(w) && !P[w].far && P[w].pos.y < 1.1 && Math.hypot(P[w].pos.x - c.x, P[w].pos.z - c.z) < 1.05) bump(w); } if (t > LIE) { c.on = false; c.m.visible = c.q.visible = false; } }
    // whoever has a hard time gets help: the right cushion has a golden ring, he stops stamping; fewer wheels on his page
    for (const w of WHO) if (!D.aid[w] && (S.pillow ? D.ph === 'ask' && (D.miss[w] > 1 || D.knock[w] > 2 || T - D.hitT[w] > (G.mode === 'solo' ? 12 : 22)) : S.roll && D.knock[w] > 2)) { D.aid[w] = true; if (S.pillow) this.cards(G); }
    // the ring of his stamp runs over the floor: jump
    D.rings = D.rings.filter((r) => { const R = 3 + (T - r.t0) * RING; for (const w of WHO) { if (!G.mine(w) || P[w].far || !P[w].ground || P[w].pos.y > 1) continue; if (Math.abs(Math.hypot(P[w].pos.x, P[w].pos.z - 6) - R) < 0.38) bump(w); } return R < 42; });
    // wheels roll down the pages
    for (const r of D.wm) { if (!r.on) continue; r.z = 0 - (T - r.t0) * 6.4; if (r.z < -27 || D.k > K0.roll) { r.on = false; continue; } for (const w of WHO) if (G.mine(w) && !P[w].far && P[w].pos.y < 1 && Math.hypot(P[w].pos.x - r.x, P[w].pos.z - r.z) < 0.95) bump(w); }
    for (const w of WHO) { const p = P[w], c = this.cushion(G, w), k = this.at_(G, w), tg = w === 'a' ? this.target(G) : null, W = S.words > 0 ? D.words[S.words] : null, q = W && W.state === 'ask' && W.reader !== w && W.near(w) >= 0, pow = w === 'a' ? !!tg && !tg.up || this.pool(G, 'a') >= 0 : this.tickles(G) || this.pool(G, 'b') >= 0, h = (pow ? 'p' : '') + (c || k && this.may(S.time, w, k) || q ? 'g' : ''); D.hot[w] = h; G.hot(w, 'power', h.includes('p')); G.hot(w, 'grab', h.includes('g'));
      if (!G.mine(w) || p.far) continue; this.glide(G, w); if (p.out) continue;
      // no weight: up while he holds JUMP. They stay round him
      if (S.float && D.lift) { const y = p.pos.y; p.lift = { up: y < 17.5 ? 4.4 : 0, down: y > 0.6 && (G.mode !== 'solo' || G.moves(w)) ? 2.4 : 0 }; if (T - D.lt < 1.1) p.lift = { up: 3, down: -3 }; if ((p.hold || T - D.lt < 1.1) && p.ground) { p.ground = false; p.on = null; p.vel.y = 1; } const dx = p.pos.x, dz = p.pos.z - 6, d = Math.hypot(dx, dz) || 1, M = 12.4; if (p.hold && y > 1.6 && y < 4.5 && d < 4.9) { p.pos.x += dx / d * dt * 4; p.pos.z += dz / d * dt * 4; } /* (under the wheel of his waist: out from under it) */ if (d > M && !p.pull) { const e = Math.max(M, d - dt * 9); p.pos.x = dx / d * e; p.pos.z = 6 + dz / d * e; } if (p.pos.y < 0.2) p.pos.y = 0.2;
        if (D.ph === 'ask' && T - D.lt > 1.1 && T > D.next[w]) { if (D.car[w] == null) { for (const i of [0, 1]) { const q = this.lostAt(D, i, T); if (!D.wst[i] && Math.hypot(q[0] - p.pos.x, q[1] - p.pos.y - 0.8, q[2] - p.pos.z) < 2.1) { D.next[w] = T + 1.2; G.emit('found', { w, i }); break; } } }
          else { let b = -1, best = 1.9; for (const j of [0, 1]) { const q = D.deck[j ? 'm' : 'h'], d = Math.hypot(q.x - p.pos.x, q.y - p.pos.y, q.z - 0.8 - p.pos.z); if (D.ring[j] == null && d < best) { best = d; b = j; } } const s = D.stay[w]; if (b !== s[0]) D.stay[w] = [b, T]; else if (b >= 0 && T - s[1] > 0.55) { D.stay[w] = [-1, 0]; D.next[w] = T + 1.2; G.emit('fix', { w, j: b }); } } } }   /* (he has to stay at the ring for half a second: whoever only swims past it has not chosen it) */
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
    D.lost.tick(dt); if (S.words === 0 && D.gate.T.state === 'idle') D.gate.T.asked = !!(D.lost.at && !D.lost.at.away) && !WHO.some((w) => P[w].pos.z > P0.gate - 4.4); /* (the gate waits while a lost Bip asks, until somebody stands right in front of it) */ if (!G.host) return; if (G.mode === 'solo') this.alone(G, S);
    // ---------- only the host
    const go = (ok) => { if (ok && T - D.sent > 0.8 && T - D.t0 > 0.3) { D.sent = T; G.emit('step', { k: D.k + 1 }); } }, t = T - D.t0, all = (f) => WHO.every((w) => f(P[w].pos, P[w]));
    if (!D.late && D.k >= K0.pillow && D.k < K0.bells && !G.S.film && G.left < 24) { D.late = true; G.emit('step', { k: K0.bells }); return; }
    // a new task: made here, right before it is sent
    const task = (ok) => { if (D.ph || !ok || T - (D.as || -9) < 2) return; D.as = T; const [shape, o] = TASK(S), q = G.task(shape, o); G.emit('ask', { q, r: G._turn(), c: S.time != null ? begin(q) : 0 }); };
    if (S.pillow) { task(t > 1.2); if (D.ph === 'ask' && T > D.nx) { D.nx = T + 1.05; D.ci = (D.ci || 0) + 1; const out = D.C.filter((c) => c.on), J = D.q.parts.map((_, j) => j).filter((j) => j < D.cT.length && !D.used.includes(j) && !out.some((c) => c.j === j)), SE = seats(G, G.mode === 'solo' ? G.active : WHO[D.ci % 2]), free = SE.map((_, s) => s).filter((s) => !out.some((c) => Math.hypot(c.x - SE[s].x, c.z - SE[s].z) < 1.7)), kind = free.filter((s) => WHO.every((w) => Math.hypot(P[w].pos.x - SE[s].x, P[w].pos.z - SE[s].z) > 1.6)), one = (L) => L[Math.floor(Math.random() * L.length)], off = () => (Math.random() - 0.5) * 0.9; if (J.length && free.length) { const s = one(kind.length ? kind : free); G.emit('toss', { i: D.ci, j: one(J), s, x: +(SE[s].x + off()).toFixed(2), z: +(SE[s].z + off()).toFixed(2) }); } }
      if (T > D.sx && D.ph === 'ask' && !D.aid.a && !D.aid.b) { D.sx = T + 7; G.emit('stamp', { s: (D.ci || 0) % 2 }); } go(D.ph === 'right' && T - D.rt > 1.5); }
    if (S.roll && T > D.nx && !mov) { D.nx = T + 1.3; D.wn = (D.wn || 0) + 1; G.emit('wheel', { f: [0, 1].map((h) => (D.aid[WHO[h]] && D.wn % 3 ? -1 : D.wm.findIndex((r, i) => !r.on && (i < 5) === (h === 0)))), l: [0, 1].map(() => Math.floor(Math.random() * 3)) }); }
    if (S.time != null) { const n = S.time, on = all((p) => (TIMES[n].at === 'deck' ? p.y > 4 : p.z > P0.fence - 1)); task(on && t > (n === 2 ? 0.8 : 1.2) || t > 14); go(D.ph === 'right' && T - D.rt > (n === 4 ? 1.2 : 1.6)); }
    if (S.way) go(all((p) => p.z > -40.6)); else if (S.words === 0) go(D.gate.T.open && all((p) => p.z > -14.5)); else if (S.wake) go(t > 7.3); else if (S.float) { task(D.lift && T - D.lt > 0.8); go(D.ph === 'right' && T - D.rt > 1.2 && all((p) => Math.hypot(p.x, p.z - 6) < 6.5)); } else if (S.shake) go(D.up === 1 && !mov && t > 4); else if (S.roll) go(all((p) => p.z > P0.box - 5) && t > 4);
    else if (S.words != null) go(D.words[S.words].open && T - D.words[S.words].end > 1.2); else if (S.flat) go(D.up === 0 && !mov && t > 3.4); else if (S.hop) go(D.foot[0] && D.foot[1] && t > 2); else if (S.tickle) go(D.tick > TICKLE); else if (S.jelly) go(all((p, q) => p.y > 4.2 && q.ground)); else if (S.bells) { if (T > D.bt + 12.4 && !D.over && T - (D.ds || -9) > 1) { D.ds = T; G.emit('done', {}); } }
  },
  // no weight, the first time: one wheel, one arrow, one button (JUMP while it floats higher than he is)
  swim(G, who) { const D = G.data, w = () => who || G.active, q = () => { const p = G.P[w()].pos, d = (a) => Math.hypot(a[0] - p.x, a[1] - p.y, a[2] - p.z); return [0, 1].filter((i) => !D.wst[i]).map((i) => this.lostAt(D, i, G.T)).sort((a, b) => d(a) - d(b))[0]; }, over = () => !(STEPS[D.k] || {}).float || D.car[w()] != null || !D.wst.includes(0) || G.T - D.lt > 50;
    return { say: 'Take a wheel!', get who() { return w(); }, at: () => { const a = q(); return a ? V(a[0], a[1] - 0.8, a[2]) : null; }, ready: () => { const a = q(), p = G.P[w()].pos; return !!a && p.y < a[1] - 1 && Math.hypot(a[0] - p.x, a[2] - p.z) < 5; }, then: 'Hold JUMP', show: 'jump', hold: true, mark: true, air: true, done: over, skip: over }; },
  // the free ring this wheel belongs to
  ringOf(D, i) { return [0, 1].find((j) => D.ring[j] == null && check(D.q, [i, D.order[j]])) ?? D.ring.indexOf(null); },
  // nobody got on for 20 s: the way to a wheel, then to the rings; after 40 s to the right one
  again(G, w, n) { const D = G.data, S = STEPS[D.k] || {}; if (!S.float || !D.lift || D.ph !== 'ask' || D.over) return undefined; const i = D.car[w]; if (i == null) return D.wst.includes(0) ? this.swim(G, w) : null; const j = this.ringOf(D, i), r = D.deck[j ? 'm' : 'h'], at = V(n ? r.x : 0, r.y, r.z - 0.8); return { at, ready: () => G.P[w].pos.y < r.y - 0.6, show: 'jump', hold: true, mark: true, air: true, done: () => D.car[w] == null }; },
  lostAt: (D, i, T) => { const a = LOST[D.spot[i]].at; return [a[0] + 0.4 * Math.sin(T * 0.8), a[1] + 0.35 * Math.sin(T * 1.1), a[2] + 0.3 * Math.cos(T * 0.7)]; },

  draw(G, rdt) {
    G.data.film.tick(rdt);   /* (first of all: when the first film ends in this picture, everything below already chooses its near and far forms for the two lenses) */
    const D = G.data, T = G.T, him = D.him, S = STEPS[D.k] || {}, cams = D.cams = window.TT.view().map((v) => v.cam); him.far(cams); D.teach.draw(rdt); faceKey(G, !D.first || D.k > K0.shake); /* the hour that has just come glows on his face */ { const on = D.hour > 0 && T - D.hourT < 2.6; if (on && him.hour !== D.hour) { him.hour = D.hour; him.hint([D.hour, 0]); } else if (!on && him.hinted) him.hint(null); him.glow(rdt, T); } him.update(rdt, T); D.light.update(rdt);
    for (const w of WHO) { const to = this.eye(G, w); if (to || D.eye[w]) G.look(w, to); D.eye[w] = !!to; } const k = D.F.k, v = G.view, v0 = D.view, d = S.time != null && TIMES[S.time].at === 'deck'; /* before him the lens is low and near: he towers over them */ D.near += cl((D.k > K0.gate || D.k === K0.gate && D.gate.T.open ? 1 : 0) - D.near, -rdt / 1.2, rdt / 1.2); const nr = sm(D.near), sw = S.float ? 1 : 0; { const e = S.pillow ? cl(Math.max(...WHO.filter((w) => G.moves(w)).map((w) => G.P[w].pos.z)) + 20.5, 7, 12.5) - 7 : 0; D.wideP = (D.wideP || 0) + (e - (D.wideP || 0)) * (1 - Math.exp(-2.4 * rdt)); } v.dist = mix(d ? 12 : mix(v0.dist, (sw ? 9 : 7) + D.wideP, nr), S.time != null ? 12.6 : 8.6, k); v.high = mix(d ? 3.2 : mix(v0.high, (sw ? 2.2 : 3) + D.wideP * 0.12, nr), S.time != null ? 3.6 : 3.1, k);
    // cushions, rings, wheels
    for (const c of D.C) { if (!c.on) continue; const t = T - c.t0, m = c.m, q = c.q; m.visible = true; if (c.back) { const u = cl((T - c.back.t) / 0.7), e = him.spot('throw'); m.position.set(mix(c.back.x, e.x, u), mix(c.back.y, e.y, u) + 2.6 * Math.sin(PI * u), mix(c.back.z, e.z, u)); m.rotation.x += rdt * 14; m.scale.setScalar(1); q.visible = false; continue; } if (t < FLY) { const u = t / FLY; if (!c.from) c.from = him.spot('throw'); const a = c.from; m.position.set(mix(a.x, c.x, u), mix(a.y, 0.28, u) + 5 * Math.sin(PI * u), mix(a.z, c.z, u)); m.rotation.x += rdt * 9; m.scale.setScalar(1); q.visible = true; q.position.set(c.x, 0.04, c.z); q.scale.setScalar(0.35 + 0.65 * u); } else { const u = cl((t - FLY) / 0.4), s = 1 + 0.35 * Math.sin(PI * u) * (1 - u), e = Math.max(0.001, 1 - sm((t - LIE + 0.6) / 0.6)); m.rotation.set(0, c.i, 0); m.position.set(c.x, 0, c.z); m.scale.set(s * e, e * (2 - s), s * e); q.visible = false; } }
    D.rm.forEach((m, i) => { const r = D.rings[i]; m.visible = !!r; if (r) { const R = 3 + (T - r.t0) * RING; m.position.set(0, 0.12, 6); m.scale.set(R, 2.4, R); } });
    for (const w of WHO) { const p = G.P[w].pos, m = D.aidR[w]; let b = null, best = 1e9; if (S.pillow && D.aid[w] && D.ph === 'ask') for (const c of D.C) if (c.on && !c.back && fits(D.q, D.done.length, D.q.parts[c.j].t)) { const e = Math.hypot(c.x - p.x, c.z - p.z) + (c.down ? 0 : 6); if (e < best) { best = e; b = c; } } m.visible = !!b; if (b) { m.position.set(b.x, 0.16, b.z); m.scale.setScalar(1 + 0.1 * Math.sin(T * 5)); } }
    for (const r of D.wm) { r.h.visible = r.on; if (r.on) { r.h.position.set(r.x, 0, r.z); r.t.rotation.x = -(T - r.t0) * 6.4 / 0.9; } }
    // the lost wheels of his hands
    if (S.float) for (const i of [0, 1]) { const g = D.lw[i], w = D.by[i]; if (w) { const p = G.P[w].pos; g.position.set(p.x, p.y + 2.3, p.z); } else { const q = this.lostAt(D, i, T); g.position.set(q[0], q[1], q[2]); } g.rotation.y += rdt * 1.4; g.rotation.x = 0.4 * Math.sin(T); }
    this.labels(G); D.TG.draw(rdt);
    for (const q of [D.deck, D.page]) { for (const k of ['h', 'm']) { const o = q[k]; o.a += (o.spin - o.a) * (1 - Math.exp(-12 * rdt)); o.w.rotation.z = o.a; } for (const b of q.bells) { b.t += rdt; b.top.rotation.x = 0.4 * Math.exp(-b.t * 2.2) * Math.sin(b.t * 13); } }
    this.hands(G, rdt); D.fw.mesh.visible = D.F.k < 0.02; D.fw.update(rdt);
    { const on = D.k >= K0.float && D.F.k < 0.001, a = D.k >= K0.box && D.k < K0.jelly; for (const k of ['h', 'm']) { D.deck[k].g.visible = on; D.page[k].g.visible = a; } for (const b of D.deck.bells) b.g.visible = on; for (const b of D.page.bells) b.g.visible = a; }
    // goo and air
    D.J.forEach((j) => { const on = !!S.jelly || D.k === K0.t4 && T - D.t0 < 2; j.t += rdt; j.a.visible = on && j.state === 1; j.b.visible = on && j.state === 2; j.r.visible = on && j.state < 2; if (j.b.visible) { const e = Math.exp(-4 * j.t) * Math.cos(j.t * 20); j.b.scale.set(1 - 0.2 * e, 1 + 0.5 * e, 1 - 0.2 * e); } j.r.scale.setScalar(1 + 0.07 * Math.sin(T * 5)); }); { const t = this.target(G); D.aimR.visible = !!t; if (t) { D.aimR.position.set(t.x, 0.3, t.z); D.aimR.scale.setScalar(t.up ? 1.5 : 1.15); } if (D.k > K0.jelly) for (const m of D.gooF) m.visible = false; }
    { let a = 0, b = 2; D.shots = D.shots.filter((s) => T < s.t0 + s.secs); for (const s of D.shots) { const u = cl((T - s.t0) / s.secs), m = s.w === 'a' ? D.shot[a++ % 2] : D.shot[2 + (b++ - 2) % 3]; m.visible = true; m.scale.setScalar(1); m.position.lerpVectors(s.from, s.to, u); m.position.y += Math.sin(PI * u) * 1.4; } if (D.blow) { const p = G.P.b.pos, e = him.spot('throw'); for (let i = 0; i < 3; i++) { const m = D.shot[2 + i], u = (T * 1.6 + i / 3) % 1; m.visible = true; m.position.set(mix(p.x, e.x, u), mix(p.y + 1.1, e.y, u), mix(p.z, e.z, u)); m.scale.setScalar(0.5 + u * 1.5); m.lookAt(e); } b = 5; } for (let i = 0; i < 5; i++) if (i < 2 ? i >= a : i >= b) D.shot[i].visible = false; }
    for (const c of D.catch) { c.g.visible = c.on && T > c.from; if (c.g.visible) c.g.rotation.y += rdt * 3; }
    // the sky: backwards, and forward for one turn after a right time
    { const f = D.skyT != null && T - D.skyT < 2.2 || S.bells || D.over; D.skyV += ((f ? 2.4 : -0.1 - 0.05 * Math.max(0, 3 - (S.time || 0))) - D.skyV) * (1 - Math.exp(-3 * rdt)); D.skyA -= D.skyV * rdt; D.skyRun.rotation.z = D.skyA; }
    D.gate.root.visible = D.k <= K0.wake; D.K2.root.visible = D.F.k < 0.02; D.wordDraw(rdt); this.line(G); D.guide.draw(rdt); D.lost.draw(rdt); D.gate.tick(rdt); const at = [G.P.a.pos, G.P.b.pos]; D.side.draw(rdt, T, cams, { way: D.k <= K0.wake, far: D.k < K0.gate || D.k === K0.gate && cams.every((c) => c.position.z < -50) }); D.K.update(rdt, at, cams); D.K2.update(rdt, at, cams); D.bips.update(rdt, { t: T, people: [G.P.a, G.P.b], cams }); },
  // which words hang there in this picture, and who sees them: of a pair one sees the one half and one the other half, the answers at the wheels are for the one who turns
  labels(G) {
    const D = G.data, T = G.T, S = STEPS[D.k] || {}, solo = G.mode === 'solo', ask = D.ph === 'ask', on = (t, k, who = null) => { if (t.on !== !!k) t.show(!!k); if (k && t.who !== who) t.look(who); };
    D.cT.forEach((t, j) => { const c = S.pillow && ask ? D.C.find((c) => c.on && !c.back && c.j === j) : null; on(t, c && T - c.t0 > 0.5); if (c) t.near = WHO.some((w) => !G.P[w].far && this.cushion(G, w) === c); });
    for (const i of [0, 1]) { on(D.wT[i], S.float && ask && D.wst[i] !== 2, solo ? null : D.r); on(D.gT[i], S.float && D.ph && D.order[i] != null && (D.ring[i] == null || T - D.ringT[i] < 1.6), solo || D.ring[i] != null ? null : G.other(D.r)); }
    const done = D.ph === 'right' || D.ph === 'next'; on(D.tag, S.time != null && (ask || D.ph === 'no' || done && T - D.rt < 1.5), solo || done ? null : this.turner(G)); },
  // the lens: him in the picture whenever he plays
  eye(G, w) { const D = G.data, S = STEPS[D.k] || {}, p = G.P[w].pos; if (D.k < K0.gate || D.k === K0.gate && !(D.gate.T.open && p.z > P0.gate + 0.6)) return null; if (S.float) { const c = window.TT.CAMS[w] || {}; return { x: 0, z: 6, pitch: c.rw < c.rh * 0.75 ? -0.06 : 0.04, low: 0.1 }; }   /* (upright a little lower in the picture: the words at the rings stood behind the card) */ if (S.pillow) return { x: p.x * 0.4, z: 7, pitch: 0.1, low: 0.06 };   /* (a little from above: the words on the cushions near and far do not cover each other) */ if (S.time != null && TIMES[S.time].at === 'deck') return { x: -p.x * 0.3, z: 12, pitch: -0.07, low: 0.12 }; if (D.F.k > 0.001 || D.up) return { x: p.x, z: p.z + 10, pitch: S.time != null ? -0.07 : -0.09, low: S.time != null ? 0.17 : 0.1 }; return { x: p.x * 0.4, z: 7, pitch: mix(-0.13, (window.TT.CAMS[w] || {}).rh < 440 ? -0.15 : -0.24, sm((p.z + 17) / 13)), low: (window.TT.CAMS[w] || {}).rh < 440 ? 0.03 : 0.1 }; },   /* (a phone on its side is low: looking up so much only the head of the one who plays would be left) */
  // the line between the two pictures is his pendulum: 2.4 % to each side
  line(G) { const D = G.data, c = D.cut = D.cut || document.getElementById('ttCut'); if (G.mode !== 'split' || !c || G.S.film) return; const s = c.style; if (s.getPropertyValue('--w') !== 'pendulum') { s.setProperty('--w', 'pendulum'); s.background = 'linear-gradient(90deg, #a8781c, #ffe08a 45%, #f2b632 55%, #a8781c)'; s.boxShadow = '0 0 12px rgba(30,30,90,.5)'; s.borderRadius = '3px'; } G.split({ k: 0.5 + 0.024 * Math.sin(G.T * 2 * PI / 4), secs: 0.4 }); },
  end(G) { const D = G.data; D.teach.stop(); D.TG.clear(); if (D.film) D.film.stop(); for (const w of WHO) { G.FIG[w].both(null); D.hold[w] = null; G.P[w].lift = 0; G.pose(w, ''); if (G.FIG[w].gadget) G.FIG[w].gadget(null); } if (D.cut) for (const n of ['--w', 'background', 'box-shadow', 'border-radius']) D.cut.style.removeProperty(n); },
};
