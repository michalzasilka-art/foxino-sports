// TINY TEAM 2 · planet 4 · the first visit (Coder 5, 24 Dec 2026): what the teacher shows (shared/future/teach.js): the first question at the first button. The clock stands until he is through.
// ALONE nobody has to be the other one: both rows of buttons have their words on his own side, the friend jumps underneath (p4mate.js).
//   build: D.teach = teach4(G, D, level);   start: D.teach.start();   draw: D.teach.draw(rdt); D.teach.help(rdt);   end: D.teach.stop();
import { makeTeacher } from '/shared/future/teach.js?v=6';
import { askStep } from '/shared/future/tasktags.js?v=6';
import { SAVE, store } from '../save.js?v=2';
import { P1, P2, V } from './railland.js?v=10';

export function teach4(G, D, level) {
  const SIDE = { a: 1, b: -1 }, F = D.F, flat = (w, x, z, y = 0) => { const f = F.flat(SIDE[w], V(x, SIDE[w] > 0 ? 0 : -0.7, z)); return { x: f.x, y, z: f.z }; }, near = (w, p, d) => Math.hypot(G.P[w].pos.x - p.x, G.P[w].pos.z - p.z) < d, solo = () => G.mode === 'solo';
  const T = makeTeacher(G, { id: 'l4', key: SAVE.taught, store, side: { group: (w) => D.side(SIDE[w]), world: (w, v) => F.world(SIDE[w], v), flat: (w, v) => F.flat(SIDE[w], v) }, begin(first) { if (first) { G._pause(true); go(); } }, again: (w, n) => now(w, n) });
  const [A, B] = D.pinRows, light = { a: flat('a', -52, A.z - 3.6), b: flat('b', -52, A.z - 4.6) }, button = (r, w) => () => (r.q ? flat(w, P1.pins[r.right], r.z, 1.1) : null), ask = (r) => () => (r.q ? askStep(r.q) : null), SIGN = 1.32 * (A.G[0].getObjectByName('Sign_face').position.y + 0.68);   // (the upper edge of a sign with its rim)
  const above = (r, w) => () => (r.q ? flat(w, P1.pins[r.right], r.z + 1.75, SIGN) : null);   // (the arrow stands on the sign of the right button, never over its word)
 
  const WALK = (w) => ({ say: 'Drag to walk', keys: 'Walk to the light', show: 'stick', at: light[w], spot: true, low: true, near: 1.5, done: () => near(w, light[w], 1.5) || A.done, skip: () => A.done });
  const JUMP = (r, w, o) => ({ at: button(r, w), near: 2.7, then: 'Jump on it!', show: 'jump', mark: true, arrow: above(r, w), done: () => r.done, skip: () => r.done, ...o });
  // the button the friend jumped down is a step here: from there one tap carries him over the edge (T.help)
  const over = (w, r) => G.P[w].pos.z > r.z + 3.9, zone = (w, r) => G.P[w].pos.z > r.z - 2.4 && G.P[w].pos.z < r.z + 3.4, CLIMB = (w, r) => ({ climb: r, say: 'Climb up here', at: () => (zone(w, r) ? flat(w, P1.pins[r.right], r.z + 4.6, 1.4) : flat(w, P1.pins[r.right], r.z, 0.7)), near: () => (zone(w, r) ? 99 : 2), then: 'Jump up!', show: 'jump', mark: true, done: () => over(w, r), skip: () => over(w, r) });
  const END = { say: 'That is the game!', secs: 2, after: 1.2 };
  const go = () => {
    const end = () => { G._pause(false); T.learned(); };
    if (solo()) { const w = G.active, o = G.other(w), me = (l) => l.map((s) => ({ ...s, who: w })); T.teach('solo', me([WALK(w), JUMP(A, w, { ask: ask(A), from: o, late: 2.5 }), ...(A.o === w ? [CLIMB(w, A)] : []), JUMP(B, w, { ask: ask(B), from: o, late: 2.5 }), ...(B.o === w ? [CLIMB(w, B)] : []), END]), end); return; }
    T.teach('a', [WALK('a'), JUMP(A, 'a', { say: 'Which one?', listen: true, late: 8 }), { ask: ask(B), read: true, done: () => B.done, skip: () => B.done }, END], end);
    T.teach('b', [WALK('b'), { ask: ask(A), read: true, done: () => A.done, skip: () => A.done }, CLIMB('b', A), JUMP(B, 'b', { say: 'Which one?', listen: true, late: 8 }), END], end); };
  // the job of just now, for somebody who gets nowhere (teach.js, LOST): after 20 s the way and the button (n = 0), from 40 s on the right one too
  const now = (w, n) => {
    const c = level.climbs(D, G, w), s = D.step, to = (p, o) => ({ at: () => p, mark: true, ...o }); if (c) return CLIMB(w, c); if (D.seat[w] && D.seat[w].to === 'floor') return null;
    if (s < 2) { const r = D.pinRows[s]; if (!r.q || (r.w !== w && !solo())) return null; return n ? JUMP(r, w) : near(w, flat(w, -52, r.z), 6.5) ? { show: 'jump' } : to(flat(w, -52, r.z - 3), { near: 2, spot: true, low: true }); }
    if (s === 2 || s === 5) return D.seat[w] ? null : to(D.pads[w][s === 2 ? 0 : 1].position, { near: 0.6, spot: true });
    if (s === 3 || s === 6) { const q = D.ch.find((x) => x.state === 'ask' && x.q); if (!q || (w !== 'a' && !solo())) return null; if (!n) return { show: 'stick', done: () => q.state !== 'ask' }; const p = F.flat(SIDE[w], q.F[q.right].at.clone()); p.y -= 1.5; return { at: () => p, mark: true, air: true, show: 'stick', done: () => q.state !== 'ask' }; }   /* (its tip stands at the pot: the word on the sign above the flower stays free) */
    if (s === 4) { const k = G.P[w].carry && D.cubes.find((x) => x.it === G.P[w].carry), mine = D.cubes.find((x) => x.state === 'over' && x.of === w), O = D.ord[G.other(w)]; if (k) { const q = k.state === 'over' ? level.gate2(w) : { x: P2.flap[w][0], z: P2.flap[w][1] }; return to(flat(w, q.x, q.z), { near: 1, spot: true }); } const q = mine || (O.q[O.i] && !O.busy && D.cubes.find((x) => x.w === w && x.state === 'home' && x.ok && x.item)); if (mine || (q && n)) return { at: () => q.it, near: 1.7, show: 'grab', mark: true }; const H = D.cubes.filter((x) => x.w === w && x.state === 'home' && x.item); if (!q || !H.length) return null; const m = V(); for (const x of H) m.add(x.it.pos); m.multiplyScalar(1 / H.length); return near(w, m, 5) ? { show: 'grab' } : to({ x: m.x, y: 0, z: m.z }, { near: 3 }); }
    if (s === 7) { const X = D.arms; if (X.state !== 'turn') return null; const e = X.hold[w] && n && X.q && F.flat(SIDE[w], X.B[X.right].top.position.clone()); return e ? { at: () => e, mark: true, air: true, show: 'stick' } : X.hold[w] ? { show: 'stick' } : { at: () => D.lever[w].mesh, near: 2.3, show: 'grab', mark: true }; }
    return s === 8 ? { show: 'stick' } : null; };
  // over the ledge with one tap, wherever he stands before it: on the button that came up, in front of it, or down between button and ledge (no jump is high enough there). On the first visit, and always for one who plays alone
  const fly = { a: false, b: false };
  T.help = (dt) => { for (const w of ['a', 'b']) { const p = G.P[w], r = (T.on || solo()) && !p.far && !p.out && !p.ground && G.moves(w) && level.climbs(D, G, w); if (!r) { fly[w] = false; continue; } if (!fly[w]) { if (p.vel.y < 2 || !zone(w, r)) continue; fly[w] = true; }
    p.vel.y = Math.max(p.vel.y, Math.sqrt(30 * Math.max(0, 2.7 - p.pos.y))); if (p.pos.y > (p.pos.z < r.z + 1 ? 1.25 : 2.25)) p.pos.z += 6 * dt; } };
  return T;
}
