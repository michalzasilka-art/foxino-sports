// Foxino Sports CLASS GAMES: the teacher's whiteboard. Grew out of the MTB Class Race (2026-12-02, Michal through the Prompt Queue: "players join a
// lobby the teacher opens; up to 20 for now; a proper multiplayer game, not Kahoot style").
// (2026-12-07, Michal: "make multiplayer for every game. When the teacher opens the app and presses play, there will be choose games, and while she
// is choosing the sport activities, the code is still visible, so other students may join") one class code for the whole lesson: the lobby shows the
// code and QR, every phone that joins, the class Olympics table and the game cards (Mountain Bike, Snowboard, Paddling, Tennis). The chosen game's
// broadcast (?cast=1) loads behind the lobby while the class joins; START hands the screen to it; when it ends, every player gets Olympics points
// by place (class of N: 1st = N … last = 1; in team games the whole team shares its place) and "Next game" brings the lobby back.
// The broadcast frame and the phones talk through this page:
//   phone frame → phone page → here → broadcast: {cast:'st', id, st} (a rider's state), {cast:'up', id, m} (any message of the sport)
//   broadcast → here → phone: {cast:'pos'} (MTB places), {cast:'to', id, m} / {cast:'toAll', m} (any message of the sport), {cast:'done', list}
//   (23 Dec 2026, C5) in the new games a phone that is home gets names, times and own clocks with the places (w, t, o): its page shows how the others ride, and a tap cheers for one ({type:'up', m:{cheer: number}})
// Test: ?fake=12 (the broadcast's own riders play by themselves), ?game=tennis (start on that card).
import { hostGame } from './net.js?v=2';
import { qrCanvas } from '/dive/ui.js';
import { mountQuality } from '/sports/quality-ui.js?v=1';
import { HELM_N, helmCss } from '/sports/snow/mtb-helmet.js?v=2';   // (2026-12-06: helmet colours for riders on the same skin)   // (2026-12-04, Session 1, Prompt Queue "quality setting": the Graphics choice for the whiteboard; the race frame reads it when it opens)
try { mountQuality(document.getElementById('lobby'), { reload: false }); } catch (e) { /* no button, Auto stays */ }

