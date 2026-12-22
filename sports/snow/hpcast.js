// SNOWBOARD CLASS RUN: the teacher's whiteboard (2026-12-07, Michal: "make multiplayer for every game ... snowboard: they will go behind each other,
// and it will skip between the players based on their score ... smooth"; then: "all at one at just one screen with 20 players ... all behind each
// other"; "when you fall, there will be the fall animation as it's now, but the slowdown will be just the graphical ... every player will keep their
// distance even if they fail 10 times"; "the camera will always point at some angle at the jump ... until they all make up their jumps";
// "re-sorts by score"). The spec: Main Session/CLASS-GAMES-SPEC.md.
// Loaded by halfpipe.js in ?cast=1. Every phone rides its own run (halfpipe.js ?cls=1) and streams where it is BY THE METRE (s down the course),
// so the question pauses don't matter: {cast:'up', id, m:{t:'p', b:[samples]}} / {t:'hb'} / {t:'fin', pts, right, asked}.
// The board replays the whole class as ONE LINE, everyone the same distance apart (SP): rider i is drawn where their own run was at s = H − off_i
// (H = the line's head). The camera stands at an angle at each feature (a "station") while the line rides through it; at the end of each station
// the line re-sorts by points (the highest in front) and slides into the new order on the way to the next one, the movers passing on the side.
// A station starts once every rider's phone has ridden past it (the board waits on the slowest phone, up to WAITMAX), so nobody stops mid-air.
// Up: {cast:'ready'}, {cast:'models', n, of, ok}, {cast:'to', id, m:{t:'rank', p, n}} every 2 s, {cast:'done', list}.
// Test: ?cast=1&fake=12 (needs hpfake.json, recorded from bot phones with HPCAST.dump()).
let E = null, X = null, THREE = null, S = null;
const R = new Map();   // id → rider
const COLS = ['#ffcf3a', '#ff6b8b', '#53d3ff', '#7ee06a', '#c38bff', '#ff9b3d', '#3df0c4', '#ff5f5f', '#9fb4ff', '#ffe066', '#f78fe0', '#6be1a7', '#ffb37a', '#7fd0ff', '#d8ff6a', '#ff8fb1', '#b5a3ff', '#5ee6e6', '#ffd29a', '#a6f08b'];
const HEADS = ['fox', 'rob', 'bear', 'hare', 'cat', 'raccoon', 'otter', 'panda'];
const ONCE = new Set(['drop_in', 'takeoff', 'windup_spin', 'windup_flip', 'spot_land', 'wipeout_back', 'grab_indy', 'grab_melon', 'grab_tail', 'grab_method', 'grab_stalefish', 'land', 'land_wobble', 'fall_sit', 'sad', 'wipeout']);
const LEAD = 24, SLIDE = 2.8, STALL = 12000, WAITMAX = 25000, FULLN = 5;   // (m before a station the head starts; s the re-sort slide takes; ms of silence = a lost phone; ms a station waits at most; full-detail riders)
const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const now = () => performance.now();
const ease = (u) => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
const post = (m) => { try { if (window.parent !== window) window.parent.postMessage(m, '*'); } catch (e) { /* no parent */ } };
// sample fields (halfpipe.js clsSample)
const F = { s: 0, d: 1, y: 2, roll: 3, head: 4, pitch: 5, fr: 6, spin: 7, flip: 8, cork: 9, ph: 10, cl: 11, cs: 12, pts: 13, tr: 14 };
const AIRS = { air: 1, kair: 1, bair: 1 };
// (Michal, 2026-12-07: "Make 10 different jacket colors and put each player a random one + make their animations a bit different and their offset from the line
// +/- just a bit so its not all the same"; a new random one each game) the purple of the snowrider's jacket is swapped in the shader for one of these
const JACKETS = [[0.995, 1.0, 1.45], [0.13, 0.95, 1.85], [0.27, 0.9, 1.5], [0.38, 0.95, 1.05], [0.48, 0.95, 1.35], [0.56, 0.9, 1.6], [0.63, 1.0, 1.25], [0.79, 1.0, 1.0], [0.9, 0.85, 1.6], [0.66, 0.12, 0.55]];
const JK_NAMES = ['red', 'yellow', 'lime', 'green', 'teal', 'sky', 'blue', 'purple', 'pink', 'black'];
const LAT_MAX = 0.3;   // (m: how far off the line each rider rides on the open slope: the line zig-zags evenly, left, right, left…)

const L = { phase: 'grid', H: 1, st: null, si: -1, wait0: 0, play0: 0, order: [], sp: 4, go: 0, endT: 0, doneSent: false, pod: null, slide0: -1e9, rankT: 0, frameT: 0, fake: null, nextIdx: 0 };
let ui = null, GL = null, KH = 1, V1 = null, V2 = null, FR = null, PM = null, stations = [];

// ---------- start ----------
async function start(e, x) {
  E = e; X = x; THREE = x.THREE; S = x.S; V1 = new THREE.Vector3(); V2 = new THREE.Vector3(); FR = new THREE.Frustum(); PM = new THREE.Matrix4();
  S.phase = 'menu'; buildUi(); buildStations(); gridShot(true);
  addEventListener('message', (ev) => { if (ev.source !== window.parent) return; const m = ev.data; if (m && typeof m === 'object' && m.cast) onMsg(m); });
  window.HPCAST = { R, L, stations: () => stations, riders: () => [...R.values()].map((r) => ({ name: r.name, slot: r.slot, n: r.buf.length, maxS: r.buf.length ? r.buf[r.buf.length - 1][0] : null, pts: livePts(r), vis: !!(r.A && r.A.g.visible), full: !!(r.A && r.A.full), s: r.ds, late: !!r.late, stalled: stalled(r) })),
    dump: () => ({ runs: [...R.values()].filter((r) => r.rec && r.rec.length).map((r) => ({ name: r.name, rec: r.rec, fin: r.fin })) }), end: () => endRun(), tris: () => [E.tris, E.maxTris], E: () => E, T: () => THREE, F, X: () => X, S: () => S, lineY: (s) => -s * S.SL + X.V(s) };
  GL = E.loadGLB(X.RIDER_URL).then((gl) => { gl.scene.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(gl.scene); KH = 1.3 / Math.max(0.1, box.max.y - box.min.y); return gl; });
  const nf = Math.min(20, +(new URLSearchParams(location.search).get('fake') || 0));
  if (nf > 0) await startFake(nf);
  post({ cast: 'ready' }); if (nf > 0) post({ cast: 'fakes', list: [...R.values()].map((r) => ({ id: r.id, name: r.name, rider: r.rider, helm: 0 })) });
  setInterval(() => { if (L.frameT && now() - L.frameT < 1500) return; tickLogic(0.25); }, 250);   // (a hidden tab draws no frames: the run's logic goes on from here)
}

function onMsg(m) {
  if (m.cast === 'players') { if (!L.fake) setPlayers(m.list || []); }
  else if (m.cast === 'up') netUp(m.id, m.m || {});
  else if (m.cast === 'gone') { const r = R.get(m.id); if (r) { if (L.phase === 'grid') removeRider(r); else r.gone = true; } }
  else if (m.cast === 'back') { const r = R.get(m.id); if (r) { r.gone = false; r.last = now(); } }
  else if (m.cast === 'seed') { if (L.phase === 'grid' && !(L.fake && L.fake.seed != null)) { S.forceSeed = m.seed >>> 0; X.course(); buildStations(); gridShot(true); } }
  else if (m.cast === 'go') go();
  else if (m.cast === 'end') endRun();
  else if (m.cast === 'again') again();
}

