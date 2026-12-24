// TINY TEAM · helpers for levels (Coder 1, 23 Dec 2026): the household things as solids, one mesh for all scenery, puffs, water, drops to collect, the station with a word and two pictures.
//   put(G, 'sponge', { x, y, z, yaw, size, color, solid, label, … })   a thing of parts.js in the picture, its solids turned the same way. Gives the group; group.bodies = its solids, group.userData = see parts.js
//   const B = batch(G); B.geo(geometry, color, { x, y, z, yaw, rx, rz, kind }); B.thing('cup', { x, y, z, yaw, size, color }); B.done()      scenery nobody touches: one mesh for each kind of material
//   const P = puffs(G, 120); P.add(x, y, z, vx, vy, vz, color, size, life, { grow, g, drag }); P.update(dt)                                      small clouds of light: flames, frost, sparks; { soft: 1 } = steam, dust (does not shine)
//   const W = water(G, { x, y, z, w, d, color, line }); W.update(dt)                                                                       a flat sheet of water with moving light on it
//   const D = drops(G, [[x, y, z], …], { points: 10, r: 0.75, size: 1, see: 32, onTake }); D.update(dt)                                                               golden drops, whoever touches one gets the points for both
//   const M = machines(G, { x, y, z, list: [['wheel', 'red'], …4], goal, done(first) }); M.update(dt); M.grab(who) in the level's grab()      one has the sentence "Turn the red wheel.", the other one stands at four machines
//   const S = station(G, { x, y, z, near, ask(seed), done(first) }); S.update(dt)                                                          one has the word, the other one two pictures over two buttons
import * as THREE from '/penalty/lib/three.module.min.js';
import { mergeGeometries } from '/penalty/lib/BufferGeometryUtils.js?v=2';
import { part, geoOf, matOf, hexOf } from './parts.js?v=8';
import { pic, rng, opposites, action } from './words.js?v=8';
import { WHO } from './ui.js?v=12';
import { LOOK, KIND } from './tones.js?v=4';
import { kindOf, LIGHT } from './look.js?v=5';
import { makeClay } from './clay.js?v=5';
import { carpetPic } from './carpets.js?v=1';
const TAU = Math.PI * 2, cl = (v, a, b) => (v < a ? a : v > b ? b : v), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); };
export const ease = sm, clamp = cl;
// while a side contest runs, stations and machines sleep: nobody presses one by mistake
const asleep = (G) => G._duels.some((d) => d.on);

export function put(G, name, o = {}) {
  const g = part(name, { ...o, shadow: o.cast ?? o.shadow }), y0 = o.y || 0, yaw = o.yaw || 0, c = Math.cos(yaw), s = Math.sin(yaw); g.position.set(o.x || 0, y0, o.z || 0); g.rotation.y = yaw; G.add(g); if (o.cast !== 'full') G.shade(g, o.cast === false ? [] : undefined); g.bodies = [];
  if (o.solid !== false) for (const q of g.userData.solids) { const p = { x: g.position.x + q.x * c + q.z * s, y: y0 + q.y, z: g.position.z - q.x * s + q.z * c, mesh: false, name: o.label === false ? undefined : o.label || g.userData.word, safe: o.safe, cam: o.cam }; g.bodies.push(q.t === 'cyl' ? G.cyl({ ...p, r: q.r, h: q.h }) : G.box({ ...p, w: q.w, h: q.h, d: q.d, yaw: yaw + (q.yaw || 0) })); }
  return g;
}