const $ = (id) => document.getElementById(id);
const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const store = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } } };
const Q = new URLSearchParams(location.search), FAKE = Math.min(20, +(Q.get('fake') || 0));
const RIDERS = ['fox', 'rob', 'bear', 'hare', 'cat', 'raccoon', 'otter', 'panda'];
const COLS = ['#ffcf3a', '#ff6b8b', '#53d3ff', '#7ee06a', '#c38bff', '#ff9b3d', '#3df0c4', '#ff5f5f', '#9fb4ff', '#ffe066', '#f78fe0', '#6be1a7', '#ffb37a', '#7fd0ff', '#d8ff6a', '#ff8fb1', '#b5a3ff', '#5ee6e6', '#ffd29a', '#a6f08b'];
// the class games (ready: false = the card shows "SOON" until the game's class version is built)
const GAMES = {
  mtb: { name: 'Mountain Bike', tag: 'MTB', pic: '/sports/art/card-mtb.webp?v=1', cast: '/sports/snow/index.html?sport=mtb&cast=1', start: 'START RACE', ready: true },
  halfpipe: { name: 'Snowboard', tag: 'SNOWBOARD', pic: '/sports/art/card-halfpipe.webp?v=2', cast: '/sports/snow/index.html?sport=halfpipe&cast=1', start: 'START RUN', ready: true },
  paddling: { name: 'Paddling', tag: 'PADDLE', pic: '/sports/art/card-paddling.webp?v=1', cast: '/sports/snow/index.html?sport=paddling&cast=1', start: 'START RACE', ready: true },
  tennis: { name: 'Tennis', tag: 'TENNIS 2v2', pic: '/sports/art/card-tennis.webp?v=1', cast: '/sports/tennis/board.html?cast=1', start: 'START MATCHES', ready: true },
};
const P = new Map();   // pid → { pid, name, rider, online, n (join order), ld (this phone's game has loaded) }
// (2026-12-06 night) one seed per round for every phone and the board: the same right path (and its second kicker) at each fork
const newSeed = () => (Math.random() * 4294967295) >>> 0; let seed = Q.get('seed') != null ? (+Q.get('seed') >>> 0) : newSeed();   // (?seed=N: a test round on a known course)
let H = null, phase = 'lobby', castReady = false, joined = 0, kickArm = null, game = null;
const PACKS = window.FSQ ? FSQ.packs() : [];
// (22 Dec 2026, C1) the new version of a game while it is tried out: host.html?mtbclass=new = the new Mountain Bike (mtb2.js) for the class. Only the teacher's page needs the word: the phones hear it
// (ver) with every message that names a game. A new game gets ONE list of questions for the whole class, made when START is pressed and sent along: a seed alone would not do, for each phone
// remembers which sentences it has used, so whoever comes in the second round would get others
const NEWV = { mtb: Q.get('mtbclass') === 'new' }, ASKS = { mtb: 14 }; let qs = null;
const verOf = (g) => (NEWV[g] ? 2 : undefined);
const makeQs = () => { const n = NEWV[game] && ASKS[game]; if (!n || !window.FSQ) return null; const L = []; for (let i = 0; i < n; i++) { let q = null; for (let k = 0; k < 8 && (!q || q.words.length < 3); k++) q = FSQ.make(PACKS, packIds, { n: 3, count: i }) || q; if (q) L.push([q.before, q.after, q.correct, q.words.map((w) => w.text)]); } return L; };
let packIds = (store.get('sports-packs', null) || []).filter((id) => PACKS.some((p) => p.id === id)); if (!packIds.length && PACKS.length) packIds = [PACKS[0].id];

// ---------- the class Olympics (points by place, kept on this PC for 4 hours so a reload keeps the table) ----------
// (2026-12-07, Michal: "the winner team is chosen, and they get equal points to the overall score of the game, of the Olympics")
const OLY_KEY = 'class-olympics', OLY_TTL = 4 * 3600e3;
let OL = (() => { const o = store.get(OLY_KEY, null); return o && Date.now() - o.t < OLY_TTL && o.rows ? o : { t: Date.now(), games: [], rows: {} }; })();
const olySave = () => { OL.t = Date.now(); store.set(OLY_KEY, OL); };
function olyRanks() {   // [{pid, name, rider, pts, last, rank}] best first; equal points share a rank
  const L = Object.entries(OL.rows).map(([pid, r]) => ({ pid, ...r })).sort((a, b) => b.pts - a.pts || (b.last || 0) - (a.last || 0) || a.name.localeCompare(b.name));
  let rank = 0, prev = null; L.forEach((r, i) => { if (r.pts !== prev) { rank = i + 1; prev = r.pts; } r.rank = rank; }); return L;
}
// a game's result: list [{id, name, rider, place}] (place 1 = best; team mates share a place). Class of N: place p gets N − p + 1 points.
function olyAward(list) {
  const L = list.filter((o) => o && o.id != null && o.place > 0), N = L.length; if (!N) return;
  OL.games.push({ game, at: Date.now(), n: N });
  for (const o of L) {
    const pts = Math.max(1, N - (o.place | 0) + 1), p = P.get(o.id);
    const r = OL.rows[o.id] || (OL.rows[o.id] = { name: o.name || (p && p.name) || 'Player', rider: (p && p.rider) || o.rider || 'fox', pts: 0, games: {} });
    r.pts += pts; r.last = pts; r.games[game] = (r.games[game] || 0) + pts; if (p) { r.name = p.name; r.rider = p.rider; }
  }
  for (const id in OL.rows) if (!L.some((o) => o.id === id)) OL.rows[id].last = 0;
  olySave(); renderOly(true); olyTell();
}
function olyTell() {   // each phone: its place and points in the Olympics
  if (!H) return; const R = olyRanks(), n = R.length;
  for (const r of R) { const p = P.get(r.pid); if (p && p.online && !p.fake) H.send(r.pid, { type: 'oly', rank: r.rank, n, pts: r.pts, last: r.last || 0, games: OL.games.length }); }
}
function renderOly(fresh = false) {
  const R = olyRanks(), panel = $('olyPanel'); panel.hidden = !R.length; $('grid').classList.toggle('three', !!R.length);
  $('olyN').textContent = `${OL.games.length} game${OL.games.length === 1 ? '' : 's'}`; $('oly').classList.toggle('two', R.length > 10); $('oly').style.setProperty('--rows', String(Math.max(1, R.length > 10 ? Math.ceil(R.length / 2) : R.length)));
  $('oly').innerHTML = R.map((r) => `<li class="${r.rank <= 3 ? `m${r.rank}` : ''}${fresh && r.last ? ' up' : ''}"><em>${r.rank}</em><i style="background-image:url(/sports/snow/ui/mtb/head-${RIDERS.includes(r.rider) ? r.rider : 'fox'}.webp)"></i><span>${esc(r.name)}</span>${fresh && r.last ? `<small>+${r.last}</small>` : ''}<b>${r.pts}</b></li>`).join('');
}
let olyArm = 0;
$('olyReset').onclick = () => { if (Date.now() - olyArm > 3000) { olyArm = Date.now(); $('olyReset').textContent = 'Sure? Click again'; setTimeout(() => { $('olyReset').textContent = 'New Olympics'; }, 3000); return; }
  olyArm = 0; OL = { t: Date.now(), games: [], rows: {} }; olySave(); renderOly(); $('olyReset').textContent = 'New Olympics'; if (H) H.sendAll({ type: 'oly', rank: 0, n: 0, pts: 0, last: 0, games: 0 }); };

