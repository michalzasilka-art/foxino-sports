// TINY TEAM 2 · planet 1 · the first visit (Coder 5, 24 Dec 2026): what the teacher shows, step by step (shared/future/teach.js). What the level does meanwhile (one order, the clock stands) is in p1.js: D.calm.
//   build: D.teach = teach1(G, D, (first) => { D.calm = first; … });   start: D.teach.start();   draw: D.teach.draw(rdt);   end: D.teach.stop();
// D.light = the spot he should go to; when somebody is there the order comes. D.q = the task of the lesson, D.box = the box with the right answer, D.fed = it is on the tray. The question is {b}'s, the boxes are {a}'s. GRAB with a box in his hands throws it onto the tray from everywhere.
import { makeTeacher } from '/shared/future/teach.js?v=2';
import { askStep } from '/shared/future/tasktags.js?v=2';
import { SAVE, store } from '../save.js?v=2';
import { PLACES } from './diner.js?v=20';

export function teach1(G, D, begin) {
  const T = makeTeacher(G, { id: 'l1', key: SAVE.taught, store, begin(first) { if (begin) begin(first); if (first) go(); } });
  const box = () => (D.box && D.box.mesh.visible ? D.box : null), has = () => !!D.box && G.P.a.carry === D.box, fed = () => !!D.fed || D.k > 0, told = () => !!D.need, flies = () => !!D.box && !!D.box.fly, tray = { x: PLACES.tray.x, y: 0.6, z: PLACES.tray.z }, ask = () => (D.q ? askStep(D.q) : null);
  const WALK = { say: 'Drag to walk', keys: 'Walk to the light', show: 'stick', at: () => D.light, spot: true, near: 0.1, done: told, skip: told };
  const TAKE = { ask, at: box, ready: () => !!box() && G.P.a.near === D.box, then: 'Take it', show: 'grab', min: 1, done: () => has() || fed(), skip: fed }, BRING = { say: 'Bring it here', at: tray, near: 3.6, then: 'Throw it!', show: 'grab', done: fed, skip: fed, back: () => !has() && !flies() && !fed() }, END = { say: 'That is the game!', secs: 2, after: 1.3 };
  const go = () => { const far = G.view.reach, over = () => { G.view.reach = far; T.learned(); }; G.view.reach = 1.9;   /* (small hands: in the first lesson they reach further) */ if (G.mode === 'solo') { T.teach('solo', [WALK, { ...TAKE, from: 'b' }, BRING, END], over); return; }
    // two players: {b} reads it aloud, {a} listens and looks for it himself. The arrows come after six seconds
    T.teach('a', [WALK, { ...TAKE, ask: null, say: 'What do we need?', listen: true, late: 6 }, BRING, END], over); T.teach('b', [WALK, { ask, read: true, done: () => has() || fed(), skip: fed }, { say: 'Well done!', secs: 2, skip: fed }, { ...END, skip: () => !fed() }]); };
  return T;
}
