// podium-kit.js — shared pieces for each sport's own 3D podium scene at the end of a game (2026-12-02, Prompt Queue podium cards: "a classic
// standing podium, 1st in the middle on the highest step, 2nd on the left, 3rd on the right, everyone else behind, place and name visible;
// full 3D, a short camera move, small celebrations, then it holds for reading"). Session 2 owns this file; other sessions add NEW exports at
// the end rather than changing these. Pure three.js (the site's r170), no game state:
//  · podiumSteps(): the 1-2-3 blocks with their painted numbers (and laurels on the 1st), planks or ice or grass by the sport
//  · Tags: HTML name tags pinned to 3D points (crisp on a phone at any distance), fading in, one per player
//  · board(), bunting(), post(): wooden name boards, flag strings, bollards with rope
//  · Confetti and Spray: instanced paper bits and water/snow drops, with bursts
//  · fitDistance(), CamPath: a camera move that ends with the podium framed on a 9:16 phone and on a 16:9 whiteboard
//  · rigMixamo() + poseMixamo(): cheer / clap / wave / stand for a Mixamo-rigged model (the arms aimed in world space, as in podium3d.js)
//  · FOX_POSES: the same four for the Foxino actor (penalty/foxino.js joint rotations)
import * as THREE from '/penalty/lib/three.module.min.js';
import { POSES } from '/penalty/foxino.js';

export const ord = (n) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th'}`;
export const FONT = "'Lilita One', 'Arial Black', sans-serif";
export async function fontsReady(ms = 1500) { try { if (document.fonts) await Promise.race([document.fonts.load(`80px ${FONT.split(',')[0]}`), new Promise((r) => setTimeout(r, ms))]); } catch (e) {} }
const hexCss = (c) => (typeof c === 'number' ? '#' + c.toString(16).padStart(6, '0') : c);

// ---------- canvases ----------
function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
function planks(g, w, h, base, n = 5, vertical = true) {   // painted boards: stripes a shade apart with dark seams and a few nail dots
  const C = new THREE.Color(hexCss(base)); for (let i = 0; i < n; i++) { const k = 0.93 + 0.1 * ((i * 37) % 7) / 7; g.fillStyle = '#' + C.clone().multiplyScalar(k).getHexString();
    if (vertical) g.fillRect(i * w / n, 0, w / n + 1, h); else g.fillRect(0, i * h / n, w, h / n + 1); }
  g.fillStyle = 'rgba(40,20,10,.22)'; for (let i = 1; i < n; i++) { if (vertical) g.fillRect(i * w / n - 2, 0, 4, h); else g.fillRect(0, i * h / n - 2, w, 4); }
}
function laurel(g, cx, cy, r, side, col) {   // a little laurel branch beside the number
  g.save(); g.fillStyle = col; g.strokeStyle = col; g.lineWidth = r * 0.07; g.beginPath(); g.arc(cx, cy, r, side < 0 ? Math.PI * 0.55 : Math.PI * 0.45, side < 0 ? Math.PI * 1.25 : -Math.PI * 0.25, side > 0); g.stroke();
  for (let i = 0; i < 6; i++) { const a = (side < 0 ? Math.PI * 0.62 : Math.PI * 0.38) + side * -i * 0.14 * Math.PI; const x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r;
    g.save(); g.translate(x, y); g.rotate(a + (side < 0 ? -0.6 : 0.6) + Math.PI / 2); g.beginPath(); g.ellipse(0, 0, r * 0.09, r * 0.2, 0, 0, Math.PI * 2); g.fill(); g.restore(); }
  g.restore();
}

