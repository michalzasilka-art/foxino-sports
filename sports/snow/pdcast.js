// PADDLING CLASS RACE: the teacher's whiteboard (2026-12-07, Michal: "paddling: divide into 4 groups and full screen of all 4 boats. Every group
// will have their own boat. They will need to click into the time ... The average will be what we want."; "groups made automatically, one wide
// shot of all 4 boats"). The spec: Main Session/CLASS-GAMES-SPEC.md.
import { showHowTo, CD_T } from './pdhow.js?v=1';   // (the animated how-to at the start, 2026-12-07 night)
// Loaded by paddling.js in ?cast=1. The board makes the crews (up to 4, even sizes, in the order the students joined) and runs the race itself:
// each crew's boat goes as fast as its rhythm, and its rhythm is the AVERAGE of its students' own rhythms (each one moves with their answers' timing,
// as when playing alone). The phones get their crew {t:'teams'} and the boats {t:'b'} 5 times a second, and send each answer {t:'c', c, z}.
// Up: {cast:'ready'}, {cast:'models'}, {cast:'toAll', m}, {cast:'done', list} (each student: the crew's place; place = the same spread of class
// points as a solo game: 1st crew = N points each, last crew = 1).
// Test: ?cast=1&fake=12 (12 students answer by themselves).
let E = null, X = null, THREE = null, S = null, CL = null;
const P = new Map();   // pid → student
const G = { phase: 'lobby', n: 0, go: 0, bT: 0, endT: 0, doneSent: false, idx: 0, fake: false, shot: 0, shotT: 0, uiT: 0, mark: [] };
const ZC = { green: '#3fd27a', yelE: '#ffc23a', yelL: '#ffc23a', redE: '#ff5a6e', redL: '#ff5a6e', wrong: '#ff5a6e', timeout: '#b4bccc' };
const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const now = () => performance.now();
const post = (m) => { try { if (window.parent !== window) window.parent.postMessage(m, '*'); } catch (e) { /* no parent */ } };
const hex = (n) => '#' + n.toString(16).padStart(6, '0');
let ui = null;

async function start(e, x) {
  E = e; X = x; THREE = x.THREE; S = x.S; CL = x.CL; S.phase = 'menu'; S.me = S.boats[0];
  buildUi(); assign();
  addEventListener('message', (ev) => { if (ev.source !== window.parent) return; const m = ev.data; if (m && typeof m === 'object' && m.cast) onMsg(m); });
  window.PDCAST = { P, G, tris: () => [E.tris, E.maxTris], crews: () => S.boats.slice(0, G.n).map((B, i) => ({ team: B.team, z: +B.z.toFixed(1), c: +B.c.toFixed(2), fin: B.fin, finT: B.finT, members: members(i).map((p) => `${p.name}:${p.pc.toFixed(2)}:${p.z || '-'}`).join(' ') })) };
  const nf = Math.min(20, +(new URLSearchParams(location.search).get('fake') || 0));
  if (nf > 0) startFake(nf);
  post({ cast: 'ready' }); reportModels();
  if (nf > 0) post({ cast: 'fakes', list: [...P.values()].map((p) => ({ id: p.id, name: p.name, rider: p.rider, helm: 0 })) });
  setInterval(() => { if (G.frameT && now() - G.frameT < 1500) return; tick(E, 0.25, 0.25, true); }, 250);   // (a hidden tab: the race goes on)
}
function reportModels() { post({ cast: 'models', n: P.size, of: P.size, ok: true }); }   // (no per-student models: the crews are the boats' own)
function onMsg(m) {
  if (m.cast === 'players') { if (!G.fake) setPlayers(m.list || []); }
  else if (m.cast === 'up') netUp(m.id, m.m || {});
  else if (m.cast === 'gone') { const p = P.get(m.id); if (p) { if (G.phase === 'lobby') { P.delete(m.id); assign(); } else p.gone = true; } }
  else if (m.cast === 'back') { const p = P.get(m.id); if (p) p.gone = false; }
  else if (m.cast === 'go') go();
  else if (m.cast === 'end') endRace();
  else if (m.cast === 'again') again();
}

