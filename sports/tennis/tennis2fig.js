// TENNIS 2 · the players (Coder 3, 23 Dec 2026): Foxino (his football body, in the poster's tennis colours), a second Foxino in orange (a friend) and Rob the robot, each with a racket.
// Every figure is used the same way; their moves are the Blender lanes' (Foxino: models2/foxino-tennis.bin, Blender E; Rob: rob-tennis.glb, Blender C):
//   const f = await makeFox({ E, kit: 'violet' });   const r = await makeRobot({ E });
//   f.play('fore', { at, speed });   a move that ends by itself: then he goes back to the loop set with f.loop('side_L')
//   f.loop(name)                     what he does when nothing is played: ready, side_L, side_R, run, aim_fore, aim_back, bounce, win, sad, stand
//   f.hit(name)  -> { t, p }         when the strings meet the ball in that move, and where: metres from his root, he looks to +z
//   f.busy, f.t, f.name              the move that is playing; f.update(dt); f.root; f.head(out) f.hand(out) f.sweet(out) world places; f.racket
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadFoxino } from '/penalty/foxino-glb.js?v=3';
import { loadMoves, mend } from '/penalty/foxmoves.js?v=2';
import { applyToy, toyMaterial, paint } from '../toy/toykit.js?v=4';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, PI = Math.PI;
export const KITS = { violet: { shirt: '#ffffff', trim: '#8d3df0', shorts: '#ffffff', socks: '#ffffff', boots: '#a44cf2' }, orange: { shirt: '#ff8a2c', trim: '#ffffff', shorts: '#ffffff', socks: '#ffffff', boots: '#ff7d22' } };
const FRAME = { violet: [0x7d3ff0, 0xff8a2a], orange: [0xff7d22, 0x7d3ff0], robot: [0x1fc3cf, 0xff8a1c] };

// ---------- a racket: origin in the grip, head along +Y, strings facing z, its frame in the player's two colours. Blender G's racket.glb takes its place when it is there
const SWEET = 0.44; let RACKET = null;   // (metres from the grip to the middle of the strings; the loaded racket)
export function useRacket(gltf, low) { RACKET = gltf ? gltf.getObjectByName(low ? 'Racket_LOD1' : 'Racket') : null; }
export function makeRacket(kind) {
  if (RACKET) { const R = RACKET.clone(true), G = new THREE.Group(), c = FRAME[kind] || FRAME.violet; R.position.set(0, 0, 0); R.traverse((o) => { if (!o.isMesh) return; const k = /Shiny_([AB])/.exec(o.material.name); o.castShadow = true; o.material = toyMaterial(k ? 'shiny' : /Cloth/.test(o.material.name) ? 'cloth' : 'plastic', { vertexColors: !!o.geometry.attributes.color, ...(k ? { color: c[k[1] === 'A' ? 0 : 1] } : {}) }); }); G.add(R); G.name = 'racket'; G.userData = { sweet: 0.367, k: 1.22 }; return G; }
  const [a, b] = FRAME[kind] || FRAME.violet, G = new THREE.Group(), add = (g, c) => { const m = new THREE.Mesh(paint(g, c), toyMaterial('plastic', { vertexColors: true })); m.castShadow = true; G.add(m); }, at = (t) => V(Math.sin(t) * 0.125, SWEET - Math.cos(t) * 0.155, 0);
  const grip = new THREE.CylinderGeometry(0.02, 0.023, 0.2, 9); grip.translate(0, 0.02, 0); add(grip, 0x2a2350); add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 16 }, (_, i) => at(i / 16 * PI * 2)), true), 34, 0.0125, 7, true), a);
  for (const s of [-1, 1]) add(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(V(0, 0.11, 0), V(s * 0.02, 0.2, 0), V(s * 0.062, 0.305, 0)), 5, 0.0105, 6), b);
  add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 7 }, (_, i) => at(PI + (i - 3) * 0.2))), 10, 0.0145, 7), b);
  const P = [], I = [], strip = (x0, y0, x1, y1, w) => { const n = P.length / 3, dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy), nx = -dy / l * w, ny = dx / l * w; P.push(x0 + nx, y0 + ny, 0, x0 - nx, y0 - ny, 0, x1 - nx, y1 - ny, 0, x1 + nx, y1 + ny, 0); I.push(n, n + 1, n + 2, n, n + 2, n + 3); };
  for (let i = -4; i <= 4; i++) { const x = i * 0.026, h = 0.15 * Math.sqrt(Math.max(0, 1 - (x / 0.12) ** 2)); if (h > 0.02) strip(x, SWEET - h, x, SWEET + h, 0.0024); } for (let i = -5; i <= 5; i++) { const y = i * 0.027, w = 0.12 * Math.sqrt(Math.max(0, 1 - (y / 0.15) ** 2)); if (w > 0.02) strip(-w, SWEET + y, w, SWEET + y, 0.0024); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); sg.setIndex(I); const st = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ color: 0xfff6e0, side: THREE.DoubleSide })); st.userData.noCast = true; G.add(st); G.name = 'racket'; G.userData = { sweet: SWEET, k: 1 }; return G;
}
// what both kinds of players share: play, loop, the clock
function common(F, dur) {
  return Object.assign(F, { name: '', t: 0, base: 'ready', bt: Math.random(), speed: 1, hits: {}, dur, get busy() { return !!F.name; },
    play(n, o = {}) { F.name = n; F.t = o.at || 0; F.speed = o.speed || 1; F.k = o.k || (/fore|back|serve|smash|dive|reach|miss/.test(n) ? 34 : 14); F.end = dur(n); return F.end; },
    loop(n) { if (F.base !== n) { F.base = n; if (!/ready|side/.test(n)) F.bt = 0; } }, stop() { F.name = ''; }, hit(n) { return F.hits[n] || F.hits.fore; },
    sweet(o) { return o.set(0, F.racket.userData.sweet * F.racket.scale.x, 0).applyQuaternion(F.racket.quaternion).add(F.racket.position); },
    tick(dt) { F.bt += dt; if (F.name) { F.t += dt * F.speed; if (F.t >= F.end) { F.name = ''; F.bt = 0; } } } });
}

