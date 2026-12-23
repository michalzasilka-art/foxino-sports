// Everything you see in the new Summit Club that is not a climber: walls, camp, summit, gear, board, light, air (Coder 3's file from here on; the border: shared notes allgames/climb/BORDER5.md)
//   const WD = await makeWorld(E, S, G)      the walls are in: WD.depth(u, h), WD.bare(C, r)
//   WD.dress(KIT)                            after the holds, the board and the pieces are made: Blender H's gear on them
//   WD.tick(dt, rdt)                         once a frame, after the lens is set
//   WD.reset()   WD.phase(name)   WD.world(1..4)   WD.moment(name, k 0..1)   WD.hit(name, at)
import { addWalls, WALLS } from './climbwall.js?v=1';
import { loadSet, dressGame, campLife, addTop } from './climbset.js?v=1';
import { buildSummitClub } from './summit.js?v=1';
export async function makeWorld(E, S, G) {
  const { THREE, LOW, AS, TOP } = G, W = await addWalls(E, S, { low: LOW, THREE }), SET = await loadSet({ THREE, R: E.renderer, W, WALLS }), top = await addTop(THREE, E, S, SET, { TOP, low: LOW }), w1 = W.list.find((w) => w.world === 1), camp = w1 ? campLife(THREE, E, w1.root) : null;
  far(E, THREE); let dress = null;
  return { W, SET, top, camp, depth: W.depth, bare: W.bare, spots: [1, 2, 3, 4].map((k) => top.pt('Podium_' + k)), spot: top.pt('Podium_Spot'),
    dress(KIT) { dress = dressGame(THREE, E, S, KIT, SET, { AS }); },
    tick(dt, rdt) { W.tick(); if (dress) dress(); if (camp) camp.tick(rdt); top.tick(rdt); },
    reset() {}, phase(name) { if (name === 'climb' && camp) camp.cheer(1); }, world(n) {}, moment(name, k) {}, hit(name, at) {} };
}
// the peaks and clouds round the wall: Michal's own (summit.js), nothing else of the old mountain
function far(E, THREE) { const SC = buildSummitClub({ lanes: [-4.65, -1.7, 1.7, 4.65], notch: 0.3, noGrips: true, reject: (g) => !/mountain|cloud/.test(g.tag) }), L = SC.objects.filter((o) => !o.alt && o.count && /mountain|cloud/.test(o.tag)); let n = 0; for (const o of L) n += o.count * 9; const d = new Float32Array(n); let at = 0; for (const o of L) { d.set(o.data.subarray(0, o.count * 9), at); at += o.count * 9; }
  const ib = new THREE.InterleavedBuffer(d, 9), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.InterleavedBufferAttribute(ib, 3, 0)); g.setAttribute('color', new THREE.InterleavedBufferAttribute(ib, 3, 3)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(ib, 3, 6));
  const mat = new THREE.ShaderMaterial({ vertexColors: true, vertexShader: 'varying vec3 p; varying vec3 v; varying vec3 n; void main() { p = position; v = color; n = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying vec3 p; varying vec3 v; varying vec3 n; void main() { vec3 N = normalize(n + vec3(.0001)); float l = max(0., dot(normalize(vec3(-.5, .8, 1.)), N)); vec3 c = v * (vec3(.68, .745, .84) + .105 * N.y + vec3(.46, .395, .32) * l); gl_FragColor = vec4(mix(c, vec3(.67, .84, .99), .65 * smoothstep(3., 30., -p.z)), 1.); }' });
  const m = new THREE.Mesh(g, mat); m.name = 'SC_far'; m.userData.noCast = true; m.frustumCulled = false; m.rotation.y = Math.PI; m.position.z = 0.1; E.scene.add(m); return m; }
