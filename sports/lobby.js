// Foxino Sports: the lobby (2026-11-17, the user: "make the menu a big 3D stadium where you stand in front of it, you can add a
// friend like in Fortnite, and after you press play you select activities in a similar design as choosing the map in
// FoxKarts, but this time you can select or unselect, then you press play and that's it").
//  · the stadium is Penalty Star's (its Blender models); Foxino stands on a glowing platform on the pitch in his football kit
//    (the one from Penalty Star's Locker room); drag him to turn him round
//  · ADD FRIEND: a party of two over PeerJS ("fugio-party-<code>"): MAKE A PARTY shows a QR code and a code, the friend
//    scans / types it (/sports/?join=CODE); the friend's Foxino (orange kit) appears on the platform beside you
//  · PLAY → CHOOSE YOUR SPORTS: tap the cards to pick or drop them, PLAY plays them one after another in a frame here
//    (/penalty/?list=1, tennis/?list=1); in a party the one who made it chooses, Tennis is played against each other
//    (tennis/?list=1&friend=host|join&room=…) and in Penalties both play and the points are compared
import * as THREE from '/penalty/lib/three.module.min.js';
import { RoomEnvironment } from '/penalty/lib/RoomEnvironment.js';
import { makeWinterPlaza } from './winter.js?v=7';
import { loadFoxino } from '/penalty/foxino-glb.js?v=3';
import { POSES } from '/penalty/foxino.js';
import { makeBall } from '/penalty/props.js';
import { sfx, unlock } from '/penalty/sound.js';
import { makePost, paintedSky } from './look.js?v=5';
import { LOW, QL, warm as warmAll, postStates, makeGovernor, pace } from './perf.js?v=4';
import { WayPeer } from '/shared/future/waypeer.js?v=2';   // (24 Dec 2026, Michal: "I cannot join by the code to my friend": PeerJS's relays are gone, so two homes never met. The same words as PeerJS, but every way at once)
import { mountQuality } from './quality-ui.js?v=5';   /* (2026-12-04, Prompt Queue "quality check and setting": the level's resolution, look, draw distance and particles come from /sports/perf.js; the Graphics button is /sports/quality-ui.js) */   // (2026-12-03, Prompt Queue: the loading screen stays until every texture is on the GPU and every shader is compiled: /sports/perf.js)
import { scoreGame, renderPodium, myFun, isFun } from './podium.js?v=9';   // (2026-11-30: the standings podium after every game)

const $ = (id) => document.getElementById(id);
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
const store = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
const vib = (p) => { try { navigator.vibrate && navigator.vibrate(p); } catch (e) {} };
// (2026-11-24, the user: "I want to remove Sledge, biathlon, Slalom sport activities from this game") they are out for players; their code and
// art stay (snow/slalom.js, sled.js, biathlon.js): take an id out of HIDDEN_ACTS to bring it back
// (2026-11-25, the user: "Remove game street ball from foxino sports") Streetball out the same way (streetball/ stays; ?dev still opens it there)
// (2026-12-07, Michal: "Remove completely ski jump from the game") Ski Jump out the same way (snow/skijump.js stays; ?dev still opens it there)
// (2026-12-20, Michal: "remove for now jet skis bmx and plane sports") Canyon Flight, JetSki and BMX out the same way (snow/canyon.js, jetski.js, bmx.js stay; ?dev still opens them)
const HIDDEN_ACTS = new Set(['slalom', 'sled', 'biathlon', 'streetball', 'skijump', 'canyon', 'jetski', 'bmx']);
// (2026-11-27, Paddling P3: open to everyone: the 5th sport; it was behind ?paddling=1 during P1/P2)
const ACTS = [
  { id: 'penalty', name: 'Penalties', tag: 'FOOTBALL', pic: 'art/card-penalties.webp?v=1' },
  { id: 'tennis', name: 'Tennis', tag: 'TENNIS', pic: 'art/card-tennis.webp?v=1' },
  { id: 'streetball', name: 'Streetball', tag: 'BASKETBALL', pic: 'art/card-streetball.webp?v=1' },
  // (2026-11-21) the five snow sports (snow/index.html?sport=…): solo for the best score, with a friend side by side
  { id: 'slalom', name: 'Slalom', tag: 'SKI', pic: 'art/card-slalom.webp?v=2', snow: true },
  { id: 'halfpipe', name: 'Halfpipe', tag: 'SNOWBOARD', pic: 'art/card-halfpipe.webp?v=2', snow: true },
  { id: 'skijump', name: 'Ski Jump', tag: 'SKI JUMP', pic: 'art/card-skijump.webp?v=2', snow: true },
  { id: 'paddling', name: 'Paddling', tag: 'PADDLE', pic: 'art/card-paddling.webp?v=1', snow: true },   // (2026-11-27: the 5th sport, a summer lake; runs in the snow engine: snow/paddling.js)
  { id: 'mtb', name: 'Mountain Bike', tag: 'MTB', pic: 'art/card-mtb.webp?v=1', snow: true },   // (2026-12-02: the 6th sport, built overnight B1–B7; runs in the snow engine: snow/mtb.js)
  { id: 'canyon', name: 'Canyon Flight', tag: 'FLY', pic: 'art/card-canyon.webp?v=4', snow: true },   // (2026-12-15: the 7th sport: a plane through a desert canyon; runs in the snow engine: snow/canyon.js)
  { id: 'jetski', name: 'JetSki', tag: 'JET SKI', pic: 'art/card-jetski.webp?v=2', snow: true },   // (2026-12-17 overnight: C1; poster from I1, ChatGPT 17 Dec)
  { id: 'aqua', name: 'Aqua Islands', tag: 'JET SKI', pic: 'art/card-jetski.webp?v=2', snow: true },   // (2026-12-20 night: C1, Michal's own Aqua Islands map as a race; card from an in-game shot)
  { id: 'bmx', name: 'BMX', tag: 'BMX', pic: 'art/card-bmx.webp?v=2', snow: true },   // (2026-12-17 overnight: C2, BMX through a city at sunset; poster from I1, ChatGPT 17 Dec)
  { id: 'climb', name: 'Summit Club', tag: 'CLIMB', pic: 'art/card-climb.webp?v=2', snow: true },   // (2026-12-21: Summit Club, Michal's map; card from an in-game shot)   // (2026-12-18: Jungle Climb remake, poster from ChatGPT)   // (2026-12-17 overnight: C3, a wall with questions on the holds; poster from I1, ChatGPT 17 Dec)
  { id: 'darts', name: 'Darts', tag: 'DARTS', pic: 'art/card-darts2.webp?v=3', snow: true },   // (2026-12-20: C2, soft-tip darts with the answers on the board; 23 Dec: the show hall, card made from the game itself: blender/darts-hall/card-shot.js)
  { id: 'sled', name: 'Sled Run', tag: 'SLED', pic: 'art/card-sled.webp?v=2', snow: true },
  { id: 'biathlon', name: 'Biathlon', tag: 'SNOWBALLS', pic: 'art/card-biathlon.webp?v=2', snow: true },
].filter((a) => !HIDDEN_ACTS.has(a.id));
const isSnow = (id) => !!(ACTS.find((a) => a.id === id) || {}).snow;
const FRIEND_KIT = { shirt: '#ffffff', trim: '#ff7d22', shorts: '#ff7d22', socks: '#ff7d22' };
let myName = store.get('tennis-name', '') || '';

