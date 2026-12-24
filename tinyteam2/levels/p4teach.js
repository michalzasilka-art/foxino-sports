// TINY TEAM 2 · planet 4 · the first visit (Coder 5, 24 Dec 2026): what the teacher shows (shared/future/teach.js): the first question at the first button, and ALONE how to be the other one. The clock stands until he is through.
//   build: D.teach = teach4(G, D);   start: D.teach.start();   draw: D.teach.draw(rdt);   end: D.teach.stop();
import { makeTeacher } from '/shared/future/teach.js?v=1';
import { askStep } from '/shared/future/tasktags.js?v=2';
import { SAVE, store } from '../save.js?v=2';
import { P1, V } from './railland.js?v=6';

export function teach4(G, D) {
  const SIDE = { a: 1, b: -1 }, F = D.F, flat = (w, x, z, y = 0) => { const f = F.flat(SIDE[w], V(x, SIDE[w] > 0 ? 0 : -0.7, z)); return { x: f.x, y, z: f.z }; }, near = (w, p, d) => Math.hypot(G.P[w].pos.x - p.x, G.P[w].pos.z - p.z) < d;
  const T = makeTeacher(G, { id: 'l4', key: SAVE.taught, store, side: { group: (w) => D.side(SIDE[w]), world: (w, v) => F.world(SIDE[w], v), flat: (w, v) => F.flat(SIDE[w], v) }, begin(first) { D.first = first; if (first) { G._pause(true); go(); } } });
  const [A, B] = D.pinRows, light = { a: flat('a', -52, A.z - 3.6), b: flat('b', -52, A.z - 4.6) }, button = (r) => () => (r.q ? flat(r.w, P1.pins[r.right], r.z, 1.1) : null), ask = (r) => () => (r.q ? askStep(r.q) : null);
  const WALK = (w) => ({ say: 'Drag to walk', keys: 'Walk to the light', show: 'stick', at: light[w], spot: true, near: 1.5, done: () => near(w, light[w], 1.5) || A.done, skip: () => A.done });
  const JUMP = (r, o) => ({ at: button(r), near: 2.7, then: 'Jump on it!', show: 'jump', mark: true, done: () => r.done, skip: () => r.done, ...o });
  // the button the partner jumped down is a step here: up on it, and from there over the edge
  const over = (w, r) => G.P[w].pos.z > r.z + 3.9, CLIMB = (w, r) => ({ say: 'Climb up here', at: () => (G.P[w].pos.y > 0.4 && G.P[w].pos.z > r.z - 1 ? flat(w, P1.pins[r.right], r.z + 4.6, 1.4) : flat(w, P1.pins[r.right], r.z, 0.7)), near: 3, then: 'Jump up!', show: 'jump', mark: true, done: () => over(w, r), skip: () => over(w, r) });
  const END = { say: 'That is the game!', secs: 2, after: 1.2 };
  const go = () => {
    const end = () => { G._pause(false); T.learned(); };
    if (G.mode === 'solo') { T.teach('solo', [WALK('a'), JUMP(A, { ask: ask(A), from: 'b', late: 2.5 }), { ...CLIMB('b', A), who: 'b' }, { ...JUMP(B, { ask: ask(B), from: 'a', late: 2.5 }), who: 'b' }, { ...END, who: 'b' }], end); return; }
    T.teach('a', [WALK('a'), JUMP(A, { say: 'Which one?', listen: true, late: 8 }), { ask: ask(B), read: true, done: () => B.done, skip: () => B.done }, END], end);
    T.teach('b', [WALK('b'), { ask: ask(A), read: true, done: () => A.done, skip: () => A.done }, CLIMB('b', A), JUMP(B, { say: 'Which one?', listen: true, late: 8 }), END], end); };
  return T;
}
