// my own picture server: node serve.cjs <port> <folder of the fresh build> <folder for pictures>
// / = this worktree, what is missing comes from the live copy (Main Session/site); /out = the fresh build; /kith = Blender H's crowd. The REAL game runs with two small patches
// made on the way out (no file is changed): the engine's frame() can be called by hand (window.__frame), and aqua.js calls addAqua3 after its scenery (?aqua3=0: without)
const http = require('http'), fs = require('fs'), path = require('path'), [, , PORT, OUT, SHOTS] = process.argv;
const ROOT = path.resolve(__dirname, '../../..'), SITE = path.resolve(ROOT, '../../site'), H = path.resolve(ROOT, '../kith');
const TYPE = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.glb': 'model/gltf-binary', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.wasm': 'application/wasm', '.woff2': 'font/woff2' };
const once = (t, a, b) => { if (t.split(a).length !== 2) throw new Error('patch: ' + a.slice(0, 60)); return t.replace(a, () => b); };
const PATCH = {
  '/sports/snow/engine.js': (t) => once(once(t, '  requestAnimationFrame(frame);\n', '  if (!window.__hold) requestAnimationFrame(frame);\n'), 'function frame(now) {', 'window.__frame = (n) => frame(n); window.__post = () => POSTFX; function frame(now) {').replace('if (!pace(now,', 'if (!window.__hold && !pace(now,'),
  '/sports/snow/aqua.js': (t) => once(once(t, '    this.camera(E, rdt);\n', '    this.camera(E, rdt); if (S.a3) S.a3.update(dt, t);\n'), '    this.scenery(E, mapM, archM);\n', "    this.scenery(E, mapM, archM); if (QS.get('aqua3') !== '0') { try { S.a3 = await (await import('./aqua3.js')).addAqua3(E, S, { toyMaterial, low: QL.level === 'low', route, angleAt, LIFT, LAND, MID, RUN, C, STRIPE, uOf, kit: QS.get('kit') || undefined }); } catch (e) { console.error('aqua3', e); } }\n").replace(/aqua-map2\.glb/g, 'aqua-map3.glb'),
};
const s = http.createServer((q, r) => {
  const u = new URL(q.url, 'http://x'), p = decodeURIComponent(u.pathname);
  if (q.method === 'POST' && p === '/shot') { const L = []; q.on('data', (d) => L.push(d)); q.on('end', () => { const f = path.join(SHOTS, path.basename(u.searchParams.get('name') || 'shot') + '.jpg'); fs.writeFileSync(f, Buffer.concat(L)); r.end(f); }); return; }
  if (p === '/__who') return r.end('aq3b view');
  const T = p.startsWith('/out/') ? [path.join(OUT, p.slice(5))] : p.startsWith('/sports/toy/crowd/') ? [path.join(ROOT, p), path.join(H, p)] : [path.join(ROOT, p), path.join(SITE, p), path.join(ROOT, p, 'index.html'), path.join(SITE, p, 'index.html')];
  const f = T.find((x) => fs.existsSync(x) && fs.statSync(x).isFile()); if (!f) { r.statusCode = 404; return r.end('not here'); }
  r.setHeader('Content-Type', TYPE[path.extname(f)] || 'application/octet-stream'); r.setHeader('Cache-Control', 'no-store');
  if (PATCH[p]) { try { return r.end(PATCH[p](fs.readFileSync(f, 'utf8').replace(/\r\n/g, '\n'))); } catch (e) { console.log(e.message); r.statusCode = 500; return r.end(String(e)); } }
  fs.createReadStream(f).pipe(r);
});
s.on('error', (e) => { console.log('PORT', PORT, e.code); process.exit(1); });
s.listen(+PORT, '127.0.0.1', () => console.log('on http://localhost:' + PORT + '/sports/snow/?sport=aqua'));
