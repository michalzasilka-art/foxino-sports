// podium-paddling.js — Paddling's own podium at the end of the race (2026-12-02, Prompt Queue card "redo the end-of-game leaderboard as a
// full 3D podium scene, unique to this sport: a riverside/lake finish with water, a wooden dock or pontoon and buoys"). Built to the ChatGPT
// reference Foxino/Foxino Sports/Podium Scenes/paddling-podium-ref.png: a floating plank pontoon past the finish line with bollards and
// purple-and-gold bunting, the 1-2-3 blocks (purple, blue, orange) with each team's name board, two of the teams' dragon boats moored
// alongside; on the blocks the winners (you and a friend as Foxino, the rival teams as their own crew animals), 1st cheering, 2nd clapping,
// 3rd waving, the rest of the field on a riser behind. The camera swings round from the finish to the front of the pontoon, water spouts at
// the corners and confetti over the winner, the name tags come in, and it holds for reading (a tap after 3.5 s goes on).
// No new model files: the crews and boats are the race's own (already loaded), the rest is built here; ~12k triangles.
import * as K from '../podium-kit.js?v=1';

const DW = 8.6, DD = 6.4, TOP = 0.3;   // the pontoon: width, depth, the deck's height over the water
// rows: [{ actor (your own Foxino, moved here from the boat) | crew: 'Robot'… (tint: the friend's orange), name, line, board, me, h }] in finishing order; z0: where the pontoon
// floats (on the course line, past the finish); kit: the race's loaded models by name; moor: two Boat_* names; from: { pos, look } (the camera now)
export async function paddlingPodium(E, { rows, z0, kit, moor = [], from }) {
  const { THREE } = E; await K.fontsReady();
  const root = new THREE.Group(); root.position.set(0, 0, z0); root.name = 'podium'; E.scene.add(root);
  const W = (x, y, z) => root.localToWorld(new THREE.Vector3(x, y, z));
  // the pontoon, its bollards and bunting, a riser at the back for the rest of the field
  const dk = K.deck({ w: DW, d: DD, t: 0.55, wood: 0xc98a4a }); dk.position.y += TOP; root.add(dk);
  const posts = [[-1, 1], [1, 1], [-1, -1], [1, -1]].map(([sx, sz]) => { const p = K.post({ h: 0.95 }); p.position.set(sx * (DW / 2 - 0.25), TOP, sz * (DD / 2 - 0.25)); root.add(p); return p; });
  root.add(K.bunting(new THREE.Vector3(-DW / 2 + 0.25, TOP + 0.86, DD / 2 - 0.25), new THREE.Vector3(DW / 2 - 0.25, TOP + 0.86, DD / 2 - 0.25), { colors: [0x7b3fd1, 0xffc23a], n: 16, sag: 0.32 }));
  root.add(K.bunting(new THREE.Vector3(-DW / 2 + 0.25, TOP + 0.86, -DD / 2 + 0.25), new THREE.Vector3(DW / 2 - 0.25, TOP + 0.86, -DD / 2 + 0.25), { colors: [0xffc23a, 0x7b3fd1], n: 16, sag: 0.32 }));
  const riser = new THREE.Mesh(new THREE.BoxGeometry(DW - 1.4, 0.3, 1.2), new THREE.MeshStandardMaterial({ color: 0x8a5ad8, roughness: 0.8 })); riser.position.set(0, TOP + 0.15, -2.05); riser.castShadow = riser.receiveShadow = true; root.add(riser);
  const steps = K.podiumSteps({ colors: [0x7b3fd1, 0x3f7fe0, 0xff8a2a], heights: [1.1, 0.8, 0.56], w: 1.45, d: 1.25 }); steps.group.position.set(0, TOP, 0.35); root.add(steps.group);
  // two of the teams' dragon boats tied up alongside (the level of detail near the camera)
  moor.slice(0, 2).forEach((n, i) => { const gl = kit[n]; if (!gl) return; const b = gl.scene.clone(true); b.traverse((m) => { if (m.isMesh) { m.visible = !/_LOD1$/.test(m.name); m.castShadow = false; m.receiveShadow = true; } });
    b.position.set((i ? 1 : -1) * (DW / 2 + 1.45), 0, 0.2); b.rotation.y = (i ? 1 : -1) * 0.06; root.add(b); });
  // the players
  const tags = new K.Tags(), P = [];
  for (let i = 0; i < rows.length; i++) {
    const R = rows[i], role = i === 0 ? 'cheer' : i === 1 ? 'clap' : i === 2 ? 'wave' : i % 2 ? 'clap' : 'wave';
    const at = i < 3 ? steps.tops[i].clone().add(steps.group.position) : new THREE.Vector3(rows.length === 4 ? -0.75 : (i - 3 - (rows.length - 4) / 2) * 1.5, TOP + 0.3, -2.05);
    let C = null;
    if (R.actor) { const A = R.actor; C = { fox: A, g: A.g, h: 1.3, ph: i * 1.3, back: { parent: A.g.parent, p: A.g.position.clone(), r: A.g.rotation.clone() } }; root.add(A.g); A.g.rotation.set(0, 0, 0); }   // (he comes back to his seat on PLAY AGAIN)
    else { const gl = kit['Crew_' + R.crew]; if (gl) { const src = K.cloneSkinned(gl.scene);
      src.traverse((m) => { if (/^(Mallet|Paddle)/.test(m.name)) m.visible = false; else if (m.isSkinnedMesh) { m.visible = !/_LOD1$/.test(m.name); if (R.tint) { m.material = m.material.clone(); m.material.color.setRGB(1.25, 0.82, 0.55); } } });
      C = K.rigMixamo(src, R.h || 1.2); C.ph = i * 1.3; C.flip = i === 2; root.add(C.g); } }
    if (!C) continue;
    C.g.position.copy(at); C.y0 = at.y; C.g.rotation.y = i === 1 ? 0.3 : i === 2 ? -0.3 : 0; C.role = role;
    // (the tag sits over the head bone, wherever the pose puts it; the winner's higher, so the 2nd's and 3rd's fit under it)
    const head = C.fox ? C.fox.fox.bones.Head : C.bones.Head, up = (C.fox ? 0.62 : 0.5) + (i === 0 ? 0.42 : 0), pin = head ? (v) => { head.getWorldPosition(v); v.y += up; return v; } : (() => { const o = new THREE.Object3D(); o.position.set(0, C.h + 0.3, 0); C.g.add(o); return o; })();
    tags.add({ place: i + 1, name: R.name, line: R.line, me: R.me, at: pin, scale: i === 0 ? 1.12 : i < 3 ? 1 : 0.82 });
    if (i < 3) { const b = K.board({ lines: [R.board || R.name], w: 1.2, h: 0.38, legs: 0.18 }); b.position.set(at.x, TOP, steps.group.position.z + 1.25 / 2 + 0.42); root.add(b); }
    P.push(C);
  }
  const conf = new K.Confetti({ n: 200 }), spray = new K.Spray({ n: 260, color: 0xe8fbff, size: 0.18 }); E.scene.add(conf.mesh, spray.points);
  // the camera: from where it is, round the side and high, to the front of the pontoon, framing the blocks and everyone's tag (phone or whiteboard)
  // (a phone in portrait frames the three blocks and the winners close up; a wide screen also takes in the moored boats)
  const aspect = innerWidth / innerHeight, fov1 = aspect < 1 ? 54 : 44, d = aspect < 1 ? K.fitDistance(4.75, 3.6, fov1, aspect) : K.fitDistance(8.4, 4.9, fov1, aspect) * 1.04;
  const end = W(0, TOP + 1.25 + d * 0.09, 0.6 + d), look1 = W(0, TOP + (aspect < 1 ? 1.45 : 1.75), 0.1);
  const path = new K.CamPath({ points: [from.pos.clone(), W(DW * 1.1, 7, d * 0.75 + 4), end], look0: from.look.clone(), look1, fov0: from.fov || 52, fov1, dur: 3.0, drift: 0.22 });
  const H = { root, tags, P, conf, spray, t: 0, done: false,
    cam() { const c = path.at(H.t); return { pos: c.pos, look: c.look, fov: c.fov, k: 16, focus: look1 }; },
    update(dt) {
      H.t += dt; conf.update(dt); spray.update(dt);
      for (const C of P) { if (C.fox) { C.fox.pose(K.FOX_POSES[C.role](H.t, C.ph), 10, dt); if (C.fox.update) C.fox.update(); } else K.poseMixamo(C, C.role, H.t); }
      tags.update(E.camera);
    },
    dispose() { for (const C of P) if (C.back) { C.back.parent ? C.back.parent.add(C.g) : root.remove(C.g); C.g.position.copy(C.back.p); C.g.rotation.copy(C.back.r); } tags.remove(); E.scene.remove(root, conf.mesh, spray.points); if (E.disposeUnused) { E.disposeUnused(root); E.disposeUnused(conf.mesh); E.disposeUnused(spray.points); } },
  };
  // the moments: tags as the camera arrives, spouts at the corners and confetti over the winner, another round a bit later; then the hold
  const spout = () => posts.forEach((p) => spray.burst(p.getWorldPosition(new THREE.Vector3()).setY(0.2), 28, { up: 6.2, spread: 0.9 }));
  (async () => { await E.wait(2.4); tags.show(); await E.wait(0.4); spout(); conf.burst(W(-1.1, TOP + 2.6, 0.6), 70, { up: 5.5, spread: 2.2 }); conf.burst(W(1.1, TOP + 2.6, 0.6), 70, { up: 5.5, spread: 2.2 });
    try { E.sfx && E.sfx.cheer && E.sfx.cheer(); } catch (e) {}
    await E.wait(2.2); spout(); conf.burst(W(0, TOP + 3.2, 0.6), 60, { up: 4.5, spread: 2.6 }); })();
  return H;
}
// hold until the reading time is up, or a tap after the minimum
export async function holdPodium(E, H, { min = 3.6, max = 8.6 } = {}) {
  let tapped = false; const tap = () => { if (H.t >= min) tapped = true; }; addEventListener('pointerdown', tap);
  try { await E.until(() => tapped || H.t >= max); } finally { removeEventListener('pointerdown', tap); H.tags.show(false); }
}
