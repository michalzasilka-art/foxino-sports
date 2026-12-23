// ultra.js — the fifth Graphics choice, ULTRA (23 Dec 2026, Michal: "in settings i can select ULTRA and that will be these so remodel all the same just for ultra which will be 250k triangles
// instead of 100k max still dont do live reflections", "For Halfpipe only for now").
// Ultra is High with finer models: the choice is kept as fs-quality = high AND fs-ultra = 1 (quality-ui.js writes both), so perf.js and every other game see plain High and need no change.
// Only a game that has Ultra files loads this file.
//   ULTRA                       true: the player chose it. Tests: ?q=high&ultra=1 (on), ?ultra=0 (off); ?q=… without ultra=1 is always the plain level
//   u('hp3-houses')             the file's name: 'hp3-houses-u' on Ultra, else as it is
//   await load(get, url)        get(url) must return a promise and fail for a missing file. On Ultra it asks for <name>-u.glb first (if LIST has it) and takes the normal file if that one is missing or broken.
//                               The answer of an Ultra file has .ultra = true. Any other level: exactly get(url)
//   FILES                       { got: [], none: [] } what was found, for the tests (window.ULTRA_FILES)
//   LIST                        the Ultra files that exist, written by `node blender/hp3/ulist.cjs` (run it whenever a -u file comes or goes, and before a release). Only these are asked for, everywhere:
//                               nobody waits for thirty files that are not there, and the local test server, which looks on fugio.co for what it does not have, sends nothing there.
export const LIST = ['hp3-church-u.glb', 'hp3-forest-u.glb', 'hp3-houses-u.glb', 'hp3-small-u.glb', 'hp3-street-u.glb', 'hp3-train-u.glb', 'hp3-trunk-u.glb', 'hp3-village-u.json'];
const has = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
function read() { try { const q = new URLSearchParams(location.search), l = q.get('q'), x = q.get('ultra'); if (x === '0' || (l && l !== 'high')) return false; if (x === '1') return true; return !l && has('fs-ultra') === '1' && has('fs-quality') === 'high'; } catch (e) { return false; } }
export const ULTRA = read();
export const u = (name) => (ULTRA ? name + '-u' : name);
export const uFile = (url) => String(url).replace(/(\.\w+)(\?.*)?$/, '-u$1$2');
export const FILES = { got: [], none: [] };
export async function load(get, url) {
  if (ULTRA) { const f = uFile(url), n = f.replace(/^.*\/|\?.*$/g, ''); if (!LIST.includes(n)) FILES.none.push(n); else try { const r = await get(f); r.ultra = true; FILES.got.push(n); return r; } catch (e) { FILES.none.push(n); } }
  return get(url);
}
export const getJson = (url) => fetch(url).then((r) => { if (r.ok === false) throw new Error(r.status + ' ' + url); return r.json(); });
if (ULTRA && typeof window !== 'undefined') window.ULTRA_FILES = FILES;
