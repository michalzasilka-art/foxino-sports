// TINY TEAM 2 · planet 2 · the first visit (Coder 4, 24 Dec 2026): what the teacher shows, step by step (shared/future/teach.js), up to the lava. The level is calm meanwhile (D.calm: no Bips, no small ones, no bell, the clock stands).
//   build: D.teach = teach2(G, D);   start: D.teach.start();   draw: D.teach.draw(rdt);   end: D.teach.stop();
// ALONE: 1 "Melt the ice!" (one button, he need not walk)  2 the friend answers by himself  3 "Go to the handle" "Take it!"  4 ZIP  5 "Melt the big ice!"  6 the friend freezes the lava (p2alone.js)  7 he runs across. That is the whole game. Nobody has to change the face.
import { makeTeacher } from '/shared/future/teach.js?v=1';
import { SAVE, store } from '../save.js?v=2';
import { PLACES as P0 } from './zipland.js?v=6';

export function teach2(G, D) {
  const T = makeTeacher(G, { id: 'l2', key: SAVE.taught, store, begin(first) { D.calm = first; if (first) go(); } }), z0 = P0.stops[0] + P0.grip.z, P = G.P;
  const zipped = () => D.pi > 0 || !!D.go, cold = () => D.tg.pool.until > G.T, over = () => P.a.pos.z > 25, wall = () => D.walls[0].gone, ice = { x: P0.walls[0].x + 2.4, y: 2.4, z: P0.walls[0].z }, lava = { x: P0.pool.x - 1.5, y: 0.3, z: P0.pool.z - 1 };
  const RAY = { a: { who: 'a', say: 'Melt the ice!', at: { x: -2.5, y: 1.7, z: z0 }, near: 14, mark: true, show: 'power', done: () => D.grip.b, skip: () => D.grip.b }, b: { who: 'b', say: 'Make it cold!', at: { x: 2.5, y: 1.7, z: z0 }, near: 14, mark: true, show: 'power', done: () => D.grip.a, skip: () => D.grip.a } };
  const HELPED = (w) => ({ from: G.other(w), say: 'Now I help you!', done: () => D.grip[w], skip: () => D.grip[w] }), TAKE = (w) => ({ say: 'Go to the handle', at: () => D.ring(w), near: 1.6, then: 'Take it!', show: 'grab', done: () => D.hold[w] || zipped(), skip: zipped });
  const PULL = (w) => ({ say: `Now {${G.other(w)}}!`, done: zipped, skip: zipped }), ZIP = { say: 'The zip closes!', done: () => D.pi > 0 && !D.go, skip: () => D.pi > 0 && !D.go };
  // the slider stands in the way: first to a place from where one sees it, then the lens turns to it
  const COME = (w, skip) => ({ who: w, say: 'Go to the light', at: { x: w === 'a' ? 4.7 : -4.7, y: 0, z: 14.4 }, spot: true, near: 1.2, skip }), see = (w, p) => () => G.look(w, { x: p.x, z: p.z, pitch: 0.24 }), off = (w) => () => { G.look(w, null); return true; };
  const WALL = { who: 'a', say: 'Melt the big ice!', at: ice, near: 13, mark: true, show: 'power', start: see('a', ice), done: () => wall() && off('a')(), skip: wall }, LAVA = { who: 'b', say: 'Freeze the lava!', at: lava, near: 15, mark: true, show: 'power', start: see('b', lava), done: () => (cold() || over()) && off('b')(), skip: () => cold() || over() };
  const RUN = { who: 'a', say: 'Run across!', at: { x: 8.5, y: 0, z: 26.4 }, near: 1.4, done: over, skip: over, back: () => !cold() && P.a.pos.z < 15.5 }, ON = { say: 'Walk on!', at: { x: -8.5, y: 0, z: 21 }, near: 1.6 }, END = { say: 'That is the game!', secs: 2.2 }, own = (s) => Object.defineProperty(s, 'who', { get: () => G.active, configurable: true });   // (alone: always the one he holds)
  // ALONE, nothing new for 20 s: the one thing there is to do now, once more. goal = where the arrows lead him
  T.again = (t, goal) => { const w = G.active, p = goal && { x: goal.x, y: P[w].pos.y, z: goal.z }, s = t ? { say: { wall0: 'Melt the ice!', wall1: 'Melt the ice!', pool: 'Freeze the lava!', jet: 'Heat the water!', stairs: 'Freeze the steam!', ga: 'Make it cold!', gb: 'Melt the ice!' }[t.id], at: { x: t.x, y: t.y + 0.8, z: t.z }, near: 14, mark: true, show: 'power', done: () => (t.last ? t.until > G.T : !t.when()) } : D.ready ? { say: 'Go to the handle', at: () => D.ring(w), near: 1.6, then: 'Take it!', show: 'grab', done: () => D.hold[w] || !D.ready || !!D.go } : p ? { say: 'Go to the light', at: p, near: (goal.stop || 0.8) + 0.6, spot: true } : null; if (s) T.teach('solo', [own(s)]); return !!s; };
  const go = () => {
    if (G.mode === 'solo') { const w = G.active, more = w === 'a' ? [COME('a', wall), WALL, { from: 'b', say: 'I make it cold!', done: () => cold() || over(), skip: () => cold() || over() }, RUN] : [COME('b', cold), LAVA, { from: 'a', say: 'I melt your ice!', done: wall, skip: wall }, ON]; T.teach('solo', [RAY[w], HELPED(w), TAKE(w), ZIP, ...more, END].map(own), () => T.learned()); return; }
    T.teach('a', [RAY.a, HELPED('a'), TAKE('a'), PULL('a'), ZIP, COME('a', wall), WALL, { say: 'Wait for {b}!', done: () => cold() || over(), skip: () => cold() || over() }, RUN, END], () => T.learned());
    T.teach('b', [RAY.b, HELPED('b'), TAKE('b'), PULL('b'), ZIP, COME('b', cold), LAVA, { say: 'Wait for {a}!', done: wall, skip: wall }, ON, END], () => T.learned());
  };
  return T;
}
