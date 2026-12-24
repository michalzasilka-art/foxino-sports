// (in the real game, ?split=1&level=l8&fast=1&hold=1, server with the live game) puts the clockwork of clockside.glb into planet 8 and takes the pictures of both lenses:
// const G = await import('/blender/tf-d/look/sidegame.js?' + Date.now()); await G.go(3); await G.sides(G.PLACES); await G.grab('g.jpg')
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { makeKit } from '/shared/future/kit.js?v=1';
const T = window.TT, PI = Math.PI, RED = 0xe0342a, BLUE = 0x2f62e0, GRE = 0x2fae62, HON = 0xf2b632, OUT = 1.62, N = { 'cog-s': 8, 'cog-m': 12, 'cog-l': 17 }, M = 0.416; let bot = null;
export const bite = (n1, t1, n2, phi) => phi + PI / 2 - (0.5 - (phi - PI / 2 - t1) * n1 / (2 * PI)) * 2 * PI / n2;
export async function go(k, max = 200) { if (!bot) bot = (await import('/tinyteam2/tests/bot-p8.js')).makeBot({ a: T, b: T }, { wrong: 0, bips: 0, duel: 0 }); let t = 0; while (T.G.data.k < k && t < max) { bot.step(0.5); t += 0.5; if (t % 5 === 0) await new Promise((r) => setTimeout(r, 0)); } return [T.G.data.k, t, T.S.phase]; }
export const step = (s) => { for (let t = 0; t < s; t += 0.5) bot.step(0.5); };
export async function grab(name) { T.step(0.02); const c = T.E.renderer.domElement, o = document.createElement('canvas'); o.width = c.width; o.height = c.height; o.getContext('2d').drawImage(c, 0, 0); if (name) { const b = await new Promise((r) => o.toBlob(r, 'image/jpeg', 0.9)); await fetch('/__save/' + name, { method: 'POST', body: b }); } return name ? [c.width, c.height, T.E.tris, T.E.calls] : o; }
// [piece, x, y, z, tint, turn]; wheels: 'tower' brings cog-l below and cog-s above, cog = true: cog-m bites beside it (towards the outside)
export const PLACES = [];
let R = null, J = null, F = null;
export async function sides(L, { far = true, t = 1.3, low = false } = {}) { if (R) R.removeFromParent(); R = new THREE.Group(); F = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/tinyteam2/models/clockside.glb?' + Date.now()); J = await (await fetch('/tinyteam2/models/clockside.json?' + Date.now())).json(); const K = makeKit(F.scene, { low, accent: GRE }); let n = 0;
  const th = (name, x, y, z, c, yaw = 0, to = R) => { const g = K.thing(name, { colour: c }); g.position.set(x, y, z); g.rotation.y = yaw; g.children[0].visible = !far; g.children[1].visible = far; n += J[name + (far ? '-far' : '')].tris; to.add(g); return g; }, spin = (g, a) => { for (const q of g.children) q.rotation.z = a; }, both = (g, name, f) => g.traverse((q) => { if (q.name.replace('-far', '') === name) f(q); });
  for (const [name, x, y, z, c = GRE, yaw = 0] of L) { const s = Math.sign(x);
    if (name === 'tower') { const h = new THREE.Group(); h.position.set(x, y, z); h.rotation.y = yaw; R.add(h); th('tower', 0, 0, 0, c, 0, h); const a = 0.5 * s * t; spin(th('cog-l', 0, 4.2, -OUT, HON, 0, h), a); spin(th('cog-s', 0, 9.4, -OUT, RED, 0, h), bite(17, a, 8, PI / 2)); const p = s > 0 ? 0.45 : PI - 0.45, d = (17 + 12) * M / 2; spin(th('cog-m', d * Math.cos(p), 4.2 + d * Math.sin(p), -OUT, BLUE, 0, h), bite(17, a, 12, p)); }
    else { const g = th(name, x, y, z, c, yaw); if (name === 'cuckoo') { both(g, 'cuckoo-hour', (q) => { q.rotation.z = 10.2 / 12 * 2 * PI; }); both(g, 'cuckoo-minute', (q) => { q.rotation.z = 0.2 * 2 * PI; }); if (s > 0) for (const [m, w, ax, , b] of J.cuckoo.moves) if (/door|bird|spring/.test(m)) both(g, m, (q) => { q[w][ax] = b; }); both(g, 'cuckoo-pendulum', (q) => { q.rotation.z = 0.25 * s; }); } }
  }
  T.E.scene.add(R); return n; }
