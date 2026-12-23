// node shoot.cjs <page, no / in front> <width>x<height> <steps.cjs>     opens a page of serve.cjs in Edge (no window), waits for window.READY and runs the steps: module.exports = async (page, shot) => { .. await shot('name.png') .. }
const path = require('path'), { chromium } = require(path.join(process.env.USERPROFILE, 'FugioBots', 'node_modules', 'playwright-core')), [, , url, size, steps, out = '.'] = process.argv, [width, height] = size.split('x').map(Number);
(async () => {
  const b = await chromium.launch({ channel: 'msedge', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }); let code = 0; const kill = setTimeout(() => { console.log('too slow, stopped'); b.close().finally(() => process.exit(2)); }, 240000);
  try {
    const p = await (await b.newContext({ viewport: { width, height } })).newPage(); p.on('console', (m) => { if (/error|warn/.test(m.type())) console.log(m.type(), m.text().slice(0, 300)); }); p.on('pageerror', (e) => console.log('PAGE ERROR', e.message)); p.on('response', (r) => { if (r.status() >= 400) console.log(r.status(), r.url().slice(0, 160)); });
    await p.route((u) => u.hostname !== '127.0.0.1', (r) => r.abort()); const ST = require(path.resolve(steps)); if (ST.before) await ST.before(p); await p.goto('http://127.0.0.1:5297/' + url); await p.waitForFunction('window.READY || (window.PS && PS.ready) || window.TN', null, { timeout: 120000 }); await ST(p, async (n) => { await p.screenshot({ path: path.join(out, n) }); console.log('saved', n); });
  } catch (e) { console.log('ERROR', e.message.slice(0, 600)); code = 1; } clearTimeout(kill); await b.close(); process.exit(code);
})();
