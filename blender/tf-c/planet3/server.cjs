// node server.cjs <port> <pictures> <root 1> <root 2> ...   first file found wins; POST /shot?name= saves a picture
const http = require('http'), fs = require('fs'), path = require('path'), [, , port, SH, ...ROOTS] = process.argv;
const T = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.wasm': 'application/wasm' };
http.createServer((q, r) => { const u = new URL(q.url, 'http://x'), p = decodeURIComponent(u.pathname);
  if (q.method === 'POST' && p === '/shot') { const L = []; q.on('data', (d) => L.push(d)); q.on('end', () => { fs.writeFileSync(path.join(SH, path.basename(u.searchParams.get('name')) + '.jpg'), Buffer.concat(L)); r.end('ok'); }); return; }
  for (const d of ROOTS) { const f = path.join(d, p); if (fs.existsSync(f) && fs.statSync(f).isFile()) { r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); return fs.createReadStream(f).pipe(r); } }
  if (!/favicon/.test(p)) console.log('404', p); r.writeHead(404); r.end(); }).listen(+port, '127.0.0.1', () => console.log('on', port));
