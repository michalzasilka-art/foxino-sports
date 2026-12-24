// FUTURE KIT · fireworks for a big moment (Coder 1, 24 Dec 2026). All sparks of all rockets are ONE drawing of points: no triangles, no pictures, nothing to load, and the graphics chip moves them itself.
//   const W = makeFireworks({ low });  scene.add(W.mesh)
//   W.fire(from, to, { color, color2, size, kind: 'ball' | 'ring' | 'star' | 'willow', rise })      from = where the rocket starts (null: it opens at once), size = metres of the open flower, rise = seconds of its way up (0.9)
//   W.update(dt)                                     once in every picture (time stands still in a pause)
//   W.busy                                           true while one is in the sky          W.clear()
// Up to MANY rockets at once (the oldest one gives its place away). They shine before a dark sky and stay readable before a bright one.
import * as THREE from '/penalty/lib/three.module.min.js';
const MANY = 14, KIND = { ball: 0, ring: 1, star: 2, willow: 3 };
const VS = `attribute vec4 a; attribute float b; uniform vec4 uAt[${MANY}], uFrom[${MANY}], uC[${MANY}], uD[${MANY}]; uniform float uPx; varying vec3 vC; varying float vA;
void main() { int i = int(b + 0.5); vec4 at = uAt[i], fr = uFrom[i], c = uC[i], d = uD[i]; float t = at.w, rise = fr.w, kind = d.w, s = a.w, size = c.w; vec3 p; float px = 0.0; vA = 0.0; vC = c.rgb;
  if (t >= 0.0 && t < rise) { float n = fract(s * 7.31), u = t - n * 0.34 * step(0.06, s), k = clamp(u / rise, 0.0, 1.0); k = 1.0 - (1.0 - k) * (1.0 - k); p = mix(fr.xyz, at.xyz, k); if (u > 0.0 && s < 0.34) { float age = t - u; p += a.xyz * age * 1.1; p.y -= age * age * 3.0; vA = (1.0 - age / 0.36); px = mix(0.6, 0.25, age / 0.36); vC = mix(vec3(1.0, 0.86, 0.5), c.rgb, 0.35); } }
  else if (t >= rise) { float life = kind > 2.5 ? 2.5 : 1.7, lag = fract(s * 13.7), tail = step(0.5, fract(s * 3.17)) * lag * 0.2, u = t - rise - tail; if (u > 0.0 && u < life) { float w = u / life, e = 1.0 - exp(-3.4 * u); vec3 q = a.xyz; if (kind > 0.5 && kind < 1.5) q = normalize(vec3(q.x, q.y * 0.07, q.z) + 1e-4) * (0.94 + 0.1 * lag); else if (kind > 1.5 && kind < 2.5) { float g = atan(q.y, q.x); q.xy *= 0.52 + 0.62 * pow(abs(cos(g * 2.5)), 3.0); q.z *= 0.25; } else q *= 0.72 + 0.3 * lag;
      if (kind > 0.5 && kind < 1.5) { float k = 0.6; q.yz = mat2(cos(k), -sin(k), sin(k), cos(k)) * q.yz; } p = at.xyz + q * size * e; p.y -= size * (kind > 2.5 ? 0.3 : 0.1) * u * u; float tw = 0.62 + 0.38 * sin(u * 26.0 + s * 90.0); vA = (1.0 - w * w) * mix(1.0, tw, smoothstep(0.35, 0.8, w)) * (tail > 0.0 ? 1.0 - tail * 3.4 : 1.0); px = size * 0.1 * (1.0 - 0.45 * w) * (tail > 0.0 ? 0.6 : 1.0); vC = mix(mix(vec3(1.0, 0.98, 0.9), c.rgb, smoothstep(0.0, 0.14, w)), d.rgb, smoothstep(0.42, 0.7, w) * step(0.4, lag)); } }
  if (vA <= 0.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); gl_PointSize = 0.0; return; } vec4 v = viewMatrix * modelMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * v; gl_PointSize = clamp(px * uPx * projectionMatrix[1][1] / max(0.1, -v.z), 2.0, 60.0); }`;
const FS = `varying vec3 vC; varying float vA; void main() { float r = length(gl_PointCoord - 0.5) * 2.0; if (r > 1.0) discard; float core = smoothstep(0.55, 0.1, r), g = core + 0.42 * (1.0 - r) * (1.0 - r); vec3 c = mix(vC, vec3(1.0), core * 0.55); gl_FragColor = vec4(c, 1.0);
#include <colorspace_fragment>
gl_FragColor = vec4(gl_FragColor.rgb * g * vA, g * vA * 0.55); }`;

export function makeFireworks({ low = false } = {}) {
  const N = low ? 90 : 170, n = MANY * N, A = new Float32Array(n * 4), B = new Float32Array(n), g = new THREE.BufferGeometry(), v4 = new THREE.Vector4(), col = new THREE.Color();
  for (let i = 0, k = 0; i < MANY; i++) for (let j = 0; j < N; j++, k++) { const y = 1 - 2 * (j + 0.5) / N, r = Math.sqrt(1 - y * y), f = j * 2.39996 + i; A.set([Math.cos(f) * r, y, Math.sin(f) * r, (j * 0.61803 + i * 0.37) % 1], k * 4); B[k] = i; }
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('a', new THREE.BufferAttribute(A, 4)); g.setAttribute('b', new THREE.BufferAttribute(B, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
  const four = () => Array.from({ length: MANY }, () => new THREE.Vector4(0, 0, 0, -1)), U = { uAt: { value: four() }, uFrom: { value: four() }, uC: { value: four() }, uD: { value: four() }, uPx: { value: 700 } };
  const m = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, premultipliedAlpha: true, toneMapped: false });
  const mesh = new THREE.Points(g, m); mesh.frustumCulled = false; mesh.renderOrder = 6; mesh.castShadow = mesh.receiveShadow = false; mesh.userData.noCast = true;
  mesh.onBeforeRender = (r) => { r.getCurrentViewport(v4); const h = v4.w; if (h !== U.uPx.value) { U.uPx.value = h; } m.uniformsNeedUpdate = true; };
  let next = 0; const END = 3.2, W = { mesh, busy: false,
    fire(from, to, o = {}) { const i = next; next = (next + 1) % MANY; const rise = from ? o.rise ?? 0.9 : 0; U.uAt.value[i].set(to.x, to.y, to.z, 0); U.uFrom.value[i].set(from ? from.x : to.x, from ? from.y : to.y, from ? from.z : to.z, rise); col.set(o.color ?? 0xffc24a); U.uC.value[i].set(col.r, col.g, col.b, o.size ?? 6); col.set(o.color2 ?? 0xffffff); U.uD.value[i].set(col.r, col.g, col.b, KIND[o.kind] ?? 0); W.busy = true; return rise; },
    update(dt) { if (!W.busy) return; let on = false; for (let i = 0; i < MANY; i++) { const q = U.uAt.value[i]; if (q.w < 0) continue; q.w += dt; if (q.w > U.uFrom.value[i].w + END) q.w = -1; else on = true; } W.busy = on; },
    clear() { for (const q of U.uAt.value) q.w = -1; W.busy = false; }, dispose() { g.dispose(); m.dispose(); } };
  return W;
}
