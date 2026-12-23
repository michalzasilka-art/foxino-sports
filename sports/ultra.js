// ultra.js — the fifth Graphics choice, ULTRA (23 Dec 2026, Michal: "in settings i can select ULTRA and that will be these so remodel all the same just for ultra which will be 250k triangles
// instead of 100k max still dont do live reflections", "For Halfpipe only for now").
// Ultra is High with finer models: the choice is kept as fs-quality = high AND fs-ultra = 1 (quality-ui.js writes both), so perf.js and every other game see plain High and need no change.
// Only a game that has Ultra files loads this file.
//   ULTRA                       true: the player chose it. Tests: ?q=high&ultra=1 (on), ?ultra=0 (off); ?q=… without ultra=1 is always the plain level
//   u('hp3-houses')             the file's name: 'hp3-houses-u' on Ultra, else as it is
//   await load(get, url)        get(url) must return a promise and fail for a missing file. On Ultra it asks for <name>-u.glb first (if LIST has it) and takes the normal file if that one is missing or broken.
//                               The answer of an Ultra file has .ultra = true. Any other level: exactly get(url)
//   FILES                       { got: [], none: [] } what was found, for the tests (window.ULTRA_FILES)
//   early()                     starts the download of all Ultra files at once, side by side with the game's own start (hp3.js calls it in its first line); load() then takes them from there
//   LIST                        the Ultra files that exist, each with a number made from what is in it (so a changed file has a new address and nobody gets an old one), written by `node blender/hp3/ulist.cjs` (run it whenever a -u file comes or goes, and before a release). Only these are asked for, everywhere:
//                               nobody waits for thirty files that are not there, and the local test server, which looks on fugio.co for what it does not have, sends nothing there.
export const LIST = { 'arena-big-u.glb': '83626a', 'arena-big-u.json': 'd69404', 'arena-kit-u.glb': 'bbb30f', 'arena-kit-u.json': '02bdac', 'bear-hp3-u.glb': 'edd72c', 'cliff-1-u.glb': '003e1b', 'close-u.glb': '96e6c7', 'cornice-u.glb': '6a92a8', 'crags-u.glb': '1063cb', 'crevasse-u.glb': 'ab254a', 'foxino-hp3-u.glb': 'a96930', 'hare-hp3-u.glb': '121c86', 'helicopter-u.glb': 'e8cb25', 'hp3-church-u.glb': 'e2696f', 'hp3-forest-u.glb': 'fe36c8', 'hp3-houses-u.glb': '11b599', 'hp3-small-u.glb': 'a7bb47', 'hp3-street-u.glb': 'cea772', 'hp3-train-u.glb': '6b21c8', 'hp3-trunk-u.glb': 'bfc80b', 'hp3-village-u.json': '0d55f6', 'rob-hp3-u.glb': '2bb010', 'rv-ice-fall-u.glb': '2743c1', 'rv-river-1-u.glb': 'eeaafb', 'rv-river-2-u.glb': '9a9dbe', 'rv-tunnel-u.glb': 'c1f8eb', 'rv-walls-1-u.glb': 'eb10c4', 'rv-walls-2-u.glb': '70ec9c', 'rv-walls-3-u.glb': '9959b4', 'rv-walls-4-u.glb': '7cba16', 'slabs-u.glb': 'f95031', 'towers-u.glb': '639ede' };
const has = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
function read() { try { const q = new URLSearchParams(location.search), l = q.get('q'), x = q.get('ultra'); if (x === '0' || (l && l !== 'high')) return false; if (x === '1') return true; return !l && has('fs-ultra') === '1' && has('fs-quality') === 'high'; } catch (e) { return false; } }
export const ULTRA = read();
export const u = (name) => (ULTRA ? name + '-u' : name);
export const uFile = (url) => { const f = String(url).replace(/(\.\w+)(\?.*)?$/, '-u$1'), v = LIST[f.replace(/^.*\//, '')]; return v ? f + '?v=' + v : f + (String(url).match(/\?.*$/) || [''])[0]; };
const EARLY = new Map(), DIR = '/sports/snow/models/hp3/';
export function early() { if (!ULTRA || typeof document === 'undefined' || !/^http/.test(location.protocol || '')) return; for (const n of Object.keys(LIST)) if (/\.glb$/.test(n) && !EARLY.has(n)) { const p = fetch(DIR + n + '?v=' + LIST[n]).then((r) => { if (!r.ok) throw new Error(r.status + ' ' + n); return r.blob(); }); p.catch(() => {}); EARLY.set(n, p); } }
export const FILES = { got: [], none: [] };
export async function load(get, url) {
  if (ULTRA) { const f = uFile(url), n = f.replace(/^.*\/|\?.*$/g, ''); if (!LIST[n]) FILES.none.push(n); else try { let r = null; const e = EARLY.get(n); if (e) { EARLY.delete(n); const b = await e.catch(() => null); if (b) { const o = URL.createObjectURL(b); try { r = await get(o); } finally { URL.revokeObjectURL(o); } } } if (!r) r = await get(f); r.ultra = true; FILES.got.push(n); return r; } catch (e) { FILES.none.push(n); } }
  return get(url);
}
export const getJson = (url) => { const n = String(url).replace(/^.*\/|\?.*$/g, ''); return /-u\.json$/.test(n) && !LIST[n] ? Promise.reject(new Error('not in the list: ' + n)) : fetch(url).then((r) => { if (r.ok === false) throw new Error(r.status + ' ' + url); return r.json(); }); };
if (ULTRA && typeof window !== 'undefined') window.ULTRA_FILES = FILES;
