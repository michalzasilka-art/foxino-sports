// CLASS RACE on the new Mountain Bike, the teacher's board (22 Dec 2026, C1). Opened by /sports/mtbclass/host.html?mtbclass=new in a frame: /sports/snow/index.html?sport=mtb&cast=1&mtb=new.
// STEP 1 (this file now): it listens to the phones, works out the places (clsline.js), sends them back once a second and ends the race. STEP 2: the picture (riders, cameras, leaderboard, podium).
// Messages, as in the other class games: from the page { cast: 'players' | 'st' | 'gone' | 'back' | 'seed' | 'packs' | 'go' | 'end' | 'again' }, to the page { cast: 'ready' | 'models' | 'pos' | 'done' }.
import { makeLine } from './clsline.js?v=1';

const post = (m) => { try { if (window.parent !== window) window.parent.postMessage(m, '*'); } catch (e) { /* gone */ } };

export async function start(E, X) {
  const C = X.C, L = makeLine({ start: C.start.riders, finish: C.finish.s, questions: C.jumps.length + C.forks.length }), B = { L, phase: 'grid', homeT: 0, tick: 0 };
  const models = () => post({ cast: 'models', n: L.R.size, of: L.R.size, ok: true });
  const say = () => { const A = L.order(); post({ cast: 'pos', n: A.length, list: A.map((r) => [r.id, r.place, L.progress(r), 1, r.rider, r.i]) }); };
  const end = () => { if (B.phase !== 'race') return; B.phase = 'done'; say(); post({ cast: 'done', list: L.results() }); };
  const second = (dt) => { if (B.phase !== 'race') return; say(); B.homeT = L.check() ? B.homeT + dt : 0; if (B.homeT > 3) end(); };
  addEventListener('message', (e) => {
    if (e.source !== window.parent) return; const m = e.data; if (!m || typeof m !== 'object') return;
    if (m.cast === 'players') { const ids = new Set(m.list.map((p) => p.id)); for (const p of m.list) L.add(p); for (const r of [...L.R.values()]) if (!ids.has(r.id)) { if (B.phase === 'grid') L.remove(r.id); else r.gone = true; } models(); }
    else if (m.cast === 'st') { if (B.phase === 'race') L.state(m.id, m.st); }
    else if (m.cast === 'gone') { if (B.phase === 'grid') L.remove(m.id); else L.lost(m.id); }
    else if (m.cast === 'back') L.back(m.id);
    else if (m.cast === 'seed') B.seed = m.seed >>> 0;
    else if (m.cast === 'go') { L.reset(); B.phase = 'race'; B.homeT = 0; }
    else if (m.cast === 'end') end();
    else if (m.cast === 'again') { B.phase = 'grid'; L.reset(); }
  });
  // (a page in the background draws no frames: the places and the end go on from here)
  let seen = performance.now(); setInterval(() => { const t = performance.now(), dt = Math.min(5, (t - seen) / 1000); seen = t; second(dt); }, 1000);
  B.update = () => {}; window.CAST2 = B; post({ cast: 'ready' }); return B;
}
