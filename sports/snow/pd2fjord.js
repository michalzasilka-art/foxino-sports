// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): the land round the water, made by sums: snowy banks and slopes with bands of rock, snow peaks all round, the Halfpipe's
// spruces (as Michal wished), boulders with snow on them, the edge of ice along both shores, floes. What stands in it (glacier, gates, narrows, bridge) are Blender D's models.
//   const FJ = await makeFjord(E, { C, GL, low });  FJ.heightAt(x, z)  FJ.update(camera, wave)  every frame (wave = (x, z) → the water's height)  FJ.tris
import { toyMaterial, makeField } from '../toy/toykit.js?v=4';

const cl = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t, sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); };
const hsh = (a, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = sm(x - i), v = sm(y - j); return mix(mix(hsh(i, j), hsh(i + 1, j), u), mix(hsh(i, j + 1), hsh(i + 1, j + 1), u), v); };
const ridge = (x, y) => 1 - Math.abs(2 * noise(x, y) - 1);

// how the land rises from the shore: [metres from the water, height], for every kind of place
const A = [-3.2, 0, 1.4, 3.6, 6.4, 9.6, 13.5, 18.5, 25, 33, 44, 60, 86];
const SHAPE = {
  bay:    [-1.5, 0.1, 0.42, 0.62, 0.78, 1.0, 2.2, 4.8, 9.5, 18, 30, 48, 74],
  pine:   [-1.5, 0.12, 0.7, 1.7, 3.4, 5.8, 9.5, 14.5, 21, 30, 41, 55, 76],
  rapid:  [-1.5, 0.15, 1.5, 4, 7, 10, 13.5, 18.5, 25, 33.5, 44, 57, 78],
  narrow: [-1.5, 0.2, 3.4, 8, 12.4, 15.6, 18.6, 22, 27, 34, 44, 57, 78],
  ice:    [-1.5, -1.2, -1, -1, -0.8, 4, 14, 24, 28, 32, 39, 51, 72],     // (behind the glacier: nothing of the land shows in front of it)
};
const ALONG = (sd) => [[-90, 'bay'], [52, 'bay'], [92, 'pine'], [146, 'pine'], [168, 'rapid'], [204, 'rapid'], [236, sd > 0 ? 'pine' : 'ice'], [322, sd > 0 ? 'pine' : 'ice'], [334, 'narrow'], [386, 'narrow'], [404, 'bay'], [560, 'bay'], [640, 'pine']];

// the mountains' own drawing, by the place on the mountain (no points, no pictures of its own: det = the water's noise): rock in layers with dark cracks and snow lying on its ledges;
// snow with wide soft hollows and bare rock where it is steepest
function drawn(m, det, snow) {
  const f = m.onBeforeCompile, k = m.customProgramCacheKey; m.onBeforeCompile = (sh, r) => { f(sh, r); sh.uniforms.pdDet = { value: det };
    sh.vertexShader = 'varying vec3 vPdP, vPdN;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  vPdP = (modelMatrix * vec4(transformed, 1.0)).xyz; vPdN = normal;');
    sh.fragmentShader = 'varying vec3 vPdP, vPdN; uniform sampler2D pdDet;\n' + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
  { vec3 n = normalize(vPdN), p = vPdP; float far = smoothstep(60.0, 260.0, length(vViewPosition)), h = dot(p.xz, normalize(vec2(-n.z, n.x) + 1e-4)); vec4 a = texture2D(pdDet, vec2(h, p.y) * 0.0085 + n.xz * 0.37, 2.0), b = texture2D(pdDet, vec2(h * 0.017, p.y * 0.006) + n.zx * 0.21, 2.0);
` + (snow ? `
    float hol = texture2D(pdDet, p.xz * 0.013 + p.y * 0.006).g; diffuseColor.rgb *= mix(vec3(0.86, 0.91, 1.0), vec3(1.0), smoothstep(0.3, 0.62, hol));
    
` : `
    float s = p.y * 0.17 + (a.b - 0.5) * 2.2 + (b.a - 0.5) * 1.2, q = fract(s), w = fwidth(s) + 0.012, tone = mix(0.88, 1.08, smoothstep(0.5 - w, 0.5 + w, q)) * mix(0.78, 1.0, smoothstep(0.07 - w, 0.07 + w, q)); diffuseColor.rgb *= mix(tone, 1.0, 0.4 * far);
    float led = 0.8 * n.y + 0.9 * (a.g - 0.5) + 0.5 * (b.g - 0.5) - 0.16 * q, lw = fwidth(led) + 0.01; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.7, 0.79, 0.93), smoothstep(0.42 - lw, 0.42 + lw, led));
