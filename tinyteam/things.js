// TINY TEAM · helpers for levels (Coder 1, 23 Dec 2026): the household things as solids, one mesh for all scenery, puffs, water, drops to collect, the station with a word and two pictures.
//   put(G, 'sponge', { x, y, z, yaw, size, color, solid, label, … })   a thing of parts.js in the picture, its solids turned the same way. Gives the group; group.bodies = its solids, group.userData = see parts.js
//   const B = batch(G); B.geo(geometry, color, { x, y, z, yaw, rx, rz, kind }); B.thing('cup', { x, y, z, yaw, size, color }); B.done()      scenery nobody touches: one mesh for each kind of material
//   const P = puffs(G, 120); P.add(x, y, z, vx, vy, vz, color, size, life, { grow, g, drag }); P.update(dt)                                      soft balls: steam, flames, snow, dust, wind
//   const W = water(G, { x, y, z, w, d, color, line }); W.update(dt)                                                                       a flat sheet of water with moving light on it
//   const D = drops(G, [[x, y, z], …], { points: 10, r: 0.75, size: 1, see: 32, onTake }); D.update(dt)                                                               golden drops, whoever touches one gets the points for both
//   const M = machines(G, { x, y, z, list: [['wheel', 'red'], …4], goal, done(first) }); M.update(dt); M.grab(who) in the level's grab()      one has the sentence "Turn the red wheel.", the other one stands at four machines
//   const S = station(G, { x, y, z, near, ask(seed), done(first) }); S.update(dt)                                                          one has the word, the other one two pictures over two buttons
import * as THREE from '/penalty/lib/three.module.min.js';
import { mergeGeometries } from '/penalty/lib/BufferGeometryUtils.js';
import { part, geoOf, matOf, hexOf } from './parts.js?v=1';
import { pic, rng, opposites, action } from './words.js?v=1';
import { WHO } from './ui.js?v=1';
import { LOOK, KIND } from './tones.js?v=1';
const TAU = Math.PI * 2, cl = (v, a, b) => (v < a ? a : v > b ? b : v), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); };
export const ease = sm, clamp = cl;
// while a side contest runs, stations and machines sleep: nobody presses one by mistake
const asleep = (G) => G._duels.some((d) => d.on);

export function put(G, name, o = {}) {
  const g = part(name, { ...o, shadow: o.cast ?? o.shadow }), y0 = o.y || 0, yaw = o.yaw || 0, c = Math.cos(yaw), s = Math.sin(yaw); g.position.set(o.x || 0, y0, o.z || 0); g.rotation.y = yaw; G.add(g); if (o.cast !== 'full') G.shade(g, o.cast === false ? [] : undefined); g.bodies = [];
  if (o.solid !== false) for (const q of g.userData.solids) { const p = { x: g.position.x + q.x * c + q.z * s, y: y0 + q.y, z: g.position.z - q.x * s + q.z * c, mesh: false, name: o.label === false ? undefined : o.label || g.userData.word, safe: o.safe, cam: o.cam }; g.bodies.push(q.t === 'cyl' ? G.cyl({ ...p, r: q.r, h: q.h }) : G.box({ ...p, w: q.w, h: q.h, d: q.d, yaw: yaw + (q.yaw || 0) })); }
  return g;
}

