// DARTS (20 Dec 2026, C2; plan: Main Session/night/briefs/DARTS-PLAN.md). Michal: "you will have horizontal you will have to answer at the right
// time and then vertical", and he chose "answers on the board".
//  · the sentence is on a sign right above the board (never up in the top bar); three round answer targets sit on the board, each with its
//    word drawn here on a canvas (no text in any model); their places shuffle every question
//  · a line sweeps left ↔ right: tap = lock X; then a line sweeps up ↕ down: tap = lock Y; Foxino throws a soft-tip dart there
//  · the right word scores by how close to its centre (bull 50 / inner 25 / outer 10, + a streak bonus); a wrong word or the bare board 0
//  · 12 questions (?nq=), no hearts; four lanes side by side: Foxino and three rivals, or a friend (sports/mp.js) and two rivals; everyone
//    throws on the same question at once; a sweep locks by itself after 10 s, so a party stays in step; the podium at the end
// Stand-in shapes for now: Blender lane A's board, targets, darts, sign and stand and lane D's venue replace them as they land (MODELS below).
// Tests: ?bot=1 (right but every 4th wrong), ?bot=wrong, ?bot=pat&pat=rwrw…, ?bot=idle (every sweep times out); ?nq=3; ?q=low; ?podium=0.
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { LOW } from '/sports/perf.js?v=4';
import { isMuted } from '/penalty/sound.js';
import * as K from '../podium-kit.js?v=4';
import { burst } from '../burst.js?v=2';

const Q = new URLSearchParams(location.search), BOT = Q.get('bot'), PAT = (Q.get('pat') || '').toLowerCase();
const NQ = Math.max(1, Math.min(15, +Q.get('nq') || 12));
const PCAM = (Q.get('pcam') || '0.35,1.5,2.5,1.5').split(',').map(Number);   // (portrait: the camera behind his right shoulder: x from the lane middle, height, metres behind his feet, the height it looks at; ?pcam= for tuning)
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, ease = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); };
const gauss = () => { let u = 0, v = 0; while (!u) u = Math.random(); while (!v) v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
const ord = K.ord, FONT = "'Lilita One', 'Arial Black', sans-serif", SFONT = "Nunito, 'Arial Rounded MT Bold', 'Arial Black', sans-serif";
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// ---------- the range (metres): the boards face +Z at z = 0, the players stand on the throw line facing -Z ----------
// Lane A's kit (darts/b1 bb51fba, sports/snow/models/darts/): the board 1.0 m (its dart face to r 0.42 at z 0.06, the gold rim to 0.47), a target 0.32 m
// (word/bull disc r 0.07, inner to 0.105, outer to 0.135, rim 0.16; its face at z 0.03), the dart (soft tip at the origin pointing -z, 0.16 m), the sign
// 1.6 × 0.5 (text face 1.44 × 0.36 at z 0.046), the stand (Board_Anchor y 1.73, Sign_Anchor y 2.58, its throw mat at z 2.37). Here the board and the
// targets are scaled up so a word reads on a phone (390 px wide), and the board hangs lower, just under the sign, so the two read as one.
const KIT = 'models/darts/', KIT_V = 1, BS = 1.5, TS = 1.3, DS = 1.8;
const LANEW = 2.2, LANES = [-1.5, -0.5, 0.5, 1.5].map((k) => k * LANEW), ME = 1;
const BY = 1.52, BR = 0.42 * BS, RIM_R = 0.47 * BS, BACK_R = 0.5 * BS, FACE_Z = 0.06 * BS, RIM_Z = 0.112 * BS, BACK_Z = 0.07 * BS;   // (the board's centre, its dart face, gold rim and octagon backing)
const LINE_Z = 2.4, SWEEP = 0.74, DECK_Y = 0.08, FEET_Z = LINE_Z + 0.1;   // (lane D's venue: its throw line 2.4 m from the boards, on a deck 8 cm high; the players' feet just behind it; the lines sweep ±SWEEP: over the rim, so a miss is possible)
const TR = 0.135 * TS, R_BULL = 0.07 * TS, R_IN = 0.105 * TS, T_RIM = 0.16 * TS, TGT_Z = FACE_Z + 0.03 * TS;   // (a target's scoring radius, bull, inner ring, rim; its face)
const POP_Y = BY + RIM_R - 0.04;   // (the points pop: on the board's top rim, above every word band, never over them)
const PTS = { bull: 50, inner: 25, outer: 10 }, STREAK = 5, STREAK_MAX = 20;
const PILL_W = 0.5, PILL_H = 0.125, PILL_PX = [512, 128];   // (the word: a band across the target's middle, on the kit's word disc and a little past it, so a word of 9 letters reads; its canvas, same shape)
const SIGN_Y = 2.58, SIGN_FW = 1.44, SIGN_FH = 0.36, SIGN_FZ = 0.046;
const SWEEP_T0 = 1.6, SWEEP_T1 = 0.95, LOCK_AFTER = 10;   // (one side-to-side pass at Q1 / at the last question; a sweep locks by itself after 10 s)
const SLOT_COL = ['#ff7eb6', '#ffd84a', '#5fd8ff'];       // (fastask's three colours, left to right: each target's rim)
const PLAYER_COL = [0xff6b3d, 0x3d8bff, 0x2fbf6a, 0xb45cff];
// the three targets' places on the board (x, y from its centre): a few patterns, mirrored and turned a little every question (layoutOk checks each)
const LAYOUTS = [
  [[0, 0.3], [-0.3, -0.2], [0.3, -0.2]], [[0, -0.3], [-0.3, 0.2], [0.3, 0.2]], [[-0.28, 0.27], [0.28, 0.27], [0, -0.3]],
  [[-0.3, 0.25], [0.3, 0.05], [-0.05, -0.32]], [[-0.33, 0.0], [0.15, 0.3], [0.15, -0.3]],
];
const CLIPS = { 'climb-foxino': 'foxino', 'climb-foxino-friend': 'foxino', 'climb-rob': 'rob', 'climb-bear': 'bear', 'climb-hare': 'hare' };
const DART_DIR = { foxino: [-0.72, 0.63, 0.27], rob: [-0.70, 0.72, -0.01], bear: [-0.56, 0.82, -0.08], hare: [-0.64, 0.48, 0.61] };
const T_THROW = 0.75, T_AIM = 2.0, GRIP = 0.14;   // (the clips' lengths; the dart's tip this far ahead of his wrist along the dart)
const RIVALS = [{ file: 'climb-rob', name: 'Rob', face: 'rob', h: 1.18, p: 0.78, sd: 0.06 }, { file: 'climb-bear', name: 'Bruno', face: 'bruno', h: 1.28, p: 0.7, sd: 0.07 },
  { file: 'climb-hare', name: 'Holly', face: 'holly', h: 1.22, p: 0.84, sd: 0.05 }];
const MODELS = {};   // (the kit's scenes, loaded in build(); lane D's venue still to come: until then the lawn, trees and tents below)

const S = { phase: 'menu', qi: 0, q: null, lay: null, perm: null, players: [], me: null, friend: null, built: false, pts: 0, right: 0, place: 1,
  sweep: null, lockX: 0, lockY: 0, phT: 0, tapQ: false, throwT: -1, darts: [], words: [], signTx: null, pod: null, podT: 0, dq: new Map(), dt: new Map(), mp: false, midRope: [], hint: null, bar: null };
export const _S = S;
let THREE = null;

// ---------- the little sounds of the range (Web Audio; quiet; the game's mute button) ----------
let AC = null;
function snd(kind) {
  if (isMuted()) return; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state !== 'running') { AC.resume(); if (AC.state !== 'running') return; } } catch (e) { return; }
  const t = AC.currentTime, g = AC.createGain(); g.connect(AC.destination);
  if (kind === 'whoosh') { const n = AC.createBufferSource(), b = AC.createBuffer(1, AC.sampleRate * 0.3, AC.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length);
    const f = AC.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = 2; f.frequency.setValueAtTime(600, t); f.frequency.exponentialRampToValueAtTime(2400, t + 0.25); n.buffer = b; n.connect(f); f.connect(g);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.16, t + 0.06); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.3); n.start(t); n.stop(t + 0.32); }
  else if (kind === 'thunk') { const o = AC.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(170, t); o.frequency.exponentialRampToValueAtTime(70, t + 0.12); o.connect(g);
    g.gain.setValueAtTime(0.32, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.16); o.start(t); o.stop(t + 0.18);
    const c = AC.createOscillator(), g2 = AC.createGain(); c.type = 'square'; c.frequency.value = 900; c.connect(g2); g2.connect(AC.destination); g2.gain.setValueAtTime(0.05, t); g2.gain.exponentialRampToValueAtTime(0.0001, t + 0.03); c.start(t); c.stop(t + 0.04); }
  else if (kind === 'lock') { const o = AC.createOscillator(); o.type = 'triangle'; o.frequency.setValueAtTime(660, t); o.frequency.setValueAtTime(990, t + 0.05); o.connect(g);
    g.gain.setValueAtTime(0.12, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.14); o.start(t); o.stop(t + 0.15); }
}

