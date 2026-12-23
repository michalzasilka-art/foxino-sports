// FOXINO SPORTS · toy kit: the podium for two to four players, for every game (23 Dec 2026, C3; the bike and the Halfpipe keep podium-mtb2.js and podium-hp3.js, the same idea). First a close look at
// the player, then the lens swings back to all of them; name plates on the steps, on a phone held upright a board under them, confetti.
//   import { makePodium } from '../toy/toypodium.js?v=3';
//   const POD = makePodium(E, { x, y, z, yaw, FX, stand, plates: true, hold: 6 });     // the middle on the ground; yaw = the way its front looks (0 = +z). stand = a Blender podium (its steps in stand.userData.steps = [[x, height], …] by place), else blocks from code
//   await POD.show([{ name: 'Foxino', R, me: true, val: '2 games', face: 'foxino' }, { name: 'Rob', R, val: '1 game', face: 'rob' }]);      // by place; resolves after hold seconds or a tap (after 2.4 s)
//   in update():  if (POD.on) { POD.update(rdt); return; }      // it moves the lens and ticks the players
//   POD.hide();                                                 // before the next game: everybody goes back to where he was
// R = { root, play(what), tick(dt) }: what = 'cheer' (the winner all the time, the others now and then), 'idle' or 'sad' (the last of two). scale (optional) makes him bigger here
import * as THREE from '/penalty/lib/three.module.min.js';
import { toyMaterial, applyToy, paint, makeBlobs } from './toykit.js?v=4';
import { nameFont, nameHTML, nameReady } from './toyname.js?v=1';

const V = (x, y, z) => new THREE.Vector3(x, y, z), ease = (u) => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); }, esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const HEAD = { foxino: 'foxino', fox: 'fox', rob: 'rob', bruno: 'bear', bear: 'bear', holly: 'hare', hare: 'hare', cat: 'cat', panda: 'panda', otter: 'otter', raccoon: 'raccoon' }, pic = (n) => (/[./]/.test(n) ? n : `/sports/snow/ui/mtb/head-${HEAD[String(n).toLowerCase()] || 'foxino'}.webp`);
const STEPS = { 2: [[-0.74, 1.0], [0.74, 0.56]], 3: [[0, 1.12], [-1.45, 0.74], [1.45, 0.46]], 4: [[0, 1.12], [-1.45, 0.74], [1.45, 0.46], [2.65, 0]] }, EDGE = [['#FFC928', '#C98A12'], ['#CFD6EA', '#8D96B8'], ['#E39A5E', '#A8623A'], ['#E9E6FA', '#BDB6E0']], W0 = 1.4, D0 = 1.4;

