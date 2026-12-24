// TINY TEAM 2 · planet 5 ALONE in the boat, by a child who does only ONE thing (Coder 4, 24 Dec 2026): ?solo=1&level=l5&lesson=b&fast=1&hold=1&q=low
//   await (await import('/tinyteam2/tests/idle.js')).boat(TT, 'nothing' | 'left' | 'right' | 'middle')   →  what was chosen, when. The stick goes only left and right: the height is the friend's half
export async function boat(T, how) {
  for (let i = 0; i < 160 && !(T.S && T.S.phase === 'play'); i++) await new Promise((r) => setTimeout(r, 250)); const G = T.G, D = G.data, out = []; D.step = 2; D.calm = false; D.ride.board(); let t0 = 0;
  const r = T.IN.read; T.IN.read = (...a) => { r(...a); const b = D.ride.b, w = T.S.active, ask = D.ride.ask.state === 'ask' && b.z > 116; T.IN[w].x = !ask || how === 'nothing' ? 0 : how === 'middle' ? Math.max(-1, Math.min(1, b.x * 0.6)) || 0.3 : how === 'left' ? -1 : 1; T.IN[w].y = 0; };
  let was = ''; for (let n = 0; n < 1200 && D.step < 4; n++) { T.step(0.1); const A = D.ride.ask, k = [A.state, A.shut.map(Number).join(''), D.ride.hoops.filter((h) => h.hit === 1).length].join(' '); if (A.state === 'ask' && !t0) t0 = G.T; if (k !== was) { was = k; out.push(`${G.T.toFixed(1)} ${k} at ${D.ride.b.x.toFixed(1)},${D.ride.b.y.toFixed(1)},${D.ride.b.z.toFixed(0)}`); } if (n % 40 === 0) await new Promise((q) => setTimeout(q, 0)); }
  return JSON.stringify({ how, step: D.step, took: D.ride.ask.took, right: D.ride.ask.q && D.ride.ask.q.correct, err: T.S.err, out });
}
