// podium3d.js — the standings podium's players as 3D models (2026-11-30, Michal: "make it 3D models the characters standing on that ... Make the
// rob bigger ... take time on the skeleton"). One transparent three.js canvas over the podium screen; each player stands on their block (the
// block tops come from the podium picture's box, so they line up with the 2D podium now and with the Blender one later), turned a little to
// the middle. The winner cheers with both arms up, 2nd claps, 3rd waves; everyone breathes. The arms are aimed in world space, so it works
// whatever axes Tripo's Mixamo bones have. If a model can't load, the 2D picture of that player stays.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';

const DIR = new URLSearchParams(location.search).get('pod3ddir') || 'art/podium/3d/';   // (tests: ?pod3ddir=/_local/pod3dtest/ with stand-in models)
// the models per player, and their height on the podium in "Foxino units" (Michal: "make the rob bigger")
export const CAST = { me: { f: 'foxino', h: 1 }, friend: { f: 'stela', h: 1 }, rob: { f: 'rob', h: 1.25 }, pix: { f: 'pix', h: 1.02 }, stela: { f: 'stela', h: 1 }, gummy: { f: 'gummy', h: 1.18 } };
const SPOT = { p1: { x: 0.5, top: 0.065, k: 1, yaw: 0 }, p2: { x: 0.17, top: 0.255, k: 0.95, yaw: 0.32 }, p3: { x: 0.83, top: 0.335, k: 0.91, yaw: -0.32 } };   // (the block tops on the podium picture, as in lobby.css)
const cache = {}, loader = new GLTFLoader();   // (the winter cast files have 1K textures, no mesh compression: no decoder needed)
const load = (f) => cache[f] || (cache[f] = loader.loadAsync(`${DIR}${f}.glb?v=1`).catch(() => null));
let R = null, scene = null, cam = null, raf = 0, P = [], host = null, last = 0;

function setup() {
  if (R) return; R = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' }); R.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.05; R.outputColorSpace = THREE.SRGBColorSpace; R.setClearColor(0x000000, 0);
  R.domElement.className = 'pod-3d'; scene = new THREE.Scene(); cam = new THREE.OrthographicCamera(0, 1, 0, -1, -2000, 2000); cam.position.z = 1000;
  scene.add(new THREE.HemisphereLight(0xe8eeff, 0x6c5a9a, 1.5)); const key = new THREE.DirectionalLight(0xfff1dc, 2.4); key.position.set(-300, 600, 800); scene.add(key); const rim = new THREE.DirectionalLight(0x9ab8ff, 1.2); rim.position.set(400, 300, -500); scene.add(rim);
}
// a player model: scaled to a height in px, feet at the block top, with its bones ready to pose
function cloneSkinned(src) {   // (a skinned model's copy with its own skeleton, so two players can share one model)
  const c = src.clone(true), map = new Map(), par = (a, b) => { map.set(a, b); for (let i = 0; i < a.children.length; i++) par(a.children[i], b.children[i]); }; par(src, c);
  src.traverse((a) => { if (!a.isSkinnedMesh) return; const b = map.get(a), sk = a.skeleton.clone(); sk.bones = a.skeleton.bones.map((bn) => map.get(bn)); b.bind(sk, a.bindMatrix); }); return c;
}
function rig(o, hPx) {
  o.scale.setScalar(1); o.position.set(0, 0, 0); o.rotation.set(0, -Math.PI / 2, 0); o.updateMatrixWorld(true);   // (the Tripo winter cast faces +X in its files: turned to face the camera)
  const bb = new THREE.Box3().setFromObject(o), sc = hPx / Math.max(1e-3, bb.max.y - bb.min.y), g = new THREE.Group(); o.scale.setScalar(sc); o.position.set(-(bb.min.x + bb.max.x) / 2 * sc, -bb.min.y * sc, -(bb.min.z + bb.max.z) / 2 * sc); g.add(o);
  const bones = {}; o.traverse((m) => { if (m.isMesh) m.frustumCulled = false; if (m.isBone) { const k = m.name.replace(/^mixamorig[:_]?/i, ''); if (!bones[k]) bones[k] = m; } });
  const rest = {}; for (const [k, b] of Object.entries(bones)) rest[k] = b.quaternion.clone(); return { g, o, bones, rest, aspect: (bb.max.x - bb.min.x) / Math.max(1e-3, bb.max.y - bb.min.y) };
}
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _q = new THREE.Quaternion(), _p = new THREE.Quaternion(), _w = new THREE.Quaternion(), _e = new THREE.Euler();
function aim(C, k, dir, amt = 1) { const b = C.bones[k]; if (!b || !b.children.length) return; C.g.updateMatrixWorld(true);
  b.getWorldPosition(_a); b.children[0].getWorldPosition(_b); const cur = _b.sub(_a).normalize(), t = dir.clone().applyQuaternion(C.g.quaternion).normalize();
  b.getWorldQuaternion(_w); b.parent.getWorldQuaternion(_p).invert(); const want = _p.multiply(_q.setFromUnitVectors(cur, t).multiply(_w)); b.quaternion.slerp(want, amt); }