// ---------- the broadcast frame (the chosen game, loaded now, while the class joins) ----------
const cast = $('cast');
const castPost = (m) => { try { cast.contentWindow.postMessage(m, '*'); } catch (e) { /* loading */ } };
const playersMsg = () => ({ cast: 'players', list: [...P.values()].filter((p) => (p.online || phase !== 'lobby') && !p.bad).map((p) => ({ id: p.pid, name: p.name, rider: p.rider, helm: p.helm | 0 })) });   // (bad: his phone cannot start the game: the class rides without him)
function pickGame(id, quiet = false) {
  if (!GAMES[id] || !GAMES[id].ready || phase !== 'lobby') return;
  if (id === game && cast.src) { renderGames(); return; }
  game = id; store.set('class-game', id); castReady = false; castModels = null;
  for (const [pid, p] of P) if (p.fake) P.delete(pid);   // (the test riders come from the broadcast: the new one sends its own)
  for (const p of P.values()) { p.ld = false; p.bad = ''; }
  cast.src = `${GAMES[id].cast}${NEWV[id] ? `&${id}=new` : ''}${FAKE ? `&fake=${FAKE}` : ''}${Q.get('first') ? `&first=${+Q.get('first') | 0}` : ''}`;   // (?first=N: tennis to N points, for tests)
  if (H && !quiet) H.sendAll({ type: 'game', game: id, packs: packIds, seed, ver: verOf(id) });
  renderGames(); renderList();
}
function renderGames() {
  const played = {}; for (const g of OL.games) played[g.game] = (played[g.game] || 0) + 1;
  $('games').innerHTML = Object.entries(GAMES).map(([id, g]) => `<button type="button" role="radio" class="game${id === game ? ' on' : ''}${g.ready ? '' : ' soon'}" data-g="${id}" aria-checked="${id === game}"${g.ready ? '' : ' disabled'}><span class="pic" style="background-image:url('${g.pic}')"></span><span class="tag">${g.tag}</span>${played[id] ? `<span class="played">✓${played[id] > 1 ? ` ×${played[id]}` : ''}</span>` : ''}${g.ready ? '' : '<span class="soonTag">SOON</span>'}<span class="nm">${g.name}</span></button>`).join('');
}
$('games').addEventListener('click', (e) => { const b = e.target.closest('.game'); if (b && !b.disabled) pickGame(b.dataset.g); });
// (2026-12-06, Michal: "If multiple players share the same skin, assign up to 20 distinct helmet colors so each player with the same skin has a
// unique helmet color, consistent across the game and the broadcast view") per skin, in join order: the first keeps the rider's own helmet (0),
// the next ones get 1, 2, ... 19 (mtb-helmet.js: 20 colours, all different). A player keeps their colour while they stay; a free colour is
// reused by the next to join. The whiteboard gets the numbers in the players list, each phone its own (a 'helm' message, and in the join reply).
function assignHelms() {
  const live = [...P.values()].filter((p) => p.online || phase !== 'lobby').sort((a, b) => a.n - b.n), used = {};
  for (const p of live) { const u = used[p.rider] || (used[p.rider] = new Set()); if (p.helm != null && p.helmFor === p.rider && !u.has(p.helm)) u.add(p.helm); else p.helm = null; }
  for (const p of live) if (p.helm == null) { const u = used[p.rider]; let h = 0; while (u.has(h) && h < HELM_N - 1) h++; if (u.has(h)) h = u.size % HELM_N; p.helm = h; p.helmFor = p.rider; u.add(h); }   /* (past 20 on one skin the colours come round again) */
  if (H) for (const p of live) if (!p.fake && p.online && p.sentHelm !== p.helm) { p.sentHelm = p.helm; H.send(p.pid, { type: 'helm', h: p.helm }); }
}
addEventListener('message', (e) => {
  if (e.source !== cast.contentWindow) return; const m = e.data; if (!m || typeof m !== 'object' || !m.cast) return;
  if (m.cast === 'models') { castModels = m; renderStart(); }
  else if (m.cast === 'ready') { castReady = true; castPost({ cast: 'seed', seed }); castPost({ cast: 'packs', packs: packIds }); castPost(playersMsg()); if (phase === 'race' && NEWV[game]) castPost({ cast: 'go' }); renderStart(); }
  else if (m.cast === 'fakes' && FAKE) { m.list.forEach((x, i) => P.set(x.id, { pid: x.id, name: String(x.name).charAt(0) + String(x.name).slice(1).toLowerCase(), rider: RIDERS.includes(x.rider) ? x.rider : 'fox', online: true, n: i, fake: true, helm: x.helm | 0, helmFor: RIDERS.includes(x.rider) ? x.rider : 'fox' })); joined = Math.max(joined, m.list.length); renderList(); }   /* (?fake=N: the demo riders stand in the lobby like joined phones) */
  else if (m.cast === 'pos' && H) { const d = m.list.map((x) => x[2] ?? 0), l = m.list.map((x) => x[3] ?? 1), k = m.list.map((x) => x[4] || 'fox'), j = m.list.map((x) => x[5] ?? 0), more = NEWV[game] ? { w: m.list.map((x) => x[8] || ''), t: m.list.map((x) => x[6] || 0), o: m.list.map((x) => x[7] || 0) } : null; m.list.forEach(([id, p], i) => { const q = P.get(id); if (q && !q.fake) H.send(id, { type: 'pos', p, n: m.n, d, i, l, k, j, ...(more && q.st && q.st.fin ? more : {}) }); }); }   /* (d: every rider's progress for the phones' minimap, i: which one is this phone) */
  else if (m.cast === 'to' && H) { const p = P.get(m.id); if (p && !p.fake) H.send(m.id, { type: 'to', m: m.m }); }   /* (a sport's own message to one phone) */
  else if (m.cast === 'toAll' && H) { H.sendAll({ type: 'to', m: m.m }); }
  else if (m.cast === 'done') { if (phase !== 'race') return; phase = 'done'; $('endBtn').hidden = true; $('againBtn').hidden = false; $('ctl').classList.add('show'); $('ctl').classList.toggle('low', !!NEWV[game]);   /* (low: in the lower right corner, the new board's list and its title need the top) */
    olyAward(m.list); const R = olyRanks();
    if (H) for (const o of m.list) if (P.has(o.id) && !P.get(o.id).fake) { const r = R.find((x) => x.pid === o.id); H.send(o.id, { type: 'end', game, place: o.place, tplace: o.tplace, tn: o.tn, bench: !!o.bench, n: m.list.length, time: o.time, right: o.right, asked: o.asked, pts: o.pts, team: o.team, top: m.list.slice(0, 3).map((x) => x.name), list: m.list.map((x) => ({ id: x.id, name: x.name, rider: x.rider, helm: x.helm | 0, pts: x.pts, time: x.time, place: x.place, team: x.team, ...(x.own ? { own: x.own } : {}) })), oly: r ? { rank: r.rank, n: R.length, pts: r.pts, last: r.last || 0 } : null }); } }
});

