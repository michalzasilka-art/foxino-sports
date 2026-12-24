// TINY TEAM 2 · planet 8 · THE GRUMPY CLOCKWORK: every round has a light of its own, so one sees at once where one is (Coder 1, 24 Dec 2026)
//   const L = makeLight(G);   L.to('violet', 2.4)  the light goes softly over there      L.dim(1)  he stands before the sun: it shines from behind him and his real shadow falls over both, L.dim(0) back      L.update(dt)  in every picture
// evening = round 1 (the day `clock` of days.js has the same numbers: the level opens with it) · violet = round 2 · morning = round 3, he starts to laugh · feast = the bells and the end: dark enough for fireworks, warm light on everybody
import * as THREE from '/penalty/lib/three.module.min.js';
export const TIMES = {
  evening: { sky: [0x080f4a, 0x2244bc, 0xf0bd80, 0xffe0a0], stars: 1.35, sun: [0xeaf0ff, 2.4, 146, 44], shade: [0x90a4ff, 0xe0cfe6] },
  violet: { sky: [0x220a5c, 0x7436c8, 0xf39ad6, 0xffd08a], stars: 0.9, sun: [0xffe0ee, 2.45, 138, 42], shade: [0xb99cff, 0xffc6d2] },
  morning: { sky: [0x3a7ae0, 0x86c0fb, 0xffdf94, 0xfff3c8], stars: 0.12, sun: [0xffeec4, 2.85, 152, 38], shade: [0xc4d8ff, 0xffe6b0] },
  feast: { sky: [0x0b0a44, 0x3a2bb4, 0xe884c4, 0xffcf72], stars: 1.6, sun: [0xfff0d4, 2.7, 160, 40], shade: [0xb0a8ff, 0xffd8b4] },
};
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k, sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, A = new THREE.Color(), B = new THREE.Color(), hex = (a, b, k) => A.set(a).lerp(B.set(b), k).getHex();
const blend = (a, b, k) => ({ sky: a.sky.map((c, i) => hex(c, b.sky[i], k)), stars: mix(a.stars, b.stars, k), sun: [hex(a.sun[0], b.sun[0], k), ...[1, 2, 3].map((i) => mix(a.sun[i], b.sun[i], k))], shade: a.shade.map((c, i) => hex(c, b.shade[i], k)) });
const DARK = { sky: [0x040730, 0x14257c, 0x9a6a86, 0xb48a78], stars: 1.6, sun: [0xffe6c0, 2.2, 6, 33], shade: [0x7484ec, 0xa89cdc] };
export function makeLight(G) {
  let from = TIMES.evening, to = TIMES.evening, t = 1, T = 1, d = 0, d1 = 0, said = 0; const now = () => blend(from, to, sm(t / T)), show = () => { let s = now(); if (d > 0.001) { const k = sm(d), u = k < 0.5 ? s.sun : DARK.sun, p = Math.abs(1 - 2 * k); s = { ...blend(s, DARK, k), sun: [u[0], u[1] * p, u[2], u[3]] }; } G.DAY.open('clock', { turn: 180, ...s }); };
  return { name: 'evening', to(n, secs = 2.4) { if (this.name === n) return; from = now(); this.name = n; to = TIMES[n]; t = 0; T = Math.max(0.01, secs); }, dim(k) { d1 = k; },
    update(dt) { const on = t < T || Math.abs(d1 - d) > 1e-4; if (!on) return; t = Math.min(T, t + dt); d += cl(d1 - d, -dt / 0.9, dt / 0.45); said += dt; if (said < 0.03 && t < T) return; said = 0; show(); } };
}
