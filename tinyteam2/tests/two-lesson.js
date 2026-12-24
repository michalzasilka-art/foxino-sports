// one planet with any lesson on two devices, by the bots (Coder 4): two.html?level=l2&lesson=e&fast=1&hold=1&q=low&mplag=60&w=390&h=600
//   await (await import('/tinyteam2/tests/two-lesson.js')).run('p2', 28000)      once more = goes on where it was
// what it says: how far both are, how often points, step or tasks were not the same half a second later, what the guest was asked, how it ended
export async function run(bot, ms = 20000, o = {}) {
  for (let i = 0; i < 200 && !TWO.ready(); i++) await new Promise((r) => setTimeout(r, 250));
  const a = TWO.a(), b = TWO.b(), at = () => { const f = (t) => [t.S.points, t.G.data && t.G.data.step, (t.G.learned || []).length]; return [f(a), f(b)]; };
  if (!window.B || o.again) { window.B = (await import(`./bot-${bot}.js`)).makeBot({ a, b }, { wrong: o.wrong ?? 0.12, bips: 0, duel: 0, ...o }); window.R = { n: 0, bad: 0, off: 0, list: [] }; }
  const t0 = performance.now(), end = () => a.S.phase !== 'play' && b.S.phase !== 'play';
  while (performance.now() - t0 < ms && !end()) { if (a.S.phase === 'play' && b.S.phase === 'play') B.think(); await TWO.step(0.1); const [x, y] = at(), same = String(x) === String(y); R.off = same ? 0 : R.off + 1; if (R.off === 5) { R.bad++; R.list.push(`${a.G.T.toFixed(1)} ${x} | ${y}`); } R.n++; }
  return JSON.stringify({ T: [a.G.T, b.G.T].map((t) => Math.round(t)), phase: [a.S.phase, b.S.phase], err: [a.S.err, b.S.err], at: at(), bad: R.bad, list: R.list.slice(-6), cards: [a, b].map((t) => (t.G.learned || []).slice(-2).map((d) => `${d.task.full}:${d.ok}`)), log: B.log.slice(-3) });
}
