// TINY TEAM 2 · planet 2 · ALONE (Coder 4, 24 Dec 2026): the friend comes along by himself. Before, one had to walk every way twice, once with each of the two, and nothing told him so.
// One stays who one is. One changes only when the other one's ray is needed (the lava, the steam); the card says so ("Be PIX!").
//   const go = makeAlone(G, D);   go()  in every update
// He never does a word, never opens a door and never uses his ray for a task, except for: the first handle (he answers the help), and the race (his ray is always on).

const S = { a: 1, b: -1 };

export function makeAlone(G, D) {
  let next = 0, id = '', was = 'a'; const cold = () => D.tg.pool.until - G.T, wet = () => D.tg.jet.until - G.T, ice = () => D.tg.stairs.until - G.T, to = (x, z, q = {}) => ({ to: () => ({ x, z }), near: 0.4, max: 7, ...q }), end = { wait: 0.15 };
  const send = (o, name, l, pause = 1) => { if (id === name && G.T < next + 5) return; id = name; next = G.T + pause; G.bot(o, [...l, end]); };
  // where he goes now: null = he stays where he is
  function way(w, o) {
    const p = G.P[o].pos, q = G.P[w].pos, s = S[o];
    if (D.step === 1 && !D.ready) {
      if (o === 'b') { if (D.walls[0].gone && D.walls[1].gone && p.z < 26 && q.z > 17) return ['b2', [...(p.z < 14 ? [to(-8.5, 14.7)] : []), to(-8.5, 24.8), to(-6.6, 27)]]; if (D.walls[0].gone && p.z < 20 && q.z > 17) return ['b1', [to(-8.5, 14.7), to(-8.5, 21)]]; }
      else if (p.z < 25 && cold() > 5) return ['a1', [...(p.z < 14 ? [to(8.5, 14.7)] : []), to(8.5, 26.3), to(6.6, 27)]];
      return null; }
    if (D.step === 2 && !D.raft.on) {
      if (D.raft.done) return p.z < 101.5 && q.z > 100 ? ['off', [to(s * 2, 102.6)]] : p.z < 105 && q.z > 102.4 ? ['word2', [to(s * 9, 103), to(s * 7.4, 106.4)]] : null;
      if (p.y < 4.7 && p.z < 46.5) return q.z > 35 ? ['ramp', [...(p.z < 34 && p.x * s < 3 ? [to(p.x, 31), to(s * 7.5, 31)] : []), to(s * 7.5, 38.6), to(s * 7.5, 47.6), to(s * 8.5, 49.8)]] : null;
      if (p.y < 4.7 && p.z < 57.5) return o === 'b' ? (wet() > 3.5 ? ['water', [to(-8.5, 50.6), to(-8.5, 53, { max: 3 }), { to: () => p, max: 4, until: () => p.y > 5.4 || wet() < 0 }, to(-8.5, 56.8, { max: 4 })]] : null) : (ice() > 5 ? ['stairs', [to(8.5, 50.4), ...[52, 53.3, 54.4, 56.6].map((z) => to(8.5, z, { hop: true, max: 4 }))]] : null);
      if (!D.g[0].open) return p.z < 57.8 && q.y > 4.7 && q.z > 55 ? ['gate', [to(s * 8, 60.6), to(s * 2.5, 60.6)]] : null;
      return p.z < 68 && q.z > 61 ? through(D.g[0], s, [to(s * 1.4, 66), to(s * 1.4, 70)]) : null; }
    if (D.step === 3) return Math.abs(p.x - s * 7.5) > 1.6 || p.z < 111.5 ? ['race', [...(p.x * s < 3 ? [to(p.x, 102.8), to(s * 7, 102.8)] : []), to(s * 7.5, 112.6)]] : null;
    if (D.step === 4 && !D.over) return !D.g[1].open ? (p.z < 186.4 ? ['gate2', [to(s * 2.4, 187.4)]] : null) : p.z < 192 && q.z > 190 ? through(D.g[1], s, []) : null;
    return null;
  }
  const through = (g, s, l) => { const x = g.x + [2.03, 0, -2.03][g.q ? g.q.correct : 1]; return ['door' + g.z, [to(x, g.z - 2.6), to(x, g.z + 1.6), ...l]]; };
  return () => {
    if (G.mode !== 'solo' || !G.playing) return; const w = G.active, o = G.other(w), run = D.race.state === 'run'; if (was !== w) { was = w; next = 0; G.bot(w, []); }   /* (he is the other one now: his own thumb leads him) */
    if (run) { if (!D.race.ray) D.race.ray = true; D.on[o] = !D.race.fin[o]; return; } if (D.race.ray) { D.race.ray = false; D.on.a = D.on.b = false; G.pose('a', ''); G.pose('b', ''); }
    if (D.go || D.over || D.race.state === 'count' || G.T < next) return;
    if (D.pi === 0) { if (D.grip[o] && !D.grip[w] && !D.on[o]) { next = G.T + 2.5; G.bot(o, [{ wait: 0.5 }, { power: 'hold', wait: 1.6 }, end]); return; } }
    // one of them holds: the other one comes to his handle
    if (D.ready) { const r = D.ring(o), p = G.P[o].pos; if (D.hold[w] && !D.hold[o] && r && Math.abs(p.y - r.y) < 1.2 && Math.hypot(p.x - r.x, p.z - r.z) < 22 && !(D.step === 4 && p.z < D.g[1].z + 0.5)) { next = G.T + 3; G.bot(o, [{ to: () => D.ring(o) || p, near: 0.7, max: 6, grab: true, wait: 0.4 }, end]); return; } if (D.step !== 4) return; }
    const l = way(w, o); if (l) send(o, l[0], l[1]);
  };
}
