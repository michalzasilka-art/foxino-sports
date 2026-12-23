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
  const UI = makeClimbUI(E, S), W = await addWalls(E, S, { low: LOW, THREE }), SET = await loadSet({ THREE, R: E.renderer, W, WALLS }), top = await addTop(THREE, E, S, SET, { TOP, low: LOW }), w1 = W.list.find((w) => w.world === 1), camp = w1 ? campLife(THREE, E, w1.root, { low: LOW }) : null;
  far(E, THREE); const air = makeAir(THREE, E, { low: LOW, H }); let dress = null, ph = 'menu', wn = 1;
  return { W, SET, top, camp, UI, air, depth: W.depth, bare: W.bare, spots: [1, 2, 3, 4].map((k) => top.pt('Podium_' + k)), spot: top.pt('Podium_Spot'),
    dress(KIT) { dress = dressGame(THREE, E, S, KIT, SET, { AS }); },
    tick(dt, rdt) { W.tick(); if (dress) dress(); if (camp) camp.tick(rdt); top.tick(rdt); air.tick(rdt, E.camera.position.y); UI.tick(rdt); },
    reset() { wn = 1; air.moment(null); },
    phase(name) { ph = name; UI.phase(name); if (name === 'climb' && camp) camp.cheer(1); },
    world(n) { wn = n; },
    moment(name, k) { air.moment(name, k); },
    hit(name, at) {} };
}
// the peaks and clouds round the wall: Michal's own (summit.js), nothing else of the old mountain
function far(E, THREE) { const SC = buildSummitClub({ lanes: [-4.65, -1.7, 1.7, 4.65], notch: 0.3, noGrips: true, reject: (g) => !/mountain|cloud/.test(g.tag) }), L = SC.objects.filter((o) => !o.alt && o.count && /mountain|cloud/.test(o.tag)); let n = 0; for (const o of L) n += o.count * 9; const d = new Float32Array(n); let at = 0; for (const o of L) { d.set(o.data.subarray(0, o.count * 9), at); at += o.count * 9; }
  const ib = new THREE.InterleavedBuffer(d, 9), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.InterleavedBufferAttribute(ib, 3, 0)); g.setAttribute('color', new THREE.InterleavedBufferAttribute(ib, 3, 3)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(ib, 3, 6));
  const mat = new THREE.ShaderMaterial({ vertexColors: true, vertexShader: 'varying vec3 p; varying vec3 v; varying vec3 n; void main() { p = position; v = color; n = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying vec3 p; varying vec3 v; varying vec3 n; void main() { vec3 N = normalize(n + vec3(.0001)); float l = max(0., dot(normalize(vec3(-.5, .8, 1.)), N)); vec3 c = v * (vec3(.68, .745, .84) + .105 * N.y + vec3(.46, .395, .32) * l); gl_FragColor = vec4(mix(c, vec3(.67, .84, .99), .65 * smoothstep(3., 30., -p.z)), 1.); }' });
  const m = new THREE.Mesh(g, mat); m.name = 'SC_far'; m.userData.noCast = true; m.frustumCulled = false; m.rotation.y = Math.PI; m.position.z = 0.1; E.scene.add(m); return m; }
