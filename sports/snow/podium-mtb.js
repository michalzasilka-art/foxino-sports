// MOUNTAIN BIKE: the 3D podium scene at the end of a race (2026-12-03, Michal through the Prompt Queue: "redo the end-of-game leaderboard as a
// full 3D podium scene, unique to this sport: 1st in the middle on the highest step, 2nd on the left, 3rd on the right, everyone else behind with
// their place and name; forest trail finish with dirt, logs, the finish arch and the fan grandstand; a short camera move, small celebrations,
// then it holds for reading; solo and multiplayer (whiteboard and phones), light on phones"). The reference picture: Foxino Sports/Mountain
// Bike/Podium design. The PC's Blender was offline, so everything here is built in code in the game's style.
// One scene for the three places it shows: the solo race (mtb.js podiumShow), a student's phone in a class race (mtb.js clsPodium) and the
// teacher's whiteboard (mtbcast.js). It stands on the trail 17 m past the finish line and faces down the trail, so the camera looks back up
// at it with the finish behind. The top three (and a lone 4th) are the real 3D riders; a bigger field behind them are flat pictures of each
// rider's own 3D model, taken once (one picture per character), so 20 riders cost almost nothing.
//   const P = makePodiumMTB(X)            X: { THREE, at, A_, wpos, ground, lineY, FIN, makeRider, RIDER_FILES, headAt, stand?, standMat? } (stand: the grandstand geometry, else wooden boxes)
//   await P.show(E, list, { hold })        list (by place): [{ name, rider: 'fox'|'rob'|'bear'|'hare', score, sub, me, helm (0..19), R? (a rider object) }]
// (2026-12-06) helm: the player's helmet colour (mtb-helmet.js); the riders made here and the pictures wear it too, one picture per character and colour
//   P.update(E, rdt)   P.camera(E)   P.hide()   P.on   P.next(E, ms): a NEXT button, resolves on the tap (or after ms)
const WOOD = [0xb07a48, 0x9b6a3e, 0xc08a55], MEDAL = ['#f5b521', '#b9c3d6', '#d08a4a'];
const FAN_COLS = [0xff4d6d, 0xffc23a, 0x36d6e0, 0x7b3fd1, 0x2fbf6a, 0xff8a3d, 0x4d8dff, 0xf06fd0], SKIN = [0xf2c9a0, 0xd9a273, 0x8a5a3c, 0xf7dcc0, 0xb9793f];
const STEP = [[0, 1.0], [-1.8, 0.7], [1.8, 0.45]];   // x and height of the 1st, 2nd and 3rd step (the viewer stands in front: -x is their left)