export function batch(G) {
  const L = {}, box = (o) => { const k = `${o.kind || 'plastic'}|${o.far ? 'far' : Math.floor((o.z || 0) / LONG)}`; return (L[k] = L[k] || []); }, M = new THREE.Matrix4(), E = new THREE.Euler(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3();
  const plain = (g) => { for (const n of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(n)) g.deleteAttribute(n); if (!g.index) g.setIndex(Array.from({ length: g.getAttribute('position').count }, (_, i) => i)); return g; };
  const mat = (o) => M.compose(P.set(o.x || 0, o.y || 0, o.z || 0), Q.setFromEuler(E.set(o.rx || 0, o.yaw || 0, o.rz || 0, 'YXZ')), S.setScalar(o.size || 1));
  const B = { geo(g, color, o = {}) { box(o).push(plain(G.paint(g, color)).applyMatrix4(mat(o))); return B; },
    thing(name, o = {}) { const m = mat(o).clone(); for (const { kind, geo } of geoOf(name, { lite: 1, ...o, still: true })) box({ kind, z: o.z, far: o.far }).push(plain(geo.clone()).applyMatrix4(m)); return B; },
    done(o = {}) { return Object.entries(L).map(([k, l]) => { const kind = k.split('|')[0], g = l.length > 1 ? mergeGeometries(l, false) : l[0], m = new THREE.Mesh(g, matOf(kind)); m.castShadow = o.shadow === true; m.receiveShadow = true; if (!o.shadow) m.userData.noCast = true; if (kind === 'glass') m.renderOrder = 2; return G.add(m); }); } };
  return B;
}

// split screen draws everything twice, so what is far ahead or behind both is not drawn: call it at the end of build(), then sec.update() in every picture. The way must run along z
//   const sec = sections(G, { ahead: 55, behind: 16 });       (ahead may be a function of z)       (keep = true on an object's userData: always drawn)
const LONG = 14;
export function sections(G, o = {}) {
  const L = new Map(), b = new THREE.Box3(); G.root.updateMatrixWorld(true);
  for (const m of G.root.children.slice()) { if (m.isInstancedMesh || m.userData.keep) continue; b.setFromObject(m); if (b.isEmpty() || b.max.z - b.min.z > 40) continue; const k = Math.floor((b.min.z + b.max.z) / 2 / LONG); let s = L.get(k); if (!s) { s = { g: new THREE.Group(), a: 1e9, b: -1e9 }; L.set(k, s); G.root.add(s.g); } s.g.add(m); s.a = Math.min(s.a, b.min.z); s.b = Math.max(s.b, b.max.z); }
  const S = { list: L, update() { const z = [G.P.a.pos.z, G.P.b.pos.z]; for (const s of L.values()) s.g.visible = z.some((q) => s.a < q + (typeof o.ahead === 'function' ? o.ahead(q) : o.ahead ?? 55) && s.b > q - (o.behind ?? 16)); } }; S.update(); return S;
}
// many shapes in one mesh (each keeps the colour it was painted with, or all get this one)
export function oneMesh(G, list, color) { return mergeGeometries(list.map((g) => { if (color != null) G.paint(g, color); for (const n of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(n)) g.deleteAttribute(n); if (!g.index) g.setIndex(Array.from({ length: g.getAttribute('position').count }, (_, i) => i)); return g; }), false); }
// a flat piece with round corners (foam round an island, a mat, a puddle), lies on y = 0
export function flat(w, d, r = 0.5, n = 3) { const s = new THREE.Shape(), x = w / 2, z = d / 2; r = Math.min(r, x, z); s.moveTo(-x + r, -z); s.lineTo(x - r, -z); s.absarc(x - r, -z + r, r, -Math.PI / 2, 0); s.lineTo(x, z - r); s.absarc(x - r, z - r, r, 0, Math.PI / 2); s.lineTo(-x + r, z); s.absarc(-x + r, z - r, r, Math.PI / 2, Math.PI); s.lineTo(-x, -z + r); s.absarc(-x + r, -z + r, r, Math.PI, Math.PI * 1.5); return new THREE.ShapeGeometry(s, n).rotateX(-Math.PI / 2); }

export function puffs(G, max = 110) {
  const m = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 7), G.mat(KIND.puff, { edge: true, keep: 1 }), max), L = [], pool = [], X = new THREE.Object3D(), c = new THREE.Color(); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.setColorAt(0, c.set(0xffffff)); m.instanceColor.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.userData.noCast = true; m.count = 0; G.add(m);
  return { mesh: m, add(x, y, z, vx, vy, vz, color, s = 0.2, life = 0.5, o = {}) { if (L.length >= max) return; const b = pool.pop() || {}; Object.assign(b, { x, y, z, vx, vy, vz, color, s, life, t: 0, grow: o.grow ?? 1, g: o.g || 0, drag: o.drag || 0, to: o.to ?? null }); L.push(b); },
    update(dt) { let n = 0; for (let i = L.length - 1; i >= 0; i--) { const b = L[i]; b.t += dt; if (b.t >= b.life) { L[i] = L[L.length - 1]; L.pop(); pool.push(b); } }
      for (const b of L) { b.vy -= b.g * dt; const k = Math.exp(-b.drag * dt); b.vx *= k; b.vy *= k; b.vz *= k; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; const u = b.t / b.life, s = b.s * (1 + (b.grow - 1) * u) * Math.min(1, b.t / 0.06) * (u > 0.6 ? 1 - Math.pow((u - 0.6) / 0.4, 1.5) : 1); X.position.set(b.x, b.y, b.z); X.scale.setScalar(Math.max(0.001, s)); X.updateMatrix(); m.setMatrixAt(n, X.matrix); m.setColorAt(n, b.to == null ? c.set(b.color) : c.set(b.color).lerp(C2.set(b.to), u)); n++; }
      m.count = n; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; } };
}
const C2 = new THREE.Color();

