// Foxino Tennis, the class board (/sports/tennis/board.html, in the teacher's page frame). 2026-12-07, Michal: "16 players … screen divided
// into 4 … vertical lanes, and each lane will have 2v2 game … winner team … get equal points to the overall score of the … Olympics."
// The decisions are in Main Session/CLASS-GAMES-SPEC.md. In short:
//  · courts = ceil(students / 4), at most 4, side by side in ONE scene; each court is drawn in its own vertical lane (a scissor viewport)
//  · doubles: team a (purple) near the lane's camera, team b (orange) far; robots (Rob) fill the empty places; over 16 students sit out
//  · this page is the referee for every court: who hits, the answer times, robots, points; first team to 7; the teacher's End early
//    picks each open court's winner with a small algorithm (points, right answers, speed, teamwork)
//  · the phones get the words only when the ball comes to THEM; the partner's phone says "your partner is hitting"
// Light on purpose (the whiteboard may be a weak PC): one renderer, no shadow pass (a soft blob under each player), the far team in
// light bodies, an instanced crowd. One court page each would be about 256k triangles.
// Host messages in: players, gone, back, seed, packs, go, end, again, up {id, m}. Out: ready, models, fakes, to, toAll, done.
// Phone messages (m.t): in hello, ans {id, k, ok, ms}; out tmatch, task, thit, tpoint, tend, tbench.
// Test: board.html?fake=10 plays ten pretend students by itself (with no parent page it starts on its own).
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadFoxino } from '/penalty/foxino-glb.js?v=3';
import { POSES } from '/penalty/foxino.js';
import { makeRob, RPOSES } from '/penalty/rob.js';
import { paintedSky } from '../look.js?v=5';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { stringLights } from '../xmas.js?v=5';

const $ = (id) => document.getElementById(id);
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
const smooth = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const rand = (a, b) => a + Math.random() * (b - a);
const now = () => performance.now();
const Q = new URLSearchParams(location.search), FAKE = Math.min(20, +(Q.get('fake') || 0)), ALONE = window.parent === window;
const post = (m) => { if (!ALONE) window.parent.postMessage(m, '*'); };
const HALF_L = 11.885, HALF_W = 5.485, CS = 22;   // (court half length and doubles half width, metres; CS: one court to the next)
const PS = 1.35, FIRST = Math.max(1, Math.min(7, +(Q.get('first') || 7))), MAXC = 4, KITS = { a: '#8f52d9', b: '#ff7d22' }, TEAMC = { a: '#a46bff', b: '#ff8a3a' };   // (?first=N: a shorter match, for tests)
const side = (w) => (w === 'a' ? 1 : -1), other = (w) => (w === 'a' ? 'b' : 'a');

// ---------- renderer, scene, light ----------
const renderer = new THREE.WebGLRenderer({ canvas: $('gl'), antialias: true, powerPreference: 'high-performance' });
let pr = Math.min(window.devicePixelRatio || 1, 1.25); renderer.setPixelRatio(pr);
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.98;
renderer.shadowMap.enabled = false; renderer.setScissorTest(true); renderer.autoClear = true;
const scene = new THREE.Scene(); scene.fog = new THREE.Fog(0xf2c49c, 70, 230);
paintedSky(scene, '/sports/snow/sky/alpine-gold.webp?v=2', { envRenderer: renderer, yaw: 0.35, onFog: () => scene.fog.color.set(0xf2c49c), gold: { tint: 1, sun: [-0.6, 0.14, -0.45] } });
{ const pm = new THREE.PMREMGenerator(renderer), es = new THREE.Scene(); es.add(new THREE.Mesh(new THREE.SphereGeometry(10, 16, 8), new THREE.MeshBasicMaterial({ color: 0xa8d8ea, side: THREE.BackSide }))); scene.environment = pm.fromScene(es, 0.02).texture; pm.dispose(); }
scene.add(new THREE.HemisphereLight(0x9aa6ff, 0x9a8090, 1.0));
const sun = new THREE.DirectionalLight(0xffb874, 2.4); sun.position.set(-14, 22, 20); scene.add(sun);   // (behind the lane cameras: the near team's backs and the far team's fronts both in the light; from the far side Foxino's fur went pink)
const fill = new THREE.DirectionalLight(0xfff0e0, 0.7); fill.position.set(10, 12, -18); scene.add(fill);

// ---------- the shared look: snow, the court (the solo game's court picture, tennis.js courtTexture), net, ball, blob ----------
function canvasTex(w, h, draw, srgb = true) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; }
const courtTex = canvasTex(512, 1024, (g, W, H) => {
  const sx = W / 20, sz = H / 38; g.fillStyle = '#e8eefa'; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${Math.random() < .5 ? '170,185,225' : '255,255,255'},${Math.random() * 0.25})`; g.beginPath(); g.arc(Math.random() * W, Math.random() * H, 1 + Math.random() * 4, 0, 6.3); g.fill(); }
  g.fillStyle = '#2f6fc4'; g.fillRect(W / 2 - 8.5 * sx, H / 2 - 17 * sz, 17 * sx, 34 * sz);
  g.strokeStyle = '#ffffff'; g.lineWidth = 0.08 * sx; const X = (x) => W / 2 + x * sx, Z = (z) => H / 2 + z * sz, line = (x0, z0, x1, z1) => { g.beginPath(); g.moveTo(X(x0), Z(z0)); g.lineTo(X(x1), Z(z1)); g.stroke(); };
  g.strokeRect(X(-HALF_W), Z(-HALF_L), 2 * HALF_W * sx, 2 * HALF_L * sz); line(-4.115, -HALF_L, -4.115, HALF_L); line(4.115, -HALF_L, 4.115, HALF_L);
  line(-4.115, -6.4, 4.115, -6.4); line(-4.115, 6.4, 4.115, 6.4); line(0, -6.4, 0, 6.4);
});
courtTex.anisotropy = 8;
const snowTex = canvasTex(64, 64, (g) => { g.fillStyle = '#eef2fb'; g.fillRect(0, 0, 64, 64); for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(${Math.random() < 0.6 ? '160,175,220' : '255,255,255'},${Math.random() * 0.16})`; g.fillRect(Math.random() * 64, Math.random() * 64, 2, 2); } });
snowTex.wrapS = snowTex.wrapT = THREE.RepeatWrapping; snowTex.repeat.set(40, 40);
const netTex = canvasTex(256, 32, (g) => { g.strokeStyle = 'rgba(20,20,30,0.85)'; g.lineWidth = 1.4; for (let x = 0; x <= 256; x += 6) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 32); g.stroke(); } for (let y = 0; y <= 32; y += 6) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); } }, false);
netTex.wrapS = THREE.RepeatWrapping; netTex.repeat.set(3, 1);
const blobTex = canvasTex(64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(20,20,50,0.55)'); gr.addColorStop(1, 'rgba(20,20,50,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); }, false);
const ballTex = canvasTex(64, 32, (g) => { g.fillStyle = '#d9f23c'; g.fillRect(0, 0, 64, 32); g.strokeStyle = '#fff'; g.lineWidth = 3; g.beginPath(); for (let x = 0; x <= 64; x++) { const y = 16 + Math.sin(x / 64 * Math.PI * 4) * 7; x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); });
const M = {
  court: new THREE.MeshStandardMaterial({ map: courtTex, roughness: 0.6, envMapIntensity: 0.6 }),
  snow: new THREE.MeshStandardMaterial({ map: snowTex, roughness: 1 }),
  net: new THREE.MeshStandardMaterial({ map: netTex, transparent: true, alphaTest: 0.2, side: THREE.DoubleSide, roughness: 0.8 }),
  white: new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6 }), post: new THREE.MeshStandardMaterial({ color: 0x1f2a44, roughness: 0.5, metalness: 0.4 }),
  board: new THREE.MeshStandardMaterial({ color: 0xb3202e, roughness: 0.6 }), fence: new THREE.MeshStandardMaterial({ color: 0x2e5a3c, roughness: 0.9, transparent: true, opacity: 0.55 }),
  stand: new THREE.MeshStandardMaterial({ color: 0xe9e4f5, roughness: 0.8 }), stand2: new THREE.MeshStandardMaterial({ color: 0x8f52d9, roughness: 0.7 }),
  blob: new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false }),
  ball: new THREE.MeshStandardMaterial({ map: ballTex, roughness: 0.6, emissive: 0x6a8a00, emissiveIntensity: 0.45 }),
};
const G = { net: (() => { const g = new THREE.PlaneGeometry(12.8, 0.92, 16, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), sag = 0.08 * (1 - (x / 6.4) ** 2); p.setY(i, y + 0.46 - (y > 0 ? sag * 0.6 : 0)); } return g; })(),
  blob: new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), ball: new THREE.SphereGeometry(0.15, 12, 8), fan: new THREE.BoxGeometry(0.38, 0.52, 0.3), head: new THREE.IcosahedronGeometry(0.18, 0) };