// ---------- the lobby ----------
function renderList() {
  const L = [...P.values()].filter((p) => p.online), el = $('list'); $('count').textContent = L.length;
  el.classList.toggle('many', L.length > 12);
  el.innerHTML = L.length ? L.map((p) => `<button type="button" class="chip${kickArm === p.pid ? ' kick' : ''}${p.fake || p.ld || p.bad ? '' : ' loading'}" data-pid="${esc(p.pid)}" style="--c:${COLS[p.n % COLS.length]}" title="Click twice to remove"><i style="background-image:url(/sports/snow/ui/mtb/head-${p.rider}.webp);box-shadow:0 0 0 3px ${helmCss(p.rider, p.helm | 0)}" title="Helmet colour"></i><span>${esc(p.name)}</span></button>`).join('') : '<p class="empty">Players appear here when they join.</p>';
  for (const b of el.querySelectorAll('.chip')) { const p = P.get(b.dataset.pid); if (p && p.bad) { b.style.opacity = '.55'; b.title = `This phone cannot start the game (${p.bad}). The class can play without it.`; b.querySelector('span').textContent = `${p.name}: can't start`; } }
  renderStart(); if (H && phase === 'lobby') H.sendAll({ type: 'n', n: L.length });   // (the phones' waiting screen shows how many have joined)
}
// (2026-12-07, Michal: "make everything load on the PC and phones first before start") START waits until the whiteboard has every player's model
// loaded and its shaders built (castModels.ok), and every phone has the chosen game loaded (p.ld). A phone that stays stuck for 30 s no longer holds
// the class: then START says how many are still loading and works anyway (that phone joins in as soon as it has loaded)
let castModels = null, waitT0 = 0, waitTm = 0;
function renderStart() {
  const b = $('startBtn'), G = GAMES[game];
  if (!G) { b.disabled = true; b.textContent = 'CHOOSE A GAME'; return; }
  const L = [...P.values()].filter((p) => p.online && !p.bad), n = L.length, slow = L.filter((p) => !p.fake && !p.ld).length, board = castReady && (!n || (castModels && castModels.ok && castModels.of >= n));
  const waiting = n > 0 && (!board || slow > 0); if (waiting && !waitT0) waitT0 = Date.now(); if (!waiting) waitT0 = 0;
  const late = waitT0 && Date.now() - waitT0 > 30000 && castReady; clearTimeout(waitTm); if (waiting && !late) waitTm = setTimeout(renderStart, 1000);
  b.disabled = !castReady || (!n && !FAKE) || (waiting && !late);
  b.textContent = !castReady ? 'LOADING…' : !n && !FAKE ? 'WAITING FOR PLAYERS' : !waiting ? G.start : late ? `START (${slow || 'board'} still loading)` : slow ? `LOADING PHONES ${n - slow}/${n}…` : 'LOADING PLAYERS…';
}
$('list').addEventListener('click', (e) => { const b = e.target.closest('.chip'); if (!b) return; const pid = b.dataset.pid;
  if (P.get(pid) && P.get(pid).fake) return; if (kickArm === pid) { kickArm = null; if (H) H.kick(pid); P.delete(pid); assignHelms(); castPost(playersMsg()); } else { kickArm = pid; setTimeout(() => { if (kickArm === pid) { kickArm = null; renderList(); } }, 3000); } renderList(); });
