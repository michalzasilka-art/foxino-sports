// hpworld.js: the new Halfpipe's world, "Sky Peaks" (2026-12-21, Michal: "completly redesign with blender MCP only the halfpipe game using same
// graphics and style of 3D models from the chatgpt maps Climb and jetskis"). The course is fixed: models/hp2/course.json (made by
// blender/hp2/course.cjs) says where everything is; halfpipe.js lays the run out by the same rules. This file builds what is round the ride:
//  · each world's course (models/hp2/bw1..bw4.glb: lane B's piste, island edges and jumps, packed by blender/hp2/pack.cjs) and its scenery
//    (models/hp2/w1..w4.glb: lanes C and D), each world hidden when the camera is far;
//  · until a world has its model: the grey stand-in (models/hp2/course-grey.glb: the piste and the island tops) on a faceted rock underside;
//  · the sky's far peaks and its 50 drifting clouds (models/hp2/sky.glb, lane D); until it loads, faceted clouds of our own in one instanced mesh.
// The sky, the sun and the fog are the engine's (look2 + the mood). Only ?sport=halfpipe without ?hp=old comes here.
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { LOW } from '/sports/perf.js?v=4';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
const V = 21;
// (Sky Peaks 2, 2026-12-22: COURSE v3 moved the jumps and slid worlds 2-4 downhill; only the world files the lanes have rebuilt for v3 load, the
// rest ride the grey stand-in (models/hp2/course-grey.glb v3) until their new file is in)
const READY = { bw: [1, 2, 3, 4], w: [1, 2, 3, 4], f: [1, 2], houses: true };   // (f: lane C's forests of worlds 1-2, their own files; houses: lane A's farmhouses, in world coordinates)
// (the lanes pack with gltfpack -cc (meshopt), or their own quantized writer with EXT_mesh_gpu_instancing; the engine's loader has no meshopt
// decoder, so the world files come through our own, as bmx.js and climb.js do)
let LD = null; const loadW = (u) => { if (!LD) { LD = new GLTFLoader(); LD.setMeshoptDecoder(MeshoptDecoder); } return LD.loadAsync(u); };   // (the models' cache version)
const ROCK = [0x535e73, 0x697284, 0x455069], SNOW = [0xf5fbff, 0xe6f0fa, 0xdbe7f5];
const hash = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); };

