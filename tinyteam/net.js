// TINY TEAM · two devices (Coder 2, 23 Dec 2026). Three ways to reach the partner, one way to use them:
//   room code   over PeerJS, as in Tennis: NET.create() -> a code of six numbers, NET.join(code)
//   party       through the lobby's party link (sports/mp.js), when the game is opened by two in a party: NET.party()
//   local       two frames of one browser (two.html, tests): ?net=local  (nothing goes to the internet; ?mplag=80 = 80 ms on the way)
//                (&mploss=3 = 3 of 100 packets get lost, as on bad Wi-Fi: the line sends them again, so they come half a second later, and everything behind them waits)
//   NET.send(m)   in order, nothing gets lost     NET.on.msg(m) NET.on.open() NET.on.quiet() NET.on.back() NET.on.lost(why) NET.on.error(text)
//   NET.create(name, code) and NET.join(code, name, true) = the same room again after a reload: tried for 40 s
//   back(true) = he is back, but his page is new: the host opens the level again for both (the guest waits until it does)
// Quiet: nothing was heard for 2.5 s (tunnel, screen locked). He has 45 s to come back (a guest with a code dials again by himself), then the partner counts as lost and the game goes on ALONE.
import { MP } from '/sports/mp.js?v=3';
import { WayPeer } from '/shared/future/waypeer.js?v=1';   // (24 Dec 2026: as PeerJS, but through every network: two homes, Wi-Fi and mobile data)
const Q = new URLSearchParams(location.search), LOCAL = Q.get('net') === 'local', LAG = +Q.get('mplag') || 0, LOSS = (+Q.get('mploss') || 0) / 100, PRE = 'fugio-tiny-', WAIT = 45, QUIET = 4;   // (45: a phone that was reloaded on slow Wi-Fi needs up to 20 s; who does not want to wait presses ALONE)
const none = () => {};

