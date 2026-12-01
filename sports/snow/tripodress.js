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
export function tripoReset() { WIN.length = 0; }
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
  const c = E.camera.position;
  for (const W of WIN) { const near = c.z > W.z0 - W.ahead && c.z < W.z1 + W.back, on = W.far ? !near : near; if (W.o.visible !== on) W.o.visible = on; }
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
