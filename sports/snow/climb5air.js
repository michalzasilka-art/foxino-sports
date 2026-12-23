// SUMMIT CLUB, the new one: what is in the air (23 Dec 2026, C3). One draw call for each world, all moved on the graphics card: leaves and pollen in the green world, sand on the wind in the desert, snow in the
// dark one, ice dust that glitters in the frozen one, and the storm.
//   const air = makeAir(THREE, E, { low, H });   air.tick(rdt, y)   once a frame, y = the lens' height      air.moment('storm', k 0..1) every frame while it blows; air.moment(null)
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ss = (a, b, v) => { v = cl((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };
// a cube of little cards round the lens: each flies its own way and comes in again on the other side; kind 0 leaf, 1 streak of sand, 2 flake, 3 confetti, 4 glitter
const VS = `attribute vec4 aS; attribute float aK; uniform float uT, uA, uG, uN; uniform vec3 uC, uB, uV, uSway; varying vec2 vQ; varying float vA, vK, vR;
void main() { vQ = position.xy * 2.0; vR = aS.w; vK = aK; float t = uT;
  vec3 v = uV * (0.65 + 0.7 * aS.w); vec3 p = aS.xyz * uB + v * t; p += uSway * vec3(sin(t * (0.7 + aS.w) + aS.x * 40.0), 0.35 * sin(t * (1.1 + aS.y) + aS.z * 40.0), cos(t * (0.6 + aS.z) + aS.y * 40.0));
  p = mod(p - uC + uB * 0.5, uB) - uB * 0.5 + uC; vec4 m = viewMatrix * vec4(p, 1.0); float d = -m.z; vec2 q = position.xy;
  if (KIND == 1) { vec3 e = (viewMatrix * vec4(normalize(v), 0.0)).xyz; vec2 l = normalize(e.xy + vec2(1e-4)); q = l * q.x * (6.0 + 9.0 * aS.w) * uG + vec2(-l.y, l.x) * q.y * 0.55; }
  if (KIND == 0 || KIND == 3) { float a = t * (1.4 + 2.0 * aS.w) + aS.x * 60.0; q = mat2(cos(a), sin(a), -sin(a), cos(a)) * q; q.x *= 0.35 + 0.65 * abs(sin(t * (1.9 + aS.y * 1.3) + aS.z * 30.0)); }
  m.xy += q * aK; gl_Position = projectionMatrix * m; vA = uA * smoothstep(NEAR * uN, (NEAR + 1.4) * uN, d) * (1.0 - smoothstep(FAR - 4.0, FAR, d)) * smoothstep(0.02, 0.10, 0.5 - abs((p.y - uC.y) / uB.y)); }`;
const FS = [
  'void main() { vec2 q = vQ; float r = length(q * vec2(1.0, 1.0)); float e = 1.0 - smoothstep(0.92, 1.0, abs(q.y) / max(0.001, 1.0 - q.x * q.x)); if (abs(q.x) > 0.99 || e < 0.02) discard; vec3 c = mix(uP, uQ, vR); c *= 0.86 + 0.2 * step(0.0, q.y); gl_FragColor = vec4(c, e * vA);',
  'void main() { float e = (1.0 - vQ.x * vQ.x); e *= e * (1.0 - vQ.y * vQ.y); gl_FragColor = vec4(mix(uP, uQ, vR), e * vA);',
  'void main() { float e = 1.0 - smoothstep(0.55, 1.0, length(vQ)); gl_FragColor = vec4(mix(uP, uQ, vR), e * vA);',
  'void main() { float h = floor(vR * 4.999); vec3 c = h < 1.0 ? vec3(1.0, 0.58, 0.02) : h < 2.0 ? vec3(0.85, 0.05, 0.22) : h < 3.0 ? vec3(0.03, 0.33, 1.0) : h < 4.0 ? vec3(0.10, 0.62, 0.20) : vec3(0.95, 0.16, 0.60); gl_FragColor = vec4(c * (0.8 + 0.3 * step(0.0, vQ.y)), vA);',
  'void main() { vec2 q = abs(vQ); float s = max(0.0, 1.0 - q.x * 1.0 - q.y * 8.0) + max(0.0, 1.0 - q.y * 1.0 - q.x * 8.0) + 0.8 * max(0.0, 1.0 - length(q) * 3.2); float k = pow(max(0.0, sin(uT * (1.3 + 2.0 * vR) + vR * 90.0)), 10.0); gl_FragColor = vec4(mix(uP, uQ, vR), min(1.0, s) * k * vA);' ];

export function makeAir(THREE, E, { low = false, H = 17.5 } = {}) {
  const root = new THREE.Group(); root.name = 'Air'; E.scene.add(root); let T = 0, M = null, K = 0, gust = 0;
  const set = (kind, n, o) => { const N = low ? Math.ceil(n * 0.5) : n, g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1), S = new Float32Array(N * 4), Z = new Float32Array(N); g.index = q.index; g.setAttribute('position', q.attributes.position);
    let r = 7 + kind; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647; for (let i = 0; i < N; i++) { S.set([rnd(), rnd(), rnd(), rnd()], i * 4); Z[i] = o.size[0] + (o.size[1] - o.size[0]) * rnd() ** 2; } g.setAttribute('aS', new THREE.InstancedBufferAttribute(S, 4)); g.setAttribute('aK', new THREE.InstancedBufferAttribute(Z, 1)); g.instanceCount = N;
    const U = { uT: { value: 0 }, uA: { value: 0 }, uG: { value: 1 }, uN: { value: 1 }, uC: { value: new THREE.Vector3() }, uB: { value: new THREE.Vector3(...o.box) }, uV: { value: new THREE.Vector3(...o.v) }, uSway: { value: new THREE.Vector3(...(o.sway || [0, 0, 0])) }, uP: { value: new THREE.Color(o.c[0]) }, uQ: { value: new THREE.Color(o.c[1]) } };
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: `uniform float uT; uniform vec3 uP, uQ; varying vec2 vQ; varying float vA, vK, vR; ${FS[kind]}\n#include <colorspace_fragment>\n}`, defines: { KIND: kind, NEAR: (o.near ?? 2.2).toFixed(1), FAR: (o.far ?? 14).toFixed(1) }, transparent: true, depthWrite: false, forceSinglePass: true, blending: o.add ? THREE.AdditiveBlending : THREE.NormalBlending })); m.name = 'Air' + kind; m.frustumCulled = false; m.renderOrder = 6; m.userData.noCast = true; root.add(m); return { m, U, a: 0, t: 0, n: N, g, base: o }; };
  // (the game's x points to the LEFT of the picture; the wall is at z 0, the lens at z -8. Nothing flies nearer than 3 m: it would cross the words)
  const L = {
    leaf: set(0, 26, { size: [0.05, 0.13], box: [15, 13, 9], v: [-0.55, -0.42, 0.05], sway: [0.5, 0.4, 0.3], c: [0x8fcf3c, 0xffc531], near: 3 }),
    pollen: set(2, 60, { size: [0.018, 0.045], box: [14, 12, 8], v: [-0.12, 0.10, 0], sway: [0.5, 0.5, 0.4], c: [0xfff4c4, 0xffffff], near: 3 }),
    sand: set(1, 90, { size: [0.03, 0.06], box: [18, 13, 9], v: [-3.4, 0.35, 0.1], sway: [0.2, 0.5, 0.2], c: [0xffe2b2, 0xf2b67e], near: 3 }),
    snow: set(2, 260, { size: [0.03, 0.10], box: [16, 14, 10], v: [-0.7, -1.7, 0.1], sway: [0.35, 0.2, 0.3], c: [0xffffff, 0xdfeaff], near: 2.6 }),
    storm: set(1, 230, { size: [0.03, 0.085], box: [9, 7.5, 4], v: [13, -3.4, 0.4], sway: [0.2, 0.3, 0.2], c: [0xffffff, 0xcfe0ff], near: 2.6 }),
    grit: set(2, 90, { size: [0.02, 0.07], box: [6, 7.5, 3], v: [0.15, -5.2, 0], sway: [0.1, 0.1, 0.1], c: [0xb98b78, 0x7d5f78], near: 1.6 }),   // (what comes down with the stones, or from the breaking ice)
    ice: set(4, 80, { size: [0.10, 0.26], box: [14, 13, 7], v: [-0.10, -0.22, 0], sway: [0.2, 0.2, 0.2], c: [0xffffff, 0xbfeaff], near: 3 }),
    party: set(3, 150, { size: [0.07, 0.14], box: [9, 8, 8], v: [0.1, -1.5, 0], sway: [0.4, 0.2, 0.4], c: [0xffffff, 0xffffff], near: 1.6 }) };
  const at = (y, a, b, e = 2.5) => ss(a - e, a + e, y) * (1 - ss(b - e, b + e, y));
  let party = 0, pk = 0, grit = 0; const GC = { stones: [0xc99a80, 0x84607c], ice: [0xffffff, 0xa9dcff] };
  return { root, L, get gust() { return gust; }, party(on) { party = on ? 1 : 0; if (on) L.party.t = 0; },
    moment(name, k) { M = name; K = k || 0; },
    tick(rdt, y) { T += rdt; const st = M === 'storm' ? Math.sin(Math.PI * cl(K, 0, 1)) ** 0.5 : 0; gust += (st - gust) * (1 - Math.exp(-rdt * 5)); const gc = GC[M]; if (gc) { L.grit.U.uP.value.setHex(gc[0]); L.grit.U.uQ.value.setHex(gc[1]); } grit += ((gc && K > 0.2 && K < 0.86 ? 1 : 0) - grit) * (1 - Math.exp(-rdt * (gc ? 6 : 3)));
      const w = [at(y, -9, H), at(y, H, 2 * H), at(y, 2 * H, 3 * H), at(y, 3 * H, 4 * H + 9)], A = { leaf: w[0], pollen: w[0] * 0.8, sand: w[1] * 0.75, snow: w[2] + w[3] * 0.12, storm: gust, ice: w[3] * (1 - pk), grit, party: (pk += (party - pk) * (1 - Math.exp(-rdt * 3))) };
      const c = E.camera.position, dist = cl(Math.abs(c.z), 1.6, 9), near = cl(dist / 7.5, 0.3, 1);   // (at a moment the lens stands close to him: the air has to come along)
      for (const k in L) { const X = L[k], a = A[k]; X.m.visible = a > 0.01; if (!X.m.visible) continue; X.U.uA.value = Math.min(1, a) * 0.95; X.t += rdt * (k === 'snow' ? 1 + 2.2 * gust : 1); X.U.uT.value = X.t; X.U.uN.value = k === 'party' ? 1 : near; X.U.uC.value.copy(c); X.U.uC.value.z += k === 'party' ? -5 : 4.6 - (1 - near) * 3.4; } } };
}
