// TINY TEAM 2 · the word gate of the kit on top of G.gate (Coder 1, 23 Dec 2026). The rules, the solids and the cards stay those of play.js; what one SEES is Blender C's gate with the round doors, and Coder 5's gatelife.js moves it.
//   const g = kitGate(G, K, { x, z, yaw, wall: 8, … })      the same options as G.gate(…)         g.T = the gate of play.js (a promise, as always)          in every picture:  g.tick(rdt)
//   colours = the three doors. When the words are colours (T.plain) all three get the same neutral one
import * as THREE from '/penalty/lib/three.module.min.js';
import { gateLife } from './gatelife.js?v=1';
import { makeClay } from './forms.js?v=1';
import { PEARL, SMOKE, USE } from './future.js?v=1';
import { between } from './pieces.js?v=1';
const HUES = [0xe23a2e, 0xffb01f, 0x2f6cf0], PLAIN = new THREE.Color(0xc9cde0), FONT = "Nunito, 'Segoe UI', sans-serif", SCALE = 2.03 / 2.5, HIDE = new THREE.MeshBasicMaterial({ visible: false }); HIDE.name = 'Future_none';   // (the doors of play.js stand 2.03 m apart, those of the model 2.5)
const label = () => { const c = document.createElement('canvas'); c.width = 512; c.height = 160; const g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.flipY = false; const m = new THREE.MeshBasicMaterial({ map: t, fog: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 }); m.name = 'Future_word';
  return { m, say(s) { if (s === m.userData.s) return; m.userData.s = s; g.fillStyle = '#f7faff'; g.fillRect(0, 0, 512, 160); let z = 118; g.font = `900 ${z}px ${FONT}`; while (z > 30 && g.measureText(s).width > 450) { z -= 4; g.font = `900 ${z}px ${FONT}`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#1c2350'; g.fillText(s, 256, 86); t.needsUpdate = true; } }; };
// what play.js makes brings warm lamps with a halo; in daylight they are white spots, so they stay out
export function plainLight(G, f) { const M = G.mag, q = { x: 0, y: 0, z: 0, k: 0, on: 0, with: [], base: [], set() {}, move() {}, tone() {} }, a = M && M.glow, b = M && M.lamp; if (M) { M.glow = () => ({ ...q }); M.lamp = () => ({ ...q, with: [{ ...q }] }); } try { return f(); } finally { if (M) { M.glow = a; M.lamp = b; } } }
export function kitGate(G, K, o = {}) {
  const n0 = G.root.children.length, T = plainLight(G, () => G.gate(o)), old = G.root.children.slice(n0), store = new THREE.Group(); store.visible = false; store.userData.noWarm = true; G.root.add(store);
  for (const m of old) { if (!m.isMesh) continue; m.material = m.name === 'door' ? HIDE.clone() : HIDE; m.castShadow = m.receiveShadow = false; m.userData.noCast = true; for (const c of [...m.children]) store.add(c); }
  const root = K.thing('gate', { colours: { 1: HUES[0], 2: HUES[1], 3: HUES[2] } }), L = gateLife(root); K.things[K.things.length - 1].r = o.near3 ?? -1.6;   /* (its fine form up to 10 m) */ root.position.set(o.x, o.y || 0, o.z); root.rotation.y = o.yaw || 0; root.scale.setScalar(SCALE); G.root.add(root);
  // the words: on the glass of each sign, before and behind. One reads the words, for the other one there is a "?"
  const ask = label(); ask.say('?'); const signs = [1, 2, 3].map((n) => { const w = label(), W = [], Q = []; for (const s of ['', '-back']) { const at = root.getObjectByName(`gate-word-${n}${s}`); if (!at) continue; const f = at.isMesh ? at : at.getObjectByProperty('isMesh', true); for (const [l, M] of [[w, W], [ask, Q]]) { const m = new THREE.Mesh(f.geometry, l.m); m.userData.noCast = m.userData.own = true; m.renderOrder = 3; m.name = 'word'; f.add(m); M.push(m); } } return { w, W, Q }; });
  // the sides up to the wall's width
  const side = [], half = (o.wall || 0) / 2, w = half - 4 * SCALE; if (w > 0.1) { const c = makeClay({ thin: G.E.low ? 0.6 : 1 }); for (const s of [-1, 1]) { const x = s * (half - w / 2); c.box({ x, w: w - 0.04, h: 2.3, d: 0.62, r: 0.16, color: PEARL, k: 'shell' }); c.box({ x, y: 2.3, w: w * 0.7, h: 0.1, d: 0.42, r: 0.05, color: SMOKE, k: 'dark' }); c.ball({ x, y: 2.36, r: 0.2, n: 10, color: USE, k: 'glow' }); c.box({ x, y: 0.5, z: -0.31, w: 0.09, h: 1.3, d: 0.04, r: 0.02, color: USE, k: 'glow', grad: 0 }); } const m = c.mesh({ name: 'gatesides', cast: false }); m.position.copy(root.position); m.rotation.y = root.rotation.y; G.root.add(m); side.push(m); }
  const me = K.things[K.things.length - 1], wall = { x: o.x, z: o.z, yaw: o.yaw, w: o.wall || 7, hi: 3 }; let hid = 0;
  // neutral doors
  const lids = []; root.traverse((m) => { if (!m.isMesh || !/^gate-(far-)?door/.test(m.name || (m.parent && m.parent.name) || '')) return; const a = m.geometry.attributes.color; if (a) lids.push([a, a.array.slice()]); }); let plain = false, was = '';
  const paint = (on) => { plain = on; for (const [a, c] of lids) { if (!on) a.array.set(c); else for (let i = 0; i < c.length; i += 3) { const l = Math.min(1, Math.max(c[i], c[i + 1], c[i + 2]) * 1.15); a.array[i] = PLAIN.r * l; a.array[i + 1] = PLAIN.g * l; a.array[i + 2] = PLAIN.b * l; } a.needsUpdate = true; } };
  const see = () => { const w = T.state === 'ask' ? G.other(T.reader) : null; signs.forEach((s, i) => { if (T.q && T.q.words[i]) s.w.say(T.q.words[i].text); const open = T.state === 'open' && T.q && T.q.correct === i; for (const m of s.W) { m.visible = !!w || open; G.only(w, m); } for (const m of s.Q) { m.visible = !open; G.only(w ? T.reader : null, m); } }); };
  return { T, root, life: L, tick(rdt) { const k = T.state + T.reader + (T.q ? T.q.before : ''); if (k !== was) { was = k; see(); if (plain !== !!T.plain) paint(!!T.plain); } L.mind(T, rdt, [G.P.a, G.P.b]);
    // it is not drawn for the lens it stands before (h: bit 0 = the only lens, bits 1 and 2 = the two halves; the layers of the core have the same bits)
    const W = window.TT.view(), two = W.length > 1; let h = 0; W.forEach((v, i) => { if (between(v.cam.position, G.P[v.who].pos, wall)) h |= two ? 2 << i : 7; }); if (h !== hid) was = ''; if (!h && !hid) return; hid = h; if (me.mask < 0) return;
    for (const m of me.nearM) m.layers.mask = ((me.mask >> 3) || 1) & ~h; for (const m of me.farM) m.layers.mask = ((me.mask & 7) || 1) & ~h; for (const m of side) m.layers.mask = h ? 7 & ~h & (two ? 6 : 0) : 1;
    if (h) for (const s of signs) for (const m of [...s.W, ...s.Q]) m.layers.mask = (m.layers.mask === 1 && two ? 6 : m.layers.mask) & ~h; } };
}
