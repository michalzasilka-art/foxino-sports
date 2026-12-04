// tripodress.js — scene dressing from the Tripo models (2026-12-01, Michal sent two "upgraded look" pictures for the Snowboard big air and
// Paddling: "do it as close as to the created example images ... use tripo ai for a lot of things min 20 objects"). 21 Tripo Studio models
// (Smart Mesh, 600–3,000 triangles, textures shrunk to 512/1024 px) in models/tripo/, made from ChatGPT pictures of each object in those
// two pictures (Foxino/Foxino Sports/Scene Upgrade 2026-12-01). (Michal, same day: "Dont shrink anything if not needed the models look perfect in
// tripo": the files are Tripo's own exports again, full 2k textures, and every model is scaled evenly.) Here: loading them once, turning each into one geometry standing on y = 0,
// and placing many copies as instanced meshes in short stretches that are only drawn near the camera (so the frame stays under 100k).
const DIR = 'models/tripo/', CACHE = {};
// each model: one geometry (centred, base on y = 0, its own size kept) and its one material
export function tripoLoad(E, names) {
  const { THREE } = E;
  return Promise.all(names.map((n) => CACHE[n] || (CACHE[n] = E.loadGLB(`${DIR}${n}.glb?v=2`).then((gl) => {
    const root = gl.scene; root.updateMatrixWorld(true); let mesh = null; root.traverse((o) => { if (o.isMesh && !mesh) mesh = o; }); if (!mesh) return null;
    const geo = mesh.geometry.clone().applyMatrix4(mesh.matrixWorld); geo.computeBoundingBox(); const bb = geo.boundingBox;
    geo.translate(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2); geo.computeBoundingBox(); geo.computeBoundingSphere();
    const mat = mesh.material; if (mat.map) { mat.map.colorSpace = THREE.SRGBColorSpace; mat.map.anisotropy = 4; } mat.envMapIntensity = 0.35;   /* (Tripo's own material otherwise) */
    return { name: n, geo, mat, size: geo.boundingBox.getSize(new THREE.Vector3()) };
  }).catch((e) => { console.warn('tripo model', n, e); return null; })))).then((L) => Object.fromEntries(L.map((m, i) => [names[i], m])));
}
// the floodlight's lamp panel glows: the bright warm-yellow parts of its picture light up (night)
export function lampGlow(mat, k = 2.2) {
  if (!mat || mat.userData.glow) return; mat.userData.glow = true;
  mat.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
    { float warm = smoothstep(0.55, 0.8, diffuseColor.r) * smoothstep(0.45, 0.7, diffuseColor.g) * (1.0 - smoothstep(0.45, 0.7, diffuseColor.b)); totalEmissiveRadiance += diffuseColor.rgb * warm * ${k.toFixed(2)}; }`); };
  mat.customProgramCacheKey = () => 'tripoGlow'; mat.needsUpdate = true;
}
const WIN = [];   // the stretches drawn only near the camera: { z0, z1, o, back, ahead }
export function tripoReset() { WIN.length = 0; LODS.length = 0; LODK = 1; }
// (2026-12-04) a game's triangle guard: 1 = the stretches switch on at their own distance ahead, less = closer (0.55 = at 55 % of it)
let LODK = 1; export function tripoLodK(k) { LODK = k; }
// copies of one model: items = [x, y, z, yaw, size, tilt?]; size = its height in metres (or its width with { by: 'x' }); grouped in stretches
// of `cell` metres along z, each drawn only while the camera is within [z0 - back, z1 + ahead] of it (or always, with { always: true })
export function tripoField(E, M, items, o = {}) {
  const { THREE } = E, out = []; if (!M || !items.length) return out; const cell = o.cell || 40, by = o.by || 'y', base = M.size[by] || 1;
  const cells = new Map(); for (const it of items) { const k = Math.floor(it[2] / cell); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(it); }
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'XYZ')   /* (the slope's tilt after the turn: a fence turned along the course still lies along the slope) */, p = new THREE.Vector3(), s = new THREE.Vector3();
  for (const [k, L] of cells) {
    const im = new THREE.InstancedMesh(o.geo || M.geo, o.mat || M.mat, L.length);
    L.forEach(([x, y, z, yaw, size, tilt = 0], i) => { e.set(tilt, yaw, 0); q.setFromEuler(e); im.setMatrixAt(i, m4.compose(p.set(x, y, z), q, s.setScalar(size / base))); });
    im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.userData.tripo = M.name; im.castShadow = !!o.cast; im.receiveShadow = true; im.userData.noCast = !o.cast; im.frustumCulled = true;
    (o.parent || E.scene).add(im); out.push(im);
    if (!o.always) WIN.push({ z0: k * cell, z1: (k + 1) * cell, o: im, back: o.back ?? 12, ahead: o.ahead ?? 70, far: !!o.far });   /* (far: drawn only OUTSIDE the stretch: the picture trees that make way for the real ones) */
  }
  return out;
}
// big mountains on a ring round the camera (like the engine's mountain backdrop: they move with the camera, so they always stand far away)
let RING = null;
export function tripoMountains(E, M, peaks, { tint = 0xffffff, y = -60, emissive = 0x000000 } = {}) {
  const { THREE } = E; if (!M) return null; if (RING && RING.parent) RING.parent.remove(RING);
  const mat = M.mat.clone(); mat.fog = false; mat.color.setHex(tint); if (emissive) { mat.emissive = new THREE.Color(emissive); mat.emissiveMap = mat.map; }
  RING = new THREE.Group(); RING.userData.y = y;
  for (const [ang, dist, h, yaw] of peaks) { const m = new THREE.Mesh(M.geo, mat); const sc = h / M.size.y; m.scale.set(sc, sc, sc); m.position.set(Math.sin(ang) * dist, 0, Math.cos(ang) * dist); m.rotation.y = yaw; m.userData.noCast = true; m.renderOrder = -1; RING.add(m); }   /* (frustum-culled: only the peaks in view cost triangles) */
  E.scene.add(RING); return RING;
}
// every frame: the stretches near the camera on, the rest off; the mountain ring follows the camera
export function tripoTick(E) {
  const c = E.camera.position; if (BBR.value) { BBR.value.setFromMatrixColumn(E.camera.matrixWorld, 0); BBR.value.y = 0; if (BBR.value.lengthSq() > 1e-6) BBR.value.normalize(); else BBR.value.set(-1, 0, 0); } lodTick(E);
  for (const W of WIN) { const near = c.z > W.z0 - W.ahead * LODK && c.z < W.z1 + W.back, on = W.far ? !near : near; if (W.o.visible !== on) W.o.visible = on; }
  if (RING && RING.parent) RING.position.set(c.x, c.y + RING.userData.y, c.z);
}
// a "FINISH"-style word on a plain board (the Tripo arch's white sign has no text)
export function wordPlane(E, text, w, h, { color = '#e8304a', bg = '#ffffff' } = {}) {
  const { THREE } = E, cv = document.createElement('canvas'); cv.width = 1024; cv.height = Math.round(1024 * h / w); const x = cv.getContext('2d');
  x.fillStyle = bg; x.fillRect(0, 0, cv.width, cv.height); x.fillStyle = color; x.textAlign = 'center'; x.textBaseline = 'middle';
  let fs = cv.height * 0.78; x.font = `400 ${fs}px 'Lilita One', 'Arial Black', sans-serif`; while (x.measureText(text).width > cv.width * 0.86 && fs > 10) { fs -= 4; x.font = `400 ${fs}px 'Lilita One', 'Arial Black', sans-serif`; }
  x.fillText(text, cv.width / 2, cv.height * 0.54); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); m.userData.noCast = true; return m;
}
// (Michal: "make all the trees the same") the far trees: a picture of the Tripo pine itself (its own texture, seen from the side, rendered once),
// on two crossed quads standing on y = 0, the same height as the model; the near trees are the model. Returns { geo, mat, size } like a model.
const IMP = {};
export function pictureTree(E, M) {
  if (!M) return null; if (IMP[M.name]) return IMP[M.name]; const { THREE } = E, R = E.renderer, w = Math.max(M.size.x, M.size.z), h = M.size.y, px = 512, pw = Math.round(px * w / h);
  const rt = new THREE.WebGLRenderTarget(pw, px, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
  const sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-w / 2, w / 2, h, 0, 0.01, 50), mesh = new THREE.Mesh(M.geo, new THREE.MeshBasicMaterial({ map: M.mat.map, color: M.mat.color }));
  sc.add(mesh); cam.position.set(0, 0, 20); cam.lookAt(0, 0, 0); cam.position.y = 0; cam.updateMatrixWorld(true);
  const keep = { rt: R.getRenderTarget(), cc: R.getClearColor(new THREE.Color()), ca: R.getClearAlpha() };
  try { R.setRenderTarget(rt); R.setClearColor(0x000000, 0); R.clear(true, true, false); R.render(sc, cam); } finally { R.setRenderTarget(keep.rt); R.setClearColor(keep.cc, keep.ca); }
  const q1 = new THREE.PlaneGeometry(w, h), q2 = q1.clone().rotateY(Math.PI / 2), geo = new THREE.BufferGeometry(), pa = [...q1.attributes.position.array, ...q2.attributes.position.array], ua = [...q1.attributes.uv.array, ...q2.attributes.uv.array];
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pa, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(ua, 2)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(new Array(pa.length / 3).fill(0).flatMap(() => [0, 1, 0]), 3));
  geo.setIndex([0, 2, 1, 2, 3, 1, 4, 6, 5, 6, 7, 5]); geo.translate(0, h / 2, 0); geo.computeBoundingBox(); geo.computeBoundingSphere();
  const mat = new THREE.MeshStandardMaterial({ map: rt.texture, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.95 });
  return (IMP[M.name] = { name: M.name + '-picture', geo, mat, size: new THREE.Vector3(w, h, w), rt });
}
// ---------------------------------------------------------------------------------------------------------------------------------------
// (2026-12-01, Michal: "now just for the forest, at the side of the slope ... make it look 3D, not this paper style, like 3D with half being
// cut off and behind it like wallpaper 2D ... that shows the forest deeper and deeper with fog ... it must look like really 3D, but it's not.
// But also make the trees next to the slope the best quality you can") THE SIDE FOREST, in three layers:
//   1. the trees next to the slope: the Tripo pine itself (the model, full texture), out to well ahead of the camera;
//   2. further off, the same pine as a LIT picture (rendered once with the scene's own lights, seen from up the hill, the way the rider sees
//      it) on one quad that always turns to face the camera (no crossed "paper" quads);
//   3. behind them the WALLPAPER: panels standing on the snow, each a picture of a deep forest of that pine (dozens of them on rising
//      ground, fading row by row into the fog), turned to face up the hill like louvres so they are never seen edge-on, their feet following
//      the hills (so nothing floats) and overlapping, so the forest goes on and on into the fog.
// The pictures are rendered here, at load, from the model (no image files): the colours are the scene's (its fog, its sun, its sky light).
const BBR = { value: null }, K = 0.5;   // (the camera's right, for the turning quads; K: the pictures keep half the light, so bright snow keeps its headroom)
const BAKED = [];   // (the render targets of the last bake, freed on the next)
function bbMat(E, map) {   // an unlit quad that turns round its own upright axis to face the camera (all of them parallel: they never cut each other)
  const { THREE } = E; if (!BBR.value) BBR.value = new THREE.Vector3(-1, 0, 0);
  const m = new THREE.MeshBasicMaterial({ map, alphaTest: 0.5, side: THREE.DoubleSide, color: new THREE.Color(1 / K, 1 / K, 1 / K) });
  m.onBeforeCompile = (sh) => { sh.uniforms.uBBRight = BBR; sh.vertexShader = 'uniform vec3 uBBRight;\n' + sh.vertexShader.replace('#include <project_vertex>', `
    #ifdef USE_INSTANCING
      vec4 bbC = modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0); float bbX = length(instanceMatrix[0].xyz), bbY = length(instanceMatrix[1].xyz);
    #else
      vec4 bbC = modelMatrix * vec4(0.0, 0.0, 0.0, 1.0); float bbX = length(modelMatrix[0].xyz), bbY = length(modelMatrix[1].xyz);
    #endif
    vec4 mvPosition = viewMatrix * vec4(bbC.xyz + uBBRight * transformed.x * bbX + vec3(0.0, transformed.y * bbY, 0.0), 1.0);
    gl_Position = projectionMatrix * mvPosition;`); };
  m.customProgramCacheKey = () => 'tripoBB'; return m;
}
// a small scene lit like the game's (hemisphere, sun, rim, the sky's reflections), turned by -yaw: what a camera looking along yaw sees
function litScene(E, yaw = 0) {
  const { THREE } = E, sc = new THREE.Scene(), Y = new THREE.Vector3(0, 1, 0), H = E.hemi; sc.add(new THREE.HemisphereLight(H.color, H.groundColor, H.intensity * K));
  for (const L of [E.sun, E.rim]) { if (!L) continue; const d = new THREE.Vector3().subVectors(L.position, (L.target || E.sun.target).position); if (d.lengthSq() < 1e-6) d.set(0.3, 0.85, -0.35);
    d.normalize().applyAxisAngle(Y, -yaw); const l = new THREE.DirectionalLight(L.color, L.intensity * K); l.position.copy(d).multiplyScalar(50); sc.add(l, l.target); }
  if (E.scene.environment) { sc.environment = E.scene.environment; sc.environmentIntensity = (E.scene.environmentIntensity ?? 1) * K; if (sc.environmentRotation) sc.environmentRotation.set(0, -yaw, 0); }
  return sc;
}
function fogCol(E) { const { THREE } = E, c = new THREE.Color(); if (E.fogColor != null) c.setHex(E.fogColor); else if (E.scene.fog) c.copy(E.scene.fog.color); else c.setHex(0x3a3f9a); return c; }
function newRT(E, w, h) { const { THREE } = E, rt = new THREE.WebGLRenderTarget(w, h, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
  rt.texture.colorSpace = THREE.SRGBColorSpace; rt.texture.anisotropy = 4; BAKED.push(rt); return rt; }
// render jobs [{ sc, cam, x, y, w, h }] into one target (each in its own tile), transparent where there is nothing
function bakeInto(E, rt, jobs, clear) {
  const R = E.renderer, keep = { rt: R.getRenderTarget(), cc: R.getClearColor(new E.THREE.Color()), ca: R.getClearAlpha(), sm: R.shadowMap.autoUpdate, ac: R.autoClear, tri: R.info.render.triangles, calls: R.info.render.calls };
  try { R.shadowMap.autoUpdate = false; R.autoClear = false; R.setClearColor(clear, 0); rt.scissorTest = false; rt.viewport.set(0, 0, rt.width, rt.height); R.setRenderTarget(rt); R.clear(true, true, true);
    for (const j of jobs) { rt.viewport.set(j.x, j.y, j.w, j.h); rt.scissor.set(j.x, j.y, j.w, j.h); rt.scissorTest = true; R.setRenderTarget(rt); R.clear(false, true, false); R.render(j.sc, j.cam); }
  } finally { rt.scissorTest = false; rt.viewport.set(0, 0, rt.width, rt.height); R.setRenderTarget(keep.rt); R.setClearColor(keep.cc, keep.ca); R.shadowMap.autoUpdate = keep.sm; R.autoClear = keep.ac; R.info.render.triangles = keep.tri; R.info.render.calls = keep.calls; }   /* (a bake is not part of the frame's count) */
}
export function freeBakes() { for (const rt of BAKED.splice(0)) rt.dispose(); }
// layer 2: the pine as a lit picture (seen from up the hill) on a quad that faces the camera; { geo, mat, size } like a model, for tripoField
export function pineImpostor(E, M) {
  if (!M) return null; const { THREE } = E, w = Math.max(M.size.x, M.size.z) * 1.04, h = M.size.y * 1.02, ph = 1024, pw = Math.max(64, Math.round(ph * w / h / 4) * 4);
  const sc = litScene(E, 0); sc.add(new THREE.Mesh(M.geo, M.mat));
  const cam = new THREE.OrthographicCamera(-w / 2, w / 2, h, 0, 0.1, 120); cam.position.set(0, 0, -50); cam.lookAt(0, 0, 0); cam.updateMatrixWorld(true);
  const rt = newRT(E, pw, ph); bakeInto(E, rt, [{ sc, cam, x: 0, y: 0, w: pw, h: ph }], fogCol(E).multiplyScalar(K));
  const geo = new THREE.PlaneGeometry(w, h); geo.translate(0, h / 2, 0); geo.computeBoundingBox(); geo.computeBoundingSphere();
  return { name: M.name + '-lit', geo, mat: bbMat(E, rt.texture), size: new THREE.Vector3(w, h, w) };
}
// layer 3: the wallpaper. One picture = a patch of forest seen through a window PW x PH metres wide at its front row, from PD metres away and
// PCH metres up, looking level: a front row on the snow, then rows and rows on rising ground behind, each further one deeper in the fog
const PW = 26, PH = 17, PD = 44, PCH = 8.5, TW = 1024, TH = Math.round(TW * PH / PW / 4) * 4;
function forestPatch(E, M, seed, yaw) {
  const { THREE } = E, sc = litScene(E, yaw), fc = fogCol(E).multiplyScalar(K); sc.fog = new THREE.Fog(fc, PD + 6, PD + 175);
  let s = (seed * 7919 + 104729) % 2147483647; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const ph = rnd() * 6.3, gr = (x, z) => z <= 0 ? 0 : z * 0.105 + Math.min(1, z / 22) * (1.6 * Math.sin(x * 0.07 + ph) + 1.1 * Math.sin(x * 0.16 - z * 0.05 + ph * 2));
  const n = 0.5, cam = new THREE.PerspectiveCamera(); cam.position.set(0, PCH, -PD); cam.lookAt(0, PCH, 10); cam.updateMatrixWorld(true);
  cam.projectionMatrix.makePerspective(-PW / 2 * n / PD, PW / 2 * n / PD, (PH - 1 - PCH) * n / PD, (-1 - PCH) * n / PD, n, 600); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  // the hills: drawn into the depth only (they hide the feet of the rows behind them; the real snow shows through)
  const gg = new THREE.PlaneGeometry(420, 260, 70, 52); gg.rotateX(-Math.PI / 2); gg.translate(0, 0, 125); const gp = gg.attributes.position; for (let i = 0; i < gp.count; i++) gp.setY(i, gr(gp.getX(i), gp.getZ(i)) - 0.35);
  sc.add(new THREE.Mesh(gg, new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide })));
  // the trees: only ones that stand wholly inside the window (no tree cut at an edge), the front row dense, then deeper and deeper
  const asp = M.size.x / M.size.y, L = [], v = new THREE.Vector3(), inside = (x, y, z, h) => { const r = h * asp * 0.5;
    for (const [px, py] of [[x - r, y], [x + r, y], [x - r, y + h * 0.5], [x + r, y + h * 0.5], [x, y + h]]) { v.set(px, py, z).project(cam); if (Math.abs(v.x) > 0.965 || v.y > 0.975) return false; } return true; };
  for (const [z0, z1, want] of [[0, 9, 7], [9, 40, 26], [40, 95, 40], [95, 175, 46]]) { let got = 0;
    for (let k = 0; k < want * 12 && got < want; k++) { const z = z0 + rnd() * (z1 - z0), half = PW / 2 * (PD + z) / PD, x = (rnd() * 2 - 1) * half, h = (6.2 + rnd() * 4.6) * (z < 9 ? 1.08 : 1), y = gr(x, z) - 0.3;
      if (!inside(x, y, z, h)) continue; if (L.some((t) => Math.hypot(t[0] - x, t[2] - z) < 2.6)) continue; L.push([x, y, z, h, rnd() * 6.28]); got++; } }
  const im = new THREE.InstancedMesh(M.geo, M.mat, L.length), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), sv = new THREE.Vector3();
  L.forEach(([x, y, z, h, r], i) => im.setMatrixAt(i, m4.compose(p.set(x, y, z), q.setFromAxisAngle(Y, r), sv.setScalar(h / M.size.y)))); im.frustumCulled = false; sc.add(im);
  return { sc, cam };
}
// the panels down both sides of the course. o: { X(z), gY(x, z), z0, z1, skip(z), parent, layers }; the pictures: 2 per side, in one atlas
export function forestWall(E, M, o) {
  if (!M) return null; const { THREE } = E, A = 0.36, rt = newRT(E, TW * 2, TH * 2), jobs = [];
  for (let i = 0; i < 4; i++) { const side = i < 2 ? -1 : 1, P = forestPatch(E, M, 11 + i * 37 + (o.seed || 0), side * A); jobs.push({ ...P, x: (i % 2) * TW, y: (i >> 1) * TH, w: TW, h: TH }); }
  bakeInto(E, rt, jobs, fogCol(E).multiplyScalar(K));
  const mat = new THREE.MeshBasicMaterial({ map: rt.texture, alphaTest: 0.5, side: THREE.DoubleSide, color: new THREE.Color(1 / K, 1 / K, 1 / K) }), grp = new THREE.Group(), NS = 5, CELL = 64;
  const cells = new Map(), add = (key, pos, uv, idx) => { if (!cells.has(key)) cells.set(key, { pos: [], uv: [], idx: [] }); const C = cells.get(key), b = C.pos.length / 3; C.pos.push(...pos); C.uv.push(...uv); C.idx.push(...idx.map((k) => k + b)); };
  let n = 0;
  for (const [lat, step, sink] of o.layers || [[46, 9, 1.0], [74, 12, 1.4], [104, 15, 1.8]]) for (const sd of [-1, 1]) for (let z = o.z0 + (lat % 7); z < o.z1; z += step) {
    if (o.skip && o.skip(z)) continue; const hd = Math.atan(o.X(z + 0.5) - o.X(z - 0.5)), a = hd + sd * A, tx = Math.cos(a), tz = -Math.sin(a), j = (Math.sin(z * 12.9898 + lat) * 43758.5453) % 1, jj = Math.abs(j);
    const L = lat + jj * 6, cx = o.X(z) + sd * (L + PW / 2 * Math.abs(tx)), tile = (sd < 0 ? 0 : 2) + ((n++) % 2), u0 = (tile % 2) * 0.5, v0 = (tile >> 1) * 0.5;
    const pos = [], uv = [], idx = [];
    for (let k = 0; k <= NS; k++) { const sAl = -PW / 2 + PW * k / NS, px = cx + tx * sAl, pz = z + tz * sAl, yb = o.gY(px, pz) - sink, u = u0 + (0.5 - sAl / PW) * 0.5;
      pos.push(px, yb, pz, px, yb + PH, pz); uv.push(u, v0 + 0.002, u, v0 + 0.498); if (k) { const b = (k - 1) * 2; idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); } }
    add(`${sd},${Math.floor(z / CELL)}`, pos, uv, idx); }
  for (const [, C] of cells) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(C.pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(C.uv, 2)); g.setIndex(C.idx); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat); m.userData.noCast = true; m.castShadow = false; m.receiveShadow = false; grp.add(m); if (E.far) E.far(m); }
  (o.parent || E.scene).add(grp); return grp;
}
// layers 1+2 together: every tree of the side forest is a picture, except the N nearest ones in view, which are the model itself (chosen
// again every frame, so the trees round the camera are always real 3D and the triangles stay fixed: N x the model's)
const LODS = [];
export function lodTrees(E, M, IMP, items, { n3d = 16, parent } = {}) {
  const { THREE } = E; if (!M || !IMP || !items.length) return null;
  const im3 = new THREE.InstancedMesh(M.geo, M.mat, n3d), imB = new THREE.InstancedMesh(IMP.geo, IMP.mat, items.length);
  im3.frustumCulled = false; imB.frustumCulled = false; im3.receiveShadow = true; im3.castShadow = false; im3.userData.noCast = true; imB.userData.noCast = true; imB.castShadow = false;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), s = new THREE.Vector3();
  const T = items.map(([x, y, z, yaw, size]) => ({ m3: m4.compose(p.set(x, y, z), q.setFromAxisAngle(Y, yaw), s.setScalar(size / M.size.y)).clone(), mB: m4.compose(p.set(x, y, z), q.identity(), s.setScalar(size / IMP.size.y)).clone(),
    c: new THREE.Vector3(x, y + size * 0.5, z), r: size * 0.62, on: false, d: 0 }));
  const L = { im3, imB, T, n3d, key: '', fr: new THREE.Frustum(), pm: new THREE.Matrix4(), sph: new THREE.Sphere() };
  (parent || E.scene).add(im3, imB); LODS.push(L); lodPick(E, L, true); return L;
}
function lodPick(E, L, force) {
  const cam = E.camera, cp = cam.position; L.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); L.fr.setFromProjectionMatrix(L.pm);
  const C = []; for (let i = 0; i < L.T.length; i++) { const t = L.T[i]; t.d = t.c.distanceToSquared(cp); if (t.d < 160 * 160 && L.fr.intersectsSphere(L.sph.set(t.c, t.r * 1.15))) C.push(i); }
  C.sort((a, b) => L.T[a].d - L.T[b].d); const pick = C.slice(0, L.n3d), key = pick.join(','); if (!force && key === L.key) return; L.key = key;
  for (const t of L.T) t.on = false; pick.forEach((i, k) => { L.T[i].on = true; L.im3.setMatrixAt(k, L.T[i].m3); }); L.im3.count = pick.length; L.im3.instanceMatrix.needsUpdate = true;
  let k = 0; for (const t of L.T) if (!t.on) L.imB.setMatrixAt(k++, t.mB); L.imB.count = k; L.imB.instanceMatrix.needsUpdate = true;
}
export function lodTick(E) { for (let i = LODS.length - 1; i >= 0; i--) { const L = LODS[i]; if (!L.im3.parent) { LODS.splice(i, 1); continue; } lodPick(E, L); } }