M.fan = new THREE.MeshStandardMaterial({ roughness: 0.8 }); M.head = new THREE.MeshStandardMaterial({ roughness: 0.7 });
// ---------- the court's surroundings (2026-12-07): sponsor boards, a roofed stand with flags and lights, Santa hats in the crowd, snowy firs ----------
const banTex = (reps) => { const t = canvasTex(1024, 64, (g, W, H) => { g.fillStyle = '#c8202f'; g.fillRect(0, 0, W, H); g.fillStyle = '#ffffff'; g.font = "400 40px 'Lilita One', sans-serif"; g.textBaseline = 'middle'; g.textAlign = 'center';
  const words = ['FOXINO SPORTS', '★', 'CLASS OLYMPICS', '★']; for (let i = 0; i < 4; i++) { g.fillStyle = i % 2 ? '#ffd23a' : '#ffffff'; g.fillText(words[i], W * (i + 0.5) / 4 + (i % 2 ? 0 : 0), H / 2 + 2); } }); t.wrapS = THREE.RepeatWrapping; t.repeat.set(reps, 1); t.anisotropy = 4; return t; };
M.banEnd = new THREE.MeshStandardMaterial({ map: banTex(1.4), roughness: 0.6 }); M.banSide = new THREE.MeshStandardMaterial({ map: banTex(2.6), roughness: 0.6 });
M.roof = new THREE.MeshStandardMaterial({ color: 0x6a34c4, roughness: 0.6 }); M.pole = new THREE.MeshStandardMaterial({ color: 0x3a3f55, roughness: 0.5, metalness: 0.4 }); M.hat = new THREE.MeshStandardMaterial({ color: 0xd42a35, roughness: 0.7 });
M.flag = new THREE.MeshStandardMaterial({ roughness: 0.7, side: THREE.DoubleSide }); const FLAGT = { value: 0 };
M.flag.onBeforeCompile = (sh) => { sh.uniforms.uT = FLAGT; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  float ph = instanceMatrix[3].x * 1.7 + instanceMatrix[3].z;\n  transformed.z += sin(position.x * 5.0 - uT * 6.0 + ph) * 0.1 * position.x;'); };
G.endBoard = new THREE.BoxGeometry(20, 0.9, 0.12); G.endBan = new THREE.PlaneGeometry(20, 0.78); G.sideBoard = new THREE.BoxGeometry(0.12, 0.9, 38); G.sideBan = new THREE.PlaneGeometry(38, 0.78);
G.flag = new THREE.PlaneGeometry(1.1, 0.65, 8, 2).translate(0.55, 0, 0); G.hat = new THREE.ConeGeometry(0.15, 0.32, 6).translate(0, 0.16, 0); G.post = new THREE.CylinderGeometry(0.09, 0.11, 1, 8).translate(0, 0.5, 0);
const fasciaTex = (k) => canvasTex(1024, 96, (g, W, H) => { g.fillStyle = '#5a2bb0'; g.fillRect(0, 0, W, H); g.fillStyle = '#ffffff'; g.fillRect(0, H - 8, W, 8); g.font = "400 58px 'Lilita One', sans-serif"; g.textBaseline = 'middle'; g.textAlign = 'center'; g.fillStyle = '#ffd23a'; g.fillText(`COURT ${k + 1}`, W * 0.5, H / 2); g.fillStyle = '#ffffff'; g.font = "400 40px 'Lilita One', sans-serif"; g.fillText('🎾', W * 0.32, H / 2 + 2); g.fillText('🎾', W * 0.68, H / 2 + 2); });
// the snowy firs of the snow sports' props (240 triangles each), loaded once; every court plants its own when they are in
const FIRS = { protos: null, wait: [] };
(async () => { try { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const sp = await L.loadAsync('/sports/snow/models/snow-props.glb?v=1');
  FIRS.protos = ['Pine1', 'Pine2', 'Pine3'].map((n) => sp.scene.getObjectByName(n)).filter(Boolean).map((root) => { const r = root.clone(true); r.position.set(0, 0, 0); r.rotation.set(0, 0, 0); r.scale.set(1, 1, 1); r.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(r), h = box.max.y - box.min.y || 1, norm = new THREE.Matrix4().makeTranslation(0, -box.min.y / h, 0).multiply(new THREE.Matrix4().makeScale(1 / h, 1 / h, 1 / h)), parts = [];
    r.traverse((o) => { if (o.isMesh) { if (o.material.map) o.material.map.colorSpace = THREE.SRGBColorSpace; parts.push({ g: o.geometry, m: o.material, base: norm.clone().multiply(o.matrixWorld) }); } }); return parts; });
  for (const g of FIRS.wait.splice(0)) plantFirs(g); } catch (err) { console.warn('[tncast] firs', err); } })();
function plantFirs(g) {
  if (!FIRS.protos || !FIRS.protos.length) { FIRS.wait.push(g); return; }
  const places = FIRS.protos.map(() => []), put = (x, z, h) => places[Math.floor(Math.random() * places.length)].push([x, z, h, Math.random() * 6.3]);
  for (let i = 0; i < 7; i++) put(-12 + i * 4 + rand(-0.8, 0.8), rand(-31.5, -34), rand(8, 10.5));   // (the row behind the stand's wall)
  for (let i = 0; i < 4; i++) put(-9 + i * 6 + rand(-1, 1), rand(-38, -42), rand(10, 12.5));
  for (const s of [-1, 1]) { put(s * rand(11.6, 12.6), rand(-19, -21), rand(5.5, 7)); put(s * rand(12.6, 13.6), rand(-12, -15), rand(4.5, 6)); }
  const q = new THREE.Quaternion(), e = new THREE.Euler(), m4 = new THREE.Matrix4(), v = new THREE.Vector3(), sc = new THREE.Vector3();
  FIRS.protos.forEach((parts, k) => { if (!places[k].length) return; for (const part of parts) { const im = new THREE.InstancedMesh(part.g, part.m, places[k].length);
    places[k].forEach(([x, z, h, r], i) => { q.setFromEuler(e.set(0, r, 0)); m4.compose(v.set(x, 0, z), q, sc.set(h, h, h)).multiply(part.base); im.setMatrixAt(i, m4); }); im.computeBoundingSphere(); g.add(im); } });
}
const world = new THREE.Group(); scene.add(world);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), M.snow); ground.rotation.x = -Math.PI / 2; ground.position.y = -0.02; world.add(ground);

