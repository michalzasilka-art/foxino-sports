// TENNIS 2 · the players (Coder 3, 23 Dec 2026): Foxino (his football body, in the poster's tennis colours), a second Foxino in orange (a friend) and Rob the robot, each with a racket.
// Every figure is used the same way; their moves are the Blender lanes' (Foxino: models2/foxino-tennis.bin, Blender E; Rob: rob-tennis.glb, Blender C):
//   const f = await makeFox({ E, kit: 'violet' });   const r = await makeRobot({ E });
//   f.play('fore', { at, speed });   a move that ends by itself: then he goes back to the loop set with f.loop('side_L')
//   f.loop(name)                     what he does when nothing is played: ready, side_L, side_R, run, aim_fore, aim_back, bounce, win, sad, stand
//   f.hit(name)  -> { t, p }         when the strings meet the ball in that move, and where: metres from his root, he looks to +z
//   f.go(vx, vz, ax, az)             how he runs in this frame, in his own directions (+x his left, +z ahead): his steps follow it; without the call he stands
//   f.look, f.hold, f.slow           the place he looks at (or null), 1 = he waits for an answer, the world's speed (for the breath in slow motion);   f.hop()  the small hop when the other one hits
//   f.busy, f.t, f.name              the move that is playing; f.update(dt); f.root; f.head(out) f.hand(out) f.sweet(out) world places; f.racket
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadFoxino } from '/penalty/foxino-glb.js?v=3';
import { loadMoves, mend } from '/penalty/foxmoves.js?v=3';
import { applyToy, toyMaterial, paint } from '../toy/toykit.js?v=4';
import { makeLife } from '../toy/toylife.js?v=1';
import { makeMover, twoBones } from './tennis2move.js?v=1';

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
const _e = new THREE.Vector3(), _f = new THREE.Vector3(), _g = new THREE.Vector3();
// the side on which the elbow is, seen from the line shoulder to hand (in the world). While the arm is straight that side is not to be seen: then the last one counts, so it never turns over
const _h = new THREE.Vector3(), _i = new THREE.Vector3(), _j = new THREE.Vector3();
function elbow(m) { const s = m.side || (m.side = new THREE.Vector3(0, -1, 0)), a = m[0].getWorldPosition(_h), u = m[2].getWorldPosition(_i).sub(a), k = m[1].getWorldPosition(_j).sub(a), l = k.length(); u.normalize(); k.addScaledVector(u, -k.dot(u)); const w = sm(k.length() / l / 0.35 - 0.3); if (w > 0) s.lerp(k.normalize(), w).normalize(); return s; }
// what both kinds of players share: play, loop, the clock
function common(F, dur) {
  return Object.assign(F, { name: '', t: 0, base: 'ready', bt: Math.random(), speed: 1, hits: {}, dur, get busy() { return !!F.name; },
    play(n, o = {}) { F.again = F.name === n; F.name = n; F.t = o.at || 0; F.speed = o.speed || 1; F.soft = o.soft || 0; F.end = dur(n); return F.end; },
    loop(n) { if (F.base !== n) { F.base = n; if (!/ready|side/.test(n)) F.bt = 0; } }, stop() { F.name = ''; }, hit(n) { return F.hits[n] || F.hits.fore; },
    sweet(o) { return o.set(0, F.racket.userData.sweet * F.racket.scale.x, 0).applyQuaternion(F.racket.quaternion).add(F.racket.position); },
    look: null, hold: 0, slow: 1, go(vx, vz, ax, az) { F.mv.go(vx, vz, ax, az); F.gone = true; }, hop() { F.mv.hop(); },
    // one frame: the mover puts his moves together, Coder 5's layer makes him breathe and look; near a hit the pose alone counts, so the strings meet the ball
    live(dt) { const n = F.name, m = F.mv, h = n && F.hits[n] ? F.hits[n].t : null, near = h == null ? 1 : sm(Math.abs(F.t - h) / 0.12 - 0.35), still = (n && /serve|dive|miss/.test(n)) , b = still ? 0 : !n && F.base === 'bounce' ? 0.4 : near; if (!F.gone) m.go(0, 0); F.gone = false;
      F.life.undo(); m.pose({ base: F.base, bt: F.bt, act: n, t: F.t, stand: !!n && F.own(n, F.t), free: !!n && F.free(n, F.t), soft: F.soft, again: F.again, arms: F.arms || 0, near }, dt); F.soft = 0; F.again = false;
      const two = !n && /ready|wait|load/.test(F.base) ? 1 : 0, P = F.life.pin; P.handL += cl(two - P.handL, -dt / 0.2, dt / 0.3); P.handR = P.handL;   // (both hands on the racket: they stay on it while he breathes)
      F.body = b < (F.body ?? 1) ? b : Math.min(b, (F.body ?? 1) + dt * 6); F.life.update(Math.min(0.05, dt / Math.max(0.05, F.slow)), { wdt: dt, hold: n ? 0 : F.hold, look: n && !F.eyes(n, F.t) ? null : F.look, body: F.body }); F.root.updateMatrixWorld(true);
      if (h != null && F.to && near < 1 && !/serve|dive|reach|late|miss/.test(n)) { const now = Math.abs(F.t - h) < 1e-5; if (now) F.grip(); const e = (now ? F.sweet(_e) : F.root.localToWorld(_e.copy(F.hits[n].p))).sub(F.to).multiplyScalar(near - 1); if (e.lengthSq() < 0.09) for (const m of /back/.test(n) ? F.armsB : F.armsB.slice(1)) twoBones(m[0], m[1], m[2], m[2].getWorldPosition(_f).add(e), elbow(m)); } },   // (the last centimetres: the arm brings the strings to the ball)
    own: (n, t) => /serve|dive|reach|miss|late|win|sad|wow|oops/.test(n) || (n === 'smash' && t > F.hits.smash.t - 0.45), free: (n, t) => /dive|reach|miss|win/.test(n) || (n === 'smash' && t > F.hits.smash.t - 0.45) || (n === 'serve' && t > F.hits.serve.t - 0.2), eyes: (n) => !/miss|win|sad|dive/.test(n),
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
  MOVES = MOVES || loadMoves(new URL('./models2/foxino-tennis3.bin?v=1', import.meta.url).href); const MV = await MOVES, M = MV.on(fox), list = MV.list, row = (n) => (list[n] ? n : 'ready');
  const F = common({ root, racket, kind: 'fox', kit, bones: B, fox }, (n) => list[row(n)].T); Object.assign(F, {
    setKit(k) { F.kit = k; fox.setKit(KITS[k] || k); },
    grip() { M.racket(racket); racket.scale.setScalar(size / 1.45 * racket.userData.k); racket.visible = root.visible; },
    update(dt) { F.tick(dt); F.live(dt); F.grip(); },
    ball(o) { return M.ball(o); },   // the ball in his hand or in the toss, in the world; null when he has none
    head(o) { return B.Head.getWorldPosition(o); }, hand(o) { return B.LeftHand.getWorldPosition(o); } });
  for (const n of ['fore', 'back', 'serve', 'smash', 'dive_R', 'dive_L']) F.hits[n] = { t: list[n].hit, p: V(...list[n].p) }; F.hits.miss = { t: 0.30, p: V() };
  const at = (n) => MV.head.bones.indexOf(n), leg = (s) => ['UpLeg', 'Leg', 'Foot', 'ToeBase'].map((n) => at(s + n)), step = (n) => ({ name: n, v: list[n].speed, T: list[n].T });
  M.play('stand', 0); root.updateMatrixWorld(true); const sole = Math.min(...['Left', 'Right'].map((s) => B[s + 'ToeBase'].getWorldPosition(V()).y));
  F.armsB = ['Left', 'Right'].map((s) => ['Arm', 'ForeArm', 'Hand'].map((n) => B[s + n])); F.mv = makeMover({ bones: M.bones, places: 1, more: 7, read: (n, t, o) => M.read(row(n), t, o), put: (o, n, t) => M.put(o, row(n), t), spine: ['Spine', 'Spine1', 'Spine2'].map(at), neck: at('Neck'), head: at('Head'), legs: [leg('Left'), leg('Right')], sole, run: step('run'), sideL: step('side_L'), sideR: step('side_R') }, root);
  F.life = makeLife(fox.root, { seed: kit === 'violet' ? 3 : 8, soft: 0 }); F.live(0); F.grip(); return F;
}
// his football body has few triangles: one smooth normal wherever two faces meet at less than 75 degrees. The shape is not touched
function smoothSkin(root) {
  root.traverse((o) => { if (!o.isMesh || !o.geometry.index || o.userData.smooth) return; o.userData.smooth = 1; const g = o.geometry, P = g.attributes.position, I = g.index.array, at = new Map(), own = new Map(), fn = [], a = V(), b = V(), c = V(), id = (i) => `${Math.round(P.getX(i) * 4000)},${Math.round(P.getY(i) * 4000)},${Math.round(P.getZ(i) * 4000)}`;
    for (let t = 0; t < I.length; t += 3) { a.fromBufferAttribute(P, I[t]); b.fromBufferAttribute(P, I[t + 1]).sub(a); c.fromBufferAttribute(P, I[t + 2]).sub(a); const f = b.clone().cross(c); fn.push(f); for (let k = 0; k < 3; k++) { const q = id(I[t + k]); if (!at.has(q)) at.set(q, []); at.get(q).push(f); if (!own.has(I[t + k])) own.set(I[t + k], V()); own.get(I[t + k]).add(f); } }
    const N = new Float32Array(P.count * 3); for (const [i, f0] of own) { f0.normalize(); const s = V(); for (const f of at.get(id(i))) { const l = f.length(); if (l > 0 && f.dot(f0) / l > 0.26) s.add(f); } if (s.lengthSq() === 0) s.copy(f0); s.normalize(); N.set([s.x, s.y, s.z], i * 3); } g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); });
}

// Rob's newer moves (blender/rob/rob_moves.py): the joints in the same order as `order`, three places (hips, wrists) and small quaternions, 30 pictures a second
const Q15 = 32767 / Math.SQRT1_2 * 0.999, _q = [0, 0, 0, 0], _r = [0, 0, 0, 0];
async function robMoves(url, clips, order) {
  const r = await fetch(url); if (!r.ok) throw new Error('moves did not load: ' + url); const b = await r.arrayBuffer(), D = new DataView(b), n = D.getUint32(4, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, n))), base = 8 + n, N = H.bones.length; if (H.bones.join() !== order.join()) throw new Error('Rob has other joints than his moves');
  for (const k in H.moves) { const m = H.moves[k]; clips['tn_' + k] = { len: m.T, loop: !!m.loop, i: { ...m, hit: m.hit != null ? { t: m.hit, p: m.p } : undefined }, tr: [], m }; }
  const quat = (o, q) => { const a = D.getInt16(o, true), b = D.getInt16(o + 2, true), c = D.getInt16(o + 4, true), k = (a & 1) + 2 * (b & 1), x = (a & ~1) / Q15, y = (b & ~1) / Q15, z = c / Q15, w = Math.sqrt(Math.max(0, 1 - x * x - y * y - z * z)); let i = 0; for (let j = 0; j < 4; j++) q[j] = j === k ? w : [x, y, z][i++]; return q; };
  return (m, t, o) => { const last = m.n - 1; let x = t / m.T * last; x = m.loop ? ((x % last) + last) % last : cl(x, 0, last); const f = Math.min(Math.floor(x + 1e-6), last - 1), u = x - f, a = base + m.at + f * H.step, b = a + H.step; for (let k = 0; k < 9; k++) o.p[k] = (D.getInt16(a + 2 * k, true) * (1 - u) + D.getInt16(b + 2 * k, true) * u) / 8192;
    for (let i = 0; i < N; i++) { const p = quat(a + 18 + 6 * i, _q), q = quat(b + 18 + 6 * i, _r), s = p[0] * q[0] + p[1] * q[1] + p[2] * q[2] + p[3] * q[3] < 0 ? -u : u; let l = 0; for (let k = 0; k < 4; k++) { const v = o.q[4 * i + k] = p[k] * (1 - u) + q[k] * s; l += v * v; } l = 1 / Math.sqrt(l); for (let k = 0; k < 4; k++) o.q[4 * i + k] *= l; } return o; };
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
  const of = (n) => (clips['tn_' + (RNAME[n] || n)] ? 'tn_' + (RNAME[n] || n) : 'tn_ready'), order = ['Hips', 'WristL', 'WristR', ...J.bones.filter((n) => !/^(Root|Hips|Wrist.)$/.test(n))].filter((n) => N[n]), bones = order.map((n) => N[n]), rest = bones.map((b) => [b.quaternion.toArray(), b.position.toArray()]), v = V();
  for (const k of ['fist', 'wow', 'late', 'serve', 'miss']) if (!clips['tn_' + k].m) clips['tn_' + k].len -= 0.28;   // (they end in his old stand: he goes into the new one a moment before)
  for (const k in clips) { const c = clips[k]; c.row = bones.map(() => [null, null]); for (const r of c.tr) { const i = bones.indexOf(r.o); if (i >= 0) c.row[i][r.q ? 0 : 1] = r.f; } }
  const NEW = await robMoves(new URL('./models2/rob-tennis3.bin?v=1', import.meta.url).href, clips, order);   // (his newer moves, Blender E: they take the place of the clip with the same name)
  const read = (n, t, o) => { const c = clips[of(n)]; if (c.m) return NEW(c.m, t, o); t = c.loop ? ((t % c.len) + c.len) % c.len : cl(t, 0, c.len - 1e-3); bones.forEach((b, i) => { const [q, p] = c.row[i], a = q ? q.evaluate(t) : rest[i][0]; for (let k = 0; k < 4; k++) o.q[4 * i + k] = a[k]; if (i < 3) { const x = p ? p.evaluate(t) : rest[i][1]; for (let k = 0; k < 3; k++) o.p[3 * i + k] = x[k]; } }); return o; };
  const put = (o) => bones.forEach((b, i) => { b.quaternion.fromArray(o.q, 4 * i).normalize(); if (i < 3) b.position.fromArray(o.p, 3 * i); });
  const F = common({ root, racket, kind: 'rob', bones: N }, (n) => clips[of(n)].len); Object.assign(F, { setKit() {}, clips,
    grip() { N.RacketR.getWorldPosition(racket.position); N.RacketR.getWorldQuaternion(racket.quaternion); racket.scale.setScalar(S * 1.12); racket.visible = root.visible; },
    update(dt) { F.tick(dt); const n = F.name || F.base, c = clips[of(n)], i = c.i; F.live(dt); F.grip(); let f = i.face || 'happy'; if (i.happy != null && F.t > i.happy) f = 'happy'; if (i.sad != null && F.t > i.sad) f = 'sad'; blink -= dt; if (blink < -0.12) blink = 2 + 2.4 * Math.random(); setFace(blink < 0 && (f === 'happy' || f === 'focus') ? 'blink' : f);
      root.getWorldPosition(v); const tall = size / (2 * v.distanceTo(E.camera.position) * Math.tan(E.camera.fov * PI / 360)); setLod(tall > (low ? 0.34 : 0.24) ? 0 : tall > 0.05 ? 1 : 2); }, aimAt() {},
    head(o) { return N.Head.getWorldPosition(o); }, hand(o) { return N.HandL.localToWorld(o.set(0, -0.125, 0.15)); } });
  for (const n of ['fore', 'back', 'serve', 'smash', 'reach_R', 'reach_L']) { const h = clips[of(n)].i.hit; F.hits[n] = { t: h.t, p: V(...h.p).multiplyScalar(S) }; } F.hits.miss = { t: 0.3333, p: V() };
  put(read('stand', 0, { q: new Float32Array(bones.length * 4), p: new Float32Array(9) })); root.updateMatrixWorld(true); const ix = (n) => order.indexOf(n), leg = (s) => { const f = N['Foot' + s], w = f.getWorldPosition(V()); return [ix('Thigh' + s), ix('Shin' + s), ix('Foot' + s), f.worldToLocal(w.add(V(0, 0, 0.07)).setY(0))]; }, step = (n) => ({ name: n, v: clips['tn_' + n].i.speed * S, T: clips['tn_' + n].len });
  F.armsB = ['L', 'R'].map((s) => ['Arm', 'Fore', 'Wrist'].map((n) => N[n + s])); F.mv = makeMover({ bones, places: 3, more: 0, read, put, spine: [ix('Spine'), ix('Chest')], neck: ix('Neck'), head: ix('Head'), legs: [leg('L'), leg('R')], sole: 0, run: step('run'), sideL: step('side_L'), sideR: step('side_R') }, root);
  F.life = makeLife(g.scene, { seed: 5, soft: 0 }); F.live(0); F.grip(); return F;
}
