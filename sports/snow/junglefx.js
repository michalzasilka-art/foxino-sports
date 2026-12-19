// FOXINO SPORTS · jungle effects (Jungle Climb, 18 Dec 2026; owner C2). Light, phone-first effects for the jungle wall, all drawn by the
// GPU from a few instanced meshes (the CPU only moves uniforms): no post pass, no textures downloaded (the few pictures are drawn on small
// canvases at load), fog-aware, High/Low settings. THREE comes in from the engine (E.THREE), so it is the same copy as the game's.
//
//   import { makeJungleFX } from './junglefx.js?v=1';
//   const FX = makeJungleFX(E.THREE, E.scene, { low: LOW });                    // once, in build()
//   const wf = FX.waterfall({ pos, yaw, width: 6, height: 30, mist: true, rainbow: true });   // pos: the top middle of the fall (world); faces +Z turned by yaw
//   FX.sunShafts({ pos, size: new THREE.Vector3(30, 20, 10), dir, count, length: 40, width: 3 });   // shafts start at random points in the box; dir: the way the light travels
//   FX.leaves({ count, box })        // floating leaves in a box that follows the camera (box: Vector3, default 26 × 18 × 26 m)
//   FX.butterflies({ count, box })   // butterflies in a smaller box round the camera (default 14 × 8 × 14 m)
//   FX.gust(dir, strength = 1)       // the wind-gust leaf burst across the view (dir: the wind's world direction); the floating leaves swirl with it
//   FX.update(dt, camera)            // every frame (the effects freeze if it isn't called)
//   FX.stats()                       // { tris, calls, parts: { waterfall: { tris, calls }, mist, rainbow, shafts, leaves, butterflies, burst } }
//   part.visible = false / part.setCount(n) (instanced parts) / part.dispose();   FX.dispose()
// Defaults: High / Low = waterfall 4×24 / 2×12 segments, mist 56 / none, shafts 6 / 3, leaves 140 / 60, butterflies 16 / 8, burst 80 / 36. Counts you pass are halved on Low.
// Every call returns a THREE.Group (already in the scene, under FX.root): .visible, .dispose(), .setCount(n), .tris, .calls. Place effects with their parameters; don't move the groups.
// C3's names work too (same effects):
//   FX.waterfall({ x, z, y0, y1, w, tex })          // a fall from y1 down to y0 at (x, z), facing -Z (the climbers' side); tex: optional streak texture (red = streaks)
//   FX.shafts({ at, dir, n, len, w, size })         // = sunShafts
//   FX.leaves({ n, box: Box3 | Vector3, follow: () => Vector3, radius })   FX.butterflies({ n, box, follow, radius })
//                                                   //   Box3: leaves wrap inside that fixed box; follow: the box centres on what it returns (e.g. the climber); default: the camera
//   FX.tick(dt, t, camera) = update;  FX.report() -> { tris, draws, parts }
//   opts.atlas + opts.atlasRects { leaf: [u0, v0, u1, v1], wing: [...] }: draw leaves / wings from an atlas (wing rect: u from body to tip, v from tail to head); else canvas pictures

const HIGH = { wfX: 4, wfY: 24, mist: 56, shafts: 6, leaves: 140, bflies: 16, burst: 80 };
const LOWQ = { wfX: 2, wfY: 12, mist: 0, shafts: 3, leaves: 60, bflies: 8, burst: 36 };