// ---------- the riders ----------
function setPlayers(list) {
  const ids = new Set();
  for (const p of list) { ids.add(p.id); let r = R.get(p.id);
    if (!r) { if (L.phase !== 'grid') continue;   // (a phone that joins mid-run sits this one out: it plays the next)
      r = newRider(p.id, p.name, p.rider); }
    else r.name = String(p.name || r.name).slice(0, 12).toUpperCase(); }
  for (const r of [...R.values()]) if (!ids.has(r.id)) { if (L.phase === 'grid') removeRider(r); else r.gone = true; }
  regrid(); reportModels();
}
function newRider(id, name, rider) {
  const r = { id, name: String(name || 'Rider').slice(0, 12).toUpperCase(), rider: HEADS.includes(rider) ? rider : 'fox', idx: L.nextIdx++, A: null, buf: [], rec: [], fin: null, last: now(), gone: false, late: false,
    slot: R.size, off: 0, off0: 0, off1: 0, lat: 0, dir: 0, ds: 1, trK: '', trT: 0, trTxt: '', pts0: 0 };
  r.col = COLS[r.idx % COLS.length]; r.jkU = { value: new THREE.Vector3(0.79, 1, 1) }; r.jkThr = { value: -1e9 }; varyRider(r); R.set(id, r); addRiderUi(r); makeModel(r); return r;
}
// a rider's own look and style for one game: the jacket (dealt from a shuffled deck of the ten, so two riders share one only past ten), a little
// faster or slower in the animations, a touch taller or smaller, and where on the open slope they ride beside the line
let jkDeck = [];
function varyRider(r) {
  if (!jkDeck.length) { jkDeck = JACKETS.map((_, i) => i); for (let i = jkDeck.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [jkDeck[i], jkDeck[j]] = [jkDeck[j], jkDeck[i]]; } }
  r.jk = jkDeck.pop(); const J = JACKETS[r.jk]; r.jkU.value.set(J[0], J[1], J[2]);
  r.ts = 0.88 + Math.random() * 0.24; r.sz = 0.95 + Math.random() * 0.1;
  if (r.A) { r.A.ts = r.ts; r.A.inner.scale.setScalar(KH * r.sz); }
}
function newLooks() { jkDeck = []; for (const r of R.values()) varyRider(r); }
// the jacket colour in the shader: the picture's purple (hue 255..315 degrees, saturated) above the board (the board is purple too: it stays)
const JK_FRAG = `
varying float vJkY; uniform vec3 jkC; uniform float jkThr;
vec3 jkHsv(vec3 c) { vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0); vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g)); vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r)); float d = q.x - min(q.w, q.y); float e = 1.0e-10; return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x); }
vec3 jkRgb(vec3 c) { vec4 K = vec4(1.0, 2.0 / 3.0, 1.0 / 3.0, 3.0); vec3 p = abs(fract(c.xxx + K.xyz) * 6.0 - K.www); return c.z * mix(K.xxx, clamp(p - K.xxx, 0.0, 1.0), c.y); }
`;
const JK_SWAP = `
#include <color_fragment>
{ vec3 c0 = diffuseColor.rgb, sc = pow(max(c0, vec3(0.0)), vec3(1.0 / 2.2)), h = jkHsv(sc);
  float w = smoothstep(0.28, 0.42, h.y) * (1.0 - smoothstep(0.075, 0.1, abs(h.x - 0.79))) * step(jkThr, vJkY);
  if (w > 0.0) { vec3 n = jkRgb(vec3(jkC.x, clamp(h.y * jkC.y, 0.0, 1.0), clamp(h.z * jkC.z, 0.0, 1.0))); diffuseColor.rgb = mix(c0, pow(n, vec3(2.2)), w); } }
`;
function jacketMat(m, r, thr) {
  const o = m.clone();
  o.onBeforeCompile = (sh) => { sh.uniforms.jkC = r.jkU; sh.uniforms.jkThr = thr;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vJkY;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvJkY = position.y;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>' + JK_FRAG).replace('#include <color_fragment>', JK_SWAP); };
  o.customProgramCacheKey = () => 'hpjk1';   // (one shader for all twenty riders: only the uniforms differ)
  return o;
}
function removeRider(r) { R.delete(r.id); if (r.A) E.scene.remove(r.A.g); r.row && r.row.remove(); r.tag && r.tag.remove(); regrid(); reportModels(); }
function reportModels() { const Ls = [...R.values()]; post({ cast: 'models', n: Ls.filter((r) => r.A || r.failed).length, of: Ls.length, ok: L.warm === true && Ls.every((r) => r.A || r.failed) }); }
// every rider is a copy of the one snowrider file (its own bones, the same meshes and picture); far from the camera it wears a light body
// (about a tenth of the triangles, painted with flat colours read from the picture), so all 20 fit the frame budget
async function makeModel(r) {
  try { const gl = await GL; if (!R.has(r.id) || r.A) return; r.A = cloneRider(gl, r); r.A.g.visible = false; warmSoon(); }
  catch (err) { console.warn('hpcast rider', err); r.failed = true; reportModels(); }
}
function cloneSkinned(src) {
  const out = src.clone(true), from = new Map(), to = new Map();
  (function par(a, b) { from.set(b, a); to.set(a, b); for (let i = 0; i < a.children.length; i++) par(a.children[i], b.children[i]); })(src, out);
  out.traverse((n) => { if (!n.isSkinnedMesh) return; const o = from.get(n); n.skeleton = o.skeleton.clone(); n.bindMatrix.copy(o.bindMatrix); n.skeleton.bones = o.skeleton.bones.map((b) => to.get(b)); n.bind(n.skeleton, n.bindMatrix); });
  return out;
}
function cloneRider(gl, r) {
  const inner = cloneSkinned(gl.scene); inner.scale.setScalar(KH * (r.sz || 1)); inner.rotation.y = -Math.PI / 2;
  const parts = [];
  inner.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = false; o.userData.noCast = true; o.receiveShadow = true;
    const m = o.material; if (m && !m.userData.hpc) { if (m.map) m.map.colorSpace = THREE.SRGBColorSpace; m.roughness = 0.75; m.userData.hpc = 1; }
    const lg = liteGeo(o), board = /board/i.test(o.name + '|' + (o.parent ? o.parent.name : '')), thr = { value: -1e9 };   // (the board is its own mesh: no jacket on it)
    const fullM = board ? o.material : jacketMat(o.material, r, thr), liteM = lg && lg.userData.mat ? (board ? lg.userData.mat : jacketMat(lg.userData.mat, r, thr)) : null; o.material = fullM;
    parts.push({ o, full: o.geometry, fullM, lite: lg, liteM }); });
  const g = new THREE.Group(); g.add(inner); E.scene.add(g);
  const mixer = new THREE.AnimationMixer(inner), acts = {};
  for (const c of gl.animations) { const a = mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } acts[c.name] = a; }
  const A = { g, inner, isClip: true, cur: '', full: true, clips: Object.keys(acts), acts, ts: r.ts || 1,
    want(name, fade = 0.18, speed = 1) { const a = acts[name] || acts.ride; if (!a) return; a.timeScale = speed * A.ts; if (name === A.cur) return; const old = acts[A.cur]; a.reset(); if (!ONCE.has(name)) a.time = Math.random() * a.getClip().duration; a.enabled = true; a.setEffectiveWeight(1); a.play(); if (old) a.crossFadeFrom(old, fade, false); A.cur = name; },
    again(name, speed = 1) { A.cur = ''; A.want(name, 0.12, speed); },
    pose() {}, update(dt = 1 / 60) { mixer.update(Math.min(0.1, dt)); },
    lod(full) { if (full === A.full) return; A.full = full; for (const p of parts) { if (!p.lite) continue; p.o.geometry = full ? p.full : p.lite; p.o.material = full ? p.fullM : (p.liteM || p.fullM); p.o.castShadow = false; p.o.userData.noCast = true; } } };   // (2026-12-07 night: full detail cast too: the once-per-station shadow map kept their frozen shadows, and its refresh frame drew 63k rider triangles)
  A.want('stance_idle', 0); A.lod(false);
  return A;
}
// the light body (the same grid thinning as the Mountain Bike board's light riders): all the vertices in one cell become one, the triangles that fold
// flat are dropped, the cell grows until the body is light enough; its colours are the average of the picture over each cell
function liteGeo(o) {
  const g = o.geometry; if (g.userData.liteG !== undefined) return g.userData.liteG; g.userData.liteG = null;
  if (!g.index || g.index.count < 240) return null;
  const P = g.attributes.position, pos = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { pos[i * 3] = P.getX(i); pos[i * 3 + 1] = P.getY(i); pos[i * 3 + 2] = P.getZ(i); }
  const src = g.index.array, want = Math.max(o.isSkinnedMesh ? 600 : 50, Math.floor(src.length / 3 * 0.11));
  const lg = new THREE.BufferGeometry(); for (const k of Object.keys(g.attributes)) lg.setAttribute(k, g.attributes[k]); lg.boundingSphere = g.boundingSphere; lg.boundingBox = g.boundingBox;
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < pos.length; i += 3) for (let a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], pos[i + a]); hi[a] = Math.max(hi[a], pos[i + a]); }
  const ext = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]); let map = null, idx = null;
  for (let N = 30; N >= 6; N -= 2) { const cell = ext / N, rep = new Map(), seen = new Set(), out = []; map = new Uint32Array(P.count);
    for (let v = 0; v < P.count; v++) { const key = Math.floor((pos[v * 3] - lo[0]) / cell) + Math.floor((pos[v * 3 + 1] - lo[1]) / cell) * 64 + Math.floor((pos[v * 3 + 2] - lo[2]) / cell) * 4096; let c = rep.get(key); if (c === undefined) { c = v; rep.set(key, v); } map[v] = c; }
    for (let k = 0; k < src.length; k += 3) { const a = map[src[k]], b = map[src[k + 1]], c = map[src[k + 2]]; if (a === b || b === c || a === c) continue; const s3 = [a, b, c].sort((x, y) => x - y).join(','); if (seen.has(s3)) continue; seen.add(s3); out.push(a, b, c); }
    idx = new Uint32Array(out); if (out.length / 3 <= want) break; }
  const tex = o.material && o.material.map, UV = g.attributes.uv;
  if (tex && tex.image && UV) { try { const W = 128, cv = document.createElement('canvas'); cv.width = cv.height = W; const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(tex.image, 0, 0, W, W); const px = cx.getImageData(0, 0, W, W).data; tex.updateMatrix(); const e = tex.matrix.elements;
      const sum = new Float32Array(P.count * 3), cnt = new Uint16Array(P.count), col = new THREE.Color(), fr = (x) => x - Math.floor(x);
      for (let v = 0; v < P.count; v++) { const u0 = UV.getX(v), v0 = UV.getY(v), u = fr(e[0] * u0 + e[3] * v0 + e[6]), w0 = fr(e[1] * u0 + e[4] * v0 + e[7]), w = tex.flipY ? 1 - w0 : w0, k = (Math.min(W - 1, Math.floor(w * W)) * W + Math.min(W - 1, Math.floor(u * W))) * 4, c = map[v];
        col.setRGB(px[k] / 255, px[k + 1] / 255, px[k + 2] / 255, THREE.SRGBColorSpace); sum[c * 3] += col.r; sum[c * 3 + 1] += col.g; sum[c * 3 + 2] += col.b; cnt[c]++; }
      for (let v = 0; v < P.count; v++) if (cnt[v]) { sum[v * 3] /= cnt[v]; sum[v * 3 + 1] /= cnt[v]; sum[v * 3 + 2] /= cnt[v]; }
      lg.setAttribute('color', new THREE.BufferAttribute(sum, 3)); lg.userData.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, metalness: 0, flatShading: true, envMapIntensity: 0.5 }); } catch (err) { console.warn('light rider colours', err); } }
  lg.setIndex(new THREE.BufferAttribute(idx, 1));
  return (g.userData.liteG = lg);
}
// (the lesson of the MTB board: a shader built the first time a kind of body shows freezes the picture) every rider is drawn once in both bodies
// in the lobby, behind the start where the class stands anyway; the teacher's START waits for it
let warmTm = 0;
function warmSoon() { L.warm = false; clearTimeout(warmTm); warmTm = setTimeout(warm, 300); reportModels(); }
function warm() {
  const Ls = [...R.values()].filter((r) => r.A); if (!Ls.length) { L.warm = true; reportModels(); return; }
  try { for (const full of [true, false]) { Ls.forEach((r, i) => { r.A.lod(i === 0 ? !full : full); r.A.g.visible = true; }); E.renderer.compile(E.scene, E.camera); } } catch (err) { console.warn('warm', err); }
  Ls.forEach((r) => r.A.lod(false)); L.warm = true; reportModels();
}