// ---------- the courts: one group each, at x = cx ----------
const courts = [];   // the live courts (C objects below)
function courtGroup(cx, k = 0) {
  const g = new THREE.Group(); g.position.x = cx;
  const c = new THREE.Mesh(new THREE.PlaneGeometry(20, 38), M.court); c.rotation.x = -Math.PI / 2; g.add(c);
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.1, 8), M.post); p.position.set(s * 6.4, 0.55, 0); g.add(p); }
  g.add(new THREE.Mesh(G.net, M.net)); const tape = new THREE.Mesh(new THREE.BoxGeometry(12.8, 0.07, 0.03), M.white); tape.position.y = 0.93; g.add(tape);
  for (const s of [-1, 1]) { const b = new THREE.Mesh(G.endBoard, M.board); b.position.set(0, 0.45, s * 18.9); g.add(b);
    const sb = new THREE.Mesh(G.sideBoard, M.board); sb.position.set(s * 10.1, 0.45, 0); g.add(sb); const bn = new THREE.Mesh(G.sideBan, M.banSide); bn.position.set(s * 10.03, 0.45, 0); bn.rotation.y = -s * Math.PI / 2; g.add(bn); }
  { const fb = new THREE.Mesh(G.endBan, M.banEnd); fb.position.set(0, 0.45, -18.83); g.add(fb); }
  // the stand behind the far end and its fans (instanced: two draws for the whole crowd)
  const seats = [], w = CS - 0.6;
  for (let r = 0; r < 5; r++) { const st = new THREE.Mesh(new THREE.BoxGeometry(w, 0.6 + r * 0.7, 1.4), r % 2 ? M.stand2 : M.stand); st.position.set(0, (0.6 + r * 0.7) / 2, -(22.2 + r * 1.4)); g.add(st);
    for (let x = -w / 2 + 0.6; x <= w / 2 - 0.6; x += 0.95) if (Math.random() < 0.88) seats.push([x + rand(-0.12, 0.12), 0.6 + r * 0.7, -(22.2 + r * 1.4), Math.random() * 6]); }
  // a tall back wall behind the top row (a roof over the stand hid its back rows from the lane's high camera): COURT n on it, flags on its top, lights along it
  const wall = new THREE.Mesh(new THREE.BoxGeometry(w + 1, 6.4, 0.3), M.roof); wall.position.set(0, 3.2, -28.75); g.add(wall);
  const fas = new THREE.Mesh(new THREE.PlaneGeometry(w + 1, 1.6), new THREE.MeshBasicMaterial({ map: fasciaTex(k), toneMapped: false })); fas.position.set(0, 5.2, -28.58); g.add(fas);
  const m4 = new THREE.Matrix4();
  const fl = new THREE.InstancedMesh(G.flag, M.flag, 5), fp = new THREE.InstancedMesh(G.post, M.pole, 5), fc = ['#ffcd1c', '#ff5d8f', '#48d8ff', '#66e08a', '#ff7d22'];
  for (let i = 0; i < 5; i++) { const x = (i - 2) * (w / 5); m4.makeScale(0.4, 1.9, 0.4).setPosition(x, 6.4, -28.75); fp.setMatrixAt(i, m4); m4.makeTranslation(x, 7.95, -28.75); fl.setMatrixAt(i, m4); fl.setColorAt(i, new THREE.Color(fc[i])); }
  fp.computeBoundingSphere(); fl.computeBoundingSphere(); g.add(fp, fl);
  g.userData.lights = stringLights(g, [-1, -0.5, 0, 0.5, 1].map((t) => new THREE.Vector3(t * w / 2, 6.25, -28.5)), { sag: 0.3, per: 7 });
  plantFirs(g);
  const body = new THREE.InstancedMesh(G.fan, M.fan, seats.length), head = new THREE.InstancedMesh(G.head, M.head, seats.length), hat = new THREE.InstancedMesh(G.hat, M.hat, Math.ceil(seats.length / 3));
  const cols = ['#ff5d8f', '#ffb703', '#3ab0ff', '#2fbf6a', '#8f52d9', '#ff7d22', '#ffffff', '#e8403a'], skin = ['#f2c9a0', '#d9a074', '#9c6a44', '#ffd9b8'];
  seats.forEach((q, i) => { body.setColorAt(i, new THREE.Color(cols[i % cols.length])); head.setColorAt(i, new THREE.Color(skin[(i * 7) % skin.length])); });
  g.add(body, head, hat); g.userData.crowd = { seats, body, head, hat }; crowdPose(g.userData.crowd, 0);
  world.add(g); return g;
}
const CROWD = { cheer: 0 }, _m4 = new THREE.Matrix4();
function crowdPose(cr, t) {
  cr.seats.forEach(([x, y, z, ph], i) => { const j = CROWD.cheer > 0.05 ? Math.abs(Math.sin(t * 9 + ph)) * 0.25 * CROWD.cheer : Math.sin(t * 1.5 + ph) * 0.015; _m4.makeTranslation(x, y + 0.26 + j, z); cr.body.setMatrixAt(i, _m4); _m4.makeTranslation(x, y + 0.7 + j, z); cr.head.setMatrixAt(i, _m4); if (cr.hat && i % 3 === 0) { _m4.makeTranslation(x, y + 0.83 + j, z); cr.hat.setMatrixAt(i / 3, _m4); } });   // (a Santa hat on every third fan)
  cr.body.instanceMatrix.needsUpdate = cr.head.instanceMatrix.needsUpdate = true; if (cr.hat) cr.hat.instanceMatrix.needsUpdate = true;
}
function updateCrowd(t) { CROWD.cheer = Math.max(0, CROWD.cheer - 0.01); FLAGT.value = t; for (const C of courts) { crowdPose(C.g.userData.crowd, t); if (C.g.userData.lights) C.g.userData.lights.update(t); } }

// ---------- the players' bodies: Foxino for the students (team kits), Rob for the robots ----------
const FOX = { pool: [], loading: 0, kitDone: { a: null, b: null } };
async function newFox() {
  FOX.loading++;
  try { const f = await loadFoxino(); f.root.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.frustumCulled = false; } }); scene.add(f.root); f.root.visible = false;
    f.parts = []; f.root.traverse((o) => { if (o.isSkinnedMesh && o.geometry.index) { const lite = liteGeo(o.geometry, 0.24); f.parts.push({ o, full: o.geometry, lite }); } }); f.full = true; f.lod = (full) => { if (full === f.full) return; f.full = full; for (const p of f.parts) if (p.lite) p.o.geometry = full ? p.full : p.lite; };
    f.kitW = ''; FOX.pool.push(f); return f; }
  catch (e) { console.warn('[tncast] foxino', e); return null; } finally { FOX.loading--; reportModels(); }
}
// (the far team: a light body, the vertices of a grid cell merged into one; the same thinning as the Snowboard board's riders)
function liteGeo(g, ratio) {
  const P = g.attributes.position, src = g.index.array, want = Math.max(300, Math.floor(src.length / 3 * ratio));
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < P.count; i++) for (let a = 0; a < 3; a++) { const v = P.getComponent(i, a); lo[a] = Math.min(lo[a], v); hi[a] = Math.max(hi[a], v); }
  const ext = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]); let idx = null;
  for (let N = 40; N >= 6; N -= 2) { const cell = ext / N, rep = new Map(), map = new Uint32Array(P.count), seen = new Set(), out = [];
    for (let v = 0; v < P.count; v++) { const key = Math.floor((P.getX(v) - lo[0]) / cell) + Math.floor((P.getY(v) - lo[1]) / cell) * 64 + Math.floor((P.getZ(v) - lo[2]) / cell) * 4096; let c = rep.get(key); if (c === undefined) { c = v; rep.set(key, v); } map[v] = c; }
    for (let k = 0; k < src.length; k += 3) { const a = map[src[k]], b = map[src[k + 1]], c = map[src[k + 2]]; if (a === b || b === c || a === c) continue; const s3 = [a, b, c].sort((x, y) => x - y).join(','); if (seen.has(s3)) continue; seen.add(s3); out.push(a, b, c); }
    idx = out; if (out.length / 3 <= want) break; }
  const lg = new THREE.BufferGeometry(); for (const k of Object.keys(g.attributes)) lg.setAttribute(k, g.attributes[k]); lg.setIndex(idx); lg.boundingSphere = g.boundingSphere; lg.boundingBox = g.boundingBox; return lg;
}
const ROBS = [];
function newRob() { const r = makeRob(); r.root.traverse((o) => { if (o.isMesh) { o.castShadow = false; } }); scene.add(r.root); r.root.visible = false; ROBS.push(r); return r; }
function makeRacket(color) {
  const g = new THREE.Group(), hm = new THREE.MeshStandardMaterial({ color: 0x23233a, roughness: 0.5 }), fm = new THREE.MeshStandardMaterial({ color, roughness: 0.35, metalness: 0.2 });
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.02, 0.26, 6), hm); handle.position.y = 0.05; g.add(handle);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.02, 5, 16), fm); ring.scale.set(1, 1.25, 1); ring.position.y = 0.5; g.add(ring);
  const str = new THREE.Mesh(new THREE.CircleGeometry(0.15, 12), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, side: THREE.DoubleSide, depthWrite: false })); str.scale.set(1, 1.25, 1); str.position.y = 0.5; g.add(str);
  scene.add(g); return g;
}
// the swings (the solo game's: Foxino's forehand keys, Rob's arm aimed through four directions)
const FK = [
  { spine: [0.12, 0, 0], armR: [-0.15, 0, -0.22], elbowR: [-0.9, 0, 0], armL: [-0.15, 0, 0.22] },
  { spine: [0.15, 0.85, 0], armR: [0.55, 0, -1.25], elbowR: [-0.35, 0, 0], armL: [-0.9, 0, 0.55] },
  { spine: [0.08, -0.05, 0], armR: [-0.7, 0, -1.3], elbowR: [-0.15, 0, 0], armL: [-0.35, 0, 0.5] },
  { spine: [0.05, -0.85, 0], armR: [-1.7, 0, -0.45], elbowR: [-1.3, 0, 0], armL: [-0.2, 0, 0.35] },
];
function keyPose(K, u) { const seg = u < 0.38 ? [0, 1, u / 0.38] : u < 0.5 ? [1, 2, (u - 0.38) / 0.12] : [2, 3, (u - 0.5) / 0.4], A = K[seg[0]], B = K[seg[1]], f = smooth(seg[2]), out = {}; for (const j in A) out[j] = A[j].map((v, i) => lerp(v, B[j][i], f)); return out; }
const _dir = new THREE.Vector3(), _up = new THREE.Vector3(0, 1, 0), _qr = new THREE.Quaternion(), aimE = new THREE.Euler(), aimQ = new THREE.Quaternion(), DOWN = new THREE.Vector3(0, -1, 0);
const aim = (x, y, z) => { _dir.set(x, y, z).normalize(); aimQ.setFromUnitVectors(DOWN, _dir); aimE.setFromQuaternion(aimQ, 'ZXY'); return [aimE.x, aimE.y, aimE.z]; };
const RK = [[-0.75, -0.55, 0.45], [-0.75, -0.05, -0.65], [-0.8, 0.05, 0.6], [0.55, 0.12, 0.85]];
function robSwing(t, u) { const p = RPOSES.ready(t), seg = u < 0.38 ? [0, 1, u / 0.38] : u < 0.5 ? [1, 2, (u - 0.38) / 0.12] : [2, 3, (u - 0.5) / 0.4], f = smooth(seg[2]), A = RK[seg[0]], B = RK[seg[1]];
  p.armR = aim(lerp(A[0], B[0], f), lerp(A[1], B[1], f), lerp(A[2], B[2], f)); p.elbowR = [-0.25, 0, 0]; p.body = [0.12, seg[0] === 0 ? -0.5 * f : seg[0] === 1 ? lerp(-0.5, 0.1, f) : lerp(0.1, 0.6, f), 0]; return p; }
