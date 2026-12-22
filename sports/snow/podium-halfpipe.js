// HALF PIPE (Snowboard): the 3D podium scene at the end of a run (2026-12-03, Michal through the Prompt Queue: "redo the end-of-game leaderboard
// as a full 3D podium scene, unique to this sport: a snowy mountain finish at the bottom of the pipe with snow, ice blocks and flags; 1st in the
// middle, 2nd on the left, 3rd on the right; a short camera move, a celebration (a snow burst), then it holds for reading; light on phones").
// The reference picture: Foxino Sports/Snow Tests/Half Pipe podium design. The PC's Blender was offline, so it is all built in code.
// The scene stands on a packed-snow platform where the rider stopped, facing down the hill; the camera looks back up at it, the run behind.
// Who stands where: with a friend (the lobby's party) the higher score takes the 1st step and the other the 2nd. Alone there is nobody to race,
// so the medal picks the step: gold = 1st, silver = 2nd, bronze = 3rd, no medal = on the snow beside the podium.
//   const P = makePodiumHP(E)   await P.show(list)   list: [{ step: 0|1|2|-1, actor, name, score, sub, me, cheer }]
//   P.update(dt, rdt)  (also drives the camera)   P.hide()   P.on   P.next(ms)
const FLAGS = [0x8a3fd1, 0xffc23a, 0x36b5e0, 0xff4d8d, 0xff8a3d, 0x2fbf6a], MEDAL = ['#f5b521', '#b9c3d6', '#d08a4a'];
const STEP = [[0, 1.0], [-1.38, 0.7], [1.38, 0.45]];   // x and height of the 1st, 2nd and 3rd step (-x = the viewer's left)