// the light on water: thin bright threads between soft cells, drawn once, repeats without a seam
let NET = null;
function net() {
  if (NET) return NET; const S = 192, N = 15, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), I = g.createImageData(S, S), R = rng(5), p = Array.from({ length: N }, () => [R() * S, R() * S]);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { let a = 1e9, b = 1e9; for (const [u, v] of p) { let dx = Math.abs(x + 7 * Math.sin(y / S * TAU * 2) - u), dy = Math.abs(y + 6 * Math.sin(x / S * TAU * 2) - v); dx %= S; dy %= S; if (dx > S / 2) dx = S - dx; if (dy > S / 2) dy = S - dy; const d = Math.sqrt(dx * dx + dy * dy); if (d < a) { b = a; a = d; } else if (d < b) b = d; } const k = 1 - sm((b - a) / 5.5), i = (y * S + x) * 4; I.data[i] = I.data[i + 1] = I.data[i + 2] = 255; I.data[i + 3] = k * 255; }
  g.putImageData(I, 0, 0); return (NET = c);
}
export function water(G, o = {}) {
  const S = 256, c = document.createElement('canvas'), H = (n) => '#' + n.toString(16).padStart(6, '0'); c.width = c.height = S; const g = c.getContext('2d'); g.fillStyle = H(o.color ?? LOOK.sink.water); g.fillRect(0, 0, S, S); const l = document.createElement('canvas'); l.width = l.height = S; const k = l.getContext('2d'); k.drawImage(net(), 0, 0, S, S); k.globalCompositeOperation = 'source-in'; k.fillStyle = H(o.line ?? LOOK.sink.line); k.fillRect(0, 0, S, S); g.globalAlpha = 0.75; g.drawImage(l, 0, 0);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.repeat.set(o.w / (o.cell || 11), o.d / (o.cell || 11));
  const m = new THREE.Mesh(new THREE.PlaneGeometry(o.w, o.d).rotateX(-Math.PI / 2), G.mat(KIND.water, { map: t, own: true })); m.position.set(o.x || 0, o.y || 0, o.z || 0); m.receiveShadow = true; m.userData.noCast = true; G.add(m); let T = 0;
  return { mesh: m, update(dt) { T += dt; t.offset.set(0.012 * T + 0.012 * Math.sin(T * 0.7), 0.02 * T); m.position.y = (o.y || 0) + 0.03 * Math.sin(T * 1.3); } };
}

export function drops(G, list, o = {}) {
  const id = 'drop' + (G.data._dr = (G.data._dr || 0) + 1), geo = G.paint(new THREE.LatheGeometry([[0.001, 0], [0.17, 0.05], [0.26, 0.2], [0.22, 0.36], [0.08, 0.6], [0.001, 0.74]].map(([a, b]) => new THREE.Vector2(a, b)), 8), LOOK.gold), m = new THREE.InstancedMesh(geo, G.mat(KIND.gold, { vertexColors: true, keep: 1 }), list.length), X = new THREE.Object3D(); m.castShadow = true; m.frustumCulled = false; G.add(m);
  const L = list.map(([x, y, z]) => ({ x, y, z, got: false, sent: 0 })); let T = 0, n = 0;
  G.on(id, ({ i, w }) => { const d = L[i]; if (d.got) return; d.got = true; n++; G.points(o.points ?? 10, { x: d.x, y: d.y - 0.6, z: d.z }); G.sfx.pick(); if (o.onTake) o.onTake(w, n); });
  return { list: L, get taken() { return n; }, update(dt) { T += dt; for (const w of ['a', 'b']) { if (!G.mine(w) || G.P[w].out) continue; const p = G.P[w].pos; L.forEach((d, i) => { if (d.got || G.T - d.sent < 1) return; const r = o.r ?? 0.75, h = (o.r ?? 0.9) - 0.9; if (Math.hypot(p.x - d.x, p.z - d.z) < r && p.y - h < d.y + 0.9 && p.y + 1.5 + h > d.y) { d.sent = G.T; G.emit(id, { i, w }); } }); }
    let k = 0; const A = G.P.a.pos, B = G.P.b.pos; L.forEach((d, i) => { if (d.got || Math.min(Math.hypot(d.x - A.x, d.z - A.z), Math.hypot(d.x - B.x, d.z - B.z)) > (o.see ?? 32)) return; X.position.set(d.x, d.y + 0.1 * Math.sin(T * 2.4 + i), d.z); X.rotation.y = T * 1.6 + i; X.scale.setScalar(o.size ?? 1); X.updateMatrix(); m.setMatrixAt(k++, X.matrix); }); m.count = k; m.instanceMatrix.needsUpdate = true; } };
}

