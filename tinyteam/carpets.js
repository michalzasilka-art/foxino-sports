// TINY TEAM · pictures drawn by code for the magical map (23 Dec 2026, Coder 3): the flying carpets, the old paper of the signs, the golden ring of light. No files, no letters in them.
//   carpetPic({ w, d, dark, mid, gold, pale, motif, seed })  -> canvas, 1024 wide     motif: sun drop star rail rose cog leaf moon
//   paperPic(w, h)  -> canvas, old paper with a thin double line                        ringPic(size)  -> canvas, white lines on black (for an additive ring)
//   ink(canvas, 'ink' | 'gold')                                                          a coloured drawing becomes sepia ink or gold leaf
const TAU = Math.PI * 2, hex = (c) => '#' + c.toString(16).padStart(6, '0');
const make = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s & 0xfffffff) / 0x10000000; };
const starPath = (g, x, y, n, R, r, a0 = 0) => { g.beginPath(); for (let i = 0; i < n * 2; i++) { const a = a0 - Math.PI / 2 + i * Math.PI / n, q = i % 2 ? r : R; g[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); };
const circle = (g, x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, TAU); };
const petal = (g, x, y, a, l, w, r0 = 0) => { g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.moveTo(0, -r0); g.bezierCurveTo(w, -r0 - l * 0.3, w * 0.8, -r0 - l * 0.72, 0, -r0 - l); g.bezierCurveTo(-w * 0.8, -r0 - l * 0.72, -w, -r0 - l * 0.3, 0, -r0); g.restore(); };