function renderPack() {
  const ps = packIds.map((id) => PACKS.find((p) => p.id === id)).filter(Boolean), label = (p) => (window.FugioPacks && FugioPacks.label ? FugioPacks.label(p) : p.level);
  $('packBtn').innerHTML = ps.length ? `${esc(ps.length > 1 ? `${ps.length} packages` : ps[0].title)}<small>${esc(ps.map(label).join(' · '))} · change the words ›</small>` : 'Choose the words ›';
}
$('packBtn').onclick = async () => { if (!window.FugioPacks) return; const ids = await FugioPacks.open(PACKS, packIds, { theme: 'gummy' }); if (ids && ids.length) { packIds = ids; store.set('sports-packs', ids); renderPack(); castPost({ cast: 'packs', packs: packIds }); if (H) H.sendAll({ type: 'packs', packs: packIds }); } };
renderPack(); renderOly();
pickGame(GAMES[Q.get('game')] && GAMES[Q.get('game')].ready ? Q.get('game') : (GAMES[store.get('class-game', 'mtb')] || {}).ready ? store.get('class-game', 'mtb') : 'mtb', true);

// ---------- the game ----------
$('startBtn').onclick = () => {
  if ($('startBtn').disabled || !game) return; phase = 'race'; document.body.classList.add('racing'); $('lobby').hidden = true; $('ctl').hidden = false; $('endBtn').hidden = false; $('againBtn').hidden = true; $('ctl').classList.remove('show', 'low');
  $('endBtn').textContent = game === 'tennis' ? 'End early' : 'End game';
  qs = makeQs(); castPost(playersMsg()); castPost({ cast: 'go', slow: [...P].filter(([, p]) => !p.fake && !p.ld).map(([id]) => id) }); if (H) H.sendAll({ type: 'go', game, packs: packIds, ...(NEWV[game] ? { ver: verOf(game), seed, qs } : {}) });
  try { cast.focus(); } catch (e) { /* fine */ }
};
$('endBtn').onclick = () => { castPost({ cast: 'end' }); };
$('againBtn').onclick = () => { phase = 'lobby'; seed = newSeed(); castPost({ cast: 'again' }); castPost({ cast: 'seed', seed }); if (H) H.sendAll({ type: 'again', game, packs: packIds, seed, ver: verOf(game) });
  for (const [pid, p] of P) if (!p.online) P.delete(pid); document.body.classList.remove('racing'); $('lobby').hidden = false; $('ctl').hidden = true; $('ctl').classList.remove('show', 'low'); renderGames(); renderOly(true); renderList(); castPost(playersMsg()); };
