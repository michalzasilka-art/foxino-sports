// node shoot.cjs <folder with <rider>-ride.glb> <out folder> <toykit folder> <name=query> ...   pictures of view.html through Edge (take the heavy token first)
const { chromium } = require('C:/Users/micha/FugioBots/node_modules/playwright-core'), http = require('http'), fs = require('fs'), path = require('path');
const [, , KIT, OUT, TOY, ...S] = process.argv, ROOT = path.resolve(__dirname, '../../..'), T = { '.html': 'text/html', '.js': 'text/javascript', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u.startsWith('/k/') ? path.join(KIT, u.slice(3)) : u.startsWith('/sports/toy/') ? path.join(TOY, u.slice(12)) : path.join(ROOT, u); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); r.end(e ? '' : b); }); });
srv.listen(0, '127.0.0.1', async () => {
  const base = `http://127.0.0.1:${srv.address().port}`, b = await chromium.launch({ executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
  try { for (const s of S) { const i = s.indexOf('='), errs = [], p = await b.newPage({ viewport: { width: 1720, height: 1880 } }); p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (c) => { if (c.type() === 'error') errs.push(c.text().slice(0, 500)); });
    await p.goto(`${base}/blender/toy-bikes/preview/view.html?${s.slice(i + 1)}`); await p.waitForFunction('window.READY', null, { timeout: 60000 }).catch(() => errs.push('not ready')); const R = await p.evaluate('window.READY'); await p.screenshot({ path: path.join(OUT, s.slice(0, i) + '.png'), clip: R ? { x: 0, y: 0, width: R.w, height: R.h } : undefined }); console.log('SHOT', s, JSON.stringify(R), errs.join(' | ')); await p.close(); } }
  catch (e) { console.log('ERR', e.message); } await b.close(); srv.close();
});
