// quality-ui.js — the "Graphics" choice of Foxino Sports: Auto / Low / Medium / High.
// (2026-12-04, Michal through the Prompt Queue: "a simple quality option in each game's settings: Auto (default), Low, Medium, High, clearly
// labelled and kid/teacher-friendly. Changing it applies right away or on the next race.")
// One choice for every game on this device (localStorage, the same key on the student pages and the teacher's whiteboard page). No 3D code in
// here, so a lobby page can use it without loading three.js; /sports/perf.js reads the choice and turns it into settings.
//   getChoice()            'auto' | 'low' | 'medium' | 'high'   (?q=low … forces one for a test)
//   mountQuality(parent)   puts the small "Graphics: Auto" button into a start screen; a tap opens the four choices. A new choice is saved
//                          and the page loads again, so textures, shadows and resolution all change together (reload: false = only save,
//                          for a lobby whose game frame is not open yet)
//                          { ultra: true } = a fifth choice, ULTRA (23 Dec 2026, only games with Ultra files: /sports/ultra.js). It is kept as High + fs-ultra = 1, so every other game sees High
export const QKEY = 'fs-quality';
const OK = /^(auto|low|medium|high)$/;
export function getChoice() { try { const q = new URLSearchParams(location.search).get('q'); if (OK.test(q || '')) return q; const v = localStorage.getItem(QKEY); return OK.test(v || '') ? v : 'auto'; } catch (e) { return 'auto'; } }
export function setChoice(v) { try { localStorage.setItem(QKEY, v === 'ultra' ? 'high' : v); if (v === 'ultra') localStorage.setItem(UKEY, '1'); else localStorage.removeItem(UKEY); } catch (e) { /* private mode: only this page */ } }
export const UKEY = 'fs-ultra';
// ULTRA in every menu (23 Dec 2026, Michal: "at the menu u can select ultra if supported otherwise high"): the lobby and every game offer it; a game that has no Ultra files plays High
// (the button then says so), and a device that is too weak for 250,000 triangles is not offered it at all, High stays its best. The check runs when the menu is opened for the first time.
let strong = null;
export function ultraOK() {
  if (strong !== null) return strong; strong = false;
  try {
    const n = navigator, ua = n.userAgent || ''; if (new URLSearchParams(location.search).get('ultra') === '1') return (strong = true);
    if (/Android|iPhone|iPad|iPod|CrOS/.test(ua) || (/Macintosh/.test(ua) && n.maxTouchPoints > 1) || (n.hardwareConcurrency || 8) < 4 || (n.deviceMemory && n.deviceMemory < 8)) return strong;   // (phones, tablets, Chromebooks, small computers)
    const gl = document.createElement('canvas').getContext('webgl2'); if (!gl) return strong; const e = gl.getExtension('WEBGL_debug_renderer_info'), g = String((e && gl.getParameter(e.UNMASKED_RENDERER_WEBGL)) || gl.getParameter(gl.RENDERER) || '').toLowerCase(), big = gl.getParameter(gl.MAX_TEXTURE_SIZE) >= 8192, l = gl.getExtension('WEBGL_lose_context'); if (l) l.loseContext();
    strong = big && !/swiftshader|llvmpipe|software|basic render/.test(g) && !(/intel/.test(g) && !/\barc\b|iris.{0,5} xe/.test(g));
  } catch (e) { /* not known: High */ }
  return strong;
}
const isUltra = () => { try { const q = new URLSearchParams(location.search), x = q.get('ultra'); if (getChoice() !== 'high' || x === '0') return false; return x === '1' || (!q.get('q') && localStorage.getItem(UKEY) === '1'); } catch (e) { return false; } };   // (the same answer as ULTRA in ultra.js)
const NAMES = { auto: 'Auto', low: 'Low', medium: 'Medium', high: 'High', ultra: 'ULTRA' };
const HINTS = { auto: 'Picks the best for this device', low: 'Smoothest · for older tablets and phones', medium: 'Balanced', high: 'Prettiest · for strong devices', ultra: 'The most detail · for strong computers' };
const CSS = `.fsq{position:absolute;left:max(10px,env(safe-area-inset-left));bottom:max(10px,env(safe-area-inset-bottom));z-index:6;font:800 13px/1.1 Nunito,system-ui,sans-serif;color:#2a1466}
.fsq>button{all:unset;cursor:pointer;display:flex;align-items:center;gap:6px;padding:8px 12px;border-radius:999px;background:rgba(255,255,255,.92);box-shadow:0 2px 0 rgba(0,0,0,.18);min-height:20px}
.fsq>button b{font-weight:900}.fsq>button i{font-style:normal;opacity:.6}
.fsq menu{position:absolute;left:0;bottom:calc(100% + 8px);margin:0;padding:6px;list-style:none;width:232px;border-radius:16px;background:#fff;box-shadow:0 8px 24px rgba(20,10,60,.3);display:none}
.fsq.open menu{display:block}
.fsq menu button{all:unset;cursor:pointer;display:block;width:100%;box-sizing:border-box;padding:9px 12px;border-radius:11px}
.fsq menu button:hover,.fsq menu button:focus-visible{background:#f0ebff}
.fsq menu button[aria-checked=true]{background:#e6dcff}
.fsq menu b{display:block;font-size:15px;font-weight:900}.fsq menu small{display:block;margin-top:2px;font-size:12px;font-weight:700;opacity:.7}
.fsq.top{bottom:auto;top:max(12px,env(safe-area-inset-top));left:50%;transform:translateX(-50%)}.fsq.top menu{bottom:auto;top:calc(100% + 8px);left:50%;transform:translateX(-50%)}
.fsq>button{white-space:nowrap}
body:has(#partyCode:not([hidden])) > .fsq.top{top:calc(max(12px,env(safe-area-inset-top)) + 52px)}`;   /* (2026-12-17 BUG 108: in the lobby the pill covered the friend code; it steps down while the code shows) */   /* (.top: between the LEAVE and sound buttons of a start screen, where nothing else stands) */
export function mountQuality(parent, { reload = true, top = false, picked = '', ultra = false } = {}) {
  if (!parent || parent.querySelector('.fsq')) return null;
  if (!document.getElementById('fsq-css')) { const st = document.createElement('style'); st.id = 'fsq-css'; st.textContent = CSS; document.head.appendChild(st); }
  const box = document.createElement('div'); box.className = 'fsq' + (top ? ' top' : ''); const now = () => (isUltra() ? 'ultra' : getChoice()), cur = now(), plays = (v) => (v === 'ultra' && ultra === false ? ' (High here)' : '');
  const btn = document.createElement('button'); btn.type = 'button'; btn.setAttribute('aria-haspopup', 'true'); btn.setAttribute('aria-expanded', 'false');
  const label = (v) => { btn.innerHTML = ''; const a = document.createElement('i'); a.textContent = 'Graphics'; const b = document.createElement('b'); b.textContent = NAMES[v] + (v === 'auto' && picked ? ` (${NAMES[picked]})` : plays(v)); btn.append(a, b); };
  label(cur);
  const menu = document.createElement('menu'); menu.setAttribute('role', 'menu');
  for (const v of ['auto', 'low', 'medium', 'high', 'ultra']) { const li = document.createElement('li'), o = document.createElement('button'); o.type = 'button'; o.setAttribute('role', 'menuitemradio'); o.setAttribute('aria-checked', String(v === cur));
    const b = document.createElement('b'); b.textContent = NAMES[v]; const s = document.createElement('small'); s.textContent = v === 'ultra' && ultra === false ? 'The most detail · this game plays High' : v === 'ultra' && ultra === 'menu' ? 'The most detail · games without it play High' : HINTS[v]; o.append(b, s); if (v === 'ultra' && cur !== 'ultra') { li.hidden = true; box.ultraLi = li; }
    o.onclick = (e) => { e.stopPropagation(); box.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); if (v === now()) return; setChoice(v); label(v); for (const x of menu.querySelectorAll('button')) x.setAttribute('aria-checked', String(x === o));
      if (reload) { btn.lastChild.textContent = NAMES[v] + ' …'; const u = new URL(location.href); u.searchParams.delete('q'); u.searchParams.delete('ultra'); setTimeout(() => location.replace(u.href), 120); } };
    li.appendChild(o); menu.appendChild(li); }
  btn.onclick = (e) => { e.stopPropagation(); const on = !box.classList.contains('open'); if (on && box.ultraLi) { box.ultraLi.hidden = !ultraOK(); box.ultraLi = null; } box.classList.toggle('open', on); btn.setAttribute('aria-expanded', String(on)); };
  document.addEventListener('click', () => { box.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); });
  box.append(btn, menu); parent.appendChild(box); return box;
}