// ---------- the crews ----------
function setPlayers(list) {
  const ids = new Set();
  for (const q of list) { ids.add(q.id); const p = P.get(q.id);
    if (!p) { if (G.phase !== 'lobby') continue; P.set(q.id, { id: q.id, name: String(q.name || 'Player').slice(0, 12).toUpperCase(), rider: q.rider || 'fox', idx: G.idx++, team: 0, pc: X.C0, z: '', n: 0, right: 0, gone: false, flash: 0 }); }
    else p.name = String(q.name || p.name).slice(0, 12).toUpperCase(); }
  for (const p of [...P.values()]) if (!ids.has(p.id)) { if (G.phase === 'lobby') P.delete(p.id); else p.gone = true; }
  if (G.phase === 'lobby') assign(); reportModels();
}
// even crews, in the order the students joined (1st → crew 1, 2nd → crew 2 …): sizes never differ by more than one
function assign() {
  const Ls = [...P.values()].sort((a, b) => a.idx - b.idx); G.n = Math.max(1, Math.min(4, Ls.length));
  Ls.forEach((p, i) => { p.team = i % G.n; });
  S.boats.forEach((B, i) => { B.g.visible = i < G.n; }); CL.n = G.n;
  sendTeams(); cards();
}
const members = (k) => [...P.values()].filter((p) => p.team === k).sort((a, b) => a.idx - b.idx);
function sendTeams() { const T = {}; for (const p of P.values()) T[p.id] = p.team; post({ cast: 'toAll', m: { t: 'teams', T, n: G.n, names: Array.from({ length: G.n }, (_, k) => members(k).map((p) => p.name)) } }); }
// the boat's rhythm: the average of its crew's (a student who left keeps their last rhythm in it)
function c(B) { const k = S.boats.indexOf(B), M = members(k); return M.length ? M.reduce((s, p) => s + p.pc, 0) / M.length : X.C0; }
function netUp(id, m) {
  const p = P.get(id); if (!p || G.phase !== 'race') return;
  if (m.t === 'c') { p.pc = Math.max(0.1, Math.min(1, +m.c || X.C0)); p.z = m.z || ''; p.n++; if (p.z === 'green' || p.z === 'yelE' || p.z === 'yelL' || p.z === 'redE' || p.z === 'redL') p.right++; p.flash = now();
    const B = S.boats[p.team], M = members(p.team).length || 1; B.v = Math.max(0.6, B.v + (X.KICK[p.z] ?? 0) / M);   // (each answer pushes (or brakes) the boat by its share of the kick)
    cardsSoon(); }
}