export function hpWorld(E, g, C) {   // C: the course (course.json) plus { SL }
  const { THREE } = E, W = { groups: [], clouds: null, t: 0, C, smoke: [], flames: [], floes: [], nodes: [] };
  const yP = (z) => -z * C.SL;
  const spans = (z0, z1) => { let L = [[z0, z1]]; for (const v of C.voids) L = L.flatMap(([p, q]) => v.z1 <= p || v.z0 >= q ? [[p, q]] : [[p, Math.min(q, v.z0)], [Math.max(p, v.z1), q]].filter(([u, w]) => w - u > 0.5)); return L; };
  const flatMat = (vc) => new THREE.MeshStandardMaterial({ vertexColors: vc, color: 0xffffff, roughness: 0.92, metalness: 0, flatShading: true });
  // one world: its group, the grey stand-in now, its own model when it loads
  for (const w of C.worlds) { const grp = new THREE.Group(); grp.name = 'HP2_World' + w.id; grp.userData.w = w; g.add(grp); W.groups.push(grp);
    const grey = new THREE.Group(); grey.name = 'grey'; grp.add(grey); grp.userData.grey = grey;
    for (const [a, b] of spans(w.z0, w.z1)) grey.add(underside(THREE, a, b, w.id === 3 ? 14.4 : 16, yP, flatMat(true))); }
  // the grey piste and tops (course-grey.glb); hidden in a world once its own model is there
  // (v183: 341 KB, so it is fetched only when a world's own model could not be loaded)
  const greyIn = () => loadW(`models/hp2/course-grey.glb?v=${V}`).then((gl) => { const pm = new THREE.MeshStandardMaterial({ color: 0xeef5fd, roughness: 0.85, flatShading: true }), tm = new THREE.MeshStandardMaterial({ color: 0xdbe7f5, roughness: 0.9, flatShading: true });
    for (const o of [...gl.scene.children]) { const m = /^(Piste|IslandTopMin)_W(\d)$/.exec(o.name); if (!m) continue; const grp = W.groups[+m[2] - 1]; if (!grp) continue; o.material = m[1] === 'Piste' ? pm : tm; o.receiveShadow = true; o.castShadow = false; grp.userData.grey.add(o); } })
    .catch((e) => console.warn('hp2 grey', e));
  // the lanes' models: each world, and the course pieces (B) in one file; missing files are fine (the grey stays)
  // (a world with its course hides its grey stand-in; C.onWorld(id) lets halfpipe.js hide its own code-built jumps, rails and pipe there)
  W.ready = Promise.all([1, 2, 3, 4].map((i) => !READY.bw.includes(i) ? false : loadW(`models/hp2/bw${i}.glb?v=${V}`).then((gl) => { const grp = W.groups[i - 1]; grp.userData.grey.visible = false; for (const o of grp.userData.greyTop || []) o.visible = false; grp.userData.course = true; gl.scene.name = 'course'; dress(gl.scene); clipPiste(gl.scene); grp.add(gl.scene); if (C.onWorld) C.onWorld(i, gl.scene); return true; }).catch(() => false)))
    .then((have) => { W.have = have; if (!have.every(Boolean)) greyIn(); for (const i of [1, 2, 3, 4].filter((i) => READY.w.includes(i))) jobs.push(loadW(`models/hp2/w${i}.glb?v=${V}`).then((gl) => { gl.scene.name = 'scenery'; dress(gl.scene); caveLight(gl.scene); gl.scene.traverse((o) => { if (/Flame/i.test(o.name) && !o.userData.fl) { o.userData.fl = 1; W.flames.push({ o, s0: o.scale.clone().multiplyScalar(1.4) });   /* (1.4x from its base, C's offer: it reads through the cave mouth in portrait from ~40 m) */ o.traverse((m) => { if (m.isMesh) { m.material = m.material.clone(); m.material.emissive = new THREE.Color(0xff7b12); m.material.emissiveIntensity = 1.6; m.castShadow = false; } }); } }); smokeIn(gl.scene); riverIn(gl.scene); W.groups[i - 1].add(gl.scene); if (C.onScenery) C.onScenery(i, gl.scene); }).catch(() => {})); return have.every(Boolean); });
  W.all = W.ready.then(() => Promise.all(jobs)).then(() => { W.allIn = true; });
  // (2026-12-21, lead: the island outlines, edges and undersides are the scenery lanes' (C in worlds 1-2, D in 3-4); from lane B only the ride
  // surface, the features, the pipe and the gates) B's piste node still holds its snow tops out to |x| 17, its lip, skirt and keel: its material
  // keeps only |x| <= 9.3 and down to 0.4 m under the snow, a clean cut where C's and D's snow starts (|x| 8.7, tucked under it)
  function clipPiste(root) { const n = new THREE.Vector3(0, 1, C.SL), L = n.length(); n.divideScalar(L);
    W.clip = W.clip || [new THREE.Plane(new THREE.Vector3(-1, 0, 0), 9.3), new THREE.Plane(new THREE.Vector3(1, 0, 0), 9.3), new THREE.Plane(n, 0.4 / L)];
    root.traverse((o) => { if (!o.isMesh) return; let p = o, pis = false; for (; p; p = p.parent) if (/Piste/i.test(p.name || '')) { pis = true; break; } if (!pis) return;
      o.material = o.material.clone(); o.material.clippingPlanes = W.clip; E.renderer.localClippingEnabled = true; }); }
  // (2026-12-22: each node of a world is drawn only while it is near: from the pipe the camera looks down at world 4, whose fox falls and stands lie 250 m on)
  function track(root) { root.updateMatrixWorld(true); const bb = new THREE.Box3(), tmp = new THREE.Box3();
    for (const n of root.children) { bb.makeEmpty(); n.traverse((o) => { if (!o.isMesh) return; if (o.isInstancedMesh) { o.computeBoundingBox(); tmp.copy(o.boundingBox).applyMatrix4(o.matrixWorld); } else { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); tmp.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); } bb.union(tmp); }); if (!bb.isEmpty()) W.nodes.push({ n, z0: bb.min.z, z1: bb.max.z }); } }
  // (2026-12-22, lead: "inside the cave it is nearly black ... lift C's rock to clear slate blue, let the warm glow reach across the floor and both walls")
  // baked into the vertex colours once at load: no light, nothing per frame. Dark rock lifted toward slate; a warm falloff round the campfire.
  function caveLight(root) { const CV = C.sections.find((s) => s.id === 'cave'); let fire = null; root.traverse((o) => { if (/FireLight/.test(o.name)) fire = o.getWorldPosition(new THREE.Vector3()); }); if (!fire) return; W.fire = fire; root.updateMatrixWorld(true);
    const v = new THREE.Vector3(), R = 11;
    root.traverse((o) => { if (!o.isMesh || o.userData.lit) return; let n = o; while (n && !/^W2_(Cave|Canyon|Ground)/.test(n.name)) n = n.parent; if (!n) return; const a = o.geometry.attributes.color, P = o.geometry.attributes.position; if (!a) return; o.userData.lit = 1;
      for (let i = 0; i < a.count; i++) { let r = a.getX(i), g = a.getY(i), b = a.getZ(i); v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld);
        const inCave = v.z > CV.a - 7.2 && v.z < CV.b + 6.8 && Math.abs(v.x) < 26; if (inCave && r + g + b < 0.9) { r = r * 1.7 + 0.035; g = g * 1.7 + 0.06; b = b * 1.6 + 0.13; }
        const d = Math.hypot(v.x - fire.x, (v.y - fire.y) * 0.7, v.z - fire.z), w = Math.max(0, 1 - d / R) ** 1.6; if (w > 0) { r = r * (1 + 0.5 * w) + 0.3 * w; g = g * (1 + 0.08 * w) + 0.12 * w; b = b * (1 - 0.3 * w) + 0.02 * w; }
        a.setXYZ(i, Math.min(1, r), Math.min(1, g), Math.min(1, b)); }
      a.needsUpdate = true; }); }
  // (2026-12-22: a lane's props come as one mesh per world (World 1's 15.7k triangles), drawn whole whenever any of it is in view; cut into
  // 30 m slices along the run once at load, so the camera's own culling leaves out what is behind it and far to the sides)
  function slice(root) { root.updateMatrixWorld(true); const big = []; root.traverse((o) => { if (o.isMesh && !o.isInstancedMesh && !o.isSkinnedMesh && o.geometry.index && o.geometry.index.count > 7500) big.push(o); });
    const v = new THREE.Vector3();
    for (const o of big) { const G = o.geometry, I = G.index.array, P = G.attributes.position, bins = new Map();
      for (let i = 0; i < I.length; i += 3) { let z = 0; for (let k = 0; k < 3; k++) z += v.fromBufferAttribute(P, I[i + k]).applyMatrix4(o.matrixWorld).z; const b = Math.floor(z / 3 / 30); let L = bins.get(b); if (!L) bins.set(b, (L = [])); L.push(I[i], I[i + 1], I[i + 2]); }
      if (bins.size < 2) continue;
      for (const L of bins.values()) { const map = new Map(), idx = new Uint32Array(L.length); let n = 0; for (let i = 0; i < L.length; i++) { let m = map.get(L[i]); if (m === undefined) { m = n++; map.set(L[i], m); } idx[i] = m; }
        const g = new THREE.BufferGeometry(); for (const [nm, A] of Object.entries(G.attributes)) { const s = A.itemSize, B = new THREE.BufferAttribute(new A.array.constructor(n * s), s, A.normalized), GET = ['getX', 'getY', 'getZ', 'getW'], SET = ['setX', 'setY', 'setZ', 'setW'];   /* (through the accessors: the packed files interleave their attributes) */
          for (const [src, dst] of map) for (let c = 0; c < s; c++) B[SET[c]](dst, A[GET[c]](src)); g.setAttribute(nm, B); }
        g.setIndex(new THREE.BufferAttribute(n > 65535 ? idx : new Uint16Array(idx), 1)); g.computeBoundingSphere(); g.computeBoundingBox();
        const m = new THREE.Mesh(g, o.material); m.position.copy(o.position); m.quaternion.copy(o.quaternion); m.scale.copy(o.scale); m.castShadow = o.castShadow; m.receiveShadow = o.receiveShadow; m.name = o.name; m.renderOrder = o.renderOrder; o.parent.add(m); }
      o.parent.remove(o); G.dispose(); } }
  // (puffs rising from the campfire and the farmhouses' chimneys: each puff on its own clock)
  function smokeIn(root) { root.traverse((o) => { if (!/Smoke$/i.test(o.name) || !o.children.length) return; const L = []; for (const c of o.children) { let m = null; c.traverse((q) => { if (!m && q.isMesh) m = q; }); if (m) L.push([c, m]); }
    L.forEach(([p, m], k) => { m.material = m.material.clone(); m.material.transparent = true; m.castShadow = false; p.material = m.material; W.smoke.push({ p, x0: p.position.x, y0: p.position.y, s0: p.scale.clone(), k: k / L.length }); }); }); }
  // (lane C's river: the floes bob on the water and turn a little)
  function riverIn(root) { root.traverse((o) => { if (/^W1_River_Floe/i.test(o.name) && !(o.parent && /^W1_River_Floe/i.test(o.parent.name))) W.floes.push({ o, y0: o.position.y, r0: o.rotation.y, k: W.floes.length * 1.7 }); }); }
  // lane A's farmhouses: one file in world coordinates, drawn with world 2 (they stand at its end)
  const jobs = [];   // (every scenery file: W.all = all of them in or failed; the class board places its cameras then)
  if (READY.houses && C.houses) jobs.push(loadW(`models/hp2/houses.glb?v=${V}`).then((gl) => { gl.scene.name = 'houses'; dress(gl.scene); smokeIn(gl.scene); g.add(gl.scene); if (C.onScenery) C.onScenery(0, gl.scene); }).catch((e) => console.warn('hp2 houses', e)));
  for (const i of READY.f) jobs.push(loadW(`models/hp2/f${i}.glb?v=${V}`).then((gl) => { gl.scene.name = 'forest'; dress(gl.scene); W.groups[i - 1].add(gl.scene); }).catch((e) => console.warn('hp2 forest', e)));
  // (Low graphics: the middle rows of the forest stay away and the near rows are thinned; the far rows and the fog still close the view)
  function thin(root) { if (!LOW) return; root.traverse((o) => { const n = (o.name || '') + ' ' + ((o.parent && o.parent.name) || ''); if (!/Forest/i.test(n)) return; if (/_Mid_/i.test(n)) { if (o.isMesh) o.visible = false; } else if (/_Near_/i.test(n) && o.isInstancedMesh) o.count = Math.ceil(o.count * 0.6); }); }
  function dress(root) { slice(root); thin(root); track(root); root.traverse((o) => { if (!o.isMesh) return; o.receiveShadow = true; const nm = (o.name || '') + ' ' + ((o.parent && o.parent.name) || ''); o.castShadow = !/(Island|Under|Cloud|Far|Peak|Piste|Ground|Smoke)/i.test(nm); if (o.material && /Ice/i.test(o.material.name)) { o.material.roughness = 0.25; o.material.metalness = 0.05; o.material.envMapIntensity = 1.2; } if (o.material && /Glow|Fire|Flame/i.test(o.material.name)) o.castShadow = false;
    let up = ''; for (let p = o; p && p !== root.parent; p = p.parent) up += ' ' + (p.name || ''); if (/(Island|Under|Cloud|Far|Peak|Piste|Ground|Smoke|SnowBank|Forest_Mid|Boulder|Tuft|Water|Fall|GrassShelf|Halfpipe)/i.test(up)) o.castShadow = false; if (!o.castShadow) o.userData.noCast = true; }); }   // (2026-12-22: look.js turns every mesh's shadow back on unless it says noCast: the ground, the far trees and the sky drew twice, ~15k)
  W.clouds = makeClouds(THREE, C, yP); g.add(W.clouds);
  W.drift = [];   // (C's campfire: it glows and flickers; no point light: a new light mid-run recompiles every material)
  loadW(`models/hp2/sky.glb?v=${V}`).then((gl) => { const root = gl.scene; root.name = 'HP2_Sky';
    root.traverse((o) => { o.frustumCulled = o.isMesh ? true : o.frustumCulled; if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; o.userData.noCast = true; } });
    for (const o of root.children) { if (/^Cloud_/.test(o.name)) W.drift.push({ o, x0: o.position.x, v: 0.5 + hash(W.drift.length, 7) * 0.9 }); }
    const peaks = root.getObjectByName('Sky_Peaks'); if (peaks) peaks.traverse((o) => { if (!o.isMesh) return;   // (far away in the haze: a third of the way to the horizon's blue, no scene fog)
      const hor = new THREE.Color(0x98ddff); o.geometry = o.geometry.clone(); const cc = o.geometry.getAttribute('color');
      if (cc) { const a = new THREE.Color(); for (let i = 0; i < cc.count; i++) { a.setRGB(cc.getX(i), cc.getY(i), cc.getZ(i)).lerp(hor, 0.38); cc.setXYZ(i, a.r, a.g, a.b); } cc.needsUpdate = true; }
      o.material = o.material.clone(); o.material.fog = false; });
    g.add(root); W.sky = root; W.clouds.visible = false; }).catch(() => {});
  W.showAll = () => { for (const q of W.groups) q.visible = true; for (const k of W.nodes) k.n.visible = true; };   // (the class board's clear-view check; the next update hides what is far again)
  W.update = (rdt) => {
    const cz = E.camera.position.z, dd = E.drawDist;
    for (const grp of W.groups) { const w = grp.userData.w; grp.visible = w.z1 > cz - 40 && w.z0 < cz + dd; }
    for (const k of W.nodes) k.n.visible = k.z1 > cz - 40 && k.z0 < cz + dd;
    for (const d of W.drift) d.o.position.x = d.x0 + ((d.v * W.t + 60) % 120) - 60;   // (each cloud drifts across its own 120 m and starts again)
    for (const s of W.smoke) { const k = ((W.t * 0.25 + s.k) % 1); s.p.position.y = s.y0 + k * 2.2; s.p.position.x = s.x0 - k * 0.9;   /* (Blender A: away from the strip he rides) */ s.p.scale.copy(s.s0).multiplyScalar(0.7 + k * 0.9); s.p.material.opacity = Math.min(1, k * 5) * (1 - k); }
    for (const f of W.floes) { f.o.position.y = f.y0 + 0.06 * Math.sin(W.t * 1.1 + f.k); f.o.rotation.y = f.r0 + 0.08 * Math.sin(W.t * 0.35 + f.k); f.o.rotation.z = 0.025 * Math.sin(W.t * 0.9 + f.k * 2); }
    for (const fl of W.flames) { const k = 1 + 0.08 * Math.sin(W.t * 13) + 0.05 * Math.sin(W.t * 21 + 1.3); fl.o.scale.set(fl.s0.x * (2 - k), fl.s0.y * k * k, fl.s0.z * (2 - k)); }
    W.t += rdt; const cl = W.clouds; if (cl) { const U = cl.userData; for (let i = 0; i < U.n; i++) { const p = U.p[i]; let x = p.x + U.v[i] * W.t; x = ((x + 160) % 320 + 320) % 320 - 160; U.m.compose(U.v3.set(x, p.y, p.z), U.q[i], U.s[i]); cl.setMatrixAt(i, U.m); } cl.instanceMatrix.needsUpdate = true; }
  };
  return W;
}

