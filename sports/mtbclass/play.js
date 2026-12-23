// MTB Class Race: a student's phone (2026-12-02, Michal through the Prompt Queue: "every player gets their own questions and answers on their
// phone, plus a view of their own bike riding"). Join with the code (the QR code fills it in), a name and a rider; wait on this page while the
// race loads in the frame behind it; when the teacher presses START the frame (/sports/snow/?sport=mtb&cls=1) takes the screen. This page relays:
// the frame's state to the teacher about 4 times a second, the class place back into the frame.
// (2026-12-04, Session 2, Prompt Queue "class race fixes", after the 20-phone classroom test: a slow join tries again by itself; a dropped
// connection no longer ends the race: the ride goes on and the phone reconnects in the background for 3 minutes ("Reconnecting…"); the state
// goes as a small timestamped change (only what changed, rounded; the whole state every 3 s) instead of all 19 fields 4 times a second)
// (2026-12-07, Michal: "make multiplayer for every game") CLASS GAMES: the same join, one code for the whole lesson; the teacher's page says which game
// comes next ({type:'game'}) and this page loads that game's class frame (GAMES below). Besides the state relay, a sport's frame can talk to its
// broadcast: {cls:'up', m} from the frame goes up as {type:'up', m}; {type:'to', m} from the teacher's page comes in as {cls:'msg', m}. Between
// games the waiting screen shows the next game and this student's place in the class Olympics ({type:'oly'}).
import { joinGame, cleanCode } from './net.js?v=2';

const $ = (id) => document.getElementById(id);
const store = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } } };
const Q = new URLSearchParams(location.search), BOT = Q.get('bot');
const NAMES = { fox: 'Foxino', rob: 'Rob', bear: 'Bruno', hare: 'Holly', cat: 'Mia', raccoon: 'Rico', otter: 'Ollie', panda: 'Penny' };
const rid = () => Array.from(crypto.getRandomValues(new Uint8Array(9)), (b) => 'abcdefghijkmnpqrstuvwxyz23456789'[b % 32]).join('');
let pid = store.get('mtbc-pid', null); if (!pid) { pid = rid(); store.set('mtbc-pid', pid); }
let rider = store.get('mtbc-rider', 'fox'), G = null, frameReady = false, wantGo = false, started = false, finished = false, lastSend = 0, place = null, loadedPacks = '';
const GAMES = {
  mtb: { name: 'Mountain Bike', pic: '/sports/art/card-mtb.webp?v=1', url: (o) => `/sports/snow/index.html?sport=mtb&list=1&cls=1${o.ver ? '&mtb=new' : ''}&rider=${o.rider}&helm=${o.helm}${o.seed}`, load: 'Loading the trail…', ok: 'Ready to ride!' },
  halfpipe: { name: 'Snowboard', pic: '/sports/art/card-halfpipe.webp?v=2', url: (o) => `/sports/snow/index.html?sport=halfpipe&list=1&cls=1&rider=${o.rider}${o.seed}`, load: 'Waxing the board…', ok: 'Ready to ride!' },
  paddling: { name: 'Paddling', pic: '/sports/art/card-paddling.webp?v=1', url: (o) => `/sports/snow/index.html?sport=paddling&list=1&cls=1&rider=${o.rider}${o.seed}`, load: 'Filling the lake…', ok: 'Ready to paddle!' },
  tennis: { name: 'Tennis', pic: '/sports/art/card-tennis.webp?v=1', url: (o) => `/sports/tennis/index.html?list=1&cls=1&rider=${o.rider}${o.seed}`, load: 'Lining the courts…', ok: 'Ready to play!' },
};
let game = 'mtb', oly = null, lastEnd = null;   // (lastEnd: the teacher's result for this game: a late place update must not turn "YOU WON!" back into "FINISHED!")
let code = '', myName = '', recon = false, helm = 0, seed = null;   // (seed: the round's, from the teacher's page: every phone gets the same right paths)   // (helm: this rider's helmet colour, from the teacher's page; 2026-12-06)
// (22 Dec 2026, C1) ver 2 = the new version of the game (the teacher's page says so; for the Mountain Bike mtb2.js): one list of questions for the class (qs), its own state fields (KEEP2), and a phone that cannot start it says so (cantStart)
let ver = 0, qs = null, bad = '';
// (23 Dec 2026, C5) home first: the sentences he missed (from his game, after every one), then how the others ride (live, once a second with the places) and a cheer for each of them; after the end the class's results
let missed = [], live = null, cheerAt = 0; const LV = new Map();
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), hints = (t) => esc(t).replace(/\(([^)]*)\)/g, '<i>($1)</i>'), clock = (x) => { const s = Math.round(x * 10) / 10, m = Math.floor(s / 60); return m ? `${m}:${(s - m * 60).toFixed(1).padStart(4, '0')}` : s.toFixed(1); };
const show = (id) => { for (const s of ['join', 'wait', 'done']) $(s).hidden = s !== id; };
// (2026-12-03) the race frame is never display:none: it draws under the waiting screen (so the scene is warm when START comes) and fades in
const gameOn = (on) => { $('game').classList.toggle('off', !on); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const PAUSE = [1000, 2000, 3000, 5000, 8000];   // between tries (then every 8 s; at once when the phone says it is back online)
let wake = null; addEventListener('online', () => { if (wake) wake(); });
const pause = (k) => new Promise((r) => { const t = setTimeout(() => { wake = null; r(); }, PAUSE[Math.min(k, PAUSE.length - 1)]); wake = () => { clearTimeout(t); wake = null; r(); }; });

// ---------- the join form ----------
const qc = cleanCode(Q.get('c') || Q.get('code') || '');
if (qc.length === 6) { $('code').value = qc.replace(/(\d{3})(\d{3})/, '$1 $2'); $('codeRow').hidden = true; }
$('name').value = store.get('mtbc-name', '');
const pickR = (r) => { rider = r; for (const b of $('pick').children) b.setAttribute('aria-pressed', String(b.dataset.r === r)); };
pickR(NAMES[rider] ? rider : 'fox');
$('pick').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) pickR(b.dataset.r); });
$('code').addEventListener('input', () => { const c = cleanCode($('code').value); $('code').value = c.length > 3 ? `${c.slice(0, 3)} ${c.slice(3)}` : c; });
$('form').addEventListener('submit', (e) => { e.preventDefault(); join(); });
if (BOT && qc.length === 6) { if (!$('name').value) $('name').value = 'Bot ' + pid.slice(0, 3).toUpperCase(); setTimeout(join, 300); }

