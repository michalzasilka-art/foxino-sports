// PENALTY STAR, the new look: the locker room (23 Dec 2026, C2): the eight kits and every colour of the old one (the same names and the same store, 'penalty-kit'), in the dark slanted screens.
import { KIT_PARTS } from './foxino-glb.js?v=3';

const PALETTE = ['#ffcd1c', '#ff7d22', '#e8403a', '#ff5db1', '#8f52d9', '#2a6bff', '#3cc6ef', '#2fbf6a', '#ffffff', '#2a2c40'];
const K = (name, shirt, trim, shorts, socks, boots) => ({ name, kit: { shirt, trim, shorts, socks, boots } });
const KITS = [{ name: 'Sunshine', kit: {} }, K('Galaxy', '#8f52d9', '#ffcd1c', '#2a2c40', '#8f52d9', '#ffffff'), K('Ocean', '#2a6bff', '#ffffff', '#ffffff', '#2a6bff', '#2a2c40'), K('Fire', '#e8403a', '#ffffff', '#2a2c40', '#e8403a', '#2a2c40'),
  K('Forest', '#2fbf6a', '#ffffff', '#ffffff', '#2fbf6a', '#2a2c40'), K('Snow', '#ffffff', '#3cc6ef', '#ffffff', '#ffffff', '#3cc6ef'), K('Candy', '#ff5db1', '#ffffff', '#8f52d9', '#ff5db1', '#ffffff'), K('Night', '#2a2c40', '#ff7d22', '#2a2c40', '#2a2c40', '#ff7d22')];
const NAME = { shirt: 'SHIRT', trim: 'STRIPES', shorts: 'SHORTS', socks: 'SOCKS', boots: 'BOOTS' }, ORIG = { shirt: '#ffcd1c', trim: '#ffffff', shorts: '#ff7d22', socks: '#ffcd1c', boots: '#2a2c40' }, cl = (v, a, b) => Math.max(a, Math.min(b, v));
const icon = (k) => { const c = (p) => k[p] || ORIG[p], o = '#14102e'; return `<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M17 5l-11 6 4 9 5-2.5V30h18V17.5l5 2.5 4-9-11-6c-1 2.6-3.6 4-7 4s-6-1.4-7-4z" fill="${c('shirt')}" stroke="${o}" stroke-width="2.2" stroke-linejoin="round"/><path d="M17.6 6c1.4 2.2 3.6 3.2 6.4 3.2s5-1 6.4-3.2" fill="none" stroke="${c('trim')}" stroke-width="2.6"/><path d="M8.6 12.5l2.5 5.6M39.4 12.5l-2.5 5.6" stroke="${c('trim')}" stroke-width="2.6"/><path d="M15 31h18l1 10h-8l-2-4-2 4h-8z" fill="${c('shorts')}" stroke="${o}" stroke-width="2.2" stroke-linejoin="round"/></svg>`; };
const CSS = `
#locker { position: fixed; inset: 0; z-index: 5; pointer-events: none; } #locker.hidden { display: none; }
#locker .lp { position: absolute; left: 10px; right: 10px; bottom: calc(12px + var(--safe-b, 0px)); max-width: 460px; margin: 0 auto; padding: 14px 16px 14px; isolation: isolate; pointer-events: auto; color: #fff; box-sizing: border-box; }
#locker .lp::before { content: ''; position: absolute; inset: 0; z-index: -1; border-radius: 14px; background: linear-gradient(180deg, var(--f0), var(--f1) 34%, var(--f2)); box-shadow: inset 0 2px 0 rgba(255, 255, 255, .2), 0 0 0 3px var(--t-ink), 0 8px 0 rgba(20, 16, 46, .38); }
#locker h2 { margin: 0 0 10px; font: 400 25px/1 'Lilita One', Nunito, sans-serif; letter-spacing: .5px; } #locker h2 small { float: right; font: 800 13px/25px Nunito, system-ui, sans-serif; letter-spacing: 0; color: var(--t-pale); }
.lkk { display: grid; grid-template-columns: repeat(8, 1fr); gap: 6px; } .lkk button { aspect-ratio: 1 / 1.1; min-width: 0; padding: 1px; border: 0; border-radius: 9px; background: rgba(255, 255, 255, .12); cursor: pointer; } .lkk button.on { background: #fff3da; box-shadow: 0 0 0 3px var(--gold); } .lkk svg { display: block; width: 100%; height: 100%; }
.lkp { display: flex; gap: 6px; margin: 12px 0 9px; } .lkp button { flex: 1 1 0; min-width: 0; height: 38px; padding: 0; border: 0; border-radius: 7px; background: rgba(255, 255, 255, .12); color: #fff; font: 400 14px/1 'Lilita One', Nunito, sans-serif; cursor: pointer; } .lkp button.on { background: #fff3da; color: var(--t-ink); }
.lkc { display: grid; grid-template-columns: repeat(11, 1fr); gap: 5px; margin-bottom: 14px; } .lkc button { aspect-ratio: 1; min-width: 0; padding: 0; border: 0; border-radius: 50%; background: var(--c); box-shadow: 0 0 0 2px var(--t-ink); cursor: pointer; } .lkc button.on { box-shadow: 0 0 0 2px var(--t-ink), 0 0 0 5px var(--gold); } .lkc .orig { background: conic-gradient(#ffcd1c 0 33%, #ff7d22 0 66%, #2a2c40 0); }
#locker .la { display: flex; gap: 14px; } #locker .la .bigbtn { flex: 1.5; height: 56px; font-size: 27px; } #locker .la .tu-side { height: 56px; font-size: 19px; }
@media (min-aspect-ratio: 1/1) { #locker .lp { left: auto; right: calc(14px + var(--safe-r, 0px)); width: min(46vw, 430px); margin: 0; } }
@media (max-height: 520px) and (min-aspect-ratio: 1/1) { #locker .lp { padding: 9px 14px 11px; } #locker h2 { font-size: 19px; margin-bottom: 7px; } #locker h2 small { line-height: 19px; } .lkp { margin: 8px 0 7px; } .lkp button { height: 30px; } .lkc { margin-bottom: 9px; } #locker .la .bigbtn, #locker .la .tu-side { height: 44px; font-size: 20px; } }`;