// ---------- the podium ----------
// opts: colors (1st, 2nd, 3rd: the block paint), heights, w (block width), d (depth), look: 'planks' | 'ice' | 'plain', numCol (the numbers'
// colours), laurel (on the 1st), deco(g, W, H, i): draws more on a block front first (stripes, a logo). The blocks face +z. Returns { group, tops: [Vector3 x3] (where each place stands, 1st first), blocks }.
export function podiumSteps({ colors = [0x7b3fd1, 0x3f7fe0, 0xff8a2a], heights = [1.25, 0.9, 0.66], w = 1.6, d = 1.4, gap = 0.04, look = 'planks', numCol = ['#ffd23f', '#eef2fa', '#e7a15e'], laurelOn = true, deco = null, places = 3 } = {}) {   // (places: 2 = only the 1st and 2nd blocks, for a game of two)
  const group = new THREE.Group(), tops = [], blocks = []; const X = [0, -(w + gap), w + gap];
  for (let i = 0; i < Math.max(1, Math.min(3, places)); i++) {
    const h = heights[i], base = colors[i], css = hexCss(base);
    const side = canvasTex(256, 256, (g, W, H) => { if (look === 'ice') { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#f4fbff'); gr.addColorStop(1, css); g.fillStyle = gr; g.fillRect(0, 0, W, H); } else if (look === 'plain') { g.fillStyle = css; g.fillRect(0, 0, W, H); } else planks(g, W, H, base, 4); });
    const front = canvasTex(512, Math.max(256, Math.round(512 * h / w)), (g, W, H) => {
      if (look === 'ice') { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#f4fbff'); gr.addColorStop(1, css); g.fillStyle = gr; g.fillRect(0, 0, W, H); } else if (look === 'plain') { g.fillStyle = css; g.fillRect(0, 0, W, H); } else planks(g, W, H, base, 5);
      if (deco) deco(g, W, H, i);
      const fs = Math.min(W * 0.46, H * 0.62), cy = H * 0.52; g.font = `400 ${fs}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.lineWidth = fs * 0.12; g.strokeStyle = 'rgba(30,16,60,.55)'; g.lineJoin = 'round'; g.strokeText(String(i + 1), W / 2, cy + fs * 0.04);
      g.fillStyle = numCol[i]; g.fillText(String(i + 1), W / 2, cy); g.fillStyle = 'rgba(255,255,255,.35)'; g.fillText(String(i + 1), W / 2 - fs * 0.025, cy - fs * 0.03);
      if (i === 0 && laurelOn) { laurel(g, W / 2 - fs * 0.62, cy, fs * 0.42, -1, numCol[0]); laurel(g, W / 2 + fs * 0.62, cy, fs * 0.42, 1, numCol[0]); }
    });
    const topC = new THREE.Color(base).lerp(new THREE.Color(0xffffff), look === 'ice' ? 0.6 : 0.18);
    const mSide = new THREE.MeshStandardMaterial({ map: side, roughness: look === 'ice' ? 0.25 : 0.85, metalness: 0 }), mTop = new THREE.MeshStandardMaterial({ color: topC, roughness: look === 'ice' ? 0.2 : 0.8 });
    const mFront = new THREE.MeshStandardMaterial({ map: front, roughness: look === 'ice' ? 0.25 : 0.8 });
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [mSide, mSide, mTop, mSide, mFront, mSide]); b.position.set(X[i], h / 2, 0); b.castShadow = true; b.receiveShadow = true;
    const trim = new THREE.Mesh(new THREE.BoxGeometry(w + 0.06, 0.06, d + 0.06), new THREE.MeshStandardMaterial({ color: new THREE.Color(base).multiplyScalar(0.72), roughness: 0.7 })); trim.position.set(X[i], h - 0.03, 0); trim.castShadow = false;
    group.add(b, trim); blocks.push(b); tops.push(new THREE.Vector3(X[i], h, 0.05));
  }
  return { group, tops, blocks, w, d };
}

// ---------- props ----------
// a wooden name board on two short legs (text: one or two lines), facing +z
export function board({ lines = [], w = 1.2, h = 0.42, legs = 0.32, wood = 0xc98a4a, ink = '#4a2a14' } = {}) {
  const g = new THREE.Group(), tex = canvasTex(512, Math.round(512 * h / w), (c, W, H) => { planks(c, W, H, wood, 3, false); c.strokeStyle = 'rgba(70,35,10,.5)'; c.lineWidth = 10; c.strokeRect(5, 5, W - 10, H - 10);
    c.fillStyle = 'rgba(60,30,10,.55)'; for (const [x, y] of [[22, 22], [W - 22, 22], [22, H - 22], [W - 22, H - 22]]) { c.beginPath(); c.arc(x, y, 7, 0, 7); c.fill(); }
    const L = lines.filter(Boolean); if (!L.length) return; c.fillStyle = ink; c.textAlign = 'center'; c.textBaseline = 'middle';
    L.forEach((t, i) => { let fs = (L.length > 1 ? (i ? 0.26 : 0.34) : 0.46) * H; c.font = `400 ${fs}px ${FONT}`; while (c.measureText(t).width > W * 0.86 && fs > 10) { fs -= 2; c.font = `400 ${fs}px ${FONT}`; } c.fillText(t, W / 2, L.length > 1 ? H * (i ? 0.7 : 0.36) : H * 0.53); }); });
  const plate = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.06), [null, null, null, null, null, null].map((_, i) => new THREE.MeshStandardMaterial(i === 4 ? { map: tex, roughness: 0.85 } : { color: new THREE.Color(wood).multiplyScalar(0.8), roughness: 0.9 })));
  plate.position.y = legs + h / 2; plate.castShadow = true; g.add(plate);
  const legM = new THREE.MeshStandardMaterial({ color: new THREE.Color(wood).multiplyScalar(0.7), roughness: 0.9 });
  for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.07, legs + h * 0.6, 0.07), legM); l.position.set(s * w * 0.36, (legs + h * 0.6) / 2, -0.04); g.add(l); }
  return g;
}
// a string of little triangle flags along a sagging line from a to b (Vector3s), colours alternating
export function bunting(a, b, { colors = [0x7b3fd1, 0xffc23a], n = 12, sag = 0.25, size = 0.22 } = {}) {
  const g = new THREE.Group(), pts = []; for (let i = 0; i <= n; i++) { const t = i / n, p = a.clone().lerp(b, t); p.y -= sag * 4 * t * (1 - t); pts.push(p); }
  const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0xf3e6c8 })); g.add(line);
  const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.Float32BufferAttribute([-size / 2, 0, 0, size / 2, 0, 0, 0, -size * 1.25, 0], 3)); tri.computeVertexNormals();
  const dir = b.clone().sub(a).setY(0).normalize(), yaw = Math.atan2(dir.x, dir.z) - Math.PI / 2;
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(tri, new THREE.MeshStandardMaterial({ color: colors[i % colors.length], side: THREE.DoubleSide, roughness: 0.7 })); m.position.copy(pts[i]).lerp(pts[i + 1], 0.5); m.rotation.y = yaw; g.add(m); }
  return g;
}
// a round wooden bollard with a rope ring (the pontoon's corners)
export function post({ h = 0.9, r = 0.16, wood = 0x9a6a3a, rope = 0xe8d6a8 } = {}) {
  const g = new THREE.Group(), p = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.08, h, 8), new THREE.MeshStandardMaterial({ color: wood, roughness: 0.9, flatShading: true })); p.position.y = h / 2; p.castShadow = true;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(r * 1.08, r * 0.22, 5, 10), new THREE.MeshStandardMaterial({ color: rope, roughness: 1 })); ring.rotation.x = Math.PI / 2; ring.position.y = h * 0.7; g.add(p, ring); return g;
}

// ---------- confetti and spray ----------
export class Confetti {
  constructor({ n = 180, colors = [0xffd23f, 0xff5fa2, 0x36b5e0, 0x7b3fd1, 0x2fbf6a, 0xffffff], size = 0.11 } = {}) {
    this.n = n; this.p = new Float32Array(n * 3); this.v = new Float32Array(n * 3); this.r = new Float32Array(n * 3); this.w = new Float32Array(n * 3); this.life = new Float32Array(n); this.next = 0;
    this.mesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(size, size * 0.62), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, toneMapped: false }), n);
    const c = new THREE.Color(); for (let i = 0; i < n; i++) this.mesh.setColorAt(i, c.set(colors[i % colors.length])); this.mesh.frustumCulled = false; this.mesh.userData.noCast = true; this.mesh.count = n;
    this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(); this.s0 = new THREE.Vector3(0, 0, 0); this.s1 = new THREE.Vector3(1, 1, 1); this.v3 = new THREE.Vector3();
    for (let i = 0; i < n; i++) this.mesh.setMatrixAt(i, this.m.makeScale(0, 0, 0)); this.mesh.instanceMatrix.needsUpdate = true;
  }
  burst(at, count = 60, { up = 6, spread = 2.6 } = {}) { for (let k = 0; k < count; k++) { const i = this.next++ % this.n, j = i * 3, a = Math.random() * 6.283, s = Math.random() * spread;
    this.p[j] = at.x; this.p[j + 1] = at.y; this.p[j + 2] = at.z; this.v[j] = Math.cos(a) * s; this.v[j + 1] = up * (0.6 + Math.random() * 0.6); this.v[j + 2] = Math.sin(a) * s;
    for (let q = 0; q < 3; q++) { this.r[j + q] = Math.random() * 6.28; this.w[j + q] = (Math.random() - 0.5) * 12; } this.life[i] = 4 + Math.random() * 2; } }
  update(dt) { for (let i = 0; i < this.n; i++) { const j = i * 3; if (this.life[i] <= 0) continue; this.life[i] -= dt; const drag = Math.exp(-2.2 * dt);
    this.v[j] *= drag; this.v[j + 2] *= drag; this.v[j + 1] = Math.max(this.v[j + 1] - 9 * dt, -1.1); this.v[j] += Math.sin(this.life[i] * 5 + i) * 0.6 * dt;
    for (let q = 0; q < 3; q++) { this.p[j + q] += this.v[j + q] * dt; this.r[j + q] += this.w[j + q] * dt; }
    this.q.setFromEuler(this.e.set(this.r[j], this.r[j + 1], this.r[j + 2])); this.mesh.setMatrixAt(i, this.m.compose(this.v3.set(this.p[j], this.p[j + 1], this.p[j + 2]), this.q, this.life[i] > 0 ? this.s1 : this.s0)); }
    this.mesh.instanceMatrix.needsUpdate = true; }
}
// water (or snow) drops thrown up and falling back: soft round points
export class Spray {
  constructor({ n = 220, color = 0xe6f8ff, size = 0.16 } = {}) {
    this.n = n; this.next = 0; const g = new THREE.BufferGeometry(); this.pos = new Float32Array(n * 3); this.vel = new Float32Array(n * 3); this.life = new Float32Array(n);
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3)); const dot = canvasTex(64, 64, (c) => { const gr = c.createRadialGradient(32, 32, 2, 32, 32, 30); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.5, 'rgba(255,255,255,.75)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, 64, 64); });
    this.points = new THREE.Points(g, new THREE.PointsMaterial({ color, size, map: dot, transparent: true, depthWrite: false, sizeAttenuation: true, toneMapped: false }));
    this.points.frustumCulled = false; for (let i = 0; i < n; i++) this.pos[i * 3 + 1] = -999;
  }
  burst(at, count = 40, { up = 5, spread = 1.4 } = {}) { for (let k = 0; k < count; k++) { const i = this.next++ % this.n, j = i * 3, a = Math.random() * 6.283, s = Math.random() * spread;
    this.pos[j] = at.x + Math.cos(a) * 0.2; this.pos[j + 1] = at.y; this.pos[j + 2] = at.z + Math.sin(a) * 0.2; this.vel[j] = Math.cos(a) * s; this.vel[j + 1] = up * (0.55 + Math.random() * 0.6); this.vel[j + 2] = Math.sin(a) * s; this.life[i] = 1.6; } }
  update(dt) { for (let i = 0; i < this.n; i++) { const j = i * 3; if (this.life[i] <= 0) continue; this.life[i] -= dt; this.vel[j + 1] -= 9.8 * dt;
    for (let q = 0; q < 3; q++) this.pos[j + q] += this.vel[j + q] * dt; if (this.life[i] <= 0 || this.pos[j + 1] < -0.2) { this.life[i] = 0; this.pos[j + 1] = -999; } }
    this.points.geometry.attributes.position.needsUpdate = true; }
}

// ---------- name tags: HTML pinned to 3D points ----------
// One small card per player (place badge, name, the score line), positioned every frame over a 3D point (above the head), sized for the
// screen it is on; the 1st is the biggest, the players behind the podium the smallest. me: highlighted.
const TAG_CSS = `.pk-tags{position:fixed;inset:0;pointer-events:none;z-index:6}.pk-tag{position:absolute;left:0;top:0;transform:translate(-50%,-100%);display:flex;align-items:center;gap:.42em;padding:.28em .7em .28em .3em;border-radius:99px;background:rgba(255,255,255,.94);box-shadow:0 .25em .7em rgba(20,10,60,.28);white-space:nowrap;font:400 var(--fs,15px)/1.05 ${FONT};color:#2a1a5e;opacity:0;transition:opacity .45s}.pk-tag.on{opacity:1}.pk-tag b{display:grid;place-items:center;min-width:2.1em;height:2.1em;border-radius:99px;color:#fff;font-weight:400;font-size:.92em;letter-spacing:.02em;text-shadow:0 1px 0 rgba(0,0,0,.25)}.pk-tag span{display:flex;flex-direction:column}.pk-tag i{font-style:normal;font-size:.74em;opacity:.72;margin-top:.1em}.pk-tag.me{background:#fff7d6;box-shadow:0 0 0 .16em #ffc23a,0 .25em .7em rgba(20,10,60,.3)}body.pk-on #hud,body.pk-on #combo,body.pk-on #card,body.pk-on #banner,body.pk-on #labels,body.pk-on #bars{visibility:hidden!important}`;
export class Tags {
  constructor() { document.body.classList.add('pk-on'); this.list = []; this.el = document.createElement('div'); this.el.className = 'pk-tags'; if (!document.getElementById('pk-css')) { const s = document.createElement('style'); s.id = 'pk-css'; s.textContent = TAG_CSS; document.head.appendChild(s); } document.body.appendChild(this.el); this.v = new THREE.Vector3(); }
  add({ place, name, line = '', color = '#7b3fd1', me = false, at, scale = 1, side = place === 2 ? -1 : place === 3 ? 1 : 0 }) {
    const d = document.createElement('div'); d.className = 'pk-tag' + (me ? ' me' : ''); const pc = ['#e0a800', '#8b97ad', '#c7783a'][place - 1] || hexCss(color);
    d.innerHTML = `<b style="background:${pc}">${ord(place)}</b><span>${String(name).replace(/[&<>]/g, '')}${line ? `<i>${String(line).replace(/[&<>]/g, '')}</i>` : ''}</span>`; this.el.appendChild(d);
    const T = { d, at, scale, side }; this.list.push(T); return T;
  }
  show(on = true) { this.list.forEach((T, i) => setTimeout(() => T.d.classList.toggle('on', on), on ? i * 140 : 0)); }
  update(camera) { const W = innerWidth, H = innerHeight, base = Math.max(11, Math.min(19, Math.min(W, H) * 0.04));
    const placed = [];
    for (const T of this.list) { const p = this.v.copy(typeof T.at === 'function' ? T.at(this.v) : T.at.isObject3D ? T.at.getWorldPosition(this.v) : T.at).project(camera); /* (at: a point, an object, or a function giving the point) */ const vis = p.z < 1 && Math.abs(p.x) < 1.2 && Math.abs(p.y) < 1.2;
      T.d.style.display = vis ? '' : 'none'; if (!vis) continue; T.d.style.setProperty('--fs', (base * T.scale).toFixed(1) + 'px');
      if (!T.w || (this.n = (this.n || 0) + 1) % 30 === 0) { T.w = T.d.offsetWidth; T.h = T.d.offsetHeight; }
      let x = (p.x * 0.5 + 0.5) * W, y = (-p.y * 0.5 + 0.5) * H; x = Math.max(T.w / 2 + 6, Math.min(W - T.w / 2 - 6, x));
      // (a tag that would cover an earlier place's tag gives way: the 2nd's and 3rd's slide sideways, away from it, the ones behind the podium move
      // up above; the 1st's stays where it is)
      const side = T.side || 0, hit = (r) => Math.abs(x - r.x) < (T.w + r.w) / 2 + 4 && y > r.y - r.h - 3 && y - T.h < r.y + 3;
      for (let pass = 0; pass < 5; pass++) { const r = placed.find(hit); if (!r) break;
        if (side && pass < 3) { const nx = side < 0 ? r.x - (T.w + r.w) / 2 - 6 : r.x + (T.w + r.w) / 2 + 6; if (nx - T.w / 2 >= 4 && nx + T.w / 2 <= W - 4) { x = nx; continue; } }
        y = r.y - r.h - 4; }
      placed.push({ x, y, w: T.w, h: T.h }); T.d.style.left = x.toFixed(1) + 'px'; T.d.style.top = Math.max(T.h + 4, y).toFixed(1) + 'px'; } }
  remove() { this.el.remove(); this.list = []; document.body.classList.remove('pk-on'); }
}

// ---------- the camera ----------
// how far back a camera with this vertical fov must stand to see a box w wide and h high (aspect = width / height of the screen)
export function fitDistance(w, h, fov, aspect) { const vt = Math.tan(fov * Math.PI / 360), ht = vt * aspect; return Math.max(h / 2 / vt, w / 2 / ht); }
const ease = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
// a smooth move through points (Catmull-Rom) over dur seconds, the look point and fov eased from a to b; then it holds with a slow drift
export class CamPath {
  constructor({ points, look0, look1, fov0 = 58, fov1 = 50, dur = 2.8, drift = 0.25 }) { this.c = new THREE.CatmullRomCurve3(points, false, 'centripetal'); Object.assign(this, { look0, look1, fov0, fov1, dur, drift }); this.end = points[points.length - 1].clone(); }
  at(t) { const k = ease(t / this.dur), pos = t < this.dur ? this.c.getPoint(k) : this.end.clone(), hold = Math.max(0, t - this.dur);
    if (hold > 0) pos.x += Math.sin(hold * 0.35) * this.drift; return { pos, look: this.look0.clone().lerp(this.look1, k), fov: this.fov0 + (this.fov1 - this.fov0) * k }; }
}

// ---------- poses for Mixamo-rigged models ----------
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _q = new THREE.Quaternion(), _p = new THREE.Quaternion(), _w = new THREE.Quaternion(), _e = new THREE.Euler();
// a model (already a skinned clone) in a group that faces +z, feet at y = 0, scaled to height h (metres); its bones by Mixamo name, at rest
export function rigMixamo(o, h = 1.2, { faceY = 0 } = {}) {
  o.scale.setScalar(1); o.position.set(0, 0, 0); o.rotation.set(0, faceY, 0); o.updateMatrixWorld(true);
  const bones = {}; o.traverse((m) => { if (m.isMesh) { m.frustumCulled = false; m.castShadow = true; } if (m.isBone) { const k = m.name.replace(/^mixamorig[:_]?/i, ''); if (!bones[k]) bones[k] = m; } });
  const rest = {}, restP = {}; for (const [k, b] of Object.entries(bones)) { rest[k] = b.quaternion.clone(); restP[k] = b.position.clone(); }
  const bb = new THREE.Box3().setFromObject(o, true), sc = h / Math.max(1e-3, bb.max.y - bb.min.y), g = new THREE.Group(); o.scale.setScalar(sc); o.position.set(-(bb.min.x + bb.max.x) / 2 * sc, -bb.min.y * sc, -(bb.min.z + bb.max.z) / 2 * sc); g.add(o);
  return { g, o, bones, rest, restP, h, ph: Math.random() * 6, y0: 0 };
}
function aim(C, k, dir, amt = 1) { const b = C.bones[k]; if (!b || !b.children.length || !b.parent) return; C.g.updateMatrixWorld(true);
  b.getWorldPosition(_a); b.children[0].getWorldPosition(_b); const cur = _b.sub(_a).normalize(), t = dir.clone().applyQuaternion(C.g.getWorldQuaternion(_p)).normalize();
  b.getWorldQuaternion(_w); b.parent.getWorldQuaternion(_p).invert(); const want = _p.clone().multiply(_q.setFromUnitVectors(cur, t).multiply(_w)); b.quaternion.slerp(want, amt); }
const tw = (C, k, x, y, z) => { const b = C.bones[k]; if (b) b.quaternion.copy(C.rest[k]).multiply(_q.setFromEuler(_e.set(x, y, z))); };
// role: 'cheer' (both arms up, a little hop), 'clap', 'wave' (C.flip: the other hand), 'stand' (arms down, breathing); directions in the
// model's own frame: +z its front, +x its left hand side
export function poseMixamo(C, role, t) {
  for (const [k, b] of Object.entries(C.bones)) { b.quaternion.copy(C.rest[k]); b.position.copy(C.restP[k]); }
  const br = Math.sin(t * 2 + C.ph); tw(C, 'Spine', 0.02 * br, 0, 0); tw(C, 'Spine2', 0.015 * br, 0, 0); tw(C, 'Head', -0.03 * br, 0.14 * Math.sin(t * 0.6 + C.ph), 0.04 * Math.sin(t * 0.9 + C.ph));
  const V = (x, y, z) => new THREE.Vector3(x, y, z), L = C.flip ? -1 : 1;
  if (role === 'cheer') { const w = Math.sin(t * 5 + C.ph); aim(C, 'LeftArm', V(0.42 + 0.12 * w, 0.9, 0.12)); aim(C, 'RightArm', V(-0.42 + 0.12 * w, 0.9, 0.12)); aim(C, 'LeftForeArm', V(0.3 + 0.2 * w, 1, 0.1)); aim(C, 'RightForeArm', V(-0.3 + 0.2 * w, 1, 0.1));
    C.g.position.y = C.y0 + Math.max(0, Math.sin(t * 5 + C.ph)) * C.h * 0.07; }
  else if (role === 'clap') { const c = Math.max(0, Math.sin(t * 7 + C.ph)); aim(C, 'LeftArm', V(0.35, -0.55, 0.75)); aim(C, 'RightArm', V(-0.35, -0.55, 0.75)); aim(C, 'LeftForeArm', V(-0.35 - 0.35 * c, 0.35, 0.7)); aim(C, 'RightForeArm', V(0.35 + 0.35 * c, 0.35, 0.7)); C.g.position.y = C.y0; }
  else if (role === 'wave') { const w = Math.sin(t * 6 + C.ph); aim(C, L > 0 ? 'RightArm' : 'LeftArm', V(-0.55 * L, 0.85, 0.1)); aim(C, L > 0 ? 'RightForeArm' : 'LeftForeArm', V(-L * (0.25 + 0.35 * w), 1, 0.15));
    aim(C, L > 0 ? 'LeftArm' : 'RightArm', V(0.18 * L, -1, 0.05)); aim(C, L > 0 ? 'LeftForeArm' : 'RightForeArm', V(0.1 * L, -1, 0.15)); C.g.position.y = C.y0; }
  else { aim(C, 'LeftArm', V(0.2, -1, 0.04)); aim(C, 'RightArm', V(-0.2, -1, 0.04)); aim(C, 'LeftForeArm', V(0.1, -1, 0.18)); aim(C, 'RightForeArm', V(-0.1, -1, 0.18)); C.g.position.y = C.y0; }
}

// ---------- the same four for the Foxino actor: the game's own poses (penalty/foxino.js), so they look like his goal celebrations ----------
// (his arms go up sideways, about z: celebrate uses ±2.55); each returns a pose for actor.pose(P, k, dt)
export const FOX_POSES = {
  cheer: (t, ph = 0) => POSES.celebrate(t + ph),
  clap: (t, ph = 0) => { const p = POSES.stand(t + ph), c = Math.max(0, Math.sin((t + ph) * 7)); p.armL = [-1.15, 0, 0.5 - 0.32 * c]; p.armR = [-1.15, 0, -0.5 + 0.32 * c]; p.elbowL = [-0.8, 0, 0]; p.elbowR = [-0.8, 0, 0]; p.head = [-0.06, 0, 0]; return p; },
  wave: (t, ph = 0) => POSES.wave(t + ph),
  stand: (t, ph = 0) => POSES.stand(t + ph),
};

// a skinned model's copy with its own skeleton (the bones re-bound to the copy's own bones), so one loaded model can stand several times
export function cloneSkinned(src) {
  const c = src.clone(true), map = new Map(), par = (a, b) => { map.set(a, b); for (let i = 0; i < a.children.length; i++) par(a.children[i], b.children[i]); }; par(src, c);
  src.traverse((a) => { if (!a.isSkinnedMesh) return; const b = map.get(a), sk = a.skeleton.clone(); sk.bones = a.skeleton.bones.map((bn) => map.get(bn)); b.bind(sk, a.bindMatrix); }); return c;
}
// a plank deck (a floating pontoon, a stage): w × d, t thick, its top at y = 0
export function deck({ w = 8, d = 6, t = 0.32, wood = 0xc98a4a, n = 14 } = {}) {
  const tex = canvasTex(512, 512, (g, W, H) => planks(g, W, H, wood, n, true)), side = new THREE.MeshStandardMaterial({ color: new THREE.Color(wood).multiplyScalar(0.72), roughness: 0.9 });
  const top = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 }), m = new THREE.Mesh(new THREE.BoxGeometry(w, t, d), [side, side, top, side, side, side]); m.position.y = -t / 2; m.receiveShadow = true; return m;
}