// a busy Wi-Fi or a slow phone: try again by itself a few times before asking the student to do anything
async function tryJoin(ms, onWait) {   // (keeps trying for ms: a starved phone or a crowded Wi-Fi can need a minute or two)
  let err = null; const t0 = Date.now();
  for (let k = 0; Date.now() - t0 < ms; k++) {
    try { return await joinGame(code, { pid, name: myName, char: rider }); }
    catch (e) { err = e; if (e.code === 'kicked' || e.code === 'full' || e.code === 'bad code') break; if (Date.now() - t0 < ms) { onWait && onWait(k); await pause(k); } }
  }
  throw err || new Error('Could not join.');
}
async function join() {
  const c = cleanCode($('code').value), name = $('name').value.trim().slice(0, 12);
  if (c.length !== 6) { $('err').textContent = 'The race code has 6 numbers. It is on the big screen.'; $('codeRow').hidden = false; return; }
  if (!name) { $('err').textContent = 'Type your name.'; $('name').focus(); return; }
  code = c; myName = name; store.set('mtbc-name', name); store.set('mtbc-rider', rider);
  $('err').textContent = ''; $('joinBtn').disabled = true; $('joinBtn').textContent = 'JOINING…';
  let g;
  try { g = await tryJoin(150000, () => { $('joinBtn').textContent = 'STILL CONNECTING…'; }); }
  catch (err) { $('err').textContent = err.message || 'Could not join.'; $('joinBtn').disabled = false; $('joinBtn').textContent = 'JOIN THE RACE'; if (err.code !== 'kicked' && err.code !== 'full') $('codeRow').hidden = false; return; }
  $('joinBtn').disabled = false; $('joinBtn').textContent = 'JOIN THE RACE';
  attach(g);
  const first = g.first || {}; if (first.helm != null) helm = first.helm | 0; if (first.seed != null) seed = first.seed >>> 0; if (GAMES[first.game]) { game = first.game; ver = first.ver | 0; } if (first.qs) qs = first.qs; setOly(first.oly);
  $('waitHead').style.backgroundImage = `url(/sports/snow/ui/mtb/head-${rider}.webp)`; $('waitTitle').textContent = `YOU'RE IN, ${name.toUpperCase()}!`;
  setN(first.n || 1); show('wait'); renderNext(); history.replaceState(null, '', `?c=${code}`);
  setPacks(first.packs, true);
  if (first.phase === 'race') { wantGo = true; goIfReady(); }   // (the race is on already: ride it from the start)
}
// (2026-12-07, Michal: "make everything load on the PC and phones first before start") the teacher's page hears when this phone's race is loaded
// (ld), and its START waits for every phone
const sendLd = () => { try { if (G) G.send({ type: 'ld', ok: frameReady, game, ...(bad ? { bad } : {}) }); } catch (e) { /* offline: sent again on reconnect */ } };
function attach(g) {
  G = g; setTimeout(sendLd, 0);
  g.on('go', (m) => { if (GAMES[m.game] && (m.game !== game || (m.ver | 0) !== ver) && !started) { game = m.game; ver = m.ver | 0; renderNext(); loadedPacks = ''; } if (m.ver && !started) { qs = m.qs || null; if (m.seed != null) seed = m.seed >>> 0; } setPacks(m.packs); wantGo = true; goIfReady(); });
  g.on('game', (m) => { if (!GAMES[m.game] || started) return; if (m.seed != null) seed = m.seed >>> 0; const ch = m.game !== game || (m.ver | 0) !== ver; game = m.game; ver = m.ver | 0; renderNext(); if (ch) setPacks(m.packs, true); });   // (the teacher chose the next game: load it now, while the class waits)
  g.on('to', (m) => post({ cls: 'msg', m: m.m }));
  g.on('oly', (m) => setOly(m));
  g.on('packs', (m) => { if (!started) setPacks(m.packs); });
  g.on('n', (m) => setN(m.n || 1));
  g.on('helm', (m) => { helm = m.h | 0; post({ cls: 'helm', h: helm }); });   // (another rider on the same skin left or came: the frame repaints the helmet)
  g.on('pos', (m) => { place = { p: m.p, n: m.n }; post({ cls: 'pos', p: m.p, n: m.n, d: m.d, i: m.i, l: m.l, k: m.k, j: m.j }); if (ver && m.w) live = m; if (finished) renderDone(lastEnd); });
  // (2026-12-03) the race is over: the whole class's 3D podium plays in the race frame (when this phone's rider got home; else the plain result page)
  g.on('end', (m) => { place = m.tplace ? { p: m.tplace, n: m.tn } : { p: m.place, n: m.n };   /* (a team game: the team's place among the teams) */ lastEnd = m; const home = finished; if (m.oly) setOly(m.oly); if (ver && started && !home && lastSt && lastSt.fin && Array.isArray(m.list)) return;   /* (the last one home is still rolling out: the podium comes when his game says it is finished) */ finished = true; renderDone(m);
    if (home && started && Array.isArray(m.list) && (m.game || 'mtb') === 'mtb') { for (const s of ['join', 'wait', 'done']) $(s).hidden = true; gameOn(true); post({ cls: 'podium', list: m.list, me: pid }); } else { show('done'); gameOn(false); } });
  g.on('again', (m) => { lastEnd = null; missed = []; live = null; if (m.seed != null) seed = m.seed >>> 0; if (GAMES[m.game]) { game = m.game; ver = m.ver | 0; } qs = null; started = false; finished = false; wantGo = false; place = null; show('wait'); renderNext(); gameOn(false); setPacks(m.packs, true); });
  g.onLost(() => { if (G !== g) return; G = null; reconnect(); });
}
function setN(n) { $('waitN').textContent = `${n} player${n === 1 ? '' : 's'}`; }
function renderNext() { const G2 = GAMES[game]; $('nextGame').hidden = !G2; if (!G2) return; $('nextName').textContent = G2.name; $('nextPic').style.backgroundImage = `url('${G2.pic}')`; document.body.style.setProperty('--gbg', `url('${G2.pic}')`); }   // (the phone background is the chosen game's picture)
const ORD = (n) => n + (n % 100 >= 11 && n % 100 <= 13 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
function setOly(o) { if (o === undefined) return; oly = o && o.rank ? o : null; for (const id of ['olyMe', 'olyMe2']) { $(id).hidden = !oly; if (oly) $(id).textContent = `OLYMPICS: ${ORD(oly.rank)} of ${oly.n} · ${oly.pts} point${oly.pts === 1 ? '' : 's'}${oly.last ? ` (+${oly.last})` : ''}`; } }

// ---------- the connection dropped (the Wi-Fi went, the phone slept): keep riding, keep trying for 3 minutes ----------
let pill = null;
function setPill(txt) {
  if (!pill && txt) { pill = document.createElement('div'); pill.style.cssText = 'position:fixed;left:50%;top:calc(10px + env(safe-area-inset-top));transform:translateX(-50%);z-index:50;padding:7px 14px;border-radius:999px;background:rgba(20,24,40,.82);color:#fff;font:800 14px/1.2 Nunito,system-ui,sans-serif;letter-spacing:.02em;pointer-events:none;box-shadow:0 4px 14px rgba(0,0,0,.25)'; document.body.appendChild(pill); }
  if (pill) { pill.textContent = txt || ''; pill.style.display = txt ? '' : 'none'; }
}
async function reconnect() {
  if (recon) return; recon = true;
  const racing = started && !finished, t0 = Date.now();
  if (racing) setPill('Reconnecting…'); else if (!finished) { show('wait'); $('waitLoad').textContent = 'Reconnecting…'; }
  let k = 0, why = null;
  while (!G && Date.now() - t0 < 180000) {
    await pause(k++);
    try {
      const g = await joinGame(code, { pid, name: myName, char: rider }); attach(g); const first = g.first || {}; if (first.phase === 'lobby' && first.seed != null) seed = first.seed >>> 0; if (first.helm != null && (first.helm | 0) !== helm) { helm = first.helm | 0; post({ cls: 'helm', h: helm }); }
      if (GAMES[first.game] && (first.game !== game || (first.ver | 0) !== ver) && (!started || first.phase === 'lobby')) { game = first.game; ver = first.ver | 0; renderNext(); loadedPacks = ''; } if (first.qs && !started) { qs = first.qs; if (first.seed != null) seed = first.seed >>> 0; } setOly(first.oly);
      if (first.phase === 'done' && !finished) { finished = true; renderDone(); show('done'); gameOn(false); }
      else if (first.phase === 'lobby' && (started || finished)) { started = false; finished = false; wantGo = false; place = null; show('wait'); gameOn(false); setPacks(first.packs, true); }   // (the teacher started a new round while we were away)
      else if (!started) { setN(first.n || 1); setPacks(first.packs); $('waitLoad').textContent = frameReady ? GAMES[game].ok : GAMES[game].load; if (first.phase === 'race') { wantGo = true; goIfReady(); } }
      sendState(true);   // (the teacher's screen gets the whole state at once)
    } catch (e) { if (e.code === 'kicked' || e.code === 'full') { why = e; break; } if (racing) setPill(`Reconnecting… (${k})`); }
  }
  recon = false; setPill(null);
  if (!G && !finished) { gameOn(false); started = false; show('join'); $('err').textContent = why ? why.message : 'The connection dropped. Check the Wi-Fi and join again.'; $('codeRow').hidden = !!why; }
}

// ---------- the race frame ----------
function setPacks(ids, force = false) {
  const key = JSON.stringify(ids || []); if (Array.isArray(ids) && ids.length) store.set('sports-packs', ids);
  if (force || (ver ? !loadedPacks : key !== loadedPacks)) {   /* (ver: the questions come with START, so new words need no new game) */ loadedPacks = key; loadFrame(); }
}
function loadFrame() {
  if (ver) { lastSt = null; sentSt = {}; missed = []; live = null; }
  frameReady = false; bad = ''; $('waitLoad').textContent = GAMES[game].load; retry(false); sendLd(); if (ver) { let gl = null; try { const c = document.createElement('canvas'); gl = c.getContext('webgl2') || c.getContext('webgl'); const x = gl && gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); } catch (e) { /* none */ } watch(); if (!gl) { $('game').src = 'about:blank'; cantStart('no 3D pictures'); return; } }
  $('game').src = `${GAMES[game].url({ rider, helm, ver, seed: seed != null ? `&seed=${seed}` : '' })}&pid=${pid}${BOT ? `&bot=${encodeURIComponent(BOT)}` : ''}${Q.get('botms') ? `&botms=${+Q.get('botms') | 0}` : ''}&t=${Date.now()}`;
}
// (22 Dec 2026, C1) a phone that cannot start the new game: it says so, the teacher's page hears it (ld, bad) and the class rides without waiting; TRY AGAIN loads it once more
let watchT = 0, retryB = null;
function retry(on) { if (on && !retryB) { retryB = document.createElement('button'); retryB.type = 'button'; retryB.className = 'go'; retryB.textContent = 'TRY AGAIN'; retryB.onclick = () => { if (started) { started = false; wantGo = true; } loadFrame(); }; $('wait').appendChild(retryB); } if (retryB) retryB.hidden = !on; $('waitMsg').textContent = on ? `This phone cannot start the ${GAMES[game].name} game. Your class can play without it.` : WAITMSG; }
const WAITMSG = $('waitMsg').textContent;
function cantStart(why) { clearInterval(watchT); bad = String(why || 'error').slice(0, 80); frameReady = false; if (finished) return; gameOn(false); show('wait'); $('waitLoad').textContent = 'Not ready'; retry(true); sendLd(); console.warn('cannot start', why); }
function watch() {
  clearInterval(watchT); const t0 = Date.now(), f = $('game'); let ran = false;
  watchT = setInterval(() => { if (frameReady) { clearInterval(watchT); return; } let why = ''; const t = Date.now() - t0;
    try { const d = f.contentDocument, x = d && d.getElementById('loadTxt'), b = d && d.getElementById('loadBar'); if (b && b.style.width) ran = true; if (x && /^Could not load/.test(x.textContent)) why = x.textContent; } catch (e) { /* not there yet */ }
    if (!why && !ran && t > 45000) why = 'the game did not open'; if (!why && t > 180000) why = 'loading takes too long'; if (why) cantStart(why); }, 1000);
}
const post = (m) => { try { $('game').contentWindow.postMessage(m, '*'); } catch (e) { /* loading */ } };
function goIfReady() { if (!wantGo || !frameReady || started) return; started = true; wantGo = false; gameOn(true); for (const s of ['join', 'wait', 'done']) $(s).hidden = true; post(ver ? { cls: 'go', seed, qs } : { cls: 'go' }); if (place) post({ cls: 'pos', p: place.p, n: place.n }); }

