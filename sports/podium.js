// podium.js — the FoxSports standings after every game (2026-11-30, Michal: "make like universal leader board in the style of menu stadium for
// sports with the 1/2 bottom half being the universal and behind the characters will be what sports you have played just background of the maps
// images created by chatgpt divided each by 45 degrees line the thickness of each thumbnail will depend on how much games you have selected";
// then: "it will be 3 standing podium after each game played nothing saved", medal points, picked fun names).
// Top half: a 3-step podium (ChatGPT art) with the three players standing on it by their standings; behind them the maps of the sports played
// in this visit, side by side in slices cut by 45° lines, each slice as wide as that sport's share of the games played.
// Bottom half: the leaderboard: medal points over every game of this visit (gold 3, silver 2, bronze 1), with the medals won and this game's
// points. Solo: only you on one block; in a party: you and your friend on a 2-and-1 podium. Nothing is saved: a reload starts again.
import { mountPodium3D } from './podium3d.js?v=4';
const ART = 'art/podium/';
const POD3D = !/[?&]pod3d=0/.test(location.search);   // (2026-11-30: the players as 3D models (Tripo winter cast); their 2D pictures stay if 3D can't load; ?pod3d=0 = 2D only)
const MAPS = { penalty: 'map-penalty', tennis: 'map-tennis', halfpipe: 'map-halfpipe', skijump: 'map-skijump', paddling: 'map-paddling', mtb: 'map-mtb', streetball: 'map-tennis', slalom: 'map-halfpipe', sled: 'map-skijump', biathlon: 'map-halfpipe' };
const PICS = { me: 'ch-foxino', friend: 'ch-stela', rob: 'ch-rob', pix: 'ch-pix', stela: 'ch-stela', gummy: 'ch-gummy' };
// (2026-11-30, Michal: "when there are only 1 player in a game make there only one space in the podium and thats for you so no positions ...
// for 2 players only 2 places") only the real players stand on it: solo = one plain block (no number) just for you, a friend = a 2-and-1
// podium. Each layout: its picture, its shape (w / h), how much screen height it needs per width (fit), and per place (1st, 2nd): where
// the feet stand (x, top: fractions of the picture), the 2D picture's height (h), where the writing starts (face), its width (fw), the
// 3D turn (yaw) and size (k), the widest a 3D player may be (w) and the colour of the points (cls)
const LAY = {
  1: { img: 'podium-solo', ar: '791 / 812', fit: 1.7, maxw: '400px', u: 0.66, spots: [{ x: 0.5, top: 0.075, h: 0.8, face: 0.34, fw: 0.78, yaw: 0, k: 1, w: 0.62, cls: 'p1' }] },
  2: { img: 'podium-duo', ar: '1184 / 865', fit: 1.32, u: 0.78, spots: [{ x: 0.727, top: 0.06, h: 0.86, face: 0.49, fw: 0.42, yaw: -0.22, k: 1, w: 0.4, cls: 'p1' },
    { x: 0.245, top: 0.255, h: 0.78, face: 0.6, fw: 0.42, yaw: 0.22, k: 0.95, w: 0.4, cls: 'p2' }] },
};
const ADJ = ['Swift', 'Happy', 'Brave', 'Sunny', 'Lucky', 'Jolly', 'Speedy', 'Snowy', 'Clever', 'Bouncy', 'Mighty', 'Sparkly', 'Zippy', 'Cosy', 'Frosty', 'Bold'];
const ANI = ['Otter', 'Panda', 'Penguin', 'Rabbit', 'Owl', 'Koala', 'Seal', 'Hedgehog', 'Puffin', 'Squirrel', 'Beaver', 'Lynx', 'Moose', 'Badger', 'Dolphin', 'Kitten'];
const hash = (s) => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
// a kid-safe fun name, the same on both phones for the same lobby name (a random one when no name was typed)
export function funName(seed) { const h = hash(seed); return `${ADJ[h % ADJ.length]} ${ANI[(h >>> 4) % ANI.length]} ${10 + ((h >>> 9) % 90)}`; }
// the friend's own fun name comes with his hello (over the public servers his typed name does not, so it cannot be made from it here); only a name from these lists counts
export const isFun = (s) => { const m = /^([A-Z][a-z]+) ([A-Z][a-z]+) (\d\d)$/.exec(s); return !!m && ADJ.includes(m[1]) && ANI.includes(m[2]); };
export const myFun = (name) => funName(name || VISIT);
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
    return { me: w >= 0 ? 1 : 2, friend: w <= 0 ? 1 : 2 };
  }
  let me;
  if (h2h) me = r.won ? 1 : 2;
  else if (snow) me = r.medal ? 4 - r.medal : 4;
  else if (id === 'penalty') me = (r.stars || 0) >= 3 ? 1 : (r.stars || 0) === 2 ? 2 : (r.stars || 0) === 1 ? 3 : 4;
  else me = r.won ? 1 : 2;
  return { me };   // (solo: only you: your own medal from the game, 2026-11-30)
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
// the screen: into `host` (the result veil); opts: { party, myName, fname, ffun (his own fun name), game (html of this game's result), btns (html), waiting }
export function renderPodium(host, o) {
  const who = o.party ? ['me', 'friend'] : ['me'], L = LAY[who.length];
  const name = { me: funName(o.myName || VISIT), friend: o.ffun || funName(o.fname || 'Friend'), rob: 'Rob', pix: 'Pix', stela: 'Stela', gummy: 'Gummy' };
  const rows = who.map((w, k) => ({ w, k, p: S.pts[w] || 0, m: S.med[w] || [0, 0, 0] })).sort((a, b) => b.p - a.p || b.m[0] - a.m[0] || b.m[1] - a.m[1] || a.k - b.k);
  const pc = (v) => `${(v * 100).toFixed(1)}%`, D = [0.15, 0.05];
  const chars = rows.map((x, i) => { const s = L.spots[i]; return `<div class="pod-ch ${s.cls}${x.w === 'me' ? ' me' : ''}" style="--d:${D[i]}s;left:${pc(s.x)};bottom:${pc(1 - s.top)};height:${pc(s.h)}"><img src="${ART}${PICS[x.w]}.webp?v=1" alt=""></div>`; }).join('');
  // each player's name, medal points, medals and this game's points are written on the front of their own block
  const md = (m) => `${m[0] ? `🥇${m[0] > 1 ? '×' + m[0] : ''} ` : ''}${m[1] ? `🥈${m[1] > 1 ? '×' + m[1] : ''} ` : ''}${m[2] ? `🥉${m[2] > 1 ? '×' + m[2] : ''}` : ''}`.trim();
  const faces = rows.map((x, i) => { const s = L.spots[i]; return `<div class="pod-face ${s.cls}" style="--d:${D[i]}s;left:${pc(s.x)};top:${pc(s.face)};width:${pc(s.fw)}">${x.w === 'me' && o.party ? '<span class="you">YOU</span>' : ''}<span class="nm">${esc(name[x.w])}</span>`
    + `<span class="pt">${x.p}</span><span class="pl">MEDAL POINTS</span>${md(x.m) || (!o.waiting && S.last[x.w]) ? `<span class="md">${md(x.m)}${!o.waiting && S.last[x.w] ? ` <b class="gain">+${S.last[x.w]}</b>` : ''}</span>` : ''}</div>`; }).join('');
  host.innerHTML = `<div class="pod n${who.length}"><div class="pod-bg"></div><div class="pod-shade"></div>
    <div class="pod-words"><span class="pod-k">${who.length === 1 ? 'YOUR MEDALS' : 'STANDINGS'}</span><span class="pod-t">${S.games === 1 ? 'AFTER 1 GAME' : `AFTER ${S.games} GAMES`}</span><div class="pod-game">${o.game || ''}</div></div>
    <div class="pod-base" style="--ar:${L.ar};--fit:${L.fit}${L.maxw ? `;--maxw:${L.maxw}` : ''}"><img class="pod-img" src="${ART}${L.img}.webp?v=1" alt="">${chars}${faces}</div>
    <div class="pod-act">${o.btns || ''}</div></div>`;
  slices(host.querySelector('.pod-bg'));
  if (POD3D) mountPodium3D(host, rows, L).catch((e) => console.warn('podium 3d', e));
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
