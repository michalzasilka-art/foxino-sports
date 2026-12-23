// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, Blender F): the mountains on both sides of the water and the far peaks at both ends of the fjord. Built by script: blender/paddling2/fjord-f.
//   const LD = await makeLand(E, { C, GL, low });   LD.heightAt(x, z) = how high the ground is (snow and the flat tops of the rocks), ready at once: trees and waterfalls ask it
//   LD.update(camera)  every frame: near, middle and far version of each piece of 60 m, what lies behind the lens is left out by three.js itself      LD.G (in the scene), LD.tris(camera)
import { toyMaterial } from '../toy/toykit.js?v=4';

const V = 1, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
// the far peaks (as in far.py; blender/paddling2/fjord-f/farlook.cjs reads this line for its pictures): the middle of the ring, bottom and height of its three walls, how much air lies before each, how the haze lies at their feet, how near a wall must be to come out of the haze [metres, share that stays], their colours
const FAR = { mid: [20, 0, 262], strip: [[-8, 230], [-8, 350], [0, 460]], air: [0.42, 0.52, 0.62], haze: [150, -10, 40], near: [150, 620, 0.4], col: { snow: 0xfffaf0, snowS: 0xa9bef2, rock: 0xa9a8d2, rockS: 0x7886cc, low: 0xe6f5ff, high: 0xa9d8f8 } };

