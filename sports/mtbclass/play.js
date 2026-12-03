// MTB Class Race: a student's phone (2026-12-02, Michal through the Prompt Queue: "every player gets their own questions and answers on their
// phone, plus a view of their own bike riding"). Join with the code (the QR code fills it in), a name and a rider; wait on this page while the
// race loads in the frame behind it; when the teacher presses START the frame (/sports/snow/?sport=mtb&cls=1) takes the screen. This page relays:
// the frame's state to the teacher about 4 times a second, the class place back into the frame.
import { joinGame, cleanCode } from './net.js?v=1';

const $ = (id) => document.getElementById(id);
const store = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } } };
const Q = new URLSearchParams(location.search), BOT = Q.get('bot');
const NAMES = { fox: 'Foxino', rob: 'Rob', bear: 'Bruno', hare: 'Holly' };
const rid = () => Array.from(crypto.getRandomValues(new Uint8Array(9)), (b) => 'abcdefghijkmnpqrstuvwxyz23456789'[b % 32]).join('');
let pid = store.get('mtbc-pid', null); if (!pid) { pid = rid(); store.set('mtbc-pid', pid); }
let rider = store.get('mtbc-rider', 'fox'), G = null, frameReady = false, wantGo = false, started = false, finished = false, lastSend = 0, place = null, loadedPacks = '', tries = 0;
const show = (id) => { for (const s of ['join', 'wait', 'done']) $(s).hidden = s !== id; };
// (2026-12-03) the race frame is never display:none: it draws under the waiting screen (so the scene is warm when START comes) and fades in
const gameOn = (on) => { $('game').classList.toggle('off', !on); };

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

async function join() {
  const code = cleanCode($('code').value), name = $('name').value.trim().slice(0, 12);
  if (code.length !== 6) { $('err').textContent = 'The race code has 6 numbers. It is on the big screen.'; $('codeRow').hidden = false; return; }
  if (!name) { $('err').textContent = 'Type your name.'; $('name').focus(); return; }
  store.set('mtbc-name', name); store.set('mtbc-rider', rider);
  $('err').textContent = ''; $('joinBtn').disabled = true; $('joinBtn').textContent = 'JOINING…';
  try { G = await joinGame(code, { pid, name, char: rider }); }
  catch (err) { $('err').textContent = err.message || 'Could not join.'; $('joinBtn').disabled = false; $('joinBtn').textContent = 'JOIN THE RACE'; if (err.code !== 'kicked' && err.code !== 'full') $('codeRow').hidden = false; return; }
  tries = 0; $('joinBtn').disabled = false; $('joinBtn').textContent = 'JOIN THE RACE';
  const first = G.first || {};
  $('waitHead').style.backgroundImage = `url(/sports/snow/ui/mtb/head-${rider}.webp)`; $('waitTitle').textContent = `YOU'RE IN, ${name.toUpperCase()}!`;
  setN(first.n || 1); show('wait'); history.replaceState(null, '', `?c=${code}`);
  G.on('go', (m) => { setPacks(m.packs); wantGo = true; goIfReady(); });
  G.on('packs', (m) => { if (!started) setPacks(m.packs); });
  G.on('n', (m) => setN(m.n || 1));
  G.on('pos', (m) => { place = { p: m.p, n: m.n }; post({ cls: 'pos', p: m.p, n: m.n, d: m.d, i: m.i }); if (finished) renderDone(); });
  // (2026-12-03) the race is over: the whole class's 3D podium plays in the race frame (when this phone's rider got home; else the plain result page)
  G.on('end', (m) => { place = { p: m.place, n: m.n }; const home = finished; finished = true; renderDone(m);
    if (home && started && Array.isArray(m.list)) { for (const s of ['join', 'wait', 'done']) $(s).hidden = true; gameOn(true); post({ cls: 'podium', list: m.list, me: pid }); } else { show('done'); gameOn(false); } });
  G.on('again', (m) => { started = false; finished = false; wantGo = false; place = null; show('wait'); gameOn(false); setPacks(m.packs, true); });
  G.onLost(() => { if (finished) return; G = null; gameOn(false); started = false; show('join'); $('err').textContent = 'The connection dropped. Join again.'; if (tries++ < 3) setTimeout(join, 1500); });
  setPacks(first.packs, true);
  if (first.phase === 'race') { wantGo = true; goIfReady(); }   // (the race is on already: ride it from the start)
}
function setN(n) { $('waitN').textContent = `${n} rider${n === 1 ? '' : 's'}`; }

// ---------- the race frame ----------
function setPacks(ids, force = false) {
  const key = JSON.stringify(ids || []); if (Array.isArray(ids) && ids.length) store.set('sports-packs', ids);
  if (key !== loadedPacks || force) { loadedPacks = key; loadFrame(); }
}
function loadFrame() {
  frameReady = false; $('waitLoad').textContent = 'Loading the trail…';
  $('game').src = `/sports/snow/index.html?sport=mtb&list=1&cls=1&rider=${rider}${BOT ? `&bot=${encodeURIComponent(BOT)}` : ''}&t=${Date.now()}`;
}
const post = (m) => { try { $('game').contentWindow.postMessage(m, '*'); } catch (e) { /* loading */ } };
function goIfReady() { if (!wantGo || !frameReady || started) return; started = true; wantGo = false; gameOn(true); for (const s of ['join', 'wait', 'done']) $(s).hidden = true; post({ cls: 'go' }); if (place) post({ cls: 'pos', p: place.p, n: place.n }); }
addEventListener('message', (e) => {
  if (e.source !== $('game').contentWindow) return; const m = e.data; if (!m || typeof m !== 'object') return;
  if (m.cls === 'ready') { frameReady = true; $('waitLoad').textContent = 'Ready to ride!'; goIfReady(); }
  else if (m.snow === 'state' && m.st && G) { const t = performance.now(); if (t - lastSend > 240 || m.st.fin) { lastSend = t; G.send({ type: 'st', st: m.st }); } }
  else if (m.fsnow === 'finished') { finished = true; gameOn(false); renderDone(); show('done'); }
  else if (m.fugio === 'leave') { if (G) G.close(); G = null; started = false; gameOn(false); show('join'); $('err').textContent = 'You left the race. Join again with the code.'; $('codeRow').hidden = false; }
});
function renderDone(end) {
  const p = place; $('donePlace').innerHTML = p ? `P${p.p}<small> / ${p.n}</small>` : '';
  if (end) { $('doneTitle').textContent = p && p.p === 1 ? 'YOU WON!' : 'RACE OVER!'; $('doneStats').innerHTML = `${end.time != null ? `<span>${end.time.toFixed(1)} s</span>` : ''}<span>${end.right}/${end.asked || 12} right</span><span>${end.pts} points</span>`; $('doneMsg').textContent = end.top && end.top.length ? `Podium: ${end.top.join(', ')}` : ''; }
  else { $('doneTitle').textContent = 'FINISHED!'; $('doneMsg').textContent = 'Look at the big screen: the others are still riding.'; }
}