// ---------- Foxino
// his magenta fur turned to the poster's purple (hue about 308 to 270); orange, cream, mouth and kit keep their colours (Coder 2's, the same as in Penalties: penalty/pk2fox.js)
const st = (a, b, v) => sm((v - a) / (b - a));
function purple(img) {
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0); const I = g.getImageData(0, 0, c.width, c.height), d = I.data;
  for (let i = 0; i < d.length; i += 4) { const r = d[i], gr = d[i + 1], b = d[i + 2], mx = Math.max(r, gr, b), mn = Math.min(r, gr, b), D = mx - mn; if (D < 36 || gr !== mn) continue;
    const h = mx === r ? 360 + 60 * (gr - b) / D : 240 + 60 * (r - gr) / D, w = st(276, 290, h) * (1 - st(328, 344, h)); if (w <= 0) continue; const H = 268 + (h - 308) * 0.35, V2 = Math.min(255, mx * 1.16), S = Math.min(1, D / mx * 0.98), lo = V2 * (1 - S), R = lo + (V2 - lo) * Math.max(0, (H - 240) / 60);
    d[i] = r + (R - r) * w; d[i + 1] = gr + (lo - gr) * w; d[i + 2] = b + (V2 - b) * w; }
  g.putImageData(I, 0, 0); return c;
}
// what is left of his old tail: thin purple points behind the shorts, taken out of the mesh (Coder 2's, the same as in Penalties). Before the kit is painted: on the white kit it would take pieces of the shorts too
function noTailRest(fox, m, img) {
  const g = m.geometry, P = g.attributes.position, U = g.attributes.uv, I = g.index.array, D = img.getContext('2d').getImageData(0, 0, img.width, img.height).data, v = new THREE.Vector3(), W = [], keep = []; fox.root.updateMatrixWorld(true); const s = fox.root.scale.x;
  for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); m.applyBoneTransform(i, v); v.applyMatrix4(m.matrixWorld).sub(fox.root.position).divideScalar(s); W.push([v.x, v.y, v.z]); }
  for (let t = 0; t < I.length; t += 3) { const a = [I[t], I[t + 1], I[t + 2]], q = [0, 1, 2].map((k) => (W[a[0]][k] + W[a[1]][k] + W[a[2]][k]) / 3), u = (U.getX(a[0]) + U.getX(a[1]) + U.getX(a[2])) / 3, w = (U.getY(a[0]) + U.getY(a[1]) + U.getY(a[2])) / 3, i = (Math.floor(w * img.height) * img.width + Math.floor(u * img.width)) * 4;
    if (Math.abs(q[0]) < 0.062 && q[1] > 0.455 && q[1] < 0.54 && q[2] < -0.085 && D[i + 2] > D[i] * 0.9) continue; keep.push(...a); }
  g.setIndex(keep); return I.length / 3 - keep.length / 3;
}
let MOVES = null;
export async function makeFox({ E, kit = 'violet', size = 1.55 } = {}) {
  const fox = await loadFoxino(), root = new THREE.Group(), S = size / 1.3; root.name = 'fox-' + kit; root.add(fox.root); fox.root.scale.setScalar(S); smoothSkin(fox.root);
  fox.root.traverse((o) => { if (!o.isMesh) return; const a = o.material.map, t = new THREE.CanvasTexture(purple(a.image)); t.flipY = a.flipY; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapS = a.wrapS; t.wrapT = a.wrapT; o.material = toyMaterial('plastic', { map: t, own: true, kick: 0.5, cap: 0.07, rim: 0.2 }); o.castShadow = true; o.receiveShadow = false; noTailRest(fox, o, t.image); mend(o.geometry); });
  fox.setKit(KITS[kit]); E.scene.add(root); const racket = makeRacket(kit); E.scene.add(racket); const B = fox.bones;
  // his moves (Blender E, 19 of them): the player writes the bones and he stands on the ground by itself; the strings are where the list says at each hit (root at the origin, looking to +z)
  MOVES = MOVES || loadMoves(new URL('./models2/foxino-tennis.bin?v=1', import.meta.url).href); const MV = await MOVES, M = MV.on(fox), list = MV.list, row = (n) => (list[n] ? n : 'ready');
  const F = common({ root, racket, kind: 'fox', kit, bones: B, fox }, (n) => list[row(n)].T); Object.assign(F, {
    setKit(k) { F.kit = k; fox.setKit(KITS[k] || k); },
    // him at second t of a move; fade = seconds in which he glides over from what he did before
    show(n, t, dt = 0, fade = 0.12) { const m = list[row(n)]; M.set(row(n), m.loop ? t : Math.min(t, m.T), dt, fade); root.updateMatrixWorld(true); M.racket(racket); racket.scale.setScalar(size / 1.45 * racket.userData.k); racket.visible = root.visible; },
    update(dt) { F.tick(dt); F.show(F.name || F.base, F.name ? F.t : F.bt, dt, F.name ? 0.09 : 0.16); },
    ball(o) { return M.ball(o); },   // the ball in his hand or in the toss, in the world; null when he has none
    head(o) { return B.Head.getWorldPosition(o); }, hand(o) { return B.LeftHand.getWorldPosition(o); } });
  for (const n of ['fore', 'back', 'serve', 'smash', 'dive_R', 'dive_L']) F.hits[n] = { t: list[n].hit, p: V(...list[n].p) };
  F.show('ready', 0, 1, 0); return F;
}
// his football body has few triangles: one smooth normal wherever two faces meet at less than 75 degrees. The shape is not touched
function smoothSkin(root) {
  root.traverse((o) => { if (!o.isMesh || !o.geometry.index || o.userData.smooth) return; o.userData.smooth = 1; const g = o.geometry, P = g.attributes.position, I = g.index.array, at = new Map(), own = new Map(), fn = [], a = V(), b = V(), c = V(), id = (i) => `${Math.round(P.getX(i) * 4000)},${Math.round(P.getY(i) * 4000)},${Math.round(P.getZ(i) * 4000)}`;
    for (let t = 0; t < I.length; t += 3) { a.fromBufferAttribute(P, I[t]); b.fromBufferAttribute(P, I[t + 1]).sub(a); c.fromBufferAttribute(P, I[t + 2]).sub(a); const f = b.clone().cross(c); fn.push(f); for (let k = 0; k < 3; k++) { const q = id(I[t + k]); if (!at.has(q)) at.set(q, []); at.get(q).push(f); if (!own.has(I[t + k])) own.set(I[t + k], V()); own.get(I[t + k]).add(f); } }
    const N = new Float32Array(P.count * 3); for (const [i, f0] of own) { f0.normalize(); const s = V(); for (const f of at.get(id(i))) { const l = f.length(); if (l > 0 && f.dot(f0) / l > 0.26) s.add(f); } if (s.lengthSq() === 0) s.copy(f0); s.normalize(); N.set([s.x, s.y, s.z], i * 3); } g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); });
}

