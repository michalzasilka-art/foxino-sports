// perf.js — nothing pops in after the loading screen, and the memory rules for cheap phones, for every Foxino Sports game.
// (2026-12-03, Michal through the Prompt Queue: "no more pop-in at the start ... the loading screen must not end until every model and texture
// needed for the start of the ride is downloaded AND decoded/uploaded to the GPU. Then render the whole starting scene once hidden (warm-up:
// compile shaders, upload textures), and only then fade in ... a memory budget for low-end Android: a cheap phone with about 2-3 GB RAM")
//
// It works next to /sports/boot.js (2026-12-02), which already keeps a model's pictures at 1024 px on phones and starts a low-memory phone
// at 1.5 screen pixels. This file adds, for whoever imports it (the snow engine, Penalties, Tennis, the lobby):
//   PHONE  a phone-sized touch screen (the same test as boot.js): games may load their lighter "-m" model files
//   LOW    a cheap phone: Android or a Chromebook that reports 4 GB of memory or less (?mem=low / ?mem=high force it for tests)
//   slim   on a LOW phone every loaded GLB loses its extra surface pictures (normal, roughness/metal, AO: three of a model's four pictures)
//          before they reach the GPU, and scenery that is not a character gets its colour picture at 512 px
//   warm   wait until nothing is downloading, put EVERY texture of the scene on the GPU, build every shader in the background, then draw the
//          whole scene once with nothing hidden and nothing culled (the shadow shaders too), then a few normal frames; only then the game
//          fades in. On phones also for the quality governor's lowest level, so stepping down mid-game compiles nothing
//   warmMore  the same for things a game builds later (a podium), spread over idle moments
//   PERF   numbers for the tests (window.PERF)
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { getChoice } from '/sports/quality-ui.js?v=1';

