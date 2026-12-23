// HELMET COLOURS (2026-12-06, Michal: "If multiple players share the same skin, assign up to 20 distinct helmet colors so each player with the
// same skin has a unique helmet color, consistent across the game and the broadcast view").
// The four riders are single Tripo meshes: the helmet is painted into the body's one picture, there is no helmet part to swap. So the helmet is
// found twice over: once by place (a vertex weight, aHelm: the cap of the head above the brow, ears and face left out, from the rest pose) and
// once by colour (in the shader: the picture's own helmet hue). Where both agree the picture's colour is swapped for the player's helmet colour,
// its light and shade kept (the new colour times how bright the picture is there against the helmet's usual brightness), so the vents, the rim
// and the shine still show. Helmet 0 is the rider's own colour (nothing changes); 1..19 are the other colours of the palette, in a fixed order.
// The class host hands out the numbers: per skin, in join order (host.js helmFor); the phone gets its own number (and the podium everybody's)
// and the whiteboard gets everybody's in the players list, so one player's helmet is the same colour on every screen.
export const HELM_N = 20;
// 20 colours far apart from each other (hue, and light/dark for the near ones); each skin drops the one nearest its own helmet and puts its own first
const PAL = [0xe0262f, 0xff7a1a, 0xffd21f, 0x9be22d, 0x1fa83a, 0x12b5a6, 0x22d3ee, 0x3b82f6, 0x1e3a8a, 0x7c3aed, 0xc026d3, 0xff5fa8,
  0xf4f4f4, 0x2b2d33, 0x9aa3ad, 0x8b5a2b, 0xd4a017, 0x7fffd4, 0x8b0f3a, 0x6b8e23];
