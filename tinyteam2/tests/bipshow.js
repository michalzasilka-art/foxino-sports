// TINY TEAM 2 · looks at the Bips (tests, hand clock; ?split=1&level=test&fast=1&hold=1):   const S = await import('/tinyteam2/tests/bipshow.js?' + Date.now()); const B = await S.bips(TT); await S.acts(TT, B, ['wave', 'slip'], { name: 'w-bips' })
//   one row for every act, dt seconds apart, seen from in front of him, a little from above
import { save } from './moves.js';
const zero = new Promise((r) => r());
export async function bips(T, o = {}) { const { makeBips } = await import('/shared/future/bips.js?' + (o.v || 'v=1')); if (T.bips) { T.bips.root.removeFromParent(); } const B = makeBips({ scene: T.E.scene, W: T.W, low: T.E.low, cull: false, near: 99, many: 24, ...o }); T.bips = B; if (!T.bipT) { const t0 = T.tick; T.tick = (d = 1 / 60) => { t0(d); if (T.bips) T.bips.update(d, { t: T.G.T, people: [T.P.a, T.P.b], cams: T.view().map((v) => v.cam) }); }; T.bipT = 1; } return B; }
export async function acts(T, B, list, o = {}) {
  const W = o.w || 170, H = o.h || 170, cols = o.cols || 12, dt = o.dt || 0.15, n = o.n || cols, gl = T.E.renderer.domElement, c = document.createElement('canvas'), g = c.getContext('2d'); c.width = W * cols; c.height = H * list.length * Math.ceil(n / cols); let row = 0; const at0 = o.at || [-2.6, 0, -6];
  for (const e of list) {
    const q = typeof e === 'string' ? { act: e } : e; B.clear(); const b = q.fig ? B.figure({ size: q.fig, color: q.color ?? o.color ?? 0xb9bcc6 }).bip : B.add({ x: at0[0], y: at0[1], z: at0[2], yaw: o.yaw ?? 0, color: q.color ?? o.color ?? 0xb9bcc6, life: false }); if (q.fig) { b.root.position.set(...at0); b.root.rotation.y = o.yaw ?? 0; T.E.scene.add(b.root); } for (let i = 0; i < 30; i++) T.tick(1 / 60); const setup = q.setup ? q.setup(B, b, T) : null; if (!q.setup) b.do(q.act, q.q || {}); const DT = q.dt || dt;
    for (let i = 0; i < n; i++) {
      const v = T.view()[0], k = q.cam ? q.cam(b) : [b.x, b.y + 0.26, b.z], a = (q.ang ?? o.ang ?? 24) / 57.3 + (o.yaw ?? 0), d = q.dist || o.dist || 3.2; v.cam.position.set(k[0] + Math.sin(a) * d, k[1] + (q.high ?? o.high ?? 0.55), k[2] + Math.cos(a) * d); v.cam.fov = o.fov || 17; v.cam.near = 0.2; v.cam.updateProjectionMatrix(); v.cam.lookAt(...k); v.cam.updateMatrixWorld(true); T.E.draw();
      const X = v.rect.x * gl.width, Y = v.rect.y * gl.height, A = v.rect.w * gl.width, C = v.rect.h * gl.height, z = Math.max(W / A, H / C), x = (i % cols) * W, y = (row + Math.floor(i / cols)) * H; g.drawImage(gl, X + (A - W / z) / 2, Y + (C - H / z) / 2, W / z, H / z, x, y, W, H); g.font = '12px sans-serif'; g.lineWidth = 3; g.strokeStyle = '#000'; g.fillStyle = '#fff'; const s = i ? (i * DT).toFixed(2) : (q.name || q.act); g.strokeText(s, x + 5, y + 14); g.fillText(s, x + 5, y + 14); for (let t = 0; t < DT - 1e-6; t += 1 / 60) { if (q.each) q.each(b, i * DT + t, T); T.tick(1 / 60); } v.cam.fov = 1; await zero;
    } row += Math.ceil(n / cols);
  }
  if (o.name) await save(c, o.name); return [c.width, c.height, B.ms, B.shape, T.S.err];
}
