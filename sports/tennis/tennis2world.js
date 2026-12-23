// TENNIS 2 · the centre court (Coder 3, 23 Dec 2026): Blender G's arena (models2/arena.glb + arena.json), Blender H's crowd (toy/crowd), and what the game itself needs on it: three bubbles over the
// net, bounce marks, the ball's trail, soft shadows, the score on the big board. All measures: allgames/tennis/SIZES.md.
//   const W = await makeCourt(E, { low, gltf });     // gltf = a GLTFLoader with meshopt
//   W.update(dt, camera, ball)   W.cheer(k, side) W.mood(k) W.hush(on) W.wave()   W.near(on) = the stand behind Foxino: only for lenses that look back   W.net(on)   W.board({ a, b, na, nb, me, him })
//   W.gates.show() .hit(k) (the others go, this one waits for the ball) .pop(k) .right(k) .hide()   W.mark(x, z)   W.trail(p, k)   W.tape(x, k) the net shakes
import * as THREE from '/penalty/lib/three.module.min.js';
import { toyMaterial, applyToy, makeBlobs } from '../toy/toykit.js?v=3';
import { laneShape, COLORS } from '../toy/toyask.js?v=3';
import { nameFont } from '../toy/toyname.js?v=1';
import { makeCrowd } from '../toy/crowd/toycrowd.js?v=1';

export const C = { L: 8.6, W: 4.0, SW: 3.0, SV: 4.6, NET: 0.7, BASE: 9, BALL: 0.11, GX: [-1.98, 0, 1.98], GY: 2.1, GR: 0.52 };   // the court: half length, half width, singles line, service line, height of the net, where they stand, the bubbles (GY: lower on a wide screen)
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, PI = Math.PI;
const back = (t) => { t = cl(t, 0, 1) - 1; return t * t * (2.7 * t + 1.7) + 1; };   // (out of nothing, a little too far, back)
// bright summer clothes: the violet half and the golden half, a few in white between them
const CLOTHES = { share: 0.78, teams: [{ coat: [0xa678ff, 0xc39bff, 0x8a5cf0, 0xf7f0ff], hat: [0xffd23c, 0xffffff, 0xff8a3c], accent: [0xffd23c, 0xffffff] }, { coat: [0xffdc4a, 0xffc02e, 0xff9a3c, 0xfff6da], hat: [0x9a6cf5, 0xffffff, 0xff6b5e], accent: [0x9a6cf5, 0xffffff] }] };
// where the lenses stand: the crowd's near pieces for these places are made behind the loading screen
const LENSES = [[0, 2.6, 15.7], [2, 2, 17], [-2, 2, 17], [4.4, 9.4, 17.4], [0.7, 5.6, 18.6], [0, 2, 8]], LOOKBACK = [[0.6, 1.1, 0.6], [2.6, 0.45, 5.9], [-2.6, 0.45, 5.9], [1.3, 0.95, 2.5], [0, 2.5, -1.5], [3, 0.4, 5], [-3, 0.4, 5]];

