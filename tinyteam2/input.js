// TINY TEAM · the controls (Coder 2, 23 Dec 2026). For each player: { x, y (-1 .. 1, y up = away from the lens), jump, power, grab (true while pressed), cx, cy (turning the lens) }.
//   split screen, left:   W A S D, Space jump, E power, Q grab         right:  arrows, Enter or right Ctrl jump, "." power, "," grab        two gamepads if they are there
//   one player here:      both sets of keys, the thumbs or the first gamepad       Tab = swap (ALONE)       mouse pressed and moved, or the right thumb = the lens
const cl = (v, a, b) => (v < a ? a : v > b ? b : v);
const SETS = [{ l: ['KeyA'], r: ['KeyD'], u: ['KeyW'], d: ['KeyS'], jump: ['Space'], power: ['KeyE'], grab: ['KeyQ'] }, { l: ['ArrowLeft'], r: ['ArrowRight'], u: ['ArrowUp'], d: ['ArrowDown'], jump: ['Enter', 'ControlRight', 'NumpadEnter'], power: ['Period', 'NumpadDecimal'], grab: ['Comma'] }];
export const KEYS = { a: { jump: 'SPACE', power: 'E', grab: 'Q', walk: 'WASD' }, b: { jump: 'ENTER', power: '.', grab: ',', walk: '\u2191\u2190\u2193\u2192' } };
const zero = () => ({ x: 0, y: 0, jump: false, power: false, grab: false, cx: 0, cy: 0 });