// ---------- the race ----------
async function go() {
  if (G.phase !== 'lobby') return; G.phase = 'intro'; G.go = now(); G.doneSent = false; G.mark = [];
  for (const p of P.values()) { p.pc = X.C0; p.z = ''; p.n = 0; p.right = 0; p.nx = null; }
  X.mod.reset(E); S.boats.forEach((B, i) => { B.g.visible = i < G.n; }); S.phase = 'start'; S.shot = 'start'; G.shot = 0; G.shotT = 0; sendTeams(); cards();
  await showHowTo({ title: 'HOW TO PADDLE', sub: `${G.n} CREWS · ${P.size} PADDLERS`, big: true });   // (the phones show the same card, with their own crew, for the same HOW_T s)
  for (const n of ['3', '2', '1']) { E.banner(n, '', CD_T * 1000 - 100); await E.wait(CD_T); }
  E.banner('GO!', 'IN TIME WITH THE DRUM!', 1100); S.phase = 'race'; G.phase = 'race'; G.raceT = now();
}
function endRace() { if (G.phase !== 'race') return; finish(); }
function finish() { G.phase = 'fin'; S.phase = 'done'; G.endT = now(); cards(); E.banner('FINISH!', '', 1600); }
// the places: the boats home by their time, the rest by when they would get there
function order() { const B = S.boats.slice(0, G.n); for (const b of B) b.eta = b.fin ? b.finT : S.clock + (X.L - b.z) / Math.max(1, b.v); return B.slice().sort((a, b) => a.eta - b.eta); }
function results() {
  const O = order(), N = P.size, n = G.n, list = [];
  O.forEach((B, k) => { const team = S.boats.indexOf(B), place = n > 1 ? 1 + Math.round(k * (N - 1) / (n - 1)) : 1;
    for (const p of members(team)) list.push({ id: p.id, name: p.name, rider: p.rider, team, tplace: k + 1, tn: n, place, time: +B.eta.toFixed(1), right: p.right, asked: p.n }); });
  return list;
}
async function podium() {
  G.phase = 'pod'; ui.root.classList.add('pod');
  const O = order(), cam = E.camera, look = new THREE.Vector3(); cam.getWorldDirection(look); look.multiplyScalar(14).add(cam.position);
  const rows = O.map((B) => ({ actor: null, tint: false, crew: X.TEAMK[B.team], h: B.team === 'rob' ? 1.32 : 1.22, me: false, name: X.CNAME[B.team], board: X.CNAME[B.team], line: `${B.eta.toFixed(1)} s · ${members(S.boats.indexOf(B)).length} paddler${members(S.boats.indexOf(B)).length === 1 ? "" : "s"}` }));
  const moor = []; for (const B of O) { const n = 'Boat_' + X.TEAMK[B.team]; if (!moor.includes(n)) moor.push(n); if (moor.length === 2) break; }
  try { const kit = await X.padKit(E).catch(() => ({})); S.pod = await X.paddlingPodium(E, { rows, z0: X.L + 60, kit, moor, from: { pos: cam.position.clone(), look, fov: cam.fov } }); } catch (err) { console.warn('class podium', err); }
  setTimeout(() => { if (!G.doneSent) { G.doneSent = true; post({ cast: 'done', list: results() }); } }, 3500);
}
function again() {
  X.mod.reset(E); S.phase = 'menu'; G.phase = 'lobby'; ui.root.classList.remove('pod');
  for (const p of [...P.values()]) if (p.gone) P.delete(p.id); for (const p of P.values()) { p.pc = X.C0; p.z = ''; p.n = 0; p.right = 0; }
  assign();
}

// every frame (and from the timer while the tab is hidden)
function tick(e, dt, rdt, hidden = false) {
  if (!hidden) G.frameT = now();
  if (G.fake) fakeTick();
  // the leading boat is "mine" for the lake's fine water and the boats' detail
  const live = S.boats.slice(0, G.n); let lead = live[0]; for (const B of live) if (B.z > lead.z) lead = B; S.me = lead;
  if ((G.phase === 'race' || G.phase === 'fin') && now() - G.bT > 200) { G.bT = now(); const r = (v, k = 10) => Math.round(v * k) / k;
    post({ cast: 'toAll', m: { t: 'b', z: live.map((B) => r(B.z)), v: live.map((B) => r(B.v, 100)), c: live.map((B) => r(B.c, 100)), f: live.map((B) => (B.fin ? r(B.finT, 100) : 0)) } }); }
  if (G.phase === 'race' && live.every((B) => B.fin)) finish();
  if (G.phase === 'fin' && now() - G.endT > 3000) podium();
  if (now() - G.uiT > 300) { G.uiT = now(); cardsTick(); }
}