// (2026-12-22, Michal: "keep the image generated. Previous posters": Mountain Bike, Aqua Islands and Summit Club show their drawn posters again, not pictures from the game)
// ---------- the renderer and the winter plaza in front of the Olympic stadium (v3, 2026-11-17) ----------
const renderer = new THREE.WebGLRenderer({ canvas: $('gl'), antialias: true, powerPreference: 'high-performance' });
let pr = Math.min(window.devicePixelRatio || 1, QL.pr);
renderer.setPixelRatio(pr); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.98;   // (ACES: Neutral is far slower in Safari)
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 1200); scene.add(camera);
{ const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.5; pm.dispose(); }
// winter dusk: a blue-violet sky light with a lilac snow bounce, a cool moon-white key from the front, the warm sunset
// glow from behind the stadium as a rim light; warm windows, lamps and the cauldron's flame glow in the post pass
scene.fog = new THREE.Fog(0xf0c4a0, 90, 380);   // (2026-12-02, Michal's golden-hour picture: a warm golden haze; was 0xe6c8d8)   // (the stadium stays crisp; the far mountains melt into the horizon glow)
const WINTER_SKY = 'art/sky-winter-dusk.webp?v=1';
scene.add(new THREE.HemisphereLight(0x9aa6ff, 0xa88a98, 0.72));
const key = new THREE.DirectionalLight(0xffc48c, 2.3);   /* (2026-12-02: a warm golden key; was a cool moon-white 0xe4e9ff 1.75) */ key.position.set(9, 22, 30); key.castShadow = true; key.shadow.mapSize.set(LOW ? 1024 : 2048, LOW ? 1024 : 2048);
Object.assign(key.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 80 }); key.shadow.bias = -0.0005; key.shadow.normalBias = 0.03; key.shadow.radius = 4;
key.target.position.set(0, 0, 15); scene.add(key, key.target);
const rim = new THREE.DirectionalLight(0xffa864, 2.6); rim.position.set(-6, 9, -40); scene.add(rim);   // the sunset behind the stadium
const POSTFX = makePost(renderer, { aoRange: 70, focusMul: 2.2, blur: 0.22, grade: { sat: 1.16, warm: 0.6, gold: 1 }, glow: 1.0 });
let stadium = null;

// ---------- the platforms (a dark disc, a glowing ring, light rising round the edge) ----------
const SPOT = { me: new THREE.Vector3(0, 0, 15.6), fr: new THREE.Vector3(2.15, 0, 14.7) };
function makePlatform(col) {
  const g = new THREE.Group(), c = new THREE.Color(col);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.12, 0.28, 40), new THREE.MeshStandardMaterial({ color: 0x241a5c, roughness: 0.35, metalness: 0.3 })); base.position.y = 0.14; base.receiveShadow = true; base.castShadow = true; g.add(base);
  const top = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 0.04, 40), new THREE.MeshStandardMaterial({ color: 0x3a2a8c, roughness: 0.25, metalness: 0.4 })); top.position.y = 0.29; top.receiveShadow = true; g.add(top);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.97, 0.035, 8, 64), new THREE.MeshBasicMaterial({ color: c, toneMapped: false })); ring.rotation.x = Math.PI / 2; ring.position.y = 0.29; g.add(ring);
  const glowM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uC: { value: c }, uT: { value: 0 }, uA: { value: 1 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying vec2 vUv; uniform vec3 uC; uniform float uT, uA; void main(){ float a = (1.0 - vUv.y) * (0.35 + 0.15 * sin(vUv.x * 40.0 + uT * 2.0)) * uA; gl_FragColor = vec4(uC * a, a); }' });
  const glow = new THREE.Mesh(new THREE.CylinderGeometry(0.98, 0.98, 0.9, 48, 1, true), glowM); glow.position.y = 0.74; g.add(glow);
  g.userData = { ring, glowM };
  return g;
}
const platMe = makePlatform(0xffd84a), platFr = makePlatform(0x6fe2ff);
// (winter v2) the PC's winter podium replaces the code disc: a clone in each platform; its PodiumRing takes the player's colour
function dressPlatform(g, podium, col) {
  const c = podium.clone(true); c.position.set(0, 0, 0); c.rotation.set(0, 0, 0); g.add(c);
  g.children.forEach((o) => { if (o !== c && o.userData.glowM !== true && !o.material?.uniforms) o.visible = false; });   // (the code base, top and ring go; the light glow stays)
  let ring = null; c.traverse((o) => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true; if (/PodiumRing/.test(o.name) || /PodiumGlow/.test(o.material?.name || '')) ring = o; });
  if (ring) { ring.material = new THREE.MeshBasicMaterial({ color: col, toneMapped: false }); g.userData.ring = ring; }
  g.userData.glowM.uniforms.uA.value = .5;
  // (2026-11-25, the user: "foxino is levitating in lobby, move him more down") the podium's own top: Foxino stands on it, not on the old disc's 0.31
  let top = -1; const v = new THREE.Vector3(); g.updateMatrixWorld(true); c.traverse((o) => { if (!o.isMesh || !/PodiumStone$/.test(o.material?.name || '')) return; const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); top = Math.max(top, v.y - g.position.y); } });
  if (top > 0.1 && top < 0.6) FLOOR = top;
}
// where the feet go: the platform's top, the standing pose's soles are ~3 mm under the root
let FLOOR = 0.31; const footY = () => FLOOR + 0.002;
// a soft round contact shadow on the podium under each Foxino (the low camera shows any gap under the shoes)
const blobTex = (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'), gr = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(24,10,64,1)'); gr.addColorStop(0.35, 'rgba(24,10,64,0.75)'); gr.addColorStop(0.7, 'rgba(24,10,64,0.25)'); gr.addColorStop(1, 'rgba(20,12,60,0)'); x.fillStyle = gr; x.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; })();
function makeBlob(w, d, a) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, opacity: a, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.rotation.x = -Math.PI / 2; m.renderOrder = 2; m.userData.a = a; scene.add(m); return m; }
const BLOB = { me: makeBlob(0.9, 1.0, 0.85), fr: makeBlob(0.9, 1.0, 0.85), ball: makeBlob(0.36, 0.36, 0.7) };   /* (deep front-to-back: the low camera squashes it) */ BLOB.fr.visible = false;
// the blob follows the root and fades a little when he hops (the cheer)
function placeBlob(b, F, spot) { const hop = F && F.fox && F.fox.body ? Math.max(0, F.fox.body.position.y) : 0;   /* (the cheer's hop lifts the body) */ b.position.set(spot.x, FLOOR + 0.006, spot.z); b.scale.setScalar(1 - Math.min(0.35, hop * 2.5)); b.material.opacity = b.userData.a * (1 - Math.min(0.5, hop * 4)); }
platMe.position.copy(SPOT.me); platFr.position.copy(SPOT.fr); scene.add(platMe, platFr);
let ball = null;

