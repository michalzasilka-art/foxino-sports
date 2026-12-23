// AQUA ISLANDS 3: the new pieces along Michal's river (Blender B, branch aq3/b; blender/aqua3): the wave tunnel, the waterfall edge, running falls and river water, the banks of the last stretch.
//   S.a3 = await addAqua3(E, S, { toyMaterial, low, route, angleAt });      right after this.scenery(...) in aqua.js
//   S.a3.update(dt, E.T);                                                    every frame, after the camera is set
// It hides the map's still falls and its water (meshes "Waterfalls" and "Lagoon water") and draws its own. Everything of one kind is one draw (instances), light versions far away.
const NOISE = `
float aqH(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float aqN(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(aqH(i), aqH(i + vec2(1.0, 0.0)), f.x), mix(aqH(i + vec2(0.0, 1.0)), aqH(i + vec2(1.0, 1.0)), f.x), f.y); }
float aqNet(vec2 p, float t) { float a = aqN(p + vec2(t * 0.55, t * 0.2)), b = aqN(mat2(0.8, -0.6, 0.6, 0.8) * p * 1.13 - vec2(t * 0.35, t * 0.5) + 5.0); return 1.0 - smoothstep(0.015, 0.11, abs(a - b)); }`;   // (the bright net the sun draws through water)
const LIT = 'float lit = smoothstep(-0.15, 0.55, nl) * getShadowMask();';   // (the toy material's own light. Water and foam are bright from inside, so they get less shade)
const own = (m, key, f) => { const f0 = m.onBeforeCompile; m.onBeforeCompile = (sh, r) => { f0(sh, r); f(sh); }; m.customProgramCacheKey = () => 'aq3' + key; m.name = 'Aq_' + key; return m; };
const put = (sh, k, a, b) => { if (!sh[k].includes(a)) console.warn('aqua3: the toy material changed, not found:', a.slice(0, 40)); sh[k] = sh[k].replace(a, b); };

// water that runs over a piece: its painted colours with long soft streaks that travel. wave = up the wall and over the crest, fall = down, pool = round and round
export function aqWater(toyMaterial, mode, U) {
  const Q = { wave: 'vec2 q = vec2(vAq.z, atan(vAq.y - 1.2, -vAq.x) * 5.6); q.x += q.y * 0.22;', fall: 'vec2 q = vec2(vAq.x, -vAq.y);', pool: 'vec2 q = vAq.xz * 0.8;' }[mode], N = { wave: [1.15, 0.13, 0.55, 3.1, 0.22, 1.0, 0.5], fall: [1.7, 0.2, 1.5, 4.3, 0.34, 2.4, 0.75], pool: [1.7, 0.9, 0.12, 4.3, 2.2, 0.2, 0.75] }[mode].map((x) => x.toFixed(3));
  return own(toyMaterial('shiny', { vertexColors: true, own: true, cap: mode === 'wave' ? 0.05 : 0.12, rim: 0.12, keep: 0.5 }), mode, (sh) => { sh.uniforms.uAqT = U.uAqT;
    sh.vertexShader = 'varying vec3 vAq;\n' + sh.vertexShader; put(sh, 'vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\n  vAq = position;');
    put(sh, 'fragmentShader', LIT, mode === 'wave' ? 'float lit = 0.80 + 0.20 * smoothstep(-0.3, 0.6, nl);' : 'float lit = 0.62 + 0.38 * smoothstep(-0.4, 0.5, nl);');
    sh.fragmentShader = 'varying vec3 vAq; uniform float uAqT;' + NOISE + '\n' + sh.fragmentShader; put(sh, 'fragmentShader', '#include <color_fragment>', `#include <color_fragment>
  { ${Q} float t = uAqT, a = aqN(vec2(q.x * ${N[0]}, q.y * ${N[1]} - t * ${N[2]})), b = aqN(vec2(q.x * ${N[3]} + 7.0, q.y * ${N[4]} - t * ${N[5]})), s = smoothstep(0.52, 0.80, a * 0.62 + b * 0.38), d = smoothstep(0.50, 0.22, a * 0.7 + b * 0.3);
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.86, 0.985, 1.0), s * ${N[6]}); diffuseColor.rgb *= 1.0 - d * vec3(0.30, 0.16, 0.06);
    ${mode === 'wave' ? 'float up = smoothstep(2.6, 5.6, vAq.y); diffuseColor.rgb += up * (vec3(0.0, 0.05, 0.03) + vec3(0.12, 0.20, 0.16) * aqNet(q * vec2(0.62, 0.42) - vec2(0.0, t * 0.35), t));' : ''} }`); });   // (the sun shines through the thin water overhead)
}
// foam: white also where it looks away from the sun; it breathes a little
export function aqFoam(toyMaterial, U) { return own(toyMaterial('plastic', { vertexColors: true, own: true, cap: 0.05, rim: 0, keep: 0.5 }), 'foam', (sh) => { sh.uniforms.uAqT = U.uAqT; put(sh, 'fragmentShader', LIT, 'float lit = 0.72 + 0.28 * smoothstep(-0.3, 0.5, nl);');
  sh.vertexShader = 'uniform float uAqT;\n' + sh.vertexShader; put(sh, 'vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\n  transformed += normal * (0.035 * sin(dot(position, vec3(3.1, 2.3, 2.7)) + uAqT * 2.6) + 0.02 * sin(dot(position, vec3(-5.3, 4.1, 6.2)) - uAqT * 3.7));'); }); }