export function batch(G) {
  const L = {}, box = (o) => { const k = `${o.kind === 'glass' ? 'glass' : 'mixed'}|${o.far ? 'far' : Math.floor((o.z || 0) / LONG)}`; return (L[k] = L[k] || []); }, M = new THREE.Matrix4(), E = new THREE.Euler(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3();
  const plain = (g, kind = 'matt') => { for (const n of Object.keys(g.attributes)) if (!['position', 'normal', 'color', 'aK'].includes(n)) g.deleteAttribute(n); if (!g.index) g.setIndex(Array.from({ length: g.getAttribute('position').count }, (_, i) => i)); if (kind !== 'glass' && !g.getAttribute('aK')) g.setAttribute('aK', new THREE.BufferAttribute(new Float32Array(g.getAttribute('position').count).fill(kindOf(kind)), 1)); return g; };
  const mat = (o) => M.compose(P.set(o.x || 0, o.y || 0, o.z || 0), Q.setFromEuler(E.set(o.rx || 0, o.yaw || 0, o.rz || 0, 'YXZ')), S.setScalar(o.size || 1));
  const B = { geo(g, color, o = {}) { box(o).push(plain(G.paint(g, color), o.kind).applyMatrix4(mat(o))); return B; },
    thing(name, o = {}) { const m = mat(o).clone(); for (const { kind, geo } of geoOf(name, { lite: 1, ...o, still: true })) box({ kind, z: o.z, far: o.far }).push(plain(geo.clone(), kind).applyMatrix4(m)); return B; },
    done(o = {}) { return Object.entries(L).map(([k, l]) => { const kind = k.split('|')[0], g = l.length > 1 ? mergeGeometries(l, false) : l[0], m = new THREE.Mesh(g, matOf(kind)); m.castShadow = o.shadow === true; m.receiveShadow = true; if (!o.shadow) m.userData.noCast = true; if (kind === 'glass') m.renderOrder = 2; return G.add(m); }); } };
  return B;
}

// split screen draws everything twice, so what is far ahead or behind both is not drawn: call it at the end of build(), then sec.update() in every picture. The way must run along z
//   const sec = sections(G, { ahead: 55, behind: 16 });       (ahead may be a function of z) · small: (z) => up to which z the things narrower than 15 m are drawn (all that stands behind a closed door)       (keep = true on an object's userData: always drawn)
const LONG = 14;
export function sections(G, o = {}) {
  const L = new Map(), b = new THREE.Box3(), big = []; G.root.updateMatrixWorld(true);
  for (const m of G.root.children.slice()) { if (m.isInstancedMesh || m.userData.keep) continue; b.setFromObject(m); if (b.isEmpty() || b.max.z - b.min.z > 40) continue; const k = Math.floor((b.min.z + b.max.z) / 2 / LONG); let s = L.get(k); if (!s) { s = { g: new THREE.Group(), n: new THREE.Group(), a: 1e9, b: -1e9 }; L.set(k, s); G.root.add(s.g); s.g.add(s.n); } const wide = b.max.x - b.min.x > 15; (wide ? s.g : s.n).add(m); if (wide && m.isMesh && !m.castShadow) big.push([m, b.clone()]); s.a = Math.min(s.a, b.min.z); s.b = Math.max(s.b, b.max.z); }
  const S = { list: L, update() { const z = [G.P.a.pos.z, G.P.b.pos.z]; for (const s of L.values()) s.g.visible = z.some((q) => s.a < q + (typeof o.ahead === 'function' ? o.ahead(q) : o.ahead ?? 55) && s.b > q - (o.behind ?? 16)); if (o.small) for (const s of L.values()) s.n.visible = z.some((q) => s.a < o.small(q)); } }; S.update();
  // the wide pieces of the room (one mesh of 60 m has a ball round it that reaches behind the lens, so it was drawn in both halves, whatever the two looked at): their box is asked, for each lens anew
  const F = new THREE.Frustum(), PM = new THREE.Matrix4(), sc = G.root.parent; if (sc && big.length) sc.onBeforeRender = (_r, _s, cam) => { if (!big[0][0].parent?.parent?.parent) { sc.onBeforeRender = () => {}; return; } F.setFromProjectionMatrix(PM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); for (const [m, q] of big) m.visible = G.T < 0.5 || F.intersectsBox(q); };
  return S;
}
// many shapes in one mesh (each keeps the colour it was painted with, or all get this one)
export function oneMesh(G, list, color) { return mergeGeometries(list.map((g) => { if (color != null) G.paint(g, color); for (const n of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(n)) g.deleteAttribute(n); if (!g.index) g.setIndex(Array.from({ length: g.getAttribute('position').count }, (_, i) => i)); return g; }), false); }
// a small lantern (110 triangles; the one of look.js has 670), 2.3 high at s = 1. C = makeClay(), MAG = G.mag: it brings its light
export function lampion(C, o) {
  const s = o.s ?? 0.5, a = { x: o.x, y: o.y || 0, z: o.z, s }, B = LOOK.plate; C.in(a, () => { C.add(new THREE.CylinderGeometry(0.6, 0.72, 0.26, 6).translate(0, 0.13, 0), { color: B, k: 'brass' }); C.add(new THREE.CylinderGeometry(0.46, 0.46, 1.06, 6, 1, true).translate(0, 0.79, 0), { color: 0xffc070, grad: 0, k: 'lampglass' }); for (let i = 0; i < 3; i++) C.add(new THREE.CylinderGeometry(0.05, 0.05, 1.1, 3, 1, true).translate(Math.cos(i * 2.094) * 0.54, 0.8, Math.sin(i * 2.094) * 0.54), { color: B, k: 'brass' }); C.add(new THREE.CylinderGeometry(0.16, 0.74, 0.5, 6).translate(0, 1.56, 0), { color: B, k: 'brass' }); C.add(new THREE.TorusGeometry(0.2, 0.045, 3, 6).translate(0, 1.98, 0), { color: B, k: 'brass' }); });
  if (!o.MAG) return null; const g = o.MAG.glow({ x: o.x, y: a.y + 1.05 * s, z: o.z, size: 4.6 * s, color: 0xffb45c, k: 0.6 * (o.k ?? 1), pull: 1.7 * s }); return o.MAG.lamp({ x: o.x, z: o.z, r: o.r ?? 11, color: 0xffb45c, k: (o.k ?? 1) * 1.55, wake: o.wake, with: [g] });
}
// an old carpet with a golden pattern on the floor (two triangles). motif: sun drop star rail rose cog leaf moon (carpets.js)
export function rug(G, o) {
  const c = carpetPic({ w: o.w, d: o.d, dark: o.dark, mid: o.mid, motif: o.motif || 'star', seed: o.seed || 2 }), k = document.createElement('canvas'); k.width = 512; k.height = Math.round(512 * c.height / c.width); k.getContext('2d').drawImage(c, 0, 0, k.width, k.height); const t = new THREE.CanvasTexture(k); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const M = G.mat('cloth', { map: t, own: true, side: THREE.DoubleSide, alphaTest: 0.4 }), q = new THREE.PlaneGeometry(o.w, o.d).rotateX(-Math.PI / 2); return (o.at || [[o.x || 0, o.y || 0, o.z || 0]]).map(([x, y, z, yaw = 0, s = 1]) => { const m = new THREE.Mesh(q, M); m.position.set(x, y + 0.015, z); m.rotation.y = yaw; m.scale.setScalar(s); m.receiveShadow = true; m.userData.noCast = true; m.name = 'rug'; G.add(m); return m; });
}
// the windows of the house: the night outside, the moon, a wooden cross. list = [[x, y, z, yaw], …]; w, h = one window. Every one brings a soft violet light
export function windows(G, list, o = {}) {
  const w = o.w ?? 22, h = o.h ?? 33, v = document.createElement('canvas'); v.width = 128; v.height = 192; const n = v.getContext('2d'), k = n.createLinearGradient(0, 0, 0, 192), R = rng(3), wood = '#4a2e22'; k.addColorStop(0, '#1b2a66'); k.addColorStop(0.6, '#5a62b8'); k.addColorStop(1, '#a884c8'); n.fillStyle = wood; n.fillRect(0, 0, 128, 192); n.fillStyle = k; n.fillRect(8, 8, 112, 176); n.fillStyle = '#fff2d8'; for (let i = 0; i < 26; i++) { n.globalAlpha = 0.4 + 0.6 * R(); n.fillRect(10 + 106 * R(), 10 + 110 * R(), 1.6, 1.6); } n.globalAlpha = 1;
  const mo = n.createRadialGradient(86, 52, 6, 86, 52, 44); mo.addColorStop(0, '#fff6dc'); mo.addColorStop(0.3, '#ffeec0'); mo.addColorStop(0.34, 'rgba(200,190,255,.4)'); mo.addColorStop(1, 'rgba(160,150,255,0)'); n.fillStyle = mo; n.fillRect(8, 8, 112, 120); n.fillStyle = wood; n.fillRect(60, 0, 8, 192); n.fillRect(0, 88, 128, 8); const t = new THREE.CanvasTexture(v); t.colorSpace = THREE.SRGBColorSpace;
  const M = G.mat('glow', { map: t, own: true, keep: 1, self: 0.95 }), q = new THREE.PlaneGeometry(w, h); for (const [x, y, z, yaw] of list) { const m = G.add(new THREE.Mesh(q, M)); m.position.set(x, y, z); m.rotation.y = yaw; m.userData.noCast = m.userData.keep = true; if (G.mag) G.mag.glow({ x: x + Math.sin(yaw) * 2.5, y: y + 1, z: z + Math.cos(yaw) * 2.5, size: h * 1.55, color: 0x7f8cf0, k: 0.34, speed: 0.1 }); }
}
// a flat piece with round corners (foam round an island, a mat, a puddle), lies on y = 0
export function flat(w, d, r = 0.5, n = 3) { const s = new THREE.Shape(), x = w / 2, z = d / 2; r = Math.min(r, x, z); s.moveTo(-x + r, -z); s.lineTo(x - r, -z); s.absarc(x - r, -z + r, r, -Math.PI / 2, 0); s.lineTo(x, z - r); s.absarc(x - r, z - r, r, 0, Math.PI / 2); s.lineTo(-x + r, z); s.absarc(-x + r, z - r, r, Math.PI / 2, Math.PI); s.lineTo(-x, -z + r); s.absarc(-x + r, -z + r, r, Math.PI, Math.PI * 1.5); return new THREE.ShapeGeometry(s, n).rotateX(-Math.PI / 2); }

export function puffs(G, max = 110) {
  const q = new THREE.PlaneGeometry(1, 1), g = new THREE.InstancedBufferGeometry(), at = (n) => new THREE.InstancedBufferAttribute(new Float32Array(max * n), n).setUsage(THREE.DynamicDrawUsage), A = at(4), B = at(4), L = [], pool = [], c = new THREE.Color(); g.index = q.index; g.setAttribute('position', q.getAttribute('position')); g.setAttribute('aA', A); g.setAttribute('aB', B); g.instanceCount = 0;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { uRaw: LIGHT.uRaw }, vertexShader: PUFFV, fragmentShader: PUFFF, transparent: true, depthWrite: false, fog: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor })); m.frustumCulled = false; m.userData.noCast = m.userData.keep = true; m.renderOrder = 7; G.add(m);
  return { mesh: m, add(x, y, z, vx, vy, vz, color, s = 0.2, life = 0.5, o = {}) { if (L.length >= max) return; const b = pool.pop() || {}; Object.assign(b, { x, y, z, vx, vy, vz, color, s, life, t: 0, grow: o.grow ?? 1, g: o.g || 0, drag: o.drag || 0, to: o.to ?? null, soft: o.soft || 0, k: o.k ?? 1 }); L.push(b); },
    update(dt) { let n = 0; for (let i = L.length - 1; i >= 0; i--) { const b = L[i]; b.t += dt; if (b.t >= b.life) { L[i] = L[L.length - 1]; L.pop(); pool.push(b); } }
      for (const b of L) { b.vy -= b.g * dt; const k = Math.exp(-b.drag * dt); b.vx *= k; b.vy *= k; b.vz *= k; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; const u = b.t / b.life, s = b.s * (1 + (b.grow - 1) * u) * Math.min(1, b.t / 0.06) * (u > 0.6 ? 1 - 0.5 * Math.pow((u - 0.6) / 0.4, 1.5) : 1), a = b.k * Math.min(1, b.t / 0.08) * (1 - u * u); c.set(b.color); if (b.to != null) c.lerp(C2.set(b.to), u); A.setXYZW(n, b.x, b.y, b.z, s * (b.soft ? 3 : 3.4)); B.setXYZW(n, c.r, c.g, c.b, b.soft ? -0.42 * a : a); n++; }
      g.instanceCount = n; A.needsUpdate = B.needsUpdate = true; } };
}
const PUFFV = 'attribute vec4 aA, aB; varying vec2 vU; varying vec4 vC; void main() { vU = position.xy * 2.0; vC = aB; vec4 mv = viewMatrix * vec4(aA.xyz, 1.0); mv.xy += position.xy * aA.w; gl_Position = projectionMatrix * mv; }';
const PUFFF = `uniform float uRaw; varying vec2 vU; varying vec4 vC;
  void main() { float e = 1.0 - length(vU); if (e <= 0.0) discard; bool soft = vC.a < 0.0; float a = soft ? -vC.a * smoothstep(0.0, 0.8, e) : vC.a * e * e * (0.5 + 1.5 * e); vec3 c = soft ? vC.rgb : mix(vC.rgb, vec3(1.0, 0.92, 0.72) * max(vC.r, max(vC.g, vC.b)), 0.55 * e * e * e);
    gl_FragColor = vec4(c * a, soft ? a : 0.0);
    #include <colorspace_fragment>
    if (uRaw > 0.5 && !soft) gl_FragColor.rgb *= gl_FragColor.rgb * vec3(0.72, 0.64, 0.48) + 0.08;
  }`;
