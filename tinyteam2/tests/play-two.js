// TINY TEAM · a whole level on two devices (Coder 2, 23 Dec 2026), for the console of two.html?level=l1&mplag=60&hold=1&fast=1 :
//   (await import('/tinyteam2/tests/play-two.js?1')).start({ wrong: 0.2 })  or  start({ level: 'l8' })      then look at  R  : it plays in real time (a delay is a delay), so it runs beside the console
//   R.done = 'result' (both see it), 'time' (too long) or an error · R.diff = every 5 s: time, points, seconds left, order, things of both; `!` where they are not the same
export async function start({ level = 'l1', wrong = 0.2, secs = 240, stop = null } = {}) {
  const { makeBot } = await import(`./bot-${level}.js?${Date.now()}`), a = () => TWO.a(), b = () => TWO.b(), R = window.R = { done: '', diff: [], bad: 0, t: 0 }, B = window.B = makeBot({ a: a(), b: b() }, { wrong });
  const line = () => { const A = a(), C = b(); if (!A || !C || !A.S.level || !C.S.level) return; const it = (t) => t.G.items.filter((i) => i.rest && !i.held).map((i) => `${i.id}${i.mesh.visible ? '' : '-'}${i.pos.x.toFixed(0)},${i.pos.z.toFixed(0)}`).join(' '), k = [A.S.points === C.S.points, Math.abs(A.S.left - C.S.left) < 0.35, A.G.data.k === C.G.data.k, it(A) === it(C)];
    if (k.includes(false)) R.bad++; R.diff.push(`${A.G.T.toFixed(1)} pts ${A.S.points}/${C.S.points} left ${A.S.left.toFixed(1)}/${C.S.left.toFixed(1)} order ${A.G.data.k}/${C.G.data.k}${k.includes(false) ? ` ! ${k.map((x) => (x ? '.' : 'x')).join('')}` : ''}`); };
  (async () => { try { let n = 0; const both = (p) => a().S.phase === p && b().S.phase === p;
    while (!both('result')) { if (n > secs * 10) { R.done = 'time'; break; } if (stop && stop()) { R.done = 'stopped'; break; } if (both('play')) B.think(); await TWO.step(0.1); R.t = ++n / 10; if (n % 50 === 0) line(); }
    if (!R.done) R.done = 'result'; } catch (e) { R.done = e.stack; }
    R.end = [a(), b()].map((t) => t && { phase: t.S.phase, end: t.S.end, err: t.S.err, stars: t.S.stars, asked: t.S.asked, ok: t.S.ok }); R.log = B.log; })();
  return 'started'; }
