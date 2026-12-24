// FUTURE KIT · a hero of hero.js (Blender A) as a figure for figs.js and acting.js (Coder 5, 24 Dec 2026): his joints come out of his own GLB, so nothing else has to be loaded. No clips, his moves are made in acting.js
//   const F = makeHero({ E, gltf, hero: { line, paint, marks, eyes }, low, seed });   F.root, F.bones, F.life (toylife.js), F.hero (hero.js: form, shine, jet, colour …)
//   F.face('happy')       his eyes; they change in the middle of a blink. He blinks by himself
//   F.lit(1)              his lines light up and calm down again (a right answer, a landing, a shot); F.calm = 0.5: how bright they are meanwhile (asleep), F.use = 1: they pulse softly as long as he uses his gadget, F.jets = 0 .. 2: the light in his soles
//   F.room, F.off         the wide head: arms that would go through it go round it (figs.js calls them)
import * as THREE from '/penalty/lib/three.module.min.js';
import { makeLife } from '/sports/toy/toylife.js?v=1';
import { dressHero, headRoom } from './hero.js?v=1';
import * as LOOK from './future.js?v=1';
const LIDS = /^(calm|calm_square|surprised|cross|sad|stars)$/, cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
export const HIGH = 1.7;   // (the top of the head of rob2.glb in the units of the joints; the helmet of the heroes ends at 1.84)

export function makeHero({ E, gltf, hero, low = false, size = 1.6, seed = 5 }) {
  let src = null; gltf.scene.updateMatrixWorld(true); gltf.scene.traverse((o) => { if (o.isSkinnedMesh && !src) src = o.skeleton; }); const root = new THREE.Group(), body = new THREE.Group(), N = {}; root.name = hero.name || 'hero'; body.scale.setScalar(size / HIGH); root.add(body);
  // his own joints: a copy without the pieces that hang on them
  const j0 = src.bones.find((b) => !b.parent || !b.parent.isBone).clone(true), away = []; j0.traverse((o) => { if (o.isBone) N[o.name] = o; else if (o.isMesh) away.push(o); }); for (const o of away) o.removeFromParent(); body.add(j0);
  const skeleton = new THREE.Skeleton(src.bones.map((b) => N[b.name]), src.boneInverses), h = dressHero({ THREE, look: LOOK, gltf, skeleton, low, ...hero }); root.add(h.root); E.scene.add(root); root.updateMatrixWorld(true);
  for (const m of h.parts) m.userData.sh = 1;   // (the engine's sweep would let every lit part throw a shadow: the shells alone do)
  const room = headRoom({ THREE, bones: N }); let name = hero.eyes || 'calm', next = name, t = -1, wait = 2, lit = 0, shone = 1, jet = 1, use = 0, beat = 0; h.eyes(name);
  const F = { kind: 'hero', hands: 'b', tall: size, root, bones: N, hero: h, life: makeLife(body, { seed, soft: 0 }), live() {}, calm: 1, use: 0, jets: 1, room, off: room.off, rest: name,
    face(n) { if (!n || n === 'calm') n = F.rest; if (n === next) return; next = n; if (t < 0) t = 0; }, get eyes() { return name; }, lit(k = 1) { lit = Math.max(lit, k); }, head(o) { return N.Head.getWorldPosition(o); },
    update(dt) { F.live(dt);
      // lids: down in 0.06 s, up again in 0.09 s. New eyes come while they are shut
      if (t < 0 && (wait -= dt) < 0) { wait = 1.8 + 2.6 * Math.random(); if (LIDS.test(name)) t = 0; } if (t >= 0) { const was = t; t += dt; if (t >= 0.06 && name !== next) { name = next; h.eyes(name); } h.blink(t < 0.06 ? t / 0.06 : cl(1 - (t - 0.06) / 0.09)); if (t >= 0.15 && was < 0.15) { t = name !== next ? 0 : -1; h.blink(0); } }
      lit = Math.max(0, lit - 1.9 * dt); use += (F.use - use) * (1 - Math.exp(-(F.use > use ? 12 : 5) * dt)); beat = use > 0.02 ? beat + dt * 7.5 : 0; const s = F.calm + 0.75 * lit * (0.75 + 0.25 * Math.cos(lit * 14)) + 0.24 * use * (1 - Math.cos(beat)); if (Math.abs(s - shone) > 0.004) h.shine(shone = s); if (Math.abs(F.jets - jet) > 0.01) { jet += (F.jets - jet) * (1 - Math.exp(-(F.jets > jet ? 30 : 9) * dt)); h.jet(jet); } } };
  return F;
}
