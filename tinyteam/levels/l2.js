// TINY TEAM · level 2, HOT AND COLD (Coder 1, 23 Dec 2026): the kitchen sink. Foxino is hot: he melts ice and boils water to steam that lifts. Rob is cold: he freezes water to a way and cools hot pans.
// Words: opposites (words.js). The way runs along +z: board, water, sponge with glass 1, steam up, red box with a word gate, frozen tap water as stairs, blue box with glass 2 and the bubbles, slide,
// soap with a gate, water with a hot pan and an ice wall, last sponge with a gate and glass 3.
// The look (MAGIC.md): night in the kitchen, the sink glows turquoise from below, golden lanterns on every piece of ground, steam in the moonlight; the powers are a fire spirit and an ice spirit (spirits.js).
import { put, batch, puffs, water, drops, station, sections, flat, lampion, rug, windows, ease } from '../things.js?v=11';
import { rng } from '../words.js?v=7';
import { LOOK, KIND } from '../tones.js?v=4';
import { candle, string, floorMaterial } from '../look.js?v=5';
import { makeClay } from '../clay.js?v=5';
import { spirit } from '../spirits.js?v=5';
import * as ends from '../ends.js?v=1';
const HOT = '<svg viewBox="0 0 24 24"><path d="M12 2c1 4 6 6 6 12a6 6 0 0 1-12 0c0-3 2-4 2-7 2 1 3 2 3 4 1-2 2-5 1-9z" fill="currentColor"/></svg>', COLD = '<svg viewBox="0 0 24 24"><path d="M12 2v20M3.3 7l17.4 10M3.3 17L20.700 7M9 3.5l3 3 3-3M9 20.5l3-3 3 3M3 11l4-1-1-4M21 13l-4 1 1 4M3 13l4 1-1 4M21 11l-4-1 1-4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const WY = -0.6, C = 2.2, TOP = 3.6, ROOF = 7.1, ICE = LOOK.ice, H = LOOK.sink, cl = (v, a, b) => Math.max(a, Math.min(b, v));
// the fields of water Rob can freeze: z of each row, and which of the three lanes there are
const ROWS = [[4.1, 'lmr'], [6.3, 'lmr'], [8.5, 'lmr'], [75.1, 'lmr'], [77.3, 'lmr'], [85.1, 'lmr'], [87.3, 'lmr'], [92.5, 'lmr'], [94.7, 'lr'], [96.9, 'lmr']], LANE = { l: C, m: 0, r: -C };

// the stars: 6 questions x 100 (40 later) + 300 at the end + 2 for every second left. 1 = the way finished, 2 = most of it right at once, 3 = good and quick
// the water in the glasses: deep blue at its edge, clear in the middle, a line of light at the top, and small bubbles that rise
function inTheGlass(T) {
  const c = (h) => ({ value: new T.Color(h) }), m = new T.MeshBasicMaterial({ color: 0xffffff }), U = { uT: { value: 0 }, uFill: c(LOOK.fill), uDeep: c(0x0b4f86), uTopC: c(0xb4fff2) }; m.uT = U.uT;
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, U);
    s.vertexShader = 'varying vec3 vWn, vWv, vWl; varying vec2 vWt;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  float hi = length(modelMatrix[1].xyz); vWt = vec2(10.0 * hi, step(0.5, normal.y)); vWl = vec3(position.x, position.y * hi, position.z); vWn = mat3(viewMatrix) * (normal.y > 0.5 ? vec3(0.0, 1.0, 0.0) : normalize(vec3(normal.x, 0.0, normal.z))); vWv = -mvPosition.xyz;');
    s.fragmentShader = 'uniform float uT; uniform vec3 uFill, uDeep, uTopC; varying vec3 vWn, vWv, vWl; varying vec2 vWt; float h1(vec2 p) { return fract(sin(dot(p, vec2(12.99, 78.23))) * 43758.5); }\n' + s.fragmentShader.replace('#include <color_fragment>', `
      float nv = clamp(dot(normalize(vWn), normalize(vWv)), 0.0, 1.0), d = vWt.x - vWl.y, r = length(vWl.xz) / 3.05; vec3 col;
      if (vWt.y > 0.5) col = mix(uFill, uTopC, 0.22 + 0.7 * smoothstep(0.8, 0.98, r));
      else { col = mix(uDeep, uFill, smoothstep(0.1, 0.9, nv)) * mix(0.72, 1.18, clamp(vWl.y / 10.0, 0.0, 1.0));
        float u = (atan(vWl.x, vWl.z) / 6.2832 + 0.5) * 16.0, i = floor(u), v = vWl.y * 0.42 - uT * (0.35 + 0.4 * h1(vec2(i, 3.0))) + 9.0 * h1(vec2(i, 1.0)), j = floor(v); float R = h1(vec2(i, j)); vec2 q = vec2((fract(u) - 0.3 - 0.4 * R) * 1.05, (fract(v) - 0.5) / 0.42); float l = length(q), s = 0.1 + 0.16 * h1(vec2(j, i)); if (R > 0.35) col += uTopC * (0.5 * smoothstep(s, s - 0.05, l) * (0.35 + 0.65 * smoothstep(s * 0.35, s, l))) * nv;
        col = mix(col, uTopC, 0.92 * smoothstep(0.42, 0.12, d)); }
      diffuseColor.rgb = col;`); };
  return m;
}

