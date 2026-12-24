// TINY TEAM 2 · planets 2, 5, 7 · a task of the lesson (shared/future/lesson.js) as these planets need it (Coder 4, 24 Dec 2026; ENGLISH-FIRST.md). How a word looks and sounds: shared/future/show.js
//   sign(w, h, { rim }) -> a board, looks to -z like the boards of planet 7.   .show(item | text)
//   askHtml(task) = what is asked, for a card      html(item) = one item on a card      given(task, i) = an answer to pick, as it is to be shown      pairOk(task, w, p, j) = does the half of the other one of pair j belong to the half of {w} of pair p?
//   pieces(task, most) -> { need: the pieces in the right order, seps: what stands before each (a space or nothing), full, show: 'none' | 'ghost' | 'fade', upto(n) = the first n of them as one text }
//   hear(G, task, w) = the voice says what {w} is asked (only on the device of {w})      told(task | text) = the whole right sentence, green, for a moment, and spoken      mix(list) = mixed, only for the host
import { show } from '/shared/future/show.js?v=1';
export const esc = (t) => String(t == null ? '' : t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const GAP = /_{2,}/, address = (p) => /[/.]\w{3,4}(\?.*)?$/.test(p);
const it = (x) => { x = x == null ? { t: '' } : typeof x === 'object' ? x : { t: String(x) }; const pic = x.pic ? show.pic(x.pic) : null; let t = x.t || x.text || ''; if (!t && !pic) t = x.pic && !address(x.pic) ? x.pic : x.sound && !show.hasVoice() ? x.sound : ''; return { t, pic, sound: x.sound && show.hasVoice() ? x.sound : null }; };
export const text = (x) => { const o = x && typeof x === 'object' ? x : { t: x }; return String(o.t || o.text || o.sound || (o.pic && /\p{L}/u.test(o.pic) && !address(o.pic) ? o.pic : '') || ''); };
export const norm = (t) => String(t || '').trim().replace(/\s+/g, ' ').toLowerCase(), key = (x) => [norm(text(x)), (x && x.pic) || '', (x && x.letters) || ''].join('|'), same = (a, b) => a === b || key(a) === key(b);
export const mix = (l) => { l = l.slice(); for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };
export function sign(w, h, o = {}) { const m = show.sign({ t: '?' }, { w, h, color: o.rim }); m.geometry.rotateY(Math.PI); m.show = (x) => { m.set(x); return m; }; return m; }
export const given = show.answer;
export const pairOk = (q, w, p, j) => { if (p === j) return true; const v = w === 'a' ? 'b' : 'a', [i, k] = w === 'a' ? [p, j] : [j, p]; return same(q.pairs[p][v], q.pairs[j][v]) || (q.also || []).some((x) => x[0] === i && x[1] === k); };
// on a card: big when it is short, small when it is a whole sentence; a gap is a box, with the first letters in it when the lesson gives them
const size = (n) => (n < 22 ? 1 : n < 40 ? 0.86 : n < 64 ? 0.74 : 0.64), ear = (s) => (s ? ` <button type="button" class="sw-ear" data-say="${esc(s)}" aria-label="Listen" style="pointer-events:auto;border:0;border-radius:50%;width:44px;height:44px;padding:9px;box-sizing:border-box;vertical-align:middle;color:#00333a;background:linear-gradient(180deg,#b4fff6,#2af2df 58%,#12d6c8);box-shadow:0 4px 0 #0b8f92"><svg viewBox="-50 -50 100 100" aria-hidden="true" style="display:block;width:100%;height:100%"><path d="M-40-15h18L2-36v72l-24-21h-18z" fill="currentColor"/><path d="M17-15a20 20 0 0 1 0 30M29-28a38 38 0 0 1 0 56" fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="round"/></svg></button>` : '');
const box = (l) => `<span style="display:inline-block;min-width:2.1em;padding:0 .25em;margin:0 .1em;border-radius:.3em;background:#fff;box-shadow:inset 0 0 0 .09em #f2a900;color:#1a2150;white-space:nowrap;letter-spacing:.06em">${esc(l || '') || '&nbsp;'}</span>`;
const words = (t, l) => { const m = GAP.exec(t); return m ? esc(t.slice(0, m.index)) + box(l) + esc(t.slice(m.index + m[0].length)) : esc(t); };
const picture = (p, px) => (address(p) ? `<img src="${esc(p)}" alt="" style="height:${px}px;vertical-align:middle">` : `<i style="font-size:${/^\d+$/.test(p) ? px * 0.8 : px}px;line-height:1;font-style:normal;vertical-align:middle">${esc(p)}</i>`);
export const html = (x, o = {}) => { const q = it(x), l = x && x.letters, t = x && typeof x === 'object' && GAP.test(x.t || x.text || '') ? x.t || x.text : q.t; return [q.pic ? picture(q.pic, o.px || 46) : '', t ? `<b style="font-size:${size(t.length)}em">${words(t, l)}</b>` : '', ear(q.sound)].filter(Boolean).join(' '); };
export const askHtml = (q, o = {}) => { const a = q.ask || {}, t = o.bare ? '' : a.text || (a.letters && !a.pic && !a.tr ? a.letters : ''); return [html({ pic: a.pic, t, sound: a.sound, letters: a.text ? a.letters : '' }), a.tr && a.tr !== a.text ? `<span style="opacity:.75;font-size:${size(a.tr.length + 8)}em">${esc(a.tr)}</span>` : '', a.hint ? `<small>(${esc(a.hint)})</small>` : ''].filter(Boolean).join(' '); };
// long words come in pieces, sentences in words; more pieces than there is room for: neighbours go together
export function pieces(q, most = 6) {
  const S = q.slots || [], P = q.want.map((t, i) => ({ t: String(t), sep: i ? (S[i] ? S[i].sep : q.join) || '' : '' })); while (P.length > most) { let k = 0; const n = (i) => P[i].t.length + P[i + 1].t.length; for (let i = 1; i < P.length - 1; i++) if (n(i) < n(k)) k = i; P[k].t += P[k + 1].sep + P[k + 1].t; P.splice(k + 1, 1); }
  const L = P.map((p) => p.t), seps = P.map((p) => p.sep), more = (q.parts || []).filter((p) => p.extra).map((p) => p.t);
  return { need: L, seps, more, full: q.full, right: q.right, show: ['none', 'ghost', 'fade'][q.ghost || 0], copy: norm(q.ask.text) === norm(q.right), upto: (n) => P.slice(0, n).map((p) => p.sep + p.t).join('') };
}
export const hear = (G, q, w) => { const s = q.ask && q.ask.sound; if (s && (!w || G.moves(w))) show.say(s); };
export const told = (q) => show.full(q, { ok: true });
