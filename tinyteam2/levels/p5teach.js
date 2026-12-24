// TINY TEAM 2 · planet 5 · the first visit (Coder 4, 24 Dec 2026): the first word, letter by letter (shared/future/teach.js). Calm meanwhile (D.calm: no Bips, the clock stands), until the whale has sung it.
// ALONE: "Swim to the light" · PIX says "Find the letter C!" · "Blow a bubble!" · "Throw the net!" · the next two letters, one after the other · "That is the game!"
import { makeTeacher } from '/shared/future/teach.js?v=3';
import { P5 } from './sealand.js?v=3';
import { SAVE, store } from '../save.js?v=2';

export function teach5(G, D, spot) {
  const T = makeTeacher(G, { id: 'l5', key: SAVE.taught, store, begin(first) { D.calm = first; if (first) go(); } }), z0 = P5.reefs[0].z0 + 3;
  // the letter that is next in the word, and where it hangs
  const over = () => D.words > 0, next = (k) => { const q = D.q; if (!q || k >= q.need.length) return null; const c = q.need[k], i = D.L.findIndex((f) => f.ch === c && (f.st === 'swim' || f.st === 'bub')); return q.got[k] || i < 0 ? null : { i, f: D.L[i], ch: c }; }, there = (k) => () => { const n = next(k); if (!n) return null; const s = spot(n.f, G.T); return { x: s.x, y: s.y + 0.6, z: s.z }; }, home = (k) => () => over() || !!(D.q && (k >= D.q.need.length || D.q.got[k])), has = () => !!D.q && G.T > D.L[0].born + 0.8;
  const what = (c) => (D.q.task.join || c.length > 1 ? `“${c}”` : `the letter ${c}`);   // (the pieces of a sentence are words, those of a word are letters)
  const SWIM = (w) => ({ say: 'Swim to the light', keys: 'Go to the light', at: { x: w === 'b' ? -1.4 : 1.4, y: 0, z: z0 }, spot: true, near: 1.6, done: has, skip: has });
  const find = (k, from) => ({ from, get say() { const n = next(k); return !n ? 'Listen!' : `${k ? 'Now' : 'Find'} ${what(n.ch)}!`; }, at: there(k), near: 3, mark: true, show: 'power', then: 'Blow a bubble!', ready: () => { const n = next(k); return !!n && D.aim.b === n.i; }, done: () => home(k)() || (!!next(k) && next(k).f.st === 'bub'), skip: home(k) });
  const net = (k) => ({ say: 'Throw the net!', at: there(k), mark: true, show: 'power', ready: () => { const n = next(k); return !!n && D.aim.a === n.i; }, done: home(k), skip: home(k), back: () => { const n = next(k); return !!n && n.f.st === 'swim'; } });
  // a piece that hangs high: first up to the platform before it, or into the column of bubbles
  const step = (f) => { const R = P5.reefs[D.r]; if (!f || f.y < 3) return null; const l = f.y > 6 && R.lifts.find(([x, , z = 0]) => Math.abs(x - f.x) < 3), p = R.pads.find(([x, , z]) => Math.hypot(x - f.x, z - f.z) < 4.2); return l ? { x: l[0], y: 0, z: l[1], lift: 1 } : p ? { x: p[0], y: p[1], z: p[2] } : null; }, high = (k) => { const n = next(k); return n && step(n.f); };
  const climb = (k) => ({ get say() { const s = high(k); return s && s.lift ? 'Into the bubbles!' : 'Jump up here!'; }, at: () => high(k), near: 4, spot: true, show: 'jump', done: () => { const s = high(k), p = G.P[G.active].pos; return home(k)() || !s || (!!next(k) && D.aim.b === next(k).i) || p.y > (s.lift ? 4 : s.y - 0.4); }, skip: () => !high(k) || next(k).f.st === 'bub' });
  T.again = () => { const k = D.q ? D.q.got.indexOf(false) : -1; if (k >= 0 && G.mode === 'solo') T.teach('solo', [climb(k), find(k, 'b'), net(k)].map(own)); };
  const END = { say: 'That is the game!', secs: 2.4 }, SONG = { say: 'Listen!', done: () => over(), skip: over };
  const go = () => {
    if (G.mode === 'solo') { T.teach('solo', [{ ...SWIM('a'), who: G.active }, ...[0, 1, 2, 3, 4].flatMap((k) => [find(k, 'b'), net(k)]), SONG, END].map(own), () => T.learned()); return; }
    // two players: {a} has the first word and says one letter, {b} looks for it and blows the bubble, {a} throws the net
    const floats = () => { const i = D.L.findIndex((f) => f.st === 'bub'), s = i < 0 ? null : spot(D.L[i], G.T); return s && { x: s.x, y: s.y + 0.6, z: s.z }; }, any = () => over() || !!(D.q && D.q.got.some(Boolean));
    T.teach('a', [SWIM('a'), { read: true, get say() { return D.q ? `“${D.q.need[0]}, please!”` : ''; }, done: () => any() || !!floats(), skip: any }, { say: 'Throw the net!', at: floats, mark: true, show: 'power', ready: () => D.aim.a >= 0, done: any, skip: any, back: () => !floats() }, { ...END, say: 'Now the other letters!' }], () => T.learned());
    T.teach('b', [SWIM('b'), { listen: true, say: 'Which letter?', show: 'power', then: 'Blow a bubble!', ready: () => D.aim.b >= 0, done: () => any() || !!floats(), skip: any }, { say: '{a} throws the net!', done: any, skip: any, back: () => !floats() }, { ...END, say: 'Now the other letters!' }], () => T.learned());
  };
  // (alone it does not matter who one is: the button does what is next)
  const own = (s) => Object.defineProperty(s, 'who', { get: () => G.active, configurable: true });
  return T;
}
