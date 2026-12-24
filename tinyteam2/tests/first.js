// TINY TEAM 2 · the FIRST VISIT for tests (Coder 2, 24 Dec 2026): a child who does only what the teacher shows, with the hand clock. The bots of the planets do not know the teacher, so this goes first, then solo.js or the bot plays on
//   page: ?solo=1&hold=1&fast=1&teach=1&level=l1&q=low     (await import('/tinyteam2/tests/first.js')).first(TT, { max: 150 })  →  { ok, at, lines: [[second, who, what the teacher said], …], stuck }
//   stuck = the step nothing came of for `calm` seconds. Then the test stops: a child would stand there, too
export async function first(TT, o = {}) {
  const T = TT, G = T.G, S = T.S, calm = o.calm ?? 25, lines = [], place = (q) => { const a = typeof q === 'function' ? q() : q; return a && (a.pos || a.position || a); }, bot = T.bot0 || G.bot, busy = { a: 0, b: 0 }; let last = '', t0 = S.now || 0, t = 0, since = 0, sw = 0;
  const on = () => G.teacher && G.teacher.on; for (let i = 0; i < 20 && !on(); i++) T.step(0.1);
  while (S.phase === 'play' && on() && t < (o.max || 150)) {
    for (const l of [...G.teacher.lanes]) { const w = l.w === 'solo' ? S.active : l.w, s = l.s, p = T.P[w]; if (!s || l.ok) continue; const line = document.querySelector('#tcUi .half.on .line'), said = line && !line.hidden ? line.innerText.replace(/\s+/g, ' ').trim() : '', k = `${l.i} ${w} ${s.show || ''} ${said}`; if (k !== last) { last = k; since = t; lines.push([+t.toFixed(1), w, s.show || (s.at ? 'go' : 'wait'), said]); }
      if (busy[w] > t) continue; const a = place(s.at), d = a ? Math.hypot(a.x - p.pos.x, a.z - p.pos.z) : 0, there = s.ready ? s.ready() : !a || d < ((typeof s.near === 'function' ? s.near() : s.near) || 2);
      if (s.swap && l.w === 'solo') { if (S.active !== s.swap) { T.swap(); sw++; } busy.a = busy.b = t + 0.8; continue; }
      if (s.show === 'stick' && !a) { const f = p.yaw || 0; bot.call(G, w, [{ near: 0.3, max: 2, to: () => ({ x: p.pos.x + Math.sin(f) * 2, z: p.pos.z + Math.cos(f) * 2 }) }]); busy[w] = t + 1; continue; }
      if (s.show === 'jump' && (!s.ready || there)) {   /* (a jump with a place to jump from: walk there first) */ bot.call(G, w, [a ? { near: 0.3, max: 1.3, hop: true, t: 0.4, to: () => place(s.at) || a } : { near: 99, max: 1.2, jump: true, wait: 0.3, to: () => ({ x: p.pos.x + 0.01, z: p.pos.z }) }]); busy[w] = t + 1; continue; }
      if (a && !there) { bot.call(G, w, [{ near: 0.3, max: 0.8, to: () => place(s.at) || a }]); busy[w] = t + 0.5; continue; }
      if (s.show === 'grab') { bot.call(G, w, [{ grab: true, wait: 0.35 }]); busy[w] = t + 1.1; } else if (s.show === 'power') { bot.call(G, w, [{ power: s.hold ? 'hold' : true, wait: s.hold ? 1.5 : 0.4 }]); busy[w] = t + (s.hold ? 1.8 : 1.1); } else if (a) { bot.call(G, w, [{ near: 0.1, max: 0.6, to: () => place(s.at) || a }]); busy[w] = t + 0.5; } }
    T.step(0.1); t += 0.1; if (t - since > calm) break; if (Math.round(t * 10) % 30 === 0) await new Promise((r) => setTimeout(r, 0));
  }
  for (const w of ['a', 'b']) bot.call(G, w, []); const ok = !on(); return { ok: ok && !S.err, err: S.err,   /* (errors of the level that the core caught: one in every picture still lets a planet be won) */ at: +t.toFixed(1), swaps: sw, said: lines.length, lines, stuck: ok ? null : lines[lines.length - 1] };
}
