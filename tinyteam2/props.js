// TINY TEAM · helpers for the levels of Coder 3 (L3, L4, L5), 23 Dec 2026: things from parts.js as solids, marks, light cones, hiding what is far away.
//   const K = makeProps(G);                       in build(G)
//   K.thing('car', { x, y, z, yaw, color: 'red', size: 0.4, name })     a thing you can bump into and stand on -> the mesh (its solid = one body round it); o.all = one body for every part of it; o.solid: false = only to look at
//   K.far(mesh, 45)                               shown only when a player is nearer than that
//   K.mark(who)                                   a "?" only he sees: .at(x, y, z), .off()
//   K.cone({ len, r, color }), K.pool(r, color)   a beam and a patch of light (additive, no real lamp)
//   K.bar({ x, z, w, text })                      a striped bar across the way: .say(text), .open()
//   K.mag                                         the lamps and the glow of the level (look.js), or something quiet when there are none
//   K.rug({ x, y, z, w, d, dark, mid, gold, pale, motif })     a woven carpet with gold thread, flat on the floor (no body)
//   K.wall(C, { x, z0, z1, h, wins: [{ z, w, y0, y1 }], color, wood })     a long wall at x (it looks to the middle), with arched windows one sees the night through; C = makeClay()
//   K.stand(C, { x, y, z, h })                    a brass stand with a candle, it lights up when somebody comes near
//   K.tick(rdt)                                   every picture (draw)
//   K.snd(name, k, o), K.loop(name, k)            the sounds, silent when there is no player yet
import * as THREE from '/penalty/lib/three.module.min.js';
import { part, COLOR } from './parts.js?v=7';
import { makeClay, picture, topGeo } from './clay.js?v=5';
import { material, kindOf, candle, LIGHT } from './look.js?v=5';
import { carpetPic } from './carpets.js?v=1';
export { part, COLOR, makeClay, picture };
export const cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
export const turn = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return d; };

// a level without lamps (an old core): the calls are there and do nothing
const none = () => {}, G0 = { k: 0, set: none, move: none, tone: none }, QUIET = { quiet: true, low: true, lamps: [], now: { gold: new THREE.Color(0xffc46a) }, lamp: () => ({}), window: () => ({}), glow: () => ({ ...G0 }), carry: none, flies: none, dust: none, beam: none, puff: none, trail: () => ({ add: none, clear: none }), who: none, sleep: none };

// what the household things are made of in this look: their plain painted parts become wood, cloth, paper or wax
const MADE = { book: 'cloth', cup: 'wax', plate: 'wax', bowl: 'wax', egg: 'wax', block: 'matt', dice: 'wax', rocket: 'wood', teddy: 'cloth', ball: 'cloth', sock: 'cloth', shoe: 'cloth', hat: 'cloth', towel: 'cloth', drum: 'wood', crayon: 'wax', chest: 'wood', box: 'paper', puzzle: 'wood', ruler: 'wood', soap: 'wax', duck: 'wax', pencil: 'wood', train: 'wood', boat: 'paper' }, REMADE = new WeakMap();
function made(name, root) { const kd = kindOf(MADE[name] || 'matt'); if (!kd) return root; root.traverse((q) => { const g = q.isMesh && q.geometry, a = g && g.getAttribute('aK'); if (!a) return; let n = REMADE.get(g); if (!n) { n = g.clone(); const b = n.getAttribute('aK'); for (let i = 0; i < b.count; i++) if (b.getX(i) < 0.5) b.setX(i, kd); REMADE.set(g, n); } q.geometry = n; }); return root; }
// some things for much fewer triangles than in parts.js (the same size)
const LIGHTER = { ruler(C) { C.box({ w: 31, h: 0.5, d: 3.6, r: 0.15, color: 0xffcc1e, k: 'wood' }); for (let i = 0; i <= 30; i++) { const d = i % 10 === 0 ? 1.9 : i % 5 === 0 ? 1.4 : 0.8; C.rect({ x: i - 15, y: 0.51, z: 1.7 - d / 2, w: 0.18, d, color: 0x3a2014 }); } },
  car(C, c) { const P = Math.PI, G = 0x9fb4d8, W = COLOR.white; C.box({ y: 1.5, w: 14, h: 3.2, d: 6.6, r: 1.2, color: c }); C.box({ x: -0.8, y: 4.3, w: 7.4, h: 3.2, d: 5.8, r: 1.2, color: c }); C.box({ x: -0.8, y: 4.75, w: 7.55, h: 1.7, d: 4.7, hard: 1, color: G, grad: 0.5 }); C.box({ x: -0.8, y: 4.75, w: 5.6, h: 1.7, d: 5.95, hard: 1, color: G, grad: 0.5 });
    for (const s of [-1, 1]) { C.box({ x: s * 6.6, y: 1.4, w: 1.2, h: 1.1, d: 7, hard: 1, color: W }); C.ball({ x: 6.8, y: 2.45, z: s * 2.1, r: 0.75, n: 9, color: 0xffe9a8, k: 'glow', grad: 0 }); C.ball({ x: -6.95, y: 2.65, z: s * 2.3, r: 0.55, n: 7, color: 0xff5a4a, k: 'glow', grad: 0 }); for (const x of [4.2, -4.2]) { C.turn({ x, y: 1.7, z: s * 3.2, pitch: P / 2, pts: [[0, -0.8], [1.45, -0.8], [1.7, -0.5], [1.7, 0.5], [1.45, 0.8], [0, 0.8]], n: 14, color: 0x2c2740 }); C.turn({ x, y: 1.7, z: s * 3.2, pitch: P / 2, pts: [[0, -0.9], [0.85, -0.9], [0.85, 0.9], [0, 0.9]], n: 10, color: W, grad: 0.4 }); } } },
  drum(C, c) { const n = 22, ring = (y) => C.turn({ y, pts: [[6.2, 0], [7.05, 0.15], [7.05, 1], [6.2, 1.15]], n, color: 0xc8923c, k: 'brass' }); C.turn({ y: 0.4, pts: [[0, 0], [6.4, 0], [6.4, 7.4], [0, 7.4]], n, color: c, k: 'wood' }); ring(0.3); ring(7.1); C.spot({ y: 8.15, r: 6.4, n, color: 0xf2e2c4, k: 'paper' }); for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2, b = (i + 1) / 20 * Math.PI * 2, y = i % 2 ? [1.2, 7.2] : [7.2, 1.2]; C.tube({ pts: [[Math.cos(a) * 6.5, y[0], Math.sin(a) * 6.5], [Math.cos(b) * 6.5, y[1], Math.sin(b) * 6.5]], r: 0.2, seg: 1, n: 4, color: 0xf2e2c4 }); }
    for (const s of [-1, 1]) { C.tube({ pts: [[s * 3, 8.6, -5], [s * 1.2, 8.8, 7]], r: 0.32, seg: 1, n: 6, color: 0x9a5a30, k: 'wood' }); C.ball({ x: s * 3, y: 8, z: -5, r: 0.75, n: 8, color: 0x9a5a30, k: 'wood' }); } } }, LGEO = {};
