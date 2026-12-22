// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): the water. Turquoise melt water in morning light: long soft swells, rapids, one big wave from the glacier; pale lines of light,
// foam at the shores, round the hulls and behind the boats; the sun glitters towards the lens. One mesh that turns with the lens, one draw call.
// The same wave() is worked out here (for the boats) and on the graphics chip. The water stays out of the boats: it is not drawn inside a hull.
//   const W = makeWater(E, C, { low });  W.wave(x, z) → height;  W.boats[i] = { x, z, a, v, on };  W.big = { x, z, t };  W.update(dt, camera);
import { LIGHT } from '../toy/toykit.js?v=3';

const HULL = { half: 4.9, wide: 0.66 };   // (the same shape as Blender D's hulls at the waterline)
export const hullHalf = (z) => { const u = Math.min(1, Math.abs(z) / HULL.half); return HULL.wide * Math.pow(Math.max(0, 1 - Math.pow(u, 2.6)), 0.8); };
const WAVES = [[0.52, 0.31, 0.95, 0.05], [-0.36, 0.66, 1.25, 0.042], [1.15, 0.72, 1.7, 0.018], [-1.5, 1.05, 2.3, 0.01]];   // kx, kz, speed, height
const STAND = [[0.12, 1.02, 0.5, 0.062], [0.62, 0.78, -0.4, 0.045]];   // (the rapids: steep waves that nearly stand still)

const GLSL = `
uniform float uT; uniform sampler2D tMap; uniform vec4 uBox; uniform vec4 uBig;
vec4 pdMap(vec2 p) { return texture2D(tMap, (p - uBox.xy) * uBox.zw); }
float pdWave(vec2 p, float rg) {
  float h = 0.0;
  ${WAVES.map(([a, b, w, k]) => `h += ${k.toFixed(4)} * sin(${a.toFixed(3)} * p.x + ${b.toFixed(3)} * p.y + ${w.toFixed(3)} * uT);`).join('\n  ')}
  h *= 0.8 + 0.35 * rg; float r = max(0.0, rg - 1.0);
  ${STAND.map(([a, b, w, k]) => `h += ${k.toFixed(4)} * r * (1.0 - 1.9 * abs(sin(0.5 * (${a.toFixed(3)} * p.x + ${b.toFixed(3)} * p.y + ${w.toFixed(3)} * uT))));`).join('\n  ')}
  if (uBig.w > 0.001) { float q = length(p - uBig.xy) - uBig.z; h += uBig.w * exp(-q * q / 9.0) - 0.35 * uBig.w * exp(-(q - 5.0) * (q - 5.0) / 10.0); }
  return h;
}`;

