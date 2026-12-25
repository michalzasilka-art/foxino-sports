// TINY TEAM 2 · planet 4 · SKY RAIL CITY (Coder 5, 24 Dec 2026): TWO SIDES OF ONE RAIL. {a} runs on top, {b} on the underside, and each has a whole city under the feet. Every word comes from the lesson.
//   stop 1   pins through the floor: what one jumps down is a step for the other one               (one has the question, the other one the answers)
//   ride 1   the gecko: {a} at the lamp on its head shines at a flower of light, the points go there; {b} at its tail has speed and brake and sees the signs. Two pairs of points, then a gate of light that opens for the right flower
//   stop 2   cubes with words go through the floor in a flap: each one looks for what the partner needs
//   ride 2   it sneezes, the tail lets go: two trains for a minute; bridges of light over the gaps for {b}
//   stop 3   both push one wheel: a piece of the rail turns to the right way
//   run      full speed and light at the same time, the rail ends, it jumps, turns over and lands on the rail of the other city (railfilm.js)
// The place and the track: railland.js. The test player: tests/bot-p4.js. The state is worked out on both devices; what somebody decides comes as an event, the host's train corrects the other one twice a second.
import * as THREE from '/penalty/lib/three.module.min.js';
import { askHtml, sayAsk, showRight, rightIndex, makeTags } from '/shared/future/tasktags.js?v=6';
import { show } from '/shared/future/show.js?v=4';
import { teach4 } from './p4teach.js?v=9';
import { mate4 } from './p4mate.js?v=4';
import { says, noNudge, litJump } from './calm.js?v=4';
import { FACE } from '../ui.js?v=19';
import { load, place, STAR, MOON, P1, P2, P3, MARKS, markSvg, pin, sign, flower, perch, pad, flap, wheel, bar, cube, ledge, buds, FU, noCast, V, cl, sm, PI, USE, WAY } from './railland.js?v=10';
import { makeFilms } from './railfilm.js?v=10';
import { makeAlive } from '/shared/future/mate.js?v=8';
import { makeGuide } from '/shared/future/guide.js?v=5';
import { makeEye, makeUnder } from '/shared/future/eye.js?v=1';

const WHO = ['a', 'b'], SIDE = { a: 1, b: -1 }, LEN = 3.42, TAIL = 2 * LEN, BACK = -PI / 2, Z0 = { x: 0, y: 0 }, _o = V(), _d = V(), _t = { p: V(), q: new THREE.Quaternion() };
const turnTo = (a, b) => { let d = (b - a) % (2 * PI); if (d > PI) d -= 2 * PI; if (d < -PI) d += 2 * PI; return d; }, caps = (t) => String(t).toUpperCase(), esc = (t) => String(t).replace(/</g, '&lt;');
// THE WORDS: every stop and every fork is one question of the lesson (G.task('pick'), LESSON-IN-THE-CORE.md): one of the two has the question, the other one the answers (on the signs, the buttons, the cubes). Nothing here knows a word.
// an answer as a thing for show.js: a picture or the text (never only a sound: on a sign nobody could hear it)
const itemOf = (q, i) => { const g = q.give[i]; return !g ? null : q.as === 'pic' && show.pic(g.pic || g.t) ? { pic: g.pic || g.t, t: '' } : { t: g.t }; }, isAddress = (p) => /^(data:|https?:|blob:|\/|\.\/)/.test(p);
// … and as a small piece of a card
const chip = (it, slim) => { const p = it.pic && show.pic(it.pic); if (p && isAddress(p)) return `<img src="${esc(p)}" alt="" style="height:${slim ? 28 : 44}px;vertical-align:middle">`; const t = p || it.t, n = t.length; return `<b style="font-size:${slim ? (p ? 24 : n > 40 ? 15 : n > 18 ? 16.5 : 19) : p ? 32 : n > 40 ? 15 : n > 18 ? 18 : 23}px;line-height:1.15;overflow-wrap:anywhere;text-wrap:balance">${esc(t)}</b>`; };
const LAMP = '<svg viewBox="0 0 24 24"><path d="M9 21h6M10 18h4M12 2.500a6.500 6.500 0 0 0-3.900 11.700c.8.6 1.200 1.300 1.300 2.300h5.200c.1-1 .5-1.700 1.300-2.300A6.500 6.500 0 0 0 12 2.500z" fill="none" stroke="currentColor" stroke-width="2.400" stroke-linecap="round" stroke-linejoin="round"/></svg>', TURBO = '<svg viewBox="0 0 24 24"><path d="M4 5l7 7-7 7M12.500 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>';
// D.step: 0 pins for {b} · 1 pins for {a} · 2 get on · 3 ride 1 · 4 cubes · 5 get on · 6 ride 2 · 7 the wheel · 8 the run · 9 over
const DEEP = 0.36;   // (at the rails the lens looks up no steeper than this)
const FAST = 11, EASY = 6.5, FOOT = { dist: 8.4, high: 1.9, pitch: 0.3 }, LYING = { dist: 8.8, high: 3.1, pitch: 0.22 }, TALL = { dist: 10, high: 2.3, pitch: 0.3 }, RAILS = { dist: 17, high: 5, pitch: 0.12 }, RAILST = { dist: 18, high: 4.5, pitch: 0.05 }, WHEELT = { dist: 10.5, high: 3.4, pitch: -0.03 }, RIDE = { dist: 12.5, high: 2.9, pitch: 0.34 }, RIDET = { dist: 14.5, high: 3.1, pitch: 0.34 }, WHEEL = { dist: 9.5, high: 3.2, pitch: -0.02 };
const upright = (G) => G.mode !== 'split' && innerWidth < innerHeight * 0.75;   // (one tall picture: the cards need less of it)
const small = (G) => upright(G) && innerHeight < 640;   // (the cards need 4 tenths of it: the lens looks higher)

// the code between the two, as a picture without words: {b} says star, {a} shines at the flower with the star; the same with the moon. Once per page, before the first ride (CODE seconds)
const CODE = 3.8, RING = { a: '#ff3b2f', b: '#2f6bff' }; let TOLD = false;
const codeOf = () => { const shape = (i, x, y, k) => `<path transform="translate(${x} ${y}) scale(${k})" d="${i ? MOON : STAR}" fill="${MARKS[i].css}"/>`, head = (w, x, y) => `<circle cx="${x}" cy="${y}" r="21" fill="#fff" stroke="${RING[w]}" stroke-width="3"/><image href="${FACE[w]}" x="${x - 19}" y="${y - 19}" width="38" height="38"/>`;
  return `<svg viewBox="0 0 252 104" style="display:block;width:13em;max-width:100%">${[0, 1].map((i) => { const y = 26 + 52 * i; return `${head('b', 24, y)}<path d="M62 ${y - 21}h30a8 8 0 0 1 8 8v26a8 8 0 0 1-8 8H62a8 8 0 0 1-8-8v-7l-7-6 7-6v-7a8 8 0 0 1 8-8z" fill="#fff" stroke="${RING.b}" stroke-width="3" stroke-linejoin="round"/>${shape(i, 61, y - 16, 0.32)}${head('a', 134, y)}<path d="M158 ${y - 4}v8l50 14v-36z" fill="#ffe27a"/>${[0, 1, 2, 3, 4, 5].map((k) => `<circle cx="${(226 + 14 * Math.cos(k * PI / 3)).toFixed(1)}" cy="${(y + 14 * Math.sin(k * PI / 3)).toFixed(1)}" r="9" fill="${MARKS[i].css}"/>`).join('')}<circle cx="226" cy="${y}" r="14" fill="#fff"/>${shape(i, 214, y - 12, 0.24)}`; }).join('')}</svg>`; };

