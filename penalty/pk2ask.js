// PENALTY STAR, the new look: the question panel (23 Dec 2026, C2). Coder 3's cream panel and its classes from toy.css (the same in every game); the answers here are the four bubbles in the goal.
//   const A = makeAsk();  A.show({ tag, q, again });  A.time(0..1);  A.reveal(ok, note);  A.next(fn);  A.hide();  A.foot = where the panel ends (px)
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), hints = (t) => esc(t).replace(/\(([^)]*)\)/g, '<i>($1)</i>'), cl = (v, a, b) => Math.max(a, Math.min(b, v));
const CSS = `
#ta.pk .ta-q { transition: transform .12s ease-in, opacity .1s ease-in; } #ta.pk.still .ta-q { animation: none; }
#ta.pk .ta-note { margin: 5px 0 0; font: 900 16px/1.2 Nunito, system-ui, sans-serif; text-align: center; color: #5a4aa8; } #ta.pk .ta-note:empty { display: none; } #ta.pk .ta-note.no { color: #c8372b; } #ta.pk .ta-note.yes { color: #1f8a4c; }
#ta.pk.done .ta-q { padding-bottom: 13px; } #ta.pk.done .ta-bar { display: none; }
#pkNext { position: fixed; z-index: 6; left: 50%; bottom: calc(26px + var(--safe-b, 0px)); width: min(300px, 74vw); margin: 0; transform: translate(-50%, 130px); opacity: 0; transition: transform .2s cubic-bezier(.2, 1.3, .4, 1), opacity .1s; pointer-events: none; } #pkNext.on { transform: translate(-50%, 0); opacity: 1; pointer-events: auto; } #pkNext.on:active { transform: translate(-50%, 4px); }
#pkNext u { position: absolute; left: 14px; right: 14px; bottom: 9px; height: 5px; border-radius: 5px; background: rgba(34, 28, 70, .22); overflow: hidden; } #pkNext u i { display: block; height: 100%; border-radius: 5px; background: #221c46; transform-origin: 0 50%; }
@media (max-height: 520px) and (min-aspect-ratio: 1/1) { #pkNext { bottom: calc(12px + var(--safe-b, 0px)); width: 220px; height: 54px !important; font-size: 27px !important; } #ta.pk .ta-note { font-size: 14px; margin-top: 2px; } #ta.pk .ta-tag { left: 12px; top: 100%; padding: 4px 9px 5px; } }   /* (sideways phone: the label hangs under the panel. It is longer here than in the other games and covered the first word of a long sentence) */
@media (min-width: 700px) and (min-height: 560px) { #ta.pk .ta-note { font-size: 21px; } }`;

export function makeAsk() {
  if (!document.getElementById('pkAskCss')) { const s = document.createElement('style'); s.id = 'pkAskCss'; s.textContent = CSS; document.head.appendChild(s); }
  const root = document.createElement('div'); root.id = 'ta'; root.className = 'pk tap'; root.innerHTML = '<div class="ta-col"><div class="ta-q" role="status"><span class="ta-tag"></span><div class="ta-sw"><div class="ta-s"></div></div><p class="ta-note"></p><div class="ta-bar"><b></b></div></div></div>';
  const btn = document.createElement('button'); btn.id = 'pkNext'; btn.type = 'button'; btn.className = 'bigbtn'; btn.innerHTML = 'NEXT<u><i></i></u>'; document.body.append(root, btn);
  const $ = (s) => root.querySelector(s), box = $('.ta-q'), tag = $('.ta-tag'), txt = $('.ta-s'), note = $('.ta-note'), bar = $('.ta-bar'), fill = $('.ta-bar b'), nf = btn.querySelector('i'); let q = null, full = false, go = null;
  const line = (f) => { txt.innerHTML = `${hints(q.before)}${f ? `<span class="ta-gap ok">${esc(q.right)}</span>` : '<span class="ta-gap"></span>'}${hints(q.after)}`; };
  // as big as it goes: two lines at 26 px, three at 21, on a phone; the panel keeps the same height when the word comes in, so nothing jumps
  function fit() { if (!q) return; const side = innerHeight <= 520 && innerWidth > innerHeight, big = innerWidth >= 700 && innerHeight >= 560, ts = cl(parseFloat(getComputedStyle(document.documentElement).fontSize) / 16 || 1, 1, 1.6), max = (big ? Math.round(cl(innerHeight * 0.046, 34, 50)) : side ? 22 : 26) * ts, min = big ? 24 : side ? 20 : 18, room = big ? Math.max(132, innerHeight * 0.16) : side ? 54 : 84; let fs = max, h = 0;
    for (; ; fs -= 1) { txt.style.fontSize = fs + 'px'; line(true); h = txt.offsetHeight; line(false); h = Math.max(h, txt.offsetHeight); if (fs <= min || h <= room * Math.max(1, ts * 0.9)) break; } $('.ta-sw').style.minHeight = h + 'px'; line(full); A.foot = Math.round(root.classList.contains('on') ? foot() : 0); }
  const foot = () => { const t = box.style.transition; const r = box.offsetTop + (box.offsetParent ? box.offsetParent.offsetTop : 0) + box.offsetHeight; void t; return r; };
  const A = { foot: 0, el: root, get on() { return root.classList.contains('on'); },
    show(o) { q = o.q; full = false; tag.textContent = o.tag || ''; tag.classList.toggle('again', !!o.again); note.textContent = ''; root.classList.remove('done', 'still'); A.time(1); root.classList.add('on'); document.body.classList.add('ta-open'); fit(); A.foot = Math.round(foot()); },
    time(k) { fill.style.transform = `scaleX(${cl(k, 0, 1).toFixed(4)})`; bar.classList.toggle('low', k < 0.3); },
    // the whole sentence with the right word in green; ok = he knew it; text = a short line under it
    reveal(o = {}) { if (o.q) q = o.q; full = true; if (o.tag != null) tag.textContent = o.tag; root.classList.add('done'); note.className = 'ta-note' + (o.cls ? ' ' + o.cls : ''); note.textContent = o.note || ''; root.classList.toggle('still', A.on); root.classList.add('on'); document.body.classList.add('ta-open'); fit(); A.foot = Math.round(foot()); },
    note(s) { note.className = 'ta-note'; note.textContent = s || ''; },
    hide() { root.classList.remove('on'); document.body.classList.remove('ta-open'); },
    // NEXT: resolves at the tap, at a key, or by itself after `secs`
    next(secs = 0) { return new Promise((res) => { let t0 = performance.now(), raf = 0; const end = (tap) => { if (go !== end) return; go = null; cancelAnimationFrame(raf); btn.classList.remove('on'); removeEventListener('keydown', key); res(tap); }; go = end; const key = (e) => { if ((e.key === 'Enter' || e.key === ' ') && !e.repeat) { e.preventDefault(); end(true); } }; addEventListener('keydown', key); btn.classList.add('on'); btn.onclick = () => end(true); btn.querySelector('u').style.display = secs ? '' : 'none';
      const f = () => { const k = 1 - (performance.now() - t0) / 1000 / secs; nf.style.transform = `scaleX(${cl(k, 0, 1).toFixed(3)})`; if (k <= 0) end(false); else raf = requestAnimationFrame(f); }; if (secs) f(); }); }, press() { if (go) go(true); return true; } };
  addEventListener('resize', fit); if (document.fonts) { document.fonts.ready.then(fit); if (document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', fit); } return A;
}
