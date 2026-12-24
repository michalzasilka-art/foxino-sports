// FUTURE KIT · EVERY WAY TO A FRIEND (Coder 2, 24 Dec 2026). Two devices meet by a code of six numbers and stay together, in every network. No server of our own, no accounts.
//   Michal: "I cannot join by the code to my friend". Reason: PeerJS makes a direct line between the two; two phones in different networks (Wi-Fi and mobile data, two homes) often cannot have one, and the relay that PeerJS offers for this is gone.
//   So three kinds of ways are dialled AT ONCE:  the direct line (PeerJS, quickest),  public message servers (MQTT brokers over wss, ports 8884, 8084, 8081)  and  the server where PeerJS introduces the two to each other (port 443, for schools and hotels that let nothing else through; the class games had it first). Whichever is there first carries the game. When the direct line opens
//   later it takes over; when one dies the next one goes on without a break.
//
//   const W = makeWays({ app: 'tiny2', peer: 'fugio-tiny2-', code: '123456', host: true, name: 'Ann', again: false, loose: (m) => m.t === 'p', mask: (m) => m, libs: () => promise of window.Peer, on: {
//       ready()        the room stands (host)                    taken()      somebody else has this code (host, new room only): close it and take another one
//       open(name)     the friend is there, for the first time   fresh(name)  he is there again with a NEW page      again(hidden)  he answered, his page is the same (hidden: his screen is off)
//       msg(m)         a message, in order, nothing twice        name(name)   his typed name came (only the direct line carries it)
//       bye()  he left        full()  the room has two players        busy()  -> true while the friend was heard just now (a third one is sent away)        look()  -> true: call for him (guest) } });
//   W.send(m)     m = { t: 'e', … }. loose(m) true = a position: only the newest counts, may be lost. Everything else is numbered and repeated until he has it
//   warm()        call it when the page with the code opens: the servers are dialled already, so the code is there at once
//   W.wake(hard)  dial again at once (called by itself when the page comes back, and when the net is there again)      W.close(bye)      W.drop(tell)  host: forget this friend, the room is open for the next one      W.heard()  ms since he was heard
//   W.room        guest: the room is there, but he does not answer (his phone sleeps)      W.none  guest: how often the direct line said that there is nobody      W.up / W.upAt   servers that answer, since when      W.way   'direct', 'emqx', … or ''      W.peerUp
//
// PUBLIC servers: the topics are hashed and everything is encrypted (AES-GCM, key from the code), as in the class games. Typed names never go there: mask(m) takes them out.
//   Six numbers can be guessed, so this is a curtain, not a lock: whatever arrives is checked (tidy), and whoever uses it sets text as text, never as HTML. The one thing that a server keeps ("retained") is the note of a host who waits: a time and a random word.
//   He writes it again every 20 s and takes it away when the friend is there or the room is closed; an old one (10 minutes) counts for nothing.
// (measured on 24 Dec 2026: HiveMQ carries 30 messages a second there and back in 20 to 40 ms; EMQX is as quick, but lets only 10 a second through and drops the rest: there 8 positions a second. It keeps no notes either: only HiveMQ knows a room whose host sleeps. HiveMQ sometimes needs 5 s to answer the first call. Mosquitto did not answer that day)
const BROKERS = [['hivemq', 'wss://broker.hivemq.com:8884/mqtt'], ['emqx', 'wss://broker.emqx.io:8084/mqtt', 8], ['mosquitto', 'wss://test.mosquitto.org:8081/mqtt']];
const te = new TextEncoder(), td = new TextDecoder(), now = () => performance.now(), none = () => {}, NOTE = 10 * 60000, page = typeof document !== 'undefined' ? document : null;
const rid = (n = 10) => Array.from(crypto.getRandomValues(new Uint8Array(n)), (b) => 'abcdefghijkmnpqrstuvwxyz23456789'[b % 32]).join('');
const tidy = (x) => { let n = 0; const go = (v, d) => { if (++n > 40000 || d > 12) throw 0; if (v == null || typeof v === 'boolean') return v; if (typeof v === 'number') return Number.isFinite(v) ? v : 0; if (typeof v === 'string') { if (v.length > 60000) throw 0; return v.replace(/<(?=[a-z!/?])/gi, '‹'); } if (Array.isArray(v)) return v.map((q) => go(q, d + 1)); if (typeof v !== 'object') throw 0; const o = {}; for (const k of Object.keys(v)) { if (k.length > 60 || k === '__proto__' || k === 'constructor' || k === 'prototype') throw 0; o[k] = go(v[k], d + 1); } return o; }; try { return x && typeof x === 'object' && typeof x.t === 'string' && x.t.length < 12 ? go(x, 0) : null; } catch (e) { return null; } };
const whole = (v, max = 1e9) => Number.isInteger(v) && v >= 0 && v <= max;
const clean = (s) => String(s || '').replace(/[<>&"']/g, '').trim().slice(0, 12);

// ---------- the secret of a room: names of the topics and the key, both from the code
async function secrets(app, code) {
  const h = new Uint8Array(await crypto.subtle.digest('SHA-256', te.encode(`fugio-${app}-topic:${code}`))), base = 'fugio-rm/' + Array.from(h.slice(0, 10), (b) => b.toString(16).padStart(2, '0')).join('');
  const raw = await crypto.subtle.importKey('raw', te.encode(code), 'PBKDF2', false, ['deriveKey']), key = await crypto.subtle.deriveKey({ name: 'PBKDF2', salt: te.encode(`fugio-${app}-v1`), iterations: 60000, hash: 'SHA-256' }, raw, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
  return { base, async seal(x) { const iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, te.encode(JSON.stringify(x)))), o = new Uint8Array(12 + c.length); o.set(iv); o.set(c, 12); return o; },
    async open(b) { try { return JSON.parse(td.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b.slice(0, 12) }, key, b.slice(12)))); } catch (e) { return null; } } };
}