// ---------- Rob: Blender C's tennis Rob (sports/models/rob2/rob-tennis.glb + .json): one skin in three levels of detail, six faces, all his moves as clips with the moment and the place of each hit.
// The names here are the same as Foxino's; his own are tn_<name>
const RKIND = { M_ToyShiny: 'shiny', M_ToyMetal: 'metal', M_Toy: 'plastic', M_ToyCloth: 'cloth', M_ToyGlow: 'glow' }, RNAME = { win: 'cheer', bounce: 'ready', smash: 'smash' };
export async function makeRobot({ E, size = 1.72, low = false, gltf } = {}) {
  const DIR = '/sports/models/rob2/rob-tennis', [J, g] = await Promise.all([fetch(`${DIR}.json?v=2`).then((r) => r.json()), gltf.loadAsync(`${DIR}.glb?v=2`)]), root = new THREE.Group(), S = size / J.size.head_top; root.name = 'robot'; g.scene.scale.setScalar(S); root.add(g.scene); E.scene.add(root); const racket = makeRacket('robot'); E.scene.add(racket);
  // parts: three levels of detail and the faces
  const N = {}, L = [[], [], []], FACE = {}, mats = {}; g.scene.traverse((o) => { if (o.name) N[o.name] = o; }); const part = (o) => { for (let p = o; p && p !== root; p = p.parent) if (/^(Body|Screen|Hatch|Heart|Face)/.test(p.name)) return p.name; return ''; };
  g.scene.traverse((o) => { if (!o.isMesh) return; const n = part(o), f = /^Face_([a-z]+)/.exec(n), l = +(/_LOD(\d)/.exec(n) || [0, 0])[1], k = RKIND[o.material.name] || 'plastic'; o.material = mats[k] || (mats[k] = toyMaterial(k, { vertexColors: true, keep: 1, kick: 0.4 })); o.frustumCulled = false; o.receiveShadow = false; o.castShadow = /^Body/.test(n); if (f) { o.visible = false; (FACE[f[1]] = FACE[f[1]] || []).push(o); } else L[l].push(o); });
  let lod = -1, face = '', blink = 2; const setLod = (k) => { if (k !== lod) { lod = k; L.forEach((a, i) => { for (const o of a) o.visible = i === k; }); } }, setFace = (f) => { if (f !== face && FACE[f]) { for (const k in FACE) for (const o of FACE[k]) o.visible = k === f; face = f; } }; setLod(0); setFace('happy');
  // the clips, read by hand: every joint glides from where it was
  const clips = {}; for (const c of g.animations) clips[c.name] = { len: (J.clips[c.name] || {}).length || c.duration, loop: !!(J.clips[c.name] || {}).loop, i: J.clips[c.name] || {}, tr: c.tracks.map((t) => { const [n, p] = t.name.split('.'); return { o: N[n], q: p === 'quaternion', f: t.createInterpolant(), s: p === 'scale' }; }).filter((t) => t.o && !t.s) };
  const of = (n) => (clips['tn_' + (RNAME[n] || n)] ? 'tn_' + (RNAME[n] || n) : 'tn_ready'), bones = J.bones.map((n) => N[n]).filter(Boolean), was = bones.map((b) => ({ q: b.quaternion.clone(), p: b.position.clone() })), v = V();
  const F = common({ root, racket, kind: 'rob', bones: N }, (n) => clips[of(n)].len); Object.assign(F, { setKit() {}, clips,
    pose(name, t, k, dt) {
      const a = k === Infinity ? 1 : 1 - Math.exp(-k * dt), c = clips[of(name)]; t = c.loop ? ((t % c.len) + c.len) % c.len : cl(t, 0, c.len - 1e-3); for (const r of c.tr) { const x = r.f.evaluate(t); if (r.q) r.o.quaternion.fromArray(x).normalize(); else r.o.position.fromArray(x); }
      bones.forEach((b, i) => { const w = was[i]; if (a < 1) { b.quaternion.copy(w.q.slerp(b.quaternion, a)); b.position.copy(w.p.lerp(b.position, a)); } w.q.copy(b.quaternion); w.p.copy(b.position); });
      root.updateMatrixWorld(true); N.RacketR.getWorldPosition(racket.position); N.RacketR.getWorldQuaternion(racket.quaternion); racket.scale.setScalar(S * 1.12); racket.visible = root.visible; },
    update(dt) { F.tick(dt); const n = F.name || F.base, c = clips[of(n)], i = c.i; F.pose(n, F.name ? F.t : F.bt, F.name ? 26 : 12, dt); let f = i.face || 'happy'; if (i.happy != null && F.t > i.happy) f = 'happy'; if (i.sad != null && F.t > i.sad) f = 'sad'; blink -= dt; if (blink < -0.12) blink = 2 + 2.4 * Math.random(); setFace(blink < 0 && (f === 'happy' || f === 'focus') ? 'blink' : f);
      root.getWorldPosition(v); const tall = size / (2 * v.distanceTo(E.camera.position) * Math.tan(E.camera.fov * PI / 360)); setLod(tall > (low ? 0.34 : 0.24) ? 0 : tall > 0.05 ? 1 : 2); }, aimAt() {},
    head(o) { return N.Head.getWorldPosition(o); }, hand(o) { return N.HandL.localToWorld(o.set(0, -0.125, 0.15)); } });
  for (const n of ['fore', 'back', 'serve', 'smash', 'reach_R', 'reach_L']) { const h = clips[of(n)].i.hit; F.hits[n] = { t: h.t, p: V(...h.p).multiplyScalar(S) }; } F.pose('ready', 0, Infinity, 0); return F;
}
