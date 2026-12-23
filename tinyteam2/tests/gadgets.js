// TINY TEAM 2 · all gadgets in both hands, carried and used, in one picture (tests, Coder 5): test level, then   await (await import('/tinyteam2/tests/gadgets.js')).sheet(TT, 'w-gadget12')
import * as M from './moves.js';
export async function sheet(TT, name, { a = ['sun', 'scan', 'switch', 'net', 'goo', 'steerx'], b = ['frost', 'magnet', 'speed', 'bubble', 'fan', 'steery'], w = 215, h = 250, ang = 32, fov = 26, up = 0.85, act = null } = {}) {
  await M.ready(); const cv = document.createElement('canvas'), g = cv.getContext('2d'); cv.width = w * a.length; cv.height = h * 4; M.put(TT, { a: [-1.2, 0, 0], b: [1.2, 0, 0] });
  for (let i = 0; i < a.length; i++) { TT.FIG.a.gadget(a[i]); TT.FIG.b.gadget(b[i]); TT.FIG.a.aim = TT.FIG.b.aim = null; for (const use of [0, 1]) { for (const p of ['a', 'b']) TT.G.pose(p, use ? 'hold' : ''); for (let k = 0; k < (use ? 40 : 60); k++) TT.tick(1 / 60); if (act) act(use, i); await M.film(TT, { secs: 0, dt: 1, w, h, ang, dist: 4.4, fov, up, keep: 1, note: (q) => (q === 'a' ? a : b)[i] }); const c = M.PIC[M.PIC.length - 1][1]; g.drawImage(c, 0, 0, w, h, i * w, use * h, w, h); g.drawImage(c, 0, h, w, h, i * w, (2 + use) * h, w, h); } }
  for (const p of ['a', 'b']) TT.G.pose(p, ''); await M.save(cv, name); return [cv.width, cv.height, TT.S.err];
}