// a faceted rock underside under one island span: a ring at the top edge (snow lip), narrowing down in two rock rings to a point
function underside(THREE, z0, z1, hw, yP, mat) {
  const pos = [], col = [], N = 18, L = z1 - z0, cz = (z0 + z1) / 2;
  const ring = (k, rx, rz, dy) => { const P = []; for (let i = 0; i < N; i++) { const a = (i / N) * Math.PI * 2, j = 1 + 0.12 * (hash(i + k * 7, z0) - 0.5); const x = Math.cos(a) * rx * j, z = cz + Math.sin(a) * rz * j; P.push([x, yP(Math.max(z0, Math.min(z1, z))) - dy - 2.2 * hash(i, k + z0), z]); } return P; };
  const rx = hw + 2, rz = L / 2 + 2, R0 = ring(0, rx, rz, 0.15), R1 = ring(1, rx * 0.86, rz * 0.9, 4 + L * 0.03), R2 = ring(2, rx * 0.55, rz * 0.62, 10 + L * 0.07), tip = [0, yP(cz) - 18 - L * 0.12, cz];
  const tri = (a, b, c, k) => { pos.push(...a, ...b, ...c); const cc = new THREE.Color(k); for (let i = 0; i < 3; i++) col.push(cc.r, cc.g, cc.b); };
  const band = (A, B, cols, f) => { for (let i = 0; i < N; i++) { const j = (i + 1) % N; tri(A[i], B[i], B[j], cols[(i + f) % cols.length]); tri(A[i], B[j], A[j], cols[(i + f + 1) % cols.length]); } };
  band(R0, R1, [SNOW[1], ROCK[1], SNOW[2]], 0); band(R1, R2, ROCK, 1); for (let i = 0; i < N; i++) tri(R2[i], tip, R2[(i + 1) % N], ROCK[(i + 2) % 3]);
  const gm = new THREE.BufferGeometry(); gm.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); gm.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); gm.computeVertexNormals();
  const m = new THREE.Mesh(gm, mat); m.name = 'Under'; m.receiveShadow = false; m.castShadow = false; return m;
}