// the sign in the middle of a carpet, about 100 wide round 0, 0; drawn in lines
const MOTIF = {
  sun(g) { circle(g, 0, 0, 24); g.stroke(); for (let i = 0; i < 12; i++) { petal(g, 0, 0, i * TAU / 12, i % 2 ? 16 : 24, 5, 29); g.fill(); } circle(g, 0, 0, 13); g.fill(); },
  drop(g) { for (const [x, y, s] of [[0, 0, 1], [-27, 16, 0.5], [27, 16, 0.5]]) { g.beginPath(); g.moveTo(x, y - 36 * s); g.bezierCurveTo(x + 9 * s, y - 14 * s, x + 24 * s, y - 2 * s, x + 24 * s, y + 13 * s); g.arc(x, y + 13 * s, 24 * s, 0, Math.PI); g.bezierCurveTo(x - 24 * s, y - 2 * s, x - 9 * s, y - 14 * s, x, y - 36 * s); s === 1 ? g.stroke() : g.fill(); } for (let i = 0; i < 6; i++) { petal(g, 0, 12, i * TAU / 6, 15, 3.4); g.fill(); } },
  star(g) { starPath(g, 0, 0, 8, 44, 20); g.stroke(); starPath(g, 0, 0, 5, 24, 10); g.fill(); },
  rail(g) { circle(g, 0, 0, 40); g.stroke(); circle(g, 0, 0, 29); g.stroke(); for (let i = 0; i < 24; i++) { const a = i * TAU / 24; g.beginPath(); g.moveTo(Math.cos(a) * 26, Math.sin(a) * 26); g.lineTo(Math.cos(a) * 43, Math.sin(a) * 43); g.stroke(); } starPath(g, 0, 0, 5, 18, 8); g.fill(); },
  rose(g) { for (const [n, r, w, l] of [[8, 14, 12, 28], [6, 5, 9, 18]]) for (let i = 0; i < n; i++) { petal(g, 0, 0, i * TAU / n + r, l, w, r); g.stroke(); } circle(g, 0, 0, 6); g.fill(); },
  cog(g) { g.beginPath(); for (let i = 0; i < 40; i++) { const a = i * TAU / 40, r = i % 4 < 2 ? 42 : 33; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.stroke(); circle(g, 0, 0, 20); g.stroke(); starPath(g, 0, 0, 4, 15, 5); g.fill(); },
  leaf(g) { for (let i = 0; i < 8; i++) { petal(g, 0, 0, i * TAU / 8, 34, 9, 8); i % 2 ? g.fill() : g.stroke(); g.save(); g.rotate(i * TAU / 8); g.beginPath(); g.moveTo(0, -10); g.lineTo(0, -34); g.stroke(); g.restore(); } circle(g, 0, 0, 6); g.fill(); },
  moon(g) { g.beginPath(); g.arc(0, 0, 38, 0.9, TAU - 0.9); g.bezierCurveTo(2, -20, 2, 20, 38 * Math.cos(0.9), 38 * Math.sin(0.9)); g.closePath(); g.stroke(); starPath(g, 17, 0, 5, 14, 6); g.fill(); for (const [x, y, r] of [[-15, -18, 3], [-22, 6, 2.4], [-10, 20, 3]]) { circle(g, x, y, r); g.fill(); } },
};

export function carpetPic({ w = 34, d = 24, dark = 0x4a2010, mid = 0x8a4a1c, gold = 0xffcf7a, pale = 0xffe8bc, motif = 'sun', seed = 1 } = {}) {
  const W = 1024, k = W / w, H = Math.round(d * k), c = make(W, H), g = c.getContext('2d'), R = rng(seed * 7919 + 3), G = hex(gold), P = hex(pale), cx = W / 2, cy = H / 2; g.lineJoin = g.lineCap = 'round';
  { const q = g.createRadialGradient(cx, cy, 40, cx, cy, W * 0.6); q.addColorStop(0, hex(mid)); q.addColorStop(1, hex(dark)); g.fillStyle = q; g.fillRect(0, 0, W, H); }
  const box = (i, r, lw, col, a = 1) => { g.globalAlpha = a; g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); g.roundRect(i, i, W - 2 * i, H - 2 * i, r); g.stroke(); g.globalAlpha = 1; };
  // the border: a dark band between golden lines, in it flowers and dots by turns
  g.globalAlpha = 0.5; g.strokeStyle = '#12060c'; g.lineWidth = 62; g.beginPath(); g.roundRect(52, 52, W - 104, H - 104, 44); g.stroke(); g.globalAlpha = 1; box(13, 60, 5, G, 0.95); box(22, 54, 1.6, G, 0.7); box(84, 26, 3.4, G, 0.95); box(92, 22, 1.4, G, 0.6);
  const bloom = (x, y, s, i) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = G; g.strokeStyle = G; g.lineWidth = 1.8; if (i % 2) { g.globalAlpha = 0.9; for (let p = 0; p < 4; p++) { petal(g, 0, 0, p * TAU / 4 + TAU / 8, 13, 4.4, 3); g.fill(); } g.fillStyle = P; circle(g, 0, 0, 2.6); g.fill(); } else { g.globalAlpha = 0.85; g.rotate(Math.PI / 4); g.strokeRect(-9, -9, 18, 18); g.fillRect(-3.4, -3.4, 6.8, 6.8); } g.restore(); };
  { const nx = Math.round((W - 160) / 47), ny = Math.round((H - 160) / 47); let i = 0; for (let a = 0; a <= nx; a++, i++) for (const y of [53, H - 53]) bloom(80 + a * (W - 160) / nx, y, 1.15, a); for (let a = 1; a < ny; a++) for (const x of [53, W - 53]) bloom(x, 80 + a * (H - 160) / ny, 1.15, a + 1); }
  // fans in the corners
  for (const sx of [0, 1]) for (const sy of [0, 1]) { g.save(); g.translate(sx ? W - 96 : 96, sy ? H - 96 : 96); g.scale(sx ? -1 : 1, sy ? -1 : 1); g.fillStyle = 'rgba(18,6,12,.34)'; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 168, 0, Math.PI / 2); g.closePath(); g.fill(); g.strokeStyle = G; g.fillStyle = G; for (const [r, lw, a] of [[168, 3, 0.95], [158, 1.3, 0.6], [74, 2, 0.8]]) { g.globalAlpha = a; g.lineWidth = lw; g.beginPath(); g.arc(0, 0, r, 0, Math.PI / 2); g.stroke(); } g.lineWidth = 1.8; for (let i = 0; i < 6; i++) { g.globalAlpha = 0.85; petal(g, 0, 0, Math.PI / 2 + (i + 0.5) * Math.PI / 12, 66, 11, 82); g.stroke(); petal(g, 0, 0, Math.PI / 2 + (i + 0.5) * Math.PI / 12, 34, 4.5, 92); g.fill(); } g.globalAlpha = 0.9; for (let i = 0; i < 4; i++) { petal(g, 0, 0, Math.PI / 2 + (i + 0.5) * Math.PI / 8, 46, 9, 14); g.stroke(); } g.restore(); }
  // the medallion
  const M = Math.min(H * 0.36, 262); g.save(); g.translate(cx, cy); { const q = g.createRadialGradient(0, 0, 10, 0, 0, M); q.addColorStop(0, 'rgba(255,210,130,.16)'); q.addColorStop(0.75, 'rgba(18,6,12,.30)'); q.addColorStop(1, 'rgba(18,6,12,.42)'); g.fillStyle = q; } starPath(g, 0, 0, 16, M, M * 0.86); g.fill(); g.strokeStyle = g.fillStyle = G; g.lineWidth = 3.2; g.stroke();
  for (const [r, lw, a] of [[0.80, 1.4, 0.7], [0.765, 3, 0.95], [0.50, 1.4, 0.7], [0.47, 3, 0.95]]) { g.globalAlpha = a; g.lineWidth = lw; circle(g, 0, 0, M * r); g.stroke(); } g.lineWidth = 2;
  for (let i = 0; i < 16; i++) { g.globalAlpha = 0.9; petal(g, 0, 0, i * TAU / 16, M * 0.215, M * 0.052, M * 0.525); i % 2 ? g.stroke() : g.fill(); g.globalAlpha = 0.8; circle(g, Math.sin((i + 0.5) * TAU / 16) * M * 0.70, Math.cos((i + 0.5) * TAU / 16) * M * 0.70, 3.4); g.fill(); petal(g, 0, 0, (i + 0.5) * TAU / 16, M * 0.17, M * 0.03, M * 1.02); g.fill(); }
  g.globalAlpha = 1; g.strokeStyle = g.fillStyle = P; g.lineWidth = 2.6; g.scale(M * 0.0088, M * 0.0088); (MOTIF[motif] || MOTIF.sun)(g); g.restore();
  // small stars left and right of it, the same on both sides
  g.fillStyle = G; for (let i = 0; i < 26; i++) { const x = 300 * R() + 118, y = 118 + R() * (H - 236), s = 3 + R() * 6; if (Math.hypot(cx - x, cy - y) < M * 1.24 || (Math.min(x - 96, 1e9) < 176 && Math.min(y - 96, H - 96 - y) < 176 && Math.hypot(x - 96, Math.min(y - 96, H - 96 - y)) < 182)) continue; g.globalAlpha = 0.45 + R() * 0.4; for (const q of [x, W - x]) { starPath(g, q, y, 4, s * 1.7, s * 0.45); g.fill(); } }
  // threads: fine lines across, worn places
  g.globalAlpha = 0.055; g.fillStyle = '#000'; for (let y = 0; y < H; y += 3) g.fillRect(0, y, W, 1.2); for (let i = 0; i < 46; i++) { g.globalAlpha = 0.03 + R() * 0.05; g.fillStyle = R() < 0.5 ? '#ffdca8' : '#10040a'; g.beginPath(); g.ellipse(R() * W, R() * H, 30 + R() * 130, 14 + R() * 50, R() * 3, 0, TAU); g.fill(); } g.globalAlpha = 1; return c;
}

