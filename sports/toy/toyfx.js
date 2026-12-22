// FOXINO SPORTS · toy kit: the effects of Michal's "Polished toy" guide (pages 27 and 28; 22 Dec 2026, C3). Chunky, few and fast: a flash, a burst of thick solid
// pieces, a ring or a few stars. Pieces SHRINK to nothing, they never turn see-through, so nothing is drawn twice. Every piece has a bright middle and a darker rim.
//
//   import { makeToyFx, makeSquash } from '../toy/toyfx.js?v=1';
//   const FX = makeToyFx(E);                         // once, in build(); FX.warm() behind the loading screen draws every shape once
//   FX.dust(p); FX.splash(p, 1.2); FX.hit(p); FX.reward(p); FX.power(p); FX.ice(p); FX.appear(p, colour); FX.confetti(p); FX.land(p, k, 'dust' | 'splash');
//   FX.speed(p, dir, dt); FX.fire(p, dt);            // the two loops: call them every frame while they last
//   FX.update(dt);                                   // every frame
//   const Q = makeSquash(model); Q.land(1); Q.speed(v01); Q.update(dt);      // the body squashes on landing and stretches with speed, the volume stays
// p = a Vector3 in the world, k = the size (1 = normal). Under 60 pieces in normal play, 150 in the biggest moment (confetti); half of that on Low.
import * as THREE from '/penalty/lib/three.module.min.js';
import { PALETTE as P, toyMaterial, roundBox, LIGHT } from './toykit.js?v=1';

const RND = (a, b) => a + Math.random() * (b - a), TAU = Math.PI * 2;
// the thick shapes, about 2 units across, few triangles
function shapes() {
  const lathe = (pts, n) => { const g = new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), n); g.computeVertexNormals(); return g; };
  const star = (() => { const pos = [], idx = [], n = 10; for (let s = 0; s < 2; s++) { const z = s ? -0.42 : 0.42; pos.push(0, 0, z); for (let i = 0; i < n; i++) { const a = Math.PI / 2 + i / n * TAU, r = i % 2 ? 0.56 : 1.08; pos.push(Math.cos(a) * r, Math.sin(a) * r, 0); } const o = s * (n + 1); for (let i = 0; i < n; i++) { const a = o + 1 + i, b = o + 1 + (i + 1) % n; if (s) idx.push(o, b, a); else idx.push(o, a, b); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; })();
  const ring = (() => { const g = new THREE.TorusGeometry(1, 0.17, 6, 32), p = g.getAttribute('position'), a = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const t = Math.atan2(p.getY(i), p.getX(i)); a[i * 3] = Math.cos(t); a[i * 3 + 1] = Math.sin(t); } g.setAttribute('aCore', new THREE.BufferAttribute(a, 3)); return g; })();
  const chunk = roundBox(1.5, 1.5, 1.5, 0.42, 1); chunk.translate(0, -0.75, 0);
  const col = new THREE.CylinderGeometry(1, 1, 1, 14, 1, true), chip = new THREE.BoxGeometry(1.5, 0.36, 1), gem = new THREE.CylinderGeometry(0.001, 0.55, 1.1, 6), gem2 = gem.clone().rotateX(Math.PI);
  gem.translate(0, 0.55, 0); gem2.translate(0, -0.55, 0);
  return { ball: [new THREE.SphereGeometry(1, 11, 7), 64], chunk: [chunk, 40], star: [star, 40], drop: [lathe([[0.001, -0.8], [0.52, -0.55], [0.66, -0.12], [0.42, 0.45], [0.001, 1.25]], 8), 40], streak: [lathe([[0.001, -1], [0.16, -0.8], [0.2, 0], [0.1, 0.8], [0.001, 1]], 6), 24], ring: [ring, 8], chip: [chip, 100], gem: [gem, 16], gem2: [gem2, 16], column: [col, 3] };
}