const Q = new URLSearchParams(location.search), dm = navigator.deviceMemory || 0, ua = navigator.userAgent || '';
const DEV_LOW = Q.get('mem') === 'low' || (Q.get('mem') !== 'high' && /Android|CrOS/.test(ua) && dm > 0 && dm <= 4);   /* (a cheap device: Android or a Chromebook that reports 4 GB or less) */
const MOBILE = /Android|iPhone|iPad|iPod|CrOS/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
// ---------- the quality level: Auto (checked once per device) or the player's own choice ----------
// (2026-12-04, Prompt Queue: "automatic quality check at the start, plus a quality setting ... Auto (default), Low, Medium, High ... Whiteboard PCs
// and teacher screens are judged separately from phones. Remember the result on that device ... re-check after an update or if FPS keeps dropping")
// What a level sets (QL): pr = the most screen pixels per CSS pixel; gfx = look.js's level (2 soft shadows + blur, 1 shadows, 0 neither);
// dist = how far scenery is drawn (1 = as designed); fx = share of the particles; fps = the frame-rate cap; tex = which pictures a model loads
// (low: colour only, scenery 512 px; medium and high: full size, as KTX2 on phones and tablets).
const TABLE = { low: { pr: 1, gfx: 0, dist: 0.75, fx: 0.5, fps: 30 }, medium: { pr: 1.5, gfx: 1, dist: 0.9, fx: 0.75, fps: 60 }, high: { pr: 2, gfx: 2, dist: 1, fx: 1, fps: 60 } };
const QVER = 4 /* (= this file's ?v= number: bump both together, so every update of the performance code checks the device again; "re-check after an update") */, AKEY = 'fs-quality-auto';
function gpuName() { try { const gl = document.createElement('canvas').getContext('webgl'); if (!gl) return 'none'; const e = gl.getExtension('WEBGL_debug_renderer_info'), n = String((e && gl.getParameter(e.UNMASKED_RENDERER_WEBGL)) || gl.getParameter(gl.RENDERER) || '').toLowerCase(); const l = gl.getExtension('WEBGL_lose_context'); if (l) l.loseContext(); return n; } catch (e) { return ''; } }
function cpuMs() { let best = 1e9; for (let k = 0; k < 3; k++) { const t = performance.now(); let x = 0; for (let i = 0; i < 3e5; i++) x += Math.sqrt((i ^ (x & 255)) + 1); best = Math.min(best, performance.now() - t); } return best; }
// the device check: a few milliseconds, once; the answer is kept on the device until this file's check changes (QVER) or the game finds, twice in
// a row, that even the lowest steps of the level were too slow (then it is one level lower from the next start on)
function detect() {
  try { const c = JSON.parse(localStorage.getItem(AKEY) || 'null'); if (c && c.v === QVER && TABLE[c.l] && c.ua === ua.length) return { ...c, cached: true }; } catch (e) { /* check again */ }
  const gpu = gpuName(), cores = navigator.hardwareConcurrency || 4, cpu = cpuMs(), small = Math.min(screen.width, screen.height) < 600; let l = 2; const why = [];
  if (/swiftshader|llvmpipe|software|basic render|microsoft basic/.test(gpu) || gpu === 'none') { l = 0; why.push('no graphics chip'); }
  if (MOBILE) {   // phones, tablets, Chromebooks
    if (DEV_LOW) { l = 0; why.push('4 GB or less'); }
    else if (/mali-(4|t[678]|g31|g51|g52|g35)|adreno \(tm\) (3|4|50|51|53)|powervr (sgx|ge8|rogue ge)|videocore|vivante/.test(gpu)) { l = 0; why.push('entry graphics chip'); }
    else if ((dm && dm <= 6) || cores <= 6 || /mali-g(57|68|71|72|76)|adreno \(tm\) 6[0-3]/.test(gpu)) { l = Math.min(l, 1); why.push('mid device'); }
  } else {        // computers and whiteboards
    if (/intel.*(hd graphics|uhd graphics|gma|iris(?! xe))/.test(gpu)) { l = Math.min(l, 1); why.push('built-in graphics'); }
    if (cores <= 2 || (dm && dm <= 2)) { l = 0; why.push('2 cores or 2 GB'); } else if (cores <= 4 || (dm && dm <= 4)) { l = Math.min(l, 1); why.push('4 cores or 4 GB'); }
  }
  if (cpu > 30 && l > 0) { l--; why.push('slow processor'); }
  const r = { v: QVER, l: ['low', 'medium', 'high'][l], gpu: gpu.slice(0, 60), cpu: +cpu.toFixed(1), cores, mem: dm, small, why: why.join(', '), ua: ua.length, slow: 0 };
  try { localStorage.setItem(AKEY, JSON.stringify(r)); } catch (e) { /* asked again next time */ }
  return r;
}
export const QCHOICE = getChoice(), QAUTO = QCHOICE === 'auto' ? detect() : null, QLEVEL = QAUTO ? QAUTO.l : QCHOICE, QL = { ...TABLE[QLEVEL], level: QLEVEL, auto: !!QAUTO };
if (QAUTO && QAUTO.plain && QL.gfx > 0) QL.gfx = 0;   /* (last time this device ended without shadows and stayed there: start there) */
else if (QAUTO && QLEVEL === 'low' && !QAUTO.plain) QL.gfx = 1;   /* (Auto on a cheap device first tries with plain shadows; the governor takes them away if they cost too much, and that is remembered) */
// writes something new into the remembered check; two sessions that stayed slow at the level's lowest steps = one level lower from the next start
function noteAuto(o) { try { if (!QAUTO) return; Object.assign(QAUTO, o); if (QAUTO.slow >= 2) { QAUTO.l = QAUTO.l === 'high' ? 'medium' : 'low'; QAUTO.slow = 0; QAUTO.plain = false; QAUTO.why = (QAUTO.why ? QAUTO.why + ', ' : '') + 'kept dropping frames'; } const { cached, ...keep } = QAUTO; localStorage.setItem(AKEY, JSON.stringify(keep)); } catch (e) { /* not kept */ } }
// LOW: the Low level is on (by the check or by choice): the games use it for their smaller shadow map, perf.js for the lighter pictures
export const LOW = QLEVEL === 'low';
export const PHONE = Q.get('tex') !== 'full' && (Q.get('tex') === 'phone' || DEV_LOW || (Math.min(screen.width, screen.height, innerWidth || 1e4, innerHeight || 1e4) < 600 && navigator.maxTouchPoints > 0));
// the budget every game stays under on a LOW phone (measured 2026-12-03 with Mountain Bike/tools/measure.cjs on a throttled 2 GB Android profile:
// Ski Jump 39, Penalties 45, Mountain Bike 65, Tennis 67, Paddling 122, Snowboard 126): megabytes of textures and render targets on the GPU,
// megabytes of JavaScript heap. A new model or sport that goes over it gets lighter pictures first.
export const BUDGET = { texMB: 130, heapMB: 64 };

