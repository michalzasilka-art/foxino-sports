// The things of the new Summit Club that aren't the wall (Blender H): blender/climb5-set builds them, sports/snow/models/climb5/set-*.glb. How to use every piece: blender/climb5-set/SET-USE.md
//   const SET = await loadSet({ THREE, R: E.renderer, W, WALLS });      W = what addWalls gave back (its light and its sun shadows are shared), SET.geo('Hold_Jug'), SET.pt('Grip_Jug'), SET.mat ...
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
const DIR = new URL('./models/climb5/', import.meta.url).href, V = 1, NW = 4, H = 17.5;
const VS = `attribute vec4 color; uniform vec3 uTint; varying vec3 vP, vN, vT; varying vec4 vC; void main() { vC = color; vT = uTint; mat4 M = modelMatrix;
#ifdef USE_INSTANCING
  M = modelMatrix * instanceMatrix;
#endif
#ifdef USE_INSTANCING_COLOR
  vT *= instanceColor;
#endif
  vec4 w = M * vec4(position, 1.0); vP = w.xyz; mat3 m = mat3(M); vec3 n = normal / vec3(dot(m[0], m[0]), dot(m[1], m[1]), dot(m[2], m[2])); vN = m * n; gl_Position = projectionMatrix * viewMatrix * w; }`;
