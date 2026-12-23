// the far peaks' material as a sum for pictures without a graphics card (look.cjs, ../look/pic.cjs); its numbers come from sports/snow/pd2land.js. raw = fjord-far.raw of far.py: two bytes a pixel, 2560 x 768
const fs = require('fs'), path = require('path');
module.exports = (THREE, raw) => {
  const F = new Function('return ' + fs.readFileSync(path.join(__dirname, '..', '..', '..', 'sports', 'snow', 'pd2land.js'), 'utf8').match(/const FAR = (\{.*\});/)[1])(), D = fs.readFileSync(raw), W = 2560, H = D.length / 2 / W, C = {}; for (const k in F.col) C[k] = new THREE.Color(F.col[k]);
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
  const tex = (u, v, n) => { const x = u * W - 0.5, y = v * H - 0.5, i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, at = (a, b) => D[(cl(b, 0, H - 1) * W + cl(a, 0, W - 1)) * 2 + n] / 255; return (at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - g) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * g; };
  const m = new THREE.MeshBasicMaterial({ vertexColors: true }); m.name = 'M_Far'; m.fog = false;
  m.userData.far = (R, G, B, A, x, y, z) => { const w = Math.round(R * 2), a = Math.atan2(x - F.mid[0], z - F.mid[2]) * 57.29578, u = Math.abs(a) < 90 ? (a + 66) * 0.00515152 : 0.68 + ((a < 0 ? a + 360 : a) - 114) * 0.00242424, v = (w + cl((y - F.strip[w][0]) / F.strip[w][1], 0.006, 0.994)) / 3, g = tex(u, v, 1), k = sm(0.35, 0.65, cl(tex(u, v, 0) * 2 - g)), l = sm(0.44, 0.58, g), q = 0.80 + 0.32 * cl(g / 0.42), h = cl(y / 380), e = module.exports.eye || [F.mid[0], 0, F.mid[2]], n = F.near[2] + (1 - F.near[2]) * sm(F.near[0], F.near[1], Math.hypot(x - e[0], z - e[2])), f = 1 - (1 - F.air[w] * n) * (1 - 0.95 * (1 - sm(F.haze[1], F.haze[0] * n, y - w * F.haze[2] * n)));
    return ['r', 'g', 'b'].map((n) => { const s = (C.snowS[n] * q * (1 - l) + C.snow[n] * l) * (1 - k) + (C.rockS[n] * q * (1 - l) + C.rock[n] * l) * k, t = C.low[n] + (C.high[n] - C.low[n]) * h; return s + (t - s) * f; }); };
  return m;
};