// ---------- one line to one broker: a tiny MQTT 3.1.1 (QoS 0). It notices by itself when it is dead
const str = (s) => { const b = te.encode(s); return [b.length >> 8, b.length & 255, ...b]; };
const pack = (h, head, body = new Uint8Array(0)) => { let n = head.length + body.length; const L = []; do { let d = n % 128; n = Math.floor(n / 128); if (n) d |= 128; L.push(d); } while (n); const o = new Uint8Array(1 + L.length + head.length + body.length); o[0] = h; o.set(L, 1); o.set(head, 1 + L.length); o.set(body, 1 + L.length + head.length); return o; };
function line(url, on) {
  const ACK = new Map(); let ws = null, buf = new Uint8Array(0), up = false, dead = false, heard = now(), n = 1, asked = 0; const PING = new Uint8Array([0xc0, 0]);
  const put = (b) => { if (!dead && ws && ws.readyState === 1) { try { ws.send(b); return true; } catch (e) { /* it closes */ } } return false; };
  const end = (quietly) => { if (dead) return; dead = true; up = false; clearInterval(beat); clearTimeout(slow); if (ws) { ws.onclose = ws.onerror = ws.onmessage = ws.onopen = null; try { ws.close(); } catch (e) { /* gone */ } } if (quietly !== true) on.gone(); };
  const slow = setTimeout(end, 12000), beat = setInterval(() => { if (!up) return; if (now() - heard > 9500 || (asked && now() - asked > 1500 && heard < asked)) end(); else if (now() - heard > 3500) put(PING); }, 500);
  try { ws = new WebSocket(url, 'mqtt'); ws.binaryType = 'arraybuffer'; } catch (e) { setTimeout(end, 0); }
  if (ws) { ws.onopen = () => put(pack(0x10, [...str('MQTT'), 4, 2, 0, 45, ...str('fg' + rid(12))])); ws.onclose = ws.onerror = () => end();
    ws.onmessage = (e) => { heard = now(); asked = 0; const more = new Uint8Array(e.data), b = new Uint8Array(buf.length + more.length); b.set(buf); b.set(more, buf.length); buf = b;
      while (buf.length > 1 && !dead) { let len = 0, mul = 1, i = 1, x; do { if (i >= buf.length) return; x = buf[i++]; len += (x & 127) * mul; mul *= 128; } while (x & 128); if (buf.length < i + len) return; const h = buf[0], body = buf.slice(i, i + len); buf = buf.slice(i + len);
        if (h >> 4 === 2) { if (body[1] !== 0) { end(); return; } clearTimeout(slow); up = true; on.up(); } else if (h >> 4 === 4) { const k = (body[0] << 8) | body[1], done = ACK.get(k); ACK.delete(k); if (done) done(); } else if (h >> 4 === 3) { const tl = (body[0] << 8) | body[1]; on.msg(td.decode(body.slice(2, 2 + tl)), body.slice(2 + tl + ((h >> 1) & 3 ? 2 : 0)), !!(h & 1)); } } }; }
  return { get up() { return up; }, get dead() { return dead; }, take(o) { on = o; if (up) setTimeout(() => { if (!dead) on.up(); }, 0); }, keep(t, bytes, done) { const k = n; n = (n % 65000) + 1; ACK.set(k, done); if (up) put(pack(0x33, [...str(t), k >> 8, k & 255], bytes)); },   /* (keep: the server says when it has the note) */
    sub(t) { put(pack(0x82, [n >> 8, n & 255, ...str(t), 0])); n = (n % 65000) + 1; }, pub: (t, bytes, keep = false) => up && put(pack(keep ? 0x31 : 0x30, str(t), bytes)), check() { if (up) { asked = now(); put(PING); } }, end };
}

