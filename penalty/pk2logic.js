// PENALTY STAR, the new look: the rules of the shoot-out and the questions (23 Dec 2026, C2). No graphics in here, so a test can play a whole evening of shoot-outs in Node.
// Everything is taken over from game.js unchanged: the clock, five kicks each with the early finish, sudden death, the tie-break, the four words, the packages.
export const REG = 5, SD_CAP = 5, KMAX = 2 * (REG + SD_CAP), NB = 4;
// how long he may think: 9.3 s on the first kick down to 4.7 s on the tenth
export const ansSecs = (qi) => Math.max(3, (14 - 7 * Math.min(qi, 9) / 9) * 2 / 3);
// Kick k: team k % 2 shoots (0 kicks first). results[k]: 'goal' / 'let' = the side that shot has scored, 'save' / 'stop' = it has not.
const scored = (r) => r === 'goal' || r === 'let';
export function tally(results) { const T = { a: 0, b: 0, na: 0, nb: 0 }; for (let k = 0; k < KMAX; k++) { const r = results[k]; if (!r) break; const s = scored(r) ? 1 : 0; if (k % 2) { T.nb++; T.b += s; } else { T.na++; T.a += s; } } return T; }
export function shootoutOver(results) { const T = tally(results), n = T.na + T.nb; if (!n) return false;
  if (n <= 2 * REG) return T.a > T.b + (REG - T.nb) || T.b > T.a + (REG - T.na); return n % 2 === 0 && (T.a !== T.b || n >= KMAX); }
// can this kick end it? (one of its two outcomes finishes the shoot-out: the match ball)
export const decides = (results, k) => { const R = results.slice(0, k); return ['goal', 'save'].some((r) => shootoutOver([...R, r])); };
// who won: on goals; level after the capped sudden death: more right answers, then the faster ones. ans[k] = { h: { ok, t }, g: { ok, t } } (h = the host or the only player)
export function shootoutWinner(results, ans = [], two = false) { const T = tally(results); if (T.a !== T.b) return { w: T.a > T.b ? 0 : 1, how: 'goals', ...T };
  const n = T.na + T.nb; let ra = 0, rb = 0, ta = 0, tb = 0;
  for (let k = 0; k < n; k++) { const x = ans[k] || {}; if (two) { ra += x.h && x.h.ok ? 1 : 0; rb += x.g && x.g.ok ? 1 : 0; ta += x.h ? x.h.t : ansSecs(k); tb += x.g ? x.g.t : ansSecs(k); } else { const ok = x.h && x.h.ok; ra += ok ? 1 : 0; rb += ok ? 0 : 1; ta += (x.h ? x.h.t : ansSecs(k)) / ansSecs(k); } }
  if (ra !== rb) return { w: ra > rb ? 0 : 1, how: 'right', ...T }; if (two) return { w: ta <= tb ? 0 : 1, how: 'time', ...T }; return { w: ta / Math.max(1, n) < 0.5 ? 0 : 1, how: 'time', ...T }; }
export const starsOf = (share) => (share >= 0.8 ? 3 : share >= 0.6 ? 2 : 1);

// what happens at this kick. me / they = did I (did my friend) know the word; mine / theirs = the bubble each took (-1 = too slow); keep = I stand in goal; solo = against Rob.
// → goal (the ball goes in), shot (the bubble it flies to), dive (the bubble the keeper goes for; -1 = the wrong way)
export function outcome(q, { keep, mine, theirs = null }) { const n = q.opts.length, wrong = (k) => (k >= 0 ? k : (q.correct + 1) % n), me = mine === q.correct;
  if (theirs == null) return keep ? { goal: !me, shot: q.correct, dive: me ? q.correct : wrong(mine), me } : { goal: me, shot: wrong(mine), dive: me ? -1 : wrong(mine), me };   // (solo: Rob always shoots at the right word)
  const they = theirs === q.correct; if (!keep) return { goal: me && !they, shot: me ? q.correct : wrong(mine), dive: me ? (they ? q.correct : -1) : wrong(mine), me, they };
  const shot = they ? q.correct : wrong(theirs), stop = !they || me; return { goal: !stop, shot, dive: !they ? shot : wrong(mine), me, they }; }