// ---------- canvases: a word band, the sign's text (the kit has no text: the game draws it) ----------
function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
function redraw(tex, draw) { const c = tex.image, g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height); draw(g, c.width, c.height); tex.needsUpdate = true; }
function fitFont(g, text, maxW, big, small, fam, wt = '') { let fs = big; for (; fs > small; fs -= 2) { g.font = `${wt}${fs}px ${fam}`; if (g.measureText(text).width <= maxW) break; } g.font = `${wt}${fs}px ${fam}`; return fs; }
function wordPill(g, W, H, text, col, state) {   // state: '' | 'right' | 'wrong'; the band across a target: its slot colour round a white middle
  if (!text) return; const r = H / 2 - 3, bg = state === 'right' ? '#2fbf6a' : state === 'wrong' ? '#ff4d6d' : '#ffffff', ink = state ? '#ffffff' : '#1d1640';
  g.fillStyle = state ? bg : col; rr(g, 2, 2, W - 4, H - 4, r); g.fill(); g.fillStyle = '#1d1640'; g.lineWidth = 4; rr(g, 2, 2, W - 4, H - 4, r); g.stroke();
  g.fillStyle = bg; rr(g, 11, 11, W - 22, H - 22, r - 9); g.fill();
  // the word as big as the band lets it: each word's own glyphs fitted ("I" or "he" fill the band's height, a long word its width), so a word reads at 18+ CSS px on a 360 px phone
  g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; const ih = H - 28, mw = W - 48; let fs = Math.round(H * 1.15), m;
  for (; fs > 24; fs -= 2) { g.font = `${fs}px ${FONT}`; m = g.measureText(text); if (m.width <= mw && m.actualBoundingBoxAscent + m.actualBoundingBoxDescent <= ih) break; }
  g.font = `${fs}px ${FONT}`; m = g.measureText(text); g.fillText(text, W / 2, H / 2 + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2);
}
function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
// the sign's text (on the kit sign's cream face): the sentence, the blank a yellow line (filled green or red with the word that was hit); 2 lines, 3 for a long one
function signDraw(g, W, H, q, fill) {
  if (!q) return;
  const BL = '\u0001', toks = `${q.before} ${BL} ${q.after}`.replace(/\s+/g, ' ').trim().split(' ');
  const blankW = (fs) => (fill ? (g.font = `900 ${fs}px ${SFONT}`, g.measureText(fill.text).width + fs * 0.7) : fs * 2.6);
  let lines = null, fs = 92;
  for (; fs >= 34; fs -= 3) {
    g.font = `900 ${fs}px ${SFONT}`; const sp = g.measureText(' ').width, maxW = W - 24; lines = [[]]; let w = 0;
    for (const t of toks) { const tw2 = t === BL ? blankW(fs) : (g.font = `900 ${fs}px ${SFONT}`, g.measureText(t).width); if (w && w + sp + tw2 > maxW) { lines.push([]); w = 0; } lines[lines.length - 1].push([t, tw2]); w += (w ? sp : 0) + tw2; }
    if (lines.length <= 2 && fs * 1.16 * lines.length <= H - 8) break; if (lines.length === 3 && fs * 1.1 * 3 <= H - 6) break;
  }
  g.font = `900 ${fs}px ${SFONT}`; const sp = g.measureText(' ').width, lh = fs * (lines.length > 2 ? 1.1 : 1.16), top = (H - lh * lines.length) / 2; let paren = false;
  lines.forEach((L, li) => { const lw = L.reduce((a, [, w], i) => a + w + (i ? sp : 0), 0); let x = (W - lw) / 2; const y = top + li * lh + lh / 2;
    for (const [t, w] of L) {
      if (t === BL) { if (fill) { g.fillStyle = fill.ok ? '#2fbf6a' : '#ff4d6d'; rr(g, x, y - fs * 0.6, w, fs * 1.14, fs * 0.3); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(fill.text, x + w / 2, y + 2); }
        else { g.fillStyle = '#ffb800'; g.fillRect(x + 4, y + fs * 0.32, w - 8, Math.max(7, fs * 0.13)); } }
      else { if (t.startsWith('(')) paren = true; g.fillStyle = paren ? '#7a6aa8' : '#1d1640'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(t, x, y + 2); if (t.includes(')')) paren = false; }
      x += w + sp; } });
}

// ---------- models ----------
const GLB = new Map();
function loadGLB(path) { if (!GLB.has(path)) { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); GLB.set(path, L.loadAsync(path)); } return GLB.get(path); }
async function makePlayer(E, { file, name, lane, h, color, face, me = false, friend = false, ai = null }) {
  const g = await loadGLB(`models/climb/${file}${LOW ? '-m' : ''}.glb?v=12`).catch(() => loadGLB(`models/climb/${file}.glb?v=12`));
  const ck = CLIPS[file] || 'foxino', cg = await loadGLB(`models/darts/darts-throw-clips-${ck}.glb?v=${KIT_V}`).catch(() => null);
  const sc = K.cloneSkinned(g.scene);
  sc.traverse((o) => { if (/IceAxe|Crampon/i.test(o.name)) o.visible = false; if (o.isMesh) { o.castShadow = me || friend; o.receiveShadow = true; if (!o.castShadow) o.userData.noCast = true; } });
  const C = K.rigMixamo(sc, h); C.g.traverse((o) => { if (o.isMesh && !(me || friend)) { o.castShadow = false; o.userData.noCast = true; } });
  sc.traverse((o) => { if (/IceAxe|Crampon/i.test(o.name)) o.visible = false; });   /* (rigMixamo's box: with the gear hidden first, so the height is his) */
  C.g.position.set(LANES[lane] + 0.14, DECK_Y, FEET_Z); C.y0 = DECK_Y; C.g.rotation.y = Math.PI; E.scene.add(C.g);
  const P = { name, lane, color, face, me, friend, ai, C, score: 0, last: null, throwT: -1, ph: Math.random() * 6, hand: makeDart(color), fly: null, aim: null, thrown: false, landed: false, darts: [] };
  P.hand.visible = false; E.scene.add(P.hand);
  const clip = (n) => cg && cg.animations.find((a) => a.name === n), cA = clip('dart_aim'), cT = clip('dart_throw');
  if (cA && cT) { P.mix = true; P.cA = bindClip(sc, cA); P.cT = bindClip(sc, cT); P.bl = Object.values(C.bones); P.sq = P.bl.map(() => new THREE.Quaternion()); P.hp0 = new THREE.Vector3(); P.tq = new THREE.Quaternion(); }
  P.ddir = new THREE.Vector3(...DART_DIR[ck]).normalize(); P.aw = 0; P.at = 0; return P;
}
// a soft-tip dart (the kit's, scaled DS): its Barrel and Flight in the player's colour; turned so its tip leads along +Z, the group's origin at the tip
function tintClone(src, color) { const o = src.clone(true); o.traverse((m) => { if (!m.isMesh) return; m.castShadow = false; m.userData.noCast = true;
  if (m.material && m.material.userData && m.material.userData.tint) { m.material = m.material.clone(); m.material.color.set(color); } }); return o; }
