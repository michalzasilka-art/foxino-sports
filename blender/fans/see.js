// for the browser pane: import('/blender/fans/see.js') on a game's page. SHOT(name) keeps the game's picture, CROP(name, x, y, w, h, k) a part of it, tennis(state) plays a seeded match to the same moment every time
const gl = () => document.querySelector('#gl') || document.querySelector('canvas'), post = (c, n) => new Promise((r) => c.toBlob(async (b) => r(await (await fetch('/__shot?name=' + n, { method: 'POST', body: b })).text())));
window.DRAW = () => window.TN && TN.E.draw();          // (the picture is gone after every pause: drawn again right before it is kept)
window.SHOT = (n) => { DRAW(); return post(gl(), n); };
window.CROP = (n, x, y, w, h, k = 3) => { DRAW(); const c = document.createElement('canvas'); c.width = w * k; c.height = h * k; const g = c.getContext('2d'); g.imageSmoothingEnabled = false; g.drawImage(gl(), x, y, w, h, 0, 0, w * k, h * k); return post(c, n); };
window.loaded = async (ok, sec = 38) => { const t = Date.now(); while (!ok() && Date.now() - t < sec * 1000) await new Promise((r) => setTimeout(r, 200)); return (Date.now() - t) / 1000; };
window.tennis = async () => {
  await loaded(() => window.TN && document.querySelector('#loading.gone')); if (!window.until) await new Promise((r) => { const s = document.createElement('script'); s.src = '/sports/tennis/strip-test.js?x=1'; s.onload = s.onerror = r; document.head.append(s); });
  let a = 7; window.RN = Math.random = () => { a = (a * 16807) % 2147483647; return a / 2147483647; }; await go(); await until(() => TN.FA.open, 14); await play(0.9); TN.E.draw(); };
window.tennis2 = async () => { await q(true, 0.3); await until(() => TN.FA.open, 25); await play(0.7); TN.E.draw(); };
// another lens for one picture: from here to there, with this opening
window.LENS = (px, py, pz, tx, ty, tz, fov) => { const c = TN.E.camera; c.position.set(px, py, pz); c.fov = fov; c.updateProjectionMatrix(); c.lookAt(tx, ty, tz); c.updateMatrixWorld(true); for (const k of TN.CT.crowd) k.update(0, c); };