// per skin: the helmet's own colour in the picture (sRGB) and how wide a hue/saturation window catches it; the cap's place, relative to the head
// bone in the rest pose (model units: the riders are ~0.98 tall): seen from a point cy above the bone, the cap is what rises above an angle that is
// ef degrees towards the face (the helmet overhangs the brow, the eyes stay under it) and eb towards the back of the head (the helmet comes down
// low there), in between by the direction (fa..fb: from where round the head the face angle starts and is full); below yMax (the robot's antenna heart keeps its red). The ears are left to the colour test.
export const HELM_SKIN = {
  fox: { ref: 0x7a2fb2, hTol: 0.07, sMin: 0.30, cy: 0.14, ef: 25, eb: -45, yMax: 9 },
  rob: { ref: 0xc81e24, hTol: 0.06, sMin: 0.40, cy: 0.14, ef: 0, eb: -45, yMax: 0.30 },
  bear: { ref: 0x3d9a22, hTol: 0.12, sMin: 0.35, cy: 0.11, ef: 0, eb: -50, yMax: 9 },
  hare: { ref: 0x58b2e4, hTol: 0.09, sMin: 0.22, cy: 0.15, ef: -5, eb: -50, yMax: 9 },
  cat: { ref: 0xee68bb, hTol: 0.08, sMin: 0.25, cy: 0.14, ef: -5, eb: -50, yMax: 9, own: true, nose: [0.030, 0.100] },   // (own: his new file for the downhill bike colours everything on his head bone that has the helmet's colour, so the front edge, the flaps and the sleeves come out right; nose: half width and height of a place that stays pink)
  otter: { ref: 0x01ccb3, hTol: 0.07, sMin: 0.35, cy: 0.14, ef: -5, eb: -50, yMax: 9, own: true },
  panda: { ref: 0xf0bb04, hTol: 0.06, sMin: 0.45, cy: 0.14, ef: -5, eb: -50, yMax: 9, own: true },
  raccoon: { ref: 0xee530e, hTol: 0.06, sMin: 0.45, cy: 0.14, ef: -5, eb: -50, yMax: 9, own: true },
};
const hexRGB = (h) => [((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255];
function hsv(h) { const [r, g, b] = hexRGB(h), mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn; let hu = 0;
  if (d > 0) hu = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; return [((hu / 6) + 1) % 1, mx ? d / mx : 0, mx]; }
// the colour list of one skin: its own helmet first, then the palette without the entry nearest to it (so 20 in all, all different)
const LISTS = {};
export function helmList(skin) {
  if (LISTS[skin]) return LISTS[skin]; const P = HELM_SKIN[skin] || HELM_SKIN.fox, [r0, g0, b0] = hexRGB(P.ref);
  let near = 0, best = 1e9; PAL.forEach((c, i) => { const [r, g, b] = hexRGB(c), d = (r - r0) ** 2 + (g - g0) ** 2 + (b - b0) ** 2; if (d < best) { best = d; near = i; } });
  return (LISTS[skin] = [P.ref, ...PAL.filter((_, i) => i !== near)]);
}
export const helmHex = (skin, i) => helmList(skin)[((i | 0) % HELM_N + HELM_N) % HELM_N];
export const helmCss = (skin, i) => '#' + helmHex(skin, i).toString(16).padStart(6, '0');

// once per loaded ride file: the aHelm weight on the body's vertices (shared by every copy of that rider, the light whiteboard one too)
export function helmPrep(THREE, scene, skin) {
  const P = HELM_SKIN[skin]; if (!P) return; scene.updateMatrixWorld(true);
  let head = null; scene.traverse((o) => { if (o.isBone && /Head$/.test(o.name)) head = o; }); if (!head) return;
  const H = new THREE.Vector3(); head.getWorldPosition(H); const v = new THREE.Vector3(), sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  scene.traverse((o) => { if (!o.isSkinnedMesh || o.geometry.attributes.aHelm || /^Goggles/.test(o.name)) return;   /* (the new riders' goggles keep their own colours) */ const pos = o.geometry.attributes.position, w = new Float32Array(pos.count), SI = P.own && scene.getObjectByName('Goggles') ? o.geometry.attributes.skinIndex : null, SW = o.geometry.attributes.skinWeight, isH = SI && o.skeleton.bones.map((q) => /Head/.test(q.name));
    for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i); o.applyBoneTransform(i, v); o.localToWorld(v); const x = v.x - H.x, y = v.y - H.y, z = v.z - H.z;
      if (SI) { let h = 0, a = 0; for (let k = 0; k < 4; k++) { const q = SW.getComponent(i, k); a += q; if (isH[SI.getComponent(i, k)]) h += q; } w[i] = P.nose && Math.abs(x) < P.nose[0] && y < P.nose[1] && z > 0.05 ? 0 : sm(0.35, 0.6, h / (a || 1)); continue; }
      const hz = Math.hypot(x, z) || 1e-6, el = Math.atan2(y - P.cy, hz) * 180 / Math.PI, e0 = P.eb + (P.ef - P.eb) * sm(P.fa ?? -0.3, P.fb ?? 0.5, z / hz);   /* (the whole front half: the face angle) */
      w[i] = sm(e0 - 3, e0 + 3, el) * (1 - sm(P.yMax - 0.01, P.yMax, y)); }
    o.geometry.setAttribute('aHelm', new THREE.BufferAttribute(w, 1)); });
}
// the shader part: every rider's body material (the full one and the light one) gets its own copy with the swap built in
function patch(m, skin) {
  const P = HELM_SKIN[skin], [h, s, v] = hsv(P.ref), u = m.userData.helmU = { uHelmCol: { value: new m.color.constructor(0xffffff) }, uHelmOn: { value: 0 }, uHelmDbg: { value: 0 },
    uHelmRef: { value: [h, s, v, P.hTol] }, uHelmSMin: { value: P.sMin }, uHelmRefL: { value: 0 } };
  const rl = hexRGB(P.ref).map((c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)); u.uHelmRefL.value = 0.2126 * rl[0] + 0.7152 * rl[1] + 0.0722 * rl[2];
  const toy = m.userData.toy ? m.onBeforeCompile : null, key = toy ? m.customProgramCacheKey.call(m) : '';   // (the toy look of the new MTB is a shader of its own: it goes first, the swap goes into it)
  m.onBeforeCompile = (sh, r) => {
    if (toy) toy(sh, r); Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aHelm;\nvarying float vHelm;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvHelm = aHelm;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying float vHelm; uniform vec3 uHelmCol; uniform float uHelmOn, uHelmDbg, uHelmSMin, uHelmRefL; uniform vec4 uHelmRef;
vec3 helmHsv(vec3 c) { vec4 K = vec4(0., -1. / 3., 2. / 3., -1.); vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g)); vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
  float d = q.x - min(q.w, q.y); return vec3(abs(q.z + (q.w - q.y) / (6. * d + 1e-6)), d / (q.x + 1e-6), q.x); }`).replace('#include <color_fragment>', `#include <color_fragment>
