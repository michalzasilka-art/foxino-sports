// TINY TEAM · one player who is both (ALONE): takes the jobs a two-player bot gives out and does them one after the other, with a swap in between (tests, hand clock). Coder 2, 23 Dec 2026
//   const { makeAlone } = await import('/tinyteam2/tests/alone.js'); const A = makeAlone(TT, { swap: 0.6, read: 3, choose: 4 });
//   const B = (await import('/tinyteam2/tests/bot-l1.js')).makeBot({ a: TT, b: TT }, { wrong: 0.2 });      (first makeAlone, then the bot)
//   await A.play(B)   plays until the level is over → { points, left, swaps, late, stars }
// skip = after so many seconds a bare waiting step is left out when the other one has nothing to do
// swap = the seconds a child needs after a swap, read = for a new order (it is on the card of one, the things are seen by the other), choose = for a word gate
export function makeAlone(T, o = {}) {
  T.bot0 = T.bot0 || T.G.bot; const G = T.G, real = T.bot0.bind(G), Q = { a: [], b: [] }, other = (w) => (w === 'a' ? 'b' : 'a'), out = { swaps: 0, log: [] }; let fed = null, pause = 0, wait = 0, k = -1, asked = 0;
  T.busyBot = (w) => Q[w].length > 0;
  G.bot = (w, l) => { Q[w] = l.map((x) => ({ ...x })); if (fed && fed.w === w) { real(w, []); fed = null; } wait = 0; };
  const change = () => { const w = T.S.active; if (fed) { real(w, []); fed = null; } T.swap(); out.swaps++; pause = Math.max(pause, o.swap ?? 0.6); wait = 0; };
  // one tenth of a second
  const tick = () => {
    const S = T.S, D = G.data, w = S.active, n = other(w); if (S.phase !== 'play') return;
    const K = D.k ?? (D.t ? `${D.r}.${D.n}` : null); if (K != null && K !== k) { k = K; pause += o.read ?? 3; out.log.push(`${G.T.toFixed(0)} s: order ${k}, ${S.points} points`); } if (S.asked > asked || G._gates.filter((g) => g.state === 'ask' && !g.away).length > (tick.g || 0)) pause += o.choose ?? 4; asked = S.asked; tick.g = G._gates.filter((g) => g.state === 'ask' && !g.away).length;
    if (pause > 0) { pause -= 0.1; if (fed) { real(fed.w, []); fed = null; } return; }
    const s = Q[w][0]; if (!s) { if (Q[n].length) change(); return; }
    if (!s.did && !fed && s.grab && s.until && s.until()) { Q[w].shift(); return; }   // (the partner came and lifted it by himself: a second GRAB would put it down again)
    if (!s.did && !fed) { const c = { ...s }; delete c.until; real(w, [c]); fed = { w, s }; wait = 0; }
    if (fed && G.botDone) { s.did = true; fed = null; }
    if (s.did) { if (!s.until || s.until()) { Q[w].shift(); wait = 0; return; } }
    if (s.until && !s.until()) { wait += 0.1; if (o.skip && wait > o.skip && !Q[n].length && !s.to && !s.grab && !s.power) { Q[w].shift(); wait = 0; return; }   /* (a bot that lets the other one go first at a door: alone nobody comes) */ if (wait > 0.8 && Q[n].length) { change(); return; } if (wait > 14) { out.log.push(`${G.T.toFixed(0)} s: gave up waiting (${w})`); Q[w] = []; wait = 0; } }
  };
  return Object.assign(out, { Q, tick, async play(B, max = 400) { const t0 = performance.now(); let n = 0; while (T.S.phase === 'play' && G.T < max) { B.think(); tick(); T.step(0.1); if (++n % 40 === 0) await new Promise((r) => setTimeout(r, 0)); } return { points: T.S.points, at: +G.T.toFixed(1), left: +T.S.left.toFixed(1), swaps: out.swaps, late: T.S.botLate || 0, asked: T.S.asked, ok: T.S.ok, err: T.S.err, phase: T.S.phase, stars: T.S.level && T.S.level.stars.filter((x) => T.S.points >= x).length, took: Math.round((performance.now() - t0) / 1000), log: out.log.slice(-14) }; } });
}
