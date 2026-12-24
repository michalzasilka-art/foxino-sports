// TINY TEAM 2 · planet 7 · the first visit (Coder 4, 24 Dec 2026): to the moth, up into the air, through the first rings (shared/future/teach.js). Calm meanwhile (D.calm: no Bips, the clock stands), until three rings are eaten.
import { makeTeacher } from '/shared/future/teach.js?v=1';
import { SAVE, store } from '../save.js?v=2';

export function teach7(G, D) {
  const T = makeTeacher(G, { id: 'l7', key: SAVE.taught, store, over: () => D.F.mode === 'board' || D.F.mode === 'fly', begin(first) { D.calm = first; if (first) go(); } }), up = () => D.F.mode !== 'rest' || D.step > 1, flies = () => D.F.mode === 'fly' && G.T - D.F.t > 1.6, late = () => D.step > 1;
  const eaten = (n) => () => late() || D.eaten() >= n, own = (s) => Object.defineProperty(s, 'who', { get: () => G.active, configurable: true });
  const GO = () => ({ say: 'Go to the moth!', at: () => { const m = D.moth.root.position; return { x: m.x, y: 0, z: m.z, h: 2.7 }; }, near: 3.4, done: up, skip: up })   /* (the arrow jumps above her) */, HOLD = { say: 'Up we go!', done: () => flies() || late(), skip: () => flies() || late() }, END = { say: 'That is the game!', secs: 2.2 };
  const STEER = { say: 'Steer to the rings!', keys: 'Fly to the rings!', show: 'stick', min: 2.5, done: eaten(2), skip: late };
  const go = () => {
    if (G.mode === 'solo') { T.teach('solo', [GO('solo'), HOLD, STEER, { say: 'Now up and down!', keys: 'Now up and down!', show: 'stick', min: 2, done: eaten(6), skip: late }, END].map(own), () => T.learned()); return; }
    T.teach('a', [GO('a'), { say: 'Wait for {b}!', done: up, skip: up }, HOLD, { ...STEER, say: 'You steer: left, right!', keys: 'You steer: left, right!' }, { say: 'Now {b}: up, down!', done: eaten(6), skip: late }, END], () => T.learned());
    T.teach('b', [GO('b'), { say: 'Wait for {a}!', done: up, skip: up }, HOLD, { say: '{a} steers left and right!', done: eaten(4), skip: late }, { show: 'stick', say: 'You steer: up, down!', keys: 'You steer: up, down!', min: 2, done: eaten(6), skip: late }, END], () => T.learned());
  };
  return T;
}
