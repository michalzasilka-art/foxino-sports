// TINY TEAM · helpers for the levels of Coder 3 (L3, L4, L5), 23 Dec 2026: things from parts.js as solids, marks, light cones, hiding what is far away.
//   const K = makeProps(G);                       in build(G)
//   K.thing('car', { x, y, z, yaw, color: 'red', size: 0.4, name })     a thing you can bump into and stand on -> the mesh (its solid = one body round it); o.all = one body for every part of it; o.solid: false = only to look at
//   K.far(mesh, 45)                               shown only when a player is nearer than that
//   K.mark(who)                                   a "?" only he sees: .at(x, y, z), .off()
//   K.cone({ len, r, color }), K.pool(r, color)   a beam and a patch of light (additive, no real lamp)
//   K.bar({ x, z, w, text })                      a striped bar across the way: .say(text), .open()
//   K.tick(rdt)                                   every picture (draw)
//   K.snd(name, k, o), K.loop(name, k)            the sounds, silent when there is no player yet
import * as THREE from '/penalty/lib/three.module.min.js';
import { part, COLOR } from './parts.js?v=2';
import { makeClay, picture } from './clay.js?v=1';
export { part, COLOR, makeClay, picture };
export const cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
export const turn = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return d; };

let GLOW = null; const glow = () => GLOW || (GLOW = picture(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 4, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.5, 'rgba(255,255,255,.5)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); }));

// what throws the shadow of a thing: its solids, a little smaller, never seen itself
let DARK = null; const caster = (u) => { const g = new THREE.Group(), k = 1 / (u.size || 1); DARK = DARK || new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }); for (const q of u.solids) { const m = new THREE.Mesh(q.t === 'cyl' ? new THREE.CylinderGeometry(q.r * 0.94 * k, q.r * 0.94 * k, q.h * 0.96 * k, 14) : new THREE.BoxGeometry(q.w * 0.92 * k, q.h * 0.94 * k, q.d * 0.92 * k), DARK); m.position.set(q.x * k, (q.y + q.h * 0.49) * k, q.z * k); m.rotation.y = q.yaw || 0; m.castShadow = true; g.add(m); } return g; };

