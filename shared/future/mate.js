// FUTURE KIT · THE FRIEND (Coder 4, 24 Dec 2026). ALONE one leads one of the two; the other one is a helper: he comes along by himself, does his own half visibly, and nothing ever waits for a change of faces.
//   import { makeAlive, makeMate, go, makeLazy, tip, tipGate } from '/shared/future/mate.js?v=7';
//
// 1  HE COMES ALONG      build:  D.mate = makeMate(G, { goal, gates, off });      update:  D.mate();
//      goal(m)   where m should go now, { x, z, stop } or null (the same function that shows the arrows, guide.js)      gates()  word gates: he follows through the door with the right word as soon as the other one is through
//      off()     true = he stays where he is (a ride, a contest)      left far behind: the level says  along: true  or  along(G, m)  (core.js), then a small puff brings him
// 2  HE DOES HIS HALF    the level has  friend(G, m, still)  (core.js):  return { id: 'plate', do: [...go(G, m, plate), { wait: 0.5 }], say: 'I press it!' };      null = nothing to do for him now
//      go(G, m, place, { near, max, hop })  =  steps for G.bot: he walks there (hop: jumps over gaps); is he not there after `max` seconds (4), a puff brings him. So no job can fail because of the way.      place = { x, z, y? } or a function
// 3  NOTHING STANDS STILL    makeLazy and tipGate, below
// 4  HE IS ALIVE      makeAlive, at the end: beside the player, ahead, waving, jumping, pointing, glad
// He never answers a question. As soon as one becomes the other one, his own thumb leads him.
import * as THREE from '/penalty/lib/three.module.min.js';
import { shownTags } from './tasktags.js?v=5';
import { host } from './host.js?v=1';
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
// the last help at a question: he runs to the right place, points at it and says the word (the question steps aside for these 3 s).   at = { x, z } of the right one, or nothing: he only says it
export const tip = (G, text, at, secs = 8) => { G.say(G.active, text, 3000, { now: true }); if (!at) return; const b = G.P[G.active].pos, d = flat(at, b) || 1, r = Math.min(1.3, d / 2) / d; G.data.tipAt = { x: at.x, z: at.z, to: { x: at.x + (b.x - at.x) * r, z: at.z + (b.z - at.z) * r, r: 0.7 }, until: G.T + secs }; };
// a word gate (G.gate, kitGate) nobody goes through: the friend says what he thinks. The player still has to go
export const tipGate = (G, L) => { const g = L.find((q) => q.state === 'ask' && !q.away); if (g) tip(G, `I think it is "${g.q.words[g.q.correct].text}"!`, { x: g.x + [2.03, 0, -2.03][g.q.correct], z: g.z }); return !!g; };
// 4 THE FRIEND IS ALIVE (rule 2 of CLEAR-AND-ALIVE.md): whatever the planet has no job for him, he runs beside the player, runs ahead and waves, jumps when the player jumps, points at the question, is glad with him. Never still for more than 4 s.
//      build:  D.pal = makeAlive(G, { … });      update, as the last line:  D.pal();      everything may be left out:
//      goal      nothing to give: the way is the one of the arrows (guide.js: G.guideWay)
//      ask()     { x, z } = the place of the question that is open now (by itself: the word gate that asks). Then he stands at the side, never between the player and the answers
//      pose(m)   the name of a pose in which he may walk about all the same ('hold': he carries a lamp)
//      stay(m)   true = he is needed where he stands (a plate, a handle): he stays there, and waves and looks about      home(m)  { x, z, r } = he waits there and walks about only so far from it (his own side of a wall), null = he goes with the player
//      twin(p, m) his ground is not the player's (the other side of a floor, a mirror): the place p of the player as it is on the ground of m
//      things(w) [{ x, y, z }] what the player has to see now besides the boxes (G.items): he does not stand before it
//      off(m)    true = not now (a ride, a seat, a flight)            free(x, z, m)  false = he must not go there (a hole in the ice, the player's own lane)
//      puff      false (or a function) = never brings him over with a small puff (each of them has a side of his own)            side: 2.1, front: 0.4   where he runs: metres to the side, metres before the player
//    The jobs of friend(G, m, still), of helps() and every G.bot(m, …) go first: he waits until they are done.
//    He finds his way by himself: straight, or in the footsteps of the player, also over gaps; if that does not work for two seconds, a puff brings him.
const RIM = [[0.45, 0], [-0.45, 0], [0, 0.45], [0, -0.45]], IDLE = ['look', 'hop', 'scratch', 'dance', 'hips', 'stretch'], QUIET = ['point', 'think', 'point', 'look'], turnTo = (a, b) => Math.atan2(Math.sin(b - a), Math.cos(b - a)), len2 = (x, z) => Math.hypot(x, z) || 1e-6;
export function makeAlive(G, o = {}) {
  const W = G.W, T = host(), P = G.P, SIDE = o.side ?? 2.1, FRONT = o.front ?? 0.4, trail = [], L0 = { x: 0, y: 0, z: 0 };
  let last = '', leapt = null, who = '', cur = null, there = false, next = 0, plan = 0, side = 1, face = null, act = null, n = 0, ran = -9, up = false, jump = 0, ok = 0, glad = -9, idle = 0, far = false, falls = [], fell = false, was = { x: 0, z: 0, t: 0 }, air = true, broke = true, asked = '', spot = 0, vy = 0;
  // ---------- the ground
  const near = (x, z, y) => { const f = W.floor(x, y + 0.6, z, 0); return f && Math.abs(f.y - y) < 0.5 ? f : null; };
  const firm = (x, z, y) => { const f = near(x, z, y); return f && (!f.s.path || f.s.frame || f.s === P[G.active].on) && RIM.every(([a, c]) => near(x + a, z + c, f.y)) ? f : null; };
  const straight = (a, x, z, y1 = null) => { const dx = x - a.x, dz = z - a.z, d = len2(dx, dz); let y = a.y; for (let s = 0.45; s < d; s += 0.45) { const f = near(a.x + dx / d * s, a.z + dz / d * s, y); if (!f) return false; y = f.y; } if (y1 != null && Math.abs(y1 - y) > 0.6) return false; return W.ray({ x: a.x, y: a.y + 0.8, z: a.z }, { x: dx / d, y: 0, z: dz / d }, d + 0.35, 0.3) > d + 0.25; };
  const mix = (l) => l.map((x) => [Math.random(), x]).sort((x, y) => x[0] - y[0]).map((x) => x[1]);
  const axes = (w) => { const v = T && T.CAMS && T.CAMS[w], c = v ? v.yaw : P[w].yaw, k = o.twin ? -1 : 1; return { fx: k * Math.sin(c), fz: Math.cos(c), rx: -k * Math.cos(c), rz: Math.sin(c) }; };
  const T0 = { x: 0, y: 0, z: 0 }, his = (w) => (o.twin ? Object.assign(T0, o.twin(P[w].pos, G.other(w))) : P[w].pos);
  let X1 = null, X1t = -1; const X0 = (w) => (X1t === G.T ? X1 : ((X1t = G.T), (X1 = axes(w))));
  // ---------- where he must not stand: in a door, before the lens, between the player and the question
  const V3 = () => new THREE.Vector3(), spots = (g, w) => { const s = g.sets.find((x) => !x.who || x.who === w) || g.sets[0]; return s.spots.map((x) => x.at(V3())); }, open = () => G._gates.find((g) => g.state === 'ask' && (!g.away || g.own));
  const inDoor = (x, z) => onWord(x, z) || G._gates.some((g) => { if (g.x == null) return false; const c = Math.cos(g.yaw || 0), s = Math.sin(g.yaw || 0), dx = x - g.x, dz = z - g.z; return Math.abs(dx * s + dz * c) < 1.5 && Math.abs(dx * c - dz * s) < 4; });
  const covers = (x, z, q, A) => { if (!A) return false; const vx = A.x - q.x, vz = A.z - q.z, d = len2(vx, vz), u = ((x - q.x) * vx + (z - q.z) * vz) / d, e = Math.abs((x - q.x) * vz - (z - q.z) * vx) / d; return u > -0.4 && u < d + 2 && e < 1.3 + 2.1 * Math.max(0, Math.min(1, u / d)); };
  // the lens itself (it may stand nearer or further to the side than the direction of the look says): on the line from it to the player or to a box he can read he covers what the child has to see
  // the words that hang in the world now: N1 (labels, plates, the things of a question); E1 = the ones before the player and the boxes: he covers none of them and stands on none
  const words = (w) => { const l = o.twin ? [] : [...shownTags(G, w), ...((o.things && o.things(w)) || [])], g = open(); if (g && g.sets) l.push(...spots(g, w)); return l; };
  let E0 = null, E1 = [], N1 = [], C1 = null, Et = -1; const eye = (w) => { if (Et === G.T) return E0; Et = G.T; E0 = null; N1 = words(w); const q = P[w].pos, v = !o.twin && T && T.view && T.view()[0], c = v && v.who === w && v.cam.position, X = X0(w); if (c) { const dx = q.x - c.x, dz = q.z - c.z, d = len2(dx, dz); if (d > 1.5 && d < 18 && (dx * X.fx + dz * X.fz) / d > 0.7) E0 = { x: c.x, z: c.z }; } E1 = []; for (const v of [...N1, ...(G.items || []).filter((i) => i.pos && !i.held && i.mesh && i.mesh.visible).map((i) => i.pos)]) { const r = len2(v.x - q.x, v.z - q.z); if (r > 0.9 && r < 9 && Math.abs((v.y ?? q.y) - q.y) < 4 && (v.x - q.x) * X.fx + (v.z - q.z) * X.fz > 0 && !E1.some((u) => len2(u.x - v.x, u.z - v.z) < 0.5)) E1.push(v); }
    { let n = 0, x = 0, z = 0; for (const v of N1) if (E1.includes(v) && len2(v.x - q.x, v.z - q.z) < 7.5) { n++; x += v.x; z += v.z; } C1 = n > 1 ? { x: x / n, z: z / n, key: 'words' } : null; }   /* (two words or more before the player: that is a question, too) */
    if (!o.twin && G.data.lost && G.data.lost.list && !G.data.lost.off) for (const D of G.data.lost.list) if (D.state !== 'free') N1.push(...D.plates);   /* (and he never stands on the plates of a Bip) */ return E0; };
  const onWord = (x, z) => { eye(G.active); const y = his(G.active).y; return N1.some((v) => len2(v.x - x, v.z - z) < 1.05 && Math.abs((v.y ?? y) - y) < 3); };
  const between = (x, z, e, v, wide) => { const vx = v.x - e.x, vz = v.z - e.z, d = len2(vx, vz) || 1, u = ((x - e.x) * vx + (z - e.z) * vz) / d; return u > 0 && u < d + 0.3 && Math.abs((x - e.x) * vz - (z - e.z) * vx) / d < wide; };
  const lensed = (x, z, q, X) => { const dx = x - q.x, dz = z - q.z, e = eye(G.active); return (dx * X.fx + dz * X.fz < 0.4 && Math.abs(dx * X.rx + dz * X.rz) < 1.3) || (!!e && between(x, z, e, q, 1.25)); };
  const hides = (x, z) => { const e = eye(G.active); let n = 0; if (e) for (const v of E1) if (between(x, z, e, v, 0.85)) n++; return n; };
  const can = (x, z, q, X, A, m) => len2(x - q.x, z - q.z) > 1.6 && !lensed(x, z, q, X) && !covers(x, z, q, A) && !inDoor(x, z) && !(o.free && !o.free(x, z, m)) && !!firm(x, z, q.y);
  // ---------- the footsteps of the player: { s: the moving ground they lie on, x, y, z, gap: he jumped there, cut: nobody can walk there }
  const at = (c) => (c.s ? W.world(c.s, c, { x: 0, y: 0, z: 0 }) : c);
  const crumb = (q, b) => {
    const hopped = !q.ground && q.vel.y > 2 && vy < -1; vy = q.vel.y;   /* (he touched the ground for one picture only and jumped again: that stone is a place, too) */
    if ((!q.ground && !hopped) || q.out || q.pull || q.held) { if (q.out || q.pull || q.held) broke = true; air = true; return; } const L = trail[trail.length - 1], l = L && at(L), d = l ? len2(b.x - l.x, b.z - l.z) + Math.abs(b.y - l.y) : 99; if (d < 0.6) { air = false; return; }
    const g = q.on || (hopped && (W.floor(b.x, b.y + 0.3, b.z, 0) || {}).s), s = !o.twin && g && g.frame ? g.deck || g : null, c = s ? { s, ...W.local(s, b, { x: 0, y: 0, z: 0 }) } : { x: b.x, y: b.y, z: b.z }; trail.push(Object.assign(c, { gap: air || d > 1.5, cut: broke || d > 5 })); air = hopped; broke = false; if (trail.length > 110) trail.shift(); };
  const may = (v, m) => !o.free || o.free(v.x, v.z, m), puffs = () => (typeof o.puff === 'function' ? o.puff() : o.puff !== false);
  // the player often touches only the rim of a stone: he aims at its middle
  const inner = (v) => { let x = 0, z = 0, n = 0; for (const r of [0.45, 0.9, 1.35]) for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4, dx = Math.sin(a) * r, dz = Math.cos(a) * r; if (near(v.x + dx, v.z + dz, v.y)) { x += dx; z += dz; n++; } } return n ? { x: x / n * 1.3, z: z / n * 1.3 } : { x: 0, z: 0 }; };
  const steps = (p, q, m) => {
    const I = [], J = []; trail.forEach((c, i) => { if (c.s && !W.S.includes(c.s)) return; const v = at(c); if (!may(v, m)) return; if (Math.abs(v.y - p.y) < 0.9 && len2(v.x - p.x, v.z - p.z) < 2.6) I.push([i, v]); if (Math.abs(v.y - q.y) < 1.4 && len2(v.x - q.x, v.z - q.z) < 2) J.push(i); });
    let b = null; for (const [i, v] of I) for (const j of J) { const a = Math.min(i, j), e = Math.max(i, j); let cut = false; for (let k = a + 1; k <= e; k++) if (trail[k].cut || (o.free && !may(at(trail[k]), m))) { cut = true; break; } if (cut) continue; const s = e - a + 1.5 * len2(v.x - p.x, v.z - p.z); if (!b || s < b.s) b = { s, i, j }; } if (!b) return null;
    const d = b.j > b.i ? 1 : -1, v0 = at(trail[b.i]), G1 = (k) => trail[d > 0 ? k + 1 : k].gap; if (b.i === b.j) return { v: v0, near: 0.4 };
    if (G1(b.i)) { if (len2(v0.x - p.x, v0.z - p.z) > 0.5) return { v: v0, near: 0.4 }; const c = trail[b.i + d], v = at(c), i = inner(v); if (len2(v.x - v0.x, v.z - v0.z) > 5.8) return null;   /* (the stone has moved away since then: nobody leaps so far) */ return { v: () => { const u = at(c); return { x: u.x + i.x, y: u.y, z: u.z + i.z }; }, near: 0.45, leap: true, hop: v.y > p.y + 0.35, mark: trail[d > 0 ? b.i + 1 : b.i] }; }
    let k = b.i, best = null; for (let h = 0; h < 7 && k !== b.j; h++) { k += d; const v = at(trail[k]); if (straight(p, v.x, v.z, v.y)) best = trail[k]; if (k !== b.j && G1(k)) break; } if (best) return { v: () => at(best), near: 0.45 }; return { v: len2(v0.x - p.x, v0.z - p.z) > 0.5 ? v0 : at(trail[b.i + d]), near: 0.4 }; };
  // ---------- moving
  // on his way to v he runs round the player, not through him, and from behind he first goes to the side: else he runs up in the line of the lens
  const round = (v, m) => { const w = G.active, a = P[m].pos, b = his(w), X = X0(w), dx = a.x - b.x, dz = a.z - b.z, f = dx * X.fx + dz * X.fz, l = dx * X.rx + dz * X.rz, gx = v.x - a.x, gz = v.z - a.z, gd = len2(gx, gz) || 1; if (gd < 0.8 || Math.abs(a.y - b.y) > 1.5) return v;
    const ok = (x, z) => may({ x, z }, m) && firm(x, z, a.y) && straight(a, x, z); let k = 0, to = 0;
    if (f < -1.4 && Math.abs(l) < 1.35) { k = l * side > -0.3 ? side : -side; to = f + 1.6; }   /* (behind him: out to the side) */
    else { const u = -(dx * gx + dz * gz) / gd; if (u > 0 && u < gd) { const cx = dx + gx / gd * u, cz = dz + gz / gd * u; if (len2(cx, cz) < 1.3) { const A0 = Math.atan2(dx, dz), arc = (g, y) => (g * turnTo(A0, y) + 2 * Math.PI) % (2 * Math.PI), A1 = Math.atan2(v.x - b.x, v.z - b.z), back = Math.atan2(-X.fx, -X.fz), cost = (g) => arc(g, A1) + (arc(g, back) < arc(g, A1) ? 4 : 0); for (const g of cost(1) <= cost(-1) ? [1, -1] : [-1, 1]) { const x = b.x + Math.sin(A0 + g * 0.8) * 1.9, z = b.z + Math.cos(A0 + g * 0.8) * 1.9; if (ok(x, z)) return { x, z }; } } } return v; }   /* (he is in the way: round him in a circle, the shorter way, rather before him than behind him. It was a place 1.85 m to the side: whoever stood just there was there already, and never came past) */
    if (!k) return v; for (const s of [k, -k]) { const x = b.x + X.rx * 1.85 * s + X.fx * to, z = b.z + X.rz * 1.85 * s + X.fz * to; if (ok(x, z)) return { x, z }; } return v; };
  // a leap: in the air he brakes in good time, so he comes down on the stone and not behind it
  const aim = (m, to) => () => { const p = P[m], v = typeof to === 'function' ? to() : to, e = len2(v.x - p.pos.x, v.z - p.pos.z); if (p.ground) return e < 0.6 ? p.pos : v; const u = p.vel.y, T1 = Math.max(0.08, (u + Math.sqrt(Math.max(0, u * u + 39 * (p.pos.y - (v.y ?? p.pos.y))))) / 19.5), k = Math.max(0.14, 0.5 * Math.min(1, e / T1 / (p.speed || 5))) / e; return { x: p.pos.x + (v.x - p.pos.x) * k, z: p.pos.z + (v.z - p.pos.z) * k }; };   // (T1: the seconds until he is down again; so fast that he is there just then)
  // a way with one corner to a place he cannot reach straight
  const corner = (a, H, m) => { let b = null; for (let i = 0; i < 36; i++) { const u = i * Math.PI / 6 + (i / 12 | 0) * 0.26, r = [2, 3.6, 5.4][i / 12 | 0], x = a.x + Math.sin(u) * r, z = a.z + Math.cos(u) * r, l = r + len2(H.x - x, H.z - z); if ((b && l >= b.l) || !may({ x, z }, m) || !firm(x, z, a.y) || !straight(a, x, z) || !straight({ x, y: near(x, z, a.y).y, z }, H.x, H.z)) continue; b = { l, x, z }; } return b; };
  const walk = (m, to, q = {}) => { if (q.leap) { to = aim(m, to); q = { ...q, near: 0.12 }; } const c = { seen: -1, leap: !!q.leap, ...q }; cur = c; act = null; if (q.leap) { leapt = { c: q.mark, t: G.T }; const f = P[m].pos, v = typeof to === 'function' ? q.v() : q.v; last = [f, v].map((x) => [x.x, x.y, x.z].map((y) => +(+y).toFixed(1)).join()).join(' > '); } G.bot(m, [{ near: q.near ?? 0.3, max: q.max ?? 2.5, hover: !!q.leap && !q.hop, hop: !!q.hop, wait: 0.05, to() { c.seen = G.T; return typeof to === 'function' ? to() : to; } }]); };
  const stop = (m) => { if (cur) { cur = null; G.bot(m, []); } };
  // a place on the way of the arrows, s metres before the player and a little beside it
  const before = (R, len, s0, a, b, m) => { for (let s = Math.min(len, s0); s > 1.8; s -= 0.8) { const i = Math.min(R.length - 2, Math.round(s / 0.4)), u = R[i], v = R[i + 1], e = len2(v[0] - u[0], v[2] - u[2]); for (const k of [side, -side]) { const x = u[0] + (v[2] - u[2]) / e * 0.95 * k, z = u[2] - (v[0] - u[0]) / e * 0.95 * k; if (len2(x - b.x, z - b.z) < 1.7 || inDoor(x, z) || hides(x, z) || (o.free && !o.free(x, z, m)) || !firm(x, z, u[1]) || !straight(a, x, z)) continue; return { x, z }; } } return null; };
  const stand = (secs, a, f) => { next = G.T + secs; act = a ? { n: a, t: G.T + 0.42 } : null; face = f; };
  // one of some places round the player: [to the side, before him]; the first one that is good, his own side first
  const pick = (list, p, q, X, A, m, o2 = {}) => { let b = null; const up = innerWidth < innerHeight; list.forEach(([l0, f0], i) => { const l = up ? l0 * 0.8 : l0, f = up && f0 < 0 ? -0.3 * f0 : f0;   /* (a phone held upright shows less to the sides, and behind the player nearly nothing: there he would stand half in the picture) */ for (const s of [side, -side]) { const x = q.x + X.rx * l * s + X.fx * f, z = q.z + X.rz * l * s + X.fz * f, d = len2(x - p.x, z - p.z); if (d < (o2.min || 0) || !can(x, z, q, X, A, m)) continue; const c = i + (s === side ? 0 : 2.5) + (s > 0 && up ? 1.2 : 0) /* (and the buttons are on the right) */ + (o2.calm ? d * 0.15 : 0) + 1.6 * hides(x, z); if (b && b.c <= c) continue; if (!straight(o2.from || p, x, z)) continue; b = { c, l, f, s, x, z }; } }); if (b) side = b.s; return b; };
  // no way to him: somewhere round his own place, as near to the player as it goes
  const ring = (p, q, X, A, m, H = null) => { let b = null; if (!H) for (const [ux, uz] of [[0, 1], [1, 0]]) for (const k of [5, 3, 1.6]) { const x = p.x + ux * Math.max(-k, Math.min(k, q.x - p.x)), z = p.z + uz * Math.max(-k, Math.min(k, q.z - p.z)); if (len2(x - p.x, z - p.z) < 1 || len2(x - q.x, z - q.z) < 1.5 || inDoor(x, z) || covers(x, z, q, A) || !may({ x, z }, m) || !firm(x, z, p.y) || !straight(p, x, z)) continue; return { x, z }; }   /* (beside him, each on his own side) */ for (let i = 0; i < 15; i++) { const a = i * 2.4 + n, r = [2.4, 1.4, 0.9][i % 3], x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r; if (len2(x - q.x, z - q.z) < 1.6 || inDoor(x, z) || lensed(x, z, q, X) && len2(x - q.x, z - q.z) < 6 || covers(x, z, q, A) || !may({ x, z }, m) || (H && len2(x - H.x, z - H.z) > H.r) || !firm(x, z, p.y) || !straight(p, x, z)) continue; const c = (H ? 0 : len2(x - q.x, z - q.z)) + 1.6 * Math.random() + 2 * hides(x, z); if (!b || c < b.c) b = { c, x, z }; } return b; };
  const puff = (m, q, X, A) => { const v = P[G.other(m)].ground && pick([[SIDE, -0.4], [1.6, -1.2], [SIDE, 1], [1.5, 0.6], [1.3, 1.6]], P[m].pos, q, X, A, m, { from: q }) || null; if (v && puffTo(G, m, { x: v.x, z: v.z, y: near(v.x, v.z, q.y).y })) { was = { x: v.x, z: v.z, t: G.T }; falls = []; return true; } return false; };
  // the question that is open now: a word gate, three things of the place (wordpick.js), the plates of a Bip (lost.js)
  const gate = () => { const g = open(), L = G.data.lost && G.data.lost.at; if (g) { if (!g.sets) return g; const s = spots(g, G.active), v = s[1] || s[0]; return Math.abs(v.y - his(G.active).y) < 5 ? { x: v.x, z: v.z } : null; } return L && L.state === 'ask' && !L.away ? { x: L.at.x, z: L.at.z } : null; };
  const step = () => {
    if (G.mode !== 'solo' || !G.playing || G.S.film) { cur = null; who = ''; return; }
    const w = G.active, m = G.other(w), p = P[m], q = P[w], t = G.T, a = p.pos, b = his(w); if (who !== w) { if (who) { G.bot(w, []); P[w].speed = P[m].speed; } who = w; cur = act = face = null; there = false; next = plan = t + 0.3; ran = -9; was = { x: a.x, z: a.z, t }; ok = G.S.ok; }
    crumb(q, b); const busy = G.busy(m), mine = !!cur && (cur.seen === t || cur.seen < 0);
    if (q.ground) up = false; else if (!up) { up = true; if (q.vel.y > 2.5 && !q.pull && !q.held) jump = t + 0.12 + 0.12 * Math.random(); }   // (the player jumps: he jumps, too)
    if (p.out) { if (!fell) { fell = true; if (leapt && t - leapt.t < 4) leapt.c.cut = true;   /* (this leap does not work: never again, another way or a puff) */ falls = falls.filter((x) => t - x < 9); falls.push(t); } cur = null; there = false; return; } const back = fell; fell = false;
    if (back && falls.length > 1 && o.home) { const H = o.home(m), f = H && near(H.x, H.z, a.y); if (f && puffTo(G, m, { x: H.x, z: H.z, y: f.y })) { G.bot(m, []); cur = null; falls = []; next = plan = t + 0.3; return; } }   // (he fell twice on his way to his place: he comes there with a small puff, on every planet)
    if (busy && !mine) { p.speed = q.speed; /* (a job is counted for his usual speed) */ cur = act = face = null; there = false; next = plan = t + 0.3; jump = 0; was = { x: a.x, z: a.z, t }; if (Math.hypot(p.vel.x, p.vel.z) > 0.25 || !p.ground || p.pull || p.held || p.carry || p.press.power || G.FIG[m].pose || !idle) idle = t; else if (t - idle > 1.8) { idle = t + 1; G.act(m, n++ % 2 ? 'look' : 'come'); } return; } idle = 0;   // (a job of the planet; he waits at a button: he waves and looks about)
    // without weight: he swims about near the player (up and down: the level)
    if (G.FIG[m].pose === 'float' && p.lift && !p.pull && !p.held && !p.frozen) { was = { x: a.x, z: a.z, t }; act = null; if (cur && !busy) cur = null; if (!cur || t > plan) { const u = (n += 1) * 2.4 + Math.random(), r = 1.9 + Math.random() * 1.6; plan = t + 2.2; walk(m, { x: b.x + Math.sin(u) * r, z: b.z + Math.cos(u) * r }); } return; }
    if (p.pull || p.frozen || p.held || (G.FIG[m].pose && !(o.pose && o.pose(m) === G.FIG[m].pose)) || (o.off && o.off(m)) || G._duels.some((d) => d.on) || (q.carry && q.carry.weight > 1) || (p.carry && p.carry.weight > 1)) { stop(m); there = false; was = { x: a.x, z: a.z, t }; next = plan = t + 0.2; return; }
    const lands = (s) => { const f = W.floor(a.x + p.vel.x * s, a.y + 0.5, a.z + p.vel.z * s, 0); return !!f && f.y > a.y - 2.6; };
    if (jump && t >= jump) { jump = 0; if (p.ground && !(cur && cur.leap) && [0.35, 0.6, 0.85].every(lands)) p.jump = true; }   // (only where he comes down on ground again)
    if (!p.ground && !(cur && cur.leap) && p.vel.y < 6 && Math.hypot(p.vel.x, p.vel.z) > 0.6 && !lands(0.22) && lands(0)) { stop(m); p.vel.x = p.vel.z = 0; next = t; plan = t + 0.3; }
    const tp = G.data.tipAt && t < G.data.tipAt.until ? G.data.tipAt : null, X = axes(w), A = tp || (o.ask && o.ask(w)) || gate() || (eye(w), C1), lesson = !!(G.teacher && G.teacher.on), quiet = !!A || lesson, d = len2(b.x - a.x, b.z - a.z), dy = Math.abs(b.y - a.y), run = Math.hypot(q.vel.x, q.vel.z) > 1; if (run) ran = t;
    if (cur && !busy) { there = !cur.chase; if (cur.leap) plan = t + 0.05; cur = null; }   // (there he is)
    if (G.S.ok > ok) { glad = t; if (d < 9 && t - ran > 0.2) { stop(m); there = false; next = t + 1.6; jump = t + 0.3; act = { n: 'yay', t: t + 0.12, soft: true }; face = 'him'; } } ok = G.S.ok;
    if (len2(a.x - was.x, a.z - was.z) > 0.8) was = { x: a.x, z: a.z, t };
    const key = A ? A.key || `${Math.round(A.x)},${Math.round(A.z)}` : ''; if (key !== asked) { asked = key; if (key) { next = t; there = false; if (cur && !cur.leap) stop(m); } }   // (a new question: he comes to the side at once)
    const follow = (v) => walk(m, () => round({ x: b.x + X0(w).rx * v.l * v.s + X0(w).fx * v.f, z: b.z + X0(w).rz * v.l * v.s + X0(w).fz * v.f }, m), { chase: true });
    if (!cur && t > spot) { spot = t + 0.35; if (t - ran > 0.3 && !(act && act.t > t) && dy < 1.5 && d < 7 && (d < 1.5 || lensed(a.x, a.z, b, X) || hides(a.x, a.z))) { next = t; there = false; } }   // (the player turned or came nearer: now he stands in the way of the lens, or before a box: he goes to the side)
    const H = tp ? tp.to : o.home ? o.home(m) : null; if ((o.stay && o.stay(m)) || (H && !H.r)) { stop(m); there = false; was = { x: a.x, z: a.z, t }; if (t >= next) { n++; stand(2.4 + 0.6 * Math.random(), quiet ? QUIET[n % 4] : ['come', 'look', 'hop', 'come', 'dance'][n % 5], n % 2 || !A ? 'him' : A); } }
    else {
      if (cur && p.ground && !cur.leap) { const s = Math.hypot(p.vel.x, p.vel.z); if (s > 0.6) { const f = W.floor(a.x + p.vel.x / s * 0.55, a.y + 0.4, a.z + p.vel.z / s * 0.55, 0); if (!f || f.y < a.y - 0.7) { stop(m); p.vel.x = p.vel.z = 0; plan = t + 0.2; next = t; } } }   // (never over an edge by mistake)
      if (falls.length > 1 && t - falls[falls.length - 1] < 8 && p.ground && puffs() && puff(m, b, X, A)) return;
      // the way of the arrows, as the player has it before him; ahead = the friend is on it, further than the player
      const R = !quiet && !H && G.guideWay ? G.guideWay(w) : null, len = R ? (R.length - 1) * 0.4 : 0, ahead = !!R && R.some((c, i) => i > 3 && len2(c[0] - a.x, c[2] - a.z) < 2.2 && Math.abs(c[1] - a.y) < 1);
      far = !H && (d > (ahead ? 9 : far ? 3.4 : 4.8) || dy > (ahead ? 2.5 : 1.2)); const chase = !H && (far || t - ran < 0.3) && !(t - glad < 1.2 && d < 8 && t - ran > 0.2);
      p.speed = q.speed * (cur && !ahead && d > 2.6 ? 1.28 : cur && ahead && run && d < 3 ? 1.2 : 1);
      if (chase) { there = false; act = null; face = 'him'; if (t >= plan && !(cur && cur.leap)) { plan = t + 0.3;
        const g = !far && len > 5 ? before(R, len, 4.2, a, b, m) : null, v = g ? null : pick([[SIDE, FRONT], [SIDE, -0.5], [1.7, -1.1], [SIDE, 1.4]], a, b, X, A, m);
        if (g) { if (len2(g.x - a.x, g.z - a.z) > 0.6) walk(m, () => round(g, m), { chase: true }); }
        else if (v) follow(v);
        else if (far && t - was.t > (d > 9 ? 1 : 1.6)) { was.t = t; if (puffs() && puff(m, b, X, A)) return; const r = ring(a, b, X, A, m); if (r) { walk(m, r); plan = t + 1.5; } else stand(1.2, 'come', 'him'); }
        else { const c = far || d > 2.4 ? steps(a, b, m) : null; if (c) { walk(m, c.v, { ...c, chase: true, max: c.leap ? 2.2 : 3 }); if (c.leap) plan = t + 2.3; } else if (far && !puffs()) { const r = ring(a, b, X, A, m); if (r) { walk(m, r); plan = t + 1.5; } } } } }
      else if (cur) { /* on his way */ }
      else if (there) { there = false; if (tp) stand(1.7, 'point', tp); else if (quiet) stand(2.2 + Math.random(), QUIET[n % 4], n % 4 === 1 ? 'him' : A || 'ahead'); else if (len > 3) stand(1.6 + 0.8 * Math.random(), n % 3 ? 'come' : 'hop', 'him'); else stand(1.2 + 1.2 * Math.random(), IDLE[n % 6], n % 2 ? 'him' : 'look'); }
      else if (t >= next) { n++; let g = null;   // the player stands. A way to go: he runs ahead, waves, comes back a little, runs ahead again; a question: at the side; else he looks about
        if (H) { const e = len2(a.x - H.x, a.z - H.z) > H.r + 0.6; g = e ? (straight(a, H.x, H.z) ? H : corner(a, H, m)) : ring(a, b, X, A, m, H); if (e && t - was.t > (g ? 5 : 2.5) && puffs()) { const f = near(H.x, H.z, a.y); was.t = t; if (f && puffTo(G, m, { x: H.x, z: H.z, y: f.y })) return; } } else if (len > 3) g = before(R, len, n % 2 ? 5 : 2.8, a, b, m);
        if (!g && !H) g = pick(mix(quiet ? [[SIDE, -0.4], [SIDE + 0.5, 0.5], [1.7, -1.3], [SIDE + 0.9, -0.6], [1.5, -0.8]] : [[SIDE, 1.4], [SIDE + 0.5, 0], [1.7, 2.6], [SIDE + 1.2, 1.9], [1.8, -0.9], [0.9, 3.4]]), a, b, X, A, m, { min: 0.75, calm: true }) || ring(a, b, X, A, m);
        if (g && len2(g.x - a.x, g.z - a.z) > 0.5) walk(m, () => round(g, m)); else { there = true; if (p.ground) p.jump = true; } }
    }
    if (!cur && p.ground) { const f = face === 'him' ? b : face && face.x != null ? face : null, y = f ? Math.atan2(f.x - a.x, f.z - a.z) : face === 'ahead' ? Math.atan2(X.fx, X.fz) : null; if (y != null) p.yaw += Math.max(-0.16, Math.min(0.16, turnTo(p.yaw, y))); if (act && t >= act.t) { if (!(act.soft && G.FIG[m].q)) G.act(m, act.n); act = null; } }
  };
  step.leap = () => last; step.now = () => (cur ? (cur.leap ? 'leap' : cur.chase ? 'comes' : 'walks') : ''); step.seen = () => (eye(G.active), E1);   // (for tests)
  return step;
}
