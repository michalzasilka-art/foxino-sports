// TINY TEAM · the little scene behind the start screen (Coder 2, 23 Dec 2026): Foxino and Rob on their flying carpet, books, a big candle, a lantern, strings of light, the night behind them.
// Only to look at. The lens stands at z = -5 and looks to +z (its left is +x). The core opens the light (NIGHT.open) before and clears everything with the next level.
import * as THREE from '/penalty/lib/three.module.min.js';
import { material, floorMaterial, candle, lantern, string } from './look.js?v=4';
import { makeClay, topGeo } from './clay.js?v=4';
import { carpetPic } from './carpets.js?v=1';
import { part } from './parts.js?v=7';

export const AREA = { x: -16, z: -9, w: 32, d: 40 };
export function startScene(G) {
  const M = G.mag, C = makeClay(), F = makeClay({ thin: 0.6 });
  const fl = G.add(new THREE.Mesh(new THREE.PlaneGeometry(90, 34).rotateX(-Math.PI / 2), floorMaterial({ kind: 'boards', size: [2.2, 13], color: 0x9c5a30, color2: 0x6e3a24, line: 0x2a120c }))); fl.position.set(0, -0.06, 8); fl.receiveShadow = true; fl.userData.noCast = true;
  const t = new THREE.CanvasTexture(carpetPic({ w: 9.4, d: 6.4, dark: 0x3a1c3c, mid: 0x7a2c30, motif: 'star', seed: 3 })); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const rug = G.add(new THREE.Mesh(topGeo(9.4, 6.4, 0.5, 4), material('cloth', { map: t, own: true, keep: 0.25 }))); rug.position.set(0, 0, 0.9); rug.receiveShadow = true; rug.userData.noCast = rug.userData.own = true;
  // on Rob's side a pile of books with a lantern, on Foxino's side the candles
  const book = (x, y, z, yaw, w, d, h, color) => C.in({ x, y, z, yaw }, () => { C.box({ w, h, d, r: 0.06, color, k: 'cloth' }); C.box({ x: 0.06, y: h * 0.14, z: -0.05, w: w - 0.04, h: h * 0.72, d: d - 0.06, hard: 1, color: 0xe0c698, k: 'paper' }); for (const a of [-1, 1]) C.box({ x: a * (w / 2 - 0.12), y: -0.01, z: -d / 2 + 0.12, w: 0.27, h: h + 0.02, d: 0.27, hard: 1, color: 0xc08a40, k: 'brass' }); });
  book(-3.5, -0.05, 2.3, 0.3, 3, 2.2, 0.62, 0x4a2458); book(-3.4, 0.57, 2.2, -0.05, 2.6, 1.9, 0.5, 0x7a2430); book(-3.6, 1.07, 2.3, 0.5, 2.2, 1.6, 0.42, 0x1f5450); lantern(C, { x: -3.5, y: 1.49, z: 2.3, s: 0.52, MAG: M, r: 9, k: 1.1 });
  candle(C, { x: 3.3, z: 2.4, h: 2.5, w: 0.5, MAG: M, r: 9, k: 1.15 }); candle(C, { x: 4.5, z: 1.7, h: 1.3, w: 0.42, MAG: M, r: 7, k: 0.8, color: 0xe8b98a }); candle(C, { x: 2.5, z: 4.6, h: 1, w: 0.4, MAG: M, r: 6, k: 0.7 });
  // behind them: a kettle, a cup, jam; strings of light; the edge of the table and the night
  for (const [n, x, z, yaw, size, o] of [['kettle', 8.6, 13, 0.7, 0.5], ['jam', -8.4, 11, 0, 0.5], ['cup', -2.2, 15, 2.4, 0.5, { color: 'blue' }]]) { const m = part(n, { size, still: 1, lite: 1, ...o }); m.position.set(x, -0.05, z); m.rotation.y = yaw; G.add(G.shade(m, [])); }
  for (const x of [-11, 0.6, 11]) F.box({ x, y: -0.05, z: 17, w: 0.24, h: 5.6, d: 0.24, hard: 1, color: 0x5a3424, k: 'wood' }); string(F, [[-11, 5.4, 17], [0.6, 5.4, 17], [11, 5.4, 17]], { MAG: M, sag: 0.1, gap: 0.9, size: 1.1, colors: [0xffc46a, 0xff9a5a, 0xffd99a] }); candle(F, { x: 4, z: 14, h: 3, w: 0.7, MAG: M, r: 9, k: 1 });
  G.add(C.mesh({ name: 'start' })); G.add(F.mesh({ name: 'startFar', cast: false })); M.lamp({ x: 0, z: -1.2, r: 6, k: 1.1 }); M.flies(14, { x: 0, y: 0.4, z: 5, w: 14, h: 4, d: 9 }); M.dust(16, { x: 0, y: 0, z: 3, w: 10, h: 5, d: 8 });
}
