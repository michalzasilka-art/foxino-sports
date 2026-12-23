// TINY TEAM 2 · light that belongs to a body (Coder 5, 23 Dec 2026): two small jets under the shoes, the ring of light when somebody lands, sparks behind a slide, the flash of a gadget. Only light, no part on anybody.
// Everything together is ONE drawing of at most MAX small squares, turned to the lens in the shader (so both halves of a split screen are right), and it is there from the first picture on: no shader is made at the first jump.
//   const J = makeJets(scene, { low });     J.jet(key, place, down, power 0..1, color)   every picture while it burns      J.ring(place, normal, size, color)   once      J.spark(place, speed, size, secs, color)   once
//   J.glow(place, size, color, k)   this picture only      J.update(dt)   once a picture, after all of them
import * as THREE from '/penalty/lib/three.module.min.js';
const MAX = 72, cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), C = new THREE.Color(), UP = new THREE.Vector3(0, 1, 0);

export function makeJets(scene, { low = false } = {}) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(MAX * k), k); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; }, P = at('iP', 3), D = at('iD', 3), S = at('iS', 4), K = at('iK', 3);   // place; direction (jet: away from the shoe, ring: away from the ground); half width, length, kind, strength; colour
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, uniforms: { uT: { value: 0 } },
    // kind 0 = jet (a long square round its own axis), 1 = ball of light (turned to the lens), 2 = ring (flat on the ground)
    vertexShader: `attribute vec3 iP, iD, iK; attribute vec4 iS; varying vec2 vU; varying vec4 vC; varying float vKind, vN;
      void main() { vU = position.xy; vN = float(gl_InstanceID) * 2.4; vKind = iS.z; vC = vec4(iK, iS.w); vec3 p; vec3 e = cameraPosition - iP;
        if (iS.z < 0.5) { vec3 s = cross(iD, e); s /= max(length(s), 1e-4); p = iP + s * position.x * iS.x + iD * (position.y * 0.5 + 0.5) * iS.y; }
        else if (iS.z < 1.5) { vec3 f = normalize(e), s = normalize(cross(vec3(0.0, 1.0, 0.0), f)), u = cross(f, s); p = iP + (s * position.x + u * position.y) * iS.x + f * 0.05; }
        else { vec3 s = normalize(abs(iD.z) < 0.9 ? cross(iD, vec3(0.0, 0.0, 1.0)) : cross(iD, vec3(1.0, 0.0, 0.0))), u = cross(iD, s); p = iP + (s * position.x + u * position.y) * iS.x; }
        gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0); if (iS.w <= 0.001) gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }`,
    // light on a bright day: it covers what is behind it a little (alpha), so one also sees it in front of a pearl white wall
    fragmentShader: `uniform float uT; varying vec2 vU; varying vec4 vC; varying float vKind, vN;
      void main() { float a, w; if (vKind < 0.5) { float y = clamp(vU.y * 0.5 + 0.5, 0.0, 1.0), sway = y * y * (0.16 * sin(y * 5.0 - uT * 23.0 + vN) + 0.09 * sin(y * 11.0 - uT * 41.0 + vN * 3.0)), r = abs(vU.x + sway) / (0.8 * sqrt(max(0.02, 1.0 - y * y * y)) * mix(1.0, 0.62, y)); float d = 0.86 + 0.14 * sin(y * 17.0 - uT * 47.0 + vN); a = (1.0 - smoothstep(0.1, 1.0, r)) * smoothstep(0.0, 0.05, y) * (1.0 - smoothstep(0.25, 1.0, y)) * mix(1.0, d, smoothstep(0.1, 0.5, y)); w = smoothstep(0.62, 0.0, r) * (1.0 - smoothstep(0.05, 0.6, y)); }
        else if (vKind < 1.5) { float r = length(vU); a = pow(max(0.0, 1.0 - r), 2.0); w = smoothstep(0.45, 0.0, r); }
        else { float r = length(vU), q = (r - 0.84) / 0.13; a = exp(-q * q) + 0.3 * smoothstep(0.0, 0.85, r) * step(r, 0.84); a *= 1.0 - smoothstep(0.93, 1.0, r); w = 0.55 * exp(-q * q * 3.0); }
        a *= vC.a; if (a < 0.004) discard; gl_FragColor = vec4(mix(vC.rgb, vec3(1.0, 0.99, 0.95), w) * a * 1.35, a * 0.72);
        #include <colorspace_fragment>
      }` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 6; mesh.castShadow = mesh.receiveShadow = false; mesh.name = 'jets'; mesh.raycast = () => {}; scene.add(mesh);
  const L = [], JETS = new Map(), NOW = [], v = new THREE.Vector3(), kept = new Map(), rgb = (c) => { let a = kept.get(c); if (!a) { C.set(c); kept.set(c, (a = [C.r, C.g, C.b])); } return a; }; let t = 0;
  const live = (o) => { if (L.length > 44) L.shift(); L.push(o); return o; };
  const J = { mesh,
    jet(key, p, d, k, color) { let j = JETS.get(key); if (!j) JETS.set(key, (j = { p: new THREE.Vector3(), d: new THREE.Vector3(), k: 0, w: 0, c: rgb(color) })); j.p.copy(p); j.d.copy(d).normalize(); j.w = k; j.on = true; j.c = rgb(color); },
    ring(p, n, size = 0.8, color = 0xffffff, secs = 0.42) { live({ kind: 2, p: p.clone(), d: (n || UP).clone(), v: null, s: size, t: 0, T: secs, c: rgb(color) }); },
    spark(p, vel, size, secs, color) { live({ kind: 1, p: p.clone(), d: UP, v: vel ? vel.clone() : null, s: size, t: 0, T: secs, c: rgb(color) }); },
    glow(p, size, color, k = 1) { if (NOW.length < 12) NOW.push([p.x, p.y, p.z, size, k, rgb(color)]); },
    clear() { L.length = NOW.length = 0; JETS.clear(); },
    update(dt) {
      t = (t + dt) % 100; m.uniforms.uT.value = t; let n = 0; const put = (x, y, z, d, w, l, kind, k, c) => { if (n >= MAX || k <= 0.001) return; const i = n * 3, q = n * 4, A = P.array, B = D.array, E = S.array, F = K.array; A[i] = x; A[i + 1] = y; A[i + 2] = z; B[i] = d.x; B[i + 1] = d.y; B[i + 2] = d.z; E[q] = w; E[q + 1] = l; E[q + 2] = kind; E[q + 3] = k; F[i] = c[0]; F[i + 1] = c[1]; F[i + 2] = c[2]; n++; };
      for (const j of JETS.values()) { j.k += cl((j.on ? j.w : 0) - j.k, -dt / 0.09, dt / 0.05); j.on = false; if (j.k < 0.02) continue; j.n = j.n ?? JETS.size * 1.9; const f = 0.86 + 0.09 * Math.sin(t * 61 + j.n) + 0.07 * Math.sin(t * 37 + j.n * 2.3); put(j.p.x, j.p.y, j.p.z, j.d, 0.105 * (0.7 + 0.3 * j.k), (0.18 + 0.34 * j.k) * f, 0, j.k, j.c); put(j.p.x + j.d.x * 0.03, j.p.y + j.d.y * 0.03, j.p.z + j.d.z * 0.03, UP, 0.17 * f * j.k, 0, 1, 0.85 * j.k, j.c); }
      for (let i = L.length - 1; i >= 0; i--) { const o = L[i]; o.t += dt; const u = o.t / o.T; if (u >= 1) { L.splice(i, 1); continue; } if (o.kind === 2) put(o.p.x, o.p.y, o.p.z, o.d, o.s * (0.25 + 0.75 * (1 - (1 - u) ** 3)), 0, 2, (1 - u) ** 1.4, o.c); else { if (o.v) { o.p.addScaledVector(o.v, dt); o.v.y -= 3.5 * dt; o.v.multiplyScalar(1 - 1.5 * dt); } put(o.p.x, o.p.y, o.p.z, o.d, o.s * (1 - 0.5 * u), 0, 1, (1 - u) ** 0.8, o.c); } }
      for (const q of NOW) put(q[0], q[1], q[2], UP, q[3], 0, 1, q[4], q[5]); NOW.length = 0;
      g.instanceCount = Math.max(1, n); if (!n) S.array[3] = 0; for (const a of [P, D, S, K]) { a.clearUpdateRanges && a.clearUpdateRanges(); a.addUpdateRange && a.addUpdateRange(0, Math.max(1, n) * a.itemSize); a.needsUpdate = true; } J.n = n;
    } };
  return J;
}