const C2 = new THREE.Color();

// the light on water: thin bright threads between soft cells, drawn once, repeats without a seam
let NET = null;
function net() {
  if (NET) return NET; const S = 192, N = 15, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), I = g.createImageData(S, S), R = rng(5), p = Array.from({ length: N }, () => [R() * S, R() * S]);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { let a = 1e9, b = 1e9; for (const [u, v] of p) { let dx = Math.abs(x + 7 * Math.sin(y / S * TAU * 2) - u), dy = Math.abs(y + 6 * Math.sin(x / S * TAU * 2) - v); dx %= S; dy %= S; if (dx > S / 2) dx = S - dx; if (dy > S / 2) dy = S - dy; const d = Math.sqrt(dx * dx + dy * dy); if (d < a) { b = a; a = d; } else if (d < b) b = d; } const k = 1 - sm((b - a) / 5.5), i = (y * S + x) * 4; I.data[i] = I.data[i + 1] = I.data[i + 2] = 255; I.data[i + 3] = k * 255; }
  g.putImageData(I, 0, 0); return (NET = c);
}
export function water(G, o = {}) {
  const S = 256, c = document.createElement('canvas'), H = (n) => '#' + n.toString(16).padStart(6, '0'); c.width = c.height = S; const g = c.getContext('2d'); g.fillStyle = H(o.color ?? LOOK.sink.water); g.fillRect(0, 0, S, S); const l = document.createElement('canvas'); l.width = l.height = S; const k = l.getContext('2d'); k.drawImage(net(), 0, 0, S, S); k.globalCompositeOperation = 'source-in'; k.fillStyle = H(o.line ?? LOOK.sink.line); k.fillRect(0, 0, S, S); g.globalAlpha = 0.75; g.drawImage(l, 0, 0);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.repeat.set(o.w / (o.cell || 11), o.d / (o.cell || 11));
  const m = new THREE.Mesh(new THREE.PlaneGeometry(o.w, o.d).rotateX(-Math.PI / 2), G.mat(KIND.water, { map: t, own: true, self: o.self ?? 1.75 })); m.position.set(o.x || 0, o.y || 0, o.z || 0); m.receiveShadow = true; m.userData.noCast = true; G.add(m); let T = 0;
  return { mesh: m, update(dt) { T += dt; t.offset.set(0.012 * T + 0.012 * Math.sin(T * 0.7), 0.02 * T); m.position.y = (o.y || 0) + 0.03 * Math.sin(T * 1.3); } };
}