// ---------- the phones' runs ----------
function netUp(id, m) {
  const r = R.get(id); if (!r) return; r.last = now(); r.gone = false;
  if (m.t === 'p' && Array.isArray(m.b)) { const t = L.go ? Math.round(now() - L.go) : 0; r.rec.push([t, m.b]);
    for (const b of m.b) { if (!Array.isArray(b) || b.length < 15) continue; const last = r.buf[r.buf.length - 1]; if (!last || b[0] >= last[0]) r.buf.push(b); } }
  else if (m.t === 'fin') { r.fin = { pts: m.pts | 0, right: m.right | 0, asked: m.asked | 0 }; r.rec.push([L.go ? Math.round(now() - L.go) : 0, 'fin', r.fin]); }
}
const maxS = (r) => (r.buf.length ? r.buf[r.buf.length - 1][F.s] : -1e9);
const livePts = (r) => (r.fin ? r.fin.pts : r.buf.length ? r.buf[r.buf.length - 1][F.pts] : 0);
const stalled = (r) => r.gone || (L.go && now() - r.last > STALL);

// ---------- the stations: one camera at an angle per feature ----------
function buildStations() {
  stations = []; ZONES = null;
  const HW = S.hpW; if (HW && HW.all && !HW.allIn) HW.all.then(() => { if (S.hpW === HW && L.phase === 'grid') buildStations(); });   // (Sky Peaks 2: the cameras again once the trees and houses are in)
  const g = (x, z) => (E.groundAt ? E.groundAt(x, z) + 0.2 : X.gY(x, z));
  let side = 1;
  for (const f of X.FEAT) {
    if (f.D && f.noQ) continue;   // (Sky Peaks 2: the hop between the roofs is in the roof jump's station)
    if (f.k === 'kick' && f.D) { const hop = f.onto && X.FEAT.find((h) => h.noQ && h.D); stations.push({ k: 'kick', name: f.name, a: f.s - 8, b: hop ? hop.s + hop.D + 6 : f.s + f.len + f.D + 8, v: f.onto || f.roof ? 9.5 : 9, f, hop, side: f.onto ? -1 : f.roof ? 1 : (side = -side) }); }   // (its flight is fixed; the farmhouse beside each roof stands on the other side)
    else if (f.k === 'kick') { const end = f.s + f.len + (f.table || 0) + f.back + f.T * 11 + 2; stations.push({ k: 'kick', name: f.name, a: f.s - 8, b: end, v: 9, f, side: (side = -side) }); }
    else if (f.k === 'rail') stations.push({ k: 'rail', name: f.name, a: f.a - 6, b: f.b + 6, v: 8, f, side: (side = -side) });
    else if (f.k === 'pipe' && X.PIPE_A < 1e8) { const m = (X.PIPE_A + X.PIPE_B) / 2; stations.push({ k: 'pipe', name: 'HALFPIPE', a: X.PIPE_A - 4, b: m, v: 8, half: 0, side: 1 }, { k: 'pipe', name: 'HALFPIPE', a: m, b: X.PIPE_B + 6, v: 8, half: 1, side: (side = -side) }); }
    else if (f.k === 'big') stations.push({ k: 'big', name: X.BIG.name || 'BIG AIR', a: X.BIG.s - 14, b: X.BIG.s + X.BIG.len + 98, v: 14, side: (side = -side) });
  }
  const last = stations.length ? stations[stations.length - 1].b : 0;
  stations.push({ k: 'finish', name: 'FINISH', a: Math.max(last + 2, X.STOP_Z - 40), b: X.STOP_Z + 2, v: 9, side: 1 });
  const t0 = performance.now(), moved = [];
  if (HW && HW.showAll) HW.showAll();
  E.scene.updateMatrixWorld(true);
  for (const st of stations) { const s0 = st.side; let ok = false;
    // (the gap jump of the 8-phone test: a pole filled the middle of the picture) the camera keeps a clear view of the line: the other side, or higher
    if (S.hpC && st.k === 'big') { ok = trackFor(st); if (!ok) moved.push('BIG AIR: no clear ride-along'); continue; }
    // (Sky Peaks 2: the deep forest starts 6.8 m from the line in world 1: the cameras there stand on the piste's edge, or a little higher)
    const hw = S.hpC && (st.k === 'kick' || st.k === 'rail') ? edgeAt(st) - 0.7 : 1e9, spots = S.hpC ? [[s0, 0, hw], [-s0, 0, hw], [s0, 1.5, hw], [-s0, 1.5, hw], [s0, 0, hw * 0.7], [-s0, 0, hw * 0.7], [s0, 3, hw], [-s0, 3, hw], [s0, 5, hw * 0.7], [-s0, 5, hw * 0.7]] : [[s0, 0], [-s0, 0], [s0, 3], [-s0, 3], [s0, 6]];
    for (const [sd, dy, mx] of spots) { st.side = sd; camFor(st, g); if (mx < Math.abs(st.pos.x) && !st.hop) st.pos.x = sd * mx; st.pos.y += dy; if (st.pos && sightOK(st)) { ok = true; if (sd !== s0 || dy) moved.push(st.name + (sd !== s0 ? " other side" : "") + (dy ? " +" + dy + " m" : "")); break; } }
    if (!ok) { st.side = s0; camFor(st, g); } }
  console.log("[hpcast] station cameras", Math.round(performance.now() - t0), "ms", moved.length ? "moved: " + moved.join(", ") : "all clear");
}
// (Sky Peaks 2) half the piste's width where a station's camera stands (course.json piste.edge: [z, half width])
function edgeAt(st) { const L = S.hpC.piste && S.hpC.piste.edge; if (!L) return 9; const z = st.pos ? st.pos.z : st.b, z0 = st.a, z1 = Math.max(st.b, z); let w = 9; for (const [q, h] of L) if (q >= z0 - 12 && q <= z1 + 12) w = Math.min(w, h); let last = L[0][1]; for (const [q, h] of L) { if (q > (z0 + z1) / 2) break; last = h; } return Math.min(w, last); }
// (Sky Peaks 2) the Big Air's ride-along: the offset beside the line that sees the rider all the way (the island's rock spires stand beside the ramp)
function trackFor(st) {
  const B = X.BIG, lip = B.s + B.len, F0 = S.hpC.sections.find((c) => c.id === 'big'), PT = F0.flight.path, hAt = (z) => { for (let i = 1; i < PT.length; i++) if (z <= PT[i][0]) { const [a, p] = PT[i - 1], [b, q] = PT[i]; return p + (q - p) * Math.max(0, (z - a) / (b - a)); } return 0; };
  let best = null; for (const off of [12, 9.5, 14.5, 7.5]) for (const sd of [st.side, -st.side]) for (const up of [0, 3]) { let n = 0, m = 0; for (let tz = lip + 2; tz < lip + B.D + 8; tz += 5) { m++; const c = new THREE.Vector3(sd * off, trackY(sd * off, tz) + up, tz), z = tz - 2, r = new THREE.Vector3(0, -z * S.SL + hAt(z) + 0.7, z); if (clear2(c, r)) n++; } if (!best || n > best.n) best = { n, m, off, sd, up }; if (n === m) break; }
  st.side = best.sd; st.off = best.off; st.up = best.up; camFor(st, (x, z) => (E.groundAt ? E.groundAt(x, z) + 0.2 : X.gY(x, z))); st.pos.x = best.sd * best.off; st.pos.y = trackY(st.pos.x, st.pos.z) + best.up; console.log('[hpcast] big air ride-along', JSON.stringify(best)); return best.n === best.m; }
const trackY = (x, z) => { const gr = (a, b) => (E.groundAt ? E.groundAt(a, b) + 0.2 : X.gY(a, b)); return Math.max(gr(0, z), gr(x, z) + 1.5) + 5.5; };
// (both ways: a camera inside a tree or a rock sees out through the back faces; from the rider's side its front faces are in the way)
function clear2(a, b) { RC = RC || new THREE.Raycaster(); RC.camera = E.camera; RC.params.Points = { threshold: 0 }; RC.params.Line = { threshold: 0 };
  for (const [p, q, n0, n1] of [[a, b, 0.3, 1.6], [b, a, 1.6, 0]]) { const d = q.clone().sub(p), len = d.length(); RC.set(p, d.normalize()); RC.near = n0; RC.far = Math.max(n0 + 0.1, len - n1);
    if (RC.intersectObjects(E.scene.children, true).find((h) => h.object.isMesh && !h.object.isSkinnedMesh && vis(h.object) && !(h.object.material && h.object.material.transparent && h.object.material.opacity < 0.5))) return false; }
  return true; }
