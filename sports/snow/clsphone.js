// CLASS RACE, the phone's side, for the new snow games (22 Dec 2026, C1). The game runs in a frame inside /sports/mtbclass/ (play.js); this file is all it needs to know about
// the class: which rider the pupil chose, the teacher's START, the questions (one list for everybody), his place, the class podium.
//   import { clsPhone } from './clsphone.js?v=2';
//   const CL = clsPhone({ riders: { fox: 'foxino-ride', rob: 'rob-lite', … } });     // null outside a class race
//   CL.file, CL.rider, CL.helm                    // his model, his figure, his helmet colour (0 = the rider's own)
//   await CL.wait();                              // "ready" to the teacher, then the teacher's START; from here on FSQ.make() deals the class's list, CL.seed is the round's
//   CL.place, CL.n, CL.dots                       // from the board once a second: { d: [0..1 …], i: which one is he, k: figures, j: numbers }
//   CL.onPodium = (m) => …; CL.onHelm = (h) => …  // m = { list: [{ id, name, rider, helm, pts, time, place }], me }
//   CL.missed(E.missed);                          // after every wrong or late answer: the sentences he has missed so far, for the page he sees when he is home
//   CL.podiumOver();  CL.fail(why);  CL.up(m);  CL.onMsg = (m) => …           // up, onMsg: the game's own words to and from the board
// Messages from the page: { cls: 'go', seed, qs } · 'pos' · 'helm' · 'podium' · 'msg'.  To the page: { cls: 'ready' } · { cls: 'fail', why } · { cls: 'podiumOver' }; the state goes with E.send().
// A question on its way is [before, after, number of the right word, [words]].
const QS = new URLSearchParams(location.search), ON = QS.get('cls') === '1' && window.parent !== window;
const okQ = (a) => Array.isArray(a) && typeof a[0] === 'string' && typeof a[1] === 'string' && Array.isArray(a[3]) && a[3].length > 1 && a[3].length < 5 && a[3].every((w) => typeof w === 'string') && Number.isInteger(a[2]) && a[2] >= 0 && a[2] < a[3].length;
const open = (a) => ({ before: a[0], after: a[1], right: a[3][a[2]], words: a[3].map((text, i) => ({ text, ok: i === a[2] })), correct: a[2] });

export function clsPhone(o = {}) {
  if (!ON) return null;
  const riders = o.riders || {}, want = QS.get('rider'), rider = riders[want] ? want : Object.keys(riders)[0], up = (m) => { try { window.parent.postMessage(m, '*'); } catch (e) { /* the page is gone */ } };
  const CL = { rider, file: riders[rider], helm: +(QS.get('helm') || 0) | 0, seed: null, go: false, place: 0, n: 0, dots: null, onPodium: null, onHelm: null, onMsg: null };
  // the class's list instead of the phone's own draw: number k of the ride is number k of the list for everybody. A missed one comes back (AGAIN) in the place of a new one, as in the game alone
  let own = null; const deal = (list) => { const F = window.FSQ, L = (Array.isArray(list) ? list : []).slice(0, 40); if (!F) return; own ||= F.make; F.make = (packs, ids, q = {}) => (okQ(L[q.count | 0]) ? open(L[q.count | 0]) : own.call(F, packs, ids, q)); };
  let started = null; addEventListener('message', (e) => {
    if (e.source !== window.parent) return; const m = e.data; if (!m || typeof m !== 'object' || !m.cls) return;
    if (m.cls === 'go' && !CL.go) { CL.go = true; if (m.seed != null) CL.seed = m.seed >>> 0; deal(m.qs); if (started) started(); }
    else if (m.cls === 'pos') { CL.place = m.p | 0; CL.n = m.n | 0; if (Array.isArray(m.d)) CL.dots = { d: m.d, i: m.i, k: m.k || [], j: m.j || [] }; }
    else if (m.cls === 'helm') { CL.helm = m.h | 0; if (CL.onHelm) CL.onHelm(CL.helm); }
    else if (m.cls === 'podium' && CL.onPodium && Array.isArray(m.list)) CL.onPodium(m);
    else if (m.cls === 'msg' && CL.onMsg) CL.onMsg(m.m);
  });
  CL.wait = () => new Promise((res) => { started = res; up({ cls: 'ready' }); if (CL.go) res(); });
  CL.fail = (why) => up({ cls: 'fail', why: String(why || '').slice(0, 120) });
  CL.podiumOver = () => up({ cls: 'podiumOver' });
  CL.missed = (L) => up({ cls: 'missed', list: (L || []).slice(0, 20).map((q) => [String(q.before ?? ''), String(q.right ?? ''), String(q.after ?? '')]) });
  CL.up = (m) => up({ cls: 'up', m });   // (a word of the game to its board; the board's words come to CL.onMsg)
  // a picture that is lost for good (the phone took the graphics away): the page says so and the class goes on without him
  addEventListener('webglcontextlost', (e) => { setTimeout(() => { const g = e.target && e.target.getContext && (e.target.getContext('webgl2') || e.target.getContext('webgl')); if (!g || g.isContextLost()) CL.fail('the picture was lost'); }, 4000); }, true);
  window.CLSPHONE = CL;   // (tests)
  return CL;
}
