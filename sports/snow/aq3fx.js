// AQUA ISLANDS, second round (23 Dec 2026, C1): everything the water throws up, in the new style: torn foam and flat thick drops (Paddling's, pd2spray.js), no white balls, no smooth rings.
//   const FX = makeAquaFx(E, { low });   FX.update(dt, rdt)
//   FX.ride({ x, y, z, fx, fz, rx, rz, v, lean, turbo, k }, dt)   a jet ski on the water: the jet behind, the bow's two wings, the fan of a hard turn (k = how much: 1 himself, 0.5 a rival)
//   FX.land(x, z, fx, fz, k)      he comes down: a crown of torn water, two wings, rings          FX.spray(p, n, vx, vy, vz, spread, size)   loose drops
//   FX.wake(N, w0, w1)            the trail behind a jet ski: { update(t, x, z, rx, rz, on), reset() }; it breaks off where he leaves the water
import { makeSpray } from './pd2spray.js?v=1';
import { detail } from './pd2water.js?v=1';

export function makeAquaFx(E, { low = false } = {}) {
  const { THREE } = E, R = (a, b) => a + Math.random() * (b - a), U = { uT: { value: 0 }, tDet: { value: detail(THREE) }, tMap: { value: null }, uBox: { value: new THREE.Vector4() }, uBig: { value: new THREE.Vector4() }, uB: { value: [] } };
  // (the river is flat: no waves, no hulls to keep the foam out of)
  const W = { U, glsl: 'uniform float uT; vec4 pdMap(vec2 p) { return vec4(0.0); } float pdWave(vec2 p, float r) { return 0.0; }', hull: 'bool inBoat(vec2 p) { return false; }' }, SP = makeSpray(E, W, { low });
  // ---- the trails: one material for all
  const mat = new THREE.ShaderMaterial({ fog: true, side: THREE.DoubleSide, uniforms: { tDet: U.tDet, uT: U.uT, ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog) }, vertexShader: `attribute vec4 aW; varying vec4 vW;
    #include <fog_pars_vertex>
    void main() { vW = aW; vec4 mvPosition = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mvPosition;
      #include <fog_vertex>
    }`, fragmentShader: `varying vec4 vW; uniform sampler2D tDet; uniform float uT;
    #include <common>
    #include <fog_pars_fragment>
    void main() { float x = vW.x, ax = abs(x), ag = vW.z, on = vW.w; if (on < 0.04) discard; vec2 q = vec2(x * (0.16 + 0.5 * ag), vW.y * 0.11); float n = texture2D(tDet, q).g, m = texture2D(tDet, q * 2.7 + 0.37).g, b = texture2D(tDet, q * 0.6 + vec2(0.0, uT * 0.02)).b - 0.5;
      float core = 1.0 - smoothstep(0.08, 0.5 - 0.25 * ag, ax), arm = 1.0 - smoothstep(0.0, 0.3, abs(ax - 0.72 + 0.35 * b)), d = max(core * (1.05 - 1.25 * ag), arm * (0.98 - 0.72 * ag)) * min(1.0, on * 1.6);      // (a full middle that goes first, and the two arms of the V)
      float k = d - (0.2 + 0.62 * n + 0.22 * m) * (0.62 + 0.55 * ag) - smoothstep(0.86, 1.0, ax) - smoothstep(0.72, 1.0, ag); if (k < 0.0) discard; gl_FragColor = vec4(mix(vec3(0.62, 0.91, 0.97), vec3(0.97, 1.0, 1.0), step(0.09 + 0.1 * ag, k)), 1.0);
      #include <colorspace_fragment>
      #include <fog_fragment>
    }` });
  const wake = (N, w0, w1, life = 1.7) => { const C = 2, pos = new Float32Array(N * C * 3), aw = new Float32Array(N * C * 4), I = [], H = []; for (let i = 0; i < N - 1; i++) { const a = i * 2; I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('aW', new THREE.BufferAttribute(aw, 4).setUsage(THREE.DynamicDrawUsage)); g.setIndex(I); const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.userData.noCast = true; mesh.name = 'aqWake'; E.scene.add(mesh); let along = 0;
    return { mesh, reset() { H.length = 0; }, update(t, x, z, rx, rz, on) { const p = H[1], st = p ? Math.hypot(x - p.x, z - p.z) : 0; if (st > 5) H.length = 0; const add = H.length < 2 || st > 0.9; if (add && p) along += st; const h = { x, z, rx, rz, on, t, v: along + (add ? 0 : st) }; if (add) H.unshift(h); else H[0] = h; if (H.length > N) H.length = N;
      let live = 0; for (let i = 0; i < N; i++) { const q = H[Math.min(i, H.length - 1)], ag = Math.min(1, (t - q.t) / life), w = (w0 + (w1 - w0) * Math.pow(ag, 0.7)) / 2 * Math.min(1.35, q.on || 1), o = i < H.length && ag < 1 ? q.on : 0; if (o > 0) live = i + 2; pos.set([q.x - q.rx * w, 0.05, q.z - q.rz * w, q.x + q.rx * w, 0.05, q.z + q.rz * w], i * 6); aw.set([-1, q.v, ag, o, 1, q.v, ag, o], i * 8); }
      g.setDrawRange(0, Math.max(0, Math.min(N - 1, live)) * 6); mesh.visible = live > 1; g.attributes.position.needsUpdate = g.attributes.aW.needsUpdate = true; } }; };

  const FX = { SP, U, wake,
    spray(p, n, vx = 0, vy = 1, vz = 0, spread = 1, size = 0.13) { for (let i = 0; i < n; i++) SP.drop(p.x + R(-0.14, 0.14), p.y, p.z + R(-0.14, 0.14), vx + R(-0.5, 0.5) * spread, vy * R(0.6, 1.25) + R(0, 0.35) * spread, vz + R(-0.5, 0.5) * spread, size * R(0.6, 1.25), R(0.45, 0.8)); },
    ride(r, dt) { const k = r.k ?? 1, v = Math.min(1.4, r.v / 16), S = r.S; if (dt <= 0 || v < 0.15) return; const { x, y, z, fx, fz, rx, rz } = r;
      // the jet: a tail of torn water, higher and longer in a turbo
      S.j = (S.j || 0) + dt * (r.turbo ? 26 : 13) * v * k; while (S.j > 1) { S.j -= 1; const q = (r.turbo ? 1.35 : 0.8) * R(0.75, 1.2), o = R(-0.12, 0.12); SP.sheet(x - fx * 0.86 + rx * o, y - 0.02, z - fz * 0.86 + rz * o, 0.34 * q, 0.62 * q, R(0.3, 0.44), -fx * 1.1 * q, -fz * 1.1 * q); if (Math.random() < 0.7 * k) SP.drop(x - fx * 0.9, y + 0.12, z - fz * 0.9, fx * r.v * 0.35 + rx * R(-1, 1), (r.turbo ? 3.4 : 1.9) * R(0.7, 1.2), fz * r.v * 0.35 + rz * R(-1, 1), R(0.09, 0.17), R(0.4, 0.7)); }
      // the bow's two wings
      S.b = (S.b || 0) + dt * 15 * v * k; while (S.b > 1) { S.b -= 1; const s = S.s = -(S.s || 1), q = R(0.75, 1.15) * (0.75 + 0.35 * v); SP.sheet(x + fx * 0.42 + rx * s * 0.24, y - 0.04, z + fz * 0.42 + rz * s * 0.24, 0.26 * q, 0.34 * q, R(0.26, 0.38), rx * s * 0.5 - fx * 0.25, rz * s * 0.5 - fz * 0.25); }
      // a hard turn: a fan to the outside
      const t = Math.abs(r.lean) - 0.3; if (t > 0) { const o = -Math.sign(r.lean), f = Math.min(1, t / 0.6); S.f = (S.f || 0) + dt * (10 + 26 * f) * k; while (S.f > 1) { S.f -= 1; const a = R(-0.7, 0.35), q = (0.7 + 0.75 * f) * R(0.8, 1.2); SP.sheet(x + fx * a + rx * o * 0.3, y - 0.03, z + fz * a + rz * o * 0.3, 0.46 * q, 0.78 * q, R(0.36, 0.52), rx * o * (0.9 + 0.7 * f) - fx * 0.3, rz * o * (0.9 + 0.7 * f) - fz * 0.3); SP.drop(x + fx * a + rx * o * 0.4, y + 0.1, z + fz * a + rz * o * 0.4, rx * o * R(2, 4.4) + fx * r.v * 0.4, R(1.6, 3.4), rz * o * R(2, 4.4) + fz * r.v * 0.4, R(0.1, 0.2), R(0.5, 0.85)); } } else S.f = 0; },
    land(x, z, fx, fz, k = 1) { const rx = -fz, rz = fx, n = Math.round((low ? 22 : 48) * k); for (let i = 0; i < n; i++) { const s = i % 2 ? 1 : -1, a = R(1.4, 4.6) * (0.6 + 0.4 * k); SP.drop(x + rx * s * R(0.1, 0.5) + fx * R(-0.6, 0.6), 0.08, z + rz * s * R(0.1, 0.5) + fz * R(-0.6, 0.6), rx * s * a + fx * R(2, 9), R(2.6, 6.2) * (0.6 + 0.4 * k), rz * s * a + fz * R(2, 9), R(0.11, 0.25), R(0.65, 1.1), R(0, 0.05)); }
      for (let i = 0; i < (low ? 6 : 10); i++) { const s = i % 2 ? 1 : -1, a = -0.7 + (i >> 1) * 0.45, w = R(0.7, 1.05) * (0.6 + 0.4 * k), l = R(0.6, 1.2); SP.sheet(x + fx * a + rx * s * 0.42, -0.06, z + fz * a + rz * s * 0.42, w, w * R(1.3, 1.75), R(0.55, 0.85), rx * s * l + fx * 1.4, rz * s * l + fz * 1.4, 0.015 * i); } SP.ring(x, z, 0.5, 3.4 * k, 1.1); SP.ring(x + fx * 0.8, z + fz * 0.8, 0.3, 2.2 * k, 0.8); },
    lens(k) { SP.lens(k); }, clear() { SP.clear(); },
    update(dt, rdt) { U.uT.value += dt; SP.update(rdt); } };
  return FX;
}
