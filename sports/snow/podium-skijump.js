// podium-skijump.js — Ski Jump's own podium after the two jumps (2026-12-03, Prompt Queue card "a full 3D podium scene unique to this sport:
// the ski-jump outrun finish with a snowy hill, the jump tower behind and flags"). Built to the ChatGPT reference Foxino/Foxino Sports/
// Podium Scenes/skijump-podium-ref.png: purple plank blocks with gold lightning stripes, snow on their tops and ice at their feet, rows of
// flags on poles and striped barriers on both sides, the hill and its start tower behind. On the blocks: you (your own skier, skis off), a
// friend in a party, and the field of the day: two of the winter cast (Rob, Stela) with their totals; 1st cheers, 2nd claps, 3rd waves.
// The camera comes round from where you stopped to the front of the podium, looking up the hill; a snow burst and confetti, then it holds.
// Models: the skier is the game's own; the cast are the standings' Tripo models (art/podium/3d/, loaded during the second jump).
import * as K from '../podium-kit.js?v=2';

// (two rivals, not four: each cast model is ~14k triangles and the hill behind is busy; with them the frame stays under 100k on a phone)
const CAST = { rob: { f: 'rob', h: 1.62, name: 'ROB' }, stela: { f: 'stela', h: 1.3, name: 'STELA' } };
const DIR = '/sports/art/podium/3d/';
let CAST_P = null;
// the cast's models, fetched once (call early: during the second jump), each null if it does not arrive
export function preloadCast(E) { return CAST_P || (CAST_P = Promise.all(Object.entries(CAST).map(([k, c]) => E.loadGLB(`${DIR}${c.f}.glb?v=1`).then((g) => [k, g]).catch(() => [k, null]))).then((L) => Object.fromEntries(L))); }
// the field of the day: two computer jumpers, Rob near a strong kid's total (two jumps), Stela near an average one; a little different every day
export function castField() { const day = Math.floor(Date.now() / 864e5), r = (i) => { const x = Math.sin(day * 12.9898 + i * 78.233) * 43758.5453; return x - Math.floor(x); };
  return [['rob', 212], ['stela', 184]].map(([k, base], i) => ({ cast: k, name: CAST[k].name, total: Math.round((base + (r(i) - 0.5) * 6) * 2) / 2 })); }