// ---------- what is still downloading ----------
let pending = 0;
{ const M = THREE.DefaultLoadingManager, is = M.itemStart.bind(M), ie = M.itemEnd.bind(M), er = M.itemError.bind(M);
  M.itemStart = (u) => { pending++; is(u); }; M.itemEnd = (u) => { pending = Math.max(0, pending - 1); ie(u); }; M.itemError = (u) => { er(u); }; }
// resolves when no model or picture has been on its way for a moment (or after the timeout: one hanging request must not lock the loading screen)
export function idle(timeout = 20000) {
  return new Promise((res) => { const t0 = performance.now(); let calm = 0;
    const tick = () => { calm = pending === 0 ? calm + 1 : 0; if (calm >= 3 || performance.now() - t0 > timeout) res(); else setTimeout(tick, 50); };
    if (kReady) kReady.then(tick, tick); else tick(); });   /* (a model asked for before the KTX2 loader arrived starts loading only then) */
}
// the next drawn frame, or 150 ms when the page cannot draw (a hidden tab)
const nextFrame = () => new Promise((r) => { const t = setTimeout(r, 150); requestAnimationFrame(() => { clearTimeout(t); r(); }); });

// ---------- a cheap phone: fewer and smaller pictures ----------
const EXTRA = ['normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'bumpMap', 'clearcoatNormalMap', 'clearcoatRoughnessMap', 'sheenRoughnessMap'];
const COLOUR = ['map', 'emissiveMap', 'alphaMap'];
// a picture bigger than max is drawn smaller, once, before its first upload
export function shrink(tex, max) {
  const im = tex && tex.image; if (!im || !im.width || !im.height || tex.isCompressedTexture || tex.isDataTexture || tex.isRenderTargetTexture || Math.max(im.width, im.height) <= max) return false;
  try { const k = max / Math.max(im.width, im.height), w = Math.max(1, Math.round(im.width * k)), h = Math.max(1, Math.round(im.height * k)), cv = document.createElement('canvas'); cv.width = w; cv.height = h;
    const cx = cv.getContext('2d'); cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high';
    /* (a model's picture is decoded already flipped the way the GPU wants it: copy the pixels as they are) */ cx.drawImage(im, 0, 0, w, h);
    tex.image = cv; tex.needsUpdate = true; if (im.close) { try { im.close(); } catch (e) { /* not a bitmap */ } } PERF.shrunk++; return true;
  } catch (e) { return false; }
}
function kill(t) { try { const im = t.image; t.dispose(); if (im && im.close) im.close(); } catch (e) { /* gone already */ } }
export function slim(root) {
  if (!LOW || !root || !root.traverse) return root; const mats = new Map(), dead = new Set();   /* (material → is it on a character?) */
  root.traverse((o) => { if (!o.material) return; for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m) mats.set(m, mats.get(m) || !!o.isSkinnedMesh); });
  for (const [m, hero] of mats) { let cut = false;
    for (const k of EXTRA) if (m[k] && m[k].isTexture) { dead.add(m[k]); if (k === 'metalnessMap') m.metalness = Math.min(m.metalness, 0.1); if (k === 'roughnessMap') m.roughness = Math.max(0.62, Math.min(m.roughness, 0.9)); m[k] = null; cut = true; PERF.dropped++; }
    if (cut) m.needsUpdate = true;
    if (!hero) for (const k of COLOUR) if (m[k] && m[k].isTexture) shrink(m[k], 512); }
  // a dropped picture may still be another material's colour picture: only free the ones nobody uses any more
  for (const m of mats.keys()) for (const k of COLOUR) if (m[k]) dead.delete(m[k]); for (const t of dead) kill(t);
  return root;
}
// ---------- KTX2: the models' pictures compressed on the GPU ----------
// (2026-12-04, Prompt Queue: "convert scenery/model textures to KTX2 (Basis Universal, with mipmaps) and load them with the KTX2 loader, falling
// back to the current WebP/PNG where a device can't use them. This cuts GPU memory a lot without lowering resolution")
// A picture from a JPEG/WebP sits on the GPU as 4 bytes a pixel; the same picture from a KTX2 file as 1 byte (half a byte without alpha on
// Android). Every model has a second file with its pictures as KTX2 (<name>-k.glb, and <name>-kp.glb where a picture is over 1024 px: the
// phone set), listed in /sports/ktx2-list.js, made by Foxino Sports/KTX2 textures/tools/ktxbuild.cjs. Who gets them:
//   cheap phones (LOW)         the low set (<name>-kl.glb): colour pictures only (the normal / roughness / AO pictures slim() would drop are not
//                              even downloaded), characters and boats at 1024 px, other scenery at 512 px
//   phones (PHONE)             the phone set: 1024 px at most, as the phone cap of boot.js did before, at a quarter of the memory or less
//   tablets, Chromebooks       the full-size set: full resolution at about the memory a phone used before
//   computers and whiteboards  the original files, as before (memory is not their limit, and the KTX2 files are bigger to download at full size)
// ?ktx=0 turns it off, ?ktx=l / ?ktx=p / ?ktx=k force a set (tests). Anything that goes wrong (no WebAssembly, a file missing, the transcoder failing)
// loads the original file instead. A compressed picture cannot be drawn onto a canvas: a model whose picture the code reads or repaints (Foxino's
// football model: his kit colours) is left out of the list by the build script.
function gpuFormats() {
  try { const cv = document.createElement('canvas'), gl = cv.getContext('webgl2') || cv.getContext('webgl'); if (!gl || typeof WebAssembly !== 'object' || typeof Worker !== 'function') return null; const has = (n) => !!gl.getExtension(n);
    const astc = has('WEBGL_compressed_texture_astc'), F = { astcSupported: astc, astcHDRSupported: false, etc1Supported: has('WEBGL_compressed_texture_etc1'), etc2Supported: has('WEBGL_compressed_texture_etc'), dxtSupported: has('WEBGL_compressed_texture_s3tc'), bptcSupported: has('EXT_texture_compression_bptc'), pvrtcSupported: has('WEBGL_compressed_texture_pvrtc') || has('WEBKIT_WEBGL_compressed_texture_pvrtc') };
    const lose = gl.getExtension('WEBGL_lose_context'); if (lose) lose.loseContext();
    return F.astcSupported || F.etc2Supported || F.bptcSupported || F.dxtSupported ? F : null;   /* (none of them: the transcoder would hand back plain RGBA: no gain, so the original files) */
  } catch (e) { return null; }
}
const kq = Q.get('cast') === '1' ? '0' : Q.get('ktx')   /* (the whiteboard broadcast reads the riders' pictures to colour its far riders: never compressed there) */, kForce = kq === 'l' || kq === 'p' || kq === 'k', KFMT = kq === '0' ? null : (kForce || MOBILE) ? gpuFormats() : null;
export const KTXSET = !KFMT ? '' : kForce ? kq : LOW ? 'l' : 'k';   /* (2026-12-04: Low = the low set; Medium and High = full-size pictures, also on phones: "keeping Tripo textures full size on Medium/High". The 1024 px phone set is no longer picked by itself; ?ktx=p still loads it) */
let K2 = null, KLIST = null, KBUILD = '';
const kReady = KTXSET ? Promise.all([import('/sports/lib/ktx2/KTX2Loader.js?v=1'), import('/sports/ktx2-list.js?v=1')]).then(([m, l]) => {
  const L = new m.KTX2Loader(); L.setTranscoderPath('/sports/lib/ktx2/'); L.workerConfig = KFMT; L.setWorkerLimit(2);
  // the same picture inside several models (the course kit's shared atlases and snow normals): one texture, uploaded once
  const parse0 = L.parse.bind(L), same = new Map();
  L.parse = (buffer, onLoad, onError) => { let k = ''; try { const u = new Uint8Array(buffer); let h = 2166136261 >>> 0; for (let i = 0; i < u.length; i += 61) h = Math.imul(h ^ u[i], 16777619) >>> 0; k = u.length + ':' + h; } catch (e) { /* no key: not shared */ }
    if (k && same.has(k)) { PERF.ktxShared++; same.get(k).then(onLoad, onError); return; } const pr = new Promise((res, rej) => parse0(buffer, res, rej)); if (k) same.set(k, pr); pr.then((t) => { PERF.ktx++; onLoad(t); }, (e) => { same.delete(k); if (onError) onError(e); }); };
  K2 = L; KLIST = l.KTX; KBUILD = l.KTX_BUILD; return true; }).catch((e) => { console.warn('perf.ktx2 off', e); return false; }) : null;