// a picture from words.js on a board in the room. board(w).show('hot'); looks to +z
export function board(size = 1.8, back = LOOK.paper, edge = LOOK.ink) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })); m.userData.noCast = true; m.renderOrder = 2; let no = 0;
  const card = () => { g.clearRect(0, 0, 256, 256); g.fillStyle = back; g.beginPath(); g.roundRect(8, 8, 240, 240, 34); g.fill(); g.lineWidth = 12; g.strokeStyle = edge; g.stroke(); };
  m.show = (name) => { const k = ++no; card(); t.needsUpdate = true; if (!name) return; const s = pic(name, { draw: 1 }).replace(/^<svg[^>]*>/, '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 100 100">'), i = new Image(); i.onload = () => { if (k !== no) return; card(); g.drawImage(i, 32, 32, 192, 192); t.needsUpdate = true; }; i.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(s); };
  m.text = (s) => { no++; card(); g.fillStyle = edge; g.font = "400 170px 'Lilita One', Nunito, sans-serif"; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 128, 138); t.needsUpdate = true; }; card(); return m;
}

// one player gets a word, the other one sees two pictures over two buttons and stands on the opposite. The roles change every time; wrong = 5 seconds and a new pair
//   o: x, y, z (the middle; you come from its -z side), gap (1.9: the buttons left and right of it), near (6), goal ('FILL THE GLASS: FIND THE OPPOSITE', small line on both cards), done(first)
const HUE = [LOOK.left, LOOK.right], EDGE = [LOOK.leftEdge, LOOK.rightEdge];
export function station(G, o) {
  const no = (G.data._st = (G.data._st || 0) + 1), id = 'st' + no, used = (G.data._used = G.data._used || []), gap = o.gap ?? 1.9, y = o.y || 0, T = { state: 'idle', reader: no % 2 ? 'b' : 'a', tries: 0, first: false, q: null }, K = []; let quiet = 0, told = 0;
  for (const i of [0, 1]) { const x = o.x + (i ? -gap : gap), z = o.z, bm = new THREE.Mesh(G.paint(new THREE.LatheGeometry([[0.82, 0], [0.82, 0.09], [0.76, 0.13], [0.001, 0.13]].map(([a, c]) => new THREE.Vector2(a, c)), 22), HUE[i]), G.mat(KIND.button, { vertexColors: true })), b = G.cyl({ x, y, z, r: 0.82, h: 0.13, mesh: bm, name: 'button' }), base = G.add(new THREE.Mesh(G.paint(new THREE.CylinderGeometry(1.02, 1.04, 0.06, 22), LOOK.plate), G.mat(KIND.dot, { vertexColors: true }))), bx = x + (i ? -0.95 : 0.95); bm.receiveShadow = base.receiveShadow = true; base.position.set(x, y + 0.03, z);
    G.cyl({ x: bx, y, z: z + 0.95, r: 0.09, h: 2.5, color: LOOK.post, solid: true, cam: false }); const p = board(1.75, LOOK.paper, EDGE[i]), q = board(1.75, LOOK.paper, EDGE[i]); for (const s of [p, q]) { s.position.set(x, y + 2.35, z + 0.92); s.rotation.y = Math.PI; G.add(s); } q.text('?'); const frame = G.box({ x, y: y + 1.42, z: z + 1.02, w: 1.86, h: 1.86, d: 0.12, color: HUE[i], solid: false, round: 0.06 }); void frame; K.push({ x, z, b, p, q, down: 0, was: { a: true, b: true }, no: 0 }); }
  const see = () => { const ask = T.state === 'ask', d = G.other(T.reader); for (const k of K) { k.p.visible = ask; G.only(d, k.p); k.q.visible = true; G.only(ask ? T.reader : null, k.q); } }; see();
  const cards = () => { G.quiet = T.state === 'ask'; if (T.state !== 'ask') { G.tell('a', null); G.tell('b', null); return; } const r = T.reader, d = G.other(r); const tag = o.goal || 'FIND THE OPPOSITE'; G.tell(r, `Say to ${WHO[d]}: <b>${T.q.word}</b>`, { tag }); G.tell(d, `<span style="display:inline-flex;align-items:center;gap:8px">Listen to ${WHO[r]}!${T.q.pics.map((p, i) => `<span style="width:46px;height:46px;border:4px solid ${EDGE[i]};border-radius:12px;background:${LOOK.paper};padding:3px;box-sizing:border-box;flex:none">${p.html.replace('<svg', '<svg style="width:100%;height:100%;display:block"')}</span>`).join('')}</span>`, { tag }); };
  G.on(id, (d) => {
    if (d.k === 'ask' && (T.state === 'idle' || T.state === 'no')) { if (T.state === 'no') T.reader = G.other(T.reader); T.q = opposites(rng(d.seed), used); T.state = 'ask'; K.forEach((k, i) => { k.p.show(T.q.pics[i].word); k.was.a = k.was.b = true; }); see(); cards(); G.sfx.pop(); return; }
    if (d.k === 'go' && T.state === 'ask') { const ok = T.q.pics[d.i].ok, k = K[d.i]; k.hit = 1; if (ok) { T.state = 'done'; T.first = T.tries === 0; T.at = G.T; G.points(T.first ? 100 : 40, { x: k.x, y: y + 1, z: k.z }); G.sfx.star(1); for (const w of ['a', 'b']) G.say(w, `${T.q.word} and ${T.q.other}!`, 1500); see(); cards(); if (o.done) o.done(T.first); }
      else { T.state = 'no'; T.tries++; k.no = 1; G.lose(5, { x: k.x, y: y + 1, z: k.z }); G.sfx.aww(); for (const w of ['a', 'b']) G.say(w, `No, that is ${T.q.word}, too.`, 1600); see(); cards(); if (G.host) G.after(1.6, () => G.emit(id, { k: 'ask', seed: Math.floor(Math.random() * 1e9) })); } } });
  T.update = (dt) => {
    quiet -= dt; if (asleep(G)) quiet = 0.3; else if (T.state === 'idle') { const n = ['a', 'b'].filter((w) => Math.hypot(G.P[w].pos.x - o.x, G.P[w].pos.z - o.z) < (o.near ?? 6) && Math.abs(G.P[w].pos.y - y) < 2); if (n.length === 2) { if (G.host && !T.sent) { T.sent = true; G.emit(id, { k: 'ask', seed: Math.floor(Math.random() * 1e9) }); } } else if (n.length === 1 && G.T - told > 6 && Math.hypot(G.P[n[0]].pos.x - o.x, G.P[n[0]].pos.z - o.z) < 3) { told = G.T; G.say(n[0], `Wait for ${WHO[G.other(n[0])]}!`, 1600); } }
    K.forEach((k, i) => { let on = false; for (const w of ['a', 'b']) { const p = G.P[w], is = !p.out && Math.hypot(p.pos.x - k.x, p.pos.z - k.z) < 0.95 && Math.abs(p.pos.y - y) < 0.5; on = on || is; const came = is && !k.was[w]; k.was[w] = is; if (!came || T.state !== 'ask' || !G.moves(w) || quiet > 0) continue; quiet = 0.8; if (w === T.reader) G.say(w, `You have the word. Say it to ${WHO[G.other(w)]}!`, 1800); else G.emit(id, { k: 'go', i }); }
      k.down += ((on ? 1 : 0) - k.down) * Math.min(1, dt * 14); k.b.position.y = y - 0.045 * k.down; k.no = Math.max(0, k.no - dt / 0.8); k.p.position.x = k.q.position.x = k.x + 0.12 * Math.sin(k.no * 30) * k.no; }); };
  return T;
}

