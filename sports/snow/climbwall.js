// The mountain face of the new Summit Club (Blender F): blender/climb5-wall/world1.py builds it, this puts it into the climb.
//   const W = await addWall(E, S, { low, THREE })      W.tick() once a frame (the climbers' shadows on the rock), W.depth(u, h): how far the rock stands in front of the plane of the holds
// The rock carries its own colour and how open every point is (alpha); the sun's shadows come from one look at the wall from the sun's side, drawn once when it loads: sharp, and nothing to pay later.
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
const DIR = new URL('./models/climb5/', import.meta.url).href, V = 1, NCAP = 8;
const VS = `attribute vec4 color; varying vec3 vP, vN; varying vec4 vC; void main() { vC = color; vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; vN = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * viewMatrix * w; }`;
const FS = `uniform highp sampler2DShadow tSun; uniform mat4 uM; uniform float uT; uniform vec3 uS, uSunC, uSky, uDeep, uBounce; uniform vec4 uA[${NCAP}], uB[${NCAP}]; varying vec3 vP, vN; varying vec4 vC;
void main() { vec3 N = normalize(vN); float nl = dot(N, uS); vec3 q = (uM * vec4(vP + N * 0.035, 1.0)).xyz; q.z -= 0.0012 + 0.003 * (1.0 - clamp(nl, 0.0, 1.0));
  float sh = 0.28 * texture(tSun, q) + 0.18 * (texture(tSun, q + vec3(1.1, 0.4, 0.0) * uT) + texture(tSun, q + vec3(-0.4, 1.1, 0.0) * uT) + texture(tSun, q + vec3(-1.1, -0.4, 0.0) * uT) + texture(tSun, q + vec3(0.4, -1.1, 0.0) * uT));
  for (int i = 0; i < ${NCAP}; i++) { if (uA[i].w <= 0.0) continue; vec3 a = uA[i].xyz - vP, c = uB[i].xyz - vP; float da = dot(a, uS); if (da < 0.02) continue; vec3 a2 = a - uS * da, c2 = c - uS * dot(c, uS), e = c2 - a2; float t = clamp(-dot(a2, e) / max(dot(e, e), 1e-5), 0.0, 1.0), w = 0.035 + 0.05 * min(da, 2.0); sh *= 1.0 - (1.0 - smoothstep(uA[i].w - w, uA[i].w + w, length(a2 + e * t))) * (1.0 - smoothstep(1.6, 3.2, da)); }
  float o = vC.a, up = 0.5 + 0.5 * N.y; vec3 amb = mix(uDeep, uSky, smoothstep(0.05, 0.95, o)) * (0.72 + 0.28 * up) + uBounce * (1.0 - up) * o; vec3 lit = amb + uSunC * smoothstep(-0.05, 1.0, nl) * sh;
  gl_FragColor = vec4(vC.rgb * lit, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
// where the rock is hollow and there is nothing to hold: [route, last hold's row, next hold's row] (he leaps from one to the other)
export let SUN = null;
export const LEAPS = [[0, 18, 22]];
export async function addWall(E, S, { low = false, THREE, world = 1 } = {}) {
  SUN = new THREE.Vector3(0.66, 0.62, -0.50); const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const v = '?v=' + (window.WALL_V || V);
  const G = await L.loadAsync(DIR + `wall-${world}.glb` + v);
  const v4 = () => Array.from({ length: NCAP }, () => new THREE.Vector4(0, 0, 0, 0)), U = { tSun: { value: null }, uM: { value: new THREE.Matrix4() }, uT: { value: 0 }, uS: { value: SUN.clone().normalize() },
    uSunC: { value: new THREE.Color(1.95, 1.62, 1.14) }, uSky: { value: new THREE.Color(0.53, 0.57, 0.90) }, uDeep: { value: new THREE.Color(0.22, 0.19, 0.42) }, uBounce: { value: new THREE.Color(0.16, 0.17, 0.10) }, uA: { value: v4() }, uB: { value: v4() } };
  const mat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: FS }); mat.name = 'Wall'; const leaf = mat.clone(); leaf.uniforms = U; leaf.side = THREE.DoubleSide; leaf.name = 'WallLeaf';
  const root = G.scene; root.name = 'Wall' + world; root.traverse((o) => { if (!o.isMesh) return; o.material = /Leaf/.test(o.material.name) ? leaf : mat; o.castShadow = o.receiveShadow = false; o.userData.noCast = true; }); E.scene.add(root); root.updateMatrixWorld(true);
  sunLook(E.renderer, root, U, THREE, low ? 1024 : 2048);
  hideOld(S, world); const D = depths(root, THREE);
  // the climbers' shadows: his body, arms and legs, the others' bodies
  const a = new THREE.Vector3(), cap = (i, x, y, r) => { if (i >= NCAP) return; if (!x || !y) { U.uA.value[i].w = 0; return; } x.getWorldPosition(a); U.uA.value[i].set(a.x, a.y, a.z, r); y.getWorldPosition(a); U.uB.value[i].set(a.x, a.y, a.z, 0); };
  const tick = () => { let i = 0; const me = S.me; if (me && me.B) { const B = me.B; cap(i++, B.hips, B.head, 0.17); cap(i++, B.armL, B.handL, 0.055); cap(i++, B.armR, B.handR, 0.055); cap(i++, B.hips, B.footL, 0.08); cap(i++, B.hips, B.footR, 0.08); }
    for (const C of S.all || []) if (C !== me && C.B && i < NCAP) cap(i++, C.root.visible ? C.B.hips : null, C.B.head, 0.17); while (i < NCAP) cap(i++); };
  return { root, mat, U, tick, depth: D.at, D, bare: (C, r) => LEAPS.some(([l, a, b]) => C.lane === l && r > a && r < b) };
}
// the wall seen from the sun, once
function sunLook(R, root, U, THREE, N) { const b = new THREE.Box3().setFromObject(root), c = b.getCenter(new THREE.Vector3()), S = U.uS.value, cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 60); cam.position.copy(c).addScaledVector(S, 30); cam.up.set(0, 1, 0); cam.lookAt(c); cam.updateMatrixWorld(true);
  const p = new THREE.Vector3(), q = new THREE.Box3(); for (let i = 0; i < 8; i++) q.expandByPoint(p.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).applyMatrix4(cam.matrixWorldInverse));
  cam.left = q.min.x; cam.right = q.max.x; cam.bottom = q.min.y; cam.top = q.max.y; cam.near = Math.max(0.1, -q.max.z - 0.5); cam.far = -q.min.z + 0.5; cam.updateProjectionMatrix();
  const D = new THREE.DepthTexture(N, N, THREE.UnsignedIntType); D.compareFunction = THREE.LessEqualCompare; D.minFilter = D.magFilter = THREE.LinearFilter; const T = new THREE.WebGLRenderTarget(N, N, { depthTexture: D, generateMipmaps: false });
  const sc = new THREE.Scene(), m = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false }), par = root.parent, t0 = R.getRenderTarget(), au = R.autoClear, sh = R.shadowMap.enabled; sc.overrideMaterial = m; root.removeFromParent(); sc.add(root); const fc = []; root.traverse((o) => { fc.push([o, o.visible]); o.visible = true; });
  R.shadowMap.enabled = false; R.autoClear = true; R.setRenderTarget(T); R.clear(); R.render(sc, cam); R.setRenderTarget(t0); R.autoClear = au; R.shadowMap.enabled = sh; for (const [o, v] of fc) o.visible = v; root.removeFromParent(); if (par) par.add(root); root.updateMatrixWorld(true); m.dispose();
  U.tSun.value = D; U.uT.value = 1 / N; U.uM.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse); return T; }
// Michal's old bricks, shelves and plants of this world go; the ground, the ledge between the worlds, flags and mountains stay
function hideOld(S, world) { const X = S.sc; if (!X) return; const y0 = (world - 1) * 17.5, y1 = world * 17.5, ib = new Set();
  for (const o of X.SC.objects) { if (!o._ib || o.alt || /mountain|cloud|flag|summit|meadow/.test(o.tag || '')) continue; if (o.tag === 'deck' && Math.abs(o.max[1] - y1) > 0.3) continue; const m = o.mid[1]; if (m < y0 + (world > 1 ? 0.2 : -9) || m > y1 - 0.05 && o.tag !== 'deck') continue; if (world === 1 && o.max[1] < 1.2 && o.mid[2] > 1.2) continue; o._ib.array.fill(0, o._at, o._at + o.count * 9); ib.add(o._ib); } for (const b of ib) b.needsUpdate = true; }
// the rock's depth in 5 cm cells, from the triangles (for feet, holds and slabs)
function depths(root, THREE) { const X0 = -10, Y0 = -1, K = 0.05, W = 400, H = 380, Z = new Float32Array(W * H).fill(-2), v = [0, 1, 2].map(() => new THREE.Vector3());
  root.traverse((o) => { if (!o.isMesh || /Leaf/.test(o.material.name)) return; const P = o.geometry.attributes.position, I = o.geometry.index; for (let i = 0; i < I.count; i += 3) { for (let k = 0; k < 3; k++) v[k].fromBufferAttribute(P, I.getX(i + k)).applyMatrix4(o.matrixWorld);
      const [a, b, c] = v.map((q) => [(q.x - X0) / K, (q.y - Y0) / K, -q.z]), A = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (Math.abs(A) < 1e-6) continue;
      const x0 = Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0]))), x1 = Math.min(W - 1, Math.floor(Math.max(a[0], b[0], c[0]))), y0 = Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1]))), y1 = Math.min(H - 1, Math.floor(Math.max(a[1], b[1], c[1])));
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / A, w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / A; if (u < 0 || w < 0 || u + w > 1) continue; const z = a[2] + u * (b[2] - a[2]) + w * (c[2] - a[2]); if (z > Z[y * W + x]) Z[y * W + x] = z; } } });
  return { Z, X0, Y0, K, W, H, at: (u, h) => Z[Math.max(0, Math.min(H - 1, Math.round((h - Y0) / K))) * W + Math.max(0, Math.min(W - 1, Math.round((u - X0) / K)))] }; }
