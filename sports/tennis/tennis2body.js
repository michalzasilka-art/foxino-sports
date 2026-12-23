// TENNIS 2 · Foxino's body (Coder 3, 23 Dec 2026). ONE SWITCH: BODY = 'new' is Blender A's (sports/models/fox2), 'old' is his football body in the tennis colours. ?fox=new and ?fox=old in the address try
// the other one without a change. If the new one doesn't load, he plays in the old one. Both have the same bones, so moves, racket and lenses don't know which one it is.
//   const fox = await loadBody({ kit: 'violet', low, far });   far = the one across the net: he gets the light body while he is small on the screen;   fox.root  fox.bones  fox.setKit('violet' | 'orange' | { shirt, trim, shorts, socks, boots })  fox.face(kind)
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadFoxino } from '/penalty/foxino-glb.js?v=3';
import { mend } from '/penalty/foxmoves.js?v=4';
import { toyMaterial } from '../toy/toykit.js?v=4';

export const BODY = 'new', NEW_BODY = '../models/fox2/fox2.js?v=1', SHADOW = '../models/fox2/shadow.js?v=1', FAR = '../models/fox2/far.js?v=1';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), sm = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
export const KITS = { violet: { shirt: '#ffffff', trim: '#8d3df0', shorts: '#ffffff', socks: '#ffffff', boots: '#a44cf2' }, orange: { shirt: '#ff8a2c', trim: '#ffffff', shorts: '#ffffff', socks: '#ffffff', boots: '#ff7d22' } };
const TALL = 1.3;   // (metres from the floor to the top of his head in the file, for both bodies)

export async function loadBody({ kit = 'violet', low = false, far = false } = {}) {
  const ask = new URLSearchParams(location.search).get('fox'), want = ask === 'new' || ask === 'old' ? ask : BODY; let fox = null;
  if (want === 'new') try { const m = await import(NEW_BODY); fox = await m.loadFoxino({ THREE, toyMaterial, low, sport: 'tennis' }); fox.isNew = true; if (!low) try { await (await import(SHADOW)).lightShadow({ THREE, fox }); if (far) await (await import(FAR)).farBody({ THREE, toyMaterial, fox }); } catch (e) { console.warn('no light bodies: he does it all himself', e); } } catch (e) { console.warn('the new body did not load, he plays in the old one', e); fox = null; }
  if (!fox) fox = await oldBody();
  const set = fox.setKit; fox.setKit = (k) => set.call(fox, fox.isNew ? k : KITS[k] || k); fox.tall = fox.tall || TALL; fox.setKit(kit); return fox;
}

// ---------- the old body
async function oldBody() {
  const fox = await loadFoxino(); smoothSkin(fox.root);
  fox.root.traverse((o) => { if (!o.isMesh) return; const a = o.material.map, t = new THREE.CanvasTexture(purple(a.image)); t.flipY = a.flipY; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapS = a.wrapS; t.wrapT = a.wrapT; o.material = toyMaterial('plastic', { map: t, own: true, kick: 0.5, cap: 0.07, rim: 0.2 }); o.castShadow = true; o.receiveShadow = false; noTailRest(fox, o, t.image); mend(o.geometry); });
  return fox;
}
// his magenta fur turned to the poster's purple (hue about 308 to 270); orange, cream, mouth and kit keep their colours (Coder 2's, the same as in Penalties: penalty/pk2fox.js)
const st = (a, b, v) => sm((v - a) / (b - a));
function purple(img) {
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0); const I = g.getImageData(0, 0, c.width, c.height), d = I.data;
  for (let i = 0; i < d.length; i += 4) { const r = d[i], gr = d[i + 1], b = d[i + 2], mx = Math.max(r, gr, b), mn = Math.min(r, gr, b), D = mx - mn; if (D < 36 || gr !== mn) continue;
    const h = mx === r ? 360 + 60 * (gr - b) / D : 240 + 60 * (r - gr) / D, w = st(276, 290, h) * (1 - st(328, 344, h)); if (w <= 0) continue; const H = 268 + (h - 308) * 0.35, V2 = Math.min(255, mx * 1.16), S = Math.min(1, D / mx * 0.98), lo = V2 * (1 - S), R = lo + (V2 - lo) * Math.max(0, (H - 240) / 60);
    d[i] = r + (R - r) * w; d[i + 1] = gr + (lo - gr) * w; d[i + 2] = b + (V2 - b) * w; }
  g.putImageData(I, 0, 0); return c;
}
// what is left of his old tail: thin purple points behind the shorts, taken out of the mesh (Coder 2's, the same as in Penalties). Before the kit is painted: on the white kit it would take pieces of the shorts too
function noTailRest(fox, m, img) {
  const g = m.geometry, P = g.attributes.position, U = g.attributes.uv, I = g.index.array, D = img.getContext('2d').getImageData(0, 0, img.width, img.height).data, v = new THREE.Vector3(), W = [], keep = []; fox.root.updateMatrixWorld(true); const s = fox.root.scale.x;
  for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); m.applyBoneTransform(i, v); v.applyMatrix4(m.matrixWorld).sub(fox.root.position).divideScalar(s); W.push([v.x, v.y, v.z]); }
  for (let t = 0; t < I.length; t += 3) { const a = [I[t], I[t + 1], I[t + 2]], q = [0, 1, 2].map((k) => (W[a[0]][k] + W[a[1]][k] + W[a[2]][k]) / 3), u = (U.getX(a[0]) + U.getX(a[1]) + U.getX(a[2])) / 3, w = (U.getY(a[0]) + U.getY(a[1]) + U.getY(a[2])) / 3, i = (Math.floor(w * img.height) * img.width + Math.floor(u * img.width)) * 4;
    if (Math.abs(q[0]) < 0.062 && q[1] > 0.455 && q[1] < 0.54 && q[2] < -0.085 && D[i + 2] > D[i] * 0.9) continue; keep.push(...a); }
  g.setIndex(keep); return I.length / 3 - keep.length / 3;
}
// his football body has few triangles: one smooth normal wherever two faces meet at less than 75 degrees. The shape is not touched
function smoothSkin(root) {
  root.traverse((o) => { if (!o.isMesh || !o.geometry.index || o.userData.smooth) return; o.userData.smooth = 1; const g = o.geometry, P = g.attributes.position, I = g.index.array, at = new Map(), own = new Map(), fn = [], a = V(), b = V(), c = V(), id = (i) => `${Math.round(P.getX(i) * 4000)},${Math.round(P.getY(i) * 4000)},${Math.round(P.getZ(i) * 4000)}`;
    for (let t = 0; t < I.length; t += 3) { a.fromBufferAttribute(P, I[t]); b.fromBufferAttribute(P, I[t + 1]).sub(a); c.fromBufferAttribute(P, I[t + 2]).sub(a); const f = b.clone().cross(c); fn.push(f); for (let k = 0; k < 3; k++) { const q = id(I[t + k]); if (!at.has(q)) at.set(q, []); at.get(q).push(f); if (!own.has(I[t + k])) own.set(I[t + k], V()); own.get(I[t + k]).add(f); } }
    const N = new Float32Array(P.count * 3); for (const [i, f0] of own) { f0.normalize(); const s = V(); for (const f of at.get(id(i))) { const l = f.length(); if (l > 0 && f.dot(f0) / l > 0.26) s.add(f); } if (s.lengthSq() === 0) s.copy(f0); s.normalize(); N.set([s.x, s.y, s.z], i * 3); } g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); });
}
