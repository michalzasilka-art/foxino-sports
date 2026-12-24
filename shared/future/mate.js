// FUTURE KIT · THE FRIEND (Coder 4, 24 Dec 2026). ALONE one leads one of the two; the other one is a helper: he comes along by himself, does his own half visibly, and nothing ever waits for a change of faces.
//   import { makeMate, go, makeLazy, tipGate } from '/shared/future/mate.js?v=4';
//
// 1  HE COMES ALONG      build:  D.mate = makeMate(G, { goal, gates, off });      update:  D.mate();
//      goal(m)   where m should go now, { x, z, stop } or null (the same function that shows the arrows, guide.js)      gates()  word gates: he follows through the door with the right word as soon as the other one is through
//      off()     true = he stays where he is (a ride, a contest)      left far behind: the level says  along: true  or  along(G, m)  (core.js), then a small puff brings him
// 2  HE DOES HIS HALF    the level has  friend(G, m, still)  (core.js):  return { id: 'plate', do: [...go(G, m, plate), { wait: 0.5 }], say: 'I press it!' };      null = nothing to do for him now
//      go(G, m, place, { near, max, hop })  =  steps for G.bot: he walks there (hop: jumps over gaps); is he not there after `max` seconds (4), a puff brings him. So no job can fail because of the way.      place = { x, z, y? } or a function
// 3  NOTHING STANDS STILL    makeLazy and tipGate, below
// He never answers a question. As soon as one becomes the other one, his own thumb leads him.
const flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export function puffTo(G, m, v) {
  const p = G.P[m]; if (!v || p.out || p.frozen || p.held || p.pull) return false; let y = v.y; if (y == null) { const f = G.W.floor(v.x, Math.max(p.pos.y, G.P[G.other(m)].pos.y) + 0.6, v.z, 0); if (!f) return false; y = f.y; }
  G.fx.dust(p.pos.clone(), 1); p.pos.set(v.x, y + 0.04, v.z); p.vel.set(0, 0, 0); p.ground = false; p.air = 1; p.so = null; p.safe.copy(p.pos); if (p.snaps) p.snaps.length = 0; p.yaw = v.yaw ?? G.P[G.other(m)].yaw; if (G.FIG[m].cut) G.FIG[m].cut(); G.fx.dust(p.pos.clone(), 1); G.snd.play('pop'); return true;
}
export const go = (G, m, place, q = {}) => { const v = () => (typeof place === 'function' ? place() : place), near = q.near ?? 0.4; return [{ near, max: q.max ?? 4, hover: !!q.hop, to: v },
  { near: 99, wait: 0.05, to() { if (!this.did) { this.did = true; const t = v(), p = G.P[m].pos; if (flat(t, p) > near + 0.5 || (t.y != null && Math.abs(t.y - p.y) > 1)) puffTo(G, m, t); } return G.P[m].pos; } }]; };
export function makeMate(G, o) {
  let next = 0, was = null; const end = { wait: 0.15 }, to = (x, z, q = {}) => ({ to: () => ({ x, z }), near: 0.4, max: 7, ...q });
  return () => {
    if (G.mode !== 'solo' || !G.playing) return; const w = G.active, m = G.other(w), P = G.P[m], p = P.pos, q = G.P[w].pos; if (was !== w) { if (was) G.bot(w, []); was = w; next = 0; }
    if (G.T < next || P.out || P.pull || P.frozen || (o.off && o.off())) return;
    for (const g of (o.gates && o.gates()) || []) if (g.open && p.z < g.z + 0.4 && p.z > g.z - 24 && q.z > g.z + 0.8) { const x = g.x + [2.03, 0, -2.03][g.q ? g.q.correct : 1]; next = G.T + 5; G.bot(m, [to(x, g.z - 2.6), to(x, g.z + 2), end]); return; }
    const t = o.goal(m); if (!t) return; const d = Math.hypot(t.x - p.x, t.z - p.z), near = (t.stop || 0.8) + 0.3; if (d < near || Math.hypot(t.x - q.x, t.z - q.z) > d + 2) return; next = G.T + 1.2; G.bot(m, [to(t.x, t.z, { near: near - 0.1 }), end]);
  };
}
// ALONE: no job may stand still for ever.   D.lazy = makeLazy(G, () => key, [[20, again], [40, help]]);   update: D.lazy();
//   key()  a text that is another one as soon as something has gone on (points, step, tries …), or null = nothing to wait for now (a ride, a film)      again() after 20 s: the teacher shows the way once more      help() after 40 s: the friend does it. Then it begins anew
//   Does help() return a place { x, z, y? }, then the friend brings him there (a jump that never works, a way he does not find). He only takes hold of a child who stands still on firm ground, or who has just been put back after a fall: never in a run, never in a jump. Does the child get on by himself before that, nobody takes hold of him
export function makeLazy(G, key, acts) {
  let was = null, t = 0, n = 0, c = null, still = 0, fell = false; const calm = () => { const p = G.P[G.active], back = fell && !p.out; fell = p.out > 0; if (!p.ground || Math.hypot(p.vel.x, p.vel.z) > 0.6) still = G.T; return back || G.T - still > 0.6; };
  return () => { if (G.mode !== 'solo' || !G.playing || G.S.film) { t = G.T; c = null; return; } const ok = calm(), k = key(); if (k == null || k !== was) { was = k; t = G.T; n = 0; c = null; return; } if (c && (G.T > c.t || (ok && puffTo(G, G.active, c.v) && (G.say(G.active, 'Let me help you!', 2400), true)))) c = null; if (G.T - t < acts[n][0]) return; const v = acts[n++][1](); if (v && v.x != null) c = { v, t: G.T + 14 }; if (n >= acts.length) { n = 0; t = G.T; } };
}
// a word gate (G.gate, kitGate) nobody goes through: the friend says what he thinks. The player still has to go
export const tipGate = (G, L) => { const g = L.find((q) => q.state === 'ask' && !q.away); if (g) G.say(G.active, `I think it is "${g.q.words[g.q.correct].text}"!`, 3000); return !!g; };
