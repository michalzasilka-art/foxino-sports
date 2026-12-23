// TINY TEAM · the word gate and the side contest (Coder 2, 23 Dec 2026). Both are made through G (core.js): G.gate({ … }), G.duel({ … }).
import * as THREE from '/penalty/lib/three.module.min.js';
import { FACE, WHO, esc } from './ui.js?v=2';
const HUE = [0xff6b5e, 0xffc928, 0x2fb8e8], CSSHUE = ['#ff6b5e', '#f0ac00', '#1f9fd8'], sm = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };

// ---------- a sign with a word on it (a small picture of its own): G.sign({ text, w, h, color, back }) -> mesh with .say(text)
export function makeSign(o = {}) {
  const w = o.w || 1.5, h = o.h || 0.75, px = 170, c = document.createElement('canvas'); c.width = Math.round(w * px); c.height = Math.round(h * px); const g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, side: o.both ? THREE.DoubleSide : THREE.FrontSide })); m.userData.noCast = true; m.renderOrder = 2;
  const fit = (words, size) => { g.font = `400 ${size}px 'Lilita One', Nunito, sans-serif`; const L = []; let l = ''; for (const x of words) { const n = l ? `${l} ${x}` : x; if (g.measureText(n).width > c.width * 0.9 && l) { L.push(l); l = x; } else l = n; } L.push(l); return L; };
  m.say = (text) => { if (m.userData.text === text) return; m.userData.text = text; g.clearRect(0, 0, c.width, c.height); if (o.back !== null) { g.fillStyle = o.back || '#fff3da'; g.beginPath(); g.roundRect(5, 5, c.width - 10, c.height - 10, 22); g.fill(); g.lineWidth = 8; g.strokeStyle = '#221c46'; g.stroke(); }
    let size = c.height * 0.62, L; const words = String(text).split(' '); for (; size > 16; size *= 0.92) { L = fit(words, size); if (L.length * size * 1.05 < c.height * 0.88 && Math.max(...L.map((x) => g.measureText(x).width)) < c.width * 0.9) break; }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = o.color || '#221c46'; L.forEach((x, i) => { const y = c.height / 2 + (i - (L.length - 1) / 2) * size * 1.02 + size * 0.04; if (o.back === null) { g.lineWidth = size * 0.24; g.lineJoin = 'round'; g.strokeStyle = '#221c46'; g.strokeText(x, c.width / 2, y); } g.fillText(x, c.width / 2, y); }); t.needsUpdate = true; };
  if (o.text != null) m.say(o.text); return m;
}