// four machines side by side. One player has the sentence ("Turn the red wheel."), the other one stands at the right machine and presses the grab button. Wrong = 5 seconds, a new sentence, the roles change
//   o: x, y, z (the middle of the row; you come from its -z side), list: [[kind, colour], …] (it is shuffled), gap (2.1), near (7), goal (small line on both cards), done(first, machine)
const DO = { wheel: ['turn', 'wheel', 0.145], button: ['push', 'button', 0.15], rope: ['pull', 'rope', 1], box: ['open', 'box', 0.088], fan: ['switch on', 'fan', 0.085], switch: ['pull', 'switch', 0.19] };
export function machines(G, o) {
  const no = (G.data._ma = (G.data._ma || 0) + 1), id = 'ma' + no, y = o.y || 0, gap = o.gap ?? 2.1, L = G.shuffle(o.list), T = { state: 'idle', reader: no % 2 ? 'a' : 'b', tries: 0, first: false, q: null, right: -1 }, used = [], warm = { a: -1, b: -1 };
  const K = L.map(([kind, color], i) => {
    const [verb, word, size] = DO[kind], x = o.x + ((L.length - 1) / 2 - i) * gap, z = o.z, foot = y + 0.42, st = [G.cyl({ x, y, z, r: 0.84, h: 0.42, color: LOOK.stand, look: KIND.stand, round: 0.08, seg: 24, safe: false, cam: false }), G.cyl({ x, y, z, r: 0.6, h: 1.7, mesh: false, cam: false, safe: false })]; let g;
    if (kind === 'rope') { g = G.add(new THREE.Group()); g.position.set(x, foot, z); const m = G.mat(KIND.dot, { vertexColors: true }), post = mergeGeometries([G.paint(new THREE.CylinderGeometry(0.07, 0.1, 2.05, 10).translate(0, 1.02, 0.35), LOOK.post), G.paint(new THREE.CylinderGeometry(0.05, 0.05, 0.6, 8).rotateX(Math.PI / 2).translate(0, 2, 0.08), LOOK.post)]), h = new THREE.Group(); h.add(new THREE.Mesh(mergeGeometries([G.paint(new THREE.CylinderGeometry(0.035, 0.035, 1.1, 8).translate(0, 1.5, -0.2), LOOK.cord), G.paint(new THREE.SphereGeometry(0.2, 14, 10).scale(1, 1.25, 1).translate(0, 0.8, -0.2), hexOf(color)), G.paint(new THREE.TorusGeometry(0.15, 0.05, 8, 16).rotateX(Math.PI / 2).translate(0, 1.03, -0.2), hexOf(color))]), m)); g.add(new THREE.Mesh(post, m), h); G.shade(g, [{ t: 'cyl', r: 0.1, h: 2.1, z: 0.35 }]); g.userData.move = { pull: h }; }
    else g = put(G, kind === 'box' ? 'chest' : kind, { x, y: foot, z, yaw: kind === 'box' || kind === 'fan' ? Math.PI : 0, size, color, solid: false, lite: kind === 'switch' ? 0 : 1 });
    G.veil(g); return { i, kind, color, x, z, g, st, y0: g.position.y, s0: st[0].position.y, say: action(verb, word, color), it: `the ${color} ${word}`, at: -1, no: 0, big: 0, s: g.scale.x, m: Object.values(g.userData.move)[0], p0: Object.values(g.userData.move)[0].position.y }; });
  const cards = () => { G.quiet = T.state === 'ask' && !T.nap; if (T.state !== 'ask' || T.nap) { G.tell('a', null); G.tell('b', null); return; } const r = T.reader, d = G.other(r), tag = o.goal || 'FIND THE MACHINE', q = K[T.right].say; G.tell(r, `Say to ${WHO[d]}: <b>${q.text}</b>${T.tries ? ` <span style="font-size:2em;line-height:0;vertical-align:middle">${q.html}</span>` : ''}`, { tag }); G.tell(d, `Listen to ${WHO[r]}! Press the <b>hand</b> at the right machine.`, { tag }); };
  const at = (k) => ({ x: k.x, y: y + 1.6, z: k.z }), ask = () => G.emit(id, { k: 'ask', seed: Math.floor(Math.random() * 1e9) });
  G.on(id, (d) => {
    if (d.k === 'ask' && (T.state === 'idle' || T.state === 'no')) { if (T.state === 'no') T.reader = G.other(T.reader); let l = K.filter((k) => !used.includes(k.i)); if (!l.length) { used.length = 0; l = K; } T.right = rng(d.seed).pick(l).i; used.push(T.right); T.state = 'ask'; cards(); G.sfx.pop(); return; }
    if (d.k === 'go' && T.state === 'ask') { const k = K[d.i]; G.act(d.w, k.kind === 'button' ? 'press' : 'use'); k.at = G.T; if (d.i === T.right) { T.state = 'done'; T.end = G.T; T.first = T.tries === 0; G.points(T.first ? 100 : 40, at(k)); G.sfx.star(1); for (const w of ['a', 'b']) G.say(w, `Yes! ${k.say.text}`, 1500); cards(); if (o.done) o.done(T.first, k); }
      else { T.state = 'no'; T.tries++; k.no = 1; G.lose(5, at(k)); G.sfx.aww(); for (const w of ['a', 'b']) G.say(w, `No, that is ${k.it}.`, 1600); cards(); if (G.host) G.after(1.7, ask); } } });
  const closest = (w) => { const p = G.P[w].pos; let b = -1, bd = 1.65; if (Math.abs(p.y - y) < 1.2) for (const k of K) { const d = Math.hypot(p.x - k.x, p.z - k.z); if (d < bd) { bd = d; b = k.i; } } return b; };
  T.K = K; let nap = 0; T.grab = (w) => { const i = closest(w); if (i < 0 || T.nap) return false; if (T.state !== 'ask') { G.act(w, 'use'); return true; } if (w === T.reader) G.say(w, `You have the sentence. Say it to ${WHO[G.other(w)]}!`, 1800); else G.emit(id, { k: 'go', i, w }); return true; };
  T.update = (dt) => {
    // solved: they go down into the floor, so the way and the lens are free
    if (o.away && T.state === 'done' && !T.gone) { const u = sm((G.T - T.end - 1.5) / 0.8); if (u > 0) for (const k of K) { k.g.position.y = k.y0 - 3 * u; k.st[0].position.y = k.s0 - 0.6 * u; if (u > 0.3) for (const q of k.st) q.solid.solid = false; if (u >= 1) k.g.visible = k.st[0].visible = false; } if (u >= 1) T.gone = true; }
    { const z = asleep(G) && T.state !== 'done'; if (z !== !!T.nap) { T.nap = z; if (T.state === 'ask') cards(); } nap += ((z ? 1 : 0) - nap) * Math.min(1, dt * 6); }
    if (T.state === 'idle' && !T.nap && !T.sent && G.host && ['a', 'b'].every((w) => Math.hypot(G.P[w].pos.x - o.x, G.P[w].pos.z - o.z) < (o.near ?? 7) && Math.abs(G.P[w].pos.y - y) < 2)) { T.sent = true; ask(); }
    for (const w of ['a', 'b']) { const i = T.state === 'ask' && !T.nap && w !== T.reader && !G.P[w].out ? closest(w) : -1; if (i !== warm[w]) { if (G.mine(w)) G.hot(w, 'grab', i >= 0); warm[w] = i; } }
    for (const k of K) { const t = k.at < 0 ? 9 : G.T - k.at, on = T.state === 'done' && k.i === T.right, u = on ? sm(t / 0.5) : t < 0.8 ? Math.sin(sm(t / 0.8) * Math.PI) * 0.5 : 0; k.no = Math.max(0, k.no - dt / 0.8); k.big += ((warm.a === k.i || warm.b === k.i ? 1 : 0) - k.big) * Math.min(1, dt * 12); k.g.scale.setScalar(k.s * (1 + 0.1 * k.big) * (1 - 0.45 * nap)); k.g.position.x = k.x + 0.12 * Math.sin(k.no * 30) * k.no;
      if (k.kind === 'wheel') k.m.rotation.y = on ? t * 3.2 * (t < 3 ? 1 : 3 / t) : u * 1.2; else if (k.kind === 'fan') k.m.rotation.z = on ? t * 11 : u * 3; else if (k.kind === 'button') k.m.position.y = k.p0 - 0.9 * u; else if (k.kind === 'box') k.m.rotation.x = -1.9 * u; else if (k.kind === 'switch') k.m.rotation.z = 0.7 - 1.4 * u; else k.m.position.y = -0.4 * u; } };
  return T;
}
