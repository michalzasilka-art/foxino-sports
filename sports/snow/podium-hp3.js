// The extreme Halfpipe: the podium in the arena (22 Dec 2026, C3), at night: three blocks of pressed snow with steel edges and a light in the medal's colour, the riders with their
// boards, a name plate on every block (on a phone held upright: a board under them instead, big enough to read), confetti and fireworks behind them. First a close look at the player, then the lens swings back to all four.
//   import { makePodium, STUMPS } from './podium-hp3.js?v=1';
//   const POD = makePodium(E, { x, y, z, yaw, stump, FX });     // build(). (x, y, z) = the middle of the podium on the ground, yaw = the way its front looks (radians, 0 = +z)
//                                                               // stump = Blender H's podium (an Object3D, front = +z, steps as in STUMPS), else a stand-in from code. FX = the game's makeToyFx (or none)
//   podium: (E, r) => POD.show([{ name, R, me, pts }, …])       // the game's podium method; the list by place. R = the rider object (root, play, tick, dur, smile), face = his picture for the board. Resolves after 6 s or a tap
//   in update():  if (POD.on) { POD.update(rdt); return; }      // it moves the camera too and ticks the riders
//   POD.hide();                                                 // in reset(): the riders go back to the game
import * as THREE from '/penalty/lib/three.module.min.js';
import { toyMaterial, applyToy, paint, makeBlobs, roundBox } from '../toy/toykit.js?v=3';

// the steps: x, height, radius (1st, 2nd on the viewer's left, 3rd on the right), and where the 4th stands on the grass. Narrow, so a phone held upright sees all four
export const STUMPS = [[0, 1.3, 0.98], [-1.95, 0.92, 0.88], [1.95, 0.62, 0.88]], FOURTH = [3.35, 0, 0.75], FRONT = [0.62, 0, 3.1], BIG = 1.22;   // (FRONT: his place on an upright phone; BIG: the riders are a little larger here than on the trail)
const FACE = { foxino: 'foxino', rob: 'rob', bruno: 'bear', holly: 'hare' }, esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const EDGE = [['#FFC928', '#C98A12'], ['#CFD6EA', '#8D96B8'], ['#E39A5E', '#A8623A'], ['#E9E6FA', '#BDB6E0']], ease = (u) => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };

export function makePodium(E, o = {}) {
  const G = new THREE.Group(); G.position.set(o.x || 0, o.y || 0, o.z || 0); G.rotation.y = o.yaw || 0; G.visible = false; G.name = 'toyPodium'; E.scene.add(G); G.updateMatrixWorld(true);
  let pt = innerWidth < innerHeight; const four = () => (pt ? FRONT : FOURTH);
  if (!document.getElementById('podCss')) { const s = document.createElement('style'); s.id = 'podCss'; s.textContent = CSS; document.head.appendChild(s); } const board = document.createElement('div'); board.id = 'podBoard'; document.body.appendChild(board);
  const plates = [], V = (x, y, z) => new THREE.Vector3(x, y, z), W = (x, y, z) => G.localToWorld(V(x, y, z)), snow = toyMaterial('cloth', { vertexColors: true, rim: 0.14 }), steel = toyMaterial('metal', { color: 0x7c88b4 }), POD = { on: false, group: G, t: 0, list: [] };

  // ---- the blocks (until Blender H's podium is there)
  if (o.stump) { const s = o.stump; s.position.set(0, 0, 0); s.rotation.set(0, 0, 0); applyToy(s, { cast: false }); G.add(s); }
  else STUMPS.forEach(([x, h, r], i) => {
    const w = r * 2.02, b = new THREE.Mesh(paint(roundBox(w, h + 0.3, w * 0.92, 0.1, 2), 0xb4c6f2), snow); b.geometry.computeBoundingBox(); b.position.set(x, h - b.geometry.boundingBox.max.y, 0); G.add(b);
    const e = new THREE.Mesh(new THREE.BoxGeometry(w * 1.02, 0.07, w * 0.94), steel); e.position.set(x, h - 0.16, 0); G.add(e); const l = new THREE.Mesh(new THREE.BoxGeometry(w * 0.86, 0.06, 0.05), toyMaterial('glow', { color: [0xffc928, 0xdfe9ff, 0xff9a4a][i], keep: 1 })); l.position.set(x, 0.12, w * 0.47); G.add(l); });
  G.traverse((m) => { if (m.isMesh) { m.userData.noCast = true; m.receiveShadow = true; } });
  const B = makeBlobs(G, 5, { opacity: 0.4 }); STUMPS.forEach(([x, , r], i) => B.set(i, x, 0, 0, r * 1.75)); B.hide(3); B.hide(4);

  // ---- a name plate: a cream board with a thick edge in the medal's colour, drawn when it is needed (one canvas each, used again)
  function plate(i, e) {
    let pl = plates[i]; if (!pl) { const c = document.createElement('canvas'); c.width = 512; c.height = 208; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 208 / 512), new THREE.MeshBasicMaterial({ map: t, transparent: true, forceSinglePass: true, fog: false, depthTest: false })); m.userData.noCast = true; m.renderOrder = 8;   /* (always in front: a bank or a post before the podium may never hide a number) */ G.add(m); pl = plates[i] = { c, t, m }; }
    const g = pl.c.getContext('2d'), name = String(e.name || '').slice(0, 12); g.clearRect(0, 0, 512, 208); const lean = (x, y, w, h, f) => { const s = 0.17 * h; g.beginPath(); g.moveTo(x + s, y); g.lineTo(x + w, y); g.lineTo(x + w - s, y + h); g.lineTo(x, y + h); g.closePath(); g.fillStyle = f; g.fill(); }, dark = g.createLinearGradient(0, 20, 0, 180); dark.addColorStop(0, e.me ? '#5f95ff' : '#3560cf'); dark.addColorStop(1, e.me ? '#2f63de' : '#16295f'); lean(2, 6, 508, 196, '#0B1238'); lean(16, 18, 480, 172, EDGE[i][1]); lean(18, 18, 476, 160, EDGE[i][0]); lean(136, 28, 346, 138, dark);
    g.fillStyle = '#0B1238'; g.textBaseline = 'middle'; g.textAlign = 'center'; g.font = "400 104px 'Lilita One', sans-serif"; g.fillText(String(i + 1), 92, 102); g.fillStyle = '#FFFFFF';
    let px = 64; do { g.font = `400 ${px}px 'Lilita One', sans-serif`; px -= 3; } while (g.measureText(name).width > 292 && px > 26); g.textAlign = 'left'; g.fillText(name, 170, e.pts != null ? 76 : 96); if (e.pts != null) { g.font = "900 36px Nunito, system-ui, sans-serif"; g.fillStyle = '#FFD894'; g.fillText(`${e.pts} points`, 168, 130); } pl.t.needsUpdate = true;
    const s = i < 3 ? STUMPS[i] : null, w = i === 0 ? 1.72 : 1.56; pl.m.scale.setScalar(w); if (s) { pl.m.position.set(s[0] + [0, 0.16, -0.04][i], Math.max(0.4, s[1] * 0.5) + [0, 0.1, 0.02][i], s[2] * 1.02 + 0.16); pl.m.rotation.x = -0.12; } else { pl.m.position.set(FOURTH[0] + 0.22, 0.36, FOURTH[2] + 0.95); pl.m.rotation.x = -0.35; pl.m.scale.setScalar(1.36); } pl.m.visible = !pt;
  }

  // Blender E's cheer begins where his brake ends: the board lies across, he looks down the hill. Every other clip has him sideways. So the root turns the other way while the clips blend: he always faces the lens
  const LEAN = [0.3, 0.42, -0.42, -0.5], yawOf = (r, n, i) => G.rotation.y + (n === 'cheer' && r.acts && r.acts.brake ? 0.2 * Math.sign(LEAN[i]) : Math.PI / 2 + LEAN[i]), clip = (e, i, n, fade) => { e.R.play(n, fade); e._yaw = yawOf(e.R, n, i); e._rate = Math.abs(e._yaw - e.R.root.rotation.y) / Math.max(0.01, fade); };
  let skip = null, burst = 0, rocket = 0.8;
  Object.assign(POD, {
    // list by place: [{ name, R, me, pts }]
    async show(list, opt = {}) {
      POD.hide(); POD.list = list.slice(0, 4); POD.me = Math.max(0, POD.list.findIndex((e) => e.me)); POD.t = 0; POD.on = true; G.visible = true; burst = 0; rocket = 0.8; pt = innerWidth < innerHeight; if (POD.list.length > 3) B.set(3, four()[0], 0, four()[2], 0.85); else B.hide(3);
      board.innerHTML = POD.list.map((e, i) => `<div class="r${i + 1}${e.me ? ' me' : ''}"><b>${i + 1}</b><img alt="" src="${e.face || `/sports/snow/ui/mtb/head-${FACE[String(e.name).toLowerCase()] || 'foxino'}.webp`}"><span>${esc(e.name)}</span>${e.pts != null ? `<i>${e.pts}</i>` : ''}</div>`).join(''); board.className = ''; document.body.classList.add('toypod'); E.slow = 1;
      POD.list.forEach((e, i) => { const [x, y, z] = i < 3 ? [STUMPS[i][0], STUMPS[i][1] + 0.02, 0] : four(), r = e.R; plate(i, e); if (!r) return; e._p = r.root.position.clone(); e._q = r.root.quaternion.clone(); e._v = r.root.visible; e._s = r.root.scale.x; e._c = []; r.root.scale.setScalar(e._s * BIG); r.root.traverse((m) => { if (m.isMesh && (i === 0 || e.me ? 0 : m.castShadow || !m.userData.noCast)) { e._c.push([m, m.castShadow, m.userData.noCast]); m.castShadow = false; m.userData.noCast = true; } });   /* (only the winner and the player throw a real shadow: four full riders are many triangles) */ r.root.visible = true; r.root.position.copy(W(x, y, z)); r.root.rotation.set(0, yawOf(r, i === 3 ? 'stance_idle' : 'cheer', i), 0); e._yaw = r.root.rotation.y; e._rate = 0; if (r.body) r.body.scale.set(1, 1, 1); r.play(i === 3 ? 'stance_idle' : 'cheer', 0.15); e._next = r.dur ? r.dur('cheer') + 0.4 + i * 0.5 : 3; if (i < 3 && r.smile) r.smile(3); });
      if (E.sun) { E.focusAt = null; const c = W(0, 0.8, 0), d = W(-0.62, 1.62, 0.8).sub(c).add(V(0, 0, 0)).normalize(); E.sun.position.copy(c).addScaledVector(d, 90); E.sun.target.position.copy(c); }   // (the sun stands behind the lens, so every face is lit)
      E.snapCam && E.snapCam(); POD.camera(); await new Promise((res) => { skip = res; const t0 = E.T, tap = () => { if (POD.t > 2.4) done(); }, done = () => { removeEventListener('pointerdown', tap); skip = null; res(); }; addEventListener('pointerdown', tap); E.until(() => !POD.on || E.T - t0 > (opt.hold ?? 6)).then(done); }); board.className = 'gone';   // (the board makes room for the end screen; the riders go on cheering behind it)
    },
    update(rdt) {
      if (!POD.on) return; POD.t += rdt; POD.list.forEach((e, i) => { const r = e.R; if (!r) return; if (POD.t > e._next) { e._next = POD.t + (r.dur ? r.dur('cheer') : 1.6) + (i === 0 ? 0.25 : 2.2 + i); clip(e, i, i === 3 || (i > 0 && Math.random() < 0.4) ? 'stance_idle' : 'cheer', 0.25); } { const a = r.root.rotation, d = e._yaw - a.y, q = (e._rate || 0) * rdt; if (d) a.y = Math.abs(d) <= q ? e._yaw : a.y + Math.sign(d) * q; } if (r.tick) r.tick(rdt); });
      { const e = POD.list[3]; if (e && e.R && POD.me !== 3) e.R.root.visible = POD.t > 1.55; }   /* (upright he stands in front: not in the close look) */ if (POD.t > 2.3 && !board.className) board.className = 'on'; if (o.FX && burst < 4 && POD.t > [0.35, 1.5, 3, 4.4][burst]) { o.FX.confetti(W([0, -1.7, 1.7, 0][burst], 2.6, 0.2), 0.9, 26); burst++; }
      if (o.FX && o.FX.firework && POD.t > rocket) { rocket = POD.t + 0.55 + 0.7 * Math.random(); const x = (Math.random() * 2 - 1) * 13; o.FX.firework(W(x, 9 + 6 * Math.random(), -24 - 8 * Math.random()), [0xffb347, 0x8fd8ff, 0xb48cff, 0xff6a52][Math.random() * 4 | 0], 0.8 + 0.4 * Math.random()); } POD.camera(); },
    // 0 .. 1.5 s: close to the player, 25 degrees like a portrait; then back and up until all four fit, whatever the shape of the screen
    camera() {
      const as = innerWidth / innerHeight, n = POD.list.length, i = POD.me, s = i < 3 ? [STUMPS[i][0], STUMPS[i][1], 0] : four(), u = ease((POD.t - 1.5) / 1.5), fov = pt ? 46 : 40, th = Math.tan(fov * Math.PI / 360), side = n > 3 && !pt, half = side ? 3.35 : 2.62, mx = side ? 0.62 : 0, D = Math.max(half / (th * as), 2.5 / th) * 1.02 + (pt ? 0.2 : 0.9), drift = 0.22 * Math.sin(POD.t * 0.5);
      const near = Math.max(4.6, 1.0 / (th * as)) + 0.4, a = V(s[0] + (i === 3 && pt ? -0.95 : 1.0) - POD.t * 0.12 * (i === 3 && pt ? -1 : 1), s[1] + 1.6, near + s[2]), al = V(s[0], s[1] + 1.05, s[2]), b = V(mx + drift, pt ? 4.1 : 2.45, D), bl = V(mx, pt ? 0.35 : 1.3, 0),   // (upright: a little from above, the board covers the lowest part)
        pos = a.lerp(b, u), look = al.lerp(bl, u); E.cam(W(pos.x, pos.y, pos.z), W(look.x, look.y, look.z), 30, fov); E.focus = 8; },
    hide() { if (skip) { const s = skip; skip = null; s(); } if (!POD.on && !G.visible) return; POD.on = false; G.visible = false; board.className = ''; document.body.classList.remove('toypod'); for (const p of plates) if (p) p.m.visible = false; for (const e of POD.list) if (e.R && e._p) { e.R.root.position.copy(e._p); e.R.root.quaternion.copy(e._q); e.R.root.visible = e._v; e.R.root.scale.setScalar(e._s); for (const [m, c, k] of e._c) { m.castShadow = c; m.userData.noCast = k; } e._p = null; } POD.list = []; },
  });
  return POD;
}
const CSS = `
#podBoard { position: fixed; z-index: 3; left: 50%; bottom: calc(26px + env(safe-area-inset-bottom, 0px)); width: min(360px, calc(100% - 28px)); box-sizing: border-box; padding: 11px 11px 15px; display: grid; gap: 6px; isolation: isolate; color: #fff; opacity: 0; transform: translate(calc(-50% - 60vw), 0); transition: transform .16s ease-out, opacity .1s; pointer-events: none; }
#podBoard::before, #podBoard::after { content: ''; position: absolute; inset: 0; z-index: -1; background: linear-gradient(180deg, #3f3488 0%, #2a2258 40%, #1c173c 100%); clip-path: polygon(0 0, calc(100% - 20px) 0, 100% 20px, 100% 100%, 20px 100%, 0 calc(100% - 20px)); } #podBoard::before { inset: -4px; z-index: -2; background: linear-gradient(135deg, #ffc928, #ff5a3c 55%, #6a5bd6); }
#podBoard.on { opacity: 1; transform: translate(-50%, 0); }
#podBoard div { display: flex; align-items: center; gap: 10px; height: 42px; padding: 0 12px 0 8px; position: relative; isolation: isolate; font: 400 21px/1 'Lilita One', sans-serif; } #podBoard div::before { content: ''; position: absolute; inset: 0 4px; z-index: -1; transform: skewX(-9deg); border-radius: 4px; background: rgba(255, 255, 255, .08); } #podBoard .me::before { background: linear-gradient(90deg, #ff7a3c, #ffb01f); } #podBoard .me { color: #14102e; }
#podBoard b { flex: none; width: 30px; height: 30px; margin-left: 5px; border-radius: 4px; transform: skewX(-9deg); display: grid; place-items: center; font-weight: 400; font-size: 20px; color: #14102e; background: #b9b1ea; box-shadow: 0 0 0 2.5px #14102e; } #podBoard .r1 b { background: #ffc928; } #podBoard .r2 b { background: #cfd6ea; } #podBoard .r3 b { background: #e39a5e; }
#podBoard img { width: 34px; height: 34px; object-fit: contain; } #podBoard span { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } #podBoard i { font-style: normal; font-variant-numeric: tabular-nums; }
@media (min-aspect-ratio: 1/1) { #podBoard { display: none; } }
`;