// nothing solid between the camera and its look point, or the middle of its stretch of the line (riders are not built yet; particles and lines do not count)
let RC = null;
function sightOK(st) {
  RC = RC || new THREE.Raycaster(); RC.camera = E.camera;   // (sprites need it)
  try { return sight(st); } catch (err) { console.warn('[hpcast] sight check', err); return true; }
}
function sight(st) {
  const ln = (z, h) => new THREE.Vector3(X.X(z), -z * S.SL + X.V(z) + h, z), m = (st.a + st.b) / 2, pts = [st.look, ln(m, 1.0), ln(st.a + (st.b - st.a) * 0.25, 1.0), ln(st.a + (st.b - st.a) * 0.75, 1.0)];   // (the line where the camera will turn)
  if (st.k === 'big' && X.BIG) { const lip = X.BIG.s + X.BIG.len; pts.push(ln(lip - 6, 2.5), ln(lip + 15, 8), ln(lip + 35, 11)); }   // (the big air's flight)
  RC.params.Points = { threshold: 0 }; RC.params.Line = { threshold: 0 };
  for (const p of pts) { const d = p.clone().sub(st.pos), len = d.length(); RC.set(st.pos, d.normalize()); RC.near = 0.5; RC.far = Math.max(0.6, len - 2.5);
    const hit = RC.intersectObjects(E.scene.children, true).find((h) => h.object.isMesh && !h.object.isSkinnedMesh && vis(h.object) && !(h.object.material && h.object.material.transparent && h.object.material.opacity < 0.5));
    if (hit) return false; if (S.hpC && p !== st.look && !clear2(st.pos, p)) return false; }
  return true;
}
function vis(o) { for (; o; o = o.parent) if (!o.visible) return false; return true; }
// where each station's camera stands, and where it looks; it pans a little after the line (st.pan) and drifts slowly while it waits
function camFor(st, g) {
  const { X: RX } = X, cl = (z, x, y) => { let px = x, py = y; if (X.inGap && X.inGap(z)) { const hw = X.gapHW(z) - 2, cx = RX(z); px = cx + Math.max(-hw, Math.min(hw, x - cx)); if (S.gap && (S.gap.kind === 'tunnel' || S.gap.kind === 'icecave')) py = Math.min(py, g(cx, z) + S.gap.h - 1.4); } return [px, py]; };
  let pz, px, py, lz, lx, ly, fov = 62, pan = 0.45;
  if (st.k === 'kick' && st.f.D) { const f = st.f, lip = f.s + f.len; pz = st.hop ? st.hop.s + 1 : lip + f.D + 3; const h = X.roofH ? Math.max(X.roofH(pz), X.roofH(pz - 3)) : 0; px = st.side * (st.hop ? 10.5 : 8.5); py = g(0, pz) + (h ? h + 2.2 : 5.4); lz = st.hop ? lip + 9 : lip + 3; lx = 0; ly = g(0, lz) + (f.lip || 1) + f.H * (st.hop ? 0.35 : 0.5); if (f.D > 19.5 || st.hop) pan = 0.6; }   // (Sky Peaks 2: past the landing; at the two houses over the lane between them, above the eaves)
  else if (st.k === 'kick') { const f = st.f, land = f.s + f.len + (f.table || 0) + f.T * 4.5; pz = land + 3; px = RX(pz) + st.side * 8.5; py = g(RX(pz), pz) + 5.4; lz = f.s + f.len + (f.table || 0) * 0.5 + 2; lx = f.x || RX(lz); ly = g(lx, lz) + (f.lip || 1) + f.H * 0.5; }   // (5.4 m up: over the piste's banner boards; at 4.2 m one filled a corner of the frame)
  else if (st.k === 'rail') { const f = st.f, m = (f.a + f.b) / 2; pz = m + 3; px = (f.x || RX(pz)) + st.side * 9.5; py = g(RX(pz), pz) + 3.4; lz = m - 2; lx = f.x || RX(lz); ly = g(lx, lz) + 0.9; pan = 0.55; }
  else if (st.k === 'pipe') { const cx = S.pipeX || 0, base = (z) => -z * S.SL + X.V(z);
    if (!st.half) { pz = st.b + 3; px = cx; py = base(pz) + S.R + S.WALLV + 1.2; lz = st.a + 14; lx = cx; ly = base(lz) + 2.4; fov = 64; pan = 0.4; }   // (2026-12-07: from the pipe's middle, over the riders' heads, them coming at it; it was high in the mouth, watching their backs)   // (high in the pipe's mouth: past its DROP IN arch, which filled the first test's frame)
    else { pz = (st.a + st.b) / 2 + 6; px = cx + st.side * (X.W() + X.DECK * 0.55); py = base(pz) + S.R + S.WALLV + 2.6; lz = (st.a + st.b) / 2 - 4; lx = cx - st.side * 1.5; ly = base(lz) + 2.2; fov = 66; pan = 0.55; } }
  else if (st.k === 'big') { const B = X.BIG, lip = B.s + B.len; pz = lip + 2; px = RX(pz) + st.side * 12; py = Math.max(g(RX(pz), pz), g(px, pz) + 1.5) + 5.5; lz = lip - 8; lx = RX(lz); ly = g(lx, lz) + 2; fov = 60; pan = 0.85; st.track = 1; }   // (2026-12-07, round 3: it rides along beside the flight, see update())   // (2026-12-07: beside the top of the flight, 14 m out, level with it: the riders' tricks big; it stood 34 m below the kicker)   // (down by the landing, inside the piste (24 m out stood in the trees), looking back up at the kicker and the flight)
  else if (st.k === 'finish') { pz = X.STOP_Z + 9; px = RX(pz) + 3.5; py = g(RX(pz), pz) + 3.4; lz = X.STOP_Z - 10; lx = RX(lz); ly = g(lx, lz) + 0.8; fov = 64; pan = 0.3; }
  [px, py] = cl(pz, px, py);
  st.pos = new THREE.Vector3(px, py, pz); st.look = new THREE.Vector3(lx, ly, lz); st.fov = fov; st.pan = pan;
}
function gridShot(snap) {
  const z = 10, g = E.groundAt ? E.groundAt(X.X(z) + 6, z) + 0.2 : 0;
  L.camPos = new THREE.Vector3(X.X(z) + 6, g + 3.4, z); L.camLook = new THREE.Vector3(X.X(-10), (E.groundAt ? E.groundAt(X.X(-10), -10) : 0) + 1, -10); L.camFov = 62;
  if (snap) E.snapCam();
}

// ---------- the line ----------
function regrid() {
  const Ls = [...R.values()].sort((a, b) => a.slot - b.slot || a.idx - b.idx); Ls.forEach((r, i) => { r.slot = i; });
  L.sp = Ls.length > 1 ? Math.max(2.6, Math.min(4.2, 52 / (Ls.length - 1))) : 4.2;
  for (const r of Ls) { r.off = r.off0 = r.off1 = r.slot * L.sp; r.lat = 0; r.dir = 0; }
  L.order = Ls.map((r) => r.id); towerSoon();
}
// the re-sort after a station: the highest points in front (ties keep their places). (2026-12-07 night, Michal: "make the offset even in how far the players are
// from each other": the slide used to run while the next station was being ridden: riders rewound 10–40 m through the jumps and the line had 25 m holes;
// the camera cuts away and hides everyone here anyway, so the new order is simply in place when the line comes back: evenly spaced, slot × L.sp)
function resort() {
  const Ls = [...R.values()].sort((a, b) => livePts(b) - livePts(a) || a.slot - b.slot);
  Ls.forEach((r, i) => { r.slot = i; r.off = r.off0 = r.off1 = i * L.sp; r.lat = 0; r.dir = 0; });
  L.slide0 = -1e9; L.order = Ls.map((r) => r.id); towerSoon();
}
function slideTick() {
  if (L.slide0 < 0) return; const u = Math.min(1, (now() - L.slide0) / (SLIDE * 1000)), k = ease(u);
  for (const r of R.values()) { r.off = r.off0 + (r.off1 - r.off0) * k; r.lat = r.dir * 1.4 * Math.sin(Math.PI * u); }
  if (u >= 1) { L.slide0 = -1e9; for (const r of R.values()) { r.off = r.off1; r.lat = 0; r.dir = 0; } }
}

