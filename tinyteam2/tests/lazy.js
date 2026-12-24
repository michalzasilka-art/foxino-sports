// TINY TEAM 2 · planets 2, 5, 7 ALONE with a child who does NOTHING for a while wherever something is asked (Coder 4, 24 Dec 2026): ?solo=1&level=l5&lesson=a&fast=1&hold=1&q=low
//   (await import('/tinyteam2/tests/lazy.js')).run(TT, 5, 'a')  →  { out: what the friend said and did in each pause, r: is the planet won afterwards }      tests/oneface.js plays between the pauses
const Q = {
  2: (D, G, z) => [['ice wall', () => D.step === 1 && D.pi > 0 && z() > 6], ['first boards', () => D.talk.some((k) => k.state === 'ask')], ['steam', () => D.step === 2 && z() > 40], ['gate', () => D.g.some((g) => g.state === 'ask' && !g.away)]],
  5: (D) => [['first piece', () => !!D.q && D.q.got.filter(Boolean).length === 0], ['second piece', () => !!D.q && D.q.got.filter(Boolean).length === 1], ['gate', () => D.g.some((g) => g.state === 'ask' && !g.away)], ['rings', () => D.ride.ask.state === 'ask']],
  7: (D, G, z) => [['lamp', () => D.step === 2 && D.F.mode === 'rest'], ['first boards', () => D.step === 2 && D.busy() && D.one.n === 0], ['second boards', () => D.step === 2 && D.busy() && D.one.n === 1], ['road', () => D.step === 6 && D.F.mode === 'rest'], ['words', () => D.step === 6 && !!D.two.L && z() > D.P7.two.o.z + 38]] };
export async function run(TT, n = 7, who = 'a', secs = 90) {
  const M = await import('./oneface.js'), G = TT.G, D = G.data, said = [], out = [], s0 = G.say; G.say = (w, t, m) => { said.push(t); return s0(w, t, m); };
  const go = (c) => { let t0 = null; return M.run(TT, n, { who, wrong: 0, get max() { if (c()) t0 = t0 ?? G.T; return t0 != null && G.T > t0 + 0.3 ? -1 : 1200; } }); };
  for (const [t, c] of Q[n](D, G, () => G.P[TT.S.active].pos.z)) { const r = await go(c); if (r.stuck || r.phase !== 'play') return { out, stopped: t, r }; G.bot(TT.S.active, []); said.length = 0; const p0 = TT.S.points, e0 = TT.S.err; G.S.left += secs + 30; for (let i = 0; i < secs * 10; i++) { TT.step(0.1); if (i % 50 === 0) await new Promise((q) => setTimeout(q, 0)); }
    out.push({ at: t, said: [...new Set(said)].join(' / '), points: TT.S.points - p0, err: TT.S.err - e0, step: D.step, a: Math.round(G.P.a.pos.z), b: Math.round(G.P.b.pos.z) }); }
  return { out, r: await go(() => false) };
}
