// test help only (23 Dec 2026, C2): loaded by hand in a page opened with ?hold=1 (the game's clock stands still and is moved from here).
// FILM.film(secs, every, cols) runs the game and lays the pictures on one sheet over the page · FILM.set(list) films several kicks after each other · FILM.off() takes the sheet away
window.FILM = {
  j: 0,
  // go to a moment: until fn() is true, at most secs
  async to(fn, secs = 60) { const P = window.PS; return P.run(secs, { until: () => { if (P.S.phase === 'answer') P.next(); return fn(); } }); },
  async film(secs, every = 6, cols = 5, o = {}) {
    const P = window.PS, cv = P.renderer.domElement, L = [];
    await P.run(secs, { every, until: o.until, shot: (t) => {
      const c = document.createElement('canvas'), k = (o.w || 200) / cv.width; c.width = Math.round(cv.width * k); c.height = Math.round(cv.height * k); const g = c.getContext('2d'); g.drawImage(cv, 0, 0, c.width, c.height);
      g.font = 'bold 15px sans-serif'; g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = 3; const s = `${t.toFixed(2)} ${P.S.phase}`; g.strokeText(s, 4, 16); g.fillText(s, 4, 16); L.push(c); } });
    return this.lay(L, cols); },
  lay(L, cols) { this.off(); const d = document.createElement('div'); d.id = 'filmSheet'; d.style.cssText = `position:fixed;inset:0;z-index:99999;background:#111;display:grid;grid-template-columns:repeat(${cols},1fr);gap:2px;align-content:start;overflow:hidden`; for (const c of L) { c.style.cssText = 'width:100%;display:block'; d.appendChild(c); } document.body.appendChild(d); this.d = d; return L.length; },
  // play until just before the kick that can decide the game, then film it
  async last(secs = 4.4, every = 16, cols = 16, right = () => true) { const P = window.PS; let n = 0; for (let i = 0; i < 90 && P.S.phase !== 'last'; i++) { await P.run(20, { until: () => { if (P.S.phase === 'answer') P.next(); return P.S.phase === 'aim' || P.S.phase === 'last'; } }); if (P.S.phase === 'aim') { await P.run(0.8); P.answer(right(n++)); await P.run(0.3); } } return this.film(secs, every, cols, { w: 260 }); },
  off() { document.getElementById('filmSheet')?.remove(); },
  type(k) { const S = window.PS.S; S.lastPower = 0; S.streak = k === 'power' ? 2 : k === 'normal' ? 0 : 1; S.joys = (k === 'chip' ? 1 : 0) + this.j++ * 2; },
  // list = [{ gk, right, type, save }]: each kick is filmed from .35 s after the tap; the pictures of all of them on one sheet
  async set(list, o = {}) {
    const P = window.PS, all = [], lay = this.lay, over = async () => { await P.run(20, { until: () => { if (P.S.phase === 'answer') P.next(); return !['shot', 'wait', 'answer'].includes(P.S.phase); } }); }; this.lay = (L) => { all.push(...L); return L.length; };
    for (const k of list) { P.S.endless = true; await this.ask(); while (P.S.gk !== !!k.gk) { P.answer(true); await over(); await this.ask(); } await P.run(o.wait || 1.2); if (k.type) this.type(k.type); if (k.save != null) P.S.saves = P.S.stops = k.save; P.answer(k.right !== false); await P.run(o.from ?? 0.35); await this.film(o.secs || 2.7, o.every || 10, 12, { w: o.w || 260 }); await over(); }
    this.lay = lay; return this.lay(all, o.cols || 14); },
  async ask() { const P = window.PS; await P.run(40, { until: () => { if (P.S.phase === 'answer') P.next(); return P.S.phase === 'aim'; } }); return P.state(); } };
