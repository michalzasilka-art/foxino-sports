// TINY TEAM 2 · planet 1 · SPACE DINER (Coder 1, 23 Dec 2026). The orders of BREAKFAST RUSH in a new place with ONE idea: FOOD WITHOUT WEIGHT.
// Food floats. Whoever lets go of it THROWS it: it glides to the tray, into the partner's hands, onto a belt, or it stops and hangs in the air. {a}'s GRAB GLOVE pulls food to him and him to handles.
// {b}'s SPRING PAD throws both of them up one floor. One reads the order, the other one sees what is in the dark capsules: they must talk; the roles change with every order.
// Four orders: the hall (safe), then always something from behind a new word gate (shelves, belt, kitchen). Then THE GREAT MOMENT: the roof opens, weight goes away, one wide picture, both catch what the card says.
// The place is in diner.js (grey boxes now, the kit later), the lost Bips in lost.js, the ending in ends.js.
import * as THREE from '/penalty/lib/three.module.min.js';
import { part, sizeOf } from '../parts.js?v=8';
import { say, listing, pic, ready, word } from '../words.js?v=8';
import * as FUTURE from '/shared/future/future.js?v=1';
import { place, live, hide, load, redress, food, capsule, pad, PLACES as P0 } from './diner.js?v=20';
import { makeLost } from '../lost.js?v=10';
import { kitGate, plainLight } from '/shared/future/gatekit.js?v=2';
import { makeGuide } from '/shared/future/guide.js?v=1';
import { makeBips } from '/shared/future/bips.js?v=1';
import * as ends from '../ends.js?v=13';
import { furnish, load as loadAlive } from './dineralive.js?v=49';
import { teach1 } from './p1teach.js?v=1';
import { says, faceKey } from './calm.js?v=1';
const GLOVE = '<svg viewBox="0 0 24 24"><path d="M7 12V6.5a1.5 1.5 0 0 1 3 0V11V4.5a1.5 1.5 0 0 1 3 0V11V5.5a1.5 1.5 0 0 1 3 0V12V8.5a1.5 1.5 0 0 1 3 0V15a6 6 0 0 1-6 6h-1.5a6 6 0 0 1-4.6-2.2L3.6 14.6a1.6 1.6 0 0 1 2.4-2.1L7 13.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>', PAD = '<svg viewBox="0 0 24 24"><path d="M4 15h16M6 15l-2 5M18 15l2 5M12 11V3M8.5 6.5L12 3l3.5 3.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const PI = Math.PI, TRAY = P0.tray, REACH = 12, THROW = 14, UP = 3.9, SECS = 26, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, r2 = (v) => Math.round(v * 100) / 100;
// how big a thing is to be carried: its longest side in metres
const LONG = { cup: 1.15, glass: 1.25, plate: 1.35, spoon: 1.45, fork: 1.45, egg: 0.85, toast: 1.05, apple: 0.92, banana: 1.25, orange: 0.86, lemon: 0.98, tomato: 0.86, biscuit: 1.0, cheese: 1.1, jam: 1.0, milk: 2.2, bread: 1.9 };
// what is where: c = the hall, l = the shelves, r = the belt over space, b = the kitchen's carousel, B = for two; two of a kind make "two eggs"
const THINGS = { c: ['cup', 'spoon', 'egg', 'egg', 'toast', 'apple'], l: ['plate', 'banana', 'jam', 'tomato'], r: ['orange', 'lemon', 'cheese', 'fork'], b: ['biscuit', 'biscuit', 'glass'], B: ['milk', 'bread'] };
// THE FIRST VISIT (24 Dec 2026; Michal on the phone: "I don't know what to do at the start"): one thing after the other. Order 0 = one apple, led by the teacher (p1teach.js), the clock stands and nothing else is there (D.calm).
// 1 = two things from the hall · 2 = the other one sees the food (alone: the first change of faces; two: the golden bell) · 3 = the word doors to the kitchen · 4 = the glove and the belt, the Bips in their jars. Then the great moment. The second time: everything is there from the start, in any order
const FIRST = [['apple'], ['cup', 'egg'], ['toast', 'spoon'], 'b', 'r'], ALONE = 'bbabb', TWO = 'babab', SPOT = { x: 0, y: 0.3, z: -0.5 }, APPLE = { x: 2, y: 0.9, z: 0.2 }, NEAR = { egg: { x: 2.1, y: 0.9, z: 0.2 }, cup: { x: -1.9, y: 0.9, z: -0.3 } }, LOOSE = ['ball', 'egg', 'ring', 'bun', 'cube', 'cup'];