// ---------- the Foxinos ----------
const ME = { fox: null, yaw: 0.25, vel: 0, drag: null, waveT: 4, cheerT: -9 }, FRD = { fox: null, waveT: 0, on: false };
async function addFox(kit) {
  const f = await loadFoxino();
  f.root.traverse((o) => { if (o.isMesh) o.castShadow = true; }); scene.add(f.root);
  if (kit && Object.keys(kit).length) f.setKit(kit);
  return f;
}
const myKit = () => store.get('penalty-kit', {}) || {};
function poseFox(F, t, dt, mood) {
  if (!F.fox) return;
  let p;
  if (mood === 'cheer') p = POSES.celebrate(t);
  else if (mood === 'wave') p = POSES.wave(t);
  else p = POSES.stand(t);
  F.fox.apply(p, 9, dt);
}
// turn yourself round by dragging (like the Locker room)
{
  const c = $('gl');
  c.addEventListener('pointerdown', (e) => { ME.drag = { x: e.clientX, yaw: ME.yaw, t: performance.now() }; c.setPointerCapture(e.pointerId); unlock(); });
  c.addEventListener('pointermove', (e) => { if (!ME.drag) return; const nx = ME.drag.yaw + (e.clientX - ME.drag.x) * 0.012; ME.vel = (nx - ME.yaw) * 30; ME.yaw = nx; });
  const up = () => { ME.drag = null; }; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
}

// ---------- the camera: like a game lobby, a little to the side, the stadium soft behind ----------
const CAM = { pos: new THREE.Vector3(), look: new THREE.Vector3() };
function fitCamera() {
  const a = camera.aspect;
  // (v3) a low camera in front of the two platforms, looking a little up: the stadium fills the top of the picture
  if (a < 0.8) { camera.fov = 58; CAM.pos.set(0.78, 1.55, 23.4); CAM.look.set(0.6, 4.2, -6); SPOT.fr.set(1.6, 0, 13.9); }
  else if (a < 1.3) { camera.fov = 46; CAM.pos.set(1.05, 1.5, 22.2); CAM.look.set(0.8, 3.6, -6); SPOT.fr.set(2.0, 0, 14.4); }
  else { camera.fov = 40; CAM.pos.set(1.1, 1.5, 21.8); CAM.look.set(0.7, 3.4, -6); SPOT.fr.set(2.25, 0, 14.7); }
  platFr.position.copy(SPOT.fr); if (FRD.fox) FRD.fox.root.position.set(SPOT.fr.x, footY(), SPOT.fr.z);
  camera.updateProjectionMatrix();
}
function resize() { const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); camera.aspect = w / h; fitCamera(); }
addEventListener('resize', resize);

// ---------- the labels over the platforms ----------
const _v = new THREE.Vector3();
function place(el, x, y, z, ax = '-50%', ay = '-100%') {
  _v.set(x, y, z).project(camera); if (_v.z > 1) { el.style.visibility = 'hidden'; return; } el.style.visibility = '';
  el.style.transform = `translate(${((_v.x * 0.5 + 0.5) * innerWidth).toFixed(1)}px, ${((-_v.y * 0.5 + 0.5) * innerHeight).toFixed(1)}px) translate(${ax}, ${ay})`;
}
function updateTags() {
  place($('meTag'), SPOT.me.x, 1.95, SPOT.me.z);
  if (FRD.on) place($('frTag'), SPOT.fr.x, 1.95, SPOT.fr.z);
  else place($('slot'), SPOT.fr.x, 1.05, SPOT.fr.z, '-50%', '-50%');
  $('meName').textContent = (myName || 'YOU').toUpperCase();
}

// ---------- the loop ----------
let last = performance.now(), T = 0;
let GOV = null;
function frame(now) {
  requestAnimationFrame(frame);
  if (!pace(now, true)) return;   /* (2026-12-04, Prompt Queue "steady frame rate": the lobby is a waiting room: 30 pictures a second, none in a hidden tab or behind a game) */
  const t0 = performance.now(), rawMs = now - last; if (!GOV) GOV = makeGovernor({ renderer, G: POSTFX.GFX, target: 30, get: () => pr, set: (v) => { pr = v; renderer.setPixelRatio(pr); resize(); } });
  const dt = Math.min(0.05, (now - last) / 1000); last = now; T += dt;
  if ($('game').hidden) {
    // me: idle, a wave now and then, cheering when the friend arrives
    ME.waveT -= dt; if (ME.waveT < -1.6) ME.waveT = 6 + Math.random() * 5;
    if (!ME.drag) { ME.yaw += ME.vel * dt; ME.vel *= Math.exp(-3 * dt); if (Math.abs(ME.vel) < 0.3) ME.yaw = damp(ME.yaw, 0.25, 1.2, dt); }
    if (ME.fox) { ME.fox.root.position.set(SPOT.me.x, footY(), SPOT.me.z); ME.fox.root.rotation.y = ME.yaw; ME.cheerT += dt;
      poseFox(ME, T, dt, ME.cheerT < 1.8 ? 'cheer' : ME.waveT < 0 ? 'wave' : ''); }
    if (FRD.fox) { FRD.fox.root.visible = FRD.on; FRD.waveT += dt; FRD.fox.root.rotation.y = -0.25; poseFox(FRD, T + 1.3, dt, FRD.waveT < 2.2 ? 'wave' : ''); }
    placeBlob(BLOB.me, ME, SPOT.me); BLOB.me.visible = !!ME.fox; placeBlob(BLOB.fr, FRD, SPOT.fr); BLOB.fr.visible = !!(FRD.fox && FRD.on);
    if (ball) { BLOB.ball.position.set(ball.position.x, FLOOR + 0.006, ball.position.z); } BLOB.ball.visible = !!ball;
    for (const p of [platMe, platFr]) { p.userData.glowM.uniforms.uT.value = T; }
    platFr.userData.glowM.uniforms.uC.value.set(FRD.on ? 0xff9a3c : 0x6fe2ff);
    platFr.userData.ring.material.color.set(FRD.on ? 0xff9a3c : 0x6fe2ff);
    if (stadium) stadium.update(dt, T, camera, pr);
    const sw = Math.sin(T * 0.35) * 0.12;
    camera.position.set(CAM.pos.x + sw, CAM.pos.y + Math.sin(T * 0.5) * 0.03, CAM.pos.z); camera.lookAt(CAM.look);
    POSTFX.draw(scene, camera, camera.position.distanceTo(SPOT.me));
    updateTags();
    GOV.tick(rawMs, performance.now() - t0);
  }
}

// ---------- toasts ----------
function toast(html, ms = 2400) { const d = document.createElement('div'); d.innerHTML = html; $('toast').appendChild(d); setTimeout(() => d.remove(), ms); }