$('fullBtn').onclick = () => { try { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen(); } catch (e) { /* not here */ } };
// (2026-12-04) the teacher's tab in the background: the broadcast keeps the standings and the finish going once a second; on the way back a short note
let hiddenAt = 0; document.addEventListener('visibilitychange', () => { if (phase !== 'race') return; if (document.hidden) { hiddenAt = Date.now(); return; }
  if (hiddenAt && Date.now() - hiddenAt > 3000) { let n = $('tabNote'); if (!n) { n = document.createElement('div'); n.id = 'tabNote'; n.style.cssText = 'position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:60;padding:10px 18px;border-radius:14px;background:rgba(20,24,40,.86);color:#fff;font:800 18px/1.3 Nunito,system-ui,sans-serif;pointer-events:none;transition:opacity .4s'; document.body.appendChild(n); }
    n.textContent = 'The game went on while this tab was hidden. Keep it on the big screen for the live broadcast.'; n.style.opacity = '1'; clearTimeout(n._t); n._t = setTimeout(() => { n.style.opacity = '0'; }, 6000); } hiddenAt = 0; });
let mouseT = 0; addEventListener('pointermove', () => { document.body.classList.add('mouse'); clearTimeout(mouseT); mouseT = setTimeout(() => document.body.classList.remove('mouse'), 2500); });

