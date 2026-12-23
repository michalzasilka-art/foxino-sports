// FOXINO SPORTS · toy kit: the stage (23 Dec 2026, C3): the small object that stands in for the snow engine's E in a game with its own page (Penalties, Tennis).
// The question cards, the toy world and material, the effects, the music, the dark screens and the podium all take "E": give them this one.
//   import { makeStage } from '../toy/toystage.js?v=2';                 (from /penalty/: '/sports/toy/toystage.js?v=2')
//   const E = makeStage({ total: 10 });                                  // makes renderer, scene, camera, hemi, sun, rim and the picture pass itself, or takes yours:
//   const E = makeStage({ canvas, scene, camera, renderer, hemi, sun, rim, post, sfx, sunDir, shadow: 16, fov: 45, far: 420 });
//   const WD = toyWorld(E, 'stadium', { fog: [60, 260], ahead: V(0,0,-1) });    // 'stadium' = late sun from the side, the floodlights already on. STADIUM.sun is its direction
//   E.run((dt, rdt) => { … your game … }, { menu: () => inMenu });       // the whole frame loop: clock, waits, camera, sun, mood, picture, quality governor
// or with a loop of your own:   const dt = E.step(rdt, (dt) => { … }); E.draw();
// What it has (the same names and meanings as in sports/snow/engine.js, so a kit file or a podium written for one runs in the other):
//   T dt rdt timeScale slow · asked right combo missed[] · Q {level, dist} low · scene camera renderer sun hemi rim fogColor moodc post
//   cam(pos, look, k, fov) snapCam() shake(a) focus focusAt · wait(s) until(fn) · pop(word, at, cls, small) banner(text, small, ms) flash(colour) cine(on) fmtTime(s) · sfx · warm(text) · newGame()
import * as THREE from '/penalty/lib/three.module.min.js';
import { makePost } from '../look.js?v=6';
import { makeMood, MOODS } from '../mood.js?v=4';
import { LOW, QL, warm as warmAll, postStates, makeGovernor, pace } from '../perf.js?v=4';
import { quietSteps } from '../quietstep.js?v=1';   // (Coder 2: the governor's last step gets its shaders ready in small pieces first; on a slow PC the picture stood still for 1 to 3 seconds)
import { sfx as SFX } from '/penalty/sound.js';
import { WORLDS } from './toykit.js?v=4';

// the light of both stadium games: about an hour before sunset, the sky still blue, a warm band where it meets the stand, the four floodlights on (their pools: makeShade().lamp in 'lamp' colour)
WORLDS.stadium = WORLDS.stadium || { ground: 0x3f8fe0, second: 0x2f6bd0, structure: 0x5b2bb0, accent: 0xff7d22, sky: 0x6fbdf2, shadow: 0x4a4fc4, sun: [0xffd28a, 30], skies: [0x2478dc, 0x7cc0f2, 0xffe0b4], cloud: 0xfff3e0, clouds: 0.85,
  soft: 0.98, lean: 0.24, air: 0.62, warm: 0.42, rim: 2, deep: 0.45, vig: 0.55, dap: [2, 0, 0], rimC: 0xffd9a0, grade: [0.16, 0, 0.24, 0.18], kick: [0xffbe5a, 0x7f96ff], lamp: 0xfff2d0, lampK: 0.8, lampH: 0.35, glow: [0xffd38a, 0.8], stars: 0, farK: 1 };
{ const w = WORLDS.stadium; if (!MOODS['toy-stadium']) MOODS['toy-stadium'] = { ...MOODS['toy-meadow'], top: w.skies[0], hor: w.skies[2], ridge: [w.skies[2], w.skies[2], w.skies[2]], sun: w.sun[0], sunEl: Math.sin(w.sun[1] * Math.PI / 180), grade: { ...MOODS['toy-meadow'].grade, vig: w.vig } }; }
export const STADIUM = { sun: new THREE.Vector3(-0.78, 0.5, -0.38).normalize() };   // (you look toward -z: the sun stands half left ahead, so he gets a gold edge and the shadows fall to the right and a little toward you)

const $ = (id) => document.getElementById(id), cl = (v, a, b) => Math.max(a, Math.min(b, v)), esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const SPEED = cl(+new URLSearchParams(location.search).get('speed') || 1, 0.25, 8);   // (tests: ?speed=3)