// lines that are dialled before anybody needs them: HiveMQ sometimes takes 5 s for the first hello
const POOL = new Map();
export const warm = (list = BROKERS) => { for (const [, url] of list) { const q = POOL.get(url); if (q && !q.dead) continue; const L = line(url, { up: none, msg: none, gone() { if (POOL.get(url) === L) POOL.delete(url); } }); POOL.set(url, L); setTimeout(() => { if (POOL.get(url) === L) { POOL.delete(url); L.end(true); } }, 120000); } };
const ring = (url, on) => { const L = POOL.get(url); POOL.delete(url); if (L && !L.dead) { L.take(on); return L; } return line(url, on); };
const b64 = (b) => { let s = ''; for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192)); return btoa(s); }, unb64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));

export function makeWays(o) {
  const on = { ready: none, taken: none, open: none, fresh: none, again: none, msg: none, name: none, bye: none, full: none, busy: () => false, look: () => false, ...o.on }, sid = rid(9), mask = o.mask || ((m) => m), loose = o.loose || (() => false), R = [];   // R = the ways: { id, direct, open, send(e, sealed), rtt, pong, heard, sid }
  let S = null, T = null, closed = false, stood = false, peer = null, peerUp = false, room = false, upAt = 0, none_ = 0, fullT = 0, met = false, pal = null, J = 0, gen = 0, hid = 0, beat = 0, lastT = Date.now(), hiT = -9e9, piT = -9e9, sentT = 0, metT = 0, best = null, dialT = -9e9, dials = 0;
  let OUT = [], sn = 1, ln = 1, next = 1, lseen = 0, BOX = new Map(), owe = false;   // what he has not confirmed yet · my next numbers · the one I wait for · the newest position · what came too early · he waits for my "I have it"
  const reset = () => { OUT = []; sn = ln = next = 1; lseen = 0; BOX = new Map(); owe = false; metT = now(); piT = -9e9; best = null; };

  // ---------- sending: e = { s: from, to, j: this meeting, k: I have all up to here, n | l | c, m }
  const mine = (r) => r.open && (!r.direct || !o.host || r.sid === pal), alive = (r) => mine(r) && now() - Math.max(r.pong, r.heard) < 2600;
  const cast = (e, to = R.filter(mine)) => { e = { s: sid, ...e }; const B = []; for (const r of to) if (r.direct) { try { r.conn.send(e.c === 'hi' || e.c === 'ho' ? { ...e, name: o.name } : e); } catch (x) { /* the clock sees it */ } } else B.push(r); sentT = now(); if (B.length && S) S.seal(e.m ? { ...e, m: mask(e.m) } : e).then((b) => { const t = o.host ? `${T.g}/${e.to}` : T.h; for (const r of B) if (r.line) r.line.pub(t, b); }).catch(none); };
  const rank = (r) => (r.direct ? 3 : r.sock ? 0 : r.cap ? 1 : 2);
  const sort = () => { const A = R.filter(alive).sort((a, b) => rank(b) - rank(a) || a.rtt - b.rtt); if (best && alive(best) && !(A[0] && rank(A[0]) > rank(best)) && A[0] !== best && A[0].rtt > best.rtt * 0.7) { A.splice(A.indexOf(best), 1); A.unshift(best); } best = A[0] || null; return A; };   // (it does not jump to and fro between two that are equally quick)
  const pals = (x) => ({ to: pal, j: J, k: next - 1, ...x }), all = () => R.filter(mine);
  const send = (m) => { if (!pal || closed) return; const A = sort(); if (loose(m)) { if (!A.length && now() - metT > 4000) return; if (A[0] && A[0].cap) { if (now() - A[0].last < 1000 / A[0].cap - 8) return; A[0].last = now(); } cast(pals({ l: ln++, o: sn - 1, m }), !A.length ? all() : now() - A[0].heard > 700 ? A.slice(0, 2) : [A[0]]); owe = false; return; }
    const x = { n: sn++, m, at: now(), tries: 0 }; OUT.push(x); cast(pals({ n: x.n, m }), !A.length ? all() : A[0].direct ? [A[0]] : A.slice(0, 2)); owe = false; };

  // ---------- hearing
  const raw = (e, r) => {
    if (closed || !e || typeof e !== 'object' || typeof e.s !== 'string' || e.s.length > 20 || e.s === sid || (e.to && e.to !== sid)) return; const c = e.c;
    if (c === 'zz') { if (!o.host) room = true; return; }   /* (his page is there, but he is somewhere else, sending the code) */
    if (c === 'hi') { if (!o.host) return; if (!met && page && page.hidden) { cast({ to: e.s, c: 'zz' }, [r]); return; } if (r.direct) r.sid = e.s; if (e.s === pal) { r.heard = now(); cast({ to: pal, c: 'ho', j: J, z: page && page.hidden ? 1 : 0 }); if (e.name) named(e.name); on.again(!!e.z); return; } if (pal && on.busy()) { cast({ to: e.s, c: 'full' }, [r]); return; } if (!stood) stand(); if (closed) return; pal = e.s; J++; reset(); r.heard = now(); cast({ to: pal, c: 'ho', j: J }); if (!met) note(true); hail(e); return; }
    if (c === 'ho') { if (o.host || !whole(e.j)) return; if (e.s === pal) { if (e.j < J) return; if (e.j === J) { r.heard = now(); if (e.name) named(e.name); on.again(!!e.z); return; } } pal = e.s; J = e.j; reset(); r.heard = now(); hail(e); return; }
    if (c === 'full') { if (o.host || met) return; if (!fullT) fullT = now(); else if (now() - fullT > 2500) on.full(); return; }   /* (not at once: after a reload he may still hear the old page for a moment) */
    if (e.s !== pal || e.j !== J) return; if (r.direct && r.sid !== e.s) r.sid = e.s; r.heard = now();
    if (c === 'pi') { if (Number.isFinite(e.t)) cast(pals({ c: 'po', t: e.t }), [r]); return; } if (c === 'po') { const d = now() - e.t; if (d >= 0 && d < 20000) { r.rtt = r.pong > -1e9 ? r.rtt * 0.7 + d * 0.3 : d; r.pong = now(); } return; }
    if (c === 'by') { on.bye(); return; } if (c === 'nm') { named(e.name); return; }
    if (whole(e.k)) while (OUT.length && OUT[0].n <= e.k) OUT.shift();
    if (whole(e.n)) { owe = true; if (e.n >= next && e.n < next + 4000 && !BOX.has(e.n)) BOX.set(e.n, tidy(e.m)); while (BOX.has(next)) { const m = BOX.get(next); BOX.delete(next++); if (m) on.msg(m); if (closed) return; } }
    else if (whole(e.l) && e.l > lseen && !(e.o >= next)) { lseen = e.l; const m = tidy(e.m); if (m) on.msg(m); }   /* (a position that was sent after something I have not got yet waits for the next one: in order) */
  };
  let his = ''; const named = (n) => { n = clean(n); if (n && n !== his) { his = n; on.name(n); } }, hail = (e) => { const was = met; met = true; his = clean(e.name) || his; on[was ? 'fresh' : 'open'](clean(e.name)); };

  // ---------- the brokers
  const dial = (r) => { if (closed) return; clearTimeout(r.t); if (r.line) r.line.end(true); r.open = false; const L = r.line = ring(r.url, {
    up: () => { if (r.line !== L || closed) return; r.open = true; r.wait = 400; r.pong = r.heard = -9e9; if (!upAt) upAt = now(); L.sub(o.host ? T.h : `${T.g}/${sid}`); L.sub(T.a); hiT = -9e9; piT = -9e9; if (o.host) { if (stood || o.again) stand(); else setTimeout(() => { if (closed || r.line !== L) return; if (stood || r.cap) { stand(); return; } S.seal({ s: sid, a: Date.now() }).then((b) => { if (closed || r.line !== L) return; L.keep(T.a, b, stand); setTimeout(() => { if (!closed && !stood) stand(); }, 1500); }).catch(none); }, r.cap ? 3500 : 450); } },   /* (a new room looks first whether somebody has this code already) */
    msg: async (t, b, kept) => { if (b.length > 400000) return; if (t === T.a) { if (!b.length) return; const d = await S.open(b); if (!d || closed || typeof d.s !== 'string' || d.s === sid || (kept && !(Math.abs(Date.now() - d.a) < NOTE))) return; if (!o.host) room = true; else if (!stood && !o.again) on.taken(); return; }   /* (written just now, not kept: then it is fresh, whatever the clocks of the two phones say) */ const e = await S.open(b); if (e) raw(e, r); },
    gone: () => { if (r.line !== L) return; r.open = false; r.line = null; if (!closed) r.t = setTimeout(() => dial(r), r.wait); r.wait = Math.min(30000, r.wait * 2); } }); };
  const note = (away) => { if (!o.host || !S) return; if (away) { for (const r of R) if (r.line && !r.sock) r.line.pub(T.a, new Uint8Array(0), true); return; } if (stood && !met && !closed) S.seal({ s: sid, a: Date.now() }).then((b) => { if (!met && !closed) for (const r of R) if (r.line && !r.sock) r.line.pub(T.a, b, true); }).catch(none); }, stand = () => { const first = !stood; stood = true; note(); if (first) on.ready(); };
  let noteT = 0;

  // ---------- the direct line
  const wire = (c) => { const r = { id: 'direct', direct: true, conn: c, open: false, rtt: 60, pong: -9e9, heard: -9e9, sid: null }, up = () => { if (r.open || closed) return; r.open = true; R.push(r); r.heard = now(); if (!o.host) { if (met && !on.look()) { cast(pals({ c: 'pi', t: now() }), [r]); cast(pals({ c: 'nm', name: o.name }), [r]); } else cast({ c: 'hi' }, [r]); } }, off = () => { r.open = false; c.dead = true; const i = R.indexOf(r); if (i >= 0) { R.splice(i, 1); dials = 0; } };
    c.on('open', up); if (c.open) up(); c.on('data', (e) => { if (!r.open) up(); const was = r.sid; raw(e, r); if (o.host && r.sid && !was && r.sid === pal && o.name) cast(pals({ c: 'nm', name: o.name }), [r]); }); c.on('close', off); c.on('error', off); r.conn = c; return r; };
  // the server where PeerJS introduces the two (port 443) carries messages, too: they ride in the envelope of a "candidate", as in the class games. Few a second, the last choice
  const SIG = { id: 'signal', sock: null, direct: false, open: false, cap: 6, last: -9e9, wait: 400, rtt: 400, pong: -9e9, heard: -9e9, who: new Map(), line: null }, signal = (p) => { const k = p.socket; if (!k || closed) return; if (SIG.sock !== k) { SIG.sock = k; SIG.who.clear();
      k.on('message', async (d) => { if (SIG.sock !== k || closed || !S || !d || d.type !== 'CANDIDATE' || !d.payload || typeof d.payload.w !== 'string' || d.payload.w.length > 500000) return; setTimeout(() => { try { p._lostMessages.delete('dc_ways'); } catch (x) { /* nothing kept */ } }, 0); let e = null; try { e = await S.open(unb64(d.payload.w)); } catch (x) { return; } if (!e || typeof e.s !== 'string') return; if (o.host) { if (SIG.who.size > 40) SIG.who.clear(); SIG.who.set(e.s, d.src); } raw(e, SIG); });
      SIG.line = { check: none, end: none, pub(t, b) { const to = o.host ? SIG.who.get(t.split('/').pop()) : o.peer + o.code; if (!to || !SIG.open) return; try { k.send({ type: 'CANDIDATE', dst: to, payload: { candidate: { candidate: 'candidate:1 1 udp 2122260223 192.0.2.1 9 typ host', sdpMid: '0', sdpMLineIndex: 0 }, type: 'data', connectionId: 'dc_ways', w: b64(b) } }); } catch (x) { /* it closes */ } } }; }
    if (!R.includes(SIG)) R.push(SIG); SIG.open = true; SIG.pong = SIG.heard = -9e9; hiT = -9e9; if (!upAt) upAt = now(); };
  let mineC = null; const direct = () => { if (closed || o.host || !peer || peer.destroyed || peer.disconnected || !peerUp) return; dialT = now(); dials++; if (mineC && !mineC.open) { try { mineC.close(); } catch (e) { /* it never was */ } } const c = peer.connect(o.peer + o.code, { reliable: true }); if (c) { mineC = c; wire(c); } };
  const openPeer = () => { if (closed || !window.Peer) return; const p = o.host ? new window.Peer(o.peer + o.code) : new window.Peer(); peer = p; peerUp = false; const again = (ms) => { clearTimeout(peer === p ? p.t : 0); if (peer === p && !closed) p.t = setTimeout(() => { if (peer === p && !closed) { try { p.destroy(); } catch (e) { /* gone */ } openPeer(); } }, ms); };
    p.on('open', () => { if (peer !== p || closed) return; peerUp = true; signal(p); if (o.host) setTimeout(() => { if (!closed && !stood) stand(); }, stood ? 0 : 3000); else { dials = 0; direct(); } });   /* (the room counts as made when a server has the note, so he may leave the page at once to send the code; without any server the direct line alone will do) */ p.on('connection', (c) => { if (peer === p && !closed) wire(c); }); p.on('disconnected', () => { if (peer === p) SIG.open = false; if (peer !== p || closed || p.destroyed) return; setTimeout(() => { try { if (peer === p && !closed && !p.destroyed && p.disconnected) p.reconnect(); } catch (e) { /* the next clock */ } }, 700); });
    p.on('error', (e) => { if (peer !== p || closed) return; if (p.destroyed) SIG.open = false; if (e.type === 'peer-unavailable') { none_++; if (mineC && !mineC.open) mineC.dead = true; return; } if (e.type === 'unavailable-id') { if (!stood && !o.again && !R.some((r) => r.open)) { on.taken(); return; } again(2500); return; }   /* (his own old room is still in the book for a moment) */ if (p.destroyed || !p.open) again(4000); }); };

  // ---------- the clock, ten times a second
  const tick = () => { if (closed) return; const D = Date.now(), t = now(); if (D - lastT > 5000 && !(page && page.hidden)) { lastT = D; wake(true); } lastT = D;
    if (!o.host && t - hiT > 700 && (!met || on.look())) { hiT = t; cast({ c: 'hi', z: page && page.hidden ? 1 : 0 }, R.filter((r) => r.open)); }
    if (pal) { if (t - piT > (t - metT < 3000 ? 350 : 1000)) { piT = t; const A = all(); if (A.length) for (const r of A) if (!r.cap || r.pong < -1e9 || now() - r.pong > 1800) cast(pals({ c: 'pi', t: now() }), [r]); }
      const A = sort(), rtt = A[0] ? A[0].rtt : 400; let n = 0; for (const x of OUT) { if (t - x.at < Math.max(280, rtt * 2.2 + 120) * Math.min(5, 1.5 ** x.tries)) continue; x.at = t; x.tries++; cast(pals({ n: x.n, m: x.m }), all()); if (++n > 30) break; }
      if (owe && t - sentT > 50) { owe = false; cast(pals({}), A.length ? A.slice(0, 2) : all()); } }
    if (o.host && t - noteT > 20000) { noteT = t; note(); }
    if (!o.host && peerUp && !R.some((r) => r.direct && r.open && (!met || alive(r) || t - r.heard < 6000)) && t - dialT > (mineC && !mineC.dead && !mineC.open ? 8000 : 2000) * (met && dials > 3 ? 8 : 1) && dials < (met ? 14 : 200)) direct(); };
  const wake = (hard) => { if (closed || !S) return; for (const r of R.slice()) if (!r.direct && r.url) { r.wait = 400; if (hard || !r.line) dial(r); else r.line.check(); } dials = 0; dialT = Math.min(dialT, now() - 7000); try { if (peer && peer.destroyed) openPeer(); else if (peer && peer.disconnected) peer.reconnect(); else if (peer && hard && peerUp) peer.disconnect();   /* (after a sleep its line may be dead without a word: 'disconnected' calls it anew. The direct lines to the friend stay) */ else if (!peer && o.peer && o.libs) o.libs().then(() => { if (!peer) openPeer(); }).catch(none); } catch (e) { /* the clock */ } for (const x of OUT) x.at = -9e9; hiT = piT = -9e9; noteT = 0; };
  const seen = () => { if (!page) return; if (page.hidden) { hid = Date.now(); return; } wake(Date.now() - hid > 4000); }, show = (e) => { if (e.persisted) wake(true); }, online = () => wake(true);
  if (page) { page.addEventListener('visibilitychange', seen); addEventListener('pageshow', show); addEventListener('online', online); }
  // ---------- begin
  (async () => { try { if (!(globalThis.crypto && crypto.subtle)) throw 0; S = await secrets(o.app, o.code); if (closed) return; T = { h: S.base + '/h', g: S.base + '/g', a: S.base + '/a' }; for (const [id, url, cap] of o.brokers || BROKERS) { const r = { id, url, cap: cap || 0, last: -9e9, direct: false, open: false, line: null, wait: 400, rtt: 400, pong: -9e9, heard: -9e9 }; R.push(r); dial(r); } } catch (e) { S = null; /* no key, no broker: the direct line alone */ } })();
  if (o.peer && o.libs) o.libs().then(openPeer).catch(none); beat = setInterval(tick, 100);
  const close = (bye) => { if (closed) return; if (bye && pal) { const e = pals({ c: 'by' }); cast(e); } const L = R.slice(), end = () => { for (const r of L) { clearTimeout(r.t); if (r.direct) { try { r.conn.close(); } catch (e) { /* gone */ } } else if (r.line) { if (o.host && !r.sock) r.line.pub(T.a, new Uint8Array(0), true); r.line.end(true); r.line = null; } r.open = false; } try { if (peer) peer.destroy(); } catch (e) { /* gone */ } }; closed = true; clearInterval(beat); if (page) { page.removeEventListener('visibilitychange', seen); removeEventListener('pageshow', show); removeEventListener('online', online); } if (bye) setTimeout(end, 250); else end(); };
  const drop = (tell) => { if (closed || !o.host) return; if (tell && pal) cast(pals({ c: 'by' })); pal = null; met = false; his = ''; reset(); note(); };
  return { sid, send, wake, close, drop, heard: () => now() - Math.max(metT, ...R.map((r) => r.heard)), routes: R, get room() { return room; }, get none() { return none_; }, get up() { return R.filter((r) => !r.direct && r.open).length; }, get upAt() { return upAt; }, get peerUp() { return peerUp; }, get way() { const A = sort(); return A[0] ? A[0].id : ''; }, get slow() { const A = sort(); return !!(A[0] && A[0].cap); }, get direct() { const A = sort(); return !!(A[0] && A[0].direct); }, get wait() { return OUT.length; } };
}
export { clean, tidy };