if (KTXSET) { const load0 = GLTFLoader.prototype.load;
  GLTFLoader.prototype.load = function (url, onLoad, onProgress, onError) { const me = this;
    kReady.then((ok) => { let alt = ''; try { if (ok && typeof url === 'string' && !me.path) { const u = new URL(url, location.href), v = u.origin === location.origin && KLIST[u.pathname]; const suf = !v ? '' : KTXSET === 'l' && (v & 4) ? '-kl' : KTXSET !== 'k' && (v & 2) ? '-kp' : (v & 1) ? '-k' : '';   /* (the set this device wants, else the next bigger one that exists) */ if (suf) alt = u.pathname.replace(/\.glb$/i, suf + '.glb') + '?k=' + KBUILD; } } catch (e) { alt = ''; }
      if (!alt) return load0.call(me, url, onLoad, onProgress, onError);
      const back = (e) => { PERF.ktxFail++; console.warn('perf.ktx2: the original instead of', alt, e && e.message); load0.call(me, url, onLoad, onProgress, onError); };
      load0.call(me, alt, (g) => { if (g && g.__kbad) back({ message: g.__kbad + ' picture(s) failed' }); else onLoad(g); }, onProgress, back); }); }; }   /* (2026-12-04: one picture of the model failing (the transcoder out of memory on a weak device) used to leave the model without it: now the whole original model loads instead) */
