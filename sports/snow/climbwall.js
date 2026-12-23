// The mountain face of the new Summit Club (Blender F): blender/climb5-wall/world1.py .. world4.py build it, this puts it into the climb.
//   const W = await addWalls(E, S, { low, THREE })      W.tick() once a frame (the climbers' shadows on the rock), W.depth(u, h) (game x and y): how far the rock stands in front of the plane of the holds
// The rock carries its own colour and how open every point is (alpha); the sun's shadows come from one look at the wall from the sun's side, drawn once when it loads: sharp, and nothing to pay later.
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
const DIR = new URL('./models/climb5/', import.meta.url).href, V = 1, NCAP = 8;
const VS = `attribute vec4 color; varying vec3 vP, vN; varying vec4 vC; void main() { vC = color; vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; vN = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * viewMatrix * w; }`;
const FS = `uniform highp sampler2DShadow tSun; uniform mat4 uM; uniform vec2 uT; uniform vec3 uS, uSunC, uSky, uDeep, uBounce, uFireC; uniform vec4 uFire; uniform vec4 uA[${NCAP}], uB[${NCAP}]; varying vec3 vP, vN; varying vec4 vC;
void main() { vec3 N = normalize(vN); float nl = dot(N, uS); vec3 q = (uM * vec4(vP + N * 0.035, 1.0)).xyz; q.z -= 0.0012 + 0.003 * (1.0 - clamp(nl, 0.0, 1.0)); vec2 t = uT;
  float sh = q.y < 0.004 ? 1.0 : 0.28 * texture(tSun, q) + 0.18 * (texture(tSun, q + vec3(1.1 * t.x, 0.4 * t.y, 0.0)) + texture(tSun, q + vec3(-0.4 * t.x, 1.1 * t.y, 0.0)) + texture(tSun, q + vec3(-1.1 * t.x, -0.4 * t.y, 0.0)) + texture(tSun, q + vec3(0.4 * t.x, -1.1 * t.y, 0.0)));
  for (int i = 0; i < ${NCAP}; i++) { if (uA[i].w <= 0.0) continue; vec3 a = uA[i].xyz - vP, c = uB[i].xyz - vP; float da = dot(a, uS); if (da < 0.02) continue; vec3 a2 = a - uS * da, c2 = c - uS * dot(c, uS), e = c2 - a2; float t = clamp(-dot(a2, e) / max(dot(e, e), 1e-5), 0.0, 1.0), w = 0.035 + 0.05 * min(da, 2.0); sh *= 1.0 - (1.0 - smoothstep(uA[i].w - w, uA[i].w + w, length(a2 + e * t))) * (1.0 - smoothstep(1.6, 3.2, da)); }
  float o = vC.a, up = 0.5 + 0.5 * N.y; vec3 amb = mix(uDeep, uSky, smoothstep(0.05, 0.95, o)) * (0.72 + 0.28 * up) + uBounce * (1.0 - up) * o; vec3 lit = amb + uSunC * smoothstep(-0.05, 1.0, nl) * sh;
  if (uFire.w > 0.0) { vec3 f = uFire.xyz - vP; float r = length(f), g = max(0.0, 1.0 - r / uFire.w); lit += uFireC * g * g * (0.3 + 0.7 * max(0.0, dot(N, f / max(r, 0.01)))) * (0.4 + 0.6 * o); }
  vec3 c = vC.rgb * lit;
#ifdef ICE
  vec3 V = normalize(cameraPosition - vP); float fr = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 3.0), sp = pow(clamp(dot(N, normalize(V + uS)), 0.0, 1.0), 70.0); c += vC.rgb * uSky * 0.18 * o; c = mix(c, vec3(0.62, 0.84, 1.05) * (0.45 + 0.55 * o), 0.45 * fr); c += vec3(1.1, 1.05, 0.95) * sp * sh * 0.9;
#endif
  gl_FragColor = vec4(c, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const FAR = `varying vec4 vC; void main() { gl_FragColor = vec4(vC.rgb, 1.0);
  #include <colorspace_fragment>
}`;
// The four worlds. files: what stands in models/climb5; every one is built from y = 0 and lifted here to its place. sun, sky, deep (corners), bounce (from below): the light;
// leaps: [route, last hold's row, next hold's row], rows from the bottom of the world: hollow rock with nothing to hold, he leaps; fire: [X, y, d, reach in m, colour]: a warm light that flickers;
// low: lighter models (blender/climb5-wall/lite.cjs makes them from the finished ones) for weak phones, and on High for what is far from the lens; dust: [X, y, d, half width, how far it falls, colour]: snow (sand) that trickles from the upper lip of the gap he leaps over;
// holds: { route: colour }: here his holds have a colour of their own (orange on sandstone is hard to see); W.hold(route, row) gives it to the game, null: the route's own colour
export const WALLS = {
  1: { files: ['wall-1', 'foot-1', 'set-camp'], low: ['wall-1-low', 'foot-1-low', 'set-camp'], sun: [1.84, 1.60, 1.18], sky: [0.51, 0.57, 0.84], deep: [0.31, 0.29, 0.54], bounce: [0.15, 0.18, 0.10], leaps: [[0, 18, 22]] },
  2: { files: ['wall-2'], low: ['wall-2-low'], sun: [1.98, 1.60, 1.12], sky: [0.56, 0.55, 0.84], deep: [0.42, 0.31, 0.54], bounce: [0.26, 0.17, 0.10], leaps: [[0, 30, 34]], dust: [1.7, 12.12, -0.05, 0.75, 0.95, [1.0, 0.86, 0.62]], holds: { 0: 0x0a88e0 } },
  3: { files: ['wall-3'], low: ['wall-3-low'], sun: [1.52, 1.44, 1.36], sky: [0.50, 0.57, 0.84], deep: [0.26, 0.25, 0.50], bounce: [0.13, 0.15, 0.22], leaps: [[0, 26, 30]], fire: [0, 7.15, 1.00, 4.8, [2.5, 1.10, 0.34]], dust: [1.7, 10.72, -0.02, 1.15, 1.10, [0.96, 0.98, 1.0]] },
  4: { files: ['wall-4'], low: ['wall-4-low'], sun: [1.70, 1.66, 1.52], sky: [0.50, 0.68, 1.02], deep: [0.20, 0.38, 0.68], bounce: [0.12, 0.22, 0.30], leaps: [[0, 30, 34]] } };
export const H = 17.5;
// all worlds at once: const W = await addWalls(E, S, { low, THREE, worlds: [1, 2, 3, 4] })
export async function addWalls(E, S, { low = false, THREE, worlds = [1, 2, 3, 4] } = {}) { const L = await Promise.all(worlds.map((world) => addWall(E, S, { low, THREE, world }).catch((e) => { console.warn('wall', world, e.message || e); return null; }))), A = L.filter(Boolean), of = (h) => A.find((w) => w.world === Math.min(4, Math.floor(Math.max(0, h) / H) + 1));
  return { list: A, tick: () => { const y = E.camera.position.y; for (const w of A) w.lod(E.camera.position); for (const w of A) if (Math.abs(y - (w.world - 0.5) * H) < H / 2 + 14) w.tick(); }, depth: (u, h) => { const w = of(h); return w ? w.depth(u, h) : null; }, bare: (C, r) => A.some((w) => w.bare(C, r)), hold: (l, r) => { const k = WALLS[Math.floor(r / 48) + 1]; return k && k.holds && k.holds[l] || null; }, remove: () => { for (const w of A) w.root.removeFromParent(); } }; }
export async function addWall(E, S, { low = false, THREE, world = 1 } = {}) { const K = WALLS[world], y0 = (world - 1) * H, col = (c) => ({ value: new THREE.Color(...c) });
  const SUN = new THREE.Vector3(0.66, 0.62, -0.50), L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const v = '?v=' + (window.WALL_V || V);
  const get = (f) => L.loadAsync(DIR + f + '.glb' + v), lite = low ? [] : (K.low || []).filter((f) => !K.files.includes(f)), [[G, ...F], Z] = await Promise.all([Promise.all(((low && K.low) || K.files).map(get)), Promise.all(lite.map((f) => get(f).catch(() => null)))]);
  const v4 = () => Array.from({ length: NCAP }, () => new THREE.Vector4(0, 0, 0, 0)), U = { tSun: { value: null }, uM: { value: new THREE.Matrix4() }, uT: { value: new THREE.Vector2() }, uS: { value: SUN.clone().normalize() },
    uSunC: col(K.sun), uSky: col(K.sky), uDeep: col(K.deep), uBounce: col(K.bounce), uFire: { value: K.fire ? new THREE.Vector4(-K.fire[0], K.fire[1] + y0, -K.fire[2], K.fire[3]) : new THREE.Vector4(0, 0, 0, 0) }, uFireC: col(K.fire ? K.fire[4] : [0, 0, 0]), uA: { value: v4() }, uB: { value: v4() } };
  const mat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: FS }); mat.name = 'Wall'; const leaf = mat.clone(); leaf.uniforms = U; leaf.side = THREE.DoubleSide; leaf.name = 'WallLeaf'; const ice = mat.clone(); ice.uniforms = U; ice.defines = { ICE: 1 }; ice.name = 'WallIce';
  const far = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FAR }); far.name = 'WallFar';   // (the valley: its light and the air before it are in its colours)
  const dressed = (o) => { if (!o.isMesh) return; o.material = /Leaf/.test(o.material.name) ? leaf : /Far|Glow/.test(o.material.name) ? far : /Ice/.test(o.material.name) ? ice : mat; o.castShadow = o.receiveShadow = false; o.userData.noCast = true; }; const root = new THREE.Group(); root.name = 'Wall' + world; root.position.y = y0; root.add(G.scene); for (const f of F) root.add(f.scene); root.traverse(dressed); E.scene.add(root); root.updateMatrixWorld(true);
  sunLook(E.renderer, root, U, THREE, low ? 960 : 1536); const lod = farParts(root, Z.filter(Boolean).map((f) => f.scene), dressed, THREE);
  const dust = K.dust && Dust(K.dust, y0, THREE, low); if (dust) root.add(dust);
  const lamp = K.fire && !low ? new THREE.PointLight(0xff8436, 0, 4.4, 1.5) : null; if (lamp) { lamp.position.set(-K.fire[0], K.fire[1], -K.fire[2] - 0.25); lamp.castShadow = false; root.add(lamp); }   // the same fire on the climbers (the rock has it in its own shader); always there, so no material is made anew when he comes by
  hideOld(S, world);
  const D = depths(G.scene, THREE, y0 - 1);
  // the climbers' shadows: his body, arms and legs, the others' bodies
  const a = new THREE.Vector3(), cap = (i, x, y, r) => { if (i >= NCAP) return; if (!x || !y) { U.uA.value[i].w = 0; return; } x.getWorldPosition(a); U.uA.value[i].set(a.x, a.y, a.z, r); y.getWorldPosition(a); U.uB.value[i].set(a.x, a.y, a.z, 0); };
  const fc = U.uFireC.value.clone(); const tick = () => { let i = 0; if (dust) dust.material.uniforms.t.value = E.T || 0; if (K.fire) { const t = E.T || 0; const q = 0.86 + 0.09 * Math.sin(t * 11) * Math.sin(t * 7.3) + 0.05 * Math.sin(t * 23); U.uFireC.value.copy(fc).multiplyScalar(q); if (lamp) lamp.intensity = 11 * q; } const me = S.me; if (me && me.B) { const B = me.B; cap(i++, B.hips, B.head, 0.17); cap(i++, B.armL, B.handL, 0.055); cap(i++, B.armR, B.handR, 0.055); cap(i++, B.hips, B.footL, 0.08); cap(i++, B.hips, B.footR, 0.08); }
    for (const C of S.all || []) if (C !== me && C.B && i < NCAP) cap(i++, C.root.visible ? C.B.hips : null, C.B.head, 0.17); while (i < NCAP) cap(i++); };
  return { world, root, mat, U, tick, lod, depth: D.at, D, bare: (C, r) => K.leaps.some(([l, a, b]) => C.lane === l && r - (world - 1) * 48 > a && r - (world - 1) * 48 < b) };
}
// High: a part of the wall that is far from the lens is drawn with its light version (the same part, the same edge, 40 % of the triangles). The named node is switched; its meshes stay free for the haze (climb5world.js) and for what is out of the picture (climb5act.js)
const FARM = +(new URLSearchParams(location.search).get('wfar') ?? 11);
function farParts(root, Z, dressed, THREE) { const P = [], part = /^[A-Z]\d_\d+$/; for (const z of Z) z.traverse((o) => { if (!part.test(o.name)) return; const near = root.getObjectByName(o.name); if (near) P.push({ near, far: o, box: new THREE.Box3().setFromObject(near), on: null }); }); for (const z of Z) { z.traverse(dressed); root.add(z); } root.updateMatrixWorld(true);
  return (c) => { for (const p of P) { const f = p.box.distanceToPoint(c) > FARM + (p.on ? -0.6 : 0.6); if (f !== p.on) { p.on = f; p.far.visible = f; p.near.visible = !f; } } }; }
// the wall seen from the sun, once
function sunLook(R, root, U, THREE, N) { const b = new THREE.Box3(), M = []; root.traverse((o) => { if (o.isMesh && o.material.name !== 'WallFar') { M.push(o); b.expandByObject(o); } }); b.min.y = Math.max(b.min.y, root.position.y - 12); const c = b.getCenter(new THREE.Vector3()), S = U.uS.value, cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 60); cam.position.copy(c).addScaledVector(S, 30); cam.up.set(0, 1, 0); cam.lookAt(c); cam.updateMatrixWorld(true);
  const p = new THREE.Vector3(), q = new THREE.Box3(); for (let i = 0; i < 8; i++) q.expandByPoint(p.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).applyMatrix4(cam.matrixWorldInverse));
  cam.left = q.min.x; cam.right = q.max.x; cam.bottom = q.min.y; cam.top = q.max.y; cam.near = Math.max(0.1, -q.max.z - 0.5); cam.far = -q.min.z + 0.5; cam.updateProjectionMatrix(); const H = Math.min(4096, Math.round(N * (cam.top - cam.bottom) / (cam.right - cam.left)));
  const D = new THREE.DepthTexture(N, H, THREE.UnsignedIntType); D.compareFunction = THREE.LessEqualCompare; D.minFilter = D.magFilter = THREE.LinearFilter; const T = new THREE.WebGLRenderTarget(N, H, { depthTexture: D, generateMipmaps: false });
  const sc = new THREE.Scene(), m = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false }), par = root.parent, t0 = R.getRenderTarget(), au = R.autoClear, sh = R.shadowMap.enabled; sc.overrideMaterial = m; root.removeFromParent(); sc.add(root); const fc = []; root.traverse((o) => { fc.push([o, o.visible]); o.visible = !o.isMesh || M.includes(o); });
  R.shadowMap.enabled = false; R.autoClear = true; R.setRenderTarget(T); R.clear(); R.render(sc, cam); R.setRenderTarget(t0); R.autoClear = au; R.shadowMap.enabled = sh; for (const [o, v] of fc) o.visible = v; root.removeFromParent(); if (par) par.add(root); root.updateMatrixWorld(true); m.dispose();
  U.tSun.value = D; U.uT.value.set(1 / N, 1 / H); U.uM.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse); return T; }
// Michal's old bricks, shelves and plants of this world go; mountains and clouds stay; in world 1 my own ground takes the place of his meadow, deck, fences and of the grass bank
function hideOld(S, world) { const X = S.sc; if (!X) return; if (world === 1 && S.startStep) S.startStep.visible = false; const y0 = (world - 1) * 17.5, y1 = world * 17.5, ib = new Set();
  for (const o of X.SC.objects) { if (!o._ib || o.alt || /mountain|cloud|summit/.test(o.tag || '') || o.tag === 'flag' && o.max[1] > 3) continue; if (o.tag === 'deck' && Math.abs(o.max[1] - y1) > 0.3 && !(world === 1 && o.max[1] < 0.3)) continue; const m = o.mid[1]; if (m < y0 + (world > 1 ? 0.2 : -9) || m > y1 - 0.05 && o.tag !== 'deck') continue; o._ib.array.fill(0, o._at, o._at + o.count * 9); ib.add(o._ib); } for (const b of ib) b.needsUpdate = true; }
// the rock's depth in 5 cm cells, from the triangles (for feet, holds and slabs)
function depths(root, THREE, Y0) { const X0 = -10, K = 0.05, W = 400, H = 380, Z = new Float32Array(W * H).fill(-2), v = [0, 1, 2].map(() => new THREE.Vector3());
  root.traverse((o) => { if (!o.isMesh || /Leaf/.test(o.material.name)) return; const P = o.geometry.attributes.position, I = o.geometry.index; for (let i = 0; i < I.count; i += 3) { for (let k = 0; k < 3; k++) v[k].fromBufferAttribute(P, I.getX(i + k)).applyMatrix4(o.matrixWorld);
      const [a, b, c] = v.map((q) => [(q.x - X0) / K, (q.y - Y0) / K, -q.z]), A = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (Math.abs(A) < 1e-6) continue;
      const x0 = Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0]))), x1 = Math.min(W - 1, Math.floor(Math.max(a[0], b[0], c[0]))), y0 = Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1]))), y1 = Math.min(H - 1, Math.floor(Math.max(a[1], b[1], c[1])));
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / A, w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / A; if (u < 0 || w < 0 || u + w > 1) continue; const z = a[2] + u * (b[2] - a[2]) + w * (c[2] - a[2]); if (z > Z[y * W + x]) Z[y * W + x] = z; } } });
  return { Z, X0, Y0, K, W, H, at: (u, h) => Z[Math.max(0, Math.min(H - 1, Math.round((h - Y0) / K))) * W + Math.max(0, Math.min(W - 1, Math.round((u - X0) / K)))] }; }
// what trickles into the gap: little soft balls, moved by the graphics chip alone
function Dust([X, y, d, w, fall, c], y0, THREE, low) { const n = low ? 16 : 44, P = new Float32Array(n * 3), R = new Float32Array(n * 4), g = new THREE.BufferGeometry(), r = (i, k) => { const v = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - Math.floor(v); };
  for (let i = 0; i < n; i++) { const u = (Math.floor(r(i, 0) * 3) - 1) * 0.62 + (r(i, 1) - 0.5) * 0.5; P.set([-(X + w * u), y, -(d + (r(i, 2) - 0.5) * 0.16)], i * 3); R.set([r(i, 3), 0.55 + 0.5 * r(i, 4), r(i, 5) - 0.5, 0.6 + 0.8 * r(i, 6)], i * 4); }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('r', new THREE.BufferAttribute(R, 4));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, f: { value: fall }, c: { value: new THREE.Color(...c) } },
    vertexShader: 'attribute vec4 r; uniform float t, f; varying float a; void main() { float k = fract(r.x + t * 0.42 * r.y); vec3 p = position; p.y -= f * k * (0.35 + 0.65 * k); p.x += r.z * 0.22 * k; a = smoothstep(0.0, 0.08, k) * (1.0 - smoothstep(0.65, 1.0, k)); vec4 q = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * q; gl_PointSize = r.w * 0.055 * projectionMatrix[1][1] * H / -q.z; }'.replace('H', '(' + (0.5 * (window.innerHeight * Math.min(2, window.devicePixelRatio || 1))).toFixed(1) + ')'),
    fragmentShader: 'uniform vec3 c; varying float a; void main() { float d = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(c, a * 0.9 * (1.0 - smoothstep(0.55, 1.0, d))); if (gl_FragColor.a < 0.01) discard;\n#include <colorspace_fragment>\n}' });
  const o = new THREE.Points(g, m); o.name = 'WallDust'; o.frustumCulled = true; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(-X, y - fall / 2, -d), fall + w); o.castShadow = false; o.userData.noCast = true; return o; }
