// FOXINO SPORTS: Foxino's fur in the deep purple of the posters (the same rule as in the new Penalties and Paddling). The textures of his older bodies are a pinkish magenta (hue about 308);
// it turns to 268. Cream, his eyes and his clothes keep their colours.   map = purpleMap(THREE, map)
const sst = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
export function purple(img) {
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0); const I = g.getImageData(0, 0, c.width, c.height), d = I.data;
  for (let i = 0; i < d.length; i += 4) { const r = d[i], gr = d[i + 1], b = d[i + 2], mx = Math.max(r, gr, b), mn = Math.min(r, gr, b), D = mx - mn; if (D < 36 || gr !== mn) continue; const h = mx === r ? 360 + 60 * (gr - b) / D : 240 + 60 * (r - gr) / D, w = sst(276, 290, h) * (1 - sst(328, 344, h)); if (w <= 0) continue; const H = 266 + (h - 308) * 0.3, V = Math.min(255, mx * 1.12), s = Math.min(1, D / mx), lo = V * (1 - s), R = lo + (V - lo) * Math.max(0, (H - 240) / 60); d[i] = r + (R - r) * w; d[i + 1] = gr + (lo - gr) * w; d[i + 2] = b + (V - b) * w; }
  // (the old fur's orange is a red one: hue 6 to 24 turns to 26, a little lighter; his mouth and nose stay)
  for (let i = 0; i < d.length; i += 4) { const r = d[i], gr = d[i + 1], b = d[i + 2]; if (r < 96 || r <= gr || gr < b) continue; const D = r - b; if (D < 0.55 * r) continue; const h = 60 * (gr - b) / D, w = sst(5, 11, h) * (1 - sst(24, 27, h)); if (w <= 0) continue; const V = Math.min(255, r * 1.08), G = b + (V - b) * 26 / 60; d[i] = r + (V - r) * w; d[i + 1] = gr + (G - gr) * w; }
  g.putImageData(I, 0, 0); return c;
}
export function purpleMap(THREE, a) { if (!a || !a.image) return a; const m = a.clone(); m.source = new THREE.Source(purple(a.image)); m.colorSpace = THREE.SRGBColorSpace; m.needsUpdate = true; return m; }   // (a clone keeps the packed files' own scale and place of the texture)