export function makeToyFx(E, o = {}) {
  const low = o.low ?? ((E.Q && E.Q.level === 'low') || false), CAP = low ? [32, 75] : [60, 150], SH = shapes(), M = {}, live = [], pool = [], X = new THREE.Object3D(), c = new THREE.Color(), v = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), q2 = new THREE.Quaternion();
  const mat = toyMaterial('glow', { edge: true, keep: 1 }), ringMat = toyMaterial('glow', { edge: true, keep: 1, thin: true });
  for (const [n, [g, k]] of Object.entries(SH)) { const m = new THREE.InstancedMesh(g, n === 'ring' ? ringMat : mat, k); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.setColorAt(0, c.set(0xffffff)); m.instanceColor.setUsage(THREE.DynamicDrawUsage); if (n === 'ring') g.setAttribute('aThin', new THREE.InstancedBufferAttribute(new Float32Array(k), 1).setUsage(THREE.DynamicDrawUsage)); m.count = 0; m.visible = false; m.frustumCulled = false; m.userData.noCast = true; m.name = 'toyFx-' + n; E.scene.add(m); M[n] = m; }
  // one piece. s = its size, life, delay, vel, g = gravity, drag, spin, face: 'cam' | 'up' | 'dir', grow: a ring's final size, sy = longer
  function add(shape, p, d, big = false) { if (live.length >= CAP[big ? 1 : 0]) return null; const b = pool.pop() || { p: new THREE.Vector3(), v: new THREE.Vector3(), ax: new THREE.Vector3(), c: new THREE.Color(), dir: new THREE.Vector3() };
    b.shape = shape; b.p.copy(p); b.v.set(0, 0, 0); if (d.off) b.p.add(d.off); if (d.vel) b.v.copy(d.vel); b.c.set(d.col ?? 0xffffff); b.t = -(d.delay || 0); b.life = d.life || 0.4; b.s = d.s || 0.2; b.sy = d.sy || 1; b.g = d.g || 0; b.drag = d.drag ?? 3; b.face = d.face || ''; b.grow = d.grow || 0; b.hold = d.hold ?? 0.25; b.spin = d.spin ?? 0; b.r0 = d.r0 ?? RND(0, TAU); b.floor = d.floor ?? null; b.spiral = d.spiral || null; if (d.dir) b.dir.copy(d.dir).normalize(); b.ax.set(RND(-1, 1), RND(-1, 1), RND(-1, 1)).normalize(); live.push(b); return b; }
  const N = (n) => Math.max(3, Math.round(n * (low ? 0.6 : 1))), out = (i, n, up, sp, j = 0.35) => { const a = i / n * TAU + RND(-j, j); return v.set(Math.cos(a) * sp, up, Math.sin(a) * sp); };
  const dirt = makeDirt(E, low), FX = { dirt, roost: (a, d, k) => dirt.roost(a, d, k), clods: (a, k) => dirt.clods(a, k), dustCloud: (a, k) => dirt.dustCloud(a, k), leaves: (a, d, k) => dirt.leaves(a, d, k), speedLines: (k) => dirt.speedLines(k),
    get count() { return live.length; }, meshes: M,
    dust(p, k = 1, col = [P.cream, 0xfbe6bd, P.sand]) { const n = N(5); for (let i = 0; i < n; i++) add('ball', p, { col: col[i % col.length], s: RND(0.16, 0.27) * k, life: 0.4, vel: out(i, n, RND(0.9, 1.7) * k, RND(1.1, 1.9) * k), drag: 4.5, hold: 0.1 }); },
    splash(p, k = 1, col = [0xffffff, 0x8fe9ff, P.sky]) { const n = N(8); add('ring', p, { col: 0xf2fdff, s: 0.35 * k, grow: 1.7 * k, life: 0.5, face: 'up', off: X.position.set(0, 0.06, 0) }); for (let i = 0; i < n; i++) add('drop', p, { col: col[i % 3], s: RND(0.13, 0.22) * k, life: 0.5, vel: out(i, n, RND(2.6, 4.4) * k, RND(1.2, 2.3) * k), g: 11, drag: 0.8, face: 'vel', hold: 0.45 }); },
    hit(p, k = 1) { add('star', p, { col: 0xffffff, s: 0.75 * k, life: 0.075, face: 'cam', hold: 1, r0: RND(-0.3, 0.3) }); const n = N(6); for (let i = 0; i < n; i++) { const a = i / n * TAU + RND(-0.3, 0.3); camDir(Math.cos(a), Math.sin(a)); add('chunk', p, { col: [P.gold, P.orange, 0xffffff][i % 3], s: RND(0.1, 0.17) * k, life: 0.3, delay: 0.03, vel: v.multiplyScalar(RND(3.2, 4.6) * k), drag: 5, spin: RND(-9, 9) }); } },
    // (22 Dec, the lead: it hid the trick. A short flash, then ring and stars BEHIND the place, seen from the lens: whoever takes the star stays in front of them)
    reward(p, k = 1) { add('star', p, { col: P.cream, s: 0.4 * k, life: 0.1, face: 'cam', hold: 0.6 }); E.camera.getWorldDirection(fw).multiplyScalar(0.35 + 0.9 * k); p = bp.copy(p).add(fw); add('ring', p, { col: P.gold, s: 0.35 * k, grow: 1.45 * k, life: 0.32, delay: 0.03, face: 'cam' }); const n = N(8); for (let i = 0; i < n; i++) { const a = i / n * TAU + 0.2; camDir(Math.cos(a), Math.sin(a)); add('star', p, { col: i % 2 ? P.cream : P.gold, s: RND(0.13, 0.2) * k, life: 0.42, delay: 0.03, vel: v.multiplyScalar(RND(4.4, 5.8) * k), drag: 4.2, face: 'cam', spin: RND(-5, 5), hold: 0.4 }); } },
    power(p, k = 1) { const n = N(10); for (let i = 0; i < n; i++) add('ball', p, { col: i % 2 ? P.violet : 0x5ff0ff, s: 0.15 * k, life: 0.6, delay: i * 0.02, spiral: { a: i / n * TAU * 2, r: 0.75 * k, up: 2.2 * k, w: 9 }, hold: 0.5 }); },
    ice(p, k = 1) { const n = N(6); for (let i = 0; i < n; i++) { const d = { col: i % 2 ? 0xffffff : 0xbfe8ff, s: RND(0.16, 0.26) * k, life: 0.5, vel: out(i, n, RND(1.8, 3) * k, RND(1.4, 2.2) * k).clone(), g: 7, drag: 1.4, face: 'vel', hold: 0.4 }; add('gem', p, d); add('gem2', p, d); } },
    appear(p, col = P.sky, k = 1) { add('column', p, { col: 0xffffff, s: 0.62 * k, sy: 3.6, life: 0.4, face: 'stand', hold: 0.15 }); add('ring', p, { col, s: 0.3 * k, grow: 1.5 * k, life: 0.5, face: 'up', off: X.position.set(0, 0.08, 0) }); },
    confetti(p, k = 1, n = 40) { const C5 = [P.gold, P.magenta, P.sky, P.lime, P.violet]; n = N(n); for (let i = 0; i < n; i++) add('chip', p, { col: C5[i % 5], s: RND(0.07, 0.12) * k, life: 2 * RND(0.8, 1.1), delay: RND(0, 0.12), vel: v.set(RND(-2.6, 2.6) * k, RND(4.5, 8) * k, RND(-2.6, 2.6) * k), g: 6.5, drag: 1.5, spin: RND(5, 11), hold: 0.75 }, true); },
    land(p, k = 1, kind = 'dust') { if (kind === 'splash') { FX.splash(p, 1.15 * k); return; } add('ring', p, { col: P.cream, s: 0.35 * k, grow: 1.45 * k, life: 0.35, face: 'up', off: X.position.set(0, 0.07, 0) }); FX.dust(p, k); },
    // the loops. dir = where he is going; the streaks hang in the air beside him, so his speed makes them fly past
    speed(p, dir, dt, k = 1) { spT -= dt; if (spT > 0) return; spT = low ? 0.1 : 0.06; q.setFromUnitVectors(v.set(0, 0, 1), X.position.copy(dir).normalize()); const a = RND(-0.5, Math.PI + 0.5), r = RND(1.5, 2.5) * k; v.set(Math.cos(a) * r, Math.sin(a) * r * 0.85 + 0.3, RND(5, 8)).applyQuaternion(q); add('streak', p, { col: Math.random() < 0.6 ? 0xffffff : 0xa9e4ff, s: 0.34 * k, sy: 2.6, life: 0.42, off: v, dir, face: 'dir', hold: 0.5 }); },
    fire(p, dt, k = 1) { fiT -= dt; if (fiT > 0) return; fiT = low ? 0.09 : 0.055; add('drop', p, { col: [P.gold, P.orange, P.coral][Math.random() * 3 | 0], s: RND(0.16, 0.26) * k, life: 0.42, vel: v.set(RND(-0.5, 0.5), RND(1.8, 2.8), RND(-0.5, 0.5)).multiplyScalar(k), drag: 1, hold: 0.1, face: 'vel' }); },
    // every shape and both programs once, small and far below, so the first burst costs no frame
    warm() { dirt.warm(); for (const n of Object.keys(M)) { const m = M[n]; X.position.set(0, -50, 0); X.scale.setScalar(0.01); X.updateMatrix(); m.setMatrixAt(0, X.matrix); m.count = 1; m.visible = true; } },
    clear() { dirt.clear(); while (live.length) pool.push(live.pop()); FX.update(0); },
    update(dt) {
      dirt.update(dt); const cq = E.camera.quaternion, cnt = {}; for (const n in M) cnt[n] = 0;
      for (let i = live.length - 1; i >= 0; i--) { const b = live[i]; b.t += dt; if (b.t >= b.life) { live[i] = live[live.length - 1]; live.pop(); pool.push(b); continue; } if (b.t < 0) continue;
        b.v.y -= b.g * dt; b.v.multiplyScalar(Math.exp(-b.drag * dt)); b.p.addScaledVector(b.v, dt); }
      for (const b of live) { if (b.t < 0) continue; const m = M[b.shape], j = cnt[b.shape]; if (j >= m.instanceMatrix.count) continue;
        const u = b.t / b.life, pop = Math.min(1, b.t / 0.045), f = u < b.hold ? 1 : 1 - Math.pow((u - b.hold) / (1 - b.hold), 1.6); let s = b.s * pop * f;
        X.position.copy(b.p); if (b.spiral) { const S = b.spiral, a = S.a + b.t * S.w; X.position.x += Math.cos(a) * S.r * (1 - u * 0.5); X.position.z += Math.sin(a) * S.r * (1 - u * 0.5); X.position.y += S.up * u; }
        if (b.shape === 'ring') { const e = 1 - Math.pow(1 - u, 3); s = b.s + (b.grow - b.s) * e; m.geometry.getAttribute('aThin').setX(j, Math.max(0, 1 - Math.pow(u, 1.5))); }
        if (b.face === 'cam') X.quaternion.copy(cq).multiply(q2.setFromAxisAngle(v.set(0, 0, 1), b.r0 * 0.3 + b.spin * b.t)); else if (b.face === 'up') X.quaternion.setFromAxisAngle(v.set(1, 0, 0), -Math.PI / 2); else if (b.face === 'dir') X.quaternion.setFromUnitVectors(UP, b.dir); else if (b.face === 'stand') X.quaternion.identity();
        else if (b.face === 'vel') X.quaternion.setFromUnitVectors(UP, v.copy(b.v).normalize()); else X.quaternion.setFromAxisAngle(b.ax, b.r0 + b.spin * b.t);
        if (b.shape === 'column') { X.scale.set(s, b.s * b.sy * Math.min(1, b.t / 0.1), s); X.position.y += X.scale.y / 2; } else X.scale.set(s, s * b.sy, s);
        X.updateMatrix(); m.setMatrixAt(j, X.matrix); m.setColorAt(j, b.c); cnt[b.shape] = j + 1; }
      for (const n in M) { const m = M[n], k = cnt[n]; if (!k && !m.count) { m.visible = false; continue; } m.count = k; m.visible = k > 0; if (k) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; if (n === 'ring') m.geometry.getAttribute('aThin').needsUpdate = true; } }
    },
  };
  let spT = 0, fiT = 0; const fw = new THREE.Vector3(), bp = new THREE.Vector3();
  function camDir(x, y) { return v.set(x, y, 0).applyQuaternion(E.camera.quaternion); }
  return FX;
}