const starGeo = () => { const P = [], at = (i) => { const a = i * Math.PI / 5, r = i % 2 ? 0.15 : 0.35; return [Math.sin(a) * r, 0.36 + Math.cos(a) * r, 0]; }; for (let i = 0; i < 10; i++) for (const s of [1, -1]) { const a = at(i), b = at(i + 1), c = [0, 0.36, s * 0.12]; P.push(...c, ...(s > 0 ? b : a), ...(s > 0 ? a : b)); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return g; };
export function drops(G, list, o = {}) {
  const id = 'drop' + (G.data._dr = (G.data._dr || 0) + 1), geo = G.paint(starGeo(), LOOK.gold), m = new THREE.InstancedMesh(geo, G.mat(KIND.gold, { vertexColors: true, keep: 1, self: 1.7 }), list.length), X = new THREE.Object3D(); m.userData.noCast = true; m.frustumCulled = false; G.add(m);
  const L = list.map(([x, y, z]) => ({ x, y, z, got: false, sent: 0, glow: G.mag && G.mag.glow({ x, y: y + 0.35 * (o.size ?? 1), z, size: 1.9 * (o.size ?? 1), color: LOOK.gold, k: 0.55, speed: 0.4 }) })); let T = 0, n = 0;
  G.on(id, ({ i, w }) => { const d = L[i]; if (d.got) return; d.got = true; if (d.glow) { d.glow.set(0); G.mag.puff({ x: d.x, y: d.y + 0.4, z: d.z }, { n: 6, color: LOOK.gold, size: 0.7 }); } n++; G.points(o.points ?? 10, { x: d.x, y: d.y - 0.6, z: d.z }); G.sfx.pick(); if (o.onTake) o.onTake(w, n); });
  return { list: L, get taken() { return n; }, update(dt) { T += dt; for (const w of ['a', 'b']) { if (!G.mine(w) || G.P[w].out) continue; const p = G.P[w].pos; L.forEach((d, i) => { if (d.got || G.T - d.sent < 1) return; const r = o.r ?? 0.75, h = (o.r ?? 0.9) - 0.9; if (Math.hypot(p.x - d.x, p.z - d.z) < r && p.y - h < d.y + 0.9 && p.y + 1.5 + h > d.y) { d.sent = G.T; G.emit(id, { i, w }); } }); }
    let k = 0; const A = G.P.a.pos, B = G.P.b.pos; L.forEach((d, i) => { if (d.got || Math.min(Math.hypot(d.x - A.x, d.z - A.z), Math.hypot(d.x - B.x, d.z - B.z)) > (o.see ?? 32)) return; X.position.set(d.x, d.y + 0.1 * Math.sin(T * 2.4 + i), d.z); X.rotation.y = T * 1.6 + i; X.scale.setScalar(o.size ?? 1); X.updateMatrix(); m.setMatrixAt(k++, X.matrix); }); m.count = k; m.instanceMatrix.needsUpdate = true; } };
}

// a picture from words.js on a dark card with a soft light behind it. board(w).show('hot'); looks to +z
export function board(size = 1.8, edge = LOOK.rim) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d', { willReadFrequently: true }), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })); m.userData.noCast = true; m.renderOrder = 2; let no = 0;
  const card = () => { g.clearRect(0, 0, 256, 256); const r = g.createRadialGradient(128, 120, 4, 128, 128, 165); LOOK.card.forEach((k, i) => r.addColorStop([0, 0.4, 0.74, 1][i], k)); g.fillStyle = r; g.beginPath(); g.roundRect(8, 8, 240, 240, 30); g.fill(); g.lineWidth = 11; g.strokeStyle = edge; g.stroke(); };
  m.show = (name) => { const k = ++no; card(); t.needsUpdate = true; if (!name) return; const s = pic(name, { draw: 1, bare: 1 }).replace(/^<svg[^>]*>/, '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 100 100">'), i = new Image(); i.onload = () => { if (k !== no) return; card(); g.drawImage(i, 30, 30, 196, 196); t.needsUpdate = true; }; i.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(s); };
  m.text = (s) => { no++; card(); g.fillStyle = LOOK.rim; g.font = "400 170px 'Lilita One', Nunito, sans-serif"; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 128, 138); t.needsUpdate = true; }; card(); return m;
}