export default {
  id: 'l1', name: 'SPACE DINER', room: 'space', sky: ['diner1', { turn: 180 }], area: { x: -32, z: -24, w: 64, d: 64 }, time: 240, stars: [250, 550, 850], how: 'Food has no weight here! One reads the order, the other one sees the food. Throw it to the tray!',
  joke: { a: 'juggle', b: 'pancake' },   // (what he does while he waits: shared/future/jokes.js)
  pics: [{ face: 'me' }, { img: '/tinyteam2/pics/l1-1.webp', say: '{b} says: an apple!', b: { say: 'Read it to {a}!' } }, { img: '/tinyteam2/pics/l1-2.webp', say: 'Throw it here!' }],   // (the page before the first visit: shared/future/firstpage.js)
  powers: { a: { id: 'glove', name: 'GLOVE', icon: GLOVE }, b: { id: 'pad', name: 'PAD', icon: PAD } }, at: P0.start,
  load: (G) => Promise.all([ready(), load(G), loadAlive(G, FUTURE)]),
  build(G) {
    const D = G.data; Object.assign(D, { k: 0, need: null, open: 0, gate: { c: true }, areas: G.shuffle(['l', 'r', 'b']), rope: null, spring: null, shown: false, t0: 0, fin: null, fly: 0, rides: [], howT: {} }); G.deep = -5; G.view = { ...G.view, dist: 8.8, high: 2, pitch: 0.2, turn: 0.6, reach: 1.1 };
    place(G, D); const cm = G.mat('matt', { vertexColors: true });
    for (const k of ['l', 'r', 'b']) { const q = P0.gates[k]; const go = { x: q.x, z: q.z, yaw: q.yaw, near: 4.4, points: [60, 30], wall: 8, color: 0x7a86a8, wallColor: 0xd8deea }; if (D.kit) { const g = kitGate(G, D.K, go); (D.gk = D.gk || []).push(g); D['g' + k] = g.T; } else D['g' + k] = G.gate(go); D['g' + k].then(() => { D.gate[k] = true; }); }
    // ---------- the tray, the guest
    const tr = D.trayM = D.PP ? D.PP.make('Tray', { cast: false, near: 10 }).g : G.shade(part('tray', { size: 0.125 })); tr.position.set(TRAY.x, TRAY.y, TRAY.z); G.add(tr); G.box({ x: TRAY.x, y: TRAY.y, z: TRAY.z, w: 5.4, h: 0.13, d: 3.6, mesh: false });
    D.ring = new THREE.Mesh(new THREE.TorusGeometry(3.25, 0.06, 4, 40).rotateX(Math.PI / 2).scale(1, 1, 0.78), G.mat('glow', { color: 0xffc24a })); D.ring.userData.noCast = true; D.ring.position.set(TRAY.x, TRAY.y + 0.04, TRAY.z); G.add(D.ring);
    const B = D.bips = makeBips({ scene: G.root, W: G.W, low: G.E.low }); D.lens = [];
    P0.stools.forEach((q, i) => { if (i % 3 !== 2 || !G.E.low) B.add({ x: q.x, y: 0.66, z: q.z, yaw: q.yaw, size: 1.7, pin: true, life: ['eat', 'look', 'wave', 'salute'], color: [0xff8f33, 0x2f9bf0, 0x47c46a, 0x8f6bff, 0xff78b4, 0xff5a48][i], top: ['spoon', 'lamp', 'leaf', 'propeller', 'phones', 'lamp'][i] }); });
    D.guests = [[0xff5a48, 'spoon'], [0x47c46a, 'leaf'], [0x8f6bff, 'propeller'], [0xff78b4, 'phones']].map(([c, top]) => { const g = new THREE.Group(), f = B.figure({ size: 4, color: c, top, act: 'order' }); g.add(f.root); g.position.set(P0.guest.x, P0.guest.y, P0.guest.z); g.rotation.y = P0.guest.yaw; g.visible = false; g.scale.setScalar(0.001); G.add(g); return { g, f }; }); G.cyl({ x: P0.guest.x, y: 0, z: P0.guest.z, r: 0.7, h: 1.9, mesh: false }); D.guest = null;
    // ---------- the food: each thing in a dark capsule for the one who reads. way = where it is at the time t (belt, carousel), f = where it hangs
    const cap = D.kit ? capsule(G.E.low) : G.paint(new THREE.CapsuleGeometry(0.5, 0.34, 6, 16).translate(0, 0.62, 0), 0x3a4258), capM = D.kit ? FUTURE.material('shell', { mixed: true, vertexColors: true, own: 1 }) : cm;
    const way = { r: (i) => (t) => { const b = P0.belts[2], L = b.to[2] - b.from[2], u = (t * b.v + i * (L + 5) / 4) % (L + 5), k = (u - L) / 5; return u < L ? { x: b.from[0], y: b.from[1] + 0.5, z: b.from[2] + u } : { x: b.from[0], y: b.from[1] + 0.5 - 4 * Math.sin(Math.PI * k), z: b.to[2] - L * sm(k) }; }, b: (i) => (t) => { const a = i * 2.094 + t * 0.45, c = P0.carousel; return { x: c.x + Math.sin(a) * 2.1, y: c.y + 0.95, z: c.z + Math.cos(a) * 2.1 }; } };
    for (const k of ['c', 'l', 'r', 'b', 'B']) { const spots = P0.food[k], list = k === 'l' || k === 'r' ? G.shuffle(THINGS[k]) : THINGS[k]; list.forEach((n, i) => {
      const s0 = sizeOf(n), size = LONG[n] / Math.max(s0.w, s0.h, s0.d), fine = food(n), m = fine ? fine.g : part(n, { size, still: 1 }), g = new THREE.Group(), l = new THREE.Mesh(cap, capM), w = Math.max(s0.w, s0.d) * size, h = s0.h * size, go = way[k] ? way[k](i) : null, f = go ? go(0) : { x: spots[i][0], y: spots[i][1] + 0.55, z: spots[i][2] }; l.scale.setScalar(Math.max(0.8, Math.min(1.5, Math.max(w, h) * 0.8))); G.shade(m, []); l.castShadow = false; l.userData.noCast = true; l.visible = false; g.add(m, l); G.shade(g, [{ t: 'cyl', r: Math.max(0.3, Math.min(w, 1.2) * 0.42), h: h * 0.9 }]);
      G.item({ id: k + i, word: m.userData.word || word(n).word, mesh: g, x: f.x, y: f.y, z: f.z, yaw: G.rnd(0, 6.28), weight: k === 'B' ? 2 : 1, r: Math.max(0.3, Math.min(0.62, w * 0.42)), h, data: { n, k: k.toLowerCase(), m, l, fine, off: 0, f: { ...f }, f0: { ...f }, way: go, way0: go, ph: G.rnd(0, 6.28), sx: 0, sz: 0, vx: 0, vz: 0 } }); }); }
    // ---------- the tools: the pad, the line of the glove, the ring round what it would catch
    const pd = D.padM = new THREE.Group(); if (D.kit) pd.add(pad(G, D)); else pd.add(new THREE.Mesh(G.paint(new THREE.CylinderGeometry(0.72, 0.8, 0.22, 24).translate(0, 0.11, 0), 0x59607a), cm), new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.07, 6, 28).rotateX(Math.PI / 2).translate(0, 0.24, 0), G.mat('glow', { color: 0x2fd8d0 })), new THREE.Mesh(G.paint(new THREE.CylinderGeometry(0.6, 0.6, 0.06, 24).translate(0, 0.24, 0), 0xe4e8f2), cm)); pd.visible = false; G.add(pd); D.padT = 9;
    D.line = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1, 6).rotateX(Math.PI / 2).translate(0, 0, 0.5), G.mat('glow', { color: 0xffd27a })); D.hand = new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 8), G.mat('glow', { color: 0xffd27a })); for (const m of [D.line, D.hand]) { m.userData.noCast = true; m.visible = false; G.add(m); }
    D.aim = new THREE.Mesh(new THREE.TorusGeometry(0.8, 0.05, 4, 28), G.mat('glow', { color: 0x2fd8d0 })); D.aim.userData.noCast = true; D.aim.visible = false; G.add(D.aim); G.only('a', D.aim);
    D.mark = ['a', 'b'].map((w) => { const m = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.06, 4, 24).rotateX(Math.PI / 2), G.mat('glow', { color: 0xffc24a })); m.userData.noCast = true; m.visible = false; G.add(m); G.only(w, m); return m; });   // (where the food flies when he lets go)
    this.crumbs(G); if (D.kit) D.guide = makeGuide(G, { area: (p) => (p.z < -5 && Math.abs(p.x) < 6 ? 'd' : p.z > 11.7 ? 'b' : p.x > 10.4 ? 'l' : p.x < -10.4 ? 'r' : 'c'), links: { 'd>c': [[0, -12.8], [0, -10.7], [0, -7.2], [0, -4.2]], 'c>l': [[8.6, 1.8], [12.4, 1.8]], 'c>r': [[-8.6, 1.8], [-12.4, 1.8]], 'c>b': [[0, 10], [0, 13.4]] }, wide: (p) => (p.z < -5 ? 3.4 : 1.3), round: { x: TRAY.x, z: TRAY.z, r: 3.9 }, goal: (w) => this.goal(G, w) });
    // ---------- what happens (on both devices, in the same order)
    G.on('order', (d) => { D.k = d.k; D.r = d.r; D.need = d.list.map(([n, c]) => ({ n, c, got: 0 })); D.t0 = G.T; D.shown = false; D.busy = false; for (const it of G.items) { if (it.data.off) this.home(it); this.sides(G, it, G.other(d.r)); } if (D.guest) D.guest.out = true; D.guest = D.guests[d.k % D.guests.length]; D.guest.out = false; D.guest.s = D.guest.s || 0; D.guest.f.act('order'); if (D.first) this.more(G, d.k); this.cards(G); G.snd.play('bell'); });
    G.on('pad', ({ x, y, z }) => { const p = G.P.b.pos; D.spring = { x, y, z, at: G.T + 0.28, from: V(p.x, p.y + 0.9, p.z) }; pd.visible = true; D.padT = 0; G.act('b', 'padthrow'); G.FIG.b.fire && G.FIG.b.fire(1); G.snd.play('drop'); });
    G.on('boing', ({ w }) => { D.padT = 0; if (D.padL) D.padL.hit(1); G.snd.play('boing'); G.launch(w, UP, null, 1); });
    G.on('glove', ({ id, w, h }) => {
      const it = id && G.items.find((q) => q.id === id), p = G.P.a; D.rope = { it, w, h: h != null ? D.handles[h] : null, t: 0 }; G.FIG.a.aim = it ? it.pos : h != null ? D.handles[h].pos : p.pos; G.FIG.a.fire && G.FIG.a.fire(1); G.snd.play('whistle', 1);
      if (it) { if (it.held || it.fly) return; it.data.way = null; if (it.weight > 1 || p.carry) it.to(V(p.pos.x + Math.sin(p.yaw) * 1.6, p.pos.y + 0.55, p.pos.z + Math.cos(p.yaw) * 1.6), 0.7, 0.5, () => this.hang(it, G)); else { const s = 0.3 + it.pos.distanceTo(p.pos) * 0.035; it.to('a', s, 0.6); G.after(Math.max(0, s - 0.15), () => G.act('a', 'catch')); } }
      else if (h != null) { const t = D.handles[h].to; G.pull('a', { x: t[0], y: t[1], z: t[2] }, { speed: 12 }); } else if (w) G.pull('b', { x: p.pos.x - Math.sin(p.yaw) * 0.9, y: p.pos.y + 0.3, z: p.pos.z - Math.cos(p.yaw) * 0.9 }, { speed: 10 }); });
    G.on('twirl', ({ x, y, z }) => D.bips.tell('right', V(x, y, z), 4.5));   // (he twirls: the Bips beside him are happy)
    // he lets go: the food flies. to = 'tray', 'a', 'b', 'belt0', 'belt1' or 'air' (a place)
    G.on('toss', ({ id, w, to, x, y, z }) => {
      const it = G.items.find((q) => q.id === id), p = G.P[w].pos, d = (a, b) => Math.hypot(a - p.x, b - p.z); if (!it) return; G.act(w, 'toss'); G.snd.play('whistle', 3); it.data.way = null;
      if (to === 'tray') it.to(V(TRAY.x + (it.pos.x > 0 ? 0.6 : -0.6), TRAY.y + 0.25, TRAY.z), Math.max(0.35, d(TRAY.x, TRAY.z) / 9), 0.5);
      else if (to === 'a' || to === 'b') { G.say(to, 'Catch!', 700); const s = Math.max(0.3, d(G.P[to].pos.x, G.P[to].pos.z) / 9); it.to(to, s, 0.6); G.after(Math.max(0, s - 0.15), () => G.act(to, 'catch')); }
      else if (to[0] === 'b') { const i = +to[4], b = P0.belts[i]; it.to(V(b.from[0], 0.62, b.from[2]), Math.max(0.3, d(b.from[0], b.from[2]) / 9), 0.6, () => { this.hang(it); D.rides.push({ it, i, t: G.T }); }); }
      else it.to(V(x, y, z), Math.max(0.25, d(x, z) / 7), 0.05, () => this.hang(it, G)); });
    G.zone({ x: TRAY.x, y: 0, z: TRAY.z, w: 5.7, d: 3.9, h: 2.2, what: 'item' }, (it) => this.serve(G, it));
    D.lost = makeLost(G, { places: P0.bips, words: ['carrot', 'bowl', 'butter', 'juice', 'cake', 'book', 'key'], points: [40, 20], secs: 5, van: P0.van, K: D.K, when: () => !D.first && (D.hey || D.k > 0) || D.k > 3, bip: (i) => B.figure({ size: 2, color: [0xff8f33, 0x2f9bf0, 0xff78b4, 0x47c46a, 0x8f6bff][i], top: ['lamp', 'propeller', 'leaf', 'phones', 'spoon'][i], act: 'wait' }) });
    this.finale(G); D.duel = this.duel(G); G.on('hello', () => { D.hi = G.T; for (const w of ['a', 'b']) G.tell(w, null); if (D.alive.cheer) D.alive.cheer(); D.bips.tell('right', TRAY); G.big('WELCOME!', 'The guests are hungry', 1500); G.snd.play('bell'); });
    const lid = G.paint(new THREE.LatheGeometry([[0.001, 0.99], [0.12, 0.92], [0.05, 0.8], [0.34, 0.72], [0.56, 0.5], [0.67, 0.12], [0.76, 0]].reverse().map(([a, b]) => new THREE.Vector2(a, b)), 16), 0xc9d0de); ends.l1(G, { tray: tr, guests: D.guests, lid, part, at: TRAY, up: P0.guest.y, ring: D.ring, spot: [[2.7, 6.3, PI + 0.35], [-0.85, 7.3, PI], [1.15, 7.5, PI + 0.1], [-2.6, 6.4, PI - 0.35]] });
    D.teach = teach1(G, D, (on) => this.first(G, on)); D.alive = furnish(G, D, D.kit ? { look: FUTURE } : {}); G.on('order', (d) => { if (D.first && d.k < 3) D.alive.wanted(LOOSE); }); if (D.kit) redress(G.root);   // (cooks, belts, stools, glasses, doors, signs, loose food, the roof: Coder 4)
  },
  // a thing goes back to where it was at the start of the level · it hangs where it is
  home(it) { const q = it.data; q.off = q.gone = 0; q.f = { ...q.f0 }; q.way = q.way0; { const h = q.way ? q.way(window.TT.S.T) : q.f; it.pos.set(h.x, h.y, h.z); }   /* (at once: in the first picture it must not lie on the tray any more) */ it.mesh.scale.setScalar(1); it.show(true); it.fly = null; it.vy = 0; },
  // (G given = he let it go: over the open sky nobody could reach it again and it would hang in the way of his glove, so it swims back to its belt or its place)
  noFloor(G, a) { const f = G.W.floor(a.x, a.y + 0.3, a.z, 0.2); return !(f && f.y > a.y - 2.2) || (a.x < -15.6 && a.x > -22.6); },
  hang(it, G) {
    const q = it.data, a = { x: it.pos.x, y: it.pos.y, z: it.pos.z }; q.f = a; q.lone = 0; if (!G || !this.noFloor(G, a)) return;
    const t0 = G.T, to = q.way0 || (() => q.f0); q.way = (t) => { const u = sm((t - t0) / 1.4), w = to(t); return { x: a.x + (w.x - a.x) * u, y: a.y + (w.y - a.y) * u + 1.2 * Math.sin(Math.PI * u), z: a.z + (w.z - a.z) * u }; };
  },
  start(G) { G.data.teach.start(); if (G.FIG.a.gadget) { G.FIG.a.gadget('grab'); G.FIG.b.gadget('spring'); } G.speed('a', 1.35); G.speed('b', 1.35); },
  // the start, on both devices: on = somebody is here for the first time. Then both stand in the hall right in front of the tray, with nothing in the picture but the tray, the guest and (after the light) one apple
  first(G, on) {
    const D = G.data; D.calm = D.first = !!on; if (!on) { for (const w of ['a', 'b']) G.tell(w, '<b>Walk</b> into the diner!', { tag: 'THE GUESTS ARE HUNGRY' }); return; }   /* (away as soon as somebody is in) */
    G._pause(true); G.HUD.powers(null); D.lost.show(false); D.alive.wanted(LOOSE); D.peas.I.visible = false; for (const g of G._gates) g.asked = true; for (const it of G.items) it.show(false); const it = G.items.find((q) => q.data.n === 'apple'); D.apple0 = it.data.f0; for (const q of G.items) { const n = NEAR[q.data.n]; if (n) { q.data.f0 = { ...n }; this.home(q); q.show(false); } else if (q.data.k === 'c' && q.data.f0.z < -8) q.data.f0 = { x: 0.4, y: 0.6, z: -3 }; }   /* (the second order lies left and right of him, nothing on the dock: the door is shut) */ it.data.f0 = { ...APPLE }; it.data.f = { ...APPLE };
    const one = G.mode === 'solo'; G.put('a', { x: one ? 0 : 0.9, y: 0, z: -3.4 }, 0); G.put('b', one ? { x: -3, y: 0.4, z: 1.5 } : { x: -0.9, y: 0, z: -3.4 }, one ? 2.5 : 0); D.eyeK = 1; D.light = SPOT; for (const w of ['a', 'b']) { const v = window.TT.CAMS[w]; v.yaw = 0; v.y = 0; v.spin = 0; }
  },
  // … and what is new with each order of the first visit
  more(G, k) {
    const D = G.data, come = (f) => { for (const it of G.items) if (f(it) && !it.mesh.visible) { it.show(true); it.data.big = 0.02; } }, two = G.mode !== 'solo'; if (k === 0) { come((it) => it.data.n === 'apple'); return; }
    if (k === 1) { D.calm = false; G._pause(false); const it = G.items.find((q) => q.data.n === 'apple'); it.data.f0 = D.apple0; this.home(it); come((it) => D.need.some((q) => q.n === it.data.n)); } if (k === 2) come((it) => it.data.k === 'c'); if (k === 2 && two) G.big('NEW!', 'A game at the golden bell', 1500);
    if (k === 3) { come((it) => it.data.k === 'b' && it.weight < 2); D.peas.I.visible = true; D.gb.asked = false; G.big('NEW!', 'The kitchen: doors with words', 1500); }
    if (k === 4) { come((it) => it.data.k === 'r'); D.gr.asked = false; D.lost.show(true); G.HUD.powers(this.powers); G.big('NEW!', two ? '{A}: GLOVE   {B}: PAD' : 'Your GLOVE pulls food', 1700); }
  },
  // the next order: the first two things from the hall, then always something from behind a new gate; in the kitchen a thing for two (host only)
  next(G, k) {
    const D = G.data; if (k > (D.first ? 4 : 3)) { G.emit('space', { list: this.wishes(G) }); return; }
    const all = (a) => G.items.filter((it) => it.data.k === a).map((it) => it.data.n), pick = (l) => l[Math.floor(Math.random() * l.length)], L = new Map(), light = (n) => LONG[n] < 1.8, add = (n, max = 1) => { const have = G.items.filter((it) => it.data.n === n).length; if (!L.has(n)) L.set(n, Math.min(have, max)); };
    if (D.first) { const l = FIRST[k]; if (typeof l === 'string') { add(pick(all(l).filter(light))); add(pick(['cup', 'egg', 'toast', 'spoon', 'apple'])); } else for (const n of l) add(n); } else if (k === 0) { add('cup'); add('egg'); } else { const area = D.areas[k - 1], known = ['c', ...D.areas.slice(0, k - 1)]; if (area === 'b') add(pick(['milk', 'bread'])); while (L.size < (area === 'b' ? 1 : 2)) add(pick(all(area).filter(light))); for (let i = 0; L.size < Math.min(3, k + 1) && i < 40; i++) add(pick(all(i % 2 ? 'c' : pick(known)).filter(light)), 2); }
    const list = [...L]; for (let i = list.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [list[i], list[j]] = [list[j], list[i]]; } D.r0 = D.first ? (G.mode === 'solo' ? ALONE : TWO)[k] : D.r0 ? G.other(D.r0) : pick(['a', 'b']); G.emit('order', { k, r: D.r0, list });
  },
  // the lens: at the dock low and far back (the front, the roof, the giant planet), in the hall higher (the floor, the food)
  eye(G, D, rdt) { const u = (w) => sm((G.P[w].pos.z + 9.5) / 5), k = (u('a') + u('b')) / 2; D.eyeK = (D.eyeK ?? k) + (k - (D.eyeK ?? k)) * (1 - Math.exp(-2.5 * rdt)); const e = D.eyeK, V = G.view; V.dist = 8.8 - 1.2 * e; V.pitch = 0.2 + 0.2 * e; V.high = 2 - 0.3 * e; },
  // where he should go now (guide.js draws the arrows): to the hall, with food to the tray or the belt, else to a closed gate or into the part where something of the order is. In that part he looks for himself
  goal(G, w) {
    const D = G.data, p = G.P[w].pos, k = p.z < -5 && Math.abs(p.x) < 6 ? 'd' : p.z > 11.7 ? 'b' : p.x > 10.4 ? 'l' : p.x < -10.4 ? 'r' : 'c', hall = { x: 0, z: -1.4, in: 'c', stop: 0.3 }; if (D.fin || D.busy || D.duel.on || D.calm) return null; if (!D.need) return k === 'd' ? hall : null; if (G._gates.some((g) => g.state === 'ask' && !g.away) || (D.lost.at && !D.lost.at.away && p.distanceTo(D.lost.at.at) < 12)) return null;
    const c = G.P[w].carry, need = D.need.filter((q) => q.got < q.c), at = { l: [12.2, 1.8], r: [-12.2, 1.8], b: [0, 13.6] }; if (c) { if (!need.some((q) => q.n === c.data.n)) return null; if (c.weight < 2 && (k === 'l' || k === 'r')) return { x: k === 'l' ? 13.2 : -13.2, z: -3.3, in: k, stop: 0.6 }; return { x: TRAY.x, z: TRAY.z, in: 'c', stop: 2.6, mid: true }; }
    const parts = [...new Set(need.map((q) => (G.items.find((it) => it.data.n === q.n && !it.data.off && !it.held) || { data: {} }).data.k).filter(Boolean))]; if (D.first && D.k < 3 && k === 'c') { const L = G.mode === 'split' || G.mode === 'room' ? (w === D.r || G.T - D.t0 < 9 ? [] : need) : w === D.r ? [] : need, it = L.map((q) => G.items.find((x) => x.data.n === q.n && !x.data.off && !x.held && !x.fly)).filter(Boolean).sort((a, b) => a.pos.distanceTo(p) - b.pos.distanceTo(p))[0]; return it ? { x: it.pos.x, z: it.pos.z, in: 'c', stop: 1.2 } : null; }   /* (the first visit: arrows also to the food itself; with two players only after a while, they talk first) */ if (parts.includes(k)) return null; const shut = parts.filter((q) => D['g' + q] && !D['g' + q].open), go = shut[0] || (w === 'a' ? parts[0] : parts[parts.length - 1]); if (!go) return null; if (go === 'c') return k === 'c' ? null : hall; return { x: at[go][0], z: at[go][1], in: shut.length ? 'c' : go, stop: shut.length ? 3.4 : 0.3 };
  },
  // who sees the thing itself (the other one sees a dark capsule)
  sides(G, it, who) { this.show(G, who, it); G.only(G.other(who), it.data.l); it.wordFor = who; it.data.l.visible = true; },
  show(G, who, it) { const q = it.data; if (q.fine) G.data.FF.see(q.fine, who); else G.only(who, q.m); },
  cards(G) {
    const D = G.data, r = D.r, o = G.other(r); if (!D.need || D.calm) return; const parts = D.need.map((q) => { const t = say(q.c, q.n), p = D.shown ? pic(q.n, { s: 30 }) + ' ' : ''; return q.got >= q.c ? `<s>${p}${t}</s>` : `${p}<b>${t}</b>`; }), left = D.need.reduce((s, q) => s + q.c - q.got, 0), done = D.need.flatMap((q) => Array(q.got).fill(pic(q.n, { s: 34 }))), how = (w) => (D.howT[w] ? `<small>${D.howT[w] === 'take' ? 'Take it' : 'Throw it on the tray'}: <b>GRAB</b></small>` : '');
    // alone: the partner says the words, nobody has to change only to read. A change is needed when the food is dark for the one he is
    if (G.mode === 'solo') { G.tell(o, listing(parts) + how(o), { tag: says(r, `${G.WHO[r].toUpperCase()} SAYS`) }); G.tell(r, listing(parts), { tag: `ONLY ${G.WHO[o].toUpperCase()} SEES THE FOOD` }); G.HUD.nudge(G.active, G.active === r && left > 0); if (D.first && D.k === 2) D.teach.need(left > 0 ? o : null); return; }
    G.tell(r, listing(parts) + how(r), { tag: `READ THE ORDER TO ${G.WHO[o].toUpperCase()}` }); G.tell(o, `<span class="l1">${done.join('')}${'<i>?</i>'.repeat(left)}</span>${how(o)}`, { tag: `ASK ${G.WHO[r].toUpperCase()}: WHAT DO WE NEED?` });
  },
  // how it works, one step at a time, until the first thing lies on the tray (to carry it there is not enough: GRAB again throws it)
  how(G) { const D = G.data, on = D.k === 0 && !D.first && !D.fin && D.need && !D.need.some((q) => q.got); for (const w of ['a', 'b']) { const t = !on ? '' : G.P[w].carry ? 'throw' : 'take'; if ((D.howT[w] || '') !== t) { D.howT[w] = t; if (!D.fin) this.cards(G); } } },   // (a small line in the card of the order: on a phone the word over his head would lie on a second card)
  // something came onto the tray
  serve(G, it) {
    const D = G.data; if (it.data.off || !D.need || D.fin || D.busy) return; const q = D.need.find((x) => x.n === it.data.n && x.got < x.c);
    if (!q) { it.lock(true); G.say('ab', 'No, thank you!'); G.snd.play('no'); D.shake = 1; if (D.guest) D.guest.f.act('no'); G.lose(3, it); G.after(0.5, () => { if (D.fin) return; it.lock(false); const h = it.data.way0 ? it.data.way0(G.T + 1) : it.data.f0; it.to(V(h.x, h.y, h.z), 1, 3, () => this.home(it)); }); return; }
    const k = D.need.reduce((s, x) => s + x.got, 0); q.got++; it.data.off = G.T + 0.01; it.fly = null; it.lock(true); it.pos.set(TRAY.x + (k - 1) * 1.3, TRAY.y + 0.3, TRAY.z); this.show(G, null, it); it.data.l.visible = false; it.wordFor = null; G.points(20, it); G.snd.play('found', q.got); D.jump = 1; D.guest.f.act('yes'); this.cards(G);
    if (D.need.every((x) => x.got >= x.c)) { D.busy = true; const t = G.T - D.t0, fast = Math.max(0, Math.round((50 + 8 * D.need.length - t) / 2)) * 2; G.after(0.35, () => { G.points(40 + Math.min(30, fast), D.guest.g); G.big('YUMMY!', '', 900); G.fx.confetti(V(-1, 3.4, 6.4), 0.9, 26); G.snd.play('win'); D.jump = 3; D.guest.f.act('happy'); D.bips.tell('right', TRAY); }); G.hostAfter(D.calm ? 3.9 : 1.9, () => { if (!D.fin) this.next(G, D.k + 1); }); }
  },

  // ---------- hands: grab picks up (the core does it), grab again THROWS
  grab(G, who) { const it = G.P[who].carry; if (!it || it.weight > 1) return false; const t = this.throwTo(G, who); G.emit('toss', { id: it.id, w: who, to: t.to, x: r2(t.x), y: r2(t.y), z: r2(t.z) }); return true; },
  took(G, who, it) { it.data.way = null; },
  // what is still missing on the order wins: the hands and the glove prefer it
  useful: (G, w, it) => !!G.data.need && !it.data.off && G.data.need.some((q) => q.n === it.data.n && q.got < q.c),
  dropped(G, who, it) { if (it.data.off || it.fly) return; const f = G.W.floor(it.pos.x, it.pos.y + 0.6, it.pos.z, 0.2); it.data.f = { x: it.pos.x, y: (f ? f.y : it.pos.y - 0.5) + 0.55, z: it.pos.z }; },
  // where would it fly? The tray, the partner's empty hands or the start of a belt when he looks there and nothing is in between; else 5 m straight on
  throwTo(G, who) {
    if (G.data.calm) return { to: 'tray', x: TRAY.x, y: 0.7, z: TRAY.z };   // (the first apple flies to the tray from everywhere)
    const p = G.P[who], fx = Math.sin(p.yaw), fz = Math.cos(p.yaw), from = { x: p.pos.x, y: p.pos.y + 1, z: p.pos.z }; let b = null, bs = 1e9;
    const look = (to, x, y, z, far, wide, more = 0) => { const dx = x - from.x, dy = y - from.y, dz = z - from.z, d = Math.hypot(dx, dz), c = d < 0.3 ? 1 : (dx * fx + dz * fz) / d; if (d > far || c < (d < 3.4 ? 0.2 : wide)) return; const L = Math.hypot(dx, dy, dz); if (L > 1.2 && G.W.ray(from, { x: dx / L, y: dy / L, z: dz / L }, L, 0.05) < L - 1) return; const s = Math.acos(Math.min(1, c)) * 10 + d * 0.1 + more; if (s < bs) { bs = s; b = { to, x, y, z }; } };   // (more: with the tray or a belt in the same direction it does not go to the partner who stands in between)
    look('tray', TRAY.x, 0.7, TRAY.z, THROW, 0.9); const o = G.P[G.other(who)]; if (!o.out && !o.carry) look(G.other(who), o.pos.x, o.pos.y + 0.8, o.pos.z, THROW, 0.93, 1.4); if (Math.abs(p.pos.x) > 11.4) P0.belts.slice(0, 2).forEach((q, i) => look('belt' + i, q.from[0], 0.7, q.from[2], 9, 0.86)); if (b) return b;
    const d = Math.max(0.7, Math.min(5, G.W.ray(from, { x: fx, y: 0, z: fz }, 5.6, 0.3) - 0.6)), x = from.x + fx * d, z = from.z + fz * d, f = G.W.floor(x, p.pos.y + 0.6, z, 0.1); return { to: 'air', x, y: (f && f.y > p.pos.y - 0.5 ? f.y : p.pos.y) + 0.55, z };
  },
  power(G, who, on) {
    if (!on || !G.mine(who) || G.data.fin || (G.data.first && G.data.k < 4)) return; const p = G.P[who];
    if (who === 'b') { for (const k of [2.4, 1.6, 1, 0.05]) { const x = p.pos.x + Math.sin(p.yaw) * k, z = p.pos.z + Math.cos(p.yaw) * k, f = G.W.floor(x, p.pos.y + 0.7, z, -0.3); if (!f || Math.abs(f.y - p.pos.y) > 0.6 || f.s.path || f.s.kind === 'ramp') continue; if (G.W.ray({ x: p.pos.x, y: p.pos.y + 0.9, z: p.pos.z }, { x: Math.sin(p.yaw), y: 0, z: Math.cos(p.yaw) }, k, 0.2) < k - 0.1) continue;   /* (right at a wall: under his own feet) */ G.emit('pad', { x: r2(x), y: r2(f.y), z: r2(z) }); return; } G.say('b', 'No place for the pad here'); return; }
    const t = this.target(G); if (!t) { G.act('a', 'throw'); G.say('a', 'Nothing to pull here', 900); return; } G.emit('glove', t.it ? { id: t.it.id } : t.h != null ? { h: t.h } : { w: 'b' });
  },
  // what the glove would catch now: food, a handle, or {b} when {a} stands higher
  target(G) {
    const D = G.data, p = G.P.a, fx = Math.sin(p.yaw), fz = Math.cos(p.yaw); let b = null, bs = 1e9; if (p.out || D.busy || D.fin || (D.first && D.k < 4)) return null;
    const look = (q, r, more = 0) => { const dx = q.x - p.pos.x, dy = q.y - p.pos.y, dz = q.z - p.pos.z, d = Math.hypot(dx, dz), up = r.h != null && d < 2.2; if ((d < 1.4 && !up) || d > REACH) return; const c = up ? 1 : (dx * fx + dz * fz) / d; if (c < 0.74) return; const s = d * 0.45 + Math.acos(Math.min(1, c)) * 9 + more; if (s >= bs) return; const L = Math.hypot(dx, dy, dz); if (G.W.ray({ x: p.pos.x, y: p.pos.y + 1.1, z: p.pos.z }, { x: dx / L, y: (dy - 0.6) / L, z: dz / L }, L, 0.02) < L - 1.3) return; bs = s; b = { ...r, pos: q }; };
    if (!p.carry) for (const it of G.items) if (!it.locked && !it.held && !it.fly && !it.data.off && it.mesh.visible && it.pos.y > -0.5) look(it.pos, { it }, this.useful(G, 'a', it) ? -3 : 0);
    D.handles.forEach((h, i) => { if (h.to[1] > p.pos.y + 1 || (Math.abs(h.to[1] - p.pos.y) < 1 && Math.hypot(h.x - p.pos.x, h.z - p.pos.z) > 5)) look(h.pos, { h: i }, 1); }); if (p.pos.y > 1 && p.pos.y - G.P.b.pos.y > 1) look(G.P.b.pos, { w: 'b' }, 4); return b;
  },

  update(G, dt) {
    const D = G.data; if (D.need && !D.shown && !D.fin && G.T - D.t0 > (D.first ? [0, 0, 6, 9, 12][D.k] : 16)) { D.shown = true; this.cards(G); }   // (after a while the words get their pictures)
    // food floats; what is on a belt rides to the kicker, and that throws it onto the tray
    for (const it of G.items) { const q = it.data; if (it.held || it.fly || q.off || it.locked) { q.lone = 0; continue; }
      // (he fell with it in his hands, or it reached him while he fell: the core puts it down where nobody can get at it, and it has no belt any more)
      if (!q.way && it.weight < 2 && (q.lone = (q.lone || 0) + dt) > 0.8) { q.lone = 0; if (this.noFloor(G, q.f)) this.hang(it, G); }
      const f = q.way ? q.way(G.T) : q.f; it.pos.set(f.x, f.y + 0.09 * Math.sin(G.T * 1.4 + q.ph), f.z); it.vy = 0; it.rest = false; it.on = null; it.yaw += dt * 0.35; }
    D.rides = D.rides.filter((r) => { const b = D.belts[r.i], u = (G.T - r.t) * b.v, it = r.it; if (it.held || it.fly) return false; it.data.f = { x: b.from[0] + b.ux * u, y: 0.62, z: b.from[2] }; if (u < b.L) return true; D.kickT = G.T; D.kickI = r.i; G.snd.play('boing'); it.to(V(TRAY.x + (r.i ? -0.8 : 0.8), TRAY.y + 0.25, TRAY.z), 0.95, 2.6); return false; });
    for (const w of ['a', 'b']) { const p = G.P[w]; if (!G.mine(w) || p.out) continue; const v = p.carry && p.carry.weight > 1 ? 1.95 : 1.35; if (p.speed !== v) G.speed(w, v);   // (a big thing has no weight, it is only too big for one)
      // the pad throws up whoever steps on it
      const s = D.spring; if (s && !D.fin && G.T > s.at && p.vel.y <= 0 && G.T - (D['l' + w] || 0) > 0.45 && Math.hypot(p.pos.x - s.x, p.pos.z - s.z) < 0.8 && p.pos.y > s.y - 0.1 && p.pos.y < s.y + 0.45) { D['l' + w] = G.T; G.emit('boing', { w }); }
      // a belt takes him along
      if (p.ground && p.on) { const b = D.belts.find((q) => q.m.solid === p.on); if (b) { p.pos.x += b.ux * b.v * dt; p.pos.z += b.uz * b.v * dt; } } }
    D.lost.tick(dt);
    for (const w of ['a', 'b']) if (G.moves(w) && !D['h' + w] && !D.fin && !G._gates.some((g) => g.state === 'ask') && !(D.lost.at && !D.lost.at.away)) {   /* (never over a gate or a question) */ const p = G.P[w].pos; if (w === 'b' && p.x > 14) { D.hb = true; G.say('b', 'Throw your PAD and jump on it!', 2600); } if (w === 'a' && p.x < -13.4) { D.ha = true; G.say('a', 'Pull the food with your GLOVE!', 2600); } }
    // the first order comes when somebody is in the hall: before it there are only the way, the door and a welcome
    this.how(G); if (D.calm && G.host && !D.hey && !D.fin && ['a', 'b'].some((w) => !G.P[w].out && Math.hypot(G.P[w].pos.x - SPOT.x, G.P[w].pos.z - SPOT.z) < 1.5)) { D.hey = true; this.next(G, 0); }
    if (G.host && !D.calm && !D.hey && !D.fin && (['a', 'b'].some((w) => G.P[w].pos.z > -3.6) || G.T > 40)) { D.hey = true; G.emit('hello', {}); G.after(2.2, () => { if (!D.fin) this.next(G, 0); }); }
    if (G.host && !D.fin && !D.asked && G.left < SECS + 6 && !D.duel.on) { D.asked = true; G.emit('space', { list: this.wishes(G) }); }   // (everybody sees the great moment, also the slow ones)
    if (D.fin) this.floating(G, dt); D.alive.step(dt);
  },

  // ---------- THE GREAT MOMENT: no weight, one wide picture. Three cards with three things each (chosen by the host)
  wishes(G) { const n = [...new Set(G.items.filter((it) => it.weight < 2).map((it) => it.data.n))].sort(() => Math.random() - 0.5); return [n.slice(0, 3), n.slice(3, 6), n.slice(6, 9)]; },
  finale(G) {
    const D = G.data;
    G.on('space', ({ list }) => {
      if (D.fin) return; D.fin = { t: 0, list, round: 0, got: [], total: 0 }; G._pause(true); D.need = null; D.busy = false; G.tell('a', null); G.tell('b', null); for (const g of G._gates) { g.asked = true; if (g.state === 'ask') g.state = 'idle'; } G.card('a', 'gate', null); G.card('b', 'gate', null); D.padM.visible = false; D.spring = D.rope = null; D.rides = []; if (D.guest) D.guest.out = false;
      for (const w of ['a', 'b']) { const p = G.P[w]; G.pose(w, ''); if (p.far) continue; p.pull = null; if (Math.hypot(p.pos.x, p.pos.z - 3) > 7.5 || p.pos.y > 1) G.put(w, { x: w === 'a' ? 1.6 : -1.6, y: 0, z: -1.5 }, 0); }
      G.big('NO GRAVITY!', 'Hold JUMP to fly up', 2200); G.snd.play('horn'); for (const w of ['a', 'b']) G.pose(w, 'float'); D.bips.tell('float'); for (const u of D.guests) u.f.act('float'); let i = 0; const N = G.items.filter((it) => it.weight < 2).length, t0 = G.T;
      for (const it of G.items) { it.lock(false); const f = { x: it.pos.x, y: it.pos.y, z: it.pos.z }; this.home(it); it.lock(true); it.locked = true; this.show(G, null, it); it.data.l.visible = false; it.wordFor = null; if (it.weight > 1) { it.show(false); continue; } const k = i++, R = 2.6 + (k * 0.618 % 1) * 4.4, a0 = k / N * 6.283, v = (k % 2 ? 1 : -1) * (0.08 + 0.03 * (k % 3)), y = 1.3 + (k * 0.38 % 1) * 4.2; it.data.way = (t) => { const u = sm((t - t0 - 0.4) / 2.2), a = a0 + v * (t - t0), x = Math.sin(a) * R, z = 3 + Math.cos(a) * R * 0.75; return { x: f.x + (x - f.x) * u, y: f.y + (y + 0.4 * Math.sin(t * 0.8 + k) - f.y) * u, z: f.z + (z - f.z) * u }; }; }
      this.wide(G, true); G.after(2.4, () => { D.fin.on = true; this.wish(G); }); });
    // he touched something: right = it flies to the tray, wrong = it bounces away
    G.on('catch', ({ id, w }) => {
      const F = D.fin, it = G.items.find((q) => q.id === id); if (!F || !it || it.data.off || F.over) return; const n = it.data.n; if (!F.on || !F.list[F.round].includes(n) || F.got.includes(n)) { it.data.push = { x: it.pos.x - G.P[w].pos.x, y: 0.6, z: it.pos.z - G.P[w].pos.z, t: G.T }; G.snd.play('boing'); return; }
      F.got.push(n); F.total++; it.data.off = G.T + 0.01; it.data.at = it.pos.clone(); G.points(15, it); G.say(w, `${word(n).word}!`, 900); G.snd.play('found', F.got.length); this.wish(G); if (F.got.length < 3) return; F.on = false; if (++F.round > 2) { this.calm(G); return; } G.sfx.star(F.round); G.after(0.9, () => { if (F.over) return; F.got = []; F.on = true; this.wish(G); }); });
    G.on('calm', () => this.calm(G));
  },
  wish(G) { const F = G.data.fin; if (F.over || F.round > 2) return; const h = listing(F.list[F.round].map((n) => { const t = say(1, n); return F.got.includes(n) ? `<s>${t}</s>` : `<b>${t}</b>`; })); for (const w of ['a', 'b']) G.card(w, 'gate', h, 'CATCH'); },
  calm(G) { const D = G.data, F = D.fin; if (F.over) return; F.over = true; for (const w of ['a', 'b']) { G.card(w, 'gate', null); G.P[w].lift = 0; G.pose(w, ''); } for (const q of D.bips.list) if (q.act && q.act.n === 'float') q.do('gasp'); for (const u of D.guests) u.f.act('cheer'); F.t1 = F.t;   // (weight is back: dineralive.js lets all that nobody caught fall down)
    G.snd.play('drop'); G.big('WELL CAUGHT!', `${F.total} of 9`, 1300); G.after(1.5, () => G.win()); },
  floating(G, dt) {
    const D = G.data, F = D.fin; F.t += dt; if (G.host && F.t > SECS && !F.over && !F.sent) { F.sent = true; G.emit('calm', {}); }
    for (const it of G.items) { const q = it.data; if (q.off || it.weight > 1) continue; const f = q.way(G.T); it.pos.set(f.x, f.y, f.z); it.vy = 0; it.yaw += dt * 0.6; if (q.said && G.T - q.said > 0.9) q.said = 0; }
    for (const w of ['a', 'b']) { const p = G.P[w]; if (!G.mine(w)) continue; if (F.over) { p.lift = 0; continue; } const up = p.press.jump || (G.mode === 'solo' && G.active !== w && Math.sin(G.T * 0.9) > 0); const v = F.t < 1.2 ? 1.3 : up ? (p.pos.y < 6 ? 2.6 : -0.3) : -1; p.lift = { up: v, down: -v }; if (v > 0 && p.ground) { p.ground = false; p.on = null; p.vel.y = 1; }
      const dx = p.pos.x, dz = p.pos.z - 3, d = Math.hypot(dx, dz); if (d > 7.6) { p.pos.x -= dx / d * (d - 7.6); p.pos.z -= dz / d * (d - 7.6); }
      if (F.t > 1.5) for (const it of G.items) if (it.weight < 2 && !it.data.off && !it.data.said && Math.hypot(it.pos.x - p.pos.x, it.pos.y + 0.3 - p.pos.y - 0.8, it.pos.z - p.pos.z) < 1.15) { it.data.said = G.T; G.emit('catch', { id: it.id, w }); } }
  },
  // one wide picture with a lens of its own: G.wide of the engine; until it is there S.film does it (not on two devices: there the partner would stand still)
  wide(G, on) {
    const o = { at: V(0, 0, 3), secs: 1e9, t: 0, play(t, dt, cam, as) { G.data.wide.play(t, dt, cam, as); const C = window.TT.CAMS; for (const w of ['a', 'b']) { C[w].yaw = 0; C[w].free = 1; } } };
    if (G.wide) { G.wide(on ? o : null); return; } if (G.mode === 'room') return; G.S.film = on ? o : null; dispatchEvent(new Event('resize'));
  },

  draw(G, rdt) {
    const D = G.data, t = (D.clock = (D.clock || 0) + rdt); live(G, D, rdt); this.eye(G, D, rdt); D.lost.draw(rdt); if (D.gk) for (const g of D.gk) g.tick(rdt); if (D.guide) D.guide.draw(rdt); D.ring.scale.setScalar(1 + 0.02 * Math.sin(t * 4)); if (D.fin) { const F = D.fin; if (F.over && F.back == null) { F.back = 0; F.fly = D.fly; } if (F.over) F.back += rdt; const u = F.over ? cl(F.back / 0.75) : 0; D.open = sm((F.t - 0.8) / 1.8); D.fly = F.over ? F.fly * (1 - u * u) : Math.max(0, F.t - 1.6); D.away = Math.max(D.away || 0, cl((F.t - 1.6) / 2.2)); if (u >= 1 && !F.hit) { F.hit = 1; G.snd.play('drop'); } }
    D.jump = Math.max(0, (D.jump || 0) - rdt * 1.6); D.shake = Math.max(0, (D.shake || 0) - rdt * 1.4); for (const u of D.guests) { if (!G.playing) { u.g.visible = true; u.s = 1; continue; } const on = u === D.guest && !u.out; u.s = cl((u.s || 0) + (on ? rdt / 0.5 : -rdt / 0.3)); u.g.visible = u.s > 0.01; if (!u.g.visible) continue; const k = sm(u.s), hop = on ? Math.abs(Math.sin(D.jump * Math.PI)) * 0.7 * Math.min(1, D.jump * 2) : 0, a = sm(D.fly); u.g.scale.set(k, k * (1 + 0.03 * Math.sin(t * 3)), k); u.g.position.y = P0.guest.y + hop + a * (1.4 + 0.3 * Math.sin(t)); u.g.rotation.y = P0.guest.yaw + (on ? 0.4 * Math.sin(D.shake * 18) * D.shake : 0); }
    // the food: it tumbles when somebody runs by; what is served jumps and gets small
    for (const it of G.items) { const q = it.data; if (q.off) { const k = G.T - q.off; if (D.fin) { const u = cl(k / 0.7); it.mesh.position.copy(q.at || it.pos).lerp(D.v3 = (D.v3 || V()).set(TRAY.x, 1, TRAY.z), u * u); it.mesh.scale.setScalar(Math.max(0.001, 1 - u * u)); if (u >= 1) it.mesh.visible = false; continue; } q.gone = D.busy ? Math.min(1, (q.gone || 0) + rdt * 1.2) : 0; const s = Math.max(0.001, (1 + 0.35 * Math.max(0, Math.sin(Math.min(1, k * 3) * Math.PI))) * (1 - sm((q.gone - 0.4) / 0.6))); it.mesh.scale.setScalar(s); if (s < 0.01) it.mesh.visible = false; continue; }
      { const k = it.held && it.weight < 2 ? 0.7 : D.fin && !D.fin.over ? 1.4 : 1; q.big = (q.big || 1) + (k - (q.big || 1)) * (1 - Math.exp(-7 * rdt)); it.mesh.scale.setScalar(q.big); }   // (carried it is smaller, so he sees where he runs; in the great moment it is bigger)
      if (it.held) { q.sx = q.sz = q.ox = q.oz = 0; it.mesh.rotation.set(0, it.yaw, 0); continue; }
      // nothing has weight: who runs into a thing pushes it along in front of him, then it swims back (only what one sees, he can take it all the same)
      if (!D.fin && !it.fly && !q.way) { const e = Math.exp(-1.1 * rdt); q.ox = (q.ox || 0) * e; q.oz = (q.oz || 0) * e; for (const w of ['a', 'b']) { const p = G.P[w], R = it.r + 0.42; if (p.out || Math.abs(it.pos.y + it.h / 2 - p.pos.y - 0.7) > it.h / 2 + 0.7) continue; const ex = it.pos.x + q.ox - p.pos.x, ez = it.pos.z + q.oz - p.pos.z, d = Math.hypot(ex, ez); if (d < R) { const k = Math.min(1, 14 * rdt) * (R - d) / (d || 1); q.ox += ex * k; q.oz += ez * k; } } it.mesh.position.x += q.ox; it.mesh.position.z += q.oz; }
      for (const w of ['a', 'b']) { const p = G.P[w], d = Math.hypot(it.pos.x - p.pos.x, it.pos.z - p.pos.z); if (d < 1.7 && Math.abs(it.pos.y - p.pos.y - 0.6) < 1.6) { q.vx += p.vel.z * rdt * 1.6 * (1.7 - d); q.vz -= p.vel.x * rdt * 1.6 * (1.7 - d); } }
      if (q.push && G.T - q.push.t < 0.9) { const k = Math.sin(Math.PI * (G.T - q.push.t) / 0.9) * 1.6; it.mesh.position.x += q.push.x * k; it.mesh.position.y += q.push.y * k; it.mesh.position.z += q.push.z * k; q.vx += rdt * 14; }
      q.vx += (-q.sx * 9 - q.vx * 1.3) * rdt; q.vz += (-q.sz * 9 - q.vz * 1.3) * rdt; q.sx += q.vx * rdt; q.sz += q.vz * rdt; it.mesh.rotation.set(q.sx + 0.12 * Math.sin(t * 0.7 + q.ph), it.yaw, q.sz + 0.12 * Math.cos(t * 0.6 + q.ph)); }
    // the pad flies out of his hand and wobbles when it threw somebody
    D.padT += rdt; const s = D.spring; if (s) { const u = cl(1 - (s.at - G.T) / 0.28), e = Math.exp(-4.5 * D.padT) * Math.cos(D.padT * 26), k = 0.3 + 0.7 * u; D.padM.position.set(s.from.x + (s.x - s.from.x) * u, s.from.y + (s.y - s.from.y) * u + Math.sin(Math.PI * u) * 0.7, s.from.z + (s.z - s.from.z) * u); if (D.padL) { D.padL.tick(rdt); D.padM.scale.setScalar(k); } else D.padM.scale.set(k * (1 - e * 0.1), k * (1 + e * 0.7), k * (1 - e * 0.1)); }
    if (D.kickT) D.kick[D.kickI].rotation.z = (D.kickI ? 1 : -1) * 0.7 * Math.exp(-5 * (G.T - D.kickT)); for (const f of D.flaps) { const i = f.position.x > 0 ? 0 : 1; f.rotation.z = D.rides.some((r) => r.i === i && Math.abs(r.it.pos.x - f.position.x) < 1) ? (i ? 1 : -1) : f.rotation.z * Math.exp(-6 * rdt); }
    // the hand of light
    const R = D.rope; if (R) { R.t += rdt; const to = R.it ? R.it.pos : R.h || G.P[R.w].pos, on = R.it ? !!R.it.fly && R.t < 1.2 : R.t < 0.2 || (R.t < 1.6 && !!G.P[R.h ? 'a' : 'b'].pull); G.pose('a', on ? (R.h ? 'fly' : 'glove') : ''); D.line.visible = D.hand.visible = on; if (on) { const h = (G.FIG.a.tip || G.FIG.a.hand)(D.v = D.v || V()) || D.v; D.line.position.copy(h.isVector3 ? h : D.v); D.v2 = (D.v2 || V()).set(to.x, to.y + (R.h ? 0 : 0.4), to.z); D.line.lookAt(D.v2); const k = Math.min(1, R.t / 0.08); D.line.scale.set(1, 1, Math.max(0.1, D.line.position.distanceTo(D.v2) * k)); D.hand.position.copy(D.line.position).lerp(D.v2, k); } else { D.rope = null; G.FIG.a.aim = null; } }
    const g = G.playing && G.moves('a') && !R ? this.target(G) : null; D.aim.visible = !!g; if (g) { const h = g.it ? g.it.h * 0.5 : g.h != null ? 0.6 : 0.8; D.aim.position.set(g.pos.x, g.pos.y + h, g.pos.z); D.aim.rotation.set(Math.PI / 2 * 0.86, 0, 0); D.aim.scale.setScalar((g.it ? Math.max(0.9, g.it.h * 0.75) : 1.1) * (1 + 0.07 * Math.sin(t * 7))); } if (G.moves('a') && D.hotA !== !!g) G.hot('a', 'power', D.hotA = !!g);
    ['a', 'b'].forEach((w, i) => { const it = G.P[w].carry, m = D.mark[i], q = G.playing && G.moves(w) && it && it.weight < 2 && !D.fin ? this.throwTo(G, w) : null; m.visible = !!q; if (q) m.position.set(q.x, q.y + (q.to === 'a' || q.to === 'b' ? 0.9 : 0), q.z); });
    D.teach.draw(rdt); faceKey(G, !D.first || D.k > 1); if (!D.first || D.k > 2) this.scatter(G, rdt); D.alive.draw(rdt); hide(D); D.lens.length = 0; for (const v of window.TT.view()) D.lens.push(v.cam); D.bips.update(rdt, { t: G.T, people: [G.P.a, G.P.b], cams: D.lens });
  },
  end(G) { G.data.teach.stop(); for (const w of ['a', 'b']) { G.pose(w, ''); if (G.FIG[w].gadget) G.FIG[w].gadget(null); } G.FIG.a.aim = null; for (const w of ['a', 'b']) { G.P[w].lift = 0; G.card(w, 'gate', null); } },

  // ---------- peas without weight: they hang in the air and get out of the way when somebody runs through (until the engine's scatter.js is there)
  crumbs(G) { const n = G.E.low ? 12 : 18, I = new THREE.InstancedMesh(G.paint(new THREE.IcosahedronGeometry(0.1, 0), 0x8ad06a), G.mat('matt', { vertexColors: true }), n), A = [], box = [[0, -14.5, 5, 3], [0, -1.5, 13, 4], [0, 6, 14, 3], [17, 1, 4, 11], [-13.5, -1, 2, 11], [-2, 16, 9, 4]]; for (let i = 0; i < n; i++) { const b = box[i % box.length], h = V(b[0] + G.rnd(-0.5, 0.5) * b[2], G.rnd(0.35, 1.7), b[1] + G.rnd(-0.5, 0.5) * b[3]); A.push({ h, p: h.clone(), v: V() }); } I.userData.noCast = true; I.frustumCulled = false; G.add(I); G.data.peas = { I, A, M: new THREE.Matrix4() }; },
  scatter(G, rdt) { const { I, A, M } = G.data.peas, dt = Math.min(rdt, 0.05), up = G.data.fly ? 2.1 : 0; A.forEach((c, i) => { for (const w of ['a', 'b']) { const p = G.P[w], dx = c.p.x - p.pos.x, dy = c.p.y - p.pos.y - 0.8, dz = c.p.z - p.pos.z, d = Math.hypot(dx, dy * 0.7, dz); if (d < 0.9) { const k = (0.9 - d) * 60 * dt / (d + 0.1); c.v.x += dx * k + p.vel.x * dt * 3; c.v.y += dy * k; c.v.z += dz * k + p.vel.z * dt * 3; } } c.v.multiplyScalar(Math.exp(-1.1 * dt)); c.v.x += (c.h.x - c.p.x) * 0.5 * dt; c.v.y += (c.h.y + up - c.p.y) * 0.5 * dt; c.v.z += (c.h.z - c.p.z) * 0.5 * dt; c.p.addScaledVector(c.v, dt); I.setMatrixAt(i, M.makeTranslation(c.p.x, c.p.y + 0.05 * Math.sin(G.T + i), c.p.z)); }); I.instanceMatrix.needsUpdate = true; },

  // ---------- the side contest: tomatoes come down from the roof; who catches more
  duel(G) {
    const L = [], N = 24, M = [], busy = [...P0.food.c.map(([x, , z]) => [x, z]), [-5.4, -1.2], [P0.guest.x, P0.guest.z]]; for (let i = 0; i < N; i++) { let x, z, k = 0; do { x = G.rnd(-5.6, 5.6); z = G.rnd(-1.6, 6); } while (k++ < 20 && busy.some(([a, b]) => Math.hypot(x - a, z - b) < 1.4)); L.push({ t: 0.4 + i * 0.78, x, z, got: false }); }
    for (let i = 0; i < 7; i++) { const m = part('tomato', { size: 0.11, still: 1, lite: 1 }); m.visible = false; G.add(m); M.push(m); } // a ring on the floor where each one comes down: it closes until the tomato is there
    const F = M.map(() => { const r = new THREE.Mesh(new THREE.TorusGeometry(0.8, 0.055, 4, 24).rotateX(Math.PI / 2), G.mat('glow', { color: 0x2fd8d0 })); r.userData.noCast = true; r.visible = false; G.add(r); return r; }), at = (c, t) => Math.max(0, 9 - 0.5 * 9 * (t - c.t) ** 2);
    const D = plainLight(G, () => G.duel({ x: -5.4, y: 0, z: -1.2, name: 'TOMATO RAIN', how: 'Run under the tomatoes!', when: () => !G.data.first || G.data.k > 1, look: [0, 2], secs: 20,
      update(d) { const t = 20 - d.left; L.forEach((c, i) => { const m = M[i % 7], f = F[i % 7], on = t > c.t && t < c.t + 4.6 && !c.got; if (on) { const y = at(c, t); const fl = G.W.floor(c.x, 1, c.z, 0); f.position.set(c.x, (fl ? fl.y : 0) + 0.04, c.z); f.scale.setScalar(1 + 1.3 * Math.max(0, 1 - (t - c.t) / 2)); f.visible = true; m.visible = true; m.position.set(c.x, y, c.z); m.scale.setScalar(0.11 * (t > c.t + 4 ? Math.max(0.05, 1 - (t - c.t - 4) / 0.6) : 1)); for (const w of d.near(c.x, c.z)) if (Math.hypot(G.P[w].pos.x - c.x, G.P[w].pos.z - c.z) < 0.95 && y < G.P[w].pos.y + 1.7) d.touch(i, w, 'tom', { i }); } else if (t > c.t && t < c.t + 5) m.visible = f.visible = false; }); }, end() { for (const m of M) m.visible = false; for (const f of F) f.visible = false; } }));
    D.falls = L; D.got.tom = ({ i, w }) => { const c = L[i]; if (c.got) return; c.got = true; G.snd.play('pop', 3); G.fx.confetti(V(c.x, 0.8, c.z), 0.5, 8); D.add(w); };
    return D;
  },
};