// ---------- the party (two phones) ----------
const PT = { peer: null, conn: null, host: false, code: '', friend: null, libs: null, round: 0 };
const loadJs = (src) => new Promise((res, rej) => { const sc = document.createElement('script'); sc.src = src; sc.onload = res; sc.onerror = rej; document.head.appendChild(sc); });
const libs = () => PT.libs || (PT.libs = Promise.all([window.Peer ? 0 : loadJs('https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js'), window.qrcode ? 0 : loadJs('https://cdn.jsdelivr.net/npm/qrcode-generator@1.4.4/qrcode.js')]).catch((e) => { PT.libs = null; throw e; }));
// (every way at once, shared/future/waypeer.js: the direct line and public message servers. What only the newest of counts may get lost on the way: where the friend is. No typed name goes over a public server)
const WAY = (again) => ({ name: myName, again, loose: (m) => m.t === 'ping' || (m.t === 'snow' && !(m.st && m.st.done)) || (m.t === 'mp' && !!m.d && /^(st|p|m|i|hb)$/.test(m.d.t)) });
const inParty = () => !!(PT.conn && PT.conn.open && PT.friend);
const leader = () => !inParty() || PT.host;
function pErr(t, calm) { $('pErr').textContent = t || ''; $('pErr').style.color = calm ? '#44508c' : ''; }
function readName() { const n = $('pName').value.trim().replace(/\s+/g, ' ').slice(0, 12); if (n) { myName = n; store.set('tennis-name', n); } return n; }
// (2026-12-06, Michal: "Dont have create party make that everyone has a code and everyone can type it also under it Join by Class code which
// will be the code used in teachers version in MTB") opening ADD FRIEND gives you your own code at once (the same one each visit, kept on this
// phone; a new one only if it is taken), with its QR: anyone who types it (or scans it) joins YOU, and you choose the sports. Typing a friend's
// code joins THEM (your own code rests meanwhile; it comes back when you are on your own again). Under it the class code: the teacher's
// Mountain Bike class race (/sports/mtbclass/ with the code and your name filled in).
const fmtCode = (c) => String(c).replace(/(\d{3})(\d{3})/, '$1 $2');
function partyCard() {
  const inP = inParty(); $('pIn').hidden = !inP; if (inP) $('pIn').textContent = `You're in a party with ${PT.friend.name}.`;
  $('pHost').hidden = inP; $('pHome').hidden = inP;
  const mine = PT.host && PT.peer && PT.peer.open && !PT.friend;
  $('pCodeBig').textContent = mine ? fmtCode(PT.code) : '··· ···'; $('pWait').textContent = mine ? 'Your friend types this code or scans the picture' : 'Getting your code…';
  if (!mine) $('pQr').innerHTML = '';
  else if (!$('pQr').firstChild && window.qrcode) { const qr = qrcode(0, 'M'); qr.addData(`${location.origin}/sports/?join=${PT.code}`); qr.make(); $('pQr').innerHTML = qr.createSvgTag({ cellSize: 4, margin: 1, scalable: true }); }
}
function openParty(code) {
  unlock(); sfx.click && sfx.click();
  $('party').hidden = false; $('pName').value = myName; pErr('');
  if (code) { $('pCode').value = fmtCode(code); partyCard(); if (myName) joinParty(); else $('pName').focus(); return; }
  if (!inParty() && !(PT.host && PT.peer)) startMine(); partyCard();
}
// (forget them first: destroy() fires 'disconnected' at once, and a peer still in PT.peer would reconnect and keep holding its code)
function closePeer() { const c = PT.conn, p = PT.peer; PT.conn = null; PT.peer = null; try { c && c.close(); } catch (e) {} try { p && p.destroy(); } catch (e) {} }
// my own code: listening for a friend who types it
async function startMine() {
  try { await libs(); } catch (e) { /* without them the public servers do it alone */ }
  if (inParty() || (PT.host && PT.peer)) return;
  closePeer(); PT.host = true; PT.friend = null;
  const go = (fresh, tries = 0) => {   /* (the same code again a few times first: the server frees a just-closed one after a moment) */
    let c = store.get('fs-party-code', ''); if (fresh || !/^\d{6}$/.test(c)) { c = String(100000 + (crypto.getRandomValues(new Uint32Array(1))[0] % 900000)); store.set('fs-party-code', c); }
    PT.code = c; const peer = new WayPeer('fugio-party-' + c, WAY(!fresh)); PT.peer = peer;
    peer.on('open', () => {
      if (PT.peer !== peer) return;
      $('pQr').innerHTML = ''; partyCard();
      $('partyCode').hidden = false; $('partyCode').textContent = `CODE ${fmtCode(c)}`;
    });
    peer.on('connection', (conn) => {
      if (PT.conn && PT.conn.open) { conn.on('open', () => { conn.send({ t: 'full' }); setTimeout(() => conn.close(), 300); }); return; }
      PT.conn = conn; wire(conn);
    });
    peer.on('disconnected', () => { if (PT.peer === peer && !peer.destroyed) peer.reconnect(); });
    peer.on('error', (e) => { if (PT.peer !== peer) return; if (e.type === 'unavailable-id') { peer.destroy(); PT.peer = null; if (!fresh && tries < 4) setTimeout(() => { if (!PT.peer && PT.host && !inParty()) go(false, tries + 1); }, 1500); else go(true); } else if (!PT.friend) { pErr('Connection problem. Close this and open it again.'); if (/network|server|socket|browser/.test(e.type)) { try { peer.destroy(); } catch (x) {} PT.peer = null; PT.host = false; partyCard(); } } });
  };
  go(false);
}
// the joiner lost the link (not a "leave"): try the same code again quietly, every 3 s for a minute
function rejoin(code, n) { if (PT.friend || PT.byed || n > 8) { if (n > 8) toast('Could not reconnect. Join the party again.'); return; }
  if (n === 0) toast('Connection lost… reconnecting');
  libs().then(() => { if (PT.friend) return; closePeer(); PT.host = false; PT.code = code; const peer = new WayPeer(WAY()); PT.peer = peer;
    peer.on('error', () => { if (PT.peer === peer) { try { peer.destroy(); } catch (e) {} setTimeout(() => rejoin(code, n + 1), 3000); } });
    peer.on('open', () => { const conn = peer.connect('fugio-party-' + code, { reliable: true }); PT.conn = conn; wire(conn); conn.on('open', () => conn.send({ t: 'hello', name: myName, fun: myFun(myName), kit: myKit() })); setTimeout(() => { if (!PT.friend && PT.peer === peer) { try { peer.destroy(); } catch (e) {} rejoin(code, n + 1); } }, 15000); }); }).catch(() => setTimeout(() => rejoin(code, n + 1), 3000)); }
