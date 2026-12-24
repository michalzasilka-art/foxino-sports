// TINY TEAM · two devices (Coder 2, 23 Dec 2026). Three ways to reach the partner, one way to use them:
//   room code   NET.create() -> a code of six numbers, NET.join(code): every way at once, the direct line and public message servers (shared/future/ways.js), so it works between two homes, too
//   party       through the lobby's party link (sports/mp.js), when the game is opened by two in a party: NET.party()
//   local       two frames of one browser (two.html, tests): ?net=local  (nothing goes to the internet; ?mplag=80 = 80 ms on the way)
//                (&mploss=3 = 3 of 100 packets get lost, as on bad Wi-Fi: the line sends them again, so they come half a second later, and everything behind them waits)
//   NET.send(m)   in order, nothing gets lost     NET.on.msg(m) NET.on.open() NET.on.quiet() NET.on.back() NET.on.lost(why) NET.on.error(text) NET.on.note(text, bad) = he goes on trying, this is what he waits for (bad: it does not look good)   NET.on.name(name) = the friend's typed name came later (it never goes over a public server)
//   NET.create(name, code) and NET.join(code, name, true) = the same room again after a reload
//   back(true) = he is back, but his page is new: the host opens the level again for both (the guest waits until it does)
// Quiet: nothing was heard for 2.5 s (tunnel, screen locked). He has 45 s to come back (both dial again by themselves), then the partner counts as lost and the game goes on ALONE.
import { MP } from '/sports/mp.js?v=3';
import { makeWays, warm } from '/shared/future/ways.js?v=4';
import { NAME } from '/shared/future/heroes.js?v=1';
const Q = new URLSearchParams(location.search), LOCAL = Q.get('net') === 'local', LAG = +Q.get('mplag') || 0, LOSS = (+Q.get('mploss') || 0) / 100, PRE = 'fugio-tiny2-', WAIT = 45, QUIET = 2.5;   // (45: a phone that was reloaded on slow Wi-Fi needs up to 20 s; who does not want to wait presses ALONE)
const none = () => {};

