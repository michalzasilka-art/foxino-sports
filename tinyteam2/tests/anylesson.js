// one planet with any lesson, by the bots, in one page (…index.html?split=1&level=l2&fast=1&hold=1&q=low):   await (await import('/tinyteam2/tests/anylesson.js')).run('p2', 'e')      once more = goes on where it was
import { mock } from './mocklesson.js?v=1';
export async function run(bot, lesson, ms = 20000, o = {}) {
  const TT = window.TT; for (let i = 0; i < 120 && !(TT && TT.S && TT.S.phase === 'play'); i++) await new Promise((r) => setTimeout(r, 250));
  if (!window.B || o.again) { window.LES = TT.G.task && !o.mock && new URLSearchParams(location.search).has('lesson') ? 'the core' : await mock(TT, lesson, o); window.B = (await import(`./bot-${bot}.js`)).makeBot({ a: TT, b: TT }, { wrong: o.wrong ?? 0.12, bips: 0, duel: 0, ...o }); }
  if (ms <= 0) return LES; const r = B.whole(ms), G = TT.G; return JSON.stringify({ lesson: LES, T: Math.round(TT.S.T || G.T), ph: TT.S.phase, step: G.data && G.data.step, err: TT.S.err, late: r && r.late, made: (G.mockMade || []).map((t) => `${t.shape}:${t.type}: ${JSON.stringify(t.ask || '')} -> ${t.shape === 'build' ? t.want.join('|') : t.shape === 'pick' ? t.give.map((g) => (g.ok ? '*' : '') + g.t).join(' / ') : t.pairs.map((p) => Object.values(p.a)[0] + '=' + Object.values(p.b)[0]).join(' / ')}`), done: G.mockDone || G.learned, log: (B.log || []).slice(-4) }, null, 1);
}