// ---------- the run ----------
function go() {
  if (L.phase !== 'grid') return; L.phase = 'start'; L.go = now(); L.H = 1; L.si = -1; L.doneSent = false;
  for (const r of R.values()) { r.last = now(); r.buf.length = 0; r.rec.length = 0; r.fin = null; }
  if (L.fake) L.fake.t0 = now();
  E.banner('GET READY', '', 900); [3, 2, 1].forEach((n, i) => setTimeout(() => E.banner(String(n), '', 700), 1000 + i * 900)); setTimeout(() => E.banner('GO!', '', 800), 1000 + 3 * 900);
  caption('THE START', `${R.size} RIDERS`);
}
function nextStation() {
  const prev = L.st; L.si++; const st = stations[L.si]; if (!st) { finishAll(); return; }
  L.reps = prev ? bestTricks(prev) : []; L.rep = null;
  L.st = st; L.phase = 'wait'; L.wait0 = now(); for (const r of R.values()) r.late = false;
  L.camPos = st.pos.clone(); L.camLook = st.look.clone(); L.camFov = st.fov; E.snapCam();
  for (const r of R.values()) if (r.A) { r.A.g.visible = false; r.A.lod(false); }   // (light bodies at the cut: its frame also redraws the shadow map; full ones left over made it 215k)
  caption(st.name, 'UP NEXT');
  if (L.reps.length) startReplay();
}
// (Michal, 2026-12-07, after the 20-rider video: "Empty waits" at a feature before the riders came) the wait shows a replay instead: every trick in the air
// over the station just ridden, by the points it scored, best first (one per rider, the three best at most)
const REPK = 0.5;   // (slow motion: half the station's speed)
function bestTricks(st) {
  const out = [];
  for (const r of R.values()) { if (!r.A || r.late || stalled(r)) continue; const B = r.buf; let best = null;
    for (let i = 0; i < B.length; i++) { const p = B[i]; if (p[F.s] < st.a || p[F.s] > st.b) continue; if (!AIRS[p[F.ph]] || !p[F.tr]) continue;
      let j = i; while (j + 1 < B.length && AIRS[B[j + 1][F.ph]]) j++;
      let k = j; while (k + 1 < B.length && B[k + 1][F.s] < B[j][F.s] + 14) k++;   // (the phone sends a trick's points 6–11 m after the landing: 2.5 m found none, no replay ever ran)
      const gain = B[k][F.pts] - (i > 0 ? B[i - 1][F.pts] : 0), tr = B[j][F.tr] || p[F.tr];
      if (gain > 0 && (!best || gain > best.gain)) best = { r, gain, tr, s0: p[F.s], s1: B[j][F.s], i, j };
      i = j; }
    if (best && best.tr !== 'OOPS') out.push(best); }
  out.sort((a, b) => b.gain - a.gain); return out.slice(0, 3).map((o) => ({ ...o, v: st.v * (st.k === 'big' ? 0.8 : REPK), side: st.side || 1 }));   // (the big air's 95 m flight: 0.8, ~9 s)
}
function startReplay() {
  const o = L.reps.shift(); if (!o) { L.rep = null; return; }
  const r = o.r, B = r.buf, a = B[o.i], top = B.slice(o.i, o.j + 1).reduce((m, p) => (p[F.y] > m[F.y] ? p : m), a), sm = top[F.s];
  const P = new THREE.Vector3(X.X(sm) + top[F.d], -sm * S.SL + top[F.y] + X.V(sm) + 0.6, sm);
  let pos = null; RC = RC || new THREE.Raycaster(); RC.camera = E.camera;
  const off = P.x - X.X(sm), s0 = Math.abs(off) > 2 ? -Math.sign(off) : o.side;   // (a trick off the line (the pipe's walls): the camera on the inside, toward the middle; outside it stood in the trees)
  // (2026-12-07 night, the 20-rider video: a 1080 out of the pipe went behind a fir for a moment: the camera only checked the trick's top) the spot that
  // sees the most of the whole trick (the top and five points along it), the first one that sees all of it
  const Q = [P]; for (let k = 0; k <= 4; k++) { const p = B[Math.round(o.i + (o.j - o.i) * k / 4)], q = p[F.s]; Q.push(new THREE.Vector3(X.X(q) + p[F.d], -q * S.SL + p[F.y] + X.V(q) + 0.6, q)); }
  let best = -1;
  const inPipe = Math.abs(off) > 2, cx = X.X(sm);   // (a pipe trick: first from the pipe's own middle line, higher and further back: the firs on the decks are then behind the rider, not in front)
  const C = (inPipe ? [[0, 2.5, 9], [0, 5, 11], [-Math.sign(off) * 3, 3, 9]].map(([dx, dy, dz]) => new THREE.Vector3(cx + dx, P.y + dy, P.z + dz)) : []).concat([[s0, 1.6, 4], [s0, 4, 5], [-s0, 1.6, 4], [-s0, 4, 5], [s0, 7, 2]].map(([sd, dy, dz]) => new THREE.Vector3(P.x + sd * 7.5, P.y + dy, P.z + dz)));
  for (const c of C) { if (!repSight(c, P)) continue; const n = Q.reduce((m, q) => m + (repSight(c, q) ? 1 : 0), 0); if (n > best) { best = n; pos = c; } if (n === Q.length) break; }
  if (!pos) pos = new THREE.Vector3(P.x + o.side * 6, P.y + 9, P.z + 3);
  L.rep = { r, s: Math.max(o.s0 - 9, B[0][F.s]), s1: Math.min(o.s1 + 7, B[B.length - 1][F.s]), v: Math.max(4, o.v), pos, P, t0: now(), tr: o.tr, done: false };
  r.trK = ''; caption('REPLAY', `${r.name} · ${o.tr}`);
}
function repSight(c, P) {
  try { const d = P.clone().sub(c), len = d.length(); RC.set(c, d.normalize()); RC.near = 0.3; RC.far = Math.max(0.5, len - 1.2);
    const hit = RC.intersectObjects(E.scene.children, true).find((h) => h.object.isMesh && !h.object.isSkinnedMesh && vis(h.object) && !(h.object.material && h.object.material.transparent && h.object.material.opacity < 0.5));
    if (hit) return false; const g = E.groundAt ? E.groundAt(c.x, c.z) : -1e9; return c.y > g + 1; } catch (err) { return true; }
}
function repTick(dt) {
  const o = L.rep; if (!o || o.done) return; o.s += o.v * dt;
  if (o.s >= o.s1) { o.r.A.g.visible = false; if (L.reps.length && !L.ready) startReplay(); else { o.done = true; L.rep = null; caption(L.st.name, 'UP NEXT'); L.camPos = L.st.pos.clone(); L.camLook = L.st.look.clone(); L.camFov = L.st.fov; E.snapCam(); } }
}
// (first test, 3 bot phones: waiting until every phone had ridden past the whole feature left 10–15 s of empty course at each one) a rider is ready
// once their phone has ridden 60 % of what the board will show of them here; the rest comes in while the line rides (headMove keeps it behind)
function readyFor(r, st) {
  if (r.fin || stalled(r)) return true; const tail = Math.max(0, ...[...R.values()].map((x) => x.off1)), o = r.off1;
  return maxS(r) >= Math.min(st.b + tail - o, st.a - LEAD - o + 0.6 * (st.b - st.a + LEAD + tail));
}
function playStation() {
  const st = L.st; L.phase = 'play'; L.play0 = now(); L.H = st.a - LEAD; L.fullN = 2;   // (every station starts with 2 full-detail riders; the governor in the riders' loop adds more while there is room)
  for (const r of R.values()) if (!readyFor(r, st)) r.late = true;
  if (L.slide0 === -1) L.slide0 = now();
  caption(st.name, st.k === 'finish' ? 'THE FINISH' : `${R.size} RIDERS`);
}
function finishAll() { if (L.phase === 'pod' || L.phase === 'done') return; L.phase = 'rows'; L.endT = now(); caption('FINISH', 'THE RESULTS'); }
function endRun() { if (L.phase === 'grid' || L.phase === 'pod' || L.phase === 'done') return; L.si = stations.length - 1; L.st = stations[L.si]; for (const r of R.values()) r.late = false; L.camPos = L.st.pos.clone(); L.camLook = L.st.look.clone(); L.camFov = L.st.fov; E.snapCam(); finishAll(); L.endT = now() - 2000; }
function results() {
  const Ls = [...R.values()].sort((a, b) => livePts(b) - livePts(a) || a.slot - b.slot); let place = 0, prev = null;
  return Ls.map((r, i) => { const p = livePts(r); if (p !== prev) { place = i + 1; prev = p; } return { id: r.id, name: r.name, rider: r.rider, place, pts: p, right: r.fin ? r.fin.right : 0, asked: r.fin ? r.fin.asked : 0 }; });
}
async function podium() {
  L.phase = 'pod'; caption('', ''); ui.tower.classList.add('off'); for (const r of R.values()) if (r.tag) r.tag.style.display = 'none';
  const res = results(), top = res.slice(0, 3), at = new THREE.Vector3(X.X(X.STOP_Z + 13), 0, X.STOP_Z + 13); at.y = E.groundAt ? E.groundAt(at.x, at.z) + 0.2 : X.gY(at.x, at.z);
  if (!L.pod) L.pod = X.podium(E);
  const list = top.map((o, i) => { const r = R.get(o.id); r.A.lod(true); return { step: i, actor: r.A, name: o.name, score: `${o.pts} pts`, sub: o.place === 1 ? 'WINNER' : `#${o.place}`, cheer: i === 0 }; });
  if (list.length) L.pod.show(list, at);
  setTimeout(() => { if (L.phase === 'pod' && !L.doneSent) { L.doneSent = true; post({ cast: 'done', list: res }); } }, 3500);
}
function again() {
  if (L.pod) L.pod.hide(); ui.tower.classList.remove('off');
  L.phase = 'grid'; L.go = 0; L.si = -1; L.st = null; L.H = 1; L.doneSent = false; L.slide0 = -1e9; newLooks();
  for (const r of R.values()) { r.buf.length = 0; r.rec.length = 0; r.fin = null; r.late = false; r.gone = false; r.trT = 0; if (r.A) { r.A.lod(false); r.A.again('stance_idle'); } }
  if (L.fake) L.fake.t0 = 0;
  regrid(); gridShot(true); caption('', '');
}

