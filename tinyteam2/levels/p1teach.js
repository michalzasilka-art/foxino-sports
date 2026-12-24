// TINY TEAM 2 · planet 1 · the first visit (Coder 5, 24 Dec 2026): what the teacher shows, step by step (shared/future/teach.js). What the level does meanwhile (one order, the clock stands) is in p1.js: D.calm.
//   build: D.teach = teach1(G, D, (first) => { D.calm = first; … });   start: D.teach.start();   draw: D.teach.draw(rdt);   end: D.teach.stop();
// D.light = the spot he should go to; when somebody is there the order comes. D.q = the task of the lesson, D.box = the box with the right answer, D.fed = it is on the tray. The question is {b}'s, the boxes are {a}'s. GRAB with a box in his hands throws it onto the tray from everywhere.
import { makeTeacher } from '/shared/future/teach.js?v=5';
import { askStep } from '/shared/future/tasktags.js?v=5';
import { SAVE, store } from '../save.js?v=2';
import { PLACES } from './diner.js?v=22';

export function teach1(G, D, begin) {
  const T = makeTeacher(G, { id: 'l1', key: SAVE.taught, store, begin(first) { if (begin) begin(first); if (first) go(); } });
  const box = () => (D.box && D.box.mesh.visible ? D.box : null), held = () => !!D.box && !!D.box.held, fed = () => !!D.fed || D.k > 0, told = () => !!D.need, flies = () => !!D.box && !!D.box.fly, tray = { x: PLACES.tray.x, y: 0.6, z: PLACES.tray.z }, ask = () => (D.q ? askStep(D.q) : null);
  const WALK = { say: 'Drag to walk', keys: 'Walk to the light', show: 'stick', at: () => D.light, spot: true, near: 0.1, done: told, skip: told };
  const me = (w) => (G.mode === 'solo' ? G.active : w), TAKE = (w) => ({ ask, at: box, ready: () => !!box() && G.P[me(w)].near === D.box, then: 'Take it', show: 'grab', min: 1, done: () => held() || fed(), skip: fed }), BRING = (w) => ({ say: 'Bring it here', at: tray, near: 3.6, then: 'Throw it!', show: 'grab', done: fed, skip: () => fed() || (held() && G.P[me(w)].carry !== D.box), back: () => !held() && !flies() && !fed() }), END = { say: 'That is the game!', secs: 2, after: 1.3 };
  const go = () => { const far = G.view.reach, over = () => { G.view.reach = far; T.learned(); }; G.view.reach = 1.9;   /* (small hands: in the first lesson they reach further) */ if (G.mode === 'solo') { T.teach('solo', [WALK, { ...TAKE('a'), from: 'b' }, BRING('a'), END], over); return; }
    // two players: both see the question and the box (notes CLEAR-AND-ALIVE.md), whoever is there first takes it, the other one watches it fly. "One reads, the other one looks" begins on planet 2
    for (const w of ['a', 'b']) T.teach(w, [WALK, TAKE(w), BRING(w), { ask, read: true, done: fed, skip: fed }, END], w === 'a' ? over : undefined); };
  return T;
}