// the cloud sea and drifting clouds: puffs of a 20-face icosahedron, flat white, each cloud 3-6 puffs; one instanced mesh
function makeClouds(THREE, C, yP) {
  const geo = new THREE.IcosahedronGeometry(1, 0), mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, flatShading: true, emissive: 0xdfefff, emissiveIntensity: 0.25 });
  const P = []; let k = 0; const zA = -60, zB = C.end + 80;
  for (let z = zA; z < zB; z += 34) for (const sd of [-1, 1]) for (let r = 0; r < 2; r++) { k++; const x = sd * (28 + r * 34 + hash(k, 1) * 22), y = yP(z) - 24 - r * 10 - hash(k, 2) * 12, n = 3 + Math.floor(hash(k, 3) * 4), s = 3.5 + hash(k, 4) * 3.5;
    for (let i = 0; i < n; i++) P.push([x + (i - n / 2) * s * 0.9, y + hash(k, i + 5) * s * 0.5, z + (hash(k, i + 9) - 0.5) * s * 1.4, s * (0.7 + hash(k, i + 13) * 0.5)]); }
  for (const v of C.voids) if (v.kind !== 'river') for (let z = v.z0 - 2; z < v.z1 + 2; z += 4) for (let x = -14; x <= 14; x += 6) { k++; const s = 3 + hash(k, 1) * 2.5; P.push([x + hash(k, 2) * 3, yP(z) - 9 - hash(k, 3) * 5, z, s]); }   // (the clouds seen through each gap)
  const im = new THREE.InstancedMesh(geo, mat, P.length), U = im.userData = { n: P.length, p: [], v: [], q: [], s: [], m: new THREE.Matrix4(), v3: new THREE.Vector3() };
  P.forEach(([x, y, z, s], i) => { U.p.push({ x, y, z }); U.v.push(0.6 + hash(i, 21) * 0.8); U.q.push(new THREE.Quaternion().setFromEuler(new THREE.Euler(hash(i, 22) * 3, hash(i, 23) * 3, 0))); U.s.push(new THREE.Vector3(s * 1.5, s * 0.75, s)); U.m.compose(U.v3.set(x, y, z), U.q[i], U.s[i]); im.setMatrixAt(i, U.m); });
  im.frustumCulled = false; im.castShadow = false; im.receiveShadow = false; im.name = 'Clouds'; return im;
}
