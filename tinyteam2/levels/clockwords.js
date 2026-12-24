// TINY TEAM 2 · planet 8 · THE GRUMPY CLOCKWORK: the places with a question from the chosen words after the white gate (question 0) (Coder 1, 24 Dec 2026). The rules: shared/future/wordpick.js.
//   1  three CUCKOO BOXES on each page of the folded book (each player has his own three): out of the right one comes the cuckoo and opens the golden fence
//   2  his own CUCKOO asks: three springs lie before him, the right one makes him laugh
// Each of them is one right answer: D.strike(text) moves his hands one hour on (p8.js).
// D.words[n] = the question (T of wordpick.js), D.wordDraw(rdt) in every picture: only the place of the step is drawn
import * as THREE from '/penalty/lib/three.module.min.js';
import { wordPick, tint } from '/shared/future/wordpick.js?v=4';
import { plain } from '../play.js?v=17';
import { PLACES as P0 } from './clockwork.js?v=2';
export { tint };
const PI = Math.PI, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, no = { mesh: false, cam: false };
export const BOX = { z: P0.box, x: 7, gap: 2.9, s: 1.25 }, SPRING = { z: -5.4, gap: 2.7, s: 1.5 };

export function makeWords(G, D, step) {   // step(n) = is it the turn of question n now?
  const K = D.K, F = D.F, him = D.him, P = [[], [], []], paint = (n) => (i, hex) => { for (const f of P[n][i] || []) f(hex); }, own = (n, i, g) => (P[n][i] = P[n][i] || []).push(tint(g)), wrong = (text) => () => { him.act('no'); G.snd.play('tock', 0, { rate: 0.6 }); for (const w of ['a', 'b']) G.say(w, text, 1300); }, shake = (T, h) => (T.state !== 'open' && T.hit >= 0 && h < 0.8 ? 1 - h / 0.8 : 0);
  const show = [[], [], []], A = [() => {}, null, null]; D.words = [D.gate && D.gate.T];
  // ---------- the cuckoo boxes
  { const sets = [1, -1].map((s) => ({ s, who: s > 0 ? 'a' : 'b', L: [0, 1, 2].map((i) => { const x = s * BOX.x + (1 - i) * BOX.gap, g = K.thing('box', { colour: 0xffffff }); g.position.set(x, 0, BOX.z); g.scale.setScalar(BOX.s); g.visible = false; D.half(g, s); own(1, i, g); show[1].push(g); const b = G.box({ x, y: -9, z: BOX.z, w: 1.6, h: 1.9, d: 1, ...no }); return { x, g, b, door: g.getObjectByName('box-door'), bird: g.getObjectByName('box-bird'), spring: g.getObjectByName('box-spring') }; }) }));
    const world = (s, v) => (F.k > 0.001 ? v.applyMatrix4(F.mat(s)) : v), T = D.words[1] = wordPick(G, { on: () => step(1), reach: 2.2, sets: sets.map((q) => ({ who: q.who, spots: q.L.map((o, i) => ({ at: (v) => v.set(o.x, 0, BOX.z - 0.8), top: (v) => world(q.s, v.set(o.x, 2.75, BOX.z)), up: i === 1 ? 1 : 0 })) })), read: 'READ IT TO', choose: 'OPEN THE BOX', act: 'use', plain, paint: paint(1), yes() { for (const f of D.fence) f.to = 0; G.snd.play('found', 2); D.strike('CUCKOO!'); }, no: wrong('No cuckoo in this box!') });
    let solid = false; A[1] = () => { const h = G.T - T.hitAt, bad = shake(T, h); for (const q of sets) q.L.forEach((o, i) => { const me = i === T.hit, u = me ? (T.open ? sm(h / 0.25) : bad ? Math.sin(PI * cl(h / 0.8)) : 0) : 0, out = me && T.open ? sm((h - 0.15) / 0.3) * (0.85 + 0.15 * Math.sin(h * 14)) : 0; o.door.rotation.y = -2.1 * u; o.bird.position.z = 0.02 - 0.82 * out; o.spring.scale.z = 1 + 7.33 * out; o.g.rotation.z = me && bad ? 0.07 * Math.sin(h * 34) * bad : 0; }); };
    D.boxes = (on) => { if (on === solid) return; solid = on; for (const q of sets) for (const o of q.L) G.W.place(o.b.solid, o.x, on ? 0 : -9, BOX.z, 0); }; }
  // ---------- the springs before him
  { const L = [0, 1, 2].map((i) => { const g = K.thing('spring', { colour: 0xffffff }); g.position.set((1 - i) * SPRING.gap, 0, SPRING.z); g.visible = false; G.add(g); own(2, i, g); show[2].push(g); return g; });
    const T = D.words[2] = wordPick(G, { on: () => step(2), reach: 2.2, sets: [{ spots: L.map((g, i) => ({ at: (v) => v.set(g.position.x, 0, SPRING.z), top: (v) => v.set(g.position.x, 2.2, SPRING.z), up: i === 1 ? 1 : 0 })) }], read: 'THE CUCKOO ASKS. TELL', choose: 'PUSH THE SPRING', act: 'push', plain, paint: paint(2), yes() { him.laugh = 0.8; G.snd.play('boing'); D.strike('HA HA!'); }, no: wrong('Not this spring!') });
    A[2] = () => { const h = G.T - T.hitAt, up = sm((G.T - D.t0) / 0.5); L.forEach((g, i) => { const me = i === T.hit, k = me && h < 1.4 ? Math.exp(-h * 3) * Math.cos(h * 17) : 0; g.scale.set(SPRING.s * up || 0.001, SPRING.s * (up || 0.001) * (1 - 0.5 * k), SPRING.s * up || 0.001); if (me && T.open) g.position.y = Math.max(0, 14 * (h - 0.3) * (1.25 - h)); }); }; }
  const keep = [0, 1.5, 1.4]; D.wordDraw = (rdt) => { for (const n of [1, 2]) { const T = D.words[n], on = step(n) || T.open && G.T - T.end < keep[n]; for (const g of show[n]) if (g.visible !== on) g.visible = on; if (n === 1) D.boxes(on); if (on) A[n](); T.draw(rdt); } };
}
