// JETSKI (overnight 16 → 17 Dec 2026, plan pages 4–5, owner C1). A loud, splashy arcade race on the sea: throttle is automatic, drag left/right
// (or the arrow keys) to steer. Twenty questions on the way: three inflatable gates side by side, a word over each; ride through your answer at
// full speed (right = a 2 s turbo with a water jet, longer on every third right in a row; wrong = a splash of foam, no turbo, speed kept).
// The run: five sections of four gates (harbour, palm reef, sea cave, shipwreck bay, storm finish).
// The water is the star. ONE wave function (WAVES below) moves both the water you see (its vertex shader is written from the same table)
// and the jet ski on it, so the craft always sits in the surface it is drawn on.
// v0: grey boxes for everything but the water; the models from B1 replace them as they arrive.

import { makeFastAsk } from './fastask.js?v=1';

const NG = 20, GAP = 170, G0 = 230, OPEN = 118, L = G0 + (NG - 1) * GAP + 150;   // (OPEN: the question comes up 118 m before its gates: ≥ 4.4 s even at full turbo)
const GX = [-6.2, 0, 6.2], GW = 4.6, GH = 3.4, LANE = 15;   // (the three gates' centres across the lane, their inner width and height; the lane's half-width)
const V_CRUISE = 20.5, V_TURBO = 26.5;
const SECTIONS = [
  { name: 'HARBOUR', hint: 'Steer through the gates', amp: 0.35, col: 0x2a9fd8 },
  { name: 'PALM REEF', hint: 'Tight turns!', amp: 0.5, col: 0x26c6c0 },
  { name: 'SEA CAVE', hint: 'Narrow lines', amp: 0.45, col: 0x1d5a8a },
  { name: 'SHIPWRECK BAY', hint: 'Jump the waves!', amp: 0.9, col: 0x2a8fc0 },
  { name: 'STORM FINISH', hint: 'Big waves!', amp: 1.35, col: 0x3a6f96 },
];
const secOf = (s) => Math.max(0, Math.min(4, Math.floor((s - G0 + GAP * 0.5) / (GAP * 4))));
// ---------- the one wave function: a sum of travelling waves (height in metres at world x, z, time t; `amp` scales them all) ----------
const WAVES = [   // dir (unit), wavelength m, height m, speed m/s
  { d: [0.96, 0.28], l: 34, a: 0.55, c: 5.2 },
  { d: [-0.42, 0.91], l: 21, a: 0.32, c: 4.1 },
  { d: [0.62, -0.78], l: 13, a: 0.16, c: 3.3 },
  { d: [-0.85, -0.53], l: 7.5, a: 0.07, c: 2.4 },
];
for (const w of WAVES) { w.k = 2 * Math.PI / w.l; w.w = w.k * w.c; }
function waveH(x, z, t, amp) { let h = 0; for (const w of WAVES) h += w.a * Math.sin(w.k * (w.d[0] * x + w.d[1] * z) - w.w * t); return h * amp; }
// the same table, written out as GLSL: h and its slope (dh/dx, dh/dz)
const GLSL_WAVES = `uniform float uT; uniform float uAmp;
vec3 waveHD(vec2 p) { vec3 r = vec3(0.0); float ph;
${WAVES.map((w) => `  ph = ${w.k.toFixed(6)} * (${w.d[0].toFixed(4)} * p.x + ${w.d[1].toFixed(4)} * p.y) - ${w.w.toFixed(6)} * uT; r.x += ${w.a.toFixed(4)} * sin(ph); r.yz += ${(w.a * w.k).toFixed(6)} * cos(ph) * vec2(${w.d[0].toFixed(4)}, ${w.d[1].toFixed(4)});`).join('\n')}
  return r * uAmp; }`;

const S = { s: 0, x: 0, y: 0, vx: 0, vy: 0, v: 0, air: false, pts: 0, right: 0, phase: 'menu', turboT: 0, splashT: 0, roll: 0, pitch: 0, yawOff: 0,
  gates: [], riders: [], input: { on: false, tx: null }, amp: 0.35, place: 1 };
export const _S = S;
if (typeof window !== 'undefined') window.JETSKI = S;   // (tests)
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const hh = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const BOT = (typeof location !== 'undefined' && new URLSearchParams(location.search).get('bot')) || '';
const HOW = (typeof location !== 'undefined' && new URLSearchParams(location.search).get('how')) || 'ride';   // (tests: ?how=tap|world tries fastask's other two ways)