// the river: one ribbon along the lap. The shader knows how far every spot is from the sand: white edge, clear shallow water, turquoise, deep blue in the middle; streaks run along with him
function river(THREE, toyMaterial, U, o, W, tunnel) {
  const { route, low } = o, n = W.L.length, at = (A, u) => { const i = Math.floor(u), f = u - i; return A[((i % n) + n) % n] * (1 - f) + A[(((i + 1) % n) + n) % n] * f; }, G = new THREE.Group(); G.name = 'River';
  const m = own(toyMaterial('shiny', { own: true, cap: 0.1, rim: 0.05, keep: 0.25 }), low ? 'riverL' : 'river', (sh) => { sh.uniforms.uAqT = U.uAqT; sh.uniforms.uTun = { value: new THREE.Vector2(...tunnel) };
    sh.vertexShader = 'attribute vec4 aW; attribute float aE; varying vec4 vW; varying float vE;\n' + sh.vertexShader; put(sh, 'vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\n  vW = aW; vE = aE;');
    put(sh, 'fragmentShader', LIT, 'float lit = 0.50 + 0.50 * getShadowMask();');
    sh.fragmentShader = 'varying vec4 vW; varying float vE; uniform float uAqT; uniform vec2 uTun;' + NOISE + '\n' + sh.fragmentShader; put(sh, 'fragmentShader', '#include <color_fragment>', `
  { float t = uAqT, u = vW.x, q = vW.y, d = min(q + vW.z, vW.w - q), far = length(vViewPosition), nr = 1.0 - smoothstep(28.0, 90.0, far);   // (d = metres to the sand)
    float n1 = aqN(vec2(u * 0.42 - t * 0.55, q * 0.9)), n2 = aqN(vec2(u * 0.11 - t * 0.25, q * 0.33 + 9.0)), dd = d + (n1 - 0.5) * 0.9;
    vec3 c = mix(vec3(0.42, 0.90, 0.80), vec3(0.075, 0.66, 0.78), smoothstep(0.1, 1.9, dd)); c = mix(c, vec3(0.018, 0.36, 0.70), smoothstep(1.6, 4.6, dd)); c = mix(c, vec3(0.006, 0.20, 0.55), smoothstep(3.6, 7.0, dd + (n2 - 0.5) * 3.0) * 0.85);
    float s1 = aqN(vec2(u * 0.17 - t * 1.1, q * 1.7)), s2 = aqN(vec2(u * 0.42 - t * 2.1, q * 3.9 + 3.0)), st = smoothstep(0.58, 0.80, s1 * 0.6 + s2 * 0.4);
    c = mix(c, vec3(0.62, 0.93, 1.0), st * mix(0.20, 0.42, nr)); c *= 1.0 - 0.16 * smoothstep(0.42, 0.2, s1 * 0.7 + s2 * 0.3);
    float tu = smoothstep(uTun.x - 3.0, uTun.x + 5.0, u) * (1.0 - smoothstep(uTun.y - 7.0, uTun.y + 1.0, u));
    #ifndef AQ_LOW
      float net = aqNet(vec2(u, q) * 0.85, t) * nr; c += net * (vec3(0.10, 0.20, 0.15) * (1.0 - smoothstep(1.2, 4.0, d)) + tu * vec3(0.03, 0.20, 0.20));
    #endif
    c *= 1.0 - tu * vec3(0.42, 0.24, 0.12);
    float w = 0.12 + 0.34 * n1, k = 1.05 + 0.35 * sin(t * 0.7 + u * 0.31), f = 1.0 - smoothstep(w, w + 0.12, d); f = max(f, 0.75 * smoothstep(0.13, 0.03, abs(d - k - (n1 - 0.5) * 0.7)) * smoothstep(0.35, 0.6, aqN(vec2(u * 0.5, 3.0))) * nr);
    float lp = 0.10 + 0.5 * s2; f = max(f, 1.0 - smoothstep(lp, lp + 0.22, vE)); f = max(f, 0.8 * smoothstep(6.0, 0.5, vE) * smoothstep(0.52, 0.72, s2));   // (white water where it goes over the edge)
    diffuseColor.rgb = mix(c, vec3(0.93, 0.99, 1.0), clamp(f, 0.0, 1.0)); }`); });
  if (low) m.defines.AQ_LOW = '';
  for (const [u0, u1] of W.reach) { const parts = Math.max(1, Math.round((u1 - u0) / 48));
    for (let p = 0; p < parts; p++) { const a = u0 + (u1 - u0) * p / parts, b = u0 + (u1 - u0) * (p + 1) / parts, R = Math.ceil((b - a) / (low ? 2.4 : 1.6)), P = [], N = [], A = [], Ed = [], I = [], C = 5;
      for (let i = 0; i <= R; i++) { const u = a + (b - a) * i / R, L = at(W.L, u), Rr = at(W.R, u), e = Math.min((u - u0) * 2.2, u1 - u), wide = e < 0.6 ? 0 : 1.1;
        for (const q of [-L - wide, -L * 0.5, 0, Rr * 0.5, Rr + wide]) { const w = route(u, -q); P.push(w[0], 0, w[1]); N.push(0, 1, 0); A.push(u, q, L, Rr); Ed.push(e); } }
      for (let i = 0; i < R; i++) for (let j = 0; j < C - 1; j++) { const v = i * C + j; I.push(v, v + C, v + 1, v + 1, v + C, v + C + 1); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aW', new THREE.Float32BufferAttribute(A, 4)); g.setAttribute('aE', new THREE.Float32BufferAttribute(Ed, 1)); g.setIndex(I);
      const x = new THREE.Vector3().fromArray(P, 0), y = new THREE.Vector3().fromArray(P, C * 3), z = new THREE.Vector3().fromArray(P, 3); if (y.sub(x).cross(z.sub(x)).y < 0) { for (let i = 0; i < I.length; i += 3) { const s = I[i + 1]; I[i + 1] = I[i + 2]; I[i + 2] = s; } g.setIndex(I); }
      g.computeBoundingSphere(); const M = new THREE.Mesh(g, m); M.name = 'River_' + Math.round(a); M.receiveShadow = true; M.userData.noCast = true; G.add(M); } }
  G.userData.mat = m; return G;
}
// soft spray that stands upright over the falls and beside the wave (a cloud that leans to the lens would cut into the falling water, a hard zigzag from above), and drops that fall from its crest
function spray(THREE, U, L, low) {
  const k = low ? 1 : 2, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const C = [], S = [];
  L.forEach(([x, y, z, r], i) => { for (let j = 0; j < k; j++) { C.push(x, y, z, r); S.push((i * 0.37 + j / k) % 1); } }); g.setAttribute('aC', new THREE.InstancedBufferAttribute(new Float32Array(C), 4)); g.setAttribute('aS', new THREE.InstancedBufferAttribute(new Float32Array(S), 1)); g.instanceCount = S.length;
  const m = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }); m.color.setRGB(1, 1, 1);   // (plain white: Aqua Islands is drawn without the filmic curve)
  m.onBeforeCompile = (sh) => { sh.uniforms.uAqT = U.uAqT;
    sh.vertexShader = 'attribute vec4 aC; attribute float aS; uniform float uAqT; varying vec3 vC; varying float vH;\n' + sh.vertexShader.replace('#include <project_vertex>', `float ph = fract(uAqT * 0.16 + aS); vC = vec3(position.xy, sin(ph * 3.1416)); vec4 mvPosition = modelViewMatrix * vec4(aC.xyz + vec3(0.35 * sin(aS * 40.0 + uAqT * 0.4), ph * 0.55 * aC.w, 0.0), 1.0); vC.z *= smoothstep(-64.0, -36.0, mvPosition.z) * smoothstep(-10.0, -19.0, mvPosition.z); vec2 qv = position.xy * aC.w * (0.70 + 0.55 * ph) * vec2(1.25, 0.85); mvPosition.xyz += vec3(qv.x, 0.0, 0.0) + mat3(viewMatrix) * vec3(0.0, qv.y, 0.0); vH = ph * 0.55 * aC.w + qv.y + 0.45; gl_Position = projectionMatrix * mvPosition;`);
    sh.fragmentShader = 'varying vec3 vC; varying float vH;\n' + sh.fragmentShader.replace('#include <map_fragment>', '{ float r = length(vC.xy); diffuseColor.a = pow(max(0.0, 1.0 - r), 1.4) * vC.z * 0.5 * smoothstep(0.0, 0.7, vH); }'); };
  m.customProgramCacheKey = () => 'aq3mist'; const M = new THREE.Mesh(g, m); M.name = 'Spray'; M.frustumCulled = false; M.renderOrder = 6; M.userData.noCast = true; return M;
}
function drops(THREE, toyMaterial, U, L, low) {
  const o = new THREE.OctahedronGeometry(1, low ? 0 : 1), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', o.attributes.position); g.setAttribute('normal', o.attributes.normal); if (o.index) g.setIndex(o.index); const C = [], k = low ? 1 : 3; let a = 11; const rnd = () => { a = (a * 16807) % 2147483647; return a / 2147483647; };
  for (const [x, y, z] of L) for (let j = 0; j < k; j++) C.push(x + (rnd() - 0.5) * 0.4, y - 0.2, z + (rnd() - 0.5) * 0.5, rnd()); g.setAttribute('aC', new THREE.InstancedBufferAttribute(new Float32Array(C), 4)); g.instanceCount = C.length / 4;
  const m = own(toyMaterial('shiny', { color: 0xc9f6ff, own: true, cap: 0.5, rim: 0.1 }), 'drop', (sh) => { sh.uniforms.uAqT = U.uAqT; sh.vertexShader = 'attribute vec4 aC; uniform float uAqT;\n' + sh.vertexShader; put(sh, 'fragmentShader', LIT, 'float lit = 0.85;');
    put(sh, 'vertexShader', '#include <begin_vertex>', `float T = sqrt(aC.y / 4.9), ph = fract(uAqT / (T * 1.9) + aC.w) * 1.9, r = (0.022 + 0.030 * fract(aC.w * 37.0)) * smoothstep(0.0, 0.10, ph) * step(ph, 1.0); float far = -(modelViewMatrix * vec4(aC.xyz - vec3(0.0, aC.y * ph * ph, 0.0), 1.0)).z; r *= smoothstep(4.0, 9.0, far) * smoothstep(34.0, 18.0, far); vec3 transformed = aC.xyz + vec3(0.0, -aC.y * ph * ph, 0.0) + position * vec3(r, r * (1.0 + 1.3 * ph), r);`); });
  const M = new THREE.Mesh(g, m); M.name = 'Drops'; M.frustumCulled = false; M.userData.noCast = true; return M;
}

