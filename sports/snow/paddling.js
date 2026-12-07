// PADDLING (2026-11-27, P1 of 5, Michal: "Paddling → You are answering questions, and based on whether you're right or wrong and on your
// timing, you build your consistency. So even when you guess right as fast as 1 second, there is still no consistency, which would be the green
// part covering 50%, centered in the middle. Around 10 questions, and 4 teams you're competing against.")
// A DRAGON-BOAT sprint on a sunny alpine lake: five long boats with dragon heads, each a crew of animal paddlers and a drummer who beats the
// rhythm; Foxino paddles at the front of the purple boat. A dragon boat is all about paddling together to the drum, so "consistency" is the
// crew's rhythm: every boat's speed AND how in time its paddlers are come from ONE number, its consistency (0..1).
// P1 (this file now): the boats, the crews, the course and the race with a placeholder rule (steady consistency). P2: the questions, the timing
// bar (green = the middle 50 % of the answer time) and the rival AI. P3+: polish.
import { askRhythm, trickCardAfter as trickCard, signPlace, fxRoot } from './askfx.js?v=10';
import { showHowTo, CD_T } from './pdhow.js?v=1';   // (class: the animated how-to at the start)
import { skinInstall, RIVER, setSnowText, PAL, uiReady } from './hpui.js?v=4';   // (2026-11-30, Michal: "for the paddling do it in different style like river alaskan look salmon": the river text and score skin)
// the river skin's extra parts: the rhythm bar in a cedar frame, the results card on a river-cream board
const RIVER_CSS = `
body.rvui .rBar{height:34px;border:4px solid #a8642f;border-radius:17px;background:#a8642f;box-shadow:0 0 0 3px #10313d,0 6px 0 3px #10313d,0 10px 18px rgba(8,30,40,.35);font:400 clamp(10px,2.9vw,15px)/26px 'Lilita One',sans-serif;letter-spacing:0;color:#fff;-webkit-text-stroke:4px #10313d;paint-order:stroke fill;text-shadow:none}
body.rvui .rBar s{opacity:1} body.rvui .rBar s.r{background:linear-gradient(180deg,#ff9aa6,#e2465f 60%,#b8293f)} body.rvui .rBar s.y{background:linear-gradient(180deg,#ffe48f,#f5a623 60%,#d9861a);border-left:3px solid #10313d} body.rvui .rBar s.g{background:linear-gradient(180deg,#8ff0b6,#2fb868 60%,#1f9152);border-left:3px solid #10313d} body.rvui .rBar s.y+s.r,body.rvui .rBar s.g+s.y{border-left:3px solid #10313d}
body.rvui .rBar u{top:-7px;bottom:-7px;width:10px;margin-left:-5px;border-radius:5px;background:linear-gradient(180deg,#ffffff,#e6f7f7);box-shadow:0 0 0 3px #10313d,0 0 12px #fff}
body.rvui .rBar.hit-green{box-shadow:0 0 0 3px #10313d,0 6px 0 3px #10313d,0 0 0 9px rgba(47,184,104,.55)} body.rvui .rBar.hit-bad{box-shadow:0 0 0 3px #10313d,0 6px 0 3px #10313d,0 0 0 9px rgba(226,70,95,.55)}
body.rvui .pdRes{background:radial-gradient(circle,rgba(8,40,52,.62),rgba(8,40,52,.25) 70%)}
body.rvui .pdRes .card{background:linear-gradient(180deg,#f7fcfa,#d8efe9);border:8px solid #a8642f;box-shadow:0 0 0 4px #10313d,0 10px 0 4px #10313d,0 20px 40px rgba(0,0,0,.35);color:#10313d}
body.rvui .pdRes h3{line-height:0;margin-bottom:10px} body.rvui .pdRes h3 canvas{display:block;margin:0 auto}
body.rvui .pdRes li{background:rgba(42,155,176,.14)} body.rvui .pdRes li.me{background:#ffe3d0;box-shadow:0 0 0 3px #f36a45} body.rvui .pdRes li b{color:#1d7f95} body.rvui .pdRes li em{color:#2c5a66}
body.rvui .pdRes .st big{color:#ffb020;-webkit-text-stroke:1.5px #10313d}`;
import { isMuted } from '/penalty/sound.js';
import { paddlingPodium, holdPodium } from './podium-paddling.js?v=2';   // (2026-12-02: the 3D podium on a pontoon at the end of the race)
import { tripoLoad, tripoField, tripoTick, tripoReset, wordPlane, pineImpostor, freeBakes, lodTrees } from './tripodress.js?v=3';   // (2026-12-01: the Tripo lake dressing)
const L = 300, LANE = 7, NB = 5;   // (the race length in metres, the lane width, the boats)
// (P2) ten questions, one every 27 m; each has a 6-second rhythm bar, green from 1.5 s to 4.5 s. How an answer moves the crew's consistency:
const QN = 10, T_ANS = 6, MARKS = Array.from({ length: QN }, (_, i) => 18 + i * 27);
// (2026-11-30, Michal: "Timing bar: 5 sections: RED 15% | YELLOW 20% | GREEN 30% | YELLOW 20% | RED 15%. Green gives the most speed, yellow medium,
// red SLOWS the boat") the zones' effect on the crew's consistency (= its speed), plus a small push (or brake) right away (KICK, m/s)
const GAIN = { green: 0.16, yelE: 0.07, yelL: 0.07, redE: -0.07, redL: -0.07, wrong: -0.14, timeout: -0.12 }, KICK = { green: 0.7, yelE: 0.3, yelL: 0.3, redE: -0.8, redL: -0.8, wrong: -0.6, timeout: -0.6 }, C0 = 0.45;
// the rival crews' consistency along the race (their own progress u = 0..1; no rubber-banding: they never look at Foxino), tuned (pdsim.js) so
// all-green answers usually win, mixed answers land mid-pack, careless ones are last: ROB-OTS the strong steady rival, BEAR CREW a fast starter
// that fades, HARE FORCE steady, OWL STARS a slow starter with a late surge
const ss = (a, b, x) => { const k = Math.max(0, Math.min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const RIV = { rob: (u) => 0.80 + 0.03 * Math.sin(u * 9), bear: (u) => 0.95 - 0.42 * ss(0.2, 0.65, u), hare: (u) => 0.72 + 0.03 * Math.sin(u * 7), owl: (u) => 0.5 + 0.42 * ss(0.4, 0.8, u) };
const TEAMS = {
  fox: { name: 'FOXINO', hull: 0x7b3fd1, trim: 0xffc23a, vest: 0xff8a1a, crew: 'fox', fur: 0x9a5ae0, flag: ['#7b3fd1', '#ffc23a'] },
  friend: { name: 'FRIEND', hull: 0xff7d22, trim: 0xffffff, vest: 0x2b3a7a, crew: 'fox', fur: 0xf08a3a, flag: ['#ff7d22', '#ffffff'] },
  rob: { name: 'ROB-OTS', hull: 0x2fb7c8, trim: 0xe8f0ff, vest: 0x2a3f7a, crew: 'robot', fur: 0xc9d2e3, flag: ['#2fb7c8', '#e8f0ff'] },
  bear: { name: 'BEAR CREW', hull: 0xe8304a, trim: 0xffe0a0, vest: 0xffd23f, crew: 'bear', fur: 0x8a5a3a, flag: ['#e8304a', '#ffe0a0'] },
  hare: { name: 'HARE FORCE', hull: 0x2fbf6a, trim: 0xffffff, vest: 0xff5fa2, crew: 'hare', fur: 0xf4efe6, flag: ['#2fbf6a', '#ffffff'] },
  owl: { name: 'OWL STARS', hull: 0xffa21f, trim: 0x5a3a8a, vest: 0x36b5e0, crew: 'owl', fur: 0xdcc9a6, flag: ['#ffa21f', '#5a3a8a'] } };
const ROWS = [2.3, 0.6, -1.1];   // (the paddlers' rows along the boat, front to back; two per row, left and right)
const S = { boats: [], a: null, phase: 'menu', time: 0, done: 0, place: 0, pc: C0, streak: 0, inR: 0, rock: 0, uT: { value: 0 }, uB: { value: null }, uBW: { value: new Float32Array(120) }, uP: { value: null }, shot: 'chase', shotT: 0, crowd: null, crowdN: 0, paddle: null, me: null };
if (/[?&]pdtest=1/.test(location.search)) window.PD = S;   // (tests)
export const _S = S;
// (2026-12-07, Michal: "paddling: divide into 4 groups and full screen of all 4 boats. Every group will have their own boat. They will need to
// click into the time ... The average will be what we want.") CLASS GAMES: the class is split into up to 4 crews by the teacher's whiteboard
// (pdcast.js, ?cast=1), which also runs the race. ?cls=1 = a student's phone: their crew's boat, moved by the board; each answer's timing moves the
// student's OWN rhythm (as alone), and the boat's rhythm is the average of its crew's.
const QPD = new URLSearchParams(location.search), CLS = QPD.get('cls') === '1' && window.parent !== window, CAST = QPD.get('cast') === '1', PID = QPD.get('pid') || '';
const CTEAMS = ['fox', 'bear', 'rob', 'hare'], CNAME = { fox: 'FOX CREW', bear: 'BEAR CREW', rob: 'ROB-OTS', hare: 'HARE FORCE' };
const CL = { on: CLS || CAST, team: null, n: 4, names: [], go: false, b: null, at: 0 };
const clsPost = (m) => { try { window.parent.postMessage(m, '*'); } catch (e) { /* no parent */ } };
if (CLS) addEventListener('message', (e) => { if (e.source !== window.parent) return; const m = e.data; if (!m || typeof m !== 'object' || !m.cls) return;
  if (m.cls === 'go') CL.go = true;
  else if (m.cls === 'msg' && m.m) { const q = m.m;
    if (q.t === 'teams' && q.T && q.T[PID] != null) clsTeam(q.T[PID] | 0, q.n || 4, q.names || []);
    else if (q.t === 'b' && Array.isArray(q.z)) { CL.b = q; CL.at = performance.now(); } } });
// this phone's crew (from the board, before GO and again at GO): its boat becomes "mine"; boats past the class's crews stay off the lake
function clsTeam(k, n, names) { CL.team = k; CL.n = n; CL.all = names; CL.names = names[k] || []; if (!S.boats.length) return; S.me = S.boats[k] || S.boats[0]; S.boats.forEach((B, i) => { B.g.visible = i < n; }); }
// a boat on the phone follows the board's (its last word, carried on by its speed for up to a second)
function clsBoat(E, B, rdt) {
  const i = S.boats.indexOf(B), q = CL.b, age = Math.min(1, (performance.now() - CL.at) / 1000), f = q.f[i] || 0, tz = (q.z[i] || 0) + (f ? 0 : (q.v[i] || 0) * age);
  B.z = Math.abs(tz - B.z) > 15 ? tz : E.damp(B.z, tz, 6, rdt); B.v = q.v[i] || 0; B.c = q.c[i] ?? B.c;
  if (f && !B.fin) { B.fin = true; B.finT = f; B.place = ++S.done; }
}
const laneX = (i) => (i - 2) * LANE;
const hsh = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); };
// (2026-11-30) the waves: ONE function for the water's surface, the floats on it and the boats riding it (the GLSL and the JS give the same heights)
const WAVE_GLSL = `float pdWave(vec2 p, float t) { return 0.10 * sin(p.x * 0.55 + t * 1.5) + 0.08 * sin(p.y * 0.38 - t * 1.15) + 0.05 * sin((p.x + p.y) * 1.05 + t * 2.2); }
vec2 pdWaveD(vec2 p, float t) { float c3 = 0.0525 * cos((p.x + p.y) * 1.05 + t * 2.2); return vec2(0.055 * cos(p.x * 0.55 + t * 1.5) + c3, 0.0304 * cos(p.y * 0.38 - t * 1.15) + c3); }`;
const wave = (x, z, t) => 0.10 * Math.sin(x * 0.55 + t * 1.5) + 0.08 * Math.sin(z * 0.38 - t * 1.15) + 0.05 * Math.sin((x + z) * 1.05 + t * 2.2);
// a material for things floating on the lake: each instance (or, perVertex, each vertex: the ropes) is lifted by the wave at its spot
function floatMat(mat, perVertex = false) { mat.onBeforeCompile = (sh) => { sh.uniforms.uT = S.uT; sh.vertexShader = 'uniform float uT;\n' + WAVE_GLSL + '\n' + sh.vertexShader.replace('#include <begin_vertex>', perVertex ? `#include <begin_vertex>
  { vec4 wp = modelMatrix * vec4(position, 1.0); transformed.y += pdWave(wp.xz, uT); }` : `#include <begin_vertex>
  #ifdef USE_INSTANCING
  { vec4 ic = modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0); transformed.y += pdWave(ic.xz, uT) / max(instanceMatrix[1][1], 0.01); }
  #endif`); }; mat.customProgramCacheKey = () => 'pdfloat' + (perVertex ? 'v' : 'i'); return mat; }
// the hull's footprint for the dry-boat cut in the water shader: its half-width in 24 slices along the boat, measured at and just above the
// waterline (a little inside, so the water still meets the hull's outside)
function hullProf(THREE, B, mesh) { const i = S.boats.indexOf(B); if (i < 0 || i > 4) return; B.g.updateMatrixWorld(true);
  const m = new THREE.Matrix4().copy(B.g.matrixWorld).invert().multiply(mesh.matrixWorld), pa = mesh.geometry.attributes.position, v = new THREE.Vector3(), pts = []; let z0 = 1e9, z1 = -1e9;
  for (let k = 0; k < pa.count; k++) { v.fromBufferAttribute(pa, k).applyMatrix4(m); if (v.y < -0.03 || v.y > 0.3) continue; pts.push(v.x, v.z); z0 = Math.min(z0, v.z); z1 = Math.max(z1, v.z); }
  if (pts.length < 20) return; const w = new Array(24).fill(0); for (let k = 0; k < pts.length; k += 2) { const b = Math.min(23, Math.floor((pts[k + 1] - z0) / (z1 - z0) * 24)); w[b] = Math.max(w[b], Math.abs(pts[k])); }
  for (let b = 0; b < 24; b++) S.uBW.value[i * 24 + b] = Math.max(0, Math.min(w[b], w[Math.max(0, b - 1)] || w[b], w[Math.min(23, b + 1)] || w[b]) - 0.05);
  B.pz0 = z0 + 0.15; B.pz1 = z1 - 0.15; }
function hullProfCode(B) { const i = S.boats.indexOf(B); if (i < 0 || i > 4) return; for (let b = 0; b < 24; b++) { const u = (b + 0.5) / 24; S.uBW.value[i * 24 + b] = Math.max(0, 0.6 * Math.pow(Math.sin(Math.PI * u), 0.55) - 0.06); } B.pz0 = -5.5; B.pz1 = 5.5; }

// ---- small geometry helpers: everything is built in code, flat-shaded, one vertex-coloured mesh per object --------------------------------
function merge(THREE, parts) {   // parts: [geometry, colour, matrix?] → one non-indexed geometry with vertex colours
  const pos = [], col = [], C = new THREE.Color();
  for (const [g0, c, m] of parts) { const g = (g0.index ? g0.toNonIndexed() : g0.clone()); if (m) g.applyMatrix4(m); const p = g.attributes.position.array, own = c == null && g.attributes.color ? g.attributes.color.array : null; if (!own) C.set(c);
    for (let i = 0; i < p.length; i += 3) { pos.push(p[i], p[i + 1], p[i + 2]); const k = 0.94 + hsh(i, p.length) * 0.12; if (own) col.push(own[i], own[i + 1], own[i + 2]); else col.push(C.r * k, C.g * k, C.b * k); } }   // (c = null: keep the part's own colours)
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}
const M4 = (THREE, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz));

