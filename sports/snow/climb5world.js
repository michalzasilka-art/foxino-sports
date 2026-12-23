// Everything you see and hear in the new Summit Club that is not a climber (Coder 3; the border to climb5.js: shared notes allgames/climb/BORDER5.md): the four walls (Blender F and G), camp, gear, board and
// summit (Blender H), the light and the air of every world, the screens (climb5ui.js), music and sound (climb5snd.js), the podium's lens.
//   const WD = await makeWorld(E, S, G)      the walls are in: WD.depth(u, h), WD.bare(C, r)
//   WD.dress(KIT)                            after the holds, the board and the pieces are made: Blender H's gear on them
//   WD.tick(dt, rdt)                         once a frame, after the lens is set
//   WD.reset()   WD.phase(name)   WD.world(1..4)   WD.moment(name, k 0..1)   WD.hit(name, at)
import { MOODS } from '/sports/mood.js?v=4';
import { addWalls, WALLS } from './climbwall.js?v=1';
import { loadSet, dressGame, campLife, addTop } from './climbset.js?v=1';
import { buildSummitClub } from './summit.js?v=1';
import { makeClimbUI } from './climb5ui.js?v=1';
import { makeAir } from './climb5air.js?v=1';
import { makeClimbSound } from './climb5snd.js?v=1';
// how the rock and everything on it is lit in each world: a strong low sun, violet corners (over the lanes' own guesses in climbwall.js; the gear of climbset.js takes the same)
Object.assign(WALLS[1], { sun: [1.88, 1.30, 0.68], sky: [0.32, 0.42, 0.84], deep: [0.15, 0.13, 0.44], bounce: [0.18, 0.18, 0.07] }); Object.assign(WALLS[2], { sun: [2.1, 1.27, 0.56], sky: [0.34, 0.33, 0.80], deep: [0.21, 0.12, 0.44], bounce: [0.32, 0.15, 0.05] }); if (WALLS[2].dust) WALLS[2].dust[5] = [0.80, 0.42, 0.20];   // (sand trickles, not snow)
const cap = (t) => String(t).toLowerCase().replace(/(^|\s)\S/gu, (c) => c.toUpperCase());
const H = 17.5, cl = (v, a, b) => Math.max(a, Math.min(b, v)), ss = (a, b, v) => { v = cl((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };

// the light of the four worlds for what is not rock (the climbers, the sky): the rock's own light stands in climbwall.js, WALLS. The sun always comes from the upper left, in front of the wall
const day = (o) => ({ ...MOODS.day, fogK: 1.5, flakes: 0, flakeA: 0, rimI: 0.6, ...o, grade: { ...MOODS.day.grade, warm: 0, gold: 0, vig: 0.42, con: 0.08, blur: 0, glow: 0, ...o.grade } });
const LIGHT = {
  w1: { top: 0x3f97ee, hor: 0xd4ecfa, ridge: [0xa9cfe6, 0x86b8d2, 0x6aa3a8], sun: 0xfff0d2, sunI: 5.6, hemiSky: 0xc4dcff, hemiGround: 0xa9b890, hemi: 1.9, rim: 0xfff2d8, exposure: 1.0, grade: { sat: 1.12, con: 0.1 } },
  w2: { top: 0x4a93e4, hor: 0xffdcb4, ridge: [0xf2c29a, 0xdca183, 0xc08a86], sun: 0xffe2b0, sunI: 6.0, hemiSky: 0xd2d6ff, hemiGround: 0xdca27a, hemi: 1.9, rim: 0xffe0ae, exposure: 1.0, grade: { sat: 1.1, con: 0.1 } },
  w3: { top: 0x2f4484, hor: 0x9fb4d8, ridge: [0xc2d0ea, 0x8ea2c8, 0x6478a6], sun: 0xdfe8ff, sunI: 4.6, hemiSky: 0xb4c4f0, hemiGround: 0x8a92b4, hemi: 1.8, rim: 0xcfe0ff, rimI: 0.9, exposure: 1.0, grade: { sat: 1.06, con: 0.12 } },
  w4: { top: 0x2f7fe0, hor: 0xc4e6ff, ridge: [0xe6f4ff, 0xb4d8f4, 0x86b6e4], sun: 0xfff4e0, sunI: 5.8, hemiSky: 0xc8e2ff, hemiGround: 0x9cc4e4, hemi: 2.0, rim: 0xe8f6ff, rimI: 0.8, exposure: 1.0, grade: { sat: 1.1, con: 0.1 } } };

export async function makeWorld(E, S, G) {
  const { THREE, LOW, AS, TOP } = G; for (const k in LIGHT) MOODS[k] = day(LIGHT[k]);
  const SND = makeClimbSound(); SND.prepare(); for (const e of ['pointerdown', 'keydown']) addEventListener(e, () => SND.start());
  const UI = makeClimbUI(E, S), W = await addWalls(E, S, { low: LOW, THREE }), SET = await loadSet({ THREE, R: E.renderer, W, WALLS }), top = await addTop(THREE, E, S, SET, { TOP, low: LOW }), w1 = W.list.find((w) => w.world === 1), camp = w1 ? campLife(THREE, E, w1.root, { low: LOW }) : null;
  for (const w of W.list) w.U.uT.value.multiplyScalar(1.8);   // (the sun's shadows get a softer edge: at one texel it showed saw teeth)
  SET.M.M_ToyFace.uniforms.uLift.value = 0.2; const fire = await campfire(THREE, E, W, LOW);   // (what words lie on stays bright in every light)
  const haze = deep(THREE, E, S, W, SET, top, LOW), hills = far(E, THREE); const campL = LOW && w1 ? w1.root.getObjectByName('Camp_L') : null; const air = makeAir(THREE, E, { low: LOW, H }); let dress = null, ph = 'menu', wn = 1, pt = 0, shown = false; const pA = new THREE.Vector3(), pB = new THREE.Vector3(), lA = new THREE.Vector3(), lB = new THREE.Vector3();
  // the podium: first close to him, then the lens swings back to all four and the valley of clouds behind them; upright a board under them says who came when
  const podium = (rdt) => { const L = S.podList, up = innerHeight > innerWidth; if (!L || !L[0].C.pod) return; pt += rdt; const me = L.find((e) => e.C === S.me) || L[0], at = me.C.pod.at, P = top.pt('Podium_Spot'), u = ss(1.5, 2.9, pt), as = innerWidth / innerHeight;
    pA.set(at.x + 0.75 - 0.1 * pt, at.y + 1.05, at.z + (up ? 3.3 : 2.9)); lA.set(at.x + (up ? 0 : 0.35), at.y + (up ? 0.78 : 0.86), at.z); const x4 = [1, 2, 3, 4].map((k) => top.pt('Podium_' + k).x), x0 = Math.min(...x4), x1 = Math.max(...x4), mx = (x0 + x1) / 2, fv = up ? 60 : 40, D = Math.max(up ? 8.6 : 7.6, ((x1 - x0) / 2 + 0.62) / (Math.tan(fv * Math.PI / 360) * as) + 0.6), dr = 0.3 * Math.sin(pt * 0.45); pB.set(mx + dr, P.y + (up ? 3.2 : 2.7), P.z + D); lB.set(mx, P.y + (up ? 0.25 : 1.0), P.z);
    E.cam(pA.lerp(pB, u), lA.lerp(lB, u), pt < 0.1 ? 60 : 30, fv); E.focus = 8; if (shown && S.podDone) UI.board(null); if (!shown && pt > 2.5) { shown = true; if (up) UI.board(L.map((e) => ({ name: e.C === S.me ? 'You' : cap(e.C.name || e.name), pic: ((S.race && S.race.mk.find((k) => k.C === e.C) || { m: { style: {} } }).m.style.backgroundImage || '').replace(/^url\(["']?|["']?\)$/g, ''), val: E.fmtTime(e.t), me: e.C === S.me }))); } };
  // the sound, every frame: the world he is in, the streak, quieter while he has to read, deep under water in slow motion
  let storm = 0, stones = 0; const sound = (rdt) => { const y = E.camera.position.y, w = cl(Math.floor((S.me ? S.me.bodyH : 0) / H + 0.02) + 1, 1, 4); if (ph === 'climb') SND.music({ world: w, streak: E.combo, ask: !!S.q, slow: E.timeScale }); SND.air({ world: w, dt: rdt, storm, stones, fire: 1 - ss(1.5, 7, Math.abs(y - 2 * H - 7)), off: ph === 'menu' }); storm = Math.max(0, storm - rdt * 1.5); stones = Math.max(0, stones - rdt * 1.5); };
  return { W, SET, top, camp, UI, air, SND, depth: W.depth, bare: W.bare, spots: [1, 2, 3, 4].map((k) => top.pt('Podium_' + k)), spot: top.pt('Podium_Spot'),
    dress(KIT) { dress = dressGame(THREE, E, S, KIT, SET, { AS }); },
    tick(dt, rdt) { W.tick(); if (dress) dress(); if (camp) camp.tick(rdt); top.tick(rdt); hills.visible = LOW ? E.camera.position.y < 67 : !top.root.visible; fire(rdt); haze(rdt, air.gust); if (campL) campL.visible = E.camera.position.y < 2.3 && E.camera.position.z < -5;   /* (Low: what lies left of the camp is under the picture as soon as he is off the ground) */ air.tick(rdt, E.camera.position.y); UI.tick(rdt); sound(rdt); if (ph === 'podium') podium(rdt); },
    reset() { wn = 1; air.moment(null); },
    phase(name) { ph = name; UI.phase(name); air.party(name === 'podium'); if (name === 'podium') { pt = 0; shown = false; } if (name === 'climb' && camp) camp.cheer(1); if (name === 'summit') SND.finish(); if (name === 'menu' || name === 'podium') SND.music(null); },
    world(n) { wn = n; SND.fx('ledge'); },
    moment(name, k) { air.moment(name, k); const b = Math.sin(Math.PI * cl(k, 0, 1)); if (name === 'storm') storm = b; if (name === 'stones') stones = b; },
    hit(name, at) { SND.fx(name); if (name === 'catch' || name === 'icebreak') SND.hit(name === 'catch' ? 1 : 0.8); } };
}
// the depth: what is far from the lens sinks into the haze of its world, and behind the haze nothing is drawn (from above, over the crevasse, three worlds and the camp stood in one picture: 148,000 triangles)
function deep(THREE, E, S, W, SET, top, low) { const HZ = [[0.66, 0.82, 1.0], [1.0, 0.72, 0.56], [0.34, 0.44, 0.76], [0.56, 0.80, 1.0]].map((c) => new THREE.Color(...c)), U = { uHz: { value: HZ[0].clone() }, uHd: { value: new THREE.Vector3(13, 31, 0.92) } }, seen = new Set(), parts = [], c = new THREE.Vector3(), R = low ? 25 : 31; U.uHd.value.y = R - 1; let n = 0, was = 1e9;
  const put = (m) => { if (!m || seen.has(m) || !m.fragmentShader) return; if (m.name === 'WallFar') { seen.add(m); Object.assign(m.uniforms, U); m.fragmentShader = 'uniform vec3 uHz, uHd; varying vec3 vP;\n' + m.fragmentShader.replace(/(\s*#include <colorspace_fragment>)/, '\n  gl_FragColor.rgb = mix(gl_FragColor.rgb, uHz, 0.7 * smoothstep(16.0, 46.0, cameraPosition.y - vP.y));$1'); m.needsUpdate = true; return; } if (!/vP/.test(m.fragmentShader)) return; seen.add(m); Object.assign(m.uniforms, U); m.fragmentShader = 'uniform vec3 uHz, uHd;\n' + m.fragmentShader.replace(/(\s*#include <tonemapping_fragment>)/, '\n  gl_FragColor.rgb = mix(gl_FragColor.rgb, uHz, uHd.z * smoothstep(uHd.x, uHd.y, length(cameraPosition - vP)));$1'); m.needsUpdate = true; };
  for (const w of W.list) w.root.traverse((o) => { if (!o.isMesh) return; put(o.material); if (o.material.name === 'WallFar') return; o.geometry.computeBoundingSphere(); const s = o.geometry.boundingSphere; o.updateWorldMatrix(true, false); parts.push([o, s.center.clone().applyMatrix4(o.matrixWorld), s.radius * o.matrixWorld.getMaxScaleOnAxis()]); });
  for (const k in SET.M) if (SET.M[k] && SET.M[k].isMaterial) put(SET.M[k]);
  // (right before a picture, after climb5act's box test, by the layer: who is "visible" is decided by others too, Low's spectators and the clouds under him)
  // (Low: one spectator at the top is enough, and what stands there is drawn when the lens is over the edge)
  const more = []; if (low) for (const [n, y] of [['Folk_T0_wave', 1e9], ['TopThings', 1e9], ['Podium', 69.7], ['Deck', 69.7], ['Folk_T1_cheer', 69.7]]) { const o = top.root.getObjectByName(n); if (o) o.traverse((m) => { if (m.isMesh) more.push([m, y]); }); }
  if (low) top.root.traverse((m) => { if (m.isMesh && !more.some((q) => q[0] === m)) more.push([m, 67]); });
  const hook = () => { const old = E.scene.onBeforeRender; E.scene.onBeforeRender = function (...x) { for (const q of parts) q[0].layers.mask = 1; for (const q of more) q[0].layers.mask = 1; if (old) old.apply(this, x); for (const q of parts) if (q[3]) q[0].layers.mask = 0; if (more.length) { const y = E.camera.position.y; for (const q of more) if (q[1] > 1e3 ? S.phase !== 'podium' : S.phase === 'climb' && y < q[1]) q[0].layers.mask = 0; } }; };
  const WHITE = new THREE.Color(0.66, 0.76, 0.98); let g0 = 0, set = false;
  return (dt, g = 0) => { if (!set) { set = true; hook(); } const y = E.camera.position.y, r0 = E.camera.matrixWorld.elements[9] > 0.5 ? R - 9 : R, h = cl(y / H - 0.5, 0, 3), a = Math.floor(h), f = ss(0.3, 0.7, h - a); U.uHz.value.copy(HZ[a]).lerp(HZ[Math.min(3, a + 1)], f); c.copy(E.camera.position); const near = cl(Math.abs(c.z), 2, 13); U.uHz.value.lerp(WHITE, 0.8 * g); U.uHd.value.x = 13 + (near * 0.55 - 13) * g; U.uHd.value.z = 0.92 - 0.2 * g; if (g > 0 || g0 > 0) { g0 = g; U.uHd.value.y = r0 - 1 + (near + 7 - r0) * g; } if (Math.abs(y - was) < 0.05 && n++ % 6) return; was = y; if (!g) U.uHd.value.y = r0 - 1; for (const q of parts) q[3] = c.distanceTo(q[1]) - q[2] >= r0; }; }
// the fire in the cave of world 3: Michal's own flame (Foxino Adventures), its light on the rock comes from the wall's shader
async function campfire(THREE, E, W, low) { const K = WALLS[3].fire; if (!K || !W.list.some((w) => w.world === 3)) return () => {}; const { makeFlame } = await import('./flamekit.js?v=1'), y = 2 * H + 6.55, L = [[0, 1.05, 0.62, 3, 0], [0.17, 0.62, 0.36, 8, 0.12], [-0.18, 0.54, 0.34, 5, 0.08]].slice(0, low ? 1 : 3).map(([x, h, w, seed, z]) => { const f = makeFlame({ height: h, width: w, seed }); f.object.position.set(x, y, -0.42 + z); f.object.traverse((o) => { o.userData.noCast = true; }); E.scene.add(f.object); return f; });
  return (dt) => { const on = Math.abs(E.camera.position.y - y) < 11; for (const f of L) { f.object.visible = on; if (on) f.update(dt, E.camera); } }; }
// the peaks and clouds round the wall: Michal's own (summit.js), nothing else of the old mountain
function far(E, THREE) { const SC = buildSummitClub({ lanes: [-4.65, -1.7, 1.7, 4.65], notch: 0.3, noGrips: true, reject: (g) => !/mountain|cloud/.test(g.tag) }), L = SC.objects.filter((o) => !o.alt && o.count && /mountain|cloud/.test(o.tag)); let n = 0; for (const o of L) n += o.count * 9; const d = new Float32Array(n); let at = 0; for (const o of L) { d.set(o.data.subarray(0, o.count * 9), at); at += o.count * 9; }
  const ib = new THREE.InterleavedBuffer(d, 9), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.InterleavedBufferAttribute(ib, 3, 0)); g.setAttribute('color', new THREE.InterleavedBufferAttribute(ib, 3, 3)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(ib, 3, 6));
  const mat = new THREE.ShaderMaterial({ vertexColors: true, vertexShader: 'varying vec3 p; varying vec3 v; varying vec3 n; void main() { p = position; v = color; n = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying vec3 p; varying vec3 v; varying vec3 n; void main() { vec3 N = normalize(n + vec3(.0001)); float l = max(0., dot(normalize(vec3(-.5, .8, 1.)), N)); vec3 c = v * (vec3(.68, .745, .84) + .105 * N.y + vec3(.46, .395, .32) * l); gl_FragColor = vec4(mix(c, vec3(.67, .84, .99), .65 * smoothstep(3., 30., -p.z)), 1.); }' });
  const m = new THREE.Mesh(g, mat); m.name = 'SC_far'; m.userData.noCast = true; m.frustumCulled = false; m.rotation.y = Math.PI; m.position.z = 0.1; E.scene.add(m); return m; }
