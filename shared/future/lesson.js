// FUTURE KIT · THE LESSON: any words and sentences become tasks (lead, 24 Dec 2026). Michal: "whatever words or sentences I put in, it will still be okay".
// No three.js, no page, no files: it runs in node too (shared/future/tests/lesson.test.mjs). Modelled on the 22 card types of the school's Flash Cards.
//   import { parseLesson, fromPack, makeCourse } from '/shared/future/lesson.js?v=1';
//   const L = parseLesson(text)     what the teacher typed: one line = one word or sentence        or  fromPack(pack)  one of the 196 packages (merged ones too)
//   const C = makeCourse(L, { seed, can: { pic: (word) => true | false, key: (word) => its picture, sound: true | false } })     show.can of show.js has all three. key keeps two words with one picture (big, large) apart. The same seed and the same `can` on both devices (the host says it) = the same tasks
//   const t = C.next('pick' | 'build' | 'match' | 'share', { n, max, of, stage, sound: false })     always gives a task, with every lesson
//   C.done(t, ok, tries)     at the end of it: wrong = comes back two tasks later and in the last level (C.next(…, { again: 1 })), right = harder the next time
//   C.report() -> [{ en, full, tr, pic, ok, no, level }] for the result card      C.memory() -> small plain object, makeCourse(L, { mem }) goes on from there
//
// WHAT ONE CAN TYPE   dog · dog = pes · dog 🐶 · ice cream · dog, cat, mouse · I am happy. · I [am|is|are] happy. · I *am* happy. · She ___ happy. = is · She is happy. -> Is she happy? · Where? = park · — Are you Tom? — Yes, I am. · # title
// A TASK   { shape, type, key, ask, right, full, … }
//   ask   { text, pic, sound, tr, hint, letters }   what the one has who asks (text may hold a gap: GAP). pic = the WORD whose picture is meant, sound = the text to be spoken. There is always at least one of text, pic, sound, tr, letters
//   pick:  give [{ t, ok }]  as: 'text' | 'pic' | 'sound'   exactly one is right
//   build: parts [{ t }] mixed, want ['…'] the pieces in the right order, join '' or ' ', slots [{ len, sep }] (sep = what stands fixed before it, for example a space), ghost 0 none · 1 stays · 2 fades
//   match: pairs [{ a, b }] each { t } | { pic } | { sound }; order [j] = the b side mixed · also [[i, j]] = combinations that are right too
//   share: rows [{ before, after, pic, tr, letters, right }], parts [{ t }] mixed (maybe one too many)
//   right = the answer, full = the whole right word or sentence, to be shown and spoken afterwards · of = the keys of the words and sentences in it
//   A task is plain JSON (it can travel to the other device). Outside: check(t, answer)  pick: index · build: ['…'] · match: [i, j] · share: [row, 'text']      fits(t, i, 'text') = may this piece stand at place i (build)
//   letters = 'd__' : the first letters of what is missing, when without them more than one answer would be right; show it INSIDE the gap
export const GAP = '____';
export const fits = (t, i, x) => i >= 0 && i < t.want.length && (t.join ? tidy(x) === tidy(t.want[i]) : x === t.want[i]);
export function check(t, a) { if (t.shape === 'pick') return !!(t.give[a] && t.give[a].ok); if (t.shape === 'build') return a.length === t.want.length && a.every((x, i) => fits(t, i, x)); if (t.shape === 'match') return a[0] === a[1] || t.also.some((p) => p[0] === a[0] && p[1] === a[1]); return norm(t.rows[a[0]].right) === norm(a[1]); }
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), tidy = (s) => String(s).replace(/[‘’‛`´]/g, "'").replace(/[“”„]/g, '"').replace(/ /g, ' ').replace(/[ \t]+/g, ' ').trim();
export const norm = (s) => tidy(s).toLowerCase().normalize('NFC');
const EMOJI = /(?:[\u{1F1E6}-\u{1F1FF}]{2}|\p{Extended_Pictographic}(?:️|[\u{1F3FB}-\u{1F3FF}]|‍\p{Extended_Pictographic}️?)*)/gu;
export function rng(seed = 1) { let s = (seed >>> 0) || 1; const R = () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; R.int = (n) => Math.floor(R() * n); R.pick = (L) => L[R.int(L.length)]; R.shuffle = (L) => { const a = L.slice(); for (let i = a.length - 1; i > 0; i--) { const j = R.int(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; }; return R; }
const hash = (s) => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.codePointAt(0), 16777619); return h >>> 0; };
const SEG = typeof Intl !== 'undefined' && Intl.Segmenter ? new Intl.Segmenter('en', { granularity: 'grapheme' }) : null, glyphs = (s) => (SEG ? [...SEG.segment(s)].map((x) => x.segment) : Array.from(s)), count = (s) => s.split(' ').filter(Boolean).length;
const uniq = (L, f = norm) => { const S = new Set(); return L.filter((x) => { const k = f(x); if (S.has(k)) return false; S.add(k); return true; }); };

// ---------- 1. what was typed
const HINT = /\s*\(([^()]{1,30})\)/;
const sentence = (before, right, after, o = {}) => { const hint = (after.match(/^\s*\(([^()]{1,30})\)/) || [])[1] || o.hint || ''; const a = after.replace(/^\s*\(([^()]{1,30})\)/, ''), full = tidy(before + right + a); return { before, after: a, right, wrong: uniq((o.wrong || []).map(tidy).filter((w) => w && norm(w) !== norm(right))), hint, text: full, tr: o.tr || '', to: o.to || '', r: o.r || 0, pic: o.pic || '', key: 's:' + norm(full) + (right ? '|' + norm(before).length : '') }; };
// "I [am|is|are] (be) happy, [aren't|isn't] I?" -> one sentence for each gap, the other gaps filled in
export function gaps(line, o = {}) {
  const P = [], re = /\[([^\]]+)\]|\{([^}]+)\}|\*([^*]+)\*/g; let m; while ((m = re.exec(line))) P.push({ i: m.index, e: m.index + m[0].length, w: (m[1] || m[2] || m[3]).split('|').map(tidy).filter(Boolean) });
  const Q = P.filter((p) => p.w.length); if (!Q.length) return [];
  return Q.map((p) => { const fill = (a, b) => { let s = '', k = a; for (const q of Q) if (q !== p && q.i >= a && q.e <= b) { s += line.slice(k, q.i) + q.w[0]; k = q.e; } return s + line.slice(k, b); }; const before = fill(0, p.i), after = fill(p.e, line.length); const own = after.match(/^\s*\(([^()]{1,30})\)/), rest = after.slice(own ? own[0].length : 0).replace(new RegExp(HINT, 'g'), ''); return sentence(Q.length > 1 ? before.replace(new RegExp(HINT, 'g'), '') : before, p.w[0], (own ? own[0] : '') + (Q.length > 1 ? rest : after.slice(own ? own[0].length : 0)), { ...o, wrong: p.w.slice(1) }); });
}
const isSentence = (s) => { const n = count(s); return /^—/.test(s) || (/[.!?…]["')]?$/.test(s) ? n >= 3 : n >= 5); };
export function parseLesson(text, o = {}) {
  const L = { title: o.title || '', words: [], sentences: [], pairs: [], left: [] }; let lines = String(text || '').replace(/\r/g, '').split('\n');
  for (let raw of lines) {
    let l = tidy(raw.replace(/\t+/g, ' = ')); if (!l) continue; if (l[0] === '#') { L.title = L.title || tidy(l.replace(/^#+/, '')); continue; }
    if (!/^—.*\s—\s/.test(l)) l = l.replace(/^(?:[-•*·–—▪►]\s+|\(?\d{1,3}[.)]\s+)/, ''); if (/^".*"$/.test(l) && l.slice(1, -1).indexOf('"') < 0) l = tidy(l.slice(1, -1));
    const pics = l.match(EMOJI) || [], pic = pics[0] || ''; if (pic) l = tidy(l.replace(EMOJI, ' ')).replace(/\s*=\s*$/, '').replace(/^\s*=\s*/, ''); if (!l || l.length > 400) { if (raw.trim()) L.left.push(raw.trim().slice(0, 60)); continue; }
    const to = l.split(/\s*(?:->|→|=>)\s*/); if (to.length === 2 && to[0] && to[1]) { L.sentences.push(sentence(to[0], '', '', { to: to[1], pic })); L.sentences.push(sentence(to[1], '', '', { pic })); continue; }
    let a = l, b = ''; { const i = l.indexOf('='); if (i > 0 && !/\[[^\]]*=/.test(l)) { a = tidy(l.slice(0, i)); b = tidy(l.slice(i + 1)); } else if (!/^—/.test(l)) { const m = l.match(/^(.+?)\s+[–—-]\s+(.+)$/); if (m && count(m[1]) <= 3 && !/[.!?]$/.test(m[1])) { a = m[1]; b = m[2]; } } }
    if (/_{2,}|\.{4,}|…{2,}/.test(a)) { const g = a.match(/_{2,}|\.{4,}|…{2,}/), at = g.index, br = a.match(/\(([^()]+)\)\s*[.!?]?\s*$/); const right = b || (br ? br[1] : ''); if (right) { const w = right.split(/\s*[|/]\s*/); L.sentences.push(sentence(a.slice(0, at), w[0], a.slice(at + g[0].length).replace(b ? /$^/ : /\s*\([^()]+\)(\s*[.!?]?\s*)$/, '$1'), { wrong: w.slice(1), pic })); continue; } a = a.replace(/_{2,}/g, ' '); }
    if (/\[[^\]]+\]|\{[^}]+\}|\*[^*]+\*/.test(a)) { const G = gaps(a, { tr: b, pic }); if (G.length) { L.sentences.push(...G); continue; } }
    if (b && /\?$/.test(a) && count(a) <= 2) { for (const x of b.split(/\s*,\s*/)) if (x) L.pairs.push({ a, b: x }); continue; }
    if (isSentence(a)) { L.sentences.push(sentence(a, '', '', { tr: b, pic })); continue; }
    const parts = b ? [a] : a.split(/\s*[,;]\s*/).filter(Boolean); if (parts.length > 1 && !parts.every((p) => count(p) <= 4)) { L.sentences.push(sentence(a, '', '', { pic })); continue; }
    for (const p of parts) { const en = tidy(p.replace(/[.,;:]$/, '')); if (en) L.words.push({ en, tr: b, pic: parts.length === 1 ? pic : '', key: 'w:' + norm(en) }); }
  }
  return finish(L);
}
export function fromPack(pk) {
  const L = { title: pk.title || '', id: pk.id, kind: pk.kind, words: [], sentences: [], pairs: [], left: [] };
  (pk.rounds || []).forEach((R, r) => { for (const q of R) for (const s of gaps(tidy(q), { r })) L.sentences.push(s); });
  const vocab = pk.kind === 'Vocabulary'; for (const s of L.sentences) if (s.right && count(s.right) <= 3 && s.right.length <= 24 && !/[?!]$/.test(s.right)) L.words.push({ en: /^[A-Z][a-z]/.test(s.right) && !s.before.trim() ? s.right[0].toLowerCase() + s.right.slice(1) : s.right, tr: '', pic: '', form: !vocab, key: 'w:' + norm(s.right) });
  return finish(L);
}
function finish(L) { L.words = uniq(L.words, (w) => norm(w.en)).slice(0, 400); L.sentences = uniq(L.sentences, (s) => s.key).slice(0, 700); L.pairs = L.pairs.slice(0, 200); if (!L.words.length && !L.sentences.length && L.pairs.length) L.words = uniq(L.pairs.map((p) => ({ en: p.b, tr: p.a, pic: '', key: 'w:' + norm(p.b) })), (w) => norm(w.en)); L.empty = !L.words.length && !L.sentences.length; return L; }

// ---------- 2. wrong answers that are really wrong
const SETS = [['am', 'is', 'are'], ['was', 'were'], ["wasn't", "weren't"], ["isn't", "aren't"], ["don't", "doesn't"], ['do', 'does'], ['has', 'have'], ["hasn't", "haven't"], ['a', 'an'], ['this', 'these'], ['those', 'that'], ['much', 'many'], ['go', 'goes']];   // (only pairs of which never two are right in one sentence: he / she, in / under, what / where are not here)
const COMMON = ['dog', 'house', 'green', 'apple', 'run', 'water', 'school', 'happy', 'window', 'table', 'morning', 'chair', 'teacher', 'garden', 'small', 'birthday', 'elephant', 'seven', 'listen', 'big'];
const VOW = 'aeiou';
export function misspell(w, R) { const g = glyphs(w), L = g.length; for (let k = 0; k < 24; k++) { const a = g.slice(), i = R.int(L), c = a[i]; if (!/\p{L}/u.test(c)) continue; const m = R.int(4); if (m === 0 && i + 1 < L && /\p{L}/u.test(a[i + 1]) && a[i] !== a[i + 1]) [a[i], a[i + 1]] = [a[i + 1], a[i]]; else if (m === 1 && L > 3) a.splice(i, 1); else if (m === 2) a.splice(i, 0, c.toLowerCase()); else if (VOW.includes(c.toLowerCase())) { let v = VOW[R.int(5)]; if (v === c.toLowerCase()) v = VOW[(VOW.indexOf(v) + 1) % 5]; a[i] = c === c.toUpperCase() ? v.toUpperCase() : v; } else continue; const s = a.join(''); if (norm(s) !== norm(w)) return s; } return w + (/[a-z]$/i.test(w) ? w.slice(-1) : 'x'); }
const like = (t, m) => (/^I\b/.test(t) || !t ? t : /^[A-Z]/.test(m) && !/^I\b/.test(m) ? t[0].toUpperCase() + t.slice(1) : t);

// ---------- 3. the tasks
export function makeCourse(L, o = {}) {
  const R = rng((o.seed || 1) ^ hash(L.title + '|' + L.words.length + '|' + L.sentences.length)), can = { pic: () => false, sound: false, ...(o.can || {}) }, MEM = { ...((o.mem || {}).k || {}) }, seen = {}, last = {}, wrongOnes = ((o.mem || {}).w || []).map((key) => ({ key, turn: -9 })); let turn = 0;
  if (L.empty) L = parseLesson(COMMON.slice(0, 8).join('\n'));
  const W = L.words.map((w) => { const has = w.pic || (can.pic(w.en) ? w.en : ''); return { ...w, has, face: (has && can.key && can.key(has)) || has }; }),   /* (face = the picture itself: two words can have the same one, then never both in one question) */ BY = {}; for (const w of W) BY[norm(w.en)] = w;
  // the picture that a text would have. Under a picture never stand two words that both fit it: not as answers, not as pairs, not as rows and parts
  const LOOK = {}, look = (t) => { const k = norm(t); return BY[k] ? BY[k].face : (LOOK[k] ??= (can.key && can.key(t)) || ''); };
  const S = L.sentences.map((s) => ({ ...s })), G = S.filter((s) => s.right), forms = W.length && W.every((w) => w.form);
  // A LONG LESSON IS LEARNED PIECE BY PIECE: `FEW` words or sentences at a time, each until it was there three times (the planets before counted too), then new ones come. With 45 sentences he would else meet every one of them once and learn none
  let openT = -1, openN = 0, backT = -9; const DAY = o.day ?? Math.floor(Date.now() / 864e5), ALL = [...new Set([...L.words, ...L.sentences].map((x) => x.key))], FEW = 8, OLD = Object.fromEntries(Object.entries(MEM).map(([k, m]) => [k, m[1] + m[2]])), at = {}, met = (k) => (seen[k] || 0) + (OLD[k] || 0), open = () => { if (openT !== turn) { openT = turn; openN = 0; for (const x of ALL) { const c = met(x); if (c && c < 3) openN++; } } return openN; }, rank = (k) => { const n = met(k); if (n > 2) return !seen[k] && MEM[k] && MEM[k][3] < DAY && turn % 3 === 2 ? -1 : n; if (n) return open() >= FEW ? 0 : turn - (at[k] || -9) > 3 ? 0.5 : 1; return 0.6; };   // (small = first. What he knows from another day comes once more: every third task)
  // words or sentences now? More often the kind of which something is still missing
  const need = (words, k) => { if (!S.length || !words.length) return k; let a = 9, b = 9; for (const x of S) a = Math.min(a, rank(x.key)); for (const x of words) b = Math.min(b, rank(x.key)); return a > 2 && b < 2 ? 0.12 : b > 2 && a < 2 ? 0.88 : k; };
  const lv = (k) => (MEM[k] ? MEM[k][0] : 0);
  // a sentence without a gap gets one: a word of the lesson, else a small word that one can mix up, else its longest word
  const gapOf = (s) => { if (s.right) return s; if (s.auto) return s.auto; const t = s.text, find = (w) => { const m = t.match(new RegExp('(^|[^\\p{L}\'])(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')(?=$|[^\\p{L}\'])', 'iu')); return m ? [m.index + m[1].length, m[2]] : null; }; let hit = null, wrong = [];
    for (const w of R.shuffle(W)) { if (w.en.length < 2 || norm(w.en) === norm(t)) continue; const f = find(w.en); if (f) { hit = f; break; } }
    if (!hit) for (const set of R.shuffle(SETS)) { for (const w of set) { const f = find(w); if (f && w !== 'that') { hit = f; wrong = set.filter((x) => x !== w); break; } } if (hit) break; }
    if (!hit) { const T = [...t.matchAll(/\p{L}[\p{L}'-]*/gu)].filter((m) => m[0].length > 2).sort((a, b) => b[0].length - a[0].length)[0] || [...t.matchAll(/\S+/g)][0]; hit = [T.index, T[0]]; }
    return (s.auto = { by: wrong.length ? '' : letters(hit[1]), ...s, before: t.slice(0, hit[0]), right: hit[1], after: t.slice(hit[0] + hit[1].length), wrong }); };
  const askGap = (s, x) => ({ text: (s.before + GAP + s.after).trim(), hint: s.hint, tr: s.tr, pic: s.pic || '', ...(x || s.by ? { letters: x ? letters(s.right) : s.by } : {}) }), tok = (s) => s.split(' ').filter(Boolean), cut = (T, max) => { if (T.length <= max) return T; const out = [], n = T.length; for (let i = 0; i < max; i++) out.push(T.slice(Math.round(i * n / max), Math.round((i + 1) * n / max)).join(' ')); return out; };
  // n answers that are wrong for `right`: those of the teacher, other words of the lesson, words of the other sentences, a wrong spelling
  const others = (right, n, pool = [], also = [], word = false) => { const no = new Set([norm(right), ...also.map(norm)]), seenLook = new Set(word ? [look(right)] : []), out = [], add = (x) => { const k = norm(x || ''), l = word && k ? look(x) : ''; if (!k || no.has(k) || out.length >= n || (l && seenLook.has(l))) return; no.add(k); if (l) seenLook.add(l); out.push(word ? x : like(x, right)); }; for (const p of pool) add(p); if (out.length < n) { const len = right.length, form = !!(BY[norm(right)] || {}).form; for (const w of R.shuffle(W).sort((a, b) => Math.abs(a.en.length - len) - Math.abs(b.en.length - len))) if (!w.form || form) add(w.en); } for (let k = 0; out.length < n && k < 40; k++) add(misspell(right, R)); return out; };
  const same = (a, b) => norm(a.en) === norm(b.en) || (a.tr && b.tr && norm(a.tr) === norm(b.tr)) || (a.face && a.face === b.face);
  const letters = (w) => { const g = glyphs(w), n = g.filter((c) => /[\p{L}\p{N}]/u.test(c)).length, show = n < 3 ? 0 : Math.max(1, Math.round(n * 0.34)); let k = 0; if (!show) return g.map((c) => (/[\p{L}\p{N}]/u.test(c) ? '_' : c)).join(''); return g.map((c) => (/[\p{L}\p{N}]/u.test(c) ? (k++ % Math.max(2, Math.round(n / show)) === 0 ? c : '_') : c)).join(''); };
  const fitsLetters = (a, w) => { const x = glyphs(a), y = glyphs(w); return x.length === y.length && x.every((c, i) => c === '_' || c.toLowerCase() === y[i].toLowerCase()); };

  const wrongIn = (r, x) => (r.wrong || []).some((y) => norm(y) === norm(x)), clear = (r, x) => wrongIn(r, x) || !fitsLetters(letters(r.right), x), both = (a, b) => clear(a, b.right) && clear(b, a.right), help = (Q, also = []) => { for (const r of Q) if (r.by || [...Q.filter((x) => x !== r).map((x) => x.right), ...also].some((x) => !wrongIn(r, x))) r.letters = letters(r.right); };

  // which word or sentence comes now: what was wrong first (two tasks later), then what was seen least
  function choose(pool, f = () => true) { let P = pool.filter(f); if (!P.length) P = pool; if (!P.length) return null; const back = wrongOnes.find((x) => (x.now || (turn - x.turn >= 2 && turn - backT > 1)) && P.some((i) => i.key === x.key)); /* (at most every second task an old mistake: he who gets much wrong sees something new too) */ if (back) { backT = turn; wrongOnes.splice(wrongOnes.indexOf(back), 1); return P.find((i) => i.key === back.key); } let m = 1e9; for (const i of P) m = Math.min(m, rank(i.key)); let Q = P.filter((i) => rank(i.key) === m); if (Q.length > 1) Q = Q.filter((i) => i.key !== last.key); if (Q.length > 3 && m < 1) Q = Q.sort((a, b) => (at[a.key] || 0) - (at[b.key] || 0)).slice(0, 3); const lo = Math.min(...Q.map((i) => i.r || 0)); if (Q.length > 6) { const e = Q.filter((i) => (i.r || 0) === lo); if (e.length) Q = e; } return R.pick(Q); }
  const askWord = (w, lvl) => { const a = {}; if (w.has) a.pic = w.has; if (w.tr) a.tr = w.tr; if (can.sound && (lvl > 0 || (!a.pic && !a.tr))) a.sound = w.en; if (!a.pic && !a.tr) { const s = S.find((x) => x.right && norm(x.right) === norm(w.en) && x.text.length < 70); if (s) { a.text = (s.before + GAP + s.after).trim(); a.hint = s.hint; } else if (!a.sound) a.letters = letters(w.en); } return a; };
  const finishTask = (t) => { turn++; t.n = turn; for (const k of t.keys || [t.key]) at[k] = turn; seen[t.key] = (seen[t.key] || 0) + 1; last.key = t.key; last.type = t.type; t.of = t.keys || [t.key]; delete t.keys; return t; };

  function pick(q) {
    const n = cl(q.n || 3, 2, 4), max = q.max || 90, words = W.filter((w) => !w.form), useS = S.length && (!words.length || (q.of === 'sentence') || (q.of !== 'word' && R() < need(words, 0.5)));
    if (!useS) { const w = choose(words.length ? words : W), l = q.stage ?? lv(w.key), pics = words.filter((x) => x.has && !same(x, w)), T = [];
      T.push('CHOICE_TEXT'); if (w.has && uniq(pics, (x) => x.face).length >= n - 1) T.push('CHOICE_IMAGE'); if (can.sound && (w.has || w.tr) && l > 0 && words.filter((x) => !same(x, w)).length >= n - 1) T.push('CHOICE_SOUND'); /* (only real words: a misspelled one sounds like the right one) */ const type = q.type && T.includes(q.type) ? q.type : R.pick(T.filter((t) => t !== last.type).length ? T.filter((t) => t !== last.type) : T);
      const bad = type === 'CHOICE_IMAGE' ? uniq(R.shuffle(pics), (x) => x.face).slice(0, n - 1).map((x) => x.en) : null, ask = type === 'CHOICE_IMAGE' ? { text: w.en, ...(can.sound ? { sound: w.en } : {}) } : askWord(w, l); if (type === 'CHOICE_SOUND') delete ask.sound;
      const give = R.shuffle([w.en, ...(bad || others(w.en, n - 1, R.shuffle(words.filter((x) => !same(x, w))).map((x) => x.en), [...words.filter((x) => same(x, w)).map((x) => x.en)], true).filter((x) => (!ask.letters || !fitsLetters(ask.letters, x)) && (type !== 'CHOICE_SOUND' || BY[norm(x)])))]); for (let k = 0; give.length < 2 && k < 20; k++) { const x = R.pick(COMMON); if (norm(x) !== norm(w.en) && !give.includes(x) && !(ask.letters && fitsLetters(ask.letters, x)) && !(look(x) && give.some((g) => look(g) === look(x)))) give.push(x); }
      return { shape: 'pick', type, key: w.key, ask, as: type === 'CHOICE_IMAGE' ? 'pic' : type === 'CHOICE_SOUND' ? 'sound' : 'text', give: give.map((t) => ({ t, ok: t === w.en, pic: (BY[norm(t)] || {}).has || '' })), right: w.en, full: ask.text ? ask.text.replace(GAP, w.en) : w.en };
    }
    const s0 = choose(S, (x) => x.text.length <= max), s = gapOf(s0), chat = /^—/.test(s.text), bad = s.wrong.length ? uniq(R.shuffle(s.wrong).map((x) => like(x, s.right))).slice(0, n - 1) : others(s.right, n - 1).filter((x) => !fitsLetters(s.by, x)), l = q.stage ?? lv(s.key), whole = l > 1 && can.sound && n >= 3 && s.text.length <= Math.min(max, 60) && R() < 0.3;
    if (whole) { const all = R.shuffle([s.text, ...bad.map((b) => tidy(s.before + b + s.after))]); return { shape: 'pick', type: 'MULTIPLE_CHOICE_MANY', key: s.key, ask: { sound: s.text, tr: s.tr }, as: 'text', long: true, give: all.map((t) => ({ t, ok: t === s.text })), right: s.text, full: s.text }; }
    while (!bad.length) bad.push(misspell(s.right, R)); const w = R.shuffle([s.right, ...bad]); return { shape: 'pick', type: chat ? 'GAPFILL_OPTIONS_DIALOGUE_MINI' : w.length === 2 ? 'MULTIPLE_CHOICE_BINARY' : 'GAPFILL_OPTIONS_SENTENCES', key: s.key, ask: askGap(s), as: 'text', give: w.map((t) => ({ t, ok: t === s.right })), right: s.right, full: s.text };
  }

  const pieces = (w, max) => { const parts = [], slots = []; const ws = w.split(' '), total = glyphs(w.replace(/ /g, '')).length, size = Math.max(1, Math.ceil(total / max)); ws.forEach((x, wi) => { const g = glyphs(x); let i = 0; while (i < g.length) { let k = Math.min(size, g.length - i); if (g.length - i - k === 1 && size > 1) k++; const t = g.slice(i, i + k).join(''); slots.push({ len: k, sep: i === 0 && wi > 0 ? ' ' : '' }); parts.push(t); i += k; } }); return { parts, slots }; };
  const build = (type, key, parts, slots, join, right, full, ask, extra, ghost) => { const P = parts.map((t) => ({ t })), X = extra.map((t) => ({ t, extra: 1 })); let mix = R.shuffle([...P, ...X]); for (let k = 0; k < 8 && parts.length > 1 && mix.slice(0, parts.length).every((p, i) => p.t === parts[i]); k++) mix = R.shuffle(mix); delete ask.letters; return { shape: 'build', type, key, ask, parts: mix, want: parts, slots, join, ghost, right, full }; };
  const question = (t) => { const m = t.match(/^((?:The |My |Your |His |Her |Our |Their )?[\p{L}']+) (am|is|are|was|were|can) (?!not\b)(.+)\.$/iu); if (!m || /,|—/.test(t)) return ''; const sub = /^(You|He|She|It|We|They|This|That|These|Those|There|The |My |Your |His |Her |Our |Their )/.test(m[1]) ? m[1][0].toLowerCase() + m[1].slice(1) : m[1]; return m[2][0].toUpperCase() + m[2].slice(1) + ' ' + sub + ' ' + m[3] + '?'; };
  function make(q) {
    const max = cl(q.n || 7, 3, 12), words = W.filter((w) => !w.form), phrases = words.filter((w) => count(w.en) >= 3), wantS = q.of === 'sentence' || (q.of !== 'word' && (!words.length || (S.length && R() < need(words, 0.4))));
    if (wantS && (S.length || phrases.length)) { if (!S.length) { const w = choose(phrases), T = cut(tok(w.en), max); return build('WORD_PICKING', w.key, T, T.map((t, i) => ({ len: t.length, sep: i ? ' ' : '' })), ' ', w.en, w.en, { text: w.en, ...askWord(w, 0) }, [], 0); }
      const s = choose(S, (x) => count(x.text) >= 3 && x.text.length <= (q.max || 90)), l = q.stage ?? lv(s.key), other = s.to || (l > 0 && !s.wrongForm ? question(s.text) : ''), full = other || s.text, T = cut(tok(full), max); if (T.length < 2) { const g = pieces(s.text, max); return build('SCRABBLE', s.key, g.parts, g.slots, '', s.text, s.text, { text: s.text }, [], 0); }
      const ask = other ? { text: s.text, hint: /\?$/.test(other) ? 'question' : 'change it' } : { text: s.text, tr: s.tr, pic: s.pic || '', ...(can.sound ? { sound: s.text } : {}) }; if (!other && l > 1 && T.every((x) => !/ /.test(x)) && (s.tr || can.sound)) delete ask.text;
      return build(other ? 'TRANSFORMATION_SENTENCE' : 'WORD_PICKING', s.key, T, T.map((t, i) => ({ len: t.length, sep: i ? ' ' : '' })), ' ', full, full, ask, [], 0); }
    // letters: a word of the lesson, or the word that is missing in a sentence
    const short = words.filter((w) => glyphs(w.en).length <= (q.long ? 99 : 30)); if (q.of !== 'word' && G.length && (!short.length || R() < 0.25)) { const s = choose(G, (x) => !/ /.test(x.right) && x.right.length > 1 && x.right.length <= max && x.text.length <= (q.max || 90)); if (!/ /.test(s.right) && s.right.length > 1) { const g = pieces(s.right, max), ex = g.parts.length <= max - 2 ? R.shuffle(glyphs((s.wrong[0] || 'est').replace(/[^\p{L}]/gu, '')).filter((c) => !g.parts.includes(c))).slice(0, 2) : []; return build('GAPFILL_OPEN', s.key, g.parts, g.slots, '', s.right, s.text, { text: (s.before + GAP + s.after).trim(), hint: s.hint, tr: s.tr }, ex, 0); } }
    const w = choose(short.length ? short : W.length ? W : []); if (!w) { const s = gapOf(choose(S)), g = pieces(s.right, max); return build('GAPFILL_OPEN', s.key, g.parts, g.slots, '', s.right, s.text, { text: (s.before + GAP + s.after).trim(), hint: s.hint }, [], 0); }
    const l = q.stage ?? lv(w.key), g = pieces(w.en, max), ghost = l === 0 ? 1 : l === 1 ? 2 : 0, ask = { ...askWord(w, l), text: w.en }; if (l > 2 && (ask.pic || ask.tr || ask.sound)) delete ask.text;
    return build(ghost === 1 ? 'SCRABBLE_GHOST' : ghost === 2 ? 'SCRABBLE_GHOST_DISAPPEARING' : 'SCRABBLE', w.key, g.parts, g.slots, '', w.en, w.en, ask, [], ghost);
  }

  const halves = (w) => { const g = glyphs(w), k = Math.max(1, Math.ceil(g.length / 2)); return [g.slice(0, k).join(''), g.slice(k).join('')]; };
  function match(q) {
    const n = cl(q.n || 3, 2, 6), P = [], A = new Set(), B = new Set(), T = [], onPic = new Set(), onWord = new Set(), put = (type, key, a, b, full, l = '', word = false) => { const x = JSON.stringify(a), y = JSON.stringify(b).toLowerCase(); if (P.length >= n || A.has(x) || B.has(y) || (l && (onPic.has(l) || (word && onWord.has(l))))) return; A.add(x); B.add(y); if (l) onWord.add(l); if (l && a.pic) onPic.add(l); P.push({ a, b, key, full }); T.push(type); }, sorted = (L0) => { const M = R.shuffle(L0); return M.sort((a, b) => rank(a.key) - rank(b.key) || (wrongOnes.some((x) => x.key === b.key) ? 1 : 0) - (wrongOnes.some((x) => x.key === a.key) ? 1 : 0)); };
    if (L.pairs.length > 1 && q.of !== 'word' && R() < 0.8) for (const p of R.shuffle(L.pairs)) put('MATCH_PAIRS', 'p:' + norm(p.a + p.b), { t: p.a }, { t: p.b }, `${p.a} ${p.b}`, look(p.b));
    const words = W.filter((w) => !w.form), gapsFirst = !words.length || (S.length > 1 && q.of !== 'word' && R() < 0.4);
    const byGap = () => { const C0 = sorted(S).filter((s) => s.text.length <= (q.max || 90)).slice(0, 40).map(gapOf); for (const s of C0) { const k = norm(s.right); if (P.some((p) => p.g && (norm(p.g.right) === k || !both(p.g, s)))) continue; const m = P.length; put('MATCH_PAIRS', s.key, { t: (s.before + GAP + s.after).trim() }, { t: s.right }, s.text, look(s.right)); if (P.length > m) P[m].g = s; } const Q = P.filter((p) => p.g), H = Q.map((p) => ({ by: p.g.by, right: p.g.right, wrong: p.g.wrong })); help(H); Q.forEach((p, i) => { p.wrong = H[i].wrong; if (H[i].letters) p.a.letters = H[i].letters; }); };
    if (gapsFirst) byGap();
    const type = R.pick(['pic', 'tr', 'sound'].filter((t) => (t === 'pic' ? words.filter((w) => w.has).length > 1 : t === 'tr' ? words.filter((w) => w.tr).length > 1 : can.sound && words.length > 1 && turn > 3)).concat(words.length > 1 ? [] : ['none'])) || 'half';
    for (const w of sorted(words)) { const a = type === 'pic' && w.has ? { pic: w.has } : type === 'tr' && w.tr ? { t: w.tr } : type === 'sound' && can.sound ? { sound: w.en } : w.has ? { pic: w.has } : w.tr ? { t: w.tr } : can.sound ? { sound: w.en } : null; if (a) put('CONNECTION', w.key, a, { t: w.en }, w.en, w.face, true); else if (glyphs(w.en).length > 3) { const [x, y] = count(w.en) > 1 ? [w.en.slice(0, w.en.indexOf(' ')) + ' …', '… ' + w.en.slice(w.en.indexOf(' ') + 1)] : halves(w.en).map((h, i) => (i ? '-' + h : h + '-')); put('CONNECTION', w.key, { t: x }, { t: y }, w.en); } }
    if (P.length < 2) byGap();
    if (P.length < 2) for (const s of sorted(S)) { const x = tok(s.text), k = Math.ceil(x.length / 2); if (x.length > 1) put('MATCH_PAIRS', s.key + '/2', { t: x.slice(0, k).join(' ') + ' …' }, { t: '… ' + x.slice(k).join(' ') }, s.text); }
    if (P.length < 2) for (const w of [...W, ...COMMON.map((en) => ({ en, key: 'c:' + en }))]) { const [x, y] = halves(w.en); if (y) put('CONNECTION', w.key, { t: x + '-' }, { t: '-' + y }, w.en); if (P.length >= Math.max(2, Math.min(n, 3))) break; }
    for (const p of P) { seen[p.key] = (seen[p.key] || 0) + 1; delete p.g; }
    const id = P.map((_, i) => i), also = []; let r = R.shuffle(id); for (let k = 0; k < 8 && P.length > 1 && r.every((x, i) => x === i); k++) r = R.shuffle(id); const eq = (a, b) => JSON.stringify(a).toLowerCase() === JSON.stringify(b).toLowerCase(), all = new Set(P.map((p) => norm(p.full)));
    for (const i of id) for (const j of id) if (i !== j && (eq(P[i].b, P[j].b) || eq(P[i].a, P[j].a) || (P[i].a.t && P[j].b.t && !P[i].a.t.includes(GAP) && all.has(norm(P[i].a.t.replace(/ …$|-$/, '') + (/…$/.test(P[i].a.t) ? ' ' : '') + P[j].b.t.replace(/^… |^-/, '')))))) also.push([i, j]); return { shape: 'match', type: T[0], key: P[0].key, keys: P.map((p) => p.key), pairs: P, order: r, also, right: '', full: P.map((p) => p.full).join(' · ') };
  }

  function share(q) {
    const n = cl(q.n || 3, 2, 5), rows = [], used = new Set(), words = W.filter((w) => !w.form), T = [];
    if (S.length > 1 && q.of !== 'word') for (const s0 of R.shuffle(S).sort((a, b) => rank(a.key) - rank(b.key)).filter((s) => s.text.length <= (q.max || 80)).slice(0, 60)) { if (rows.length >= n) break; const s = gapOf(s0), k = norm(s.right); if (used.has(k)) continue; if (rows.some((r) => !both(r, s))) continue; used.add(k); rows.push({ before: s.before, after: s.after, hint: s.hint, right: s.right, wrong: s.wrong, by: s.by || '', key: s.key, full: s.text }); }
    const typed = rows.slice();
    if (rows.length < 2) for (const w of R.shuffle(words.length ? words : W).sort((a, b) => rank(a.key) - rank(b.key))) { if (rows.length >= n) break; if (used.has(norm(w.en)) || rows.some((r) => (r.w && same(r.w, w)) || (w.face && look(r.right) === w.face))) continue; const a = askWord(w, 0); if (rows.some((r) => (typed.includes(r) || r.letters) && !clear(r, w.en)) || (a.letters && rows.some((r) => fitsLetters(a.letters, r.right)))) continue; used.add(norm(w.en)); const g = a.text ? a.text.split(GAP) : ['', '']; rows.push({ before: g[0], after: g[1] || '', pic: a.pic || '', tr: a.tr || '', sound: a.sound || '', letters: a.letters || '', right: w.en, key: w.key, full: w.en, w }); }
    for (const en of COMMON) { if (rows.length >= 2) break; if (!used.has(norm(en)) && !rows.some((r) => r.pic && look(en) && look(r.right) === look(en)) && !rows.some((r) => r.letters && fitsLetters(r.letters, en))) { used.add(norm(en)); rows.push({ before: '', after: '', letters: letters(en), right: en, key: 'c:' + en, full: en }); } }
    const parts = rows.map((r) => ({ t: r.right })); let one = null; if (q.extra) { one = others(rows[0].right, 6, (rows[0].wrong || []).filter((t) => !used.has(norm(t))), rows.map((r) => r.right)).find((x) => rows.every((r) => !(r.pic && look(x) && look(x) === look(r.right)) && (typed.includes(r) || r.letters ? clear(r, x) : !BY[norm(x)] || !r.w || !same(BY[norm(x)], r.w)))); if (one) parts.push({ t: one, extra: 1 }); } help(typed, one ? [one] : []);
    for (const r of rows) { seen[r.key] = (seen[r.key] || 0) + 1; delete r.w; delete r.by; }
    return { shape: 'share', type: 'GAPFILL_CLOZE_BANK_SENTENCES', key: rows[0].key, keys: rows.map((r) => r.key), rows, parts: R.shuffle(parts), right: '', full: rows.map((r) => r.full).join(' ') };
  }

  const SHAPES = { pick, build: make, match, share }, C = {
    lesson: L, next(shape, q = {}) { let t = null; const ear = can.sound; if (q.sound === false) can.sound = false; if (q.again && wrongOnes.length) { const x = wrongOnes.shift(); wrongOnes.unshift({ ...x, now: 1 }); } for (let k = 0; k < 5 && !t; k++) t = SHAPES[shape](q); can.sound = ear; return finishTask(t); },
    done(t, ok = true, tries = 1, key) { for (const k of key ? [key] : t.of) { const m = MEM[k] || [0, 0, 0]; if (ok && tries < 2) { m[0] = Math.min(4, m[0] + 1); m[1]++; } else { m[0] = Math.max(0, m[0] - 1); m[2]++; if (!wrongOnes.some((x) => x.key === k)) wrongOnes.push({ key: k, turn }); } m[3] = DAY; MEM[k] = m; } },
    left: () => wrongOnes.length, memory: () => ({ k: MEM, w: wrongOnes.map((x) => x.key) }), seen: () => ({ ...seen }),
    report() { const out = []; for (const x of [...W, ...S]) if (seen[x.key]) { const m = MEM[x.key] || [0, 0, 0]; out.push({ en: x.en || x.text, full: x.en || x.text, word: !!x.en, tr: x.tr || '', pic: x.has || x.pic || '', ok: m[1], no: m[2], level: m[0] }); } return out; },
  };
  return C;
}
