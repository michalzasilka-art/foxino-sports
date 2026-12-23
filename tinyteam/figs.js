// TINY TEAM · Foxino and Rob (Coder 2, 23 Dec 2026): the bodies of the Tennis (sports/tennis/tennis2fig.js: Foxino's new body, Rob by Blender C) without their rackets. Running, standing, winning, sad = their
// clips; jumping, carrying, hanging, pulling = in code here, as bends on top (sports/toy/toylife.js, so knees and arms give by themselves).
//   const F = await makeFigures({ E, low });   F.a = Foxino, F.b = Rob:
//   f.update(dt, { pos, yaw, vx, vz, ground, vy, carry: 0 | 1 | 2, look: place or null, cams: [lenses] })   vx, vz in the world
//   f.act('grab' | 'throw' | 'use' | 'press')   a short movement of the arms          f.pose = 'hang' | 'pull' | 'sit' | 'hold' | 'push' | '' (as long as it is set)      f.mood = 'win' | 'sad' | ''
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { makeFox, makeRobot } from '/sports/tennis/tennis2fig.js?v=9';
const cl = (v, a, b) => (v < a ? a : v > b ? b : v), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); };
export const TALL = { a: 1.55, b: 1.6 };

// arms and legs as degrees on top of the clip: [upper arm x, y, z, elbow, thigh, knee] for his left side; the right side is its mirror
// (toylife: x forward, y to his left, z towards his right side)
const POSE = {
  up: { arm: [-34, 0, 34], fore: 26, legL: -52, kneeL: 62, legR: -14, kneeR: 40, back: 4 },          // on the way up: arms out, one knee high
  down: { arm: [-62, 0, 48], fore: 18, legL: -26, kneeL: 30, legR: -10, kneeR: 22, back: 10 },        // coming down: arms wide, legs ready
  carry: { arm: [-64, 0, 6], fore: 44, back: -4 }, over: { arm: [-158, 0, 10], fore: 14, back: -3 },
  hang: { arm: [-172, 0, 2], fore: -70, legL: -16, kneeL: 24, legR: 6, kneeR: 16, back: -4 },
  pull: { arm: [-78, 0, -8], fore: 22, legL: -24, kneeL: 30, legR: 14, kneeR: 12, back: -12 },
  hold: { arm: [-74, 0, -4], fore: 24, back: 2 }, push: { arm: [-80, 0, 2], fore: 12, legL: -12, kneeL: 20, legR: 16, kneeR: 8, back: 16 },
  sit: { arm: [-30, 0, 4], fore: 34, legL: -84, kneeL: 84, legR: -84, kneeR: 84, back: 0 },
};
const ACT = { grab: [0.34, { arm: [-70, 0, -4], fore: 16, back: 26, legL: -20, kneeL: 34, legR: -20, kneeR: 34 }], throw: [0.42, { arm: [-120, 0, 6], fore: 30, back: 10 }], use: [0.4, { arm: [-84, 0, -6], fore: 10, back: 6 }], press: [0.3, { arm: [-76, 0, 0], fore: 6, back: 14 }] };

export async function makeFigures({ E, low = false, half = () => 0 }) {
  const GL = new GLTFLoader(); GL.setMeshoptDecoder(MeshoptDecoder);
  const [fox, rob] = await Promise.all([makeFox({ E, low, kit: 'violet', size: TALL.a, far: true }), makeRobot({ E, low, gltf: GL, size: TALL.b })]);
  return { a: wrap(fox, E, 'a'), b: wrap(rob, E, 'b') };
}

