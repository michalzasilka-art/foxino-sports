// A quality step without a stop (23 Dec 2026, Coder 2).
// The governor's last step ('plain': no post pass, no shadows) needs its own set of shaders. On phones perf.js builds them behind the loading screen;
// on a PC they were built in the middle of the game, all in one frame: the picture stood still for 1 to 3 seconds, on exactly those PCs that are slow already.
// quietSteps() goes between the governor and the game's quality object: it gets everything ready in small pieces first, and the step comes after that.
//   const STEPS = quietSteps({ renderer, scene, camera, G: POSTFX.GFX }), GOV = makeGovernor({ renderer, G: STEPS, get, set });
//   every frame, right after the game has drawn: if (!STEPS.busy) GOV.tick(...); STEPS.tick();   (busy = pieces are being built: those frames are not judged, or the resolution would go down too)
import { PERF, PHONE } from './perf.js?v=4';
const LAYER = 31, MAX = 15000;   /* (a camera layer no game uses; the step never waits longer than 15 s) */
export function quietSteps({ renderer, scene, camera, G }) {
  let want = G.level, live = false, state = PHONE ? 'ready' : '', t0 = 0, last = 0, todo = [], progs = null, list = [], lights = [];
  // calls fn in the state of the plain picture and puts everything back
  const plain = (fn) => { const l = G.level, t = G.t, sh = renderer.shadowMap.enabled, rt = renderer.getRenderTarget();
    try { G.level = 0; G.t = 0; renderer.shadowMap.enabled = false; renderer.setRenderTarget(null); return fn(); } catch (e) { console.warn('quietSteps', e); } finally { G.level = l; G.t = t; renderer.shadowMap.enabled = sh; renderer.setRenderTarget(rt); } };
  const seen = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  // one object of every kind and material: what can be seen now, and what is hidden (its shader is built too)
  const collect = () => { const kinds = new Set(), hidden = []; list = []; lights = []; scene.traverse((o) => { if (o.isLight) lights.push(o); if (!o.material || o.userData.noWarm) return;
      const c = o.geometry && o.geometry.attributes && o.geometry.attributes.color, kind = (o.isInstancedMesh ? (o.instanceColor ? 'ic' : 'i') : '') + (o.isSkinnedMesh ? 's' : '') + (c ? c.itemSize : 0);
      for (const m of Array.isArray(o.material) ? o.material : [o.material]) { if (!m || kinds.has(m.uuid + kind)) continue; kinds.add(m.uuid + kind); (seen(o) ? list : hidden).push(o); break; } }); todo = hidden.concat(list); };
  // drawn into one pixel of the corner: the graphics driver finishes a shader only when it is first used
  const corner = (objs) => plain(() => { const cl = camera.layers.mask, auto = scene.matrixWorldAutoUpdate, clear = renderer.autoClear, info = renderer.info.autoReset, st = renderer.getScissorTest(), fc = objs.map((o) => o.frustumCulled);
    try { for (const o of objs) { o.layers.enable(LAYER); o.frustumCulled = false; } for (const o of lights) o.layers.enable(LAYER); camera.layers.set(LAYER); scene.matrixWorldAutoUpdate = false; renderer.autoClear = false; renderer.info.autoReset = false; renderer.setScissorTest(true); renderer.setScissor(0, 0, 1, 1); renderer.render(scene, camera); }
    finally { objs.forEach((o, i) => { o.layers.disable(LAYER); o.frustumCulled = fc[i]; }); for (const o of lights) o.layers.disable(LAYER); camera.layers.mask = cl; scene.matrixWorldAutoUpdate = auto; renderer.autoClear = clear; renderer.info.autoReset = info; renderer.setScissorTest(st); } });
  const done = () => { state = 'ready'; PERF.quiet = Math.round(performance.now() - t0); list = []; todo = []; progs = null; if (want === 0) G.level = 0; };
  const me = { get busy() { return state === 'build'; }, get forced() { return G.forced; }, get level() { return want; },   /* (the governor sees the step as done at once, so it does not ask twice) */
    set level(v) { want = v; if (v > 0 || state === 'ready' || G.level === 0 || !live || !renderer.compile) { G.level = v; return; }   /* (not live = the level a PC starts with, chosen behind the loading screen: nobody sees a stop there) */
      if (state) return; state = 'build'; t0 = performance.now(); progs = null; collect(); },
    tick() { live = true; const t = performance.now(), n = Math.min(6, Math.max(1, Math.round((t - last) / 33))); last = t; if (state !== 'build') return; if (t - t0 > MAX) { done(); return; }   /* (n = pieces in this frame: a PC that draws 10 pictures a second gets three at a time, so it does not take forever) */
      if (todo.length) { const p0 = renderer.info.programs.length; plain(() => { while (todo.length && renderer.info.programs.length < p0 + n && performance.now() - t < 6 * n) renderer.compile(todo.pop(), camera, scene); }); return; }
      if (!progs) progs = renderer.info.programs.slice(); if (progs.some((p) => !p.isReady())) return;
      while (progs.length && performance.now() - t < 4 * n) { try { progs.pop().getUniforms(); } catch (e) { /* its first use does it */ } } if (progs.length) return;
      if (list.length) { corner(list.splice(0, 2 * n)); return; }
      done(); } };
  PERF.steps = me;   /* (tests: PERF.steps.level = 0 is the governor's step) */
  return me;
}