// the logic that must go on in a hidden tab too (dt in seconds)
function tickLogic(dt) {
  if (L.fake) fakeTick();
  if (L.phase === 'grid') return;
  if (L.go && now() - L.rankT > 2000) { L.rankT = now(); const res = [...R.values()].sort((a, b) => livePts(b) - livePts(a) || a.slot - b.slot); res.forEach((r, i) => post({ cast: 'to', id: r.id, m: { t: 'rank', p: i + 1, n: res.length } })); towerSoon(); }
  if (L.phase === 'start') { const tail = Math.max(0, ...[...R.values()].map((r) => r.off)); headMove(dt, 9, true); if (L.H - tail >= 6 || R.size === 0 || now() - L.go > 60000) { resort(); nextStation(); } }
  else if (L.phase === 'wait') { const st = L.st, Ls = [...R.values()]; repTick(dt); L.ready = Ls.every((r) => readyFor(r, st));
    if ((L.ready && !L.rep) || now() - L.wait0 > WAITMAX + (L.rep ? 6000 : 0)) { if (L.rep) { L.rep.r.A.g.visible = false; L.rep = null; L.reps = []; L.camPos = st.pos.clone(); L.camLook = st.look.clone(); L.camFov = st.fov; E.snapCam(); } playStation(); } }
  else if (L.phase === 'play') { const st = L.st, tail = Math.max(0, ...[...R.values()].filter((r) => !r.late && !stalled(r)).map((r) => r.off)); headMove(dt, st.v * (L.seen ? 1 : 2.5), false);   // (2026-12-07, "empty waits": nobody in the picture yet (the line still riding in from LEAD m up), 2.5x)
    const T = (st.b - st.a + LEAD + tail) / st.v;
    if (st.k === 'finish') { if (L.H - tail >= st.b + 1 || now() - L.play0 > T * 1500 + 8000) finishAll(); }
    else if (L.H - tail >= st.b || now() - L.play0 > T * 1500 + 6000) { resort(); nextStation(); } }
  else if (L.phase === 'rows') { if (now() - L.endT > 3500) podium(); }
}
// the head moves at the station's speed, but never further than every (on-time, still connected) rider's phone has ridden: nobody is drawn past their data
function headMove(dt, v, live) {
  let lim = 1e9; for (const r of R.values()) { if (r.late || stalled(r) || r.fin) continue; const m = Math.max(live ? 1 : -1e9, maxS(r)); lim = Math.min(lim, m + r.off); }
  const room = lim - L.H, k = room > 6 ? 1 : Math.max(0, room / 6);
  L.H += v * k * dt;
}

