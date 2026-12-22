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
import { PALETTE as P, toyMaterial, roundBox } from './toykit.js?v=1';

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
  const FX = {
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
    warm() { for (const n of Object.keys(M)) { const m = M[n]; X.position.set(0, -50, 0); X.scale.setScalar(0.01); X.updateMatrix(); m.setMatrixAt(0, X.matrix); m.count = 1; m.visible = true; } },
    clear() { while (live.length) pool.push(live.pop()); FX.update(0); },
    update(dt) {
      const cq = E.camera.quaternion, cnt = {}; for (const n in M) cnt[n] = 0;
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

// Soft beams of sunlight between the trees (22 Dec, for the pine wood): a few wide, pale strips that stand in the sun's direction and always turn to the lens. One draw call,
// 2 triangles each, nothing on Low (it gives an empty helper back there, so the game needs no test). They fade out near the lens, far away, at the foot and at the top.
//   const BM = makeBeams(E, [{ x, y, z, w: 1.6, h: 11 }, …]);     // y = the ground there; few of them, beside the trail, never on it: 5 or 6 in sight are enough
//   BM.update(dt);                                                // every frame; BM.k = 0 .. 1 to fade them all (0 = not drawn)
export function makeBeams(E, places, o = {}) {
  const n = places.length; if (!n || (o.low ?? (E.Q && E.Q.level === 'low'))) return { mesh: null, k: 0, update() {}, dispose() {} };
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n;
  g.setAttribute('aAt', new THREE.InstancedBufferAttribute(new Float32Array(places.flatMap((p) => [p.x, p.y || 0, p.z])), 3)); g.setAttribute('aWh', new THREE.InstancedBufferAttribute(new Float32Array(places.flatMap((p, i) => [p.w || 1.6, p.h || 11, (i * 2.399) % 6.283])), 3));
  const U = { uSun: { value: new THREE.Vector3(0.3, 0.9, 0.3) }, uT: { value: 0 }, uK: { value: o.k ?? 0.55 }, uCol: { value: new THREE.Color(o.color ?? 0xfff3cf) } }, m = new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true,
    vertexShader: 'attribute vec3 aAt, aWh; uniform vec3 uSun; varying vec2 vU; varying float vA; void main() { vec3 mid = aAt + uSun * aWh.y * 0.4, to = cameraPosition - mid; vec3 side = normalize(cross(uSun, to)); vec3 p = aAt + uSun * aWh.y * position.y + side * aWh.x * position.x * (1.0 - 0.38 * position.y); float d = length(to); vA = smoothstep(5.0, 13.0, d) * (1.0 - smoothstep(48.0, 85.0, d)); vU = vec2(position.x * 2.0, position.y); vA *= 0.8 + 0.2 * sin(aWh.z); gl_Position = vA < 0.004 ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * viewMatrix * vec4(p, 1.0); }',
    fragmentShader: 'uniform vec3 uCol; uniform float uK, uT; varying vec2 vU; varying float vA; void main() { float e = 1.0 - vU.x * vU.x; float a = e * e * smoothstep(0.0, 0.16, vU.y) * (1.0 - smoothstep(0.55, 1.0, vU.y)) * vA * uK * (0.88 + 0.12 * sin(uT * 0.7 + vU.x * 2.0)); gl_FragColor = vec4(uCol, a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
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