export function makeLocker({ E, W, F, R, SH, store, sfx, unlock, open, close }) {
  const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st); const el = document.createElement('section'); el.id = 'locker'; el.className = 'hidden'; el.setAttribute('aria-label', 'Locker room');
  el.innerHTML = '<div class="lp"><h2>LOCKER ROOM<small>drag Foxino to turn him</small></h2><div class="lkk"></div><div class="lkp"></div><div class="lkc"></div><div class="la"><button type="button" class="tu-side">SHUFFLE</button><button type="button" class="bigbtn">DONE</button></div></div>'; document.body.appendChild(el);
  const kits = el.querySelector('.lkk'), parts = el.querySelector('.lkp'), cols = el.querySelector('.lkc'), LK = { kit: store.get('penalty-kit', {}) || {}, part: 'shirt', yaw: 0.35, vel: 0, drag: null, t: 9, on: false }, same = (a, b) => KIT_PARTS.every((p) => (a[p] || null) === (b[p] || null));
  const draw = () => {
    kits.innerHTML = KITS.map((x, i) => `<button type="button" data-i="${i}" class="${same(LK.kit, x.kit) ? 'on' : ''}" aria-label="${x.name}">${icon(x.kit)}</button>`).join('');
    parts.innerHTML = KIT_PARTS.map((p) => `<button type="button" data-p="${p}" class="${LK.part === p ? 'on' : ''}">${NAME[p] || p.toUpperCase()}</button>`).join('');
    cols.innerHTML = `<button type="button" class="orig${!LK.kit[LK.part] ? ' on' : ''}" data-c="" aria-label="Original colour"></button>` + PALETTE.map((c) => `<button type="button" style="--c:${c}" class="${LK.kit[LK.part] === c ? 'on' : ''}" data-c="${c}" aria-label="${c}"></button>`).join(''); };
  const wear = (kit, cheer) => { if (kit) { LK.kit = { ...kit }; store.set('penalty-kit', LK.kit); draw(); tint(); } if (F.fox.setKit && (kit || Object.keys(LK.kit).length)) F.fox.setKit(LK.kit); if (cheer) { LK.t = 0; sfx.pick(); } };
  const on = (box, fn) => { box.onclick = (e) => { const b = e.target.closest('button'); if (b) fn(b.dataset); }; };
  on(kits, (d) => wear(KITS[+d.i].kit, true)); on(parts, (d) => { LK.part = d.p; sfx.click(); draw(); }); on(cols, (d) => { const k = { ...LK.kit }; if (d.c) k[LK.part] = d.c; else delete k[LK.part]; wear(k, true); });
  el.querySelector('.tu-side').onclick = () => { const k = {}, r = () => PALETTE[Math.floor(Math.random() * PALETTE.length)]; for (const p of KIT_PARTS) k[p] = r(); if (Math.random() < 0.7) k.socks = k.shirt; wear(k, true); }; el.querySelector('.bigbtn').onclick = () => { sfx.click(); LK.close(); };
  // the room (Blender B): the shirts on the hooks take the colour of his kit; while he is in here the ground outside is switched off, and the light comes from the front
  let room = null, away = [], shirts = null; const SUN0 = E.sunDir.clone(), back = E.scene.background, RZ = 8.88;
  const enter = () => { if (!room) { room = new E.THREE.Group(); for (const n of ['Locker', 'LockerThings', 'Shirts']) { const g = W.piece(n, n === 'Shirts'); if (!g) continue; room.add(g); if (n === 'Locker') g.traverse((m) => { m.castShadow = false; m.userData.noCast = true; }); if (n === 'Shirts') g.traverse((m) => { if (m.isMesh) shirts = m.material; }); } room.position.set(0, 0, RZ); room.name = 'room'; } away = E.scene.children.filter((x) => x !== F.root && !x.isLight && !x.isCamera && x.visible && x !== room); for (const x of away) x.visible = false; E.scene.add(room); E.scene.background = new E.THREE.Color(0x3a2c6c); E.sunDir.set(0.42, 0.66, 0.62).normalize(); tint(); };
  const leave = () => { if (!room || !room.parent) return; E.scene.remove(room); for (const x of away) x.visible = true; away = []; E.scene.background = back; E.sunDir.copy(SUN0); };
  const tint = () => { if (shirts) shirts.color.set(LK.kit.shirt || ORIG.shirt); };
  const cv = document.getElementById('gl'), up = (e) => { if (LK.drag && e.pointerId === LK.drag.id) { LK.drag = null; LK.vel = cl(LK.vel, -8, 8); } };
  cv.addEventListener('pointerdown', (e) => { if (!LK.on) return; LK.drag = { x: e.clientX, id: e.pointerId }; LK.vel = 0; cv.setPointerCapture(e.pointerId); }); cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  cv.addEventListener('pointermove', (e) => { const d = LK.drag; if (!d || e.pointerId !== d.id) return; const q = (e.clientX - d.x) / Math.min(innerWidth, innerHeight) * 5; LK.yaw += q; LK.vel = q * 60; d.x = e.clientX; });
  LK.wear = () => wear(null, false);
  LK.open = () => {
    unlock(); LK.on = true; LK.yaw = 0.35; LK.vel = 0; LK.t = 9; draw(); el.classList.remove('hidden'); open(); enter();
    SH.S.t = 0; SH.S.act = (t, dt) => { F.root.position.set(0, 0, 9.6); F.root.rotation.set(0, LK.yaw, 0); if (LK.t < 1.44) { const u = (LK.t % 0.72) / 0.72; F.do('c_jump', LK.t, 18, dt, u < 0.72 ? 0.35 * Math.sin(Math.PI * u / 0.72) : null); } else F.do('idle', t, 9, dt); F.root.position.y += 0.024; };
    SH.view(() => ({ pos: [0, 0.95, SH.up(13.9, 13.2)], look: [SH.up(0, 1.15), SH.up(0.2, 0.8), 9.6], fov: SH.fv(SH.up(0.25, 0.66), 0.3) }), 0.35); };
  LK.close = (quiet) => { const was = LK.on; LK.on = false; el.classList.add('hidden'); if (was) leave(); if (was && !quiet) close(); };
  LK.update = (rdt) => { LK.t += rdt; if (LK.on && !LK.drag) { LK.yaw += LK.vel * rdt; LK.vel *= Math.exp(-3 * rdt); } }; return LK;
}