// ---------- every frame ----------
function update(e, dt, rdt) {
  L.frameT = now(); tickLogic(rdt); slideTick();
  const run = L.phase !== 'grid' && L.phase !== 'pod' && L.phase !== 'done';
  // the camera: the station's, turning a little toward the middle of the line in its field
  if (L.phase === 'pod') { E.renderer.shadowMap.autoUpdate = true; if (L.pod) L.pod.update(dt, rdt); }
  else { const st = L.st;
    // (the Big Air) the camera rides along 12 m beside the line, a little ahead of the riders in the picture
    if (L.phase === 'play' && st && st.track && L.cen && L.seen) { const tz = Math.max(st.pos.z, L.cen.z + 2), lx0 = X.X(tz), tx = lx0 + st.side * (st.off || 12), gr = (x, z) => (E.groundAt ? E.groundAt(x, z) + 0.2 : X.gY(x, z));
      const T = L.trk || (L.trk = new THREE.Vector3()); T.set(tx, Math.max(gr(lx0, tz), gr(tx, tz) + 1.5) + 5.5 + (st.up || 0), tz); L.camPos.lerp(T, 1 - Math.exp(-rdt * 1.2));
      if (L.camLook.distanceToSquared(L.cen) > 100) L.camLook.copy(L.cen); }
    const look = L.camLook.clone();
    if ((L.phase === 'play' || L.phase === 'start' || L.phase === 'rows') && L.cen) look.lerp(L.cen, L.phase === 'start' ? 0.5 : st ? st.pan : 0.4);
    if (L.phase === 'wait' && !L.rep) { const u = (now() - L.wait0) / 1000; look.x += Math.sin(u * 0.25) * 1.2; }
    if (L.phase === 'wait' && L.rep) { const o = L.rep, fresh = !o.cut; if (fresh) { o.cut = true; o.look = o.P.clone(); L.camPos = o.pos.clone(); L.camLook = o.P.clone(); L.camFov = 52; E.cam(o.pos, o.look, 7, 52); E.snapCam(); }
      if (o.r.A.g.visible) o.look.lerp((o.tmp || (o.tmp = new THREE.Vector3())).copy(o.r.A.g.position).setY(o.r.A.g.position.y + 0.7), Math.min(1, rdt * 6)); look.copy(o.look); E.cam(o.pos, look, 7, 52); }
    else E.cam(L.camPos, look, 2.6, L.camFov); E.focus = L.camPos.distanceTo(look);
    // (the shadows: riders cast none and the station cameras stand still, so the sun's shadow map is drawn once per station, not every frame: the 8-phone
    // test peaked at 140k triangles, 45k of them the shadow pass) the sun follows the station's own look point, not the pan
    const SM = E.renderer.shadowMap; if (!L.shA) L.shA = new THREE.Vector3(1e9, 0, 0);
    L.shFrame = false; if (L.shA.distanceToSquared(L.camLook) > 0.25) { L.shA.copy(L.camLook); SM.needsUpdate = true; L.shFrame = true; } E.focusAt = L.shA; SM.autoUpdate = false; }
  // the riders
  E.camera.updateMatrixWorld(); PM.multiplyMatrices(E.camera.projectionMatrix, E.camera.matrixWorldInverse); FR.setFromProjectionMatrix(PM);
  const cp = E.camera.position, shown = []; let cx = 0, cy = 0, cz = 0, cn = 0;
  for (const r of R.values()) { const A = r.A; if (!A) continue;
    if (L.phase === 'pod') { if (!A.g.visible) continue; const inPod = L.pod && L.pod.list.some((x) => x.actor === A); if (!inPod) { placeRow(r, rdt); A.lod(false); } continue; }   // (the rows behind the podium: light bodies; the 8-phone test peaked at 125k with them full)
    const rp = L.phase === 'wait' && L.rep && L.rep.r === r, s = rp ? L.rep.s : L.phase === 'grid' ? 1 - r.off : L.H - r.off; r.ds = s;
    const ok = (L.phase === 'grid' || L.phase === 'start' || L.phase === 'play' || L.phase === 'rows' || rp) && place(r, s, rdt);
    A.g.visible = ok && FR.intersectsSphere(sph(A.g.position));
    if (A.g.visible) { const d = A.g.position.distanceTo(cp); shown.push([d, r]); if (L.st ? (s > L.st.a - 6 && s < L.st.b + 6) : true) { cx += A.g.position.x; cy += A.g.position.y; cz += A.g.position.z; cn++; } }
  }
  L.seen = shown.length;   // (how many riders are in the picture: none = the line fast-forwards to the station)
  if (cn) { const c = (L.cen || (L.cen = new THREE.Vector3())).set(cx / cn, cy / cn + 0.6, cz / cn); } else if (L.cen && L.phase !== 'rows') L.cen.copy(L.camLook);
  // (the full bodies: 8k triangles each; over 95k two fewer at once, over 88k one fewer every 0.4 s, back up under 70k (one more = +7k), never fewer than one)
  const tn = now(), ft = E.tris || 0; if (L.fullN == null) L.fullN = 2; if (ft > 95000 && L.fullN > 1) { L.fullN = Math.max(1, L.fullN - 2); L.lodT = tn; }   // (2026-12-07 night: over the 100k budget = down at once, not in 400 ms steps)
  else if (tn - (L.lodT || 0) > 400) { L.lodT = tn; if (ft > 88000 && L.fullN > 1) L.fullN--; else if (ft < 70000 && L.fullN < FULLN) L.fullN++; }
  shown.sort((a, b) => a[0] - b[0]); shown.forEach(([, r], i) => r.A.lod(!L.shFrame && i < L.fullN));   // (the cut's frame also draws the shadow map: 136k with full riders)
  for (const r of R.values()) if (r.A && r.A.g.visible && !(L.phase === 'pod' && L.pod && L.pod.list.some((x) => x.actor === r.A))) r.A.update(L.phase === 'wait' && L.rep && L.rep.r === r ? rdt * REPK : rdt);   // (the podium's three: updated by the podium)
  tagsTick(run || L.phase === 'grid'); X.tick(rdt);
}
const _sph = { center: null, radius: 1.6 };
function sph(p) { if (!_sph.center) _sph.center = new THREE.Vector3(); _sph.center.copy(p).setY(p.y + 0.7); return _sph; }
// one rider where their own run was at s (the friend replay of the phone game, by the metre); before their first sample: standing at the start;
// past their last one (finished): standing in the finish rows; past a still-coming one: not drawn
function place(r, s, rdt) {
  const A = r.A, B = r.buf, g = A.g;
  if (!B.length || s < B[0][F.s]) { if (L.phase !== 'grid' && L.phase !== 'start') return false; const z = Math.min(s, 1), x = X.X(z) + r.lat; g.position.set(x, (E.groundAt ? E.groundAt(x, z) + 0.2 : X.gY(x, z)), z); g.rotation.set(0, 0, 0); g.rotateX(X.SLA()); A.want('stance_idle'); r.pose = null; return true; }
  const last = B[B.length - 1];
  if (s > last[F.s] + 0.2) { if (r.fin || (L.phase === 'rows' && last[F.ph] === 'stop')) { placeRow(r, rdt); return true; } return false; }
  let lo = 0, hi = B.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (B[m][F.s] <= s) lo = m; else hi = m; }
  const A0 = B[lo], A1 = B[hi], k = A1[F.s] - A0[F.s] > 1e-4 ? Math.max(0, Math.min(1, (s - A0[F.s]) / (A1[F.s] - A0[F.s]))) : 0, same = A0[F.ph] === A1[F.ph], Fr = k < 0.5 ? A0 : A1;
  const Lr = (i) => A0[i] + (A1[i] - A0[i]) * k, Ang = (i) => (same ? Lr(i) : Fr[i]);
  const x0 = X.X(s) + Lr(F.d), off = r.lat * pipeK(s) + LAT_MAX * Math.cos(Math.PI * r.off / (L.sp || 4)) * openK(s), x = x0 + off, dy = off && E.groundAt ? E.groundAt(x, s) - E.groundAt(x0, s) : 0, y = -s * S.SL + Lr(F.y) + X.V(s) + dy;
  if (A1[F.s] - A0[F.s] > 3 && k > 0 && k < 1) return false;   // (a jump in the data: hidden across it, like the friend on the phone)
  g.position.set(x, y, s); g.rotation.set(0, 0, 0); g.rotateX(X.SLA()); g.rotateZ(Ang(F.roll)); g.rotateY(Ang(F.head)); g.rotateX(-Ang(F.pitch)); if (Ang(F.fr)) g.rotateZ(Ang(F.fr));
  const air = !!AIRS[Fr[F.ph]]; if (air) { g.rotateY(Ang(F.spin)); g.rotateZ(Ang(F.cork)); g.rotateX(Ang(F.flip)); }
  if (Fr[F.ph] !== 'rail') pushOut(g, air ? 1.3 : 0.6, r, rdt); else railClear(g, r);
  const cl = Fr[F.cl] || 'ride'; if (cl !== A.cur) A.want(cl, cl.startsWith('grab_') ? 0.1 : 0.18, Fr[F.cs] || 1);
  const tr = Fr[F.tr]; if (air && tr && tr !== r.trK) { r.trK = tr; r.trT = now(); r.trTxt = tr; } if (!air && !tr) r.trK = '';
  return true;
}
// the finish rows: five abreast, in the order of the line, facing down the hill, cheering
// how deep a point (x, y, z) is in the course's own solid, and the shortest way out (_po: depth, out x, out y). Inside the halfpipe: its flat (up), its
// round walls (toward the circle's centre: the wall's top is almost vertical, up would hardly move a rider), the wall's top and the decks (in or up,
// the shorter), the blue coping on each lip (in or up). Outside it: the slope (up; kickers and rails are not in it)
const _po = [0, 0, 1];
function penAt(x, y, z) {
  const S0 = X.S, px = S0.pipeX || 0, o = _po; o[0] = 0; o[1] = 0; o[2] = 1;
  if (!(z > X.PIPE_A - 0.5 && z < X.PIPE_B + 0.5 && Math.abs(x - px) < X.W() + X.DECK)) {   // (the pipe's own shape to half a metre past each end: the ramp starts at its full height)
 let p = X.gY(x, z) - y; const base = -z * S0.SL + X.V(z), ad = Math.abs(x - px);
    // the pipe's end ramps: each profile point (ad, pipeY) runs straight down to the slope over zr(h) m (the same numbers as halfpipe.js builds them)
    if (X.PIPE_A < 1e8 && ad > S0.FLAT && ad < X.W() + X.DECK) { const dz = z >= X.PIPE_B ? z - X.PIPE_B : X.PIPE_A - z, hp = X.pipeY(ad), zz = 1.45 * hp + 0.6 * Math.max(0, hp - 0.2); if (dz < zz) p = Math.max(p, base + hp * (1 - dz / zz) - y); }
    for (const K of [...(X.KICKS || []), X.BIG]) if (K && z >= K.s && z < K.s + K.len && Math.abs(x - (K.x || 0)) < K.w / 2) p = Math.max(p, base + K.lip * Math.pow((z - K.s) / K.len, 1.7) - y);   // (the kickers)
    if (X.roofH) { const rh = X.roofH(z), a0 = Math.abs(x); if (rh && a0 < 5) p = Math.max(p, base + rh - Math.max(0, a0 - 1.7) * 0.45 - y); }   // (the two roofs: the ridge strip, then down to the eaves)
    o[0] = p; return o; }
  const sd = x < px ? -1 : 1, ad = Math.abs(x - px), h = y - (-z * S0.SL + X.V(z)), R = S0.R, FL = S0.FLAT, Wd = X.W(), top = R + S0.WALLV, CL = Wd - 0.03, CR = Wd + 0.2, CT = top + 0.1;
  const set = (p, ex, ey) => { o[0] = p; o[1] = sd * ex; o[2] = ey; return o; }, round = () => { const dx = ad - FL, dy = h - R, d = Math.hypot(dx, dy) || 1; return set(d - R, -dx / d, -dy / d); };
  if (ad >= CL && ad <= CR && h < CT && h > top - 0.35) { const up = CT - h, side = ad - CL; return up <= side ? set(up, 0, 1) : set(side, -1, 0); }   // (the coping)
  if (ad <= FL) return set(-h, 0, 1);
  if (ad <= Wd) return h < R ? round() : set(-1, 0, 1);
  if (h >= top) return set(top - h, 0, 1);
  const up = top - h; if (h >= R) { const side = ad - Wd; return up <= side ? set(up, 0, 1) : set(side, -1, 0); }
  const rd = round(); if (up < rd[0]) set(up, 0, 1); return o;
}
// the body points checked: the feet, the board every 0.2 m to its nose and tail, its edges, the middle, the head
const BODY_PTS = [[0, 0.02, 0], ...[0.2, 0.4, 0.6, 0.78].flatMap((c) => [[0, 0.02, c], [0, 0.02, -c]]), [0.14, 0.02, 0.3], [-0.14, 0.02, 0.3], [0.14, 0.02, -0.3], [-0.14, 0.02, -0.3], [0, 0.45, 0.25], [0, 0.45, -0.25], [0, 0.45, 0.55], [0, 0.45, -0.55], [0, 0.6, 0], [0, 0.9, 0], [0, 1.2, 0]], _bp = { v: null };
// a posed rider moved out of the course's solid (the deepest point first, three passes, at most cap m); a push that gets smaller eases off at 1.6 m/s
function pushOut(g, cap, r, rdt) {
  const v = _bp.v || (_bp.v = new THREE.Vector3()); let tx = 0, ty = 0;
  for (let it = 0; it < 3; it++) { g.updateMatrix(); let best = 0.01, bx = 0, by = 0;
    for (const [a, b, c] of BODY_PTS) { v.set(a, b, c).applyMatrix4(g.matrix); const p = penAt(v.x, v.y, v.z); if (p[0] > best) { best = p[0]; bx = p[1]; by = p[2]; } }
    if (best <= 0.01) break; const m = Math.min(best + 0.005, cap - Math.hypot(tx, ty)); if (m <= 0) break; g.position.x += bx * m; g.position.y += by * m; tx += bx * m; ty += by * m; }
  const P = r.push || (r.push = [0, 0]), n = Math.hypot(tx, ty), o = Math.hypot(P[0], P[1]);
  if (n >= o - 1e-4) { P[0] = tx; P[1] = ty; return; }
  const dx = P[0] - tx, dy = P[1] - ty, d = Math.hypot(dx, dy), k = d > rdt * 1.6 ? 1 - rdt * 1.6 / d : 0; P[0] = tx + dx * k; P[1] = ty + dy * k;
  g.position.x += P[0] - tx; g.position.y += P[1] - ty;
}
// on a rail: a press's nose or tail no lower than the rail's line through the feet (it went 0.12–0.16 m into the rainbow rail)
function railClear(g, r) {
  r.push = null; const z0 = g.position.z, R = (X.RAILS || []).find((q) => z0 > q.a - 1 && z0 < q.b + 1); if (!R || R.fun) return;
  const v = _bp.v || (_bp.v = new THREE.Vector3()), ry = (z) => -z * X.S.SL + (R.arch ? R.arch * Math.sin(Math.PI * Math.max(0, Math.min(1, (z - R.a) / (R.b - R.a)))) : 0);
  g.updateMatrix(); v.set(0, 0.02, 0).applyMatrix4(g.matrix); const base = v.y - ry(v.z); let pen = 0;
  for (const c of [0.78, -0.78, 0.5, -0.5]) { v.set(0, 0.02, c).applyMatrix4(g.matrix); if (Math.abs(v.x - (R.x || 0)) < 0.3) pen = Math.max(pen, ry(v.z) + base - 0.03 - v.y); }
  if (pen > 0.005) g.position.y += Math.min(0.25, pen);
}
let ZONES = null;
const pipeK = (s) => (X.PIPE_A < 1e8 ? Math.min(1, Math.max(0, (X.PIPE_A - 2 - s) / 4, (s - X.PIPE_B - 2) / 4)) : 1);   // (0 in the halfpipe, 1 a few metres out of it)
function openK(s) {
  if (!ZONES) { ZONES = []; for (const f of X.FEAT) { if (f.k === 'kick') ZONES.push([f.s, f.D && X.kEnd ? X.kEnd(f) : f.s + f.len + (f.table || 0) + f.back + f.T * 11]); else if (f.k === 'rail') ZONES.push([f.a, f.b]); }
    if (X.PIPE_A < 1e8) ZONES.push([X.PIPE_A, X.PIPE_B]); if (X.BIG && X.BIG.s != null) ZONES.push([X.BIG.s, X.BIG.s + X.BIG.len + 60]); ZONES.push([X.STOP_Z - 30, 1e9]); }
  let k = 1; for (const [a, b] of ZONES) { const d = s < a ? a - s : s > b ? s - b : 0, w = s < a ? 7 : 5; if (d < w) k = Math.min(k, d / w); }
  return k * k * (3 - 2 * k);
}
function placeRow(r, rdt) {
  const n = R.size, row = Math.floor(r.slot / 5), inRow = Math.min(5, n - row * 5), col = r.slot % 5, A = r.A, g = A.g, z = X.STOP_Z - 1.5 - row * 2.6, x = X.X(z) + (col - (inRow - 1) / 2) * 1.7, y = E.groundAt ? E.groundAt(x, z) + 0.2 : X.gY(x, z);
  if (!r.inRow) { r.inRow = true; r.rowFrom = g.position.clone(); r.rowT = 0; }
  r.rowT = Math.min(1, r.rowT + rdt / 1.2); const k = ease(r.rowT); g.position.set(r.rowFrom.x + (x - r.rowFrom.x) * k, r.rowFrom.y + (y - r.rowFrom.y) * k, r.rowFrom.z + (z - r.rowFrom.z) * k);
  g.rotation.set(0, Math.PI / 2, 0);   // (facing down the hill, to the finish camera: as on the podium)
  const want = r.slot < 3 ? 'cheer' : 'stance_idle'; if (A.cur !== want) A.want(want, 0.3);
}