function robRun(t, amt) { const p = RPOSES.ready(t), s = Math.sin(t * 13); p.legL = [-0.5 * s * amt, 0, 0.18]; p.legR = [0.5 * s * amt, 0, -0.18]; p.body = [0.18, 0, 0.06 * s * amt]; return p; }

// ---------- one court: its four places, its ball, its points ----------
// place: { w, j, pid, name, robot, gone, ch, kind, x, z, tx, tz, swing, aim, mood, moodT, racket, blob, tag, st: {asked, right, ms} }
const home = (w, j) => ({ x: (j ? 1 : -1) * 2.6 * side(w), z: side(w) * (HALF_L + 0.6) });
function makeCourt(k, cx) {
  const C = { k, cx, g: courtGroup(cx, k), places: [], pts: [0, 0], serveN: 0, srvJ: { a: 0, b: 0 }, hitJ: { a: 0, b: 0 }, rally: 0, turn: null, done: false, win: null, early: false, id: 0,
    ball: new THREE.Mesh(G.ball, M.ball), bblob: new THREE.Mesh(G.blob, M.blob), B: { arcs: [], i: 0, u: 0, mode: 'hold', holder: null, to: null, pend: null, scale: 1, cb: null } };
  C.ball.position.set(cx, 0.1, 0); C.bblob.scale.setScalar(0.5); scene.add(C.ball, C.bblob);
  for (const w of ['a', 'b']) for (const j of [0, 1]) { const h = home(w, j), p = { w, j, pid: null, name: '', robot: true, gone: false, ch: null, kind: '', x: h.x, z: h.z, tx: h.x, tz: h.z, swing: -1, aim: 0, mood: '', moodT: 0, racket: makeRacket(w === 'a' ? 0x8f52d9 : 0xff7d22), blob: new THREE.Mesh(G.blob, M.blob), tag: null, st: { asked: 0, right: 0, ms: 0 } };
    p.blob.scale.setScalar(1.1); scene.add(p.blob); C.places.push(p); }
  return C;
}
const place = (C, w, j) => C.places[(w === 'a' ? 0 : 2) + j];
function dressPlace(C, p) {
  if (p.ch) { p.ch.used = false; if (p.ch.root) p.ch.root.visible = false; } p.ch = null;
  if (!p.robot) { const f = FOX.pool.find((x) => !x.used); if (f) { f.used = true; p.ch = f; p.kind = 'fox'; if (f.kitW !== p.w) { f.kitW = p.w; f.setKit({ shirt: '#ffffff', trim: KITS[p.w], shorts: KITS[p.w], socks: '#ffffff', boots: '#f4f4f4' }); } } }
  if (!p.ch) { const r = ROBS.find((x) => !x.used) || newRob(); r.used = true; p.ch = r; p.kind = 'rob'; }
  p.ch.root.visible = true; p.ch.root.scale.setScalar(PS); p.ch.root.rotation.y = p.w === 'a' ? Math.PI : 0; p.racket.scale.setScalar(PS); p.blob.scale.setScalar(1.1 * PS); if (p.kind === 'fox') p.ch.lod(p.w === 'a');
}
function releaseCourt(C) {
  for (const p of C.places) { if (p.ch) { p.ch.used = false; p.ch.root.visible = false; } scene.remove(p.racket, p.blob); if (p.tag) p.tag.remove(); }
  scene.remove(C.ball, C.bblob); world.remove(C.g); C.g.traverse((o) => { if (o.geometry && o.geometry !== G.net && o.geometry !== G.fan && o.geometry !== G.head) o.geometry.dispose(); }); if (C.ui) C.ui.root.remove();
}
// the ball: a flight is a list of arcs {a, b, h, d}; while a question is up it floats in slow motion so it reaches the racket as the time runs out
const arcPos = (A, u, out) => out.lerpVectors(A.a, A.b, u).setY(lerp(A.a.y, A.b.y, u) + 4 * A.h * u * (1 - u));
function netArc(a, b, d) { const un = Math.abs(a.z) / (Math.abs(a.z) + Math.abs(b.z)), yl = lerp(a.y, b.y, un); return { a, b, h: Math.max(1.0, (1.35 - yl) / (4 * un * (1 - un)) + 0.25), d }; }
// (positions inside a court are local: x round the court's middle; the ball and the bodies add C.cx)
function shotTo(C, fromP, toP, serve) {
  const B = C.B, s = side(fromP.w), hm = home(toP.w, toP.j);
  const tx = clamp(hm.x * 0.8 + rand(-1.2, 1.2), -HALF_W + 0.6, HALF_W - 0.6), bz = -s * (serve ? rand(3.8, 5.8) : rand(6.5, 9.8));
  const from = B.at || new THREE.Vector3(fromP.x + (fromP.w === 'a' ? 0.7 : -0.7), 1.0, fromP.z - s * 0.4), Bp = new THREE.Vector3(tx, 0.1, bz);
  const hx = clamp(tx * 1.15 + rand(-0.4, 0.4), -HALF_W - 0.3, HALF_W + 0.3), H = new THREE.Vector3(hx, 1.0, -s * (HALF_L - 0.3));
  toP.tx = hx + (toP.w === 'a' ? -0.75 : 0.75); toP.tz = -s * (HALF_L + 0.6);
  Object.assign(B, { arcs: [netArc(from, Bp, serve ? 0.75 : 1.0), { a: Bp, b: H, h: 0.8, d: 0.55 }], i: 0, u: 0, mode: 'fly', to: toP, pend: null, at: H });
}
// the hitter's answer reached the board: the ball goes on to the racket (or past it); then cb(true) when the next shot leaves, cb(false) when the ball is dead
function play(C, p, ok, k, serve, nextP, cb) {
  const B = C.B; B.cb = cb;
  if (serve) { B.mode = 'toss'; const at = new THREE.Vector3(p.x + (p.w === 'a' ? 0.4 : -0.4), 2.5, p.z - side(p.w) * 0.4), st = C.ball.position.clone().sub(new THREE.Vector3(C.cx, 0, 0));
    Object.assign(B, { arcs: [{ a: st, b: at, h: 0.5, d: 0.45 }], i: 0, u: 0, mode: 'fly', to: null, pend: null, at });
    setTimeout(() => { p.swing = 0.3; }, 250);
    setTimeout(() => { if (ok) { shotTo(C, p, nextP, true); cb(true); } else { const a = B.at.clone(); Object.assign(B, { arcs: [{ a, b: new THREE.Vector3(a.x + 0.15, 0.1, a.z - side(p.w) * 0.2), h: 0.05, d: 0.6 }], i: 0, u: 0, mode: 'fly', to: null, dead: true }); } }, 460);
    return; }
  B.pend = { p, ok, k, nextP };
}
function updateBall(C, dt) {
  const B = C.B, out = C.ball.position;
  if (B.mode === 'hold') { const p = B.holder; if (p) { const tb = (now() / 1000 * 1.6) % 1; out.set(C.cx + p.x + (p.w === 'a' ? -0.35 : 0.35), 0.1 + 4 * tb * (1 - tb), p.z - side(p.w) * 0.5); } }
  else if (B.mode === 'fly') {
    const A = B.arcs[B.i]; if (!A) { B.mode = 'dead'; return; }
    const T = C.turn, waiting = B.to && !B.pend && T && !T.done && T.p === B.to;
    let sc = 1; if (waiting) { let rb = A.d * (1 - B.u); for (let j = B.i + 1; j < B.arcs.length; j++) rb += B.arcs[j].d; sc = clamp(rb / Math.max(0.05, (T.end - now()) / 1000), 0.02, 1); }
    if (B.pend) sc = 1.25; B.scale = damp(B.scale, sc, waiting ? 5 : 8, dt); B.u += dt * B.scale / A.d;
    if (B.to && B.pend && B.i === B.arcs.length - 1 && B.pend.p.swing < 0 && B.pend.k >= 0 && (1 - B.u) * A.d / Math.max(0.3, B.scale) < (B.pend.ok ? 0.12 : 0.26)) B.pend.p.swing = 0.12;
    if (B.u >= 1 && waiting && B.i === B.arcs.length - 1) B.u = 1;   // (at the racket before the answer: it waits there)
    else if (B.u >= 1) { const end = A.b.clone(); B.i++; B.u = 0;
      if (B.i >= B.arcs.length) {
        if (B.to && B.pend) { const { p, ok, nextP } = B.pend; B.pend = null; if (p.swing < 0) p.swing = 0.45;
          if (ok) { shotTo(C, p, nextP, false); const cb = B.cb; B.cb = null; if (cb) cb(true); return; }
          Object.assign(B, { arcs: [{ a: end, b: new THREE.Vector3(end.x * 1.15 + side(p.w) * 0.6, 0.1, side(p.w) * 17.5), h: 0.5, d: 0.75 }], i: 0, u: 0, mode: 'fly', to: null, dead: true }); return; }
        if (B.to && !B.pend && (!T || T.done)) { Object.assign(B, { arcs: [{ a: end, b: new THREE.Vector3(end.x * 1.2, 0.1, side(B.to.w) * 17.5), h: 0.6, d: 0.7 }], i: 0, u: 0, mode: 'fly', to: null, dead: true }); return; }
        B.mode = 'dead'; if (B.dead) { B.dead = false; const cb = B.cb; B.cb = null; if (cb) cb(false); } return; } }
    arcPos(B.arcs[B.i] || A, B.i < B.arcs.length ? B.u : 1, out); out.x += C.cx;
  } else out.y = Math.max(0.1, out.y - dt * 3);
  C.bblob.position.set(out.x, 0.015, out.z);
}
function updatePlaces(C, dt, t) {
  for (const p of C.places) { if (!p.ch) continue;
    const vx = p.tx - p.x, vz = p.tz - p.z; p.x = damp(p.x, p.tx, 4.5, dt); p.z = damp(p.z, p.tz, 4.5, dt); const moving = Math.min(1, Math.hypot(vx, vz) * 1.4);
    p.ch.root.position.set(C.cx + p.x, 0, p.z); p.blob.position.set(C.cx + p.x, 0.012, p.z);
    if (p.swing >= 0) p.swing += dt / 0.5; if (p.swing > 1) p.swing = -1;
    const T = C.turn, asking = T && !T.done && T.p === p; p.aim = damp(p.aim, asking ? smooth(clamp(1 - (T.end - now()) / 1000 / Math.max(0.5, T.secs), 0, 1) * 1.15) : 0, 5, dt);
    p.moodT += dt; if (p.moodT > 2.2 && !C.done) p.mood = '';
    let pose;
    if (p.kind === 'fox') {
      if (p.mood === 'cheer') pose = POSES.celebrate(p.moodT); else if (p.mood === 'sad') pose = POSES.sad(p.moodT);
      else if (p.swing >= 0) { pose = POSES.ready(t); Object.assign(pose, keyPose(FK, p.swing)); }
      else if (p.aim > 0.02) { pose = moving > 0.15 ? POSES.run(t * 13, 0.55 * moving) : POSES.ready(t); Object.assign(pose, keyPose(FK, 0.38 * p.aim)); }
      else if (moving > 0.15) { pose = POSES.run(t * 13, 0.55 * moving); pose.armR = [-0.4, 0, -0.5]; pose.elbowR = [-0.8, 0, 0]; }
      else pose = POSES.ready(t + p.j);
      p.ch.apply(pose, p.swing >= 0 ? 22 : 12, dt);
    } else {
      if (p.mood === 'cheer') pose = RPOSES.hold ? RPOSES.hold(p.moodT) : RPOSES.ready(t); else if (p.mood === 'sad') pose = RPOSES.oops ? RPOSES.oops(p.moodT) : RPOSES.ready(t);
      else if (p.swing >= 0) pose = robSwing(t, p.swing); else if (p.aim > 0.02) pose = robSwing(t, 0.38 * p.aim); else if (moving > 0.15) pose = robRun(t, moving); else pose = RPOSES.ready(t + p.j);
      p.ch.apply(pose, p.swing >= 0 ? 22 : 12, dt); if (p.ch.update) p.ch.update(dt, t);
    }
    let hand, elbow;
    if (p.kind === 'fox') { const bn = p.ch.bones || {}; if (bn.RightHand && bn.RightForeArm) { hand = bn.RightHand.getWorldPosition(new THREE.Vector3()); elbow = bn.RightForeArm.getWorldPosition(new THREE.Vector3()); } }
    else { const J = p.ch.J; if (J && J.gloveR) { hand = J.gloveR.localToWorld(new THREE.Vector3(0, -0.12, 0)); elbow = J.elbowR ? J.elbowR.getWorldPosition(new THREE.Vector3()) : hand.clone().add(new THREE.Vector3(0, 0.3, 0)); } }
    if (hand && elbow) { _dir.subVectors(hand, elbow).normalize(); _dir.y += 0.35; _dir.normalize(); p.racket.position.copy(hand).addScaledVector(_dir, -0.05); _qr.setFromUnitVectors(_up, _dir); p.racket.quaternion.copy(_qr); }
    p.rv = !!hand;
  }
}

