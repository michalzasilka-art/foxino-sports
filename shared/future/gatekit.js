// FUTURE KIT · the word gate on top of the G.gate of a game (Coder 1, 23 Dec 2026). The rules, the solids and the cards are those of the game; what one SEES is the gate of kit.glb with the round doors (Blender C), and gatelife.js moves it.
//   the game gives (host.js): view()      and in G: root, E, P, only(who, mesh), other(who), gate(o) -> T { state: 'idle' | 'ask' | 'no' | 'open', reader: 'a' | 'b', q: { words: [{ text }], correct }, plain }
//   const g = kitGate(G, K, { x, z, yaw, wall: 8, … })      the same options as G.gate(…)         g.T = the gate of the game (a promise, as always)          in every picture:  g.tick(rdt)
//   colours = the three doors. When the words are colours (T.plain) all three get the same neutral one
// THE DOORS ARE THE QUESTION (24 Dec 2026, notes CLEAR-AND-ALIVE.md): kitGate(G, K, { …, both: true, right(T, door, w), wrong(T, door, w) })
//   it never asks by itself; the level opens it on both devices:  T.open_({ words: [{ text } | null, …3], correct, task })   null = this door stays shut and empty. Both players see it and both may choose. The words themselves are labels of the level (tasktags.js): T.sign(i, v) = the top of door i, there its label stands
//   a wrong door says no and stays grey, the same question stays; nobody loses anything. The boards of the gate are away, there is never a "?". The cards are those of the level
import * as THREE from '/penalty/lib/three.module.min.js';
import { gateLife } from './gatelife.js?v=1';
import { makeClay } from './forms.js?v=1';
import { PEARL, SMOKE, USE } from './future.js?v=1';
import { between } from './pieces.js?v=1';
import { host } from './host.js?v=1';
const HUES = [0xe23a2e, 0xffb01f, 0x2f6cf0], PLAIN = new THREE.Color(0xc9cde0), FONT = "Nunito, 'Segoe UI', sans-serif", SCALE = 2.03 / 2.5, HIDE = new THREE.MeshBasicMaterial({ visible: false }); HIDE.name = 'Future_none';   // (the doors of a game stand 2.03 m apart, those of the model 2.5)
const label = () => { const c = document.createElement('canvas'); c.width = 512; c.height = 160; const g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.flipY = false; const m = new THREE.MeshBasicMaterial({ map: t, fog: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 }); m.name = 'Future_word';
  return { m, say(s) { if (s === m.userData.s) return; m.userData.s = s; g.fillStyle = '#f7faff'; g.fillRect(0, 0, 512, 160); let z = 118; g.font = `900 ${z}px ${FONT}`; while (z > 30 && g.measureText(s).width > 450) { z -= 4; g.font = `900 ${z}px ${FONT}`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#1c2350'; g.fillText(s, 256, 86); t.needsUpdate = true; } }; };
// what the game makes may bring warm lamps with a halo (G.mag); in daylight they are white spots, so they stay out
export function plainLight(G, f) { const M = G.mag, q = { x: 0, y: 0, z: 0, k: 0, on: 0, with: [], base: [], set() {}, move() {}, tone() {} }, a = M && M.glow, b = M && M.lamp; if (M) { M.glow = () => ({ ...q }); M.lamp = () => ({ ...q, with: [{ ...q }] }); } try { return f(); } finally { if (M) { M.glow = a; M.lamp = b; } } }
export function kitGate(G, K, o = {}) {
  const n0 = G.root.children.length, T = plainLight(G, () => G.gate(o)), old = G.root.children.slice(n0), store = new THREE.Group(); store.visible = false; store.userData.noWarm = true; G.root.add(store);
  for (const m of old) { if (!m.isMesh) continue; m.material = m.name === 'door' ? HIDE.clone() : HIDE; m.castShadow = m.receiveShadow = false; m.userData.noCast = true; for (const c of [...m.children]) store.add(c); }
  const root = K.thing('gate', { colours: { 1: HUES[0], 2: HUES[1], 3: HUES[2] } }), L = gateLife(root); K.things[K.things.length - 1].r = o.near3 ?? -1.6;   /* (its fine form up to 10 m) */ root.position.set(o.x, o.y || 0, o.z); root.rotation.y = o.yaw || 0; root.scale.setScalar(SCALE); G.root.add(root);
  // the words: on the glass of each sign, before and behind. One reads the words; for the other one, who has the sentence, the signs stay empty (25 Dec 2026: no "?" in the picture, his card says "READ IT TO …")
  const signs = [1, 2, 3].map((n) => { const w = label(), W = []; for (const s of [`gate-word-${n}`, `gate-word-${n}-back`, `gate-far-word-${n}`, `gate-far-word-${n}-back`]) { const at = root.getObjectByName(s);   /* (on the fine form and on the light one) */ if (!at) continue; const f = at.isMesh ? at : at.getObjectByProperty('isMesh', true); const m = new THREE.Mesh(f.geometry, w.m); m.userData.noCast = m.userData.own = true; m.renderOrder = 3; m.name = 'word'; f.add(m); W.push(m); } return { w, W }; });
  // the sides up to the wall's width
  const side = [], half = (o.wall || 0) / 2, w = half - 4 * SCALE; if (w > 0.1) { const c = makeClay({ thin: G.E.low ? 0.6 : 0.8, hard: G.E.low ? 0.17 : 0 }); for (const s of [-1, 1]) { const x = s * (half - w / 2); c.box({ x, w: w - 0.04, h: 2.3, d: 0.62, r: 0.16, color: PEARL, k: 'shell' }); c.box({ x, y: 2.3, w: w * 0.7, h: 0.1, d: 0.42, hard: true, color: SMOKE, k: 'dark' }); c.ball({ x, y: 2.36, r: 0.2, n: 6, color: USE, k: 'glow' }); for (const f of [-1, 1]) c.box({ x, y: 0.5, z: f * 0.31, w: 0.09, h: 1.3, d: 0.04, hard: true, color: USE, k: 'glow', grad: 0 }); } const m = c.mesh({ name: 'gatesides', cast: false }); m.position.copy(root.position); m.rotation.y = root.rotation.y; G.root.add(m); side.push(m); }
  const me = K.things[K.things.length - 1], wall = { x: o.x, z: o.z, yaw: o.yaw, w: o.wall || 7, hi: 3 }; let hid = 0, since = 0, gone = false;
  // neutral doors
  const lids = []; root.traverse((m) => { if (!m.isMesh || !/^gate-(far-)?door/.test(m.name || (m.parent && m.parent.name) || '')) return; const a = m.geometry.attributes.color; if (a) lids.push([a, a.array.slice()]); }); let plain = false, was = '';
  const paint = (on) => { plain = on; for (const [a, c] of lids) { if (!on) a.array.set(c); else for (let i = 0; i < c.length; i += 3) { const l = Math.min(1, Math.max(c[i], c[i + 1], c[i + 2]) * 1.15); a.array[i] = PLAIN.r * l; a.array[i + 1] = PLAIN.g * l; a.array[i + 2] = PLAIN.b * l; } a.needsUpdate = true; } };
  const see = () => { if (o.both) { for (const s of signs) for (const m of s.W) m.visible = false; return; } const ask = T.state === 'ask' || T.state === 'no', one = G.mode === 'solo', w = ask && !one ? G.other(T.reader) : null; /* (alone one sees the question and the words, whoever one is) */ signs.forEach((s, i) => { if (T.q && T.q.words[i]) s.w.say(T.q.words[i].text); const open = T.state === 'open' && !gone && T.q && T.q.correct === i; for (const m of s.W) { m.visible = ask || open; G.only(w, m); } }); };   // (before a question the signs are empty)
  if (o.both) doors(G, T, o, old.filter((m) => m.name === 'door'), root, () => L);
  return { T, root, life: L, tick(rdt) { const k = T.state + T.reader + (T.q ? T.q.before : ''); if (k !== was) { was = k; since = 0; see(); if (plain !== !!T.plain) paint(!!T.plain); if (T.state === 'no' && !o.both) for (const w of ['a', 'b']) G.card(w, 'gate', '<b>Not this door!</b>'); } since += rdt; if (T.state === 'open' && !gone && since > 2.2) { gone = true; see(); }   /* (the word of an open door goes away with its sentence: it stood there beside the next question) */ L.mind(T, rdt, [G.P.a, G.P.b]);
    // it is not drawn for the lens it stands before (h: bit 0 = the only lens, bits 1 and 2 = the two halves; the layers of the core have the same bits)
    const W = host().view(), two = W.length > 1; let h = 0; W.forEach((v, i) => { if (between(v.cam.position, G.P[v.who].pos, wall)) h |= two ? 2 << i : 7; }); if (h !== hid) was = ''; if (!h && !hid) return; hid = h; if (me.mask < 0) return;
    for (const m of me.nearM) m.layers.mask = ((me.mask >> 3) || 1) & ~h; for (const m of me.farM) m.layers.mask = ((me.mask & 7) || 1) & ~h; for (const m of side) m.layers.mask = h ? 7 & ~h & (two ? 6 : 0) : 1;
    if (h) for (const s of signs) for (const m of s.W) m.layers.mask = (m.layers.mask === 1 && two ? 6 : m.layers.mask) & ~h; } };
}
// ---------- the doors as the question: the solids and the way they open are those of the game, who may choose and what a wrong door does is decided here
function doors(G, T, o, D, root, life) {
  T.asked = true; const on = T._on, tick = T._tick, wait = { a: 0, b: 0 }, id = T.id, mute = (f, ...names) => { const was = names.map((n) => G[n]); names.forEach((n) => { G[n] = () => {}; }); try { return f(); } finally { names.forEach((n, i) => { G[n] = was[i]; }); } };
  T.bad = [false, false, false]; T.ask = () => {}; T.sign = (i, v) => { const lx = 2.03 * (1 - i), a = o.yaw || 0; return v.set(o.x + lx * Math.cos(a), (o.y || 0) + 2.3, o.z - lx * Math.sin(a)); };
  root.traverse((m) => { if (/^gate-(far-)?(sign|word)-\d/.test(m.name)) m.visible = false; });   /* (one door, one answer: no empty board over a door. The label of the level stands right on it) */
  T.open_ = (q) => { T.bad = [0, 1, 2].map((i) => !q.words[i]); mute(() => on({ k: 'ask', q: { before: '', after: '', ...q, words: [0, 1, 2].map((i) => q.words[i] || { text: '' }) }, r: 'a' }), 'card', 'say'); T.tries = 0; };
  T._on = (d) => { if (d.k !== 'go') { mute(() => on(d), 'card', 'say'); return; } if (T.state !== 'ask' || T.bad[d.d]) return;
    if (d.d !== T.q.correct) { T.tries++; T.last = d.d; T.bad[d.d] = true; life().wrong(d.d); if (o.wrong) o.wrong(T, d.d, d.w); return; }
    mute(() => on(d), 'card', 'say', '_answer'); if (o.right) o.right(T, d.d, d.w); };
  T._again = () => {};   /* (the level writes its cards again by itself) */
  T._tick = (dt, rdt) => { const ask = T.state === 'ask'; if (ask) T.state = 'wait'; tick(dt, rdt); if (T.state === 'wait') T.state = 'ask'; if (!ask) return; const run = G._duels.some((d) => d.on);
    for (const w of ['a', 'b']) { wait[w] -= rdt; if (!G.moves(w) || wait[w] > 0 || run) continue; const p = G.P[w]; if (p.out || !(p.want.x || p.want.z)) continue; for (let i = 0; i < 3; i++) if (!T.bad[i] && D[i] && D[i].solid && G.W.near(D[i].solid, p.pos.x, p.pos.y + 0.6, p.pos.z) < p.r + 0.07) { wait[w] = 0.7; G.emit('_ga', { id, k: 'go', d: i, w }); break; } } };
}