// ---------- three doors and a sentence: one player has the sentence with the gap, the other one the words on the doors. He runs through the right door
// o: x, y, z, yaw (you come from its -z side and go to +z) · wall: the whole width it closes (metres), or [from, to] in the gate's own x when it does not stand in the middle · near: from how far it starts (7) · points: [first try, later] (100, 40) · q: a question of your own { before, after, words: [{ text }], correct }
// · once: true = one try, then it stays as it is and the promise says true or false (else it opens in the end, and true = at the first try)
export function makeGate(G, o = {}) {
  const id = G._gates.length, W = 1.75, N = 3, H = 2.6, GAP = 0.28, yaw = o.yaw || 0, c = Math.cos(yaw), s = Math.sin(yaw), at = (lx, y, lz) => ({ x: o.x + lx * c + lz * s, y: (o.y || 0) + y, z: o.z - lx * s + lz * c, yaw }), full = N * W + (N + 1) * GAP, col = o.color ?? 0x7a4ad0;
  let done; const P = new Promise((res) => { done = res; }), T = Object.assign(P, { id, open: false, state: 'idle', q: null, reader: 'a', tries: 0, x: o.x, z: o.z });
  for (let i = 0; i <= N; i++) G.box({ ...at(-full / 2 + GAP / 2 + i * (W + GAP), 0, 0), w: GAP, h: H + 0.1, d: 0.6, color: col }); G.box({ ...at(0, H + 0.02, 0), w: full, h: 0.62, d: 0.66, color: col, cam: false }); G.box({ ...at(0, H + 0.6, 0), w: full, h: 7, d: 0.4, mesh: false });
  const [wa, wb] = Array.isArray(o.wall) ? o.wall : [-(o.wall || 0) / 2, (o.wall || 0) / 2]; for (const k of [-1, 1]) { const w = (k < 0 ? -wa : wb) - full / 2; if (w < 0.05) continue; G.box({ ...at(k * (full / 2 + w / 2), 0, 0), w, h: H + 0.6, d: 0.5, color: o.wallColor ?? 0xffd9a0 }); G.box({ ...at(k * (full / 2 + w / 2), H + 0.6, 0), w, h: 7, d: 0.4, mesh: false }); }
  const D = []; for (let i = 0; i < N; i++) { const k = N - 1 - i, p = at(-full / 2 + GAP + W / 2 + k * (W + GAP), 0, 0), m = G.box({ ...p, w: W, h: H, d: 0.3, color: HUE[i] }), S = [], Q = [];   // (door 0 is on the left for the one who comes)
    for (const f of [-1, 1]) { const a = makeSign({ w: 1.6, h: 0.86 }), b = makeSign({ w: 0.9, h: 0.86, text: '?', back: null, color: '#fff3da' }); for (const [x, L] of [[a, S], [b, Q]]) { x.position.set(0, 1.62, f * 0.17); if (f < 0) x.rotation.y = Math.PI; m.add(x); L.push(x); } }
    D.push({ m, S, Q, y: p.y, yaw, no: 0, down: 0 }); }
  const see = () => { const w = T.state === 'ask' ? G.other(T.reader) : null; for (const d of D) { for (const x of d.S) { x.visible = !!w; if (w) G.only(w, x); } for (const x of d.Q) { x.visible = !w || true; G.only(w ? T.reader : null, x); } } }; see();
  const cards = () => { for (const w of ['a', 'b']) G.card(w, 'gate', null); if (T.state !== 'ask' || T.away) return; const r = T.reader, d = G.other(r), hint = window.FSQ ? window.FSQ.hints : esc, X = T.q;
    G.card(r, 'gate', `${hint(X.before)}<u></u>${hint(X.after)}`, `READ IT TO ${WHO[d].toUpperCase()}`); G.card(d, 'gate', `<div class="ways">${X.words.map((x, i) => `<span style="background:${CSSHUE[i]}">${esc(x.text)}</span>`).join('')}</div>`, `LISTEN TO ${WHO[r].toUpperCase()}, THEN RUN THROUGH THE RIGHT DOOR`); };
  T.ask = () => { if (!G.host || T.open) return; const q = T.tries === 0 && o.q ? o.q : G._question(), r = o.reader && T.tries === 0 ? o.reader : G._turn(); if (!q) { G.emit('_ga', { id, k: 'free' }); return; } T.asked = true; G.emit('_ga', { id, k: 'ask', q, r }); };
  // the same on both devices, in the same order
  T._on = (d) => {
    if (d.k === 'free') { T.open = true; for (const x of D) x.down = 0.01; done(true); return; }
    if (d.k === 'ask') { T.q = d.q; T.reader = d.r; T.state = 'ask'; D.forEach((x, i) => { for (const y of x.S) y.say((d.q.words[i] || { text: '' }).text); x.m.visible = !!d.q.words[i] || true; }); see(); cards(); G.sfx.pop && G.sfx.pop(); return; }
    if (d.k === 'go' && T.state === 'ask') { const ok = d.d === T.q.correct, p = at(0, 2, 0); G._answer(T.q, ok, T.reader); if (ok) { T.state = 'open'; T.open = true; D[d.d].down = 0.01; G.free(D[d.d].m); G.points(T.tries ? (o.points || [100, 40])[1] : (o.points || [100, 40])[0], D[d.d].m.position); G.fx.confetti(new THREE.Vector3(p.x, p.y + 0.6, p.z), 0.8, 20); G.sfx.star && G.sfx.star(1); G.card('a', 'gate', null); G.card('b', 'gate', null); see(); for (const w of ['a', 'b']) G.say(w, `${T.q.right || T.q.words[T.q.correct].text}!`, 1200); done(T.tries === 0); }
      else { T.tries++; D[d.d].no = 1; T.state = 'no'; G.lose(5, D[d.d].m.position); G.card('a', 'gate', null); G.card('b', 'gate', null); see(); G.sfx.aww && G.sfx.aww(); if (o.once) { T.open = true; done(false); } else if (G.host) G.after(1.3, () => T.ask()); } } };
  const by = (r) => ['a', 'b'].some((w) => Math.hypot(G.P[w].pos.x - o.x, G.P[w].pos.z - o.z) < r && Math.abs(G.P[w].pos.y - (o.y || 0)) < 3);
  let wait = 0; T._tick = (dt, rdt) => {
    if (!T.open && !T.asked && G.host && by(o.near || 7) && !G._gates.some((g) => g !== T && g.state === 'ask' && !g.away)) T.ask();   // (one gate at a time)
    if (T.state === 'ask') { const far = !by((o.near || 7) + (T.away ? 0 : 3.5)); if (far !== !!T.away && (far || !G._gates.some((g) => g !== T && g.state === 'ask' && !g.away))) { T.away = far; cards(); } }   // (both went away: the cards wait until one of them is back)
    if (T.state === 'ask') { wait -= rdt; for (const w of ['a', 'b']) { if (!G.moves(w) || wait > 0) continue; const p = G.P[w]; for (let i = 0; i < D.length; i++) if (G.W.near(D[i].m.solid, p.pos.x, p.pos.y + 0.6, p.pos.z) < p.r + 0.07 && (p.want.x || p.want.z)) { wait = 1; if (w === T.reader) G.say(w, `You have the sentence. ${WHO[G.other(w)]} has the words!`); else G.emit('_ga', { id, k: 'go', d: i }); break; } } }
    for (const d of D) { if (d.no > 0) { d.no = Math.max(0, d.no - rdt / 0.8); d.m.rotation.y = d.yaw + 0.2 * Math.sin(d.no * 26) * d.no; } if (d.down > 0 && d.down < 1) { d.down = Math.min(1, d.down + rdt / 0.45); d.m.position.y = d.y - (H + 0.1) * sm(d.down); if (d.down >= 1) d.m.visible = false; } } };
  T._again = () => { see(); cards(); };   // (the picture came back, or the players swapped)
  G._gates.push(T); return T;
}

