// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): what moves at the edges of the course: the ropes with their floats, lying on the waves, and the waterfalls.
//   const RP = makeRopes(E, { C, W, low });   RP.update(camera)      real ropes along the six lines, floats that ride the water; round ones near the lens, plain ones further off
//   const WF = makeFalls(E, { C, W, FJ, low, falls });   WF.update(dt, camera, SP)      falls = [[s, side, how far up the slope, width]]; the water runs down over the land's own steps
import { toyMaterial } from '../toy/toykit.js?v=3';

const hsh = (a, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };

// a toy material whose things lie on the water: every point goes up and down with the wave at its own place (inst: with the wave at the thing's middle)
function afloat(m, W, inst) {
  const f = m.onBeforeCompile, k = m.customProgramCacheKey, U = W.U; m.onBeforeCompile = (sh, r) => { f(sh, r); Object.assign(sh.uniforms, { uT: U.uT, tMap: U.tMap, uBox: U.uBox, uBig: U.uBig }); sh.vertexShader = W.glsl + '\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
  { vec2 pw = ${inst ? 'instanceMatrix[3].xz' : 'position.xz'}; float hw = pdWave(pw, pdMap(pw).b * 6.07); transformed.y += hw${inst ? ' / length(instanceMatrix[1].xyz)' : ''}; }`); }; m.customProgramCacheKey = () => k() + (inst ? 'pdF' : 'pdL'); return m;
}

export function makeRopes(E, { C, W, low = false, lines = [-10.5, -6.3, -2.1, 2.1, 6.3, 10.5], parts = [[-14, 134], [402, C.L]] }) {
  const { THREE } = E, G = new THREE.Group(), STEP = 2.2, RP = { G, tris: 0 }, O = {}; G.name = 'pdRopes'; E.scene.add(G);
  // the rope: a flat band 5 cm wide, light with a darker edge, one mesh for each part
  for (const [a, z] of parts) { const P = [], N = [], K = [], col = new THREE.Color(); for (const x of lines) { let o = null; for (let s = a; s <= z + 0.01; s += STEP) { const l = C.at(s, x - 0.028, {}), r = C.at(s, x + 0.028, {}), q = [l.x, l.z, r.x, r.z]; if (o) for (const [t, u] of [[[o[0], o[1]], [q[0], q[1]]]]) { const A = [t[0], 0.035, t[1]], B = [u[0], 0.035, u[1]], c = [o[2], 0.035, o[3]], d = [q[2], 0.035, q[3]]; P.push(...A, ...B, ...c, ...c, ...B, ...d); for (let i = 0; i < 6; i++) { N.push(0, 1, 0); col.setHex(0xfff0cf); K.push(col.r, col.g, col.b); } } o = q; } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, RP.mat = RP.mat || afloat(toyMaterial('plastic', { vertexColors: true, side: THREE.DoubleSide, own: true }), W, false)); m.name = 'pdRope'; m.userData.noCast = true; m.castShadow = m.receiveShadow = false; G.add(m); RP.tris += P.length / 9; }
  // the floats
  const list = []; for (const [a, z] of parts) lines.forEach((x, l) => { let i = 0; for (let s = a; s <= z; s += STEP, i++) { const q = C.at(s, x, O); list.push({ x: q.x, z: q.z, i, k: i % 5 === 0 ? 1 : 0, c: i % 5 === 0 ? 0xffb91f : (i + l) % 2 ? 0xff5348 : 0xf8f5ff }); } });
  const ball = (w, h) => { const g = new THREE.SphereGeometry(0.15, w, h, 0, Math.PI * 2, 0, Math.PI * 0.62); g.deleteAttribute('uv'); return g; }, MAX = low ? 40 : 70, mat = afloat(toyMaterial('shiny', { own: true }), W, true), sets = [[ball(8, 3), MAX], [ball(5, 2), 300]].map(([g, n]) => { const m = new THREE.InstancedMesh(g, mat, n); m.setColorAt(0, new THREE.Color(1, 1, 1)); m.count = 0; m.frustumCulled = false; m.name = 'pdFloats'; m.userData.noCast = true; m.castShadow = m.receiveShadow = false; G.add(m); return m; }), M = new THREE.Matrix4(), cc = new THREE.Color(); let lx = 1e9, lz = 1e9;
  RP.update = (cam) => { const p = cam.position; if (Math.hypot(p.x - lx, p.z - lz) < 1.5) return; lx = p.x; lz = p.z; const n = [0, 0]; for (const f of list) { const d = Math.hypot(f.x - p.x, f.z - p.z), v = d < (low ? 6 : 8.5) ? 0 : 1; if (d > (low ? 75 : 90) || (d > (low ? 16 : 24) && f.i % 5 && f.i % 2) || (d > 55 && f.i % 5 && f.i % 4) || n[v] >= sets[v].instanceMatrix.count) continue; const r = f.k ? 1.55 : 1; M.makeScale(r, r, r).setPosition(f.x, 0.03, f.z); sets[v].setMatrixAt(n[v], M); sets[v].setColorAt(n[v], cc.setHex(f.c)); n[v]++; } sets.forEach((m, v) => { m.count = n[v]; m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = true; }); };
  return RP;
}

export function makeFalls(E, { C, W, FJ, low = false, falls = [] }) {
  const { THREE } = E, WF = { list: [], tris: 0 }, NX = low ? 4 : 6, mat = new THREE.ShaderMaterial({ fog: true, side: THREE.DoubleSide, uniforms: { uT: W.U.uT, tDet: W.U.tDet, ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog) }, vertexShader: `attribute vec4 aF; varying vec4 vF;
    #include <fog_pars_vertex>
    void main() { vF = aF; vec4 mvPosition = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mvPosition;
      #include <fog_vertex>
    }`, fragmentShader: `varying vec4 vF; uniform sampler2D tDet; uniform float uT;
    #include <common>
    #include <fog_pars_fragment>
    void main() { float x = vF.x, tm = vF.y - uT, st = vF.z, w = vF.w; float a = texture2D(tDet, vec2(x * w * 0.2 + 0.3, tm * 0.075)).g, b = texture2D(tDet, vec2(x * w * 0.55 + 0.7, tm * 0.15 + 0.2)).g, e = texture2D(tDet, vec2(x * 0.1, tm * 0.23)).b;
      if (abs(x) > 0.98 - 0.42 * (e - 0.28)) discard;                                                                                       // torn sides
      float k = 0.42 + (a - 0.5) * 1.1 + (b - 0.5) * 1.2 + 0.06 * st + 0.22 * smoothstep(0.6, 0.95, abs(x)); vec3 c = mix(vec3(0.3, 0.7, 0.85), vec3(0.62, 0.89, 0.96), smoothstep(0.35, 0.38, k)); c = mix(c, vec3(0.96, 1.0, 1.0), smoothstep(0.56, 0.59, k)); gl_FragColor = vec4(c, 1.0);
      #include <colorspace_fragment>
      #include <fog_fragment>
    }` });
  for (const [s, sd, up, wide] of falls) { const shore = sd > 0 ? C.shoreL(s) : C.shoreR(s), P = [], F = [], I = [], rows = [], q = {}; let len = 0, tm = 0, py = 0, pa = 0;
    for (let a = up; a >= -0.9; a -= 0.7) { const u = 1 - (a + 0.9) / (up + 0.9), so = s + 1.3 * Math.sin(a * 0.23 + s), mid = C.at(so, sd * (shore + a), {}), y = Math.max(-0.12, FJ.heightAt(mid.x, mid.z)); rows.push({ a, u, so, y }); }
    // the water never climbs, and it shoots over an edge a little before it falls
    for (let i = 1; i < rows.length; i++) rows[i].y = Math.min(rows[i].y, rows[i - 1].y - 0.03); for (let i = 1; i < rows.length - 1; i++) rows[i].h = Math.max(rows[i].y, (rows[i - 1].y + rows[i].y + rows[i + 1].y) / 3); rows[0].h = rows[0].y; rows[rows.length - 1].h = rows[rows.length - 1].y;
    rows.forEach((r, i) => { if (i) { const dy = py - r.h, l = Math.hypot(0.7, dy); len += l; tm += l / (1.6 + Math.sqrt(Math.max(0, dy / 0.7)) * 3.2); } const steep = i ? Math.min(1, (py - r.h) / 1.1) : 0; py = r.h; pa = r.a; const w = wide * (0.42 + 0.58 * r.u) * (1 + 0.14 * Math.sin(r.a * 0.9)); for (let j = 0; j <= NX; j++) { const x = j / NX * 2 - 1, n = C.at(r.so + x * w / 2, sd * (shore + r.a), q), ground = Math.max(-0.2, FJ.heightAt(n.x, n.z)); P.push(n.x, Math.max(r.h + 0.42 * (1 - x * x), ground + 0.12), n.z); F.push(x, tm, steep, w); } if (i) for (let j = 0; j < NX; j++) { const o = (i - 1) * (NX + 1) + j, z = o + NX + 1; I.push(o, z, o + 1, o + 1, z, z + 1); } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aF', new THREE.Float32BufferAttribute(F, 4)); g.setIndex(I); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = 'pdFall'; m.userData.noCast = true; m.castShadow = m.receiveShadow = false; E.scene.add(m); WF.tris += I.length / 3; const c = C.at(s + 1.3 * Math.sin(-0.4 * 0.23 + s), sd * (shore - 0.7), {}); WF.list.push({ m, x: c.x, z: c.z, w: wide, t: hsh(s), in: [-(c.x - C.at(s, 0, q).x), -(c.z - q.z)] }); }
  // where it meets the fjord: spray and rings, only while he is near
  WF.update = (dt, cam, SP) => { for (const f of WF.list) f.m.visible = Math.hypot(f.x - cam.position.x, f.z - cam.position.z) < (low ? 150 : 230); if (!SP) return; for (const f of WF.list) { const d = Math.hypot(f.x - cam.position.x, f.z - cam.position.z); if (d > 70) continue; f.t -= dt; if (f.t > 0) continue; f.t = low ? 0.2 : 0.11; const r = Math.random, l = Math.hypot(...f.in), ix = f.in[0] / l, iz = f.in[1] / l, o = (r() - 0.5) * f.w * 0.9; SP.sheet(f.x - iz * o, 0, f.z + ix * o, 0.5 + 0.7 * r(), 0.7 + 0.9 * r(), 0.55 + 0.35 * r(), ix * (0.4 + r()), iz * (0.4 + r())); if (r() < 0.3) SP.ring(f.x + ix * 0.8 - iz * o * 0.5, f.z + iz * 0.8 + ix * o * 0.5, 0.5, 2.6, 1.5); } };
  return WF;
}