export const dressed = (name, o) => { const g = made(name, part(name, o)); if (LIGHTER[name]) { let first = true; g.traverse((q) => { if (!q.isMesh) return; if (first) { const c = typeof o.color === 'number' ? o.color : COLOR[o.color] ?? COLOR.red, id = name + c; if (!LGEO[id]) { const C = makeClay(); LIGHTER[name](C, c); LGEO[id] = C.geo(); } q.geometry = LGEO[id]; first = false; } else q.visible = false; }); } return g; };   // part(...) in what it is made of here

let CONE = null; const coneMaterial = () => CONE || (CONE = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexColors: true, uniforms: { uRaw: LIGHT.uRaw },
  vertexShader: 'varying vec3 vC, vN, vP; void main() { vC = color; vN = normalMatrix * normal; vec4 p = modelViewMatrix * vec4(position, 1.0); vP = -p.xyz; gl_Position = projectionMatrix * p; }',
  fragmentShader: 'uniform float uRaw; varying vec3 vC, vN, vP; void main() { float d = length(vP), e = abs(dot(normalize(vN), vP / d)); gl_FragColor = vec4(vC * e * e * 1.05 * smoothstep(2.0, 6.5, d), 1.0);\n#include <colorspace_fragment>\nif (uRaw > 0.5) gl_FragColor.rgb *= 0.4; }' }));
let GLOW = null; const glow = () => GLOW || (GLOW = picture(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 4, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.5, 'rgba(255,255,255,.5)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); }));

// what throws the shadow of a thing: its solids, a little smaller, never seen itself
let DARK = null; const caster = (u) => { const g = new THREE.Group(), k = 1 / (u.size || 1); DARK = DARK || new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }); for (const q of u.solids) { const m = new THREE.Mesh(q.t === 'cyl' ? new THREE.CylinderGeometry(q.r * 0.94 * k, q.r * 0.94 * k, q.h * 0.96 * k, 14) : new THREE.BoxGeometry(q.w * 0.92 * k, q.h * 0.94 * k, q.d * 0.92 * k), DARK); m.position.set(q.x * k, (q.y + q.h * 0.49) * k, q.z * k); m.rotation.y = q.yaw || 0; m.castShadow = true; g.add(m); } return g; };