export function paperPic(w, h, seed = 5) {
  const c = make(w, h), g = c.getContext('2d'), R = rng(seed); const q = g.createRadialGradient(w / 2, h * 0.46, h * 0.1, w / 2, h / 2, w * 0.62); q.addColorStop(0, '#f8e6bd'); q.addColorStop(0.66, '#eccd94'); q.addColorStop(1, '#b98548'); g.fillStyle = q; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 60; i++) { g.globalAlpha = 0.03 + R() * 0.045; g.fillStyle = R() < 0.6 ? '#8a5a2a' : '#fff6dc'; g.beginPath(); g.ellipse(R() * w, R() * h, 6 + R() * w * 0.13, 4 + R() * h * 0.10, R() * 3, 0, TAU); g.fill(); } g.globalAlpha = 1; g.strokeStyle = '#7a4a22'; const m = h * 0.045; g.lineWidth = h * 0.011; g.globalAlpha = 0.75; g.strokeRect(m, m, w - 2 * m, h - 2 * m); g.lineWidth = h * 0.005; g.strokeRect(m * 1.55, m * 1.55, w - 3.1 * m, h - 3.1 * m);
  g.fillStyle = '#7a4a22'; for (const x of [m, w - m]) for (const y of [m, h - m]) { starPath(g, x, y, 4, h * 0.05, h * 0.016); g.fill(); } g.globalAlpha = 1; return c;
}