// ---------- the camera: one wide shot of every boat, from three sides in turn ----------
function camera(e, rdt) {
  if (S.pod) { const k = S.pod.cam(); E.cam(k.pos, k.look, k.k, k.fov); E.focusAt = k.focus; E.focus = k.focus.distanceTo(E.camera.position); return; }
  const live = S.boats.slice(0, G.n); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const B of live) { x0 = Math.min(x0, B.x); x1 = Math.max(x1, B.x); z0 = Math.min(z0, B.z); z1 = Math.max(z1, B.z); }
  const cx = (x0 + x1) / 2, wid = x1 - x0 + 8, spread = z1 - z0, mid = (z0 + z1) / 2; let pos, look, k = 2.4, fov = 56;
  if (G.phase === 'lobby' || G.phase === 'intro' || S.phase === 'start') { pos = new THREE.Vector3(cx + 9, 7.5, 24); look = new THREE.Vector3(cx, 0.3, 0); k = 2; }
  else { G.shotT += rdt; if (G.shotT > 11 && G.phase === 'race') { G.shot = (G.shot + 1) % 3; G.shotT = 0; }
    const back = wid * 0.9 + spread * 0.55, up = 6 + wid * 0.22 + spread * 0.3;
    if (G.phase !== 'race' || G.shot === 0) { pos = new THREE.Vector3(cx + 8 + spread * 0.1, up, z1 + 12 + back * 0.6); look = new THREE.Vector3(cx, 0.4, mid - 2); }   // (in front, a little to the side: the crews' faces)
    else if (G.shot === 1) { pos = new THREE.Vector3(x1 + 10 + spread * 0.35 + wid * 0.5, up * 0.75, mid + 3); look = new THREE.Vector3(cx - 2, 0.3, mid); fov = 58; }   // (from the side: who is ahead)
    else { pos = new THREE.Vector3(cx - 3, up + 1.5, z0 - 8 - back * 0.35); look = new THREE.Vector3(cx, 0.2, z1 + 16); fov = 54; }   // (from high behind: the lake ahead of them; looking further on, so the boats sit above the crews' cards)
    if (G.phase === 'fin') { pos = new THREE.Vector3(cx + 10, 5.5, X.L + 18); look = new THREE.Vector3(cx, 0.6, X.L - 6); k = 2; } }
  E.cam(pos, look, k, fov); E.focusAt = look; E.focus = pos.distanceTo(look);
}

// ---------- the screen: a card for every crew (its place, its rhythm = the average, each paddler's last stroke) ----------
function buildUi() {
  const st = document.createElement('style'); st.textContent = `
  #pdc{position:fixed;left:0;right:0;bottom:16px;z-index:20;display:flex;justify-content:center;gap:14px;pointer-events:none;font-family:'Lilita One',sans-serif;color:#10313d;transition:opacity .4s}
  #pdc.pod{opacity:0}
  #pdc .cd{position:relative;width:min(23vw,330px);padding:8px 12px 10px;border-radius:16px;background:linear-gradient(180deg,#f7fcfa,#d8efe9);border:5px solid var(--c);box-shadow:0 0 0 3px #10313d,0 7px 0 3px #10313d}
  #pdc .hd{display:flex;align-items:center;gap:8px;font-size:22px;letter-spacing:.5px}
  #pdc .hd b{min-width:40px;height:34px;border-radius:10px;background:var(--c);color:#fff;text-align:center;line-height:34px;font-weight:400;-webkit-text-stroke:1px #10313d;font-size:22px}
  #pdc .hd span{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  #pdc .rh{margin:6px 0 6px;height:16px;border-radius:8px;background:#10313d;overflow:hidden;position:relative}
  #pdc .rh i{position:absolute;left:0;top:0;bottom:0;border-radius:8px;background:linear-gradient(90deg,#ff5a6e,#ffc23a 45%,#3fd27a 75%);transition:width .5s}
  #pdc .rh em{position:absolute;right:6px;top:0;font-style:normal;font-size:12px;line-height:16px;color:#fff}
  #pdc .ms{display:flex;flex-wrap:wrap;gap:4px}
  #pdc .m{display:flex;align-items:center;gap:4px;padding:1px 7px 2px 4px;border-radius:999px;background:rgba(16,49,61,.1);font-family:Nunito,sans-serif;font-weight:900;font-size:13px}
  #pdc .m i{width:11px;height:11px;border-radius:50%;background:#b4bccc;box-shadow:0 0 0 2px #10313d}
  #pdc .m.f{animation:pdf .8s}
  @keyframes pdf{0%{transform:scale(1.25)}100%{transform:scale(1)}}
  #pdTop{position:fixed;left:50%;top:16px;transform:translateX(-50%);z-index:20;pointer-events:none;font-family:'Lilita One',sans-serif;color:#fff;font-size:30px;letter-spacing:1.5px;text-shadow:0 3px 0 #10313d,0 0 14px rgba(0,0,0,.3);transition:opacity .4s}
  `; document.head.appendChild(st);
  const root = document.createElement('div'); root.id = 'pdc'; document.body.appendChild(root);
  const top = document.createElement('div'); top.id = 'pdTop'; top.textContent = 'CLASS RACE · 300 m'; document.body.appendChild(top);
  ui = { root, top, cards: [] };
}
let cardsTm = 0;
function cardsSoon() { if (cardsTm) return; cardsTm = setTimeout(() => { cardsTm = 0; cardsTick(); }, 80); }
function cards() {
  ui.root.innerHTML = ''; ui.cards = [];
  for (let k = 0; k < G.n; k++) { const B = S.boats[k], el = document.createElement('div'); el.className = 'cd'; el.style.setProperty('--c', hex(B.T.hull));
    el.innerHTML = `<div class="hd"><b></b><span>${esc(X.CNAME[B.team])}</span></div><div class="rh"><i></i><em></em></div><div class="ms"></div>`; ui.root.appendChild(el); ui.cards.push(el); }
  cardsTick();
}
function cardsTick() {
  if (!ui || !ui.cards.length) return; const O = G.phase === 'lobby' ? [] : order(), many = P.size > 12;
  ui.top.style.opacity = S.pod ? 0 : 1;
  ui.cards.forEach((el, k) => { const B = S.boats[k], pl = O.indexOf(B) + 1, cc = G.phase === 'lobby' ? X.C0 : c(B);
    el.querySelector('.hd b').textContent = pl ? `${pl}${['ST', 'ND', 'RD', 'TH'][pl - 1]}` : k + 1;
    el.querySelector('.rh i').style.width = `${Math.round(cc * 100)}%`; el.querySelector('.rh em').textContent = `RHYTHM ${Math.round(cc * 100)}%`;
    const ms = el.querySelector('.ms'), M = members(k), html = M.map((p) => `<span class="m${now() - p.flash < 800 ? ' f' : ''}"${p.gone ? ' style="opacity:.45"' : ''}><i style="background:${ZC[p.z] || '#b4bccc'}"></i>${esc(many ? p.name.slice(0, 7) : p.name)}</span>`).join('');
    if (ms.innerHTML !== html) ms.innerHTML = html; });
}