// ---------- the course's line: a gently winding sea lane, sampled every metre ----------
function makePath() {
  const n = L + 500, X = new Float32Array(n), Z = new Float32Array(n), YAW = new Float32Array(n); let x = 0, z = 0;
  for (let i = 0; i < n; i++) { const s = i - 100; const yaw = 0.45 * Math.sin(s * 0.0042) + 0.22 * Math.sin(s * 0.011 + 1.7); YAW[i] = yaw; X[i] = x; Z[i] = z; x += Math.sin(yaw); z += Math.cos(yaw); }
  const at = (s, k) => { const u = cl(s + 100, 0, n - 1.001), i = Math.floor(u), f = u - i; return k[i] + (k[i + 1] - k[i]) * f; };
  return { frame(s, o = {}) { o.x = at(s, X); o.z = at(s, Z); o.yaw = at(s, YAW); o.fx = Math.sin(o.yaw); o.fz = Math.cos(o.yaw); o.rx = -o.fz; o.rz = o.fx; return o; } };
}

export default {
  id: 'jetski', blurb: 'Race across the sea! Drag to steer, jump the waves and ride through the gate with the right word for a turbo.',
  look2: true, mood: 'day', moodSeed: 2.1,
  light: { sunDir: [-0.4, 0.8, 0.45], fog: [90, 420], env: 0.7, flakes: 0 },
  bestShown: (s) => `${s} points`, bestKey: 'jetski1',
  async build(E, prog) {
    const { THREE } = E; S.path = makePath(); const P = S.path, fr = {};
    S.FA = makeFastAsk(E, { total: NG, burst: 'drops' });
    prog(10, 'Filling the sea…');
    // ---- the water: one grid patch that travels with the camera; the vertex shader lifts it with waveHD, the fragment shader lights it with its slope
    const geo = new THREE.PlaneGeometry(220, 330, 66, 99); geo.rotateX(-Math.PI / 2); geo.translate(0, 0, 120);   // (66 × 99 × 2 = 13k triangles; most of it ahead of the camera)
    const wm = new THREE.MeshStandardMaterial({ color: 0x2a9fd8, roughness: 0.18, metalness: 0.05, envMapIntensity: 1.0 });
    const U = S.waterU = { uT: { value: 0 }, uAmp: { value: 0.35 }, uDeep: { value: new THREE.Color(0x11507e) }, uFoam: { value: new THREE.Color(0xf4fbff) } };
    wm.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, U);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${GLSL_WAVES}\nvarying vec3 vWP; varying float vH;`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>\n vec4 wp0 = modelMatrix * vec4(transformed, 1.0); vec3 hd = waveHD(wp0.xz); transformed.y += hd.x; vH = hd.x; vWP = wp0.xyz;`);
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${GLSL_WAVES}\nuniform vec3 uDeep; uniform vec3 uFoam; varying vec3 vWP; varying float vH;
        float hs1(vec2 i) { return fract(sin(dot(i, vec2(12.9898, 78.233))) * 43758.5453); }
        float vnz(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hs1(i), hs1(i + vec2(1.0, 0.0)), f.x), mix(hs1(i + vec2(0.0, 1.0)), hs1(i + vec2(1.0, 1.0)), f.x), f.y); }`)
        .replace('#include <color_fragment>', `#include <color_fragment>\n vec3 hdF = waveHD(vWP.xz); float hn = hdF.x / max(0.2, uAmp);
          diffuseColor.rgb = mix(uDeep, diffuseColor.rgb, clamp(0.5 + 0.55 * hn, 0.0, 1.0));   // (troughs deep blue, crests lighter)
          float fn = vnz(vWP.xz * 0.8 + vec2(uT * 0.35, uT * 0.2)) * 0.6 + vnz(vWP.xz * 2.4 - vec2(uT * 0.5, 0.0)) * 0.4;
          float fn2 = vnz(mat2(0.8, -0.6, 0.6, 0.8) * vWP.xz * 1.3 + uT * 0.25); float crest = smoothstep(0.7, 1.1, hn + 0.2 * fn) * smoothstep(0.45, 0.7, 0.5 * fn + 0.5 * fn2);   // (soft foam patches on the crests, drifting)
          diffuseColor.rgb = mix(diffuseColor.rgb, uFoam, crest * 0.7);
          // small ripples: in the light only (they never move the surface), for the glitter
          float r1 = 2.03 * (0.8 * vWP.x + 0.6 * vWP.z) - 5.6 * uT, r2 = 3.31 * (-0.5 * vWP.x + 0.87 * vWP.z) - 7.1 * uT; vec2 rip = (0.6 + 0.4 * uAmp) * (0.07 * cos(r1) * vec2(0.8, 0.6) + 0.05 * cos(r2) * vec2(-0.5, 0.87));`)
        .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>\n normal = normalize((viewMatrix * vec4(normalize(vec3(-hdF.y - rip.x, 1.0, -hdF.z - rip.y)), 0.0)).xyz);`);
    };
    S.water = new THREE.Mesh(geo, wm); S.water.frustumCulled = false; S.water.receiveShadow = false; S.water.userData.noCast = true; E.scene.add(S.water);
    prog(30, 'Blowing up the gates…');
    // ---- the gates: three inflatable arches side by side (grey boxes in the slots' colours), every GAP metres
    const post = new THREE.CylinderGeometry(0.45, 0.5, GH + 0.6, 10), beam = new THREE.CylinderGeometry(0.45, 0.45, GW + 0.9, 10); beam.rotateZ(Math.PI / 2);
    const gm = S.FA.COLORS.map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.45 }));
    for (let i = 0; i < NG; i++) { const s = G0 + i * GAP; P.frame(s, fr); const g = new THREE.Group(); g.position.set(fr.x, 0, fr.z); g.rotation.y = fr.yaw;
      GX.forEach((x, k) => { for (const sd of [-1, 1]) { const p = new THREE.Mesh(post, gm[k]); p.position.set(-(x + sd * (GW / 2 + 0.45)), (GH + 0.6) / 2 - 0.4, 0); g.add(p); }
        const b = new THREE.Mesh(beam, gm[k]); b.position.set(-x, GH + 0.1, 0); g.add(b); });   // (the group's local +X is the rider's left: -x)
      g.traverse((o) => { o.userData.noCast = true; }); E.scene.add(g); S.gates.push({ s, g, i, done: false }); }
    // ---- buoys along the lane's edges (one instanced draw) and grey-box start and finish arches
    { const bg = new THREE.SphereGeometry(0.55, 8, 5), bm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5 }), N = Math.floor((L + 120) / 24) * 2;
      const im = new THREE.InstancedMesh(bg, bm, N); im.userData.noCast = true; const M = S.M4 = new THREE.Matrix4(); let j = 0; S.buoys = [];
      for (let s = -40; s < L + 80 && j < N; s += 24) for (const sd of [-1, 1]) { P.frame(s, fr); const lat = sd * (LANE + 1.5); S.buoys.push({ s, x: fr.x + fr.rx * lat, z: fr.z + fr.rz * lat, c: new THREE.Color(sd < 0 ? 0xff5a4a : 0xffd23a) }); im.setColorAt(j, S.buoys[S.buoys.length - 1].c); M.makeTranslation(0, -9, 0); im.setMatrixAt(j++, M); }
      im.count = j; im.frustumCulled = false; E.scene.add(im); S.buoyIM = im; }
    for (const [s, c] of [[6, 0x36b5e0], [L, 0xff4d6d]]) { P.frame(s, fr); const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.5 });
      for (const sd of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(1.2, 9, 1.2), m); p.position.set(sd * (LANE + 1), 4, 0); g.add(p); }
      const t = new THREE.Mesh(new THREE.BoxGeometry(LANE * 2 + 3.4, 1.6, 1.2), m); t.position.y = 8.6; g.add(t); g.position.set(fr.x, 0, fr.z); g.rotation.y = fr.yaw; E.scene.add(g); }
    prog(60, 'Fuelling the jet ski…');
    // ---- the jet ski (grey box) and Foxino on it
    const mkSki = (c) => { const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.4 }), d = new THREE.MeshStandardMaterial({ color: 0x2b2b3a, roughness: 0.6 });
      const hull = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.5, 2.9), m); hull.position.y = 0.15; g.add(hull);
      const nose = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.36, 0.8), m); nose.position.set(0, 0.3, 1.55); nose.rotation.x = 0.35; g.add(nose);
      const seat = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.22, 1.1), d); seat.position.set(0, 0.5, -0.35); g.add(seat);
      const bar = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.08, 0.08), d); bar.position.set(0, 0.95, 0.55); g.add(bar); return g; };
    S.ski = new THREE.Group(); E.scene.add(S.ski); S.ski.add(mkSki(0xff7d22));
    try { S.a = await E.makeActor({ gear: 'none' }); S.ski.add(S.a.g); S.a.g.position.set(0, 0.55, -0.3); S.a.g.scale.setScalar(0.85); } catch (e) { console.warn('foxino', e); S.a = null; }
    S.ski.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    S.wake = makeWake(THREE, E.scene, 34, 0.7, 4.2, 0.85);
    // ---- three computer riders (grey boxes): Rob, Bruno and Holly
    S.riders = [['ROB', 0x36b5e0, -5.5], ['BRUNO', 0x8f5bff, 5.5], ['HOLLY', 0x2fd39a, -11]].map(([name, c, x], i) => { const g = mkSki(c); g.traverse((o) => { o.userData.noCast = true; }); E.scene.add(g);
      return { name, g, x0: x, x, s: 0, v: 0, skill: [0.97, 1.0, 0.95][i], wob: hh(i + 3) * 6, wake: makeWake(THREE, E.scene, 22, 0.6, 3.2, 0.6) }; });
    prog(80, 'Waxing the waves…');
    // steering: drag left/right anywhere (the drag carries on from where the last one aimed), or the arrow keys / A D
    const I = S.input, onBtn = (e) => e.target && e.target.closest && e.target.closest('button,.blabel,#card,a,input');
    addEventListener('pointerdown', (e) => { if (onBtn(e)) return; I.on = true; I.px = e.clientX; I.x0 = I.tx != null ? I.tx : S.x; I.tx = I.x0; });
    addEventListener('pointermove', (e) => { if (!I.on) return; const kx = (LANE * 2) / Math.max(260, innerWidth * 0.75); I.tx = I.x0 + (e.clientX - I.px) * kx;
      if (Math.abs(I.tx) > LANE) { I.x0 -= I.tx - Math.sign(I.tx) * LANE; I.tx = Math.sign(I.tx) * LANE; } });
    addEventListener('pointerup', () => { I.on = false; }); addEventListener('pointercancel', () => { I.on = false; });
    const keys = {}; addEventListener('keydown', (e) => { keys[e.key] = 1; }); addEventListener('keyup', (e) => { keys[e.key] = 0; }); I.keys = keys;
    E.drawDist = 400;
    this.reset(E);
  },
  reset(E) {
    Object.assign(S, { s: 0, x: 0, vx: 0, v: 0, vy: 0, air: false, pts: 0, right: 0, phase: 'menu', turboT: 0, splashT: 0, roll: 0, pitch: 0, yawOff: 0, place: 1, streak: 0, jumps: 0, sec: -1 });
    S.input.tx = null; S.y = null; if (S.FA) S.FA.reset(); if (S.wake) S.wake.reset(); for (const r of S.riders) r.wake && r.wake.reset();
    for (const g of S.gates) g.done = false;
    S.riders.forEach((r, i) => { r.s = [3, 1.5, -1][i]; r.x = r.x0; r.v = 0; });
    E.snapCam && E.snapCam();
  },
  menu() { S.phase = 'menu'; },
  async run(E) {
    this.reset(E); S.phase = 'start'; const FA = S.FA;
    E.banner('3', '', 700); await E.wait(0.8); E.banner('2', '', 700); await E.wait(0.8); E.banner('1', '', 700); await E.wait(0.8);
    E.banner('GO!', 'JETSKI', 900); S.phase = 'race'; S.v = 8;
    for (let i = 0; i < NG; i++) {
      const G = S.gates[i];
      await E.until(() => S.s >= G.s - OPEN && FA.ready());
      let r = null;
      FA.ask({ how: HOW, tag: `GATE ${i + 1}/${NG}`, left: () => (G.s - S.s) / OPEN,
        anchors: (out) => { for (let k = 0; k < 3; k++) out[k].copy(this.gatePos(E, G, k, GH + 1.6)); } }).then((x) => { r = x; });
      await E.until(() => S.s >= G.s || (r && !FA.open));
      if (!r) { const k = this.gateAt(S.x); FA.pass(HOW === 'ride' ? k : -1); }   // (ride: the gate he went through; tap/world: passing it unanswered is a miss)
      await E.until(() => r); G.done = true;
      const at = S.ski.position.clone().setY(S.ski.position.y + 1.5);
      if (r.ok) { S.streak++; const add = 100 + 50 * Math.max(0, E.combo - 1); S.pts += add; S.right++; S.turboT = 2 + (S.streak % 3 === 0 ? 1 : 0); E.juice(r, at, `+${add}`); E.shake(0.25);
        for (let j = 0; j < 3; j++) E.spray.emit(at, 14, 0, 1.5, 0, 4, 0.18); }
      else if (!r.cancelled) { S.streak = 0; S.splashT = 1; E.pop('SPLASH!', at, 'bad'); for (let j = 0; j < 3; j++) E.spray.emit(at, 16, 0, 2, 0, 3, 0.2); }
    }
    await E.until(() => S.s >= L);
    S.phase = 'done'; const place = S.place; E.banner('FINISH!', place === 1 ? '1st place!' : `${['', '1st', '2nd', '3rd', '4th'][place]} place`, 1800); E.sfx.cheer && E.sfx.cheer();
    S.pts += [0, 300, 200, 100, 50][place];
    await E.wait(3);
    E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${['', '1st', '2nd', '3rd', '4th'][place]} place · ${S.jumps} jump${S.jumps === 1 ? '' : 's'}` });
  },
  gatePos(E, G, k, y) { const fr = S.path.frame(G.s, {}), x = GX[k]; return new E.THREE.Vector3(fr.x + fr.rx * x, y, fr.z + fr.rz * x); },
  gateAt(x) { let b = -1; GX.forEach((gx, k) => { if (Math.abs(x - gx) < GW / 2 + 0.5) b = k; }); return b; },
  update(E, dt, rdt) {
    if (!S.ski || !S.path) return; const { THREE } = E, P = S.path, I = S.input, t = E.T, FA = S.FA;
    // the sea: its swell grows section by section (the storm at the end); the same amp lifts the water and the craft
    const sec = secOf(S.s); S.amp += ((S.phase === 'menu' || S.phase === 'start' ? 0.35 : SECTIONS[sec].amp) - S.amp) * (1 - Math.exp(-0.5 * rdt));
    S.waterU.uT.value = t; S.waterU.uAmp.value = S.amp; S.water.material.color.lerp(new THREE.Color(SECTIONS[sec].col), 1 - Math.exp(-rdt));
    if (S.phase === 'race' && sec !== S.sec) { S.sec = sec; if (!FA.open) E.banner(SECTIONS[sec].name, SECTIONS[sec].hint, 1200); }
    if (S.phase === 'race' || S.phase === 'done') {
      S.turboT = Math.max(0, S.turboT - dt); S.splashT = Math.max(0, S.splashT - dt);
      const cruise = S.phase === 'done' ? 9 : S.turboT > 0 ? V_TURBO : V_CRUISE;
      S.v += (cruise - S.v) * (1 - Math.exp(-(S.turboT > 0 ? 2.5 : 0.9) * dt)); S.s += S.v * dt;
      // where he wants to be: the finger / keys, or (tests) the bot's gate
      let tx = S.x; const K = I.keys || {}, kx = (K.ArrowRight || K.d || K.D ? 1 : 0) - (K.ArrowLeft || K.a || K.A ? 1 : 0);
      if (I.on && I.tx != null) tx = I.tx; else if (kx) { tx = S.x + kx * 14 * dt * 2; I.tx = null; }
      const G = S.gates.find((g) => !g.done && g.s - S.s > -2);
      if (BOT && S.phase === 'race') { const k = FA.botPick(); tx = G && G.s - S.s < OPEN + 20 && k >= 0 ? GX[k] : 3 * Math.sin(S.s * 0.02); }
      // the gate assist: in the last 22 m he is drawn into the gate nearest where he is heading (never onto a post), gently
      if (G && G.s - S.s < 22 && G.s - S.s > 0) { const a = 1 - sstep(4, 22, G.s - S.s); let b = 0; GX.forEach((gx, k) => { if (Math.abs(gx - tx) < Math.abs(GX[b] - tx)) b = k; }); tx += (GX[b] - tx) * a * 0.85; }
      tx = cl(tx, -LANE, LANE);
      const w = 4.2, sub = Math.max(1, Math.ceil(dt / 0.012)), h = dt / sub;
      for (let j = 0; j < sub; j++) { S.vx += (w * w * (tx - S.x) - 2 * w * S.vx) * h; S.vx = cl(S.vx, -16, 16); S.x += S.vx * h; }
    } else { S.s = 0; S.x = 0; }
    this.place(E, rdt, t);
    this.rivals(E, dt, rdt, t);
    this.cull();
    if (S.phase === 'race') { E.hud(`${['', '1st', '2nd', '3rd', '4th'][S.place]}`, `${S.pts} pts · JETSKI`); E.progress(S.s / L); }
    else if (S.phase !== 'done') E.hud('', 'JETSKI');
    FA.update(rdt);
    this.camera(E, rdt);
  },
  // the craft on the wave: it floats at the surface's height and leans with its slope; off a crest that drops faster than gravity it flies
  place(E, rdt, t) {
    const P = S.path, fr = P.frame(S.s, {}), p = S.ski.position, A = S.amp;
    const wx = fr.x + fr.rx * S.x, wz = fr.z + fr.rz * S.x, hs = waveH(wx, wz, t, A);
    if (S.y == null) { S.y = hs; S.vy = 0; }
    const g = 21; S.vy -= g * rdt; let y = S.y + S.vy * rdt;
    if (y <= hs) { const was = S.air; const vSurf = (hs - (S.hsPrev ?? hs)) / Math.max(1e-3, rdt); y = hs; S.vy = Math.max(vSurf, 0); S.air = false;
      if (was && S.airT > 0.45) { S.jumps++; E.spray.emit(p, 18, 0, 2.2, 0, 3.5, 0.2); E.shake(0.18); } S.airT = 0; }
    else { if (!S.air && y - hs > 0.12) S.air = true; if (S.air) S.airT = (S.airT || 0) + rdt; }
    S.y = y; S.hsPrev = hs;
    p.set(wx, y - 0.05, wz);
    // lean: the slope under it (front-back and side-to-side) plus the bank of the turn; smoothed, and frozen-ish in the air
    const d = 1.1, hf = waveH(wx + fr.fx * d, wz + fr.fz * d, t, A), hb = waveH(wx - fr.fx * d, wz - fr.fz * d, t, A), hl = waveH(wx - fr.rx * 0.6, wz - fr.rz * 0.6, t, A), hr = waveH(wx + fr.rx * 0.6, wz + fr.rz * 0.6, t, A);
    const k = 1 - Math.exp(-(S.air ? 1.5 : 8) * rdt);
    S.pitch += (cl(-Math.atan2(hf - hb, 2 * d), -0.5, 0.5) + (S.air ? -0.12 : 0) - S.pitch) * k;
    S.roll += (cl(Math.atan2(hr - hl, 1.2) * 0.8 - S.vx * 0.045, -0.7, 0.7) - S.roll) * k;
    S.yawOff += (cl(-S.vx * 0.02, -0.3, 0.3) - S.yawOff) * (1 - Math.exp(-6 * rdt));
    S.ski.rotation.order = 'YXZ'; S.ski.rotation.set(S.pitch, fr.yaw - S.yawOff, S.roll);
    // the wake and spray start at the craft (the wake rides the same waves and fades as it spreads)
    const hAt = (x, z) => waveH(x, z, t, A), race = S.phase === 'race' || S.phase === 'done';
    S.wake.update(t, wx - fr.fx * 1.4, wz - fr.fz * 1.4, fr.rx, fr.rz, race && !S.air ? (S.turboT > 0 ? 1.25 : 1) : 0, hAt);
    if (S.phase === 'race' && !S.air && rdt > 0.002) { const back = new E.THREE.Vector3(wx - fr.fx * 1.6, hs + 0.1, wz - fr.fz * 1.6);
      if (Math.random() < (S.turboT > 0 ? 0.9 : 0.45)) E.spray.emit(back, S.turboT > 0 ? 3 : 1, 0, 0.6, 0, S.turboT > 0 ? 2.2 : 1.2, 0.12); }
    if (S.a) { S.a.pose(this.pose(t), 10, rdt); S.a.update(); }
  },
  pose(t) {
    const p = { y: 0, tail: 0 }; for (const j of ['hips', 'spine', 'neck', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'ankleL', 'legR', 'kneeR', 'ankleR']) p[j] = [0, 0, 0];
    p.legL = [-1.2, 0, 0.25]; p.legR = [-1.2, 0, -0.25]; p.kneeL = [1.5, 0, 0]; p.kneeR = [1.5, 0, 0];
    p.spine = [0.35, 0, S.roll * 0.3]; p.head = [-0.25 + 0.03 * Math.sin(t * 3), 0, -S.roll * 0.4];
    p.armL = [-1.0, 0, 0.35]; p.armR = [-1.0, 0, -0.35]; p.elbowL = [-0.6, 0, 0]; p.elbowR = [-0.6, 0, 0];
    p.y = -0.35; return p;
  },
  // the computer riders: on the same water, near his pace (a little rubber band), weaving, through a gate of their own
  rivals(E, dt, rdt, t) {
    const P = S.path, fr = {}, race = S.phase === 'race' || S.phase === 'done';
    let ahead = 0;
    for (const r of S.riders) {
      if (race) { const gapM = r.s - S.s, want = (V_CRUISE + 1.2) * r.skill + cl(-gapM * 0.05, -2.5, 2.5) + Math.sin(t * 0.3 + r.wob) * 1.2; r.v += (want - r.v) * (1 - Math.exp(-0.8 * dt)); if (r.s < L + 60) r.s += r.v * dt; }
      const G = S.gates.find((g) => g.s > r.s - 1); r.x += ((G && G.s - r.s < 60 ? GX[Math.floor(hh(G.i + r.wob) * 3)] : r.x0 + 3 * Math.sin(r.s * 0.03 + r.wob)) - r.x) * (1 - Math.exp(-1.5 * dt));
      P.frame(r.s, fr); const wx = fr.x + fr.rx * r.x, wz = fr.z + fr.rz * r.x, hs = waveH(wx, wz, t, S.amp);
      r.g.position.set(wx, hs - 0.05, wz); r.wake.update(t, wx - fr.fx * 1.4, wz - fr.fz * 1.4, fr.rx, fr.rz, race ? 1 : 0, (x, z) => waveH(x, z, t, S.amp)); r.g.rotation.order = 'YXZ'; r.g.rotation.set(-Math.atan2(waveH(wx + fr.fx, wz + fr.fz, t, S.amp) - waveH(wx - fr.fx, wz - fr.fz, t, S.amp), 2), fr.yaw, Math.sin(t * 1.3 + r.wob) * 0.12);
      if (r.s > S.s) ahead++;
    }
    if (S.phase === 'race') S.place = ahead + 1;
  },
  cull() {
    for (const g of S.gates) g.g.visible = g.s > S.s - 12 && g.s < S.s + 360;
    if (S.buoyIM) { const M = S.M4, im = S.buoyIM; let j = 0; for (const b of S.buoys) { if (b.s < S.s - 30 || b.s > S.s + 300) continue; M.makeTranslation(b.x, waveH(b.x, b.z, S.waterU.uT.value, S.amp), b.z); im.setMatrixAt(j, M); im.setColorAt(j++, b.c); }
      im.count = j; im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; }   // (only the ~28 near ones are drawn, bobbing on the same waves)
  },
  camera(E, rdt) {
    const { THREE } = E, P = S.path, portrait = innerHeight > innerWidth, p = S.ski.position;
    if (S.phase === 'menu' || S.phase === 'start') { const ang = E.T * 0.25 + 2.4; E.cam(new THREE.Vector3(p.x + Math.sin(ang) * 7, p.y + 2.2, p.z + Math.cos(ang) * 7), p.clone().setY(p.y + 0.8), 3, 52); E.focusAt = p; E.focus = 7;
      S.water.position.set(p.x, 0, p.z); S.water.rotation.y = 0; return; }
    const c = P.frame(S.s - 7.5, {}), f = P.frame(S.s + 16, {}), lat = S.x * 0.85, fov = (portrait ? 68 : 58) + (S.turboT > 0 ? 7 : 0);
    const pos = new THREE.Vector3(c.x + c.rx * lat, Math.max(p.y, 0) + 3.1, c.z + c.rz * lat), look = new THREE.Vector3(f.x + f.rx * S.x * 0.6, (portrait ? 1.6 : 1.0), f.z + f.rz * S.x * 0.6);
    E.cam(pos, look, 6, fov); E.focusAt = p; E.focus = p.distanceTo(E.camera.position);
    // the water patch rides with the camera, turned to the course: most of it ahead
    const cr = P.frame(S.s, {}); S.water.position.set(E.camera.position.x, 0, E.camera.position.z); S.water.rotation.y = cr.yaw;
  },
};

// the white wake: a ribbon through the craft's last ~1.6 s of positions at the stern, lying on the waves, widening and fading as it ages (one draw, 2×N triangles)
function makeWake(THREE, scene, N, w0, w1, a0, life = 1.6) {
  const pos = new Float32Array(N * 6), col = new Float32Array(N * 8).fill(1), idx = [], H = [];
  for (let i = 0; i < N - 1; i++) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 4)); g.setIndex(idx);
  const uv = new Float32Array(N * 4); for (let i = 0; i < N; i++) uv.set([0, i * 0.18, 1, i * 0.18], i * 4); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  const m = new THREE.MeshBasicMaterial({ map: foamTex(THREE), vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.userData.noCast = true; mesh.renderOrder = 1; scene.add(mesh); let vOff = 0;
  return { mesh, reset() { H.length = 0; },
    update(t, x, z, rx, rz, on, hAt) {
      const add = !H.length || H.length < 2 || Math.hypot(x - H[1].x, z - H[1].z) > 0.9, head = { x, z, rx, rz, on, t, id: add ? ++vOff : H[0].id };
      if (add) H.unshift(head); else H[0] = head;   // (the head follows the stern; a new point every 0.9 m; each point keeps its own texture row, so the foam stays put on the water)
      if (H.length > N) H.length = N;
      for (let i = 0; i < N; i++) { const h = H[Math.min(i, H.length - 1)], age = Math.min(1, (t - h.t) / life), w = (w0 + (w1 - w0) * Math.sqrt(age)) / 2, y = hAt(h.x, h.z) + 0.05;
        const al = i < H.length ? a0 * Math.min(1, h.on) * Math.pow(1 - age, 1.6) * (i === 0 ? 0.4 : 1) : 0, wk = w * Math.min(1.3, h.on || 1);
        pos.set([h.x - h.rx * wk, y, h.z - h.rz * wk, h.x + h.rx * wk, y, h.z + h.rz * wk], i * 6); col[i * 8 + 3] = al; col[i * 8 + 7] = al; uv[i * 4 + 1] = uv[i * 4 + 3] = h.id * 0.12; }
      g.attributes.position.needsUpdate = true; g.attributes.color.needsUpdate = true; g.attributes.uv.needsUpdate = true; } };
}
// the wake's foam: white blobs, densest along the middle and the two edges (the V of a wake), soft sides; tiles along the ribbon
let FOAM = null;
function foamTex(THREE) {
  if (FOAM) return FOAM; const c = document.createElement('canvas'); c.width = 64; c.height = 128; const g = c.getContext('2d'); g.clearRect(0, 0, 64, 128);
  for (let i = 0; i < 260; i++) { const u = Math.random(), x = u * 64, edge = Math.max(Math.exp(-((u - 0.5) ** 2) / 0.012), 0.8 * Math.exp(-((u - 0.12) ** 2) / 0.004), 0.8 * Math.exp(-((u - 0.88) ** 2) / 0.004));
    if (Math.random() > edge * 0.9 + 0.1) continue; const y = Math.random() * 128, r = 2 + Math.random() * 5; g.fillStyle = `rgba(255,255,255,${0.35 + 0.5 * Math.random()})`;
    for (const dy of [-128, 0, 128]) { g.beginPath(); g.arc(x, y + dy, r, 0, 6.283); g.fill(); } }
  FOAM = new THREE.CanvasTexture(c); FOAM.wrapT = THREE.RepeatWrapping; FOAM.colorSpace = THREE.SRGBColorSpace; return FOAM;
}