// ---------- the class: students, places, the referee ----------
const S = { list: [], gone: new Set(), bench: [], firstNext: [], phase: 'lobby', go: 0, fake: [], endT: 0, doneSent: false, finale: false };
const studentOf = (pid) => S.list.find((x) => x.id === pid);
// the places: students round the courts in slot order (every court's a0, then b0, a1, b1), so the robots spread out and every team has a student first
function assign() {
  for (const C of courts) releaseCourt(C); courts.length = 0;
  const order = [...S.firstNext.map((id) => studentOf(id)).filter(Boolean), ...S.list.filter((x) => !S.firstNext.includes(x.id))];
  const play = order.slice(0, MAXC * 4); S.bench = order.slice(MAXC * 4); const n = Math.max(1, Math.min(MAXC, Math.ceil(play.length / 4)));
  for (let k = 0; k < n; k++) courts.push(makeCourt(k, (k - (n - 1) / 2) * CS));
  const slots = []; for (const [w, j] of [['a', 0], ['b', 0], ['a', 1], ['b', 1]]) for (const C of courts) slots.push(place(C, w, j));
  play.forEach((s, i) => { const p = slots[i]; Object.assign(p, { pid: s.id, name: s.name, robot: false, gone: S.gone.has(s.id) }); });
  let r = 0; for (const C of courts) for (const p of C.places) if (p.robot) { p.name = 'ROB' + (++r > 1 ? ' ' + r : ''); }
  for (const C of courts) for (const p of C.places) dressPlace(C, p);
  layoutLanes(); for (const C of courts) { C.B.holder = place(C, 'a', 0); C.B.mode = 'hold'; } renderAllUi(); needFoxes();
}
// enough Foxinos for the students in play (loaded once, kept for the next round)
function needFoxes() { const want = Math.min(MAXC * 4, S.list.length); for (let i = FOX.pool.length + FOX.loading; i < want; i++) newFox().then(() => { if (S.phase === 'lobby') redress(); }); reportModels(); }
function redress() { for (const C of courts) for (const p of C.places) if (!p.robot && p.kind !== 'fox') dressPlace(C, p); }
function reportModels() { const of = Math.min(MAXC * 4, S.list.length), n = Math.min(of, FOX.pool.length); post({ cast: 'models', n, of, ok: n >= of }); }
// messages to the phones of one court (or one phone)
const toP = (p, m) => { if (p && !p.robot && p.pid && !S.fake.includes(p.pid)) post({ cast: 'to', id: p.pid, m }); };
const toCourt = (C, m) => { for (const p of C.places) toP(p, m); };
function matchMsg(C, p) { const nm = (w) => [place(C, w, 0), place(C, w, 1)].map((q) => q.name), rb = (w) => [place(C, w, 0), place(C, w, 1)].map((q) => q.robot);
  return { t: 'tmatch', court: C.k + 1, courts: courts.length, me: { w: p.w, j: p.j }, names: { a: nm('a'), b: nm('b') }, robots: { a: rb('a'), b: rb('b') }, pts: C.pts.slice(), first: FIRST, done: C.done, win: C.win }; }

