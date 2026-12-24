// node serve5.cjs <port> <folder for the pictures> <folder> [<folder> …]     only on this computer (127.0.0.1): a file is taken from the first folder that has it; POST /shot?name=x saves a picture as x.jpg
const http = require('http'), fs = require('fs'), path = require('path'), [, , port, out, ...dirs] = process.argv, T = { '.html': 'text/html', '.js': 'text/javascript', '.cjs': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json', '.glb': 'model/gltf-binary', '.wasm': 'application/wasm' };
const find = (u) => dirs.map((d) => [path.resolve(d), path.resolve(path.join(d, u))]).filter(([d, f]) => f.startsWith(d + path.sep) && fs.existsSync(f) && fs.statSync(f).isFile()).map(([, f]) => f)[0];
http.createServer((q, r) => {
  const [u, s] = q.url.split('?');
  if (q.method === 'POST' && u === '/shot') { const n = (new URLSearchParams(s).get('name') || 'x').replace(/[^\w-]/g, ''), B = []; q.on('data', (b) => B.push(b)); q.on('end', () => { fs.writeFileSync(path.join(out, n + '.jpg'), Buffer.concat(B)); r.end('ok'); }); return; }
  const f = find(decodeURIComponent(u)); r.writeHead(f ? 200 : 404, { 'content-type': f ? T[path.extname(f)] || 'application/octet-stream' : 'text/plain', 'cache-control': 'no-store' }); f ? fs.createReadStream(f).pipe(r) : r.end();
}).listen(+port, '127.0.0.1', () => console.log('ready', port));