// ---------- DIRT (22 Dec 2026, Michal: "make it extreme"): real earth instead of cream balls. Sharp little clods and stones that fly in an arc and bounce once, whirled-up leaves,
// flat torn dust that opens and is gone in half a second, streaks at the edges of the picture. All in earth colours, lit by the same sun as the trail.
// They sit on the FX object of makeToyFx, so the game needs nothing new (three draw calls while something flies, one more for the streaks):
//   FX.roost(at, dir, k)     every frame in a bend or a skid: earth thrown off the back wheel. at = where the tyre touches, dir = the way it flies (world, backwards and outwards), k 0..1
//   FX.clods(at, k)          a landing or a knock: clods and stones all round, a flat ring of dust     k 1 = a normal jump, 1.8 = the big one
//   FX.dustCloud(at, k)      a crash: a big cloud that hangs for a second, with clods in it
//   FX.leaves(at, dir, k)    leaves whirled up as he shoots past or lands beside the trail
//   FX.speedLines(k)         every frame, 0..1: pale streaks fly out along the edges; the middle stays free
const EARTH = [0x6b4429, 0x8a5a3a, 0xa8744a, 0x54382a, 0x7d7f8c], LEAVES = [0x5f7f2c, 0x9a6f2a, 0x3f6f35, 0xb0652a];
function makeDirt(E, low) {
  const NC = low ? 60 : 150, NL = low ? 14 : 36, ND = low ? 12 : 30, X = new THREE.Object3D(), c = new THREE.Color(), d = new THREE.Vector3(), side = new THREE.Vector3(); let dt = 1 / 60, wall = performance.now();
  // a clod: a dented lump with crisp facets (20 triangles). A leaf: a folded diamond (2 triangles, seen from both sides)
  const cg = new THREE.IcosahedronGeometry(1, 0), p = cg.getAttribute('position'), h = (x, y, z) => { const s = Math.sin(x * 12.99 + y * 78.23 + z * 37.72) * 43758.5; return s - Math.floor(s); }; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 0.7 + 0.5 * h(Math.round(x * 50), Math.round(y * 50), Math.round(z * 50)); p.setXYZ(i, x * k * 1.15, y * k * 0.85, z * k); } cg.computeVertexNormals();
  const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -1, 0.5, 0.22, 0, 0, 0, 1, -0.5, 0.22, 0], 3)); lg.setIndex([0, 2, 1, 0, 3, 2]); lg.computeVertexNormals();
  const inst = (g, m, n, name) => { const im = new THREE.InstancedMesh(g, m, n); im.setColorAt(0, c.set(0xffffff)); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.instanceColor.setUsage(THREE.DynamicDrawUsage); im.count = 0; im.visible = false; im.frustumCulled = false; im.userData.noCast = true; im.name = 'toyDirt-' + name; E.scene.add(im); return im; };
  const clod = inst(cg, toyMaterial('stone', { rim: 0, cap: 0 }), NC, 'clods'), leaf = inst(lg, toyMaterial('cloth', { rim: 0.1, cap: 0, side: THREE.DoubleSide }), NL, 'leaves');
  // the dust: four torn puffs on one picture, red = how much light, alpha = how thick
  const T = 256, cv = document.createElement('canvas'); cv.width = cv.height = T; const g = cv.getContext('2d'); let sd = 5; const rs = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
  for (let k = 0; k < 4; k++) { const ox = (k % 2) * 128 + 64, oy = (k >> 1) * 128 + 64; g.save(); g.beginPath(); g.rect(ox - 63, oy - 63, 126, 126); g.clip(); for (let i = 0; i < 34; i++) { const a = rs() * 6.283, r = Math.pow(rs(), 0.7) * 36, x = ox + Math.cos(a) * r * 1.2, y = oy + Math.sin(a) * r * 0.8, q = 8 + rs() * 19 * (1 - r / 60), li = Math.round(120 + 120 * Math.max(0, Math.min(1, 0.5 - (y - oy) / 70 + (rs() - 0.5) * 0.5))), G = g.createRadialGradient(x, y, 0, x, y, q); G.addColorStop(0, `rgba(${li},0,0,.5)`); G.addColorStop(0.6, `rgba(${li},0,0,.3)`); G.addColorStop(1, `rgba(${li},0,0,0)`); g.fillStyle = G; g.beginPath(); g.arc(x, y, q, 0, 7); g.fill(); } g.restore(); }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.NoColorSpace; const dg = new THREE.InstancedBufferGeometry(); dg.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); dg.setIndex([0, 1, 2, 0, 2, 3]); const at = (n) => new THREE.InstancedBufferAttribute(new Float32Array(ND * n), n).setUsage(THREE.DynamicDrawUsage), aP = at(3), aS = at(4), aC = at(3); dg.setAttribute('aP', aP); dg.setAttribute('aS', aS); dg.setAttribute('aC', aC); dg.instanceCount = 0;
  const dust = new THREE.Mesh(dg, new THREE.ShaderMaterial({ uniforms: { t: { value: tex }, uSun: LIGHT.uSunC }, transparent: true, depthWrite: false,
    vertexShader: 'attribute vec3 aP, aC; attribute vec4 aS; varying vec2 vU; varying vec3 vC; varying float vA, vT; void main() { vec4 m = viewMatrix * vec4(aP, 1.0); float s = sin(aS.z), c = cos(aS.z); m.xy += vec2(position.x * c - position.y * s, position.x * s + position.y * c) * aS.x * vec2(1.25, 0.85); float vr = floor(aS.w); vT = fract(aS.w); vU = (position.xy * 0.49 + 0.5) * 0.5 + vec2(mod(vr, 2.0), floor(vr * 0.5)) * 0.5; vC = aC; vA = aS.y * smoothstep(0.8 + aS.x * 0.5, 1.8 + aS.x * 1.6, -m.z); gl_Position = projectionMatrix * m; }',
    fragmentShader: 'uniform sampler2D t; uniform vec3 uSun; varying vec2 vU; varying vec3 vC; varying float vA, vT; void main() { vec4 k = texture2D(t, vU); float th = mix(0.16, 0.92, vT * vT); gl_FragColor = vec4(vC * mix(vec3(0.5, 0.45, 0.58), uSun * 1.32, smoothstep(0.42, 0.95, k.r)), smoothstep(th, th + 0.16, k.a) * vA); if (gl_FragColor.a < 0.01) discard;\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' })); dust.frustumCulled = false; dust.userData.noCast = true; dust.renderOrder = 4; dust.visible = false; dust.name = 'toyDirt-dust'; E.scene.add(dust);
  // the streaks at the edges, drawn straight onto the picture
  const NS = low ? 22 : 40, sg = new THREE.InstancedBufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0], 3)); sg.setIndex([0, 1, 2, 0, 2, 3]); sg.setAttribute('aL', new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: NS }, (_, i) => [(i + 0.5 * (i % 2)) / NS * TAU + RND(-0.08, 0.08), Math.random(), RND(0.6, 1.4), RND(0.7, 1.5)]).flat()), 4)); sg.instanceCount = NS;
  const SU = { uT: { value: 0 }, uK: { value: 0 }, uAs: { value: 1 }, uCol: { value: new THREE.Color(0xfff0d4) } }, streak = new THREE.Mesh(sg, new THREE.ShaderMaterial({ uniforms: SU, transparent: true, depthTest: false, depthWrite: false,
    vertexShader: 'attribute vec4 aL; uniform float uT, uK, uAs; varying float vA; void main() { float f = fract(uT * aL.w + aL.y), head = mix(0.72, 1.95, f), len = (0.16 + 0.42 * f) * (0.6 + 0.6 * uK), r = head - len * (1.0 - position.x); vec2 d = vec2(cos(aL.x), sin(aL.x)), n = normalize(vec2(-d.y / uAs, d.x * uAs)); vec2 q = d * r + vec2(n.x / max(uAs, 0.6), n.y) * position.y * 0.0068 * aL.z * (0.35 + f) * position.x; vA = uK * smoothstep(0.0, 0.22, f) * position.x * position.x * 0.62; gl_Position = vec4(q, 0.0, 1.0); }',
    fragmentShader: 'uniform vec3 uCol; varying float vA; void main() { gl_FragColor = vec4(uCol, vA);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' })); streak.frustumCulled = false; streak.userData.noCast = true; streak.renderOrder = 900; streak.visible = false; streak.name = 'toyDirt-streaks'; E.scene.add(streak); let want = 0, rc = 0, rd = 0;
  // ---- the pieces
  const P = [], L = [], D = [], piece = (A, max, at, v, s, life, col, floor) => { if (A.length >= max) A.shift(); A.push({ x: at.x, y: at.y, z: at.z, vx: v.x, vy: v.y, vz: v.z, s, t: 0, life, col, ax: RND(-1, 1), ay: RND(-1, 1), az: RND(-1, 1), r: RND(0, TAU), w: RND(-16, 16), floor, n: 0, ph: RND(0, TAU) }); };
  const puff = (at, v, s0, s1, life, a, col) => { if (D.length >= ND) D.shift(); D.push({ x: at.x, y: at.y, z: at.z, vx: v.x, vy: v.y, vz: v.z, s0, s1, life, a, t: 0, col, f: at.y - 0.12, r: RND(-0.5, 0.5), w: RND(-0.5, 0.5), k: Math.random() * 4 | 0 }); }, V = { x: 0, y: 0, z: 0 }, set = (x, y, z) => { V.x = x; V.y = y; V.z = z; return V; }, A3 = { x: 0, y: 0, z: 0 }, near = (at, r, y = 0) => { A3.x = at.x + RND(-r, r); A3.y = at.y + y; A3.z = at.z + RND(-r, r); return A3; };
  const earth = () => EARTH[Math.random() * (Math.random() < 0.18 ? 5 : 4) | 0], DUST = [0xd3aa7c, 0xc2966a, 0xb08458], dustC = () => DUST[Math.random() * 3 | 0];
  return { meshes: { clod, leaf, dust, streak }, get count() { return P.length + L.length + D.length; },
    roost(at, dir, k = 1) { k = Math.max(0, Math.min(1.5, k)); if (k < 0.02) return; d.copy(dir).setY(0); if (d.lengthSq() < 1e-6) return; d.normalize(); side.set(-d.z, 0, d.x); rc += dt * (low ? 75 : 170) * k; rd += dt * (low ? 11 : 24) * k;
      while (rc >= 1) { rc--; const f = RND(3.2, 7.4) * (0.55 + 0.45 * k), s = RND(-1.3, 1.3); piece(P, NC, near(at, 0.06, 0.05), set(d.x * f + side.x * s, RND(1.4, 4.8) * (0.55 + 0.45 * k), d.z * f + side.z * s), RND(0.01, 0.034) * (0.8 + 0.3 * k) * (Math.random() < 0.1 ? 1.7 : 1), RND(0.45, 0.7), earth(), at.y); }
      while (rd >= 1) { rd--; const f = RND(1.6, 3.2); puff(near(at, 0.1, 0.12), set(d.x * f, RND(0.5, 1.1), d.z * f), 0.14, RND(0.42, 0.72) * (0.6 + 0.4 * k), RND(0.32, 0.5), 0.62, dustC()); } },
    clods(at, k = 1) { const n = Math.round((low ? 16 : 34) * Math.min(1.8, k)); for (let i = 0; i < n; i++) { const a = RND(0, TAU), f = RND(1.4, 4.6) * (0.7 + 0.35 * k); piece(P, NC, near(at, 0.15, 0.04), set(Math.cos(a) * f, RND(1.8, 5) * (0.7 + 0.3 * k), Math.sin(a) * f), RND(0.014, 0.055) * (0.8 + 0.25 * k), RND(0.5, 0.85), earth(), at.y); }
      const m = low ? 5 : 9; for (let i = 0; i < m; i++) { const a = i / m * TAU + RND(-0.25, 0.25), f = RND(2.2, 3.6) * (0.75 + 0.3 * k); puff(near(at, 0.1, 0.14), set(Math.cos(a) * f, RND(0.25, 0.7), Math.sin(a) * f), 0.2 * k, RND(0.55, 0.9) * k, RND(0.4, 0.6), 0.7, dustC()); } },
    dustCloud(at, k = 1) { const m = Math.round((low ? 8 : 15) * Math.min(1.4, k)); for (let i = 0; i < m; i++) { const a = (i + RND(0, 0.8)) / m * TAU, f = RND(1.4, 3.2), g = RND(0.3, 0.6) * k, p = near(at, 0.1, RND(0.05, 0.3)); p.x += Math.cos(a) * g; p.z += Math.sin(a) * g; puff(p, set(Math.cos(a) * f, RND(0.2, 0.9), Math.sin(a) * f), RND(0.24, 0.42) * k, RND(0.55, 0.95) * k, RND(0.6, 1.15), 0.7, dustC()); }   /* (a ring that rolls outwards: he stays in sight in the middle) */ this.clods(at, 0.7 * k); },
    leaves(at, dir, k = 1) { const n = Math.round((low ? 5 : 11) * k); d.copy(dir || set(0, 0, 0)); for (let i = 0; i < n; i++) piece(L, NL, near(at, 0.7, RND(0.05, 0.3)), set(d.x * RND(0.5, 2.5) + RND(-1.6, 1.6), RND(1.6, 4), d.z * RND(0.5, 2.5) + RND(-1.6, 1.6)), RND(0.06, 0.11), RND(0.9, 1.6), LEAVES[Math.random() * 4 | 0], at.y); },
    speedLines(k = 0) { want = Math.max(0, Math.min(1, k)); },
    warm() { X.position.set(0, -50, 0); X.scale.setScalar(0.01); X.updateMatrix(); for (const m of [clod, leaf]) { m.setMatrixAt(0, X.matrix); m.count = 1; m.visible = true; } dg.instanceCount = 1; aP.setXYZ(0, 0, -50, 0); dust.visible = true; SU.uK.value = 0.001; streak.visible = true; },
    clear() { P.length = L.length = D.length = 0; want = SU.uK.value = rc = rd = 0; },
    update(t) {
      dt = Math.min(0.05, t); const w = performance.now(), real = Math.min(0.1, (w - wall) / 1000); wall = w;
      const step = (A, m, g, drag, flutter) => { let j = 0; for (let i = 0; i < A.length; i++) { const b = A[i]; b.t += dt; if (b.t >= b.life) continue; b.vy -= g * dt; const q = Math.exp(-drag * dt); b.vx *= q; b.vz *= q; if (flutter) { b.vy = Math.max(b.vy, -1.1); b.vx += Math.sin(b.t * 9 + b.ph) * 5 * dt; b.vz += Math.cos(b.t * 7 + b.ph) * 5 * dt; } b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; if (b.y < b.floor + b.s * 0.5 && b.vy < 0) { b.y = b.floor + b.s * 0.5; if (b.n++) { b.vx *= 0.3; b.vz *= 0.3; b.vy = 0; b.w *= 0.2; } else { b.vy *= -0.32; b.vx *= 0.6; b.vz *= 0.6; } }
          const u = b.t / b.life, s = b.s * Math.min(1, b.t / 0.03) * (u < 0.72 ? 1 : 1 - (u - 0.72) / 0.28); X.position.set(b.x, b.y, b.z); X.quaternion.setFromAxisAngle(d.set(b.ax, b.ay, b.az).normalize(), b.r + b.w * b.t); X.scale.setScalar(Math.max(0.0001, s)); X.updateMatrix(); m.setMatrixAt(j, X.matrix); m.setColorAt(j, c.set(b.col)); A[j++] = b; }
        A.length = j; m.count = j; m.visible = j > 0; if (j) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; } };
      step(P, clod, 13, 0.5, false); step(L, leaf, 5, 1.6, true);
      let j = 0; for (let i = 0; i < D.length; i++) { const b = D[i]; b.t += dt; if (b.t >= b.life) continue; const q = Math.exp(-3.4 * dt); b.vx *= q; b.vz *= q; b.vy *= q; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; const u = b.t / b.life, sz = b.s0 + (b.s1 - b.s0) * (1 - Math.pow(1 - u, 2.4)); aP.setXYZ(j, b.x, Math.max(b.y, b.f + sz * 0.62), b.z); aS.setXYZW(j, sz, b.a * Math.min(1, b.t / 0.03), b.r + b.w * b.t, b.k + u * 0.99); c.set(b.col); aC.setXYZ(j, c.r, c.g, c.b); D[j++] = b; }
      D.length = j; dg.instanceCount = j; dust.visible = j > 0; if (j) aP.needsUpdate = aS.needsUpdate = aC.needsUpdate = true;
      SU.uK.value += (want - SU.uK.value) * Math.min(1, real * 7); SU.uT.value += real * (0.9 + 1.5 * SU.uK.value); SU.uAs.value = E.camera.aspect; streak.visible = SU.uK.value > 0.02;
    } };
}

