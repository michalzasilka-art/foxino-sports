// TINY TEAM · level 4, TOY TRAIN (Coder 3, 23 Dec 2026): the children's room at night. An old brass night train with lit windows brings four waggons home. Both ride on it all the time.
// Foxino sits on the boiler and sets the switches (stick left / right, or his button = the next way), Rob stands in the cab: stick ahead = faster, button = brake, grab = whistle.
// Words: before a fork one reads what the last waggon is full of (ANIMALS), the other one sees the pictures at the ways (a bird, a cat, a cow …). Only together they find the way. Without a way the train stops in front of the fork and waits.
//        A fork with tunnels asks a sentence of the packages, and there are two word gates on foot (at the start and at the stop halfway).
// The line is one function of z: x(z) = how far the way he took lies to the side, y(z) = the bridge. Where the train is = one formula of G.T, changed only by events of the host, so it is the same on both devices.
import * as THREE from '/penalty/lib/three.module.min.js';
import { makeProps, makeClay, cl, sm } from '../props.js?v=2';
import { floorMaterial, lantern, mushroom, string, material } from '../look.js?v=2';
import { THEMES, rng, listing, word, pic, sheetUrl, SHEET_COLS, SHEET_CELL, ready } from '../words.js?v=3';
import { drops } from '../things.js?v=4';
import { WHO } from '../ui.js?v=3';