// the hull: a long narrow V-section, pointed at both ends, a dragon-scale stripe along the side, a wooden gunwale; the dragon's neck and head
// at the bow, its curled tail at the stern, the drum at the front
function hullGeo(THREE, T) {
  const N = 16, len = 11.4, pos = [], col = [], cH = new THREE.Color(T.hull), cT = new THREE.Color(T.trim), cW = new THREE.Color(0x8a5a32), cB = new THREE.Color(T.hull).multiplyScalar(0.55);
  const ring = (u) => { const z = (u - 0.5) * len, w = 0.68 * Math.pow(Math.sin(Math.PI * Math.min(0.999, Math.max(0.001, u))), 0.55), top = 0.42 + 0.18 * Math.pow(Math.abs(u - 0.5) * 2, 3);
    return [[-w, top, z], [-w * 0.92, 0.12, z], [-w * 0.45, -0.2, z], [w * 0.45, -0.2, z], [w * 0.92, 0.12, z], [w, top, z]]; };
  const tri = (a, b, c, C) => { pos.push(...a, ...b, ...c); for (let i = 0; i < 3; i++) col.push(C.r, C.g, C.b); };
  for (let i = 0; i < N; i++) { const A = ring(i / N), B = ring((i + 1) / N);
    for (let k = 0; k < 5; k++) { const C = k === 0 || k === 4 ? ((i % 2) ? cT : cH) : k === 2 ? cB : cH; tri(A[k], B[k], B[k + 1], C); tri(A[k], B[k + 1], A[k + 1], C); }   // (the outside: the scale stripe takes turns gold / hull colour)
    tri(A[5], B[5], B[0], cW); tri(A[5], B[0], A[0], cW); }   // (the deck / gunwale)
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), ico = (r, det = 0) => new THREE.IcosahedronGeometry(r, det), cone = (r, h, s = 5) => new THREE.ConeGeometry(r, h, s);
  const parts = [[g, null],
    // the dragon: the neck rising from the bow, the head, the open red mouth, white eyes with dark pupils, golden horns and a mane
    [box(0.36, 1.25, 0.42), T.hull, M4(THREE, 0, 0.95, 5.55, 0.42)], [box(0.62, 0.52, 0.82), T.hull, M4(THREE, 0, 1.62, 6.0, 0.08)], [box(0.5, 0.22, 0.62), T.hull, M4(THREE, 0, 1.5, 6.55, 0.1)],
    [box(0.46, 0.12, 0.55), 0xd83040, M4(THREE, 0, 1.34, 6.6, 0.25)], [ico(0.12), 0xffffff, M4(THREE, -0.27, 1.75, 6.25)], [ico(0.12), 0xffffff, M4(THREE, 0.27, 1.75, 6.25)],
    [ico(0.06), 0x2a1d40, M4(THREE, -0.33, 1.76, 6.3)], [ico(0.06), 0x2a1d40, M4(THREE, 0.33, 1.76, 6.3)],
    [cone(0.08, 0.5), T.trim, M4(THREE, -0.18, 2.02, 5.82, -0.6)], [cone(0.08, 0.5), T.trim, M4(THREE, 0.18, 2.02, 5.82, -0.6)],
    [box(0.1, 0.5, 0.7), T.trim, M4(THREE, 0, 1.45, 5.45, 0.42)],
    // the tail: a curl up at the stern
    [cone(0.22, 1.2, 5), T.hull, M4(THREE, 0, 1.0, -6.05, -0.75)], [cone(0.14, 0.6, 5), T.trim, M4(THREE, 0, 1.62, -6.55, -1.6)],
    // the drum at the front, a seat for the drummer facing the crew
    [new THREE.CylinderGeometry(0.34, 0.34, 0.36, 10), 0xd8b47a, M4(THREE, 0, 0.66, 4.05)], [new THREE.CylinderGeometry(0.35, 0.35, 0.06, 10), 0xc0302a, M4(THREE, 0, 0.86, 4.05)]];
  return merge(THREE, parts);
}

// the crews: little animal paddlers (the same chunky low-poly style as FoxSports), one body mesh + one arms-and-paddle mesh each (~130 triangles)
function crewGeo(THREE, T) {
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), ico = (r, det = 0) => new THREE.IcosahedronGeometry(r, det), cone = (r, h, s = 4) => new THREE.ConeGeometry(r, h, s);
  const fur = T.fur, P = [[box(0.42, 0.5, 0.32), T.vest, M4(THREE, 0, 0.3, 0)], [box(0.3, 0.2, 0.36), 0x3a3a6a, M4(THREE, 0, 0.04, 0.06)]];   // (the life vest, the shorts)
  if (T.crew === 'robot') P.push([box(0.38, 0.34, 0.36), fur, M4(THREE, 0, 0.74, 0)], [box(0.3, 0.12, 0.05), 0x46e6ff, M4(THREE, 0, 0.76, 0.18)], [new THREE.CylinderGeometry(0.02, 0.02, 0.22, 4), 0x9aa6c0, M4(THREE, 0, 1.0, 0)], [ico(0.05), 0xff4d6d, M4(THREE, 0, 1.12, 0)]);
  else { P.push([ico(0.24, 0), fur, M4(THREE, 0, 0.76, 0, 0, 0, 0, 1, 0.95, 1)]);
    if (T.crew === 'fox') P.push([cone(0.09, 0.24), fur, M4(THREE, -0.13, 1.0, 0, 0, 0, 0.25)], [cone(0.09, 0.24), fur, M4(THREE, 0.13, 1.0, 0, 0, 0, -0.25)], [cone(0.08, 0.18), 0xfff4e6, M4(THREE, 0, 0.72, 0.22, Math.PI / 2)]);
    if (T.crew === 'bear') P.push([ico(0.08), fur, M4(THREE, -0.17, 0.95, 0)], [ico(0.08), fur, M4(THREE, 0.17, 0.95, 0)], [ico(0.1), 0xd9b48a, M4(THREE, 0, 0.7, 0.2)]);
    if (T.crew === 'hare') P.push([box(0.08, 0.36, 0.05), fur, M4(THREE, -0.08, 1.12, 0, 0, 0, 0.12)], [box(0.08, 0.36, 0.05), fur, M4(THREE, 0.08, 1.12, 0, 0, 0, -0.12)], [box(0.04, 0.26, 0.02), 0xff9ac0, M4(THREE, -0.08, 1.12, 0.03, 0, 0, 0.12)], [box(0.04, 0.26, 0.02), 0xff9ac0, M4(THREE, 0.08, 1.12, 0.03, 0, 0, -0.12)]);
    if (T.crew === 'owl') P.push([ico(0.09), 0xffffff, M4(THREE, -0.09, 0.8, 0.19)], [ico(0.09), 0xffffff, M4(THREE, 0.09, 0.8, 0.19)], [ico(0.045), 0x2a1d40, M4(THREE, -0.09, 0.8, 0.26)], [ico(0.045), 0x2a1d40, M4(THREE, 0.09, 0.8, 0.26)], [cone(0.05, 0.12), 0xffb020, M4(THREE, 0, 0.7, 0.22, Math.PI / 2)], [cone(0.05, 0.14), fur, M4(THREE, -0.15, 0.97, 0, 0, 0, 0.4)], [cone(0.05, 0.14), fur, M4(THREE, 0.15, 0.97, 0, 0, 0, -0.4)]);
    if (T.crew !== 'owl' && T.crew !== 'robot') P.push([ico(0.035), 0x2a1d40, M4(THREE, -0.08, 0.8, 0.21)], [ico(0.035), 0x2a1d40, M4(THREE, 0.08, 0.8, 0.21)]); }
  const body = merge(THREE, P);
  // the arms and the paddle (built for a paddler on the boat's LEFT; mirrored for the right): pivot at the shoulders, the shaft down and out to the blade
  const arm = merge(THREE, [[box(0.1, 0.1, 0.46), T.vest, M4(THREE, -0.12, 0.05, 0.2, 0.3)], [box(0.1, 0.1, 0.46), T.vest, M4(THREE, 0.12, -0.05, 0.2, 0.55)],
    [new THREE.CylinderGeometry(0.03, 0.03, 1.75, 5), 0xd8b47a, M4(THREE, -0.32, -0.25, 0.42, 0, 0, 0.55)], [box(0.05, 0.42, 0.2), T.trim, M4(THREE, -0.72, -0.98, 0.42, 0, 0, 0.55)],
    [ico(0.07), fur, M4(THREE, -0.1, 0.0, 0.44)], [ico(0.07), fur, M4(THREE, -0.45, -0.45, 0.44)]]);
  return { body, arm };
}

function flagTex(THREE, T) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 160; const g = c.getContext('2d');
  g.fillStyle = T.flag[0]; g.fillRect(0, 0, 256, 160); g.fillStyle = T.flag[1]; g.fillRect(0, 118, 256, 42);
  g.font = '900 38px "Lilita One", "Arial Black", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 8; g.strokeStyle = 'rgba(29,22,64,.85)'; g.strokeText(T.name, 128, 62); g.fillStyle = '#fff'; g.fillText(T.name, 128, 62);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// ---- (N19–N22, night 27→28 Nov, Michal: "make models for the team members using Tripo ... every boat unique") the lanes' real boats and crews ----