// ---------- the small pictures (drawn once) ----------
function canvasTex(THREE, w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t;
}
function leafTex(THREE) {   // a pointed leaf with a midrib and veins, white (tinted per leaf), alpha = the shape
  return canvasTex(THREE, 64, 64, (g) => {
    g.translate(32, 32); g.rotate(-0.35);
    const shape = () => { g.beginPath(); g.moveTo(0, -30); g.bezierCurveTo(18, -18, 17, 12, 0, 30); g.bezierCurveTo(-17, 12, -18, -18, 0, -30); };
    const gr = g.createLinearGradient(-16, 0, 16, 0); gr.addColorStop(0, '#c8c8c8'); gr.addColorStop(0.5, '#ffffff'); gr.addColorStop(1, '#b4b4b4');
    shape(); g.fillStyle = gr; g.fill();
    g.strokeStyle = 'rgba(70,70,70,.55)'; g.lineWidth = 2; g.beginPath(); g.moveTo(0, -27); g.lineTo(0, 30); g.stroke();
    g.lineWidth = 1.2; for (let k = -2; k <= 2; k++) { const y = k * 9; g.beginPath(); g.moveTo(0, y + 4); g.lineTo(11, y - 4); g.moveTo(0, y + 4); g.lineTo(-11, y - 4); g.stroke(); }
  });
}
function wingTex(THREE) {   // one butterfly wing: u = 0 at the body, 1 at the tip; v = 0 tail, 1 head. White (tinted), dark rim, two pale spots
  return canvasTex(THREE, 64, 64, (g) => {
    const lobe = (cx, cy, rx, ry, rot) => { g.beginPath(); g.ellipse(cx, cy, rx, ry, rot, 0, Math.PI * 2); };
    g.fillStyle = '#20161c'; lobe(26, 20, 26, 19, -0.5); g.fill(); lobe(20, 45, 18, 15, 0.4); g.fill();
    g.fillStyle = '#d8d8d8'; lobe(25, 21, 21, 14, -0.5); g.fill(); lobe(19, 45, 13, 10, 0.4); g.fill();
    g.fillStyle = '#d8d8d8'; g.fillRect(0, 14, 6, 40);
    g.fillStyle = '#ffffff'; lobe(40, 12, 4, 3, 0); g.fill(); lobe(33, 9, 2.5, 2, 0); g.fill();
  });
}
function streakTex(THREE) {   // the falling water: columns of soft streaks (data, not colour)
  const W = 64, H = 256; return canvasTex(THREE, W, H, (g) => {
    const im = g.createImageData(W, H), d = im.data, rnd = mulberry(11), col = [];
    for (let x = 0; x < W; x++) col.push(0.35 + 0.65 * rnd());
    const seg = []; for (let x = 0; x < W; x++) { const s = []; for (let k = 0; k < 6; k++) s.push([rnd() * H, 10 + rnd() * 70, 0.4 + 0.6 * rnd()]); seg.push(s); }
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      let v = 0.18 * col[x]; for (const [y0, len, a] of seg[x]) { let dy = y - y0; dy -= Math.round(dy / H) * H; if (dy > 0 && dy < len) v += a * Math.sin(Math.PI * dy / len) * col[x]; }
      const xs = 0.5 * v; const i = (y * W + x) * 4; d[i] = d[i + 1] = d[i + 2] = Math.min(255, Math.round(xs * 255 * 1.4)); d[i + 3] = 255; }
    g.putImageData(im, 0, 0);
  }, false);
}
function mulberry(a) { return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ---------- one shader material: the game's fog, tone mapping and colour space, like three's own materials ----------
function fxMat(THREE, { vertex, fragment, uniforms = {}, blend = 'normal', depthWrite = false, side = THREE.FrontSide, transparent = true }) {
  const fogAdd = `#if defined( USE_FOG ) && ! defined( FOG_EXP2 )\n  gl_FragColor.rgb *= 1.0 - smoothstep( fogNear, fogFar, vFogDepth );\n#endif`;   // (additive: fade to nothing, not to the fog colour)
  const m = new THREE.ShaderMaterial({
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog]), fog: true, transparent, depthWrite, side,
    blending: blend === 'add' ? THREE.AdditiveBlending : THREE.NormalBlending,
    vertexShader: `#include <common>\n#include <fog_pars_vertex>\nuniform float uTime;\n${vertex.replace('/*FOG*/', '\n#include <fog_vertex>\n')}`,
    fragmentShader: `#include <common>\n#include <fog_pars_fragment>\nuniform float uTime;\n${fragment.replace('/*END*/', `\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n${blend === 'add' ? fogAdd : '#include <fog_fragment>'}\n`)}`,
  });
  m.uniforms.uTime = { value: 0 }; for (const k in uniforms) m.uniforms[k] = uniforms[k];   // (after the merge: shared uniform objects stay shared)
  return m;
}
const ROT = `vec3 rotAxis(vec3 p, vec3 ax, float a) { float c = cos(a), s = sin(a); return p * c + cross(ax, p) * s + ax * dot(ax, p) * (1.0 - c); }`;

function quadInstGeo(THREE, n, attrs) {   // a unit quad (x, y in -0.5..0.5) drawn n times, with per-instance attributes { name: [itemSize, fn(i) → array] }
  const g = new THREE.InstancedBufferGeometry(); const q = new THREE.PlaneGeometry(1, 1);
  g.index = q.index; g.setAttribute('position', q.getAttribute('position')); g.setAttribute('uv', q.getAttribute('uv'));
  for (const [name, [size, fn]] of Object.entries(attrs)) { const a = new Float32Array(n * size); for (let i = 0; i < n; i++) a.set(fn(i), i * size); g.setAttribute(name, new THREE.InstancedBufferAttribute(a, size)); }
  g.instanceCount = n; return g;
}

