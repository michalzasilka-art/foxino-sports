// FUTURE KIT · THE FRIEND COMES ALONG (Coder 4, 24 Dec 2026): ALONE one leads one of the two; the other one walks to the same places by himself, so nobody has to go every way twice.
//   import { makeMate } from '/shared/future/mate.js?v=1';
//   build:  D.mate = makeMate(G, { goal: (w) => ({ x, z, stop }) | null, gates: () => D.g, off: () => D.on });      update:  D.mate();
//   goal(w)  where w should go now (the same function that shows the arrows, guide.js)      gates()  word gates: he follows through the door with the right word as soon as the other one is through
//   off()  true = he stays where he is (a ride, a contest)
// He never does a job and never answers a question. As soon as one becomes the other one, his own thumb leads him.
export function makeMate(G, o) {
  let next = 0, was = null; const end = { wait: 0.15 }, to = (x, z, q = {}) => ({ to: () => ({ x, z }), near: 0.4, max: 7, ...q });
  return () => {
    if (G.mode !== 'solo' || !G.playing) return; const w = G.active, m = G.other(w), P = G.P[m], p = P.pos, q = G.P[w].pos; if (was !== w) { if (was) G.bot(w, []); was = w; next = 0; }
    if (G.T < next || P.out || P.pull || P.frozen || (o.off && o.off())) return;
    for (const g of (o.gates && o.gates()) || []) if (g.open && p.z < g.z + 0.4 && p.z > g.z - 24 && q.z > g.z + 0.8) { const x = g.x + [2.03, 0, -2.03][g.q ? g.q.correct : 1]; next = G.T + 5; G.bot(m, [to(x, g.z - 2.6), to(x, g.z + 2), end]); return; }
    const t = o.goal(m); if (!t) return; const d = Math.hypot(t.x - p.x, t.z - p.z), near = (t.stop || 0.8) + 0.3; if (d < near || Math.hypot(t.x - q.x, t.z - q.z) > d + 2) return; next = G.T + 1.2; G.bot(m, [to(t.x, t.z, { near: near - 0.1 }), end]);
  };
}
