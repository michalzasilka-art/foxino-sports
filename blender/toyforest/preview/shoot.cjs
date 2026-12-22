// node shoot.cjs <folder of the kit> <folder of toykit.js> <out> <name=query[@WxH[xDPR]]> ...   pictures of sets.html through Edge (take the heavy token first)
const { chromium } = require('C:/Users/micha/FugioBots/node_modules/playwright-core'), http = require('http'), fs = require('fs'), path = require('path');
const [, , KIT, TOY, OUT, ...SH] = process.argv, ROOT = path.resolve(__dirname, '../../..'); fs.mkdirSync(OUT, { recursive: true });
const T = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u.startsWith('/k/') ? path.join(KIT, u.slice(3)) : u.startsWith('/sports/toy/') ? path.join(TOY, u.slice(12)) : path.join(ROOT, u);
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); r.end(d); }); });
srv.listen(0, '127.0.0.1', async () => {
  const base = `http://127.0.0.1:${srv.address().port}`, b = await chromium.launch({ executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
  try { for (const s of SH) { const i = s.indexOf('='), name = s.slice(0, i), [q, size = '390x844x1.5'] = s.slice(i + 1).split('@'), [w, h, d = 1] = size.split('x').map(Number);
    const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: d }), p = await ctx.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message || String(e))); p.on('console', (c) => { if (c.type() === 'error') errs.push(c.text().slice(0, 500)); });
    await p.goto(`${base}/blender/toyforest/preview/sets.html?${q}`); await p.waitForFunction('window.READY', null, { timeout: 40000 }).catch(() => errs.push('not ready')); const R = await p.evaluate('window.READY');
    await p.screenshot({ path: path.join(OUT, name + '.png') }); console.log('SHOT', name, JSON.stringify(R), errs.filter((e) => !/favicon|404/.test(e)).slice(0, 3).join(' | ')); await ctx.close(); } }
  catch (e) { console.log('ERR', e.message); } await b.close(); srv.close();
});