async function joinParty() { PT.byed = false;
  if (!readName()) { pErr('Type your name first.'); $('pName').focus(); return; }
  const code = $('pCode').value.replace(/\D/g, ''); if (code.length !== 6) { pErr("Type your friend's 6-number code."); return; }
  if (PT.host && code === PT.code) { pErr("That's your own code. Type your friend's code."); return; }
  pErr('Joining…'); try { await libs(); } catch (e) { /* without them the public servers do it alone */ }
  closePeer(); PT.host = false; PT.code = code; PT.friend = null; $('partyCode').hidden = true; partyCard();
  const peer = new WayPeer(WAY()); PT.peer = peer;
  let asleep = false; const wait = (t) => { if (PT.peer !== peer || PT.friend) return; pErr(t, true); if (!asleep) setTimeout(() => back('Your friend did not answer. Try again.'), 240000); asleep = true; };
  peer.on('waiting', () => wait('Waiting for your friend. Is Foxino Sports open on the other phone?'));
  const back = (msg) => { if (PT.peer !== peer || PT.friend) return; pErr(msg); try { peer.destroy(); } catch (e) {} PT.peer = null; PT.conn = null; startMine(); };   /* (it did not work: my own code again) */
  peer.on('error', (e) => { if (e.type === 'peer-unavailable') wait(`Nobody there yet. Is Foxino Sports open on the other phone? Check the numbers: ${code.slice(0, 3)} ${code.slice(3)}`); else back('Connection problem. Try again.'); });   /* (never "wrong code": his phone may only sleep. We go on calling for 4 minutes) */
  peer.on('open', () => { const conn = peer.connect('fugio-party-' + code, { reliable: true }); PT.conn = conn; wire(conn); conn.on('open', () => conn.send({ t: 'hello', name: myName, fun: myFun(myName), kit: myKit() })); setTimeout(() => { if (!asleep) back('Your friend did not answer. Try again.'); }, 32000); });
}
// the class code: the teacher's Mountain Bike race (its own join page: rider, waiting room, the race)
function joinClass() {
  const code = $('cCode').value.replace(/\D/g, ''); if (code.length !== 6) { pErr("Type the 6-number class code from your teacher's screen."); return; }
  const n = readName(); if (n) store.set('mtbc-name', n);
  sfx.click && sfx.click(); if (inParty()) { PT.byed = true; send({ t: 'bye' }); } closePeer();
  location.href = `/sports/mtbclass/?code=${code}`;
}
function wire(conn) {
  conn.on('name', (n) => { if (!PT.friend) return; PT.friend.name = PT.lastFriend = n; $('frName').textContent = n.toUpperCase(); });   /* (his typed name: only the direct line carries it) */
  conn.on('data', (m) => { PT.seen = performance.now(); if (m && typeof m === 'object') { if (LAG) setTimeout(() => onParty(m), LAG * (0.7 + Math.random() * 0.6)); else onParty(m); } });
  conn.on('open', () => { PT.seen = performance.now(); });
  conn.on('close', () => { if (PT.conn !== conn) return; const nm = PT.friend && PT.friend.name, was = !!PT.friend, joiner = !PT.host, code = PT.code; PT.conn = null; friendGone(nm ? `${esc(nm)} left the party` : '');
    if (was && joiner && !PT.byed && code) rejoin(code, 0); });
}
const LAG = +(new URLSearchParams(location.search).get('mplag') || 0);   // (tests: a slow link, both ways)
const send = (m) => { const go = () => { try { if (PT.conn && PT.conn.open) PT.conn.send(m); } catch (e) {} }; if (LAG) setTimeout(go, LAG * (0.7 + Math.random() * 0.6)); else go(); };
// (2026-11-25, multiplayer patch) a heartbeat: a link that stops carrying anything for 25 s (9 s until 24 Dec 2026: the line now comes back by itself) is treated as gone (WebRTC can take a long time to
// notice a phone that walked away); the joiner then quietly reconnects to the same party code for a minute
PT.seen = 0; setInterval(() => { if (!PT.conn || !PT.conn.open || !PT.friend) return; send({ t: 'ping' }); if (PT.seen && performance.now() - PT.seen > 25000) { try { PT.conn.close(); } catch (e) {} } }, 2000);
// the sport frames' match channel: frame → friend's frame; what comes before the friend's frame is up waits here
const MPB = { q: [], ready: -1 };
function mpToFrame(d) { try { $('frame').contentWindow.postMessage({ mpIn: d }, '*'); } catch (e) {} }
function mpLostToFrame() { try { $('frame').contentWindow && $('frame').contentWindow.postMessage({ mpLost: true }, '*'); } catch (e) {} }
async function friendArrived(f) {
  PT.friend = f; PT.lastFriend = f.name; PT.lastFun = f.fun; $('party').hidden = true; FRD.on = true; FRD.waveT = 0; ME.cheerT = 0; vib([30, 40, 60]); sfx.whistle && sfx.whistle();
  $('frTag').hidden = false; $('slot').hidden = true; $('frName').textContent = f.name.toUpperCase();
  if (!PT.host) { $('partyCode').hidden = false; $('partyCode').textContent = `PARTY ${PT.code.replace(/(\d{3})(\d{3})/, '$1 $2')}`; }
  toast(`🎉 ${esc(f.name)} joined the party!`);
  if (!FRD.fox) FRD.fox = await addFox(f.kit && Object.keys(f.kit).length ? f.kit : FRIEND_KIT); else FRD.fox.setKit(f.kit && Object.keys(f.kit).length ? f.kit : FRIEND_KIT);
  FRD.fox.root.position.set(SPOT.fr.x, footY(), SPOT.fr.z);
  renderMode();
}
function friendGone(msg) {
  PT.friend = null; mpLostToFrame(); MPB.q = []; FRD.on = false; $('frTag').hidden = true; $('slot').hidden = false; $('partyCode').hidden = !(PT.host && PT.peer);
  if (msg) toast(msg);
  if (!$('picker').hidden && $('acts').classList.contains('view')) closePicker();
  if (!$('game').hidden && RUN && RUN.list[RUN.i] === 'penalty') { /* (the sport goes on alone) */ }
  if (!PT.host) { closePeer(); $('partyCode').hidden = true; }
  if (!$('party').hidden) partyCard();
  if (RUN && RUN.i >= 0 && !$('result').hidden) showResult(RUN.i);   /* (2026-12-17 C3: a result card still waiting on the friend falls back to the solo card with NEXT) */
  renderMode();
}
function onParty(m) {
  if (m.t === 'full') { pErr('That party already has two players.'); return; }
  if (m.t === 'hello' && PT.host) { const f = { name: String(m.name || 'Friend').slice(0, 12), fun: isFun(m.fun) ? m.fun : '', kit: m.kit || {} }; send({ t: 'welcome', name: myName || 'Player', fun: myFun(myName), kit: myKit() }); friendArrived(f); return; }
  if (m.t === 'welcome' && !PT.host) { friendArrived({ name: String(m.name || 'Friend').slice(0, 12), fun: isFun(m.fun) ? m.fun : '', kit: m.kit || {} }); return; }
  if (m.t === 'ping') return;
  if (m.t === 'mp') { if (RUN && RUN.round === m.r && RUN.i === m.i && MPB.ready === m.i) mpToFrame(m.d); else if (!RUN || m.r >= RUN.round) MPB.q.push(m); return; }
  if (m.t === 'bye') { PT.byed = true; const nm = PT.friend && PT.friend.name; friendGone(nm ? `${esc(nm)} left the party` : ''); return; }
  if (m.t === 'pick' && !PT.host) { if (m.open) openPicker(m.sel, true); else closePicker(); return; }
  if (m.t === 'start' && !PT.host) { closePicker(); runList(m.list, m.round); return; }
  if (m.t === 'score') { if (RUN) { RUN.their[m.i] = m.r; if (RUN.waitTheirs === m.i) showResult(m.i); } return; }
  if (m.t === 'snow') { if (RUN && RUN.i === m.i) { try { $('frame').contentWindow.postMessage({ snowFriend: m.st, sport: m.sport, name: PT.friend ? PT.friend.name : '' }, '*'); } catch (e) {} } return; }
  if (m.t === 'next' && !PT.host) { if (RUN && RUN.i === m.i) nextSport(); return; }
  if (m.t === 'abort') { if (RUN) { stopList(); toast(`${esc(PT.friend ? PT.friend.name : 'Your friend')} left the game`); } return; }
}
$('slot').onclick = () => openParty();
$('cJoin').onclick = joinClass;
$('pJoin').onclick = joinParty;
$('pClose').onclick = () => { sfx.click && sfx.click(); $('party').hidden = true; };
for (const id of ['pCode', 'cCode']) $(id).addEventListener('input', (e) => { const d = e.target.value.replace(/\D/g, '').slice(0, 6); e.target.value = d.length > 3 ? d.slice(0, 3) + ' ' + d.slice(3) : d; });
$('frLeave').onclick = () => { sfx.click && sfx.click(); PT.byed = true; send({ t: 'bye' }); const h = PT.host; friendGone('You left the party'); if (h) { closePeer(); PT.host = false; $('partyCode').hidden = true; } };
$('meTag').onclick = () => { openParty(); setTimeout(() => $('pName').focus(), 50); };
function renderMode() {
  const b = $('playBtn');
  if (inParty()) {
    $('modeLine').textContent = `PARTY · you and ${PT.friend.name}`;
    if (PT.host) { b.classList.remove('waiting'); b.firstChild.textContent = 'PLAY'; b.disabled = false; }
    else { b.classList.add('waiting'); b.firstChild.textContent = `${PT.friend.name.toUpperCase()} CHOOSES…`; b.disabled = true; }
  } else { $('modeLine').textContent = 'SOLO · against Rob'; b.classList.remove('waiting'); b.firstChild.textContent = 'PLAY'; b.disabled = false; }
}