// the place where the van stops: thin circles, small stars and moons, all lines
export function ringPic(S = 512) {
  const c = make(S, S), g = c.getContext('2d'), r = S / 2; g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.translate(r, r); g.scale(r, r); g.strokeStyle = g.fillStyle = '#fff'; g.lineJoin = 'round';
  const soft = g.createRadialGradient(0, 0, 0.55, 0, 0, 1); soft.addColorStop(0, 'rgba(255,255,255,0)'); soft.addColorStop(0.62, 'rgba(255,255,255,.20)'); soft.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = soft; circle(g, 0, 0, 1); g.fill(); g.fillStyle = '#fff';
  for (const [q, w, a] of [[0.93, 0.016, 1], [0.895, 0.007, 0.7], [0.70, 0.007, 0.7], [0.67, 0.014, 0.95]]) { g.globalAlpha = a; g.lineWidth = w; circle(g, 0, 0, q); g.stroke(); }
  for (let i = 0; i < 12; i++) { const a = i * TAU / 12; g.save(); g.rotate(a); g.translate(0, -0.797); g.globalAlpha = 0.95; if (i % 3 === 0) { starPath(g, 0, 0, 5, 0.075, 0.032); g.fill(); } else if (i % 3 === 1) { g.beginPath(); g.arc(0, 0, 0.052, 0.8, TAU - 0.8); g.bezierCurveTo(0.004, -0.026, 0.004, 0.026, 0.052 * Math.cos(0.8), 0.052 * Math.sin(0.8)); g.fill(); } else { starPath(g, 0, 0, 4, 0.062, 0.016); g.fill(); } g.restore(); g.save(); g.rotate(a + TAU / 24); g.globalAlpha = 0.7; circle(g, 0, -0.797, 0.011); g.fill(); g.restore(); }
  g.globalAlpha = 0.55; for (let i = 0; i < 72; i++) { g.save(); g.rotate(i * TAU / 72); g.lineWidth = 0.006; g.beginPath(); g.moveTo(0, -0.67); g.lineTo(0, -0.67 + (i % 6 ? 0.02 : 0.05)); g.stroke(); g.restore(); } g.globalAlpha = 1; return c;
}

// a drawing in colours becomes sepia ink (on paper) or gold leaf (on dark glass); what is see-through stays see-through
export function ink(c, tone = 'ink') {
  const g = c.getContext('2d'), I = g.getImageData(0, 0, c.width, c.height), d = I.data, S = tone === 'gold' ? [[0, 92, 48, 26], [0.45, 214, 144, 62], [0.75, 255, 206, 122], [1, 255, 242, 208]] : [[0, 44, 22, 14], [0.4, 122, 70, 34], [0.75, 196, 138, 78], [1, 246, 226, 184]];
  for (let i = 0; i < d.length; i += 4) { if (!d[i + 3]) continue; const l = (d[i] * 0.34 + d[i + 1] * 0.5 + d[i + 2] * 0.16) / 255; let a = S[0], b = S[S.length - 1]; for (let k = 1; k < S.length; k++) if (l <= S[k][0]) { a = S[k - 1]; b = S[k]; break; } const t = b[0] > a[0] ? Math.min(1, Math.max(0, (l - a[0]) / (b[0] - a[0]))) : 0; for (let q = 0; q < 3; q++) d[i + q] = a[q + 1] + (b[q + 1] - a[q + 1]) * t; }
  g.putImageData(I, 0, 0); return c;
}