export async function addAqua3(E, S, o) {
  const { THREE } = E, { toyMaterial, route, angleAt, low } = o, base = o.kit || 'models/aqua/', U = { uAqT: { value: 0 } }, G = new THREE.Group(); G.name = 'Aqua3';
  const [kit, info] = await Promise.all([E.loadGLB(base + (o.kit ? 'aqua3-full.glb' : 'aqua3-kit.glb?v=3')).then((g) => g.scene), fetch(base + 'aqua3.json?v=3').then((r) => r.json())]);
  const M = { M_AqWave: aqWater(toyMaterial, 'wave', U), M_AqFall: aqWater(toyMaterial, 'fall', U), M_AqPool: aqWater(toyMaterial, 'pool', U), M_AqFoam: aqFoam(toyMaterial, U), M_AqWet: toyMaterial('shiny', { vertexColors: true, cap: 0.2, rim: 0.22 }), M_Toy: toyMaterial('plastic', { vertexColors: true, cap: 0.1 }), M_ToyShiny: toyMaterial('shiny', { vertexColors: true }), M_ToyCloth: toyMaterial('cloth', { vertexColors: true, side: THREE.DoubleSide }) };
  kit.updateMatrixWorld(true); const node = (n) => { let r = null; kit.traverse((x) => { if (x.name === n && !r) r = x; }); return r; }, frame = (p, g) => { const q = route(p.u, -(p.r || 0)); g.position.set(q[0], p.y || 0, q[1]); g.rotation.set(0, Math.PI / 2 - angleAt(p.u) + (p.turn || 0), 0); g.scale.setScalar(p.k || 1); g.updateMatrix(); g.updateMatrixWorld(true); return g; };
  // every kind of piece: one draw for each of its light versions, whatever their number. The empty ones stay in the scene (count 0), so all shaders are ready before the race
  const sets = [], tmp = new THREE.Object3D(), mx = new THREE.Matrix4();
  for (const [n, P] of Object.entries(info.pieces)) { const V = ['', '_LOD1', '_LOD2'].map((s) => node(n + s)).filter(Boolean); if (!V.length || !P.places.length) continue;
    const L = V.map((v) => { const A = []; v.traverse((m) => { if (!m.isMesh) return; const I = new THREE.InstancedMesh(m.geometry, M[m.material.name] || M.M_Toy, P.places.length); I.name = n; I.count = 0; I.frustumCulled = false; I.castShadow = I.receiveShadow = false; I.userData.noCast = true; I.userData.M = m.matrixWorld.clone(); G.add(I); A.push(I); }); return A; });
    const b = new THREE.Box3(new THREE.Vector3(...P.min.map((x, i) => Math.min(x, P.max[i]))), new THREE.Vector3(...P.max.map((x, i) => Math.max(x, P.min[i])))), at = P.places.map((p) => { const m = frame(p, tmp).matrix.clone(), bb = b.clone().applyMatrix4(m); return { m, b: bb, s: bb.getBoundingSphere(new THREE.Sphere()), on: -1 }; });
    sets.push({ n, L, at, d: low ? P.detailLow || (P.detail || info.detail).map((x) => x * 0.6) : P.detail || info.detail, hide: P.hide || 1e4 });
    if (P.mist && !low) { const s = spray(THREE, U, P.mist, low); s.userData.upTo = 1; frame(P.places[0], s); G.add(s); sets[sets.length - 1].fx = [s]; } if (P.drops) { const s = drops(THREE, toyMaterial, U, P.drops, low); s.userData.upTo = low ? 1 : 0; frame(P.places[0], s); G.add(s); (sets[sets.length - 1].fx ||= []).push(s); } }
  if (info.river) G.add(river(THREE, toyMaterial, U, o, info.river, info.tunnel));
  E.scene.add(G); if (S.map) S.map.traverse((x) => { const n = x.name + ' ' + (x.parent ? x.parent.name : ''); if (x.isMesh && (/Waterfalls/.test(n) || (info.river && /Lagoon[ _]water/.test(n)))) x.visible = false; });   // (the running water lies where his still water was)
  // the people on both banks of the last stretch (Blender H's crowd): each stands at [u, metres to his right, height] and looks at the river, a little towards the riders who come
  let CR = null; if (o.people !== false && info.people?.length) { try { const { makeCrowd } = await import('../toy/crowd/toycrowd2.js?v=4');
    const at = info.people.map(([u, r, y]) => { const q = route(u, -r), a = angleAt(u), s = r > 0 ? 1 : -1; return { x: q[0], y, z: q[1], face: Math.atan2(Math.sin(a) * s, -Math.cos(a) * s) + s * 0.35, u: (u - 480) / 125 }; });
    CR = makeCrowd(E, low ? at.filter((_, i) => i % 2 === 0) : at, { toyMaterial, season: 'summer', colors: o.colors || 'paddling', low, calm: 0 }); await CR.ready; } catch (e) { console.warn('aqua3: no crowd', e); } }
  const fr = new THREE.Frustum(), LOWK = low ? 0.6 : 1;
  return { root: G, info, sets, U, M, crowd: CR, update(dt, t, him) { U.uAqT.value = t % 1000; const cam = E.camera, c = cam.position; if (CR) CR.update(dt, cam, him || S.ski?.position); cam.updateMatrixWorld(); fr.setFromProjectionMatrix(mx.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    for (const q of sets) { let ch = false, near = 9; for (const p of q.at) { let i = -1; if (fr.intersectsSphere(p.s)) { const d = p.b.distanceToPoint(c); if (d < q.hide * LOWK) i = Math.min(q.L.length - 1, d > q.d[1] ? 2 : d > q.d[0] ? 1 : 0); } if (i !== p.on) { p.on = i; ch = true; } if (i >= 0 && i < near) near = i; }
      if (q.fx) for (const s of q.fx) s.visible = near <= s.userData.upTo;   // (mist and drops fade in with the distance, so nobody sees them come)
      if (ch) q.L.forEach((A, l) => { for (const I of A) { let k = 0; for (const p of q.at) if (p.on === l) I.setMatrixAt(k++, mx.multiplyMatrices(p.m, I.userData.M)); I.count = k; I.instanceMatrix.needsUpdate = true; } }); } } };
}