function go() {
  if (S.phase !== 'lobby') return; S.phase = 'intro'; S.go = now(); S.firstNext = [];
  for (const s of S.bench) post({ cast: 'to', id: s.id, m: { t: 'tbench' } });
  for (const C of courts) { for (const p of C.places) toP(p, matchMsg(C, p)); C.ui.banner('PLAY!', `first to ${FIRST} points`, 1600); }
  setTimeout(() => { S.phase = 'play'; for (const C of courts) startPoint(C); }, 2200);
}
function startPoint(C) {
  if (C.done || S.phase !== 'play') return;
  const w = Math.floor(C.serveN / 2) % 2 ? 'b' : 'a', j = C.srvJ[w]; C.srvJ[w] ^= 1; C.rally = 0;
  for (const p of C.places) { const h = home(p.w, p.j); p.tx = h.x; p.tz = h.z; }
  const p = place(C, w, j); p.tx = (j ? 1 : -1) * 0.9 * side(w); C.B.mode = 'hold'; C.B.holder = p; C.B.at = null; C.B.pend = null;
  C.hitJ[other(w)] = C.serveN % 2; ask(C, p, true);
}
function secsFor(C, p) { return Math.max(3, (11 - C.rally * 0.25 - Math.min(10, p.streak || 0) * 0.45) * 2 / 3); }
function ask(C, p, serve) {
  if (C.done) return;
  const secs = secsFor(C, p), id = ++C.id; C.turn = { p, id, secs, end: now() + secs * 1000, serve, done: false, t0: now() }; renderCourtUi(C);
  toCourt(C, { t: 'task', id, w: p.w, j: p.j, secs: +secs.toFixed(2), serve: !!serve });
  clearTimeout(C.tmo); C.tmo = setTimeout(() => resolve(C, id, -1, false, Infinity), secs * 1000 + 3500);
  if (p.robot || p.gone || S.fake.includes(p.pid)) { const ok = Math.random() < (p.robot ? 0.8 : 0.82), ms = rand(1300, Math.min(secs * 1000 - 300, 4200)); setTimeout(() => resolve(C, id, ok ? 1 : Math.floor(rand(0, 3)), ok, ms), ms); }
}
// an answer: the hitter's own phone says whether it was right (it made the question from the class's words)
function resolve(C, id, k, ok, ms) {
  const T = C.turn; if (!T || T.id !== id || T.done || C.done) return; T.done = true; clearTimeout(C.tmo);
  const p = T.p; ok = !!ok && k >= 0; p.st.asked++; if (ok) { p.st.right++; p.st.ms += Math.min(ms, 15000); } p.streak = ok ? (p.streak || 0) + 1 : 0;
  let nextP = null; if (ok) { const ow = other(p.w); nextP = place(C, ow, C.hitJ[ow]); C.hitJ[ow] ^= 1; C.rally++; }
  toCourt(C, { t: 'thit', id, w: p.w, j: p.j, k: k >= 0 && k < 3 ? k : -1, ok, nw: nextP ? nextP.w : null, nj: nextP ? nextP.j : null });
  play(C, p, ok, k, T.serve, nextP, (on) => { if (on) setTimeout(() => ask(C, nextP, false), 120); else setTimeout(() => point(C, other(p.w), k < 0 ? 'TOO SLOW!' : T.serve ? 'FAULT!' : 'MISSED!'), 350); });
  renderCourtUi(C);
}
function point(C, w, why) {
  if (C.done || S.phase !== 'play' || C.pointing) return; C.pointing = true; setTimeout(() => { C.pointing = false; }, 900);
  const i = w === 'a' ? 0 : 1; C.pts[i]++; C.serveN++; C.turn = null;
  for (const p of C.places) { p.mood = p.w === w ? 'cheer' : 'sad'; p.moodT = 0; } CROWD.cheer = Math.max(CROWD.cheer, 0.6);
  toCourt(C, { t: 'tpoint', w, pts: C.pts.slice(), why: why || '' });
  const won = C.pts[i] >= FIRST; C.ui.banner(won ? `${teamName(C, w)} WIN!` : `${C.pts[0]} : ${C.pts[1]}`, won ? `${C.pts[0]} : ${C.pts[1]}` : why || `point ${teamName(C, w)}`, won ? 4000 : 1300);
  renderCourtUi(C);
  if (won) { finishCourt(C, w, false); return; }
  setTimeout(() => startPoint(C), 1500);
}
const teamName = (C, w) => [place(C, w, 0), place(C, w, 1)].map((p) => p.name.split(' ')[0].toUpperCase()).join(' & ');
function finishCourt(C, w, early) {
  C.done = true; C.win = w; C.early = early; C.turn = null; clearTimeout(C.tmo);
  for (const p of C.places) { p.mood = p.w === w ? 'cheer' : 'sad'; p.moodT = -60; }
  toCourt(C, { t: 'tend', win: w, pts: C.pts.slice(), early });
  renderCourtUi(C); if (courts.every((x) => x.done)) finale();
}
// (the teacher's End early) each open court's winner: who would probably have won from here, not only who leads (spec: points, right answers, speed, teamwork)
function strength(C, w) {
  const ps = [place(C, w, 0), place(C, w, 1)], P = C.pts[w === 'a' ? 0 : 1], O = C.pts[w === 'a' ? 1 : 0];
  const asked = ps.reduce((s, p) => s + p.st.asked, 0), right = ps.reduce((s, p) => s + p.st.right, 0), ms = ps.reduce((s, p) => s + p.st.ms, 0);
  const share = (P + 1) / (P + O + 2), acc = (right + 1) / (asked + 2), avg = right ? ms / right : 6000, speed = clamp(1 - (avg - 1500) / 6000, 0, 1);
  const r0 = ps[0].st.right, r1 = ps[1].st.right, team = r0 + r1 ? 1 - Math.abs(r0 - r1) / (r0 + r1) : 0.5;
  return 0.5 * share + 0.25 * acc + 0.1 * speed + 0.15 * team;
}
function endEarly() {
  if (S.phase === 'lobby' || S.finale) return;
  S.phase = 'play';
  for (const C of courts) if (!C.done) { const a = strength(C, 'a'), b = strength(C, 'b'); finishCourt(C, a >= b ? 'a' : 'b', true); C.ui.banner(`${teamName(C, C.win)} WIN!`, 'the teacher ended the matches', 4000); }
}
// every court is over: the winners of every court share 1st place, the losers the place after them (spec); then the teacher's page takes over
function finale() {
  if (S.finale) return; S.finale = true; S.phase = 'done'; CROWD.cheer = 1;
  const list = [], win = [], lose = [];
  for (const C of courts) for (const p of C.places) if (!p.robot) (p.w === C.win ? win : lose).push({ C, p });
  const W = win.length, row = ({ C, p }, won) => { const s = studentOf(p.pid) || {}; return { id: p.pid, name: p.name, rider: s.rider || 'fox', helm: s.helm | 0, place: won ? 1 : W + 1, tplace: won ? 1 : 2, tn: 2, team: p.w, pts: C.pts[p.w === 'a' ? 0 : 1], right: p.st.right, asked: p.st.asked, court: C.k + 1, early: C.early }; };
  for (const x of win) list.push(row(x, true)); for (const x of lose) list.push(row(x, false));
  for (const s of S.bench) list.push({ id: s.id, name: s.name, rider: s.rider || 'fox', helm: s.helm | 0, place: W + 1, bench: true });   // (sat out: the losers' place, not below them)
  S.firstNext = S.bench.map((s) => s.id);
  showFinale(); setTimeout(() => { if (!S.doneSent) { S.doneSent = true; post({ cast: 'done', list }); } }, 4200);
}
function again() {
  S.phase = 'lobby'; S.finale = false; S.doneSent = false; hideFinale();
  for (const id of [...S.gone]) { const i = S.list.findIndex((x) => x.id === id); if (i >= 0) S.list.splice(i, 1); } S.gone.clear();
  assign();
}