if (vHelm > 0.001 && (uHelmOn > 0.5 || uHelmDbg > 0.5)) { vec3 hs = helmHsv(pow(max(diffuseColor.rgb, vec3(0.)), vec3(1. / 2.2))); float dh = abs(hs.x - uHelmRef.x); dh = min(dh, 1. - dh);
  float mk = vHelm * (1. - smoothstep(uHelmRef.w, uHelmRef.w + 0.04, dh)) * smoothstep(uHelmSMin - 0.1, uHelmSMin, hs.y) * smoothstep(0.06, 0.14, hs.z);
  float L = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722)); vec3 nc = min(uHelmCol * (L / uHelmRefL), vec3(1.));
  if (uHelmDbg > 1.5) mk = vHelm;
  diffuseColor.rgb = uHelmDbg > 0.5 ? mix(diffuseColor.rgb * 0.35, vec3(1., 0., 1.), mk) : mix(diffuseColor.rgb, nc, mk); }`);
  };
  m.customProgramCacheKey = () => key + 'helm1'; m.needsUpdate = true; return m;
}
// a rider copy (makeRider's R) wears helmet number i (0 = its own colour); the first call gives the copy its own materials
// make = how to copy a toy material, which must never be cloned: helmSet(R, skin, i, false, (m) => toyMaterial('plastic', { map: m.map, side: m.side, own: true, kick: 0.9, cap: 0.1 }))
export function helmSet(R, skin, i, dbg = false, make = null) {
  if (!HELM_SKIN[skin] || !R) return; i = ((i | 0) % HELM_N + HELM_N) % HELM_N;
  if (!R.helmMats) { R.helmMats = []; const own = new Map(), mk = (m) => { if (!m) return m; if (!own.has(m)) { const c = patch(make && m.userData.toy ? make(m) : m.clone(), skin); own.set(m, c); R.helmMats.push(c); } return own.get(m); };
    R.sc.traverse((o) => { if (o.isSkinnedMesh && o.geometry.attributes.aHelm) o.material = mk(o.material); });
    if (R.liteParts) for (const x of R.liteParts) if (x.m.isSkinnedMesh) { x.mat = mk(x.mat); x.liteMat = mk(x.liteMat); x.m.material = R.isLite ? x.liteMat : x.mat; } }
  for (const m of R.helmMats) { const u = m.userData.helmU; u.uHelmOn.value = i ? 1 : 0; u.uHelmDbg.value = +dbg || 0; u.uHelmCol.value.setHex(helmHex(skin, i));   /* (setHex reads sRGB: the uniform is linear) */ }
  R.helm = i;
}
// (tests) what a rider copy wears: its number, whether the swap is on, the colour in its shader (sRGB hex), how many materials carry it
export function helmInfo(R) { const m = R && R.helmMats && R.helmMats[0], u = m && m.userData.helmU; return { helm: (R && R.helm) | 0, on: u ? u.uHelmOn.value : 0, col: u && u.uHelmOn.value ? u.uHelmCol.value.getHexString() : 'own', mats: R && R.helmMats ? R.helmMats.length : 0 }; }