// ---------- choose the sports ----------
let SEL = (store.get('sports-sel', null) || ['halfpipe', 'paddling']).filter((id) => ACTS.some((a) => a.id === id));
if (!SEL.length) SEL = ACTS.map((a) => a.id);
// (2026-11-30, Michal: "remove the deutch": English only again; the German packages are archived in Foxino/Foxino Sports/Archive)
function renderPicker(view) {
  $('acts').classList.toggle('view', !!view);
  $('acts').classList.toggle('two', ACTS.length === 4); $('acts').classList.toggle('five', ACTS.length === 5);   // (five: 3 + 2 centred on a phone)
  $('acts').innerHTML = ACTS.map((a) => { const i = SEL.indexOf(a.id); return `<button class="act${i >= 0 ? ' on' : ''}" type="button" data-id="${a.id}"><span class="pic" style="background-image:url('${a.pic}')"></span><span class="tag">${a.tag}</span>${a.snow ? '<span class="new">NEW</span>' : ''}${i >= 0 && SEL.length > 1 ? `<span class="num">${ordinal(i)}</span>` : ''}<span class="tick">✓</span><span class="nm">${a.name}</span></button>`; }).join('');
  $('pickPlay').disabled = !SEL.length;
  $('pickPlay').hidden = !!view; $('pickBack').hidden = !!view;
  $('pickSub').textContent = view ? `${PT.friend ? PT.friend.name : 'Your friend'} is choosing the sports…` : SEL.length ? 'Tap to pick · tap again to drop · they are played one after another' : 'Pick at least one sport';
}
const ordinal = (i) => ['1ST', '2ND', '3RD'][i] || `${i + 1}TH`;
function openPicker(sel, view) { if (sel) SEL = sel.filter((id) => ACTS.some((x) => x.id === id)); renderPicker(view); $('picker').hidden = false; }
function closePicker() { $('picker').hidden = true; }
$('playBtn').onclick = () => { unlock(); if (!leader()) return; sfx.click && sfx.click(); vib(20); openPicker(null, false); send({ t: 'pick', open: true, sel: SEL }); };
$('acts').addEventListener('click', (e) => {
  const b = e.target.closest('.act'); if (!b || $('acts').classList.contains('view')) return;
  const id = b.dataset.id, i = SEL.indexOf(id);
  if (i >= 0) SEL.splice(i, 1); else { SEL.push(id); SEL.sort((x, y) => ACTS.findIndex((a) => a.id === x) - ACTS.findIndex((a) => a.id === y)); }
  store.set('sports-sel', SEL); sfx.pick && sfx.pick(); vib(15); renderPicker(false); send({ t: 'pick', open: true, sel: SEL });
});
$('pickBack').onclick = () => { sfx.click && sfx.click(); closePicker(); send({ t: 'pick', open: false }); };
$('pickPlay').onclick = () => {
  if (!SEL.length) return; unlock(); sfx.whistle && sfx.whistle(); vib([20, 30, 40]);
  closePicker(); PT.round++;
  const list = SEL.slice(); if (inParty()) send({ t: 'start', list, round: PT.round });
  runList(list, PT.round);
};