// ---------- the host page ----------
function setPlayers(list) {
  const L = (list || []).map((x) => ({ id: x.id, name: String(x.name || 'Player').slice(0, 12), rider: x.rider, helm: x.helm | 0 }));
  const key = JSON.stringify(L.map((x) => x.id + x.name)); S.list = L; if (S.phase === 'lobby' && key !== S.key) { S.key = key; assign(); } else if (S.phase === 'lobby') reportModels();
}
function onUp(id, m) {
  if (!m || typeof m !== 'object') return;
  for (const C of courts) for (const p of C.places) if (p.pid === id) {
    if (m.t === 'hello') { toP(p, matchMsg(C, p)); const T = C.turn; if (T && !T.done) toP(p, { t: 'task', id: T.id, w: T.p.w, j: T.p.j, secs: +((T.end - now()) / 1000).toFixed(2), serve: !!T.serve }); }
    if (m.t === 'ans' && C.turn && C.turn.p === p) resolve(C, m.id | 0, +m.k, !!m.ok, +m.ms || 9999);
    return; }
  if (m.t === 'hello') { if (!S.bench.some((s) => s.id === id)) { const st = studentOf(id); if (st) S.bench.push(st); renderBench(); } if (!S.firstNext.includes(id)) S.firstNext.push(id); post({ cast: 'to', id, m: { t: 'tbench' } }); }
}
addEventListener('message', (ev) => {
  if (ev.source !== window.parent) return; const m = ev.data; if (!m || typeof m !== 'object' || !m.cast) return;
  if (m.cast === 'players') { if (!FAKE) setPlayers(m.list); }
  else if (m.cast === 'gone' || m.cast === 'back') { const on = m.cast === 'back'; if (on) S.gone.delete(m.id); else S.gone.add(m.id); for (const C of courts) for (const p of C.places) if (p.pid === m.id) { p.gone = !on; renderCourtUi(C); } }
  else if (m.cast === 'go') go();
  else if (m.cast === 'end') endEarly();
  else if (m.cast === 'again') again();
  else if (m.cast === 'up') onUp(m.id, m.m);
});
window.addEventListener('resize', () => { layoutLanes(); renderAllUi(); });