const purple = 0x7d3fd4, gold = '#ffc93a';
// rows: [{ skier (a makeSkier actor: you or the friend) | cast: 'rob'…, name, line, me }] in finishing order; z0, y0: where the podium
// stands (on the flat outrun, facing back up the hill); from: { pos, look, fov } (the camera now)
export async function skijumpPodium(E, { rows, z0, y0, from }) {
  const { THREE } = E; await K.fontsReady();
  const cast = await Promise.race([preloadCast(E), new Promise((r) => setTimeout(() => r({}), 6000))]);
  const root = new THREE.Group(); root.position.set(0, y0, z0); root.name = 'podium'; E.scene.add(root);
  // (no sun shadows while the podium is up: the shadow pass over the outrun's trees plus the podium's players took a phone's frame past 100k
  // triangles; the players and the blocks get soft round shadows instead; the sun casts again on PLAY AGAIN)
  const sun0 = !!(E.sun && E.sun.castShadow); if (E.sun) E.sun.castShadow = false;
  const W = (x, y, z) => root.localToWorld(new THREE.Vector3(x, y, z));
  // the blocks: purple planks with a gold lightning stripe, a snow cap on top, ice chunks round their feet
  const bolt = (g, W2, H2) => { g.save(); g.fillStyle = gold; g.globalAlpha = 0.9; g.beginPath(); g.moveTo(W2 * 0.06, H2); g.lineTo(W2 * 0.2, H2 * 0.55); g.lineTo(W2 * 0.15, H2 * 0.55); g.lineTo(W2 * 0.3, H2 * 0.12); g.lineTo(W2 * 0.22, H2 * 0.5); g.lineTo(W2 * 0.27, H2 * 0.5); g.lineTo(W2 * 0.12, H2); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(W2 * 0.94, 0); g.lineTo(W2 * 0.8, H2 * 0.45); g.lineTo(W2 * 0.85, H2 * 0.45); g.lineTo(W2 * 0.7, H2 * 0.88); g.lineTo(W2 * 0.78, H2 * 0.5); g.lineTo(W2 * 0.73, H2 * 0.5); g.lineTo(W2 * 0.88, 0); g.closePath(); g.fill(); g.restore(); };
  const steps = K.podiumSteps({ colors: [purple, 0x6c38c4, 0x6c38c4], heights: [1.15, 0.82, 0.58], w: 1.5, d: 1.3, laurelOn: false, deco: bolt }); root.add(steps.group);
  const snowM = new THREE.MeshStandardMaterial({ color: 0xf6f8ff, roughness: 0.85, flatShading: true }), iceM = new THREE.MeshStandardMaterial({ color: 0xbfe9ff, roughness: 0.15, metalness: 0.05, flatShading: true, emissive: 0x2a6fb8, emissiveIntensity: 0.18 });
  const lump = new THREE.IcosahedronGeometry(1, 0), H3 = [1.15, 0.82, 0.58], X3 = [0, -1.54, 1.54];
  for (let i = 0; i < 3; i++) { const cap = new THREE.Mesh(new THREE.BoxGeometry(1.62, 0.12, 1.42), snowM); cap.position.set(X3[i], H3[i] + 0.04, 0); cap.castShadow = cap.receiveShadow = true; root.add(cap);
    for (let k = 0; k < 4; k++) { const b = new THREE.Mesh(lump, snowM); b.scale.set(0.16 + 0.05 * (k % 2), 0.08, 0.14); b.position.set(X3[i] - 0.65 + k * 0.43, H3[i] + 0.06, 0.62 + (k % 2) * 0.04); root.add(b); } }
  const ice = new THREE.InstancedMesh(lump, iceM, 14), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), s3 = new THREE.Vector3();
  for (let k = 0; k < 14; k++) { const sx = (k / 13) * 4.9 - 2.45, sc = 0.16 + ((k * 37) % 9) / 9 * 0.2; ice.setMatrixAt(k, m4.compose(v.set(sx, sc * 0.5, 0.72 + ((k * 13) % 5) * 0.04), q.setFromEuler(e.set(k, k * 2, k * 3)), s3.set(sc, sc * 1.25, sc))); }
  ice.castShadow = true; root.add(ice);
  const drift = new THREE.Mesh(new THREE.CylinderGeometry(3.9, 4.3, 0.22, 10), snowM); drift.position.set(0, 0.06, 0); drift.scale.z = 0.55; drift.receiveShadow = true; root.add(drift);
  // flags on poles and striped barriers down both sides, a row of the hill's banners behind
  const stripe = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 64; const g = c.getContext('2d'); g.fillStyle = '#7d3fd4'; g.fillRect(0, 0, 256, 64); g.fillStyle = '#ff9a2a';
    for (let x = -64; x < 256; x += 64) { g.beginPath(); g.moveTo(x, 64); g.lineTo(x + 32, 0); g.lineTo(x + 56, 0); g.lineTo(x + 24, 64); g.fill(); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.repeat.set(3, 1); return t; })();
  const barM = new THREE.MeshStandardMaterial({ map: stripe, roughness: 0.7 }), poleM = new THREE.MeshStandardMaterial({ color: 0xe8ecf5, roughness: 0.4, metalness: 0.4 });
  const flagCols = [0xa64ff0, 0xffc93a, 0xff8a2a, 0xff5fb4, 0x7d3fd4, 0xffe27a], flags = [];
  for (const sd of [-1, 1]) {
    const bar = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.7, 9), barM); bar.position.set(sd * 5.4, 0.35, -1.2); bar.rotation.y = 0; root.add(bar);
    for (let k = 0; k < 5; k++) { const z = 2.4 - k * 2.6, x = sd * (6.2 + k * 0.25), pole = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 4.2, 6), poleM); pole.position.set(x, 2.1, z); root.add(pole);
      const fl = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.7, 4, 1), new THREE.MeshStandardMaterial({ color: flagCols[(k + (sd > 0 ? 3 : 0)) % flagCols.length], side: THREE.DoubleSide, roughness: 0.8 }));
      fl.geometry.translate(0.55, 0, 0); fl.position.set(x, 3.75, z); fl.rotation.y = sd > 0 ? Math.PI : 0; root.add(fl); flags.push(fl); }
  }
  // the players. (They cast no real shadows: with the shadow pass on, the two cast models alone are 28k more triangles and the frame passed
  // 100k on a phone; a soft round shadow under each pair of feet instead)
  const blobTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 4, 32, 32, 31); gr.addColorStop(0, 'rgba(40,20,80,.42)'); gr.addColorStop(1, 'rgba(40,20,80,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const blobM = new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, toneMapped: false }), blobG = new THREE.PlaneGeometry(1, 1);
  const base = new THREE.Mesh(blobG, blobM); base.rotation.x = -Math.PI / 2; base.scale.set(6.4, 2.6, 1); base.position.set(0, 0.2, 0.15); base.renderOrder = 1; root.add(base);   // (the blocks' contact shadow)
  const tags = new K.Tags(), P = [];
  for (let i = 0; i < rows.length; i++) {
    const R = rows[i], role = i === 0 ? 'cheer' : i === 1 ? 'clap' : i === 2 ? 'wave' : i % 2 ? 'clap' : 'wave';
    const at = i < 3 ? steps.tops[i].clone().add(new THREE.Vector3(0, 0.1, 0)) : new THREE.Vector3((i - 3 - (rows.length - 4) / 2) * 1.45, 0.18, -1.85);
    let C = null, head = null, up = 0.5;
    if (R.skier) { const A = R.skier; C = { skier: A, g: A.g, h: 1.3, back: { parent: A.g.parent, p: A.g.position.clone(), r: A.g.rotation.clone(), vis: A.g.visible } };
      (A.skiMeshes || []).forEach((m) => { m.userData.wasVis = m.visible; m.visible = false; }); root.add(A.g); A.g.rotation.set(0, 0, 0); A.g.visible = true;
      if (A.want) A.want(i === 0 ? 'cheer' : 'stance_idle', 0.25); A.g.traverse((o) => { if (o.isBone && /Head$/.test(o.name) && !head) head = o; }); up = 0.62; }
    else { const gl = cast[R.cast]; if (gl) { const src = K.cloneSkinned(gl.scene); C = K.rigMixamo(src, CAST[R.cast].h, { faceY: -Math.PI / 2 }); C.ph = i * 1.3; C.flip = i === 2; root.add(C.g);
      head = C.bones.HeadTop_End || C.bones.Head; up = C.bones.HeadTop_End ? 0.22 : 0.45; } }
    if (!C) continue;
    C.g.traverse((o) => { if (o.isMesh) { o.userData.wasCast = o.castShadow; o.castShadow = false; } });
    const blob = new THREE.Mesh(blobG, blobM); blob.rotation.x = -Math.PI / 2; blob.scale.setScalar(C.h * 0.62); blob.position.set(at.x, at.y + 0.012, at.z); blob.renderOrder = 1; root.add(blob);
    C.g.position.copy(at); C.y0 = at.y; C.g.rotation.y += i === 1 ? 0.3 : i === 2 ? -0.3 : 0; C.role = role;
    const lift = up + (i === 0 ? 0.42 : 0), pin = head ? (vv) => { head.getWorldPosition(vv); vv.y += lift; return vv; } : at.clone().add(new THREE.Vector3(0, 2, 0)).applyMatrix4(root.matrixWorld);
    tags.add({ place: i + 1, name: R.name, line: R.line, me: R.me, at: pin, scale: i === 0 ? 1.12 : i < 3 ? 1 : 0.82 });
    P.push(C);
  }
  const conf = new K.Confetti({ n: 200, colors: [0xffc93a, 0xa64ff0, 0xff8a2a, 0xffffff, 0x6fe2ff, 0xff5fb4] }), snow = new K.Spray({ n: 260, color: 0xffffff, size: 0.2 }); E.scene.add(conf.mesh, snow.points);
  // the camera: round from where it is to the front of the podium, low, looking up the hill (the tower in the sky behind on a phone)
  const aspect = innerWidth / innerHeight, fov1 = aspect < 1 ? 56 : 46, d = aspect < 1 ? K.fitDistance(4.7, 3.8, fov1, aspect) : K.fitDistance(8.6, 5.0, fov1, aspect) * 1.04;
  const end = W(0.4, 1.1 + d * 0.05, 0.6 + d), look1 = W(0, aspect < 1 ? 2.05 : 1.95, -1.0);
  const path = new K.CamPath({ points: [from.pos.clone(), W(9, 5, d * 0.7 + 3), end], look0: from.look.clone(), look1, fov0: from.fov || 52, fov1, dur: 3.0, drift: 0.2 });
  const H = { root, tags, P, conf, snow, t: 0,
    cam() { const c = path.at(H.t); return { pos: c.pos, look: c.look, fov: c.fov, k: 16, focus: W(0, 1.6, 0) }; },
    update(dt) {
      H.t += dt; conf.update(dt); snow.update(dt);
      flags.forEach((f, k) => { f.rotation.z = 0.06 * Math.sin(H.t * 2.3 + k); f.scale.x = 1 + 0.05 * Math.sin(H.t * 3.1 + k * 1.7); });
      for (const C of P) { if (C.skier) C.skier.update(dt); else K.poseMixamo(C, C.role, H.t); }
      tags.update(E.camera);
    },
    dispose() { for (const C of P) if (C.back) { if (C.back.parent) C.back.parent.add(C.g); C.g.position.copy(C.back.p); C.g.rotation.copy(C.back.r); C.g.visible = C.back.vis; (C.skier.skiMeshes || []).forEach((m) => { m.visible = m.userData.wasVis !== false; }); C.g.traverse((o) => { if (o.isMesh && o.userData.wasCast != null) o.castShadow = o.userData.wasCast; }); }
      if (E.sun) E.sun.castShadow = sun0;
      tags.remove(); E.scene.remove(root, conf.mesh, snow.points); if (E.disposeUnused) { E.disposeUnused(root); E.disposeUnused(conf.mesh); E.disposeUnused(snow.points); } },
  };
  const burst = () => { for (const x of [-1.54, 0, 1.54]) snow.burst(W(x, 1.0, 0.7), 34, { up: 5.2, spread: 1.3 }); };
  (async () => { await E.wait(2.4); tags.show(); await E.wait(0.4); burst(); conf.burst(W(-1.2, 3.0, 0.4), 70, { up: 5.5, spread: 2.2 }); conf.burst(W(1.2, 3.0, 0.4), 70, { up: 5.5, spread: 2.2 });
    try { E.sfx && E.sfx.cheer && E.sfx.cheer(); } catch (x) {}
    await E.wait(2.2); burst(); conf.burst(W(0, 3.4, 0.4), 60, { up: 4.5, spread: 2.6 }); })();
  return H;
}
export async function holdPodium(E, H, { min = 3.6, max = 8.6 } = {}) {
  let tapped = false; const tap = () => { if (H.t >= min) tapped = true; }; addEventListener('pointerdown', tap);
  try { await E.until(() => tapped || H.t >= max); } finally { removeEventListener('pointerdown', tap); H.tags.show(false); }
}
