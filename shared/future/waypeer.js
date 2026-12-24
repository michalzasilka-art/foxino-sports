// FUTURE KIT · A FRIEND IN EVERY NETWORK, FOR GAMES THAT KNOW PEERJS (Coder 2, 24 Dec 2026). The same few words as PeerJS, but underneath every way at once (ways.js: the direct line and public message servers), so two homes can play, too.
//   const peer = new WayPeer('fugio-tennis-123456', o)   the host: the last six numbers are the code        const peer = new WayPeer(o)   the one who comes in
//   peer.on('open') the room stands      ('connection', conn) a friend is there      ('error', { type }) 'unavailable-id' somebody has this code · 'peer-unavailable' nobody has it (he goes on calling) · 'network'
//   peer.on('waiting')  the room is there, but his phone sleeps      peer.connect('fugio-tennis-123456') -> conn      peer.destroy()
//   conn.on('open') ('data', m) ('close') ('name', his typed name, when a direct line is there)      conn.send(m)   m = { t: 'word', … }      conn.close()      conn.open
//   warm()   when the page with the code opens: the servers are dialled already, so the code comes at once
//   o = { name, again: true = my own code from before, loose(m), mask(m), app }   loose, mask: see ways.js. Without a mask the keys name and names are taken out of everything that goes over a public server
import { makeWays, warm } from './ways.js?v=3';
const now = () => performance.now(), GONE = 30000;
class Talk { constructor() { this._f = {}; } on(n, f) { (this._f[n] = this._f[n] || []).push(f); return this; } _say(n, ...a) { for (const f of (this._f[n] || []).slice()) { try { f(...a); } catch (e) { console.error('waypeer', n, e); } } } }
const without = (m) => { if (!m || typeof m !== 'object' || !('name' in m || 'names' in m || (m.d && typeof m.d === 'object'))) return m; const { name, names, ...r } = m; if (r.d && typeof r.d === 'object' && !Array.isArray(r.d)) r.d = without(r.d); return r; };
class Link extends Talk { constructor(peer) { super(); this.peer = peer; this.open = false; } send(m) { if (this.open) this.peer.W.send(m); }
  _up() { this.open = true; this._say('open'); } _down() { const was = this.open; this.open = false; if (this.peer.link === this) this.peer.link = null; if (was) this._say('close'); }
  close() { const p = this.peer; if (p.link === this && p.W) { if (p.host) p.W.drop(true); else { p.W.close(true); p.W = null; } } this._down(); } }
export { warm };
export class WayPeer extends Talk {
  constructor(id, o) { super(); if (typeof id !== 'string') { o = id; id = null; } this.o = o || {}; this.host = !!id; this.open = this.destroyed = this.disconnected = false; this.link = this.W = null; this.beat = 0; this.last = this.awake = now(); if (id) this._ways(id); else setTimeout(() => { if (!this.destroyed) { this.open = true; this._say('open', ''); } }, 0); this.beat = setInterval(() => this._tick(), 1000); }
  _ways(id, link) {
    const [, pre, code] = /^(.*?)(\d{6})$/.exec(id) || [0, id, '000000'], P = this, o = P.o; P.t0 = now(); P.said = 0; if (P.W) P.W.close();
    const come = () => { const l = P.host ? (P.link = new Link(P)) : link; if (P.host) P._say('connection', l); if (P.link === l) l._up(); };
    const W = P.W = makeWays({ app: o.app || pre.replace(/[^a-z0-9]+/gi, '-'), peer: pre, code, host: P.host, name: o.name || '', again: !!o.again, loose: o.loose, mask: o.mask || without, libs: o.libs || (() => Promise.resolve()), on: {
      ready() { if (P.W !== W) return; P.open = true; P._say('open', id); }, taken() { if (P.W !== W) return; W.close(); P.W = null; P._say('error', { type: 'unavailable-id' }); }, open: come, fresh() { if (P.host) { const l = P.link; if (l) l._down(); if (P.W === W && !P.destroyed) come(); } else if (P.link) { const l = P.link; W.close(); P.W = null; l._down(); } },
      msg(m) { if (P.link) P.link._say('data', m); }, name(n) { if (P.link) P.link._say('name', n); }, bye() { const l = P.link; if (P.host) W.drop(); else { W.close(); P.W = null; } if (l) l._down(); }, full() { const l = P.link; if (!l) return; l._say('data', { t: 'full' }); W.close(); P.W = null; },
      busy: () => W.heard() < 2500, look: () => !P.link || !P.link.open || W.heard() > 3000 } });
  }
  connect(id) { const l = this.link = new Link(this); this._ways(id, l); return l; }
  _tick() {
    const t = now(); if (t - this.last > 4000 || (typeof document !== 'undefined' && document.hidden)) this.awake = t; this.last = t; const W = this.W, l = this.link; if (!W) return;
    if (l && l.open) { if (W.heard() > GONE && t - this.awake > 12000) l.close(); return; }   /* (a phone that has just woken up gets time to find the line again) */
    const s = (t - this.t0) / 1000; if (this.host) { if (!this.open && s > 20 && !this.said) { this.said = 1; this._say('error', { type: 'network' }); } return; }
    if (W.room) { if (s > 3 && this.said !== 1) { this.said = 1; this._say('waiting'); } return; }
    if (s < (W.up > 1 ? 12 : 18) || this.said) return; if ((W.upAt && t - W.upAt > 8000) || (!W.upAt && W.none > 1)) { this.said = 2; this._say('error', { type: 'peer-unavailable' }); } else if (s > 30) { this.said = 2; this._say('error', { type: 'network' }); }
  }
  reconnect() { if (this.W) this.W.wake(); }
  destroy() { if (this.destroyed) return; this.destroyed = true; this.open = false; clearInterval(this.beat); const l = this.link, W = this.W; if (W) W.close(true); if (l) l._down(); this.W = this.link = null; }
}
