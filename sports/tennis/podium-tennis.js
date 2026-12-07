// TENNIS: the 3D podium scene at the end of a match (2026-12-03, Michal through the Prompt Queue: "redo the end-of-game leaderboard as a full
// 3D podium scene, unique to this sport: on the tennis court, with court lines, the net and the umpire chair behind; 1st in the middle, 2nd on
// the left, 3rd on the right; a short camera move, a celebration, then it holds for reading; light on phones"). The reference picture: Foxino
// Sports/Tennis podium design. The PC's Blender was offline, so it is all built in code in the court's style.
// The podium stands on the near half of the court facing the usual camera side, the net, the umpire's chair and the far stand behind it. Tennis
// is a match of two, so the winner takes the 1st step and the other player the 2nd; the 3rd step stays empty. The players are the match's own
// characters (tennis.js keeps posing them and their rackets; this file only says where each one stands).
//   const P = makePodiumTN({ THREE, scene, camera })   P.show(list)   list: [{ w: 'a'|'b', step, name, score, sub, me, cheer }]
//   P.spot(w) → { x, y, z, yaw, cheer } | null   P.update(dt)   P.camera()   P.hide()   P.on   P.next(ms)
// (2026-12-07, the class's doubles) an entry may carry off (sideways on its step: two team mates share one) and sign: false (one sign a team)
const STEP = [[0, 1.25], [-1.42, 0.9], [1.42, 0.6]], Z0 = 4.6;   // the steps' x and height; where the podium stands along the court

