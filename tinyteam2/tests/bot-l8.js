// TINY TEAM · a bot that plays THE GRUMPY CLOCK for both (tests; split screen, alone with alone.js, or two.html with the hand clock). Coder 2, 23 Dec 2026
//   const B = (await import('/tinyteam2/tests/bot-l8.js')).makeBot({ a: TT, b: TT });      in two.html: { a: TWO.a(), b: TWO.b() }
//   B.step(seconds)  or in two.html  await B.run(seconds, TWO.step)        B.log = what happened      wrong: 0.2 = every fifth door or time is wrong      think: 3 = seconds until he turns the hands      jump: false = he does not jump over the small wheels
const Z = [6, 42, 78], TABLE = [10, 12, 11], X = { h: 2.7, m: -2.7, bell: 0 };
export function makeBot(PAGES, o = {}) {
  const A = PAGES.a, G = A.G, D = () => G.data, log = [], job = { a: null, b: null }, at = (w) => PAGES[w].P[w].pos, set = (w, l, n) => { PAGES[w].G.bot(w, l); job[w] = n; }, idle = (w) => !PAGES[w].busyBot(w), say = (t) => log.push(`${G.T.toFixed(1)} ${t}`), wrong = () => Math.random() < (o.wrong || 0);
  for (const w of ['a', 'b']) { const t = PAGES[w]; if (!t.busyBot) { const left = {}, b0 = t.G.bot; t.G.bot = (x, l) => { left[x] = l.length; const c = l.map((q, i) => ({ ...q, until: () => { if (q.until && !q.until()) return false; left[x] = l.length - i - 1; return true; } })); b0(x, c); }; t.busyBot = (x) => left[x] > 0; } t.G.bot(w, []); }
  const DX = [2.03, 0, -2.03]; let asked = -1, tAsk = 0, done = {}, r0 = -1;
  const table = (r) => Z[r] + TABLE[r], on = (w, r) => at(w).y > [2.9, 0.7, 0.7][r] && Math.abs(at(w).z - table(r)) < 2.9, up = (x, r) => [{ x, z: table(r) - 3.6, near: 0.3 }, { x, z: table(r) - 1.6, near: 0.3, hop: true, max: 3 }];
  const time = () => { const d = D(), r = d.r, f = table(r) + 0.85, st = (k) => ({ x: X[k], z: f, near: 0.25 }), nh = ((d.t.m > 30 ? d.t.h % 12 + 1 : d.t.h) - d.h + 12) % 12, nm = ((d.t.m - d.m + 60) % 60) / 15, id = `${d.r}-${d.n}-${d.tries}`; if (asked !== id) { asked = id; tAsk = G.T; done = {}; say(`time ${d.t.h}:${d.t.m} for ${d.turner}`); } if (G.T - tAsk < (o.think ?? 1)) return;
    const press = (k, n) => Array.from({ length: n }, () => ({ ...st(k), grab: true, wait: 0.3 })), go = (w) => (on(w, r) ? [] : up(X.h, r)); const bad = d.tries === 0 && wrong();
    if (r < 2) { const w = d.turner; if (idle(w) && !done[w]) { done[w] = 1; set(w, [...go(w), ...press('h', nh + (bad ? 1 : 0)), ...press('m', nm), { ...st('bell'), grab: true, wait: 0.4 }], 'time'); } const q = G.other(w); if (idle(q) && !done[q]) { done[q] = 1; set(q, on(q, r) ? [{ x: r ? 4 : -1.2, z: table(r) - 1.6 }] : [], 'wait'); } return; }
    const w = d.turner, q = G.other(w); if (idle(w) && !done[w]) { done[w] = 1; set(w, [...go(w), ...press('h', nh + (bad ? 1 : 0)), { x: 1, z: f - 0.9 }], 'time'); } if (idle(q) && !done[q]) { done[q] = 1; set(q, [...go(q), ...press('m', nm), { x: -1, z: f - 0.9 }], 'time'); } if (done[w] && done[q] && idle(w) && idle(q) && !done.bell) { done.bell = 1; set(q, [{ ...st('bell'), grab: true, wait: 0.4 }], 'bell'); }
  };
  function think() {
    const d = D(); if (!G.playing) return; if (d.r !== r0) { r0 = d.r; }
    // the doors
    for (let k = 0; k < 3; k++) { const g = d.gates[k]; if (g.open) { if (!g.said) { g.said = 1; say(`gate ${k} open`); } continue; } if (k === 0 || (d.r === k - 1 && (d.phase === 'hop' || d.phase === 'wait'))) { const z = [2, 38, 74][k]; if (g.state === 'ask' && !g.away) { const w = G.other(g.reader); if (idle(w) && !g['did' + g.tries]) { g['did' + g.tries] = 1; const c = g.q.correct, i = g.tries === 0 && wrong() ? (c + 1) % 3 : c; set(w, [{ x: DX[i], z: z - 2.2, near: 0.3 }, { x: DX[i], z: z - 0.4, near: 0.2, max: 0.9 }, ...(i === c ? [{ x: DX[i], z: z + 2 }] : [{ x: DX[i], z: z - 2.4 }])], 'gate'); } }
      else for (const w of ['a', 'b']) if (idle(w) && Math.abs(at(w).z - (z - 4)) > 1.5) set(w, at(w).z < z - 8 ? [{ x: w === 'a' ? 5.9 : -5.9, z: Math.min(z - 8, at(w).z + 4) }, { x: w === 'a' ? 5.9 : -5.9, z: z - 9, max: 14 }, { x: w === 'a' ? 1.4 : -1.4, z: z - 4 }] : [{ x: w === 'a' ? 1.4 : -1.4, z: z - 4 }], 'to gate'); return; } }
    const won = (k) => DX[d.gates[k].q ? d.gates[k].q.correct : 1], through = (w, k) => { const z = [2, 38, 74][k]; return at(w).z < z + 1 ? [{ x: won(k), z: z - 2.4 }, { x: won(k), z: z + 2 }] : []; };
    if (d.phase === 'ask') return time(); if (d.phase !== 'go') return;
    if (d.r === 0) {
      if (!d.spring) { if (idle('b') && !d.b1) { d.b1 = 1; set('b', [...through('b', 0), { x: 2, z: 11 }, { x: 2, z: 11.9, near: 0.1 }, { power: true, wait: 0.5 }, { x: 0.4, z: 11.3 }], 'spring'); } if (idle('a') && !d.a1) { d.a1 = 1; set('a', [...through('a', 0), { x: 3, z: 9 }], 'wait'); } return; }
      if (!on('a', 0)) { if (idle('a')) set('a', [{ x: d.spring.x, z: d.spring.z - 1.4 }, { x: d.spring.x, z: d.spring.z, near: 0.3 }, { x: d.spring.x, z: 15.6, near: 0.5, max: 3 }], 'up'); return; }
      if (!on('b', 0) && idle('a') && idle('b')) set('a', [{ x: 1.5, z: 15.2 }, { power: true, wait: 2.2 }], 'rope'); return;
    }
    if (d.r === 1) {
      if (d.ice < 3) { if (idle('b')) set('b', [...through('b', 1), { x: -1, z: 44.2 + d.ice * 1.9, near: 0.15 }, { power: true, wait: 0.6 }], 'ice'); if (idle('a') && !d.a2) { d.a2 = 1; set('a', [...through('a', 1), { x: 2, z: 43 }], 'wait'); } return; }
      const i = d.melt[0] ? 1 : 0; if (idle('a')) { const cross = at('a').z < 50.8 ? [{ x: 0.6, z: 44.4 }, { x: 0.6, z: 50.6 }] : []; set('a', [...cross, ...(on('a', 1) ? [] : up(i ? X.m : X.h, 1).slice(1)), { x: i ? X.m : X.h, z: table(1) - 0.3 }, { power: 'hold', wait: 1.6 }], 'melt'); } if (idle('b') && at('b').z < 50.8) set('b', [{ x: -0.6, z: 44.4 }, { x: -0.6, z: 50.6 }, ...up(-0.6, 1).slice(1)], 'cross'); return;
    }
    const n = d.found[0] ? (d.found[1] ? 2 : 1) : 0;
    if (n < 2 && idle('a')) { const p = n ? { x: -4.6, z: 86 } : { x: 5, z: 80.5 }, to = n ? { x: -9.8, z: 93 } : { x: 9.8, z: 84 }, k = 1.6 / Math.hypot(to.x - p.x, to.z - p.z); set('a', [...through('a', 2), p, ...(d.light ? [] : [{ power: true, wait: 0.3 }]), { x: p.x + (to.x - p.x) * k, z: p.z + (to.z - p.z) * k, near: 0.2 }, { wait: 0.8, max: 1 }], 'light'); }
    if (idle('b')) { if (G.P.b.carry) { const x = G.P.b.carry.data.i ? -3 : 3; set('b', [...up(x, 2), { x: x * 0.8, z: table(2), near: 0.3 }, { grab: true, wait: 0.6 }], 'bring'); } else { const i = d.handle.findIndex((it, j) => d.found[j] && !it.locked && !it.held && !it.data.done); if (i >= 0) set('b', [...(on('b', 2) ? [] : through('b', 2)), i ? { x: -5.6, z: 86 } : { x: 4, z: 82 }, { power: true, wait: 1.3 }], 'magnet'); else if (at('b').z < 77) set('b', [...through('b', 2), { x: 0, z: 81 }], 'in'); } }
    if (n === 2 && idle('a') && !on('a', 2)) set('a', up(1.4, 2), 'up');
  }
  let p0 = 0, q0 = ''; const note = () => { const d = D(), q = `${d.r} ${d.phase}`; if (q !== q0) { q0 = q; say(`room ${q}`); } if (A.S.points !== p0) { p0 = A.S.points; say(`points ${p0}`); } };
  return { log, job, think, step(s) { for (let t = 0; t < s; t += 0.1) { think(); A.step(0.1); note(); } }, async run(s, step) { for (let t = 0; t < s; t += 0.2) { think(); await step(0.2); note(); } } };
}
