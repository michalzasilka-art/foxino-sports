// A film strip of one clip, with a ball if you like. No window, no token.
//   node rob_film.cjs <rob.glb> <out.png> <clip> t=0,0.1,0.2 | n=8  [yaw=0 pitch=8 dist=5 w=300 h=340 cols=8 face=focus lod=0 look=0,0.9,0 move=0.7,0.12,0.6 ball=L|R|LR from=0.4 at=x,y,z rocket=1]
//   move: the game slides him that far to his left between the two times; ball: in that hand / between both hands from "from" on, before that at "at"
const V = require('./rob_view.cjs');
const [, , file, out, clip, ...a] = process.argv, q = Object.fromEntries(a.map((s) => s.split('='))), num = (k, d) => (q[k] == null ? d : +q[k]), list = (k, d) => (q[k] ? q[k].split(',').map(Number) : d);
const M = new V.Model(file), L = M.length(clip), T = list('t', Array.from({ length: num('n', 8) }, (_, i) => (L * i) / (num('n', 8) - 1))), mv = list('move', [0, 0, 1]), W = num('w', 300), H = num('h', 340), C = num('cols', 8), SS = 2, g = 3, R = Math.ceil(T.length / C), TW = C * (W + g), TH = R * (H + g), O = new Float32Array(TW * TH * 3).fill(1);
const ease = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const sphere = (c, r = 0.2) => { const P = [], N = [], Cc = [], I = [], n = 20, m = 12; for (let i = 0; i <= m; i++) for (let j = 0; j <= n; j++) { const t = (Math.PI * i) / m, p = (2 * Math.PI * j) / n, v = [Math.sin(t) * Math.cos(p), Math.cos(t), Math.sin(t) * Math.sin(p)]; P.push(...v.map((x, e) => x * r + c[e])); N.push(...v); Cc.push(...((Math.floor(i / 3) + Math.floor(j / 4)) % 2 ? [0.9, 0.9, 0.95] : [0.9, 0.2, 0.05])); if (i && j) { const k = i * (n + 1) + j; I.push(k, k - n - 2, k - 1, k, k - n - 1, k - n - 2); } } return { P, N, C: Cc, I, kind: 0, node: 'ball' }; };
T.forEach((t, i) => {
  const x = mv[0] * ease(mv[1], mv[2], t), parts = M.pose({ clip, t, face: q.face || 'focus', lod: num('lod', 0), at: [x, 0, 0] });
  if (q.ball) { let c = list('at', null); if (t >= num('from', 0)) { c = [0, 0, 0]; for (const s of q.ball) { const m = M.where('Hand' + s), p = [0, -0.125, 0.255]; for (let e = 0; e < 3; e++) c[e] += (m[e] * p[0] + m[4 + e] * p[1] + m[8 + e] * p[2] + m[12 + e]) / q.ball.length; } c[0] += x; } if (c) parts.push(sphere(c)); }
  const p = V.picture(parts, { yaw: num('yaw', 0), pitch: num('pitch', 8), dist: num('dist', 5), look: list('look', [mv[0] / 2, 0.9, 0]), span: 2.2 }, W * SS, H * SS), ox = (i % C) * (W + g), oy = Math.floor(i / C) * (H + g);
  for (let y = 0; y < H; y++) for (let u = 0; u < W; u++) for (let c = 0; c < 3; c++) { let v = 0; for (let a = 0; a < SS; a++) for (let b = 0; b < SS; b++) v += p.o[((y * SS + a) * W * SS + u * SS + b) * 3 + c]; O[((oy + y) * TW + ox + u) * 3 + c] = v / 4; }
});
V.png(out, TW, TH, O); console.log(out.split('/').pop(), T.map((t) => t.toFixed(2)).join(' '));