`) + `  }`); }; m.customProgramCacheKey = () => k() + (snow ? 'pdS' : 'pdR'); return m;
}

export async function makeFjord(E, { C, GL, low = false, det = null }) {
  const { THREE } = E, G = new THREE.Group(), FJ = { G, tris: 0 }, O = {}, col = new THREE.Color(); G.name = 'pdFjord'; E.scene.add(G);
  const DS = low ? 6.2 : 4.65, S0 = -96, NS = Math.round((744) / DS), NA = A.length, SEG = 60;
  const prof = (sd) => { const K = ALONG(sd); return (s, i) => { if (s <= K[0][0]) return SHAPE[K[0][1]][i]; for (let k = 1; k < K.length; k++) if (s <= K[k][0]) return mix(SHAPE[K[k - 1][1]][i], SHAPE[K[k][1]][i], sm((s - K[k - 1][0]) / (K[k][0] - K[k - 1][0]))); return SHAPE[K[K.length - 1][1]][i]; }; };
  const mSnow = toyMaterial('snow', { vertexColors: true, low, own: true }), mRock = toyMaterial('stone', { vertexColors: true, own: true }); if (det) { drawn(mSnow, det, true); drawn(mRock, det, false); }
  const grids = {};
  for (const sd of [1, -1]) {
    const f = prof(sd), P = [], shore = sd > 0 ? C.shoreL : C.shoreR;
    for (let r = 0; r <= NS; r++) { const s = S0 + r * DS, w = shore(s); for (let i = 0; i < NA; i++) { const a = A[i], k = i > 2 && i < NA - 1 ? 1 : 0, da = k * (hsh(r, i * sd + 40) - 0.5) * ((A[i + 1] ?? A[i]) - A[i]) * 0.5, dsr = k * (hsh(r + 9, i * sd) - 0.5) * DS * 0.5, q = C.at(s + dsr, sd * (w + a + da), O); let y = f(s, i); if (y > 1) { const n = ridge(q.x / 34 + 7, q.z / 34 + sd * 3) - 0.5, m = noise(q.x / 11, q.z / 11) - 0.5; y *= 1 + 0.62 * n * sm(a / 20) + 0.4 * m * sm(a / 6); const st = 6.5, t = y / st, b = Math.floor(t), u = t - b; y = mix(y, (b + sm((u - 0.25) / 0.5)) * st, 0.62 * sm(a / 8)); } P.push(q.x, y, q.z); } }
    grids[sd] = { P, shore };
    // faces, each with its own three corners; crisp where the slope breaks, soft where the snow lies
    const T = [], at = (r, i) => r * NA + i; for (let r = 0; r < NS; r++) for (let i = 0; i < NA - 1; i++) { const a = at(r, i), b = at(r + 1, i), c = at(r, i + 1), d = at(r + 1, i + 1), flip = (r + i) % 2; const q = flip ? [[a, b, c], [c, b, d]] : [[a, b, d], [a, d, c]]; for (const t of q) T.push(sd > 0 ? t : [t[0], t[2], t[1]], r); }
    const F = [], byV = new Map(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3(); for (let k = 0; k < T.length; k += 2) { const t = T[k], v = t.map((j) => new THREE.Vector3(P[j * 3], P[j * 3 + 1], P[j * 3 + 2])), n = e1.subVectors(v[1], v[0]).cross(e2.subVectors(v[2], v[0])).clone(), ar = n.length() || 1; n.divideScalar(ar); const h = (v[0].y + v[1].y + v[2].y) / 3, rock = h > 0.8 && n.y < 0.5 + 0.34 * (noise(v[0].x / 17, v[0].z / 17) - 0.5) ? 1 : 0, o = { t, v, n, ar, rock, h, r: T[k + 1] }; F.push(o); for (const j of t) { if (!byV.has(j)) byV.set(j, []); byV.get(j).push(o); } }
    const buf = {}; for (const o of F) { const key = Math.floor((o.r * DS) / SEG) * 2 + o.rock, B = buf[key] = buf[key] || { p: [], n: [], c: [] }; const nc = new THREE.Vector3();
      o.t.forEach((j, m) => { nc.set(0, 0, 0); for (const g of byV.get(j)) if (g.rock === o.rock && g.n.dot(o.n) > (o.rock ? 0.93 : 0.72)) nc.addScaledVector(g.n, g.ar); nc.normalize(); B.p.push(o.v[m].x, o.v[m].y, o.v[m].z); B.n.push(nc.x, nc.y, nc.z);
        if (o.rock) { const z = hsh(o.t[0], o.t[1]); col.setHex(z > 0.7 ? 0xa3b3e6 : z > 0.35 ? 0x8c9ed8 : 0x7a8ccb).multiplyScalar(0.8 + 0.3 * cl((o.v[m].y - o.h) / 3 + 0.5, 0, 1)); } else { col.setHex(0xdce7f7); if (o.v[m].y < 0.2) col.setHex(0xa9d6ec); } B.c.push(col.r, col.g, col.b); }); }
    for (const [key, B] of Object.entries(buf)) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(B.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(B.n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(B.c, 3)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, +key % 2 ? mRock : mSnow); m.name = 'pdLand'; m.userData.noCast = true; m.castShadow = false; m.receiveShadow = false; G.add(m); FJ.tris += B.p.length / 9; }
  }
  // the ground's height (the grid's own points)
  FJ.heightAt = (x, z) => { const q = C.find(x, z), sd = q.d > 0 ? 1 : -1, g = grids[sd], a = Math.abs(q.d) - g.shore(q.s), fr = cl((q.s - S0) / DS, 0, NS - 0.001), r = Math.floor(fr), u = fr - r; let i = 0; while (i < NA - 2 && a > A[i + 1]) i++; const t = cl((a - A[i]) / (A[i + 1] - A[i]), 0, 1), h = (rr, ii) => g.P[(rr * NA + ii) * 3 + 1]; return mix(mix(h(r, i), h(r, i + 1), t), mix(h(r + 1, i), h(r + 1, i + 1), t), u); };

  // ---- the ring of peaks: closes the fjord on all sides
  { const N = low ? 16 : 20, p = [], n0 = [], c0 = [], V3 = THREE.Vector3, sunD = new V3(0.78, 0.55, 0.34).normalize();
    for (let k = 0; k < N; k++) { const w = (k + 0.3 * hsh(k, 5)) / N * Math.PI * 2, back = sm((-Math.cos(w) - 0.45) / 0.35), cx = Math.sin(w) * (250 + 60 * back) + 20, cz = 262 + Math.cos(w) * (500 + 150 * back), H = (104 + 92 * hsh(k, 6)) * (1 - 0.42 * back),   /* (behind the start they stand further off and lower: the first lens looks that way and wants some sky) */
        R = 84 + 34 * hsh(k, 7), M = 10, rings = [[1, 0], [0.7, 0.2], [0.42, 0.5], [0.19, 0.78]], pt = (r, m) => { const [q, h] = rings[r], a = (m % M) / M * Math.PI * 2, rr = R * q * (0.78 + 0.44 * (m % 2 ? 1 : 0.35) * (0.7 + 0.6 * hsh(m % M + k * 13, r))); return new V3(cx + Math.sin(a) * rr, -4 + H * h * (0.86 + 0.28 * hsh(m % M + k * 7, r + 30)), cz + Math.cos(a) * rr); }, top = new V3(cx + 8 * (hsh(k, 8) - 0.5), -4 + H, cz);
      const tri = (a, b, c) => { const n = new V3().subVectors(b, a).cross(new V3().subVectors(c, a)).normalize(), h = (a.y + b.y + c.y) / 3 / H, rock = n.y < 0.4 + 0.3 * (hsh(Math.round(a.x), Math.round(b.z)) - 0.5) && h < 0.74, lit = cl(n.dot(sunD) * 0.7 + 0.35, 0, 1); for (const v of [a, b, c]) { p.push(v.x, v.y, v.z); n0.push(n.x, n.y, n.z); if (rock) col.setHex(0x7e90c8).lerp(new THREE.Color(0xa9b6dc), lit); else col.setHex(0xb9d2fb).lerp(new THREE.Color(0xfffaf0), sm(lit * 1.25)); c0.push(col.r, col.g, col.b); } };
      for (let m = 0; m < M; m++) { for (let r = 0; r < 3; r++) { const a = pt(r, m), b = pt(r, m + 1), c = pt(r + 1, m), d = pt(r + 1, m + 1); tri(a, b, c); tri(c, b, d); } tri(pt(3, m), pt(3, m + 1), top); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n0, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c0, 3)); const mP = toyMaterial('stone', { vertexColors: true, keep: 0.45, rim: 0.05, own: true }), m = new THREE.Mesh(g, mP); m.name = 'pdPeaks'; m.userData.noCast = true; m.castShadow = m.receiveShadow = false; m.frustumCulled = false; G.add(m); FJ.tris += p.length / 9; }

  const EDGE = [];
  // ---- the edge of ice along both shores: a torn sheet, white on top, turquoise at its broken side. Pieces of 60 m
  const ice = (P, N, K, tri, c) => { for (const q of tri) { P.push(...q); } const [a, b, d] = tri, u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1; col.setHex(c); for (let i = 0; i < 3; i++) { N.push(n[0] / l, n[1] / l, n[2] / l); K.push(col.r, col.g, col.b); } };
  const mIce = toyMaterial('shiny', { vertexColors: true, cap: 0.16 });
  const put = (P, N, K, mat, name) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = name; m.userData.noCast = true; m.castShadow = m.receiveShadow = false; G.add(m); FJ.tris += P.length / 9; return m; };
  for (const sd of [1, -1]) { const sh = grids[sd].shore, st = low ? 3 : 2.1; for (let s0 = -96; s0 < 600; s0 += 60) { const P = [], N = [], K = [], row = (s) => { const k = Math.round(s / st), w = sh(s), out = 0.25 + 1.7 * hsh(k, sd + 11) * (0.35 + 0.65 * noise(s / 13, sd)), t = 0.2 + 0.1 * hsh(k, sd + 13), pt = (d, y) => { const q = C.at(s, sd * d, {}); return [q.x, y, q.z]; }; return [pt(w - out + 0.08, -0.35), pt(w - out, t - 0.09), pt(w - out + 0.13, t), pt(w + 1.1, 0.36)]; };
      let a = row(s0); for (let s = s0 + st; s <= s0 + 60 + 0.01; s += st) { const b = row(s); for (let i = 0; i < 3; i++) { const c = [0x6fc6e6, 0xbdeaf7, 0xf7fcff][i], q = sd > 0 ? [[a[i], a[i + 1], b[i]], [b[i], a[i + 1], b[i + 1]]] : [[a[i], b[i], a[i + 1]], [b[i], b[i + 1], a[i + 1]]]; for (const t of q) ice(P, N, K, t, c); } a = b; } EDGE.push(put(P, N, K, mIce, 'pdIceEdge')); } }

  // ---- floes: loose pieces that rock with the water. Three shapes, drawn as instances
  { const shapes = [0, 1, 2].map((v) => { const P = [], N = [], K = [], M = 6 + v, R = (m, k) => { const a = -(m % M) / M * Math.PI * 2, r = k * (0.72 + 0.4 * hsh(m % M, v + 3)); return [Math.sin(a) * r, 0, Math.cos(a) * r]; }, y = (q, h) => [q[0], h, q[2]]; for (let m = 0; m < M; m++) { const a0 = y(R(m, 1.02), -0.32), b0 = y(R(m + 1, 1.02), -0.32), a1 = y(R(m, 1), 0.1), b1 = y(R(m + 1, 1), 0.1), a2 = y(R(m, 0.86), 0.2), b2 = y(R(m + 1, 0.86), 0.2); for (const [t, c] of [[[a0, a1, b0], 0x6fc6e6], [[b0, a1, b1], 0x6fc6e6], [[a1, a2, b1], 0xbdeaf7], [[b1, a2, b2], 0xbdeaf7], [[a2, [0, 0.24, 0], b2], 0xf7fcff]]) ice(P, N, K, t, c); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); return g; });
    const L = []; for (let i = 0; i < 46; i++) { const s = 206 + i * 2.7 + 2 * hsh(i, 1), sd = hsh(i, 2) > 0.5 ? 1 : -1, w = grids[sd].shore(s), room = w - 13.4; if (room < 0.6) continue; L.push([s, sd * (11.8 + room * hsh(i, 3)), 0.7 + 1.1 * hsh(i, 4) ** 1.6]); }
    for (let i = 0; i < 12; i++) L.push([218 + i * 8.4 + 4 * hsh(i, 21), (i % 2 ? 6.3 : -6.3) + 0.4 * (hsh(i, 22) - 0.5), 0.34 + 0.2 * hsh(i, 23)]);   // (small ones between the lanes)
    for (let i = 0; i < 10; i++) { const s = 70 + i * 9, sd = i % 2 ? 1 : -1; L.push([s, sd * (12 + (grids[sd].shore(s) - 14) * hsh(i, 25)), 0.5 + 0.6 * hsh(i, 24)]); }
    const sets = shapes.map((g, v) => { const its = L.filter((_, i) => i % 3 === v), im = new THREE.InstancedMesh(g, mIce, its.length); im.frustumCulled = false; im.userData.noCast = true; im.castShadow = im.receiveShadow = false; im.name = 'pdFloes'; G.add(im); FJ.tris += its.length * g.attributes.position.count / 3; return { im, its: its.map(([s, d, k], i) => { const q = C.at(s, d, {}); return { x: q.x, z: q.z, k, a: 6 * hsh(i, v) }; }) }; });
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), EU = new THREE.Euler(), P3 = new THREE.Vector3(), S3 = new THREE.Vector3(); FJ.rock = (cam, wave) => { for (const { im, its } of sets) { let n = 0; for (const o of its) { if (Math.hypot(o.x - cam.x, o.z - cam.z) > (low ? 90 : 120)) continue; const y = wave(o.x, o.z), e = 0.9 * o.k; EU.set((y - wave(o.x, o.z + e)) / e * 0.8, o.a, (wave(o.x + e, o.z) - y) / e * 0.8, 'YXZ'); im.setMatrixAt(n++, M.compose(P3.set(o.x, y + 0.02, o.z), Q.setFromEuler(EU), S3.setScalar(o.k))); } im.count = n; im.visible = n > 0; im.instanceMatrix.needsUpdate = true; } }; }   // (only the floes near the lens are drawn at all)

  // ---- the wood and the boulders: the shared field draws only what the lens sees, light versions far away
  const items = [], free = (s, sd, a) => { if (C.FALLS.some((f) => f[1] === sd && Math.abs(s - f[0]) < 4.6 && a < f[2] + 4)) return false; if (sd < 0 && s > 234 && s < 326) return a > 26; if (s > 326 && s < 392) return a > 8; if (s > -10 && s < 50) return a > 11; if (sd > 0 && s > 51 && s < 74) return a > 11; if (s > 398 && s < 462) return a > 11; return a > 3; }, tint = [0xffffff, 0xe6f4ff, 0xd9ecf6, 0xf2fff4];
  { const g = await GL.loadAsync('models/paddling2/forest.glb?v=1'), kit = g.scene, N = low ? 700 : 1150; let n = 0; for (let i = 0; i < N * 3 && n < N; i++) { const s = -88 + 690 * hsh(i, 51), sd = hsh(i, 52) > 0.5 ? 1 : -1, a = 3 + 58 * hsh(i, 53) ** 1.5; if (!free(s, sd, a)) continue; const q = C.at(s, sd * (grids[sd].shore(s) + a), {}); if (noise(q.x / 15 + 40, q.z / 15) < 0.34) continue; const h = FJ.heightAt(q.x, q.z), hx = FJ.heightAt(q.x + 1.6, q.z), hz = FJ.heightAt(q.x, q.z + 1.6), sl = Math.hypot(hx - h, hz - h) / 1.6; if (sl > 1.3 || h < 0.5) continue; if (items.some((o) => Math.abs(o.x - q.x) < 2.6 && Math.abs(o.z - q.z) < 2.6)) continue; const small = hsh(i, 54) > 0.84; items.push({ piece: small ? 'spruce_c' : hsh(i, 55) > 0.5 ? 'spruce' : 'spruce_b', x: q.x, y: h - 0.15 - 0.5 * sl, z: q.z, yaw: 6.28 * hsh(i, 56), scale: (small ? 1 : 0.6) + 0.62 * hsh(i, 57), tint: tint[i % 4] }); n++; }
    // boulders: a rough stone with a cap of snow
    const stone = (v, det) => { const g0 = new THREE.IcosahedronGeometry(1, det).toNonIndexed(), p = g0.attributes.position, c = new Float32Array(p.count * 3), w = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { w.fromBufferAttribute(p, i); const k = 0.78 + 0.42 * hsh(Math.round(w.x * 9) + v * 5, Math.round(w.y * 9) * 3 + Math.round(w.z * 9)); w.multiplyScalar(k); w.y = w.y * 0.72 + 0.3; p.setXYZ(i, w.x * 1.15, w.y, w.z); } g0.computeVertexNormals(); const n = g0.attributes.normal; for (let i = 0; i < p.count; i++) { col.setHex(n.getY(i) > 0.5 ? 0xf6fbff : hsh(Math.floor(i / 3), v) > 0.5 ? 0x7682ae : 0x64709c); if (p.getY(i) < 0.1 && n.getY(i) <= 0.5) col.multiplyScalar(0.8); c.set([col.r, col.g, col.b], i * 3); } g0.setAttribute('color', new THREE.BufferAttribute(c, 3)); g0.deleteAttribute('uv'); return g0; };
    const mm = toyMaterial('stone', { vertexColors: true }); for (let v = 0; v < 3; v++) { const a = new THREE.Mesh(stone(v, 1), mm), b = new THREE.Mesh(stone(v, 0), mm); a.name = 'pdStone' + v; b.name = `pdStone${v}_LOD1`; kit.add(a, b); }
    for (let i = 0; i < 150; i++) { const s = 52 + 350 * hsh(i, 61), sd = hsh(i, 62) > 0.5 ? 1 : -1; if ((sd > 0 && s < 74) || (s > 160 && s < 210) || (sd < 0 && s > 238 && s < 324) || (s > 330 && s < 390) || C.FALLS.some((f) => f[1] === sd && Math.abs(s - f[0]) < 3)) continue; const a = -0.4 + 5 * hsh(i, 63) ** 2, q = C.at(s, sd * (grids[sd].shore(s) + a), {}), k = 0.35 + 1.1 * hsh(i, 64) ** 2; items.push({ piece: 'pdStone' + i % 3, x: q.x, y: Math.max(-0.2, FJ.heightAt(q.x, q.z)) - 0.12 * k, z: q.z, yaw: 6.28 * hsh(i, 65), scale: k }); }
    const far = 300, F = FJ.field = makeField(E, kit, items, { lod: { spruce: [14, 70, 150], spruce_b: [14, 70, 150], spruce_c: [12, 40], pdStone0: [30], pdStone1: [30], pdStone2: [30] }, far, budget: low ? 6200 : innerWidth > innerHeight ? 9000 : 12000 }); void F; }

  const eR = low ? 120 : 150; FJ.update = (cam, wave) => { FJ.field.update(); for (const m of EDGE) { const b = m.geometry.boundingSphere; m.visible = Math.hypot(b.center.x - cam.position.x, b.center.z - cam.position.z) < eR; }   /* (a line of ice 20 cm high shows no further than that) */ if (wave) FJ.rock(cam.position, wave); };
  return FJ;
}