// the far peaks: their light, snow and rock come out of one small picture, the colours from here
function farMaterial(THREE) {
  const one = new THREE.DataTexture(new Uint8Array([140, 140, 140, 255]), 1, 1), U = { o: { value: new THREE.Vector3(...FAR.mid) }, map: { value: one } }; one.needsUpdate = true; for (const k in FAR.col) U[k] = { value: new THREE.Color(FAR.col[k]) }; const f = (x) => x.toFixed(3), of3 = (v) => `(w < 0.5 ? ${v[0]} : w < 1.5 ? ${v[1]} : ${v[2]})`;
  const m = new THREE.ShaderMaterial({ name: 'M_Far', uniforms: U, fog: false, vertexShader: 'attribute vec4 color; varying vec3 vP; varying float vW; uniform vec3 o; void main() { vW = color.r; vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz - o; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform vec3 snow, snowS, rock, rockS, low, high; uniform sampler2D map; varying vec3 vP; varying float vW; uniform vec3 o;
void main() { float w = floor(vW * 2.0 + 0.5), y = vP.y, n = mix(${f(FAR.near[2])}, 1.0, smoothstep(${f(FAR.near[0])}, ${f(FAR.near[1])}, distance(cameraPosition.xz, vP.xz + o.xz))), a = degrees(atan(vP.x, vP.z)), u = abs(a) < 90.0 ? (a + 66.0) * 0.00515152 : 0.68 + ((a < 0.0 ? a + 360.0 : a) - 114.0) * 0.00242424;
  vec2 S = ${of3(FAR.strip.map((s) => `vec2(${s.map(f)})`))}; float air = n * ${of3(FAR.air.map(f))}, v = clamp((y - S.x) / S.y, 0.006, 0.994);
  vec4 t = texture2D(map, vec2(u, (w + v) / 3.0)); float k = smoothstep(0.35, 0.65, clamp(t.r * 2.0 - t.g, 0.0, 1.0)), l = smoothstep(0.44, 0.58, t.g), q = 0.80 + 0.32 * clamp(t.g / 0.42, 0.0, 1.0), h = clamp(y / 380.0, 0.0, 1.0);
  vec3 s = mix(mix(snowS * q, snow, l), mix(rockS * q, rock, l), k); float f = 1.0 - (1.0 - air) * (1.0 - 0.95 * (1.0 - smoothstep(${f(FAR.haze[1])}, ${f(FAR.haze[0])} * n, y - w * ${f(FAR.haze[2])} * n))); gl_FragColor = vec4(mix(s, mix(low, high, h), f), 1.0);
#include <colorspace_fragment>
}` });
  m.picture = (url) => { if (typeof document === 'undefined' || !document.createElementNS) return; new THREE.TextureLoader().load(url, (t) => { t.colorSpace = THREE.NoColorSpace; t.wrapS = THREE.ClampToEdgeWrapping; t.anisotropy = 4; t.needsUpdate = true; U.map.value = t; }, undefined, () => console.warn('paddling: no picture of the far peaks')); };
  m.userData.toy = 'far'; return m;
}

// the heights as a grid of 1 m, drawn once from the model of the ground (triangles from above, the highest wins)
function heights(THREE, meshes) {
  const X0 = -170, Z0 = -120, NX = 380, NZ = 780, H = new Float32Array(NX * NZ).fill(-9), v = new THREE.Vector3();
  for (const m of meshes) { const p = m.geometry.attributes.position, ix = m.geometry.index, P = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).toArray(P, i * 3);
    for (let t = 0; t < ix.count; t += 3) { const [a, b, c] = [ix.getX(t) * 3, ix.getX(t + 1) * 3, ix.getX(t + 2) * 3], ax = P[a] - X0, az = P[a + 2] - Z0, bx = P[b] - X0, bz = P[b + 2] - Z0, cx = P[c] - X0, cz = P[c + 2] - Z0, D = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz); if (Math.abs(D) < 1e-6) continue;
      const x1 = Math.min(NX - 1, Math.floor(Math.max(ax, bx, cx))), z1 = Math.min(NZ - 1, Math.floor(Math.max(az, bz, cz))); for (let z = Math.max(0, Math.ceil(Math.min(az, bz, cz))); z <= z1; z++) for (let x = Math.max(0, Math.ceil(Math.min(ax, bx, cx))); x <= x1; x++) { const u = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / D, w = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / D, q = 1 - u - w; if (u < -1e-4 || w < -1e-4 || q < -1e-4) continue; const y = u * P[a + 1] + w * P[b + 1] + q * P[c + 1], k = z * NX + x; if (y > H[k]) H[k] = y; } } }
  return (x, z) => { const fx = cl(x - X0, 0, NX - 1.001), fz = cl(z - Z0, 0, NZ - 1.001), i = Math.floor(fx), j = Math.floor(fz), u = fx - i, w = fz - j, k = j * NX + i; return (H[k] * (1 - u) + H[k + 1] * u) * (1 - w) + (H[k + NX] * (1 - u) + H[k + NX + 1] * u) * w; };
}

export async function makeLand(E, { C, GL, low = false }) {
  const { THREE } = E, G = new THREE.Group(), LD = { G, list: [] }; G.name = 'pdLand'; void C;
  const [land, far] = await Promise.all(['fjord-land', 'fjord-far'].map((f) => GL.loadAsync(`models/paddling2/${f}.glb?v=${V}`).then((g) => g.scene)));
  const mSnow = toyMaterial('snow', { vertexColors: true, low, own: true }), mRock = toyMaterial('stone', { vertexColors: true, own: true }), mFar = farMaterial(THREE); mFar.picture(`models/paddling2/fjord-far.webp?v=${V}`);
  const dress = (o, f) => o.traverse((m) => { if (!m.isMesh) return; m.material = f(m.material.name); m.userData.noCast = true; m.castShadow = m.receiveShadow = false; });
  land.updateMatrixWorld(true); const by = {}, ground = [], c = new THREE.Vector3();
  for (const o of [...land.children]) { if (/^Ground/.test(o.name)) { o.traverse((m) => { if (m.isMesh) ground.push(m); }); continue; } const q = /^(Land_[LR]\d+)(?:_LOD(\d))?$/.exec(o.name); if (q) (by[q[1]] ||= [])[+(q[2] || 0)] = o; }
  LD.heightAt = heights(THREE, ground);
  for (const [n, L] of Object.entries(by)) { new THREE.Box3().setFromObject(L[2]).getCenter(c); const it = { n, L, x: c.x, z: c.z, on: -1 }; L.forEach((o, i) => { if (low && !i) return; dress(o, (k) => (/Snow/.test(k) ? mSnow : mRock)); o.visible = false; G.add(o); }); LD.list.push(it); }
  dress(far, () => mFar); far.position.set(...FAR.mid); far.traverse((m) => { if (m.isMesh) m.renderOrder = -20; }); G.add(far); LD.far = far; E.scene.add(G); G.updateMatrixWorld(true);
  const D1 = 62, D2 = low ? 0 : 150, D3 = low ? 390 : 440; let lx = 1e9, lz = 1e9;   // (Low: the middle version is its near one; behind D3 there is only haze)
  LD.update = (cam) => { const p = cam.position; if (Math.hypot(p.x - lx, p.z - lz) < 2) return; lx = p.x; lz = p.z; for (const q of LD.list) { const d = Math.hypot(q.x - p.x, q.z - p.z) - (q.on === 0 ? 4 : 0), v = d < D1 ? (low ? 1 : 0) : d < D2 ? 1 : d < D3 ? 2 : 3; if (v === q.on) continue; q.on = v; q.L.forEach((o, i) => { o.visible = i === v; }); } };
  const F = new THREE.Frustum(), M = new THREE.Matrix4(); LD.tris = (cam) => { let n = 0; cam.updateMatrixWorld(); F.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); G.traverseVisible((m) => { if (m.isMesh && F.intersectsObject(m)) n += m.geometry.index.count / 3; }); return n; };
  LD.update({ position: new THREE.Vector3() }); return LD;
}