// Soft beams of sunlight between the trees (22 Dec, for the pine wood): a few wide, pale strips that stand in the sun's direction and always turn to the lens. One draw call,
// 2 triangles each, nothing on Low (it gives an empty helper back there, so the game needs no test). They fade out near the lens, far away, at the foot and at the top.
//   const BM = makeBeams(E, [{ x, y, z, w: 1.6, h: 11 }, …]);     // y = the ground there; few of them, beside the trail, never on it: 5 or 6 in sight are enough
//   BM.update(dt);                                                // every frame; BM.k = 0 .. 1 to fade them all (0 = not drawn)
export function makeBeams(E, places, o = {}) {
  const n = places.length; if (!n || (o.low ?? (E.Q && E.Q.level === 'low'))) return { mesh: null, k: 0, update() {}, dispose() {} };
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n;
  g.setAttribute('aAt', new THREE.InstancedBufferAttribute(new Float32Array(places.flatMap((p) => [p.x, p.y || 0, p.z])), 3)); g.setAttribute('aWh', new THREE.InstancedBufferAttribute(new Float32Array(places.flatMap((p, i) => [p.w || 1.6, p.h || 11, (i * 2.399) % 6.283])), 3));
  const U = { uSun: { value: new THREE.Vector3(0.3, 0.9, 0.3) }, uT: { value: 0 }, uK: { value: o.k ?? 0.55 }, uCol: { value: new THREE.Color(o.color ?? 0xffe9b4) } }, m = new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true,
    vertexShader: 'attribute vec3 aAt, aWh; uniform vec3 uSun; varying vec2 vU; varying float vA, vP; void main() { vP = aWh.z; vec3 mid = aAt + uSun * aWh.y * 0.4, to = cameraPosition - mid; vec3 side = normalize(cross(uSun, to)); vec3 p = aAt + uSun * aWh.y * position.y + side * aWh.x * position.x * (1.0 - 0.38 * position.y); float d = length(to); vA = smoothstep(5.0, 13.0, d) * (1.0 - smoothstep(48.0, 85.0, d)); vU = vec2(position.x * 2.0, position.y); vA *= 0.8 + 0.2 * sin(aWh.z); gl_Position = vA < 0.004 ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * viewMatrix * vec4(p, 1.0); }',
    fragmentShader: 'uniform vec3 uCol; uniform float uK, uT; varying vec2 vU; varying float vA, vP; void main() { float e = 1.0 - vU.x * vU.x; float a = e * e * smoothstep(0.0, 0.16, vU.y) * (1.0 - smoothstep(0.55, 1.0, vU.y)) * vA * uK * (0.88 + 0.12 * sin(uT * 0.7 + vU.x * 2.0)); a = min(0.8, a * 1.7 * (0.62 + 0.38 * sin(vU.x * 8.0 + vP) * sin(vU.x * 3.1 + vP * 2.0 + uT * 0.15))); gl_FragColor = vec4(uCol, a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 5; mesh.userData.noCast = true; mesh.name = 'toyBeams'; E.scene.add(mesh); const base = U.uK.value;
  return { mesh, k: 1, update(dt) { U.uT.value += dt; U.uK.value = base * this.k; mesh.visible = this.k > 0.01; if (E.sun) U.uSun.value.copy(E.sun.position).sub(E.sun.target.position).normalize(); if (U.uSun.value.y < 0.3) U.uSun.value.set(0.3, 0.9, 0.3).normalize(); }, dispose() { E.scene.remove(mesh); g.dispose(); m.dispose(); } };
}