// every GLB, whoever loads it: the KTX2 loader for its pictures, and on a LOW phone the slimming
{ const parse = GLTFLoader.prototype.parse;
  GLTFLoader.prototype.parse = function (data, path, onLoad, onError) { let bad = 0;
    // this model's own door to the KTX2 loader: it counts the pictures that fail, so the loader above can fetch the original model instead
    if (K2 && (!this.ktx2Loader || this.ktx2Loader.__fs)) { const px = Object.create(K2); px.__fs = true; px.load = (u, ok, prog, err) => K2.load(u, ok, prog, (e) => { bad++; console.warn('perf.ktx2: a picture failed', e && e.message); if (err) err(e); }); this.ktx2Loader = px; }
    return parse.call(this, data, path, (g) => { if (bad) g.__kbad = bad; if (LOW) { try { for (const s of g.scenes && g.scenes.length ? g.scenes : [g.scene]) slim(s); } catch (e) { console.warn('perf.slim', e); } } onLoad(g); }, onError); }; }

// ---------- everything ready before the loading screen goes ----------
export function texturesOf(scene) {
  const set = new Set(), add = (t) => { if (t && t.isTexture && !t.isRenderTargetTexture && !t.isDepthTexture && (t.isDataTexture || t.isCompressedTexture || (t.image && (t.image.width || t.image.data)))) set.add(t); };
  add(scene.background); add(scene.environment);
  scene.traverse((o) => { if (!o.material) return; for (const m of Array.isArray(o.material) ? o.material : [o.material]) { if (!m) continue;
    for (const k in m) { const v = m[k]; if (v && v.isTexture) add(v); }
    if (m.uniforms) for (const u of Object.values(m.uniforms)) { const v = u && u.value; if (v && v.isTexture) add(v); } } });
  return set;
}
// one frame with nothing hidden and nothing culled: every material meets the real lights, fog, shadows and render target, so every shader the
// game can need is compiled now. draw = the game's own way of drawing a frame (its post pass included).
function drawAll(scene, draw) {
  const undo = []; scene.traverse((o) => { if (o.userData && o.userData.noWarm) return; if (!o.visible) { undo.push(o, 0); o.visible = true; } if (o.frustumCulled) { undo.push(o, 1); o.frustumCulled = false; } });
  try { draw(); } finally { for (let i = 0; i < undo.length; i += 2) { if (undo[i + 1]) undo[i].frustumCulled = true; else undo[i].visible = false; } }
}
// states: the ways the game can draw (each a function that sets one up, calls its argument, and puts things back): the normal one and, on phones,
// the quality governor's lowest level (plain screen, no shadows), which needs its own set of shaders. draw: the game's own way of drawing a frame.
export async function warm(renderer, scene, camera, { draw = null, states = null, frames = 3, timeout = 20000, text = null } = {}) {
  const t0 = performance.now(), T = () => Math.round(performance.now() - t0), say = (t) => { if (text) { try { text(t); } catch (e) { /* no label */ } } };
  const paint = draw || (() => renderer.render(scene, camera)), ways = states && states.length ? states : [(run) => run()];
  PERF.renderer = renderer; await idle(timeout); const tIdle = T();
  say('Warming up…'); await nextFrame();
  try { paint(); } catch (e) { /* the game's loop draws */ }   /* (one normal frame first: the game's shadow sweep has marked every mesh) */
  let n = 0; for (const t of texturesOf(scene)) { try { renderer.initTexture(t); n++; } catch (e) { /* this one uploads when first drawn */ } } const tTex = T();
  const p0 = renderer.info.programs ? renderer.info.programs.length : 0;
  // the shaders are built in the background (the loading screen keeps moving), once for every state. At most 12 s each; the label changes so
  // that boot.js's "nothing happens" watchdog sees life.
  for (const way of ways) { let done = false;
    try { way(() => { if (renderer.compileAsync) renderer.compileAsync(scene, camera).then(() => { done = true; }, () => { done = true; }); else { renderer.compile(scene, camera); done = true; } }); } catch (e) { done = true; console.warn('perf.compile', e); }
    for (let k = 1, t1 = performance.now(); !done && performance.now() - t1 < 12000; k++) { await new Promise((r) => setTimeout(r, 100)); if (k % 5 === 0) say('Warming up' + '.'.repeat(1 + ((k / 5) % 3))); } }
  const tComp = T();
  // then the whole scene once for real in every state, nothing hidden or culled: the shadow pass's shaders, the geometry on the GPU
  for (const way of ways) { try { way(() => drawAll(scene, paint)); } catch (e) { console.warn('perf.warm', e); } } const tDraw = T();
  for (let i = 0; i < frames; i++) await nextFrame();
  await idle(4000);   /* (a picture that only started loading when it was first drawn) */
  // the quick render test of the device check (2026-12-04, Michal through the Prompt Queue: "detect the device (RAM, GPU, screen, CPU speed, quick
  // render test)"): six real pictures of this game's start view at the chosen level, each one waited for until the graphics chip has finished it
  // (reading one pixel back). Once per game on a device, behind the loading screen. Slower than 45 ms a picture: this game starts one step lighter;
  // slower than 70 ms: counted like a session that stayed slow (two of those = one level lower from the next start).
  if (QAUTO) { const key = location.pathname.replace(/index\.html$/, '') + (Q.get('sport') || ''), rt = QAUTO.rt || {};
    if (rt[key] == null) { try { const gl = renderer.getContext(), px = new Uint8Array(4), ts = [];
      for (let i = 0; i < 6; i++) { const t = performance.now(); paint(); renderer.setRenderTarget(null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); ts.push(performance.now() - t); }
      ts.shift(); ts.sort((a, b) => a - b); const ms = +ts[2].toFixed(1); rt[key] = ms; PERF.renderTest = ms; noteAuto(ms > 70 ? { rt, slow: (QAUTO.slow || 0) + 1 } : { rt }); } catch (e) { /* no test: the governor watches the real frames */ } }
    if (rt[key] > 45) PERF.testSlow = rt[key]; }
  liveAt = performance.now() + 1500;
  PERF.warm = { textures: n, ms: T(), idleMs: tIdle, texMs: tTex - tIdle, compileMs: tComp - tTex, drawMs: tDraw - tComp, programs: renderer.info.programs ? renderer.info.programs.length : 0, programsBefore: p0 };
  return PERF.warm;
}
// the states of a game that draws through look.js's makePost (or the same rules: Penalties): its quality level as it is and, on a phone, level 0
// (no post pass, no shadows). G = the game's GFX object ({ level, t }), target = () => the picture the scene is drawn into at the current level.
export function postStates(renderer, G, target, tune = null) {   /* (tune(level): anything else the game changes with the level) */
  const at = (lvl) => (run) => { const l = G.level, sh = renderer.shadowMap.enabled, rt = renderer.getRenderTarget();
    G.level = lvl; G.t = 0; renderer.shadowMap.enabled = lvl > 0; if (tune) tune(lvl); try { renderer.setRenderTarget(lvl > 0 ? target() : null); run(); } finally { G.level = l; renderer.shadowMap.enabled = sh; renderer.setRenderTarget(rt); } };
  return PHONE && !G.forced && G.level > 0 ? [at(G.level), at(0)] : [at(G.level)];
}
// later in a game (a podium that is built while the last question is on): its textures and shaders, without waiting for it to be on screen.
// root = the new part; it is drawn once by itself into a 1-pixel corner, lit by the scene's lights.
export function warmMore(renderer, scene, camera, root = scene) {
  try { for (const t of texturesOf(root)) renderer.initTexture(t); renderer.compile(root, camera, scene); } catch (e) { /* drawn when it shows */ }
}