// the same light as the rock (climbwall.js), for every height its world's: sun, sky, violet corners, light from below, the rock's sun shadow; and a clear shine on top.
// the climber's colour goes on grey points only; blue-grey points = steel, nearly white ones = chalk
const FS = `uniform highp sampler2DShadow tS0, tS1, tS2, tS3; uniform mat4 uM[4]; uniform vec3 uS, uSun[4], uSky[4], uDeep[4], uBounce[4]; uniform float uShine, uHas[4], uTinted, uLift; varying vec3 vP, vN, vT; varying vec4 vC;
float shade(int i, vec3 p) { if (uHas[i] < 0.5) return 1.0; vec3 q = (uM[i] * vec4(p, 1.0)).xyz; q.z -= 0.0018; if (q.x < 0.0 || q.x > 1.0 || q.y < 0.004 || q.y > 1.0) return 1.0; return i == 0 ? texture(tS0, q) : i == 1 ? texture(tS1, q) : i == 2 ? texture(tS2, q) : texture(tS3, q); }
void main() { vec3 N = normalize(vN), E = normalize(cameraPosition - vP); float nl = dot(N, uS), h = clamp(vP.y / ${H.toFixed(1)} - 0.5, 0.0, 3.0), f = smoothstep(0.40, 0.60, fract(h)); int a = int(floor(h)), b = min(3, a + 1);
  int i = int(clamp(floor(vP.y / ${H.toFixed(1)}), 0.0, 3.0)); float sh = shade(i, vP + N * 0.03), o = vC.a, up = 0.5 + 0.5 * N.y;
  vec3 sun = mix(uSun[a], uSun[b], f), sky = mix(uSky[a], uSky[b], f), deep = mix(uDeep[a], uDeep[b], f), bounce = mix(uBounce[a], uBounce[b], f);
  vec3 c = vC.rgb; if (uTinted > 0.5) { float g = max(c.r, c.b), k = smoothstep(1.10, 1.35, c.b / max(c.r, 0.001)), w = smoothstep(0.50, 0.62, g); c = mix(mix(vT * min(1.0, g * 1.22), vec3(0.50, 0.48, 0.47), w * 0.7), c, k); } else c *= vT;
  vec3 amb = mix(deep, sky, smoothstep(0.05, 0.95, o)) * (0.72 + 0.28 * up) + bounce * (1.0 - up) * o, lit = amb + sun * smoothstep(-0.05, 1.0, nl) * sh;
  vec3 R = reflect(-E, N); float s = pow(max(0.0, dot(normalize(uS + E), N)), 60.0) * sh * 0.8 + 0.22 * pow(1.0 - max(0.0, dot(N, E)), 3.0) * o + 0.16 * smoothstep(0.35, 0.75, R.y) * o;
  gl_FragColor = vec4(c * lit + (sun * 0.5 + sky * 0.5) * s * uShine + c * uLift, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const GLOW = `uniform float uPow; varying vec3 vT; varying vec4 vC; void main() { gl_FragColor = vec4(vC.rgb * vT * uPow, 1.0);
  #include <colorspace_fragment>
}`;
const DARK = `varying vec4 vC; varying vec3 vT; void main() { gl_FragColor = vec4(mix(vec3(1.0), vT, vC.a), 1.0); }`;
export const WHITE = [1, 1, 1];
export async function loadGroup(name) { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); return L.loadAsync(DIR + 'set-' + name + '.glb?v=' + (window.SET_V || V)); }
// the light of the four worlds for my materials. W = addWalls' answer (or null: its colours alone, no shadows)
export function light(THREE, W, WALLS, R) { const c = (k) => ({ value: [1, 2, 3, 4].map((w) => new THREE.Color(...WALLS[w][k])) }), U = { uS: { value: new THREE.Vector3(0.66, 0.62, -0.50).normalize() }, uSun: c('sun'), uSky: c('sky'), uDeep: c('deep'), uBounce: c('bounce'), uHas: { value: [0, 0, 0, 0] }, uM: { value: [0, 1, 2, 3].map(() => new THREE.Matrix4()) } };
  const D = new THREE.DepthTexture(1, 1, THREE.UnsignedIntType); D.compareFunction = THREE.LessEqualCompare; const T = new THREE.WebGLRenderTarget(1, 1, { depthTexture: D }); R.initRenderTarget(T); for (let i = 0; i < NW; i++) U['tS' + i] = { value: D };
  for (const w of (W && W.list) || []) { const i = w.world - 1; U['tS' + i] = w.U.tSun; U.uM.value[i] = w.U.uM.value; U.uHas.value[i] = w.U.tSun.value ? 1 : 0; } return U; }
export function materials(THREE, L) { const u = (x) => { return { ...L, uTint: { value: new THREE.Color(1, 1, 1) }, uShine: { value: 0 }, uTinted: { value: 0 }, uLift: { value: 0 }, ...x }; };
  const lit = (name, x, o) => { const m = new THREE.ShaderMaterial({ uniforms: u(x), vertexShader: VS, fragmentShader: FS, ...o }); m.name = name; return m; };
  const M = { M_Toy: lit('Set', { uShine: { value: 0.22 } }), M_ToyShiny: lit('SetShiny', { uShine: { value: 1 } }), M_ToyLeaf: lit('SetLeaf', {}, { side: THREE.DoubleSide }), M_ToySnow: lit('SetSnow', { uShine: { value: 0.10 } }) };
  M.tinted = (hex = 0xffffff) => lit('SetHold', { uShine: { value: 0.35 }, uTinted: { value: 1 }, uTint: { value: new THREE.Color(hex) } });   // (holds, the axe's grip: for an InstancedMesh leave it white and give every instance its colour)
  const glow = () => { const m = new THREE.ShaderMaterial({ uniforms: { uTint: { value: new THREE.Color(1, 1, 1) }, uPow: { value: 1 } }, vertexShader: VS, fragmentShader: GLOW }); m.name = 'SetGlow'; return m; }; M.glow = glow; M.M_ToyGlow = glow(); M.M_ToyFar = M.M_ToyGlow;
  // the soft shadow a hold, a plate or the board throws on the rock round it (piece 'Shadow', 2 m wide: scale it)
  M.shadow = new THREE.ShaderMaterial({ uniforms: { uTint: { value: new THREE.Color(0.42, 0.36, 0.62) } }, vertexShader: VS, fragmentShader: DARK, blending: THREE.MultiplyBlending, premultipliedAlpha: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 }); M.shadow.name = 'SetShadow'; return M; }
export async function loadSet({ THREE, R, W = null, WALLS, groups = ['gear', 'board'] }) { const L = light(THREE, W, WALLS, R), M = materials(THREE, L), G = await Promise.all(groups.map(loadGroup)), N = {}; for (const g of G) for (const o of g.scene.children) N[o.name] = o;
  for (const o of Object.values(N)) o.traverse((m) => { if (m.isMesh) { m.material = M[m.material.name] || M.M_Toy; m.castShadow = m.receiveShadow = false; m.userData.noCast = true; } });
  const mesh = (o) => { let r = null; o && o.traverse((m) => { if (!r && m.isMesh) r = m; }); return r; };
  return { L, M, N, geo: (n) => { const m = mesh(N[n]); if (!m) throw new Error('climbset: no ' + n); m.updateMatrix(); if (!m._g) { m._g = m.geometry; } return m._g; }, pt: (n) => N[n].position, get: (n) => N[n].clone() }; }
