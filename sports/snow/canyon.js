// CANYON FLIGHT (2026-12-15, Michal: "start working on a game about flying a plane through canyon"). Foxino flies a little propeller plane
// down a winding desert canyon. Drag (or the arrow keys) to steer: left/right and up/down. Gold rings hang in arcs that show the good line.
// Ten times a rock wall blocks the canyon with three arches; the word bubbles sit in the arches: tap the right word and he flies through
// that arch (right = a golden arch, a speed boost and points that grow with the streak; wrong = a bumpy, slow pass). The walls never crash
// him: too close and he bounces softly back. Built in the style guide's look (mood.js: a warm desert mood, a gradient sky with flat
// ridges, fog in the horizon colour); the canyon is banded sandstone in flat colours (one shared material, vertex colours).
// The plane: models/canyon-plane.glb when it is there (Blender lane A), else a toy plane made here.

const PLANE_GLB = 'models/canyon-plane.glb?v=1';   // (2026-12-15: Blender lane A's plane, 8.7k triangles; the toy plane below only if it fails to load)
const L = 1400, STEP = 2, N = L / STEP + 60, GATES = Array.from({ length: 10 }, (_, i) => 170 + i * 120), ARCH_W = 7.5, ARCH_H = 7, ARCH_Y = 8;
const S = { s: 0, ox: 0, oy: 9, vx: 0, vy: 0, v: 0, pts: 0, rings: 0, right: 0, phase: 'menu', asking: -1, auto: null, boostT: 0, bumpT: 0, wob: 0,
  plane: null, prop: null, a: null, chunks: [], ringObjs: [], gates: [], input: { x: 0, y: 0, on: false, px: 0, py: 0, kx: 0, ky: 0 }, roll: 0, pitch: 0, yawOff: 0, shotT: 0, path: null };
export const _S = S;
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const hh = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const vn = (x) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return hh(i) + (hh(i + 1) - hh(i)) * u; };

// ---------- the canyon's line: a winding river valley, sampled every metre ----------
function makePath() {
  const n = L + 400, X = new Float32Array(n), Z = new Float32Array(n), YAW = new Float32Array(n), F = new Float32Array(n), W = new Float32Array(n), H = new Float32Array(n);
  let x = 0, z = 0;
  for (let i = 0; i < n; i++) {
    const s = i - 60;   // (a little canyon behind the start too)
    const yaw = 0.55 * Math.sin(s * 0.0062) + 0.3 * Math.sin(s * 0.0145 + 1.3) + 0.12 * Math.sin(s * 0.031 + 4.0);
    YAW[i] = yaw; X[i] = x; Z[i] = z; x += Math.sin(yaw); z += Math.cos(yaw);
    F[i] = -0.012 * s + 2.2 * Math.sin(s * 0.009);   // (the river falls gently)
    // the half-width at the river: narrower before each gate (the wall spans it), wide bends between
    let w = 15 + 5 * vn(s * 0.012 + 3); for (const g of GATES) w -= 3 * (1 - sstep(10, 40, Math.abs(s - g)));
    W[i] = w; H[i] = 34 + 22 * vn(s * 0.008 + 11);
  }
  const at = (s, k) => { const u = cl(s + 60, 0, n - 1.001), i = Math.floor(u), f = u - i; return k[i] + (k[i + 1] - k[i]) * f; };
  return { at, X, Y: F, YAW, W, H,
    frame(s, o) { o.x = at(s, X); o.z = at(s, Z); o.yaw = at(s, YAW); o.f = at(s, F); o.w = at(s, W); o.h = at(s, H);
      o.fx = Math.sin(o.yaw); o.fz = Math.cos(o.yaw); o.rx = -o.fz; o.rz = o.fx; return o; } };   // (r: the screen-right of a camera looking along f)
}
// the walls' profile (lateral metres beyond the river edge, height): stepped sandstone terraces, each band its own flat colour
const PROF = [[0, -1], [0.6, 0], [1.2, 5], [3.4, 6.2], [4.2, 14], [7.2, 15.4], [8.2, 25], [10.8, 26.2], [11.6, 1], [32, 1.04]];   // (the last two: the top, as a share of the canyon's height)
const BAND = [0xd99a62, 0xc7643f, 0xe9a26a, 0xd0704a, 0xf2bf86, 0xb9553b, 0xe5935d, 0xc25d3e, 0xf0c690];
function wallY(p, k, side) {   // height of profile point k (metres above the river)
  const [, hgt] = PROF[k]; return hgt <= 1.05 && k >= PROF.length - 2 ? p.h * hgt : hgt;
}