// ---------- playing the chosen sports one after another ----------
let RUN = null;
function runList(list, round) {
  MPB.q = MPB.q.filter((m) => m.r === round); RUN = { list, round, i: -1, mine: [], their: [], waitTheirs: -1 };
  $('game').hidden = false; nextSport();
}
function srcFor(id, i) {
  const mp = inParty() ? `&mp=${PT.host ? 'host' : 'join'}&name=${encodeURIComponent(myName || 'Player')}&fname=${encodeURIComponent(PT.friend.name)}&mpr=${RUN.round}&mpi=${i}&mps=${encodeURIComponent(PT.code || '')}` : '';   /* (2026-11-26, R2: mps = the party code: a shared seed, e.g. the same random Snowboard course on both phones) */
  if (id === 'penalty') return '/penalty/?list=1' + mp;
  if (id === 'tennis') return 'tennis/?list=1' + mp;
  if (id === 'streetball') return 'streetball/?list=1' + mp;
  if (isSnow(id)) return `snow/index.html?sport=${id}&list=1${inParty() ? '&party=1' : ''}${mp}`;
  return 'about:blank';
}
function nextSport() {
  if (!RUN) return;
  RUN.i++; RUN.waitOver = false; clearTimeout(RUN.waitT); $('result').hidden = true;
  if (RUN.i >= RUN.list.length) { stopList(); return; }
  const id = RUN.list[RUN.i]; MPB.ready = -1; MPB.q = MPB.q.filter((m) => m.r === RUN.round && m.i >= RUN.i);
  $('game').hidden = false; $('frame').src = srcFor(id, RUN.i);
}
function stopList() { RUN = null; $('frame').src = 'about:blank'; $('game').hidden = true; $('result').hidden = true; renderMode(); }
addEventListener('message', (e) => {
  const m = e.data; if (!m || typeof m !== 'object' || !RUN || e.source !== $('frame').contentWindow) return;
  if (m.fugio === 'leave') { send({ t: 'abort' }); stopList(); return; }
  const i = RUN.i, id = RUN.list[i];
  if (m.mpHello) { MPB.ready = i; const keep = []; for (const q of MPB.q) { if (q.r === RUN.round && q.i === i) mpToFrame(q.d); else keep.push(q); } MPB.q = keep; if (!inParty()) mpLostToFrame(); return; }
  if ('mp' in m) { if (inParty()) send({ t: 'mp', r: RUN.round, i, d: m.mp }); return; }
  if (m.fs === 'finished' && id === 'penalty') { const r = { goals: m.goals, of: m.of || 10, stars: m.stars, shootout: !!m.shootout, vs: m.vs, won: !!m.won, how: m.how };   /* (2026-11-26: Penalties is a real shootout: my side's goals, theirs, who won) */ RUN.mine[i] = r; if (inParty()) send({ t: 'score', i, r }); setTimeout(() => showResult(i), 2600); }
  if (m.fb === 'finished' && id === 'streetball') { const r = { goals: m.score[0], vs: m.score[1], won: !!m.won }; RUN.mine[i] = r; if (inParty()) send({ t: 'score', i, r }); setTimeout(() => showResult(i), 2600); }
  // the snow sports: the result, and the live state for the friend (relayed over the party link)
  if (m.snow === 'state' && isSnow(id) && m.sport === id) { if (inParty()) send({ t: 'snow', i, sport: m.sport, st: m.st }); return; }
  if (m.fsnow === 'finished' && isSnow(id)) { const r = { score: m.score, shown: m.shown, unit: m.unit, better: m.better, medal: m.medal, right: m.right, asked: m.asked }; RUN.mine[i] = r; if (inParty()) send({ t: 'score', i, r }); setTimeout(() => showResult(i), 2400); }
  if (m.ft === 'finished' && id === 'tennis') { const r = { won: !!m.won, games: m.games, friend: !!m.friend }; RUN.mine[i] = r; setTimeout(() => showResult(i), 2600); }
});
function showResult(i) {
  if (!RUN || RUN.i !== i) return;
  // (2026-12-15, Michal: "remove this if there is leaderboard before") every sport now ends on its own podium and leaderboard, so playing alone
  // the lobby's "After N games" medal screen is skipped: the medal points still count; then the next sport, or straight back to the stadium.
  // With a friend it stays (it compares the two of you and waits for the friend).
  if (!inParty()) { const id0 = RUN.list[i]; scoreGame(`${RUN.round}:${i}`, id0, RUN.mine[i] || {}, RUN.their[i], false, isSnow(id0));
    if (i >= RUN.list.length - 1) { stopList(); ME.cheerT = 0; } else nextSport(); return; }
  const id = RUN.list[i], r = RUN.mine[i] || {}, last = i >= RUN.list.length - 1, fname = PT.friend ? PT.friend.name : PT.lastFriend || 'Friend';
  let body = '';
  if (id === 'penalty' && r.shootout) {   // (2026-11-26: a real shootout: the result is the same on both phones, no waiting)
    const them = inParty() ? esc(fname) : 'Rob', tb = r.how === 'right' ? ' on right answers' : r.how === 'time' ? ' on faster answers' : '';
    body = `<p class="kick">PENALTIES · SHOOTOUT</p><h2>${r.won ? 'You win!' : `${them} wins!`}</h2><div class="vs"><div class="who${r.won ? ' win' : ''}"><b>${r.goals}</b><span>YOU</span></div><b>–</b><div class="who${!r.won ? ' win' : ''}"><b>${r.vs}</b><span>${them.toUpperCase()}</span></div></div><p class="line">${r.goals}–${r.vs} on penalties${tb} · ${'⭐'.repeat(r.stars || 1)}</p>`;
  } else if (id === 'penalty') {
    const th = RUN.their[i];
    if (inParty() && !th) { RUN.waitTheirs = i; body = `<p class="kick">PENALTIES</p><h2>${r.goals} / ${r.of}</h2><p class="line">Waiting for ${esc(fname)} to finish…</p>`; }
    else if (th) { const win = r.goals > th.goals, draw = r.goals === th.goals;
      body = `<p class="kick">PENALTIES</p><h2>${draw ? "It's a draw!" : win ? 'You win!' : `${esc(fname)} wins!`}</h2><div class="vs"><div class="who${win ? ' win' : ''}"><b>${r.goals}</b><span>YOU</span></div><b>–</b><div class="who${!win && !draw ? ' win' : ''}"><b>${th.goals}</b><span>${esc(fname.toUpperCase())}</span></div></div>`; }
    else body = `<p class="kick">PENALTIES</p><h2>${r.goals} / ${r.of} points</h2><p class="line">${'⭐'.repeat(r.stars || 1)}</p>`;
  } else if (id === 'streetball') {
    const th = RUN.their[i];
    if (inParty() && !th) { RUN.waitTheirs = i; body = `<p class="kick">STREETBALL</p><h2>${r.goals} – ${r.vs}</h2><p class="line">Waiting for ${esc(fname)} to finish…</p>`; }
    else if (th && inParty()) { const win = r.goals > r.vs, draw = r.goals === r.vs;   /* (2026-11-25: 1 on 1 against each other: one score) */
      body = `<p class="kick">STREETBALL · 1 ON 1</p><h2>${draw ? "It's a draw!" : win ? 'You win!' : `${esc(fname)} wins!`}</h2><div class="vs"><div class="who${win ? ' win' : ''}"><b>${r.goals}</b><span>YOU</span></div><b>–</b><div class="who${!win && !draw ? ' win' : ''}"><b>${r.vs}</b><span>${esc(fname.toUpperCase())}</span></div></div><p class="line">baskets</p>`; }
    else if (th) { const md = r.goals - r.vs, td = th.goals - th.vs, win = md > td, draw = md === td;
      body = `<p class="kick">STREETBALL · against Rob</p><h2>${draw ? "It's a draw!" : win ? 'You win!' : `${esc(fname)} wins!`}</h2><div class="vs"><div class="who${win ? ' win' : ''}"><b>${r.goals}–${r.vs}</b><span>YOU</span></div><b>·</b><div class="who${!win && !draw ? ' win' : ''}"><b>${th.goals}–${th.vs}</b><span>${esc(fname.toUpperCase())}</span></div></div>`; }
    else body = `<p class="kick">STREETBALL</p><h2>${r.won ? 'You beat Rob!' : 'Rob won this time'}</h2><div class="vs"><div class="who${r.won ? ' win' : ''}"><b>${r.goals}</b><span>YOU</span></div><b>–</b><div class="who${!r.won ? ' win' : ''}"><b>${r.vs}</b><span>ROB</span></div></div><p class="line">baskets</p>`;
  } else if (isSnow(id)) {
    const A = ACTS.find((a) => a.id === id), th = RUN.their[i], MED = ['', '🥉 ', '🥈 ', '🥇 '];
    if (inParty() && !th) { RUN.waitTheirs = i; body = `<p class="kick">${esc(A.name.toUpperCase())}</p><h2>${esc(r.shown)} <small>${esc(r.unit)}</small></h2><p class="line">Waiting for ${esc(fname)} to finish…</p>`; }
    else if (th) { const better = r.better === 'low' ? r.score < th.score : r.score > th.score, draw = r.score === th.score;
      body = `<p class="kick">${esc(A.name.toUpperCase())}</p><h2>${draw ? "It's a draw!" : better ? `You beat ${esc(fname)}!` : `${esc(fname)} beat you`}</h2><div class="vs"><div class="who${better ? ' win' : ''}"><b>${esc(r.shown)}</b><span>YOU</span></div><b>·</b><div class="who${!better && !draw ? ' win' : ''}"><b>${esc(th.shown)}</b><span>${esc(fname.toUpperCase())}</span></div></div><p class="line">${esc(r.unit)}</p>`; }
    else body = `<p class="kick">${esc(A.name.toUpperCase())}</p><h2>${MED[r.medal || 0]}${esc(r.shown)} <small>${esc(r.unit)}</small></h2><p class="line">${r.right ?? 0} of ${r.asked ?? 0} right</p>`;
  } else {
    const g = r.games || [0, 0];
    body = `<p class="kick">TENNIS</p><h2>${r.won ? (r.friend ? 'You win!' : 'You beat Rob!') : r.friend ? `${esc(fname)} wins!` : 'Rob won this time'}</h2><div class="vs"><div class="who${r.won ? ' win' : ''}"><b>${g[0]}</b><span>YOU</span></div><b>–</b><div class="who${!r.won ? ' win' : ''}"><b>${g[1]}</b><span>${esc((r.friend ? fname : 'ROB').toUpperCase())}</span></div></div><p class="line">games</p>`;
  }
  if (RUN.waitTheirs === i && !(inParty() && !RUN.their[i])) RUN.waitTheirs = -1;
  let btns;
  if (last) {
    const sum = RUN.list.map((sid, k) => { const x = RUN.mine[k] || {}; return `<li><span>${ACTS.find((a) => a.id === sid).name}</span><em>${sid === 'penalty' ? (x.shootout ? `${x.goals ?? '–'}–${x.vs ?? '–'} ${x.won ? 'won' : 'lost'}` : `${x.goals ?? '–'} points`) : sid === 'streetball' ? `${x.goals ?? '–'}–${x.vs ?? '–'}` : isSnow(sid) ? `${x.shown ?? '–'} ${x.unit || ''}` : x.won ? 'WON' : 'lost'}</em></li>`; }).join('');
    void sum; btns = `<div class="btns"><button class="big" type="button" id="rDone">BACK TO THE STADIUM</button></div>`;   /* (the leaderboard above shows every game now) */
  } else if (inParty() && PT.host && id !== 'tennis' && !RUN.their[i] && !RUN.waitOver) { btns = `<p class="line">NEXT comes when ${esc(fname)} has finished…</p>`; clearTimeout(RUN.waitT); RUN.waitT = setTimeout(() => { if (RUN && RUN.i === i && !RUN.their[i]) { RUN.waitOver = true; showResult(i); } }, 45000); }   /* (2026-11-25: never pull the friend out of a sport they are still playing) */
  else if (!inParty() || PT.host) btns = `<div class="btns"><button class="big" type="button" id="rNext">NEXT: ${ACTS.find((a) => a.id === RUN.list[i + 1]).name.toUpperCase()} ›</button></div>`;
  else if (RUN.waitOver) btns = `<div class="btns"><button class="big" type="button" id="rNext">NEXT: ${ACTS.find((a) => a.id === RUN.list[i + 1]).name.toUpperCase()} ›</button></div>`;
  else { btns = `<p class="line">Waiting for ${esc(fname)}…</p>`; clearTimeout(RUN.waitT); RUN.waitT = setTimeout(() => { if (RUN && RUN.i === i) { RUN.waitOver = true; showResult(i); } }, 45000); }   /* (2026-12-17 C3: the guest: if the host never finishes or never taps NEXT, after 45 s it may go on alone) */
  // (2026-11-30, Michal: "3 standing podium after each game played, nothing saved") this game's medal points, then the standings screen:
  // the podium in front of the maps of the sports played (top half), the leaderboard with this game's result over it (bottom half)
  const pts = scoreGame(`${RUN.round}:${i}`, id, r, RUN.their[i], inParty(), isSnow(id));
  renderPodium($('pod'), { party: inParty(), myName, fname, ffun: (PT.friend && PT.friend.fun) || PT.lastFun, game: body, btns, waiting: !pts }); $('result').classList.add('podon'); $('result').hidden = false;
  if ($('frame').src !== 'about:blank' && !/about:blank/.test($('frame').src)) $('frame').src = 'about:blank';   /* (the finished sport stops drawing behind the podium: the phone only draws the podium's 3D players) */
  if ((id === 'penalty' && !r.shootout && (r.stars || 0) >= 2) || r.won || (r.medal || 0) >= 2) { sfx.cheer && sfx.cheer(); vib([30, 40, 60]); }
  const n = $('rNext'); if (n) n.onclick = () => { sfx.click && sfx.click(); send({ t: 'next', i: RUN.i }); nextSport(); };
  const d = $('rDone'); if (d) d.onclick = () => { sfx.click && sfx.click(); stopList(); ME.cheerT = 0; };
}

