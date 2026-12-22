// TOY TRAIL: the mini map (Michal: "make it align with the real map, not just in the percentage, but the real map, in 2D"). The real trail from above at its real
// scale: a window that moves with him, downhill is up; the three paths of every fork, the jumps, the brook, the pond, the finish, and every rider where he really is.
// The trail is drawn once in metres; each frame only the window and the dots move.
export const DOT = { me: '#ff8a1f', 'rob-ride': '#ff5a4e', 'bear-ride': '#2f9e4f', 'hare-ride': '#e84fb5', friend: '#2f6bff' }, W = 92, H = 104, K = 0.74;
const CSS = `
#mtb2Map { position: fixed; right: calc(12px + var(--safe-r, 0px)); top: calc(58px + var(--safe-t, 0px)); z-index: 2; width: ${W}px; height: ${H}px; box-sizing: border-box; padding: 4px; background: #14102e; clip-path: polygon(13px 0, 100% 0, 100% calc(100% - 13px), calc(100% - 13px) 100%, 0 100%, 0 13px); overflow: hidden; opacity: 0; transition: opacity .2s; pointer-events: none; }
#mtb2Map.on { opacity: 1; }
#mtb2Map svg { display: block; width: 100%; height: 100%; background: #2a2258; clip-path: polygon(11px 0, 100% 0, 100% calc(100% - 11px), calc(100% - 11px) 100%, 0 100%, 0 11px); }`;

export function makeMap(T, C) {
  if (!document.getElementById('mtb2MapCss')) { const st = document.createElement('style'); st.id = 'mtb2MapCss'; st.textContent = CSS; document.head.appendChild(st); }
  const p = {}, at = (s, d) => { T.pos(s, d, p); return `${p.x.toFixed(1)} ${p.z.toFixed(1)}`; }, line = (a, b, d, st = 2) => { let t = ''; for (let s = a; s < b + st - 0.01; s += st) t += `${t ? 'L' : 'M'}${at(Math.min(b, s), d(Math.min(b, s)))}`; return t; };
  let way = '', from = C.start.from; for (const F of C.forks) { way += line(from, F.s0, () => 0); for (let k = 0; k < 3; k++) way += line(F.s0, F.s1, (s) => T.pathD(s, k)); from = F.s1; } way += line(from, C.finish.stop, () => 0);
  const brook = C.brook.rows.map(([s, d], i) => `${i ? 'L' : 'M'}${at(s, d)}`).join(''), mark = (s, half, col, w) => `<path d="M${at(s, -half)}L${at(s, half)}" stroke="${col}" stroke-width="${w}"/>`, V = C.voids.find((v) => v.kind === 'pond'); T.pos((V.s0 + V.s1) / 2, 0, p); const pond = `<circle cx="${p.x.toFixed(1)}" cy="${p.z.toFixed(1)}" r="21" fill="#4fbfe2"/>`;
  const el = document.createElement('div'); el.id = 'mtb2Map'; el.innerHTML = `<svg viewBox="0 0 ${W - 8} ${H - 8}" aria-hidden="true"><g fill="none" stroke-linecap="round" stroke-linejoin="round">${pond}<path d="${brook}" stroke="#4fbfe2" stroke-width="5"/><path d="${way}" stroke="#14102e" stroke-width="8.8"/><path d="${way}" stroke="#fff3da" stroke-width="5"/>${C.jumps.map((J) => mark(J.lip - 1, 2.6, '#ff6b5e', 4)).join('')}${mark(C.start.gate, 4, '#fff3da', 3)}${mark(C.finish.s, 5, '#14102e', 5)}${mark(C.finish.s, 5, '#ffc928', 2.6)}<g></g></g></svg>`; document.body.appendChild(el);
  const world = el.querySelector('g'), dots = world.lastElementChild, D = []; let n = 0, on0 = false;
  const dot = (i, me, col) => { let c = D[i]; if (!c) { c = document.createElementNS('http://www.w3.org/2000/svg', 'circle'); dots.appendChild(c); D[i] = c; } const k = me + col; if (c._k !== k) { c._k = k; c.setAttribute('r', (me ? 6.2 : 4.2) / K); c.setAttribute('fill', col); c.setAttribute('stroke', me ? '#ffffff' : '#fff3da'); c.setAttribute('stroke-width', (me ? 2.6 : 1.4) / K); } return c; };
  return { el, update(on, me, others) { if (on !== on0) { on0 = on; el.classList.toggle('on', on); } if (!on || ++n % 2) return;   // (every other frame)
    world.setAttribute('transform', `matrix(${-K} 0 0 ${-K} ${((W - 8) / 2 + K * me.x).toFixed(2)} ${((H - 8) * 0.7 + K * me.z).toFixed(2)})`);
    others.forEach(([q, who], i) => { const c = dot(i, 0, DOT[who] || '#ffffff'); c.setAttribute('cx', q.x.toFixed(1)); c.setAttribute('cy', q.z.toFixed(1)); }); const c = dot(others.length, 1, DOT.me); c.setAttribute('cx', me.x.toFixed(1)); c.setAttribute('cy', me.z.toFixed(1)); } };
}
