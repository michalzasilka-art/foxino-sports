// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): everything the water throws up. Flat thick drops, long in the way they fly, white with a turquoise edge, and torn pieces of foam that fray and go; rings are the
// swirls a blade leaves behind. Both fly on the graphics chip: one draw call each, nothing to do per picture but the new ones.
//   const SP = makeSpray(E, W, { low });
//   SP.drop(x, y, z, vx, vy, vz, size, life)   SP.burst(x, y, z, { n, up, out, dir: [x, z], size, life, wide })   SP.ring(x, z, r0, r1, life)
//   SP.sheet(x, y, z, wide, high, life, lx, lz)   // a splash: a thin wall of water with torn fingers that opens, frays from below and falls; it leans towards (lx, lz) metres
//   makeSpray(…, { near: 4 }): no splash nearer to the lens than that (it would fill the picture); SP.near.value changes it
//   SP.boat(b, dt, near)      // the splashes of one boat: blades in, blades out, bow, stern
//   SP.lens(k)                // drops on the lens (never while he reads)
import { PULL } from './pd2row.js?v=1';

export function makeSpray(E, W, o = {}) {
  const { THREE } = E, low = !!o.low, N = low ? 420 : 900, NR = low ? 36 : 72, U = W.U, R = (a, b) => a + Math.random() * (b - a);
  const fogU = THREE.UniformsUtils.clone(THREE.UniformsLib.fog), px = { value: 900 }, uNear = { value: o.near || 0 };
  // ---- drops
  const g = new THREE.BufferGeometry(), A = (n, k, c = N) => { const a = new THREE.BufferAttribute(new Float32Array(c * k), k).setUsage(THREE.DynamicDrawUsage); return a; }, aP = A('p', 3), aV = A('v', 3), aT = A('t', 3); g.setAttribute('position', aP); g.setAttribute('aV', aV); g.setAttribute('aT', aT); for (let i = 0; i < N; i++) aT.setXYZ(i, -99, 0.1, 0);
  const mat = new THREE.ShaderMaterial({ fog: true, uniforms: { uT: U.uT, uPx: px, tDet: U.tDet, ...fogU }, vertexShader: `attribute vec3 aV, aT; uniform float uT, uPx; varying float vK, vU, vFoam; varying vec3 vD;
    #include <fog_pars_vertex>
    void main() { float t = uT - aT.x, u = t / aT.y; vec3 p = position + aV * t * (1.0 - 0.22 * t) - vec3(0.0, 4.9 * t * t, 0.0); float s = aT.z * min(1.0, t / 0.05) * (1.0 - u * u * u); if (u < 0.0 || u > 1.0 || p.y < -0.25) { gl_Position = vec4(0.0, 0.0, -9.0, 1.0); gl_PointSize = 0.0; return; } vK = fract(position.x * 7.3 + position.z * 3.1); vU = u; vFoam = step(0.86, vK) * step(0.085, aT.z);
      vec4 mvPosition = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mvPosition; vec3 vel = aV * (1.0 - 0.44 * t) - vec3(0.0, 9.8 * t, 0.0); vec4 c2 = projectionMatrix * viewMatrix * vec4(p + vel * 0.02, 1.0); vec2 sd = (c2.xy / max(0.01, c2.w) - gl_Position.xy / max(0.01, gl_Position.w)) * vec2(projectionMatrix[1][1] / projectionMatrix[0][0], -1.0); float sl = length(sd); vD = vec3(sl > 1e-5 ? sd / sl : vec2(0.0, 1.0), mix(1.2 + min(0.9, length(vel) * 0.12), 1.0, vFoam)); s *= mix(0.86, 1.3, vFoam);
      gl_PointSize = min(uPx * 0.019, s * uPx * projectionMatrix[1][1] / max(0.4, -mvPosition.z));
      #include <fog_vertex>
    }`, fragmentShader: `varying float vK, vU, vFoam; varying vec3 vD; uniform sampler2D tDet;
    #include <common>
    #include <fog_pars_fragment>
    void main() { vec2 q = gl_PointCoord * 2.0 - 1.0; float k; vec3 c;
      if (vFoam > 0.5) { vec2 n = texture2D(tDet, gl_PointCoord * 0.16 + vK * 7.0).ba - 0.5; float m = texture2D(tDet, gl_PointCoord * 0.3 + vK * 3.0).g, r = length(q + n * 1.1); k = 0.86 - r - vU * 0.35 - smoothstep(0.35, 0.9, vU) * m * 0.6; if (k < 0.0) discard; c = mix(vec3(0.62, 0.88, 0.95), vec3(0.97, 1.0, 1.0), step(0.1, k - 0.16 * q.y)); }
      else { float a = dot(q, vD.xy), b = dot(q, vec2(-vD.y, vD.x)) * vD.z * (1.12 - 0.42 * a); k = 1.0 - length(vec2(a, b)); if (k < 0.0) discard; c = mix(vec3(0.36, 0.76, 0.88), vec3(0.98, 1.0, 1.0), step(0.2, k - 0.22 * q.y)); } gl_FragColor = vec4(c, 1.0);
      #include <colorspace_fragment>
      #include <fog_fragment>
    }` });
  const pts = new THREE.Points(g, mat); pts.frustumCulled = false; pts.name = 'pdSpray'; pts.userData.noCast = true; E.scene.add(pts); let i0 = 0, dirty = 0, lo = N, hi = 0;
  // ---- rings on the water
  const q = new THREE.InstancedBufferGeometry(), base = new THREE.PlaneGeometry(2, 2, 2, 2).rotateX(-Math.PI / 2); q.index = base.index; q.setAttribute('position', base.attributes.position); const rA = new THREE.InstancedBufferAttribute(new Float32Array(NR * 4), 4).setUsage(THREE.DynamicDrawUsage), rB = new THREE.InstancedBufferAttribute(new Float32Array(NR * 3), 3).setUsage(THREE.DynamicDrawUsage); q.setAttribute('aA', rA); q.setAttribute('aB', rB); q.instanceCount = NR; for (let i = 0; i < NR; i++) rB.setXYZ(i, -99, 1, 0);
  const rm = new THREE.ShaderMaterial({ fog: true, transparent: true, depthWrite: false, forceSinglePass: true, uniforms: { uT: U.uT, tDet: U.tDet, tMap: U.tMap, uBox: U.uBox, uBig: U.uBig, uB: U.uB, ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog) }, vertexShader: `attribute vec4 aA; attribute vec3 aB; varying vec3 vQ; varying vec2 vW; ${W.glsl}
    #include <fog_pars_vertex>
    void main() { float u = (uT - aB.x) / aB.y; if (u < 0.0 || u > 1.0) { gl_Position = vec4(0.0, 0.0, -9.0, 1.0); return; } float r = mix(aA.z, aA.w, 1.0 - (1.0 - u) * (1.0 - u)); vec2 w = aA.xy + position.xz * r; vQ = vec3(position.xz, u); vW = w; vec4 mvPosition = viewMatrix * vec4(w.x, pdWave(w, pdMap(w).b * 6.07) + 0.035, w.y, 1.0); gl_Position = projectionMatrix * mvPosition;
      #include <fog_vertex>
    }`, fragmentShader: `varying vec3 vQ; varying vec2 vW; uniform sampler2D tDet; ${W.hull}
    #include <common>
    #include <fog_pars_fragment>
    void main() { if (inBoat(vW)) discard; float u = vQ.z; vec4 d = texture2D(tDet, vW * 0.23 + u * 0.05); float r = length(vQ.xy + (d.ba - 0.5) * 0.5), n = texture2D(tDet, vW * 0.8).g, w = 0.3 * (1.0 - u) + 0.05, k = (1.0 - smoothstep(0.0, w, abs(r - 0.8))) * smoothstep(0.25 + 0.4 * u, 0.55 + 0.4 * u, n); k = max(k, (1.0 - smoothstep(0.1, 0.62, r)) * (1.0 - smoothstep(0.0, 0.35, u)) * step(0.35, n)); k *= 1.0 - smoothstep(0.45, 1.0, u); if (k < 0.02) discard; gl_FragColor = vec4(0.9, 0.99, 1.0, k * 0.85);
      #include <colorspace_fragment>
      #include <fog_fragment>
    }` });
  const rings = new THREE.Mesh(q, rm); rings.frustumCulled = false; rings.name = 'pdRings'; rings.renderOrder = 2; rings.userData.noCast = true; E.scene.add(rings); let r0 = 0, rd = false;

  // ---- splashes: upright sheets that always look at the lens, their fingers cut out of the water's own picture
  const NS = low ? 40 : 84, sg = new THREE.InstancedBufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0, -1, -0.5, 0, 1, -0.5, 0], 3)); sg.setIndex([0, 1, 2, 0, 2, 3, 4, 5, 1, 4, 1, 0]); sg.instanceCount = NS;   /* (below 0: the foot, it lies on the water towards the lens, so a splash never ends in a straight line) */ const sA = new THREE.InstancedBufferAttribute(new Float32Array(NS * 4), 4).setUsage(THREE.DynamicDrawUsage), sB = new THREE.InstancedBufferAttribute(new Float32Array(NS * 4), 4).setUsage(THREE.DynamicDrawUsage), sC = new THREE.InstancedBufferAttribute(new Float32Array(NS * 2), 2).setUsage(THREE.DynamicDrawUsage); sg.setAttribute('aA', sA); sg.setAttribute('aB', sB); sg.setAttribute('aC', sC); for (let i = 0; i < NS; i++) sB.setXYZW(i, -99, 1, 0, 0);
  const sm = new THREE.ShaderMaterial({ fog: true, side: THREE.DoubleSide, uniforms: { uNear, uT: U.uT, tDet: U.tDet, uB: U.uB, ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog) }, vertexShader: `attribute vec4 aA, aB; attribute vec2 aC; uniform float uT, uNear; varying vec2 vS, vW; varying float vU, vR;
    #include <fog_pars_vertex>
    void main() { float u = (uT - aB.x) / aB.y; if (u < 0.0 || u > 1.0 || -(viewMatrix * vec4(aA.xyz, 1.0)).z < uNear) { gl_Position = vec4(0.0, 0.0, -9.0, 1.0); return; } vU = u; vR = fract(aB.x * 3.7 + aA.x * 1.3 + aA.z * 0.7); vS = position.xy; vec3 rt = normalize(vec3(viewMatrix[0][0], 0.0, viewMatrix[2][0]));
      float o = 1.0 - (1.0 - min(1.0, u * 2.4)) * (1.0 - min(1.0, u * 2.4)), hh = aB.w * (o - 0.55 * u * u), y = position.y; float up = max(y, 0.0), lo = min(y, 0.0), wd = aB.z * (0.45 + 0.4 * o + 0.3 * u); vec3 p = aA.xyz + rt * position.x * wd + vec3(0.0, up * hh - 0.1 * aB.w * u * step(0.01, up) + 0.07, 0.0) + vec3(aC.x, 0.0, aC.y) * up * (0.4 + 0.6 * u) + vec3(rt.z, 0.0, -rt.x) * lo * wd * 1.3; vW = p.xz;
      vec4 mvPosition = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mvPosition; vec4 nr = projectionMatrix * (mvPosition + vec4(0.0, 0.0, 0.2, 0.0)); if (nr.w > 0.2) gl_Position.z = nr.z / nr.w * gl_Position.w;   /* (a hand's breadth nearer for the depth: no wave cuts it off) */
      #include <fog_vertex>
    }`, fragmentShader: `varying vec2 vS, vW; varying float vU, vR; uniform sampler2D tDet; ${W.hull}
    #include <common>
    #include <fog_pars_fragment>
    void main() { if (inBoat(vW)) discard; float foot = step(vS.y, 0.0), r = length(vec2(vS.x * 0.98, vS.y * mix(1.0, 2.1, foot))), an = atan(vS.x, vS.y + 0.04);
      float n1 = texture2D(tDet, vec2(an * 0.17 + vR * 5.0, 0.31 + vR * 3.0)).g, n2 = texture2D(tDet, vec2(an * 0.42 + vR * 3.0, 0.7 + r * 0.1 + vR)).b, n3 = texture2D(tDet, vS * vec2(0.3, 0.16) + vR * 2.0 - vec2(0.0, vU * 0.12)).g;
      float lobe = sqrt(abs(cos(an * (3.4 + 1.8 * vR) + vR * 9.0 + (n1 - 0.5) * 2.6))), edge = (0.5 + 0.46 * lobe) * (0.62 + 0.5 * smoothstep(0.25, 0.75, n1)) + 0.14 * (n2 - 0.4); edge = min(edge, 0.95); float k = mix(edge, 0.62 + 0.3 * (n1 - 0.5) + 0.22 * (n2 - 0.4), foot) - r; if (k < 0.0) discard;                       // the fingers
      float eat = smoothstep(0.22, 1.0, vU); if (n3 * 0.75 + 0.45 * r / max(0.2, edge) < eat * 1.25 - 0.12) discard;                         // it frays from below
      float body = step(0.13 + 0.12 * (n2 - 0.4), k) * step(n3, 0.56 + 0.1 * vS.x - 0.18 * foot); vec3 c = mix(vec3(0.96, 1.0, 1.0), mix(vec3(0.6, 0.89, 0.95), vec3(0.42, 0.79, 0.89), step(n1 * 0.5 + n3 * 0.5, 0.4)), body);   /* (white fingers and rim, the water's own colour inside) */ gl_FragColor = vec4(c, 1.0);
      #include <colorspace_fragment>
      #include <fog_fragment>
    }` });
  const sheets = new THREE.Mesh(sg, sm); sheets.frustumCulled = false; sheets.name = 'pdSplash'; sheets.userData.noCast = true; E.scene.add(sheets); let s0 = 0, sd0 = false;

  // ---- drops on the lens: ten flat drops that run down (plain page elements, only while they last)
  let glass = document.getElementById('pdLens'); if (!glass) { glass = document.createElement('div'); glass.id = 'pdLens'; glass.setAttribute('aria-hidden', 'true'); glass.innerHTML = '<i></i>'.repeat(low ? 7 : 11); document.body.appendChild(glass); const st = document.createElement('style'); st.textContent = LENS; document.head.appendChild(st); }
  let lensT = 0;

  const SP = { pts, rings, sheets, near: uNear, tris: NR * 8 + NS * 4,
    sheet(x, y, z, wide = 0.4, high = 0.5, life = 0.5, lx = 0, lz = 0, delay = 0) { sA.setXYZW(s0, x, y, z, 0); sB.setXYZW(s0, U.uT.value + delay, life, wide, high); sC.setXY(s0, lx, lz); s0 = (s0 + 1) % NS; sd0 = true; },
    drop(x, y, z, vx, vy, vz, size = 0.12, life = 0.7, delay = 0) { aP.setXYZ(i0, x, y, z); aV.setXYZ(i0, vx, vy, vz); aT.setXYZ(i0, U.uT.value + delay, life, size); lo = Math.min(lo, i0); hi = Math.max(hi, i0); i0 = (i0 + 1) % N; dirty++; },
    burst(x, y, z, { n = 8, up = 3, out = 1.2, dir = null, size = 0.13, life = 0.7, wide = 0.2, vx = 0, vz = 0 } = {}) { n = Math.max(1, Math.round(n * (low ? 0.55 : 1))); for (let i = 0; i < n; i++) { const a = R(0, 6.283), k = R(0.35, 1) * out, h = R(0.45, 1) * up; SP.drop(x + R(-wide, wide), y, z + R(-wide, wide), vx + Math.cos(a) * k + (dir ? dir[0] * R(0.5, 1) : 0), h, vz + Math.sin(a) * k + (dir ? dir[1] * R(0.5, 1) : 0), size * (0.42 + 1.05 * Math.random() ** 2.2), life * R(0.75, 1.15), R(0, 0.05)); } },
    ring(x, z, a = 0.2, b = 0.8, life = 1.2) { rA.setXYZW(r0, x, z, a, b); rB.setXYZ(r0, U.uT.value, life, 0); r0 = (r0 + 1) % NR; rd = true; },
    // one boat: k = how much of it (1 = his own, 0.5 = a rival beside him)
    boat(b, dt, k = 1) {
      const f = Math.sin(b.a), h = Math.cos(b.a), cross = (p0, p1, at) => { const d = Math.floor(p1 - at) - Math.floor(p0 - at); return d > 0; };
      const all = [...b.crew, b.hero].filter(Boolean); all.forEach((w, i) => { const ph = w.ph, p0 = w.ph0 ?? ph; w.ph0 = ph; if (b.v < 0.4 || b.cheer > 0.5 || ph === p0) return; const n = w === b.hero ? 6 : i, B = b.blades[n], side = w === b.hero ? w.side : w.side, x = B.p.x, z = B.p.z, y = Math.max(0.02, B.p.y);
        if (cross(p0, ph, PULL[0])) { const q = (w === b.hero ? 1.25 : 1) * R(0.85, 1.15); SP.sheet(x, -0.04, z, 0.32 * q, 0.36 * q, R(0.34, 0.44), h * side * 0.12 + f * 0.15, -f * side * 0.12 + h * 0.15); SP.burst(x, 0.08, z, { n: (w === b.hero ? 7 : 4) * k, up: 2.4, out: 0.6, dir: [h * side * 0.8 + f * b.v * 0.35, -f * side * 0.8 + h * b.v * 0.35], size: 0.12, life: 0.55 }); }
        if (cross(p0, ph, PULL[1])) { const q = (w === b.hero ? 1.2 : 1) * R(0.8, 1.2); SP.sheet(x, -0.03, z, 0.36 * q, 0.3 * q, R(0.4, 0.5), -f * 0.3, -h * 0.3); SP.burst(x, y, z, { n: (w === b.hero ? 8 : 5) * k, up: 2.1, out: 0.5, dir: [h * side * 0.6 - f * 0.4, -f * side * 0.6 - h * 0.4], size: 0.11, life: 0.6 }); SP.ring(x, z, 0.16, 0.72, 1.3); } });
      // the bow cuts the water: a fan to both sides, more with speed and when it comes down
      b.spT = (b.spT || 0) + dt * (b.v > 1 ? 5 + b.v * 2.2 : 0) * k * (b.airY > 0.12 ? 0 : 1); b.shT = (b.shT || 0) + dt * (b.v > 1.5 && b.airY <= 0.12 ? 2.2 + b.v * 0.75 : 0) * (0.5 + 0.5 * k); if (b.shT > 1) { b.shT -= 1; const q = b.sh2 = -(b.sh2 || 1), zz = R(3.9, 4.5), g = 0.6 + b.v * 0.05; SP.sheet(b.x + f * zz + h * q * 0.26, -0.05 + b.y, b.z + h * zz - f * q * 0.26, 0.34 * g, 0.42 * g, R(0.36, 0.5), h * q * 0.42 - f * 0.1, -f * q * 0.42 - h * 0.1); }
      while (b.spT > 1) { b.spT -= 1; const sd = Math.random() < 0.5 ? 1 : -1, zz = R(4.0, 4.7); SP.drop(b.x + f * zz + h * sd * 0.2, 0.08 + b.y, b.z + h * zz - f * sd * 0.2, h * sd * R(0.8, 1.9) + f * b.v * 0.55, R(0.9, 1.6) + b.v * 0.1, -f * sd * R(0.8, 1.9) + h * b.v * 0.55, R(0.07, 0.14), R(0.4, 0.65)); }
    },
    // the bow comes down hard: two wings of water
    slam(b, k = 1) { const f = Math.sin(b.a), h = Math.cos(b.a), n = (low ? 26 : 54) * k; for (let i = 0; i < n; i++) { const sd = i % 2 ? 1 : -1, zz = R(1.6, 4.9), s = R(1.6, 4.4) * (0.7 + 0.3 * k); SP.drop(b.x + f * zz + h * sd * 0.5, 0.1, b.z + h * zz - f * sd * 0.5, h * sd * s + f * b.v * R(0.5, 1), R(2.2, 5.4) * (0.6 + 0.4 * k), -f * sd * s + h * b.v * R(0.5, 1), R(0.1, 0.24), R(0.7, 1.15), R(0, 0.06)); } for (let i = 0; i < 6; i++) { const q = i % 2 ? 1 : -1, zz = 1.9 + (i >> 1) * 1.25, w = R(0.95, 1.35) * (0.6 + 0.4 * k), l = R(0.7, 1.2); SP.sheet(b.x + f * zz + h * q * 0.6, -0.1, b.z + h * zz - f * q * 0.6, w, w * R(1.25, 1.6), R(0.75, 1.0), h * q * l + f * 0.5, -f * q * l + h * 0.5, 0.02 * i); } SP.ring(b.x + f * 3.4, b.z + h * 3.4, 0.6, 3.2, 1.1); },
    lens(k = 1) { [...glass.children].forEach((d) => { const s = R(16, 58) * (0.7 + 0.5 * k); d.style.cssText = `left:${R(2, 94).toFixed(1)}%;top:${R(6, 78).toFixed(1)}%;width:${s.toFixed(0)}px;height:${(s * R(1.05, 1.5)).toFixed(0)}px;--d:${R(40, 170).toFixed(0)}px;animation-duration:${R(0.7, 1.5).toFixed(2)}s;animation-delay:${R(0, 0.12).toFixed(2)}s`; }); glass.className = ''; void glass.offsetWidth; glass.className = 'on'; lensT = 1.7; },
    clear() { for (let i = 0; i < N; i++) aT.setXYZ(i, -99, 0.1, 0); for (let i = 0; i < NR; i++) rB.setXYZ(i, -99, 1, 0); for (let i = 0; i < NS; i++) sB.setXYZW(i, -99, 1, 0, 0); sd0 = true; lo = 0; hi = N - 1; dirty = 1; rd = true; glass.className = ''; lensT = 0; },
    update(rdt) { px.value = E.renderer.domElement.height; if (dirty) { for (const a of [aP, aV, aT]) { a.clearUpdateRanges && a.clearUpdateRanges(); a.addUpdateRange && a.addUpdateRange(lo * 3, (hi - lo + 1) * 3); a.needsUpdate = true; } dirty = 0; lo = N; hi = 0; } if (rd) { rA.needsUpdate = rB.needsUpdate = true; rd = false; } if (sd0) { sA.needsUpdate = sB.needsUpdate = sC.needsUpdate = true; sd0 = false; } if (lensT > 0) { lensT -= rdt; if (lensT <= 0) glass.className = ''; } },
  };
  return SP;
}
const LENS = `
#pdLens { position: fixed; inset: 0; z-index: 2; pointer-events: none; display: none; overflow: hidden; } #pdLens.on { display: block; }
#pdLens i { position: absolute; border-radius: 48% 52% 50% 50% / 42% 44% 56% 58%; background: radial-gradient(ellipse at 34% 26%, rgba(255,255,255,.95) 0 9%, rgba(255,255,255,.18) 22%, rgba(190,240,250,.12) 52%, rgba(40,130,160,.42) 88%, rgba(20,90,120,.5) 100%); box-shadow: inset 0 -3px 6px rgba(255,255,255,.5); opacity: 0; animation: pdDrop 1.1s cubic-bezier(.5,0,.8,.6) both; }
@keyframes pdDrop { 0% { opacity: 0; transform: scale(.3); } 9% { opacity: 1; transform: scale(1.12); } 16% { transform: scale(1); } 55% { opacity: .95; transform: translateY(6px); } 100% { opacity: 0; transform: translateY(var(--d)) scale(.8, 1.1); } }
@media (prefers-reduced-motion: reduce) { #pdLens.on { display: none; } }
`;
