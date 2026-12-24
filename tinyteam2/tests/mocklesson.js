// tests of planets 2, 5, 7 with any lesson, also while the core has no G.task yet:   (await import('/tinyteam2/tests/mocklesson.js')).mock(TT, 'a')      'a' … 'h' = shared/future/tests/lessons, or a text of one's own (| = a new line)
import { parseLesson, makeCourse, check } from '/shared/future/lesson.js?v=1';
const FILES = { a: 'a-nouns', b: 'b-be', c: 'c-three', d: 'd-long', e: 'e-nasty', f: 'f-pairs', g: 'g-empty', h: 'h-one' };
export async function mock(TT, id = 'a', o = {}) {
  const src = FILES[id] ? await (await fetch(`/shared/future/tests/lessons/${FILES[id]}.txt`)).text() : id.replace(/\|/g, '\n'), { show } = await import('/shared/future/show.js?v=1');
  const L = parseLesson(src), C = makeCourse(L, { seed: o.seed || 7, can: { pic: (w) => !!show.pic(w), sound: !!o.sound } }), G = TT.G, done = [], made = []; G.task = (shape, q) => { const t = JSON.parse(JSON.stringify(C.next(shape, q))); made.push(t); return t; }; G.check = check; G.done = (t, ok, tries) => { done.push([t.type, t.full, ok, tries].join(' · ')); if (TT.G.host !== false) C.done(t, ok, tries); }; G.mockDone = done; G.mockMade = made;
  const gap = /_{2,}/; G._question = () => { const t = G.task('pick', { n: 3 }), x = t.ask.text || '', at = x.match(gap), before = at ? x.slice(0, at.index) : (x || t.ask.tr || '') + ' ', after = at ? x.slice(at.index + at[0].length) : ''; return { before, after, words: t.give.map((g) => ({ text: g.t, ok: !!g.ok })), correct: t.give.findIndex((g) => g.ok), right: t.right, task: t }; };
  return `${L.words.length} words, ${L.sentences.length} sentences, ${L.pairs.length} pairs`;
}