// the body's squash and stretch (the guide, page 25): 15 to 20% flatter on landing, 10 to 15% longer with speed, wider or thinner so the volume stays, 0.25 s to settle.
// axis = which local axis is "along the ride" for the stretch. Put it on a group whose origin is at the feet (or the keel)
export function makeSquash(obj, o = {}) {
  const ax = o.axis || 'z', K = 380, D = 24, base = obj.scale.clone(); let x = 0, vel = 0, sp = 0, spT = 0;   // (x: + = flat, - = tall)
  return { land(k = 1) { vel += 4.6 * Math.min(1.3, k); }, jump(k = 1) { vel -= 2.6 * k; }, speed(v) { spT = Math.max(0, Math.min(1, v)); }, get value() { return x; },
    update(dt) { const n = Math.max(1, Math.ceil(dt / 0.008)), h = dt / n; for (let i = 0; i < n; i++) { vel += (-K * x - D * vel) * h; x += vel * h; } x = Math.max(-0.2, Math.min(0.24, x)); sp += (spT - sp) * Math.min(1, dt * 7);
      const y = 1 - x, w = 1 / Math.sqrt(y), L = 1 + 0.12 * sp, t = 1 / Math.sqrt(L); obj.scale.set(base.x * w * (ax === 'x' ? L : t), base.y * y * t, base.z * w * (ax === 'z' ? L : t)); } };
}