function makeDart(color) { const g = new THREE.Group(), d = tintClone(MODELS.dart, color); d.rotation.y = Math.PI; d.scale.setScalar(DS); g.add(d); return g; }
function buildRange(E, venue) {
  const root = new THREE.Group(); root.name = 'range'; E.scene.add(root);
  if (venue) {   // lane D's garden-fair range: its lane 1 at x 0, throw lines z 0, boards z -2.4; one vertex-coloured low-poly material, lit, flat facets (no normals in the GLB)
    const v = venue.scene, m = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }); v.position.set(LANES[0], 0, LINE_Z);
    S.bunt = []; v.traverse((o) => { if (!o.isMesh) return; o.material = m; o.receiveShadow = true; o.castShadow = false; o.userData.noCast = true; if (/Planters/.test(o.name)) S.midRope.push(o); if (/Poles|Bunting/.test(o.name)) S.bunt.push(o); });   /* (the planters between the lanes: out of the podium's way; the bunting: see camera()) */
    root.add(v); return root;
  }
  // the lawn: a wide disc, two greens in soft patches; mown stripes along the lanes
  { const gg = new THREE.CircleGeometry(140, 64, 0, Math.PI * 2); gg.rotateX(-Math.PI / 2); const P = gg.attributes.position, C = new Float32Array(P.count * 3), a = new THREE.Color(0x7cc55a), b = new THREE.Color(0x5aa748), c = new THREE.Color();
    for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i), n = 0.5 + 0.25 * Math.sin(x * 0.13 + z * 0.07) + 0.25 * Math.sin(x * 0.05 - z * 0.11); c.copy(a).lerp(b, cl(n, 0, 1)); C.set([c.r, c.g, c.b], i * 3); }
    gg.setAttribute('color', new THREE.BufferAttribute(C, 3)); const m = new THREE.Mesh(gg, new THREE.MeshLambertMaterial({ vertexColors: true })); m.receiveShadow = true; root.add(m); }
  for (let l = 0; l < 4; l++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(LANEW * 0.92, LINE_Z + 2.2), new THREE.MeshLambertMaterial({ color: l % 2 ? 0x8fd06a : 0x84c962 })); s.rotation.x = -Math.PI / 2; s.position.set(LANES[l], 0.004, (LINE_Z + 2.2) / 2 - 0.3); s.receiveShadow = true; root.add(s);
  }
  // low rope posts between the lanes
  const postG = new THREE.CylinderGeometry(0.05, 0.06, 0.8, 8), postM = new THREE.MeshLambertMaterial({ color: 0xffffff }), ropeM = new THREE.MeshLambertMaterial({ color: 0xff8a2a });
  for (let k = 0; k < 5; k++) { const x = (k - 2) * LANEW; for (const z of [0.6, LINE_Z + 0.4]) { const p = new THREE.Mesh(postG, postM); p.position.set(x, 0.4, z); root.add(p); if (k === 2) S.midRope.push(p); }
    const r = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, LINE_Z - 0.2, 5), ropeM); r.rotation.x = Math.PI / 2; r.position.set(x, 0.72, (LINE_Z + 1.0) / 2); root.add(r); if (k === 2) S.midRope.push(r); }   /* (the middle rope: out of the podium's way at the end) */
  // trees and a hedge behind the boards; a striped tent to one side
  const trunkG = new THREE.CylinderGeometry(0.16, 0.22, 1.6, 7), crownG = new THREE.IcosahedronGeometry(1.4, 0), trunkM = new THREE.MeshLambertMaterial({ color: 0x8a5a3a }), crownM = new THREE.MeshLambertMaterial({ color: 0x3f9a4a, flatShading: true });
  const TREES = [[-11, -6, 1.2], [-7.5, -9, 1.5], [-2, -10, 1.3], [3.5, -9.5, 1.6], [8, -8, 1.3], [12, -5, 1.4], [-14, 2, 1.5], [14.5, 3, 1.6], [-16, 9, 1.4], [17, 10, 1.3], [-24, -14, 2.2], [22, -16, 2.4], [0, -22, 2.6], [-12, -20, 2.0], [12, -21, 2.1]];
  const nT = TREES.length, ti = new THREE.InstancedMesh(trunkG, trunkM, nT), ci = new THREE.InstancedMesh(crownG, crownM, nT), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3();
  TREES.forEach(([x, z, k], i) => { ti.setMatrixAt(i, m4.compose(v.set(x, 0.8 * k, z), q.identity(), s.setScalar(k))); ci.setMatrixAt(i, m4.compose(v.set(x, 2.3 * k, z), q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), i), s.set(k, k * 1.1, k))); });
  ti.castShadow = ci.castShadow = true; root.add(ti, ci);
  const hedge = new THREE.Mesh(new THREE.BoxGeometry(LANEW * 4.6, 1.1, 0.8), new THREE.MeshLambertMaterial({ color: 0x4a9e45 })); hedge.position.set(0, 0.55, -2.4); hedge.castShadow = true; hedge.receiveShadow = true; root.add(hedge);
  { const tent = new THREE.Group(), cone = new THREE.Mesh(new THREE.ConeGeometry(2.6, 1.6, 12), new THREE.MeshLambertMaterial({ color: 0xff5f7e, flatShading: true })), wall = new THREE.Mesh(new THREE.CylinderGeometry(2.5, 2.5, 1.8, 12, 1, true), new THREE.MeshLambertMaterial({ color: 0xfff3e0, side: THREE.DoubleSide }));
    wall.position.y = 0.9; cone.position.y = 2.6; tent.add(wall, cone); tent.position.set(-10.5, 0, 4.5); root.add(tent); const t2 = tent.clone(); t2.position.set(11, 0, 5.5); t2.children[1].material = new THREE.MeshLambertMaterial({ color: 0x36b5e0, flatShading: true }); root.add(t2); }
  return root;
}
// one lane's board: the kit stand, its board (scaled, a little lower), the sign on its rail with the sentence, three answer targets with their word bands
function buildBoard(E, lane, shared) {
  const g = new THREE.Group(); g.position.set(LANES[lane], 0, 0); E.scene.add(g);
  const shadows = (o, cast) => o.traverse((m) => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = true; if (!cast) m.userData.noCast = true; } });
  const stand = MODELS.stand.clone(true); shadows(stand, true); g.add(stand);
  const board = MODELS.board.clone(true); board.scale.setScalar(BS); board.position.set(0, BY, 0); shadows(board, true); g.add(board);
  const sign = MODELS.sign.clone(true); sign.position.set(0, SIGN_Y, 0); shadows(sign, false); g.add(sign); if (lane === ME) S.signTop = new THREE.Box3().setFromObject(MODELS.sign).max.y + SIGN_Y;
  const text = new THREE.Mesh(new THREE.PlaneGeometry(SIGN_FW, SIGN_FH), shared.signM); text.position.set(0, SIGN_Y, SIGN_FZ + 0.004); text.renderOrder = 2; g.add(text);
  const T = [];
  for (let k = 0; k < 3; k++) {
    const t = new THREE.Group(), tg = MODELS.target.clone(true); tg.scale.setScalar(TS); tg.position.z = FACE_Z;
    tg.traverse((m) => { if (!m.isMesh) return; m.castShadow = false; m.userData.noCast = true; m.receiveShadow = true; if (m.material.userData && m.material.userData.tint) m.material = shared.rimM[k]; });
    const pill = new THREE.Mesh(new THREE.PlaneGeometry(PILL_W, PILL_H), shared.wordM[k]); pill.position.z = FACE_Z + 0.044 * TS + 0.004;   /* (over the rim's top: the band is wider than the target) */ pill.renderOrder = 2;
    const halo = new THREE.Mesh(new THREE.RingGeometry(T_RIM * 1.0, T_RIM * 1.3, 40), new THREE.MeshBasicMaterial({ color: 0x4dff8a, transparent: true, opacity: 0, depthWrite: false, toneMapped: false }));
    halo.position.z = FACE_Z + 0.003; halo.renderOrder = 1; t.add(tg, pill, halo); t.position.set(0, BY, 0); g.add(t); T.push({ g: t, halo, pill });
  }
  const LZ = RIM_Z + 0.02, lineX = new THREE.Mesh(new THREE.PlaneGeometry(0.026, SWEEP * 2), shared.lineM), lineY = new THREE.Mesh(new THREE.PlaneGeometry(SWEEP * 2, 0.026), shared.lineM);
  const lockX = new THREE.Mesh(new THREE.PlaneGeometry(0.02, SWEEP * 2), shared.lockM), cross = new THREE.Mesh(new THREE.RingGeometry(0.04, 0.058, 24), shared.lineM);
  for (const o of [lineX, lineY, lockX, cross]) { o.visible = false; o.position.set(0, BY, LZ); o.renderOrder = 3; g.add(o); }
  return { lane, g, T, lineX, lineY, lockX, cross, sign, LZ };
}

// ---------- the question: the host's in a party, else our own ----------
function packIds() { const P = window.FSQ ? FSQ.packs() : []; let ids = []; try { ids = JSON.parse(localStorage.getItem('sports-packs') || 'null') || JSON.parse(localStorage.getItem('tennis-packs') || '[]') || []; } catch (e) {}
  ids = ids.filter((id) => P.some((p) => p.id === id)); return ids.length ? ids : P.length ? [P[0].id] : []; }
