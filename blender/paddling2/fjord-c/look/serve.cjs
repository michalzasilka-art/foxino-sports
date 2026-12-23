// The branch's own files for a look in the built-in browser pane: paddling.js is answered with the new game (paddling2.js); POST /save/<name> writes a picture into <pictures>.
//   node serve.cjs <port> <pictures>      then /sports/snow/?sport=paddling&bot=2&packs=a0-pronouns&q=high   (files the branch doesn't have come from Main Session/site)
const http = require('http'), fs = require('fs'), path = require('path'), root = path.resolve(__dirname, '../../../..'), site = path.resolve(root, '../../site'), [, , port, out] = process.argv;
const T = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.wasm': 'application/wasm' };
http.createServer((q, r) => {
  let p = decodeURIComponent(q.url.split('?')[0]); if (q.method === 'POST' && /^\/save\/[\w-]+\.(png|jpg)$/.test(p)) { const b = []; q.on('data', (c) => b.push(c)); q.on('end', () => { fs.writeFileSync(path.join(out, path.basename(p)), Buffer.concat(b)); r.end('ok'); }); return; }
  if (p.endsWith('/')) p += 'index.html'; if (p === '/sports/snow/paddling.js') p = '/sports/snow/paddling2.js';
  for (const d of [root, site]) { const f = path.join(d, p); if (f.startsWith(d) && fs.existsSync(f) && fs.statSync(f).isFile()) { r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); return fs.createReadStream(f).pipe(r); } }
  r.writeHead(404); r.end();
}).listen(+port, '127.0.0.1', () => console.log('serving', root, 'on', port));
