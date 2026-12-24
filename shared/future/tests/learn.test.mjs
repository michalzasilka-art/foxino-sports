// DOES HE MEET EVERY WORD OFTEN ENOUGH?  (Coder 5, 24 Dec 2026)      node shared/future/tests/learn.test.mjs [child 0.5] [file or part of a name]
// A made-up child plays the eight planets with every test lesson and ten of the ready ones. This counts what the LESSON ENGINE brings, it does not prove that a real child learns.
//   once .. three   how many of 100 words and sentences he met at least 1, 2, 3 times on the whole way          ways   … in at least two different ways (kinds of tasks)
//   planet          the same for ONE planet (what he meets there at least once)                                back   of 100 wrong answers: how many came again, and after how many tasks (the middle one)
//   again           a second day, one planet: how many of the 11 tasks are something he knew the day before          new   how many of 100 tasks bring something he has never met (a child who gets much wrong: node … 0.05)
//   first, last     how many of 100 answers are right on the first two planets and on the last two (the made-up child: each time he sees the right answer he knows it a little better)
// The tasks of each planet: WAY below, counted from the game on 24 Dec 2026 with night/tools/tttempo.cjs (one child ALONE, lesson b; lesson a differs by one task). Two players have two tasks more on planet 4
import fs from 'fs'; import { createRequire } from 'module'; import { parseLesson, fromPack, makeCourse, rng, norm } from '../lesson.js';
const x = (n, s, q) => Array.from({ length: n }, () => [s, q]);
const P3 = ['pick', { n: 3, max: 40 }], B6 = ['build', { n: 6, max: 60 }], M3 = ['match', { n: 3 }], S3 = ['share', { n: 3, max: 30 }], BW = ['build', { of: 'word', n: 10 }], A3 = ['pick', { n: 3, again: 1 }];
export const WAY = { l1: [P3, P3, B6, P3, P3, B6, P3, P3, P3, B6, P3, B6, P3, B6], l2: [M3, P3, M3, P3, P3, P3], l3: [...x(3, ...P3), S3, ...x(5, ...P3)], l4: [...x(2, ...P3), ...x(3, 'pick', { n: 2, max: 60 }), ...x(2, 'pick', { n: 4, max: 30 }), ...x(2, 'pick', { n: 2, max: 60 }), P3], l5: [BW, BW, P3, P3, BW, BW, P3, P3, BW], l6: [P3, B6, B6, P3, P3, B6, B6, P3, P3, P3], l7: [...x(8, ...P3), ['build', { n: 5 }]], l8: [A3, ['build', { n: 6, again: 1 }], ['match', { n: 2 }], A3, A3, A3, ['share', { n: 2 }], P3, P3, P3] };
const dir = new URL('./lessons/', import.meta.url), START = +(process.argv[2] || 0.4), only = process.argv[3] || '', LS = fs.readdirSync(dir).filter((f) => f.endsWith('.txt')).map((f) => [f.replace('.txt', ''), parseLesson(fs.readFileSync(new URL(f, dir), 'utf8'))]);
globalThis.window = {}; createRequire(import.meta.url)('../../../penalty/packages.js'); const P = window.GUMMY_PACKAGES || []; for (let i = 0; i < 10 && P.length; i++) { const p = P[Math.floor((i + 0.5) * P.length / 10)]; LS.push([p.title.slice(0, 22), fromPack(p)]); }
const mid = (a) => (a.length ? a.slice().sort((p, q) => p - q)[a.length >> 1] : 0), pc = (a, b) => (b ? Math.round(100 * a / b) : 0), out = [];
export function play(L, seed, start = START) {
  const R = rng(seed), know = {}, met = {}, ways = {}, wrong = [], back = [], half = [[0, 0], [0, 0]]; let mem = null, n = 0, fresh = 0; const perPlanet = [];
  const keys = [...L.words.filter((w) => !w.form || !L.sentences.length).map((w) => w.key), ...L.sentences.map((s) => s.key)];
  Object.keys(WAY).forEach((id, pi) => {
    const C = makeCourse(L, { seed: seed * 31 + pi, mem, day: 100, can: { pic: () => false, sound: true } }), here = new Set();
    for (const [shape, q] of WAY[id]) {
      const t = C.next(shape, q); n++; let all = true; if (!met[t.key]) fresh++;
      for (const k0 of t.of) { const k = k0.replace(/\/2$/, ''); for (const w of [...wrong]) if (w.k === k) { back.push(n - w.n); wrong.splice(wrong.indexOf(w), 1); }
        const s = know[k] ?? start * R(), guess = shape === 'pick' ? 1 / t.give.length : shape === 'build' ? 0.15 : 0.35, ok = R() < s + (1 - s) * guess; if (!ok) { all = false; wrong.push({ k, n }); }
        know[k] = Math.min(1, s + (1 - s) * (shape === 'build' ? 0.4 : 0.3)); met[k] = (met[k] || 0) + 1; (ways[k] = ways[k] || new Set()).add(t.type); here.add(k); if (pi < 2 || pi > 5) { const h = half[pi < 2 ? 0 : 1]; h[1]++; if (ok) h[0]++; } }
      C.done(t, true, all ? 1 : 2); }
    mem = JSON.parse(JSON.stringify(C.memory())); perPlanet.push(pc(keys.filter((k) => here.has(k)).length, keys.length)); });
  const day2 = makeCourse(L, { seed: seed * 7, mem: JSON.parse(JSON.stringify(mem)), day: 101, can: { pic: () => false, sound: true } }); let again = 0; for (const [s, q] of WAY.l4) { const t = day2.next(s, q); if (mem.k[t.key] && mem.k[t.key][1] + mem.k[t.key][2] > 2) again++; day2.done(t, true, 1); }
  const at = (m) => pc(keys.filter((k) => (met[k] || 0) >= m).length, keys.length);
  return { items: keys.length, once: at(1), two: at(2), three: at(3), ways: pc(keys.filter((k) => ways[k] && ways[k].size > 1).length, keys.length), planet: mid(perPlanet), l4: perPlanet[3], back: pc(back.length, back.length + wrong.length), after: mid(back), first: pc(...half[0]), last: pc(...half[1]), again, fresh: pc(fresh, n), never: keys.filter((k) => !met[k]) };
}
if (process.argv[1] && process.argv[1].endsWith('learn.test.mjs')) { let bad = 0;
  for (const [name, L] of LS) { if (only && !name.includes(only)) continue; const A = [1, 2, 3, 4, 5, 6, 7, 8].map((s) => play(L, s)), m = (k) => Math.round(A.reduce((a, b) => a + b[k], 0) / A.length); out.push({ lesson: name, items: A[0].items, once: m('once'), two: m('two'), three: m('three'), ways: m('ways'), planet: m('planet'), l4: m('l4'), 'back%': m('back'), after: m('after'), first: m('first'), last: m('last'), again: m('again'), new: m('fresh') }); if (A[0].items && ((A[0].items <= 10 && m('three') < 100) || (A[0].items <= 20 && m('three') < 85))) { bad++; console.log('TOO SELDOM:', name, m('three')); } }
  console.table(out); console.log(bad ? `${bad} short lessons in which too many words come less than three times` : 'three times or more: every word of the lessons with up to 10, at least 85 of 100 in those with up to 20'); process.exit(bad ? 1 : 0); }
