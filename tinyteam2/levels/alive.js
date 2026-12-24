// TINY TEAM 2 · the grey test room of alive.js (Coder 4, 23 Dec 2026): everything that answers and moves, once. ?split=1&level=alive   Everything grey: only shape, size and movement count here
//   window.TT.G.data.moment()   the great moment: the roof opens, weight goes away and comes back
import * as THREE from '/penalty/lib/three.module.min.js';
import { makeAlive, GREY as G0 } from '/shared/future/alive.js?v=2';
import { makeWide } from '/shared/future/wide.js?v=1';
import * as FUTURE from '/shared/future/future.js?v=1';
const LOOK = new URLSearchParams(location.search).get('look') === '1';   // (?look=1: the look of the space future on everything)
let GREY = G0; const none = { id: 'none', name: '…', icon: '' };
export default {
  id: 'alive', name: 'ALIVE', room: 'kitchen', time: 600, stars: [1, 2, 3], how: 'Belts, cooks and food without weight.', powers: { a: none, b: none }, at: { a: { x: 1.2, z: -7 }, b: { x: -1.2, z: -7 }, yaw: 0 }, area: { x: -20, z: -14, w: 40, d: 44 },
  build(G) {
    if (LOOK) GREY = { ...G0, shell: FUTURE.PEARL, colour: 0xe8402c, floor: 0xf0e6e0 }; const D = G.data, M = (c) => (LOOK ? FUTURE.material(c === GREY.shell ? 'shell' : c === GREY.floor ? 'matt' : 'colour', { color: c }) : new THREE.MeshLambertMaterial({ color: c })), box = (q, c = GREY.shell) => { const m = new THREE.Mesh(G.roundBox(q.w, q.h, q.d, 0.08), M(c)); return G.box({ ...q, mesh: m }); };
    // plain daylight for the grey room (the night of the house has no use for grey)
    const hemi = new THREE.HemisphereLight(0xffffff, 0x9aa4b8, 1.6); G.add(hemi); if (LOOK) { D.day = FUTURE.makeDay(G.E, { low: G.E.low }); D.day.open('diner1'); hemi.visible = false; } D.sky = new THREE.Mesh(new THREE.SphereGeometry(150, 16, 10), new THREE.MeshBasicMaterial({ color: 0xcfd6e2, side: THREE.BackSide, fog: false, depthWrite: false })); D.sky.renderOrder = -5; D.sky.userData.noCast = true; D.sky.visible = !LOOK; G.add(D.sky);
    const crate = () => new THREE.Mesh(G.roundBox(0.7, 0.7, 0.7, 0.1), M(GREY.colour)), fl = G.box({ x: 0, y: -1, z: 6, w: 34, h: 1, d: 44, mesh: new THREE.Mesh(new THREE.BoxGeometry(34, 1, 44).translate(0, 0.5, 0), M(GREY.floor)) }); fl.receiveShadow = true; const A = D.alive = makeAlive(G, LOOK ? { look: FUTURE } : {});
    // the long counter with two cooks behind it, glasses that ring, stools, lamps
    box({ x: 0, y: 0, z: 6, w: 9.6, h: 1.05, d: 1.3 }); box({ x: 0, y: 0, z: 9.2, w: 11, h: 1.7, d: 0.8 }, GREY.colour);
    D.cookA = A.cook({ rail: [[-4, 0.58, 7.35], [-0.6, 0.58, 7.35]], yaw: Math.PI, jobs: [{ do: 'flip', at: [-3.4, 1.05, 6.35], secs: 6.6 }, { do: 'wipe', at: [-2, 1.05, 6.5] }, { do: 'stir', at: [-0.9, 1.05, 6.45], secs: 5 }] });
    D.cookB = A.cook({ rail: [[0.8, 0.58, 7.35], [4, 0.58, 7.35]], yaw: Math.PI, jobs: [{ do: 'toss', from: [3.4, 1.05, 6.6], to: [-0.9, 1.05, 6.45], secs: 6.3 }, { do: 'wipe', at: [2.2, 1.05, 6.5] }] });
    A.glasses({ from: [0.6, 1.05, 5.65], to: [4.4, 1.05, 5.65], n: 8 }); A.glasses({ from: [-4.5, 1.05, 5.7], to: [-4.1, 1.05, 5.7], n: 2, kind: 'salt' }); for (let i = 0; i < 5; i++) A.stool({ x: -4 + i * 2, z: 4.5 }); for (let i = 0; i < 3; i++) A.lamp({ x: -3 + i * 3, y: 4.6, z: 5.6, len: 1.5 });
    D.shaker = A.shaker({ x: -7.4, z: 6.6 }); A.sign({ x: -2.6, y: 3.6, z: 9.3, yaw: Math.PI, kind: 'cup' }); A.sign({ x: 2.6, y: 3.6, z: 9.3, yaw: Math.PI, kind: 'burger' }); A.sign({ x: 0, y: 3.4, z: 9.3, yaw: Math.PI, kind: 'arrow', size: 0.7 });
    // a belt all the way round, a belt with a corner and a slope, a short one that throws its load off
    D.ring = A.belt({ path: [[-6.5, 0.55, -3.4], [6.5, 0.55, -3.4], [6.5, 0.55, 2.4], [-6.5, 0.55, 2.4]], loop: true, w: 1.3, v: 1.0, load: { n: 14 }, r: 1.5 });
    D.up = A.belt({ path: [[10, 0.45, -8], [10, 0.45, -1], [10, 2.1, 5], [10, 2.1, 9], [5, 2.1, 12.5]], w: 1.7, v: 1.5, load: { n: 7 } }); box({ x: 2.6, y: 0, z: 14, w: 4, h: 2.05, d: 3 }, GREY.colour);
    D.short = A.belt({ path: [[-10, 0.5, 10], [-10, 0.5, 1]], w: 1.7, v: 1.6, end: 'stop' }); D.kick = A.kicker({ x: -10, y: 0.52, z: 1.1, yaw: Math.PI, w: 1.5 });
    // a door that sees them coming, a locked one, a button that opens it, one that goes up and down by the clock
    box({ x: 0, y: 0, z: -12.5, w: 3, h: 3, d: 0.4 }); D.door = A.door({ x: 3.2, z: -12.5 }); D.locked = A.door({ x: -3.2, z: -12.5, locked: true }); D.gate = A.door({ x: 8, z: -12.5, up: true, k: (t) => { const u = (t % 6.4) / 6.4; return u < 0.1 ? u / 0.1 : u < 0.5 ? 1 : u < 0.6 ? 1 - (u - 0.5) / 0.1 : 0; } }); D.btn = A.button({ x: -3.2, z: -9.5, on: () => D.locked.lock(false).open(true), off: () => D.locked.lock(true).open(null) });
    // food without weight: over the ring and in the corner; the roof
    A.float({ x: 0, y: 0.2, z: -0.5, w: 9.5, h: 3.4, d: 5, n: 24 }); A.float({ x: -11, y: 0, z: -7, w: 7, h: 3.2, d: 7, n: 14 }); D.roof = A.roof({ x: 0, y: 7.6, z: 3, r: 7.6 });
    A.steam({ x: 5.4, y: 1.7, z: 9.2 }); D.crate = G.item({ id: 'crate', word: 'box', mesh: crate(), x: -10, y: 0.6, z: 8 }); D.hung = A.weightless(G.item({ id: 'hung', word: 'box', mesh: crate(), x: 2, y: 0.9, z: -6 }));
    // the great moment as the diner has it: 0.8 s, the roof opens in 1.8 s, everything rises; back: weight, a bump, the roof closes
    D.dust = A.specks({ x: 0, y: 0, z: 3, w: 16, h: 9, d: 14, n: 60 }); D.stars = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(Array.from({ length: 900 }, (_, i) => { const k = i % 3, j = (i - k) / 3, u = Math.sin(j * 127.1) * 43758.5, v = Math.sin(j * 311.7) * 9123.3, a = (u - Math.floor(u)) * 6.283, b = (v - Math.floor(v)) * 2 - 1, r = Math.sqrt(1 - b * b); return 120 * (k === 0 ? r * Math.cos(a) : k === 1 ? b : r * Math.sin(a)); })), 3)), new THREE.PointsMaterial({ color: 0x5a4f9e, size: 1.6 })); G.add(D.stars);
    D.wide = makeWide(G, { x: 0, z: 3, r: 7.6, y1: 7.6, sky: [D.stars], also: () => [D.crate.pos].filter((p) => Math.hypot(p.x, p.z - 3) < 7.6) });
    A.done(); D.moment = () => { D.wide.start(); A.cheer(); A.weight(0, 1.9); D.dust.want = 1; G.after(0.8, () => D.roof.open(1.8)); }; D.back = () => { A.weight(1); D.dust.want = 0; D.roof.close(1.4); G.after(0.75, () => D.wide.shake(1)); };
  },
  update(G, dt) { G.data.alive.step(dt); }, end(G) { if (G.data.day) G.data.day.close(); },
  draw(G, rdt) { G.data.alive.draw(rdt); if (LOOK) { G.data.day.update(rdt, [G.P.a.pos, G.P.b.pos]); const s = G.data.day.def.sun; G.E.sun.color.set(s[0]); G.E.sun.intensity = s[1]; return; } G.E.sun.color.set(0xfff3df); G.E.sun.intensity = 2.4; },
};
