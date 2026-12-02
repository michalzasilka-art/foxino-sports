// burst.js — the right-answer burst on the screen for the FoxSports games (2026-12-01, Michal: "Make answering right like those confetti but
// instead confetti it will be snow dots, make it smoother and in tennis small tennis balls in paddling will be water drops in skiing it will be
// snowdots and in penalties keep confetti"). One canvas over the game at the screen's own resolution; every bit is a pre-drawn sprite (cheap to
// draw), moved by real time with soft air drag, so it eases out of the burst and settles instead of snapping.
// (2026-12-01, Michal: "After answering right make it a lot smaller shorter and after answering right the question and answers dissappear and only the particles stay") a small, quick puff
// now: a third of the bits, smaller, staying close to the word, gone in under a second.
//   burst(kind, x, y, { n, big })  kind: 'snow' (soft snow dots that float down), 'tennis' (small tennis balls that bounce), 'drops' (water
//   drops stretched along their flight), 'confetti' (paper bits). x, y: screen px (the tapped answer).
//   ambient(kind, host) — a gentle stream for a loading screen ('snow' falls, 'bubbles' rise, 'confetti' falls, 'sparkle' twinkles); returns stop().
const SPR = {};
function sprite(name) {
  if (SPR[name]) return SPR[name]; const S = 64, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), m = S / 2;
  if (name === 'snow') { const r = g.createRadialGradient(m, m, 0, m, m, m); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.42, 'rgba(255,255,255,.95)'); r.addColorStop(0.62, 'rgba(200,226,255,.6)'); r.addColorStop(0.82, 'rgba(120,165,240,.3)'); r.addColorStop(1, 'rgba(110,150,235,0)');   /* (a cool edge: still reads over white snow) */ g.fillStyle = r; g.fillRect(0, 0, S, S); }
  else if (name === 'spark') { const r = g.createRadialGradient(m, m, 0, m, m, 14); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(1, 'rgba(200,230,255,0)'); g.fillStyle = r; g.fillRect(0, 0, S, S); g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineCap = 'round';
    for (const [w, l, a0] of [[3.2, 30, 0], [2, 18, Math.PI / 4]]) { g.lineWidth = w; for (let k = 0; k < 2; k++) { const a = a0 + k * Math.PI / 2; g.beginPath(); g.moveTo(m - Math.cos(a) * l, m - Math.sin(a) * l); g.lineTo(m + Math.cos(a) * l, m + Math.sin(a) * l); g.stroke(); } } }
  else if (name === 'tennis') { const R = 28, r = g.createRadialGradient(m - 9, m - 10, 3, m, m, R); r.addColorStop(0, '#f6ff9a'); r.addColorStop(0.55, '#d8f03a'); r.addColorStop(1, '#93ae12'); g.fillStyle = r; g.beginPath(); g.arc(m, m, R, 0, 7); g.fill();
    g.save(); g.beginPath(); g.arc(m, m, R - 0.5, 0, 7); g.clip(); g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 3.4; g.beginPath(); g.arc(m - 30, m, 24, -1.1, 1.1); g.stroke(); g.beginPath(); g.arc(m + 30, m, 24, Math.PI - 1.1, Math.PI + 1.1); g.stroke(); g.restore();
    g.strokeStyle = 'rgba(80,100,0,.35)'; g.lineWidth = 1.5; g.beginPath(); g.arc(m, m, R - 0.8, 0, 7); g.stroke(); }
  else if (name === 'drop') { g.translate(m, m); const L = 26, W = 11; const p = new Path2D(); p.moveTo(L, 0); p.bezierCurveTo(L * 0.4, -W * 0.25, -L * 0.2, -W, -L * 0.55, -W * 0.9); p.arc(-L * 0.55, 0, W * 0.9, -Math.PI / 2, Math.PI / 2, true); p.bezierCurveTo(-L * 0.2, W, L * 0.4, W * 0.25, L, 0);
    const r = g.createLinearGradient(-L, -W, L * 0.3, W); r.addColorStop(0, 'rgba(225,250,255,.98)'); r.addColorStop(0.5, 'rgba(110,210,250,.9)'); r.addColorStop(1, 'rgba(30,140,215,.85)'); g.fillStyle = r; g.fill(p); g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 2.2; g.stroke(p);
    g.fillStyle = 'rgba(255,255,255,.95)'; g.beginPath(); g.ellipse(-L * 0.58, -W * 0.38, W * 0.32, W * 0.2, -0.4, 0, 7); g.fill(); }
  else if (name === 'bubble') { const r = g.createRadialGradient(m, m, 10, m, m, 28); r.addColorStop(0, 'rgba(255,255,255,.04)'); r.addColorStop(0.8, 'rgba(200,245,255,.28)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, S, S);
    g.strokeStyle = 'rgba(235,252,255,.75)'; g.lineWidth = 2; g.beginPath(); g.arc(m, m, 24, 0, 7); g.stroke(); g.fillStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.ellipse(m - 9, m - 10, 5, 3, -0.6, 0, 7); g.fill(); }
  return (SPR[name] = c);
}
const CONF = ['#ffcd1c', '#ff4f9a', '#8f52d9', '#3cc6ef', '#ff7d22', '#5bdc7a', '#ffffff'];
let cv = null, g = null, W = 0, H = 0, dpr = 1, bits = [], run = false, last = 0;
function fit() { dpr = Math.min(devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight; if (cv) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); } }
function canvas() {
  if (cv) return; cv = document.createElement('canvas'); cv.className = 'fs-burst'; cv.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:45'; document.body.appendChild(cv); g = cv.getContext('2d'); fit(); addEventListener('resize', fit);
}
const rnd = (a, b) => a + Math.random() * (b - a);
const ease = (t) => 1 - Math.pow(1 - Math.min(1, Math.max(0, t)), 3);
function spawn(kind, x, y, n, big) {
  const s = Math.max(0.7, Math.min(1.5, Math.min(W, H) / 560)) * (big ? 1.15 : 1);
  for (let i = 0; i < n; i++) {
    const a = rnd(0, Math.PI * 2), b = { kind, x, y, t: 0, r: rnd(0, 6.3), sway: rnd(0, 6.3) };
    if (kind === 'snow') { const v = (50 + 230 * Math.pow(Math.random(), 0.7)) * s;   /* (slow ones too: a soft cloud, not a ring) */ Object.assign(b, { vx: Math.cos(a) * v, vy: Math.sin(a) * v - 50 * s, drag: rnd(3.2, 4.2), gv: 90 * s, term: rnd(40, 80) * s, size: rnd(3, 7) * s, life: rnd(0.55, 0.8), spark: Math.random() < 0.12, sw: rnd(14, 30) * s, tw: rnd(4, 9) }); }
    else if (kind === 'tennis') { const aa = rnd(-Math.PI * 0.92, -Math.PI * 0.08), v = rnd(200, 400) * s; Object.assign(b, { vx: Math.cos(aa) * v, vy: Math.sin(aa) * v, drag: 1.2, gv: 1400 * s, term: 2000 * s, size: rnd(8, 12) * s, life: rnd(0.6, 0.8), vr: rnd(-9, 9), bounce: 2 }); }
    else if (kind === 'drops') { const aa = rnd(-Math.PI * 0.95, -Math.PI * 0.05), v = rnd(180, 380) * s; Object.assign(b, { vx: Math.cos(aa) * v, vy: Math.sin(aa) * v, drag: 1.6, gv: 1500 * s, term: 2400 * s, size: rnd(6, 11) * s, life: rnd(0.5, 0.7), mist: Math.random() < 0.2 }); }
    else { const v = rnd(300, 760) * s; Object.assign(b, { vx: Math.cos(a) * v, vy: Math.sin(a) * v, drag: 1.9, gv: 900 * s, term: 260 * s, w: rnd(8, 15) * s, h: rnd(4, 8) * s, c: CONF[(Math.random() * CONF.length) | 0], life: rnd(2.4, 3.6), vr: rnd(-7, 7), f: rnd(0, 6.3), vf: rnd(6, 14), sw: 40 * s }); }
    bits.push(b);
  }
}
function draw(b, a) {
  g.globalAlpha = a;
  if (b.kind === 'snow') { const tw = 1 + 0.12 * Math.sin(b.t * b.tw + b.r), z = b.size * tw * (0.55 + 0.45 * ease(b.t / 0.25)); g.drawImage(sprite(b.spark ? 'spark' : 'snow'), b.x - z, b.y - z, z * 2, z * 2); }
  else if (b.kind === 'tennis') { const z = b.size; g.save(); g.translate(b.x, b.y); g.rotate(b.r); g.drawImage(sprite('tennis'), -z, -z, z * 2, z * 2); g.restore(); }
  else if (b.kind === 'drops' || b.kind === 'bubble') { if (b.kind === 'bubble' || b.mist) { const z = b.kind === 'bubble' ? b.size : b.size * 0.4; g.drawImage(sprite(b.kind === 'bubble' ? 'bubble' : 'snow'), b.x - z, b.y - z, z * 2, z * 2); return; }
    const sp = Math.hypot(b.vx, b.vy), st = Math.min(2.2, 1 + sp / 900), z = b.size; g.save(); g.translate(b.x, b.y); g.rotate(Math.atan2(b.vy, b.vx)); g.drawImage(sprite('drop'), -z * st, -z, z * 2 * st, z * 2); g.restore(); }
  else { g.save(); g.translate(b.x, b.y); g.rotate(b.r); g.scale(1, Math.cos(b.f)); g.fillStyle = b.c; g.fillRect(-b.w / 2, -b.h / 2, b.w, b.h); g.restore(); }
}
function step(now) {
  const dt = Math.min(0.05, (now - last) / 1000 || 0.016); last = now;
  g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
  for (const b of bits) {
    b.t += dt; const k = Math.exp(-b.drag * dt); b.vx *= k; b.vy = b.vy * k + b.gv * dt; if (b.vy > b.term) b.vy += (b.term - b.vy) * Math.min(1, dt * 4);
    b.sway += dt * 2.4; const sx = b.sw ? Math.sin(b.sway) * b.sw * Math.min(1, b.t * 1.5) : 0;
    b.x += (b.vx + sx) * dt; b.y += b.vy * dt; if (b.vr) b.r += b.vr * dt; if (b.vf) b.f += b.vf * dt;
    if (b.kind === 'tennis' && b.y > H - b.size && b.vy > 0 && b.bounce < 2) { b.y = H - b.size; b.vy *= -0.55; b.vx *= 0.8; b.vr *= 0.7; b.bounce++; }
    if (b.kind === 'bubble' && b.y < -40) b.t = b.life;
    const fin = Math.min(1, b.t / 0.06), fout = Math.min(1, Math.max(0, (b.life - b.t) / (b.kind === 'confetti' ? 0.6 : 0.28))); const a = fin * fout * fout * (b.alpha ?? 1);
    if (a > 0.003) draw(b, a);
  }
  bits = bits.filter((b) => b.t < b.life && b.y < H + 80 && b.x > -120 && b.x < W + 120);
  g.globalAlpha = 1; if (bits.length || amb.size) requestAnimationFrame(step); else { run = false; g.clearRect(0, 0, W, H); }
  for (const A of amb) A.tick(dt);
}
const go = () => { if (!run) { run = true; last = performance.now(); requestAnimationFrame(step); } };
export function burst(kind = 'snow', x = innerWidth / 2, y = innerHeight * 0.45, o = {}) {
  canvas(); if (!W) fit(); const n = o.n || ({ snow: 22, tennis: 6, drops: 16, confetti: 90 })[kind] || 20; spawn(kind, x, y, Math.round(n * (o.big ? 1.15 : 1)), false); go();
}
// a gentle stream for the loading screens (drawn on their own canvas, under the loading card)
const amb = new Set();
const LEAF = ['#f2b52a', '#e8961c', '#ffd34a', '#d97a1c', '#9ccf5a'];
export function ambient(kind, host) {
  const c = document.createElement('canvas'); c.className = 'ld-amb'; c.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none'; host.prepend(c); const x = c.getContext('2d'); let w = 0, h = 0, r = 1, list = [], acc = 0, on = true, t0 = performance.now();
  const fitA = () => { r = Math.min(devicePixelRatio || 1, 2); w = host.clientWidth || innerWidth; h = host.clientHeight || innerHeight; c.width = Math.round(w * r); c.height = Math.round(h * r); }; fitA(); addEventListener('resize', fitA);
  const rate = kind === 'snow' ? 26 : kind === 'bubbles' ? 7 : kind === 'confetti' ? 12 : kind === 'leaves' ? 9 : 5, s = Math.max(0.7, Math.min(1.4, Math.min(innerWidth, innerHeight) / 560));
  const add = (pre) => { const b = { t: 0, sway: rnd(0, 6.3), r: rnd(0, 6.3) };
    if (kind === 'snow') Object.assign(b, { x: rnd(-20, w + 20), y: pre ? rnd(-20, h) : -20, vy: rnd(28, 70) * s, size: rnd(2, 7) * s, sw: rnd(10, 26) * s, a: rnd(0.45, 0.95), life: 99 });
    else if (kind === 'bubbles') Object.assign(b, { x: rnd(0, w), y: pre ? rnd(0, h + 20) : h + 30, vy: -rnd(30, 70) * s, size: rnd(6, 16) * s, sw: rnd(8, 18) * s, a: rnd(0.5, 0.9), life: 99 });
    else if (kind === 'leaves') Object.assign(b, { x: rnd(0, w), y: pre ? rnd(-20, h) : -20, vy: rnd(26, 54) * s, w2: rnd(10, 16) * s, h2: rnd(6, 9) * s, c: LEAF[(Math.random() * LEAF.length) | 0], sw: rnd(24, 46) * s, f: rnd(0, 6), vf: rnd(1.5, 3.5), vr: rnd(-1.4, 1.4), a: 0.92, life: 99 });   // (2026-12-02: Mountain Bike's golden birch leaves)
    else if (kind === 'confetti') Object.assign(b, { x: rnd(0, w), y: pre ? rnd(-20, h) : -20, vy: rnd(40, 80) * s, w2: rnd(7, 12) * s, h2: rnd(4, 6) * s, c: CONF[(Math.random() * CONF.length) | 0], sw: rnd(20, 40) * s, f: rnd(0, 6), vf: rnd(3, 7), vr: rnd(-2, 2), a: 0.9, life: 99 });
    else Object.assign(b, { x: rnd(0, w), y: rnd(0, h), vy: 0, size: rnd(5, 11) * s, sw: 0, a: 0, life: rnd(1.2, 2.2) });
    list.push(b); };
  for (let i = 0; i < rate * 3; i++) add(true);
  const A = { tick(dt) {
    if (!on) return; if (!host.isConnected) { stop(); return; } if (host.classList.contains('gone') || getComputedStyle(host).display === 'none') { on = false; setTimeout(stop, 700); return; }   // (the loading screen has faded: stop after its fade)
    acc += dt * rate; while (acc > 1) { acc--; add(false); } x.setTransform(r, 0, 0, r, 0, 0); x.clearRect(0, 0, w, h);
    for (const b of list) { b.t += dt; b.sway += dt * 1.6; b.y += b.vy * dt; const bx = b.x + Math.sin(b.sway) * (b.sw || 0);
      if (kind === 'leaves') { b.r += b.vr * dt; b.f += b.vf * dt; x.globalAlpha = b.a; x.save(); x.translate(bx, b.y); x.rotate(b.r); x.scale(1, 0.35 + 0.65 * Math.abs(Math.cos(b.f))); x.fillStyle = b.c; x.beginPath(); x.ellipse(0, 0, b.w2 / 2, b.h2 / 2, 0, 0, 7); x.fill(); x.strokeStyle = 'rgba(120,70,20,.5)'; x.lineWidth = 1; x.beginPath(); x.moveTo(-b.w2 / 2, 0); x.lineTo(b.w2 / 2, 0); x.stroke(); x.restore(); continue; }
      if (kind === 'confetti') { b.r += b.vr * dt; b.f += b.vf * dt; x.globalAlpha = b.a; x.save(); x.translate(bx, b.y); x.rotate(b.r); x.scale(1, Math.cos(b.f)); x.fillStyle = b.c; x.fillRect(-b.w2 / 2, -b.h2 / 2, b.w2, b.h2); x.restore(); continue; }
      const al = kind === 'sparkle' ? Math.sin(Math.PI * Math.min(1, b.t / b.life)) * 0.9 : b.a; x.globalAlpha = al; const z = b.size, sp = sprite(kind === 'bubbles' ? 'bubble' : kind === 'sparkle' ? 'spark' : 'snow'); x.drawImage(sp, bx - z, b.y - z, z * 2, z * 2); }
    list = list.filter((b) => b.t < b.life && b.y < h + 40 && b.y > -50); x.globalAlpha = 1; } };
  function stop() { on = false; amb.delete(A); removeEventListener('resize', fitA); c.remove(); }
  amb.add(A); canvas(); go(); return stop;
}