// one player gets a word, the other one sees two pictures over two buttons and stands on the opposite. The roles change every time; wrong = 5 seconds and a new pair
//   o: x, y, z (the middle; you come from its -z side), gap (1.9: the buttons left and right of it), near (6), goal ('FILL THE GLASS: FIND THE OPPOSITE', small line on both cards), done(first)
const HUE = [LOOK.left, LOOK.right], EDGE = [LOOK.leftEdge, LOOK.rightEdge];
export function station(G, o) {
  const no = (G.data._st = (G.data._st || 0) + 1), id = 'st' + no, used = (G.data._used = G.data._used || []), gap = o.gap ?? 1.9, y = o.y || 0, T = { state: 'idle', reader: no % 2 ? 'b' : 'a', tries: 0, first: false, q: null, lamps: [] }, K = [], C = makeClay({ thin: 0.6, hard: 0.2 }); let quiet = 0, told = 0;
  for (const i of [0, 1]) { const x = o.x + (i ? -gap : gap), z = o.z, bm = new THREE.Mesh(G.paint(new THREE.LatheGeometry([[0.82, 0], [0.82, 0.09], [0.76, 0.13], [0.001, 0.13]].map(([a, c]) => new THREE.Vector2(a, c)), 22), HUE[i]), G.mat(KIND.button, { vertexColors: true, own: true, self: 0.5 })), b = G.cyl({ x, y, z, r: 0.82, h: 0.13, mesh: bm, name: 'button' }), e = i ? -1 : 1; bm.receiveShadow = true; C.cyl({ x, y, z, r: 1.05, r2: 1.0, h: 0.07, n: 22, b: 0.02, color: LOOK.plate, k: 'brass' });
    for (const s of [-1, 1]) { C.cyl({ x: x + s * 1.08, y, z: z + 1.06, r: 0.1, r2: 0.08, h: 3.5, n: 7, color: LOOK.post, k: 'wood' }); C.add(new THREE.ConeGeometry(0.17, 0.3, 6).translate(x + s * 1.08, y + 3.6, z + 1.06), { color: LOOK.plate, k: 'brass' }); G.cyl({ x: x + s * 1.08, y, z: z + 1.06, r: 0.1, h: 3.4, mesh: false, cam: false, safe: false }); }
    C.box({ x, y: y + 1.36, z: z + 1.06, w: 2.06, h: 2.0, d: 0.08, r: 0.03, color: LOOK.paper, k: 'paper' }); for (const s of [0, 1]) C.box({ x, y: y + 1.27 + s * 2.02, z: z + 1.06, w: 2.44, h: 0.14, d: 0.16, r: 0.05, color: LOOK.frame, k: 'wood' }); T.lamps[i] = lampion(C, { x: x + e * 1.62, y, z: z + 0.75, s: 0.42, MAG: G.mag, r: 6.5, k: 1.25, wake: 9 });
    const p = board(1.62, EDGE[i]), q = board(1.62, EDGE[i]); for (const s of [p, q]) { s.position.set(x, y + 2.36, z + 1.0); s.rotation.y = Math.PI; G.add(s); } q.text('?'); K.push({ x, z, b, p, q, M: bm.material.userData.U.uSelf, down: 0, was: { a: true, b: true }, no: 0 }); }
  { const m = C.mesh({ name: 'signs', cast: false }); G.add(m); T.away = () => { m.visible = false; for (const k of K) k.p.visible = k.q.visible = k.b.visible = false; for (const l of T.lamps) for (const g of l ? l.with : []) g.set(0); }; }   // (away: for the ending, nothing stands before the lens)
  const see = () => { const ask = T.state === 'ask', d = G.other(T.reader); for (const k of K) { k.p.visible = ask; G.only(d, k.p); k.q.visible = true; G.only(ask ? T.reader : null, k.q); } }; see();
  const cards = () => { G.quiet = T.state === 'ask'; if (T.state !== 'ask') { G.tell('a', null); G.tell('b', null); return; } const r = T.reader, d = G.other(r); const tag = o.goal || 'FIND THE OPPOSITE'; G.tell(r, `Say to ${WHO[d]}: <b>${T.q.word}</b>`, { tag }); G.tell(d, `<span style="display:inline-flex;align-items:center;gap:8px">Listen to ${WHO[r]}!${T.q.pics.map((p, i) => `<span style="flex:none;border:3px solid ${EDGE[i]};border-radius:13px;font-size:46px;line-height:0">${p.html}</span>`).join('')}</span>`, { tag }); };
  G.on(id, (d) => {
    if (d.k === 'ask' && (T.state === 'idle' || T.state === 'no')) { if (T.state === 'no') T.reader = G.other(T.reader); T.q = opposites(rng(d.seed), used); T.state = 'ask'; K.forEach((k, i) => { k.p.show(T.q.pics[i].word); k.was.a = k.was.b = true; }); see(); cards(); G.sfx.pop(); return; }
    if (d.k === 'go' && T.state === 'ask') { const ok = T.q.pics[d.i].ok, k = K[d.i]; k.hit = 1; if (ok) { T.state = 'done'; T.first = T.tries === 0; T.at = G.T; G.points(T.first ? 100 : 40, { x: k.x, y: y + 1, z: k.z }); G.sfx.star(1); for (const w of ['a', 'b']) G.say(w, `${T.q.word} and ${T.q.other}!`, 1500); see(); cards(); if (o.done) o.done(T.first); }
      else { T.state = 'no'; T.tries++; k.no = 1; G.lose(5, { x: k.x, y: y + 1, z: k.z }); G.sfx.aww(); for (const w of ['a', 'b']) G.say(w, `No, that is ${T.q.word}, too.`, 1600); see(); cards(); if (G.host) G.after(1.6, () => G.emit(id, { k: 'ask', seed: Math.floor(Math.random() * 1e9) })); } } });
  T.update = (dt) => {
    quiet -= dt; if (asleep(G)) quiet = 0.3; else if (T.state === 'idle') { const n = ['a', 'b'].filter((w) => Math.hypot(G.P[w].pos.x - o.x, G.P[w].pos.z - o.z) < (o.near ?? 6) && Math.abs(G.P[w].pos.y - y) < 2); if (n.length === 2) { if (G.host && !T.sent) { T.sent = true; G.emit(id, { k: 'ask', seed: Math.floor(Math.random() * 1e9) }); } } else if (n.length === 1 && G.T - told > 6 && Math.hypot(G.P[n[0]].pos.x - o.x, G.P[n[0]].pos.z - o.z) < 3) { told = G.T; G.say(n[0], `Wait for ${WHO[G.other(n[0])]}!`, 1600); } }
    K.forEach((k, i) => { let on = false; for (const w of ['a', 'b']) { const p = G.P[w], is = !p.out && Math.hypot(p.pos.x - k.x, p.pos.z - k.z) < 0.95 && Math.abs(p.pos.y - y) < 0.5; on = on || is; const came = is && !k.was[w]; k.was[w] = is; if (!came || T.state !== 'ask' || !G.moves(w) || quiet > 0) continue; quiet = 0.8; if (w === T.reader) G.say(w, `You have the word. Say it to ${WHO[G.other(w)]}!`, 1800); else G.emit(id, { k: 'go', i }); }
      k.down += ((on ? 1 : 0) - k.down) * Math.min(1, dt * 14); k.b.position.y = y - 0.045 * k.down; k.M.value += ((T.state === 'ask' ? 1.15 + 0.2 * Math.sin(G.T * 4 + i * 2) + 0.5 * k.down : 0.5) - k.M.value) * Math.min(1, dt * 6); k.no = Math.max(0, k.no - dt / 0.8); k.p.position.x = k.q.position.x = k.x + 0.12 * Math.sin(k.no * 30) * k.no; }); };
  return T;
}