export function makeJungleFX(THREE, scene, opts = {}) {
  const Qs = { ...(opts.low ? LOWQ : HIGH), ...(opts.counts || {}) }, rnd = mulberry(opts.seed || 7);
  const root = new THREE.Group(); root.name = 'jungleFX'; scene.add(root);
  const T = { value: 0 }, mats = [], parts = {}, texs = [];
  const AR = (opts.atlas && opts.atlasRects) || {}, LR = { value: AR.leaf ? new THREE.Vector4(...AR.leaf) : new THREE.Vector4(0, 0, 1, 1) };
  const nOf = (n, d) => n == null ? d : opts.low ? Math.max(1, Math.ceil(n / 2)) : n;
  let leafT = null; const getLeaf = () => { if (AR.leaf) return opts.atlas; if (!leafT) { leafT = leafTex(THREE); texs.push(leafT); } return leafT; };
  const camPos = { value: new THREE.Vector3() }, camR = { value: new THREE.Vector3(1, 0, 0) }, camU = { value: new THREE.Vector3(0, 1, 0) }, camF = { value: new THREE.Vector3(0, 0, -1) };
  const tan = { value: new THREE.Vector2(0.4, 0.75) }, sunDir = { value: new THREE.Vector3(-0.4, -0.8, -0.45).normalize() };
  const G = { t: 99, dur: 1.9, dir: new THREE.Vector3(1, 0, 0), s: 0 }, gust = { value: 0 }, burstT = { value: 99 }, burstSide = { value: 1 }, leafOff = { value: new THREE.Vector3() };
  const shown = (o) => { for (; o && o !== root; o = o.parent) if (!o.visible) return false; return !!o; };
  const addPart = (name, mesh, parent = root) => {
    mesh.matrixAutoUpdate = false; mesh.updateMatrix(); mats.push(mesh.material);
    const g = new THREE.Group(), geo = mesh.geometry, inst = !!geo.isInstancedBufferGeometry, per = (geo.index ? geo.index.count : geo.getAttribute('position').count) / 3;
    g.name = 'jfx-' + name; g.add(mesh); parent.add(g); g.mesh = mesh;
    let key = name, k = 2; while (parts[key]) key = name + k++; parts[key] = g;
    Object.defineProperties(g, { tris: { get: () => shown(mesh) ? per * (inst ? geo.instanceCount : 1) : 0 }, calls: { get: () => shown(mesh) && (!inst || geo.instanceCount > 0) ? 1 : 0 } });
    g.setCount = (n) => { if (inst) geo.instanceCount = Math.max(0, Math.min(mesh.userData.max || 0, n | 0)); };
    let dead = false; g.dispose = () => { if (dead) return; dead = true;
      for (const c of [...g.children]) if (c !== mesh && c.dispose) c.dispose();
      if (g.parent) g.parent.remove(g); geo.dispose(); mesh.material.dispose(); const i = mats.indexOf(mesh.material); if (i >= 0) mats.splice(i, 1);
      if (g.userData.centre) { const j = centred.indexOf(g.userData.centre); if (j >= 0) centred.splice(j, 1); } delete parts[key]; };
    return g;
  };
  const centred = [], wrapBox = (o, def) => {   // the box the leaves / butterflies wrap in: round the camera (default), a fixed Box3, or round follow()
    const u = { value: new THREE.Vector3() }, size = def.clone(), c = { u, fn: null, fixed: false };
    if (o.box && o.box.isBox3) { o.box.getCenter(u.value); o.box.getSize(size); c.fixed = true; } else if (o.box && o.box.isVector3) size.copy(o.box);
    if (o.radius) size.set(2 * o.radius, 1.4 * o.radius, 2 * o.radius);
    if (typeof o.follow === 'function') { c.fn = o.follow; c.fixed = false; }
    centred.push(c); return { size, u, c }; };

  // ---------- the waterfall: a curved ribbon of two scrolling streak layers, foam at the foot; mist puffs at the foot and the lip; a rainbow card ----------
  function waterfall(o = {}) {
    let { pos, yaw, width = 6, height = 30, mist = true, rainbow = true, speed = 1, color = 0xcfe9f2, tex } = o;
    if (o.x !== undefined || o.y0 !== undefined || o.y1 !== undefined) { const y0 = o.y0 ?? 0, y1 = o.y1 ?? y0 + height; pos = new THREE.Vector3(o.x || 0, y1, o.z || 0); height = Math.max(1, y1 - y0); if (o.w) width = o.w; if (yaw === undefined) yaw = Math.PI; }
    if (yaw === undefined) yaw = 0;
    const P = pos ? pos.clone() : new THREE.Vector3(), g = new THREE.PlaneGeometry(1, 1, Qs.wfX, Qs.wfY), a = g.getAttribute('position');
    for (let i = 0; i < a.count; i++) { const u = a.getX(i) + 0.5, v = a.getY(i) + 0.5, d = 1 - v;   // v: 1 at the lip, 0 at the foot
      const w = width * (1 + 0.35 * d * d), x = (u - 0.5) * w, y = -height * d, z = 0.06 * width * Math.sin(Math.PI * u) + 1.5 * Math.sqrt(d);   // (it falls away from the cliff: fast at the lip, slower lower down)
      a.setXYZ(i, x, y, z); }
    g.computeBoundingSphere();
    const st = tex || streakTex(THREE); if (tex) st.needsUpdate = true; else texs.push(st); st.wrapS = st.wrapT = THREE.RepeatWrapping;
    const m = fxMat(THREE, { side: THREE.DoubleSide, uniforms: { uTex: { value: st }, uCol: { value: new THREE.Color(color) }, uSpeed: { value: 0.55 * speed * 30 / height } },
      vertex: `varying vec2 vUv; void main() { vUv = uv; vec4 mvPosition = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mvPosition; /*FOG*/ }`,
      fragment: `uniform sampler2D uTex; uniform vec3 uCol; uniform float uSpeed; varying vec2 vUv;
        void main() { float a1 = texture2D(uTex, vec2(vUv.x * 2.0, vUv.y * 1.3 + uTime * uSpeed)).r, a2 = texture2D(uTex, vec2(vUv.x * 3.1 + 0.37, vUv.y * 2.4 + uTime * uSpeed * 1.7)).r;
          float s = a1 * 0.65 + a2 * 0.6, edge = smoothstep(0.0, 0.14, vUv.x) * smoothstep(1.0, 0.86, vUv.x), lip = smoothstep(1.0, 0.95, vUv.y), foam = smoothstep(0.2, 0.0, vUv.y);
          float alpha = clamp(0.28 + s * 0.85, 0.0, 1.0) * edge * lip; alpha = max(alpha, foam * edge * 0.92);
          vec3 col = mix(uCol * 0.7, vec3(1.0), clamp(s * 1.1 + foam, 0.0, 1.0));
          gl_FragColor = vec4(col, alpha * 0.92); /*END*/ }` });
    const mesh = new THREE.Mesh(g, m); mesh.position.copy(P); mesh.rotation.y = yaw; mesh.renderOrder = 2;
    const part = addPart('waterfall', mesh);
    const right = new THREE.Vector3(Math.cos(yaw), 0, -Math.sin(yaw)), fwd = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)), foot = P.clone().addScaledVector(new THREE.Vector3(0, 1, 0), -height).addScaledVector(fwd, 1.6);
    if (mist && Qs.mist > 0) part.mist = mistPuffs(P, foot, right, fwd, width, part);
    if (rainbow) part.rainbow = rainbowCard(foot.clone().addScaledVector(fwd, 2.2).add(new THREE.Vector3(0, height * 0.22, 0)), yaw, width * 1.7, part);
    return part;
  }
  function mistPuffs(lip, foot, right, fwd, width, parent) {   // soft round puffs that rise, grow and fade: 3/4 at the foot, 1/4 at the lip
    const n = Qs.mist, nFoot = Math.round(n * 0.75);
    const g = quadInstGeo(THREE, n, { aSeed: [4, () => [rnd(), rnd(), rnd(), rnd()]], aBase: [4, (i) => { const f = i < nFoot, o = f ? foot : lip; return [o.x, o.y, o.z, f ? 1 : 0]; }] });
    const m = fxMat(THREE, { uniforms: { uR: { value: right.clone() }, uF: { value: fwd.clone() }, uW: { value: width } },
      vertex: `attribute vec4 aSeed; attribute vec4 aBase; uniform vec3 uR; uniform vec3 uF; uniform float uW; varying vec2 vUv; varying float vA;
        void main() { float foot = aBase.w, life = fract(uTime * mix(0.16, 0.3, aSeed.w) + aSeed.x);
          vec3 p = aBase.xyz + uR * (aSeed.y - 0.5) * uW * (foot > 0.5 ? 1.5 : 1.0) + vec3(0.0, 1.0, 0.0) * life * (foot > 0.5 ? 5.0 : -3.0) + uF * life * (foot > 0.5 ? 2.5 + 3.0 * aSeed.z : 0.8);
          float size = (foot > 0.5 ? mix(2.0, 5.5, life) : mix(0.8, 2.2, life)) * (0.7 + 0.6 * aSeed.z);
          vA = sin(3.14159 * life) * (foot > 0.5 ? 0.33 : 0.22); vUv = uv;
          float r = aSeed.w * 6.28 + uTime * 0.2; vec2 c = mat2(cos(r), sin(r), -sin(r), cos(r)) * position.xy * size;
          vec4 mvPosition = modelViewMatrix * vec4(p, 1.0); mvPosition.xy += c; gl_Position = projectionMatrix * mvPosition; /*FOG*/ }`,
      fragment: `varying vec2 vUv; varying float vA; void main() { float d = length(vUv - 0.5) * 2.0; float a = smoothstep(1.0, 0.0, d); a *= a * vA;
        if (a < 0.004) discard; gl_FragColor = vec4(vec3(0.94, 0.97, 1.0), a); /*END*/ }` });
    const mesh = new THREE.Mesh(g, m); mesh.renderOrder = 3; mesh.userData.max = n;
    g.boundingSphere = new THREE.Sphere(lip.clone().lerp(foot, 0.5), lip.distanceTo(foot) * 0.5 + width * 2 + 8);
    return addPart('mist', mesh, parent);
  }
  function rainbowCard(center, yaw, size, parent) {   // a faint arc in the spray (additive, ends fade)
    const g = new THREE.PlaneGeometry(size, size * 0.6), m = fxMat(THREE, { blend: 'add', side: THREE.DoubleSide,
      vertex: `varying vec2 vUv; void main() { vUv = uv; vec4 mvPosition = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mvPosition; /*FOG*/ }`,
      fragment: `varying vec2 vUv; vec3 hue(float h) { return clamp(abs(mod(h * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0); }
        void main() { vec2 p = vec2((vUv.x - 0.5) * 1.667, vUv.y); float r = length(p), b = (r - 0.62) / 0.2;
          float a = smoothstep(0.0, 0.15, b) * smoothstep(1.0, 0.85, b) * smoothstep(0.0, 0.45, vUv.y) * (0.75 + 0.25 * sin(uTime * 0.7));
          gl_FragColor = vec4(hue(0.82 * (1.0 - clamp(b, 0.0, 1.0))) * a * 0.22, 1.0); /*END*/ }` });
    const mesh = new THREE.Mesh(g, m); mesh.position.copy(center); mesh.rotation.y = yaw; mesh.renderOrder = 4; return addPart('rainbow', mesh, parent);
  }

  // ---------- sun shafts: long soft cards that turn round their own axis to face the camera, fade when seen end-on ----------
  function sunShafts({ pos, size, dir, count, length = 40, width = 3, color = 0xffe2a8, strength = 1 } = {}) {
    count = nOf(count, Qs.shafts); const P = pos ? pos.clone() : new THREE.Vector3(), S = size || new THREE.Vector3(30, 20, 10), D = (dir ? dir.clone() : sunDir.value.clone()).normalize();
    const g = quadInstGeo(THREE, count, { aPos: [3, () => [P.x + (rnd() - 0.5) * S.x, P.y + (rnd() - 0.5) * S.y, P.z + (rnd() - 0.5) * S.z]], aSeed: [4, () => [rnd(), rnd(), rnd(), rnd()]] });
    const m = fxMat(THREE, { blend: 'add', side: THREE.DoubleSide, uniforms: { uDir: { value: D }, uLen: { value: length }, uWid: { value: width }, uCol: { value: new THREE.Color(color) }, uK: { value: 0.16 * strength } },
      vertex: `attribute vec3 aPos; attribute vec4 aSeed; uniform vec3 uDir; uniform float uLen; uniform float uWid; varying vec2 vQ; varying float vA;
        void main() { float len = uLen * (0.6 + 0.8 * aSeed.x), t = position.y + 0.5; vec3 ap = (modelMatrix * vec4(aPos, 1.0)).xyz, dr = normalize(mat3(modelMatrix) * uDir); vec3 mid = ap + dr * len * 0.5, toCam = normalize(cameraPosition - mid);
          vec3 side = normalize(cross(dr, toCam)); vec3 p = ap + dr * (t * len) + side * position.x * uWid * (0.6 + 0.7 * aSeed.y) * (0.7 + 0.8 * t);
          vA = (1.0 - abs(dot(toCam, dr))) * (0.55 + 0.45 * sin(uTime * (0.3 + 0.4 * aSeed.z) + aSeed.w * 6.28)) * (0.5 + 0.5 * aSeed.y); vQ = vec2(position.x * 2.0, t);
          vec4 mvPosition = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mvPosition; /*FOG*/ }`,
      fragment: `uniform vec3 uCol; uniform float uK; varying vec2 vQ; varying float vA; void main() { float across = 1.0 - abs(vQ.x); across *= across;
        float a = across * smoothstep(0.0, 0.12, vQ.y) * smoothstep(1.0, 0.45, vQ.y) * vA * uK; gl_FragColor = vec4(uCol * a, 1.0); /*END*/ }` });
    const mesh = new THREE.Mesh(g, m); mesh.renderOrder = 5; mesh.userData.max = count;
    g.boundingSphere = new THREE.Sphere(P.clone().addScaledVector(D, length * 0.5), S.length() * 0.5 + length * 0.75);
    return addPart('shafts', mesh);
  }

  // ---------- floating leaves: tumbling cut-out quads in a box that wraps round the camera; they drift down and swirl in a gust ----------
  const LEAFCOL = [[0.32, 0.62, 0.2], [0.45, 0.72, 0.22], [0.22, 0.5, 0.2], [0.62, 0.78, 0.25], [0.85, 0.62, 0.18], [0.75, 0.4, 0.16]];
  const leafVert = (body) => `${ROT} attribute vec4 aSeed; attribute vec3 aCol; uniform vec3 uSun; uniform vec4 uRect; varying vec2 vUv; varying vec3 vCol; ${body.replace('vUv = uv;', 'vUv = mix(uRect.xy, uRect.zw, uv);')}`;
  const leafCol = (i) => AR.leaf ? [1, 1, 1] : LEAFCOL[i % LEAFCOL.length];
  const leafFrag = `uniform sampler2D uMap; varying vec2 vUv; varying vec3 vCol; void main() { vec4 t = texture2D(uMap, vUv); if (t.a < 0.5) discard; gl_FragColor = vec4(vCol * t.rgb, 1.0); /*END*/ }`;
  function leaves(o = {}) {
    const count = nOf(o.count ?? o.n, Qs.leaves), W = wrapBox(o, new THREE.Vector3(26, 18, 26)), B = W.size;
    const g = quadInstGeo(THREE, count, { aSeed: [4, () => [rnd(), rnd(), rnd(), rnd()]], aCol: [3, (i) => leafCol(i).map((c) => c * (0.85 + 0.3 * rnd()))] });
    const m = fxMat(THREE, { transparent: false, depthWrite: true, side: THREE.DoubleSide, uniforms: { uMap: { value: getLeaf() }, uRect: LR, uC: W.u, uCam: camPos, uBox: { value: B }, uOff: leafOff, uGust: gust, uSun: sunDir },
      vertex: leafVert(`uniform vec3 uC; uniform vec3 uCam; uniform vec3 uBox; uniform vec3 uOff; uniform float uGust;
        void main() { vec3 q = aSeed.xyz * uBox + uOff * (0.6 + 0.8 * aSeed.w) + vec3(sin(uTime * 0.9 + aSeed.w * 20.0) * 0.7, 0.0, cos(uTime * 0.7 + aSeed.x * 15.0) * 0.5);
          vec3 rel = mod(q - uC + uBox * 0.5, uBox) - uBox * 0.5; vec3 e = abs(rel) / uBox;
          float fade = (1.0 - smoothstep(0.36, 0.5, max(e.x, max(e.y, e.z)))) * smoothstep(0.8, 2.2, length(uC + rel - uCam));
          vec3 ax = normalize(vec3(aSeed.y - 0.5, 0.6, aSeed.z - 0.5)); float ang = uTime * (0.8 + 1.6 * aSeed.w) * (1.0 + 2.5 * uGust) + aSeed.x * 6.28;
          vec3 lp = rotAxis(vec3(position.xy, 0.0), ax, ang) * (0.13 + 0.12 * aSeed.y) * fade, nrm = rotAxis(vec3(0.0, 0.0, 1.0), ax, ang);
          vCol = aCol * (0.6 + 0.55 * abs(dot(nrm, uSun))); vUv = uv;
          vec4 mvPosition = viewMatrix * vec4(uC + rel + lp, 1.0); gl_Position = projectionMatrix * mvPosition; /*FOG*/ }`), fragment: leafFrag });
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.userData.max = count; const p = addPart('leaves', mesh); p.userData.centre = W.c; return p;
  }

  // ---------- butterflies: two wing quads that flap, wandering on loops round points in a box round the camera ----------
  function butterflies(o = {}) {
    const count = nOf(o.count ?? o.n, Qs.bflies), AW = opts.atlas && AR.wing, W = wrapBox(o, new THREE.Vector3(14, 8, 14)), B = W.size, PAL = AW ? [[1, 1, 1]] : o.colors || [[0.2, 0.55, 1.0], [1.0, 0.55, 0.12], [1.0, 0.86, 0.2], [0.95, 0.4, 0.75], [0.35, 0.85, 0.95]];
    const g = new THREE.InstancedBufferGeometry(), pos = [], uv = [], wing = [], idx = [];
    for (const s of [-1, 1]) { const o = pos.length / 3; pos.push(0, 0, -0.5, s, 0, -0.5, s, 0, 0.5, 0, 0, 0.5); uv.push(0, 0, 1, 0, 1, 1, 0, 1); wing.push(s, s, s, s); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    g.setIndex(idx); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aWing', new THREE.Float32BufferAttribute(wing, 1));
    const sd = new Float32Array(count * 4), co = new Float32Array(count * 3); for (let i = 0; i < count; i++) { sd.set([rnd(), rnd(), rnd(), rnd()], i * 4); co.set(PAL[i % PAL.length], i * 3); }
    g.setAttribute('aSeed', new THREE.InstancedBufferAttribute(sd, 4)); g.setAttribute('aCol', new THREE.InstancedBufferAttribute(co, 3)); g.instanceCount = count;
    const wt = AW ? opts.atlas : wingTex(THREE); if (!AW) texs.push(wt);
    const m = fxMat(THREE, { transparent: false, depthWrite: true, side: THREE.DoubleSide, uniforms: { uMap: { value: wt }, uC: W.u, uCam: camPos, uBox: { value: B }, uSun: sunDir, uGust: gust, uRect: { value: AW ? new THREE.Vector4(...AR.wing) : new THREE.Vector4(0, 0, 1, 1) }, uSpots: { value: AW ? 0 : 1 } },
      vertex: `${ROT} attribute vec4 aSeed; attribute vec3 aCol; attribute float aWing; uniform vec3 uC; uniform vec3 uCam; uniform vec3 uBox; uniform vec3 uSun; uniform float uGust; uniform vec4 uRect; varying vec2 vUv; varying vec3 vCol;
        void main() { float sp = 0.35 + 0.35 * aSeed.w, ph = aSeed.x * 6.28, R = 1.2 + 1.8 * aSeed.y, t = uTime * sp + ph;
          vec3 home = aSeed.xyz * uBox + vec3(uTime * 0.25 * (aSeed.w - 0.5), 0.0, 0.0);
          vec3 wan = vec3(sin(t) * R, sin(t * 1.7 + ph) * 0.6 + sin(uTime * 3.1 + ph) * 0.08, cos(t * 0.8) * R);
          vec3 vel = vec3(cos(t) * R, 0.0, -0.8 * sin(t * 0.8) * R);
          vec3 rel = mod(home + wan - uC + uBox * 0.5, uBox) - uBox * 0.5; vec3 e = abs(rel) / uBox;
          float fade = (1.0 - smoothstep(0.36, 0.5, max(e.x, max(e.y, e.z)))) * smoothstep(0.6, 1.6, length(uC + rel - uCam));
          float flap = (0.35 + 0.95 * (0.5 + 0.5 * sin(uTime * (11.0 + 5.0 * aSeed.z) * (1.0 + uGust) + ph))) * aWing;
          vec3 lp = vec3(position.x * cos(flap), abs(position.x) * sin(abs(flap)), position.z);
          float yaw = atan(vel.x, vel.z); lp = rotAxis(lp, vec3(0.0, 1.0, 0.0), yaw);
          vec3 nrm = rotAxis(vec3(-sin(flap), cos(flap), 0.0), vec3(0.0, 1.0, 0.0), yaw);
          lp *= (0.075 + 0.045 * aSeed.z) * fade; vCol = aCol * (0.7 + 0.45 * abs(dot(nrm, uSun))); vUv = mix(uRect.xy, uRect.zw, uv);
          vec4 mvPosition = viewMatrix * vec4(uC + rel + lp, 1.0); gl_Position = projectionMatrix * mvPosition; /*FOG*/ }`,
      fragment: `uniform sampler2D uMap; uniform float uSpots; varying vec2 vUv; varying vec3 vCol; void main() { vec4 t = texture2D(uMap, vUv); if (t.a < 0.5) discard; gl_FragColor = vec4(mix(vCol * t.rgb * 1.15, vec3(1.0, 0.98, 0.9), step(0.97, t.r) * uSpots), 1.0);   // (pure white = the pale spots) /*END*/ }` });
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.userData.max = count; const p = addPart('butterflies', mesh); p.userData.centre = W.c; return p;
  }

  // ---------- the gust burst: leaves streaming across the view, in front of the camera, for G.dur seconds after FX.gust() ----------
  function burst() {
    const n = Qs.burst, g = quadInstGeo(THREE, n, { aSeed: [4, () => [rnd(), rnd(), rnd(), rnd()]], aCol: [3, (i) => leafCol(i).map((c) => c * (0.9 + 0.25 * rnd()))] });
    const m = fxMat(THREE, { transparent: false, depthWrite: true, side: THREE.DoubleSide, uniforms: { uMap: { value: getLeaf() }, uRect: LR, uC: camPos, uR: camR, uU: camU, uF: camF, uTan: tan, uBT: burstT, uSide: burstSide, uDur: { value: G.dur }, uSun: sunDir },
      vertex: leafVert(`uniform vec3 uC; uniform vec3 uR; uniform vec3 uU; uniform vec3 uF; uniform vec2 uTan; uniform float uBT; uniform float uSide; uniform float uDur;
        void main() { float d = 2.5 + aSeed.x * 9.0, pr = (uBT - aSeed.z * 0.55) / (uDur * (0.55 + 0.35 * aSeed.w)); float on = step(0.0, pr) * step(pr, 1.0);
          float hw = d * uTan.x + 1.2, hh = d * uTan.y; float x = mix(-hw, hw, pr) * uSide, y = (aSeed.y - 0.5) * 1.8 * hh + sin(pr * 7.0 + aSeed.w * 6.28) * 0.35 * d * 0.12 - pr * 0.3 * d * 0.12;
          vec3 ax = normalize(vec3(aSeed.y - 0.5, 0.7, aSeed.w - 0.5)); float ang = pr * (8.0 + 10.0 * aSeed.y) + aSeed.x * 6.28;
          vec3 lp = rotAxis(vec3(position.xy, 0.0), ax, ang) * (0.12 + 0.1 * aSeed.y) * (0.6 + d * 0.09) * on, nrm = rotAxis(vec3(0.0, 0.0, 1.0), ax, ang);
          vCol = aCol * (0.6 + 0.55 * abs(dot(nrm, uSun))); vUv = uv;
          vec4 mvPosition = viewMatrix * vec4(uC + uF * d + uR * x + uU * y + lp, 1.0); gl_Position = projectionMatrix * mvPosition; /*FOG*/ }`), fragment: leafFrag });
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.visible = false; mesh.userData.max = n; mesh.renderOrder = 6; return addPart('burst', mesh);
  }
  const B = burst();

  const FX = {
    root, parts, quality: opts.low ? 'low' : 'high', settings: Qs,
    waterfall, sunShafts, leaves, butterflies,
    shafts(o = {}) { return sunShafts({ pos: o.at || o.pos, dir: o.dir, count: o.n ?? o.count, length: o.len ?? o.length ?? 40, width: o.w ?? o.width ?? 3, size: o.size || new THREE.Vector3(10, 4, 6), color: o.color, strength: o.strength }); },
    tick(dt, t, camera) { FX.update(dt, camera); },
    report() { const st = FX.stats(); return { tris: st.tris, draws: st.calls, parts: st.parts }; },
    sun(dir) { sunDir.value.copy(dir).normalize(); },   // (the light's direction, for the leaves' and wings' shading)
    gust(dir, strength = 1) { G.t = 0; G.s = strength; if (dir) G.dir.copy(dir).normalize(); burstT.value = 0; B.mesh.visible = true;
      B.setCount(Math.round(B.mesh.userData.max * Math.min(1, 0.4 + 0.6 * strength))); },
    update(dt, camera) {
      dt = Math.min(0.1, Math.max(0, dt || 0)); T.value += dt; for (const m of mats) m.uniforms.uTime.value = T.value;
      if (camera) { camera.updateMatrixWorld(); const e = camera.matrixWorld.elements; camPos.value.setFromMatrixPosition(camera.matrixWorld);
        camR.value.set(e[0], e[1], e[2]).normalize(); camU.value.set(e[4], e[5], e[6]).normalize(); camF.value.set(-e[8], -e[9], -e[10]).normalize();
        if (camera.isPerspectiveCamera) { tan.value.y = Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2); tan.value.x = tan.value.y * camera.aspect; }
        burstSide.value = G.dir.dot(camR.value) >= 0 ? 1 : -1; }
      for (const c of centred) { if (c.fn) { const v = c.fn(); if (v) c.u.value.copy(v); } else if (!c.fixed) c.u.value.copy(camPos.value); }
      G.t += dt; burstT.value = G.t; if (G.t > G.dur * 1.25 && B.mesh.visible) B.mesh.visible = false;
      const gs = G.t < G.dur ? Math.sin(Math.PI * G.t / G.dur) * G.s : 0; gust.value = gs;
      leafOff.value.x += (0.25 + G.dir.x * gs * 7) * dt; leafOff.value.y += (-0.32 + G.dir.y * gs * 7 + gs * 1.2) * dt; leafOff.value.z += (0.1 + G.dir.z * gs * 7) * dt;
    },
    stats() { const out = { tris: 0, calls: 0, parts: {} }; for (const [k, p] of Object.entries(parts)) { const t = p.tris, c = p.calls; out.parts[k] = { tris: t, calls: c }; out.tris += t; out.calls += c; } return out; },
    dispose() { for (const p of Object.values(parts)) p.dispose(); for (const t of texs) t.dispose(); scene.remove(root); },
  };
  return FX;
}