function wrap(F, E, who) {
  F.racket.removeFromParent(); F.racket.visible = false; F.grip = () => {}; F.root.rotation.order = 'YXZ'; const L = F.life, W = {}, keys = Object.keys(POSE); for (const k of keys) W[k] = 0;   // (how much of each pose is on now)
  const f = { who, root: F.root, F, pose: '', mood: '', y: null, act(n) { if (ACT[n]) { f.a = n; f.at = 0; } }, a: '', at: 0, air: 0, visible(v) { F.root.visible = v; }, ghost(on) { if (on === !!f.gh) return; f.gh = on; F.root.traverse((m) => { if (m.isMesh) for (const a of [].concat(m.material)) a.colorWrite = a.depthWrite = !on; }); } }, own = F.own, free = F.free; let loose = false; F.own = (n, t) => loose || own(n, t); F.free = (n, t) => loose || free(n, t);
  const put = (P, k) => { if (k < 0.004) return; const [x, y, z] = P.arm; L.bend('armL', x * k, y * k, z * k); L.bend('armR', x * k, -y * k, -z * k); L.bend('foreL', P.fore * k, 0, 0); L.bend('foreR', P.fore * k, 0, 0); if (P.back) L.bend('spine', P.back * k, 0, 0); if (P.legL) { L.bend('legL', P.legL * k, 0, 0); L.bend('shinL', P.kneeL * k, 0, 0); L.bend('legR', P.legR * k, 0, 0); L.bend('shinR', P.kneeR * k, 0, 0); } };
  const cam0 = new THREE.Vector3(), aim = new THREE.PerspectiveCamera(), light = { position: new THREE.Vector3(), fov: 50 };
  // right before a picture is drawn through this lens: the light body while he is smaller than a third of its height (they are seen from behind and small nearly all the time)
  // (a heavy picture: above 82,000 triangles he keeps his light body until the picture is below 60,000 again. His fine one costs 17,000, in split screen twice)
  f.choose = (cam) => { if (!F.fox || !F.fox.choose) return; f.save = E.tris > 82000 ? true : E.tris < 60000 ? false : f.save; light.position.copy(cam.position); light.fov = 2 * Math.atan(Math.tan(cam.fov * Math.PI / 360) * (f.save ? 9 : 2.1)) * 180 / Math.PI; F.fox.choose(light); };
  f.update = (dt, s) => {
    const R = F.root, up = !s.ground; f.air = up ? f.air + dt : 0; if (f.y == null || Math.abs(s.pos.y - f.y) > 0.4 || up) f.y = s.pos.y; else f.y += (s.pos.y - f.y) * (1 - Math.exp(-22 * dt));   // (small steps: he does not jump up them in one picture)
    R.position.set(s.pos.x, f.y - TALL[who] * 0.3 * sm(W.sit), s.pos.z);   // (sitting: his place is the seat)
    R.rotation.y = s.yaw; const flying = f.air > 0.05 || (up && s.vy > 1), c = Math.cos(s.yaw), n = Math.sin(s.yaw), lx = s.vx * c - s.vz * n, lz = s.vx * n + s.vz * c;
    const want = f.pose && POSE[f.pose] ? f.pose : flying ? (s.vy > 0.5 ? 'up' : 'down') : s.carry === 2 ? 'over' : s.carry ? 'carry' : '';
    for (const k of keys) { const t = k === want || (s.carry && k === (s.carry === 2 ? 'over' : 'carry')) ? 1 : 0; W[k] += cl(t - W[k], -dt / 0.16, dt / (k === 'up' ? 0.09 : 0.14)); }
    if (W.carry + W.over > 0.4) { W.up = Math.min(W.up, 0.5); W.down = Math.min(W.down, 0.3); }
    F.loop(f.mood === 'win' ? 'win' : f.mood === 'sad' ? 'sad' : 'stand'); F.go(flying || f.pose === 'sit' ? 0 : lx, flying || f.pose === 'sit' ? 0 : lz); loose = flying || !!(f.pose && POSE[f.pose].legL); F.look = s.look || null; F.hold = s.hold || 0; L.pin.footL = L.pin.footR = L.pin.footL + cl((loose ? 0 : 1) - L.pin.footL, -dt / 0.08, dt / 0.12);   // (in the air nothing holds his feet)
    for (const k of keys) put(POSE[k], sm(W[k])); if (f.a) { const [T, P] = ACT[f.a]; f.at += dt; const u = f.at / T; if (u >= 1) f.a = ''; else put(P, Math.sin(Math.PI * Math.min(1, u * 1.1))); }
    // (Rob picks his level of detail by the page's lens: in split screen the nearer one counts)
    const cams = s.cams, main = E.camera; if (cams && cams.length > 1) { let b = cams[0], d = 1e9; for (const k of cams) { const q = k.getWorldPosition(cam0).distanceTo(R.position); if (q < d) { d = q; b = k; } } E.camera = b; } if (main !== E.camera || (cams && cams.length)) { const k = E.camera; aim.position.copy(k.getWorldPosition(cam0)); const two = cams && cams.length > 1; aim.fov = Math.min(two ? 165 : 150, k.fov * (two ? 2 : 1.5)); /* (two halves: his fine body would be drawn four times a picture) */ E.camera = aim; } F.update(dt); E.camera = main; };
  f.cut = () => { f.y = null; f.air = 0; if (F.mv.cut) F.mv.cut(); if (L.cut) L.cut(); };
  f.head = (o) => F.head(o); f.hand = (o) => F.hand(o); return f;
}
