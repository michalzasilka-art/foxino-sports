// TINY TEAM 2 · what the Bips cost in the running SPACE DINER (Coder 5; tests, ?split=1&level=l1&fast=1&hold=1):   const C = await import('/tinyteam2/tests/bipcost.js'); C.start(TT); … C.Q, C.sum()
// A bot plays both; every third of a second the picture is drawn with and without them. near = pictures in which one of them is right before a lens
import { makeBot } from './bot-p1.js';
export const Q = { ms: [], all: [], bare: [], calls: [], bareCalls: [], min: 9, near: [], cost: [], draws: [], n: 0, done: 0, shots: 0 };
export const pic = document.createElement('canvas'); pic.width = 1920; pic.height = 1140;
export function start(T, { every = 20, secs = 240, close = 2.8, shots = 9, wrong = 0.15, gap = 60 } = {}) {
  const bot = makeBot({ a: T, b: T }, { wrong, bips: 1 }), tk = T.tick, cp = new T.THREE.Vector3(), g = pic.getContext('2d'), gl = T.E.renderer.domElement; let ls = -999, last = performance.now(); Q.bot = bot;
  T.tick = (d = 1 / 60) => {
    tk(d); Q.n++; const B = T.G.data && (T.G.data.bips || T.G.bips); if (!B) return; Q.ms.push(B.ms); let m = 9, who = ''; for (const v of T.view()) { v.cam.getWorldPosition(cp); for (const b of B.list) if (!b.hidden) { const e = Math.hypot(cp.x - b.x, cp.y - b.y - 0.25 * b.size, cp.z - b.z); if (e < m) { m = e; who = `${b.root ? 'figure' : b.pin ? 'pin' : 'free'} ${b.size.toFixed(1)}`; } } } if (m < Q.min) Q.min = m;
    const c = m < close && Q.shots < shots && Q.n - ls > gap; if (Q.n % every && !c) return; T.E.draw(); Q.all.push(T.E.tris); Q.calls.push(T.E.calls); if (c) { const x = (Q.shots % 3) * 640, y = Math.floor(Q.shots / 3) * 380; g.drawImage(gl, 0, 0, gl.width, gl.height, x, y, 640, 380); g.font = '16px sans-serif'; g.fillStyle = '#fff'; g.fillText(`${T.G.T.toFixed(1)} s, ${m.toFixed(2)} m, ${who}`, x + 8, y + 20); Q.near.push([+T.G.T.toFixed(1), +m.toFixed(2), who]); Q.shots++; ls = Q.n; }
    if (Q.n % every === 0) { const a = T.E.tris, e = T.E.calls; B.root.visible = false; T.E.draw(); Q.cost.push(a - T.E.tris); Q.draws.push(e - T.E.calls); Q.bare.push(T.E.tris); Q.bareCalls.push(T.E.calls); B.root.visible = true; }
  };
  const step = async (s) => { for (let i = 0; i < Math.round(s * 60); i++) T.tick(1 / 60); if (performance.now() - last > 200) { last = performance.now(); await new Promise((r) => setTimeout(r, 0)); } if (T.S.phase !== 'play') throw new Error('end ' + T.S.phase); };
  bot.run(secs, step).then(() => { Q.done = 'time'; }, (e) => { Q.done = String(e.message || e); });
}
const q = (a, p) => { a = [...a].sort((x, y) => x - y); return a.length ? a[Math.min(a.length - 1, Math.floor(a.length * p))] : null; }, r = (x) => Math.round(x * 100) / 100;
// the meshes of the Bips that throw a shadow: only the coarse shape and the small things (crate, ball, cloth) should be here
export const casters = (T) => { const B = T.G.data.bips || T.G.bips; return B.root.children.filter((m) => m.castShadow).map((m) => `${m.isInstancedMesh ? 'thing' : 'set'} ${(m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count) / 3}`); };
export const sum = () => ({ done: Q.done, secs: r(Q.n / 60), ms: [q(Q.ms, 0.5), q(Q.ms, 0.99)].map(r), cost: [q(Q.cost, 0.5), q(Q.cost, 1)], draws: [q(Q.draws, 0.5), q(Q.draws, 1)], tris: [q(Q.all, 0.5), q(Q.all, 1)], bare: [q(Q.bare, 0.5), q(Q.bare, 1)], calls: [q(Q.calls, 0.5), q(Q.calls, 1)], bareCalls: [q(Q.bareCalls, 0.5), q(Q.bareCalls, 1)], min: r(Q.min), near: Q.near });