// ---------- ?fake=N: students who answer by themselves ----------
const NAMES = ['ANNA', 'BEN', 'CLARA', 'DAVID', 'EMA', 'FILIP', 'GRETA', 'HUGO', 'IVY', 'JAKUB', 'KLARA', 'LEO', 'MIA', 'NOAH', 'OLIVIA', 'PETR', 'ROSA', 'SAM', 'TEREZA', 'VIKTOR'];
const ZT = { green: 0.16, yelE: 0.07, yelL: 0.07, redE: -0.07, redL: -0.07, wrong: -0.14, timeout: -0.12 };
function startFake(n) {
  G.fake = true; for (let i = 0; i < n; i++) P.set('fake' + i, { id: 'fake' + i, name: NAMES[i % NAMES.length], rider: 'fox', idx: G.idx++, team: 0, pc: X.C0, z: '', n: 0, right: 0, gone: false, flash: 0, skill: [0.85, 0.55, 0.7, 0.35][i % 4], fake: true });
  assign(); if (window.parent === window) setTimeout(go, 2500);
}
function fakeTick() {
  if (G.phase !== 'race') return; const t = now();
  // (back to back, like the phones: each fake answers 1.2–4.4 s into a stroke, then the next stroke comes 0.7 s later)
  for (const p of P.values()) { if (!p.fake) continue; const B = S.boats[p.team]; if (!B || B.fin) continue; if (p.nx == null) p.nx = t; if (t < p.nx) continue; const dl = 1200 + Math.random() * 3200; p.nx = t + dl + 700;
    setTimeout(() => { if (G.phase !== 'race') return; const r = Math.random(), z = r < p.skill ? 'green' : r < p.skill + 0.15 ? (Math.random() < 0.5 ? 'yelE' : 'yelL') : r < p.skill + 0.25 ? 'wrong' : r < p.skill + 0.32 ? 'timeout' : 'redL';
      netUp(p.id, { t: 'c', c: Math.max(0.1, Math.min(1, p.pc + ZT[z])), z }); }, dl); }
}

export default { start, tick, camera, c };
