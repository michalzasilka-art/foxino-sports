// podium.js — the FoxSports standings after every game (2026-11-30, Michal: "make like universal leader board in the style of menu stadium for
// sports with the 1/2 bottom half being the universal and behind the characters will be what sports you have played just background of the maps
// images created by chatgpt divided each by 45 degrees line the thickness of each thumbnail will depend on how much games you have selected";
// then: "it will be 3 standing podium after each game played nothing saved", medal points, picked fun names).
// Top half: a 3-step podium (ChatGPT art) with the three players standing on it by their standings; behind them the maps of the sports played
// in this visit, side by side in slices cut by 45° lines, each slice as wide as that sport's share of the games played.
// Bottom half: the leaderboard: medal points over every game of this visit (gold 3, silver 2, bronze 1), with the medals won and this game's
// points. Solo: you, Rob and Pix; in a party: you, your friend and Rob. Nothing is saved: a reload starts again.
import { mountPodium3D } from './podium3d.js?v=3';
const ART = 'art/podium/';
const POD3D = !/[?&]pod3d=0/.test(location.search);   // (2026-11-30: the players as 3D models (Tripo winter cast); their 2D pictures stay if 3D can't load; ?pod3d=0 = 2D only)
const MAPS = { penalty: 'map-penalty', tennis: 'map-tennis', halfpipe: 'map-halfpipe', skijump: 'map-skijump', paddling: 'map-paddling', streetball: 'map-tennis', slalom: 'map-halfpipe', sled: 'map-skijump', biathlon: 'map-halfpipe' };
const PICS = { me: 'ch-foxino', friend: 'ch-stela', rob: 'ch-rob', pix: 'ch-pix', stela: 'ch-stela', gummy: 'ch-gummy' };
// (2026-11-30, Michal chose the winter cast Foxino, Stela, Pix, Rob and Gummy) solo: you, Rob and one more rival picked for this visit
const THIRD = ['pix', 'stela', 'gummy'][Math.floor(Math.random() * 3)];
const ADJ = ['Swift', 'Happy', 'Brave', 'Sunny', 'Lucky', 'Jolly', 'Speedy', 'Snowy', 'Clever', 'Bouncy', 'Mighty', 'Sparkly', 'Zippy', 'Cosy', 'Frosty', 'Bold'];
const ANI = ['Otter', 'Panda', 'Penguin', 'Rabbit', 'Owl', 'Koala', 'Seal', 'Hedgehog', 'Puffin', 'Squirrel', 'Beaver', 'Lynx', 'Moose', 'Badger', 'Dolphin', 'Kitten'];
const hash = (s) => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
// a kid-safe fun name, the same on both phones for the same lobby name (a random one when no name was typed)
export function funName(seed) { const h = hash(seed); return `${ADJ[h % ADJ.length]} ${ANI[(h >>> 4) % ANI.length]} ${10 + ((h >>> 9) % 90)}`; }
const VISIT = 'v' + Math.random().toString(36).slice(2);
const S = { pts: {}, med: {}, last: {}, played: {}, done: new Set(), seen: new Set(), games: 0 };
const PTS = [0, 3, 2, 1, 0];   // (place 1, 2, 3; 4 = no medal)
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