export default {
  id: 'l4', name: 'SKY RAIL CITY', room: 'space', sky: ['rail', { turn: 180 }], area: { x: -90, z: -110, w: 180, d: 200 }, time: 480, stars: [750, 1150, 1500], how: 'One rail, two sides! {A} rides on top and {b} on the underside. Talk to each other.',
  oneDoes: () => true,   // (ALONE nobody ever has to be the other one: p4mate.js. The core does not send him to the face)
  comes: 15,   // (a cube that was carried away and forgotten flies back)
  pics: [{ face: 'me' }, { img: '/tinyteam2/pics/l4-1.webp', say: '{b} asks. Jump on it!', b: { say: 'Read it to {a}!' } }, { img: '/tinyteam2/pics/l4-2.webp', say: 'Ride the gecko!' }],   // (the page before the first visit: shared/future/firstpage.js)
  joke: { a: 'choo', b: 'achoo' },   // (what he does while he waits: shared/future/jokes.js)
  powers: { a: { id: 'lamp', name: 'LAMP', icon: LAMP }, b: { id: 'turbo', name: 'TURBO', icon: TURBO } }, at: { a: { x: -51, z: -101 }, b: { x: 200 + 53, z: -101 }, yaw: 0 },
  load: (G) => load(G),

  build(G) {
    const D = G.data; Object.assign(D, { step: 0, T: 0, seat: { a: null, b: null }, pw: { a: false, b: false }, q: {}, keep: new Map(), heard: {}, hush: 0, html: {}, lamp: [0, 0], beamK: 0, vw: { ...FOOT }, happy: 0, fear: 0, told: {}, sent: {}, looks: {}, gas: EASY, sneezed: false, apart: false, joined: false, runLight: 0, runBack: false });
    for (const w of WHO) { G.P[w].held = G.P[w].ride = false; G.speed(w, 1); G.pose(w, ''); }
    G.deep = -7; G.view = { ...G.view, ...FOOT }; place(G, D); const T = D.track;
    // the halts of the head, in metres of the way; more = by how much the tail's own way is longer
    D.S = { one: T.s0('L1') + P1.head + 108, f0: T.s0('f0') - 5, f1: T.s0('f1') - 5, two: T.s1('L3') - 10, sneeze: T.s1('L3') - 4, three: T.s1('L4') - 8, arm: T.s0('arm') + P3.arm + 4.4, end: T.s0('arm') + P3.arm + P3.run }; D.more = T.s1('tail', 'b') - T.s1('tail', 'a');
    D.tr = { s: D.S.one, v: 0, lim: D.S.one }; D.tb = { s: D.S.one - TAIL, v: 0, lim: 1e9 }; D.tp = 0;
    this.pins(G, D); this.choices(G, D); this.cubes(G, D); this.crank(G, D); this.tasks(G, D); D.teach = teach4(G, D, this); D.mate = mate4(G, D, this); D.pal = makeAlive(G, { twin: (p) => ({ x: D.F.apart - p.x, y: p.y, z: p.z }), puff: false, off: (m) => !!D.seat[m] || G.S.redo, home: (m) => this.waits(G, m) }); D.eye = makeEye(G); D.under = makeUnder(); this.train(G, D); this.knocks(G, D);
    D.guide = makeGuide(G, { area: () => 'c', links: {}, goal: (w) => this.goal(G, w) }); D.side(-1).add(D.guide.list[1].m);
    // the beam of the lamp
    const m = D.beam3 = noCast(new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.16, 1, 14, 1, true).rotateX(PI / 2).translate(0, 0, 0.5), new THREE.MeshBasicMaterial({ color: 0xfff0b0, transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false }))); m.visible = false; m.frustumCulled = false; G.add(m);
    D.film = makeFilms(G, D); G.film(D.film.end); D.many.done(); D.side(1).add(D.many.root); this.crankStep(G, D, 0.016); this.move(G, D, 0.016);
  },

  // ---------- the questions. The HOST makes one shortly before it is needed (so what was wrong comes back in time), the event brings it to both
  ask(G, D) {
    const c = D.ch, one = G.mode === 'solo' && G.other(G.active), wish = (w, i) => (one ? one === w && D.ord.a.i + D.ord.b.i < 2 : true) && (i ? D.ord[w].i === 1 : D.gate.state === 'open'), L = [['p0', 3, 40, 1], ['p1', 3, 40, D.step > 0], ['f0', 2, 60, D.step > 1], ['f1', 2, 60, c[0].state === 'open'], ['w0', 2, 60, c[1].state === 'open'], ['a0', 4, 30, wish('a', 0)], ['b0', 4, 30, wish('b', 0)], ['a1', 3, 30, wish('a', 1)], ['b1', 3, 30, wish('b', 1)], ['g0', 2, 60, D.step > 4], ['g1', 2, 60, D.gapS[0].state === 'open'], ['arm', 3, 60, D.gapS[1].state === 'open']];
    for (const [k, n, max, on] of L) if (on && !D.q[k] && this.once(D, 'q' + k)) { G.emit('task', { k, q: G.task('pick', { n, max }) }); return; }   // (one in a step)
  },
  tasks(G, D) {
    G.on('task', ({ k, q }) => {
      if (D.q[k]) return; D.q[k] = q; const L = q.give.map((g, i) => itemOf(q, i)), ok = rightIndex(q), ring = '#19c8b8', c = D.ch.find((x) => x.id === k);
      if (k[0] === 'p') { const r = D.pinRows[+k[1]]; r.q = q; r.right = ok; for (const S of [r.G, r.H]) S.forEach((g, i) => { g.off = !L[i]; if (L[i]) g.face.show({ item: L[i], ring }); }); L.length < 3 && [0, 1, 2].forEach((i) => { if (!L[i]) r.shut.push(i); }); return; }
      if (c) { c.q = q; c.right = ok; c.B.forEach((b, i) => { const m = c.mark[i], f = { item: L[i], mark: m, ring: MARKS[m].css }, one = { mark: m, big: true, bg: MARKS[m].css }; b.low.face.show(c.r === 'a' || G.mode === 'solo' ? f : one); b.top.face.show(c.r === 'a' && G.mode !== 'solo' ? one : f); }); return; }   // (ALONE nobody has to be told anything: the words stand on both sides, not only the marks)
      if (k === 'arm') { const A = D.arms; A.q = q; A.right = ok; A.B.forEach((b, i) => { if (L[i]) { b.low.face.show({ item: L[i], no: i + 1, ring }); if (G.mode === 'solo') b.top.face.show({ item: L[i], no: i + 1, ring }); } else { A.shut[i] = b.none = true; D.stops[i].show(true); } }); D.land.move(A.spot(ok, P3.arm + P3.run + 18).setY(9)); return; }
      // the cubes that still lie on the side of the partner get the answers of this wish
      const w = k[0], o = G.other(w), f = D.flaps[o]; D.ord[w].q[+k[1]] = q; D.cubes.filter((x) => x.w === o && (x.state === 'home' || (x.state === 'flap' && !f.ok))).forEach((x, i) => { const on = !!L[i]; x.ok = i === ok; x.item = L[i]; x.word = on ? q.give[i].t : ''; if (x.state === 'home') x.it.show(on); else x.it.mesh.visible = on; if (on) x.it.mesh.show({ item: L[i] }); });
    });
  },
  // right: it counts, and the whole word or sentence stays to be read and is spoken
  yes(G, q, wrong) { G.done(q, true, wrong + 1); if (!G.S.redo) showRight(q); },

  // ---------- stop 1: three pins, one of them is the step for the partner
  pins(G, D) {
    const F = D.F;
    D.pinRows = [{ w: 'a', z: P1.rowA, k: 1 }, { w: 'b', z: P1.rowB, k: 0 }].map((r, n) => {
      const s = SIDE[r.w], row = { ...r, n, o: G.other(r.w), q: null, right: -1, shut: [], tries: 0, done: false, call: null, P: [], G: [], H: [] };
      P1.pins.forEach((x, i) => { row.P.push(pin(G, D, x, r.z, r.k, i)); const f = F.flat(s, V(x, s > 0 ? 0 : -0.7, r.z + 1.75)), g = sign(D, s, f.x, f.z, PI, 1.32); row.G.push(g); if (G.mode === 'solo') { const h = F.flat(-s, V(x, s > 0 ? -0.7 : 0, r.z + 1.75)); row.H.push(sign(D, -s, h.x, h.z, PI, 1.32)); } });   // (ALONE the words stand on both sides: he stands on the button here, the friend jumps on the same one underneath)
      ledge(G, D, -s, (P1.x0 + P1.x1) / 2, r.z + 3.1, P1.x1 - P1.x0); return row; });
    G.on('pin', ({ n, i }) => {
      const r = D.pinRows[n]; if (!r.q || r.done || r.shut.includes(i) || D.step !== n) return; r.call = null; const p = r.P[i], at = { x: F.flat(SIDE[r.w], V(p.x, 0, 0)).x, y: 1.6, z: p.z };
      if (i === r.right) { r.done = true; r.t1 = G.T; p.to = 1 - r.k; D.step = n + 1; G.points(r.tries ? 40 : 100, at); G.snd.play('found', 1); G.act(r.w, 'use'); this.yes(G, r.q, r.tries); D.happy = 1.4; return; }
      r.shut.push(i); r.tries++; p.jolt = 1; G.lose(5, at); G.sfx.aww(); G.launch(r.w, 1.1, { x: 0, z: -3.4 }, 0); G.act(r.w, 'ouch'); G.say(G.mode === 'solo' ? 'ab' : r.w, 'No. Try again!', 1500); for (const S of [r.G, r.H]) if (S[i]) S[i].face.show({ text: '✕', ink: '#c4215f', ring: '#ff2f9a' }); });
  },

  // ---------- the flowers of light: two at every pair of points, two at every gap of the tail's own rail
  choices(G, D) {
    const T = D.track, X = V(), off = (f, side, ahead) => { X.set(side, 0, ahead).applyQuaternion(f.q).add(f.p); X.y = 0; return X.clone(); }, facing = (f) => { const b = off(f, 0, -1); return Math.atan2(b.x - f.p.x, b.z - f.p.z); }; D.ch = [];
    const make = (id, kind, o) => { const c = { id, kind, n: D.ch.length, state: 'idle', shut: [false, false], tries: 0, ...o }; D.ch.push(c); return c; };
    ['f0', 'f1'].forEach((k, j) => {
      const s = T.S[T.idx[k]], E = s.from, mark = G.shuffle([0, 1]), c = make(k, 'fork', { q: null, right: -1, mark, at: D.S[k], fork: j, r: 'a' });
      c.F = [6, -6].map((x, i) => flower(D, mark[i], off(E, x, 8))); for (const f of c.F) f.home = c; c.B = [8.6, -8.6].map((x, i) => perch(D, off(E, x, 15), facing(E)));
      c.buffers = s.ways.map((w) => { const o = w.at(31, 0); return D.many.add('Buffer', { p: o.p, q: o.q, see: 70, show: false }); }); });
    D.gapS = D.bridges.map((b, j) => {
      const B = T.S[T.idx.tail].ways[1], A = T.S[T.idx.tail].ways[0], f = B.at(b.v + 3, 0), mark = G.shuffle([0, 1]), c = make('g' + j, 'gap', { mark, at: T.s0('tail', 'b') + b.u - 3, bridge: b, r: j ? 'b' : 'a', q: null }), p = B.at(b.u - 9, 0).p; let best = 1e9, sA = 0;
      for (let s = 4; s < A.len; s += 0.5) { const d = A.at(s, 0).p.distanceTo(p); if (d < best) { best = d; sA = s; } } c.wait = T.s0('tail') + sA;   // (there the head waits: a little before the gap of the other rail)
      c.F = [-4.4, -9.4].map((x, i) => flower(D, mark[i], off(f, x, 0))); for (const w of c.F) w.home = c; c.B = [-5.6, -10.9].map((x) => perch(D, off(f, x, 2.5), facing(f))); return c; });
    // a gate of light behind the second pair of points: no other way, it only opens for the right flower (so there is a question on this long piece of the way, too)
    { const E = T.S[T.idx.f1].to, mark = G.shuffle([0, 1]), c = D.gate = make('w0', 'gate', { mark, at: T.s0('L3') - 5, r: 'a', q: null, right: -1 }); c.F = [6, -6].map((x, i) => flower(D, mark[i], off(E, x, 8))); for (const f of c.F) f.home = c; c.B = [8.6, -8.6].map((x) => perch(D, off(E, x, 15), facing(E))); c.bars = [1, -1].map((s) => bar(D, T.s0('L3') + 1, s)); c.k = 1; }
    G.on('lit', ({ n, i }) => {
      const c = D.ch[n], f = c.F[i], ok = i === c.right; if (c.state !== 'ask' || c.shut[i]) return; f.to = 1; c.F[1 - i].to = 0; c.F[1 - i].charge = f.charge = 0; G.snd.play('bell');
      if (c.fork != null) { T.took[c.fork] = i; for (const p of D.points[c.id]) p.to = i; G.snd.play('switch'); }
      if (ok) { c.state = 'open'; G.points(c.tries ? 40 : 100, f.at); D.happy = 1.6; G.after(0.25, () => G.snd.play('found', 1)); if (c.bridge) { c.bridge.open = true; c.bridge.m.visible = true; } this.yes(G, c.q, c.tries); return; }
      c.shut[i] = true; c.tries++; if (c.fork != null) { c.state = 'wrong'; c.buffers[i].show(true); } else { G.lose(5, f.at); G.sfx.aww(); G.after(0.5, () => { f.to = 0; }); G.say('ab', 'No. Try again!', 1500); } });
    // small lights along the way for {a}
    const list = [['L2', 9], ['L2', 17], ['L2', 25], ['L3', 5], ['L3', 13], ['L3', 21], ['L3', 29], ['L3', 37], ['tail', 34], ['tail', 62], ['tail', 88]].map(([k, u], i) => { const s = T.s0(k) + u, side = k === 'tail' ? 1 : (i % 2 ? 1 : -1) * (G.rnd() < 0.3 ? -1 : 1), p = off(T.at(s, 0), side * 3.5, 0); p.y = 1.5; return { p, s, lit: false, charge: 0 }; }); D.buds = buds(D, list);
    G.on('bud', ({ i }) => { const b = list[i]; if (b.lit) return; b.lit = true; D.buds.lit(i); G.points(10, b.p); G.snd.play('pop', i % 8); });
    // bars of light for {b}: they open and shut
    D.bars = [['L2', 16], ['L3', 26]].map(([k, u], i) => ({ ...bar(D, T.s0(k, 'b') + u), i, passed: false, hits: 0, off: i * 0.9 }));
    G.on('bar', ({ i, hit, s }) => { const b = D.bars[i]; if (hit) { D.tr.s = s; D.tr.v = -4.5; D.tr.wait = 0.5; b.hits++; G.snd.play('bump'); G.lose(3, G.P.b.pos); G.act('b', 'ouch'); G.say('b', 'Brake! Wait for the gap.', 1500); } else if (!b.passed) { b.passed = true; G.points(b.hits ? 5 : 20, G.P.b.pos); G.snd.play('star', 1); } });
  },

  // ---------- stop 2: cubes with words; each looks for what the other one needs
  cubes(G, D) {
    const F = D.F; D.cubes = []; D.ord = {}; D.flaps = {}; D.tags = makeTags(G, { min: 0.026 });
    for (const w of WHO) {
      const s = SIDE[w]; D.ord[w] = { q: [], i: 0, tries: 0, busy: false };
      P2.cubes[w].forEach((x, i) => { const f = F.flat(s, V(x, 0, P2.cubeZ)), m = cube(), it = G.item({ id: 'cube' + w + i, word: 'cube', mesh: m, x: f.x, y: 0, z: f.z, r: 0.45, h: 0.9, yaw: PI }); D.seen(noCast(m), 1, 44); D.cubes.push({ it, w, i, ok: false, item: null, word: '', state: 'home', s: 1, on: -1, of: null, tag: null }); const c = D.cubes[D.cubes.length - 1]; c.eye = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.3).translate(0, 1.05, 0)); c.eye.visible = false; D.side(s).add(c.eye);   /* (never drawn: how much room the cube and the word over it need in the picture. It hangs on the side, not on the cube: a thing on the underside comes to its place in the world only when it is drawn) */ c.tag = D.tags.add({ at: (v) => F.world(SIDE[c.state === 'over' ? c.of : w], v.copy(it.pos)), up: 1.15, clamp: false }); });
      const p = P2.flap[w], f = D.flaps[w] = flap(D, p[0], p[1]); f.flat = F.flat(s, V(p[0], s > 0 ? 0 : -0.7, p[1])); f.far = F.flat(-s, V(p[0], s > 0 ? -0.7 : 0, p[1])); }
    G.on('flap', ({ w, id }) => {
      const c = D.cubes.find((x) => x.it.id === id), o = G.other(w), O = D.ord[o], f = D.flaps[w]; if (!c || c.state !== 'home' || f.t >= 0) return; c.it.lock(true); f.t = 0; f.c = c; f.ok = c.ok && !O.busy && !!O.q[O.i]; c.state = 'flap'; if (!f.ok && !O.busy) O.tries++;
      if (f.ok) { O.busy = true; G.snd.play('fold'); this.yes(G, O.q[O.i], O.tries); return; }   /* (the right cube in the flap IS the answer: it counts and is spoken now, not only when the friend has carried it to the train) */ G.sfx.aww(); G.lose(5, f.flat); G.say(w, O.busy ? `Wait. ${G.WHO[o]} has one now.` : `No. ${G.WHO[o]} does not need that.`, 1800); });
    G.on('cubeback', ({ id }) => { const c = D.cubes.find((x) => x.it.id === id); if (c && (c.state === 'home' || c.state === 'over') && !c.it.held) { G.fx.dust(c.it.pos, 1); c.it.back(); } });
    G.on('load', ({ w, id }) => {
      const c = D.cubes.find((x) => x.it.id === id), O = D.ord[w]; if (!c || c.state !== 'over') return; c.state = 'fly'; c.on = O.i; c.of = w; c.it.lock(true); const p = this.loadAt(D, w, c.on, V()); c.it.to({ x: p.x, y: p.y, z: p.z }, 0.7, 1.6, () => { c.state = 'on'; G.snd.play('drop'); c.it.mesh.show({ text: '✓', ink: '#0f8a44', ring: '#18b85a' }); });   /* (its word would stand beside the next question) */
      O.i++; O.tries = 0; O.busy = false; for (const x of D.cubes) if (x.w === G.other(w)) x.ok = false; D.happy = 1; G.points(50, G.P[w].pos); G.act(w, 'throw'); if (D.step === 4 && (G.mode === 'solo' ? D.ord.a.i + D.ord.b.i > 1 : D.ord.a.i > 1 && D.ord.b.i > 1)) { D.step = 5; G.snd.play('win'); D.happy = 2; } });
  },
  // where the cubes lie on the train: two in the bowl of the waggon, two on the seats of the tail
  loadAt(D, w, i, o) { const N = D.gecko.N; if (w === 'a') { N.Body1_load.updateWorldMatrix(true, false); return N.Body1_load.localToWorld(o.set(i ? -0.42 : 0.42, 0.02, 0)); } const n = N['Rear_seat' + (i + 1)]; n.updateWorldMatrix(true, false); n.getWorldPosition(o); D.F.flat(-1, o); o.y -= 0.05; return o; },
  gate2: (w) => ({ x: P2.x1 - 1.4, z: w === 'a' ? P2.head + LEN : P2.head + TAIL }),

  // ---------- stop 3: one wheel for four hands turns a piece of the rail
  crank(G, D) {
    D.wheel = wheel(D); D.shines = {}; const A = D.arms = { q: null, right: -1, shut: [false, false, false], tries: 0, a: BACK, v: 0, phi: 0, rest: 0, at: -1, state: 'idle', hold: { a: false, b: false }, since: { a: -9, b: -9 }, B: [], sent: 0, say: -9, tick: 0, asked: -9 };
    const at = (i, r, side = 0) => { const a = P3.exits[i] * PI / 180; return V(P3.pivot[0] + Math.sin(a) * r - Math.cos(a) * side, 0, P3.pivot[1] + Math.cos(a) * r + Math.sin(a) * side); }; A.spot = at;
    P3.exits.forEach((deg, i) => { const p = at(i, P3.arm + 15, 5), b = perch(D, p, Math.atan2(P3.wheel[0] - p.x, P3.wheel[1] - p.z), 2.4); b.top.face.show({ no: i + 1, big: true, ring: '#19c8b8' }); A.B.push(b); });
    D.land = flower(D, 0, at(1, P3.arm + P3.run + 18).setY(9), 3.2); D.land.g.visible = false;
    D.lever = {}; for (const w of WHO) { const L = D.lever[w] = G.FIG.thing('lever', w); noCast(L.mesh); D.side(SIDE[w]).add(L.mesh); }
    G.on('grip', ({ w, on }) => { if (D.step !== 7 || A.state !== 'turn') return; A.hold[w] = on; A.since[w] = G.T; this.sit(G, D, w, on ? 'wheel' : null); });   // (the other one reads it on his card: words())
    G.on('spin', ({ a, p }) => { if (!G.host) { A.a += (a - A.a) * 0.4; A.phi = p; } });
    G.on('exit', ({ i }) => {
      if (A.state !== 'turn' || !A.q || A.shut[i]) return; const at0 = A.B[i].top.position;
      if (i === A.right) { A.state = 'done'; A.a = P3.exits[i] * PI / 180; A.v = 0; G.points(A.tries ? 40 : 100, at0); G.snd.play('found', 1); this.yes(G, A.q, A.tries); D.happy = 2; for (const w of WHO) { A.hold[w] = false; G.hot(w, 'grab', false); this.sit(G, D, w, null); } G.after(0.9, () => { for (const w of WHO) this.hop(G, D, w, 1.7, 7); D.step = 8; D.land.g.visible = true; }); return; }
      A.shut[i] = true; A.tries++; A.rest = 0; D.stops[i].show(true); G.lose(5, at0); G.sfx.aww(); G.say('ab', 'No. Try again!', 1500); for (const k of ['top', 'low']) A.B[i][k].face.show({ text: '✕', ink: '#c4215f', ring: '#ff2f9a' }); });
  },

  // ---------- the train and who sits where
  train(G, D) {
    const F = D.F, N = D.gecko.N, p2 = (w, q) => { const f = F.flat(SIDE[w], V(q[0], SIDE[w] > 0 ? 0 : -0.7, q[1])); return pad(G, D, SIDE[w], f.x, f.z); };
    D.pads = { a: [p2('a', [P1.x0 + 1.4, P1.head]), p2('a', [P2.x1 - 1.4, P2.head])], b: [p2('b', [P1.x0 + 1.4, P1.head - TAIL]), p2('b', [P2.x1 - 1.4, P2.head + TAIL])] }; D.hands = { a: { name: 'lever', mesh: N.Head_lamp, node: N.Head_lampgrip }, b: { name: 'lever', mesh: D.lev, node: N.Rear_lever } };
    G.on('board', ({ w }) => { if (D.seat[w] || (D.step !== 2 && D.step !== 5)) return; this.hop(G, D, w, 1.0, 2.2); const o = G.other(w); if (!D.seat[o]) { if (G.mode === 'solo' && w === G.active) G.after(0.8, () => { if (!D.seat[o]) this.hop(G, D, o, 1.0, 2.2); }); } });
    G.on('go', ({ code }) => { if (D.step !== 2 && D.step !== 5) return; const one = D.step === 2, off = () => G.snd.play('whistle'); D.tb.s = D.tr.s - TAIL; if (one) D.step = 3; else { D.step = 6; for (const p of D.points.tail) p.to = 0; } if (code) { TOLD = true; D.code = G.T + CODE + 1.2; D.tr.wait = CODE; G.after(CODE, off); } else off(); });
    G.on('stop', ({ n }) => { if (n === 2 && D.step === 3) D.step = 4; else if (n === 3 && D.step === 6) { D.step = 7; D.arms.state = 'go'; } else return; for (const w of WHO) this.off(G, D, w, n); });
    G.on('sneeze', () => { if (D.sneezed) return; D.sneezed = true; D.gecko.sneeze(() => { D.apart = true; D.still = G.T + 1.4; D.tr.v = 12; D.tb.v = Math.min(D.tb.v, 2); G.snd.play('horn'); G.sfx.pop(); G.big('ACHOO!', '', 900); G.E.shakeA = Math.max(G.E.shakeA || 0, 0.5); }); });
    G.on('join', () => { if (!D.apart) return; D.apart = false; D.joined = true; D.tr.s = D.S.three; D.tr.v = D.tb.v = 0; D.tb.s = D.tr.s + D.more - TAIL; G.points(100, G.P.b.pos); G.snd.play('win'); G.big('TOGETHER AGAIN!', '', 1300); D.happy = 2; G.hostAfter(1.2, () => G.emit('stop', { n: 3 }));   /* (not lost when the host's page is loaded anew just now) */ });
    G.on('back', ({ n }) => { const c = D.ch[n]; if (c.state !== 'wrong') return; G.lose(5, c.F[0].at); G.snd.play('bump'); G.sfx.aww(); G.say('ab', 'The wrong way! Back!', 1500); c.state = 'back'; D.tr.v = -2; });
    G.on('tp', (q) => { if (G.host) return; for (const [t, s, v] of [[D.tr, q.s, q.v], [D.tb, q.b, q.u]]) { const e = s + v * 0.1 - t.s; if (Math.abs(e) > 6) { t.s = s; t.v = v; } else t.fix = e; } });
    G.on('try', ({ why }) => { if (D.step !== 8) return; D.runBack = true; D.tr.v = Math.min(D.tr.v, 3); D.fear = 1.6; G.sfx.aww(); G.say('ab', G.mode === 'solo' ? (G.host && document.body.classList.contains('tt-touch') ? 'Hold the stick UP!' : 'Hold ▲ all the way!') : why === 'v' ? 'Too slow! {B}, full speed!' : 'It is afraid! {A}, light, please!', 2200); });
    G.on('jump', () => { if (D.step !== 8) return; D.step = 9; G.points(100, G.P.a.pos); G.snd.play('whistle', 3); G.big('JUMP!', '', 900); G.hostAfter(0.45, () => G.win()); });
  },
  // he hops on: an arc from where he is to his place on the gecko
  hop(G, D, w, secs, high) { const p = G.P[w]; if (p.carry) p.carry.lock(false); D.seat[w] = { k: 0, secs, high, from: p.pos.clone(), yaw: p.yaw, to: 'train' }; p.held = true; G.speed(w, 0); G.pose(w, ''); G.snd.play('lift'); },
  sit(G, D, w, to) { const p = G.P[w]; if (to) { D.seat[w] = { k: 1, to }; p.held = true; G.speed(w, 0); G.FIG[w].both(to === 'wheel' ? D.lever[w] : D.hands[w]); } else { D.seat[w] = null; p.held = p.ride = false; G.speed(w, 1); G.FIG[w].both(null); p.vel.set(0, 0, 0); G.look(w, null); } },
  // he hops off onto the floor beside the train
  off(G, D, w, n) { const p = G.P[w], a = w === 'a', q = n === 3 ? [a ? -17 : -13, P3.z1 - 3] : [P2.x1 - 3.4, P2.head + (a ? 0 : 5)], g = D.F.flat(SIDE[w], V(q[0], a ? 0 : -0.7, q[1])); G.FIG[w].both(null); D.seat[w] = { k: 0, secs: 0.9, high: 1.6, from: p.pos.clone(), yaw: p.yaw, to: 'floor', x: g.x, z: g.z, yaw1: n === 3 ? PI : a ? -0.4 : 0.4 }; G.look(w, null); },
  // a knock on the floor: the partner sees a ring of light at the same place on his own side
  knocks(G, D) { D.kn = {}; for (const w of WHO) { const g = noCast(new THREE.Mesh(new THREE.RingGeometry(0.55, 0.78, 36).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ color: USE, transparent: true, opacity: 0, depthWrite: false, fog: false }))); g.visible = false; D.side(-SIDE[w]).add(g); D.kn[w] = { g, t: 9 }; } },

  start(G) { const D = G.data; this.look(D, 1); if (!D.teach.isNew()) D.film.first(); D.teach.start(); },   // (who sees what is known before the first picture)
  power(G, w, on) { const D = G.data; D.pw[w] = on; if (!on || D.seat[w]) return; const k = D.kn[w], p = G.P[w].pos, v = D.F.world(SIDE[w], V(p.x, 0, p.z)); v.y = SIDE[w] > 0 ? -0.7 : 0; D.F.flat(-SIDE[w], v); k.g.position.set(v.x, 0.04, v.z); k.t = 0; G.act(w, 'use'); G.snd.play('tock', 2); },
  // GRAB shines only when a press helps: at the wheel, not with a cube in his hands (the flap takes it by itself, a child who presses what shines would drop it again and again)
  took(G, w) { if (G.data.step === 4) window.TT.HUD.busy(w, 'grab', false); },
  atWheel: (G, w) => { const D = G.data, m = D.lever[w].mesh.position, p = G.P[w].pos; return D.step === 7 && D.arms.state === 'turn' && !D.arms.hold[w] && Math.hypot(p.x - m.x, p.z - m.z) < 3.2; },
  grab(G, w) { const D = G.data, A = D.arms; if (D.step !== 7 || A.state !== 'turn') return false; if (A.hold[w]) { if (G.T - A.since[w] > 2) G.emit('grip', { w, on: false }); return true; } if (!this.atWheel(G, w)) return false; G.emit('grip', { w, on: true }); return true; },   // (a second tap right after the first does not let go)
  useful(G, w, it) { const c = G.data.cubes.find((x) => x.it === it); return !!c && c.state === 'over'; },

  // the row he still has to climb over: the button there is up as a step
  climbs: (D, G, w) => D.pinRows.find((r) => r.o === w && r.done && D.step < 3 && !D.seat[w] && G.P[w].pos.z < r.z + 3.9 && !(G.P[w].ground && G.P[w].pos.y > 1.9)) || null,   // (he stands on the ledge = he is up, the way goes on)
  // where he should go now (the arrows on the floor)
  // JUMP shines: while he climbs up, and beside a button that waits (whichever one it is)
  jumps(D, G, w) { const p = G.P[w], r = D.pinRows[D.step]; if (!p.ground || D.seat[w]) return false; if (this.climbs(D, G, w)) return true; return !!(r && r.q && !r.done && !r.call && p.pos.y < 0.6 && (r.w === w || G.mode === 'solo')) && r.P.some((x, i) => { const s = x.S[SIDE[w]]; return !!s && !r.shut.includes(i) && Math.hypot(s.x - p.pos.x, s.z - p.pos.z) < 1.6; }); },
  goal(G, w) {
    const D = G.data, S = SIDE[w], at = (x, z, stop = 0.8) => { const f = D.F.flat(S, V(x, S > 0 ? 0 : -0.7, z)); return { x: f.x, z: f.z, in: 'c', stop }; }, to = (p, stop = 0.8) => ({ x: p.x, z: p.z, in: 'c', stop }); if (D.seat[w]) return null; const up = this.climbs(D, G, w); if (up) return G.P[w].pos.y > 0.4 && G.P[w].pos.z > up.z - 1.3 ? at(P1.pins[up.right], up.z + 3.2, 0) : at(P1.pins[up.right], up.z, 0);   /* (right onto the step and from there up to the ledge: the arrow ended one step before it) */
    if (D.step < 2) { const r = D.pinRows[D.step]; return r.w === w || G.mode === 'solo' ? at(-52, r.z - 2.4, 1) : null; }
    if (D.step === 2 || D.step === 5) return to(D.pads[w][D.step === 2 ? 0 : 1].position, 0.5);   // (the arrow goes out about 0.8 m before `stop`: the place itself must count from further away, or he stands before it and nothing happens)
    if (D.step === 4) { const c = G.P[w].carry && D.cubes.find((x) => x.it === G.P[w].carry); if (c) { const q = this.gate2(w); return c.state === 'over' ? at(q.x, q.z, 0.5) : at(...P2.flap[w], 0.5); } const m = D.cubes.find((x) => x.state === 'over' && x.of === w); if (m) return to(m.it.pos, 0.9); const L = this.asked(D, G, w); return L.length ? at(this.middle(L), P2.cubeZ, 3) : null; }
    if (D.step === 7 && D.arms.state === 'turn') return to(D.lever[w].mesh.position, 0.8);
    return null;
  },

  // the cubes he may choose from now: the answers of the partner's question on his side of the floor        their middle, as x of the world above
  asked(D, G, w) { const U = D.ord[G.other(w)]; return D.step !== 4 || !U.q[U.i] || U.busy ? [] : D.cubes.filter((c) => c.w === w && c.state === 'home' && c.item && c.it.mesh.visible); },
  arms3: (D, w) => D.arms.B.filter((q) => !q.none).map((q) => (w === 'a' ? q.top : q.low).face),
  middle: (L) => { const X = L.map((c) => P2.cubes[c.w][c.i]); return (Math.min(...X) + Math.max(...X)) / 2; },
  // what he has to see now, [key, place]: the answers of a question that has just opened, then the flap for the cube in his hands (shared/future/eye.js)
  sees(G, D, w) {
    const s = SIDE[w], p = G.P[w].pos, low = { pitch: G.mode !== 'split' && innerHeight < 480 ? 0.1 : small(G) ? 0.08 : upright(G) ? 0.25 : 0.15 }, at = (x, z) => { const f = D.F.flat(s, V(x, s > 0 ? 0 : -0.7, z)); return { x: f.x, z: f.z }; }, by = (q, d) => (Math.hypot(p.x - q.x, p.z - q.z) < d ? null : q);
    if (D.step < 2) { const r = D.pinRows[D.step]; return !r.q || (r.w !== w && (G.mode !== 'solo' || this.climbs(D, G, w))) ? [] : ['row' + D.step, p.z > r.z - 3 ? null : { ...at(-52, r.z + 5), pitch: D.under(w, (r.w === w ? r.G : r.H).map((g) => g.face), low.pitch) }]; }   // (low: the lens looks higher, the words stand under his cards)
    if (D.step === 4) { const h = G.P[w].carry && D.cubes.find((c) => c.it === G.P[w].carry), U = D.ord[G.other(w)]; if (h) { const g = this.gate2(w), q = h.state === 'over' ? [g.x, g.z] : P2.flap[w]; return ['to' + h.it.id + h.state + U.tries, by(at(...q), 3.2)]; } const L = this.asked(D, G, w); return L.length ? ['cubes' + U.i + '.' + U.tries, p.z > P2.cubeZ - 2.6 ? null : { ...at(this.middle(L), P2.cubeZ + 3), pitch: D.under(w, L.map((c) => (c.eye.position.copy(c.it.pos), c.eye)), low.pitch) }] : []; }
    if (D.step === 2 || D.step === 5) { const q = D.pads[w][D.step === 2 ? 0 : 1].position; return this.climbs(D, G, w) ? [] : ['gecko' + D.step, by({ x: q.x, z: q.z }, 3)]; }
    if (D.step === 7) { const A = D.arms; return A.state === 'go' || (A.state === 'turn' && !A.hold[w]) ? ['rails', { ...at(-27.8, -58), pitch: D.under(w, this.arms3(D, w), D.vw.pitch, D.vw.pitch + DEEP) }] : []; }   // (the wheel lies on this side of him: the lens stays on the three rails, he walks towards it, and the answers never leave the picture)
    return []; },

  // ---------- every step of the game
  update(G, dt) {
    const D = G.data, P = G.P; D.T += dt; if (G.host) this.ask(G, D); D.mate.tick(); D.pal(); const solo = G.mode === 'solo';
    for (const r of D.pinRows) for (const p of r.P) { p.k += cl(p.to - p.k, -dt * 1.6, dt * 1.6); p.jolt = Math.max(0, (p.jolt || 0) - dt * 2.4); p.draw((r.k ? -0.16 : 0.16) * Math.sin(PI * p.jolt)); }
    if (D.step < 2) { const r = D.pinRows[D.step], p = P[r.w], me = solo ? G.active : r.w, press = (i) => { if (r.shut.includes(i) || G.T - (r.sent || -9) < 0.7) return; r.sent = G.T; r.call = null; G.emit('pin', { n: r.n, i }); };
      if (me === r.w) { r.call = null; if (G.moves(r.w)) r.P.forEach((q, i) => { if (p.on && p.on === q.S[SIDE[r.w]]) press(i); }); }
      // ALONE and this row is the friend's: he stands on the button he means, the friend jumps on the same one from the other side
      else if (r.q && !G.S.redo) { const q = P[me]; if (!r.call) r.P.forEach((x, i) => { if (q.on && q.on === x.S[SIDE[me]] && !r.shut.includes(i) && G.T - (r.sent || -9) > 0.7) { r.call = { i, t: G.T }; x.jolt = 0.5; G.snd.play('tock', 2); } }); else if (p.on && p.on === r.P[r.call.i].S[SIDE[r.w]]) press(r.call.i); else if (G.T - r.call.t > (this.climbs(D, G, r.w) ? 14 : 5)) press(r.call.i); } }
    if (D.step === 2 || D.step === 5) { const n = D.step === 2 ? 0 : 1; for (const w of WHO) { const q = D.pads[w][n].position, p = P[w].pos; if (!D.seat[w] && (solo || G.moves(w)) && Math.hypot(p.x - q.x, p.z - q.z) < 1.9 && G.T - (D.sent[w] || -9) > 1) { D.sent[w] = G.T; G.emit('board', { w }); } } if (G.host && WHO.every((w) => D.seat[w] && D.seat[w].k >= 1) && this.once(D, 'go' + D.step)) G.after(0.7, () => G.emit('go', { code: D.step === 2 && !TOLD && G.mode !== 'solo' })); }
    if (D.step === 4) this.cubeStep(G, D, dt); this.crankStep(G, D, dt); this.move(G, D, dt); this.shine(G, D, dt); this.words(G, D); this.eyes(G, D, dt);
  },
  // alone: where the friend waits on his side (p4mate.js brings him there), he walks about round it
  waits(G, m) {
    const D = G.data, S = SIDE[m], at = (x, z, r) => { const f = D.F.flat(S, V(x, S > 0 ? 0 : -0.7, z)); return { x: f.x, z: f.z, r }; }; if (this.climbs(D, G, m)) return null;
    if (D.step < 2) { const r = D.pinRows[D.step]; return at(r.w === m ? -52 : -50, r.z - 3.2, 1); } if (D.step === 4) { const f = D.flaps[G.active].far; return { x: f.x, z: f.z + 1.9, r: 1.4 }; } return null; },
  once(D, k) { return D.told[k] ? false : (D.told[k] = true); },

  // can he walk to it: is it on (or at the edge of) the floor of the second stop on his own side
  reach(D, w, p) { const s = SIDE[w], q = D.F.flat(s, V(P2.x0, 0, P2.z0)), r = D.F.flat(s, V(P2.x1, 0, P2.z1)), m = 0.9; return p.x > Math.min(q.x, r.x) - m && p.x < Math.max(q.x, r.x) + m && p.z > Math.min(q.z, r.z) - m && p.z < Math.max(q.z, r.z) + m; },

  // ---------- the cubes through the floor
  cubeStep(G, D, dt) {
    for (const w of WHO) {
      const f = D.flaps[w], it0 = G.P[w].carry, c0 = it0 && D.cubes.find((c) => c.it === it0), p = G.P[w].pos;
      if (c0 && (G.mode === 'solo' || G.moves(w))) { if (c0.state === 'home' && f.t < 0 && Math.hypot(p.x - f.flat.x, p.z - f.flat.z) < 2.2 && G.T - (f.sent || -9) > 0.8) { f.sent = G.T; G.emit('flap', { w, id: it0.id }); } if (c0.state === 'over' && c0.of === w) { const q = this.gate2(w), g = D.F.flat(SIDE[w], V(q.x, SIDE[w] > 0 ? 0 : -0.7, q.z)); if (Math.hypot(p.x - g.x, p.z - g.z) < 2 && G.T - (f.sl || -9) > 0.8) { f.sl = G.T; G.emit('load', { w, id: it0.id }); } } }
      if (f.t < 0) continue; f.t += dt; const c = f.c, it = c.it;
      if (!f.ok) { f.g.rotation.x = 0.35 * Math.sin(f.t * 22) * Math.exp(-f.t * 4); if (f.t > 0.4 && !f.home) { f.home = true; it.to(it.home, 0.9, 2.6); } if (f.t > 1.5) { f.t = -1; f.home = false; f.g.rotation.x = 0; it.locked = !it.mesh.visible; c.state = 'home'; } continue; }
      // the plate turns over once, the cube goes down here and comes up there
      const u = cl((f.t - 0.35) / 1), here = u < 0.5, q = here ? f.flat : f.far, e = here ? 1 - u * 2 : u * 2 - 1; f.g.rotation.x = PI * sm(u); it.fly = null; it.rest = true; it.on = null; it.yaw = PI; if (f.t < 0.35) it.pos.lerp(_d.set(f.flat.x, 0.35, f.flat.z), 1 - Math.exp(-14 * dt)); else it.pos.set(q.x, 0.35 - 0.8 * (1 - e), q.z); c.s = 0.35 + 0.65 * sm(e);
      if (f.t >= 1.35) { f.t = -1; f.g.rotation.x = 0; c.s = 1; it.rest = false; it.vy = 1.5; it.locked = false; c.state = 'over'; c.of = G.other(w); it.home.set(f.far.x, 0, f.far.z); it.lay = null; it.lone = 0; G.snd.play('pop', 4); }   // (lay = where it lay before: that is on the OTHER side now. With it the rule `comes` would fly the cube back to where its new owner cannot go)
    }
    // whatever happens: a cube that nobody holds and that lies where the one who needs it cannot go is back at its place after 4 s
    if (G.host) for (const c of D.cubes) { const it = c.it; if ((c.state !== 'home' && c.state !== 'over') || !it.mesh.visible || it.held || it.fly || it.locked || this.reach(D, c.state === 'over' ? c.of : c.w, it.pos)) { c.far = 0; continue; } if ((c.far = (c.far || 0) + dt) > 4) { c.far = 0; G.emit('cubeback', { id: it.id }); } }
  },

  // ---------- the wheel
  crankStep(G, D, dt) {
    const A = D.arms, T = D.track, W = D.wheel; for (const w of WHO) { const on = this.atWheel(G, w); if (on !== !!D.shines[w]) { D.shines[w] = on; G.hot(w, 'grab', on); } }
    if (A.state === 'turn') {
      const st = WHO.map((w) => (A.hold[w] ? G.stick(w).y : 0)), one = G.mode === 'solo' && A.hold.a && A.hold.b ? st[G.active === 'a' ? 0 : 1] : 0, ya = one || st[0], yb = one || st[1], ready2 = A.hold.a && A.hold.b, both = ready2 && ya * yb > 0.1, want = both ? Math.sign(ya) * 0.46 : 0; A.v += (want - A.v) * Math.min(1, dt * 5);
      let e = -1; P3.exits.forEach((x, i) => { if (!A.shut[i] && Math.abs(A.a - x * PI / 180) < 0.12) e = i; }); if (!both && e >= 0) { A.v *= Math.exp(-6 * dt); A.a += (P3.exits[e] * PI / 180 - A.a) * (1 - Math.exp(-5 * dt)); } A.a = cl(A.a + A.v * dt, BACK, P3.exits[2] * PI / 180 + 0.05); A.phi -= A.v * dt * 2.4; if (both && G.T - A.tick > 0.28) { A.tick = G.T; G.snd.play('tock', Math.round((A.a + 1.6) * 3)); }
      if (e !== A.at) { A.at = e; A.rest = 0; if (e >= 0) G.snd.play('switch'); } if (e >= 0 && !both && ready2) { A.rest += dt; if (A.rest > 0.85 && G.host && A.q && G.T - A.asked > 1) { A.asked = G.T; G.emit('exit', { i: e }); } } else A.rest = 0;
      if ((ya || yb) && !both && ready2 && G.T - A.say > 3) A.say = G.T;   /* (his card says it for 2.5 s) */
      if (G.host && G.mode === 'room' && G.T - A.sent > 0.4) { A.sent = G.T; G.emit('spin', { a: +A.a.toFixed(3), p: +A.phi.toFixed(3) }); } }
    T.spin = A.a; D.arm.rotation.y = A.a; W.g.rotation.y = A.phi;
    for (const [w, n] of [['a', 1], ['b', 3]]) { const g = W.grip(n), m = D.lever[w].mesh; g.updateWorldMatrix(true, false); g.getWorldPosition(_o); _d.set(0, 0, 1).applyQuaternion(g.getWorldQuaternion(_t.q)); _o.y = SIDE[w] > 0 ? 0 : -0.7; D.F.flat(SIDE[w], _o); m.position.copy(_o); m.rotation.y = Math.atan2(SIDE[w] * _d.x, _d.z); }
  },

  // ---------- the train: {b} gives the speed, the lights give the way
  move(G, D, dt) {
    const S = D.S, tr = D.tr, tb = D.tb, K = D.gecko, T = D.track, there = (t) => t.v < 0.05 && t.lim - t.s < 0.05, all = WHO.every((w) => D.seat[w] && D.seat[w].k >= 1 && D.seat[w].to === 'train');
    const y = !all ? 0 : G.mode === 'solo' ? (D.step === 8 ? G.stick(G.active).y : D.mate.speed(D.ch.some((c) => c.state === 'ask'))) : G.stick('b').y, gas = D.gas = D.pw.b || y > 0.4 ? FAST : y < -0.4 ? 0 : EASY;
    // it drives on to its limit and stops there softly by itself
    const go = (t, want, up = 5) => { if (t.wait > 0) { t.wait -= dt; t.v -= t.v * Math.min(1, dt * 5); t.s += t.v * dt; return; } const room = t.lim - t.s, top = Math.sqrt(Math.max(0, 16 * room)); t.v += cl(Math.min(want, top) - t.v, -11 * dt, up * dt); if (t.v > top) t.v = top; t.s = Math.min(t.lim, t.s + t.v * dt); if (room < 0.02) { t.s = t.lim; t.v = 0; } };
    const reverse = (t, to, v) => { t.v += cl(-v * Math.min(1, (t.s - to) / 5 + 0.12) - t.v, -14 * dt, 14 * dt); t.s += t.v * dt; if (t.s > to + 0.05) return false; t.s = to; t.v = 0; return true; };
    for (const t of [tr, tb]) if (t.fix) { const e = t.fix * (1 - Math.exp(-4 * dt)); t.s += e; t.fix -= e; }
    if (D.step === 3) {
      let lim = S.two, wrong = null; for (const c of D.ch) if (c.kind !== 'gap') { if (c.state === 'idle' && c.q && tr.s > c.at - (c.kind === 'gate' ? 26 : 46) && !(D.code > G.T)) { c.state = 'ask'; G.snd.play('net'); } if (c.state === 'wrong') { wrong = c; lim = Math.min(lim, c.at + 33.6); } else if (c.state !== 'open') lim = Math.min(lim, c.at); } tr.lim = lim;
      const back = D.ch.find((c) => c.state === 'back'), near = D.ch.find((c) => c.kind !== 'gap' && c.state === 'ask' && c.at - tr.s < 9);
      if (back) { if (reverse(tr, back.at, 8)) { back.state = 'ask'; for (const b of back.buffers) b.show(false); back.F.forEach((f, i) => { if (back.shut[i]) f.to = 0; }); } } else { go(tr, near ? Math.min(gas, 5) : gas); if (wrong && there(tr) && G.host && this.once(D, 'back' + wrong.n + wrong.tries)) G.emit('back', { n: wrong.n }); }
      tb.s = tr.s - TAIL; if (there(tr) && lim === S.two && G.host && this.once(D, 'stop2')) G.emit('stop', { n: 2 });
    } else if (D.step === 6 && !D.apart && !D.joined) {   // it goes to the points, breathes in, …
      tr.lim = S.sneeze + 0.8; go(tr, D.sneezed ? 3 : gas < 1 ? 3 : 6); tb.s = tr.s - TAIL; if (tr.s > S.sneeze - 5 && G.host && this.once(D, 'sneeze')) G.emit('sneeze', {});
    } else if (D.step === 6 && D.apart) {   // … and there are two trains
      const s0 = T.s0('tail'), s1 = T.s1('tail'), [p0, p1] = D.points.tail; p0.to = tr.s > s0 + 14 ? 1 : 0; p1.to = tr.s > s1 + 6 ? 1 : 0; const next = D.gapS.find((c) => c.state !== 'open'); tr.lim = next ? next.wait : S.three; go(tr, 9.5, 7);
      let lim = tr.s + D.more - TAIL; if (p0.now < 0.95) lim = Math.min(lim, s0 - 3.4); if (p1.now < 0.95) lim = Math.min(lim, T.s1('tail', 'b') - 12); for (const c of D.gapS) { if (c.state === 'idle' && c.q && tb.s > c.at - 26 && !(D.still > G.T)) {   /* (not under the big word) */ c.state = 'ask'; G.snd.play('net'); } if (c.state !== 'open') lim = Math.min(lim, c.at); } tb.lim = lim; go(tb, !next && G.mode === 'solo' ? 15 : gas);   /* (ALONE nothing is left to answer here: he catches up fast) */
      if (G.host && !next && there(tr) && tb.s > lim - 0.12 && this.once(D, 'join')) G.emit('join', {});
    } else if (D.step === 7) { const A = D.arms; if (A.state === 'go' && WHO.every((w) => !D.seat[w])) { tr.lim = S.arm; go(tr, 9); if (there(tr)) { A.state = 'turn'; G.snd.play('switch'); } } tb.s = tr.s + D.more - TAIL;
    } else if (D.step === 8) {
      if (!all) { tr.lim = tr.s; tr.v = 0; } else if (D.runBack) { if (reverse(tr, S.arm, 7)) { D.runBack = false; D.told.try = false; D.runLight = 0; } }
      else { tr.lim = S.end - 4; go(tr, gas > 7 ? 13 : gas < 1 ? 0 : 6, 7); if (tr.s > S.arm + 14) D.fear = Math.max(D.fear, 0.35); if (tr.s > S.end - 12 && G.host && this.once(D, 'try')) { if (tr.v > 9 && D.runLight > 0.5) G.emit('jump', {}); else G.emit('try', { why: tr.v > 9 ? 'l' : 'v' }); } } tb.s = tr.s + D.more - TAIL;
    } else if (D.step === 9 && G.playing) { tr.s = Math.min(S.end - 3, tr.s + tr.v * dt); tb.s = tr.s + D.more - TAIL; }
    if (G.host && G.mode === 'room' && (tr.v || tb.v) && G.T - D.tp > 0.5) { D.tp = G.T; G.emit('tp', { s: +tr.s.toFixed(2), v: +tr.v.toFixed(2), b: +tb.s.toFixed(2), u: +(D.apart ? tb.v : tr.v).toFixed(2) }); }
    { const c = D.gate, k = c.k + cl((c.state === 'open' ? 0 : 1) - c.k, -dt * 2.5, dt * 2.5); if (k !== c.k || !c.set) { c.k = k; c.set = true; for (const b of c.bars) b.set(k); } }
    // the bars of light: his own device says whether he came through
    for (const b of D.bars) { const u = ((G.T + b.off) % 3.4) / 3.4; b.k += cl((u > 0.56 ? 1 : 0) - b.k, -dt * 5, dt * 5); b.set(b.k); if (b.passed || D.step !== 3 || !G.mine('b') || G.T - (b.sent || -9) < 0.8) continue; const d = b.s - tb.s; if (d < 2.1 && d > 0 && b.k > 0.6 && tr.v > 0) { b.sent = G.T; G.emit('bar', { i: b.i, hit: true, s: tr.s }); } else if (d < -1.5) { b.sent = G.T; G.emit('bar', { i: b.i, hit: false }); } }
    for (const k in D.points) for (const p of D.points[k]) if (p.now !== p.to) { p.now += cl(p.to - p.now, -dt * 1.9, dt * 1.9); p.set(p.now); }
    // the gecko on its rail
    K.on(D.topRail, tr.s, 1, 'Head', 'Body1'); K.on(D.flatRail(D.step >= 6 ? 'b' : 'a'), tb.s, -1, 'Rear'); K.go(Math.abs(tr.v)); K.p.lever += ((gas > 7 ? 1 : gas < 1 ? -1 : 0.1) - K.p.lever) * Math.min(1, dt * 8); K.p.jet += (cl((D.apart ? tb.v : tr.v) / 11) * (gas > 7 ? 1 : 0.55) - K.p.jet) * Math.min(1, dt * 5); K.p.lamp[0] = D.lamp[0]; K.p.lamp[1] = D.lamp[1]; K.update(dt);
    for (const w of WHO) this.seatStep(G, D, w, dt);
    for (const c of D.cubes) if (c.state === 'on') { this.loadAt(D, c.of, c.on, c.it.pos); c.it.rest = true; c.it.on = null; c.it.fly = null; c.it.yaw = G.P[c.of].yaw; c.s += (0.72 - c.s) * Math.min(1, dt * 6); }
  },
  // he stands where his place on the gecko (or at the wheel) is now
  seatStep(G, D, w, dt) {
    const s = D.seat[w], p = G.P[w], o = _o; if (!s) return; let yaw;
    if (s.to === 'wheel') { const m = D.lever[w].mesh; yaw = m.rotation.y; o.set(m.position.x - Math.sin(yaw) * 0.61, 0, m.position.z - Math.cos(yaw) * 0.61); }
    else if (s.to === 'floor') { o.set(s.x, 0, s.z); yaw = s.yaw1; }
    else { const N = D.gecko.N, n = N[w === 'a' ? 'Head_stand' : 'Rear_stand']; n.updateWorldMatrix(true, false); n.getWorldPosition(o); if (w === 'b') D.F.flat(-1, o); _d.set(0, 0, 1).applyQuaternion(N[w === 'a' ? 'Head' : 'Rear'].quaternion); yaw = Math.atan2(_d.x, _d.z) + (w === 'a' ? D.lamp[0] * PI / 180 : 0); }
    p.held = true; p.ride = s.to !== 'floor'; p.on = p.fr = p.so = p.pull = null; p.jump = false;
    if (s.k < 1) {
      s.k = Math.min(1, s.k + dt / s.secs); const e = s.k; p.pos.lerpVectors(s.from, o, e); p.pos.y += s.high * 4 * e * (1 - e); p.yaw = s.yaw + turnTo(s.yaw, yaw) * sm(e); p.ground = false; p.air = 0.3; p.vel.set(0, s.high * 4 * (1 - 2 * e) / s.secs, 0);
      if (s.k >= 1) { G.sfx.thud(); p.vel.set(0, 0, 0); p.ground = true; if (s.to === 'floor') { D.seat[w] = null; p.held = p.ride = false; G.speed(w, 1); p.snaps.length = 0; } else G.FIG[w].both(D.hands[w]); }
    } else { p.pos.copy(o); p.yaw = yaw; p.vel.set(0, 0, 0); p.ground = true; p.air = 0; if (s.to === 'wheel' && Math.abs(D.arms.v) > 0.05) p.vel.set(Math.sin(yaw) * 1.1, 0, Math.cos(yaw) * 1.1); }
    p.safe.copy(p.pos);
  },

  // ---------- the lamp of {a}: the stick turns it to the flower on that side
  shine(G, D, dt) {
    const K = D.gecko, h = K.N.Head, on = D.seat.a && D.seat.a.k >= 1 && D.seat.a.to === 'train', st = !on ? Z0 : G.mode === 'solo' && G.active === 'b' ? { x: -G.stick('b').x, y: G.stick('b').y } : G.stick('a');   /* (ALONE his own stick turns the lamp, from underneath left is right) */ _d.set(0, 0, 1).applyQuaternion(h.quaternion); const yaw = Math.atan2(_d.x, _d.z), ang = (p) => turnTo(yaw, Math.atan2(p.x - h.position.x, p.z - h.position.z)); let to = null;   // (ang: + = on his left)
    if (on) {
      for (const c of D.ch) if (c.state === 'ask' && c.F.every((f) => f.at.distanceTo(h.position) < 46)) { const [l, r] = ang(c.F[0].at) > ang(c.F[1].at) ? c.F : [c.F[1], c.F[0]]; to = st.x < -0.35 ? l : st.x > 0.35 ? r : to; if (to && c.shut[c.F.indexOf(to)]) to = { at: to.at, dead: true }; }
      if (!to && (D.step === 3 || D.step === 6) && Math.abs(st.x) > 0.35) { let bd = 24; for (const b of D.buds.list) { if (b.lit) continue; const a = ang(b.p), d = b.p.distanceTo(h.position); if (Math.abs(a) > 1.75 || a * st.x > 0 || d > bd) continue; bd = d; to = b; } if (!to) to = { free: st.x < 0 ? 55 : -55 }; }
      if (D.step === 8 && !D.runBack && (st.y > 0.4 || D.pw.a || (G.mode === 'solo' && G.stick(G.active).y > 0.4))) to = D.land; }
    const pt = to && (to.at || to.p); let g = [0, 4]; if (to && to.free) g = [to.free, 6]; else if (pt) g = [cl(ang(pt) * 180 / PI, -110, 110), cl(Math.atan2(pt.y - h.position.y - 3, Math.hypot(pt.x - h.position.x, pt.z - h.position.z)) * 180 / PI, -35, 60)];
    for (const i of [0, 1]) D.lamp[i] += cl((g[i] - D.lamp[i]) * Math.min(1, dt * 9), -260 * dt, 260 * dt); const hit = pt && !to.dead && Math.abs(g[0] - D.lamp[0]) < 7, mine = G.mine('a') && G.T - ((to && to.sent) || -9) > 1;
    for (const c of D.ch) for (const f of c.F) { if (f !== to || !hit) f.charge = Math.max(0, f.charge - dt * 1.4); f.tick(dt); } D.land.tick(dt); for (const b of D.buds.list) if (b !== to) b.charge = 0;
    if (hit && to.home) { to.charge = Math.min(1, to.charge + dt / 1.15); if (to.charge >= 1 && mine) { to.sent = G.T; G.emit('lit', { n: to.home.n, i: to.home.F.indexOf(to) }); } } else if (hit && to.p) { to.charge += dt / 0.22; if (to.charge >= 1 && mine) { to.sent = G.T; G.emit('bud', { i: D.buds.list.indexOf(to) }); } }
    const L = hit && to === D.land; D.runLight = cl((D.runLight || 0) + (L ? dt : -2 * dt)); D.land.to = L ? 1 : 0; D.beamTo = to;
  },

  // ---------- the cards of both
  put(G, D, w, slot, c) { const k = w + slot, h = c ? c[0] + '|' + (c[1] || '') : ''; if (D.html[k] === h || (!h && !D.html[k])) return; D.html[k] = h; G.card(w, slot, c ? c[0] : null, c ? c[1] || '' : '', slot === 'tell' ? 'with' : ''); },   /* (with = this line belongs to the question in 'gate', it stays beside it: ui.js) */
  words(G, D) {
    const N = G.WHO, one = G.mode === 'solo', C = { a: [null, null], b: [null, null] }, ear = { a: null, b: null }, set = (w, gate, tell) => { if (gate) C[w][0] = gate; if (tell) C[w][1] = tell; }, SAY = (w) => `LISTEN TO ${caps(N[w])}: SAY ${markSvg(0, 20)} OR ${markSvg(1, 20)}`;
    const keep = (q, k, f) => { let m = D.keep.get(q); if (!m) D.keep.set(q, m = {}); return m[k] ?? (m[k] = f()); };   // (a card is written once, not in every step)
    // w has the question, o has the answers. ALONE both see it: he need not change only to read
    const ask = (w, q, tag, small) => { if (!q) return; const o = G.other(w); ear[w] = q; set(w, [keep(q, 'a' + one, () => askHtml(q, { small: one ? '' : small || `Say it to ${N[o]}!` })), tag || 'YOUR QUESTION']); if (one) set(o, [keep(q, 'o', () => askHtml(q)), says(w, `${caps(N[w])} SAYS`)]); };
    if (D.step < 2) { const r = D.pinRows[D.step]; ask(r.o, r.q); if (!one) set(r.w, ['Which one?', `LISTEN TO ${caps(N[r.o])}`]); for (const w of one ? WHO : [r.w]) set(w, null, [one && r.call ? `${N[r.w]} jumps!` : '<b>JUMP</b> on the right button!']); }
    else if (D.step === 2 || D.step === 5) { for (const w of WHO) set(w, null, [!D.seat[w] ? (D.seat[G.other(w)] ? `${N[G.other(w)]} is on. Come!` : 'Run to the gecko!') : one || D.seat[G.other(w)] ? 'Here we go!' : `Wait for ${N[G.other(w)]}.`]); }
    else if (D.step === 4) for (const w of WHO) { const O = D.ord[w], o = G.other(w), U = D.ord[o], q = O.q[O.i], u = !U.busy && U.q[U.i]; if (one) { if (u) { ear[o] = u; set(w, [keep(u, 'o', () => askHtml(u)), says(o, `${caps(N[o])} NEEDS`)]); } } else if (q && !O.busy) { ear[w] = q; set(w, [keep(q, 'c', () => askHtml(q, { small: `Say it to ${N[o]}!` })), `YOU NEED ${O.i + 1} OF 2`]); } const h = G.P[w].carry && D.cubes.find((x) => x.it === G.P[w].carry); const go = !(h && h.state === 'home') && !(O.busy && !one) && U.i < 2 && !U.busy; set(w, null, go && !one ? ['Take the right cube: <b>GRAB</b>', `LISTEN TO ${caps(N[o])}`] : [h && h.state === 'home' ? 'Put it into the round flap.' : O.busy && !one ? (h ? 'Bring it to the gecko!' : 'Here is your cube: <b>GRAB</b>') : U.i > 1 ? `${N[o]} has everything. Good!` : U.busy ? `Good! ${N[o]} takes it to the gecko.` : `Take the right cube for ${N[o]}: <b>GRAB</b>`]); }   /* (busy = the right cube is on its way: the solved question does not come back) */
    else if (D.step === 3 && D.code > G.T) for (const w of WHO) set(w, [codeOf()]);
    else if (D.step === 3 || D.step === 6) {
      const c = D.ch.find((x) => x.state === 'ask' && x.q);
      if (c) { const u = G.other(c.r), col = keep(c.q, 'w' + c.shut, () => `<div class="ways">${[0, 1].map((i) => `<span style="display:flex;align-items:center;gap:8px;color:#1c2350;text-shadow:none;background:#fff;border:3px solid ${MARKS[c.mark[i]].css}${c.shut[i] ? ';opacity:.25' : ''}">${markSvg(c.mark[i], 32)}${chip(itemOf(c.q, i))}</span>`).join('')}</div>`); ask(c.r, c.q); if (one) for (const w of WHO) set(w, null, [col, '◀ ▶ SHINE AT THE RIGHT ONE']); else set(u, [col, u === 'b' ? SAY('a') : `LISTEN TO ${caps(N.b)}: SHINE AT THE RIGHT ONE`]); }
      else if (D.step === 6 && !D.apart) { if (!D.joined) for (const w of WHO) set(w, null, ['Hold on!']); }
      else if (one) { for (const w of WHO) set(w, null, ['◀ ▶ Shine at the small lights!']); }
      else if (D.step === 3) { set('a', null, ['◀ ▶ Shine at the small lights!']); set('b', null, ['▲ fast · ▼ brake. Wait at the pink bar!']); } else if (D.apart) { set('a', null, [`Wait for ${N.b}. ◀ ▶ shine!`]); set('b', null, ['▲ Catch your friends!']); } }
    else if (D.step === 7 && (D.arms.state === 'turn' || D.arms.state === 'go')) { const A = D.arms; if (A.q) { const slim = innerHeight < 480;   /* (a phone on its side: three answers are half of the picture, and the three signs stand under them) */ const col = keep(A.q, 'w' + A.shut + slim, () => `<div class="ways"${slim ? ' style="gap:4px;margin-top:2px"' : ''}>${A.q.give.map((g, i) => `<span style="display:flex;align-items:center;gap:8px;color:#1c2350;text-shadow:none;background:#fff;border:${slim ? '2px solid #19c8b8;padding:1px 10px 2px' : '3px solid #19c8b8'}${A.shut[i] ? ';opacity:.25' : ''}"><b style="color:#12a99b;font-size:${slim ? 19 : 24}px">${i + 1}</b>${chip(itemOf(A.q, i), slim)}</span>`).join('')}</div>`); ask('a', A.q); if (one) for (const w of WHO) C[w][0][0] += col; else set('b', [col, `LISTEN TO ${caps(N.a)}: SAY 1, 2 OR 3`]); }
      for (const w of WHO) set(w, null, [A.state === 'go' ? 'Which rail: 1, 2 or 3?' : A.hold.a && A.hold.b ? (G.T - A.say < 2.5 ? 'Push together! Both ▲ or both ▼.' : one ? '▲ ▼ Turn it. Let go at the right rail!' : '▲ ▼ Push together. Let go at the right rail!') : A.hold[w] ? `${N[G.other(w)]} is coming.` : A.hold[G.other(w)] ? `${N[G.other(w)]} is at the wheel. Come: <b>GRAB</b>` : 'Take the wheel: <b>GRAB</b>']); }
    else if (D.step === 8) { set('a', null, ['▲ Hold it! Light for the jump!']); set('b', null, [one ? '▲ Hold it! Light for the jump!' : '▲ Hold it! Full speed!']); }
    if (D.step < 3) for (const w of WHO) if (this.climbs(D, G, w)) set(w, null, ['Climb up: <b>JUMP</b>!']);
    // what is to be heard: once when the question comes; a question that is ONLY to be heard comes again every seven seconds
    for (const w of WHO) { const q = ear[w], h = D.heard[w]; if (!q || !q.ask.sound) continue; const only = !q.ask.text && !q.ask.pic && !q.ask.tr; if (h && h.q === q && !(only && G.T - h.t > 7 && h.n < 5)) continue; if (D.hush > G.T) continue; D.heard[w] = { q, t: G.T, n: h && h.q === q ? h.n + 1 : 1 }; if (G.mine(w)) { D.hush = G.T + 2.6; if (!G.S.redo) sayAsk(q); } }
    for (const w of WHO) { this.put(G, D, w, 'gate', C[w][0]); this.put(G, D, w, 'tell', C[w][1]); } G.quiet = !!(C.a[0] || C.b[0]) && D.step !== 4 && !D.teach.on;
    for (const w of WHO) { const r = D.pinRows[D.step]; G.slim(w, r ? (one || r.w === w) && Math.abs(G.P[w].pos.z - r.z) < 6 : w === 'b' && D.step === 7 && D.arms.hold.b); }   // (a phone: he stands before the words, the card makes room)
  },

  // ---------- both lenses: ahead along the rail on the ride, to what matters at the stops
  eyes(G, D, dt) {
    const T = D.track, ride = WHO.some((w) => D.seat[w] && D.seat[w].to === 'train'), tall = upright(G), asks = D.ch.find((c) => c.state === 'ask'), to = WHO.some((w) => D.arms.hold[w]) ? (tall ? WHEELT : WHEEL) : ride ? (tall && asks ? RIDET : RIDE) : D.step === 7 && /go|turn/.test(D.arms.state) ? (tall ? RAILST : RAILS) : D.step < 2 && innerHeight < 480 ? LYING : tall && D.step < 2 ? TALL : FOOT;   /* (a phone on its side: the boards of the pins stand under the cards, not behind them. Upright it sees 36 degrees: further away, so that all three answers are in the picture. The lens looks higher where big signs stand: then they are under the cards, not behind them) */ const up = small(G) && (to === RAILST || to === WHEELT) ? 0.13 : innerHeight < 480 && G.mode !== 'split' && (to === RAILS || to === WHEEL) ? 0.17 : 0; const dip = to === FOOT || to.pitch > 0.2 ? 0 : Math.max(0, ...(G.mode === 'solo' ? [G.active] : WHO).map((w) => -window.TT.CAMS[w].pitch)), rise = dip ? Math.max(0, 1.8 + to.dist * (tall ? 1.22 : 1) * Math.sin(dip) - to.high) : 0;   /* (at the rails: the steeper the lens looks up, the higher it stands. It stays over the floor and the fence is not before him) */ for (const k of ['dist', 'high', 'pitch']) { D.vw[k] += (to[k] - (k === 'pitch' ? up : k === 'high' ? -rise : 0) - D.vw[k]) * (1 - Math.exp(-2.2 * dt)); G.view[k] = D.vw[k]; }
    for (const w of WHO) {
      const s = D.seat[w]; if (!s || s.to === 'floor') { const p = G.P[w].pos, r = D.step < 3 && D.pinRows.find((q) => q.w !== w && p.z > q.z + 3.6 && p.z < q.z + (D.looks[w] ? 9.4 : 8.6)); if (r) { const q = D.pinRows[D.step], mine = q && q.w === w && q.q && !q.done; D.looks[w] = true; if (mine) _o.set(-52, w === 'a' ? 0 : -0.7, q.z + 5); if (mine && w === 'b') D.F.flat(-1, _o); G.look(w, mine ? { x: _o.x, z: _o.z, pitch: D.under(w, q.G.map((g) => g.face), 0.88, 0.4) } : { x: p.x, z: p.z + 20, pitch: 0.88 }); continue; }   /* (just behind the ledge: the lens looks over it) */ if (D.eye(w, ...this.sees(G, D, w))) { D.looks[w] = false; continue; } if (D.looks[w]) { D.looks[w] = false; G.look(w, null); } continue; } D.looks[w] = true;
      if (s.to === 'wheel') { _o.set(-27, w === 'a' ? 0 : -0.7, -58); if (w === 'b') D.F.flat(-1, _o); G.look(w, { x: _o.x, z: _o.z, pitch: D.under(w, this.arms3(D, w), to.pitch - up, to.pitch - up + DEEP) }); continue; }
      const o = T.at((w === 'a' ? D.tr.s : D.tb.s) + 24, 0, _t, w === 'b' && D.step >= 6 ? 'b' : 'a').p; if (asks) o.copy(asks.F[0].at).lerp(asks.F[1].at, 0.5);   /* (a question is open: both flowers are in the picture, also in a bend, and under his cards) */
      if (w === 'b') D.F.flat(-1, o); const lean = RIDE.pitch - (!asks ? 0 : small(G) ? 0.25 : G.mode !== 'split' && innerHeight < 480 ? 0.29 : 0.17); G.look(w, { x: o.x, z: o.z, pitch: asks ? D.under(w, asks.B.map((q) => (w === 'a' ? q.top : q.low).face), lean, 0.25) : lean }); }
  },

  // ---------- every picture
  look(D, dt) { for (const c of [...D.ch, ...D.gapS]) for (const b of c.B) { b.wait = c.state === 'idle' || D.step > (c.kind === 'gap' ? 6 : 3); b.done = !b.wait && c.state !== 'ask'; } for (const b of D.arms.B) { b.wait = D.step < 7 || b.none; b.done = D.step >= 8; } D.look(dt); },
  draw(G, rdt) {
    const D = G.data, T = G.T, K = D.gecko, k = 1 - Math.exp(-8 * rdt); this.look(D, rdt); D.film.tick(rdt); if (G.S.film) { D.beam3.visible = false; return; } if (G.playing && !D.teach.on) D.guide.draw(rdt); D.teach.draw(rdt); D.teach.help(rdt); noNudge(G); litJump(G.playing && WHO.some((w) => (G.mode !== 'solo' || w === G.active) && this.jumps(D, G, w)));
    const n = D.step === 2 ? 0 : D.step === 5 ? 1 : -1; for (const w of WHO) D.pads[w].forEach((p, i) => { p.visible = i === n && !D.seat[w]; if (p.visible) p.tick(T); });
    for (const w of WHO) { const q = D.kn[w]; q.t += rdt; q.g.visible = q.t < 1.4; if (q.g.visible) { const u = (q.t % 0.7) / 0.7; q.g.scale.setScalar(0.5 + 1.7 * u); q.g.material.opacity = 0.9 * (1 - u); } }
    for (const r of D.pinRows) { const k = r.done ? cl((G.T - (r.t1 || 0) - 0.5) / 0.3, 0, 1) : 0; for (const g of r.G) { g.visible = k < 1 && !g.off; g.scale.setScalar(1 - k * 0.98); g.face.visible = r.n <= D.step && !!r.q; } for (const g of r.H) { g.visible = !r.done && !g.off; g.face.visible = r.n <= D.step && !!r.q; } }   // (a row that is done goes away: its old words stood before the new ones)
    for (const c of D.cubes) { c.it.mesh.scale.setScalar(c.s); const who = c.state === 'over' ? c.of : c.w, far = c.state === 'home' && this.asked(D, G, who).includes(c) && Math.hypot(G.P[who].pos.x - c.it.pos.x, G.P[who].pos.z - c.it.pos.z) > (c.tag.on ? 5 : 6), on = D.step === 4 && !!c.item && c.it.mesh.visible && (c.state === 'home' || c.state === 'over') && (far || (c.item.t || '').length > 7); if (on && c.said !== c.item) { c.said = c.item; c.tag.set(c.item, who); } if (on) { c.tag.near = G.P[who].near === c.it; if (c.tag.who !== who) c.tag.look(who); } if (c.tag.on !== on) c.tag.show(on); }   /* (a long word is not to be read on a cube, no word from far away: a label over it) */ D.tags.draw(rdt);
    // the light of the lamp
    const m = D.beam3, to = D.beamTo, at = to && (to.at || to.p); D.beamK += ((to ? 1 : 0) - D.beamK) * (1 - Math.exp(-10 * rdt)); m.visible = D.beamK > 0.02; if (m.visible) { const N = K.N.Head_light; N.updateWorldMatrix(true, false); N.getWorldPosition(m.position); N.getWorldQuaternion(m.quaternion); m.scale.set(1.5 * D.beamK, 1.5 * D.beamK, at ? Math.min(60, at.distanceTo(m.position)) : 13); m.material.opacity = 0.5 * D.beamK; }
    { const v = Math.max(Math.abs(D.tr.v), D.apart ? Math.abs(D.tb.v) : 0), on = G.playing && D.step > 2 ? 1 : 0; G.snd.loop('chug', on * cl(v / 7), { vol: 0.32, rate: 0.75 + v / 18 }); G.snd.loop('motor', on * (D.gas > 7 ? cl((v - 5) / 5) : 0), { vol: 0.22, rate: 0.8 + v / 22 }); }
    // the gecko looks at what comes, is glad, is afraid
    let e = at, a = 0, b = 0; if (!e) for (const c of D.ch) if (c.state === 'ask') e = _o.copy(c.F[0].at).lerp(c.F[1].at, 0.5); if (!e && D.step < 8 && Math.abs(D.tr.v) < 0.3) { let bd = 26; for (const w of WHO) { const q = D.F.world(SIDE[w], V(G.P[w].pos.x, G.P[w].pos.y + 1.2, G.P[w].pos.z)), d = q.distanceTo(K.N.Head.position); if (!D.seat[w] && d < bd) { bd = d; e = _o.copy(q); } } }
    if (e) { const v = K.N.Head.worldToLocal(_d.copy(e)); a = cl(Math.atan2(v.x, v.z), -0.5, 0.5) || 0.01; b = cl(Math.atan2(v.y - 2.4, Math.hypot(v.x, v.z)), -0.35, 0.35); } K.p.look[0] += (a - K.p.look[0]) * k; K.p.look[1] += (b - K.p.look[1]) * k; if (!e && Math.abs(K.p.look[0]) < 0.02) K.p.look[0] = K.p.look[1] = 0; K.p.turn = K.p.look[0] * 22;
    D.happy = Math.max(0, D.happy - rdt); D.fear = Math.max(0, D.fear - rdt); const f = D.fear > 0.05; K.p.jaw += ((D.happy > 0 ? 0.55 : f ? 0.3 : 0) - K.p.jaw) * k; K.p.low += ((f ? 0.55 : 0) - K.p.low) * k; K.p.lid += ((f ? 0.35 : 0) - K.p.lid) * k; K.p.tip = D.happy > 0 ? 7 * Math.sin(T * 9) : 0;
  },
  end(G) { G.data.teach.stop(); G.snd.loop('chug', 0); G.snd.loop('motor', 0); for (const w of WHO) { G.FIG[w].both(null); G.P[w].ride = false; } },
};