import { helmSet } from './mtb-helmet.js?v=2';
export function makePodiumMTB(X) {
  const { THREE } = X, V3 = (x, y, z) => new THREE.Vector3(x, y, z);
  const P = { on: false, t: 0, list: [], own: [], cut: [], signs: [], conf: null, fans: [], me: -1, rows: 0 };
  if (!document.getElementById('mtbPodCss')) { const st = document.createElement('style'); st.id = 'mtbPodCss'; st.textContent = 'body.mtbpod #hud,body.mtbpod .mtbPos,body.mtbpod #combo,body.mtbpod #bars{display:none!important}'; document.head.appendChild(st); }
  const s0 = X.FIN + 17, d0 = X.at(X.A_.DT, s0), w0 = { x: 0, z: 0 }; X.wpos(s0, d0, w0);
  const yaw = X.headAt(s0), y0 = X.lineY(s0, d0), G = new THREE.Group(); G.position.set(w0.x, y0, w0.z); G.rotation.y = yaw; G.visible = false; P.group = G;
  const gy = (x, z) => X.ground(s0 + z, d0 + x) - y0;                       // the ground's height under a local spot
  const L = (x, y, z) => V3(x, y, z).applyAxisAngle(V3(0, 1, 0), yaw).add(G.position);   // local → world
  const wood = WOOD.map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85, envMapIntensity: 0.3 }));
  const add = (geo, mat, x, y, z, cast = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; G.add(m); return m; };

  // ---------- the log podium: each step a block of upright logs with a plank deck and a log-slice number ----------
  const canvasTex = (W, H, draw) => { const c = document.createElement('canvas'); c.width = W; c.height = H; draw(c.getContext('2d'), W, H); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  const logGeo = new THREE.CylinderGeometry(0.29, 0.31, 1, 8), deckGeo = new THREE.BoxGeometry(1.84, 0.09, 1.5), plaqueGeo = new THREE.CylinderGeometry(0.24, 0.24, 0.07, 18); plaqueGeo.rotateX(Math.PI / 2);
  STEP.forEach(([x, h], i) => {
    { const rows = i === 2 ? 1 : 2, lh = (h - 0.09) / rows;   /* (as in the reference: the logs lie front to back, their cut ends showing) */
      for (let a = 0; a < 3; a++) for (let r = 0; r < rows; r++) { const m = add(logGeo, wood[(a + r + i) % 3], x + (a - 1) * 0.6, lh * (r + 0.5), 0); m.rotation.x = Math.PI / 2; m.scale.set(1, 1.46, lh / 0.6); } }
    add(deckGeo, wood[2], x, h - 0.045, 0);
    const num = canvasTex(128, 128, (c) => { c.fillStyle = '#e9cfa0'; c.beginPath(); c.arc(64, 64, 62, 0, 7); c.fill(); c.strokeStyle = '#a9824f'; c.lineWidth = 3; for (const r of [50, 36, 22]) { c.beginPath(); c.arc(64, 64, r, 0, 7); c.stroke(); }
      c.lineWidth = 9; c.strokeStyle = MEDAL[i]; c.beginPath(); c.arc(64, 64, 57, 0, 7); c.stroke(); c.font = "400 84px 'Lilita One',sans-serif"; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 8; c.strokeStyle = '#3a2413'; c.strokeText(String(i + 1), 64, 70); c.fillStyle = '#fff'; c.fillText(String(i + 1), 64, 70); }); num.center.set(0.5, 0.5); num.rotation = Math.PI / 2;   /* (the cylinder's cap is turned a quarter) */
    const pm = new THREE.Mesh(plaqueGeo, [wood[1], new THREE.MeshStandardMaterial({ map: num, roughness: 0.7 }), wood[1]]); pm.position.set(x, h - 0.1, 0.79); G.add(pm);
  });
  // a dirt apron under it, two log seats and the course tape on posts down both sides
  { const apron = new THREE.Mesh(new THREE.CircleGeometry(4.6, 20), new THREE.MeshStandardMaterial({ color: 0x9a6f47, roughness: 1 })); apron.rotation.x = -Math.PI / 2; apron.position.set(0, 0.03, 0.4); apron.receiveShadow = true; G.add(apron);
    const lying = new THREE.CylinderGeometry(0.26, 0.26, 2.2, 8); lying.rotateZ(Math.PI / 2); for (const sx of [-1, 1]) { const m = add(lying, wood[0], sx * 4.3, gy(sx * 4.3, 2.4) + 0.24, 2.4); m.rotation.y = sx * 0.5; }
    const tape = canvasTex(64, 16, (c) => { c.fillStyle = '#ffd21f'; c.fillRect(0, 0, 64, 16); c.fillStyle = '#1b1b1f'; for (let k = -1; k < 5; k++) { c.beginPath(); c.moveTo(k * 16, 16); c.lineTo(k * 16 + 8, 16); c.lineTo(k * 16 + 16, 0); c.lineTo(k * 16 + 8, 0); c.fill(); } }); tape.wrapS = THREE.RepeatWrapping; tape.repeat.x = 10;
    const tapeMat = new THREE.MeshStandardMaterial({ map: tape, roughness: 0.6, side: THREE.DoubleSide }), post = new THREE.CylinderGeometry(0.05, 0.06, 1.0, 6);
    for (const sx of [-1, 1]) { const x = sx * 4.9; for (let z = 1; z <= 10; z += 3) add(post, wood[1], x, gy(x, z) + 0.5, z, false); const t = add(new THREE.PlaneGeometry(9, 0.14), tapeMat, x, gy(x, 5.5) + 0.86, 5.5, false); t.rotation.y = Math.PI / 2; } }

  // the wooden arch with the chequered banner, behind the podium (as in the reference)
  { const chk = canvasTex(256, 64, (c) => { for (let yy = 0; yy < 4; yy++) for (let xx = 0; xx < 16; xx++) { c.fillStyle = (xx + yy) % 2 ? '#1b1b1f' : '#f7f4ec'; c.fillRect(xx * 16, yy * 16, 16, 16); } });
    const A = new THREE.Group(), postG = new THREE.CylinderGeometry(0.2, 0.24, 6.4, 8); for (const sx of [-1, 1]) { const m = new THREE.Mesh(postG, wood[1]); m.position.set(sx * 4.3, 3.2, 0); m.castShadow = true; A.add(m); }
    const beam = new THREE.CylinderGeometry(0.17, 0.17, 9.4, 8); beam.rotateZ(Math.PI / 2); const bm = new THREE.Mesh(beam, wood[0]); bm.position.y = 6.1; A.add(bm);
    const ban = new THREE.Mesh(new THREE.PlaneGeometry(7.4, 1.3), new THREE.MeshStandardMaterial({ map: chk, roughness: 0.8, side: THREE.DoubleSide })); ban.position.set(0, 5.3, 0.05); A.add(ban); G.add(A); P.arch = A; }

  // ---------- the grandstands: three wooden tiers each side, full of blocky fans who bob and wave ----------
  const tierGeo = new THREE.BoxGeometry(5.4, 0.5, 0.85), bodyG = new THREE.BoxGeometry(0.42, 0.58, 0.26), headG = new THREE.BoxGeometry(0.3, 0.3, 0.3), armG = new THREE.BoxGeometry(0.66, 0.11, 0.11);
  const fanMat = new THREE.MeshStandardMaterial({ roughness: 0.8 }), m4 = new THREE.Matrix4(), col = new THREE.Color();
  for (const sx of [-1, 1]) { const st = new THREE.Group(), x = sx * 7.4, z = 0.4; st.position.set(x, gy(x, z), z); st.rotation.y = -sx * 0.75; G.add(st);
    if (X.stand && X.standMat) { const m = new THREE.Mesh(X.stand, X.standMat); m.castShadow = false; m.userData.noCast = true; m.receiveShadow = true; st.add(m); }   /* (no shadow: the stands' shadow pass took the podium over 100k triangles on High) */   /* (2026-12-06: the Blender stand: tiers centred z 0/-0.85/-1.7, tops 0.5/1.0/1.5, the fans' spots as before) */
    else for (let k = 0; k < 3; k++) { const m = new THREE.Mesh(tierGeo, wood[k % 3]); m.position.set(0, 0.25 + k * 0.5, -k * 0.85); m.scale.y = 1 + k * 0; m.castShadow = true; m.receiveShadow = true; st.add(m); const fill = new THREE.Mesh(tierGeo, wood[1]); fill.position.set(0, 0.25 + k * 0.25 - 0.25, -k * 0.85); fill.scale.y = k; if (k) st.add(fill); }
    const n = 21, body = new THREE.InstancedMesh(bodyG, fanMat, n), head = new THREE.InstancedMesh(headG, fanMat, n), arm = new THREE.InstancedMesh(armG, fanMat, n), spots = [];
    for (let i = 0; i < n; i++) { const k = Math.floor(i / 7), c = i % 7, fx = (c - 3) * 0.74 + ((i * 37) % 10 - 5) * 0.02, fy = 0.5 + k * 0.5, fz = -k * 0.85; spots.push({ x: fx, y: fy, z: fz, ph: (i * 2.399 + (sx > 0 ? 1.3 : 0)) % 6.28, sp: 4.2 + (i % 5) * 0.5 });
      const cc = FAN_COLS[(i * 5 + (sx > 0 ? 3 : 0)) % FAN_COLS.length]; body.setColorAt(i, col.setHex(cc)); arm.setColorAt(i, col.setHex(cc)); head.setColorAt(i, col.setHex(SKIN[(i * 3) % SKIN.length])); }
    for (const im of [body, head, arm]) { im.castShadow = false; im.receiveShadow = true; im.frustumCulled = false; st.add(im); }
    P.fans.push({ body, head, arm, spots }); }
  function fansTick(t) { for (const F of P.fans) { F.spots.forEach((s, i) => { const b = Math.abs(Math.sin(t * s.sp + s.ph)) * 0.16, up = 0.5 + 0.5 * Math.sin(t * s.sp * 0.5 + s.ph * 2);
      F.body.setMatrixAt(i, m4.makeTranslation(s.x, s.y + 0.29 + b, s.z)); F.head.setMatrixAt(i, m4.makeTranslation(s.x, s.y + 0.76 + b, s.z)); F.arm.setMatrixAt(i, m4.makeTranslation(s.x, s.y + 0.62 + b + up * 0.5, s.z)); });
    F.body.instanceMatrix.needsUpdate = true; F.head.instanceMatrix.needsUpdate = true; F.arm.instanceMatrix.needsUpdate = true; } }

  // ---------- confetti ----------
  { const N = 160, im = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.1, 0.16), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), N), bits = [];
    for (let i = 0; i < N; i++) { bits.push({ x: 0, y: -9, z: 0, v: 0, a: 0, w: 0, sx: 0 }); im.setColorAt(i, col.setHex(FAN_COLS[i % FAN_COLS.length])); } im.frustumCulled = false; im.visible = false; G.add(im); P.conf = { im, bits, q: new THREE.Quaternion(), e: new THREE.Euler(), s: V3(1, 1, 1), p: V3(0, 0, 0) }; }
  function confettiTick(rdt) { const C = P.conf, more = P.t < 9; let live = 0;
    C.bits.forEach((b, i) => { if (b.y < -0.2) { if (!more) { C.im.setMatrixAt(i, m4.makeScale(0, 0, 0)); return; } b.x = (Math.random() - 0.5) * 9; b.z = (Math.random() - 0.5) * 5 + 0.5; b.y = 4.5 + Math.random() * 4; b.v = 1.3 + Math.random() * 1.4; b.w = 3 + Math.random() * 6; b.sx = Math.random() * 6.28; }
      b.y -= b.v * rdt; b.a += b.w * rdt; live++; C.p.set(b.x + Math.sin(b.a * 0.6 + b.sx) * 0.25, b.y, b.z); C.q.setFromEuler(C.e.set(b.a, b.a * 0.7 + b.sx, b.a * 1.3)); C.im.setMatrixAt(i, m4.compose(C.p, C.q, C.s)); });
    C.im.instanceMatrix.needsUpdate = true; C.im.visible = live > 0; }

  // ---------- name boards (wooden planks with painted words) ----------
  const fit = (c, text, maxW, size) => { let px = size; do { c.font = `400 ${px}px 'Lilita One',sans-serif`; px -= 3; } while (c.measureText(text).width > maxW && px > 14); };
  function sign(w, h, e, place, big) {
    const tex = canvasTex(512, Math.round(512 * h / w), (c, W, H) => { c.fillStyle = e.me ? '#ffd451' : '#d9ae76'; c.fillRect(0, 0, W, H); c.strokeStyle = e.me ? '#e59a12' : '#b98a55'; c.lineWidth = 3; for (let y = H * 0.22; y < H; y += H * 0.26) { c.beginPath(); c.moveTo(0, y); c.bezierCurveTo(W * 0.3, y + 6, W * 0.6, y - 6, W, y + 2); c.stroke(); }
      c.lineWidth = 10; c.strokeStyle = '#6b4526'; c.strokeRect(5, 5, W - 10, H - 10); c.fillStyle = '#3a2413'; c.textBaseline = 'middle';
      const name = String(e.name || '').toUpperCase(), sub = [e.score, e.sub].filter(Boolean).join(' · ');
      if (big) { c.textAlign = 'center'; fit(c, name, W - 40, H * 0.5); c.fillText(name, W / 2, H * (sub ? 0.36 : 0.52)); if (sub) { c.font = `900 ${Math.round(H * 0.22)}px Nunito,sans-serif`; c.fillStyle = '#6b4526'; c.fillText(sub, W / 2, H * 0.76); } }
      else { c.textAlign = 'left'; c.font = `400 ${Math.round(H * 0.62)}px 'Lilita One',sans-serif`; const pw = c.measureText(String(place)).width; c.fillStyle = '#8a4f1d'; c.fillText(String(place), 20, H * 0.54); c.fillStyle = '#3a2413'; fit(c, name, W - pw - 60, H * 0.5); c.fillText(name, pw + 40, H * (sub ? 0.38 : 0.54)); if (sub) { c.font = `900 ${Math.round(H * 0.2)}px Nunito,sans-serif`; c.fillStyle = '#6b4526'; c.fillText(sub, pw + 40, H * 0.8); } } });
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.05), [wood[1], wood[1], wood[1], wood[1], new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 }), wood[1]]); m.castShadow = true; G.add(m); P.signs.push(m); return m;
  }
  // where the riders behind the podium stand: rows of five on log terraces that rise behind it, like a team photo (so a tall phone screen shows everyone)
  const ROW0 = 2.7, RISE = 1.6;
  function wing(i, n = 1) { const per = 5, row = Math.floor(i / per), inRow = Math.min(per, n - row * per), c = i % per; return { x: (c - (inRow - 1) / 2) * 1.3 + (inRow === 1 ? -0.92 : 0), z: -2.3 - row * 1.25, y: ROW0 + row * RISE, row }; }
  const tLog = new THREE.CylinderGeometry(0.27, 0.27, 6.9, 8); tLog.rotateZ(Math.PI / 2); const tDeck = new THREE.BoxGeometry(7.0, 0.1, 1.3);
  function terraces(rows) { for (let k = 0; k < rows; k++) { const top = ROW0 + k * RISE, z = -2.3 - k * 1.25, y0 = k ? ROW0 + (k - 1) * RISE - 0.2 : -0.4, nl = Math.ceil((top - y0) / 0.5);
      for (let a = 0; a < nl; a++) { const m = new THREE.Mesh(tLog, wood[(a + k) % 3]); m.position.set(((a + k) % 2 ? 0.12 : -0.12), top - 0.3 - a * 0.5, z + 0.36); m.castShadow = true; m.receiveShadow = true; G.add(m); P.cut.push(m); }
      const d = new THREE.Mesh(tDeck, wood[2]); d.position.set(0, top - 0.05, z); d.receiveShadow = true; G.add(d); P.cut.push(d); }
    P.rows = rows; if (P.arch) P.arch.position.set(0, gy(0, -5 - rows * 1.25), -4.6 - rows * 1.25); }

  // ---------- a flat picture of a rider's own 3D model (one per character) ----------
  const snaps = {};
  function snap(E, type, R2, helm = 0) {
    const key = `${type}:${helm | 0}`; if (snaps[key]) return snaps[key]; const was = R2.helm | 0; if (was !== (helm | 0)) helmSet(R2, type, helm);
    const rt = new THREE.WebGLRenderTarget(256, 256, { type: THREE.HalfFloatType }), scn = new THREE.Scene(), r = E.renderer, root = R2.root, par = root.parent, p = root.position.clone(), q = root.quaternion.clone(), vis = root.visible;
    scn.environment = E.scene.environment; if ('environmentIntensity' in scn) scn.environmentIntensity = E.scene.environmentIntensity ?? 1;
    scn.add(new THREE.HemisphereLight(E.hemi ? E.hemi.color : 0xffffff, E.hemi ? E.hemi.groundColor : 0x888888, 1.1)); const dl = new THREE.DirectionalLight(E.sun ? E.sun.color : 0xffffff, 2.4); dl.position.set(-2, 4, 5); scn.add(dl);
    scn.add(root); root.position.set(0, 0, 0); root.rotation.set(0, 0.45, 0); root.visible = true; R2.play('idle_start', 0); R2.mixer.update(0.4); R2.setFar && R2.setFar(false); scn.updateMatrixWorld(true);
    const cam = new THREE.OrthographicCamera(-1.15, 1.15, 1.15, -1.15, 0.1, 30); cam.position.set(0, 1, 8); cam.lookAt(0, 1, 0);   /* (the frame: 2.3 m square, from 0.15 m under the wheels) */
    const old = r.getRenderTarget(), oc = r.getClearColor(new THREE.Color()), oa = r.getClearAlpha(); r.setRenderTarget(rt); r.setClearColor(0x000000, 0); r.clear(); r.render(scn, cam); r.setRenderTarget(old); r.setClearColor(oc, oa);
    if (par) par.add(root); else scn.remove(root); root.position.copy(p); root.quaternion.copy(q); root.visible = vis; if (was !== (helm | 0)) helmSet(R2, type, was);
    return (snaps[key] = new THREE.MeshBasicMaterial({ map: rt.texture, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide }));
  }
  const cutGeo = new THREE.PlaneGeometry(2.3, 2.3); cutGeo.translate(0, 1.0, 0);
  const pool = {};   // riders made here (a phone has only its own rider's model loaded): one per slot
  async function rider(E, type, slot) { const k = type + slot; if (!pool[k]) pool[k] = await X.makeRider(E, X.RIDER_FILES[type] || X.RIDER_FILES.fox, { cast: false }); return pool[k]; }

  // ---------- show ----------
  P.show = async (E, list, opt = {}) => {
    P.clear(); P.list = list; P.me = list.findIndex((e) => e.me); const n = list.length, all3d = n <= 4;
    if (!G.parent) E.scene.add(G);
    // the top three (and a lone 4th) as 3D riders
    for (let i = 0; i < Math.min(n, all3d ? 4 : 3); i++) { const e = list[i]; let R2 = e.R; if (!R2) { R2 = await rider(E, e.rider, i); P.own.push(R2); helmSet(R2, e.rider, e.helm | 0); } e.R3 = R2;
      const sp = i < 3 ? { x: STEP[i][0], y: STEP[i][1], z: 0 } : wing(0, 1); R2.root.visible = true; R2.root.position.copy(L(sp.x, sp.y, sp.z)); R2.root.rotation.set(0, yaw + (i === 1 ? 0.22 : i === 2 ? -0.22 : i === 3 ? 0.4 : 0), 0); R2.spin(0, 0); R2.setFar && R2.setFar(i > 2);
      R2.sc.traverse((o) => { if (o.isMesh) o.castShadow = i < 3 && o.isSkinnedMesh; });
      if (i < 3) { const s = sign(1.66, 0.54, e, i + 1, true); s.position.set(STEP[i][0], gy(STEP[i][0], 1.5) + 0.2, 1.5); s.rotation.x = -0.75; }
      else { const s = sign(1.3, 0.38, e, 4, false); s.position.set(sp.x, sp.y - 0.26, sp.z + 0.66); } }
    terraces(n > 3 ? Math.ceil((n - 3) / 5) : 0);
    // everyone else: a picture of their own rider, on a log stump, with a small board
    if (!all3d) { const stump = new THREE.CylinderGeometry(0.5, 0.56, 1, 8);
      for (let i = 3; i < n; i++) { const e = list[i], sp = wing(i - 3, n - 3); let src = e.R || (list.find((o) => o.rider === e.rider && o.R) || {}).R; if (!src) { src = await rider(E, e.rider, 'pic'); src.root.visible = false; }
        const m = new THREE.Mesh(cutGeo, snap(E, e.rider, src, e.helm | 0)); m.position.set(sp.x, sp.y, sp.z); G.add(m); P.cut.push(m); if (e.me) e.cut = m;
        const s = sign(1.2, 0.36, e, i + 1, false); s.position.set(sp.x, sp.y - 0.25, sp.z + 0.66); void stump; }
      for (const e of list) if (e.R && !e.R3) e.R.root.visible = false; }
    list.forEach((e, i) => { if (e.R3) e.R3.play(i === 0 ? 'cheer' : 'idle_start', 0.3); });   /* (after the pictures were taken: they borrow a rider for a moment) */
    G.visible = true; P.on = true; P.t = 0; P.wide = !all3d; document.body.classList.add('mtbpod'); P.hold = opt.hold ?? 4.5; E.snapCam(); P.camera(E);
  };
  P.clear = () => { for (const m of P.signs) { G.remove(m); m.material[4].map.dispose(); m.material[4].dispose(); m.geometry.dispose(); } P.signs = []; for (const m of P.cut) G.remove(m); P.cut = []; for (const R2 of P.own) R2.root.visible = false; P.own = []; };
  P.hide = () => { document.body.classList.remove('mtbpod'); P.clear(); P.on = false; G.visible = false; P.conf.im.visible = false; const b = document.getElementById('podNext'); if (b) b.remove(); };
  P.update = (E, rdt) => { if (!P.on) return; P.t += rdt; fansTick(P.t); confettiTick(rdt); for (const R2 of P.own) R2.mixer.update(rdt);
    for (const m of P.cut) if (m.geometry === cutGeo) m.rotation.y = Math.atan2(E.camera.position.x - (G.position.x + m.position.x), E.camera.position.z - (G.position.z + m.position.z)) - yaw; };
  // the camera: a sweep down from above the trail to the front of the podium; the terraces behind are framed too
  const ease = (u) => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
  P.camera = (E) => {
    const pr = innerWidth < innerHeight, rows = P.rows || 0, top = rows ? ROW0 + (rows - 1) * RISE + 1.7 : 2.6, fov = pr ? 62 : 48;
    const D = pr ? Math.max(11.2, (top + 2) / 1.1) : Math.max(8.6, (top + 2.5) / 0.86), u = ease(P.t / 3.4), ly = Math.max(1.2, (top - (pr ? 0.3 : 1.1)) / 2);
    const a = V3(-7 * (1 - u) + 0.8 * u, 7.5 * (1 - u) + (ly + 1.3) * u, (D + 13) * (1 - u) + D * u), look = V3(0, ly, 0);
    const pos = L(a.x, a.y, a.z), lk = L(look.x, look.y, look.z); E.cam(pos, lk, 40, fov); E.focusAt = lk; E.focus = pos.distanceTo(lk);
  };
  // the NEXT button (the only 2D thing: a control)
  P.next = (E, ms = 30000) => new Promise((res) => { const b = document.createElement('button'); b.id = 'podNext'; b.type = 'button'; b.textContent = 'NEXT ›';
    b.style.cssText = (innerWidth < innerHeight ? 'left:50%;transform:translateX(-50%);' : 'right:calc(22px + env(safe-area-inset-right,0px));') + "position:fixed;bottom:calc(22px + env(safe-area-inset-bottom,0px));z-index:35;font:400 22px/1 'Lilita One',sans-serif;letter-spacing:1px;color:#1d1640;padding:12px 30px 14px;border:0;border-radius:99px;background:linear-gradient(180deg,#ffe066,#f5a623);box-shadow:0 0 0 4px #1d1640,0 6px 0 4px #1d1640;cursor:pointer";
    const done = () => { clearTimeout(t); b.remove(); res(); }, t = setTimeout(done, ms); b.onclick = done; setTimeout(() => document.body.appendChild(b), 2600); });
  return P;
}