// ---------- the questions: "text [right|wrong|wrong] (hint) text" from the Fugio packages
const shuffle = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }, pick = (a) => a[Math.floor(Math.random() * a.length)];
const SLOT = new Set(['do', 'does', "don't", "doesn't", 'did', "didn't", 'was', 'were', "wasn't", "weren't", 'is', 'are', 'am', "isn't", "aren't", 'a', 'an', 'the', 'more', 'most', 'less', 'least', 'because', 'so', 'and', 'but', 'or', 'have', 'has', 'not']);
const slotKey = (t) => t.toLowerCase().replace(/[^a-z' ]/g, '').split(/\s+/).filter(Boolean).map((w) => (SLOT.has(w) ? w : '_')).join(' ');
function mixComparisons(s) { const m = s.match(/^(.*)\[([^|\]]+)\|(the [^|\]]+)\]( \([^)]*\)) than [^.?!]*([.?!])$/); return m && Math.random() < 0.5 ? `${m[1]}[${m[3]}|${m[2]}]${m[4]} of all${m[5]}` : s; }
// most sentences carry two wrong words; the others are borrowed from the same package: used against the same right word, else beside the same wrong ones, else of the same kind
function packIndex(pk) { if (pk._ix) return pk._ix; const byRight = new Map(), byWrong = new Map(), byKind = new Map(), add = (m, k, v) => { if (!m.has(k)) m.set(k, new Set()); m.get(k).add(v); };
  for (const q of pk.rounds.flat()) { const m = q.match(/\[([^\]]+)\]/); if (!m) continue; const [r, ...w] = m[1].split('|'); for (const x of w) { add(byRight, r.toLowerCase(), x); for (const y of w) if (y !== x) add(byWrong, y.toLowerCase(), x); add(byKind, slotKey(x) + '#' + x.split(' ').length, x); } } return (pk._ix = { byRight, byWrong, byKind }); }
function extraWrongs(pk, right, wrong, n) { const ix = packIndex(pk), have = new Set([right, ...wrong].map((t) => t.toLowerCase())), out = [], take = (set) => { for (const t of shuffle([...(set || [])])) { if (out.length >= n) return; if (!have.has(t.toLowerCase())) { have.add(t.toLowerCase()); out.push(t); } } };
  take(ix.byRight.get(right.toLowerCase())); for (const w of wrong) take(ix.byWrong.get(w.toLowerCase())); for (const w of wrong) take(ix.byKind.get(slotKey(w) + '#' + w.split(' ').length)); return out; }
export function fillChoices(s, pk) {
  const m = s.match(/\[([^\]]+)\]/), [right, ...wrong0] = m[1].split('|'), wrong = shuffle(wrong0).slice(0, NB - 1);
  if (pk && wrong.length < NB - 1) { const cap = /^[A-Z]/.test(right) && !/^I\b/.test(right), fix = (t) => (/^I\b/.test(t) ? t : cap ? t[0].toUpperCase() + t.slice(1) : t[0].toLowerCase() + t.slice(1)); wrong.push(...extraWrongs(pk, right, wrong, NB - 1 - wrong.length).map(fix).filter((t) => t.toLowerCase() !== right.toLowerCase())); }
  // every word starts the same way, so a capital never gives the answer away
  const b0 = s.slice(0, m.index), start = !b0.trim() || /[.!?]["')]?\s*$/.test(b0), small = !start && (/^[a-z]/.test(right) || /^I\b/.test(right)), look = (t) => (/^I\b/.test(t) ? t : start ? t[0].toUpperCase() + t.slice(1) : small ? t[0].toLowerCase() + t.slice(1) : t);
  const seen = new Set(), words = [{ text: look(right), ok: true }, ...wrong.map((t) => ({ text: look(t), ok: false }))].filter((w) => { const k = w.text.toLowerCase(); if (seen.has(k)) return false; seen.add(k); return true; });
  words.sort((x, y) => slotKey(x.text).localeCompare(slotKey(y.text)) || x.text.localeCompare(y.text)); words.before = b0; words.after = s.slice(m.index + m[0].length); words.right = words.find((w) => w.ok).text; return words; }
const GAP = /\[[^\]]+\|[^\]]+\]/, used = new Set();
export const forgetUsed = () => used.clear();
function pickSentence(pk, r) { const mine = (pk.rounds[r] || []).filter((q) => GAP.test(q)), rest = pk.rounds.filter((_, i) => i !== r).flat().filter((q) => GAP.test(q)), free = (l) => l.filter((q) => !used.has(q)); let pool = free(mine); if (!pool.length) pool = free(rest); if (!pool.length) { used.clear(); pool = mine.length ? mine : rest; } const q = pick(pool); used.add(q); return mixComparisons(q); }
// ten kicks and up to ten in sudden death: the package's easy third first, then the middle, then the hardest. (x, y: only for a friend who plays the old look)
export function buildQuestions(pk) { if (!pk) return []; const COLS = [-2.7, -0.9, 0.9, 2.7], ROWS = [0.8, 1.74];
  return [0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2].map((r) => { const w = fillChoices(pickSentence(pk, r), pk), up = Math.random() < 0.5 ? 1 : 0, opts = w.map((o, k) => ({ text: o.text, ok: o.ok, x: COLS[k], y: ROWS[(k + up) % 2] })); return { before: w.before, after: w.after, right: w.right, opts, correct: opts.findIndex((o) => o.ok) }; }); }