// Five dragon boats (fox, robot, bear, hare, owl: LOD0 ~3.3k / LOD1 ~0.9k, seats as empties), five animal crews (skinned, ~1.2k / 0.39k, clips
// paddle_L / paddle_R / cheer / drum with the paddle and mallets keyed), and the summer-lake kit (the race arch, the start pontoon, lane posts,
// tents, team flags). They load after the code-built race is up and take its place; each paddler's clip is driven by the boat's stroke phase, so
// the crew's rhythm (and how out of time it gets when the consistency drops) works exactly as before.
const PK_FILES = { boats: ['Boat_Fox', 'Boat_Robot', 'Boat_Bear', 'Boat_Hare', 'Boat_Owl'], crews: ['Crew_Fox', 'Crew_Robot', 'Crew_Bear', 'Crew_Hare', 'Crew_Owl'], scenery: ['SM_RaceArch', 'SM_Pontoon', 'SM_LanePost', 'SM_Tent', 'SM_TeamFlag'], 'night/trees': ['SM_Tree_Tall', 'SM_Tree_Full', 'SM_Tree_Young'] };
const TEAMK = { fox: 'Fox', friend: 'Fox', rob: 'Robot', bear: 'Bear', hare: 'Hare', owl: 'Owl' }, SEATS = ['L1', 'L2', 'L3', 'R1', 'R2', 'R3', 'Drum'];
let PK_P = null;
function padKit(E) { return PK_P || (PK_P = Promise.all(Object.entries(PK_FILES).flatMap(([d, L]) => L.map((n) => E.loadGLB(`models/${d.includes('/') ? d : 'paddling/' + d}/${n}.glb?v=1`).then((gl) => [n, gl]).catch(() => [n, null])))).then((L) => Object.fromEntries(L.filter(([, o]) => o)))); }
function cloneSkinned(src) {   // (a skinned model's copy with its own skeleton: the bones re-bound to the copy's own bones)
  const c = src.clone(true), map = new Map(), par = (a, b) => { map.set(a, b); for (let i = 0; i < a.children.length; i++) par(a.children[i], b.children[i]); }; par(src, c);
  src.traverse((a) => { if (!a.isSkinnedMesh) return; const b = map.get(a), sk = a.skeleton.clone(); sk.bones = a.skeleton.bones.map((bn) => map.get(bn)); b.bind(sk, a.bindMatrix); }); return c;
}
const signTx = (tex) => { const t = tex.clone(); t.flipY = false; t.needsUpdate = true; return t; };   // (glTF UVs)
function numTex(THREE, n) { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#16205a'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#ffc23a'; g.fillRect(14, 14, 228, 228); g.fillStyle = '#16205a';
  g.font = '400 190px "Lilita One", "Arial Black", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(n), 128, 140); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function padDress(E, kit) {
  const { THREE } = E, mat = (o, f) => o.traverse((m) => { if (m.isMesh) f(m, (m.material && m.material.name) || ''); });
  for (const B of S.boats) { const k = TEAMK[B.team], boat = kit['Boat_' + k], crew = kit['Crew_' + k]; if (!boat || !crew) continue;
    for (const o of [...B.g.children]) if (o.isMesh && o.geometry === S.hulls[B.team]) B.g.remove(o);
    for (const P of B.pad) B.g.remove(P.g); B.g.remove(B.dr); B.g.remove(B.flag); for (const o of [...B.g.children]) if (o.isMesh && o.geometry.type === 'CylinderGeometry') B.g.remove(o);   // (the code flag and its pole: the dragon boat has its own tail)
    const bs = boat.scene.clone(true); B.g.add(bs); const me = B === S.me && !CL.on;
    mat(bs, (m) => { m.castShadow = me && !/_LOD1$/.test(m.name); m.userData.noCast = !m.castShadow; m.receiveShadow = true; });
    if (B.team === 'friend') mat(bs, (m) => { m.material = m.material.clone(); m.material.color.setRGB(1.25, 0.82, 0.55); });   // (the friend's boat: the fox boat in warm orange)
    B.kl0 = bs.getObjectByName('Boat_' + k); B.kl1 = bs.getObjectByName('Boat_' + k + '_LOD1'); const clips = Object.fromEntries(crew.animations.map((c) => [c.name, c])); B.kc = [];
    for (const sn of SEATS) { if (me && sn === 'L1') continue; const seat = bs.getObjectByName('Seat_' + sn); if (!seat) continue;
      const c = cloneSkinned(crew.scene); c.position.set(seat.position.x, 0, seat.position.z); if (sn === 'Drum') c.rotation.y = Math.PI; B.g.add(c); const l0 = [], l1 = [];
      c.traverse((o) => { if (o.isSkinnedMesh) (/_LOD1$/.test(o.name) ? l1 : l0).push(o); if (o.isMesh) { o.castShadow = false; o.userData.noCast = true; o.receiveShadow = true; } });   /* (2026-11-30: the crews cast no shadows: ~7k triangles saved for the lake's new detail; the hull and Foxino still do) */
      c.traverse((o) => { if (/^Mallet/.test(o.name)) o.visible = sn === 'Drum'; else if (/^Paddle/.test(o.name)) o.visible = sn !== 'Drum'; });   /* (a prop keyed to scale 0 is still drawn: hide the ones this seat never uses) */
      const mx = new THREE.AnimationMixer(c), clip = sn === 'Drum' ? clips.drum : sn[0] === 'L' ? clips.paddle_L : clips.paddle_R, act = mx.clipAction(clip); act.play();
      for (const m of l0) m.visible = me; for (const m of l1) m.visible = !me;   /* (the right level of detail from the first frame) */
      B.kc.push({ c, mx, act, cheer: clips.cheer ? mx.clipAction(clips.cheer) : null, drum: sn === 'Drum', dur: clip.duration, l0, l1, j: hsh(B.lane * 7 + SEATS.indexOf(sn), 5) * 2 - 1, cheering: false }); }
    if (me && B.kl0) {   // (v96 B4: his hull, right in front of the camera: crisp painted dragon scales and a gold trim band laid over the baked texture in the
      // hull's own space (sharp at any distance, no new UVs needed), only along the sides between the dragon's head and tail)
      const hm = B.kl0.material.clone(); if (hm.map) { hm.map.anisotropy = 8; } hm.onBeforeCompile = (sh) => {
        sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLp; varying vec3 vLn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLp = position; vLn = normal;');
        sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vLp; varying vec3 vLn;').replace('#include <map_fragment>', `#include <map_fragment>
          float sideK = (1.0 - smoothstep(0.55, 0.8, vLn.y)) * (1.0 - smoothstep(4.4, 4.9, abs(vLp.z))) * step(vLp.y, 0.5);
          vec2 q = vec2(vLp.z * 3.2, vLp.y * 7.5); q.x += 0.5 * floor(q.y); vec2 f = fract(q) - vec2(0.5, 0.0); float arc = length(vec2(f.x, f.y * 0.9));
          float edge = smoothstep(0.42, 0.48, arc) * (1.0 - smoothstep(0.5, 0.58, arc));
          vec3 paint = mix(vec3(0.20, 0.05, 0.64), vec3(0.34, 0.11, 0.78), smoothstep(0.0, 0.5, f.y)); paint = mix(paint, vec3(0.06, 0.02, 0.24), edge);
          paint = mix(paint, vec3(1.0, 0.30, 0.03), smoothstep(0.04, -0.02, vLp.y));
          float aa = max(fwidth(vLp.y), 0.002); diffuseColor.rgb = mix(diffuseColor.rgb, paint, sideK * (1.0 - smoothstep(0.34 - aa, 0.34 + aa, vLp.y)));
          float trim = smoothstep(0.34 - aa, 0.34 + aa, vLp.y) * (1.0 - smoothstep(0.5 - aa, 0.5 + aa, vLp.y)) * sideK;
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.0, 0.55, 0.05), trim);`); };
      hm.customProgramCacheKey = () => 'foxhull-v4'; B.kl0.material = hm; }
    if (me) {   // (N19–N22b, v96: his own boat, right in front of the camera: a 4th row of paddlers and a steerer at the stern on little benches, so the
      // whole length is crewed, and a crisp painted plank deck over the boat's own (smeary close up) floor)
      const wood = new THREE.MeshStandardMaterial({ color: 0xb07a46, roughness: 0.7 }), extra = [['X1', 0.42, -2.75, 'paddle_L'], ['X2', -0.42, -2.75, 'paddle_R'], ['ST', 0, -4.3, 'steer']];
      const bench = new THREE.Mesh(new THREE.BoxGeometry(1.02, 0.06, 0.3), wood); bench.position.set(0, 0.33, -2.75); bench.castShadow = bench.receiveShadow = true; B.g.add(bench);
      const stool = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.34, 0.34), wood); stool.position.set(0, 0.18, -4.3); stool.castShadow = stool.receiveShadow = true; B.g.add(stool);
      const pc = document.createElement('canvas'); pc.width = 256; pc.height = 1024; const pg = pc.getContext('2d'); for (let i = 0; i < 4; i++) { pg.fillStyle = ['#c48a52', '#b97d47', '#cf9760', '#bd8249'][i]; pg.fillRect(i * 64, 0, 64, 1024); pg.fillStyle = 'rgba(70,40,20,.55)'; pg.fillRect(i * 64, 0, 3, 1024); for (let y = (i * 173) % 256; y < 1024; y += 256) { pg.fillRect(i * 64, y, 64, 3); pg.fillStyle = 'rgba(60,35,15,.7)'; pg.beginPath(); pg.arc(i * 64 + 10, y + 12, 2.5, 0, 7); pg.arc(i * 64 + 54, y + 12, 2.5, 0, 7); pg.fill(); pg.fillStyle = 'rgba(70,40,20,.55)'; } }
      const pt = new THREE.CanvasTexture(pc); pt.colorSpace = THREE.SRGBColorSpace; pt.anisotropy = 8; pt.wrapT = THREE.RepeatWrapping; pt.repeat.set(1, 3);
      const deck = new THREE.Mesh(new THREE.PlaneGeometry(1.08, 8.0), new THREE.MeshStandardMaterial({ map: pt, roughness: 0.75 })); deck.rotation.x = -Math.PI / 2; deck.position.set(0, 0.05, -0.4); deck.receiveShadow = true; B.g.add(deck);
      for (const [nm, x, z, cl] of extra) { const c = cloneSkinned(crew.scene); c.position.set(x, 0, z); B.g.add(c); const l0 = [], l1 = [];
        c.traverse((o) => { if (o.isSkinnedMesh) (/_LOD1$/.test(o.name) ? l1 : l0).push(o); if (o.isMesh) { o.castShadow = false; o.userData.noCast = true; o.receiveShadow = true; } if (/^Mallet/.test(o.name)) o.visible = false; });
        for (const m of l1) m.visible = false; const mx = new THREE.AnimationMixer(c), clip = cl === 'paddle_L' ? clips.paddle_L : clips.paddle_R, act = mx.clipAction(clip); act.play();
        B.kc.push({ c, mx, act, cheer: clips.cheer ? mx.clipAction(clips.cheer) : null, drum: false, steer: cl === 'steer', dur: clip.duration, l0, l1, j: hsh(B.lane * 7 + nm.length, 9) * 2 - 1, cheering: false }); } }
    if (B.kl0) B.kl0.visible = me; if (B.kl1) B.kl1.visible = !me; B.kit = true; if (B.kl0) hullProf(THREE, B, B.kl0); }
  padTrees(E, kit); S.a.g.position.set(0.42, 0.36, ROWS[0]);   /* (v97: seat L1, +X = his left: the side his paddle stroke reaches, so the blade is in the water outside the hull) */   // (Foxino sits on seat R1 of his boat: the boat's -X side, his paddle on that side as before)
  // the summer-lake kit: the race arches, the start pontoon and lane posts, the tents and team flags
  if (kit.SM_RaceArch) for (const A of S.archG || []) { const a = kit.SM_RaceArch.scene.clone(true); a.position.set(0, 0, A.z);
    mat(a, (m, n) => { if (/tint/i.test(n)) m.material = new THREE.MeshStandardMaterial({ color: A.color, roughness: 0.5 }); else if (/signface/i.test(n)) { m.material = new THREE.MeshBasicMaterial({ map: signTx(E.bannerMaterial(A.text, A.color).map), toneMapped: false }); const back = m.clone(); back.rotation.y += Math.PI; back.userData.sfBack = true; (A.backs || (A.backs = [])).push([m.parent, back]); } m.castShadow = false; m.userData.noCast = true; });
    for (const [par, bk] of A.backs || []) if (!bk.parent) par.add(bk);   // (the banner reads the right way round from both sides: a second face turned to the far side)
    E.scene.remove(A.ag); E.scene.add(a); A.kit = a; }
  if (kit.SM_Pontoon) { for (const o of S.pont || []) if (o.parent) o.parent.remove(o);
    for (let i = 0; i < NB; i++) { const p = kit.SM_Pontoon.scene.clone(true); p.position.set(laneX(i), 0, -8.2); mat(p, (m) => { m.receiveShadow = true; m.castShadow = false; m.userData.noCast = true; }); E.scene.add(p);
      if (kit.SM_LanePost) { const q = kit.SM_LanePost.scene.clone(true); q.position.set(laneX(i) + 2.6, 0.35, -8.6); q.rotation.y = Math.PI; mat(q, (m, n) => { if (/signface/i.test(n)) m.material = new THREE.MeshBasicMaterial({ map: signTx(numTex(THREE, i + 1)), toneMapped: false }); m.userData.noCast = true; }); E.scene.add(q); } } }
  if (kit.SM_Tent) for (const [t, x, z, c] of S.tents || []) { const n = kit.SM_Tent.scene.clone(true); n.position.set(x, t.position.y, z); n.rotation.y = hsh(x, z) * 6.28; mat(n, (m, nm) => { if (/tint/i.test(nm)) m.material = new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, side: THREE.DoubleSide }); m.castShadow = false; m.userData.noCast = true; }); if (t.parent) t.parent.remove(t); E.scene.add(n); }
  if (kit.SM_TeamFlag && S.shoreH) { const cols = [0x7b3fd1, 0x2fb7c8, 0xe8304a, 0x2fbf6a, 0xffa21f]; let i = 0;
    for (const [x0, z0] of [[-39, -24], [39, -24], [-39, L - 24], [39, L + 18]]) for (let k = 0; k < 3; k++, i++) { const x = x0 + Math.sign(x0) * (k % 2) * 1.5, z = z0 + k * 4, f = kit.SM_TeamFlag.scene.clone(true), col = cols[i % 5];
      f.position.set(x, S.shoreH(x, z), z); f.rotation.y = x0 < 0 ? Math.PI / 2 : -Math.PI / 2; mat(f, (m, n) => { if (/tint|signface/i.test(n)) m.material = new THREE.MeshStandardMaterial({ color: col, roughness: 0.8, side: THREE.DoubleSide }); m.castShadow = false; m.userData.noCast = true; }); E.scene.add(f); } }
}
// (v96) the shore trees: lane D's snowy trees (their cheap LOD1, ~130 tris) along the near shores; far up the hills crossed-quad snowy firs drawn
// on a canvas (4 triangles each), so the 300 trees cost about as much as the old faceted ones
function snowFirTex(THREE) { const c = document.createElement('canvas'); c.width = 128; c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#5a3c26'; g.fillRect(58, 214, 12, 42);
  for (let i = 0; i < 5; i++) { const y = 30 + i * 40, w = 26 + i * 12; g.fillStyle = i % 2 ? '#24573f' : '#2a6448'; g.beginPath(); g.moveTo(64, y - 30); g.lineTo(64 - w, y + 26); g.lineTo(64 + w, y + 26); g.closePath(); g.fill();
    g.fillStyle = '#f3f7ff'; g.beginPath(); g.moveTo(64, y - 30); g.lineTo(64 - w * 0.55, y + 2); g.quadraticCurveTo(64, y + 10, 64 + w * 0.55, y + 2); g.closePath(); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function padTrees(E, kit) {
  const { THREE } = E, T = ['SM_Tree_Tall', 'SM_Tree_Full', 'SM_Tree_Young'].map((k) => kit[k]); if (!T.every(Boolean) || !S.shoreTrees) return; const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), sc = new THREE.Vector3();
  const near = S.shoreTrees.filter((t) => Math.abs(t[0]) < 62), far = S.shoreTrees.filter((t) => Math.abs(t[0]) >= 62);
  T.forEach((src, ti) => { const L2 = near.filter((t, k) => k % 3 === ti); if (!L2.length) return; src.scene.updateMatrixWorld(true); src.scene.traverse((part) => { if (!part.isMesh || !/_LOD1$/i.test(part.name)) return;
    const im = new THREE.InstancedMesh(part.geometry, part.material, L2.length); L2.forEach(([x, y, z, s2], k) => { q.setFromAxisAngle(Y, k * 2.1); im.setMatrixAt(k, m4.compose(p.set(x, y - 0.2, z), q, sc.setScalar([0.75, 1.0, 1.9][ti] * s2)).multiply(part.matrixWorld)); });
    im.computeBoundingSphere(); im.castShadow = false; im.userData.noCast = true; im.receiveShadow = true; E.scene.add(im); (S.padTreeIMs || (S.padTreeIMs = [])).push(im); }); });
  const qg = new THREE.PlaneGeometry(1, 2), q2 = qg.clone().rotateY(Math.PI / 2), geo = new THREE.BufferGeometry(), pa = [...qg.attributes.position.array, ...q2.attributes.position.array], ua = [...qg.attributes.uv.array, ...q2.attributes.uv.array];
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pa, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(ua, 2)); geo.setIndex([0, 2, 1, 2, 3, 1, 4, 6, 5, 6, 7, 5]); geo.translate(0, 1, 0);
  const im = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ map: snowFirTex(THREE), alphaTest: 0.5, side: THREE.DoubleSide, color: 0xd8dcf0 }), far.length);
  far.forEach(([x, y, z, s2], k) => im.setMatrixAt(k, m4.compose(p.set(x, y - 0.2, z), q.setFromAxisAngle(Y, k * 0.7), sc.set(3.4 * s2, 4.2 * s2, 3.4 * s2)))); im.computeBoundingSphere(); im.userData.noCast = true; E.scene.add(im); (S.padTreeIMs || (S.padTreeIMs = [])).push(im);
  for (const o of S.treeIMs || []) if (o.parent) o.parent.remove(o);
}
function buoyLod(E) { if (!S.bChunks) return; const cz = E.camera.position.z; for (const c of S.bChunks) { const n = c.z > cz - 15 && c.z < cz + 40; c.near.visible = n; c.far.visible = !n; for (const o of c.ex || []) o.visible = n; }
  for (const c of S.rockChunks || []) c.o.visible = c.z > cz - 30 && c.z < cz + 80; }
function padAnim(E, B, t, sync, slow) {   // every frame: the boat's and crew's level of detail, and each paddler's clip at the boat's stroke phase
  const d = E.camera.position.distanceTo(B.g.position), near = B === S.me ? d < 40 && !S.pod : B === S.friendB ? false : d < (S.shot === 'start' ? 0 : 6);   /* (only his own boat in full detail, the others when right beside the camera) */ if (B.kl0) B.kl0.visible = near; if (B.kl1) B.kl1.visible = !near;
  if (!near && slow) return;
  for (const K of B.kc) { for (const m of K.l0) m.visible = near; for (const m of K.l1) m.visible = !near;
    if (B.fin && K.cheer && !K.drum) { if (!K.cheering) { K.act.stop(); K.cheer.play(); K.cheering = true; } K.mx.setTime(((t * 0.9 + K.j) % 1.5 + 1.5) % 1.5); continue; }
    if (K.cheering) { K.cheer.stop(); K.act.play(); K.cheering = false; }
    const f = K.steer ? 0.45 + 0.05 * Math.sin(t * 1.3) : K.drum ? ((B.ph % 1) + 1) % 1 : (((B.ph + K.j * sync * 0.42 + 0.25) % 1) + 1) % 1; K.mx.setTime(f * K.dur * 0.999); }   /* (the steerer holds his blade in the water behind, moving it gently) */
}
function makeBoat(E, team, lane) {
  const { THREE } = E, T = TEAMS[team], grp = new THREE.Group(), mat = S.vmat;
  const hull = new THREE.Mesh(S.hulls[team] || (S.hulls[team] = hullGeo(THREE, T)), mat); hull.castShadow = true; hull.receiveShadow = true; grp.add(hull);
  const cg = S.crews[team] || (S.crews[team] = crewGeo(THREE, T)), pad = [];
  ROWS.forEach((z, r) => [-1, 1].forEach((sd, k) => {
    const p = new THREE.Group(); p.position.set(sd * 0.3, 0.38, z);
    const body = new THREE.Mesh(cg.body, mat); body.castShadow = true; p.add(body);
    const arms = new THREE.Group(); arms.position.set(0, 0.62, 0.02); const am = new THREE.Mesh(cg.arm, mat); am.castShadow = true; if (sd > 0) am.scale.x = -1; arms.add(am); p.add(arms);
    grp.add(p); pad.push({ g: p, body, arms, sd, row: r, j: hsh(lane * 7 + r, k) * 2 - 1 }); }));
  // the drummer at the front, facing the crew, beating the drum on every stroke
  const dr = new THREE.Group(); dr.position.set(0, 0.42, 4.65); dr.rotation.y = Math.PI; const dBody = new THREE.Mesh(cg.body, mat); dr.add(dBody);
  const stick = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.06, 0.55), new THREE.MeshStandardMaterial({ color: 0xd8b47a, roughness: 0.8 })); const sticks = new THREE.Group(); sticks.position.set(0, 0.62, 0.05); stick.position.set(0.12, 0, 0.27); sticks.add(stick); dr.add(sticks); grp.add(dr);
  // the team flag at the stern
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.8, 5), new THREE.MeshStandardMaterial({ color: 0xeeeeee, roughness: 0.6 })); pole.position.set(0, 1.3, -5.1); grp.add(pole);
  const flag = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.62), new THREE.MeshStandardMaterial({ map: flagTex(THREE, T), side: THREE.DoubleSide, roughness: 0.8 })); flag.position.set(0, 1.85, -5.6); flag.rotation.y = Math.PI / 2; grp.add(flag);
  // the wake: a soft white V behind the boat (stretches with the speed)
  const wake = new THREE.Mesh(S.wakeGeo, S.wakeMat); wake.rotation.x = -Math.PI / 2; wake.position.set(0, 0.04, -6.0); wake.renderOrder = 2; grp.add(wake);
  E.scene.add(grp);
  return { team, T, lane, x: laneX(lane), z: 0, v: 0, c: 0.6, ph: hsh(lane, 3), g: grp, pad, dr, sticks, flag, wake, fin: false, finT: 0, catch: 0 };
}

// the water (2026-11-30, Michal: "no water inside the boat ... more detail: the water"): a fine patch that follows the race (the waves exact where
// the boats are) over a coarse lake; every pixel gets its own wave normal (big swells + fine ripples near the camera), the dusk sky at grazing
// angles, sun glints, pale crests, an icy rim along the shores; and inside each hull's footprint the water is not drawn at all (the boats ride
// the same waves, see update), so the inside of every boat stays dry
// (2026-12-02, Michal: "make the water more lighter, a different texture, make the sides iced including some parts in the middle, nothing
// big") pdIce: 1 on ice. A flat ice sheet along both shores (its edge 24–30 m out, wavy), and small ice bits (1–3 m) caught on the lane ropes
const ICE_GLSL = `float pdShoreIce(vec2 p) { float e = 26.8 + 2.0 * sin(p.y * 0.045 + sign(p.x) * 1.7) + 1.2 * sin(p.y * 0.13 + p.x * 0.05) + 0.5 * sin(p.y * 0.41 + 2.0); return smoothstep(e - 0.18, e + 0.18, abs(p.x)); }
float pdBit(vec2 p, float per, float sd) { float cz = floor(p.y / per), hz = fract(sin(cz * 91.7 + sd) * 43758.5), ok = step(0.3, fract(hz * 3.7)) * step(-20.0, p.y) * step(p.y, 330.0);
  vec2 c = vec2((floor(fract(hz * 17.3) * 4.0) - 1.5) * 7.0 + (fract(hz * 13.1) - 0.5) * 0.8, (cz + 0.25 + 0.5 * fract(hz * 7.3)) * per), d = (p - c) * vec2(1.0, 0.75);
  float a = atan(d.y, d.x), r = (0.55 + 0.9 * fract(hz * 5.7)) * (1.0 + 0.24 * sin(a * 3.0 + hz * 6.0) + 0.12 * sin(a * 5.0 + hz * 11.0)); return ok * (1.0 - smoothstep(r - 0.08, r + 0.08, length(d))); }
float pdIce(vec2 p) { return max(pdShoreIce(p), max(pdBit(p, 23.0, 0.0), pdBit(p, 31.0, 5.3))); }`;
function waterMat(E, coarse) {
  const { THREE } = E, mat = new THREE.MeshStandardMaterial({ color: 0x2b93d8, roughness: 0.22, metalness: 0.0, envMapIntensity: 0.1 });   /* (2026-12-02: a lighter glacier-blue lake; 2026-12-01 was a deep 0x174a96) */
  mat.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, { uT: S.uT, uB: S.uB, uBW: S.uBW, uP: S.uP });
    sh.vertexShader = 'uniform float uT;\n' + WAVE_GLSL + '\n' + ICE_GLSL + '\n' + sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWq;').replace('#include <begin_vertex>', `#include <begin_vertex>
      vec4 wq = modelMatrix * vec4(position, 1.0); transformed.y += pdWave(wq.xz, uT) * (1.0 - pdShoreIce(wq.xz)); vWq = wq.xyz;`);   /* (the shore ice lies flat; the little bits ride the waves) */
    sh.fragmentShader = 'uniform float uT;\nuniform vec4 uB[5];\nuniform float uBW[120];\nuniform vec4 uP;\nvarying vec3 vWq;\n' + WAVE_GLSL + '\n' + ICE_GLSL + '\n' + sh.fragmentShader
      .replace('void main() {', `void main() {
        ${coarse ? 'if (vWq.x > uP.x && vWq.x < uP.y && vWq.z > uP.z && vWq.z < uP.w) discard;' : ''}
        for (int i = 0; i < 5; i++) { vec2 d = vWq.xz - uB[i].xy; if (d.y > uB[i].z && d.y < uB[i].w) { int k = int(clamp(floor((d.y - uB[i].z) / (uB[i].w - uB[i].z) * 24.0), 0.0, 23.0)); if (abs(d.x) < uBW[i * 24 + k]) discard; } }
        vec3 pdN = vec3(0.0, 1.0, 0.0); float pdI = pdIce(vWq.xz);`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        { vec2 p = vWq.xz; float cs = sin(p.x * 0.55 + 1.8 * sin(p.y * 0.31 + uT * 0.5)) * sin(p.y * 0.47 + 1.8 * sin(p.x * 0.37 - uT * 0.4)), cs2 = sin(p.x * 1.3 - p.y * 0.4 + uT * 0.9) * sin(p.y * 1.1 + p.x * 0.3 - uT * 0.7);
          diffuseColor.rgb *= 0.9 + 0.22 * smoothstep(0.2, 0.95, abs(cs)) + 0.08 * cs2;   /* (soft drifting bands of lighter water: the new texture) */
          float ck = max(smoothstep(0.965, 1.0, abs(sin(dot(p, vec2(0.83, 0.55)) * 0.9 + 1.4 * sin(p.y * 0.23)))), smoothstep(0.97, 1.0, abs(sin(dot(p, vec2(-0.41, 0.91)) * 1.15 + 1.1 * sin(p.x * 0.31)))));
          float dust = smoothstep(0.35, 0.9, sin(p.x * 0.21 + p.y * 0.09) * sin(p.y * 0.17 - p.x * 0.12) + 0.4 * sin(p.x * 1.7 + p.y * 1.3));
          vec3 ice = mix(vec3(0.80, 0.90, 0.98), vec3(0.97, 0.98, 1.0), dust * 0.85); ice = mix(ice, vec3(0.48, 0.66, 0.84), ck * 0.55);   /* (pale blue ice, snow dusted, with cracks) */
          diffuseColor.rgb = mix(diffuseColor.rgb, ice, pdI); }`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n        roughnessFactor = mix(roughnessFactor, 0.42, pdI);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        { float dist = length(cameraPosition - vWq); vec2 g = pdWaveD(vWq.xz, uT), p = vWq.xz; float fade = 1.0 - smoothstep(8.0, 40.0, dist);
          g += fade * 0.16 * (0.05 * cos(dot(p, vec2(2.3, 1.1)) + uT * 2.4 + 1.7 * sin(p.y * 0.21)) * vec2(2.3, 1.1) + 0.035 * cos(dot(p, vec2(-1.3, 3.1)) - uT * 2.9 + 1.3 * sin(p.x * 0.37)) * vec2(-1.3, 3.1) + 0.022 * cos(dot(p, vec2(5.1, -4.3)) + uT * 4.1) * vec2(5.1, -4.3));
          pdN = normalize(vec3(-g.x * (1.0 - pdI * 0.85), 1.0, -g.y * (1.0 - pdI * 0.85))); normal = normalize((viewMatrix * vec4(pdN, 0.0)).xyz); }`)
      .replace('#include <dithering_fragment>', `#include <dithering_fragment>
        { vec3 V = normalize(cameraPosition - vWq); float dist = length(cameraPosition - vWq), fr = pow(1.0 - clamp(dot(V, pdN), 0.0, 1.0), 4.0);
          gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(0.45, 0.78, 0.98), fr * 0.2 * (1.0 - pdI));
          { vec3 Lsun = normalize(vec3(0.0, 0.16, 1.0)); float st = pow(max(dot(reflect(-V, pdN), Lsun), 0.0), 260.0); gl_FragColor.rgb += (1.0 - pdI) * vec3(1.0, 0.62, 0.22) * st * 1.2 * smoothstep(18.0, 110.0, dist) * (1.0 - smoothstep(4.0, 26.0, abs(vWq.x - cameraPosition.x))); }   /* (the sunset's golden path on the water, toward the sun ahead) */
          vec3 Ls = normalize(vec3(-0.55, 0.42, 0.5)); float sp = pow(max(dot(reflect(-V, pdN), Ls), 0.0), 320.0); gl_FragColor.rgb += (1.0 - pdI * 0.7) * vec3(1.0, 0.84, 0.6) * sp * 1.1 * (1.0 - smoothstep(40.0, 170.0, dist));
          float h = pdWave(vWq.xz, uT); gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(0.86, 0.92, 1.0), smoothstep(0.16, 0.23, h) * 0.16 * (1.0 - pdI));
          float rim = pdI * (1.0 - pdI) * 4.0; gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(0.97, 0.99, 1.0), rim * 0.6); }`); };   /* (a bright rim where the ice meets the water) */
  mat.customProgramCacheKey = () => 'pdwater' + (coarse ? 'c' : 'f'); return mat;
}
// (2026-12-01, Michal sent ChatGPT's "upgraded look" picture of the race and its list: water with waves, reflections and wakes, boats,
// snow-covered pines, mountains, spectator stands, a better finish, a warm sunset ... "use tripo ai for a lot of things") THE TRIPO DRESSING of
// the lake (models/tripo): the red FINISH arch over the water, a wooden spectator stand with fans in front of it on the left bank by the finish,
// a lookout watchtower on the right bank, tall red festival banners and short snowy fences along both banks, snowy rocks at the water's
// edge, yellow cone buoys on the outer lane ropes, a hot-chocolate hut and a little pier at the start, and a ring of snowy mountains in
// the sunset light. Everything small is drawn only near the camera.
const TRIPO_PD = ['sb-pine-a', 'pd-arch', 'pd-pavilion', 'pd-watchtower', 'pd-banner', 'pd-fence', 'pd-rocks', 'pd-cone', 'pd-hut', 'pd-dock', 'pd-kid-orange', 'pd-adult-green', 'sb-kid-red', 'sb-kid-blue', 'sb-kid-yellow'];
async function tripoPaddling(E) {
  const T = await tripoLoad(E, TRIPO_PD), { THREE } = E, h = S.shoreH || (() => 0), H = (a, b) => hsh(a, b); tripoReset();
  const at = (x, z, dy = 0) => Math.max(-0.2, h(x, z)) + dy;
  // the finish arch: the Tripo arch over all five lanes (squashed a little, like the picture's) with FINISH on its white board, both sides
  const A = (S.archG || []).find((a) => a.z === L), M = T['pd-arch'];
  if (A && M) { const W = LANE * NB + 8, sc = W / M.size.x, AH = M.size.y * sc, arch = new THREE.Group(), m = new THREE.Mesh(M.geo, M.mat); m.scale.setScalar(sc);   /* (scaled evenly: Tripo's texture as made) */ m.userData.noCast = true; arch.add(m);
    for (const sd of [1, -1]) { const w = wordPlane(E, 'FINISH', W * 0.3, AH * 0.15, { color: '#e8304a' }); w.position.set(0, AH * 0.86, sd * (M.size.z * sc / 2 + 0.04)); if (sd < 0) w.rotation.y = Math.PI; arch.add(w); }
    arch.position.set(0, -0.4, L); E.scene.add(arch); for (const o of [A.kit, A.ag]) if (o) o.visible = false; S.tripoArch = arch; }
  // the stand with its fans (left bank, by the finish) and the watchtower (right bank, just past the line)
  const fin = (o) => o && tripoField(E, o.M, o.items, { cell: 10, ahead: innerWidth > innerHeight ? 150 : 260, back: 30 });   /* (the stand and the tower show from far off, as in the picture) */
  fin({ M: T['pd-pavilion'], items: [[47, at(47, L - 26) - 0.1, L - 26, -Math.PI / 2, 17, 0]] }); fin({ M: T['pd-watchtower'], items: [[-45, at(-45, L + 8) - 0.1, L + 8, Math.PI / 2 + 0.3, 15]] });   /* (+x is the screen's left here: the stand on the left as in the picture, the tower on the right) */
  const fans = [[], [], [], [], []], FN = ['pd-kid-orange', 'pd-adult-green', 'sb-kid-red', 'sb-kid-blue', 'sb-kid-yellow'];
  for (let i = 0, nf = innerWidth > innerHeight ? 4 : 6; i < nf; i++) { const z = L - 35 + i * 3.6 + H(i, 3) * 0.8, x = 40.6 + H(i, 7) * 1.6, k = i % 5; fans[k].push([x, at(x, z) - 0.05, z, -Math.PI / 2 + (H(i, 9) - 0.5) * 0.6, k === 1 ? 1.75 : 1.3]); }
  fans.forEach((L2, k) => L2.length && tripoField(E, T[FN[k]], L2, { cell: 10, ahead: 90, back: 30 }));
  if (S.crowd) { E.scene.remove(S.crowd); S.crowd = null; } if (S.stand) S.stand.visible = false;   /* (the old block grandstand and its box fans make way for the stand) */
  // banners and fences along both banks, rocks at the water's edge, cones on the outer lane ropes
  const ban = [], fen = [], rk = [], cone = [], wide = innerWidth > innerHeight;   /* (a wide screen sees more of the banks: they're drawn a little less far ahead) */
  for (let z = -20; z < L + 40; z += 30) for (const sd of [-1, 1]) { const zb = z + (sd > 0 ? 15 : 0), x = sd * 39.6; if (sd > 0 && zb > L - 45 && zb < L - 5) continue; ban.push([x, at(x, zb) - 0.1, zb, sd < 0 ? Math.PI / 2 : -Math.PI / 2, 6.5]); }
  for (let z = -10; z < L + 30; z += 40) for (const sd of [-1, 1]) { if (sd > 0 && z > L - 70 && z < L + 40) continue; if (sd < 0 && z > L - 40 && z < L - 10) continue; for (const dz of [-1.9, 1.9]) { const zz = z + 20 * (sd > 0 ? 1 : 0) + dz, x = sd * 38.9; fen.push([x, at(x, zz) - 0.05, zz, sd < 0 ? Math.PI / 2 : -Math.PI / 2, 3.8]); } }
  for (let z = 5; z < L + 30; z += 55) for (const sd of [-1, 1]) { const zz = z + (sd > 0 ? 27 : 0), x = sd * (40.5 + H(z, sd) * 1.5); if (sd > 0 && zz > L - 70 && zz < L + 40) continue; rk.push([x, at(x, zz) - 0.35, zz, H(zz, x) * 6.3, 1.6 + H(x, zz) * 0.8]); }
  for (let z = 25; z < L; z += 50) for (const sd of [-1, 1]) cone.push([sd * LANE * NB / 2, -0.2, z, 0, 0.9]);   /* (on the outer lane ropes) */
  tripoField(E, T['pd-banner'], ban, { cell: 30, ahead: wide ? 35 : 70 }); tripoField(E, T['pd-fence'], fen, { by: 'x', cell: 20, ahead: wide ? 18 : 35 }); tripoField(E, T['pd-rocks'], rk, { cell: 20, ahead: wide ? 25 : 35 }); tripoField(E, T['pd-cone'], cone, { cell: 25, ahead: wide ? 30 : 55 });
  // the start: a hot-chocolate hut and two little piers
  tripoField(E, T['pd-hut'], [[45, at(45, 16) - 0.05, 16, -Math.PI / 2, 5.2]], { cell: 10, ahead: 60, back: 25 });
  tripoField(E, T['pd-dock'], [[38.2, -0.35, 4, -Math.PI / 2, 4.2], [-38.2, -0.35, 22, Math.PI / 2, 4.2]], { cell: 10, ahead: 60, back: 25 });
  // the mountains in the sunset light, all round the far shores (the old backdrop goes)
  if (S.mountOld) S.mountOld.visible = false;
  // (Michal: "make all the trees the same") every tree is the Tripo pine. (2026-12-02, Michal: "make the trees the same way as in halfpipe") as on
  // the Snowboard course (tripodress.js lodTrees): the nearest ones in view are the model itself, all the others the pine's lit picture turned to
  // face the camera (no crossed "paper" quads); the shore trees and the forest up the hills all round the lake
  const P = T['sb-pine-a']; if (P && S.shoreTrees) { freeBakes(); const IMP = pineImpostor(E, P); for (const o of [...(S.padTreeIMs || []), ...(S.treeIMs || [])]) if (o.parent) o.parent.remove(o); S.padTreeIMs = []; S.treeIMs = [];
    const items = [...S.shoreTrees.map(([x, y, z, s2], k) => [x, y - 0.2, z, k * 2.1, 7.5 * s2]), ...(S.forestTrees || []).map(([x, y, z, s2], k) => [x, y - 0.2, z, k * 1.7, 7 * s2])];
    S.lodN = +(new URLSearchParams(location.search).get('n3') || (wide ? 6 : 9)); S.lod = lodTrees(E, P, IMP, items, { n3d: S.lodN }); }
}
function makeWater(E) {
  const { THREE } = E; S.uB.value = Array.from({ length: 5 }, () => new THREE.Vector4(0, 0, 0, 0)); S.uP.value = new THREE.Vector4(0, 0, 0, 0);
  const g = new THREE.PlaneGeometry(130, 520, 14, 60); g.rotateX(-Math.PI / 2); g.translate(0, 0, L / 2 + 20);
  const w = new THREE.Mesh(g, waterMat(E, true)); w.receiveShadow = true; E.scene.add(w);
  const fg = new THREE.PlaneGeometry(52, 100, 34, 44); fg.rotateX(-Math.PI / 2); S.wfine = new THREE.Mesh(fg, waterMat(E, false)); S.wfine.receiveShadow = true; S.wfine.frustumCulled = false; E.scene.add(S.wfine); waterFollow();
  const far = new THREE.Mesh(new THREE.PlaneGeometry(2400, 2400), new THREE.MeshStandardMaterial({ color: 0x4a8fbf, roughness: 0.25 })); far.rotation.x = -Math.PI / 2; far.position.set(0, -0.25, L / 2); E.scene.add(far);
}
function waterFollow() { if (!S.wfine) return; const z = Math.round(((S.me ? S.me.z : 0) + 20) / 2.5) * 2.5; S.wfine.position.set(0, 0, z); if (S.uP.value) S.uP.value.set(-25.6, 25.6, z - 49.6, z + 49.6);
  S.boats.forEach((B, i) => { if (i < 5) S.uB.value[i].set(B.g.visible ? B.x : 9999, B.z, B.pz0 ?? 0, B.pz1 ?? 0); }); }   // (a boat off the lake (a class with fewer crews) cuts no hole in the water)

// the shores: green hills either side with a sandy edge, trees (round leafy ones and pines), a grandstand of fans by the finish, tents, flags
function makeShores(E) {
  const { THREE } = E, xs = [36, 39, 43, 50, 60, 74, 92, 120, 160], pos = [], col = [], cSand = new THREE.Color(0xe8d6a0), cGrass = new THREE.Color(0x6cbf5a), cGrass2 = new THREE.Color(0x4e9e48), cRock = new THREE.Color(0x8f97a8);
  // (2026-12-02, Michal: "make the whole map enclosed by mountains so there isnt just void") the lake is closed at both ends (round shores 50 m
  // behind the start and 90 m past the finish) and the ground goes on all round it: the snowy hills by the water as before, then a ring of big
  // snowy mountains, lower behind the start, where the sun sets over a low shore. a = the distance from the lake's middle line (x = 0, ZA..ZB).
  const ZA = -50, ZB = L + 90, sm = (e0, e1, v) => { const t = Math.max(0, Math.min(1, (v - e0) / (e1 - e0))); return t * t * (3 - 2 * t); }, aOf = (x, z) => Math.hypot(x, z - Math.max(ZA, Math.min(ZB, z)));
  const gap = (x, z) => (z < ZA ? Math.exp(-((Math.atan2(Math.abs(x), ZA - z) / 0.5) ** 2)) : 0);   /* (the low shore behind the start: the sun's gap) */
  const h = (x, z) => { const a = aOf(x, z); let y = -0.5 + sm(37, 97, a) * (14 + 8 * Math.sin(z * 0.017 + x * 0.03)) + (a > 40 ? 0.6 * Math.sin(x * 0.3 + z * 0.2) : 0);   /* (along the lake: the old shores exactly) */
    const me = sm(140, 320, a) * (1 - 0.3 * sm(450, 640, a)); if (me > 0) { const n = 0.55 * Math.sin(x * 0.0095 + z * 0.0041 + 0.7) + 0.35 * Math.sin(z * 0.0123 - x * 0.0071 + 2.1) + 0.2 * Math.sin((x + z) * 0.027 + 4.0), r = 1 - Math.abs(Math.sin(x * 0.018 - z * 0.011 + 1.1));
      y += me * (115 + 60 * n + 45 * (r - 0.5) + 8 * Math.sin(x * 0.07 + z * 0.05)); }
    const g = gap(x, z) * sm(37, 70, a); if (g > 0) y = -0.5 + (y + 0.5) * (1 - 0.88 * g) + g * 16 * sm(250, 600, a); return y; };
  // (v96, Michal's standing rules: a snowy Christmas look, smooth not low poly) snowy shores: one smooth grid a side (shared vertices), icy at the
  // water's edge, snow up the hills, a blue-grey tint where it steepens and grey rock showing on the high steep parts
  void pos; void col; void cSand; void cGrass; void cGrass2; void cRock; const xsF = [36, 37.5, 39, 42, 46, 50, 55, 62, 74, 92, 120, 160];
  // the ground: one smooth mesh in rings round the lake (each ring the lake's outline pushed out a metres), from under the water's edge out to 640 m
  { const RA = [33, 36, 37.5, 39, 42, 46, 52, 62, 76, 95, 120, 150, 190, 235, 285, 345, 420, 520, 640], nS = Math.ceil((ZB - ZA) / 8), nC = 28, D = [];
    for (let k = 0; k < nS; k++) D.push([ZA + (ZB - ZA) * k / nS, 1, 0]); for (let k = 0; k < nC; k++) { const t = Math.PI * k / nC; D.push([ZB, Math.cos(t), Math.sin(t)]); }
    for (let k = 0; k < nS; k++) D.push([ZB - (ZB - ZA) * k / nS, -1, 0]); for (let k = 0; k < nC; k++) { const t = Math.PI * (1 + k / nC); D.push([ZA, Math.cos(t), Math.sin(t)]); }
    const P = [], Cc = [], I = [], C = new THREE.Color(), cRk = new THREE.Color(0x8b93a6), cMt = new THREE.Color(0x7f82a6), cFo = new THREE.Color(0x45616c), np = D.length;
    for (const a0 of RA) for (const [bz, nx, nz] of D) { const x = a0 * nx, z = bz + a0 * nz, y = h(x, z), e = Math.hypot(h(x + 1.5, z) - h(x - 1.5, z), h(x, z + 1.5) - h(x, z - 1.5)) / 3, st = Math.min(1, e * 1.6);
      if (a0 < 38) C.setHex(0xcfe0f2); else C.setRGB(0.95 - 0.12 * st, 0.96 - 0.08 * st, 1.0 - 0.02 * st);
      const rk = a0 > 70 && a0 < 150 && st > 0.45 ? Math.min(1, (st - 0.45) * 3) * (0.5 + 0.5 * Math.sin(z * 0.13 + a0)) : 0; if (rk > 0) C.lerp(cRk, rk * 0.8);
      const fo = sm(110, 150, a0) * (1 - sm(215, 275, a0 + 35 * Math.sin(x * 0.02 + z * 0.015))) * (1 - gap(x, z)); if (fo > 0) C.lerp(cFo, fo * (0.6 + 0.2 * Math.sin(x * 0.21 + z * 0.17)));   /* (a snowy forest's dark green low on the mountains) */
      const mr = a0 >= 150 ? sm(0.4, 0.85, e) * sm(0.15, 0.6, 0.55 + 0.45 * Math.sin(x * 0.045 + z * 0.037 + y * 0.12)) * (1 - 0.6 * sm(150, 200, y)) : 0; if (mr > 0) C.lerp(cMt, mr * 0.9);   /* (grey-violet rock on the steep mountain faces, snow on the rest) */
      P.push(x, y, z); Cc.push(C.r, C.g, C.b); }
    for (let i = 0; i < RA.length - 1; i++) for (let j = 0; j < np; j++) { const a2 = i * np + j, b3 = i * np + (j + 1) % np; I.push(a2, b3, a2 + np, b3, b3 + np, a2 + np); }
    const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); gg.setIndex(I); gg.computeVertexNormals(); const Nn = gg.attributes.normal.array, gm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9 }); S.ground = [];
    // in pieces (12 round the lake x near/far), so the ones out of view are not drawn (the finish camera looks back down the whole lake)
    const K = 12; for (const [r0, r1] of [[0, 11], [11, RA.length - 1]]) for (let c = 0; c < K; c++) { const j0 = Math.floor(c * np / K), j1 = Math.floor((c + 1) * np / K), nc = j1 - j0 + 1, pp = [], cc = [], nn = [], ii = [];
      for (let i = r0; i <= r1; i++) for (let jj = j0; jj <= j1; jj++) { const v = i * np + jj % np; pp.push(P[v * 3], P[v * 3 + 1], P[v * 3 + 2]); cc.push(Cc[v * 3], Cc[v * 3 + 1], Cc[v * 3 + 2]); nn.push(Nn[v * 3], Nn[v * 3 + 1], Nn[v * 3 + 2]); }
      for (let i = 0; i < r1 - r0; i++) for (let jj = 0; jj < nc - 1; jj++) { const a2 = i * nc + jj; ii.push(a2, a2 + 1, a2 + nc, a2 + 1, a2 + nc + 1, a2 + nc); }
      const g2 = new THREE.BufferGeometry(); g2.setAttribute('position', new THREE.Float32BufferAttribute(pp, 3)); g2.setAttribute('color', new THREE.Float32BufferAttribute(cc, 3)); g2.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); g2.setIndex(ii); g2.computeBoundingSphere();
      const ground = new THREE.Mesh(g2, gm); ground.receiveShadow = true; ground.userData.noCast = true; E.scene.add(ground); S.ground.push(ground); } }
  // trees: leafy (an icosahedron crown on a trunk) and pines (two cones), instanced, coloured per tree
  const leafy = new THREE.IcosahedronGeometry(2.2, 0), pine = new THREE.ConeGeometry(1.7, 4.6, 6), trunk = new THREE.CylinderGeometry(0.22, 0.3, 2.4, 5);
  const trees = []; for (let i = 0; i < 300; i++) { const sd = i % 2 ? 1 : -1, z = -90 + hsh(i, 1) * (L + 220), x = sd * (44 + hsh(i, 2) * 90); if (sd > 0 && z > L - 70 && z < L + 40 && x < 70) continue; trees.push([x, h(x, z), z, 0.8 + hsh(i, 3) * 0.7, hsh(i, 4) > 0.45]); }
  const mk = (geo2, list, colr, dy, sy) => { const im = new THREE.InstancedMesh(geo2, new THREE.MeshStandardMaterial({ roughness: 0.9 }), list.length), m = new THREE.Matrix4(), C = new THREE.Color();
    list.forEach(([x, y, z, s], k) => { m.compose(new THREE.Vector3(x, y + dy * s, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, k, 0)), new THREE.Vector3(s, s * sy, s)); im.setMatrixAt(k, m); im.setColorAt(k, C.set(colr).multiplyScalar(0.85 + hsh(k, 9) * 0.3)); });
    im.castShadow = false; im.receiveShadow = false; im.userData.noCast = true; E.scene.add(im); (S.treeIMs || (S.treeIMs = [])).push(im); return im; };
  const L1 = trees.filter((t) => t[4]), L2 = trees.filter((t) => !t[4]);
  mk(leafy, L1, 0x3f7a5a, 3.6, 0.9); mk(trunk, trees, 0x6a4a32, 1.1, 1); mk(pine, L2, 0x2c6a4e, 3.3, 1); S.shoreTrees = trees;   /* (until the lanes' snowy trees load: winter greens) */
  // (2026-12-02) the forest up the hills all round the lake (Tripo pines, as on the Snowboard course: see tripoPaddling), clear of the start, the
  // stand, the tower and the sun's gap behind the start
  const forest = []; for (let i = 0; i < 3000 && forest.length < 800; i++) { const x = (hsh(i, 31) * 2 - 1) * 190, z = ZA - 160 + hsh(i, 32) * (ZB - ZA + 340), a = aOf(x, z);
    if (a < 46 || a > 190 || hsh(i, 33) > (a < 110 ? 0.95 : 0.95 * (1 - (a - 110) / 80)) || gap(x, z) > 0.2) continue;
    if ((Math.abs(x) < 64 && z > -40 && z < 40) || (x > 0 && x < 76 && z > L - 75 && z < L + 45) || (x < 0 && x > -62 && z > L - 25 && z < L + 30)) continue;
    forest.push([x, h(x, z), z, 0.8 + hsh(i, 34) * 0.7]); }
  S.forestTrees = forest;
  // the grandstand by the finish (right shore): three steps and a crowd of little fans in the teams' colours, cheering
  const gz0 = L - 60, steps = new THREE.Mesh(merge(THREE, [0, 1, 2, 3].map((k) => [new THREE.BoxGeometry(5, 1 + k * 1.1, 80), k % 2 ? 0xdfe6f2 : 0xc9d2e3, M4(THREE, 41 + k * 4, (1 + k * 1.1) / 2 - 0.3, gz0 + 30)])), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, flatShading: true }));
  steps.receiveShadow = true; E.scene.add(steps); S.stand = steps;
  const fan = merge(THREE, [[new THREE.BoxGeometry(0.5, 0.7, 0.35), 0xffffff, M4(THREE, 0, 0.35, 0)], [new THREE.IcosahedronGeometry(0.24, 0), 0xffffff, M4(THREE, 0, 0.92, 0)]]);
  const fans = []; for (let k = 0; k < 4; k++) for (let z = gz0 - 8; z < gz0 + 68; z += 1.6) if (hsh(k, z) > 0.25) fans.push([41 + k * 4 - 0.6, 0.8 + k * 1.1 - 0.3, z]);
  const cols = [0x7b3fd1, 0xffc23a, 0x2fb7c8, 0xe8304a, 0x2fbf6a, 0xffa21f, 0xff5fa2, 0xffffff];
  const im = new THREE.InstancedMesh(fan, new THREE.MeshStandardMaterial({ roughness: 0.8, flatShading: true }), fans.length), m = new THREE.Matrix4(), C = new THREE.Color();
  fans.forEach(([x, y, z], k) => { m.compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, -Math.PI / 2, 0)), new THREE.Vector3(1, 1, 1)); im.setMatrixAt(k, m); im.setColorAt(k, C.set(cols[k % cols.length])); });
  im.userData.noCast = true; E.scene.add(im); S.crowd = im; S.fans = fans;
  // tents and flags along the shores at the start and the finish
  const tent = merge(THREE, [[new THREE.ConeGeometry(2.4, 2.2, 4), 0xffffff, M4(THREE, 0, 2.9, 0, 0, Math.PI / 4)], [new THREE.BoxGeometry(3.3, 1.8, 3.3), 0xffffff, M4(THREE, 0, 0.9, 0)]]);
  const tents = [[-42, -14, 0xff5fa2], [-42, -4, 0xffc23a], [42, -10, 0x36b5e0], [-42, L - 10, 0x7b3fd1], [-42, L + 2, 0x2fbf6a], [-42, L + 14, 0xff8a1a]];
  for (const [x, z, c] of tents) { const t = new THREE.Mesh(tent, new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, flatShading: true })); t.position.set(x, h(x, z), z); t.castShadow = true; E.scene.add(t); (S.tents || (S.tents = [])).push([t, x, z, c]); }
  S.shoreH = h;
}

// (2026-11-30, Michal: "more detail: ... the lane floats") each lane line is a real rope with a string of little floats on it, between the round
// buoys, all riding the waves; only in the 30 m pieces near the camera (the far ones are too thin to see)
let ROPE = null;
function laneRopes(E, z0) {
  const { THREE } = E; if (!ROPE) { ROPE = { rm: floatMat(new THREE.MeshStandardMaterial({ color: 0xf1ede2, roughness: 0.85, side: THREE.DoubleSide }), true), fm: floatMat(new THREE.MeshStandardMaterial({ roughness: 0.4 })),
    fg: new THREE.CylinderGeometry(0.1, 0.1, 0.36, 7, 1).rotateX(Math.PI / 2) }; }
  const P = [], I = [], zs = []; for (let z = Math.max(-1, z0); z <= Math.min(L + 4, z0 + 30) + 1e-6; z += 1.5) zs.push(z); if (zs.length < 2) return [];
  for (let k = 0; k <= NB; k++) { const x = laneX(k) - LANE / 2, base = P.length / 3;
    for (const z of zs) P.push(x - 0.035, 0.05, z, x + 0.035, 0.05, z, x, 0.085, z, x, 0.015, z);   // (two crossed strips: a rope seen from any angle)
    for (let j = 0; j < zs.length - 1; j++) { const a = base + j * 4, b = a + 4; I.push(a, b, a + 1, a + 1, b, b + 1, a + 2, b + 2, a + 3, a + 3, b + 2, b + 3); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
  const rope = new THREE.Mesh(g, ROPE.rm); rope.userData.noCast = true; rope.frustumCulled = false; E.scene.add(rope);
  const fl = []; for (let k = 0; k <= NB; k++) for (let z = z0 + 1.1; z < z0 + 30 && z <= L + 3; z += 2.25) if (((z - 0.0) % 9 + 9) % 9 > 0.8 && ((z) % 9 + 9) % 9 < 8.2) fl.push([laneX(k) - LANE / 2, z, k]);
  const im = new THREE.InstancedMesh(ROPE.fg, ROPE.fm, Math.max(1, fl.length)), m = new THREE.Matrix4(), C = new THREE.Color(); im.count = fl.length;
  fl.forEach(([x, z], i) => { m.makeTranslation(x, 0.06, z); im.setMatrixAt(i, m); im.setColorAt(i, C.set([0xff4d4d, 0xffffff, 0x2f9bd6, 0xffffff][Math.round(z / 2.25) % 4])); });
  im.computeBoundingSphere(); im.userData.noCast = true; E.scene.add(im); return [rope, im];
}
// (2026-11-30) more detail on the shores: snowy boulders along the water's edge (smooth, a few dozen triangles, near the camera only), frozen reed
// clumps (crossed quads), and ice floes drifting outside the lanes (riding the waves)
function reedTex(THREE) { const c = document.createElement('canvas'); c.width = 128; c.height = 128; const g = c.getContext('2d');
  for (let i = 0; i < 26; i++) { const x = 10 + hsh(i, 1) * 108, h = 50 + hsh(i, 2) * 70, lean = (hsh(i, 3) - 0.5) * 26; g.strokeStyle = ['#c9a66b', '#b8925a', '#d9bc85', '#a88550'][i % 4]; g.lineWidth = 2 + hsh(i, 4) * 2; g.beginPath(); g.moveTo(x, 128); g.quadraticCurveTo(x + lean * 0.3, 128 - h * 0.6, x + lean, 128 - h); g.stroke();
    if (i % 3 === 0) { g.fillStyle = '#8a6438'; g.beginPath(); g.ellipse(x + lean, 128 - h + 6, 3, 9, 0, 0, 7); g.fill(); } g.fillStyle = '#f6f9ff'; g.beginPath(); g.arc(x + lean, 128 - h, 2.4, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function makeShoreDetail(E) {
  const { THREE } = E, h = S.shoreH, m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), sc = new THREE.Vector3(), C = new THREE.Color(); if (!h) return;
  // boulders: one smooth lumpy rock shape, snow on its top (vertex colours), in 60 m pieces shown only near the camera
  const rg = new THREE.SphereGeometry(1, 9, 6), ra = rg.attributes.position, col = []; for (let i = 0; i < ra.count; i++) { const x = ra.getX(i), y = ra.getY(i), z = ra.getZ(i), n = 1 + 0.18 * Math.sin(x * 3.1 + z * 2.3) + 0.12 * Math.sin(y * 4.7 + x * 1.7); ra.setXYZ(i, x * n, y * n * 0.72, z * n); const snow = y > 0.25 ? 1 : y > 0.05 ? (y - 0.05) / 0.2 : 0; C.setHex(0x7d8798).lerp(new THREE.Color(0xf4f8ff), snow); col.push(C.r, C.g, C.b); }
  rg.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); rg.computeVertexNormals(); const rm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85 }); S.rockChunks = [];
  for (let z0 = -60; z0 < L + 80; z0 += 60) { const list = []; for (let k = 0; k < 14; k++) { const sd = k % 2 ? 1 : -1, z = z0 + hsh(z0, k) * 60, x = sd * (41.5 + hsh(k, z0) * 5); if (sd > 0 && z > L - 70 && z < L + 40) continue; list.push([x, z, 0.5 + hsh(z, k) * 1.1]); }
    const im = new THREE.InstancedMesh(rg, rm, list.length); list.forEach(([x, z, s2], i) => { q.setFromEuler(e.set(0, hsh(x, z) * 6.3, 0)); im.setMatrixAt(i, m.compose(p.set(x, Math.max(-0.2, h(x, z)) - 0.15 * s2, z), q, sc.set(s2 * 1.3, s2, s2))); });
    im.computeBoundingSphere(); im.receiveShadow = true; im.userData.noCast = true; E.scene.add(im); S.rockChunks.push({ z: z0 + 30, o: im }); }
  // frozen reeds along both edges
  const qg = new THREE.PlaneGeometry(1.4, 1.4), q2 = qg.clone().rotateY(Math.PI / 2), geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute([...qg.attributes.position.array, ...q2.attributes.position.array], 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute([...qg.attributes.uv.array, ...q2.attributes.uv.array], 2)); geo.setIndex([0, 2, 1, 2, 3, 1, 4, 6, 5, 6, 7, 5]); geo.translate(0, 0.7, 0); geo.computeVertexNormals();
  const reeds = []; for (let i = 0; i < 260; i++) { const sd = i % 2 ? 1 : -1, z = -40 + hsh(i, 11) * (L + 80), x = sd * (40.5 + hsh(i, 12) * 4); if (sd > 0 && z > L - 70 && z < L + 40) continue; reeds.push([x, z, 0.7 + hsh(i, 13) * 0.6]); }
  const ri = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ map: reedTex(THREE), alphaTest: 0.5, side: THREE.DoubleSide }), reeds.length); reeds.forEach(([x, z, s2], i) => ri.setMatrixAt(i, m.compose(p.set(x, Math.max(-0.1, h(x, z)) - 0.05, z), q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), i * 1.3), sc.set(s2, s2, s2))));
  ri.computeBoundingSphere(); ri.userData.noCast = true; E.scene.add(ri);
  // ice floes: flat white plates drifting outside the lanes
  const fg = new THREE.CircleGeometry(1, 9).rotateX(-Math.PI / 2), fa = fg.attributes.position; for (let i = 1; i < fa.count; i++) { const k = 0.75 + 0.35 * hsh(i, 5); fa.setX(i, fa.getX(i) * k); fa.setZ(i, fa.getZ(i) * k); }
  const floes = []; for (let i = 0; i < 90; i++) { const sd = i % 2 ? 1 : -1; floes.push([sd * (19.5 + hsh(i, 21) * 4.5), -20 + hsh(i, 22) * (L + 60), 0.4 + hsh(i, 23) * 0.9]); }
  const fi = new THREE.InstancedMesh(fg, floatMat(new THREE.MeshStandardMaterial({ color: 0xeaf3fb, roughness: 0.55 })), floes.length); floes.forEach(([x, z, s2], i) => fi.setMatrixAt(i, m.compose(p.set(x, 0.04, z), q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), i), sc.set(s2 * 1.3, 1, s2))));
  fi.computeBoundingSphere(); fi.receiveShadow = true; fi.userData.noCast = true; E.scene.add(fi);
}

// the lanes: lines of floating buoys between the lanes (a bigger yellow one every 50 m), the start pontoon, the start and finish arches
function makeLanes(E) {
  const { THREE } = E, list = [];
  for (let k = 0; k <= NB; k++) { const x = laneX(k) - LANE / 2; for (let z = 0; z <= L + 4; z += 9) list.push([x, z, z % 54 === 0 ? 1 : 0, k]); }
  // (v96) round regatta buoys on the lane lines, in 30 m chunks: smooth spheres near the camera, tiny 8-triangle ones far down the course (buoyLod)
  const geo = new THREE.IcosahedronGeometry(0.28, 0), gN = new THREE.SphereGeometry(0.28, 10, 6), gF = new THREE.SphereGeometry(0.28, 4, 2), bm = floatMat(new THREE.MeshStandardMaterial({ roughness: 0.35 })), C = new THREE.Color(), m = new THREE.Matrix4(); S.bChunks = [];
  for (let z0 = -10; z0 <= L + 10; z0 += 30) { const sub = list.map((it, i) => [it, i]).filter(([it]) => it[1] >= z0 && it[1] < z0 + 30); if (!sub.length) continue; const ims = [gN, gF].map((gg) => { const im = new THREE.InstancedMesh(gg, bm, sub.length);
      sub.forEach(([[x, z, big], i], k) => { const s = big ? 1.9 : 1; m.compose(new THREE.Vector3(x, 0.08, z), new THREE.Quaternion(), new THREE.Vector3(s, s * 0.9, s)); im.setMatrixAt(k, m); im.setColorAt(k, C.set(big ? 0xffd23f : (i % 2 ? 0xff4d4d : 0xffffff))); }); im.computeBoundingSphere(); im.userData.noCast = true; E.scene.add(im); return im; });
    S.bChunks.push({ z: z0 + 15, near: ims[0], far: ims[1], ex: laneRopes(E, z0) }); ims[1].visible = false; }
  S.buoys = { im: S.bChunks.length ? S.bChunks[0].near : null, list };
  // the start pontoon: a long wooden walkway across the lanes behind the boats, lane numbers on posts
  const wood = new THREE.MeshStandardMaterial({ color: 0xa8774a, roughness: 0.9, flatShading: true });
  const pont = new THREE.Mesh(new THREE.BoxGeometry(LANE * NB + 6, 0.35, 2.2), wood); pont.position.set(0, 0.18, -8.2); pont.receiveShadow = true; pont.castShadow = true; E.scene.add(pont); S.pont = [pont];
  for (let i = 0; i < NB; i++) { const b = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.2), E.bannerMaterial(String(i + 1), '#16205a')); b.position.set(laneX(i), 1.2, -7.2); E.scene.add(b); const p = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.1, 0.12), wood); p.position.set(laneX(i), 0.6, -7.25); E.scene.add(p); S.pont.push(b, p); }
  const arch = (z, text, color, h) => { const post = new THREE.MeshStandardMaterial({ color: 0x2a2f5c, roughness: 0.6 }), hw = LANE * NB / 2 + 1.5, ag = new THREE.Group(); E.scene.add(ag); (S.archG || (S.archG = [])).push({ ag, z, text, color });
    for (const sd of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.6, h + 2, 0.6), post); p.position.set(sd * hw, (h + 2) / 2 - 1, z); p.castShadow = true; ag.add(p); const fl = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.2, 1.2), new THREE.MeshStandardMaterial({ color: 0x2a2f5c, roughness: 0.6 })); fl.position.set(sd * hw, -0.4, z); ag.add(fl); }
    const mt = E.bannerMaterial(text, color), b = new THREE.Mesh(new THREE.PlaneGeometry(hw * 2, 3.4), mt); b.position.set(0, h + 0.4, z); b.rotation.y = Math.PI; ag.add(b);
    const b2 = new THREE.Mesh(b.geometry, mt); b2.position.set(0, h + 0.4, z + 0.02); ag.add(b2); return b; };   // (readable from both sides: the finish camera looks back through it)
  arch(-14, 'DRAGON BOAT RACE', '#7b3fd1', 6.2); S.finArch = arch(L, 'FINISH', '#e8304a', 6.4);
  // the finish line itself: a row of red buoys across the lanes
  const fl = new THREE.InstancedMesh(new THREE.SphereGeometry(0.28, 8, 5), floatMat(new THREE.MeshStandardMaterial({ color: 0xff2d55, roughness: 0.35 })), 24); for (let i = 0; i < 24; i++) { m.compose(new THREE.Vector3(-LANE * NB / 2 + i * LANE * NB / 23, 0.08, L), new THREE.Quaternion(), new THREE.Vector3(1.3, 1.3, 1.3)); fl.setMatrixAt(i, m); } fl.userData.noCast = true; fl.castShadow = false; E.scene.add(fl);
}

export default {
  id: 'paddling', blurb: 'Paddle in time with the drum: the steadier your crew, the faster your dragon boat!',
  // (v96) Christmas on the lake: string lights over both race arches and between the tents, decorated trees and snowmen by the start and the finish
  xmas(E, X) {
    if (!X.ok) return; const { THREE } = E, V3 = (x, y, z) => new THREE.Vector3(x, y, z), hgt = (x, z) => (S.shoreH ? S.shoreH(x, z) : 0);
    for (const z of [-14, L]) { const posts = []; for (let x = -19; x <= 19.01; x += 4.75) posts.push(V3(x, 9.9, z - 1.3)); X.lights(posts, { sag: 0.35, per: 5, size: 0.16, glow: 1.2 }); }
    const T = (S.tents || []).map(([t, x, z]) => [x, z]); for (const sd of [-1, 1]) { const row = T.filter(([x]) => Math.sign(x) === sd).sort((a2, b2) => a2[1] - b2[1]);
      for (let i = 0; i < row.length - 1; i++) { const [x1, z1] = row[i], [x2, z2] = row[i + 1]; if (Math.abs(z2 - z1) > 20) continue; X.lights([V3(x1, hgt(x1, z1) + 3.1, z1), V3(x2, hgt(x2, z2) + 3.1, z2)], { sag: 0.5, per: 6, size: 0.15, glow: 1.1 }); } }
    [[-41, -20, 'XmasTree_Big', 1.4], [41, -18, 'XmasTree_Small', 1.8], [-40, L + 22, 'XmasTree_Big', 1.3], [40, L - 30, 'XmasTree_Small', 1.8], [-38.5, -8, 'Snowman', 1], [38.5, L + 6, 'Snowman', 1]].forEach(([x, z, n, sc], i) => { const o = X.put(n, V3(x, hgt(x, z), z), i, sc); if (o) o.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.userData.noCast = true; } }); });   /* (2026-11-30: no shadows from the decorations: their triangles go to the lake's detail) */
  },
  light: { sky: 'sunset-lake', skyYaw: 0.375, skyBase: -0.005, skySpan: 0.75, skyTint: 0.5, sunDir: [-0.45, 0.32, 0.6], sun: 0xffbe7a, sunI: 2.7, hemiSky: 0xb0b8ff, hemiGround: 0xc8a0a8, hemi: 0.88, rim: 0xff9a5e, rimI: 1.15, exposure: 1.0, fog: [240, 900], fogColor: 0xf2c3a6,   /* (2026-12-02: the golden hour) */   /* (2026-12-01: the sunset: the sun low straight ahead over the finish) */ env: 0.5, flakes: 220, flakeA: 0.5 },   /* (v96: a snowy Christmas lake at golden dusk, light snowfall) */
  bestShown: (s) => `${s.toFixed(1)} s`,
  async build(E, prog) {
    skinInstall(E, RIVER, RIVER_CSS);
    const { THREE } = E; S.hulls = {}; S.crews = {}; THREE_V = THREE.Vector3;
    S.vmat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.65, flatShading: true });
    const wc = document.createElement('canvas'); wc.width = 64; wc.height = 128; const w = wc.getContext('2d'), gr = w.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, 'rgba(255,255,255,.85)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); w.fillStyle = gr; w.beginPath(); w.moveTo(26, 0); w.lineTo(38, 0); w.lineTo(64, 128); w.lineTo(0, 128); w.closePath(); w.fill();
    const wt = new THREE.CanvasTexture(wc); S.wakeMat = new THREE.MeshBasicMaterial({ map: wt, transparent: true, depthWrite: false, opacity: 0.55 }); S.wakeGeo = new THREE.PlaneGeometry(1.8, 5, 2, 10); S.wakeGeo.translate(0, -2.5, 0);
    S.wakeMat.onBeforeCompile = (sh) => { sh.uniforms.uT = S.uT; sh.vertexShader = 'uniform float uT;\n' + WAVE_GLSL + '\n' + sh.vertexShader.replace('#include <project_vertex>', `vec4 wpos = modelMatrix * vec4(transformed, 1.0); wpos.y = pdWave(wpos.xz, uT) + 0.035; vec4 mvPosition = viewMatrix * wpos; gl_Position = projectionMatrix * mvPosition;`); };   /* (2026-11-30: the wake lies on the waves, never a flat slab poking out of a trough) */
    S.wakeMat.customProgramCacheKey = () => 'pdwake';
    makeWater(E); prog(25, 'Filling the lake…'); makeShores(E); makeLanes(E); makeShoreDetail(E); prog(45, 'Painting the dragons…');
    S.mountOld = await E.addMountains(-240, 0x9db7d6);
    // the boats: Foxino's purple boat in the middle lane; in a party the friend's orange boat beside it; the rival crews in the other lanes
    const party = /[?&]party=1/.test(location.search), rivals = ['rob', 'bear', 'hare', 'owl'], order = CL.on ? CTEAMS : party ? ['bear', 'friend', 'fox', 'rob', 'hare'] : ['bear', 'rob', 'fox', 'hare', 'owl'];
    S.boats = order.map((team, i) => makeBoat(E, team, i)); S.boats.forEach(hullProfCode); S.me = CL.on ? S.boats[0] : S.boats[2];   // (class: four crews' boats, every one fully crewed) S.friendB = party ? S.boats[1] : null; void rivals;
    prog(60, 'Waxing the paddles…');
    // Foxino himself paddles at the front left of his boat (the code crew member there steps out); his paddle follows his hands
    S.a = await E.makeActor({ kit: { shirt: '#ff8a1a', trim: '#7b3fd1', shorts: '#4a2a8c', socks: '#4a2a8c', boots: '#ffc23a' }, gear: 'none' });
    S.a.g.traverse((o) => { if (o.isMesh && o.parent && o.parent.isBone) o.visible = false; });   // (no winter goggles or scarf on a summer lake)
    if (CL.on) S.a.g.visible = false; else { S.me.pad[0].g.visible = false; S.me.g.add(S.a.g); S.a.g.position.set(-0.3, 0.36, ROWS[0]); }   // (class: the student is one of the crew, no Foxino on board)
    S.paddle = new THREE.Group(); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1, 6), new THREE.MeshStandardMaterial({ color: 0xd8b47a, roughness: 0.7 })); sh.position.y = -0.5; const bl = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.46, 0.22), new THREE.MeshStandardMaterial({ color: 0xffc23a, roughness: 0.6 })); bl.position.y = -1.0; S.paddle.add(sh, bl); S.paddle.userData.sh = sh; S.paddle.userData.bl = bl; sh.castShadow = bl.castShadow = true; E.scene.add(S.paddle); if (CL.on) S.paddle.visible = false;
    E.groundAt = () => 0.6; E.drawDist = 400;
    this.reset(E);
    // (2026-11-30, Michal: "Load the boat BEFORE the race starts ... so nothing pops in") the lanes' boats, crews and lake kit, and the river UI
    // pictures, all loaded here, behind the loading screen
    prog(75, 'Launching the boats…'); try { padDress(E, await padKit(E)); } catch (e) { console.warn('paddling kit', e); }
    prog(85, 'Raising the flags…'); try { await tripoPaddling(E); } catch (e) { console.warn('tripo lake', e); }   // (2026-12-01: the Tripo stand, tower, arch, banners, fences, rocks, cones, hut, piers and mountains)
    prog(92, 'Tying the lane ropes…'); try { await uiReady(['panel', 'tab', 'score', ...Object.values(RIVER.words)], RIVER); } catch (e) {}
    if (CLS && CL.team != null) clsTeam(CL.team, CL.n, CL.all || []);   // (the crew came before the lake was built)
  },
  reset(E) { if (S.pod) { S.pod.dispose(); S.pod = null; } S.order = null; S.pc = C0; S.streak = 0; S.inR = 0; S.rock = 0; S.time = 0; S.clock = 0; S.done = 0; S.place = 0; S.phase = 'menu'; S.shot = 'start'; S.shotT = 0; S.boats.forEach((B) => Object.assign(B, { z: 0, v: 0, c: 0.6, fin: false, finT: 0, place: 0 })); E.snapCam(); },
  menu() { S.phase = 'menu'; },
  // (2026-12-07) the teacher's whiteboard (?cast=1): pdcast.js makes the crews, runs the race and shows all the boats
  async cast(E) { const m = await import('./pdcast.js?v=1'); S.castM = m.default; await S.castM.start(E, { THREE: E.THREE, S, CL, CTEAMS, CNAME, TEAMS, TEAMK, L, C0, KICK, MARKS, QN, mod: this, paddlingPodium, padKit }); },
  // P1's placeholder rule: every crew keeps a steady consistency with a slow drift (P2 sets Foxino's from the answers, and the rival AI)
  consistency(B, E) { if (CAST) return S.castM ? S.castM.c(B) : C0; if (B === S.me) return S.pc; if (B === S.friendB) return E.friend && E.friend.c != null ? E.friend.c : C0; return (RIV[B.team] || (() => 0.6))(Math.min(1, B.z / L)); },
  async run(E) {
    this.reset(E); S.phase = 'start'; S.shot = 'start';
    if (CLS) { clsPost({ cls: 'ready' }); await E.until(() => CL.go); const t0 = performance.now(); await E.until(() => CL.team != null || performance.now() - t0 > 4000); if (CL.team == null) clsTeam(0, CL.n, []);
      E.snapCam(); await showHowTo({ title: CNAME[S.me.team] || 'YOUR CREW', sub: CL.names.length ? CL.names.join(' · ') : 'HOW TO PADDLE' }); }   // (the board shows the same card for the same HOW_T s)
    const cd = CLS ? CD_T : 0.8; for (const n of ['3', '2', '1']) { E.banner(n, '', cd * 1000 - 100); await E.wait(cd); }
    E.banner('GO!', CLS ? 'PADDLE TOGETHER!' : 'TAP THE RIGHT WORD WHEN THE BAR IS GREEN!', 1100); S.phase = 'race'; S.shot = 'chase'; S.shotT = 0; fxRoot();
    const seed = this.partySeed();
    S.nAsk = 0;
    for (let i = 0; CLS ? !S.me.fin : i < QN; i++) {
      if (CLS) { if (i) await E.wait(0.7); if (S.me.fin) break; }   // (class: the strokes come back to back until the boat is home)
      else await E.until(() => S.me.z >= MARKS[i]);
      // (2-player: both phones get the same question: the question picker's dice are seeded by the party for this one call)
      const R = Math.random; if (seed != null) { let a = (seed + i * 7919) >>> 0; Math.random = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
      S.asking = true; let pr; try { pr = askRhythm(E, { who: CLS ? `${CNAME[S.me.team] || "YOUR CREW"} · STROKE ${i + 1}` : `STROKE ${i + 1} OF ${QN}`, num: '', size: 0.9, slow: 0.5, onQ: (q) => this.botAnswer(q, i % QN), anchors: (out) => { for (let k = 0; k < 3; k++) out[k].set(S.me.x + (k - 1) * 2.2, 2.6, S.me.z + 9); } }, T_ANS); } finally { Math.random = R; }
      const r = await pr; S.asking = false; S.nAsk++; this.rhythm(E, r);
    }
    await E.until(() => S.me.fin); S.phase = 'done'; S.shot = 'finish'; S.shotT = 0; E.snapCam();
    const order = this.order(), pl = order.indexOf(S.me) + 1, sfx = ['ST', 'ND', 'RD', 'TH', 'TH'][pl - 1], nb = CL.on ? CL.n : NB;
    E.banner(`${pl}${sfx}!`, `${E.fmtTime(S.me.finT)} s`, 2000); E.cine(true); if (pl === 1) { E.shake(0.3); try { E.sfx.cheer && E.sfx.cheer(); } catch (e) {} }
    await E.wait(2.6); E.cine(false);
    S.order = order; if (/[?&]podium=0/.test(location.search)) await this.results(E, order);   // (2026-12-02: the 3D podium (this.podium, from E.finish) replaces the results card; ?podium=0 = the card)
    const total = Math.round(S.me.finT * 10) / 10;
    E.finish({ score: total, shown: total.toFixed(1), unit: 'seconds', better: 'low', line: `${pl}${sfx.toLowerCase()} of ${nb} boats · ${S.inR} of ${CLS ? S.nAsk : QN} in rhythm` });
  },
  // an answer → the crew's consistency + the feedback: in the green = the crew locks into the drum; too fast / too late = no rhythm; wrong = out of time
  rhythm(E, r) {
    const z = r.ok ? r.zone : r.timeout ? 'timeout' : 'wrong', dc = GAIN[z] ?? 0; S.pc = Math.max(0.1, Math.min(1, S.pc + dc)); const B = S.me, at = new E.THREE.Vector3(B.x, 1.2, B.z + 4); if (CLS) clsPost({ cls: 'up', m: { t: 'c', c: +S.pc.toFixed(3), z } }); else B.v = Math.max(0.6, B.v + (KICK[z] ?? 0));   // (class: the board pushes the crew's boat by a share of the kick)
    if (z === 'green') { S.streak++; S.inR++; trickCard('IN RHYTHM!', S.streak, 'good'); E.flash('rgba(120,255,170,.28)'); E.spray.emit(at, 18, 0, 2.6, 0, 1.6, 0.1); this.drum(1.3, 0); }
    else { S.streak = 0;
      if (z === 'yelE') trickCard('TOO FAST!', 0, 'meh', 'aim for the green');
      else if (z === 'yelL') trickCard('TOO LATE!', 0, 'meh', 'aim for the green');
      else if (z === 'redE' || z === 'redL') { trickCard(z === 'redE' ? 'WAY TOO FAST!' : 'WAY TOO LATE!', 0, 'oops', 'the boat slows down'); E.flash('rgba(255,80,100,.3)'); S.rock = 0.5; }
      else { trickCard(z === 'timeout' ? 'TOO SLOW!' : 'OUT OF TIME!', 0, 'oops'); E.flash('rgba(255,80,100,.35)'); E.shake(0.3); S.rock = z === 'timeout' ? 0.6 : 1;
        for (const sd of [-1, 1]) for (let k = 0; k < 4; k++) E.spray.emit(new E.THREE.Vector3(B.x + sd * 1.1, 0.3, B.z + 3 - k * 1.8), 24, sd * 2.2, 3.4, 0, 2.2, 0.17);   /* (a big messy splash: paddles hitting the water out of time) */ try { E.sfx.thud && E.sfx.thud(); } catch (e) {} } }
    E.send({ p: Math.min(1, B.z / L), v: E.fmtTime(S.time), c: S.pc });
  },
  // the finishing order: boats home by their time, the rest by when they will get there (so the board shows at once, the same on both phones)
  order() { const eta = (B) => (B.fin ? B.finT : S.clock + (L - B.z) / Math.max(1, B.v)); S.boats.forEach((B) => (B.eta = eta(B))); return S.boats.slice(0, CL.on ? CL.n : S.boats.length).sort((a, b) => a.eta - b.eta); },
  async results(E, order) {
    const stars = S.inR >= 8 ? 3 : S.inR >= 5 ? 2 : S.inR >= 2 ? 1 : 0, name = (B) => B === S.me ? 'TEAM FOXINO (you)' : B === S.friendB ? `${(E.friend && E.friend.name) || 'FRIEND'}'s team` : B.T.name;
    const el = document.createElement('div'); el.className = 'pdRes';
    el.innerHTML = `<div class="card"><h3>RACE RESULTS</h3><ol>${order.map((B, i) => `<li class="${B === S.me ? 'me' : ''}"><b>${i + 1}${['st', 'nd', 'rd', 'th', 'th'][i]}</b><i style="background:#${B.T.hull.toString(16).padStart(6, '0')}"></i><span>${name(B)}</span><em>${B.eta.toFixed(1)} s</em></li>`).join('')}</ol>
      <div class="st"><big>${'★'.repeat(stars)}${'☆'.repeat(3 - stars)}</big>In rhythm: <b>${S.inR}</b> of ${QN} strokes</div></div>`;
    { const h3 = el.querySelector('h3'); if (h3 && document.body.classList.contains('rvui')) setSnowText(h3, 'RACE RESULTS', Math.round(Math.min(40, innerWidth * 0.085, innerHeight * 0.075)), PAL.salmon); }
    document.body.appendChild(el); await E.wait(4.2); el.remove();
  },
  // (2026-12-02, Prompt Queue podium card) the end of the race on a pontoon past the finish line (podium-paddling.js): the engine calls this
  // from E.finish; you and a friend stand as Foxino, the rival teams as their own crew animals, in finishing order with their times
  async podium(E) {
    if (CL.on) return;   // (class: the whiteboard has the podium, the phone the class's results)
    const order = S.order || this.order(), kit = await padKit(E).catch(() => ({})), stars = S.inR >= 8 ? 3 : S.inR >= 5 ? 2 : S.inR >= 2 ? 1 : 0, fname = String((E.friend && E.friend.name) || 'FRIEND').slice(0, 14);
    const rows = order.map((B) => { const me = B === S.me, fr = B === S.friendB; return { actor: me ? S.a : null, tint: fr, crew: TEAMK[B.team], h: B.team === 'rob' ? 1.32 : 1.22, me,
      name: me ? 'YOU' : fr ? fname : B.T.name, board: me ? 'FOXINO' : fr ? fname.toUpperCase() : B.T.name, line: `${(B.fin ? B.finT : B.eta).toFixed(1)} s${me ? ' · ' + '★'.repeat(stars) + '☆'.repeat(3 - stars) : ''}` }; });
    const moor = []; for (const B of order) { const n = 'Boat_' + TEAMK[B.team]; if (!moor.includes(n)) moor.push(n); if (moor.length === 2) break; }
    const cam = E.camera, look = new E.THREE.Vector3(); cam.getWorldDirection(look); look.multiplyScalar(14).add(cam.position);
    const hud = document.getElementById('hud'); if (hud) hud.classList.add('hidden');
    S.pod = await paddlingPodium(E, { rows, z0: L + 60, kit, moor, from: { pos: cam.position.clone(), look, fov: cam.fov } });
    await holdPodium(E, S.pod);
  },
  partySeed() { const q = new URLSearchParams(location.search); if (!/^(host|join)$/.test(q.get('mp') || '')) return null; const k = `${q.get('mps') || ''}|${q.get('mpr') || 0}|${q.get('mpi') || 0}`; let h = 2166136261; for (const ch of k) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; },
  // (tests) ?pbot=good|mixed|bad answers by itself at a chosen moment on the bar
  botAnswer(q, i) { const m = /[?&]pbot=(\w+)/.exec(location.search); if (!m || !window.MPBOT) return;
    const P = { good: 'GGGGGGGGGG', mixed: 'GEGWGLRGQE', bad: 'WTRWWQTWRW', fast: 'RRRRRRRRRR' }[m[1]] || 'GGGGGGGGGG', z = P[i % P.length];
    if (z === 'T') return; const ms = { G: 2900, E: 1500, L: 4500, R: 500, Q: 5500, W: 2500 }[z] || 2900;   /* (G green, E/L yellow early/late, R/Q red early/late, W wrong, T timeout) */
    setTimeout(() => { const cq = window.MPBOT.q(); if (cq) window.MPBOT.answer(z === 'W' ? (cq.correct + 1) % cq.n : cq.correct); }, ms); },
  // the drum: Foxino's drummer beats each stroke; tight and steady when the crew is in rhythm, late, uneven and softer when it is not
  drum(vol = 1, late = 0) {
    if (isMuted()) return; try { const A = S.ac || (S.ac = new (window.AudioContext || window.webkitAudioContext)()); if (A.state === 'suspended') { A.resume(); return; }
      const t = A.currentTime + late, o = A.createOscillator(), g = A.createGain(); o.type = 'sine'; o.frequency.setValueAtTime(118, t); o.frequency.exponentialRampToValueAtTime(52, t + 0.2);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.32 * vol, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.28); o.connect(g).connect(A.destination); o.start(t); o.stop(t + 0.3); } catch (e) {} },
  update(E, dt, rdt) {
    if (CAST && S.castM) S.castM.tick(E, dt, rdt);
    if (S.pod) S.pod.update(rdt);   // (2026-12-02: the podium's players, confetti, spray and name tags)
    // (2026-12-02) the frame stays under 100k triangles: in a heavy view the nearest pines become their pictures too (none in the finish shot,
    // which sees the whole lake), and come back one by one once there is room again
    if (S.lod && S.lodN) { const t = E.tris || 0; S.lodT = (S.lodT || 0) + rdt; if (S.phase === 'done' || t > 92000) { if (S.lod.n3d) { S.lod.n3d = S.phase === 'done' ? 0 : Math.max(0, S.lod.n3d - 2); S.lodT = 0; } }
      else if (t < 85000 && S.lod.n3d < S.lodN && S.lodT > 0.6) { S.lod.n3d++; S.lodT = 0; } }
    const t = E.T; S.uT.value = t; if (!S.boats.length) return; signPlace(E); tripoTick(E); S.rock = Math.max(0, S.rock - rdt * 0.8);
    if (!S.unlockA) { S.unlockA = true; addEventListener('pointerdown', () => { try { if (S.ac && S.ac.state === 'suspended') S.ac.resume(); } catch (e) {} }); }
    if (S.phase === 'race') S.time += dt; if (S.phase === 'race' || S.phase === 'done') S.clock += dt;   // (the race clock runs on until every boat is home)
    for (const B of S.boats) {
      if (CL.on && !B.g.visible) continue;   // (class: a crew the class doesn't have)
      const friendDriven = B === S.friendB && E.friend && E.friend.p != null;
      if (CLS && CL.b) clsBoat(E, B, rdt);
      else if (S.phase === 'race' || (S.phase === 'done' && !B.fin) || B.fin) {
        if (!B.fin && S.phase !== 'menu' && S.phase !== 'start') B.c = this.consistency(B, E);
        const tv = B.fin ? 1.2 : S.phase === 'race' || S.phase === 'done' ? 2.6 + 3.8 * B.c : 0;
        B.v = E.damp(B.v, tv, B.fin ? 0.6 : 1.1, dt);
        if (friendDriven) { const zf = E.friend.p * L; B.z = E.damp(B.z, zf, 4, dt); B.v = Math.max(0, (zf - B.z) * 0 + (E.friend.done ? 1.2 : 4.6)); }
        else B.z += B.v * (1 + 0.1 * Math.sin(B.ph * Math.PI * 2)) * dt;
        if (!B.fin && B.z >= L) { B.fin = true; B.finT = S.clock; B.place = ++S.done; }
      } else { B.v = 0; }
      // the strokes: the crew's rhythm comes from its consistency: faster strokes, and the lower it is the more out of time the paddlers are
      const rate = S.phase === 'menu' || S.phase === 'start' ? 0.18 : B.fin ? 0.25 : 0.55 + 0.9 * B.c, ph0 = B.ph; B.ph += rate * dt; if (window.__pdPh != null) B.ph = window.__pdPh;   /* (test hook: a fixed stroke phase, for frame-by-frame stroke sheets) */
      // (2026-11-30) the boat rides the same waves as the water: its height from four points under it, its pitch and roll from their slopes (so the
      // water never climbs over the sides; inside, it is cut away anyway)
      const sync = 1 - B.c, hb = wave(B.x, B.z + 4, t), hs = wave(B.x, B.z - 4, t), hl = wave(B.x - 0.6, B.z, t), hr = wave(B.x + 0.6, B.z, t);
      const pitch = Math.atan2(hb - hs, 8) + 0.012 * Math.sin(B.ph * Math.PI * 2), roll = 0.5 * Math.atan2(hr - hl, 1.2);
      const rk = B === S.me ? S.rock : 0; B.g.position.set(B.x, (hb + hs + hl + hr) / 4 + 0.012 * Math.sin(B.ph * Math.PI * 4), B.z); B.g.rotation.set(-pitch, 0, roll + 0.09 * rk * Math.sin(t * 11));
      if (B === S.me && S.phase === 'race' && Math.floor(B.ph * 2) !== Math.floor(ph0 * 2)) this.drum(Math.floor(B.ph * 2) % 2 ? 0.45 + 0.2 * B.c : 0.7 + 0.3 * B.c, (1 - B.c) * 0.14 * Math.random());   // (two beats a stroke)
      if (B.kit) padAnim(E, B, t, sync, (S.fr = (S.fr || 0) + 1) % 2 === 0); else for (const P of B.pad) { const a = (B.ph + P.j * sync * 0.42) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
        P.body.rotation.x = 0.22 + 0.22 * c; P.arms.rotation.x = 0.75 * c - 0.1; P.arms.rotation.z = P.sd * -0.18 * Math.max(0, s); }
      B.sticks.rotation.x = -0.9 * Math.max(0, Math.sin(B.ph * Math.PI * 4));   // (the drummer: two beats a stroke)
      B.flag.rotation.z = 0.12 * Math.sin(t * 3 + B.lane); B.wake.scale.set(0.7 + B.v * 0.1, 0.3 + B.v * 0.16, 1);
      if (Math.floor(B.ph) !== Math.floor(ph0) && B.v > 1 && dt > 0.002 && (B === S.me || Math.abs(B.z - S.me.z) < 25)) for (const sd of [-1, 1]) E.spray.emit(new THREE_V(B.x + sd * 1.05, 0.15, B.z + 0.8), 3, sd * 0.6, 1.6, -0.6, 1.0, 0.09);
    }
    // places on the go (for the HUD); Foxino's own stroke + his paddle through his hands
    const ahead = S.phase === 'done' ? this.order().indexOf(S.me) + 1 : S.boats.filter((B) => B !== S.me && (B.fin ? !S.me.fin || B.finT < S.me.finT : B.z > S.me.z)).length + 1;
    const A = S.a, B = S.me, a = B.ph * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
    if (!S.pod && !CL.on) { A.pose(B.fin ? this.cheerPose(t) : this.paddlePose(t, c, s), B.fin ? 8 : 14, rdt); A.update(); this.placePaddle(E); }   // (on the podium the podium poses him)
    if (S.crowd) { const m = S.cm || (S.cm = new E.THREE.Matrix4()), q = S.cq || (S.cq = new E.THREE.Quaternion().setFromEuler(new E.THREE.Euler(0, -Math.PI / 2, 0))), v3 = S.cv || (S.cv = new E.THREE.Vector3()), one = S.c1 || (S.c1 = new E.THREE.Vector3(1, 1, 1)), near = S.boats.some((b) => b.z > L - 60);
      if (near || (S.crowdT = (S.crowdT || 0) + rdt) > 0.2) { S.crowdT = 0; S.fans.forEach(([x, y, z], k) => { m.compose(v3.set(x, y + (near ? Math.max(0, Math.sin(t * 9 + k)) * 0.25 : 0), z), q, one); S.crowd.setMatrixAt(k, m); }); S.crowd.instanceMatrix.needsUpdate = true; } }
    const pl2 = `${ahead}${['ST', 'ND', 'RD', 'TH', 'TH'][ahead - 1]}`;
    E.hud(E.fmtTime(S.phase === 'done' ? S.me.finT : S.time), S.phase === 'menu' || S.phase === 'start' ? (CLS ? CNAME[S.me.team] || 'PADDLING' : 'PADDLING') : CLS ? `${CNAME[S.me.team]} · ${pl2} · CREW ${Math.round(S.me.c * 100)}%` : `PADDLING · ${pl2} PLACE`);   // (class: the crew's average rhythm)
    buoyLod(E); waterFollow(); E.progress(Math.min(1, S.me.z / L)); if (S.phase === 'race' && !CL.on) E.send({ p: Math.min(1, S.me.z / L), v: E.fmtTime(S.time), c: S.pc });   // (class: no per-frame state over the class's network)
    this.camera(E, rdt);
  },
  // Foxino sitting, paddling on the boat's left: he leans forward to reach (the catch), pulls back, lifts the paddle out and swings it forward
  paddlePose(t, c, s) {
    const p = { y: -0.37, tail: 0 }; for (const j of ['hips', 'spine', 'neck', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'ankleL', 'legR', 'kneeR', 'ankleR']) p[j] = [0, 0, 0];
    p.legL = [-1.45, 0, 0.12]; p.legR = [-1.45, 0, -0.12]; p.kneeL = [0.5, 0, 0]; p.kneeR = [0.5, 0, 0];
    p.spine = [0.18 + 0.2 * c, 0.25, 0.08]; p.neck = [-0.1 - 0.1 * c, -0.15, 0]; p.head = [-0.05, -0.1, 0];
    p.armR = [-1.25 - 0.35 * c, 0, -0.55 - 0.2 * Math.max(0, s)]; p.elbowR = [-0.6, 0, 0];   // (the top hand, high on the grip)
    p.armL = [-0.75 - 0.45 * c, 0, 0.35 + 0.25 * Math.max(0, s)]; p.elbowL = [-0.35, 0, 0];   // (the lower hand, down the shaft, outboard)
    return p;
  },
  cheerPose(t) { const p = this.paddlePose(t, 1, 0), w = Math.sin(t * 7); p.spine = [-0.1, 0, 0]; p.armR = [-2.7 + 0.15 * w, 0, -0.35]; p.armL = [-2.7 - 0.15 * w, 0, 0.35]; p.elbowR = [-0.2, 0, 0]; p.elbowL = [-0.2, 0, 0]; p.head = [-0.15, 0, 0]; return p; },   // (both arms up: he won it / he made it)
  placePaddle(E) {
    const A = S.a, bones = A.fox.bones, v1 = S.pv1 || (S.pv1 = new E.THREE.Vector3()), v2 = S.pv2 || (S.pv2 = new E.THREE.Vector3()), up = S.pup || (S.pup = new E.THREE.Vector3(0, 1, 0));
    S.paddle.visible = !S.me.fin; if (!bones.RightHand || !bones.LeftHand || S.me.fin) return; A.g.updateMatrixWorld(true);   /* (he lets go of it to cheer) */ bones.RightHand.getWorldPosition(v1); bones.LeftHand.getWorldPosition(v2);
    const dir = v2.clone().sub(v1); if (dir.lengthSq() < 1e-4) dir.set(-0.5, -1, 0.2); dir.normalize(); if (dir.y > -0.35) { dir.y = -0.35; dir.normalize(); }   // (always down to the water)
    S.paddle.position.copy(v1).addScaledVector(dir, -0.12); S.paddle.quaternion.setFromUnitVectors(up, dir.clone().negate()); S.paddle.userData.sh.scale.y = 1.6; S.paddle.userData.sh.position.y = -0.8; S.paddle.userData.bl.position.y = -1.55;
  },
  camera(E, rdt) {
    if (CAST && S.castM) { S.castM.camera(E, rdt); return; }
    const { THREE } = E, B = S.me, P = new THREE.Vector3(B.x, 0.8, B.z); S.shotT += rdt;
    let pos, look, k = 4, fov = 58;
    if (S.phase === 'menu' || S.phase === 'start') {   // the start line: all five boats, from the front and a little to the side, drifting
      const pr = innerWidth < innerHeight, d = pr ? 1.45 : 1; pos = new THREE.Vector3(7 * d - S.shotT * 0.2, 5.2 * d, 22 * d - S.shotT * 0.3); look = new THREE.Vector3(0, 0.2, -1); k = 2; fov = 58;   /* (from the front: all five boats on the line; further back on a portrait phone) */
    } else if (S.phase === 'done') {   // the finish: from the side of the line, the boats coming through
      pos = P.clone().add(new THREE.Vector3(-4.5, 2.2, 16)); look = P.clone().add(new THREE.Vector3(0, 1.4, -3)); k = 6; fov = 50;   /* (in front of his boat, looking back at him and the crew, the FINISH arch behind them) */
    } else {
      if (S.asking) { S.shot = 'chase'; S.shotT = 0; }   // (a question = the steady chase camera)
      if (S.shotT > 9) { S.shot = { chase: 'side', side: 'front', front: 'chase' }[S.shot] || 'chase'; S.shotT = 0; }
      if (S.shot === 'side') { pos = P.clone().add(new THREE.Vector3(-4.6, 3.3, 5.0));   /* (over the buoy line, never in the next lane; ahead and to the side: the crew in profile) */ look = P.clone().add(new THREE.Vector3(0, 0.4, 0.5)); k = 5; fov = 54; }
      else if (S.shot === 'front') { pos = P.clone().add(new THREE.Vector3(3.5, 3.2, 15)); look = P.clone().add(new THREE.Vector3(0, 0.5, 0)); k = 5; fov = 56; }
      else { const pr = innerWidth < innerHeight; pos = P.clone().add(pr ? new THREE.Vector3(1.1, 4.0, -9.5) : new THREE.Vector3(3.2, 4.4, -11.5)); look = P.clone().add(pr ? new THREE.Vector3(0, 0.6, 7) : new THREE.Vector3(0, 0.6, 9)); k = 5; fov = pr ? 64 : 56; }   /* (a portrait phone: closer and centred on his boat) */
    }
    if (/[?&]pdcam=side/.test(location.search) && S.me) { const B = S.me; pos = new E.THREE.Vector3(B.x + 4.2, 1.3, B.z + 0.6); look = new E.THREE.Vector3(B.x, 0.45, B.z + 0.6); k = 30; fov = 48; }   /* (test hook: a close side view of his boat's crew, for checking the strokes) */
    if (S.pod) { const c = S.pod.cam(); pos = c.pos; look = c.look; k = c.k; fov = c.fov; P.copy(c.focus); }   // (2026-12-02: the podium camera)
    E.cam(pos, look, k, fov); E.focusAt = P; E.focus = P.distanceTo(E.camera.position);
  },
};
let THREE_V = null;   // (set in build: the Vector3 class for the splashes)
