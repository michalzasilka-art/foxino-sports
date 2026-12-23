// TINY TEAM 2 · the grey test room of alive.js (Coder 4, 23 Dec 2026): belts, robot cooks, food without weight. ?split=1&level=alive   Everything grey: only shape, size and movement count here
import * as THREE from '/penalty/lib/three.module.min.js';
import { makeAlive, GREY } from '../alive.js?v=1';
const none = { id: 'none', name: '…', icon: '' };
export default {
  id: 'alive', name: 'ALIVE', room: 'kitchen', time: 600, stars: [1, 2, 3], how: 'Belts, cooks and food without weight.', powers: { a: none, b: none }, at: { a: { x: 1.2, z: -7 }, b: { x: -1.2, z: -7 }, yaw: 0 }, area: { x: -20, z: -14, w: 40, d: 44 },
  build(G) {
    const D = G.data, M = (c) => new THREE.MeshLambertMaterial({ color: c }), box = (q, c = GREY.shell) => { const m = new THREE.Mesh(G.roundBox(q.w, q.h, q.d, 0.08), M(c)); return G.box({ ...q, mesh: m }); };
    // plain daylight for the grey room (the night of the house has no use for grey)
    const hemi = new THREE.HemisphereLight(0xffffff, 0x9aa4b8, 1.6); G.add(hemi); D.sky = new THREE.Mesh(new THREE.SphereGeometry(150, 16, 10), new THREE.MeshBasicMaterial({ color: 0xcfd6e2, side: THREE.BackSide, fog: false, depthWrite: false })); D.sky.renderOrder = -5; D.sky.userData.noCast = true; G.add(D.sky);
    const crate = () => new THREE.Mesh(G.roundBox(0.7, 0.7, 0.7, 0.1), M(GREY.colour)), fl = G.box({ x: 0, y: -1, z: 6, w: 34, h: 1, d: 40, mesh: new THREE.Mesh(new THREE.BoxGeometry(34, 1, 40).translate(0, 0.5, 0), M(GREY.floor)) }); fl.receiveShadow = true; const A = D.alive = makeAlive(G);
    // the long counter with two cooks behind it
    box({ x: 0, y: 0, z: 6, w: 9.6, h: 1.05, d: 1.3 }); box({ x: 0, y: 0, z: 9.2, w: 11, h: 1.7, d: 0.8 }, GREY.colour);
    D.cookA = A.cook({ rail: [[-4, 0.58, 7.35], [-0.6, 0.58, 7.35]], yaw: Math.PI, jobs: [{ do: 'flip', at: [-3.4, 1.05, 6.35], secs: 6.6 }, { do: 'wipe', at: [-2, 1.05, 6.5] }, { do: 'stir', at: [-0.9, 1.05, 6.45], secs: 5 }] });
    D.cookB = A.cook({ rail: [[0.8, 0.58, 7.35], [4, 0.58, 7.35]], yaw: Math.PI, jobs: [{ do: 'toss', from: [3.4, 1.05, 6.6], to: [-0.9, 1.05, 6.45], secs: 6.3 }, { do: 'wipe', at: [2.2, 1.05, 6.5] }] });
    // a belt all the way round, a belt with a corner and a slope, a short one that throws its load off
    D.ring = A.belt({ path: [[-6.5, 0.55, -3], [6.5, 0.55, -3], [6.5, 0.55, 3], [-6.5, 0.55, 3]], loop: true, w: 1.3, v: 1.0, load: { n: 14 }, r: 1.5 });
    D.up = A.belt({ path: [[10, 0.45, -8], [10, 0.45, -1], [10, 2.1, 5], [10, 2.1, 9], [5, 2.1, 12.5]], w: 1.7, v: 1.5, load: { n: 7 } }); box({ x: 2.6, y: 0, z: 14, w: 4, h: 2.05, d: 3 }, GREY.colour);
    D.short = A.belt({ path: [[-10, 0.5, 10], [-10, 0.5, 1]], w: 1.7, v: 1.6, end: 'stop' });
    // food without weight: over the ring and in the corner
    A.float({ x: 0, y: 0.2, z: 0, w: 9.5, h: 3.4, d: 5, n: 34 }); A.float({ x: -11, y: 0, z: -7, w: 7, h: 3.2, d: 7, n: 22 });
    A.steam({ x: 5.4, y: 1.7, z: 9.2 }); D.crate = G.item({ id: 'crate', word: 'box', mesh: crate(), x: -10, y: 0.6, z: 8 }); D.hung = A.weightless(G.item({ id: 'hung', word: 'box', mesh: crate(), x: 2, y: 0.9, z: -6 }));
    A.done();
  },
  update(G, dt) { G.data.alive.step(dt); }, draw(G, rdt) { G.data.alive.draw(rdt); G.E.sun.color.set(0xfff3df); G.E.sun.intensity = 2.4; },
};