export function makeStage(o = {}) {
  const canvas = o.canvas || $('gl'), renderer = o.renderer || new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); let pr = Math.min(window.devicePixelRatio || 1, QL.pr);
  if (!o.renderer) { renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.NoToneMapping; } renderer.info.autoReset = false;
  const scene = o.scene || new THREE.Scene(); if (!scene.fog) scene.fog = new THREE.Fog(0xffffff, 60, 320);
  const camera = o.camera || new THREE.PerspectiveCamera(o.fov || 45, 1, 0.1, o.far || 420); if (!camera.parent) scene.add(camera);
  const hemi = o.hemi || new THREE.HemisphereLight(0xffffff, 0x8a78c8, 1), sun = o.sun || new THREE.DirectionalLight(0xffffff, 2), rim = o.rim || new THREE.DirectionalLight(0xffffff, 0.5), half = o.shadow || 16;
  if (!o.sun) { sun.castShadow = true; sun.shadow.mapSize.setScalar(LOW ? 1024 : 2048); Object.assign(sun.shadow.camera, { left: -half, right: half, top: half, bottom: -half, near: 1, far: 160 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 4; }
  for (const l of [hemi, sun, sun.target, rim]) if (!l.parent) scene.add(l);
  const post = o.post || makePost(renderer, { aoRange: 90, blur: 0.35 }), sunDir = (o.sunDir || STADIUM.sun).clone(), sfx = o.sfx || SFX;

  const E = { THREE, scene, camera, renderer, hemi, sun, rim, post, POSTFX: post, sunDir, fogColor: 0xffffff, Q: { ...QL }, low: LOW, T: 0, dt: 0, rdt: 0, timeScale: 1, slow: 1, freeze: false, sfx, waiters: [], total: o.total || 0,
    asked: 0, right: 0, combo: 0, missed: [], focus: 12, focusAt: new THREE.Vector3(), camTargetPos: null, camTargetLook: null, camK: 5, camFov: camera.fov, shakeA: 0, tris: 0, calls: 0, maxTris: 0 };
  E.moodc = makeMood({ scene, renderer, hemi, sun, rim, post, sunDir }, 'toy-stadium', 1.7);
  E.newGame = () => { E.asked = E.right = E.combo = 0; E.missed = []; E.slow = E.timeScale = 1; E.maxTris = 0; };
  E.wait = (s) => new Promise((res) => E.waiters.push({ t: E.T + s, res })); E.until = (fn) => new Promise((res) => E.waiters.push({ fn, res }));
  E.shake = (a) => { E.shakeA = Math.max(E.shakeA, a); }; E.cine = (on) => document.body.classList.toggle('cine', !!on);
  E.fmtTime = (s0) => { const s = Math.round(s0 * 10) / 10, m = Math.floor(s / 60), r = s - m * 60; return m ? `${m}:${r.toFixed(1).padStart(4, '0')}` : r.toFixed(1); };

  // the camera: a target (place, look-at, opening) that it glides to; k = how fast (30 = at once, 3 = slowly); snapCam() = the next one is a cut
  const cp = new THREE.Vector3(), cq = new THREE.Vector3(), sh = new THREE.Vector3(), sv = new THREE.Vector3(), pv = new THREE.Vector3(); let init = false;
  E.cam = (pos, look, k = 5, fov = null) => { E.camTargetPos = pos; E.camTargetLook = look; E.camK = k; if (fov) E.camFov = fov; }; E.snapCam = () => { init = false; };
  function moveCam(rdt) {
    if (!E.camTargetPos) return; const k = 1 - Math.exp(-E.camK * rdt); if (!init) { cp.copy(E.camTargetPos); cq.copy(E.camTargetLook); if (Math.abs(camera.fov - E.camFov) > 0.01) { camera.fov = E.camFov; camera.updateProjectionMatrix(); } init = true; }
    cp.lerp(E.camTargetPos, k); cq.lerp(E.camTargetLook, Math.min(1, k * 1.6)); camera.position.copy(cp); if (Math.abs(camera.fov - E.camFov) > 0.01) { camera.fov += (E.camFov - camera.fov) * k; camera.updateProjectionMatrix(); }
    E.shakeA = Math.max(0, E.shakeA - rdt * 2.5); if (E.shakeA > 0) { const s = E.shakeA * E.shakeA * 0.35; camera.position.add(sh.set((Math.random() - 0.5) * s, (Math.random() - 0.5) * s, (Math.random() - 0.5) * s)); } camera.lookAt(cq); }

  // the words: over a place in the world (pop) or in the middle (banner); the slanted lettering comes from the screens (toyui.js)
  E.pop = (text, at, cls = 'perfect', small = '') => { const box = $('fxText'); if (!box) return; pv.copy(at).project(camera); const d = document.createElement('div'); d.className = `ptext ${cls}`; d.innerHTML = `${esc(text)}${small ? `<small>${esc(small)}</small>` : ''}`; d.style.left = `${cl((pv.x * 0.5 + 0.5) * innerWidth, 70, innerWidth - 70)}px`; d.style.top = `${cl((-pv.y * 0.5 + 0.5) * innerHeight, innerHeight * 0.2, innerHeight * 0.72)}px`; box.appendChild(d); setTimeout(() => d.remove(), 1050); };
  E.banner = (text, small = '', ms = 1400, bad = false) => { const b = $('banner'); if (!b) return; b.innerHTML = `${esc(text)}${small ? `<small>${esc(small)}</small>` : ''}`; b.classList.toggle('cm-bad', bad); b.classList.remove('pop'); b.hidden = false; void b.offsetWidth; b.classList.add('pop'); clearTimeout(b._t); b._t = setTimeout(() => { b.hidden = true; }, ms); };
  E.flash = (col) => { const f = $('flash'); if (!f) return; f.style.transition = 'none'; f.style.boxShadow = `inset 0 0 120px 30px ${col}`; f.style.opacity = '1'; void f.offsetWidth; f.style.transition = 'opacity .6s'; f.style.opacity = '0'; };

  E.step = (rdt, fn) => {
    E.timeScale += (E.slow - E.timeScale) * (1 - Math.exp(-(E.slow < 1 ? 9 : 4) * rdt)); const dt = E.freeze ? 0 : rdt * E.timeScale; E.dt = dt; E.rdt = rdt; E.T += dt;
    for (let i = E.waiters.length - 1; i >= 0; i--) { const w = E.waiters[i]; if (w && ((w.fn && w.fn()) || (!w.fn && E.T >= w.t))) { E.waiters.splice(i, 1); w.res(); } }
    if (fn) fn(dt, rdt); moveCam(rdt);
    if (E.focusAt) { sun.position.copy(E.focusAt).addScaledVector(sunDir, 80); sun.target.position.copy(E.focusAt); rim.position.copy(E.focusAt).add(sv.copy(sunDir).multiply(pv.set(-1, 0, -1)).setY(0.5).normalize().multiplyScalar(60)); rim.target = sun.target; }
    if (E.moodc.update(rdt)) E.fogColor = E.moodc.fog.getHex(); if (E.fogColor != null) scene.fog.color.setHex(E.fogColor); return dt; };
  E.draw = () => { renderer.info.reset(); post.draw(scene, camera, E.focus); E.tris = renderer.info.render.triangles; E.calls = renderer.info.render.calls; if (E.tris > E.maxTris) E.maxTris = E.tris; };
  E.resize = () => { renderer.setPixelRatio(pr); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); };
  if (!o.renderer) { addEventListener('resize', E.resize); E.resize(); }
  E.run = (fn, { menu = null } = {}) => { let last = performance.now(); const QS = quietSteps({ renderer, scene, camera, G: post.GFX }), G = makeGovernor({ renderer, G: QS, get: () => pr, set: (v) => { pr = v; E.resize(); } });
    const frame = (now) => { requestAnimationFrame(frame); if (E.hold) { last = now; return; }   /* (tests: E.hold = true, then E.step and E.draw by hand) */ if (!pace(now, menu ? !!menu() : false)) return; const t0 = performance.now(), raw = now - last; last = now; E.step(Math.min(0.05, raw / 1000) * SPEED, fn); E.draw(); if (!QS.busy) G.tick(raw, performance.now() - t0); QS.tick(); }; requestAnimationFrame(frame); };
  // behind the loading screen: every picture and shader on the graphics chip, the whole scene drawn once (perf.js)
  E.warm = async (text) => { try { await warmAll(renderer, scene, camera, { text: text || (() => {}), states: postStates(renderer, post.GFX, () => post.target()), draw: () => post.draw(scene, camera, E.focus) }); } catch (e) { console.warn('warm', e); } };
  if (LOW && !post.GFX.forced) post.GFX.level = Math.min(post.GFX.level, QL.gfx ?? 0);
  window.STAGE = E; return E;
}