export function makeProps(G) {
  const FAR = [], MARKS = [], RUN = []; let T = 0;
  const K = {
    get t() { return T; }, run(f) { RUN.push(f); return f; },   // f(rdt) -> true = finished
    snd(n, k, o) { if (G.snd) G.snd.play(n, k, o); }, loop(n, k, o) { if (G.snd) G.snd.loop(n, k, o); },
    thing(name, o = {}) {
      const m = part(name, { color: o.color, size: o.size ?? 1, still: o.still ?? 1, ...(o.part || {}) }), u = m.userData, S = u.solids, yaw = o.yaw || 0, c = Math.cos(yaw), s = Math.sin(yaw), word = o.name === undefined ? (o.color && typeof o.color === 'string' ? `${o.color} ${u.word}` : u.word) : o.name;
      m.traverse((q) => { if (q.isMesh) { q.castShadow = false; q.userData.noCast = true; } }); if (o.shadow !== false && G.E.low !== 2) m.add(caster(u));   // (its shadow comes from a few plain boxes and cans: the same shade for a tenth of the triangles)
      if (o.wide) m.scale.z *= o.wide; if (o.solid === false) { m.position.set(o.x || 0, o.y || 0, o.z || 0); m.rotation.y = yaw; G.add(m); return m; }
      if (o.all) { m.position.set(o.x || 0, o.y || 0, o.z || 0); m.rotation.y = yaw; G.add(m); S.forEach((q, i) => { const at = { x: (o.x || 0) + q.x * c + q.z * s, y: (o.y || 0) + q.y, z: (o.z || 0) - q.x * s + q.z * c, yaw: yaw + (q.yaw || 0), mesh: false, name: i ? '' : word, safe: o.safe }; if (q.t === 'cyl') G.cyl({ ...at, r: q.r, h: q.h }); else G.box({ ...at, w: q.w, h: q.h, d: q.d }); }); return m; }
      const one = S.length === 1 ? S[0] : null, q = { x: o.x || 0, y: o.y || 0, z: o.z || 0, yaw, mesh: m, name: word, safe: o.safe, cam: o.cam }; if (one && one.t === 'cyl') return G.cyl({ ...q, r: o.r ?? one.r, h: o.h ?? one.h }); return G.box({ ...q, w: o.w ?? (one ? one.w : u.w), h: o.h ?? (one ? one.h : u.h), d: (o.d ?? (one ? one.d : u.d)) * (o.wide || 1) });
    },
    far(m, r = 45) { FAR.push([m, r]); return m; },
    mark(who, text = '?') { const m = G.only(who, G.add(G.sign({ text, w: 1.3, h: 1.3, back: null, color: '#ffd94a', both: true }))), M = { m, on: false, x: 0, y: 0, z: 0, who, at(x, y, z) { Object.assign(M, { x, y, z, on: true }); m.visible = true; m.position.set(x, y, z); return M; }, off() { M.on = false; m.visible = false; return M; }, who_(w) { M.who = w; G.only(w, m); } }; m.visible = false; m.renderOrder = 6; MARKS.push(M); return M; },
    cone(o = {}) { const len = o.len || 8, g = new THREE.CylinderGeometry(o.r || 2.4, 0.14, len, 22, 6, true).rotateX(Math.PI / 2).translate(0, 0, len / 2), p = g.attributes.position, c = new Float32Array(p.count * 3), q = new THREE.Color(o.color ?? 0xffe9a0); for (let i = 0; i < p.count; i++) { const k = (1 - p.getZ(i) / len) ** 1.6 * 0.5; c[i * 3] = q.r * k; c[i * 3 + 1] = q.g * k; c[i * 3 + 2] = q.b * k; } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false })); m.userData.noCast = true; m.renderOrder = 5; return m; },
    pool(r = 2.6, color = 0xffe9a0, k = 0.6) { const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: glow(), color: new THREE.Color(color).multiplyScalar(k), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.userData.noCast = true; m.renderOrder = 4; return m; },
    bar(o) {
      const C = makeClay(), n = Math.round(o.w / 1.6), W = o.w / n; C.box({ x: 0, y: 0, z: 0, w: o.w, h: 2.1, d: 0.5, color: 0xfff3da, r: 0.18 }); for (let i = 0; i < n; i += 2) C.box({ x: -o.w / 2 + (i + 0.5) * W, y: 0.24, z: 0, w: W * 0.96, h: 1.62, d: 0.6, color: o.color ?? 0xff7d22, r: 0.1 }); const b = G.box({ x: o.x || 0, y: o.y || 0, z: o.z, w: o.w, h: 2.1, d: 0.5, mesh: C.mesh({ name: 'bar' }), safe: false });
      const s = G.sign({ text: o.text || '', w: 4.6, h: 1.3 }); s.rotation.y = Math.PI; s.position.set(0, 1.15, -0.36); b.add(s); let up = false; return { mesh: b, say: (t) => s.say(t), get open_() { return up; }, open() { if (up) return; up = true; G.free(b); let t = 0; const y0 = b.position.y; K.snd('fold'); K.run((dt) => { t += dt / 0.7; b.position.y = y0 - 2.4 * sm(t); if (t >= 1) { b.visible = false; return true; } return false; }); } };
    },
    tick(rdt) {
      T += rdt; for (let i = 0; i < RUN.length; i++) if (RUN[i](rdt)) RUN.splice(i--, 1);
      for (const [m, r] of FAR) { const p = m.position; m.visible = Math.min(Math.hypot(G.P.a.pos.x - p.x, G.P.a.pos.z - p.z), Math.hypot(G.P.b.pos.x - p.x, G.P.b.pos.z - p.z)) < r; }
      for (const M of MARKS) if (M.on) { const p = G.P[M.who === 'b' ? 'b' : 'a'].pos; M.m.position.y = M.y + 0.16 * Math.sin(T * 3 + M.x); M.m.rotation.y = Math.atan2(p.x - M.x, p.z - M.z) + 0; }
    },
  };
  return K;
}