// this game's places for the three players, or null while the friend's result is still missing
function places(id, r, th, party, snow, k) {
  const h2h = id === 'tennis' || id === 'streetball' || (id === 'penalty' && r.shootout);
  if (party) {
    let w;   // (1 I won, 0 a draw, -1 my friend won)
    if (id === 'tennis' || (id === 'penalty' && r.shootout) || (id === 'streetball' && th)) w = id === 'streetball' ? Math.sign(r.goals - r.vs) : r.won ? 1 : -1;
    else if (!th) return null;
    else if (snow) w = r.score === th.score ? 0 : (r.better === 'low' ? r.score < th.score : r.score > th.score) ? 1 : -1;
    else if (id === 'penalty') w = Math.sign((r.goals || 0) - (th.goals || 0));
    else w = 0;
    return { me: w >= 0 ? 1 : 2, friend: w <= 0 ? 1 : 2, rob: 3 };
  }
  let me;
  if (h2h) me = r.won ? 1 : 2;
  else if (snow) me = r.medal ? 4 - r.medal : 4;
  else if (id === 'penalty') me = (r.stars || 0) >= 3 ? 1 : (r.stars || 0) === 2 ? 2 : (r.stars || 0) === 1 ? 3 : 4;
  else me = r.won ? 1 : 2;
  if (h2h) return { me, rob: me === 1 ? 2 : 1, [THIRD]: 3 };
  const free = [1, 2, 3, 4].filter((p) => p !== me).slice(0, 2), robFirst = (hash(id + k) & 1) === 0;   // (Rob and Pix share the places left, taking turns)
  return { me, rob: robFirst ? free[0] : free[1], [THIRD]: robFirst ? free[1] : free[0] };
}
// add this game once (a key per round + game); returns this game's points per player (or null while waiting)
export function scoreGame(key, id, r, th, party, snow) {
  if (!S.seen.has(key)) { S.seen.add(key); S.played[id] = (S.played[id] || 0) + 1; S.games++; }
  if (S.done.has(key)) return S.last;
  const pl = places(id, r || {}, th, party, snow, key); if (!pl) return null;
  S.done.add(key); S.last = {};
  for (const [who, p] of Object.entries(pl)) { const n = PTS[p] || 0; S.pts[who] = (S.pts[who] || 0) + n; S.last[who] = n; const m = S.med[who] || (S.med[who] = [0, 0, 0]); if (p <= 3) m[p - 1]++; }
  return S.last;
}
// the screen: into `host` (the result veil); opts: { party, myName, fname, game (html of this game's result), btns (html), waiting }
export function renderPodium(host, o) {
  const who = o.party ? ['me', 'friend', 'rob'] : ['me', 'rob', THIRD];
  const name = { me: funName(o.myName || VISIT), friend: funName(o.fname || 'Friend'), rob: 'Rob', pix: 'Pix', stela: 'Stela', gummy: 'Gummy' };
  const rows = who.map((w, k) => ({ w, k, p: S.pts[w] || 0, m: S.med[w] || [0, 0, 0] })).sort((a, b) => b.p - a.p || b.m[0] - a.m[0] || b.m[1] - a.m[1] || a.k - b.k);
  const spot = ['p1', 'p2', 'p3'];   // (1st in the middle, 2nd on the left, 3rd on the right)
  const chars = rows.map((x, i) => `<div class="pod-ch ${spot[i]}${x.w === 'me' ? ' me' : ''}" style="--d:${[0.25, 0.05, 0.15][i]}s"><img src="${ART}${PICS[x.w]}.webp?v=1" alt=""></div>`).join('');
  // (v2) each player's name, medal points, medals and this game's points are written on the front of their own block
  const md = (m) => `${m[0] ? `🥇${m[0] > 1 ? '×' + m[0] : ''} ` : ''}${m[1] ? `🥈${m[1] > 1 ? '×' + m[1] : ''} ` : ''}${m[2] ? `🥉${m[2] > 1 ? '×' + m[2] : ''}` : ''}`.trim();
  const faces = rows.map((x, i) => `<div class="pod-face ${spot[i]}" style="--d:${[0.25, 0.05, 0.15][i]}s">${x.w === 'me' ? '<span class="you">YOU</span>' : ''}<span class="nm">${esc(name[x.w])}</span>`
    + `<span class="pt">${x.p}</span><span class="pl">MEDAL POINTS</span>${md(x.m) || (!o.waiting && S.last[x.w]) ? `<span class="md">${md(x.m)}${!o.waiting && S.last[x.w] ? ` <b class="gain">+${S.last[x.w]}</b>` : ''}</span>` : ''}</div>`).join('');
  host.innerHTML = `<div class="pod"><div class="pod-bg"></div><div class="pod-shade"></div>
    <div class="pod-words"><span class="pod-k">STANDINGS</span><span class="pod-t">${S.games === 1 ? 'AFTER 1 GAME' : `AFTER ${S.games} GAMES`}</span><div class="pod-game">${o.game || ''}</div></div>
    <div class="pod-base"><img class="pod-img" src="${ART}podium2.webp?v=1" alt="">${chars}${faces}</div>
    <div class="pod-act">${o.btns || ''}</div></div>`;
  slices(host.querySelector('.pod-bg'));
  if (POD3D) mountPodium3D(host, rows).catch((e) => console.warn('podium 3d', e));
  if (!host._ro) { host._ro = new ResizeObserver(() => { const bg = host.querySelector('.pod-bg'); if (bg) slices(bg); }); host._ro.observe(host.parentElement || host); }
}
// the maps behind the podium: one slice per sport played, cut by 45° lines, each as wide as its share of the games
function slices(bg) {
  const W = bg.clientWidth, H = bg.clientHeight; if (!W || !H) return;
  const ids = Object.keys(S.played).filter((k) => S.played[k] > 0), tot = ids.reduce((t, k) => t + S.played[k], 0) || 1;
  if (!ids.length) { bg.innerHTML = ''; return; }
  const span = W + H; let x = -H, html = '', lines = '';   // (a 45° edge moves H sideways over the height: the slices share the width W + H)
  ids.forEach((id, i) => { const w = span * S.played[id] / tot, a = x, b = x + w; x = b;
    const poly = `polygon(${a}px ${H}px, ${b}px ${H}px, ${b + H}px 0px, ${a + H}px 0px)`, cx = Math.max(0, Math.min(W, (a + b) / 2 + H / 2));
    html += `<div class="pod-sl" style="clip-path:${poly};-webkit-clip-path:${poly};background-image:url(${ART}${MAPS[id] || 'map-halfpipe'}.webp?v=1);background-position:${(cx / W * 100).toFixed(1)}% 50%"></div>`;
    if (i < ids.length - 1) lines += `<line x1="${b}" y1="${H}" x2="${b + H}" y2="0"/>`; });
  bg.innerHTML = html + `<svg class="pod-lines" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${lines}</svg>`;
}
export function podiumState() { return S; }