// ---------- a side contest: a golden bell; when both stand at it, 20 seconds against each other. Never needed for stars; the winner gets one point on the map's board. The level's clock stands still meanwhile
// o: x, y, z · name: 'POP THE BUBBLES' · how: one short line · secs (20) · start(D) update(D, dt) end(D) run on both devices · D.add(who, n) counts (once, however many devices call it) · D.score.a, D.score.b, D.left
export function makeDuel(G, o = {}) {
  const id = G._duels.length, D = { id, on: false, done: false, left: 0, score: { a: 0, b: 0 }, o }, y = o.y || 0, gold = 0xffc928, root = new THREE.Group(); root.position.set(o.x, y, o.z); G.add(root);
  const bell = new THREE.Group(), pts = [[0.001, 0.02], [0.3, 0.02], [0.4, 0], [0.42, 0.04], [0.28, 0.2], [0.24, 0.46], [0.16, 0.6], [0.001, 0.62]].map(([a, b]) => new THREE.Vector2(a, b)), M = G.mat('shiny', { vertexColors: true }); bell.add(new THREE.Mesh(G.paint(new THREE.LatheGeometry(pts, 14), gold), M), new THREE.Mesh(G.paint(new THREE.SphereGeometry(0.09, 10, 8).translate(0, -0.04, 0), 0xd98a20), M)); bell.position.y = 1.5; root.add(bell);
  const post = new THREE.Mesh(G.paint(new THREE.CylinderGeometry(0.07, 0.1, 1.5, 10).translate(0, 0.75, 0), 0x7a4ad0), G.mat('plastic', { vertexColors: true })), ring = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.07, 6, 30).rotateX(Math.PI / 2).translate(0, 0.06, 0), G.mat('glow', { color: gold })); root.add(post, ring); let t = 0, stand = 0;
  D.add = (who, n = 1) => { if (G.host && D.on) G.emit('_du', { id, k: 'pt', w: who, n }); };
  D._on = (d) => {
    if (d.k === 'go') { D.on = true; D.left = -3; D.score.a = D.score.b = 0; ring.visible = false; G.big(o.name || 'WHO IS FASTER?', o.how || ''); G.sfx.star && G.sfx.star(1); G._pause(true); return; }
    if (d.k === 'pt' && D.on) { D.score[d.w] += d.n; G._score(D); return; }
    if (d.k === 'end') { D.on = false; D.done = true; G._pause(false); G._score(null); if (o.end) o.end(D); const { a, b } = D.score, w = a === b ? null : a > b ? 'a' : 'b'; if (w) { G._won(w); G.big(`${WHO[w].toUpperCase()} WINS!`, `${a} : ${b}`); G.fx.confetti(G.P[w].pos.clone().setY(G.P[w].pos.y + 2), 0.8, 24); } else G.big('A DRAW!', `${a} : ${b}`); root.visible = false; } };
  D._tick = (dt, rdt) => { t += rdt; bell.rotation.z = 0.16 * Math.sin(t * 2.2) + (D.on ? 0.3 * Math.sin(t * 16) : 0);
    if (D.on) { const was = D.left; D.left = was < 0 ? Math.min(0, was + dt) : was; if (was < 0) { if (D.left >= 0) { D.left = o.secs || 20; if (o.start) o.start(D); G.big('GO!'); G._score(D); } } else { D.left = Math.max(0, was - dt); if (Math.ceil(D.left) !== Math.ceil(was)) G._score(D); if (o.update) o.update(D, dt); if (D.left <= 0 && G.host && !D.over) { D.over = true; G.emit('_du', { id, k: 'end' }); } } return; }
    if (D.done || !G.host || G.mode === 'solo') { root.visible = !D.done && G.mode !== 'solo'; return; } const near = ['a', 'b'].every((w) => Math.hypot(G.P[w].pos.x - o.x, G.P[w].pos.z - o.z) < 1.7 && Math.abs(G.P[w].pos.y - y) < 1.5); stand = near ? stand + dt : 0; if (stand > 0.9) { stand = -9; G.emit('_du', { id, k: 'go' }); } };
  G._duels.push(D); return D;
}