// ---------- the network ----------
(async () => {
  try {
    H = await hostGame({
      onHello(pid, me, isNew) {
        const name = String(me.name || '').replace(/[^\p{L}\p{N} .'-]/gu, '').trim().slice(0, 12) || 'Player', rider = RIDERS.includes(me.char) ? me.char : 'fox';
        const old = P.get(pid); if (old) Object.assign(old, { name, rider: phase === 'lobby' ? rider : old.rider, online: true }); else P.set(pid, { pid, name, rider, online: true, n: joined++ });
        const me2 = P.get(pid); assignHelms(); me2.sentHelm = me2.helm;   /* (the join reply carries it) */
        renderList(); castPost(playersMsg()); castPost({ cast: 'back', id: pid });
        const R = olyRanks(), r = R.find((x) => x.pid === pid);
        return { phase, game, ver: verOf(game), qs: phase === 'race' && qs ? qs : undefined, packs: packIds, n: [...P.values()].filter((p) => p.online).length, helm: me2.helm, seed, oly: r ? { rank: r.rank, n: R.length, pts: r.pts, last: r.last || 0 } : null };
      },
      onMessage(pid, m) {
        if (m.type === 'st' && m.st && typeof m.st === 'object') {   /* (2026-12-04: phones send only what changed; the whole state every 3 s ("full")) */
          const p = P.get(pid); if (!p) return; p.st = m.st.full || !p.st ? m.st : Object.assign(p.st, m.st); castPost({ cast: 'st', id: pid, st: p.st }); }
        else if (m.type === 'up') { if (P.has(pid)) castPost({ cast: 'up', id: pid, m: m.m }); }   /* (a sport's own message from a phone) */
        else if (m.type === 'ld') { const p = P.get(pid); if (p) { p.ld = !!m.ok && (m.game || 'mtb') === game; const bad = m.bad && m.game === game ? String(m.bad).slice(0, 80) : ''; if (bad !== (p.bad || '')) { p.bad = bad; castPost(playersMsg()); } renderList(); } }   /* (this phone's game has loaded: START waits for every phone) */
        else if (m.type === 'rider') { const p = P.get(pid); if (p && RIDERS.includes(m.rider) && phase === 'lobby') { p.rider = m.rider; assignHelms(); renderList(); castPost(playersMsg()); } }
      },
      onGone(pid) { const p = P.get(pid); if (!p) return; p.online = false; if (phase === 'lobby') { P.delete(pid); assignHelms(); castPost(playersMsg()); } else castPost({ cast: 'gone', id: pid }); renderList(); },
    });
    const code = H.code, url = new URL(`/sports/mtbclass/?c=${code}`, location.origin);
    $('code').textContent = code.replace(/(\d{3})(\d{3})/, '$1 $2');
    const qr = qrCanvas(url.href, 8), c = $('qr'); c.width = qr.width; c.height = qr.height; c.getContext('2d').drawImage(qr, 0, 0);
    $('netHint').textContent = 'Scan the QR code, or open fugio.co/mtb and type the code';
    window.MTBC = { code, P, OL: () => OL, get game() { return game; }, get phase() { return phase; }, get seed() { return seed; }, get qs() { return qs; } };
  } catch (e) { console.error(e); $('netHint').textContent = 'Could not open the class. Check the internet and reload the page.'; }
})();