// ---------- the lanes: one camera and one overlay per court ----------
const lanes = [];   // { x, w, h, cam }
function layoutLanes() {
  const W = innerWidth, H = innerHeight, n = courts.length || 1, gap = n > 1 ? 4 : 0, lw = (W - gap * (n - 1)) / n;
  renderer.setSize(W, H, false);
  lanes.length = 0;
  courts.forEach((C, i) => { const x = i * (lw + gap), cam = new THREE.PerspectiveCamera(40, lw / H, 0.5, 400); fitCam(cam, C.cx, lw / H); lanes.push({ x, w: lw, h: H, cam }); C.lane = lanes[i]; laneUi(C); });
}
// the court from behind team a's baseline, high, the whole court and the far team's heads inside the picture whatever the lane's shape
// (the look point slides along the court so the near baseline's players sit low in the lane and the far team just under the score rows)
function fitCam(cam, cx, aspect) {
  cam.aspect = aspect; cam.fov = aspect < 0.8 ? 46 : 38; cam.updateProjectionMatrix();
  const far = [[-6.6, 0, -15.4], [6.6, 0, -15.4], [-6.6, 2.9, -15.4], [6.6, 2.9, -15.4]], near = [[-6.6, 0, 14.4], [6.6, 0, 14.4]], v = new THREE.Vector3();
  const P = (a) => a.map(([x, y, z]) => new THREE.Vector3(cx + x, y, z)), F = P(far), N = P(near), top = aspect < 0.8 ? 0.6 : 0.66;
  const set = (d, lz) => { cam.position.set(cx, d * 0.62, HALF_L + d * 0.62); cam.lookAt(cx, 0, lz); cam.updateMatrixWorld(); };
  for (let d = 12; d < 120; d += 0.5) {
    let lo = -14, hi = 12; for (let i = 0; i < 24; i++) { const lz = (lo + hi) / 2; set(d, lz); const yb = Math.min(...N.map((p) => v.copy(p).project(cam).y)); if (yb < -0.9) lo = lz; else hi = lz; }   // (look further away: the near edge goes down)
    set(d, (lo + hi) / 2);
    if ([...F, ...N].every((p) => { v.copy(p).project(cam); return Math.abs(v.x) < 0.95 && v.y < top && v.y > -0.95; })) return; }
}
function laneUi(C) {
  if (!C.ui) { const root = document.createElement('div'); root.className = 'lane'; root.innerHTML = '<div class="hd"><b class="ct"></b><div class="tm a"><i></i><span class="nm"></span><em class="pt"></em></div><div class="tm b"><i></i><span class="nm"></span><em class="pt"></em></div></div><div class="bn"></div><div class="tags"></div>';
    $('ui').appendChild(root); C.ui = { root, bn: root.querySelector('.bn'), tags: root.querySelector('.tags'),
      banner(t, s, ms) { const b = C.ui.bn; b.innerHTML = `${esc(t)}${s ? `<small>${esc(s)}</small>` : ''}`; b.classList.remove('pop'); void b.offsetWidth; b.classList.add('pop'); clearTimeout(b._t); b._t = setTimeout(() => b.classList.remove('pop'), ms || 1500); } };
    for (const p of C.places) { p.tag = document.createElement('div'); p.tag.className = 'tag ' + p.w; p.tag.innerHTML = '<span></span><i></i>'; C.ui.tags.appendChild(p.tag); } }
  const L = C.lane; Object.assign(C.ui.root.style, { left: L.x + 'px', width: L.w + 'px', height: L.h + 'px' }); C.ui.root.classList.toggle('narrow', L.w < 520);
}
function renderCourtUi(C) {
  if (!C.ui) return; const r = C.ui.root, T = C.turn;
  r.querySelector('.ct').textContent = courts.length > 1 ? `COURT ${C.k + 1}` : 'CENTRE COURT';
  for (const w of ['a', 'b']) { const el = r.querySelector('.tm.' + w); el.querySelector('.nm').textContent = teamName(C, w); el.querySelector('.pt').textContent = C.pts[w === 'a' ? 0 : 1]; el.classList.toggle('srv', !C.done && Math.floor(C.serveN / 2) % 2 === (w === 'b' ? 1 : 0)); el.classList.toggle('win', C.done && C.win === w); }
  for (const p of C.places) { p.tag.querySelector('span').textContent = p.name; p.tag.classList.toggle('hit', !!(T && !T.done && T.p === p)); p.tag.classList.toggle('gone', !!p.gone); p.tag.classList.toggle('rob', p.robot); }
}
function renderAllUi() { for (const C of courts) renderCourtUi(C); renderBench(); }
function renderBench() { let b = $('bench'); if (!S.bench.length) { if (b) b.remove(); return; } if (!b) { b = document.createElement('div'); b.id = 'bench'; $('ui').appendChild(b); } b.innerHTML = `<b>ON THE BENCH</b> ${S.bench.map((s) => esc(s.name)).join(' · ')} <small>first in next time</small>`; }
const _v = new THREE.Vector3();
function tagsTick() {
  for (const C of courts) { if (!C.lane || !C.ui) continue; const L = C.lane, T = C.turn;
    for (const p of C.places) { if (!p.ch) continue; _v.set(C.cx + p.x, p.kind === 'rob' ? 2.05 : 1.75, p.z).project(L.cam);
      const on = _v.z < 1 && Math.abs(_v.x) < 1.1; p.tag.style.display = on ? '' : 'none'; if (!on) continue;
      p.tag.style.transform = `translate(${((_v.x * 0.5 + 0.5) * L.w).toFixed(1)}px, ${((-_v.y * 0.5 + 0.5) * L.h).toFixed(1)}px) translate(-50%, -100%)`;
      if (T && !T.done && T.p === p) p.tag.querySelector('i').style.transform = `scaleX(${clamp((T.end - now()) / 1000 / T.secs, 0, 1).toFixed(3)})`; } }
}
function showFinale() {
  let f = $('finale'); if (!f) { f = document.createElement('div'); f.id = 'finale'; $('ui').appendChild(f); }
  f.innerHTML = `<h2>THE WINNERS</h2><div class="rows">${courts.map((C) => `<p><span>${courts.length > 1 ? `COURT ${C.k + 1}` : 'CENTRE COURT'}</span><b style="color:${TEAMC[C.win]}">${esc(teamName(C, C.win))}</b><em>${C.pts[0]} : ${C.pts[1]}${C.early ? ' · ended early' : ''}</em></p>`).join('')}</div>`;
  f.classList.remove('show'); void f.offsetWidth; f.classList.add('show');
}
function hideFinale() { const f = $('finale'); if (f) f.classList.remove('show'); }
{ const st = document.createElement('style'); st.textContent = `
.lane{position:absolute;top:0;overflow:hidden}
.lane .hd{position:absolute;left:10px;right:10px;top:10px;display:flex;flex-direction:column;gap:5px;align-items:stretch}
.lane .ct{align-self:center;font:400 15px/1 'Lilita One';letter-spacing:1.5px;background:rgba(27,20,64,.72);padding:5px 12px;border-radius:99px}
.lane .tm{display:flex;align-items:center;gap:8px;background:rgba(27,20,64,.72);border-radius:12px;padding:6px 10px;font:400 18px/1 'Lilita One';transition:background .3s,transform .3s}
.lane .tm i{width:12px;height:12px;border-radius:50%;flex:none}.lane .tm.a i{background:${TEAMC.a}}.lane .tm.b i{background:${TEAMC.b}}
.lane .tm .nm{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lane .tm .pt{font-style:normal;font-size:26px;min-width:28px;text-align:right;color:#ffe066}
.lane .tm.srv .nm::after{content:' ●';color:#d9f23c;font-size:13px;vertical-align:middle}
.lane .tm.win{background:linear-gradient(90deg,#ffb703,#ff7d22);transform:scale(1.03)}
.lane.narrow .tm{font-size:15px}.lane.narrow .tm .pt{font-size:22px}
.lane .bn{position:absolute;left:0;right:0;top:40%;text-align:center;font:400 34px/1.05 'Lilita One';color:#fff;text-shadow:0 3px 0 #1b0f4a,0 6px 16px rgba(0,0,0,.35);opacity:0;transform:scale(.7);transition:opacity .25s,transform .35s cubic-bezier(.2,1.6,.4,1)}
.lane .bn small{display:block;font-size:16px;margin-top:6px;color:#ffe9b8}
.lane .bn.pop{opacity:1;transform:scale(1)}
.lane.narrow .bn{font-size:26px}
.lane .tags .tag{position:absolute;left:0;top:0;display:flex;flex-direction:column;align-items:center;gap:2px;pointer-events:none}
.lane .tag span{font:400 12px/1 'Lilita One';letter-spacing:.5px;padding:3px 7px;border-radius:99px;background:rgba(27,20,64,.78);border:2px solid ${TEAMC.a};white-space:nowrap}
.lane .tag.b span{border-color:${TEAMC.b}}
.lane .tag.rob span{opacity:.8}
.lane .tag.gone span{opacity:.45}
.lane .tag i{display:block;width:46px;height:4px;border-radius:2px;background:#7cffb0;transform-origin:0 50%;opacity:0}
.lane .tag.hit span{background:#ffe066;color:#2a1650;transform:scale(1.15)}
.lane .tag.hit i{opacity:1}
#bench{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);background:rgba(27,20,64,.8);border-radius:99px;padding:7px 16px;font:400 15px/1.2 'Lilita One';white-space:nowrap}
#bench b{color:#ffe066;margin-right:6px}#bench small{opacity:.75;margin-left:6px}
#finale{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) scale(.8);opacity:0;transition:opacity .4s,transform .5s cubic-bezier(.2,1.4,.4,1);background:rgba(27,20,64,.88);border-radius:22px;padding:18px 28px;min-width:min(560px,90vw);text-align:center;box-shadow:0 0 0 3px #ffe066}
#finale.show{opacity:1;transform:translate(-50%,-50%) scale(1)}
#finale h2{margin:0 0 10px;font:400 34px/1 'Lilita One';color:#ffe066;letter-spacing:1px}
#finale p{display:flex;gap:14px;align-items:baseline;justify-content:space-between;margin:6px 0;font:400 20px/1.2 'Lilita One'}
#finale p span{opacity:.7;font-size:15px}#finale p em{font-style:normal;opacity:.85;font-size:16px}`; document.head.appendChild(st); }

// ---------- pretend students (?fake=N): the board plays them itself ----------
function startFake() {
  const names = ['Maya', 'Leo', 'Zoe', 'Sam', 'Ava', 'Noah', 'Mia', 'Eli', 'Ivy', 'Max', 'Ella', 'Finn', 'Lily', 'Jack', 'Ruby', 'Theo', 'Nora', 'Owen', 'Isla', 'Ben'];
  const list = names.slice(0, FAKE).map((n, i) => ({ id: 'f' + i, name: n.toUpperCase(), rider: 'fox', helm: 0 })); S.fake = list.map((x) => x.id);
  post({ cast: 'fakes', list }); setPlayers(list);
  if (ALONE) { const tick = () => { if (FOX.pool.length >= Math.min(16, FAKE)) setTimeout(go, 1200); else setTimeout(tick, 400); }; tick(); }
}

// ---------- the loop ----------
let last = now(), T = 0;
function frame(t) {
  requestAnimationFrame(frame);
  const dt = Math.min(0.05, (t - last) / 1000); last = t; T += dt;
  for (const C of courts) { updatePlaces(C, dt, T); updateBall(C, dt); }
  updateCrowd(T); tagsTick();
  const H = innerHeight; let tris = 0, calls = 0;
  renderer.setScissorTest(false); renderer.setClearColor(0x1b1440, 1); renderer.clear(); renderer.setScissorTest(true);
  for (const C of courts) { const L = C.lane; if (!L) continue; for (const D of courts) showCourt(D, D === C); renderer.setViewport(L.x, 0, L.w, H); renderer.setScissor(L.x, 0, L.w, H); renderer.render(scene, L.cam); tris += renderer.info.render.triangles; calls += renderer.info.render.calls; }
  STATS.tris = tris; STATS.calls = calls; STATS.max = Math.max(STATS.max, tris);
}
const STATS = { tris: 0, calls: 0, max: 0 };
function showCourt(C, on) { C.g.visible = on; C.ball.visible = C.bblob.visible = on; for (const p of C.places) { if (p.ch) p.ch.root.visible = on; p.racket.visible = on && !!p.rv && !!p.ch; p.blob.visible = on && !!p.ch; } }
(async () => {
  if (document.fonts) await document.fonts.load('20px "Lilita One"').catch(() => {});
  assign(); layoutLanes(); requestAnimationFrame(frame);
  // (the first Foxino before READY: the teacher's START waits for the rest through 'models')
  await newFox(); redress(); $('load').classList.add('gone');
  post({ cast: 'ready' }); if (FAKE) startFake();
  window.TNCAST = { S, courts, STATS, FOX, end: endEarly, go, renderer, scene, strength, dump: () => courts.map((C) => ({ k: C.k, pts: C.pts.slice(), done: C.done, win: C.win, early: C.early, turn: C.turn && { w: C.turn.p.w, j: C.turn.p.j, done: C.turn.done }, places: C.places.map((p) => `${p.w}${p.j}:${p.name}${p.robot ? '(R)' : ''}:${p.st.right}/${p.st.asked}`) })) };
})();