// ---------- a steady frame rate ----------
// (2026-12-04, Prompt Queue: "steady frame rate on every device ... if it drops, step down automatically and smoothly (render resolution first, then
// shadows, then effects), and step back up when there's headroom. One shared module for all games"; and Session 2's measurements the same night: the
// old governor in look.js lowered the resolution and the shadows within 5-45 s on every phone and never came back, although 50-70 % of the slow phone
// frames were limited by the processor, where a lower resolution does not help)
// makeGovernor: the game calls tick(frame ms, ms of its own work in that frame) once a frame. Every ~1.2 s it looks at the average:
//   too slow and the processor is the limit (the game's own work is most of the frame): the post pass's soft shadows and blur go, then the sun's
//     shadows and the post pass go altogether (one whole pass over the scene less); the resolution is left alone
//     (redrawing the shadow only every second frame was tried on paper and dropped: a fast rider's shadow would lag behind him on every other frame)
//   too slow and the graphics chip is the limit: the resolution goes down a quarter step at a time (to 1), then the same steps as above
//   fast with room to spare for 5 s: the last step is taken back; if that makes it slow again it is put back and the next try waits twice as long
// G = the game's quality object ({ level: 2 | 1 | 0, forced }, as in look.js's makePost); get/set = its pixel ratio.
export function makeGovernor({ renderer, G, get, set, cap = DPR_CAP, target = QL.fps < 60 ? 30 : 60 }) {
  if (!G.forced) G.level = QL.gfx;   /* (the level's look to start with) */
  if (!QL.auto) { const st0 = { steps: [], log: ['manual ' + QLEVEL] }; PERF.gov = st0; return { st: st0, tick() {} }; }   /* (a level the player chose is kept: no automatic steps) */
  const note = noteAuto;
  const want = 1000 / target, st = { n: 0, f: 0, j: 0, steps: [], calm: 0, wait: 5, since: 0, tried: 0, log: [] };
  const apply = (k, on) => { if (k === 'fx') G.level = on ? 1 : 2; else if (k === 'plain') G.level = on ? 0 : 1; else if (k === 'pr') set(on ? Math.max(1, get() - 0.25) : Math.min(cap, get() + 0.25)); };
  const next = (cpu) => { const free = !G.forced; if (!cpu && get() > 1.001) return 'pr'; if (free && G.level === 2) return 'fx'; if (free && G.level === 1) return 'plain'; if (get() > 1.001) return 'pr'; return ''; };
  PERF.gov = st;
  return { st,
    tick(frameMs, jsMs) {
      if (menuPace || performance.now() < liveAt) { st.n = 0; st.f = 0; st.j = 0; return; }   /* (a start screen is drawn at 30 pictures a second on purpose: that is not a slow device) */
      if (frameMs > 250 || document.hidden) return;   /* (a pause, a tab coming back: not a slow frame) */
      if (PERF.testSlow && !st.tested) { st.tested = true; const k = next(false); if (k) { apply(k, true); st.steps.push(k); st.log.push('-' + k + '(test)'); if (k === 'plain') note({ plain: true }); } }   /* (the loading screen's render test was slow: one step lighter from the first frame) */
      st.n++; st.f += frameMs; st.j += jsMs; if (st.f < 1200 || st.n < 12) return;
      const f = st.f / st.n, j = st.j / st.n; st.n = 0; st.f = 0; st.j = 0; st.since += 1.2;
      if (f > want * 1.25) { st.calm = 0; if (st.tried && st.since < 4) st.wait = Math.min(60, st.wait * 2);   /* (the step just taken back was too much: wait longer before the next try) */
        const k = next(j > f * 0.7); if (k) { apply(k, true); st.steps.push(k); st.since = 0; st.tried = 0; st.log.push('-' + k); if (k === 'plain') note({ plain: true }); } else if (!st.spent) { st.spent = true; note({ slow: (QAUTO.slow || 0) + 1 }); } }   /* (nothing left to take away and still slow: counted; twice in a row = one level lower from the next start) */
      else if (f < want * 1.12 && j < want * 0.5) { st.calm += 1.2; if (st.calm >= st.wait && st.steps.length) { const k = st.steps.pop(); apply(k, false); st.calm = 0; st.since = 0; st.tried = 1; st.log.push('+' + k); if (k === 'plain') note({ plain: false }); } }
      else st.calm = 0;
      if (st.log.length > 40) st.log.splice(0, 20); } };
}
export const DPR_CAP = QL.pr;
// at most 60 pictures a second (a 120 Hz screen would draw every sport twice as often for nothing: battery and heat), 30 on a start screen or
// while waiting, none while the tab is hidden. The game's frame function: requestAnimationFrame(frame); if (!pace(now, onMenu)) return;
let paced = 0, menuPace = false, liveAt = Infinity;   /* (liveAt: the governor starts judging 1.5 s after the warm-up: frames drawn while the game loads are slow for another reason) */
export function pace(now, slow = false) { menuPace = slow; if (document.hidden) return false; if (now - paced < (slow || QL.fps < 60 ? 33.3 : 16.6) - 2.5) return false; paced = now; return true; }
// three.js recomputes every object's matrix every frame, moved or not (a scene here has 1,300-3,000 objects, almost all of them standing still).
// An object whose position, rotation, scale and parent are what they were last frame now keeps its matrices; nothing else changes.
{ const P = THREE.Object3D.prototype;
  P.updateMatrix = function () { const c = this._pm, p = this.position, q = this.quaternion, s = this.scale;
    if (c !== undefined && c[0] === p.x && c[1] === p.y && c[2] === p.z && c[3] === q.x && c[4] === q.y && c[5] === q.z && c[6] === q.w && c[7] === s.x && c[8] === s.y && c[9] === s.z && this._pp === this.parent) return;
    this.matrix.compose(p, q, s); this.matrixWorldNeedsUpdate = true; const a = c || (this._pm = new Float64Array(10)); a[0] = p.x; a[1] = p.y; a[2] = p.z; a[3] = q.x; a[4] = q.y; a[5] = q.z; a[6] = q.w; a[7] = s.x; a[8] = s.y; a[9] = s.z; this._pp = this.parent; }; }
