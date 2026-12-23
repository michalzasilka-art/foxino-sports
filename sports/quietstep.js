// A quality step without a stop (23 Dec 2026, Coder 2).
// The governor's last step ('plain': no post pass, no shadows) needs its own set of shaders. On phones perf.js builds them behind the loading screen;
// on a PC they were built in the middle of the game, all in one frame: the picture stood still for 1 to 3 seconds, on exactly those PCs that are slow already.
// quietSteps() goes between the governor and the game's quality object: it gets everything ready in small pieces first, and the step comes after that.
//   const QS = quietSteps({ renderer, scene, camera, G: POSTFX.GFX }), GOV = makeGovernor({ renderer, G: QS, get, set });
//   every frame, right after the game has drawn: GOV.tick(...); QS.tick();
import { PERF, PHONE } from './perf.js?v=4';
const LAYER = 31;
export function quietSteps({ renderer, scene, camera, G }) {
  let want = G.level, live = false, state = PHONE ? 'ready' : '', t0 = 0, todo = [], progs = [], list = [], lights = [];
  // calls fn in the state of the plain picture and puts everything back
  const plain = (fn) => { const l = G.level, t = G.t, sh = renderer.shadowMap.enabled, rt = renderer.getRenderTarget();
    try { G.level = 0; G.t = 0; renderer.shadowMap.enabled = false; renderer.setRenderTarget(null); return fn(); } catch (e) { console.warn('quietSteps', e); } finally { G.level = l; G.t = t; renderer.shadowMap.enabled = sh; renderer.setRenderTarget(rt); } };
  const seen = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  // one object of every material, drawn into one pixel of the corner: the graphics driver finishes a shader only when it is first used
  const corner = (objs) => plain(() => { const cl = camera.layers.mask, auto = scene.matrixWorldAutoUpdate, clear = renderer.autoClear, fc = objs.map((o) => o.frustumCulled), tris = renderer.info.autoReset;
    try { for (const o of objs) { o.layers.enable(LAYER); o.frustumCulled = false; } for (const o of lights) o.layers.enable(LAYER); camera.layers.set(LAYER); scene.matrixWorldAutoUpdate = false; renderer.autoClear = false; renderer.info.autoReset = false; renderer.setScissorTest(true); renderer.setScissor(0, 0, 1, 1); renderer.render(scene, camera); }
    finally { objs.forEach((o, i) => { o.layers.disable(LAYER); o.frustumCulled = fc[i]; }); for (const o of lights) o.layers.disable(LAYER); camera.layers.mask = cl; scene.matrixWorldAutoUpdate = auto; renderer.autoClear = clear; renderer.info.autoReset = tris; renderer.setScissorTest(false); } });
  return { get forced() { return G.forced; }, get level() { return want; },   /* (the governor sees the step as done at once, so it does not ask twice) */
    set level(v) { want = v; if (v > 0 || state === 'ready' || G.level === 0 || !live) { G.level = v; return; }   /* (not live = the level a PC starts with, chosen behind the loading screen: nobody sees a stop there) */
      if (state || !renderer.compileAsync) { if (!state) G.level = v; return; } state = 'build'; t0 = performance.now(); { const mats = new Set(); list = []; lights = []; scene.traverse((o) => { if (o.isLight) lights.push(o); if (!o.material || !seen(o)) return; for (const m of Array.isArray(o.material) ? o.material : [o.material]) { const k = m.uuid + (o.isInstancedMesh ? 'i' : '') + (o.isSkinnedMesh ? 's' : ''); if (!mats.has(k)) { mats.add(k); list.push(o); break; } } }); todo = list.slice(); } },
    tick() { live = true; if (state !== 'build') return; const t = performance.now();
      if (todo.length) { const n0 = renderer.info.programs.length; plain(() => { while (todo.length && renderer.info.programs.length === n0 && performance.now() - t < 6) renderer.compile(todo.pop(), camera, scene); }); if (!todo.length) progs = renderer.info.programs.slice(); return; }   /* (one new shader a picture) */
      if (progs.some((p) => !p.isReady()) && t - t0 < 15000) return;
      while (progs.length && performance.now() - t < 4) { try { progs.pop().getUniforms(); } catch (e) { /* its first use does it */ } } if (progs.length) return;
      if (list.length) { corner(list.splice(0, 2)); return; }
      state = 'ready'; PERF.quiet = Math.round(performance.now() - t0); if (want === 0) G.level = 0; } };
}
