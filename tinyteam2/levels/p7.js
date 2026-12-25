// TINY TEAM 2 · planet 7 · NEON CANYON, THE MOTH WHO LOVES LIGHT (Coder 4, 24 Dec 2026; idea and kit: Blender A). The words and the learning of today's level 7 (sentences) in a new place with ONE idea: SHE FLIES TO EVERY LAMP, and two hands steer one moth.
//   shown  rings of light, first only to the side, then only up and down      used  two sentences with a gap: three rings with words fly before them
//   stop   the lamp in the hand: a sentence in two halves, and her back is the bridge (canyonstops.js)
//   turned the two change: who steered left and right steers up and down now, and there is more traffic      mixed  rush hour over the roofs of buses; the sentence is the bridge
//   great  the canyon ends: up through the northern lights, one picture for both, and the whole traffic flies behind them
// The place: canyonland.js. The flight: mothride.js. The stops: canyonstops.js. Light in the air: canyonlight.js. Sentences in pieces: skywords.js. The test player: tests/bot-p7.js.
import * as THREE from '/penalty/lib/three.module.min.js';
import { rng, ready } from '../words.js?v=8';
import { load, place, P7, TINT, at, frame } from './canyonland.js?v=3';
import { fleet } from './canyoncars.js?v=3';
import { makeRide } from './mothride.js?v=11';
import { makeStops } from './canyonstops.js?v=13';
import { makeFilm } from './canyonfilm.js?v=4';
import { northern, makeLine, sparks, wind, moon, air } from './canyonlight.js?v=3';
import { makeSong } from '/shared/future/song.js?v=1';
import { plainLight } from '/shared/future/gatekit.js?v=5';
import { makeGuide } from '/shared/future/guide.js?v=3';
import { makeBips } from '/shared/future/bips.js?v=1';
import * as FUTURE from '/shared/future/future.js?v=1';
import { makeLost } from '../lost.js?v=18';
import { makeAlive, makeLazy } from '/shared/future/mate.js?v=8';
import { teach7 } from './p7teach.js?v=6';
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, WHO = ['a', 'b'], SIDE = { a: 1, b: -1 }, svg = (d) => `<svg viewBox="0 0 24 24"><path d="${d}" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const SING = svg('M12 7v11M12 9c-2-5-8-5-8-1 0 4 5 5 8 4M12 9c2-5 8-5 8-1 0 4-5 5-8 4M12 12c-4 0-6 3-5 6 2 1 4-1 5-4M12 12c4 0 6 3 5 6-2 1-4-1-5-4M10 4l2 3 2-3');
// D.step: 0 to the moth · 1 flight 1 · 2 stop 1 · 5 flight 2 · 6 stop 2 · 7 the last flight · 8 over

export default {
  // ALONE nobody has to change the face: one stick flies the moth, and on foot the friend does his half by himself (canyonstops.js)
  friend: (G, m, still) => { const D = G.data; return D.stops && D.F.mode === 'rest' && !D.duel.on ? D.stops.friend(m, still) : null; },
  id: 'l7', name: 'NEON CANYON', room: 'space', sky: ['canyon', { turn: 180 }], area: { x: -90, z: -30, w: 180, d: 400 }, time: 540, stars: [750, 1200, 1600], how: 'A moth who loves every lamp! One steers left and right, the other one up and down. Talk!',
  // the first visit: who you are, what you do (shared/future/firstpage.js)
  pics: [{ face: 'me' }, { img: '/tinyteam2/pics/l7-1.jpg', say: 'Ride the moth!' }, { img: '/tinyteam2/pics/l7-2.jpg', say: 'Fly through rings!' }],
  powers: { a: { id: 'sing', name: 'SING', icon: SING }, b: { id: 'sing', name: 'SING', icon: SING } }, at: P7.start,
  load: (G) => Promise.all([ready(), load(G)]),
  build(G) {
    const D = G.data; Object.assign(D, { P7, step: 0, sent: {}, used: [], said: {}, g: [], t: 0, at0: 0, swarm: false, heard: '', over: false, great: null, ready: false, calm: !!G.S.fresh, calmT: 0 });
    for (const w of WHO) { const p = G.P[w]; p.held = false; p.lift = 0; G.speed(w, 1.12); G.pose(w, ''); }   // (what an ending leaves on the player)
    const low = G.E.low; G.deep = -8; G.view = { ...G.view, dist: 8.2, high: 1.8, pitch: 0.27, fov: 0 }; place(G, D); if (G.E.post && G.E.post.setGrade) G.E.post.setGrade({ glow: 0.36 });   /* (so many lamps before dark rock: less shine round each of them) */ D.fleet = fleet(G, D.H, low);
    D.S = sparks(G, low); D.wind = wind(G, low); D.moon = moon(G, D.H); D.puff = (p, o) => D.S.puff(p, o); D.trail = (p, k) => D.S.trail(p, k); D.N = northern(G, low); D.song = makeSong(() => G.snd.context, () => G.snd.fx); D.line = makeLine(); D.air = air(() => G.snd.context, () => G.snd.fx);
    const cards = () => { if (D.ride.cards() || (D.stops && D.stops.cards())) return; for (const w of WHO) G.card(w, 'gate', null); };
    D.ride = makeRide(G, D, cards); D.stops = makeStops(G, D, cards); D.rest = D.stops.rest;
    D.landed = (leg) => { D.step = leg === 1 ? 2 : 6; D.at0 = G.T; G.deep = (leg === 1 ? P7.one.o.y : P7.two.o.y) - 7; cards(); }; D.great = () => this.great(G);
    // the lost Bips: on the pads, never on the way
    const o1 = P7.one.o, o2 = P7.two.o, B = D.bips = makeBips({ scene: G.root, W: G.W, low, material: (k) => FUTURE.material(k === 'matt' ? 'soft' : k, { vertexColors: true, own: 1, keep: 1 }) });
    const onBridge = () => !!(D.two && D.two.L && !D.two.full);   // (while they build the bridge there is only the sentence)
    D.lost = makeLost(G, { places: [{ x: -7.2, y: 0, z: 0.5, yaw: 1.5 }   /* (not beside the start: "Go to the moth!" comes first) */, { x: 7.4, y: o1.y, z: o1.z + 2.6, yaw: -1.7 }, { x: o1.x - 7.4, y: o1.y, z: o1.z + 34, yaw: 1.5 }, { x: o2.x - 7.4, y: o2.y, z: o2.z - 4, yaw: 1.5 }, { x: o2.x + 7.4, y: o2.y + P7.two.up, z: o2.z + 39, yaw: -1.5 }].map((p, i) => (i === 1 ? { ...p, x: o1.x + 7.4 } : p)), points: [40, 20], secs: 5, van: P7.van, K: D.K, when: () => D.F.mode === 'rest' && !D.busy() && D.step < 7 && !D.calm && G.T > D.calmT + 2 && !onBridge(), off: () => onBridge(), bip: (i) => B.figure({ size: 2, color: [0xff8f33, 0x2f9bf0, 0xff78b4, 0x47c46a, 0x8f6bff][i], top: ['phones', 'cap', 'propeller', 'lamp', 'spoon'][i], act: 'wait' }) });
    D.busy = () => { const s = D.one, r = s.R[Math.min(1, s.n)]; return D.duel.on || (D.step === 2 && s.n < 2 && !r.done && (s.n ? s.lan.b : s.dark && s.lan.a)); };
    if (D.lost.show && D.calm) D.lost.show(false); D.teach = teach7(G, D); D.pal = makeAlive(G, { ...D.stops.pal, off: () => D.F.mode !== 'rest' || D.step > 6, home: (m) => { const v = (D.step === 0 || (D.ready && !D.stops.friend(m))) && this.goal(G, m), far = (w) => Math.hypot(G.P[w].pos.x - v.x, G.P[w].pos.z - v.z); return v && far(m) < 8 && far(G.active) < 7 ? { x: v.x, z: v.z, r: 0.9 } : null; } }); D.lazy = makeLazy(G, D.stops.key, [[20, () => D.stops.hint()], [40, () => D.stops.help()]]);
    makeFilm(G, D); this.duel(G); D.guide = makeGuide(G, { area: () => 'c', links: {}, goal: (w) => this.goal(G, w) }); D.K.done(); D.H.done(); G.wide(null); G.split({ tilt: 3, now: true });   /* (the leaning line is drawn once behind the card, so its first bend does not make the picture wait) */
  },

  // the side contest: little lights that sit down on the second pad of stop 1
  duel(G) {
    const D = G.data, o = P7.one.o, N = 7, L = Array.from({ length: N }, () => ({ x: 0, z: 0, no: 0, on: 0 })), m = new THREE.InstancedMesh(new THREE.SphereGeometry(0.24, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffe08a, toneMapped: false }), N), X = new THREE.Object3D(); m.count = 0; m.frustumCulled = false; m.castShadow = false; m.userData.noCast = true; m.userData.sh = 1; G.add(m); const sit = (l, s) => { const R = rng(s); l.x = o.x - 6 + 12 * R(); l.z = o.z + 24 + 13 * R(); };
    const q = plainLight(G, () => G.duel({ x: o.x + P7.one.bell[0], y: o.y, z: o.z + P7.one.bell[1], name: 'CATCH THE LIGHTS', how: 'Touch a light to catch it!', look: [o.x, o.z + 31], secs: 15, start() { L.forEach((l, i) => { l.no = 0; l.on = G.T; sit(l, 31 + i * 7); }); m.count = N; }, end() { m.count = 0; },
      update(d) { L.forEach((l, i) => { for (const w of d.near(l.x, l.z)) { const p = G.P[w].pos; if (G.T - l.on > 0.25 && Math.hypot(p.x - l.x, p.z - l.z) < 0.8) q.touch(i + ':' + l.no, w, 'bug', { i, no: l.no }); } }); } }));
    q.got.bug = ({ i, w, no, at: t }) => { const l = L[i]; if (l.no !== no || !q.on) return; l.no++; l.on = t; q.add(w); D.song.pipe([0, 4, 7, 12][l.no % 4], { secs: 0.2 }); D.puff(X.position.set(l.x, o.y + 1, l.z), { n: 8, color: 0xffe08a }); sit(l, 31 + i * 7 + l.no * 101); };
    D.duel = q; D.bugs = { L, m, tick() { if (!m.count) return; L.forEach((l, i) => { X.position.set(l.x, o.y + 0.9 + 0.15 * Math.sin(G.T * 4 + i * 2), l.z); X.scale.setScalar(sm((G.T - l.on) / 0.25)); X.updateMatrix(); m.setMatrixAt(i, X.matrix); }); m.instanceMatrix.needsUpdate = true; } }; },

  start(G) { G.split({ now: true }); G.data.teach.start(); },
  // the button while they fly: she sings with them. Both at the same moment: she turns once round
  power(G, who, on) { const D = G.data; if (on && G.mine(who)) D.ride.sing(who); },
  grab(G) { return G.data.F.mode !== 'rest'; },
  fell(G, w) { const p = G.P[w].pos; G.data.puff(V(p.x, p.y + 1, p.z), { n: 12, color: 0xffb3cf }); },

  update(G, dt) {
    const D = G.data, T = G.T, P = G.P, F = D.F; D.lazy(); if (D.calm) { G.S.left += dt; if (D.step > 1 || (F.leg === 0 && D.eaten() >= 6) || T > 200) { D.calm = false; D.calmT = T; if (D.lost.show) D.lost.show(true); } } else if (D.lost.off && D.lost.show) D.lost.show(true);   /* (the first visit: calm until she has eaten six rings) */
    D.back.solid.solid = F.mode === 'rest'; D.ride.update(dt); D.stops.update(dt);
    if (F.mode !== 'rest' && D.step !== 7) D.step = [1, 5, 7][F.leg]; if (D.over) D.step = 8;
    // both beside her: all aboard
    if (G.host && F.mode === 'rest' && D.ready && !D.duel.on && D.step < 7) { const l = P7.legs3[F.leg], v = at(l.from, 0, -P7.legs, V()), m = D.moth.root.position, far = (p) => Math.min(Math.hypot(p.x - v.x, p.z - v.z), Math.hypot(p.x - m.x, p.z - m.z)), here = (w, r) => !P[w].out && !P[w].pull && far(P[w].pos) < r && Math.abs(P[w].pos.y - v.y) < 2.6; D.alone = G.mode === 'solo' && here(G.active, 3.9) ? (D.alone || 0) + dt : 0; const near = WHO.every((w) => here(w, D.alone > 6 && w !== G.active ? 8 : 3.9)); /* (alone: the friend walks up to her like the player; only when the player has stood there for 6 s she takes him from 8 m too) */ D.stand = near ? (D.stand || 0) + dt : 0; if (D.stand > 0.35 && D.sent['b' + F.leg] == null) { D.sent['b' + F.leg] = T; D.alone = 0; G.emit('board', { leg: F.leg }); } }
    D.lost.tick(dt); this.words(G); D.pal();
  },
  words(G) {
    const D = G.data, F = D.F, key0 = [D.step, F.mode, D.duel.on ? 1 : 0, D.ready ? 1 : 0].join('|'), L = {}, steer = F.mode === 'fly' && F.leg < 2 && G.T - F.t > 1.8 && G.T - F.t < 8.5; const asks = F.mode === 'fly' && D.ride.A.state === 'ask' && !D.duel.on; if (!asks) D.steered = false; else if (G.mode === 'solo') { const s = D.ride.stick(G.active); if (Math.hypot(s.x, s.y) > 0.3) D.steered = true; } for (const w of WHO) L[w] = asks ? (G.mode === 'solo' && !D.steered ? 'Steer to the <b>word</b>: ◀ ▶ ▲ ▼' : null) : steer ? (G.mode === 'solo' ? 'Steer the <b>moth</b>!' : w === F.xw ? 'You steer: ◀ ▶' : 'You steer: ▲ ▼') : D.step === 7 && !D.over ? 'Sing with the <b>moth</b>! {power}' : F.mode === 'fly' && !D.duel.on && G.T - F.t > 1.5 ? 'Follow the <b>light</b>!' : F.mode === 'land' && D.step < 7 ? 'She lands. <b>Hold on!</b>' : D.duel.on || F.mode !== 'rest' || D.step > 6 ? null : D.step === 0 ? (G.T > 0.5 ? 'Go to the <b>moth</b>!' : null) : D.stops.say(w); const key = key0 + L.a + '|' + L.b; if (key === D.said.key) return; D.said.key = key; for (const w of WHO) G.tell(w, L[w], { tag: L[w] && L.a === L.b && !asks ? 'BOTH TOGETHER' : '', with: asks }); },
  goal(G, w) { const D = G.data; if (D.F.mode !== 'rest' || D.duel.on) return null; if (D.step === 0) { const m = D.moth.root.position; return { x: m.x + SIDE[w] * 1.7, z: m.z - 1.6, in: 'c', stop: 0.8 }; } return D.stops.goal(w); },

  // the great moment: the canyon ends, the northern lights hang down to the ground, the line is gone, and everybody who was in the way today flies behind them
  great(G) {
    const D = G.data, F = D.F, c = V(), look = V(), o = V(); D.N.near.visible = true; D.swarmAt = G.T; D.F.mirror = 1; D.moon.g.visible = true; let e = null;
    G.wide({ at: D.moth.root.position, come: 1.5, go: 0.8, play: (t, dt, cam, as) => { F.wcam = cam; const tall = cl((1.2 - as) / 0.6), k = cl(1.3 / as, 1, 1.6), f = frame(F.s), u = sm((t - 7) / 4), n = sm((t - 14) / 3.6), a = f.h + PI - 0.35 - (PI - 0.85) * u - (PI + 0.15) * n, r = (13 - 1.5 * u + 0.5 * n) * k, m = D.moth.root.position; F.mirror = -Math.cos(a - f.h); F.clear = r * Math.max(0, -Math.cos(a - f.h)) + 6; c.set(m.x + Math.sin(a) * r, m.y + 4.2 - 2.4 * u - 1.6 * n + Math.sin(f.up) * r * Math.cos(a - f.h), m.z + Math.cos(a) * r); if (!e) { e = true; o.copy(c); } o.lerp(c, 1 - Math.exp(-9 * dt)); at(F.s + (10 - 15 * u + 40 * n ** 4 /* (late: until then the lens looks at her, not past her) */) * (1 - 0.62 * tall * (1 - 0.3 * n)), F.x * 0.5 * n, 0.8 + 5 * n, look); cam.position.copy(o); cam.up.set(0, 1, 0); cam.lookAt(look); const v = 54 + 5 * u - 3 * n + 20 * tall; if (Math.abs(cam.fov - v) > 0.05) { cam.fov = v; cam.updateProjectionMatrix(); } } }); },
  swarm(G, t) { const D = G.data, F = D.F; if (!D.swarmAt || D.show) return; const all = [...D.ride.CARS.flat().filter((c) => c.kind !== 'snail'), ...D.ride.STREAM, ...D.ride.CARS.flat().filter((c) => c.kind === 'snail')]; D.swarm = true; const T = G.T - D.swarmAt; all.forEach((c, i) => { const n = i / all.length, a = i * 2.4 + 0.25 * t, r = 5 + 7.5 * ((i * 0.618) % 1), back = Math.max(15, F.clear || 0) + 62 * n + 70 * (1 - sm((T - 1 - 2 * n) / 5)); c.v.room = 0.6; D.ride.car({ v: c.v, k: 1 }, F.s - back, Math.cos(a) * r * 1.25, 1 + Math.sin(a) * r * 0.62, 0.12 * Math.sin(t * 2 + i)); }); },

  draw(G, rdt) {
    const D = G.data; if (!D.ride || !D.stops) return; D.t += rdt; D.ride.draw(rdt, D.t); this.swarm(G, D.t); D.stops.draw(rdt, D.t); D.bugs.tick(); D.S.update(rdt); D.N.tick(rdt); D.moon.tick(D.F, D.t, rdt); D.N.great(D.swarmAt ? sm((G.T - D.swarmAt - 5) / 6) : 0); D.N.soft(D.moon.near); D.wind.tick(D.F.s, D.F.mode === 'fly' ? D.F.v : 0, rdt); D.air.set(D.F.mode === 'fly' || D.F.mode === 'land' ? D.F.v : 0, 0.5 + 0.5 * Math.sin(D.moth.S.beat));
    const cams = window.TT.view().map((v) => v.cam); D.fleet.draw(rdt, D.t, cams); D.H.update(rdt, [], cams); D.K.update(rdt, [G.P.a.pos, G.P.b.pos], cams); if (!D.lost.off) D.lost.draw(rdt); D.teach.draw(rdt); D.bips.update(rdt, { t: G.T, people: [G.P.a, G.P.b], cams }); D.guide.draw(rdt); },
  // whoever is on her back when it ends stays there (the film takes them off, or the next level); only her light is not before the lens any more
  end(G) { const D = G.data; if (D.teach) D.teach.stop(); G.quiet = false; G.view.fov = 0; if (D.moon) D.moon.calm(1); if (D.line) D.line.close(); if (D.air) D.air.close(); for (const w of WHO) { const p = G.P[w], r = G.FIG[w].root, up = p.held && D.F && D.F.mode !== 'rest'; if (!up) { r.rotation.set(0, r.rotation.y, 0); p.held = false; } G.pose(w, ''); G.speed(w, 1); p.lift = 0; G.card(w, 'gate', null); G.look(w, null); } },
};