export async function makeCourt(E, { low = false, gltf } = {}) {
  const S = E.scene, G = new THREE.Group(), url = (n) => new URL(`./models2/${n}?v=1`, import.meta.url).href; G.name = 'court'; S.add(G);
  const [A, info] = await Promise.all([gltf.loadAsync(url('arena.glb')).then((g) => g.scene), fetch(url('arena.json')).then((r) => r.json())]); applyToy(A, { cast: false });
  // ---------- the arena: every piece has a light twin. The big ones keep one of the two (High: the full one where arena.json says so), things that stand somewhere (chair, bench, trees with lamps …) take
  // whichever the distance asks for, looked up when the lens moves
  const high = new Set([...info.high, 'Stand_SideL', 'Stand_SideR', 'Stand_Near', 'Wall_Near'].filter((n) => !/Garland|Trees/.test(n))), nearG = new THREE.Group(), N = {}, props = []; G.add(nearG);
  const calm = (o, shadow) => o.traverse((m) => { if (m.isMesh) { m.receiveShadow = true; m.castShadow = shadow; m.userData.noCast = !shadow; } });
  for (const n of [...new Set(A.children.map((c) => c.name.replace(/_LOD1$/, '')))]) {
    const a = A.getObjectByName(n), b = A.getObjectByName(n + '_LOD1'), big = !info.places[n] || n === 'Board' || n === 'Screen', home = /_Near$/.test(n) ? nearG : G;
    for (const [x, y0, z, r] of info.places[n] || [[0, 0, 0, 0]]) { const y = y0 + (n === 'Board' || n === 'Screen' ? 1.05 : 0);   // (the score above the heads of the last row)
      const pair = (big ? [(low || !high.has(n)) && b ? b : a] : [a || b, b || a]).map((o) => { const c = o.clone(); c.position.set(x, y, z); c.rotation.set(0, r || 0, 0); calm(c, n === 'Net' || n === 'NetTape' || n === 'Chair'); home.add(c); return c; });
      if (big) N[n] = pair[0]; else { const s = new THREE.Box3().setFromObject(pair[0]).getBoundingSphere(new THREE.Sphere()); props.push({ a: pair[0], b: pair[1], c: s.center, r: s.radius, n, on: 0 }); pair[0].visible = false; } if (n === 'Screen') N.Screen = pair; } }
  const net = N.Net, tape = N.NetTape, cut = N.Cut; nearG.visible = false;
  // ---------- the score on the big board behind Rob
  const bc = document.createElement('canvas'); bc.width = 512; bc.height = 194; const bt = new THREE.CanvasTexture(bc); bt.colorSpace = THREE.SRGBColorSpace; bt.anisotropy = 4; const bm = new THREE.MeshBasicMaterial({ map: bt, fog: false }); for (const o of N.Screen || []) o.traverse((m) => { if (!m.isMesh) return; const g = m.geometry = m.geometry.clone(), p = g.attributes.position, u = new Float32Array(p.count * 2); g.computeBoundingBox(); const x = g.boundingBox; for (let i = 0; i < p.count; i++) { u[i * 2] = (p.getX(i) - x.min.x) / (x.max.x - x.min.x); u[i * 2 + 1] = (p.getY(i) - x.min.y) / (x.max.y - x.min.y); } g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); m.material = bm; });   // (its picture coordinates do not survive the packing: taken from the face itself)
  let btxt = '';
  function board(d = {}) {
    const key = JSON.stringify(d); if (key === btxt) return; btxt = key; const g = bc.getContext('2d'), font = nameFont; g.fillStyle = '#19143c'; g.fillRect(0, 0, 512, 194);
    [[d.me || 'FOXINO', d.a ?? '0', d.na ?? 0, '#b58cff'], [d.him || 'ROB', d.b ?? '0', d.nb ?? 0, '#4fd6e0']].forEach(([n, p, w, c], i) => {
      const y = 52 + i * 90, t = String(n).toUpperCase().slice(0, 10); g.fillStyle = 'rgba(255,255,255,.07)'; g.fillRect(12, y - 40, 488, 80); g.fillStyle = c; g.fillRect(12, y - 40, 10, 80); g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#fff'; let px = 50; do { g.font = font(t, px); px -= 3; } while (g.measureText(t).width > 232 && px > 20); g.fillText(t, 38, y + 2);
      g.textAlign = 'center'; g.font = font('0', 66); g.fillStyle = '#ffc928'; g.fillText(String(p), 340, y + 3); g.fillStyle = '#8fe4ff'; g.fillText(String(w), 456, y + 3); }); bt.needsUpdate = true; }
  board();

  // ---------- the people, on the seats of arena.json: [x, y, z, face, u once round the bowl]
  const CS = [], own = (n) => (info.seats[n] || []).map(([x, y, z, face, u]) => ({ x, y, z, face, u, team: Math.sin(u * 40) > -0.15 ? 0 : 1 })).filter((s, i) => !low || i % 4), mk = (seats, parent) => { const c = makeCrowd(E, seats, { toyMaterial, season: 'summer', colors: CLOTHES, low, dist: low ? { near: 0, mid: 38, far: 80 } : { near: 8.5, mid: 36, far: 120 } }); if (parent) parent.add(c.root); CS.push(c); return c; };
  mk([...own('Stand_Far'), ...own('Stand_SideL'), ...own('Stand_SideR')]); const CN = mk(own('Stand_Near'), nearG); const close = (on) => { if (!low) for (const q of CS) q.dist.near = on ? 11.5 : 8.5; };   // (a lens that looks at the people behind him sees faces, not blocks)
  try { CS[0].build(LENSES); close(true); CS[0].build(LOOKBACK); CN.build(LOOKBACK); } catch (e) { console.warn('crowd', e); }

  // ---------- three bubbles over the net, each with its card's shape inside: he plays the ball through the right one, and the ball bursts it (the look of Coder 2's toybubbles.js; the words are on the cards)
  const ballG = new THREE.SphereGeometry(1, low ? 14 : 20, low ? 10 : 14), ringG = new THREE.TorusGeometry(1, 0.07, low ? 5 : 7, low ? 22 : 32), dot = new THREE.SphereGeometry(1, 8, 6), white = toyMaterial('glow', { color: 0xffffff, keep: 1 });
  const gates = [0, 1, 2].map((k) => {
    const g = new THREE.Group(), sg = new THREE.ExtrudeGeometry(laneShape(THREE, k, 0.5), { depth: 0.16, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 2, curveSegments: 9 }); sg.translate(0, 0, -0.08);
    const glass = new THREE.Mesh(ballG, toyMaterial('glass', { color: COLORS[k], opacity: 0.3, keep: 1 })), ring = new THREE.Mesh(ringG, toyMaterial('shiny', { color: COLORS[k], keep: 1 })), shape = new THREE.Mesh(sg, toyMaterial('shiny', { color: COLORS[k], keep: 1 })), hi = new THREE.Mesh(dot, white), h2 = new THREE.Mesh(dot, white);
    glass.renderOrder = 5; hi.scale.set(0.17, 0.1, 0.05); hi.position.set(-0.5, 0.62, 0.55); hi.rotation.z = 0.7; h2.scale.set(0.06, 0.045, 0.03); h2.position.set(-0.72, 0.36, 0.55); g.add(shape, glass, ring, hi, h2); calm(g, false); g.traverse((m) => { m.receiveShadow = false; }); g.visible = false; g.scale.setScalar(0.001); G.add(g); return { m: g, shape, k, st: 'off', t: 0 }; });
  const all = (f) => gates.forEach((g) => { if (g.st !== 'off') { g.st = f(g); g.t = 0; } });
  const GT = { on: false, list: gates, armed: -1, at: (k) => gates[k].m.position,
    show() { GT.on = true; GT.armed = -1; gates.forEach((g) => { g.st = 'in'; g.t = -g.k * 0.05; g.m.visible = true; g.m.position.set(C.GX[g.k], C.GY, 0); }); }, hide() { GT.on = false; GT.armed = -1; all(() => 'out'); },
    hit(k) { all((g) => (g.k === k ? 'wait' : 'out')); GT.armed = k; GT.on = false; }, right(k) { all((g) => (g.k === k ? 'right' : 'out')); GT.on = false; GT.armed = -1; }, pop(k = GT.armed) { GT.armed = -1; const g = gates[k]; if (!g || g.st === 'off') return null; g.st = 'pop'; g.t = 0; return g.m.position; },
    update(dt, T, cam) {
      for (const g of gates) { if (g.st === 'off') continue; g.t += dt; const m = g.m; let s = 1; if (g.st === 'in') s = back(g.t / 0.32); else if (g.st === 'wait') { s = 1 + 0.1 * sm(g.t / 0.15); if (g.t > 3) { g.st = 'out'; g.t = 0; } } else if (g.st === 'out') s = 1 - sm(g.t / 0.16); else if (g.st === 'pop') s = g.t < 0.075 ? 1.1 + 0.5 * sm(g.t / 0.07) : 0; else if (g.st === 'right') { s = 1 + 0.12 * Math.abs(Math.sin(g.t * 6)); if (g.t > 1.3) { g.st = 'out'; g.t = 0; } }
        m.scale.setScalar(Math.max(0.001, s * C.GR)); m.position.y = C.GY + 0.045 * Math.sin(T * 1.7 + g.k * 1.9); if (cam) m.quaternion.copy(cam.quaternion); g.shape.rotation.y = 0.35 * Math.sin(T * 1.3 + g.k * 2); if ((g.st === 'out' && g.t > 0.16) || (g.st === 'pop' && g.t > 0.08)) { g.st = 'off'; m.visible = false; } } } };

  // ---------- bounce marks (a pale oval that goes by shrinking), the ball's fine solid trail, the soft shadows under players and ball
  const mk0 = new THREE.CircleGeometry(0.13, 18); mk0.rotateX(-PI / 2); mk0.scale(1, 1, 1.5); const marks = Array.from({ length: 8 }, () => { const m = new THREE.Mesh(mk0, new THREE.MeshBasicMaterial({ color: 0xd9efff, transparent: true, opacity: 0.7, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 })); m.visible = false; m.userData.noCast = true; m.renderOrder = 2; G.add(m); return { m, t: 9, k: 1 }; }); let mi = 0;
  const TN = 12, tp = new Float32Array(TN * 6), tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.BufferAttribute(tp, 3)); { const I = []; for (let i = 0; i < TN - 1; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); tg.setIndex(I); }
  const trail = new THREE.Mesh(tg, new THREE.MeshBasicMaterial({ color: 0xf4ffc2, side: THREE.DoubleSide, fog: false })); trail.frustumCulled = false; trail.userData.noCast = true; trail.visible = false; S.add(trail); const hist = [], a = V(), b = V(), c = V(), blobs = makeBlobs(S, 3, { opacity: 0.42 }); let thick = 0, shake = 0, shX = 0, T = 0;

  return { group: G, C, gates: GT, crowd: CS, info, arena: A, blobs, board, props, net(on) { net.visible = tape.visible = on; }, tape(x, k = 1) { shake = k; shX = x; },
    roof(on) { if (N.Roof_Near) N.Roof_Near.visible = on; }, near(on) { close(on); nearG.visible = on; if (cut) cut.visible = !on; }, cheer(k = 1, team = null, s) { CS.forEach((q) => q.cheer(k, team, s)); }, mood(k) { CS.forEach((q) => q.mood(k)); }, hush(on) { CS.forEach((q) => q.hush(on)); }, wave(s = 4) { CS[0].wave(s); }, sing(on) { CS.forEach((q) => q.sing(on)); },
    mark(x, z, k = 1) { const q = marks[mi = (mi + 1) % marks.length]; q.t = 0; q.k = k; q.m.position.set(x, 0.026, z); q.m.visible = true; },
    trail(p, k) { if (k <= 0.02) { hist.length = 0; trail.visible = false; return; } hist.unshift(p.clone()); if (hist.length > TN) hist.length = TN; thick = k; },
    update(dt, cam, ball) {
      T += dt; GT.update(dt, T, cam); for (const q of marks) { if (!q.m.visible) continue; q.t += dt; const s = q.t < 3 ? 1 : 1 - (q.t - 3) / 0.6; if (s <= 0) q.m.visible = false; else q.m.scale.setScalar(Math.max(0.01, s * q.k)); }
      for (const p of props) { const d = cam.position.distanceTo(p.c) - p.r, w = d < (low ? 3 : p.on === 1 ? 10 : 8.5) ? 1 : 2; if (w !== p.on) { p.on = w; p.a.visible = w === 1; p.b.visible = w === 2; } }
      if (hist.length > 2) { trail.visible = true; for (let i = 0; i < TN; i++) { const p = hist[Math.min(i, hist.length - 1)], n = hist[Math.min(i + 1, hist.length - 1)]; a.subVectors(p, n); b.subVectors(cam.position, p); c.crossVectors(a, b); if (c.lengthSq() < 1e-9) c.set(0, 1, 0); c.normalize().multiplyScalar(0.055 * thick * (1 - i / (TN - 1))); tp.set([p.x + c.x, p.y + c.y, p.z + c.z, p.x - c.x, p.y - c.y, p.z - c.z], i * 6); } tg.attributes.position.needsUpdate = true; }
      if (shake > 0.01) { shake *= Math.exp(-dt * 4); tape.position.z = 0.06 * shake * Math.sin(T * 42); tape.rotation.z = 0.004 * shake * Math.sin(T * 37 + shX); net.position.z = tape.position.z * 0.7; }
      for (const q of CS) if (q !== CN || nearG.visible) q.update(dt, cam, ball || null); } };
}