export function makePodiumTN({ THREE, scene, camera }) {
  const V3 = (x, y, z) => new THREE.Vector3(x, y, z), G = new THREE.Group(); G.position.set(0, 0, Z0); G.visible = false; scene.add(G);
  const P = { on: false, t: 0, list: [], signs: [], balls: [], bits: [] };
  if (!document.getElementById('tnPodCss')) { const st = document.createElement('style'); st.id = 'tnPodCss'; st.textContent = 'body.tnpod #hud,body.tnpod #tags,body.tnpod #labels{display:none!important}'; document.head.appendChild(st); }
  const canvasTex = (W, H, draw) => { const c = document.createElement('canvas'); c.width = W; c.height = H; draw(c.getContext('2d'), W, H); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  const green = new THREE.MeshStandardMaterial({ color: 0x9ccc2e, roughness: 0.75 }), green2 = new THREE.MeshStandardMaterial({ color: 0xaedb3c, roughness: 0.75 })   /* (tennis-ball green, as in the reference) */, white = new THREE.MeshStandardMaterial({ color: 0xf6f6f2, roughness: 0.6 });
  const blue = new THREE.MeshStandardMaterial({ color: 0x3f7fd0, roughness: 0.8 }), wood = new THREE.MeshStandardMaterial({ color: 0xc08a55, roughness: 0.85 }), ballMat = new THREE.MeshStandardMaterial({ color: 0xd8ee3a, roughness: 0.75, emissive: 0x4a5a00, emissiveIntensity: 0.25 });
  const add = (geo, mat, x, y, z, cast = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; G.add(m); return m; };

  // the podium: court-green boxes with a white band, a court-blue top and a tennis-ball plaque with the number
  const plaqueGeo = new THREE.CylinderGeometry(0.27, 0.27, 0.06, 22); plaqueGeo.rotateX(Math.PI / 2);
  STEP.forEach(([x, h], i) => {
    add(new THREE.BoxGeometry(1.36, h, 1.3), i === 0 ? green : green2, x, h / 2, 0);
    add(new THREE.BoxGeometry(1.38, 0.07, 1.32), white, x, h - 0.16, 0, false);
    add(new THREE.BoxGeometry(1.44, 0.08, 1.38), blue, x, h + 0.03, 0); add(new THREE.BoxGeometry(1.46, 0.03, 1.4), white, x, h - 0.015, 0, false);
    const num = canvasTex(128, 128, (c) => { c.fillStyle = '#d8ee3a'; c.beginPath(); c.arc(64, 64, 62, 0, 7); c.fill(); c.strokeStyle = '#f7fbdc'; c.lineWidth = 6; c.beginPath(); c.arc(-10, 64, 62, -0.9, 0.9); c.stroke(); c.beginPath(); c.arc(138, 64, 62, Math.PI - 0.9, Math.PI + 0.9); c.stroke();
      c.font = "400 84px 'Lilita One',sans-serif"; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 9; c.strokeStyle = '#1f5a36'; c.strokeText(String(i + 1), 64, 70); c.fillStyle = '#fff'; c.fillText(String(i + 1), 64, 70); }); num.center.set(0.5, 0.5); num.rotation = Math.PI / 2;
    const m = new THREE.Mesh(plaqueGeo, [white, new THREE.MeshStandardMaterial({ map: num, roughness: 0.6 }), white]); m.position.set(x, h - 0.3, 0.67); G.add(m);
  });
  // two ball baskets beside the podium (white frames full of tennis balls)
  { const sph = new THREE.SphereGeometry(0.09, 8, 6), im = new THREE.InstancedMesh(sph, ballMat, 40), m4 = new THREE.Matrix4(); let k = 0;
    for (const sx of [-1, 1]) { const bx = sx * 2.75; add(new THREE.BoxGeometry(0.62, 0.05, 0.62), white, bx, 0.55, 0.2); for (const [dx, dz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(new THREE.CylinderGeometry(0.02, 0.02, 0.9, 5), white, bx + dx * 0.29, 0.45, 0.2 + dz * 0.29, false);
      for (const dz of [-1, 1]) add(new THREE.BoxGeometry(0.62, 0.03, 0.03), white, bx, 0.9, 0.2 + dz * 0.29, false); for (const dx of [-1, 1]) add(new THREE.BoxGeometry(0.03, 0.03, 0.62), white, bx + dx * 0.29, 0.9, 0.2, false);
      for (let i = 0; i < 20; i++) im.setMatrixAt(k++, m4.makeTranslation(bx + ((i * 7) % 5 - 2) * 0.11, 0.67 + Math.floor(i / 9) * 0.13 + (i % 3) * 0.02, 0.2 + ((i * 3) % 5 - 2) * 0.11)); }
    im.castShadow = true; G.add(im);
    // the celebration: tennis balls that bounce across the court, and yellow-green confetti
    P.ballIM = new THREE.InstancedMesh(sph, ballMat, 16); P.ballIM.castShadow = true; P.ballIM.frustumCulled = false; G.add(P.ballIM); for (let i = 0; i < 16; i++) P.balls.push({ x: 0, y: -5, z: 0, vx: 0, vy: 0, vz: 0, on: false }); }
  { const N = 130, im = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.09, 0.14), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), N), col = new THREE.Color(), CC = [0xd8ee3a, 0xffffff, 0x3aa066, 0xffd84a, 0x8f52d9];
    for (let i = 0; i < N; i++) { P.bits.push({ x: 0, y: -9, z: 0, v: 0, a: 0, w: 0, s: 0 }); im.setColorAt(i, col.setHex(CC[i % CC.length])); } im.frustumCulled = false; im.visible = false; G.add(im); P.conf = im; }
  const m4 = new THREE.Matrix4(), cq = new THREE.Quaternion(), ce = new THREE.Euler(), cp = V3(0, 0, 0), cs = V3(1, 1, 1);
  function confetti(dt) { const more = P.t < 8; let live = 0; P.bits.forEach((b, i) => { if (b.y < 0) { if (!more) { P.conf.setMatrixAt(i, m4.makeScale(0, 0, 0)); return; } b.x = (Math.random() - 0.5) * 7.5; b.z = (Math.random() - 0.5) * 4 + 0.4; b.y = 3.5 + Math.random() * 4; b.v = 1.2 + Math.random() * 1.3; b.w = 3 + Math.random() * 6; b.s = Math.random() * 6.28; }
      b.y -= b.v * dt; b.a += b.w * dt; live++; cp.set(b.x + Math.sin(b.a * 0.6 + b.s) * 0.25, b.y, b.z); cq.setFromEuler(ce.set(b.a, b.a * 0.7 + b.s, b.a * 1.3)); P.conf.setMatrixAt(i, m4.compose(cp, cq, cs)); }); P.conf.instanceMatrix.needsUpdate = true; P.conf.visible = live > 0; }
  function bounce(dt) { P.balls.forEach((b, i) => { if (!b.on) { if (P.t > 0.4 + i * 0.22 && P.t < 7) { b.on = true; const sx = i % 2 ? 1 : -1; b.x = sx * 2.75; b.y = 1.0; b.z = 0.2; b.vx = -sx * (0.6 + Math.random() * 1.6) + (Math.random() - 0.5); b.vy = 4.5 + Math.random() * 2.5; b.vz = 1 + Math.random() * 2.2; } else { P.ballIM.setMatrixAt(i, m4.makeScale(0, 0, 0)); return; } }
      b.vy -= 9.8 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; if (b.y < 0.09) { b.y = 0.09; b.vy = Math.abs(b.vy) * 0.72; b.vx *= 0.9; b.vz *= 0.9; if (b.vy < 0.5) b.vy = 0; } P.ballIM.setMatrixAt(i, m4.makeTranslation(b.x, b.y, b.z)); }); P.ballIM.instanceMatrix.needsUpdate = true; }

  // wooden name boards on two legs, on the court in front of each step
  const fit = (c, text, maxW, size, font = "400 %px 'Lilita One',sans-serif") => { let px = size; do { c.font = font.replace('%', px); px -= 2; } while (c.measureText(text).width > maxW && px > 12); };
  const legGeo = new THREE.BoxGeometry(0.07, 0.4, 0.06);
  function sign(e, x) {
    const tex = canvasTex(512, 180, (c, W, H) => { c.fillStyle = e.me ? '#ffd451' : '#d9ae76'; c.fillRect(0, 0, W, H); c.strokeStyle = e.me ? '#e59a12' : '#b98a55'; c.lineWidth = 3; for (let y = H * 0.24; y < H; y += H * 0.27) { c.beginPath(); c.moveTo(0, y); c.bezierCurveTo(W * 0.3, y + 6, W * 0.6, y - 6, W, y + 2); c.stroke(); }
      c.lineWidth = 10; c.strokeStyle = '#6b4526'; c.strokeRect(5, 5, W - 10, H - 10); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#3a2413'; const name = String(e.name || '').toUpperCase(), sub = [e.score, e.sub].filter(Boolean).join(' · ');
      fit(c, name, W - 40, Math.round(H * 0.5)); c.fillText(name, W / 2, H * (sub ? 0.36 : 0.52)); if (sub) { fit(c, sub, W - 44, Math.round(H * 0.21), '900 %px Nunito,sans-serif'); c.fillStyle = '#6b4526'; c.fillText(sub, W / 2, H * 0.76); } });
    const g = new THREE.Group(), b = new THREE.Mesh(new THREE.BoxGeometry(1.28, 0.45, 0.05), [wood, wood, wood, wood, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 }), wood]); b.position.y = 0.3; b.castShadow = true; g.add(b);
    for (const sx of [-1, 1]) { const l = new THREE.Mesh(legGeo, wood); l.position.set(sx * 0.5, 0.06, -0.03); l.scale.y = 0.4; g.add(l); } g.position.set(x, 0, 1.2); g.rotation.x = -0.45;   /* (low and leaning back: the numbers on the steps stay in view over them) */ G.add(g); P.signs.push({ g, b });
  }

  P.show = (list) => { P.clear(); P.list = list; for (const e of list) if (e.sign !== false) sign(e, STEP[e.step][0]); for (const b of P.balls) b.on = false;
    G.visible = true; P.on = true; P.t = 0; document.body.classList.add('tnpod'); P.camera(); };
  // where a player stands (tennis.js asks every frame)
  P.spot = (w) => { const e = P.list.find((o) => o.w === w); if (!e) return null; const [x, h] = STEP[e.step]; return { x: x + (e.off || 0), y: h + 0.07, z: Z0, yaw: e.step === 1 ? 0.25 : e.step === 2 ? -0.25 : 0, cheer: !!e.cheer }; };
  P.clear = () => { for (const s of P.signs) { G.remove(s.g); s.b.material[4].map.dispose(); s.b.material[4].dispose(); s.b.geometry.dispose(); } P.signs = []; };
  P.hide = () => { if (!P.on && !G.visible) return; document.body.classList.remove('tnpod'); P.clear(); P.on = false; P.list = []; G.visible = false; P.conf.visible = false; const b = document.getElementById('podNext'); if (b) b.remove(); };
  P.update = (dt) => { if (!P.on) return; P.t += dt; confetti(dt); bounce(dt); };
  // the camera: from high beside the court it sweeps down and round to the front of the podium, then holds
  const ease = (u) => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
  P.camera = () => { const pr = innerWidth < innerHeight, D = pr ? 10.6 : 6.4, u = ease(P.t / 3.2), fov = pr ? 60 : 46;
    camera.position.set(-7 * (1 - u) + 0.4 * u, 6.5 * (1 - u) + (pr ? 2.3 : 1.8) * u, Z0 + (D + 6) * (1 - u) + D * u); if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); } camera.lookAt(0, pr ? 2.5 : 1.3, Z0); };
  P.next = (ms = 30000) => new Promise((res) => { const b = document.createElement('button'); b.id = 'podNext'; b.type = 'button'; b.textContent = 'NEXT ›';
    b.style.cssText = (innerWidth < innerHeight ? 'left:50%;transform:translateX(-50%);' : 'right:calc(22px + env(safe-area-inset-right,0px));') + "position:fixed;bottom:calc(22px + env(safe-area-inset-bottom,0px));z-index:35;font:400 22px/1 'Lilita One',sans-serif;letter-spacing:1px;color:#1d1640;padding:12px 30px 14px;border:0;border-radius:99px;background:linear-gradient(180deg,#ffe066,#f5a623);box-shadow:0 0 0 4px #1d1640,0 6px 0 4px #1d1640;cursor:pointer";
    const done = () => { clearTimeout(t); b.remove(); res(); }, t = setTimeout(done, ms); b.onclick = done; setTimeout(() => document.body.appendChild(b), 2600); });
  return P;
}