export function makeNet() {
  let W = null, chan = null, libs = null, last = 0, state = 'off', since = 0, dial = 0, gen = 0; const sid = Math.random().toString(36).slice(2, 9);
  const N = { kind: '', host: false, code: '', name: '', other: '', on: { msg: none, open: none, quiet: none, back: none, lost: none, error: none, note: none, name: none }, get ways() { return W; }, get lag() { return !W || W.direct ? 0.1 : W.slow ? 0.22 : 0.13; },   // (lag: how far behind the friend is drawn, so that there is always a next position to walk to)
   
    get live() { return state === 'on' || state === 'quiet'; }, get state() { return state; }, get left() { return state === 'quiet' ? Math.max(0, WAIT - (performance.now() - since) / 1000) : WAIT; } };
  const load = (src) => new Promise((res, rej) => { const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = rej; document.head.appendChild(s); });
  N.libs = (calm) => { libs = libs || Promise.all([window.Peer ? 0 : load('https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js'), window.qrcode ? 0 : load('https://cdn.jsdelivr.net/npm/qrcode-generator@1.4.4/qrcode.js')]).catch((e) => { libs = null; throw e; }); return calm ? libs.catch(none) : libs; };   // (calm: without them the public servers do it alone)
  N.warm = () => { if (LOCAL) return; warm(); N.libs(true); };   // (the page with the code is open: the servers are dialled already)
  const put = (m) => { if (N.kind === 'party') MP.send(m); else if (N.kind === 'local') { if (chan) chan.postMessage({ from: sid, m }); } else if (W) W.send(m); };
  const LINE = []; let due = 0; const late = (m) => { const now = performance.now(); due = Math.max(due, now + LAG + (Math.random() < LOSS ? 2 * LAG + 300 : 0)); LINE.push(m); setTimeout(() => put(LINE.shift()), due - now); };
  N.send = (m) => { if (state === 'off') return; if (LAG && N.kind !== 'party') late(m); else put(m); };
  const got = (m) => {
    if (!m || typeof m !== 'object') return; last = performance.now();
    if (m.t === '_full') { N.on.error('That room already has two players.'); N.close(); return; }
    if (m.t === '_hi') { N.other = String(m.name || 'Friend').slice(0, 12); const first = state === 'wait', fresh = !first && N.sid && m.sid !== N.sid; N.sid = m.sid; if (N.host) put({ t: '_ho', name: N.name, sid }); if (first) { state = 'on'; N.on.open(); } else if (fresh) { state = 'on'; N.on.back(true); } else heard(true); return; }
    if (m.t === '_ho') { N.other = String(m.name || 'Friend').slice(0, 12); const first = state === 'wait', fresh = !first && N.sid && m.sid !== N.sid; N.sid = m.sid; if (first) { state = 'on'; N.on.open(); } else if (fresh) { state = 'on'; N.on.back(true); } else heard(true); return; }
    if (m.t === '_bye') { gone('left'); return; } if (state === 'wait') return; heard(); N.on.msg(m); };
  const heard = (again = false) => { if (state === 'quiet') { state = 'on'; N.on.back(); } else if (again && state === 'on') N.on.back(); };
  const gone = (why) => { if (state === 'off') return; N.close(true); N.on.lost(why); };
  const hello = () => { put({ t: '_hi', name: N.name, sid }); };
  // the one who waits does not want to wait any longer
  N.alone = () => { if (N.live) gone('alone'); };
  // the clock: call it every picture
  let tk = 0; N.tick = () => { const now = performance.now(); if (now - tk > 600) last = Math.max(last, now - 1200); tk = now;   /* (my own page stood still: what he sent meanwhile is only read now, so that was not his silence) */ if (state === 'on' && now - last > (W && !W.direct ? 4 : QUIET) * 1000) { state = 'quiet'; since = now; N.on.quiet(); } if (state !== 'quiet') return; if (now - since > WAIT * 1000) { gone('quiet'); return; } if (N.host) return; if (N.kind === 'local' && now - dial > 2000) { dial = now; hello(); } };

  // every way at once (ways.js). Positions and what the hands do: only the newest counts. Typed names stay out of the public servers
  const mask = (m) => { if (!m.names) return m; const { names, ...rest } = m; return rest; };
  const ways = (again, on) => makeWays({ app: 'tiny2', peer: PRE, code: N.code, host: N.host, name: N.name, again: !!again, libs: () => N.libs(true), loose: (m) => m.t === 'p' || m.t === 'm' || m.t === 'i' || m.t === 'hb', mask, on: {
    open(n) { N.other = n || (N.host ? NAME.b : NAME.a); last = performance.now(); state = 'on'; N.on.open(); }, fresh(n) { if (n) N.other = n; last = performance.now(); state = 'on'; N.on.back(true); }, again(asleep) { if (asleep || state === 'wait') return; last = performance.now(); heard(); },
    msg(m) { if (!N.live) return; last = performance.now(); heard(); N.on.msg(m); }, name(n) { N.other = n; if (N.live) N.on.name(n); }, bye() { gone('left'); }, full() { N.close(true); N.on.error('That room already has two players.'); }, busy: () => state === 'on' && performance.now() - last < 900, look: () => state === 'wait' || state === 'quiet', ...on } });
  // the one who makes the room. (again = his own code after a reload: the room stands again, as long as he waits)
  N.create = async (name, again) => {
    N.close(true); N.name = name || NAME.a; N.host = true; const g = ++gen, any = () => String(100000 + crypto.getRandomValues(new Uint32Array(1))[0] % 900000); state = 'wait'; N.code = again || any();
    if (LOCAL) { N.kind = 'local'; N.code = (Q.get('code') || '111111'); local(); return N.code; }
    N.kind = 'peer'; N.libs(true); return new Promise((res, rej) => { let there = false; const go = () => { if (g !== gen) return; if (W) W.close(); W = ways(again, { ready() { there = true; res(N.code); }, taken() { N.code = any(); setTimeout(go, 0); } }); }; go();
      if (!again) setTimeout(() => { if (there || g !== gen) return; N.close(true); rej(new Error('No internet connection. Is the Wi-Fi on?')); }, 20000); });
  };
  // the one who comes in. A friend whose phone sleeps is waited for; numbers that nobody has are said to be wrong
  N.join = async (code, name, again) => {
    N.close(true); N.name = name || NAME.b; N.host = false; N.code = String(code).replace(/\D/g, ''); const g = ++gen; state = 'wait'; if (LOCAL) { N.kind = 'local'; local(); const say = () => { if (state === 'wait' && g === gen) { hello(); setTimeout(say, 400); } }; say(); return; }
    N.kind = 'peer'; if (N.code.length !== 6) { state = 'off'; N.on.error("Type your friend's 6-number code."); return; } N.libs(true); W = ways(again); const t0 = performance.now(), end = (text) => { N.close(true); N.on.error(text); }, nr = `${N.code.slice(0, 3)} ${N.code.slice(3)}`; let said = 0;
    const look = () => { if (g !== gen || state !== 'wait') return; const t = (performance.now() - t0) / 1000, up = W.upAt ? (performance.now() - W.upAt) / 1000 : 0; setTimeout(look, 300);
      if (W.room) { if (t > 3 && said !== 1) { said = 1; N.on.note('Waiting for your friend. Is the game open on the other phone?'); } if (t > 900) end('Your friend does not answer. Is the game open on the other phone?'); return; }
      if (t < (again ? 40 : W.up > 1 ? 12 : 18)) return; if (up > 8) { const no = `Nobody there yet. Is the game open on the other phone? Check the numbers: ${nr}`; if (t > 240) end(no); else if (!said) { said = 2; N.on.note(no); } }   /* (never "wrong code": his phone may only sleep. He goes on calling) */
      else if (t > 30) end('No internet connection. Is the Wi-Fi on?'); }; look();
  };
  const local = () => { chan = new BroadcastChannel(PRE + N.code); chan.onmessage = (e) => { const d = e.data; if (d && d.from !== sid) got(d.m); }; };
  // two in a party of the lobby: the lobby's link is there already
  N.partyOn = MP.on; N.party = async () => { N.close(true); N.kind = 'party'; N.host = MP.host; N.name = MP.name; N.other = MP.fname; state = 'wait'; MP.listen(got); MP.onLost(() => gone('left')); if (!(await MP.ready(90000))) { state = 'off'; N.on.lost('never'); return false; } last = performance.now(); if (state === 'wait') { state = 'on'; N.on.open(); } return true; };
  N.close = (quietly = false) => { if (state !== 'off' && !quietly && N.kind !== 'peer') put({ t: '_bye' }); state = 'off'; N.sid = null; gen++; const w = W, l = chan; W = chan = null; if (w) w.close(!quietly); const end = () => { if (l) l.close(); }; if (quietly) end(); else setTimeout(end, 200); };
  Object.defineProperty(N, 'link', { get: () => `${location.origin}/tinyteam2/?join=${N.code}` });   // (what the friend opens: no name in it, the room says whose it is)
  N.qr = (el) => { if (!window.qrcode) { el.innerHTML = ''; N.libs(true).then(() => { if (window.qrcode && N.host) N.qr(el); }); return; } const q = window.qrcode(0, 'M'); q.addData(N.link); q.make(); el.innerHTML = q.createSvgTag({ cellSize: 6, margin: 2, scalable: true }); };
  // (tests: the line goes dead, and comes back)
  N.cut = (on = true) => { if (on) { N._put = N.send; N.send = none; const h = N.on.msg; N._msg = h; N.on.msg = none; N._got = chan && chan.onmessage; if (chan) chan.onmessage = null; } else { N.send = N._put; N.on.msg = N._msg; if (chan) chan.onmessage = N._got; } };
  // (tests: the phone sleeps, what is sent to it waits in the line; then it wakes up and gets everything at once)
  N.nap = (on = true) => { if (!chan) return; if (on) { const old = chan.onmessage, box = N._box = [old]; chan.onmessage = (e) => box.push(e); } else { const [old, ...box] = N._box; chan.onmessage = old; for (const e of box) old(e); } };
  return N;
}