function makeQ(E) { const q = window.FSQ ? FSQ.make(FSQ.packs(), packIds(), { n: 3, count: E.asked }) : null; if (!q) return null; return { before: q.before, after: q.after, right: q.right, correct: q.correct, words: q.words.map((w) => ({ text: w.text })) }; }
function layoutOk(pts) {   // every target and its word band inside the dart face, none on another
  const rc = (cx, cy, x, y, r) => { const dx = Math.max(Math.abs(x - cx) - PILL_W / 2, 0), dy = Math.max(Math.abs(y - cy) - PILL_H / 2, 0); return Math.hypot(dx, dy) < r; };
  for (let i = 0; i < pts.length; i++) { const [x, y] = pts[i];
    if (Math.hypot(x, y) + T_RIM > BR - 0.02) return false;
    for (const cx of [x - PILL_W / 2 + PILL_H / 2, x + PILL_W / 2 - PILL_H / 2]) if (Math.hypot(cx, y) + PILL_H / 2 > BR - 0.01) return false;
    for (let j = 0; j < pts.length; j++) { if (i === j) continue; const [u, v] = pts[j];
      if (Math.hypot(x - u, y - v) < 2 * T_RIM + 0.04 || rc(x, y, u, v, T_RIM + 0.02) || (Math.abs(x - u) < PILL_W + 0.02 && Math.abs(y - v) < PILL_H + 0.02)) return false; } }
  return true;
}
function makeLayout() {
  for (let tries = 0; tries < 24; tries++) { const L = LAYOUTS[Math.floor(Math.random() * LAYOUTS.length)], mx = Math.random() < 0.5 ? -1 : 1, a = tries < 16 ? (Math.random() - 0.5) * 0.3 : 0, c = Math.cos(a), s = Math.sin(a), j = tries < 16 ? 1 : 0;
    const pts = L.map(([x, y]) => [mx * (x * c - y * s) + j * (Math.random() - 0.5) * 0.05, x * s + y * c + j * (Math.random() - 0.5) * 0.04]); if (layoutOk(pts)) return pts; }
  return LAYOUTS[0].map((p) => p.slice());
}
const shuffle3 = (n) => { const a = [...Array(n).keys()]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ---------- the race column: four faces and their points, the order as it stands ----------
const RCSS = `#dtCol{position:fixed;left:calc(8px + var(--safe-l,0px));bottom:calc(14px + var(--safe-b,0px));z-index:4;display:flex;flex-direction:column;gap:4px;pointer-events:none;transition:opacity .3s}
#dtCol.off{opacity:0}#dtCol .r{display:flex;align-items:center;gap:6px;height:34px;padding:0 10px 0 3px;border-radius:99px;background:rgba(29,22,64,.93);color:#fff;font:400 16px/1 ${FONT};transform-origin:left center}   /* (near solid: a neighbour's word bands behind it must not read through) */
#dtCol .r.up{animation:dtUp .45s ease}@keyframes dtUp{0%{transform:scale(1)}40%{transform:scale(1.12)}100%{transform:scale(1)}}
#dtCol .r.me{background:#ff7d22}#dtCol .r img{width:28px;height:28px;border-radius:50%;background:#fff;object-fit:cover;border:2px solid var(--c)}#dtCol .r b{min-width:2.2em;text-align:right}#dtCol .r i{font-style:normal;opacity:.8;font-size:12px;min-width:2.2em}
#dtHint{position:fixed;left:50%;bottom:calc(18px + var(--safe-b,0px));transform:translateX(-50%);z-index:4;padding:8px 16px;border-radius:99px;background:rgba(29,22,64,.8);color:#fff;font:400 clamp(16px,4.4vw,22px)/1 ${FONT};letter-spacing:.5px;pointer-events:none;opacity:0;transition:opacity .2s;white-space:nowrap}
#dtHint.on{opacity:1}#dtHint b{color:#ffd23f}
#dtHint{left:auto;right:calc(10px + var(--safe-r,0px));transform:none}
body.dtOn #prog{left:calc(19px + var(--safe-l,0px));transform:none;width:92px;bottom:calc(var(--dtColH,148px) + 30px + var(--safe-b,0px))}
@media (orientation:portrait){body.dtOn #hudSmall{margin-top:12px}body.dtOn #combo{top:calc(76px + var(--safe-t,0px))}}
@media (orientation:landscape){body.dtOn #combo{top:auto;left:calc(8px + var(--safe-l,0px));transform:none;transform-origin:left center;bottom:calc(var(--dtColH,148px) + 58px + var(--safe-b,0px))}body.dtOn #combo.bump{animation-name:dtCb}}
/* the end card in landscape: two columns between LEAVE and the sound button, so all of it fits a 360 px high screen */
@media (orientation:landscape) and (max-height:560px){body.dtOn #end{padding:calc(8px + var(--safe-t,0px)) calc(118px + var(--safe-r,0px)) calc(16px + var(--safe-b,0px)) calc(118px + var(--safe-l,0px))}
body.dtOn #end .panel{box-sizing:border-box;width:min(560px,100%);padding:12px 16px 10px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);grid-template-rows:auto auto auto 1fr auto;column-gap:14px;grid-template-areas:"kick line" "medal line" "title miss" "score miss" "btns btns"}
body.dtOn #endKick{grid-area:kick}body.dtOn #endMedal{grid-area:medal;font-size:50px}body.dtOn #endTitle{grid-area:title;font-size:26px}body.dtOn #end .endscore{grid-area:score}body.dtOn #endLine{grid-area:line;margin:0;align-self:center}
body.dtOn #missed{grid-area:miss;margin:4px 0 0;max-height:calc(100vh - 226px)}body.dtOn #end .endbtns{grid-area:btns;flex-direction:row;align-items:center;justify-content:center;gap:12px}body.dtOn #againBtn{font-size:24px;padding:11px 22px 10px}}
@keyframes dtCb{0%{transform:scale(.6)}60%{transform:scale(1.2)}}`;   /* (the progress bar: short, just above the score column, never under it or the TAP pill; the question line under LEAVE's bottom in portrait; the streak chip: under that line in portrait (the camera keeps the sign below it, see camera()), above the progress bar in landscape, where the sign is right under the top line) */
function makeColumn() {
  if (!document.getElementById('dtCss')) { const st = document.createElement('style'); st.id = 'dtCss'; st.textContent = RCSS; document.head.appendChild(st); }
  const col = document.createElement('div'); col.id = 'dtCol'; col.className = 'off'; document.body.appendChild(col);
  const hint = document.createElement('div'); hint.id = 'dtHint'; document.body.appendChild(hint);
  const rows = S.players.map((P) => { const r = document.createElement('div'); r.className = 'r' + (P.me ? ' me' : ''); r.style.setProperty('--c', '#' + P.color.toString(16).padStart(6, '0'));
    r.innerHTML = `<img alt="" src="ui/climb/face-${P.face}.webp?v=1"><i>${esc(P.me ? 'YOU' : P.name.slice(0, 6).toUpperCase())}</i><b>0</b>`; col.appendChild(r); return { P, r, b: r.querySelector('b') }; });
  S.bar = { col, rows, hint }; document.body.classList.add('dtOn'); document.body.style.setProperty('--dtColH', `${rows.length * 38 - 4}px`);
}
function columnTick() {   // a clean list in score order: the rows are re-ordered in the page (never slid over each other); one that climbs gives a little pulse
  if (!S.bar) return; const col = S.bar.col, order = [...S.bar.rows].sort((a, b) => b.P.score - a.P.score || (a.P.me ? -1 : b.P.me ? 1 : 0));
  order.forEach((R, i) => { R.b.textContent = R.P.score; const was = [...col.children].indexOf(R.r); if (col.children[i] !== R.r) col.insertBefore(R.r, col.children[i] || null); if (was > i) { R.r.classList.remove('up'); void R.r.offsetWidth; R.r.classList.add('up'); } });
}
function hint(html) { if (!S.bar) return; S.bar.hint.innerHTML = html || ''; S.bar.hint.classList.toggle('on', !!html); }

// ---------- poses (the climbers' Mixamo bones, aimed in the model's own frame: +z its front, +x its left) ----------
let V1 = null, V2 = null, Q1 = null, Q2 = null, Q3 = null;
function aim(C, k, x, y, z, amt = 1) { const b = C.bones[k]; if (!b || !b.children.length || !b.parent) return; C.g.updateMatrixWorld(true);
  b.getWorldPosition(V1); b.children[0].getWorldPosition(V2); const cur = V2.sub(V1).normalize(), t = V1.set(x, y, z).applyQuaternion(C.g.getWorldQuaternion(Q2)).normalize();
  b.getWorldQuaternion(Q3); b.parent.getWorldQuaternion(Q2).invert(); const want = Q2.multiply(Q1.setFromUnitVectors(cur, t).multiply(Q3)); b.quaternion.slerp(want, amt); }
// aiming: the dart hand up beside his head; the throw (u: 0 → 1): a short wind-up back, the forearm whips forward, release at REL, follow-through
// the clips sampled straight onto his bones every frame (not an AnimationMixer: it skips a bone whose value has not changed since its last write, and poseMixamo has reset them all to standing)
function bindClip(sc, clip) { return clip.tracks.map((tr) => { const i = tr.name.lastIndexOf('.'), o = sc.getObjectByName(tr.name.slice(0, i)), k = tr.name.slice(i + 1);
  return o && (k === 'quaternion' || k === 'position') ? { v: o[k], it: tr.createInterpolant() } : null; }).filter(Boolean); }
function applyClip(B, t) { for (const b of B) b.v.fromArray(b.it.evaluate(t)); }
const REL = 0.45 / T_THROW;   // (the clip's release, 0.45 s into the throw: the dart leaves his hand then)
function posePlayer(P, t, dt) {
  const C = P.C; K.poseMixamo(C, 'stand', t + P.ph);
  const u = P.throwT, aimOn = S.phase === 'aim' || S.phase === 'throw' || S.phase === 'next' || (P.throwT >= 0 && P.throwT < 1);
  if (P.pod) return;
  if (P.mix) {   // lane A's dart_aim (a 2 s loop) and dart_throw (0.75 s), from his standing pose over 0.2 s
    P.aw = cl(P.aw + (aimOn || u >= 0 && u < 1 ? 1 : -1) * dt * 5, 0, 1); if (P.aw <= 0) return;
    for (let i = 0; i < P.bl.length; i++) P.sq[i].copy(P.bl[i].quaternion); const hip = C.bones.Hips; if (hip) P.hp0.copy(hip.position);
    const thr = u >= 0 && u < 1; P.at = thr ? 0 : (P.at + dt) % T_AIM;
    applyClip(thr ? P.cT : P.cA, thr ? Math.min(u * T_THROW, T_THROW - 1e-3) : P.at);
    if (P.aw < 1) { for (let i = 0; i < P.bl.length; i++) { const q = P.bl[i].quaternion; P.tq.copy(q); q.copy(P.sq[i]).slerp(P.tq, P.aw); } if (hip) hip.position.lerpVectors(P.hp0, hip.position.clone(), P.aw); }
    return;
  }
  if (!aimOn && P.throwT < 0) return;
  let ua = [-0.55, 0.62, 0.55], fa = [-0.1, 0.97, -0.2];   // (upper arm forward and up, the forearm up and a little back: the dart by his ear)
  if (u >= 0) {
    const w = ease(u / 0.35), r = ease((u - 0.35) / (REL - 0.35 + 0.08)), f = ease((u - REL) / 0.4);
    fa = [lerp(-0.1, -0.1, w), lerp(0.97, 0.6, w), lerp(-0.2, -0.8, w)];   // (the wind-up: the forearm leans back)
    if (u > 0.35) { fa = [lerp(-0.05, -0.08, r), lerp(0.55, 0.12, r), lerp(-0.8, 0.98, r)]; ua = [lerp(-0.55, -0.25, r), lerp(0.62, 0.22, r), lerp(0.55, 0.95, r)]; }
    if (u > REL) { fa = [-0.08, lerp(0.12, -0.25, f), lerp(0.98, 0.95, f)]; ua = [-0.25, lerp(0.22, 0.05, f), 0.95]; }
    if (u >= 1) { ua = [-0.55, 0.62, 0.55]; fa = [-0.1, 0.97, -0.2]; }
  }
  aim(C, 'RightArm', ...ua); aim(C, 'RightForeArm', ...fa);
  aim(C, 'LeftArm', 0.35, -0.75, 0.45, 0.8); aim(C, 'LeftForeArm', 0.15, -0.3, 0.9, 0.8);   // (the other arm forward for balance)
  const sp = C.bones.Spine; if (sp) { sp.quaternion.multiply(Q1.setFromAxisAngle(V1.set(0, 1, 0), u > 0.35 && u < 1 ? -0.18 * Math.sin(Math.PI * cl((u - 0.35) / 0.5, 0, 1)) : 0.0)); }
}
function handPos(P, out) { const h = P.C.bones.RightHand || P.C.bones.RightForeArm; h.getWorldPosition(out); return out; }

// ---------- a throw: the dart leaves his hand at the release and flies an arc to (x, y) on his board ----------
const inBack = (x, y) => Math.max(Math.abs(x), Math.abs(y), (Math.abs(x) + Math.abs(y)) / Math.SQRT2) <= BACK_R * 0.985;   // (the octagon backing)
function surfZ(x, y) { const r = Math.hypot(x, y); if (S.lay && scoreOf(x, y).slot >= 0) return TGT_Z; return r <= BR ? FACE_Z : r <= RIM_R ? RIM_Z : inBack(x, y) ? BACK_Z : null; }
function boardPoint(lane, x, y, out) { const z = surfZ(x, y); return out.set(LANES[lane] + x, BY + y, z == null ? 0 : z); }
function launch(E, P) {
  const from = P.hand.visible ? P.hand.position.clone() : handPos(P, new THREE.Vector3()), to = boardPoint(P.lane, P.aim.x, P.aim.y, new THREE.Vector3());
  const d = P.darts.find((x) => !x.visible) || (() => { const m = makeDart(P.color); E.scene.add(m); P.darts.push(m); return m; })();
  d.visible = true; P.fly = { d, from, to, t: 0, T: 0.34 + from.distanceTo(to) * 0.012, off: surfZ(P.aim.x, P.aim.y) == null }; P.hand.visible = false;
  if (P.me) snd('whoosh');
}
function flyTick(E, P, dt) {
  const F = P.fly; if (!F) return; F.t += dt; const u = Math.min(1, F.t / F.T), d = F.d, arc = 0.24 * F.from.distanceTo(F.to) / 3.3;
  if (u < 1) { d.position.copy(F.from).lerp(F.to, u); d.position.y += Math.sin(Math.PI * u) * arc; const v = V2.copy(F.to).sub(F.from).multiplyScalar(1 / F.T); v.y += Math.cos(Math.PI * u) * Math.PI * arc / F.T;
    d.quaternion.setFromUnitVectors(V1.set(0, 0, 1), v.normalize()); return; }
  if (!F.stuck) { F.stuck = true; F.wob = 0; F.vy = 0; d.position.copy(F.to).add(V1.set(0, 0, F.off ? 0 : -0.012)); F.q0 = d.quaternion.clone().slerp(new THREE.Quaternion().setFromUnitVectors(V1.set(0, 0, 1), V2.set(0, -0.12, -1).normalize()), 0.6); landed(E, P); }
  if (F.off) {   // (past the board: it drops to the grass and lies there)
    if (d.position.y > 0.03) { F.vy -= 9.8 * dt; d.position.y = Math.max(0.03, d.position.y + F.vy * dt); d.position.z += 0.6 * dt; d.rotateX(4 * dt); } else { d.quaternion.setFromAxisAngle(V1.set(0, 1, 0), 0.7).multiply(Q1.setFromAxisAngle(V2.set(1, 0, 0), 0.1)); }
    F.wob += dt; if (F.wob > 1.6) P.fly = null; return; }
  F.wob += dt; const a = 0.16 * Math.exp(-7 * F.wob) * Math.sin(F.wob * 34); d.quaternion.copy(F.q0).multiply(Q1.setFromAxisAngle(V1.set(1, 0, 0), a));
  if (F.wob > 1.2) P.fly = null;
}
// where the dart went: which target (if any), how far from its centre, the points
function scoreOf(x, y) {
  for (let k = 0; k < S.lay.length; k++) { const [tx, ty] = S.lay[k], d = Math.hypot(x - tx, y - ty); if (d <= TR) return { slot: k, word: S.perm[k], d, ring: d <= R_BULL ? 'bull' : d <= R_IN ? 'inner' : 'outer' }; }
  return { slot: -1, word: -1, d: 1, ring: Math.hypot(x, y) <= BR ? 'board' : 'off' };
}
function landed(E, P) {
  P.landed = true; const r = scoreOf(P.aim.x, P.aim.y), ok = r.word >= 0 && r.word === S.q.correct; P.streak = ok ? (P.streak || 0) + 1 : 0;
  const bonus = ok ? Math.min(STREAK_MAX, STREAK * Math.max(0, P.streak - 1)) : 0; let pts = ok ? PTS[r.ring] + bonus : 0;
  if (P.friend && P.mpPts != null) { pts = P.mpPts; P.mpPts = null; }
  if (P.me) {
    snd('thunk'); E.shake(0.12); const at = boardPoint(P.lane, P.aim.x, P.aim.y, new THREE.Vector3());
    if (ok) { E.combo = (E.combo || 0) + 1; E.right++; S.right++;
      E.pop(`+${pts}`, at.clone().setY(POP_Y), r.ring === 'bull' ? 'perfect' : 'good', r.ring === 'bull' ? 'BULLSEYE!' : bonus ? `${r.ring.toUpperCase()} · streak +${bonus}` : r.ring.toUpperCase()); E.flash('rgba(120,255,170,.5)');
      E.sfx.star && E.sfx.star(Math.min(3, E.combo)); try { navigator.vibrate && navigator.vibrate(25); } catch (e) {}
      try { const p = at.clone().project(E.camera); burst('snow', (p.x * 0.5 + 0.5) * innerWidth, (-p.y * 0.5 + 0.5) * innerHeight, { big: r.ring === 'bull' }); } catch (e) {} }
    else { E.combo = 0; if (!E.missed.includes(S.q)) E.missed.push(S.q); E.pop(r.word >= 0 ? 'WRONG WORD' : r.ring === 'off' ? 'MISSED!' : 'NO WORD', at.clone().setY(POP_Y), 'bad', '0 points'); E.flash('rgba(255,80,100,.5)'); E.sfx.thud && E.sfx.thud(); }
    comboChip(E); showResult(E, r, ok);
    if (S.mp && E.MP.alive) E.MP.send({ t: 'dt', i: S.qi, x: +P.aim.x.toFixed(4), y: +P.aim.y.toFixed(4), pts });
  }
  P.score += pts; P.last = { pts, ok, ring: r.ring }; columnTick();
}
function showResult(E, r, ok) {
  const B = S.boards[ME], c = S.q.correct, hitText = r.word >= 0 ? S.q.words[r.word].text : null;
  redraw(S.signTx, (g, W, H) => signDraw(g, W, H, S.q, { text: ok ? S.q.right : hitText || S.q.right, ok: ok || !hitText }));   // (red only for a wrong word that was hit; a miss shows the right word, in green)
  for (let k = 0; k < S.lay.length; k++) { const w = S.perm[k], st = w === c ? 'right' : w === r.word ? 'wrong' : ''; if (st) { redraw(S.wordTx[k], (g, W, H) => wordPill(g, W, H, S.q.words[w].text, SLOT_COL[k], st)); B.T[k].halo.material.color.set(st === 'right' ? 0x4dff8a : 0xff4d6d); B.T[k].haloT = 1.4; } }
}
function comboChip(E) { const el = document.getElementById('combo'); if (!el) return; if (E.combo >= 2) { el.hidden = false; el.innerHTML = `🔥 <b>${E.combo}</b> in a row`; el.classList.remove('bump'); void el.offsetWidth; el.classList.add('bump'); } else el.hidden = true; }

// ---------- a question on every board ----------
function setQuestion(E, q, lay, perm) {
  S.q = q; S.lay = lay.slice(0, q.words.length); S.perm = perm; S.tag = `${S.qi + 1} / ${NQ}`;
  redraw(S.signTx, (g, W, H) => signDraw(g, W, H, q, null));
  for (let k = 0; k < 3; k++) { const on = k < q.words.length; if (on) redraw(S.wordTx[k], (g, W, H) => wordPill(g, W, H, q.words[perm[k]].text, SLOT_COL[k], ''));
    for (const B of S.boards) { const T = B.T[k]; T.g.visible = on; if (on) { T.g.position.set(lay[k][0], BY + lay[k][1], 0); T.pop = 0; } T.halo.material.opacity = 0; T.haloT = 0; } }
  for (const P of S.players) { P.aim = null; P.thrown = false; P.landed = false; P.throwT = -1; P.fly = null; for (const d of P.darts) d.visible = false; }
}
function pickAim(P, want) {   // a computer player's (or the bot's) spot: the chosen word's target, a little off
  const slot = S.perm.indexOf(want), [tx, ty] = S.lay[Math.max(0, slot)], sd = P.ai ? P.ai.sd : 0.03;
  return { x: cl(tx + gauss() * sd, -SWEEP, SWEEP), y: cl(ty + gauss() * sd, -SWEEP, SWEEP) };
}
const sweepPeriod = () => lerp(SWEEP_T0, SWEEP_T1, NQ > 1 ? S.qi / (NQ - 1) : 0);
const tri = (t, T, s0) => { const p = ((t / T + s0) % 2 + 2) % 2; return (p < 1 ? p : 2 - p) * 2 - 1; };   // (-1 → 1 → -1 …, one pass per T)

export default {
  id: 'darts', look2: true, mood: 'day', blurb: 'Stop the line left to right, then up and down: throw a soft dart at the right word!',
  light: { fog: [45, 260], flakes: 0, fogColor: 0xdcefff },
  bestShown: (s) => `${s} pts`,
  async build(E, prog) {
    THREE = E.THREE; V1 = new THREE.Vector3(); V2 = new THREE.Vector3(); Q1 = new THREE.Quaternion(); Q2 = new THREE.Quaternion(); Q3 = new THREE.Quaternion();
    const kick = document.getElementById('endKick'); if (kick) kick.textContent = 'DARTS';
    prog(10, 'Setting up the boards…'); await K.fontsReady(); try { await document.fonts.load(`900 40px Nunito`); } catch (e) {}
    const [kb, kt, kd, ks, kst] = await Promise.all(['darts-board', 'darts-target', 'darts-dart', 'darts-sign', 'darts-stand'].map((n) => loadGLB(`${KIT}${n}.glb?v=${KIT_V}`)));
    MODELS.board = kb.scene; MODELS.target = kt.scene; MODELS.dart = kd.scene; MODELS.sign = ks.scene; MODELS.stand = kst.scene;
    S.signTx = canvasTex(1024, 256, () => {});
    S.wordTx = [0, 1, 2].map(() => canvasTex(PILL_PX[0], PILL_PX[1], () => {}));
    const rimSrc = (() => { let m = null; MODELS.target.traverse((o) => { if (o.isMesh && o.material.userData && o.material.userData.tint) m = o.material; }); return m; })();
    const shared = { signM: new THREE.MeshBasicMaterial({ map: S.signTx, transparent: true, depthWrite: false, toneMapped: false }),
      rimM: SLOT_COL.map((c) => { const m = rimSrc ? rimSrc.clone() : new THREE.MeshLambertMaterial({ vertexColors: true }); m.color.set(c); return m; }),
      wordM: S.wordTx.map((t) => new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false })),
      lineM: new THREE.MeshBasicMaterial({ color: 0xfff27a, toneMapped: false, depthWrite: false, transparent: true, opacity: 0.95 }), lockM: new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, depthWrite: false, transparent: true, opacity: 0.55 }) };
    const venue = await loadGLB(`${KIT}darts-venue${LOW ? '-low' : ''}.glb?v=${KIT_V}`).catch(() => null); buildRange(E, venue); S.boards = [0, 1, 2, 3].map((l) => buildBoard(E, l, shared));
    prog(40, 'Sharpening the soft darts…');
    S.mp = !!(E.MP && E.MP.on);
    const lanesR = S.mp ? [0, 3] : [0, 2, 3], RV = S.mp ? [RIVALS[0], RIVALS[2]] : RIVALS;
    const [me, fr, ...rv] = await Promise.all([makePlayer(E, { file: 'climb-foxino', name: 'Foxino', lane: ME, h: 1.15, color: PLAYER_COL[ME], face: 'foxino', me: true }),
      S.mp ? makePlayer(E, { file: 'climb-foxino-friend', name: (E.MP.fname || 'Friend').toUpperCase(), lane: 2, h: 1.15, color: PLAYER_COL[2], face: 'foxino', friend: true }) : null,
      ...RV.map((r, i) => makePlayer(E, { file: r.file, name: r.name, lane: lanesR[i], h: r.h, color: PLAYER_COL[lanesR[i]], face: r.face, ai: { p: r.p, sd: r.sd } }))]);
    S.me = me; S.friend = fr; S.players = [me, ...(fr ? [fr] : []), ...rv];
    if (S.mp) E.onMp = (m) => { if (!m) return; if (m.t === 'dq') S.dq.set(m.i, m); if (m.t === 'dt') S.dt.set(m.i, m); };
    makeColumn(); this.podKit(E);
    prog(80, 'Chalking the throw line…');
    E.drawDist = 160; E.focusAt = new THREE.Vector3(LANES[ME], 1, 1.5);
    window.addEventListener('pointerdown', (e) => { if (e.target && e.target.closest && e.target.closest('button, .packcard, #start, #end')) return; S.tapQ = true; }, { passive: true });
    window.addEventListener('keydown', (e) => { if (e.key === ' ' || e.key === 'Enter') S.tapQ = true; });
    this.reset(E);
  },
  reset(E) {
    S.phase = 'menu'; S.qi = 0; S.pts = 0; S.right = 0; S.q = null; S.tapQ = false; S.dq.clear(); S.dt.clear(); E.combo = 0; comboChip(E);
    for (const P of S.players) { P.score = 0; P.last = null; P.streak = 0; P.mpPts = null; P.throwT = -1; P.fly = null; P.aim = null; P.pod = null; P.hand.visible = false; for (const d of P.darts) d.visible = false;
      P.C.g.position.set(LANES[P.lane] + 0.14, DECK_Y, FEET_Z); P.C.g.rotation.set(0, Math.PI, 0); P.C.y0 = DECK_Y; P.C.g.visible = true; }
    for (const B of S.boards) { for (const T of B.T) T.g.visible = false; for (const o of [B.lineX, B.lineY, B.lockX, B.cross]) o.visible = false; }
    redraw(S.signTx, () => {});
    for (const o of S.midRope) o.visible = true;
    if (S.pod) { S.pod.root.visible = false; if (S.pod.tags) { S.pod.tags.remove(); S.pod.tags = null; } }
    if (S.bar) { S.bar.col.classList.add('off'); hint(''); } columnTick(); E.snapCam();
  },
  menu() { S.phase = 'menu'; },
  async run(E) {
    this.reset(E); S.phase = 'ready'; if (S.bar) S.bar.col.classList.remove('off');
    E.banner('DARTS!', 'Stop the line on the right word', 1300); await E.wait(1.45);   // (the title first, over the range, gone before the first question is on the board)
    S.phase = 'set';   // (the camera flies in behind him during 3-2-1, so it has settled when the question comes)
    E.banner('3', '', 700); await E.wait(0.8); E.banner('2', '', 700); await E.wait(0.8); E.banner('1', '', 700); await E.wait(0.8);
    for (S.qi = 0; S.qi < NQ; S.qi++) {
      // the question: the host makes it (and sends it), the friend waits for it; alone, our own
      let q = null, lay = null, perm = null; S.riv = null;
      if (S.mp && E.MP.alive && !E.MP.host) { const t0 = E.T; await E.until(() => S.dq.has(S.qi) || !E.MP.alive || E.T - t0 > 5); const m = S.dq.get(S.qi); if (m) { q = m.q; lay = m.lay; perm = m.perm; S.riv = m.riv || null; } }
      if (!q) { q = makeQ(E); if (!q) { q = { before: 'Hit the', after: 'target!', right: 'yellow', correct: 1, words: [{ text: 'pink' }, { text: 'yellow' }, { text: 'blue' }] }; } lay = makeLayout(); perm = shuffle3(q.words.length); }
      E.asked++; setQuestion(E, q, lay, perm); E.sfx.bubble && E.sfx.bubble();
      // the rivals' plan for this throw: which word, where, when they let go (after Foxino's, or alone after a while)
      for (const P of S.players) if (P.ai) { const right = Math.random() < P.ai.p; P.plan = { word: right ? q.correct : (q.correct + 1 + Math.floor(Math.random() * (q.words.length - 1))) % q.words.length, delay: 0.15 + Math.random() * 0.7 }; P.aim = pickAim(P, P.plan.word); }
      // (a party: the host's rival throws, so both phones show the same race and podium)
      if (S.mp && S.riv) for (const P of S.players) { const r = P.ai && S.riv[P.lane]; if (r) { P.plan = { word: r.w, delay: r.d }; P.aim = { x: r.x, y: r.y }; } }
      if (S.mp && E.MP.alive && E.MP.host) { const riv = {}; for (const P of S.players) if (P.ai) riv[P.lane] = { w: P.plan.word, d: +P.plan.delay.toFixed(2), x: +P.aim.x.toFixed(4), y: +P.aim.y.toFixed(4) }; E.MP.send({ t: 'dq', i: S.qi, q, lay, perm, riv }); }
      S.botAim = null; S.phase = 'aim'; S.sweep = 'x'; S.phT = 0; S.s0 = Math.random() < 0.5 ? 0 : 1; S.tapQ = false; S.qT0 = E.T; hint(S.qi < 2 ? 'TAP to stop the line <b>↔</b>' : '<b>↔</b>');
      await E.until(() => S.sweep === 'done');
      S.phase = 'throw'; hint(''); S.me.throwT = 0; S.me.aim = { x: S.lockX, y: S.lockY };
      const tMe = E.T; for (const P of S.players) if (P.ai) P.plan.at = tMe + P.plan.delay;
      // all darts in (the friend's: when theirs comes, or after a while), the result read; then the next
      await E.until(() => S.players.every((P) => P.landed || (P.friend && (!E.MP.alive || E.T - S.qT0 > 2 * LOCK_AFTER + 6))) && !S.players.some((P) => P.fly && !P.fly.stuck));
      S.phase = 'next'; S.pts = S.me.score; E.send({ p: (S.qi + 1) / NQ, v: `${S.pts} pts` });
      await E.wait(S.me.last && S.me.last.ok ? 1.05 : 1.45);
    }
    S.phase = 'done'; hint(''); E.progress(1); if (S.q) redraw(S.signTx, (g, W, H) => signDraw(g, W, H, S.q, { text: S.q.right, ok: true }));   // (every sign: the right sentence, behind the podium and the end card)
    { const c = document.getElementById('combo'); if (c) c.hidden = true; }   // (the streak chip: gone before the podium and the end card)
    const order = [...S.players].sort((a, b) => b.score - a.score || (a.me ? -1 : b.me ? 1 : 0)); S.place = 1 + order.indexOf(S.me); S.order = order;
    E.banner(S.place === 1 ? 'YOU WIN!' : `${ord(S.place).toUpperCase()} PLACE`, `${S.me.score} points`, 2000); E.sfx.cheer && E.sfx.cheer(); await E.wait(2.2);
    if (S.bar) S.bar.col.classList.add('off');
    E.medalFor = () => [0, 3, 2, 1, 0][S.place] || 0;   // (a contest: the medal goes by place, 1st gold .. 3rd bronze; the card still says how many were right)
    await E.finish({ score: S.me.score, shown: String(S.me.score), unit: 'points', better: 'high', line: `${ord(S.place)} of ${S.players.length} · ${S.right} of ${NQ} on the right word` });
  },
  update(E, dt, rdt) {
    if (!S.me) return; const t = E.T;
    if (S.phase === 'podium' || S.phase === 'podiumHold') { this.podTick(E, rdt); return; }
    // the sweep: X, then Y; a tap locks; after LOCK_AFTER s it locks where it is (a party stays in step)
    const B = S.boards[ME];
    if (S.phase === 'aim' && (S.sweep === 'x' || S.sweep === 'y')) {
      S.phT += dt; const v = tri(S.phT, sweepPeriod(), S.s0) * SWEEP;
      if (BOT && BOT !== 'idle' && !S.botAim) { const n = S.qi, pat = PAT[n], wrong = BOT === 'wrong' || (BOT === '1' && (n + 1) % 4 === 0) || pat === 'w'; const want = wrong ? (S.q.correct + 1) % S.q.words.length : S.q.correct; S.botAim = pickAim({ ai: { sd: 0.035 } }, want); }
      const botTap = S.botAim && S.phT > 0.5 && Math.abs(v - (S.sweep === 'x' ? S.botAim.x : S.botAim.y)) < 0.03;
      if (S.tapQ || botTap || S.phT >= LOCK_AFTER) {
        S.tapQ = false; snd('lock'); E.sfx.click && E.sfx.click();
        if (S.sweep === 'x') { S.lockX = v; S.sweep = 'y'; S.phT = 0; S.s0 = Math.random() < 0.5 ? 0 : 1; hint(S.qi < 2 ? 'TAP to stop the line <b>↕</b>' : '<b>↕</b>'); }
        else { S.lockY = v; S.sweep = 'done'; }
      }
      B.lineX.visible = S.sweep === 'x'; B.lockX.visible = S.sweep === 'y'; B.lineY.visible = S.sweep === 'y'; B.cross.visible = S.sweep === 'y';
      if (S.sweep === 'x') B.lineX.position.x = v; else if (S.sweep === 'y') { B.lockX.position.x = S.lockX; B.lineY.position.y = BY + v; B.cross.position.set(S.lockX, BY + v, B.LZ + 0.001); }
      if (S.mp) E.mpSend({ i: S.qi, sw: S.sweep, v: +v.toFixed(3), lx: +S.lockX.toFixed(3) });
    } else { S.tapQ = false; if (S.phase !== 'aim') { B.lineX.visible = B.lineY.visible = B.lockX.visible = false; B.cross.visible = S.phase === 'throw' && !S.me.landed; } }
    if (S.phase === 'throw' && !S.me.landed) B.cross.position.set(S.lockX, BY + S.lockY, B.LZ + 0.001);
    // the friend's lines on their board (their live state), their dart when it comes
    if (S.friend) { const F = E.mpFriend, FB = S.boards[S.friend.lane], on = !!(F && F.i === S.qi && S.phase === 'aim' && !S.friend.thrown && E.MP.alive);
      FB.lineX.visible = on && F.sw === 'x'; FB.lineY.visible = FB.lockX.visible = on && F.sw === 'y'; FB.cross.visible = false;
      if (on) { if (F.sw === 'x') FB.lineX.position.x = F.v; else { FB.lockX.position.x = F.lx; FB.lineY.position.y = BY + F.v; } }
      const m = S.dt.get(S.qi); if (m && !S.friend.thrown && S.q && (S.phase === 'aim' || S.phase === 'throw' || S.phase === 'next')) { S.friend.thrown = true; S.friend.aim = { x: m.x, y: m.y }; S.friend.throwT = 0; S.friend.mpPts = m.pts; } }
    // the computer players throw a moment after Foxino (or by themselves if he waits too long)
    for (const P of S.players) if (P.ai && S.q && !P.thrown && (S.phase === 'throw' || S.phase === 'next' || (S.phase === 'aim' && E.T - S.qT0 > 2 * LOCK_AFTER)) && E.T >= (P.plan.at ?? S.qT0 + 2 * LOCK_AFTER + P.plan.delay)) { P.thrown = true; P.throwT = 0; }
    if (S.me.throwT >= 0 && !S.me.thrown) S.me.thrown = true;
    // everyone's arm and dart
    for (const P of S.players) {
      if (P.throwT >= 0 && P.throwT < 1) { const was = P.throwT; P.throwT = Math.min(1, P.throwT + dt / 0.75); if (was < REL && P.throwT >= REL) launch(E, P); }
      posePlayer(P, t, rdt); flyTick(E, P, dt);
      const holding = S.q && (S.phase === 'aim' || S.phase === 'throw') && (P.throwT < REL); P.hand.visible = !!holding && !P.pod;
      if (P.hand.visible && P.mix) { const hb = P.C.bones.RightHand; hb.getWorldPosition(P.hand.position); hb.getWorldQuaternion(Q2); V2.copy(P.ddir).applyQuaternion(Q2).normalize(); P.hand.quaternion.setFromUnitVectors(V1.set(0, 0, 1), V2); P.hand.position.addScaledVector(V2, GRIP); }
      else if (P.hand.visible) { handPos(P, P.hand.position); const fw = P.C.bones.RightForeArm; fw.getWorldPosition(V1); V2.copy(P.hand.position).sub(V1).normalize(); P.hand.quaternion.setFromUnitVectors(V1.set(0, 0, 1), V2.lerp(new THREE.Vector3(0, 0.15, -1), 0.55).normalize()); P.hand.position.addScaledVector(V2, 0.1); }
    }
    // the targets pop in; the halos fade
    for (const Bd of S.boards) for (const T of Bd.T) { if (T.pop != null && T.pop < 1) { T.pop = Math.min(1, T.pop + rdt * 4.5); const s = 1 + 0.25 * Math.sin(Math.PI * T.pop) * (1 - T.pop); T.g.scale.setScalar(ease(T.pop) * s + 0.001); }
      if (T.haloT > 0) { T.haloT -= rdt; T.halo.material.opacity = 0.9 * cl(T.haloT / 0.6, 0, 1) * (0.7 + 0.3 * Math.sin(E.T * 14)); } }
    E.hud(`${S.me.score}`, S.phase === 'menu' ? 'DARTS' : `points · question ${Math.min(NQ, S.qi + 1)} of ${NQ}`); E.progress(S.phase === 'menu' ? 0 : (S.qi + (S.me.landed ? 1 : 0)) / NQ);
    this.camera(E, rdt);
  },
  camera(E, rdt) {
    const aspect = innerWidth / innerHeight, port = aspect < 1, x0 = LANES[ME];
    for (const B of S.boards) if (B !== S.boards[ME]) for (const T of B.T) T.pill.visible = port;   // (landscape shows the boards beside: words on your own only)
    if (S.bunt) { const over = S.phase === 'menu' || S.phase === 'ready' || S.phase === 'done', pod = S.phase === 'podium' || S.phase === 'podiumHold'; for (const o of S.bunt) o.visible = !pod && (over || !port); }   // (the bunting: in the overviews; while playing only in landscape, in portrait it hangs behind the top HUD; never at the podium, a pole stands behind 1st place)
    if (S.phase === 'menu' || S.phase === 'ready' || S.phase === 'done') {   // the range from the side, turning slowly
      const a = 0.55 + Math.sin(E.T * 0.12) * 0.15, r = port ? 15 : 12; E.cam(new THREE.Vector3(Math.sin(a) * r, port ? 4.2 : 3.4, LINE_Z + Math.cos(a) * r * 0.75), new THREE.Vector3(0, 1.6, 0.6), 3, port ? 58 : 44); return; }
    // behind him, about at the sign's and board's height (no looking up): the sign, the board and, at the bottom, his head and throwing arm.
    // Portrait fits the board's width (1.9 m); landscape fits sign-and-board's height (2.35 m) from farther back, so the boards beside his show.
    const midY = (BY - BACK_R + SIGN_Y + 0.25) / 2;
    let pos, look, fov;
    if (port) {   // behind and a little right of him, about his shoulder's height: his right shoulder, arm and dart in the lower right, the sign and board filling the width
      pos = new THREE.Vector3(x0 + PCAM[0], PCAM[1], LINE_Z + PCAM[2]); look = new THREE.Vector3(x0 - 0.02, PCAM[3], 0);
      fov = (2 * Math.atan(1.0 / (pos.distanceTo(look) * aspect)) * 180) / Math.PI;
      if (S.vw !== innerWidth || S.vh !== innerHeight || !S.topPx) { const h = document.getElementById('hudSmall'), b = h ? h.getBoundingClientRect().bottom : 0; S.topPx = (b || 70) + 50; if (b) { S.vw = innerWidth; S.vh = innerHeight; } }   // (under the question line: the streak chip's 30 px and a gap)
      const ppm = innerHeight / (2 * pos.distanceTo(look) * Math.tan((fov * Math.PI) / 360)), signPx = innerHeight / 2 - (S.signTop - look.y) * ppm;   // (px per metre at the board; the sign's top on screen)
      if (signPx < S.topPx) { const dy = Math.min(0.3, (S.topPx - signPx) / ppm); pos.y += dy; look.y += dy; }
    } else {   // landscape: the sign's top just under the question line, the board's bottom at the screen's bottom; the camera level (landscape: the engine draws 0.78 of the fov it is given)
      if (S.vw !== innerWidth || S.vh !== innerHeight || !S.topL) { const h = document.getElementById('hudSmall'), b = h ? h.getBoundingClientRect().bottom : 0; S.topL = (b || 58) + 6; if (b) { S.vw = innerWidth; S.vh = innerHeight; } }
      const lo = BY - BACK_R, hi = S.signTop || SIGN_Y + 0.3, avail = Math.max(120, innerHeight - S.topL - 4), half = ((hi - lo) * innerHeight) / (2 * avail), d = LINE_Z + 1.9;
      fov = (2 * Math.atan(half / d) * 180) / Math.PI / 0.78; const cy = lo + ((innerHeight - 4 - innerHeight / 2) * (hi - lo)) / avail;   // (the height seen at the screen's middle)
      pos = new THREE.Vector3(x0, cy, d); look = new THREE.Vector3(x0, cy, 0); }
    if (S.me.fly && !S.me.fly.stuck && !S.me.fly.off) { pos.z -= 0.25 * Math.sin(Math.PI * cl(S.me.fly.t / S.me.fly.T, 0, 1)); }
    E.cam(pos, look, 4, fov); E.focusAt = new THREE.Vector3(x0, 1.2, 1.4); E.focus = pos.z;
  },
  // ---------- the podium: in front of the boards, 1-2-3, everyone else behind; built once while loading (its shaders warmed), shown at the end ----------
  podKit(E) {
    if (S.pod) return S.pod; const root = new THREE.Group(); root.name = 'podium'; root.position.set(0, 0, LINE_Z - 1.4); root.visible = false; E.scene.add(root);
    const steps = K.podiumSteps({ colors: [0x7b3fd1, 0x2f8fe0, 0xff8a2a], heights: [0.9, 0.65, 0.45], w: 1.15, d: 1.0, look: 'plain' }); root.add(steps.group);
    const conf = new K.Confetti({ n: 160 }); conf.mesh.visible = false; E.scene.add(conf.mesh);
    S.pod = { root, steps, conf, tags: null }; return S.pod;
  },
  async podium(E) {
    const P = this.podKit(E), list = S.order || [...S.players].sort((a, b) => b.score - a.score); P.root.visible = true; P.conf.mesh.visible = true; S.phase = 'podium'; S.podT = 0;
    for (const pl of S.players) { pl.hand.visible = false; for (const d of pl.darts) d.visible = false; } for (const o of S.midRope) o.visible = false; for (const o of S.bunt || []) o.visible = false;   // (the podium skips camera(), so its bunting rule: hidden here)
    for (const B of S.boards) for (const T of B.T) T.g.visible = false;
    P.root.updateMatrixWorld(true); const tags = new K.Tags(); P.tags = tags;
    list.forEach((pl, i) => { const C = pl.C, at = i < 3 ? P.steps.tops[i].clone().applyMatrix4(P.root.matrixWorld) : P.root.localToWorld(new THREE.Vector3(2.15, 0, 0.2));
      C.g.position.copy(at); C.y0 = at.y; C.g.rotation.set(0, i === 1 ? 0.3 : i === 2 ? -0.3 : 0, 0); C.flip = i === 2; pl.pod = { role: i === 0 ? 'cheer' : i === 1 ? 'clap' : i === 2 ? 'wave' : 'clap', i };
      tags.add({ place: i + 1, name: pl.me ? 'YOU' : pl.name, line: `${pl.score} pts`, me: pl.me, scale: i === 0 ? 1.12 : i < 3 ? 1 : 0.82, at: (v) => { (C.bones.Head || C.g).getWorldPosition(v); v.y += 0.42; return v; } }); });
    P.root.updateMatrixWorld(true);
    const aspect = innerWidth / innerHeight, fov1 = aspect < 1 ? 52 : 42, d = K.fitDistance(aspect < 1 ? 5.0 : 6.4, 3.2, fov1, aspect), c = P.root.localToWorld(new THREE.Vector3(0, 0, 0));
    P.path = new K.CamPath({ points: [E.camera.position.clone(), c.clone().add(new THREE.Vector3(3.5, 3.2, d * 0.7 + 2)), c.clone().add(new THREE.Vector3(0, 1.5 + d * 0.06, d))], look0: c.clone().add(new THREE.Vector3(0, 1.3, -1)), look1: c.clone().add(new THREE.Vector3(0, 1.25, 0)), fov0: E.camera.fov, fov1, dur: 2.6, drift: 0.18 });
    setTimeout(() => tags.show(true), 1800); for (let j = 0; j < 4; j++) setTimeout(() => { if (S.phase === 'podium') P.conf.burst(c.clone().add(new THREE.Vector3(0, 2.6, 0)), 50, { up: 6, spread: 2.4 }); }, 1500 + j * 300);
    let tapped = false; const tap = () => { if (S.podT > 2.2) tapped = true; }; addEventListener('pointerdown', tap);
    try { await E.until(() => tapped || S.podT >= 6.5); } finally { removeEventListener('pointerdown', tap); tags.show(false); }
    S.phase = 'podiumHold';
  },
  podTick(E, rdt) {
    const P = S.pod; if (!P) return; S.podT += rdt; P.conf.update(rdt);
    for (const pl of S.players) { if (pl.pod) K.poseMixamo(pl.C, pl.pod.role, E.T); else pl.C.g.visible = false; }
    if (P.tags) P.tags.update(E.camera);
    if (P.path) { const c = P.path.at(S.podT); E.cam(c.pos, c.look, 8, c.fov); }
  },
};