const PI = Math.PI, V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), svg = (d) => `<svg viewBox="0 0 24 24"><path d="${d}" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const SPEED = { slow: 4.4, run: 6.8, fast: 9.6 }, WAG = 5.7, FIRST = 6.8, SEAT = { a: [0, 2.72, 0.7], b: [0, 1.72, -2.35] };
// the colour of every way, from left to right: 2 ways = the first and the last
const HUE = [0xb49aff, 0xffc46a, 0x6ff0d8], CSS = ['#6a4bd0', '#a8661a', '#157f78'], huesOf = (n) => (n === 2 ? [0, 2] : [0, 1, 2]);
// ---------- the line, piece by piece (metres along z; dx = how far to the side every way goes, left is +)
const FORKS = [], SHEEP = []; let Z = 72;
const fork = (kind, ways, R, mid, dx) => { const f = { i: FORKS.length, kind, ways, R, mid, z0: Z, z1: Z + 2 * R + mid, dx: ways === 2 ? [dx, -dx] : [dx, 0, -dx], stop: Z + R + 19 }; FORKS.push(f); Z = f.z1; }, on = (n) => (Z += n), START = 40;
fork('sort', 2, 18, 24, 6.6); on(11); SHEEP.push(Z); on(11); fork('pick', 2, 12, 18, 3.8); on(12); fork('sort', 2, 18, 24, 6.6); on(20); fork('gap', 3, 20, 12, 9.4); on(20); const HALT = Z; on(38); const BR = Z; on(34);
fork('sort', 3, 25, 24, 12); on(12); SHEEP.push(Z); on(12); fork('sort', 3, 25, 24, 12); on(30); const END = Z, WALL = END + 26, HIGH = 3.3;
const bump = (f, z) => sm((z - f.z0) / f.R) * (1 - sm((z - f.z1 + f.R) / f.R)), wayX = (f, w, z) => f.dx[w] * bump(f, z), lineY = (z) => HIGH * sm((z - BR + 23) / 13) * (1 - sm((z - BR - 10) / 13));

// themes that are never asked against each other: pictures that could belong to both
const KIN = { food: 1, fruit: 1, drinks: 1, toys: 2, transport: 2, tools: 3, school: 3 };
function sorting(R, ways, used) { const all = R.shuffle(Object.keys(THEMES)), t = all.find((k) => !used.includes(k)), L = [t]; for (const k of all) if (L.length < ways && !L.some((q) => q === k || (KIN[q] && KIN[q] === KIN[k]))) L.push(k); const W = R.shuffle(L).map((k) => ({ theme: k, words: R.some(THEMES[k], 3) })); return { theme: t, ways: W, right: W.findIndex((w) => w.theme === t) }; }

export default {
  id: 'l4', name: 'TOY TRAIN', room: 'kids', time: 330, stars: [520, 780, 1060], how: 'Foxino sets the switch, Rob drives. Talk: which way must the waggon go?',
  area: { x: -26, z: -26, w: 52, d: WALL + 30 }, light: { moon: [-0.4, 0.34, -0.85], dip: 0.1 },
  powers: { a: { id: 'switch', name: 'SWITCH', icon: svg('M12 21v-7M12 14c0-4-6-3-6-9M12 14c0-4 6-3 6-9M3 8l3-4 3 4M15 8l3-4 3 4') }, b: { id: 'brake', name: 'BRAKE', icon: svg('M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM8 8.500l7 7M4 3L2 6M20 3l2 3') } },
  at: { a: { x: 1.2, z: -3 }, b: { x: -1.2, z: -3 }, yaw: 0 },
  load: () => ready(),

  build(G) {
    const D = G.data, K = D.K = makeProps(G); G.deep = -6; D.press = { a: false, b: false }; D.used = []; D.n = 4; D.where = { START, HALT, BR, END };
    D.f = FORKS.map((f) => ({ ...f, way: f.kind === 'pick' ? (G.rnd(0, 1) < 0.5 ? 0 : 1) : null, took: null, state: 'idle', shut: [false, false, false], tries: 0, q: null, r: f.i % 2 ? 'b' : 'a' })); D.f.forEach((f) => { if (f.kind === 'pick') f.gold = 1 - f.way; });
    rooms(G, D, K); line(G, D, K); train(G, D, K); signs(G, D, K); halfway(G, D, K);
    D.sheep = SHEEP.map((z, i) => { const m = G.add(sheep()); G.shade(m, [{ t: 'cyl', r: 1.4, h: 1.6, x: 0, y: 0, z: 0 }]); m.position.set(0, 0.1, z); m.rotation.y = i ? 2.2 : -1.1; K.far(m, 90); return { z, m, gone: false, t: 0, side: i ? -1 : 1, glow: K.mag.glow({ x: 0, y: 3, z, size: 2.6, color: 0xb8a4ff, k: 0.7 }) }; });
    { const f = D.f.find((q) => q.kind === 'pick'), L = []; for (let i = 0; i < 6; i++) { const z = f.z0 + f.R - 2 + i * 3.6; L.push([wayX(f, f.gold, z), 3.5, z]); } for (let i = 0; i < 5; i++) { const z = BR - 15 + i * 2.4; L.push([0, lineY(z) + 3.5, z]); } for (let i = 0; i < 5; i++) L.push([0, 3.5, D.f[4].z1 + 26 + i * 2.6]); D.gold = drops(G, L, { r: 1.7, size: 1.5, see: 80 }); }

    // where the train is: z0, how fast (v0) at t0, and what it does since then: go (to the speed V), stop (at the place `to`), back (glides to `to`)
    const F = D.F = { mode: 'stop', z0: START, to: START, v0: 0, V: 0, K: 1.4, t0: 0, secs: 1, z(t) { const u = Math.max(0, t - F.t0), d = F.to - F.z0; if (F.mode === 'go') return F.z0 + F.V * u + (F.v0 - F.V) * (1 - Math.exp(-F.K * u)) / F.K; if (F.mode === 'back') return F.z0 + d * sm(u / F.secs); return d < 0.02 ? F.to : F.to - d * Math.exp(-F.v0 / d * u); }, v(t) { return (F.z(t + 0.02) - F.z(t - 0.02)) / 0.04; } };
    D.ride = null; D.k = 0; D.sent = {}; D.bridge = 0; D.down = false;

    // ----- what happens, on both devices in the same order
    G.on('board', ({ t }) => { if (D.ride) return; D.ride = { t, off: false }; for (const m of D.body) G.free(m); D.body = []; for (const w of ['a', 'b']) { const s = seat(D, w, V3()); G.speed(w, 0); G.pose(w, 'sit'); G.pull(w, s, { speed: 6 }); } G.tell('a', null); G.tell('b', null); });
    G.on('off', () => { const r = D.ride; if (!r || r.off) return; r.off = true; Object.assign(G.view, { dist: 10.4, pitch: 0.32, high: 1.6 }); for (const w of ['a', 'b']) { G.hot(w, 'power', false); } K.snd('whistle'); if (!D.once) { D.once = true; G.say('a', 'LEFT or RIGHT: you set the switch!', 2600); G.say('b', 'UP: faster. BRAKE. GRAB: whistle!', 2600); } });
    G.on('go', ({ z, v, V, t }) => { if (F.mode === 'stop' && F.v0 > 1 && V > 0) K.snd('couple'); Object.assign(F, { mode: 'go', z0: z, v0: v, V, K: V ? 1.1 : 1.9, t0: t }); });
    G.on('stop', ({ z, v, to, t }) => { Object.assign(F, { mode: 'stop', z0: z, v0: Math.max(v, (to - z) / 1.4), to, t0: t }); if (v > 3) K.snd('brake'); });
    G.on('ask', ({ i, q }) => { const f = D.f[i]; if (f.state !== 'idle') return; f.state = 'ask'; f.q = q; if (q.r) f.r = q.r; if (f.kind === 'sort') D.used.push(q.theme); D.sign.ask(f); cards(G, D, f); G.quiet = true; K.snd('piece', 2); });
    G.on('way', ({ i, w }) => { const f = D.f[i]; if (f.took != null || f.way === w) return; f.way = w; K.snd('switch'); G.act('a', 'use'); D.rune(f); });
    G.on('pass', ({ i, w }) => { const f = D.f[i]; if (f.took == null) { f.took = f.way = w; D.rune(f); } });
    G.on('wrong', ({ i, w, z, t }) => { const f = D.f[i]; if (f.state !== 'ask') return; f.shut[w] = true; f.tries++; Object.assign(F, { mode: 'back', z0: z, to: f.z0 - 9, t0: t, secs: 2.6 }); D.k0 = null; K.snd('no'); K.snd('brake'); D.sign.shut(f, w); G.lose(5, { x: wayX(f, w, z), y: 3, z }); if (f.kind === 'gap') { if (f.tries === 1) G._answer(f.q, false, f.r); G.say('ab', `No, not "${f.q.words[w].text}".`, 2000); } else G.say('ab', `No! That way is for ${f.q.ways[w].theme.toUpperCase()}.`, 2400); G.after(2.7, () => { f.took = f.way = null; D.rune(f); cards(G, D, f); }); });
    G.on('right', ({ i }) => { const f = D.f[i], z = f.z0 + f.R; if (f.state !== 'ask') return; f.state = f.kind === 'gap' ? 'done' : 'load'; const w = f.took, at = { x: f.dx[w], y: 4, z: z + 6 }; G.points(f.tries ? 40 : 100, at); K.snd('found'); cards(G, D, null); G.quiet = false; D.sign.done(f); G.fx.confetti(V3(at.x, 5, z + 8), 0.8, 18);
      if (f.kind === 'gap') { G._answer(f.q, true, f.r); G.say('ab', `${f.q.right || f.q.words[w].text}!`, 1500); } else G.say('ab', 'YES! This way!', 1300); });
    G.on('unload', ({ i }) => { const f = D.f[i]; if (f.state !== 'load') return; f.state = 'home'; f.home = G.T; const W = f.q.ways[f.took]; G.big(`${W.theme.toUpperCase()}!`, cap(listing(W.words.map((n) => word(n).a))), 2400); K.snd('couple'); K.snd('bell'); D.fly(f); });
    G.on('leave', ({ i }) => { const f = D.f[i]; if (f.state !== 'home') return; f.state = 'done'; D.n--; const m = D.wag[D.n]; m.userData.left = true; D.sign.off(); G.say('ab', D.n ? `${D.n} waggon${D.n > 1 ? 's' : ''} to go!` : 'All waggons are home!', 1800); K.snd('whistle'); });
    G.on('whistle', ({ s, w }) => { K.snd('whistle'); G.act(w, 'use'); D.puff = 1; const q = D.sheep[s]; if (q && !q.gone) { q.gone = true; q.t = 0; G.points(20, { x: 0, y: 3, z: q.z }); G.say('ab', 'Thank you, sheep!', 1300); K.snd('boing'); } });
    G.on('down', () => { if (D.down) return; D.down = true; D.bridge = 1; G.points(40, { x: 0, y: 5, z: BR }); K.snd('slap'); G.say('ab', 'The bridge is down!', 1400); G.tell('a', null); G.tell('b', null); G.hot('a', 'power', false); G.hot('b', 'power', false); });
    G.on('halt', () => { if (!D.ride || D.half) return; D.half = true; D.ride = null; out(G, D, 5.2, HALT - 2); D.body = [HALT - 12.6].map((z) => G.box({ x: 0, y: 0, z, w: 3, h: 4, d: 32.6, mesh: false, cam: false, safe: false })); G.big('SWEET DREAMS STATION', 'Open the word gate.'); K.snd('bell'); });
    G.on('home', () => { if (D.end) return; D.end = true; D.lit = G.T; G.points(300, { x: 0, y: 8, z: END + 6 }); G.fx.confetti(V3(0, 9, END + 6), 1.5, 44); G.big('GOOD NIGHT, TRAIN!', 'Four waggons are home.', 2600); K.snd('bell'); G.after(3.2, () => G.win()); });
    const cards0 = () => { G.tell('a', 'Sit on the <b>train</b>. You set the <b>switch</b>!', { tag: 'ALL ABOARD' }); G.tell('b', 'Sit on the <b>train</b>. You <b>drive</b> it!', { tag: 'ALL ABOARD' }); D.aboard = true; }; D.g1.then(cards0); D.g2.then(cards0);
  },

  start(G) { G.tell('a', null); G.tell('b', null); G.data.f.forEach((f) => G.data.rune(f)); },
  power(G, who, on) { const D = G.data; D.press[who] = on; if (on && D.ride && who === 'a' && G.mine('a')) { const f = open(G, D); if (f) { const n = f.ways; for (let k = 1; k <= n; k++) { const w = ((f.way ?? -1) + k) % n; if (!f.shut[w]) { G.emit('way', { i: f.i, w }); break; } } } } },
  grab(G, who) { const D = G.data; if (!D.ride) return false; if (who === 'b' || G.mode === 'solo') { if (G.T - (D.blew ?? -9) > 0.7) { D.blew = G.T; const z = D.F.z(G.T); G.emit('whistle', { w: who, s: D.sheep.findIndex((q) => !q.gone && q.z - z > 0 && q.z - z < 34) }); } } else G.act('a', 'use'); return true; },

  update(G, dt) {
    const D = G.data, T = G.T, F = D.F, P = G.P, r = D.ride; D.gold.update(dt);
    if (!r) {   // on foot: both beside the engine = all aboard
      const e = D.half ? HALT : START, free = D.half ? D.g2.open : D.g1.open; if (free && G.host && !D.duel.on && !D.sent[e] && ['a', 'b'].every((w) => !P[w].out && Math.abs(P[w].pos.x) < 5.4 && Math.abs(P[w].pos.z - e) < 5)) { D.sent[e] = true; G.emit('board', { t: T }); } return; }
    const z = F.z(T); D.v = r.off ? F.v(T) : 0; D.z = z; if (G.host) drive(G, D, z, r);
    if (r.off) inputs(G, D, z);
    // the bridge comes down while both hold their button
    if (!D.down) { const near = BR - 5 - z < 9 && z < BR, hold = near && (G.mode === 'solo' ? D.press.a || D.press.b : D.press.a && D.press.b); D.bridge = cl(D.bridge + (hold ? dt / 1.7 : -dt / 3)); if (near && !D.tipB) { D.tipB = true; for (const w of ['a', 'b']) { G.tell(w, `Hold your button <b>together</b> with ${WHO[G.other(w)]}!`, { tag: 'THE BRIDGE IS UP' }); G.hot(w, 'power', true); } } if (hold && D.bridge >= 1 && G.host && !D.sent.down) { D.sent.down = true; G.emit('down', {}); } }
    place(G, D, z); for (const w of ['a', 'b']) { const p = P[w]; if (!r.off) { if (G.mine(w) && !p.pull) sit(G, D, w); } else sit(G, D, w); }
  },

  draw(G, rdt) { const D = G.data; D.K.tick(rdt); if (!D.ride) place(G, D, D.F.z(G.T)); looks(G, D, rdt); },
  end(G) { const D = G.data; D.K.loop('chug', 0); G.quiet = false; for (const w of ['a', 'b']) { G.pose(w, ''); G.speed(w, 1); G.P[w].held = false; } },
};
// shapes whose boxes have sharp edges (12 triangles): everything one drives past
const lite = (o) => { const C = makeClay({ thin: 0.8, ...o }), b = C.box; C.box = (q) => b(q.hard || q.r > 0.2 ? q : { ...q, hard: 1 }); return C; };
const cap = (s) => s[0].toUpperCase() + s.slice(1), slope = (f, x) => (f(x + 0.1) - f(x - 0.1)) / 0.2;

// ---------- the host drives: what is the next thing the train must stop for, and how fast it may go
function drive(G, D, z, r) {
  const F = D.F, T = G.T, v = F.v(T), n = (x) => +x.toFixed(3), S = D.sent; if (!r.off) { if (T - r.t > 1.2 && !r.sent) { r.sent = true; G.emit('off', {}); } return; } if (F.mode === 'back' && T - F.t0 < 2.8) return;
  let f = D.f.find((q) => q.state !== 'done' && q.state !== 'home' && z < q.z1), next = null; const stop = (to) => { if (to > z - 0.6 && (next == null || to < next)) next = to; };
  for (const q of D.f) {
    if (q.kind !== 'pick' && q.state === 'idle' && q.z0 - z < 52 && (!D.f[q.i - 1] || z > D.f[q.i - 1].z1 - 8) && !S['ask' + q.i]) { S['ask' + q.i] = true; let d; if (q.kind === 'gap') { d = G._question(); d = { ...d, r: G._turn() }; } else d = sorting(rng(Math.floor(Math.random() * 1e9)), q.ways, D.used); G.emit('ask', { i: q.i, q: d }); }
    if (q.took == null && q.way == null) stop(q.z0 - 4.6); else if (q.took == null && z > q.z0 - 0.4) G.emit('pass', { i: q.i, w: q.way });
    if (q.took != null && q.state === 'ask' && z > q.z0 + q.R * 0.62) { const good = q.took === (q.kind === 'gap' ? q.q.correct : q.q.right); if (good) G.emit('right', { i: q.i }); else { G.emit('wrong', { i: q.i, w: q.took, z: n(z), t: T }); return; } }
    if (q.state === 'load' || (q.kind === 'sort' && q.took != null && q.state === 'ask')) { stop(q.stop); if (q.state === 'load' && z > q.stop - 0.5) G.emit('unload', { i: q.i }); }
    if (q.state === 'home') { stop(q.stop); if (T - q.home > 2.6) G.emit('leave', { i: q.i }); }
    if (q.kind === 'pick' && q.took != null && q.state === 'idle' && z > q.z1) q.state = 'done';
  }
  for (const q of D.sheep) if (!q.gone) stop(q.z - 6.4); if (!D.down) stop(BR - 9.4); if (!D.half) { stop(HALT); if (z > HALT - 0.4 && !S.halt) { S.halt = true; G.emit('halt', {}); return; } } stop(END); if (z > END - 0.4 && !S.end) { S.end = true; G.emit('home', {}); }
  const d = next == null ? 1e9 : next - z, asks = f && f.state === 'ask' && f.took == null, V = D.k < 0 ? 0 : D.k > 0 ? (asks ? SPEED.run : SPEED.fast) : asks ? SPEED.slow : SPEED.run;
  if (F.mode === 'stop' && T - F.t0 < 0.12) return;
  if (d < Math.max(0.5, v * 1.5)) { if (F.mode !== 'stop' || Math.abs(F.to - next) > 0.05) G.emit('stop', { z: n(z), v: n(Math.max(0, v)), to: n(next), t: T }); }
  else if (F.mode !== 'go' || Math.abs(F.V - V) > 0.05) { if (T - (D.told ?? -9) > 0.12) { D.told = T; G.emit('go', { z: n(z), v: n(Math.max(0, v)), V, t: T }); } }
}
// which switch he can set now: the next fork ahead
const open = (G, D) => { const z = D.z || 0, f = D.f.find((q) => q.took == null && q.z0 > z - 0.5); return f && f.z0 - z < 60 && (f.kind === 'pick' || f.state === 'ask') ? f : null; };
function inputs(G, D, z) {
  const P = G.P, solo = G.mode === 'solo';
  if (G.mine('a') || solo) { const x = P.a.want.x + (solo ? P.b.want.x : 0), s = x > 0.55 ? 1 : x < -0.55 ? -1 : 0; if (s !== (D.sx || 0)) { D.sx = s; const f = s && open(G, D); if (f) { let w = f.way == null ? (s > 0 ? 0 : f.ways - 1) : cl(f.way - s, 0, f.ways - 1); while (f.shut[w] && w - s >= 0 && w - s < f.ways && f.way != null) w -= s; if (f.way == null) while (f.shut[w] && w + s >= 0 && w + s < f.ways) w += s; if (!f.shut[w] && w !== f.way) G.emit('way', { i: f.i, w }); } } }
  if (G.mine('b') || solo) { const y = P.b.want.z + (solo ? P.a.want.z : 0), k = D.press.b || y < -0.55 ? -1 : y > 0.55 ? 1 : 0; if (k !== D.k0 && G.T - (D.kt ?? -9) > 0.08) { D.k0 = k; D.kt = G.T; G.emit('drive', { k }); } }
}

// ---------- where every part of the train is: it follows the line, waggon by waggon
const trackX = (D, z) => { for (const f of D.f) if (z > f.z0 && z < f.z1) return f.took == null ? 0 : wayX(f, f.took, z); return 0; }, pts = Array.from({ length: 12 }, () => V3());
function place(G, D, z) {
  const X = (q) => trackX(D, q), L = [-2.1, 1.9]; for (let i = 0; i < 4; i++) L.push(FIRST + i * WAG - 1.6, FIRST + i * WAG + 1.6); let q = z, s = 0; const len = () => Math.sqrt(1 + slope(X, q) ** 2 + slope(lineY, q) ** 2);
  L.forEach((to, i) => { if (to < 0) { const q0 = z - to / len(); pts[i].set(X(q0), lineY(q0), q0); return; } while (s < to - 1e-4) { const d = Math.min(1.1, to - s); q -= d / len(); s += d; } pts[i].set(X(q), lineY(q), q); });
  const put = (m, a, b) => { m.position.set((a.x + b.x) / 2, (a.y + b.y) / 2 + 0.17, (a.z + b.z) / 2); const dx = a.x - b.x, dz = a.z - b.z; m.rotation.set(-Math.atan2(a.y - b.y, Math.hypot(dx, dz)), Math.atan2(dx, dz), 0); };
  put(D.eng, pts[0], pts[1]); D.wag.forEach((m, i) => { if (!m.userData.left) put(m, pts[2 + i * 2], pts[3 + i * 2]); }); if (D.shake > 0) D.eng.rotation.z = Math.sin(G.T * 30) * D.shake * 0.02; D.eng.updateMatrixWorld();
}
const v0 = V3(); function seat(D, w, o) { return D.eng.localToWorld(o.fromArray(SEAT[w])); }
function sit(G, D, w) { const p = G.P[w]; seat(D, w, v0); p.pos.copy(v0); p.yaw = D.eng.rotation.y; if (!G.mine(w)) return; const v = Math.max(0, D.v || 0); p.vel.set(Math.sin(p.yaw) * v, 0, Math.cos(p.yaw) * v); p.ground = true; p.on = null; p.held = true; p.jump = false; p.air = 0; }
function out(G, D, x, z) { Object.assign(G.view, { dist: 6.4, pitch: 0.36, high: 1.3 }); for (const w of ['a', 'b']) { const p = G.P[w], q = { x: x + (w === 'a' ? 1.2 : -0.6), y: 0, z: z + (w === 'a' ? 0 : -1.6) }; G.speed(w, 1); G.pose(w, ''); p.held = false; if (G.mine(w)) { p.vel.set(0, 0, 0); p.safe.set(q.x, 0.05, q.z); G.pull(w, { ...q, y: 0.4 }, { speed: 7 }); } } }

// ---------- the private cards at a fork
function cards(G, D, f) {
  if (!f || f.state !== 'ask') { for (const w of ['a', 'b']) G.card(w, 'gate', null); return; } const r = f.r, d = G.other(r), H = huesOf(f.ways), box = (i, html) => `<span style="background:${CSS[H[i]]}${f.shut[i] ? ';opacity:.22' : ''}">${html}</span>`, hint = window.FSQ ? window.FSQ.hints : (t) => t;
  if (f.kind === 'gap') { G.card(r, 'gate', `${hint(f.q.before)}<u></u>${hint(f.q.after)}`, `READ IT TO ${WHO[d].toUpperCase()}`); G.card(d, 'gate', `<div class="ways">${f.q.words.map((x, i) => box(i, String(x.text).replace(/</g, '&lt;'))).join('')}</div>`, `LISTEN TO ${WHO[r].toUpperCase()}: WHICH TUNNEL?`); return; }
  G.card(r, 'gate', `The last waggon goes to <b>${f.q.theme.toUpperCase()}</b>.`, `READ IT TO ${WHO[d].toUpperCase()}`); G.card(d, 'gate', `<div class="ways">${f.q.ways.map((x, i) => box(i, `<i style="font-size:30px;font-style:normal;white-space:nowrap">${x.words.map((n) => pic(n)).join(' ')}</i>`)).join('')}</div>`, `LISTEN TO ${WHO[r].toUpperCase()}: WHICH WAY?`);
}

// ---------- the signs at the ways: three boards that go from fork to fork. The pictures (or the words) only for the one who listens, "?" for the one who reads
function signs(G, D, K) {
  const board = () => { const c = document.createElement('canvas'); c.width = 512; c.height = 192; const g = c.getContext('2d', { willReadFrequently: true }), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const m = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 2.4), new THREE.MeshBasicMaterial({ map: t, transparent: true, fog: false })); m.userData.noCast = true; m.rotation.y = PI; m.visible = false; m.renderOrder = 3; G.add(m); let no = 0;
    const card = (hue) => { g.clearRect(0, 0, 512, 192); const r = g.createRadialGradient(256, 90, 10, 256, 96, 280); r.addColorStop(0, '#fbeccb'); r.addColorStop(0.7, '#f0d6a4'); r.addColorStop(1, '#d9b27c'); g.fillStyle = r; g.beginPath(); g.roundRect(8, 8, 496, 176, 30); g.fill(); g.lineWidth = 12; g.strokeStyle = '#' + new THREE.Color(hue).getHexString(); g.stroke(); };
    return { m, show(words, hue) { const k = ++no; card(hue); t.needsUpdate = true; words.forEach((n, i) => { const s = pic(n, { bare: 1 }), im = new Image(), at = [22 + i * 160, 22, 148, 148], q = /([\d.]+)% ([\d.]+)%\//.exec(s); im.onload = () => { if (k !== no) return; if (s.startsWith('<i')) { const cx = Math.round(+q[1] / 100 * (SHEET_COLS - 1)), rows = Math.round(im.height / SHEET_CELL), cy = Math.round(+q[2] / 100 * (rows - 1)); g.drawImage(im, cx * SHEET_CELL, cy * SHEET_CELL, SHEET_CELL, SHEET_CELL, ...at); } else g.drawImage(im, ...at); t.needsUpdate = true; }; im.src = s.startsWith('<i') ? sheetUrl : 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(s.replace(/^<svg[^>]*>/, '<svg xmlns="http://www.w3.org/2000/svg" width="148" height="148" viewBox="0 0 100 100">')); }); } }; };
  const B = [board(), board(), board()], W = B.map(() => { const s = G.add(G.sign({ w: 2.3, h: 0.82 })); s.scale.setScalar(2.3); s.rotation.y = PI; s.visible = false; return s; }), Q = B.map(() => { const s = G.add(G.sign({ w: 1.5, h: 0.9, text: '?' })); s.scale.setScalar(2.3); s.rotation.y = PI; s.visible = false; return s; });
  const BAR = [0, 1].map(() => { const C = makeClay({ hard: 0.2 }); for (const x of [-1.5, 1.5]) C.box({ x, w: 0.4, h: 2.5, d: 0.4, color: 0x4a2616, k: 'wood' }); C.box({ y: 1.25, w: 4.2, h: 0.55, d: 0.35, color: 0x8a2630, k: 'wood' }); C.box({ y: 0.5, w: 4.2, h: 0.4, d: 0.3, color: 0x8a2630, k: 'wood' }); C.ball({ y: 1.8, r: 0.42, n: 10, color: 0xff5a40, grad: 0, k: 'glow' }); const m = G.add(C.mesh({ name: 'closed', cast: false })); m.visible = false; m.userData.glow = K.mag.glow({ x: 0, y: -50, z: 0, size: 5, color: 0xff4a34, k: 0 }); return m; });
  const off = () => { for (const m of [...B.map((b) => b.m), ...W, ...Q]) m.visible = false; for (const m of BAR) { m.visible = false; m.userData.glow.set(0); m.userData.f = null; } };
  D.sign = { off, ask(f) { off(); const H = huesOf(f.ways), d = G.other(f.r), gap = f.kind === 'gap'; for (let i = 0; i < f.ways; i++) { const z = f.z0 + f.R - 1.4, x = f.dx[i], y = gap ? 8.5 : 6.5, m = gap ? W[i] : B[i].m; if (gap) m.say(f.q.words[i].text); else B[i].show(f.q.ways[i].words, HUE[H[i]]); m.position.set(x, y, z); m.visible = true; G.only(d, m); Q[i].position.set(x, y, z); Q[i].visible = true; G.only(f.r, Q[i]); } },
    shut(f, w) { const m = BAR.find((q) => !q.userData.f) || BAR[0]; m.userData.f = f; m.position.set(wayX(f, w, f.z0 + f.R * 0.92), 0, f.z0 + f.R * 0.92); m.visible = true; m.userData.glow.move(m.position.x, 2.2, m.position.z, 5); m.userData.glow.set(0.8); (f.kind === 'gap' ? W[w] : B[w].m).visible = Q[w].visible = false; },
    done(f) { const w = f.took; off(); if (f.kind === 'gap') return; const m = B[w].m; m.position.set(f.dx[w] + side(f, w) * 5, 7.4, f.stop + 7); G.only(null, m); m.visible = true; } };
}
const side = (f, w) => (f.dx[w] < -0.1 ? -1 : 1);

// ---------- the room: walls, floor, carpets, books, pencils, blocks, one drawing for every seventy metres
const center = (m) => { m.geometry.computeBoundingBox(); const c = m.geometry.boundingBox.getCenter(V3()); m.geometry.translate(-c.x, 0, -c.z); m.position.set(c.x, 0, c.z); return m; };
const WOOD = 0x4a2416, BRASS = 0xc8923c, BOOKS = [0x6a1f2c, 0x2a3a72, 0x1f5048, 0x7a3a1a, 0x43266a, 0x6a2f4c, 0x2f5a34, 0x5a2412];
function rooms(G, D, K) {
  const M = K.mag, floor = new THREE.Mesh(new THREE.PlaneGeometry(52, WALL + 30).rotateX(-PI / 2), floorMaterial({ kind: 'boards', size: [4.2, 24], color: 0x6c3a26, color2: 0x44221c, line: 0x160a10 })); floor.position.set(0, 0, (WALL - 26) / 2 + 1); floor.receiveShadow = true; floor.userData.noCast = true; floor.name = 'floor'; G.add(floor); G.box({ x: 0, y: -1, z: WALL / 2, w: 52, h: 1, d: WALL + 60, mesh: false, name: '' });
  const wins = []; for (let z = 4, i = 0; z < WALL - 14; z += 44, i++) wins.push([z, i % 2 ? 1 : -1]); for (const [z, s] of wins) M.window({ x: s * -6, z, w: 11, d: 20, yaw: PI / 2, k: 0.8 });
  for (let a = -24; a < WALL; a += 96) { const C = makeClay({ hard: 1 }), b = Math.min(WALL, a + 96); for (const s of [-1, 1]) K.wall(C, { x: s * 25, z0: a, z1: b, color: 0x232a5e, wood: WOOD, wins: wins.filter(([z, q]) => q === s && z > a + 8 && z < b - 8).map(([z]) => ({ z, w: 13, y0: 9, y1: 30 })) }); K.far(G.add(center(C.mesh({ name: 'wall' + a, cast: false }))), 190); }
  { let a = 11; const R = () => { a = (a * 16807) % 2147483647; return (a & 0xffffff) / 0x1000000; }; for (let i = 0; i < 90; i++) { const s = i % 2 ? 1 : -1, z = -10 + R() * (WALL + 6), y = 6 + R() * 20; if (wins.some(([q, k]) => k === s && Math.abs(q - z) < 9)) continue; M.glow({ kind: 'star', x: s * 24.7, y, z, size: 1 + R() * 1.7, color: [0xffd88a, 0xb8c4ff, 0xffb0d0][i % 3], k: 0.55, speed: 0.4 }); } }
  // the end of the room with its big round window, and the small station before it
  { const C = makeClay({ hard: 0.3 }), S = new THREE.Shape(); S.moveTo(-26, 0); S.lineTo(26, 0); S.lineTo(26, 60); S.lineTo(-26, 60); S.lineTo(-26, 0); const H = new THREE.Path(); H.absarc(0, 22, 11, 0, PI * 2, true); S.holes.push(H); C.add(new THREE.ShapeGeometry(S, 12), { z: WALL, yaw: PI, color: 0x232a5e, grad: 0, k: 'cloth' }); C.add(new THREE.TorusGeometry(11.2, 0.6, 5, 28), { y: 22, z: WALL - 0.3, color: WOOD, k: 'wood' }); for (const q of [0, PI / 2]) C.add(new THREE.BoxGeometry(22, 0.4, 0.4), { y: 22, z: WALL - 0.3, roll: q, color: WOOD, k: 'wood' });
    house(C, { x: 0, z: END + 13, w: 15, h: 7, d: 7, yaw: PI, color: 0x5a2f72, roof: 0x2c2a6a, big: true }); C.box({ z: END + 5, w: 3.6, h: 1.4, d: 0.8, color: 0x8a2630, k: 'wood' }); for (const s of [-1, 1]) { C.box({ x: s * 5.6, z: END - 4, w: 5.6, h: 0.7, d: 26, r: 0.2, color: 0x6a3a22, k: 'wood' }); for (const z of [END - 13, END + 4]) lantern(C, { x: s * 7.4, y: 0.7, z, MAG: M, wake: 24, r: 13, k: 1.2 }); } string(C, [[-9, 9, END - 8], [0, 8, END - 7], [9, 9, END - 8]], { MAG: M, gap: 1.6, colors: [0xffc46a, 0xff9ab8, 0xb8a4ff] }); K.far(G.add(center(C.mesh({ name: 'end', cast: false }))), 190); M.lamp({ x: 0, z: END + 8, r: 20, k: 1.3, color: 0xffa552 }); }

  // both sides, in pieces. what(z) says what stands there: books, a wood of pencils, a town of blocks
  const R = rng(4041), clear = (z, s) => { let x = 13; for (const f of FORKS) if (z > f.z0 - 2 && z < f.z1 + 2) x = Math.max(x, f.kind === 'sort' ? (f.ways === 2 ? 14 : 19.6) : f.kind === 'gap' ? 25 : 12); if (Math.abs(z - HALT) < 20 && s > 0) x = 18; if (z < 50) x = 15; return x; };
  const KINDS = [[-20, 62, 'books'], [62, 130, 'blocks'], [130, 176, 'pencils'], [176, 250, 'books'], [250, 305, 'none'], [305, 345, 'mushrooms'], [345, 395, 'blocks'], [395, 470, 'pencils'], [470, 500, 'mushrooms'], [500, 590, 'books'], [590, 700, 'blocks']];
  for (let a = -20; a < WALL - 4; a += 60) { const C = lite(), b = Math.min(a + 60, WALL - 4);
    for (const s of [-1, 1]) for (let z = a + 0.5, i = 0; z < b; i++) { const kind = KINDS.find((k) => z >= k[0] && z < k[1]); const x = clear(z, s), what = kind ? kind[2] : 'none'; let step = 4; const at = (o) => ({ x: s * (x + o), z });
      if (x > 23) { z += 4; continue; }
      if (what === 'books') { const w = 23.6 - x; if (i % 7 === 3) { let y = 0; for (let k = 0; k < 3; k++) { const h = 1.1 + (k % 2) * 0.35; C.box({ x: s * (x + 3.2), y, z: z + 2.6, yaw: (k - 1) * 0.12, w: 6, h, d: 4.8, color: BOOKS[R.int(8)], k: 'cloth' }); C.box({ x: s * (x + 3.1), y: y + 0.16, z: z + 2.6, yaw: (k - 1) * 0.12, w: 6, h: h - 0.32, d: 4.9, color: 0xc8a468, k: 'paper' }); y += h; } K.stand(C, { x: s * (x + 1.4), y, z: z + 2.6, h: 1.1, ch: 1.8, wake: 26, r: 12, k: 1.15 }); step = 5.4; } else { const d = 1.4 + R() * 1.7, h = 4 + R() * 4.4; C.box({ x: s * (x + 0.4 + w / 2), z: z + d / 2, w, h, d: d * 0.96, color: BOOKS[R.int(8)], k: 'cloth' }); for (const q of [0.14, 0.8]) C.box({ x: s * (x + 0.36), y: h * q, z: z + d / 2, w: 0.14, h: 0.24, d: d * 0.97, color: BRASS, k: 'brass' }); step = d; } }
      else if (what === 'pencils') { for (let k = 0; k < 2; k++) { const px = x + 1 + R() * (22 - x), h = 7 + R() * 8, c = [0x8a2f3a, 0x2c5a8a, 0x2f6a4a, 0xa8661a, 0x5a3a8a][R.int(5)]; C.in({ x: s * px, z: z + R() * 3, roll: (R() - 0.5) * 0.12, pitch: (R() - 0.5) * 0.12, yaw: R() * 3 }, () => { C.turn({ pts: [[0.62, 0], [0.62, h]], n: 7, color: c, k: 'wood' }); C.turn({ y: h, pts: [[0.62, 0], [0.2, 1.3]], n: 7, color: 0xd8ac78, k: 'wood' }); C.turn({ y: h + 1.3, pts: [[0.2, 0], [0, 0.5]], n: 6, color: c }); }); } if (i % 5 === 2) mushroom(C, { ...at(-0.6), s: 0.9 + R() * 0.4, yaw: R() * 6, glow: i % 2 ? 0x6ff0d8 : 0xb49aff, color: 0x4a3090, MAG: M, wake: 30, r: 11, k: 1.1 }); step = 3.4 + R() * 1.4; }
      else if (what === 'blocks') { const n = 1 + R.int(4), c = [0x7a2a34, 0x2c4a86, 0x2c5a44, 0x9a6420, 0x5a2f72]; for (let k = 0; k < n; k++) C.box({ x: s * (x + 2.2 + (R() - 0.5)), y: k * 3.4, z: z + 1.8, yaw: (R() - 0.5) * 0.5, w: 3.4, h: 3.36, d: 3.4, color: c[R.int(5)], k: 'wood' }); if (n > 2) C.turn({ x: s * (x + 2.2), y: n * 3.4, z: z + 1.8, pts: [[2.3, 0], [0, 3.2]], n: 4, yaw: PI / 4, color: c[R.int(5)], k: 'wood' }); if (n > 1) C.box({ x: s * (x + 0.42), y: 3.4 * (n - 1) + 1, z: z + 1.8, w: 0.3, h: 1.5, d: 1.1, color: 0xffb860, grad: 0, k: 'lampglass' }); if (i % 6 === 1) lantern(C, { ...at(-0.8), s: 1.05, MAG: M, wake: 30, r: 13, k: 1.1 }); step = 4.6 + R() * 1.6; }
      else if (what === 'mushrooms') { mushroom(C, { ...at(1 + R() * 3), s: 1 + R() * 1.1, yaw: R() * 6, glow: i % 2 ? 0x6ff0d8 : 0xb49aff, color: i % 3 ? 0x4a3090 : 0x5a2f86, MAG: M, wake: 32, r: 12, k: 1.15 }); step = 6 + R() * 3; }
      z += step; }
    if (!C.empty) K.far(G.add(center(C.mesh({ name: 'side' + a, cast: false }))), 125); }
  // carpets under the stations, light on the way
  K.rug({ x: 0, z: 26, w: 26, d: 40, dark: 0x1a1250, mid: 0x44308e, gold: 0xffd88a, pale: 0xe4e0ff, motif: 'moon', seed: 5 }); K.rug({ x: 6, z: HALT, w: 22, d: 34, dark: 0x4c1410, mid: 0x9c4014, gold: 0xffcb6a, pale: 0xfff0c8, motif: 'star', seed: 3 });
  for (const [x, z, r, k] of [[0, 0, 13, 1.2], [6, 18, 12, 0.9], [-6, 26, 12, 0.8], [5, 39, 12, 1.1], [8, HALT - 4, 13, 1.2], [9, HALT + 10, 11, 1]]) M.lamp({ x, z, r, k, color: 0xffa552 }); for (let z = 58; z < END; z += 15) M.lamp({ x: ((z * 7) % 9) - 4, z, r: 13, k: 0.5, color: (z / 15) % 2 < 1 ? 0xffa552 : 0xa48cff });
  for (let z = 20; z < END; z += 62) M.flies(8, { x: 0, y: 1, z, w: 34, h: 6, d: 50 }, z % 124 < 62 ? 0xffcf70 : 0x9af0e0); for (let z = 40; z < END; z += 90) M.dust(9, { x: 0, y: 0, z, w: 28, h: 9, d: 50 });
}
// a small house of the toy town: lit windows, a clock, a roof of cloth
function house(C, o) {
  C.in({ x: o.x, y: o.y, z: o.z, yaw: o.yaw }, () => { const { w, h, d } = o, S = new THREE.Shape(), r = o.big ? 4 : 2.6; C.box({ w, h, d, r: 0.12, color: o.color, k: 'wood' }); C.box({ w: w + 0.3, h: 0.5, d: d + 0.3, color: WOOD, k: 'wood', hard: 1 }); S.moveTo(-w / 2 - 0.6, 0); S.lineTo(w / 2 + 0.6, 0); S.lineTo(0, r); S.lineTo(-w / 2 - 0.6, 0); C.add(new THREE.ExtrudeGeometry(S, { depth: d + 0.9, bevelEnabled: false }).translate(0, 0, -(d + 0.9) / 2), { y: h, color: o.roof, k: 'cloth' });
    const n = Math.max(2, Math.round(w / 2.2)); for (const s of [1, -1]) for (let i = 0; i < n; i++) { const x = -w / 2 + (i + 0.5) * w / n, door = o.big ? i === (n >> 1) : i === 0; C.box({ x, y: door ? 0.4 : h * 0.34, z: s * (d / 2 + 0.03), w: door ? 1.5 : 1.05, h: door ? 2.4 : 1.6, d: 0.14, hard: 1, color: BRASS, k: 'brass' }); C.box({ x, y: door ? 0.5 : h * 0.34 + 0.12, z: s * (d / 2 + 0.07), w: door ? 1.26 : 0.8, h: door ? 2.15 : 1.36, d: 0.14, hard: 1, color: 0xffb860, grad: 0, k: 'lampglass' }); }
    C.turn({ y: h + r * 0.36, z: d / 2 + 0.44, pitch: PI / 2, pts: [[0, 0], [0.92, 0], [0.92, 0.16], [0.78, 0.2], [0, 0.2]], n: 14, color: BRASS, k: 'brass' }); C.turn({ y: h + r * 0.36, z: d / 2 + 0.62, pitch: PI / 2, pts: [[0.76, 0], [0.76, 0.05], [0, 0.05]], n: 14, color: 0xfff0c8, grad: 0, k: 'lampglass' }); C.box({ y: h + r * 0.36, z: d / 2 + 0.7, w: 0.09, h: 0.55, d: 0.05, hard: 1, color: 0x2a1a20 }); C.box({ x: 0.2, y: h + r * 0.36 - 0.05, z: d / 2 + 0.7, w: 0.42, h: 0.09, d: 0.05, hard: 1, color: 0x2a1a20 }); C.box({ x: w * 0.28, y: h + r * 0.3, z: 0, w: 0.8, h: r * 0.75, d: 0.8, hard: 1, color: 0x6a2a2c, k: 'stone' }); });
}

// ---------- the rails: sleepers of dark wood, rails of brass; the ways of a fork, their gates, stations, the runes of the switch, the bridge
function strip(C, z0, z1, X, Y, o) {   // a band along the line: a top and two sides
  const n = Math.max(1, Math.round((z1 - z0) / (o.step || 2))), P = [], h = o.h || 0, p = (i, s, low) => { const z = z0 + (z1 - z0) * i / n, a = Math.atan(slope(X, z)), q = (o.off || 0) + s * o.w / 2; return [X(z) + Math.cos(a) * q, Y(z) + (o.y || 0) + (low ? 0 : h), z - Math.sin(a) * q]; };
  for (let i = 0; i < n; i++) { const A = p(i, 1), B = p(i, -1), c = p(i + 1, -1), d = p(i + 1, 1); P.push(...A, ...B, ...c, ...A, ...c, ...d); if (h) { const a = p(i, 1, 1), b = p(i, -1, 1), e = p(i + 1, -1, 1), f = p(i + 1, 1, 1); P.push(...A, ...d, ...f, ...A, ...f, ...a, ...c, ...B, ...b, ...c, ...b, ...e); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); if (!C) return g; return C.add(g, { color: o.color, grad: 0, k: o.k });
}
function rails(C, z0, z1, X, Y, lift = 0) {
  if (!lift) strip(C, z0, z1, X, Y, { w: 4.4, y: 0.03, color: 0x1c1018, k: 'matt', step: 3 }); for (const off of [-1.05, 1.05]) strip(C, z0, z1, X, Y, { w: 0.2, h: 0.2, y: 0.17 + lift, off, color: 0xd09a48, k: 'brass' });
  for (let z = z0 + 0.6; z < z1; z += 1.75) C.box({ x: X(z), y: Y(z) + 0.04 + lift, z, yaw: Math.atan(slope(X, z)), pitch: -Math.atan(slope(Y, z)), w: 3.3, h: 0.15, d: 0.62, hard: 1, color: 0x5a3220, k: 'wood', grad: 0.4 });
}
const flat0 = () => 0;
function line(G, D, K) {
  const M = K.mag, add = (C, name, r = 125) => K.far(G.add(center(C.mesh({ name, cast: false }))), r);
  // the straight pieces
  let a = 10.6; const free = [...FORKS.map((f) => [f.z0, f.z1]), [BR - 23, BR + 23], [END + 5, 0]].sort((p, q) => p[0] - q[0]); for (const [z0, z1] of free) { if (z0 > a) { const C = lite(); rails(C, a, z0, flat0, flat0); add(C, 'rails'); } a = z1; }
  const guide = (f, w) => { const g = strip(null, f.z0 - 4, f.z0 + f.R + 8, (z) => wayX(f, w, z), flat0, { w: 1.5, y: 0.3 }), p = g.attributes.position, c = new Float32Array(p.count * 3), q = new THREE.Color(HUE[huesOf(f.ways)[w]]); for (let i = 0; i < p.count; i++) { const u = (p.getZ(i) - f.z0 + 4) / (f.R + 12), k = 0.62 * Math.min(1, u * 5) * Math.min(1, (1 - u) * 2.2); q.toArray(c, i * 3); c[i * 3] *= k; c[i * 3 + 1] *= k; c[i * 3 + 2] *= k; } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); const m = new THREE.Mesh(g, D.guideM = D.guideM || new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.userData.noCast = true; m.renderOrder = 4; m.visible = false; m.name = 'guide'; return G.add(m); };
  D.runes = [];
  FORKS.forEach((f, i) => {
    const H = huesOf(f.ways), C = lite(), S = lite(), L = [];
    for (let w = 0; w < f.ways; w++) {
      const X = (z) => wayX(f, w, z), hue = HUE[H[w]], zs = f.z0 + f.R; rails(C, f.z0, f.z1, X, flat0); const lamp = { guide: guide(f, w), g: [] }; L.push(lamp);
      if (f.kind === 'sort') {   // an arch over every way, and its station
        const A = lite(), x = f.dx[w]; for (const s of [-1, 1]) { A.box({ x: x + s * 2.9, z: zs - 1, w: 0.42, h: 5.6, d: 0.42, color: WOOD, k: 'wood' }); A.box({ x: x + s * 2.9, z: zs - 1, w: 0.9, h: 0.5, d: 0.9, color: BRASS, k: 'brass' }); lamp.g.push(M.glow({ x: x + s * 2.9, y: 5.9, z: zs - 1.2, size: 2.4, color: hue, k: 0.5 })); A.ball({ x: x + s * 2.9, y: 5.6, z: zs - 1, r: 0.34, n: 8, color: hue, grad: 0, k: 'glow' }); } A.box({ x, y: 5.1, z: zs - 1, w: 6.4, h: 0.4, d: 0.36, color: WOOD, k: 'wood' }); const m = add(A, 'arch', 90); G.veil(m);
        const s = side(f, w), hx = x + s * 5.4, zz = f.stop; S.box({ x: x + s * 4.5, z: zz - 2, w: 4.6, h: 0.6, d: 22, r: 0.18, color: 0x6a3a22, k: 'wood' }); S.box({ x: x + s * 2.26, y: 0.44, z: zz - 2, w: 0.14, h: 0.2, d: 22, color: BRASS, k: 'brass', hard: 1 }); house(S, { x: hx, y: 0.6, z: zz + 7, w: 4.2, h: 4, d: 5.2, yaw: PI, color: [0x7a2a34, 0x2c4a86, 0x2c5a44, 0x9a6420, 0x5a2f72, 0x6a3a22][(i * 2 + w) % 6], roof: [0x2c2a6a, 0x5a2430, 0x1f4a48][(i + w) % 3] }); for (const q of [-10, 3]) lantern(S, { x: x + s * 5.9, y: 0.6, z: zz + q, s: 0.95, MAG: M, wake: 34, r: 11, k: 1.1 }); S.box({ x: x + s * 5.6, y: 0.6, z: zz - 4, w: 0.9, h: 0.55, d: 2.6, color: 0x4a2616, k: 'wood', hard: 1 }); }
      else if (f.kind === 'pick') lamp.g.push(M.glow({ x: f.dx[w], y: 1, z: zs, size: 2.4, color: hue, k: 0.4 }));
    }
    // the switch itself: a post with a rune on each side of the line
    for (const s of [-1, 1]) { C.turn({ x: s * 3.4, z: f.z0 - 4, pts: [[0.75, 0], [0.6, 0.3], [0.3, 0.5], [0.24, 2.2], [0.5, 2.4], [0, 2.5]], n: 8, color: BRASS, k: 'brass' }); C.add(new THREE.OctahedronGeometry(0.62, 0), { x: s * 3.4, y: 3.2, z: f.z0 - 4, color: 0xffe0a0, grad: 0, k: 'glow' }); } const heart = [-1, 1].map((s) => M.glow({ x: s * 3.4, y: 3.2, z: f.z0 - 4, size: 3.6, color: 0xffc46a, k: 0.7 }));
    if (f.kind === 'gap') tunnels(G, K, f); add(C, 'fork' + i, 130); if (!S.empty) add(S, 'stations' + i, 125); D.runes.push({ L, heart });
  });
  D.rune = (f) => { const R = D.runes[f.i], H = huesOf(f.ways); R.L.forEach((l, w) => { const on = f.way === w && !f.shut[w]; l.guide.visible = on; l.g.forEach((g) => g.set(f.shut[w] ? 0 : on ? 1.5 : 0.35)); }); R.heart.forEach((g) => { g.set(f.way == null ? 0.7 : 1.3); g.tone(f.way == null ? 0xffc46a : HUE[H[f.way]]); }); };
  // the bridge over the blue blanket, with two halves that go up
  { const C = lite(), zero = flat0, deck = (z0, z1) => { rails(C, z0, z1, zero, lineY, 0.01); strip(C, z0, z1, zero, (z) => lineY(z) - 0.5, { w: 4.6, h: 0.5, color: 0x6a3a22, k: 'wood', step: 1.6 }); for (const s of [-1, 1]) strip(C, z0, z1, zero, lineY, { w: 0.24, h: 0.55, off: s * 2.3, color: WOOD, k: 'wood', step: 1.6 }); }; deck(BR - 23, BR - 4.6); deck(BR + 4.6, BR + 23);
    const W = 25, pud = (g, y, color) => C.flat({ pts: Array.from({ length: 36 }, (_, i) => { const q = i / 36 * PI * 2, c = Math.cos(q), s = Math.sin(q); return [Math.sign(c) * Math.abs(c) ** 0.3 * W, BR + Math.sign(s) * Math.abs(s) ** 0.5 * (12.5 + g) + 0.5 * Math.sin(i * 2.1)]; }), y, color, k: 'glow' }); pud(0.6, 0.02, 0x2a3a78); pud(0, 0.03, 0x122a66); pud(-1.6, 0.04, 0x1a3c88); pud(-4, 0.05, 0x2450a4);
    for (const z of [-11, -5, 5, 11]) for (const s of [-1, 1]) { C.box({ x: s * 1.5, z: BR + z, w: 1, h: lineY(BR + z) - 0.4, d: 1, color: 0x4a2616, k: 'wood' }); } for (const z of [-5.4, 5.4]) for (const s of [-1, 1]) { C.box({ x: s * 3, z: BR + z, w: 1, h: 9.4, d: 1, color: WOOD, k: 'wood' }); C.turn({ x: s * 3, y: 9.4, z: BR + z, pts: [[0.9, 0], [0.9, 0.3], [0, 1.6]], n: 6, color: 0x5a2f72, k: 'cloth' }); M.glow({ x: s * 3, y: 8.4, z: BR + z - 0.7, size: 3, color: 0xffb45c, k: 0.8 }); }
    for (const [x, z, s, y] of [[-12, -3, 1, 0.5], [13, 4, 1.2, -0.7], [-17, 6, 0.8, 2]]) C.in({ x, y: 0.1, z: BR + z, yaw: y, s }, () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([[-1.2, 0, 0], [1.2, 0, 0], [0, 0, 2.6], [-1.2, 0, 0], [0, 0, -2.6], [1.2, 0, 0], [-1.2, 0, 0], [0, 0, 2.6], [-1.6, 1.3, 0], [0, 0, 2.6], [0, 1.6, 3.6], [-1.6, 1.3, 0], [1.2, 0, 0], [1.6, 1.3, 0], [0, 0, 2.6], [0, 0, 2.6], [1.6, 1.3, 0], [0, 1.6, 3.6], [-1.2, 0, 0], [-1.6, 1.3, 0], [0, 0, -2.6], [0, 0, -2.6], [-1.6, 1.3, 0], [0, 1.6, -3.6], [1.2, 0, 0], [0, 0, -2.6], [1.6, 1.3, 0], [0, 0, -2.6], [0, 1.6, -3.6], [1.6, 1.3, 0], [-0.9, 0.4, 0], [0, 0.4, 1.6], [0, 3.4, 0], [0, 0.4, 1.6], [0.9, 0.4, 0], [0, 3.4, 0], [0.9, 0.4, 0], [0, 0.4, -1.6], [0, 3.4, 0], [0, 0.4, -1.6], [-0.9, 0.4, 0], [0, 3.4, 0]].flat(), 3)); g.computeVertexNormals(); C.add(g, { color: 0xf0dcb4, k: 'paper' }); });
    for (let i = 0; i < 26; i++) M.glow({ kind: 'spark', x: ((i * 9.7) % 44) - 22, y: 0.3, z: BR + ((i * 5.3) % 20) - 10, size: 0.7 + (i % 4) * 0.35, color: i % 3 ? 0xbcd0ff : 0xffd8a0, k: 0.8, speed: 0.5 }); add(C, 'bridge', 140); M.lamp({ x: 0, z: BR, r: 22, k: 0.8, color: 0x8aa0ff });
    D.leaf = [-1, 1].map((s) => { const Q = makeClay({ hard: 0.3 }), g = new THREE.Group(), z0 = s < 0 ? 0 : -4.6, z1 = z0 + 4.6; strip(Q, z0, z1, zero, zero, { w: 4.6, h: 0.5, y: -0.5, color: 0x7a4426, k: 'wood', step: 4.6 }); rails(Q, z0, z1, zero, zero, 0.02); for (const q of [-1, 1]) strip(Q, z0, z1, zero, zero, { w: 0.24, h: 0.55, off: q * 2.3, color: BRASS, k: 'brass', step: 4.6 }); g.add(Q.mesh({ name: 'leaf', cast: false })); g.position.set(0, lineY(BR), BR + s * 4.6); g.userData.s = s; return G.add(g); }); }
}
// the wall of books with three tunnels
function tunnels(G, K, f) {
  const z = f.z0 + f.R + 1, C = lite(), R = rng(77), H = huesOf(3), book = (x, w, h, d = 5) => { const c = BOOKS[R.int(8)]; C.box({ x, z: z + 1.6, w: w * 0.97, h, d, color: c, k: 'cloth' }); for (const q of [0.12, 0.82]) C.box({ x, y: h * q, z: z - 0.95, w: w * 0.98, h: 0.3, d: 0.16, color: BRASS, k: 'brass' }); };
  const gaps = f.dx.map((x) => [x - 2.9, x + 2.9]).sort((p, q) => p[0] - q[0]); let x = -25; for (const [a, b] of [...gaps, [25, 25]]) { const n = Math.max(1, Math.round((a - x) / 1.7)), w = (a - x) / n; for (let i = 0; i < n; i++) book(x + (i + 0.5) * w, w, 9 + R() * 4.5); x = b; } K.far(G.add(center(C.mesh({ name: 'shelf', cast: false }))), 130);
  f.dx.forEach((q, i) => { const A = makeClay({ hard: 0.3 }), hue = HUE[H[i]]; A.box({ x: q, y: 6.6, z: z + 1.6, w: 7.6, h: 1.1, d: 5.2, color: BOOKS[(i * 3) % 8], k: 'cloth' }); A.box({ x: q, y: 6.72, z: z + 1.5, w: 7.65, h: 0.86, d: 5.2, color: 0xc8a468, k: 'paper' }); A.box({ x: q + 0.3, y: 7.7, z: z + 1.6, w: 7, h: 1.4, d: 4.8, yaw: 0.05, color: BOOKS[(i * 3 + 4) % 8], k: 'cloth' }); for (const s of [-1, 1]) A.box({ x: q + s * 2.8, z: z - 1.1, w: 0.26, h: 6.6, d: 0.2, hard: 1, color: hue, grad: 0, k: 'glow' }); A.box({ x: q, y: 6.4, z: z - 1.1, w: 5.8, h: 0.26, d: 0.2, hard: 1, color: hue, grad: 0, k: 'glow' }); G.veil(K.far(G.add(center(A.mesh({ name: 'tunnel', cast: false }))), 130)); K.mag.lamp({ x: q, z: z - 4, r: 8, k: 0.9, color: hue }); for (const s of [-1, 1]) K.mag.glow({ x: q + s * 2.8, y: 3.6, z: z - 1.4, size: 4.4, color: hue, k: 0.35 }); });
}

// ---------- the train
function train(G, D, K) {
  const M = K.mag; D.eng = new THREE.Group(); D.eng.rotation.order = 'YXZ'; const m = engine(); D.eng.add(m); G.shade(m, [{ t: 'box', w: 2.7, h: 1.6, d: 6.8, x: 0, y: 0.5, z: 0 }, { t: 'box', w: 2, h: 1, d: 3.8, x: 0, y: 2, z: 1.2 }, { t: 'cyl', r: 0.5, h: 1.8, x: 0, y: 2.8, z: 2.45 }]); G.add(D.eng); D.lever = m.userData.lever; D.eng.add(D.lever);
  D.wag = [0x2c5a44, 0x2c4a86, 0x5a2f72, 0x8a4a1c].map((c, i) => { const w = waggon(c); w.rotation.order = 'YXZ'; w.name = 'waggon' + i; G.shade(w, [{ t: 'box', w: 2.6, h: 1.8, d: 4.9, x: 0, y: 0.5, z: 0 }]); return G.add(w); });
  { const C = makeClay(); C.turn({ roll: -PI / 2, x: -0.12, pts: [[1, 0], [1, 0.2], [0.78, 0.24], [0.72, 0.12], [0.22, 0.12], [0, 0.28]], n: 11, color: 0xb98238, k: 'brass' }); for (let i = 0; i < 2; i++) C.box({ x: 0.02, y: -0.06, w: 0.1, h: 0.12, d: 1.5, hard: 1, pitch: 0.4 + i * PI / 2, color: 0x6a2430, k: 'wood' }); const g = C.geo(), n = 6 + 16; D.whl = new THREE.InstancedMesh(g, material('matt', { vertexColors: true, mixed: true }), n); D.whl.userData.noCast = true; D.whl.frustumCulled = false; D.whl.name = 'wheels'; G.add(D.whl); }
  D.cone = K.cone({ len: 15, r: 4.2, color: 0xffc878 }); D.cone.position.set(0, 3.1, 3.6); D.cone.rotation.x = 0.16; D.eng.add(D.cone); D.head = M.glow({ x: 0, y: 3, z: START + 4, size: 5.5, color: 0xffc878, k: 0.9 }); D.tail = M.glow({ x: 0, y: 2, z: 0, size: 2.4, color: 0xff5a40, k: 0.7 }); D.fire = M.glow({ x: 0, y: 2, z: 0, size: 3.4, color: 0xff8a34, k: 0.7 }); D.rod = 0;
  // the light that comes out of the waggon that is home
  const S = [0, 1, 2].map((i) => M.glow({ kind: 'star', x: 0, y: -50, z: 0, size: 3, color: [0xffd88a, 0xff9ab8, 0xb8c4ff][i], k: 0 })); D.fly = (f) => { const w = D.wag[D.n - 1], from = w.position.clone(), to = V3(f.dx[f.took] + side(f, f.took) * 5, 2.4, f.stop + 3.4); S.forEach((s, i) => { let t = -i * 0.28; K.run((dt) => { t += dt / 1.25; const u = sm(t), x = from.x + (to.x - from.x) * u + Math.sin(u * PI) * (i - 1) * 2, y = 3 + (to.y - 3) * u + Math.sin(u * PI) * 4.4, z = from.z + (to.z - from.z) * u; s.move(x, y, z, 2.8); s.set(t < 0 ? 0 : 1.1); if (t >= 0 && (D.spk = (D.spk || 0) + dt) > 0.06) { D.spk = 0; M.puff({ x, y, z }, { n: 1, size: 0.6, up: 0.4, out: 0.6 }); } if (t >= 1) { s.set(0); M.puff(to, { n: 7, size: 0.9, up: 3 }); K.snd('glow'); return true; } return false; }); }); };
}
function engine() {
  const C = makeClay({ hard: 0.16 }), WINE = 0x7a2632, IRON = 0x2a1c28, P = PI / 2;
  C.box({ y: 0.62, z: 0, w: 2.1, h: 0.5, d: 6.9, color: IRON }); C.box({ y: 0.5, z: 3.5, w: 2.8, h: 0.62, d: 0.3, color: WINE, k: 'wood' }); for (const s of [-1, 1]) C.turn({ x: s * 0.85, y: 0.82, z: 3.6, pitch: P, pts: [[0.16, 0], [0.16, 0.3], [0.34, 0.3], [0.34, 0.4], [0, 0.42]], n: 9, color: BRASS, k: 'brass' }); for (let i = -3; i <= 3; i++) C.box({ x: i * 0.32, y: 0.12, z: 3.98 - Math.abs(i) * 0.12, w: 0.12, h: 0.62, d: 0.12, pitch: -0.5, hard: 1, color: BRASS, k: 'brass' });
  C.turn({ y: 1.98, z: -0.7, pitch: P, pts: [[1.02, 0], [1.02, 3.7], [0.9, 3.86], [0, 3.9]], n: 18, color: 0x8c5a2a, k: 'brass' }); for (const z of [-0.5, 0.55, 1.6, 2.66]) C.turn({ y: 1.98, z, pitch: P, pts: [[1.02, 0], [1.1, 0.02], [1.1, 0.2], [1.02, 0.22]], n: 18, color: 0xe0ac58, k: 'brass' }); C.turn({ y: 1.98, z: 3.18, pitch: P, pts: [[0.72, 0], [0.72, 0.1], [0.4, 0.2], [0, 0.22]], n: 14, color: WINE, k: 'wood' });
  C.turn({ y: 2.9, z: 2.45, pts: [[0.44, 0], [0.32, 0.25], [0.32, 1.1], [0.62, 1.5], [0.7, 1.62], [0.62, 1.74], [0.46, 1.7], [0.38, 1.4], [0, 1.3]], n: 14, color: IRON }); C.turn({ y: 4.42, z: 2.45, pts: [[0.66, 0], [0.76, 0.06], [0.76, 0.18], [0.64, 0.24]], n: 14, color: BRASS, k: 'brass' }); C.turn({ y: 2.9, z: 1.55, pts: [[0.36, 0], [0.36, 0.3], [0.2, 0.52], [0, 0.58]], n: 12, color: BRASS, k: 'brass' });
  C.box({ y: 2.78, z: 3.12, w: 0.66, h: 0.16, d: 0.6, color: BRASS, k: 'brass' }); C.turn({ y: 3.32, z: 2.9, pitch: P, pts: [[0.42, 0], [0.46, 0.4], [0.5, 0.42], [0.5, 0.5], [0.4, 0.5]], n: 12, color: BRASS, k: 'brass' }); C.turn({ y: 3.32, z: 3.34, pitch: P, pts: [[0.42, 0], [0.24, 0.1], [0, 0.12]], n: 12, color: 0xffe0a0, grad: 0, k: 'glow' });
  // his seat on the boiler, a cushion between two rails
  C.box({ y: 2.86, z: 0.62, w: 1.2, h: 0.26, d: 1.1, r: 0.12, color: 0x5a2f82, k: 'cloth', seg: 2 }); for (const s of [-1, 1]) C.tube({ pts: [[s * 0.8, 2.7, 1.2], [s * 0.82, 3.2, 1.1], [s * 0.82, 3.25, 0.1], [s * 0.8, 2.7, 0]], r: 0.05, seg: 8, n: 5, color: BRASS, k: 'brass' });
  // the cab: low walls, the fire behind its door, a small roof over the front only
  C.box({ y: 1.05, z: -2.15, w: 2.8, h: 0.16, d: 2.9, color: WOOD, k: 'wood' }); for (const s of [-1, 1]) { C.box({ x: s * 1.34, y: 1.1, z: -2.15, w: 0.14, h: 1.05, d: 2.9, color: WINE, k: 'wood' }); C.box({ x: s * 1.34, y: 2.12, z: -2.15, w: 0.24, h: 0.1, d: 3, color: BRASS, k: 'brass' }); C.box({ x: s * 1.42, y: 1.4, z: -2.15, w: 0.04, h: 0.06, d: 2.5, hard: 1, color: BRASS, k: 'brass' }); C.box({ x: s * 1.42, y: 1.9, z: -2.15, w: 0.04, h: 0.06, d: 2.5, hard: 1, color: BRASS, k: 'brass' }); }
  C.box({ y: 1.1, z: -3.55, w: 2.8, h: 0.6, d: 0.14, color: WINE, k: 'wood' }); C.box({ y: 1.68, z: -3.55, w: 2.9, h: 0.1, d: 0.24, color: BRASS, k: 'brass' }); C.box({ y: 1.1, z: -0.78, w: 2.8, h: 1.7, d: 0.16, color: WINE, k: 'wood' }); C.box({ y: 2.78, z: -0.78, w: 2.95, h: 0.12, d: 0.3, color: BRASS, k: 'brass' }); C.box({ y: 1.25, z: -0.88, w: 0.86, h: 0.66, d: 0.08, hard: 1, color: BRASS, k: 'brass' }); C.box({ y: 1.33, z: -0.93, w: 0.62, h: 0.46, d: 0.08, hard: 1, color: 0xff9a3c, grad: 0, k: 'glow' });
  for (const x of [-0.8, 0, 0.8]) C.turn({ x, y: 2.3, z: -0.86, pitch: -P, pts: [[0.2, 0], [0.2, 0.05], [0, 0.06]], n: 10, color: x ? 0xffd890 : 0xfff0d0, grad: 0, k: 'lampglass' }); C.box({ y: 1.2, z: -2.6, w: 1.1, h: 0.66, d: 0.9, r: 0.1, color: 0x2c4a86, k: 'cloth' });
  for (const s of [-1, 1]) { C.box({ x: s * 1.28, y: 0.6, z: 2.35, w: 0.42, h: 0.5, d: 1.15, color: BRASS, k: 'brass' }); }
  const m = C.mesh({ name: 'engine' }), L = makeClay(); L.turn({ pts: [[0.05, 0], [0.05, 0.95], [0, 1]], n: 6, color: 0xb0b0c0, k: 'brass' }); L.ball({ y: 0.92, r: 0.14, n: 8, color: 0xb03038, k: 'wax' }); const lever = L.mesh({ name: 'lever', cast: false }); lever.position.set(-0.85, 1.2, -1.35); m.userData.lever = lever; return m;
}
function waggon(color) {   // low, so that both can look over it
  const C = makeClay({ hard: 0.16 }), IRON = 0x2a1c28, GLASS = 0xffb458; C.box({ y: 0.5, w: 2, h: 0.3, d: 5, color: IRON }); C.box({ y: 0.78, w: 2.6, h: 1.3, d: 4.9, r: 0.14, color, k: 'wood' }); C.box({ y: 0.74, w: 2.74, h: 0.12, d: 5.04, color: BRASS, k: 'brass' }); C.box({ y: 2.02, w: 2.8, h: 0.1, d: 5.1, color: BRASS, k: 'brass' });
  for (const s of [-1, 1]) { for (const z of [-1.8, -0.6, 0.6, 1.8]) { C.box({ x: s * 1.31, y: 1.06, z, w: 0.06, h: 0.82, d: 0.88, hard: 1, color: BRASS, k: 'brass' }); C.box({ x: s * 1.34, y: 1.14, z, w: 0.06, h: 0.66, d: 0.72, hard: 1, color: GLASS, grad: 0, k: 'lampglass' }); } C.box({ x: 0, y: 0.86, z: s * 2.46, w: 0.94, h: 1.08, d: 0.06, hard: 1, color: BRASS, k: 'brass' }); C.box({ x: 0, y: 1.2, z: s * 2.49, w: 0.7, h: 0.62, d: 0.06, hard: 1, color: GLASS, grad: 0, k: 'lampglass' }); C.box({ y: 0.56, z: s * 2.7, w: 0.2, h: 0.18, d: 0.6, hard: 1, color: IRON }); }
  const roof = new THREE.CylinderGeometry(1.5, 1.5, 5.3, 10, 1, false, 0, PI).rotateZ(PI / 2).rotateY(PI / 2); roof.scale(1, 0.26, 1); roof.computeVertexNormals(); C.add(roof, { y: 2.1, color: 0x4a3044, k: 'cloth' });
  // panes of warm light along the middle of the roof, seen from above
  for (const z of [-1.72, -0.58, 0.58, 1.72]) { C.box({ y: 2.36, z, w: 1.12, h: 0.2, d: 0.92, hard: 1, color: BRASS, k: 'brass' }); C.box({ y: 2.4, z, w: 0.92, h: 0.2, d: 0.72, hard: 1, color: GLASS, grad: 0, k: 'lampglass' }); C.box({ y: 2.42, z, w: 0.08, h: 0.2, d: 0.74, hard: 1, color: BRASS, k: 'brass' }); } return C.mesh({ name: 'waggon' });
}
function sheep() { const C = makeClay({ thin: 0.8 }), WOOL = 0xe4d6c2, FACE = 0x3a2836; C.ball({ r: 1.25, sx: 1, sz: 1.3, sy: 0.86, n: 12, color: WOOL, k: 'cloth' }); for (const [x, y, z, r] of [[0.8, 0.5, 0.8, 0.62], [-0.8, 0.5, 0.8, 0.62], [0.9, 0.5, -0.5, 0.66], [-0.9, 0.5, -0.5, 0.66], [0, 1.3, 0.5, 0.66], [0.3, 1.3, -0.6, 0.62], [0, 0.5, -1.3, 0.6]]) C.ball({ x, y, z, r, n: 9, color: WOOL, k: 'cloth' }); C.ball({ y: 0.55, z: 1.62, r: 0.56, sy: 1.05, n: 12, color: FACE, k: 'cloth' }); C.ball({ y: 1.36, z: 1.4, r: 0.42, n: 8, color: WOOL, k: 'cloth' }); for (const s of [-1, 1]) { C.ball({ x: s * 0.68, y: 0.95, z: 1.42, r: 0.24, sx: 1.7, sy: 0.7, n: 7, color: FACE, k: 'cloth' }); C.box({ x: s * 0.22, y: 1.14, z: 2.15, w: 0.24, h: 0.06, d: 0.06, hard: 1, color: 0xffe2c0, k: 'paper' }); C.ball({ x: s * 0.5, y: 0, z: 1.5, r: 0.24, n: 7, color: FACE, k: 'cloth' }); } return C.mesh({ name: 'sheep' }); }

// ---------- on foot: the platform at the start, the stop halfway with its gate, its bells and a red signal
function halfway(G, D, K) {
  const M = K.mag, wall = (x, z, w, d) => G.box({ x, y: 0, z, w, h: 7, d, mesh: false }); wall(-15.4, 18, 0.4, 62); wall(15.4, 18, 0.4, 62); wall(0, -10, 32, 0.4); wall(0, 47.6, 32, 0.4);
  D.g1 = G.gate({ x: 0, y: 0, z: 8, near: 6, wall: 31 }); D.g2 = G.gate({ x: 9.4, y: 0, z: HALT + 5, near: 6, wall: [-7.4, 6.4] });
  D.body = [G.box({ x: 0, y: 0, z: START - 11.4, w: 2.9, h: 4, d: 30.4, mesh: false, cam: false, safe: false })];
  wall(15.9, HALT, 0.4, 44); wall(8, HALT - 18, 17, 0.4); wall(8, HALT + 18.4, 17, 0.4); wall(1.7, HALT + 12, 0.4, 14);
  { const C = lite(); for (const [x, z] of [[4.4, 17], [-4.4, 26], [4.4, 35], [-5.6, 44], [5.8, 45]]) lantern(C, { x, z, s: 1.05, MAG: M, wake: 14, r: 11, k: 1.1 }); for (const [x, z] of [[-13, 20], [13, 28], [-13, 38]]) C.box({ x, z, w: 1.6, h: 0.9, d: 4, r: 0.15, color: 0x6a3a22, k: 'wood' }); K.far(G.add(center(C.mesh({ name: 'platform', cast: false }))), 90); }
  { const C = lite(); for (const [x, z] of [[4, -13], [14, -13], [3.6, 17], [14.4, 17]]) lantern(C, { x, z: HALT + z, s: 1.05, MAG: M, wake: 16, r: 11, k: 1.1 }); house(C, { x: 12.8, z: HALT - 9, w: 6, h: 4.6, d: 5.4, yaw: -PI / 2, color: 0x2c4a86, roof: 0x5a2430 }); C.box({ x: 13, z: HALT + 11, w: 1.4, h: 0.8, d: 3.6, r: 0.15, color: 0x6a3a22, k: 'wood' }); K.far(G.add(center(C.mesh({ name: 'halfway', cast: false }))), 100); G.box({ x: 12.8, y: 0, z: HALT - 9, w: 5.4, h: 5, d: 6, mesh: false }); }
  // the side contest: five bells, one shines, who touches it first gets the point
  const B = [[6, 9], [13, 8.4], [9.6, 11.6], [5.4, 14.6], [12.8, 15]].map(([x, z]) => [x, HALT + z]), C = makeClay({ thin: 0.8 }); for (const [x, z] of B) { C.turn({ x, z, pts: [[0.42, 0], [0.3, 0.12], [0.07, 0.2], [0.07, 1.05]], n: 8, color: BRASS, k: 'brass' }); C.turn({ x, y: 1, z, pts: [[0.44, 0], [0.38, 0.1], [0.26, 0.5], [0.1, 0.62], [0, 0.64]], n: 12, color: 0xe0ac58, k: 'brass' }); } K.far(G.add(C.mesh({ name: 'bells' })), 1e4); const shine = M.glow({ x: 0, y: -50, z: 0, size: 5, color: 0xffd070, k: 0 }), star = M.glow({ kind: 'star', x: 0, y: -50, z: 0, size: 2.6, color: 0xfff0b0, k: 0 }); D.bell = { no: 0, at: 0, sent: -9 };
  const next = () => { const L = D.bell, R = rng(900 + L.no * 13); let i = R.int(5); if (i === L.at) i = (i + 2) % 5; L.at = i; L.t = G.T; const [x, z] = B[i]; shine.move(x, 1.4, z, 5); shine.set(1); star.move(x, 2.3, z, 2.8); star.set(1.3); };
  D.duel = G.duel({ x: 9.4, y: 0, z: HALT + 8.2, name: 'RING THE BELL', how: 'Touch the bell that shines!', secs: 20, start() { D.bell.no = 0; next(); }, end() { shine.set(0); star.set(0); }, update() { const L = D.bell, [x, z] = B[L.at]; for (const w of ['a', 'b']) { const p = G.P[w].pos; if (G.mine(w) && G.T - L.sent > 0.4 && G.T - L.t > 0.2 && Math.hypot(p.x - x, p.z - z) < 0.95) { L.sent = G.T; G.emit('ring', { w, no: L.no }); } } } });
  G.on('ring', ({ w, no }) => { if (!D.duel.on || no !== D.bell.no) return; D.bell.no++; D.duel.add(w); K.snd('bell'); M.puff({ x: B[D.bell.at][0], y: 1.8, z: B[D.bell.at][1] }, { n: 8 }); next(); }); G.on('drive', ({ k }) => { D.k = k; });
}

// ---------- every picture: wheels, smoke, lamps, sheep, bridge
const X4 = new THREE.Object3D(), M4 = new THREE.Matrix4(), v1 = V3();
function looks(G, D, rdt) {
  const M = D.K.mag, T = G.T, v = D.ride ? D.v || 0 : 0, e = D.eng; D.turn = (D.turn || 0) + v * rdt; D.shake = 0;
  let n = 0; const wheel = (m, z, r, y) => { for (const s of [-1, 1]) { X4.position.set(s * 1.02, y, z); X4.rotation.set(D.turn / r, 0, 0); X4.rotation.order = 'YXZ'; X4.rotation.y = 0; X4.scale.set(r, r, r); if (s < 0) { X4.rotation.y = PI; X4.rotation.x = -D.turn / r; } X4.updateMatrix(); D.whl.setMatrixAt(n++, M4.multiplyMatrices(m.matrixWorld, X4.matrix)); } }; for (const m of D.wag) m.updateMatrixWorld(); for (const z of [2.3, 0.4, -1.9]) wheel(e, z, 0.72, 0.62); for (const m of D.wag) for (const z of [-1.6, 1.6]) wheel(m, z, 0.52, 0.42); D.whl.instanceMatrix.needsUpdate = true;
  D.lever.rotation.x = (D.lever.rotation.x || 0) + ((D.k < 0 ? 0.7 : D.k > 0 ? -0.6 : 0) - (D.lever.rotation.x || 0)) * Math.min(1, rdt * 10);
  const at = (x, y, z) => e.localToWorld(v1.set(x, y, z)); at(0, 3.32, 3.6); D.head.move(v1.x, v1.y, v1.z, 5.5); at(0, 1.6, -1.2); D.fire.move(v1.x, v1.y, v1.z, 3.4); D.fire.set(0.6 + 0.2 * Math.sin(T * 9) * Math.sin(T * 5.3)); at(0, 2, 12); M.carry(2, { x: v1.x, y: v1.y, z: v1.z, r: 14, color: 0xffc070, k: 1.25 });
  const last = D.wag[Math.max(0, D.n - 1)], mid = D.wag[Math.min(3, D.n >> 1)]; if (D.n > 0) { M.carry(3, { x: mid.position.x, y: mid.position.y + 1.6, z: mid.position.z, r: 9.5, color: 0xffa850, k: 0.85 }); last.localToWorld(v1.set(0, 1.4, -2.7)); D.tail.move(v1.x, v1.y, v1.z, 2.4); D.tail.set(0.7); } else { M.carry(3, null); D.tail.set(0); }
  // smoke with small lights in it: quicker when it drives
  D.puff = Math.max(0, (D.puff || 0) - rdt * 1.6); D.sm = (D.sm || 0) + rdt * (1.2 + v * 0.75 + D.puff * 24); while (D.sm > 1) { D.sm -= 1; at(0, 4.8, 2.45); M.puff(v1, { n: 1, size: 1.5 + D.puff, up: 3.4 + D.puff * 2, out: 0.5, secs: 1.1, color: D.puff > 0 ? 0xfff0d0 : [0xffb870, 0xc8a0ff, 0xff9ab8][Math.floor(D.turn) % 3] }); }
  D.K.loop('chug', G.playing && v > 0.4 ? cl(v / 9, 0.2, 1) * 0.6 : 0, { rate: 0.6 + v / 12 });
  for (const q of D.sheep) { q.t += rdt; if (q.gone) { const u = cl(q.t / 0.8); q.m.position.set(q.side * 5.6 * u, 0.1 + 3 * Math.sin(u * PI), q.z); q.m.rotation.y = -q.side * PI / 2 * u + (1 - u) * (q.side > 0 ? -1.1 : 2.2); q.glow.set(0); q.m.scale.set(1, 1 + 0.05 * Math.sin(T * 3), 1); } else { q.m.scale.set(1 + 0.025 * Math.sin(T * 1.7), 1 + 0.05 * Math.sin(T * 1.7 + 1), 1); q.glow.move(0.5 * Math.sin(T), 3 + 0.4 * Math.sin(T * 1.3), q.z + 1, 2.6); } }
  const a = (1 - sm(D.bridge)) * 1.12; for (const l of D.leaf) l.rotation.x = l.userData.s < 0 ? -a : a;
  if (D.end && (D.bang = (D.bang || 0) + rdt) > 0.35) { D.bang = 0; M.puff({ x: (Math.random() - 0.5) * 16, y: 9 + Math.random() * 4, z: END + 6 }, { n: 7, size: 1.4, color: HUE[Math.floor(Math.random() * 3)] }); }
}