export default {
  id: 'l2', name: 'HOT AND COLD', room: 'sink', time: 300, stars: [540, 780, 1100], how: 'Cross the kitchen sink. Fill the three glasses!',
  powers: { a: { id: 'hot', name: 'HOT', icon: HOT }, b: { id: 'cold', name: 'COLD', icon: COLD } },
  at: { a: { x: 1.2, z: -6.5 }, b: { x: -1.2, z: -6.5 }, yaw: 0 }, area: { x: -60, z: -30, w: 120, d: 200 },

  build(G) {
    const D = G.data, T = G.THREE, long = (D.long = G.mode === 'solo' ? 2 : 1); G.deep = -1.7; G.view.pitch = 0.33; D.on = { a: false, b: false }; D.v = new T.Vector3(); D.k1 = new T.Color(H.panHot[0]); D.k2 = new T.Color(H.panHot[1]); D.P = puffs(G, G.E.low ? 70 : 170); D.full = 0; D.tg = { a: null, b: null }; const IM = G.mat(KIND.ice, { vertexColors: true, self: 1.42, keep: 0.4 }); const MG = G.mag, clays = {}, CL = (z) => (clays[Math.floor(z / 24)] ||= makeClay({ thin: 0.6, hard: 0.3 }));   // (lamps in pieces of 24 m, so that far ones are not drawn)
    const B = batch(G), foam = (x, z, w, d) => B.geo(flat(w + 0.8, d + 0.8, 0.9), LOOK.foam, { x, y: WY + 0.05, z, kind: KIND.foam });
    const land = (x, z, w, d, top, color, o = {}) => { const m = G.box({ x, y: -3, z, w, h: top + 3, d, color, round: o.round ?? 0.45, look: o.look, name: o.name }); foam(x, z, w, d); return m; };

    // ----- the ground pieces
    land(0, -3, 10, 12, 0, H.board, { look: KIND.wood, name: 'board' }); 
    land(0, 15.1, 9, 11, 0, H.sponge, { name: 'sponge', round: 0.6, look: KIND.sponge }); land(0, 27, 9, 12.8, TOP, H.box1, { name: 'box', round: 0.6, look: KIND.box }); land(0, 40.3, 10, 15.4, ROOF, H.box2, { name: 'box', round: 0.6, look: KIND.box });
    for (const [z, w, d, y, c] of [[27, 9, 12.8, TOP - 1.3, H.lid1], [40.3, 10, 15.4, ROOF - 1.3, H.lid2]]) B.geo(G.roundBox(w + 0.3, 0.45, d + 0.3, 0.16), c, { y, z, kind: KIND.box });   // the lids
    land(0, 69, 9, 10, 0, H.soap1, { name: 'soap', round: 0.8, look: KIND.soap }); land(0, 89.9, 7.2, 3, 0, H.soap2, { name: 'soap', round: 0.7, look: KIND.soap }); land(0, 105, 10, 14, 0, H.sponge, { name: 'sponge', round: 0.6, look: KIND.sponge });
    { const fl = G.add(new T.Mesh(new T.PlaneGeometry(9.3, 11.3).rotateX(-Math.PI / 2), floorMaterial({ kind: 'boards', size: [1.55, 7], color: H.board, color2: 0x8a5230, line: 0x2a1610 }))); fl.position.set(0, 0.008, -3); fl.receiveShadow = true; fl.userData.noCast = true; }
    rug(G, { w: 5, d: 6.4, dark: 0x0f3a48, mid: 0x1f6a70, motif: 'drop', at: [[0, 0.02, -4.6, Math.PI], [0, TOP, 28.2, Math.PI, 0.8], [0, ROOF, 37.4, Math.PI, 1.1], [0, 0, 72.2, Math.PI, 0.6]] });
    { const R = rng(7), hole = (x, z, r, y = 0) => B.geo(new T.CircleGeometry(r, 9).rotateX(-Math.PI / 2), H.hole, { x, y: y + 0.012, z }); for (const [z0, d, w] of [[15.1, 10, 8], [105, 13, 9]]) for (let i = 0; i < 26; i++) hole((R() - 0.5) * w, z0 + (R() - 0.5) * d, 0.1 + 0.2 * R()); }

    // ----- the ice walls: three blocks side by side, one is enough
    D.ice = []; const wall = (z, w) => { for (const x of [C, 0, -C]) { const m = G.box({ x, y: 0, z, w: 2.16, h: 2.4, d: 1.3, color: ICE, look: KIND.ice, round: 0.2, name: 'ice' }); m.material = IM; D.ice.push({ id: D.ice.length, m, x, y: 1, z, r: 1, heat: 0, gone: 0 }); } for (const s of [-1, 1]) G.box({ x: s * (3.3 + (w / 2 - 3.3) / 2), y: 0, z, w: w / 2 - 3.3, h: 2.6, d: 1.1, color: H.posts, look: KIND.box, round: 0.2 }); };
    wall(1.6, 10); wall(89.9, 7.2);
    // ----- the water fields: a pale frame shows where he can freeze
    D.cells = []; const frame = (x, z) => { for (const [a, b, w, d] of [[0, 0.93, 1.9, 0.07], [0, -0.93, 1.9, 0.07], [0.93, 0, 0.07, 1.9], [-0.93, 0, 0.07, 1.9]]) B.geo(new T.PlaneGeometry(w, d).rotateX(-Math.PI / 2), LOOK.field, { x: x + a, y: WY + 0.05, z: z + b, kind: KIND.foam }); };   // (lines of light on the water)
    const slab = G.paint(G.roundBox(2.14, 0.55, 2.14, 0.16), ICE); slab.computeBoundingSphere(); for (const [z, l] of ROWS) for (const k of l) { const x = LANE[k], m = new T.Mesh(slab, IM); m.castShadow = m.receiveShadow = true; m.visible = false; G.box({ x, y: -0.67, z, w: 2.2, h: 0.55, d: 2.2, mesh: m, solid: false, safe: false }); D.cells.push({ id: D.cells.length, m, x, y: -0.1, z, r: 0.9, cold: 0, heat: 0, until: -9, from: -9 }); frame(x, z); }

    // ----- the three glasses with their taps
    const fillM = inTheGlass(T); D.fillT = fillM.uT;
    const glass = (x, z, y, tap) => { const g = put(G, 'glass', { x, y, z, solid: false, cast: false }), t = put(G, 'tap', { x: x + tap * 11, y, z, yaw: tap > 0 ? Math.PI : 0, solid: false, lite: 1, cast: false }), w = G.add(new T.Mesh(new T.CylinderGeometry(3.05, 2.35, 10, 40, 1).translate(0, 5, 0), fillM)), s = G.add(new T.Mesh(new T.CylinderGeometry(0.75, 0.75, 1, 12, 1, true).translate(0, 0.5, 0), G.mat(KIND.wet, { color: LOOK.stream }))); w.position.set(x, y + 1.1, z); w.scale.y = 0.001; w.visible = s.visible = false; s.position.set(x, y + 1.1, z); return { g, x, y, z, w, s, t, spout: y + 13.7, at: -9, glow: MG.glow({ x, y: y + 6, z, size: 17, color: H.glow, k: 0.0001, pull: 3.2, speed: 0.3 }) }; };
    D.glass = [glass(9.6, 16.5, -3, 1), glass(-11, 42, -3, -1), glass(0, 119, -3, 1)];
    const S = (n, z, y, f) => station(G, { x: 0, y, z, near: 6, goal: 'FILL THE GLASS: FIND THE OPPOSITE', done: (first) => { const g = D.glass[n]; g.at = G.T; D.full++; G.after(1.9, () => { G.big(['ONE GLASS IS FULL!', 'TWO GLASSES ARE FULL!', 'THREE FULL GLASSES!'][D.full - 1]); G.sfx.cheer && D.full === 3 && G.sfx.cheer(); if (f) f(first); }); } });
    D.st = [S(0, 14, 0, () => { D.bowl.full = G.T; G.tell('a', 'The lid is <b>full</b> of water. Make <b>steam</b>!', { tag: 'YOU ARE HOT' }); G.tell('b', 'Go into the <b>steam</b>. It takes you <b>up</b>.', { tag: 'FOXINO IS HOT' }); }), S(1, 41.5, ROOF, () => { D.brush.up = G.T; for (const m of D.brush.bodies) G.free(m); }), S(2, 107, 0, () => { G.points(300, { x: 0, y: 3.4, z: 109 }); G.fx.confetti(new T.Vector3(0, 4, 112), 1.4, 40); G.after(1.1, () => G.win()); })];

    // ----- the steam: a lid with water, full when glass 1 is full
    { const x = 0, z = 18.4; G.cyl({ x, y: 0, z, r: 1.75, h: 0.14, color: H.lid, look: KIND.box, round: 0.05, seg: 28, name: 'lid' }); B.geo(new T.TorusGeometry(1.7, 0.11, 6, 28).rotateX(Math.PI / 2), H.rim, { x, y: 0.16, z, kind: KIND.box }); const w = G.add(new T.Mesh(new T.CylinderGeometry(1.6, 1.6, 0.05, 24), G.mat(KIND.water, { color: LOOK.fill, self: 1.5 }))); w.position.set(x, 0.15, z); w.visible = false; D.bowl = { w, x, y: 0.2, z, r: 1.5, heat: 0, full: 0, until: -9 }; }
    // ----- the tap over the red box: its water frozen = stairs
    { const z = 31, t = put(G, 'tap', { x: 11, y: -3, z, yaw: Math.PI, solid: false, lite: 1, cast: false }); void t; const s = G.add(new T.Mesh(new T.CylinderGeometry(0.5, 0.56, 7, 12, 1, true).translate(0, 3.5, 0), G.mat(KIND.wet, { color: LOOK.stream }))); s.position.set(0, TOP, z); G.cyl({ x: 0, y: TOP, z, r: 0.95, h: 0.08, color: H.drain, look: KIND.metal, solid: false }); const L = []; const add = (m) => { m.material = IM; m.visible = false; m.solid.solid = false; L.push(m); }; add(G.cyl({ x: 0, y: TOP, z, r: 0.6, h: 7, color: ICE, look: KIND.ice, safe: false, cam: false }));
      for (const [x, dz, h] of [[1.75, -1.75, 0.7], [1.6, 0.1, 1.4], [0, -1.5, 2.1], [-1.6, 0, 2.8]]) add(G.box({ x, y: TOP + h - 0.45, z: z + dz, w: 1.75, h: 0.45, d: 1.7, color: ICE, look: KIND.ice, round: 0.14, safe: false, name: 'ice' })); D.fall = { s, L, x: 0, y: TOP + 1.2, z, r: 0.6, cold: 0, until: -9, from: -9, on: false }; }

    // ----- the word gates
    D.g1 = G.gate({ x: 0, y: TOP, z: 24.8, near: 5.5, wall: 9, wallColor: H.door1 }); D.g1.then(() => { G.tell('b', 'Make the water from the tap <b>cold</b>. Then climb the <b>ice</b>!', { tag: 'YOU ARE COLD' }); G.tell('a', 'Wait for the <b>ice</b>. Then climb <b>up</b>!', { tag: 'ROB IS COLD' }); });
    D.g2 = G.gate({ x: 0, y: 0, z: 69, wall: 9, wallColor: H.door2 }); D.g2.then(() => { G.tell('a', 'The pan is very <b>hot</b>. Wait for Rob!', { tag: 'BE CAREFUL' }); G.tell('b', 'Make the water <b>cold</b>. Make the pan <b>cold</b>, too!', { tag: 'YOU ARE COLD' }); }); D.g3 = G.gate({ x: 0, y: 0, z: 101.5, wall: 10, wallColor: H.door3 });
    // ----- the slide, and the brush that closes it until glass 2 is full
    { const z = 56, h = ROOF; D.slide = G.ramp({ x: 0, y: 0, z, w: 5, h, d: 16, yaw: Math.PI, color: H.slide, look: KIND.soap, safe: false, name: 'slide' }); const a = Math.atan2(h, 16), l = Math.hypot(h, 16); for (const s of [-1, 1]) B.geo(G.roundBox(0.4, 0.7, l, 0.16), H.rail, { x: s * 2.6, y: h / 2 - 0.2, z, rx: a, kind: KIND.box }); foam(0, 58, 5, 11);
      D.brush = put(G, 'brush', { x: 0.2, y: ROOF, z: 47.2, size: 0.36, lite: 1 }); D.brush.bodies.push(G.box({ x: 0, y: ROOF, z: 47.2, w: 10, h: 6, d: 0.5, mesh: false, cam: false })); D.brush.up = 0; }
    // ----- the hot pan
    { const z = 81.2, r = 2.75; G.cyl({ x: 0, y: -3, z, r, h: 2.95, color: H.pan, look: KIND.metal, seg: 36, name: 'pan' }); B.geo(new T.CircleGeometry(r + 0.4, 32).rotateX(-Math.PI / 2), LOOK.foam, { y: WY + 0.02, z, kind: KIND.foam }); B.geo(new T.TorusGeometry(r, 0.16, 8, 36).rotateX(Math.PI / 2), H.panRim, { y: -0.03, z, kind: KIND.metal }); B.geo(G.roundBox(4.6, 0.4, 0.95, 0.18), H.handle, { x: r + 2.2, y: -0.45, z }); const top = G.add(new T.Mesh(new T.CylinderGeometry(r - 0.2, r - 0.2, 0.04, 32), G.mat('glow', { color: H.panHot[0], own: true }))); top.position.set(0, -0.045, z); D.pan = { top, glow: MG.glow({ x: 0, y: 0.5, z, size: 9, color: 0xff6a24, k: 0.7, pull: 0.6 }), lamp: MG.lamp({ x: 0, z, r: 8, color: 0xff6a2a, k: 1.5 }), x: 0, y: 0, z, r: 2.4, cold: 0, until: -9, R: r, c: new T.Color(), hot: 1 }; D.pan.body = G.named[G.named.length - 1].solid; }

    // ----- golden drops
    D.gold = drops(G, [[C, 0.5, 6.3], [-C, 0.5, 6.3], [3.3, 0.6, 11.4], [-3.3, 0.6, 18], [3.2, TOP + 0.6, 22.4], [-3.2, TOP + 0.6, 29.5], [0, TOP + 2.6, 29.45], [4, ROOF + 0.6, 35], [-4, ROOF + 0.6, 45], ...[[1.2, 50], [-1.2, 52.5], [1.4, 55], [-1.4, 57.5], [0, 60], [1.2, 62]].map(([x, z]) => [x, ROOF * (64 - z) / 16 + 0.55, z]), [C, 0.5, 77.3], [-C, 0.5, 85.1], [0, 1, 94.7], [C, 0.5, 94.7], [-4, 0.6, 104.5]]);

    // ----- the side contest: soap bubbles on the blue box
    { const R = rng(1 + Math.floor(G.rnd(0, 1e6))), L = Array.from({ length: 22 }, (_, i) => ({ x: (R() - 0.5) * 7.4, y: 0.9 + 1.2 * R(), z: 34.4 + 5.2 * R(), t: i < 5 ? 0 : (i - 4) * 1.05, r: 0.42 + 0.16 * R(), pop: false, sent: 0 })), m = new T.InstancedMesh(new T.SphereGeometry(1, 12, 8), G.mat(KIND.bubble, { color: LOOK.bubble, opacity: 0.55 }), L.length), X = new T.Object3D(); m.frustumCulled = false; m.visible = false; m.userData.noCast = true; G.add(m);
      D.duel = G.duel({ x: -3.2, y: ROOF, z: 36.5, name: 'POP THE BUBBLES', how: 'Run and jump into them!', secs: 20, start() { m.visible = true; for (const b of L) b.pop = false; }, end() { m.visible = false; }, update(d) { const t = 20 - d.left; L.forEach((b, i) => { const on = !b.pop && t > b.t, y = ROOF + b.y + 0.15 * Math.sin(t * 2 + i); if (on) for (const w of d.near(b.x, b.z)) { const p = G.P[w].pos; if (Math.hypot(p.x - b.x, p.z - b.z) < 0.34 + b.r && p.y < y + b.r && p.y + 1.55 > y - b.r) d.touch(i, w, 'pop', { i }); } X.position.set(b.x, y, b.z); X.scale.setScalar(on ? b.r * Math.min(1, (t - b.t) * 4) : 0.0001); X.updateMatrix(); m.setMatrixAt(i, X.matrix); }); m.instanceMatrix.needsUpdate = true; } });
      D.duel.got.pop = ({ i, w }) => { const b = L[i]; if (b.pop) return; b.pop = true; D.duel.add(w); G.sfx.pop(); for (let k = 0; k < 7; k++) D.P.add(b.x, ROOF + b.y, b.z, Math.cos(k) * 2, Math.sin(k * 2.1) * 2, Math.sin(k) * 2, LOOK.pop, 0.14, 0.45); }; }

    // ----- what happens on both devices
    const N = 9 * long; G.on('fz', ({ c }) => { for (const i of c) { const k = D.cells[i], was = k.until > G.T; k.until = G.T + N; k.cold = k.heat = 0; k.sent = 0; if (!was) { k.from = G.T; k.m.visible = true; k.m.solid.solid = true; } } if (!D.froze) { D.froze = true; G.tell('b', null); G.tell('a', null); } G.sfx.pick(); });
    G.on('thaw', ({ c }) => { for (const i of c) D.cells[i].until = Math.min(D.cells[i].until, G.T + 0.12); G.say('a', 'Oops! Too hot!', 1100); });
    G.on('melt', ({ i }) => { const b = D.ice[i]; if (b.gone) return; b.gone = G.T; G.free(b.m); G.sfx.pop(); if (i < 3 && !D.first) { D.first = true; G.tell('a', null); G.say('a', 'You melt the ice!', 1300); } });
    G.on('boil', () => { D.bowl.until = G.T + 8 * long; D.bowl.heat = 0; D.bowl.sent = 0; G.tell('a', null); G.tell('b', null); G.say('ab', 'Steam! Go up!', 1400); });
    G.on('stair', () => { const f = D.fall; if (f.until < G.T) f.from = G.T; f.until = G.T + 13 * long; f.cold = 0; f.sent = 0; G.tell('a', null); G.tell('b', null); G.say('ab', 'Climb the ice!', 1400); G.sfx.star(0); });
    G.on('cool', () => { const p = D.pan; p.until = G.T + 10 * long; p.cold = 0; p.sent = 0; G.tell('a', null); G.tell('b', null); G.say('ab', 'The pan is cold now!', 1400); });
    G.on('ouch', ({ w }) => { G.launch(w, 1.1, { x: 0, z: G.P[w].pos.z > 81.2 ? 5 : -5 }, 0); G.say(w, 'Ouch! Hot!', 1000); G.sfx.pop(false); });

    // ----- the kitchen round it: the wall of the sink, the worktop with giant things, tiles
    const steel = H.steel, wood = H.worktop; D.water = water(G, { x: 0, y: WY, z: 56, w: 60, d: 170, color: H.water, line: H.line });
    for (const s of [-1, 1]) { B.geo(G.roundBox(4, 9, 172, 1.4), steel, { x: s * 29, y: -3, z: 56, far: 1, kind: KIND.steel }); B.geo(G.roundBox(40, 3, 200, 0.4), wood, { x: s * 50.6, y: 2.6, z: 56, far: 1, kind: KIND.wood }); } B.geo(G.roundBox(62, 9, 4, 1.4), steel, { y: -3, z: 141, far: 1, kind: KIND.steel }); B.geo(G.roundBox(62, 9, 4, 1.4), steel, { y: -3, z: -29, far: 1, kind: KIND.steel }); B.geo(G.roundBox(160, 3, 34, 0.4), wood, { y: 2.6, z: 159, far: 1, kind: KIND.wood });
    B.thing('cup', { x: 38, y: 5.6, z: 24, color: 'red', yaw: 0.6 }).thing('bottle', { x: -39, y: 5.6, z: 34 }).thing('plate', { x: 44, y: 5.6, z: 62 }).thing('lemon', { x: 41, y: 7, z: 62 }).thing('bowl', { x: -41, y: 5.6, z: 74, color: 'yellow' }).thing('bucket', { x: 42, y: 5.6, z: 100, color: 'green' }).thing('cup', { x: -38, y: 5.6, z: 106, color: 'purple', yaw: 2 }).thing('flowerpot', { x: -22, y: 5.6, z: 156 }).thing('kettle', { x: 26, y: 5.6, z: 157, color: 'red' });
    B.done();
    // ----- the light: turquoise from the water, gold from the lanterns, the moon through the windows
    for (const [z, k] of [[6, 1], [20, 0.8], [34, 0.8], [48, 0.8], [62, 1], [77, 1.1], [90, 1], [104, 0.9], [119, 1]]) for (const s of [-1, 1]) MG.lamp({ x: s * 13, z: z + s * 3, r: 13, color: H.glow, k: 0.62 * k });
    for (const [x, y, z, s] of [[-4.2, 0, -7.6, 0.62], [4.2, 0, 1, 0.5], [-3.9, 0, 10.4, 0.5], [3.7, TOP, 21.6, 0.5], [-3.7, TOP, 32.2, 0.5], [4.2, ROOF, 33.6, 0.5], [-4.2, ROOF, 47, 0.5], [3.7, 0, 65.4, 0.5], [-3.7, 0, 72.8, 0.5], [2.9, 0, 91, 0.42], [-4.2, 0, 98.8, 0.5], [4.2, 0, 103.6, 0.5]]) lampion(CL(z), { x, y, z, s, MAG: MG, r: 9.5, k: 1.15 });
    for (const z of [22.6, 66.8, 99.4]) MG.lamp({ x: 0, z, r: 6, k: 0.8, color: 0xffb45c }); MG.lamp({ x: 0, z: 1.2, r: 5.5, k: 0.6, color: 0x6fa8ff }); MG.lamp({ x: 0, z: 89.4, r: 5, k: 0.6, color: 0x6fa8ff }); MG.lamp({ x: 0, z: 31, r: 5, k: 0.9, color: 0x7fd8ff }); MG.lamp({ x: 0, z: 56, rx: 5, rz: 10, k: 0.8, color: 0x9ab8ff });
    for (const [x, z, s] of [[-34, 14, 2.4], [36, 42, 2.4], [-35, 90, 2.6], [36, 122, 2.4], [-6, 151, 2.6]]) lampion(CL(z), { x, y: 5.6, z, s, MAG: MG, r: 24, k: 1.3 }); for (const [x, z, h] of [[33, 8, 5], [35, 11, 3.4], [-34, 52, 5.4], [-36, 55, 3.6], [34, 82, 4.6], [9, 152, 5]]) candle(CL(z), { x, y: 5.6, z, h, w: 1, MAG: MG, r: 14, k: 1.1 });
    for (const [z, a, b] of [[24, 15, 18], [72, 18, 15], [112, 15, 18]]) string(null, [[-31, a, z - 5], [0, 15.5, z], [31, b, z + 5]], { MAG: MG, sag: 0.05, gap: 1.9, size: 1.9 });
    MG.beam({ x: 0, z: 18.4, w: 6, d: 5, h: 22, k: 0.15 }); MG.beam({ x: 7, z: 60, w: 12, d: 9, k: 0.12 }); MG.beam({ x: -8, z: 96, w: 12, d: 9, k: 0.12 }); MG.flies(G.E.low ? 14 : 34, { x: 0, y: 0.6, z: 56, w: 34, h: 7, d: 120 }, 0x9ff5e0, { size: 0.8 }); MG.dust(40, { x: 0, y: 0, z: 56, w: 26, h: 12, d: 130 });
    for (const c of Object.values(clays)) G.add(c.mesh({ cast: false, name: 'lights' })); D.sp = { a: spirit(G, 'fire', { who: 'a' }), b: spirit(G, 'ice', { who: 'b' }) };
    D.duck = put(G, 'duck', { x: -14, y: WY - 1.6, z: 62, yaw: -0.8, color: 'yellow', solid: false, lite: 1, cast: false }); D.duck2 = put(G, 'duck', { x: 15, y: WY - 1.6, z: 84, yaw: 2.2, size: 0.7, color: 'yellow', solid: false, lite: 1, cast: false });
    { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const hx = (n) => '#' + n.toString(16).padStart(6, '0'); g.fillStyle = hx(0x1a1432); g.fillRect(0, 0, 128, 128); const q0 = g.createLinearGradient(0, 0, 0, 128); q0.addColorStop(0, hx(H.wall2)); q0.addColorStop(1, hx(H.wall)); g.fillStyle = q0; g.beginPath(); g.roundRect(3, 3, 122, 122, 8); g.fill(); const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; const M = G.mat(KIND.tile, { map: t, own: true }), wall = (w, x, z, yaw) => { const q = new T.PlaneGeometry(w, 60), u = q.getAttribute('uv'); for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * w / 9, u.getY(i) * 60 / 9); const m = G.add(new T.Mesh(q, M)); m.position.set(x, 30, z); m.rotation.y = yaw; m.userData.noCast = m.userData.keep = true; }; wall(150, 0, 176, Math.PI); wall(230, 70, 62, -Math.PI / 2); wall(230, -70, 62, Math.PI / 2);
      windows(G, [[-34, 26, 175.6, Math.PI], [34, 26, 175.6, Math.PI], [69.6, 26, 30, -Math.PI / 2], [69.6, 26, 104, -Math.PI / 2], [-69.6, 26, 62, Math.PI / 2], [-69.6, 26, 136, Math.PI / 2]]); }
    D.sec = sections(G, { ahead: 46, behind: 14 }); ends.l2(G, { glasses: D.glass, ducks: [0, 1].map(() => { const d = put(G, 'duck', { x: 0, y: WY, z: 116, color: 0xffb41e, pure: 0.5, solid: false, fine: 1, cast: false }); d.visible = false; return d; }), others: [D.duck, D.duck2], last: D.st[2], y: WY });
  },

  start(G) { G.tell('a', 'Hold the power button: you are <b>hot</b>. Melt the <b>ice</b>!', { tag: 'FOXINO' }); G.tell('b', 'You are <b>cold</b>. Make a way over the <b>water</b>!', { tag: 'ROB' }); },

  power(G, who, on) { G.data.on[who] = on; G.pose(who, on ? 'hold' : ''); if (G.snd.power) G.snd.power(who === 'a' ? 'hot' : 'cold', on, who); else if (on && who === 'b') G.sfx.click(); },

  update(G, dt) {
    const D = G.data, T = G.T; D.st.forEach((s) => s.update(dt)); D.gold.update(dt);
    // ----- the powers: what is in front of him, not farther than about four metres
    for (const w of ['a', 'b']) {
      const p = G.P[w]; D.tg[w] = null; if (!D.on[w] || p.out || p.pull) continue; const near = (t) => { const o = D.tg[w], d = Math.hypot(t.x - p.pos.x, t.z - p.pos.z); if (!o || d < o.d) D.tg[w] = { x: t.x, y: t.y, z: t.z, r: t.r, d }; }, mine = G.mine(w), fx = Math.sin(p.yaw), fz = Math.cos(p.yaw), see = (t, far = 3.4, high = 2.6) => { const dx = t.x - p.pos.x, dz = t.z - p.pos.z, d = Math.hypot(dx, dz), y = t.y - p.pos.y; return Math.abs(y - 0.5) < high && d - t.r < far && (d < t.r + 0.2 || (dx * fx + dz * fz) / d > 0.62); }, aim = (...q) => { const h = see(...q); if (h) near(q[0]); return h; };
      const send = (t, n, d) => { if (mine && T - (t.sent || -9) > 1) { t.sent = T; G.emit(n, d); } };
      if (w === 'a') {
        let hit = false; for (const b of D.ice) if (!b.gone && aim(b)) { hit = true; b.heat += dt; if (b.heat > 0.9) send(b, 'melt', { i: b.id }); } const b = D.bowl; if (b.full && aim(b, 3.4, 5.5)) { hit = true; if (b.until - T < 5 * D.long) { b.heat += dt; if (b.heat > 1) send(b, 'boil', {}); } }
        if (!hit) { const c = []; for (const k of D.cells) if (k.until > T && aim(k) && Math.hypot(k.x - p.pos.x, k.z - p.pos.z) > 1.3) { k.heat += dt; if (k.heat > 0.7 && mine && T - (k.hs || -9) > 1) { k.hs = T; c.push(k.id); } } if (c.length) G.emit('thaw', { c }); }
      } else {
        const c = []; for (const k of D.cells) if (k.until - T < 6 * D.long && aim(k, 3.9)) { k.cold += dt; if (k.cold > 0.2 && mine && T - (k.sent || -9) > 1) { k.sent = T; c.push(k.id); } } if (c.length) G.emit('fz', { c }); const f = D.fall, q = D.pan; if (f.until - T < 8 * D.long && aim(f, 3.8, 5.5)) { f.cold += dt; if (f.cold > 0.7) send(f, 'stair', {}); } if (q.until - T < 6 * D.long && aim(q)) { q.cold += dt; if (q.cold > 0.8) send(q, 'cool', {}); }
      }
    }
    // ----- ice that is over
    for (const k of D.cells) if (k.m.visible && T > k.until) { k.m.visible = false; k.m.solid.solid = false; k.cold = 0; G.fx.splash(G.data.v.set(k.x, WY + 0.1, k.z), 0.8); }
    const f = D.fall, on = T < f.until; if (on !== f.on) { f.on = on; for (const m of f.L) { m.visible = on; m.solid.solid = on; } f.s.visible = !on; }
    // ----- the steam lifts, the pan bites, the slide slides
    const b = D.bowl, st = T < b.until; for (const w of ['a', 'b']) {
      const p = G.P[w]; if (!G.mine(w)) continue; const in_ = st && !p.out && Math.hypot(p.pos.x - b.x, p.pos.z - b.z) < 1.95 && p.pos.y < TOP + 2; p.lift = in_ ? 2.5 + cl((TOP + 1 - p.pos.y) * 2.5, -2, 3.8) : 0;
      if (p.on === D.pan.body && T > D.pan.until && !p.out && T - (D['ou' + w] || -9) > 0.6) { D['ou' + w] = T; G.emit('ouch', { w }); }
      if (p.on === D.slide.solid && !p.pull && !p.out) { G.pose(w, 'sit'); p.yaw = 0; G.pull(w, { x: cl(p.pos.x, -1.9, 1.9), y: 0.05, z: 65 }, { speed: 8.5, done: () => { G.pose(w, ''); p.vel.z = 4; } }); D['sl' + w] = true; } if (p.pull && D['sl' + w]) p.pull.x = cl(p.pull.x + p.want.x * dt * 16, -1.9, 1.9); else if (D['sl' + w] && !p.pull) { D['sl' + w] = false; G.pose(w, ''); }
    }
  },

  draw(G, rdt) {
    const D = G.data, T = G.T, P = D.P, dt = rdt, R = Math.random; if (!D.go) D.go = 0; D.go += dt; D.water.update(dt); D.sec.update(); const tick = D.go > 0.03; if (tick) D.go = 0;
    // the two spirits: they fly to the thing in front of their friend and blow at it
    for (const w of ['a', 'b']) { const p = G.P[w], on = D.on[w] && !p.out, S = D.sp[w], t = D.tg[w]; S.update(dt, on, on ? t : null); if (!on || !tick) continue; const s = Math.sin(p.yaw), c = Math.cos(p.yaw), q = S.pos; let dx = s, dy = -0.25, dz = c, v = 5.5 + 2 * R(); if (t) { dx = t.x - q.x; dy = t.y + 0.3 - q.y; dz = t.z - q.z; const l = Math.hypot(dx, dy, dz) || 1; dx /= l; dy /= l; dz /= l; v = 2.2 + 1.6 * R(); } const j = () => (R() - 0.5) * 2.6;
      for (let i = 0; i < 2; i++) if (w === 'a') P.add(q.x + dx * 0.3, q.y - 0.1, q.z + dz * 0.3, dx * v + j(), dy * v + j() * 0.6 + 0.6, dz * v + j(), LOOK.flame[R() * 3 | 0], 0.17, 0.5, { grow: 1.9, to: LOOK.ember, drag: 1.2, k: 0.8 }); else P.add(q.x + dx * 0.3, q.y - 0.1, q.z + dz * 0.3, dx * v + j(), dy * v + j() * 0.5 - 0.3, dz * v + j(), LOOK.frost[R() * 3 | 0], 0.12, 0.6, { grow: 1.5, drag: 1.2, k: 0.8 }); }
    // the ice: comes up with a jump, shakes before it goes, gets smaller while it melts
    for (const k of D.cells) if (k.m.visible) { const u = Math.min(1, (T - k.from) / 0.22), left = k.until - T; k.m.scale.setScalar(u < 1 ? 0.4 + 0.6 * ease(u) + 0.12 * Math.sin(u * Math.PI) : 1); k.m.position.y = -0.67 - (1 - u) * 0.4 + (left < 2 ? 0.05 * Math.sin(T * 34 + k.id) : 0); k.m.rotation.y = left < 2 ? 0.03 * Math.sin(T * 27 + k.id) : 0; }
    for (const b of D.ice) { const u = b.gone ? 1 - ease((T - b.gone) / 0.5) : 1 - 0.18 * Math.min(1, b.heat / 0.9); if (b.gone && u <= 0) b.m.visible = false; else { b.m.scale.set(0.6 + 0.4 * u, Math.max(0.01, u), 0.6 + 0.4 * u); if (tick && (b.heat > 0.05 || b.gone) && R() < 0.5) P.add(b.x + (R() - 0.5) * 2, 0.4 + 2 * R() * u, b.z - 0.7, 0, 1.6, 0, LOOK.steam, 0.22, 0.6, { grow: 1.8, soft: 1, k: 0.5 }); } }
    const f = D.fall, u = f.on ? Math.min(1, (T - f.from) / 0.3) : 0, late = f.on && f.until - T < 2.5; if (f.on) f.L.forEach((m, i) => { const q = i ? ease(u * 1.6 - i * 0.2) : 1; m.scale.set(0.2 + 0.8 * q, 1, 0.2 + 0.8 * q); m.rotation.y = late ? 0.02 * Math.sin(T * 30 + i) : 0; }); else { f.s.scale.x = f.s.scale.z = 1 + 0.08 * Math.sin(T * 17); if (tick && R() < 0.5) P.add(f.x, TOP + 0.15, f.z, (R() - 0.5) * 3, 1.5, (R() - 0.5) * 3, LOOK.spray, 0.13, 0.4, { g: 6, k: 0.6 }); }
    const b = D.bowl; b.w.visible = !!b.full; if (b.full && tick) { const hot = T < b.until; if (hot) { const a = R() * 6.28, r = 1.15 + 0.4 * R(); P.add(b.x + Math.cos(a) * r, 0.2, b.z + Math.sin(a) * r, 0, 5 + R(), 0, LOOK.steam, 0.36, 0.95, { grow: 2, soft: 1, k: 0.85 }); if (R() < 0.4) P.add(b.x + Math.cos(a) * r, 0.2, b.z + Math.sin(a) * r, 0, 4 + R(), 0, 0xc8d4ff, 0.07, 1.1, { k: 0.7 }); } else if (b.heat > 0.1 && R() < 0.6) P.add(b.x + (R() - 0.5) * 2, 0.2, b.z + (R() - 0.5) * 2, 0, 1.6, 0, LOOK.steam, 0.2, 0.5, { grow: 1.6, soft: 1, k: 0.5 }); }
    const q = D.pan, hot = T > q.until; q.hot += ((hot ? 1 : 0) - q.hot) * Math.min(1, dt * 3); q.glow.set(0.12 + 0.6 * q.hot); q.top.material.color.set(H.panCold).lerp(q.c.copy(D.k1).lerp(D.k2, 0.35 + 0.35 * Math.sin(T * 5)), q.hot); if (tick && hot && R() < 0.35) P.add(q.x + (R() - 0.5) * 4, 0, q.z + (R() - 0.5) * 4, 0, 1.3, 0, LOOK.warmAir, 0.09, 0.8, { grow: 1.4, k: 0.7 }); if (tick && q.cold > 0.05 && R() < 0.7) P.add(q.x + (R() - 0.5) * 4, 0, q.z + (R() - 0.5) * 4, 0, 2.4, 0, LOOK.steam, 0.26, 0.7, { grow: 2, soft: 1, k: 0.5 });
    D.fillT.value = T % 600; for (const g of D.glass) { if (g.at < 0) continue; const t = T - g.at, fill = ease((t - 0.25) / 1.7); g.w.visible = fill > 0.01; g.w.scale.y = Math.max(0.001, fill); g.glow.set(0.42 * fill); g.s.visible = t > 0.1 && t < 2.1; const y = g.y + 1.1 + 10 * fill; g.s.position.y = y; g.s.scale.set(1 + 0.06 * Math.sin(T * 19), Math.max(0.01, g.spout - y), 1); g.t.userData.move.cold.rotation.y = 2.4 * ease(t * 3); if (tick && t < 2) P.add(g.x + (R() - 0.5) * 3, y, g.z + (R() - 0.5) * 3, 0, 2.5, 0, LOOK.spray, 0.26, 0.5, { g: 6, k: 0.6 }); }
    const br = D.brush; if (br.up) { const v = ease((T - br.up) / 0.9); br.position.set(0.2 + 7 * v, ROOF + 5 * Math.sin(v * Math.PI) - 9 * v * v, 47.2); br.rotation.z = -2.2 * v; if (v >= 1) br.visible = false; }
    D.duck.position.y = WY - 1.6 + 0.25 * Math.sin(T * 1.1); D.duck.rotation.z = 0.05 * Math.sin(T * 0.9); D.duck2.position.y = WY - 1.1 + 0.2 * Math.sin(T * 1.4 + 1); for (const w of ['a', 'b']) if (D['sl' + w] && tick && R() < 0.8) P.add(G.P[w].pos.x + (R() - 0.5), G.P[w].pos.y + 0.1, G.P[w].pos.z - 0.4, (R() - 0.5) * 2, 1.6, -1, LOOK.spray, 0.13, 0.5, { grow: 1.4, k: 0.6 });
    P.update(dt);
  },
};