// (2026-12-22, Sky Peaks, lead: "the tall flags stand right in front of the fox: move them to the left and right, so the fox's face is free")
// o.flagX0: how far out the first pair of flags stands (1.0 = the old podium); o.bunting: false leaves the string of pennants out
export function makePodiumHP(E, o = {}) {
  const THREE = E.THREE, V3 = (x, y, z) => new THREE.Vector3(x, y, z), G = new THREE.Group(); G.visible = false; E.scene.add(G);
  const P = { on: false, t: 0, list: [], signs: [], group: G, bits: [] };
  if (!document.getElementById('hpPodCss')) { const st = document.createElement('style'); st.id = 'hpPodCss'; st.textContent = 'body.hppod #hud,body.hppod #combo,body.hppod #bars,body.hppod #trickCard,body.hppod #friendChip{display:none!important}'; document.head.appendChild(st); }
  const canvasTex = (W, H, draw) => { const c = document.createElement('canvas'); c.width = W; c.height = H; draw(c.getContext('2d'), W, H); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  const snow = new THREE.MeshStandardMaterial({ color: 0xf6f8ff, roughness: 0.95, envMapIntensity: 0.4 }), ice = new THREE.MeshStandardMaterial({ color: 0x58c4ff, roughness: 0.16, metalness: 0.05, emissive: 0x1a78c2, emissiveIntensity: 0.55, envMapIntensity: 1.5 });
  const ice2 = new THREE.MeshStandardMaterial({ color: 0x8fd8ff, roughness: 0.2, emissive: 0x1a78c2, emissiveIntensity: 0.4, envMapIntensity: 1.5 }), wood = new THREE.MeshStandardMaterial({ color: 0xc08a55, roughness: 0.85, envMapIntensity: 0.3 });
  const add = (geo, mat, x, y, z, cast = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; G.add(m); return m; };

  // the packed-snow platform (it levels the slope under the podium)
  { const m = add(new THREE.CylinderGeometry(6.4, 9.5, 5, 28), snow, 0, -2.5, 0.6, false); m.receiveShadow = true; }
  // the podium: blocks of ice with a snow cap and a round ice medallion
  const medalGeo = new THREE.CylinderGeometry(0.26, 0.26, 0.06, 20); medalGeo.rotateX(Math.PI / 2);
  STEP.forEach(([x, h], i) => {
    add(new THREE.BoxGeometry(1.32, h, 1.3), i === 0 ? ice : ice2, x, h / 2, 0);
    for (let k = 0; k < 2; k++) add(new THREE.BoxGeometry(0.03, h, 1.32), i === 0 ? ice2 : ice, x + (k ? 0.22 : -0.28), h / 2, 0, false);   /* (seams between the blocks of ice) */
    add(new THREE.BoxGeometry(1.44, 0.13, 1.42), snow, x, h + 0.05, 0);
    const num = canvasTex(128, 128, (c) => { c.fillStyle = '#d9f1ff'; c.beginPath(); c.arc(64, 64, 62, 0, 7); c.fill(); c.lineWidth = 9; c.strokeStyle = MEDAL[i]; c.beginPath(); c.arc(64, 64, 56, 0, 7); c.stroke();
      c.font = "400 86px 'Lilita One',sans-serif"; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 8; c.strokeStyle = '#2d5d8a'; c.strokeText(String(i + 1), 64, 70); c.fillStyle = '#fff'; c.fillText(String(i + 1), 64, 70); }); num.center.set(0.5, 0.5); num.rotation = Math.PI / 2;
    const m = new THREE.Mesh(medalGeo, [ice2, new THREE.MeshStandardMaterial({ map: num, roughness: 0.4 }), ice2]); m.position.set(x, Math.max(0.3, h * 0.52), 0.67); G.add(m);
  });
  // low walls of stacked ice blocks at the sides
  { const n = 22, im = new THREE.InstancedMesh(new THREE.BoxGeometry(0.62, 0.5, 0.62), ice2, n), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(); let k = 0;
    for (const sx of [-1, 1]) for (let r = 0; r < 3; r++) for (let c = 0; c < 4 - r && k < n; c++) { q.setFromEuler(e.set(0, (c * 0.37 + r) % 0.3 - 0.15, 0)); im.setMatrixAt(k++, m4.compose(V3(sx * (2.5 + c * 0.66 + r * 0.33), 0.25 + r * 0.5, -1.1 - (c % 2) * 0.08), q, V3(1, 1, 1))); }
    im.count = k; im.castShadow = true; im.receiveShadow = true; G.add(im); }
  // feather flags down both sides, and bunting behind the podium
  const flagGeo = (() => { const g = new THREE.PlaneGeometry(0.62, 2.9, 2, 8), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const u = (p.getY(i) + 1.45) / 2.9, w = Math.max(0, Math.sin(Math.PI * Math.max(0, Math.min(1, u * 1.15)))) ** 0.6; p.setX(i, (p.getX(i) + 0.31) * (0.35 + 0.65 * w)); } g.computeVertexNormals(); return g; })();
  const poleGeo = new THREE.CylinderGeometry(0.03, 0.04, 4, 6), poleMat = new THREE.MeshStandardMaterial({ color: 0xdfe6f2, roughness: 0.5 });
  P.flags = []; FLAGS.forEach((c, i) => { const sx = i % 2 ? 1 : -1, row = Math.floor(i / 2), x = sx * ((o.flagX0 ?? 1.0) + row * 0.95), z = -1.9 - row * 0.7; add(poleGeo, poleMat, x, 2, z, false);
    const tex = canvasTex(32, 128, (g) => { g.fillStyle = '#' + c.toString(16).padStart(6, '0'); g.fillRect(0, 0, 32, 128); g.fillStyle = 'rgba(255,255,255,.9)'; for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(0, 28 + k * 30); g.lineTo(32, 16 + k * 30); g.lineTo(32, 26 + k * 30); g.lineTo(0, 38 + k * 30); g.fill(); } });
    const f = add(flagGeo, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8, side: THREE.DoubleSide }), x + 0.03, 2.5, z, false); f.userData.ph = i * 1.7; P.flags.push(f); });
  if (o.bunting !== false) { const pts = [], cols = [], col = new THREE.Color(), a = V3(-3.4, 2.6, -3.4), b = V3(3.4, 2.6, -3.4), N = 13; for (let i = 0; i < N; i++) { const u0 = i / N, u1 = (i + 0.8) / N, sag = (u) => 2.6 - 0.7 * Math.sin(Math.PI * u), x0 = a.x + (b.x - a.x) * u0, x1 = a.x + (b.x - a.x) * u1;
      pts.push(x0, sag(u0), -3.4, x1, sag(u1), -3.4, (x0 + x1) / 2, sag((u0 + u1) / 2) - 0.42, -3.4); col.setHex(FLAGS[i % FLAGS.length]); for (let k = 0; k < 3; k++) cols.push(col.r, col.g, col.b); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); g.computeVertexNormals(); add(g, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.8 }), 0, 0, 0, false);
    for (const sx of [-1, 1]) add(poleGeo, poleMat, sx * 3.4, 1.3, -3.4, false).scale.y = 0.68; }
  // snowflake confetti (white, ice blue and a little gold)
  { const N = 150, im = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.09, 0.09), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), N), col = new THREE.Color(), CC = [0xffffff, 0xcfeaff, 0xffffff, 0xffe38a, 0x9fd8ff];
    for (let i = 0; i < N; i++) { P.bits.push({ x: 0, y: -9, z: 0, v: 0, a: 0, w: 0, s: 0 }); im.setColorAt(i, col.setHex(CC[i % CC.length])); } im.frustumCulled = false; im.visible = false; G.add(im); P.conf = im; }
  const m4 = new THREE.Matrix4(), cq = new THREE.Quaternion(), ce = new THREE.Euler(), cp = V3(0, 0, 0), cs = V3(1, 1, 1);
  function confetti(rdt) { const more = P.t < 9; let live = 0; P.bits.forEach((b, i) => { if (b.y < -0.2) { if (!more) { P.conf.setMatrixAt(i, m4.makeScale(0, 0, 0)); return; } b.x = (Math.random() - 0.5) * 8; b.z = (Math.random() - 0.5) * 4 + 0.4; b.y = 3.5 + Math.random() * 4; b.v = 0.8 + Math.random() * 1.1; b.w = 2 + Math.random() * 4; b.s = Math.random() * 6.28; }
      b.y -= b.v * rdt; b.a += b.w * rdt; live++; cp.set(b.x + Math.sin(b.a * 0.5 + b.s) * 0.3, b.y, b.z); cq.setFromEuler(ce.set(b.a, b.a * 0.6 + b.s, b.a * 1.2)); P.conf.setMatrixAt(i, m4.compose(cp, cq, cs)); }); P.conf.instanceMatrix.needsUpdate = true; P.conf.visible = live > 0; }

  // wooden name boards on two legs, standing in the snow in front of each step
  const fit = (c, text, maxW, size) => { let px = size; do { c.font = `400 ${px}px 'Lilita One',sans-serif`; px -= 3; } while (c.measureText(text).width > maxW && px > 14); };
  const legGeo = new THREE.BoxGeometry(0.07, 0.4, 0.06);
  function sign(e, x, z) {
    const tex = canvasTex(512, 176, (c, W, H) => { c.fillStyle = e.me ? '#ffd451' : '#d9ae76'; c.fillRect(0, 0, W, H); c.strokeStyle = e.me ? '#e59a12' : '#b98a55'; c.lineWidth = 3; for (let y = H * 0.24; y < H; y += H * 0.27) { c.beginPath(); c.moveTo(0, y); c.bezierCurveTo(W * 0.3, y + 6, W * 0.6, y - 6, W, y + 2); c.stroke(); }
      c.lineWidth = 10; c.strokeStyle = '#6b4526'; c.strokeRect(5, 5, W - 10, H - 10); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#3a2413'; const name = String(e.name || '').toUpperCase(), sub = [e.score, e.sub].filter(Boolean).join(' · ');
      fit(c, name, W - 40, H * 0.5); c.fillText(name, W / 2, H * (sub ? 0.36 : 0.52)); if (sub) { let px = Math.round(H * 0.21); do { c.font = `900 ${px}px Nunito,sans-serif`; px -= 2; } while (c.measureText(sub).width > W - 44 && px > 12); c.fillStyle = '#6b4526'; c.fillText(sub, W / 2, H * 0.76); } });
    const g = new THREE.Group(), b = new THREE.Mesh(new THREE.BoxGeometry(1.26, 0.44, 0.05), [wood, wood, wood, wood, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 }), wood]); b.position.y = 0.52; b.castShadow = true; g.add(b);
    for (const sx of [-1, 1]) { const l = new THREE.Mesh(legGeo, wood); l.position.set(sx * 0.5, 0.2, -0.03); g.add(l); } g.position.set(x, 0, z); g.rotation.x = -0.22; G.add(g); P.signs.push({ g, b });
  }

  let yawG = 0; const L = (x, y, z) => V3(x, y, z).applyAxisAngle(V3(0, 1, 0), yawG).add(G.position);
  // ---------- show ----------
  // (2026-12-22, Sky Peaks, lead: "turn the scene so the camera looks downhill, with the fox behind the podium") yaw turns the whole scene, and
  // rise lifts the camera by the slope it stands on (m per m toward the camera: the hill rises behind a camera looking down it)
  let riseG = 0;
  P.show = (list, at, yaw = 0, rise = 0) => { P.clear(); P.list = list; G.position.copy(at); yawG = yaw; riseG = rise; G.rotation.y = yaw;   // (yaw 0: the podium faces down the hill: +z)
    for (const e of list) { const st = e.step >= 0 ? { x: STEP[e.step][0], y: STEP[e.step][1] + 0.11, z: 0 } : { x: -2.3, y: 0, z: 1.2 }, a = e.actor; e.at = st;
      a.g.visible = true; a.g.position.copy(L(st.x, st.y, st.z)); a.g.rotation.set(0, yawG + Math.PI / 2 + (e.step === 1 ? 0.25 : e.step === 2 ? -0.25 : e.step < 0 ? 0.5 : 0), 0);   /* (the rider's model stands sideways on its board: a quarter turn faces the camera) */ if (a.fox && a.fox.root) a.fox.root.rotation.x = 0;
      if (a.isClip) a.again(e.cheer ? 'cheer' : (a.clips || []).includes('stance_idle') ? 'stance_idle' : 'cheer'); sign(e, st.x, e.step >= 0 ? 1.25 : st.z + 1.0); }
    G.visible = true; P.on = true; P.t = 0; document.body.classList.add('hppod'); E.snapCam(); P.camera();
    // the celebration: a burst of powder snow round the podium
    try { for (let k = 0; k < 4; k++) E.spray.emit(L((k - 1.5) * 1.3, 0.5, 0.6), 26, 0, 3.4, 0.6, 2.6, 0.16); E.sfx.cheer && E.sfx.cheer(); } catch (err) { /* no sound */ }
  };
  P.clear = () => { for (const s of P.signs) { G.remove(s.g); s.b.material[4].map.dispose(); s.b.material[4].dispose(); s.b.geometry.dispose(); } P.signs = []; };
  P.hide = () => { document.body.classList.remove('hppod'); P.clear(); P.on = false; G.visible = false; P.conf.visible = false; const b = document.getElementById('podNext'); if (b) b.remove(); };
  P.update = (dt, rdt) => { if (!P.on) return; P.t += rdt; confetti(rdt); for (const f of P.flags) f.rotation.y = 0.35 * Math.sin(P.t * 2.2 + f.userData.ph);
    for (const e of P.list) { const a = e.actor; if (!a.isClip && a.pose) a.pose(e.cheer ? E.SP.cheer(E.T) : E.SP.cheer(E.T * 0.5), 12, rdt); a.update(rdt); }
    if (P.t > 1 && P.t < 6 && Math.random() < rdt * 5) { try { E.spray.emit(L((Math.random() - 0.5) * 4, 0.3, 0.8), 6, 0, 2.6, 0.4, 1.6, 0.12); } catch (err) { /* fine */ } }
    P.camera(); };
  // the camera: from high beside the run it sweeps down and round to the front of the podium, then holds
  const ease = (u) => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
  P.camera = () => { const pr = innerWidth < innerHeight, D = pr ? 10.6 : 6.2, u = ease(P.t / 3.2), fov = pr ? 62 : 48;
    const a = V3(-8 * (1 - u) + 0.3 * u, 6 * (1 - u) + (pr ? 1.9 : 1.5) * u, (D + 9) * (1 - u) + D * u), pos = L(a.x, a.y + a.z * riseG, a.z), lk = L(0, (pr ? 1.75 : 1.15) + D * riseG * 0.35, 0); E.cam(pos, lk, 40, fov); E.focusAt = lk; E.focus = pos.distanceTo(lk); };
  P.next = (ms = 30000) => new Promise((res) => { const b = document.createElement('button'); b.id = 'podNext'; b.type = 'button'; b.textContent = 'NEXT ›';
    b.style.cssText = (innerWidth < innerHeight ? 'left:50%;transform:translateX(-50%);' : 'right:calc(22px + env(safe-area-inset-right,0px));') + "position:fixed;bottom:calc(22px + env(safe-area-inset-bottom,0px));z-index:35;font:400 22px/1 'Lilita One',sans-serif;letter-spacing:1px;color:#1d1640;padding:12px 30px 14px;border:0;border-radius:99px;background:linear-gradient(180deg,#ffe066,#f5a623);box-shadow:0 0 0 4px #1d1640,0 6px 0 4px #1d1640;cursor:pointer";
    const done = () => { clearTimeout(t); b.remove(); res(); }, t = setTimeout(done, ms); b.onclick = done; setTimeout(() => document.body.appendChild(b), 2600); });
  return P;
}
