// TINY TEAM 2 · pictures of moving things from a free lens, on the hand clock (Coder 4). ?split=1&level=alive&fast=1&hold=1
//   const S = await import('/tinyteam2/tests/aliveshots.js?' + Date.now());
//   await S.strip('cook.jpg', { from: [x, y, z], at: [x, y, z] | () => [x, y, z], fov: 30, n: 12, dt: 0.1, w: 200, h: 220, cols: 6, each: (i) => {}, lens: (cam, dt) => moves the lens itself, every small step })      to the picture receiver (POST http://127.0.0.1:5293/?name=…)
import * as THREE from '/penalty/lib/three.module.min.js';
export const send = async (c, name, q = 0.86) => { const b = await new Promise((r) => c.toBlob(r, 'image/jpeg', q)); return (await fetch(`http://127.0.0.1:5293/?name=${name}`, { method: 'POST', body: b })).text(); };
export const run = (s, d = 1 / 60) => { for (let t = 0; t < s - 1e-9; t += d) window.TT.tick(d); };
export async function strip(name, o) {
  const T = window.TT, R = T.E.renderer, A = T.G.data.alive, w = o.w || 220, h = o.h || 220, n = o.n || 12, cols = o.cols || 6, cam = new THREE.PerspectiveCamera(o.fov || 30, w / h, 0.1, 340), C = document.createElement('canvas'), g = C.getContext('2d'); C.width = cols * w; C.height = Math.ceil(n / cols) * h; cam.layers.enableAll();
  const get = (q) => (typeof q === 'function' ? q() : q), k = o.k || 1.5, S = R.getSize(new THREE.Vector2()), P = R.getPixelRatio();
  for (let i = 0; i < n; i++) { const look = () => { if (!o.lens) { cam.position.set(...get(o.from)); cam.lookAt(...get(o.at)); } }; look(); if (A) A.eye = cam; if (o.each) o.each(i); for (let t = 0; t < (o.dt || 0.1) - 1e-9; t += 1 / 60) { T.tick(1 / 60); if (o.lens) o.lens(cam, 1 / 60); } look(); R.setPixelRatio(1); R.setSize(w * k, h * k, false); R.setScissorTest(false); R.setViewport(0, 0, w * k, h * k); R.setRenderTarget(null); R.clear(); R.render(T.E.scene, cam); g.drawImage(R.domElement, 0, 0, w * k, h * k, (i % cols) * w, Math.floor(i / cols) * h, w, h); }
  if (A) A.eye = null; R.setPixelRatio(P); R.setSize(S.x, S.y, false); return name ? send(C, name) : C;
}
export async function shot(name, w = 1280) { const T = window.TT; T.step(1 / 60); const c = T.E.renderer.domElement, q = document.createElement('canvas'); q.width = w; q.height = Math.round(c.height * w / c.width); q.getContext('2d').drawImage(c, 0, 0, q.width, q.height); return name ? send(q, name) : q; }
// several of them on one page: sheet('all.jpg', [['words', canvas], …], width)      (strip and shot give their canvas when the name is null)
export async function sheet(name, parts, W = 1800) { const H = parts.map(([, c]) => Math.round(c.height * W / c.width) + 34), C = document.createElement('canvas'), g = C.getContext('2d'); C.width = W; C.height = H.reduce((a, b) => a + b, 0); g.fillStyle = '#fff'; g.fillRect(0, 0, W, C.height); let y = 0; parts.forEach(([t, c], i) => { g.fillStyle = '#222'; g.font = '600 20px sans-serif'; g.fillText(t, 10, y + 24); g.drawImage(c, 0, y + 34, W, H[i] - 34); y += H[i]; }); return send(C, name, 0.88); }
