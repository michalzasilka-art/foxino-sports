// TINY TEAM 2 · does the friend live? (Coder 4, 24 Dec 2026; rule 2 of CLEAR-AND-ALIVE.md)   ?solo=1&level=l1&lesson=b&hold=1&q=low (&fast=1 = without the teacher)
//   (await import('/tinyteam2/tests/alive.js')).run(TT, 1, { who: 'a', wrong: 0.1, max: 400 })   ->   { phase, at, err, rows: [{ k, secs, metres, still, long, idle }], worst: [[second, length, state, where]] }
//   long = the longest time he stood (slower than 0.25 m/s) · idle = the longest time without anything one can see: no step, no jump, no short move of his body, no job (a handle, a seat, a plate: `busy`)
import { run as one } from './oneface.js';
export async function run(TT, n, o = {}) {
  const T = TT, S = T.S, G = T.G, st = T.step, rows = [], worst = [], cover = { s: 0, all: 0 }; let last = null, r = null, id = 0, seq = null;
  const D = () => G.data, key = () => [D().k ?? '', D().step ?? '', D().fin ? 'fin' : ''].join('|');
  const row = () => { const k = key(); if (!r || r.k !== k) rows.push((r = { k, secs: 0, metres: 0, still: 0, long: 0, idle: 0, sl: 0, il: 0 })); return r; };
  const watch = (dt) => { if (S.phase !== 'play') return; const w = S.active, m = w === 'a' ? 'b' : 'a', p = T.P[m], q = p.pos, f = T.FIG[m]; if (last && last.m === m && !S.film) { const c = row(), d = Math.hypot(q.x - last.x, q.z - last.z), v = d / dt; c.secs += dt; if (d < 3) c.metres += d;
      if (v < 0.25) { c.still += dt; c.sl += dt; if (c.sl > c.long) c.long = c.sl; } else c.sl = 0;
      const does = v >= 0.25 || !p.ground || p.pull || p.held || p.out || f.pose || (f.q && f.q.n !== seq) || (f.q && f.q.t < 3) || G.busy(m); if (does) { if (c.il > 3.9) worst.push([Math.round(G.T), +c.il.toFixed(1), key(), [q.x, q.y, q.z].map((x) => x.toFixed(1)).join()]); c.il = 0; } else { c.il += dt; if (c.il > c.idle) c.idle = c.il; } seq = f.q && f.q.n;
      // is he between the lens and the answers? (an open gate of words)
      const g = G._gates.find((x) => x.state === 'ask' && !x.away); if (g) { cover.all += dt; const a = T.P[w].pos, vx = g.x - a.x, vz = g.z - a.z, L = Math.hypot(vx, vz) || 1, u = ((q.x - a.x) * vx + (q.z - a.z) * vz) / L, e = Math.abs((q.x - a.x) * vz - (q.z - a.z) * vx) / L; if (u > 0.3 && u < L && e < 1 + 2 * u / L) cover.s += dt; } } last = { m, x: q.x, z: q.z }; };
  T.step = (s) => { for (let t = 0; t < s - 1e-9; t += 0.1) { const d = Math.min(0.1, s - t); st.call(T, d); watch(d); } }; let e; try { e = await one(T, n, { wrong: 0.1, max: 400, ...o }); } finally { T.step = st; }
  const R = (x) => +x.toFixed(1); return { phase: e.phase, at: e.at, points: e.points, err: e.err, stuck: e.stuck, waits: e.waits, long: R(Math.max(...rows.map((x) => x.long))), idle: R(Math.max(...rows.map((x) => x.idle))), cover: `${R(cover.s)} of ${R(cover.all)} s`, rows: rows.filter((x) => x.secs > 1).map((x) => `${x.k}: ${R(x.secs)} s, ${R(x.metres)} m, stands ${R(x.still)}, longest ${R(x.long)}, idle ${R(x.idle)}`), worst };
}