// ---------- the state for the teacher's screen: small, timestamped, only what changed ----------
// (the whiteboard uses these fields; numbers are rounded; s and the speed always go, the rest only when it changed; the whole state every 3 s
// and on a reconnect, so a lost message heals; tp = this phone's clock when the state was true, for the board's timeline)
// (2026-12-06) jq/ts/cts: a jump's slow-motion trick while its question is up (how slow, how fast the trick clip runs); crash/roll: a fall
const KEEP = ['s', 'vv', 'lane', 'air', 'y', 'vy', 'clip', 'fin', 'finT', 'ask', 'right', 'pts', 'asked', 'streak', 'kind', 'jq', 'ts', 'cts', 'crash', 'roll', 'ct', 'tk', 'fz', 'bo', 'sl', 'up'];
const ROUND = { s: 10, vv: 10, y: 100, vy: 10, finT: 100, ts: 1000, cts: 1000, roll: 100, ct: 1000 };
const KEEP2 = ['s', 'vv', 't', 'q', 'a', 'k', 'bon', 'air', 'y', 'pi', 'ro', 'clip', 'ct', 'cs', 'bo', 'fin', 'finT', 'pts', 'right', 'asked'], ROUND2 = { s: 100, vv: 100, t: 100, y: 100, pi: 100, ro: 100, ct: 100, cs: 100, finT: 100 };   // (what they mean: tell() in mtb2.js)
let lastSt = null, sentSt = {}, lastFull = -1e9;
function sendState(full = false) {
  if (!G || !lastSt) return;
  const t = performance.now(), c = {}, RO = ver ? ROUND2 : ROUND;
  for (const k of ver ? KEEP2 : KEEP) { let v = lastSt[k]; if (typeof v === 'number' && RO[k]) v = Math.round(v * RO[k]) / RO[k]; if (v !== undefined) c[k] = v; }
  full = full || t - lastFull > 3000 || !!c.fin;
  const d = { tp: Date.now() };
  for (const k in c) if (full || k === 's' || k === 'vv' || (ver && k === 't') || c[k] !== sentSt[k]) d[k] = c[k];
  if (full) { d.full = 1; lastFull = t; }
  sentSt = c; lastSend = t; G.send({ type: 'st', st: d });
}
addEventListener('message', (e) => {
  if (e.source !== $('game').contentWindow) return; const m = e.data; if (!m || typeof m !== 'object') return;
  if (m.cls === 'ready') { frameReady = true; bad = ''; retry(false); $('waitLoad').textContent = GAMES[game].ok; sendLd(); goIfReady(); }
  else if (m.cls === 'up') { if (G) G.send({ type: 'up', m: m.m }); }   /* (the sport's own message to its broadcast) */
  else if (m.cls === 'missed') { if (Array.isArray(m.list)) missed = m.list; }
  else if (m.cls === 'fail') cantStart(m.why);
  else if (m.cls === 'podiumOver') { if (lastEnd) { show('done'); gameOn(false); } }
  else if (m.snow === 'state' && m.st) { lastSt = m.st; if (G && (performance.now() - lastSend > 240 || m.st.fin)) sendState(); }
  else if (m.fsnow === 'finished') { finished = true; renderDone(lastEnd); if (ver && lastEnd && Array.isArray(lastEnd.list)) { post({ cls: 'podium', list: lastEnd.list, me: pid }); return; } gameOn(false); show('done'); }
  else if (m.fugio === 'leave') { if (G) G.close(); G = null; started = false; gameOn(false); show('join'); $('err').textContent = 'You left the game. Join again with the code.'; $('codeRow').hidden = false; }
});
function renderDone(end) {
  $('done').classList.toggle('rich', !!ver); $('done').classList.toggle('open', !!ver && !end); $('cards').hidden = !ver; if (ver) { renderHome(end); return; }
  const p = place; $('donePlace').innerHTML = p ? `P${p.p}<small> / ${p.n}</small>` : '';
  if (end) { const team = end.team != null; $('doneTitle').textContent = end.bench ? 'NEXT TIME YOU PLAY FIRST!' : p && p.p === 1 ? (team ? 'YOUR TEAM WON!' : 'YOU WON!') : team && end.tn === 2 ? 'GREAT MATCH!' : p && p.p ? `${team ? 'YOUR TEAM: ' : ''}${p.p}${['ST', 'ND', 'RD'][p.p - 1] || 'TH'} PLACE!` : game === 'mtb' ? 'RACE OVER!' : 'WELL DONE!';   /* (2026-12-07: "GAME OVER!" for everyone but the winner was a sad end for a class game: the place, as a cheer) */ $('doneStats').innerHTML = `${end.time != null ? `<span>${(+end.time).toFixed(1)} s</span>` : ''}${end.right != null && (end.asked || game === 'mtb') ? `<span>${end.right}/${end.asked || 12} right</span>` : ''}${end.pts != null ? `<span>${end.pts} point${end.pts === 1 ? '' : 's'}</span>` : ''}`; $('doneMsg').textContent = end.top && end.top.length && !team ? `Podium: ${end.top.join(', ')}` : 'Look at the big screen.'; }
  else { $('doneTitle').textContent = 'FINISHED!'; $('doneMsg').textContent = ver ? 'The others are still riding. Your place can still change: the clock stops while you read.' : 'Look at the big screen: the others are still playing.'; }
}

