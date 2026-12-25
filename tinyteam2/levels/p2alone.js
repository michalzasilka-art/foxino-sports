// TINY TEAM 2 · planet 2 · ALONE (Coder 4, 24 Dec 2026): the friend comes along by himself. Before, one had to walk every way twice, once with each of the two, and nothing told him so.
// One stays who one is, from the first handle to the end. What needs the other one's ray (the lava, the ice walls, the steam, the water) the friend does by himself about a second after one stands before it.
//   const go = makeAlone(G, D);   go()  in every update
// He never does a word and never opens a door.

import { puffTo } from '/shared/future/mate.js?v=7';
const S = { a: 1, b: -1 };

export function makeAlone(G, D) {
  let next = 0, id = '', was = 'a', home = null, step0 = -1; const cold = () => D.tg.pool.until - G.T, wet = () => D.tg.jet.until - G.T, ice = () => D.tg.stairs.until - G.T, to = (x, z, q = {}) => ({ to: () => ({ x, z }), near: 0.4, max: 7, ...q }), end = { wait: 0.15 };
  const send = (o, name, l, pause = 1) => { if (id === name && G.T < next + 5) return; id = name; next = G.T + pause; const e = l[l.length - 1].to(); home = { x: e.x, z: e.z, r: /^(door|gate)/.test(name) ? 1 : 1.7 }; G.bot(o, [...l, end]); };
  // where he goes now: null = he stays where he is
  function way(w, o) {
    const p = G.P[o].pos, q = G.P[w].pos, s = S[o];
    if (D.step === 1 && !D.ready) {
      if (o === 'b') { if (D.walls[0].gone && D.walls[1].gone && p.z < 26 && q.z > 17) return ['b2', [...(p.z < 14 ? [to(-8.5, 14.7)] : []), to(-8.5, 24.8), to(-6.6, 27)]]; if (D.walls[0].gone && p.z < 20 && q.z > 17) return ['b1', [to(-8.5, 14.7), to(-8.5, 21)]]; }
      else if (p.z < 25 && cold() > 5) return ['a1', [...(p.z < 14 ? [to(8.5, 14.7)] : []), to(8.5, 26.3), to(6.6, 27)]];
      return null; }
    if (D.step === 2 && !D.raft.on) {
      if (D.raft.done) return p.z < 101.5 && q.z > 100 ? ['off', [to(s * 2, 102.6)]] : p.z < 105 && q.z > 102.4 ? ['word2', [to(s * 9, 103), to(s * 7.4, 106.4)]] : null;
      if (p.y < 4.7 && p.z < 46.5) return q.z > 33 ? ['ramp', [...(p.z < 34 && p.x * s < 3 ? [to(p.x, 31), to(s * 7.5, 31)] : []), ...(p.z < 38 ? [to(s * 7.5, 38.6)] : []), to(s * 7.5, 47.6), to(s * 8.5, 49.8)]] : null;
      if (p.y < 4.7 && p.z < 57.5 && p.z > 46.5 && q.y > 4.7 && q.z > 57.5 && !D.on[o]) { let did = false; return ['up', [{ max: 1, wait: 0.9, near: 99, to: () => { if (!did) { did = true; puffTo(G, o, { x: s * 8.5, y: 5.25, z: 57 }); } return G.P[o].pos; } }]]; }   /* (the player is up already: he comes up by himself, nobody goes back for him) */
      if (p.y < 4.7 && p.z < 57.5) return o === 'b' ? (wet() > 3.5 ? ['water', [to(-8.5, 50.6), to(-8.5, 53, { max: 3 }), { to: () => p, max: 4, until: () => p.y > 5.4 || wet() < 0 }, to(-8.5, 56.8, { max: 4 })]] : null) : (ice() > 5 ? ['stairs', [to(8.5, 50.4), ...[52, 53.3, 54.4, 56.6].map((z) => to(8.5, z, { hop: true, max: 4 }))]] : null);
      if (!D.g[0].open) return p.z < 57.8 && q.y > 4.7 && q.z > 55 ? ['gate', [to(s * 8, 60.6), to(s * 2.5, 60.6)]] : null;
      return p.z < 68 && q.z > 61 ? through(D.g[0], s, [to(s * 1.4, 66), to(s * 1.4, 70)]) : null; }
    if (D.step === 3) return Math.abs(p.x - s * 7.5) > 1.6 || p.z < 111.5 ? ['race', [...(p.x * s < 3 ? [to(p.x, 102.8), to(s * 7, 102.8)] : []), to(s * 7.5, 112.6)]] : null;
    if (D.step === 4 && !D.over) return !D.g[1].open ? (p.z < 186.4 ? ['gate2', [to(s * 2.4, 187.4)]] : null) : p.z < 192 && q.z > 190 ? through(D.g[1], s, []) : null;
    return null;
  }
  // what his ray does now for the one who is played: { t: the target, say }. In the first lesson one thing after the other
  const SAYS = { pool: 'freezes the lava!', wall0: 'melts the ice!', wall1: 'melts the ice!', stairs: 'freezes the steam!', jet: 'heats the water!' }, seen = { id: '', t: 0 };
  function ray(w, o) {
    const p = G.P[w].pos, q = G.P[o].pos, first = D.teach.on; let id = null; if (o === 'a' && D.step === 1 && q.z > 15.6 && q.z < 25) return null;   // (he runs over the ice just now. The same line as in way(): between 25 and 25.4 he neither ran nor melted anything)
    if (D.step === 1 && !D.ready) { if (w === 'a') { if (p.z > 8 && p.z < 25 && cold() < 3 && !(first && !D.walls[0].gone)) id = 'pool'; } else if (p.z > 8 && !(first && cold() < 0 && q.z < 25)) id = p.z < 18.4 && !D.walls[0].gone ? 'wall0' : p.z > 17 && p.z < 24.6 && D.walls[0].gone && !D.walls[1].gone ? 'wall1' : null; }
    else if (D.step === 2 && !D.raft.on && !D.raft.done && p.y < 4.7 && p.z > 46.5 && p.z < 57.5) id = w === 'a' ? (ice() < 4 ? 'stairs' : null) : wet() < 3 ? 'jet' : null;
    if (id !== seen.id) { seen.id = id; seen.t = G.T; } return id && D.tg[id]; }
  function shine(w, o, t, grip = false) {
    const at = () => G.P[o].pos, q = at(), s = S[o], done = () => (t.last ? t.until - G.T > (D.calm ? 40 : t.last - 2.2) : !t.when()), l = []; if (Math.hypot(t.x - q.x, t.z - q.z) - t.r > t.far - 0.2 || Math.abs(t.y - q.y) > 4.6) { if (D.step === 0) l.push(to(s * 3.4, 0.6)); else if (D.step === 1 && q.z < 15.6) l.push(to(s * 8.5, 14.6)); else if (D.step === 2 && q.y < 4.7 && q.z > 46) l.push(to(s * 8.5, 49.8)); else if (D.step === 2 && q.y > 4.7) l.push(to(s * 2.5, 59.4)); else return false; }
    G.bot(o, [...l, { near: 0.1, max: 1, to() { this.s0 = this.s0 ?? G.T; const p = at(), d = Math.hypot(t.x - p.x, t.z - p.z) || 1; return G.T - this.s0 > 0.24 ? p : { x: p.x + (t.x - p.x) / d * 0.8, z: p.z + (t.z - p.z) / d * 0.8 }; } }, { power: 'hold', near: 99, to() { this.s0 = this.s0 ?? G.T; this.wait = done() || G.T - this.s0 > 3.5 ? 0 : 99; return at(); } }, end]);
    if (!grip) G.say(w, `{${o}} ${SAYS[t.id]}`, 1800); next = G.T + 2.6; id = 'ray'; return true; }
  const through = (g, s, l) => { const x = g.x + [2.03, 0, -2.03][g.q ? g.q.correct : 1]; return ['door' + g.z, [to(x, g.z - 2.6), to(x, g.z + 1.6), ...l]]; };
  const go = () => {
    if (G.mode !== 'solo' || !G.playing) return; const w = G.active, o = G.other(w), run = D.race.state === 'run'; if (was !== w) { was = w; next = 0; G.bot(w, []); }   /* (he is the other one now: his own thumb leads him) */
    if (run) { if (!D.race.ray) D.race.ray = true; D.on[o] = !D.race.fin[o]; return; } if (D.race.ray) { D.race.ray = false; D.on.a = D.on.b = false; G.pose('a', ''); G.pose('b', ''); }
    if (D.go || D.over || D.race.state === 'count' || G.T < next) return;
    if (D.pi === 0) { if (D.grip[o] && !D.grip[w] && !D.on[o]) { if (!shine(w, o, D.tg[o === 'a' ? 'gb' : 'ga'], true)) next = G.T + 1; return; } }
    { const t = ray(w, o); if (t && G.T - seen.t > (t.until > G.T ? 0.2 : 1.1) && G.P[o].ground && shine(w, o, t)) return; }
    // one of them holds: the other one comes to his handle
    if (D.ready) { const r = D.ring(o), p = G.P[o].pos; if (D.hold[w] && !D.hold[o] && r && Math.abs(p.y - r.y) < 1.2 && Math.hypot(p.x - r.x, p.z - r.z) < 22 && !(D.step === 4 && p.z < D.g[1].z + 0.5)) { next = G.T + 3; G.bot(o, [...(D.step === 0 && p.z > 1.6 && p.x * S[o] < 1.6 ? [to(p.x, 1), to(S[o] * 2.4, 1)] : []) /* (round the end of the canal, never through it) */, ...(D.step === 1 && p.z < 26.5 && p.x * S[o] > 2 ? [to(S[o] * 8.4, 27.2)] : []) /* (the lava and the ice reach far to the side there) */, { to: () => D.ring(o) || p, near: 0.7, max: 6, grab: true, wait: 0.4 }, end]); return; } if (D.step !== 4) return; }
    const l = way(w, o); if (l) send(o, l[0], l[1]);
  };
  // where he waits: at the end of his own way, until a new part begins (mate.js: makeAlive)
  go.home = () => { if (D.step !== step0) { step0 = D.step; home = null; } const r = D.ready && D.ring(G.other(G.active)); if (r) return { x: r.x, z: r.z - 0.6, r: 1.5 }; return D.step === 1 || D.step === 2 || D.step === 4 ? home : null; };
  return go;
}
