// node serve.cjs <port>      the real climbing game of this folder for a browser, with the new wall in it (?wall=0: without, ?wall=1234: these worlds). climb.js is not changed on disk:
// the one line that puts the wall in comes in here, in memory (it is the line for Coder 4 in WALL.md)
const http = require('http'), fs = require('fs'), path = require('path'), ROOT = path.join(__dirname, '..', '..'), SITE = path.join(ROOT, "..", "..", "site"), PORT = +process.argv[2] || 5396;
const T = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.wasm': 'application/wasm', '.woff2': 'font/woff2' };
// (in the game for good: addWall in the build step, W.tick in update, and the feet's depth grid IZ filled from W.depth)
const PUT = "window.putWall = async (worlds) => { const C = window.CL, m = await import('./climbwall.js?v=' + Date.now()); window.WALL_V = Date.now(); worlds = worlds || (Q.get('wall') || '1').split('').map(Number); if (C.W) C.W.remove(); const W = C.W = await m.addWalls(C.E, C.S, { low: C.LOW, THREE: C.THREE, worlds }); C._spot.clear(); if (C.IZ.z) for (let y = 0; y < C.IZ.h; y++) for (let x = 0; x < C.IZ.w; x++) { const h = C.IZ.y0 + y * C.IZ.d, d = W.depth(-(C.IZ.x0 + x * C.IZ.d), h); if (d != null) C.IZ.z[y * C.IZ.w + x] = Math.max(-0.4, d); } if (!C.on) { C.on = 1; await import('/blender/climb5-wall/dev.js?v=' + Date.now()); const f = () => { C.W.tick(); requestAnimationFrame(f); }; f(); } return W; };";
http.createServer((q, r) => { let u = decodeURIComponent(q.url.split('?')[0]); if (u.endsWith('/')) u += 'index.html'; if (u.includes('..')) { r.writeHead(400); return r.end(); }
  const f = [ROOT, SITE].map((d) => path.join(d, u)).find((x) => fs.existsSync(x) && fs.statSync(x).isFile()); if (!f) { r.writeHead(404); return r.end(); }
  let b = fs.readFileSync(f); if (/sports\/snow\/climb\.js$/.test(u)) { let s = b.toString('utf8');
    s = s.replace('if (SUMMIT) { buildSummitWorld(E); buildSummit(E); return; }', "if (SUMMIT) { buildSummitWorld(E); buildSummit(E); window.CL = { S, E, ROW, LANES, THREE, stopRow, IZ, _spot, Q, LOW }; if (Q.get('wall') !== '0') window.putWall(); return; }")
      
      .replace('if (isLedge(r)) continue;', 'if (isLedge(r) || window.CL && CL.W && CL.W.bare(C, r)) continue;')
      .replace('function wz(u, h) {', 'function wz(u, h) { if (window.CL && CL.W) { const d = CL.W.depth(u, h); if (d != null) return d; }')
      .replace('SUMMIT ? SC_INK[C.lane | 0]', 'SUMMIT ? (window.CL && CL.W && CL.W.hold && CL.W.hold(C.lane | 0, r)) || SC_INK[C.lane | 0]')
      .replace('const _spot = new Map();', 'const _spot = new Map(); ' + PUT) + '\n'; b = Buffer.from(s); }
  r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' }); r.end(b); }).listen(PORT, '127.0.0.1', () => console.log('serving on', PORT));
