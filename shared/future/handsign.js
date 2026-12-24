// FUTURE KIT · the small sign over the thing that the hands would take now (Coder 2, 24 Dec 2026)
//   import { makeHandSign } from '/shared/future/handsign.js?v=1';
//   const H = makeHandSign({ layer: 1 });  scene.add(H.o);        one for each player; layer 1 or 2 = seen only by the lens that has this layer on (0 = by all)
//   H.show(thing ? { x, y, z } : null);  H.update(dt, cam);       in every picture: y = the top of the thing. It pops up, breathes a little and keeps its size on the screen
// Turquoise = you can use it (USE of future.js), the hand is the one of the GRAB button. One small picture for all of them, drawn in code.
import * as THREE from '/penalty/lib/three.module.min.js';
import { USE } from './future.js?v=1';
const HAND = 'M7 12V7.5a1.6 1.6 0 0 1 3.2 0V11 5.6a1.6 1.6 0 0 1 3.2 0V11 6.7a1.6 1.6 0 0 1 3.2 0V12.5 9.2a1.5 1.5 0 0 1 3 0V15c0 4-2.6 6.5-6.4 6.5-3.3 0-5-1.5-6.6-4.4L4.6 13.6c-.9-1.7 1.3-2.9 2.4-1.6z';
let pic = null;
function picture() {
  if (pic) return pic; const c = document.createElement('canvas'), n = 128, g = c.getContext('2d'); c.width = c.height = n;
  const disc = (r, f) => { g.fillStyle = f; g.beginPath(); g.arc(64, 54, r, 0, 7); g.fill(); g.beginPath(); g.moveTo(64 - r * 0.42, 54 + r * 0.78); g.lineTo(64 + r * 0.42, 54 + r * 0.78); g.lineTo(64, 54 + r * 1.36); g.fill(); };
  disc(50, '#ffffff'); disc(43, '#' + USE.toString(16).padStart(6, '0')); g.save(); g.translate(64 - 34, 54 - 37); g.scale(2.8, 2.8); g.fillStyle = '#00333a'; g.fill(new Path2D(HAND)); g.restore();
  pic = new THREE.CanvasTexture(c); pic.colorSpace = THREE.SRGBColorSpace; pic.userData = { shared: true }; return pic;
}
export function makeHandSign({ layer = 0, size = 0.075 } = {}) {
  const o = new THREE.Sprite(new THREE.SpriteMaterial({ map: picture(), depthTest: false, depthWrite: false, fog: false, toneMapped: false, transparent: true })); o.name = 'hand-sign'; o.center.set(0.5, 0); o.renderOrder = 60; o.layers.set(layer); o.visible = false;
  let k = 0, want = null, t = 0; const at = new THREE.Vector3(), v = new THREE.Vector3();
  return { o, get on() { return k > 0.5; },
    show(p) { want = p; if (p && k <= 0) at.copy(p); },
    update(dt, cam) { t += dt; k = Math.min(1, Math.max(0, k + (want ? dt / 0.16 : -dt / 0.12))); o.visible = k > 0; if (!k) return; if (want) at.lerp(v.copy(want), 1 - Math.exp(-18 * dt));
      const d = v.copy(at).sub(cam.position).length(), s = Math.min(0.9, Math.max(0.3, d * size * Math.tan((cam.fov || 50) * Math.PI / 360) * 2)), e = 1 + 0.6 * Math.sin(Math.PI * k) * (want ? 0.4 : 0); o.scale.setScalar(s * k * e); o.position.copy(at).addScaledVector(v.set(0, 1, 0).applyQuaternion(cam.quaternion), 0.05 + 0.035 * Math.sin(t * 4.2)); } };
}