export function makeWater(E, C, o = {}) {
  const { THREE } = E, low = !!o.low, NBOAT = 4, U = {
    uT: { value: 0 }, uBox: { value: new THREE.Vector4() }, tMap: { value: null }, tDet: { value: detail(THREE) }, uBig: { value: new THREE.Vector4(0, 0, 0, 0) },
    uB: { value: Array.from({ length: NBOAT }, () => new THREE.Vector4(0, -9999, 0, 1)) }, uBv: { value: new Float32Array(NBOAT) },
    uDeep: { value: new THREE.Color(o.deep ?? 0x0b7f9e) }, uMid: { value: new THREE.Color(o.mid ?? 0x17a9b8) }, uShal: { value: new THREE.Color(o.shallow ?? 0x7fe6d2) }, uSky: { value: new THREE.Color(o.sky ?? 0x9edcf2) }, uSkyT: { value: new THREE.Color(o.skyTop ?? 0x3f93dc) }, uBank: { value: new THREE.Color(o.bank ?? 0x14666a) },
    uSunD: { value: new THREE.Vector3(0.4, 0.5, 0.8).normalize() }, uSunC: LIGHT.uSunC, uK: { value: o.k ?? 1 },
    ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),
  };

  // ---- the map of the water: how far the shore is, how rough and how white the water. A small picture seen from above
  { const x0 = -150, z0 = -90, sx = 1.6, W = 192, H = 416, d = new Uint8Array(W * H * 4); let s0 = z0;
    for (let j = 0; j < H; j++) { const z = z0 + (j + 0.5) * sx; let s = s0; for (let i = 0; i < W; i++) { const x = x0 + (i + 0.5) * sx, q = C.find(x, z, s); s = q.s; if (!i) s0 = q.s; const e = q.d > 0 ? C.shoreL(q.s) - q.d : C.shoreR(q.s) + q.d, k = (j * W + i) * 4; d[k] = Math.max(0, Math.min(255, 40 + e * 18)); d[k + 1] = C.foamy(q.s) * 255; d[k + 2] = Math.min(255, C.rough(q.s) * 42); d[k + 3] = 255; } }
    const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true; U.tMap.value = t; U.uBox.value.set(x0, z0, 1 / (W * sx), 1 / (H * sx)); }

  // ---- the mesh: a fan in front of the lens, fine near him, coarse far away
  const NA = low ? 34 : 46, NR = low ? 34 : 52, P = new Float32Array((NA + 1) * (NR + 1) * 3), I = []; for (let r = 0; r <= NR; r++) { const u = r / NR, R = 0.2 + 26 * u * u * 1.1 + 330 * Math.pow(u, 7); for (let a = 0; a <= NA; a++) { const w = (a / NA - 0.5) * 2.3, k = (r * (NA + 1) + a) * 3; P[k] = Math.sin(w) * R; P[k + 1] = 0; P[k + 2] = Math.cos(w) * R; if (r < NR && a < NA) { const i = r * (NA + 1) + a; I.push(i, i + NA + 1, i + 1, i + 1, i + NA + 1, i + NA + 2); } } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(P, 3)); geo.setIndex(I);
  const mat = new THREE.ShaderMaterial({ uniforms: U, fog: true, side: THREE.DoubleSide,
    vertexShader: `varying vec3 vP; varying float vR; ${GLSL}
      #include <fog_pars_vertex>
      void main() { vec4 w = modelMatrix * vec4(position, 1.0); float d = distance(w.xz, cameraPosition.xz); vR = pdMap(w.xz).b * 6.07; w.y = pdWave(w.xz, vR) * (1.0 - smoothstep(60.0, 150.0, d)); vP = w.xyz; vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: `varying vec3 vP; varying float vR; uniform sampler2D tDet; uniform vec4 uB[${NBOAT}]; uniform float uBv[${NBOAT}]; uniform vec3 uDeep, uMid, uShal, uSky, uSkyT, uBank, uSunD, uSunC; uniform float uK; ${GLSL}
      #include <common>
      #include <fog_pars_fragment>
      float hw(float z) { float u = min(1.0, abs(z) / ${HULL.half.toFixed(2)}); return ${HULL.wide.toFixed(3)} * pow(max(0.0, 1.0 - pow(u, 2.6)), 0.8); }
      void main() {
        vec2 p = vP.xz; vec4 m = pdMap(p); float shore = (m.r * 255.0 - 40.0) / 18.0, rg = vR, dist = distance(vP, cameraPosition), wake = 0.0, keel = 0.0;
        for (int i = 0; i < ${NBOAT}; i++) { vec2 q = p - uB[i].xy; if (dot(q, q) > 700.0) continue; vec2 l = vec2(q.x * uB[i].w - q.y * uB[i].z, q.x * uB[i].z + q.y * uB[i].w); float w = hw(l.y), ax = abs(l.x), v = uBv[i];
          if (abs(l.y) < ${HULL.half.toFixed(2)} && ax < w * 0.94) discard;
          float side = abs(l.y) < ${(HULL.half + 0.1).toFixed(2)} ? 1.0 - smoothstep(0.03, 0.12 + 0.3 * v, ax - w) : 0.0; wake = max(wake, side * (0.35 + 0.65 * v)); keel = max(keel, (1.0 - smoothstep(0.0, 0.9, ax - w)) * (1.0 - smoothstep(${HULL.half.toFixed(1)}, ${(HULL.half + 0.8).toFixed(1)}, abs(l.y))));
          float b = 4.6 - l.y; if (b > 0.0) { float arm = ax - (0.12 + b * 0.27); wake = max(wake, exp(-arm * arm / (0.02 + 0.012 * b)) * exp(-b / 9.0) * v); }
          float t = -3.9 - l.y; if (t > 0.0) { float c = 1.0 - smoothstep(0.3 + 0.05 * t, 0.75 + 0.1 * t, ax); wake = max(wake, c * exp(-t / 7.0) * v * 0.95); } }
        vec2 u1 = p * 0.115 + vec2(0.012, -0.02) * uT, u2 = p.yx * 0.071 + vec2(-0.015, 0.011) * uT; vec4 a = texture2D(tDet, u1), b2 = texture2D(tDet, u2), fine = texture2D(tDet, p * 0.42 + vec2(0.03, 0.02) * uT);
        float e = 0.16, h0 = pdWave(p, rg), hx = pdWave(p + vec2(e, 0.0), rg), hz = pdWave(p + vec2(0.0, e), rg), nf = 1.0 - smoothstep(25.0, 130.0, dist);
        vec3 n = normalize(vec3((h0 - hx) / e * (0.35 + 0.65 * nf) + (a.b + b2.a - 1.0) * 0.32 * (0.3 + 0.7 * nf), 1.0, (h0 - hz) / e * (0.35 + 0.65 * nf) + (a.a + b2.b - 1.0) * 0.32 * (0.3 + 0.7 * nf)));
        vec3 V = normalize(cameraPosition - vP), R = reflect(-V, n); float fr = pow(1.0 - max(0.0, dot(n, V)), 4.0) * 0.85 + 0.04;
        float shal = 1.0 - smoothstep(0.0, 7.0, shore), lit = 0.5 + 0.5 * dot(n, uSunD);
        vec3 c = mix(mix(uDeep, uMid, smoothstep(-0.08, 0.16, h0) * 0.65 + 0.35 * lit), uShal, shal * 0.75);
        c *= 0.82 + 0.36 * lit; c = mix(c, uShal, smoothstep(0.1, 0.5, h0) * 0.4);                              // (light through the crests)
        float cell = min(a.r, b2.r), web = smoothstep(0.16, 0.02, cell) * (1.0 - smoothstep(14.0, 60.0, dist)); c += uShal * web * 0.16;   // (pale nets of light)
        c = mix(c, uDeep * 0.55, keel * 0.55);                                                                  // (the boat's own shade)
        vec3 sky = mix(uSky, uSkyT, smoothstep(0.08, 0.6, R.y)); float bank = (1.0 - smoothstep(0.03, 0.34, R.y)) * smoothstep(34.0, 6.0, shore) * 0.6; sky = mix(sky, uBank, bank); c = mix(c, sky, fr * 0.9);
        float sp = max(0.0, dot(normalize(R + (fine.ba - 0.5).xxy * vec3(0.5, 0.0, 0.5)), uSunD)); c += uSunC * (smoothstep(0.975, 0.995, sp) * 0.85 + 0.12 * pow(sp, 18.0)) * uK;
        float noise = 0.55 * a.g + 0.45 * fine.g, line = 1.0 - smoothstep(0.0, 0.55 + 0.35 * sin(uT * 0.9 + p.x * 0.3 + p.y * 0.21), shore), F = max(max(wake * 1.15, line * 0.95), m.g * (0.35 + 0.65 * smoothstep(-0.02, 0.22, h0)) * smoothstep(1.0, 3.0, rg));
        if (uBig.w > 0.001) { float q = length(p - uBig.xy) - uBig.z; F = max(F, exp(-q * q / 3.0) * min(1.0, uBig.w * 1.2)); }
        float foam = smoothstep(0.98 - F, 1.12 - F, noise * 0.75 + 0.25 * (1.0 - fine.r) + 0.12) * step(0.02, F); c = mix(c, vec3(0.94, 0.99, 1.0) * (0.8 + 0.22 * lit), foam * 0.94);
        gl_FragColor = vec4(c, 1.0);
        #include <colorspace_fragment>
        #include <fog_fragment>
      }` });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.name = 'pdWater'; mesh.userData.noCast = true; mesh.receiveShadow = false; E.scene.add(mesh);

  const f = new THREE.Vector3(), S = Math.sin, W = { mesh, U, boats: [], big: null, tris: I.length / 3,
    wave(x, z, s) { const t = U.uT.value, rg = C.rough(s ?? C.find(x, z).s), r = Math.max(0, rg - 1); let h = 0; for (const [a, b, w, k] of WAVES) h += k * S(a * x + b * z + w * t); h *= 0.8 + 0.35 * rg; if (r) for (const [a, b, w, k] of STAND) h += k * r * (1 - 1.9 * Math.abs(S(0.5 * (a * x + b * z + w * t))));
      const B = U.uBig.value; if (B.w > 0.001) { const q = Math.hypot(x - B.x, z - B.y) - B.z; h += B.w * Math.exp(-q * q / 9) - 0.35 * B.w * Math.exp(-(q - 5) * (q - 5) / 10); } return h; },
    // the big wave of the glacier: a ring that runs out from (x, z), r metres wide by now, h high
    ring(x, z, r, h) { U.uBig.value.set(x, z, r, h); },
    update(dt, cam) { U.uT.value += dt; cam.getWorldDirection(f); mesh.position.set(cam.position.x, 0, cam.position.z); if (f.x * f.x + f.z * f.z > 1e-4) mesh.rotation.y = Math.atan2(f.x, f.z); const l = Math.hypot(f.x, f.z) || 1; mesh.position.x -= f.x / l * 1.5; mesh.position.z -= f.z / l * 1.5; mesh.updateMatrixWorld();
      for (let i = 0; i < NBOAT; i++) { const b = W.boats[i]; if (b && b.on !== false) { U.uB.value[i].set(b.x, b.z, S(b.a), Math.cos(b.a)); U.uBv.value[i] = Math.max(0, Math.min(1, b.v / 8)); } else U.uB.value[i].set(0, -9999, 0, 1); } },
  };
  return W;
}

// the water's own picture, made here (256 px, no seam): red = nets of light (the way to the next cell's edge), green = soft spots for the foam, blue and alpha = small ripples
function detail(THREE) {
  const S = 256, d = new Uint8Array(S * S * 4); let a = 5; const rnd = () => { a = (a * 16807) % 2147483647; return a / 2147483647; };
  const G = 9, pts = Array.from({ length: G * G }, (_, i) => [(i % G + 0.15 + 0.7 * rnd()) / G, (Math.floor(i / G) + 0.15 + 0.7 * rnd()) / G]), G2 = 22, p2 = Array.from({ length: G2 * G2 }, (_, i) => [(i % G2 + rnd()) / G2, (Math.floor(i / G2) + rnd()) / G2]);
  const near = (P, g, x, y) => { let m1 = 9, m2 = 9; const cx = Math.floor(x * g), cy = Math.floor(y * g); for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) { const gx = cx + i, gy = cy + j, q = P[((gy + g) % g) * g + ((gx + g) % g)], dx = q[0] + Math.floor(gx / g) - x, dy = q[1] + Math.floor(gy / g) - y, r = Math.hypot(dx, dy) * g; if (r < m1) { m2 = m1; m1 = r; } else if (r < m2) m2 = r; } return [m1, m2]; };
  const T = Math.PI * 2, rip = Array.from({ length: 14 }, () => [Math.round((rnd() - 0.5) * 16), Math.round((rnd() - 0.5) * 16), rnd() * T]);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const u = x / S, v = y / S, wx = u + 0.012 * Math.sin(T * (2 * v + 1 * u)), wy = v + 0.012 * Math.sin(T * (2 * u - v)), [m1, m2] = near(pts, G, wx, wy), [n1] = near(p2, G2, u, v), k = (y * S + x) * 4; let gx = 0, gy = 0; for (const [i, j, f] of rip) { const c = Math.cos(T * (i * u + j * v) + f); gx += c * Math.sign(i || 1) * 0.5; gy += c * Math.sign(j || 1) * 0.5; }
    d[k] = Math.min(255, (m2 - m1) * 255); d[k + 1] = Math.max(0, Math.min(255, 255 * (0.6 * (1 - n1) + 0.5 * (1 - m1)))); d[k + 2] = Math.max(0, Math.min(255, 128 + gx * 42)); d[k + 3] = Math.max(0, Math.min(255, 128 + gy * 42)); }
  const t = new THREE.DataTexture(d, S, S, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