export function makeInput(el) {
  const down = new Set(), I = { a: zero(), b: zero(), swap: false, touch: matchMedia('(pointer: coarse)').matches, on: true, half: null }, T = { x: 0, y: 0, jump: false, power: false, grab: false }, look = { a: [0, 0], b: [0, 0] };
  const typing = () => /^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement || {}).tagName || '');
  addEventListener('keydown', (e) => { if (typing() || e.metaKey || e.altKey) return; if (e.code === 'Tab' && I.on) { e.preventDefault(); if (!e.repeat) I.swap = true; return; } down.add(e.code); if (I.on && /^(Space|Arrow|Enter|Period|Comma)/.test(e.code)) e.preventDefault(); I.touch = false; document.body.classList.remove('tt-touch'); });
  addEventListener('keyup', (e) => down.delete(e.code)); addEventListener('blur', () => { down.clear(); Object.assign(T, { x: 0, y: 0, jump: false, power: false, grab: false }); });
  const has = (l) => l.some((k) => down.has(k)), keys = (s, o) => { let x = (has(s.r) ? 1 : 0) - (has(s.l) ? 1 : 0), y = (has(s.u) ? 1 : 0) - (has(s.d) ? 1 : 0); if (x && y) { x *= Math.SQRT1_2; y *= Math.SQRT1_2; } if (x || y) { o.x = x; o.y = y; } o.jump = o.jump || has(s.jump); o.power = o.power || has(s.power); o.grab = o.grab || has(s.grab); };

  // the thumbs: the stick is where the left thumb comes down; the three buttons are the page's own (ui.js); everything else on the picture turns the lens
  const S = { id: null, x: 0, y: 0 }, C = { id: null, x: 0, y: 0, who: 'a' }, stick = document.createElement('div'); stick.id = 'ttStick'; stick.innerHTML = '<i></i>'; stick.className = 'hint';   /* (always faintly there on a phone, so one sees where to put the thumb) */ el.appendChild(stick); const R = 52;
  // PHONES (24 Dec 2026, Michal: 'On phone, I cannot move'): without this the browser takes a finger that moves for scrolling and calls pointercancel after three steps, so the stick let go at once. Both ways, because Safari and Chrome differ
  { const c = document.createElement('style'); c.textContent = 'html, body, canvas { touch-action: none !important; overscroll-behavior: none; -webkit-user-select: none; user-select: none; -webkit-touch-callout: none; } input, textarea { -webkit-user-select: text; user-select: text; }'; document.head.appendChild(c); addEventListener('touchmove', (e) => { if (e.cancelable && I.on && !(e.target.closest && e.target.closest('.screen, input'))) e.preventDefault(); }, { passive: false }); }
  const touchOn = () => { if (I.touch) return; I.touch = true; document.body.classList.add('tt-touch'); }; if (I.touch) document.body.classList.add('tt-touch');
  addEventListener('pointerdown', (e) => {
    if (!I.on || e.target.closest('button, a, input, .screen, .ttc, [data-own]')) return; if (e.pointerType === 'touch') touchOn();
    if (e.pointerType === 'touch' && S.id == null && e.clientX < innerWidth * 0.46 && e.clientY > innerHeight * 0.3) { S.id = e.pointerId; S.x = e.clientX; S.y = e.clientY; stick.style.transform = `translate(${S.x}px, ${S.y}px)`; stick.classList.add('on'); stick.firstElementChild.style.transform = ''; return; }
    if (C.id == null) { C.id = e.pointerId; C.x = e.clientX; C.y = e.clientY; C.who = I.half ? I.half(e.clientX, e.clientY) : 'a'; } });
  addEventListener('pointermove', (e) => {
    if (e.pointerId === S.id) { let dx = e.clientX - S.x, dy = e.clientY - S.y; const l = Math.hypot(dx, dy); if (l > R * 1.7) { S.x += dx * (1 - R * 1.7 / l); S.y += dy * (1 - R * 1.7 / l); stick.style.transform = `translate(${S.x}px, ${S.y}px)`; dx = e.clientX - S.x; dy = e.clientY - S.y; } const k = Math.min(1, Math.hypot(dx, dy) / R), n = Math.hypot(dx, dy) || 1, v = k < 0.16 ? 0 : cl((k - 0.16) / 0.6, 0.45, 1); T.x = dx / n * v; T.y = -dy / n * v; stick.firstElementChild.style.transform = `translate(${dx / n * k * R}px, ${dy / n * k * R}px)`; }
    else if (e.pointerId === C.id) { const l = look[C.who]; l[0] += e.clientX - C.x; l[1] += e.clientY - C.y; C.x = e.clientX; C.y = e.clientY; } });
  const up = (e) => { if (e.pointerId === S.id) { S.id = null; T.x = T.y = 0; stick.classList.remove('on'); stick.firstElementChild.style.transform = ''; } if (e.pointerId === C.id) C.id = null; }; addEventListener('pointerup', up); addEventListener('pointercancel', up);
  I.button = (b, k) => { let at = 0, wait = 0; const set = (v) => (e) => { clearTimeout(wait); if (v) at = performance.now(); else if (T[k] && performance.now() - at < 110) { wait = setTimeout(() => set(false)(e), 115 - performance.now() + at); return; }   /* (a quick tap between two pictures of a slow phone counts, too) */ if (v) { e.preventDefault(); if (e.pointerType === 'touch') touchOn(); try { b.setPointerCapture(e.pointerId); } catch (x) { /* a test's click */ } } T[k] = v; b.classList.toggle('dn', v); }; b.addEventListener('pointerdown', set(true)); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, set(false)); b.addEventListener('contextmenu', (e) => e.preventDefault()); };

  const pad = (g, o) => { const d = (v) => (Math.abs(v) < 0.18 ? 0 : (v - Math.sign(v) * 0.18) / 0.82), B = (i) => !!(g.buttons[i] && g.buttons[i].pressed), x = d(g.axes[0] || 0) + (B(15) ? 1 : 0) - (B(14) ? 1 : 0), y = -d(g.axes[1] || 0) + (B(12) ? 1 : 0) - (B(13) ? 1 : 0), l = Math.hypot(x, y); if (l > 0.05) { const k = Math.max(0.45, Math.min(1, l)) / l; o.x = x * k; o.y = y * k; } o.jump = o.jump || B(0); o.power = o.power || B(2) || B(7) || B(5); o.grab = o.grab || B(1) || B(6) || B(4); o.cx += d(g.axes[2] || 0) * 9; o.cy += d(g.axes[3] || 0) * 6; return B(3); };
  // who = the players this device moves: ['a'], ['b'] or both
  let y0 = false; I.read = (who, split) => {
    for (const w of ['a', 'b']) { Object.assign(I[w], zero()); [I[w].cx, I[w].cy] = look[w]; look[w][0] = look[w][1] = 0; } if (!I.on) { down.clear(); return; } const G = navigator.getGamepads ? [...navigator.getGamepads()].filter((g) => g && g.connected && g.axes.length >= 2) : [];
    if (split) { keys(SETS[0], I.a); keys(SETS[1], I.b); G.slice(0, 2).forEach((g, i) => pad(g, G.length === 1 ? I.b : I[i ? 'b' : 'a'])); return; }
    const o = I[who[0]]; if (who[0] === 'b') { o.cx += I.a.cx; o.cy += I.a.cy; } keys(SETS[1], o); keys(SETS[0], o); if (T.x || T.y) { o.x = T.x; o.y = T.y; } for (const k of ['jump', 'power', 'grab']) o[k] = o[k] || T[k]; let y = false; for (const g of G) y = pad(g, o) || y; if (y && !y0) I.swap = true; y0 = y; };
  return I;
}
