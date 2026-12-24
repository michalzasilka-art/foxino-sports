// TINY TEAM 2 · planet 2 · HOT & COLD (Coder 4, 23 Dec 2026). The rules and words of today's level 2 (opposites) in a new place with ONE idea: EACH ONE CAN ONLY HELP THE OTHER, ACROSS THE ZIP.
// The planet has come open along a giant zip; it is the line between the two halves of the screen. {a} walks on the hot side, {b} on the cold one. The sun ray melts, lights and boils what lies on {b}'s side, the frost ray
// freezes what lies on {a}'s side. Every solved task closes the zip a piece further: both must hold the handles at the same time.
//   shown   the slider's handles: one is frozen, one is red-hot      used     lava before {a}, ice before {b}, two geysers
//   turned  the raft: warm air goes up, cold air goes down           mixed    the race down the frozen waterfall: he runs and helps the other lane at the same time      over  the zip closes, one picture
// The place is in zipland.js, the test player in tests/bot-p2.js.
import * as THREE from '/penalty/lib/three.module.min.js';
import { rng, ready } from '../words.js?v=8';
import { sign, html, text, pairOk, told, mix } from './taskview.js?v=3';
import { board } from '../things.js?v=19';
import * as FUTURE from '/shared/future/future.js?v=1';
import { place, load, laneY, LOOK, PLACES as P0, F1, F2, Z0, USE, WAY } from './zipland.js?v=6';
import { makeLost } from '../lost.js?v=12';
import { kitGate, plainLight } from '/shared/future/gatekit.js?v=3';
import { makeGuide } from '/shared/future/guide.js?v=2';
import { makeBips } from '/shared/future/bips.js?v=1';
import { makeLife } from './zipalive.js?v=5';
import { makeFilms } from './zipfilm.js?v=7';
import { teach2 } from './p2teach.js?v=2';
import { makeAlone } from './p2alone.js?v=2';
import { makeLazy, tipGate } from '/shared/future/mate.js?v=2';
const P2low = (G, w) => G.P[w].pos.y < 4.7 && G.P[w].pos.z < 57.5 && G.P[w].pos.z > 46.5;
import { loadPlanets } from '../planets.js?v=4';
let SPACE = null;
const SUN = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.6" fill="currentColor"/><path d="M12 1.8v3M12 19.2v3M1.8 12h3M19.2 12h3M4.800 4.800l2.1 2.1M17.100 17.100l2.1 2.1M4.800 19.200l2.1-2.1M17.100 6.900l2.1-2.1" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>', ICE = '<svg viewBox="0 0 24 24"><path d="M12 2v20M3.3 7l17.4 10M3.3 17L20.700 7M9 3.5l3 3 3-3M9 20.5l3-3 3 3M3 11l4-1-1-4M21 13l-4 1 1 4M3 13l4 1-1 4M21 11l-4-1 1-4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, SIDE = { a: 1, b: -1 }, WHO = ['a', 'b'], STOP = P0.stops, HOVER = 0.6, FAST = 1.35;
// the four pulls: which cords, from where to where he runs, how long it takes
const PULLS = [{ grip: 1, from: 0, to: 1, secs: 2.4 }, { cord: 0, from: 1, to: 2, secs: 2.8 }, { cord: 1, from: 2, to: 3, secs: 3.8 }, { grip: 1, from: 4, to: 5, secs: 2.6 }];