const tw = (C, k, x, y, z) => { const b = C.bones[k]; if (b) b.quaternion.copy(C.rest[k]).multiply(_q.setFromEuler(_e.set(x, y, z))); };
function pose(C, role, t) {
  for (const [k, b] of Object.entries(C.bones)) b.quaternion.copy(C.rest[k]);
  const br = Math.sin(t * 2 + C.ph); tw(C, 'Spine', 0.02 * br, 0, 0); tw(C, 'Spine2', 0.015 * br, 0, 0); tw(C, 'Head', -0.03 * br, 0.12 * Math.sin(t * 0.6 + C.ph), 0.04 * Math.sin(t * 0.9 + C.ph));
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  if (role === 'p1') { const w = Math.sin(t * 5 + C.ph); aim(C, 'LeftArm', V(0.42 + 0.12 * w, 0.9, 0.12)); aim(C, 'RightArm', V(-0.42 + 0.12 * w, 0.9, 0.12)); aim(C, 'LeftForeArm', V(0.3 + 0.2 * w, 1, 0.1)); aim(C, 'RightForeArm', V(-0.3 + 0.2 * w, 1, 0.1)); C.g.position.y = C.y0 + Math.max(0, Math.sin(t * 5 + C.ph)) * C.h * 0.025; }
  else if (role === 'p2') { const c = Math.max(0, Math.sin(t * 7 + C.ph)); aim(C, 'LeftArm', V(0.35, -0.55, 0.75)); aim(C, 'RightArm', V(-0.35, -0.55, 0.75)); aim(C, 'LeftForeArm', V(-0.35 - 0.35 * c, 0.35, 0.7)); aim(C, 'RightForeArm', V(0.35 + 0.35 * c, 0.35, 0.7)); }
  else { const w = Math.sin(t * 6 + C.ph); aim(C, C.flip ? 'LeftArm' : 'RightArm', V(C.flip ? 0.55 : -0.55, 0.85, 0.1)); aim(C, C.flip ? 'LeftForeArm' : 'RightForeArm', V((C.flip ? 1 : -1) * (0.25 + 0.35 * w), 1, 0.15)); }
}
function layout() {
  const base = host && host.querySelector('.pod-base'), pod = host && host.querySelector('.pod'); if (!base || !pod) return;
  const W = pod.clientWidth, H = pod.clientHeight, b = base.getBoundingClientRect(), o = pod.getBoundingClientRect();
  if (R.domElement.width !== Math.round(W * R.getPixelRatio()) || R.domElement.height !== Math.round(H * R.getPixelRatio())) R.setSize(W, H, false);
  R.domElement.style.width = W + 'px'; R.domElement.style.height = H + 'px'; cam.left = 0; cam.right = W; cam.top = 0; cam.bottom = -H; cam.updateProjectionMatrix();
  // one size for everyone (Rob 1.25× the others, Michal: "make the rob bigger"): as big as fits, with nobody (posed, arms in) wider than 40% of the podium
  let u = b.height * 0.8; for (const C of P) u = Math.min(u, b.width * 0.4 / (Math.max(0.3, C.aspect0 || 0.6) * 0.82 * C.hk));
  for (const C of P) { const s = SPOT[C.role], h = u * C.hk * s.k, hw = (C.aspect0 || 0.6) * 0.82 * h / 2, x = Math.max(hw + 4, Math.min(W - hw - 4, b.left - o.left + b.width * s.x)), y = b.top - o.top + b.height * s.top;
    if (Math.abs(C.hPx - h) > 0.5) { const keep = C.g.parent; scene.remove(C.g); const n = rig(C.src, h); Object.assign(C, n, { hPx: h }); if (keep) scene.add(C.g); }
    C.g.position.set(x, -y, 0); C.y0 = -y; C.h = h; C.g.rotation.set(0.06, s.yaw, 0); }
}
function tick(now) {
  raf = 0; if (!host || !host.isConnected || host.closest('[hidden]')) return; const t = now / 1000; if (now - last > 250) { layout(); last = now; }
  for (const C of P) pose(C, C.role, t); R.render(scene, cam); raf = requestAnimationFrame(tick);
}
// the players in their spots: rows = [{ w: 'me' | 'rob' | ... }, ...] in podium order (1st, 2nd, 3rd)
export async function mountPodium3D(h, rows) {
  setup(); host = h; const pod = h.querySelector('.pod'); if (!pod) return false;
  const want = rows.slice(0, 3).map((x, i) => ({ who: x.w, role: ['p1', 'p2', 'p3'][i], c: CAST[x.w] || CAST.pix }));
  const gl = await Promise.all(want.map((x) => load(x.c.f))); if (gl.some((g) => !g) || host !== h || !pod.isConnected) return false;
  for (const C of P) scene.remove(C.g); P = [];
  want.forEach((x, i) => { const src = cloneSkinned(gl[i].scene); const C = Object.assign(rig(src, 100), { src, role: x.role, hk: x.c.h, hPx: 100, ph: i * 1.7, flip: x.role === 'p2' }); C.aspect0 = C.aspect; scene.add(C.g); P.push(C); });
  pod.insertBefore(R.domElement, pod.querySelector('.pod-act')); pod.classList.add('has3d'); last = 0; layout(); if (!raf) raf = requestAnimationFrame(tick); return true;
}
