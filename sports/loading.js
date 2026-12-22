// loading.js — each FoxSports game's loading screen in that game's own look (2026-12-01, Michal: "make the loading in each game sport discipline
// look better with the style of the game itself"). The page's own #loading (its title, bar and words, filled by the game as before) gets: the
// sport's card picture (big, framed, gently floating) over a soft blurred copy of it in the sport's colours, the title in the game's font, a bar
// in the game's colours whose end carries the sport's ball (football, tennis ball, basketball, snowflake, water drop), and a gentle stream behind
// (snow, bubbles, confetti or sparkles). Each page loads it with <script type="module" src="/sports/loading.js" data-sport="…"> right after
// #loading; the snow engine's page says nothing: its ?sport= decides.
import { ambient } from './burst.js?v=3';
const ART = '/sports/art/';
const SNOW = { a: '#5aa8f0', b: '#d6ecff', ink: '#22307f', glow: 'rgba(255,255,255,.55)', fill: 'linear-gradient(90deg,#ffffff,#bfe6ff)', knob: 'flake', amb: 'snow', font: "'Luckiest Guy','Lilita One',sans-serif" };
const T = {
  penalty: { card: 'card-penalties', a: '#2fa35c', b: '#0c5a31', ink: '#073a1f', glow: 'rgba(255,240,120,.45)', fill: 'linear-gradient(90deg,#ffcd1c,#ff7d22)', knob: 'football', amb: 'confetti', font: "'Lilita One',sans-serif" },
  tennis: { card: 'card-tennis', a: '#4a9cf0', b: '#1a47a8', ink: '#0d2a6b', glow: 'rgba(216,240,58,.45)', fill: 'linear-gradient(90deg,#f2ff7a,#c8e324)', knob: 'tennis', amb: 'sparkle', font: "'Lilita One',sans-serif" },
  streetball: { card: 'card-streetball', a: '#8a47e0', b: '#ff7a2f', ink: '#3a1470', glow: 'rgba(255,170,80,.5)', fill: 'linear-gradient(90deg,#ffb347,#ff6a1f)', knob: 'basket', amb: 'sparkle', font: "'Lilita One',sans-serif" },
  halfpipe: { ...SNOW, card: 'card-halfpipe', a: '#1c2270', b: '#4a6fe0', ink: '#0c1050', glow: 'rgba(140,255,210,.4)', fill: 'linear-gradient(90deg,#ffffff,#9fe8ff)' },
  slalom: { ...SNOW, card: 'card-slalom' }, skijump: { ...SNOW, card: 'card-skijump' }, sled: { ...SNOW, card: 'card-sled' }, biathlon: { ...SNOW, card: 'card-biathlon' },
  mtb: { card: 'card-mtb2', a: '#3f9a4c', b: '#0f4d2c', ink: '#0b3a1c', glow: 'rgba(255,214,90,.5)', fill: 'linear-gradient(90deg,#ffe27a,#f5a623)', knob: 'wheel', amb: 'leaves', font: "'Lilita One',sans-serif" },   // (2026-12-02: Mountain Bike)
  climb: { card: 'card-climb-summit', cv: 4, a: '#59aff5', b: '#6b707a', ink: '#1d2a4a', glow: 'rgba(255,214,90,.55)', fill: 'linear-gradient(90deg,#ffe27a,#ffb321)', knob: 'ring', amb: 'sparkle', font: "'Lilita One',sans-serif" },   // (2026-12-21: Summit Club, Michal's map: sky blue, stone grey, warm yellow)   // (2026-12-18: Jungle Climb, was the snowy Mountain Climb)
  darts: { card: 'card-darts', a: '#ff8a2a', b: '#7b3fd1', ink: '#2a1060', glow: 'rgba(255,226,120,.5)', fill: 'linear-gradient(90deg,#ffe27a,#ff5fa2)', knob: 'ring', amb: 'confetti', font: "'Lilita One',sans-serif" },   // (2026-12-20: Darts, C2)
  bmx: { card: 'card-bmx', a: '#ff8a4a', b: '#5b2bb0', ink: '#2a1050', glow: 'rgba(255,190,120,.5)', fill: 'linear-gradient(90deg,#ffd84a,#ff7a2a)', knob: 'ring', amb: 'sparkle', font: "'Lilita One',sans-serif" },   // (2026-12-17: BMX)
  aqua: { card: 'card-aqua', cv: 4, a: '#38d8e8', b: '#1a7fd0', ink: '#08305c', glow: 'rgba(160,240,255,.5)', fill: 'linear-gradient(90deg,#9ff3ff,#2fd0e8)', knob: 'ring', amb: 'bubbles', font: "'Lilita One',sans-serif" },
  jetski: { card: 'card-jetski', a: '#38c8f0', b: '#1660b8', ink: '#08305c', glow: 'rgba(160,240,255,.5)', fill: 'linear-gradient(90deg,#9ff3ff,#2fb6ff)', knob: 'ring', amb: 'sparkle', font: "'Lilita One',sans-serif" },
  canyon: { card: 'card-canyon', a: '#ff9a4a', b: '#a8362a', ink: '#4a1408', glow: 'rgba(255,214,120,.5)', fill: 'linear-gradient(90deg,#ffe27a,#ff9a2e)', knob: 'ring', amb: 'sparkle', font: "'Lilita One',sans-serif" },   // (2026-12-15: Canyon Flight)
  paddling: { card: 'card-paddling', a: '#17b6d8', b: '#06507e', ink: '#043552', glow: 'rgba(160,240,255,.5)', fill: 'linear-gradient(90deg,#c9f6ff,#2fc0ee)', knob: 'drop', amb: 'bubbles', font: "'Lilita One',sans-serif" },
};
// the bar's end: the sport's ball, drawn as a small picture
const KNOB = {
  football: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'><circle cx='20' cy='20' r='18' fill='#fff' stroke='#222' stroke-width='2'/><path d='M20 12l7 5-3 8h-8l-3-8z' fill='#222'/><path d='M20 12V3M27 17l8-3M24 25l5 7M16 25l-5 7M13 17l-8-3' stroke='#222' stroke-width='2'/></svg>`,
  tennis: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'><defs><radialGradient id='g' cx='.35' cy='.3'><stop offset='0' stop-color='#f6ff9a'/><stop offset='.6' stop-color='#d8f03a'/><stop offset='1' stop-color='#93ae12'/></radialGradient></defs><circle cx='20' cy='20' r='18' fill='url(#g)'/><path d='M6 8a18 18 0 0 1 0 24M34 8a18 18 0 0 0 0 24' fill='none' stroke='#fff' stroke-width='2.6'/></svg>`,
  basket: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'><circle cx='20' cy='20' r='18' fill='#f07a22' stroke='#5a2a08' stroke-width='2'/><path d='M2 20h36M20 2v36M8 7c6 6 6 20 0 26M32 7c-6 6-6 20 0 26' fill='none' stroke='#5a2a08' stroke-width='2'/></svg>`,
  flake: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'><circle cx='20' cy='20' r='19' fill='#2b5fd0' stroke='#fff' stroke-width='2'/><g stroke='#fff' stroke-width='2.6' stroke-linecap='round'><path d='M20 7v26M8.7 13.5l22.6 13M8.7 26.5l22.6-13'/><path d='M16 9l4 4 4-4M16 31l4-4 4 4M7.6 18l5.4 1.5-1.5-5.4M32.4 22l-5.4-1.5 1.5 5.4M7.6 22l5.4-1.5-1.5 5.4M32.4 18l-5.4 1.5 1.5-5.4' fill='none'/></g></svg>`,
  wheel: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'><circle cx='20' cy='20' r='17' fill='none' stroke='#2a2a30' stroke-width='5'/><circle cx='20' cy='20' r='13.5' fill='none' stroke='#c9ccd6' stroke-width='1.6'/><g stroke='#e8eaf0' stroke-width='1.4'><path d='M20 7v26M7 20h26M10.8 10.8l18.4 18.4M29.2 10.8L10.8 29.2'/></g><circle cx='20' cy='20' r='3.6' fill='#7b3fd1' stroke='#fff' stroke-width='1.4'/></svg>`,
  ring: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'><circle cx='20' cy='20' r='14' fill='none' stroke='#b86a00' stroke-width='9'/><circle cx='20' cy='20' r='14' fill='none' stroke='#ffc928' stroke-width='6'/><path d='M11 13a12 12 0 0 1 9-5' stroke='#fff6c0' stroke-width='2.4' fill='none' stroke-linecap='round'/></svg>`,
  drop: `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'><defs><linearGradient id='d' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#e6fbff'/><stop offset='.5' stop-color='#6fd3fa'/><stop offset='1' stop-color='#1a86d0'/></linearGradient></defs><path d='M20 3C26 13 32 19 32 26a12 12 0 0 1-24 0c0-7 6-13 12-23z' fill='url(#d)' stroke='#fff' stroke-width='2'/><ellipse cx='15' cy='25' rx='3' ry='5' fill='#fff' opacity='.8'/></svg>`,
};
(function init() {
  const el = document.getElementById('loading'); if (!el || el.classList.contains('ld')) return;
  const me = document.currentScript || document.querySelector('script[data-sport][src*="loading.js"]');
  const id = (me && me.dataset.sport) || (new URLSearchParams(location.search).get('bike') === '1' ? 'mtb' : null) || new URLSearchParams(location.search).get('sport') || 'halfpipe', t = T[id] || SNOW, card = `${ART}${t.card || 'card-halfpipe'}.webp?v=${t.cv || 3}`;
  el.classList.add('ld', `ld-${id}`);
  // once the game hides the screen (.gone), take it out of the page after its 0.5 s fade, so the floating card, the bar knob and the blurred backdrop stop repainting under the game (2026-12-18, C1/T2 BUG 225: #loadBar still repainting 2.4 s after PLAY, a 90-108 ms frame at GO); the fade itself runs on its own layer
  el.style.willChange = 'opacity'; let hid = 0;
  new MutationObserver(() => { clearTimeout(hid); if (el.classList.contains('gone')) hid = setTimeout(() => { if (el.classList.contains('gone')) { el.style.display = 'none'; el.style.willChange = ''; } }, 650); else if (el.style.display === 'none') el.style.display = ''; }).observe(el, { attributes: true, attributeFilter: ['class'] });
  const tt = document.getElementById('loadTitle'), NM = { slalom: 'SLALOM', halfpipe: 'HALFPIPE', skijump: 'SKI JUMP', sled: 'SLED RUN', biathlon: 'SNOWBALL BIATHLON', paddling: 'PADDLING', mtb: 'MOUNTAIN BIKE', canyon: 'CANYON FLIGHT', jetski: 'JETSKI', aqua: 'AQUA ISLANDS', bmx: 'BMX', climb: 'SUMMIT CLUB', darts: 'DARTS' };   // (the snow engine's own names, shown from the first moment)
  if (tt && NM[id]) tt.textContent = NM[id]; const tx = document.getElementById('loadTxt'); if (tx && id === 'paddling') tx.textContent = 'Filling the lake…'; if (tx && id === 'jetski') tx.textContent = 'Filling the sea…'; if (tx && id === 'aqua') tx.textContent = 'Filling the lagoon…'; if (tx && id === 'bmx') tx.textContent = 'Building the ramps…'; if (tx && id === 'climb') tx.textContent = 'Chalking up…'; if (tx && id === 'darts') tx.textContent = 'Setting up the boards…'; if (tx && id === 'canyon') tx.textContent = 'Carving the canyon…'; if (tx && id === 'mtb') tx.textContent = 'Raking the trail…';
  for (const [k, v] of Object.entries({ a: t.a, b: t.b, ink: t.ink, glow: t.glow, fill: t.fill, font: t.font })) el.style.setProperty(`--ld-${k}`, v);
  el.style.setProperty('--ld-knob', `url("data:image/svg+xml,${encodeURIComponent(KNOB[t.knob] || KNOB.flake)}")`);
  const bg = document.createElement('div'); bg.className = 'ld-bg'; bg.style.backgroundImage = `url(${card})`; el.prepend(bg);
  const box = el.firstElementChild && el.querySelector(':scope > div:not(.ld-bg)'); if (!box) return; box.classList.add('ld-box');
  const pic = document.createElement('div'); pic.className = 'ld-card'; pic.innerHTML = `<img src="${card}" alt="" decoding="async">`; box.prepend(pic);
  const go = () => { try { ambient(t.amb, el); } catch (e) { /* (no stream: the screen still shows) */ } };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go, { once: true }); else go();
})();
