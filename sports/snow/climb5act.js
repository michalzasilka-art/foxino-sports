// The big moments of the new Summit Club and their cameras (Coder 4). climb5.js calls it; what it looks and sounds like beyond that: WD.moment / WD.hit (climb5world.js).
//   gaps   rock without holds on his route: he leaps and hangs on one hand (worlds 1, 3), swings over on a rope (2), leaps with the axes (4)
//   holds  stones fall, the storm blows, the ice breaks: "press and hold", or he slips one move (the three gusts of the old game)
// No question is open while one of them runs: wait() keeps the next one back till he is past it, he climbs faster until then (rush), so little time goes by without one.
// A moment has a camera of its own, at most 3 s, and comes and goes with a cut.
// Rows are counted from the ground (48 a world). His left is +x, the air is at -z.
export const GAPS = [{ id: 'leap', from: 18, to: 22 }, { id: 'swing', from: 78, to: 82 }, { id: 'crevasse', from: 122, to: 126 }, { id: 'grotto', from: 174, to: 178 }];
export const HOLDS = [{ id: 'stones', row: 66, say: 'FALLING STONES!' }, { id: 'storm', row: 108, say: 'STORM!' }, { id: 'ice', row: 162, say: 'THE ICE BREAKS!' }];
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ss = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, lerp = (a, b, t) => a + (b - a) * t;
const hh = (n) => { const x = Math.sin(n * 91.7) * 43758.5453; return x - Math.floor(x); };
// (a hold moment's clock, seconds: what comes is over him from HIT[0] to HIT[1]; he must hold on through GRIP; at JUDGE it is decided)
// (LATE: an early answer may still wait for its holds when he comes to the row: then it starts up to so many rows later)
const LATE = 6, HIT = [1.35, 2.25], GRIP = [1.25, 1.75], JUDGE = 1.95, HOLD_T = 2.8;
export function makeAct(E, S, G) {
  const { THREE, ROW, TOPR, wp, LOW, isLand, startMove, leadOf, snd, over, nextStop, slip, rock, W } = G, WD = () => S.WD, V = () => new THREE.Vector3(), hip = V(), P = V(), L = V(), a = V(), b = V(), q = new THREE.Quaternion(), m4 = new THREE.Matrix4(), one = V().set(1, 1, 1);
  const done = new Set(); let A = null, view = null, back = false, wasFall = null, tFall = 0, said = '';
  const say = (n, k) => { try { WD().moment(n, k); } catch (e) { console.warn(e); } }, hit = (n, at) => { try { WD().hit(n, at.clone()); } catch (e) { console.warn(e); } };
  const clipOf = (C, n) => C.mv && C.mv.clips[n] && C.mv.clips[n].x.up ? C.mv.clips[n] : null;
  const gapAt = (r) => GAPS.find((g) => g.from === r) || null;
  // which clip he plays: { n, c } (null: the old leap or the hang, stretched to the distance)
  const gapClip = (C, g) => { const n = (g.id === 'swing' ? 'climb_swing_' : g.id === 'grotto' ? 'ice_gap_' : 'climb_gap_') + (leadOf(g.from) > 0 ? 'L' : 'R'); return clipOf(C, n) ? n : null; };
  const holdClip = (C, id) => { const n = (id === 'ice' ? 'ice_break_' : 'climb_' + id + '_') + (leadOf(C.hr) > 0 ? 'L' : 'R'); return clipOf(C, n) ? n : null; };
  // ---------- things ----------
  const T = things();
  function things() { const SET = WD().SET, out = {}, mk = (n, k) => { const src = SET.N[n]; if (!src) return null; let mat = null; src.traverse((o) => { if (o.isMesh && !mat) mat = o.material; }); const IM = new THREE.InstancedMesh(SET.geo(n), SET.mats ? SET.mats(n) : mat, k); IM.count = 0; IM.visible = false; IM.frustumCulled = false; IM.userData.noCast = true; IM.instanceMatrix.setUsage(THREE.DynamicDrawUsage); E.scene.add(IM); return IM; };
    out.stones = [0, 1, 2].map((i) => mk('Stone_' + i, [3, 5, 6][i])).filter(Boolean); out.ice = [0, 1, 2].map((i) => mk('IceChunk_' + i, [3, 4, 5][i])).filter(Boolean);
    const g = new THREE.CylinderGeometry(0.017, 0.017, 1, 6, 1, true); g.translate(0, 0.5, 0); out.rope = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ color: 0x18c7b8, roughness: 0.6, emissive: 0x0a5a56, emissiveIntensity: 0.5 }), 12); out.rope.frustumCulled = false; out.rope.userData.noCast = true; out.rope.instanceMatrix.setUsage(THREE.DynamicDrawUsage); out.rope.count = 0; E.scene.add(out.rope);
    // the anchor of the swinging rope: over the gap of world 2, on the rock left of his route
    const g2 = GAPS[1], u = W.u0 + 0.80, h = g2.from * ROW + 3.2; out.at = V().set(u, h, -0.35); if (SET.N.Anchor) { const o = SET.get('Anchor'); o.position.set(u, h + 0.26, -rock(u, h + 0.2, 0.12, 0.12) + 0.01); o.rotation.y = Math.PI; o.traverse((x) => { x.userData.noCast = true; }); E.scene.add(o); out.anchor = o; out.at.z = Math.min(-0.16, o.position.z - 0.05); out.at.y = h; }
    return out; }
  const seg = (i, x, y, r = 1) => { b.subVectors(y, x); const l = b.length(); if (l < 0.01) return i; q.setFromUnitVectors(a.set(0, 1, 0), b.multiplyScalar(1 / l)); m4.compose(x, q, a.set(r, l, r)); T.rope.setMatrixAt(i, m4); return i + 1; };
  // the rope of world 2: hangs and sways, or runs from the anchor to his upper hand and hangs loose from the lower one
  // (let go, it swings on by itself: REL = where it left his hand, since when)
  const pts = Array.from({ length: 9 }, V), REL = { t: 99, x: 0, z: 0 };
  function ropeTick() { const y = E.camera.position.y, on = Math.abs(y - T.at.y) < 14 && S.phase !== 'podium'; if (T.anchor) T.anchor.visible = on; if (!on) { T.rope.count = 0; return; } const C = S.me; let n = 0;
    if (A && A.g && A.g.id === 'swing' && A.hold) { const [up, lo] = A.hold; REL.t = 0; REL.x = (up.x - T.at.x) / Math.max(1, T.at.y - up.y); REL.z = (up.z - T.at.z) / Math.max(1, T.at.y - up.y); n = seg(n, T.at, up); n = seg(n, up, lo); const t = E.T * 4; pts[0].copy(lo); for (let i = 1; i < 5; i++) pts[i].set(lerp(lo.x, T.at.x, i * 0.16) + 0.05 * i * Math.sin(t - i * 0.9), lo.y - 0.36 * i, lo.z - 0.02 * i); for (let i = 0; i < 4; i++) n = seg(n, pts[i], pts[i + 1]); }
    else { const len = 3.9, k = S.wind || 0.1, s = (0.04 + 0.08 * k) * (A && A.g && A.g.id === 'swing' ? 1 - ss(0, 0.22, A.t) : 1) * ss(1, 6, REL.t); REL.t += Math.min(0.05, (E.T || 0) - (REL.T || 0)); for (let i = 0; i <= 6; i++) { const f = i / 6, w = Math.max(0, REL.t - f * f * 0.16), d = Math.cos(w * 1.8) * Math.exp(-w * 0.55), L = len * f / Math.hypot(1, REL.x * d); pts[i].set(T.at.x + L * REL.x * d + s * f * 2.2 * Math.sin(E.T * 1.5 - f * 0.9), T.at.y - L, Math.min(-0.12, T.at.z + L * REL.z * d - 0.12 * f * f - 0.05 * f * (1 + Math.sin(E.T * 1.1)))); } for (let i = 0; i < 6; i++) n = seg(n, pts[i], pts[i + 1]); }
    REL.T = E.T || 0; T.rope.count = n; T.rope.instanceMatrix.needsUpdate = true; void C; }
  const throwIn = (list, f) => { let i = 0; for (const IM of list) { for (let k = 0; k < IM.instanceMatrix.count; k++, i++) { const s = f(i, a); if (s > 0) { q.setFromAxisAngle(b.set(hh(i) - 0.5, hh(i + 9) - 0.5, hh(i + 5) - 0.5).normalize(), E.T * (3 + 5 * hh(i + 3)) + i); m4.compose(a, q, b.set(s, s, s)); } else m4.makeScale(0, 0, 0); IM.setMatrixAt(k, m4); } IM.count = IM.instanceMatrix.count; IM.visible = true; IM.instanceMatrix.needsUpdate = true; } };
  const away = (list) => { for (const IM of list) { IM.visible = false; IM.count = 0; } };
  // stones: from far above, faster and faster, past his back; each one passes him at a time of its own; none comes nearer than 0.45 m to him
  function stonesTick() { const t = A.t, u0 = A.u, y0 = A.y; throwIn(T.stones, (i, o) => { const tp = HIT[0] + (HIT[1] - HIT[0]) * ((i * 0.618) % 1), d = t - tp, y = y0 + 0.3 - 8 * d - (d > 0 ? 4.9 * d * d : 0); if (d > 1.1) return 0; const s = hh(i + 21) < 0.5 ? -1 : 1, x = u0 + s * (0.25 + 1.0 * hh(i + 2)) + 0.12 * Math.sin(d * 7 + i), z = -(0.95 + 0.9 * hh(i + 31) + 0.16 * Math.abs(Math.sin(d * 5 + i)));
      if (!A.seen[i] && d > -0.05) { A.seen[i] = 1; hit('stone', a.set(x, y, z)); if (i % 3 === 0) { snd.crumble(); E.shake(0.3); } if (i % 2) E.spray.emit(P.set(x * 0.7 + u0 * 0.3, y0 + 1.1, -0.3), 5, 0, -1.5, -0.6, 0.7, 0.05); o.set(x, y, z); } o.set(x, y, z); return 1 + 0.5 * hh(i + 41); }); }
  // the ice that breaks away: a plate of chunks round one pick; it shivers, then it goes, turning, into the deep
  function iceTick() { const t = A.t, br = A.br; throwIn(T.ice, (i, o) => { const r = 0.05 + 0.2 * Math.sqrt(hh(i + 3)), w = i * 2.4, x0 = A.pick.x + r * Math.cos(w), y0 = A.pick.y + r * Math.sin(w) * 0.8, z0 = A.pick.z + 0.05; if (t < br) { const k = ss(0.35, 1.2, t); o.set(x0 + 0.006 * k * Math.sin(E.T * 60 + i), y0, z0); return 0.9; }
      const d = t - br - 0.05 * hh(i + 17); if (d < 0) { o.set(x0, y0, z0); return 0.9; } if (d > 1.6) return 0; o.set(x0 + (hh(i + 7) - 0.5) * 1.4 * d, y0 + 0.4 * d - 4.9 * d * d, z0 - (0.7 + 1.3 * hh(i + 11)) * d); return 0.9; }); }
  // ---------- the deep ----------
  // a look down would draw the whole wall under him (137,000 triangles in world 3): a sea of clouds lies CLOUD m under him, what is wholly below it is not drawn
  const CLOUD = 12.5, parts = []; let deepOn = false; for (const w of W5().list || []) { w.root.updateWorldMatrix(true, true); w.root.traverse((o) => { if (!o.isMesh || !o.geometry) return; const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); const B = g.boundingBox.clone().applyMatrix4(o.matrixWorld); parts.push({ o, top: B.max.y, off: false }); }); }
  function W5() { return WD().W || {}; }
  const puffs = (() => { const g = new THREE.IcosahedronGeometry(1, 2), n = 24, IM = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ vertexShader: 'varying vec3 n; varying float y; void main() { n = normalize(mat3(instanceMatrix) * normal); y = position.y; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0); }', fragmentShader: 'varying vec3 n; varying float y; void main() { vec3 N = normalize(n); float l = smoothstep(0.30, 0.98, dot(N, normalize(vec3(0.42, 0.88, -0.12)))); vec3 c = mix(vec3(0.44, 0.52, 0.82), vec3(0.93, 0.95, 1.0), l); gl_FragColor = vec4(c, 1.0);\n#include <colorspace_fragment>\n}' }), n);
    for (let i = 0; i < n; i++) { const row = Math.floor(i / 7), x = (i % 7 - 3) * 3.3 + (row % 2) * 1.6 + (hh(i) - 0.5) * 1.6, z = -0.6 - row * 2.9 + (hh(i + 50) - 0.5) * 1.4, r = 2.1 + 1.5 * hh(i + 20); m4.compose(a.set(x, -r * 0.42 + 0.8 * (hh(i + 80) - 0.5), z), q.identity(), b.set(r * 1.25, r * 0.72, r)); IM.setMatrixAt(i, m4); } IM.name = 'Act_clouds'; IM.frustumCulled = false; IM.userData.noCast = true; IM.visible = false; E.scene.add(IM); return IM; })();
  function deep(on, y) { if (on === deepOn) return; deepOn = on; const lv = y - CLOUD, use = on && lv > 3; puffs.visible = use; if (use) puffs.position.set(W.u0, lv, 0); for (const p of parts) { if (use && p.top < lv - 0.5) { if (p.o.visible) { p.o.visible = false; p.off = true; } } else if (p.off) { p.o.visible = true; p.off = false; } } }
  // ---------- a gap ----------
  function leap(C, g) { const n = gapClip(C, g), c = n ? C.mv.clips[n] : null, dur = c ? c.dur : g.id === 'swing' ? 2.4 : 1.4; C.hr = g.to; C.gap = { n, N: g.to - g.from }; startMove(C, 'gap', dur); const x = (c && c.x) || {};
    A = { g, id: g.id, t: 0, dur, u: C.u, y0: g.from * ROW, y1: g.to * ROW, launch: x.launch ?? x.letgo ?? (g.id === 'swing' ? 1.7 : 0.35), catch: x.catch ?? 0.6 * dur, ropeL: x.ropeL, ropeR: x.ropeR, seen: {}, cut: true }; said = g.id; }
  function gapTick(C, rdt) { const t = (A.t = C.p * C.dur), k = cl(t / A.dur, 0, 1); say(A.id, k);
    if (!A.seen.l && t >= A.launch) { A.seen.l = 1; snd.leap(); C.B.hips.getWorldPosition(hip); hit(A.id === 'swing' ? 'letgo' : 'launch', hip); E.spray.emit(P.set(C.u, hip.y - 0.7, -0.25), 9, 0, -1.2, -1.2, 0.9, 0.06); }
    if (!A.seen.c && t >= A.catch) { A.seen.c = 1; snd.grip(); snd.scrape(); const h = C.B[leadOf(C.hr) > 0 ? 'handL' : 'handR'].getWorldPosition(P); hit('catch', h); E.shake(0.35); E.spray.emit(h, 10, 0, -0.8, -0.8, 0.8, 0.05); E.pop(A.id === 'swing' ? 'WOW!' : 'GOT IT!', a.copy(hip.setFromMatrixPosition(C.B.hips.matrixWorld)).add(b.set(0, -1.15, 0)).clone(), 'good'); }
    // (a breath of slow motion while he flies and while he catches)
    E.slow = t > A.launch + 0.1 && t < A.catch + 0.12 ? 0.5 : 1;
    C.gapOut = A.id === 'swing' && A.ropeR ? 0.42 * ss(0.62, 1.15, t) * (1 - ss(1.65, 2.25, t)) : 0;   /* (round the pillar on his left) */
    if (A.id === 'swing') { const L0 = A.ropeL, R0 = A.ropeR, on = (w) => w && t >= w[0] - 0.04 && t <= w[1]; const hl = on(L0), hr = on(R0); if (hl || hr) { const l = C.B.midL || C.B.handL, r = C.B.midR || C.B.handR; (l || r) && l.getWorldPosition(a); r.getWorldPosition(b); const U = V().copy(hl && (!hr || a.y > b.y) ? a : b), D = V().copy(hl && hr ? (a.y > b.y ? b : a) : U).add(P.set(0, -0.06, 0)); if (!A.hold) hit('rope', U); A.hold = [U, D]; } else A.hold = null; }
    if (C.st !== 'gap') end(); void rdt; }
  // ---------- something to hold on through ----------
  function start(C, h) { done.add(h.id); const n = holdClip(C, h.id), c = n ? C.mv.clips[n] : null; C.brace = n; startMove(C, 'brace', c ? c.dur : HOLD_T); C.B.hips.getWorldPosition(hip); S.hold = { t: 0, grip: 0 }; S.taps = 0;
    A = { h, id: h.id, t: 0, dur: C.dur, u: C.u, y: hip.y, seen: {}, cut: true, br: (c && c.x.break) || 1.5 }; const s = leadOf(C.hr); A.pick = V(); C.B[s > 0 ? 'handR' : 'handL'].getWorldPosition(A.pick); A.pick.y += 0.2; A.pick.z = -rock(A.pick.x, A.pick.y, 0.05, 0.05); E.banner(h.say, 'press and hold', 1500); snd.gust(); if (h.id === 'ice') hit('crack', A.pick); }
  function holdTick(C, dt) { const H = S.hold; A.t += dt; H.t = A.t; const t = A.t; say(A.id, cl(t / A.dur, 0, 1)); if (S.held && t > GRIP[0] && t < GRIP[1]) H.grip += dt;
    if (A.id === 'stones') stonesTick(); if (A.id === 'ice') { iceTick(); if (!A.seen.k && t >= 1.04) { A.seen.k = 1; hit('crack', A.pick); snd.scrape(); E.shake(0.3); E.spray.emit(A.pick, 8, 0, -0.6, -0.8, 0.7, 0.05); } if (!A.seen.b && t >= A.br) { A.seen.b = 1; snd.crumble(); hit('icebreak', A.pick); E.shake(0.7); E.spray.emit(A.pick, 26, 0, 0.4, -1.6, 1.1, 0.07); E.slow = 0.45; } if (A.seen.b && t > A.br + 0.35) E.slow = 1; }
    if (A.id === 'storm' && t > HIT[0] && t < HIT[1]) E.shake(0.16);
    if (!A.seen.j && t >= JUDGE) { A.seen.j = 1; if (H.grip >= 0.3) { E.pop('HELD ON!', over(C), 'good'); snd.held(); } else if (slip(C)) { E.pop('SLIP!', over(C), 'bad', 'hold on next time'); E.shake(0.5); A.lost = 1; } }
    if (t >= A.dur || C.st !== 'brace' && !A.lost || A.lost && t > JUDGE + 0.9) end(); }
  function end() { if (A) say(A.id, 1); if (A && A.h) S.hold = null; E.slow = 1; away(T.stones); away(T.ice); A = null; back = true; }
  // ---------- cameras ----------
  // (from the side at a leap, from below on the rope, from above over the crevasse, from below in the grotto; each keeps his whole body and the way he goes in the picture, upright and sideways)
  const K = { pos: V(), look: V(), k: 7, fov: 58, cut: false }, set = (px, py, pz, lx, ly, lz, k, fov) => { K.pos.set(px, py, pz); K.look.set(lx, ly, lz); K.k = k; K.fov = fov; return K; };
  const eye = {
    leap: (u, h, t) => set(u - 2.75 + 0.25 * t, A.y0 - 0.35 + 0.2 * t, -3.3 + 0.2 * t, lerp(u, h.x, 0.6) - 0.08, lerp(h.y, (A.y0 + A.y1) / 2 - 0.5, 0.4) + 0.25, -0.35, 6, 56),
    swing: (u, h, t) => set(u + 4.9 - 0.12 * t, A.y0 - 0.9 + 0.3 * t, -4.3 + 0.1 * t, lerp(u + 0.25, h.x, 0.5), lerp(h.y, (A.y0 + A.y1) / 2 - 0.5, 0.5) + 0.35, -0.75, 7, 50),
    crevasse: (u, h, t) => set(u - 0.95, A.y1 + 1.75 + 0.12 * t, -2.35, lerp(u, h.x, 0.5) + 0.12, lerp(h.y, A.y0 - 0.9, 0.55), -0.25, 6, 60),
    grotto: (u, h, t) => set(u - 1.25 + 0.15 * t, A.y0 - 2.5 + 0.15 * t, -2.3, u + 0.05, h.y + 0.4, -0.3, 6, 50),
    stones: (u, h, t) => innerWidth > innerHeight ? set(u - 1.35, h.y - 1.0, -3.5 + 0.12 * t, lerp(u, h.x, 0.6) + 0.62, h.y + 0.32, -0.55, 5, 62) : set(u - 1.35, h.y - 1.4, -3.15 + 0.12 * t, lerp(u, h.x, 0.6) - 0.09, h.y + 0.86, -0.55, 5, 62),
    storm: (u, h, t) => set(u - 2.9 + 0.2 * t, A.y - 0.75, -4.45 + 0.15 * t, lerp(u - 0.08, h.x, 0.75), lerp(A.y, h.y, 0.6) + 0.3, -0.45, 5, 56),
    ice: (u, h, t) => { const s = A.pick.x < u ? -1 : 1; return set(u + s * (1.3 - 0.12 * t), A.y + 1.55, -3.0, lerp(u + s * 0.25, h.x, 0.4), lerp(A.y, h.y, 0.5) + 0.12, -0.35, 5, 58); } };   // (from the side where the ice breaks: he swings away from the lens)
  // the camera for this frame, or null: the game's own
  function look(C, rdt) { K.cut = false; if (A && !A.off) { C.B.hips.getWorldPosition(hip); const v = eye[A.id](A.u, hip, A.t); v.cut = A.cut; A.cut = false; view = A.id; deep(A.id === 'crevasse', A.y1 || 0); hud(true); return v; }
    // he falls: from above, the deep under him, then the game's camera goes down with him
    if (C.fall) { if (wasFall !== C.fall) { wasFall = C.fall; tFall = 0; } tFall += rdt; if (tFall < 1.15 && S.phase === 'climb') { C.B.hips.getWorldPosition(hip); if (tFall <= rdt * 1.5) { A0.copy(hip); } const v = set(A0.x - 0.95, A0.y + 1.7, -2.9, hip.x, Math.min(hip.y, A0.y - 0.6), -0.6, 9, 60); v.cut = tFall <= rdt * 1.5; view = 'fall'; deep(true, A0.y); hud(true); return v; } if (view === 'fall') back = true; }
    view = null; deep(false, 0); hud(false); if (back) { back = false; K.back = true; } else K.back = false; return null; }
  // the top: first his face as he comes over the edge, the clouds under him; then the sun right behind him while he throws his arms up, and the lens draws back
  const SUNP = V(), OFF = V(); let sunM = null, sumT = 0; const FACE = 1.95;
  const rays = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, toneMapped: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, k: { value: 0 } }, vertexShader: 'varying vec2 p; void main() { p = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying vec2 p; uniform float t, k; void main() { float r = length(p), a = atan(p.y, p.x), f = max(0.0, 1.0 - r); float s = 0.5 + 0.5 * sin(a * 9.0 + t * 0.35), q = 0.5 + 0.5 * sin(a * 14.0 - t * 0.22 + 1.3); float g = f * f * f * 0.95 + f * f * (s * s * 0.34 + q * q * q * 0.26) * smoothstep(0.03, 0.22, r); gl_FragColor = vec4(vec3(1.0, 0.86, 0.60) * g * k, 1.0); }' }));
  rays.name = 'Act_rays'; rays.visible = false; rays.scale.setScalar(46); rays.renderOrder = 3; E.scene.add(rays);
  function top(C, rdt) { const t0 = sumT; sumT += rdt; K.cut = t0 === 0 || (t0 < FACE && sumT >= FACE); if (t0 === 0) document.body.classList.add('act5top'); say('summit', cl(sumT / 3.4, 0, 1)); const R = C.root.position, h = C.B.head.getWorldPosition(a), L = innerWidth > innerHeight, x = R.x, y = R.y; view = 'summit';
    if (sumT < FACE) return set(x - 1.35 + 0.1 * sumT, y + 1.12 + 0.12 * sumT, R.z + 2.5 + 0.35 * sumT, h.x + 0.1, y + (L ? 1.12 : 1.3), R.z - 0.1, 9, 54);
    if (!sunM) { E.scene.traverse((o) => { if (o.name === 'Sun' && o.isMesh) sunM = o; }); if (sunM) { sunM.geometry.computeBoundingBox(); } } const q = sumT - FACE, d = (L ? 3.5 : 3.7) + 1.5 * (1 - Math.exp(-0.7 * q)); if (sunM) { sunM.geometry.boundingBox.getCenter(SUNP).applyMatrix4(sunM.matrixWorld); SUNP.sub(h).normalize(); } else SUNP.set(-0.15, 0.17, 0.97); OFF.set(-SUNP.z, 0, SUNP.x).multiplyScalar(0.27);
    rays.visible = true; rays.position.copy(h).addScaledVector(SUNP, 60); rays.quaternion.copy(E.camera.quaternion); rays.material.uniforms.t.value = sumT * 2; rays.material.uniforms.k.value = Math.min(1, q * 1.6);
    return set(x + OFF.x - SUNP.x * d, y + 1.72 - SUNP.y * d * (1 - 0.18 * Math.min(1, q / 2)), R.z + OFF.z - SUNP.z * d, x, y + (L ? 1.25 : 1.75), R.z, 6, 56); }
  // (below the edge of the top: what stands behind it, under the line of sight over the edge, is not drawn: 15 to 25 thousand triangles behind the ice)
  let kids = null; const EDGE = [70.35, 0.5];
  function sight() { const t = WD().top; if (!t || !t.root || !t.root.visible) return; if (!kids) { kids = []; const B = new THREE.Box3(); t.root.updateWorldMatrix(true, true); for (const n of ["Podium", "Deck", "TopThings", "Folk_T0_wave", "Folk_T1_cheer"]) t.root.traverse((o) => { if (o.name === n) { B.setFromObject(o); kids.push({ o, y: B.max.y + 0.12, z: B.min.z }); } }); }
    const c = E.camera.position, m = c.y < EDGE[0] && c.z < EDGE[1] - 0.5 && S.phase !== "podium" ? (EDGE[0] - c.y) / (EDGE[1] - c.z) : -9; for (const k of kids) k.o.visible = m < -8 || k.y > EDGE[0] + (k.z - EDGE[1]) * m; }
  // (what is out of the picture is not drawn: three.js asks only a ball round a piece, and the camp, the spectators and tall pieces of wall are long; here a box, right before every picture, for its own lens)
  let big = null; const FR = new THREE.Frustum(), PM = new THREE.Matrix4(), was = E.scene.onBeforeRender;
  E.scene.onBeforeRender = function (R, sc, cam, ...x) { if (was) was.call(this, R, sc, cam, ...x); if (!S.me || S.phase === "menu") return; if (!big) { big = []; const seen = new Set(), add = (root) => root && root.traverse((o) => { if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || seen.has(o)) return; seen.add(o); const g = o.geometry, n = (g.index ? g.index.count : g.attributes.position.count) / 3; if (n < 160) return; if (!g.boundingBox) g.computeBoundingBox(); o.updateWorldMatrix(true, false); big.push({ o, b: g.boundingBox.clone().applyMatrix4(o.matrixWorld).expandByScalar(0.35), m: o.layers.mask }); }); for (const w of WD().W.list) add(w.root); add(WD().top && WD().top.root); }
    FR.setFromProjectionMatrix(PM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); for (const k of big) k.o.layers.mask = FR.intersectsBox(k.b) ? k.m : 0; };
  const A0 = V(); let hudOff = false; if (!document.getElementById('actCss')) { const st = document.createElement('style'); st.id = 'actCss'; st.textContent = '#hrtRow,#clRace,#clHearts{transition:opacity .18s}body.act5 #hrtRow,body.act5 #clRace,body.act5 #clHearts{opacity:0!important}html[data-fx] body.act5top #banner,html[data-fx] body.act5top #banner.cm-lift{top:15%!important;bottom:auto!important}@media (orientation:landscape){html[data-fx] body.act5top #banner,html[data-fx] body.act5top #banner.cm-lift{top:12%!important;font-size:44px!important}}'; document.head.appendChild(st); }
  const hud = (off) => { if (off !== hudOff) { hudOff = off; document.body.classList.toggle('act5', off); } };   // (a moment: the hearts and the race bar step aside)
  return { gapAt, leap, K, get on() { return !!A; }, get id() { return A ? A.id : ''; }, get t() { return A ? A.t : 0; }, T,
    // is something ahead before the next question's holds? then the question waits, he hurries
    wait(C) { const r = C.hr, next = nextStop(); return !!A || GAPS.some((g) => r <= g.from && next > g.from) || HOLDS.some((h) => !done.has(h.id) && r <= h.row + LATE && next > h.row); },
    tick(E1, C, dt, rdt) { if (!A && C.st === 'idle' && !S.q) { const h = HOLDS.find((x) => C.hr >= x.row && C.hr <= x.row + LATE && !done.has(x.id)); if (h) start(C, h); } if (A) { if (A.g) gapTick(C, rdt); else holdTick(C, dt); } },
    after() { ropeTick(); },
    late() { sight(); if (!deepOn) return; const t = WD().top; if (t && t.root) t.root.visible = false; if (t && t.heli) t.heli.visible = false; },
    over: (a, b) => GAPS.some((g) => g.from > a && g.from < b) || HOLDS.some((h) => !done.has(h.id) && h.row > a && h.row < b),   // (does a jump from row a to row b go over the beginning of something?)
    look, top, shot: () => view, last: () => said,
    reset() { A = null; view = null; sumT = 0; REL.t = 99; rays.visible = false; document.body.classList.remove('act5top'); back = false; wasFall = null; deep(false, 0); hud(false); done.clear(); S.hold = null; E.slow = 1; away(T.stones); away(T.ice); } };
}