// something built late (a podium at the end of a game): its textures on the GPU and its shaders built in the background for every state, before it is shown
export async function prewarm(renderer, scene, camera, root, states = null) {
  try { for (const t of texturesOf(root)) renderer.initTexture(t); const ways = states && states.length ? states : [(run) => run()];
    for (const way of ways) { let done = false; way(() => { if (renderer.compileAsync) renderer.compileAsync(root, camera, scene).then(() => { done = true; }, () => { done = true; }); else { renderer.compile(root, camera, scene); done = true; } });
      for (let t1 = performance.now(); !done && performance.now() - t1 < 6000;) await new Promise((r) => setTimeout(r, 60)); } } catch (e) { console.warn('perf.prewarm', e); }
}

// ---------- numbers for the tests ----------
export const PERF = { LOW, PHONE, BUDGET, KTXSET, quality: { choice: QCHOICE, level: QLEVEL, auto: QAUTO, set: QL }, gov: null, ktx: 0, ktxShared: 0, ktxFail: 0, warm: null, renderer: null, dropped: 0, shrunk: 0,
  // the scene's pictures and an estimate of their GPU memory (width × height × 4 bytes, a third more with mipmaps)
  tex(scene) { let b = 0, n = 0; const big = []; for (const t of texturesOf(scene)) { const im = t.image; if (!im || !im.width) continue; n++; const x = t.isCompressedTexture ? (t.mipmaps || []).reduce((a, m) => a + (m.data ? m.data.byteLength : 0), 0) : im.width * im.height * 4 * (t.generateMipmaps ? 1.333 : 1); b += x; if (x > 3e6) big.push(`${im.width}x${im.height} ${t.name || ''}`); } return { n, mb: +(b / 1048576).toFixed(1), big }; } };
window.PERF = PERF;