export default {
  id: 'canyon', blurb: 'Fly through the canyon! Drag to steer, catch the rings, tap the right word to fly through its arch.',
  look2: true, mood: 'canyon', moodSeed: 3.3,
  light: { sunDir: [-0.45, 0.75, 0.5], fog: [70, 360], env: 0.5, flakes: 0 },
  bestShown: (s) => `${s} points`, bestKey: 'canyon1',
  async build(E, prog) {
    const { THREE } = E; S.path = makePath(); const P = S.path, fr = {}, fr2 = {};
    // ---- the canyon: one mesh per 60 m (vertex colours, one material), the river, the sandy banks
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, metalness: 0, envMapIntensity: 0.25 });
    const water = new THREE.MeshStandardMaterial({ color: 0x3aa6d6, roughness: 0.42, metalness: 0, envMapIntensity: 0.6 });   // (no white sun smear: a soft sheen)
    const col = new THREE.Color(), CH = 60;
    for (let c0 = -60; c0 < L + 200; c0 += CH) {
      const pos = [], cols = [], wpos = [];
      const quad = (a, b, c, d, cc) => { pos.push(...a, ...b, ...c, ...a, ...c, ...d); col.setHex(cc); for (let k = 0; k < 6; k++) cols.push(col.r, col.g, col.b); };
      for (let s = c0; s < c0 + CH - 0.01; s += STEP) {
        P.frame(s, fr); P.frame(s + STEP, fr2);
        for (const side of [-1, 1]) {
          const pt = (F, k) => { const wig = 2.2 * (vn((s + (F === fr2 ? STEP : 0)) * 0.05 + side * 7.3 + k * 0.7) - 0.5) + 1.4 * (vn((s + (F === fr2 ? STEP : 0)) * 0.017 + side * 3.1) - 0.5) * 2;
            const lat = side * (F.w + PROF[k][0] + (k > 0 ? wig : 0)); return [F.x + F.rx * lat, F.f + wallY(F, k, side), F.z + F.rz * lat]; };
          for (let k = 0; k < PROF.length - 1; k++) {
            const a = pt(fr, k), b = pt(fr2, k), c = pt(fr2, k + 1), d = pt(fr, k + 1), tint = BAND[(k + Math.floor(vn(s * 0.02 + side) * 2)) % BAND.length];
            if (side < 0) quad(a, b, c, d, tint); else quad(a, d, c, b, tint);   // (faces turned to the river)
          }
        }
        // the river (one strip) and its sandy banks
        const bank = (F, sd, o) => [F.x + F.rx * sd * (F.w + o), F.f - 0.6 + (o > 0 ? 0.55 : 0), F.z + F.rz * sd * (F.w + o)];
        const l0 = [fr.x - fr.rx * (fr.w - 2.2), fr.f - 0.55, fr.z - fr.rz * (fr.w - 2.2)], r0 = [fr.x + fr.rx * (fr.w - 2.2), fr.f - 0.55, fr.z + fr.rz * (fr.w - 2.2)];
        const l1 = [fr2.x - fr2.rx * (fr2.w - 2.2), fr2.f - 0.55, fr2.z - fr2.rz * (fr2.w - 2.2)], r1 = [fr2.x + fr2.rx * (fr2.w - 2.2), fr2.f - 0.55, fr2.z + fr2.rz * (fr2.w - 2.2)];
        wpos.push(...l0, ...r1, ...l1, ...l0, ...r0, ...r1);   // (facing up)
        for (const sd of [-1, 1]) { const a = [fr.x + fr.rx * sd * (fr.w - 2.8), fr.f - 0.7, fr.z + fr.rz * sd * (fr.w - 2.8)], b = [fr2.x + fr2.rx * sd * (fr2.w - 2.8), fr2.f - 0.7, fr2.z + fr2.rz * sd * (fr2.w - 2.8)], c = bank(fr2, sd, 0.8), d = bank(fr, sd, 0.8);
          if (sd < 0) quad(a, b, c, d, 0xf0cf98); else quad(a, d, c, b, 0xf0cf98); }
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); g.computeVertexNormals(); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.userData.noCast = true; E.scene.add(m);
      const gw = new THREE.BufferGeometry(); gw.setAttribute('position', new THREE.Float32BufferAttribute(wpos, 3)); gw.computeVertexNormals(); gw.computeBoundingSphere();
      const w = new THREE.Mesh(gw, water); w.receiveShadow = true; w.userData.noCast = true; E.scene.add(w);
      S.chunks.push({ s0: c0, s1: c0 + CH, m, w });
    }
    prog(40, 'Building the rock arches…');
    // ---- the gates: a sandstone wall across the canyon with three arches (left, middle, right)
    const rock = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.82, envMapIntensity: 0.25 });
    GATES.forEach((gs, gi) => {
      P.frame(gs, fr); const parts = [], T = 7, span = fr.w + 9, xs = [-(ARCH_W + 3.2), 0, ARCH_W + 3.2];
      const box = (x0, x1, y0, y1, c) => { const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, T, 1, 1, 1).toNonIndexed(); g.translate((x0 + x1) / 2, (y0 + y1) / 2, 0); col.setHex(c); const C = []; for (let i = 0; i < g.attributes.position.count; i++) C.push(col.r, col.g, col.b); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.deleteAttribute('uv'); parts.push(g); };
      const top = ARCH_Y + ARCH_H / 2, bot = ARCH_Y - ARCH_H / 2, H2 = Math.min(fr.h, 30);
      box(-span, span, -2, bot, 0xc7643f); box(-span, span, top + 3.5, H2, 0xd99a62); box(-span, span, top, top + 3.5, 0xf2bf86);   // the base, the top, a pale band over the arches
      const edges = [-span, ...xs.flatMap((x) => [x - ARCH_W / 2, x + ARCH_W / 2]), span];
      for (let k = 0; k < edges.length; k += 2) box(edges[k], edges[k + 1], bot, top, 0xe9a26a);   // the pillars between the arches
      // round arch tops: a half-ring of blocks in each opening
      for (const x of xs) for (let k = 0; k < 7; k++) { const a0 = Math.PI * k / 7, a1 = Math.PI * (k + 1) / 7, r = ARCH_W / 2; for (const sd of [-1, 1]) { void sd; }
        const yA = top - r * 0.55 * Math.sin((a0 + a1) / 2) * 0 , xa = x + Math.cos(a0) * r, xb = x + Math.cos(a1) * r, ya = top - 0.01 - (r * 0.5) * (1 - Math.sin(a0)), yb = top - 0.01 - (r * 0.5) * (1 - Math.sin(a1)); void yA;
        const xl = Math.min(xa, xb), xr = Math.max(xa, xb), yl = Math.min(ya, yb); if (yl < top - 0.05) box(xl, xr, yl, top, 0xe9a26a); }
      const g = mergeGeos(THREE, parts); g.computeVertexNormals();
      const m = new THREE.Mesh(g, rock); m.position.set(fr.x, fr.f, fr.z); m.rotation.y = fr.yaw; m.castShadow = true; m.receiveShadow = true; E.scene.add(m);
      // the glow inside each arch (shown after an answer: gold = right, grey = wrong); at -x: the wall's local +X is the flight's left, xs[k] counts to the right
      const glows = xs.map((x) => { const gm = new THREE.Mesh(new THREE.TorusGeometry(ARCH_W / 2 - 0.2, 0.35, 8, 28, Math.PI), new THREE.MeshBasicMaterial({ color: 0xffd34a, transparent: true, opacity: 0, toneMapped: false, depthWrite: false })); gm.position.set(-x, top - ARCH_W * 0.25, -T / 2 - 0.05); gm.scale.y = 0.5; m.add(gm); return gm; });
      S.gates.push({ s: gs, m, xs, glows, done: false });
    });
    prog(55, 'Hanging the rings…');
    // ---- the rings: arcs of gold rings between the gates (they show the good line)
    const ringG = new THREE.TorusGeometry(1.5, 0.22, 6, 20), ringM = new THREE.MeshStandardMaterial({ color: 0xffc928, emissive: 0xff9a00, emissiveIntensity: 0.55, metalness: 0.6, roughness: 0.3 });
    const starts = [40, ...GATES.map((g) => g + 25)];
    starts.forEach((s0, k) => { const end = (GATES[k] ?? L - 40) - 55, n = Math.floor((end - s0) / 10); const side = k % 2 ? 1 : -1, amp = 5 + 3 * hh(k + 1);
      for (let i = 0; i <= n; i++) { const s = s0 + i * 10, u = i / Math.max(1, n); P.frame(s, fr); const ox = side * amp * Math.sin(u * Math.PI * 2), oy = 8 + 4 * Math.sin(u * Math.PI) * (k % 3 === 2 ? -0.6 : 1);
        const r = new THREE.Mesh(ringG, ringM); r.position.set(fr.x + fr.rx * ox, fr.f + oy, fr.z + fr.rz * ox); r.rotation.y = fr.yaw; r.userData = { s, ox, oy, got: false, noCast: true }; E.scene.add(r); S.ringObjs.push(r); } });   // (noCast: no shadows from the rings, they would double their triangles)
    // ---- start and finish arches (the snow kit's gate with a banner)
    for (const [s, txt, c] of [[8, 'CANYON FLIGHT', '#36b5e0'], [L, 'FINISH', '#ff4d6d']]) { try { P.frame(s, fr); const gt = E.prop('Gate'); gt.scale.set(fr.w * 2 + 6, 15, 3); gt.position.set(fr.x, fr.f - 0.6, fr.z); gt.rotation.y = fr.yaw;
      gt.traverse((o) => { if (o.isMesh && o.material.name === 'Banner') o.material = E.bannerMaterial(txt, c); }); E.scene.add(gt); } catch (e) { console.warn('gate', e); } }
    prog(70, 'Fuelling the plane…');
    // ---- the plane and Foxino
    S.plane = new THREE.Group(); E.scene.add(S.plane);
    let seat = new THREE.Vector3(0, 0.42, -0.3);
    try { if (!PLANE_GLB) throw 0; const g = await E.loadGLB(PLANE_GLB); const root = g.scene; S.plane.add(root);
      root.updateMatrixWorld(true); S.surf = {};
      root.traverse((o) => { if (o.isMesh) { o.castShadow = o.name === 'SM_Plane_Body'; if (!o.castShadow) o.userData.noCast = true; } if (o.name === 'SM_Plane_Prop') S.prop = o; if (/^SM_Plane_(Aileron[LR]|Rudder|Elevator)$/.test(o.name)) S.surf[o.name.slice(9)] = o; if (o.name === 'Seat') seat = o.getWorldPosition(new THREE.Vector3()); }); }
    catch (e) { const t = toyPlane(THREE); S.plane.add(t.g); S.prop = t.prop; }
    S.a = await E.makeActor({ gear: 'none' }); S.plane.add(S.a.g); S.a.g.position.copy(seat); S.a.g.scale.setScalar(0.92);
    S.a.g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    // steering: drag anywhere (left/right, up/down), or the arrow keys / WASD
    const I = S.input, onBtn = (e) => e.target && e.target.closest && e.target.closest('button,.blabel,#card,a,input');
    addEventListener('pointerdown', (e) => { if (onBtn(e)) return; I.on = true; I.px = e.clientX; I.py = e.clientY; I.x0 = S.ox; I.y0 = S.oy; });
    addEventListener('pointermove', (e) => { if (!I.on) return; const k = 34 / Math.max(320, Math.min(innerWidth, innerHeight)); I.tx = I.x0 + (e.clientX - I.px) * k * 1.25; I.ty = I.y0 - (e.clientY - I.py) * k; });
    addEventListener('pointerup', () => { I.on = false; }); addEventListener('pointercancel', () => { I.on = false; });
    const keys = {}; addEventListener('keydown', (e) => { keys[e.key] = 1; }); addEventListener('keyup', (e) => { keys[e.key] = 0; });
    I.keys = keys; E.drawDist = 330;
    { const k = document.querySelector('#start .kicker'); if (k) k.textContent = 'FOXINO SPORTS'; }
    this.reset(E);
  },
  reset(E) {
    Object.assign(S, { s: 0, ox: 0, oy: 9, vx: 0, vy: 0, v: 0, pts: 0, rings: 0, right: 0, phase: 'menu', asking: -1, auto: null, boostT: 0, bumpT: 0, wob: 0, roll: 0, pitch: 0, yawOff: 0, shotT: 0 });
    S.input.tx = null; S.input.ty = null;
    for (const r of S.ringObjs) { r.userData.got = false; r.visible = true; r.scale.setScalar(1); }
    for (const g of S.gates) { g.done = false; g.glows.forEach((m) => { m.material.opacity = 0; }); }
    E.snapCam && E.snapCam();
  },
  menu() { S.phase = 'menu'; },
  async run(E) {
    this.reset(E); S.phase = 'start';
    E.banner('3', '', 700); await E.wait(0.8); E.banner('2', '', 700); await E.wait(0.8); E.banner('1', '', 700); await E.wait(0.8);
    E.banner('FLY!', 'CANYON FLIGHT', 900); S.phase = 'fly'; S.v = 16;
    for (let i = 0; i < GATES.length; i++) {
      const G = S.gates[i];
      await E.until(() => S.s >= G.s - 78);
      S.asking = i; let late = false;
      E.until(() => { if (S.asking !== i) return true; if (S.s >= G.s - 14) { late = true; E.cancelAsk(); return true; } return false; });
      const r = await E.ask({ who: `ARCH ${i + 1} OF ${GATES.length}`, num: `${S.pts} pts`, size: 1.15, slow: 0.16, note: 'Tap the right word: fly through its arch!',
        anchors: (out) => { for (let k = 0; k < 3; k++) out[k].copy(this.archPos(E, G, k)); } });
      S.asking = -1;
      const k = late || r.skipped ? 1 : r.ok ? r.q.correct : r.k; S.auto = { gate: G, k, ok: !!r.ok && !late };
      await E.until(() => S.s >= G.s + 4);
      G.done = true; G.glows[k].material.color.setHex(S.auto.ok ? 0xffd34a : 0x9aa2b8); G.glows[k].material.opacity = 0.95;
      const at = S.plane.position.clone().add(THREE_V(E, 0, 2, 0));
      if (S.auto.ok) { E.combo = E.combo || 0; const add = 100 + 50 * Math.max(0, E.combo - 1); S.pts += add; S.right++; S.boostT = 2.2; E.juice(r, at, `+${add}`); E.shake(0.25); for (let j = 0; j < 4; j++) E.spray.emit(at, 14, 0, 1.5, 0, 4, 0.18); }
      else { S.bumpT = 2.2; S.wob = 1.4; E.juice(late ? { ok: false, skipped: true, q: r.q } : r, at, late ? 'too late!' : 'bumpy arch'); }
      S.auto = null; S.shotT = 0;
    }
    await E.until(() => S.s >= L);
    S.phase = 'done'; E.banner('FINISH!', `${S.pts} points`, 1800); E.cine(true); E.sfx.cheer && E.sfx.cheer();
    await E.wait(3.2); E.cine(false);
    E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${S.right} of ${GATES.length} arches · ${S.rings} rings` });
  },
  archPos(E, G, k) { const fr = S.path.frame(G.s - 3.6, {}); const x = G.xs[k]; return new E.THREE.Vector3(fr.x + fr.rx * x, fr.f + ARCH_Y - 0.4, fr.z + fr.rz * x); },
  update(E, dt, rdt) {
    if (!S.plane || !S.path) return; const { THREE } = E, P = S.path, fr = P.frame(Math.max(-40, S.s), {}), I = S.input, t = E.T;
    if (S.phase === 'menu' || S.phase === 'start') {   // the plane hovers at the start, the camera circles it
      S.s = 0; S.ox = 0; S.oy = 9; this.place(E, P.frame(0, {}), rdt, t);
      const p = S.plane.position, ang = t * 0.2 + 2.2; E.cam(new THREE.Vector3(p.x + Math.sin(ang) * 9, p.y + 2.5, p.z + Math.cos(ang) * 9), p.clone(), 3, 50); E.focusAt = p; E.focus = 9;
      E.hud('0', 'CANYON FLIGHT'); return;
    }
    // speed: cruise, boost after a right arch, slower after a bumpy one
    S.boostT = Math.max(0, S.boostT - dt); S.bumpT = Math.max(0, S.bumpT - dt); S.wob = Math.max(0, S.wob - dt);
    const cruise = S.phase === 'done' ? 14 : 20 + Math.min(6, S.right * 0.6) + (S.boostT > 0 ? 9 : 0) - (S.bumpT > 0 ? 6 : 0);
    S.v += (cruise - S.v) * (1 - Math.exp(-1.6 * dt)); S.s += S.v * dt;
    // where he wants to be: the finger / keys, the autopilot through the chosen arch, or (tests) the next ring
    const hw = Math.max(4, fr.w + 2.2 - 3.2 + Math.max(0, S.oy - 5) * 0.32);   // (the canyon widens with height: the terraces)
    let tx = S.ox, ty = S.oy;
    const K = I.keys || {}; const kx = (K.ArrowRight || K.d || K.D ? 1 : 0) - (K.ArrowLeft || K.a || K.A ? 1 : 0), ky = (K.ArrowUp || K.w || K.W ? 1 : 0) - (K.ArrowDown || K.s || K.S ? 1 : 0);
    if (I.on && I.tx != null) { tx = I.tx; ty = I.ty; } else if (kx || ky) { tx = S.ox + kx * 9 * dt * 2; ty = S.oy + ky * 7 * dt * 2; }
    if (/[?&]bot=/.test(location.search) && S.phase === 'fly') { const nx = S.ringObjs.find((r) => !r.userData.got && r.userData.s > S.s + 2); if (nx) { tx = nx.userData.ox; ty = nx.userData.oy; } }
    const G = S.auto ? S.auto.gate : S.gates.find((g) => !g.done && g.s - S.s < 40 && g.s - S.s > -4);
    if (S.auto) { tx = G.xs[S.auto.k]; ty = ARCH_Y - 0.6; }
    else if (G && S.asking < 0) { const best = G.xs.reduce((b, x) => (Math.abs(x - S.ox) < Math.abs(b - S.ox) ? x : b), 0); if (G.s - S.s < 26) { tx = best; ty = ARCH_Y - 0.6; } }   // (never into the wall: he lines up with the nearest arch)
    else if (S.asking >= 0) { tx = 0; ty = ARCH_Y; }
    // soft walls: past the edge he is pushed back with a little wobble (no crash)
    if (Math.abs(tx) > hw) { if (Math.abs(S.ox) > hw - 0.4 && S.wob < 0.2) { S.wob = 0.6; E.shake(0.15); } tx = Math.sign(tx) * hw; }
    ty = cl(ty, 3.2, Math.min(24, fr.h - 4));
    if (I.on) { I.tx = cl(I.tx, -hw - 1, hw + 1); I.ty = cl(I.ty, 2, 26); }
    const px = S.ox, py = S.oy, kk = S.auto ? 3.2 : 4.2;
    S.ox += (tx - S.ox) * (1 - Math.exp(-kk * dt)); S.oy += (ty - S.oy) * (1 - Math.exp(-kk * 0.8 * dt));
    S.vx = (S.ox - px) / Math.max(1e-4, dt); S.vy = (S.oy - py) / Math.max(1e-4, dt);
    this.place(E, P.frame(S.s, fr), rdt, t);
    // the rings: caught when he passes close to the centre
    for (const r of S.ringObjs) { const u = r.userData; if (!r.visible) continue; r.rotation.z += rdt * 0.8;
      if (u.got) { r.scale.multiplyScalar(1 + rdt * 4); r.material.opacity = 1; if (r.scale.x > 2.2) r.visible = false; continue; }
      if (S.s >= u.s && S.s < u.s + 3) { if (Math.hypot(S.ox - u.ox, S.oy - u.oy) < 2.4) { u.got = true; S.rings++; S.pts += 10; E.sfx.star && E.sfx.star(Math.min(3, S.rings % 4)); E.spray.emit(r.position, 10, 0, 1, 0, 2.5, 0.12); } } }
    // only the canyon near him is drawn
    for (const c of S.chunks) { const on = c.s1 > S.s - 40 && c.s0 < S.s + 300; c.m.visible = on; c.w.visible = on; }
    for (const g of S.gates) g.m.visible = g.s > S.s - 30 && g.s < S.s + 330;
    for (const r of S.ringObjs) if (!r.userData.got) r.visible = r.userData.s > S.s - 10 && r.userData.s < S.s + 190;   // (2026-12-15: the frame stays under 100k triangles)
    if (S.phase === 'fly') { E.hud(String(S.pts), `${S.rings} rings · CANYON FLIGHT`); E.progress(S.s / L); }
    this.camera(E, rdt, fr);
  },
  // the plane and Foxino at (s, ox, oy): heading along the canyon, banking into turns, nose up or down as he climbs or dives
  place(E, fr, rdt, t) {
    const { THREE } = E, p = S.plane;
    p.position.set(fr.x + fr.rx * S.ox, fr.f + S.oy + Math.sin(t * 1.7) * 0.08 + (S.bumpT > 0 ? Math.sin(t * 23) * 0.12 : 0), fr.z + fr.rz * S.ox);
    const k = 1 - Math.exp(-6 * rdt), wob = S.wob > 0 ? Math.sin(t * 18) * 0.25 * S.wob : 0;
    S.roll += (cl(-S.vx * 0.09, -0.8, 0.8) + wob - S.roll) * k; S.pitch += (cl(-S.vy * 0.07, -0.45, 0.45) - S.pitch) * k; S.yawOff += (cl(-S.vx * 0.018, -0.3, 0.3) - S.yawOff) * k;
    p.rotation.set(0, 0, 0, 'YXZ'); p.rotation.order = 'YXZ'; p.rotation.y = fr.yaw - S.yawOff; p.rotation.x = S.pitch; p.rotation.z = S.roll;   // (roll ≤ 0.8 rad: a bank, never upside down)
    if (S.prop) S.prop.rotation.z += rdt * (30 + S.v * 1.5);
    if (S.surf) { const u = S.surf, ail = cl(S.vx * 0.05, -0.4, 0.4); if (u.AileronL) u.AileronL.rotation.x = ail; if (u.AileronR) u.AileronR.rotation.x = -ail; if (u.Rudder) u.Rudder.rotation.y = cl(S.vx * 0.03, -0.35, 0.35); if (u.Elevator) u.Elevator.rotation.x = cl(-S.vy * 0.06, -0.4, 0.4); }   // (the flaps move as he steers)
    if (S.a) { S.a.pose(this.pilotPose(t, S.roll), 10, rdt); S.a.update(); }
  },
  pilotPose(t, roll) {
    const p = { y: 0, tail: 0 }; for (const j of ['hips', 'spine', 'neck', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'ankleL', 'legR', 'kneeR', 'ankleR']) p[j] = [0, 0, 0];
    p.legL = [-1.5, 0, 0.1]; p.legR = [-1.5, 0, -0.1]; p.kneeL = [1.3, 0, 0]; p.kneeR = [1.3, 0, 0];
    p.spine = [0.05, 0, roll * 0.25]; p.head = [-0.1 + 0.03 * Math.sin(t * 2), 0, -roll * 0.4];
    p.armL = [-1.1, 0, 0.15]; p.armR = [-1.1, 0, -0.15]; p.elbowL = [-0.9, 0, 0]; p.elbowR = [-0.9, 0, 0];
    p.y = -0.45; return p;
  },
  camera(E, rdt, fr) {
    const { THREE } = E, P = S.plane.position, f = new THREE.Vector3(fr.fx, 0, fr.fz), portrait = innerHeight > innerWidth;
    let pos, look, k = 4.5, fov = portrait ? 66 : 58;
    // (the camera rides the canyon's own line behind him, never through a wall on a bend: its sideways offset stays inside the canyon)
    const inC = (ds, lat, up) => { const c = S.path.frame(S.s + ds, {}), m = Math.max(1, c.w - 2.5 + Math.max(0, S.oy + up - 5) * 0.3); lat = cl(lat, -m, m); return new THREE.Vector3(c.x + c.rx * lat, c.f + S.oy + up, c.z + c.rz * lat); };
    if (S.phase === 'done') { pos = inC(9, S.ox + 4, 2); look = P.clone(); k = 1.5; fov = 50; }
    else if (S.asking >= 0) { const G = S.gates[S.asking], ap = this.archPos(E, G, 1); pos = inC(-9, S.ox * 0.8, 3.4); look = ap.clone().lerp(P, 0.25); k = 2.5; fov = portrait ? 70 : 60; }
    else { pos = inC(-7.6, S.ox * 0.85, 2.6); look = P.clone().addScaledVector(f, 14).setY(P.y + (portrait ? 2.2 : 1.0)); fov += S.boostT > 0 ? 8 : 0; }
    E.cam(pos, look, k, fov); E.focusAt = P; E.focus = P.distanceTo(E.camera.position);
  },
};
const THREE_V = (E, x, y, z) => new E.THREE.Vector3(x, y, z);
function mergeGeos(THREE, gs) {
  let n = 0; for (const g of gs) n += g.attributes.position.count; const P = new Float32Array(n * 3), C = new Float32Array(n * 3); let o = 0;
  for (const g of gs) { P.set(g.attributes.position.array, o * 3); C.set(g.attributes.color.array, o * 3); o += g.attributes.position.count; }
  const m = new THREE.BufferGeometry(); m.setAttribute('position', new THREE.BufferAttribute(P, 3)); m.setAttribute('color', new THREE.BufferAttribute(C, 3)); return m;
}
// a stand-in toy plane until the Blender model is in (nose +Z): a fat orange body, purple wings and tail, a yellow cowl, a spinning propeller
function toyPlane(THREE) {
  const g = new THREE.Group(), M = (c, r = 0.5) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: 0.05 });
  const add = (geo, mat, x, y, z, rx = 0, ry = 0, rz = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); m.castShadow = true; g.add(m); return m; };
  const orange = M(0xff7d22), purple = M(0x7b3fd1), yellow = M(0xffcd2e), cream = M(0xfff1d6), dark = M(0x3a3348, 0.7);
  add(new THREE.CapsuleGeometry(0.62, 2.4, 8, 18), orange, 0, 0, 0, Math.PI / 2);
  add(new THREE.CylinderGeometry(0.66, 0.7, 0.5, 20), yellow, 0, 0, 1.75, Math.PI / 2);
  add(new THREE.TorusGeometry(0.5, 0.08, 8, 20), cream, 0, 0.45, -0.3, Math.PI / 2);
  add(new THREE.BoxGeometry(5.2, 0.12, 1.1), purple, 0, -0.25, 0.35);
  add(new THREE.BoxGeometry(1.9, 0.08, 0.6), purple, 0, 0.05, -1.75);
  add(new THREE.BoxGeometry(0.08, 0.85, 0.65), purple, 0, 0.45, -1.8);
  for (const sx of [-0.7, 0.7]) { add(new THREE.CylinderGeometry(0.06, 0.06, 0.7, 8), dark, sx, -0.75, 0.6); add(new THREE.CylinderGeometry(0.24, 0.24, 0.16, 16), dark, sx, -1.08, 0.6, 0, 0, Math.PI / 2); }
  const prop = new THREE.Group(); prop.position.set(0, 0, 2.05); g.add(prop);
  const blade = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.7, 0.05), dark); prop.add(blade); const hub = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.35, 14), yellow); hub.rotation.x = Math.PI / 2; hub.position.z = 0.12; prop.add(hub);
  return { g, prop };
}