// ---------- leave ----------
$('leaveBtn').onclick = () => { sfx.click && sfx.click(); send({ t: 'bye' }); closePeer(); if (window.parent !== window) window.parent.postMessage({ fugio: 'leave' }, '*'); else location.href = '/'; };

// ---------- start ----------
(async () => {
  resize();
  const bar = (p, t) => { $('loadBar').style.width = `${p}%`; if (t) $('loadTxt').textContent = t; };
  bar(20, 'Opening the stadium…');
  paintedSky(scene, WINTER_SKY, { yaw: 0.5, envRenderer: renderer, base: 0.34, span: 1.05, gold: { tint: 1.6, sun: [-0.18, 0.1, -1] } });   // (v2: higher up the picture: the aurora shows) scene.environmentIntensity = 0.3;
  try { stadium = await makeWinterPlaza(scene); if (stadium.podium) { dressPlatform(platMe, stadium.podium, 0xffd84a); dressPlatform(platFr, stadium.podium, 0x6fe2ff); } } catch (e) { console.warn('winter plaza', e); }
  bar(65, 'Foxino is on his way…');
  try { ME.fox = await addFox(myKit()); } catch (e) { console.warn('foxino', e); }
  ball = makeBall(); ball.castShadow = true; ball.position.set(SPOT.me.x - 0.55, FLOOR + 0.105, SPOT.me.z + 0.35); scene.add(ball);
  bar(100, 'Ready!'); mountQuality(document.body, { top: true, picked: QL.auto ? QL.level : '', ultra: 'menu' });
  requestAnimationFrame(frame);
  warmAll(renderer, scene, camera, { text: (t) => bar(100, t), states: postStates(renderer, POSTFX.GFX, () => POSTFX.target()), draw: () => POSTFX.draw(scene, camera, camera.position.distanceTo(SPOT.me)) }).catch((e) => console.warn('warm', e)).then(() => $('loading').classList.add('gone'));   /* (2026-12-03: the plaza is drawn once whole behind the loading screen) */
  renderMode();
  const jc = (new URLSearchParams(location.search).get('join') || '').replace(/\D/g, '');
  if (jc.length === 6) openParty(jc);
  window.LOBBY = { PT, ME, FRD, get RUN() { return RUN; }, SEL, renderer, POSTFX, scene, camera, get stadium() { return stadium; } };
})();
