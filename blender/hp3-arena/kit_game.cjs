// node kit_game.cjs [port] [the game's worktree]     Coder 4's game exactly as it is, with my arena in it: nothing of his is changed, the few lines are put in while serving.
// (the same lines are the hand-over: ARENA-KIT.md in the notes)
const http = require('http'), fs = require('fs'), path = require('path'), MY = path.resolve(__dirname, '../..'), PORT = +(process.argv[2] || 5288), HIS = process.argv[3] || path.resolve(MY, '../hp3'), SITE = path.resolve(MY, '../../site');
const TY = { js: 'text/javascript', html: 'text/html; charset=utf-8', css: 'text/css', json: 'application/json', glb: 'model/gltf-binary', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', svg: 'image/svg+xml', wasm: 'application/wasm', mp3: 'audio/mpeg', woff2: 'font/woff2' };
const { PATCH } = require('./kit_patch.cjs');
http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = u.endsWith('/') ? u + 'index.html' : u, mine = path.join(MY, f), own = /hp3arena\.js$|hp3\/arena-/.test(f); let p = own ? mine : path.join(HIS, f);
  if (!p.startsWith(own ? MY : path.resolve(HIS))) { r.writeHead(403); return r.end(); } if (!fs.existsSync(p) && fs.existsSync(p + '.html')) p += '.html';
  if (!fs.existsSync(p)) p = path.join(SITE, f);   // (shared libraries that his worktree does not hold)
  if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); }
  let b = fs.readFileSync(p); if (PATCH[f]) { let s = b.toString('utf8'); for (const [a, c] of PATCH[f]) { const n = typeof a === 'string' ? s.split(a).length - 1 : (s.match(new RegExp(a.source, 'g')) || []).length; if (s.includes(c)) continue; if (!n) console.log('PATCH does not fit any more:', f, String(a).slice(0, 80)); s = s.replace(a, () => c); } b = Buffer.from(s); }
  r.writeHead(200, { 'content-type': TY[p.split('.').pop()] || 'application/octet-stream', 'cache-control': 'no-store' }); r.end(b);
}).listen(PORT, '127.0.0.1', () => console.log('http://localhost:' + PORT, 'the game of', HIS));
