// PENALTY STAR, the new look: Foxino on the pitch (22 Dec 2026, C2). His shipped football body and his kit stay; his fur gets the deep purple of the poster
// (the texture was a pinkish magenta), and he wears the toy material, so sun and shade fall on him as on everything else.
// ONE SWITCH, in penalty/index.html: PK_BODY = 'old' is that body, 'new' is Blender A's (sports/models/fox2, same bones, same five kit colours). ?fox=new and ?fox=old in the address try the other one.
// (life = false: his ears and his curl are swung by toylife.js inside pk2body.js, which goes with the slow motion; only one of the two may do it)
import * as THREE from './lib/three.module.min.js';
import { loadFoxino } from './foxino-glb.js?v=3';
import { toyMaterial } from '/sports/toy/toykit.js?v=4';
import { FOX_H } from './pk2cam.js?v=1';
import { mend } from './foxmoves.js?v=5';
const sm = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
// magenta fur (hue about 308) turned to purple (about 270); orange, cream, the mouth and the kit keep their colours
// (1024 is enough: he is never larger than that in a picture. At the file's 2048 this canvas, its copy on the graphics card and the kit's five copies took four times as much)
function purple(img) {
  const c = document.createElement('canvas'), k = Math.min(1, 1024 / img.width); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k); const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(img, 0, 0, c.width, c.height); const I = g.getImageData(0, 0, c.width, c.height), d = I.data;
  for (let i = 0; i < d.length; i += 4) { const r = d[i], gr = d[i + 1], b = d[i + 2], mx = Math.max(r, gr, b), mn = Math.min(r, gr, b), D = mx - mn; if (D < 36 || gr !== mn) continue;
    let h = mx === r ? 360 + 60 * (gr - b) / D : 240 + 60 * (r - gr) / D; const w = sm(276, 290, h) * (1 - sm(328, 344, h)); if (w <= 0) continue; const H = 268 + (h - 308) * 0.35, V = Math.min(255, mx * 1.16), S = Math.min(1, D / mx * 0.98), lo = V * (1 - S), f = (H - 240) / 60, R = lo + (V - lo) * Math.max(0, f), B = V;
    d[i] = r + (R - r) * w; d[i + 1] = gr + (lo - gr) * w; d[i + 2] = b + (B - b) * w; }
  g.putImageData(I, 0, 0); return c;
}
// the last slivers of the tail that was taken off on 15 Nov 2026: small purple triangles standing out behind the belt; they leave the index, nothing else changes
function noTailRest(fox, m, img) {
  const g = m.geometry, P = g.attributes.position, U = g.attributes.uv, I = g.index.array, D = img.getContext('2d').getImageData(0, 0, img.width, img.height).data, v = new THREE.Vector3(), W = [], keep = []; fox.root.updateMatrixWorld(true); const s = fox.root.scale.x;
  for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); m.applyBoneTransform(i, v); v.applyMatrix4(m.matrixWorld).sub(fox.root.position).divideScalar(s); W.push([v.x, v.y, v.z]); }
  for (let t = 0; t < I.length; t += 3) { const a = [I[t], I[t + 1], I[t + 2]], q = [0, 1, 2].map((k) => (W[a[0]][k] + W[a[1]][k] + W[a[2]][k]) / 3), u = (U.getX(a[0]) + U.getX(a[1]) + U.getX(a[2])) / 3, w = (U.getY(a[0]) + U.getY(a[1]) + U.getY(a[2])) / 3, i = (Math.floor(w * img.height) * img.width + Math.floor(u * img.width)) * 4;
    if (Math.abs(q[0]) < 0.062 && q[1] > 0.455 && q[1] < 0.54 && q[2] < -0.085 && D[i + 2] > D[i] * 0.9) continue; keep.push(...a); }
  g.setIndex(keep); return I.length / 3 - keep.length / 3;
}
const NEW_BODY = '/sports/models/fox2/fox2.js?v=2', SHADOW = '/sports/models/fox2/shadow.js?v=2';
export async function makeFox(E) {
  if (window.PK_BODY === 'new') try { const [m, sh] = await Promise.all([import(NEW_BODY), E.low ? null : import(SHADOW).catch(() => null)]), n = await m.loadFoxino({ THREE, toyMaterial, low: E.low, sport: 'ball' }); if (sh) await sh.lightShadow({ THREE, fox: n }); n.root.scale.setScalar(FOX_H / n.tall); n.life = false; E.scene.add(n.root); return n; } catch (e) { console.warn('the new body did not load, he plays in the old one', e); }
  const fox = await loadFoxino(); fox.root.scale.setScalar(FOX_H / 1.3); E.scene.add(fox.root);
  fox.root.traverse((o) => { if (!o.isMesh) return; const a = o.material.map, t = new THREE.CanvasTexture(purple(a.image)); t.flipY = a.flipY; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapS = a.wrapS; t.wrapT = a.wrapT; o.material = toyMaterial('plastic', { map: t, own: true, kick: 0.5, cap: 0.07, rim: 0.2 }); o.castShadow = true; o.receiveShadow = false; fox.mesh = o; noTailRest(fox, o, t.image); mend(o.geometry); a.dispose(); if (a.image.close) a.image.close(); });   // (the file's own picture is not needed any more)
  return fox;
}
