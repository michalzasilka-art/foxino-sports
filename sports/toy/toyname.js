// FOXINO SPORTS · toy kit: names of real children (23 Dec 2026, C3). The big font (Lilita One) has no č ď ě ň ř ť ů: a name with such a letter is written completely in Nunito 900, never half and half.
//   import { plain, nameFont, nameHTML, nameReady } from '../toy/toyname.js?v=1';
//   g.font = nameFont('Jiří', 48);                  // on a canvas; await nameReady() once before the first one (the fonts must be there)
//   el.innerHTML = nameHTML('Jiří');                // on the page: the name, safe, with its own font where it needs one
//   plain('Tom') → true                             // Lilita One can write it
const HAS = /^[\x20-\x7e\u00a1-\u00ff\u0131\u0152\u0153\u0160\u0161\u0178\u017d\u017e\u2013\u2014\u2018-\u201e\u2026]*$/;   // (Š š Ž ž and á é í ó ú ý are in it)
export const plain = (t) => HAS.test(String(t ?? ''));
export const nameFont = (t, px) => (plain(t) ? `400 ${px}px 'Lilita One', Nunito, sans-serif` : `900 ${Math.round(px * 0.94)}px Nunito, system-ui, sans-serif`);
export const nameHTML = (t) => { const s = String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); return plain(t) ? s : `<span style="font-family:Nunito,system-ui,sans-serif;font-weight:900">${s}</span>`; };
export const nameReady = () => (document.fonts ? Promise.all([document.fonts.load("400 40px 'Lilita One'"), document.fonts.load("400 40px 'Lilita One'", 'šž'), document.fonts.load('900 40px Nunito'), document.fonts.load('900 40px Nunito', 'čřě')]).catch(() => {}) : Promise.resolve());