export function makePodium(E, o = {}) {
  nameReady();   // (the letters of every name are there before a plate is drawn: Jiří, Tomáš)
  const G = new THREE.Group(); G.position.set(o.x || 0, o.y || 0, o.z || 0); G.rotation.y = o.yaw || 0; G.visible = false; G.name = 'toyPodium'; E.scene.add(G); G.updateMatrixWorld(true); const W = (x, y, z) => G.localToWorld(V(x, y, z));
  if (!document.getElementById('podCss')) { const s = document.createElement('style'); s.id = 'podCss'; s.textContent = CSS; document.head.appendChild(s); } let board = document.getElementById('podBoard'); if (!board) { board = document.createElement('div'); board.id = 'podBoard'; document.body.appendChild(board); }
  const cs = getComputedStyle(document.body), col = (n, d) => { const v = cs.getPropertyValue(n).trim(); return new THREE.Color(v || d).getHex(); }, sets = {}, plates = [], POD = { on: false, group: G, t: 0, list: [] }, blobs = makeBlobs(G, 5, { opacity: 0.4 });

  for (const n of o.faces || ['foxino', 'fox', 'rob']) { const i = new Image(); i.src = pic(n); if (i.decode) i.decode().catch(() => {}); }   // (the small heads of the board: ready before they are needed)
  // the blocks: soft corners, the game's dark colour, a gold band and a pale top
  function block(x, h) {
    const w = W0, d = D0, r = 0.16, s = new THREE.Shape(), a = -w / 2, b = -d / 2; s.moveTo(a + r, b); s.lineTo(a + w - r, b); s.quadraticCurveTo(a + w, b, a + w, b + r); s.lineTo(a + w, b + d - r); s.quadraticCurveTo(a + w, b + d, a + w - r, b + d); s.lineTo(a + r, b + d); s.quadraticCurveTo(a, b + d, a, b + d - r); s.lineTo(a, b + r); s.quadraticCurveTo(a, b, a + r, b);
    const ex = (y0, y1, k, c, bev) => { const g = new THREE.ExtrudeGeometry(s, { depth: y1 - y0 - 2 * bev, bevelEnabled: bev > 0, bevelSize: bev, bevelThickness: bev, bevelOffset: -bev, bevelSegments: 2, curveSegments: 5 }); g.rotateX(-Math.PI / 2); g.scale(k, 1, k); g.translate(x, y0 + bev, 0); const m = new THREE.Mesh(paint(g, c), toyMaterial('plastic', { vertexColors: true })); m.receiveShadow = true; m.userData.noCast = true; return m; };
    return [ex(0, h - 0.09, 1, col('--f0', '#4a3a9e'), 0.03), ex(h - 0.13, h - 0.05, 1.045, 0xffc928, 0.025), ex(h - 0.07, h, 0.99, 0xfff3da, 0.03)]; }
  function stage(n) { for (const k in sets) sets[k].visible = false; if (o.stand) { if (!o.stand.parent) { applyToy(o.stand, { cast: false }); G.add(o.stand); } return o.stand.userData.steps || STEPS[n]; } if (!sets[n]) { const g = sets[n] = new THREE.Group(); STEPS[n].forEach(([x, h]) => { if (h > 0) g.add(...block(x, h)); }); G.add(g); } sets[n].visible = true; return STEPS[n]; }

  // a name plate on the front of a step (one canvas each, drawn when it is needed)
  function plate(i, e, S) {
    let pl = plates[i]; if (!pl) { const c = document.createElement('canvas'); c.width = 512; c.height = 208; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 208 / 512), new THREE.MeshBasicMaterial({ map: t, transparent: true, forceSinglePass: true, fog: false })); m.userData.noCast = true; m.renderOrder = 8; G.add(m); pl = plates[i] = { c, t, m }; }
    const g = pl.c.getContext('2d'), name = String(e.name || '').slice(0, 12), lean = (x, y, w, h, f) => { const s = 0.17 * h; g.beginPath(); g.moveTo(x + s, y); g.lineTo(x + w, y); g.lineTo(x + w - s, y + h); g.lineTo(x, y + h); g.closePath(); g.fillStyle = f; g.fill(); }, dark = g.createLinearGradient(0, 20, 0, 180); g.clearRect(0, 0, 512, 208); dark.addColorStop(0, e.me ? '#7a6be8' : '#453a96'); dark.addColorStop(1, e.me ? '#4a3dad' : '#221c46'); lean(2, 6, 508, 196, '#14102E'); lean(16, 18, 480, 172, EDGE[i][1]); lean(18, 18, 476, 160, EDGE[i][0]); lean(136, 28, 346, 138, dark);
    g.fillStyle = '#14102E'; g.textBaseline = 'middle'; g.textAlign = 'center'; g.font = "400 104px 'Lilita One', Nunito, sans-serif"; g.fillText(String(i + 1), 92, 102); g.fillStyle = '#FFFFFF'; let px = 64; do { g.font = nameFont(name, px); px -= 3; } while (g.measureText(name).width > 292 && px > 26); g.textAlign = 'left'; g.fillText(name, 170, e.val != null ? 76 : 96); if (e.val != null) { g.font = '900 36px Nunito, system-ui, sans-serif'; g.fillStyle = '#FFD894'; g.fillText(String(e.val), 168, 130); } pl.t.needsUpdate = true;
    const [x, h] = S[i]; pl.m.scale.setScalar(h > 0 ? 1.34 : 1.2); pl.m.position.set(x, h > 0 ? Math.max(0.29, h * 0.46) : 0.3, h > 0 ? D0 / 2 + 0.075 : 1.3); pl.m.rotation.x = h > 0 ? 0 : -0.3; pl.m.visible = !pt && o.plates !== false; }

  let skip = null, burst = 0, pt = false, S = STEPS[2], n = 2;
  Object.assign(POD, {
    async show(list, opt = {}) {
      POD.hide(); POD.list = list.slice(0, 4); n = Math.max(2, POD.list.length); POD.me = Math.max(0, POD.list.findIndex((e) => e.me)); POD.t = 0; POD.on = true; G.visible = true; burst = 0; pt = innerWidth < innerHeight; S = stage(n); for (let i = 0; i < 4; i++) if (i < POD.list.length) blobs.set(i, S[i][0], 0.012, 0, S[i][1] > 0 ? 1.25 : 0.7); else blobs.hide(i); for (const p of plates) if (p) p.m.visible = false;
      board.innerHTML = POD.list.map((e, i) => `<div class="r${i + 1}${e.me ? ' me' : ''}"><b>${i + 1}</b><img alt="" src="${pic(e.face || e.name)}"><span>${nameHTML(e.name)}</span>${e.val != null ? `<i>${esc(e.val)}</i>` : ''}</div>`).join(''); board.className = ''; document.body.classList.add('toypod'); E.slow = 1;
      POD.list.forEach((e, i) => { const r = e.R; plate(i, e, S); if (!r) return; e._p = r.root.position.clone(); e._q = r.root.rotation.clone();   /* (the three angles as they were: from a quaternion a half turn comes back as x = z = 180 degrees, and a game that then sets only y has him facing the wrong way) */ e._v = r.root.visible; e._s = r.root.scale.x; r.root.scale.setScalar(e._s * (e.scale || 1)); r.root.visible = true; r.root.position.copy(W(S[i][0], S[i][1] + 0.005, 0.05)); r.root.rotation.set(0, G.rotation.y + (S[i][0] ? -Math.sign(S[i][0]) * 0.2 : 0), 0); r.play(i === 0 ? 'cheer' : POD.list.length === 2 ? 'sad' : 'idle'); e._next = 2 + i; });
      E.snapCam && E.snapCam(); POD.camera(); await new Promise((res) => { skip = res; const t0 = E.T, tap = () => { if (POD.t > 2.4) done(); }, done = () => { removeEventListener('pointerdown', tap); skip = null; res(); }; addEventListener('pointerdown', tap); E.until(() => !POD.on || E.T - t0 > (opt.hold ?? o.hold ?? 6)).then(done); }); board.className = 'gone'; },
    update(rdt) {
      if (!POD.on) return; POD.t += rdt; POD.list.forEach((e, i) => { const r = e.R; if (!r) return; if (i && POD.list.length > 2 && POD.t > e._next) { e.up = !e.up; e._next = POD.t + (e.up ? 1.8 : 2.4 + i * 0.7); r.play(e.up ? 'cheer' : 'idle'); } if (r.tick) r.tick(rdt); });
      if (POD.t > 2.2 && !board.className) board.className = 'on'; if (o.FX && burst < 4 && POD.t > [0.35, 1.5, 3, 4.4][burst]) { o.FX.confetti(W([0, -1.6, 1.6, 0][burst], 2.7, 0.3), 0.9, 26); burst++; } POD.camera(); },
    // 0 .. 1.4 s: close to the player, like a portrait; then back and a little up until all of them fit, whatever the shape of the screen
    camera() {
      const as = innerWidth / innerHeight, i = POD.me, [sx, sh] = S[i], u = ease((POD.t - 1.4) / 1.5), fov = pt ? 46 : 38, th = Math.tan(fov * Math.PI / 360), four = n === 4 && (!pt || i === 3), half = n === 2 ? 1.5 : four ? 3.0 : 2.25, mx = four ? 0.65 : 0,   /* (upright the first three fill the picture; when the player himself came fourth, it goes back until he is in it: Coder 1) */ D = Math.max(half / (th * as), (pt ? 2.4 : 1.75) / th) * 1.02 + 0.75, drift = 0.25 * Math.sin(POD.t * 0.5), near = Math.max(3.1, 0.85 / (th * as)), ENG = pt || E.run ? 1 : 0.78;   // (on a wide screen the snow engine narrows every lens to 78 %)
      // sideways the outer plates have to fit as well: the lens opens as far as they need, never less than it was
      const open = pt ? fov : Math.max(fov, 2 * Math.atan((n === 2 ? 1.5 : n === 3 ? 2.25 : 2.95) / ((D - 0.78) * as)) * 180 / Math.PI / ENG);
      const a = V(sx + 0.95 - POD.t * 0.14, sh + 1.0, near), al = V(sx, sh + 0.92, 0), b = V(mx + drift, pt ? 2.5 : 1.75, D), bl = V(mx, pt ? 0.75 : four && as > 1.9 ? 1.08 : 1.2, 0), p = a.lerp(b, u), l = al.lerp(bl, u); E.cam(W(p.x, p.y, p.z), W(l.x, l.y, l.z), 30, fov + (open - fov) * u); E.focus = 8; },
    hide() { if (skip) { const s = skip; skip = null; s(); } if (!POD.on && !G.visible) return; POD.on = false; G.visible = false; board.className = ''; document.body.classList.remove('toypod'); for (const e of POD.list) if (e.R && e._p) { const r = e.R.root; r.position.copy(e._p); r.rotation.copy(e._q); r.visible = e._v; r.scale.setScalar(e._s); e._p = null; } POD.list = []; },
  });
  return POD;
}
const CSS = `
#podBoard { position: fixed; z-index: 3; left: 50%; bottom: calc(26px + env(safe-area-inset-bottom, 0px)); width: min(360px, calc(100% - 28px)); box-sizing: border-box; padding: 11px 11px 15px; display: grid; gap: 6px; isolation: isolate; color: #fff; opacity: 0; transform: translate(calc(-50% - 60vw), 0); transition: transform .16s ease-out, opacity .1s; pointer-events: none; }
#podBoard::before, #podBoard::after { content: ''; position: absolute; inset: 0; z-index: -1; background: linear-gradient(180deg, #3f3488 0%, #2a2258 40%, #1c173c 100%); clip-path: polygon(0 0, calc(100% - 20px) 0, 100% 20px, 100% 100%, 20px 100%, 0 calc(100% - 20px)); } #podBoard::before { inset: -4px; z-index: -2; background: linear-gradient(135deg, #ffc928, #ff5a3c 55%, #6a5bd6); }
#podBoard.on { opacity: 1; transform: translate(-50%, 0); }
#podBoard div { display: flex; align-items: center; gap: 10px; height: 44px; padding: 0 12px 0 8px; position: relative; isolation: isolate; font: 400 21px/1 'Lilita One', Nunito, sans-serif; } #podBoard div::before { content: ''; position: absolute; inset: 0 4px; z-index: -1; transform: skewX(-9deg); border-radius: 4px; background: rgba(255, 255, 255, .08); } #podBoard .me::before { background: linear-gradient(90deg, #ff7a3c, #ffb01f); } #podBoard .me { color: #14102e; }
#podBoard b { flex: none; width: 30px; height: 30px; margin-left: 5px; border-radius: 4px; transform: skewX(-9deg); display: grid; place-items: center; font-weight: 400; font-size: 20px; color: #14102e; background: #b9b1ea; box-shadow: 0 0 0 2.5px #14102e; } #podBoard .r1 b { background: #ffc928; } #podBoard .r2 b { background: #cfd6ea; } #podBoard .r3 b { background: #e39a5e; }
#podBoard img { width: 34px; height: 34px; object-fit: contain; } #podBoard span { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } #podBoard i { font-style: normal; font-variant-numeric: tabular-nums; }
@media (min-aspect-ratio: 1/1) { #podBoard { display: none; } }
`;
export { CSS as podCss };
