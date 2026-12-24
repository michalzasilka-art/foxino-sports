// FUTURE KIT · A WORD IN PIECES ONE CAN SAY (Coder 1, 24 Dec 2026): el|ep|ha|nt nobody can read aloud, ele|ph|ant one can. No page, no files, runs in node too (tests/syllables.test.mjs).
//   import { pieces } from './syllables.js?v=1';
//   pieces('ice cream', 4)  ->  { parts: ['ice', 'cr', 'eam'], slots: [{ len: 3, sep: '' }, { len: 2, sep: ' ' }, { len: 3, sep: '' }] }     put together (with sep) they always give the word again
//   short words (no more letters than `max`) come letter by letter: d|o|g. Longer ones by their sounds; a script or a "word" without vowels is cut evenly, as before
// How: 1. one piece for each vowel sound; consonants between two vowels are shared so that the next piece begins as English words begin (sand|wich, um|brel|la, foot|ball)   2. sh ch th ph ck ng qu … are never cut   3. a lonely vowel goes to its neighbour (ele|phant)
//      4. fewer than three pieces: the longest one is opened after its first sounds (cr|eam)   5. more than `max`: the shortest neighbours are joined
const SEG = typeof Intl !== 'undefined' && Intl.Segmenter ? new Intl.Segmenter('en', { granularity: 'grapheme' }) : null, glyphs = (s) => (SEG ? [...SEG.segment(s)].map((x) => x.segment) : Array.from(s));
const base = (g) => g.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase(), VOWEL = /^[aeiouæœøаеиоуыэюяіїє]$/;
// two letters with one sound, and how an English word may begin
const ONE = new Set('sh ch th ph wh ck ng gh qu'.split(' ')), START = new Set('sh ch th ph wh qu bl br cl cr dr fl fr gl gr pl pr sc sk sl sm sn sp st sw tr tw scr spl spr squ str'.split(' '));
const even = (G, max) => { const size = Math.max(1, Math.ceil(G.length / max)), L = []; for (let i = 0; i < G.length;) { let k = Math.min(size, G.length - i); if (G.length - i - k === 1 && size > 1) k++; L.push(G.slice(i, i + k).join('')); i += k; } return L; };
export function bySound(word, max = 4, min = 3) {
  const G = glyphs(word), B = G.map(base), n = G.length; if (max < 2) return [word]; if (n <= max && min > 1) return G; if (!B.every((b) => /^[a-zßæœøа-яіїєґ'’-]$/.test(b))) return even(G, max);
  const V = B.map((b, i) => (VOWEL.test(b) && !(b === 'u' && B[i - 1] === 'q')) || (b === 'y' && i > 0 && !VOWEL.test(B[i + 1] || ''))), dash = (i) => /[-'’]/.test(B[i]); if (!V.some(Boolean)) return even(G, max);
  // the vowel sounds. An e at the end is silent (house, cake, liked, bikes), but not in ap|ple, ta|ble
  const R = []; for (let i = 0; i < n; i++) if (V[i]) { const a = i; while (V[i + 1]) i++; R.push([a, i]); }
  const z = n - 1, le = n > 3 && B[z] === 'e' && B[z - 1] === 'l' && !V[z - 2] && B[z - 2] !== 'l', two = (B[z - 3] || '') + (B[z - 2] || ''), quiet = B[z] === 'e' ? !V[z - 1] && !le : V[z - 1] && B[z - 1] === 'e' && !V[z - 2] && (B[z] === 'd' ? !/[td]$/.test(two) : B[z] === 's' && !/([sxzcg]|ch|sh)$/.test(two)); if (R.length > 1 && quiet && R[R.length - 1][0] >= z - 1) R.pop();
  const cuts = new Set(); for (let i = 1; i < z; i++) if (B[i] === '-') cuts.add(i + 1);
  for (let r = 0; r + 1 < R.length; r++) { const a = R[r][1] + 1, b = R[r + 1][0], s = B.slice(a, b).join(''); if (/[-'’]/.test(s)) continue; let c = a; if (s === 'y' || s === 'x') c = b; else if (s.length > 1) { if (le && b === z) c = Math.max(a, ONE.has(s.slice(-3, -1)) ? b - 3 : b - 2); else { while (c < b - 1 && !START.has(B.slice(c, b).join(''))) c++; if (c > a && ONE.has(B[c - 1] + B[c])) c++; } } cuts.add(c); }
  let P = [], from = 0; for (const c of [...cuts].sort((x, y) => x - y)) if (c > from && c < n) { P.push([from, c]); from = c; } P.push([from, n]);
  const len = (p) => p[1] - p[0], join = (i) => P.splice(i, 2, [P[i][0], P[i + 1][1]]); for (let i = 0; i < P.length && P.length > 1;) if (len(P[i]) === 1) { join(i > 0 && (i + 1 === P.length || len(P[i - 1]) <= len(P[i + 1])) ? i - 1 : i); i = 0; } else i++;
  // too few: open the longest one after its first sounds, never so that only a silent e is left
  const open = ([a, b]) => { let i = a; while (i < b && !V[i]) i++; if (i === b) return 0; if (i === a) { while (i < b && V[i]) i++; if (i < b - 1 && ONE.has(B[i] + B[i + 1]) && i + 2 === b) return i; } return i > a && i < b && !(i === b - 1 && B[i] === 'e' && b === n && (le || quiet)) && !dash(i) ? i : 0; };
  while (P.length < Math.min(max, min)) { const L = P.map((p, i) => ({ i, c: open(p), l: len(p) })).filter((x) => x.c).sort((x, y) => y.l - x.l || x.i - y.i)[0]; if (!L) break; const [a, b] = P[L.i]; P.splice(L.i, 1, [a, L.c], [L.c, b]); }
  while (P.length > max) { let k = 0; for (let i = 1; i + 1 < P.length; i++) if (len(P[i]) + len(P[i + 1]) < len(P[k]) + len(P[k + 1])) k = i; join(k); }
  return P.length < 2 && min > 1 ? even(G, max) : P.map(([a, b]) => G.slice(a, b).join(''));
}
// a word or a phrase: every word gets its share of the pieces, at least one
export function pieces(text, max = 4) {
  const ws = text.split(' ').filter(Boolean), g = ws.map((w) => glyphs(w).length), all = g.reduce((a, b) => a + b, 0); let L;
  if (ws.length === 1) L = [bySound(text.trim(), max)]; else if (all <= max) L = ws.map(glyphs); else { L = ws.map((w) => [w]); const most = ws.map((w, i) => (g[i] < 2 ? 1 : bySound(w, max, 1).length)); let left = max - ws.length;
    const give = (can) => { while (left > 0) { let k = -1; for (let i = 0; i < ws.length; i++) if (can(i) && (k < 0 || g[i] / L[i].length > g[k] / L[k].length)) k = i; if (k < 0) return; const m = L[k].length + 1, was = L[k].length; L[k] = bySound(ws[k], m, m); left--; if (L[k].length === was) return; if (L.flat().length >= 3 && ws.every((w, i) => L[i].length >= most[i])) return; } };
    give((i) => L[i].length < most[i]); if (L.flat().length < 3) give((i) => L[i].length < g[i]); }
  const parts = [], slots = []; L.forEach((l, wi) => l.forEach((t, i) => { parts.push(t); slots.push({ len: glyphs(t).length, sep: i === 0 && wi > 0 ? ' ' : '' }); })); return { parts, slots };
}
