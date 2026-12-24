// FUTURE KIT · PACKED MODELS (Coder 2, 24 Dec 2026). A web server packs code by itself, but not GLB files: kit.glb came with 557 KB instead of 164. So every models/X.glb has a twin X.glb.bin beside it: the same bytes, packed with gzip, and the page unpacks it.
//   import { ahead } from '/shared/future/packed.js?v=1';      once, anywhere in the page: from then on every GLTFLoader gets models/X.glb out of its twin. Nobody changes an address, and all loaders stay as they are
//   ahead(['/shared/future/models/kit.glb?v=1', …])            fetches quietly what comes next. What has come stays packed in the page (all models together: 2 MB), so a file that two parts of the game load comes only once over the net
//   node shared/future/pack.cjs                                makes the twins (after every change of a GLB); "pack.cjs check" says if one is old
// On a local test server the plain files come (a model somebody has just built is seen at once), unless the address says live=1 or packed=1
// A browser that cannot unpack (Safari before 16.4), or no twin on the server: the plain file, as before. A line that breaks: it tries again, three times
import { FileLoader } from '/penalty/lib/three.module.min.js';

const CAN = typeof DecompressionStream === 'function' && (!/^(localhost|127\.|\[::1\])/.test(location.hostname) || /[?&](live|packed)=1/.test(location.search)), OURS = /\/(?:shared\/future|tinyteam2)\/models\/[\w.-]+\.glb(?=\?|$)/, got = new Map(), whole = (u) => new URL(u, location.href).href, wait = (ms) => new Promise((r) => setTimeout(r, ms));
const bring = (u, quiet) => { let p = got.get(u); if (!p) { const get = async (n) => { let r; try { r = await fetch(u.replace(/\.glb(?=\?|$)/, '.glb.bin'), quiet && !n ? { priority: 'low' } : undefined); if (r.ok) return await r.arrayBuffer(); } catch (e) { if (n < 2) { await wait(700 * (n + 1)); return get(n + 1); } throw e; } throw new Error(`${r.status} ${u}`); }; got.set(u, p = get(0)); p.catch(() => got.delete(u)); } return p; };
const open = async (b) => { const h = new Uint8Array(b, 0, 2); return h[0] === 0x1f && h[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; };   // (a server that has unpacked it already: fine too)
export const ahead = (list) => { if (CAN) for (const u of list) if (OURS.test(whole(u))) bring(whole(u), true).catch(() => {}); };

const plain = FileLoader.prototype.load;
FileLoader.prototype.load = function (url, done, steps, fail) {
  const u = whole((this.path || '') + url); if (!CAN || this.responseType !== 'arraybuffer' || !OURS.test(u)) return plain.call(this, url, done, steps, fail);
  const M = this.manager; M.itemStart(u); bring(u).then(open).then((b) => { M.itemEnd(u); if (done) done(b); }, () => { M.itemEnd(u); plain.call(this, url, done, steps, fail); });
};