// ---------- the screen: the standings tower, the station's caption, name tags ----------
function buildUi() {
  const st = document.createElement('style'); st.textContent = `
  #hpc{position:fixed;inset:0;pointer-events:none;z-index:20;font-family:'Lilita One',sans-serif;color:#fff}
  #hpc .tw{position:absolute;left:18px;top:18px;width:250px;transition:opacity .4s,transform .4s}
  #hpc .tw.off{opacity:0;transform:translateX(-30px)}
  #hpc .tw h3{margin:0 0 6px;padding:6px 12px 7px;font-weight:400;font-size:19px;letter-spacing:1px;background:linear-gradient(90deg,#7a3ff0,#a35cff);border-radius:12px 12px 4px 4px;box-shadow:0 3px 0 #3b1a7a}
  #hpc .rows{position:relative}
  #hpc .row{position:absolute;left:0;right:0;height:30px;display:flex;align-items:center;gap:7px;padding:0 9px 0 5px;border-radius:8px;background:rgba(28,16,64,.78);transition:transform .45s cubic-bezier(.3,1.4,.5,1);font-size:16px}
  #hpc .row b{width:22px;text-align:right;font-weight:400;opacity:.85}
  #hpc .row i{width:24px;height:24px;border-radius:50%;background-size:cover;background-position:center;box-shadow:0 0 0 2px var(--c)}
  #hpc .row span{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  #hpc .row em{font-style:normal;font-size:15px;color:#ffe27a}
  #hpc .row.wifi span:after{content:' · WIFI…';color:#ff9b9b;font-size:12px}
  #hpc .row.up{animation:hpUp .9s}
  @keyframes hpUp{0%{background:rgba(126,224,106,.85)}100%{background:rgba(28,16,64,.78)}}
  #hpc .cap{position:absolute;left:50%;top:18px;transform:translateX(-50%);text-align:center;transition:opacity .35s}
  #hpc .cap b{display:block;font-weight:400;font-size:40px;letter-spacing:2px;text-shadow:0 3px 0 #3b1a7a,0 0 18px rgba(0,0,0,.35)}
  #hpc .cap small{display:inline-block;margin-top:4px;padding:3px 12px 4px;border-radius:999px;background:rgba(28,16,64,.7);font-size:16px;letter-spacing:1px}
  #hpc .tag{position:absolute;left:0;top:0;transform:translate(-50%,-100%);white-space:nowrap;text-align:center;will-change:transform}
  #hpc .tag span{display:inline-block;padding:2px 8px 3px;border-radius:999px;background:rgba(28,16,64,.78);border:2px solid var(--c);font-size:14px;letter-spacing:.5px}
  #hpc .tag em{display:block;margin-top:2px;font-style:normal;font-size:15px;color:#ffe27a;text-shadow:0 2px 0 #3b1a7a}
  #hpc .tag em.bad{color:#ff8b8b}
  `; document.head.appendChild(st);
  const root = document.createElement('div'); root.id = 'hpc'; root.innerHTML = '<div class="tw"><h3>SNOWBOARD</h3><div class="rows"></div></div><div class="cap"><b></b><small></small></div><div class="tags"></div>'; document.body.appendChild(root);
  ui = { root, tower: root.querySelector('.tw'), rows: root.querySelector('.rows'), cap: root.querySelector('.cap'), tags: root.querySelector('.tags') };
  caption('', '');
}
function caption(big, small) { ui.cap.querySelector('b').textContent = big; const sm = ui.cap.querySelector('small'); sm.textContent = small; sm.style.display = small ? '' : 'none'; ui.cap.style.opacity = big || small ? 1 : 0; }
function addRiderUi(r) {
  r.row = document.createElement('div'); r.row.className = 'row'; r.row.style.setProperty('--c', r.col); r.row.innerHTML = `<b></b><i style="background-image:url(ui/mtb/head-${r.rider}.webp)"></i><span>${esc(r.name)}</span><em>0</em>`; ui.rows.appendChild(r.row);
  r.tag = document.createElement('div'); r.tag.className = 'tag'; r.tag.style.setProperty('--c', r.col); r.tag.innerHTML = `<span>${esc(r.name)}</span><em></em>`; r.tag.style.display = 'none'; ui.tags.appendChild(r.tag);
  towerSoon();
}
let towerTm = 0;
function towerSoon() { if (towerTm) return; towerTm = setTimeout(() => { towerTm = 0; tower(); }, 60); }
// the tower: live points (what the line will re-sort to); a rider who climbed flashes green
function tower() {
  const Ls = [...R.values()].sort((a, b) => (L.go ? livePts(b) - livePts(a) : 0) || a.slot - b.slot), many = Ls.length > 14, h = many ? 24 : 32;
  ui.rows.style.height = `${Ls.length * h}px`;
  Ls.forEach((r, i) => { const row = r.row; row.style.transform = `translateY(${i * h}px)`; row.style.height = `${h - 3}px`; row.style.fontSize = many ? '14px' : '16px';
    row.querySelector('b').textContent = i + 1; row.querySelector('span').textContent = r.name; row.querySelector('em').textContent = L.go ? livePts(r) : '';
    row.classList.toggle('wifi', !!(L.go && stalled(r) && !r.fin));
    if (r.place != null && i < r.place) { row.classList.remove('up'); void row.offsetWidth; row.classList.add('up'); } r.place = i; });
}
function tagsTick(on) {
  const W = innerWidth, H = innerHeight;
  for (const r of R.values()) { const t = r.tag; if (!t) continue;
    if (!on || !r.A || !r.A.g.visible) { if (t.style.display !== 'none') t.style.display = 'none'; continue; }
    V1.copy(r.A.g.position).setY(r.A.g.position.y + 1.5).project(E.camera);
    if (V1.z > 1 || Math.abs(V1.x) > 1.05 || Math.abs(V1.y) > 1.05) { t.style.display = 'none'; continue; }
    const d = r.A.g.position.distanceTo(E.camera.position), sc = Math.max(0.6, Math.min(1.15, 14 / d));
    t.style.display = ''; t.style.transform = `translate(${(V1.x * 0.5 + 0.5) * W}px,${(-V1.y * 0.5 + 0.5) * H}px) translate(-50%,-100%) scale(${sc.toFixed(2)})`;
    const em = t.querySelector('em'), tr = now() - r.trT < 1600 ? r.trTxt : ''; if (em.textContent !== tr) { em.textContent = tr === 'OOPS' ? 'OOPS!' : tr; em.className = tr === 'OOPS' ? 'bad' : ''; } }
}

// ---------- ?fake=N: recorded bot runs ride by themselves (tests and the demo without phones) ----------
const NAMES = ['ANNA', 'BEN', 'CLARA', 'DAVID', 'EMA', 'FILIP', 'GRETA', 'HUGO', 'IVY', 'JAKUB', 'KLARA', 'LEO', 'MIA', 'NOAH', 'OLIVIA', 'PETR', 'ROSA', 'SAM', 'TEREZA', 'VIKTOR'];
async function startFake(n) {
  let runs = [], seed = null; try { const j = await (await fetch(S.hpC ? 'hpfake2.json?v=1' : 'hpfake.json?v=3')).json(); runs = j.runs || []; seed = j.seed ?? null; } catch (err) { console.warn('hpfake.json', err); }
  L.fake = { runs, t0: 0, list: [], seed };
  if (seed != null) { S.forceSeed = seed >>> 0; X.course(); buildStations(); gridShot(true); }   // (the test runs' own course: recorded on this seed)
  for (let i = 0; i < n; i++) { const r = newRider('fake' + i, NAMES[i % NAMES.length], HEADS[i % HEADS.length]); L.fake.list.push({ r, run: runs.length ? runs[i % runs.length] : null, k: 0.85 + ((i * 7919) % 100) / 300, i: 0 }); }
  regrid();
  if (window.parent === window) { await new Promise((res) => { const t = setInterval(() => { if (L.warm && [...R.values()].every((r) => r.A)) { clearInterval(t); res(); } }, 200); }); setTimeout(go, 1500); }
}
function fakeTick() {
  const F0 = L.fake; if (!F0.t0) return; const t = now() - F0.t0;
  for (const f of F0.list) { if (!f.run) continue; const rec = f.run.rec;
    while (f.i < rec.length && rec[f.i][0] * f.k <= t) { const e = rec[f.i++]; if (e[1] === 'fin') netUp(f.r.id, Object.assign({ t: 'fin' }, e[2])); else netUp(f.r.id, { t: 'p', b: e[1] }); }
    if (f.i < rec.length) f.r.last = now(); }
}

export default { start, update };