// ---------- home in a new game ----------
function renderHome(end) {
  const p = place, mine = end && end.list ? end.list.find((x) => x.id === pid) : null, at = live ? live.i : -1, time = mine ? mine.time : live && live.t[at] ? live.t[at] : lastSt && lastSt.fin ? lastSt.finT : null, own = mine ? mine.own : live && live.o[at], out = live && !end ? live.t.filter((t) => !t).length : 0;
  const right = end && end.right != null ? end.right : lastSt ? lastSt.right : null, asked = end && end.asked ? end.asked : lastSt ? lastSt.asked : 0;
  $('donePlace').innerHTML = p && p.p ? `P${p.p}<small> / ${p.n}</small>` : '';
  $('doneTitle').textContent = !end ? 'FINISHED!' : p && p.p === 1 ? 'YOU WON!' : p && p.p ? `${ORD(p.p).toUpperCase()} PLACE!` : 'RACE OVER!';
  $('doneStats').innerHTML = `${time ? `<span${own ? ' class="own"' : ''}>${clock(+time)}</span>` : ''}${right != null && asked ? `<span>${right}/${asked} right</span>` : ''}`;
  $('doneMsg').textContent = end ? (own === 'again' ? 'Your phone was loaded again, so your clock went on.' : own ? 'You started later, with a clock of your own.' : 'Look at the big screen!') : out ? `${out} still riding: your place can change. The clock stops while they read.` : 'Everybody is home. Look at the big screen!';
  // what he missed: the first card, so the time until the last one is home is worth something
  const key = `${missed.length}|${asked}`; $('learnK').parentNode.hidden = !missed.length && right != null && right < asked;   // (his list got lost: say nothing, not "you missed nothing")
  if ($('learn').dataset.k !== key) { $('learn').dataset.k = key; $('learnK').textContent = missed.length ? 'LEARN THESE' : 'WELL DONE!'; $('learn').className = missed.length ? '' : 'none'; $('learn').innerHTML = missed.length ? missed.map(([a, w, b]) => `<li>${hints(a)}<b>${esc(w)}</b>${hints(b)}</li>`).join('') : `<li>${asked ? 'You missed nothing!' : 'No questions this time.'}</li>`; }
  renderLive(end);
}
// the others: whoever still rides comes first, with a bar that shows how far, and GO!; below them those who are home, with their times. Each keeps his row, so a tap never hits the wrong one
function renderLive(end) {
  const L = end && Array.isArray(end.list) ? end.list.map((x, i) => ({ id: x.id, name: x.name, rider: x.rider, place: x.place || i + 1, time: x.time, own: x.own, me: x.id === pid, end: true })) : live ? live.w.map((name, i) => ({ id: `j${live.j[i]}`, j: live.j[i], name, rider: live.k[i], place: i + 1, p: live.d[i], time: live.t[i], own: live.o[i], me: i === live.i })) : [];
  $('liveCard').hidden = !L.length; if (!L.length) return; const out = L.filter((x) => !x.end && !x.time).length; $('liveK').textContent = end ? 'RESULTS' : out ? `STILL RIDING: ${out}` : 'ALL HOME!'; if (!L.some((x) => LV.has(x.id))) { LV.clear(); $('live').textContent = ''; }
  const seen = new Set(); L.sort((a, b) => (!a.end && !a.time ? 0 : 1) - (!b.end && !b.time ? 0 : 1) || a.place - b.place).forEach((x, i) => {
    seen.add(x.id); let r = LV.get(x.id); if (!r) { const el = document.createElement('div'); el.innerHTML = '<em></em><i></i><span><b></b><u><s></s></u></span><strong></strong><button type="button">GO!</button>'; $('live').appendChild(el); LV.set(x.id, r = { el }); [r.em, r.pic, r.nm, r.t, r.go] = el.children; r.b = r.nm.children[0]; r.bar = r.nm.children[1].firstChild; }
    const ride = !x.end && !x.time; r.el.className = `lv${ride ? ' ride' : ''}${x.me ? ' me' : ''}${x.own ? ' own' : ''}`; r.el.style.order = i; r.em.textContent = x.place; r.b.textContent = x.name; if (r.k !== x.rider) { r.k = x.rider; r.pic.style.backgroundImage = `url(/sports/snow/ui/mtb/head-${NAMES[x.rider] ? x.rider : 'fox'}.webp)`; } if (ride) r.bar.style.width = `${Math.round((x.p || 0) * 100)}%`; r.t.textContent = ride ? '' : x.time ? clock(+x.time) : '–'; r.go.hidden = !ride || x.me; r.go.dataset.j = x.j ?? ''; r.go.setAttribute('aria-label', `Cheer for ${x.name}`); });
  for (const [id, r] of LV) if (!seen.has(id)) { r.el.remove(); LV.delete(id); }
  if (end && $('live').dataset.end !== '1') { const me = L.find((x) => x.me), r = me && LV.get(me.id), B = $('live'); if (r) requestAnimationFrame(() => { B.scrollTop = r.el.offsetTop - B.offsetTop - (B.clientHeight - r.el.offsetHeight) / 2; }); } $('live').dataset.end = end ? '1' : '';   // (his own row in the middle when the results come)
}
// a cheer goes to the big screen and to the rider's phone; one every 0.8 s is enough
$('live').addEventListener('click', (e) => { const b = e.target.closest('button'), t = performance.now(); if (!b || !b.dataset.j || !G || t - cheerAt < 800) return; cheerAt = t; try { G.send({ type: 'up', m: { cheer: +b.dataset.j } }); } catch (x) { return; } b.classList.remove('hit'); void b.offsetWidth; b.classList.add('hit'); });