// four machines side by side. One player has the sentence ("Turn the red wheel."), the other one stands at the right machine and presses the grab button. Wrong = 5 seconds, a new sentence, the roles change
//   o: x, y, z (the middle of the row; you come from its -z side), list: [[kind, colour], …] (it is shuffled), gap (2.1), near (7), goal (small line on both cards), done(first, machine)
const DO = { wheel: ['turn', 'wheel', 0.145], button: ['push', 'button', 0.15], rope: ['pull', 'rope', 1], box: ['open', 'box', 0.088], fan: ['switch on', 'fan', 0.085], switch: ['pull', 'switch', 0.19] };
export function machines(G, o) {
  const no = (G.data._ma = (G.data._ma || 0) + 1), id = 'ma' + no, y = o.y || 0, gap = o.gap ?? 2.1, L = G.shuffle(o.list), T = { state: 'idle', reader: no % 2 ? 'a' : 'b', tries: 0, first: false, q: null, right: -1 }, used = [], warm = { a: -1, b: -1 };
  const K = L.map(([kind, color], i) => {
    const [verb, word, size] = DO[kind], x = o.x + ((L.length - 1) / 2 - i) * gap, z = o.z, foot = y + 0.42, st = [G.cyl({ x, y, z, r: 0.84, h: 0.42, color: LOOK.stand, look: KIND.stand, round: 0.08, seg: 24, safe: false, cam: false }), G.cyl({ x, y, z, r: 0.6, h: 1.7, mesh: false, cam: false, safe: false })]; let g;
    if (kind === 'rope') { g = G.add(new THREE.Group()); g.position.set(x, foot, z); const m = G.mat(KIND.dot, { vertexColors: true }), m1 = G.mat(KIND.dot, { vertexColors: true, pure: 1 }), post = mergeGeometries([G.paint(new THREE.CylinderGeometry(0.07, 0.1, 2.05, 10).translate(0, 1.02, 0.35), LOOK.post), G.paint(new THREE.CylinderGeometry(0.05, 0.05, 0.6, 8).rotateX(Math.PI / 2).translate(0, 2, 0.08), LOOK.post)]), h = new THREE.Group(); h.add(new THREE.Mesh(mergeGeometries([G.paint(new THREE.CylinderGeometry(0.055, 0.055, 1.1, 8).translate(0, 1.5, -0.2), hexOf(color)), G.paint(new THREE.SphereGeometry(0.2, 14, 10).scale(1, 1.25, 1).translate(0, 0.8, -0.2), hexOf(color)), G.paint(new THREE.TorusGeometry(0.15, 0.05, 8, 16).rotateX(Math.PI / 2).translate(0, 1.03, -0.2), hexOf(color))]), m1)); g.add(new THREE.Mesh(post, m), h);   /* (pure: the colour is a word in the task, look.js) */ G.shade(g, [{ t: 'cyl', r: 0.1, h: 2.1, z: 0.35 }]); g.userData.move = { pull: h }; g.userData.name = kind; g.userData.color = color; }
    else g = put(G, kind === 'box' ? 'chest' : kind, { x, y: foot, z, yaw: kind === 'box' || kind === 'fan' ? Math.PI : 0, size, color, solid: false, lite: kind === 'switch' ? 0 : 1 });
    G.veil(g); return { i, kind, color, x, z, g, st, y0: g.position.y, s0: st[0].position.y, say: action(verb, word, color), it: `the ${color} ${word}`, at: -1, no: 0, big: 0, s: g.scale.x, m: Object.values(g.userData.move)[0], p0: Object.values(g.userData.move)[0].position.y }; });
  const cards = () => { G.quiet = T.state === 'ask' && !T.nap; if (T.state !== 'ask' || T.nap) { G.tell('a', null); G.tell('b', null); return; } const r = T.reader, d = G.other(r), tag = o.goal || 'FIND THE MACHINE', q = K[T.right].say; G.tell(r, `Say to ${WHO[d]}: <b>${q.text}</b>${T.tries ? ` <span style="font-size:2em;line-height:0;vertical-align:middle">${q.html}</span>` : ''}`, { tag }); G.tell(d, `Listen to ${WHO[r]}! Press the <b>hand</b> at the right machine.`, { tag }); };
  if (G.mag) G.mag.lamp({ x: o.x, z: o.z - 0.6, rx: 6, rz: 3.6, k: 1.15, color: 0xffb45c });
  const at = (k) => ({ x: k.x, y: y + 1.6, z: k.z }), ask = () => G.emit(id, { k: 'ask', seed: Math.floor(Math.random() * 1e9) });
  G.on(id, (d) => {
    if (d.k === 'ask' && (T.state === 'idle' || T.state === 'no')) { if (T.state === 'no') T.reader = G.other(T.reader); let l = K.filter((k) => !used.includes(k.i)); if (!l.length) { used.length = 0; l = K; } T.right = rng(d.seed).pick(l).i; used.push(T.right); T.state = 'ask'; cards(); G.sfx.pop(); return; }
    if (d.k === 'go' && T.state === 'ask') { const k = K[d.i]; G.act(d.w, k.kind === 'button' ? 'press' : 'use'); k.at = G.T; if (d.i === T.right) { T.state = 'done'; T.end = G.T; T.first = T.tries === 0; G.points(T.first ? 100 : 40, at(k)); G.sfx.star(1); for (const w of ['a', 'b']) G.say(w, `Yes! ${k.say.text}`, 1500); cards(); if (o.done) o.done(T.first, k); }
      else { T.state = 'no'; T.tries++; k.no = 1; G.lose(5, at(k)); G.sfx.aww(); for (const w of ['a', 'b']) G.say(w, `No, that is ${k.it}.`, 1600); cards(); if (G.host) G.after(1.7, ask); } } });
  const closest = (w) => { const p = G.P[w].pos; let b = -1, bd = 1.65; if (Math.abs(p.y - y) < 1.2) for (const k of K) { const d = Math.hypot(p.x - k.x, p.z - k.z); if (d < bd) { bd = d; b = k.i; } } return b; };
  T.K = K; T.away = () => { T.gone = true; for (const k of K) k.g.visible = k.st[0].visible = false; }; let nap = 0; T.grab = (w) => { const i = closest(w); if (i < 0 || T.nap) return false; if (T.state !== 'ask') { G.act(w, 'use'); return true; } if (w === T.reader) G.say(w, `You have the sentence. Say it to ${WHO[G.other(w)]}!`, 1800); else G.emit(id, { k: 'go', i, w }); return true; };
  T.update = (dt) => {
    // solved: they go down into the floor, so the way and the lens are free
    if (o.away && T.state === 'done' && !T.gone) { const u = sm((G.T - T.end - 1.5) / 0.8); if (u > 0) for (const k of K) { k.g.position.y = k.y0 - 3 * u; k.st[0].position.y = k.s0 - 0.6 * u; if (u > 0.3) for (const q of k.st) q.solid.solid = false; if (u >= 1) k.g.visible = k.st[0].visible = false; } if (u >= 1) T.gone = true; }
    { const z = asleep(G) && T.state !== 'done'; if (z !== !!T.nap) { T.nap = z; if (T.state === 'ask') cards(); } nap += ((z ? 1 : 0) - nap) * Math.min(1, dt * 6); }
    if (T.state === 'idle' && !T.nap && !T.sent && G.host && ['a', 'b'].every((w) => Math.hypot(G.P[w].pos.x - o.x, G.P[w].pos.z - o.z) < (o.near ?? 7) && Math.abs(G.P[w].pos.y - y) < 2)) { T.sent = true; ask(); }
    for (const w of ['a', 'b']) { const i = T.state === 'ask' && !T.nap && w !== T.reader && !G.P[w].out ? closest(w) : -1; if (i !== warm[w]) { if (G.mine(w)) G.hot(w, 'grab', i >= 0); warm[w] = i; } }
    for (const k of K) { const t = k.at < 0 ? 9 : G.T - k.at, on = T.state === 'done' && k.i === T.right, u = on ? sm(t / 0.5) : t < 0.8 ? Math.sin(sm(t / 0.8) * Math.PI) * 0.5 : 0; k.no = Math.max(0, k.no - dt / 0.8); k.big += ((warm.a === k.i || warm.b === k.i ? 1 : 0) - k.big) * Math.min(1, dt * 12); k.g.scale.setScalar(k.s * (1 + 0.1 * k.big) * (1 - 0.45 * nap)); k.g.position.x = k.x + 0.12 * Math.sin(k.no * 30) * k.no;
      if (k.kind === 'wheel') k.m.rotation.y = on ? t * 3.2 * (t < 3 ? 1 : 3 / t) : u * 1.2; else if (k.kind === 'fan') k.m.rotation.z = on ? t * 11 : u * 3; else if (k.kind === 'button') k.m.position.y = k.p0 - 0.9 * u; else if (k.kind === 'box') k.m.rotation.x = -1.9 * u; else if (k.kind === 'switch') k.m.rotation.z = 0.7 - 1.4 * u; else k.m.position.y = -0.4 * u; } };
  return T;
}