const FASTRUN = /[?&]fast=1/.test(location.search) && !/[?&]film/.test(location.search);
const S0 = (G) => (G.P.a.pos.z + G.P.b.pos.z) / 2;
export default {
  oneDoes: () => true,   // (alone nobody has to change the face: the friend does his half, p2alone.js)
  id: 'l2', name: 'HOT & COLD', room: 'space', sky: ['hotcold', { turn: 180, zip: 0 }], area: { x: -32, z: -24, w: 64, d: 220 }, time: 300, stars: [750, 1250, 1650], how: 'The planet is open! Help each other across the zip and close it.',
  // the first visit: who you are, what you do (shared/future/firstpage.js)
  pics: [{ face: 'me' }, { img: '/tinyteam2/pics/l2-1.jpg', say: 'Melt the ice!', b: { img: '/tinyteam2/pics/l2-2.jpg', say: 'Freeze the fire!' } }, { img: '/tinyteam2/pics/l2-3.jpg', say: 'Close the zip!' }],
  joke: { a: 'phew', b: 'brrr' },   // (what he does while he waits: shared/future/jokes.js)
  powers: { a: { id: 'sun', name: 'SUN RAY', icon: SUN }, b: { id: 'frost', name: 'FROST RAY', icon: ICE } }, at: P0.start,
  load: (G) => Promise.all([ready(), load(G), /[?&]grey=1/.test(location.search) ? null : loadPlanets({ low: G.E.low }).then((s) => { SPACE = s; }).catch(() => null)]),
  build(G) {
    const D = G.data, long = G.mode === 'solo' ? 2 : 1; Object.assign(D, { step: 0, pi: 0, ready: false, on: { a: false, b: false }, aim: { a: null, b: null }, hold: { a: false, b: false }, hk: 0, go: null, T: [], talk: [], g: [], long, hov: { a: HOVER, b: HOVER }, grip: { a: false, b: false }, hint: '', race: { state: 'off', t: 0, v: { a: 0, b: 0 }, z: { a: 0, b: 0 }, x: { a: 0, b: 0 }, fin: {}, first: null }, said: {}, used: [], calm: !!G.S.fresh, shine: { a: 0, b: 0 }, off: {}, come: -9 });
    for (const w of WHO) G.P[w].held = false;   // (an ending with held: 1 leaves this on the player, and then he cannot jump)
    G.deep = -4.6; G.view = { ...G.view, dist: 8.8, high: 2, pitch: 0.2 }; place(G, D); const zip = D.zip;
    // ---------- what the rays can do. w = whose ray, secs = how long he must hold it there, last = how long it stays so
    const T = (o) => { const t = { k: 0, sent: -9, until: -1, secs: 0.8, r: 0.8, far: 16, last: 0, when: () => true, ...o }; D.T.push(t); return t; };
    const s0 = STOP[0] + P0.grip.z;
    D.tg = { ga: T({ id: 'ga', w: 'b', x: 2.5, y: 1, z: s0, secs: 0.9, when: () => !D.grip.a }), gb: T({ id: 'gb', w: 'a', x: -2.5, y: 1, z: s0, secs: 0.9, when: () => !D.grip.b }),
      pool: T({ id: 'pool', w: 'b', x: P0.pool.x - 1.5, y: 0.1, z: P0.pool.z - 1, r: 3.5, last: 11 * long, when: () => D.step >= 1 }),
      jet: T({ id: 'jet', w: 'a', x: P0.jet.x, y: F1, z: P0.jet.z, r: 1.4, secs: 0.9, last: 9 * long, when: () => D.step >= 2 }), stairs: T({ id: 'stairs', w: 'b', x: 8.5, y: F1 + 0.5, z: 53.2, r: 1.4, secs: 0.9, last: 13 * long, when: () => D.step >= 2 }) };
    D.walls.forEach((q, i) => { D.tg['wall' + i] = T({ id: 'wall' + i, w: 'a', x: P0.walls[i].x + 2.4, y: 1.4, z: P0.walls[i].z, r: 2.6, secs: 1, when: () => D.step >= 1 && !q.gone }); });
    D.blocks.forEach((q, i) => { D.tg['block' + i] = T({ id: 'block' + i, w: G.other(q.w), x: q.x, y: q.y + 0.8, z: q.z, r: 2, secs: 0.4, far: 34, race: true, when: () => D.race.state === 'run' && !q.open && q.z > D.race.z[q.w] }); });
    const again = (t) => { const was = t.until > G.T; t.until = G.T + (D.calm ? 45 : t.last); t.k = 0; t.sent = -9; return !was; };
    G.on('do', ({ id }) => { const t = D.tg[id]; if (!t) return; const n = +id.slice(-1);
      if (id === 'ga' || id === 'gb') { const w = id[1]; if (D.grip[w]) return; D.grip[w] = true; G.points(20, t); G.snd.play('star', 1); G.say(w, id === 'ga' ? 'Not hot now. Thank you!' : 'Not cold now. Thank you!', 1700); if (D.life) { D.life.cloud(t.x, 0.9, t.z, id === 'ga', 8, 0.9); D.life.cheer(); } if (D.grip.a && D.grip.b) { D.ready = true; G.snd.play('found', 1); } }
      else if (id === 'pool') { if (again(t)) { G.snd.play('star', 0); G.say('ab', 'The lava is cold!', 1400); if (D.life) { for (let i = 0; i < 6; i++) D.life.cloud(P0.pool.x + 3.6 * Math.cos(i), 0.3, P0.pool.z + 3 * Math.sin(i), true, 3, 1.4); D.life.cheer(); } } }
      else if (/^wall/.test(id)) { const q = D.walls[n]; if (q.gone) return; q.gone = true; G.free(q.m); G.points(20, t); G.snd.play('splash'); if (D.life) { for (let i = 0; i < 5; i++) D.life.cloud(P0.walls[n].x - 4 + i * 2, 0.5, P0.walls[n].z, false, 3, 1.3); D.life.cheer(); } G.say('b', 'Thank you, {a}!', 1300); }
      else if (id === 'jet') { if (again(t)) { G.snd.play('splash'); G.say('ab', 'Hot water goes up!', 1500); } }
      else if (id === 'stairs') { if (again(t)) { t.from = G.T; G.snd.play('star', 0); G.say('ab', 'Stairs of ice!', 1500); } }
      else if (/^block/.test(id)) { const q = D.blocks[n]; if (q.open) return; q.open = true; q.at = G.T; if (!q.hit) { G.points(20, t); G.say(q.w, 'Thank you!', 800); } G.snd.play(q.w === 'b' ? 'splash' : 'star', 2); if (D.life) D.life.cloud(q.x, q.y + 0.6, q.z, q.w === 'a', 7, 1.1, 1.4, 1.4); } });
    G.on('ouch', ({ w, z }) => { G.launch(w, 1.3, { x: 0, z: z > P0.pool.z ? 5.4 : -5.4 }, 0); G.act(w, 'ouch'); G.say(w, 'Ouch! Hot!', 1000); G.sfx.pop(false); });

    // ---------- the cords and the handles: both at the same time
    const ringG = new THREE.TorusGeometry(0.34, 0.075, 7, 20), ringF = new THREE.TorusGeometry(0.34, 0.075, 5, 12), use = G.mat('glow', { color: USE });
    D.cords = P0.cords.map((q) => WHO.map((w) => { const g = new THREE.Group(), post = D.kit ? LOOK.post(LOOK.TINT[w]) : new THREE.Mesh(G.paint(new THREE.CylinderGeometry(0.1, 0.14, 1.5, 10).translate(0, 0.75, 0), 0xb3bacb), G.mat('matt', { vertexColors: true })), r = new THREE.Mesh(ringG, use); r.position.set(0, 1.3, -0.3); g.add(post, r); g.position.set(SIDE[w] * q.x, q.y, q.z); g.visible = false; G.add(g); if (D.kit) { const f = LOOK.postFar(LOOK.TINT[w]); G.shade(post, LOOK.POST); f.visible = false; g.add(f); (D.lod = D.lod || []).push({ x: SIDE[w] * q.x, z: q.z, far: false, set(v) { post.visible = !v; f.visible = v; r.geometry = v ? ringF : ringG; } }); } G.cyl({ x: SIDE[w] * q.x, y: q.y, z: q.z, r: 0.16, h: 1.4, mesh: false, cam: false, safe: false }); return { g, r }; }));
    const half = (w) => (G.P[w].pos.x > zip.line(G.P[w].pos.z) ? 1 : -1); D.ring = (w) => { const p = PULLS[D.pi]; let e = half(w); if (!p) return null; if (p.cord === 1 && half(G.other(w)) === e) e = SIDE[w];   // (the one on the side where he stands: nobody is ever locked out. At the top one can always walk across: there two on one side get two cords)
      if (p.grip) { const q = zip.place(STOP[p.from] - Z0); return { x: q.x + SIDE[w] * (P0.grip.x + 0.5), y: 0, z: q.z + P0.grip.z }; } const c = P0.cords[p.cord]; return { x: e * c.x, y: c.y, z: c.z - 0.3 }; };
    G.on('hold', ({ w, on }) => { if (D.go) return; D.hold[w] = on; G.pose(w, on ? 'pull' : ''); G.hot(w, 'grab', on); G.snd.play(on ? 'net' : 'drop'); const o = G.other(w); if (on && !D.hold[o]) G.say(o, `${G.WHO[w]} waits. Take your handle!`, 2000); });
    G.on('zip', ({ i }) => { if (D.go || i !== D.pi) return; const q = PULLS[i]; D.go = { ...q, i, t: 0, p0: STOP[q.from] - Z0, p1: STOP[q.to] - Z0 }; D.ready = false; D.hk = 0; for (const w of WHO) { D.hold[w] = false; G.hot(w, 'grab', false); G.pose(w, q.grip ? 'hold' : ''); G.tell(w, null); if (q.cord != null) G.freeze(w, true); } G.snd.play('whistle', 2); G.snd.play('roll'); G.big(i === 3 ? 'CLOSE IT!' : 'ZIP!', '', 1000); });

    // ---------- the pairs, across the zip (ENGLISH-FIRST: shape match, any lesson): {a} has the first halves, {b} the second ones. One says his word, the other one stands on the board that belongs to it; the roles change with every pair
    P0.talk.forEach((q, i) => { const K = { i, state: 'idle', q: null, p: -1, had: [], tries: 0, wrong: 0, reader: 'a', sent: -9, B: {} }; D.talk.push(K);
      for (const w of WHO) K.B[w] = [1, 0, -1].map((e, j) => { const x = SIDE[w] * q.x + e * P0.gap, m = G.cyl({ x, y: q.y, z: q.z, r: 0.8, h: 0.13, color: USE, look: 'glow', name: 'button', ...(D.kit ? { mesh: false, cam: false } : {}) }), b = sign(2.3, 1.35, { rim: w === 'a' ? '#ff5a4a' : '#3f74ff' }), B3 = D.kit ? D.K.thing('button', { x, y: q.y, z: q.z, colour: LOOK.TINT[w] }) : null; if (B3) G.add(B3); b.position.set(x, q.y + 2.05 + (j === 1 ? 0.75 : 0), q.z + 1.15 + (j === 1 ? 0.25 : 0)); b.visible = false; G.add(b); return { m, b, x, z: q.z, no: 0, j, on: false, cap: B3 && B3.getObjectByName('button-cap'), k3: 0 }; });
      const far = () => WHO.some((w) => Math.abs(G.P[w].pos.y - q.y) > 2 || Math.abs(G.P[w].pos.z - q.z) > 7 || G.P[w].out), hide = () => { for (const v of WHO) for (const x of K.B[v]) x.on = x.b.visible = false; }, half = (p, w) => K.q.pairs[p][w];
      const cards = () => { for (const w of WHO) G.card(w, 'gate', null); G.quiet = K.state === 'ask'; if (K.state !== 'ask') return; const r = K.reader, d = G.other(r), it = html(half(K.p, r)); if (G.mode === 'solo') { G.card(d, 'gate', it, `${G.WHO[r].toUpperCase()} SAYS THIS. WHAT FITS?`); return; }   /* (alone: the friend says it) */ G.card(r, 'gate', it, `SAY IT TO ${G.WHO[d].toUpperCase()}`); G.card(d, 'gate', 'Stand on what <b>fits</b>!', `LISTEN TO ${G.WHO[r].toUpperCase()}`); };
      G.on('talk' + i, (d) => { const w = G.other(d.r || K.reader);
        if (d.k === 'ask' && K.state !== 'ask' && K.state !== 'done') { if (d.q) { K.q = d.q; K.had = []; } Object.assign(K, { state: 'ask', p: d.p, reader: d.r, s: d.s, order: d.o, tries: 0 }); hide(); const big = d.o.some((p) => text(half(p, w)).length > 13); d.o.forEach((p, n) => { const b = K.B[d.s][d.o.length < 3 ? n * 2 : n]; b.p = p; b.on = b.b.visible = true; G.only(w, b.b); b.b.mark(''); b.b.show(half(p, w)); const k = big ? 1.36 : 1; b.b.scale.setScalar(k); b.b.position.y = q.y + 2.05 + (big ? 0.15 : 0) + (b.j === 1 && d.o.length !== 2 ? (big ? 1.9 : 0.75) : 0); }); cards(); G.sfx.pop(); return; }
        if (d.k === 'help' && K.state === 'ask') { const b = K.B[K.s][d.d]; if (!b.on) return; K.tries++; b.no = 1; b.on = false; b.b.mark('wrong'); G.after(1, () => { if (!b.on) b.b.visible = false; }); G.sfx.pop(); return; }   // (alone, and he does nothing for a long time: one wrong board goes away)
        if (d.k === 'go' && K.state === 'ask') { const b = K.B[K.s][d.d], at = { x: b.x, y: q.y + 1, z: b.z }; if (!b.on) return;
          if (pairOk(K.q, K.reader, K.p, b.p)) { hide(); G.points(K.tries ? 40 : 100, at); K.had.push(K.p); b.b.visible = true; b.b.mark('right'); G.after(1.6, () => { if (!b.on) b.b.visible = false; }); G.sfx.star(1); told(K.q.pairs[K.p].full); K.reader = G.other(K.reader); K.state = K.had.length >= K.q.pairs.length ? 'done' : 'wait'; K.next = G.T + 1.9; if (K.state === 'done') { G.done(K.q, true, 1 + K.wrong); D.ready = true; D.said.step = ''; G.snd.play('found', 1); for (const c of D.cords[i]) c.g.visible = true; for (const v of WHO) for (const x of K.B[v]) x.m.solid.solid = false; } }
          else { K.tries++; K.wrong++; b.no = 1; b.on = false; b.b.mark('wrong'); G.after(1, () => { if (!b.on) b.b.visible = false; }); G.lose(5, at); G.sfx.aww(); }
          cards(); } });
      // the host makes a new round: a pair that is not found yet, for the one who had to look before
      const round = () => { const q = K.q || G.task('match', { n: 3, max: 44 }), n = Math.min(3, q.pairs.length), left = q.pairs.map((_, p) => p).filter((p) => !K.had.includes(p)), r = G.mode === 'solo' ? G.other(G.active) : K.q ? K.reader : G._turn(), p = left[Math.floor(Math.random() * left.length)], o = mix([p, ...mix(q.pairs.map((_, j) => j).filter((j) => !pairOk(q, r, p, j))).slice(0, n - 1)]); G.emit('talk' + i, { k: 'ask', ...(K.q ? {} : { q }), p, r, o, s: G.P[G.other(r)].pos.x > 0 ? 'a' : 'b' }); };
      K.tick = (dt) => { { const w = G.other(K.reader), z = G.P[w].pos.z, on = K.state === 'ask' && z > q.z - 7 && z < q.z - 1; if (K.look && (!on || K.look !== w)) { G.look(K.look, null); K.look = null; } if (on && !K.look) { K.look = w; G.look(w, { x: SIDE[K.s] * q.x, z: q.z + 1.2, pitch: 0.2 }); } }   /* (he sees all three boards, also on a phone upright) */ if (G.mode === 'solo' && K.state === 'ask' && K.reader === G.active) { K.state = 'wait'; K.next = G.T + 0.3; hide(); cards(); }
        const on = D.pi === i + 1 && !D.go; if (on && G.host && !D.teach.on && (K.state === 'idle' || K.state === 'wait') && !far() && G.T > (K.next || 0) && G.T - K.sent > 2 && !G._duels.some((d) => d.on) && !(D.lost.at && !D.lost.at.away)) { K.sent = G.T; round(); }
        for (const v of WHO) for (const b of K.B[v]) for (const w of WHO) { const p = G.P[w], A = b.at || (b.at = { a: 0, b: 0 }), is = !p.out && p.on === b.m.solid && K.state === 'ask' && v === K.s && b.on; A[w] = is ? A[w] || G.T : 0; if (!is || !G.moves(w)) continue; if (w === K.reader) { if (A[w] === G.T) G.say(w, `Say it to ${G.WHO[G.other(w)]}!`, 1800); } else if (G.T - A[w] > 0.45 && G.T - (K.go || -9) > 0.6) { K.go = G.T; G.emit('talk' + i, { k: 'go', d: b.j }); } } }; });

    // ---------- the word gates (all doors in one colour: a red door under the word "cold" would teach the wrong thing)
    P0.gates.forEach((q, i) => { const o = { ...q, near: 7, points: [100, 40], neutral: true, color: 0x7a86a8, wallColor: 0xd8deea }; if (D.kit) { const g = kitGate(G, D.K, o); D['k' + i] = g; D.g.push(g.T); } else D.g.push(G.gate(o)); });

    // ---------- the raft: {a}'s warm air lifts it, {b}'s cold air brings it down
    const R = D.raft; Object.assign(R, { f: F2, vf: 0, n: 0, sent: -9, wait: 0 }); const hoop = [6, 3].map((n) => new THREE.TorusGeometry(3.6, 0.13, n, 32)); D.rings = P0.rings.map((z, i) => { const y = [7.2, 4.2, 6.6, 3.9, 6.2][i] + G.rnd(-0.4, 0.4), m = new THREE.Mesh(hoop[0], G.mat('glow', { color: WAY, own: true })); m.position.set(zip.line(z), y + 1.5, z); m.scale.set(1.05, 0.62, 1); m.userData.noCast = true; m.name = 'hoop'; G.add(m); (D.lod = D.lod || []).push({ x: m.position.x, z, far: false, set(v) { m.geometry = hoop[v ? 1 : 0]; } }); return { m, y, z, k: 0 }; });
    G.on('raft', () => { if (R.on || R.done) return; R.on = true; G.snd.play('found', 2); G.big('UP AND DOWN!', 'Hot air goes up. Cold air goes down.', 1500); });
    G.on('hoop', ({ i, ok }) => { const q = D.rings[i]; q.hit = ok ? 1 : -1; if (ok) { R.n++; G.points(20, { x: q.m.position.x, y: q.y + 2.5, z: q.z }); G.snd.play('bell'); } });
    G.on('rp', ({ z, f }) => { if (!G.host && R.on) { R.z += (z - R.z) * 0.5; R.f += (f - R.f) * 0.5; } });

    // ---------- the race
    const Q = D.race; G.on('race', () => { if (Q.state !== 'wait') return; Q.state = 'count'; Q.t = 0; for (const w of WHO) { G.tell(w, null); G.freeze(w, true); G.look(w, { x: SIDE[w] * 6.5, z: 150, pitch: 0.26 }); } G.big('3', 'Help the other lane with your ray!', 600); G.after(0.65, () => G.big('2', '', 600)); G.after(1.3, () => G.big('1', '', 600)); G.after(1.95, () => { Q.state = 'run'; Q.t = 0; G.big('GO!', '', 700); G.snd.play('horn'); D.bars.forEach((m) => { m.solid.solid = false; m.visible = false; }); for (const w of WHO) { G.freeze(w, false); G.pose(w, 'sit'); Q.z[w] = 114.1; Q.x[w] = 0; Q.v[w] = 4; } }); });
    G.on('bump', ({ i }) => { const q = D.blocks[i]; q.hit = true; if (!q.open) { q.open = true; q.at = G.T; } G.act(q.w, 'ouch'); G.say(q.w, q.w === 'a' ? 'Ouch! Hot!' : 'Brrr! Ice!', 900); G.snd.play('bump'); });
    G.on('fin', ({ w }) => { if (Q.fin[w]) return; Q.fin[w] = true; G.pose(w, ''); if (!Q.first) { Q.first = w; G.points(30, G.P[w].pos); G.big(`${G.WHO[w].toUpperCase()} IS FIRST!`, '', 1200); G.sfx.cheer(); G.fx.confetti(V(G.P[w].pos.x, 2.5, G.P[w].pos.z), 0.9, 24); } if (Q.fin.a && Q.fin.b) { Q.state = 'over'; D.step = 4; D.pi = 3; for (const v of WHO) G.look(v, null); } });
    G.on('done', () => { D.over = true; G.points(300, V(0, 2, STOP[5])); if (!D.film || FASTRUN) G.big('CLOSED!', 'Hot and cold are together again', 1600); G.sfx.cheer(); for (const x of [-4, 0, 4]) G.fx.confetti(V(STOP[5] && x, 3, STOP[5] - 3), 1, 26); G.after(1.4, () => G.win()); });

    // ---------- the lost Bips, the bubbles, the arrows, the rays
    const B = D.bips = makeBips({ scene: G.root, W: G.W, low: G.E.low, material: D.kit ? (k) => FUTURE.material(k === 'matt' ? 'soft' : k, { vertexColors: true, own: 1, keep: 1 }) : null });
    D.lost = makeLost(G, { places: P0.bips, points: [40, 20], secs: 5, van: P0.van, K: D.K, when: () => !D.go && ![1, 2].includes(D.race.state === 'off' ? 0 : D.race.state === 'over' ? 0 : 1) && !D.talk.some((k) => k.state === 'ask') && !D.calm && G.T > (D.calmT || 0) + 6, bip: (i) => B.figure({ size: 2, color: [0xff8f33, 0x2f9bf0, 0xff78b4, 0x47c46a, 0x8f6bff][i], top: ['lamp', 'cap', 'propeller', 'phones', 'spoon'][i], act: 'wait' }) });
    if (D.lost.show && D.calm) D.lost.show(false); D.teach = teach2(G, D); D.alone = makeAlone(G, D);
    // mine = what his ray should do now (the teacher shows it once more after 20 s without anything new). Alone after 40 s the friend helps
    { const mine = D.mine = (w = G.active) => { const o = G.other(w), q = P2low(G, o); return D.step === 0 ? (D.pi === 0 && !D.grip[o] ? D.tg[w === 'a' ? 'gb' : 'ga'] : null) : D.step === 1 && !D.ready ? (w === 'a' ? ['wall0', 'wall1'].map((k) => D.tg[k]).find((t) => t.when()) : G.P.a.pos.z < 25 && D.tg.pool.until < G.T ? D.tg.pool : null) : D.step === 2 && !D.raft.on && !D.raft.done && q ? (D.tg[w === 'a' ? 'jet' : 'stairs'].until < G.T ? D.tg[w === 'a' ? 'jet' : 'stairs'] : null) : null; }, talk = () => D.talk.find((k) => k.state === 'ask');
      D.lazy = makeLazy(G, () => (D.go || D.over || D.raft.on || D.duel.on || ['count', 'run'].includes(D.race.state) ? null : [D.said.step, G.S.points, G.S.err, G.active, D.talk.map((k) => k.tries), D.g.map((g) => g.tries), D.hold.a, D.hold.b, Math.floor((D.most = Math.max(D.most || 0, G.P[G.active].pos.z)) / 6)].join()), [
        [20, () => { if (talk()) return G.say(G.active, 'Stand on what fits!', 2400); if (D.g.some((g) => g.state === 'ask' && !g.away)) return G.say(G.active, 'Run through the right door!', 2400); }],
        [40, () => { const k = talk(), t = mine(), p = G.P[G.active].pos; if (k) { const b = k.B[k.s].find((b) => b.on && !pairOk(k.q, k.reader, k.p, b.p)); if (b) G.emit('talk' + k.i, { k: 'help', d: b.j }); return; } if (tipGate(G, D.g)) return; const at = t && t.id + Math.floor(p.z / 6); if (t && D.helped !== at) { D.helped = at; G.emit('do', { id: t.id }); return; }   /* (the ray was no help: only the way is left, he is brought there) */ return D.step === 2 && p.y < 4.7 && p.z > 50 && p.z < 57.5 ? { x: SIDE[G.active] * 2, y: F1, z: 59 } : this.goal(G, G.active); }]]); }
    this.duel(G); D.beam = Object.fromEntries(WHO.map((w) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.09, 1, 10, 1, true).rotateX(PI / 2).translate(0, 0, 0.5), new THREE.MeshBasicMaterial({ color: w === 'a' ? 0xffa640 : 0x9fdcff, transparent: true, opacity: 0.75, depthWrite: false, blending: THREE.AdditiveBlending })); m.visible = false; m.userData.noCast = true; G.add(m); return [w, m]; }));
    D.guide = makeGuide(G, { area: () => 'c', links: {}, goal: (w) => this.goal(G, w) });
    D.ice = D.kit ? LOOK.lumps('ice') : new THREE.Mesh(new THREE.IcosahedronGeometry(0.62, 0), G.mat('jelly', { color: 0x9ccbff })); D.ice.position.set(-2.5, 1, s0); G.add(D.ice); D.fire = D.kit ? LOOK.lumps('fire') : new THREE.Mesh(new THREE.IcosahedronGeometry(0.5, 1), G.mat('glow', { color: 0xff5a1c, own: true })); D.fire.position.set(2.5, 1, s0); G.add(D.fire); if (!D.kit) { D.jetM = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.5, 1, 14).translate(0, 0.5, 0), G.mat('jelly', { color: 0x8fd0ff })); D.jetM.position.set(P0.jet.x, F1, P0.jet.z); G.add(D.jetM); D.steam = P0.steps.map((q) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.3, 4.6, 10).translate(0, 2.3, 0), new THREE.MeshBasicMaterial({ color: 0xffe0c8, transparent: true, opacity: 0.4, depthWrite: false })); m.position.set(q.x, 0, q.z); m.userData.noCast = true; G.add(m); return m; }); }
    if (D.kit) { LOOK.thingShade(D.K); D.K.done(); G.add(D.K.root); makeLife(G, D); D.film = makeFilms(G, D, SPACE); G.film(D.film.end); }
  },

  // the side contest: bubbles come up out of the closed zip, each ray pops them
  duel(G) {
    const D = G.data, N = 24, R = rng(1 + Math.floor(G.rnd(0, 1e6))), L = Array.from({ length: N }, (_, i) => ({ x: (R() - 0.5) * 12, y: 1 + 1.6 * R(), z: 24 + 11 * R(), t: i < 6 ? 0 : (i - 5) * 0.95, r: 0.42 + 0.14 * R(), pop: false, heat: 0 })), m = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), D.kit ? FUTURE.material('shell', { color: 0x4fe3d8 }) : G.mat('jelly', { color: 0xc9b8ff }), N), X = new THREE.Object3D(); m.frustumCulled = false; m.visible = false; m.userData.noCast = true; G.add(m); const at = G.root.children.length;
    const q = plainLight(G, () => G.duel({ ...P0.bell, name: 'POP THE BUBBLES', how: 'Hold your ray on a bubble!', look: [0, 40], secs: 20, start() { m.count = 0; m.visible = true; }, end() { m.visible = false; },
      update(d, dt) { const t = 20 - d.left; let n = 0; L.forEach((c, i) => { c.on = t > c.t && !c.pop; const k = c.on ? Math.min(1, (t - c.t) * 2.5) : 0; X.position.set(c.x, c.y + 0.25 * Math.sin(t * 1.4 + i), c.z); X.scale.setScalar(c.r * k + 1e-4); c.py = X.position.y; if (k) { X.updateMatrix(); m.setMatrixAt(n++, X.matrix); } }); m.count = n; m.instanceMatrix.needsUpdate = true;
        for (const w of WHO) { if (!D.on[w] || !G.mine(w)) continue; const p = G.P[w], fx = Math.sin(p.yaw), fz = Math.cos(p.yaw); let b = null, best = 1e9; L.forEach((c, i) => { if (!c.on) return; const dx = c.x - p.pos.x, dz = c.z - p.pos.z, l = Math.hypot(dx, dz) || 1, dot = (dx * fx + dz * fz) / l; if (l > 9 || dot < 0.55) return; const s = l + (1 - dot) * 8; if (s < best) { best = s; b = i; } }); if (b == null) continue; const c = L[b]; D.aim[w] = { x: c.x, y: c.py, z: c.z, free: true }; if (c.by !== w) { c.by = w; c.heat = 0; } c.heat += dt; if (c.heat > 0.3) { c.heat = -9; d.touch('u' + b, w, 'pop', { i: b }); } } } }));
    q.got.pop = ({ i, w }) => { const c = L[i]; if (c.pop) return; c.pop = true; G.snd.play('bubble', 3); G.fx.confetti(V(c.x, c.y, c.z), 0.5, 8); q.add(w); }; D.duel = q; D.bell = G.root.children[at]; if (D.bell && D.kit) LOOK.newBell(D.bell, G.shade); if (D.bell) D.bell.visible = false; D.bubbles = L; },

  start(G) { if (G.FIG.a.gadget) { G.FIG.a.gadget('sun'); G.FIG.b.gadget('frost'); } G.speed('a', FAST); G.speed('b', FAST); if (G.data.film && !G.S.fresh) G.data.film.first(); G.data.teach.start(); },
  power(G, w, on) { const D = G.data; if (on && G.mine(w) && !D.hold[w] && this.take(G, w)) return; if (on) { D.shine[w] = G.T + 1; D.off[w] = false; } else if (G.T < D.shine[w] && this.kind(D)) { D.off[w] = true; return; }   /* (one tap = the ray shines for a second: long enough to help) */ D.on[w] = on; if (!D.hold[w]) G.pose(w, on ? 'hold' : D.race.state === 'run' && !D.race.fin[w] ? 'sit' : ''); if (on) G.sfx.click(); },
  kind(D) { return !D.raft.on && D.race.state !== 'run' && !D.duel.on; },
  grab(G, w) { return this.take(G, w); },
  // his hand at the handle or the cord
  take(G, w) { const D = G.data, r = D.ring(w), p = G.P[w].pos; if (!r || D.go || Math.hypot(p.x - r.x, p.z - r.z) > 1.7 || Math.abs(p.y - r.y) > 1.5) return false; if (!D.ready) { if (D.pi === 0 && !D.grip[w]) { G.say(w, w === 'a' ? 'Ouch! It is too hot!' : 'Brrr! It is too cold!', 1500); return true; } return false; } G.emit('hold', { w, on: !D.hold[w] }); return true; },
  fell() {},

  update(G, dt) {
    const D = G.data, T = G.T, P = G.P, zip = D.zip, Q = D.race, R = D.raft; for (const w of WHO) if (D.off[w] && T >= D.shine[w]) { D.off[w] = false; this.power(G, w, false); }
    // the first visit: calm until he has crossed the lava; then the clock goes, the small ones and the Bips come
    if (D.calm) { G.S.left += dt; if (D.step > 1 || (P.a.pos.z > 25 && D.walls[0].gone) || T > 180) { D.calm = false; D.calmT = T; if (D.lost.show) D.lost.show(true); } } else if (D.lost.off && D.lost.show) D.lost.show(true);
    D.alone(); D.lazy();
    for (const w of WHO) { const p = P[w]; if (!G.mine(w)) continue;
      // hover: JUMP held in the air (a stand-in until the engine does it)
      if (G.MOVE.hover == null) { if (p.ground) D.hov[w] = HOVER; else if (p.press.jump && p.vel.y < 0 && D.hov[w] > 0 && !p.pull) { D.hov[w] -= dt; p.vel.y = Math.max(p.vel.y, -0.25); } }
      // the slider is no cave: his round lips push softly
      if (!D.go && !D.hold[w] && Q.state !== 'run' && !p.out && !p.pull && p.pos.y < 1.9) { const s = D.slider.position, ex = (p.pos.x - s.x) / 2.3, ez = (p.pos.z - s.z) / 3.05, e = Math.hypot(ex, ez); if (e < 1 && e > 0.01) { p.pos.x = s.x + ex / e * 2.3; p.pos.z = s.z + ez / e * 3.05; } }
      if (p.pos.y < 0.5 && p.pos.z > 48.4 && p.pos.z < 113 && !p.out) G.back(w); }   // (down there is no way back up)

    // ---------- the rays: each one looks for what it can help with; it is a kind ray, it finds things by itself when they are roughly before him
    for (const w of WHO) { const p = P[w]; if (!(D.duel.on && D.duel.run)) D.aim[w] = null; if (!D.on[w] || p.out || D.hold[w] || D.duel.on) continue; const fx = Math.sin(p.yaw), fz = Math.cos(p.yaw), run = Q.state === 'run'; let best = 1e9, b = null;
      for (const t of D.T) { if (t.w !== w || !t.when() || (t.last && t.until - T > t.last - 2)) continue; const dx = t.x - p.pos.x, dz = t.z - p.pos.z, d = Math.hypot(dx, dz) || 1, dot = (dx * fx + dz * fz) / d; if (d - t.r > t.far || Math.abs(t.y - p.pos.y) > 5 || (!run && dot < -0.15)) continue; const s = d + (1 - dot) * 9; if (s < best) { best = s; b = t; } }
      if (!D.calm) for (const t of D.T) if (t.w === w && t !== b && !t.last) t.k = Math.max(0, t.k - dt * 0.6);
      if (!b) continue; D.aim[w] = b; b.k = Math.min(1, b.k + dt / b.secs); if (!run && G.mine(w) && Math.hypot(p.want.x, p.want.z) < 0.1) { let e = Math.atan2(b.x - p.pos.x, b.z - p.pos.z) - p.yaw; while (e > PI) e -= 2 * PI; while (e < -PI) e += 2 * PI; p.yaw += cl(e, -5 * dt, 5 * dt); } if (b.k >= 1 && G.mine(w) && T - b.sent > 1) { b.sent = T; G.emit('do', { id: b.id }); } }
    if (R.on) { D.aim.a = D.on.a ? { x: R.x, y: R.y + 1, z: R.z, free: true } : null; D.aim.b = D.on.b ? { x: R.x, y: R.y + 1, z: R.z, free: true } : null; if (G.mode === 'solo') { const o = G.other(G.active); D.on[o] = !D.on[G.active]; D.puffing = true; } } else if (D.puffing) { D.puffing = false; D.on.a = D.on.b = false; G.pose('a', ''); G.pose('b', ''); }

    // ---------- lava, the geyser under {b}, the stairs of ice
    const cold = D.tg.pool.until > T, jet = D.tg.jet.until > T, st = D.tg.stairs, up = st.until > T; D.steps.forEach((m, i) => { const on = up && T > (st.from || 0) + i * 0.16; if (m.solid.solid !== on) m.solid.solid = on; m.visible = on; });
    for (const w of WHO) { const p = P[w]; if (!G.mine(w)) continue; const q = P0.pool, e = Math.abs((p.pos.x - q.x) / q.rx) ** 2.6 + Math.abs((p.pos.z - q.z) / q.rz) ** 2.6; if (!cold && e < 1 && p.pos.y < 0.12 && p.vel.y <= 0 && !p.out && !p.pull && T - (p.hotT || -9) > 0.7) { p.hotT = T; G.emit('ouch', { w, z: p.pos.z }); }
      const j = P0.jet, inn = jet && !p.out && Math.hypot(p.pos.x - j.x, p.pos.z - j.z) < j.r + 0.15 && p.pos.y > F1 - 0.4 && p.pos.y < F2 + 1.6; if (!R.on) p.lift = inn ? 2.6 + cl((F2 + 0.9 - p.pos.y) * 2.5, -2, 3.8) : 0; }

    // ---------- the cords: both hold, he comes
    if (D.pi === 3 && D.step === 4 && !D.ready && !D.go && !D.over && D.g[1].open) D.ready = true;
    const r = D.ready && !D.go; for (const w of WHO) if (D.hold[w] && G.mine(w) && r) { const q = D.ring(w); if (Math.hypot(P[w].pos.x - q.x, P[w].pos.z - q.z) > 2) G.emit('hold', { w, on: false }); else { P[w].yaw += 0; } }
    if (r && D.hold.a && D.hold.b) { D.hk = Math.min(1, D.hk + dt / 0.9); if (D.hk >= 1 && G.host && T - (D.zs || -9) > 1) { D.zs = T; G.emit('zip', { i: D.pi }); } } else D.hk = Math.max(0, D.hk - dt * 2);
    if (D.go) { const g = D.go; g.t += dt; const u = Math.min(1, g.t / g.secs); this.run(D, g.p0 + (g.p1 - g.p0) * (g.grip ? sm(u) * 0.6 + u * 0.4 : sm(u))); const s = D.slider.position;
      if (g.grip) for (const w of WHO) if (G.mine(w) && u < 1) { G.pull(w, { x: s.x + SIDE[w] * 3.05, y: 0.03, z: s.z + P0.grip.z }, { speed: 14 }); P[w].yaw = 0; }
      if (g.cord != null) for (const w of WHO) G.look(w, { x: s.x, z: s.z - 1, pitch: g.i === 2 ? 0.42 : 0.3 });
      if (u >= 1) { D.go = null; for (const w of WHO) { G.look(w, null); G.freeze(w, false); G.pose(w, ''); } G.points(50, { x: s.x, y: 3, z: s.z }); G.snd.play('win'); if (D.life) D.life.cheer(); D.pi = g.i + 1; D.step = Math.max(D.step, g.i + 1); if (g.i === 2) Q.state = 'wait'; if (g.i === 3 && G.host) G.emit('done', {}); } }

    for (const k of D.talk) k.tick(dt);

    // ---------- the raft
    if (!R.on && !R.done && G.host && WHO.every((w) => P[w].ground && P[w].on === D.raftM.solid)) { R.wait += dt; if (R.wait > 0.5 && T - R.sent > 1) { R.sent = T; G.emit('raft', {}); } } else if (!R.on) R.wait = 0;
    if (R.on) { const q = P0.raft, tv = (G.mode === 'solo' ? (G.active === 'a' ? (D.on.a ? 1 : -0.85) : D.on.b ? -1 : 0.85) : (D.on.a ? 1 : 0) - (D.on.b ? 1 : 0)) * 2.7;   /* (alone with one button: the friend does the other half) */  R.vf += (tv - R.vf) * Math.min(1, dt * 3.2); R.f = cl(R.f + R.vf * dt, q.low, q.high); const z = R.z; R.z = Math.min(q.z1, R.z + q.v * dt * (0.35 + 0.65 * Math.min(sm((R.z - q.z0) / 2 + 0.1), 1)) * (0.4 + 0.6 * sm((q.z1 - R.z) / 3))); if (q.z1 - R.z < 0.02) R.z = q.z1;
      const e = sm((R.z - q.z0) / 2.5) * sm((q.z1 - R.z) / 5); R.y = F2 + (R.f - F2) * e; R.x = zip.line(R.z); for (const w of WHO) if (G.mine(w)) P[w].safe.set(R.x + SIDE[w] * 1.4, R.y + 0.1, R.z);
      if (G.host) { D.rings.forEach((h, i) => { if (z < h.z && R.z >= h.z) G.emit('hoop', { i, ok: Math.abs(R.y - h.y) < 1.15 }); }); if (G.mode === 'room' && T - (R.rp || 0) > 0.6) { R.rp = T; G.emit('rp', { z: Math.round(R.z * 100) / 100, f: Math.round(R.f * 100) / 100 }); } }
      if (R.z >= q.z1) { R.on = false; R.done = true; R.y = F2; G.snd.play('drop'); } }

    // ---------- the race: his own device moves him, the slider runs a little ahead between the two
    if (Q.state === 'wait' && G.host && WHO.every((w) => P[w].ground && P[w].pos.z > 111 && P[w].pos.y > 4.8 && Math.abs(P[w].pos.x - SIDE[w] * 7.5) < 2.3) && T - (Q.sent || -9) > 1) { Q.sent = T; G.emit('race', {}); }
    if (Q.state === 'run' || Q.state === 'over') { Q.t += dt; for (const w of WHO) { const p = P[w]; if (Q.fin[w]) { Q.z[w] = P0.lane.z1 + 1; continue; } if (!G.mine(w)) { Q.z[w] = p.pos.z; continue; } const o = Q.z[G.other(w)], far = Q.fin[G.other(w)] ? 0 : o - Q.z[w]; Q.v[w] += (8.2 + cl(far * 0.25, 0, 1.2) - Q.v[w]) * Math.min(1, dt * (Q.v[w] > 8.6 ? 0.9 : 2.2)); const z0 = Q.z[w]; Q.z[w] += Q.v[w] * dt; Q.x[w] = cl(Q.x[w] + p.want.x * dt * 6, -1.55, 1.55);
        D.blocks.forEach((b, i) => { if (b.w === w && !b.open && !b.hit && Q.z[w] > b.z - 1) { b.hit = true; Q.v[w] = 2.4; G.emit('bump', { i }); } }); P0.boost.forEach((bz, i) => { const x = P0.boostX[i]; if (z0 < bz && Q.z[w] >= bz && Math.abs(Q.x[w] - x) < 0.95) { Q.v[w] = Math.min(13, Q.v[w] + 3.6); G.snd.play('whistle', 4); } });
        const z = Math.min(Q.z[w], P0.lane.z1); G.pull(w, { x: SIDE[w] * P0.lane.x + Q.x[w], y: laneY(z) + 0.02 + LOOK.bowl(Q.x[w]), z }, { speed: 60 }); p.yaw = 0; if (Q.z[w] >= P0.lane.z1) { p.pull = null; p.vel.z = 4.5; Q.z[w] = P0.lane.z1 + 1; if (!(Q.told || (Q.told = {}))[w]) { Q.told[w] = 1; G.emit('fin', { w }); } } }
      const goal = Math.min(STOP[4], Q.state === 'over' ? STOP[4] : (Q.z.a + Q.z.b) / 2 + 3.4) - Z0; if (zip.p < goal - 0.005) this.run(D, zip.p + Math.min(goal - zip.p, (Q.state === 'over' ? 9 : 13) * dt)); }

    D.lost.tick(dt); this.words(G);
  },
  run(D, p) { D.zip.set(p); D.sit(); D.shut(); },

  // one line for each of them: what to do now
  words(G) {
    const D = G.data, Q = D.race, R = D.raft, far = (w) => G.P[w].pos.z, solo = G.mode === 'solo', low = (w) => G.P[w].pos.y < 4.7 && far(w) < 57.5, key = D.go ? 'go' : D.over ? 'over' : D.step + '|' + D.pi + '|' + (D.ready ? 1 : 0) + (D.grip.a ? 1 : 0) + (D.grip.b ? 1 : 0) + (D.tg.wall0.when() ? 1 : 0) + (D.tg.wall1.when() ? 1 : 0) + D.talk.map((k) => k.state[0]).join('') + (D.g[0].open ? 1 : 0) + (R.on ? 1 : R.done ? 2 : 0) + Q.state[0] + (D.step === 2 && low('a') ? 1 : 0) + (D.step === 2 && low('b') ? 1 : 0) + (D.step === 1 && far('a') > 25 ? 1 : 0) + (solo ? G.active + (D.teach.on ? 1 : 0) + ['pool', 'jet', 'stairs'].map((k) => (D.tg[k].until > G.T ? 1 : 0)).join('') : ''); if (key === D.said.step) return; D.said.step = key; const say = (a, b, tag = '') => { if (G.mode === 'solo') { const w = G.active, o = G.other(w), mine = w === 'a' ? a : b, his = w === 'a' ? b : a; G.tell(w, mine || (his && !D.teach.on ? `<b>{${o}}</b> helps you!` : null), { tag: mine ? tag : '' }); G.tell(o, his, { tag }); return; } G.tell('a', a, { tag }); G.tell('b', b, { tag }); };
    if (D.go || D.over || Q.state === 'count' || Q.state === 'run') return say(null, null); if (D.talk.some((k) => k.state === 'ask')) return say(null, null);
    if (D.ready) return say('Take the handle! {grab}', 'Take the handle! {grab}', 'BOTH TOGETHER');
    if (D.step === 0) return say(D.grip.b ? null : "{b}'s handle is too cold. <b>Melt the ice!</b> {power}", D.grip.a ? null : "{a}'s handle is too hot. <b>Make it cold!</b> {power}", 'HOLD THE RAY');
    if (D.step === 1) return say(D.tg.wall0.when() || D.tg.wall1.when() ? "<b>Melt the ice</b> on {b}'s side! {power}" : solo && far('a') < 25 && D.tg.pool.until > G.T ? 'Run over the <b>ice</b>!' : null, far('a') > 25 || (solo && D.tg.pool.until > G.T) ? null : "<b>Freeze the lava</b> on {a}'s side! {power}", 'HELP ACROSS THE ZIP');
    if (D.step === 2 && !R.on && !R.done && (low('a') || low('b'))) { const on = (k) => solo && D.tg[k].until > G.T; return say(low('b') && !on('jet') ? '<b>Heat the water</b> under {b}! {power}' : low('a') && on('stairs') ? 'Jump up the <b>ice</b>!' : null, low('a') && !on('stairs') ? '<b>Freeze the steam</b> for {a}! {power}' : low('b') && on('jet') ? 'Swim up the <b>water</b>!' : null, solo ? '' : 'HELP ACROSS THE ZIP'); } if (D.step === 2 && !D.g[0].open) return say(null, null);
    if (D.step === 2 && !R.done) return R.on ? solo ? say('Hold: <b>up</b>! {power} Let go: <b>down</b>!', 'Hold: <b>down</b>! {power} Let go: <b>up</b>!', 'FLY THROUGH THE RINGS') : say('Hot air goes <b>up</b>. Hold the ray! {power}', 'Cold air goes <b>down</b>. Hold the ray! {power}', 'FLY THROUGH THE RINGS') : say('Go on the raft!', 'Go on the raft!', 'BOTH TOGETHER');
    if (D.step === 3) return say('Go to the start!', 'Go to the start!', 'THE RACE'); return say(null, null);
  },
  // where the arrows show him the way
  goal(G, w) { const D = G.data; if (D.teach.on) return null; const s = SIDE[w], p = G.P[w].pos, to = (x, z, stop = 0.8) => ({ x, z, in: 'c', stop }); if (D.go || ['count', 'run'].includes(D.race.state) || D.raft.on || D.talk.some((k) => k.state === 'ask')) return null; if (D.ready) { const r = D.ring(w); return to(r.x, r.z, 0.7); }
    if (D.step === 0) return to(s * 3.4, 0.6); if (D.step === 1) return p.z < 13 ? to(s * 8.5, 14.6, 0.3) : p.z < 25 && (w === 'a' ? D.tg.pool.until > G.T : !D.tg['wall' + (p.z < 18 ? 0 : 1)].when()) ? to(s * 8.5, 26.4) : p.z > 25 ? to(s * 9.2, 27.6, 1.4) : null;
    if (D.step === 2) { if (p.z < 38) return to(s * 7.5, 40, 0.2); if (p.z < 50) return to(s * 8.5, 50.2, 0.4); if (p.y < 4.7 && p.z < 57.5) return null; if (p.z > 54.6 && !D.g[0].open) return to(s * 2, 59, 1); if (D.g[0].open && !D.raft.done) return to(0, 66.5, 0.2); if (D.raft.done) return p.z < 102 ? to(s * 7, 103, 0.3) : to((p.x > 0 ? 1 : -1) * 9.2, 107.6, 1.4); return null; }
    if (D.step === 3) return p.x * s < 3 ? to(s * 7, 102.8, 0.2) : to(s * 7.5, 113, 0.2); if (D.step === 4 && !D.g[1].open) return to(s * 2, P0.gates[1].z - 3, 1); return null; },

  draw(G, rdt) {
    const D = G.data, T = G.T, R = D.raft; if (!D.zip) return; D.t = (D.t || 0) + rdt;
    if (D.bell) D.bell.visible = D.step >= 2 && !D.calm && !D.duel.done && G.mode !== 'solo' && G.playing;
    for (const w of WHO) { const a = D.aim[w], m = D.beam[w], p = G.P[w]; G.FIG[w].aim = a || null; m.visible = !!a && D.on[w]; if (m.visible) { const f = V(p.pos.x + Math.sin(p.yaw) * 0.5, p.pos.y + 1, p.pos.z + Math.cos(p.yaw) * 0.5), t = V(a.x, a.y, a.z); if (G.FIG[w].tip) G.FIG[w].tip(f, V()); m.position.copy(f); m.lookAt(t); m.scale.set(1 + 0.15 * Math.sin(D.t * 30), 1, Math.max(0.1, f.distanceTo(t))); } }
    // the grey stand-ins
    const cold = D.tg.pool.until - T; if (D.pool.hot) { D.pool.hot.visible = cold <= 0; D.pool.cold.visible = cold > 0; D.pool.cold.position.x = P0.pool.x + (cold < 2 && cold > 0 ? 0.05 * Math.sin(D.t * 40) : 0); }
    if (D.pool.hotH) { const on = cold > 0; if (D.pool.is !== on) { D.pool.is = on; D.pool.hotH.show(!on); D.pool.coldH.show(on); D.pool.floor.solid = on; } if (on) D.pool.coldH.move(P0.pool.x - 0.15 + (cold < 2 ? 0.05 * Math.sin(D.t * 40) : 0), 0.01, P0.pool.z); }
    D.walls.forEach((q, i) => { const k = q.gone ? 1 : 0.35 * D.tg['wall' + i].k; const k0 = q.k; q.k += (k - q.k) * (1 - Math.exp((q.C.length ? -3.4 : -7) * rdt)); if (Math.abs(q.k - k0) > 1e-4) for (const c of q.C) c.h.move(c.x, -3.6 * q.k * (c.big ? 1 : 0.6), c.z, c.a); q.m.scale.y = Math.max(0.001, 1 - q.k); q.m.visible = q.k < 0.97; });
    D.blocks.forEach((q, i) => { const k0 = q.k; q.k += ((q.open ? 1 : 0.4 * D.tg['block' + i].k) - q.k) * (1 - Math.exp(-10 * rdt)); q.m.scale.y = Math.max(0.001, 1 - q.k); q.m.visible = q.k < 0.97; if (Math.abs(q.k - k0) > 1e-4) for (const c of q.C) c.h.move(c.x, c.y - 2.9 * q.k, c.z, c.a); });
    if (D.raftK) for (const q of D.raftK) q.h.move(R.x + q.dx, R.y, R.z + q.dz);
    if (D.race.state !== 'off' && D.race.state !== 'over') D.boost.set(D.t);
    if (D.gey) { const E = D.gey, j = D.tg.jet.until - T, st = D.tg.stairs.until - T, hot = j > 0, up = st > 0, ex = (a, b, v) => a + (b - a) * (1 - Math.exp(-v * rdt)); E.cold.visible = !hot; E.hot.visible = hot; E.jk = ex(E.jk ?? 0, hot ? 0.56 + 0.03 * Math.sin(D.t * 13) : 0, hot ? 5 : 9); E.hotJ.scale.set(1 + 0.05 * Math.sin(D.t * 17), Math.max(0.02, E.jk), 1 + 0.05 * Math.cos(D.t * 15)); E.coldJ.scale.y = 0.3 - 0.12 * D.tg.jet.k; E.a.visible = !up; E.b.visible = up; E.ak = ex(E.ak ?? 0.7, 0.62 + 0.1 * Math.sin(D.t * 3.1) + 0.03 * Math.sin(D.t * 17) - 0.3 * D.tg.stairs.k, 6); E.aJ.scale.y = Math.max(0.02, E.ak); E.bJ.scale.y = 0.02; }
    for (const k of D.talk) for (const v of WHO) for (const b of k.B[v]) if (b.cap) { const on = WHO.some((w) => b.at && b.at[w]); b.k3 += ((on ? 1 : 0) - b.k3) * (1 - Math.exp(-14 * rdt)); b.cap.position.y = -0.13 * b.k3; }
    D.rings.forEach((q) => { const u = q.m.material.userData.U; if (q.hit) q.k = Math.min(1, q.k + rdt * 2.4); if (q.hit === 1) { q.m.scale.set(1.05 + 0.4 * q.k, 0.62 + 0.24 * q.k, 1); u.uSelf.value = 1.5 + 2 * (1 - q.k); } q.m.visible = !q.no && (q.k < 1 || q.hit === -1); if (q.hit === -1) u.uSelf.value = 0.4; });
    for (let i = 0; i < 2; i++) for (const c of D.cords[i]) c.r.scale.setScalar(D.ready && D.pi === i + 1 ? 1 + 0.12 * Math.sin(D.t * 5) : 1);
    if (D.jetM) { const j = D.tg.jet.until - T; D.jetM.scale.y += ((j > 0 ? 3.1 : 0.5 + 0.3 * D.tg.jet.k) - D.jetM.scale.y) * (1 - Math.exp(-4 * rdt)); const up = D.tg.stairs.until > T; D.steam.forEach((m) => { m.visible = !up; m.scale.x = m.scale.z = 1 + 0.12 * Math.sin(D.t * 9 + m.position.z * 3); }); }
    if (D.ice) { D.iceK = (D.iceK ?? 1) + ((D.grip.b ? 0 : 1 - 0.4 * D.tg.gb.k) - (D.iceK ?? 1)) * (1 - Math.exp(-7 * rdt)); D.ice.scale.setScalar(Math.max(0.001, 1.7 * D.iceK));   /* (big: from the start one sees what to melt) */ D.ice.visible = D.iceK > 0.03; D.fireK = (D.fireK ?? 1) + ((D.grip.a ? 0 : 1 - 0.5 * D.tg.ga.k) - (D.fireK ?? 1)) * (1 - Math.exp(-7 * rdt)); D.fire.scale.setScalar(Math.max(0.001, 1.5 * D.fireK * (1 + 0.05 * Math.sin(D.t * 11)))); D.fire.visible = D.fireK > 0.03; }
    // the slider: he looks at the nearer one of them, opens his mouth when he runs
    const L = D.sl, run = !!D.go || D.race.state === 'run', s = D.slider.position; const near = WHO.reduce((m, w) => Math.min(m, Math.abs(G.P[w].pos.y) < 1 && !D.hold[w] ? Math.hypot((G.P[w].pos.x - s.x) / 2.3, (G.P[w].pos.z - s.z) / 3.05) : 9), 9);
    // (touched: it tickles, he laughs with half-closed eyes)
    if (near < 1.06 && !run) { if (!D.tick) { D.tick = 1; D.lol = 0.9; G.snd.play('boing'); G.snd.play('bubble'); } } else if (near > 1.4) D.tick = 0; D.lol = Math.max(0, (D.lol || 0) - rdt); D.wink = (D.wink ?? 2) - rdt; if (D.wink < -0.16) D.wink = 1.6 + Math.random() * 3; const shut = D.wink < 0 ? Math.sin(-D.wink / 0.16 * PI) : 0, lol = Math.min(1, D.lol / 0.25), glad = Math.max(lol, D.over ? 1 : 0); for (const i of [1, 2]) { L['eye-' + i + '-upper'].rotation.x = run ? 0.12 : -0.8 * Math.max(shut, 0.35 * glad); L['eye-' + i + '-lower'].rotation.x = run ? -0.2 : 0.5 * Math.max(shut, 0.9 * glad); L['stalk-' + i].rotation.z = (i === 1 ? -1 : 1) * (0.05 * Math.sin(G.T * 2) + 0.12 * lol * Math.sin(G.T * 26)); }
    D.mouth = (D.mouth ?? 0.1) + ((run ? 0.3 : lol ? 0.22 + 0.1 * Math.sin(G.T * 26) : D.ready ? 0.16 : 0.08) - (D.mouth ?? 0.1)) * (1 - Math.exp(-(lol ? 24 : 6) * rdt)); L.body.rotation.x = D.mouth; L.ring.rotation.x = 0.5 * D.hk + (run ? 0.3 : 0); for (const [i, w] of [[1, 'a'], [2, 'b']]) { L['grip-' + i].position.x = SIDE[w] * (2.24 + 0.18 * (D.hold[w] && PULLS[D.pi] && PULLS[D.pi].grip ? 1 : 0)); const p = G.P[w].pos, yaw = cl(Math.atan2(p.x - s.x - SIDE[w] * 1.4, Math.max(0.5, s.z - 2 - p.z)) * -1, -0.5, 0.5); L['eye-' + i].rotation.y += (yaw - L['eye-' + i].rotation.y) * (1 - Math.exp(-5 * rdt)); }
    if (D.kit) { D.k0 && D.k0.tick(rdt); D.k1 && D.k1.tick(rdt); }
    if (D.life && !G.S.film) D.life.draw(rdt); if (D.film) D.film.tick(rdt);
    if ((D.lodT = (D.lodT || 0) - rdt) <= 0) { D.lodT = 0.3; this.far(G, D); }
    const cams = D.lens = window.TT.view().map((v) => v.cam); D.H.update(rdt, [], cams); if (D.K) D.K.update(rdt, [G.P.a.pos, G.P.b.pos], cams); LOOK.shade(D.H, D.zip, D.K);
    if (G.DAY && G.DAY.zip) { const m = S0(G); G.DAY.zip({ x: D.zip.line(m), z: m, soft: 1.8, k: D.dayK ?? 1 }); } if (!D.lost.off) D.lost.draw(rdt); D.teach.draw(rdt); D.bips.update(rdt, { t: G.T, people: [G.P.a, G.P.b], cams }); D.guide.draw(rdt);
  },
  // what is far away gets its light form or is left out (a word gate, a button, a cage: nobody can use them from there)
  far(G, D) { const P = WHO.map((w) => G.P[w].pos), near = (x, z) => Math.min(...P.map((p) => Math.hypot(p.x - x, p.z - z))); D.forms.sort(P); D.farP.sort(P); for (const q of D.lod || []) { const o = near(q.x, q.z) > 27 - (q.far ? 2 : 0); if (o !== q.far) q.set(q.far = o); } for (const q of D.railK || []) { const o = near(q.x, q.z) > 44 - (q.off ? 3 : 0); if (o !== q.off) { q.off = o; q.h.show(!o); } } if (!D.K) return; const v = D.v3 = D.v3 || V(); for (const t of D.K.things) { const g = t.g; g.getWorldPosition(v); const d = near(v.x, v.z), lim = g.name === 'gate' ? 95 : 38; if (g.userData.hid) { if (d < lim - 2) { g.visible = g.userData.hid === 2; g.userData.hid = 0; } } else if (d > lim) { g.userData.hid = g.visible ? 2 : 1; g.visible = false; } } for (const q of D.rings) q.no = near(0, q.z) > 60; const e = near(0, 53) < 24; if (D.geyC !== e) { D.geyC = e; for (const k of ['cold', 'hot', 'a', 'b']) D.gey[k].traverse((m) => { if (m.isMesh) { m.userData.sh = 1; m.castShadow = e; } }); } },
  end(G) { G.data.teach.stop(); for (const w of WHO) { G.pose(w, ''); G.look(w, null); G.freeze(w, false); G.P[w].lift = 0; G.FIG[w].aim = null; if (G.FIG[w].gadget) G.FIG[w].gadget(null); G.card(w, 'gate', null); } for (const w of WHO) G.data.beam[w].visible = false; },
};