export function makeNet() {
  let peer = null, conn = null, chan = null, libs = null, last = 0, state = 'off', since = 0, dial = 0, gen = 0, till = 0; const sid = Math.random().toString(36).slice(2, 9);
  const N = { kind: '', host: false, code: '', name: '', other: '', on: { msg: none, open: none, quiet: none, back: none, lost: none, error: none, note: none, name: none },
    get W() { return peer && peer.W; }, get live() { return state === 'on' || state === 'quiet'; }, get state() { return state; }, get left() { return state === 'quiet' ? Math.max(0, WAIT - (performance.now() - since) / 1000) : WAIT; } };
  const load = (src) => new Promise((res, rej) => { const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = rej; document.head.appendChild(s); });
  N.libs = () => libs || (libs = Promise.all([window.Peer ? 0 : load('https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js'), window.qrcode ? 0 : load('https://cdn.jsdelivr.net/npm/qrcode-generator@1.4.4/qrcode.js')]).catch((e) => { libs = null; throw e; }));
  const put = (m) => { if (N.kind === 'party') MP.send(m); else if (N.kind === 'local') { if (chan) chan.postMessage({ from: sid, m }); } else { try { if (conn && conn.open) conn.send(m); } catch (e) { /* the quiet clock sees it */ } } };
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
  N.tick = () => { const now = performance.now(); if (state === 'on' && now - last > QUIET * 1000) { state = 'quiet'; since = now; N.on.quiet(); } if (state !== 'quiet') return; if (now - since > WAIT * 1000) { gone('quiet'); return; } if (N.host) return; if (N.kind === 'local' && now - dial > 2000) { dial = now; hello(); }
    if (N.kind === 'peer' && now - dial > 1500 && (!conn || conn.dead)) redial(); };   // (a line needs up to 5 s to open on bad Wi-Fi: dialled every 2 s it never did. And a line whose other end is gone says "open" for half a minute)

  const WAY = (again) => ({ name: N.name, again: !!again, loose: (m) => m.t === 'p' || m.t === 'm' || m.t === 'i' || m.t === 'hb' });
  const wire = (c) => { c.on('name', (n) => { N.other = n; if (N.live) N.on.name(n); }); c.on('data', (m) => { if (c === conn || (N.host && m && m.t === '_hi')) { if (N.host && c !== conn) { if (state === 'on' && performance.now() - last < 900 && N.sid && m.sid !== N.sid) { c.send({ t: '_full' }); setTimeout(() => c.close(), 300); return; } const old = conn; conn = c; try { if (old && old !== c) old.close(); } catch (e) { /* it was dead */ } } got(m); } }); c.on('close', () => { if (c === conn && state === 'on') { state = 'quiet'; since = performance.now(); N.on.quiet(); } }); };
  // the one who makes the room
  N.create = async (name, again) => {
    N.close(true); N.name = name || 'Foxino'; N.host = true; const g = ++gen, any = () => String(Math.floor(100000 + Math.random() * 900000)); state = 'wait'; till = performance.now() + (again ? 40000 : 0); N.code = again || any();
    if (LOCAL) { N.kind = 'local'; N.code = (Q.get('code') || '111111'); local(); return N.code; }
    N.kind = 'peer'; try { await N.libs(); } catch (e) { state = 'off'; throw new Error('No internet connection.'); }
    return new Promise((res, rej) => { const go = () => { const p = new WayPeer(PRE + N.code, WAY(again)); peer = p; p.on('open', () => res(N.code)); p.on('connection', wire); p.on('disconnected', () => { if (peer === p && !p.destroyed) p.reconnect(); });
      p.on('error', (e) => { if (peer !== p || g !== gen) return; if (e.type === 'unavailable-id') { p.destroy(); if (performance.now() < till) { setTimeout(() => { if (g === gen) go(); }, 1500); return; }   /* (his own old room is still in the book for a moment) */ N.code = any(); go(); } else if (state === 'wait') { rej(new Error('Connection problem. Try again.')); N.on.error('Connection problem. Try again.'); } }); }; go(); });
  };
  // the one who comes in
  N.join = async (code, name, again) => {
    N.close(true); till = performance.now() + (again ? 40000 : 0); N.name = name || 'Rob'; N.host = false; N.code = String(code).replace(/\D/g, ''); const g = ++gen; state = 'wait'; if (LOCAL) { N.kind = 'local'; local(); const say = () => { if (state === 'wait' && g === gen) { hello(); setTimeout(say, 400); } }; say(); return; }
    N.kind = 'peer'; if (N.code.length !== 6) { state = 'off'; N.on.error("Type your friend's 6-number code."); return; } try { await N.libs(); } catch (e) { state = 'off'; N.on.error('No internet connection.'); return; }
    const p = new WayPeer(WAY()); peer = p; p.on('waiting', () => { if (peer === p && state === 'wait') N.on.note('Waiting for your friend. Is the game open on the other phone?'); }); p.on('disconnected', () => { if (peer === p && !p.destroyed) p.reconnect(); }); p.on('error', (e) => { if (peer === p && conn && e.type === 'peer-unavailable' && state !== 'wait') conn.dead = true; if (peer !== p || g !== gen || state !== 'wait') return; if (performance.now() < till) { if (e.type === 'peer-unavailable') setTimeout(() => { if (g === gen && state === 'wait') redial(); }, 1500); else if (p.destroyed) setTimeout(() => { if (g === gen && state === 'wait') { const t = till; N.join(code, name, true); till = t; } }, 1500); return; } if (e.type === 'peer-unavailable') { N.on.note(`Nobody there yet. Is the game open on the other phone? Check the numbers: ${String(N.code).replace(/(\d{3})(?=\d)/, '$1 ')}`); setTimeout(() => { if (peer === p && g === gen && state === 'wait') { N.on.error('Your friend did not answer. Try again.'); N.close(true); } }, 240000); return; }   /* (his phone may only sleep: never "wrong code", and he goes on calling) */ N.on.error('Connection problem. Try again.'); N.close(true); }); p.on('open', () => { if (!conn) redial(); });
  };
  const redial = () => { if (!peer || peer.destroyed || peer.disconnected) return; dial = performance.now(); const c = peer.connect(PRE + N.code, { reliable: true }); if (!c) return; conn = c; wire(c); c.on('open', () => { if (c === conn) hello(); }); c.on('close', () => { c.dead = true; }); c.on('error', () => { c.dead = true; }); };
  const local = () => { chan = new BroadcastChannel(PRE + N.code); chan.onmessage = (e) => { const d = e.data; if (d && d.from !== sid) got(d.m); }; };
  // two in a party of the lobby: the lobby's link is there already
  N.partyOn = MP.on; N.party = async () => { N.close(true); N.kind = 'party'; N.host = MP.host; N.name = MP.name; N.other = MP.fname; state = 'wait'; MP.listen(got); MP.onLost(() => gone('left')); if (!(await MP.ready(90000))) { state = 'off'; N.on.lost('never'); return false; } last = performance.now(); if (state === 'wait') { state = 'on'; N.on.open(); } return true; };
  N.close = (quietly = false) => { if (state !== 'off' && !quietly) put({ t: '_bye' }); state = 'off'; N.sid = null; gen++; const c = conn, p = peer, l = chan; conn = peer = chan = null; const end = () => { try { if (c) c.close(); } catch (e) { /* gone already */ } try { if (p) p.destroy(); } catch (e) { /* gone already */ } if (l) l.close(); }; if (quietly) end(); else setTimeout(end, 200); };
  N.qr = (el) => { if (!window.qrcode) return; const q = window.qrcode(0, 'M'); q.addData(`${location.origin}/tinyteam/?join=${N.code}`); q.make(); el.innerHTML = q.createSvgTag({ cellSize: 6, margin: 2, scalable: true }); };
  // (tests: the line goes dead, and comes back)
  N.cut = (on = true) => { if (on) { N._put = N.send; N.send = none; const h = N.on.msg; N._msg = h; N.on.msg = none; N._got = chan && chan.onmessage; if (chan) chan.onmessage = null; } else { N.send = N._put; N.on.msg = N._msg; if (chan) chan.onmessage = N._got; } };
  // (tests: the phone sleeps, what is sent to it waits in the line; then it wakes up and gets everything at once)
  N.nap = (on = true) => { if (!chan) return; if (on) { const old = chan.onmessage, box = N._box = [old]; chan.onmessage = (e) => box.push(e); } else { const [old, ...box] = N._box; chan.onmessage = old; for (const e of box) old(e); } };
  return N;
}