export function makeProps(G) {
  const FAR = [], MARKS = [], RUN = []; let T = 0; const MAG = G.mag || QUIET;
  const K = { mag: MAG,
    get t() { return T; }, run(f) { RUN.push(f); return f; },   // f(rdt) -> true = finished
    snd(n, k, o) { if (G.snd) G.snd.play(n, k, o); }, loop(n, k, o) { if (G.snd) G.snd.loop(n, k, o); },
    thing(name, o = {}) {
      const m = dressed(name, { color: o.color, size: o.size ?? 1, still: o.still ?? 1, lite: o.lite ?? 1, ...(o.part || {}) }), u = m.userData, S = u.solids, yaw = o.yaw || 0, c = Math.cos(yaw), s = Math.sin(yaw), word = o.name === undefined ? (o.color && typeof o.color === 'string' ? `${o.color} ${u.word}` : u.word) : o.name;
      m.traverse((q) => { if (q.isMesh) { q.castShadow = false; q.userData.noCast = true; } }); if (o.shadow !== false && G.E.low !== 2) m.add(caster(u));   // (its shadow comes from a few plain boxes and cans: the same shade for a tenth of the triangles)
      if (o.wide) m.scale.z *= o.wide; if (o.solid === false) { m.position.set(o.x || 0, o.y || 0, o.z || 0); m.rotation.y = yaw; G.add(m); return m; }
      if (o.all) { m.position.set(o.x || 0, o.y || 0, o.z || 0); m.rotation.y = yaw; G.add(m); S.forEach((q, i) => { const at = { x: (o.x || 0) + q.x * c + q.z * s, y: (o.y || 0) + q.y, z: (o.z || 0) - q.x * s + q.z * c, yaw: yaw + (q.yaw || 0), mesh: false, name: i ? '' : word, safe: o.safe }; if (q.t === 'cyl') G.cyl({ ...at, r: q.r, h: q.h }); else G.box({ ...at, w: q.w, h: q.h, d: q.d }); }); return m; }
      const one = S.length === 1 ? S[0] : null, q = { x: o.x || 0, y: o.y || 0, z: o.z || 0, yaw, mesh: m, name: word, safe: o.safe, cam: o.cam }; if (one && one.t === 'cyl') return G.cyl({ ...q, r: o.r ?? one.r, h: o.h ?? one.h }); return G.box({ ...q, w: o.w ?? (one ? one.w : u.w), h: o.h ?? (one ? one.h : u.h), d: (o.d ?? (one ? one.d : u.d)) * (o.wide || 1) });
    },
    far(m, r = 45) { FAR.push([m, r]); return m; },
    mark(who, text = '?') { const m = G.only(who, G.add(G.sign({ text, w: 1.3, h: 1.3, back: null, color: '#ffd98a', both: true }))), M = { m, on: false, x: 0, y: 0, z: 0, who, at(x, y, z) { Object.assign(M, { x, y, z, on: true }); m.visible = true; m.position.set(x, y, z); return M; }, off() { M.on = false; m.visible = false; return M; }, who_(w) { M.who = w; G.only(w, m); } }; m.visible = false; m.renderOrder = 6; MARKS.push(M); return M; },
    cone(o = {}) { const len = o.len || 8, g = new THREE.CylinderGeometry(o.r || 2.4, 0.14, len, 22, 6, true).rotateX(Math.PI / 2).translate(0, 0, len / 2), p = g.attributes.position, c = new Float32Array(p.count * 3), q = new THREE.Color(o.color ?? 0xffe9a0); for (let i = 0; i < p.count; i++) { const k = (1 - p.getZ(i) / len) ** 1.6 * 0.5; c[i * 3] = q.r * k; c[i * 3 + 1] = q.g * k; c[i * 3 + 2] = q.b * k; } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); const m = new THREE.Mesh(g, coneMaterial()); m.userData.noCast = true; m.renderOrder = 5; return m; },
    pool(r = 2.6, color = 0xffe9a0, k = 0.6) { const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: glow(), color: new THREE.Color(color).multiplyScalar(k), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.userData.noCast = true; m.renderOrder = 4; return m; },
    bar(o) {
      const C = makeClay({ hard: 0.2 }), n = Math.round(o.w / 1.5), W = o.w / n, wood = o.color ?? 0x6e3a1e; for (const y of [0.42, 1.5]) C.box({ y, z: 0, w: o.w, h: 0.26, d: 0.3, r: 0.1, color: wood, k: 'wood' }); for (let i = 0; i < n; i++) { const x = -o.w / 2 + (i + 0.5) * W, big = i % 4 === 0; C.box({ x, z: 0, w: big ? 0.5 : 0.34, h: big ? 2.3 : 1.95, d: 0.36, r: 0.1, color: wood, k: 'wood' }); if (big) C.ball({ x, y: 2.26, z: 0, r: 0.22, n: 7, color: 0xc8923c, k: 'brass' }); } C.box({ y: 0.36, z: -0.22, w: 4.9, h: 1.55, d: 0.14, r: 0.06, color: 0x5a2c18, k: 'wood' }); const b = G.box({ x: o.x || 0, y: o.y || 0, z: o.z, w: o.w, h: 2.1, d: 0.5, mesh: C.mesh({ name: 'bar', cast: false }), safe: false }); if (o.far) FAR.push([b, o.far]);
      const s = G.sign({ text: o.text || '', w: 4.6, h: 1.3, back: '#f2dcae', color: '#3a2218' }); s.rotation.y = Math.PI; s.position.set(0, 1.15, -0.36); b.add(s); let up = false; return { mesh: b, say: (t) => s.say(t), get open_() { return up; }, open() { if (up) return; up = true; G.free(b); let t = 0; const y0 = b.position.y; K.snd('fold'); K.run((dt) => { t += dt / 0.7; b.position.y = y0 - 2.4 * sm(t); if (t >= 1) { b.visible = false; b.userData.gone = true; return true; } return false; }); } };
    },
    rug(o) { const t = new THREE.CanvasTexture(carpetPic(o)); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.Mesh(topGeo(o.w, o.d, o.r ?? 0.8, 3), material('cloth', { map: t, own: true })); m.position.set(o.x || 0, (o.y || 0) + 0.04, o.z || 0); m.receiveShadow = true; m.userData.noCast = true; m.name = 'rug'; G.add(m); return m; },
    wall(C, o) {
      const s = Math.sign(o.x) || 1, zc = (o.z0 + o.z1) / 2, L = o.z1 - o.z0, h = o.h ?? 60, S = new THREE.Shape(); S.moveTo(-L / 2, 0); S.lineTo(L / 2, 0); S.lineTo(L / 2, h); S.lineTo(-L / 2, h); S.lineTo(-L / 2, 0);
      for (const w of o.wins || []) { const u = s * (w.z - zc), a = w.w / 2, H = new THREE.Path(), top = w.y1 - a; H.moveTo(u - a, w.y0); H.lineTo(u - a, top); H.absarc(u, top, a, Math.PI, 0, true); H.lineTo(u + a, w.y0); H.lineTo(u - a, w.y0); S.holes.push(H);
        const at = { x: o.x - s * 0.25, z: w.z }, f = { color: o.wood ?? 0x4a2416, k: 'wood', hard: 1 }; C.box({ ...at, y: w.y0 - 0.7, w: 1.4, h: 0.7, d: w.w + 2, ...f }); C.box({ ...at, y: w.y0, w: 0.4, h: w.y1 - w.y0, d: 0.45, ...f }); for (const k of [0.3, 0.62]) C.box({ ...at, y: w.y0 + (w.y1 - w.y0) * k, w: 0.4, h: 0.45, d: w.w, ...f }); for (const q of [-1, 1]) C.box({ ...at, y: w.y0, z: w.z + q * (a + 0.3), w: 0.7, h: top - w.y0, d: 0.7, ...f }); }
      C.add(new THREE.ShapeGeometry(S, 6), { x: o.x, z: zc, yaw: -s * Math.PI / 2, color: o.color, grad: 0, k: 'cloth' }); C.box({ x: o.x - s * 0.2, y: 0, z: zc, w: 0.5, h: 1.6, d: L, color: o.wood ?? 0x4a2416, k: 'wood', hard: 1 });
    },
    stand(C, o) { const y = o.y || 0, h = o.h ?? 3; C.turn({ x: o.x, y, z: o.z, pts: [[0, 0], [0.9, 0], [0.85, 0.24], [0.34, 0.5], [0.16, 0.9], [0.26, h * 0.5], [0.15, h * 0.62], [0.22, h - 0.24], [0.62, h], [0, h]], n: 8, color: 0xb4813a, k: 'brass' }); return candle(C, { x: o.x, y: y + h, z: o.z, h: o.ch ?? 1.5, w: 0.3, dish: false, MAG: MAG.quiet ? null : MAG, wake: o.wake ?? 14, r: o.r ?? 9, k: o.k ?? 1, light: o.light }); },
    tick(rdt) {
      T += rdt; for (let i = 0; i < RUN.length; i++) if (RUN[i](rdt)) RUN.splice(i--, 1);
      for (const [m, r] of FAR) { if (m.userData.gone) continue; const p = m.position; m.visible = Math.min(Math.hypot(G.P.a.pos.x - p.x, G.P.a.pos.z - p.z), Math.hypot(G.P.b.pos.x - p.x, G.P.b.pos.z - p.z)) < r; }
      for (const M of MARKS) if (M.on) { const p = G.P[M.who === 'b' ? 'b' : 'a'].pos; M.m.position.y = M.y + 0.16 * Math.sin(T * 3 + M.x); M.m.rotation.y = Math.atan2(p.x - M.x, p.z - M.z) + 0; }
    },
  };
  return K;
}
